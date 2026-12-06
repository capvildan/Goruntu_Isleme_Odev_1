# Yönergenin Tüm Başlıklarına Göre Uyum Kontrolü

Kontrol tarihi: 2026-12-06. Kaynak: `Goruntu_Isleme_Yuksek_Lisans_Midterm_Odevi.docx` (tek doğruluk kaynağı).
Ayrıntılı madde listesi: `docs/YONERGE_GEREKSINIMLER.md`; §20 için: `docs/KURAL_UYUM_20.md`.
Rapor sayfa numaraları `report/main.pdf` (16 sayfa: gövde 1–7, kaynakça 8, ekler 9–16) içindir.

Durum: ✅ tamam · ⏳ kullanıcı adımı (yönerge gereği ama teknik olarak bizim dışımızda)

## §1 Ödevin amacı
| Beklenti | Durum | Kanıt |
|---|---|---|
| Ardışık mikroskobik görüntülerde klasik segmentasyon + sayım sistemi | ✅ | `src/cellcount/`, `final_pipeline.json` |
| Yöntem/parametrelerin sistematik karşılaştırılması, pipeline seçimi, bağımsız testte değerlendirme | ✅ | `experiments.csv` (45+3), `validation_results.csv`, `test_results.csv` |
| 8 beceri hedefi (yoğunluk, filtre/kernel, segmentasyon, morfoloji sırası, kontrollü deney, dev/val seçimi, test genellemesi, ardışık sayım) | ✅ | Rapor §IV–§VI |
| Yöntemlerin neden seçildiği deneysel sonuçlarla gösterilir | ✅ | Rapor §IV (her alt bölümde sayısal gerekçe), duyarlılık analizi |

## §2 Veri seti ve ön inceleme
| Beklenti | Durum | Kanıt |
|---|---|---|
| Eğitim arşivi indirildi; resmî test arşivi kullanılmadı | ✅ | `scripts/s00_download.py`, `config/project.json` |
| 01 ve 02 sekansları belirlendi | ✅ | `results/eda/dataset_summary.json` |
| Boyut, veri tipi, piksel yoğunlukları, histogramlar | ✅ | `results/eda/frame_intensity_stats.csv`, `histograms.npz`; rapor §II-A, Şekil 8 |
| Şekil, boyut, parlaklık farklılıkları | ✅ | `results/eda/cell_morphology_seq01.csv`; rapor §II-A |
| Temas eden hücreler, gürültü, kontrast, düzensiz arka plan | ✅ | `results/eda/touching_seq01.csv`; rapor §II-A (i)–(vi) |

## §3 Veri seçimi
| Beklenti | Durum | Kanıt |
|---|---|---|
| Seed = son 5 hane + 2026 = 31027 | ✅ | `config/project.json`, `config.py` assert, `tests/test_selection.py` |
| 10 dev + 5 val (Seq 01), 3×5 ardışık test (Seq 02) | ✅ | `selected_frames.csv` |
| Çakışmazlık, ≥5 kare boşluk (dev–val ve test blokları) | ✅ | `src/cellcount/selection.py`, testler |
| Deterministik tekrar prosedürü | ✅ | `select_frames` (aynı üreteçle yeniden çekiliş, deneme sayısı kaydı) |
| Dosya adı, kare no, grup, seed kaydı | ✅ | `selected_frames.csv` sütunları |
| Seçim algoritmadan önce, sonradan değiştirilmedi | ✅ | commit `a2c4a8e` < `dbb2ce2`; dosya tek commit'te (`tests/test_integrity.py`) |
| Seçim kodu teslim | ✅ | `scripts/s02_select_frames.py` |

## §4 Referans sayımlar
| Beklenti | Durum | Kanıt |
|---|---|---|
| TRA'da sıfır hariç benzersiz pozitif kimlik sayısı | ✅ | `src/cellcount/reference.py`, birim testi |
| Kapsanmayan/belirsiz durumların açıklanması | ✅ | `results/reference/reference_notes.md`; rapor §II-C |
| Dev/val görsel kontrol | ✅ | `figures/private/reference_check_dev_val.png` |
| Test referansları yalnız kilitli tahminlerden sonra | ✅ | `io.read_tra` kilidi, `s08` önce `verify_and_grant` |

## §5 Baseline
| Beklenti | Durum | Kanıt |
|---|---|---|
| Gri okuma → Otsu → CCL → sayım → görselleştirme | ✅ | `config/baseline_fixed.json`, `figures/private/baseline_example.png` |
| Dev ile belirlenen sabit min. alan | ✅ | `results/sweeps/baseline_min_area.csv` (50 px) |
| Sabit tutuldu, aynı test karelerinde karşılaştırıldı | ✅ | `test_predictions_locked.csv`, Tablo 4–5 |

