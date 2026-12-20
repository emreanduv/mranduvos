#!/bin/sh
# Oyun paketini temiz bir Debian 13'te, MrAnduvOS'un depo ayarlarıyla (aynı kancalar) baştan sona dener.
# CI'da debian:trixie kapsayıcısında root olarak çalışır: sh belge/oyun-paketi-deneme.sh
set -eu
KOK="$(cd "$(dirname "$0")/.." && pwd)"
export DEBIAN_FRONTEND=noninteractive
cat > /etc/apt/sources.list <<L
deb http://deb.debian.org/debian trixie main contrib non-free non-free-firmware
deb http://deb.debian.org/debian trixie-updates main contrib non-free non-free-firmware
deb http://security.debian.org/debian-security trixie-security main contrib non-free non-free-firmware
L
rm -f /etc/apt/sources.list.d/debian.sources
apt-get update -qq
apt-get install -y -qq curl gnupg ca-certificates binutils xz-utils flatpak \
  mesa-vulkan-drivers libgl1-mesa-dri libglx-mesa0 >/dev/null
A=/usr/share/keyrings; mkdir -p $A
curl -fsSLo $A/claude-desktop-archive-keyring.asc https://downloads.claude.ai/claude-desktop/key.asc
curl -fsSLo $A/google-chrome.asc https://dl.google.com/linux/linux_signing_key.pub
for havuz in "http://depo.pardus.org.tr/pardus/pool/main/p/pardus-archive-keyring/ pardus-archive-keyring" \
             "http://packages.linuxmint.com/pool/main/l/linuxmint-keyring/ linuxmint-keyring"; do
  set -- $havuz
  deb="$(curl -fsSL "$1" | grep -o "$2_[^\"]*_all\.deb" | sort -uV | tail -n1)"
  g="$(mktemp -d)"; curl -fsSLo "$g/k.deb" "$1$deb"; dpkg-deb -x "$g/k.deb" "$g/x"
  find "$g/x" -name '*.gpg' -path '*keyrings*' -exec cp {} "$A/$2.gpg" \; -quit
done
# Flathub anahtar onarıcısı MrAnduvOS paketinden gelir
mkdir -p /usr/lib/mranduvos /usr/share/mranduvos
cp "$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/flathub-hazirla" /usr/lib/mranduvos/
cp "$KOK/paketler/mranduvos-karsilama/usr/share/mranduvos/flathub.gpg" /usr/share/mranduvos/
for k in 0100-mint-depo 0150-pardus-yerli 0200-claude-depo 0250-google-depo 0300-flathub; do
  echo "==> kanca $k"; sh "$KOK/config/hooks/live/$k.hook.chroot" >/tmp/kanca-$k.log 2>&1 || { tail -20 /tmp/kanca-$k.log; exit 1; }
done
echo "==> Flathub anahtarı kaybolmuş kurulum (Dell, 20 Aralık 2026) canlandırılıyor"
rm -f /var/lib/flatpak/repo/flathub.trustedkeys.gpg
echo "==> OYUN PAKETİ"
OYUN_PAKETI_DENEME=1 sh "$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/oyun-paketi"
echo "==> Oyun paketi denemesi geçti"
