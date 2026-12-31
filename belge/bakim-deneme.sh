#!/bin/bash
# bakim-sirasi: işler üst üste koşmuyor, oyun açıkken bekliyor, yedek ortasında duraklıyor, bekleme sonsuza sürmüyor mu?
# Gerçek yedek ya da güncelleme çalıştırmaz; taklit işler ve geçici klasör kullanır (kendi bilgisayarında da koşabilir).
set -u
KOK="$(cd "$(dirname "$0")/.." && pwd)"; B="$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/bakim-sirasi"
T="$(mktemp -d)"; BIRIM="mranduvos-deneme-$$"
sd=(systemd-run --user); sc=(systemctl --user)
systemctl --user is-system-running >/dev/null 2>&1 || [ -S "${XDG_RUNTIME_DIR:-/yok}/bus" ] || { sd=(sudo systemd-run); sc=(sudo systemctl); }
oyun=; chrome=; trap 'kill $oyun $chrome 2>/dev/null; pkill -f -- "^/bin/sh $KOK/[^ ]*/oyun-izle\$"; "${sc[@]}" stop $BIRIM.service 2>/dev/null; rm -rf "$T"' EXIT
export MRANDUVOS_KILIT="$T/kilit" MRANDUVOS_ARA=1 MRANDUVOS_EN_COK=60 MRANDUVOS_CALISMA="$T/run"
mkdir -p "$T/run/1000" "$T/steamapps/common/Deneme"
hata=0; bak() { if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; hata=1; fi; }
printf '#!/usr/bin/env python3\nimport time; time.sleep(300)\n' > "$T/steamapps/common/Deneme/oyun"; chmod +x "$T/steamapps/common/Deneme/oyun"
oyun_ac() { "$T/steamapps/common/Deneme/oyun" & oyun=$!; sleep 0.3; }
oyun_kapat() { kill "$oyun"; wait "$oyun" 2>/dev/null; oyun=; }

cat > "$T/is" <<'I'
#!/bin/bash
echo "basla $1" >> "$2"; for _ in $(seq "$3"); do sleep 0.5; echo . >> "$2.sayac"; done; echo "bitti $1" >> "$2"; exit "${4:-0}"
I
chmod +x "$T/is"

echo "1) İki iş birlikte istenince sırayla koşuyor"
"$B" "$T/is" a "$T/k1" 3 & a=$!; sleep 0.4; "$B" "$T/is" b "$T/k1" 1 & b=$!; wait $a $b
bak "biri bitmeden öteki başlamıyor" '[ "$(tr "\n" " " < "$T/k1")" = "basla a bitti a basla b bitti b " ]'
"$B" "$T/is" c "$T/k1" 0 7; bak "işin hata kodu korunuyor" "[ $? = 7 ]"

echo "2) Oyun açıkken iş başlamıyor, kapanınca başlıyor"
oyun_ac; "$B" "$T/is" d "$T/k2" 1 >/dev/null & d=$!; sleep 3
bak "bekliyor" '[ ! -e "$T/k2" ]'
oyun_kapat; wait $d; bak "oyun kapanınca bitti" 'grep -q "bitti d" "$T/k2"'

echo "3) Oyun hiç kapanmazsa iş yine yapılıyor"
oyun_ac; MRANDUVOS_EN_COK=3 "$B" "$T/is" e "$T/k3" 1 >/dev/null
bak "en çok bekleme dolunca koştu" 'grep -q "bitti e" "$T/k3"'; oyun_kapat

echo "4) Yedek ortasında oyun açılınca duraklıyor, kapanınca kaldığı yerden sürüyor"
"${sd[@]}" --quiet --collect --unit="$BIRIM" -E MRANDUVOS_KILIT="$T/kilit4" -E MRANDUVOS_ARA=1 -E MRANDUVOS_EN_COK=60 -E MRANDUVOS_CALISMA="$T/run" \
  "$B" --duraklat "$T/is" f "$T/k4" 12
