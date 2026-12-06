# Geliştirme Planı (Fazlı)

Her faz: amaç → işler (checklist) → kabul kriterleri (`docs/ACCEPTANCE_CRITERIA.md` içinde AC-Fx.y) → commit.
İşaretler: `[ ]` yapılmadı · `[x]` tamam. Faz sırası yönerge sırasıyla aynıdır ve **değiştirilemez** (özellikle F2 → F3 → … → F8 → F9).

## F0 — Ortam ve repo kurulumu
- [x] Python 3.12 venv (`.venv`), kütüphaneler (OpenCV, NumPy, SciPy, scikit-image, Matplotlib, pandas, seaborn, plotly, jupyter, pytest, tifffile+imagecodecs)
- [x] `git init` (main)
- [x] LaTeX derleyici (tectonic 0.17, `tools/`)
- [x] `requirements.txt` (sabit sürümler), `.gitignore`
- [x] Kural dosyaları: `CLAUDE.md`, `AGENTS.md`, klasör bazlı `CLAUDE.md`
- [x] Plan, kabul kriterleri, gereksinim matrisi, `progress.md`, `reviewer.md`, log→görsel eşlemesi
- [x] İlk commit

## F1 — Veri indirme ve ön inceleme (§2)
- [x] Training zip indirildi, açıldı (01, 02, *_GT/TRA, *_GT/SEG)
- [ ] `s00_download.py` (tekrarlanabilir indirme + bütünlük kontrolü)
- [ ] `s01_eda.py`: boyut, dtype, yoğunluk istatistikleri (her kare), histogramlar, zaman içinde parlaklık, Seq 01 GT'den hücre alanı/şekil/parlaklık dağılımları
- [ ] Zorluk analizi: temas eden hücreler, gürültü, düşük kontrast, düzensiz arka plan (görsel örnekler)
- [ ] Commit

## F2 — Seed ile veri seçimi (§3) — **algoritmadan önce**
- [ ] `selection.py` + `s02_select_frames.py` (seed 31027, deterministik tekrar prosedürü)
- [ ] `selected_frames.csv` (dosya adı, kare no, grup, sekans, seed, blok, deneme no)
- [ ] Seçim zaman çizelgesi grafiği
- [ ] Seçim testleri
- [ ] **Ayrı commit** (algoritma kodundan önce)

## F3 — Referans sayımlar (§4) — yalnız dev + val
- [ ] `reference.py` (TRA benzersiz pozitif etiket sayısı)
- [ ] `results/reference/dev_val_reference.csv`, notlar
- [ ] Görsel kontrol: dev/val üzerine TRA etiket bindirme (`figures/private/`)
- [ ] Commit

## F4 — Baseline (§5)
- [ ] Otsu + CCL (+ dev'den sabit min. alan sweep'i)
- [ ] Dev/val sonuçları, görselleştirme
- [ ] Commit

## F5 — Deneyler (§6–§10)
- [ ] İşlem kütüphanesi (`ops.py`) + JSON tanımlı pipeline motoru + trace
- [ ] Yoğunluk deneyleri (orijinal, contrast stretching, HE, CLAHE, histogram matching) + histogram şekli
- [ ] Filtre deneyleri (yok, Gauss 3/5/9, median 3/5, bilateral, keskinleştirme ×2)
- [ ] Segmentasyon (sabit, Otsu, adaptif ortalama/Gauss, K-means, Li/Triangle)
- [ ] Morfoloji (E, D, O, C; SE 3/5/9; O→C, C→O; delik doldurma)
- [ ] Temas eden hücre ayırma (distance transform + watershed, min_distance sweep)
- [ ] Parametre sweep'leri (eşik, sigma, blok boyutu, SE yarıçapı, min alan, CLAHE clip, watershed)
- [ ] ≥10 kontrollü deney → `experiments.csv` (Deney ID, Yoğunluk, Filtre, Segment., Morfoloji, Param., Count MAE + RMSE, Bias, süre, değişen faktör)
- [ ] ≥3 tam aday pipeline (`config/candidates.json`)
- [ ] Tüm dev görüntüleri için inceleme panoları (`figures/private/dev_review/`)
- [ ] Commit(ler)

## F6 — Doğrulama ve seçim (§11)
- [ ] Adaylar 5 val görüntüsünde: MAE, RMSE, ort. süre → `validation_results.csv`
- [ ] Seçim kuralı kodla uygulanır; gerekçe kaydı
- [ ] Commit

## F7 — Kilit ve test tahminleri (§12)
- [ ] `final_pipeline.json` (nihai + baseline parametreleri)
- [ ] 15 test karesi için nihai + baseline tahmini, **referans okunmadan** → `test_predictions_locked.csv`
- [ ] `results/lock/lock_manifest.json` (SHA-256)
- [ ] **Ayrı kilit commit'i**

## F8 — Test değerlendirmesi ve zamansal analiz (§13–§14)
- [ ] Kilit doğrulama → test referansları okunur
- [ ] `test_results.csv` (kare tablosu) + `results/test/test_summary.csv` (MAE, RMSE, Bias, Exact, süre)
- [ ] Zamansal grafikler (3 blok), ardışık fark analizi
- [ ] Hata analizi (birleşme/bölünme/kaçırma) + örnekler
- [ ] **Ayrı commit** (kilit commit'inden sonra)

## F9 — Görselleştirme, log paneli, notebook, README
- [ ] Şekil 1–6 + ek grafikler; `report/generated/*.tex` tabloları
- [ ] Log/trace paneli (Plotly HTML) + statik log grafikleri
- [ ] `main.ipynb` (tüm adımları sırayla çağırır; çıktılar temiz)
- [ ] `README.md` (§18.3 içeriği)
- [ ] e2e testler yeşil
- [ ] Commit

## F10 — IEEE rapor (§16–§17)
- [ ] `report/main.tex` (IEEEtran conference), 8 bölüm, Tablo 1–5, Şekil 1–6, kaynakça
- [ ] PDF derleme, sayfa sayısı kontrolü (6–8 + kaynakça/ek)
- [ ] Commit

## F11 — Son review
- [ ] `reviewer.md` kriterleriyle tam inceleme
- [ ] Gereksinim matrisi tüm satırlar ☑
- [ ] Temiz klondan yeniden üretim kontrolü (deterministik sonuçlar)
- [ ] Son commit
