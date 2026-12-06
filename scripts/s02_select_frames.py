"""S02 — Geliştirme, doğrulama ve test karelerinin seçimi (yönerge §3).

Algoritma geliştirmeden ÖNCE bir kez çalıştırılır. ``selected_frames.csv`` mevcutsa
yeniden seçim yapılmaz; yalnız aynı seed ile yeniden hesaplanıp dosyayla birebir aynı olduğu
doğrulanır (yeniden seçim yönergece yasaktır).
"""
import _bootstrap  # noqa: F401
import json

import matplotlib.pyplot as plt
import pandas as pd

from cellcount import config, io, viz
from cellcount.runlog import RunLogger
from cellcount.selection import select_frames, to_rows


def compute():
    sel = config.PROJECT["selection"]
    res = select_frames(
        config.SEED, io.list_frames(config.DEV_SEQUENCE), io.list_frames(config.TEST_SEQUENCE),
        n_val=sel["n_validation"], n_dev=sel["n_development"], gap_dev_val=sel["min_gap_dev_val"],
        n_blocks=sel["n_test_blocks"], block_len=sel["test_block_length"],
        gap_blocks=sel["min_gap_test_blocks"], max_attempts=sel["max_attempts"])
    return res, pd.DataFrame(to_rows(res, config.DEV_SEQUENCE, config.TEST_SEQUENCE))


def plot_timeline(df: pd.DataFrame) -> None:
    viz.apply_style()
    fig, ax = plt.subplots(figsize=(7.2, 1.6))
    lanes = {("01", "development"): 1.0, ("01", "validation"): 1.0, ("02", "test"): 0.0}
    for (seq, grp), y in lanes.items():
        d = df[(df.sequence == seq) & (df.group == grp)]
        ax.scatter(d.frame, [y] * len(d), marker="s", s=34, color=viz.GROUP_COLORS[grp],
                   label={"development": "Geliştirme (10)", "validation": "Doğrulama (5)", "test": "Test (3×5)"}[grp],
                   edgecolor="white", lw=0.5, zorder=3)
    for b, d in df[df.group == "test"].groupby("block_id"):
        ax.annotate(b, (d.frame.mean(), 0.0), xytext=(0, 8), textcoords="offset points", ha="center",
                    fontsize=7, color=viz.GROUP_COLORS["test"], fontweight="bold")
    ax.set_yticks([0, 1]); ax.set_yticklabels(["Seq 02", "Seq 01"])
    ax.set_xlim(-2, 93); ax.set_ylim(-0.6, 1.6); ax.set_xlabel("Kare numarası (t)")
    ax.set_title(f"Seed {config.SEED} ile seçilen kareler")
    ax.grid(axis="y", visible=False)
    ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.45))
    viz.save(fig, config.CHARTS_DIR / "selection_timeline")


def main() -> None:
    with RunLogger("s02_select_frames", params=config.PROJECT["selection"] | {"seed": config.SEED}) as run:
        res, df = compute()
        if config.SELECTED_FRAMES_CSV.exists():
            old = pd.read_csv(config.SELECTED_FRAMES_CSV, dtype={"sequence": str}).fillna("")
            same = old[["sequence", "frame", "group"]].astype(str).equals(df[["sequence", "frame", "group"]].astype(str))
            run.event("reproducibility_check", identical=bool(same))
            run.info(f"selected_frames.csv mevcut; yeniden hesaplama aynı mı? {same}")
            if not same:
                raise RuntimeError("Yeniden hesaplanan seçim kayıtlı dosyadan farklı!")
        else:
            df.to_csv(config.SELECTED_FRAMES_CSV, index=False)
            run.artifact(config.SELECTED_FRAMES_CSV, "seçilen kareler")
            run.info("selected_frames.csv yazıldı")
        for r in res.rejected:
            run.event("rejected_draw", **r)
        info = {"seed": res.seed, "validation": res.validation, "development": res.development,
                "test_blocks": res.test_blocks, "attempts": res.attempts, "n_rejected": len(res.rejected)}
        run.event("selection", **info)
        run.info(json.dumps(info))
        out = config.RESULTS_DIR / "selection"
        out.mkdir(parents=True, exist_ok=True)
        with open(out / "selection_record.json", "w", encoding="utf-8") as f:
            json.dump(info | {"rejected": res.rejected}, f, indent=2, ensure_ascii=False)
        plot_timeline(df)


if __name__ == "__main__":
    main()
