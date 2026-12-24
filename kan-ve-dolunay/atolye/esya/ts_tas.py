"""Güç taşı (tas), mühür plakası (muhur), nöbet ateşi (ates_kasesi). bl/bin/python ts_tas.py [ad ...]"""
from ts_ortak import *
IC = lambda P: np.hypot(P[:, 0], P[:, 1])
def yuz_ton(a, b, z0, z1, oynak=.45):
    """kristal ışıması: aşağıdan yukarı a -> b, her yüz kendi tonunda ki kenarları okunsun"""
    def f(P, N): h = ss(z0, z1, P[:, 2]); y = np.sin(N[:, 0] * 9.1 + N[:, 1] * 6.7 + N[:, 2] * 3.3) * .5 + .5; return np.clip((a + (b - a) * h) * (1 - oynak * y), .02, 1)
    return f
def kristal(s, ad, taban, yon, boy, r, uc=.26, seg=6, tohum=0, a=.25, b=.62, pah=.022, z0=.2, z1=2.2, detay=False, kay=.25, kenar_isik=1.0, oynak=.45, koyu=(.20, .19, .24)):
    """tek kristal: yüzler ayrı tonda, pahlı kenarlar parlak çizgi"""
    o = prizma(ad, taban, yon, boy, r, uc, seg, tohum, kay=kay, orta=bool(pah)); f0 = yuz_ton(a, b, z0, z1, oynak)
    if pah: m = o.modifiers.new('b', 'BEVEL'); m.width = pah; m.segments = 1; m.limit_method = 'ANGLE'; m.angle_limit = .35
    def f(P, N):
        T = P.reshape(-1, 3, 3); e = np.stack([np.linalg.norm(T[:, i] - T[:, (i + 1) % 3], axis=1) for i in range(3)], 1); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); ince = np.repeat(ar / (e.max(1) + 1e-9) < pah * 1.6, 3); return np.where(ince, np.clip(f0(P, N) * 1.5 + .22, 0, 1) * kenar_isik, f0(P, N))
    return s.ekle(o, 'mermer', renk=koyu, sert=0, isikf=f if pah else f0, detay=detay, uvk=.8, uvkay=(tohum * .37, tohum * .61))