## §6–§9 Yöntem karşılaştırmaları
| Beklenti | Durum | Kanıt |
|---|---|---|
| ≥3 yoğunluk konfig. (orijinal dahil): CS, HE, CLAHE, HM, gamma | ✅ | E01–E06; Şekil 2 (öncesi/sonrası + histogram); HM referansı dev t036 |
| Gauss ≥2 kernel, medyan, konvolüsyonla keskinleştirme, filtresiz | ✅ | E07–E15 + Gauss/medyan taramaları |
| Sabit, Otsu, adaptif (+ K-means, Triangle, Li); fonksiyon/parametre açıklaması | ✅ | E16–E22; rapor §III-B ve §IV-D |
| Erozyon, genişleme, açma, kapama; ≥2 SE boyutu; farklı sıralar; temas eden hücre ayırma | ✅ | E23–E38; açma/kapama yarıçap taramaları; DT+watershed, h-maksima |
| Her işlemin sayıma etkisi ve hata artış/azalış durumları | ✅ | rapor §IV-E/F, nesne düzeyi hata türleri |

## §10 Kontrollü deneyler
| Beklenti | Durum | Kanıt |
|---|---|---|
| ≥10 kontrollü konfig. (45), tek faktör değişimi | ✅ | `experiments.csv` (`Değişen faktör`, `Referans deney`) |
| ≥3 tam pipeline, tüm dev görüntülerinde | ✅ | PA, PB, PC; `results/experiments/per_image.csv` |
| İşlem sırası, algoritma, parametre kaydı | ✅ | `steps_json` sütunu, `results/experiments/specs.json` |
| Tüm dev görüntüleri görsel incelendi; raporda temsilî sonuçlar | ✅ | `figures/private/dev_review/`, Şekil 11 (ek); Şekil 3–4 |
| Tablo: Deney ID, Yoğunluk, Filtre, Segment., Morfoloji, Param., Count MAE | ✅ | Tablo 2 (aynı sütun adları) |
| Her değişikliğin etkisinin açıklanması | ✅ | rapor §IV |

## §11 Doğrulama
| Beklenti | Durum | Kanıt |
|---|---|---|
| ≥3 aday, 5 val görüntüsü; MAE, RMSE, ortalama süre | ✅ | `validation_results.csv`, Tablo 3 (Pipeline, Validation MAE, Validation RMSE, Ortalama süre, Seçim) |
| Seçim: min MAE, eşitlikte RMSE → süre → karmaşıklık | ✅ | `src/cellcount/selection_rule.py`, test |
| Sayısal gerekçe; sonra sabitleme | ✅ | rapor §V; `final_pipeline.json` |

## §12 Kilitleme
| Beklenti | Durum | Kanıt |
|---|---|---|
| Kod + parametreler kaydı, `final_pipeline.json` | ✅ | kök dizin |
| 15 test görüntüsüne otomatik tahmin; baseline aynı karelerde | ✅ | `scripts/s07_lock_and_predict.py` |
| Referans okunmadan `test_predictions_locked.csv` | ✅ | dosyada referans sütunu yok (test) |
| Ayrı commit | ✅ | `1eae999` (kilit) ≠ `3c2b189` (değerlendirme); push edildiğinde aynı geçmiş GitHub'a gider |
| Sonradan değişiklik yok | ✅ | SHA-256 manifest, dosyalar tek commit'te |

## §13 Test performansı
| Beklenti | Durum | Kanıt |
|---|---|---|
| MAE, RMSE, Bias, Exact-count Accuracy, ortalama süre | ✅ | `results/test/test_summary.csv` |
| Kare tablosu (Kare, Gerçek sayı, Baseline tahmini, Nihai tahmin, Baseline mutlak hata, Nihai mutlak hata) | ✅ | `test_results.csv`, Tablo 4 (aynı sütun adları) |
| Özet tablo (Yöntem, MAE, RMSE, Bias, Exact-count Accuracy, Ortalama süre) | ✅ | Tablo 5 (aynı sütun adları) |

## §14 Zamansal analiz
| Beklenti | Durum | Kanıt |
|---|---|---|
| Her blok için kare–sayı grafiği; gerçek, baseline, nihai aynı grafikte | ✅ | Şekil 5 (3 panel) |
| Ardışık değişimler, ani/tutarsız değişimlerin nedenleri, bloklar ayrı segment | ✅ | `results/test/temporal_deltas.csv`, `block_metrics.csv`; rapor §VI-D |

