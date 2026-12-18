# Kaynaklar ve lisanslar

Önce ücretsiz ve açık kaynak (evren kuralı, G138). Her yeni parça buraya yazılır.

| Parça | Kaynak | Lisans | Nasıl kullanılıyor |
|---|---|---|---|
| Taban sistem | Debian 13 "trixie" (deb.debian.org) | DFSG uyumlu (paket paket) | live-build ile ISO |
| LMDE araçları | Linux Mint "gigi" deposu (packages.linuxmint.com) | GPL-2.0+/GPL-3.0 | mintupdate, mintinstall, mint-themes, mint-y-icons; Mint sanat ve marka paketleri alınmaz |
| Masaüstü | XFCE 4.20 + Whisker menü; Cinnamon (Debian paketleri) | GPL-2.0+ | iki ayrı ISO sürümü |
| USB'den açılış | Ventoy (kullanıcının kendi USB'si) | GPL-3.0 | ISO Ventoy'la açılır; `belge/ventoy-deneme.sh` ile denenir |
| Kurulum programı | Calamares + calamares-settings-debian | GPL-3.0+ | MrAnduvOS markasıyla |
| ISO derleyici | live-build | GPL-3.0+ | `derle.sh` |
| Gece Ufku çizimleri, mühür | emreanduv/turkiye-yuzyil `mr-anduv-1923` | GPL-3.0 (Mr. Anduv!) | duvar kâğıtları, simge, açılış |
| Açılış/kurulum görselleri | `tasarim/uret.py` (sıfırdan, cairo) | GPL-3.0 (Mr. Anduv!) | Plymouth, GRUB, Calamares, karşılama |
| Yazı tipleri | Inter, JetBrains Mono | SIL OFL 1.1 | arayüz |
| Claude Desktop | Anthropic resmi apt deposu | Anthropic'in kullanım koşulları | ISO'ya gömülmez; ilk açılışta resmi depodan kurulur |
| Steam | Flathub `com.valvesoftware.Steam` | Valve Steam Subscriber Agreement | oyun paketi; sözleşme ilk açılışta kullanıcıya gösterilir |
| Lutris, Heroic | Flathub | GPL-3.0 | oyun paketi |
| Wine, GameMode, MangoHud | Debian | LGPL-2.1+ / BSD-3 / MIT | oyun paketi |
| Bottles, ProtonUp-Qt, RetroArch, DOSBox Staging, ScummVM | Flathub | GPL-3.0 / GPL-2.0+ | oyun paketi (eski ve Windows oyunları) |
| Catfish, redshift, Timeshift, KDE Connect | Debian | GPL-2.0+ / GPL-3.0 | hızlı dosya arama, gece ışığı, otomatik yedek, telefon |
| Yazıcı: cups-browsed, ipp-usb, gutenprint, hpcups | Debian | GPL-2.0+ / Apache-2.0 | yazıcılar kendiliğinden |
