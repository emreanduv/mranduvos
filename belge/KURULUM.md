# MrAnduvOS'u Casper'a kurmak

Kurulum diskin **tamamını** siler. Önce saklamak istediğin dosyaları yedekle.

## Gerekenler
- En az 8 GB USB bellek
- İnternet (kablosuz yeter)
- Casper şarjda

## 1. ISO'yu USB'ye koy
GitHub'da `emreanduv/mranduvos` → Releases → son `MrAnduvOS-….iso` dosyasını indir.

**Ventoy'lu USB (önerilen):** ISO dosyasını Ventoy belleğine kopyala, bu kadar. Linux Mint ve Pardus ISO'larının yanında durabilir.

**Ventoy yoksa:** Balena Etcher → **Flash from file** → ISO → USB → **Flash**.

## 2. Casper'ın BIOS ayarları (bir kez)
Açılışta **F2** (bazı modellerde **Del**) ile BIOS'a gir:
- **Virtualization / VT-x / SVM:** Enabled (Claude Cowork bunu ister)
- **Secure Boot:** açık kalabilir (Debian imzalı önyükleyici kullanır). Sorun çıkarsa Disabled.
- Kaydet ve çık (**F10**).

## 3. USB'den aç ve kur
1. Açılışta **F7** (ya da F12 / F11) → USB belleği seç.
   Ventoy'da: listeden `MrAnduvOS-….iso` → **Boot in normal mode**.
2. Menüde ilk satır → Gece Ufku masaüstü açılır, karşılama ekranı dil sorar.
3. **MrAnduvOS kur** → dil → konum (İstanbul) → klavye (Türkçe Q) → **Diski sil** → kullanıcı adı ve şifre → **Kur**.
4. Bitince USB'yi çıkar, yeniden başlat.

## 4. İlk açılış
- İnternete bağlan. Claude Desktop arka planda kendiliğinden kurulur (birkaç dakika). Karşılama ekranında **Claude** sekmesinden durumu görürsün ya da **Claude'u şimdi kur**.
- Claude'u aç, hesabınla giriş yap.
- Oyun istersen: Karşılama → **Oyunlar** → **Oyun paketini kur**.

## Güncelleme gelmiyorsa
Güncellemeler kendiliğinden gelir. Günlerdir gelmediyse bilgisayarı yeniden başlat, internete bağlı bırak: güncelleme açılıştan sonraki yarım saat içinde başlar. Beklemek istemezsen Karşılama → **Güncellemeler**'e dokun. (21 Aralık 2026 sürümünde günlük güncelleme durabiliyordu; bu, yeni sürümde düzeldi.)

Bir Mr. Anduv! yapımıdır. · 1923