## §15 Tartışma soruları
| Soru | Rapordaki yeri |
|---|---|
| 1 yoğunluk dönüşümleri · 2 filtre/kernel · 3 segmentasyon · 4 morfoloji sırası/SE · 5 ölçülebilir iyileşmeler | §IV-B…F, §VII "Başlıca bulgular" (1)–(5) |
| 6 doğrulama → test | §VI-C, §VII "Genelleme" |
| 7 baseline'dan iyi mi | §VI-B, §VII |
| 8 hatalı sayım nedenleri | §VI-C, §VII "Hatalı sayımların nedenleri" |
| 9 başka mikroskobik görüntülere sınırlamalar | §VII "Avantajlar ve sınırlamalar" |
| Nicel + görsel birlikte | Tablo 2–5 ile Şekil 2–6 birlikte yorumlanıyor |

## §16 Rapor yapısı
| Beklenti | Durum | Kanıt |
|---|---|---|
| ~6–8 sayfa, kaynakça/ekler hariç | ✅ | gövde 7 sayfa (s. 1–7) |
| 16.1 Giriş ve Problem Tanımı (problem, amaç, yaklaşımlar, kapsam) | ✅ | §I (dört paragraf başlığıyla) |
| 16.2 Veri Seti ve Deneysel Tasarım (özellikler, seçim + seed, listeler, referans, grupların amacı) | ✅ | §II-A/B/C, Tablo 1 |
| 16.3 Yöntem ve Pipeline Tasarımı (yöntemler, alternatifler, baseline, ≥3 aday, akış diyagramı) | ✅ | §III-A…D, Şekil 1 |
| 16.4 Deneysel Karşılaştırmalar (≥10 deney tablosu, filtre/kernel, segmentasyon, morfoloji, parametre etkisi tablo/grafik, ara işlem görüntüleri, yorum) | ✅ | §IV, Tablo 2, Şekil 2–3, Ek Şekil 9 (taramalar), Şekil 10 ve 12 |
| 16.5 Doğrulama ve Nihai Yöntem (tablo, MAE/RMSE/süre, gerekçe, tüm parametreler) | ✅ | §V, Tablo 3, Şekil 1 ve 4, Ek Tablo 6 |
| 16.6 Bağımsız Test (15 kare tablosu, özet metrikler, başarılı/hatalı örnekler, val ile karşılaştırma, zamansal grafikler) | ✅ | §VI, Tablo 4–5, Şekil 5–6, Ek Şekil 13 |
| 16.7 Tartışma ve Sonuç (bulgular, avantaj/sınırlama, hata nedenleri, genelleme, geliştirme yönleri) | ✅ | §VII (beş paragraf başlığıyla) |
| 16.8 Kaynakça (veri seti, algoritmalar, bilimsel kaynaklar) | ✅ | 20 kaynak (CTC, Otsu, CLAHE, watershed, kütüphaneler…) |
| Deneyler sıralanmakla kalmayıp parametre–sonuç ilişkisi tartışılır | ✅ | §IV her alt bölüm |

## §17 Zorunlu tablo ve şekiller
| Öğe | Durum | Rapordaki yeri |
|---|---|---|
| Tablo 1 Rastgele seçilen görüntüler ve veri grupları | ✅ | s. 2 |
| Tablo 2 ≥10 deneyin yöntem, parametre, performans karşılaştırması | ✅ | s. 3 (48 satır) |
| Tablo 3 ≥3 aday pipeline doğrulama performansı | ✅ | s. 4 |
| Tablo 4 15 test karesi gerçek/tahmin | ✅ | s. 6 |
| Tablo 5 Baseline ve nihai test metrikleri | ✅ | s. 6 |
| Şekil 1 Nihai pipeline akış diyagramı | ✅ | s. 3 |
| Şekil 2 Orijinal + yoğunluk dönüşümleri + histogramlar | ✅ | s. 5 |
| Şekil 3 Segmentasyon ve morfoloji çıktıları | ✅ | s. 5 |
| Şekil 4 Nihai pipeline aşama aşama | ✅ | s. 6 |
| Şekil 5 Üç test bloğunun zamansal değişimi | ✅ | s. 7 |
| Şekil 6 Başarılı, hatalı, zorlayıcı örnekler | ✅ | s. 7 |
| Görseller aynı görüntü üzerinde; başlıklar yöntem + parametre | ✅ | Şekil 2–4 aynı dev karesi (t036) ve aynı kırpma; başlıklarda parametreler |
| Tüm tablo/şekiller metinde numarasıyla anılıp yorumlanır | ✅ | gövde ve ek dahil tüm `\label`'lar metinde `\ref` ile anılıyor; ek şekiller "Ek şekillerin yorumu" paragrafında yorumlanıyor |

