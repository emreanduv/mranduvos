#!/bin/bash
# İmzalı güncelleme denemesi (belge/IMZA.md, yol haritası 1 ve 2).
# Geçici iki anahtar üretir (biri doğru, biri yabancı), gerçek paketleri derler, yayını yerel bir sunucudan verir ve
# gerçek kendini-guncelle / yerel-depo / oyun-kur / imzala.sh ile şunları dener:
#   doğru imza · bozuk paket · yanlış anahtar · eksik imza · yarım inen dosya (iki türlü) · özette eksik satır ·
#   eski imzalı paketin yeni diye sunulması · imzasız eski sürümden geçiş (eski betikler) · apt'nin yerel depo imzası.
# Gerçek anahtar kullanılmaz, hiçbir anahtar diske kalıcı yazılmaz. root ister (Debian 13 kapsayıcısında: CI "imza" işi).
# MrAnduvOS kurulu bir bilgisayarda çalışmaz (kendi araçlarının üstüne yazardı).
set -uo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
[ "$(id -u)" -eq 0 ] || { echo "root olarak çalıştır"; exit 1; }
if [ -e /usr/lib/mranduvos/karsilama.py ] && [ -z "${MRANDUVOS_DENEME_ZORLA:-}" ]; then
  echo "Bu bilgisayarda MrAnduvOS kurulu; deneme yalnız kapsayıcıda çalışır."; exit 1
fi
for k in gpg gpgv curl python3 dpkg-deb sha256sum; do command -v "$k" >/dev/null || { echo "eksik: $k"; exit 1; }; done

T="$(mktemp -d)"
SUNUCU=""
# Deneme yalnız kendi koyduğunu kaldırır (kapsayıcıda önceden bu dizinler yoksa)
KALDIR=""; for d in /usr/lib/mranduvos /usr/share/mranduvos /var/lib/mranduvos; do [ -e "$d" ] || KALDIR="$KALDIR $d"; done
temizle() {
  [ -n "$SUNUCU" ] && kill "$SUNUCU" 2>/dev/null
  gpgconf --homedir "$T/g" --kill all >/dev/null 2>&1; rm -rf "$T"
  # shellcheck disable=SC2086
  [ -n "$KALDIR" ] && rm -rf $KALDIR
}
trap temizle EXIT
hata=0
tamam() { echo "tamam  $*"; }
kotu() { echo "HATA   $*"; hata=$((hata + 1)); }

echo "==> Geçici anahtarlar (yalnız bu deneme için; sonunda silinir)"
export GNUPGHOME="$T/g"; mkdir -m 700 "$GNUPGHOME"
gpg --batch --quiet --pinentry-mode loopback --passphrase '' --quick-gen-key 'Deneme dogru' ed25519 sign never 2>/dev/null
gpg --batch --quiet --pinentry-mode loopback --passphrase '' --quick-gen-key 'Deneme yabanci' ed25519 sign never 2>/dev/null
FA="$(gpg --with-colons --list-keys 'Deneme dogru' | awk -F: '/^fpr/{print $10; exit}')"
FB="$(gpg --with-colons --list-keys 'Deneme yabanci' | awk -F: '/^fpr/{print $10; exit}')"
mkdir -p "$T/anahtarlar"
gpg --armor --export "$FA" > "$T/anahtarlar/deneme.asc"
GIZLI_A="$(gpg --batch --pinentry-mode loopback --passphrase '' --armor --export-secret-keys "$FA")"
GIZLI_B="$(gpg --batch --pinentry-mode loopback --passphrase '' --armor --export-secret-keys "$FB")"
unset GNUPGHOME
export MRANDUVOS_ANAHTAR_DIZIN="$T/anahtarlar"

