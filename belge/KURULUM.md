# MrAnduvOS'u Casper'a kurmak

Kurulum diskin **tamamını** siler. Önce saklamak istediğin dosyaları yedekle.

## Gerekenler
- En az 8 GB USB bellek
- İnternet (kablosuz yeter)
- Casper şarjda

## 1. ISO'yu USB'ye yaz (Mac'ten)
1. GitHub'da `emreanduv/mranduvos` → Releases → son `MrAnduvOS-….iso` dosyasını indir.
2. Balena Etcher'ı aç → **Flash from file** → ISO → USB'yi seç → **Flash**.

## 2. Casper'ın BIOS ayarları (bir kez)
Açılışta **F2** (bazı modellerde **Del**) ile BIOS'a gir:
- **Virtualization / VT-x / SVM:** Enabled (Claude Cowork bunu ister)
- **Secure Boot:** açık kalabilir (Debian imzalı önyükleyici kullanır). Sorun çıkarsa Disabled.
- Kaydet ve çık (**F10**).

## 3. USB'den aç ve kur
1. Açılışta **F7** (ya da F12 / F11) → USB belleği seç.
2. Menüde ilk satır → Gece Ufku masaüstü açılır, karşılama ekranı dil sorar.
3. **MrAnduvOS kur** → dil → konum (İstanbul) → klavye (Türkçe Q) → **Diski sil** → kullanıcı adı ve şifre → **Kur**.
4. Bitince USB'yi çıkar, yeniden başlat.

## 4. İlk açılış
- İnternete bağlan. Claude Desktop arka planda kendiliğinden kurulur (birkaç dakika). Karşılama ekranında **Claude** sekmesinden durumu görürsün ya da **Claude'u şimdi kur**.
- Claude'u aç, hesabınla giriş yap.
- Oyun istersen: Karşılama → **Oyunlar** → **Oyun paketini kur**.

Bir Mr. Anduv! yapımıdır. · 1923