sleep 2; oyun_ac; sleep 2.5; n1=$(wc -l < "$T/k4.sayac"); sleep 3; n2=$(wc -l < "$T/k4.sayac")
bak "duraklatıldı ($n1 → $n2)" '[ "$n1" -gt 0 ] && [ "$n1" = "$n2" ] && ! grep -q bitti "$T/k4"'
oyun_kapat; for _ in $(seq 15); do grep -q bitti "$T/k4" && break; sleep 1; done
bak "kaldığı yerden bitti" 'grep -q "bitti f" "$T/k4" && [ "$(wc -l < "$T/k4.sayac")" = 12 ]'

echo "5) Oyun beklenirken sıra tutulmuyor: Debian'ın güncellemesi (--yalniz-sira) geçiyor"
oyun_ac; "$B" "$T/is" g "$T/k5" 1 >/dev/null & g=$!; sleep 1.5
timeout 10 "$B" --yalniz-sira "$T/is" apt "$T/k5" 0; bak "güvenlik güncellemesi oyunu beklemedi" 'grep -q "bitti apt" "$T/k5" && ! grep -q "basla g" "$T/k5"'
oyun_kapat; wait $g; bak "bekleyen iş sonra koştu" 'grep -q "bitti g" "$T/k5"'
"$B" "$T/is" y "$T/k5b" 4 & y=$!; sleep 0.5; "$B" --yalniz-sira "$T/is" apt "$T/k5b" 0; wait $y
bak "süren işin bitmesini bekliyor" '[ "$(tr "\n" " " < "$T/k5b")" = "basla y bitti y basla apt bitti apt " ]'
"$B" --yalniz-sira "$T/is" durdur "$T/k5c" 60 & y=$!; sleep 0.7; kill -TERM $y
# shellcheck disable=SC2034  # bak içindeki eval okur
t=$SECONDS
wait $y
bak "durdurma işin kendisine de ulaşıyor" '[ $((SECONDS - t)) -le 3 ] && grep -q "basla durdur" "$T/k5c" && ! pgrep -f "$T/is durdur" >/dev/null'
"$B" "$T/is" on "$T/k5d" 4 & y=$!; sleep 0.5; "$B" "$T/is" h "$T/k5d" 1 >/dev/null & g=$!; sleep 0.5; oyun_ac; wait $y; sleep 1.5
timeout 5 "$B" --yalniz-sira "$T/is" apt "$T/k5d" 0; bak "sıra beklerken oyun açıldı: iş başlamadı, sırayı bıraktı" 'grep -q "bitti apt" "$T/k5d" && ! grep -q "basla h" "$T/k5d"'
oyun_kapat; wait $g

echo "6) Yedek sessizce durmuyor (--damga)"
dam() { MRANDUVOS_ACIK=$2 MRANDUVOS_EN_COK=${3:-4} "$B" --seyrek --damga "$T/damga" "$T/is" "$1" "$T/k6" 0 >/dev/null; }
touch "$T/damga"; dam yeni 600; bak "yedek yeni, bilgisayar 10 dk'dır açık: bekliyor" '[ ! -e "$T/k6" ]'
dam yeni30 1800; bak "yedek yeni, 30. dakika: koşuyor" 'grep -q "bitti yeni30" "$T/k6"'
touch -d '2 days ago' "$T/damga"; dam gecikmis 600; bak "2 gün gecikmiş: 10. dakikada koşuyor" 'grep -q "bitti gecikmis" "$T/k6"'
oyun_ac
"$B" --seyrek --damga "$T/damga" "$T/is" oyunlu "$T/k6" 0 >/dev/null & o=$!; sleep 2.5; bak "2 gün gecikmiş, oyun açık: bekliyor" '! grep -q oyunlu "$T/k6"'
touch -d '4 days ago' "$T/damga"; MRANDUVOS_KILIT="$T/kilit6" dam cokeski 600 60; bak "4 gün gecikmiş, oyun açık: beklemeden koşuyor" 'grep -q "bitti cokeski" "$T/k6"'
oyun_kapat; wait $o
rm "$T/damga"; dam ilk 600; bak "ilk çalışmada damga 2 gün geriden başlıyor" '[ $(( ($(date +%s) - $(stat -c %Y "$T/damga")) / 3600 )) = 48 ] && grep -q "bitti ilk" "$T/k6"'