## §18 Kod, notebook, GitHub
| Beklenti | Durum | Kanıt |
|---|---|---|
| Colab/Jupyter + Python | ✅ | `main.ipynb` (Colab klonlama hücresi dahil) |
| 18.1: 10 tekrarlanabilir adım (okuma, seçim, referans, baseline, deneyler, tablolar, doğrulama, parametre kaydı, referanssız test tahmini, metrik/grafik) | ✅ | `s00`–`s10` (+ `s11`, `s12`); notebook uçtan uca hatasız çalıştı |
| Okunabilir kod, anlaşılır isimler | ✅ | modül docstring'leri, açıklayıcı isimler |
| 18.2: README.md, requirements.txt, main.ipynb, selected_frames.csv, experiments.csv, validation_results.csv, final_pipeline.json, test_predictions_locked.csv, test_results.csv | ✅ | hepsi kök dizinde, `tests/test_e2e.py::test_required_files_exist` |
| 18.3 README: açıklama, indirme bağlantısı, seed, gereksinimler, Colab/Jupyter talimatı, çalışma sırası, nihai pipeline, CSV/grafik açıklaması | ✅ | `README.md` (+ yazılım sürümleri tablosu) |
| Veri yerleştirilince ek düzenleme olmadan çalışma | ✅ | varsayılan `data/Fluo-N2DH-GOWT1`, yoksa `s00` indirir; `CELL_DATA_ROOT` |
| 18.4 Kilit commit'i test değerlendirme commit'inden ayrı | ✅ | `1eae999` → `3c2b189` |
| 18.5 Orijinal görüntüler, maskeler ve kopyaları repoda yok | ✅ | `.gitignore` (`data/`, `*.tif`, `figures/private/`), test |
| 18.5 Notebook'ta görüntü çıktısı yok | ✅ | `main.ipynb` çıktısız (0 çıktı) |
| Repo bağlantısı / push | ⏳ | kullanıcı uygun ağa geçince yapacak |

Not (§18.5): Kullanıcı kararıyla `report/main.pdf` repoya eklendi. Yönerge PDF'i açıkça yasaklamıyor; ancak "orijinal görüntüler üzerinde oluşturulan örnek görseller teknik raporda ve dersin özel teslim ortamında sunulacaktır" ifadesi nedeniyle, PDF içindeki veri görüntülü şekiller (Şekil 2–4, 6, 11) GitHub'da da görünür olacaktır. Tekil görüntü dosyaları repoda değildir.

## §19 Teslim
| Beklenti | Durum | Kanıt |
|---|---|---|
| 1 Teknik rapor (PDF) | ✅ | `report/main.pdf` |
| 2 GitHub repository bağlantısı | ⏳ | push sonrası kullanıcı |
| 3 Notebook repo üzerinden erişilebilir | ✅ | `main.ipynb` (push sonrası) |
| 4 Deneysel sonuçlar CSV | ✅ | kökteki 6 CSV + `results/` |
| 5 Tekrarlanabilirlik: seed, görüntü indeksleri, yazılım sürümleri, çalıştırma talimatları | ✅ | README (seed, indeksler, sürüm tablosu, talimatlar), `requirements.txt`, `meta.json` |
| Private repo ise öğretim elemanına erişim | ⏳ | kullanıcı |
| Kod ve rapordaki sonuçlar tutarlı; yeniden çalıştırınca aynı bölünme/yöntem/sonuçlar | ✅ | tablolar CSV'den otomatik; `s04`, `s05 --verify`, `s06` ve kilitli test tahminleri birebir yeniden üretildi; pytest 35/35 |

## §20 Akademik ve deneysel kurallar
Bkz. `docs/KURAL_UYUM_20.md` (madde 2–10 ✅; madde 1 öğrencinin sorumluluğunda).

## §21 Değerlendirme rubriği (öz değerlendirme)
| Kriter | Puan | Karşılayan çıktılar |
|---|---|---|
| Rastgele seçim, referans, tekrarlanabilirlik | 10 | §3–§4 tabloları yukarıda; doğrulama modları |
| Sistematik karşılaştırma ve parametre analizi | 25 | 45 deney, 12 tarama, duyarlılık analizi, nesne düzeyi hata türleri |
| Pipeline geliştirme ve sayım | 20 | JSON pipeline motoru, 3 aday |
| Doğrulamaya dayalı seçim ve gerekçe | 15 | Tablo 3, seçim kuralı kodu |
| Bağımsız test, baseline, zamansal analiz | 20 | Tablo 4–5, Şekil 5–6, alan kayması tartışması |
| Rapor, tablo/şekiller, GitHub, tekrarlanabilirlik | 10 | IEEE rapor, README, notebook, testler (GitHub push ⏳) |
