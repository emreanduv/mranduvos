# MrAnduvOS

Debian 13 tabanlı, Linux Mint Debian Edition (LMDE) çizgisinde, XFCE masaüstlü işletim sistemi. Eski bilgisayarlarda da hafif çalışır. Gece Ufku görünümüyle, Claude'la ve oyunlarla hazır gelir.

![Açılış](tasarim/png/acilis-menusu.png)

## İndir ve kur

1. [Releases](../../releases/latest) sayfasından son `MrAnduvOS-*.iso` dosyasını indir.
2. **Ventoy'lu USB'n varsa** ISO dosyasını belleğe kopyalaman yeter. Yoksa en az 8 GB'lık bir USB belleğe [Balena Etcher](https://etcher.balena.io/) ile yaz.
3. Bilgisayarı USB'den aç (çoğu dizüstüde açılışta F7, F11 ya da F12). Ventoy menüsünde MrAnduvOS'u seç, **Boot in normal mode**.
4. Canlı masaüstünde **MrAnduvOS kur** → dil → saat dilimi → klavye → **Diski sil ve kur** → kullanıcı.
5. Yeniden başlat ve internete bağlan: Claude Desktop kendiliğinden kurulur.

Ayrıntılı adımlar: [belge/KURULUM.md](belge/KURULUM.md).

## Neler var

| | |
|---|---|
| Masaüstü | XFCE (altta tek panel, Whisker menü), Gece Ufku duvar kâğıtları, Mint-Y koyu kırmızı tema, Inter yazı tipi |
| Açılış | Açılış ilerledikçe ufuktan doğan güneş (Plymouth), Gece Ufku GRUB menüsü |
| Karşılama | İlk ekranda dil sorusu; güncellemeler, yazılım, yedekleme, Claude, oyunlar tek yerde |
| Claude | Anthropic'in resmi deposu hazır; ilk açılışta Claude Desktop kurulur, Cowork için sanallaştırma ayarlanır |
| Oyunlar | Tek tıkla Steam (Proton), Wine, Lutris, Heroic, GameMode, MangoHud |
| Günlük | Firefox, LibreOffice, VLC, Thunar, Mousepad, Timeshift, Yazılım ve Güncelleme Yöneticisi |
| Sürücüler | NVIDIA kartı varsa karşılama ekranından tek tıkla Debian'ın sürücüsü |

## Derleme

ISO, `main`'e her gönderimde ve her pazar GitHub Actions'ta derlenip Release'e konur. Yerelde (Debian/Ubuntu, root): `sudo ./derle.sh`. Görseller: `python3 tasarim/uret.py <turkiye-yuzyil yolu>`.

## Lisans ve emek

Kod ve Mr. Anduv! çizimleri GPL-3.0. Debian, Linux Mint (LMDE araçları), Calamares, XFCE ve diğer bileşenler kendi lisanslarıyla; döküm: [KAYNAKLAR.md](KAYNAKLAR.md). Linux Mint ve Debian adları kendi sahiplerinindir; MrAnduvOS onlardan bağımsız bir türevdir.

Bir Mr. Anduv! yapımıdır. · 1923
