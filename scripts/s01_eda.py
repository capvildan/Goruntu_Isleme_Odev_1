"""S01 — Veri setinin ön incelemesi (yönerge §2).

- Her iki sekans: kare sayısı, boyut, veri tipi, kare başına yoğunluk istatistikleri, histogramlar.
- Seq 01 (geliştirme sekansı) GT'si: hücre alanı, şekil, parlaklık; temas eden hücre oranı;
  TRA tabanlı hücre sayısının zaman çizelgesi.
- Seq 02 (test sekansı) için **yalnız ham görüntüler** incelenir; etiketler okunmaz (§4, §12).
"""
import _bootstrap  # noqa: F401
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import ndimage as ndi
from skimage.filters import threshold_otsu
from skimage.measure import regionprops

from cellcount import config, io, viz
from cellcount.runlog import RunLogger

OUT = config.RESULTS_DIR / "eda"


def frame_stats(img: np.ndarray) -> dict:
    nz = img[img > 0]
    p = np.percentile(img, [1, 5, 50, 95, 99, 99.9])
    return {
        "min": int(img.min()), "max": int(img.max()), "mean": float(img.mean()), "std": float(img.std()),
        "p1": p[0], "p5": p[1], "p50": p[2], "p95": p[3], "p99": p[4], "p999": p[5],
        "zero_fraction": float((img == 0).mean()),
        "nonzero_mean": float(nz.mean()) if nz.size else 0.0,
        "otsu_threshold": float(threshold_otsu(img)),
        "otsu_fg_fraction": float((img > threshold_otsu(img)).mean()),
    }


def touching_fraction(labels: np.ndarray) -> float:
    """Başka bir hücreyle (1 piksel komşulukta) temas eden hücrelerin oranı."""
    ids = [i for i in np.unique(labels) if i != 0]
    if not ids:
        return 0.0
    touching = 0
    for i in ids:
        m = labels == i
        ring = ndi.binary_dilation(m, iterations=2) & ~m
        neigh = np.unique(labels[ring])
        if np.any((neigh != 0) & (neigh != i)):
            touching += 1
    return touching / len(ids)


