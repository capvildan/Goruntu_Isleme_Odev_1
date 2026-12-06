"""cellcount — klasik görüntü işleme ile CTC Fluo-N2DH-GOWT1 hücre sayımı.

Modüller:
    config     proje sabitleri ve yollar
    io         görüntü / etiket okuma (test etiketleri kilit korumalı)
    runlog     yapılandırılmış log + trace kaydı
    selection  seed tabanlı deterministik kare seçimi
    reference  TRA etiketlerinden referans hücre sayıları
    ops        klasik görüntü işleme operatörleri (yoğunluk, filtre, segmentasyon, morfoloji)
    pipeline   JSON tanımlı pipeline motoru
    metrics    MAE, RMSE, Bias, Exact-count accuracy, nesne düzeyi hata analizi
    lock       nihai pipeline kilidi ve test erişim kontrolü
    viz        ortak görselleştirme stili ve yardımcıları
"""

__version__ = "1.0.0"
