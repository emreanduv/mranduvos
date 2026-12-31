#!/bin/bash
# MrAnduvOS ISO derleyici.
# Debian 13 (trixie) üzerinde root olarak çalışır: sudo ./derle.sh
# GitHub Actions bunu debian:trixie kapsayıcısında (--privileged) çalıştırır.
set -euo pipefail

KOK="$(cd "$(dirname "$0")" && pwd)"
SURUM="${MRANDUVOS_SURUM:-$(date -u +%Y.%m.%d)}"
# Masaüstü sürümü: xfce (varsayılan, eski bilgisayar dostu) ya da cinnamon
MASAUSTU="${MRANDUVOS_MASAUSTU:-xfce}"
[ -f "$KOK/masaustu/$MASAUSTU.list.chroot" ] || { echo "bilinmeyen masaüstü: $MASAUSTU"; exit 1; }
# Mimari: amd64 (varsayılan) ya da arm64 (M çipli Mac'te UTM, ARM kartlar; yol haritası 7)
MIMARI="${MRANDUVOS_MIMARI:-amd64}"
case "$MIMARI" in amd64|arm64) ;; *) echo "bilinmeyen mimari: $MIMARI"; exit 1 ;; esac
CALISMA="${MRANDUVOS_CALISMA:-$KOK/_derleme}"
CIKTI="${MRANDUVOS_CIKTI:-$KOK/_cikti}"

[ "$(id -u)" -eq 0 ] || { echo "root olarak çalıştır: sudo $0"; exit 1; }

echo "==> Araçlar"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
if [ "$MIMARI" = arm64 ]; then
  ONYUKLEYICI_ARAC="grub-efi-arm64-bin"
  ONYUKLEYICILER="grub-efi"
else
  ONYUKLEYICI_ARAC="grub-efi-amd64-bin grub-pc-bin syslinux-common isolinux"
  ONYUKLEYICILER="grub-efi,syslinux"
fi
# shellcheck disable=SC2086
apt-get install -y -qq live-build debootstrap squashfs-tools xorriso \
  $ONYUKLEYICI_ARAC mtools dosfstools \
  curl gnupg ca-certificates binutils xz-utils >/dev/null

echo "==> Kendi paketlerimiz"
"$KOK/paketler/paketle.sh" "$KOK/_paketler" "$SURUM"

