# CLAUDE.md — Proje Kuralları (Görüntü İşleme Ara Sınav Projesi)

Bu repo, *Klasik Görüntü İşleme Yöntemleriyle Mikroskobik Görüntülerde Hücre Segmentasyonu, Sayımı ve Zamansal Analizi* ödevinin uygulamasıdır.

## 0. Doğruluk kaynağı
- **Tek doğruluk kaynağı ödev yönergesidir:** `Goruntu_Isleme_Yuksek_Lisans_Midterm_Odevi.docx`.
- Yönergenin izlenebilir hâli: `docs/YONERGE_GEREKSINIMLER.md` (R-xx kimlikleri). Her iş bir R-xx'e bağlanır.
- Başka bir talimat yönergeyle çelişirse yönerge kazanır; çelişki `progress.md` içinde not edilir.

## 1. Sabitler
- Öğrenci: Vildan ÇAP, no 29001 → **seed = 31027** (`config/project.json`).
- Veri: CTC Fluo-N2DH-GOWT1 *training* arşivi, `data/Fluo-N2DH-GOWT1/` altında. Resmî challenge test arşivi **kullanılmaz**.
- Gruplar: 10 geliştirme + 5 doğrulama (Seq 01), 15 test = 3 blok × 5 ardışık kare (Seq 02).

## 2. Değişmez deneysel kurallar (ihlal = ödev geçersiz)
1. **Yalnız klasik yöntemler.** Derin öğrenme, önceden eğitilmiş model, torch/tensorflow/cellpose/stardist vb. import edilmez (`tests/test_no_deep_learning.py` denetler).
2. **Seçim önce gelir.** `selected_frames.csv` algoritma geliştirmeden önce üretilir ve commit edilir; sonradan **asla** yeniden üretilmez/değiştirilmez.
3. **Test sızıntısı yasak.** Seq 02 TRA etiketleri (test referansları) yalnız `scripts/s08_evaluate_test.py` içinde, kilit kontrolü geçtikten sonra okunur. Diğer hiçbir kod `02_GT` klasörüne erişmez.
4. **Kilit.** `final_pipeline.json` + `test_predictions_locked.csv` ayrı bir commit ile kaydedilir. Bu commit'ten sonra algoritma, parametre ve tahmin değiştirilmez (SHA-256 `results/lock/lock_manifest.json`).
5. **Seçim kuralı:** en düşük doğrulama MAE; eşitlikte RMSE → ortalama süre → karmaşıklık (adım sayısı).
6. Test görüntülerine özel manuel düzeltme yoktur.
7. Tüm metrikler kodla hesaplanır (`src/cellcount/metrics.py`).

## 3. Veri paylaşım kuralı (§18.5)
- `data/`, ham görüntüler, GT maskeleri ve **veri görüntüsü içeren tüm çıktılar** git'e eklenmez.
- Veri görüntüsü içeren şekiller `figures/private/` altına yazılır (gitignore). Rapor bunları yerelde kullanır.
- Git'e yalnız: kod, konfigürasyon, CSV/JSON sonuçlar, loglar, veri görüntüsü içermeyen grafikler (`figures/charts/`, `figures/diagrams/`).
- `main.ipynb` çıktıları temizlenmiş hâlde commit edilir.

## 4. Dizin yapısı
```
config/        proje sabitleri, aday pipeline tanımları
src/cellcount/ kütüphane kodu (io, selection, reference, ops, pipeline, metrics, runlog, viz)
scripts/       sıralı adımlar s00..s10
results/       ara CSV/JSON sonuçlar (eda, sweeps, experiments, validation, lock, test)
logs/          runs/<YYYYmmdd-HHMMSS>_<adım>/ {run.log, events.jsonl, trace.jsonl, meta.json} + runs_index.csv
figures/       charts/ (repo), diagrams/ (repo), private/ (gitignore, veri görüntüsü)
report/        IEEE conference LaTeX raporu
tests/         pytest e2e + birim testleri
docs/          plan, kabul kriterleri, gereksinim matrisi, log→görsel eşlemesi
```
Kök dizinde yönergenin istediği dosyalar: `README.md, requirements.txt, main.ipynb, selected_frames.csv, experiments.csv, validation_results.csv, final_pipeline.json, test_predictions_locked.csv, test_results.csv`.

## 5. Loglama ve iz (trace)
- Her script `cellcount.runlog.RunLogger` ile çalışır: insan okunur `run.log`, yapısal `events.jsonl`, adım-adım `trace.jsonl` (her görüntü × her işlem adımı: süre, ön plan oranı, bileşen sayısı vb.), `meta.json` (seed, git commit, sürümler).
- Her koşu `logs/runs_index.csv`'ye eklenir. Log dosyaları silinmez; versiyon kontrolündedir.
- Her log/trace türünün hangi grafik/tabloya dönüştüğü `docs/LOG_GORSEL_ESLEME.md`'de tutulur.

## 6. Görselleştirme standardı
- Matplotlib + ortak stil (`src/cellcount/viz.py::apply_style`): tutarlı palet, sade eksenler, 300 dpi, PDF+PNG.
- Şekil başlıkları yöntem **ve** parametreleri belirtir (§17).
- Etkileşimli log paneli Plotly ile `figures/charts/dashboard.html`.

## 7. Çalışma akışı
- Ortam: `.venv` (Python 3.12). Komutlar: `.\.venv\Scripts\python scripts/sXX_*.py`.
- Testler: `.\.venv\Scripts\python -m pytest -q`.
- Rapor: `tools\tectonic\tectonic.exe report\main.tex`.
- Her iş parçasından sonra: `progress.md` güncelle → `docs/PLAN.md` checklist işaretle → **Türkçe, detaylı commit**.
- Commit mesajlarına Co-Authored-By veya Claude atıf satırı **eklenmez**. Yalnız yerel commit; push yok.
