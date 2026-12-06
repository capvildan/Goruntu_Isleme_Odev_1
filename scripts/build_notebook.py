"""main.ipynb'yi üretir (çıktısız). Notebook, scriptleri yönergedeki sırayla çağırır."""
import nbformat as nbf
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell

cells = [
    md("""# Klasik Görüntü İşleme ile Mikroskobik Görüntülerde Hücre Sayımı
**Görüntü İşleme Yüksek Lisans Ara Sınav Projesi** — Vildan ÇAP (öğrenci no 29001)

Veri seti: Cell Tracking Challenge **Fluo-N2DH-GOWT1** eğitim arşivi
(<https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip>).
Rastgele seçim seed'i: **29001 + 2026 = 31027**.

Bu notebook tüm adımları yönergedeki sırayla, tekrarlanabilir biçimde çalıştırır:

| Adım | Script | Yönerge |
|---|---|---|
| 0 | `s00_download.py` — veri indirme / doğrulama | §2 |
| 1 | `s01_eda.py` — ön inceleme | §2 |
| 2 | `s02_select_frames.py` — seed ile seçim (`selected_frames.csv`) | §3 |
| 3 | `s03_reference_counts.py` — dev/val referans sayıları | §4 |
| 4 | `s04_baseline.py` — Otsu + CCL baseline | §5 |
| 5 | `s05_experiments.py` — kontrollü deneyler (`experiments.csv`) | §6–§10 |
| 6 | `s06_validation.py` — aday karşılaştırma (`validation_results.csv`) | §11 |
| 7 | `s07_lock_and_predict.py` — kilit + test tahmini (`final_pipeline.json`, `test_predictions_locked.csv`) | §12 |
| 8 | `s08_evaluate_test.py` — test metrikleri (`test_results.csv`) | §13–§14 |
| 9 | `s09_figures.py`, `s10_log_dashboard.py` — şekiller, tablolar, log paneli | §16–§17 |

> **Test güvenliği:** Seçim (s02) ve kilit (s07) bir kez yapılır ve git'e ayrı commit'lerle kaydedilmiştir.
> Notebook yeniden çalıştırıldığında bu adımlar **yeniden seçim/tahmin yapmaz**, yalnız kayıtlı dosyaları doğrular.
> GitHub'a yüklenen sürümde çıktılar temizlenmiştir (veri seti görüntüleri gömülmez, §18.5)."""),
    md("## 0. Ortam\nColab'da çalışıyorsanız repo klonlanır ve eksik paketler kurulur. Jupyter'de repo kökünde açmanız yeterlidir."),
    code("""import os, sys, subprocess, json
from pathlib import Path

IN_COLAB = "google.colab" in sys.modules
REPO_URL = os.environ.get("CELL_REPO_URL", "")  # Colab için: GitHub repo adresi (README'ye bakınız)
if IN_COLAB and not Path("src/cellcount").exists():
    assert REPO_URL, "Colab'da CELL_REPO_URL ortam değişkenine GitHub repo adresini verin."
    subprocess.run(["git", "clone", REPO_URL, "repo"], check=True)
    os.chdir("repo")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "tifffile", "imagecodecs", "plotly"], check=True)

ROOT = Path.cwd()
sys.path.insert(0, str(ROOT / "src"))
print("Repo kökü:", ROOT)
print("Python:", sys.version.split()[0])"""),
    code("""def run_step(script, *args, tail=12):
    \"\"\"Bir adımı ayrı süreçte çalıştırır; log'un son satırlarını gösterir.\"\"\"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")\n    env.pop("MPLBACKEND", None)  # notebook'un inline backend'i alt süreçlere geçmesin
    p = subprocess.run([sys.executable, f"scripts/{script}", *args], capture_output=True, text=True,
                       encoding="utf-8", env=env, cwd=ROOT)
    out = (p.stdout + p.stderr).strip().splitlines()
    print("\\n".join(out[-tail:]))
    if p.returncode != 0:
        raise RuntimeError(f"{script} başarısız (çıkış kodu {p.returncode})")"""),
    md("## 1. Veri seti (§2)\nVeri `data/Fluo-N2DH-GOWT1/` altında yoksa resmî bağlantıdan indirilir. Farklı konum için `CELL_DATA_ROOT` ortam değişkeni kullanılabilir."),
    code('run_step("s00_download.py")'),
    code("""run_step("s01_eda.py", tail=4)
import pandas as pd
from IPython.display import Image, display
print(json.dumps(json.load(open("results/eda/dataset_summary.json", encoding="utf-8")), indent=1, ensure_ascii=False)[:1500])
display(Image("figures/charts/eda_intensity_timeline.png", width=800))"""),
    md("## 2. Seed ile veri seçimi (§3)\n`selected_frames.csv` zaten varsa yeniden seçim **yapılmaz**; aynı seed ile yeniden hesaplanıp birebir aynı olduğu doğrulanır."),
    code("""run_step("s02_select_frames.py", tail=4)
display(pd.read_csv("selected_frames.csv"))
display(Image("figures/charts/selection_timeline.png", width=800))"""),
    md("## 3. Referans hücre sayıları (§4)\nYalnız geliştirme ve doğrulama karelerinin `01_GT/TRA` etiketleri okunur."),
    code("""run_step("s03_reference_counts.py", tail=3)
display(pd.read_csv("results/reference/dev_val_reference.csv")[["group", "frame", "ref_count"]])"""),
    md("## 4. Baseline (§5)\nGri okuma → Otsu → bağlı bileşen etiketleme → sayım; min. alan yalnız geliştirme verisiyle belirlenir. `config/baseline_fixed.json` varsa yeniden sabitlenmez, yalnız aynı sonucun çıktığı doğrulanır (`results/sweeps/rerun/`)."),
    code("""run_step("s04_baseline.py", tail=4)
display(pd.read_csv("results/sweeps/baseline_min_area.csv")[["min_area", "MAE", "RMSE", "Bias"]])"""),
    md("## 5. Kontrollü deneyler (§6–§10)\n`experiments.csv` mevcutsa deneyler `--verify` modunda yeniden koşulur ve sonuçların kayıtlı tabloyla aynı olduğu doğrulanır (yaklaşık 10 dakika)."),
    code("""args = ["--verify"] if Path("experiments.csv").exists() else []
run_step("s05_experiments.py", *args, tail=4)
exp = pd.read_csv("experiments.csv")
display(exp[["Deney ID", "Aşama", "Değişen faktör", "Yoğunluk", "Filtre", "Segment.", "Morfoloji", "Ayırma", "Count MAE", "RMSE", "Bias"]])
display(Image("figures/charts/experiments_mae_bar.png", width=900))
display(Image("figures/charts/parameter_sweeps.png", width=900))"""),
    md("### 5b. Tüm geliştirme görüntülerinin görsel incelemesi (§10.6)\nPanolar `figures/private/dev_review/` altına yazılır (veri görüntüsü içerir, repoda yok)."),
    code("""run_step("s11_dev_review.py", tail=2)
display(pd.read_csv("results/experiments/visual_review_dev_val.csv"))"""),
    md("## 6. Doğrulama ve nihai pipeline seçimi (§11)\n`validation_results.csv` varsa seçim yeniden yapılmaz; süreler yeniden ölçülüp MAE/RMSE ve seçimin aynı olduğu doğrulanır (`results/validation/rerun/`)."),
    code("""run_step("s06_validation.py", tail=6)
display(pd.read_csv("validation_results.csv")[["Pipeline", "Validation MAE", "Validation RMSE", "Ortalama süre (ms)", "Seçim"]])"""),
    md("## 7. Kilit ve test tahminleri (§12)\nKilit bir kez oluşturulur. Dosyalar zaten varsa yeniden tahmin yapılmaz; yalnız SHA-256 manifesti doğrulanır."),
    code("""from cellcount import lock
if Path("test_predictions_locked.csv").exists():
    man = json.load(open(lock.MANIFEST, encoding="utf-8"))
    ok = all(lock.sha256(f) == h for f, h in man["sha256"].items())
    print("Kilit mevcut, manifest doğrulaması:", ok)
else:
    run_step("s07_lock_and_predict.py")
    print("ŞİMDİ final_pipeline.json, test_predictions_locked.csv ve results/lock/ dosyalarını AYRI bir commit ile kaydedin.")
print(json.dumps(json.load(open("final_pipeline.json", encoding="utf-8"))["final_pipeline"], indent=1, ensure_ascii=False))
display(pd.read_csv("test_predictions_locked.csv"))"""),
    md("## 8. Bağımsız test performansı ve zamansal analiz (§13–§14)"),
    code("""run_step("s08_evaluate_test.py", tail=6)
display(pd.read_csv("test_results.csv").iloc[:, :9])
display(pd.read_csv("results/test/test_summary.csv"))
display(Image("figures/charts/fig5_temporal_counts.png", width=900))"""),
    md("## 9. Şekiller, tablolar ve log paneli (§16–§17)\nVeri görüntüsü içeren şekiller `figures/private/` altına yazılır ve repoya eklenmez."),
    code("""run_step("s09_figures.py", tail=3)
run_step("s10_log_dashboard.py", tail=2)
display(pd.read_csv("logs/runs_index.csv").tail(15))"""),
    md("## 10. Testler\nBirim, bütünlük (sızıntı/kilit) ve uçtan uca testler."),
    code("""p = subprocess.run([sys.executable, "-m", "pytest", "-q", "tests"], capture_output=True, text=True, encoding="utf-8", cwd=ROOT)
print(p.stdout[-1500:])"""),
]

nb = nbf.v4.new_notebook(cells=cells, metadata={
    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
    "language_info": {"name": "python"}})
nbf.write(nb, ROOT / "main.ipynb")
print("main.ipynb yazıldı")
