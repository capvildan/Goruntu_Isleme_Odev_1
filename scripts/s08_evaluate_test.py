"""S08 — Bağımsız test performansı ve zamansal analiz (yönerge §13, §14).

Önce kilit doğrulanır (SHA-256 manifest + git commit kontrolü). Ancak bundan sonra Seq 02 TRA
test referansları okunur. Kilitli tahminler DEĞİŞTİRİLMEZ; nesne düzeyi hata analizi için
aynı kilitli pipeline yeniden çalıştırılır ve sayımların kilitli dosyayla birebir aynı olduğu
doğrulanır (tekrarlanabilirlik kontrolü).
"""
import _bootstrap  # noqa: F401
import json

import numpy as np
import pandas as pd

from cellcount import config, io, ops
from cellcount.evaluate import cached_image
from cellcount.lock import verify_and_grant
from cellcount.metrics import count_metrics, object_errors
from cellcount.pipeline import run_pipeline
from cellcount.reference import load_selected, load_test_reference_counts
from cellcount.runlog import RunLogger

OUT = config.RESULTS_DIR / "test"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with RunLogger("s08_evaluate_test") as run:
        lock_info = verify_and_grant(require_git=True)
        run.event("lock_verified", **lock_info)
        run.info(f"Kilit doğrulandı: {lock_info}")
        locked = pd.read_csv(config.TEST_LOCKED_CSV, dtype={"sequence": str})
        fp = json.load(open(config.FINAL_PIPELINE_JSON, encoding="utf-8"))
        hm = fp["hist_match_reference"]
        ops.set_hist_match_reference(hm, cached_image(hm.split("/")[0], int(hm.split("t")[-1])))
        ref = load_test_reference_counts(load_selected())
        df = locked.merge(ref[["frame", "ref_count"]], on="frame", how="left")
        assert df.ref_count.notna().all() and len(df) == 15

        err_rows = []
        for _, r in df.iterrows():
            img = cached_image(r.sequence, int(r.frame))
            gt = io.read_tra(r.sequence, int(r.frame))
            for method, spec, col in (("Baseline", fp["baseline"], "baseline_pred"),
                                      ("Nihai pipeline", fp["final_pipeline"], "final_pred")):
                res = run_pipeline(spec, img, with_stats=False)
                if res["count"] != int(r[col]):
                    raise RuntimeError(f"Tekrarlanabilirlik hatası: {method} t{r.frame} {res['count']} != {r[col]}")
                e = object_errors(res["labels"], gt)
                err_rows.append({"method": method, "frame": int(r.frame), "block_id": r.block_id, **e})
        run.info("Kilitli tahminler yeniden üretildi: 30/30 birebir aynı.")
        errs = pd.DataFrame(err_rows)
        errs.to_csv(OUT / "error_analysis.csv", index=False, float_format="%.4f")

        res_tab = pd.DataFrame({
            "Kare": [f"Frame {i}" for i in range(1, 16)],
            "Dosya": df.filename, "Blok": df.block_id, "Kare no": df.frame,
            "Gerçek sayı": df.ref_count.astype(int),
            "Baseline tahmini": df.baseline_pred, "Nihai tahmin": df.final_pred,
            "Baseline mutlak hata": (df.baseline_pred - df.ref_count).abs().astype(int),
            "Nihai mutlak hata": (df.final_pred - df.ref_count).abs().astype(int),
            "Baseline işaretli hata": (df.baseline_pred - df.ref_count).astype(int),
            "Nihai işaretli hata": (df.final_pred - df.ref_count).astype(int),
            "Baseline süre (ms)": df.baseline_time_ms, "Nihai süre (ms)": df.final_time_ms,
        })
        res_tab.to_csv(config.TEST_RESULTS_CSV, index=False, float_format="%.3f")
        run.artifact(config.TEST_RESULTS_CSV, "test sonuçları")

        summ = []
        for method, col, tcol in (("Baseline", "baseline_pred", "baseline_time_ms"),
                                  ("Nihai pipeline", "final_pred", "final_time_ms")):
            m = count_metrics(df.ref_count, df[col], df[tcol])
            e = errs[errs.method == method]
            summ.append({"Yöntem": method, "MAE": m["MAE"], "RMSE": m["RMSE"], "Bias": m["Bias"],
                         "Exact-count Accuracy": m["ExactAcc"], "Ortalama süre (ms)": m["mean_time_ms"],
                         "Maks. mutlak hata": m["MaxAbsErr"], "MAPE (%)": m["MAPE"],
                         "Precision": e.precision.mean(), "Recall": e.recall.mean(), "F1": e.f1.mean()})
            run.event("test_metrics", method=method, **m)
            run.info(f"{method:<15} MAE={m['MAE']:.3f} RMSE={m['RMSE']:.3f} Bias={m['Bias']:+.3f} "
                     f"Exact={m['ExactAcc']:.3f} t={m['mean_time_ms']:.1f} ms")
        pd.DataFrame(summ).to_csv(OUT / "test_summary.csv", index=False, float_format="%.4f")

        # Blok bazında metrikler ve zamansal farklar
        blk, deltas = [], []
        for b, d in df.groupby("block_id"):
            d = d.sort_values("frame")
            for method, col in (("Baseline", "baseline_pred"), ("Nihai pipeline", "final_pred")):
                m = count_metrics(d.ref_count, d[col])
                dg, dp = np.diff(d.ref_count.values), np.diff(d[col].values)
                blk.append({"block_id": b, "frames": f"{d.frame.min()}–{d.frame.max()}", "method": method,
                            "MAE": m["MAE"], "RMSE": m["RMSE"], "Bias": m["Bias"], "ExactAcc": m["ExactAcc"],
                            "gt_range": int(d.ref_count.max() - d.ref_count.min()),
                            "pred_range": int(d[col].max() - d[col].min()),
                            "temporal_delta_MAE": float(np.mean(np.abs(dp - dg))),
                            "n_inconsistent_jumps": int(np.sum(np.abs(dp - dg) >= 2))})
            for i in range(1, len(d)):
                a, c = d.iloc[i - 1], d.iloc[i]
                deltas.append({"block_id": b, "from": int(a.frame), "to": int(c.frame),
                               "gt_delta": int(c.ref_count - a.ref_count),
                               "baseline_delta": int(c.baseline_pred - a.baseline_pred),
                               "final_delta": int(c.final_pred - a.final_pred)})
        pd.DataFrame(blk).to_csv(OUT / "block_metrics.csv", index=False, float_format="%.4f")
        pd.DataFrame(deltas).to_csv(OUT / "temporal_deltas.csv", index=False)
        with open(OUT / "evaluation_meta.json", "w", encoding="utf-8") as f:
            json.dump({"lock": lock_info, "evaluated_pipeline": fp["selected_pipeline"]}, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
