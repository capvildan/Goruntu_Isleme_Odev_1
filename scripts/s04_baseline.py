"""S04 — Baseline yöntemi (yönerge §5).

Gri okuma → Otsu → bağlı bileşen etiketleme → sayım → görselleştirme.
Sabit minimum nesne alanı yalnız geliştirme kümesinde sweep ile belirlenir
(en düşük dev MAE; eşitlikte küçük eşik). Sonuç ``config/baseline_fixed.json``'a yazılır ve
bundan sonra değiştirilmez.
"""
import _bootstrap  # noqa: F401
import json
import sys

import matplotlib.pyplot as plt
import pandas as pd

from cellcount import config, viz
from cellcount.evaluate import cached_image, evaluate
from cellcount.pipeline import run_pipeline
from cellcount.reference import load_selected
from cellcount.runlog import RunLogger

MIN_AREAS = [0, 10, 25, 50, 100, 200, 400, 800]


def baseline_spec(min_area: int) -> dict:
    return {"name": "Baseline", "steps": [{"op": "to_float"}, {"op": "threshold_otsu"}, {"op": "label"},
                                          {"op": "count", "params": {"min_area": int(min_area)}}]}


def main() -> None:
    viz.apply_style()
    fixed_path = config.CONFIG_DIR / "baseline_fixed.json"
    verify = fixed_path.exists() and "--force" not in sys.argv  # baseline bir kez sabitlenir; sonra yalnız doğrulanır
    out = config.RESULTS_DIR / "sweeps" / ("rerun" if verify else "")
    out.mkdir(parents=True, exist_ok=True)
    refs = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv", dtype={"sequence": str})
    dev = refs[refs.group == "development"]
    with RunLogger("s04_baseline", params={"min_area_grid": MIN_AREAS}) as run:
        rows = []
        for a in MIN_AREAS:
            df, m = evaluate(baseline_spec(a), dev, run, exp_id=f"BL_minA{a}", trace_steps=False)
            rows.append({"min_area": a, **m})
            run.event("sweep_point", sweep="baseline_min_area", min_area=a, MAE=m["MAE"], Bias=m["Bias"])
            run.info(f"min_area={a:4d}  dev MAE={m['MAE']:.2f}  Bias={m['Bias']:+.2f}")
        sweep = pd.DataFrame(rows)
        sweep.to_csv(out / "baseline_min_area.csv", index=False, float_format="%.4f")
        best = sweep.sort_values(["MAE", "RMSE", "min_area"]).iloc[0]
        spec = baseline_spec(int(best.min_area))
        spec["selected_by"] = "geliştirme MAE (s04 sweep)"
        if verify:
            old = json.load(open(fixed_path, encoding="utf-8"))
            same = old["steps"] == spec["steps"]
            run.event("verify", identical_baseline=same)
            run.info(f"Baseline yeniden üretimi aynı mı: {same}")
            if not same:
                raise RuntimeError("Yeniden hesaplanan baseline kayıtlı baseline ile uyuşmuyor")
        else:
            with open(fixed_path, "w", encoding="utf-8") as f:
                json.dump(spec, f, indent=2, ensure_ascii=False)
        run.event("baseline_fixed", spec=spec, dev_MAE=float(best.MAE))
        run.info(f"Baseline sabitlendi: min_area={int(best.min_area)} (dev MAE={best.MAE:.2f})")

        df_dev, m_dev = evaluate(spec, dev, run, exp_id="E00")
        df_dev.to_csv(out / "baseline_dev_per_image.csv", index=False, float_format="%.4f")

        # Sweep grafiği
        fig, ax = plt.subplots(figsize=(3.4, 2.1))
        ax.plot(sweep.min_area.astype(str), sweep.MAE, marker="o", color=viz.STAGE_COLORS["baseline"], label="MAE")
        ax.plot(sweep.min_area.astype(str), sweep.Bias, marker="s", ls="--", color=viz.PALETTE["c8"], label="Bias")
        ax.axhline(0, color=viz.PALETTE["muted"], lw=0.6)
        ax.set_xlabel("Min. nesne alanı (px)"); ax.set_ylabel("Sayım hatası (dev)")
        ax.set_title("Baseline (Otsu+CCL): min. alan sweep"); ax.legend()
        viz.save(fig, config.CHARTS_DIR / "baseline_min_area_sweep")

        # Görselleştirme (veri görüntüsü -> private)
        fr = int(dev.frame.iloc[0])
        img = cached_image("01", fr)
        res = run_pipeline(spec, img, keep=True)
        mask = [x for s, op, x in res["intermediates"] if s["op"] == "threshold_otsu"][0]
        fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6))
        viz.show_gray(axes[0], img, f"Orijinal (Seq 01, t{fr:03d})")
        viz.show_gray(axes[1], mask.astype(float), "Otsu ikili maske", None)
        axes[2].imshow(viz.label_overlay(img, res["labels"])); axes[2].axis("off")
        axes[2].set_title(f"CCL, min alan={spec['steps'][-1]['params']['min_area']} px → {res['count']} nesne "
                          f"(ref {int(dev.ref_count.iloc[0])})", fontsize=7.5, loc="left")
        viz.save(fig, config.PRIVATE_FIG_DIR / "baseline_example")


if __name__ == "__main__":
    main()
