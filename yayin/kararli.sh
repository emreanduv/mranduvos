#!/bin/bash
# Kararlı kanal (belge/KANAL.md): kararli.sh gecir|geri-al|cek <sürüm> | sirada. İş akışı: kararli.yml (yalnız main).
#   gecir    denenen ön sürümü herkese açar. Dosyalara dokunulmaz: yeniden derleme ve imzalama yok.
#   geri-al  "kararlı"yı eski bir kararlı sürüme çevirir, bozuk olanı ön sürüme indirir. Yayılmayı durdurur; bozuk sürümü
#            almış bilgisayarlar için düzeltme yeni numarayla çıkmalı. Yarıda kalırsa aynı komut kaldığı yerden bitirir.
#   cek      denemede bozuk çıkan ön sürümü geri çeker: kararlı yapılamaz, deneme kanalı kararlıyı gösterir.
#   sirada   yeni deneme çıkabilir mi? Önceki deneme kararlı olmuş ya da geri çekilmiş olmalı (iso.yml sorar; çıkış 0 evet, 4 hayır).
#            Bekleyen 5 günü, acil çıkan 6 saati geçtiyse çıkış 5: unutulmuştur, iş kırmızı biter (esitleme.yml her gün sorar).
# Ortam: GH_REPO, GH_TOKEN; DELL_SAGLAM=true (Dell en az 72 saat, en az bir açılış, kayıtta sıfırlayan olay yok);
#   ACIL=true ve NEDEN (72 saat beklenmez, diğer denetimler aynı); KURU=1 yalnız denetler, hiçbir şeyi değiştirmez.
set -euo pipefail
KOK="$(cd "$(dirname "$0")/.." && pwd)"
dur() { echo "::error::$*"; exit 1; }
ISLEM="${1:-}"; S="${2:-}"; : "${GH_REPO:?}"
[ "$ISLEM" = sirada ] || [[ "$S" =~ ^[0-9]{4}\.[0-9]{2}\.[0-9]{2}-[0-9]+$ ]] || dur "Sürüm biçimi yanlış: '$S' (örnek 2027.01.04-130)"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
simdiki() { gh api "repos/$GH_REPO/releases/latest" --jq .tag_name; }
ESKI="$(simdiki)"; ESKI="${ESKI#iso-}"
gh api "repos/$GH_REPO/releases?per_page=100" > "$T/hepsi.json" || dur "Yayın listesi okunamadı"
hepsi() { python3 -c 'import json,sys; L=json.load(open(sys.argv[1])); print(eval(sys.argv[2]))' "$T/hepsi.json" "$1"; }
deneme_surumu() {  # deneme kanalının gösterdiği sürüm; kanal hiç açılmadıysa boş
  local k
  # Listede aranmaz: etiket eski tarihli, yeni yayınlar onu ilk sayfadan düşürür. Yalnız 404 "yok" demektir, başka hata iş durdurur
  if ! gh api "repos/$GH_REPO/releases/tags/deneme" >/dev/null 2>"$T/yok"; then grep -q 'HTTP 404' "$T/yok"; return; fi
  k="$(mktemp -d -p "$T")"; gh release download deneme -D "$k" -p SURUM >&2 || return 1
  tr -d '[:space:]' < "$k/SURUM"
}
deneme_cevir() {  # deneme_cevir <bozuk> <yerine>: kanal bozuğu gösteriyorsa sağlamı göstersin
  local s k; s="$(deneme_surumu)" || dur "Deneme kanalı okunamadı; aynı komutu yeniden çalıştır"
  [ "$s" = "$1" ] || return 0
  k="$(mktemp -d -p "$T")"; echo "$2" > "$k/SURUM"
  gh release upload deneme "$k/SURUM" --clobber || dur "Deneme kanalı hâlâ $1 gösteriyor; aynı komutu yeniden çalıştır"
}

if [ "$ISLEM" = sirada ]; then
  B="$(deneme_surumu)" || dur "Deneme kanalı okunamadı"
  if [ -z "$B" ] || dpkg --compare-versions "$B" le "$ESKI"; then echo "✓ Bekleyen deneme yok"; exit 0; fi
  gh api "repos/$GH_REPO/releases/tags/iso-$B" > "$T/b.json" || dur "iso-$B yayını okunamadı"
  python3 - "$T/b.json" "$B" "$ESKI" <<'P'
import datetime, json, sys
r = json.load(open(sys.argv[1])); ad = r.get("name") or ""
if "geri çekildi" in ad: print(f"✓ {sys.argv[2]} geri çekilmiş"); sys.exit(0)
saat = (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))).total_seconds() / 3600
acil = "acil" in ad
if saat > (6 if acil else 120):
    print(f"::error::{'Acil düzeltme' if acil else 'Deneme'} {sys.argv[2]} {int(saat)} saattir bekliyor (kararlı {sys.argv[3]}): kararli.yml ile herkese aç ya da geri çek"); sys.exit(5)
