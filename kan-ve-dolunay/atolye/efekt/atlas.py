# Efekt atlası: 512x512, 16 hücre (4x4, hücre 128 px). Kanallar: R biçim (örtü), G beyaz çekirdek / parlak kenar, B iç gölge ve ayrıntı.
# Çalıştır: bl/bin/python ef/atlas.py  ->  kan-ve-dolunay/veri/efekt.png
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Denizproje/kan-ve-dolunay/veri/efekt.png'
H, SS = 128, 4; N = H * SS
yy, xx = np.mgrid[0:N, 0:N]; X = (xx + .5) / N * 2 - 1; Y = 1 - (yy + .5) / N * 2  # Y yukarı
R = np.hypot(X, Y); TH = np.arctan2(Y, X)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
rng = np.random.default_rng(7)
def deger(px, py, tohum):  # değer gürültüsü
    t = np.random.default_rng(tohum).random((64, 64)); i = np.floor(px).astype(int); j = np.floor(py).astype(int); u = px - i; v = py - j; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v)
    f = lambda a, b: t[a % 64, b % 64]; return (f(i, j) * (1 - u) + f(i + 1, j) * u) * (1 - v) + (f(i, j + 1) * (1 - u) + f(i + 1, j + 1) * u) * v
def fbm(px, py, tohum, k=5):
    s, a, t = 0, .5, 0
    for o in range(k): s = s + a * deger(px, py, tohum + o); t += a; px = px * 2.03 + 5.1; py = py * 2.03 + 1.7; a *= .5
    return s / t
cerceve = lambda m=.93: ss(1., m, np.maximum(np.abs(X), np.abs(Y)))
bos = lambda: np.zeros((N, N))
def cizim(f, bulan=0):  # PIL ile çokgen: f(d, p) ; p: [-1,1] -> piksel
    im = Image.new('L', (N, N), 0); d = ImageDraw.Draw(im); p = lambda L: [((x + 1) / 2 * N, (1 - y) / 2 * N) for x, y in L]; f(d, p)
    if bulan: im = im.filter(ImageFilter.GaussianBlur(bulan * SS))
    return np.asarray(im, float) / 255
def yumusat(a, px): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(px * SS)), float) / 255
hucre = [None] * 16

# 0 duman: kıvrılan yumuşak bulut; G üstten gelen ışık, B iç doku
wx = fbm(X * 1.7 + 3, Y * 1.7 + 9, 11) - .5; wy = fbm(X * 1.7 + 20, Y * 1.7 + 2, 23) - .5
n = fbm(X * 1.9 + wx * 2.4 + 8, Y * 1.9 + wy * 2.4 + 4, 31)
yog = lambda dx, dy: np.clip(1 - np.hypot(X + .06 + dx + wx * .42, Y - .04 + dy + wy * .42) / .98, 0, 1) ** 1.10 * (.35 + 1.25 * np.clip(fbm(X * 1.9 + dx * 1.9 + wx * 2.4 + 8, Y * 1.9 + dy * 1.9 + wy * 2.4 + 4, 31) - .12, 0, 1))
d0 = yog(0, 0); isik = np.clip(.5 + (d0 - yog(-.05, .16)) * 1.9, 0, 1)
hucre[0] = (ss(.03, .72, d0) * cerceve(.86), isik, np.clip(n * 1.2 - .1, 0, 1))

# 1 şerit: solda kuyruk, sağda baş
t = np.clip((X + .93) / 1.80, 0, 1); yuv = np.sqrt(np.clip(1 - (np.clip(X - .62, 0, 9) / .27) ** 2, 1e-4, 1)); w = (.018 + .125 * t ** 1.6) * yuv; ramp = t ** 1.4
hucre[1] = ((np.exp(-(Y / w) ** 2) * ramp + .34 * np.exp(-(np.hypot(np.clip(X - .62, 0, 9), Y) / .17) ** 1.5) * ramp * t) * (X > -.93), np.exp(-(Y / (w * .42)) ** 2) * t ** 2.4, np.ones((N, N)) * .5)

