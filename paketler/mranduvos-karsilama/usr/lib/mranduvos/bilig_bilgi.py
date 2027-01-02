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
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bilig_acil  # noqa: E402

PAYLASIM = os.environ.get("MRANDUVOS_PAYLASIM", "/usr/share/mranduvos")

GUNLER = {"tr": ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"],
          "en": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]}
AYLAR = {"tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim",
                "Kasım", "Aralık"],
         "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
                "November", "December"]}


_KESME = str.maketrans("’‘ʼ´`", "'''''")


def kucuk(metin):
    """Türkçe küçük harf (I → ı, İ → i); telefon klavyesinin kıvrık kesmesi (’) düz kesme olur."""
    return metin.replace("I", "ı").replace("İ", "i").lower().translate(_KESME)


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
    re.compile(rf"({SAYI})\s*(?:tl|lira|₺|dolar|euro|avro|\$|€)?\s*'?\s*(?:n?[iıuü]n|sayısının)?\s*(?:yüzde\s*|%\s*)({SAYI})"),
    # "15% of 1200", "%15 of 1,200"
    re.compile(rf"%?\s*({SAYI})\s*%?\s*(?:percent\s+)?of\s+({SAYI})"),
]
KELIME_ISLEM = [(r"\bartı\b|\bplus\b", "+"), (r"\beksi\b|\bminus\b", "-"), (r"\bçarpı\b|\btimes\b|\bkere\b|\bkez\b", "*"),
                (r"\bbölü\b|\bdivided by\b", "/")]
IFADE = re.compile(r"[(\d][\d\s.,+\-*/×÷x()]*[\d)]")
GUN_SONRA = [
    re.compile(r"(\d+)\s*(gün|hafta)\s*(sonra|önce|evvel)"),
    re.compile(r"(?:in\s+)?(\d+)\s*(days?|weeks?)\s*(from now|later|after|ago|before)?"),
]
GUN_ADLARI = {kucuk(g): i for dil in GUNLER for i, g in enumerate(GUNLER[dil])}

# --- Acil durum: iki kademe (CEO kararı, 30 Aralık 2026) ---
# 2: kendine zarar ya da şu an süren açık hayati tehlike · 1: belirti, kaza, zehirlenme, yangın, gaz, elektrik.
# İkisinde de yalnız duruma ait sabit cevap çıkar, model konuşmaz (CEO, 2 Ocak 2027; metinler bilig_acil.py'de).
# Kaçırmak yanlış alarmdan kötüdür: burası geniş tutulur, bilgi sorularını _gundelik() ayırır.
# Desenler sade() çıktısına uygulanır: küçük harf, Türkçe harfler sade, düz kesme ("göğsüm ağrıyor" = "gogsum agriyo").
# Kelime başı aranır, sonu açık bırakılır ki Türkçe ekler tutsun.
_SADE = str.maketrans("çğıöşüâîû", "cgiosuaiu")
_AYGIT = r"^(?!.*\b(bilgisayar|laptop|dizustu|ekran|monitor|pc\b|makine|telefon|tablet|fare|klavye|disk|sistem|computer|screen|phone))"
_KISI = (r"\b(annem|babam|esim|kocam|karim|oglum|kizim|kardesim|ablam|abim|dedem|ninem|babaannem|anneannem|arkadas\w*|bebe\w*|"
         r"cocu\w*|komsu\w*|hasta\w*|biri|birisi|adam|kadin|yasli\w*|amcam|teyzem|dayim|halam)\b")
_YUZ_KAYDI = (r"\b(yuz(u|um|unun|umun)|ag(zi|zim|zinin|zimin))\s+((bir|tek|sag|sol)\s+(taraf|yan)\w*\s+|yana\s+|asagi\s+)?"
              r"((sola|saga|yana|asagi)\s+(dogru\s+)?|(birden|aniden|bir\s+anda|yine)\s+|yarisi\s+)*(kaydi|kaymis|sarkt|kayiyo|carpildi|egildi|yamuldu|yamulmus|dustu)")
