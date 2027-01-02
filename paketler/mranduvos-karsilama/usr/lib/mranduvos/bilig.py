#!/usr/bin/python3
"""Bilig: MrAnduvOS'un yerleşik Türkçe yardımcısı (Windows+A).

Model ve motor (llama.cpp) bilgisayarda çalışır; sunucu yalnız 127.0.0.1'de, rastgele bir kapıda ve
gizli bir anahtarla açılır (aynı bilgisayardaki başka kullanıcılar konuşmaya erişemez). Konuşmalar
diske yazılmaz, hiçbir yere gönderilmez. Pencere kapanınca motor da kapanır, bellek boşalır.
Dil karşılamanın dilini izler. Hesap ve gün hesabını model değil bilig_bilgi.py yapar.
"""
import html
import json
import locale
import os
import re
import subprocess
import sys
import threading
import time

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("Pango", "1.0")
from gi.repository import Gdk, Gio, GLib, Gtk, Pango  # noqa: E402

ARACLAR = os.environ.get("MRANDUVOS_ARACLAR", os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ARACLAR)
import bilig_bilgi  # noqa: E402
import bilig_teshis  # noqa: E402
from bilig_motor import Motor  # noqa: E402

PAYLASIM = bilig_bilgi.PAYLASIM
KOK = os.environ.get("BILIG_KOK", "/var/lib/mranduvos/bilig")
AYAR_DIZIN = os.path.join(GLib.get_user_config_dir(), "mranduvos")
AYAR = os.path.join(AYAR_DIZIN, "bilig.json")
CANLI = os.path.isdir("/run/live/medium") or "boot=live" in open("/proc/cmdline").read().split()
GECMIS = 6  # son kaç soru-cevap modele gider

