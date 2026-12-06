"""S09 — Rapor şekilleri, grafikler ve LaTeX tabloları.

Veri görüntüsü içermeyen grafikler ``figures/charts`` ve ``figures/diagrams`` (repo),
veri görüntüsü içeren şekiller ``figures/private`` (git dışı) altına yazılır.
LaTeX tabloları ``report/generated/*.tex`` olarak üretilir; rapordaki sayılar elle yazılmaz.
Bu script test referanslarını yalnız s08 çıktılarından (test_results.csv vb.) okur.
"""
import _bootstrap  # noqa: F401
import json

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from skimage.segmentation import find_boundaries

from cellcount import config, io, lock, ops, viz
from cellcount.evaluate import cached_image
from cellcount.pipeline import describe, normalize_spec, run_pipeline
from cellcount.reference import load_selected
from cellcount.runlog import RunLogger

C, P, G = config.CHARTS_DIR, config.PRIVATE_FIG_DIR, config.REPORT_GEN_DIR
STAGE_TR = {"baseline": "Baseline", "yoğunluk": "Yoğunluk", "filtre": "Filtre", "segmentasyon": "Segmentasyon",
            "morfoloji": "Morfoloji", "ayırma": "Ayırma", "min alan": "Min. alan", "aday pipeline": "Aday"}
STAGE_COL = {"baseline": viz.STAGE_COLORS["baseline"], "yoğunluk": viz.STAGE_COLORS["intensity"],
             "filtre": viz.STAGE_COLORS["filter"], "segmentasyon": viz.STAGE_COLORS["segmentation"],
             "morfoloji": viz.STAGE_COLORS["morphology"], "ayırma": viz.STAGE_COLORS["splitting"],
             "min alan": "#0EA5E9", "aday pipeline": viz.STAGE_COLORS["pipeline"]}


# =============================================================================
# Yardımcılar
# =============================================================================
def tex_escape(s) -> str:
    s = str(s)
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"), ("#", r"\#"),
                 ("_", r"\_"), ("{", r"\{"), ("}", r"\}"), ("~", r"\textasciitilde{}"), ("^", r"\^{}")]:
        s = s.replace(a, b)
    return s.replace("→", r"$\rightarrow$").replace("×", r"$\times$").replace("✓", r"\checkmark{}").replace("–", "--")


def write_tex(name: str, content: str) -> None:
    G.mkdir(parents=True, exist_ok=True)
    (G / f"{name}.tex").write_text(content, encoding="utf-8")


def fmt(x, nd=2):
    return f"{x:.{nd}f}"


