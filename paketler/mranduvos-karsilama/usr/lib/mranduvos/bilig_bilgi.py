"""Bilig'in yerel araçları: hesap, gün hesabı ve MrAnduvOS bilgi bankası.

Model hesapta ve gün saymada yanılabildiği için (Faz 0 denemesi: "Pazartesi + 10 gün = cuma")
bunları model değil bu dosya yapar; sonuç yönergeye "kesin bilgi" olarak eklenir.
Bilgi bankası: bilgi.json (MrAnduvOS ve temel Linux) + uygulamalar.json (Uygulama Merkezi).
Arama anahtar kelimeyle yapılır, ek model gerekmez. GTK'ya bağlı değildir (denetimde ayrıca sınanır).
"""
import ast
import datetime
import json
import operator
import os
import re

PAYLASIM = os.environ.get("MRANDUVOS_PAYLASIM", "/usr/share/mranduvos")

GUNLER = {"tr": ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"],
          "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
AYLAR = {"tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
                "Kasım", "Aralık"],
         "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                "November", "December"]}


def kucuk(metin):
    """Türkçe küçük harf (I → ı, İ → i)."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def tarih_yaz(gun, dil="tr"):
    return f"{gun.day} {AYLAR[dil][gun.month - 1]} {gun.year} {GUNLER[dil][gun.weekday()]}"


def sayi_oku(metin, dil="tr"):
    """'1.200' → 1200, '1.200,5' → 1200.5, '12,5' → 12.5, '3.75' → 3.75; İngilizcede '1,250.5' → 1250.5"""
    s = metin.strip().rstrip(".,")
    if dil == "en":
        return float(s.replace(",", "")) if re.fullmatch(r"\d{1,3}(,\d{3})+(\.\d+)?|\d+(\.\d+)?", s) else sayi_oku(s)
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    elif s.count(".") >= 1 and all(len(p) == 3 for p in s.split(".")[1:]):
        s = s.replace(".", "")
    return float(s)


def sayi_yaz(deger, dil="tr"):
    if abs(deger - round(deger)) < 1e-9:
        metin = f"{int(round(deger)):,}"
    else:
        metin = f"{deger:,.4f}".rstrip("0").rstrip(".")
    if dil == "tr":
        metin = metin.replace(",", "§").replace(".", ",").replace("§", ".")
    return metin


ISLEM = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def _hesapla(dugum):
    if isinstance(dugum, ast.Expression):
        return _hesapla(dugum.body)
    if isinstance(dugum, ast.Constant) and isinstance(dugum.value, (int, float)):
        return dugum.value
    if isinstance(dugum, ast.BinOp) and type(dugum.op) in ISLEM:
        sag = _hesapla(dugum.right)
        if isinstance(dugum.op, ast.Div) and sag == 0:
            raise ValueError("sıfıra bölme")
        return ISLEM[type(dugum.op)](_hesapla(dugum.left), sag)
    if isinstance(dugum, ast.UnaryOp) and isinstance(dugum.op, (ast.USub, ast.UAdd)):
        d = _hesapla(dugum.operand)
        return -d if isinstance(dugum.op, ast.USub) else d
    raise ValueError("desteklenmeyen işlem")


SAYI = r"\d[\d.,]*\d|\d"
YUZDE = [
    # "1.200 liranın yüzde 15'i", "1200'ün %15'i", "1200 TL'nin %18'i"
    re.compile(rf"({SAYI})\s*(?:tl|lira|₺|dolar|euro|avro|\$|€)?\s*'?\s*(?:n?[iıuü]n)?\s*(?:yüzde\s*|%\s*)({SAYI})"),
    # "15% of 1200", "%15 of 1,200"
    re.compile(rf"%?\s*({SAYI})\s*%?\s*(?:percent\s+)?of\s+({SAYI})"),
]
KELIME_ISLEM = [(r"\bartı\b|\bplus\b", "+"), (r"\beksi\b|\bminus\b", "-"), (r"\bçarpı\b|\btimes\b", "*"),
                (r"\bbölü\b|\bdivided by\b", "/")]
IFADE = re.compile(r"[(\d][\d\s.,+\-*/×÷x()]*[\d)]")
GUN_SONRA = [
    re.compile(r"(\d+)\s*(gün|hafta)\s*(sonra|önce|evvel)"),
    re.compile(r"(?:in\s+)?(\d+)\s*(days?|weeks?)\s*(from now|later|after|ago|before)?"),
]
GUN_ADLARI = {kucuk(g): i for dil in GUNLER for i, g in enumerate(GUNLER[dil])}


def araclar(soru, simdi=None, dil="tr"):
    """Sorudaki hesap ve gün hesaplarını yapar; yönergeye eklenecek kesin satırları döner."""
    simdi = simdi or datetime.datetime.now()
    s = kucuk(soru)
    sonuc = []
    goruldu = set()

    for desen in YUZDE:
        for m in desen.finditer(s):
            try:
                a, b = sayi_oku(m.group(1), dil), sayi_oku(m.group(2), dil)
            except ValueError:
                continue
            taban, oran = (b, a) if desen is YUZDE[1] else (a, b)
            satir = (f"{sayi_yaz(taban, dil)} sayısının %{sayi_yaz(oran, dil)}'i = {sayi_yaz(taban * oran / 100, dil)}"
                     if dil == "tr" else
                     f"{sayi_yaz(oran, dil)}% of {sayi_yaz(taban, dil)} = {sayi_yaz(taban * oran / 100, dil)}")
            if satir not in goruldu:
                goruldu.add(satir)
                sonuc.append(satir)
        if sonuc:
            break

    if not sonuc:
        ifade_metni = s
        for desen, isaret in KELIME_ISLEM:
            ifade_metni = re.sub(desen, isaret, ifade_metni)
        for m in IFADE.finditer(ifade_metni):
            parca = m.group(0).strip()
            if not re.search(r"[+*/×÷x]|\s-\s|\d-\d", parca) or len(re.findall(SAYI, parca)) < 2:
                continue
            if re.fullmatch(r"\d{1,2}[./-]\d{1,2}[./-]\d{2,4}", parca):  # tarih
                continue
            duz = re.sub(SAYI, lambda n: repr(sayi_oku(n.group(0), dil)), parca.replace("×", "*").replace("÷", "/")
                         .replace("x", "*"))
            try:
                deger = _hesapla(ast.parse(duz, mode="eval"))
            except (ValueError, SyntaxError, TypeError, ZeroDivisionError):
                continue
            satir = f"{parca.strip()} = {sayi_yaz(deger, dil)}"
            if satir not in goruldu:
                goruldu.add(satir)
                sonuc.append(satir)

    for desen in GUN_SONRA:
        for m in desen.finditer(s):
            n = int(m.group(1))
            birim, yon = m.group(2), (m.group(3) or "")
            if birim.startswith(("hafta", "week")):
                n *= 7
            if yon in ("önce", "evvel", "ago", "before"):
                n = -n
            elif desen is GUN_SONRA[1] and not yon and not m.group(0).startswith("in"):
                continue
            taban = next((GUN_ADLARI[k] for k in GUN_ADLARI if re.search(rf"\b{k}\b", s)), None)
            if taban is not None:
                hedef = GUNLER[dil][(taban + n) % 7]
                satir = (f"{GUNLER[dil][taban]} gününden {abs(n)} gün {'sonra' if n >= 0 else 'önce'}: {hedef}"
                         if dil == "tr" else
                         f"{abs(n)} days {'after' if n >= 0 else 'before'} {GUNLER[dil][taban]}: {hedef}")
            else:
                hedef = simdi.date() + datetime.timedelta(days=n)
                satir = (f"Bugünden {abs(n)} gün {'sonra' if n >= 0 else 'önce'}: {tarih_yaz(hedef, dil)}"
                         if dil == "tr" else
                         f"{abs(n)} days {'from today' if n >= 0 else 'before today'}: {tarih_yaz(hedef, dil)}")
            if satir not in goruldu:
                goruldu.add(satir)
                sonuc.append(satir)
    return sonuc


def _govdeler(metin):
    """Kelimelerin ilk 5 harfi (Türkçe ekler için kaba kök): 'güncellerim' → 'günce'."""
    return {k[:5] for k in re.findall(r"[a-zçğıöşüâîû0-9+#]+", kucuk(metin)) if len(k) >= 2}


_BANKA = None


def banka():
    global _BANKA
    if _BANKA is not None:
        return _BANKA
    ogeler = []
    try:
        with open(os.path.join(PAYLASIM, "bilig", "bilgi.json"), encoding="utf-8") as f:
            for o in json.load(f)["bilgiler"]:
                # Her anahtar bir ifade: kelimelerinin köklerinin hepsi soruda geçerse eşleşir ("eski haline")
                ifadeler = [frozenset(_govdeler(k)) for k in o["anahtar"]]
                ogeler.append({"ifadeler": [i for i in ifadeler if i], "tr": o["tr"],
                               "en": o.get("en", o["tr"]), "kaynak": o.get("kaynak", "")})
    except (OSError, ValueError, KeyError):
        pass
    try:
        with open(os.path.join(PAYLASIM, "uygulamalar.json"), encoding="utf-8") as f:
            kategoriler = json.load(f)["kategoriler"]
        adlar = {u["kimlik"]: u["ad"] for k in kategoriler for u in k["uygulamalar"]}
        for k in kategoriler:
            for u in k["uygulamalar"]:
                kelimeler = [w for w in re.findall(r"[a-zçğıöşü0-9]+", kucuk(u["ad"])) if len(w) >= 3]
                if not kelimeler:
                    continue
                yerli = ", ".join(adlar[y] for y in u.get("yerli", []) if y in adlar)
                ek_tr = f" Yerli seçenek: {yerli}." if yerli else ""
                ek_en = f" Made-in-Türkiye option: {yerli}." if yerli else ""
                ogeler.append({"anahtar": {w[:5] for w in kelimeler}, "uygulama": True,
                               "tr": f"{u['ad']} Uygulama Merkezi'nde var ({k['tr']}): {u['tr']}. Tıklayınca kurulur ya da açılır.{ek_tr}",
                               "en": f"{u['ad']} is in the App Center ({k['en']}): {u['en']}. Click to install or open.{ek_en}",
                               "kaynak": "Karşılama → Uygulamalar"})
    except (OSError, ValueError, KeyError):
        pass
    _BANKA = ogeler
    return ogeler


def ara(soru, en_cok=3, dil="tr"):
    """Soruyla eşleşen bilgi bankası satırları: [(metin, kaynak)], en iyi eşleşen önce.
    Puan: soruda tamamı geçen anahtar ifadelerin kelime sayıları toplamı (uzun ifade daha ayırt edicidir)."""
    kelimeler = set(re.findall(r"[a-zçğıöşüâîû0-9+#]+", kucuk(soru)))
    kelimeler |= {k.replace("ı", "i") for k in kelimeler}  # büyük harfle yazılan kısaltma: "ISO" → "ıso" → "iso"
    g = {k[:5] for k in kelimeler}

    def var(kok):  # kök soruda bir kelimenin başı mı ("dosya" → "dosyanın"); 3 harflik kök ("kur") her şeye uymasın
        return kok in g or (len(kok) >= 4 and any(k.startswith(kok) for k in kelimeler))
    puanli = []
    for i, o in enumerate(banka()):
        if o.get("uygulama"):
            puan = len(o["anahtar"]) * 2 if o["anahtar"] <= g else 0  # uygulama adının tamamı geçmeli
        else:
            puan = sum(len(f) for f in o["ifadeler"] if all(var(k) for k in f))
        if puan:
            puanli.append((puan, -i, o))
    puanli.sort(reverse=True)
    return [(o.get(dil, o["tr"]), o["kaynak"]) for _, _, o in puanli[:en_cok]]


def yonerge(temel, soru, dil="tr", simdi=None):
    """Modelin sistem yönergesi: temel metin + bugünün tarihi + araç sonuçları + bilgi bankası."""
    simdi = simdi or datetime.datetime.now()
    parcalar = [temel.strip()]
    if dil == "en":
        parcalar.append("The user writes in English: answer in English.")
    parcalar.append((f"Bugün: {tarih_yaz(simdi.date(), 'tr')}, saat {simdi:%H:%M}." if dil == "tr" else
                     f"Today: {tarih_yaz(simdi.date(), 'en')}, time {simdi:%H:%M}."))
    sonuclar = araclar(soru, simdi, dil)
    if sonuclar:
        parcalar.append("Hesap aracının kesin sonucu (kendin yeniden hesaplama, bunu kullan):\n- " + "\n- ".join(sonuclar))
    bilgiler = ara(soru, dil=dil)
    if bilgiler:
        parcalar.append("Bilgi bankasından ilgili bilgiler (bunlara dayan; kullandıysan cevabın sonunda "
                        "\"Kaynak: …\" diye yolu yaz):\n- "
                        + "\n- ".join(f"{m} (Kaynak: {k})" if k else m for m, k in bilgiler))
    return "\n\n".join(parcalar)
