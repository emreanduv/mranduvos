#!/usr/bin/env python3
"""MrAnduvOS çizim duvar kâğıtları (aydınlık + karanlık).

İlham: Pardus 23 "Ay Yıldız" (gök ada, kilim mozaiği), Pardus 25 "Bilge" (çizim dağ
serisi, aydınlık/karanlık çiftleri), Pisi Linux 2.4 "Karagül" (Halfeti'nin kara gülü),
Türkmen Linux (Türkmen halısı gölleri). Hiçbiri kopyalanmadı: hepsi bu dosyada,
kodla, Mr. Anduv! renkleri ve evren karakterleriyle (Bozbörü, Tulpar) çizildi.
Bayrak ve ay-yıldız yok (yalnız bayram/anma görsellerinde, kanun ölçüsüyle).

Kullanım: python3 tasarim/duvar_uret.py [çıktı klasörü] [genişlik]
Gereken: pip install cairocffi
"""
import math
import random
import sys
from pathlib import Path

import cairocffi as cairo

CIKTI = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "duvar"
W = int(sys.argv[2]) if len(sys.argv) > 2 else 2560
H = W * 9 // 16
S = W / 2560  # ölçek

ZEMIN = "#0E1428"
LACIVERT = "#1E2A4F"
AL = "#E30A17"
BORDO = "#7A0C1E"
GOK = "#3EA6D8"
ALTIN = "#FFCC00"


def hx(c, a=1.0):
    c = c.lstrip("#")
    return (int(c[0:2], 16) / 255, int(c[2:4], 16) / 255, int(c[4:6], 16) / 255, a)


def karis(a, b, t):
    a, b = hx(a), hx(b)
    return "#%02x%02x%02x" % tuple(int(255 * (a[i] + (b[i] - a[i]) * t)) for i in range(3))


# ---------- temel araçlar ----------

def gok(ctx, duraklar):
    g = cairo.LinearGradient(0, 0, 0, H)
    for t, c in duraklar:
        g.add_color_stop_rgba(t, *hx(c))
    ctx.set_source(g)
    ctx.paint()


def isilti(ctx, x, y, r, renk, a=0.6):
    g = cairo.RadialGradient(x, y, 0, x, y, r)
    g.add_color_stop_rgba(0, *hx(renk, a))
    g.add_color_stop_rgba(0.4, *hx(renk, a * 0.35))
    g.add_color_stop_rgba(1, *hx(renk, 0))
    ctx.set_source(g)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.fill()


def yildizlar(ctx, n, tohum, ust=0.0, alt=0.6, parlak=1.0):
    rnd = random.Random(tohum)
    for _ in range(n):
        x, y = rnd.uniform(0, W), rnd.uniform(ust * H, alt * H)
        r = rnd.choice([0.6, 0.8, 1.0, 1.0, 1.3, 1.8]) * S * 1.4
        a = rnd.uniform(0.25, 0.95) * parlak * (1 - (y / H - ust) / (alt - ust + 1e-6) * 0.6)
        ctx.set_source_rgba(1, 1, 0.97, a)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
        if r > 2.2 * S and a > 0.6:
            isilti(ctx, x, y, r * 6, "#FFFFFF", 0.25)


def samanyolu(ctx, tohum, a=0.18):
    rnd = random.Random(tohum)
    for i in range(1400):
        t = rnd.random()
        x = W * (0.05 + 0.9 * t)
        y = H * (0.62 - 0.55 * t) + rnd.gauss(0, H * 0.06)
        r = rnd.uniform(0.4, 1.3) * S * 1.6
        ctx.set_source_rgba(1, 0.95, 0.9, rnd.uniform(0.05, 0.4) * a / 0.18)
        ctx.arc(x, y, r, 0, 2 * math.pi)
        ctx.fill()
    for i in range(14):
        t = i / 13
        isilti(ctx, W * (0.05 + 0.9 * t), H * (0.62 - 0.55 * t), H * 0.22, "#B9A6E8", a * 0.5)


def gurultu(tohum, oktav=5):
    rnd = random.Random(tohum)
    fazlar = [(rnd.uniform(0, 6.28), rnd.uniform(0.8, 1.25)) for _ in range(oktav)]

    def f(x):
        v, genlik, frek, top = 0, 1.0, 1.0, 0
        for faz, k in fazlar:
            v += genlik * math.sin(x * frek * k * 6.28 + faz)
            top += genlik
            genlik *= 0.5
            frek *= 2.1
        return v / top
    return f


def sirt(ctx, taban, genlik, renk, tohum, tepeler=(), puruz=1.0, ust_renk=None, kar=None):
    """Dağ sırası: taban (0..1 H), genlik (0..1 H), tepeler=[(x0..1, yükseklik 0..1 H, genişlik 0..1 W)]."""
    f = gurultu(tohum)
    adim = max(2, int(4 * S))
    noktalar = []
    for px in range(-adim, W + 2 * adim, adim):
        x = px / W
        y = taban - genlik * (0.5 + 0.5 * f(x * 1.3)) * puruz
        for tx, ty, tg in tepeler:
            d = (x - tx) / tg
            y -= ty * math.exp(-d * d * 2.2) * (1 + 0.06 * f(x * 9))
        noktalar.append((px, y * H))
    ctx.move_to(-10, H + 10)
    for p in noktalar:
        ctx.line_to(*p)
    ctx.line_to(W + 10, H + 10)
    ctx.close_path()
    if ust_renk:
        enust = min(p[1] for p in noktalar)
        g = cairo.LinearGradient(0, enust, 0, taban * H + 0.15 * H)
        g.add_color_stop_rgba(0, *hx(ust_renk))
        g.add_color_stop_rgba(1, *hx(renk))
        ctx.set_source(g)
    else:
        ctx.set_source_rgba(*hx(renk))
    ctx.fill()
    if kar:  # karlı tepeler
        renk_k, esik = kar
        ctx.save()
        ctx.move_to(-10, H + 10)
        for p in noktalar:
            ctx.line_to(*p)
        ctx.line_to(W + 10, H + 10)
        ctx.close_path()
        ctx.clip()
        g = cairo.LinearGradient(0, esik * H - 0.06 * H, 0, esik * H + 0.03 * H)
        g.add_color_stop_rgba(0, *hx(renk_k, 0.95))
        g.add_color_stop_rgba(1, *hx(renk_k, 0))
        ctx.set_source(g)
        ctx.paint()
        ctx.restore()
    return noktalar


def pus(ctx, y0, y1, renk, a=0.5):
    g = cairo.LinearGradient(0, y0 * H, 0, y1 * H)
    g.add_color_stop_rgba(0, *hx(renk, 0))
    g.add_color_stop_rgba(0.6, *hx(renk, a))
    g.add_color_stop_rgba(1, *hx(renk, a * 0.4))
    ctx.set_source(g)
    ctx.rectangle(0, y0 * H, W, (y1 - y0) * H)
    ctx.fill()