def crop_box(frame_seq: str, frame: int, size: int = 380):
    """İki hücrenin birbirine en yakın olduğu bölgeyi kırpma kutusu olarak döndürür (yalnız dev etiketleri)."""
    tra = io.read_tra(frame_seq, frame)
    img = cached_image(frame_seq, frame)
    from skimage.measure import regionprops
    props = regionprops(tra, intensity_image=img)
    med = np.median([r.intensity_mean for r in props])
    cs = np.array([r.centroid for r in props if r.intensity_mean >= 0.6 * med])  # tipik parlaklıktaki hücreler
    d = np.linalg.norm(cs[:, None] - cs[None], axis=-1) + np.eye(len(cs)) * 1e9
    i, j = np.unravel_index(np.argmin(d), d.shape)
    cy, cx = ((cs[i] + cs[j]) / 2).astype(int)
    y0 = int(np.clip(cy - size // 2, 0, tra.shape[0] - size))
    x0 = int(np.clip(cx - size // 2, 0, tra.shape[1] - size))
    return slice(y0, y0 + size), slice(x0, x0 + size)


# =============================================================================
# Şekil 1 ve metodoloji diyagramları (veri içermez)
# =============================================================================
def draw_flow(ax, boxes, colors, y=0.5, h=0.62, title=None, sub=None):
    n = len(boxes)
    w = 0.86 / n
    gap = (1 - w * n) / (n + 1)
    xs = []
    for k, (head, body) in enumerate(boxes):
        x = gap + k * (w + gap)
        xs.append(x)
        ax.add_patch(FancyBboxPatch((x, y - h / 2), w, h, boxstyle="round,pad=0.004,rounding_size=0.018",
                                    fc=colors[k] + "1A", ec=colors[k], lw=1.2))
        ax.add_patch(FancyBboxPatch((x, y + h / 2 - 0.16), w, 0.16, boxstyle="round,pad=0.004,rounding_size=0.018",
                                    fc=colors[k], ec=colors[k], lw=1.2))
        ax.text(x + w / 2, y + h / 2 - 0.08, head, ha="center", va="center", color="white", fontsize=6.4, fontweight="bold")
        ax.text(x + w / 2, y - 0.07, body, ha="center", va="center", color=viz.PALETTE["ink"], fontsize=6.4, linespacing=1.35)
        if k:
            ax.add_patch(FancyArrowPatch((xs[k - 1] + w + 0.002, y), (x - 0.002, y), arrowstyle="-|>",
                                         mutation_scale=9, color=viz.PALETTE["muted"], lw=1.0))
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")


def fig1_flow(final_spec):
    spec = normalize_spec(final_spec)
    kind_color = {"input": "#475569", "intensity": viz.STAGE_COLORS["intensity"], "filter": viz.STAGE_COLORS["filter"],
                  "segmentation": viz.STAGE_COLORS["segmentation"], "morphology": viz.STAGE_COLORS["morphology"],
                  "splitting": viz.STAGE_COLORS["splitting"], "count": "#111827"}
    kind_tr = {"input": "Giriş", "intensity": "Yoğunluk", "filter": "Filtre", "segmentation": "Segmentasyon",
               "morphology": "Morfoloji", "splitting": "Ayırma", "count": "Sayım"}
    boxes, cols = [], []
    for s in spec["steps"]:
        op = ops.OPS[s["op"]]
        if s["op"] in ("identity", "no_filter"):
            continue
        p = s.get("params", {})
        short = {"hist_equalize": "Histogram\neşitleme", "threshold_adaptive": "Adaptif eşik",
                 "watershed_split": "Mesafe dön.\n+ watershed", "count": "CCL sayım", "fill_holes": "Delik\ndoldurma",
                 "opening": "Açma (disk)", "label": "8-komşu CCL"}
        alias = {"block_size": "blok", "min_distance": "min_dist", "min_area": "min alan", "radius": "r"}
        body = short.get(s["op"], op.label_tr)
        if p:
            body += "\n" + "\n".join(f"{alias.get(k, k)}={v}" for k, v in p.items() if k != "method") + (f"\n({p['method']})" if "method" in p else "")
        if s["op"] == "to_float":
            body = "uint8 TIFF\n→ float\n[0, 1]"
        boxes.append((kind_tr[op.kind], body)); cols.append(kind_color[op.kind])
    fig, ax = plt.subplots(figsize=(7.16, 1.55))
    draw_flow(ax, boxes, cols)
    fig.text(0.01, 0.97, f"Nihai pipeline ({final_spec['name']}) — her görüntü için otomatik ve sabit parametreli",
             fontsize=8, fontweight="bold", color=viz.PALETTE["ink"], va="top")
    viz.save(fig, config.DIAGRAMS_DIR / "fig1_final_pipeline_flow")


def fig_methodology():
    boxes = [("Veri", "CTC Fluo-N2DH-GOWT1\neğitim arşivi\nSeq 01 + Seq 02"),
             ("Seçim", "seed 31027\n10 dev + 5 val (01)\n3×5 test (02)"),
             ("Geliştirme", "baseline +\n≥10 kontrollü deney\ntek faktör, dev MAE"),
             ("Doğrulama", "3 aday pipeline\nMAE→RMSE→süre\nnihai seçim"),
             ("Kilit", "final_pipeline.json\ntest_predictions_\nlocked.csv (commit)"),
             ("Test", "referanslar okunur\nMAE, RMSE, Bias,\nExact, zamansal")]
    cols = ["#475569", viz.GROUP_COLORS["development"], viz.STAGE_COLORS["filter"], viz.GROUP_COLORS["validation"],
            "#111827", viz.GROUP_COLORS["test"]]
    fig, ax = plt.subplots(figsize=(7.16, 1.45))
    draw_flow(ax, boxes, cols)
    viz.save(fig, config.DIAGRAMS_DIR / "methodology_flow")


# =============================================================================
# Şekil 2 — yoğunluk dönüşümleri + histogramlar
# =============================================================================
def fig2_intensity(dev_frame, hm_key, crop):
    img = ops.to_float(cached_image("01", dev_frame))
    variants = [("Orijinal", img),
                ("Kontrast germe\np1–p99.5", ops.contrast_stretch(img, 1.0, 99.5)),
                ("Histogram eşitleme\n256 bin", ops.hist_equalize(img)),
                ("CLAHE\nclip=0.01, k=128", ops.clahe(img, 0.01, 128)),
                (f"Histogram eşleme\nref={hm_key} (dev)", ops.hist_match(img, hm_key)),
                ("Gamma\nγ=0.5", ops.gamma(img, 0.5))]
    fig, axes = plt.subplots(2, 6, figsize=(7.16, 2.9), gridspec_kw={"height_ratios": [1.15, 0.8]})
    for k, (name, x) in enumerate(variants):
        ax = axes[0, k]
        ax.imshow(x[crop], cmap="gray", vmin=0, vmax=1 if k else np.percentile(img, 99.7))
        ax.set_title(name, fontsize=6.3, loc="center"); ax.axis("off")
        h = axes[1, k]
        h.hist(x.ravel()[::7], bins=64, range=(0, 1), color=viz.STAGE_COLORS["intensity"], log=True, lw=0)
        h.set_xlim(0, 1); h.set_xticks([0, 0.5, 1]); h.tick_params(labelsize=5.5); h.set_yticks([]) if k else h.set_ylabel("piksel (log)", fontsize=6)
        h.set_xlabel("yoğunluk", fontsize=6)
    fig.suptitle(f"Seq 01 t{dev_frame:03d} (dev) — yoğunluk dönüşümleri (üst: aynı kırpılmış bölge) ve histogramları (alt, log)",
                 fontsize=7.5, x=0.01, ha="left", y=1.0)
    for k in range(6):
        axes[1, k].set_xticklabels(["0", "0.5", "1"])
    fig.tight_layout(pad=0.3, w_pad=0.9, h_pad=0.4)
    viz.save(fig, P / "fig2_intensity_transforms")


# =============================================================================
# Şekil 3 — segmentasyon ve morfoloji karşılaştırması
# =============================================================================
def fig3_seg_morph(dev_frame, A_spec, crop, exp):
    img = cached_image("01", dev_frame)
    spec = normalize_spec(A_spec)
    # A'nın segmentasyon öncesi kısmı
    pre_steps = []
    for s in spec["steps"]:
        if ops.OPS[s["op"]].kind == "segmentation":
            break
        pre_steps.append(s)
    x = img
    for s in pre_steps:
        x = ops.OPS[s["op"]].fn(x, **s.get("params", {}))
    seg_row = exp[exp["Aşama"] == "segmentasyon"]
    fixed_t = json.loads(seg_row[seg_row["Segment."] == "Sabit eşik"].steps_json.iloc[0])
    t = [s for s in fixed_t if s["op"] == "threshold_fixed"][0]["params"]["t"]
    a_seg = [s for s in spec["steps"] if ops.OPS[s["op"]].kind == "segmentation"][0]
    segs = [(f"Sabit eşik\nt={t}", ops.threshold_fixed(x, t)),
            ("Otsu", ops.threshold_otsu(x)),
            (f"Adaptif Gauss\nb={a_seg['params'].get('block_size', 151)}, c={a_seg['params'].get('c', '')}",
             ops.threshold_adaptive(x, a_seg["params"].get("block_size", 151), a_seg["params"].get("c", 0.05))),
            ("K-means\nk=3", ops.kmeans(x, 3, 2))]
    base = segs[2][1] if a_seg["op"] == "threshold_adaptive" else ops.OPS[a_seg["op"]].fn(x, **a_seg.get("params", {}))
    morphs = [("Morf. yok", base), ("Erozyon r=3", ops.erosion(base, 3)), ("Genişleme r=3", ops.dilation(base, 3)),
              ("Açma r=3", ops.opening(base, 3)), ("Kapama r=3", ops.closing(base, 3)),
              ("Açma r3→Kapama r3", ops.closing(ops.opening(base, 3), 3))]
    opened = ops.fill_holes(ops.opening(base, 3))
    ccl = ops.count(ops.label(opened), 100)
    ws_p = [s for s in spec["steps"] if s["op"] == "watershed_split"]
    md = ws_p[0]["params"]["min_distance"] if ws_p else 25
    wsl = ops.count(ops.watershed_split(opened, md), 100)
    fig, axes = plt.subplots(2, 6, figsize=(7.16, 3.0))
    for k, (n, m) in enumerate(segs):
        axes[0, k].imshow(m[crop], cmap="gray", vmin=0, vmax=1); axes[0, k].set_title(f"{n}", fontsize=6.2, loc="center")
    axes[0, 4].imshow(viz.label_overlay(img, ccl)[crop]); axes[0, 4].set_title(f"Açma r=3+DD+CCL\nmin alan 100: {len(np.unique(ccl[crop]))-1} nesne", fontsize=6.2, loc="center")
    axes[0, 5].imshow(viz.label_overlay(img, wsl)[crop]); axes[0, 5].set_title(f"DT+watershed md={md}\nmin alan 100: {len(np.unique(wsl[crop]))-1} nesne", fontsize=6.2, loc="center")
    for k, (n, m) in enumerate(morphs):
        axes[1, k].imshow(m[crop], cmap="gray", vmin=0, vmax=1)
    for a in axes.ravel():
        a.axis("off")
    for k, (n, _) in enumerate(morphs):
        axes[1, k].set_title(n, fontsize=6.2, loc="center")
    pre_txt = " → ".join(ops.OPS[s["op"]].label_tr for s in pre_steps if s["op"] not in ("to_float", "identity", "no_filter")) or "yok"
    fig.suptitle(f"Seq 01 t{dev_frame:03d} (dev), ön işleme: {pre_txt}. Üst: segmentasyon yöntemleri ve ayırma; "
                 f"alt: {segs[2][0].splitlines()[0]} maskesi üzerinde morfoloji", fontsize=7, x=0.01, ha="left", y=0.995)
    fig.tight_layout(pad=0.3, w_pad=0.2, h_pad=1.0, rect=(0, 0, 1, 0.95)); fig.subplots_adjust(hspace=0.32)
    viz.save(fig, P / "fig3_segmentation_morphology")


# =============================================================================
# Ek şekil — filtre karşılaştırması (aynı kare, deney tanımları birebir)
# =============================================================================
def fig_filters(dev_frame, crop, ref_count):
    specs = json.load(open(config.RESULTS_DIR / "experiments" / "specs.json", encoding="utf-8"))
    exp = pd.read_csv(config.EXPERIMENTS_CSV).set_index("Deney ID")
    ids = ["E07", "E08", "E09", "E10", "E11", "E12", "E13", "E14", "E15"]
    names = {"E07": "Filtre yok", "E08": "Gauss 3×3", "E09": "Gauss 5×5", "E10": "Gauss 9×9", "E11": "Medyan 3×3",
             "E12": "Medyan 5×5", "E13": "Bilateral\nd=9", "E14": "Laplace\nkeskinleştirme", "E15": "Gauss 5\n+ USM"}
    img = cached_image("01", dev_frame)
    fig, axes = plt.subplots(2, len(ids), figsize=(7.16, 2.9))
    for k, eid in enumerate(ids):
        res = run_pipeline(specs[eid], img, keep=True)
        filt = [x for s, op, x in res["intermediates"] if op.kind == "filter"][-1]
        axes[0, k].imshow(filt[crop], cmap="gray", vmin=0, vmax=1)
        axes[0, k].set_title(f"{eid}\n{names[eid]}" if "\n" not in names[eid] else f"{eid}: {names[eid]}", fontsize=5.3, loc="center")
        axes[1, k].imshow(viz.label_overlay(img, res["labels"])[crop])
        axes[1, k].set_title(f"sayım {res['count']} / ref {ref_count}\ndev MAE {exp.loc[eid, 'Count MAE']:.2f}", fontsize=5.4, loc="center")
        for a in axes[:, k]:
            a.axis("off")
    fig.suptitle(f"Filtre karşılaştırması — Seq 01 t{dev_frame:03d} (dev), HE sonrası. Üst: filtrelenmiş görüntü (kırpıntı);\n"
                 "alt: aynı deney konfigürasyonunun sayım çıktısı (Otsu, açma r=3, delik doldurma, CCL, min alan 100)",
                 fontsize=6.4, x=0.01, ha="left", y=0.995)
    fig.subplots_adjust(left=0.005, right=0.995, bottom=0.01, top=0.78, wspace=0.04, hspace=0.42)
    viz.save(fig, P / "fig_filter_comparison")


# =============================================================================
# Şekil 4 — nihai pipeline aşama aşama
# =============================================================================
def fig4_stages(dev_frame, final_spec, crop, ref_count):
    img = cached_image("01", dev_frame)
    res = run_pipeline(final_spec, img, keep=True)
    panels = [("Orijinal (görüntüleme p99.5)", img, "img")]
    short = {"hist_equalize": "Histogram eşitleme", "threshold_adaptive": "Adaptif eşik",
             "watershed_split": "DT + watershed", "count": "CCL sayım", "fill_holes": "Delik doldurma", "opening": "Açma"}
    alias = {"block_size": "b", "min_distance": "md", "min_area": "min alan", "radius": "r", "method": ""}
    for s, op, x in res["intermediates"]:
        if s["op"] in ("to_float", "identity", "no_filter", "label"):
            continue
        p = s.get("params", {})
        ptxt = ", ".join((f"{alias.get(k, k)}={v}" if alias.get(k, k) else str(v)) for k, v in p.items())
        title = short.get(s["op"], op.label_tr) + (("\n" + ptxt) if p else "\n ")
        panels.append((title, x, op.dst))
    n = len(panels)
    fig, axes = plt.subplots(2, n, figsize=(7.16, 2.9), gridspec_kw={"height_ratios": [1, 1]})
    for k, (t, x, kind) in enumerate(panels):
        for row, region in enumerate((slice(None), crop)):
            ax = axes[row, k]
            if kind in ("img", "image"):
                ax.imshow(x[region] if row else x, cmap="gray", vmin=0, vmax=np.percentile(x, 99.5) if k == 0 else 1)
            elif kind == "mask":
                ax.imshow(x[region] if row else x, cmap="gray", vmin=0, vmax=1)
            else:
                ov = viz.label_overlay(img, x)
                ax.imshow(ov[region] if row else ov)
            ax.axis("off")
            if row == 0:
                ax.set_title(t, fontsize=5.8, loc="center")
    axes[0, -1].set_title(f"Sayım = {res['count']}\n(referans {ref_count})", fontsize=5.8, loc="center")
    axes[0, 0].set_title("Orijinal\n(görüntüleme p99.5)", fontsize=5.8, loc="center")
    fig.suptitle(f"Nihai pipeline'ın aşama çıktıları — Seq 01 t{dev_frame:03d} (dev). Üst: tam görüntü, alt: temas eden hücre bölgesi",
                 fontsize=7, x=0.01, ha="left", y=0.995)
    fig.tight_layout(pad=0.3, w_pad=0.15, h_pad=0.2, rect=(0, 0, 1, 0.95))
    viz.save(fig, P / "fig4_final_pipeline_stages")


# =============================================================================
# Deney grafikleri
# =============================================================================
def chart_experiments(exp):
    e = exp[exp["Aşama"] != "aday pipeline"].copy()
    fig, ax = plt.subplots(figsize=(7.16, 2.5))
    cols = [STAGE_COL[s] for s in e["Aşama"]]
    mae = e["Count MAE"].clip(upper=25)
    bars = ax.bar(e["Deney ID"], mae, color=cols, width=0.75)
    for b, v, sel in zip(bars, e["Count MAE"], e.get("Aşamada seçildi", "")):
        if v > 25:
            ax.text(b.get_x() + b.get_width() / 2, 25.3, f"{v:.0f}", ha="center", fontsize=5.5, color=viz.PALETTE["muted"], rotation=90, va="bottom")
        if sel == "✓":
            ax.text(b.get_x() + b.get_width() / 2, min(v, 25) + 0.4, "★", ha="center", fontsize=7, color="#111827")
    ax.axhline(e[e["Deney ID"] == "E00"]["Count MAE"].iloc[0], color=viz.STAGE_COLORS["baseline"], ls="--", lw=0.8)
    ax.text(len(e) - 0.5, e[e["Deney ID"] == "E00"]["Count MAE"].iloc[0] + 0.5, "baseline", ha="right", fontsize=6.5, color=viz.STAGE_COLORS["baseline"])
    ax.set_ylim(0, 29); ax.set_ylabel("Geliştirme Count MAE (25'te kırpılmış)")
    ax.tick_params(axis="x", rotation=90, labelsize=6)
    handles = [plt.Rectangle((0, 0), 1, 1, color=STAGE_COL[s]) for s in STAGE_COL if s in set(e["Aşama"])]
    ax.legend(handles, [STAGE_TR[s] for s in STAGE_COL if s in set(e["Aşama"])], ncol=7, loc="upper left", fontsize=6.3)
    ax.set_title("Kontrollü deneyler — aşama içinde seçilen konfigürasyon ★ (geliştirme kümesi, 10 kare)")
    viz.save(fig, C / "experiments_mae_bar")

    # Bias – MAE ve F1
    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.3))
    ee = e[e["Count MAE"] < 30]
    for s, d in ee.groupby("Aşama"):
        axes[0].scatter(d["Bias"], d["Count MAE"], s=18, color=STAGE_COL[s], label=STAGE_TR[s], edgecolor="white", lw=0.4)
        axes[1].scatter(d["F1"], d["Count MAE"], s=18, color=STAGE_COL[s], edgecolor="white", lw=0.4)
    for _, r in ee.iterrows():
        if r["Count MAE"] <= 1.5 or r["Deney ID"] == "E00":
            axes[0].annotate(r["Deney ID"], (r["Bias"], r["Count MAE"]), fontsize=5.5, xytext=(2, 2), textcoords="offset points")
    axes[0].axvline(0, color=viz.PALETTE["muted"], lw=0.6)
    axes[0].set_xlabel("Bias (tahmin − gerçek)"); axes[0].set_ylabel("Count MAE"); axes[0].set_title("Sayım hatası yönü")
    axes[1].set_xlabel("Nesne düzeyi F1 (TRA eşleştirme)"); axes[1].set_title("Sayım hatası ve nesne doğruluğu")
    axes[0].legend(fontsize=5.8, ncol=2)
    viz.save(fig, C / "experiments_bias_f1")

    # Hata türleri (aşama en iyileri)
    sel = exp[(exp.get("Aşamada seçildi", "") == "✓") | (exp["Deney ID"].isin(["E00", "PA", "PB", "PC"]))]
    fig, ax = plt.subplots(figsize=(3.5, 2.3))
    kinds = [("Kaçırma", "#E4572E"), ("Birleşme kaybı", "#F59E0B"), ("Parçalanma FP", "#7C3AED"), ("Gürültü FP", "#0D9488")]
    bottom = np.zeros(len(sel))
    for k, c in kinds:
        v = sel[k].values
        ax.bar(sel["Deney ID"], v, bottom=bottom, color=c, label=k, width=0.7)
        bottom += v
    ax.set_ylabel("Görüntü başına ort. nesne"); ax.set_title("Hata türleri (aşama en iyileri, dev)")
    ax.legend(fontsize=6); ax.tick_params(axis="x", rotation=45)
    viz.save(fig, C / "experiments_error_types")


def chart_heatmap(per_image, exp):
    pi = per_image[per_image.exp_id.isin(exp["Deney ID"])]
    mat = pi.pivot(index="exp_id", columns="frame", values="error").loc[exp["Deney ID"]]
    fig, ax = plt.subplots(figsize=(3.5, 6.3))
    v = 6
    im = ax.imshow(np.clip(mat.values, -v, v), cmap="RdBu_r", vmin=-v, vmax=v, aspect="auto")
    ax.set_xticks(range(mat.shape[1])); ax.set_xticklabels([f"t{c:03d}" for c in mat.columns], rotation=90, fontsize=6)
    ax.set_yticks(range(mat.shape[0])); ax.set_yticklabels(mat.index, fontsize=5.5)
    for i in range(mat.shape[0]):
        for j in range(mat.shape[1]):
            val = mat.values[i, j]
            if abs(val) < 100:
                ax.text(j, i, f"{val:+d}" if val else "0", ha="center", va="center", fontsize=4.3,
                        color="white" if abs(val) >= 4 else viz.PALETTE["ink"])
    ax.grid(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.05, pad=0.02); cb.set_label("işaretli hata (±6'da kırpık)", fontsize=6)
    ax.set_title("Deney × geliştirme karesi sayım hatası")
    viz.save(fig, C / "experiments_error_heatmap")


def chart_sweeps():
    S = config.RESULTS_DIR / "sweeps"
    names = [("baseline_min_area", "Baseline min. alan", "min_area"), ("fixed_threshold", "Sabit eşik t", "value"),
             ("adaptive_offset", "Adaptif ofset c", "value"), ("adaptive_block", "Adaptif blok boyutu", "value"),
             ("gaussian_ksize", "Gauss kernel (1 = yok)", "value"), ("median_ksize", "Medyan kernel", "value"),
             ("clahe_clip", "CLAHE clip limiti", "value"), ("gamma_value", "Gamma γ", "value"),
             ("opening_radius", "Açma SE yarıçapı", "value"), ("closing_radius", "Kapama SE yarıçapı", "value"),
             ("watershed_min_distance", "Watershed min. mesafe", "value"), ("min_area", "Min. nesne alanı", "value")]
    fig, axes = plt.subplots(3, 4, figsize=(7.16, 5.0))
    for ax, (f, title, xc) in zip(axes.ravel(), names):
        p = S / f"{f}.csv"
        if not p.exists():
            ax.axis("off"); continue
        d = pd.read_csv(p)
        categorical = f in ("baseline_min_area", "min_area", "adaptive_block")
        x = pd.Series(np.arange(len(d)), dtype=float) if categorical else d[xc].astype(float)
        ax.plot(x, d.MAE.clip(upper=30), marker="o", ms=2.5, color=viz.PALETTE["c1"], label="MAE")
        ax.plot(x, d.Bias.clip(-30, 30), ls="--", lw=1.0, color=viz.PALETTE["c8"], label="Bias")
        ax.axhline(0, color=viz.PALETTE["muted"], lw=0.5)
        # s05 ile aynı seçim kuralı (MAE → RMSE → kayıtlı süre)
        order = ["MAE", "RMSE"] + (["mean_time_ms"] if "mean_time_ms" in d else []) + ([xc] if xc == "min_area" else [])
        bi = d.sort_values(order).index[0]
        b = d.loc[bi]
        ax.scatter([float(x.loc[bi])], [min(b.MAE, 30)], s=30, facecolor="none", edgecolor="#111827", lw=1.0, zorder=5)
        ax.set_title(f"{title}\nen iyi={b[xc]:g}, MAE={b.MAE:.2f}", fontsize=6.6)
        ax.tick_params(labelsize=5.8); ax.set_ylim(-31, 31) if d.Bias.abs().max() > 10 else None
        if categorical:
            ax.set_xticks(x); ax.set_xticklabels([f"{v:g}" for v in d[xc]], rotation=60, fontsize=5.5)
    axes[0, 0].legend(fontsize=5.8)
    fig.suptitle("Parametre sweep'leri (geliştirme kümesi; hata ±30'da kırpılmış, halka = en iyi değer)", fontsize=8, x=0.01, ha="left")
    fig.tight_layout(pad=0.4, h_pad=0.6)
    viz.save(fig, C / "parameter_sweeps")


# =============================================================================
# Doğrulama ve test grafikleri
# =============================================================================
def chart_validation(val):
    v = val.copy()
    names = [n.replace(" (referans, aday değil)", "\n(referans)") for n in v.Pipeline]
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.1))
    cols = [viz.PALETTE["final"] if "✓" in str(s) else ("#9CA3AF" if s == "-" else "#93C5FD") for s in v["Seçim"]]
    for ax, col, t in zip(axes, ["Validation MAE", "Validation RMSE", "Ortalama süre (ms)"], ["Doğrulama MAE", "Doğrulama RMSE", "Ort. süre (ms)"]):
        ax.bar(names, v[col], color=cols, width=0.65)
        for k, val_ in enumerate(v[col]):
            ax.text(k, val_, f"{val_:.2f}" if "ms" not in col else f"{val_:.0f}", ha="center", va="bottom", fontsize=6)
        ax.set_title(t); ax.tick_params(axis="x", labelsize=6)
    fig.suptitle("Aday pipeline'ların doğrulama performansı (5 kare; koyu mavi = seçilen)", fontsize=8, x=0.01, ha="left")
    fig.tight_layout(pad=0.4)
    viz.save(fig, C / "validation_comparison")

    pi = pd.read_csv(config.RESULTS_DIR / "validation" / "per_image.csv")
    fig, ax = plt.subplots(figsize=(3.5, 2.2))
    for k, (name, d) in enumerate(pi.groupby("pipeline", sort=False)):
        ax.plot(d.frame.astype(str), d.error, marker="o", ms=3, label=name, color=viz.CYCLE[k] if name != "Baseline" else viz.PALETTE["baseline"])
    ax.axhline(0, color=viz.PALETTE["muted"], lw=0.6)
    ax.set_xlabel("Doğrulama karesi (Seq 01)"); ax.set_ylabel("İşaretli hata"); ax.set_title("Doğrulama: kare bazında hata")
    ax.legend(fontsize=6)
    viz.save(fig, C / "validation_per_image")


