#!/usr/bin/env python3
"""Hangi ürün hangi commit'ten paketlenecek (oyunlar.yml çağırır).

Kural: MrAnduvOS mağazası dalın ucunu değil, Emre'nin TestFlight'ta "tamam" dediği commit'i dağıtır.
Kayıt onay.json'dadır ve yalnız Emre'nin sözüyle değişir: commit, sürüm, TestFlight derlemesi, tarih.

- Yayındaki paket onaylanan commit'ten ilerideyse geri düşürülmez; onay ona yetişene kadar olduğu gibi kalır.
- onay.json'da satırı olmayan ürün (TestFlight'ta olmayanlar) yayındaki commit'inde durur.
- İkisi de yoksa ürün paketlenmez.

Kullanım: karar.py <oyunlar.json> <onay.json> <yayındaki oyunlar-surum.json>
Çıktı (sekmeyle): anahtar  depo  dizin  yapi  km3  commit
"""
import json
import re
import subprocess
import sys


def durum(depo, onay, yayin):
    """GitHub'a göre yayındaki commit onaylananın neresinde: ahead, behind, identical, diverged."""
    s = subprocess.run(['gh', 'api', f'repos/emreanduv/{depo}/compare/{onay}...{yayin}', '--jq', '.status'],
                       capture_output=True, text=True)
    return s.stdout.strip() if s.returncode == 0 else 'okunamadı'


def sec(depo, onay, yayin, sor=durum):
    """(commit, açıklama); commit boşsa ürün paketlenmez."""
    if not onay:
        return (yayin, 'onay kaydı yok, yayındaki kalır') if yayin else ('', 'onay kaydı da yayını da yok')
    if not yayin or onay.startswith(yayin):
        return onay, 'onaylanan'
    d = sor(depo, onay, yayin)
    if d == 'ahead':
        return yayin, 'yayındaki daha yeni, geri düşürülmez'
    if d in ('behind', 'diverged', 'identical'):
        return onay, 'onaylanan'
    return yayin, f'karşılaştırma {d}, yayındaki kalır'


def main():
    oyunlar = json.load(open(sys.argv[1], encoding='utf-8'))['oyunlar']
    onaylar = json.load(open(sys.argv[2], encoding='utf-8'))
    try:
        yayinlar = json.load(open(sys.argv[3], encoding='utf-8'))
    except FileNotFoundError:
        yayinlar = {}
    hata = [f'{k}: oyunlar.json\'da yok' for k in onaylar if k not in {o['anahtar'] for o in oyunlar}]
    for k, v in onaylar.items():
        if not re.fullmatch(r'[0-9a-f]{40}', v.get('commit', '')):
            hata.append(f'{k}: commit 40 haneli olmalı')
        hata += [f'{k}: {a} boş' for a in ('surum', 'derleme', 'tarih') if not v.get(a)]
    if hata:
        sys.exit('::error::onay.json: ' + '; '.join(hata))
    for o in oyunlar:
        k = o['anahtar']
        yayin = yayinlar.get(k, '').split('+')[0]
        commit, neden = sec(o['repo'], onaylar.get(k, {}).get('commit', ''), yayin)
        print(f'{k}: {commit[:12] or "-"} ({neden})', file=sys.stderr)
        if not commit:
            print(f'::warning::{k}: {neden}, atlandı', file=sys.stderr)
            continue
        # boş alan "-" yazılır: sekme IFS'de boş alanlar birleşip kayardı
        print('\t'.join([k, o['repo'], o['dizin'], o['yapi'] or '-', 'km3' if o.get('km3') else '-', commit]))


if __name__ == '__main__':
    main()
