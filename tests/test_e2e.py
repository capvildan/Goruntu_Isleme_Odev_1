"""Uçtan uca (e2e) testler: zorunlu çıktılar, şemalar ve sonuçların yeniden üretilebilirliği.

Veri seti yoksa veri gerektiren testler atlanır.
"""
import json

import pandas as pd
import pytest

from cellcount import config, ops
from cellcount.evaluate import cached_image, evaluate
from cellcount.pipeline import run_pipeline
from cellcount.selection_rule import select_final

HAS_DATA = (config.data_root() / "01").exists()
needs_data = pytest.mark.skipif(not HAS_DATA, reason="veri seti yok")

REQUIRED = ["README.md", "requirements.txt", "main.ipynb", "selected_frames.csv", "experiments.csv",
            "validation_results.csv", "final_pipeline.json", "test_predictions_locked.csv", "test_results.csv"]


@pytest.mark.parametrize("name", REQUIRED)
def test_required_files_exist(name):
    assert (config.REPO_ROOT / name).exists(), name


def test_experiments_table_schema_and_size():
    df = pd.read_csv(config.EXPERIMENTS_CSV)
    for c in ["Deney ID", "Yoğunluk", "Filtre", "Segment.", "Morfoloji", "Param.", "Count MAE"]:
        assert c in df.columns
    controlled = df[df["Aşama"] != "aday pipeline"]
    assert len(controlled) >= 10
    assert (df["Aşama"] == "aday pipeline").sum() >= 3
    stages = set(controlled["Aşama"])
    assert {"yoğunluk", "filtre", "segmentasyon", "morfoloji"} <= stages
    # §6: orijinal dahil ≥3 yoğunluk konfig.; §7 Gauss ≥2 kernel, medyan, keskinleştirme, filtresiz
    inten = controlled[controlled["Aşama"] == "yoğunluk"]
    assert len(inten) >= 3 and (inten["Değişen faktör"].str.contains("orijinal")).any()
    filt = " ".join(controlled[controlled["Aşama"] == "filtre"]["Değişen faktör"])
    assert filt.count("Gauss") >= 2 and "medyan" in filt and "keskin" in filt.lower() and "yok" in filt
    seg = " ".join(controlled[controlled["Aşama"] == "segmentasyon"]["Değişen faktör"])
    assert "sabit" in seg and "Otsu" in seg and "adaptif" in seg
    mor = " ".join(controlled[controlled["Aşama"] == "morfoloji"]["Değişen faktör"])
    for k in ("erozyon", "genişleme", "açma", "kapama", "→"):
        assert k in mor


def test_validation_selection_follows_rule():
    v = pd.read_csv(config.VALIDATION_CSV).fillna("")
    cands = v[v["Seçim"] != "-"]
    assert len(cands) >= 3
    rows = [{"name": r.Pipeline, "MAE": r["Validation MAE"], "RMSE": r["Validation RMSE"],
             "mean_time_ms": r["Ortalama süre (ms)"], "n_steps": r["Adım sayısı"]} for _, r in cands.iterrows()]
    best, _ = select_final(rows)
    assert cands[cands.Pipeline == best["name"]]["Seçim"].str.contains("Seçildi").all()
    fp = json.load(open(config.FINAL_PIPELINE_JSON, encoding="utf-8"))
    assert fp["selected_pipeline"] == best["name"]


def test_test_results_schema():
    t = pd.read_csv(config.TEST_RESULTS_CSV)
    for c in ["Kare", "Gerçek sayı", "Baseline tahmini", "Nihai tahmin", "Baseline mutlak hata", "Nihai mutlak hata"]:
        assert c in t.columns
    assert len(t) == 15
    locked = pd.read_csv(config.TEST_LOCKED_CSV)
    assert (t["Nihai tahmin"].values == locked.final_pred.values).all()
    assert (t["Baseline tahmini"].values == locked.baseline_pred.values).all()
    s = pd.read_csv(config.RESULTS_DIR / "test" / "test_summary.csv")
    assert set(s["Yöntem"]) == {"Baseline", "Nihai pipeline"}
    for c in ["MAE", "RMSE", "Bias", "Exact-count Accuracy", "Ortalama süre (ms)"]:
        assert c in s.columns


@needs_data
def test_e2e_locked_test_predictions_reproduce():
    """final_pipeline.json yeniden çalıştırıldığında kilitli test tahminleri birebir çıkmalı."""
    fp = json.load(open(config.FINAL_PIPELINE_JSON, encoding="utf-8"))
    hm = fp["hist_match_reference"]
    ops.set_hist_match_reference(hm, cached_image("01", int(hm.split("t")[-1])))
    locked = pd.read_csv(config.TEST_LOCKED_CSV, dtype={"sequence": str})
    for _, r in locked.iterrows():
        img = cached_image(r.sequence, int(r.frame))
        assert run_pipeline(fp["final_pipeline"], img, with_stats=False)["count"] == r.final_pred
        assert run_pipeline(fp["baseline"], img, with_stats=False)["count"] == r.baseline_pred


@needs_data
def test_e2e_validation_metrics_reproduce():
    refs = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv", dtype={"sequence": str})
    val = refs[refs.group == "validation"]
    fp = json.load(open(config.FINAL_PIPELINE_JSON, encoding="utf-8"))
    _, m = evaluate(fp["final_pipeline"], val, with_objects=False, trace_steps=False)
    v = pd.read_csv(config.VALIDATION_CSV)
    row = v[v.Pipeline == fp["selected_pipeline"]].iloc[0]
    assert m["MAE"] == pytest.approx(row["Validation MAE"]) and m["RMSE"] == pytest.approx(row["Validation RMSE"], abs=1e-4)


@needs_data
def test_e2e_reference_counts_reproduce():
    from cellcount.reference import dev_val_reference_counts, load_selected
    ref = dev_val_reference_counts(load_selected())
    saved = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv")
    assert ref.ref_count.tolist() == saved.ref_count.tolist()
