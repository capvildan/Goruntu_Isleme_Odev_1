"""Seed tabanlı, deterministik ve tekrarlanabilir kare seçimi (yönerge §3).

Kurallar:
1. Seq 01'den rastgele 5 doğrulama karesi seçilir.
2. Aynı sekanstan rastgele 10 geliştirme karesi seçilir.
3. Geliştirme ve doğrulama çakışmaz ve aralarında en az ``gap`` (=5) karelik zamansal boşluk
   bulunur. "5 karelik boşluk" = iki kare arasında en az 5 kare olması, yani |t_dev - t_val| >= gap + 1.
4. Seq 02'den rastgele 3 başlangıç noktası seçilir; her birinden ardışık 5 kare alınır.
5. Test blokları çakışmaz; ardışık iki blok arasında en az ``gap`` karelik boşluk vardır.
6. Koşullar sağlanmazsa **aynı üreteçle** (aynı seed) yeni çekiliş yapılır; deneme sayısı kaydedilir.
   Bu prosedür deterministiktir: aynı seed her zaman aynı sonucu verir.

Tek bir ``numpy.random.Generator(PCG64(seed))`` sırasıyla doğrulama → geliştirme → test için kullanılır.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np


@dataclass
class SelectionResult:
    seed: int
    validation: list[int]
    development: list[int]
    test_blocks: list[list[int]]
    attempts: dict = field(default_factory=dict)
    rejected: list = field(default_factory=list)


def min_gap_ok(a: list[int], b: list[int], gap: int) -> bool:
    """a ve b kümelerindeki her çift arasında en az ``gap`` kare bulunur mu?"""
    return all(abs(x - y) >= gap + 1 for x in a for y in b)


def blocks_ok(starts: list[int], length: int, gap: int, n_frames: int) -> bool:
    s = sorted(starts)
    if s[-1] + length - 1 > n_frames - 1:
        return False
    # blok i: [s_i, s_i+length-1]; sonraki blok başlangıcı ile arasında >= gap kare
    return all(s[i + 1] - (s[i] + length - 1) - 1 >= gap for i in range(len(s) - 1))


def select_frames(seed: int, dev_frames: list[int], test_frames: list[int], n_val: int = 5,
                  n_dev: int = 10, gap_dev_val: int = 5, n_blocks: int = 3, block_len: int = 5,
                  gap_blocks: int = 5, max_attempts: int = 1000) -> SelectionResult:
    rng = np.random.default_rng(seed)
    dev_frames = sorted(dev_frames)
    test_frames = sorted(test_frames)
    rejected = []

    # 1) + 2) doğrulama, ardından geliştirme
    for attempt in range(1, max_attempts + 1):
        val = sorted(int(x) for x in rng.choice(dev_frames, size=n_val, replace=False))
        eligible = [f for f in dev_frames if min_gap_ok([f], val, gap_dev_val)]
        if len(eligible) < n_dev:
            rejected.append({"stage": "dev_val", "attempt": attempt, "validation": val,
                             "reason": f"uygun geliştirme karesi {len(eligible)} < {n_dev}"})
            continue
        dev = sorted(int(x) for x in rng.choice(eligible, size=n_dev, replace=False))
        assert min_gap_ok(dev, val, gap_dev_val)
        dv_attempt = attempt
        break
    else:  # pragma: no cover
        raise RuntimeError("Geliştirme/doğrulama seçimi için deneme sınırı aşıldı")

    # 4) + 5) test blokları
    max_start = test_frames[-1] - block_len + 1
    candidates = [f for f in test_frames if f <= max_start]
    for attempt in range(1, max_attempts + 1):
        starts = sorted(int(x) for x in rng.choice(candidates, size=n_blocks, replace=False))
        if not blocks_ok(starts, block_len, gap_blocks, len(test_frames)):
            rejected.append({"stage": "test", "attempt": attempt, "starts": starts,
                             "reason": "bloklar çakışıyor veya boşluk < 5"})
            continue
        t_attempt = attempt
        break
    else:  # pragma: no cover
        raise RuntimeError("Test bloğu seçimi için deneme sınırı aşıldı")
    blocks = [[s + k for k in range(block_len)] for s in starts]
    return SelectionResult(seed=seed, validation=val, development=dev, test_blocks=blocks,
                           attempts={"dev_val": dv_attempt, "test": t_attempt}, rejected=rejected)


def to_rows(res: SelectionResult, dev_seq: str, test_seq: str) -> list[dict]:
    rows = []
    for f in res.development:
        rows.append({"group": "development", "sequence": dev_seq, "frame": f, "block_id": "",
                     "attempt": res.attempts["dev_val"]})
    for f in res.validation:
        rows.append({"group": "validation", "sequence": dev_seq, "frame": f, "block_id": "",
                     "attempt": res.attempts["dev_val"]})
    for b, block in enumerate(res.test_blocks, start=1):
        for f in block:
            rows.append({"group": "test", "sequence": test_seq, "frame": f, "block_id": f"B{b}",
                         "attempt": res.attempts["test"]})
    for r in rows:
        r["filename"] = f"{r['sequence']}/t{r['frame']:03d}.tif"
        r["seed"] = res.seed
    order = ["filename", "sequence", "frame", "group", "block_id", "seed", "attempt"]
    return [{k: r[k] for k in order} for r in rows]
