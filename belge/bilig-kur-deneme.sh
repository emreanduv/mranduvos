#!/bin/bash
# Bilig kurulum denemesi: gerçek bilig-kur ve imza-dogrula, yerel sunucudan verilen taklit bir "bilig" yayınıyla.
# Dener: imzalı kurulum · güçlü → hafif geçişi (eski model silinir) · bozuk dosya reddi · imzasız yayın reddi ·
# yarım inen dosyanın kaldığı yerden tamamlanması · kapalı (model silinir) · durum çıktısı · araçların hesapları.
# Gerçek anahtar ve gerçek model kullanılmaz. Her yol geçici dizindedir; root gerekmez.
set -uo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
A="$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos"
T="$(mktemp -d)"
SUNUCU=""
temizle() { [ -n "$SUNUCU" ] && kill "$SUNUCU" 2>/dev/null; gpgconf --homedir "$T/g" --kill all >/dev/null 2>&1; rm -rf "$T"; }
trap temizle EXIT
hata=0
tamam() { echo "tamam  $*"; }
kotu() { echo "HATA   $*"; hata=$((hata + 1)); }

echo "==> Geçici anahtar ve taklit yayın"
export GNUPGHOME="$T/g"; mkdir -m 700 "$GNUPGHOME"
gpg --batch --quiet --pinentry-mode loopback --passphrase '' --quick-gen-key 'Bilig deneme' ed25519 sign never 2>/dev/null
gpg --export > "$T/anahtarlik.gpg"
Y="$T/yayin"; mkdir -p "$Y" "$T/m/motor"
printf '#!/bin/sh\necho llama-server taklit\n' > "$T/m/motor/llama-server"; chmod 755 "$T/m/motor/llama-server"
echo kitaplik > "$T/m/motor/libllama.so"
MIM="$(uname -m | sed 's/x86_64/amd64/;s/aarch64/arm64/')"
tar -C "$T/m" -cJf "$Y/bilig-motor-$MIM.tar.xz" motor
head -c 3000000 /dev/urandom > "$Y/guclu-00001-of-00002.gguf"
head -c 2000000 /dev/urandom > "$Y/guclu-00002-of-00002.gguf"
head -c 1500000 /dev/urandom > "$Y/hafif.gguf"
python3 - "$Y" "$MIM" <<'EOF'
import json, os, sys
y, mim = sys.argv[1:3]
boyut = {f: os.path.getsize(os.path.join(y, f)) for f in os.listdir(y)}
json.dump({"surum": "deneme", "motor": {mim: f"bilig-motor-{mim}.tar.xz"}, "boyut": boyut,
           "modeller": {"guclu": {"ad": "cisimcik-4b", "dosyalar": ["guclu-00001-of-00002.gguf", "guclu-00002-of-00002.gguf"]},
                        "hafif": {"ad": "Kumru-2B", "dosyalar": ["hafif.gguf"]}}},
          open(os.path.join(y, "bilig.json"), "w"))
