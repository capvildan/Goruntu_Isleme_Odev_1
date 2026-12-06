"""S05 — Kontrollü deneyler ve aday pipeline'ların oluşturulması (yönerge §6–§10).

Tasarım: tek faktör değiştirme (one-factor-at-a-time), aşamalı (kademeli) arama.
Her aşamada referans pipeline'ın yalnız bir bileşeni değiştirilir; aşamanın en iyisi
(geliştirme MAE; eşitlikte RMSE → süre → adım sayısı) sonraki aşamanın referansı olur.

    Aşama 1  Yoğunluk dönüşümü   (§6)
    Aşama 2  Filtre / kernel     (§7)
    Aşama 3  Segmentasyon        (§8)  — sabit eşik ve adaptif eşik parametreleri dev sweep ile
    Aşama 4  Morfoloji / sıra    (§9)
    Aşama 5  Temas eden hücre ayırma (§9) — distance transform + watershed
    Aşama 6  Min. nesne alanı    (sayım)

Ek olarak grafikler için parametre sweep'leri yapılır (results/sweeps/*.csv).
Sonunda kurala dayalı en az 3 aday tam pipeline ``config/candidates.json``'a yazılır.
YALNIZ geliştirme kümesi (10 kare) kullanılır; doğrulama ve test bu adımda kullanılmaz.
"""
import _bootstrap  # noqa: F401
import copy
import json
import sys

import numpy as np
import pandas as pd

from cellcount import config, ops
from cellcount.evaluate import cached_image, evaluate
from cellcount.pipeline import describe, with_step

OUT = config.RESULTS_DIR / "experiments"
SWEEPS = config.RESULTS_DIR / "sweeps"
STAGE_MIN_AREA = 100  # aşama 1–5 için sabit; aşama 6'da sweep edilir (EDA: en küçük hücre ~579 px)
VERIFY = "--verify" in sys.argv  # yeniden üretim modu: çıktılar results/experiments/rerun altına yazılır ve kayıtlılarla karşılaştırılır
if VERIFY:
    OUT = OUT / "rerun"
    SWEEPS = OUT / "sweeps"
FROZEN_PATH = config.CONFIG_DIR / "frozen_decisions.json"
FROZEN = json.load(open(FROZEN_PATH, encoding="utf-8")) if FROZEN_PATH.exists() else None


def resolve_tie(tied: list, key_kind: str, key: str, run, computed):
    """MAE ve RMSE'si eşit seçenekler arasında dondurulmuş kararı uygular (yoksa hesaplananı döndürür)."""
    if FROZEN is None or key not in FROZEN.get(key_kind, {}):
        return computed
    frozen = FROZEN[key_kind][key]
    match = [t for t in tied if (np.isclose(float(t), float(frozen)) if not isinstance(t, str) else t == frozen)]
    if not match:
        raise RuntimeError(f"{key}: dondurulmuş karar {frozen} artık en iyi eşitlik kümesinde değil ({tied}); sonuçlar değişmiş!")
    if len(tied) > 1:
        run.event("tie_resolved_by_frozen_decision", key=key, tied=tied, chosen=frozen, computed=computed)
        run.info(f"Eşitlik ({key}): {tied} -> dondurulmuş karar {frozen}")
    return match[0]


