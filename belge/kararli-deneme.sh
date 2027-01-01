#!/bin/bash
# Kararlıya geçiş denemesi (yayin/kararli.sh, belge/KANAL.md): sahte GitHub, geçici anahtar, küçük sahte paketler.
# Gerçek yayına ve gerçek anahtara dokunmaz, yetki istemez.
set -uo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
T="$(mktemp -d)"; trap 'gpgconf --homedir "$T/g" --kill all >/dev/null 2>&1; rm -rf "$T"' EXIT
hata=0
D=paketler/mranduvos-karsilama/usr/lib/mranduvos/imza-dogrula
mkdir -p "$T/depo/$(dirname $D)" "$T/bin" "$T/anahtarlar" "$T/y"; mkdir -m 700 "$T/g"
cp -r "$KOK/yayin" "$KOK/imza" "$T/depo/"; cp "$KOK/$D" "$T/depo/$D"
for a in dogru yabanci; do GNUPGHOME="$T/g" gpg --batch --quiet --pinentry-mode loopback --passphrase '' --quick-gen-key "$a" ed25519 sign never 2>/dev/null; done
GNUPGHOME="$T/g" gpg --armor --export dogru > "$T/anahtarlar/a.asc"
g() { git -C "$T/depo" -c user.name=d -c user.email=d@d "$@"; }
g init -q; mkdir -p "$T/depo/belge"; echo kur > "$T/depo/belge/kur.sh"; g add belge; g commit -q -m bir; g update-ref refs/remotes/origin/main HEAD
g checkout -q -b yan; g commit -q --allow-empty -m yan; YAN="$(g rev-parse HEAD)"

# Sahte gh: yayın bilgisi $T/y/<etiket>/r.json, kararlı olan $T/latest
cat > "$T/bin/gh" <<'P'
#!/usr/bin/env python3
import fnmatch, json, os, shutil, sys
T = os.environ["DENEME"]; a = sys.argv[1:]
def yol(e): return f"{T}/y/{e}/r.json"
if a[:2] in (["release", "edit"], ["release", "upload"]) and os.path.exists(T + "/patla"):  # n. değişiklikte GitHub hata verir
    if len(open(T + "/degisti").readlines()) + 1 == int(open(T + "/patla").read()): sys.exit("502")
if a[0] == "api" and "/labels/" in a[1]:
    if os.path.exists(T + "/etiketsiz"): sys.exit("404")
    print("yayini-durdurur")
elif a[0] == "api" and "/releases?" in a[1]:
    print(json.dumps([dict(json.load(open(yol(e))), tag_name=e) for e in sorted(os.listdir(T + "/y"), reverse=True) if e != "deneme"]))  # gerçekte de 100 yayından sonra listeden düşer
elif a[0] == "api":
    e = open(T + "/latest").read() if a[1].endswith("/latest") else a[1].rsplit("/", 1)[1]
    if e == "deneme" and os.path.exists(T + "/agsiz"): sys.exit("gh: HTTP 502")
    if not os.path.exists(yol(e)): sys.exit("gh: Not Found (HTTP 404)")
    print(e if "--jq" in a else open(yol(e)).read())
elif a[:2] == ["release", "download"]:
    for f in os.listdir(f"{T}/y/{a[2]}"):
        if f != "r.json" and any(fnmatch.fnmatch(f, a[i + 1]) for i, x in enumerate(a) if x == "-p"):
            shutil.copy(f"{T}/y/{a[2]}/{f}", a[a.index("-D") + 1])
elif a[:2] == ["issue", "list"]:
    print(open(T + "/acik").read(), end="")
elif a[:2] == ["release", "edit"]:
    r = json.load(open(yol(a[2])))
    if "--prerelease=false" in a: r["prerelease"] = False
    if "--prerelease" in a: r["prerelease"] = True
    if "--title" in a: r["name"] = a[a.index("--title") + 1]
    json.dump(r, open(yol(a[2]), "w"))
    if "--latest" in a: open(T + "/latest", "w").write(a[2])
    open(T + "/degisti", "a").write(" ".join(a) + "\n")
