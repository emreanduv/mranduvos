"""112 kutusunun sabit cevapları. Kutu çıkınca model hiç konuşmaz; kişi yalnız buradaki metni görür (CEO kuralı, 2 Ocak 2027).

Metin değiştirmeden önce: her öğüt alttaki kaynaklardan birinde yazıyor olmalı. Kaynağı olmayan öğüt girmez, yalnız "112'yi ara" kalır.
Duruma özel öğüt yalnız TEK ve net durumda verilir; cümlede birden çok durum varsa ya da biri çıkamıyor, nefes alamıyorsa genel metin çıkar (konu()).
Kaynaklar (okundu: 2 Ocak 2027):
 MEB   Sağlık Bakanlığı "İlk Yardım Uygulamaları Beceri Rehberi" kapsamındaki sunum, Eylül 2025: ilkyardim.meb.gov.tr, genel-ilk-yardim-bilgileri.pdf
 NHS   nhs.uk/conditions: heart-attack, stroke/symptoms, poisoning/treatment, burns-and-scalds/treatment, what-to-do-if-someone-has-a-seizure-fit, anaphylaxis, acid-and-chemical-burns; nhs.uk/baby/first-aid-and-safety/first-aid/what-to-do-if-your-child-has-an-accident (batan cisim)
 SJA   sja.org.uk/first-aid-advice (NHS'in ilk yardım sayfası buraya yönlendirir): tepkisiz ve normal nefes almayan kişiye hemen kalp masajı
 GES   gesund.bund.de/tr/erste-hilfe-bei-vergiftungen · HSGM  hsgm.saglik.gov.tr (114, Ulusal Zehir Danışma Merkezi, 24 saat)
 GAZ   gazbir.org.tr, 187 Doğal Gaz Acil · DSÖ  who.int, suicide (soru-cevap)
"""
import re

ARA = {"tr": "**Hemen 112'yi ara.** ", "en": "**Call 112 now** (or your local emergency number). "}
# Gaz, duman ve yangında önce dışarı; çıkamayan (üst kat, yatalak, kapalı yol) beklemesin, hemen arasın
DISARI = ("gaz", "karbonmonoksit", "yangin")
ARA_DISARI = {"tr": "**Çıkabiliyorsan önce dışarı çık, sonra hemen 112'yi ara. Çıkamıyorsan olduğun yerden hemen ara.** ", "en": "**If you can get out, go outside first, then call 112 right away. If you cannot get out, call now from where you are** (or your local emergency number). "}
# Gazda telefon o odada kullanılmaz; "olduğun yerden ara" denmez
ARA_GAZ = {"tr": "**Çıkabiliyorsan önce dışarı çık, sonra hemen 112'yi ara. Çıkamıyorsan gaz kokmayan bir odaya geç, oradan hemen ara.** ", "en": "**If you can get out, go outside first, then call 112 right away. If you cannot get out, move to a room that does not smell of gas and call from there** (or your local emergency number). "}
SON = {"tr": "\nTelefonu hoparlöre al, adresini söyle, görevlinin dediğini yap.",
       "en": "\nPut the phone on speaker, give your address and do what they tell you."}

