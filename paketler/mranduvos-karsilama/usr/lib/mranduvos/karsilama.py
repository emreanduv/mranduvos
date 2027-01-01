#!/usr/bin/python3
"""MrAnduvOS karşılama uygulaması.

Evren kuralları: ilk ekran her açılışta dil sorusudur; ana ekranda imza;
her ekrandan tek dokunuşla ana sayfa ve kapat; sekmeler konumunu korur.
"""
import json
import locale
import os
import shutil
import subprocess
import grp

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk  # noqa: E402

PAYLASIM = os.environ.get("MRANDUVOS_PAYLASIM", "/usr/share/mranduvos")
ARACLAR = os.environ.get("MRANDUVOS_ARACLAR", "/usr/lib/mranduvos")
AYAR_DIZIN = os.path.join(GLib.get_user_config_dir(), "mranduvos")
AYAR = os.path.join(AYAR_DIZIN, "karsilama.json")
OYUNLAR_ADRESI = "https://emreanduv.github.io/"
EIMZA_ADRESI = "https://kamusm.bilgem.tubitak.gov.tr/"
GORSEL_DIZIN = "/usr/share/backgrounds/mranduvos/"
MASAUSTU_ADI = "Cinnamon" if shutil.which("cinnamon") else "XFCE"
CANLI = os.path.isdir("/run/live/medium") or "boot=live" in open("/proc/cmdline").read()

