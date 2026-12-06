"""S11 — Tüm geliştirme (ve doğrulama) görüntülerinin görsel incelemesi (yönerge §10.6).

Her dev/val karesi için: orijinal, baseline etiketleri ve nihai pipeline etiketleri; TRA referans
merkezleri (yeşil = bulundu, kırmızı = kaçırıldı) işaretlenir. Kare başına bir pano ve tüm dev
karelerini içeren bir özet pano üretilir. Veri görüntüsü içerdiğinden ``figures/private/dev_review``.
"""
import _bootstrap  # noqa: F401
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from skimage.measure import regionprops

from cellcount import config, ops, viz
from cellcount.evaluate import cached_image, cached_tra
from cellcount.metrics import object_errors
from cellcount.pipeline import run_pipeline
from cellcount.runlog import RunLogger

OUT = config.PRIVATE_FIG_DIR / "dev_review"


def draw(ax, img, labels, gt, title):
    ax.imshow(viz.label_overlay(img, labels, alpha=0.35))
    for r in regionprops(gt):
        cy, cx = map(int, r.centroid)
        hit = (labels[gt == r.label] > 0).any()
        ax.plot(cx, cy, "o" if hit else "x", ms=2.5 if hit else 4, color="#22C55E" if hit else "#EF4444", mew=1)
    ax.set_title(title, fontsize=6.5, loc="center")
    ax.axis("off")


def main() -> None:
    viz.apply_style()
    OUT.mkdir(parents=True, exist_ok=True)
    fp = json.load(open(config.FINAL_PIPELINE_JSON, encoding="utf-8"))
    hm = fp["hist_match_reference"]
    ops.set_hist_match_reference(hm, cached_image("01", int(hm.split("t")[-1])))
    refs = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv", dtype={"sequence": str})
    with RunLogger("s11_dev_review") as run:
        rows = []
        summary_fig, saxes = plt.subplots(2, 5, figsize=(10, 4.6))
        dev_i = 0
        for _, r in refs.iterrows():
            img, gt = cached_image("01", int(r.frame)), cached_tra("01", int(r.frame))
            rb, rf = run_pipeline(fp["baseline"], img), run_pipeline(fp["final_pipeline"], img)
            eb, ef = object_errors(rb["labels"], gt), object_errors(rf["labels"], gt)
            tag = "DEV" if r.group == "development" else "VAL"
            fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.6))
            viz.show_gray(axes[0], img, f"{tag} t{r.frame:03d} · referans {r.ref_count}")
            draw(axes[1], img, rb["labels"], gt, f"Baseline: {rb['count']} (kaçırma {eb['miss']}, parça {eb['split_fp']})")
            draw(axes[2], img, rf["labels"], gt, f"Nihai: {rf['count']} (kaçırma {ef['miss']}, parça {ef['split_fp']})")
            viz.save(fig, OUT / f"{tag.lower()}_t{r.frame:03d}", pdf=False)
            if tag == "DEV":
                draw(saxes.ravel()[dev_i], img, rf["labels"], gt, f"t{r.frame:03d}: nihai {rf['count']} / ref {r.ref_count}")
                dev_i += 1
            rows.append({"group": r.group, "frame": int(r.frame), "ref": int(r.ref_count), "baseline": rb["count"],
                         "final": rf["count"], **{f"final_{k}": v for k, v in ef.items() if k in ("miss", "split_fp", "spurious_fp", "merge_loss", "f1")}})
            run.event("visual_review", **rows[-1])
        summary_fig.suptitle("Tüm geliştirme kareleri — nihai pipeline etiketleri (yeşil ● bulunan, kırmızı × kaçırılan TRA hücresi)",
                             fontsize=8, x=0.01, ha="left")
        summary_fig.subplots_adjust(left=0.01, right=0.99, bottom=0.01, top=0.88, wspace=0.03, hspace=0.14)
        viz.save(summary_fig, OUT / "dev_all_final", pdf=False)
        pd.DataFrame(rows).to_csv(config.RESULTS_DIR / "experiments" / "visual_review_dev_val.csv", index=False, float_format="%.4f")
        run.info(f"{len(rows)} kare için inceleme panosu üretildi: {OUT}")


if __name__ == "__main__":
    main()
