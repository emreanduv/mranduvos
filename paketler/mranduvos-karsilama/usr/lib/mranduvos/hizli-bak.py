#!/usr/bin/python3
"""Hızlı Bak: dosyayı açmadan önizler (macOS Quick Look gibi).

Thunar'da dosya seçiliyken Boşluk tuşu bunu açar. Boşluk ya da Esc kapatır,
Enter dosyayı kendi uygulamasında açar. Resim, PDF, metin, video, ses ve
klasörleri gösterir; tanımadığı dosyada adını, türünü ve boyutunu gösterir.
"""
import mimetypes
import os
import subprocess
import sys
import tempfile

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk  # noqa: E402

CSS = b"""
window { background-color: rgba(14,20,40,0.97); color: #E8ECF6; }
.ad { font-weight: 700; font-size: 15px; color: #FFFFFF; }
.bilgi { color: #AEB8D4; font-size: 12px; }
.metin, .metin text { font-family: "JetBrains Mono", monospace; font-size: 12px;
  background-color: #0A0F1F; color: #E8ECF6; }
button.ac { background-image: none; background-color: #E30A17; color: #FFFFFF;
  border: none; border-radius: 8px; padding: 6px 16px; font-weight: 700; }
button.kapat { background-image: none; background-color: #22305A; color: #FFFFFF;
  border: 1px solid #2E3F72; border-radius: 8px; padding: 6px 16px; }
"""

METIN_TURLERI = ("text/", "application/json", "application/xml", "application/x-shellscript",
                 "application/javascript", "application/x-yaml", "application/toml")


def boyut_yazi(bayt):
    for birim in ("B", "KB", "MB", "GB", "TB"):
        if bayt < 1024 or birim == "TB":
            return f"{bayt:.0f} {birim}" if birim == "B" else f"{bayt:.1f} {birim}"
        bayt /= 1024
    return ""


def tur_bul(yol):
    try:
        bilgi = Gio.File.new_for_path(yol).query_info("standard::content-type,standard::description", 0, None)
        return bilgi.get_content_type(), bilgi.get_attribute_string("standard::description") or ""
    except GLib.Error:
        t = mimetypes.guess_type(yol)[0] or "application/octet-stream"
        return t, t


