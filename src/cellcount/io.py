"""Görüntü ve etiket okuma.

Test sekansının (Seq 02) TRA etiketleri, ``lock.grant_test_access`` çağrılmadan okunamaz
(yönerge §4 ve §12: test referansları yalnız kilitli tahminler kaydedildikten sonra).
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import tifffile

from . import config

_TEST_ACCESS = {"granted": False}


def _grant_test_access_internal() -> None:  # yalnız lock.py çağırır
    _TEST_ACCESS["granted"] = True


def test_access_granted() -> bool:
    return _TEST_ACCESS["granted"]


def frame_filename(frame: int) -> str:
    return f"t{frame:03d}.tif"


def image_path(sequence: str, frame: int) -> Path:
    return config.data_root() / sequence / frame_filename(frame)


def list_frames(sequence: str) -> list[int]:
    folder = config.data_root() / sequence
    return sorted(int(p.stem[1:]) for p in folder.glob("t*.tif"))


def read_image(sequence: str, frame: int) -> np.ndarray:
    """Gri seviyeli ham görüntüyü (uint8, 1024x1024) okur."""
    img = tifffile.imread(image_path(sequence, frame))
    if img.ndim == 3:  # güvenlik: çok kanallı olursa griye indir
        img = img[..., 0]
    return img


def _label_path(sequence: str, kind: str, frame: int) -> Path:
    gt = config.data_root() / f"{sequence}_GT" / kind
    name = f"man_track{frame:03d}.tif" if kind == "TRA" else f"man_seg{frame:03d}.tif"
    return gt / name


def read_tra(sequence: str, frame: int) -> np.ndarray:
    """TRA takip etiket görüntüsünü okur (test sekansı kilit korumalı)."""
    if sequence == config.TEST_SEQUENCE and not test_access_granted():
        raise PermissionError(
            "Test referanslarına erişim kilitli: önce nihai pipeline ve test tahminleri "
            "kilitlenmeli (lock.verify_and_grant)."
        )
    return tifffile.imread(_label_path(sequence, "TRA", frame))


def read_seg(sequence: str, frame: int) -> np.ndarray | None:
    """SEG (kısmi) segmentasyon GT'si; yalnız geliştirme sekansı için kullanılır."""
    if sequence == config.TEST_SEQUENCE and not test_access_granted():
        raise PermissionError("Test sekansı GT erişimi kilitli.")
    p = _label_path(sequence, "SEG", frame)
    return tifffile.imread(p) if p.exists() else None


def list_seg_frames(sequence: str) -> list[int]:
    if sequence == config.TEST_SEQUENCE and not test_access_granted():
        raise PermissionError("Test sekansı GT erişimi kilitli.")
    folder = config.data_root() / f"{sequence}_GT" / "SEG"
    return sorted(int(p.stem.replace("man_seg", "")) for p in folder.glob("man_seg*.tif"))
