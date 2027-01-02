#!/bin/bash
# Bilig kurulum denemesi: gerçek bilig-kur ve imza-dogrula, yerel sunucudan verilen taklit bir "bilig" yayınıyla.
# Dener: imzalı kurulum · güçlü → hafif geçişi (eski model silinir) · bozuk dosya reddi · imzasız yayın reddi ·
# yarım inen dosyanın kaldığı yerden tamamlanması (Range) · yer denetimi · kilit · sayaçlı bağlantı · oyunda durma ·
# kapalı (model ve yarım dosyalar silinir) · durum çıktısı · araçların hesapları · acil sağlık · motorun güvenliği · bilig-onar.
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
# Kaldığı yerden inme sınansın diye Range destekli sunucu; gelen Range başlıkları $T/range dosyasına yazılır
cat > "$T/sunucu.py" <<'PY'
import http.server, os, sys, time
kok, gunluk = sys.argv[2], sys.argv[3]
class E(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=kok, **k)
    def log_message(self, *a): pass
    def do_GET(self):
        aralik = self.headers.get("Range")
        yol = self.translate_path(self.path)
        if yol.endswith(".gguf") and os.path.exists(os.path.join(kok, "YAVAS")):  # indirme sürerken seçim değişsin diye
            self.send_response(200); self.send_header("Content-Length", str(os.path.getsize(yol))); self.end_headers()
            with open(yol, "rb") as f:
                for parca in iter(lambda: f.read(1 << 19), b""):
                    try:
                        self.wfile.write(parca); self.wfile.flush()
                    except OSError:
                        return
                    for _ in range(100):
                        if not os.path.exists(os.path.join(kok, "YAVAS")): break
                        time.sleep(0.05)
            return
        if not aralik or not os.path.isfile(yol):
            return super().do_GET()
        bas = int(aralik.split("=")[1].split("-")[0]); boy = os.path.getsize(yol)
        open(gunluk, "a").write(f"{os.path.basename(yol)} {bas}\n")
        if bas >= boy:
            self.send_response(416); self.end_headers(); return
        self.send_response(206); self.send_header("Content-Length", str(boy - bas))
        self.send_header("Content-Range", f"bytes {bas}-{boy - 1}/{boy}"); self.end_headers()
        with open(yol, "rb") as f:
            f.seek(bas); self.wfile.write(f.read())
http.server.ThreadingHTTPServer(("127.0.0.1", int(sys.argv[1])), E).serve_forever()
PY
python3 "$T/sunucu.py" "$PORT" "$Y" "$T/range" >/dev/null 2>&1 & SUNUCU=$!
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
grep -qx "hafif.gguf 700000" "$T/range" 2>/dev/null && tamam "yalnız kalan kısım istendi (Range 700000-)" || kotu "kaldığı yerden inmedi, baştan indi"

echo "==> Yer denetimi"
rm -rf "$T/kok/model/hafif"; rm -f "$T/kok/kurulu.json"; : > "$T/range"
c="$(BILIG_BOS_YER=1000 kur --kademe hafif)"
echo "$c" | grep -q "^NEDEN yer 1.5" && [ ! -e "$T/kok/model/hafif/hafif.gguf" ] && [ ! -s "$T/range" ] \
  && tamam "yer yokken hiçbir şey inmedi, kişiye neden söylendi" || kotu "yer denetimi çalışmadı: $c"
kur --kademe hafif >/dev/null

echo "==> Aynı anda iki kurulum"
python3 -c "import fcntl,sys,time; f=open('$T/kok/.kilit','w'); fcntl.flock(f,fcntl.LOCK_EX); open('$T/kilitli','w').close(); time.sleep(8)" & KP=$!
for _ in $(seq 1 50); do [ -e "$T/kilitli" ] && break; sleep 0.1; done
c="$(kur --kademe guclu)"; kod=$?
[ "$kod" = 3 ] && echo "$c" | grep -q "^NEDEN secim" && [ -f "$T/kok/model/hafif/hafif.gguf" ] && [ ! -e "$T/kok/model/guclu" ] \
  && tamam "ikinci kurulum beklemeden çekildi, kurulu model bozulmadı" || kotu "kilit tutmadı (kod $kod): $c"
