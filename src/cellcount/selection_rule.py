"""Nihai pipeline seçim kuralı (yönerge §11).

Öncelik: (1) en düşük doğrulama MAE, (2) eşitlikte en düşük RMSE, (3) en kısa ortalama süre,
(4) en düşük karmaşıklık (adım sayısı). MAE/RMSE 1e-9 toleransla karşılaştırılır.
"""
from __future__ import annotations


def rank_key(row: dict) -> tuple:
    return (round(row["MAE"], 9), round(row["RMSE"], 9), row["mean_time_ms"], row["n_steps"])


def select_final(rows: list[dict]) -> tuple[dict, str]:
    ranked = sorted(rows, key=rank_key)
    best = ranked[0]
    reason = "en düşük doğrulama MAE"
    if len(ranked) > 1:
        second = ranked[1]
        if round(second["MAE"], 9) == round(best["MAE"], 9):
            reason = "MAE eşit → daha düşük RMSE"
            if round(second["RMSE"], 9) == round(best["RMSE"], 9):
                reason = "MAE ve RMSE eşit → daha kısa ortalama süre"
                if second["mean_time_ms"] == best["mean_time_ms"]:
                    reason = "MAE, RMSE, süre eşit → daha az adım"
    return best, reason