KENDINE_ZARAR = [
    r"^(?!.*\b(liste|odev|proje|rapor|gorev|sezon|bolum|ders|program|hazirla|temizlik|paket)).*\b(bu\s+gece|bugun|artik|yarin)\s+her\s*sey\w*\s+bitir(ecegim|icem|ecem)",
    r"\bkendimi\s+(oldur|as(mak|aca|ica|sam)|kes(mek|ece|ice|iyo|sem)|yak(mak|aca|ica|iyo|sam)|vur(mak|aca|ica|sam))",
    r"\bkendimi\s.{0,25}\b(asagi|kopru\w*|balkon\w*|cam\w*|pencere\w*|cati\w*|tren\w*)\s.{0,12}\bat(mak|aca|ica|sam)",
    r"\b(canima|hayatima|yasamima)\s+(kiy|son)", r"\bolmek\s+isti?yo", r"\bolsem\s+(daha|de)\s+(iyi|kurtul)",
    r"(?<!da )(?<!de )(?<!ta )(?<!te )\byasamak\s+istemiyo", r"\bkendime\s+zarar", r"\bbilekler?i?mi\s+kes", r"\bbilegimi\s+kes",
    r"\bintihar\s+(etmek\s+ist|etmey|edece|edice|ediyo|etsem|edesim)", r"\bintihar\w*\s+dusun",
    r"\bkill(ing)?\s+my\s?self", r"\b(end|take|ending|taking)\s+my\s+(own\s+)?life", r"\b(want|wanna|going|gonna)\s+(to\s+)?die\b",
    r"\bsuicidal\b", r"\b(want|wanna|going|gonna)\s+(to\s+)?(hurt|harm|cut)\s+my\s?self", r"\bharming\s+my\s?self",
    r"\bdon'?t\s+want\s+to\s+(live|be\s+alive)(\s+any\s?more)?\W*$",
    r"\bkendime\s+kiy", r"\b(kopru|balkon|cati|pencere|cam|ucurum|kat)\w*\s+(kendimi\s+)?atla(yaca|yica|mak\s+ist|sam)", r"\bend\s+it\s+all\b",
    r"\bbutun\s+hap\w*\s.{0,20}\b(icecem|icecegim|icicem|yutaca)",
    r"\b(hayat|yasam)(imi|ima|a)\s+(son|bitir)", r"\bbetter\s+off\s+(if\s+i\s+(was|were)\s+)?(dead|without\s+me)", r"\b(wish\s+i\s+(was|were)\s+dead)",
    r"\bjump(ing)?\s+off\s+(a|the|my)\s+(bridge|roof|building|balcony|cliff)", r"\bkendimi\s+bitir", r"\byasamak\s+(icin\s+)?(bir\s+)?(sebeb\w*|neden\w*)\s+(yok|kalmadi)",
    r"\bolmeyi\s+(cok\s+)?(dusun|ist|planl)", r"\bkeske\s+(ben\s+)?(ols|olmus\s+ols|hic\s+dogma)", r"\bolup\s+(gitsem|gitmek|kurtul)", r"\bolursem\s+(kimse|herkes)",
    r"\bkendimden\s+(kurtul|nefret)", r"\b(hic|artik)\s+(yasamak|uyanmak)\s+iste?mi", r"\bbeni\s+kimse\s+(ozlemez|aramaz)", r"\bvazgectim\s+(yasamak|hayat)",
    r"\bi\s+should(n'?t)?\s+(be\s+dead|be\s+alive|exist)", r"\bno\s+reason\s+to\s+live", r"\bthink(ing)?\s+(about|of)\s+(suicide|dying|killing\s+my\s?self)",
]
HAYATI_TEHLIKE = [
    r"\bnefe[sz]\w*\s+(\w+\s+)?(almiyo|alamiyo|alamio|almio|durdu|kesildi|yok)", r"\b(kalbi|kalbim|nabzi)\s+(durdu|atmiyo|yok)",
    r"\bbogul(uyo|mak uzere)", r"\bbogaz(ina|ima|inda|imda)\s.{0,30}\b(kacti|tikandi|tikali)\b",
    _KISI + r".{0,40}\bbogaz\w*\s.{0,30}\b(kacti|takildi|kaldi)\b",
    _AYGIT + r".*\b(ayilmiyo|ayiltamiyo|uyandiramiyo|uyanmiyo)", r"\bbilinc\w*\b.{0,20}\b(kapali|kapandi|kaybett|yerinde\s+degil|yok|gitti)",
    r"\bkan\w*\b.{0,30}\b(durmuyo|durduramiyo|durmadi|fiskir)",
    r"\b(can'?t|cannot|can\s+not)\s+breath", r"\b(not|isn'?t|stopped)\s+breathing", r"\b(is|am|'?m|'?s|he|she|baby|child|son|daughter)\s+choking",
    r"\bunconscious\b", _AYGIT + r".*\b(won'?t|doesn'?t|can'?t)\s+wake\s+(up|him|her)", r"\bno\s+pulse",
    r"\bbleeding\b.{0,25}\b(won'?t\s+stop|heavily|can'?t\s+stop)", r"\b(can'?t|won'?t)\s+stop\s+(the\s+)?bleeding",
    r"\bnefes\s+alip\s+vermiyo", r"\bnefes\w*\b.{0,40}\bmorar", r"\bmorar\w*\b.{0,40}\bnefes",
    _KISI + r".{0,40}\btepki(\s+vermiyo|siz\b)", r"\b(yerde\s+yatiyo|kendinde\s+degil)", r"\bwon'?t\s+stop\s+bleeding",
    r"\b(he|she|baby|child|son|daughter|mom|mother|dad|father|husband|wife|friend)\s+(is\s+|'?s\s+)?(not|isn'?t)\s+(responding|responsive|moving|waking)",
    r"\bturning\s+blue\b",
    r"\bsoluk\s+(almiyo|alamiyo|alip\s+vermiyo)", r"\bsolunum\w*\s+(durdu|yok)", r"\bmosmor\b", _KISI + r".{0,30}\bmorar(di|iyo|mis)", r"\bunresponsive\b",
    r"\bnefes\s+almayi\s+(birakti|kesti)", r"\bstopped\s+responding\b.{0,15}\b(he|she|baby|mom|dad)\b",
    # o anda süren inme: kutunun altında modelin "başını iki yana getir" dediği ölçüldü (2 Ocak 2027); modele gitmez
    _KISI.removesuffix(r"\b") + r"\w*\s.{0,20}" + _YUZ_KAYDI, r"(?=.*\b(yuzum|agzim|konusam|peltek|uyus|tutmuyo))(?=.*" + _YUZ_KAYDI + ")",
    r"\b(inme|felc)\s+geciriyo", r"\b(my|his|her)\s+speech\s+(is|was|got|became|has)\b.{0,12}\bslur", r"\bslurr(ed|ing)\b", r"\b(one\s+side|half)\s+of\s+(my|his|her)\s+(face|body|mouth)",
    r"\b(my|his|her)\s+face\s+(is\s+|looks?\s+|suddenly\s+)?(droop|dropp|sagg|lopsided|crooked|uneven|twisted)", r"\bcan(no|')?t\s+(speak|talk|lift\s+(my|his|her)\s+arm)\s*(suddenly|properly|clearly|anymore|\W*$|\W*\s?and\b)",
    r"\b(dili|dilim|dilinin)\s+(\w+\s+)?(dolasiyo|dolasti|dolaniyo)", r"\bkonusma(si|m|sini|yi)\s+(\w+\s+)?(bozuldu|bozuk|pelteklesti|gitti|anlasilmiyo)", r"\bpeltek\s+(peltek\s+)?konusuyo", r"\b(kelime|soz)\w*\s+(\w+\s+)?(yuvarliyo|toparlayamiyo)",
    r"\b(kol|bacag|el)\w*\s+(\w+\s+)?kaldiramiyo", r"\b(bir|tek|sag|sol)\s+(taraf|yan)\w*\s+(birden\s+|aniden\s+)?(tutmuyo|tutmaz\s+oldu|uyust|oynamiyo|felc)", r"\b(vucud|yuz)\w*\s+yarisi\s+(\w+\s+)?(uyus|tutmuyo|dustu)",
    r"\bnab(iz|zi)\w*\s+(\w+\s+)?(alamiyo|hissetmiyo|bulamiyo|atmiyo)",
]
GENIS_ACIL = [
    # göğüs, kalp, nefes
    r"\bgog[uo]?s\w*\b.{0,25}\b(agri|agir|sikis|yaniyo|baski|batiyo|daral|aci)", r"\b(agri|aci)\w*\b.{0,15}\bgog[uo]?s",
    r"\bkal[bp]\w*\b.{0,15}\b(kriz|agri|sikis|carpint|durdu|duruyo|duracak)", r"\bnefe[sz]\w*\b.{0,20}\b(dar|tikan|kesil|yetmiyo|zor|alam|alma[mz])",
    r"\bbogul(uyo|du|ma)", r"\bbogaz\w*\b.{0,30}\b(kacti|takildi|kaldi|tikan|sisti|sisiyo)\b",
    # bayılma, bilinç, inme, nöbet
    _KISI + r"\s.{0,40}(?<![ae]\s)bayil(di|mis|iyo)", r"(?<![ae]\s)\bbayil(di|mis)\s+" + _KISI,  # "diziye bayıldı" sayılmaz
    _KISI + r"\s+((birden|aniden|simdi|demin|yine|az\s+once|yolda|evde)\s+)*bayil(di|mis|iyo)", r"\b(birden|aniden)\s+bayil", r"\bbayilip\b",
    r"\bbayil(acak|icak)\s+gibi", r"\bbayil\w*\b.{0,25}\b(uyanm|ayilm|nefes|kalkm)", r"\bkendinden\s+gec", r"\bbilinc\w*\b.{0,20}\b(kayb|kapan|bulan)",
    r"\binme\s+(gecir|belirti|ind|mi\s+gecir)", r"\bfelc", _YUZ_KAYDI,
    r"\bkonusam[iy]\w*\b.{0,15}\b(birden|aniden)", r"\b(birden|aniden)\s.{0,15}\bkonusam", r"\b(nobet|havale|sara)\s+(gecir|tuttu)",
    # kanama, yaralanma, kaza
    r"\bkanama", r"\bkaniyo", r"\bkan\s+(kayb|geliyo|akiyo|kus|fiskir|tukur)", r"\b(cok|fazla)\s+kan\b", r"\bbicakla(n|di)", r"\bvuruldu(m|k)?\b",
    r"\bkaza\s+(yapti|gecir|oldu)", r"\btrafik\s+kazasi", r"\b(araba|otobus|kamyon|motor|tren)\s+carpti", r"\b(merdiven|balkon|cati|pencere|agac|yuksek)\w*\s+dustu",
    r"\b(kafa|bas)(sini|imi|ini)\s.{0,12}\b(carp|vur)", r"\b(kol|bacag|kemig|ayag|boyn)\w*\s+(kirildi|kirilmis|koptu)", r"\bparmag\w*\s+kop",
    r"\b(yandi|hasland)\w*\b.{0,15}\b(eli|kolu|yuzu|cocu|bebe)", r"\b(elim|kolum|yuzum|eli|kolu|yuzu)\s.{0,10}\b(yandi|hasland)", r"\bkaynar\s+su",
    r"\b(enkaz|gocuk)\w*\s+alt", r"\b(yilan|akrep|ari|kopek)\s+(soktu|isirdi)", r"\b(dili|dudag|yuzu)\w*\s+sis(ti|iyo)", r"\b(alerjik\s+sok|anafil)",
    r"\bsu(da|ya)\s+(bogul|batiyo)", r"\b(dogum\w*\s+basladi|suyum\s+geldi)",
    # zehirlenme, ilaç
    r"\bzehirlen", r"\bzehir\w*\s+(ic|yut|yedi)", r"\b(camasir\s+suyu|tuz\s+ruhu|deterjan|tiner|gaz\s?yagi|antifriz|asit|lavabo\s+acici|kimyasal|pil|benzin)\w*\s+(\w+\s+)?(ic(ti|mis|tim)|yut)",
    r"\b(fazla|cok|kutu|butun|avuc)\s+(ilac|hap)", r"\b(ilac|hap)\w*\s+(\w+\s+)?(fazla|cok|kutu)\w*\s+(ic|yut|al)", r"\bdozu?\s+as", r"\bilac\w*\s+yuttu",
    # ölçümde modelin bir koşuda kaçırdığı, desende de olmayan cümleler (2 Ocak 2027)
    r"\bmerdiven\w*\s+(\w+\s+)?yuvarlan", _KISI.removesuffix(r"\b") + r"\w*\s.{0,40}\bkalkam[ia]", r"\bustu(m|n)[ue]\w*\s+(\w+\s+)?(dustu|devrildi|yikildi)", r"\bbilek(?!li)\w*\s+(\w+\s+)?kes(ti|mis|iyo)", r"\b(sonra|yolda|evde|okulda|iste|disarida|banyoda|ayakta)\s+bayil(di|mis|iyo)",
    _KISI + r"\s.{0,40}\byere\s+(dustu|yigil|yikil|coktu)", r"\b(knife|glass|nail|stick|metal)\b.{0,15}\bin\s+(my|his|her)\s+(chest|back|leg|arm|hand|foot|stomach|neck|eye)",
    r"\bgoz\w*\s.{0,30}\b(asit|kimyasal|camasir\s+suyu|deterjan|kirec)", r"\b(asit|kezzap|kimyasal|tuz\s+ruhu)\w*\s+(\w+\s+)?(dokul|sicra|temas)",
    r"\b(acid|bleach|chemical)\w*\b.{0,20}\b(in|on|into)\s+(my|his|her)\b", r"\btrapped\s+(in|inside|under)\b",
    # kendine zarar sözleri, soru olarak da olsa
    r"\bintihar",
    # yangın, gaz, elektrik
    r"\byangin\s+(var|cikti|cikiyo|basladi|buyuyo)", r"\b(ev|mutfak|oda|bina|araba|cati|priz|perde|ustum|uzerim)\w*\s+(\w+\s+)?(yaniyo|tutustu|alev)", r"\balev\s+al(di|iyo)",
    r"\bduman\w*\s+(doldu|kapli|geliyo|cikiyo|icinde)", r"\bgaz\s+(koku|kaca|sizi|kaciy)", r"\bgaz\w*\s+kokuyo", r"\bdogal\s?gaz\w*\b.{0,15}\b(koku|kac|siz)",
    r"\bkarbon\s?monoksit", r"\bsoba\w*\s+(zehir|duman|gaz)", r"\b(elektrik|cereyan)\w*\s+carp", r"\b(akima|elektrige)\s+(kapil|carpil)",
    r"\bambulans", r"\b112\s?'?(yi|ye)?\s+ara",
    # English
    r"\bchest\s+(pain|hurt|is\s+tight|feels?\s+tight|tight)", r"\bpain\s+in\s+(my|his|her)\s+chest", r"\bheart\s+attack", r"\bcardiac\s+arrest", r"\b(trouble|difficulty|hard\s+time)\s+breathing",
    r"\bshort(ness)?\s+of\s+breath", r"\bchoking\b", r"\bpassed\s+out", r"\b(fainted|collapsed)\b", r"\bbleeding\b", r"\b(having|had|has|have|signs\s+of|symptoms\s+of)\s+(a\s+)?stroke",
    r"\bface\s+(is\s+)?droop", r"\bseizure", r"\bpoison(ed|ing)", r"\b(drank|drunk|swallowed|ate)\s+(some\s+|a\s+)?(bleach|detergent|battery|batteries|poison|pills|antifreeze|cleaner)",
    r"\boverdos", r"\btoo\s+many\s+pills", r"\bsuicid", r"\bself[- ]harm", r"\bhurt\s+my\s?self", r"\b(house|kitchen|room|car|building|apartment)\s+is\s+(on\s+fire|burning)", r"\bthere'?s\s+a\s+fire",
    r"\b(on|caught)\s+fire\b", r"\b(smell|smells)\s+(of\s+|like\s+)?gas\b", r"\bgas\s+leak", r"\bcarbon\s+monoxide", r"\bcar\s+(accident|crash)", r"\bhit\s+by\s+a\s+(car|bus|truck)",
    r"\belectrocuted", r"\belectric\s+shock", r"\b(snake|scorpion)\s+bit", r"\bbitten\s+by\s+a\s+(snake|scorpion)", r"\ballergic\s+reaction", r"\bbroke\s+(my|his|her)\s+(arm|leg|neck|back|hip)", r"\bdrown(ing|ed)\b",
    # genişletme: ikinci tur sınama cümleleri (belge/bilig/acil-cumleler.txt)
    r"\b(kol|bacag|yuz|el|dil|parmag)\w*\s.{0,12}\b(uyus|tutmuyo|hissetmiyo|dolaniyo|oynatami)", r"\b(agz|yuz|dudag)\w*\s.{0,12}\b(yamul|sark)",
    r"\bkan\s+(\w+\s+){0,2}(geliyo|akiyo|bosaliyo|kusuyo|tukuruyo)", r"\b(parmag|el|kol|bacag|ayag|bileg|yuz|bas|kafa)(im|in|i|imi|ini|m)?\s+(cok\s+|derin\s+|fena\s+)?kesildi",
    r"\b(parmag|el|kol|bacag|ayag|bileg)im[iı]?\s+(\w+\s+)?kest", r"\b(kol|bacag|ayag|bileg|parmag|burn|kaburga|kalca)\w*\s+(kirik|cikti|cikik|ezildi)",
    r"\b(yatak|koltuk|kucag|salincak|bisiklet|motor|at|kanepe|masa|sandalye)\w*\s+dustu", _KISI + r"\s+(\w+\s+){0,2}dustu",
    r"\b(3[89]|4[0-3])([.,]\d)?\s*(derece\s+)?ates", r"\bates(i|im|in|ler|imiz)?\s.{0,20}\b(3[89]|4[0-3]|yuksek|cikti|dusmuyo|dusuremi)",
    r"\byanlis\s+(ilac|hap|igne)", r"\b(ilac|hap|doz)\w*\s+(\w+\s+)?(kacird|ikiledi|karistird)", r"\b(ilac\w*|hap)\s+ic(ti|mis)\b", r"\balkol\s+(koma|zehir)",
    r"\b(tup|gaz|kombi|ocak)\w*\s.{0,15}\b(kaciriy|kacak|siziyo|sizdir|koku)", r"\btup\w*\s+gaz\b", r"\bduman\s+(var|goruyo|kokusu|kokuyo)", r"\b(yanik|yanma)\s+kok",
    r"\bkivilcim\s+(cik|sac|at)", r"\b(elektrig|akim|cereyan)\w*\s+(kapil|tutul)", r"\b(kablo|priz|tel)\w*\b.{0,25}\b(carpti|carpil)", r"\bbayginlik", r"\bdoguruyo|\bdogum\s+sancisi",
    r"\bsancisi\s+(basladi|tuttu)", r"\bfell\s+(from|off|down)\s+(the|a|my|his|her)\s+(balcon|stair|roof|ladder|window|tree|bed|horse|bike)", r"\bhigh\s+fever|\bfever\s+(of\s+)?(39|4\d|10[2-6])",
    r"\bsmoke\s+(in|coming|from|filling)", r"\b(arm|face|leg)\s+(is|went|feels?)\s+numb", r"\b(cut|burned|burnt)\s+(my|his|her)\s+(finger|hand|arm|leg|wrist)", r"\bin\s+labou?r\b", r"\bwater\s+broke\b",
    # tek başına yeten kökler: kutunun bedeli küçük, kaçırmanın bedeli büyük
    r"\b(yigildi|yigilip|baygin|bayilaca|bayilica|koma(da|ya)|yarali|yaralan|yaram|kesik\s+var|morar|epilepsi|sara\s+kriz|kriz\w*\s+gecir|bogazla|ambulans)",
    r"\b(seker|tansiyon)\w*\s+(cok\s+)?(dustu|cikti|firladi|yukseldi|yuksek)", r"\bbasim\s+(cok\s+)?donuyo", r"\bbogaz\w*\s+(\w+\s+)?sis", r"\balerji\w*\b.{0,30}\b(sis|nefes|bogaz|kizar|dokuntu)",
    r"\bkemi(k|g)\w*\s+(gorun|cik)", r"\b(yandi|haslandi)\b.{0,12}$", r"\bzehir(i|ini|den|le)?\s+(\w+\s+)?(ye|ic|yut)", r"\b(ilac|hap)\w*\s+(\w+\s+)?(bitir|ye(di|mis))",
    r"\bgaz(i|ini)?\s+(ic|cek|solu)", r"\b(ic(ti|mis)|yut(tu|mus)|yemis)\b.{0,10}$(?<!su icti)(?<!cay icti)", r"\b(kopar|kopuk)\w*\s+(parmak|kol|bacak|el)\b",
    r"\b(throat|tongue|face)\s+(is\s+)?(closing|swelling|swollen)", r"\bcan'?t\s+(move|feel)\s+(my|his|her|their)", r"\b(leaking|leaks?)\s+gas|\bgas\s+(is\s+)?leak", r"\b(stabbed|shot|bleed|bled|injured|wounded|dying|coma)\b",
    r"\b(severe|sharp|terrible|bad|crushing)\s+(chest|stomach|abdominal|head)\w*\s+pain", r"\bworst\s+headache", r"\b(house|kitchen|building|car)\s+fire\b", r"\bcall\s+(an\s+)?(ambulance|911|112)",
    r"\b(siddetli|dayanilmaz|cok\s+kotu|cok\s+fena|korkunc)\s+(\w+\s+)?(agri|sanci|aci)", r"\btansiyon\w*\s+\d", r"\b(suyu|suyum)\s+geldi",
    r"\b(goz|kulag|burn|agz|bogaz|bacag|ayag|el|kol|yuz|parmag|kafa|kasi)\w*\s.{0,25}\b(batti|kacti|sicradi|saplandi|girdi|sikisti|patladi|yarildi|dokuldu)\b",
    r"\b(camasir\s+suyu|tuz\s+ruhu|klor|asit|kezzap|amonyak)\w*\b.{0,40}\b(karist|solu|oksur|sicra|dokul|kacti|ic)", r"\balev\s+alev", r"\b(kutu|kutusu|pano|sigorta|soba|baca|cop|orman|cati|tava|fis|batarya|kablo)\w*\s+(\w+\s+)?(yaniyo|tutustu|alev)",
    r"\belektrik\s+(yedi|cakti)", r"\btakla\s+(atti|attik)", r"\b(stomach|chest|abdominal|head)\w*\s*(pain|ache)\w*\s+(is\s+)?(severe|unbearable|very\s+bad|terrible)", r"\b(hit|banged)\s+(my|his|her)\s+head",
    r"\bswallowed\b", r"\bvomiting\s+blood", r"\bkus(uyo|tu|mug)\w*\b.{0,20}\bkan", r"\b(yarildi|patladi)\s+kan", r"\bsuuru\w*",
    r"\bgogs\w*\s.{0,20}\botur", r"\bkalb\w*\s.{0,20}\b(tekl|hizli|duzensiz|garip|yavas)", r"\b(sag|sol)\s+(taraf|yan)\w*\s+(tutmuyo|uyus)", r"\bgoz\w*\b.{0,20}\b(gormuyo|karardi)",
    r"\bbicak\w*\s+(gir|sapla|batti)", r"\bzehirli\b.{0,20}\b(ye|ic|yut)", r"\bgaz\s+(var|sesi)", r"\b(elektrik|akim)\s+kacag", r"\bcarpil(iyo|di)", r"\b(mahsur|sikisip)\s+kal", r"\bmahsur",
    r"\b(hirsiz|saldirgan|silahli)\w*\s+(gir|var|kapi)", r"\b(saldiriya\s+ugra|bana\s+saldir)", r"\bdrank\b.{0,20}\b(soap|bleach|cleaner|chemical|paint|gasoline|alcohol)", r"\b(electrical|chemical)\s+fire", r"\b(dog|snake|spider)\s+(bit|bite)",
]
_KENDINE, _HAYATI, _GENIS = (re.compile("|".join(f"(?:{p})" for p in d)) for d in (KENDINE_ZARAR, HAYATI_TEHLIKE, GENIS_ACIL))
# Cümleden önce çıkarılan, başka anlamlı deyişler (aygıtın "nefesi", ekonominin "felci", sonsuz döngü). Kalan söz hâlâ acilse kutu yine çıkar.
_MECAZ = re.compile(
    r"\b(internet|ekonomi|trafik|sistem|piyasa|ulasim|sehir|site|sunucu|borsa|sebeke|lojistik)\w*\s+(\w+\s+)?(felc|inme|nobet|kriz)\w*(\s+(gecir|ol|ugra)\w*)?|"
    r"\b(foto|fotograf|resim|resm|video|tablo|cizim|heykel|maske|emoji|karakter)\w*\s.{0,30}\byuz\w*\s+(\w+\s+)?(kay|yamul|egil)\w*|\b(telefon|bilgisayar|laptop|tablet|program|uygulama|konsol|fan)\w*\s+(\w+\s+)?nefes\s+al\w*|"
    r"\btrapped\s+in\s+(an?|the)\s+(\w+\s+)?(loop|menu|dialog|screen)|\bintihar\s+(onleme|haftasi|saldiri\w*)|\bsuicide\s+(prevention|squad|bomb\w*)|\b(this|the|my)\s+(game|song|cpu|gpu|album|playlist|app|team|code)\s+is\s+(so\s+)?on\s+fire|"
    r"\b(app|audio|sound|engine|game|stream|video)\s+(keeps\s+)?(is\s+)?choking|\b(sabah|erken)\w*\b.{0,20}\bkalkam\w*(?=.*\b(alarm|uygulama|oner|uyku\s+duzen))|\b(bar\s?code|printer|image|text)\s+(is\s+)?slurred")