def puruzsuz(ctx, pts, ox, oy, k, kapali=True):
    """Catmull-Rom ile noktalar arasından yumuşak çizgi (siluetler için)."""
    P = [(ox + x * k, oy + y * k) for x, y in pts]
    n = len(P)
    ctx.move_to(*P[0])
    rng = range(n) if kapali else range(n - 1)
    for i in rng:
        p0, p1, p2, p3 = P[(i - 1) % n], P[i], P[(i + 1) % n], P[(i + 2) % n]
        if not kapali:
            p0 = P[max(i - 1, 0)]
            p3 = P[min(i + 2, n - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        ctx.curve_to(*c1, *c2, *p2)
    if kapali:
        ctx.close_path()


def tane(ctx, tohum, a=0.035):
    """İnce film tanesi: dijital düzlükten kurtarır."""
    rnd = random.Random(tohum)
    for _ in range(int(9000 * S * S)):
        x, y = rnd.uniform(0, W), rnd.uniform(0, H)
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0, a)) if rnd.random() < 0.5 else ctx.set_source_rgba(0, 0, 0, rnd.uniform(0, a))
        ctx.rectangle(x, y, S * 1.5, S * 1.5)
        ctx.fill()


def vinyet(ctx, a=0.35):
    g = cairo.RadialGradient(W / 2, H * 0.45, H * 0.35, W / 2, H * 0.45, W * 0.75)
    g.add_color_stop_rgba(0, 0, 0, 0, 0)
    g.add_color_stop_rgba(1, 0, 0, 0, a)
    ctx.set_source(g)
    ctx.paint()


def muhur(ctx, x, y, r, renk, a=0.9):
    """Mr. Anduv! mührü: ufuk + doğan güneş (ay-yıldız yok)."""
    ctx.save()
    ctx.set_source_rgba(*hx(renk, a))
    ctx.set_line_width(r * 0.07)
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.stroke()
    ctx.arc(x, y + r * 0.18, r * 0.42, math.pi, 2 * math.pi)
    ctx.fill()
    for i in range(7):
        aci = math.pi + math.pi * (i + 0.5) / 7
        ctx.move_to(x + math.cos(aci) * r * 0.55, y + r * 0.18 + math.sin(aci) * r * 0.55)
        ctx.line_to(x + math.cos(aci) * r * 0.75, y + r * 0.18 + math.sin(aci) * r * 0.75)
    ctx.set_line_width(r * 0.06)
    ctx.stroke()
    ctx.rectangle(x - r * 0.7, y + r * 0.26, r * 1.4, r * 0.07)
    ctx.fill()
    ctx.restore()


# ---------- siluetler (birim koordinat, sol alt ayak ~ (0,0)) ----------

KURT = [  # oturan, başını göğe kaldırmış Bozbörü (sağa bakar)
    (-0.42, -0.03), (-0.32, -0.15), (-0.14, -0.20), (0.00, -0.28), (0.04, -0.44), (0.16, -0.58),
    (0.34, -0.74), (0.46, -0.92), (0.52, -1.08), (0.55, -1.22), (0.58, -1.36), (0.62, -1.54),
    (0.68, -1.40), (0.77, -1.37), (0.88, -1.45), (0.99, -1.54), (1.00, -1.47), (0.91, -1.37),
    (0.83, -1.27), (0.80, -1.12), (0.78, -0.92), (0.76, -0.66), (0.74, -0.32), (0.75, -0.05),
    (0.86, -0.01), (0.82, 0.02), (0.63, 0.01), (0.63, -0.26), (0.59, -0.34), (0.52, -0.13),
    (0.58, -0.01), (0.54, 0.02), (0.28, 0.01), (0.06, 0.00), (-0.16, 0.02),
]

TULPAR_GOVDE = [  # dörtnala uçan at (sağa); x: kuyruk kökü 0 → göğüs ~0.66
    (0.00, -0.02), (0.14, -0.06), (0.30, -0.05), (0.44, -0.09), (0.52, -0.18), (0.58, -0.29),
    (0.63, -0.37), (0.645, -0.46), (0.675, -0.385), (0.73, -0.355), (0.84, -0.27), (0.885, -0.22),
    (0.865, -0.195), (0.80, -0.20), (0.72, -0.225), (0.665, -0.17), (0.67, -0.08), (0.69, 0.04),
    (0.80, 0.05), (0.93, 0.08), (0.985, 0.11), (0.97, 0.135), (0.90, 0.12), (0.79, 0.11),
    (0.71, 0.09), (0.78, 0.16), (0.85, 0.215), (0.84, 0.245), (0.80, 0.23), (0.70, 0.165),
    (0.62, 0.15), (0.46, 0.17), (0.30, 0.16), (0.20, 0.15), (0.10, 0.17), (-0.02, 0.22),
    (-0.13, 0.26), (-0.155, 0.29), (-0.12, 0.30), (-0.03, 0.265), (0.07, 0.215), (0.08, 0.235),
    (-0.02, 0.32), (-0.04, 0.35), (0.00, 0.35), (0.10, 0.27), (0.13, 0.20), (0.06, 0.08),
]

TULPAR_KUYRUK = [(0.02, -0.02), (-0.10, -0.03), (-0.22, 0.02), (-0.34, 0.10), (-0.40, 0.18),
                 (-0.30, 0.12), (-0.20, 0.08), (-0.10, 0.05), (0.02, 0.04)]

TULPAR_KANAT = [
    (0.46, -0.09), (0.40, -0.30), (0.30, -0.52), (0.16, -0.70), (0.00, -0.82), (-0.14, -0.88),
    (-0.06, -0.76), (-0.18, -0.74), (-0.06, -0.64), (-0.16, -0.60), (-0.02, -0.52), (-0.10, -0.46),
    (0.04, -0.40), (0.00, -0.32), (0.14, -0.28), (0.12, -0.20), (0.26, -0.14), (0.30, -0.07),
]

KEDI = [  # oturan Van kedisi
    (0.00, 0.00), (0.02, -0.20), (0.06, -0.40), (0.10, -0.55), (0.08, -0.66), (0.06, -0.80),
    (0.10, -0.74), (0.16, -0.72), (0.22, -0.74), (0.26, -0.80), (0.26, -0.66), (0.24, -0.55),
    (0.30, -0.40), (0.36, -0.20), (0.40, -0.04), (0.52, -0.02), (0.62, 0.02), (0.50, 0.04),
    (0.30, 0.03), (0.10, 0.03),
]


def siluet(ctx, pts, x, y, k, renk, aynala=False, a=1.0):
    if aynala:
        pts = [(-px, py) for px, py in pts]
    puruzsuz(ctx, pts, x, y, k)
    ctx.set_source_rgba(*hx(renk, a))
    ctx.fill()


def tulpar(ctx, x, y, k, renk, a=1.0, aynala=False):
    siluet(ctx, TULPAR_KANAT, x, y, k, karis(renk, "#FFFFFF", 0.12), aynala, a)
    siluet(ctx, TULPAR_KUYRUK, x, y, k, renk, aynala, a)
    siluet(ctx, TULPAR_GOVDE, x, y, k, renk, aynala, a)
    ctx.set_source_rgba(*hx(renk, a))
    for i in range(5):  # rüzgârda yele
        t = i / 4
        bx, by = x + (0.50 + 0.12 * t) * k, y + (-0.16 - 0.20 * t) * k
        ctx.move_to(bx, by)
        ctx.curve_to(bx - 0.05 * k, by - 0.02 * k, bx - 0.12 * k, by + 0.02 * k, bx - 0.17 * k, by + 0.05 * k)
        ctx.curve_to(bx - 0.10 * k, by + 0.035 * k, bx - 0.04 * k, by + 0.03 * k, bx, by + 0.03 * k)
        ctx.close_path()
        ctx.fill()