def tas():
    s = yeni('tas'); R = np.random.default_rng(5); sicrama = lambda r0, r1, k: (lambda P, N: k * ss(r1, r0, IC(P)) * ss(.5, 1.4, P[:, 2]) * (.35 + .65 * ss(-.2, .7, -(P[:, 0] * N[:, 0] + P[:, 1] * N[:, 1]) / (IC(P) + .05)) ))
    # kaide: kırık taş döşek
    n, z, h, r = 13, 0, .06, 2.0; a = np.arange(n) / n * 2 * math.pi; rr = r * (1 + (R.random(n) - .5) * .20); V = [(rr[j] * 1.20 * math.cos(a[j]), rr[j] * 1.20 * math.sin(a[j]), -.42) for j in range(n)] + [(rr[j] * math.cos(a[j]), rr[j] * math.sin(a[j]), h + (R.random() - .5) * .07) for j in range(n)]; o = sahne.ag('kaide', V + [(0, 0, h + .04)], [(j, (j + 1) % n, n + (j + 1) % n, n + j) for j in range(n)] + [(n + j, n + (j + 1) % n, 2 * n) for j in range(n)], smooth=False); s.ekle(o, 'kaldirim', renk=(.86, .84, .86), boya=carpim(yosun(.6), benek(.25, .7), lambda P, N: (1 - .35 * ss(1.4, .6, IC(P))) * np.where(N[:, 2] < .9, .80, 1)), acilim='kutu')
    for i in range(7): q = (i + .5 * R.random()) / 7 * 2 * math.pi; g = 1.80 + R.random() * .30; s.ekle(yontu('kenar%d' % i, (.55 + R.random() * .3, .42, .40), (g * math.cos(q), g * math.sin(q), .10), 40 + i, 4, (R.random() * 16 - 8, R.random() * 16 - 8, math.degrees(q) + 90), pah=0, altsil=-.1), 'kaya', renk=1.2, boya=carpim(yosun(.7), benek(.2, .5, i)), sert=20, acilim='kutu')
    # gövde: alt kaya kütlesi, üstünden yarılmış dilimler
    boya = lambda i, z1=1.7: carpim(yosun(.45, z1=z1), zemin_kir(.9, .74, .1), benek(.2, .7, i))
    s.ekle(yontu('govde', (1.66, 1.44, 1.42), (0, .06, .42), 7, 8, (0, 0, 14), pah=.045, dar=.80, kose=7), 'kaya', renk=1.27, boya=boya(1), kenar=(.07, 1.25), acilim='kutu', isikf=sicrama(.45, .85, .55))
    # yarılmış dilimler: (açı (0 = ön), uzaklık, en, kalınlık, boy, dışa yatma, tohum)
    for i, (q, g, en, ka, H, yt, t) in enumerate([(162, .60, .98, .46, 2.86, 5, 11), (-148, .60, .84, .44, 2.42, 7, 4), (-92, .66, .74, .42, 2.02, 9, 21), (98, .68, .70, .40, 1.80, 10, 13), (44, .72, .56, .36, 1.42, 12, 5), (-46, .74, .50, .34, 1.22, 13, 17)]):
        c, k = math.sin(q * RD), -math.cos(q * RD); o = yontu('dilim%d' % i, (en, ka, H), (0, 0, H / 2 - .1), t, 5, (0, 0, 0), pah=.034, dar=.26, oran=(.78, .96), yatik=(.10 if i % 2 else -.12) * en); cevir_m(o, (yt, 0, 0)); cevir_m(o, (0, 0, q), (c * g, k * g, 0)); s.ekle(o, 'kaya', renk=1.27, boya=boya(i + 2), kenar=(.052, 1.35), acilim='kutu', isikf=sicrama(.35, 1.0, .7))
    # ağız: gövdenin önündeki kapalı yarık. zc(x) çatlak çizgisi, iki yanı dudak gibi kabarık
    zc = lambda x: .70 + .020 * math.sin(x * 8 + .6) - .20 * x * x; ds, xs = [-.50, -.34, -.23, -.16, -.10, -.048, -.012, .012, .042, .09, .155, .24, .36], np.linspace(-.62, .62, 13); V, F = [], []; nx, nr = len(xs), len(ds)
    for d in ds:
        for x in xs:
            w = max(0, 1 - (abs(x) / .50) ** 2.4); y = -.72 + .62 * abs(x) ** 2.4; dd = abs(d); kb = .150 * math.exp(-((d + .10) / .075) ** 2) if d < 0 else .115 * math.exp(-((d - .070) / .055) ** 2) * (1 - .30 * math.exp(-(x / .07) ** 2)); y -= w * kb; y += (.085 * w + .012) if dd < .02 else 0; y += .20 * (max(0, d - .16) / .2) ** 1.4 + .22 * (max(0, -d - .24) / .26) ** 1.4 - .04 * w * math.exp(-((d + .32) / .09) ** 2); V.append((x, y + .012 * math.sin(x * 13 + d * 19), zc(x) + d + .02 * math.sin(x * 5) * (abs(d) > .2)))
    for r in range(nr - 1):
        for c in range(nx - 1): F.append((r * nx + c, r * nx + c + 1, (r + 1) * nx + c + 1, (r + 1) * nx + c))
    cz = np.vectorize(zc); s.ekle(sahne.ag('agiz', V, F), 'kaya', renk=1.27, sert=75, agirlik=False, acilim='kutu', boya=carpim(lambda P, N: 1 - .60 * np.exp(-((P[:, 2] - cz(P[:, 0])) / .025) ** 2) * ss(.56, .44, abs(P[:, 0])), lambda P, N: 1 + .30 * np.exp(-((abs(P[:, 2] - cz(P[:, 0])) - .085) / .05) ** 2) * ss(.5, .3, abs(P[:, 0])), zemin_kir(.45, .74), benek(.16, .5, 3)), isikf=lambda P, N: .85 * (abs(P[:, 2] - cz(P[:, 0])) < .02) * ss(.48, .25, abs(P[:, 0])) + .10 * ss(.8, 1.1, P[:, 2]))
    # kristal öz: ortada büyük, yanlarda küçükler
    kristal(s, 'oz', (-.02, .06, .5), (.07, -.05, 1), 2.44, .43, .25, 6, 3, .30, .66, .026)
    for i, (t, y, b, r) in enumerate((((.14, -.16, .8), (.34, -.34, 1), 1.28, .19), ((-.18, -.06, .8), (-.42, -.20, 1), 1.42, .17), ((-.10, -.24, .9), (-.16, -.46, 1), .82, .13), ((.20, .14, .9), (.44, .22, 1), 1.36, .16), ((-.14, .26, 1.2), (-.30, .34, 1), 1.30, .15))): kristal(s, 'yan%d' % i, t, y, b, r, .32, 5, i + 11, .26, .55, 0)
    s.carp_silindir(0, 0, .95, -.5, 2.2, ustu=True); s.carp_silindir(0, 0, 1.5, -.6, .36); return s
