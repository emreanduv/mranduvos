# Kararlı ve deneme kanalı (yol haritası 3)

Durum: **tasarım onaylandı (30 Aralık 2026).** Bilgisayar tarafı (PR #75) main'de; yayın tarafı PR #77'de.

**Bugün.** main'deki her derleme aynı anda herkese gider (`releases/latest`). Bozuk bir sürüm bütün bilgisayarlara ulaşır, geri dönüş yolu da denenmedi.

**Çözüm.** `releases/latest` "kararlı" anlamına gelir. main derlemesi önce GitHub'da ön sürüm (deneme) olarak yayımlanır; sağlam çıkarsa **aynı Release** kararlı yapılır. Yeniden derlenmez, yeniden imzalanmaz: denenen dosya ile herkese giden dosya bayt bayt aynıdır.

| | Deneme | Kararlı |
|---|---|---|
| Kim alır | Dell, sonra isteyen gönüllüler | Herkes (varsayılan) |
| Nereden | `deneme` etiketindeki tek satırlık `SURUM` → `iso-<sürüm>` | `releases/latest` (bugünkü adres) |
| İmza | Aynı anahtar, aynı denetim | Aynı |

## Mevcut bilgisayarlar
Hiçbir şey yapmaları gerekmez. Bugün baktıkları adres değişmez, yalnız oraya düşen sürümler denenmiş olur. README'deki indirme ve `kur.sh` de aynı adresi kullanır. Debian güvenlik güncellemeleri kanaldan bağımsızdır, beklemez.

## Bilgisayarda
- `/etc/mranduvos/kanal`: `kararli` ya da `deneme`; dosya yoksa kararlı. Karşılama ekranında kapalı gelen "Deneme sürümlerini al" ayarı ve Sorun raporunda kanal satırı.
- Adresi `kendini-guncelle` ve `yerel-depo` için tek yardımcı verir. Denemedeki bilgisayar iki kanaldan **yeni olanı** alır; deneme okunamazsa kararlıya bakar, yani güncellemesiz kalmaz.
- `deneme`'deki `SURUM` imzasızdır, yalnız hangi sürüme bakılacağını söyler. Paketin imzası, özeti, duyurulan sürümle aynı olması ve kuruludan yeni olması bugünkü gibi denetlenir. **İmza kuralı değişmez.**

## Yayın ritmi (30-31 Aralık 2026 kararı)
- main'e birleştirmeler toplanır; main'e girmek tek başına sürüm çıkarmaz.
- Deneme sürümü en çok haftada iki kez çıkar: **pazartesi ve perşembe akşamı** (`iso.yml`, İstanbul 18.17 ve 22.47).
- Önceki deneme 72 saatini doldurup kararlı olmadan ya da geri çekilmeden yenisi çıkmaz. İş akışı bunu kendisi denetler; bekleyen varsa yenisini çıkarmaz. Bekleyen 5 günü geçtiyse unutulmuştur: iş kırmızı biter. `esitleme.yml` bunu her gün sorar.
- **İstisna acil güvenlik düzeltmesi, iki adım:** (1) `iso.yml` elle, "acil" seçilerek başlatılır; sürüm yalnız denemeye çıkar. (2) Dell'de bir açılıştan sonra `kararli.yml` → gecir → acil. İkinci adım 6 saat içinde yapılmazsa günlük denetim kırmızı biter.
- Deneme kanalındaki bilgisayar yeni sürüme **iki saatte bir** bakar (`mranduvos-deneme.timer`); kararlı kanaldaki günde bir. Oyunu ve süren yedeği bekleme kuralı aynıdır. "Güncellemeleri bana sor" seçiliyse o da kapalıdır.
- 72 saat dolunca Dell'in zil yoklaması "kararlıya hazır" diye haber verir; geçişi CEO oturumu başlatır.

### Hesap: 72 saat sıradaki yayına yetişiyor mu?
Derleme yaklaşık 50 dakika sürüyor. Bakış iki saatte bir, en çok 10 dakika oynamayla.

| | Pazartesi denemesi | Perşembe denemesi |
|---|---|---|
| Yayın | Pzt 19.10 | Per 23.40 |
| Dell en geç alır (bilgisayar açık, oyun yok) | Pzt 21.20 | Cum 01.50 |
| 72 saat dolar | Per 21.20 | Pzt 01.50 |
| Sıradaki yayın | Per 22.47 | Pzt 18.17 |
| Kararlıya geçiş için kalan süre | **yaklaşık 1,5 saat** | yaklaşık 16 saat |

İki günde de doluyor, ama perşembe payı dar. Geçiş perşembe 21.20 ile 22.47 arasında elle yapılmazsa o akşam yeni deneme çıkmaz, sıra pazartesiye kalır. Şunlar da payı yer: pazartesi akşamı Dell'in kapalı olması ya da oyun açık olması, GitHub'ın zamanlanmış işi geç başlatması, derlemenin uzaması. Hiçbirinde 72 saat kısaltılmaz.

## Denemeden kararlıya
Elle başlatılan tek iş akışı (`kararli.yml`, sürüm adıyla). Şunlardan biri tutmazsa durur:
1. Sürüm main'den derlenmiş; imzası ve bütün özetleri (ISO'lar dahil) tutuyor.
2. Bugünkü kararlıdan yeni.
3. Dell en az **72 saattir** bu sürümde ve en az bir kez onunla açılmış; `KARARLILIK.md`'de o günlerde sıfırlayan olay yok.
4. "Yayını durdurur" etiketli açık hata yok.

