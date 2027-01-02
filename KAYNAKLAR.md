# Kaynaklar ve lisanslar

Önce ücretsiz ve açık kaynak (evren kuralı, G138). Her yeni parça buraya yazılır.

| Parça | Kaynak | Lisans | Nasıl kullanılıyor |
|---|---|---|---|
| Taban sistem | Debian 13 "trixie" (deb.debian.org) | DFSG uyumlu (paket paket) | live-build ile ISO |
| LMDE araçları | Linux Mint "gigi" deposu (packages.linuxmint.com) | GPL-2.0+/GPL-3.0 | mintinstall, mint-themes, mint-y-icons, mint-translations; Mint sanat ve marka paketleri alınmaz |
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

## Uygulama Merkezi kataloğu
ISO'ya gömülmez; kullanıcı tıklayınca resmi kaynağından kurulur. ONLYOFFICE (AGPL-3.0), GIMP (GPL-3.0), Krita (GPL-3.0), Inkscape (GPL-2.0+), Scribus (GPL-2.0+), Darktable (GPL-3.0), Blender (GPL-2.0+), Kdenlive (GPL-3.0), Shotcut (GPL-3.0), Natron (GPL-2.0), Audacity (GPL-3.0), Ardour (GPL-2.0), HandBrake (GPL-2.0), Xournal++ (GPL-2.0), PDF Arranger (GPL-3.0), Thunderbird (MPL-2.0), Calibre (GPL-3.0), RustDesk (AGPL-3.0), Transmission (GPL), VSCodium (MIT), Godot (MIT), FreeCAD (LGPL-2.0+), Joplin (AGPL-3.0), KeePassXC (GPL-3.0), GNU Backgammon (GPL-3.0), GNOME Chess/Mahjongg, Aisleriot, Stockfish (GPL-3.0), SuperTuxKart (GPL-3.0), OpenTTD (GPL-2.0), 0 A.D. (GPL-2.0, sanat CC BY-SA), Battle for Wesnoth (GPL-2.0), Luanti (LGPL-2.1). Microsoft 365, WhatsApp, Instagram, YouTube, Teams yalnız web adresine kısayoldur.

## Yapay zekâ yardımcıları ve Stüdyo paketi
ISO'ya gömülmez. ChatGPT: OpenAI'ın resmî Linux paketi (persistent.oaistatic.com; OpenAI kullanım koşulları). Claude Desktop: Anthropic'in resmî deposu. Gemini, Copilot, Perplexity: yalnız web adreslerine kısayol (kendi koşulları; logoları gömülmez). Stüdyo paketi (Flathub/Debian): Blender (GPL-2.0+), Godot (MIT), Krita (GPL-3.0), Inkscape (GPL-2.0+), GIMP (GPL-3.0), LibreSprite (GPL-2.0), Tiled (GPL-2.0), Audacity (GPL-3.0), Kdenlive (GPL-3.0), Android Studio (Google koşulları), GitHub Desktop (MIT, topluluk paketi), Unity Hub (Unity koşulları, topluluk paketi), Node.js (MIT), GitHub CLI (MIT), Git LFS (MIT).