echo "==> Paketler (1.0 kurulu sanılan, 2.0 yeni)"
"$KOK/paketler/paketle.sh" "$T/p1" 1.0 >/dev/null || { echo "paketleme 1.0 olmadı"; exit 1; }
"$KOK/paketler/paketle.sh" "$T/p2" 2.0 >/dev/null || { echo "paketleme 2.0 olmadı"; exit 1; }
mkdir -p "$T/kok"; dpkg-deb -x "$T"/p2/mranduvos-karsilama_2.0_all.deb "$T/kok"
[ -s "$T/kok/usr/share/mranduvos/imza/anahtarlik.gpg" ] && tamam "pakette imza anahtarlığı var" || kotu "pakette anahtarlık yok"
# Yalnız denenen araçlar ve anahtarlık sisteme konur (apt ayarlarına dokunulmaz)
install -d /usr/lib/mranduvos /usr/share/mranduvos/imza
for a in kanal kendini-guncelle yerel-depo imza-dogrula oyun-kur; do install -m755 "$T/kok/usr/lib/mranduvos/$a" /usr/lib/mranduvos/; done
install -m644 "$T/kok/usr/share/mranduvos/imza/anahtarlik.gpg" /usr/share/mranduvos/imza/

# Taklit komutlar: apt-get kurmaz, yalnız çağrıldığını yazar; kurulu sürüm 1.0 sanılır
mkdir -p "$T/bin"
printf '#!/bin/sh\necho "$*" >> %s/apt.log\n' "$T" > "$T/bin/apt-get"
printf '#!/bin/sh\ncase "$*" in *Status*) echo "installed 1.0" ;; *) echo 1.0 ;; esac\n' > "$T/bin/dpkg-query"
chmod +x "$T/bin/"*
export PATH="$T/bin:$PATH"

echo "==> Yayınlar"
Y="$T/yayin"
yayin() {  # yayin <ad> <anahtar: A|B|yok> [paket dizini]
  local d="$Y/$1" p="${3:-$T/p2}"
  mkdir -p "$d"; echo 2.0 > "$d/SURUM"
  cp "$p"/mranduvos-tema_*_all.deb "$d/mranduvos-tema.deb"; cp "$p"/mranduvos-karsilama_*_all.deb "$d/mranduvos-karsilama.deb"
  ( cd "$d" && sha256sum mranduvos-tema.deb mranduvos-karsilama.deb > SHA256SUMS )
  case "$2" in
    A) MRANDUVOS_IMZA_ANAHTARI="$GIZLI_A" "$KOK/imza/imzala.sh" "$d/SHA256SUMS" >/dev/null ;;
    B) # yabancı anahtar imzala.sh'den geçemez; saldırgan kendi gpg'siyle imzalar
       GNUPGHOME="$T/g" gpg --batch --yes --quiet --pinentry-mode loopback --passphrase '' -u "$FB" --detach-sign -o "$d/SHA256SUMS.sig" "$d/SHA256SUMS" ;;
  esac
}
yayin dogru A
yayin yanlis B
yayin eksik yok
yayin bozuk A; printf 'x' >> "$Y/bozuk/mranduvos-karsilama.deb"
yayin yarim A; head -c 4000 "$Y/yarim/mranduvos-tema.deb" > "$Y/yarim/t" && mv "$Y/yarim/t" "$Y/yarim/mranduvos-tema.deb"
yayin kesik A
yayin eksiksatir A; ( cd "$Y/eksiksatir" && sha256sum mranduvos-karsilama.deb > SHA256SUMS && rm -f SHA256SUMS.sig \
  && MRANDUVOS_IMZA_ANAHTARI="$GIZLI_A" "$KOK/imza/imzala.sh" SHA256SUMS >/dev/null )
yayin eskipaket A "$T/p1"          # imzası doğru ama içindeki sürüm 1.0, duyurulan 2.0