METIN = {
    "tr": {
        "dil_baslik": "Dilini seç",
        "dil_alt": "Choose your language",
        "devam": "Devam",
        "ana": "Ana sayfa",
        "kapat": "Kapat",
        "sekme_basla": "Başla",
        "sekme_uygulama": "Uygulamalar",
        "uyg_baslik": "Uygulama Merkezi",
        "uyg_alt": "Seçilmiş, ücretsiz ve güvenilir uygulamalar. Kurulu olana tıkla açılsın; olmayana tıkla kurulsun.",
        "kur_tikla": "kurmak için tıkla",
        "studyo_kur": "Stüdyo paketini kur",
        "yayin_kur": "Yayın paketini kur",
        "turk_oyun": "Türk yapımı oyunlar",
        "turk_oyun_alt": "Steam'deki Türk stüdyolarının oyunları. Tıkla: Steam'de mağaza sayfası açılır; oyunlar ücretli, satın almak sana kalmış. Linux uyumu Steam ve ProtonDB (oyuncuların Linux raporları) bilgisine göre yazıldı.",
        "cm0102": "Championship Manager 01/02",
        "cm0102_alt": "Futbol menajerliği klasiği, yasal olarak ücretsiz. Tıkla: yoksa indirme sayfası açılır, indirince kurar; kuruluysa oynatır.",
        "yayin_kur_alt": "Canlı yayın ve oyun kaydı için: OBS Studio ve oyun yakalama eklentisi, GPU Screen Recorder, EasyEffects (mikrofon gürültü giderme), qpwgraph (ses yönlendirme), Discord ve AntiMicroX birlikte kurulur.",
        "bizim_baslik": "Mr. Anduv! oyunları",
        "bizim_alt": "MrAnduvOS'a özel hediye: hepsi tam sürüm, internetsiz ve her gün güncel.",
        "hepsini_kur": "Hepsini kur",
        "oyna_tikla": "kurulu · oynamak için tıkla",
        "studyo_kur_alt": "Oyun ve uygulama geliştirmek için: Blender, Godot (C# dahil), Unity Hub, Krita, Inkscape, GIMP, Audacity, Kdenlive, Android Studio, VS Code, GitHub Desktop, DBeaver, .NET, C/C++ araçları, Docker, Node.js ve Python araçları birlikte kurulur (10 GB'ı aşar; internet hızına göre 20-60 dk).",
        "gelistirici": "Oyun motorları",
        "unreal": "Unreal Engine",
        "unreal_alt": "Epic'in oyun motoru. Tıkla: Epic hesabınla giriş yapıp Linux zip'ini indirirsin, sonra yeniden tıklayınca MrAnduvOS açar, kurar ve menüye koyar; kuruluysa motoru başlatır (60 GB+ boş yer).",
        "unity": "Unity",
        "unity_alt": "Unity Hub: Unity hesabınla giriş yapıp istediğin Unity sürümünü tek tıkla kurarsın. Kurulu değilse Stüdyo paketiyle gelir.",
        "guvenlik": "Güvenlik (isteğe bağlı)",
        "guvenlik_kart": "Güvenlik paketi ve Kali araçları",
        "guvenlik_alt": "Siber güvenlik çalışanları ve öğrenciler için. Tıkla: nmap, Wireshark, sqlmap, hydra, John, hashcat, aircrack-ng ve sistem denetim araçları Debian'dan; Kali Linux'un araçları da ayrı bir kutuda kurulur (sisteme dokunmaz, birkaç GB). Kuruluysa Kali uçbirimini açar. Yalnız kendi sistemlerinde ya da izinli işlerde kullan.",
        "ac_tikla": "kurulu · açmak için tıkla",
        "sekme_claude": "Claude",
        "sekme_oyun": "Oyunlar",
        "sekme_sistem": "Sistem",
        "hos": "Hoş geldin",
        "hos_alt": "Bilgisayarın hazır. Aşağıdan istediğin yerden başla.",
        "kur": "MrAnduvOS'u bu bilgisayara kur",
        "kur_alt": "Kurulum programı açılır. Dil, saat dilimi ve kullanıcı sorulur; disk sıfırdan hazırlanır.",
        "bilig": "Bilig",
        "bilig_alt": "Yerleşik yardımcı, internetsiz · Windows+A",
        "bilig_kur_alt": "Yerleşik yardımcı · ilk açılışta sorar, ≈2,6 GB indirir",
        "guncelle": "Güncellemeler",
        "guncelle_alt": "Güvenlik ve sistem güncellemeleri",
        "yazilim": "Yazılım Yöneticisi",
        "yazilim_alt": "Binlerce ücretsiz uygulama",
        "surucu": "Sürücüler",
        "surucu_alt": "Ekran kartı ve kablosuz",
        "yedek": "Yedekleme",
        "yedek_alt": "Timeshift ile sistem anlık görüntüsü",
        "telefon": "Telefon",
        "telefon_alt": "Dosya, bildirim ve pano paylaşımı",
        "uzak": "Uzaktan erişim",
        "sorun": "Sorun raporu",
        "sorun_alt": "Bir şey ters giderse sistem kaydını tek dokunuşla topla; Belgeler'e kaydedilir",
        "uzak_alt": "Bu bilgisayara her yerden bağlan (yeniden başlasa da)",
        "uzak_kapat": "Uzaktan erişimi kapat",
        "uzak_uyari": "Sistem servisini durdurur. Bu bağlantı kesilebilir.",
        "uzak_acik": "Uzaktan erişim açık: RustDesk",
        "yazici": "Yazıcılar",
        "yazici_alt": "Ağdaki ve USB yazıcılar kendiliğinden bulunur",
        "gorunum": "Görünüm",
        "gorunum_alt": "Duvar kağıdı ve tema",
        "claude_baslik": "Claude bu bilgisayarda",
        "claude_alt": "Sohbet, Cowork ve Claude Code tek uygulamada. İnternete bağlanınca kendiliğinden kurulur.",
        "claude_kurulu": "Claude Desktop kurulu",
        "claude_yok": "Claude Desktop henüz kurulmadı",
        "sanal_var": "Donanım sanallaştırma açık (Cowork hazır)",
        "sanal_yok": "Donanım sanallaştırma kapalı: BIOS'ta VT-x / AMD-V (SVM) seçeneğini aç",
        "kvm_var": "Kullanıcı kvm grubunda",
        "kvm_yok": "Kullanıcı kvm grubunda değil (yeniden girişten sonra düzelir)",
        "claude_kur": "Claude'u şimdi kur",
        "claude_ac": "Claude'u aç",
        "oyun_baslik": "Oyun köşesi",
        "oyun_alt": "Yeni oyunlar, Windows oyunları ve eski klasikler; hepsi tek tıkla.",
        "oyun_kur_alt": "Steam, Heroic, Lutris, Bottles, RetroArch, DOSBox ve ScummVM birlikte kurulur (birkaç GB; internet hızına göre 10-30 dk).",
        "oyun_yeni": "Yeni oyunlar",
        "oyun_windows": "Windows oyunları ve programları (.exe)",
        "oyun_eski": "Eski oyunlar ve klasikler",
        "aciklama_steam": "Steam kütüphanen; Windows oyunları Proton ile",
        "aciklama_heroic": "Epic, GOG ve Amazon oyunların",
        "aciklama_lutris": "Battle.net, EA, Ubisoft ve diğerleri",
        "aciklama_protonup": "En yeni Proton sürümleri (zor oyunlar için)",
        "aciklama_bottles": ".exe oyun ve programları kendi kutusunda çalıştır",
        "aciklama_retroarch": "Atari, Sega, Nintendo, PlayStation klasikleri",
        "aciklama_dosbox": "DOS dönemi PC oyunları",
        "aciklama_scummvm": "Klasik macera oyunları",
        "oyun_kur": "Oyun paketini kur",
        "oyun_bizim": "Mr. Anduv! oyunları",
        "oyun_bizim_alt": "Tarayıcıda oyna, mağazalardan indir",
        "kurulu": "kurulu",
        "yok": "yok",
        "sistem_baslik": "Bu sistem hakkında",
        "soz": "“Hürriyet ve bağımsızlık benim karakterimdir.”",
        "soz_sahibi": "Mustafa Kemal Atatürk",
        "yerli_secenek": "Yerli seçenek",
        "ps_bagla": "PlayStation'ı bağla",
        "ps_bagla_alt": "PS4 ya da PS5'i bu bilgisayardan oyna (chiaki-ng). Tıkla: kurulu değilse kurulur, sonra adımlar gösterilir.",
        "ps_adimlar": "1. PlayStation'da: Ayarlar › Remote Play Bağlantı Ayarları › Remote Play'i etkinleştir.\n2. Aynı yerde \"Cihaz Ekle\"ye bas; ekranda 8 haneli kod çıkar.\n3. chiaki-ng açılınca konsolun adına tıkla. PSN hesap kimliğini almak için \"PSN ile giriş\" düğmesini kullan, sonra 8 haneli kodu yaz.\n4. Kolu USB kabloyla ya da Bluetooth'la bağla.\nİpucu: konsolu kabloyla modeme bağlarsan görüntü daha akıcı olur. Capture kart kullanıyorsan PS4'te Ayarlar › Sistem › HDCP'yi kapat.",
        "obs_sahne": "OBS'te \"Oyun yayını\" sahnesi hazır: oyun penceresi, kamera/capture kart ve mikrofon. YouTube'a bağlanıp \"Yayını başlat\"a basman yeterli.",
        "aile_baslik": "Türk Linux ailesi",
        "aile_alt": "Bu yolun öbür yolcuları. Hepsi açık kaynak.",
        "surum": "Sürüm",
        "taban": "Taban",
        "taban_deger": "Debian 13, LMDE çizgisi, " + MASAUSTU_ADI,
        "cekirdek": "Çekirdek",
        "acilis_goster": "Oturum açınca bu pencereyi göster",
        "dil_degistir": "Dili değiştir",
        "calisiyor": "Çalışıyor…",
        "bitti": "Tamamlandı.",
        "hata": "Bir sorun çıktı. Ayrıntı aşağıda.",
        "gunluk_kopyala": "Günlüğü kopyala",
        "sifre_yok": "Şifre penceresi kapatıldı ya da şifre tutmadı; hiçbir şey değişmedi. Tekrar deneyebilirsin.",
        "gunluk_dosya": "Günlük kaydedildi:",
        "kopyalandi": "Günlük panoya kopyalandı.",
        "canli": "Canlı oturumdasın: değişiklikler kurulumdan sonra kalıcı olur.",
        "kisisel": "Kişiselleştir",
        "kisisel_alt": "Masaüstü düzeni, tema, duvar kâğıdı, fare ve güncellemeler",
        "kisisel_baslik": "Bilgisayarını kendine göre ayarla",
        "kisisel_aciklama": "Hepsi sonradan buradan değiştirilebilir. İstemediğini atla, Devam'a bas.",
        "duzen": "Masaüstü düzeni",
        "duzen_win": "Windows gibi",
        "duzen_win_alt": "Altta panel, solda Başlat menüsü",
        "duzen_mac": "macOS gibi",
        "duzen_mac_alt": "Üstte ince çubuk, altta rıhtım",
        "duzen_uyari": "Paneli kendin değiştirdiysen o ayar yedeklenir, yenisi kurulur.",
        "duzen_cinnamon": "Cinnamon'da panel düzeni panelin sağ tık menüsünden ayarlanır.",
        "tema": "Tema",
        "tema_koyu": "Koyu",
        "tema_acik": "Açık",
        "gosteri": "Duvar kâğıtları dakikada bir değişsin",
        "tek_tik": "Dosya ve simgeleri tek tıkla aç",
        "fare_ayar": "Fare ve dokunmatik yüzey",
        "fare_alt": "Sol el, hız, kaydırma yönü",
        "guncelleme": "Güncellemeleri kendiliğinden kur (önerilen)",
        "guncelleme_sor_uyari": "Kapatırsan güvenlik güncellemeleri de beklemeye kalır; bildirim gelince kurmayı unutma.",
        "deneme": "Deneme sürümlerini al",
        "deneme_alt": "MrAnduvOS'un yeni sürümleri bu bilgisayara herkesten birkaç gün önce gelir; bozuk çıkabilirler. Kapatınca son kararlı sürüme dönülür.",
        "guc_ayar": "Ekran ve güç",
        "guc_alt": "Kararma, uyku ve kilit kapalı gelir; istersen aç",
        "eimza": "e-İmza",
        "eimza_alt": "Kart okuyucu altyapısını kurar, sonra sürücü sayfasını açar",
        "acil": "Acil durum: 112",
        "acil_alt": "Telefonuna HAYAT 112 Acil'i kur",
        "acil_metin": "Acil durumda 112'yi ara.\n\nTelefonuna İçişleri Bakanlığı'nın HAYAT 112 Acil uygulamasını kur: ambulans, itfaiye, polis, jandarma, AFAD ve KADES ihbarları tek yerde; konum, fotoğraf ve kısa video gönderebilirsin. App Store ve Google Play'de \"HAYAT 112 Acil\" diye ara.",
        "imza": "Bir Mr. Anduv! yapımıdır.",
    },
    "en": {
        "dil_baslik": "Choose your language",
        "dil_alt": "Dilini seç",
        "devam": "Continue",
        "ana": "Home",
        "kapat": "Close",
        "sekme_basla": "Start",
        "sekme_uygulama": "Apps",
        "uyg_baslik": "App Center",
        "uyg_alt": "Hand-picked, free and trusted apps. Click an installed one to open it, or another to install it.",
        "kur_tikla": "click to install",
        "studyo_kur": "Install the studio pack",
        "yayin_kur": "Install the streaming pack",
        "turk_oyun": "Games made in Türkiye",
        "turk_oyun_alt": "Games by Turkish studios on Steam. Click to open the Steam store page; the games are paid and buying is up to you. Linux support is noted from Steam and ProtonDB (players' Linux reports).",
        "cm0102": "Championship Manager 01/02",
        "cm0102_alt": "The football management classic, legally free. Click: opens the download page if needed, installs once downloaded, then plays.",
        "yayin_kur_alt": "For live streaming and game recording: installs OBS Studio with the game capture plugin, GPU Screen Recorder, EasyEffects (mic noise removal), qpwgraph (audio routing), Discord and AntiMicroX together.",
        "bizim_baslik": "Mr. Anduv! games",
        "bizim_alt": "A gift for MrAnduvOS: every one in full, offline and updated daily.",
        "hepsini_kur": "Install all",
        "oyna_tikla": "installed · click to play",
        "studyo_kur_alt": "For making games and apps: installs Blender, Godot (with C#), Unity Hub, Krita, Inkscape, GIMP, Audacity, Kdenlive, Android Studio, VS Code, GitHub Desktop, DBeaver, .NET, C/C++ tools, Docker, Node.js and Python tools together (over 10 GB; 20-60 min depending on your connection).",
        "gelistirici": "Game engines",
        "unreal": "Unreal Engine",
        "unreal_alt": "Epic's game engine. Click: sign in with your Epic account and download the Linux zip, click again and MrAnduvOS unpacks it, installs it and adds it to the menu; once installed it starts the engine (60 GB+ free space).",
        "unity": "Unity",
        "unity_alt": "Unity Hub: sign in with your Unity account and install any Unity version in one click. If missing, it comes with the studio pack.",
        "guvenlik": "Security (optional)",
        "guvenlik_kart": "Security pack and Kali tools",
        "guvenlik_alt": "For security professionals and students. Click: nmap, Wireshark, sqlmap, hydra, John, hashcat, aircrack-ng and system audit tools from Debian; Kali Linux's tools are installed in a separate box (does not touch the system, a few GB). Once installed it opens the Kali terminal. Use only on your own systems or with permission.",
        "ac_tikla": "installed · click to open",
        "sekme_claude": "Claude",
        "sekme_oyun": "Games",
        "sekme_sistem": "System",
        "hos": "Welcome",
        "hos_alt": "Your computer is ready. Start anywhere below.",
        "kur": "Install MrAnduvOS on this computer",
        "kur_alt": "Opens the installer. It asks language, time zone and user; the disk is prepared from scratch.",
        "bilig": "Bilig",
        "bilig_alt": "Built-in assistant, offline · Windows+A",
        "bilig_kur_alt": "Built-in assistant · asks first, downloads ≈2.6 GB",
        "guncelle": "Updates",
        "guncelle_alt": "Security and system updates",
        "yazilim": "Software Manager",
        "yazilim_alt": "Thousands of free apps",
        "surucu": "Drivers",
        "surucu_alt": "Graphics and wireless",
        "yedek": "Backup",
        "yedek_alt": "System snapshots with Timeshift",
        "telefon": "Phone",
        "telefon_alt": "Share files, notifications and clipboard",
        "uzak": "Remote access",
        "sorun": "Problem report",
        "sorun_alt": "If something goes wrong, gather the system log in one tap; saved to Documents",
        "uzak_alt": "Reach this computer from anywhere (even after a restart)",
        "uzak_kapat": "Turn off remote access",
        "uzak_uyari": "Stops the system service. This session may disconnect.",
        "uzak_acik": "Remote access is on: RustDesk",
        "yazici": "Printers",
        "yazici_alt": "Network and USB printers are found automatically",
        "gorunum": "Appearance",
        "gorunum_alt": "Wallpaper and theme",
        "claude_baslik": "Claude on this computer",
        "claude_alt": "Chat, Cowork and Claude Code in one app. Installs itself once you are online.",
        "claude_kurulu": "Claude Desktop is installed",
        "claude_yok": "Claude Desktop is not installed yet",
        "sanal_var": "Hardware virtualization is on (Cowork ready)",
        "sanal_yok": "Hardware virtualization is off: turn on VT-x / AMD-V (SVM) in the BIOS",
        "kvm_var": "User is in the kvm group",
        "kvm_yok": "User is not in the kvm group yet (fixed after signing in again)",
        "claude_kur": "Install Claude now",
        "claude_ac": "Open Claude",
        "oyun_baslik": "Games corner",
        "oyun_alt": "New games, Windows games and old classics; all in one click.",
        "oyun_kur_alt": "Installs Steam, Heroic, Lutris, Bottles, RetroArch, DOSBox and ScummVM together (a few GB; 10-30 min depending on your connection).",
        "oyun_yeni": "New games",
        "oyun_windows": "Windows games and programs (.exe)",
        "oyun_eski": "Old games and classics",
        "aciklama_steam": "Your Steam library; Windows games via Proton",
        "aciklama_heroic": "Your Epic, GOG and Amazon games",
        "aciklama_lutris": "Battle.net, EA, Ubisoft and more",
        "aciklama_protonup": "Latest Proton versions (for tricky games)",
        "aciklama_bottles": "Run .exe games and programs in their own box",
        "aciklama_retroarch": "Atari, Sega, Nintendo, PlayStation classics",
        "aciklama_dosbox": "DOS-era PC games",
        "aciklama_scummvm": "Classic adventure games",
        "oyun_kur": "Install the games pack",
        "oyun_bizim": "Mr. Anduv! games",
        "oyun_bizim_alt": "Play in the browser, download from the stores",
        "kurulu": "installed",
        "yok": "missing",
        "sistem_baslik": "About this system",
        "soz": "“Freedom and independence are my character.”",
        "soz_sahibi": "Mustafa Kemal Atatürk",
        "yerli_secenek": "Local alternative",
        "ps_bagla": "Connect your PlayStation",
        "ps_bagla_alt": "Play your PS4 or PS5 on this computer (chiaki-ng). Click: installs it if needed, then shows the steps.",
        "ps_adimlar": "1. On the PlayStation: Settings › Remote Play Connection Settings › enable Remote Play.\n2. In the same place press \"Add Device\"; an 8-digit code appears.\n3. In chiaki-ng click your console. Use \"PSN login\" to get your PSN account ID, then type the 8-digit code.\n4. Connect the controller by USB cable or Bluetooth.\nTip: a wired network connection for the console gives smoother video. With a capture card, turn HDCP off on the PS4 (Settings › System).",
        "obs_sahne": "OBS has a ready \"Game stream\" scene: game window, camera/capture card and microphone. Connect YouTube and press \"Start Streaming\".",
        "aile_baslik": "Turkish Linux family",
        "aile_alt": "Fellow travellers on this road. All open source.",
        "surum": "Version",
        "taban": "Base",
        "taban_deger": "Debian 13, LMDE line, " + MASAUSTU_ADI,
        "cekirdek": "Kernel",
        "acilis_goster": "Show this window when I sign in",
        "dil_degistir": "Change language",
        "calisiyor": "Working…",
        "bitti": "Done.",
        "hata": "Something went wrong. Details below.",
        "gunluk_kopyala": "Copy log",
        "sifre_yok": "The password window was closed or the password did not match; nothing changed. You can try again.",
        "gunluk_dosya": "Log saved:",
        "kopyalandi": "Log copied to clipboard.",
        "canli": "You are in the live session: changes stay only after installing.",
        "kisisel": "Personalize",
        "kisisel_alt": "Desktop layout, theme, wallpaper, mouse and updates",
        "kisisel_baslik": "Make this computer yours",
        "kisisel_aciklama": "You can change all of this here later. Skip what you don't need and press Continue.",
        "duzen": "Desktop layout",
        "duzen_win": "Like Windows",
        "duzen_win_alt": "Panel at the bottom, Start menu on the left",
        "duzen_mac": "Like macOS",
        "duzen_mac_alt": "Thin bar on top, dock at the bottom",
        "duzen_uyari": "If you changed the panel yourself, that setup is backed up first.",
        "duzen_cinnamon": "On Cinnamon, set the panel layout from the panel's right-click menu.",
        "tema": "Theme",
        "tema_koyu": "Dark",
        "tema_acik": "Light",
        "gosteri": "Change the wallpaper every minute",
        "tek_tik": "Open files and icons with a single click",
        "fare_ayar": "Mouse and touchpad",
        "fare_alt": "Left-handed, speed, scroll direction",
        "guncelleme": "Install updates automatically (recommended)",
        "guncelleme_sor_uyari": "If you turn this off, security updates wait too; install them when notified.",
        "deneme": "Get early releases",
        "deneme_alt": "New MrAnduvOS releases reach this computer a few days before everyone else; they may be broken. Turning this off returns you to the latest stable release.",
        "guc_ayar": "Screen and power",
        "guc_alt": "Dimming, sleep and lock are off; turn on what you like",
        "eimza": "e-Signature",
        "eimza_alt": "Sets up the smart card reader, then opens the driver page",
        "acil": "Emergency: 112",
        "acil_alt": "Install HAYAT 112 Acil on your phone",
        "acil_metin": "In an emergency, call 112.\n\nInstall the Ministry of Interior's HAYAT 112 Acil app on your phone: ambulance, fire, police, gendarmerie, AFAD and KADES reports in one place, with location, photo and short video. Search \"HAYAT 112 Acil\" on the App Store or Google Play.",
        "imza": "A Mr. Anduv! production.",
    },
}