def balon(ctx, x, y, r, renk1, renk2, a=1.0):
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1, 1.18)
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.restore()
    ctx.save()
    ctx.clip()
    for i in range(-3, 4):
        ctx.set_source_rgba(*hx(renk1 if i % 2 else renk2, a))
        ctx.rectangle(x + i * r * 0.32 - r * 0.16, y - r * 1.3, r * 0.32, r * 2.6)
        ctx.fill()
    g = cairo.RadialGradient(x - r * 0.4, y - r * 0.5, r * 0.1, x, y, r * 1.2)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.25)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.35)
    ctx.set_source(g)
    ctx.paint()
    ctx.restore()
    ctx.set_source_rgba(*hx("#3A2416", a))
    ctx.move_to(x - r * 0.55, y + r * 0.95)
    ctx.line_to(x - r * 0.14, y + r * 1.55)
    ctx.move_to(x + r * 0.55, y + r * 0.95)
    ctx.line_to(x + r * 0.14, y + r * 1.55)
    ctx.set_line_width(max(1, r * 0.03))
    ctx.stroke()
    ctx.rectangle(x - r * 0.16, y + r * 1.55, r * 0.32, r * 0.22)
    ctx.fill()


def peri_bacasi(ctx, x, taban, gen, boy, renk, golge, sapka):
    ctx.move_to(x - gen / 2, taban)
    ctx.curve_to(x - gen * 0.42, taban - boy * 0.5, x - gen * 0.16, taban - boy * 0.85, x - gen * 0.12, taban - boy)
    ctx.line_to(x + gen * 0.12, taban - boy)
    ctx.curve_to(x + gen * 0.16, taban - boy * 0.85, x + gen * 0.42, taban - boy * 0.5, x + gen / 2, taban)
    ctx.close_path()
    g = cairo.LinearGradient(x - gen / 2, 0, x + gen / 2, 0)
    g.add_color_stop_rgba(0, *hx(renk))
    g.add_color_stop_rgba(1, *hx(golge))
    ctx.set_source(g)
    ctx.fill()
    ctx.save()
    ctx.translate(x, taban - boy)
    ctx.scale(gen * 0.34, gen * 0.16)
    ctx.arc(0, 0, 1, math.pi, 2 * math.pi)
    ctx.close_path()
    ctx.restore()
    ctx.set_source_rgba(*hx(sapka))
    ctx.fill()


def cinar(ctx, x, taban, boy, renk, tohum, a=1.0):
    rnd = random.Random(tohum)
    ctx.set_source_rgba(*hx(renk, a))
    ctx.move_to(x - boy * 0.05, taban)
    ctx.curve_to(x - boy * 0.03, taban - boy * 0.3, x - boy * 0.02, taban - boy * 0.45, x - boy * 0.12, taban - boy * 0.6)
    ctx.line_to(x - boy * 0.09, taban - boy * 0.62)
    ctx.line_to(x, taban - boy * 0.5)
    ctx.line_to(x + boy * 0.1, taban - boy * 0.66)
    ctx.line_to(x + boy * 0.12, taban - boy * 0.63)
    ctx.curve_to(x + boy * 0.03, taban - boy * 0.45, x + boy * 0.03, taban - boy * 0.3, x + boy * 0.06, taban)
    ctx.close_path()
    ctx.fill()
    for _ in range(46):
        aci = rnd.uniform(math.pi * 1.05, math.pi * 1.95)
        d = rnd.uniform(0.05, 0.42) * boy
        cx, cy = x + math.cos(aci) * d * 1.25, taban - boy * 0.68 + math.sin(aci) * d * 0.65
        ctx.arc(cx, cy, rnd.uniform(0.07, 0.15) * boy, 0, 2 * math.pi)
        ctx.fill()


def gul(ctx, x, y, r, koyu, orta, isik, tohum):
    """Halfeti kara gülü: iç içe yaprak katmanları."""
    rnd = random.Random(tohum)
    for kat in range(5, 0, -1):
        n = 5 + kat
        rr = r * kat / 5
        for i in range(n):
            aci = i / n * 2 * math.pi + kat * 0.7 + rnd.uniform(-0.1, 0.1)
            px, py = x + math.cos(aci) * rr * 0.35, y + math.sin(aci) * rr * 0.28
            ctx.save()
            ctx.translate(px, py)
            ctx.rotate(aci)
            ctx.scale(rr * 0.62, rr * 0.42)
            ctx.arc(0, 0, 1, 0, 2 * math.pi)
            ctx.restore()
            t = kat / 5
            g = cairo.RadialGradient(px, py - rr * 0.1, 0, px, py, rr * 0.7)
            g.add_color_stop_rgba(0, *hx(karis(orta, isik, 0.25 * (1 - t))))
            g.add_color_stop_rgba(1, *hx(koyu))
            ctx.set_source(g)
            ctx.fill_preserve()
            ctx.set_source_rgba(*hx(isik, 0.22))
            ctx.set_line_width(max(1, r * 0.02))
            ctx.stroke()


def yaprak(ctx, x, y, boy, aci, renk):
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(aci)
    ctx.move_to(0, 0)
    ctx.curve_to(boy * 0.3, -boy * 0.25, boy * 0.7, -boy * 0.2, boy, 0)
    ctx.curve_to(boy * 0.7, boy * 0.2, boy * 0.3, boy * 0.25, 0, 0)
    ctx.restore()
    ctx.set_source_rgba(*hx(renk))
    ctx.fill()


def sekizli_yildiz(ctx, x, y, r):
    """Selçuklu sekiz köşeli yıldızı (iki iç içe kare)."""
    for donus in (0, math.pi / 4):
        for i in range(4):
            aci = donus + i * math.pi / 2 + math.pi / 4
            p = (x + math.cos(aci) * r, y + math.sin(aci) * r)
            (ctx.move_to if i == 0 else ctx.line_to)(*p)
        ctx.close_path()


# ---------- duvar kâğıtları ----------

