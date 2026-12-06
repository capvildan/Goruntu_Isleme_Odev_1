"""Referans hücre sayıları (yönerge §4).

Referans sayı = ilgili karenin TRA takip etiket görüntüsündeki, 0 (arka plan) hariç,
birbirinden farklı pozitif hücre kimliği sayısı.

Geliştirme ve doğrulama referansları serbestçe kullanılabilir. Test referansları yalnız
``lock.verify_and_grant()`` başarılı olduktan sonra okunabilir (io katmanı zorlar).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config, io


def count_unique_ids(label_img: np.ndarray) -> int:
    ids = np.unique(label_img)
    return int(np.count_nonzero(ids))


def reference_counts(selected: pd.DataFrame, groups: tuple[str, ...]) -> pd.DataFrame:
    rows = []
    for _, r in selected[selected.group.isin(groups)].iterrows():
        tra = io.read_tra(str(r.sequence).zfill(2), int(r.frame))
        ids = np.unique(tra)
        ids = ids[ids > 0]
        areas = np.bincount(tra.ravel())[ids] if ids.size else np.array([])
        rows.append({"filename": r.filename, "sequence": str(r.sequence).zfill(2), "frame": int(r.frame),
                     "group": r.group, "block_id": r.block_id if isinstance(r.block_id, str) else "",
                     "ref_count": int(ids.size),
                     "min_marker_area": int(areas.min()) if ids.size else 0,
                     "median_marker_area": float(np.median(areas)) if ids.size else 0.0,
                     "label_ids": " ".join(map(str, ids.tolist()))})
    return pd.DataFrame(rows)


def dev_val_reference_counts(selected: pd.DataFrame) -> pd.DataFrame:
    return reference_counts(selected, ("development", "validation"))


def load_test_reference_counts(selected: pd.DataFrame) -> pd.DataFrame:
    if not io.test_access_granted():
        raise PermissionError("Test referansları kilit doğrulanmadan okunamaz.")
    return reference_counts(selected, ("test",))


def load_selected() -> pd.DataFrame:
    df = pd.read_csv(config.SELECTED_FRAMES_CSV, dtype={"sequence": str, "block_id": str})
    df["block_id"] = df["block_id"].fillna("")
    return df