def chart_test(tr, summ, blocks, errs, deltas):
    # Şekil 5 — zamansal
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.3), sharey=True)
    for ax, (b, d) in zip(axes, tr.groupby("Blok")):
        ax.plot(d["Kare no"], d["Gerçek sayı"], marker="o", ms=4, color=viz.PALETTE["gt"], label="Gerçek (TRA)", lw=1.8)
        ax.plot(d["Kare no"], d["Baseline tahmini"], marker="s", ms=3.5, color=viz.PALETTE["baseline"], ls="--", label="Baseline (Otsu+CCL, A=50)")
        ax.plot(d["Kare no"], d["Nihai tahmin"], marker="^", ms=4, color=viz.PALETTE["final"], label="Nihai (Pipeline A)")
        bm = blocks[blocks.block_id == b].set_index("method")
        ax.set_title(f"Blok {b} (t{d['Kare no'].min()}–{d['Kare no'].max()})\nMAE: baseline {bm.loc['Baseline', 'MAE']:.1f} · nihai {bm.loc['Nihai pipeline', 'MAE']:.1f}", fontsize=7)
        ax.set_xlabel("Kare numarası (Seq 02)"); ax.set_xticks(d["Kare no"])
    axes[0].set_ylabel("Hücre sayısı"); axes[0].legend(fontsize=6)
    viz.save(fig, C / "fig5_temporal_counts")

    # Ardışık farklar
    fig, axes = plt.subplots(1, 3, figsize=(7.16, 1.9), sharey=True)
    for ax, (b, d) in zip(axes, deltas.groupby("block_id")):
        x = np.arange(len(d)); w = 0.27
        ax.bar(x - w, d.gt_delta, w, color=viz.PALETTE["gt"], label="Gerçek Δ")
        ax.bar(x, d.baseline_delta, w, color=viz.PALETTE["baseline"], label="Baseline Δ")
        ax.bar(x + w, d.final_delta, w, color=viz.PALETTE["final"], label="Nihai Δ")
        ax.set_xticks(x); ax.set_xticklabels([f"{a}→{c}" for a, c in zip(d["from"], d["to"])], fontsize=6)
        ax.axhline(0, color=viz.PALETTE["muted"], lw=0.6); ax.set_title(f"Blok {b}: ardışık sayım değişimi", fontsize=7)
    axes[0].set_ylabel("Δ sayım"); axes[0].legend(fontsize=5.8)
    viz.save(fig, C / "temporal_deltas")

    # Gerçek vs tahmin
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    lo = min(tr["Gerçek sayı"].min(), tr["Baseline tahmini"].min(), tr["Nihai tahmin"].min()) - 1
    hi = max(tr["Gerçek sayı"].max(), tr["Baseline tahmini"].max(), tr["Nihai tahmin"].max()) + 1
    ax.plot([lo, hi], [lo, hi], color=viz.PALETTE["muted"], lw=0.8, ls=":")
    jit = np.linspace(-0.12, 0.12, len(tr))
    ax.scatter(tr["Gerçek sayı"] + jit, tr["Baseline tahmini"], s=20, color=viz.PALETTE["baseline"], marker="s", label="Baseline", alpha=.85)
    ax.scatter(tr["Gerçek sayı"] - jit, tr["Nihai tahmin"], s=24, color=viz.PALETTE["final"], marker="^", label="Nihai", alpha=.9)
    ax.set_xlabel("Gerçek sayı (TRA)"); ax.set_ylabel("Tahmin"); ax.set_title("Test: gerçek – tahmin (y = x)")
    ax.legend(fontsize=6.5); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    viz.save(fig, C / "test_scatter")

    # Özet metrikler
    fig, axes = plt.subplots(1, 4, figsize=(7.16, 1.9))
    for ax, col in zip(axes, ["MAE", "RMSE", "Bias", "Exact-count Accuracy"]):
        ax.bar(summ["Yöntem"], summ[col], color=[viz.PALETTE["baseline"], viz.PALETTE["final"]], width=0.6)
        for k, val_ in enumerate(summ[col]):
            ax.text(k, val_, f"{val_:.2f}", ha="center", va="bottom" if val_ >= 0 else "top", fontsize=6.5)
        ax.set_title(col, fontsize=7.5); ax.tick_params(axis="x", labelsize=6.5); ax.axhline(0, color=viz.PALETTE["muted"], lw=0.5)
    viz.save(fig, C / "test_summary_metrics")

    # Hata türleri test
    fig, ax = plt.subplots(figsize=(3.4, 2.1))
    kinds = [("miss", "Kaçırma", "#E4572E"), ("merge_loss", "Birleşme kaybı", "#F59E0B"),
             ("split_fp", "Parçalanma FP", "#7C3AED"), ("spurious_fp", "Gürültü FP", "#0D9488")]
    agg = errs.groupby(["method", "block_id"])[[k for k, _, _ in kinds]].sum().reset_index()
    labels = [f"{'BL' if m == 'Baseline' else 'NP'}·{b}" for m, b in zip(agg.method, agg.block_id)]
    bottom = np.zeros(len(agg))
    for k, n, c in kinds:
        ax.bar(labels, agg[k], bottom=bottom, color=c, label=n, width=0.7); bottom += agg[k].values
    ax.set_ylabel("Toplam nesne (5 kare)"); ax.set_title("Test hata türleri (BL=baseline, NP=nihai)")
    ax.legend(fontsize=5.8); ax.tick_params(axis="x", labelsize=6)
    viz.save(fig, C / "test_error_types")


