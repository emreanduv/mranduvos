#!/bin/bash
# Gerçek bir Timeshift yedeği ortasında (sahte) oyun açılıp kapanınca yedek tam çıkıyor mu? Root ister:
#   sudo bash belge/yedek-duraklat-deneme.sh
# Bir "elle alınmış" yedek ekler ve onu bırakır; var olan yedekleri silmez. Timeshift saklama sınırını aşmış yedekleri
# kendisi temizler: böyle bir yedek varsa ya da 40 GB boş yer yoksa deneme hiç başlamaz.
# CI'ın geçici makinesinde ayar dosyasını kendisi yazar; gerçek bilgisayarın ayarına dokunmaz.
set -u
[ "$(id -u)" = 0 ] || { echo "Root ister" >&2; exit 2; }
KOK="$(cd "$(dirname "$0")/.." && pwd)"; B="$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/bakim-sirasi"
Y=/timeshift/snapshots; AYAR=/etc/timeshift/timeshift.json; BIRIM="mranduvos-yedekdeneme-$$"; EN_AZ=40
if [ "${GITHUB_ACTIONS:-}" = true ] || [ "${SUDO_USER:-}" = runner ]; then
  EN_AZ=8; mkdir -p /etc/timeshift
  # derleyici makinesi çok dolu: yalnız sistemin küçük bir kesiti yedeklenir
  cat > $AYAR <<J
{"backup_device_uuid":"$(findmnt -no UUID /)","parent_device_uuid":"","do_first_run":"false","btrfs_mode":"false","stop_cron_emails":"true",
"schedule_monthly":"false","schedule_weekly":"true","schedule_daily":"true","schedule_hourly":"false","schedule_boot":"true",
"count_monthly":"2","count_weekly":"2","count_daily":"5","count_hourly":"6","count_boot":"3","date_format":"%Y-%m-%d %H:%M:%S",
"exclude":["/home/***","/root/***","/opt/***","/usr/local/***","/usr/share/***","/usr/lib/jvm/***","/usr/lib/google-cloud-sdk/***","/usr/lib/llvm-*/***","/usr/lib/dotnet/***","/var/lib/docker/***","/var/lib/containerd/***","/data/***","/imagegeneration/***","/snap/***","/var/lib/snapd/***"],"exclude-apps":[]}
J
fi
[ -s $AYAR ] || { echo "Timeshift ayarlı değil" >&2; exit 2; }
[ "$(findmnt -no UUID /)" = "$(python3 -c "import json;print(json.load(open('$AYAR'))['backup_device_uuid'])")" ] || { echo "Yedekler bu diskte değil, deneme uygun değil" >&2; exit 2; }
bos=$(df -BG --output=avail / | tail -n1 | tr -dc 0-9)
[ "$bos" -ge "$EN_AZ" ] || { echo "Yer yetmiyor ($bos GB boş), başlatılmadı"; exit 2; }
pgrep -x timeshift >/dev/null && { echo "Başka bir yedek sürüyor; bitince yeniden dene"; exit 2; }
python3 - "$AYAR" <<'P' || exit 2
import json,sys,os
a=json.load(open(sys.argv[1])); k="/timeshift/snapshots"; fazla=[]
for t in ("boot","hourly","daily","weekly","monthly"):
    n=len(os.listdir(f"{k}-{t}")) if os.path.isdir(f"{k}-{t}") else 0
    if n>int(a["count_"+t]): fazla.append(f"{t}: {n}")
etiketli={x for t in ("boot","hourly","daily","weekly","monthly","ondemand") if os.path.isdir(f"{k}-{t}") for x in os.listdir(f"{k}-{t}")}
bos=[x for x in (os.listdir(k) if os.path.isdir(k) else []) if x not in etiketli]
if fazla or bos: print("Timeshift eski yedek silebilir, başlatılmadı:",*fazla,*bos); sys.exit(1)
P
hata=0; bak() { if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; hata=1; fi; }
T="$(mktemp -d)"; oyun=; trap 'kill $oyun 2>/dev/null; rm -rf "$T"' EXIT
mkdir -p "$T/steamapps/common/Deneme" "$T/run"; O="$T/steamapps/common/Deneme/oyun"
printf '#!/usr/bin/env python3\nimport time; time.sleep(3600)\n' > "$O"; chmod +x "$O"
ls $Y 2>/dev/null | sort > "$T/once"; ls -i $Y 2>/dev/null | sort > "$T/once-i"
echo "Önceki yedek: $(wc -l < "$T/once"), boş yer: $bos GB"; BAS=$SECONDS
systemd-run --quiet --unit="$BIRIM" -p Nice=19 -p IOSchedulingClass=idle -E MRANDUVOS_KILIT="$T/kilit" -E MRANDUVOS_ARA=2 \
  -E MRANDUVOS_CALISMA="$T/run" -p StandardOutput="file:$T/cikti" -p StandardError="file:$T/cikti" -p RemainAfterExit=yes \
  "$B" --duraklat timeshift --create --scripted --tags O --comments "Duraklatma denemesi"