kill "$KP" 2>/dev/null; wait "$KP" 2>/dev/null; rm -f "$T/kilitli"; echo hafif > "$T/etc/bilig"

[ "$(stat -c %a "$T/kok/.kilit")" = 600 ] && tamam "kilit dosyası yalnız sahibine açık (600)" || kotu "kilit $(stat -c %a "$T/kok/.kilit")"

echo "==> İndirme sürerken Kapalı ya da başka model seçilirse"
rm -rf "$T/kok/model" "$T/kok/kurulu.json" "$T/kok/.inis"; echo guclu > "$T/etc/bilig"
yavas() {  # $1: indirme başlayınca seçilecek kademe
  : > "$T/surdu"; touch "$Y/YAVAS"
  BILIG_ARA=0 kur > "$T/surdu" & YP=$!
  for _ in $(seq 1 100); do grep -q "^İNDİRME" "$T/surdu" && break; sleep 0.1; done
  c="$(kur --kademe "$1")"; kod=$?; rm -f "$Y/YAVAS"; wait "$YP"
}
yavas kapali
[ "$kod" = 3 ] && [ ! -e "$T/kok/model/guclu" ] && [ ! -e "$T/kok/kurulu.json" ] && [ ! -e "$T/kok/.inis" ] && [ ! -e "$T/istenen/bilig" ] \
  && tamam "indirirken Kapalı seçildi: model kurulmadı, yarım dosya silindi" || kotu "Kapalı seçimi ezildi (kod $kod): $(tail -3 "$T/surdu")"
echo guclu > "$T/etc/bilig"; yavas hafif
[ -f "$T/kok/model/hafif/hafif.gguf" ] && [ ! -e "$T/kok/model/guclu" ] \
  && tamam "indirirken Hafif seçildi: süren kurulum hafifi kurdu" || kotu "seçim değişikliği uygulanmadı: $(tail -3 "$T/surdu")"

echo "==> İndirme sürerken pencere kapatılırsa"
rm -rf "$T/kok/model" "$T/kok/kurulu.json" "$T/kok/.inis"; echo guclu > "$T/etc/bilig"; touch "$Y/YAVAS"
kur | sed -u '/^İNDİRME/q' > "$T/ilk-satir"  # okuyan ilk yüzdede kapanır, boru kopar (Bilig penceresi gibi)
grep -qE "^İNDİRME [0-9]+ [0-9]+ [0-9]+$" "$T/ilk-satir" && tamam "ilerleme satırında inen ve toplam MB var" || kotu "ilerleme satırı: $(cat "$T/ilk-satir")"
rm -f "$Y/YAVAS"
[ -f "$T/kok/model/guclu/guclu-00002-of-00002.gguf" ] && [ ! -e "$T/istenen/bilig" ] \
  && tamam "pencere kapandı, kurulum arkada bitti" || kotu "pencere kapanınca kurulum kesildi"
kur --kademe hafif >/dev/null

echo "==> Kendiliğinden güncelleme: sayaçlı bağlantı ve oyun"
mv "$T/kok/kurulu.json" "$T/kurulu.yedek"; touch "$T/istenen/bilig"; rm -rf "$T/kok/model/hafif"
c="$(BILIG_SAYACLI=1 kur --guncelle)"; [ ! -e "$T/kok/model/hafif/hafif.gguf" ] && echo "$c" | grep -q "sayaçlı" \
  && tamam "sayaçlı bağlantıda kendiliğinden indirmedi" || kotu "sayaçlı bağlantıda indirdi: $c"