def bozboru(ctx, karanlik):
    """Bozbörü: Ağrı'nın iki tepesi, dolunay, kayada oturan kurt (Pardus 25 dağ serisinden ilham)."""
    if karanlik:
        gok(ctx, [(0, "#070B1C"), (0.45, ZEMIN), (0.75, "#24305A"), (1, "#2A1830")])
        samanyolu(ctx, 7)
        yildizlar(ctx, 900, 11, 0, 0.7)
        ay = ("#F4F1E6", "#9FB4E8")
        renkler = ["#2D3B66", "#212C50", "#18213F", "#10172E", "#090E1F"]
        kar = "#C9D6F0"
    else:
        gok(ctx, [(0, "#2F6FA8"), (0.4, "#78B4DA"), (0.68, "#F7C9A0"), (1, "#F09A7A")])
        yildizlar(ctx, 40, 11, 0, 0.25, 0.3)
        ay = ("#FFF7E8", "#FFD6A0")
        renkler = ["#8A9CC0", "#6A7EA8", "#4F6290", "#384872", "#222F52"]
        kar = "#FFFFFF"
    mx, my, mr = W * 0.68, H * 0.30, H * 0.13
    isilti(ctx, mx, my, mr * 4.2, ay[1], 0.45)
    g = cairo.RadialGradient(mx - mr * 0.3, my - mr * 0.3, mr * 0.1, mx, my, mr)
    g.add_color_stop_rgba(0, *hx(ay[0]))
    g.add_color_stop_rgba(1, *hx(karis(ay[0], ay[1], 0.35)))
    ctx.set_source(g)
    ctx.arc(mx, my, mr, 0, 2 * math.pi)
    ctx.fill()
    rnd = random.Random(3)
    for _ in range(9):  # ay lekeleri
        ctx.set_source_rgba(*hx(ay[1], 0.18))
        ctx.arc(mx + rnd.uniform(-0.6, 0.6) * mr, my + rnd.uniform(-0.6, 0.6) * mr, rnd.uniform(0.08, 0.22) * mr, 0, 2 * math.pi)
        ctx.fill()
    sirt(ctx, 0.66, 0.06, renkler[0], 1, [(0.30, 0.36, 0.11), (0.44, 0.20, 0.07)], kar=(kar, 0.40))
    pus(ctx, 0.45, 0.72, renkler[0], 0.45)
    sirt(ctx, 0.74, 0.08, renkler[1], 2, [(0.85, 0.10, 0.12)])
    sirt(ctx, 0.82, 0.07, renkler[2], 3, [(0.12, 0.06, 0.10)])
    pus(ctx, 0.70, 0.9, renkler[2], 0.3)
    pts = sirt(ctx, 0.92, 0.03, renkler[4], 4, [(0.73, 0.15, 0.09)], puruz=0.6)
    tepe = min(pts, key=lambda p: p[1])
    k = H * 0.15
    siluet(ctx, KURT, tepe[0] - k * 0.30, tepe[1] + k * 0.02, k, renkler[4])
    if karanlik:
        isilti(ctx, tepe[0], tepe[1] - k * 0.6, k * 1.6, "#9FB4E8", 0.12)
    tane(ctx, 5)
    vinyet(ctx, 0.4 if karanlik else 0.18)


def tulpar_kapadokya(ctx, karanlik):
    """Tulpar Kapadokya üstünde, balonlar (Pardus 23 Kapadokya fotoğrafının çizim karşılığı)."""
    if karanlik:
        gok(ctx, [(0, "#0A0F24"), (0.5, "#1E2A4F"), (0.8, "#5A2B4A"), (1, "#B44A3A")])
        yildizlar(ctx, 700, 21, 0, 0.6)
        gunes = None
        tas = ("#3A2A3A", "#241A2A", "#2E2236")
        balon_a = 0.9
    else:
        gok(ctx, [(0, "#3C8DC4"), (0.45, "#9ACBE6"), (0.75, "#FCD9A8"), (1, "#F6A76A")])
        gunes = (W * 0.22, H * 0.70)
        tas = ("#E7C49A", "#B98A62", "#F3DCC0")
        balon_a = 1.0
    if gunes:
        isilti(ctx, *gunes, H * 0.9, "#FFE6A8", 0.7)
        ctx.set_source_rgba(*hx("#FFF2CC"))
        ctx.arc(*gunes, H * 0.06, 0, 2 * math.pi)
        ctx.fill()
    else:
        isilti(ctx, W * 0.2, H * 1.0, H * 0.9, "#FF7A4A", 0.55)
    rnd = random.Random(8)
    renkler = [(AL, ALTIN), (GOK, "#FFFFFF"), ("#2E7D4F", ALTIN), (BORDO, "#F3DCC0"), ("#E86A1C", "#FFE08A")]
    for i in range(13):
        bx, by = rnd.uniform(0.04, 0.96) * W, rnd.uniform(0.12, 0.62) * H
        if 0.44 * W < bx < 0.80 * W and 0.08 * H < by < 0.46 * H:
            bx = bx - 0.40 * W if bx > 0.62 * W else bx + 0.40 * W
        r = rnd.uniform(0.012, 0.038) * H * (0.6 + by / H)
        c1, c2 = rnd.choice(renkler)
        balon(ctx, bx, by, r, c1, c2, balon_a * (0.75 + 0.25 * by / H))
    sirt(ctx, 0.74, 0.05, karis(tas[1], "#6B7FA8", 0.55 if not karanlik else 0.3), 41, [(0.7, 0.08, 0.2)])
    pus(ctx, 0.6, 0.8, "#FFFFFF" if not karanlik else "#3A2A4A", 0.25)
    taban = H * 0.97
    rnd = random.Random(12)
    for i in range(22):
        x = rnd.uniform(-0.02, 1.02) * W
        boy = rnd.uniform(0.12, 0.3) * H
        uzak = rnd.random() < 0.45
        sc = 0.6 if uzak else 1.0
        peri_bacasi(ctx, x, taban - (0.06 * H if uzak else 0), boy * 0.32 * sc, boy * sc,
                    karis(tas[0], tas[1], 0.3 if uzak else 0), tas[1], karis(tas[1], "#3A2416", 0.4))
    ctx.set_source_rgba(*hx(tas[1]))
    ctx.rectangle(0, taban - 2, W, H - taban + 2)
    ctx.fill()
    k = H * 0.20
    tulpar(ctx, W * 0.56, H * 0.34, k, "#F4E9D8" if karanlik else "#1E2A4F")
    if karanlik:
        isilti(ctx, W * 0.62, H * 0.30, k * 1.4, ALTIN, 0.18)
    tane(ctx, 6)
    vinyet(ctx, 0.35 if karanlik else 0.12)


def karagul(ctx, karanlik):
    """Karagül: Halfeti, Fırat kıyısında kara güller (Pisi Linux 2.4 'Karagül'den ilham)."""
    if karanlik:
        gok(ctx, [(0, "#100E2A"), (0.45, "#3A1C44"), (0.7, "#8A2A3A"), (1, "#2A1222")])
        yildizlar(ctx, 500, 31, 0, 0.5)
        su = ("#3A2448", "#1A1024")
        kaya = ("#5A3248", "#3A1E30")
    else:
        gok(ctx, [(0, "#4A5E9C"), (0.35, "#C98AA0"), (0.6, "#F6C39A"), (1, "#E8906A")])
        su = ("#7C8FBE", "#3E4C7C")
        kaya = ("#B87A5E", "#7A4A3C")
    isilti(ctx, W * 0.5, H * 0.52, H * 0.6, "#FF9A6A" if not karanlik else AL, 0.35)
    # Fırat'ın iki yakası: kat kat kalker yamaçlar
    for i, (taban, gen, ton) in enumerate([(0.50, 0.05, 0.0), (0.56, 0.06, 0.25), (0.62, 0.05, 0.5)]):
        sirt(ctx, taban, gen, karis(kaya[0], kaya[1], ton), 50 + i, [(0.15, 0.12, 0.12), (0.88, 0.10, 0.10)])
        pus(ctx, taban - 0.08, taban + 0.02, karis(kaya[0], "#FFFFFF", 0.2) if not karanlik else kaya[1], 0.25)
    g = cairo.LinearGradient(0, H * 0.6, 0, H)
    g.add_color_stop_rgba(0, *hx(su[0]))
    g.add_color_stop_rgba(1, *hx(su[1]))
    ctx.set_source(g)
    ctx.rectangle(0, H * 0.62, W, H * 0.38)
    ctx.fill()
    rnd = random.Random(52)
    for _ in range(160):  # su ışıltıları
        x, y = rnd.uniform(0.25, 0.75) * W, rnd.uniform(0.63, 0.8) * H
        ctx.set_source_rgba(1, 0.8, 0.7, rnd.uniform(0.05, 0.3))
        ctx.rectangle(x, y, rnd.uniform(8, 40) * S, 1.6 * S)
        ctx.fill()
    # ön planda kara güller
    yesil = "#1F2E22" if karanlik else "#2E4A32"
    for i in range(14):
        x = W * (0.02 + rnd.random() * 0.3) if i % 2 else W * (0.72 + rnd.random() * 0.28)
        y = H * rnd.uniform(0.82, 1.02)
        yaprak(ctx, x, y + H * 0.03, H * rnd.uniform(0.05, 0.09), rnd.uniform(-3.0, -0.2), yesil)
    for i, (gx, gy, gr) in enumerate([(0.10, 0.86, 0.075), (0.22, 0.95, 0.06), (0.04, 0.99, 0.05),
                                       (0.86, 0.88, 0.08), (0.96, 0.80, 0.05), (0.76, 0.98, 0.055)]):
        gul(ctx, gx * W, gy * H, gr * H, "#0C0408", "#3A0A14", "#7A1A2A" if karanlik else "#9A2236", 60 + i)
    tane(ctx, 7)
    vinyet(ctx, 0.45 if karanlik else 0.2)