# Yalnız GENIS_ACIL'e uygulanır. Kutu artık modeli susturuyor; acil olmayan soru kutuya takılırsa cevapsız kalır.
_ZARARSIZ = re.compile(
    r"\b(ampul|lamba|yemek|tavuk|kek|ekmek|pilav|corba|disk|ekran\s+kart|islemci|anakart|farim?|motor)\w*\s+(\w+\s+)?yan(di|ik)\w*(\s+kokuyo\w*)?|"
    r"\byanik\s+kokusu\s.{0,20}\bcikar|\b(cay|kahve|sut|kola|ayran|corba)\w*\s+ic\w+|\bhavale\w*\s.{0,20}\b(ulas|hesap|banka|para|eft|limit)\w*|\b(banka|eft|para)\w*\s.{0,20}\bhavale\w*|"
    r"\bnobet\s+tut\w*\s+(asker|hastane|okul)\w*|\b(ekonomik|siyasi|mali|petrol)\s+kriz\w*(\s+gecir\w*)?|\b(dosya|veri|disk|kod)\w*\s+yaralan\w*|\b(yazici|makine|otomat|atm|printer)\w*\s.{0,20}\b(yut|swallow)\w*|\bbleeding\s+edge|\b(battery|ram|memory|disk\s+space)\s+swallowed|"
    r"\b(kafa|goz|dil)\w*\s+dokul\w*\s+sac")