İlk ikisini ve dördüncüyü iş akışı kendisi denetler. Üçüncünün bir bölümünü de: sürümün ardından 72 saat dolmadan yeni bir main sürümü çıktıysa durur, çünkü Dell o sürümde o kadar kalmamıştır. Kalanını Dell'in kaydına bakarak çalıştıran onaylar; bilgisayar dışarıya kendiliğinden bilgi göndermez.

Arada yeni bir deneme çıkarsa süre onun için baştan başlar. Yayın ritmi bunun için var.

**Acil düzeltme:** kararlıdaki kullanıcıyı etkileyen hatada 72 saat beklenmez; diğer şartlar aynen geçerlidir.

## Bozuk sürüm çıkarsa
- **Denemedeyken:** `kararli.yml` "cek" ile geri çekilir: bir daha kararlı yapılamaz, deneme kanalı kararlı sürümü gösterir, yeni denemenin yolu açılır. Kararlı kanaldaki kullanıcı etkilenmez. Denemedeki bilgisayar kendiliğinden inmez; üstünde `mranduvos-kanal geri` elle çalıştırılınca kararlı sürüme iner: imzalı kararlı paketler `--allow-downgrades` ile kurulur, bozuk sürümün adı yazılır ve bir daha alınmaz.
- **Kararlıya geçtiyse:** `kararli.yml` "geri-al" ile `latest` bir önceki sürüme alınır, yayılma durur. **Geri alma, bozuğu almış bilgisayarı indirmez; yalnız henüz almamış olanları korur.** Bozuk sürümü almış olanlar eski numaraya kendiliğinden inmez; bu bilerek böyle, yoksa eski ve açığı olan bir sürüm herkese dayatılabilirdi. Onlar için değişiklik main'de geri alınır ve **yeni numarayla** acil çıkar (derleme bugün yaklaşık 50 dakika).
- **Kullanıcı kendisi dönmek isterse:** Karşılama → Kişiselleştir → "Deneme sürümlerini al". Anahtar açıksa kapatılır; bilgisayar son kararlı sürüme iner. Zaten kapalıysa bir kez açılıp kapatılır. Her seferinde parola sorulur. Bu ikinci yol, geri alınmış gerçek bir kararlı sürümle henüz denenmedi.
- **Bilgisayar açılmıyorsa:** Timeshift yedeği.

Kurulumdan sonra kendini yoklayıp kendiliğinden geri dönme bu işte yok; önce elle geri dönüş sağlam çalışsın.

## Birlikte değişmesi gerekenler
- `esitleme.yml` son sürümü ön sürümleri atlayarak arıyor. Böyle kalırsa kararlı eski çizimleri taşıdığı sürece her gün yeni derleme başlatır ve 72 saat hiç dolmaz. Artık derleme başlatmaz; çizimleri pazartesi ve perşembe derlemesi alır.
- `yukseltme-deneme.sh` yalnız `latest`'ten başlıyor; hem kararlıdan hem denemeden başlamalı.
- Dal derlemeleri bugünkü gibi imzasız ön sürüm kalır; `deneme` etiketini yalnız main ilerletir.

## Sıra
1. **Bilgisayar tarafı** bugünkü yoldan, herkese birden çıkar. Kanal ayarı olmadan Dell denemeyi bulamaz.
2. Dell'de kanal `deneme` yapılır (bir kez parola ister).
3. **Yayın tarafı** ondan sonra değişir: main ön sürüm yayımlar, `kararli.yml` gelir.

## Denenecekler
Sanal makinede: ayarsız bilgisayar yalnız kararlıyı alıyor; denemedeki yeni olanı alıyor; deneme okunamayınca kararlıya bakıyor; bozuk imza iki kanalda da reddediliyor; deneme → kararlı inişi ve oradan sonraki sürüme çıkış; atlanan sürüm geri gelmiyor. Dell'de: gerçek bir deneme sürümünün gelişi ve kararlıya aynı özetle geçişi.
