"""Bilig: Sorun raporunu okuyup bilinen sorunları Türkçe açıklar ve güvenli onarım tarifi önerir. GTK'ya bağlı değildir.

Kural tabanlıdır: model yorum uydurmaz, her bulgu raporda gerçekten görülen bir izden çıkar. Onarım yalnız
bilig-onar'daki sabit tariflerdir (pkexec ile, kişi onaylayınca).
"""
import glob
import os
import re

# (anahtar, başlık, açıklama, tarif ya da None) — tr / en
BULGULAR = {
    "apt": {
        "tr": ("Yarım kalmış bir kurulum var",
               "Bir paket kurulumu ya da güncelleme yarıda kesilmiş (elektrik, kapanan pencere…). "
               "Tamamlanmazsa yeni uygulamalar ve güncellemeler kurulamaz.", "apt-onar"),
        "en": ("An installation was interrupted",
               "A package install or update stopped halfway. Until it is finished, new apps and updates cannot install.",
               "apt-onar")},
    "flathub": {
        "tr": ("Flathub imza anahtarı eksik",
               "Uygulama Merkezi'ndeki Flathub uygulamaları kurulamıyor; imza anahtarı yerine konunca düzelir "
               "(imza denetimi kapatılmaz).", "flathub"),
        "en": ("Flathub signing key is missing",
               "Flathub apps cannot install until the official key is restored (signature checks stay on).", "flathub")},
    "gpu_sifirlama": {
        "tr": ("Ekran kartı takılıp kendini sıfırlamış",
               "Çekirdek kayıtlarında ekran kartı zaman aşımı ya da sıfırlama görülüyor; oturum düşmüş ya da ekran donmuş "
               "olabilir. Polaris (RX 460–590) kartlarda kartı tam güç kipinde sabitlemek bunu giderir.", "polaris"),
        "en": ("The graphics card hung and reset",
               "The kernel log shows a GPU timeout or reset. On Polaris cards (RX 460–590) locking full power fixes it.",
               "polaris")},
    "gpu_surucu": {
        "tr": ("Bir program ekran kartı sürücüsünde çöktü",
               "Çökme kaydında programın ekran kartı sürücüsünün içinde durduğu görülüyor. Çoğu zaman sürücü "
               "güncellemesiyle düzelir; tek bir oyunsa o oyunun grafik ayarını düşürmek de işe yarar.", "guncelle"),
        "en": ("A program crashed inside the graphics driver",
               "The crash record stops inside the GPU driver. Updating usually fixes it; for one game, lower its graphics.",
               "guncelle")},
    "coklu_kart": {
        "tr": ("Birden çok ekran kartı var ama güçlüsü seçilmemiş",
               "Bilgisayarda iki ekran kartı var; oyunlar ve 3B uygulamalar en güçlüsünde çalışsın diye yeniden seçilir.",
               "ekran-karti"),
        "en": ("Several graphics cards, strongest not selected",
               "Games and 3D apps should run on the strongest card; it will be selected again.", "ekran-karti")},
    "disk": {
        "tr": ("Sistem diski neredeyse dolu",
               "Disk dolunca güncellemeler ve kayıtlar yazılamaz. Temizlik yalnız paket önbelleğini, eski günlükleri ve "
               "kullanılmayan Flathub çalışma ortamlarını boşaltır; senin dosyalarına dokunmaz.", "temizlik"),
        "en": ("The system disk is almost full",
               "Cleanup empties only the package cache, old logs and unused Flathub runtimes; your files are untouched.",
               "temizlik")},
    "coredump": {
        "tr": ("Çökmeler kaydedilmiyor",
               "Bir program çökerse nedeni bulunabilsin diye çökme kaydı açılır (yalnız ad ve yığın; bellek dökümü saklanmaz).",
               "coredump"),
        "en": ("Crashes are not being recorded",
               "Crash records are turned on (name and stack only; no memory dumps are kept).", "coredump")},
    "guncel_degil": {
        "tr": ("Sistem bir süredir güncellenmemiş",
               "Son güncelleme kaydı bir haftadan eski. Şimdi güncellemek güvenlik yamalarını ve sürücüleri getirir.",
               "guncelle"),
        "en": ("The system has not updated for a while",
               "The last update is over a week old. Updating now brings security fixes and drivers.", "guncelle")},
    "bilig": {
        "tr": ("Bilig'in modeli yarım inmiş",
               "Model indirmesi yarıda kalmış; kaldığı yerden devam eder.", "bilig"),
        "en": ("Bilig's model download is incomplete",
               "The download stopped halfway; it continues where it left off.", "bilig")},
    "oturum": {
        "tr": ("Oturum yöneticisi hata vermiş",
               "Giriş ekranı ya da masaüstü açılırken hata kaydı var. Güncelleme çoğu zaman düzeltir; sürerse raporu "
               "Claude'a gönder.", "guncelle"),
        "en": ("The session manager reported errors",
               "There are login or desktop start-up errors. Updating usually helps; if not, send the report to Claude.",
               "guncelle")},
}
TARIF_ADI = {
    "tr": {"apt-onar": "Kurulumu tamamla", "guncelle": "Şimdi güncelle", "flathub": "Anahtarı geri koy",
           "polaris": "Kartı sabitle", "ekran-karti": "Güçlü kartı seç", "temizlik": "Temizle",
           "coredump": "Çökme kaydını aç", "bilig": "İndirmeyi tamamla"},
    "en": {"apt-onar": "Finish install", "guncelle": "Update now", "flathub": "Restore key",
           "polaris": "Lock the card", "ekran-karti": "Select strong card", "temizlik": "Clean up",
           "coredump": "Turn on crash records", "bilig": "Finish download"},
}


