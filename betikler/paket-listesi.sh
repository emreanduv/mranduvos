#!/bin/bash
# Bir sistemdeki paketlerin listesi: paket, sürüm, mimari, kaynak paket, kaynak sürüm, kaynak kodunun adresi (sekmeyle ayrık).
#   paket-listesi.sh <kök dizin> <sürüm> <masaüstü> <mimari>
# derle.sh ISO'nun yanına koyar. Kaynak adresi paketin geldiği depoya göre verilir; Debian'ın eski sürümleri de
# snapshot.debian.org'da durur, yani liste ISO eskidikten sonra da işe yarar.
set -euo pipefail
KOK_DIZIN="$1"
DB="$KOK_DIZIN/var/lib/dpkg"
[ -s "$DB/status" ] || { echo "paket veritabanı yok: $DB" >&2; exit 1; }
{
  echo "# MrAnduvOS $2 ($3, $4): ISO'daki paketler ve kaynak kodları"
  printf '# paket\tsürüm\tmimari\tkaynak paket\tkaynak sürüm\tkaynak kodu\n'
  dpkg-query --admindir="$DB" -W \
    -f='${db:Status-Abbrev}\t${Package}\t${Version}\t${Architecture}\t${source:Package}\t${source:Version}\t${Maintainer}\n' |
    awk -F'\t' -v OFS='\t' '
      $1 !~ /^ii/ { next }
      {
        ilk = substr($5, 1, 1); if ($5 ~ /^lib./) ilk = substr($5, 1, 4)
        if ($2 ~ /^mranduvos-/)                       adres = "https://github.com/emreanduv/mranduvos"
        else if ($2 ~ /^pardus-/ || $3 ~ /pardus/ || $7 ~ /[Pp]ardus/) adres = "http://depo.pardus.org.tr/pardus/pool/" ($5 == "smartdns-rs" ? "non-free" : "main") "/" ilk "/" $5 "/"
        else if ($3 ~ /mint/ || $2 == "app-install-data" || $7 ~ /[Ll]inux ?[Mm]int|[Cc]lement [Ll]efebvre/) adres = "http://packages.linuxmint.com/pool/" ($5 ~ /^(python-defer|app-install-data)/ ? "upstream" : "main") "/" ilk "/" $5 "/"
        # İmzalı çekirdeğin kaynağı linux paketidir; "linux-signed" yalnız imzayı taşır
        else { if ($5 ~ /^linux-signed-/) { $5 = "linux"; $6 = $3 }
               v = $6; gsub(/\+/, "%2B", v); gsub(/~/, "%7E", v); gsub(/:/, "%3A", v); s = $5; gsub(/\+/, "%2B", s); adres = "https://snapshot.debian.org/package/" s "/" v "/" }
        print $2, $3, $4, $5, $6, adres
      }' | LC_ALL=C sort
} > "${TMPDIR:-/tmp}/paket-listesi.$$"
trap 'rm -f "${TMPDIR:-/tmp}/paket-listesi.$$"' EXIT
SAYI="$(grep -vc '^#' "${TMPDIR:-/tmp}/paket-listesi.$$" || true)"
[ "$SAYI" -ge "${MRANDUVOS_EN_AZ_PAKET:-500}" ] || { echo "listede yalnız $SAYI paket var; ISO'nun listesi eksik" >&2; exit 1; }
cat "${TMPDIR:-/tmp}/paket-listesi.$$"
