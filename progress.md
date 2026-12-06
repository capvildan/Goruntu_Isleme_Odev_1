# progress.md — İlerleme Günlüğü

Kronolojik kayıt. Her girdi: faz, yapılan, çıktılar, karar/gözlem, sonraki adım. Saatler yerel saattir (UTC+3).

## 2026-12-06

### 17:30 — F0 Ortam ve repo kurulumu
- Yönerge (`Goruntu_Isleme_Yuksek_Lisans_Midterm_Odevi.docx`) baştan sona okundu, `docs/YONERGE_GEREKSINIMLER.md` içine R-xx gereksinimleri olarak aktarıldı.
- Öğrenci no 29001 → seed **31027**. Ad soyad: Vildan ÇAP (bölüm bilgisi henüz yok → raporda yer tutucu).
- `git init -b main`; `.venv` (Python 3.12.10); OpenCV 5.1, NumPy 2.5, SciPy 1.18, scikit-image 0.26, Matplotlib 3.11, pandas 3.1, seaborn, plotly, jupyter, pytest, tifffile+imagecodecs.
- Görüntüler LZW sıkıştırmalı TIFF → `imagecodecs` gerekli.
- LaTeX: sistemde yoktu; kullanıcı onayıyla tectonic 0.17 `tools/` altına kuruldu (XeTeX tabanlı).
- Veri seti indirildi (56.6 MB): 01 ve 02 sekansları 92'şer kare, 1024×1024 uint8; TRA tüm kareleri kapsıyor, SEG kısmi.
- Kural/plan dosyaları yazıldı. Commit `08f1d86`.

### 17:45 — F1 EDA
- 184 karenin istatistikleri; Seq 02, Seq 01'e göre ~2 kat karanlık (p99 31.7 vs 67.4); piksellerin %57–62'si 0; hücre parlaklığı çok heterojen.
- Commit `56479d0`.