# Yerel sunucu: "kesik" yayınında .deb'ler yarıda kesilir (bağlantı kopar)
cat > "$T/sunucu.py" <<'PY'
import http.server, os, sys
kok = sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(s, *a, **k): super().__init__(*a, directory=kok, **k)
    def log_message(s, *a): pass
    def do_GET(s):
        yol = os.path.join(kok, s.path.lstrip("/"))
        if "/kesik/" in s.path and s.path.endswith(".deb") and os.path.isfile(yol):
            veri = open(yol, "rb").read()
            s.send_response(200); s.send_header("Content-Length", str(len(veri))); s.end_headers()
            s.wfile.write(veri[: len(veri) // 2]); s.wfile.flush(); s.connection.close(); return
        return super().do_GET()
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
open(os.path.join(kok, ".port"), "w").write(str(srv.server_address[1]))
srv.serve_forever()
PY
python3 "$T/sunucu.py" "$Y" & SUNUCU=$!
for _ in $(seq 50); do [ -s "$Y/.port" ] && break; sleep 0.1; done
URL="http://127.0.0.1:$(cat "$Y/.port")"

echo "==> kendini-guncelle (yeni, imzalı)"
dene() {  # dene <yayın> <kurmalı mı: evet|hayir> <açıklama>
  : > "$T/apt.log"
  MRANDUVOS_ADRES="$URL/$1" /usr/lib/mranduvos/kendini-guncelle > "$T/cikti.log" 2>&1
  if grep -q 'install' "$T/apt.log"; then kurdu=evet; else kurdu=hayir; fi
  if [ "$kurdu" = "$2" ]; then tamam "$3"; else kotu "$3 (kurdu=$kurdu)"; sed 's/^/       /' "$T/cikti.log"; fi
}
dene dogru evet "doğru imza: kuruldu"
if grep -q -- '--allow-downgrades' "$T/apt.log"; then kotu "dönüş istenmeden eski sürüme inmeye izin verildi"; else tamam "dönüş istenmeden eski sürüme inmeye izin yok"; fi
dene bozuk hayir "bozuk paket: kurulmadı, eski sürüm kaldı"
dene yanlis hayir "yanlış anahtarla imza: kurulmadı"
dene eksik hayir "eksik imza: kurulmadı"
dene yarim hayir "yarım inen dosya (kısa dosya): kurulmadı"
dene kesik hayir "yarım inen dosya (bağlantı koptu): kurulmadı"
dene eksiksatir hayir "özette satırı olmayan paket: kurulmadı"
dene eskipaket hayir "eski imzalı paket yeni diye sunuldu: kurulmadı"
grep -q 'imzası tutmadı' <(MRANDUVOS_ADRES="$URL/yanlis" /usr/lib/mranduvos/kendini-guncelle 2>&1) \
  && tamam "kullanıcıya sebep yazılıyor (imza tutmadı)" || kotu "sebep yazılmıyor"
rm -f /usr/share/mranduvos/imza/anahtarlik.gpg
dene dogru hayir "anahtarlığı olmayan sistem hiçbir şey kurmuyor"
install -m644 "$T/kok/usr/share/mranduvos/imza/anahtarlik.gpg" /usr/share/mranduvos/imza/

echo "==> Kararlı ve deneme kanalı (belge/KANAL.md): kararlı 1.0, deneme 2.0"
yayin kararli A "$T/p1"; echo 1.0 > "$Y/kararli/SURUM"
for d in dogru yanlis eksik; do mkdir -p "$Y/k-$d/deneme"; echo 2.0 > "$Y/k-$d/deneme/SURUM"; ln -s "../$d" "$Y/k-$d/iso-2.0"; done
for d in dogru yanlis eksik; do mkdir -p "$Y/k3-$d/deneme"; echo 3.0 > "$Y/k3-$d/deneme/SURUM"; ln -s "../$d" "$Y/k3-$d/iso-3.0"; done
mkdir -p "$Y/k-kacak/deneme"; echo ../dogru > "$Y/k-kacak/deneme/SURUM"; ln -s ../dogru "$Y/k-kacak/iso-.."
export MRANDUVOS_KOK="$T/k"; mkdir -p "$T/k/etc/mranduvos" "$T/k/run"
kanal() { export MRANDUVOS_YAYIN="$URL/$1"; dene "$2" "$3" "$4"; unset MRANDUVOS_YAYIN; }
kanal k-dogru kararli hayir "ayar yok: deneme sürümü alınmıyor"
echo deneme > "$T/k/etc/mranduvos/kanal"
kanal k-dogru kararli evet "deneme kanalı: imzalı deneme sürümü kuruluyor"
kanal k-yanlis kararli hayir "deneme kanalı: yanlış anahtarla imza kurulmuyor"
kanal k-eksik kararli hayir "deneme kanalı: imzasız sürüm kurulmuyor"
kanal k-kacak kararli hayir "deneme kanalı: SURUM'daki yol karakterleri kabul edilmiyor"
for d in dogru yanlis eksik; do kanal k3-$d dogru evet "deneme sürümü bozuk ($d): kararlıdaki yeni sürüm kuruluyor"; done
printf 'deneme \r\n' > "$T/k/etc/mranduvos/kanal"; kanal k-dogru kararli evet "ayarda sondaki boşluk kanalı değiştirmiyor"
kanal k-yok dogru evet "deneme okunamıyor: kararlıdaki yeni sürüm kuruluyor"
mkdir -p "$T/k/var/lib/mranduvos"; echo 2.0 > "$T/k/var/lib/mranduvos/atlanan-surum"
kanal k-dogru kararli hayir "atlanan sürüm bir daha alınmıyor"
rm "$T/k/var/lib/mranduvos/atlanan-surum"; echo "geri 2.0" > "$T/k/var/lib/mranduvos/kararliya-donus"
kanal k-dogru kararli hayir "yarım dönüş varken deneme alınmıyor"
[ "$(cat "$T/k/var/lib/mranduvos/atlanan-surum")" = 2.0 ] && [ ! -e "$T/k/var/lib/mranduvos/kararliya-donus" ] \
  && tamam "dönüş tamamlanınca bırakılan sürüm yazıldı, işaret kalktı" || kotu "dönüş işareti tamamlanmadı"
kurulu() {  # kurulu <karşılama sürümü> [tema sürümü]
  printf '#!/bin/sh\nv=%s; case "$*" in *mranduvos-tema*) v=%s ;; esac\ncase "$*" in *Status*) echo "installed $v" ;; *) echo "$v" ;; esac\n' "$1" "${2:-$1}" > "$T/bin/dpkg-query"
}
IS="$T/k/var/lib/mranduvos/kararliya-donus"; ATLANAN="$T/k/var/lib/mranduvos/atlanan-surum"
bak() { if eval "$1"; then tamam "$2"; else kotu "$2"; sed 's/^/       /' "$T/cikti.log"; fi; }
kurulu 2.0; echo "geri 2.0" > "$IS"
kanal k-yok kararli evet "dönüş: bırakılan sürüm kuruluyken eski kararlıya iniliyor"
rm -f "$ATLANAN"; echo "geri 3.0" > "$IS"
kanal k-yok kararli hayir "dönüş bitmiş, işaret kalmış, kararlı yayın geri çekilmiş: eski sürüme inilmiyor"
bak '[ ! -e "$IS" ] && [ "$(cat "$ATLANAN")" = 3.0 ]' "biten dönüşün işareti kalktı, bırakılan sürüm yazıldı"
rm -f "$ATLANAN"; echo deneme > "$T/k/etc/mranduvos/kanal"; echo "@@" > "$IS"
kanal k-yok kararli hayir "bozuk işaret eski sürüme indirmiyor"
bak '[ ! -e "$IS" ] && [ ! -e "$ATLANAN" ] && grep -qx deneme "$T/k/etc/mranduvos/kanal"' "bozuk işaret silindi, kanal ayarı değişmedi"
printf '\0\0\n' > "$IS"; kanal k-yok kararli hayir "sıfırlarla dolmuş işaret eski sürüme indirmiyor"
bak '[ ! -e "$IS" ] && grep -qx deneme "$T/k/etc/mranduvos/kanal"' "sıfırlarla dolmuş işaret silindi"
# İki gerçek süreç: kurulum birkaç saniye sürer ve kurulu sürümü gerçekten değiştirir. Kararlı 1.0, deneme 2.0.
cat > "$T/bin/apt-get" <<S
#!/bin/sh
echo "\$*" >> $T/apt.log
case "\$*" in install*) : > $T/kuruyor; sleep 3; dpkg-deb -f mranduvos-karsilama.deb Version > $T/kurulu.yeni; mv $T/kurulu.yeni $T/kurulu ;; esac
S
printf '#!/bin/sh\nv=$(cat %s/kurulu); case "$*" in *Status*) echo "installed $v" ;; *) echo "$v" ;; esac\n' "$T" > "$T/bin/dpkg-query"
yaris() {  # yaris <kurulu sürüm> <önce başlayan> <kurulum sürerken başlayan>; komutlar: gunluk | kararli | geri
  rm -f "$IS" "$ATLANAN" "$T/kuruyor"; echo "$1" > "$T/kurulu"; echo deneme > "$T/k/etc/mranduvos/kanal"; : > "$T/apt.log"
  ( kos "$2" ) > "$T/ilk.log" 2>&1 & local p=$!
  for _ in $(seq 100); do [ -e "$T/kuruyor" ] && break; sleep 0.1; done
  ( kos "$3" ) > "$T/cikti.log" 2>&1; wait "$p"
}
kos() {
  export MRANDUVOS_ADRES="$URL/kararli" MRANDUVOS_YAYIN="$URL/k-dogru"
  if [ "$1" = gunluk ]; then /usr/lib/mranduvos/kendini-guncelle; else /usr/lib/mranduvos/kanal "$1"; fi
}
son() { [ "$(cat "$T/kurulu")" = 1.0 ] && [ ! -e "$IS" ] && [ "$(grep -c '^install' "$T/apt.log")" = "$1" ]; }  # kararlıda bitti, <n> kurulum yapıldı
yaris 1.0 gunluk kararli
bak 'son 2 && grep -qx kararli "$T/k/etc/mranduvos/kanal" && grep -q "Süren güncelleme bekleniyor" "$T/cikti.log"' "yarış: günlük güncelleme kurarken kararlı istendi, bitince kararlıya dönüldü"
K="$T/k/run/mranduvos-kendini.kilit"; bak '[ "$(stat -c %a "$K")" = 600 ]' "kilit dosyası 600: başka kullanıcı kilidi tutamaz"
chmod 644 "$K"; for k in gunluk kararli; do
  flock "$K" sleep 3 & ( export MRANDUVOS_KILIT_SN=1; sleep 0.3; kos $k ) > "$T/cikti.log" 2>&1; s=$?; wait $!
  bak '[ "$s" = 1 ] && grep -q "Süren güncelleme bitmedi" "$T/cikti.log" && [ ! -e "$IS" ] && [ "$(stat -c %a "$K")" = 600 ]' "kilit bırakılmadı ($k): çıkış 1, sebep yazıldı, açık kalan dosya 600 oldu"
done
( kos gunluk ) > "$T/cikti.log" 2>&1; bak 'son 2' "yarıştan sonraki güncelleme denemeyi geri getirmiyor"
yaris 1.0 gunluk geri
bak 'son 2 && grep -qx deneme "$T/k/etc/mranduvos/kanal" && [ "$(cat "$ATLANAN")" = 2.0 ]' "yarış: günlük güncelleme kurarken geri istendi, yeni kurulan sürüm atlandı"
yaris 2.0 kararli gunluk
bak 'son 1 && grep -qx kararli "$T/k/etc/mranduvos/kanal"' "yarış: kararlıya dönerken günlük güncelleme başladı, bekledi ve denemeyi kurmadı"
printf '#!/bin/sh\necho "$*" >> %s/apt.log\n' "$T" > "$T/bin/apt-get"
rm -f "$ATLANAN"
rm -f "$IS"; kurulu 2.0 3.0; echo kararli > "$T/k/etc/mranduvos/kanal"
ac() { : > "$T/apt.log"; MRANDUVOS_ADRES="$URL/$1" MRANDUVOS_YAYIN="$URL/k-yok" /usr/lib/mranduvos/kanal deneme > "$T/cikti.log" 2>&1; }
ac yok; bak '[ -s "$IS" ] && grep -qx kararli "$T/k/etc/mranduvos/kanal"' "paketler ayrı sürümde, internet yok: deneme açılmadı, tamamlama sonraya kaldı"
rm -f "$IS"; ac dogru; bak 'grep -q "install.*--allow-downgrades" "$T/apt.log" && [ ! -e "$IS" ] && grep -qx deneme "$T/k/etc/mranduvos/kanal"' "paketler ayrı sürümde, deneme yayını yok: önce kararlı tamamlandı, sonra deneme açıldı"
rm -f "$ATLANAN"; echo deneme > "$T/k/etc/mranduvos/kanal"
kurulu 3.0  # kurulu 3.0, kararlı 2.0
donus() {  # donus <kararlı yayın> <beklenen ileti> <işaret kalsın mı> <açıklama>
  MRANDUVOS_ADRES="$URL/$1" MRANDUVOS_YAYIN="$URL/k3-dogru" /usr/lib/mranduvos/kanal kararli > "$T/cikti.log" 2>&1
  if grep -q "$2" "$T/cikti.log" && [ "$([ -e "$IS" ] && echo evet || echo hayir)" = "$3" ] && grep -q deneme "$T/k/etc/mranduvos/kanal"; then tamam "$4"
  else kotu "$4"; sed 's/^/       /' "$T/cikti.log"; fi
}
donus yok "hiçbir ayar değişmedi" hayir "internet yok: dönüş başlamadı, ayar ve işaret değişmedi"
donus yanlis "hiçbir ayar değişmedi" hayir "kararlının imzası bozuk: dönüş başlamadı"
printf '#!/bin/sh\necho "$*" >> %s/apt.log\ncase "$*" in install*) exit 100 ;; esac\n' "$T" > "$T/bin/apt-get"
donus dogru "yarım kaldı" evet "kurulum yarıda kaldı: işaret duruyor, sonra sürecek"
donus yok "yarım kaldı" evet "yarım dönüş internetsiz de unutulmuyor"
rm -f "$IS"
printf '#!/bin/sh\necho "$*" >> %s/apt.log\n' "$T" > "$T/bin/apt-get"
printf '#!/bin/sh\ncase "$*" in *Status*) echo "installed 1.0" ;; *) echo 1.0 ;; esac\n' > "$T/bin/dpkg-query"
unset MRANDUVOS_KOK

echo "==> İmzasız eski sürümden geçiş (main'deki eski betikler, imzalı yeni yayın)"
eski() { sed "s|^ADRES=.*|ADRES=\"$URL/dogru\"|" "$KOK/belge/imza-deneme/$1" > "$T/$1"; chmod +x "$T/$1"; }
eski eski-kendini-guncelle; : > "$T/apt.log"
"$T/eski-kendini-guncelle" > "$T/cikti.log" 2>&1
grep -q 'mranduvos-karsilama.deb' "$T/apt.log" && tamam "eski kendini-guncelle imzalı yeni sürümü kuruyor" \
  || { kotu "eski kendini-guncelle yeni sürümü kuramadı"; sed 's/^/       /' "$T/cikti.log"; }
eski eski-kur.sh; : > "$T/apt.log"
( cd "$T" && sh "$T/eski-kur.sh" > "$T/cikti.log" 2>&1 )
grep -q 'mranduvos-karsilama.deb' "$T/apt.log" && tamam "eski kur.sh imzalı yeni sürümü kuruyor" || kotu "eski kur.sh kuramadı"
dpkg-deb -c "$Y/dogru/mranduvos-karsilama.deb" | grep 'imza/anahtarlik.gpg' >/dev/null \
  && tamam "geçişte gelen paket anahtarlığı getiriyor (sonraki güncelleme imzalı)" || kotu "geçiş paketi anahtarlık getirmiyor"

echo "==> yerel-depo (apt update yolu) ve apt'nin imza denetimi"
DEPO=/var/lib/mranduvos/depo
rm -rf /var/lib/mranduvos/depo /var/lib/mranduvos/depo-gpg /var/lib/mranduvos/depo-anahtar.gpg
eski eski-yerel-depo
"$T/eski-yerel-depo" >/dev/null 2>&1
[ -f "$DEPO/mranduvos-karsilama.deb" ] && tamam "eski yerel-depo imzalı yeni sürümü alıyor" || kotu "eski yerel-depo yeni sürümü alamadı"
rm -rf "$DEPO"
MRANDUVOS_ADRES="$URL/yanlis" /usr/lib/mranduvos/yerel-depo >/dev/null 2>&1
[ ! -f "$DEPO/mranduvos-karsilama.deb" ] && tamam "yerel-depo yanlış imzalı paketi almıyor" || kotu "yerel-depo yanlış imzalıyı aldı"
MRANDUVOS_ADRES="$URL/eksik" /usr/lib/mranduvos/yerel-depo >/dev/null 2>&1
[ ! -f "$DEPO/mranduvos-karsilama.deb" ] && tamam "yerel-depo imzasız paketi almıyor" || kotu "yerel-depo imzasızı aldı"
echo deneme > /etc/mranduvos/kanal 2>/dev/null || { mkdir -p /etc/mranduvos; echo deneme > /etc/mranduvos/kanal; }
MRANDUVOS_ADRES="$URL/dogru" MRANDUVOS_YAYIN="$URL/k3-yanlis" /usr/lib/mranduvos/yerel-depo >/dev/null 2>&1
[ "$(cat "$DEPO/SURUM" 2>/dev/null)" = 2.0 ] && tamam "yerel-depo: deneme sürümü bozuksa kararlıyı alıyor" || kotu "yerel-depo bozuk denemede kararlıyı almadı"
rm -rf "$DEPO" /etc/mranduvos/kanal
MRANDUVOS_ADRES="$URL/dogru" /usr/lib/mranduvos/yerel-depo >/dev/null 2>&1
[ -f "$DEPO/mranduvos-karsilama.deb" ] && [ -s "$DEPO/InRelease" ] && tamam "yerel-depo doğru imzalıyı alıp depoyu imzaladı" || kotu "yerel-depo doğru imzalıyı almadı"
if command -v /usr/bin/apt-get >/dev/null; then
  mkdir -p "$T/apt/kaynak" "$T/apt/lists/partial" "$T/apt/cache/archives/partial"
  cp "$T/kok/etc/apt/sources.list.d/mranduvos-yerel.sources" "$T/apt/kaynak/"
  if grep -qi '^Trusted:' "$T/apt/kaynak/mranduvos-yerel.sources"; then kotu "yerel depo hâlâ Trusted"; else tamam "yerel depo kaydında Trusted yok"; fi
  APT=(/usr/bin/apt-get -o Dir::Etc::SourceList=/dev/null -o Dir::Etc::SourceParts="$T/apt/kaynak" -o Dir::State::Lists="$T/apt/lists"
       -o Dir::Cache="$T/apt/cache" -o APT::Sandbox::User=root -o Debug::NoLocking=1)
  if "${APT[@]}" update > "$T/apt-u.log" 2>&1 && ! grep -qE '^(W|E):' "$T/apt-u.log" \
     && /usr/bin/apt-cache -o Dir::Etc::SourceList=/dev/null -o Dir::Etc::SourceParts="$T/apt/kaynak" -o Dir::State::Lists="$T/apt/lists" \
        -o Dir::Cache="$T/apt/cache" policy mranduvos-karsilama | grep 'Candidate: 2.0' >/dev/null; then
    tamam "apt imzalı yerel depoyu uyarısız okuyor (2.0 aday)"
  else kotu "apt yerel depoyu okuyamadı"; sed 's/^/       /' "$T/apt-u.log"; fi
  sed -i 's/^Origin: MrAnduvOS/Origin: Kurcalanmis/' "$DEPO/InRelease"
  rm -rf "$T/apt/lists"; mkdir -p "$T/apt/lists/partial"
  if "${APT[@]}" update > "$T/apt-u.log" 2>&1 && ! grep -qE '^(W|E):' "$T/apt-u.log"; then
    kotu "apt kurcalanmış yerel depoyu kabul etti"
  else tamam "apt kurcalanmış yerel depoyu reddediyor"; fi
fi

echo "==> oyun-kur (oyun paketleri)"
O="$Y/oyunlar"; mkdir -p "$O"
oyunlar() {  # oyunlar <ad> <A|B|yok>
  local d="$O/$1"; mkdir -p "$d"; echo '{"oyunlar":[]}' > "$d/oyunlar.json"; printf 'oyun' > "$d/oyun-x.tar.gz"
  ( cd "$d" && sha256sum oyun-x.tar.gz oyunlar.json > oyunlar-SHA256SUMS )
  case "$2" in
    A) MRANDUVOS_IMZA_ANAHTARI="$GIZLI_A" "$KOK/imza/imzala.sh" "$d/oyunlar-SHA256SUMS" >/dev/null ;;
    B) GNUPGHOME="$T/g" gpg --batch --yes --quiet --pinentry-mode loopback --passphrase '' -u "$FB" --detach-sign -o "$d/oyunlar-SHA256SUMS.sig" "$d/oyunlar-SHA256SUMS" ;;
  esac
}
oyunlar dogru A; oyunlar yanlis B; oyunlar eksik yok; oyunlar bozuk A; echo "0000  oyun-y.tar.gz" >> "$O/bozuk/oyunlar-SHA256SUMS"
cat > "$T/oyun.py" <<'PY'
import importlib.machinery, importlib.util, sys
y = importlib.machinery.SourceFileLoader("oyunkur", "/usr/lib/mranduvos/oyun-kur")
m = importlib.util.module_from_spec(importlib.util.spec_from_loader("oyunkur", y)); y.exec_module(m)
m.ADRES = sys.argv[1]
try:
    oz = m.ozetler(); print("kabul", len(oz))
