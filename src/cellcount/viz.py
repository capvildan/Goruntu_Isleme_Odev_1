"""Ortak görselleştirme stili ve yardımcıları.

Tüm grafikler aynı paleti ve tipografiyi kullanır; PNG (300 dpi) + PDF (vektör) kaydedilir.
Veri görüntüsü içeren şekiller ``figures/private`` altına yazılmalıdır (yönerge §18.5).
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

# Sade, yüksek kontrastlı, renk körlüğüne duyarlı palet
PALETTE = {
    "ink": "#1F2937",
    "muted": "#6B7280",
    "grid": "#E5E7EB",
    "gt": "#111827",        # gerçek sayı
    "baseline": "#E4572E",  # baseline
    "final": "#2563EB",     # nihai pipeline
    "c1": "#2563EB", "c2": "#0D9488", "c3": "#F59E0B", "c4": "#DB2777",
    "c5": "#7C3AED", "c6": "#65A30D", "c7": "#0EA5E9", "c8": "#E4572E",
}
CYCLE = [PALETTE[k] for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8")]
STAGE_COLORS = {
    "baseline": "#6B7280", "intensity": "#0D9488", "filter": "#2563EB", "segmentation": "#7C3AED",
    "morphology": "#F59E0B", "splitting": "#DB2777", "pipeline": "#111827",
}
GROUP_COLORS = {"development": "#2563EB", "validation": "#F59E0B", "test": "#DB2777"}


def apply_style() -> None:
    plt.rcParams.update({
        "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
        "font.family": "DejaVu Sans", "font.size": 8.5, "axes.titlesize": 9.5, "axes.titleweight": "bold",
        "axes.labelsize": 8.5, "axes.labelcolor": PALETTE["ink"], "axes.edgecolor": "#9CA3AF",
        "axes.linewidth": 0.7, "axes.spines.top": False, "axes.spines.right": False,
        "axes.grid": True, "grid.color": PALETTE["grid"], "grid.linewidth": 0.6, "axes.axisbelow": True,
        "axes.prop_cycle": matplotlib.cycler(color=CYCLE), "xtick.color": PALETTE["ink"],
        "ytick.color": PALETTE["ink"], "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
        "legend.fontsize": 7.5, "legend.frameon": False, "lines.linewidth": 1.6,
        "image.cmap": "gray", "axes.titlelocation": "left",
    })


def save(fig, path: Path | str, pdf: bool = True) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"))
    if pdf:  # sabit meta veri: yeniden üretimde PDF'ler gereksiz yere değişmesin
        fig.savefig(path.with_suffix(".pdf"), metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    return path.with_suffix(".png")


def show_gray(ax, img: np.ndarray, title: str = "", vmax_pct: float | None = 99.5) -> None:
    """Görüntüyü gösterir; floresan görüntüler için percentile tabanlı görüntüleme ölçeği."""
    vmax = np.percentile(img, vmax_pct) if vmax_pct else None
    ax.imshow(img, cmap="gray", vmin=0, vmax=vmax if vmax and vmax > 0 else None, interpolation="nearest")
    ax.set_title(title, fontsize=7.5, loc="left")
    ax.set_xticks([]); ax.set_yticks([]); ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(False)


def label_overlay(img: np.ndarray, labels: np.ndarray, alpha: float = 0.45, seed: int = 7) -> np.ndarray:
    """Etiket görüntüsünü renkli olarak gri görüntü üzerine bindirir (RGB float)."""
    from skimage.color import label2rgb
    from skimage.segmentation import find_boundaries
    base = img.astype(float)
    p = np.percentile(base, 99.5) or 1.0
    base = np.clip(base / p, 0, 1)
    rgb = label2rgb(labels, image=base, alpha=alpha, bg_label=0, image_alpha=1.0,
                    colors=None, saturation=0.9)
    b = find_boundaries(labels, mode="outer")
    rgb[b] = (1.0, 1.0, 0.2)
    return rgb
