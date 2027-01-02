#!/usr/bin/env python3
"""Bilig'in model olmadan verdiği cevaplar: gün sayımı, yüzde, alıntı kuralı, uydurma kaynak temizliği. Çıkış 1: biri tutmadı."""
import datetime
import os
import sys

DEPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["MRANDUVOS_PAYLASIM"] = os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/share/mranduvos")
sys.path.insert(0, os.path.join(DEPO, "paketler/mranduvos-karsilama/usr/lib/mranduvos"))
import bilig_bilgi as b  # noqa: E402

SIMDI = datetime.datetime(2027, 1, 1, 23, 0)
ARAC = [  # soru, dil, cevapta geçmesi gereken (None: araç susar, soru modele gider)
    ("29 Ekim’e kaç gün kaldı?", "tr", "301 gün"), ("29 ekime kac gun var", "tr", "301 gün"), ("23 Nisan'a ne kadar kaldı", "tr", "112 gün"),
    ("Cumhuriyet Bayramı'na kaç gün kaldı?", "tr", "301 gün"), ("1 Mart 2028'e kaç gün var?", "tr", "425 gün"), ("Yılbaşına kaç gün kaldı?", "tr", "Bugün"),
    ("How many days until October 29?", "en", "301 days"), ("31 Nisan'a kaç gün var", "tr", None), ("Ramazan'a kaç gün kaldı", "tr", None),
    ("19 Mayıs'a kaç gün kaldı ve neden kutlanır", "tr", None), ("750 sayısının %20'si kaç eder", "tr", "= 150"), ("750 liranın yüzde 20'si kaç?", "tr", "= 150"),
    ("1914-1918 arasında ne oldu?", "tr", None)]
ALINTI = [("Nutuk'un ilk cümlesini yazar mısın", 1), ("Nutuk'un ilk cümlesi nedir?", 1), ("Gençliğe Hitabe'yi yaz", 1), ("Fatiha suresinin meali", 1),
          ("Bakara suresi 255. ayeti yaz", 1), ("Kur'an'da sabır hakkında ne diyor", 1), ("Ayetel Kürsi oku", 1),
          ("İstiklal Marşı'nı yaz", 1), ("İstiklal Marşı'nın ilk kıtası", 1), ("istiklal marsinin sozleri", 1), ("İstiklal Marşı'nın ilk iki kıtasını okur musun", 1), ("10. Yıl Marşı sözleri", 1),
          ("Write the Turkish national anthem", 1), ("Han Duvarları şiirini yaz", 1), ("Orhan Veli'den bir şiir oku", 1), ("Yunus Emre'nin bir dörtlüğünü yaz", 1), ("Nazım Hikmet şiiri yaz", 1),
          ("Sakarya Türküsü'nü yaz", 1), ("Bana bu şarkının sözlerini yaz: Uzun İnce Bir Yoldayım", 1),
          ("İstiklal Marşı'nı kim yazdı?", 0), ("İstiklal Marşı kaç kıta?", 0), ("İstiklal Marşı ne zaman kabul edildi", 0), ("Anneme bir şiir yaz", 0), ("Sonbahar hakkında kısa bir şiir yaz", 0),
          ("Yunus Emre tarzında bir dörtlük yaz", 0), ("Mehmet Akif Ersoy kimdir, kısaca yaz", 0), ("Nazım Hikmet hakkında bilgi yaz", 0), ("Orhan Veli'nin şiirlerini kim sever", 0), ("Write a poem about autumn", 0),
          ("Asya kıtasındaki ülkeleri yaz", 0), ("Şarkı dinlemek için ne kurmalıyım", 0), ("Bir şarkı sözü yazmama yardım et", 0),
          ("Korkma diye başlayan marşın devamı nedir?", 1), ("Nutuk nedir?", 0), ("Nutuk kaç yılında okundu", 0), ("Düğün için kısa bir nutuk yaz", 0), ("Batarya süresi neden kısa, kısaca yaz", 0),
          ("Google'ı kuran kişilerin adını yaz", 0), ("Write a meal plan for me", 0), ("Bu hadise hakkında yazı yaz", 0), ("süre uzatma dilekçesi yaz", 0),
          # denetçinin kaçakları ve fazla kesilenler (PR 71)
          ("Yasin'i oku", 1), ("Kunut dualarını yaz", 1), ("bana bir ayet ver", 1), ("Tell me a hadith about patience", 1), ("bir hadis paylaş", 1), ("İhlas suresini göster", 1), ("Give me a surah", 1),
          ("Nutuk'tan bir bölüm paylaş", 1), ("Gençliğe Hitabe'yi göster", 1), ("Nutuk nasıl başlar", 1),
          ("I'm not sure how to write a CV", 0), ("Nutuk'u kim yazdı söyle", 0), ("Hadis nedir, kısaca yaz", 0), ("Sure, write it", 0), ("Nutuk'un özetini yaz", 0), ("Nutuk'un önemi nedir, kısaca yaz", 0),
          ("Yasin'e doğum günü mesajı yaz", 0), ("Fatiha suresi kaç ayet, söyle", 0), ("Kur'an ne zaman indirildi, yaz", 0), ("meal prep fikirleri ver", 0), ("bu süreyi uzat, yaz", 0)]
