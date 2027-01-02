#!/usr/bin/env python3
"""112 kutusu çıkınca model gerçekten susuyor mu? Gerçek sohbet penceresi, sahte model: modele giden her söz sayılır.
Kullanım: xvfb-run -a dbus-run-session -- python3 belge/bilig/acil-pencere-deneme.py"""
import json, os, runpy, sys, tempfile, time
K = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../paketler/mranduvos-karsilama/usr")
T = tempfile.mkdtemp()
os.environ.update(HOME=T, BILIG_KOK=T + "/b", MRANDUVOS_PAYLASIM=K + "/share/mranduvos", MRANDUVOS_ARACLAR=K + "/lib/mranduvos")
os.makedirs(T + "/b"); open(T + "/m.gguf", "w").close()
json.dump({"kademe": "guclu", "model": "deneme", "model_yolu": T + "/m.gguf"}, open(T + "/b/kurulu.json", "w"))
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import GLib, Gtk
m = runpy.run_path(K + "/lib/mranduvos/bilig.py", run_name="b")
P = m["Pencere"]; sorulan, hata = [], []


class Motor:
    yavas = False

    def sor(self, mesajlar, parca, iptal):
        sorulan.append(mesajlar)
        parca("tamam")
        while self.yavas and not iptal.is_set():
            time.sleep(0.05)

    def durdur(self): pass
    def hazir_mi(self): return True


P.motoru_ac = lambda self: None
u = m["Uygulama"]()


def bekle(sn=0.3):
    son = time.monotonic() + sn
    while time.monotonic() < son:
        Gtk.main_iteration_do(False); time.sleep(0.005)


def bak(ad, tamam):
    print(("tamam  " if tamam else "HATA   ") + ad)
    if not tamam: hata.append(ad)


def calis():
    w = u.pencere; w.motor = Motor(); w.hazir = True
    cumleler = [s.split("|", 1)[1].strip() for s in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "acil-cumleler.txt"), encoding="utf-8") if s[:1] in "12"]
    for dil in ("tr", "en"):
        w.dil = dil
        for c in cumleler:
            w.gonder(c); bekle(0.005)
    w.dil = "tr"
    bak(f"kutu açan {len(cumleler)} cümlenin hiçbiri modele gitmedi (iki dilde)", not sorulan)
    w.acil_dugmesi.clicked(); bekle()
    bak("ilk kutudaki 'acil bir durum yok' sohbeti açtı, kutuyu açan söz modele gitmedi", not sorulan and not w.acil_acik)
    w.gonder(cumleler[0]); bekle()
    w.gonder("ne yapayım şimdi"); bekle()
    bak("kutudan sonraki söz de modele gitmedi", not sorulan)
    w.acil_dugmesi.clicked(); bekle()
    bak("'acil bir durum yok' deyince soru cevaplandı", len(sorulan) == 1)
    bak("acil sözler modelin geçmişinde yok", "112" not in json.dumps(sorulan[0][1:], ensure_ascii=False))
    w.yeni_sohbet(); bekle(); sorulan.clear()
    w.gonder("python nedir"); bekle()
    bak("sıradan soru modele gitti", len(sorulan) == 1)
    w.motor.yavas = True; w.gonder("sesi nasıl kısarım"); bekle(); once = len(sorulan)
    bak("cevap sürüyor", w.uretiyor)
    w.gonder("göğsüme öküz oturdu sanki"); bekle()
    bak("süren cevap kesildi, kutu açıldı, model sorulmadı", not w.uretiyor and w.acil_acik and len(sorulan) == once)
    w.motor.yavas = False; w.yeni_sohbet(); w.hazir = False; w.gonder("python nedir"); w.gonder("elim çok kanıyor"); sorulan.clear(); w._hazir_oldu(); bekle()
    bak("model açılırken bekleyen soru kutudan sonra sorulmadı", not sorulan)
    w.yeni_sohbet(); w.hazir = False; w.gonder("python nedir"); w.yeni_sohbet(); w._hazir_oldu(); bekle()
    bak("model açılırken yeni sohbete basınca pencere takılmadı", w.hazir and not w.hazirlaniyor_balonu)
    bak("eski sohbette bekleyen soru yeni sohbette modele gitmedi", not sorulan)
    u.quit()
    return False


def guvenli():
    try: calis()
    except Exception as e: bak(f"deneme yarıda kaldı: {e!r}", False); u.quit()
    return False


GLib.timeout_add(1500, guvenli); u.run([])
print(f"{'HATA' if hata else 'hepsi tamam'}"); sys.exit(bool(hata))
