# AGENTS.md

Bu repoda çalışan tüm yapay zekâ ajanları ve geliştiriciler için kurallar **`CLAUDE.md`** dosyasındadır; aynen geçerlidir.

Özet (öncelik sırasıyla):
1. Ödev yönergesi (`Goruntu_Isleme_Yuksek_Lisans_Midterm_Odevi.docx`) tek doğruluk kaynağıdır → `docs/YONERGE_GEREKSINIMLER.md`.
2. Seed 31027; `selected_frames.csv` değiştirilemez.
3. Test referansları (`02_GT`) yalnız kilit commit'inden sonra `s08_evaluate_test.py` içinde okunur.
4. Yalnız klasik görüntü işleme; derin öğrenme yasak.
5. Veri görüntüleri ve onlardan türeyen görseller git'e girmez (`figures/private/`).
6. Her adım loglanır (`logs/runs/...`), `progress.md` güncellenir, Türkçe detaylı commit atılır (atıf satırı yok, push yok).

Klasöre özel kurallar: `src/CLAUDE.md`, `scripts/CLAUDE.md`, `report/CLAUDE.md`, `tests/CLAUDE.md`, `logs/CLAUDE.md`.