### 17:47 — F2 Seçim (algoritmadan önce)
- Val: 16, 25, 57, 72, 91 · Dev: 0, 4, 36, 37, 42, 46, 47, 50, 79, 80 · Test: B1 3–7, B2 30–34, B3 45–49 (ilk denemede).
- Commit `a2c4a8e` (ilk algoritma commit'inden önce).

### 17:51 — F3 Referans sayımlar
- Dev 20–25, val 20–24; kenar hücresi yok; 3 karede bölünme işaretçisi. Görsel kontrol yapıldı. Commit `4feaa88`.

### 17:52 — F4 Baseline
- Otsu + CCL; min alan sweep → 50 px (dev MAE 5.80). Commit `dbb2ce2`.

### 17:54–18:13 — F5 Deneyler
- İlk koşu ayırma aşamasında `with_step` hatasıyla durdu (log korunuyor); düzeltildi, sabit eşik ızgarası HE ölçeğine göre [0.02, 0.98]'e genişletildi.
- 45 kontrollü deney + 12 sweep; aşama en iyileri: HE → filtresiz → adaptif Gauss (b=151, c=0.05) → açma r3 + delik doldurma → WS md=25 → min alan 100 (dev MAE 1.00).
- Gözlem: HE sonrası Otsu/Triangle/Li aynı maskeyi veriyor (eşikler aynı kuantalama boşluğuna düşüyor); medyan filtre HE sonrası felaket; birleşme hatası hiç yok, watershed kazancı hata telafisinden.
- Commit `e03e908`.

### 18:14 — F6 Doğrulama
- A 1.20 / B 1.80 / C 1.80 / baseline 2.40 (val MAE) → Pipeline A. Commit `af14bed`.

### 18:15 — F7 Kilit
- `final_pipeline.json`, `test_predictions_locked.csv`, SHA-256 manifest → **ayrı kilit commit'i** `1eae999`.

### 18:15 — F8 Test
- Kilit doğrulandı, referanslar okundu. Nihai MAE 4.40 / RMSE 5.35 / Bias +4.40 / Exact 0.13; baseline 7.33 / 8.79 / +1.87 / 0.00.
- Alan kayması: Seq 02 daha karanlık → parçalanma FP baskın. Commit `3c2b189` (kilitten ayrı).

### 18:16–18:45 — F9 Görseller, panel, testler, notebook, README
- Şekil 1–6, ~20 grafik, log/trace grafikleri, konsol çıktısı görselleri, Plotly paneli. Commit `2e793e8` (ilk sürüm).
- **Tekrarlanabilirlik bulgusu:** deneylerde MAE+RMSE eşitlikleri ölçülen süreyle bozulmuştu (E26/E32; t∈{0.76,0.78,0.80}). Süre gürültülü olduğundan kararlar `config/frozen_decisions.json` ile donduruldu; `s05 --verify` ile yeniden koşu: deney kimlikleri, metrikler ve adaylar birebir aynı.
- pytest: birim + bütünlük (sızıntı, kilit, commit sırası, DL yasağı, veri dosyası yok) + e2e (kilitli tahminlerin ve doğrulama metriklerinin yeniden üretimi).
- `lock.py` git çıktısı UTF-8 okunacak şekilde düzeltildi (log'da Türkçe commit konusu bozuk görünüyordu); s08 yeniden koşuldu, sonuçlar aynı.
- Notebook: alt süreçlere `MPLBACKEND` (inline) geçtiği için s01 düşüyordu → düzeltildi; uçtan uca yürütme testi yapılıyor.

### 18:30–18:45 — F10 IEEE rapor
- `report/main.tex` (IEEEtran conference, Türkçe), tablolar `report/generated/` altından otomatik; XeTeX için TeX Gyre Termes.
- Gövde 7 sayfa (6–8 sınırı içinde), kaynakça s. 8, ekler s. 9–16 (log/trace görselleri, konsol çıktıları dahil).

### 19:15 — F11 Son review
- Notebook uçtan uca (nbconvert) hatasız; pytest 35/35; s04/s05/s06 doğrulama modlarında kayıtlı sonuçlar birebir yeniden üretildi.
- reviewer.md tüm maddeler kontrol edildi (sonuç tablosu dosyada). Açık: raporda bölüm adı (yer tutucu), GitHub push (kullanıcı).
- Rapor kaynağı main.tex ve otomatik tablolar repoda.

### 19:20 — Rapor PDF'inin repoya eklenmesi
- Kullanıcı kararıyla `report/main.pdf` .gitignore'dan çıkarılıp versiyon kontrolüne eklendi. §18.5 yalnız orijinal görüntüleri, referans maskeleri ve kopyalarını açıkça yasaklıyor; PDF için doğrudan yasak yok. Veri görüntüsü içeren tekil şekil dosyaları (`figures/private/`) ve veri seti git dışında kalmaya devam ediyor.

### 19:30 — §20 akademik/deneysel kurallar kontrolü
- 10 madde kanıtla kontrol edildi: `docs/KURAL_UYUM_20.md`.
- Taranmamış üç varsayılan parametre (watershed σ=2, disk SE, HE 256 bin) için yalnız dev üzerinde kilit sonrası duyarlılık analizi (`s12_sensitivity.py`): üçü de en iyi değer; nihai pipeline değişmedi. Rapor §IV'e bir paragraf eklendi.

### 19:40 — Yönergenin tüm başlıklarına göre yeniden kontrol (§1–§21)
- `docs/YONERGE_UYUM_KONTROLU.md`: her başlık için kanıtlı uyum tablosu.
- Düzeltmeler: Tablo 3–5 sütun adları yönergedeki adlarla birebir yapıldı (Validation MAE/RMSE, Ortalama süre, Gerçek sayı, Baseline tahmini, Nihai tahmin, Baseline/Nihai mutlak hata, Exact-count Accuracy); ekteki dört şekil (deney grafikleri, ısı haritası, log/trace, konsol) metinde anılmıyordu → 'Ek şekillerin yorumu' paragrafı eklendi; README'ye yazılım sürümleri tablosu; Tablo 4 taşması ve kilit paragrafındaki boşluk düzeltildi.
- Açık: GitHub push/bağlantı (kullanıcı uygun ağa geçince).

### 19:45 — PDF'in repodan çıkarılması ve GitHub hazırlığı
- Kullanıcı 'yönergede ne isteniyorsa' dedi: §18.5 gereği veri görüntülü şekiller içeren `report/main.pdf` repodan çıkarıldı; henüz push edilmemiş son üç commit'ten de `git filter-branch` ile silindi (kilit ve değerlendirme commit'leri değişmedi). Yerel yedek dal: `backup/pdf-oncesi-yedek` (push edilmez).
- Depo: kullanıcı tarafından oluşturulan public https://github.com/capvildan/Goruntu_Isleme_Odev_1 (remote: origin).

### 19:55 — Kurum bilgisi
- Yazar bloğu: Yapay Zeka Mühendisliği Yüksek Lisans Programı, Üsküdar Üniversitesi (kullanıcıdan). README ve config/project.json güncellendi; PDF yeniden derlendi.

### 20:05 — §15 tartışma soruları kontrolü
- Rapordaki tüm sayısal iddialar experiments.csv, sweep, doğrulama ve test CSV'lerine karşı kontrol edildi. Düzeltilenler: kontrast germe açıklaması (yanlış mekanizma), histogram eşleme gerekçesi (dayanaksız), CLAHE/gamma tarama ifadesi (belirsiz), Gauss/medyan/bilateral/Laplace açıklamaları nesne düzeyi verilerle değiştirildi (Laplace 'parçalama' değil 'kaçırma'), adaptif eşik 'dar arka planı korur' iddiası kaldırıldı ve F1 düşüşü eklendi, b=51'in fazla sayım olduğu düzeltildi.
- §VII, §15'in dokuz sorusuna numaralı cevaplar (S1–S9) olarak yeniden yazıldı; her cevap sayı + şekil referansı içerir.
- Filtreler için görsel örnek yoktu → Ek şekil (fig_filter_comparison, E07–E15 aynı kare) eklendi.
- Gövde ~7.6 sayfa (8 sınırı içinde).

### 20:15 — §17 zorunlu tablo/şekil kontrolü
- 5 tablo ve 6 şekil güncel PDF'te yönerge numaralarıyla mevcut; hepsi metinde anılıyor.
- Düzeltmeler: Şekil 3 CCL/watershed panel başlıklarına açma r=3, DD, min alan 100; Şekil 5 göstergesine yöntem+parametre; Şekil 6 panel başlıklarına her iki yöntemin tüm parametreleri; Şekil 5–6 alt yazılarına parametreler; Şekil 4 ve Tablo 1 için metinde yorum paragrafları. Gövde 8 sayfa sınırında tutmak için §VI-C ve sonuç paragrafı kısaltıldı, Şekil 6 genişliği küçültüldü.

### 20:25 — §16 bölüm yapısı kontrolü
- 16.1–16.8 alt maddeleri raporda bölüm/sayfa ile eşleştirildi.
- Güçlendirmeler: 3 adayın tanımı Tablo 3 notuna; seçilen tüm parametreler §V metnine (Şekil 1/Tablo 6'ya ek); §VII'ye 'Avantajlar ve sınırlamalar' paragrafı (önceki düzenlemede kaybolmuştu). Şekil 2 eksen etiketi çakışması ve Şekil 3 başlık çakışması giderildi; gövde 8 sayfada tutuldu.
