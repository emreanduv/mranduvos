# MrAnduvOS — bu depoda çalışan yapay zekâlar için kurallar

MrAnduvOS, Linux Mint Debian Edition (LMDE) çizgisinde, Debian 13 tabanlı, XFCE (eski bilgisayarlarda da hafif) ve Cinnamon masaüstlü iki sürümüyle, Mr. Anduv! evreninin işletim sistemidir. Bu dosyanın adı "CLAUDE" olsa da ChatGPT için de bağlayıcıdır (emreanduv/mranduv-studio `AGENTS.md` §1).

Kural sırası: Emre'nin açık talimatı → evren kitabı (emreanduv/emreanduv-tamga-yolu `evren/`) → bu dosya → ortak protokol. Emre'nin 15 Aralık 2026 kararı: "evrenimiz ve evrenimizin kuralları ve de tüm kurallarımız geçerli olacak bu işletim sistemini kurgulayıp hayata geçirirken de."

## Hedef makine
- **İki sürüm** (Emre'nin kararları, 16 Aralık 2026): **XFCE** ("eski PC dostu olması için XFCE olmalı"; varsayılan, önerilen) ve **Cinnamon** ("var olanı da bozmayalım, hem XFCE olsun hem de bir önceki"). Ortak paketler `config/package-lists/ortak.list.chroot`, masaüstüne özgü olanlar `masaustu/<xfce|cinnamon>.list.chroot`. Bir sürüme eklenen özellik öbürünü bozmamalı; iki ISO da her derlemede üretilir ve Ventoy'la denenir.
- **Ventoy'la kurulabilmeli** (Emre'nin kararı, 16 Aralık 2026): ISO, Ventoy'lu USB'ye dosya olarak atılıp oradan açılır ve kurulur; Linux Mint ve Pardus'taki gibi. Her önemli değişiklikte Ventoy açılışı denenir (`belge/ventoy-deneme.sh`).
- İlk kurulum: Emre'nin Casper dizüstüsü, **diskin tamamına** (Emre'nin kararı, 15 Aralık 2026). Kurulum programı varsayılan olarak "Diski sil ve kur" ile açılır.
- **Dell Precision da MrAnduvOS'a geçiyor** (Emre'nin kararı, 19 Aralık 2026): Windows kaldırılır, diskin tamamına XFCE kurulur. Dell'de RX 580 + Quadro K620 iki ekran kartı birlikte: AMD açık sürücüyle çalışır, NVIDIA kapalı sürücüsü kendiliğinden kurulmaz (`surucu-kur`). Mac'ten RustDesk (Uzaktan erişim kartı) ile bağlanılır.

