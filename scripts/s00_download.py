"""S00 — Veri setinin indirilmesi (yönerge §2).

CTC Fluo-N2DH-GOWT1 *eğitim* arşivini resmî bağlantıdan indirir ve ``data/`` altına açar.
Veri zaten varsa yalnız bütünlük kontrolü yapar. Resmî challenge test arşivi kullanılmaz.
"""
import _bootstrap  # noqa: F401
import hashlib
import urllib.request
import zipfile

from cellcount import config
from cellcount.runlog import RunLogger

EXPECTED_DIRS = ["01", "02", "01_GT/TRA", "02_GT/TRA", "01_GT/SEG", "02_GT/SEG"]


def main() -> None:
    url = config.PROJECT["dataset"]["training_url"]
    root = config.data_root()
    zip_path = root.parent / "Fluo-N2DH-GOWT1.zip"
    with RunLogger("s00_download", params={"url": url, "data_root": str(root)}) as run:
        if not root.exists():
            root.parent.mkdir(parents=True, exist_ok=True)
            if not zip_path.exists():
                run.info(f"İndiriliyor: {url}")
                urllib.request.urlretrieve(url, zip_path)
            run.info("Arşiv açılıyor")
            with zipfile.ZipFile(zip_path) as z:
                z.extractall(root.parent)
        else:
            run.info(f"Veri mevcut: {root}")
        if zip_path.exists():
            h = hashlib.sha256(zip_path.read_bytes()).hexdigest()
            run.event("zip_checksum", sha256=h, size_bytes=zip_path.stat().st_size)
            run.info(f"Arşiv SHA-256: {h}")
        for d in EXPECTED_DIRS:
            p = root / d
            n = len(list(p.glob("*.tif"))) if p.exists() else 0
            run.event("folder_check", folder=d, exists=p.exists(), n_tif=n)
            run.info(f"{d:<10} -> {'var' if p.exists() else 'YOK'} ({n} tif)")
            if not p.exists():
                raise FileNotFoundError(p)


if __name__ == "__main__":
    main()
