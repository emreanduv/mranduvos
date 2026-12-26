# İmza anahtarını üretme ve GitHub'a ekleme (Emre'nin adımları)

Bu iş yalnız Emre'nin kendi Mac'inde yapılır. **Gizli anahtar** (`PRIVATE KEY BLOCK`) hiçbir yere yapıştırılmaz: depoya, sohbete, e-postaya, nota. Tek gittiği yer GitHub'ın gizli değişkenidir. **Açık anahtar** (`PUBLIC KEY BLOCK`) gizli değildir; sohbete yapıştırılabilir.

İki anahtar üretilecek: **asıl anahtar** GitHub'a gider, **yedek anahtar** çalınma ihtimaline karşı USB'de durur (`belge/IMZA.md`).

## 1. GnuPG'yi kur (bir kez)
Terminal'i aç ve şunu yaz:
```
brew install gnupg
```
Homebrew yoksa [gpgtools.org](https://gpgtools.org) adresinden GPG Suite'i kur.

## 2. Asıl anahtar
```
gpg --quick-gen-key "MrAnduvOS imza" ed25519 sign never
```
- Bir parola sorar. Güçlü bir parola yaz ve not et; bu parola GitHub'a ayrı gizli değişken olarak girecek.

## 3. Yedek anahtar
```
gpg --quick-gen-key "MrAnduvOS yedek imza" ed25519 sign never
```
- Bunun parolası **farklı** olsun.
- USB'yi tak ve yedeğin gizli yarısını USB'ye yaz. `USB` yerine kendi USB'nin adını yaz:
  ```
  gpg --armor --export-secret-keys "MrAnduvOS yedek imza" > /Volumes/USB/mranduvos-yedek-gizli.asc
  ```
- Sonra Mac'ten sil (yalnız USB'de kalsın):
  ```
  gpg --delete-secret-keys "MrAnduvOS yedek imza"
  ```
- USB'yi güvenli bir yerde sakla. Parolasını kâğıda yaz ve USB'den ayrı bir yerde tut.

## 4. Açık anahtarları Claude'a ver
```
gpg --armor --export "MrAnduvOS imza" "MrAnduvOS yedek imza"
```
- Çıkan metin `-----BEGIN PGP PUBLIC KEY BLOCK-----` ile başlar.
- Bunu sohbete yapıştır; Claude PR'daki `imza/anahtarlar/` klasörüne koyar.
- **İçinde `PRIVATE` geçiyorsa yapıştırma, dur.**
- Parmak izlerini de ver, Claude karşılaştırsın:
  ```
  gpg --fingerprint "MrAnduvOS imza" "MrAnduvOS yedek imza"
  ```

## 5. Asıl anahtarı GitHub'a ekle
1. Gizli anahtarı panoya kopyala (ekrana yazılmaz, parola sorabilir):
   ```
   gpg --armor --export-secret-keys "MrAnduvOS imza" | pbcopy
   ```
2. github.com/emreanduv/mranduvos → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**.
3. Name: `MRANDUVOS_IMZA_ANAHTARI`. Secret kutusuna Cmd+V ile yapıştır, **Add secret**.
4. Yine **New repository secret**. Name: `MRANDUVOS_IMZA_PAROLA`. Secret: 2. adımdaki parola. **Add secret**.
5. Panoyu temizle:
   ```
   pbcopy < /dev/null
   ```

## 6. Asıl anahtarın yedeği
Asıl anahtarın gizli yarısını da aynı USB'ye yaz. GitHub'daki değişken okunamaz; anahtar değiştirmek için bu yedek gerekir.
```
gpg --armor --export-secret-keys "MrAnduvOS imza" > /Volumes/USB/mranduvos-asil-gizli.asc
```

## Bittiğinde
Claude'a "anahtar eklendi" demen yeter. Claude şunları yapar:
1. Açık anahtarları PR'a koyar.
2. Paketin bu anahtarlarla derlendiğini dener. Gizli değişken yalnız main'de açılır; ilk main yayınında anahtar ile açık yarı uyuşmazsa yayın durur, imzasız ya da yanlış imzalı sürüm çıkmaz.
3. CEO oturumuna "birleştirilebilir" yazar.

İlk imzalı sürüm main'den çıkınca bilgisayarlar onu eski yoldan kurar; ondan sonraki her güncelleme yalnız bu anahtarla imzalıysa kurulur.

## Kendin doğrulamak istersen (ISO)
Release'teki `ISO-SHA256SUMS` ve `ISO-SHA256SUMS.sig` dosyalarını indir, sonra:
```
gpg --verify ISO-SHA256SUMS.sig ISO-SHA256SUMS
```
Sonuçta "Good signature from MrAnduvOS imza" görmelisin. Ardından:
```
shasum -a 256 -c ISO-SHA256SUMS --ignore-missing
```
