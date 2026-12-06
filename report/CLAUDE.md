# report/ kuralları
- IEEE conference şablonu (`\documentclass[conference]{IEEEtran}`), Türkçe metin (`babel` turkish), derleme: `tools\tectonic\tectonic.exe report\main.tex`.
- Bölüm yapısı yönerge §16 ile **birebir**: Giriş ve Problem Tanımı; Veri Seti ve Deneysel Tasarım; Yöntem ve Pipeline Tasarımı; Deneysel Karşılaştırmalar ve Parametre Analizi; Doğrulama ve Nihai Yöntemin Belirlenmesi; Bağımsız Test Sonuçları; Tartışma ve Sonuç; Kaynakça.
- Zorunlu Tablo 1–5 ve Şekil 1–6 (§17) bu numaralarla yer alır; metinde `\ref` ile anılır ve yorumlanır.
- Tablolardaki sayılar elle yazılmaz: `scripts/s09_figures.py` `report/generated/*.tex` üretir, rapor `\input` eder.
- 6–8 sayfa (kaynakça/ekler hariç). Ek'te log/trace görselleri.