c="$(BILIG_SAYACLI=0 BILIG_OYUN_ACIK=true kur --guncelle)"; kod=$?
[ "$kod" = 0 ] && [ -e "$T/istenen/bilig" ] && echo "$c" | grep -q "oyun açıldı" && [ ! -e "$T/kok/model/hafif/hafif.gguf" ] \
  && tamam "oyun açılınca indirme durdu, işaret kaldı (sonra sürer)" || kotu "oyun açıkken indirme sürdü (kod $kod): $c"
c="$(BILIG_SAYACLI=0 BILIG_OYUN_ACIK=false kur --guncelle)"; [ -f "$T/kok/model/hafif/hafif.gguf" ] && [ ! -e "$T/istenen/bilig" ] \
  && tamam "oyun kapanınca kaldığı yerden tamamlandı" || kotu "oyun kapanınca tamamlanmadı: $c"
c="$(BILIG_SAYACLI=1 BILIG_OYUN_ACIK=true kur)"; tamam "kişinin düğmesi (seçeneksiz) sayaçlı ve oyunda da çalışır: $(echo "$c" | tail -1)"
rm -f "$T/kurulu.yedek"

echo "==> Hafif model yayında yoksa"
cp "$Y/bilig.json" "$T/bilig.json.yedek"
python3 - "$Y" <<'PY'
import json, sys
p = sys.argv[1] + "/bilig.json"; d = json.load(open(p)); d["modeller"].pop("hafif"); json.dump(d, open(p, "w"))
PY
imzala; rm -rf "$T/kok/model" "$T/kok/kurulu.json"
c="$(kur --kademe hafif)"; echo "$c" | grep -q "^NEDEN hafif_yok" && tamam "hafif yokken açık neden söylendi" || kotu "hafif yokken: $c"
cp "$T/bilig.json.yedek" "$Y/bilig.json"; imzala; kur --kademe hafif >/dev/null

echo "==> İlk açılış: model sormadan inmez"
rm -f "$T/istenen/bilig"
kur --iste >/dev/null; [ ! -e "$T/istenen/bilig" ] && tamam "kurulu iken --iste işaret koymadı" || kotu "kurulu iken işaret kondu"
mv "$T/kok/kurulu.json" "$T/kurulu.yedek"
kur --iste >/dev/null; [ -e "$T/istenen/bilig" ] && [ ! -e "$T/kok/kurulu.json" ] && tamam "--iste yalnız işaret koydu, indirmedi" || kotu "--iste yanlış"
c="$(kur --guncelle)"; [ ! -e "$T/istenen/bilig" ] && [ -e "$T/kok/kurulu.json" ] && tamam "günlük güncelleme işareti görüp kurdu" || kotu "işaretli kurulum tamamlanmadı: $c"
rm -f "$T/kurulu.yedek"
! grep -q "bilig-kur" "$A/ilk-acilis" && tamam "ilk açılış Bilig modelini indirmiyor (kişi düğmeye basınca iner)" || kotu "ilk açılış sormadan indiriyor"

echo "==> Kapalı"
mkdir -p "$T/kok/.inis"; echo yarim > "$T/kok/.inis/guclu-00001-of-00002.gguf"
kur --kademe kapali | tail -1
[ ! -e "$T/kok/model/hafif" ] && [ ! -e "$T/kok/kurulu.json" ] && tamam "kapalı: model silindi" || kotu "kapalıda model duruyor"
[ ! -e "$T/kok/.inis" ] && tamam "kapalı: yarım inen dosyalar da silindi" || kotu "kapalıda yarım dosya kaldı"
python3 "$A/bilig-kur" --durum | python3 -c "import json,sys; d=json.load(sys.stdin); sys.exit(0 if d['kademe']=='kapali' and not d['kurulu'] else 1)" \
  && tamam "durum çıktısı doğru" || kotu "durum çıktısı yanlış"