## Mr. Anduv! oyunları
Kendi ürünlerimiz (emreanduv/* public depoları); her ürünün lisans ve kaynak listesi kendi deposunda ve oyun içinde Yardım → "Lisanslar ve kaynaklar"dadır.

## Uzaktan bağlantı ve Game Boy (19 Aralık 2026)
- RustDesk (AGPL-3.0, Flathub com.rustdesk.RustDesk): açık kaynak uzak masaüstü; XFCE (X11) oturumunda ekrandaki masaüstüne bağlanır.
- Sunshine (GPL-3.0, Flathub dev.lizardbyte.app.Sunshine) + Moonlight (GPL-3.0, Flathub com.moonlight_stream.Moonlight): oyun yayını.
- Chrome Uzak Masaüstü: Google'ın resmî .deb'i (dl.google.com), kendi koşullarıyla; ISO'ya gömülmez, istenince kurulur.
- mGBA (MPL-2.0, Flathub io.mgba.mGBA): Game Boy / Color / Advance öykünücüsü; oyun dosyası verilmez, kullanıcı kendi kartuşunun kopyasını kullanır.

## Uzaktan erişim servisi (19 Aralık 2026)
- RustDesk (AGPL-3.0): Flathub kopyası yerine resmî .deb (github.com/rustdesk/rustdesk/releases, son sürüm, GitHub'ın verdiği SHA-256 özetiyle denetlenir); systemd servisi giriş ekranında da çalışır.

## Yayın ve konsol/bulut oyun (19 Aralık 2026)
- OBS Studio (GPL-2.0) + obs-vkcapture (GPL-2.0) + OBS GStreamer eklentisi, GPU Screen Recorder (GPL-3.0), EasyEffects (GPL-3.0), qpwgraph (GPL-2.0), AntiMicroX (GPL-3.0), Protontricks (GPL-3.0): Flathub.
- chiaki-ng (AGPL-3.0, PlayStation Remote Play), Greenlight (MIT, Xbox uzaktan oynatma/bulut), PCSX2 (GPL-3.0), PPSSPP (GPL-2.0), RPCS3 (GPL-2.0), Dolphin (GPL-2.0+): Flathub. BIOS/yazılım/oyun dosyası verilmez.
- GeForce NOW (play.geforcenow.com) ve Xbox Cloud Gaming (xbox.com/play): web uygulaması olarak kendi penceresinde; hesap ve üyelik kullanıcınındır.
- Alınmayan: DuckStation (lisansı ticari olmayan/türetilemez, kuralımıza aykırı).

## Championship Manager 01/02 (19 Aralık 2026)
- Oyun: Eidos'un 2008 sonunda ücretsiz indirilebilir yaptığı sürüm (freeware). Dosyası dağıtılmaz; kullanıcı kendisi indirir (fmscout.com ücretsiz indirme sayfası, topluluk: champman0102.co.uk). MrAnduvOS yalnız indirilen dosyayı Wine ile kurar.
- 7zip (LGPL-2.1+, Debian): CD kalıbını açmak için.

## Görünüm zenginleştirme: duvar kâğıtları ve simgeler (19 Aralık 2026)
İlham listesi (öncelik Pardus 23 ve Pardus 25; sonra Pisi Linux 2.4 "Karagül" ve Türkmen Linux). Emre'nin kararı: duvar kâğıtları çizgi film tarzı değil, gerçek ya da gerçeğe yakın görseller olur. Pardus'un görünüm paketleri yine kurulmaz (pin -1); yalnız açık lisanslı içerik alınır.
- **Gerçekçi görseller** (10 adet, yapay zekâ): ElevenLabs Seedream 5 Pro ile üretildi (19 Aralık 2026). Kapadokya şafağı, Van Gölü gecesi, Halfeti, ay ışığında Bozbörü, Pamukkale, Ötüken bozkırı, Uzungöl, Nemrut şafağı, Salda, yayla ve bulut denizi. İstemlerde insan, yazı, logo, bayrak yok; çıktılar gözle denetlendi. Ötüken'deki taşta modelin uydurduğu işaretler yumuşatıldı (uydurma yazıt yok kuralı).
- **Türkiye fotoğrafları** (15 adet): [pardus/pardus-wallpaper-25-0](https://github.com/pardus/pardus-wallpaper-25-0), GPL-3.0+ (fotoğraflar açık lisansla; CC BY-SA 3.0). Fotoğrafçılar: Zeki Seferoğlu, Volkan Gülle, Ali Rıza Keskin, Fevzi Fırat Tatar, Mehmet Zahid Berktaş. Bayrak (Artvin), kutsal mekân iç görüntüsü (Cami, Marmara İlahiyat), insan ve maskot görselleri alınmadı. Pardus 23 fotoğraflarının lisansı yazılı olmadığı için alınmadı. Ayrıntı: `/usr/share/backgrounds/mranduvos/KAYNAK.txt`.
- **Simge teması** MrAnduvOS / MrAnduvOS Koyu: [Papirus](https://github.com/PapirusDevelopmentTeam/papirus-icon-theme) (GPL-3.0, Debian paketi `papirus-icon-theme`) üstüne kırmızı klasörler (Papirus'un kendi `-red` simgelerine bağ) ve mühür (başlat, dağıtım logosu, sembolik). `/usr/lib/mranduvos/ikon-temasi-kur` kurar; Papirus güncellenince dpkg tetikleyicisiyle yenilenir.

## Türkiye, TRT, yapay zekâ ve kişiselleştirme (20 Aralık 2026)
- **Türkiye ve TRT grupları** (Uygulama Merkezi): resmî kurum ve TRT web adresleri kendi penceresinde açılır. Kurum amblemleri ve logolar gömülmez (HUKUK: kurumlar yalnız yazıyla), genel tarayıcı simgesi kullanılır. TRT İzle artık tabii'ye yönlendiriyor; TRT Arşiv adresine ulaşılamadığı için alınmadı. Kandilli yalnız http sunduğu için alınmadı (deprem için AFAD var).
- **Yapay zekâ (web)**: DeepSeek, Mistral Le Chat, Grok, Qwen Chat, NotebookLM, Kumru (kumru.ai). DeepSeek ve Qwen'de yazılanlar Çin'deki sunuculara gider; açıklamada yazar, hassas iş için internetsiz seçenek önerilir.
- **İnternetsiz yapay zekâ**: Alpaca (GPL-3.0, Flathub `com.jeffser.Alpaca` + `com.jeffser.Alpaca.Plugins.Ollama`). Kumru-2B: VNGRS, Apache-2.0 (huggingface.co/vngrs-ai/Kumru-2B; Ollama'da `alibayram/kumru`). BİLGE kendi lisansını her kullanıcıya onaylattığı için kendiliğinden kurulmaz.
- **Speech Note** (MPL-2.0, Flathub `net.mkiol.SpeechNote`; Whisper ile internetsiz konuşmadan yazıya), **Upscayl** (AGPL-3.0, Flathub `org.upscayl.Upscayl`).
- **Komut satırı yardımcıları** (Stüdyo paketi, npm): Claude Code, Gemini CLI (Apache-2.0), OpenAI Codex CLI (Apache-2.0); her biri kendi kullanım koşullarıyla.
- **Tarayıcı denetimi ve betik araçları** (Stüdyo paketi): Playwright (Apache-2.0, PyPI) + Chromium (BSD-3-Clause, Playwright'ın kendi indirme adresinden); Debian'dan numpy (BSD), Pillow (HPND), fontTools (MIT), brotli (MIT), PyJWT (MIT), cryptography (Apache-2.0/BSD), google-auth (Apache-2.0), requests (Apache-2.0), jq (MIT), ripgrep (MIT/Unlicense), shellcheck (GPL-3.0), adb (Apache-2.0), vulkan-tools (Apache-2.0).
- **e-İmza**: pcscd, pcsc-tools, libccid, opensc, default-jre (Debian). Kartın kendi sürücüsü dağıtıcısından (Kamu SM) kullanıcı tarafından kurulur.
- **macOS gibi düzen**: xfce4-docklike-plugin (GPL-3.0, Debian). Kişiselleştir ekranı Pisi Linux'un Kaptan'ından (ilk açılış karşılama sihirbazı) ilham alır; kodu ve adı alınmadı.

## Türk yapımı oyunlar (20 Aralık 2026)
Oyunlar sekmesinde yalnız Steam mağaza bağlantısı; oyun dosyası, logo ya da kapak görseli gömülmez, oyunlar ücretlidir. Uygulama numaraları ve platformlar Steam'in appdetails servisinden, Linux uyumu ProtonDB özetlerinden (20 Aralık 2026) alındı.
- Mount & Blade: Warband (TaleWorlds, 48700): Steam'de yerel Linux sürümü.
- Mount & Blade II: Bannerlord (TaleWorlds, 261550): ProtonDB Gold.
- Erzurum (Proximity Games, 1392060): ProtonDB Platinum (az rapor).
- Supermarket Simulator (Nokta Games, 2670630): ProtonDB Platinum.
- Kebab Chefs! (Biotech Gameworks, Kocaeli, 1001270): ProtonDB Platinum.
- Cats and the Other Lives (Cultic Games, 1360390): ProtonDB Gold.
- Baron (Storm Rise Studio, 2679790): 22 Ekim 2026'da çıktı; ProtonDB raporu yok; şiddet içerir, kartta 18+ yazar.
Türk yapımı olduğu doğrulanamayanlar (Rising Lords, RONIN) listeye alınmadı.

## Flathub imza anahtarı (20 Aralık 2026)
`paketler/mranduvos-karsilama/usr/share/mranduvos/flathub.gpg`: Flathub'ın resmi açık anahtarı, https://dl.flathub.org/repo/flathub.flatpakrepo içindeki GPGKey alanından. Parmak izi 6E5C 05D9 79C7 6DAF 93C0 8135 4184 DD4D 907A 7CAE, alt anahtar 562702E9E3ED7EE8, geçerlilik 14 Haziran 2027'ye kadar.

## Atatürk'ün sözü (21 Aralık 2026)
"Bu sistem hakkında" sayfasındaki "Hürriyet ve bağımsızlık benim karakterimdir." sözü, T.C. Millî Eğitim Bakanlığı'nın "Atatürk'e Göre Atatürk" sayfasındaki haliyle: https://meb.gov.tr/ataturk/Ataturkdiyorki (eski dildeki hali "Hürriyet ve istiklâl benim karakterimdir"). Kısaltılmış "Bağımsızlık benim karakterimdir" hali kullanılmaz. İngilizcesi çeviridir.


## Oyun motorları ve geliştirici araçları (23 Aralık 2026)
- Unity Hub: Unity Technologies'in resmî Linux deposu https://hub.unity3d.com/linux/repos/deb (anahtar https://hub.unity3d.com/linux/keys/public, parmak izi A08C A7CD 4D00 6A41 28EC 2850 BE3E 6EA5 34E8 243F). Unity'nin kendi lisansı; Unity Editor Unity hesabıyla Hub'dan kurulur.
- Unreal Engine: Epic Games, https://www.unrealengine.com/linux (Unreal Engine EULA; dağıtılmaz, kullanıcı kendi hesabıyla indirir).
- .NET SDK: Microsoft, https://dot.net/v1/dotnet-install.sh (MIT).
- Flathub: org.godotengine.GodotSharp (MIT), io.dbeaver.DBeaverCommunity (Apache-2.0), com.visualstudio.code (Microsoft lisansı).
- Debian: clang, cmake, ninja-build, gdb, docker.io.

## Güvenlik paketi (isteğe bağlı)
- Debian 13 deposu (main, non-free: nikto): nmap, Wireshark, tcpdump, sqlmap, nikto, whatweb, wfuzz, ffuf, gobuster, dirb, dnsrecon, sublist3r, recon-ng, hydra, John the Ripper, hashcat, aircrack-ng, masscan, sslscan, testssl.sh, lynis, rkhunter, chkrootkit; her biri kendi açık kaynak lisansıyla.
- Distrobox (GPL-3.0) ve Podman (Apache-2.0): Kali kutusu.
- Kali Linux resmi kapsayıcı kalıbı `docker.io/kalilinux/kali-rolling` (OffSec; paketler kendi lisanslarıyla), içine `kali-tools-top10`. Kali deposu MrAnduvOS'un kendi kaynaklarına eklenmez.

## Bilig: yerleşik Türkçe yardımcı (30 Aralık 2026)
ISO'ya gömülmez (2 GB sınırı); ilk internet bağlantısında kendi "bilig" Release'imizden imzalı ve özet denetimli iner (`bilig-kur`), sonra internetsiz çalışır. Konuşmalar bilgisayardan çıkmaz, kaydedilmez.

| Parça | Kaynak | Lisans | Nasıl kullanılıyor |
|---|---|---|---|
| Motor: llama.cpp `llama-server` (etiket b13816, commit 2fead039) | github.com/ggml-org/llama.cpp | MIT (LICENSE-llama.cpp motorla birlikte gelir) | `bilig/motor-derle.sh` Debian 13 içinde derler; işlemci çeşitleri + Vulkan (amd64) |
| Güçlü model: cisimcik-4b (Q4_K_M, 2 parça) | huggingface.co/cisimcik/cisimcik-4b rev 8c089c4a (Qwen3.5-4B ince ayarı; dosya sha256'ları bilig.yml'de) | Apache-2.0 | 7 GB+ bellekte varsayılan; resmî ağırlıktan kendimiz dönüştürürüz, sürümü bilig.json'da |
| Hafif model: Kumru-2B (Q4_K_M) — **yayında değil** | huggingface.co/vngrs/Kumru-2B (VNGRS, rev 0b3cf37f); GGUF: icecubetr/Kumru-2B-GGUF rev b1bb0943, sha256 ddd7e27e… | Apache-2.0 | GGUF'un resmî ağırlıktan geldiği doğrulanamadı (kart "vngrs-ai/Kumru-2B" diyor, resmî depo vngrs/Kumru-2B); doğrulanana kadar ilk yayın yalnız Güçlü |
| Apache 2.0 lisans metni | apache.org | Apache-2.0 | yayına LICENSE-Apache-2.0.txt olarak eklenir |
| Bilig ince ayar araçları (yalnız eğitimde, sisteme girmez) | Hugging Face transformers, datasets, peft, trl | Apache-2.0 | `bilig/egitim/egit.py`; ağırlık depoya konmaz |
| Bilig penceresi, bilgi bankası, hesap aracı | bu depo (`bilig.py`, `bilig_bilgi.py`, `bilig/bilgi.json`) | GPL-3.0 (Mr. Anduv!) | Windows+A; hesap ve gün hesabını model değil araç yapar |
| Bilig alıntı izi (`alinti-izi.json`) | tr.wikisource.org: İstiklâl Marşı ve Nutuk 1., 19., 20. bölüm | Kamu malı | Metin dağıtılmaz; art arda sözcüklerin crc32 izi tutulur, modelin ezberden yazdığı alıntıyı yakalar |

Faz 0 denemesi (50 soru, x86 ve ARM): `belge/bilig/`, sonuçlar Projects "MrAnduvOS yerleşik yapay zekâ" belgesinde. Qwen3.5-4B tarih uydurduğu için elendi.

## macOS denkliği (30 Aralık 2026)
| Parça | Kaynak | Lisans | Nasıl kullanılıyor |
|---|---|---|---|
| Déjà Dup | Debian | GPL-3.0+ | kişisel dosya yedeği (Time Machine karşılığı), ISO'da |
| fprintd, libpam-fprintd | Debian | GPL-2.0+ | parmak iziyle giriş (okuyuculu makinelerde), ISO'da |
| Orca | Debian | LGPL-2.1+ | ekran okuyucu, ISO'da |
| GNOME Anahtarlık, seahorse | Debian | GPL-2.0+ | şifre kasası, ISO'da |
| LocalSend | Flathub org.localsend.localsend_app | MIT | AirDrop karşılığı, Uygulama Merkezi |
| NormCap | Flathub com.github.dynobo.normcap | GPL-3.0 | ekrandan yazı tanıma (Canlı Metin karşılığı), Uygulama Merkezi |

## ISO'daki öteki parçalar (31 Aralık 2026)
Lisanslar kurulu paketlerin kendi `copyright` dosyalarından okundu; paketin tam dökümü oradadır.

| Parça | Kaynak | Lisans | Nasıl kullanılıyor |
|---|---|---|---|
| Linux çekirdeği | Debian | GPL-2.0 | işletim sistemi çekirdeği |
| Donanım yazılımları: Intel, AMD, NVIDIA, Realtek, Atheros, MediaTek, Broadcom; işlemci mikrokodları | Debian `non-free-firmware` | **Kapalı kaynak**, üreticinin dağıtım izniyle | ekran kartı, Wi-Fi, ses ve işlemci için; Debian ayrı bölümde verir |
| Firefox ESR | Debian | MPL-2.0 ve ekleri | tarayıcı; değiştirilmemiş Debian paketi |
| LibreOffice (Writer, Calc, Impress) | Debian | MPL-2.0 ve ekleri | ofis |
| VLC, GStreamer eklentileri (libav, good, bad, ugly) | Debian | GPL-2.0+ / LGPL-2.1+ | görüntü ve ses |
| File Roller, GParted, GNOME Diskler, system-config-printer | Debian | GPL-2.0+ | arşiv, disk, yazıcı |
| PipeWire, WirePlumber | Debian | LGPL-2.1+ ve MIT / MIT | ses |
| Flatpak | Debian | LGPL-2.1+ | uygulama kurulumu |
| Poppler araçları, ffmpegthumbnailer | Debian | GPL-2.0 / GPL-3.0, GPL-2.0+ | önizleme |
| Hunspell Türkçe | Debian | GPL-2.0 / LGPL-2.1 | yazım denetimi |
| package-update-indicator, zram-tools | Debian | MIT, ISC | güncelleme bildirimi, sıkıştırılmış takas |
| Carlito, Caladea, Liberation 2, Noto, Noto Emoji | Debian | SIL OFL 1.1 (ekleri GPL / Apache-2.0) | yazı tipleri |
| Pardus araçları: kalıp yazıcı, USB biçimlendirici, açılış onarımı, yazı tipi yöneticisi, kablosuz nokta, telefon bağlama, ebeveyn denetimi, kalem, paket kurucu, bilgisayarım | Pardus deposu (depo.pardus.org.tr) | GPL-3.0+ (kurulu olanların `copyright` dosyası) | yerli araçlar; Pardus'un görünüm ve marka paketleri alınmaz |

## Dağıtım olarak lisans ve marka durumu (2 Ocak 2027)
Yol haritasının 7. maddesi. Bu bir durum dökümüdür, hukuk görüşü değildir.

| Konu | Bugünkü durum | Eksik |
|---|---|---|
| Kendi kodumuz | GPL-3.0, tamamı bu depoda; her sürüm kendi commit'inden derlenir | yok |
| Bağımsızlık | README'de yazılı: MrAnduvOS, Debian ve Linux Mint'ten bağımsız bir türevdir; adlar sahiplerinindir | aynı not sistemin içinde ve İngilizce olarak yok |
| `os-release` | `ID=mranduvos`, `ID_LIKE=debian`, bağlantılar bizim depoya gider | sürüm alanı kurulum gününde kalıyordu; güncelleme artık yeniliyor (#83, main'de). 130'da yok, sonraki sürümle gelir; kurulu bilgisayarda o zaman bakılacak |
| `dpkg` satıcısı | `mranduvos` satıcı dosyası (`Parent: Debian`) main'de (#83) | 130'da yok, sonraki sürümle gelir |
| Başkasının kaynak kodu | Debian ve Mint paketleri değiştirilmeden alınır; kaynakları kendi depolarında, eski Debian sürümleri snapshot.debian.org'da | ISO'nun paket listesi ve kaynak notu main'de hazır (#83); ilk kez 130'dan sonraki sürümle yayımlanacak, orada bakılacak |
| Kapalı parçalar | yalnız donanım yazılımları ISO'da; Claude, Chrome, Steam gibi uygulamalar sonradan sahibinin kaynağından iner | indirme sayfasında "kapalı donanım yazılımı içerir" notu yok |
| MrAnduvOS adı | kullanımda | tescil Emre'nin kararı |

**Sıradaki işler:** bağımsızlık notunu sistemin içine ve İngilizce olarak koymak, indirme sayfasına "kapalı donanım yazılımı içerir" notu.
