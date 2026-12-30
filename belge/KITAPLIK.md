# Kitaplık (tasarım)

Durum: **tasarım kararları verildi (30 Aralık 2026). Kod Bilig'den sonra yazılır; ISO'ya bir şey eklenmedi.** Kaynaklar 30 Aralık 2026'da Dell'in tarayıcısından okundu. Hak değerlendirmeleri hukuk görüşü değildir.

## Kısaca
- En üstte sabit **Baş köşe**: Kur'an-ı Kerim, hemen altında Nutuk.
- Altında **Rafımız**: internetsiz okunan, hakkı ve kaynağı belli Türkçe eserler. Bugün ölçüyü geçen: **Kürk Mantolu Madonna** ve **İstiklâl Marşı**. Ötekiler belirsiz ya da metni yok, girmez.
- En altta **Bağlantılar**: başkalarının sitelerini yalnız tarayıcıda açan kartlar.
- Okuyucu: **kendi hafif penceremiz** (GTK 3, zaten sistemde). Nutuk'un tamamı Dell'de 2,5-3 saniyede açıldı, 61 MB bellek kullandı.
- **Meal ilk sürüme girmez:** elimizde özgün Elmalılı metni diye güvenle gösterebileceğimiz bir dosya yok (aşağıda kanıtı).

## 1. Baş köşe
Yeri sabittir. Sıralama, arama, son okunan ve öneri onu aşağı itmez; yanında reklam, satış, rozet, sayaç olmaz. Ayarla kapatılmaz, taşınmaz. Arama sonuçları açıkken de en üstte durur.