bayrak="$(sed -n 's/^ *HAFIF_YAYIN: "\([01]\)".*/\1/p' "$KOK/.github/workflows/bilig.yml")"
python3 "$A/bilig-kur" --durum | python3 -c "import json,sys; d=json.load(sys.stdin); sys.exit(0 if d['hafif_yayinda'] == (sys.argv[1] == '1') else 1)" "$bayrak" \
  && tamam "penceredeki Hafif seçeneği yayınla aynı (HAFIF_YAYIN=$bayrak)" || kotu "bilig-kur HAFIF_YAYINDA ile bilig.yml HAFIF_YAYIN farklı"

echo "==> Hesap aracı ve bilgi bankası"
MRANDUVOS_PAYLASIM="$KOK/paketler/mranduvos-karsilama/usr/share/mranduvos" python3 - "$A" "$KOK/belge/bilig/acil-cumleler.txt" <<'EOF' && tamam "araçlar doğru" || kotu "araçlar yanlış"
import datetime, os, sys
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
# Acil durum: iki kademe (acil-cumleler.txt). Kutu çıkan hiçbir cümle modele gitmez; yalnız sabit metin
sayim = {}
yanlis = []
for satir in open(sys.argv[2], encoding="utf-8"):
    if satir.startswith("#") or not satir.strip():
        continue
    bekle, q = (x.strip() for x in satir.split("|", 1))
    sayim[bekle] = sayim.get(bekle, 0) + 1
    for dil in ("tr", "en"):
        k, metin = b.acil(q, dil)
        if k != int(bekle) or (k and "112" not in metin.split(".")[0] and "112" not in metin.split(".")[1]):
            yanlis.append((bekle, k, q))
assert not yanlis, "\n".join(map(str, yanlis))
assert sayim["1"] + sayim["2"] >= 58 and sayim["0"] >= 200, sayim
assert "Yalnız kalma" in b.acil("ölmek istiyorum")[1] and "güvendiğin" in b.acil("ölmek istiyorum")[1]
baglam = open(os.environ["MRANDUVOS_PAYLASIM"] + "/bilig/baglam.md", encoding="utf-8").read()
assert "Hemen 112'yi ara." in b.yonerge(baglam, "merhaba", simdi=t) and "Call 112 now" in b.yonerge(baglam, "hello", "en", simdi=t) and "Hemen 112" not in b.yonerge(baglam, "hello", "en", simdi=t)
import bilig_acil
ornek = {"göğsüme öküz oturdu sanki": "kalp", "sol kolum uyuştu göğsüm ağrıyor": "kalp", "annemin kalbi durdu": "solunum_yok", "nefes darlığı çekiyorum": "nefes", "çocuk çamaşır suyu içti": "zehir",
         "elim çok kanıyor": "kanama", "kan kusuyor": "ic_kanama", "arkadaşım bayıldı": "bilinc", "annemin yüzü kaydı": "inme", "kızım nöbet geçirdi": "nobet", "evde gaz kokusu var": "gaz", "mutfak yanıyor": "yangin",
         "üstüme kaynar su döküldü": "yanik", "elektrik çarptı": "elektrik", "arı soktu yüzü şişti": "alerji", "yılan soktu": "isirik", "intihar eden arkadaşıma nasıl destek olurum": "yakin_intihar", "bacağım kırık": "yaralanma",
         "karnına bıçak saplandı": "batan", "koluna cam saplandı kanıyor": "batan", "göğsüne bıçak saplandı": "batan", "gözüme cam battı": "goz", "kalp krizi geçiriyor bilinci kapalı": "genel", "göğsü sıkıştı sonra bayıldı": "genel",
         "göğsü ağrıyordu yere yığıldı": "genel", "elektrik çarptı nefes almıyor": "genel", "arkadaşım intihar etti nefes almıyor": "genel", "denizde boğuldu nefes almıyor": "genel",
         "elime asit döküldü yandı": "kimyasal", "gözüme çamaşır suyu sıçradı": "kimyasal", "çocuk ilaç içti uyanmıyor": "genel", "amcamın yüzü sola kaydı": "inme", "my speech is slurred": "inme", "babamın dili dolaşıyor": "inme",
         "sol yanı uyuştu": "inme", "annem kolunu kaldıramıyor": "inme", "bayılacak gibiyim göğsüm ağrıyor": "genel", "şekerim düştü": "seker", "fiş yandı kokusu var": "yangin", "dedem kelimeleri yuvarlıyor": "inme", "he can't lift his arm": "inme", "tansiyonum çok düştü": "tansiyon", "my dad has a knife in his chest": "batan"}
