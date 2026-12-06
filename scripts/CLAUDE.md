# scripts/ kuralları
- Scriptler numara sırasıyla çalışır: s00 indirme → s01 EDA → s02 seçim → s03 referans (dev/val) → s04 baseline → s05 deneyler → s06 doğrulama → s07 kilit + test tahmini → s08 test değerlendirme → s09 şekiller → s10 log paneli.
- `s02` yalnız bir kez çalışır; `selected_frames.csv` varsa üzerine yazmaz (`--force` yok).
- `s07` test referansı okumaz; `s08` kilit doğrulamadan referans okumaz.
- Her script `RunLogger` bağlamında çalışır ve çıktılarını `results/`, `figures/`, köke yazar.