### Kur'an-ı Kerim, Arapça metin
| | |
|---|---|
| Kaynak | [Tanzil](https://tanzil.net/docs/text_license), Osmanî (Uthmani) yazım, **sürüm 1.1** (12 Şubat 2021) |
| Lisans | CC BY 3.0 ve ek koşullar: aynen çoğaltılabilir, **değiştirilemez**; kaynak açıkça yazılır, tanzil.net bağlantısı ve telif notu korunur |
| Ölçülen | 114 sure, 6236 ayet; Tanzil'in kendi sayı dosyasıyla (quran-data.xml) aynı |
| Özet (sha256) | `7f30c647331a61100ebf24a80507dc0fcdd9f2df97f1312b5b2dfcb982a7f326` (txt-2, durak, secde ve hizb işaretleri açık, uzatmalı) |

- Dosya indirildiği gibi durur, telif bloğu içinde kalır. Arama için başka bir dizin üretilir; ekrana hep asıl dosya basılır.
- **Her derlemede** özet, 114 sure, 6236 ayet ve her surenin ayet sayısı denetlenir; biri tutmazsa derleme durur. Unicode düzeltmesi (NFC/NFD) dahil hiçbir dönüşüm uygulanmaz.
- Yeni Tanzil sürümü kendiliğinden alınmaz: farklar listelenir, bir insan bakar, özet elle değişir.

**Kendi uygulamamızda bulunan fark:** Yaşam Rehberi'ndeki Arapça metin Tanzil'in 2021 öncesi "Simple" sürümü. Bugünkü 1.1'den altı ayette ayrılıyor: 2:181, 8:6, 13:37 (iki kelime bitişik yazılmış) ve 5:31, 17:32, 39:56 (son harfin yazımı). Altısı da [Tanzil'in 1.1 değişiklik listesinde](https://tanzil.net/updates/) yazıyor. Harfler ve kelimeler başka hiçbir ayette farklı değil. Güncellemesi yasam-rehberi deposunda ayrı PR'dadır; Kitaplık o dosyayı kullanmaz.

**Yazı tipi.** Sistemde Noto Naskh Arabic var (fonts-noto-core, OFL). Fâtiha'nın ilk ayetlerine 18, 28 ve 44 px'te bakıldı; 28 ve 44'te hareke kayması görülmedi. Aday: Amiri (fonts-hosny-amiri, OFL, 0,5 MB indirme), klasik nesih. Seçimden önce ikisi yan yana, en küçük ve en büyük boyda, durak işaretli ve uzun ayetlerle bu işi bilen birine gösterilir. **Yapılmadı:** bütün metnin gözle denetimi, Amiri denemesi. Ayet numarası denemede Latin rakamıyla ayrı satıra düştü; ayet sonu gülü satır içinde kalmalı.

### Türkçe meal
Ekranda her zaman "meal" yazar, Arapça metinle karışmaz, altında kimin olduğu durur.

| Aday | Bulgu | Sonuç |
|---|---|---|
| Elmalılı M. Hamdi Yazır (ö. 1942), **özgün** metin, ilk basım 1935-1938 | Yazarın hakkı 1 Ocak 2013'te doldu. Güvenilir, basılı sayfayla karşılaştırılmış dijital metin bulunamadı. Archive.org'daki kopyaların yükleyeni ve dayandığı baskı belirsiz | **Belirsiz, girmez** |
| Tanzil'deki "Elmalılı Hamdi Yazır" (tr.yazir) | **Özgün metin değil.** Fâtiha 5'te özgün eserde "sade" geçen yerde bu dosyada "ancak" var, "avn" sözcüğü çıkmış, parantezli açıklamalar eklenmiş. Sadeleştiren yazmıyor. Tanzil çevirileri [yalnız ticari olmayan kullanıma](https://tanzil.net/trans/) açık | **Girmez** |
| Bugün basılan sadeleştirilmiş Elmalılı mealleri | Sadeleştirenin ayrı hakkı var. [Bir bibliyografya](https://dergipark.org.tr/tr/download/article-file/652615) eserin birden çok sadeleştirilmiş baskısını sayıyor | **Girmez** |
| Diyanet meali | Hak sahibi Diyanet | Rafa girmez; kendi sitesine kart (bölüm 3) |
| Yaşam Rehberi'ndeki mealler (QuranEnc) | Değiştirmeme ve kaynak gösterme koşullu; çevirmenler yaşıyor | Kendi uygulamasında kalır |

Meal için yol: 1935-1938 baskısının sayfa görüntüleri bulunur (kütüphane), metin ondan çıkarılır, **iki ayrı insan** sayfayla karşılaştırır. O güne kadar raf yalnız Arapça metni gösterir.

### Nutuk
| | |
|---|---|
| Yazar | Mustafa Kemal Atatürk (ö. 1938); hakkı 1 Ocak 2009'da doldu |
| Metin | 1927 baskısının Latin harfli tam metni, [Vikikaynak](https://tr.wikisource.org/wiki/Nutuk), 20 bölüm |
| Bizdeki yeri | nutuk-akisi deposu, `www/data/nutuk-tam.json` (30 Ekim 2026'da indirildi) |
| Sonuç | **Girer.** Kitaplık aynı dosyayı alır, kendi kopyasını üretmez; derlemede iki dosyanın özeti karşılaştırılır |

- Uygulamadaki **bugünün Türkçesi** karşılıklar bizim eserimizdir (hakkı Mr. Anduv!'de). İstenirse sonra "sadeleştirme" etiketiyle eklenir; özgün metinle karıştırılmaz.
- Eksik: Vikikaynak metni basılı sayfaya bağlı değil. İlk sürümden önce en az Gençliğe Hitabe ve her bölümden bir sayfa 1927 baskısıyla karşılaştırılır.

## 2. Raf: hangi kitap girer
**Kural** ([5846 sayılı Kanun](https://www.mevzuat.gov.tr/mevzuatmetin/1.3.5846.pdf)): koruma yazar yaşadıkça ve ölümünden sonra 70 yıl sürer (m. 27); süre ölümü izleyen yılın ilk günü başlar (m. 26). Çeviri işlenmedir (m. 6), işleyenin hakkı ayrıdır (m. 8) ve asıl eserden bağımsız sayılır (m. 26). Yazarın adı her zaman yazılır.

Bir eser ancak dördü de tamamsa girer: (1) yazarın hakkı dolmuş, (2) çeviren, sadeleştiren, hazırlayan yok ya da onun da hakkı dolmuş, (3) metnin dayandığı baskı belli, (4) metni o baskının sayfasıyla **iki kişi** karşılaştırmış.

Bütün metinlerin kaynağı [Vikikaynak](https://tr.wikisource.org) (site metni CC BY-SA 4.0; kaynak ve lisans kitabın künyesinde yazar). Vikikaynak her sayfaya düzey verir: tabloda "tek onay" bir kişinin, "çift onay" ikinci bir kişinin de karşılaştırdığını gösterir. Bizim denetimimiz değildir; rafa giren her metinden örnek sayfalara biz de bakarız.

| # | Eser | Yazar (ölüm) | Basım | Metnin durumu | Hazırlayan | Sonuç |
|---|---|---|---|---|---|---|
| 1 | Kürk Mantolu Madonna | Sabahattin Ali (1948) | Remzi, 1943 | Taramaya bağlı 179 sayfa: 176 çift onay, 3 boş | Yok | **Girer** |
| 2 | İstiklâl Marşı | Mehmet Âkif Ersoy (1936) | Cerîde-i Resmiye, 21 Mart 1921 | Taramaya bağlı, çift onay | Yok | **Girer** |
| 3 | Bülbül, Çanakkale Şehitlerine | Mehmet Âkif Ersoy (1936) | Sebîlürreşâd, 1921 ve 1924 | Taramaya bağlı, tek onay | Yok | Belirsiz (ikinci onay eksik) |
| 4 | Sırça Köşk | Sabahattin Ali (1948) | Yazmıyor | 138 sayfa: 131 tek onay, 1 çift onay | Bilinmiyor | Belirsiz |
| 5 | Birdenbire Sönen Kandilin Hikâyesi | Sabahattin Ali (1948) | Yazmıyor | 7 sayfanın 7'si çift onay | Bilinmiyor | Belirsiz (baskı bulunursa girer) |
| 6 | Kuyucaklı Yusuf | Sabahattin Ali (1948) | Yazmıyor | Kaynak yok | Bilinmiyor | Belirsiz |
| 7 | Pembe İncili Kaftan, Forsa | Ömer Seyfettin (1920) | Yeni Mecmua, 1917; Büyük Mecmua, 1919 | Metnin hangi baskıdan geldiği yazmıyor | Bilinmiyor | Belirsiz |
| 8 | Bomba, Kaşağı, Falaka ve öteki hikâyeler | Ömer Seyfettin (1920) | 73 hikâyenin 24'ünde yazıyor | Aynı; kimisinde sözlük notu var | Bilinmiyor | Belirsiz |
| 9 | Çingeneler | Osman Cemal Kaygılı (1945) | Tarama 1972, Bilgi | 326 sayfa: 320 tek onay, 6 çift onay | 1972 baskısında olabilir | Belirsiz |
| 10 | Yirmi Beş Sene Siper Kavgası | Ahmet Refik Altınay (1937) | 1917 | 44 sayfa: 26 tek onay, 5 çift onay | Eski harften çeviren belirsiz | Belirsiz |
| 11 | Tâmât | Cenab Şahabeddin (1934) | 1887 | Eski harfli, 72 sayfa tek onay | Yok | Belirsiz |
| 12 | Dede Korkut | Bilinmiyor | 16. yy. yazması | 307 sayfa tek onay; bugünkü Türkçesi yok | Çeviriyazı sahibi belirsiz | Belirsiz |
| 13 | Orhan Veli'den şiirler | Orhan Veli Kanık (1950) | Bir bölümü Papirüs dergisi | 3 sayfa çift onay, gerisi dağınık | Dergi seçkisi | Belirsiz |
| 14 | Balıkesir ve Kastamonu vaazları | Mehmet Âkif Ersoy (1936) | 1920 | İlki tek onay; ikincisinde 11 sayfanın 10'u çift onay | Yok | Belirsiz (dinî metin, ayrı denetim) |
| 15 | Aşk-ı Memnu | Halit Ziya Uşaklıgil (1945) | Yazmıyor | "Eksik" işaretli | Bilinmiyor | Girmez |
| 16 | Türk Töresi | Ziya Gökalp (1924) | Tarama var | Metin yazılmamış | - | Girmez |
| 17 | Cezmi | Namık Kemal (1888) | Tarama var | Metin yazılmamış | - | Girmez |
| 18 | Safahat (bütün kitap) | Mehmet Âkif Ersoy (1936) | - | Bulunamadı | - | Girmez |
| 19 | Semaver | Sait Faik Abasıyanık (1954) | - | Bulunamadı | - | Girmez |
| 20 | Çalıkuşu | Reşat Nuri Güntekin (1956) | - | Bulunamadı; hakkı 1 Ocak 2027'de doluyor | - | Girmez. Güvenilir ilk basım metni çıkarsa listeye alınır; sadeleştirilmiş baskı alınmaz |

Raf küçük başlar; bu bilerek böyle. Büyütmenin en kısa yolu 3, 4 ve 5: yazarların hakkı dolmuş, eksik olan ikinci onay ya da baskı bilgisi. Bunu bir insan yapar.

**Her kitabın künyesi** ekranda: yazar, ölüm yılı, baskı, metnin kaynağı ve bağlantısı, indirildiği gün, lisans, özet. Künyesi eksik dosya derlemeyi durdurur.

## 3. Bağlantı kartları
Sıra: Diyanet, Kültür Bakanlığı, Vikikaynak, Hiperkitap, en altta İstanbul Yayınevi.

Kart yalnız onların sitesini tarayıcıda açar. Kitap indirilmez, kopyalanmaz, gömülmez; logo yok, "ortağımız" gibi bir söz yok. İnternet yoksa kart bunu söyler.

| Site | Sayfasında ne diyor (özet) | Bağlantı için ne diyor | Öneri |
|---|---|---|---|
| [Diyanet Kur'an portalı](https://kuran.diyanet.gov.tr) | Resmî site: mushaf, meal, tefsir. Bütün hakları saklı. Sayfalarında kullanım koşulu bağlantısı görülmedi; robots.txt ve site haritası otomatik isteğe kapalıydı, zorlanmadı | Bir şey bulunmadı | Kart yalnız ana sayfayı açar. Meal arayan buraya gider |
| [Hiperkitap](https://www.hiperkitap.com) | Erişim anlaşmalı kurumların ağından; IP, cihaz ve aramalar kaydediliyor. İçerik 5846 ile korunuyor. "Kullanım Koşulları" bağlantısı koşul değil, soru-cevap sayfası açıyor | Bir şey bulunmadı | Ana sayfaya kart. Not: "Üniversite ya da kütüphane üyeliği gerekebilir" |
| [İstanbul Yayınevi, PDF sayfası](https://istanbulyayinevi.net/pdf-kitap-indir/) | Kendi kitaplarının PDF'lerini ücretsiz sunuyor, başka yayınevlerininkini de listeliyor; bütün hakları saklı | Kullanım koşulu bulunmadı | Kart kalır, en altta (aşağıda). Adres `www`siz yazılır: `www`li adresin güvenlik sertifikası tutmuyor |
| [Kültür Bakanlığı e-kitap](https://ekitap.ktb.gov.tr) | Resmî, ücretsiz; hakları saklı, dağıtma izni yazmıyor | Bir şey bulunmadı | Kart. Rafa kitap alınmaz |
| [Vikikaynak](https://tr.wikisource.org) | Kamu malı ve özgür lisanslı metinler | Serbest lisans | Kart ve rafın kaynağı |

Hepsi ana sayfaya ya da kendi liste sayfasına bağlanır; tek tek PDF'e bağlanmaz. Sitelerin sözleri burada özetlendi, uzun alıntı yapılmadı; aslı bağlantıda.

**İstanbul Yayınevi:** Emre'nin önerisi, kart kalır. Kendi tanıtımına göre belli bir dinî görüşü savunan bir yayınevi; bizim önerimiz sanılmasın diye en altta durur ve notu şudur: "Bağımsız bir yayınevinin kendi yayınları." Emre "çıkar" derse çıkar.

## 4. Okuma penceresi
| | Kendi penceremiz (GTK 3) | Foliate | Atril |
|---|---|---|---|
| ISO'ya eklenen | Yok: python3-gi, GTK 3 ve Noto zaten listede | 9 paket | Dell'de kurulu; ISO listemizde açıkça yazmıyor |
| Açık, koyu, sepya | Bizde | Var | Yalnız ters renk |
| Baş köşe, künye, Bilig bağı | Tam denetim | Yok, ayrı uygulama | Yok |
| Kendi EPUB'unu açma | Yok | Var | EPUB ve PDF |
| Bakım | Bizde | Debian'da | Debian'da |
| Ölçülen açılış | Nutuk 2,5-3 sn, 61 MB; Kur'an 1,5 sn, 56 MB | Ölçülmedi | Ölçülmedi |

**Öneri: kendi penceremiz.** Raf metindir, sayfa düzeni istemez. Kullanıcının kendi PDF ve EPUB dosyaları sistemdeki okuyucuda açılmaya devam eder.

- **Hız:** ölçüm Dell'dedir, eski bilgisayarda daha yavaş olur. Bütün kitap yerine **bölüm bölüm** yüklenir. Hedef: 4 GB bellekli eski makinede ilk ekran 1 saniyenin altında (ölçülecek).
- **Renk** (hedef en az 4,5:1; hesaplandı): açık `#1c1c1c`/`#ffffff` 17,0 · sepya `#4a3a28`/`#f4ecd8` 9,3 · koyu `#dcdcdc`/`#1b1d1f` 12,3.
- **Yazı boyu** 16-44 px, Ctrl + ve Ctrl −; Arapça metnin boyu ayrı ayarlanır.
- **Kaldığın yer** kitap başına, piksel değil bölüm ve paragraf numarasıyla; yazı boyu değişince kaymaz. Yalnız bu bilgisayarda durur, hiçbir yere gönderilmez.
- Klavyeyle tam kullanım, ekran okuyucu adları, Türkçe ve İngilizce arayüz. Her ekranda ana sayfa ve kapat.

## 5. Bilig ve öteki uygulamalar için yer
- Her parçanın değişmez bir adresi olur: `kuran:2:255`, `nutuk:19:3`, `kurk-mantolu-madonna:4:12`.
- Bilig yalnız bu raftan cevap verir ve adresini gösterir; dokununca kitap orada açılır.
- **Ayet, meal ve Nutuk alıntısı modelden yazılmaz.** Model yalnız adres seçer; metni program raftaki dosyadan basar. Adres rafta yoksa cevap "bulamadım" olur. Alıntı tırnak içinde modelden gelirse gösterilmez.
- Meal rafta olmadığı sürece Bilig ayetin Türkçesini yazmaz, bunu söyler.
- Nutuk ve Yaşam Rehberi uygulamaları kuruluysa künyede "uygulamada aç" düğmesi çıkar.

## 6. Yayından önce
1. **Kur'an metnini ve yazı tipini bu işin ehli bir insan ekranda görür.** Kim olacağını Emre belirler. Meal eklenirse ikinci kez.
2. Nutuk örnek sayfaları 1927 baskısıyla karşılaştırılır.
3. Rafın hak tablosuna mümkünse bir hukukçu bakar.
4. Özet, sayı ve künye denetimleri derlemede koşar; bozuk dosyayla derlemenin durduğu ayrıca denenir.
5. **Kurul onayı bu metni kapsıyor.** Diyanet Mushafları İnceleme ve Kıraat Kurulu onayının rafa konacak Kur'an metnini (Tanzil Uthmani 1.1) ve bu kullanımı kapsadığı yazılı olarak görülür. Görülmeden Kur'an rafta yayımlanmaz.

## Kararlar (30 Aralık 2026)
1. Okuyucu kendi penceremiz.
2. Meal ilk sürümde yok; yerine Bağlantılar'da Diyanet kartı.
3. İstanbul Yayınevi kartı tarafsız notla, en altta kalır.
4. Yaşam Rehberi'nin Arapça metni Tanzil 1.1'e ayrı PR'la geçer.

## Yapılmadı
Eski bilgisayarda ölçüm, Amiri karşılaştırması, bütün Kur'an metninin gözle denetimi, basılı Nutuk karşılaştırması, sitelerden yazılı izin ya da görüş, hukukçu görüşü.