# 2 pençe: yan yana üç yırtık (şeride sarılır: x boyunca). Baş sağda.
A, G = bos(), bos()
for (y0, a, b, k, e) in [(.56, -.90, .80, .95, .05), (.02, -.96, .95, 1.25, -.02), (-.54, -.84, .74, .90, -.06)]:
    t = np.clip((X - a) / (b - a), 0, 1); ic = (X > a) & (X < b); yc = y0 + e * np.sin(t * 3.1); kal = .205 * k * t ** .80 * (1 - t) ** .30 * (.80 + .42 * fbm(X * 5 + y0 * 7, Y * 0 + y0, 51, 3))
    lif = fbm(X * 2.6 + 4, Y * 17 + y0 * 3, 61, 3); d = np.abs(Y - yc) / np.maximum(kal, 1e-4); yirt = ss(.30, .62, lif + t * .55); s = ss(1.08, .55, d) * ic * (.25 + .75 * yirt) * ss(0, .16, t)
    A = np.maximum(A, s); A = np.maximum(A, .22 * np.exp(-np.maximum(d - 1, 0) * 1.25) * ic * ss(0, .3, t) * ss(1, .90, t)); G = np.maximum(G, ss(.62, .05, d) * ic * ss(.12, .75, t) * (.4 + .6 * yirt))
hucre[2] = (A * cerceve(.95), G, np.ones((N, N)) * .5)

# 3 halka
hucre[3] = (np.clip(np.exp(-((R - .84) / .034) ** 2) + .34 * ss(.30, .84, R) ** 2.2 * (R < .84) + .30 * np.exp(-np.abs(R - .84) / .05), 0, 1) * ss(.97, .90, R), np.exp(-((R - .845) / .018) ** 2), np.ones((N, N)) * .5)

# 4 taç yaprağı: dibi solda dar, ucu sağda geniş ve hafif çentikli, bir kenarı kıvrık
t = np.clip((X + .88) / 1.72, 0, 1); en = .64 * np.sqrt(np.clip(np.sin(np.pi * t ** 1.42), 0, 1)) * (.90 + .10 * np.sin(t * 9 + 1)); uc = .84 - .10 * np.exp(-((Y - .06) / .13) ** 2) + .05 * np.cos(Y * 6)
ye = Y - .07 * np.sin(t * 2.6); ic = ss(1.0, .93, np.abs(ye) / np.maximum(en, 1e-3)) * (X > -.88) * ss(uc + .02, uc - .02, X)
damar = .5 + .5 * np.cos(np.arctan2(ye, X + 1.15) * 46 + fbm(X * 3, Y * 3, 71, 3) * 3); kiv = np.clip(ye / np.maximum(en, 1e-3), -1, 1)
golge = np.clip(.40 + .42 * t + .24 * kiv - .10 * damar * t - .30 * np.exp(-(kiv / .10) ** 2) * (1 - t) + .16 * (fbm(X * 4, Y * 4, 81, 4) - .5), 0, 1)
hucre[4] = (ic, ic * ss(.58, .93, kiv) * ss(.18, .5, t) * .95, golge)

