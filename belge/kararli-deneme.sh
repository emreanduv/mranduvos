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
g init -q; g commit -q --allow-empty -m bir; g update-ref refs/remotes/origin/main HEAD
g checkout -q -b yan; g commit -q --allow-empty -m yan; YAN="$(g rev-parse HEAD)"

# Sahte gh: yayın bilgisi $T/y/<etiket>/r.json, kararlı olan $T/latest
cat > "$T/bin/gh" <<'P'
#!/usr/bin/env python3
import fnmatch, json, os, shutil, sys
T = os.environ["DENEME"]; a = sys.argv[1:]
def yol(e): return f"{T}/y/{e}/r.json"
if a[0] == "api" and "/labels/" in a[1]:
    if os.path.exists(T + "/etiketsiz"): sys.exit("404")
    print("yayini-durdurur")
elif a[0] == "api":
    e = open(T + "/latest").read() if a[1].endswith("/latest") else a[1].rsplit("/", 1)[1]
    if not os.path.exists(yol(e)): sys.exit("404")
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
else:
    sys.exit("sahte gh bunu bilmiyor: " + " ".join(a))
P
chmod +x "$T/bin/gh"

yayin() {  # yayin <sürüm> <ön sürüm mü> <kaç saat önce> [anahtar] [commit]
  local d="$T/y/iso-$1" p; mkdir -p "$d"; echo "$1" > "$d/SURUM"
  for p in mranduvos-tema mranduvos-karsilama; do
    rm -rf "$T/p"; mkdir -p "$T/p/DEBIAN"; printf 'Package: %s\nVersion: %s\nArchitecture: all\nMaintainer: d <d@d>\nDescription: d\n' $p "$1" > "$T/p/DEBIAN/control"
    dpkg-deb --root-owner-group -b "$T/p" "$d/$p.deb" >/dev/null
  done
  (cd "$d" && sha256sum ./*.deb | sed 's| \./| |' > SHA256SUMS; printf '%064d  M-%s.iso\n' 7 "$1" > ISO-SHA256SUMS)
  for p in SHA256SUMS ISO-SHA256SUMS; do GNUPGHOME="$T/g" gpg --batch --yes --quiet -u "${4:-dogru}" --detach-sign -o "$d/$p.sig" "$d/$p"; done
  python3 - "$d/r.json" "$1" "$2" "$3" <<'P'
import datetime, json, sys
_, yol, s, on, saat = sys.argv
z = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=int(saat))
json.dump({"name": s, "prerelease": on == "evet", "published_at": z.strftime("%Y-%m-%dT%H:%M:%SZ"),
           "assets": [{"name": f"M-{s}.iso", "digest": "sha256:" + "7".zfill(64)}]}, open(yol, "w"))
P
  g tag -f "iso-$1" "${5:-refs/remotes/origin/main}" >/dev/null
}
kur() {  # her durum aynı yerden başlar: 1 kararlı, 2 denenmiş ön sürüm
  rm -rf "$T/y"; : > "$T/acik"; : > "$T/degisti"; printf iso-2027.01.01-1 > "$T/latest"
  yayin 2027.01.01-1 hayir 500; yayin 2027.01.05-2 evet "${1:-80}" "${2:-dogru}" "${3:-refs/remotes/origin/main}"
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
kur; echo 2027.01.06-3 > "$Y2/SURUM"; red "SURUM başka sürüm" "başka sürüm söylüyor" gecir 2027.01.05-2
kur 80 dogru "$YAN"; red "main'den derlenmemiş" "main'den derlenmemiş" gecir 2027.01.05-2
kur; yayin 2026.12.20-0 evet 900; red "kararlıdan eski" "yeni değil" gecir 2026.12.20-0

echo "2) Geçiş"
kur; ORTAM=(DELL_SAGLAM=true KURU=1); calis gecir 2027.01.05-2; bak "kuru deneme: geçer der, değiştirmez" 'grep -q "Kuru deneme" "$T/c" && [ ! -s "$T/degisti" ]'
ORTAM=(DELL_SAGLAM=true); calis gecir 2027.01.05-2; bak "denenen sürüm kararlı oldu" '[ $? = 0 ] && [ "$(cat "$T/latest")" = iso-2027.01.05-2 ] && grep -q "\"prerelease\": false" "$Y2/r.json"'
kur 5; ORTAM=(DELL_SAGLAM=true ACIL=true NEDEN=acil); calis gecir 2027.01.05-2; bak "acil düzeltme 72 saat beklemedi" '[ "$(cat "$T/latest")" = iso-2027.01.05-2 ]'

echo "3) Geri alma"
: > "$T/degisti"; ORTAM=(A=1); red "nedensiz geri alınmıyor" "neden yazılmalı" geri-al 2027.01.01-1
yayin 2026.12.20-0 evet 900; ORTAM=(NEDEN=bozuk); red "hiç kararlı olmamış sürüme dönülmüyor" "hiç kararlı olmamış" geri-al 2026.12.20-0
calis geri-al 2027.01.01-1; bak "eski kararlıya dönüldü, bozuk olan ön sürüme indi" '[ "$(cat "$T/latest")" = iso-2027.01.01-1 ] && grep -q "\"prerelease\": true" "$Y2/r.json"'
: > "$T/degisti"; ORTAM=(DELL_SAGLAM=true ACIL=true NEDEN=x); red "geri çekilen sürüm yeniden kararlı olamıyor" "geri çekilmişti" gecir 2027.01.05-2
[ $hata = 0 ] && echo "SONUÇ: temiz" || echo "SONUÇ: HATA VAR"
exit $hata