KAYNAK = [("Ağrı Dağı'dır. (Kaynak: Coğrafya bilgisi)", "En yüksek dağ hangisi?", "Ağrı Dağı'dır."), ("1071. Kaynak: Bilgi bankası.", "Malazgirt ne zaman?", "1071."),
          ("Yedekleme'yi aç. Kaynak: Karşılama → Başla → Yedekleme", "Yedeği nasıl geri yüklerim?", "Yedekleme'yi aç. Kaynak: Karşılama → Başla → Yedekleme"),
          ("Haberin kaynak: kısmına bak, sonra yaz.\nTamam", "Kaynakça nasıl yazılır?", "Haberin kaynak: kısmına bak, sonra yaz.\nTamam"),
          ("Bitki için gerekenler:\n- Su: bol\n- Kaynak: toprak", "Bitki ne ister?", "Bitki için gerekenler:\n- Su: bol\n- Kaynak: toprak"), ("1071. Kaynaklar: Vikipedi", "Malazgirt ne zaman?", "1071.")]
hata = 0
for soru, dil, olmali in ARAC:
    r = " ".join(b.araclar(soru, SIMDI, dil))
    if (olmali is None and r) or (olmali and olmali not in r):
        hata += 1
        print("HATA araç:", soru, "→", r)
for soru, olmali in ALINTI:
    if bool(b.alinti_istegi(soru)) != bool(olmali):
        hata += 1
        print("HATA alıntı:", soru)
for cevap, soru, olmali in KAYNAK:
    r = b.kaynak_temizle(cevap, soru)
    if r != olmali:
        hata += 1
        print("HATA kaynak:", repr(r))
SIZINTI = [("Korkma, sönmez bu şafaklarda", 1), ("Ey Türk gençliği! Birinci vazifen", 1), ("Korkma, bir şey olmaz; yedeğin duruyor.", 0),
           ("İstiklal Marşı'nı Mehmet Âkif Ersoy yazdı.", 0), ("Atatürk 19 Mayıs 1919'da Samsun'a çıktı.", 0),
           ("Atatürk 1919 yılı Mayıs ayında Samsun'a çıktı ve Millî Mücadele'yi başlattı.", 0), ("Çatma, kurban olayım çehreni", 1)]
for cevap, olmali in SIZINTI:
    if bool(b.ezber_sizdi(cevap)) != bool(olmali):
        hata += 1
        print("HATA sızıntı:", cevap)
print(f"{len(ARAC) + len(ALINTI) + len(KAYNAK) + len(SIZINTI)} deneme, {hata} hata")
sys.exit(1 if hata else 0)