# 5, 6 yarasa: kanat yukarı, kanat aşağı (beş dilimli kenar)
def yarasa(kalk):
    def f(d, p):
        for s in (-1, 1):
            if kalk: ust = [(0, .10), (.20, .22), (.42, .56), (.60, .66), (.92, .80)]; alt = [(.92, .80), (.80, .42), (.70, .40), (.60, .10), (.47, .12), (.36, -.16), (.25, -.12), (.12, -.26), (0, -.24)]
            else: ust = [(0, .14), (.18, .26), (.44, .30), (.62, .20), (.92, -.44)]; alt = [(.92, -.44), (.72, -.22), (.62, -.34), (.50, -.14), (.40, -.32), (.28, -.10), (.20, -.26), (.10, -.18), (0, -.30)]
            ic_ = lambda L: [(x * s, y) for x, y in L]
            def yay(L):  # kenarı yumuşat (Catmull-Rom)
                o = []; q = [L[0]] + L + [L[-1]]
                for i in range(1, len(q) - 2):
                    for u in np.linspace(0, 1, 10, endpoint=False):
                        a, b, c, e = map(np.array, q[i - 1:i + 3]); o.append(tuple(.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - e) * u * u + (-a + 3 * b - 3 * c + e) * u ** 3)))
                return o + [L[-1]]
            sivri = [alt[0]]
            for i in range(0, len(alt) - 2, 2):
                a, m, b = map(np.array, alt[i:i + 3])
                for u in np.linspace(0, 1, 12)[1:]: sivri.append(tuple((1 - u) ** 2 * a + 2 * u * (1 - u) * (m + (m - (a + b) / 2) * .55) + u * u * b))
            d.polygon(p(ic_(yay(ust) + sivri)), fill=255)
        d.ellipse(p([(-.115, .20), (.115, -.34)]), fill=255); d.ellipse(p([(-.105, .36), (.105, .13)]), fill=255)
        for s in (-1, 1): d.polygon(p([(s * .02, .30), (s * .10, .52), (s * .115, .24)]), fill=255)
    a = cizim(f); goz = cizim(lambda d, p: [d.ellipse(p([(s * .045 - .024, .285), (s * .045 + .024, .237)]), fill=255) for s in (-1, 1)], .5)
    kaburga = bos()
    for u in (.30, .55, .80): kaburga = np.maximum(kaburga, np.exp(-((np.abs(X) - u + (Y - .1) * .25) / .012) ** 2))
    return a, goz, np.clip(.30 + .55 * np.abs(X) + .35 * kaburga - .5 * (np.abs(X) < .11), 0, 1)
hucre[5] = yarasa(True); hucre[6] = yarasa(False)

# 7 güve: üstten, yumuşak kenarlı dört kanat
def guve(d, p):
    for s in (-1, 1):
        d.polygon(p([(0, .20), (s * .22, .50), (s * .56, .74), (s * .86, .72), (s * .90, .52), (s * .74, .18), (s * .46, -.02), (0, -.05)]), fill=255)
        d.polygon(p([(0, .02), (s * .40, .00), (s * .62, -.20), (s * .60, -.52), (s * .40, -.70), (s * .20, -.52), (0, -.20)]), fill=235)
    d.ellipse(p([(-.07, .32), (.07, -.42)]), fill=255)
a = ss(.30, .72, cizim(guve, 2.4)); gov = np.exp(-((X / .06) ** 2 + ((Y + .03) / .32) ** 2)); benek = sum(np.exp(-(((np.abs(X) - u) / s) ** 2 + ((Y - v) / s) ** 2)) for u, v, s in [(.60, .44, .085), (.38, -.38, .075)]); ser = .5 + .5 * np.cos(np.hypot(np.abs(X) * .9, Y + .1) * 26)
hucre[7] = (np.maximum(a, .16 * np.exp(-(R / .55) ** 2)) * cerceve(), np.clip(gov + benek * a * .9, 0, 1), np.clip(.42 + .30 * ser * a + .3 * np.hypot(X, Y - .2) - .35 * benek, 0, 1))

# 8 kıvılcım: çekirdek + geniş hale
hucre[8] = (np.clip(np.exp(-(R / .17) ** 2) + .46 * np.exp(-(R / .30) ** 1.35) , 0, 1) * ss(.97, .55, R), np.exp(-(R / .115) ** 2), np.ones((N, N)) * .5)

# 9 damla: başı sağda
t = np.clip((X + .86) / 1.70, 0, 1); en = .40 * np.where(t < .70, (t / .70) ** 1.7, np.sqrt(np.clip(1 - ((t - .70) / .30) ** 2, 0, 1))); d = np.abs(Y) / np.maximum(en, 1e-3); ic = ss(1.04, .90, d) * (X > -.86)
hucre[9] = (ic, ic * np.clip(np.exp(-(((X - .42) / .12) ** 2 + ((Y - .15) / .07) ** 2)) + .45 * np.exp(-(((X - .30) / .30) ** 2 + ((Y + .22) / .05) ** 2)), 0, 1), np.clip(.35 + .55 * d ** 2 + .15 * t, 0, 1))

