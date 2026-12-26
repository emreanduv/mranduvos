# İmza anahtarlarının AÇIK yarıları

Buraya yalnız `gpg --armor --export` çıktısı (`-----BEGIN PGP PUBLIC KEY BLOCK-----`) konur, her anahtar ayrı `.asc` dosyasına.
**Gizli anahtar (`PRIVATE KEY BLOCK`) asla buraya ya da depoya girmez**; o yalnız GitHub gizli değişkenindedir (`belge/IMZA-ANAHTARI.md`).

Paketleme bu klasördeki her `.asc`'yi `/usr/share/mranduvos/imza/anahtarlik.gpg` anahtarlığına koyar; bilgisayarlar
yalnız bu anahtarlardan biriyle imzalanmış güncellemeyi kurar. Bir anahtarı çıkarmak, onunla imzalanan her şeyi
sonraki sürümden itibaren reddettirir (`belge/IMZA.md`).
