#!/bin/bash
# Günlük güncelleme hiç kapanmayan bilgisayarda da ertesi gün çalışıyor mu? (Dell, 21-26 Aralık 2026: zamanlayıcı "elapsed" kalmıştı)
# Gerçek birim dosyaları ve postinst'teki `zamanla` denenir; güncelleme betiklerinin yerine yalnız saat yazan taklitleri konur.
# CI'ın geçici makinesi içindir: saati ileri alır. Gerçek bilgisayarda çalıştırma.
set -euo pipefail
[ "${GITHUB_ACTIONS:-}" = true ] || { echo "Yalnız CI'da çalışır" >&2; exit 2; }
KOK="$(cd "$(dirname "$0")/.." && pwd)"; K="$KOK/paketler/mranduvos-karsilama"; B=/etc/systemd/system
SAAT="$(date +%s)"; BASLA=$SECONDS
geri(){ sudo date -s "@$((SAAT + SECONDS - BASLA))" >/dev/null; sudo systemctl stop mranduvos-guncelle.timer mranduvos-oyun-guncelle.timer 2>/dev/null || true; }
trap geri EXIT
hata=0
bak(){ if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; hata=1; fi; }
alt(){ systemctl show -p SubState --value "$1"; }
kez(){ sudo sh -c "cat /run/deneme-$1 2>/dev/null | wc -l"; }
bekle(){ for _ in $(seq 60); do [ "$(kez "$1")" -ge "$2" ] && return 0; sleep 1; done; return 1; }

sudo timedatectl set-ntp false 2>/dev/null || true
sudo systemctl stop chrony chronyd systemd-timesyncd 2>/dev/null || true
sudo mkdir -p /opt/mranduvos/oyunlar   # oyun güncellemesinin koşulu
for ad in guncelle oyun-guncelle; do
  sudo cp "$K/lib/systemd/system/mranduvos-$ad.service" "$K/lib/systemd/system/mranduvos-$ad.timer" $B/
  # servisin kendisi yerine sayaç; açılış tetiği geçmişte kalsın (bilgisayar çoktan açık)
  sudo sed -i -e '/^ExecStart=/d' -e "/^\[Service\]/a ExecStart=/bin/sh -c 'date +%%F_%%T >>/run/deneme-$ad'" "$B/mranduvos-$ad.service"
  sudo sed -i 's/^OnBootSec=.*/OnBootSec=1s/' "$B/mranduvos-$ad.timer"
done

echo "1) Eski düzen gerçekten takılıyor mu (denemenin kendisi hatayı görebiliyor mu)"
sudo cp $B/mranduvos-guncelle.timer /tmp/yeni.timer
sudo sed -i 's/^OnCalendar=.*/OnUnitActiveSec=1d/' $B/mranduvos-guncelle.timer
# daha önce en az bir kez güncellenmiş bilgisayar: Persistent damgası var (düşme yalnız o zaman olur)
sudo mkdir -p /var/lib/systemd/timers; sudo touch -d yesterday /var/lib/systemd/timers/stamp-mranduvos-guncelle.timer
sudo systemctl daemon-reload; sudo systemctl start mranduvos-guncelle.timer
sudo systemctl daemon-reload   # açılış tetiği rastgele beklerken paket kurulumu: geçmişte kalan tetik düşer
bak "OnBootSec + OnUnitActiveSec: elapsed, bir daha uyanmıyor" '[ "$(alt mranduvos-guncelle.timer)" = elapsed ]'

echo "2) Takılı kalan bilgisayara yeni paket gelince"
sudo cp /tmp/yeni.timer $B/mranduvos-guncelle.timer
# rastgele bekleme kısaltılır: saat ileri alınınca systemd bunu yeni açılıştan sayar, 15 dk denemeyi uzatırdı
sudo sed -i 's/^RandomizedDelaySec=.*/RandomizedDelaySec=5s/' $B/mranduvos-guncelle.timer $B/mranduvos-oyun-guncelle.timer
ISLEV="$(sed -n '/^  zamanla() {/,/^  }/p' "$K/DEBIAN/postinst")"
bak "postinst'te zamanla işlevi var" '[ -n "$ISLEV" ]'
printf 'systemctl daemon-reload\n%s\nzamanla mranduvos-guncelle.timer\nzamanla mranduvos-oyun-guncelle.timer\n' "$ISLEV" | sudo sh -e
for ad in guncelle oyun-guncelle; do bak "mranduvos-$ad.timer artık takılı değil" "alt mranduvos-$ad.timer | grep -qxE 'waiting|running'"; done

bak "kaçırdığı güncellemeyi hemen yaptı" "bekle guncelle 1"

echo "3) Bilgisayar hiç kapanmadan, arada paket kurulumları olurken üç gün"
sudo systemctl daemon-reload
G0=$(kez guncelle); O0=$(kez oyun-guncelle); echo "  önceki çalışma: $G0 / $O0"
for gun in 1 2 3; do
  sudo date -s "$(date -d 'tomorrow 00:20' '+%F %T')" >/dev/null
  bak "$gun. gün: güncelleme çalıştı" "bekle guncelle $((G0 + gun))"
  bak "$gun. gün: oyun güncellemesi çalıştı" "bekle oyun-guncelle $((O0 + gun))"
  sudo systemctl daemon-reload
done
if [ $hata != 0 ]; then
  systemctl list-timers --all --no-pager | grep -E 'NEXT|mranduvos' || true
  sudo tail -n 9 /run/deneme-guncelle /run/deneme-oyun-guncelle || true
  sudo journalctl -b -o short-precise --no-pager -u 'mranduvos-*' | tail -n 60 || true
fi
exit $hata