def muhur():
    """kara bazalt plaka: yan yana altıgen sütunlar, demir göbek ve halka. Model +z'ye (Blender -y) bakar, taşın merkezine konur"""
    s = yeni('muhur'); R = np.random.default_rng(3); yr, L = 1.34, []; h = [1.42, 2.10, 2.74, 2.36, 1.62]; adim = 19.4
    for i in range(5):
        a = (i - 2) * adim * RD; r = yr + (i % 2) * .07 - .03; c = np.array([r * math.sin(a), -r * math.cos(a)]); V, F = [], []; rr = .262; don = a + (R.random() - .5) * .25; eg = (R.random(2) - .5) * .34
        for z, k in ((-.35, 1.04), (h[i] * .55, 1), (h[i] - .06, .97), (h[i], .80)):
            for j in range(6): q = don + j / 6 * 2 * math.pi; x, y = c[0] + rr * k * math.cos(q), c[1] + rr * k * math.sin(q); V.append((x, y, z + (0 if z < 1 else (x - c[0]) * eg[0] + (y - c[1]) * eg[1])))
        for q in range(3):
            for j in range(6): F.append((q * 6 + j, q * 6 + (j + 1) % 6, q * 6 + 6 + (j + 1) % 6, q * 6 + 6 + j))
        F.append(tuple(18 + j for j in range(6))); L.append(duz(sahne.ag('b', V, F, smooth=False)))
    s.ekle(birlestir(L, 'bazalt'), 'kaya', renk=(.92, .86, .96), sert=20, boya=carpim(lambda P, N: 1 + .5 * ss(.5, .95, N[:, 2]) + .25 * ss(1.2, 2.6, P[:, 2]), zemin_kir(.7, .75), benek(.25, .5)), kenar=(.062, 1.5), acilim='kutu')
    V, F = [], [] # sütunların arasından sızan ışık
    for i in range(4): a = (i - 1.5) * adim * RD; q = np.array([math.sin(a), -math.cos(a)]); t = np.array([math.cos(a), math.sin(a)]); z1 = min(h[i], h[i + 1]) - .08; b = len(V); V += [(*(q * (yr + .10) - t * .05), .25), (*(q * (yr + .10) + t * .05), .25), (*(q * (yr + .10) + t * .05), z1), (*(q * (yr + .10) - t * .05), z1)]; F.append((b, b + 1, b + 2, b + 3))
    s.ekle(sahne.ag('sizi', V, F, smooth=False), 'mermer', renk=.2, sert=0, isikf=lambda P, N: .70 * ss(2.4, .3, P[:, 2]) + .12)
    V, F = [], []; n, zk = 6, 1.26 # tek demir kuşak: iki ucu sütunlara kenetli
    for i in range(n): a = (i / (n - 1) - .5) * 62 * RD; [V.append(((yr + .275 + k) * math.sin(a), -(yr + .275 + k) * math.cos(a), zk + g)) for k, g in ((0, -.075), (.04, -.075), (.04, .075), (0, .075))]
    for i in range(n - 1): F += [(i * 4 + j, i * 4 + 4 + j, i * 4 + 4 + (j + 1) % 4, i * 4 + (j + 1) % 4) for j in (0, 1, 2)]
    F += [(3, 2, 1, 0), (n * 4 - 4, n * 4 - 3, n * 4 - 2, n * 4 - 1)]; dm = dict(renk=(.95, .84, .82)); s.ekle(duz(sahne.ag('kusak', V, F, smooth=False)), 'kaya', kenar=(.045, 1.4), **dm)
    s.ekle(cevir_m(cevir('gobek', [(.29, 0), (.26, .08), (.12, .13)], 8), (90, 0, 0), (0, -yr - .27, zk)), 'kaya', renk=(1.05, .92, .86), sert=30); s.ekle(halka('halka', (0, -yr - .43, zk - .20), .20, .042, 8, 4), 'kaya', renk=(1.1, .96, .9), sert=60)
    for o in [p['o'] for p in s.p]: cevir_m(o, (3.6, 0, 0)) # hafif içe yaslı
    s.carp_kutu(0, -yr, 1.95, .5, -.3, 2.1); return s
