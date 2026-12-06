# Klasik Görüntü İşleme ile Mikroskobik Görüntülerde Hücre Segmentasyonu, Sayımı ve Zamansal Analizi

Görüntü İşleme dersi yüksek lisans ara sınav projesi — **Vildan ÇAP** (öğrenci no 29001), Üsküdar Üniversitesi, Yapay Zeka Mühendisliği Yüksek Lisans Programı.

Repository: <https://github.com/capvildan/Goruntu_Isleme_Odev_1>

Cell Tracking Challenge **Fluo-N2DH-GOWT1** veri setindeki floresan mikroskobi görüntülerinde hücre (çekirdek) sayımı,
yalnızca **klasik görüntü işleme** yöntemleriyle (OpenCV, NumPy, SciPy, scikit-image) yapılır. Yoğunluk dönüşümleri,
filtreler, segmentasyon ve morfolojik işlemler kontrollü deneylerle karşılaştırılır; en uygun pipeline doğrulama kümesinde
seçilir, test tahminleri referanslar okunmadan kilitlenir ve bağımsız test kümesinde baseline ile karşılaştırılır.

## Veri seti

- Sayfa: <https://celltrackingchallenge.net/2d-datasets/>
- Eğitim arşivi (kullanılan tek arşiv): <https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip>
- Arşiv `data/` klasörüne açılmalıdır: `data/Fluo-N2DH-GOWT1/{01,02,01_GT,02_GT}`. `scripts/s00_download.py` bunu otomatik yapar.
  Farklı bir konum için `CELL_DATA_ROOT` ortam değişkeni kullanılabilir.
- Veri seti görüntüleri, referans maskeleri ve bunlardan türetilen görseller **repoya eklenmez** (`.gitignore`).

## Tekrarlanabilirlik

| Bilgi | Değer |
|---|---|
| Random seed | **31027** (= öğrenci no son 5 hane 29001 + 2026) |
| Geliştirme (Seq 01, 10 kare) | 0, 4, 36, 37, 42, 46, 47, 50, 79, 80 |
| Doğrulama (Seq 01, 5 kare) | 16, 25, 57, 72, 91 |
| Test (Seq 02, 3 × 5 ardışık) | B1: 3–7, B2: 30–34, B3: 45–49 |
| Python | 3.12 |
| Kütüphane sürümleri | `requirements.txt` (sabitlenmiş) |

Seçim algoritması (`src/cellcount/selection.py`): tek `numpy.random.default_rng(31027)` üreteciyle sırasıyla 5 doğrulama,
10 geliştirme (doğrulamaya en az 5 kare uzaklıkta, |Δt| ≥ 6) ve 3 test bloğu (çakışmaz, aralarında ≥ 5 kare) çekilir;
koşul sağlanmazsa aynı üreteçle deterministik yeniden çekiliş yapılır (bu seed ile ilk denemede sağlandı).

### Yazılım sürümleri (sonuçların üretildiği ortam)

| Bileşen | Sürüm |
|---|---|
| Python | 3.12.10 (Windows 10) |
| NumPy | 2.5.5 |
| SciPy | 1.18.1 |
| OpenCV (opencv-python-headless) | 5.1.0.95 |
| scikit-image | 0.26.0 |
| Matplotlib | 3.11.2 |
| pandas | 3.1.2 |
| tifffile / imagecodecs | 2026.11.26 / 2026.11.11 |
| Plotly | 7.2.0 |
| LaTeX | tectonic 0.17.0 (XeTeX), IEEEtran conference |

Her koşunun tam ortam bilgisi (paket sürümleri, git commit, seed) `logs/runs/<koşu>/meta.json` içinde kayıtlıdır.

## Kurulum

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
```

## Çalıştırma

### Jupyter
```bash
jupyter notebook main.ipynb
```
Notebook'u repo kökünde açıp **Run All** yapmanız yeterlidir; veri yoksa indirilir.

### Google Colab
1. `main.ipynb`'yi GitHub'dan Colab'da açın.
2. Notebook repoyu varsayılan olarak `https://github.com/capvildan/Goruntu_Isleme_Odev_1.git` adresinden klonlar (farklı bir çatal için `CELL_REPO_URL` ortam değişkeni).
3. **Run All**. Notebook repoyu klonlar, eksik paketleri kurar, veriyi indirir.

### Komut satırı (aynı sıra)
```bash
python scripts/s00_download.py          # §2  veri indirme / doğrulama
python scripts/s01_eda.py               # §2  ön inceleme
python scripts/s02_select_frames.py     # §3  seçim (mevcutsa yalnız doğrular)
python scripts/s03_reference_counts.py  # §4  dev/val referansları
python scripts/s04_baseline.py          # §5  baseline
python scripts/s05_experiments.py       # §6–§10 deneyler (sonuçlar varken: --verify)
python scripts/s06_validation.py        # §11 doğrulama ve seçim
python scripts/s07_lock_and_predict.py  # §12 kilit + test tahmini (yalnız bir kez) → AYRI commit
python scripts/s08_evaluate_test.py     # §13–§14 test değerlendirme (kilit doğrulanınca)
python scripts/s09_figures.py           # şekiller, LaTeX tabloları
python scripts/s10_log_dashboard.py     # etkileşimli log paneli
python -m pytest -q                     # testler
```