echo "7) Süreler ve durdurma"
# Sahte sleep/flock beklemeden döner ve istenen süreyi yazar: 6 saatlik bekleme saniyede ölçülür
mkdir -p "$T/hizli"; for k in sleep flock; do printf '#!/bin/sh\necho "$*" >> "%s"\n' "$T/$k.kayit" > "$T/hizli/$k"; done; chmod +x "$T/hizli"/*
# shellcheck disable=SC2034  # bak içindeki eval okur
olc() { rm -f "$T"/*.kayit "$T/k7"; env -u MRANDUVOS_EN_COK MRANDUVOS_ARA=600 MRANDUVOS_KILIT="$T/kilit7" MRANDUVOS_ACIK="${acik:-600}" PATH="$T/hizli:$PATH" "$B" "$@" /bin/sh -c "echo oldu > '$T/k7'" >/dev/null
  uyku=$(awk '{t+=$1} END{print t+0}' "$T/sleep.kayit" 2>/dev/null || echo 0); uyku=${uyku:-0}; sira=$(awk '$1=="-w"{print $2; exit}' "$T/flock.kayit" 2>/dev/null); kostu=; [ ! -e "$T/k7" ] || kostu=1; }
yasla() { touch -d "$1 hours ago" "$T/damga7"; }
oyun_ac
olc; bak "oyun en çok 6 saat bekleniyor, sıra da ($uyku, $sira sn)" '[ "$uyku" = 21600 ] && [ "$sira" = 21600 ] && [ "$kostu" ]'
olc --yalniz-sira; bak "--yalniz-sira oyunu hiç beklemiyor" '[ "$uyku" = 0 ] && [ "$sira" = 21600 ] && [ "$kostu" ]'
yasla 71; olc --damga "$T/damga7"; bak "71 saat: oyunu bekliyor" '[ "$uyku" = 21600 ]'
yasla 73; olc --damga "$T/damga7"; bak "73 saat: güncelleme oyunu beklemiyor, süren yedeği bekliyor" '[ "$uyku" = 0 ] && [ "$sira" = 21600 ] && [ "$kostu" ]'
olc --duraklat --seyrek --damga "$T/damga7"; bak "73 saat: yedek sırayı en çok 30 dk bekliyor ($sira sn)" '[ "$uyku" = 0 ] && [ "$sira" = 1800 ] && [ "$kostu" ]'
yasla 71; olc --duraklat --damga "$T/damga7"; bak "71 saat: yedek sırayı 6 saat bekliyor" '[ "$sira" = 21600 ]'
yasla -5; olc --damga "$T/damga7"; bak "damga ileri tarihli: gecikmiş sayılıyor" '[ "$uyku" = 0 ] && [ "$kostu" ]'
oyun_kapat
yasla 35; olc --seyrek --damga "$T/damga7"; bak "35 saat, 10. dakika: yedek başlamıyor" '[ -z "$kostu" ]'
olc --damga "$T/damga7"; bak "35 saat, 10. dakika: güncelleme (--seyrek yok) koşuyor" '[ "$kostu" ]'
yasla 37; olc --seyrek --damga "$T/damga7"; bak "37 saat, 10. dakika: yedek koşuyor" '[ "$kostu" ]'
yasla 1; acik=1700 olc --seyrek --damga "$T/damga7"; bak "açılışın 28. dakikası: yedek başlamıyor" '[ -z "$kostu" ]'
bak "kilit başka kullanıcılara kapalı" '[ "$(stat -c %a "$T/kilit7")" = 600 ]'
touch "$T/kilit7b"; chmod 644 "$T/kilit7b"; MRANDUVOS_KILIT="$T/kilit7b" "$B" true; bak "eskiden açık kalan kilit de kapanıyor" '[ "$(stat -c %a "$T/kilit7b")" = 600 ]'
# Kendi oyunlarımız Chrome içinde açılır: işaret 3 saat geçerli
ln -s "$(command -v python3)" "$T/chrome"; "$T/chrome" -c 'import time; time.sleep(300)' & chrome=$!; sleep 0.3
touch -d '170 minutes ago' "$T/run/1000/mranduvos-oyun"; olc; bak "2 sa 50 dk önce açılan kendi oyunumuz bekleniyor" '[ "$uyku" = 21600 ]'
touch -d '190 minutes ago' "$T/run/1000/mranduvos-oyun"; olc; bak "3 saati geçen işaret bekletmiyor" '[ "$uyku" = 0 ]'
kill $chrome; wait $chrome 2>/dev/null; chrome=; rm "$T/run/1000/mranduvos-oyun"
# Takılan iş sırayı tutarken gecikmiş yedek ve bekleme sınırı (gerçek süreyle)
"$B" sleep 30 & y=$!; sleep 0.5; yasla 80; t=$SECONDS
MRANDUVOS_GEC_SIRA=2 "$B" --duraklat --damga "$T/damga7" "$T/is" takilan "$T/k7b" 0 >/dev/null
bak "takılan işi bekleyen gecikmiş yedek süre dolunca koştu" 'grep -q "bitti takilan" "$T/k7b" && [ $((SECONDS - t)) -le 5 ] && kill -0 $y'
kill -TERM $y; wait $y
birim() { "${sd[@]}" --quiet --collect --unit="$BIRIM" -E MRANDUVOS_KILIT="$T/kilit8" -E MRANDUVOS_ARA=1 -E MRANDUVOS_EN_COK="$1" -E MRANDUVOS_CALISMA="$T/run" "$B" --duraklat "$T/is" "$2" "$T/k8" "$3"; }
birim 3 sinir 6; sleep 1; oyun_ac; for _ in $(seq 12); do grep -q "bitti sinir" "$T/k8" && break; sleep 1; done
bak "oyun kapanmasa da duraklama sınırlı: yedek bitti" 'grep -q "bitti sinir" "$T/k8"'; oyun_kapat; sleep 1
birim 60 dur 40; sleep 1; oyun_ac; sleep 2.5; t=$SECONDS; "${sc[@]}" stop "$BIRIM.service"; n1=$(wc -l < "$T/k8.sayac")
bak "duraklamış yedek durdurulabiliyor ($((SECONDS - t)) sn)" '[ $((SECONDS - t)) -le 5 ] && ! pgrep -f "$T/is dur" >/dev/null && ! grep -q "bitti dur" "$T/k8"'
oyun_kapat; sleep 1.2; bak "durdurulan iş arkada sürmüyor" '[ "$n1" = "$(wc -l < "$T/k8.sayac")" ]'

echo "8) Son çalışmanın zamanı yalnız başarıda yenileniyor"
L="$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos"; V="$T/kok8/var/lib/mranduvos"; mkdir -p "$V" "$T/kok8/etc/timeshift" "$T/kok8/run" "$T/sahte" "$T/yayin"; echo '{}' > "$T/kok8/etc/timeshift/timeshift.json"
sahte() { printf '#!/bin/sh\n%s\n' "$2" > "$T/sahte/$1"; chmod +x "$T/sahte/$1"; }
yenilendi() { [ -n "$(find "$V/$1" -mmin -2 2>/dev/null)" ]; }
kos8() { touch -d '4 days ago' "$V/$1"; shift; env MRANDUVOS_KOK="$T/kok8" PATH="$T/sahte:$PATH" "$@" >"$T/c8" 2>&1; }
yedekli() { sahte timeshift "case \"\$1\" in --check) exit ${2:-0};; --list) echo '0 > $1 O';; esac"; kos8 son-yedek "$L/yedek-ayar"; }
yedekli "$(date +%F_%H-%M-%S)"; bak "yedek alındı: yenilendi" 'yenilendi son-yedek'
yedekli "$(date +%F_%H-%M-%S)" 1; bak "yedek alınamadı: yenilenmedi" '! yenilendi son-yedek'
yedekli ""; bak "listede yedek yok: yenilenmedi" '! yenilendi son-yedek'
yedekli "$(date -d '2 days' +%F_%H-%M-%S)"; bak "yedeğin tarihi ileride: yenilenmedi, günlüğe yazıldı" '! yenilendi son-yedek && grep -q "tarihi ileride" "$T/c8"'
kos8 son-kendini-guncelle env MRANDUVOS_ADRES="file://$T/yok" "$L/kendini-guncelle"; bak "MrAnduvOS güncellemesi, internet yok: yenilenmedi" '! yenilendi son-kendini-guncelle && grep -q "alınamadı" "$T/c8"'
echo 0 > "$T/yayin/SURUM"; kos8 son-kendini-guncelle env MRANDUVOS_ADRES="file://$T/yayin" "$L/kendini-guncelle"; bak "sürüm güncel: yenilendi" 'yenilendi son-kendini-guncelle'
echo 9999 > "$T/yayin/SURUM"; kos8 son-kendini-guncelle env MRANDUVOS_ADRES="file://$T/yayin" "$L/kendini-guncelle"; bak "yeni sürüm indirilemedi: yenilenmedi" '! yenilendi son-kendini-guncelle'
sahte curl 'exit 6'; kos8 son-hep-guncel "$L/hep-guncel"; bak "uygulama güncellemesi, internet yok: yenilenmedi" '! yenilendi son-hep-guncel && grep -q "İnternet yok" "$T/c8"'
if [ -e /usr/lib/mranduvos ] || [ -e /opt/mranduvos ]; then echo "  – uygulama güncellemesinin tamamı: MrAnduvOS kurulu, gerçek paketlere dokunmamak için atlandı"
else
  sahte curl 'exit 0'; for k in fwupdmgr git-lfs; do sahte $k 'exit 0'; done; sahte dpkg-query 'echo "install ok installed"'; sahte apt-get 'exit 0'; sahte flatpak 'exit 0'
  kos8 son-hep-guncel "$L/hep-guncel"; bak "uygulama güncellemesi bitti: yenilendi" 'yenilendi son-hep-guncel'
  sahte flatpak '[ "$1" != update ]'; kos8 son-hep-guncel "$L/hep-guncel"; bak "Flathub güncellemesi yarım: yenilenmedi" '! yenilendi son-hep-guncel'
  sahte flatpak 'exit 0'; sahte apt-get '[ "$1" != install ]'; kos8 son-hep-guncel "$L/hep-guncel"; bak "paket kurulumu yarım: yenilenmedi" '! yenilendi son-hep-guncel'
fi
rm -f "$T/sahte/"*
oyunkur() { kos8 son-oyun-guncelle python3 -B - "$L/oyun-kur" "$V/son-oyun-guncelle" "$1" <<'O'
import sys, types
yol, damga, hal = sys.argv[1:]
m = types.ModuleType("oyunkur"); exec(compile(open(yol, encoding="utf-8").read(), yol, "exec"), m.__dict__)
def bozuk(*a, **k): raise OSError("deneme")
m.DAMGA, m.SISTEM_LISTE = damga, "/yok"
m.liste_oku = lambda: {"a": {"anahtar": "a", "ad": "A"}}
m.liste_tazele = lambda oz: None
m.os.path.isdir = lambda y, g=m.os.path.isdir: True if y.startswith(m.KOK) else g(y)
m.ozetler = bozuk if hal == "agsiz" else (lambda: {"oyun-a.tar.gz": "0"})
def indir(ad, hedef=None): open(hedef, "wb").close()
m.indir = indir
if hal == "guncel": m.kur = lambda *a: False
else:
    m.KOK = m.os.path.dirname(damga)
    m.masaustu = lambda *a: None
sys.argv = ["oyun-kur", "--guncelle"]
m.main()
O
}
oyunkur guncel; bak "oyunlar güncel: yenilendi" 'yenilendi son-oyun-guncelle'
oyunkur agsiz; bak "oyunlar, internet yok: yenilenmedi" '! yenilendi son-oyun-guncelle && grep -q "ulaşılamadı" "$T/c8"'
oyunkur bozuk; bak "inen oyun dosyası bozuk: yenilenmedi" '! yenilendi son-oyun-guncelle && grep -q "denetimi tutmadı" "$T/c8"'

echo "9) İşaret dosyası yazılamasa da oyun açılıyor"
printf '#!/bin/sh\necho "$1" > "%s"\n' "$T/acilan" > "$T/sahte/mranduvos-web-ac"; printf '#!/bin/sh\necho 19001\n' > "$T/sahte/python3"; chmod +x "$T/sahte"/*
oyunac() { rm -f "$T/acilan"; MRANDUVOS_PENCERE_BEKLE="${bekleme:-20}" PATH="$T/sahte:$PATH" XDG_RUNTIME_DIR="$1" "$KOK/paketler/mranduvos-karsilama/usr/bin/mranduvos-oyun" deneme 2>/dev/null; }
bekleme=0; mkdir -p "$T/dolu/mranduvos-oyun" "$T/bos"; oyunac "$T/dolu"; bak "yazılamıyor: oyun açıldı" '[ -s "$T/acilan" ]'
oyunac "$T/bos"; bak "yazılabiliyor: oyun açıldı, işaret kondu" '[ -s "$T/acilan" ] && [ -e "$T/bos/mranduvos-oyun" ]'

# Sahte ekran: $T/pencere/<no> dosyası açık pencere, içeriği sınıfı. Chrome bu bölüm boyunca açık.
mkdir -p "$T/pencere" "$T/run/1000"; echo '"google-chrome", "Google-chrome"' > "$T/pencere/0x1"
cat > "$T/sahte/xprop" <<X
#!/bin/bash
case "\$*" in
  *-root*) echo "_NET_CLIENT_LIST(WINDOW): window id # \$(ls "$T/pencere" | paste -sd,)" ;;
  *-spy*) while [ -e "$T/pencere/\$2" ]; do sleep 0.1; done ;;
  *) echo "WM_CLASS(STRING) = \$(cat "$T/pencere/\$2")" ;;
esac
X
chmod +x "$T/sahte/xprop"; sinif='"127.0.0.1", "Google-chrome"'; R="$T/run/1000"; bekleme=20
"$T/chrome" -c 'import time; time.sleep(300)' & chrome=$!
izli() { pgrep -fc -- "^/bin/sh $KOK/[^ ]*/oyun-izle\$"; }
bagli() { [ ! -e "$R/mranduvos-oyun" ]; }
bekle() { for _ in $(seq 80); do eval "$1" && return; sleep 0.1; done; }
oyunac "$R"; olc; bak "pencere henüz yok: oyun açık sayılıyor" '[ "$uyku" = 21600 ]'
echo '"google-chrome", "Google-chrome"' > "$T/pencere/0x5"; sleep 2.5; bak "sonradan açılan sıradan Chrome penceresi oyun sanılmadı" '[ "$(izli)" = 1 ] && ! bagli'
echo "$sinif" > "$T/pencere/0x2"; bekle bagli; bak "oyun penceresi açıldı: izleyici ona bağlandı" '[ "$(izli)" = 1 ] && bagli'
olc; bak "açılış işareti kalktığı hâlde açık oyun bekleniyor" '[ "$uyku" = 21600 ]'
oyunac "$R"; sleep 1.5; bak "ikinci oyun, birincinin penceresini kendisinin sanmıyor" '[ "$(izli)" = 2 ] && ! bagli'
echo "$sinif" > "$T/pencere/0x3"; bekle bagli; rm "$T/pencere/0x2"; sleep 2; olc; bak "biri kapandı, öteki açık: bekleniyor" '[ "$uyku" = 21600 ]'
rm "$T/pencere/0x3"; bekle '[ "$(izli)" = 0 ]'; olc; bak "oyunlar kapandı, Chrome açık: beklenmiyor" '[ "$(izli)" = 0 ] && kill -0 $chrome && [ "$uyku" = 0 ]'
# İki oyun tam aynı anda: ikisi de önce 0x6'ya bağlanır; 0x6 kapanınca 0x7 hâlâ açık
oyunac "$R"; oyunac "$R"; bekle '[ "$(izli)" = 2 ]'; sleep 0.5; echo "$sinif" > "$T/pencere/.y"; cp "$T/pencere/.y" "$T/pencere/0x7"; mv "$T/pencere/.y" "$T/pencere/0x6"; bekle bagli; sleep 1.5
rm "$T/pencere/0x6"; sleep 2; olc; bak "aynı anda açılan iki oyundan biri kapandı: bekleniyor" '[ "$(izli)" -ge 1 ] && [ "$uyku" = 21600 ]'
rm "$T/pencere/0x7"; bekle '[ "$(izli)" = 0 ]'; olc; bak "ikisi de kapandı: beklenmiyor" '[ "$(izli)" = 0 ] && [ "$uyku" = 0 ]'
# Boş dosyalar bakımı ne geciktirir ne de oyunu açık gösterir
: > "$R/mranduvos-oyun.self"; : > "$R/mranduvos-oyun.999999999"; olc; bak "izleyicisi olmayan işaret dosyaları bekletmiyor" '[ "$uyku" = 0 ]'
( cd "$R" && seq -f 'mranduvos-oyun.%g' 1 10000 | xargs touch ); : > "$R/mranduvos-oyun"
t=$(date +%s%N); MRANDUVOS_EN_COK=3 "$B" "$T/is" cok "$T/k9" 0 >/dev/null; t=$(( ($(date +%s%N) - t) / 1000000 )); bak "10.000 boş işaret en çok beklemeyi uzatmıyor ($t ms)" 'grep -q "bitti cok" "$T/k9" && [ "$t" -lt 6000 ]'
find "$R" -name 'mranduvos-oyun*' -delete; rm -f "$T"/pencere/0x5
kill $chrome; wait $chrome 2>/dev/null; chrome=