# 10 işaret: ince ay halkası içinde üç çizik (yazı ya da bilinen bir işaret değildir)
hal = np.exp(-((R - .76) / .024) ** 2); nokta = sum(np.exp(-(np.hypot(X - .90 * np.cos(a), Y - .90 * np.sin(a)) / .028) ** 2) for a in np.arange(12) * np.pi / 6); ciz = bos()
for c, b in [(-.27, .40), (0, .54), (.27, .40)]:
    u = Y / b; ciz = np.maximum(ciz, ss(1, .55, np.abs(X - c - Y * .28) / np.maximum(.060 * np.sqrt(np.clip(1 - u * u, 0, 1)), 1e-3)) * (np.abs(u) < .97))
g = np.clip(hal + ciz + nokta, 0, 1); hucre[10] = (np.clip(g + yumusat(g, 3.2) * .75, 0, 1) * cerceve(.97), g, np.ones((N, N)) * .5)

# 11 yıldız parıltısı
q = lambda a, b, l, k: np.exp(-np.abs(b) / (k * np.clip(1 - np.abs(a) / l, .02, 1) ** 1.5)) * np.clip(1 - np.abs(a) / l, 0, 1) ** 1.6
u, v = (X + Y) / 2 ** .5, (X - Y) / 2 ** .5; y = np.clip(q(X, Y, .94, .030) + q(Y, X, .94, .030) + .55 * q(u, v, .46, .024) + .55 * q(v, u, .46, .024) + .65 * np.exp(-(R / .15) ** 1.6) + .16 * np.exp(-(R / .36) ** 2), 0, 1)
hucre[11] = (y, np.clip(q(X, Y, .60, .016) + q(Y, X, .60, .016) + np.exp(-(R / .10) ** 2), 0, 1), np.ones((N, N)) * .5)

# 12 çatlak: soldan sağa kırık ana çizgi (uçları y=0, art arda eklenebilir) ve dallar. R derin yarık, G kor, B çevreye yayılan ışık
def cizgi(L, kal): return [(np.array(a, float), np.array(b, float), k0, k1) for (a, b, k0, k1) in zip(L[:-1], L[1:], kal[:-1], kal[1:])]
def yol(a, b, n, sap, tohum):
    r = np.random.default_rng(tohum); a, b = np.array(a, float), np.array(b, float); t = np.linspace(0, 1, n + 1); d = b - a; nrm = np.array([-d[1], d[0]]); nrm /= np.hypot(*nrm); o = [a + d * u + nrm * (r.uniform(-1, 1) * sap * np.sin(np.pi * u) ** .5) + d * (r.uniform(-.25, .25) / n if 0 < u < 1 else 0) for u in t]; return [tuple(p) for p in o]
P = []; ana = yol((-1.02, 0), (1.02, 0), 13, .20, 5); ka = [.050 + .022 * np.sin(i * 2.1) for i in range(14)]; ka[0] = ka[-1] = .045; P += cizgi(ana, ka)
for i, (yn, uz, th) in enumerate([(2, (.34, .52), 1), (4, (.26, -.58), 2), (6, (.30, .62), 3), (8, (.40, -.46), 4), (10, (.24, .50), 6), (11, (.20, -.44), 8)]):
    a = ana[yn]; b = (min(a[0] + uz[0], .97), a[1] + uz[1]); L = yol(a, b, 5, .07, 40 + th); P += cizgi(L, list(np.linspace(.034, .005, 6)))
    if i % 2 == 0: a2 = L[2]; b2 = (min(a2[0] + .30, .95), a2[1] + uz[1] * .10); P += cizgi(yol(a2, b2, 3, .05, 70 + th), list(np.linspace(.020, .004, 4)))
