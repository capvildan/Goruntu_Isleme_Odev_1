# Log / Trace → Görsel ve Tablo Eşlemesi

Her log/trace/sonuç kaynağının hangi grafik veya tabloya dönüştürüldüğü. Raporda "Ek" bölümü bu tabloya atıf yapar.

| Kaynak (dosya / alan) | Üreten adım | Görsel / Tablo | Rapordaki yeri |
|---|---|---|---|
| `results/eda/frame_intensity_stats.csv` (kare başına min/max/mean/std/p1/p99) | s01 | Zaman içi parlaklık çizgi grafiği (Seq 01 vs 02), yoğunluk kutu grafiği | §II, Ek |
| `results/eda/histograms.npz` | s01 | Log-ölçekli histogram karşılaştırması | §II |
| `results/eda/cell_morphology_seq01.csv` (alan, eksantriklik, ort. parlaklık) | s01 | Alan/parlaklık histogramları, alan–parlaklık saçılım grafiği | §II |
| `results/eda/seq01_count_timeline.csv` (Seq 01 TRA) | s01 | Seq 01 hücre sayısı zaman çizelgesi | §II |
| `selected_frames.csv` | s02 | Seçim zaman çizelgesi (şerit grafik) + Tablo 1 | §II, Tablo 1 |
| `results/reference/dev_val_reference.csv` | s03 | Referans sayım çubuk grafiği; görsel kontrol panoları (private) | §II |
| `results/sweeps/*.csv` (parametre sweep'leri) | s04/s05 | Parametre–MAE eğrileri (çoklu panel) | §IV |
| `experiments.csv` | s05 | Tablo 2; deney MAE çubuk grafiği (faz renkli); bias–MAE saçılımı | §IV |
| `results/experiments/per_image.csv` | s05 | Deney × görüntü hata ısı haritası | §IV |
| `logs/runs/*_experiments/trace.jsonl` (adım süresi, ön plan oranı, bileşen sayısı) | s05 | İşlem adımı süre dağılımı (kutu), adım boyunca bileşen sayısı akışı, ön plan oranı | §IV, Ek |
| `validation_results.csv` | s06 | Tablo 3; MAE/RMSE/süre gruplu çubuk | §V |
| `results/validation/per_image.csv` | s06 | Aday × val görüntüsü hata grafiği | §V |
| `test_predictions_locked.csv` + `results/lock/lock_manifest.json` | s07 | Kilit zaman çizelgesi (commit akışı diyagramı) | §III/§VI |
| `test_results.csv` | s08 | Tablo 4; gerçek vs tahmin saçılım (y=x) | §VI |
| `results/test/test_summary.csv` | s08 | Tablo 5; metrik radar/çubuk | §VI |
| `results/test/temporal_deltas.csv` | s08 | Şekil 5 (3 blok zamansal) + ardışık fark grafiği | §VI |
| `results/test/error_analysis.csv` (birleşme/bölünme/kaçırma/yanlış pozitif) | s08 | Hata türü yığılmış çubuk; Şekil 6 örnekleri | §VI–VII |
| `logs/runs_index.csv` | tümü | Koşu zaman çizelgesi (Gantt), log paneli | Ek |
| `logs/runs/*/events.jsonl` | tümü | Etkileşimli log paneli (`figures/charts/dashboard.html`) | Ek |
