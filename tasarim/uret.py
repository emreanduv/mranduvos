#!/usr/bin/env python3
"""MrAnduvOS görsellerini üretir (açılış menüsü, açılış ekranı, GRUB, kurulum, karşılama).

Kaynak: emreanduv/turkiye-yuzyil `mr-anduv-1923` (Gece Ufku). Renkler oradaki
belirteçlerden. Gereken: pip install cairocffi ; rsvg-convert.
Kullanım: python3 tasarim/uret.py <turkiye-yuzyil yolu>
"""
import math
import random
import subprocess
import sys
from pathlib import Path

import cairocffi as cairo

KOK = Path(__file__).resolve().parent
CIKTI = KOK / "png"
TEMA = Path(sys.argv[1] if len(sys.argv) > 1 else "../turkiye-yuzyil") / "mr-anduv-1923"

ZEMIN = (0x0E, 0x14, 0x28)
LACIVERT = (0x1E, 0x2A, 0x4F)
PANEL = (0x18, 0x22, 0x41)
AL = (0xE3, 0x0A, 0x17)
BORDO = (0x7A, 0x0C, 0x1E)
GOK = (0x3E, 0xA6, 0xD8)
ALTIN = (0xFF, 0xCC, 0x00)


def rgb(c, a=1.0):
    return (c[0] / 255, c[1] / 255, c[2] / 255, a)


