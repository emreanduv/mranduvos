#!/bin/bash
# MrAnduvOS ISO'su Ventoy'lu bir USB'den açılıyor mu? Sanal bir Ventoy belleği kurar,
# ISO'yu dosya olarak içine kopyalar, UEFI sanal makinede açar, ekran görüntüleri alır.
# Kullanım (root): belge/ventoy-deneme.sh <iso> <çıktı dizini> [saniye]
# Gerekenler: qemu-system-x86, ovmf, socat, exfatprogs, imagemagick, curl, git
set -euo pipefail
ISO="$(readlink -f "$1")"
CIKTI="$(mkdir -p "$2" && readlink -f "$2")"
SURE="${3:-600}"
IS="$(mktemp -d)"
trap 'umount "$IS/mnt" 2>/dev/null || true; [ -n "${DEV:-}" ] && losetup -d "$DEV" 2>/dev/null || true; pkill -f "ventoy-deneme-qemu" 2>/dev/null || true' EXIT

V="$(git ls-remote --tags https://github.com/ventoy/Ventoy | grep -o 'refs/tags/v1\.[0-9.]*$' | sed 's#refs/tags/v##' | sort -V | tail -1)"
echo "==> Ventoy $V"
curl -fsSL -o "$IS/v.tgz" "https://github.com/ventoy/Ventoy/releases/download/v$V/ventoy-$V-linux.tar.gz"
tar xzf "$IS/v.tgz" -C "$IS"

echo "==> 8 GB sanal USB, Ventoy (GPT, UEFI)"
truncate -s 8G "$IS/usb.img"
DEV="$(losetup -fP --show "$IS/usb.img")"
( cd "$IS/ventoy-$V" && printf "y\ny\ny\n" | sh ./Ventoy2Disk.sh -I -g "$DEV" ) > "$CIKTI/ventoy-kurulum.log" 2>&1 || { tail -n 20 "$CIKTI/ventoy-kurulum.log"; exit 1; }
partprobe "$DEV" 2>/dev/null || true
sleep 2
mkdir -p "$IS/mnt"
mount "${DEV}p1" "$IS/mnt" 2>/dev/null || mount.exfat-fuse "${DEV}p1" "$IS/mnt"
echo "==> ISO dosya olarak belleğe kopyalanıyor"
cp "$ISO" "$IS/mnt/"
sync
umount "$IS/mnt"
losetup -d "$DEV"; DEV=""

echo "==> UEFI sanal makinede Ventoy'dan açılış"
OVMF_CODE="$(ls /usr/share/OVMF/OVMF_CODE_4M.fd /usr/share/OVMF/OVMF_CODE.fd 2>/dev/null | head -n1 || true)"
OVMF_VARS="$(ls /usr/share/OVMF/OVMF_VARS_4M.fd /usr/share/OVMF/OVMF_VARS.fd 2>/dev/null | head -n1 || true)"
cp "$OVMF_VARS" "$IS/vars.fd"
HIZ=(-cpu max)
[ -w /dev/kvm ] && HIZ=(-enable-kvm -cpu host)
qemu-system-x86_64 -name ventoy-deneme-qemu -m 4096 -smp 2 "${HIZ[@]}" \
  -drive if=pflash,format=raw,readonly=on,file="$OVMF_CODE" \
  -drive if=pflash,format=raw,file="$IS/vars.fd" \
  -drive file="$IS/usb.img",format=raw,if=none,id=usb -device qemu-xhci -device usb-storage,drive=usb,bootindex=0 \
  -vga virtio -display none -monitor unix:"$IS/mon",server,nowait \
  -netdev user,id=n0 -device virtio-net,netdev=n0 > "$CIKTI/qemu.log" 2>&1 &
sleep 3
mon() { echo "$1" | socat - UNIX-CONNECT:"$IS/mon" >/dev/null 2>&1 || true; }
an=0
for t in $(seq 5 5 "$SURE"); do
  sleep 5
  # Ventoy menüsü: ISO'yu seç, ardından "Boot in normal mode"
  case $t in 25|35|45) mon "sendkey ret";; esac
  if [ $((t % 15)) -eq 0 ]; then
    an=$((an + 1))
    mon "screendump $IS/e.ppm"
    sleep 1
    [ -s "$IS/e.ppm" ] && convert "$IS/e.ppm" "$CIKTI/$(printf %03d "$t")s.png" && rm -f "$IS/e.ppm"
  fi
done
echo "==> $an ekran görüntüsü: $CIKTI"
