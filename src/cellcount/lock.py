"""Nihai pipeline kilidi ve test erişim kontrolü (yönerge §12, §18.4).

Akış:
1. ``s07`` nihai pipeline'ı ``final_pipeline.json``'a, test tahminlerini
   ``test_predictions_locked.csv``'ye yazar ve ``write_manifest()`` ile SHA-256 özetlerini
   (algoritma kaynak kodu dahil) ``results/lock/lock_manifest.json``'a kaydeder.
2. Bu dosyalar ayrı bir git commit'i ile kaydedilir.
3. ``s08`` ``verify_and_grant()`` çağırır: özetler eşleşmeli, dosyalar git'te commit edilmiş
   ve çalışma kopyasında değişmemiş olmalıdır. Ancak bundan sonra test referansları okunabilir.
"""
from __future__ import annotations

import hashlib
import json
import subprocess
from datetime import datetime

from . import config, io

MANIFEST = config.RESULTS_DIR / "lock" / "lock_manifest.json"
ALGORITHM_SOURCES = ["src/cellcount/ops.py", "src/cellcount/pipeline.py"]
LOCKED_FILES = ["final_pipeline.json", "test_predictions_locked.csv"]


def sha256(path) -> str:
    # satır sonu farklarından etkilenmemek için LF'e normalize edilmiş içerik özetlenir
    data = (config.REPO_ROOT / path).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def write_manifest() -> dict:
    files = LOCKED_FILES + ALGORITHM_SOURCES
    man = {"created_at": datetime.now().isoformat(timespec="seconds"), "seed": config.SEED,
           "sha256": {f: sha256(f) for f in files}}
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    with open(MANIFEST, "w", encoding="utf-8") as f:
        json.dump(man, f, indent=2)
    return man


def _git(*args) -> str:
    return subprocess.run(["git", *args], cwd=config.REPO_ROOT, capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stdout.strip()


def verify_and_grant(require_git: bool = True) -> dict:
    with open(MANIFEST, encoding="utf-8") as f:
        man = json.load(f)
    mismatches = {k: v for k, v in man["sha256"].items() if sha256(k) != v}
    if mismatches:
        raise RuntimeError(f"Kilitli dosyalar değişmiş: {list(mismatches)}")
    info = {"manifest_ok": True}
    if require_git:
        files = LOCKED_FILES + ["results/lock/lock_manifest.json"]
        tracked = _git("ls-files", *files).splitlines()
        if sorted(tracked) != sorted(files):
            raise RuntimeError("Kilit dosyaları git'e commit edilmemiş")
        dirty = _git("status", "--porcelain", "--", *files, *ALGORITHM_SOURCES)
        if dirty:
            raise RuntimeError(f"Kilit dosyalarında commit edilmemiş değişiklik var:\n{dirty}")
        info["lock_commit"] = _git("log", "-1", "--format=%H", "--", "test_predictions_locked.csv")
        info["lock_commit_subject"] = _git("log", "-1", "--format=%s", "--", "test_predictions_locked.csv")
    io._grant_test_access_internal()
    return info