class HizliBak(Gtk.Window):
    def __init__(self, yol):
        super().__init__(title=os.path.basename(yol) or yol)
        self.yol = yol
        self.gecici = tempfile.mkdtemp(prefix="hizli-bak-")
        ekran = Gdk.Screen.get_default()
        self.gen = min(1100, int(ekran.get_width() * 0.7))
        self.yuk = min(780, int(ekran.get_height() * 0.75))
        self.set_default_size(self.gen, self.yuk)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_icon_name("view-preview")
        self.connect("key-press-event", self._tus)
        self.connect("destroy", self._kapan)

        saglayici = Gtk.CssProvider()
        saglayici.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(ekran, saglayici, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        kutu = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8, margin=12)
        self.add(kutu)
        self.alan = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        kutu.pack_start(self.alan, True, True, 0)

        alt = Gtk.Box(spacing=10)
        tur, aciklama = tur_bul(yol)
        self.tur = tur
        ad = Gtk.Label(label=os.path.basename(yol) or yol, xalign=0, ellipsize=3)
        ad.get_style_context().add_class("ad")
        ek = aciklama
        if os.path.isfile(yol):
            ek += "  ·  " + boyut_yazi(os.path.getsize(yol))
        bilgi = Gtk.Label(label=ek, xalign=0)
        bilgi.get_style_context().add_class("bilgi")
        yazilar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        yazilar.pack_start(ad, False, False, 0)
        yazilar.pack_start(bilgi, False, False, 0)
        alt.pack_start(yazilar, True, True, 0)
        ac = Gtk.Button(label="Aç")
        ac.get_style_context().add_class("ac")
        ac.connect("clicked", lambda *_: self._ac())
        kapat = Gtk.Button(label="Kapat")
        kapat.get_style_context().add_class("kapat")
        kapat.connect("clicked", lambda *_: self.destroy())
        alt.pack_end(kapat, False, False, 0)
        alt.pack_end(ac, False, False, 0)
        kutu.pack_end(alt, False, False, 0)

        self._goster()
        self.show_all()

    # --- türüne göre önizleme ---
    def _goster(self):
        y, t = self.yol, self.tur
        if os.path.isdir(y):
            return self._klasor()
        if t.startswith("image/"):
            return self._resim(y)
        if t == "application/pdf":
            png = os.path.join(self.gecici, "sayfa")
            if subprocess.run(["pdftoppm", "-png", "-r", "90", "-f", "1", "-l", "1", "-singlefile", y, png],
                              capture_output=True).returncode == 0:
                return self._resim(png + ".png")
        if t.startswith("video/"):
            png = os.path.join(self.gecici, "kare.png")
            if subprocess.run(["ffmpegthumbnailer", "-i", y, "-o", png, "-s", "1024", "-t", "15%"],
                              capture_output=True).returncode == 0:
                return self._resim(png, "Videoyu oynatmak için Enter")
        if t.startswith(METIN_TURLERI) or t.endswith("+xml"):
            return self._metin(y)
        return self._simge()

    def _resim(self, yol, not_=None):
        try:
            pb = GdkPixbuf.Pixbuf.new_from_file_at_scale(yol, self.gen - 24, self.yuk - 90, True)
        except GLib.Error:
            return self._simge()
        self.alan.pack_start(Gtk.Image.new_from_pixbuf(pb), True, True, 0)
        if not_:
            n = Gtk.Label(label=not_)
            n.get_style_context().add_class("bilgi")
            self.alan.pack_start(n, False, False, 4)

    def _metin(self, yol):
        try:
            with open(yol, encoding="utf-8", errors="replace") as f:
                icerik = f.read(200_000)
        except OSError:
            return self._simge()
        tv = Gtk.TextView(editable=False, monospace=True, wrap_mode=Gtk.WrapMode.WORD_CHAR,
                          left_margin=10, right_margin=10, top_margin=8)
        tv.get_style_context().add_class("metin")
        tv.get_buffer().set_text(icerik)
        kay = Gtk.ScrolledWindow()
        kay.add(tv)
        self.alan.pack_start(kay, True, True, 0)

    def _klasor(self):
        try:
            ogeler = sorted(os.listdir(self.yol), key=str.lower)
        except OSError:
            ogeler = []
        liste = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
        for ad in ogeler[:300]:
            tam = os.path.join(self.yol, ad)
            satir = Gtk.Box(spacing=8, margin=4)
            simge = "folder" if os.path.isdir(tam) else Gio.content_type_get_generic_icon_name(tur_bul(tam)[0]) or "text-x-generic"
            satir.pack_start(Gtk.Image.new_from_icon_name(simge, Gtk.IconSize.MENU), False, False, 0)
            satir.pack_start(Gtk.Label(label=ad, xalign=0), True, True, 0)
            liste.add(satir)
        kay = Gtk.ScrolledWindow()
        kay.add(liste)
        self.alan.pack_start(kay, True, True, 0)

    def _simge(self):
        simge = Gio.content_type_get_icon(self.tur)
        resim = Gtk.Image.new_from_gicon(simge, Gtk.IconSize.DIALOG)
        resim.set_pixel_size(160)
        self.alan.pack_start(resim, True, True, 0)

    # --- tuşlar ---
    def _tus(self, _w, olay):
        if olay.keyval in (Gdk.KEY_space, Gdk.KEY_Escape):
            self.destroy()
            return True
        if olay.keyval in (Gdk.KEY_Return, Gdk.KEY_KP_Enter):
            self._ac()
            return True
        return False

    def _ac(self):
        subprocess.Popen(["xdg-open", self.yol], start_new_session=True)
        self.destroy()

    def _kapan(self, *_):
        subprocess.run(["rm", "-rf", self.gecici])
        Gtk.main_quit()


def main():
    if len(sys.argv) < 2 or not os.path.exists(sys.argv[1]):
        sys.exit("Kullanım: mranduvos-hizli-bak <dosya>")
    HizliBak(os.path.abspath(sys.argv[1]))
    Gtk.main()


if __name__ == "__main__":
    main()