def gece(ctx, w, h, tohum=1923, isik=(0.82, 0.92), ufuk=None, cizgi=70):
    """Katmanlı gece zemini: degrade, kırmızı ışık, nokta ızgara, çapraz ışık çizgileri."""
    g = cairo.LinearGradient(0, 0, w, h)
    g.add_color_stop_rgba(0, *rgb(ZEMIN))
    g.add_color_stop_rgba(0.55, *rgb(LACIVERT))
    g.add_color_stop_rgba(1, *rgb((0x2A, 0x14, 0x30)))
    ctx.set_source(g)
    ctx.paint()

    # Köşedeki al ışık
    r = cairo.RadialGradient(w * isik[0], h * isik[1], 0, w * isik[0], h * isik[1], max(w, h) * 0.55)
    r.add_color_stop_rgba(0, *rgb(AL, 0.55))
    r.add_color_stop_rgba(0.35, *rgb(BORDO, 0.28))
    r.add_color_stop_rgba(1, *rgb(BORDO, 0))
    ctx.set_source(r)
    ctx.paint()

    # Üst sol gök mavisi esinti
    r = cairo.RadialGradient(w * 0.12, h * 0.05, 0, w * 0.12, h * 0.05, max(w, h) * 0.45)
    r.add_color_stop_rgba(0, *rgb(GOK, 0.10))
    r.add_color_stop_rgba(1, *rgb(GOK, 0))
    ctx.set_source(r)
    ctx.paint()

    # Nokta ızgara
    adim = max(18, int(w / 80))
    ctx.set_source_rgba(1, 1, 1, 0.035)
    for y in range(adim // 2, h, adim):
        for x in range(adim // 2, w, adim):
            ctx.arc(x, y, max(0.8, w / 2400), 0, 2 * math.pi)
            ctx.fill()

    # Çapraz ışık çizgileri (yağmur/yıldız kayması)
    rnd = random.Random(tohum)
    for _ in range(cizgi):
        x = rnd.uniform(-0.2 * w, 1.1 * w)
        y = rnd.uniform(-0.1 * h, 1.0 * h)
        boy = rnd.uniform(0.08, 0.35) * h
        aci = math.radians(62)
        x2, y2 = x + boy * math.cos(aci) * 0.55, y - boy * math.sin(aci)
        lg = cairo.LinearGradient(x, y, x2, y2)
        a = rnd.uniform(0.05, 0.22)
        lg.add_color_stop_rgba(0, 1, 1, 1, 0)
        lg.add_color_stop_rgba(1, 0.85, 0.9, 1, a)
        ctx.set_source(lg)
        ctx.set_line_width(max(1.0, w / 1900))
        ctx.move_to(x, y)
        ctx.line_to(x2, y2)
        ctx.stroke()

    if ufuk is not None:
        ufuk_cizgisi(ctx, w, h, ufuk)

    # Kenar kararması
    v = cairo.RadialGradient(w / 2, h / 2, min(w, h) * 0.35, w / 2, h / 2, max(w, h) * 0.75)
    v.add_color_stop_rgba(0, 0, 0, 0, 0)
    v.add_color_stop_rgba(1, 0, 0, 0, 0.45)
    ctx.set_source(v)
    ctx.paint()


def ufuk_cizgisi(ctx, w, h, oran):
    """Mührün gün doğumunu tekrar eden ince gök mavisi ufuk ve altında yansımalar."""
    y = h * oran
    for i, (genislik, alfa, kalin) in enumerate([(0.62, 0.85, 3), (0.40, 0.45, 2), (0.24, 0.30, 2)]):
        yy = y + i * h * 0.022
        x0, x1 = w * (0.5 - genislik / 2), w * (0.5 + genislik / 2)
        lg = cairo.LinearGradient(x0, yy, x1, yy)
        lg.add_color_stop_rgba(0, *rgb(GOK, 0))
        lg.add_color_stop_rgba(0.5, *rgb(GOK, alfa))
        lg.add_color_stop_rgba(1, *rgb(GOK, 0))
        ctx.set_source(lg)
        ctx.set_line_width(max(1.5, kalin * w / 1920))
        ctx.move_to(x0, yy)
        ctx.line_to(x1, yy)
        ctx.stroke()


def gunes(ctx, cx, cy, r, yarim=True):
    """Ufukta doğan al güneş, parıltılı."""
    for k, a in [(3.2, 0.10), (2.2, 0.16), (1.5, 0.25)]:
        p = cairo.RadialGradient(cx, cy, 0, cx, cy, r * k)
        p.add_color_stop_rgba(0, *rgb(AL, a))
        p.add_color_stop_rgba(1, *rgb(AL, 0))
        ctx.set_source(p)
        ctx.paint()
    ctx.save()
    if yarim:
        ctx.rectangle(cx - r * 2, cy - r * 2, r * 4, r * 2)
        ctx.clip()
    g = cairo.LinearGradient(cx, cy - r, cx, cy)
    g.add_color_stop_rgba(0, *rgb((0xFF, 0x4A, 0x3A)))
    g.add_color_stop_rgba(1, *rgb(AL))
    ctx.set_source(g)
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.fill()
    ctx.restore()


def yuzey(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


def png_yapistir(ctx, yol, x, y, boyut):
    img = cairo.ImageSurface.create_from_png(str(yol))
    olcek = boyut / img.get_width()
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(olcek, olcek)
    ctx.set_source_surface(img, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_BEST)
    ctx.paint()
    ctx.restore()


def muhur_isiltisi(ctx, cx, cy, boyut):
    p = cairo.RadialGradient(cx, cy, 0, cx, cy, boyut * 0.9)
    p.add_color_stop_rgba(0, *rgb(AL, 0.30))
    p.add_color_stop_rgba(0.5, *rgb(BORDO, 0.12))
    p.add_color_stop_rgba(1, *rgb(BORDO, 0))
    ctx.set_source(p)
    ctx.paint()


def kaydet(s, ad):
    yol = CIKTI / ad
    yol.parent.mkdir(parents=True, exist_ok=True)
    s.write_to_png(str(yol))
    print("  ", yol.relative_to(KOK))


def main():
    muhur = TEMA / "png/logolar/mr-anduv-1923-muhur.png"
    assert muhur.exists(), f"mühür bulunamadı: {muhur}"

    # 1) Canlı USB açılış menüsü (GRUB, 1920x1080): ortası menü için sakin
    s, c = yuzey(1920, 1080)
    gece(c, 1920, 1080, ufuk=None, cizgi=55)
    muhur_isiltisi(c, 960, 170, 220)
    png_yapistir(c, muhur, 960 - 90, 80, 180)
    kaydet(s, "acilis-menusu.png")
    # Eski BIOS menüsü (syslinux 640x480)
    s, c = yuzey(640, 480)
    gece(c, 640, 480, cizgi=30)
    muhur_isiltisi(c, 320, 70, 90)
    png_yapistir(c, muhur, 320 - 40, 28, 80)
    kaydet(s, "acilis-menusu-640.png")

    # 2) Açılış ekranı (Plymouth): açılış ilerledikçe güneş ufuktan doğar.
    #    Katmanlar: arkaplan (gök) < güneş < deniz (ufkun altı, güneşin alt yarısını örter)
    s, c = yuzey(1920, 1080)
    gece(c, 1920, 1080, isik=(0.5, 1.05), cizgi=45)
    ufuk_cizgisi(c, 1920, 1080, 0.74)
    kaydet(s, "plymouth/arkaplan.png")
    deniz_y = int(1080 * 0.74)
    deniz = cairo.ImageSurface(cairo.FORMAT_ARGB32, 1920, 1080 - deniz_y)
    dc = cairo.Context(deniz)
    dc.translate(0, -deniz_y)
    gece(dc, 1920, 1080, isik=(0.5, 1.05), cizgi=45)
    # suda güneşin yansıması
    for i in range(14):
        yy = deniz_y + 10 + i * 18
        gen = 260 - i * 14
        lg = cairo.LinearGradient(960 - gen, yy, 960 + gen, yy)
        lg.add_color_stop_rgba(0, *rgb(AL, 0))
        lg.add_color_stop_rgba(0.5, *rgb(AL, 0.35 - i * 0.022))
        lg.add_color_stop_rgba(1, *rgb(AL, 0))
        dc.set_source(lg)
        dc.set_line_width(4)
        dc.move_to(960 - gen, yy)
        dc.line_to(960 + gen, yy)
        dc.stroke()
    ufuk_cizgisi(dc, 1920, 1080, 0.74)
    kaydet(deniz, "plymouth/deniz.png")
    s, c = yuzey(640, 640)
    gunes(c, 320, 320, 150, yarim=False)
    kaydet(s, "plymouth/gunes.png")
    for ad, renk, alfa in [("cubuk-zemin.png", (255, 255, 255), 0.12), ("cubuk-dolu.png", AL, 1.0)]:
        s, c = yuzey(360, 6)
        c.set_source_rgba(*rgb(renk, alfa))
        r = 3
        c.arc(r, r, r, math.pi / 2, 3 * math.pi / 2)
        c.arc(360 - r, r, r, -math.pi / 2, math.pi / 2)
        c.fill()
        kaydet(s, "plymouth/" + ad)

    # 3) Kurulu sistemin GRUB menüsü
    s, c = yuzey(1920, 1080)
    gece(c, 1920, 1080, cizgi=50)
    muhur_isiltisi(c, 960, 150, 180)
    png_yapistir(c, muhur, 960 - 70, 80, 140)
    kaydet(s, "grub/arkaplan.png")
    for ad, renk, alfa in [("secili_c.png", AL, 0.85), ("secili_w.png", AL, 0.85), ("secili_e.png", AL, 0.85)]:
        s, c = yuzey(8, 36)
        c.set_source_rgba(*rgb(renk, alfa))
        c.paint()
        kaydet(s, "grub/" + ad)

    # 4) Kurulum programı (Calamares): slayt zeminleri ve kenar çubuğu
    for i in range(3):
        s, c = yuzey(800, 440)
        gece(c, 800, 440, tohum=1923 + i, isik=[(0.9, 0.95), (0.1, 0.95), (0.5, 1.1)][i], cizgi=35)
        if i == 2:
            gunes(c, 400, 440 * 0.78, 60)
            ufuk_cizgisi(c, 800, 440, 0.78)
        kaydet(s, f"kurulum/slayt{i + 1}.png")
    s, c = yuzey(256, 256)
    png_yapistir(c, muhur, 0, 0, 256)
    kaydet(s, "kurulum/logo.png")

    # 5) Karşılama uygulaması başlığı
    s, c = yuzey(1800, 360)
    gece(c, 1800, 360, isik=(0.88, 1.2), cizgi=60)
    gunes(c, 1500, 360 * 0.80, 70)
    ufuk_cizgisi(c, 3000, 360, 0.80)
    kaydet(s, "karsilama/baslik.png")

    # 6) Sistem simgesi (mühürden, çeşitli boyutlar)
    svg = TEMA / "svg/logolar/mr-anduv-1923-muhur.svg"
    for b in (16, 24, 32, 48, 64, 128, 256, 512):
        hedef = CIKTI / f"simge/{b}/mranduvos.png"
        hedef.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["rsvg-convert", "-w", str(b), "-h", str(b), str(svg), "-o", str(hedef)], check=True)
    print("   png/simge/*/mranduvos.png")


if __name__ == "__main__":
    main()
