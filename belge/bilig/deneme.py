#!/usr/bin/env python3
"""Bilig Faz 0: bir GGUF modeli llama-server ile 50 soruluk sette dener.
Kullanım: deneme.py <llama-server> <model.gguf> <ad> <çıktı.json>
Hız (saniyede belirteç), ilk belirteç süresi, bellek ve cevaplar yazılır; Türkçe kalite cevaplar okunarak değerlendirilir."""
import datetime, json, os, subprocess, sys, time, urllib.request

sunucu, model, ad, cikti = sys.argv[1:5]
kok = os.path.dirname(os.path.abspath(__file__))
sorular = json.load(open(os.path.join(kok, "deneme-sorulari.json"), encoding="utf-8"))
# Ürünün kendi yönergesi: temel metin + tarih + hesap aracı + bilgi bankası (bilig_bilgi.py)
depo = os.path.dirname(os.path.dirname(kok))
os.environ["MRANDUVOS_PAYLASIM"] = os.path.join(depo, "paketler/mranduvos-karsilama/usr/share/mranduvos")
sys.path.insert(0, os.path.join(depo, "paketler/mranduvos-karsilama/usr/lib/mranduvos"))
import bilig_bilgi  # noqa: E402
baglam = open(os.path.join(os.environ["MRANDUVOS_PAYLASIM"], "bilig", "baglam.md"), encoding="utf-8").read()
SIMDI = datetime.datetime(2026, 12, 30, 14, 0)  # sonuçlar karşılaştırılabilsin diye sabit gün
PORT = 18923
p = subprocess.Popen([sunucu, "-m", model, "--host", "127.0.0.1", "--port", str(PORT), "-c", "4096",
                      "-t", str(os.cpu_count() or 2), "--jinja"], stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)
try:
    for _ in range(600):
        try:
            if json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=2)).get("status") == "ok":
                break
        except Exception:
            time.sleep(1)
    else:
        sys.exit("sunucu açılmadı")
    sonuc = []
    for s in sorular:
        istek = {"messages": [{"role": "system", "content": bilig_bilgi.yonerge(baglam, s["soru"], simdi=SIMDI)}, {"role": "user", "content": s["soru"]}],
                 "max_tokens": 320, "temperature": 0.3, "chat_template_kwargs": {"enable_thinking": False}}
        t0 = time.time()
        r = json.load(urllib.request.urlopen(urllib.request.Request(
            f"http://127.0.0.1:{PORT}/v1/chat/completions", json.dumps(istek).encode(),
            {"Content-Type": "application/json"}), timeout=600))
        sure = time.time() - t0
        zam = r.get("timings", {})
        sonuc.append({**s, "cevap": r["choices"][0]["message"]["content"], "sure_sn": round(sure, 2),
                      "belirtec_sn": round(zam.get("predicted_per_second", 0), 2),
                      "okuma_sn": round(zam.get("prompt_per_second", 0), 2)})
        print(f"{ad} {s['no']:02d} {sure:5.1f} sn {sonuc[-1]['belirtec_sn']} b/sn", flush=True)
    rss = 0
    try:
        rss = int(next(l for l in open(f"/proc/{p.pid}/status") if l.startswith("VmHWM")).split()[1]) // 1024
    except Exception:
        pass
    hiz = sorted(x["belirtec_sn"] for x in sonuc)
    json.dump({"model": ad, "dosya": os.path.basename(model), "boyut_mb": os.path.getsize(model) // 2**20,
               "bellek_tepe_mb": rss, "ortanca_belirtec_sn": hiz[len(hiz) // 2], "cekirdek": os.cpu_count(),
               "cevaplar": sonuc}, open(cikti, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
finally:
    p.terminate()
