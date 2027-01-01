#!/bin/bash
# Sistem kimliği denemesi: gerçek "kimlik" ve tema postrm'i, geçici bir kökte. root gerekmez.
set -uo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"; KIMLIK="$KOK/paketler/mranduvos-tema/usr/lib/mranduvos/kimlik"; POSTRM="$KOK/paketler/mranduvos-tema/DEBIAN/postrm"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT; hata=0
bak() { if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; hata=1; fi; }
kok() {  # kok <ID> <satıcı bağı>
  export MRANDUVOS_KOK="$T/$1-$2"; mkdir -p "$MRANDUVOS_KOK"/{usr/lib,usr/share/mranduvos,etc/dpkg/origins}
  echo 2099.01.01-1 > "$MRANDUVOS_KOK/usr/share/mranduvos/surum"; printf 'ID=%s\nVERSION_ID="eski"\n' "$1" > "$MRANDUVOS_KOK/usr/lib/os-release"
  echo "eski giriş" > "$MRANDUVOS_KOK/etc/issue"; for d in debian baska mranduvos; do echo "Vendor: $d" > "$MRANDUVOS_KOK/etc/dpkg/origins/$d"; done
  ln -s "$2" "$MRANDUVOS_KOK/etc/dpkg/origins/default"
}
bag() { readlink "$MRANDUVOS_KOK/etc/dpkg/origins/default"; }
# eval ile çağrılıyor
# shellcheck disable=SC2329,SC2317
gecerli() { [ -e "$MRANDUVOS_KOK/etc/dpkg/origins/default" ]; }

kok mranduvos debian; sh "$KIMLIK" yenile
bak "MrAnduvOS'ta sürüm ve satıcı yenilendi" 'grep -q "^VERSION_ID=\"2099.01.01-1\"" "$MRANDUVOS_KOK/usr/lib/os-release" && [ "$(bag)" = mranduvos ] && grep -q 2099 "$MRANDUVOS_KOK/etc/issue"'
sh "$POSTRM" upgrade 2098.01.01-1; rm "$MRANDUVOS_KOK/etc/dpkg/origins/mranduvos"
bak "satıcı dosyası olmayan eski sürüme dönülünce bağ Debian'da, boşa düşmüyor" '[ "$(bag)" = debian ] && gecerli'
kok mranduvos mranduvos; sh "$POSTRM" upgrade 2099.01.02-1; sh "$KIMLIK" yenile
bak "olağan güncellemede satıcı yeniden MrAnduvOS" '[ "$(bag)" = mranduvos ] && gecerli'
kok mranduvos baska; sh "$KIMLIK" yenile; sh "$POSTRM" upgrade 2099.01.02-1
bak "kişinin seçtiği satıcı ezilmedi" '[ "$(bag)" = baska ]'
kok debian debian; sh "$KIMLIK" yenile
bak "düz Debian'ın kimliğine dokunulmadı" 'grep -qx ID=debian "$MRANDUVOS_KOK/usr/lib/os-release" && [ "$(bag)" = debian ] && [ "$(cat "$MRANDUVOS_KOK/etc/issue")" = "eski giriş" ]'
[ $hata = 0 ] && echo "SONUÇ: temiz" || echo "SONUÇ: KUSUR"
exit $hata
