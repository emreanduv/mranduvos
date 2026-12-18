#!/bin/sh
# Daha önce kurulmuş bir MrAnduvOS'a otomatik güncelleyiciyi bir kez getirir.
# Kullanım: wget -qO- https://github.com/emreanduv/mranduvos/releases/latest/download/kur.sh | sudo sh
# Bundan sonra her şey (görünüm, karşılama, düzeltmeler) günde bir kendiliğinden güncellenir.
set -e
[ "$(id -u)" -eq 0 ] || { echo "sudo ile çalıştır"; exit 1; }
ADRES="https://github.com/emreanduv/mranduvos/releases/latest/download"
GECICI="$(mktemp -d)"
trap 'rm -rf "$GECICI"' EXIT
cd "$GECICI"
for f in SHA256SUMS mranduvos-tema.deb mranduvos-karsilama.deb; do
  wget -q -O "$f" "$ADRES/$f"
done
sha256sum -c SHA256SUMS
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq || true
apt-get install -y ./mranduvos-tema.deb ./mranduvos-karsilama.deb
echo
echo "Tamam. MrAnduvOS bundan sonra kendini günde bir kez günceller."
echo "Windows tuşu ve diğer yeni ayarlar bir sonraki oturum açışında gelir (çıkış yapıp tekrar gir)."