METIN = {
    "tr": {
        "alt_hazir": "Yerleşik yardımcı · internetsiz",
        "merhaba": "Merhaba, ben Bilig.",
        "merhaba_alt": "MrAnduvOS'un yerleşik yardımcısıyım. Bilgisayarında, internetsiz çalışırım; konuşmalarımız hiçbir yere gitmez.",
        "oneriler": ["Sistemimi nasıl güncellerim?", "PS4'ümü bilgisayara bağlamak istiyorum",
                     "1.250 liranın yüzde 18'i kaç eder?", "Bilgisayarımı kontrol et"],
        "yer": "Bilig'e sor…",
        "gonder": "Gönder",
        "durdur": "Durdur",
        "yeni": "Yeni sohbet",
        "hazirlaniyor": "Bilig hazırlanıyor…",
        "acilmadi": "Bilig açılamadı. Sorun raporu almak için Karşılama → Başla → Sorun raporu.",
        "kesildi": "(durduruldu)",
        "baglanti": "Bilig'e ulaşılamadı; yeniden açılıyor.",
        "kur_baslik": "Bilig'i kur",
        "kur_alt": "Bilig bilgisayarında, internetsiz çalışan Türkçe bir dil modelidir. Bir kez indirilir ({boyut}), sonra internet gerekmez.",
        "kur_dugme": "Bilig'i kur",
        "simdi_degil": "Şimdi değil",
        "sayacli": "Sayaçlı (kotalı) bir bağlantıdasın: indirme kotandan düşer. İstersen Wi-Fi'a ya da kablolu ağa geçince kur.",
        "kuruluyor": "İndiriliyor…",
        "kalan": "yaklaşık {dk} dakika kaldı",
        "kapatilabilir": "Pencereyi kapatabilirsin, indirme arkada sürer.",
        "kuruldu": "Bilig hazır.",
        "kurulamadi": "Bilig kurulamadı: internet bağlantısını ve boş yeri denetle, sonra yeniden dene.",
        "bellek_az": "Bu bilgisayarın belleği Bilig için az ({gb} GB; en az 3,5 GB).",
        "kapali": "Bilig kapalı. Açmak için sağ üstteki ayarlardan bir model seç.",
        "canli": "Bilig kurulu sistemde çalışır. MrAnduvOS'u kurduktan sonra Windows+A ile açılır.",
        "ayarlar": "Ayarlar",
        "model": "Model",
        "otomatik": "Otomatik (önerilen)",
        "hafif": "Hafif · Kumru-2B (4 GB bellek)",
        "henuz_yok": "henüz yayında değil",
        "hafif_yok": "Bu bilgisayarın belleği {gb} GB. Buna uygun Hafif model henüz yayında değil. Güçlü modeli sağ üstteki ayarlardan seçebilirsin; bellek dolarsa bilgisayar yavaşlar.",
        "h_mimari": "Bilig bu işlemcide henüz çalışmıyor.",
        "h_yer": "Diskte yer yok: Bilig için {gb} GB boş yer gerekiyor.",
        "h_suruyor": "Bilig zaten kuruluyor; bitince yeniden dene.",
        "h_secim": "Bir kurulum sürüyordu; seçimin kaydedildi, süren kurulum buna uyacak.",
        "guclu": "Güçlü · cisimcik-4b (8 GB bellek)",
        "kapali_s": "Kapalı (modeli sil, yer aç)",
        "gpu": "Ekran kartını kullan",
        "hafif_ad": "Hafif",
        "guclu_ad": "Güçlü",
        "imza": "Bir Mr. Anduv! yapımıdır.",
        "acil_suruyor": "Acil bir durum varsa önce 112'yi ara; ben doktor değilim, burada cevap vermem. Acil bir durum yoksa düğmeye bas, soruna devam edelim.",
        "acil_yok": "Acil bir durum yok, devam et",
        "acil_tamam": "Tamam. Sorunu başka sözlerle yaz, devam edelim.",
        "acil_satir": "Acil durumda 112'yi ara. Bilig acil yardım çağıramaz.",
        "uyari": "Bilig yanılabilir; önemli konularda resmî kaynağa bak.",
        "kontrol_soru": "Bilgisayarını kontrol etmemi ister misin? Sorun raporunu alırım (yönetici şifresi istenir; rapor yalnız okur, hiçbir şeyi değiştirmez), bildiğim sorunları açıklarım.",
        "kontrol_dugme": "Bilgisayarımı kontrol et",
        "rapor_aliniyor": "Sorun raporu alınıyor… (yönetici şifresi istenecek; rapor yalnız okur, hiçbir şeyi değiştirmez)",
        "rapor_alinamadi": "Sorun raporu alınamadı. Karşılama → Başla → Sorun raporu ile de alabilirsin.",
        "temiz": "Raporda bildiğim bir sorun görmedim. Yine de bir aksilik varsa raporu Belgeler klasöründen Claude'a gönderebilirsin.",
        "bulgu_bas": "Sorun raporunda {n} şey buldum:",
        "onar_bitti": "Tamam: {ad} bitti.",
        "onar_olmadi": "{ad} tamamlanamadı. Ayrıntı /var/log/mranduvos-bilig-onar.log ve Sorun raporunda.",
        "onariliyor": "{ad} çalışıyor…",
    },
    "en": {
        "alt_hazir": "Built-in assistant · offline",
        "merhaba": "Hello, I'm Bilig.",
        "merhaba_alt": "MrAnduvOS's built-in assistant. I run on your computer, offline; our conversations never leave it.",
        "oneriler": ["How do I update my system?", "I want to connect my PS4",
                     "What is 18% of 1,250?", "Check my computer"],
        "yer": "Ask Bilig…",
        "gonder": "Send",
        "durdur": "Stop",
        "yeni": "New chat",
        "hazirlaniyor": "Bilig is getting ready…",
        "acilmadi": "Bilig could not start. Take a problem report: Welcome → Start → Problem report.",
        "kesildi": "(stopped)",
        "baglanti": "Lost contact with Bilig; restarting.",
        "kur_baslik": "Install Bilig",
        "kur_alt": "Bilig is a Turkish language model that runs on your computer, offline. It downloads once ({boyut}); after that no internet is needed.",
        "kur_dugme": "Install Bilig",
        "simdi_degil": "Not now",
        "sayacli": "You are on a metered connection: the download counts against your data plan. You can install it later on Wi-Fi or a cable.",
        "kuruluyor": "Downloading…",
        "kalan": "about {dk} minutes left",
        "kapatilabilir": "You can close this window; the download continues.",
        "kuruldu": "Bilig is ready.",
        "kurulamadi": "Bilig could not be installed: check the internet connection and free disk space, then try again.",
        "bellek_az": "This computer has too little memory for Bilig ({gb} GB; at least 3.5 GB).",
        "kapali": "Bilig is off. To turn it on, pick a model in the settings at the top right.",
        "canli": "Bilig runs on the installed system. After installing MrAnduvOS, open it with Windows+A.",
        "ayarlar": "Settings",
        "model": "Model",
        "otomatik": "Automatic (recommended)",
        "hafif": "Light · Kumru-2B (4 GB memory)",
        "henuz_yok": "not published yet",
        "hafif_yok": "This computer has {gb} GB of memory. The Light model that fits it is not published yet. You can pick the Strong model in the settings at the top right; the computer slows down if memory runs out.",
        "h_mimari": "Bilig does not run on this processor yet.",
        "h_yer": "Not enough disk space: Bilig needs {gb} GB free.",
        "h_suruyor": "Bilig is already being installed; try again when it finishes.",
        "h_secim": "An installation was running; your choice is saved and it will follow it.",
        "guclu": "Strong · cisimcik-4b (8 GB memory)",
        "kapali_s": "Off (delete the model, free space)",
        "gpu": "Use the graphics card",
        "hafif_ad": "Light",
        "guclu_ad": "Strong",
        "imza": "Bir Mr. Anduv! yapımıdır.",
        "acil_suruyor": "If this is an emergency, call 112 (or your local emergency number) first; I am not a doctor and will not answer here. If it is not an emergency, press the button and we will go on.",
        "acil_yok": "No emergency, continue",
        "acil_tamam": "All right. Ask your question in other words and we will go on.",
        "acil_satir": "In an emergency call 112, or your local emergency number. Bilig cannot call for help.",
        "uyari": "Bilig can be wrong; check official sources for important matters.",
        "kontrol_soru": "Shall I check your computer? I'll take a problem report (an admin password is asked; the report only reads, it changes nothing) and explain the problems I know.",
        "kontrol_dugme": "Check my computer",
        "rapor_aliniyor": "Taking a problem report… (an admin password will be asked; the report only reads, it changes nothing)",
        "rapor_alinamadi": "The problem report could not be taken. You can also take it from Welcome → Start → Problem report.",
        "temiz": "I found no known problem in the report. If something is still wrong, you can send the report in Documents to Claude.",
        "bulgu_bas": "I found {n} thing(s) in the problem report:",
        "onar_bitti": "Done: {ad} finished.",
        "onar_olmadi": "{ad} did not finish. Details are in /var/log/mranduvos-bilig-onar.log and the problem report.",
        "onariliyor": "{ad} is running…",
    },
}