def chart_generalization(exp, val, summ):
    bl_dev = exp[exp["Deney ID"] == "E00"]["Count MAE"].iloc[0]
    sel = val[val["Seçim"].astype(str).str.contains("✓")].iloc[0]
    bl_val = val[val.Pipeline.str.startswith("Baseline")]["Validation MAE"].iloc[0]
    rows = [("Baseline", bl_dev, bl_val, summ.set_index("Yöntem").loc["Baseline", "MAE"]),
            ("Nihai pipeline", sel["Dev MAE"], sel["Validation MAE"], summ.set_index("Yöntem").loc["Nihai pipeline", "MAE"])]
    fig, ax = plt.subplots(figsize=(3.4, 2.1))
    x = np.arange(3); w = 0.36
    for k, (n, *v) in enumerate(rows):
        ax.bar(x + (k - 0.5) * w, v, w, color=viz.PALETTE["baseline"] if k == 0 else viz.PALETTE["final"], label=n)
        for xi, vi in zip(x, v):
            ax.text(xi + (k - 0.5) * w, vi, f"{vi:.2f}", ha="center", va="bottom", fontsize=6)
    ax.set_xticks(x); ax.set_xticklabels(["Geliştirme\n(Seq 01, 10)", "Doğrulama\n(Seq 01, 5)", "Test\n(Seq 02, 15)"])
    ax.set_ylabel("MAE"); ax.set_title("Genelleme: kümeler arası MAE"); ax.legend(fontsize=6.5)
    viz.save(fig, C / "generalization_mae")