rm -rf "$CALISMA"; mkdir -p "$CALISMA" "$CIKTI"
cp -a "$KOK/config" "$CALISMA/config"
cp "$KOK/masaustu/$MASAUSTU.list.chroot" "$CALISMA/config/package-lists/masaustu.list.chroot"
mkdir -p "$CALISMA/config/packages.chroot"
cp "$KOK"/_paketler/*.deb "$CALISMA/config/packages.chroot/"

echo "==> Anthropic (Claude Desktop) imza anahtarı"
# Uygulamanın kendisi ISO'ya girmez; yalnız resmi depo kaydı ve anahtarı.
ANAHTAR_DIZIN="$CALISMA/config/includes.chroot/usr/share/keyrings"
mkdir -p "$ANAHTAR_DIZIN"
curl -fsSLo "$ANAHTAR_DIZIN/claude-desktop-archive-keyring.asc" \
  https://downloads.claude.ai/claude-desktop/key.asc
PARMAK="$(gpg --show-keys --with-colons "$ANAHTAR_DIZIN/claude-desktop-archive-keyring.asc" | awk -F: '/^fpr/{print $10; exit}')"
if [ "$PARMAK" != "31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE" ]; then
  echo "Anthropic anahtarının parmak izi tutmadı: $PARMAK"; exit 1
fi

echo "==> Google Chrome depo anahtarı (uygulama ilk açılışta resmi depodan kurulur)"
curl -fsSLo "$ANAHTAR_DIZIN/google-chrome.asc" https://dl.google.com/linux/linux_signing_key.pub
gpg --show-keys --with-colons "$ANAHTAR_DIZIN/google-chrome.asc" | grep -q 'EB4C1BFD4F042F6DDDCCEC917721F63BD38B4796' || {
  echo "Google anahtarının parmak izi tutmadı"; exit 1; }

echo "==> Pardus (yerli) depo anahtarı"
PHAVUZ="http://depo.pardus.org.tr/pardus/pool/main/p/pardus-archive-keyring/"
PDEB="$(curl -fsSL "$PHAVUZ" | grep -o 'pardus-archive-keyring_[^"]*_all\.deb' | sort -uV | tail -n1)"
PGECICI="$(mktemp -d)"
curl -fsSLo "$PGECICI/k.deb" "$PHAVUZ$PDEB"
dpkg-deb -x "$PGECICI/k.deb" "$PGECICI/x"
cp "$PGECICI/x/usr/share/keyrings/pardus-archive-keyring.gpg" "$ANAHTAR_DIZIN/pardus-archive-keyring.gpg"
rm -rf "$PGECICI"

echo "==> Linux Mint (LMDE) depo anahtarı"
# linuxmint-keyring paketini havuzdan alır, içindeki anahtarı chroot'a koyar.
HAVUZ="http://packages.linuxmint.com/pool/main/l/linuxmint-keyring/"
DEB_ADI="$(curl -fsSL "$HAVUZ" | grep -o 'linuxmint-keyring_[^"]*_all\.deb' | sort -uV | tail -n1)"
GECICI="$(mktemp -d)"
curl -fsSLo "$GECICI/k.deb" "$HAVUZ$DEB_ADI"
dpkg-deb -x "$GECICI/k.deb" "$GECICI/x"
mkdir -p "$CALISMA/config/includes.chroot/usr/share/keyrings"
find "$GECICI/x" -name '*.gpg' -path '*keyrings*' -exec cp {} \
  "$CALISMA/config/includes.chroot/usr/share/keyrings/linuxmint-keyring.gpg" \; -quit
rm -rf "$GECICI"
test -s "$CALISMA/config/includes.chroot/usr/share/keyrings/linuxmint-keyring.gpg"

cd "$CALISMA"
echo "==> live-build ayarları (sürüm $SURUM, $MASAUSTU, $MIMARI)"
lb config \
  --architecture "$MIMARI" \
  --distribution trixie \
  --archive-areas "main contrib non-free non-free-firmware" \
  --mirror-bootstrap http://deb.debian.org/debian/ \
  --mirror-binary http://deb.debian.org/debian/ \
  --security true --updates true \
  --debian-installer none \
  --binary-images iso-hybrid \
  --bootloaders "$ONYUKLEYICILER" \
  --firmware-chroot false --firmware-binary false \
  --linux-flavours "$MIMARI" \
  --chroot-squashfs-compression-type xz \
  --iso-application "MrAnduvOS" \
  --iso-publisher "Mr. Anduv!" \
  --iso-volume "MRANDUVOS" \
  --bootappend-live "boot=live components quiet splash iommu=pt locales=tr_TR.UTF-8 keyboard-layouts=tr timezone=Europe/Istanbul username=anduv user-fullname=MrAnduvOS hostname=mranduvos"

# Açılış menüsü görselleri: live-build'in kendi şablonları + bizim açılış görselimiz
rm -rf config/bootloaders
cp -a /usr/share/live/build/bootloaders config/bootloaders
find config/bootloaders -name 'splash.svg' -delete
for d in grub-pc grub-efi; do
  [ -d "config/bootloaders/$d" ] && cp "$KOK/tasarim/png/acilis-menusu.png" "config/bootloaders/$d/splash.png"
done
for d in isolinux syslinux_common syslinux; do
  [ -d "config/bootloaders/$d" ] && cp "$KOK/tasarim/png/acilis-menusu-640.png" "config/bootloaders/$d/splash.png"
done

echo "==> ISO derleniyor (20-40 dk)"
lb build 2>&1 | tee "$CIKTI/derleme-$MASAUSTU.log"

ISO="$(ls -1 ./*.iso | head -n1)"
HEDEF="$CIKTI/MrAnduvOS-$SURUM-$MASAUSTU-$MIMARI.iso"
mv "$ISO" "$HEDEF"
echo "==> Önyükleyici havuzu (internetsiz kurulum)"
grep -E "Önyükleyici havuzu:|onyukleyici$" "$CIKTI/derleme-$MASAUSTU.log" | tail -n 2 || true

echo "==> Paket ve kaynak kod listesi"
# GPL: ISO'daki her paketin sürümü ve kaynağının adresi ISO'nun yanında yayımlanır
"$KOK/betikler/paket-listesi.sh" "$CALISMA/chroot" "$SURUM" "$MASAUSTU" "$MIMARI" > "${HEDEF%.iso}.paketler.tsv"
echo "  $(grep -vc '^#' "${HEDEF%.iso}.paketler.tsv") paket"
( cd "$CIKTI" && sha256sum "$(basename "$HEDEF")" > "$(basename "$HEDEF").sha256" )
ls -lh "$CIKTI"
echo "ISO boyutu: $(( $(stat -c %s "$HEDEF") / 1048576 )) MB (sınır 2048 MB)"
BOYUT=$(stat -c %s "$HEDEF")
if [ "$BOYUT" -ge 2147483648 ]; then
  # GitHub Release dosya sınırı 2 GiB
  echo "UYARI: ISO 2 GB'ı geçti; GitHub Release sınırı. Paket listesini incele."; exit 2
fi
echo "Tamam: $HEDEF"