# (ad, sade() çıktısında aranan desen, Türkçe, İngilizce, kaynak). Birden çoğu tutarsa konu() karar verir; tek ve net durum kalmazsa genel metin çıkar.
KONULAR = [
    ("yakin_intihar", r"\b(intihar|suicid)\w*.{0,40}\b(arkadas|kardes|es(im|ime)|annem|babam|oglum|kizim|friend|brother|sister|son|daughter)|\b(arkadas|kardes|annem|babam|esim|oglum|kizim|friend|brother|sister|son|daughter)\w*.{0,40}\b(intihar|suicid)",
     "Şu an tehlikedeyse onu yalnız bırakma. Tehlike geçtiyse sakin bir yerde konuş, dinlediğini hissettir, bir sağlık çalışanına gitmesi için yanında ol ve sık sık ara.",
     "If they are in danger right now, do not leave them alone. If the danger has passed, talk in a quiet place, let them know you are listening, encourage them to see a health worker and check in often.", "DSÖ"),
    ("gaz", r"\b(tup|gaz|gazi|kombi)\b.{0,20}\b(kacir|kaciy|kacti|kacak|kacag|siz|koku|geliyo|var|sesi)|\b(tupten|tupu)\b|\bgaz\w*\s+koku|\bdogal\s?gaz|\b(smell|smells)\b.{0,12}\bgas\b|\bgas\s+(is\s+)?leak|\bleak\w*\s+gas",
     "Elektrik düğmesine, prize ve telefona o odada dokunma; ateş, çakmak yakma. Kapı pencere aç, açabiliyorsan gaz vanasını kapat. Gaz kokmayan bir yerden ara; **187 Doğal Gaz Acil**'e de haber ver.",
     "Do not touch switches, sockets or the phone in that room, and do not light anything. Open doors and windows, close the gas valve if you can. Call from a place that does not smell of gas; in Türkiye also call **187**, the gas emergency line.", "GAZ"),
    ("karbonmonoksit", r"\bkarbon\s?monoksit|\bcarbon\s+monoxide|\b(soba|baca|kombi|sofben)\w*.{0,30}\b(zehir|duman|bas|bayil|baygin|uyanm)",
     "Herkesi hemen temiz havaya çıkar; çıkarken kapı ve pencereleri aç. İçeride kimse kalmasın.",
     "Get everyone into fresh air right away; open doors and windows on the way out. Nobody should stay inside.", "GES"),
    ("yangin", r"\byangin|\balev|\bduman|\btutustu|\b(ev|mutfak|oda|bina|araba|cati|priz|perde|balkon|kutu\w*|sigorta\w*|baca(?![gk])|orman|tava|fis|batarya|kablo)\w*\s+(\w+\s+)?yaniyo|\bkivilcim|\b(fis|priz|kablo|sigorta|pano|batarya|sarj)\w*\s+(\w+\s+)?yan|\byanik\s+kok|\byanma\s+kok|\b(on|caught)\s+fire|\bfire\b|\bsmoke\b|\b(house|kitchen|room|car|building|apartment)\s+is\s+burning",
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
    ("solunum_yok", r"\bnefe[sz]\w*\s+(\w+\s+)?(almiyo|almio|durdu|kesildi|yok|alip\s+vermiyo|almayi)|\b(soluk|solunum)\w*\s+(almiyo|durdu|yok|alip)|\b(stopped|not|isn'?t)\s+breathing|\bkal(p|b)\w*\s+(durdu|atmiyo|masaj|yok\b)|\bnab(iz|zi)|\bpulse\b|\bcardiac\s+arrest|\bmosmor",
     "Kişi nefes almıyorsa kalp masajına başla; nasıl yapılacağını görevli adım adım söyler. Ağzına yiyecek, içecek verme.",
     "If the person is not breathing, start CPR; the operator will tell you how, step by step. Do not give food or drink.", "NHS"),
    ("kimyasal", r"(?=.*\b(asit|kezzap|kimyasal|camasir\s+suyu|tuz\s+ruhu|lavabo\s+acici|amonyak|klor|deterjan|kirec|tiner|acid|bleach|chemical)).*\b(dokul|sicra|temas|goz|yandi|yakti|kacti|in\s+(my|his|her)\s+eye|on\s+(my|his|her)\s+(skin|hand|arm|face|leg)|splash|spill)",
     "Değen yeri, gözse gözü, hemen bol akan suyla yıka; yaklaşık 1 saat ya da görevli gelene kadar sürdür. Kimyasal bulaşan giysiyi dikkatle çıkar. Üstüne krem ya da başka bir şey sürme. Neyin döküldüğünü söyle.",
     "Rinse the skin or the eye with plenty of running water right away, for about 1 hour or until help arrives. Carefully take off clothing that has the chemical on it. Do not put cream or anything else on it. Say what the chemical was.", "NHS"),
    ("batan", r"^(?!.*\bgoz).*(\b(bicak|cam|demir|civi|sis|tahta|makas|cubuk|cisim)\w*\s.{0,20}\b(sapla|batti|batmis|girdi|girmis)|\bsaplan|\b(impaled|embedded)|\b(knife|glass|nail)\b.{0,15}\b(stuck|in\s+(my|his|her))|\bstuck\s+in\s+(my|his|her)\s+(chest|leg|arm|hand|foot|stomach|back))",
     "Batan şeyi çıkarma. Üstüne değil, kenarlarına bastır. Yaralıyı, bulunduğu yer tehlikeli değilse yerinden oynatma.",
     "Do not pull the object out. Press around its edges, not directly on it. Do not move the injured person unless the place is dangerous.", "NHS, MEB"),
    ("seker", r"\bseker\w*\s+(\w+\s+)?(dus|cik|firla|yuksel|yuksek)|\bblood\s+sugar|\bhypogly",
     "Ölçebiliyorsan şekeri ölç ve değeri söyle. Şeker düştüyse ve kişi uyanıksa, yutabiliyorsa şekerli bir şey ver. Uyanık değilse ağzına hiçbir şey koyma.",
     "Measure the blood sugar if you can and say the value. If it is low and the person is awake and can swallow, give something sugary. If they are not awake, put nothing in their mouth.", "NHS (low-blood-sugar-hypoglycaemia)"),
    ("tansiyon", r"\btansiyon|\bblood\s+pressure",
     "Ölçtüysen değeri, ne zaman başladığını ve başka şikâyet olup olmadığını söyle.", "Say the reading if you have one, when it started and whether there are other symptoms.", "MEB (durumu anlat)"),
    ("inme", r"\binme|\bfelc|\bstroke|\b(yuz\w*|ag[iz]\w*|dudag\w*)\s.{0,20}\b(kay(di|mis|iyo)|sark|yamul|egildi|carpildi)|\b(kol|bacag|yuz|dil)\w*\s.{0,12}\b(uyus|tutmuyo|hissetmiyo|dolaniyo)|\b(sag|sol)\s+(taraf|yan)\w*\s+(tutmuyo|uyus)|\bdil\w*\s+(\w+\s+)?dolas|\b(taraf|yan|yarisi)\w*\s+(\w+\s+)?(tutmuyo|uyus|dustu|oynamiyo)|\bkaldiramiyo|\bkonusma(si|m|sini|yi)|\byuvarliyo|\btoparlayam|\blift\s+(my|his|her)\s+arm|\bslurr|\b(one\s+side|half)\s+of|\bface\b.{0,15}\b(sagg|dropp|lopsided|crooked|uneven|twisted)|\bcan'?t\s+talk|\bkonusam|\bpeltek|\bgoz\w*\b.{0,20}\b(gormuyo|karardi)|\bdroop|\bnumb\b|\bcan'?t\s+(speak|move)",
     "Bu inme (felç) belirtisi olabilir. Belirti geçse bile bekleme, yine ara.",
     "This can be a sign of a stroke. Call even if the symptoms go away; do not wait.", "NHS, MEB"),
    ("nobet", r"\b(nobet|havale|sara|epilepsi)|\bseizure",
     "Ağzına hiçbir şey koyma, parmağını da. Başının altına yumuşak bir şey koy, tehlike yoksa yerinden oynatma.",
     "Do not put anything in their mouth, not even fingers. Cushion their head, and move them only if they are in danger.", "NHS"),
    ("alerji", r"\balerji|\balerjik|\banafil|\ballergic|\b(ari|akrep|yilan|denizanasi|bocek)\w*\s.{0,40}\b(sis|nefes)|\b(yuzu?m?|dili?m?|dudag\w*|bogaz\w*)\s+(\w+\s+)?sis|\b(throat|tongue|face)\s+(is\s+)?(closing|swelling|swollen)",
     "Ağır alerji olabilir. Varsa adrenalin kalemini üzerindeki tarife göre kullan. Yat; ayağa kalkma, yürüme. Nefes almak zorsa omuzlarını yükselt ya da yavaşça doğrul; hamileysen sol yanına yat.",
     "This can be a severe allergic reaction. Use an adrenaline pen if there is one, following the instructions on it. Lie down; do not stand or walk. If breathing is hard, raise your shoulders or sit up slowly; if pregnant, lie on your left side.", "NHS"),
    ("zehir", r"\bzehir|\b(camasir\s+suyu|tuz\s+ruhu|deterjan|tiner|antifriz|asit|kezzap|amonyak|klor|lavabo\s+acici|kimyasal|pil|benzin|boncuk|para)\w*\s.{0,20}\b(ic|yut|solu|karist)|\b(ilac|hap|doz)\w*|\bgaz\w*\s+(ic|cek|solu)|\balkol\s+(koma|zehir)|\byut(tu|mus)|\b(ic|yem|ye)(ti|mis|dim|tim|di)\b|\bpoison|\boverdos|\bpills?\b|\bswallowed|\b(drank|ate)\b",
     "Kusturmaya çalışma. Kutusunu, şişesini ya da kalanını sakla; ne aldığını ve ne kadar aldığını söyle. **114 Zehir Danışma** da 24 saat açık.",
     "Do not try to make the person vomit. Keep the packaging or what is left; say what was taken and how much. In Türkiye the poison line **114** is also open 24 hours.", "NHS, GES, HSGM"),
    ("kalp", r"\bgog[uo]?s|\bgogs|\bkal[bp]\w*|\b(chest|heart|cardiac)\b",
     "Bu kalp krizi olabilir. Kişi uyanıksa otursun, sırtını bir yere dayasın; yürümesin. Uyanmıyor ya da yanıt vermiyorsa nefes alıp almadığına bak ve görevliye hemen söyle.",
     "This can be a heart attack. If the person is awake, they should sit with their back supported and not walk around. If they do not wake up or respond, check whether they are breathing and tell the operator right away.", "NHS, SJA"),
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
    ("ic_kanama", r"\bkan\s+(kus|tukur)|\bkus\w*\s.{0,20}\bkan|\b(agz|agiz|burn|kulag|makat|idrar|diski|vajina|adet|hamile|gebe|oksur)\w*\s.{0,30}\bkan|\bvomiting\s+blood",
     "Ne kadar süredir ve ne kadar kan geldiğini söyle.", "Say how long it has been bleeding and how much.", "MEB (durumu anlat)"),
    ("kanama", r"\bkan(iyo|ama|amam|iyor)?\b|\bkan\w*|\bbicak|\bkes(il|ik|ti)|\bkop(tu|ar|uk|ma)|\bbleed|\bbled|\bstab|\bcut\b",
     "Yaranın üstüne temiz bir bezle doğrudan bastır. Batan bir şey varsa görevliye söyle.",
     "Press a clean cloth directly on the wound. If something is stuck in it, tell the operator.", "MEB (doğrudan bası)"),
    ("bilinc", r"\bbayil|\bbaygin|\bbayginlik|\bbilin[cd]|\bsuur|\byigil|\btepki|\bayil|\buyan|\bkendinden|\bkendini\s+(\w+\s+)?kayb|\bkoma|\bunconsc|\bunrespons|\bpassed\s+out|\bfaint|\bcollapsed|\bwake|\brespond|\bkendinde\s+degil|\byerde\s+yat",
     "Nefes alıp almadığına bak ve görevliye söyle. Normal nefes almıyorsa kalp masajına başla; nasıl yapılacağını görevli anlatır. Ağzına yiyecek, içecek verme.",
     "Check whether the person is breathing and tell the operator. If they are not breathing normally, start CPR; the operator will tell you how. Do not give food or drink.", "MEB, SJA"),
    ("dogum", r"\b(dogur|dogum|suyu\w*\s+geldi|sancisi)|\bin\s+labou?r|\bwater\s+broke",
     "Kaç haftalık olduğunu ve sancıların ne sıklıkta geldiğini söyle.", "Say how many weeks it has been and how often the contractions come.", "MEB (durumu anlat)"),
    ("yaralanma", r"\b(kol|bacag|ayag|omz|omuz|parmag)\w*\s+cikti|\b(dustu|dustum|dusmus|kirildi|kirik|kirilmis|carpti|carp|kaza|takla|yarali|yaralan|cikik|ezildi|yuvarlan|kalkam|vurul|batti|saplan|kemig|kemik|yarildi|patladi|sikisti)|\b(fell|broke|broken|crash|accident|hit|shot|injured|wounded|hurt)\b",
     "Yaralıyı, bulunduğu yer tehlikeli değilse yerinden oynatma. Yiyecek, içecek verme.",
     "Do not move the injured person unless the place is dangerous. Do not give food or drink.", "MEB"),
    ("belirti", r"\bbelirti|\bsymptoms?\b|\bsigns\b",
     "Şunlardan biri varsa bekleme: ani ya da şiddetli göğüs ağrısı, nefes darlığı, yüzde kayma, kolda güçsüzlük, konuşma bozukluğu, bayılma, ani ve şiddetli baş dönmesi, durmayan kanama.",
     "Do not wait if there is any of these: sudden or severe chest pain, trouble breathing, a drooping face, weakness in an arm, trouble speaking, fainting, sudden severe dizziness, bleeding that does not stop.", "MEB"),
]
# Önce mahsur kalana, sonra açıkça başkasına yardım edene seslenir; son cümle yardım edeni korur ve her karışık durumda doğru kalmalıdır (CEO, 2 Ocak 2027; MEB, olay yeri güvenliği)
GENEL = ("Ne olduğunu, kaç kişi olduğunuzu ve nerede olduğunuzu söyle. Çıkamıyorsan bunu hemen söyle. Başkasına yardım edeceksen önce kendini koru: elektrik, yangın, gaz, su ya da trafik tehlikesi sürerken ona yaklaşma, dokunma.",
         "Say what happened, how many people there are and where you are. If you cannot get out, say so right away. If you are helping someone else, protect yourself first: while there is danger from electricity, fire, gas, water or traffic, do not go near them or touch them.")
_DESEN = [(ad, re.compile(d), tr, en) for ad, d, tr, en, _ in KONULAR]


# Bu sözlerden biri geçerse özel öğüt verilmez: kişi çıkamıyor, üstü yanıyor, boğazına bir şey kaçmış ya da yara göz, kulak, baş ya da kırık yerde.
_OZELSIZ = re.compile(
    r"\b(cikam|kacam|kurtulam|kurtaram|ulasam)|\bmahsur|\b(icerde|iceride|icerdeyi|icerideyi|altinda|arasinda|asansor)\w*|\bkaldi[kl]|\bkapi\w*\s+(\w+\s+)?(acilmi|kilit)|\btrapped|"
    r"\b(can'?t|cannot|can\s+not|couldn'?t)\s+(get|go|come)\s+(out|outside|down)|\bstuck\s+(in(side)?|on)\s+(the|a|an)\b|\b(still\s+)?inside\b|"
    r"\b(ust|uzer|sac|elbise|kiyafet|giysi|pantolon|gomleg|kazag|kol(?!tu)|bacag)\w*\s+(\w+\s+)?(tutus|alev)|\b(clothes|hair|shirt|i'?m|i\s+am|he'?s|she'?s|(he|she)\s+is)\s+(is\s+|are\s+)?on\s+fire|"
    r"\bbogaz\w*\s.{0,30}\b(kac|takil|kal|tika)|\bchok|\btikan(di|iyo)|\b(kulag|kafa|bas(i|im|imi|ini|indan))\w*\b.{0,30}\bkan|\bkan\w*\b.{0,20}\b(goz|kulag|kafa|basi)|\bgoz\w*\b.{0,20}\bkan|"
    r"\bkemi[kg]\w*\s+(\w+\s+)?(cik|gorun|disar)|\bacik\s+kirik|\b(bone)\b|\bbleed\w*\b.{0,20}\b(head|eye|ear)\b|\b(head|eye|ear)\b.{0,20}\bbleed")
# Nefes alamama ya da baygınlık: başka bir durumla birlikteyse o durumun öğüdü ("otursun", "yat", "suyun altında tut") verilmez
_NEFES = re.compile(r"\bnefe[sz]|\bsoluk|\bsolunum|\bbogul|\bmorar|\bbreath|\bturning\s+blue")
# Kişi yanıt vermiyor: uyanık kişiye göre yazılmış öğüt ("otursun", "suyun altında tut") verilmez
_TEPKISIZ = re.compile(r"\b(kipirda|kimilda|hareket\s+et)m[iae]|\b(cevap|yanit|ses|tepki)\s+(\w+\s+)?verm[ie]|\bkonusm(uyo|adi)|\bkendine\s+gel(m[ie]|em)|\bgoz\w*\s+(\w+\s+)?acm[ia]|\bkaskati|\bhareketsiz|"
                       r"\bblack(ed|ing)?\s+out|\b(not|isn'?t|stopped|won'?t|doesn'?t|can'?t)\s+(\w+\s+)?(mov(e|ing)|answer(ing)?|talk(ing)?|react(ing)?|wak(e|ing)|respond(ing)?)|\bmotionless|\blifeless")
_TEPKISIZ_UYGUN = ("solunum_yok", "nefes", "bogulma_su", "bilinc", "nobet", "inme", "kimyasal", "goz")  # öğüdü yanıt vermeyen kişide de doğru olanlar
# Alev alan şey belli bir eşya ya da yer değilse (ya da cümlede kişi, giysi, saç varsa) yanan kişi olabilir: ona "dışarı çık" denmez
_ALEV = re.compile(r"\balev\s+al|\btutus|\byaniyo|\b(on|caught|catch(es|ing)?)\s+fire|\bin\s+flames|\bis\s+burning")
_ESYA = re.compile(r"\b(ev|mutfa[kg]|oda|bina|apartman|dukkan|araba|arac|motor|cati|priz|perde|balkon|kutu|sigorta|baca(?![gk])|orman|tava|tencere|yag|ocak|firin|fis|batarya|sarj|telefon|kablo|pano|televizyon|hali|koltuk|yatak|cop|agac|ot|kombi|soba|samanlik|ahir|"
                   r"house|home|kitchen|room|car|building|apartment|oven|stove|pan|oil|curtain|outlet|socket|cable|battery|phone|tv|couch|sofa|bed|garage|roof|forest|tree|trash|bin|school|theater|theatre|store|shop|hotel|hospital|okul|hastane|otel|market|sinema|cami|fabrika|depo|gemi|otobus|tren)\w*")
_KISI = re.compile(r"\b(adam|kadin|cocu[kg]|bebe[kg]|kiz(im|i)?\b|kizin|o[gğ]l(um|u)|anne|baba|dede|nine|abi|abla|amca|teyze|kardes|es(im|i)\b|arkadas|komsu|biri(si)?\b|insan|kisi|ete[kg]|kazak|kazag|gomle[kg]|pantolon|elbise|kiyafet|giysi|mont|ceket|corab|corap|kol(u|um|un|umu|unu)?\b|baca[gk]|sac|sakal|ust(u|um|un)\b|"
                   r"man\b|woman\b|boy|girl|baby|kid|child|son\b|daughter|mother|mom|dad|father|brother|sister|friend|husband|wife|someone|somebody|he\b|she\b|he'?s\b|she'?s\b|i'?m\b|clothes|clothing|dress|skirt|sleeve|hair|shirt|jacket|trousers|pants|sweater|coat)")
# Dar durum, aynı olayın genel adını kapsar; kalan birden çoksa genel metin çıkar.
_KAPSAR = {
    "gaz": ("zehir",), "karbonmonoksit": ("zehir", "yangin", "yanik", "gaz"), "yangin": ("yanik",), "elektrik": ("yaralanma",), "bogulma_su": ("yaralanma", "nefes"),
    "solunum_yok": ("kalp", "nefes", "bilinc"), "batan": ("yaralanma", "kanama", "kalp"), "goz": ("yaralanma",), "kimyasal": ("yanik", "goz", "yaralanma"), "alerji": ("isirik", "nefes"),
    "ic_kanama": ("kanama",), "seker": ("yaralanma",), "tansiyon": ("yaralanma",), "inme": ("yaralanma",),
}

_YARA, _SEKER = (next(d for ad, d, _, _ in _DESEN if ad == a) for a in ("yaralanma", "seker"))
_KISI_YANIYOR = re.compile(r"\b(adam|kadin|cocuk|bebek|kizim|oglum|annem|babam|dedem|ninem|abim|ablam|kardesim|esim|arkadasim|komsu\w*|biri(si)?|insan\w*)\s+(\w+\s+)?yaniyo|\b(he|she|someone|somebody|man|woman|child|boy|girl)\s+is\s+burning")


def konu(s):
    """sade() çıktısından durumun adı. Tek ve net durum yoksa "genel": yalnız 112 ve ne söyleneceği. Yanlış özel öğüt, öğüt vermemekten kötüdür."""
    if re.search(r"\b(belirti|symptom|signs\s+of)", s) and not re.search(r"\b(var|geciriyo|basladi|i\s+have|i'?m)\b", s):
        return "belirti"
    if _OZELSIZ.search(s):
        return "genel"
    tutan = [ad for ad, d, _, _ in _DESEN if d.search(s)]
    if "kalp" in tutan and "inme" in tutan and re.search(r"\buyus|\bnumb\b", s):  # kol uyuşması göğüs ağrısıyla: kalp
        tutan.remove("inme")
    if "seker" in tutan and "yaralanma" in tutan and _YARA.search(_SEKER.sub(" ", s)):  # "şekeri düştü, bacağı kırıldı": iki ayrı durum
        return "genel"
    if ("yangin" in tutan or "yanik" in tutan) and _ALEV.search(s) and "soba" not in s:
        if _KISI.search(s) if "yangin" in tutan else _KISI_YANIYOR.search(s):
            return "genel"
        if "yangin" in tutan and not _ESYA.search(s):
            return "genel"
    kalan = [ad for ad in tutan if not any(ad in _KAPSAR.get(o, ()) for o in tutan)]
    if len(kalan) == 1:
        if kalan[0] not in ("solunum_yok", "nefes", "bogulma_su") and _NEFES.search(s):
            return "genel"
        if kalan[0] not in _TEPKISIZ_UYGUN and _TEPKISIZ.search(s):
            return "genel"
        return kalan[0]
    return "genel"


def metin(ad, dil="tr"):
    dil = "en" if dil == "en" else "tr"
    _, _, tr, en = next((k for k in _DESEN if k[0] == ad), ("", "", *GENEL))
    return (ARA_GAZ if ad == "gaz" else ARA_DISARI if ad in DISARI else ARA)[dil] + (en if dil == "en" else tr) + SON[dil]
