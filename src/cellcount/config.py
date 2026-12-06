"""Proje sabitleri ve dizin yolları.

Veri kökü varsayılan olarak ``<repo>/data/Fluo-N2DH-GOWT1`` konumudur; farklı bir konum
``CELL_DATA_ROOT`` ortam değişkeniyle verilebilir (Colab için).
"""
from __future__ import annotations

import json
import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = REPO_ROOT / "config"
RESULTS_DIR = REPO_ROOT / "results"
LOGS_DIR = REPO_ROOT / "logs"
FIG_DIR = REPO_ROOT / "figures"
CHARTS_DIR = FIG_DIR / "charts"
DIAGRAMS_DIR = FIG_DIR / "diagrams"
PRIVATE_FIG_DIR = FIG_DIR / "private"  # veri görüntüsü içerir -> gitignore
REPORT_DIR = REPO_ROOT / "report"
REPORT_GEN_DIR = REPORT_DIR / "generated"

# Yönergenin kökte istediği dosyalar
SELECTED_FRAMES_CSV = REPO_ROOT / "selected_frames.csv"
EXPERIMENTS_CSV = REPO_ROOT / "experiments.csv"
VALIDATION_CSV = REPO_ROOT / "validation_results.csv"
FINAL_PIPELINE_JSON = REPO_ROOT / "final_pipeline.json"
TEST_LOCKED_CSV = REPO_ROOT / "test_predictions_locked.csv"
TEST_RESULTS_CSV = REPO_ROOT / "test_results.csv"


def load_project_config() -> dict:
    with open(CONFIG_DIR / "project.json", encoding="utf-8") as f:
        return json.load(f)


PROJECT = load_project_config()
SEED: int = int(PROJECT["seed"])
assert SEED == int(PROJECT["student_number"][-5:]) + 2026, "Seed formülü yönergeyle uyuşmuyor"

DEV_SEQUENCE: str = PROJECT["selection"]["dev_sequence"]
TEST_SEQUENCE: str = PROJECT["selection"]["test_sequence"]


def data_root() -> Path:
    env = os.environ.get(PROJECT["dataset"]["env_var"])
    return Path(env) if env else REPO_ROOT / PROJECT["dataset"]["default_root"]


def ensure_dirs() -> None:
    for d in (RESULTS_DIR, LOGS_DIR, CHARTS_DIR, DIAGRAMS_DIR, PRIVATE_FIG_DIR, REPORT_GEN_DIR):
        d.mkdir(parents=True, exist_ok=True)