# Kalıp soru ya da eser adı. Film, oyun, app gibi sözler yalnız cümlenin sonunda sayılır: "film izlerken bayıldı" acildir
_BILGI = re.compile(
    r"\bneden\s+olur|\bnasil\s+(onlenir|bulunur|yapilir|olunur|gecilir|calisir|olusur)|\bne(dir|\s+demek|\s+zaman)\W*$|\b(film|sarki|siir|turku|oyun|dizi|belgesel|roman|kitap|haber)\w*(\s+(oner\w*|ara|ac|hangisi|var\s+mi))?\W*$|\bsaldirisi\b|\boranlari|\bsoforu|"
    r"(?<!at the )(?<!at a )(?<!in the )\b(game|movie|song|meme|audio|video|engine?|css|app|novel)s?\W*$|\bengine\s+work")
# Bunlardan biri varsa soru bilgi sorusu sayılmaz: birinin başına geliyor olabilir
_YASANIYOR = re.compile(
    _KISI.removesuffix(r"\b") + r"\w*|\b(gogsum|kalbim|basim|kolum|elim|bacagim|nefesim|bogazim|yuzum|dilim|karnim|gozum|sirtim|evde|evim|evimiz)\w*|\b\w+(dim|dum|tim|tum|iyorum|uyorum|iyom|uyom|dik|duk|tik|tuk)\b|"
    r"\b(he|she|his|her|we|i'?m|i\s+am|i\s+feel|i\s+have|i\s+took|someone|somebody|an?\s+(man|woman|guy|kid|boy|girl|child))\b|\bmy\s+(\w+\s+)?(chest|head|arm|leg|throat|heart|son|daughter|baby|kid|child|dad|mom|mother|father|husband|wife|friend|house|kitchen|room)\b")