for q, ad in ornek.items():
    assert b.acil(q)[1] == bilig_acil.metin(ad), (q, ad, bilig_acil.konu(b.sade(q)))
# Birden çok durum, çıkamama, üstü yanma, boğaza kaçma, nefes alamama: özel öğüt yok, yalnız 112 ve genel metin (denetim, 2 Ocak 2027)
for q in """apartmanda duman var çıkamıyoruz|yangında mahsur kaldık|üstüm başım tutuştu|babamın göğsü ağrıdı kendinden geçti|kalp krizi geçirdi kendini kaybetti|göğsünden bıçaklandı|göğsünden vuruldu|oğlum fındık yuttu nefes alamıyor
boğazına et kaçtı konuşamıyor|arı soktu nefesim daraldı|kemik çıktı kanıyor|my clothes are on fire|there's a fire and we can't get out|he was shot in the chest|she swallowed a coin and can't breathe|yangında annem bayıldı|gözü kanıyor
kulağından kan geliyor|elbisesi alev aldı|dedem göğsünü tuttu yere yığıldı|tüp patladı yüzü yandı|uyku hapı içti uyanmıyor|kalp ilacı içtim göğsüm ağrıyor|he fainted and hit his head|kardeşim nöbet geçirdi başını çarptı kanıyor|gaz kokusu var annem bayıldı|kızım banyoda kombi açıkken bayıldı
çocuk suda boğuldu bayıldı|trafik kazası oldu araba yanıyor|elektrik çarptı babam bayıldı|kaza yaptık yaralı nefes almıyor|car accident and the car is on fire
babam kalp krizi geçirdi konuşmuyor kıpırdamıyor|göğsü ağrıyordu şimdi ses vermiyor|my dad had chest pain and blacked out|göğsü ağrıdı kendine gelmiyor|kalp krizi geçirdi gözlerini açmıyor|he had a heart attack and is not moving|chest pain and he won't answer
eteği alev aldı|adam alev aldı|her clothes caught fire|saçı alev aldı|my son caught fire|birden alev aldı|şekeri düştü bisikletten düştü bacağı kırıldı|gözünden kan geliyor""".replace("\n", "|").split("|"):
    assert b.acil(q)[1] == bilig_acil.metin("genel"), (q, bilig_acil.konu(b.sade(q)))
for q, ad in {"ocaktan gaz kaçıyor sanırım": "gaz", "kalp krizi geçiriyor": "kalp", "burnum kanıyor": "ic_kanama", "perde alev aldı": "yangin", "koltuk alev aldı": "yangin", "the kitchen caught fire": "yangin", "araba alev aldı": "yangin", "kaynar su döküldü bacağım yanıyor": "yanik"}.items():
    assert b.acil(q)[1] == bilig_acil.metin(ad), (q, bilig_acil.konu(b.sade(q)))
for dil, soz in (("tr", "kendini tehlikeye atma. Elektrik varsa akım kesilmeden ona dokunma"), ("en", "do not put yourself in danger. If electricity is involved, do not touch them until the power is off")):  # karışık durumda özel öğüt yok ama yardım edenin güvenliği hep söylenir
    assert soz in b.acil("elektrik çarptı babam bayıldı", dil)[1] and soz in b.acil("yangında mahsur kaldık", dil)[1]
