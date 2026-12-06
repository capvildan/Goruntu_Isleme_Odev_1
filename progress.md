# progress.md — İlerleme Günlüğü

Kronolojik kayıt. Her girdi: tarih/saat, faz, yapılan, çıktılar, sonraki adım.

## 2026-12-06

### F0 — Ortam ve repo kurulumu
- Yönerge (`Goruntu_Isleme_Yuksek_Lisans_Midterm_Odevi.docx`) baştan sona okundu, `docs/YONERGE_GEREKSINIMLER.md` içine R-xx gereksinimleri olarak aktarıldı.
- Öğrenci no 29001 → seed **31027**.
- `git init -b main`; `.venv` (Python 3.12.10) oluşturuldu; OpenCV 5.1, NumPy 2.5, SciPy 1.18, scikit-image 0.26, Matplotlib 3.11, pandas 3.1, seaborn, plotly, jupyter, pytest, tifffile+imagecodecs kuruldu.
- Görüntüler LZW sıkıştırmalı TIFF → `imagecodecs` gerekli (eklendi).
- LaTeX: sistemde yoktu; kullanıcı onayıyla tectonic 0.17 `tools/` altına kuruldu.
- Veri seti indirildi (56.6 MB) ve açıldı: 01 ve 02 sekansları 92'şer kare (t000–t091), 1024×1024 uint8; TRA tüm kareleri kapsıyor, SEG kısmi.
- Kural/plan dosyaları yazıldı: `CLAUDE.md`, `AGENTS.md`, klasör `CLAUDE.md`'leri, `docs/PLAN.md`, `docs/ACCEPTANCE_CRITERIA.md`, `reviewer.md`, `docs/LOG_GORSEL_ESLEME.md`.
- Sonraki: F1 EDA, ardından F2 seçim (algoritmadan önce).
