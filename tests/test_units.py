"""Birim testleri: metrikler, operatörler, pipeline motoru, referans sayım mantığı."""
import numpy as np
import pytest

from cellcount import ops
from cellcount.metrics import count_metrics, object_errors
from cellcount.pipeline import describe, normalize_spec, run_pipeline, with_step
from cellcount.reference import count_unique_ids
from cellcount.selection_rule import select_final


def test_count_metrics_formulas():
    m = count_metrics([10, 10, 10, 10], [10, 12, 9, 13], [1, 2, 3, 4])
    assert m["MAE"] == pytest.approx((0 + 2 + 1 + 3) / 4)
    assert m["RMSE"] == pytest.approx(np.sqrt((0 + 4 + 1 + 9) / 4))
    assert m["Bias"] == pytest.approx((0 + 2 - 1 + 3) / 4)
    assert m["ExactAcc"] == pytest.approx(0.25)
    assert m["mean_time_ms"] == pytest.approx(2.5)


def test_reference_counts_unique_positive_ids():
    lab = np.zeros((20, 20), np.uint16)
    lab[1:4, 1:4] = 5
    lab[10:12, 10:12] = 9
    lab[15, 15] = 5  # aynı kimlik iki bölgede -> tek hücre
    assert count_unique_ids(lab) == 2


def test_object_errors_merge_split_miss():
    gt = np.zeros((30, 30), int)
    gt[2:6, 2:6] = 1
    gt[2:6, 7:11] = 2      # 1 ile birleşecek
    gt[20:24, 20:24] = 3   # kaçırılacak
    gt[12:18, 2:8] = 4     # parçalanacak
    pred = np.zeros_like(gt)
    pred[2:6, 2:11] = 1          # birleşme
    pred[12:18, 2:5] = 2
    pred[12:18, 5:8] = 3         # parçalanma
    pred[27:29, 27:29] = 4       # gürültü
    e = object_errors(pred, gt)
    assert e["merge_loss"] == 1 and e["miss"] == 1 and e["split_fp"] == 1 and e["spurious_fp"] == 1
    assert e["n_pred"] - e["n_gt"] == (e["split_fp"] + e["spurious_fp"]) - (e["miss"] + e["merge_loss"])


def synthetic_cells(seed=0):
    rng = np.random.default_rng(seed)
    img = rng.poisson(1.0, (200, 200)).astype(np.float32)
    yy, xx = np.mgrid[:200, :200]
    for cy, cx, r, v in [(50, 50, 15, 60), (50, 82, 15, 40), (140, 140, 18, 25), (150, 50, 12, 80)]:
        img[(yy - cy) ** 2 + (xx - cx) ** 2 < r * r] += v
    return np.clip(img, 0, 255).astype(np.uint8)


def test_all_ops_run_and_keep_shape():
    img = ops.to_float(synthetic_cells())
    ops.set_hist_match_reference("syn", synthetic_cells(1))
    for name, op in ops.OPS.items():
        if op.src != "image" or name == "to_float":
            continue
        kw = {"reference": "syn"} if name == "hist_match" else {}
        out = op.fn(img, **kw)
        assert out.shape == img.shape, name


def test_pipeline_deterministic_and_counts_synthetic():
    spec = {"name": "t", "steps": [{"op": "gaussian", "params": {"ksize": 5}}, {"op": "threshold_otsu"},
                                   {"op": "opening", "params": {"radius": 2}}, {"op": "fill_holes"},
                                   {"op": "watershed_split", "params": {"min_distance": 10}},
                                   {"op": "count", "params": {"min_area": 50}}]}
    img = synthetic_cells()
    a, b = run_pipeline(spec, img), run_pipeline(spec, img)
    assert a["count"] == b["count"]
    assert np.array_equal(a["labels"], b["labels"])
    assert 3 <= a["count"] <= 5


def test_normalize_spec_inserts_label_and_float():
    s = normalize_spec({"steps": [{"op": "threshold_otsu"}]})
    assert [x["op"] for x in s["steps"]] == ["to_float", "threshold_otsu", "label", "count"]
    with pytest.raises(ValueError):
        normalize_spec({"steps": [{"op": "opening"}]})


def test_with_step_single_factor_change():
    base = {"steps": [{"op": "to_float"}, {"op": "identity"}, {"op": "gaussian", "params": {"ksize": 5}},
                      {"op": "threshold_otsu"}, {"op": "label"}, {"op": "count", "params": {"min_area": 100}}]}
    s = with_step(base, "filter", {"op": "median", "params": {"ksize": 3}})
    diff = [(a, b) for a, b in zip(base["steps"], s["steps"]) if a != b]
    assert len(diff) == 1 and diff[0][1]["op"] == "median"
    s2 = with_step(base, "splitting", {"op": "watershed_split", "params": {"min_distance": 9}})
    assert "label" not in [x["op"] for x in s2["steps"]]
    assert describe(s2)["splitting"].startswith("Mesafe")


def test_selection_rule_tiebreaks():
    rows = [{"name": "A", "MAE": 1.0, "RMSE": 1.5, "mean_time_ms": 10, "n_steps": 5},
            {"name": "B", "MAE": 1.0, "RMSE": 1.2, "mean_time_ms": 50, "n_steps": 5},
            {"name": "C", "MAE": 1.4, "RMSE": 1.0, "mean_time_ms": 1, "n_steps": 1}]
    best, reason = select_final(rows)
    assert best["name"] == "B" and "RMSE" in reason