EOF
imzala() { (cd "$Y" && sha256sum bilig.json bilig-motor-* ./*.gguf | sed 's# \./# #' > bilig-SHA256SUMS && gpg --batch --yes --quiet --detach-sign -o bilig-SHA256SUMS.sig bilig-SHA256SUMS); }
imzala
PORT=$((20000 + RANDOM % 20000))
(cd "$Y" && exec python3 -m http.server "$PORT" --bind 127.0.0.1 >/dev/null 2>&1) & SUNUCU=$!
sleep 1

export BILIG_ADRES="http://127.0.0.1:$PORT/" BILIG_KOK="$T/kok" BILIG_AYAR="$T/etc/bilig" BILIG_ISTENEN="$T/istenen/bilig"
export BILIG_DOGRULA="$A/imza-dogrula" MRANDUVOS_ANAHTARLIK="$T/anahtarlik.gpg"
# bilig-kur yalnız --durum'a root'suz izin verir; denemede (geçici dizinler) root sayılır
kur() { python3 -c "import os,runpy,sys; os.geteuid=lambda:0; sys.argv=['bilig-kur']+sys.argv[1:]; runpy.run_path('$A/bilig-kur', run_name='__main__')" "$@" 2>&1; }

echo "==> Güçlü model"
c="$(kur --kademe guclu)"; echo "$c" | tail -2
[ -f "$T/kok/model/guclu/guclu-00001-of-00002.gguf" ] && [ -f "$T/kok/model/guclu/guclu-00002-of-00002.gguf" ] \
  && tamam "güçlü modelin iki parçası kuruldu" || kotu "güçlü model kurulmadı"
[ -x "$T/kok/motor/llama-server" ] && tamam "motor kuruldu ve çalıştırılabilir" || kotu "motor yok"
python3 -c "import json,sys; b=json.load(open('$T/kok/kurulu.json')); sys.exit(0 if b['kademe']=='guclu' and b['model_yolu'].endswith('00001-of-00002.gguf') else 1)" \
  && tamam "kurulu.json doğru" || kotu "kurulu.json yanlış"
[ ! -e "$T/istenen/bilig" ] && tamam "yarım işareti kalktı" || kotu "yarım işareti kaldı"
kur --guncelle | grep -q "güncel" && tamam "ikinci çalışmada hiçbir şey inmedi" || kotu "güncel olan yeniden indi"

echo "==> Hafife geçiş"
kur --kademe hafif | tail -1
[ -f "$T/kok/model/hafif/hafif.gguf" ] && [ ! -e "$T/kok/model/guclu" ] && tamam "hafif kuruldu, güçlü silindi (yer açıldı)" || kotu "geçiş yanlış"

echo "==> Bozuk dosya"
head -c 1500000 /dev/urandom > "$Y/hafif.gguf"   # özet eski dosyanın, imza geçerli
rm -rf "$T/kok/model/hafif"; rm -f "$T/kok/kurulu.json"
c="$(kur --kademe hafif)"
echo "$c" | grep -q "denetimi tutmadı" && [ ! -e "$T/kok/model/hafif/hafif.gguf" ] && tamam "bozuk model kurulmadı" || kotu "bozuk model kuruldu: $c"
[ -e "$T/istenen/bilig" ] && tamam "yarım işareti duruyor (günlük güncelleme tamamlar)" || kotu "yarım işareti yok"

echo "==> İmzasız yayın"
imzala; rm -f "$Y/bilig-SHA256SUMS.sig"
c="$(kur --kademe hafif)"
echo "$c" | grep -q "imzasız" && [ ! -e "$T/kok/model/hafif/hafif.gguf" ] && tamam "imzasız yayın reddedildi" || kotu "imzasız yayın kuruldu: $c"
imzala

echo "==> Yarım inen dosya kaldığı yerden"
mkdir -p "$T/kok/.inis"; head -c 700000 "$Y/hafif.gguf" > "$T/kok/.inis/hafif.gguf"
kur --kademe hafif | tail -1
cmp -s "$Y/hafif.gguf" "$T/kok/model/hafif/hafif.gguf" && tamam "yarım dosya tamamlandı, model doğru" || kotu "yarım dosya bozuk tamamlandı"

echo "==> İlk açılış: önce işaret, indirme bakım sırasında"
rm -f "$T/istenen/bilig"
kur --iste >/dev/null; [ ! -e "$T/istenen/bilig" ] && tamam "kurulu iken --iste işaret koymadı" || kotu "kurulu iken işaret kondu"
mv "$T/kok/kurulu.json" "$T/kurulu.yedek"
kur --iste >/dev/null; [ -e "$T/istenen/bilig" ] && [ ! -e "$T/kok/kurulu.json" ] && tamam "--iste yalnız işaret koydu, indirmedi" || kotu "--iste yanlış"
c="$(kur --guncelle)"; [ ! -e "$T/istenen/bilig" ] && [ -e "$T/kok/kurulu.json" ] && tamam "günlük güncelleme işareti görüp kurdu" || kotu "işaretli kurulum tamamlanmadı: $c"
rm -f "$T/kurulu.yedek"
grep -q "bakim-sirasi /usr/lib/mranduvos/bilig-kur --ilk" "$A/ilk-acilis" && tamam "ilk açılış indirmesi bakım sırasında" || kotu "ilk açılış indirmesi sıraya girmiyor"

echo "==> Kapalı"
kur --kademe kapali | tail -1
[ ! -e "$T/kok/model/hafif" ] && [ ! -e "$T/kok/kurulu.json" ] && tamam "kapalı: model silindi" || kotu "kapalıda model duruyor"
python3 "$A/bilig-kur" --durum | python3 -c "import json,sys; d=json.load(sys.stdin); sys.exit(0 if d['kademe']=='kapali' and not d['kurulu'] else 1)" \
  && tamam "durum çıktısı doğru" || kotu "durum çıktısı yanlış"

echo "==> Hesap aracı ve bilgi bankası"
MRANDUVOS_PAYLASIM="$KOK/paketler/mranduvos-karsilama/usr/share/mranduvos" python3 - "$A" <<'EOF' && tamam "araçlar doğru" || kotu "araçlar yanlış"
import datetime, sys
sys.path.insert(0, sys.argv[1])
import bilig_bilgi as b
t = datetime.datetime(2026, 12, 30, 14, 0)
beklenen = {
    "1.200 liranın yüzde 15'i kaç eder?": "= 180",
    "Bugün pazartesi ise 10 gün sonra hangi gün olur?": "Perşembe",
    "347 * 12 kaç?": "= 4.164",
    "3 artı 5 çarpı 2": "= 13",
    "2 hafta sonra hangi gün": "13 Ocak 2027 Çarşamba",
}
for soru, parca in beklenen.items():
    s = " | ".join(b.araclar(soru, t))
    assert parca in s, (soru, s)
assert b.araclar("Saat 14:30'da görüşelim", t) == []
assert b.araclar("What is 18% of 1,250?", t, "en") == ["18% of 1,250 = 225"]
assert b.araclar("Doğum günüm 30.12.1989", t) == []
for soru, kaynak in {"MrAnduvOS'u nasıl güncellerim?": "Güncellemeler", "Bilgisayarım takılıyor": "Sorun raporu",
                     "PS4'ümü bağlamak istiyorum": "PlayStation"}.items():
    assert any(kaynak in k for _, k in b.ara(soru)), soru
assert "pwd" in b.ara("Uçbirimde bulunduğum klasörü nasıl görürüm?")[0][0]
y = b.yonerge("Temel.", "1.200 liranın yüzde 15'i", simdi=t)
assert "30 Aralık 2026 Çarşamba" in y and "= 180" in y
print("araçlar tamam")
import bilig_teshis as tz
rapor = """===== ekran kartlari
03:00.0 VGA compatible controller [0300]: AMD Polaris [1002:67df]
===== bellek ve disk
/dev/sda2       234G  222G   12G  95% /
===== ekran karti ve cekirdek hatalari (bu acilis)
amdgpu 0000:03:00.0: [drm] *ERROR* ring gfx timeout
===== son guncelleme
2026-12-10 06:12:01,123 INFO Packages that will be upgraded
===== kisinin son islemi
E: dpkg was interrupted, you must manually run 'dpkg --configure -a'
"""
assert tz.teshis(rapor, t) == ["apt", "gpu_sifirlama", "disk", "guncel_degil"], tz.teshis(rapor, t)
assert tz.teshis("===== MrAnduvOS\nsorun yok", t) == []
onar = open(sys.argv[1] + "/bilig-onar").read()
for anahtar in tz.BULGULAR.values():  # her önerilen tarif bilig-onar'ın listesinde olmalı
    for dil in ("tr", "en"):
        tarif = anahtar[dil][2]
        assert tarif is None or f"\n  {tarif})" in onar, tarif
print("teşhis tamam")
EOF

echo
[ "$hata" -eq 0 ] && echo "Bilig kurulum denemesi: hepsi tamam" || echo "Bilig kurulum denemesi: $hata hata"
exit "$hata"