elif a[:2] == ["release", "upload"]:
    shutil.copy(a[3], f"{T}/y/{a[2]}/"); open(T + "/degisti", "a").write(" ".join(a) + "\n")
else:
    sys.exit("sahte gh bunu bilmiyor: " + " ".join(a))
P
chmod +x "$T/bin/gh"

yayin() {  # yayin <sürüm> <ön sürüm mü> <kaç saat önce> [anahtar] [commit]
  local d="$T/y/iso-$1" p; mkdir -p "$d"; echo "$1" > "$d/SURUM"; echo kur > "$d/kur.sh"
  for p in mranduvos-tema mranduvos-karsilama; do
    rm -rf "$T/p"; mkdir -p "$T/p/DEBIAN"; printf 'Package: %s\nVersion: %s\nArchitecture: all\nMaintainer: d <d@d>\nDescription: d\n' $p "${DEBSURUM:-$1}" > "$T/p/DEBIAN/control"
    dpkg-deb --root-owner-group -b "$T/p" "$d/$p.deb" >/dev/null
  done
  (cd "$d" && sha256sum ./*.deb | sed 's| \./| |' > SHA256SUMS; printf '%064d  M-%s.iso\n' 7 "$1" > ISO-SHA256SUMS
    [ -n "${TSVSIZ:-}" ] || printf '%064d  M-%s.paketler.tsv\n' 8 "$1" >> ISO-SHA256SUMS)
  for p in SHA256SUMS ISO-SHA256SUMS; do GNUPGHOME="$T/g" gpg --batch --yes --quiet -u "${4:-dogru}" --detach-sign -o "$d/$p.sig" "$d/$p"; done
  python3 - "$d/r.json" "$1" "$2" "$3" <<'P'
import datetime, json, os, sys
_, yol, s, on, saat = sys.argv
z = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=int(saat))
json.dump({"name": s, "prerelease": on == "evet", "published_at": z.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "assets": [{"name": f"M-{s}.iso", "digest": "sha256:" + "7".zfill(64)}] +
           ([] if os.environ.get("TSVSIZ") else [{"name": f"M-{s}.paketler.tsv", "digest": "sha256:" + "8".zfill(64)}])}, open(yol, "w"))
P
  g tag -f "iso-$1" "${5:-refs/remotes/origin/main}" >/dev/null
}
kur() {  # her durum aynı yerden başlar: 1 kararlı, 2 denenmiş ön sürüm
  rm -rf "$T/y"; : > "$T/acik"; : > "$T/degisti"; printf iso-2027.01.01-1 > "$T/latest"
  yayin 2027.01.01-1 hayir 500; yayin 2027.01.05-2 evet "${1:-80}" "${2:-dogru}" "${3:-refs/remotes/origin/main}"
  mkdir "$T/y/deneme"; echo 2027.01.05-2 > "$T/y/deneme/SURUM"; echo '{"name":"Deneme","prerelease":true,"published_at":"2026-01-01T00:00:00Z"}' > "$T/y/deneme/r.json"
}
calis() { env PATH="$T/bin:$PATH" DENEME="$T" GH_REPO=d/d MRANDUVOS_ANAHTAR_DIZIN="$T/anahtarlar" "${ORTAM[@]}" bash "$T/depo/yayin/kararli.sh" "$@" > "$T/c" 2>&1; }
red() {  # red <ad> <beklenen ileti> <işlem> <sürüm>: çıkış hatalı, ileti doğru, hiçbir şey değişmemiş
  if calis "$3" "$4"; then echo "  ✘ $1: kabul edildi"; hata=1
  elif ! grep -q "$2" "$T/c"; then echo "  ✘ $1: başka nedenle durdu: $(tail -1 "$T/c")"; hata=1
  elif [ -s "$T/degisti" ]; then echo "  ✘ $1: yayın değişti"; hata=1; else echo "  ✔ $1"; fi
}
bak() { if eval "$2"; then echo "  ✔ $1"; else echo "  ✘ $1"; tail -3 "$T/c"; hata=1; fi; }
Y2="$T/y/iso-2027.01.05-2"; ORTAM=(DELL_SAGLAM=true)

echo "1) Geçirilmemesi gerekenler"
kur; red "sürüm biçimi bozuk" "biçimi yanlış" gecir '../x'
red "olmayan sürüm" "yayını yok" gecir 2027.01.09-9
red "zaten kararlı" "zaten kararlı" gecir 2027.01.01-1
kur 71; red "72 saat dolmamış" "72 saat dolmadan" gecir 2027.01.05-2
kur; ORTAM=(DELL_SAGLAM=false); red "Dell'in kaydı onaylanmamış" "kaydı onaylanmadı" gecir 2027.01.05-2
kur 5; ORTAM=(DELL_SAGLAM=true ACIL=true); red "acil ama nedeni yok" "neden yazılmalı" gecir 2027.01.05-2
ORTAM=(DELL_SAGLAM=true)
kur; echo 12 > "$T/acik"; red "yayını durduran açık hata" "açık hata var: 12" gecir 2027.01.05-2
kur; touch "$T/etiketsiz"; red "durduran etiket depoda yok" "etiketi yok" gecir 2027.01.05-2; rm "$T/etiketsiz"
kur 80 yabanci; red "yabancı imza" "imzası ya da özeti tutmuyor" gecir 2027.01.05-2
kur; echo x >> "$Y2/mranduvos-tema.deb"; red "paket değişmiş" "imzası ya da özeti tutmuyor" gecir 2027.01.05-2
kur; echo x >> "$Y2/ISO-SHA256SUMS"; red "ISO özeti değişmiş" "ISO özetlerinin imzası" gecir 2027.01.05-2
kur; sed -i 's/sha256:0/sha256:1/' "$Y2/r.json"; red "yüklenen ISO değişmiş" "imzalı özetle aynı değil" gecir 2027.01.05-2
kur; sed -i 's/0008"/0009"/' "$Y2/r.json"; red "yüklenen paket listesi değişmiş" "imzalı özetle aynı değil" gecir 2027.01.05-2
kur; echo 2027.01.06-3 > "$Y2/SURUM"; red "SURUM başka sürüm" "başka sürüm söylüyor" gecir 2027.01.05-2
kur 80 dogru "$YAN"; red "main'den derlenmemiş" "main'den derlenmemiş" gecir 2027.01.05-2
kur; echo x >> "$Y2/kur.sh"; red "kur.sh değişmiş" "kur.sh depodakiyle" gecir 2027.01.05-2
kur; rm "$Y2/kur.sh"; red "kur.sh yayında yok" "kur.sh depodakiyle" gecir 2027.01.05-2
kur; DEBSURUM=2027.01.04-9 yayin 2027.01.05-2 evet 80; red "imzalı deb başka sürüm" "deb başka sürüm" gecir 2027.01.05-2
kur 73; yayin 2027.01.08-3 evet 72; red "1 saat sonra yenisi çıkmış 73 saatlik sürüm" "en çok 1 saat kaldı" gecir 2027.01.05-2
kur 150; yayin 2027.01.08-3 evet 60; echo 12 > "$T/acik"; red "yenisi 90 saat sonra çıkmış: bu denetim durdurmuyor" "açık hata var" gecir 2027.01.05-2
kur; yayin 2027.01.08-3 evet 20 dogru "$YAN"; echo 12 > "$T/acik"; red "ardından çıkan dal derlemesi sayılmıyor" "açık hata var" gecir 2027.01.05-2
kur 5; echo 12 > "$T/acik"; ORTAM=(DELL_SAGLAM=true ACIL=true NEDEN=x); red "acil, açık hatayı atlamıyor" "açık hata var" gecir 2027.01.05-2
kur 5; ORTAM=(DELL_SAGLAM=false ACIL=true NEDEN=x); red "acil, Dell şartını atlamıyor" "kaydı onaylanmadı" gecir 2027.01.05-2
ORTAM=(DELL_SAGLAM=true)
kur; yayin 2026.12.20-0 evet 900; red "kararlıdan eski" "yeni değil" gecir 2026.12.20-0

echo "2) Geçiş"
kur; ORTAM=(DELL_SAGLAM=true KURU=1); calis gecir 2027.01.05-2; bak "kuru deneme: geçer der, değiştirmez" 'grep -q "Kuru deneme" "$T/c" && [ ! -s "$T/degisti" ]'
ORTAM=(DELL_SAGLAM=true); calis gecir 2027.01.05-2; bak "denenen sürüm kararlı oldu" '[ $? = 0 ] && [ "$(cat "$T/latest")" = iso-2027.01.05-2 ] && grep -q "\"prerelease\": false" "$Y2/r.json"'
kur 5; ORTAM=(DELL_SAGLAM=true ACIL=true NEDEN=acil); calis gecir 2027.01.05-2; bak "acil düzeltme 72 saat beklemedi" '[ "$(cat "$T/latest")" = iso-2027.01.05-2 ]'

export TSVSIZ=1; kur; calis gecir 2027.01.05-2; bak "paket listesi olmayan eski sürüm de geçiyor" '[ "$(cat "$T/latest")" = iso-2027.01.05-2 ]'; unset TSVSIZ
echo "3) Geri alma"
D="$T/y/deneme/SURUM"
bozuk() { kur; ORTAM=(DELL_SAGLAM=true); calis gecir 2027.01.05-2; : > "$T/degisti"; ORTAM=(NEDEN=bozuk); }
geridondu() { [ "$(cat "$T/latest")" = iso-2027.01.01-1 ] && grep -q '"prerelease": true' "$Y2/r.json" && grep -q "ekildi)" "$Y2/r.json" && [ "$(cat "$D")" = 2027.01.01-1 ]; }
bozuk; ORTAM=(A=1); red "nedensiz geri alınmıyor" "neden yazılmalı" geri-al 2027.01.01-1
yayin 2026.12.20-0 evet 900; ORTAM=(NEDEN=bozuk); red "hiç kararlı olmamış sürüme dönülmüyor" "hiç kararlı olmamış" geri-al 2026.12.20-0
yayin 2027.01.09-9 hayir 1; red "daha yeni sürüme geri alınmıyor" "eski değil" geri-al 2027.01.09-9
bozuk; red "işareti olmayan kararlıya geri alma yok" "zaten kararlı" geri-al 2027.01.05-2
ORTAM=(NEDEN=bozuk KURU=1); calis geri-al 2027.01.01-1; bak "kuru deneme: geri alınabilir der, değiştirmez" '[ $? = 0 ] && grep -q "Kuru deneme" "$T/c" && [ ! -s "$T/degisti" ]'
ORTAM=(NEDEN=bozuk); calis geri-al 2027.01.01-1; bak "eski kararlıya dönüldü, bozuk ön sürüme indi, deneme kanalı da döndü" '[ $? = 0 ] && geridondu'
: > "$T/degisti"; ORTAM=(DELL_SAGLAM=true ACIL=true NEDEN=x); red "geri çekilen sürüm yeniden kararlı olamıyor" "geri çekilmişti" gecir 2027.01.05-2
for n in 1 2 3 4; do
  bozuk; echo $n > "$T/patla"; calis geri-al 2027.01.01-1
  # shellcheck disable=SC2034  # bak içinde okunuyor
  s=$?; rm "$T/patla"
  bak "$n. adımda GitHub hatası: iş kırmızı bitti" '[ $s != 0 ]'
  if [ $n -gt 1 ]; then : > "$T/degisti"; ORTAM=(DELL_SAGLAM=true ACIL=true NEDEN=x); calis gecir 2027.01.05-2; bak "  yarıda bozuk yeniden kararlı yapılamıyor" '[ $? != 0 ] && [ ! -s "$T/degisti" ]'; fi
  ORTAM=(NEDEN=bozuk); calis geri-al 2027.01.01-1; bak "  aynı komut kaldığı yerden bitirdi" '[ $? = 0 ] && geridondu'
done
bozuk; sed -i 's/"name": "2027.01.01-1"/"name": "x (geri çekildi)"/' "$T/y/iso-2027.01.01-1/r.json"; red "geri çekilmiş sürüme dönülmüyor" "ona dönülmez" geri-al 2027.01.01-1

echo "4) Denemede bozuk çıkan ve yeni denemenin sırası"
kur; ORTAM=(A=1); calis sirada; bak "bekleyen deneme varken yenisi çıkmıyor" '[ $? = 4 ] && [ ! -s "$T/degisti" ]'
red "nedensiz çekilmiyor" "neden yazılmalı" cek 2027.01.05-2
ORTAM=(NEDEN=bozuk); red "kararlı sürüm çekilmiyor" "onun için geri-al" cek 2027.01.01-1
ORTAM=(NEDEN=bozuk KURU=1); calis cek 2027.01.05-2; bak "kuru deneme çekmiyor" '[ $? = 0 ] && [ ! -s "$T/degisti" ]'
echo x >> "$Y2/SHA256SUMS"; ORTAM=(NEDEN=bozuk); calis cek 2027.01.05-2; bak "imzası bozuk deneme de çekiliyor, kanal kararlıyı gösteriyor" '[ $? = 0 ] && [ "$(cat "$D")" = 2027.01.01-1 ] && [ "$(cat "$T/latest")" = iso-2027.01.01-1 ]'
calis sirada; bak "çekilince yenisi çıkabiliyor" '[ $? = 0 ]'
kur; echo 2 > "$T/patla"; calis cek 2027.01.05-2; rm "$T/patla"; calis sirada; bak "çekme yarıda kalsa da yenisi çıkabiliyor" '[ $? = 0 ] && grep -q "geri çekilmiş" "$T/c"'
kur; ORTAM=(DELL_SAGLAM=true); calis gecir 2027.01.05-2; calis sirada; bak "kararlı olunca yenisi çıkabiliyor" '[ $? = 0 ]'
kur 119; calis sirada; bak "5 gün dolmadan yalnız bekletiyor" '[ $? = 4 ]'
kur 121; calis sirada; bak "5 günü geçen bekleyen: iş kırmızı" '[ $? = 5 ] && grep -q "::error::Deneme 2027.01.05-2" "$T/c"'
kur 5; sed -i 's/"name": "2027.01.05-2"/"name": "x (deneme, acil)"/' "$Y2/r.json"; calis sirada; bak "yeni acil düzeltme henüz unutulmuş sayılmıyor" '[ $? = 4 ]'
kur 7; sed -i 's/"name": "2027.01.05-2"/"name": "x (deneme, acil)"/' "$Y2/r.json"; calis sirada; bak "acil düzeltmenin ikinci adımı unutulunca iş kırmızı" '[ $? = 5 ] && grep -q "::error::Acil" "$T/c"'
kur; touch "$T/agsiz"; calis sirada; bak "GitHub hatası \"bekleyen yok\" sayılmıyor" '[ $? = 1 ]'
ORTAM=(NEDEN=bozuk); calis cek 2027.01.05-2; bak "GitHub hatasında çekme ✓ yazmıyor" '[ $? = 1 ]'; rm "$T/agsiz"
kur; rm "$D"; calis sirada; bak "deneme kanalı okunamayınca iş durur, sessizce geçmez" '[ $? = 1 ]'
rm "$T/y/deneme/r.json"; rmdir "$T/y/deneme"; calis sirada; bak "kanal hiç açılmamışken ilk deneme çıkabiliyor" '[ $? = 0 ]'
[ $hata = 0 ] && echo "SONUÇ: temiz" || echo "SONUÇ: HATA VAR"
exit $hata