echo "10) Zamanlayıcı kapanırsa Timeshift'in cron işleri geri geliyor"
Y="$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/yedek-cron"; export MRANDUVOS_KOK="$T/kok"
mkdir -p "$T/kok/etc/cron.d" "$T/kok/etc/timeshift" "$T/kok/usr/bin"; printf '#!/bin/sh\n' > "$T/kok/usr/bin/timeshift"; chmod +x "$T/kok/usr/bin/timeshift"
J="$T/kok/etc/timeshift/timeshift.json"
# shellcheck disable=SC2034  # bak içindeki eval okur
C="$T/kok/etc/cron.d"
printf '{\n "schedule_daily" : "true",\n "schedule_boot" : "true"\n}\n' > "$J"; "$Y" geri; bak "ikisi de geldi" '[ -s "$C/timeshift-boot" ] && [ -s "$C/timeshift-hourly" ]'
"$Y" al; bak "al: ikisi de kalktı" '[ -z "$(ls "$C")" ]'
printf '{ "schedule_daily":"true", "schedule_boot":"false" }\n' > "$J"; "$Y" geri; bak "açılış yedeği kapalıysa yalnız saatlik" '[ "$(ls "$C")" = timeshift-hourly ]'; "$Y" al
printf '{ "schedule_daily" : "false", "schedule_boot" : "false" }\n' > "$J"; "$Y" geri; bak "yedeği kapatan kullanıcıya geri konmuyor" '[ -z "$(ls "$C")" ]'