except m.ImzaHatasi as e:
    print("ret", e)
PY
for d in "dogru kabul" "yanlis ret" "eksik ret" "bozuk ret"; do
  set -- $d
  s="$(python3 "$T/oyun.py" "$URL/oyunlar/$1/")"
  case "$s" in "$2"*) tamam "oyun-kur $1: $2" ;; *) kotu "oyun-kur $1: beklenen $2, çıkan: $s" ;; esac
done
sed "s|^ADRES = .*|ADRES = \"$URL/oyunlar/dogru/\"|" "$KOK/belge/imza-deneme/eski-oyun-kur" > "$T/eski-oyun-kur"
python3 - "$T/eski-oyun-kur" <<'PY' && tamam "eski oyun-kur imzalı yeni oyun listesini okuyor" || kotu "eski oyun-kur yeni listeyi okuyamadı"
import importlib.machinery, importlib.util, sys
y = importlib.machinery.SourceFileLoader("eski", sys.argv[1]); m = importlib.util.module_from_spec(importlib.util.spec_from_loader("eski", y)); y.exec_module(m)
sys.exit(0 if "oyun-x.tar.gz" in m.ozetler() else 1)
PY

echo "==> imzala.sh (yayın tarafı)"
echo deneme > "$T/dosya"
MRANDUVOS_IMZA_ANAHTARI="" "$KOK/imza/imzala.sh" "$T/dosya" >/dev/null 2>&1; s=$?
[ $s -eq 3 ] && [ ! -e "$T/dosya.sig" ] && tamam "anahtar yokken imzalamıyor (çıkış 3)" || kotu "anahtarsız imzala.sh çıkışı $s"
MRANDUVOS_IMZA_ANAHTARI="$GIZLI_B" "$KOK/imza/imzala.sh" "$T/dosya" >/dev/null 2>&1; s=$?
[ $s -ne 0 ] && [ ! -e "$T/dosya.sig" ] && tamam "anahtarlıkta olmayan anahtarla imzalamıyor" || kotu "yabancı anahtarla imzaladı"
MRANDUVOS_IMZA_ANAHTARI="$GIZLI_A" "$KOK/imza/imzala.sh" "$T/dosya" >/dev/null 2>&1 && \
  GNUPGHOME="$T/g" gpgv --keyring "$T/kok/usr/share/mranduvos/imza/anahtarlik.gpg" "$T/dosya.sig" "$T/dosya" >/dev/null 2>&1 \
  && tamam "doğru anahtarla imza, bilgisayarın anahtarlığıyla doğrulanıyor (ISO özeti de böyle)" || kotu "imza doğrulanamadı"
cp "$T/anahtarlar/deneme.asc" "$T/gizli.asc"; GNUPGHOME="$T/g" gpg --batch --pinentry-mode loopback --passphrase '' --armor --export-secret-keys "$FA" >> "$T/gizli.asc"
mkdir -p "$T/sizinti"; cp "$T/gizli.asc" "$T/sizinti/"
MRANDUVOS_ANAHTAR_DIZIN="$T/sizinti" "$KOK/imza/anahtarlik-yap.sh" "$T/x.gpg" >/dev/null 2>&1 \
  && kotu "gizli anahtar içeren .asc pakete alındı" || tamam "gizli anahtar içeren .asc pakete alınmıyor"

echo "imza-deneme hata=$hata"
exit $((hata > 0))
