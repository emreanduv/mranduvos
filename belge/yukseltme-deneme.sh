#!/bin/bash
# Gerçek yükseltme: yayındaki paket → bu dal → bir sonraki sürüm. Sanal makinede temiz Debian 13, gerçek systemd,
# gerçek apt, gerçek Timeshift; güncellemeyi bilgisayarın kendi servisi (mranduvos-guncelle.service) yapar.
# Yayındaki paket gerçek adresinden iner ve gerçek imzasıyla denetlenir. Bu dalın paketleri henüz yayınlanmadığı için geçici
# bir anahtarla imzalanır; sanal makinenin anahtarlığına yalnız o anahtar konur. Gerçek gizli anahtar kullanılmaz.
# Gerekenler: qemu-system-x86, qemu-utils, cloud-image-utils, gnupg, gpgv, curl, python3; /dev/kvm. CI: "yukseltme" işi.
set -uo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
for k in qemu-system-x86_64 qemu-img cloud-localds gpg gpgv curl python3 ssh ssh-keygen dpkg-deb; do command -v "$k" >/dev/null || { echo "eksik: $k"; exit 2; }; done
T="$(mktemp -d)"; QP=; HP=; hata=0
trap 'kill $QP $HP 2>/dev/null; gpgconf --homedir "$T/g" --kill all 2>/dev/null; rm -rf "$T"' EXIT
bak() { if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; hata=1; fi; }
dur() { echo "HATA: $1"; [ ! -e "$T/seri.log" ] || tail -n 30 "$T/seri.log"; exit 1; }

echo "==> Debian 13 görüntüsü ve yayındaki paket"
D=https://cloud.debian.org/images/cloud/trixie/latest; I=debian-13-genericcloud-amd64.qcow2
curl -fsSL --retry 3 -o "$T/$I" "$D/$I" && curl -fsSL --retry 3 "$D/SHA512SUMS" | grep " $I\$" > "$T/ozet" && ( cd "$T" && sha512sum -c --quiet ozet ) || dur "Debian görüntüsü inmedi"
Y=https://github.com/emreanduv/mranduvos/releases/latest/download; mkdir "$T/yayin"
if [ "${BASLANGIC:-kararli}" = deneme ]; then  # deneme kanalındaki bilgisayar da bu dala geçebilmeli
  D="$(curl -fsSL --retry 3 "${Y%/latest/download}/download/deneme/SURUM" | tr -d '[:space:]')" || D=
  if [ -z "$D" ] || ! dpkg --compare-versions "$D" gt "$(curl -fsSL --retry 3 "$Y/SURUM" | tr -d '[:space:]')"; then echo "Kararlıdan yeni deneme sürümü yok, atlandı"; exit 0; fi
  Y="${Y%/latest/download}/download/iso-$D"
fi
for f in SURUM SHA256SUMS SHA256SUMS.sig mranduvos-tema.deb mranduvos-karsilama.deb; do curl -fsSL --retry 3 -o "$T/yayin/$f" "$Y/$f" || dur "$f inmedi"; done
ESKI="$(tr -d '[:space:]' < "$T/yayin/SURUM")"
"$KOK/imza/anahtarlik-yap.sh" "$T/gercek.gpg" 2>/dev/null
MRANDUVOS_ANAHTARLIK="$T/gercek.gpg" "$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/imza-dogrula" "$T/yayin" SHA256SUMS mranduvos-tema.deb mranduvos-karsilama.deb || dur "yayındaki imza tutmadı"