CSS = b"""
window, .zemin { background-color: #0E1428; color: #E8ECF6; }
headerbar { background: #0E1428; border: none; box-shadow: none; min-height: 42px; }
headerbar button { background: #182241; color: #E8ECF6; border: 1px solid #2E3F72; border-radius: 8px; padding: 4px 12px; }
headerbar button:hover { background: #22305A; }
.baslik-bandi { background-image: url("@BASLIK@"); background-size: cover; background-position: center; min-height: 150px; border-bottom: 1px solid #2E3F72; }
.urun-adi { font-family: "Inter Display", "Inter", sans-serif; font-weight: 800; font-size: 30px; color: #FFFFFF; letter-spacing: 1px; text-shadow: 0 2px 12px rgba(227,10,23,0.45); }
.urun-alt { color: #AEB8D4; font-size: 13px; }
.sekmeler { background: #182241; border-bottom: 1px solid #2E3F72; }
.sekmeler button { background: transparent; border: none; border-radius: 0; color: #AEB8D4; padding: 10px 22px; font-weight: 600; box-shadow: none; border-bottom: 3px solid transparent; }
.sekmeler button:checked { color: #FFFFFF; border-bottom: 3px solid #E30A17; }
.sekmeler button:hover { color: #FFFFFF; background: #1B2649; }
.kart, .kart:focus, .kart:active { background-image: none; color: #E8ECF6; text-shadow: none; background-color: #182241; border: 1px solid #2E3F72; border-radius: 12px; padding: 16px; }
.kart:hover { background-image: none; background-color: #1B2649; border-color: #E30A17; box-shadow: 0 0 18px rgba(227,10,23,0.25); }
.kart-baslik { font-weight: 700; font-size: 15px; color: #FFFFFF; }
.kart-alt { color: #AEB8D4; font-size: 12px; }
.bolum { font-family: "Inter Display", "Inter", sans-serif; font-weight: 800; font-size: 22px; color: #FFFFFF; }
.aciklama { color: #C9D2E6; font-size: 13px; }
.birincil { background-image: none; background-color: #E30A17; color: #FFFFFF; border: none; border-radius: 10px; padding: 10px 20px; font-weight: 700; box-shadow: 0 4px 18px rgba(227,10,23,0.35); }
.birincil:hover { background-color: #F2202C; }
.ikincil { background-image: none; background-color: #22305A; color: #FFFFFF; border: 1px solid #2E3F72; border-radius: 10px; padding: 10px 20px; font-weight: 600; }
.ikincil:hover { background-color: #2A3A6A; }
.dil-dugme { background-image: none; background-color: #182241; color: #FFFFFF; border: 1px solid #2E3F72; border-radius: 14px; padding: 18px 40px; font-size: 18px; font-weight: 700; }
.dil-dugme:checked { border-color: #E30A17; background-color: #22305A; box-shadow: 0 0 22px rgba(227,10,23,0.35); }
.durum-iyi { color: #5FD38D; font-weight: 600; }
.durum-uyari { color: #FFB020; font-weight: 600; }
.imza { color: #8A96B8; font-size: 12px; }
.soz { color: #C9D2EA; font-size: 14px; font-style: italic; }
.soz-sahibi { color: #8A96B8; font-size: 11px; letter-spacing: 1px; }
.imza-yil { color: #FFCC00; font-weight: 800; font-size: 12px; letter-spacing: 2px; }
.gunluk { font-family: "JetBrains Mono", monospace; font-size: 11px; color: #C9D2E6; background: #0A0F1F; }
.gunluk text { background: #0A0F1F; }
.canli-uyari { background: #3A1420; color: #FFD7DB; border-radius: 8px; padding: 8px 12px; }
"""


