"""Deneysel bütünlük testleri: test sızıntısı, kilit, derin öğrenme yasağı, veri paylaşım kuralı."""
import ast
import json
import subprocess
from pathlib import Path

import pandas as pd
import pytest

from cellcount import config, io, lock

ROOT = config.REPO_ROOT
PY_FILES = [p for d in ("src", "scripts") for p in (ROOT / d).rglob("*.py")]
FORBIDDEN_IMPORTS = {"torch", "tensorflow", "keras", "cellpose", "stardist", "ultralytics", "detectron2",
                     "segment_anything", "mmdet", "onnxruntime", "jax", "transformers"}


def test_no_deep_learning_imports():
    for p in PY_FILES:
        tree = ast.parse(p.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                names = [node.module]
            for n in names:
                assert n.split(".")[0] not in FORBIDDEN_IMPORTS, f"{p}: {n}"


def test_test_gt_path_only_in_allowed_files():
    """'02_GT' yalnız indirme bütünlük kontrolünde geçebilir; okuma io katmanında kilitlidir."""
    allowed = {"s00_download.py"}
    for p in PY_FILES:
        if "02_GT" in p.read_text(encoding="utf-8"):
            assert p.name in allowed, p


def test_reading_test_reference_is_blocked_without_lock(monkeypatch):
    monkeypatch.setitem(io._TEST_ACCESS, "granted", False)
    with pytest.raises(PermissionError):
        io.read_tra(config.TEST_SEQUENCE, 3)
    from cellcount.evaluate import cached_tra
    with pytest.raises(PermissionError):
        cached_tra.__wrapped__(config.TEST_SEQUENCE, 3)


def test_reference_load_only_after_lock_in_scripts():
    """Test referans fonksiyonunu çağıran tek script s08 olmalı ve önce verify_and_grant çağırmalı."""
    callers = [p for p in PY_FILES if "load_test_reference_counts(" in p.read_text(encoding="utf-8") and p.parent.name == "scripts"]
    assert [p.name for p in callers] == ["s08_evaluate_test.py"]
    src = (ROOT / "scripts" / "s08_evaluate_test.py").read_text(encoding="utf-8")
    assert src.index("verify_and_grant(") < src.index("load_test_reference_counts(load_selected")


@pytest.mark.skipif(not config.TEST_LOCKED_CSV.exists(), reason="kilit yok")
def test_locked_predictions_have_no_reference_column():
    df = pd.read_csv(config.TEST_LOCKED_CSV)
    assert len(df) == 15
    assert not any("ref" in c.lower() or "gerçek" in c.lower() for c in df.columns)
    assert {"baseline_pred", "final_pred"} <= set(df.columns)


@pytest.mark.skipif(not lock.MANIFEST.exists(), reason="kilit yok")
def test_lock_manifest_matches_files():
    man = json.load(open(lock.MANIFEST, encoding="utf-8"))
    for f, h in man["sha256"].items():
        assert lock.sha256(f) == h, f"kilit sonrası değişmiş: {f}"


def _git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


@pytest.mark.skipif(not (ROOT / ".git").exists(), reason="git yok")
def test_commit_order_selection_lock_evaluation():
    """Seçim → kilit → değerlendirme sırası ve kilit/değerlendirme commit'lerinin ayrılığı (§3, §12, §18.4)."""
    def first_commit(path):
        out = _git("log", "--diff-filter=A", "--format=%H", "--", path).splitlines()
        return out[-1] if out else None
    order = _git("rev-list", "--reverse", "HEAD").splitlines()
    sel, ops_c = first_commit("selected_frames.csv"), first_commit("src/cellcount/ops.py")
    lock_c, eval_c = first_commit("test_predictions_locked.csv"), first_commit("test_results.csv")
    assert order.index(sel) < order.index(ops_c), "seçim, algoritma kodundan önce commit edilmeli"
    assert order.index(lock_c) < order.index(eval_c) and lock_c != eval_c
    # kilit dosyaları kilit commit'inden sonra hiç değişmemiş olmalı
    for f in ("test_predictions_locked.csv", "final_pipeline.json", "selected_frames.csv"):
        assert len(_git("log", "--format=%H", "--", f).splitlines()) == 1, f


@pytest.mark.skipif(not (ROOT / ".git").exists(), reason="git yok")
def test_no_dataset_images_tracked():
    tracked = _git("ls-files").splitlines()
    assert not [t for t in tracked if t.lower().endswith((".tif", ".tiff", ".zip"))]
    assert not [t for t in tracked if t.startswith("figures/private/") or t.startswith("data/")]
