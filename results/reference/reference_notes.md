# Referans sayım notları

- Kaynak: `01_GT/TRA/man_trackXXX.tif` (Seq 01; yalnız geliştirme ve doğrulama kareleri).
- Yöntem: 0 hariç benzersiz pozitif etiket kimliği sayısı.
- TRA etiketleri GOWT1'de hücre çekirdeğini kabaca kaplayan işaretçilerdir; her hücre için tam bir
  segmentasyon değildir. Bu nedenle sayım için güvenilir, piksel doğruluğu için değildir.
- Kenara değen hücreler TRA'da sayılmıştır; bu nedenle pipeline'larda kenar nesneleri atılmaz.
- 15 karede toplam 0 kenar hücresi var; görüntü dışına kısmen taşan hücreler
  sayıma dahildir ancak küçük göründükleri için min. alan eşiğiyle kaybolma riski taşır.
- Tüm 15 kare için TRA etiketi mevcuttur (kapsanmayan kare yok).

| Kare | Grup | Referans | Kenar hücresi | Küçük işaretçiler (<500 px) |
|---|---|---|---|---|
| 0 | development | 23 | 0 | - |
| 4 | development | 23 | 0 | - |
| 36 | development | 24 | 0 | - |
| 37 | development | 24 | 0 | - |
| 42 | development | 24 | 0 | - |
| 46 | development | 24 | 0 | - |
| 47 | development | 25 | 0 | - |
| 50 | development | 23 | 0 | [9] |
| 79 | development | 20 | 0 | - |
| 80 | development | 20 | 0 | - |
| 16 | validation | 23 | 0 | [16] |
| 25 | validation | 24 | 0 | [22] |
| 57 | validation | 21 | 0 | - |
| 72 | validation | 21 | 0 | - |
| 91 | validation | 20 | 0 | - |