def fig6_examples(tr, errs, fp):
    """Başarılı, hatalı ve zorlayıcı test örnekleri (yalnız s08 sonrası, kilitli pipeline ile)."""
    io_ok = lock.verify_and_grant(require_git=False)  # test etiketleri: kilit manifesti doğrulandıktan sonra
    del io_ok
    final = errs[errs.method == "Nihai pipeline"].set_index("frame")
    t = tr.set_index("Kare no")
    success = int(t["Nihai mutlak hata"].idxmin())
    failure = int(t["Nihai mutlak hata"].idxmax())
    stats = {f: float(np.percentile(cached_image("02", f), 99)) for f in t.index if f not in (success, failure)}
    merge_rank = final.drop([success, failure], errors="ignore")["merge_loss"]
    challenging = int(merge_rank.idxmax()) if merge_rank.max() > 0 else min(stats, key=stats.get)
    picks = [("Başarılı", success), ("Hatalı", failure), ("Zorlayıcı", challenging)]
    fig, axes = plt.subplots(2, 3, figsize=(7.16, 4.9))
    from skimage.measure import regionprops
    for k, (kind, f) in enumerate(picks):
        img = cached_image("02", f)
        gt = io.read_tra("02", f)
        rf = run_pipeline(fp["final_pipeline"], img)
        rb = run_pipeline(fp["baseline"], img)
        for row, (res, mname) in enumerate(((rf, "Nihai: HE, adaptif G (b=151, c=0.05),\naçma r=3, DD, WS md=25, A=100"), (rb, "Baseline: Otsu, CCL,\nmin alan A=50"))):
            ax = axes[row, k]
            ov = viz.label_overlay(img, res["labels"], alpha=0.35)
            gb = find_boundaries(gt, mode="inner")
            ov[gb] = (1.0, 1.0, 1.0)
            ax.imshow(ov)
            lab = res["labels"]
            for r in regionprops(gt):
                cy, cx = map(int, r.centroid)
                hit = lab[cy, cx] > 0 or (lab[gt == r.label] > 0).any()
                ax.plot(cx, cy, marker="o" if hit else "x", ms=3 if hit else 5, color="#22C55E" if hit else "#EF4444", mew=1.2)
            e = res["count"] - int(t.loc[f, "Gerçek sayı"])
            ax.set_title(f"{kind} · Seq 02 t{f:03d}\n{mname}\ntahmin {res['count']} / gerçek "
                         f"{int(t.loc[f, 'Gerçek sayı'])} (hata {e:+d})", fontsize=5.8, loc="center")
            ax.axis("off")
    fig.suptitle("Test örnekleri (kilitli pipeline). Renkli bölgeler = tahmin nesneleri, beyaz kontur = TRA referansı,\n"
                 "yeşil ● = bulunan, kırmızı × = kaçırılan hücre. Üst satır: nihai pipeline, alt satır: baseline", fontsize=6.8, x=0.01, ha="left", y=0.995)
    fig.tight_layout(pad=0.3, h_pad=0.8, rect=(0, 0, 1, 0.94))
    viz.save(fig, P / "fig6_success_failure_examples")
    return picks


