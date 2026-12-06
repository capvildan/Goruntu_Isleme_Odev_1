"""Performans metrikleri (yönerge §11, §13) ve nesne düzeyi hata analizi.

Sayım metrikleri (e = tahmin - gerçek):
    MAE  = mean(|e|)
    RMSE = sqrt(mean(e^2))
    Bias = mean(e)              (pozitif: fazla sayım, negatif: eksik sayım)
    Exact-count Accuracy = mean(e == 0)
"""
from __future__ import annotations

import numpy as np


def count_metrics(true, pred, times_ms=None) -> dict:
    t = np.asarray(true, dtype=float)
    p = np.asarray(pred, dtype=float)
    e = p - t
    out = {
        "n": int(len(t)),
        "MAE": float(np.mean(np.abs(e))),
        "RMSE": float(np.sqrt(np.mean(e ** 2))),
        "Bias": float(np.mean(e)),
        "ExactAcc": float(np.mean(e == 0)),
        "MaxAbsErr": float(np.max(np.abs(e))) if len(e) else 0.0,
        "MAPE": float(np.mean(np.abs(e) / np.maximum(t, 1))) * 100.0,
    }
    if times_ms is not None:
        out["mean_time_ms"] = float(np.mean(times_ms))
    return out


def object_errors(pred_labels: np.ndarray, gt_labels: np.ndarray) -> dict:
    """Tahmin nesnelerini TRA referans nesneleriyle eşleştirerek hata türlerini çıkarır.

    Her GT nesnesi en çok örtüştüğü tahmin nesnesine atanır.
      - TP: en az bir GT atanan tahmin nesnesi sayısı
      - merge: >=2 GT atanan tahmin nesnesi (birleşme / eksik ayırma); kayıp = atanan-1
      - FP: hiç GT atanmayan tahmin nesnesi; GT ile örtüşüyorsa ``split`` (parçalanma),
            hiç örtüşmüyorsa ``spurious`` (gürültü/artefakt)
      - miss: hiçbir tahmin nesnesiyle örtüşmeyen GT nesnesi
    Sayım hatası = n_pred - n_gt = FP - (miss + merge_loss).
    """
    g = gt_labels.astype(np.int64).ravel()
    p = pred_labels.astype(np.int64).ravel()
    n_gt = int(len(np.unique(g[g > 0])))
    n_pred = int(len(np.unique(p[p > 0])))
    both = (g > 0) & (p > 0)
    pairs, counts = np.unique(np.stack([g[both], p[both]]), axis=1, return_counts=True) if both.any() else (np.zeros((2, 0), int), np.zeros(0, int))
    gt2pred = {}
    for (gi, pi), c in zip(pairs.T, counts):
        if gi not in gt2pred or c > gt2pred[gi][1]:
            gt2pred[gi] = (pi, c)
    assigned = {}
    for gi, (pi, _) in gt2pred.items():
        assigned.setdefault(pi, []).append(gi)
    pred_ids = set(np.unique(p[p > 0]).tolist())
    overlapping_pred = set(pairs[1].tolist()) if pairs.size else set()
    tp = len(assigned)
    merges = sum(1 for v in assigned.values() if len(v) >= 2)
    merge_loss = sum(len(v) - 1 for v in assigned.values())
    fp_ids = pred_ids - set(assigned)
    split = len(fp_ids & overlapping_pred)
    spurious = len(fp_ids - overlapping_pred)
    miss = n_gt - len(gt2pred)
    prec = tp / n_pred if n_pred else 0.0
    rec = tp / n_gt if n_gt else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return {"n_gt": n_gt, "n_pred": n_pred, "tp": tp, "merge_objects": merges, "merge_loss": merge_loss,
            "split_fp": split, "spurious_fp": spurious, "miss": miss,
            "precision": prec, "recall": rec, "f1": f1}
