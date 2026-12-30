# MrAnduvOS ölçümleri

Bir düzeltmenin gerçekten hız kazandırıp kazandırmadığı buradan anlaşılır. Boşta ölçüm: `belge/temel-olcum.sh` (yaklaşık bir dakika, yönetici hakkı istemez, sistemi değiştirmez). Başka yük yokken üç kez çalıştır, ortancayı yaz.

## Boşta

Makine: iki işlemcili iş istasyonu (32 iş parçacığı), 16 GB bellek, dönen disk (HDD), RX 580 ve NVIDIA. Masaüstü XFCE, X11.

| Ölçüm | 26 Aralık 2026, paket 2026.12.21-90 ("önce") |
|---|---|
| Açılış: çekirdek | 8,7 sn |
| Açılış: giriş ekranı | 17,7 sn |
| Açılış: ağ hazır | 20,5 sn |
| Açılış: graphical.target | 52,3 sn |
| Boşta işlemci (20 sn) | %7,9 |
| Kullanılan bellek | 3.925 / 15.936 MB |
| Takas | diskte 17.530 MB, 4.624 MB dolu; zram yok; swappiness 60 |
| İşlemci kipi | intel_cpufreq, schedutil |
| iommu | `iommu=pt` etkin (55 grubun hepsi identity) |
| OpenGL kartı | RX 580 |
| SHA-256 tek / bütün çekirdekler | 384 / 5.048 MB/sn |
| Disk sıralı yazma / okuma | 192 / 201 MB/sn |
| Disk 4 KB rastgele okuma | 172 okuma/sn |
| Başarısız hizmet | 0 |

- Açılış süreleri çekirdekten sonra sayılır ve **tek açılıştan** gelir. Öbür satırlar üç koşunun ortancasıdır.
- Boşta satırları yalın sistem değildir: geliştirme uygulaması (Claude masaüstü) açıktı. Çizimi ekran kartıyla yapıyor, yine de sonradan bakıldığında tek başına yaklaşık 2,4 çekirdek kullanıyordu; ölçülen %7,9 ise yaklaşık 2,5 çekirdek eder. Sistemin kendi payı %1 dolayında görünüyor, uygulama kapalıyken ölçülmedi.
- Dolu takasın çoğu da çalışma artığı: geçici klasör bellekte durur ve içinde 2,5 GB dosya vardı.
- Sistem, takas ve oyunlar aynı dönen diskte; 4 KB rastgele okumanın düşüklüğü bundandır.
- `graphical.target` giriş ekranından çok geç geliyor: onu `e2scrub_reap.service` tutuyor (21,2 → 61,0 sn, 40 sn). İşlemcide yalnız 0,03 sn harcıyor, yani süreyi bekleyerek geçiriyor. **Olası** sebep (hizmet dosyasından okundu, burada ölçülmedi): hizmet diske ve işlemciye "boşta" önceliğiyle erişiyor, dönen diskte açılış sürerken sırası gelmiyor olabilir; yaptığı iş ise yalnız yarım kalmış denetim kopyası var mı diye bakmak. Düzeltme `e2scrub_reap.service.d/50-mranduvos.conf`: aynı bakışı systemd yapar, kopya yoksa hizmet başlamaz. **"Sonra" ölçümü bekliyor.** Ölçerken `systemd-analyze critical-chain graphical.target` çıktısına da bakılır; arkasında bekleyen başka hizmet varsa o görünür.
- 27 Aralık 2026 açılışı: yedek 13:42-14:13, güncelleme 13:44-14:04 arası birlikte koştu; disk bekleme payı (`/proc/pressure/io`, some) %77-86, oyun penceresi 55 saniyede açılmadı. Bitince (%4) açıldı. Düzeltme `bakim-sirasi`. **"Sonra" ölçümü birleşmeden sonraki ilk açılışta.**

## Yük altında

26 Aralık 2026, aynı makine ve paket: Kervan Yolu Unreal denemeleri. Ekranlı oyun koşularında 41 dakikalık kayıt, 3 saniyede bir örnek.

| Ölçüm | Ortalama | Uç değer |
|---|---|---|
| İşlemci sıcaklığı | 67,6 °C | 70 °C |
| RX 580 sıcaklığı | 72,4 °C | 78 °C |
| RX 580 kullanımı | %87 | %100 |
| RX 580 gücü | 76 W | 90 W |
| Ekran belleği | 2,3 GB | 2,6 GB |
| İşlemci kullanımı | %18 | %25 |
| İşlemci saat hızı (bütün çekirdekler) | 1.356 MHz | 2.246 MHz |
| Kullanılabilir bellek | 11.230 MB | en az 10.767 MB |

Oyunun FPS ortalaması 37,2–37,4. Bellek yetmediği için kapatılan program yok.

## Ölçülmedi

- En kötü %1 FPS ve masaüstünün akıcılığı.
- Çekirdek günlüğündeki ekran kartı ve DMAR hataları: okunamadı (yönetici hakkı ister).
- Cinnamon.