def kilim(ctx, karanlik):
    """Kilim mozaiği: Selçuklu yıldızı, koçboynuzu, kurt izi (Pardus 23 mozaiğinden ilham)."""
    zemin, cizgi, vurgu, ikinci = (ZEMIN, "#2C3A68", ALTIN, AL) if karanlik else ("#F4ECDD", "#D9C7A6", BORDO, "#1E5A8A")
    ctx.set_source_rgba(*hx(zemin))
    ctx.paint()
    hucre = H / 9
    for j in range(-1, 11):
        for i in range(-1, int(W / hucre) + 2):
            cx, cy = (i + 0.5) * hucre + (hucre / 2 if j % 2 else 0), (j + 0.5) * hucre
            # sağa doğru yoğunlaşan desen (sol taraf masaüstü simgeleri için sade)
            yog = max(0.0, min(1.0, (cx / W - 0.35) / 0.4))
            if yog <= 0:
                continue
            ctx.set_line_width(2.2 * S)
            ctx.set_source_rgba(*hx(cizgi, 0.9 * yog))
            ctx.rectangle(cx - hucre * 0.46, cy - hucre * 0.46, hucre * 0.92, hucre * 0.92)
            ctx.stroke()
            tur = (i * 7 + j * 3) % 4
            ctx.set_source_rgba(*hx(vurgu if tur != 2 else ikinci, yog))
            if tur == 0:
                sekizli_yildiz(ctx, cx, cy, hucre * 0.32)
                ctx.fill()
                ctx.set_source_rgba(*hx(zemin))
                ctx.arc(cx, cy, hucre * 0.09, 0, 2 * math.pi)
                ctx.fill()
            elif tur == 1:  # koçboynuzu
                for sx in (-1, 1):
                    ctx.move_to(cx, cy + hucre * 0.25)
                    ctx.curve_to(cx + sx * hucre * 0.05, cy - hucre * 0.2, cx + sx * hucre * 0.38, cy - hucre * 0.28,
                                 cx + sx * hucre * 0.3, cy - hucre * 0.02)
                    ctx.curve_to(cx + sx * hucre * 0.24, cy + hucre * 0.12, cx + sx * hucre * 0.12, cy + hucre * 0.0,
                                 cx + sx * hucre * 0.16, cy - hucre * 0.1)
                ctx.set_line_width(hucre * 0.07)
                ctx.stroke()
            elif tur == 2:  # baklava (eli belinde)
                for s in (1, 0.55):
                    ctx.move_to(cx, cy - hucre * 0.36 * s)
                    ctx.line_to(cx + hucre * 0.26 * s, cy)
                    ctx.line_to(cx, cy + hucre * 0.36 * s)
                    ctx.line_to(cx - hucre * 0.26 * s, cy)
                    ctx.close_path()
                    ctx.set_line_width(hucre * 0.06)
                    ctx.stroke()
            else:  # kurt izi
                ctx.save()
                ctx.translate(cx, cy + hucre * 0.08)
                ctx.scale(hucre * 0.13, hucre * 0.11)
                ctx.arc(0, 0, 1, 0, 2 * math.pi)
                ctx.restore()
                ctx.fill()
                for k, (dx, dy) in enumerate([(-0.17, -0.12), (-0.06, -0.21), (0.06, -0.21), (0.17, -0.12)]):
                    ctx.arc(cx + dx * hucre, cy + dy * hucre, hucre * 0.045, 0, 2 * math.pi)
                    ctx.fill()
    # sol kenardan gelen yumuşak geçiş + mühür
    g = cairo.LinearGradient(W * 0.3, 0, W * 0.75, 0)
    g.add_color_stop_rgba(0, *hx(zemin, 1))
    g.add_color_stop_rgba(1, *hx(zemin, 0))
    ctx.set_source(g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()
    if karanlik:
        isilti(ctx, W * 0.86, H * 0.82, H * 0.7, AL, 0.18)
    muhur(ctx, W * 0.2, H * 0.48, H * 0.11, vurgu, 0.16 if karanlik else 0.12)
    tane(ctx, 8, 0.025)


def turkmen_gol(ctx, karanlik):
    """Türkmen halısı gölleri (Türkmen Linux'tan ilham): göbek göl dizisi, kenar suyu."""
    zemin = "#5A0F1A" if karanlik else "#8E1B26"
    ctx.set_source_rgba(*hx(zemin))
    ctx.paint()
    g = cairo.RadialGradient(W * 0.5, H * 0.45, 0, W * 0.5, H * 0.45, W * 0.7)
    g.add_color_stop_rgba(0, 1, 1, 1, 0.06)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.45 if karanlik else 0.25)
    ctx.set_source(g)
    ctx.paint()
    lac, kum, beyaz = ("#101632", "#C9A46A", "#E8DCC4")
    gx, gy = W / 7, H / 3.2
    for j in range(-1, 5):
        for i in range(-1, 9):
            cx, cy = (i + 0.5) * gx + (gx / 2 if j % 2 else 0), (j + 0.5) * gy
            # göl: basık sekizgen
            ctx.save()
            ctx.translate(cx, cy)
            ctx.scale(gx * 0.40, gy * 0.36)
            for k in range(8):
                aci = k * math.pi / 4 + math.pi / 8
                (ctx.move_to if k == 0 else ctx.line_to)(math.cos(aci), math.sin(aci))
            ctx.close_path()
            ctx.restore()
            ctx.set_source_rgba(*hx(karis(zemin, "#000000", 0.25)))
            ctx.fill_preserve()
            ctx.set_source_rgba(*hx(kum, 0.9))
            ctx.set_line_width(3 * S)
            ctx.stroke()
            for q, renk in enumerate([lac, beyaz, lac, kum]):  # dörde bölünmüş iç
                ctx.save()
                ctx.translate(cx, cy)
                ctx.rotate(q * math.pi / 2)
                ctx.move_to(0, 0)
                ctx.line_to(gx * 0.24, 0)
                ctx.line_to(gx * 0.17, -gy * 0.20)
                ctx.line_to(0, -gy * 0.26)
                ctx.close_path()
                ctx.restore()
                ctx.set_source_rgba(*hx(renk, 0.85))
                ctx.fill()
            ctx.set_source_rgba(*hx(zemin))
            sekizli_yildiz(ctx, cx, cy, gy * 0.07)
            ctx.fill()
            # aradaki küçük göller
            ctx.set_source_rgba(*hx(kum, 0.6))
            sekizli_yildiz(ctx, cx + gx / 2, cy + gy / 2 - gy / 2, gy * 0.05)
            ctx.fill()
    for y0 in (0, H - H * 0.05):  # kenar suyu
        ctx.set_source_rgba(*hx(lac))
        ctx.rectangle(0, y0, W, H * 0.05)
        ctx.fill()
        for i in range(int(W / (H * 0.05)) + 1):
            ctx.set_source_rgba(*hx(kum, 0.8))
            x = i * H * 0.05
            ctx.move_to(x, y0 + H * 0.025)
            ctx.line_to(x + H * 0.0125, y0 + H * 0.01)
            ctx.line_to(x + H * 0.025, y0 + H * 0.025)
            ctx.line_to(x + H * 0.0125, y0 + H * 0.04)
            ctx.close_path()
            ctx.fill()
    tane(ctx, 9, 0.05)
    vinyet(ctx, 0.5 if karanlik else 0.3)