yeni() { ls $Y 2>/dev/null | sort | comm -13 "$T/once" - | head -n1; }
suruyor() { [ "$(systemctl show -p SubState --value "$BIRIM")" = running ]; }
# rsync gerçekten kopyalamaya başlayana kadar bekle
for _ in $(seq 600); do Z=$(yeni); [ -n "$Z" ] && [ "$(stat -c %s "$Y/$Z/rsync-log" 2>/dev/null || echo 0)" -gt 20000 ] && break; suruyor || break; sleep 0.2; done
bak "yedek ortasında yakalandı" 'suruyor && [ -n "$Z" ]'
n=0
for tur in 1 2; do
  suruyor || break
  "$O" & oyun=$!; sleep 5
  # shellcheck disable=SC2034  # bak içindeki eval okur
  durum=$(for p in $(cat "/sys/fs/cgroup/system.slice/$BIRIM.service/cgroup.procs"); do ps -o stat=,comm= -p "$p"; done | grep rsync)
  s1=$(stat -c %s "$Y/$Z/rsync-log"); sleep 6; s2=$(stat -c %s "$Y/$Z/rsync-log")
  bak "$tur. duraklatma: rsync donuk, kayıt büyümüyor ($s1 → $s2)" '[ "$s1" = "$s2" ] && [ -n "$durum" ] && ! grep -qv "^T" <<<"$durum"'
  kill $oyun; wait $oyun 2>/dev/null; oyun=; n=$((n + 1)); sleep 6
done
bak "en az bir kez duraklatıldı" '[ $n -ge 1 ]'
while suruyor; do sleep 1; done
echo "Yedek bitti ($((SECONDS - BAS)) sn): $Z"; cat "$T/cikti" | tail -n 12
bak "iş hatasız bitti" '[ "$(systemctl show -p ExecMainStatus --value "$BIRIM")" = 0 ]'
systemctl stop "$BIRIM"; systemctl reset-failed "$BIRIM" 2>/dev/null
bak "Timeshift yedeği tamamlanmış sayıyor" '[ -s "$Y/$Z/info.json" ] && timeshift --list --scripted 2>/dev/null | grep -q "$Z"'
bak "rsync özeti yazılmış" 'grep -q "total size is" "$Y/$Z/rsync-log"'
ls -i $Y | sort | grep -v " $Z\$" > "$T/sonra-i"
bak "eski yedeklerin hepsi yerinde" 'cmp -s "$T/once-i" "$T/sonra-i"'
# Timeshift bu iki cron dosyasını yedek bittikten sonra kendisi yazar; yedekte olmamaları eksik değildir
CRON='cron\.d/timeshift-(boot|hourly)$'
# Yedek ile şimdiki sistem: aynı dışlama listesiyle eksik ya da farklı dosya. Sistem çalıştığı için /var, /tmp gibi yerler değişir.
rsync -ani --delete --exclude-from="$Y/$Z/exclude.list" / "$Y/$Z/localhost/" 2>/dev/null | grep -vE "^\.d|$CRON" > "$T/fark"
grep -vE ' (var|tmp|run|etc/(mtab|cups|resolv\.conf|\.)|timeshift|dev|proc|sys|swap)' "$T/fark" > "$T/onemli"
echo "  toplam fark $(wc -l < "$T/fark"), sürekli değişen yerler dışında $(wc -l < "$T/onemli")"; head -n 15 "$T/onemli"
bak "sürekli değişen yerler dışında eksik ya da farklı dosya yok" '[ ! -s "$T/onemli" ]'
for d in etc boot usr/bin usr/sbin; do
  [ -d "/$d" ] || continue
  rsync -anic --exclude-from="$Y/$Z/exclude.list" "/$d/" "$Y/$Z/localhost/$d/" 2>/dev/null | grep '^>f' | grep -vE "$CRON" > "$T/ic"
  bak "/$d içerik özeti aynı" '[ ! -s "$T/ic" ]'; head -n 5 "$T/ic"
done
[ $hata = 0 ] && echo "SONUÇ: temiz" || echo "SONUÇ: hata var"; exit $hata
