#!/usr/bin/env bash
# Gece Ufku ↔ MrAnduvOS eşitlemesi (Gece Ufku → MrAnduvOS yönü).
# Gece Ufku'nun tek kaynağı emreanduv/turkiye-yuzyil'dir; çizimleri derlemede birebir buraya alınır,
# böylece orada yapılan her iyileştirme bir sonraki ISO'ya ve kurulu sistemlerin günlük güncellemesine girer.
# Öbür yön: turkiye-yuzyil derlemeleri MrAnduvOS'un manzaralarını (tasarim/duvar/foto, gercekci) kendisi çeker.
# Kullanım: bash tasarim/gece-ufku-esitle.sh [anahtar dosyası]
set -euo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
GECICI="$(mktemp -d)"
trap 'rm -rf "$GECICI"' EXIT
git init -q "$GECICI/t"
git -C "$GECICI/t" remote add origin https://github.com/emreanduv/turkiye-yuzyil
git -C "$GECICI/t" config remote.origin.promisor true
git -C "$GECICI/t" config remote.origin.partialclonefilter blob:none
git -C "$GECICI/t" fetch -q --depth=1 --filter=blob:none origin "${TEMA_REF:-main}"
git -C "$GECICI/t" sparse-checkout init --no-cone
git -C "$GECICI/t" sparse-checkout set --no-cone /images/mr-anduv-gece-ufku.png '/mr-anduv-1923/png/macos-dinamik/*.png'
T="$GECICI/t"
git -C "$T" checkout -q --detach FETCH_HEAD
D="$KOK/tasarim/duvar"
cp "$T/images/mr-anduv-gece-ufku.png" "$D/gece-ufku.png"
cp "$T/mr-anduv-1923/png/macos-dinamik/0-safak.png" "$D/gece-ufku-safak.png"
cp "$T/mr-anduv-1923/png/macos-dinamik/1-gun.png" "$D/gece-ufku-gun.png"
cp "$T/mr-anduv-1923/png/macos-dinamik/2-aksam.png" "$D/gece-ufku-aksam.png"
cp "$T/mr-anduv-1923/png/macos-dinamik/3-gece.png" "$D/gece-ufku-gece.png"
# Anahtar: kaynak dosyaların git özetleri (bekçi aynı özetleri GitHub'dan okuyup karşılaştırır)
anahtar="$(git -C "$T" ls-tree HEAD images/mr-anduv-gece-ufku.png mr-anduv-1923/png/macos-dinamik/{0-safak,1-gun,2-aksam,3-gece}.png | sha256sum | cut -d' ' -f1)"
echo "Gece Ufku eşitlendi · anahtar $anahtar"
[ -n "${1:-}" ] && echo "$anahtar" > "$1"
exit 0