# =============================================================================
# Log / trace grafikleri
# =============================================================================
def latest_run(stage):
    runs = sorted((config.LOGS_DIR / "runs").glob(f"*_{stage}"))
    ok = [r for r in runs if json.load(open(r / "meta.json", encoding="utf-8")).get("status") == "ok"]
    return ok[-1] if ok else None


def chart_logs():
    r5 = latest_run("s05_experiments")
    tr = pd.read_json(r5 / "trace.jsonl", lines=True)
    tr = tr[tr.op != "to_float"]
    order = tr.groupby("op").ms.median().sort_values().index
    fig, ax = plt.subplots(figsize=(3.5, 3.6))
    data = [tr[tr.op == o].ms.values for o in order]
    bp = ax.boxplot(data, orientation="horizontal", patch_artist=True, showfliers=False, widths=0.6)
    kind_of = tr.groupby("op").kind.first()
    kc = {"intensity": viz.STAGE_COLORS["intensity"], "filter": viz.STAGE_COLORS["filter"], "segmentation": viz.STAGE_COLORS["segmentation"],
          "morphology": viz.STAGE_COLORS["morphology"], "splitting": viz.STAGE_COLORS["splitting"], "count": "#111827", "input": "#475569"}
    for patch, o in zip(bp["boxes"], order):
        patch.set_facecolor(kc[kind_of[o]] + "55"); patch.set_edgecolor(kc[kind_of[o]])
    for m in bp["medians"]:
        m.set_color("#111827")
    ax.set_yticks(range(1, len(order) + 1)); ax.set_yticklabels([ops.OPS[o].label_tr for o in order], fontsize=6)
    ax.set_xscale("log"); ax.set_xlabel("Adım süresi (ms, log)"); ax.set_title("Trace: işlem adımı süreleri (s05)")
    viz.save(fig, C / "log_step_timing")

    # Nihai pipeline: adımlar boyunca bileşen/nesne sayısı (test tahmin trace'i, s07)
    r7 = latest_run("s07_lock_and_predict")
    if r7 is not None:
        t7 = pd.read_json(r7 / "trace.jsonl", lines=True)
        t7 = t7[t7.method == "final"]
        t7["objects"] = t7["n_components"].fillna(t7["n_objects"])
        t7 = t7.dropna(subset=["objects"])
        fig, ax = plt.subplots(figsize=(3.5, 2.2))
        for f, d in t7.groupby("frame"):
            ax.plot(range(len(d)), d.objects, color=viz.PALETTE["final"], alpha=0.35, lw=1, marker="o", ms=2)
        steps = t7.groupby("step").op.first()
        ax.set_xticks(range(len(steps))); ax.set_xticklabels([ops.OPS[o].label_tr for o in steps], rotation=35, ha="right", fontsize=5.8)
        ax.set_yscale("log"); ax.set_ylabel("Bileşen / nesne sayısı (log)")
        ax.set_title("Trace: nihai pipeline adımlarında nesne sayısı (15 test karesi)")
        viz.save(fig, C / "log_object_flow")

        fig, ax = plt.subplots(figsize=(3.5, 2.0))
        t7all = pd.read_json(r7 / "trace.jsonl", lines=True)
        g = t7all.groupby(["method", "op"]).ms.mean().reset_index()
        for k, (m, d) in enumerate(g.groupby("method")):
            ax.barh([f"{'NP' if m == 'final' else 'BL'} · {ops.OPS[o].label_tr}" for o in d.op], d.ms,
                    color=viz.PALETTE["final"] if m == "final" else viz.PALETTE["baseline"])
        ax.set_xlabel("Ortalama süre (ms)"); ax.set_title("Trace: test karesi başına adım süreleri"); ax.tick_params(axis="y", labelsize=5.8)
        viz.save(fig, C / "log_test_step_time")

    # Kod çalıştırma çıktıları: gerçek run.log dosyalarının konsol görünümü
    for stage, n_lines, name in (("s06_validation", 8, "console_s06_validation"), ("s08_evaluate_test", 7, "console_s08_test"),
                                 ("s02_select_frames", 3, "console_s02_selection")):
        r = latest_run(stage)
        if r is None:
            continue
        lines = [ln.rstrip("\n") for ln in open(r / "run.log", encoding="utf-8")]
        lines = [f"> python scripts/{stage}.py"] + lines[-n_lines:]
        wrapped = []
        for ln in lines:
            ln = ln.replace(" | INFO    | ", " | ")
            while len(ln) > 118:
                wrapped.append(ln[:118]); ln = "    " + ln[118:]
            wrapped.append(ln)
        fig = plt.figure(figsize=(7.16, 0.22 + 0.135 * len(wrapped)))
        fig.patch.set_facecolor("#0F172A")
        for i, ln in enumerate(wrapped):
            color = "#7DD3FC" if ln.startswith(">") else ("#86EFAC" if ("Seçilen" in ln or "MAE=" in ln) else "#E2E8F0")
            fig.text(0.012, 1 - (i + 0.8) / (len(wrapped) + 0.6), ln, family="DejaVu Sans Mono", fontsize=5.6, color=color, va="center")
        for ext in (".png", ".pdf"):  # sabit genişlik (bbox kırpmadan) -> tüm konsol görüntüleri aynı ölçekte
            fig.savefig((C / name).with_suffix(ext), bbox_inches=None, facecolor=fig.get_facecolor(),
                        **({"metadata": {"CreationDate": None, "ModDate": None}} if ext == ".pdf" else {}))
        plt.close(fig)

    # Koşu zaman çizelgesi
    idx = pd.read_csv(config.LOGS_DIR / "runs_index.csv")
    idx["start"] = pd.to_datetime(idx.started_at)
    fig, ax = plt.subplots(figsize=(7.16, 2.0))
    stages = list(dict.fromkeys(idx.stage))
    for _, r in idx.iterrows():
        y = stages.index(r.stage)
        ax.barh(y, r.duration_s / 60, left=(r.start - idx.start.min()).total_seconds() / 60,
                color=viz.PALETTE["final"] if r.status == "ok" else viz.PALETTE["baseline"], height=0.6)
    ax.set_yticks(range(len(stages))); ax.set_yticklabels(stages, fontsize=6)
    ax.set_xlabel("İlk koşudan itibaren dakika"); ax.set_title(f"Koşu zaman çizelgesi (logs/runs_index.csv, {len(idx)} koşu; kırmızı = hatalı koşu)")
    viz.save(fig, C / "log_runs_timeline")


