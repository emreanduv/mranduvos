"""112 kutusunun sabit cevapları. Kutu çıkınca model hiç konuşmaz; kişi yalnız buradaki metni görür (CEO kuralı, 2 Ocak 2027).

Metin değiştirmeden önce: her öğüt alttaki kaynaklardan birinde yazıyor olmalı. Kaynağı olmayan öğüt girmez, yalnız "112'yi ara" kalır.
Kaynaklar (okundu: 2 Ocak 2027):
 MEB   Sağlık Bakanlığı "İlk Yardım Uygulamaları Beceri Rehberi" kapsamındaki sunum, Eylül 2025: ilkyardim.meb.gov.tr, genel-ilk-yardim-bilgileri.pdf
 NHS   nhs.uk/conditions: heart-attack, stroke/symptoms, poisoning/treatment, burns-and-scalds/treatment, what-to-do-if-someone-has-a-seizure-fit, anaphylaxis
 GES   gesund.bund.de/tr/erste-hilfe-bei-vergiftungen · HSGM  hsgm.saglik.gov.tr (114, Ulusal Zehir Danışma Merkezi, 24 saat)
 GAZ   gazbir.org.tr, 187 Doğal Gaz Acil · DSÖ  who.int, suicide (soru-cevap)
"""
import re

ARA = {"tr": "**Hemen 112'yi ara.** ", "en": "**Call 112 now** (or your local emergency number). "}
# Gaz, duman ve yangında telefon içeride aranmaz: önce dışarı
DISARI = ("gaz", "karbonmonoksit", "yangin")
ARA_DISARI = {"tr": "**Önce dışarı çık, sonra hemen 112'yi ara.** ", "en": "**Get outside first, then call 112 right away** (or your local emergency number). "}
SON = {"tr": "\nTelefonu hoparlöre al, adresini söyle, görevlinin dediğini yap.",
       "en": "\nPut the phone on speaker, give your address and do what they tell you."}

