#!/usr/bin/env python3
"""Bilig sınavı (Faz 4): ayrılmış sınav sorularını (sinav.jsonl, eğitimde hiç görülmedi) ürünün kendi yoluyla sorar
ve cevapta beklenen parçalardan biri var mı bakar. İnce ayarlı model ancak eski modelden iyi ya da eşitse yayına girer.

Kullanım: sinav.py <motor dizini> <model.gguf> <sinav.jsonl> [--esik 0.8] [--json sonuc.json]
Çıkış: başarı oranı eşiğin altındaysa 1."""
import argparse
import datetime
import json
import os
import re
import sys
import threading
import time

DEPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault("MRANDUVOS_PAYLASIM", os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/share/mranduvos"))
sys.path.insert(0, os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/lib/mranduvos"))
import bilig_bilgi  # noqa: E402
from bilig_motor import Motor  # noqa: E402

SIMDI = datetime.datetime(2026, 12, 30, 14, 0)


def main():
    a = argparse.ArgumentParser()
    a.add_argument("motor")
    a.add_argument("model")
    a.add_argument("sinav")
    a.add_argument("--esik", type=float, default=0.8)
    a.add_argument("--json")
    s = a.parse_args()
    baglam = open(os.path.join(os.environ["MRANDUVOS_PAYLASIM"], "bilig", "baglam.md"), encoding="utf-8").read()
    sorular = [json.loads(l) for l in open(s.sinav, encoding="utf-8") if l.strip()]
    m = Motor({"motor": os.path.abspath(s.motor), "model_yolu": os.path.abspath(s.model), "baglam": 4096}, gpu=False)
    m.baslat()
    sonuc = []
    try:
        for _ in range(600):
            if m.hazir_mi():
                break
            if not m.yasiyor():
                sys.exit("motor kapandı")
            time.sleep(1)
        else:
            sys.exit("motor açılmadı")
        for q in sorular:
            dil = q.get("dil", "tr")
            kesin = bilig_bilgi.araclar(q["soru"], simdi=SIMDI, dil=dil)
            parcalar = list(kesin)
            if not kesin:  # ürün gibi: hesap aracı cevap verdiyse model hiç sorulmaz
                m.sor([{"role": "system", "content": bilig_bilgi.yonerge(baglam, q["soru"], dil, SIMDI)},
                       {"role": "user", "content": q["soru"]}], parcalar.append, threading.Event())
            cevap = re.sub(r"\s+", " ", "".join(parcalar)).strip()
            ok = any(p.lower() in cevap.lower() for p in q["olmali"])
            sonuc.append({"konu": q.get("konu"), "soru": q["soru"], "dogru": ok, "cevap": cevap[:400]})
            print(f"{'tamam' if ok else 'HATA '} [{q.get('konu')}] {q['soru']} → {cevap[:140]}", flush=True)
    finally:
        m.durdur()
    oran = sum(r["dogru"] for r in sonuc) / max(1, len(sonuc))
    print(f"sınav: {sum(r['dogru'] for r in sonuc)}/{len(sonuc)} (%{100 * oran:.0f}), eşik %{100 * s.esik:.0f}")
    if s.json:
        with open(s.json, "w", encoding="utf-8") as f:
            json.dump({"oran": oran, "sonuc": sonuc}, f, ensure_ascii=False, indent=1)
    sys.exit(0 if oran >= s.esik else 1)


if __name__ == "__main__":
    main()
