#!/bin/bash
# Yayın dosyalarını imzalar: imzala.sh <dosya>...  →  her dosyanın yanına <dosya>.sig (ayrık OpenPGP imzası)
# Gizli anahtar yalnız MRANDUVOS_IMZA_ANAHTARI ortam değişkeninden gelir (GitHub gizli değişkeni; parolası
# varsa MRANDUVOS_IMZA_PAROLA). Değişken yoksa hiçbir şey yazılmaz, çıkış 3 (main'de yayın bunu hata sayar).
# Anahtar, depodaki açık anahtarlardan (imza/anahtarlar) biri değilse imzalamaz: bilgisayarlar onu tanımaz.
# Her imza, bilgisayarların kullandığı gpgv ve aynı anahtarlıkla hemen doğrulanır.
set -euo pipefail
KOK="$(cd "$(dirname "$0")" && pwd)"
[ $# -gt 0 ] || { echo "kullanım: imzala.sh <dosya>..." >&2; exit 2; }
if [ -z "${MRANDUVOS_IMZA_ANAHTARI:-}" ]; then
  echo "::warning::İmza anahtarı (MRANDUVOS_IMZA_ANAHTARI) yok; dosyalar imzalanmadı."
  exit 3
fi
G="$(mktemp -d)"
trap 'gpgconf --homedir "$G" --kill all >/dev/null 2>&1 || true; rm -rf "$G"' EXIT
chmod 700 "$G"
export GNUPGHOME="$G/ev"; mkdir -m 700 "$GNUPGHOME"
printf '%s\n' "$MRANDUVOS_IMZA_ANAHTARI" | gpg --batch --quiet --import >/dev/null 2>&1 \
  || { echo "::error::İmza anahtarı okunamadı (gizli değişkenin içeriği eksik ya da bozuk)."; exit 1; }
FPR="$(gpg --batch --with-colons --list-secret-keys | awk -F: '/^fpr/{print $10; exit}')"
[ -n "$FPR" ] || { echo "::error::Gizli değişkende gizli anahtar yok."; exit 1; }
"$KOK/anahtarlik-yap.sh" "$G/anahtarlik.gpg" 2>/dev/null \
  || { echo "::error::imza/anahtarlar boş: bilgisayarların tanıyacağı açık anahtar yok."; exit 1; }
if ! gpg --batch --with-colons --show-keys "$G/anahtarlik.gpg" 2>/dev/null | awk -F: '/^fpr/{print $10}' | grep -x "$FPR" >/dev/null; then
  echo "::error::İmza anahtarı ($FPR) imza/anahtarlar içinde yok; bilgisayarlar bu imzayı tanımaz."
  exit 1
fi
echo "İmza anahtarı: $FPR"
for f in "$@"; do
  gpg --batch --yes --quiet --pinentry-mode loopback --passphrase "${MRANDUVOS_IMZA_PAROLA:-}" \
    --local-user "$FPR" --detach-sign -o "$f.sig" "$f"
  mkdir -p "$G/dogrula" && chmod 700 "$G/dogrula"
  GNUPGHOME="$G/dogrula" gpgv --keyring "$G/anahtarlik.gpg" "$f.sig" "$f" >/dev/null 2>&1 \
    || { echo "::error::$f imzası doğrulanamadı."; rm -f "$f.sig"; exit 1; }
  echo "  imzalandı: $(basename "$f").sig"
done