## Motto (Emre, 18 Aralık 2026; dördüncü ayak 21 Aralık 2026)
**Linux tabanlı, Windows kolaylığı, macOS rahatlığı, kendi bağımsızlığı.**
Her yeni özellik bu dört ölçüyle tartılır:
- **Linux tabanlı:** açık kaynak, ücretsiz, güvenli, eski bilgisayarda da hızlı; kendini günceller.
- **Windows kolaylığı:** Windows'tan gelen kişi hiçbir şey öğrenmeden kullanır: altta görev çubuğu, Windows tuşu menü, alışık olduğu kısayollar, Word/Excel belgeleri, oyunlar.
- **macOS rahatlığı:** komut yok, ayar derdi yok, her şey kendiliğinden ve şık: hızlı arama, dosyaya göz atma, otomatik yedek, gece ışığı, düzgün yazı tipleri, sessiz güncelleme.
- **Kendi bağımsızlığı** (Emre: Atatürk'ün "Hürriyet ve bağımsızlık benim karakterimdir." sözünün düşüncesi): bilgisayar kullanıcının kendisinindir. Hesap açmadan kullanılır, sistem veri göndermez; internetsiz de çalışır (Mr. Anduv! oyunları, yerel yapay zekâ, yedek); hiçbir şirkete bağlı kalmaz, her kapalı uygulamanın açık kaynak karşılığı vardır; veri kullanıcının diskinde kalır, istediği an çıkarıp götürür; sistem kendini onarır ve güncel tutar, kimseye muhtaç bırakmaz.
Motto bir rehberdir; arayüz metinlerine yazılmaz (kural 3: hissettirilir, yazılmaz).

### Yol haritası (Claude yürütür, önem sırasıyla)
1. ✅ Hızlı arama: Windows+Boşluk ile uygulama arama, Windows+F ile dosya arama (Catfish) (macOS Spotlight gibi).
2. ✅ Dosyaya göz atma: XFCE'de dosya seçiliyken Boşluk = Hızlı Bak (`mranduvos-hizli-bak`); Cinnamon'da sağ tık → Hızlı Bak.
3. ✅ Otomatik yedek: `mranduvos-yedek.timer` Timeshift'i ilk açılışta ayarlar (sistem dosyaları; günlük 5, haftalık 2, açılış 3; /home hariç; 20 GB boş yer şartı).
4. ✅ Gece ışığı: XFCE'de redshift (konum saat diliminden, internetsiz), Cinnamon'da kendi gece ışığı.
5. ✅ Windows kısayolları (XFCE, oturum adımı 3): Win+E, Win+D, Win+L, Win+R, Win+I, Win+oklar, Shift+Win+S, Print, Ctrl+Alt+Del, Ctrl+Shift+Esc, Ctrl+Alt+T, Alt+Tab önizlemeli. Cinnamon'un kendi varsayılanları benzer.
6. ✅ Yazıcı ve telefon: cups-browsed + ipp-usb + gutenprint + HP sürücüleri ISO'da; telefon (KDE Connect) karşılamadan tek tıkla.

## Yerli ve milli (Emre, 18 Aralık 2026: "her zaman her yerde tam destek")
Kural 3 gereği bu kelimeler hiçbir ekrana, pakete, ada yazılmaz; sistemin her köşesinde hissettirilir:
- Önce Türkçe: kurulum, karşılama, menüler, Türkçe yazım denetimi (hunspell-tr), Türkçe Q klavye, İstanbul saati, Türk tarih biçimi.
- Türkiye'nin dijital hizmetleri elinin altında: tarayıcı yer imlerinde e-Devlet, e-Nabız, MHRS, Mevzuat; Mr. Anduv! oyunları.
- Gece Ufku görünümü, 1923 imzası, bayrak 2893 sayılı Kanun ölçüleriyle; yerli üretim açık kaynak (Mr. Anduv!) önce.
- Gizlilik: tarayıcıda telemetri kapalı, varsayılan arama izleme yapmayan bir motor.
- **Yerli uygulamalar hazır gelir** (Emre, 18 Aralık 2026): Pardus'un (TÜBİTAK ULAKBİM, Debian 13 "yirmibes") tek başına çalışan açık kaynak araçları ISO'da: USB'ye kalıp yazıcı, USB biçimlendirici, önyükleme onarımı, yazı tipi yöneticisi, kablosuz erişim noktası, iPhone bağlama, ebeveyn denetimi, ekrana çizim kalemi, .deb kurucu, Bilgisayarım. Pardus'un görünüm/masaüstü/kurulum paketleri alınmaz (pin -1). Pardus deposu `main non-free` ile eklenir: ebeveyn denetiminin `smartdns-rs` bağımlılığı Pardus'ta `non-free` bölümündedir.

## Çok kullanılan uygulamalar (Emre, 18 Aralık 2026)
"Google Chrome gibi popüler ve çok kullandığımız uygulamalar da otomatik yüklü gelsin."
Dağıtım hakları kendi şirketlerinde olduğu için ISO'ya gömülmez; kurulu sistemin ilk açılışında internet varsa resmi kaynaklarından kendiliğinden kurulur (`populer-uygulamalar`): Google Chrome (Google'ın imzalı deposu, parmak izi denetimli), Spotify, Telegram, Discord, Zoom, VS Code, OBS Studio (Flathub). Her biri kendi kullanım koşullarıyla gelir.

