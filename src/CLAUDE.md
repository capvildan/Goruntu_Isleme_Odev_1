# src/ kuralları
- `cellcount` paketi saf fonksiyonlardan oluşur; dosya yazma yalnız `runlog` ve `viz` içinde.
- Her işlem (`ops.py`) `(image, **params) -> image` imzasına sahiptir ve `OPS` kayıt defterinde adıyla bulunur; pipeline'lar JSON ile tanımlanır (adım listesi: `{"op": ..., "params": {...}}`).
- Yalnız klasik yöntemler: OpenCV, NumPy, SciPy, scikit-image.
- `reference.py` test referansı fonksiyonunu (`load_test_reference_counts`) yalnız kilit doğrulamasından sonra çalıştırır (`lock.verify_lock()` zorunlu).
- Fonksiyon/değişken adları açıklayıcı; her modülün başında docstring.
