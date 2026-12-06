# Ödev Yönergesi — Gereksinim İzlenebilirlik Matrisi

> **Tek doğruluk kaynağı (source of truth):** `Goruntu_Isleme_Yuksek_Lisans_Midterm_Odevi.docx`.
> Bu dosya yönergenin madde madde, izlenebilir gereksinimlere (R-xx) çevrilmiş hâlidir.
> Herhangi bir talimat yönergeyle çelişirse **yönerge kazanır**.

Öğrenci: **Vildan ÇAP** · Öğrenci no: **29001** · Seed = `29001 + 2026 = 31027`

Durum sütunu: ☐ yapılmadı · ◐ kısmen · ☑ tamam. "Kanıt" sütunu ilgili dosya/çıktıyı gösterir.

## Genel (Kapak, §1, §20)

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-G1 | Dil Python; ortam Google Colab veya Jupyter Notebook | `main.ipynb` | ☑ |
| R-G2 | Kütüphaneler: OpenCV, NumPy, SciPy, scikit-image, Matplotlib (+ klasik kütüphaneler) | `requirements.txt` | ☑ |
| R-G3 | Teslim: teknik rapor, çalıştırılabilir kod, deney sonuçları, GitHub repo | `report/`, `src/`, `*.csv` | ☑ |
| R-G4 | Yalnızca klasik yöntemler; derin öğrenme / önceden eğitilmiş dedektör **yasak** | `src/cellcount/ops.py`, `tests/` (import taraması) | ☑ |
| R-G5 | Her yöntem/parametre seçimi deneysel olarak gerekçelendirilir | `experiments.csv`, rapor §IV | ☑ |
| R-G6 | Test verisi yöntem seçimi/parametre optimizasyonunda **kullanılamaz** | kilit commit'i, `tests/test_integrity.py` | ☑ |
| R-G7 | Test görüntülerine özel manuel düzeltme yok | kod incelemesi | ☑ |
| R-G8 | Tüm metrikler kodla hesaplanır, raporda tablo olarak sunulur | `src/cellcount/metrics.py` | ☑ |
| R-G9 | Kod, rapor ve repo tutarlı ve tekrarlanabilir | e2e test, `reviewer.md` | ☑ |

## §2 Veri seti ve ön inceleme

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-2.1 | CTC Fluo-N2DH-GOWT1 eğitim arşivi indirilir | `scripts/s00_download.py` | ☑ |
| R-2.2 | 01 ve 02 sekansları belirlenir | EDA log | ☑ |
| R-2.3 | Boyut, veri tipi, piksel yoğunlukları, histogramlar incelenir | `results/eda/*.csv`, şekiller | ☑ |
| R-2.4 | Hücrelerin şekil, boyut, parlaklık, yoğunluk farklılıkları değerlendirilir | EDA şekilleri, rapor §II | ☑ |
| R-2.5 | Temas eden hücreler, gürültü, kontrast yetersizliği, düzensiz arka plan tanımlanır | rapor §II | ☑ |
| R-2.6 | Resmî challenge test arşivi **kullanılmaz** | yalnız training zip | ☑ |