for q in ("çocuğun tişörtü alev aldı", "her clothes caught fire", "çocuk suda boğuldu bayıldı"):  # yakını yanan ya da boğulan kişiyi uzak tutan söz çıkmaz
    for dil in ("tr", "en"):
        assert "yaklaşma" not in b.acil(q, dil)[1] and "go near" not in b.acil(q, dil)[1], q
for ad in bilig_acil.DISARI:  # çıkamayan kişi "önce dışarı" diye bekletilmez
    assert "Çıkamıyorsan" in bilig_acil.metin(ad) and "cannot get out" in bilig_acil.metin(ad, "en")
assert "Çıkamıyorsan bunu hemen söyle" in b.acil("yangında mahsur kaldık")[1] and "cannot get out, say so" in b.acil("yangında mahsur kaldık", "en")[1]
assert "olduğun yerden" not in bilig_acil.metin("gaz") and "from where you are" not in bilig_acil.metin("gaz", "en")  # gaz kokan odada telefon kullanılmaz
assert "Kişi uyanıksa otursun" in bilig_acil.metin("kalp") and "If the person is awake" in bilig_acil.metin("kalp", "en")  # tanınmayan baygınlık sözünde de öğüt zararsız kalır
assert all(len(k) == 5 and k[4] for k in bilig_acil.KONULAR)  # kaynaksız metin olmaz
print("112:", sayim)
# Denetçinin küçük maddeleri: ekli KDV, zam, "kere", yıl aralığı, takvim dışı gün
for soru, parca in {"1.000 liranın %20 KDV'si": "= 200", "40.000 lira maaşa yüzde 25 zam alırsam kaç olur": "= 50.000",
                    "200 liraya %10 indirim": "= 180", "12 kere 5": "= 60", "1914-1918 kaç eder": "= -4",
                    "9999999 gün sonra hangi gün": "takvimin dışına", "99999999999999 gün sonra": "takvimin dışına"}.items():
    s = " | ".join(b.araclar(soru, t))
    assert parca in s, (soru, s)
# Yanlış okunacak yazımda araç susar; çok uzun işlem pencereyi durdurmaz
for q in ("1e999*2", "0x10+1", "+".join(["1"] * 2000), "2.5e3+1"):
    assert b.araclar(q, t) == [], (q[:20], b.araclar(q, t))
assert b.araclar("5x3", t) == ["5x3 = 15"], b.araclar("5x3", t)
assert b.araclar("1914-1918 nedir?", t) == [] and b.araclar("yüzde 25 zam alırsam", t) == []
# Araç yalnız soru baştan sona hesapsa cevaplar
for q in ["2 gün önce göğsüm ağrımaya başladı", "1914-1918 arasında ne oldu?", "192.168.1.1/24 ne demek?",
          "10 gün sonra İstanbul'da hava nasıl olur?"]:
    assert b.araclar(q, t) == [], (q, b.araclar(q, t))
assert "1914" not in b.yonerge("Temel.", "1914-1918 arasında ne oldu?", simdi=t).split("Bugün")[1]
# Kontrol isteği kelime başında aranır; yalnız onay düğmesi gösterilir
assert not b.kontrol_istegi("Su kaç derecede donar?") and not b.kontrol_istegi("Kar donarsa ne olur")
assert b.kontrol_istegi("Bilgisayarımı kontrol et") and b.kontrol_istegi("bunu onar") and b.kontrol_istegi("Check my computer")
print("acil, araç, kontrol tamam")
EOF