## Kullanıcı dostu: kurduğu andan itibaren (Emre, 18 Aralık 2026)
"Bu ISO'yu indirip kurduğum andan itibaren her şey çok user friendly olmalı ki insanlar için cazip olsun."
- **Kullanıcıya komut yazdırılmaz.** Her düzeltme ve yeni varsayılan, kurulu sistemlere güncellemeyle kendiliğinden gider: `mranduvos-guncelle.timer` günde bir son Release'teki paketleri çeker; Debian güvenlik güncellemelerini `unattended-upgrades` yapar. Kullanıcı ayarı gerekiyorsa `oturum-ilk-ayar`'a yeni numaralı adım eklenir; eski kurulumlar da alır.
- **Hep güncel (Emre, 19 Aralık 2026):** unattended-upgrades günde bir Debian güvenlik yamalarını, kararlı sürüm düzeltmelerini (çekirdek, Mesa, NVIDIA sürücüsü, donanım yazılımı paketleri, mikrokod) ve Chrome, Claude, LMDE, Pardus depolarını kurar (`52mranduvos-kaynaklar`); `hep-guncel` aynı gün ChatGPT'yi, Flathub uygulamalarını günceller ve donanım yazılımı bilgisini (fwupd/LVFS) tazeler. BIOS gibi donanım yazılımı yanlış anda yazılmasın diye kullanıcı "Güncellemeler"e dokununca uygulanır. Sistem kendiliğinden yeniden başlatılmaz.
- **Kurulumlar birbirini beklemez, sıraya girer:** `20mranduvos-kilit` (DPkg::Lock::Timeout 900): ilk açılıştaki uygulama kurulumu ya da otomatik güncelleme sürerken tıklanan paket (oyun, stüdyo, uygulama) hata vermez, bekler. Karşılamada hata olursa sayfa yenilenmez, günlük ekranda kalır, `~/.local/state/mranduvos/son-islem.log`'a yazılır, "Günlüğü kopyala" ile alınır (Emre, 19 Aralık 2026: oyun paketi hatası görülemeden ana ekrana atıyordu).
- **Ekran ve güç kararları kullanıcının (Emre, 20 Aralık 2026):** ekran kapanma, karartma, uyku, ekran koruyucu ve otomatik kilit kapalı gelir; güç düğmesi ve kapak kapatma hiçbir şey yapmaz. Kullanıcı Güç Yöneticisi / Ekran Koruyucu ayarlarından dilediğini açar. Kritik pil koruması Debian'daki gibi kalır. (İlk kurulumda oturum kilitlenip şifre bilinmediği için kurulum yarıda kalmıştı.)
- **Windows'tan gelen kişinin beklediği her şey hazır:** Windows tuşu menüyü açar, dokunmatik yüzeyde dokunarak tıklama, video/müzik kodekleri, Word/Excel belgeleriyle uyumlu yazı tipleri, internetten saat, Türkçe.
- Gerçek bilgisayarda çıkan her sorun (Acer Extensa 5630, 18 Aralık 2026: önyükleyici, kilit, saat, Mint güncelleyici, Windows tuşu) ISO'da ve otomatik güncellemede düzeltilir; yalnız o bilgisayara özel çözüm yazılmaz.
- **Ekran kartı ve IOMMU (Dell Precision T7810 + RX 580, 20 Aralık 2026):** Debian 13 çekirdeği Intel VT-d'yi tam çeviri kipinde açıyor; bu makinede kart belleğe yazamayıp (DMAR "PTE Write access is not set") ~15 dakikada bir takılıyor, sıfırlanıyor, oturum düşüyordu. Kurulu sistemde ve canlı USB'de çekirdek `iommu=pt` ile açılır (geçiş kipi; KVM/Cowork etkilenmez). Güncelleme `update-grub`'ı kendisi çalıştırır; bir kez yeniden başlatınca geçerli olur. `iommu=pt` IOMMU hatalarını giderdi ama takılma sürdü; asıl sebep Polaris'in bellek saati değişimiydi: `polaris-sabit` (udev `71-mranduvos-polaris.rules`) bütün Polaris kartlarda (RX 460-590, WX 4100-7100) bellek saatini en yüksekte sabitler; çekirdek saati ve fan kendiliğinden kalır, kullanıcının seçtiği güç seviyesine dokunulmaz, güncelleme gelince yeniden başlatmadan uygulanır. Sonuç: Kervan Yolu ve FM 2010 (Steam/Wine) takılmadan oynandı.
- **Sorun raporu (20 Aralık 2026 dersi):** ekran kartı sorununun sebebi ancak yönetici kayıtlarıyla bulunabildi. Karşılama → Sistem → **Sorun raporu** (`sorun-raporu`, pkexec) yalnız okur; ekran kartı/güç düzeyi, çekirdek ve oturum hataları, çökme kayıtları, son güncelleme ve karşılama günlüğünü toplar, ekrandaki günlüğe ve Belgeler'e yazar ("Günlüğü kopyala" ile Claude'a verilir). Gerçek makinedeki her sorunda önce bu rapor istenir; kullanıcıya komut yazdırılmaz.

## Evren kuralları bu sistemde nasıl uygulanır
1. **Dil sorusu atlanmaz.** Kurulum programı ilk ekranda dil sorar; karşılama uygulaması da her ilk açılışta önce dili sorar (sistem dili önceden seçili gelir).
2. **İmza.** Atatürk'ün sözü yalnız "Bu sistem hakkında" sayfasında, aslına uygun haliyle durur: "Hürriyet ve bağımsızlık benim karakterimdir." — Mustafa Kemal Atatürk (kısaltılmaz, başka yere yazılmaz, seslendirilmez). Karşılama uygulamasının ana ekranında, kurulum programının slaytlarında ve "Bu sistem hakkında" sayfasında "Bir Mr. Anduv! yapımıdır." · 1923. Seslendirmede marka adı söylenmez.
3. **Tema hissettirilir, yazılmaz.** Arayüz metinlerinde ve paket adlarında tema kelimeleri geçmez.
4. **Yalnız Mr. Anduv! markası.** Duvar kâğıtları, açılış ekranı, kurulum slaytları yalnız Mr. Anduv! kimliğini ve ürünlerini gösterir. Linux Mint ve Ubuntu logoları, adları ve sanat paketleri (`mint-artwork`, `mint-meta-*`, `mintsources` markası vb.) kurulmaz; "LMDE/Debian tabanlı" demek serbesttir.
5. **Bayrak** yalnız 2893 sayılı Kanun ölçüleriyle (Gece Ufku duvar kâğıdındaki gibi). Marka mührü (gün doğumu + 1923) ay-yıldız taşımaz; sistem logosu mühürdür.
6. **Gerçek isim yok.** Emre'nin ya da ailesinin adı, adresi, kalp/sevgi hitabı hiçbir dosyaya, varsayılan kullanıcı adına, ekrana yazılmaz. Canlı oturum kullanıcısı `anduv`.
7. **Görsel kalite tabanı.** Kaba yer tutucu yok: ışık, parıltı, katmanlı arka plan. Kaynak: emreanduv/turkiye-yuzyil `mr-anduv-1923`.
8. **Ses.** Açılışta ve karşılamada sesler kısa ve seyrek; anlatım gerekirse Emre'nin ElevenLabs sesi. Müzik gerekirse önce Emre'nin kendi şarkıları.
9. **Her an çıkılabilir.** Karşılama uygulamasının her ekranında "Ana sayfa" ve "Kapat" tek dokunuşla. Sekmeler konumunu korur.
10. **Önce ücretsiz ve açık kaynak.** Her yeni parça önce hazır açık kaynakta aranır; kaynak ve lisans `KAYNAKLAR.md`'ye yazılır. Ücretli hizmet ya da abonelik yok.
11. **Yüzde yüz otomasyon, full remote.** ISO GitHub Actions'ta derlenir ve Release'e konur; Emre telefonundan indirir. Emre'ye kalan tek iş: USB'ye yazmak, Casper'ı USB'den açıp kurulumu onaylamak, Claude'a giriş yapmak.
12. **Sır yok.** Depo public; anahtar, şifre, .env asla girmez.

