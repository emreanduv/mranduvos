#!/bin/bash
# bakim-sirasi: işler üst üste koşmuyor, oyun açıkken bekliyor, yedek ortasında duraklıyor, bekleme sonsuza sürmüyor mu?
# Gerçek yedek ya da güncelleme çalıştırmaz; taklit işler ve geçici klasör kullanır (kendi bilgisayarında da koşabilir).
set -u
KOK="$(cd "$(dirname "$0")/.." && pwd)"; B="$KOK/paketler/mranduvos-karsilama/usr/lib/mranduvos/bakim-sirasi"
T="$(mktemp -d)"; BIRIM="mranduvos-deneme-$$"
sd=(systemd-run --user); sc=(systemctl --user)
systemctl --user is-system-running >/dev/null 2>&1 || [ -S "${XDG_RUNTIME_DIR:-/yok}/bus" ] || { sd=(sudo systemd-run); sc=(sudo systemctl); }
oyun=; trap 'kill $oyun 2>/dev/null; "${sc[@]}" stop $BIRIM.service 2>/dev/null; rm -rf "$T"' EXIT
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

echo "5) Birimler sıraya bağlı"
S="$KOK/paketler/mranduvos-karsilama/lib/systemd/system"
for s in yedek guncelle oyun-guncelle; do
  bak "$s" "! grep '^ExecStart=' '$S/mranduvos-$s.service' | grep -qv bakim-sirasi"
done
[ $hata = 0 ] && echo "SONUÇ: temiz" || echo "SONUÇ: hata var"; exit $hata
