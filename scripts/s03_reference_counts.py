"""S03 — Geliştirme ve doğrulama referans hücre sayıları (yönerge §4).

Yalnız Seq 01 (dev + val) TRA etiketleri okunur. Test referansları bu adımda OKUNMAZ.
Her kare için TRA etiketleri görüntü üzerine bindirilerek görsel kontrol panosu üretilir.
"""
import _bootstrap  # noqa: F401

import matplotlib.pyplot as plt
import numpy as np

from cellcount import config, io, viz
from cellcount.reference import dev_val_reference_counts, load_selected
from cellcount.runlog import RunLogger

OUT = config.RESULTS_DIR / "reference"


def main() -> None:
    viz.apply_style()
    OUT.mkdir(parents=True, exist_ok=True)
    with RunLogger("s03_reference_counts") as run:
        sel = load_selected()
        ref = dev_val_reference_counts(sel)
        ref.to_csv(OUT / "dev_val_reference.csv", index=False)
        run.artifact(OUT / "dev_val_reference.csv", "dev/val referans sayıları")
        for _, r in ref.iterrows():
            run.event("reference", frame=r.frame, group=r.group, ref_count=r.ref_count,
                      min_marker_area=r.min_marker_area)
        run.info(ref[["group", "frame", "ref_count", "min_marker_area"]].to_string(index=False))

        # Kenara değen ve küçük işaretçiler (belirsizlik notları için)
        notes = []
        for _, r in ref.iterrows():
            tra = io.read_tra("01", r.frame)
            border_ids = np.unique(np.concatenate([tra[0], tra[-1], tra[:, 0], tra[:, -1]]))
            border_ids = border_ids[border_ids > 0]
            areas = np.bincount(tra.ravel())
            small = [int(i) for i in np.unique(tra) if i > 0 and areas[i] < 500]
            notes.append({"frame": int(r.frame), "group": r.group, "n_border": int(border_ids.size),
                          "small_markers(<500px)": small})
        border_total = sum(n["n_border"] for n in notes)
        with open(OUT / "reference_notes.md", "w", encoding="utf-8") as f:
            f.write("# Referans sayım notları\n\n")
            f.write("- Kaynak: `01_GT/TRA/man_trackXXX.tif` (Seq 01; yalnız geliştirme ve doğrulama kareleri).\n")
            f.write("- Yöntem: 0 hariç benzersiz pozitif etiket kimliği sayısı.\n")
            f.write("- TRA etiketleri GOWT1'de hücre çekirdeğini kabaca kaplayan işaretçilerdir; her hücre için tam bir\n"
                    "  segmentasyon değildir. Bu nedenle sayım için güvenilir, piksel doğruluğu için değildir.\n")
            f.write("- Kenara değen hücreler TRA'da sayılmıştır; bu nedenle pipeline'larda kenar nesneleri atılmaz.\n")
            f.write(f"- 15 karede toplam {border_total} kenar hücresi var; görüntü dışına kısmen taşan hücreler\n"
                    "  sayıma dahildir ancak küçük göründükleri için min. alan eşiğiyle kaybolma riski taşır.\n")
            f.write("- Tüm 15 kare için TRA etiketi mevcuttur (kapsanmayan kare yok).\n\n")
            f.write("| Kare | Grup | Referans | Kenar hücresi | Küçük işaretçiler (<500 px) |\n|---|---|---|---|---|\n")
            for n, (_, r) in zip(notes, ref.iterrows()):
                f.write(f"| {n['frame']} | {n['group']} | {r.ref_count} | {n['n_border']} | {n['small_markers(<500px)'] or '-'} |\n")
        run.event("reference_notes", border_total=border_total, notes=notes)

        # Görsel kontrol panosu (veri görüntüsü -> private)
        fig, axes = plt.subplots(3, 5, figsize=(10, 6.3))
        for ax, (_, r) in zip(axes.ravel(), ref.iterrows()):
            img = io.read_image("01", r.frame)
            tra = io.read_tra("01", r.frame)
            ax.imshow(viz.label_overlay(img, tra, alpha=0.35))
            ax.set_title(f"{'DEV' if r.group == 'development' else 'VAL'} t{r.frame:03d} · TRA={r.ref_count}", fontsize=7)
            ax.axis("off")
        fig.suptitle("Referans sayım görsel kontrolü — TRA etiketleri bindirilmiş (Seq 01)", fontsize=9, x=0.01, ha="left")
        viz.save(fig, config.PRIVATE_FIG_DIR / "reference_check_dev_val", pdf=False)

        # Grafik: referans sayıları
        fig, ax = plt.subplots(figsize=(3.5, 2.0))
        d = ref.sort_values("frame")
        ax.bar(d.frame.astype(str), d.ref_count, color=[viz.GROUP_COLORS[g] for g in d.group])
        ax.set_ylim(15, d.ref_count.max() + 2); ax.set_xlabel("Kare (Seq 01)"); ax.set_ylabel("Referans sayı")
        ax.set_title("Geliştirme (mavi) ve doğrulama (turuncu) referansları")
        ax.tick_params(axis="x", rotation=90)
        viz.save(fig, config.CHARTS_DIR / "reference_counts_dev_val")


if __name__ == "__main__":
    main()