print(f"Deneme {sys.argv[2]} {int(saat)} saattir bekliyor (kararlı {sys.argv[3]})"); sys.exit(4)
P
  exit
fi

gh api "repos/$GH_REPO/releases/tags/iso-$S" > "$T/r.json" || dur "iso-$S yayını yok"
al() { python3 -c 'import json,sys; r=json.load(open(sys.argv[1])); print(eval(sys.argv[2]))' "$T/r.json" "$1"; }
ON="$(al 'r["prerelease"]')"; AD="$(al 'r.get("name") or ""')"

# Bozuk sürümün imzası da bozuk olabilir: çekmek için aranmaz
if [ "$ISLEM" = cek ]; then
  [ "$ON" = True ] || dur "iso-$S kararlı; onun için geri-al"
  [ -n "${NEDEN:-}" ] || dur "Geri çekmek için neden yazılmalı"
  [ -z "${KURU:-}" ] || { echo "Kuru deneme: geri çekilebilir, hiçbir şey değişmedi"; exit 0; }
  gh release edit "iso-$S" --title "MrAnduvOS $S (geri çekildi)"
  deneme_cevir "$S" "$ESKI"
  echo "✓ $S geri çekildi: $NEDEN"; exit 0
fi

# İmza ve özetler: bilgisayarların kullandığı doğrulayıcı ve depodaki açık anahtarlarla
mkdir "$T/d"; gh release download "iso-$S" -D "$T/d" -p SURUM -p '*SHA256SUMS' -p '*SHA256SUMS.sig' -p '*.deb' -p kur.sh
"$KOK/imza/anahtarlik-yap.sh" "$T/anahtarlik.gpg" 2>/dev/null
dogrula() { MRANDUVOS_ANAHTARLIK="$T/anahtarlik.gpg" "$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/imza-dogrula" "$T/d" "$@"; }
dogrula SHA256SUMS mranduvos-tema.deb mranduvos-karsilama.deb || dur "Paketlerin imzası ya da özeti tutmuyor"
dogrula ISO-SHA256SUMS || dur "ISO özetlerinin imzası tutmuyor"
[ "$(tr -d '[:space:]' < "$T/d/SURUM")" = "$S" ] || dur "SURUM dosyası başka sürüm söylüyor"
for p in mranduvos-tema mranduvos-karsilama; do [ "$(dpkg-deb -f "$T/d/$p.deb" Version)" = "$S" ] || dur "$p.deb başka sürüm"; done
# ISO'lar birkaç GB: paket listeleriyle birlikte indirilmez, GitHub'ın yüklenen dosya için tuttuğu SHA-256 imzalı özetle karşılaştırılır
python3 - "$T/r.json" "$T/d/ISO-SHA256SUMS" <<'P' || dur "ISO'lar imzalı özetle aynı değil"
import json, sys
yayin = {a["name"]: (a.get("digest") or "").removeprefix("sha256:") for a in json.load(open(sys.argv[1]))["assets"] if a["name"].endswith((".iso", ".paketler.tsv"))}
ozet = {ad.lstrip("*"): o for o, ad in (s.split() for s in open(sys.argv[2]) if s.strip())}
print("  ISO ve paket listeleri:", ", ".join(sorted(yayin)) or "yok")
sys.exit(0 if any(a.endswith(".iso") for a in yayin) and yayin == ozet else 1)
P
C="$(git -C "$KOK" rev-list -n1 "refs/tags/iso-$S" 2>/dev/null)" || dur "iso-$S etiketi yok"
git -C "$KOK" merge-base --is-ancestor "$C" refs/remotes/origin/main || dur "iso-$S main'den derlenmemiş"
# kur.sh imzalı listede yok ve insanlar onu yönetici olarak çalıştırıyor: derlendiği commit'tekiyle aynı olmalı
if ! git -C "$KOK" show "$C:belge/kur.sh" > "$T/kur.sh" || ! cmp -s "$T/kur.sh" "$T/d/kur.sh"; then dur "Yayındaki kur.sh depodakiyle aynı değil"; fi
echo "✓ iso-$S: main'den, imzası ve özetleri tutuyor"