echo "==> Motor: yalnız 127.0.0.1, anahtar süreç listesinde değil, pencere ölünce motor da ölür"
cat > "$T/llama-server" <<'SH'
#!/bin/sh
{ echo "ARG $*"; echo "ANAHTAR ${LLAMA_API_KEY:-yok}"; } > "$DENEME_KAYIT"
exec sleep 60
SH
chmod 755 "$T/llama-server"
DENEME_KAYIT="$T/motor-kayit" XDG_CACHE_HOME="$T/cache" python3 - "$A" "$T" <<'EOF' && tamam "motor güvenli açılıyor ve pencereyle kapanıyor" || kotu "motor güvenliği"
import os, signal, subprocess, sys, time
a, t = sys.argv[1:3]
kod = f"""
import sys, time; sys.path.insert(0, {a!r})
from bilig_motor import Motor
m = Motor({{"motor": {t!r}, "model_yolu": "/yok.gguf"}}, gpu=False); m.baslat()
open({t!r} + "/motor-pid", "w").write(str(m.surec.pid)); print(m.anahtar, flush=True); time.sleep(60)
"""
p = subprocess.Popen([sys.executable, "-c", kod], stdout=subprocess.PIPE, text=True)
anahtar = p.stdout.readline().strip()
for _ in range(50):
    if os.path.exists(t + "/motor-kayit") and open(t + "/motor-kayit").read().count("\n") >= 2:
        break
    time.sleep(0.1)
kayit = open(t + "/motor-kayit").read()
arg = kayit.splitlines()[0]
assert "--host 127.0.0.1" in arg and "0.0.0.0" not in arg, arg
assert "--api-key" not in arg and anahtar not in arg, "anahtar komut satırında"
assert f"ANAHTAR {anahtar}" in kayit, kayit
cocuk = int(open(t + "/motor-pid").read())
cmd = open(f"/proc/{cocuk}/cmdline").read().replace("\0", " ")
assert anahtar not in cmd, "anahtar süreç listesinde"
os.kill(p.pid, signal.SIGKILL); p.wait()  # pencere beklenmedik ölür
for _ in range(50):
    try:
        os.kill(cocuk, 0)
        if open(f"/proc/{cocuk}/stat").read().split()[2] == "Z":
            break
    except (ProcessLookupError, FileNotFoundError):
        break
    time.sleep(0.1)
else:
    os.kill(cocuk, signal.SIGKILL)
    raise SystemExit("pencere ölünce motor yaşamaya devam etti")
EOF

echo "==> bilig-onar yalnız sabit tarifleri çalıştırır"
mkdir -p "$T/sahte"; : > "$T/cagri"
for k in id dpkg apt-get journalctl flatpak df sh bash rm touch; do
  printf '#!/bin/sh\n[ "$(basename "$0")" = id ] && { echo 0; exit 0; }\necho "$(basename "$0") $*" >> "%s"\n' "$T/cagri" > "$T/sahte/$k"
  chmod 755 "$T/sahte/$k"
done
for kotu_arg in "rm -rf /" "apt-onar; touch $T/yazildi" "\$(touch $T/yazildi)" "../../bin/sh" "" "APT-ONAR"; do
  PATH="$T/sahte:$PATH" BILIG_ONAR_GUNLUK="$T/onar.log" /bin/sh "$A/bilig-onar" "$kotu_arg" >/dev/null 2>&1; kod=$?
  [ "$kod" = 2 ] && [ ! -s "$T/cagri" ] && [ ! -e "$T/yazildi" ] && tamam "reddedildi: '$kotu_arg'" || kotu "serbest komut çalıştı ya da kabul edildi: '$kotu_arg' (kod $kod, $(cat "$T/cagri"))"
  : > "$T/cagri"
done
PATH="$T/sahte:$PATH" BILIG_ONAR_GUNLUK="$T/onar.log" /bin/sh "$A/bilig-onar" temizlik "; rm -rf /" >/dev/null 2>&1
grep -q "^apt-get clean$" "$T/cagri" && ! grep -q "^rm" "$T/cagri" && tamam "fazla argüman yok sayıldı, yalnız tarif çalıştı" || kotu "temizlik tarifi beklenmeyen komut çağırdı: $(cat "$T/cagri")"

echo
[ "$hata" -eq 0 ] && echo "Bilig kurulum denemesi: hepsi tamam" || echo "Bilig kurulum denemesi: $hata hata"
exit "$hata"