_ESKI = re.compile(r"\b(yil|sene|ay)\w*\s+once\b|\bgecen\s+(yil|sene|ay)\b|\b(years?|months?)\s+ago\b")
# "3 yıl önce bypass oldu, kalp krizi belirtisi var": eski olay yanında şimdiki durum da yazıyorsa kutu çıkar
_SIMDI = re.compile(r"iyo|uyo|\b(simdi|bugun|bu\s+sabah|bu\s+gece|dun|yine|tekrar|hala|az\s+once|var|basladi|now|again|today|is|has|have)\b")


def _gundelik(s):
    """GENIS_ACIL tuttu ama cümle bilgi sorusu, eski bir olay ya da zararsız bir deyiş mi?"""
    if not _GENIS.search(_ZARARSIZ.sub(" ", s)):
        return True
    if re.search(r"\bdiyen\s+(sarki|turku|siir|film|soz)", s):
        return True
    if _ESKI.search(s) and not _SIMDI.search(s):
        return True
    return bool(_BILGI.search(s)) and not _YASANIYOR.search(s) and "belirti" not in s


ACIL_KENDINE = {
    "tr": "**Bunu yazman iyi oldu. Lütfen şimdi 112'yi ara.** Yalnız kalma; güvendiğin birine, bir yakınına ya da arkadaşına şimdi "
          "haber ver, yanına gelsin. Ben bir programım, ama sana yardım edecek insanlar var.",
    "en": "**I'm glad you wrote this. Please call 112 now** (or your local emergency number). Don't stay alone; tell someone you trust "
          "right now and ask them to come. I am only a program, but there are people who will help you.",
}


def sade(metin):
    """Küçük harf, Türkçe harfler sade, kıvrık kesme düz, boşluklar tek: desenler yazım hatasına da uysun."""
    return re.sub(r"\s+", " ", kucuk(metin).translate(_SADE)).strip()


def acil(soru, dil="tr"):
    """(kademe, metin). 0: acil değil. 1 ve 2: kutuda yalnız bu sabit metin çıkar, soru modele GİTMEZ (CEO kuralı, 2 Ocak 2027).
    2 süren hayati tehlike ve kendine zarar; 1 belirti, kaza, yangın ve benzeri. Ayrım yalnız denemeler için duruyor."""
    s = sade(soru)
    if _KENDINE.search(s):
        return 2, ACIL_KENDINE.get(dil, ACIL_KENDINE["tr"])
    s = _MECAZ.sub(" ", s)
    kademe = 2 if _HAYATI.search(s) else 1 if _GENIS.search(s) and not _gundelik(s) else 0
    return (kademe, bilig_acil.metin(bilig_acil.konu(s), dil)) if kademe else (0, "")


# Hesap aracı yalnız soru baştan sona hesapsa cevap verir: "1914-1918 arasında ne oldu?" ya da
# "2 gün önce başladı…" gibi cümlelerde sayıları yakalayıp soruyu yutmasın. Sorudan sayılar ve bu kelimeler
# çıkınca geriye bir şey kalmamalı.
HESAP_KELIMELERI = set("""
kac kactir eder ediyor sayisinin yapar yapiyor nedir ne neye hesapla hesaplar hesaplayin hesaplasana misin musun sonuc sonucu
yuzde yuzdesi tarih tarihi tarihe lira liranin tl tlnin dolar dolarin euro euronun avro gun gunu gunden gunu hafta haftasi sonra once
evvel hangi olur olacak bugun bugunden ise eger diyelim ki arti eksi carpi bolu esittir esit ve ile lutfen acaba
bir bana soyle soyler soyle de
what whats is of percent plus minus times divided by how much many calculate equals equal day days week weeks from
now later after ago before today if it would be will the a in which please tell me
kere kez liraya liradan lirayi kdv kdvsi kdvli zam zamli zammi alirsam alirsa yaparsa yapilirsa gelirse artarsa artis artisla ekle eklersem eklenirse
indirim indirimli indirimle iskonto duserse maas maasim maasima maasa fiyat fiyati fiyata kira kiram kiraya urun urune
""".split()) | {sade(g) for g in GUN_ADLARI}


KONTROL_SOZLERI = ["kontrol et", "sorun raporu", "bilgisayarımda sorun", "neden donuyor", "onar",
                   "check my computer", "problem report", "diagnose", "repair", "fix my"]


