# Geliştirme Planı (Fazlı)

Her faz: amaç → işler (checklist) → kabul kriterleri (`docs/ACCEPTANCE_CRITERIA.md` içinde AC-Fx.y) → commit.
İşaretler: `[ ]` yapılmadı · `[x]` tamam. Faz sırası yönerge sırasıyla aynıdır ve **değiştirilemez** (özellikle F2 → F3 → … → F8 → F9).

## F0 — Ortam ve repo kurulumu
- [x] Python 3.12 venv (`.venv`), kütüphaneler (OpenCV, NumPy, SciPy, scikit-image, Matplotlib, pandas, seaborn, plotly, jupyter, pytest, tifffile+imagecodecs)
- [x] `git init` (main)
- [x] LaTeX derleyici (tectonic 0.17, `tools/`)
- [x] `requirements.txt` (sabit sürümler), `.gitignore`, `.gitattributes`
- [x] Kural dosyaları: `CLAUDE.md`, `AGENTS.md`, klasör bazlı `CLAUDE.md`
- [x] Plan, kabul kriterleri, gereksinim matrisi, `progress.md`, `reviewer.md`, log→görsel eşlemesi
- [x] İlk commit (`08f1d86`)

## F1 — Veri indirme ve ön inceleme (§2)
- [x] Training zip indirildi, açıldı (01, 02, *_GT/TRA, *_GT/SEG)
- [x] `s00_download.py` (tekrarlanabilir indirme + SHA-256 + klasör kontrolü)
- [x] `s01_eda.py`: boyut, dtype, yoğunluk istatistikleri (184 kare), histogramlar, zaman içinde parlaklık, Seq 01 GT'den hücre alanı/şekil/parlaklık, temas oranı
- [x] Zorluk analizi: temas eden hücreler, gürültü, düşük kontrast, düzensiz arka plan, sekanslar arası parlaklık farkı
- [x] Commit (`56479d0`)

## F2 — Seed ile veri seçimi (§3) — **algoritmadan önce**
- [x] `selection.py` + `s02_select_frames.py` (seed 31027, deterministik tekrar prosedürü)
- [x] `selected_frames.csv` (filename, sequence, frame, group, block_id, seed, attempt)
- [x] Seçim zaman çizelgesi grafiği
- [x] Seçim testleri
- [x] **Ayrı commit** (`a2c4a8e`, algoritma kodundan önce)

## F3 — Referans sayımlar (§4) — yalnız dev + val
- [x] `reference.py` (TRA benzersiz pozitif etiket sayısı)
- [x] `results/reference/dev_val_reference.csv`, `reference_notes.md`
- [x] Görsel kontrol panosu (`figures/private/reference_check_dev_val.png`)
- [x] Commit (`4feaa88`)

## F4 — Baseline (§5)
- [x] Otsu + CCL (+ dev'den sabit min. alan sweep'i → 50 px)
- [x] Dev sonuçları, görselleştirme
- [x] Commit (`dbb2ce2`)

## F5 — Deneyler (§6–§10)
- [x] İşlem kütüphanesi (`ops.py`) + JSON tanımlı pipeline motoru + trace
- [x] Yoğunluk deneyleri (orijinal, kontrast germe, HE, CLAHE, histogram eşleme, gamma) + histogram şekli
- [x] Filtre deneyleri (yok, Gauss 3/5/9, medyan 3/5, bilateral, Laplace, unsharp)
- [x] Segmentasyon (sabit, Otsu, adaptif Gauss/ortalama, K-means, Triangle, Li)
- [x] Morfoloji (E, D, O, C; SE 3/7; O→C, C→O, C→O→DD; delik doldurma)
- [x] Temas eden hücre ayırma (DT + watershed md 11/17/25, h-maksima)
- [x] 12 parametre sweep'i
- [x] 45 kontrollü deney → `experiments.csv`
- [x] 3 tam aday pipeline (`config/candidates.json`)
- [x] Commit (`e03e908`)
- [x] Eşitliklerin dondurulması (`config/frozen_decisions.json`) ve `--verify` yeniden üretim doğrulaması (metrikler + adaylar birebir)

## F6 — Doğrulama ve seçim (§11)
- [x] Adaylar 5 val görüntüsünde: MAE, RMSE, ort. süre → `validation_results.csv`
- [x] Seçim kuralı kodla uygulandı → Pipeline A
- [x] Commit (`af14bed`)

## F7 — Kilit ve test tahminleri (§12)
- [x] `final_pipeline.json` (nihai + baseline parametreleri)
- [x] 15 test karesi için tahminler, **referans okunmadan** → `test_predictions_locked.csv`
- [x] `results/lock/lock_manifest.json` (SHA-256)
- [x] **Ayrı kilit commit'i** (`1eae999`)

## F8 — Test değerlendirmesi ve zamansal analiz (§13–§14)
- [x] Kilit doğrulama → test referansları okundu
- [x] `test_results.csv` + `results/test/test_summary.csv`
- [x] Zamansal grafikler (3 blok), ardışık fark analizi
- [x] Hata analizi (birleşme/parçalanma/kaçırma/gürültü) + örnekler
- [x] **Ayrı commit** (`3c2b189`)

## F9 — Görselleştirme, log paneli, notebook, README
- [x] Şekil 1–6 + ek grafikler; `report/generated/*.tex` tabloları (`2e793e8`)
- [x] Log/trace paneli (Plotly HTML) + statik log grafikleri + konsol çıktısı görselleri
- [x] `main.ipynb` (tüm adımları sırayla çağırır; çıktılar temiz)
- [x] `README.md` (§18.3 içeriği)
- [x] e2e testler
- [x] Commit (`13b6f0c`)

## F10 — IEEE rapor (§16–§17)
- [x] `report/main.tex` (IEEEtran conference), 7 bölüm + kaynakça + ek, Tablo 1–5, Şekil 1–6
- [x] PDF derleme (gövde 7 sayfa, kaynakça s. 8, ekler s. 9–16)
- [x] Commit

## F11 — Son review
- [x] `reviewer.md` kriterleriyle tam inceleme
- [x] Gereksinim matrisi tüm satırlar ☑ (R-19.2 GitHub push kullanıcıda)
- [x] Yeniden üretim kontrolü (notebook uçtan uca + pytest 35/35)
- [x] Son commit
