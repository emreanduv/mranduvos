# İmzalı güncelleme (yol haritası 1 ve 2)

**Sorun.** Bilgisayar paketi ve özet dosyasını (`SHA256SUMS`) aynı yerden alıyor. Özet paketin bozulmadığını kanıtlıyor ama bizden geldiğini kanıtlamıyor. Yerel depo da `Trusted: yes` olduğu için apt imzaya hiç bakmıyordu.

**Çözüm.** Özet dosyaları bir OpenPGP anahtarıyla (ed25519) imzalanır. Bilgisayar imzayı, pakette gelen **açık anahtarla** `gpgv` kullanarak doğrular; `gpgv` apt'nin kendi doğrulayıcısıdır, her Debian'da zaten vardır. İmza yoksa, tutmuyorsa ya da bir dosya özette yoksa hiçbir şey kurulmaz ve kurulu sürüm çalışmaya devam eder.

| İmzalanan | Nerede imzalanır | Nerede doğrulanır |
|---|---|---|
| `SHA256SUMS` → `SHA256SUMS.sig` (iki .deb) | `iso.yml` yayın adımı, yalnız main | `kendini-guncelle`, `yerel-depo` |
| `oyunlar-SHA256SUMS` → `.sig` (oyunlar ve liste) | `oyunlar.yml` | `oyun-kur` |
| `ISO-SHA256SUMS` → `.sig` (bütün ISO'lar) | `iso.yml` yayın adımı | Kullanıcı elle (`gpg --verify`); ISO'nun kendi içinde anahtar zaten var |

- **Ortak doğrulayıcı.** `/usr/lib/mranduvos/imza-dogrula <dizin> <özet> <dosya>…` önce imzayı denetler. Sonra her dosyanın özette **satırı olduğunu** ve özetin tuttuğunu denetler; `sha256sum -c` listede olmayan dosyaya hiç bakmaz, bu yüzden bu ayrıca gerekir. Ayrıca .deb'in sürümü indirilen `SURUM` ile aynı olmalı ve kurulu sürümden yeni olmalı.
- **Anahtarlık.** Açık anahtarlar depoda `imza/anahtarlar/*.asc` olarak durur (gözle okunur). Paketleme bunları `/usr/share/mranduvos/imza/anahtarlik.gpg` dosyasına çevirir. Gizli anahtar yalnız GitHub gizli değişkeni `MRANDUVOS_IMZA_ANAHTARI`'ndadır; isteğe bağlı parolası `MRANDUVOS_IMZA_PAROLA`'dadır. `imza/imzala.sh` imzalamadan önce, gizli anahtarın depodaki anahtarlardan biri olduğunu denetler. main'de gizli değişken yoksa yayın **durur**, imzasız sürüm çıkmaz.
- **Yerel depo.** `Trusted: yes` kalktı. Depoya yalnız imzası doğrulanmış paket girer; depo, bilgisayarın kendi anahtarıyla imzalanır ve apt bu imzayı denetler.

**İmzasız eski sürümden geçiş.** Özet dosyasının biçimi değişmedi: aynı ad, yalnız iki .deb satırı. İmza yanına ayrı dosya olarak eklenir. Eski `kendini-guncelle`, `yerel-depo` ve `kur.sh` imzayı görmez, yeni sürümü eskisi gibi kurar. Yeni sürümle anahtarlık da gelir, bir sonraki güncellemeden itibaren imza zorunludur. Bu ilk geçiş, eski sistemin zaten güvendiği yoldan yapılır; daha güvenlisi mümkün değildir, çünkü eski sistemde anahtar yoktur. Anahtar eklenmeden main'e girerse yeni sürüm imzasız çıkar ve yeni sistemler takılır. Bu yüzden PR anahtar eklenince birleşir.

**Anahtar değiştirme.** Baştan **iki anahtar** üretilir:
- **Asıl anahtar:** GitHub'dadır.
- **Yedek anahtar:** yalnız Emre'nin çevrimdışı USB'sindedir, parolalıdır.

İkisinin açık yarısı da anahtarlıkta durur. Olağan değişimde yeni anahtarın açık yarısı depoya eklenir ve bir sürüm **eski anahtarla** imzalanıp yayınlanır. Bilgisayarlar yeni anahtarı bu güvendikleri sürümle öğrenir. Sonra gizli değişken yeni anahtarla değiştirilir, eski açık anahtar bir sonraki sürümde çıkarılır.

**Anahtar çalınırsa.**
1. GitHub'daki gizli değişken silinir (yayın durur).
2. Çalınan açık anahtar `imza/anahtarlar/`'dan çıkarılır, yerine yeni bir yedek eklenir.
3. Bu sürüm, USB'deki **yedek anahtarla** elle imzalanıp yayınlanır. Bilgisayarlar çalınan anahtarı bu güncellemeyle bırakır.
4. Sorun ve tarih sürüm notuna yazılır.

Sınır: anahtarı çalan, biz davranmadan önce kendi paketini imzalayıp yayınlayabilir. Bu yüzden imzalama adımı yalnız main'de çalışır, main korumalıdır ve anahtar başka hiçbir yere kopyalanmaz.