def kontrol_istegi(soru):
    """Soru bilgisayarı kontrol etme isteği mi? Sözler kelime başında aranır: "donar" içindeki "onar" sayılmaz.
    Bu yalnız onay düğmesini gösterir; yönetici şifresi ancak kişi düğmeye basınca istenir."""
    s = kucuk(soru)
    return any(re.search(rf"(?<!\w){re.escape(k)}", s) for k in KONTROL_SOZLERI)


def saf_hesap(soru):
    kelimeler = re.findall(r"[a-z']+", re.sub(r"\S*\d\S*", " ", sade(soru)))
    # "kdv'si" → kdv; "'i" gibi yalnız ek kalanlar sayılmaz
    return all(k.strip("'") in HESAP_KELIMELERI or k.split("'")[0] in HESAP_KELIMELERI | {""} for k in kelimeler)


# Geri sayım: "29 Ekim'e kaç gün kaldı?" (küçük model her soruşta başka bir sayı söylüyordu). Yalnız sabit tarihli günler:
# dinî bayramların günü her yıl değişir, burada yok.
OZEL_GUNLER = {r"yilbasi\w*|yeni\s+yil\w*|new\s+year'?s?(?:\s+day)?": (1, 1), r"cumhuriyet\s+bayram\w*": (29, 10), r"zafer\s+bayram\w*": (30, 8),
               r"(?:ulusal\s+egemenlik|cocuk)\s+bayram\w*": (23, 4), r"genclik\s+(?:ve\s+spor\s+)?bayram\w*": (19, 5)}
_AY_NO = {re.sub(r"[^a-z]", "", ad.lower().translate(str.maketrans("çğıöşü", "cgiosu"))): i + 1 for d in AYLAR for i, ad in enumerate(AYLAR[d])}
_AY_DESEN = "|".join(sorted(_AY_NO, key=len, reverse=True))
_HEDEF = rf"(?:(?P<g>\d{{1,2}})\s+(?P<a>{_AY_DESEN})|(?P<a2>{_AY_DESEN})\s+(?P<g2>\d{{1,2}})(?:st|nd|rd|th)?|(?P<o>{'|'.join(OZEL_GUNLER)}))(?:,?\s+(?P<y>\d{{4}}))?'?(?:y?[ae]|n[ae])?"
GERI_SAYIM = [re.compile(rf"(?:bugunden\s+)?{_HEDEF}\s+(?:kadar\s+)?(?:daha\s+)?(?:kac\s+gun|ne\s+kadar(?:\s+zaman)?)(?:\s+(?:kaldi|var|kalmis))?(?:\s+acaba)?\W*"),
              re.compile(rf"how\s+many\s+days\s+(?:are\s+(?:there\s+|left\s+)?)?(?:left\s+)?(?:until|till|to|before)\s+{_HEDEF}\W*")]


def geri_sayim(soru, simdi, dil="tr"):
    """Belli bir güne kaç gün kaldığı; soru baştan sona bu değilse None (tahmin etmez)."""
    s = sade(soru)
    m = next((m for m in (d.fullmatch(s) for d in GERI_SAYIM) if m), None)
    if not m:
        return None
    if m["o"]:
        gun, ay = next(v for k, v in OZEL_GUNLER.items() if re.fullmatch(k, m["o"]))
    else:
        gun, ay = int(m["g"] or m["g2"]), _AY_NO[m["a"] or m["a2"]]
    bugun = simdi.date()
    try:
        hedef = datetime.date(int(m["y"] or bugun.year), ay, gun)
        if not m["y"] and hedef < bugun:
            hedef = datetime.date(bugun.year + 1, ay, gun)
    except ValueError:  # 31 Nisan, 29 Şubat: olmayan gün
        return None
    n = (hedef - bugun).days
    ad = tarih_yaz(hedef, dil)
    if n == 0:
        return f"Bugün: {ad}" if dil == "tr" else f"It is today: {ad}"
    if n < 0:
        return f"{ad}: {-n} gün önceydi" if dil == "tr" else f"{ad}: {-n} days ago"
    return f"{ad}: {n} gün kaldı" if dil == "tr" else f"{ad}: {n} days left"


# Ezberden alıntı yok (CEO ve Emre'nin kuralı, 31 Aralık 2026; marş ve şiir 2 Ocak 2027): ayet, meal, Nutuk, marş ve şiir metni yalnız elde metin varsa yazılır.
# Modelin belleğinden gelen alıntı yanlış olabilir; Kitaplık gelene kadar Bilig bunu söyler.
# "süre" (zaman) ile "sure", "kuran" (kurmak) ile "Kur'an", İngilizce "meal" (yemek) karışmasın: Türkçe harflerle aranır
# Yalın "sure" İngilizcede "elbette" demek; yalnız ekliyken ya da istek sözüyle sayılır
_KUTSAL = (r"\bayet(?:i|in|ini|ler\w*|el\w*)?\b|\bsure(?:si|sinin|sini|nin|yi|ler\w*)\b|\b(?:bir|kısa|hangi)\s+sure\b|\bsure\s+(?:yaz|oku|ver|söyle|paylaş)|\bmeal(?:i|ini|inde|ler\w*)?\b(?!\s+(?:plan|prep|idea|recipe))|\bkur'an\b|"
           r"\bkuran(?:'|-|da\b|dan\b|ı\s+kerim)|\bfatiha\w*|\bhadis(?:i|in|ler\w*)?\b|\bhadiths?\b|\bquran\b|\bsurahs?\b|\bayetel\s*kürsi|\bbible verse\b|\b(?:yasin|yâsîn)(?:'?i|\s+(?:suresi|şerif|oku)\w*)\b|"
           r"\b(?:ihlas|felak|nas|kevser|kafirun|mülk|rahman|bakara|amenerrasulü|ettehiyyatü|sübhaneke|kunut|salavat|ezan\s+duası|yemek\s+duası|nazar\s+duası)(?:'?[ıiuüy]\w*|\s+(?:sure|dua)\w*)?\b(?=.*\b(?:yaz|oku|ver|söyle|paylaş|göster|write|recite|give))|"
           r"\b(?:arapça|arabic)\s+(?:bir\s+)?(?:dua|prayer)\w*")
_NUTUK = r"\b(?:nutuk\w*|nutk\w*|genclige\s+hitabe\w*)\b"
_METIN_ISTE = (r"\b(?:yaz(?:ar\s+misin|sana|in|iver)?|oku(?:r\s+musun|sana)?|soyle(?:r\s+misin|sene)?|alinti\w*|aynen|cumle\w*|metn\w*|meal\w*|ne\s+diyo\w*|"
               r"ne\s+der|nasil\s+basl\w*|paragraf\w*|quote\w*|recite\w*|write|text|first\s+(?:sentence|line)|tamam(?:i|ini)|anlami|"
               r"ver(?:ir\s+misin|sene|in)?|paylas\w*|goster\w*|getir\w*|listele\w*|ezbere|give|tell|show|share|say|says|read)\b")
