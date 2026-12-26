#!/bin/bash
# Kendi .deb paketlerimizi derler: paketle.sh <çıktı dizini> <sürüm>
set -euo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
CIKTI="${1:-$KOK/_paketler}"
SURUM="${2:-$(date -u +%Y.%m.%d)}"
PNG="$KOK/tasarim/png"
GECICI="$(mktemp -d)"
trap 'rm -rf "$GECICI"' EXIT
mkdir -p "$CIKTI"

for paket in mranduvos-tema mranduvos-karsilama; do
  cp -a "$KOK/paketler/$paket" "$GECICI/$paket"
done

T="$GECICI/mranduvos-tema"
install -d "$T/usr/share/backgrounds/mranduvos" "$T/usr/share/mranduvos"
install -m644 "$KOK"/tasarim/duvar/*.png "$KOK"/tasarim/duvar/foto/*.jpg "$KOK"/tasarim/duvar/gercekci/*.jpg \
  "$KOK"/tasarim/duvar/KAYNAK.txt "$T/usr/share/backgrounds/mranduvos/"
install -m644 "$PNG"/plymouth/*.png "$T/usr/share/plymouth/themes/mranduvos/"
install -m644 "$PNG"/grub/*.png "$T/usr/share/grub/themes/mranduvos/"
for d in "$PNG"/simge/*/; do
  b="$(basename "$d")"
  install -Dm644 "$d/mranduvos.png" "$T/usr/share/icons/hicolor/${b}x${b}/apps/mranduvos.png"
done
install -Dm644 "$PNG/simge/256/mranduvos.png" "$T/usr/share/pixmaps/mranduvos.png"
# Kullanıcı resmi (giriş ve kilit ekranı): Debian logosu yerine mühür
install -Dm644 "$PNG/simge/256/mranduvos.png" "$T/usr/share/mranduvos/kullanici.png"
echo "$SURUM" > "$T/usr/share/mranduvos/surum"

K="$GECICI/mranduvos-karsilama"
install -Dm644 "$PNG/karsilama/baslik.png" "$K/usr/share/mranduvos/karsilama/baslik.png"
install -Dm644 "$PNG/simge/256/mranduvos.png" "$K/usr/share/mranduvos/karsilama/muhur.png"
install -Dm644 "$KOK/oyunlar/oyunlar.json" "$K/usr/share/mranduvos/oyunlar.json"
# İmza anahtarlığı (belge/IMZA.md): bilgisayar yalnız bu açık anahtarlardan biriyle imzalanmış güncellemeyi kurar.
# Anahtarsız paket hiçbir güncellemeyi kuramaz; main'den yayında (MRANDUVOS_IMZA_SART=1) bu yüzden derleme durur.
if "$KOK/imza/anahtarlik-yap.sh" "$GECICI/anahtarlik.gpg"; then
  install -Dm644 "$GECICI/anahtarlik.gpg" "$K/usr/share/mranduvos/imza/anahtarlik.gpg"
elif [ -n "${MRANDUVOS_IMZA_SART:-}" ]; then
  echo "HATA: imza/anahtarlar boş; anahtarsız paket yayınlanmaz (belge/IMZA-ANAHTARI.md)" >&2; exit 1
else
  echo "  UYARI: imza anahtarı yok; bu paketler güncelleme kuramaz (yalnız deneme)" >&2
fi

for paket in mranduvos-tema mranduvos-karsilama; do
  sed -i "s/@SURUM@/$SURUM/" "$GECICI/$paket/DEBIAN/control"
  find "$GECICI/$paket" -type d -exec chmod 755 {} +
  dpkg-deb --root-owner-group -Zxz --build "$GECICI/$paket" "$CIKTI/${paket}_${SURUM}_all.deb" >/dev/null
  echo "  $CIKTI/${paket}_${SURUM}_all.deb"
done
