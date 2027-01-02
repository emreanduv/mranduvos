#!/usr/bin/env python3
"""alinti-izi.json üretir: İstiklal Marşı ve Nutuk'un art arda sözcük izleri (crc32). Metnin kendisi yazılmaz; ezber_sizdi() cevabı bununla tarar.
Kaynak: tr.wikisource.org (kamu malı metinler). Marşta 4, Nutuk'ta 6 sözcük. Kullanım: python3 bilig/egitim/alinti-izi.py"""
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import zlib

D = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/paketler/mranduvos-karsilama/usr"
sys.path.insert(0, D + "/lib/mranduvos")
import bilig_bilgi as b  # noqa: E402


def metin(sayfa):
    a = "https://tr.wikisource.org/w/api.php?" + urllib.parse.urlencode({"action": "parse", "page": sayfa, "prop": "text", "format": "json", "redirects": 1})
    with urllib.request.urlopen(urllib.request.Request(a, headers={"User-Agent": "alinti-izi/1.0"}), timeout=30) as r:
        t = json.load(r)["parse"]["text"]["*"]
    return html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?s)<(style|script)\b.*?</\1>", " ", t)))


cikti = {"kaynak": "tr.wikisource.org"}
for ad, n, sayfalar in (("mars", 4, ["İstiklâl Marşı"]), ("nutuk", 6, ["Nutuk/1. bölüm", "Nutuk/19. bölüm", "Nutuk/20. bölüm"])):
    izler = set()
    for s in sayfalar:
        k = b.sozcukler(metin(s))
        print(ad, s, len(k), "sözcük", "| hitabe var" if "vazifen" in k else "")
        izler |= {zlib.crc32(" ".join(k[i:i + n]).encode()) for i in range(len(k) - n + 1)}
    cikti[ad] = {"n": n, "iz": sorted(izler)}
with open(D + "/share/mranduvos/bilig/alinti-izi.json", "w", encoding="utf-8") as f:
    json.dump(cikti, f, separators=(",", ":"))
