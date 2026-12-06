"""Bir pipeline'ı bir kare kümesi üzerinde değerlendirme yardımcıları (yalnız dev/val)."""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import pandas as pd

from . import config, io
from .metrics import count_metrics, object_errors
from .pipeline import run_pipeline


@lru_cache(maxsize=64)
def cached_image(sequence: str, frame: int) -> np.ndarray:
    return io.read_image(sequence, frame)


@lru_cache(maxsize=64)
def cached_tra(sequence: str, frame: int) -> np.ndarray:
    if sequence == config.TEST_SEQUENCE:
        raise PermissionError("Değerlendirme yardımcıları test etiketlerine erişemez.")
    return io.read_tra(sequence, frame)


def evaluate(spec: dict, refs: pd.DataFrame, run=None, exp_id: str = "", with_objects: bool = True,
             trace_steps: bool = True) -> tuple[pd.DataFrame, dict]:
    """``refs``: sequence, frame, ref_count sütunlu tablo (dev veya val)."""
    rows = []
    for _, r in refs.iterrows():
        seq, fr = str(r.sequence).zfill(2), int(r.frame)
        res = run_pipeline(spec, cached_image(seq, fr), with_stats=trace_steps)
        row = {"exp_id": exp_id, "sequence": seq, "frame": fr, "ref_count": int(r.ref_count),
               "pred_count": res["count"], "error": res["count"] - int(r.ref_count),
               "abs_error": abs(res["count"] - int(r.ref_count)), "time_ms": res["time_ms"]}
        if with_objects:
            row.update(object_errors(res["labels"], cached_tra(seq, fr)))
        rows.append(row)
        if run is not None and trace_steps:
            for t in res["trace"]:
                run.trace(exp_id=exp_id, frame=fr, **t)
    df = pd.DataFrame(rows)
    m = count_metrics(df.ref_count, df.pred_count, df.time_ms)
    if with_objects:
        for k in ("precision", "recall", "f1", "merge_loss", "split_fp", "spurious_fp", "miss"):
            m[k] = float(df[k].mean())
    return df, m
