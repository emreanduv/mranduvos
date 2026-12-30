#!/usr/bin/env python3
"""Bilig ince ayar verisi (Faz 4): sorular.json + bilgi.json → egitim.jsonl ve sinav.jsonl.

Her örnek, ürünün gerçekte modele verdiği biçimdedir: sistem yönergesi (baglam.md + bilig_bilgi.yonerge:
tarih, hesap aracı, bilgi bankası satırları), kişinin sorusu ve beklenen kısa, kaynaklı cevap. Böylece model
yeni bir bilgi ezberlemez; yönergedeki bilgiyi doğru, kısa ve uydurmadan kullanmayı öğrenir (bilgi bankası
değişince yeniden eğitim gerekmez). Sınav soruları eğitime girmez.

Kullanım: veri.py <çıktı dizini>
"""
import datetime
import json
import os
import sys

DEPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAY = os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/share/mranduvos")
os.environ.setdefault("MRANDUVOS_PAYLASIM", PAY)
sys.path.insert(0, os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/lib/mranduvos"))
import bilig_bilgi  # noqa: E402

SIMDI = datetime.datetime(2026, 12, 30, 14, 0)
BILMIYORUM = {
    "tr": "Bunu bilemem: internete erişimim yok ve bilgi bankamda bu konu yok. Güncel bilgi için resmî kaynağa bak "
          "(Uygulamalar → Türkiye grubunda e-Devlet, TÜİK, Meteoroloji gibi). Kişisel bilgilerini (şifre, numara) bilmem ve tutmam.",
    "en": "I can't know that: I have no internet access and it isn't in my knowledge base. Check an official source "
          "(Apps → Türkiye: e-Devlet, TÜİK, Meteoroloji). I don't know or keep personal details such as passwords or numbers.",
}


def cevap(bilgi, dil):
    """Bilgi bankası satırından kısa, kaynaklı cevap."""
    metin = bilgi[dil].strip()
    kaynak = bilgi.get("kaynak")
    if kaynak and kaynak not in metin:
        metin += (" Kaynak: " if dil == "tr" else " Source: ") + kaynak + "."
    return metin


def ornek(baglam, soru, dil, hedef):
    return {"messages": [
        {"role": "system", "content": bilig_bilgi.yonerge(baglam, soru, dil, SIMDI)},
        {"role": "user", "content": soru},
        {"role": "assistant", "content": hedef}]}


def uret():
    baglam = open(os.path.join(PAY, "bilig", "baglam.md"), encoding="utf-8").read()
    banka = json.load(open(os.path.join(PAY, "bilig", "bilgi.json"), encoding="utf-8"))["bilgiler"]
    konular = {b["anahtar"][0]: b for b in banka}
    sorular = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sorular.json"), encoding="utf-8"))
    egitim, sinav, eksik = [], [], []
    for ad, s in sorular["konular"].items():
        b = konular.get(ad)
        if not b:
            eksik.append(ad)
            continue
        for dil in ("tr", "en"):
            for q in s.get(dil, []):
                egitim.append(ornek(baglam, q, dil, cevap(b, dil)))
        sinav.append({"soru": s["sinav"], "dil": "tr", "olmali": s["olmali"], "konu": ad})
    bm = sorular["bilmiyorum"]
    for dil in ("tr", "en"):
        for q in bm.get(dil, []):
            egitim.append(ornek(baglam, q, dil, BILMIYORUM[dil]))
    sinav.append({"soru": bm["sinav"], "dil": "tr", "olmali": bm["olmali"], "konu": "bilmiyorum"})
    kapsanmayan = sorted(set(konular) - set(sorular["konular"]))
    return egitim, sinav, eksik, kapsanmayan


def main():
    cikti = sys.argv[1] if len(sys.argv) > 1 else "."
    egitim, sinav, eksik, kapsanmayan = uret()
    if eksik:
        sys.exit(f"sorular.json'da bilgi.json'da olmayan konu: {', '.join(eksik)}")
    if kapsanmayan:
        sys.exit(f"bilgi.json'daki şu konuların sorusu yok (sorular.json'a ekle): {', '.join(kapsanmayan)}")
    egitim_sorulari = {o["messages"][1]["content"] for o in egitim}
    if any(s["soru"] in egitim_sorulari for s in sinav):
        sys.exit("bir sınav sorusu eğitimde de var")
    os.makedirs(cikti, exist_ok=True)
    for ad, veri in (("egitim.jsonl", egitim), ("sinav.jsonl", sinav)):
        with open(os.path.join(cikti, ad), "w", encoding="utf-8") as f:
            for o in veri:
                f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(f"eğitim: {len(egitim)} örnek, sınav: {len(sinav)} soru → {cikti}")


if __name__ == "__main__":
    main()
