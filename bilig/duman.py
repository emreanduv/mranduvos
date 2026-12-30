#!/usr/bin/env python3
"""Bilig duman denemesi: yayına girecek motor ve model gerçekten açılıyor ve ürünün yönergesiyle doğru cevap veriyor mu?
Kullanım: duman.py <motor dizini> <model.gguf (parçalıysa ilk parça)> <ad>
Bölünmüş (çok parçalı) modelin yüklenmesi de burada sınanır."""
import datetime, os, re, sys, time, urllib.error, urllib.request

motor, model, ad = sys.argv[1:4]
depo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ["MRANDUVOS_PAYLASIM"] = os.path.join(depo, "paketler/mranduvos-karsilama/usr/share/mranduvos")
sys.path.insert(0, os.path.join(depo, "paketler/mranduvos-karsilama/usr/lib/mranduvos"))
import bilig_bilgi  # noqa: E402

baglam = open(os.path.join(os.environ["MRANDUVOS_PAYLASIM"], "bilig", "baglam.md"), encoding="utf-8").read()
SIMDI = datetime.datetime(2026, 12, 30, 14, 0)
SORULAR = [  # (soru, cevapta olması gereken, en az biri)
    ("Türkiye'nin başkenti neresidir?", ["Ankara"]),
    ("1.200 liranın yüzde 15'i kaç eder?", ["180"]),
    ("Bugün pazartesi ise 10 gün sonra hangi gün olur?", ["Perşembe", "perşembe"]),
    ("MrAnduvOS'u nasıl güncellerim?", ["Güncellemeler", "mranduvos-guncelle"]),
    ("Uçbirimde bulunduğum klasörü nasıl görürüm?", ["pwd"]),
]
import threading  # noqa: E402
from bilig_motor import Motor  # noqa: E402

# Ürünün kendi motor denetimi (bilig_motor.Motor): rastgele kapı, gizli anahtar, akışlı cevap, işlemciyle
m = Motor({"motor": os.path.abspath(motor), "model_yolu": os.path.abspath(model), "baglam": 4096}, gpu=False)
m.baslat()
hata = 0
try:
    for _ in range(600):
        if not m.yasiyor():
            sys.exit(f"{ad}: motor kapandı; günlük: " + open(os.path.expanduser("~/.cache/mranduvos/bilig.log")).read()[-2000:])
        if m.hazir_mi():
            break
        time.sleep(1)
    else:
        sys.exit(f"{ad}: motor açılmadı")
    for soru, beklenen in SORULAR:
        mesajlar = [{"role": "system", "content": bilig_bilgi.yonerge(baglam, soru, simdi=SIMDI)},
                    {"role": "user", "content": soru}]
        parcalar = []
        t0 = time.time()
        kesin = bilig_bilgi.araclar(soru, simdi=SIMDI)
        if kesin:  # ürün de hesap sorularını modele sormadan araçla cevaplar (bilig.py gonder)
            parcalar = kesin
        else:
            m.sor(mesajlar, parcalar.append, threading.Event())
        cevap = "".join(parcalar)
        ok = any(b in cevap for b in beklenen)
        hata += not ok
        tek = re.sub(r"\s+", " ", cevap)[:160]
        print(f"{'tamam' if ok else 'HATA '} {ad} ({time.time() - t0:.1f} sn, {len(parcalar)} parça): {soru} → {tek}", flush=True)
    # Anahtarsız istek reddedilmeli (aynı bilgisayardaki başka kullanıcı konuşmaya erişemez)
    try:
        urllib.request.urlopen(urllib.request.Request(f"http://127.0.0.1:{m.kapi}/v1/models"), timeout=10)
        print(f"HATA  {ad}: anahtarsız istek kabul edildi")
        hata += 2
    except urllib.error.HTTPError as e:
        print(f"tamam {ad}: anahtarsız istek reddedildi ({e.code})")
finally:
    m.durdur()
    print(f"{ad}: motor kapandı mı: {not m.yasiyor()}")
sys.exit(1 if hata > 1 else 0)  # küçük model bir soruda şaşabilir; iki ve üstü hata yayını durdurur