## Gece Ufku ile eşitleme (Emre, 20 Aralık 2026: "işletim sistemimizin ana teması ile gece ufku temamız senkronize olsun, tıpkı Kaptan Mecit ve CBM gibi")
MrAnduvOS'un ana teması ile Gece Ufku (emreanduv/turkiye-yuzyil) tek tema gibi gelişir; birinde yapılan görsel iyileştirme Emre sormadan öbürüne geçer.
- **Gece Ufku → MrAnduvOS:** Gece Ufku çizimleri (gece-ufku.png ve şafak/gün/akşam/gece) her ISO ve güncelleme derlemesinde `tasarim/gece-ufku-esitle.sh` ile turkiye-yuzyil'den birebir alınır. `esitleme.yml` her gün bakar; değişmişse ISO'yu derletir, kurulu sistemler ertesi gün güncellenir. Mühür değişirse açılış/GRUB/simge görselleri yazı tipine bağlı olduğu için iş kaydı açılır (`tasarim/uret.py`, `tasarim/muhur-kaynak.txt`).
- **MrAnduvOS → Gece Ufku:** manzaralar (`tasarim/duvar/foto`, `gercekci`) tek kaynak burasıdır; turkiye-yuzyil'in Mac, Windows, Linux paketleri ve duvar kâğıdı arşivi onları derlemede çeker, oradaki bekçi her gün yeni manzara var mı bakar.
- Varsayılan iki yanda aynı: Gece Ufku'yla başlar, duvar kâğıdı her dakika değişir, kullanıcı kapatabilir.
- Yeni bir manzara, simge ya da renk önce kendi tek kaynağına girer (manzara burada, Gece Ufku çizimi ve mühür turkiye-yuzyil'de); kopya elle güncellenmez.

## Uzaktan erişim (Emre, 19 Aralık 2026: "full remote")
- Karşılama → Sistem → **Uzaktan erişim** kartı: `uzak-erisim ac` RustDesk'in resmî .deb'ini (GitHub son sürüm, SHA-256 denetimli) kurar, servisini açar (yeniden başlasa da giriş ekranı dahil bağlanılır), uyku/askıya almayı kapatır. `uzak-erisim kapat` geri alır. Kalıcı şifreyi kullanıcı RustDesk penceresinden kendisi belirler; araç şifre koymaz.
- Mac'ten ve telefondan RustDesk istemcisiyle bağlanılır. Oyun yayını için Sunshine + Moonlight (Uygulama Merkezi → Uzaktan bağlantı). Chrome Uzak Masaüstü Linux'ta ayrı bir sanal oturum açar; ekrandaki masaüstü için RustDesk.

## Claude bu sistemde
- Claude Desktop (Linux beta, Debian 12+) Anthropic'in resmi apt deposundan gelir. Uygulamanın kendisi ISO'ya **gömülmez** (lisans: dağıtımı Anthropic'e ait); depo kaydı ve imza anahtarı sistemle gelir, `mranduvos-ilk-acilis` servisi internet bağlanınca `claude-desktop`'ı kendiliğinden kurar.
- Cowork için: kullanıcı `kvm` grubuna eklenir, `vhost_vsock` açılışta yüklenir, QEMU/OVMF/virtiofsd kurulur. Casper'ın BIOS'unda sanallaştırma (VT-x / AMD-V) açık olmalı.
- Linux beta'da Computer Use yok; bu yüzden Claude'un bu makinede çalışması Claude Code (terminal ve masaüstü) ve dosya köprüsü üzerinden yürür.
- Blender: `mranduvos-blender dosya.blend -P betik.py -- [argümanlar]` Blender'ı ekransız çalıştırır (Flathub ya da apt kurulumunu kendisi bulur). Claude sahne kurma, model düzenleme, görüntü/animasyon alma işlerini Python betiğiyle buradan yürütür; ekrana bakılması gereken iş Mac'te yapılır.

## Türkiye grubu, yapay zekâ listesi ve Kişiselleştir (Emre, 20 Aralık 2026)
- Uygulama Merkezi'nde **Türkiye** (e-Devlet, e-Nabız, MHRS, Resmî Gazete, Mevzuat, Meteoroloji, AFAD Deprem, CİMER, UYAP, Dijital Vergi Dairesi, ÖSYM, e-Okul, EBA, İŞKUR, TÜİK, DergiPark, YÖK Tez, Milli Kütüphane, TDK, PTT KEP) ve **TRT** (tabii, TRT Dinle, TRT Çocuk, TRT Haber) grupları. Bankalar, kripto ve özel şirket markaları sistemle gelmez (dolandırıcılık riski, kayırma yok).
- Yapay zekâ: DeepSeek, Mistral, Grok, Qwen, NotebookLM, Kumru menüde; internetsiz Alpaca (Kumru, DeepSeek, Qwen, Gemma, Llama, Mistral modelleri), Speech Note, Upscayl. Çin sunuculu olanların açıklamasında veri uyarısı durur.
- Başla sekmesinde **e-İmza** (kart okuyucu altyapısı + sürücü sayfası) ve **Acil durum: 112** (HAYAT 112 Acil bilgi kartı).
- **Kişiselleştir** (Pisi Linux'un Kaptan'ından ilham; adı ve kodu alınmadı): ilk açılışta dil seçiminden sonra bir kez çıkar, sonra Başla'dan açılır. Masaüstü düzeni Windows gibi / macOS gibi (XFCE; `masaustu-duzen`, eski panel yedeklenir), Koyu/Açık tema, duvar kâğıdı gösterisi, tek tık, güncellemeler otomatik/sor (`guncelleme-ayar`; "sor"da unattended-upgrades ve zamanlayıcı kapanır, bildirim package-update-indicator'dan), fare ve güç ayarlarına geçiş.
- Fikir: MrAnduvOS sürüm kod adları Türkiye'nin ve Türk yurtlarının endemik bitki ve hayvanlarından (Pisi'nin "Karagül"ü gibi; adlar evren kitabından seçilir).