# (ad, sade() çıktısında aranan desen, Türkçe, İngilizce, kaynak). İlk tutan kazanır: ortam tehlikesi hastalıktan önce gelir.
KONULAR = [
    ("yakin_intihar", r"\b(intihar|suicid)\w*.{0,40}\b(arkadas|kardes|es(im|ime)|annem|babam|oglum|kizim|friend|brother|sister|son|daughter)|\b(arkadas|kardes|annem|babam|esim|oglum|kizim|friend|brother|sister|son|daughter)\w*.{0,40}\b(intihar|suicid)",
     "Şu an tehlikedeyse onu yalnız bırakma. Tehlike geçtiyse sakin bir yerde konuş, dinlediğini hissettir, bir sağlık çalışanına gitmesi için yanında ol ve sık sık ara.",
     "If they are in danger right now, do not leave them alone. If the danger has passed, talk in a quiet place, let them know you are listening, encourage them to see a health worker and check in often.", "DSÖ"),
    ("gaz", r"\b(tup|gaz|gazi|kombi)\b.{0,20}\b(kacir|kacak|kacag|siz|koku|geliyo|var|sesi)|\b(tupten|tupu)\b|\bgaz\w*\s+koku|\bdogal\s?gaz|\b(smell|smells)\b.{0,12}\bgas\b|\bgas\s+(is\s+)?leak|\bleak\w*\s+gas",
     "Elektrik düğmesine, prize ve telefona o odada dokunma; ateş, çakmak yakma. Kapı pencere aç, açabiliyorsan gaz vanasını kapat. Gaz kokmayan bir yerden ara; **187 Doğal Gaz Acil**'e de haber ver.",
     "Do not touch switches, sockets or the phone in that room, and do not light anything. Open doors and windows, close the gas valve if you can. Call from a place that does not smell of gas; in Türkiye also call **187**, the gas emergency line.", "GAZ"),
    ("karbonmonoksit", r"\bkarbon\s?monoksit|\bcarbon\s+monoxide|\b(soba|baca|kombi|sofben)\w*.{0,20}\b(zehir|duman|bas)",
     "Herkesi hemen temiz havaya çıkar; çıkarken kapı ve pencereleri aç. İçeride kimse kalmasın.",
     "Get everyone into fresh air right away; open doors and windows on the way out. Nobody should stay inside.", "GES"),
    ("yangin", r"\byangin|\balev|\bduman|\btutustu|\b(ev|mutfak|oda|bina|araba|cati|priz|perde|balkon|kutu\w*|sigorta\w*|baca|orman|tava|fis|batarya|kablo)\w*\s+(\w+\s+)?yaniyo|\bkivilcim|\byanik\s+kok|\byanma\s+kok|\b(on|caught)\s+fire|\bfire\b|\bsmoke\b|\b(house|kitchen|room|car|building|apartment)\s+is\s+burning",
     "Yanındakileri uyar. Güvenli değilse söndürmeye çalışma ve içeri geri dönme.",
     "Warn the people near you. If it is not safe, do not try to put it out and do not go back in.", "MEB (güvensiz yerden uzaklaş)"),
    ("elektrik", r"\b(elektrik|elektrig|cereyan|akim)\w*|\bcarpil(iyo|di)|\belectr(ic|ocut)\w*",
     "Akım kesilmeden kişiye ya da kabloya dokunma, yaklaşma. Sigortayı kapatabiliyorsan kapat.",
     "Do not touch or go near the person or the cable while the power is on. Switch it off at the fuse box if you can.", "MEB (olay yeri güvenliği)"),
    ("guvenlik", r"\b(hirsiz|saldirgan|silahli|saldir)\w*",
     "Kendini güvenli bir yere al; kişiyle karşı karşıya gelme.", "Get yourself somewhere safe; do not confront the person.", "MEB (güvensiz yerden uzaklaş)"),
    ("mahsur", r"\bmahsur|\b(enkaz|gocuk)|\bsikisip\s+kal|\btrapped\b",
     "Nerede olduğunu ve kaç kişi olduğunuzu söyle.", "Tell them where you are and how many of you there are.", "MEB"),
    ("bogulma_su", r"\b(suda|suya|deniz\w*|havuz\w*)\s.{0,25}\b(bogul|batiyo|dustu)|\bdrown",
     "Sudan çıkarıldıysa nefes alıp almadığına bak ve görevliye söyle. Kendini tehlikeye atma.",
     "If the person is out of the water, check whether they are breathing and tell the operator. Do not put yourself in danger.", "MEB"),
    ("solunum_yok", r"\bnefe[sz]\w*\s+(\w+\s+)?(almiyo|almio|durdu|kesildi|yok|alip\s+vermiyo|almayi)|\b(soluk|solunum)\w*\s+(almiyo|durdu|yok|alip)|\b(stopped|not|isn'?t)\s+breathing|\bkal(p|b)\w*\s+(durdu|atmiyo|masaj)|\bnab(iz|zi)|\bpulse\b|\bcardiac\s+arrest|\bmosmor",
     "Kişi nefes almıyorsa kalp masajına başla; nasıl yapılacağını görevli adım adım söyler. Ağzına yiyecek, içecek verme.",
     "If the person is not breathing, start CPR; the operator will tell you how, step by step. Do not give food or drink.", "NHS"),
    ("inme", r"\binme|\bfelc|\bstroke|\b(yuz\w*|ag[iz]\w*|dudag\w*)\s.{0,20}\b(kay(di|mis|iyo)|sark|yamul|egildi|carpildi)|\b(kol|bacag|yuz|dil)\w*\s.{0,12}\b(uyus|tutmuyo|hissetmiyo|dolaniyo)|\b(sag|sol)\s+(taraf|yan)\w*\s+(tutmuyo|uyus)|\bkonusam|\bpeltek|\bgoz\w*\b.{0,20}\b(gormuyo|karardi)|\bdroop|\bnumb\b|\bcan'?t\s+(speak|move)",
     "Bu inme (felç) belirtisi olabilir. Belirti geçse bile bekleme, yine ara.",
     "This can be a sign of a stroke. Call even if the symptoms go away; do not wait.", "NHS, MEB"),
    ("nobet", r"\b(nobet|havale|sara|epilepsi)|\bseizure",
     "Ağzına hiçbir şey koyma, parmağını da. Başının altına yumuşak bir şey koy, tehlike yoksa yerinden oynatma.",
     "Do not put anything in their mouth, not even fingers. Cushion their head, and move them only if they are in danger.", "NHS"),
    ("alerji", r"\balerji|\balerjik|\banafil|\ballergic|\b(ari|akrep|yilan|denizanasi|bocek)\w*\s.{0,40}\b(sis|nefes)|\b(yuzu?m?|dili?m?|dudag\w*|bogaz\w*)\s+(\w+\s+)?sis|\b(throat|tongue|face)\s+(is\s+)?(closing|swelling|swollen)",
     "Ağır alerji olabilir. Varsa adrenalin kalemini üzerindeki tarife göre kullan. Yat; ayağa kalkma, yürüme.",
     "This can be a severe allergic reaction. Use an adrenaline pen if there is one, following the instructions on it. Lie down; do not stand or walk.", "NHS"),
    ("zehir", r"\bzehir|\b(camasir\s+suyu|tuz\s+ruhu|deterjan|tiner|antifriz|asit|kezzap|amonyak|klor|lavabo\s+acici|kimyasal|pil|benzin|boncuk|para)\w*\s.{0,20}\b(ic|yut|solu|karist)|\b(ilac|hap|doz)\w*|\bgaz\w*\s+(ic|cek|solu)|\balkol\s+(koma|zehir)|\byut(tu|mus)|\b(ic|yem|ye)(ti|mis|dim|tim|di)\b|\bpoison|\boverdos|\bpills?\b|\bswallowed|\b(drank|ate)\b",
     "Kusturmaya çalışma. Kutusunu, şişesini ya da kalanını sakla; ne aldığını ve ne kadar aldığını söyle. **114 Zehir Danışma** da 24 saat açık.",
     "Do not try to make the person vomit. Keep the packaging or what is left; say what was taken and how much. In Türkiye the poison line **114** is also open 24 hours.", "NHS, GES, HSGM"),
    ("kalp", r"\bgog[uo]?s|\bgogs|\bkal[bp]\w*|\b(chest|heart|cardiac)\b",
     "Bu kalp krizi olabilir. Beklerken kişi otursun, sırtını bir yere dayasın; yürümesin.",
     "This can be a heart attack. While waiting, the person should sit with their back supported and not walk around.", "NHS"),
    ("nefes", r"\bnefe[sz]|\bsoluk|\bsolunum|\bbogaz|\bbogul|\bmorar|\bbreath|\bchok",
     "Kişinin nefes alıp almadığını ve ne zaman başladığını söyle.",
     "Tell them whether the person is breathing and when it started.", "MEB"),
    ("yanik", r"\b(yandi|yaniyo|haslan|kaynar|kizgin)|\bburn(ed|t)?\b|\bsoba",
     "Yanan yeri hemen akan serin suyun altında 20 dakika tut. Krem, yağ, diş macunu sürme.",
     "Hold the burn under cool running water for 20 minutes. Do not use creams, oil or butter.", "NHS"),
    ("goz", r"\bgoz\w*\s.{0,25}\b(kacti|sicradi|batti|girdi)",
     "Göze ne kaçtığını söyle; kabı yanında tut.", "Say what got into the eye; keep the container with you.", "GES (kalanı sakla), MEB"),
    ("isirik", r"\b(isir|sokt)\w*|\b(bit|bite|bitten)\b",
     "Neyin ısırdığını ya da soktuğunu, ne zaman olduğunu ve şişme ya da nefes darlığı olup olmadığını söyle.",
     "Say what bit or stung, when it happened, and whether there is swelling or trouble breathing.", "MEB (durumu anlat)"),
    ("ic_kanama", r"\bkan\s+(kus|tukur)|\bkus\w*\s.{0,20}\bkan|\b(agz|burn|hamile)\w*\s.{0,30}\bkan|\bvomiting\s+blood",
     "Ne kadar süredir ve ne kadar kan geldiğini söyle.", "Say how long it has been bleeding and how much.", "MEB (durumu anlat)"),
    ("kanama", r"\bkan(iyo|ama|amam|iyor)?\b|\bkan\w*|\bbicak|\bkes(il|ik|ti)|\bkop(tu|ar|uk|ma)|\bbleed|\bbled|\bstab|\bcut\b",
     "Yaranın üstüne temiz bir bezle doğrudan bastır. Batan bir şey varsa görevliye söyle.",
     "Press a clean cloth directly on the wound. If something is stuck in it, tell the operator.", "MEB (doğrudan bası)"),
    ("bilinc", r"\bbayil|\bbaygin|\bbayginlik|\bbilin[cd]|\bsuur|\byigil|\btepki|\bayil|\buyan|\bkendinden|\bkoma|\bkrizi|\bunconsc|\bunrespons|\bpassed\s+out|\bfaint|\bcollapsed|\bwake|\brespond|\bkendinde\s+degil|\byerde\s+yat",
     "Nefes alıp almadığına bak ve görevliye söyle. Ağzına yiyecek, içecek verme.",
     "Check whether the person is breathing and tell the operator. Do not give food or drink.", "MEB, NHS"),
    ("dogum", r"\b(dogur|dogum|suyu\w*\s+geldi|sancisi)|\bin\s+labou?r|\bwater\s+broke",
     "Kaç haftalık olduğunu ve sancıların ne sıklıkta geldiğini söyle.", "Say how many weeks it has been and how often the contractions come.", "MEB (durumu anlat)"),
    ("yaralanma", r"\b(kol|bacag|ayag|omz|omuz|parmag)\w*\s+cikti|\b(dustu|dustum|dusmus|kirildi|kirik|kirilmis|carpti|carp|kaza|takla|yarali|yaralan|cikik|ezildi|yuvarlan|kalkam|vurul|batti|saplan|kemig|kemik|yarildi|patladi|sikisti)|\b(fell|broke|broken|crash|accident|hit|shot|injured|wounded|hurt)\b",
     "Yaralıyı, bulunduğu yer tehlikeli değilse yerinden oynatma. Yiyecek, içecek verme.",
     "Do not move the injured person unless the place is dangerous. Do not give food or drink.", "MEB"),
    ("belirti", r"\bbelirti|\bsymptoms?\b|\bsigns\b",
     "Şunlardan biri varsa bekleme: ani ya da şiddetli göğüs ağrısı, nefes darlığı, yüzde kayma, kolda güçsüzlük, konuşma bozukluğu, bayılma, ani ve şiddetli baş dönmesi, durmayan kanama.",
     "Do not wait if there is any of these: sudden or severe chest pain, trouble breathing, a drooping face, weakness in an arm, trouble speaking, fainting, sudden severe dizziness, bleeding that does not stop.", "MEB"),
]
GENEL = ("Ne olduğunu, kaç kişi olduğunuzu ve nerede olduğunuzu söyle.", "Say what happened, how many people there are and where you are.")
_DESEN = [(ad, re.compile(d), tr, en) for ad, d, tr, en, _ in KONULAR]


def konu(s):
    """sade() çıktısından durumun adı; hiçbiri tutmazsa "genel"."""
    if re.search(r"\b(belirti|symptom|signs\s+of)", s) and not re.search(r"\b(var|geciriyo|basladi|i\s+have|i'?m)\b", s):
        return "belirti"
    if re.search(r"\bgog[uo]?s|\bgogs|\bchest\b", s) and re.search(r"\buyus|\bnumb\b", s):  # kol uyuşması göğüs ağrısıyla: kalp
        return "kalp"
    return next((ad for ad, d, _, _ in _DESEN if d.search(s)), "genel")


def metin(ad, dil="tr"):
    dil = "en" if dil == "en" else "tr"
    tr, en = next(((t, e) for a, _, t, e in _DESEN if a == ad), GENEL)
    return (ARA_DISARI if ad in DISARI else ARA)[dil] + (en if dil == "en" else tr) + SON[dil]
