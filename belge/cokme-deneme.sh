#!/bin/bash
# Sorun raporunun çökme bölümünü gerçek çökmelerle dener (CI, geçici Ubuntu makinesi). Gerçek bilgisayarda çalıştırma: paket kurar.
set -euo pipefail
[ "${GITHUB_ACTIONS:-}" = true ] || { echo "Yalnız CI'da çalışır" >&2; exit 2; }
KOK="$(cd "$(dirname "$0")/.." && pwd)"; K="$KOK/paketler/mranduvos-karsilama"
sudo apt-get update -qq; sudo apt-get install -y -qq systemd-coredump gcc xdg-user-dirs >/dev/null
sudo install -Dm644 "$K/etc/systemd/coredump.conf.d/50-mranduvos.conf" /etc/systemd/coredump.conf.d/50-mranduvos.conf
sudo sysctl -q -p /usr/lib/sysctl.d/50-coredump.conf; cat /proc/sys/kernel/core_pattern
G="$(mktemp -d)"; cd "$G"
printf '#include <stdlib.h>\nvoid derle(void){abort();}\n' > s.c
printf 'void derle(void);int main(void){derle();return 0;}\n' > a.c
printf 'int main(void){volatile int*p=0;return *p;}\n' > b.c
gcc -g -shared -fPIC s.c -o libvulkan_radeon.so
gcc -g a.c -o surucude-coken -L. -lvulkan_radeon -Wl,-rpath,"$G"; gcc -g b.c -o kendisi-coken
ulimit -c unlimited
./surucude-coken gizli-parametre || true
./kendisi-coken || true
for _ in $(seq 30); do [ "$(sudo coredumpctl list --no-pager 2>/dev/null | grep -c coken)" -ge 2 ] && break; sleep 1; done
sudo bash "$K/usr/lib/mranduvos/sorun-raporu" | tee rapor.txt >/dev/null
sed -n '/===== cokme kayitlari/,/===== \/var/p' rapor.txt
hata=0
bak(){ if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; hata=1; fi; }
bak "sürücüde çöken işaretlendi" "grep -A3 'surucude-coken\$' rapor.txt | grep -q 'SURUCUSUNDE COKTU: libvulkan_radeon.so'"
bak "kendi kodunda çöken işaretlenmedi" "grep -q 'kendisi-coken\$' rapor.txt && ! grep -A3 'kendisi-coken\$' rapor.txt | grep -q SURUCUSUNDE"
bak "komut satırı rapora girmedi" "! grep -q gizli-parametre rapor.txt"
bak "bellek dökümü diskte kalmadı" "[ -z \"\$(sudo find /var/lib/systemd/coredump -type f 2>/dev/null)\" ]"
exit $hata
