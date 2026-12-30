# Kararlı ve deneme kanalı (yol haritası 3)

Durum: **tasarım onaylandı (30 Aralık 2026).** Bilgisayar tarafı PR #75'te, yayın tarafı PR #77'de (taslak); ikisi de henüz main'de değil.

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

## Denemeden kararlıya
Elle başlatılan tek iş akışı (`kararli.yml`, sürüm adıyla). Şunlardan biri tutmazsa durur:
1. Sürüm main'den derlenmiş; imzası ve bütün özetleri (ISO'lar dahil) tutuyor.
2. Bugünkü kararlıdan yeni.
3. Dell en az **72 saattir** bu sürümde ve en az bir kez onunla açılmış; `KARARLILIK.md`'de o günlerde sıfırlayan olay yok.
4. "Yayını durdurur" etiketli açık hata yok.

İlk ikisini ve dördüncüyü iş akışı kendisi denetler. Üçüncüyü Dell'in kaydına bakarak çalıştıran onaylar; bilgisayar dışarıya kendiliğinden bilgi göndermez.

Arada yeni bir deneme çıkarsa süre onun için baştan başlar. Bu yüzden işler toplanıp main'e haftada bir iki kez girer. Pazar derlemesi de önce denemedir.

**Acil düzeltme:** kararlıdaki kullanıcıyı etkileyen hatada 72 saat beklenmez; diğer şartlar aynen geçerlidir.

## Bozuk sürüm çıkarsa
- **Denemedeyken:** kararlıya geçirilmez, kullanıcı etkilenmez. Denemedeki bilgisayar kararlı sürüme iner (`mranduvos-kanal geri`): imzalı kararlı paketler `--allow-downgrades` ile kurulur, bozuk sürümün adı yazılır ve bir daha alınmaz.
- **Kararlıya geçtiyse:** önce `latest` bir önceki sürüme alınır, yayılma durur. Bozuk sürümü almış olanlar eski numaraya kendiliğinden inmez; bu bilerek böyle, yoksa eski ve açığı olan bir sürüm herkese dayatılabilirdi. Onlar için değişiklik main'de geri alınır ve **yeni numarayla** acil çıkar (derleme bugün yaklaşık 50 dakika).
- **Bilgisayar açılmıyorsa:** Timeshift yedeği.

Kurulumdan sonra kendini yoklayıp kendiliğinden geri dönme bu işte yok; önce elle geri dönüş sağlam çalışsın.

## Birlikte değişmesi gerekenler
- `esitleme.yml` son sürümü ön sürümleri atlayarak arıyor. Böyle kalırsa kararlı eski çizimleri taşıdığı sürece her gün yeni derleme başlatır ve 72 saat hiç dolmaz. En yeni main derlemesine bakmalı.
- `yukseltme-deneme.sh` yalnız `latest`'ten başlıyor; hem kararlıdan hem denemeden başlamalı.
- Dal derlemeleri bugünkü gibi imzasız ön sürüm kalır; `deneme` etiketini yalnız main ilerletir.

## Sıra
1. **Bilgisayar tarafı** bugünkü yoldan, herkese birden çıkar. Kanal ayarı olmadan Dell denemeyi bulamaz.
2. Dell'de kanal `deneme` yapılır (bir kez parola ister).
3. **Yayın tarafı** ondan sonra değişir: main ön sürüm yayımlar, `kararli.yml` gelir.

## Denenecekler
Sanal makinede: ayarsız bilgisayar yalnız kararlıyı alıyor; denemedeki yeni olanı alıyor; deneme okunamayınca kararlıya bakıyor; bozuk imza iki kanalda da reddediliyor; deneme → kararlı inişi ve oradan sonraki sürüme çıkış; atlanan sürüm geri gelmiyor. Dell'de: gerçek bir deneme sürümünün gelişi ve kararlıya aynı özetle geçişi.
