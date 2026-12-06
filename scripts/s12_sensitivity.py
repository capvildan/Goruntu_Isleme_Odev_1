"""S12 — Nihai pipeline'da taranmamış sabit parametrelerin duyarlılık analizi (yönerge §20.4).

Kilitli nihai pipeline'daki varsayılan değerle bırakılan parametreler (watershed öncesi mesafe
haritası yumuşatma sigma'sı, yapılandırma elemanı şekli, HE bin sayısı) YALNIZ GELİŞTİRME
kümesinde tek tek değiştirilir. Bu analiz kilitten sonra yapıldığı için nihai pipeline'ı
DEĞİŞTİRMEZ; yalnız seçilen varsayılanların gerekçesini/duyarlılığını belgeler.
Test referanslarına erişilmez.
"""
import _bootstrap  # noqa: F401
import copy
import json

import pandas as pd

from cellcount import config, ops
from cellcount.evaluate import cached_image, evaluate
from cellcount.runlog import RunLogger

OUT = config.RESULTS_DIR / "sweeps" / "sensitivity_post_lock.csv"


def variant(spec, op, **params):
    s = copy.deepcopy(spec)
    for st in s["steps"]:
        if st["op"] == op:
            st.setdefault("params", {}).update(params)
    return s


def main() -> None:
    fp = json.load(open(config.FINAL_PIPELINE_JSON, encoding="utf-8"))
    final = fp["final_pipeline"]
    hm = fp["hist_match_reference"]
    ops.set_hist_match_reference(hm, cached_image("01", int(hm.split("t")[-1])))
    refs = pd.read_csv(config.RESULTS_DIR / "reference" / "dev_val_reference.csv", dtype={"sequence": str})
    dev = refs[refs.group == "development"]
    grid = [("watershed smooth_sigma", "watershed_split", "smooth_sigma", v) for v in (0.0, 1.0, 2.0, 3.0, 4.0)]
    grid += [("açma SE şekli", "opening", "shape", v) for v in ("disk", "square")]
    grid += [("HE bin sayısı", "hist_equalize", "nbins", v) for v in (64, 128, 256)]
    defaults = {"smooth_sigma": 2.0, "shape": "disk", "nbins": 256}
    with RunLogger("s12_sensitivity", params={"grid": [g[:3] + (str(g[3]),) for g in grid]}) as run:
        rows = []
        for name, op, key, val in grid:
            _, m = evaluate(variant(final, op, **{key: val}), dev, None, exp_id=f"SENS_{key}_{val}", trace_steps=False)
            rows.append({"parametre": name, "op": op, "anahtar": key, "deger": val,
                         "kilitli_varsayilan": val == defaults[key], "dev_MAE": m["MAE"], "dev_RMSE": m["RMSE"],
                         "dev_Bias": m["Bias"], "dev_F1": m["f1"]})
            run.event("sensitivity", **rows[-1])
            run.info(f"{name:<24} {str(val):<7} MAE={m['MAE']:.2f} RMSE={m['RMSE']:.2f} Bias={m['Bias']:+.2f} F1={m['f1']:.3f}")
        pd.DataFrame(rows).to_csv(OUT, index=False, float_format="%.4f")
        run.artifact(OUT, "kilit sonrası duyarlılık analizi (yalnız dev)")


if __name__ == "__main__":
    main()