def gok_ada(ctx, karanlik):
    """Gök ada: göğe yükselen ada, çınar, Bozbörü; ufukta doğan güneş (Pardus 23 'gök ada'dan ilham)."""
    if karanlik:
        gok(ctx, [(0, "#060A1A"), (0.6, LACIVERT), (1, "#3A1A3A")])
        samanyolu(ctx, 71, 0.14)
        yildizlar(ctx, 800, 72, 0, 0.9)
        ada, yesil, gunes = "#0C1226", "#0F1A30", (AL, "#FF8A5A")
    else:
        gok(ctx, [(0, "#1E7FC4"), (0.6, "#7EC8EC"), (1, "#E8F4FA")])
        yildizlar(ctx, 30, 72, 0, 0.3, 0.25)
        ada, yesil, gunes = "#2A3A63", "#253457", (ALTIN, "#FFE9A0")
    # bulut denizi
    rnd = random.Random(73)
    bulut = "#FFFFFF" if not karanlik else "#2A3560"
    for i in range(70):
        x, y = rnd.uniform(-0.05, 1.05) * W, H * (0.88 + rnd.uniform(-0.05, 0.08))
        r = rnd.uniform(0.05, 0.12) * H
        isilti(ctx, x, y, r, bulut, 0.5 if not karanlik else 0.35)
    # ada
    ax, ay, aw = W * 0.70, H * 0.58, W * 0.24
    isilti(ctx, ax, ay - H * 0.25, H * 0.5, gunes[1], 0.35)
    rnd = random.Random(75)
    alt = []
    n = 26
    for i in range(n + 1):
        t = i / n
        derin = math.sin(t * math.pi) ** 1.4 * H * 0.30 * (0.75 + 0.25 * math.sin(t * 9.0))
        alt.append((ax - aw / 2 + aw * t + rnd.uniform(-0.01, 0.01) * aw, ay + derin + rnd.uniform(-0.012, 0.012) * H))
    ctx.move_to(ax - aw / 2, ay)
    for p_ in alt:
        ctx.line_to(*p_)
    ctx.line_to(ax + aw / 2, ay)
    ctx.close_path()
    g = cairo.LinearGradient(0, ay, 0, ay + H * 0.3)
    g.add_color_stop_rgba(0, *hx(karis(ada, "#FFFFFF", 0.10)))
    g.add_color_stop_rgba(1, *hx(karis(ada, "#000000", 0.45)))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.save()
    ctx.clip()
    for k in range(1, 7):  # kaya katmanları
        yy = ay + k * H * 0.035
        ctx.move_to(ax - aw / 2, yy)
        for i in range(30):
            ctx.line_to(ax - aw / 2 + aw * i / 29, yy + rnd.uniform(-0.006, 0.006) * H)
        ctx.set_source_rgba(*hx("#FFFFFF" if karanlik else "#000000", 0.06))
        ctx.set_line_width(2.2 * S)
        ctx.stroke()
    ctx.restore()
    ctx.set_source_rgba(*hx(karis(ada, "#000000", 0.3)))
    ctx.set_line_width(2.0 * S)
    for i in range(14):  # sarkan kökler
        x0 = ax - aw * 0.4 + aw * 0.8 * rnd.random()
        y0 = ay + H * 0.04 + rnd.random() * H * 0.08
        ctx.move_to(x0, y0)
        ctx.curve_to(x0 + rnd.uniform(-8, 8) * S, y0 + 30 * S, x0 + rnd.uniform(-14, 14) * S, y0 + 60 * S,
                     x0 + rnd.uniform(-10, 10) * S, y0 + rnd.uniform(70, 150) * S)
        ctx.stroke()
    sx = ax + aw * 0.36  # şelale
    lg = cairo.LinearGradient(0, ay, 0, ay + H * 0.42)
    lg.add_color_stop_rgba(0, *hx("#CFEFFF", 0.85))
    lg.add_color_stop_rgba(1, *hx("#CFEFFF", 0))
    ctx.set_source(lg)
    ctx.rectangle(sx, ay - 2, 7 * S, H * 0.42)
    ctx.fill()
    isilti(ctx, sx + 3 * S, ay + H * 0.42, H * 0.05, "#FFFFFF", 0.25)
    ctx.save()
    ctx.translate(ax, ay)
    ctx.scale(aw / 2, H * 0.02)
    ctx.arc(0, 0, 1, math.pi, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(*hx(yesil))
    ctx.fill()
    cinar(ctx, ax - aw * 0.1, ay, H * 0.30, yesil, 74)
    siluet(ctx, KURT, ax + aw * 0.16, ay - 1, H * 0.075, yesil)
    # güneş: ufuk + doğan güneş (mühürden)
    gx, gy, gr = ax + aw * 0.02, ay - H * 0.36, H * 0.08
    ctx.set_source_rgba(*hx(gunes[0], 0.95))
    ctx.arc(gx, gy, gr, math.pi, 2 * math.pi)
    ctx.fill()
    ctx.set_line_width(H * 0.006)
    for i in range(9):
        aci = math.pi + math.pi * (i + 0.5) / 9
        ctx.move_to(gx + math.cos(aci) * gr * 1.25, gy + math.sin(aci) * gr * 1.25)
        ctx.line_to(gx + math.cos(aci) * gr * 1.7, gy + math.sin(aci) * gr * 1.7)
    ctx.stroke()
    ctx.rectangle(gx - gr * 2.2, gy + gr * 0.12, gr * 4.4, H * 0.006)
    ctx.fill()
    # kayan yıldız
    lg = cairo.LinearGradient(W * 0.3, H * 0.18, W * 0.42, H * 0.12)
    lg.add_color_stop_rgba(0, 1, 1, 1, 0)
    lg.add_color_stop_rgba(1, 1, 1, 1, 0.8)
    ctx.set_source(lg)
    ctx.set_line_width(2.5 * S)
    ctx.move_to(W * 0.3, H * 0.18)
    ctx.line_to(W * 0.42, H * 0.12)
    ctx.stroke()
    tane(ctx, 10, 0.03)
    vinyet(ctx, 0.35 if karanlik else 0.1)


def van(ctx, karanlik):
    """Van Gölü ve Süphan, gölde yansıma, kıyıda Van kedisi (iki renk göz)."""
    if karanlik:
        gok(ctx, [(0, "#05081A"), (0.55, "#1B2650"), (0.62, "#2A3A6A")])
        samanyolu(ctx, 81, 0.2)
        yildizlar(ctx, 1000, 82, 0, 0.55)
        dag, gol = ("#2A3666", "#C8D6F2"), ("#17224A", "#070B1E")
    else:
        gok(ctx, [(0, "#2C7EC0"), (0.45, "#8CC6E8"), (0.62, "#E2F0F8")])
        dag, gol = ("#6F84B4", "#FFFFFF"), ("#2E8AC4", "#12507E")
    pts = sirt(ctx, 0.60, 0.02, dag[0], 90, [(0.62, 0.30, 0.16)], puruz=0.5, kar=(dag[1], 0.38))
    # göl + yansıma
    g = cairo.LinearGradient(0, H * 0.6, 0, H)
    g.add_color_stop_rgba(0, *hx(gol[0]))
    g.add_color_stop_rgba(1, *hx(gol[1]))
    ctx.set_source(g)
    ctx.rectangle(0, H * 0.6, W, H * 0.4)
    ctx.fill()
    ctx.save()
    ctx.rectangle(0, H * 0.6, W, H * 0.4)
    ctx.clip()
    ctx.move_to(-10, H * 0.6)
    for x, y in pts:
        ctx.line_to(x, H * 1.2 - y)
    ctx.line_to(W + 10, H * 0.6)
    ctx.close_path()
    ctx.set_source_rgba(*hx(dag[0], 0.45))
    ctx.fill()
    rnd = random.Random(91)
    for _ in range(300):
        x, y = rnd.uniform(0, W), rnd.uniform(0.61, 1.0) * H
        ctx.set_source_rgba(1, 1, 1, rnd.uniform(0.03, 0.18))
        ctx.rectangle(x, y, rnd.uniform(20, 90) * S, 1.5 * S)
        ctx.fill()
    ctx.restore()
    # kıyı ve kedi
    kiyi = "#03050C" if karanlik else "#1E2A4F"
    ctx.move_to(0, H)
    ctx.curve_to(W * 0.1, H * 0.86, W * 0.22, H * 0.88, W * 0.3, H * 0.93)
    ctx.curve_to(W * 0.36, H * 0.97, W * 0.42, H, W * 0.45, H)
    ctx.close_path()
    ctx.set_source_rgba(*hx(kiyi))
    ctx.fill()
    k = H * 0.19
    kx, ky = W * 0.15, H * 0.90
    siluet(ctx, KEDI, kx, ky, k, kiyi)
    ctx.move_to(kx + 0.38 * k, ky)  # kuyruk
    ctx.curve_to(kx + 0.7 * k, ky - 0.05 * k, kx + 0.75 * k, ky - 0.3 * k, kx + 0.62 * k, ky - 0.42 * k)
    ctx.set_source_rgba(*hx(kiyi))
    ctx.set_line_width(k * 0.07)
    ctx.stroke()
    for gxo, renk in ((0.13, "#3EA6FF"), (0.20, "#FFC83A")):
        isilti(ctx, kx + gxo * k, ky - 0.62 * k, k * 0.08, renk, 0.9)
        ctx.set_source_rgba(*hx(renk))
        ctx.arc(kx + gxo * k, ky - 0.62 * k, k * 0.018, 0, 2 * math.pi)
        ctx.fill()
    tane(ctx, 11, 0.03)
    vinyet(ctx, 0.4 if karanlik else 0.12)


def otuken(ctx, karanlik):
    """Ötüken bozkırı ve yazıt taşı (Pardus 25 'Bilge' adından ilham: Bilge Kağan yazıtı)."""
    if karanlik:
        gok(ctx, [(0, "#070A1C"), (0.55, "#1E2A4F"), (0.8, "#6A2A3A"), (1, "#C25A3A")])
        yildizlar(ctx, 700, 101, 0, 0.6)
        renkler = ["#3A2A44", "#2A1E36", "#1A1426"]
        tas_renk, yazi = "#120E1C", "#FFCC00"
    else:
        gok(ctx, [(0, "#3B7FB8"), (0.5, "#A8D0E8"), (0.8, "#F5D8A8"), (1, "#F0B070")])
        renkler = ["#9A9AB8", "#7A8A70", "#5A6A48"]
        tas_renk, yazi = "#4A3E36", "#F3DCC0"
    isilti(ctx, W * 0.74, H * 0.74, H * 0.7, "#FFB060", 0.45)
    sirt(ctx, 0.68, 0.06, renkler[0], 102, [(0.2, 0.10, 0.2), (0.6, 0.06, 0.25)])
    pus(ctx, 0.55, 0.75, renkler[0], 0.35)
    sirt(ctx, 0.78, 0.04, renkler[1], 103, puruz=0.5)
    sirt(ctx, 0.88, 0.02, renkler[2], 104, puruz=0.3)
    # bozkır otları
    rnd = random.Random(105)
    ctx.set_line_width(1.6 * S)
    for _ in range(int(1800 * S)):
        x, y = rnd.uniform(0, W), rnd.uniform(0.88, 1.0) * H
        ctx.set_source_rgba(*hx(karis(renkler[2], "#C9A46A" if not karanlik else "#3A2A44", rnd.random() * 0.5)))
        ctx.move_to(x, y + 10 * S)
        ctx.line_to(x + rnd.uniform(-6, 6) * S, y - rnd.uniform(8, 26) * S)
        ctx.stroke()
    # yazıt taşı
    tx, tb, tw, th = W * 0.30, H * 0.93, H * 0.12, H * 0.42
    ctx.move_to(tx - tw / 2, tb)
    ctx.line_to(tx - tw / 2, tb - th + tw * 0.4)
    ctx.curve_to(tx - tw / 2, tb - th - tw * 0.05, tx + tw / 2, tb - th - tw * 0.05, tx + tw / 2, tb - th + tw * 0.4)
    ctx.line_to(tx + tw / 2, tb)
    ctx.close_path()
    g = cairo.LinearGradient(tx - tw / 2, 0, tx + tw / 2, 0)
    g.add_color_stop_rgba(0, *hx(karis(tas_renk, "#FFFFFF", 0.12)))
    g.add_color_stop_rgba(1, *hx(tas_renk))
    ctx.set_source(g)
    ctx.fill()
    # Orhun harfleriyle "Türük" (𐱅𐰇𐰼𐰰) — yazıtta geçen gerçek sözcük; harf biçimleri çizgiyle
    ctx.set_source_rgba(*hx(yazi, 0.7))
    ctx.set_line_width(tw * 0.035)
    satir = tw * 0.18
    harfler = [
        [((0, 0), (0, 1)), ((0, 0.3), (0.5, 0)), ((0, 0.3), (-0.5, 0))],          # t (𐱅)
        [((0, 0), (0, 1)), ((0, 0.5), (0.45, 0.2)), ((0.45, 0.2), (0.45, 0.8))],  # ü (𐰇)
        [((0, 0), (0, 1)), ((0, 0.15), (0.45, 0.45)), ((0.45, 0.45), (0, 0.65))],  # r (𐰼)
        [((-0.4, 0), (0.4, 1)), ((0.4, 0), (-0.4, 1))],                             # k (𐰰)
    ]
    for s in range(3):
        for i, h in enumerate(harfler):
            ox, oy = tx - tw * 0.3 + i * tw * 0.2, tb - th + tw * 0.55 + s * satir * 2.2
            for (x1, y1), (x2, y2) in h:
                ctx.move_to(ox + x1 * satir * 0.7, oy + y1 * satir * 1.4)
                ctx.line_to(ox + x2 * satir * 0.7, oy + y2 * satir * 1.4)
        ctx.stroke()
    # süzülen kartal
    ctx.set_source_rgba(*hx(renkler[2]))
    for kx, ky, ks in ((0.62, 0.22, 1.0), (0.68, 0.27, 0.6)):
        x, y, k = W * kx, H * ky, H * 0.05 * ks
        ctx.move_to(x - k, y)
        ctx.curve_to(x - k * 0.5, y - k * 0.35, x - k * 0.2, y - k * 0.1, x, y + k * 0.05)
        ctx.curve_to(x + k * 0.2, y - k * 0.1, x + k * 0.5, y - k * 0.35, x + k, y)
        ctx.curve_to(x + k * 0.5, y - k * 0.15, x + k * 0.2, y + k * 0.05, x, y + k * 0.15)
        ctx.curve_to(x - k * 0.2, y + k * 0.05, x - k * 0.5, y - k * 0.15, x - k, y)
        ctx.fill()
    tane(ctx, 12, 0.035)
    vinyet(ctx, 0.4 if karanlik else 0.15)


def pamukkale(ctx, karanlik):
    """Pamukkale travertenleri: kat kat beyaz teras, turkuaz havuzlar."""
    if karanlik:
        gok(ctx, [(0, "#0A0F28"), (0.4, "#2A3A6A"), (0.55, "#E07A5A")])
        yildizlar(ctx, 400, 111, 0, 0.35)
        traverten, havuz, golge = "#C8C4D8", "#2A8AAA", "#5A5A7A"
    else:
        gok(ctx, [(0, "#3C8DC4"), (0.35, "#9ACBE6"), (0.5, "#FBE4C4")])
        traverten, havuz, golge = "#FBF8F2", "#4CC6D8", "#C9CDD8"
    sirt(ctx, 0.42, 0.05, "#7A8AA8" if not karanlik else "#2A3050", 112, [(0.3, 0.08, 0.3)])
    rnd = random.Random(113)
    satir_s = 9
    for j in range(satir_s):
        y = H * (0.42 + j * 0.068)
        ctx.set_source_rgba(*hx(traverten))
        ctx.rectangle(0, y, W, H)
        ctx.fill()
        x = -rnd.uniform(0, 0.1) * W
        while x < W:
            gen = rnd.uniform(0.08, 0.2) * W
            # havuz
            ctx.move_to(x, y + H * 0.012)
            ctx.curve_to(x + gen * 0.2, y + H * 0.004, x + gen * 0.8, y + H * 0.004, x + gen, y + H * 0.012)
            ctx.curve_to(x + gen * 0.95, y + H * 0.04, x + gen * 0.05, y + H * 0.04, x, y + H * 0.012)
            ctx.close_path()
            g = cairo.LinearGradient(0, y, 0, y + H * 0.04)
            g.add_color_stop_rgba(0, *hx(karis(havuz, "#FFFFFF", 0.35)))
            g.add_color_stop_rgba(1, *hx(havuz))
            ctx.set_source(g)
            ctx.fill()
            # sarkıt perde
            for k in range(int(gen / (14 * S))):
                sx = x + k * 14 * S + rnd.uniform(0, 8) * S
                boy = rnd.uniform(0.012, 0.032) * H
                ctx.set_source_rgba(*hx(golge, 0.55))
                ctx.rectangle(sx, y + H * 0.04, 4 * S, boy)
                ctx.fill()
            x += gen + rnd.uniform(0.005, 0.03) * W
    tane(ctx, 13, 0.025)
    vinyet(ctx, 0.35 if karanlik else 0.1)


def gece_dalga(ctx, karanlik):
    """Sade soyut dalgalar (Pardus 25 soyut serisinden ilham): masaüstü simgelerine en rahat zemin."""
    if karanlik:
        gok(ctx, [(0, ZEMIN), (1, "#1B1430")])
        renkler = [LACIVERT, "#2A2050", BORDO, AL]
    else:
        gok(ctx, [(0, "#F7F3EC"), (1, "#EDE4D6")])
        renkler = ["#E6DCCB", "#D9CBB4", "#E9B7A0", "#E30A17"]
    for i, renk in enumerate(renkler):
        f = gurultu(120 + i, 3)
        taban = 0.55 + i * 0.11
        ctx.move_to(-10, H + 10)
        for px in range(-10, W + 20, int(6 * S)):
            x = px / W
            ctx.line_to(px, H * (taban - 0.10 * f(x * 0.9) - 0.12 * x))
        ctx.line_to(W + 10, H + 10)
        ctx.close_path()
        ctx.set_source_rgba(*hx(renk, 0.95 if i < 3 else 0.85))
        ctx.fill()
    if karanlik:
        isilti(ctx, W * 0.85, H * 0.85, H * 0.6, AL, 0.25)
    muhur(ctx, W * 0.82, H * 0.30, H * 0.07, ALTIN if karanlik else BORDO, 0.5)
    tane(ctx, 14, 0.02)


DUVARLAR = [
    ("bozboru", bozboru, "Bozbörü"),
    ("tulpar-kapadokya", tulpar_kapadokya, "Tulpar · Kapadokya"),
    ("karagul", karagul, "Karagül · Halfeti"),
    ("gok-ada", gok_ada, "Gök Ada"),
    ("van-golu", van, "Van Gölü"),
    ("otuken", otuken, "Ötüken"),
    ("kilim", kilim, "Kilim"),
    ("turkmen-gol", turkmen_gol, "Türkmen Gölü"),
    ("dalga", gece_dalga, "Dalga"),
]


def main():
    CIKTI.mkdir(parents=True, exist_ok=True)
    secili = set(sys.argv[3].split(",")) if len(sys.argv) > 3 else None
    for ad, f, _ in DUVARLAR:
        if secili and ad not in secili:
            continue
        for karanlik, ek in ((True, "karanlik"), (False, "aydinlik")):
            yuzey = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
            ctx = cairo.Context(yuzey)
            f(ctx, karanlik)
            yol = CIKTI / f"{ad}-{ek}.png"
            yuzey.write_to_png(str(yol))
            print(yol, flush=True)


if __name__ == "__main__":
    main()