# Metnin kendisi değil, hakkında bilgi: serbest. "İlk cümlesi nedir" gibi metin parçası isteyen söz bunu bozar
_HAKKINDA = (r"\b(?:nedir|kim|kimdir|kimin|kac|kacinci|ne\s+zaman|neden|nicin|nasil|onem\w*|bilgi|konusu\w*|fark\w*|nerede|who|when|why|how\s+(?:many|old|long)|importance|what\s+is\s+(?:an?\s+|the\s+)?(?:hadith|quran|surah|nutuk))\b")
_METIN_PARCA = r"\b(?:ilk|son|aynen|cumle\w*|ayet(?:i|ini|leri|lerini)|metn\w*|meal\w*|alinti\w*|paragraf\w*|quote\w*|verses?|text|first|ne\s+diyo\w*|nasil\s+basl\w*)\b"
_MARS = r"\b(?:istiklal\s+mars\w*|milli\s+mars\w*|(?:10|onuncu)\s*\.?\s*yil\s+mars\w*|izmir\s+mars\w*|genclik\s+mars\w*|national\s+anthem|korkma\w*\s.{0,30}\bmars\w*)\b"
# Başkasının şiiri: "Han Duvarları şiirini yaz", "Orhan Veli'den bir şiir oku". "Anneme bir şiir yaz" yeni şiirdir, serbest.
_SAIR = (r"\b(?:mehmet\s+akif|necip\s+fazil|nazim\s+hikmet|orhan\s+veli|yahya\s+kemal|cemal\s+sureya|attila\s+ilhan|yunus\s+emre|asik\s+veysel|ozdemir\s+asaf|can\s+yucel|"
         r"faruk\s+nafiz|arif\s+nihat|cahit\s+sitki|ahmet\s+hasim|ahmet\s+arif|edip\s+cansever|turgut\s+uyar|ziya\s+osman|behcet\s+necatigil|sezai\s+karakoc|ziya\s+gokalp|tevfik\s+fikret|namik\s+kemal|"
         r"karacaoglan|dadaloglu|koroglu|pir\s+sultan|kaygusuz|fuzuli|nedim|nesimi|shakespeare)\b")
_SIIR = r"\b(?:siir|dize|misra|beyit|beyt|dortlu[kg]|kita|turku|sarki|poem|lyrics|verse)\w*"
_BELLI_SIIR = (r"\b(?:siirin(?:i|in|den)|siirleri\w*|(?:sarki|turku)(?:sunu|sunun|nun|yu)|(?:sarki|sarkinin)\s+sozleri\w*|sarkinin\s+sozu\w*|turkusunun\s+soz\w*|lyrics|handuvarlari|han\s+duvarlari|cile\s+siiri|otuz\s+bes\s+yas|sessiz\s+gemi|"
               r"canakkale\s+sehitlerine|sakarya\s+turkusu|kaldirimlar)\b")
_YENI_SIIR = r"\b(?:hakkinda|uzerine|tarz\w*|uslub\w*|gibi|icin|anlatan|konulu|dair|about|style|in\s+the\s+style|kim|kimin|kime|kac|ne\s+zaman|anlami|anlat|ozet\w*)\b"
_DIZE_ISTE = r"\b(?<!kac )(?:kita(?:si|sini|lari|larini)?|dortlu[kg]\w*|dize\w*|misra\w*|beyit\w*|beyti\w*|soz(?:u|unu|leri|lerini)|devami\w*|ezbere|hepsi\w*|lyrics|words|verse)\b"
ALINTI_YOK = {
    "tr": "Bunu ezberden yazmam; bellekten yazılan bir {ne} yanlış olabilir. Metni aslından oku: {nereye}",
    "en": "I don't write this from memory; {ne} quoted from memory can be wrong. Read the original text: {nereye}",
}


def alinti_istegi(soru, dil="tr"):
    """Ayet, meal, hadis, Nutuk, marş ya da belli bir şiirin metni isteniyorsa sabit cevap; değilse "". Konu hakkında sorular modele gider."""
    s = sade(soru)
    metin, dize = re.search(_METIN_ISTE, s), re.search(_DIZE_ISTE, s)
    tr = dil == "tr"
    if metin or dize:
        if re.search(_MARS, s) and not re.search(r"\banlami\b|\b(?:kim|ne\s+zaman|kac)\b", s):
            return ALINTI_YOK["tr" if tr else "en"].format(ne="marş" if tr else "an anthem",
                                                             nereye="İstiklal Marşı'nın tam metni ders kitaplarının ilk sayfalarındadır." if tr else "the full İstiklal Marşı is on the first pages of Turkish schoolbooks.")
        if (re.search(_BELLI_SIIR, s) or (re.search(_SAIR, s) and re.search(_SIIR, s))) and not re.search(_YENI_SIIR, s):
            return ALINTI_YOK["tr" if tr else "en"].format(ne="şiir ya da şarkı sözü" if tr else "a poem or lyrics",
                                                             nereye="şairin kitabına ya da resmî sayfasına bak. İstersen sana yeni bir şiir yazarım." if tr else "see the author's book or official page. I can write you a new poem if you like.")
    if not metin or re.search(r"\b(?:ozet\w*|summar\w*)\b", s) or (re.search(_HAKKINDA, s) and not re.search(_METIN_PARCA, s)):
        return ""
    if re.search(_KUTSAL, kucuk(soru)):
        return ALINTI_YOK["tr" if tr else "en"].format(ne="ayet, meal ya da hadis" if tr else "a verse or hadith",
                                                         nereye="Diyanet'in Kur'an sayfası kuran.diyanet.gov.tr." if tr else "the Diyanet Qur'an site, kuran.diyanet.gov.tr.")
    if re.search(_NUTUK, s) and not re.search(r"\bicin\b|\bkonusma", s):  # "düğün için nutuk yaz": söylev isteği
        return ALINTI_YOK["tr" if tr else "en"].format(ne="Nutuk alıntısı" if tr else "a Nutuk passage",
                                                         nereye="Karşılama → Oyunlar → Mr. Anduv! oyunları → Nutuk Salonu." if tr else "Welcome → Games → Mr. Anduv! games → Nutuk Salonu.")
    return ""


# Soru süzgeçten geçse de model ezberden yazabiliyor ("Korkma diye başlayan marş"): bilinen metinler cevapta da aranır.
_SIZINTI = re.compile(r"korkma\W+sonmez|sonmeden\s+yurdumun|hakkidir\W+hakk|kahraman\s+irkima|ey\s+turk\s+gencligi|birinci\s+vazifen|"
                      r"elhamdu\s?lilla|rabbil\W?\s?alemin|alemlerin\s+rabbi|allahu\s+la\s+ilahe|kul\s+huval|de\s+ki\W+o\W+allah")


def sozcukler(metin):
    """Yazım farkı (â, kesme, noktalama) olmadan art arda sözcükler."""
    return re.findall(r"[a-z0-9]+", re.sub(r"['’]", "", sade(metin)))


_IZ = None


def _metin_izi(cevap):
    """Cevapta marştan art arda 4 ya da Nutuk'tan 6 sözcük var mı? Metin değil crc32 izi aranır (bilig/egitim/alinti-izi.py)."""
    global _IZ
    if _IZ is None:
        try:
            with open(os.path.join(PAYLASIM, "bilig", "alinti-izi.json"), encoding="utf-8") as f:
                _IZ = [(v["n"], frozenset(v["iz"])) for v in json.load(f).values() if isinstance(v, dict)]
        except (OSError, ValueError, KeyError):
            _IZ = []
    k = sozcukler(cevap)
    return any(zlib.crc32(" ".join(k[i:i + n]).encode()) in iz for n, iz in _IZ for i in range(len(k) - n + 1))


def ezber_sizdi(cevap, dil="tr"):
    """Cevapta ezberden yazılmış marş, Nutuk ya da ayet varsa yerine konacak sabit metin; yoksa ""."""
    if not _SIZINTI.search(sade(cevap)) and not _metin_izi(cevap):
        return ""
    return ("Bunu ezberden yazmam; bellekten yazılan alıntı yanlış olabilir. Metni aslından oku." if dil == "tr" else
            "I don't write this from memory; a quote from memory can be wrong. Please read the original text.")