## Nihai pipeline (Pipeline A)

`final_pipeline.json`:

1. Gri okuma (uint8 → [0,1] float)
2. **Histogram eşitleme** (256 bin) — sönük çekirdekleri arka plandan ayırır
3. Filtre yok (Gauss/medyan dev hatasını artırdı)
4. **Adaptif Gauss eşikleme** (blok 151 px, ofset c = 0.05)
5. **Açma** (disk, r = 3) → **delik doldurma**
6. **Öklid mesafe dönüşümü + watershed** (min_distance = 25) — temas eden çekirdekleri ayırır
7. 8-komşu bağlı bileşen sayımı, **min. alan 100 px**

Baseline: gri okuma → Otsu → bağlı bileşen etiketleme → sayım (min. alan 50 px, geliştirme verisiyle belirlendi).

| Küme | Baseline MAE | Nihai MAE |
|---|---|---|
| Geliştirme (10) | 5.80 | 1.00 |
| Doğrulama (5) | 2.40 | 1.20 |
| Test (15) | 7.33 | 4.40 |

Test özet metrikleri `results/test/test_summary.csv`, kare bazında sonuçlar `test_results.csv` içindedir.

## Test güvenliği (veri sızıntısının önlenmesi)

- Seq 02 TRA etiketleri `src/cellcount/io.py` içinde kilitlidir; kilit açılmadan okunmaya çalışılırsa `PermissionError`.
- `s07` nihai pipeline'ı ve test tahminlerini yazar, SHA-256 manifest üretir; bu dosyalar **ayrı commit** ile kaydedildi
  (`git log -- test_predictions_locked.csv`).
- `s08` manifesti ve git durumunu doğrulamadan referans okumaz; kilitli tahminleri yeniden üretip birebir eşleştiğini kontrol eder.
- `tests/test_integrity.py` commit sırasını (seçim → algoritma; kilit → değerlendirme), kilit dosyalarının değişmediğini,
  derin öğrenme kütüphanesi kullanılmadığını ve veri görüntülerinin repoda olmadığını denetler.
- Deneylerde MAE ve RMSE'si birebir eşit seçeneklerin eşitliği ölçülen süreyle bozulmuştu; süre gürültülü olduğundan bu kararlar
  `config/frozen_decisions.json` ile dondurulmuştur (yeniden koşuda aynı sonuçlar).

## Üretilen dosyalar

| Dosya | İçerik |
|---|---|
| `selected_frames.csv` | Seçilen kareler: dosya adı, sekans, kare no, grup, blok, seed, deneme no |
| `experiments.csv` | 45 kontrollü deney + 3 aday: Deney ID, aşama, değişen faktör, Yoğunluk, Filtre, Segment., Morfoloji, Ayırma, Param., Count MAE, RMSE, Bias, Exact Acc, süre, nesne düzeyi F1 ve hata türleri, adım JSON'u |
| `validation_results.csv` | Adayların doğrulama MAE, RMSE, ort. süre, seçim |
| `final_pipeline.json` | Nihai pipeline ve baseline konfigürasyonu, seçim gerekçesi, yazılım sürümleri |
| `test_predictions_locked.csv` | Referanslar okunmadan kaydedilen test tahminleri (baseline + nihai) |
| `test_results.csv` | 15 test karesi: gerçek, tahminler, mutlak/işaretli hatalar |
| `results/eda/` | Veri istatistikleri, histogramlar, hücre morfolojisi |
| `results/reference/` | Dev/val referans sayıları ve notlar |
| `results/sweeps/` | 12 parametre sweep'i (dev) |
| `results/experiments/` | Deney × görüntü sonuçları, pipeline tanımları |
| `results/validation/`, `results/test/` | Kare bazında sonuçlar, blok metrikleri, zamansal farklar, hata analizi |
| `results/lock/lock_manifest.json` | Kilit SHA-256 manifesti |
| `figures/charts/` | Veri görüntüsü içermeyen grafikler (PNG + PDF) ve `dashboard.html` log paneli |
| `figures/diagrams/` | Nihai pipeline ve metodoloji akış diyagramları |
| `figures/private/` | Veri görüntüsü içeren şekiller (yalnız rapor için, repoda yok) |
| `logs/runs/<zaman>_<adım>/` | Her koşu için `run.log`, `events.jsonl`, `trace.jsonl`, `meta.json`; dizin: `logs/runs_index.csv` |
| `report/` | IEEE conference formatında LaTeX rapor (`main.tex`, `main.pdf`) |

Log ve trace kayıtlarının hangi grafik/tabloya dönüştüğü: `docs/LOG_GORSEL_ESLEME.md`.

## Proje yönetimi dosyaları

`CLAUDE.md` / `AGENTS.md` (kurallar), `docs/YONERGE_GEREKSINIMLER.md` (yönerge → gereksinim matrisi), `docs/PLAN.md`
(fazlı plan + checklist), `docs/ACCEPTANCE_CRITERIA.md`, `progress.md` (ilerleme günlüğü), `reviewer.md` (inceleme kriterleri).
