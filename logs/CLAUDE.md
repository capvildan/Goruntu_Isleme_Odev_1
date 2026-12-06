# logs/ kuralları
- Yapı: `logs/runs/<YYYYmmdd-HHMMSS>_<adım>/` → `run.log` (metin), `events.jsonl` (olaylar), `trace.jsonl` (görüntü × işlem adımı izi), `meta.json` (seed, git commit, paket sürümleri, parametreler).
- `logs/runs_index.csv`: run_id, adım, başlangıç, süre, durum, git commit, olay/iz sayısı.
- Loglar silinmez/düzenlenmez; versiyon kontrolündedir. Veri görüntüsü içermez.
- Log → görsel eşlemesi: `docs/LOG_GORSEL_ESLEME.md`.