echo "==> Bu dalın iki sürümü (geçici anahtarla)"
mkdir -m 700 "$T/g"; mkdir "$T/anahtarlar"
g() { gpg --homedir "$T/g" --batch --quiet --pinentry-mode loopback --passphrase '' "$@"; }
g --quick-gen-key 'Yukseltme denemesi' ed25519 sign never 2>/dev/null; g --armor --export > "$T/anahtarlar/deneme.asc"
export MRANDUVOS_ANAHTAR_DIZIN="$T/anahtarlar"; "$KOK/imza/anahtarlik-yap.sh" "$T/anahtarlik.gpg" 2>/dev/null
A=2099.01.01-1; S=2099.01.02-2; Y1=2099.01.03-3; Y2=2099.01.04-4; D1S=2099.01.05-5; D2S=2099.01.06-6
for v in $A $S $Y1 $Y2 $D1S $D2S; do
  "$KOK/paketler/paketle.sh" "$T/p" $v >/dev/null || dur "paketleme olmadı"
  mkdir -p "$T/www/$v"; for p in tema karsilama; do cp "$T/p/mranduvos-${p}_${v}_all.deb" "$T/www/$v/mranduvos-$p.deb"; done
  ( cd "$T/www/$v" && echo $v > SURUM && sha256sum ./*.deb | sed 's, \./, ,' > SHA256SUMS ); g --detach-sign -o "$T/www/$v/SHA256SUMS.sig" "$T/www/$v/SHA256SUMS"
done
mkdir "$T/www/deneme"; for v in $D1S $D2S; do ln -s $v "$T/www/iso-$v"; done
cp -r "$T/yayin" "$T/www/eski"; cp "$T/anahtarlik.gpg" "$T/www/"; ln -s eski "$T/www/son"
yayinla() { ln -sfn "$1" "$T/www/son"; }
python3 -m http.server 18080 --bind 127.0.0.1 --directory "$T/www" >/dev/null 2>&1 & HP=$!

echo "==> Sanal makine"
ssh-keygen -q -t ed25519 -N '' -f "$T/ssh"
printf '#cloud-config\ndisable_root: false\nusers:\n  - name: root\n    ssh_authorized_keys: ["%s"]\n' "$(cat "$T/ssh.pub")" > "$T/user"
echo 'instance-id: yukseltme' > "$T/meta"; cloud-localds "$T/tohum.img" "$T/user" "$T/meta" || dur "tohum"
qemu-img resize -q "$T/$I" 40G
HIZ=(-cpu max); [ -w /dev/kvm ] && HIZ=(-enable-kvm -cpu host)
qemu-system-x86_64 -name yukseltme-deneme -m 3072 -smp 2 "${HIZ[@]}" -display none -serial "file:$T/seri.log" \
  -drive "file=$T/$I,if=virtio,cache=unsafe" -drive "file=$T/tohum.img,if=virtio,format=raw,readonly=on" \
  -netdev user,id=n0,hostfwd=tcp:127.0.0.1:18022-:22 -device virtio-net-pci,netdev=n0 & QP=$!
v() { ssh -i "$T/ssh" -p 18022 -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null -o LogLevel=ERROR -o ConnectTimeout=5 -o ServerAliveInterval=15 root@127.0.0.1 "$@"; }
bekle() { for _ in $(seq 90); do v true 2>/dev/null && return 0; kill -0 $QP 2>/dev/null || return 1; sleep 2; done; return 1; }
bekle || dur "sanal makine açılmadı"
v 'cloud-init status --wait >/dev/null; . /etc/os-release; echo "  $PRETTY_NAME, $(uname -r), $(systemctl --version | head -n1)"'

surum() { v "dpkg-query -W -f='\${Version}' mranduvos-karsilama"; }
# kurulumun ortak sağlığı: paketler tam, bizim birimlerimiz hatasız, zamanlayıcılar bekliyor
saglam() {
  bak "$1: iki paket de tam kurulu" '[ "$(v "dpkg-query -W -f=\"\\\${db:Status-Status} \" mranduvos-karsilama mranduvos-tema")" = "installed installed " ] && [ -z "$(v dpkg --audit)" ]'
  bak "$1: hata veren MrAnduvOS birimi yok" '[ -z "$(v "systemctl --failed --plain --no-legend | grep -E \"mranduvos|cron|apt-daily\"")" ]'
  bak "$1: üç zamanlayıcı da sıradaki saatini bekliyor" '[ "$(v "for t in guncelle oyun-guncelle yedek; do systemctl show -p SubState --value mranduvos-\$t.timer; done" | grep -cxE "waiting|running")" = 3 ]'
}
yeni_saglam() {
  saglam "$1"
  bak "$1: os-release ve giriş yazısı kurulu sürümü gösteriyor" 'v "s=\$(dpkg-query -W -f=\"\\\${Version}\" mranduvos-tema); . /etc/os-release; [ \"\$ID \$VERSION_ID \$VERSION_CODENAME\" = \"mranduvos \$s trixie\" ] && grep -q \"\$s\" /etc/issue"'
  bak "$1: dpkg satıcısı MrAnduvOS, üstü Debian" 'v "[ \"\$(dpkg-vendor --query vendor)\" = MrAnduvOS ] && dpkg-vendor --derives-from debian"'
  bak "$1: deneme kanalının zamanlayıcısı bekliyor" '[ "$(v "systemctl show -p SubState --value mranduvos-deneme.timer")" = waiting ]'
  bak "$1: Timeshift'in cron işleri kalkmış, yerine zamanlayıcı var" 'v "! ls /etc/cron.d/timeshift-* >/dev/null 2>&1 && systemctl -q is-active mranduvos-yedek-cron.service"'
  bak "$1: birimler yeni hâliyle yüklü" 'v "systemctl cat mranduvos-yedek.service mranduvos-guncelle.service apt-daily.service | grep -c \"^ExecStart=.*bakim-sirasi\"" | grep -qx 4 && [ "$(v "systemctl show -p NeedDaemonReload --value mranduvos-yedek.service mranduvos-guncelle.service mranduvos-yedek.timer" | grep -c yes)" = 0 ]'
}
guncelle() { yayinla "$1"; v "systemctl start mranduvos-guncelle.service"; }

echo "1) Yayındaki sürüm ($ESKI) kuruluyor"
# gpgv: eski sürümün paketi onu istemiyordu (yalnız gnupg'nin önerisiyle gelir); imza denetimi onsuz çalışmaz
# İlk açılış servisi Claude Desktop'ı indirir; bu denemenin konusu değil
v "set -e; export DEBIAN_FRONTEND=noninteractive; systemctl mask -q mranduvos-ilk-acilis.service; mkdir /root/d; cd /root/d
for f in mranduvos-tema.deb mranduvos-karsilama.deb; do curl -fsSO http://10.0.2.2:18080/eski/\$f; done
apt-get update -qq; apt-get install -y -qq --no-install-recommends timeshift cron gpgv ./*.deb >/root/kur.log 2>&1 || { tail -n 20 /root/kur.log; exit 1; }" || dur "yayındaki paket kurulmadı"
bak "kurulu sürüm $ESKI" '[ "$(surum)" = "$ESKI" ]'
v "set -e; curl -fsSo /usr/share/mranduvos/imza/anahtarlik.gpg http://10.0.2.2:18080/anahtarlik.gpg
for b in guncelle deneme; do mkdir -p /etc/systemd/system/mranduvos-\$b.service.d; printf '[Service]\nEnvironment=MRANDUVOS_ADRES=http://10.0.2.2:18080/son MRANDUVOS_YAYIN=http://10.0.2.2:18080\n' > /etc/systemd/system/mranduvos-\$b.service.d/deneme.conf; done; systemctl daemon-reload" || dur "deneme ayarı"
# ISO'dan kurulmuş bilgisayarın kimliği: eski sürümde os-release kurulum gününde kalıyor, dpkg satıcısı Debian (Dell'de görüldü)
bak "düz Debian'ın kimliğine dokunulmadı" 'v "grep -qx ID=debian /etc/os-release && [ \"\$(readlink /etc/dpkg/origins/default)\" = debian ]"'
v "set -e; for f in /usr/lib/os-release /etc/issue; do dpkg-divert --quiet --local --rename --add \$f; done
printf 'PRETTY_NAME=\"MrAnduvOS 2026.12.18-26\"\nNAME=\"MrAnduvOS\"\nVERSION_ID=\"2026.12.18-26\"\nVERSION_CODENAME=trixie\nID=mranduvos\nID_LIKE=debian\n' > /usr/lib/os-release; ln -sf ../usr/lib/os-release /etc/os-release
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --no-install-recommends dpkg-dev >/dev/null 2>&1; dpkg-buildflags > /root/bayrak-once" || dur "kimlik hazırlığı"
v "systemctl start mranduvos-yedek.service"
yedek_say() { v "timeshift --list --scripted 2>/dev/null | grep -cE '[0-9]{4}-[0-9]{2}-[0-9]{2}_'"; }
bak "eski sürüm yedek aldı, Timeshift'in cron işleri var" '[ "$(yedek_say)" -ge 1 ] && v "ls /etc/cron.d/timeshift-hourly >/dev/null"'

echo "2) Eski sürüm kendini bu dala ($A) yükseltiyor"
# Yeni bir bağımlılık (x11-utils, #80) günlük güncellemede Debian deposundan kendiliğinden gelmeli
v "dpkg-query -W -f='\${db:Status-Status}' x11-utils 2>/dev/null | grep -qx installed" && echo "  (x11-utils eski sürümde de var)" || echo "  (x11-utils kurulu değil)"
guncelle $A
bak "yeni bağımlılık (x11-utils) günlük güncellemeyle geldi" 'v "dpkg-query -W -f=\"\\\${db:Status-Status}\" x11-utils | grep -qx installed"'
bak "sürüm $A oldu" '[ "$(surum)" = "$A" ]'
yeni_saglam "yükseltmeden sonra"

echo "2b) Satıcı değişince apt ve otomatik güncelleme aynı çalışıyor"
bak "dpkg derleme bayrakları Debian'daki gibi" 'v "dpkg-buildflags | diff /root/bayrak-once -"'
bak "apt sağlam, Debian deposundan paket kuruyor ve kaldırıyor" 'v "export DEBIAN_FRONTEND=noninteractive; apt-get update -qq && apt-get check -qq && apt-get install -y -qq hello >/dev/null 2>&1 && hello >/dev/null && apt-get purge -y -qq hello >/dev/null 2>&1"'
bak "otomatik güncelleme Debian'ı tanıyor" 'v "unattended-upgrade --dry-run --debug 2>&1 | tee /root/uu | grep -q \"origin=Debian,codename=trixie\" && ! grep -qiE \"traceback|error\" /root/uu"'
bak "base-files yeniden kurulunca kimlik ve satıcı bizde kaldı" 'v "apt-get install -y -qq --reinstall base-files >/dev/null 2>&1; grep -qx ID=mranduvos /etc/os-release && [ \"\$(readlink /etc/dpkg/origins/default)\" = mranduvos ]"'

kur_elle() { v "set -e; cd /root; for p in tema karsilama; do curl -fsSo \$p.deb http://10.0.2.2:18080/$1/mranduvos-\$p.deb; done; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq --allow-downgrades ./tema.deb ./karsilama.deb >/dev/null 2>&1"; }
kur_elle eski; bak "satıcı dosyası olmayan yayındaki sürüme ($ESKI) dönülünce dpkg satıcısı geçerli" '[ "$(surum)" = "$ESKI" ] && v "[ -e /etc/dpkg/origins/default ] && dpkg-vendor --query vendor >/dev/null && dpkg-buildflags | diff /root/bayrak-once -"'
kur_elle $A; yeni_saglam "geri dönüp yeniden yükseltince"

echo "3) Yeni sürüm gerçek yedek alıyor"
# Son yedeğin zaman dosyası da silinir: yayındaki sürüm de onu yazıyor (#66) ve taze dosya yedeği "seyrek" diye atlatır
v "timeshift --delete-all --scripted >/dev/null 2>&1; rm -f /var/lib/mranduvos/son-yedek"; bak "önceki yedek silindi (yalnız deneme makinesinde)" '[ "$(yedek_say)" = 0 ]'
v "systemctl start mranduvos-yedek.service"
bak "yedekten sonra cron işleri geri gelmedi" 'v "! ls /etc/cron.d/timeshift-* >/dev/null 2>&1"'
bak "yedek alındı" '[ "$(yedek_say)" -ge 1 ] && [ "$(v "systemctl show -p Result --value mranduvos-yedek.service")" = success ]'
bak "son yedeğin zamanı yazıldı, kilit kapalı" 'v "[ -n \"\$(find /var/lib/mranduvos/son-yedek -mmin -5)\" ] && [ \"\$(stat -c %a /run/mranduvos-bakim.kilit)\" = 600 ]"'
# Timeshift elle her çalıştığında (yukarıdaki --list de) cron işlerini geri yazar; saat başı koşan yedek işi onları yeniden kaldırır
bak "Timeshift elle çalışınca cron işleri geliyor, sonraki yedek işi kaldırıyor" 'v "ls /etc/cron.d/timeshift-hourly >/dev/null && /usr/lib/mranduvos/yedek-ayar >/dev/null 2>&1; ! ls /etc/cron.d/timeshift-* >/dev/null 2>&1"'

echo "4) Yeni sürüm kendini bir sonrakine ($S) yükseltiyor"
guncelle $S
bak "sürüm $S oldu" '[ "$(surum)" = "$S" ]'
bak "güncellemenin zamanı yazıldı" 'v "[ -n \"\$(find /var/lib/mranduvos/son-kendini-guncelle -mmin -5)\" ]"'
yeni_saglam "sonraki güncellemeden sonra"
v "systemctl start mranduvos-guncelle.service"; bak "yeniden çalışınca güncel diyor, sürüm değişmiyor" '[ "$(surum)" = "$S" ] && v "journalctl -b -u mranduvos-guncelle.service --no-pager | grep -q \"MrAnduvOS güncel ($S)\""'

echo "5) Kurulum yarıda ölürse aynı sürümle toparlanıyor"
durum() { v "dpkg-query -W -f='\${db:Status-Status} \${Version} ' mranduvos-karsilama mranduvos-tema"; }
# kes <paket> <birim>: paketin postinst'i ortasında, ilk sistem komutunda bekletilir ve birim o sırada öldürülür. Eskiden
# postinst koşarken yakalanmaya çalışılıyordu; kurulum erken bitince test yanlış yere kırmızı veriyordu
v 'cat > /root/kes; chmod +x /root/kes' <<'KES'
#!/bin/bash
# kes hazirla <paket> | kes oldur <birim>
case "$1" in
  hazirla)
    rm -f /run/kes-*; echo "$2" > /run/kes-paket
    for k in systemctl dpkg-divert; do
      mv /usr/bin/$k /usr/bin/$k.asil
      printf '%s\n' '#!/bin/sh' "if grep -qa \"mranduvos-\$(cat /run/kes-paket).postinst\" /proc/\$PPID/cmdline; then touch /run/kes-bekliyor; sleep 600; fi" "exec /usr/bin/$k.asil \"\$@\"" > /usr/bin/$k
      chmod 755 /usr/bin/$k
    done ;;
  oldur)
    for _ in $(seq 1800); do [ -e /run/kes-bekliyor ] && break; sleep 0.1; done
    [ -e /run/kes-bekliyor ] || echo "kes: postinst beklemeye girmedi"
    systemctl.asil kill --kill-whom=all -s KILL "$2"
    for k in systemctl dpkg-divert; do mv -f /usr/bin/$k.asil /usr/bin/$k; done
    while [ "$(systemctl show -p ActiveState --value "$2")" = activating ] || systemctl is-active -q "$2"; do sleep 0.5; done ;;
esac
KES
yarida() {  # yarida <paket> <sürüm>: paketin postinst'i koşarken güncelleme öldürülür
  local surum2="$2"; yayinla "$surum2"
  v "touch -d '4 days ago' /var/lib/mranduvos/son-kendini-guncelle; /root/kes hazirla $1; systemctl start --no-block mranduvos-guncelle.service; /root/kes oldur mranduvos-guncelle.service"
  D1="$(durum)"; bak "$1 kurulurken öldü, sistem yarım ($D1)" '[ "$D1" != "installed $surum2 installed $surum2 " ] && [ -n "$(v dpkg --audit)" ]'
  bak "$1: yarım kurulum başarı sayılmadı" 'v "[ -z \"\$(find /var/lib/mranduvos/son-kendini-guncelle -mmin -60)\" ]"'
  v "systemctl start mranduvos-guncelle.service"
  D1="$(durum)"; bak "$1: sonraki güncelleme toparladı ($D1)" '[ "$D1" = "installed $surum2 installed $surum2 " ]'
  bak "$1: başarı şimdi yazıldı" 'v "[ -n \"\$(find /var/lib/mranduvos/son-kendini-guncelle -mmin -5)\" ]"'
  yeni_saglam "$1 toparlandıktan sonra"
}
yarida tema $Y1; yarida karsilama $Y2

echo "6) Yeniden başlatma"
ACILIS="$(v cat /proc/sys/kernel/random/boot_id)"; v "systemctl reboot" 2>/dev/null; sleep 5
for _ in $(seq 60); do Z="$(v cat /proc/sys/kernel/random/boot_id 2>/dev/null)"; [ -n "$Z" ] && [ "$Z" != "$ACILIS" ] && break; sleep 2; done
bak "yeniden açıldı" '[ -n "$Z" ] && [ "$Z" != "$ACILIS" ]'; v "timeout 120 systemctl is-system-running --wait" >/dev/null
yeni_saglam "yeniden başlatmadan sonra"
v "systemctl start mranduvos-cokme-ozeti.service"; bak "çökme özeti: düzgün yeniden başlatma beklenmeyen kapanma sayılmadı, özeti herkes okuyor" 'v "runuser -u nobody -- cat /var/lib/mranduvos/cokme-ozeti >/root/ozet && ! grep kapanma /root/ozet"'
v "echo '<2>ring sdma0 timeout, deneme' > /dev/kmsg; sleep 1; journalctl --sync; sync; echo b > /proc/sysrq-trigger" 2>/dev/null & sleep 8; kill $! 2>/dev/null; bekle || dur "ani kapanmadan sonra açılmadı"; v "timeout 120 systemctl is-system-running --wait" >/dev/null
v "systemctl start mranduvos-cokme-ozeti.service"; bak "çökme özeti: ani kapanma bir kez yazıldı" '[ "$(v "grep -c \"kapanma beklenmeyen 1\" /var/lib/mranduvos/cokme-ozeti")" = 1 ]'
bak "çökme özeti: önceki açılıştaki çekirdek hatası sayıldı" '[ "$(v "grep -c \"cekirdek cekirdek 1\" /var/lib/mranduvos/cokme-ozeti")" = 1 ]'
v "systemctl start mranduvos-yedek.service"; bak "yedek yeniyken açılışta yeniden yedek alınmıyor" '[ "$(yedek_say)" = 1 ]'
v "systemctl stop mranduvos-yedek.timer"; bak "zamanlayıcı kapatılınca Timeshift'in cron işleri geri geliyor" 'v "ls /etc/cron.d/timeshift-hourly /etc/cron.d/timeshift-boot >/dev/null"'

echo "7) Kararlı ve deneme kanalı (belge/KANAL.md): kararlı $Y2, deneme $D1S"
kanal() { v "export MRANDUVOS_ADRES=http://10.0.2.2:18080/son MRANDUVOS_YAYIN=http://10.0.2.2:18080; mranduvos-kanal $1"; }
v "systemctl start mranduvos-yedek.timer mranduvos-yedek-cron.service"
echo $D1S > "$T/www/deneme/SURUM"; guncelle $Y2
v "systemctl start mranduvos-deneme.service"
bak "iki saatlik bakış kararlıda hiçbir şey yapmıyor, hatalı da görünmüyor" '[ "$(v "systemctl show -p Result --value mranduvos-deneme.service")" = exec-condition ] && [ "$(v "systemctl is-failed mranduvos-deneme.service")" != failed ]'
bak "ayarı olmayan bilgisayar kararlıda kaldı" '[ "$(surum)" = "$Y2" ] && [ "$(kanal durum)" = kararli ]'
kanal deneme; bak "deneme açılınca $D1S kuruldu" '[ "$(surum)" = "$D1S" ] && [ "$(kanal durum)" = deneme ]'; yeni_saglam "deneme sürümünde"
v "export MRANDUVOS_ADRES=http://10.0.2.2:18080/son MRANDUVOS_YAYIN=http://10.0.2.2:18080; apt-get update -qq" >/dev/null 2>&1
kanal geri; bak "geri: kararlı $Y2 kuruldu, kanal deneme kaldı" '[ "$(surum)" = "$Y2" ] && [ "$(kanal durum)" = deneme ]'; yeni_saglam "geri dönüşten sonra"
v "systemctl start mranduvos-guncelle.service; export MRANDUVOS_ADRES=http://10.0.2.2:18080/son MRANDUVOS_YAYIN=http://10.0.2.2:18080 DEBIAN_FRONTEND=noninteractive; apt-get update -qq; apt-get install -y -qq --only-upgrade mranduvos-karsilama mranduvos-tema" >/dev/null 2>&1
bak "bırakılan sürüm ne günlük güncellemeyle ne apt ile geri geldi" '[ "$(surum)" = "$Y2" ]'
echo $D2S > "$T/www/deneme/SURUM"; v "systemctl start mranduvos-deneme.service"
bak "sonraki deneme ($D2S) günlük güncelleme beklenmeden, iki saatlik bakışla geldi" '[ "$(surum)" = "$D2S" ]'; yeni_saglam "sonraki denemede"

# Dönüş, paketler kurulurken öldürülüyor (elektrik kesilmesi gibi); günlük güncelleme onu tamamlamalı, deneme sürümünü geri kurmamalı
donus_kes() {  # donus_kes <geri|kararli> <paket>
  v "/root/kes hazirla $2; systemd-run -q --no-block --unit=donus -p RemainAfterExit=no --setenv=MRANDUVOS_ADRES=http://10.0.2.2:18080/son --setenv=MRANDUVOS_YAYIN=http://10.0.2.2:18080 /usr/lib/mranduvos/kanal $1
  /root/kes oldur donus.service; systemctl reset-failed donus.service 2>/dev/null; true"
  D1="$(durum)"; ISARET="$(v "cat /var/lib/mranduvos/kararliya-donus")"
  bak "$1, $2 kurulurken öldü: yarım ($D1), işaret duruyor ($ISARET)" "[ -n \"\$(v dpkg --audit)\" ] && [ '$ISARET' = '$1 $D2S' ]"
}
donus_kes geri tema; v "systemctl start mranduvos-guncelle.service"
bak "yarım geri: günlük güncelleme kararlıyı tamamladı ($(durum))" '[ "$(durum)" = "installed $Y2 installed $Y2 " ] && [ "$(kanal durum)" = deneme ]'
v "systemctl start mranduvos-guncelle.service"; bak "yarım geri: bırakılan $D2S geri gelmedi, işaret kalktı" '[ "$(surum)" = "$Y2" ] && v "grep -qx $D2S /var/lib/mranduvos/atlanan-surum && [ ! -e /var/lib/mranduvos/kararliya-donus ]"'
kanal deneme; bak "yeniden açılınca $D2S kuruldu" '[ "$(surum)" = "$D2S" ]'
donus_kes kararli karsilama; mv "$T/www/deneme/SURUM" "$T/s"; rm "$T/www/iso-$D2S"   # deneme yayını da kalkmış
bak "yarım kapatma: ayar şimdiden kararlı görünüyor" '[ "$(kanal durum)" = kararli ]'
v "systemctl start mranduvos-guncelle.service"
bak "yarım kapatma: deneme yayını yokken de tamamlandı ($(durum))" '[ "$(durum)" = "installed $Y2 installed $Y2 " ] && [ "$(kanal durum)" = kararli ] && v "[ ! -e /var/lib/mranduvos/kararliya-donus ]"'; yeni_saglam "yarım dönüşten sonra"
mv "$T/s" "$T/www/deneme/SURUM"; ln -s $D2S "$T/www/iso-$D2S"; kanal deneme

kanal kararli; bak "deneme kapatılınca kararlı $Y2 kuruldu" '[ "$(surum)" = "$Y2" ] && [ "$(kanal durum)" = kararli ]'
v "systemctl start mranduvos-guncelle.service"; bak "kapalıyken deneme gelmiyor" '[ "$(surum)" = "$Y2" ]'
guncelle $D2S; bak "aynı sürüm kararlı olunca herkese geliyor" '[ "$(surum)" = "$D2S" ]'; yeni_saglam "kararlıya geçince"
echo "8) Paket kaldırılınca"
v "DEBIAN_FRONTEND=noninteractive apt-get remove -y -qq mranduvos-karsilama mranduvos-tema >/dev/null 2>&1"
bak "dpkg satıcısı yeniden Debian" 'v "[ \"\$(dpkg-vendor --query vendor)\" = Debian ]"'
if [ $hata != 0 ]; then
  v "journalctl -b -1 -o short-precise --no-pager -u 'mranduvos-*' | tail -n 60; journalctl -b -o short-precise --no-pager -u 'mranduvos-*' | tail -n 40; systemctl --failed --no-pager; systemctl list-timers --all --no-pager; ls /etc/cron.d /var/lib/mranduvos; timeshift --list --scripted"
fi
[ $hata = 0 ] && echo "SONUÇ: temiz" || echo "SONUÇ: hata var"; exit $hata