## Uygulama Merkezi (Emre, 18 Aralık 2026)
Karşılama → Uygulamalar sekmesi: `usr/share/mranduvos/uygulamalar.json` kataloğundan seçilmiş, ücretsiz ve güvenilir uygulamalar tek tıkla (Flathub ya da Debian) kurulur; kurulu olan tıklayınca açılır. Ofis (ONLYOFFICE, Microsoft 365 web), Adobe karşılıkları (GIMP, Krita, Inkscape, Scribus, Darktable, Kdenlive, Natron), ses/video, iletişim (WhatsApp/Instagram/Teams web pencereleri), geliştirici araçları ve hemen oynanan oyunlar (tavla, satranç, OpenTTD…). `uygulama-kur` yalnız katalogdaki kimlikleri kurar. İlk grup Mr. Anduv! yapımlarıdır: Nutuk Salonu, Yaşam Rehberi ve Mevzuat Rehberi (45 kanun) vitrindeki web sürümleriyle. "depo" türü (GitHub'dan /opt/mranduvos altına çekip uçbirim kısayolu koyma) ileride uçbirim araçları için kalır. Yeni uygulama önce açık kaynakta aranır, kataloğa eklenir, `KAYNAKLAR.md`'ye yazılır.

## Yapay zekâ yardımcıları ve Stüdyo paketi (Emre, 19 Aralık 2026)
- **Yapay zekâ yardımcıları hazır gelir:** Claude (resmî Linux uygulaması, ilk açılışta), ChatGPT (OpenAI'ın resmî Linux önizlemesi, ilk açılışta; ~540 MB olduğu için yalnız amd64 ve 15 GB+ boş diskte; kurulunca OpenAI'ın imzalı deposu güncellemeyi getirir), Gemini, Copilot, Perplexity (resmî Linux uygulamaları yok; ISO'dan itibaren menüde kendi penceresinde açılır: `mranduvos-web-ac`). Uygulama Merkezi'nde "Yapay zekâ" grubu. Markaların logoları gömülmez, genel simge kullanılır.
- **Yerli model:** TÜBİTAK BİLGEM'in BİLGE ailesi (11 Aralık 2026) açık ağırlıklıdır ama her kullanıcının Bilge Topluluk Lisansı'nı kendisi onaylaması gerekir ve 9B modeli sohbet modeli değil temel modeldir; bu yüzden kendiliğinden kurulmaz. Sohbet modeli çıkınca isteğe bağlı "yerel yapay zekâ" olarak değerlendirilir.
- **Stüdyo paketi (tek tık, Uygulamalar sekmesinin başında):** Blender, Godot, Unity Hub (Flathub topluluk paketi), Krita, Inkscape, GIMP, LibreSprite, Tiled, Audacity, Kdenlive, Android Studio, GitHub Desktop; Node.js, npm, GitHub CLI, Git LFS, Python araçları, ffmpeg. 10 GB'ı aştığı için herkese kendiliğinden kurulmaz. Unreal (Epic hesabı) ve Xcode (yalnız Mac) dışarıda; iOS derlemeleri zaten GitHub Actions'ta.

## Mr. Anduv! oyunları MrAnduvOS'ta tam ve ücretsiz (Emre, 19 Aralık 2026)
"Mevcut ve gelecekteki tüm oyun ve uygulamalarımız yalnız MrAnduvOS'ta ücretsiz oynanabilmeli; diğer platform ve mağazalarda mevcut kurallarımız geçerli. Amaç işletim sistemimizi kullanmaya teşvik ve kullananlara hediye."
- `oyunlar/oyunlar.json`: bütün oyun ve uygulamalar (anahtar, depo, web klasörü, gerekirse vite derlemesi, **sabit port**). Yeni ürün listenin sonuna yeni portla eklenir; port hiç değişmez (kayıtlar porta bağlıdır).
- `.github/workflows/oyunlar.yml`: her gün her ürünün main'deki son web sürümünü alır, gerekeni derler, `oyunlar` Release'ine paketler (SHA256SUMS ile).
- **Hepsi kendiliğinden kurulur (Emre, 19 Aralık 2026: "bütün oyun ve uygulamalarımızı mranduvos'a yüklememiz lazım"):** kurulu sistemin ilk internet bağlantısında `ilk-acilis` bir kez `oyun-kur --hepsi` çalıştırır; `.hepsi` işaretiyle listeye sonradan giren ürünler de günlük güncellemeyle gelir. Kişinin kaldırdığı ürün geri getirilmez.
- **Liste sistem paketini beklemez:** `oyun-kur` her çalışmada Release'teki `oyunlar.json`'ı SHA256SUMS ile denetleyip `/var/lib/mranduvos/oyunlar.json`'a yazar; `oyun-sunucu`, karşılama ve `mranduvos-oyun` önce onu okur. Yeni oyun `oyunlar/oyunlar.json`'a eklenince ertesi gün bütün kurulu MrAnduvOS'lara gider.
- Unity WebGL oyunları (Uç Yurdu, Kervansaray) deponun `webgl` dalından alınır (`"dal": "webgl", "dizin": "."`); dosyalar kendini açan (.unityweb) biçimde olduğu için yerel sunucuda ek başlık gerekmez.
- Unreal yapımları (İstanbul Turu / `ayaz-unreal`) web'e çıkmadığı için bu listeye girmez; Linux derlemesi Dell MrAnduvOS'a geçince orada (kendi barındırılan çalıştırıcıyla) üretilip ayrı bir "yerel" türüyle eklenecek.
- MrAnduvOS'ta: karşılama → Oyunlar → "Mr. Anduv! oyunları" (tek tek ya da Hepsini kur); `oyun-kur` indirir, denetler, /opt/mranduvos/oyunlar altına kurar, menüye ekler; `hep-guncel` her gün günceller. `mranduvos-oyun-sunucu` her ürünü yalnız 127.0.0.1'de kendi portunda sunar ve sayfaya `window.MRANDUVOS` işaretini ekler; `mranduvos-oyun <anahtar>` kendi penceresinde açar. İnternetsiz çalışır.
- Tam Sürüm: ortak `tam-surum.js` satışı yalnız iOS/Android mağaza uygulamasında açar; başka bilgisayardaki web sürümleri 23. bölümde durur (kilit ekranı mağaza ve MrAnduvOS bağlantılı; kendi kilidi olan oyunlarda `ortak/web-kilit.js`); MrAnduvOS'taki yerel sürümler tam açılır. Mağazalardaki fiyat ve 23 kuralı değişmez. Mağaza uygulamalarında ve mağaza metinlerinde MrAnduvOS'taki ücretsiz sürüm anılmaz (mağaza kuralları).

## Flathub anahtarı ve dürüst kurulum sonucu (Dell dersi, 20 Aralık 2026)
Dell'de Flathub kaydı vardı ama imza anahtarı yoktu; betikler kaydı "var" görüp geçti, 12 uygulamayı atlayıp "Stüdyo paketi kuruldu" yazdı. Kural: her Flathub kurulumundan önce ve günlük güncellemede `flathub-hazirla` çalışır; Flathub'ın resmi anahtarı (`/usr/share/mranduvos/flathub.gpg`, parmak izi 6E5C05D979C76DAF93C081354184DD4D907A7CAE) yoksa yerine koyar, imza denetimi asla kapatılmaz. Anahtarın son geçerlilik tarihi 14 Haziran 2027: Flathub'ın yenilediği anahtar ondan önce pakete konur. Paket betikleri atlanan uygulamayı başarı saymaz; adlarını yazıp hata koduyla biter. CI'daki oyun paketi denemesi anahtarı silip onarımı sınar. **Yarım paket tamamlanır:** Oyun, Stüdyo ve Yayın paketi başlarken `/var/lib/mranduvos/istenen/<paket>` işareti koyar, tam bitince kaldırır; `hep-guncel` her gün işareti duran paketi yeniden çalıştırır (günlük `/var/log/mranduvos-<paket>-paketi.log`). İşaretten önce yarım kalmış kurulumlar da bulunur: Wine kurulu ama Steam yoksa Oyun paketi, gh + git-lfs kurulu ama Blender yoksa Stüdyo paketi istenmiş sayılır (Wine ve bu ikili yalnız o paketlerle gelir).

## Türk yapımı oyunlar (Emre, 20 Aralık 2026)
Oyunlar sekmesinde "Türk yapımı oyunlar" bölümü: Türk stüdyolarının Steam oyunları (karsilama.py `TURK_OYUNLARI`). Tıklayınca Steam kuruluysa kendi mağaza sayfası, değilse tarayıcıda Steam sayfası açılır. Oyun dosyası, logo, kapak gömülmez. Yeni oyun eklenmeden önce stüdyonun Türk olduğu ve Linux uyumu (Steam Linux sürümü ya da ProtonDB) doğrulanır; şiddet içeren oyunun kartında 18+ yazar. Kaynaklar KAYNAKLAR.md'de.

## Oyun katmanı (Emre'nin özel ricası, 18 Aralık 2026)
"Bu işletim sistemimizde ben dahil kullanıcılar rahatlıkla hem eski oyunları hem yeni oyunları sorunsuz, zahmetsiz oynayabilsin."
- **Tek tık "Oyun paketi"** (karşılama → Oyunlar): Steam (Proton), Heroic (Epic/GOG/Amazon), Lutris, ProtonUp-Qt; Windows .exe için Bottles ve Wine (.exe çift tıkla açılır); eski oyunlar için RetroArch, DOSBox Staging, ScummVM; GameMode, MangoHud, 32 bit sürücüler.
- ISO'da hazır: oyun kolları için `steam-devices`, Vulkan sürücüleri. Büyük uygulamalar ISO'ya gömülmez (2 GB sınırı), tek tıkla kurulur.
- Eski bilgisayar notu: Vulkan desteklemeyen eski ekran kartlarında (ör. Acer Extensa 5630) DirectX 10-12 oyunları çalışmaz; DirectX 9 ve öncesi, DOS ve konsol klasikleri çalışır.
- Mr. Anduv! oyunlarının web sürümleri karşılama uygulamasından açılır.
- **Yayıncı ve oyuncu dostu (Emre, 19 Aralık 2026):** Oyunlar sekmesinde tek tık **Yayın paketi** (`yayin-paketi`): OBS Studio + oyun yakalama eklentisi (Steam'in çalışma ortamına uygun Vulkan katmanıyla) + GStreamer eklentisi, GPU Screen Recorder, EasyEffects, qpwgraph, Discord, AntiMicroX. Uygulama Merkezi'nde "Yayın ve kayıt" ve "Konsol ve bulut oyun" grupları: chiaki-ng (PlayStation 4/5 Remote Play), Greenlight (Xbox uzaktan oynatma ve bulut), GeForce NOW ve Xbox Cloud Gaming (kendi penceresinde), PCSX2, PPSSPP, RPCS3, Dolphin, Game Boy için mGBA. Öykünücülere BIOS, yazılım ya da oyun dosyası verilmez; kullanıcı kendi konsolunun ve oyunlarının kopyasını kullanır. NC/ND lisanslı öykünücüler (ör. DuckStation) alınmaz.
- **Championship Manager 01/02 (Emre, 19 Aralık 2026):** Eidos 2008 sonunda ücretsiz indirilebilir yaptı (freeware; açık kaynak değil, dağıtım hakkı hak sahibinde), bu yüzden oyun dosyası ISO'ya ya da depoya konmaz. Oyunlar sekmesindeki kart `cm0102-kur`'u çalıştırır: İndirilenler'de dosya yoksa ücretsiz indirme sayfasını ve topluluk sitesini (champman0102.co.uk) açar; dosya varsa zip'i ve CD kalıbını (7zip) açar, ayrı bir Wine önekinde kurulumu başlatır, kalıbı Wine'da D: CD sürücüsü yapar, menüye kısayol koyar; kuruluysa oyunu açar. Topluluğun GPL-3.0 yerel bağlantı noktası (CM 01/02 Bosman Edition) olgunlaşınca Wine'sız seçenek olarak değerlendirilir. GeForce NOW'ın yerel Linux uygulaması NVIDIA'nın kendi Flatpak deposunda; Flathub'a girerse kataloğa yerel uygulama olarak alınır.

## Derleme
- `derle.sh` Debian 13 kapsayıcısında `live-build` çalıştırır. Yerelde: `sudo MRANDUVOS_MASAUSTU=xfce ./derle.sh` (ya da `cinnamon`).
- `.github/workflows/iso.yml`: `main`'e gönderimde, etiketle ve haftada bir (güvenlik güncellemeleri ISO'ya girsin diye) iki ISO'yu (XFCE + Cinnamon) üretir, Ventoy'lu sanal USB'den açarak dener, aynı `iso-<tarih>` Release'ine koyar.
- `.github/workflows/denetim.yml`: her PR'da sırsız denetim (shellcheck, Python derleme, .desktop doğrulama, paket derleme, kural taraması).

## Ortak çalışma: ChatGPT + Claude
emreanduv/mranduv-studio `AGENTS.md` geçerlidir. İş `claude/<konu>` ya da `chatgpt/<konu>` dalında.

**Bu depoda `main`'e birleştirme için Emre'ye sorulmaz** (Emre'nin kararı ve onayı, 18 Aralık 2026). Şart: Denetim yeşil, iki ISO (XFCE + Cinnamon) derlenmiş ve Ventoy denemesi geçmiş olmalı; biri kırmızıysa birleştirilmez. Birleştirilen PR'a ne alındığı ve test sonuçları yazılır. Diğer Mr. Anduv! depolarında Emre'nin onay kuralı aynen geçerlidir. Her iş öbür ajana denetletilir; denetim "Denetim: <iş>" Issue'su + `chatgpt/<konu>-denetim` dalı.

### Gerçek görsel kuralı: ana ve arka plan görselleri gerçek ya da gerçeğe yakın (Emre'nin kuralı, 21 Aralık 2026; bütün oyun ve uygulamalar, mevcut ve yeni)
Emre: "çizgi film gibi görseller kullanmak yerine kendi gerçek ya da gerçeğe yakın görsellerimizi kullanalım artık." Miditasion'un arka planları ve MrAnduvOS / Gece Ufku (Türkiye Yüzyıl) duvar kâğıtlarıyla görüldü: gerçek görsel ürünü bir anda profesyonel yapar. Gelişim Defteri G153, evren kitabı 16. bölüm, HUKUK 19. madde.
- **Kapsam:** açılış ve ana ekran görselleri, menü ve sahne arka planları, bölüm/kart kapakları, duvar kâğıtları, mağaza ve tanıtım görselleri. Bunlar çizgi film ya da düz çizim olmaz; gerçek fotoğraf ya da gerçeğe yakın (fotoğraf gerçekliğinde 3B çizim / üretim) olur.
- **Kapsam dışı:** oyunun oynanan karakterleri, yaratıkları, simgeler ve arayüz çizimleri oyunun kendi çizgisinde kalabilir (evren kitabındaki ortak karakterler). Kalite tabanı yine geçerlidir: kaba ya da yer tutucu çizim yok.
- **Kaynak sırası:** (1) kendi çektiğimiz ya da kendi 3B sahnemizden aldığımız görüntü; (2) lisansı belli gerçek fotoğraf: CC0 / kamu malı (Wikimedia Commons CC0-PD, NASA, Poly Haven HDRI ve dokular), CC BY (atıfla); Unsplash / Pexels / Pixabay lisanslı fotoğraf yalnız ürün içinde, ham dosya public repoya girmez (`mranduv-studio/assets/…`); (3) gerçeğe yakın üretim: Blender / Unreal / three.js ile gerçek dokulu sahne ya da yapay zekâ ile fotoğraf gerçekliğinde genel manzara (HUKUK 14). Önce Açık Kaynak Defteri (`evren/KAYNAKLAR.md`).
- **Gerçek yer gerçek fotoğrafla:** adı anılan gerçek bir yer (Kapadokya, Galata, Nemrut…) gösterilecekse o yerin gerçek fotoğrafı ya da ona sadık 3B sahne kullanılır; yapay zekâ ile uydurma "Kapadokya" yapılmaz. Yer seçiminde önce Türkiye, sonra Türk yurtları (evren kitabı 4b).
- **Yasaklar (HUKUK):** tanınır gerçek kişi yüzü, marka/logo/tabela, plaka yok (gerekirse bulanıklaştırılır ya da kırpılır); Türk bayrağı fotoğrafı yalnız kanun ölçüsündeki gerçek bayrak, yapay zekâ bayrağı yok; Kâbe ve Mescid-i Nebevî arka plan yapılmaz; cami ve dinî mekân görseli saygılı ve sakin, üstüne oyun öğesi binmez.
- **Kalite ve okunurluk:** ekranın en az 2 katı çözünürlük (telefonda en az 1170 px genişlik), WebP/JPEG sıkıştırma; Grafik ayarı Düşük'te küçük boy yüklenir (G152). Yazı ve düğme görselin üstüne geliyorsa koyu ya da açık örtü katmanı konur, beyaz yazı açık zeminde kalmaz (19 Aralık dersi). Aydınlık ve Koyu temada ayrı ton.
- **Kayıt:** her görselin kaynağı, lisansı ve çekeni ürünün lisans dosyasına ve Yardım → "Lisanslar ve kaynaklar"a yazılır; yapay zekâ üretimi araç + tarih + istem özetiyle (HUKUK 14). Steam yapay zekâ beyanı Emre'nin son adımıdır.
- **Mevcut ürünler:** Gelişim Defteri G153 sütunundaki `⏳` ürünlerde ana ve arka plan görselleri sırayla değiştirilir; önce mağazadaki ürünler, her ürünün bir sonraki sürümünde. Değişen görsel cihazda (390×844, 844×390) gözle denetlenir.
