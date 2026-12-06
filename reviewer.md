# reviewer.md — İnceleme Kriterleri

Son incelemede her madde **kanıtla** işaretlenir. Kaynak: ödev yönergesi (tek doğruluk kaynağı), `docs/YONERGE_GEREKSINIMLER.md`, `docs/ACCEPTANCE_CRITERIA.md`.

## A. Deneysel bütünlük (en kritik)
- [x] A1. Seed 31027 = 29001 + 2026; `selected_frames.csv` içinde yazılı.
- [x] A2. Seçim commit'i ilk algoritma commit'inden önce; dosya sonradan değişmemiş (`git log --follow selected_frames.csv` tek commit).
- [x] A3. Dev/val çakışmaz, ≥5 kare boşluk; test blokları 3×5 ardışık, çakışmaz, ≥5 kare boşluk.
- [x] A4. `02_GT` yalnız `s08_evaluate_test.py`/`reference.load_test_reference_counts` içinde geçiyor.
- [x] A5. Kilit commit'i (final_pipeline.json + test_predictions_locked.csv) değerlendirme commit'inden ayrı ve önce.
- [x] A6. Kilit sonrası bu iki dosya değişmemiş (`git log` + SHA-256 manifest).
- [x] A7. Hiçbir parametre test sonucu görülerek seçilmemiş (deney/sweep logları yalnız dev; seçim yalnız val).
- [x] A8. Derin öğrenme / önceden eğitilmiş model yok.

## B. Kapsam (yönerge maddeleri)
- [x] B1. Baseline: gri → Otsu → CCL → sayım → görselleştirme.
- [x] B2. ≥3 yoğunluk konfig. (orijinal dahil) + öncesi/sonrası + histogram.
- [x] B3. Gauss ≥2 kernel, median, konvolüsyonla keskinleştirme, filtresiz.
- [x] B4. Sabit, Otsu, adaptif (+ek) segmentasyon.
- [x] B5. Erosion, dilation, opening, closing; ≥2 SE; farklı sıralar; temas eden hücre ayırma.
- [x] B6. ≥10 kontrollü deney, tek faktör değişimi belgelenmiş.
- [x] B7. ≥3 aday pipeline, tüm dev görüntülerinde.
- [x] B8. Val: MAE, RMSE, süre; seçim kuralı doğru uygulanmış.
- [x] B9. Test: MAE, RMSE, Bias, Exact-count Acc, süre; baseline ve nihai.
- [x] B10. Zamansal analiz: 3 blok, aynı grafikte gerçek+baseline+nihai, ani değişimler tartışılmış.

## C. Rapor
- [~] C1. IEEE conference formatı; başlık, yazar bloğu, özet, anahtar kelimeler. *(Bölüm/program adı kullanıcıdan bekleniyor; yer tutucu var.)*
- [x] C2. Bölümler §16.1–16.8 sırasıyla.
- [x] C3. Tablo 1–5 ve Şekil 1–6 var, numaralı, metinde anılmış ve yorumlanmış.
- [x] C4. Şekil başlıkları yöntem ve parametreleri belirtiyor; karşılaştırmalar aynı görüntü üzerinde.
- [x] C5. §15'teki 9 soru cevaplanmış; nicel + görsel birlikte.
- [x] C6. Gövde 6–8 sayfa; hizalama/taşma yok (overfull box kontrolü).
- [x] C7. Rapordaki sayılar CSV ile tutarlı.
- [x] C8. Kaynakça: veri seti (CTC), Otsu, CLAHE, watershed, OpenCV, scikit-image vb.
- [x] C9. Log/trace görselleri raporda referanslı (ek).

## D. Repo ve tekrarlanabilirlik
- [x] D1. Zorunlu dosyalar kökte: README.md, requirements.txt, main.ipynb, selected_frames.csv, experiments.csv, validation_results.csv, final_pipeline.json, test_predictions_locked.csv, test_results.csv.
- [x] D2. README: açıklama, indirme linki, seed, gereksinimler, Colab/Jupyter talimatı, sıra, nihai pipeline, CSV/grafik açıklamaları.
- [x] D3. Veri yerleştirilince ek düzenleme olmadan çalışıyor (`DATA_ROOT` varsayılanı).
- [x] D4. Veri görüntüsü/GT/türev görsel git'te yok; notebook çıktıları temiz.
- [x] D5. `pytest` yeşil; e2e test geçiyor.
- [x] D6. Loglar `logs/runs/` altında indeksli; `runs_index.csv` güncel.
- [x] D7. Commit mesajları Türkçe, açıklayıcı; atıf satırı yok.

## E. Kod kalitesi
- [x] E1. Okunabilir isimler, docstring'ler, sabitler config'te.
- [x] E2. Pipeline'lar veri olarak (JSON) tanımlı; aynı motorla çalışıyor.
- [x] E3. Süre ölçümü yalnız işleme (I/O hariç), `perf_counter`.

## İnceleme sonucu (2026-12-06, 19:15)

| Alan | Sonuç | Kanıt |
|---|---|---|
| A. Deneysel bütünlük | ✅ 8/8 | Commit sırası: seçim `a2c4a8e` → algoritma `dbb2ce2` → kilit `1eae999` → değerlendirme `3c2b189`; `selected_frames.csv`, `final_pipeline.json`, `test_predictions_locked.csv` tek commit'te; SHA-256 manifest eşleşiyor; `tests/test_integrity.py` yeşil |
| B. Kapsam | ✅ 10/10 | `experiments.csv` (45 kontrollü + 3 aday), `validation_results.csv`, `test_results.csv`, `results/test/*` |
| C. Rapor | ✅ 8/9, C1 kısmi | `report/main.pdf`: gövde 7 sayfa (s. 1–7), kaynakça s. 8, ekler s. 9–16; overfull/eksik karakter uyarısı yok; Tablo 1–5 ve Şekil 1–6 yönerge sırasıyla |
| D. Repo | ✅ 7/7 | 35/35 pytest; notebook uçtan uca çalıştı; repoda veri görüntüsü yok; Türkçe commit'ler, atıf satırı yok |
| E. Kod kalitesi | ✅ 3/3 | JSON tanımlı pipeline'lar, `perf_counter` ile yalnız işlem süresi |

Açık kalan (kullanıcıya ait): raporda bölüm/program adı; GitHub'a push ve repo bağlantısı (§18.2, §19.2); repo private ise öğretim elemanına erişim.

Dürüstlük notları (raporda da yer alıyor):
- Testte doğrulamaya göre belirgin bozulma (val MAE 1.20 → test 4.40) var; nedeni Seq 02'deki alan kayması, test verisi ayarda kullanılmadı.
- Watershed'in sayım kazancı hata telafisinden kaynaklanıyor (birleşme hatası hiç yok); nesne düzeyi F1 hafif düşüyor.
- Deneylerdeki iki eşitlik ölçülen süreyle bozulmuştu; kararlar `config/frozen_decisions.json` ile donduruldu ve yeniden koşu birebir aynı sonucu verdi.