# =============================================================================
# LaTeX tabloları
# =============================================================================
def abbreviate(steps):
    """Deney tablosu için kısa gösterim (kısaltmalar rapordaki tablo notunda açıklanır)."""
    out = {"int": "Orj.", "filt": "--", "seg": "", "morph": [], "split": "CCL", "min_area": 0}
    filt, par = [], []
    for s in steps:
        op, p = s["op"], s.get("params", {})
        if op == "contrast_stretch":
            out["int"] = "KG"
        elif op == "hist_equalize":
            out["int"] = "HE"
        elif op == "clahe":
            out["int"] = "CLAHE"; par.append(f"clip={p.get('clip_limit', 0.01)}")
        elif op == "hist_match":
            out["int"] = "HM"
        elif op == "gamma":
            out["int"] = "Gamma"; par.append(f"$\\gamma$={p.get('gamma', 0.5)}")
        elif op == "gaussian":
            filt.append(f"G{p.get('ksize', 5)}")
        elif op == "median":
            filt.append(f"M{p.get('ksize', 5)}")
        elif op == "bilateral":
            filt.append("Bil.")
        elif op == "laplacian_sharpen":
            filt.append("Lap.")
        elif op == "unsharp_mask":
            filt.append(f"USM{p.get('ksize', 9)}")
        elif op == "threshold_fixed":
            out["seg"] = "Sabit"; par.append(f"t={p['t']}")
        elif op == "threshold_otsu":
            out["seg"] = "Otsu"
        elif op == "threshold_triangle":
            out["seg"] = "Triangle"
        elif op == "threshold_li":
            out["seg"] = "Li"
        elif op == "kmeans":
            out["seg"] = "K-ort."; par.append(f"k={p.get('k', 3)}")
        elif op == "threshold_adaptive":
            out["seg"] = f"Adap.-{'G' if p.get('method', 'gaussian') == 'gaussian' else 'O'}"; par.append(f"b={p['block_size']}, c={p['c']}")
        elif op in ("erosion", "dilation", "opening", "closing"):
            out["morph"].append({"erosion": "E", "dilation": "D", "opening": "A", "closing": "K"}[op] + str(p.get("radius", 3)))
        elif op == "fill_holes":
            out["morph"].append("DD")
        elif op == "watershed_split":
            out["split"] = "WS"; par.append(f"md={p['min_distance']}")
        elif op == "hmax_watershed":
            out["split"] = "hWS"; par.append(f"h={p['h']:g}")
        elif op == "count":
            out["min_area"] = p.get("min_area", 0)
    out["filt"] = "+".join(filt) if filt else "--"
    out["par"] = "; ".join(par + [f"A={out['min_area']}"])
    out["morph"] = r"$\rightarrow$".join(out["morph"]) if out["morph"] else "--"
    return out


