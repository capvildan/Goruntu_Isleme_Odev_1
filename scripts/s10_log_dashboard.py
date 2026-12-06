"""S10 — Etkileşimli log / trace paneli (Plotly HTML).

Kaynaklar: logs/runs_index.csv, logs/runs/*/events.jsonl ve trace.jsonl, experiments.csv,
results/sweeps/*.csv, validation_results.csv, test_results.csv. Çıktı:
``figures/charts/dashboard.html`` (veri görüntüsü içermez; repoda tutulur).
"""
import _bootstrap  # noqa: F401
import json

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from cellcount import config, viz
from cellcount.runlog import RunLogger

FONT = dict(family="Inter, Segoe UI, Helvetica, Arial, sans-serif", size=12, color="#1F2937")


def latest_ok(stage):
    runs = sorted((config.LOGS_DIR / "runs").glob(f"*_{stage}"))
    ok = [r for r in runs if json.load(open(r / "meta.json", encoding="utf-8")).get("status") == "ok"]
    return ok[-1]


def main() -> None:
    with RunLogger("s10_log_dashboard") as run:
        idx = pd.read_csv(config.LOGS_DIR / "runs_index.csv")
        exp = pd.read_csv(config.EXPERIMENTS_CSV).fillna("")
        val = pd.read_csv(config.VALIDATION_CSV).fillna("")
        tr = pd.read_csv(config.TEST_RESULTS_CSV)
        trace = pd.read_json(latest_ok("s05_experiments") / "trace.jsonl", lines=True)
        ev = []
        for d in sorted((config.LOGS_DIR / "runs").iterdir()):
            for line in open(d / "events.jsonl", encoding="utf-8"):
                rec = json.loads(line)
                ev.append({"run": d.name, "kind": rec["kind"]})
        ev = pd.DataFrame(ev)

        fig = make_subplots(
            rows=4, cols=2, vertical_spacing=0.09, horizontal_spacing=0.08,
            subplot_titles=("Koşu süreleri (runs_index.csv)", "Olay türleri (events.jsonl)",
                            "Deney MAE (experiments.csv)", "Bias – MAE (deneyler)",
                            "Adım süreleri (trace.jsonl, s05)", "Doğrulama (validation_results.csv)",
                            "Test: zaman serisi (test_results.csv)", "Test: mutlak hata dağılımı"))
        col = ["#2563EB" if s == "ok" else "#E4572E" for s in idx.status]
        fig.add_bar(x=idx.run_id, y=idx.duration_s, marker_color=col, row=1, col=1, name="süre (s)",
                    hovertext=idx.stage + " · " + idx.git_commit.astype(str))
        kc = ev.groupby("kind").size().sort_values()
        fig.add_bar(y=kc.index, x=kc.values, orientation="h", marker_color="#0D9488", row=1, col=2, name="olay")
        stage_col = {"baseline": "#6B7280", "yoğunluk": "#0D9488", "filtre": "#2563EB", "segmentasyon": "#7C3AED",
                     "morfoloji": "#F59E0B", "ayırma": "#DB2777", "min alan": "#0EA5E9", "aday pipeline": "#111827"}
        fig.add_bar(x=exp["Deney ID"], y=exp["Count MAE"].clip(upper=25), marker_color=[stage_col[s] for s in exp["Aşama"]],
                    hovertext=exp["Değişen faktör"], row=2, col=1, name="dev MAE")
        e2 = exp[exp["Count MAE"] < 30]
        fig.add_scatter(x=e2["Bias"], y=e2["Count MAE"], mode="markers+text", text=e2["Deney ID"], textposition="top center",
                        marker=dict(color=[stage_col[s] for s in e2["Aşama"]], size=9), row=2, col=2, name="deney")
        for op, d in trace[trace.op != "to_float"].groupby("op"):
            fig.add_box(x=d.ms, name=op, orientation="h", row=3, col=1, boxpoints=False, showlegend=False)
        fig.update_xaxes(type="log", row=3, col=1)
        for c, color in (("Validation MAE", "#2563EB"), ("Validation RMSE", "#93C5FD")):
            fig.add_bar(x=val.Pipeline, y=val[c], name=c, marker_color=color, row=3, col=2)
        x = tr["Blok"] + "·t" + tr["Kare no"].astype(str)
        for c, color, dash in (("Gerçek sayı", "#111827", "solid"), ("Baseline tahmini", "#E4572E", "dash"), ("Nihai tahmin", "#2563EB", "solid")):
            fig.add_scatter(x=x, y=tr[c], mode="lines+markers", name=c, line=dict(color=color, dash=dash), row=4, col=1)
        fig.add_histogram(x=tr["Baseline mutlak hata"], name="Baseline |e|", marker_color="#E4572E", opacity=0.7, row=4, col=2)
        fig.add_histogram(x=tr["Nihai mutlak hata"], name="Nihai |e|", marker_color="#2563EB", opacity=0.7, row=4, col=2)
        fig.update_layout(height=1500, template="plotly_white", font=FONT, barmode="group", bargap=0.15,
                          title=dict(text=f"Hücre sayımı — log / trace paneli · seed {config.SEED} · {len(idx)} koşu", x=0.01),
                          legend=dict(orientation="h", y=-0.04), margin=dict(l=60, r=30, t=80, b=60))
        out = config.CHARTS_DIR / "dashboard.html"
        fig.write_html(out, include_plotlyjs="cdn", full_html=True)
        run.artifact(out, "etkileşimli log paneli")
        run.info(f"Panel yazıldı: {out}")


if __name__ == "__main__":
    viz.apply_style()
    main()