def ates_kasesi():
    s = yeni('ates_kasesi'); d = (.23, .20, .235); g = carpim(zemin_kir(.6, .75), lambda P, N: 1 + .6 * ss(.2, .9, N[:, 2]))
    for i in range(3): a = (i * 120 + 90) * RD; c, q = math.cos(a), math.sin(a); s.ekle(boru('ayak', [(c * r, q * r, z) for r, z in ((.56, -.15), (.45, .10), (.24, .38), (.17, .60), (.26, .80))], [.075, .066, .052, .050, .055], 5), 'bez', renk=d, sert=60, boya=g, detay=False)
    s.ekle(halka('bag', (0, 0, .47), .20, .036, 6, 4, (90, 0, 0)), 'bez', renk=(.42, .33, .24), sert=60)
    s.ekle(cevir('tas', [(.08, .60), (.28, .67), (.43, .82), (.51, 1.00), (.44, 1.00), (.32, .86)], 10, kapali=True), 'bez', renk=d, sert=40, boya=lambda P, N: 1 + .9 * ss(.90, 1.0, P[:, 2])); L = []
    for i in range(7): a = i / 7 * 2 * math.pi; c, q = math.cos(a), math.sin(a); L.append(direk('c', (c * .49, q * .49, .86), (c * .63, q * .63, 1.30), .095, .045, uc=.25))
    s.ekle(birlestir(L, 'sepet'), 'bez', renk=d, sert=20, boya=g); V = [(.42 * math.cos(i / 8 * 6.283), .42 * math.sin(i / 8 * 6.283), .97) for i in range(8)] + [(.22 * math.cos(i / 5 * 6.283 + .3), .22 * math.sin(i / 5 * 6.283 + .3), 1.05 + .05 * (i % 2)) for i in range(5)] + [(.03, -.02, 1.13)]
    from scipy.spatial import Delaunay; W = np.array(V); al = lambda t: (W[t[1], 0] - W[t[0], 0]) * (W[t[2], 1] - W[t[0], 1]) - (W[t[1], 1] - W[t[0], 1]) * (W[t[2], 0] - W[t[0], 0]); T = [tuple(t if al(t) > 0 else t[::-1]) for t in Delaunay(W[:, :2]).simplices]; s.ekle(sahne.ag('kor', V, T, smooth=False), 'mermer', renk=.2, sert=0, isikf=lambda P, N: np.clip(.45 + .5 * np.sin(N[:, 0] * 9 + N[:, 1] * 7), .15, 1)); s.carp_silindir(0, 0, .5, -.2, 1.0, ustu=False, ince=True); return s
if __name__ == '__main__':
    M = dict(tas=tas, muhur=muhur, ates_kasesi=ates_kasesi)
    for a in (sys.argv[1:] or M): M[a]().yaz()
