# Kabul Kriterleri (Acceptance Criteria)

Her kriter doğrulanabilir olmalı; "Doğrulama" sütunu nasıl kontrol edileceğini söyler. Faz kimlikleri `docs/PLAN.md` ile aynıdır.

## F0 — Ortam
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F0.1 | `.venv` içinde tüm kütüphaneler import edilebilir | `python -c "import cv2, skimage, scipy, numpy, matplotlib, pandas"` |
| AC-F0.2 | `requirements.txt` sürümleri kurulu sürümlerle aynı | `tests/test_repo_structure.py` |
| AC-F0.3 | `data/`, `tools/`, `.venv/`, `figures/private/` gitignore'da | `git check-ignore` |
| AC-F0.4 | Tectonic ile örnek IEEEtran belge derlenir | `report/main.pdf` |

## F1 — EDA
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F1.1 | Her iki sekansta kare sayısı, boyut, dtype raporlanır | `results/eda/dataset_summary.json` |
| AC-F1.2 | Her kare için min/max/ortalama/std/percentile tablosu | `results/eda/frame_intensity_stats.csv` (184 satır) |
| AC-F1.3 | Histogram ve zaman içi parlaklık grafikleri | `figures/charts/eda_*.png` |
| AC-F1.4 | Seq 01 hücre alan/eksantriklik/parlaklık dağılımı (GT SEG) | `results/eda/cell_morphology_seq01.csv` |
| AC-F1.5 | Seq 02 etiketleri EDA'da **okunmaz** | kod incelemesi + `tests/test_leakage.py` |

## F2 — Seçim
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F2.1 | 10 dev + 5 val (Seq 01), 15 test (Seq 02, 3×5 ardışık) | `tests/test_selection.py` |
| AC-F2.2 | Dev ∩ Val = ∅; her dev–val çifti arasında ≥5 kare boşluk (|Δ| ≥ 6) | test |
| AC-F2.3 | Test blokları çakışmaz; bloklar arası ≥5 kare boşluk | test |
| AC-F2.4 | Aynı seed ile yeniden çalıştırma birebir aynı sonucu verir | test (bellek içi, dosyaya yazmadan) |
| AC-F2.5 | CSV: filename, frame, group, sequence, seed, block_id, attempt | şema testi |
| AC-F2.6 | Seçim commit'i, ilk algoritma commit'inden önce | `git log` |

## F3 — Referans
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F3.1 | Referans = TRA'daki benzersiz pozitif etiket sayısı | birim testi (sentetik etiket) |
| AC-F3.2 | Yalnız dev+val referansları üretilir | dosyada yalnız 15 satır |
| AC-F3.3 | Görsel kontrol panoları üretilir | `figures/private/reference_check_*.png` |
| AC-F3.4 | Belirsizlik/kapsam notları yazılır | `results/reference/reference_notes.md` |

## F4 — Baseline
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F4.1 | Adımlar: gri okuma → Otsu → CCL → sayım | `final_pipeline.json["baseline"]` |
| AC-F4.2 | Min. alan yalnız dev ile belirlenir ve sabittir | `results/sweeps/baseline_min_area.csv` |
| AC-F4.3 | Baseline dev MAE/RMSE kaydedilir | `experiments.csv` E00 |

## F5 — Deneyler
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F5.1 | ≥10 deney, sütunlar: Deney ID, Yoğunluk, Filtre, Segment., Morfoloji, Param., Count MAE | `tests/test_outputs.py` |
| AC-F5.2 | ≥3 yoğunluk konfig., orijinal dahil; HM referansı dev'den | `experiments.csv` |
| AC-F5.3 | Gauss ≥2 kernel, median, keskinleştirme, filtresiz | `experiments.csv` |
| AC-F5.4 | Sabit, Otsu, adaptif (+ K-means) | `experiments.csv` |
| AC-F5.5 | E, D, O, C; ≥2 SE boyutu; ≥2 sıra; watershed ayırma | `experiments.csv` |
| AC-F5.6 | Her deneyde `changed_factor` ve referans deney kimliği | `experiments.csv` |
| AC-F5.7 | ≥3 tam aday pipeline, tüm dev görüntülerinde değerlendirilmiş | `results/experiments/per_image.csv` |
| AC-F5.8 | Her deney trace'i loglanır | `logs/runs/*_experiments/trace.jsonl` |

## F6 — Doğrulama
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F6.1 | `validation_results.csv`: Pipeline, Val MAE, Val RMSE, Ort. süre, Seçim | şema testi |
| AC-F6.2 | Seçilen = min MAE (eşitlikte RMSE→süre→karmaşıklık) | `tests/test_outputs.py` |

## F7 — Kilit
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F7.1 | `final_pipeline.json` nihai + baseline adımları ve parametreleri | şema testi |
| AC-F7.2 | `test_predictions_locked.csv` 15 satır, baseline ve nihai tahmin, **referans sütunu yok** | test |
| AC-F7.3 | s07 süresince `02_GT` erişimi yok | `tests/test_leakage.py` (kaynak taraması + çalışma zamanı kancası) |
| AC-F7.4 | Kilit ayrı commit; SHA-256 manifest | `git log`, manifest |

## F8 — Test
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F8.1 | Değerlendirme öncesi kilit dosyalarının SHA-256'sı manifestle eşleşir | s08 log |
| AC-F8.2 | `test_results.csv`: Kare, Gerçek, Baseline, Nihai, mutlak hatalar (15 satır) | şema testi |
| AC-F8.3 | Özet: MAE, RMSE, Bias, Exact-count Acc, ort. süre (baseline + nihai) | `results/test/test_summary.csv` |
| AC-F8.4 | 3 blok zamansal grafik (gerçek+baseline+nihai) | `figures/charts/fig5_temporal.png` |
| AC-F8.5 | Değerlendirme commit'i kilit commit'inden sonra ve ayrı | `git log` |

## F9 — Görseller / kod
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F9.1 | Şekil 1–6 üretilir, başlıklar yöntem+parametre içerir | `figures/` |
| AC-F9.2 | Log paneli ve log grafikleri üretilir | `figures/charts/dashboard.html`, `fig_log_*` |
| AC-F9.3 | `main.ipynb` uçtan uca çalışır, çıktılar temiz commit edilir | nbconvert execute + çıktı sayısı 0 |
| AC-F9.4 | README §18.3 maddelerinin tamamı | `reviewer.md` |
| AC-F9.5 | `pytest` tamamı geçer | `pytest -q` |

## F10 — Rapor
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F10.1 | IEEEtran conference, §16 bölüm başlıkları birebir | `report/main.tex` |
| AC-F10.2 | Tablo 1–5, Şekil 1–6 numaralı ve metinde anılmış | grep `\ref` |
| AC-F10.3 | Gövde 6–8 sayfa | PDF sayfa sayısı |
| AC-F10.4 | Rapordaki sayılar CSV'lerle birebir (otomatik üretilmiş tablolar) | `report/generated/` |
| AC-F10.5 | §15 soruların hepsi cevaplanmış | `reviewer.md` |

## F11 — Review
| ID | Kriter | Doğrulama |
|---|---|---|
| AC-F11.1 | `docs/YONERGE_GEREKSINIMLER.md` tüm satırlar ☑ (veya gerekçeli not) | manuel |
| AC-F11.2 | `reviewer.md` tüm maddeler geçti | manuel |
| AC-F11.3 | Pipeline yeniden koşulduğunda aynı tahminler (süre hariç) | `tests/test_e2e.py` |