def bolumler(metin):
    """Raporu '===== başlık' bölümlerine ayırır."""
    b, ad = {}, ""
    for satir in metin.splitlines():
        if satir.startswith("===== "):
            ad = satir[6:].strip()
            b[ad] = []
        elif ad:
            b[ad].append(satir)
    return {k: "\n".join(v) for k, v in b.items()}


def _son_guncelleme_gun(bol, simdi):
    import datetime
    tarihler = re.findall(r"^(\d{4}-\d{2}-\d{2}) \d{2}:\d{2}", bol.get("son guncelleme", ""), re.M)
    if not tarihler:
        return None
    son = datetime.datetime.strptime(max(tarihler), "%Y-%m-%d")
    return (simdi - son).days


def teshis(metin, simdi=None):
    """Rapordan bulgu anahtarlarını sırayla döndürür (en önemlisi önce)."""
    import datetime
    simdi = simdi or datetime.datetime.now()
    b = bolumler(metin)
    hepsi = metin
    k = []
    if re.search(r"dpkg was interrupted|dpkg --configure -a|E: Sub-process /usr/bin/dpkg|yarım kalmış kurulum", hepsi, re.I):
        k.append("apt")
    if re.search(r"(flathub|flatpak).{0,80}(GPG|imza anahtar|signature|anahtar eksik)", hepsi, re.I | re.S):
        k.append("flathub")
    cek = b.get("ekran karti ve cekirdek hatalari (bu acilis)", "") + b.get("onceki acilis (son hatalar)", "")
    if re.search(r"ring \S+ timeout|GPU reset|gpu recovery", cek, re.I) and "amdgpu" in hepsi:
        k.append("gpu_sifirlama")
    if "EKRAN KARTI SURUCUSUNDE COKTU" in hepsi:
        k.append("gpu_surucu")
    kartlar = len(re.findall(r"^\S+ (VGA compatible|3D|Display) controller", b.get("ekran kartlari", ""), re.M))
    if kartlar >= 2 and "tek kart" in b.get("birincil ekran karti", "tek kart"):
        k.append("coklu_kart")
    for satir in b.get("bellek ve disk", "").splitlines():
        p = satir.split()
        if len(p) >= 6 and p[-1] == "/" and p[-2].endswith("%") and p[-2][:-1].isdigit() and int(p[-2][:-1]) >= 92:
            k.append("disk")
            break
    if "systemd-coredump kurulu değil" in hepsi:
        k.append("coredump")
    gun = _son_guncelleme_gun(b, simdi)
    if gun is not None and gun > 7:
        k.append("guncel_degil")
    if re.search(r'"yarim":\s*true', b.get("bilig", "")):
        k.append("bilig")
    if re.search(r"(lightdm|xfwm4|cinnamon).{0,60}(failed|crash|segfault)", b.get("oturum yoneticisi", ""), re.I):
        k.append("oturum")
    return list(dict.fromkeys(k))


def son_rapor(ev=None):
    """Kişinin Belgeler klasöründeki en yeni Sorun raporu (yoksa None)."""
    ev = ev or os.path.expanduser("~")
    adaylar = []
    for d in {ev, os.path.join(ev, "Belgeler"), os.path.join(ev, "Documents")}:
        adaylar += glob.glob(os.path.join(d, "mranduvos-sorun-raporu-*.txt"))
    return max(adaylar, key=os.path.getmtime) if adaylar else None


def aciklama(anahtarlar, dil="tr"):
    """[(başlık, açıklama, tarif, tarif düğmesi adı)]"""
    dil = "en" if dil == "en" else "tr"
    cikti = []
    for a in anahtarlar:
        baslik, metin, tarif = BULGULAR[a][dil]
        cikti.append((baslik, metin, tarif, TARIF_ADI[dil].get(tarif)))
    return cikti