## §3 Veri seçimi

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-3.1 | Seed = son 5 hane + 2026 = 31027 | `config/project.json` | ☑ |
| R-3.2 | Seq 01'den 5 doğrulama karesi (rastgele) | `selected_frames.csv` | ☑ |
| R-3.3 | Seq 01'den 10 geliştirme karesi (rastgele), doğrulamayla çakışmaz | `selected_frames.csv` | ☑ |
| R-3.4 | Geliştirme–doğrulama arasında ≥5 karelik zamansal boşluk | `tests/test_selection.py` | ☑ |
| R-3.5 | Seq 02'de 3 rastgele başlangıç, her birinden ardışık 5 kare (15 test) | `selected_frames.csv` | ☑ |
| R-3.6 | Test blokları çakışmaz, aralarında ≥5 karelik boşluk | `tests/test_selection.py` | ☑ |
| R-3.7 | Koşul sağlanmazsa aynı seed ile deterministik tekrar prosedürü | `src/cellcount/selection.py` | ☑ |
| R-3.8 | Dosya adı, kare no, grup, seed kaydedilir | `selected_frames.csv` | ☑ |
| R-3.9 | Seçim algoritma geliştirmeden **önce** yapılır, sonradan değiştirilmez | git geçmişi (seçim commit'i ilk) | ☑ |
| R-3.10 | Seçim kodu teslim edilir | `scripts/s02_select_frames.py` | ☑ |

## §4 Referans sayımlar

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-4.1 | `01_GT/TRA`, `02_GT/TRA` takip etiketlerinden sayım | `src/cellcount/reference.py` | ☑ |
| R-4.2 | Sıfır hariç benzersiz pozitif kimlik sayısı = referans | `reference.py` | ☑ |
| R-4.3 | Kapsanmayan/belirsiz kareler açıklanır | `results/reference/reference_notes.md` | ☑ |
| R-4.4 | Geliştirme/doğrulama sayıları görsel kontrol edilir | `figures/private/reference_check_*.png` | ☑ |
| R-4.5 | Test referansları **yalnızca** kilitli tahminler kaydedildikten sonra okunur | `scripts/s08_evaluate_test.py` kilit kontrolü | ☑ |

## §5 Baseline

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-5.1 | Gri seviye okuma → Otsu → CCL → sayım → görselleştirme | `src/cellcount/pipeline.py::baseline` | ☑ |
| R-5.2 | (Opsiyonel) geliştirme verisiyle belirlenen sabit min. alan | `results/sweeps/baseline_min_area.csv` | ☑ |
| R-5.3 | Baseline sabit tutulur, testte nihai pipeline ile aynı karelerde karşılaştırılır | `test_predictions_locked.csv` | ☑ |

## §6 Yoğunluk dönüşümleri

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-6.1 | ≥3 konfigürasyon, orijinal dahil (Contrast stretching, HE, CLAHE, Histogram matching) | `experiments.csv` | ☑ |
| R-6.2 | Öncesi/sonrası görüntüler + histogramlar | Şekil 2 | ☑ |
| R-6.3 | Segmentasyon ve sayıma etkisi değerlendirilir | rapor §IV | ☑ |
| R-6.4 | Parametre gerekçeleri açıklanır | rapor + sweep | ☑ |
| R-6.5 | Histogram matching referansı **yalnız geliştirme kümesinden** | `experiments` log | ☑ |

## §7 Filtreler

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-7.1 | Gaussian, ≥2 kernel boyutu (3×3, 5×5…) | `experiments.csv` | ☑ |
| R-7.2 | Median (veya alternatif yumuşatma) | `experiments.csv` | ☑ |
| R-7.3 | Konvolüsyon tabanlı ≥1 keskinleştirme | `experiments.csv` | ☑ |
| R-7.4 | Filtresiz karşılaştırma | `experiments.csv` | ☑ |
| R-7.5 | Gürültü, kenar koruma, ayırma ve sayım doğruluğu tartışılır | rapor §IV | ☑ |

## §8 Segmentasyon

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-8.1 | Sabit eşikleme | `experiments.csv` | ☑ |
| R-8.2 | Otsu | `experiments.csv` | ☑ |
| R-8.3 | Adaptif eşikleme veya başka klasik yöntem (+K-means/watershed opsiyonel) | `experiments.csv` | ☑ |
| R-8.4 | Fonksiyonun ne yaptığı, parametreleri, alternatiflere göre başarısı açıklanır | rapor §III-IV | ☑ |

## §9 Morfoloji

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-9.1 | Erosion, Dilation, Opening, Closing | `experiments.csv` | ☑ |
| R-9.2 | ≥2 yapılandırma elemanı boyutu | `experiments.csv`, sweep | ☑ |
| R-9.3 | Farklı işlem sıraları | `experiments.csv` | ☑ |
| R-9.4 | Temas eden hücrelerin ayrıştırılması (distance transform + watershed) | `experiments.csv` | ☑ |
| R-9.5 | Her işlemin sayıma etkisi açıklanır | rapor §IV | ☑ |

## §10 Kontrollü deneyler

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-10.1 | ≥10 kontrollü konfigürasyon | `experiments.csv` | ☑ |
| R-10.2 | Mümkünse tek parametre değiştirilir | `experiments.csv` (`changed_factor`) | ☑ |
| R-10.3 | ≥3 tam pipeline | `config/candidates.json` | ☑ |
| R-10.4 | Her pipeline tüm geliştirme görüntülerinde değerlendirilir | `results/experiments/per_image.csv` | ☑ |
| R-10.5 | İşlem sırası, algoritma türü, parametreler kaydedilir | `experiments.csv` | ☑ |
| R-10.6 | Tüm geliştirme görüntüleri görsel incelenir; raporda temsilî sonuçlar | `figures/private/dev_review/` | ☑ |
| R-10.7 | Tablo: Deney ID, Yoğunluk, Filtre, Segment., Morfoloji, Param., Count MAE | Tablo 2 | ☑ |
| R-10.8 | Her değişikliğin etkisi açıklanır | rapor §IV | ☑ |

## §11 Doğrulama

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-11.1 | ≥3 aday pipeline, 5 doğrulama görüntüsünde | `validation_results.csv` | ☑ |
| R-11.2 | MAE, RMSE, ortalama süre | `validation_results.csv` | ☑ |
| R-11.3 | Seçim: en düşük val MAE; eşitlikte RMSE → süre → karmaşıklık | `src/cellcount/selection_rule.py` | ☑ |
| R-11.4 | Tablo: Pipeline, Val MAE, Val RMSE, Ort. süre, Seçim | Tablo 3 | ☑ |
| R-11.5 | Seçim sayısal bulgularla gerekçelendirilir; sonra her şey sabitlenir | rapor §V | ☑ |

## §12 Kilitleme

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-12.1 | Nihai pipeline kodu ve parametreleri kaydedilir | `final_pipeline.json` | ☑ |
| R-12.2 | 15 test görüntüsüne otomatik tahmin | `test_predictions_locked.csv` | ☑ |
| R-12.3 | Baseline aynı test görüntülerinde | `test_predictions_locked.csv` | ☑ |
| R-12.4 | Referans okunmadan kaydedilir | `tests/test_integrity.py` | ☑ |
| R-12.5 | **Ayrı commit** | git log | ☑ |
| R-12.6 | Testten sonra algoritma/parametre/tahmin değiştirilmez | SHA-256 kontrolü | ☑ |

## §13 Test performansı

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-13.1 | MAE, RMSE, Bias, Exact-count Accuracy, ort. süre | `test_results.csv`, `test_summary.csv` | ☑ |
| R-13.2 | Kare tablosu: Gerçek, Baseline, Nihai, mutlak hatalar | Tablo 4 | ☑ |
| R-13.3 | Özet tablo: Yöntem, MAE, RMSE, Bias, Exact, süre | Tablo 5 | ☑ |

## §14 Zamansal analiz

| ID | Gereksinim | Kanıt | Durum |
|---|---|---|---|
| R-14.1 | Her blok için kare no – hücre sayısı grafiği | Şekil 5 | ☑ |
| R-14.2 | Gerçek, baseline, nihai aynı grafikte | Şekil 5 | ☑ |
| R-14.3 | Ardışık değişimler değerlendirilir | `results/test/temporal_deltas.csv` | ☑ |
| R-14.4 | Ani/tutarsız değişimlerin nedenleri tartışılır | rapor §VI | ☑ |
| R-14.5 | 3 blok ayrı segment olarak değerlendirilir | Şekil 5 (3 panel) | ☑ |

## §15 Tartışma soruları (raporda hepsi cevaplanır)

| ID | Soru | Durum |
|---|---|---|
| R-15.1 | Hangi yoğunluk dönüşümleri daha başarılı? | ☑ |
| R-15.2 | Filtre ve kernel boyutu sayım hatasını nasıl değiştirdi? | ☑ |
| R-15.3 | Hangi segmentasyon yaklaşımı daha başarılı? | ☑ |
| R-15.4 | Morfoloji sırası ve SE boyutu etkisi? | ☑ |
| R-15.5 | Hangi işlemler ölçülebilir iyileşme sağladı? | ☑ |
| R-15.6 | Doğrulamada başarılı yöntem testte de başarılı mı? | ☑ |
| R-15.7 | Nihai pipeline baseline'dan iyi mi? | ☑ |
| R-15.8 | Hatalı sayımların temel nedenleri? | ☑ |
| R-15.9 | Başka mikroskobik görüntülere genellemede sınırlamalar? | ☑ |
| R-15.10 | Nicel sonuçlar ve görsel örnekler birlikte değerlendirilir | ☑ |

## §16 Rapor yapısı (6–8 sayfa, kaynakça/ekler hariç)

| ID | Bölüm | Durum |
|---|---|---|
| R-16.1 | Giriş ve Problem Tanımı (problem, amaç, yaklaşımlar, kapsam) | ☑ |
| R-16.2 | Veri Seti ve Deneysel Tasarım (özellikler, seed, listeler, referans, grupların amacı) | ☑ |
| R-16.3 | Yöntem ve Pipeline Tasarımı (yöntemler, alternatifler, baseline, ≥3 aday, akış diyagramı) | ☑ |
| R-16.4 | Deneysel Karşılaştırmalar ve Parametre Analizi | ☑ |
| R-16.5 | Doğrulama ve Nihai Yöntemin Belirlenmesi | ☑ |
| R-16.6 | Bağımsız Test Sonuçları | ☑ |
| R-16.7 | Tartışma ve Sonuç | ☑ |
| R-16.8 | Kaynakça | ☑ |
| R-16.9 | Sayfa sınırı 6–8 | ☑ |

## §17 Zorunlu tablo ve şekiller

| ID | Öğe | Durum |
|---|---|---|
| T1 | Rastgele seçilen görüntüler ve veri grupları | ☑ |
| T2 | ≥10 deney konfigürasyonu: yöntem, parametre, performans | ☑ |
| T3 | ≥3 aday pipeline doğrulama performansı | ☑ |
| T4 | 15 test karesi gerçek/tahmin | ☑ |
| T5 | Baseline vs nihai test metrikleri | ☑ |
| F1 | Nihai pipeline akış diyagramı | ☑ |
| F2 | Orijinal + yoğunluk dönüşümleri + histogramlar | ☑ |
| F3 | Segmentasyon ve morfoloji çıktıları karşılaştırması | ☑ |
| F4 | Nihai pipeline aşama aşama çıktıları | ☑ |
| F5 | 3 test bloğu zamansal değişim | ☑ |
| F6 | Başarılı, hatalı, zorlayıcı sayım örnekleri | ☑ |
| R-17.1 | Görseller mümkünse aynı görüntü üzerinde; başlıklar yöntem+parametre içerir | ☑ |
| R-17.2 | Tüm tablo/şekiller metinde numarasıyla anılır ve yorumlanır | ☑ |

## §18 Kod, notebook, GitHub

| ID | Gereksinim | Durum |
|---|---|---|
| R-18.1 | Tekrarlanabilir 10 adım (okuma, seçim, referans, baseline, deneyler, tablolar, doğrulama, parametre kaydı, referanssız test tahmini, metrik/grafik) | ☑ |
| R-18.2 | Okunabilir kod, anlaşılır isimler | ☑ |
| R-18.3 | Zorunlu dosyalar: README.md, requirements.txt, main.ipynb, selected_frames.csv, experiments.csv, validation_results.csv, final_pipeline.json, test_predictions_locked.csv, test_results.csv | ☑ |
| R-18.4 | README içeriği: açıklama, indirme linki, seed, gereksinimler, Colab/Jupyter talimatı, çalışma sırası, nihai pipeline özeti, CSV/grafik açıklaması | ☑ |
| R-18.5 | Veri belirtilen konuma konunca ek manuel düzenleme olmadan çalışır | ☑ |
| R-18.6 | Kilit commit'i test değerlendirme commit'inden ayrı | ☑ |
| R-18.7 | Ham görüntüler, referans maskeler ve kopyaları **repoya konmaz**; veri görüntüsü içeren çıktılar repoda tutulmaz; notebook çıktıları temizlenir | ☑ |

## §19 Teslim

| ID | Gereksinim | Durum |
|---|---|---|
| R-19.1 | Teknik rapor PDF | ☑ |
| R-19.2 | GitHub repo bağlantısı (kullanıcı push edecek) | ◐ yerel repo hazır; push ve bağlantı kullanıcıda |
| R-19.3 | Notebook repoda | ☑ |
| R-19.4 | CSV sonuç dosyaları | ☑ |
| R-19.5 | Tekrarlanabilirlik bilgileri (seed, indeksler, sürümler, talimatlar) | ☑ |
| R-19.6 | Kod ve rapordaki sonuçlar tutarlı | ☑ |

## §21 Rubrik (öz-değerlendirme için)

| Kriter | Puan | Öz-değerlendirme |
|---|---|---|
| Rastgele seçim, referans, tekrarlanabilirlik | 10 | |
| Sistematik karşılaştırma ve parametre analizi | 25 | |
| Pipeline geliştirme ve sayım | 20 | |
| Doğrulamaya dayalı seçim ve gerekçe | 15 | |
| Bağımsız test, baseline, zamansal analiz | 20 | |
| Rapor, tablo/şekiller, GitHub, tekrarlanabilirlik | 10 | |