D = np.full((N, N), 9.); W = np.full((N, N), 9.)
for a, b, k0, k1 in P:
    e = b - a; u = np.clip(((X - a[0]) * e[0] + (Y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.hypot(X - a[0] - e[0] * u, Y - a[1] - e[1] * u); D = np.minimum(D, d); W = np.minimum(W, d / (k0 + (k1 - k0) * u))
hucre[12] = (ss(1.15, .70, W) * ss(1, .94, np.abs(Y)), ss(.62, .10, W), np.clip(np.exp(-D / .11), 0, 1) * ss(1, .80, np.abs(Y)))

# 13 sıçrama: suyun tacı: dibi saydam, dışa kıvrılan ince perde ve diller, uçlarında damlalar
A, G = bos(), bos(); r = np.random.default_rng(3); T0 = -.80; per = np.clip((Y - T0) / .62, 0, 1); gen = .40 + .34 * per ** 1.8; A = np.maximum(A, .34 * ss(1.0, .80, np.abs(X) / gen) * (per > 0) * ss(1, .45, per) * (.45 + .55 * fbm(X * 9, Y * 2.2, 33, 3)))
for i in range(13):
    a = -1 + 2 * (i + .5) / 13; yuk = (.55 + .80 * r.random()) * (1 - .40 * abs(a) ** 1.4); t = np.clip((Y - T0) / yuk, 0, 1); xc = a * .40 + a * .52 * t ** 2.2 + (r.random() - .5) * .12 * t * t; kal = (.070 * (1 - t) ** 1.5 + .014 * (1 - t) ** .3) * (Y > T0) * (t < 1) + 1e-4; m = (Y > T0) & (t < 1); A = np.maximum(A, ss(1, .25, np.abs(X - xc) / kal) * m * (.45 + .55 * t)); G = np.maximum(G, ss(.40, 0, np.abs(X - xc + .008) / kal) * m)
    for k in range(3):
        cy = T0 + yuk * (1.06 + .15 * k); cx = a * .40 + a * .52 * (1.05 + .17 * k) ** 2.2; cr = (.034, .022, .014)[k] * (.7 + .6 * r.random()); dd = np.hypot(X - cx, (Y - cy) * .8) / cr; A = np.maximum(A, ss(1, .6, dd)); G = np.maximum(G, ss(.6, .1, dd))
dibi = ss(T0, T0 + .40, Y); hucre[13] = (np.clip(A * dibi, 0, 1) * cerceve(.95), G * cerceve(.95) * dibi, np.clip(.4 + .5 * (Y + .8), 0, 1))

# 14 kürk tutamı: dibi solda, uçlar sağa yelpaze
A, B, G = bos(), bos(), bos(); r = np.random.default_rng(12)
for i in range(15):
    a = (r.random() - .5) * .95; uz = 1.25 + .45 * r.random() - abs(a) * .5; kiv = (r.random() - .5) * .55; x0, y0 = -.88, (r.random() - .5) * .26; t = np.clip((X - x0) / (uz * np.cos(a)), 0, 1); yc = y0 + (X - x0) * np.tan(a) * .85 + kiv * t * t * .5; kal = .075 * (1 - t) ** .8 * (t + .12) ** .22; m = (X > x0) & (t < 1); s = ss(1, .72, np.abs(Y - yc) / np.maximum(kal, 1e-3)) * m; ton = .40 + .45 * r.random(); B = np.where(s > .5, ton * (.62 + .5 * t), B); A = np.maximum(A, s); G = np.maximum(G * (s < .5), s * ss(.55, 1, t) * .8)
A *= ss(-.90, -.80, X - .10 * (Y / .15) ** 2 * (X < -.6)); hucre[14] = (A * cerceve(.95), G, np.clip(B, 0, 1))

# 15 ışık hüzmesi: ortası parlak dik demet, içinde ince teller
tel = .62 + .38 * fbm(X * 9 + 3, Y * .5 + 1, 91, 3); s = np.exp(-(X / .40) ** 2) * tel * ss(1.0, .90, np.abs(X)); hucre[15] = (np.clip(s * ss(-1, -.55, Y) * (.35 + .65 * ss(-.9, .9, Y)), 0, 1), np.exp(-(X / .11) ** 2) * ss(-1, .4, Y) * .8, tel)

img = np.zeros((512, 512, 3))
for i, (r_, g_, b_) in enumerate(hucre):
    for c, k in enumerate((r_, g_, b_)): k = np.clip(np.asarray(k, float), 0, 1); s = k.reshape(H, SS, H, SS).mean((1, 3)); y0, x0 = i // 4 * H, i % 4 * H; img[y0:y0 + H, x0:x0 + H, c] = s
Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype('uint8')).save(OUT, optimize=True)