case "$ISLEM" in
  gecir)
    [ "$ON" = True ] || dur "iso-$S zaten kararlı"
    [[ "$AD" != *"geri çekildi"* ]] || dur "iso-$S bozuk çıktığı için geri çekilmişti; düzeltme yeni numarayla çıkmalı"
    dpkg --compare-versions "$S" gt "$ESKI" || dur "$S bugünkü kararlıdan ($ESKI) yeni değil"
    [ "${DELL_SAGLAM:-}" = true ] || dur "Dell'in kaydı onaylanmadı (belge/KARARLILIK.md)"
    SAAT="$(al '__import__("datetime").datetime.now(__import__("datetime").timezone.utc).timestamp()-__import__("datetime").datetime.fromisoformat(r["published_at"].replace("Z","+00:00")).timestamp()')"
    SAAT=$(( ${SAAT%.*} / 3600 ))
    if [ "${ACIL:-}" = true ]; then
      [ -n "${NEDEN:-}" ] || dur "Acil geçiş için neden yazılmalı"
      echo "::warning::Acil geçiş ($SAAT saatlik sürüm): $NEDEN"
    else
      [ "$SAAT" -ge 72 ] || dur "iso-$S yalnız $SAAT saattir yayında; 72 saat dolmadan hiçbir bilgisayarda denenmiş olamaz"
      # Denemedeki bilgisayar yeni çıkanı alır: sonraki main sürümü 72 saatten erken çıktıysa Dell bunda o kadar kalmamıştır
      python3 - "$T/hepsi.json" "$T/r.json" > "$T/ardindan" <<'P' || dur "Sonraki sürümler okunamadı"
import datetime, json, sys
z = lambda r: datetime.datetime.fromisoformat(r["published_at"].replace("Z", "+00:00"))
L = [r for r in json.load(open(sys.argv[1])) if r["tag_name"].startswith("iso-") and r.get("published_at")]
b = z(json.load(open(sys.argv[2])))
for r in sorted(L, key=z):
    fark = (z(r) - b).total_seconds()
    if 0 < fark < 72 * 3600: print(r["tag_name"], int(fark // 3600))
P
      while read -r E SA; do
        # Dal derlemeleri deneme kanalına girmez; etiketi bilinmeyen main'den sayılır
        if git -C "$KOK" rev-parse -q --verify "refs/tags/$E" >/dev/null && ! git -C "$KOK" merge-base --is-ancestor "refs/tags/$E" refs/remotes/origin/main; then continue; fi
        dur "Dell bu sürümde en çok $SA saat kaldı: ardından $E çıktı"
      done < "$T/ardindan"
    fi
    # Etiket silinir ya da adı değişirse aşağıdaki arama hep boş döner, denetim sessizce yok olurdu
    gh api "repos/$GH_REPO/labels/yayini-durdurur" --jq .name >/dev/null || dur "Depoda 'yayini-durdurur' etiketi yok; açık hata denetlenemiyor"
    ACIK="$(gh issue list -R "$GH_REPO" --state open --label yayini-durdurur --json number --jq '[.[].number]|join(", ")')"
    [ -z "$ACIK" ] || dur "Yayını durduran açık hata var: $ACIK"
    [ -z "${KURU:-}" ] || { echo "Kuru deneme: geçirilebilir, hiçbir şey değişmedi"; exit 0; }
    gh release edit "iso-$S" --prerelease=false --latest --title "MrAnduvOS $S" ;;
  geri-al)
    [ "$ON" = False ] || dur "iso-$S hiç kararlı olmamış"
    [[ "$AD" != *"geri çekildi"* ]] || dur "iso-$S de geri çekilmişti; ona dönülmez"
    if [ "$S" = "$ESKI" ]; then   # yarıda kalmış geri alma: işaretli bozuk ya ön sürüme inmemiştir ya da deneme kanalında duruyordur
      B="$(deneme_surumu)" || dur "Deneme kanalı okunamadı"
      ESKI="$(hepsi "next((r['tag_name'][4:] for r in L if r['tag_name'].startswith('iso-') and 'geri çekildi' in (r.get('name') or '') and (not r['prerelease'] or r['tag_name']=='iso-$B')), '')")"
      [ -n "$ESKI" ] || dur "$S zaten kararlı"
    fi
    dpkg --compare-versions "$S" lt "$ESKI" || dur "$S bugünkü kararlıdan ($ESKI) eski değil"
    [ -n "${NEDEN:-}" ] || dur "Geri almak için neden yazılmalı"
    [ -z "${KURU:-}" ] || { echo "Kuru deneme: geri alınabilir, hiçbir şey değişmedi"; exit 0; }
    # Önce işaret: sonraki adımlar yarıda kalsa da bozuk sürüm bir daha kararlı yapılamasın
    gh release edit "iso-$ESKI" --title "MrAnduvOS $ESKI (geri çekildi)"
    gh release edit "iso-$S" --latest
    gh release edit "iso-$ESKI" --prerelease
    deneme_cevir "$ESKI" "$S" ;;
  *) dur "Kullanım: kararli.sh gecir|geri-al|cek <sürüm> | sirada" ;;
esac
[ "$(simdiki)" = "iso-$S" ] || dur "GitHub kararlı sürümü $S göstermiyor; elle bak"
echo "✓ Kararlı sürüm artık $S (önceki $ESKI)"