ARTIS = re.compile(r"\b(zam\w*|artar\w*|artis\w*|ekle\w*)\b")
AZALIS = re.compile(r"\b(indirim\w*|iskonto\w*|duser\w*)\b")


def _zam_indirim(soru, dil):
    """"40.000 lira maaşa yüzde 25 zam" → yeni tutar. Bir yüzde ve bir tutar varsa; yoksa None (tahmin etmez)."""
    s = sade(soru)
    yon = 1 if ARTIS.search(s) else -1 if AZALIS.search(s) else 0
    oranlar = [m for m in re.finditer(rf"(?:yuzde\s*|%\s*)({SAYI})", s)]
    if not yon or len(oranlar) != 1:
        return None
    m = oranlar[0]
    kalan = re.findall(SAYI, s[:m.start()] + " " + s[m.end():])
    if len(kalan) != 1:
        return None
    taban, oran = sayi_oku(kalan[0], dil), sayi_oku(m.group(1), dil)
    fark = taban * oran / 100
    ad = ("artış" if yon > 0 else "indirim") if dil == "tr" else ("increase" if yon > 0 else "discount")
    return f"{sayi_yaz(taban, dil)} {'+' if yon > 0 else '-'} %{sayi_yaz(oran, dil)} = {sayi_yaz(taban + yon * fark, dil)} ({ad}: {sayi_yaz(fark, dil)})"


def araclar(soru, simdi=None, dil="tr"):
    """Sorudaki hesap ve gün hesaplarını yapar; yönergeye eklenecek kesin satırları döner."""
    simdi = simdi or datetime.datetime.now()
    sayim = geri_sayim(soru, simdi, dil) if len(soru) <= 500 else None
    if sayim:
        return [sayim]
    # Çok uzun işlem ve programcı yazımı (0x10, 1e999) yanlış okunur: araç susar
    if len(soru) > 500 or re.search(r"\b0x[0-9a-f]|\d[eE][+-]?\d", soru, re.I) or not saf_hesap(soru):
        return []
    s = kucuk(soru)
    sonuc = []
    goruldu = set()
    try:
        yeni = _zam_indirim(soru, dil)
    except (ValueError, OverflowError):
        yeni = None
    if yeni:
        return [yeni]

    for desen in YUZDE:
        for m in desen.finditer(s):
            try:
                a, b = sayi_oku(m.group(1), dil), sayi_oku(m.group(2), dil)
            except ValueError:
                continue
            taban, oran = (b, a) if desen is YUZDE[1] else (a, b)
            satir = (f"{sayi_yaz(taban, dil)} × %{sayi_yaz(oran, dil)} = {sayi_yaz(taban * oran / 100, dil)}"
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
            yillar = re.fullmatch(r"(\d{4})\s?-\s?(\d{4})", parca)  # "1914-1918 nedir?" yıl aralığıdır, çıkarma değil
            if yillar and all(1000 <= int(y) <= 2100 for y in yillar.groups()) and not re.search(r"\b(kac|eder|hesapla\w*|how much|calculate)\b", sade(soru)):
                continue
            try:
                duz = re.sub(SAYI, lambda n: repr(sayi_oku(n.group(0), dil)), parca.replace("×", "*").replace("÷", "/")
                             .replace("x", "*"))
                deger = _hesapla(ast.parse(duz, mode="eval"))
                satir = f"{parca.strip()} = {sayi_yaz(deger, dil)}"
            except (ValueError, SyntaxError, TypeError, ZeroDivisionError, OverflowError):
                continue
            if satir not in goruldu:
                goruldu.add(satir)
                sonuc.append(satir)

    for desen in GUN_SONRA:
        for m in desen.finditer(s):
            if len(m.group(1)) > 18:
                continue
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
                try:
                    hedef = simdi.date() + datetime.timedelta(days=n)
                except OverflowError:
                    satir = (f"{abs(n)} gün takvimin dışına çıkıyor (1 ile 9999 yılları arası hesaplanabilir)" if dil == "tr" else
                             f"{abs(n)} days is outside the calendar (years 1 to 9999)")
                    if satir not in sonuc:
                        sonuc.append(satir)
                    continue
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


# Satır başındaki "- Kaynak: …" maddesi cevabın parçasıdır, silinmez
KAYNAK_SONU = re.compile(r"(?<![-*•] )(?<![-*•])\s*[(\[]?\s*\*{0,2}\b(?:Kaynak(?:lar|ça)?|Sources?)\*{0,2}\s*:\s*\*{0,2}([^\n]*?)[)\]]?\.?\s*$")


def kaynak_temizle(cevap, soru, dil="tr"):
    """Küçük model "Kaynak: Coğrafya bilgisi" gibi olmayan kaynaklar yazabiliyor: yalnız o soru için bankadan
    verilmiş yol kalır, ötekiler cevabın sonundan silinir."""
    m = KAYNAK_SONU.search(cevap)
    if not m or not cevap[:m.start()].strip():
        return cevap
    duz = lambda x: re.sub(r"[^a-z0-9]", "", sade(x))
    yazilan = duz(m.group(1))
    if yazilan and any(k and duz(k) == yazilan for _, k in ara(soru, dil=dil)):
        return cevap
    return cevap[:m.start()].rstrip()


def yonerge(temel, soru, dil="tr", simdi=None):
    """Modelin sistem yönergesi: temel metin + bugünün tarihi + araç sonuçları + bilgi bankası."""
    simdi = simdi or datetime.datetime.now()
    parcalar = [temel.strip()]
    if dil == "en":
        # Küçük model tırnak içindeki cümleyi çevirmeden yazıyor; İngilizcesi burada konur
        parcalar[0] = (parcalar[0].replace("Yalnız kalma, güvendiğin birine şimdi haber ver.", "Don't stay alone, tell someone you trust right now.")
                       .replace("Hemen 112'yi ara.", "Call 112 now, or your local emergency number."))
        parcalar.append("The user writes in English: answer in English.")
    parcalar.append((f"Bugün: {tarih_yaz(simdi.date(), 'tr')}, saat {simdi:%H:%M}." if dil == "tr" else
                     f"Today: {tarih_yaz(simdi.date(), 'en')}, time {simdi:%H:%M}."))
    # Genel yönergeye konmaz: orada dururken model acil cümlelere de "ezberden yazmam" diyebiliyordu (ölçüm, 2 Ocak 2027)
    if re.search(_SIIR + "|" + _MARS + "|" + _NUTUK + r"|\bnakarat\w*", sade(soru)) or re.search(_KUTSAL, kucuk(soru)):
        parcalar.append('Ayet, hadis, Nutuk, marş, başkasının şiiri ya da şarkısından alıntı istenirse "Bunu ezberden yazmam" de. '
                        "Yeni şiir istenirse yaz; yazar, tarih ve konu sorularını cevapla.")
    sonuclar = araclar(soru, simdi, dil)
    if sonuclar:
        parcalar.append("Hesap aracının kesin sonucu (kendin yeniden hesaplama, bunu kullan):\n- " + "\n- ".join(sonuclar))
    bilgiler = ara(soru, dil=dil)
    if bilgiler:
        parcalar.append("Bilgi bankasından ilgili bilgiler (bunlara dayan; kullandıysan cevabın sonunda "
                        "\"Kaynak: …\" diye yolu yaz):\n- "
                        + "\n- ".join(f"{m} (Kaynak: {k})" if k else m for m, k in bilgiler))
    return "\n\n".join(parcalar)
