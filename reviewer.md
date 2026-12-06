# reviewer.md — İnceleme Kriterleri

Son incelemede her madde **kanıtla** işaretlenir. Kaynak: ödev yönergesi (tek doğruluk kaynağı), `docs/YONERGE_GEREKSINIMLER.md`, `docs/ACCEPTANCE_CRITERIA.md`.

## A. Deneysel bütünlük (en kritik)
- [ ] A1. Seed 31027 = 29001 + 2026; `selected_frames.csv` içinde yazılı.
- [ ] A2. Seçim commit'i ilk algoritma commit'inden önce; dosya sonradan değişmemiş (`git log --follow selected_frames.csv` tek commit).
- [ ] A3. Dev/val çakışmaz, ≥5 kare boşluk; test blokları 3×5 ardışık, çakışmaz, ≥5 kare boşluk.
- [ ] A4. `02_GT` yalnız `s08_evaluate_test.py`/`reference.load_test_reference_counts` içinde geçiyor.
- [ ] A5. Kilit commit'i (final_pipeline.json + test_predictions_locked.csv) değerlendirme commit'inden ayrı ve önce.
- [ ] A6. Kilit sonrası bu iki dosya değişmemiş (`git log` + SHA-256 manifest).
- [ ] A7. Hiçbir parametre test sonucu görülerek seçilmemiş (deney/sweep logları yalnız dev; seçim yalnız val).
- [ ] A8. Derin öğrenme / önceden eğitilmiş model yok.

## B. Kapsam (yönerge maddeleri)
- [ ] B1. Baseline: gri → Otsu → CCL → sayım → görselleştirme.
- [ ] B2. ≥3 yoğunluk konfig. (orijinal dahil) + öncesi/sonrası + histogram.
- [ ] B3. Gauss ≥2 kernel, median, konvolüsyonla keskinleştirme, filtresiz.
- [ ] B4. Sabit, Otsu, adaptif (+ek) segmentasyon.
- [ ] B5. Erosion, dilation, opening, closing; ≥2 SE; farklı sıralar; temas eden hücre ayırma.
- [ ] B6. ≥10 kontrollü deney, tek faktör değişimi belgelenmiş.
- [ ] B7. ≥3 aday pipeline, tüm dev görüntülerinde.
- [ ] B8. Val: MAE, RMSE, süre; seçim kuralı doğru uygulanmış.
- [ ] B9. Test: MAE, RMSE, Bias, Exact-count Acc, süre; baseline ve nihai.
- [ ] B10. Zamansal analiz: 3 blok, aynı grafikte gerçek+baseline+nihai, ani değişimler tartışılmış.

## C. Rapor
- [ ] C1. IEEE conference formatı; başlık, yazar bloğu, özet, anahtar kelimeler.
- [ ] C2. Bölümler §16.1–16.8 sırasıyla.
- [ ] C3. Tablo 1–5 ve Şekil 1–6 var, numaralı, metinde anılmış ve yorumlanmış.
- [ ] C4. Şekil başlıkları yöntem ve parametreleri belirtiyor; karşılaştırmalar aynı görüntü üzerinde.
- [ ] C5. §15'teki 9 soru cevaplanmış; nicel + görsel birlikte.
- [ ] C6. Gövde 6–8 sayfa; hizalama/taşma yok (overfull box kontrolü).
- [ ] C7. Rapordaki sayılar CSV ile tutarlı.
- [ ] C8. Kaynakça: veri seti (CTC), Otsu, CLAHE, watershed, OpenCV, scikit-image vb.
- [ ] C9. Log/trace görselleri raporda referanslı (ek).

## D. Repo ve tekrarlanabilirlik
- [ ] D1. Zorunlu dosyalar kökte: README.md, requirements.txt, main.ipynb, selected_frames.csv, experiments.csv, validation_results.csv, final_pipeline.json, test_predictions_locked.csv, test_results.csv.
- [ ] D2. README: açıklama, indirme linki, seed, gereksinimler, Colab/Jupyter talimatı, sıra, nihai pipeline, CSV/grafik açıklamaları.
- [ ] D3. Veri yerleştirilince ek düzenleme olmadan çalışıyor (`DATA_ROOT` varsayılanı).
- [ ] D4. Veri görüntüsü/GT/türev görsel git'te yok; notebook çıktıları temiz.
- [ ] D5. `pytest` yeşil; e2e test geçiyor.
- [ ] D6. Loglar `logs/runs/` altında indeksli; `runs_index.csv` güncel.
- [ ] D7. Commit mesajları Türkçe, açıklayıcı; atıf satırı yok.

## E. Kod kalitesi
- [ ] E1. Okunabilir isimler, docstring'ler, sabitler config'te.
- [ ] E2. Pipeline'lar veri olarak (JSON) tanımlı; aynı motorla çalışıyor.
- [ ] E3. Süre ölçümü yalnız işleme (I/O hariç), `perf_counter`.

## İnceleme sonucu
(Son review sırasında doldurulur.)
