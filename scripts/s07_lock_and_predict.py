"""S07 — Nihai pipeline'ın kilitlenmesi ve test tahminlerinin kaydedilmesi (yönerge §12).

1. Doğrulamada seçilen pipeline ve sabit baseline ``final_pipeline.json``'a yazılır.
2. 15 test görüntüsünün tamamında her iki yöntemle otomatik tahmin yapılır.
3. Test referansları OKUNMADAN tahminler ``test_predictions_locked.csv``'ye kaydedilir.
4. SHA-256 manifest yazılır. Ardından bu dosyalar AYRI bir git commit'i ile kaydedilmelidir.
"""
import _bootstrap  # noqa: F401
import json
from datetime import datetime

import pandas as pd

from cellcount import config, io, ops
from cellcount.evaluate import cached_image
from cellcount.lock import write_manifest
from cellcount.pipeline import normalize_spec, run_pipeline
from cellcount.reference import load_selected
from cellcount.runlog import RunLogger, package_versions


def main() -> None:
    if config.TEST_LOCKED_CSV.exists():
        raise SystemExit("test_predictions_locked.csv zaten var; kilitli tahminler yeniden üretilemez.")
    assert not io.test_access_granted(), "Bu adımda test referanslarına erişim olmamalı"
    sel = json.load(open(config.RESULTS_DIR / "validation" / "selection.json", encoding="utf-8"))
    cands = json.load(open(config.CONFIG_DIR / "candidates.json", encoding="utf-8"))
    hm = cands["hist_match_reference"]
    final_spec = normalize_spec(sel["final_spec"])
    baseline_spec = normalize_spec(sel["baseline_spec"])
    with RunLogger("s07_lock_and_predict", params={"final": final_spec["name"]}) as run:
        ops.set_hist_match_reference(hm, cached_image(hm.split("/")[0], int(hm.split("t")[-1])))
        final_doc = {
            "locked_at": datetime.now().isoformat(timespec="seconds"),
            "seed": config.SEED,
            "selected_pipeline": final_spec["name"],
            "selection_rule": sel["rule"],
            "selection_reason": sel["reason"],
            "validation_scores": sel["scores"],
            "hist_match_reference": hm,
            "final_pipeline": final_spec,
            "baseline": baseline_spec,
            "software": package_versions(),
            "note": "Bu dosya test referansları okunmadan önce yazılmış ve ayrı commit ile kilitlenmiştir.",
        }
        with open(config.FINAL_PIPELINE_JSON, "w", encoding="utf-8") as f:
            json.dump(final_doc, f, indent=2, ensure_ascii=False)
        run.artifact(config.FINAL_PIPELINE_JSON, "nihai pipeline")

        test = load_selected().query("group == 'test'")
        rows = []
        for _, r in test.iterrows():
            img = cached_image(r.sequence, int(r.frame))
            rb = run_pipeline(baseline_spec, img)
            rf = run_pipeline(final_spec, img)
            for t in rf["trace"]:
                run.trace(method="final", frame=int(r.frame), **t)
            for t in rb["trace"]:
                run.trace(method="baseline", frame=int(r.frame), **t)
            rows.append({"filename": r.filename, "sequence": r.sequence, "frame": int(r.frame), "block_id": r.block_id,
                         "baseline_pred": rb["count"], "final_pred": rf["count"],
                         "baseline_time_ms": round(rb["time_ms"], 3), "final_time_ms": round(rf["time_ms"], 3)})
            run.event("test_prediction", **rows[-1])
            run.info(f"{r.filename} [{r.block_id}] baseline={rb['count']:3d} nihai={rf['count']:3d}")
        pd.DataFrame(rows).to_csv(config.TEST_LOCKED_CSV, index=False)
        man = write_manifest()
        run.event("lock_manifest", **man)
        run.info("Kilit manifesti yazıldı. Şimdi AYRI bir commit atılmalı (s08 bunu doğrular).")


if __name__ == "__main__":
    main()
