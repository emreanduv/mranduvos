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
birim='[Service]\nType=oneshot\nExecStart=/bin/false\n'
# paketli-coken ve deneme-duran gerçek bir .deb'den gelir; /usr/bin'e elle konan program ve servis adsız kalmalı
gcc -g b.c -o kendisi-coken; mkdir -p p/DEBIAN p/usr/bin p/usr/lib/systemd/system
printf 'Package: deneme-paketi\nVersion: 1\nArchitecture: amd64\nMaintainer: d <d@d>\nDescription: d\n' > p/DEBIAN/control
# shellcheck disable=SC2059
printf "$birim" | tee p/usr/lib/systemd/system/deneme-duran.service | sudo tee /etc/systemd/system/kisisel-servis.service /usr/lib/systemd/system/kisisel-elle.service >/dev/null
cp p/usr/lib/systemd/system/deneme-duran.service p/usr/lib/systemd/system/deneme-kalip@.service; install -m755 kendisi-coken p/usr/bin/paketli-coken; dpkg-deb --root-owner-group -b p p.deb >/dev/null; sudo dpkg -i p.deb >/dev/null
sudo install -m755 kendisi-coken /usr/bin/kisisel-yedek; sudo install -Dm755 kendisi-coken /opt/kisisel-proje/kisisel-arac
sudo systemctl daemon-reload; sudo systemctl start kisisel-elle.service || true; sudo systemctl start deneme-duran.service || true; sudo systemctl start deneme-kalip@kisisel.service || true; sudo systemctl start kisisel-servis.service || true
gcc -g -shared -fPIC s.c -o libvulkan_radeon.so
gcc -g a.c -o surucude-coken -L. -lvulkan_radeon -Wl,-rpath,"$G"
ulimit -c unlimited
/usr/bin/paketli-coken || true; /usr/bin/paketli-coken || true
./surucude-coken gizli-parametre || true
./kendisi-coken || true
/usr/bin/kisisel-yedek || true; /opt/kisisel-proje/kisisel-arac || true
for _ in $(seq 30); do [ "$(sudo coredumpctl list --no-pager 2>/dev/null | grep -cE "coken|kisisel")" -ge 6 ] && break; sleep 1; done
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
bak "özet: kalıptan açılan servis, kişisel parçası olmadan" "grep -qx '$G servis deneme-kalip.service 1' $O"
bak "özet: kişinin programı ve servisi adsız" "grep -qx '$G program diger 4' $O && grep -qx '$G servis diger 2' $O && ! grep -qE 'surucude|kendisi|kisisel' $O"
bak "özet yalnız dört alan, herkes okuyabiliyor" "! grep -v '^#' $O | grep -qvE '^[0-9-]{10} (program|servis|cekirdek|kapanma) [A-Za-z0-9._+-]+ [0-9]+\$' && [ \"\$(stat -c %a $O)\" = 644 ]"
bak "özet Sorun raporunda" "grep -q 'program paketli-coken 2' rapor.txt"
# Zamanı bozuk bir çökme kaydı: özet yine yazılır, kayıt günlüğe düştüğü günle sayılır
printf 'MESSAGE_ID=fc2e22bc6ee647b6b90729ab34a250b1\nMESSAGE=bozuk\nCOREDUMP_TIMESTAMP=bozuk\nCOREDUMP_EXE=/home/kisisel/x\n' | logger --journald
sleep 1; bak "bozuk kayıt özeti durdurmuyor" "sudo /usr/lib/mranduvos/cokme-ozeti && grep -qx '$G program diger 5' $O && grep -qx '$G program paketli-coken 2' $O"
# Çok sayıda farklı program yolu: dpkg'ye tek tek sorulunca 3.000 yol 2 dk 42 sn sürüyordu
for i in $(seq 1500); do printf 'MESSAGE_ID=fc2e22bc6ee647b6b90729ab34a250b1\nMESSAGE=cok\nCOREDUMP_EXE=/opt/cok/p%s\n' "$i" | logger --journald; done
sleep 2; bas=$SECONDS; sudo /usr/lib/mranduvos/cokme-ozeti; sure=$((SECONDS - bas))
bak "1.500 farklı yol: özet $sure saniyede, hepsi adsız" "[ $sure -le 30 ] && grep -qx '$G program diger 1505' $O && grep -qx '$G program paketli-coken 2' $O"
exit $hata
