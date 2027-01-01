# MrAnduvOS 1.0 yol haritası

Emre onayladı (26 Aralık 2026). Hedef: **23 Nisan 2027'de 1.0**. Tarihler hedeftir; bir kapı geçilmeden sonraki aşamaya geçilmez, gerekirse tarih kayar.

"Resmî dağıtım" unvanı veren bir kurum yoktur. Tanınmak; imzalı ve kararlı sürüm, açık belgeler, gerçek kullanıcılar, Debian'ın türev sayımı ve DistroWatch kaydıyla olur.

| Aşama | Hedef | Geçiş kapısı |
|---|---|---|
| 1. Güven ve kararlılık | Ocak-Şubat 2027 | Aşağıdaki 1-3 tamam; Dell'de 14 gün kesintisiz kullanımda çökme yok (sayaç: `belge/KARARLILIK.md`) |
| 2. Açık beta | Mart 2027 | En az 10 farklı bilgisayar, 20-30 gönüllü; veri kaybettiren ya da açılışı bozan açık hata yok |
| 3. 1.0 | 23 Nisan 2027 | Aşağıdaki 1-7 tamam; son aday sürüm 14 gün değişmeden denendi |
| 4. Başvurular | 1.0'dan hemen sonra | Debian türev sayımı, DistroWatch |
| 5. Tanınan dağıtım | 29 Ekim 2027 | Bizden bağımsız kullanıcılar ve incelemeler |

## Yapılacaklar
1. **İmzalı güncelleme.** Paketler, oyun paketleri ve ISO özetleri imzalanır; imza tutmazsa kurulmaz. Özel anahtar depoya, kayda ya da sohbete yazılmaz.
   ✅ Yayında: sürümler imzalı çıkıyor, bilgisayar imzası tutmayanı kurmuyor. 2026.12.30-128'in iki özet dosyası, kurulu sistemdeki anahtarlıkla doğrulandı (31 Aralık 2026). İmzasız yayın `iso.yml`'de durur. Tasarım `belge/IMZA.md`, anahtar adımları `belge/IMZA-ANAHTARI.md`, deneme `belge/imza-deneme.sh`.
2. **Eski sistemlerin geçişi.** İmza getiren güncelleme, imzasız sürümden gelen bilgisayarı güncellemesiz bırakmaz; anahtar değiştirme yolu baştan düşünülür.
   ✅ Özet dosyası biçimi aynı kaldı, imza yanına eklendi: eski betikler yeni sürümü kuruyor (denendi); asıl + yedek anahtar, çalınırsa yedekle iptal (`belge/IMZA.md`).
3. **Kararlı ve deneme kanalı.** Günlük derlemeler "deneme"; kullanıcıya önerilen indirme "kararlı". Bozuk sürümden geri dönüş denenir.
   🔄 Tasarım onaylandı (30 Aralık 2026): `belge/KANAL.md`.
4. **Donanım listesi.** Denenen her bilgisayar: ekran kartı, ses, Wi-Fi, uyku, yazıcı sonucu.
   🔄 Liste açıldı: `belge/DONANIM.md`. İlk satır Dell; orada uyku, yazıcı ve Wi-Fi denenmedi.
5. **Site ve belgeler.** Türkçe ve İngilizce: indirme, kurulum, imza doğrulama, hata bildirme, sürüm notları.
6. **Destek sözü.** Sürüm ömrü ve güvenlik güncellemesi süresi yazılır; tutamayacağımız süre yazılmaz.
7. **Lisans ve marka dökümü.** Kaynak kod erişimi, `KAYNAKLAR.md`, `os-release` ve `dpkg` satıcı bilgisi, Debian ve Linux Mint'ten bağımsız olduğumuz notu.
   🔄 Döküm ve açık kalanlar: `KAYNAKLAR.md` → "Dağıtım olarak lisans ve marka durumu".

## Emre'ye düşenler
- MrAnduvOS adı için marka tescili kararı.
- Beta çağrısının ve 1.0 duyurusunun onayı.
