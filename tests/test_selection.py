"""Seçim kurallarının testleri (yönerge §3, AC-F2.x)."""
import pandas as pd
import pytest

from cellcount import config
from cellcount.selection import blocks_ok, min_gap_ok, select_frames

FRAMES = list(range(92))


def test_seed_formula():
    assert config.SEED == 29001 % 100000 + 2026 == 31027


def test_selection_deterministic_and_valid():
    a = select_frames(config.SEED, FRAMES, FRAMES)
    b = select_frames(config.SEED, FRAMES, FRAMES)
    assert (a.validation, a.development, a.test_blocks) == (b.validation, b.development, b.test_blocks)
    assert len(a.validation) == 5 and len(a.development) == 10
    assert not set(a.validation) & set(a.development)
    assert min_gap_ok(a.development, a.validation, 5)
    assert len(a.test_blocks) == 3 and all(len(blk) == 5 for blk in a.test_blocks)
    for blk in a.test_blocks:
        assert blk == list(range(blk[0], blk[0] + 5))
    assert blocks_ok([blk[0] for blk in a.test_blocks], 5, 5, 92)


def test_gap_definition():
    assert min_gap_ok([10], [16], 5)      # arada 5 kare (11..15)
    assert not min_gap_ok([10], [15], 5)  # arada 4 kare
    assert blocks_ok([0, 10], 5, 5, 92)   # 0-4, 10-14 -> arada 5 kare
    assert not blocks_ok([0, 9], 5, 5, 92)


@pytest.mark.skipif(not config.SELECTED_FRAMES_CSV.exists(), reason="selected_frames.csv yok")
def test_selected_frames_csv_matches_algorithm():
    df = pd.read_csv(config.SELECTED_FRAMES_CSV, dtype={"sequence": str})
    assert list(df.columns) == ["filename", "sequence", "frame", "group", "block_id", "seed", "attempt"]
    assert (df.seed == 31027).all()
    assert df.group.value_counts().to_dict() == {"test": 15, "development": 10, "validation": 5}
    assert set(df[df.group != "test"].sequence) == {"01"} and set(df[df.group == "test"].sequence) == {"02"}
    res = select_frames(config.SEED, FRAMES, FRAMES)
    assert sorted(df[df.group == "validation"].frame) == res.validation
    assert sorted(df[df.group == "development"].frame) == res.development
    assert sorted(df[df.group == "test"].frame) == sorted(sum(res.test_blocks, []))