echo "11) Birimler sıraya bağlı"
S="$KOK/paketler/mranduvos-karsilama/lib/systemd/system"
for s in yedek guncelle oyun-guncelle; do
  bak "$s" "! grep '^ExecStart=' '$S/mranduvos-$s.service' | grep -qv bakim-sirasi"
done
bak "her iş kendi zamanını tutuyor" "[ \"\$(cat $S/mranduvos-{yedek,guncelle,oyun-guncelle}.service | grep '^ExecStart=' | grep -o -- '--damga [^ ]*' | sort -u | wc -l)\" = 4 ]"
for x in yedek:yedek-ayar guncelle:kendini-guncelle guncelle:hep-guncel oyun-guncelle:oyun-kur; do
  bak "${x#*:}: birimdeki zaman dosyası işin yenilediği dosya" "grep -qF \"\$(grep '^ExecStart=.*/${x#*:}' '$S/mranduvos-${x%%:*}.service' | sed -n 's/.*--damga \([^ ]*\).*/\1/p' | grep .)\" '$L/${x#*:}'"
done
for s in apt-daily apt-daily-upgrade; do
  bak "$s" "grep '^ExecStart=.' '$S/$s.service.d/50-mranduvos.conf' | grep -q -- 'bakim-sirasi --yalniz-sira'"
done
[ $hata = 0 ] && echo "SONUÇ: temiz" || echo "SONUÇ: hata var"; exit $hata