class Registry:
    """Deney kayıtları; deney kimlikleri çalıştırılma sırasıyla atanır."""

    def __init__(self, run, dev):
        self.run, self.dev = run, dev
        self.rows, self.per_image = [], []
        self.n = 0

    def add(self, spec, stage, changed, ref_id, exp_id=None, note=""):
        if exp_id is None:
            self.n += 1
            exp_id = f"E{self.n:02d}"
        df, m = evaluate(spec, self.dev, self.run, exp_id=exp_id)
        d = describe(spec)
        row = {"Deney ID": exp_id, "Aşama": stage, "Değişen faktör": changed, "Referans deney": ref_id,
               "Yoğunluk": d["intensity"], "Filtre": d["filter"], "Segment.": d["segmentation"],
               "Morfoloji": d["morphology"], "Ayırma": d["splitting"], "Param.": d["params"],
               "Min alan": d["min_area"], "Count MAE": m["MAE"], "RMSE": m["RMSE"], "Bias": m["Bias"],
               "Exact Acc": m["ExactAcc"], "Ort. süre (ms)": m["mean_time_ms"], "Precision": m["precision"],
               "Recall": m["recall"], "F1": m["f1"], "Birleşme kaybı": m["merge_loss"],
               "Parçalanma FP": m["split_fp"], "Gürültü FP": m["spurious_fp"], "Kaçırma": m["miss"],
               "Adım sayısı": d["n_steps"], "Not": note, "steps_json": d["steps_json"]}
        self.rows.append(row)
        self.per_image.append(df)
        self.run.event("experiment", exp_id=exp_id, stage=stage, changed=changed, MAE=m["MAE"],
                       RMSE=m["RMSE"], Bias=m["Bias"], f1=m["f1"], time_ms=m["mean_time_ms"])
        self.run.info(f"{exp_id:<4} [{stage:<12}] {changed:<38} MAE={m['MAE']:5.2f} RMSE={m['RMSE']:5.2f} "
                      f"Bias={m['Bias']:+5.2f} F1={m['f1']:.3f} t={m['mean_time_ms']:.0f}ms")
        return exp_id, m

    def best(self, ids):
        rows = [r for r in self.rows if r["Deney ID"] in ids]
        rows.sort(key=lambda r: (round(r["Count MAE"], 6), round(r["RMSE"], 6), r["Ort. süre (ms)"], r["Adım sayısı"]))
        return rows[0]["Deney ID"]

    def spec_of(self, exp_id, specs):
        return specs[exp_id]


def sweep(run, dev, name, base_spec, kind, values, make_steps, xlabel):
    rows = []
    for v in values:
        spec = with_step(base_spec, kind, make_steps(v))
        _, m = evaluate(spec, dev, run, exp_id=f"SW_{name}_{v}", trace_steps=False)
        rows.append({"sweep": name, "value": v, "xlabel": xlabel, **m})
        run.event("sweep_point", sweep=name, value=v, MAE=m["MAE"], Bias=m["Bias"], f1=m["f1"])
    df = pd.DataFrame(rows)
    df.to_csv(SWEEPS / f"{name}.csv", index=False, float_format="%.4f")
    best = df.sort_values(["MAE", "RMSE", "mean_time_ms"]).iloc[0]
    tied = df[np.isclose(df.MAE, best.MAE) & np.isclose(df.RMSE, best.RMSE)].value.tolist()
    value = resolve_tie(tied, "sweep_best", name, run, best.value)
    run.info(f"Sweep {name}: en iyi {value} (MAE={best.MAE:.2f})")
    return df, value