def main() -> None:
    viz.apply_style()
    OUT.mkdir(parents=True, exist_ok=True)
    with RunLogger("s01_eda") as run:
        summary, rows, hists = {}, [], {}
        for seq in ("01", "02"):
            frames = io.list_frames(seq)
            first = io.read_image(seq, frames[0])
            h = np.zeros(256, dtype=np.int64)
            for f in frames:
                img = io.read_image(seq, f)
                st = frame_stats(img)
                rows.append({"sequence": seq, "frame": f, **st})
                h += np.bincount(img.ravel(), minlength=256)[:256]
                run.trace(sequence=seq, frame=f, **{k: st[k] for k in ("mean", "p99", "otsu_threshold", "otsu_fg_fraction")})
            hists[seq] = h
            summary[seq] = {"n_frames": len(frames), "first_frame": frames[0], "last_frame": frames[-1],
                            "shape": list(first.shape), "dtype": str(first.dtype)}
            run.info(f"Seq {seq}: {len(frames)} kare, {first.shape}, {first.dtype}")
        stats = pd.DataFrame(rows)
        stats.to_csv(OUT / "frame_intensity_stats.csv", index=False, float_format="%.4f")
        np.savez(OUT / "histograms.npz", **{f"seq{k}": v for k, v in hists.items()})
        for seq in ("01", "02"):
            s = stats[stats.sequence == seq]
            summary[seq].update({
                "global_min": int(s["min"].min()), "global_max": int(s["max"].max()),
                "mean_of_means": float(s["mean"].mean()), "mean_p99": float(s["p99"].mean()),
                "mean_zero_fraction": float(s["zero_fraction"].mean()),
                "mean_otsu_threshold": float(s["otsu_threshold"].mean()),
            })

        # --- Seq 01 GT analizi (geliştirme sekansı) ----------------------------
        tra_counts = []
        for f in io.list_frames("01"):
            tra = io.read_tra("01", f)
            tra_counts.append({"frame": f, "tra_count": int(len(np.unique(tra)) - 1)})
        tra_df = pd.DataFrame(tra_counts)
        tra_df.to_csv(OUT / "seq01_count_timeline.csv", index=False)

        morph_rows, touch_rows = [], []
        seg_frames = io.list_seg_frames("01")
        for f in seg_frames:
            seg = io.read_seg("01", f)
            img = io.read_image("01", f)
            for r in regionprops(seg, intensity_image=img):
                morph_rows.append({"frame": f, "label": r.label, "area": r.area,
                                   "eccentricity": r.eccentricity, "solidity": r.solidity,
                                   "major_axis": r.axis_major_length, "minor_axis": r.axis_minor_length,
                                   "mean_intensity": r.intensity_mean, "max_intensity": r.intensity_max})
            tf = touching_fraction(seg)
            touch_rows.append({"frame": f, "n_cells_seg": int(len(np.unique(seg)) - 1), "touching_fraction": tf})
        morph = pd.DataFrame(morph_rows)
        morph.to_csv(OUT / "cell_morphology_seq01.csv", index=False, float_format="%.4f")
        touch = pd.DataFrame(touch_rows)
        touch.to_csv(OUT / "touching_seq01.csv", index=False, float_format="%.4f")
        summary["seq01_gt"] = {
            "n_seg_frames": len(seg_frames), "n_seg_cells": int(len(morph)),
            "area_median": float(morph.area.median()), "area_p5": float(morph.area.quantile(.05)),
            "area_p95": float(morph.area.quantile(.95)), "area_min": int(morph.area.min()), "area_max": int(morph.area.max()),
            "mean_intensity_median": float(morph.mean_intensity.median()),
            "mean_intensity_p5": float(morph.mean_intensity.quantile(.05)),
            "mean_intensity_p95": float(morph.mean_intensity.quantile(.95)),
            "eccentricity_median": float(morph.eccentricity.median()),
            "touching_fraction_mean": float(touch.touching_fraction.mean()),
            "tra_count_min": int(tra_df.tra_count.min()), "tra_count_max": int(tra_df.tra_count.max()),
            "tra_count_mean": float(tra_df.tra_count.mean()),
        }
        with open(OUT / "dataset_summary.json", "w", encoding="utf-8") as fp:
            json.dump(summary, fp, indent=2, ensure_ascii=False)
        run.event("dataset_summary", **summary)
        run.info(json.dumps(summary["seq01_gt"], ensure_ascii=False))

        # --- Grafikler (veri görüntüsü içermez -> charts) ------------------------
        fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.2))
        for seq, c in (("01", viz.PALETTE["c1"]), ("02", viz.PALETTE["c4"])):
            s = stats[stats.sequence == seq]
            axes[0].plot(s.frame, s["mean"], color=c, label=f"Seq {seq}")
            axes[1].plot(s.frame, s["p99"], color=c, label=f"Seq {seq}")
            axes[2].plot(s.frame, s["otsu_threshold"], color=c, label=f"Seq {seq}")
        for ax, t in zip(axes, ("Ortalama yoğunluk", "99. persentil", "Otsu eşiği")):
            ax.set_title(t); ax.set_xlabel("Kare (t)")
        axes[0].legend()
        viz.save(fig, config.CHARTS_DIR / "eda_intensity_timeline")

        fig, ax = plt.subplots(figsize=(3.5, 2.3))
        for seq, c in (("01", viz.PALETTE["c1"]), ("02", viz.PALETTE["c4"])):
            h = hists[seq] / hists[seq].sum()
            ax.semilogy(np.arange(256), np.maximum(h, 1e-9), color=c, label=f"Seq {seq}")
        ax.set_xlabel("Gri seviye"); ax.set_ylabel("Olasılık (log)"); ax.set_title("Ortalama histogram")
        ax.set_xlim(0, 255); ax.set_ylim(1e-7, 1); ax.legend()
        viz.save(fig, config.CHARTS_DIR / "eda_histograms")

        fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.0))
        axes[0].hist(morph.area, bins=40, color=viz.PALETTE["c2"]); axes[0].set_title("Hücre alanı (px)")
        axes[1].hist(morph.mean_intensity, bins=40, color=viz.PALETTE["c3"]); axes[1].set_title("Ort. parlaklık")
        axes[2].hist(morph.eccentricity, bins=30, color=viz.PALETTE["c5"]); axes[2].set_title("Eksantriklik")
        axes[3].scatter(morph.area, morph.mean_intensity, s=3, alpha=.5, color=viz.PALETTE["c1"], lw=0)
        axes[3].set_title("Alan – parlaklık"); axes[3].set_xlabel("Alan"); axes[3].set_ylabel("Parlaklık")
        viz.save(fig, config.CHARTS_DIR / "eda_cell_morphology")

        fig, ax = plt.subplots(figsize=(3.5, 2.1))
        ax.plot(tra_df.frame, tra_df.tra_count, color=viz.PALETTE["gt"])
        ax.set_xlabel("Kare (t)"); ax.set_ylabel("TRA hücre sayısı"); ax.set_title("Seq 01 referans sayım zaman çizelgesi")
        viz.save(fig, config.CHARTS_DIR / "eda_seq01_counts")

        # --- Örnek görüntüler ve zorluklar (veri görüntüsü -> private) ----------
        f01, f02 = 0, 0
        img01, img02 = io.read_image("01", f01), io.read_image("02", f02)
        fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.0))
        viz.show_gray(axes[0], img01, "Seq 01, t000 (p99.5 ölçek)")
        viz.show_gray(axes[1], img02, "Seq 02, t000 (p99.5 ölçek)")
        viz.show_gray(axes[2], np.log1p(img01.astype(float)), "Seq 01, log ölçek", None)
        viz.show_gray(axes[3], np.log1p(img02.astype(float)), "Seq 02, log ölçek", None)
        viz.save(fig, config.PRIVATE_FIG_DIR / "eda_examples")
        for name, path in [("frame_intensity_stats", OUT / "frame_intensity_stats.csv"),
                           ("cell_morphology", OUT / "cell_morphology_seq01.csv"),
                           ("summary", OUT / "dataset_summary.json")]:
            run.artifact(path, name)


if __name__ == "__main__":
    main()
