#!/bin/bash
# imza/anahtarlar/*.asc açık anahtarlarından gpgv'nin okuduğu ikili anahtarlığı yapar.
# Kullanım: anahtarlik-yap.sh <çıktı dosyası>   (anahtar yoksa çıkış 1, dosya yazılmaz)
# MRANDUVOS_ANAHTAR_DIZIN yalnız denemeler içindir (belge/imza-deneme.sh geçici anahtar kullanır).
set -euo pipefail
DIZIN="${MRANDUVOS_ANAHTAR_DIZIN:-$(cd "$(dirname "$0")" && pwd)/anahtarlar}"
CIKTI="$1"
shopt -s nullglob
liste=("$DIZIN"/*.asc)
[ ${#liste[@]} -gt 0 ] || { echo "imza: $DIZIN içinde açık anahtar yok" >&2; exit 1; }
G="$(mktemp -d)"
trap 'gpgconf --homedir "$G" --kill all >/dev/null 2>&1 || true; rm -rf "$G"' EXIT
for f in "${liste[@]}"; do
  if grep -q 'PRIVATE KEY' "$f"; then echo "imza: $f gizli anahtar içeriyor, kullanılmadı" >&2; exit 1; fi
  GNUPGHOME="$G" gpg --batch --quiet --import "$f" 2>/dev/null
done
# yalnız açık anahtarlar; her biri imza yeteneği taşımalı
GNUPGHOME="$G" gpg --batch --with-colons --list-keys | awk -F: '/^pub/{print $5}' | grep . >/dev/null || { echo "imza: anahtar okunamadı" >&2; exit 1; }
GNUPGHOME="$G" gpg --batch --export > "$CIKTI.yeni"
[ -s "$CIKTI.yeni" ] || { rm -f "$CIKTI.yeni"; exit 1; }
mv "$CIKTI.yeni" "$CIKTI"
GNUPGHOME="$G" gpg --batch --with-colons --list-keys | awk -F: '/^fpr/{print "  anahtar: " $10}' | awk '!g[$0]++' | head -n 20 >&2
