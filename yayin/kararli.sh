#!/bin/bash
# Kararlı kanal (belge/KANAL.md): kararli.sh gecir <sürüm> | geri-al <sürüm>. İş akışı: kararli.yml (yalnız main).
#   gecir    denenen ön sürümü herkese açar. Dosyalara dokunulmaz: yeniden derleme ve imzalama yok.
#   geri-al  "kararlı"yı eski bir kararlı sürüme çevirir, bozuk olanı ön sürüme indirir. Yayılmayı durdurur; bozuk sürümü
#            almış bilgisayarlar için düzeltme yeni numarayla çıkmalı.
# Ortam: GH_REPO, GH_TOKEN; DELL_SAGLAM=true (Dell en az 72 saat, en az bir açılış, kayıtta sıfırlayan olay yok);
#   ACIL=true ve NEDEN (72 saat beklenmez, diğer denetimler aynı); KURU=1 yalnız denetler, hiçbir şeyi değiştirmez.
set -euo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
dur() { echo "::error::$*"; exit 1; }
ISLEM="${1:-}"; S="${2:-}"; : "${GH_REPO:?}"
[[ "$S" =~ ^[0-9]{4}\.[0-9]{2}\.[0-9]{2}-[0-9]+$ ]] || dur "Sürüm biçimi yanlış: '$S' (örnek 2027.01.04-130)"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
simdiki() { gh api "repos/$GH_REPO/releases/latest" --jq .tag_name; }
ESKI="$(simdiki)"; ESKI="${ESKI#iso-}"

gh api "repos/$GH_REPO/releases/tags/iso-$S" > "$T/r.json" || dur "iso-$S yayını yok"
al() { python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); print(eval(sys.argv[2]))' "$T/r.json" "$1"; }
ON="$(al 'r["prerelease"]')"

# İmza ve özetler: bilgisayarların kullandığı doğrulayıcı ve depodaki açık anahtarlarla
mkdir "$T/d"; gh release download "iso-$S" -D "$T/d" -p SURUM -p '*SHA256SUMS' -p '*SHA256SUMS.sig' -p '*.deb'
"$KOK/imza/anahtarlik-yap.sh" "$T/anahtarlik.gpg" 2>/dev/null
dogrula() { MRANDUVOS_ANAHTARLIK="$T/anahtarlik.gpg" "$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/imza-dogrula" "$T/d" "$@"; }
dogrula SHA256SUMS mranduvos-tema.deb mranduvos-karsilama.deb || dur "Paketlerin imzası ya da özeti tutmuyor"
dogrula ISO-SHA256SUMS || dur "ISO özetlerinin imzası tutmuyor"
[ "$(tr -d '[:space:]' < "$T/d/SURUM")" = "$S" ] || dur "SURUM dosyası başka sürüm söylüyor"
for p in mranduvos-tema mranduvos-karsilama; do [ "$(dpkg-deb -f "$T/d/$p.deb" Version)" = "$S" ] || dur "$p.deb başka sürüm"; done
# ISO'lar birkaç GB: indirilmez, GitHub'ın yüklenen dosya için tuttuğu SHA-256 imzalı özetle karşılaştırılır
python3 - "$T/r.json" "$T/d/ISO-SHA256SUMS" <<'P' || dur "ISO'lar imzalı özetle aynı değil"
import json, sys
yayin = {a["name"]: (a.get("digest") or "").removeprefix("sha256:") for a in json.load(open(sys.argv[1]))["assets"] if a["name"].endswith(".iso")}
ozet = {ad.lstrip("*"): o for o, ad in (s.split() for s in open(sys.argv[2]) if s.strip())}
print("  ISO:", ", ".join(sorted(yayin)) or "yok")
sys.exit(0 if yayin and yayin == ozet else 1)
P
C="$(git -C "$KOK" rev-list -n1 "refs/tags/iso-$S" 2>/dev/null)" || dur "iso-$S etiketi yok"
git -C "$KOK" merge-base --is-ancestor "$C" refs/remotes/origin/main || dur "iso-$S main'den derlenmemiş"
echo "✓ iso-$S: main'den, imzası ve özetleri tutuyor"

case "$ISLEM" in
  gecir)
    [ "$ON" = True ] || dur "iso-$S zaten kararlı"
    [[ "$(al 'r.get("name") or ""')" != *"geri çekildi"* ]] || dur "iso-$S bozuk çıktığı için geri çekilmişti; düzeltme yeni numarayla çıkmalı"
    dpkg --compare-versions "$S" gt "$ESKI" || dur "$S bugünkü kararlıdan ($ESKI) yeni değil"
    [ "${DELL_SAGLAM:-}" = true ] || dur "Dell'in kaydı onaylanmadı (belge/KARARLILIK.md)"
    SAAT="$(al '__import__("datetime").datetime.now(__import__("datetime").timezone.utc).timestamp()-__import__("datetime").datetime.fromisoformat(r["published_at"].replace("Z","+00:00")).timestamp()')"
    SAAT=$(( ${SAAT%.*} / 3600 ))
    if [ "${ACIL:-}" = true ]; then
      [ -n "${NEDEN:-}" ] || dur "Acil geçiş için neden yazılmalı"
      echo "::warning::Acil geçiş ($SAAT saatlik sürüm): $NEDEN"
    else
      [ "$SAAT" -ge 72 ] || dur "iso-$S yalnız $SAAT saattir yayında; 72 saat dolmadan hiçbir bilgisayarda denenmiş olamaz"
    fi
    # Etiket silinir ya da adı değişirse aşağıdaki arama hep boş döner, denetim sessizce yok olurdu
    gh api "repos/$GH_REPO/labels/yayini-durdurur" --jq .name >/dev/null || dur "Depoda 'yayini-durdurur' etiketi yok; açık hata denetlenemiyor"
    ACIK="$(gh issue list -R "$GH_REPO" --state open --label yayini-durdurur --json number --jq '[.[].number]|join(", ")')"
    [ -z "$ACIK" ] || dur "Yayını durduran açık hata var: $ACIK"
    [ -z "${KURU:-}" ] || { echo "Kuru deneme: geçirilebilir, hiçbir şey değişmedi"; exit 0; }
    gh release edit "iso-$S" --prerelease=false --latest --title "MrAnduvOS $S" ;;
  geri-al)
    [ "$ON" = False ] || dur "iso-$S hiç kararlı olmamış"
    dpkg --compare-versions "$S" lt "$ESKI" || dur "$S bugünkü kararlıdan ($ESKI) eski değil"
    [ -n "${NEDEN:-}" ] || dur "Geri almak için neden yazılmalı"
    [ -z "${KURU:-}" ] || { echo "Kuru deneme: geri alınabilir, hiçbir şey değişmedi"; exit 0; }
    gh release edit "iso-$S" --latest
    gh release edit "iso-$ESKI" --prerelease --title "MrAnduvOS $ESKI (geri çekildi)" ;;
  *) dur "Kullanım: kararli.sh gecir|geri-al <sürüm>" ;;
esac
[ "$(simdiki)" = "iso-$S" ] || dur "GitHub kararlı sürümü $S göstermiyor; elle bak"
echo "✓ Kararlı sürüm artık $S (önceki $ESKI)"