def tables(sel, exp, val, tr, summ, fp):
    # Tablo 1
    lines = [r"\begin{tabular}{@{}llp{4.3cm}@{}}", r"\toprule", r"Grup & Kaynak & Kare numaraları (dosya \texttt{tNNN.tif}) \\", r"\midrule"]
    for g, name in (("development", "Geliştirme (10)"), ("validation", "Doğrulama (5)")):
        fr = sorted(sel[sel.group == g].frame)
        lines.append(f"{name} & Seq 01 & {', '.join(map(str, fr))} \\\\")
    for b, d in sel[sel.group == "test"].groupby("block_id"):
        lines.append(f"Test {b} (5) & Seq 02 & {', '.join(map(str, sorted(d.frame)))} \\\\")
    lines += [r"\midrule", rf"\multicolumn{{3}}{{@{{}}l}}{{Seed $=29001+2026={config.SEED}$; toplam 30 kare (ilk denemede).}} \\", r"\bottomrule", r"\end{tabular}"]
    write_tex("table1_selection", "\n".join(lines))

    # Tablo 2 (tüm deneyler, kısaltmalı; açıklamalar rapordaki tablo notunda)
    lines = [r"\begin{tabular}{@{}l l l l l l l r r r l@{}}", r"\toprule",
             r"Deney ID & Yoğunluk & Filtre & Segment. & Morfoloji & Ayırma & Param. & Count MAE & RMSE & Bias & Aşama \\",
             r"\midrule"]
    prev = None
    for _, r in exp.iterrows():
        if prev is not None and r["Aşama"] != prev:
            lines.append(r"\midrule")
        prev = r["Aşama"]
        a = abbreviate(json.loads(r["steps_json"]))
        mae = f"\\textbf{{{r['Count MAE']:.2f}}}" if r.get("Aşamada seçildi", "") == "✓" else f"{r['Count MAE']:.2f}"
        lines.append(" & ".join([r["Deney ID"], a["int"], a["filt"], a["seg"], a["morph"], a["split"], a["par"],
                                 mae, fmt(r["RMSE"]), f"{r['Bias']:+.2f}", STAGE_TR.get(r["Aşama"], r["Aşama"])]) + r" \\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("table2_experiments", "\n".join(lines))

    # Tablo 3
    lines = [r"\begin{tabular}{@{}lrrrrl@{}}", r"\toprule", r"Pipeline & \shortstack{Validation\\MAE} & \shortstack{Validation\\RMSE} & \shortstack{Validation\\Bias} & \shortstack{Ortalama\\süre (ms)} & Seçim \\", r"\midrule"]
    for _, r in val.iterrows():
        name = r.Pipeline.replace(" (referans, aday değil)", r"$^{\dagger}$")
        lines.append(f"{tex_escape(name) if '$' not in name else name.replace('$^{\\dagger}$', '') + '$^{\\dagger}$'} & {fmt(r['Validation MAE'])} & {fmt(r['Validation RMSE'])} & "
                     f"{r['Validation Bias']:+.2f} & {r['Ortalama süre (ms)']:.0f} & {tex_escape(r['Seçim']) if r['Seçim'] != '-' else '--'} \\\\")
    lines += [r"\bottomrule",
              r"\multicolumn{6}{@{}p{0.97\columnwidth}@{}}{\scriptsize A: HE + adaptif Gauss ($b$=151, $c$=0.05) + açma $r$=3 + delik doldurma"
              r" + watershed (md=25) + min.\ alan 100; B: A, watershed yok (CCL); C: A, segmentasyon sabit eşik $t$=0.78."
              r" $^{\dagger}$Baseline (Otsu + CCL, min.\ alan 50) yalnız referans amaçlıdır, aday değildir.}", r"\end{tabular}"]
    write_tex("table3_validation", "\n".join(lines))

    # Tablo 4
    lines = [r"\begin{tabular}{@{}lccrrrrr@{}}", r"\toprule",
             r"Kare & Blok & $t$ & \shortstack{Gerçek\\sayı} & \shortstack{Baseline\\tahmini} & \shortstack{Nihai\\tahmin} & \shortstack{Baseline\\mutlak hata} & \shortstack{Nihai\\mutlak hata} \\", r"\midrule"]
    for i, (_, r) in enumerate(tr.iterrows()):
        if i and i % 5 == 0:
            lines.append(r"\midrule")
        lines.append(f"{r['Kare']} & {r['Blok']} & {r['Kare no']} & {r['Gerçek sayı']} & {r['Baseline tahmini']} & {r['Nihai tahmin']} & "
                     f"{r['Baseline mutlak hata']} & {r['Nihai mutlak hata']} \\\\")
    s_ = summ.set_index("Yöntem")
    lines += [r"\midrule", f"\\multicolumn{{6}}{{@{{}}l}}{{Ortalama mutlak hata (MAE)}} & {s_.loc['Baseline', 'MAE']:.2f} & {s_.loc['Nihai pipeline', 'MAE']:.2f} \\\\",
              r"\bottomrule", r"\end{tabular}"]
    write_tex("table4_test_frames", "\n".join(lines))

    # Tablo 5
    lines = [r"\begin{tabular}{@{}lrrrrr@{}}", r"\toprule", r"Yöntem & MAE & RMSE & Bias & \shortstack{Exact-count\\Accuracy} & \shortstack{Ortalama\\süre (ms)} \\", r"\midrule"]
    for _, r in summ.iterrows():
        lines.append(f"{r['Yöntem']} & {fmt(r['MAE'])} & {fmt(r['RMSE'])} & {r['Bias']:+.2f} & {r['Exact-count Accuracy']:.2f} & {r['Ortalama süre (ms)']:.0f} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("table5_test_summary", "\n".join(lines))

    # Nihai parametreler tablosu
    lines = [r"\begin{tabular}{@{}r p{4.1cm} p{3.2cm}@{}}", r"\toprule", r"\# & İşlem & Parametreler \\", r"\midrule"]
    for k, s in enumerate(normalize_spec(fp["final_pipeline"])["steps"], start=1):
        p = ", ".join(f"{a}={b}" for a, b in s.get("params", {}).items()) or "--"
        lines.append(f"{k} & {tex_escape(ops.OPS[s['op']].label_tr)} (\\texttt{{{tex_escape(s['op'])}}}) & {tex_escape(p)} \\\\")
    lines += [r"\bottomrule", r"\end{tabular}"]
    write_tex("table_final_params", "\n".join(lines))


def macros(exp, val, tr, summ, blocks, fp, picks, eda):
    s = summ.set_index("Yöntem")
    sel_row = val[val["Seçim"].astype(str).str.contains("✓")].iloc[0]
    d = {
        "Seed": config.SEED, "FinalName": fp["selected_pipeline"], "NumExp": int((exp["Aşama"] != "aday pipeline").sum()),
        "BLTestMAE": fmt(s.loc["Baseline", "MAE"]), "FPTestMAE": fmt(s.loc["Nihai pipeline", "MAE"]),
        "BLTestRMSE": fmt(s.loc["Baseline", "RMSE"]), "FPTestRMSE": fmt(s.loc["Nihai pipeline", "RMSE"]),
        "BLTestBias": f"{s.loc['Baseline', 'Bias']:+.2f}", "FPTestBias": f"{s.loc['Nihai pipeline', 'Bias']:+.2f}",
        "BLTestExact": fmt(s.loc["Baseline", "Exact-count Accuracy"]), "FPTestExact": fmt(s.loc["Nihai pipeline", "Exact-count Accuracy"]),
        "BLTestTime": f"{s.loc['Baseline', 'Ortalama süre (ms)']:.0f}", "FPTestTime": f"{s.loc['Nihai pipeline', 'Ortalama süre (ms)']:.0f}",
        "FPValMAE": fmt(sel_row["Validation MAE"]), "FPValRMSE": fmt(sel_row["Validation RMSE"]), "FPDevMAE": fmt(sel_row["Dev MAE"]),
        "BLDevMAE": fmt(exp[exp["Deney ID"] == "E00"]["Count MAE"].iloc[0]),
        "BLValMAE": fmt(val[val.Pipeline.str.startswith("Baseline")]["Validation MAE"].iloc[0]),
        "SuccessFrame": picks[0][1], "FailureFrame": picks[1][1], "ChallengeFrame": picks[2][1],
        "SeqOneP": f"{eda['01']['mean_p99']:.1f}", "SeqTwoP": f"{eda['02']['mean_p99']:.1f}",
        "SeqOneOtsu": f"{eda['01']['mean_otsu_threshold']:.1f}", "SeqTwoOtsu": f"{eda['02']['mean_otsu_threshold']:.1f}",
    }
    out = "\n".join(f"\\newcommand{{\\{k}}}{{{tex_escape(v)}}}" for k, v in d.items())
    write_tex("macros", out)
    with open(config.RESULTS_DIR / "report_numbers.json", "w", encoding="utf-8") as f:
        json.dump({k: str(v) for k, v in d.items()}, f, indent=2, ensure_ascii=False)


def main() -> None:
    viz.apply_style()
    with RunLogger("s09_figures") as run:
        sel = load_selected()
        exp = pd.read_csv(config.EXPERIMENTS_CSV).fillna("")
        val = pd.read_csv(config.VALIDATION_CSV).fillna("")
        per_image = pd.read_csv(config.RESULTS_DIR / "experiments" / "per_image.csv")
        fp = json.load(open(config.FINAL_PIPELINE_JSON, encoding="utf-8"))
        cands = json.load(open(config.CONFIG_DIR / "candidates.json", encoding="utf-8"))
        eda = json.load(open(config.RESULTS_DIR / "eda" / "dataset_summary.json", encoding="utf-8"))
        hm = fp["hist_match_reference"]
        ops.set_hist_match_reference(hm, cached_image("01", int(hm.split("t")[-1])))
        dev_refs = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv")
        dev_frame = int(dev_refs[dev_refs.group == "development"].frame.iloc[2])
        crop = crop_box("01", dev_frame)

        fig1_flow(fp["final_pipeline"]); fig_methodology()
        fig2_intensity(dev_frame, hm, crop)
        fig3_seg_morph(dev_frame, cands["candidates"][0], crop, exp)
        fig4_stages(dev_frame, fp["final_pipeline"], crop, int(dev_refs.set_index("frame").loc[dev_frame, "ref_count"]))
        fig_filters(dev_frame, crop, int(dev_refs.set_index("frame").loc[dev_frame, "ref_count"]))
        chart_experiments(exp); chart_heatmap(per_image, exp); chart_sweeps(); chart_validation(val)
        run.info("Deney/doğrulama şekilleri üretildi")

        tr = pd.read_csv(config.TEST_RESULTS_CSV)
        summ = pd.read_csv(config.RESULTS_DIR / "test" / "test_summary.csv")
        blocks = pd.read_csv(config.RESULTS_DIR / "test" / "block_metrics.csv")
        errs = pd.read_csv(config.RESULTS_DIR / "test" / "error_analysis.csv")
        deltas = pd.read_csv(config.RESULTS_DIR / "test" / "temporal_deltas.csv")
        chart_test(tr, summ, blocks, errs, deltas); chart_generalization(exp, val, summ)
        picks = fig6_examples(tr, errs, fp)
        run.event("fig6_picks", picks=picks)
        chart_logs()
        tables(sel, exp, val, tr, summ, fp)
        macros(exp, val, tr, summ, blocks, fp, picks, eda)
        for p in sorted(C.glob("*.png")) + sorted(config.DIAGRAMS_DIR.glob("*.png")) + sorted(P.glob("*.png")):
            run.artifact(p, "figure")
        run.info("Tüm şekiller ve tablolar üretildi")


if __name__ == "__main__":
    main()
