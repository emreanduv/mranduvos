#!/usr/bin/env bash
# ARM (arm64) ISO'nun UEFI sanal makinede açılış denemesi: M çipli Mac'teki UTM'in
# yaptığının aynısı (qemu-system-aarch64, virt makinesi, UEFI, virtio ekran).
# Kullanım: arm-deneme.sh <iso> <çıktı dizini> [süre sn]
# Gerekenler: qemu-system-arm, qemu-efi-aarch64, socat, imagemagick
set -euo pipefail
ISO="$(readlink -f "$1")"
CIKTI="$(mkdir -p "$2" && readlink -f "$2")"
SURE="${3:-900}"
IS="$(mktemp -d)"
trap 'pkill -f "arm-deneme-qemu" 2>/dev/null || true' EXIT

KOD="$(ls /usr/share/AAVMF/AAVMF_CODE.fd /usr/share/qemu-efi-aarch64/QEMU_EFI.fd 2>/dev/null | head -n1)"
DEG="$(ls /usr/share/AAVMF/AAVMF_VARS.fd 2>/dev/null | head -n1 || true)"
[ -n "$KOD" ] || { echo "AAVMF bulunamadı (qemu-efi-aarch64)"; exit 1; }
# pflash 64 MB olmalı
cp "$KOD" "$IS/kod.fd"; truncate -s 64M "$IS/kod.fd"
if [ -n "$DEG" ]; then cp "$DEG" "$IS/deg.fd"; else : > "$IS/deg.fd"; fi
truncate -s 64M "$IS/deg.fd"

HIZ=(-accel tcg -cpu max)
[ -w /dev/kvm ] && HIZ=(-accel kvm -cpu host)
echo "==> UEFI arm64 sanal makinede açılış (${HIZ[1]})"
qemu-system-aarch64 -name arm-deneme-qemu -M virt -m 4096 -smp 2 "${HIZ[@]}" \
  -drive if=pflash,format=raw,readonly=on,file="$IS/kod.fd" \
  -drive if=pflash,format=raw,file="$IS/deg.fd" \
  -device qemu-xhci -device usb-kbd -device usb-tablet \
  -drive file="$ISO",media=cdrom,if=none,id=cd,readonly=on -device usb-storage,drive=cd,bootindex=0 \
  -device virtio-gpu-pci -display none -monitor unix:"$IS/mon",server,nowait \
  -serial file:"$CIKTI/seri.log" \
  -netdev user,id=n0 -device virtio-net-pci,netdev=n0 > "$CIKTI/qemu.log" 2>&1 &
sleep 3
mon() { echo "$1" | socat - UNIX-CONNECT:"$IS/mon" >/dev/null 2>&1 || true; }
son=""
for t in $(seq 10 10 "$SURE"); do
  sleep 10
  pgrep -f arm-deneme-qemu >/dev/null || { echo "Sanal makine kapandı"; tail -n 20 "$CIKTI/qemu.log"; exit 1; }
  if [ $((t % 30)) -eq 0 ]; then
    mon "screendump $IS/e.ppm"
    sleep 1
    if [ -s "$IS/e.ppm" ]; then
      son="$CIKTI/$(printf %04d "$t")s.png"
      convert "$IS/e.ppm" "$son" && rm -f "$IS/e.ppm"
    fi
  fi
done
[ -n "$son" ] || { echo "Ekran görüntüsü alınamadı"; exit 1; }
# Son ekran düz tek renk olmamalı (açılış takılmışsa siyah ya da boş kalır)
oynak=$(convert "$son" -colorspace Gray -format '%[fx:standard_deviation*100]' info:)
echo "==> son ekran: $son (oynaklık $oynak)"
# KVM'siz (yalnız öykünme) masaüstünün tamamı çok yavaş çizilir: sistemin oturum açma
# noktasına gelmesi (seri konsolda giriş satırı) ve ekranın boş olmaması aranır.
grep -aq 'login:' "$CIKTI/seri.log" || { echo "Sistem oturum açma noktasına gelmedi"; tail -n 30 "$CIKTI/seri.log"; exit 1; }
awk -v o="$oynak" 'BEGIN{exit !(o>1)}' || { echo "Son ekran boş görünüyor: grafik oturum açılmadı"; exit 1; }
awk -v o="$oynak" 'BEGIN{exit !(o>3)}' && echo "Masaüstü tamamlandı." || echo "Masaüstü öykünmede henüz tam çizilmedi (KVM yok); grafik oturum açık."
echo "arm64 açılış denemesi geçti."
