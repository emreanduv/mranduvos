#!/bin/bash
# 112 satırı küçük ekranda, sohbet sayfasında gerçekten görünüyor mu? Üç ekran boyu, gerçek pencere yöneticisi (xfwm4), altta 32 piksellik panel yeri.
# Kendi oturum veri yolunda çalışır: açık olan Bilig penceresine karışmaz.
# Kullanım: bilig-pencere-deneme.sh <paket kökü>   (karsilama paketinin açılmış ya da depodaki hâli)
set -uo pipefail
K="$(cd "$1" && pwd)"; T="$(mktemp -d)"; export HOME="$T" BILIG_KOK="$T/b" MRANDUVOS_PAYLASIM="$K/usr/share/mranduvos" MRANDUVOS_ARACLAR="$K/usr/lib/mranduvos" BILIG_PY="$K/usr/lib/mranduvos/bilig.py"
mkdir -p "$BILIG_KOK"; : > "$T/m.gguf"; hata=0
printf '{"kademe": "guclu", "model": "deneme", "model_yolu": "%s"}\n' "$T/m.gguf" > "$BILIG_KOK/kurulu.json"
cat > "$T/d.py" <<'PY'
import ctypes, os, runpy, subprocess, sys
import gi
gi.require_version("Gtk", "3.0"); gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GLib, Gtk
kod = []
panel = Gtk.Window(type_hint=Gdk.WindowTypeHint.DOCK); ekran = Gdk.Screen.get_default(); W, H = ekran.get_width(), ekran.get_height()
panel.set_default_size(W, 32); panel.move(0, H - 32); panel.realize()
xid = ctypes.CDLL("libgdk-3.so.0").gdk_x11_window_get_xid
xid.argtypes = [ctypes.c_void_p]; xid.restype = ctypes.c_ulong
subprocess.run(["xprop", "-id", str(xid(hash(panel.get_window()))), "-f", "_NET_WM_STRUT", "32c", "-set", "_NET_WM_STRUT", "0, 0, 0, 32"], check=True)
panel.show_all()


def basla():
    alan = Gdk.Display.get_default().get_monitor(0).get_workarea()
    m = runpy.run_path(os.environ["BILIG_PY"], run_name="b")
    m["Pencere"].motoru_ac = lambda self: None  # model yok; pencere kurulu sanıp kendi sohbet sayfasını açar
    u = m["Uygulama"]()

    def bul(k):
        if isinstance(k, Gtk.Label) and "112" in k.get_text() and k.get_style_context().has_class("acil-satir"):
            return k
        for c in (k.get_children() if isinstance(k, Gtk.Container) else []):
            if (r := bul(c)):
                return r

    def bak():
        w = u.pencere
        s = bul(w)
        if not hasattr(w, "akis"):
            kod.append("sohbet sayfası açılmadı, deneme geçersiz")
        elif not s:
            kod.append("sohbet sayfasında 112 satırı yok")
        elif not s.get_mapped() or s.get_opacity() < 1:
            kod.append("112 satırı gizli")
        else:
            _, _, y = w.get_window().get_origin()
            _, sy = s.translate_coordinates(w, 0, 0)
            alt = y + sy + s.get_allocated_height()
            print(f"  ekran {W}x{H}, çalışma alanı {alan.height}, satırın altı {alt}")
            if H - alan.height < 32:
                kod.append("panel yeri ayrılmadı, deneme geçersiz")
            if alt > alan.y + alan.height or y + sy < 0:
                kod.append("112 satırı ekranın dışında")
        u.quit()
        return False

    GLib.timeout_add(2500, bak); u.run([]); Gtk.main_quit()
    return False


GLib.timeout_add(1500, basla); Gtk.main()
print("  HATA " + "; ".join(kod) if kod else "  tamam"); sys.exit(bool(kod))
PY
for b in 1366x768 1280x800 1024x600; do
  # shellcheck disable=SC2016
  timeout 60 dbus-run-session -- xvfb-run -a -s "-screen 0 ${b}x24" sh -c 'xfwm4 --compositor=off >/dev/null 2>&1 & sleep 2; python3 "$0"; k=$?; kill %1 2>/dev/null; exit $k' "$T/d.py" 2>"$T/hata" || { hata=1; tail -n 5 "$T/hata"; echo "  $b: KUSUR"; }
done
rm -rf "$T"
[ $hata = 0 ] && echo "112 satırı: üç ekranda da görünüyor"
exit $hata
