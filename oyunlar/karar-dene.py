#!/usr/bin/env python3
"""karar.py kuralının denemesi (internet istemez) ve onay.json'un biçim denetimi."""
import importlib.util
import json
import os
import re

BURA = os.path.dirname(os.path.abspath(__file__))
tanim = importlib.util.spec_from_file_location('karar', os.path.join(BURA, 'karar.py'))
karar = importlib.util.module_from_spec(tanim)
tanim.loader.exec_module(karar)

ONAY, YAYIN = 'a' * 40, 'b' * 12
for ad, onay, yayin, github, beklenen in [
    ('onay ileride: onaylanan çıkar', ONAY, YAYIN, 'behind', ONAY),
    ('yayındaki ileride: geri düşmez', ONAY, YAYIN, 'ahead', YAYIN),
    ('ayrı dallar: onaylanan çıkar', ONAY, YAYIN, 'diverged', ONAY),
    ('GitHub okunamadı: yayındaki kalır', ONAY, YAYIN, 'okunamadı', YAYIN),
    ('aynı commit', ONAY, 'a' * 12, 'sorulmamalı', ONAY),
    ('kayıt yok: yayındaki kalır', '', YAYIN, 'sorulmamalı', YAYIN),
    ('ilk paket', ONAY, '', 'sorulmamalı', ONAY),
    ('ne kayıt ne yayın: paketlenmez', '', '', 'sorulmamalı', ''),
]:
    cikan = karar.sec('depo', onay, yayin, lambda *_: github)[0]
    assert cikan == beklenen, f'{ad}: {cikan!r}'

anahtarlar = {o['anahtar'] for o in json.load(open(f'{BURA}/oyunlar.json', encoding='utf-8'))['oyunlar']}
for k, v in json.load(open(f'{BURA}/onay.json', encoding='utf-8')).items():
    assert k in anahtarlar, f'{k}: oyunlar.json\'da yok'
    assert re.fullmatch('[0-9a-f]{40}', v['commit']) and v['surum'] and v['derleme'], k
    assert re.fullmatch(r'\d{4}-\d\d-\d\d', v['tarih']), k
print('oyun onay kaydı: tamam')
