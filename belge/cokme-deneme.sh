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
printf '[Service]\nType=oneshot\nExecStart=/bin/false\n' | sudo tee /usr/lib/systemd/system/deneme-duran.service /etc/systemd/system/kisisel-servis.service >/dev/null
sudo systemctl daemon-reload; sudo systemctl start deneme-duran.service || true; sudo systemctl start kisisel-servis.service || true
gcc -g -shared -fPIC s.c -o libvulkan_radeon.so
gcc -g a.c -o surucude-coken -L. -lvulkan_radeon -Wl,-rpath,"$G"; gcc -g b.c -o kendisi-coken
sudo install -m755 kendisi-coken /usr/bin/paketli-coken
ulimit -c unlimited
/usr/bin/paketli-coken || true; /usr/bin/paketli-coken || true
./surucude-coken gizli-parametre || true
./kendisi-coken || true
for _ in $(seq 30); do [ "$(sudo coredumpctl list --no-pager 2>/dev/null | grep -c coken)" -ge 4 ] && break; sleep 1; done
sudo install -Dm755 "$K/usr/lib/mranduvos/cokme-ozeti" /usr/lib/mranduvos/cokme-ozeti
sudo bash "$K/usr/lib/mranduvos/sorun-raporu" | tee rapor.txt >/dev/null
sed -n '/===== cokme kayitlari/,/===== \/var/p' rapor.txt
hata=0
bak(){ if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; hata=1; fi; }
bak "sürücüde çöken işaretlendi" "grep -A3 'surucude-coken\$' rapor.txt | grep -q 'SURUCUSUNDE COKTU: libvulkan_radeon.so'"
bak "kendi kodunda çöken işaretlenmedi" "grep -q 'kendisi-coken\$' rapor.txt && ! grep -A3 'kendisi-coken\$' rapor.txt | grep -q SURUCUSUNDE"
bak "komut satırı rapora girmedi" "! grep -q gizli-parametre rapor.txt"
bak "bellek dökümü diskte kalmadı" "[ -z \"\$(sudo find /var/lib/systemd/coredump -type f 2>/dev/null)\" ]"
O=/var/lib/mranduvos/cokme-ozeti; echo "--- özet"; cat $O; G="$(date +%F)"
bak "özet: paketli program ve sayısı" "grep -qx '$G program paketli-coken 2' $O"
bak "özet: hatayla duran servis" "grep -qx '$G servis deneme-duran.service 1' $O"
bak "özet: kişinin programı ve servisi adsız" "grep -qx '$G program diger 2' $O && grep -qx '$G servis diger 1' $O && ! grep -qE 'surucude|kendisi|kisisel' $O"
bak "özet yalnız dört alan, herkes okuyabiliyor" "! grep -v '^#' $O | grep -qvE '^[0-9-]{10} (program|servis|cekirdek|kapanma) [A-Za-z0-9._+-]+ [0-9]+\$' && [ \"\$(stat -c %a $O)\" = 644 ]"
bak "özet Sorun raporunda" "grep -q 'program paketli-coken 2' rapor.txt"
exit $hata