def main() -> None:
    from cellcount.runlog import RunLogger

    OUT.mkdir(parents=True, exist_ok=True)
    SWEEPS.mkdir(parents=True, exist_ok=True)
    refs = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv", dtype={"sequence": str})
    dev = refs[refs.group == "development"].reset_index(drop=True)
    sel_dev = sorted(dev.frame.tolist())

    # Histogram eşleme referansı: geliştirme kümesinden, ortalama yoğunluğu medyan olan kare (§6)
    means = {f: float(cached_image("01", f).mean()) for f in sel_dev}
    med = float(np.median(list(means.values())))
    hm_frame = min(means, key=lambda f: (abs(means[f] - med), f))
    assert hm_frame in sel_dev
    hm_key = f"01/t{hm_frame:03d}"
    ops.set_hist_match_reference(hm_key, cached_image("01", hm_frame))

    with RunLogger("s05_experiments", params={"dev_frames": sel_dev, "hist_match_reference": hm_key,
                                              "stage_min_area": STAGE_MIN_AREA}) as run:
        run.info(f"Histogram eşleme referansı (yalnız dev): {hm_key}")
        reg = Registry(run, dev)
        specs = {}

        baseline = json.load(open(config.CONFIG_DIR / "baseline_fixed.json", encoding="utf-8"))
        specs["E00"] = baseline
        reg.add(baseline, "baseline", "Baseline (Otsu + CCL, min alan dev)", "-", exp_id="E00")

        R = {"name": "R0", "steps": [
            {"op": "to_float"}, {"op": "identity"}, {"op": "gaussian", "params": {"ksize": 5}},
            {"op": "threshold_otsu"}, {"op": "opening", "params": {"radius": 3}}, {"op": "fill_holes"},
            {"op": "label"}, {"op": "count", "params": {"min_area": STAGE_MIN_AREA}}]}
        stage_best = {}

        def run_stage(stage, kind, variants, ref_id):
            nonlocal R
            ids = []
            for changed, steps, note in variants:
                spec = with_step(R, kind, steps)
                eid, _ = reg.add(spec, stage, changed, ref_id, note=note)
                specs[eid] = spec
                ids.append(eid)
            b = reg.best(ids)
            br = [r for r in reg.rows if r["Deney ID"] == b][0]
            tied = [r["Deney ID"] for r in reg.rows if r["Deney ID"] in ids and np.isclose(r["Count MAE"], br["Count MAE"])
                    and np.isclose(r["RMSE"], br["RMSE"])]
            b = resolve_tie(tied, "stage_best", stage, run, b)
            R = copy.deepcopy(specs[b])
            stage_best[stage] = b
            for r in reg.rows:
                if r["Deney ID"] in ids:
                    r["Aşamada seçildi"] = "✓" if r["Deney ID"] == b else ""
            run.event("stage_best", stage=stage, exp_id=b)
            run.info(f"==> Aşama '{stage}' en iyisi: {b}")
            return b, ids

        # ---- Aşama 1: yoğunluk (Gauss 5, Otsu, açma r3 + delik doldurma) ----
        b1, ids1 = run_stage("yoğunluk", "intensity", [
            ("Yoğunluk: orijinal", {"op": "identity"}, "referans"),
            ("Yoğunluk: kontrast germe (p1–p99.5)", {"op": "contrast_stretch", "params": {"p_low": 1.0, "p_high": 99.5}}, ""),
            ("Yoğunluk: histogram eşitleme", {"op": "hist_equalize"}, ""),
            ("Yoğunluk: CLAHE (clip 0.01, k 128)", {"op": "clahe", "params": {"clip_limit": 0.01, "kernel_size": 128}}, ""),
            ("Yoğunluk: histogram eşleme (dev ref)", {"op": "hist_match", "params": {"reference": hm_key}}, f"ref={hm_key}"),
            ("Yoğunluk: gamma 0.5", {"op": "gamma", "params": {"gamma": 0.5}}, ""),
        ], "R0")

        # ---- Aşama 2: filtre ----
        b2, ids2 = run_stage("filtre", "filter", [
            ("Filtre: yok", {"op": "no_filter"}, ""),
            ("Filtre: Gauss 3×3", {"op": "gaussian", "params": {"ksize": 3}}, ""),
            ("Filtre: Gauss 5×5", {"op": "gaussian", "params": {"ksize": 5}}, "aşama 1 referansı"),
            ("Filtre: Gauss 9×9", {"op": "gaussian", "params": {"ksize": 9}}, ""),
            ("Filtre: medyan 3×3", {"op": "median", "params": {"ksize": 3}}, ""),
            ("Filtre: medyan 5×5", {"op": "median", "params": {"ksize": 5}}, ""),
            ("Filtre: bilateral (d9)", {"op": "bilateral", "params": {"d": 9, "sigma_color": 0.25, "sigma_space": 5.0}}, ""),
            ("Filtre: Laplace keskinleştirme", {"op": "laplacian_sharpen", "params": {"alpha": 1.0}}, "konvolüsyon"),
            ("Filtre: Gauss 5 + unsharp mask", [{"op": "gaussian", "params": {"ksize": 5}},
                                                {"op": "unsharp_mask", "params": {"ksize": 15, "amount": 1.0}}], "konvolüsyon"),
        ], b1)

        # ---- Aşama 3: segmentasyon (sabit/adaptif parametreleri dev sweep) ----
        _, t_best = sweep(run, dev, "fixed_threshold", R, "segmentation",
                          [round(x, 3) for x in np.arange(0.02, 1.0, 0.02)],
                          lambda v: {"op": "threshold_fixed", "params": {"t": float(v)}}, "Sabit eşik t")
        _, c_best = sweep(run, dev, "adaptive_offset", R, "segmentation", [0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.08],
                          lambda v: {"op": "threshold_adaptive", "params": {"block_size": 151, "c": float(v)}}, "Adaptif ofset c")
        _, blk_best = sweep(run, dev, "adaptive_block", R, "segmentation", [51, 101, 151, 251, 351, 501],
                            lambda v: {"op": "threshold_adaptive", "params": {"block_size": int(v), "c": float(c_best)}}, "Adaptif blok boyutu")
        b3, ids3 = run_stage("segmentasyon", "segmentation", [
            (f"Segment.: sabit eşik t={t_best}", {"op": "threshold_fixed", "params": {"t": float(t_best)}}, "t dev sweep"),
            ("Segment.: Otsu", {"op": "threshold_otsu"}, ""),
            (f"Segment.: adaptif Gauss (b={blk_best}, c={c_best})",
             {"op": "threshold_adaptive", "params": {"block_size": int(blk_best), "c": float(c_best), "method": "gaussian"}}, "dev sweep"),
            (f"Segment.: adaptif ortalama (b={blk_best}, c={c_best})",
             {"op": "threshold_adaptive", "params": {"block_size": int(blk_best), "c": float(c_best), "method": "mean"}}, ""),
            ("Segment.: K-means (k=3, 2 ön plan)", {"op": "kmeans", "params": {"k": 3, "fg_clusters": 2}}, ""),
            ("Segment.: Triangle", {"op": "threshold_triangle"}, ""),
            ("Segment.: Li", {"op": "threshold_li"}, ""),
        ], b2)

        # ---- Aşama 4: morfoloji ve işlem sırası ----
        O = lambda r: {"op": "opening", "params": {"radius": r}}  # noqa: E731
        C = lambda r: {"op": "closing", "params": {"radius": r}}  # noqa: E731
        F = {"op": "fill_holes"}
        b4, ids4 = run_stage("morfoloji", "morphology", [
            ("Morf.: yok", [], ""),
            ("Morf.: erozyon r=3", [{"op": "erosion", "params": {"radius": 3}}], ""),
            ("Morf.: genişleme r=3", [{"op": "dilation", "params": {"radius": 3}}], ""),
            ("Morf.: açma r=3", [O(3)], ""),
            ("Morf.: açma r=7", [O(7)], "SE boyutu"),
            ("Morf.: kapama r=3", [C(3)], ""),
            ("Morf.: kapama r=7", [C(7)], "SE boyutu"),
            ("Morf.: açma r3 → kapama r3", [O(3), C(3)], "sıra"),
            ("Morf.: kapama r3 → açma r3", [C(3), O(3)], "sıra"),
            ("Morf.: açma r3 → delik doldurma", [O(3), F], "aşama 3 referansı"),
            ("Morf.: kapama r3 → açma r5 → delik d.", [C(3), O(5), F], "sıra"),
        ], b3)

        # ---- Aşama 5: temas eden hücrelerin ayrılması ----
        b5, ids5 = run_stage("ayırma", "splitting", [
            ("Ayırma: yok (CCL)", {"op": "label"}, ""),
            ("Ayırma: DT + watershed md=11", {"op": "watershed_split", "params": {"min_distance": 11}}, ""),
            ("Ayırma: DT + watershed md=17", {"op": "watershed_split", "params": {"min_distance": 17}}, ""),
            ("Ayırma: DT + watershed md=25", {"op": "watershed_split", "params": {"min_distance": 25}}, ""),
            ("Ayırma: h-maksima watershed h=2", {"op": "hmax_watershed", "params": {"h": 2.0}}, ""),
        ], b4)

        # ---- Aşama 6: min. alan ----
        b6, ids6 = run_stage("min alan", "count", [
            (f"Min alan: {a} px", {"op": "count", "params": {"min_area": a}}, "")
            for a in (25, 50, 100, 200, 400, 800)
        ], b5)

        # ---- Grafikler için ek parametre sweep'leri (referans: nihai aşama en iyisi) ----
        best_spec = copy.deepcopy(specs[b6])
        sweep(run, dev, "gaussian_ksize", best_spec, "filter", [1, 3, 5, 7, 9, 11, 15],
              lambda v: {"op": "gaussian", "params": {"ksize": int(v)}} if v > 1 else {"op": "no_filter"}, "Gauss kernel boyutu")
        sweep(run, dev, "median_ksize", best_spec, "filter", [3, 5, 7, 9, 11],
              lambda v: {"op": "median", "params": {"ksize": int(v)}}, "Medyan kernel boyutu")
        sweep(run, dev, "clahe_clip", best_spec, "intensity", [0.002, 0.005, 0.01, 0.02, 0.03, 0.05],
              lambda v: {"op": "clahe", "params": {"clip_limit": float(v), "kernel_size": 128}}, "CLAHE clip limiti")
        sweep(run, dev, "gamma_value", best_spec, "intensity", [0.3, 0.4, 0.5, 0.7, 1.0],
              lambda v: {"op": "gamma", "params": {"gamma": float(v)}}, "Gamma")
        morph_kind_steps = [s for s in best_spec["steps"] if s["op"] in ("opening", "closing", "erosion", "dilation", "fill_holes", "remove_small")]
        sweep(run, dev, "opening_radius", best_spec, "morphology", [1, 2, 3, 5, 7, 9, 12],
              lambda v: [{"op": "opening", "params": {"radius": int(v)}}, {"op": "fill_holes"}], "Açma SE yarıçapı")
        sweep(run, dev, "closing_radius", best_spec, "morphology", [1, 2, 3, 5, 7, 9, 12],
              lambda v: [{"op": "closing", "params": {"radius": int(v)}}, {"op": "fill_holes"}], "Kapama SE yarıçapı")
        sweep(run, dev, "watershed_min_distance", best_spec, "splitting", [5, 8, 11, 14, 17, 21, 25, 31, 41],
              lambda v: {"op": "watershed_split", "params": {"min_distance": int(v)}}, "Watershed min. mesafe")
        sweep(run, dev, "min_area", best_spec, "count", [0, 25, 50, 100, 200, 300, 400, 600, 800, 1200],
              lambda v: {"op": "count", "params": {"min_area": int(v)}}, "Min. nesne alanı")
        run.event("sweep_context", morph_steps=morph_kind_steps)

        # ---- Aday pipeline'lar (kurala dayalı) ----
        A = copy.deepcopy(specs[b6]); A["name"] = "Pipeline A"
        A["rationale"] = "Kademeli tek faktör aramasında her aşamanın en iyisi (geliştirme MAE)."
        # B: A'nın ayırma adımı olmadan hâli (daha basit; watershed'in katkısını sınar)
        B = with_step(A, "splitting", {"op": "label"}, name="Pipeline B")
        if B["steps"] == A["steps"]:  # A zaten ayırmasızsa B: en iyi watershed varyantı
            ws = [i for i in ids5 if "watershed" in reg.rows[[r["Deney ID"] for r in reg.rows].index(i)]["Ayırma"].lower()]
            B = with_step(A, "splitting", copy.deepcopy([s for s in specs[reg.best(ws)]["steps"] if s["op"] in ("watershed_split", "hmax_watershed")]), name="Pipeline B")
            B["rationale"] = "A + en iyi watershed varyantı (ayırmanın katkısını sınar)."
        else:
            B["rationale"] = "A'nın watershed ayırması olmadan hâli (daha basit; ayırmanın katkısını sınar)."
        # C: A ile aynı, ancak farklı segmentasyon ailesindeki en iyi yöntem (aşama 3)
        fam = lambda op: "global" if op in ("threshold_otsu", "threshold_triangle", "threshold_li", "kmeans", "threshold_fixed") else "local"  # noqa: E731
        a_seg = [s for s in A["steps"] if ops.OPS[s["op"]].kind == "segmentation"][0]
        alt_ids = [i for i in ids3 if fam([s for s in specs[i]["steps"] if ops.OPS[s["op"]].kind == "segmentation"][0]["op"]) != fam(a_seg["op"])]
        alt_seg = [s for s in specs[reg.best(alt_ids)]["steps"] if ops.OPS[s["op"]].kind == "segmentation"][0]
        C_ = with_step(A, "segmentation", copy.deepcopy(alt_seg), name="Pipeline C")
        C_["rationale"] = (f"A ile aynı ön/son işlem; segmentasyon farklı aileden ({fam(alt_seg['op'])}) en iyi yöntem: "
                           f"{alt_seg['op']} {alt_seg.get('params', {})}.")
        cands = [A, B, C_]
        for cand, cid in zip(cands, ("PA", "PB", "PC")):
            eid, _ = reg.add(cand, "aday pipeline", cand["name"], b6, exp_id=cid, note=cand["rationale"])
            specs[cid] = cand
        cand_path = OUT / "candidates.json" if VERIFY else config.CONFIG_DIR / "candidates.json"
        with open(cand_path, "w", encoding="utf-8") as f:
            json.dump({"hist_match_reference": hm_key, "stage_best": stage_best,
                       "candidates": cands}, f, indent=2, ensure_ascii=False)
        run.artifact(cand_path, "aday pipeline tanımları")

        # ---- Kayıt ----
        exp = pd.DataFrame(reg.rows)
        exp["Aşamada seçildi"] = exp.get("Aşamada seçildi", "").fillna("")
        cols = [c for c in exp.columns if c != "steps_json"] + ["steps_json"]
        exp_path = OUT / "experiments.csv" if VERIFY else config.EXPERIMENTS_CSV
        exp[cols].to_csv(exp_path, index=False, float_format="%.4f")
        pd.concat(reg.per_image).to_csv(OUT / "per_image.csv", index=False, float_format="%.4f")
        with open(OUT / "specs.json", "w", encoding="utf-8") as f:
            json.dump(specs, f, indent=2, ensure_ascii=False)
        run.artifact(exp_path, "deney tablosu")
        if VERIFY:
            ref = pd.read_csv(config.EXPERIMENTS_CSV)
            new = pd.read_csv(exp_path)
            same_ids = ref["Deney ID"].tolist() == new["Deney ID"].tolist()
            same_metrics = same_ids and np.allclose(ref[["Count MAE", "RMSE", "Bias", "F1"]], new[["Count MAE", "RMSE", "Bias", "F1"]])
            c_ref = json.load(open(config.CONFIG_DIR / "candidates.json", encoding="utf-8"))["candidates"]
            c_new = json.load(open(cand_path, encoding="utf-8"))["candidates"]
            same_cands = [c["steps"] for c in c_ref] == [c["steps"] for c in c_new]
            run.event("verify", same_ids=same_ids, same_metrics=bool(same_metrics), same_candidates=same_cands)
            run.info(f"Yeniden üretim: deney kimlikleri={same_ids}, metrikler={same_metrics}, adaylar={same_cands}")
            if not (same_metrics and same_cands):
                raise RuntimeError("Yeniden üretilen deneyler kayıtlı sonuçlarla uyuşmuyor")
        run.info(f"Toplam {len(exp)} deney kaydı ({(exp['Aşama'] != 'aday pipeline').sum()} kontrollü + 3 aday).")


if __name__ == "__main__":
    main()
