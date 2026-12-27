# İmza anahtarlarının AÇIK yarıları

Buraya yalnız `gpg --armor --export` çıktısı (`-----BEGIN PGP PUBLIC KEY BLOCK-----`) konur, her anahtar ayrı `.asc` dosyasına.
**Gizli anahtar (`PRIVATE KEY BLOCK`) asla buraya ya da depoya girmez**; o yalnız GitHub gizli değişkenindedir (`belge/IMZA-ANAHTARI.md`).

Paketleme bu klasördeki her `.asc`'yi `/usr/share/mranduvos/imza/anahtarlik.gpg` anahtarlığına koyar; bilgisayarlar
yalnız bu anahtarlardan biriyle imzalanmış güncellemeyi kurar. Bir anahtarı çıkarmak, onunla imzalanan her şeyi
sonraki sürümden itibaren reddettirir (`belge/IMZA.md`).

## Şu anki anahtarlar (26 Aralık 2026)
| Dosya | Görev | Parmak izi |
|---|---|---|
| `asil.asc` | Asıl: yayınları imzalar, gizli yarısı yalnız GitHub gizli değişkeninde | `4EBA FCEC E4C7 2A0C 52D5 5933 0A02 6710 6C52 3A21` |
| `yedek.asc` | Yedek: çevrim dışı, yalnız asıl anahtar çalınır ya da kaybolursa kullanılır | `EA95 787E 5E15 2840 0B1C F4A4 9627 8562 4F8F 1B1D` |