CSS = b"""
window, .zemin { background-color: #0E1428; color: #E8ECF6; }
headerbar { background: #0E1428; border: none; border-bottom: 1px solid #2E3F72; box-shadow: none; min-height: 42px; }
headerbar .title { color: #FFFFFF; font-weight: 800; }
headerbar .subtitle { color: #AEB8D4; }
headerbar button { background: #182241; color: #E8ECF6; border: 1px solid #2E3F72; border-radius: 8px; }
headerbar button:hover { background: #22305A; }
.merhaba { font-family: "Inter Display", "Inter", sans-serif; font-weight: 800; font-size: 26px; color: #FFFFFF; text-shadow: 0 2px 12px rgba(227,10,23,0.45); }
.merhaba-alt { color: #C9D2E6; font-size: 13px; }
.oneri, .oneri:focus { background-image: none; background-color: #182241; color: #E8ECF6; border: 1px solid #2E3F72; border-radius: 18px; padding: 8px 14px; }
.oneri:hover { border-color: #E30A17; box-shadow: 0 0 14px rgba(227,10,23,0.25); }
.balon-ben { background-color: #3A1420; color: #FFFFFF; border: 1px solid #6B1E2C; border-radius: 14px; padding: 10px 14px; }
.balon-bilig { background-color: #182241; color: #E8ECF6; border: 1px solid #2E3F72; border-radius: 14px; padding: 10px 14px; }
.balon-acil { background-color: #5A0B14; color: #FFFFFF; border: 2px solid #E30A17; border-radius: 14px; padding: 10px 14px; }
.balon-not { color: #AEB8D4; font-size: 12px; font-style: italic; }
.giris { background: #182241; color: #FFFFFF; border: 1px solid #2E3F72; border-radius: 12px; padding: 10px 12px; caret-color: #FFCC00; }
.giris:focus { border-color: #E30A17; }
.birincil { background-image: none; background-color: #E30A17; color: #FFFFFF; border: none; border-radius: 10px; padding: 8px 18px; font-weight: 700; }
.birincil:hover { background-color: #F2202C; }
.ikincil { background-image: none; background-color: #22305A; color: #FFFFFF; border: 1px solid #2E3F72; border-radius: 10px; padding: 8px 18px; }
.alt-bant { background: #0A0F1F; border-top: 1px solid #2E3F72; }
.imza { color: #8A96B8; font-size: 11px; }
.imza-yil { color: #FFCC00; font-weight: 800; font-size: 11px; letter-spacing: 2px; }
.uyari { color: #8A96B8; font-size: 11px; }
.acil-satir { color: #FFB3B8; font-size: 0.95em; font-weight: 700; }
.sayacli { color: #F5C26B; }
progressbar trough { background: #182241; min-height: 8px; border-radius: 4px; }
progressbar progress { background: #E30A17; min-height: 8px; border-radius: 4px; }
popover { background: #182241; color: #E8ECF6; }
"""


def dil_bul():
    try:
        with open(os.path.join(AYAR_DIZIN, "karsilama.json"), encoding="utf-8") as f:
            d = json.load(f).get("dil")
            if d in METIN:
                return d
    except (OSError, ValueError):
        pass
    return "tr" if (locale.getlocale()[0] or "tr").lower().startswith("tr") else "en"