def ayar_oku():
    try:
        with open(AYAR, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def ayar_yaz(veri):
    os.makedirs(AYAR_DIZIN, exist_ok=True)
    with open(AYAR, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False, indent=2)


def sistem_dili():
    for degisken in ("LC_ALL", "LC_MESSAGES", "LANG"):
        deger = os.environ.get(degisken, "")
        if deger and deger not in ("C", "POSIX", "C.UTF-8"):
            return "tr" if deger.lower().startswith("tr") else "en"
    dil = (locale.getlocale()[0] or "tr").lower()
    return "tr" if dil.startswith("tr") else "en"


def var_mi(komut):
    return shutil.which(komut) is not None


def flatpak_var_mi(uygulama):
    if not var_mi("flatpak"):
        return False
    r = subprocess.run(["flatpak", "info", uygulama], capture_output=True)
    return r.returncode == 0


def sanallastirma_acik():
    try:
        bayraklar = open("/proc/cpuinfo").read()
    except OSError:
        return False
    return (" vmx" in bayraklar or " svm" in bayraklar) and os.path.exists("/dev/kvm")


def kvm_grubunda():
    try:
        return grp.getgrnam("kvm").gr_gid in os.getgroups()
    except KeyError:
        return False


def surum():
    try:
        return open(os.path.join(PAYLASIM, "surum")).read().strip()
    except OSError:
        return "geliştirme"


def ayarlar_programi():
    return "xfce4-settings-manager" if var_mi("xfce4-settings-manager") else "cinnamon-settings"


TURK_LINUX = [
    ("Pardus", "https://pardus.org.tr/", "TÜBİTAK ULAKBİM, Debian tabanlı", "TÜBİTAK ULAKBİM, Debian based"),
    ("Pisi Linux", "https://pisilinux.org/", "Kendi paket sistemi (PiSi), KDE", "Its own package system (PiSi), KDE"),
    ("Türkmen Linux", "https://turkman.gitlab.io/", "Bağımsız; kendi paket sistemi (YMP)", "Independent; its own package system (YMP)"),
    ("Milis Linux", "https://milislinux.gitlab.io/", "Bağımsız, sıfırdan yapılmış", "Independent, built from scratch"),
]

OLU_BAGLANTI = "/var/lib/mranduvos/olu-baglantilar"


def olu_baglantilar():
    """Günlük denetimin (baglanti-denetimi) art arda iki gün açılmayan bulduğu web kartları."""
    try:
        with open(OLU_BAGLANTI, encoding="utf-8") as f:
            return {s.strip() for s in f if s.strip()}
    except OSError:
        return set()


def obs_sahnesi_kur():
    """OBS (Flathub) için hazır "Oyun yayını" sahne koleksiyonunu, kişinin kendi ayarı yoksa koyar."""
    kok = os.path.expanduser("~/.var/app/com.obsproject.Studio/config/obs-studio")
    sahne = os.path.join(kok, "basic", "scenes")
    hedef = os.path.join(sahne, "Oyun_yayini.json")
    if os.path.exists(hedef) or (os.path.isdir(sahne) and os.listdir(sahne)):
        return False
    try:
        os.makedirs(sahne, exist_ok=True)
        shutil.copyfile(os.path.join(PAYLASIM, "obs", "Oyun_yayini.json"), hedef)
        for ad in ("user.ini", "global.ini"):
            yol = os.path.join(kok, ad)
            if not os.path.exists(yol):
                with open(yol, "w", encoding="utf-8") as f:
                    f.write("[Basic]\nSceneCollection=Oyun yayını\nSceneCollectionFile=Oyun_yayini\n")
    except OSError:
        return False
    return True


def baslat(komut):
    try:
        subprocess.Popen(komut, start_new_session=True)
    except OSError:
        pass


class Karsilama(Gtk.Window):
    def __init__(self):
        super().__init__(title="MrAnduvOS")
        self.set_default_size(1000, 680)
        self.set_icon_name("mranduvos")
        self.set_position(Gtk.WindowPosition.CENTER)
        self.ayar = ayar_oku()
        self.dil = self.ayar.get("dil") or sistem_dili()
        self.sekme = self.ayar.get("sekme", "basla")
        self.calisan = None
        self.calisan_komut = None

        self._stil()
        self.ust = Gtk.HeaderBar(show_close_button=False)
        self.ust.set_title("MrAnduvOS")
        self.set_titlebar(self.ust)
        self.btn_ana = Gtk.Button()
        self.btn_ana.connect("clicked", lambda *_: self.ana_sayfa())
        self.btn_kapat = Gtk.Button()
        self.btn_kapat.connect("clicked", lambda *_: self.close())
        self.ust.pack_start(self.btn_ana)
        self.ust.pack_end(self.btn_kapat)

        self.kok = Gtk.Stack(transition_type=Gtk.StackTransitionType.CROSSFADE, transition_duration=220)
        self.add(self.kok)
        self.connect("destroy", self._kapanis)
        self.dil_ekrani()

    # --- görünüm ---
    def _stil(self):
        baslik = os.path.join(PAYLASIM, "karsilama", "baslik.png")
        css = CSS.replace(b"@BASLIK@", baslik.encode())
        saglayici = Gtk.CssProvider()
        saglayici.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), saglayici, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def m(self, anahtar):
        return METIN[self.dil][anahtar]

    def _temizle(self):
        for c in self.kok.get_children():
            self.kok.remove(c)

    def _imza(self):
        kutu = Gtk.Box(spacing=8, halign=Gtk.Align.CENTER, margin_top=10, margin_bottom=12)
        a = Gtk.Label(label=self.m("imza"))
        a.get_style_context().add_class("imza")
        b = Gtk.Label(label="·  1923")
        b.get_style_context().add_class("imza-yil")
        kutu.pack_start(a, False, False, 0)
        kutu.pack_start(b, False, False, 0)
        return kutu

    def _muhur(self, boyut):
        yol = os.path.join(PAYLASIM, "karsilama", "muhur.png")
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file_at_size(yol, boyut, boyut)
            return Gtk.Image.new_from_pixbuf(pb)
        except GLib.Error:
            return Gtk.Image.new_from_icon_name("mranduvos", Gtk.IconSize.DIALOG)

    # --- 1. ekran: dil ---
    def dil_ekrani(self):
        self._temizle()
        self.btn_ana.set_label("⌂")
        self.btn_kapat.set_label("✕")
        kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=18, valign=Gtk.Align.CENTER)
        kutu.get_style_context().add_class("zemin")
        kutu.pack_start(self._muhur(132), False, False, 0)
        b1 = Gtk.Label(label=METIN["tr"]["dil_baslik"])
        b1.get_style_context().add_class("bolum")
        b2 = Gtk.Label(label=METIN["en"]["dil_baslik"])
        b2.get_style_context().add_class("aciklama")
        kutu.pack_start(b1, False, False, 0)
        kutu.pack_start(b2, False, False, 0)
        satir = Gtk.Box(spacing=16, halign=Gtk.Align.CENTER, margin_top=10)
        tr = Gtk.RadioButton.new_with_label(None, "Türkçe")
        en = Gtk.RadioButton.new_with_label_from_widget(tr, "English")
        for d, b in (("tr", tr), ("en", en)):
            b.set_mode(False)
            b.get_style_context().add_class("dil-dugme")
            b.connect("toggled", self._dil_secildi, d)
            satir.pack_start(b, False, False, 0)
        (tr if self.dil == "tr" else en).set_active(True)
        kutu.pack_start(satir, False, False, 0)
        self.btn_devam = Gtk.Button(label=self.m("devam"), halign=Gtk.Align.CENTER, margin_top=14)
        self.btn_devam.get_style_context().add_class("birincil")
        self.btn_devam.connect("clicked", lambda *_: self._dil_sonrasi())
        kutu.pack_start(self.btn_devam, False, False, 0)
        dis = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        dis.pack_start(kutu, True, True, 0)
        dis.pack_end(self._imza(), False, False, 0)
        self.kok.add_named(dis, "dil")
        self.show_all()
        self.btn_devam.grab_focus()

    def _dil_secildi(self, dugme, dil):
        if dugme.get_active():
            self.dil = dil
            self.ayar["dil"] = dil
            ayar_yaz(self.ayar)
            if hasattr(self, "btn_devam"):
                self.btn_devam.set_label(self.m("devam"))

    # --- ilk açılışta dilden sonra bir kez: kişiselleştir ---
    def _dil_sonrasi(self):
        if self.ayar.get("kisisel_goruldu"):
            return self.ana_sayfa()
        self.ayar["kisisel_goruldu"] = True
        ayar_yaz(self.ayar)
        self.kisisel_ekrani()

    def _acil(self):
        d = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.INFO,
                              buttons=Gtk.ButtonsType.OK, text=self.m("acil"))
        d.format_secondary_text(self.m("acil_metin"))
        d.run()
        d.destroy()

    @staticmethod
    def _komut(komut):
        """Ayar komutu; program yoksa ya da takılırsa boş döner, karşılama donmaz."""
        try:
            r = subprocess.run(komut, capture_output=True, text=True, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            return ""
        return r.stdout.strip() if r.returncode == 0 else ""

    def _xfconf(self, kanal, ozellik, tur, deger):
        self._komut(["xfconf-query", "-c", kanal, "-p", ozellik, "-n", "-t", tur, "-s", deger])

    def _xfconf_oku(self, kanal, ozellik):
        return self._komut(["xfconf-query", "-c", kanal, "-p", ozellik])

    def _gset(self, sema, anahtar, deger):
        self._komut(["gsettings", "set", sema, anahtar, deger])

    def _gget(self, sema, anahtar):
        return self._komut(["gsettings", "get", sema, anahtar])

    def _koyu_mu(self):
        if MASAUSTU_ADI == "XFCE":
            return "Dark" in self._xfconf_oku("xsettings", "/Net/ThemeName") or not self._xfconf_oku("xsettings", "/Net/ThemeName")
        return "Dark" in self._gget("org.cinnamon.desktop.interface", "gtk-theme")

    def _tema(self, koyu):
        gtk, ikon = ("Mint-Y-Dark-Red", "MrAnduvOS-Dark") if koyu else ("Mint-Y-Red", "MrAnduvOS")
        if MASAUSTU_ADI == "XFCE":
            self._xfconf("xsettings", "/Net/ThemeName", "string", gtk)
            self._xfconf("xsettings", "/Net/IconThemeName", "string", ikon)
            self._xfconf("xfwm4", "/general/theme", "string", gtk)
            self._xfconf("xfce4-panel", "/panels/dark-mode", "bool", "true" if koyu else "false")
        else:
            self._gset("org.cinnamon.desktop.interface", "gtk-theme", gtk)
            self._gset("org.cinnamon.desktop.interface", "icon-theme", ikon)
            self._gset("org.cinnamon.desktop.wm.preferences", "theme", gtk)
            self._gset("org.cinnamon.theme", "name", gtk)

    def _arkaplan_ozellikleri(self, ek):
        return [o for o in self._komut(["xfconf-query", "-c", "xfce4-desktop", "-l"]).split() if o.endswith(ek)]

    def _gosteri_acik(self):
        if MASAUSTU_ADI == "XFCE":
            return any(self._xfconf_oku("xfce4-desktop", o) == "true"
                       for o in self._arkaplan_ozellikleri("/backdrop-cycle-enable"))
        return self._gget("org.cinnamon.desktop.background.slideshow", "slideshow-enabled") == "true"

    def _gosteri(self, acik):
        if MASAUSTU_ADI == "XFCE":
            for o in self._arkaplan_ozellikleri("/last-image"):
                kok = o[:-len("/last-image")]
                if acik and not self._xfconf_oku("xfce4-desktop", o).startswith(GORSEL_DIZIN):
                    self._xfconf("xfce4-desktop", o, "string", GORSEL_DIZIN + "gece-ufku.png")
                self._xfconf("xfce4-desktop", kok + "/backdrop-cycle-enable", "bool", "true" if acik else "false")
                if acik:
                    self._xfconf("xfce4-desktop", kok + "/backdrop-cycle-period", "int", "1")
                    self._xfconf("xfce4-desktop", kok + "/backdrop-cycle-timer", "uint", "1")
                    self._xfconf("xfce4-desktop", kok + "/backdrop-cycle-random-order", "bool", "false")
        else:
            self._gset("org.cinnamon.desktop.background.slideshow", "slideshow-enabled", "true" if acik else "false")

    def _tek_tik_acik(self):
        if MASAUSTU_ADI == "XFCE":
            return self._xfconf_oku("thunar", "/misc-single-click") == "true"
        return self._gget("org.nemo.preferences", "click-policy") == "'single'"

    def _tek_tik(self, acik):
        if MASAUSTU_ADI == "XFCE":
            self._xfconf("thunar", "/misc-single-click", "bool", "true" if acik else "false")
            self._xfconf("xfce4-desktop", "/desktop-icons/single-click", "bool", "true" if acik else "false")
        else:
            self._gset("org.nemo.preferences", "click-policy", "single" if acik else "double")

    def _anahtar_satiri(self, kutu, metin, acik, degisti, alt=None):
        satir = Gtk.Box(spacing=12)
        a = Gtk.Switch(active=acik, valign=Gtk.Align.CENTER)
        a.connect("notify::active", lambda w, _: degisti(w.get_active()))
        satir.pack_start(a, False, False, 0)
        y = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        y.pack_start(Gtk.Label(label=metin, xalign=0, wrap=True), False, False, 0)
        if alt:
            l = Gtk.Label(label=alt, xalign=0, wrap=True)
            l.get_style_context().add_class("kart-alt")
            y.pack_start(l, False, False, 0)
        satir.pack_start(y, True, True, 0)
        kutu.pack_start(satir, False, False, 0)
        return a

    def _deneme_acik(self):
        return self._komut([f"{ARACLAR}/kanal", "durum"]) == "deneme"

    def _deneme(self, acik):
        # Anahtar gerçek duruma uyar: şifre verilmezse ya da başka bir iş sürüyorsa eski yerine döner
        if acik == self._deneme_acik():
            return
        def duzelt():
            self.deneme_anahtari.set_active(self._deneme_acik())
        if self.calisan:
            duzelt()
            return
        self.calistir(["pkexec", f"{ARACLAR}/kanal", "deneme" if acik else "kararli"], olmazsa=duzelt)

    def _guncelleme(self, acik):
        self.ayar["guncelleme_sor"] = not acik
        ayar_yaz(self.ayar)
        self.calistir(["pkexec", f"{ARACLAR}/guncelleme-ayar", "otomatik" if acik else "sor"])

    def kisisel_ekrani(self):
        self._temizle()
        self.btn_ana.set_label("⌂  " + self.m("ana"))
        self.btn_kapat.set_label(self.m("kapat") + "  ✕")
        kutu = self._sayfa(self.m("kisisel_baslik"), self.m("kisisel_aciklama"))
        # Masaüstü düzeni
        b = Gtk.Label(label=self.m("duzen"), xalign=0, margin_top=6)
        b.get_style_context().add_class("kart-baslik")
        kutu.pack_start(b, False, False, 0)
        if MASAUSTU_ADI == "XFCE":
            kutu.pack_start(self._izgara([
                self._kart("computer", self.m("duzen_win"), self.m("duzen_win_alt"),
                           lambda: self.calistir([f"{ARACLAR}/masaustu-duzen", "windows"])),
                self._kart("preferences-desktop", self.m("duzen_mac"), self.m("duzen_mac_alt"),
                           lambda: self.calistir([f"{ARACLAR}/masaustu-duzen", "macos"])),
            ]), False, False, 0)
            u = Gtk.Label(label=self.m("duzen_uyari"), xalign=0, wrap=True)
        else:
            u = Gtk.Label(label=self.m("duzen_cinnamon"), xalign=0, wrap=True)
        u.get_style_context().add_class("kart-alt")
        kutu.pack_start(u, False, False, 0)
        # Tema
        b = Gtk.Label(label=self.m("tema"), xalign=0, margin_top=10)
        b.get_style_context().add_class("kart-baslik")
        kutu.pack_start(b, False, False, 0)
        satir = Gtk.Box(spacing=12)
        koyu = Gtk.RadioButton.new_with_label(None, self.m("tema_koyu"))
        acik = Gtk.RadioButton.new_with_label_from_widget(koyu, self.m("tema_acik"))
        (koyu if self._koyu_mu() else acik).set_active(True)
        for dugme, k in ((koyu, True), (acik, False)):
            dugme.set_mode(False)
            dugme.get_style_context().add_class("dil-dugme")
            dugme.connect("toggled", lambda w, k=k: w.get_active() and self._tema(k))
            satir.pack_start(dugme, False, False, 0)
        kutu.pack_start(satir, False, False, 0)
        # Anahtarlar
        ayarlar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin_top=10)
        self._anahtar_satiri(ayarlar, self.m("gosteri"), self._gosteri_acik(), self._gosteri)
        self._anahtar_satiri(ayarlar, self.m("tek_tik"), self._tek_tik_acik(), self._tek_tik)
        self._anahtar_satiri(ayarlar, self.m("guncelleme"),
                             not os.path.exists("/etc/mranduvos/guncelleme-sor"), self._guncelleme,
                             self.m("guncelleme_sor_uyari"))
        self.deneme_anahtari = self._anahtar_satiri(ayarlar, self.m("deneme"), self._deneme_acik(), self._deneme,
                                                    self.m("deneme_alt"))
        kutu.pack_start(ayarlar, False, False, 0)
        kutu.pack_start(self._izgara([
            self._kart("input-mouse", self.m("fare_ayar"), self.m("fare_alt"),
                       lambda: baslat(["xfce4-mouse-settings"] if var_mi("xfce4-mouse-settings") else ["cinnamon-settings", "mouse"])),
            self._kart("preferences-system-power", self.m("guc_ayar"), self.m("guc_alt"),
                       lambda: baslat(["xfce4-power-manager-settings"] if var_mi("xfce4-power-manager-settings") else ["cinnamon-settings", "power"])),
        ]), False, False, 6)
        devam = Gtk.Button(label=self.m("devam"), halign=Gtk.Align.START, margin_top=8)
        devam.get_style_context().add_class("birincil")
        devam.connect("clicked", lambda *_: self.ana_sayfa())
        kutu.pack_start(devam, False, False, 0)
        # günlük (düzen ve güncelleme işleri burada görünür)
        self.durum = Gtk.Label(xalign=0)
        self.gunluk_tampon = Gtk.TextBuffer()
        gunluk = Gtk.TextView(buffer=self.gunluk_tampon, editable=False, monospace=True, wrap_mode=Gtk.WrapMode.CHAR)
        gunluk.get_style_context().add_class("gunluk")
        self.gunluk_kaydirma = Gtk.ScrolledWindow(min_content_height=90)
        self.gunluk_kaydirma.add(gunluk)
        self.gunluk_kutu = Gtk.Revealer()
        ic = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        ic.pack_start(self.durum, False, False, 0)
        ic.pack_start(self.gunluk_kaydirma, False, False, 0)
        self.gunluk_kutu.add(ic)
        kutu.pack_start(self.gunluk_kutu, False, False, 0)
        kaydirma = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        kaydirma.add(kutu)
        dis = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        dis.pack_start(kaydirma, True, True, 0)
        dis.pack_end(self._imza(), False, False, 0)
        self.kok.add_named(dis, "kisisel")
        self.show_all()

    # --- 2. ekran: ana sayfa ve sekmeler ---
    def ana_sayfa(self):
        self._temizle()
        self.btn_ana.set_label("⌂  " + self.m("ana"))
        self.btn_kapat.set_label(self.m("kapat") + "  ✕")
        govde = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)

        bant = Gtk.Box(spacing=18, margin_start=28)
        bant.get_style_context().add_class("baslik-bandi")
        bant.pack_start(self._muhur(96), False, False, 0)
        yazi = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, valign=Gtk.Align.CENTER, spacing=2)
        ad = Gtk.Label(label="MrAnduvOS", xalign=0)
        ad.get_style_context().add_class("urun-adi")
        alt = Gtk.Label(label=f"{self.m('hos')}  ·  {surum()}", xalign=0)
        alt.get_style_context().add_class("urun-alt")
        yazi.pack_start(ad, False, False, 0)
        yazi.pack_start(alt, False, False, 0)
        bant.pack_start(yazi, False, False, 0)
        govde.pack_start(bant, False, False, 0)

        self.sayfalar = Gtk.Stack(transition_type=Gtk.StackTransitionType.SLIDE_LEFT_RIGHT, transition_duration=200)
        sekmeler = Gtk.StackSwitcher(stack=self.sayfalar, halign=Gtk.Align.FILL)
        sekmeler.get_style_context().add_class("sekmeler")
        govde.pack_start(sekmeler, False, False, 0)

        for ad_, baslik, yapici in (
            ("basla", "sekme_basla", self.sayfa_basla),
            ("uygulamalar", "sekme_uygulama", self.sayfa_uygulamalar),
            ("claude", "sekme_claude", self.sayfa_claude),
            ("oyun", "sekme_oyun", self.sayfa_oyun),
            ("sistem", "sekme_sistem", self.sayfa_sistem),
        ):
            kaydirma = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
            kaydirma.add(yapici())
            self.sayfalar.add_titled(kaydirma, ad_, self.m(baslik))
        govde.pack_start(self.sayfalar, True, True, 0)

        # Çalışan işlerin günlüğü
        self.durum = Gtk.Label(xalign=0, margin_start=24)
        self.gunluk_tampon = Gtk.TextBuffer()
        gunluk = Gtk.TextView(buffer=self.gunluk_tampon, editable=False, monospace=True, wrap_mode=Gtk.WrapMode.CHAR)
        gunluk.get_style_context().add_class("gunluk")
        self.gunluk_kaydirma = Gtk.ScrolledWindow(min_content_height=120, margin_start=24, margin_end=24)
        self.gunluk_kaydirma.add(gunluk)
        self.gunluk_kutu = Gtk.Revealer()
        ic = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        ust = Gtk.Box(spacing=8)
        ust.pack_start(self.durum, True, True, 0)
        kopya = Gtk.Button(label=self.m("gunluk_kopyala"), margin_end=24)
        kopya.connect("clicked", lambda *_: self._gunluk_kopyala())
        ust.pack_end(kopya, False, False, 0)
        ic.pack_start(ust, False, False, 0)
        ic.pack_start(self.gunluk_kaydirma, False, False, 0)
        self.gunluk_kutu.add(ic)
        govde.pack_start(self.gunluk_kutu, False, False, 0)
        govde.pack_end(self._imza(), False, False, 0)

        self.kok.add_named(govde, "ana")
        self.show_all()
        self.sayfalar.set_visible_child_name(self.sekme)
        self.sayfalar.connect("notify::visible-child-name", self._sekme_degisti)

    def _sekme_degisti(self, stack, _):
        self.sekme = stack.get_visible_child_name()
        self.ayar["sekme"] = self.sekme
        ayar_yaz(self.ayar)

    def _sayfa(self, baslik, aciklama=None):
        kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12, margin=28)
        b = Gtk.Label(label=baslik, xalign=0)
        b.get_style_context().add_class("bolum")
        kutu.pack_start(b, False, False, 0)
        if aciklama:
            a = Gtk.Label(label=aciklama, xalign=0, wrap=True)
            a.get_style_context().add_class("aciklama")
            kutu.pack_start(a, False, False, 0)
        return kutu

    def _kart(self, simge, baslik, alt, eylem):
        dugme = Gtk.Button(relief=Gtk.ReliefStyle.NONE)
        dugme.get_style_context().add_class("kart")
        satir = Gtk.Box(spacing=14)
        satir.pack_start(Gtk.Image.new_from_icon_name(simge, Gtk.IconSize.DND), False, False, 0)
        y = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        b = Gtk.Label(label=baslik, xalign=0)
        b.get_style_context().add_class("kart-baslik")
        a = Gtk.Label(label=alt, xalign=0, wrap=True)
        a.get_style_context().add_class("kart-alt")
        y.pack_start(b, False, False, 0)
        y.pack_start(a, False, False, 0)
        satir.pack_start(y, True, True, 0)
        dugme.add(satir)
        dugme.connect("clicked", lambda *_: eylem())
        return dugme

    def _izgara(self, kartlar):
        izgara = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=3,
                             min_children_per_line=2, column_spacing=12, row_spacing=12, homogeneous=True)
        for k in kartlar:
            izgara.add(k)
        return izgara

    def sayfa_basla(self):
        kutu = self._sayfa(self.m("hos"), self.m("hos_alt"))
        if CANLI:
            uyari = Gtk.Label(label=self.m("canli"), xalign=0)
            uyari.get_style_context().add_class("canli-uyari")
            kutu.pack_start(uyari, False, False, 0)
            kur = Gtk.Button(label=self.m("kur"), halign=Gtk.Align.START)
            kur.get_style_context().add_class("birincil")
            kur.connect("clicked", lambda *_: self._kurulum())
            kutu.pack_start(kur, False, False, 0)
            not_ = Gtk.Label(label=self.m("kur_alt"), xalign=0, wrap=True)
            not_.get_style_context().add_class("kart-alt")
            kutu.pack_start(not_, False, False, 0)
        kartlar = [
            self._kart("mranduvos-bilig", self.m("bilig"),
                       self.m("bilig_alt" if os.path.exists("/var/lib/mranduvos/bilig/kurulu.json") else "bilig_kur_alt"), lambda: baslat(["mranduvos-bilig"])),
            self._kart("system-software-update", self.m("guncelle"), self.m("guncelle_alt"),
                       lambda: self.calistir(["pkexec", f"{ARACLAR}/guncelle"])),
            self._kart("system-software-install", self.m("yazilim"), self.m("yazilim_alt"),
                       lambda: baslat(["mintinstall"] if var_mi("mintinstall") else [ayarlar_programi()])),
            self._kart("video-display", self.m("surucu"), self.m("surucu_alt"),
                       lambda: self.calistir(["pkexec", f"{ARACLAR}/surucu-kur"])),
            self._kart("document-save", self.m("yedek"), self.m("yedek_alt"), lambda: baslat(["timeshift-launcher"])),
            self._kart("phone", self.m("telefon"), self.m("telefon_alt"),
                       lambda: baslat(["kdeconnect-app"]) if var_mi("kdeconnect-app")
                       else self.calistir(["pkexec", f"{ARACLAR}/telefon-kur"])),
            self._kart("preferences-desktop-remote-desktop",
                       self.m("uzak"), self.m("uzak_acik") if os.path.exists("/etc/mranduvos/uzak-erisim") else self.m("uzak_alt"),
                       lambda: baslat(["rustdesk"]) if os.path.exists("/etc/mranduvos/uzak-erisim") and var_mi("rustdesk")
                       else self.calistir(["pkexec", f"{ARACLAR}/uzak-erisim", "ac"])),
            self._kart("printer", self.m("yazici"), self.m("yazici_alt"), lambda: baslat(["system-config-printer"])),
            self._kart("dialog-information", self.m("sorun"), self.m("sorun_alt"),
                       lambda: self.calistir(["pkexec", f"{ARACLAR}/sorun-raporu"])),
            self._kart("preferences-desktop", self.m("kisisel"), self.m("kisisel_alt"), lambda: self.kisisel_ekrani()),
            self._kart("dialog-password", self.m("eimza"), self.m("eimza_alt"),
                       lambda: self.calistir(["pkexec", f"{ARACLAR}/e-imza-kur"],
                                             lambda ok: baslat(["xdg-open", EIMZA_ADRESI]))),
            self._kart("dialog-warning", self.m("acil"), self.m("acil_alt"), lambda: self._acil()),
            self._kart("preferences-desktop-wallpaper", self.m("gorunum"), self.m("gorunum_alt"),
                       lambda: baslat(["xfdesktop-settings"] if var_mi("xfdesktop-settings") else ["cinnamon-settings", "backgrounds"])),
        ]
        if os.path.exists("/etc/mranduvos/uzak-erisim"):
            kartlar.append(self._kart("network-offline", self.m("uzak_kapat"), self.m("uzak_uyari"),
                                     lambda: self.calistir(["pkexec", f"{ARACLAR}/uzak-erisim", "kapat"])))
        kutu.pack_start(self._izgara(kartlar), False, False, 6)
        return kutu

    def _katalog(self):
        try:
            with open(os.path.join(PAYLASIM, "uygulamalar.json"), encoding="utf-8") as f:
                return json.load(f)["kategoriler"]
        except (OSError, ValueError, KeyError):
            return []

    def _kurulu_mu(self, u):
        if u["tur"] == "flatpak":
            return flatpak_var_mi(u["kimlik"])
        if u["tur"] == "menu":
            return True
        if u["tur"] in ("apt", "deb"):
            r = subprocess.run(["dpkg-query", "-W", "-f=${Status}", u["kimlik"]], capture_output=True, text=True)
            return "install ok installed" in r.stdout
        if u["tur"] == "depo":
            return os.path.exists(f"/usr/share/applications/mranduvos-{u['kimlik']}.desktop")
        return os.path.exists(self._web_dosya(u))

    def _web_dosya(self, u):
        return os.path.join(GLib.get_user_data_dir(), "applications", f"mranduvos-web-{u['kimlik']}.desktop")

    def _web_kur(self, u):
        komut = f"mranduvos-web-ac {u['url']}"
        yol = self._web_dosya(u)
        os.makedirs(os.path.dirname(yol), exist_ok=True)
        with open(yol, "w", encoding="utf-8") as f:
            f.write(f"[Desktop Entry]\nType=Application\nName={u['ad']}\nExec={komut}\nIcon=web-browser\n"
                    f"Categories=Network;\nComment={u.get(self.dil, '')}\n")
        baslat(["mranduvos-web-ac", u["url"]])
        self._sekmeyi_yenile("uygulamalar")

    def _uygulama_tikla(self, u, kurulu):
        if u["tur"] == "web":
            return self._web_kur(u)
        if u["tur"] == "menu":
            return baslat(["gtk-launch", u["kimlik"]])
        if kurulu and u.get("calistir") and var_mi(u["calistir"]):
            return baslat([u["calistir"]])
        if kurulu:
            if u["tur"] == "flatpak":
                return baslat(["flatpak", "run", u["kimlik"]])
            ad = f"mranduvos-{u['kimlik']}" if u["tur"] == "depo" else u["kimlik"]
            return baslat(["gtk-launch", ad]) if var_mi("gtk-launch") else None
        self.calistir(["pkexec", f"{ARACLAR}/uygulama-kur", u["kimlik"]],
                      lambda ok: self._sekmeyi_yenile("uygulamalar"))

    OYUN_KOK = "/opt/mranduvos/oyunlar"

    def _bizimkiler(self, tur=None):
        try:
            guncel = "/var/lib/mranduvos/oyunlar.json"
            yol = guncel if os.path.isfile(guncel) else os.path.join(PAYLASIM, "oyunlar.json")
            with open(yol, encoding="utf-8") as f:
                liste = json.load(f)["oyunlar"]
        except (OSError, ValueError, KeyError):
            return []
        return [o for o in liste if tur is None or o["tur"] == tur]

    def _bizim_kurulu(self, anahtar):
        return os.path.isfile(os.path.join(self.OYUN_KOK, anahtar, "index.html"))

    def _bizim_tikla(self, anahtar, sekme):
        if self._bizim_kurulu(anahtar):
            return baslat(["mranduvos-oyun", anahtar])
        self.calistir(["pkexec", f"{ARACLAR}/oyun-kur", anahtar], lambda ok: self._sekmeyi_yenile(sekme))

    def _bizim_bolum(self, kutu, tur, sekme, hepsi_dugmesi):
        liste = self._bizimkiler(tur)
        if not liste:
            return
        b = Gtk.Label(label=self.m("bizim_baslik") if tur == "oyun" else "Mr. Anduv!", xalign=0, margin_top=6)
        b.get_style_context().add_class("kart-baslik")
        kutu.pack_start(b, False, False, 0)
        if tur == "oyun":
            a = Gtk.Label(label=self.m("bizim_alt"), xalign=0, wrap=True)
            a.get_style_context().add_class("kart-alt")
            kutu.pack_start(a, False, False, 0)
        if hepsi_dugmesi and not all(self._bizim_kurulu(o["anahtar"]) for o in liste):
            d = Gtk.Button(label=self.m("hepsini_kur"), halign=Gtk.Align.START)
            d.get_style_context().add_class("birincil")
            d.connect("clicked", lambda *_: self.calistir(["pkexec", f"{ARACLAR}/oyun-kur", "--hepsi"],
                                                          lambda ok: self._sekmeyi_yenile(sekme)))
            kutu.pack_start(d, False, False, 0)
        kartlar = []
        for o in liste:
            var = self._bizim_kurulu(o["anahtar"])
            alt = o.get(self.dil, o["tr"]) + "  ·  " + (self.m("oyna_tikla" if tur == "oyun" else "ac_tikla") if var else self.m("kur_tikla"))
            kartlar.append(self._kart("applications-games" if tur == "oyun" else "applications-office", o["ad"], alt,
                                      lambda k=o["anahtar"]: self._bizim_tikla(k, sekme)))
        kutu.pack_start(self._izgara(kartlar), False, False, 0)

    STUDYO = ("org.blender.Blender", "org.godotengine.Godot", "org.kde.krita", "com.google.AndroidStudio")

    def _unity_tikla(self):
        if shutil.which("unityhub"):
            subprocess.Popen(["unityhub"], start_new_session=True)
        elif flatpak_var_mi("com.unity.UnityHub"):
            subprocess.Popen(["flatpak", "run", "com.unity.UnityHub"], start_new_session=True)
        else:
            self.calistir(["pkexec", f"{ARACLAR}/studyo-paketi"], lambda ok: self._sekmeyi_yenile("uygulamalar"))

    def _guvenlik_tikla(self):
        kisayol = os.path.expanduser("~/.local/share/applications/mranduvos-kali.desktop")
        if os.path.exists(kisayol) and shutil.which("distrobox") and shutil.which("nmap"):
            subprocess.Popen(["x-terminal-emulator", "-e", "distrobox", "enter", "kali"], start_new_session=True)
        else:
            self.calistir(["pkexec", f"{ARACLAR}/guvenlik-paketi"], lambda ok: self._sekmeyi_yenile("uygulamalar"))

    def sayfa_uygulamalar(self):
        kutu = self._sayfa(self.m("uyg_baslik"), self.m("uyg_alt"))
        if not all(flatpak_var_mi(k) for k in self.STUDYO):
            kur = Gtk.Button(label=self.m("studyo_kur"), halign=Gtk.Align.START)
            kur.get_style_context().add_class("birincil")
            kur.connect("clicked", lambda *_: self.calistir(["pkexec", f"{ARACLAR}/studyo-paketi"],
                                                            lambda ok: self._sekmeyi_yenile("uygulamalar")))
            kutu.pack_start(kur, False, False, 0)
            not_ = Gtk.Label(label=self.m("studyo_kur_alt"), xalign=0, wrap=True)
            not_.get_style_context().add_class("kart-alt")
            kutu.pack_start(not_, False, False, 0)
        b = Gtk.Label(label=self.m("gelistirici"), xalign=0, margin_top=10)
        b.get_style_context().add_class("kart-baslik")
        kutu.pack_start(b, False, False, 0)
        kutu.pack_start(self._izgara([
            self._kart("applications-development", self.m("unreal"), self.m("unreal_alt"),
                       lambda: self.calistir([f"{ARACLAR}/unreal-kur"])),
            self._kart("applications-development", self.m("unity"), self.m("unity_alt"), self._unity_tikla),
        ]), False, False, 0)
        g = Gtk.Label(label=self.m("guvenlik"), xalign=0, margin_top=10)
        g.get_style_context().add_class("kart-baslik")
        kutu.pack_start(g, False, False, 0)
        kutu.pack_start(self._izgara([
            self._kart("security-high", self.m("guvenlik_kart"), self.m("guvenlik_alt"), self._guvenlik_tikla),
        ]), False, False, 0)
        self._bizim_bolum(kutu, "uygulama", "uygulamalar", False)
        olu = olu_baglantilar()
        adlar = {u["kimlik"]: u["ad"] for k in self._katalog() for u in k["uygulamalar"]}
        for kat in self._katalog():
            if kat["anahtar"] == "mranduv":
                continue
            b = Gtk.Label(label=kat.get(self.dil, kat["tr"]), xalign=0, margin_top=10)
            b.get_style_context().add_class("kart-baslik")
            kutu.pack_start(b, False, False, 0)
            kartlar = []
            for u in kat["uygulamalar"]:
                if u["tur"] == "web" and u["kimlik"] in olu:
                    continue
                kurulu = self._kurulu_mu(u)
                alt = u.get(self.dil, u["tr"]) + "  ·  " + (self.m("ac_tikla") if kurulu else self.m("kur_tikla"))
                yerli = [adlar[y] for y in u.get("yerli", []) if y in adlar and y not in olu]
                if yerli:
                    alt += "\n" + self.m("yerli_secenek") + ": " + ", ".join(yerli)
                simge = "web-browser" if u["tur"] == "web" else ("emblem-ok-symbolic" if kurulu else "system-software-install")
                kartlar.append(self._kart(simge, u["ad"], alt, lambda u=u, k=kurulu: self._uygulama_tikla(u, k)))
            if kartlar:
                kutu.pack_start(self._izgara(kartlar), False, False, 0)
            else:
                kutu.remove(b)
        return kutu

    def _durum_satiri(self, iyi, iyi_metin, kotu_metin):
        l = Gtk.Label(label=("●  " + (iyi_metin if iyi else kotu_metin)), xalign=0, wrap=True)
        l.get_style_context().add_class("durum-iyi" if iyi else "durum-uyari")
        return l

    def sayfa_claude(self):
        kutu = self._sayfa(self.m("claude_baslik"), self.m("claude_alt"))
        kurulu = var_mi("claude-desktop")
        kutu.pack_start(self._durum_satiri(kurulu, self.m("claude_kurulu"), self.m("claude_yok")), False, False, 0)
        kutu.pack_start(self._durum_satiri(sanallastirma_acik(), self.m("sanal_var"), self.m("sanal_yok")), False, False, 0)
        kutu.pack_start(self._durum_satiri(kvm_grubunda(), self.m("kvm_var"), self.m("kvm_yok")), False, False, 0)
        satir = Gtk.Box(spacing=12, margin_top=8)
        if kurulu:
            ac = Gtk.Button(label=self.m("claude_ac"))
            ac.get_style_context().add_class("birincil")
            ac.connect("clicked", lambda *_: baslat(["claude-desktop"]))
            satir.pack_start(ac, False, False, 0)
        else:
            kur = Gtk.Button(label=self.m("claude_kur"))
            kur.get_style_context().add_class("birincil")
            kur.connect("clicked", lambda *_: self.calistir(["pkexec", f"{ARACLAR}/claude-kur"], self._claude_bitti))
            satir.pack_start(kur, False, False, 0)
        kutu.pack_start(satir, False, False, 0)
        return kutu

    def _claude_bitti(self, basarili):
        if basarili:
            self._sekmeyi_yenile("claude")

    OYUNLAR = [
        # (bölüm anahtarı, ad, flatpak kimliği ya da komut, açıklama anahtarı)
        ("oyun_yeni", "Steam", "com.valvesoftware.Steam", "aciklama_steam"),
        ("oyun_yeni", "Heroic", "com.heroicgameslauncher.hgl", "aciklama_heroic"),
        ("oyun_yeni", "Lutris", "net.lutris.Lutris", "aciklama_lutris"),
        ("oyun_yeni", "ProtonUp-Qt", "net.davidotek.pupgui2", "aciklama_protonup"),
        ("oyun_windows", "Bottles", "com.usebottles.bottles", "aciklama_bottles"),
        ("oyun_eski", "RetroArch", "org.libretro.RetroArch", "aciklama_retroarch"),
        ("oyun_eski", "DOSBox Staging", "io.github.dosbox-staging", "aciklama_dosbox"),
        ("oyun_eski", "ScummVM", "org.scummvm.ScummVM", "aciklama_scummvm"),
    ]

    TURK_OYUNLARI = [
        # (ad, Steam uygulama no, Türkçe açıklama, İngilizce açıklama); Linux uyumu: Steam'in Linux sürümü ya da ProtonDB
        ("Mount & Blade: Warband", 48700,
         "TaleWorlds · orta çağ, ordu ve sefer · Linux sürümü var",
         "TaleWorlds · medieval armies and campaigns · native Linux"),
        ("Mount & Blade II: Bannerlord", 261550,
         "TaleWorlds · Proton ile çalışır, çok oyunculu da açık",
         "TaleWorlds · runs with Proton, multiplayer works too"),
        ("Erzurum", 1392060,
         "Proximity Games · Erzurum kışında hayatta kalma · Proton",
         "Proximity Games · survival in an Erzurum winter · Proton"),
        ("Supermarket Simulator", 2670630,
         "Nokta Games · market işletme · Proton",
         "Nokta Games · run a supermarket · Proton"),
        ("Kebab Chefs! - Restaurant Simulator", 1001270,
         "Biotech Gameworks · kebapçı işletme, 4 kişiye kadar · Proton",
         "Biotech Gameworks · run a kebab restaurant, up to 4 players · Proton"),
        ("Cats and the Other Lives", 1360390,
         "Cultic Games · bir kedinin gözünden aile hikâyesi · Proton",
         "Cultic Games · a family story through a cat's eyes · Proton"),
        ("Baron", 2679790,
         "Storm Rise Studio · Ankara'da açık dünya · 18+ şiddet içerir · Linux raporu henüz yok",
         "Storm Rise Studio · open world in Ankara · 18+, violent · no Linux reports yet"),
    ]

    def _steam_ac(self, no):
        if flatpak_var_mi("com.valvesoftware.Steam"):
            baslat(["flatpak", "run", "com.valvesoftware.Steam", f"steam://store/{no}"])
        else:
            baslat(["xdg-open", f"https://store.steampowered.com/app/{no}/"])

    CHIAKI = "io.github.streetpea.Chiaki4deck"

    def _ps_bagla(self):
        if not flatpak_var_mi(self.CHIAKI):
            return self.calistir(["pkexec", f"{ARACLAR}/uygulama-kur", self.CHIAKI],
                                 lambda ok: ok and self._ps_bagla())
        d = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.INFO,
                              buttons=Gtk.ButtonsType.OK, text=self.m("ps_bagla"))
        d.format_secondary_text(self.m("ps_adimlar"))
        d.run()
        d.destroy()
        baslat(["flatpak", "run", self.CHIAKI])

    def _yayin_bitti(self, ok):
        if ok and obs_sahnesi_kur():
            self._yaz("\n" + self.m("obs_sahne") + "\n")
        self._sekmeyi_yenile("oyun")

    YAYIN = ("com.obsproject.Studio", "com.dec05eba.gpu_screen_recorder", "com.github.wwmm.easyeffects")

    def sayfa_oyun(self):
        kutu = self._sayfa(self.m("oyun_baslik"), self.m("oyun_alt"))
        self._bizim_bolum(kutu, "oyun", "oyun", True)
        durumlar = [(b, ad, kimlik, ac, flatpak_var_mi(kimlik)) for b, ad, kimlik, ac in self.OYUNLAR]
        if not all(d[4] for d in durumlar) or not var_mi("wine"):
            kur = Gtk.Button(label=self.m("oyun_kur"), halign=Gtk.Align.START)
            kur.get_style_context().add_class("birincil")
            kur.connect("clicked", lambda *_: self.calistir(["pkexec", f"{ARACLAR}/oyun-paketi"],
                                                            lambda ok: self._sekmeyi_yenile("oyun")))
            kutu.pack_start(kur, False, False, 0)
            not_ = Gtk.Label(label=self.m("oyun_kur_alt"), xalign=0, wrap=True)
            not_.get_style_context().add_class("kart-alt")
            kutu.pack_start(not_, False, False, 0)
        if not all(flatpak_var_mi(k) for k in self.YAYIN):
            yk = Gtk.Button(label=self.m("yayin_kur"), halign=Gtk.Align.START, margin_top=6)
            yk.connect("clicked", lambda *_: self.calistir(["pkexec", f"{ARACLAR}/yayin-paketi"], self._yayin_bitti))
            kutu.pack_start(yk, False, False, 0)
            yn = Gtk.Label(label=self.m("yayin_kur_alt"), xalign=0, wrap=True)
            yn.get_style_context().add_class("kart-alt")
            kutu.pack_start(yn, False, False, 0)
        kutu.pack_start(self._izgara([
            self._kart("input-gaming", self.m("ps_bagla"), self.m("ps_bagla_alt"), self._ps_bagla),
            self._kart("applications-games", self.m("cm0102"), self.m("cm0102_alt"),
                       lambda: self.calistir([f"{ARACLAR}/cm0102-kur"]))]), False, False, 6)
        tb = Gtk.Label(label=self.m("turk_oyun"), xalign=0, margin_top=10)
        tb.get_style_context().add_class("kart-baslik")
        kutu.pack_start(tb, False, False, 0)
        ta = Gtk.Label(label=self.m("turk_oyun_alt"), xalign=0, wrap=True)
        ta.get_style_context().add_class("kart-alt")
        kutu.pack_start(ta, False, False, 0)
        en = self.dil == "en"
        kutu.pack_start(self._izgara([
            self._kart("applications-games", ad, alt_en if en else alt_tr, lambda n=no: self._steam_ac(n))
            for ad, no, alt_tr, alt_en in self.TURK_OYUNLARI]), False, False, 0)
        for bolum in ("oyun_yeni", "oyun_windows", "oyun_eski"):
            b = Gtk.Label(label=self.m(bolum), xalign=0, margin_top=10)
            b.get_style_context().add_class("kart-baslik")
            kutu.pack_start(b, False, False, 0)
            kartlar = []
            for bb, ad, kimlik, ac, var in durumlar:
                if bb != bolum:
                    continue
                alt = self.m(ac) + ("" if var else "  ·  " + self.m("yok"))
                kartlar.append(self._kart("applications-games", ad, alt,
                                          (lambda k=kimlik: baslat(["flatpak", "run", k])) if var else (lambda: None)))
            kutu.pack_start(self._izgara(kartlar), False, False, 0)
        kutu.pack_start(self._izgara([
            self._kart("applications-games", self.m("oyun_bizim"), self.m("oyun_bizim_alt"),
                       lambda: baslat(["xdg-open", OYUNLAR_ADRESI])),
        ]), False, False, 10)
        return kutu

    def sayfa_sistem(self):
        kutu = self._sayfa(self.m("sistem_baslik"))
        izgara = Gtk.Grid(column_spacing=24, row_spacing=8)
        satirlar = [(self.m("surum"), f"MrAnduvOS {surum()}"), (self.m("taban"), self.m("taban_deger")),
                    (self.m("cekirdek"), os.uname().release)]
        for i, (a, b) in enumerate(satirlar):
            la = Gtk.Label(label=a, xalign=0)
            la.get_style_context().add_class("kart-alt")
            lb = Gtk.Label(label=b, xalign=0, selectable=True)
            lb.get_style_context().add_class("kart-baslik")
            izgara.attach(la, 0, i, 1, 1)
            izgara.attach(lb, 1, i, 1, 1)
        kutu.pack_start(izgara, False, False, 0)
        satir = Gtk.Box(spacing=12, margin_top=10)
        anahtar = Gtk.Switch(active=self.ayar.get("acilista", True), valign=Gtk.Align.CENTER)
        anahtar.connect("notify::active", self._acilis_degisti)
        satir.pack_start(anahtar, False, False, 0)
        satir.pack_start(Gtk.Label(label=self.m("acilis_goster")), False, False, 0)
        kutu.pack_start(satir, False, False, 0)
        dil = Gtk.Button(label=self.m("dil_degistir"), halign=Gtk.Align.START, margin_top=6)
        dil.get_style_context().add_class("ikincil")
        dil.connect("clicked", lambda *_: self.dil_ekrani())
        kutu.pack_start(dil, False, False, 0)
        ab = Gtk.Label(label=self.m("aile_baslik"), xalign=0, margin_top=14)
        ab.get_style_context().add_class("kart-baslik")
        kutu.pack_start(ab, False, False, 0)
        aa = Gtk.Label(label=self.m("aile_alt"), xalign=0, wrap=True)
        aa.get_style_context().add_class("kart-alt")
        kutu.pack_start(aa, False, False, 0)
        kutu.pack_start(self._izgara([
            self._kart("distributor-logo", ad, alt_en if self.dil == "en" else alt_tr, lambda a=adres: baslat(["xdg-open", a]))
            for ad, adres, alt_tr, alt_en in TURK_LINUX]), False, False, 0)
        # Sessiz durur: yalnız bu sayfada, aslına uygun (kaynak KAYNAKLAR.md)
        soz = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2, halign=Gtk.Align.CENTER, margin_top=28)
        for anahtar, sinif in (("soz", "soz"), ("soz_sahibi", "soz-sahibi")):
            e = Gtk.Label(label=self.m(anahtar), justify=Gtk.Justification.CENTER, wrap=True)
            e.get_style_context().add_class(sinif)
            soz.pack_start(e, False, False, 0)
        kutu.pack_end(soz, False, False, 0)
        return kutu

    def _acilis_degisti(self, anahtar, _):
        self.ayar["acilista"] = anahtar.get_active()
        ayar_yaz(self.ayar)

    def _sekmeyi_yenile(self, ad):
        self.sekme = ad
        self.ana_sayfa()

    def _kurulum(self):
        for komut in (["install-debian"], ["pkexec", "calamares"], ["calamares"]):
            if var_mi(komut[0]) and (komut[0] != "pkexec" or var_mi("calamares")):
                baslat(komut)
                return

    # --- arka plan işleri (günlükle) ---
    def calistir(self, komut, bitince=None, olmazsa=None):
        if self.calisan:
            return
        self.gunluk_tampon.set_text("")
        self.durum.set_text(self.m("calisiyor"))
        self.durum.get_style_context().add_class("durum-uyari")
        self.gunluk_kutu.set_reveal_child(True)
        try:
            pid, _, out, err = GLib.spawn_async(komut, flags=GLib.SpawnFlags.SEARCH_PATH | GLib.SpawnFlags.DO_NOT_REAP_CHILD,
                                                standard_output=True, standard_error=True)
        except GLib.Error as e:
            self._yaz(str(e) + "\n")
            self.durum.set_text(self.m("hata"))
            return
        self.calisan = pid
        self.calisan_komut = komut
        for fd in (out, err):
            kanal = GLib.IOChannel.unix_new(fd)
            kanal.set_flags(GLib.IOFlags.NONBLOCK)
            GLib.io_add_watch(kanal, GLib.PRIORITY_DEFAULT, GLib.IOCondition.IN | GLib.IOCondition.HUP, self._oku)
        GLib.child_watch_add(GLib.PRIORITY_DEFAULT, pid, self._bitti, bitince, olmazsa)

    def _oku(self, kanal, kosul):
        if kosul & GLib.IOCondition.IN:
            try:
                veri = kanal.read()
            except GLib.Error:
                veri = None
            if veri:
                self._yaz(veri if isinstance(veri, str) else veri.decode("utf-8", "replace"))
                return True
        return not (kosul & GLib.IOCondition.HUP)

    def _yaz(self, metin):
        self.gunluk_tampon.insert(self.gunluk_tampon.get_end_iter(), metin)
        ayar = self.gunluk_kaydirma.get_vadjustment()
        GLib.idle_add(lambda: ayar.set_value(ayar.get_upper()) or False)

    def _bitti(self, pid, durum, bitince, olmazsa):
        GLib.spawn_close_pid(pid)
        self.calisan = None
        kod = os.waitstatus_to_exitcode(durum) if durum >= 0 else -1
        basarili = kod == 0
        if kod in (126, 127) and self.calisan_komut and self.calisan_komut[0] == "pkexec":
            self._yaz(self.m("sifre_yok") + "\n")  # şifre penceresi kapatıldı ya da şifre tutmadı
        ctx = self.durum.get_style_context()
        ctx.remove_class("durum-uyari")
        ctx.add_class("durum-iyi" if basarili else "durum-uyari")
        self.durum.set_text(self.m("bitti") if basarili else self.m("hata"))
        yol = self._gunluk_kaydet()
        if not basarili:
            if olmazsa:
                olmazsa()
            # Hata olursa sayfa yenilenmez: günlük ekranda kalır, dosyada da durur
            if yol:
                self._yaz("\n" + self.m("gunluk_dosya") + " " + yol + "\n")
            return
        if bitince:
            GLib.timeout_add(1200, lambda: bitince(basarili) or False)

    def _gunluk_metni(self):
        b = self.gunluk_tampon
        return b.get_text(b.get_start_iter(), b.get_end_iter(), False)

    def _gunluk_kaydet(self):
        try:
            dizin = os.path.join(GLib.get_user_state_dir(), "mranduvos")
            os.makedirs(dizin, exist_ok=True)
            yol = os.path.join(dizin, "son-islem.log")
            with open(yol, "w", encoding="utf-8") as f:
                f.write(self._gunluk_metni())
            return yol
        except OSError:
            return None

    def _gunluk_kopyala(self):
        Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD).set_text(self._gunluk_metni(), -1)
        self.durum.set_text(self.m("kopyalandi"))

    def _kapanis(self, *_):
        Gtk.main_quit()


def main():
    if os.environ.get("MRANDUVOS_OTOMATIK") == "1" and not ayar_oku().get("acilista", True):
        return
    Karsilama()
    Gtk.main()


if __name__ == "__main__":
    main()
