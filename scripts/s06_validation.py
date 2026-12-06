"""S06 — Aday pipeline'ların doğrulama kümesinde karşılaştırılması ve nihai seçim (yönerge §11).

Adaylar ``config/candidates.json``'dan okunur; 5 doğrulama karesinde MAE, RMSE, ortalama süre
hesaplanır. Seçim ``selection_rule.select_final`` ile yapılır. Baseline yalnız bilgi amaçlı
tabloya eklenir (aday değildir). Seçimden sonra nihai pipeline ve baseline sabitlenir.
"""
import _bootstrap  # noqa: F401
import json
import sys

import numpy as np
import pandas as pd

from cellcount import config, ops
from cellcount.evaluate import cached_image, evaluate
from cellcount.pipeline import describe
from cellcount.runlog import RunLogger
from cellcount.selection_rule import select_final

OUT = config.RESULTS_DIR / "validation"
# Seçim bir kez yapılır; sonuç dosyası varsa yeniden koşu "doğrulama" modundadır (süreler yeniden ölçülür,
# kayıtlı seçim değiştirilmez; MAE/RMSE ve seçilen pipeline karşılaştırılır).
VERIFY = config.VALIDATION_CSV.exists() and "--force" not in sys.argv
if VERIFY:
    OUT = OUT / "rerun"
N_TIMING_REPEATS = 3  # süre ölçümünün kararlılığı için tekrar sayısı (medyan alınır)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    refs = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv", dtype={"sequence": str})
    val = refs[refs.group == "validation"].reset_index(drop=True)
    dev = refs[refs.group == "development"].reset_index(drop=True)
    cands = json.load(open(config.CONFIG_DIR / "candidates.json", encoding="utf-8"))
    hm = cands["hist_match_reference"]
    ops.set_hist_match_reference(hm, cached_image(hm.split("/")[0], int(hm.split("t")[-1])))
    baseline = json.load(open(config.CONFIG_DIR / "baseline_fixed.json", encoding="utf-8"))

    with RunLogger("s06_validation", params={"val_frames": val.frame.tolist(), "timing_repeats": N_TIMING_REPEATS}) as run:
        rows, per_image = [], []
        for spec, is_cand in [(c, True) for c in cands["candidates"]] + [(baseline, False)]:
            name = spec["name"]
            times = []
            for rep in range(N_TIMING_REPEATS):
                df, m = evaluate(spec, val, run if rep == 0 else None, exp_id=f"VAL_{name}", trace_steps=(rep == 0))
                times.append(df.time_ms.values)
            df["time_ms"] = np.median(np.stack(times), axis=0)
            m["mean_time_ms"] = float(df.time_ms.mean())
            _, mdev = evaluate(spec, dev, None, exp_id=f"DEV_{name}", with_objects=False, trace_steps=False)
            d = describe(spec)
            df["pipeline"] = name
            per_image.append(df)
            rows.append({"name": name, "candidate": is_cand, "MAE": m["MAE"], "RMSE": m["RMSE"], "Bias": m["Bias"],
                         "ExactAcc": m["ExactAcc"], "mean_time_ms": m["mean_time_ms"], "f1": m["f1"],
                         "n_steps": d["n_steps"], "dev_MAE": mdev["MAE"], "dev_RMSE": mdev["RMSE"], "desc": d})
            run.event("validation", pipeline=name, candidate=is_cand, MAE=m["MAE"], RMSE=m["RMSE"],
                      Bias=m["Bias"], time_ms=m["mean_time_ms"], dev_MAE=mdev["MAE"])
            run.info(f"{name:<12} val MAE={m['MAE']:.2f} RMSE={m['RMSE']:.2f} Bias={m['Bias']:+.2f} "
                     f"t={m['mean_time_ms']:.0f} ms | dev MAE={mdev['MAE']:.2f}")
        best, reason = select_final([r for r in rows if r["candidate"]])
        run.info(f"Seçilen: {best['name']} ({reason})")
        table = pd.DataFrame([{
            "Pipeline": r["name"] if r["candidate"] else f"{r['name']} (referans, aday değil)",
            "Validation MAE": r["MAE"], "Validation RMSE": r["RMSE"], "Ortalama süre (ms)": r["mean_time_ms"],
            "Seçim": ("✓ Seçildi" if r["name"] == best["name"] else "") if r["candidate"] else "-",
            "Validation Bias": r["Bias"], "Exact Acc": r["ExactAcc"], "F1": r["f1"], "Adım sayısı": r["n_steps"],
            "Dev MAE": r["dev_MAE"], "Dev RMSE": r["dev_RMSE"], "Yoğunluk": r["desc"]["intensity"],
            "Filtre": r["desc"]["filter"], "Segment.": r["desc"]["segmentation"], "Morfoloji": r["desc"]["morphology"],
            "Ayırma": r["desc"]["splitting"], "Min alan": r["desc"]["min_area"], "Param.": r["desc"]["params"]}
            for r in rows])
        val_path = OUT / "validation_results.csv" if VERIFY else config.VALIDATION_CSV
        table.to_csv(val_path, index=False, float_format="%.4f")
        if VERIFY:
            old = pd.read_csv(config.VALIDATION_CSV).fillna("")
            same = (old.Pipeline.tolist() == table.Pipeline.tolist()
                    and np.allclose(old["Validation MAE"], table["Validation MAE"], atol=1e-3)
                    and np.allclose(old["Validation RMSE"], table["Validation RMSE"], atol=1e-3)
                    and old[old["Seçim"].astype(str).str.contains("Seçildi")].Pipeline.tolist() == [best["name"]])
            run.event("verify", identical_metrics_and_selection=bool(same))
            run.info(f"Doğrulama yeniden üretimi (MAE, RMSE, seçim aynı mı): {same}")
            if not same:
                raise RuntimeError("Doğrulama sonuçları kayıtlı sonuçlarla uyuşmuyor")
        pd.concat(per_image).to_csv(OUT / "per_image.csv", index=False, float_format="%.4f")
        final = [c for c in cands["candidates"] if c["name"] == best["name"]][0]
        with open(OUT / "selection.json", "w", encoding="utf-8") as f:
            json.dump({"selected": best["name"], "reason": reason, "rule": "min val MAE → RMSE → süre → adım sayısı",
                       "final_spec": final, "baseline_spec": baseline,
                       "scores": [{k: v for k, v in r.items() if k != "desc"} for r in rows]}, f, indent=2, ensure_ascii=False)
        run.event("final_selection", selected=best["name"], reason=reason)
        run.artifact(val_path, "doğrulama tablosu")


if __name__ == "__main__":
    main()
