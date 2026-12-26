#!/usr/bin/env bash
# MrAnduvOS temel ölçümü: yönetici hakkı istemez, sistemi değiştirmez, yaklaşık bir dakika sürer. Kişisel bilgi yazmaz.
# Kullanım: temel-olcum.sh [etiket]   (başka yük yokken çalıştırın)
LC_ALL=C; export LC_ALL
sat(){ printf '%-34s %s\n' "$1" "$2"; }
son(){ systemctl show "$1" -p "$2" --value 2>/dev/null; }
sn(){ awk -v a="${1:-0}" -v b="$2" 'BEGIN{ if(a>b) printf "%.1f sn",(a-b)/1e6; else printf "okunamadı" }'; }
sat "Etiket" "${1:-}"; sat "Tarih" "$(date '+%F %H:%M')"
sat "MrAnduvOS paketi" "$(dpkg-query -W -f='${Version}' mranduvos-karsilama 2>/dev/null || echo yok)"
sat "Çekirdek" "$(uname -r)"; sat "Masaüstü" "${XDG_CURRENT_DESKTOP:-?} / ${XDG_SESSION_TYPE:-?}"
U=$(systemctl show -p UserspaceTimestampMonotonic --value)
sat "Açılış: çekirdek" "$(sn "$U" 0)"
sat "Açılış: giriş ekranı" "$(sn "$(son display-manager.service ActiveEnterTimestampMonotonic)" "$U")"
sat "Açılış: ağ hazır" "$(sn "$(son network-online.target ActiveEnterTimestampMonotonic)" "$U")"
sat "Açılış: graphical.target" "$(sn "$(son graphical.target ActiveEnterTimestampMonotonic)" "$U")"
sat "Başarısız hizmet" "$(systemctl --failed --no-legend --plain | wc -l)"
sat "İşlemci kipi" "$(cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_{driver,governor} 2>/dev/null | paste -sd' ')"
sat "iommu" "$(grep -oE '(intel_|amd_)?iommu=[^ ]+' /proc/cmdline | paste -sd' ') / tür: $(cat /sys/kernel/iommu_groups/*/type 2>/dev/null | sort | uniq -c | awk '{print $2"×"$1}' | paste -sd' ')"
sat "Takas" "$(awk 'NR>1{print $1,int($3/1024)" MB, dolu "int($4/1024)" MB, öncelik "$5}' /proc/swaps | paste -sd';')"
sat "swappiness" "$(cat /proc/sys/vm/swappiness)"
if command -v glxinfo >/dev/null; then sat "OpenGL kartı" "$(glxinfo -B 2>/dev/null | sed -n 's/.*OpenGL renderer string: //p')"; fi
if command -v vulkaninfo >/dev/null; then sat "Vulkan ilk kart" "$(vulkaninfo --summary 2>/dev/null | sed -n 's/.*deviceName *= //p' | head -1)"; fi
# boşta 20 sn: işlemci ve bellek
o(){ awk '/^cpu /{print $2+$3+$4+$5+$6+$7+$8+$9,$5+$6}' /proc/stat; }
read -r a b < <(o); sleep 20; read -r c d < <(o)
sat "Boşta işlemci (20 sn)" "$(awk -v x=$((c-a)) -v y=$((d-b)) 'BEGIN{printf "%%%.1f",100*(1-y/x)}')"
sat "Kullanılan bellek" "$(free -m | awk '/^Mem/{print $3" / "$2" MB"}')"
# işlemci: tek ve bütün çekirdek (openssl sha256, 5 sn)
hs(){ openssl speed -seconds 4 -bytes 16384 "$@" sha256 2>/dev/null | awk '/^sha256/{print $NF}'; }
if command -v openssl >/dev/null; then sat "SHA-256 tek çekirdek" "$(hs)"; sat "SHA-256 bütün çekirdekler" "$(hs -multi "$(nproc)")"; fi
# disk: önbelleksiz sıralı yazma/okuma, 512 MB geçici dosya
F=$(mktemp "${HOME}/.mranduvos-olcum.XXXXXX"); trap 'rm -f "$F"' EXIT
h(){ awk -F, '{print $NF}' | tr -d ' ' ; }
sat "Disk sıralı yazma" "$(dd if=/dev/zero of="$F" bs=4M count=128 oflag=direct conv=fsync 2>&1 | tail -1 | h)"
sat "Disk sıralı okuma" "$(dd if="$F" of=/dev/null bs=4M iflag=direct 2>&1 | tail -1 | h)"
# küçük rastgele okuma (4 KB): uygulama açılışını bu belirler
if command -v python3 >/dev/null; then sat "Disk 4 KB rastgele okuma" "$(python3 - "$F" <<'P'
import os,sys,random,time,mmap
f=os.open(sys.argv[1],os.O_RDONLY|os.O_DIRECT); n=os.fstat(f).st_size//4096; b=mmap.mmap(-1,4096); random.seed(7); t=time.time(); k=0
while time.time()-t<5: os.preadv(f,[b],random.randrange(n)*4096); k+=1
print(f"{k/(time.time()-t):.0f} okuma/sn")
P
)"; fi