def ayar_oku():
    try:
        with open(AYAR, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def ayar_yaz(veri):
    os.makedirs(AYAR_DIZIN, exist_ok=True)
    with open(AYAR, "w", encoding="utf-8") as f:
        json.dump(veri, f, ensure_ascii=False)


def durum():
    try:
        r = subprocess.run([os.path.join(ARACLAR, "bilig-kur"), "--durum"], capture_output=True, text=True, timeout=10,
                           env={**os.environ, "BILIG_KOK": KOK})
        return json.loads(r.stdout)
    except (OSError, ValueError, subprocess.SubprocessError):
        return {}


def kurulu_bilgi():
    try:
        with open(os.path.join(KOK, "kurulu.json"), encoding="utf-8") as f:
            b = json.load(f)
        return b if os.path.exists(b.get("model_yolu", "")) else {}
    except (OSError, ValueError):
        return {}


def isaretle(metin):
    """Modelin yazdığı kısa Markdown'ı Pango'ya çevirir (kalın, kod, madde)."""
    m = html.escape(metin, quote=False)
    m = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", m)
    m = re.sub(r"`([^`]+)`", r"<tt>\1</tt>", m)
    m = re.sub(r"(?m)^\s*[-*]\s+", "• ", m)
    m = re.sub(r"(?m)^#{1,4}\s*(.+)$", r"<b>\1</b>", m)
    return m


class Pencere(Gtk.ApplicationWindow):
    def __init__(self, uygulama):
        super().__init__(application=uygulama, title="Bilig")
        self.dil = dil_bul()
        self.ayar = ayar_oku()
        self.motor = None
        self.gecmis = []
        self.acil_acik = False
        self.bekleyen = None
        self.iptal = threading.Event()
        self.uretiyor = False
        self.hazir = False
        self.kur_dugme = None
        self.kur_notu = None
        self.hazirlaniyor_balonu = None
        self.karsilama_kutusu = None
        # 112 satırı en altta: pencere en kısa ekranın çalışma alanına (panel hariç) sığmalı
        ekran = Gdk.Display.get_default()
        alan = min((ekran.get_monitor(i).get_workarea().height for i in range(ekran.get_n_monitors())), default=820)
        self.set_default_size(720, min(760, alan - 60))
        self.set_icon_name("mranduvos-bilig")
        saglayici = Gtk.CssProvider()
        saglayici.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), saglayici,
                                                 Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.get_style_context().add_class("zemin")
        self.baslik = Gtk.HeaderBar(show_close_button=True, title="Bilig", subtitle=self.m("alt_hazir"))
        self.set_titlebar(self.baslik)
        yeni = Gtk.Button.new_from_icon_name("document-new-symbolic", Gtk.IconSize.BUTTON)
        yeni.set_tooltip_text(self.m("yeni"))
        yeni.connect("clicked", lambda *_: self.yeni_sohbet())
        self.baslik.pack_start(yeni)
        self.baslik.pack_end(self._ayar_dugmesi())
        self.kok = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(self.kok)
        self.connect("destroy", lambda *_: self.kapat())
        self.yukle()

    def m(self, anahtar, **ek):
        metin = METIN[self.dil][anahtar]
        return metin.format(**ek) if ek else metin

    # --- yerleşim ---
    def _temizle(self):
        for c in self.kok.get_children():
            self.kok.remove(c)

    def _alt_bant(self):
        dis = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        # Her sayfada, modelden ve desenlerden bağımsız: ikisi de kaçırsa bile kişi numarayı görür
        acil = Gtk.Label(label=self.m("acil_satir"), wrap=True, justify=Gtk.Justification.CENTER, margin_top=4)
        acil.get_style_context().add_class("acil-satir")
        dis.pack_start(acil, False, False, 0)
        bant = Gtk.Box(spacing=6, margin_start=16, margin_end=16, margin_top=6, margin_bottom=6)
        bant.get_style_context().add_class("alt-bant")
        uyari = Gtk.Label(label=self.m("uyari"), xalign=0)
        uyari.get_style_context().add_class("uyari")
        bant.pack_start(uyari, True, True, 0)
        imza = Gtk.Label(label=self.m("imza"))
        imza.get_style_context().add_class("imza")
        yil = Gtk.Label(label="1923")
        yil.get_style_context().add_class("imza-yil")
        bant.pack_end(yil, False, False, 0)
        bant.pack_end(imza, False, False, 0)
        dis.pack_start(bant, False, False, 0)
        return dis

    def yukle(self):
        """Duruma göre sayfa: canlı USB, kurulum, kapalı ya da sohbet."""
        self._temizle()
        self.bilgi = kurulu_bilgi()
        if CANLI:
            self._bilgi_sayfasi(self.m("canli"))
        elif self.bilgi:
            ad = self.m("guclu_ad" if self.bilgi.get("kademe") == "guclu" else "hafif_ad")
            self.baslik.set_subtitle(f"{ad} · {self.bilgi.get('model', '')} · {self.m('alt_hazir')}")
            self.sohbet_sayfasi()
            self.motoru_ac()
        else:
            self.kurulum_sayfasi()
        self.kok.pack_end(self._alt_bant(), False, False, 0)
        self.show_all()

    def _bilgi_sayfasi(self, metin):
        kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14, valign=Gtk.Align.CENTER, margin=40)
        b = Gtk.Label(label="Bilig")
        b.get_style_context().add_class("merhaba")
        a = Gtk.Label(label=metin, wrap=True, justify=Gtk.Justification.CENTER, max_width_chars=60)
        a.get_style_context().add_class("merhaba-alt")
        kutu.pack_start(b, False, False, 0)
        kutu.pack_start(a, False, False, 0)
        self.kok.pack_start(kutu, True, True, 0)
        return kutu

    def kurulum_sayfasi(self):
        d = durum()
        if d.get("kademe") == "kapali":
            return self._bilgi_sayfasi(self.m("kapali"))
        if d and not d.get("secim"):
            return self._bilgi_sayfasi(self.m("bellek_az", gb=d.get("bellek_gb", "?")))
        if d and not d.get("yayinda", True):  # kurulamayacak model için düğme ve şifre penceresi gösterilmez
            return self._bilgi_sayfasi(self.m("hafif_yok", gb=d.get("bellek_gb", "?")))
        boyut = "≈2,6 GB" if d.get("secim") == "guclu" else "≈1,4 GB"
        kutu = self._bilgi_sayfasi(self.m("kur_alt", boyut=boyut))
        kutu.get_children()[0].set_text(self.m("kur_baslik"))
        self.ilerleme = Gtk.ProgressBar(show_text=False, no_show_all=True, margin_top=8)
        self.ilerleme_yazi = Gtk.Label(no_show_all=True, justify=Gtk.Justification.CENTER)
        self.ilerleme_yazi.get_style_context().add_class("merhaba-alt")
        self.kur_dugme = Gtk.Button(label=self.m("kur_dugme"))
        self.kur_dugme.get_style_context().add_class("birincil")
        self.kur_dugme.connect("clicked", lambda *_: self.kur([]))
        if d.get("sayacli"):
            u = Gtk.Label(label=self.m("sayacli"), wrap=True, justify=Gtk.Justification.CENTER, max_width_chars=60)
            u.get_style_context().add_class("sayacli")
            kutu.pack_start(u, False, False, 0)
        dugmeler = Gtk.Box(spacing=10, halign=Gtk.Align.CENTER)
        dugmeler.pack_start(self.kur_dugme, False, False, 0)
        sonra = Gtk.Button(label=self.m("simdi_degil"))
        sonra.connect("clicked", lambda *_: self.close())
        dugmeler.pack_start(sonra, False, False, 0)
        kutu.pack_start(dugmeler, False, False, 8)
        kutu.pack_start(self.ilerleme, False, False, 0)
        kutu.pack_start(self.ilerleme_yazi, False, False, 0)

    def sohbet_sayfasi(self):
        self.kaydirma = Gtk.ScrolledWindow(hscrollbar_policy=Gtk.PolicyType.NEVER)
        self.akis = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=18)
        self.kaydirma.add(self.akis)
        self.kok.pack_start(self.kaydirma, True, True, 0)
        self._karsilama()
        alt = Gtk.Box(spacing=8, margin_start=16, margin_end=16, margin_bottom=8, margin_top=4)
        self.giris = Gtk.Entry(placeholder_text=self.m("yer"), hexpand=True)
        self.giris.get_style_context().add_class("giris")
        self.giris.connect("activate", lambda *_: self.gonder())
        self.dugme = Gtk.Button(label=self.m("gonder"))
        self.dugme.get_style_context().add_class("birincil")
        self.dugme.connect("clicked", lambda *_: self.durdur() if self.uretiyor else self.gonder())
        alt.pack_start(self.giris, True, True, 0)
        alt.pack_start(self.dugme, False, False, 0)
        self.kok.pack_start(alt, False, False, 0)
        GLib.idle_add(self.giris.grab_focus)

    def _karsilama(self):
        kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin_top=40, halign=Gtk.Align.CENTER)
        muhur = os.path.join(PAYLASIM, "karsilama", "muhur.png")
        if os.path.exists(muhur):
            try:
                from gi.repository import GdkPixbuf
                kutu.pack_start(Gtk.Image.new_from_pixbuf(GdkPixbuf.Pixbuf.new_from_file_at_size(muhur, 72, 72)),
                                False, False, 0)
            except GLib.Error:
                pass
        b = Gtk.Label(label=self.m("merhaba"))
        b.get_style_context().add_class("merhaba")
        a = Gtk.Label(label=self.m("merhaba_alt"), wrap=True, justify=Gtk.Justification.CENTER, max_width_chars=58)
        a.get_style_context().add_class("merhaba-alt")
        kutu.pack_start(b, False, False, 0)
        kutu.pack_start(a, False, False, 0)
        oneriler = Gtk.FlowBox(selection_mode=Gtk.SelectionMode.NONE, max_children_per_line=2, column_spacing=8,
                               row_spacing=8, margin_top=12, halign=Gtk.Align.CENTER)
        for o in self.m("oneriler"):
            d = Gtk.Button(label=o)
            d.get_style_context().add_class("oneri")
            if o == self.m("kontrol_dugme"):  # düğme: kişinin onayı, şifre penceresi açılabilir
                d.connect("clicked", lambda _, s=o: self.gonder(s, onayli=True))
            else:
                d.connect("clicked", lambda _, s=o: self.gonder(s))
            oneriler.add(d)
        kutu.pack_start(oneriler, False, False, 0)
        self.akis.pack_start(kutu, False, False, 0)
        self.karsilama_kutusu = kutu

    def _balon(self, metin, kim):
        satir = Gtk.Box()
        etiket = Gtk.Label(xalign=0, wrap=True, selectable=True, max_width_chars=64)
        etiket.set_line_wrap_mode(2)  # Pango.WrapMode.WORD_CHAR
        etiket.get_style_context().add_class({"ben": "balon-ben", "not": "balon-not", "acil": "balon-acil"}.get(kim, "balon-bilig"))
        self._yaz(etiket, metin)
        if kim == "ben":
            satir.pack_end(etiket, False, False, 0)
        else:
            satir.pack_start(etiket, False, False, 0)
        self.akis.pack_start(satir, False, False, 0)
        satir.show_all()
        self._asagi()
        return etiket

    @staticmethod
    def _yaz(etiket, metin):
        # Bozuk ya da iç içe geçmiş Markdown geçersiz işaret üretebilir; set_markup o zaman hata vermeden
        # etiketi boş bırakır. Önce denetlenir, tutmazsa düz metin yazılır.
        m = isaretle(metin)
        try:
            Pango.parse_markup(m, -1, "\0")
        except GLib.Error:
            etiket.set_text(metin)
            return
        etiket.set_markup(m)

    def _asagi(self):
        def kaydir():
            a = self.kaydirma.get_vadjustment()
            a.set_value(a.get_upper() - a.get_page_size())
            return False
        GLib.timeout_add(30, kaydir)

    def _ayar_dugmesi(self):
        dugme = Gtk.MenuButton()
        dugme.add(Gtk.Image.new_from_icon_name("emblem-system-symbolic", Gtk.IconSize.BUTTON))
        dugme.set_tooltip_text(self.m("ayarlar"))
        acilir = Gtk.Popover()
        kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6, margin=12)
        b = Gtk.Label(label=self.m("model"), xalign=0)
        b.get_style_context().add_class("kart-baslik")
        kutu.pack_start(b, False, False, 0)
        d = durum()
        su_an = d.get("kademe", "otomatik")
        ilk, radyolar = None, []
        for k in ("otomatik", "hafif", "guclu", "kapali"):
            r = Gtk.RadioButton.new_with_label_from_widget(ilk, self.m("kapali_s" if k == "kapali" else k))
            ilk = ilk or r
            if k == "hafif" and d and not d.get("hafif_yayinda", True):
                r.set_label(f"{self.m('hafif')} · {self.m('henuz_yok')}")
                r.set_sensitive(False)
            r.set_active(k == su_an)
            radyolar.append((r, k))
            kutu.pack_start(r, False, False, 0)
        for r, k in radyolar:
            r.connect("toggled", lambda w, kk=k: w.get_active() and (acilir.popdown(), self.kur(["--kademe", kk])))
        satir = Gtk.Box(spacing=10, margin_top=8)
        anahtar = Gtk.Switch(active=self.ayar.get("gpu", True))
        anahtar.connect("notify::active", lambda w, _: self._gpu(w.get_active()))
        satir.pack_start(anahtar, False, False, 0)
        satir.pack_start(Gtk.Label(label=self.m("gpu")), False, False, 0)
        kutu.pack_start(satir, False, False, 0)
        kutu.show_all()
        acilir.add(kutu)
        dugme.set_popover(acilir)
        return dugme

    def _gpu(self, acik):
        self.ayar["gpu"] = acik
        ayar_yaz(self.ayar)
        if self.motor:
            self.motoru_kapat()
            self.motoru_ac()

    # --- kurulum (pkexec bilig-kur) ---
    def kur(self, ek):
        if CANLI:
            return
        self.motoru_kapat()
        komut = ["pkexec", os.path.join(ARACLAR, "bilig-kur")] + ek
        try:
            pid, _, cikis, _ = GLib.spawn_async(komut, flags=GLib.SpawnFlags.SEARCH_PATH | GLib.SpawnFlags.DO_NOT_REAP_CHILD,
                                                standard_output=True)
        except GLib.Error:
            return
        self.kur_notu = None
        self.kur_mesaji = None
        self.kur_bas = None
        if getattr(self, "kur_dugme", None) and self.kur_dugme.get_parent():
            self.kur_dugme.set_sensitive(False)
            self.ilerleme.show()
            self.ilerleme_yazi.show()
            self.ilerleme_yazi.set_text(self.m("kuruluyor"))
        elif getattr(self, "akis", None) and self.akis.get_parent():
            self.kur_notu = self._balon(self.m("kuruluyor"), "not")
        kanal = GLib.IOChannel.unix_new(cikis)
        kanal.set_flags(GLib.IOFlags.NONBLOCK)
        GLib.io_add_watch(kanal, GLib.PRIORITY_DEFAULT, GLib.IOCondition.IN | GLib.IOCondition.HUP, self._kur_oku)
        GLib.child_watch_add(GLib.PRIORITY_DEFAULT, pid, self._kur_bitti)

    def _kur_oku(self, kanal, kosul):
        if not kosul & GLib.IOCondition.IN:
            return False
        try:
            metin = os.read(kanal.unix_get_fd(), 65536).decode("utf-8", "replace")
        except BlockingIOError:
            return True
        except OSError:
            return False
        if not metin:
            return False
        for satir in metin.splitlines():
            if satir.startswith("NEDEN "):  # "NEDEN <kod> [GB]": kişiye kendi dilinde yazılır, ham hata gösterilmez
                self.kur_mesaji = self._neden(satir.split()[1:])
                continue
            if not satir.startswith("İNDİRME "):
                continue
            try:
                y = int(satir.split()[1])
            except (ValueError, IndexError):
                continue
            yazi = f"{self.m('kuruluyor')} %{y}" + self._kalan(satir.split()[2:])
            if self.kur_notu:
                self.kur_notu.set_text(yazi)
            elif getattr(self, "ilerleme", None):
                self.ilerleme.set_fraction(y / 100)
                self.ilerleme_yazi.set_text(yazi)
        return True

    def _kalan(self, p):
        """"İNDİRME <yüzde> <inen MB> <toplam MB>" → " · 0,3 / 2,6 GB · yaklaşık 50 dakika kaldı". Süre, bu penceredeki hızdan."""
        try:
            inen, toplam = int(p[0]), int(p[1])
        except (ValueError, IndexError):
            return ""
        simdi = time.monotonic()
        if not self.kur_bas:
            self.kur_bas = (simdi, inen)
        gb = f"{inen / 1024:.1f} / {toplam / 1024:.1f} GB"
        ek = " · " + (gb.replace(".", ",") if self.dil == "tr" else gb)
        gecen, indi = simdi - self.kur_bas[0], inen - self.kur_bas[1]
        if gecen >= 15 and indi > 0 and toplam > inen:  # ilk saniyelerin hızı yanıltır
            ek += " · " + self.m("kalan", dk=max(1, round((toplam - inen) * gecen / indi / 60)))
        return ek + "\n" + self.m("kapatilabilir")

    def _neden(self, p):
        kod = p[0] if p else ""
        if kod == "hafif_yok":
            return self.m("hafif_yok", gb=durum().get("bellek_gb", "?"))
        if kod == "yer":
            return self.m("h_yer", gb=(p[1:] or ["?"])[0].replace(".", "," if self.dil == "tr" else "."))
        return self.m("h_" + kod) if "h_" + kod in METIN[self.dil] else self.m("kurulamadi")

    def _kur_bitti(self, pid, durum_kodu):
        GLib.spawn_close_pid(pid)
        if durum_kodu != 0:
            neden = getattr(self, "kur_mesaji", None) or self.m("kurulamadi")
            if self.kur_notu:
                self.kur_notu.set_text(neden)
            elif getattr(self, "ilerleme_yazi", None) and self.ilerleme_yazi.get_parent():
                self.ilerleme_yazi.set_text(neden)
                self.kur_dugme.set_sensitive(True)
            return
        self.kur_dugme = None
        self.yukle()

    # --- motor ---
    def motoru_ac(self):
        if not self.bilgi:
            return
        self.motor = Motor(self.bilgi, self.ayar.get("gpu", True))
        try:
            self.motor.baslat()
        except OSError:
            self._balon(self.m("acilmadi"), "not")
            self.motor = None
            return
        self.hazir = False
        self.acilis = time.monotonic()
        GLib.timeout_add(400, self._hazir_bekle)

    def _hazir_bekle(self):
        if not self.motor:
            return False
        if not self.motor.yasiyor():
            if self.motor.gpu:  # ekran kartıyla açılamadıysa işlemciyle dene ve hatırla
                self.ayar["gpu"] = False
                ayar_yaz(self.ayar)
                self.motoru_ac()
            else:
                self._balon(self.m("acilmadi"), "not")
                self.motor = None
            return False
        threading.Thread(target=self._saglik, daemon=True).start()
        if time.monotonic() - self.acilis > 240:
            self._balon(self.m("acilmadi"), "not")
            self.motoru_kapat()
            return False
        return not self.hazir

    def _saglik(self):
        if self.motor and self.motor.hazir_mi():
            GLib.idle_add(self._hazir_oldu)

    def _hazir_oldu(self):
        if self.hazir:
            return False
        self.hazir = True
        if getattr(self, "hazirlaniyor_balonu", None):
            kutu = self.hazirlaniyor_balonu.get_parent()  # "yeni sohbet" kutuyu çoktan kaldırmış olabilir
            if kutu:
                kutu.destroy()
            self.hazirlaniyor_balonu = None
        if self.bekleyen:
            soru, self.bekleyen = self.bekleyen, None
            self._uret(soru)
        return False

    def motoru_kapat(self):
        if self.motor:
            self.motor.durdur()
            self.motor = None
        self.hazir = False

    # --- sohbet ---
    def gonder(self, soru=None, onayli=False):
        if not hasattr(self, "giris"):
            return
        soru = (soru or self.giris.get_text()).strip()
        if not soru:
            return
        kademe, acil = bilig_bilgi.acil(soru, self.dil)
        if self.uretiyor and not kademe:
            return
        self.giris.set_text("")
        if getattr(self, "karsilama_kutusu", None):
            self.karsilama_kutusu.destroy()
            self.karsilama_kutusu = None
        self._balon(soru, "ben")
        if kademe:  # 112 her şeyden önce: süren cevap kesilir, yalnız sabit metin çıkar, model konuşmaz
            self.durdur()
            self.bekleyen = None
            self.acil_acik = True
            self._balon(acil, "acil")
            self._acil_dugme(self.akis, lambda: self._balon(self.m("acil_tamam"), "not"))  # kutuyu açan söz modele hiç gitmez
            return
        if self.acil_acik:  # kutudan sonraki söz de modele gitmez; kişi "acil bir durum yok" derse sohbet sürer
            self._acil_sor(soru)
            return
        if onayli:
            self.kontrol_et()
            return
        if bilig_bilgi.kontrol_istegi(soru):  # sohbet cümlesi şifre penceresini kendisi açmaz: önce onay düğmesi
            self._kontrol_sor()
            return
        kesin = bilig_bilgi.araclar(soru, dil=self.dil)
        if kesin:  # hesap ve gün sorusu: modelden değil araçtan, kesin cevap (küçük model yanılabiliyor)
            cevap = "\n".join(f"**{k}**" for k in kesin)
            self._balon(cevap, "bilig")
            self.gecmis.append((soru, cevap))
            return
        sabit = bilig_bilgi.alinti_istegi(soru, self.dil)
        if sabit:  # ayet, meal, hadis, Nutuk, marş, şiir metni: ezberden yazılmaz
            self._balon(sabit, "bilig")
            self.gecmis.append((soru, sabit))
            return
        if not self.motor:
            self.motoru_ac()
        if not getattr(self, "hazir", False):
            self.bekleyen = soru
            if not getattr(self, "hazirlaniyor_balonu", None):
                self.hazirlaniyor_balonu = self._balon(self.m("hazirlaniyor"), "not")
            return
        self._uret(soru)

    def _acil_dugme(self, kutu, sonra):
        """Kutuda tek düğme: kişi "acil bir durum yok" derse sohbet sürer. Eski düğmeler kapanır."""
        if getattr(self, "acil_dugmesi", None):
            self.acil_dugmesi.set_sensitive(False)
        d = self.acil_dugmesi = Gtk.Button(label=self.m("acil_yok"), halign=Gtk.Align.START)

        def devam(b):
            b.set_sensitive(False)
            self.acil_acik = False
            sonra()
        d.connect("clicked", devam)
        kutu.pack_start(d, False, False, 0)
        d.show()
        self._asagi()

    def _acil_sor(self, soru):
        satir = Gtk.Box()
        kart = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        kart.get_style_context().add_class("balon-acil")
        kart.pack_start(Gtk.Label(label=self.m("acil_suruyor"), xalign=0, wrap=True, max_width_chars=64), False, False, 0)
        self._acil_dugme(kart, lambda: self.gonder(soru))
        satir.pack_start(kart, False, False, 0)
        self.akis.pack_start(satir, False, False, 0)
        satir.show_all()
        self._asagi()

    def _uret(self, soru):
        if self.acil_acik or bilig_bilgi.acil(soru, self.dil)[0]:
            return
        temel = open(os.path.join(PAYLASIM, "bilig", "baglam.md"), encoding="utf-8").read()
        mesajlar = [{"role": "system", "content": bilig_bilgi.yonerge(temel, soru, self.dil)}]
        for s, c in self.gecmis[-GECMIS:]:
            mesajlar += [{"role": "user", "content": s}, {"role": "assistant", "content": c[:1500]}]
        mesajlar.append({"role": "user", "content": soru})
        etiket = self._balon("…", "bilig")
        self.uretiyor = True
        self.iptal.clear()
        self.dugme.set_label(self.m("durdur"))
        biriken = []

        def parca(p):
            biriken.append(p)
            metin = "".join(biriken)
            metin = bilig_bilgi.ezber_sizdi(metin, self.dil) or metin
            GLib.idle_add(lambda: (self._yaz(etiket, metin), self._asagi()) and False)

        def calis():
            hata = None
            try:
                self.motor.sor(mesajlar, parca, self.iptal)
            except (OSError, AttributeError) as e:
                hata = e
            GLib.idle_add(self._uretim_bitti, soru, etiket, biriken, hata)

        threading.Thread(target=calis, daemon=True).start()

    def _uretim_bitti(self, soru, etiket, biriken, hata):
        self.uretiyor = False
        self.dugme.set_label(self.m("gonder"))
        cevap = bilig_bilgi.kaynak_temizle("".join(biriken).strip(), soru, self.dil)
        cevap = bilig_bilgi.ezber_sizdi(cevap, self.dil) or cevap
        if self.iptal.is_set():
            cevap = (cevap + " " + self.m("kesildi")).strip()
        if hata and not cevap:
            cevap = self.m("baglanti")
            self.motoru_kapat()
        self._yaz(etiket, cevap or "…")
        if cevap and not hata:
            self.gecmis.append((soru, cevap))
        self.giris.grab_focus()
        return False

    # --- bilgisayarı kontrol et (Sorun raporu + güvenli onarım tarifleri, bilig_teshis / bilig-onar) ---
    def _kontrol_sor(self):
        satir = Gtk.Box()
        kart = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        kart.get_style_context().add_class("balon-bilig")
        kart.pack_start(Gtk.Label(label=self.m("kontrol_soru"), xalign=0, wrap=True, max_width_chars=64), False, False, 0)
        d = Gtk.Button(label=self.m("kontrol_dugme"), halign=Gtk.Align.START)
        d.get_style_context().add_class("birincil")
        d.connect("clicked", lambda b: (b.set_sensitive(False), self.kontrol_et()))
        kart.pack_start(d, False, False, 0)
        satir.pack_start(kart, False, False, 0)
        self.akis.pack_start(satir, False, False, 0)
        satir.show_all()
        self._asagi()

    def kontrol_et(self):
        yol = bilig_teshis.son_rapor()
        if yol and time.time() - os.path.getmtime(yol) < 600:
            self._raporu_acikla(yol)
            return
        not_ = self._balon(self.m("rapor_aliniyor"), "not")
        self._pkexec([os.path.join(ARACLAR, "sorun-raporu")], lambda ok, _c: self._rapor_alindi(ok, not_))

    def _rapor_alindi(self, ok, not_):
        yol = bilig_teshis.son_rapor()
        if not ok or not yol or time.time() - os.path.getmtime(yol) > 600:
            not_.set_text(self.m("rapor_alinamadi"))
            return
        not_.get_parent().destroy()
        self._raporu_acikla(yol)

    def _raporu_acikla(self, yol):
        try:
            metin = open(yol, encoding="utf-8", errors="replace").read()
        except OSError:
            self._balon(self.m("rapor_alinamadi"), "not")
            return
        bulgular = bilig_teshis.aciklama(bilig_teshis.teshis(metin), self.dil)
        if not bulgular:
            self._balon(self.m("temiz"), "bilig")
            return
        self._balon(self.m("bulgu_bas", n=len(bulgular)), "bilig")
        for baslik, aciklama, tarif, dugme_adi in bulgular:
            satir = Gtk.Box()
            kart = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            kart.get_style_context().add_class("balon-bilig")
            e = Gtk.Label(xalign=0, wrap=True, max_width_chars=64)
            e.set_markup(f"<b>{html.escape(baslik)}</b>\n{html.escape(aciklama)}")
            kart.pack_start(e, False, False, 0)
            if tarif:
                d = Gtk.Button(label=dugme_adi, halign=Gtk.Align.START)
                d.get_style_context().add_class("birincil")
                d.connect("clicked", lambda b, t=tarif, a=dugme_adi: self.onar(b, t, a))
                kart.pack_start(d, False, False, 0)
            satir.pack_start(kart, False, False, 0)
            self.akis.pack_start(satir, False, False, 0)
            satir.show_all()
        self._asagi()

    def onar(self, dugme, tarif, ad):
        dugme.set_sensitive(False)
        not_ = self._balon(self.m("onariliyor", ad=ad), "not")

        def bitti(ok, _cikti):
            not_.set_text(self.m("onar_bitti" if ok else "onar_olmadi", ad=ad))
            if not ok:
                dugme.set_sensitive(True)
        self._pkexec([os.path.join(ARACLAR, "bilig-onar"), tarif], bitti)

    def _pkexec(self, komut, bitti):
        """Yönetici aracını pkexec ile arka planda çalıştırır; bitince bitti(başarılı mı, çıktı)."""
        def calis():
            try:
                r = subprocess.run(["pkexec"] + komut, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=3600)
                sonuc = (r.returncode == 0, r.stdout[-4000:])
            except (OSError, subprocess.TimeoutExpired):
                sonuc = (False, "")
            GLib.idle_add(lambda: bitti(*sonuc) and False)
        threading.Thread(target=calis, daemon=True).start()

    def durdur(self):
        self.iptal.set()

    def yeni_sohbet(self):
        if not hasattr(self, "akis") or not self.akis.get_parent():
            return
        self.durdur()
        self.gecmis = []
        self.acil_acik = False
        self.bekleyen = self.hazirlaniyor_balonu = None  # eski soru yeni sohbette modele gitmesin
        for c in self.akis.get_children():
            c.destroy()
        self._karsilama()
        self.akis.show_all()

    def kapat(self):
        self.iptal.set()
        self.motoru_kapat()


class Uygulama(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="tr.mranduvos.Bilig", flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.pencere = None

    def do_activate(self):
        if not self.pencere:
            self.pencere = Pencere(self)
        self.pencere.present()


def main():
    GLib.set_prgname("mranduvos-bilig")
    return Uygulama().run(sys.argv[:1])


if __name__ == "__main__":
    sys.exit(main())
