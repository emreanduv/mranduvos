#!/bin/bash
# Evren kurallarının makinece denetlenebilen kısmı. Her PR'da koşar.
set -u
KOK="$(cd "$(dirname "$0")/.." && pwd)"
cd "$KOK" || exit 1
hata=0
bak() { if ! eval "$2"; then echo "✗ $1"; hata=1; else echo "✓ $1"; fi; }

IMZA="Bir Mr. Anduv! yapımıdır."
bak "Karşılama ana ekranında imza" "grep -qF '$IMZA' paketler/mranduvos-karsilama/usr/lib/mranduvos/karsilama.py"
bak "Kurulum slaytlarında imza" "grep -qF '$IMZA' config/includes.chroot/etc/calamares/branding/mranduvos/show.qml"
bak "GRUB menüsünde imza" "grep -qF '$IMZA' paketler/mranduvos-tema/usr/share/grub/themes/mranduvos/theme.txt"
bak "Karşılama ilk ekranı dil sorusu" "grep -q 'self.dil_ekrani()' paketler/mranduvos-karsilama/usr/lib/mranduvos/karsilama.py"
bak "Her ekranda ana sayfa ve kapat" "grep -q 'btn_ana' paketler/mranduvos-karsilama/usr/lib/mranduvos/karsilama.py && grep -q 'btn_kapat' paketler/mranduvos-karsilama/usr/lib/mranduvos/karsilama.py"
bak "Sekme konumu saklanıyor" "grep -q 'ayar\[\"sekme\"\]' paketler/mranduvos-karsilama/usr/lib/mranduvos/karsilama.py"
bak "Kurulum varsayılanı: diski sil ve kur" "grep -q 'initialPartitioningChoice: erase' config/hooks/live/0500-kurulum-programi.hook.chroot"
bak "Mint marka paketleri engelli" "grep -q 'mint-artwork' config/hooks/live/0100-mint-depo.hook.chroot"
bak "Claude Desktop ISO'ya gömülmüyor" "! grep -rqx 'claude-desktop' config/package-lists masaustu"
bak "Anthropic anahtar parmak izi doğrulanıyor" "grep -q 31DDDE24DDFAB679F42D7BD2BAA929FF1A7ECACE derle.sh"
bak "Depoda sır yok" "! grep -rIlE '(BEGIN (RSA|OPENSSH|EC) PRIVATE KEY|ghp_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16})' --exclude-dir=.git ."
bak "Sevgi hitabı ve kalp yok" "! grep -rIlE 'sevgilim|♥|❤' --exclude-dir=.git --exclude=kural-denetimi.sh ."
bak "İki masaüstü sürümü de var (XFCE + Cinnamon)" "[ -f masaustu/xfce.list.chroot ] && [ -f masaustu/cinnamon.list.chroot ]"
bak "Önyükleyici paketleri ISO havuzunda (internetsiz kurulum)" "grep -q grub-pc config/hooks/live/0600-onyukleyici-havuzu.hook.chroot && grep -q grub-efi-amd64 config/hooks/live/0600-onyukleyici-havuzu.hook.chroot"
bak "Kendini güncelleme zamanlayıcısı var" "[ -f paketler/mranduvos-karsilama/lib/systemd/system/mranduvos-guncelle.timer ]"
bak "Güncelleme zamanlayıcıları takvimli (yeniden yüklemede ölmez)" "grep -q '^OnCalendar=' paketler/mranduvos-karsilama/lib/systemd/system/mranduvos-guncelle.timer && grep -q '^OnCalendar=' paketler/mranduvos-karsilama/lib/systemd/system/mranduvos-oyun-guncelle.timer"
bak "Windows tuşu menüyü açıyor (XFCE)" "grep -q 'Super_L' paketler/mranduvos-tema/usr/lib/mranduvos/oturum-ilk-ayar"
bak "Hızlı Bak (Boşluk) var" "[ -f paketler/mranduvos-karsilama/usr/lib/mranduvos/hizli-bak.py ]"
bak "Çökme kaydı açık, bellek dökümü saklanmıyor" "grep -q systemd-coredump paketler/mranduvos-karsilama/DEBIAN/control && grep -qx 'Storage=none' paketler/mranduvos-karsilama/etc/systemd/coredump.conf.d/50-mranduvos.conf"
bak "Otomatik yedek zamanlayıcısı var" "[ -f paketler/mranduvos-karsilama/lib/systemd/system/mranduvos-yedek.timer ]"
bak "Oyun paketinde eski oyunlar (RetroArch, DOSBox, ScummVM)" "grep -q RetroArch paketler/mranduvos-karsilama/usr/lib/mranduvos/oyun-paketi && grep -q dosbox paketler/mranduvos-karsilama/usr/lib/mranduvos/oyun-paketi && grep -q ScummVM paketler/mranduvos-karsilama/usr/lib/mranduvos/oyun-paketi"
bak "Yerli uygulamalar (Pardus araçları) var" "grep -q pardus-image-writer config/hooks/live/0150-pardus-yerli.hook.chroot"
bak "Pardus görünüm paketleri engelli" "grep -q 'pardus-backgrounds' config/hooks/live/0150-pardus-yerli.hook.chroot"
bak "Chrome ISO'ya gömülmüyor, anahtarı denetleniyor" "! grep -rqx 'google-chrome-stable' config/package-lists masaustu && grep -q EB4C1BFD4F042F6DDDCCEC917721F63BD38B4796 derle.sh"
bak "Arka plan bakımı sırayla koşuyor, oyunu bekliyor" "! grep -h '^ExecStart=' paketler/mranduvos-karsilama/lib/systemd/system/mranduvos-{yedek,guncelle,deneme,oyun-guncelle}.service | grep -qv bakim-sirasi"
bak "Bütün zamanlayıcılar takvimli" "[ -z \"\$(grep -L '^OnCalendar=' paketler/*/lib/systemd/system/*.timer)\" ]"
bak "Yedek zamanlayıcısı kapanırsa Timeshift'in cron'u geri geliyor" "grep -q 'yedek-cron geri' paketler/mranduvos-karsilama/lib/systemd/system/mranduvos-yedek-cron.service && grep -q 'yedek-cron geri' paketler/mranduvos-karsilama/DEBIAN/prerm"
bak "main'den yeni deneme yalnız sırası gelince çıkıyor" "tr -s ' ' < .github/workflows/iso.yml | grep -A3 '^ surum:' | grep -q 'needs: sira' && tr -s ' ' < .github/workflows/iso.yml | grep -A3 '^ surum:' | grep -qF \"if: needs.sira.outputs.acik == 'true'\" && grep -q 'kararli.sh sirada' .github/workflows/iso.yml && ! grep -qE '^  push:' .github/workflows/iso.yml"
bak "ISO derlemesi kararlı sürümü değiştirmiyor" "! grep -vE '^ *#' .github/workflows/iso.yml | grep -qE -- '--latest|--prerelease=false' && [ \"\$(grep -c 'gh release create' .github/workflows/iso.yml)\" = \"\$(grep -A1 'gh release create' .github/workflows/iso.yml | grep -c -- '--prerelease')\" ]"
exit $hata
