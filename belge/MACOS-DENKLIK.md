# macOS denkliği defteri

Emre'nin kuralı (30 Aralık 2026): Kaptan Mecit ile CBM nasıl eşit tutuluyorsa, MrAnduvOS da kullanım kolaylığında,
konforunda ve kullanıcı dostu olmakta macOS'la denk götürülür. Teknik ve fikrî temel Debian, Linux Mint ve Pardus'tur;
denklik görünüşü kopyalamak değil, aynı rahatlığı vermektir. Apple'ın adı, logosu, simgesi ve arayüz tasarımı alınmaz.

Her yeni macOS sürümünde ve her büyük MrAnduvOS işinde bu tabloya bakılır: `✓` var, `~` kısmen, `⏳` yapılacak,
`—` Linux'ta yapılamaz (nedeni yazılır). Bilinmeyen `?` kalır, tahminle `✓` yazılmaz. Yeni bir satır açılınca
Bilig'in bilgi bankasına (`bilig/bilgi.json`) da karşılığı eklenir.

| macOS | MrAnduvOS karşılığı | Durum | Not |
|---|---|---|---|
| İlk açılış yardımcısı | Dil sorusu + Kişiselleştir + Karşılama | ✓ | |
| Spotlight | Windows+Boşluk (uygulama), Windows+F (dosya, Catfish) | ~ | Tek kutuda uygulama + dosya + hesap birleşimi ⏳ |
| Hızlı Bakış (Boşluk) | Hızlı Bak (XFCE Boşluk, Cinnamon sağ tık) | ✓ | |
| Time Machine | Timeshift (sistem) + Déjà Dup (kişisel dosyalar) | ~ | Déjà Dup ISO'da; dış diski takınca "Yedekle" önerisi ⏳ |
| Gece Vardiyası | Gece ışığı (redshift / Cinnamon) | ✓ | |
| Yazılım Güncelleme (sessiz) | Günlük güncelleme + "Güncellemeler" kartı | ✓ | |
| App Store | Uygulama Merkezi | ✓ | |
| Siri | Bilig (Windows+A, internetsiz) | ~ | Sesle konuşma ⏳ |
| Anahtar Zinciri | GNOME Anahtarlık + Parolalar ve Anahtarlar (seahorse) | ✓ | |
| Touch ID | Parmak izi (fprintd) | ~ | Okuyuculu makinelerde; Ayarlar'da kayıt yolu ⏳ |
| VoiceOver | Orca ekran okuyucu | ~ | Kısayol ve Türkçe ses denemesi ⏳ |
| AirDrop | LocalSend (Uygulama Merkezi) | ✓ | iPhone, Android, Mac, Windows ile |
| Süreklilik / ortak pano | KDE Connect (telefon) | ~ | iPhone'da sınırlı |
| Canlı Metin | NormCap (Uygulama Merkezi) | ✓ | |
| Ekran görüntüsü (⇧⌘4) | Shift+Windows+S, Print | ✓ | |
| Dock | Kişiselleştir → "macOS gibi" düzen | ✓ | |
| İzleme dörtgeni hareketleri | — | ⏳ | XFCE'de yok; touchegg Debian'da değil, araştırılacak |
| Mission Control | Alt+Tab önizleme, Windows+oklar | ~ | Tüm pencereleri yan yana gösterme ⏳ |
| Taşıma Yardımcısı | — | ⏳ | Windows/Mac'ten dosya, yer imi, duvar kâğıdı taşıma |
| iCloud | — | — | Kendi sunucumuz yok (bağımsızlık: hesap açtırmayız); lifebox yerli seçenek |
| AirPlay | — | ⏳ | Ekranı televizyona yansıtma araştırılacak |
| Bul | — | — | Hesap ve sunucu gerektirir |
| Sesli Dikte | — | ⏳ | İnternetsiz Türkçe dikte (Speech Note yerel model) |

Sıradaki iş sırası (yüksek etki, düşük risk): Spotlight tek kutu, Déjà Dup dış disk önerisi, Taşıma Yardımcısı,
izleme dörtgeni hareketleri.
