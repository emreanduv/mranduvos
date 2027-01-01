# Mr. Anduv! Studio — bu repoda çalışan yapay zekâlar için (ChatGPT + Claude)

Tam protokol: emreanduv/mranduv-studio `AGENTS.md`. Bu repo: MrAnduvOS işletim sistemi (Debian 13 / LMDE çizgisi). Kurallar: `CLAUDE.md` (ChatGPT için de bağlayıcı).

- İşe başlamadan önce `main`, açık dallar, PR'lar ve Issue'lar okunur; öbür ajanın son işi sessizce ezilmez.
- İş `claude/<konu>` ya da `chatgpt/<konu>` dalında; `main`'e birleştirme `CLAUDE.md`'deki şartlarla.
- **Yayın ritmi (Emre onayladı, 31 Aralık 2026):** `main`'e girmek sürüm çıkarmaz. Deneme sürümü pazartesi ve perşembe akşamı çıkar; önceki deneme kararlı olmadan ya da geri çekilmeden yenisi çıkmaz, acil güvenlik düzeltmesi istisna (`belge/KANAL.md`). Bu depoda birleştirme şartları `CLAUDE.md`'de (yeşil denetim + iki ISO + Ventoy denemesi; Emre'ye sorulmaz) (`iso.yml`). Belge değişikliğinde de dal + PR kullanılır.
- Denetim komutları: `./belge/kural-denetimi.sh`, `shellcheck`, `./paketler/paketle.sh _paketler 0.0.0`, Denetim iş akışı (`denetim.yml`, sırsız).
- Her iş ChatGPT'ye denetletilir: rapor "Denetim: <iş>" Issue'su, önerilen kod `chatgpt/<konu>-denetim` dalı.
- Repo public: sır asla girmez.
