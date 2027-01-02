#!/usr/bin/env python3
"""Bilgi bankası bulma ölçümü: sorular.json'daki her soru (eğitim + sınav) doğru konuyu ilk 3'te buluyor mu,
doğru konu ilk sırada mı. Bilig'in doğruluğu modelden önce buna bağlı; Denetim eşiği aşağıda.
Kullanım: bulma.py [--ayrinti]"""
import json
import os
import sys

DEPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAY = os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/share/mranduvos")
os.environ.setdefault("MRANDUVOS_PAYLASIM", PAY)
sys.path.insert(0, os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/lib/mranduvos"))
import bilig_bilgi  # noqa: E402

ESIK_UC, ESIK_BIR = 0.93, 0.80
kb = {b["anahtar"][0]: b for b in json.load(open(os.path.join(PAY, "bilig", "bilgi.json"), encoding="utf-8"))["bilgiler"]}
s = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sorular.json"), encoding="utf-8"))
top = uc = bir = 0
kacan = []
for ad, k in s["konular"].items():
    hedef = {kb[ad]["tr"], kb[ad]["en"]}
    for dil, qs in (("tr", k["tr"] + [k["sinav"]]), ("en", k["en"])):
        for q in qs:
            top += 1
            r = [t for t, _ in bilig_bilgi.ara(q, dil=dil)]
            uc += any(t in hedef for t in r)
            bir += bool(r) and r[0] in hedef
            if not any(t in hedef for t in r):
                kacan.append(f"{ad}: {q}")
print(f"bulma: ilk 3'te {uc}/{top} (%{100*uc/top:.0f}), ilk sırada {bir}/{top} (%{100*bir/top:.0f})")
if "--ayrinti" in sys.argv:
    print("\n".join(kacan))
sys.exit(0 if uc / top >= ESIK_UC and bir / top >= ESIK_BIR else 1)
