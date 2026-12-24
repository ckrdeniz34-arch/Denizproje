"""Eski Maden: kristal1, kristal2, vinc, iskele_ahsap, maden_agzi. bl/bin/python ts_maden.py [ad ...]"""
from ts_ortak import *
from ts_tas import kristal
from ts_yol import demir, tahta, fener, DEM, ALTIN, AHS, ACIK
ODUN = (1.27, 1.20, 1.12)
def odun(s, L, renk=ODUN, detay=False, z=.8, **k): return s.ekle(birlestir(L, 'odun') if isinstance(L, list) else L, 'tahta', renk=renk, sert=20, acilim='kutu', detay=detay, boya=carpim(benek(.22, 1.1), lambda P, N: 1 + .28 * ss(.5, .95, N[:, 2]), zemin_kir(z, .72)), **k)
def kristal1():
    """büyük küme 4,4 m: öne (Blender -y) yatık, sırtı duvara gelir"""
    s = yeni('kristal1'); isp = lambda P, N: .28 * ss(1.5, .5, P[:, 2]) * ss(1.7, .5, np.hypot(P[:, 0], P[:, 1]))
    for i, (b, m, d) in enumerate((((1.7, 1.3, 1.0), (-.55, .35, .10), 10), ((1.5, 1.2, .8), (.75, .25, .05), 60), ((1.1, .9, .6), (.05, -.75, .02), 100))): s.ekle(yontu('kaya%d' % i, b, m, 30 + i, 4, (6, 5, d), pah=0, altsil=-.3), 'kaya', renk=1.27, sert=20, acilim='kutu', boya=benek(.25, .8, i), isikf=isp)
    kristal(s, 'a', (0, .10, -.2), (.06, -.17, 1), 4.55, .60, .20, 6, 3, .30, .70, .035, z0=.3, z1=3.8, kay=.30); kristal(s, 'b', (-.42, .05, -.2), (-.36, -.24, 1), 3.35, .44, .22, 6, 8, .28, .64, .030, z0=.2, z1=2.8)
    kristal(s, 'c', (.46, .02, -.2), (.42, -.10, 1), 2.75, .40, .24, 6, 5, .28, .60, .028, z0=.2, z1=2.4)
    for i, (t, y, b, r) in enumerate((((-.1, -.45, -.1), (-.10, -.62, 1), 1.85, .28), ((.35, -.40, -.1), (.55, -.60, 1), 1.45, .23), ((-.62, -.30, -.1), (-.85, -.52, 1), 1.55, .24), ((.75, .20, -.1), (.95, .10, 1), 1.70, .22), ((-.75, .30, -.1), (-1.0, .25, 1), 1.40, .20))): kristal(s, 'k%d' % i, t, y, b, r, .30, 5, 21 + i, .24, .55, 0, z0=.1, z1=1.6)
    s.carp_silindir(0, 0, 1.15, -.3, 2.6); return s
def kristal2():
    """küçük küme 2,2 m"""
    s = yeni('kristal2'); s.ekle(yontu('kaya', (1.35, 1.05, .6), (0, .1, .0), 44, 4, (4, -5, 20), pah=0, altsil=-.2), 'kaya', renk=1.27, sert=20, acilim='kutu', boya=benek(.25, .8), isikf=lambda P, N: .22 * ss(.9, .3, np.hypot(P[:, 0], P[:, 1])))
    for i, (t, y, b, r) in enumerate((((0, .05, -.1), (.10, -.14, 1), 2.30, .33), ((-.25, 0, -.1), (-.52, -.20, 1), 1.62, .25), ((.28, .05, -.1), (.62, -.12, 1), 1.50, .22), ((.02, -.25, -.1), (.12, -.75, 1), 1.10, .18), ((-.30, .20, -.1), (-.80, .35, 1), 1.0, .17))): kristal(s, 'k%d' % i, t, y, b, r, .26, 6 if i == 0 else 5, 31 + i, .26, .66, .022 if i == 0 else 0, z0=.1, z1=1.9)
    s.carp_silindir(0, 0, .62, -.3, 1.4); return s
def vinc():
    """ayak tekerlekli maden vinci: basamakta duran kule, kıyıya köprü, 39 m'lik eğik kol, ucunda zincir ve kanca. Kol +x yönünde"""
    s = yeni('vinc'); s.ao_uzak = 3.0; r = np.random.default_rng(1); D = 9.6; L = [] # D: platform kotu
    for x in (-2.0, 2.0):
        for y in (-2.0, 2.0): L.append(direk('a', (x * 1.12, y * 1.12, -2.2), (x, y, D - .1), .42, .42, bol=3))
    for z in (2.9, 6.2, D - .35):
        for q in (-2.05, 2.05): L += [direk('h', (-2.5, q, z), (2.5, q, z), .22, .26), direk('h', (q, -2.5, z), (q, 2.5, z), .22, .26)]
    for z0, z1 in ((.0, 2.9), (2.9, 6.2), (6.2, D - .4)):
        for q in (-2.08, 2.08): L += [direk('x', (-2.0, q * 1.04, z0), (2.0, q, z1), .13, .20, kapak=False), direk('x', (q, -2.0, z1), (q * 1.04, 2.0, z0), .13, .20, kapak=False)]
    L += [direk('b', (-6.3, y, 2.5), (-6.3, y, D - .1), .30, .30) for y in (-1.9, 1.9)] + [direk('b', (-2.1, y, 6.0), (-5.2, y, D - .3), .18, .22) for y in (-1.9, 1.9)]; odun(s, L, z=1.5)
    L = [kutu('p', (-6.45 + i * .62 + r.uniform(-.02, .02), r.uniform(-.08, .08), D - .05), (.58, 5.1 + r.uniform(-.2, .3), .12)) for i in range(15)] + [kutu('k', (-2.0, y, D - .20), (9.3, .24, .28)) for y in (-2.05, 0, 2.05)]; odun(s, L, renk=ACIK)
    L = [direk('g', (-6.5, y, D - .15), (-11.2, y, D - 2.25), .20, .26) for y in (-.85, .85)] + [direk('gt', (-6.7 - i * .74, 0, D - .10 - i * .33), (-6.7 - i * .74 - .62, 0, D - .10 - i * .33 - .277), 1.95, .10) for i in range(6)]; odun(s, L, renk=ACIK)
    L = [] # korkuluk
    for y in (-2.45, 2.45): L += [direk('kd', (x, y, D), (x, y, D + 1.05), .11, .11) for x in (-6.3, -4.2, -2.0, .2, 2.4)] + [direk('kr', (-6.4, y, D + .98), (2.5, y, D + 1.02), .08, .12), direk('kr', (-6.4, y, D + .55), (2.5, y, D + .52), .06, .10)]
    odun(s, L)
    # ana direk: iki ayak, tepe
    T = (-1.5, D + 13.2); L = [direk('m', (.1, y * 1.95, D - .3), (T[0], y * .26, T[1]), .46, .46, bol=3, uc=.72) for y in (-1, 1)] + [direk('mk', (.1 - 1.6 * t, -1.95 + 1.69 * t, D + 13.2 * t), (.1 - 1.6 * t, 1.95 - 1.69 * t, D + 13.2 * t), .26, .30) for t in (.36, .68)] + [direk('mb', (-5.6, y * 2.0, D - .1), (-.75, y * 1.05, D + 7.0), .24, .24) for y in (-1, 1)] + [kutu('mt', (T[0], 0, T[1]), (.7, 1.0, .5), .08)]; odun(s, L)
    # ayak tekerleği
    c = (-2.6, D + 1.25); R = 2.58; L = []; yw = -3.75
    for y in (yw - .72, yw + .72):
        t = tekerlek('w', R, .16, .30, 18, 0, .01) if False else None; V, F = [], []; n = 18
        for i in range(n): a = i / n * 2 * math.pi; V += [(c[0] + q * math.cos(a), y + w, c[1] + q * math.sin(a)) for q, w in ((R - .30, -.09), (R, -.09), (R, .09), (R - .30, .09))]
        for i in range(n): F += [(i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + j) for j in range(4)]
        L.append(duz(sahne.ag('w', V, F, smooth=False))); L += [direk('ko', (c[0] - (R - .2) * math.cos(a), y, c[1] - (R - .2) * math.sin(a)), (c[0] + (R - .2) * math.cos(a), y, c[1] + (R - .2) * math.sin(a)), .13, .20) for a in (.35, .35 + math.pi / 3, .35 + 2 * math.pi / 3)]
    odun(s, L, renk=ACIK); L = [direk('ba', (c[0] + (R - .10) * math.cos(a), -.72, c[1] + (R - .10) * math.sin(a)), (c[0] + (R - .10) * math.cos(a), .72, c[1] + (R - .10) * math.sin(a)), .09, .52, don=0) for a in np.arange(18) / 18 * 2 * math.pi + .17]
    for o, a in zip(L, np.arange(18) / 18 * 2 * math.pi + .17): # basamak tahtaları çembere teğet
        V = [(c[0] + (R - .06 - .06 * k) * math.cos(a) - q * .28 * math.sin(a), y, c[1] + (R - .06 - .06 * k) * math.sin(a) + q * .28 * math.cos(a)) for y in (yw - .66, yw + .66) for k, q in ((0, -1), (0, 1), (1, 1), (1, -1))]; o.data.clear_geometry(); o.data.from_pydata(V, [], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]); duz(o)
    odun(s, L, renk=(1.1, 1.0, .95)); o = cevir_m(cevir('mil', [(.17, -1.55), (.20, -1.0), (.17, 1.75)], 8), (90, 0, 0), (c[0], yw, c[1])); odun(s, o)
    odun(s, [direk('my', (c[0] + dx, yw - 1.15, D - 1.9), (c[0], yw - 1.15, c[1] + .22), .18, .22) for dx in (-1.1, 1.1)] + [direk('mk', (c[0] + dx, -1.2, D - .28), (c[0] + dx, yw - 1.4, D - 1.75), .22, .26) for dx in (-1.25, 1.25)] + [direk('mk', (c[0] - 1.6, yw - 1.2, D - 1.85), (c[0] + 1.6, yw - 1.2, D - 1.85), .22, .24)] + [direk('mp', (c[0] + dx, -2.35, D), (c[0], -2.35, c[1] + .22), .18, .20) for dx in (-.8, .8)] + [direk('ay', (c[0] + dx, yw - 1.35, D - 1.8), (-2.1 + .2 * dx, -2.1, D - 5.6), .18, .22) for dx in (-1.2, 1.2)])
    # kol: üstü yürünen döşeme, altı kafes kiriş
    A, B = np.array([1.5, D - .04]), np.array([35.85, D + 20.3]); d = (B - A) / np.linalg.norm(B - A); U = float(np.linalg.norm(B - A)); nn = np.array([d[1], -d[0]]); p = lambda t, y, h: (*(A + d * U * t + nn * h)[:1], y, (A + d * U * t + nn * h)[1]); en = lambda t: .62 - .20 * t; der = lambda t: .30 + 1.75 * math.sin(math.pi * min(1, max(0, t * .94 + .03))) ** .75; L = []; ns = 9
    for i in range(ns):
        t0, t1 = i / ns, (i + 1) / ns; L += [direk('u', p(t0, y * en(t0), 0), p(t1, y * en(t1), 0), .22, .24, kapak=False) for y in (-1, 1)] + [direk('al', p(t0, 0, der(t0)), p(t1, 0, der(t1)), .24, .24, kapak=False)]
    odun(s, L, z=-9); V, F = [], []
    for i in range(ns + 1): t = i / ns; V += [p(t, -en(t), -.10), p(t, en(t), -.10)]
    F = [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(ns)]; m = len(V); V += [(x + nn[0] * .1, y, z + nn[1] * .1) for x, y, z in V]; F += [(i * 2 + m, i * 2 + 1 + m, i * 2 + 3 + m, i * 2 + 2 + m) for i in range(ns)]; odun(s, sahne.ag('doseme', V, F, smooth=False), renk=ACIK, z=-9)
    V, F = [], []; pn = 11 # çapraz örgü: üç yüzlü çubuklar
    def cub(a, b, w=.10):
        a, b = np.array(a), np.array(b); q = b - a; q /= np.linalg.norm(q); u = np.cross(q, [0, 1.0, 0]); u /= np.linalg.norm(u); v = np.cross(q, u); k = len(V)
        for e in (a, b): V.extend([e + (u * math.cos(g) + v * math.sin(g)) * w for g in (0.3, 2.4, 4.5)])
        F.extend([(k + j, k + (j + 1) % 3, k + 3 + (j + 1) % 3, k + 3 + j) for j in range(3)])
    for i in range(pn):
        t0, t1 = i / pn, (i + 1) / pn; tm = (t0 + t1) / 2
        for y in (-1, 1): cub(p(t0, y * en(t0), .08), p(tm, 0, der(tm))); cub(p(tm, 0, der(tm)), p(t1, y * en(t1), .08))
    odun(s, duz(sahne.ag('orgu', V, F, smooth=False)), z=-9); L = []
    for i in range(24): t = (i + .7) / 24.4; a, b = p(t, -en(t) * .98, -.15), p(t, en(t) * .98, -.15); L.append(direk('cit', a, b, .10, .09, kapak=False))
    odun(s, L, renk=(1.0, .92, .86), z=-9)
    # halatlar
    V, F = [], []
    for y in (-1, 1):
        cub((T[0], y * .3, T[1]), p(.52, y * en(.52), 0), .08); cub((T[0], y * .3, T[1] + .1), p(.965, y * en(.96), 0), .08); cub((T[0], y * .3, T[1]), (-11.0, y * 4.6, D - 2.0), .08)
    cub((c[0], -2.75, c[1] + .15), (T[0], -.2, T[1] + .2), .05); s.ekle(duz(sahne.ag('halat', V, F, smooth=False)), 'saz', renk=(.95, .85, .8), sert=60)
    # uç: makara, zincir, kanca, fener
    x, z = B; odun(s, [kutu('uc', (x + .1, y, z - .05), (1.1, .16, .85), .04, (0, -30, 0)) for y in (-.40, .40)] + [direk('ud', (x + .55, 0, z - .2), (x + .62, 0, z + 2.35), .15, .15)], z=-9); demir(s, cevir_m(cevir('makara', [(.42, -.16), (.34, -.08), (.34, .08), (.42, .16)], 10), (90, 0, 0), (x + .25, 0, z - .15)), renk=(.30, .26, .28), sert=30); fener(s, x + .62, z + 2.45, 1.7)
    L = []; z0 = z - .55; n = 5
    for i in range(n): q = halka('zin', (0, 0, 0), .21, .060, 8, 3, (0, 0, 0)); cevir_m(q, (0, 0, 0)); [setattr(v.co, 'z', v.co.z * 1.55) for v in q.data.vertices]; cevir_m(q, (0, 0, 90 if i % 2 else 0), (x + .25, 0, z0 - i * .50)); L.append(q)
    demir(s, birlestir(L, 'zincir'), renk=(.32, .28, .30), sert=60); zk = z0 - n * .50 + .12; h = [(0, .28), (.05, .02), (.30, -.30), (.42, -.72), (.22, -1.12), (-.20, -1.22), (-.52, -.98), (-.58, -.62)]; demir(s, boru('kanca', [(x + .25 + a * 1.05, 0, zk + b * 1.05) for a, b in h], [.10, .12, .15, .17, .18, .15, .10, .02], 6), renk=(.32, .28, .30), sert=70)
    # çarpışma: platform, köprü, tekerlek, direk, kol (altı rampa)
    s.carp_kutu(-2.0, 0, 9.2, 5.2, D - .35, D + .02); s._c(dict(t='r', x=-8.95, z=0, hx=1.0, hz=2.35, a=math.pi / 2, y0=D - 2.8, y1=D - 2.17, y2=D), True, False); s.carp_kutu(c[0], yw, 4.6, 1.8, D - 1.2, c[1] + R - .2, ince=True); [s.carp_silindir(0, y_, .34, D, D + 4.5, ince=True) for y_ in (-1.85, 1.85)]; s.carp_silindir(T[0], 0, .55, D + 11, T[1] + .25, ince=True)
    for x_ in (-2.1, 2.1):
        for y_ in (-2.1, 2.1): s.carp_silindir(x_, y_, .30, -2, D - .4, ince=True)
    nb = 7
    for i in range(nb): a0, a1 = A + d * U * i / nb, A + d * U * (i + 1) / nb; hz_ = (a1[0] - a0[0]) / 2; s._c(dict(t='r', x=(a0[0] + a1[0]) / 2, z=0, hx=.72, hz=hz_ + .02, a=math.pi / 2, y0=a0[1] - .5, y1=a0[1] + .12, y2=a1[1] + .12), True, True)
    s.carp_kutu(B[0] + .2, 0, 1.1, 1.3, B[1] - .5, B[1] + .14); return s
def iskele_ahsap():
    """iskele gözü 3 x 2 x 3,5 m: üst üste ve yan yana konur; arkası (Blender +y) duvara"""
    s = yeni('iskele_ahsap'); r = np.random.default_rng(4); L = [direk('d', (x, y, -1.2 if y < 0 else -.4), (x + r.uniform(-.05, .05), y, 3.62), .19, .19) for x in (-1.45, 1.45) for y in (-1.0, .95)] + [direk('k', (-1.75, y, 3.28), (1.75, y, 3.28 + .03 * y), .13, .18) for y in (-1.0, .95)] + [direk('k', (x, -1.25, 3.14), (x, 1.2, 3.14), .13, .16) for x in (-1.45, 1.45)] + [direk('x', (-1.45, -1.08, .1), (1.45, -1.08, 3.0), .10, .15, kapak=False), direk('x', (1.45, -1.12, 1.4), (-1.45, -1.12, 3.1), .10, .15, kapak=False)]; odun(s, L)
    odun(s, [kutu('t', (r.uniform(-.06, .06), -.98 + i * .42, 3.44 + r.uniform(-.01, .01)), (3.7 + r.uniform(-.3, .2), .38, .08), 0, (0, 0, r.uniform(-1.2, 1.2))) for i in range(5)], renk=ACIK); odun(s, [direk('m', (x, -1.32, -.2), (x + .02, -1.12, 4.1), .08, .08) for x in (.45, .95)] + [direk('b', (.42, -1.30 + .045 * i, .25 + i * .60), (.98, -1.30 + .045 * i, .25 + i * .60), .07, .07, kapak=False) for i in range(6)], renk=ACIK); s.carp_kutu(0, -.05, 3.6, 2.2, 3.2, 3.48); return s
def ray(L, D, r=.30, bol=1):
    """eğri boyunca ray ve traversler. D: [(x,y)] noktalar"""
    D = np.array(D, float); V, F = [], []
    for s_ in (-1, 1):
        k0 = len(V)
        for i in range(len(D)): t = D[min(i + 1, len(D) - 1)] - D[max(i - 1, 0)]; t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); q = D[i] + n * s_ * r; V += [(*(q + n * w), z) for w, z in ((-.045, -.12), (-.045, .15), (.045, .15), (.045, -.12))]
        for i in range(len(D) - 1): F += [(k0 + i * 4 + j, k0 + i * 4 + 4 + j, k0 + i * 4 + 5 + j, k0 + i * 4 + 1 + j) for j in range(3)]
    return duz(sahne.ag('ray', V, F, smooth=False))
def vagon(s, x, y, z, a, yan=0, tohum=0, dolu=True):
    """maden arabası: ağzı geniş tekne, dört teker, içinde kristal"""
    def yer(o): cevir_m(o, (0, yan, 0), (0, 0, .62 if yan else 0)); cevir_m(o, (0, 0, a), (x, y, z)); return o
    V, F = [], []; pr = [((.42, .72), .42), ((.60, .95), 1.22), ((.53, .88), 1.22), ((.38, .66), .58)]
    for (hx, hy), h in pr: V += [(-hx, -hy, h), (hx, -hy, h), (hx, hy, h), (-hx, hy, h)]
    for k in range(3): F += [(k * 4 + j, k * 4 + (j + 1) % 4, k * 4 + 4 + (j + 1) % 4, k * 4 + 4 + j) for j in range(4)]
    F += [(3, 2, 1, 0), (12, 13, 14, 15)]; odun(s, yer(sahne.ag('tekne', V, F, smooth=False)), renk=(1.2, 1.05, .95)); L = [direk('b', (-hx, y0, h), (hx, y0, h), .07, .10) for y0, hx, h in ((-.97, .63, 1.16), (.97, .63, 1.16))] + [direk('b', (x0, -.97, 1.16), (x0, .97, 1.16), .07, .10) for x0 in (-.62, .62)] + [direk('s', (-.30, y0, .36), (.30, y0, .36), .10, .10) for y0 in (-.45, .45)]
    for x0 in (-.34, .34):
        for y0 in (-.45, .45): L.append(cevir_m(cevir('tk', [(.20, -.05), (.24, 0), (.20, .05)], 8), (0, 90, 0), (x0, y0, .36)))
    demir(s, yer(birlestir(L, 'demir')), renk=(.34, .28, .27), sert=30)
    if dolu:
        for i, (t, yn, b, r) in enumerate((((-.12, -.30, .8), (-.3, -.35, 1), .95, .20), ((.15, .10, .8), (.35, .05, 1), 1.05, .22), ((-.15, .45, .8), (-.2, .40, 1), .85, .17))): o = kristal(s, 'vk%d' % i, t, yn, b, r, .30, 5, 70 + tohum * 5 + i, .30, .60, 0, z0=.6, z1=1.8); yer(o)
def maden_agzi():
    """tünel ağzı 5 x 4,5 m: kaya kütlesi, ağaç çerçeveler, içeri doğru daralan karanlık, ray ve üç vagon. Ağzı -y'ye (oyunda +z) bakar"""
    s = yeni('maden_agzi'); s.ao_uzak = 2.5; r = np.random.default_rng(2)
    for i, (b, m, t, d, dr) in enumerate([((3.4, 4.4, 7.6), (-4.1, 1.7, 2.6), 3, (2, 5, 6), .72), ((3.2, 4.2, 6.8), (4.2, 1.8, 2.3), 8, (3, -6, -8), .70), ((8.8, 7.6, 4.3), (.2, 4.0, 6.75), 15, (5, 2, 3), .74), ((2.2, 2.2, 3.0), (-6.2, 1.2, .7), 23, (0, 6, 30), .62), ((2.0, 1.9, 2.3), (6.1, 1.0, .5), 31, (0, -7, 50), .60)]): s.ekle(yontu('kaya%d' % i, b, m, t, 8, d, pah=.10, dar=dr, kose=6 if i < 2 else 4), 'kaya', renk=1.27, acilim='kutu', kenar=(.15, 1.25), boya=carpim(yosun(.35), benek(.25, 1.6, i)))
    gir = [(-.35, 2.5, 4.35), (1.1, 2.15, 3.85), (2.3, 1.75, 3.25), (3.3, 1.35, 2.7)]; V, F = [], [] # derinlik, yarı en, yükseklik: gerçekten daralır, daha uzun görünür
    for y, w, h in gir: V += [(-w * 1.08, y, -.3), (-w, y, h * .72), (-w * .72, y, h), (w * .72, y, h), (w, y, h * .72), (w * 1.08, y, -.3)]
    for k in range(3): F += [(k * 6 + j, k * 6 + 6 + j, k * 6 + 7 + j, k * 6 + 1 + j) for j in range(5)]
    F.append((18, 19, 20, 21, 22, 23)); o = sahne.ag('ic', V, F, smooth=False); s.ekle(o, 'kaya', renk=(.55, .50, .55), sert=0, acilim='kutu', boya=lambda P, N: 1 - .55 * ss(-.3, 3.2, P[:, 1]), isikf=lambda P, N: .12 + .75 * ss(.8, 3.2, P[:, 1]) * ss(3.2, .2, P[:, 2]))
    kristal(s, 'dip', (.35, 3.0, 0), (-.15, -.25, 1), 1.75, .30, .28, 6, 91, .5, .95, 0, z0=0, z1=1.2); kristal(s, 'dip2', (-.55, 2.9, 0), (-.45, -.25, 1), 1.15, .22, .28, 5, 92, .5, .9, 0, z0=0, z1=1); L = []
    for k, (y, w, h) in enumerate(((-.55, 2.55, 4.45), (.95, 2.15, 3.90), (2.15, 1.75, 3.30))): e = .46 - .07 * k; L += [direk('a', (-w * 1.05, y, -.5), (-w * .90, y, h), e, e), direk('a', (w * 1.05, y, -.5), (w * .90, y, h), e, e), direk('u', (-w - .55 + .2 * k, y - .02, h + e * .35), (w + .55 - .2 * k, y - .02, h + e * .35 + .08), e * 1.05, e * 1.15)]
    L += [direk('c', (sx * 2.42, -.62, 3.15), (sx * 1.45, -.62, 4.40), .22, .22) for sx in (-1, 1)] + [direk('y', (sx * 2.45, -.5, z), (sx * 2.0, 2.2, z * .84), .10, .26) for sx in (-1, 1) for z in (1.2, 2.5)]; fi = lambda P, N: .75 * np.exp(-((np.abs(P[:, 0]) - 2.6) ** 2 + (P[:, 1] + 1.0) ** 2 + (P[:, 2] - 3.2) ** 2) / 1.6); odun(s, L, z=.9, isikf=fi)
    odun(s, [direk('s', (-3.3 + i * .60, -1.55, 4.82 + r.uniform(-.02, .02)), (-3.3 + i * .60, .35, 5.42), .56, .08) for i in range(12)] + [direk('d', (sx * 2.9, -1.35, 4.80), (sx * 2.65, -.55, 3.7), .16, .16) for sx in (-1, 1)] + [direk('d', (-3.6, -1.42, 4.74), (3.6, -1.42, 4.74), .16, .18)], renk=(1.15, 1.05, 1.0), isikf=fi) # sundurma
    [fener(s, x_, 2.72, 1.75, 1.0, y=-1.25) for x_ in (-2.75, 2.75)]; demir(s, birlestir([direk('fa', (x_, -.6, 4.25), (x_, -1.33, 4.18), .07, .07) for x_ in (-2.75, 2.75)], 'fk'), sert=20)
    for i, (x, y, b, r0, yn) in enumerate(((-3.7, -4.2, .9, .20, (-.5, -.3, 1)), (-3.3, -5.3, .7, .16, (.4, -.6, 1)), (-4.1, -5.0, .55, .14, (-.7, .1, 1)))): kristal(s, 'yer%d' % i, (x, y, -.12), yn, b, r0, .3, 5, 101 + i, .3, .6, 0, z0=0, z1=.8)
    [s.carp_silindir(x, y, r_, -1, h) for x, y, r_, h in ((-4.2, 1.6, 1.75, 5.9), (4.35, 1.6, 1.75, 5.5), (-6.2, 1.2, .95, 2.0), (6.1, 1.0, .9, 1.5))]; s.carp_silindir(.2, 3.9, 4.3, 4.4, 8.75); s.carp_kutu(0, 3.7, 5.4, .6, -1, 4.6); s.carp_kutu(0, -.6, 7.2, 1.9, 4.75, 5.05); return s
def maden_arabasi():
    s = yeni('maden_arabasi'); vagon(s, 0, 0, .10, 0, tohum=1); s.carp_kutu(0, 0, 1.25, 1.95, 0, 1.3); return s
def moloz():
    """taş yığını 2,8 m: duvar dibi, yıkık basamak, yol kenarı"""
    s = yeni('moloz'); r = np.random.default_rng(12); L = [yontu('m', (a, b, c), (x, y, z), 50 + i, 5, (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), pah=0, altsil=-c * .3) for i, (a, b, c, x, y, z) in enumerate(((1.25, 1.0, .95, -.15, .10, .30), (.95, .8, .75, .85, -.05, .20), (.8, .75, .6, -.95, -.10, .16), (.7, .6, .55, .30, -.72, .14), (.6, .55, .5, -.50, -.75, .10), (.5, .5, .4, 1.35, -.55, .08), (.55, .45, .4, .25, .20, .88), (.42, .4, .3, -1.40, .40, .06)))]; s.ekle(birlestir(L, 'moloz'), 'kaya', renk=1.27, sert=20, acilim='kutu', boya=carpim(benek(.35, .6), yosun(.35), lambda P, N: .68 + .32 * ss(0, .7, P[:, 2]))); s.carp_silindir(0, 0, .95, -.3, .85); return s
def maden_rampa():
    """moloz rampası: bir basamaktan öbürüne çıkan, tomruk basamaklı yol. Üst kenarı y=0'da z=H; öne (Blender -y) D metre iner"""
    s = yeni('maden_rampa'); r = np.random.default_rng(8); H, D, W = 7.4, 8.9, 2.35; V, F = [], []; us = [-2.35, -1.55, -1.0, -.42, .30, 1.0, 1.6, 2.3]; ys = np.linspace(1.6, -D - .9, 11); nu = len(us)
    from mathutils import noise
    for j, y in enumerate(ys):
        z = min(H, H + y * H / D)
        for i, u in enumerate(us):
            au = abs(u); n = noise.noise(Vector((u * 1.9, y * .55, 3.1))) * .5; ic = au <= 1.01; h = max(z, -.8) + (.05 + .10 * n if au < .9 else .16 + .25 * n if ic else 0)
            if not ic: k = (au - 1) / .8; h = max(-1.6, max(z, -.8) * (1 - min(1, k * .62)) - 1.0 * (au > 2) + n * .5)
            V.append((math.copysign(W * min(au, 1) + max(0, au - 1) * (1.0 + max(z, 0) * .30), u) + (0 if ic and au < .9 else n * .35), y + (n * .4 if 0 < j < 10 else 0), h))
    F = [(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i + 1, j * nu + i + 1) for j in range(len(ys) - 1) for i in range(nu - 1)]; s.ekle(duz(sahne.ag('dokuntu', V, F)), 'kaya', renk=(1.2, 1.12, 1.05), sert=38, acilim='kutu', boya=carpim(benek(.35, 1.2), lambda P, N: 1.05 - .22 * ss(1.6, 2.6, np.abs(P[:, 0]))))
    L = [direk('t', (-1.75 + r.uniform(-.2, .1), y, H + y * H / D + .07), (1.75 + r.uniform(-.1, .25), y + r.uniform(-.12, .12), H + y * H / D + .09 + r.uniform(-.05, .05)), .24, .22, don=r.uniform(-20, 20)) for y in np.linspace(-.35, -D + .45, 9)] + [direk('k', (x * 2.0, y, H + y * H / D - .5), (x * 2.05, y, H + y * H / D + .95), .13, .13) for x in (-1, 1) for y in (-.4, -3.1, -5.9, -8.4)] + [direk('ip', (x * 2.04, a, H + a * H / D + .86), (x * 2.04, b_, H + b_ * H / D + .86), .07, .09, kapak=False) for x in (-1, 1) for a, b_ in ((-.4, -3.1), (-3.1, -5.9), (-5.9, -8.4))]; odun(s, L, renk=ACIK, z=-9)
    B = [yontu('b', (r.uniform(.8, 1.5), r.uniform(.7, 1.2), r.uniform(.6, 1.1)), (x * (2.75 + .20 * max(0, H + y * H / D)), y, max(0, H + y * H / D) * .45 + .1), 80 + i, 2, (r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)), pah=0) for i, (x, y) in enumerate(((-1, -1.9), (1, -3.0), (-1, -5.2), (1, -6.6), (-1, -8.6)))]; s.ekle(birlestir(B, 'iri'), 'kaya', renk=1.27, sert=20, acilim='kutu', boya=benek(.3, .8, 4))
    s.carp_rampa(0, -D / 2, 4.5, D, -2, 0, H); s.carp_kutu(0, .75, 4.5, 1.5, H - 2, H); [s.carp_rampa(x, -D / 2, 1.7, D, -2, -1.2, H * .52) for x in (-3.1, 3.1)]; return s
def maden_zemin():
    """ocağın araziye oturan döşemesi: tünelden çıkıp sarmal yolla kıyıya tırmanan ray ve taştan duvarlara yayılan ışıklı damarlar. Merkez (270, 260)"""
    from ts_kes import y as A; s = yeni('maden_zemin'); s.ao_boya = 0; Y0 = A(270, 260); K = lambda x, z, h=0.0: (x - 270, -(z - 260), A(x, z) - Y0 + h); r = np.random.default_rng(6)
    sp = lambda q: (270 + (47.5 - 31 * q) * math.cos(-2.6 + 7.6 * q), 260 + (47.5 - 31 * q) * math.sin(-2.6 + 7.6 * q)); aT = 333 * RD; tx, tz = 270 + math.sin(aT) * 19.9, 260 - math.cos(aT) * 19.9; ic = lambda v: (tx + math.sin(aT) * v, tz - math.cos(aT) * v) # v: tünele doğru +
    E = sp(.775); E1 = sp(.76); D = [ic(2.4), ic(0), ic(-1.6)]; B0, B1 = np.array(ic(-1.6)), np.array(E); T0 = np.array(ic(-2.6)) - np.array(ic(-1.6)); T1 = np.array(E1) - np.array(E); T1 = T1 / np.linalg.norm(T1); g = np.linalg.norm(B1 - B0) * 1.25
    for q in np.linspace(0, 1, 15)[1:]: h = (2 * q**3 - 3 * q**2 + 1, q**3 - 2 * q**2 + q, -2 * q**3 + 3 * q**2, q**3 - q**2); D.append(tuple(B0 * h[0] + T0 * g * h[1] + B1 * h[2] + T1 * g * h[3]))
    D += [sp(q) for q in np.arange(.765, .02, -.010)]; D = np.array(D, float); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(D, axis=0).T))]); at = lambda m: np.array([np.interp(m, L, D[:, 0]), np.interp(m, L, D[:, 1])]); V, F = [], []; n = int(L[-1] / 1.7); hw = .32
    ort = lambda q, d, w: max(A(*(q + d * w)), A(*(q - d * w)), A(*q)) # traversin altında toprak kalmasın
    kot = [ort(at(L[-1] * i / n), np.array([1.0, 0]), .3) for i in range(n + 1)]; kot = np.convolve(np.pad(kot, 2, mode='edge'), np.ones(5) / 5, 'valid')
    for sg in (-1, 1):
        k0 = len(V)
        for i in range(n + 1): m = L[-1] * i / n; q = at(m); d = at(min(m + .5, L[-1])) - at(max(m - .5, 0)); d /= np.linalg.norm(d); nn = np.array([-d[1], d[0]]); V += [(*(np.array(K(*(q + nn * (sg * hw + w))))[:2]), kot[i] - Y0 + z) for w, z in ((-.05, .05), (-.05, .25), (.05, .25), (.05, .05))]
        for i in range(n): F += [(k0 + i * 4 + j, k0 + i * 4 + 4 + j, k0 + i * 4 + 5 + j, k0 + i * 4 + 1 + j) for j in range(3)]
    demir(s, duz(sahne.ag('ray', V, F, smooth=False)), renk=(.46, .39, .38), sert=20); V, F = [], []; m = .4
    while m < L[-1] - .3:
        q = at(m); d = at(m + .2) - at(m - .2); d /= np.linalg.norm(d); a = r.uniform(-.09, .09); d = np.array([d[0] * math.cos(a) - d[1] * math.sin(a), d[0] * math.sin(a) + d[1] * math.cos(a)]); nn = np.array([-d[1], d[0]]); h = float(np.interp(m, np.linspace(0, L[-1], n + 1), kot)) - Y0; hy = .68 + r.uniform(-.06, .10); b0 = len(V)
        for z in (h - .10, h + .11 + r.uniform(-.01, .015)): V += [(*np.array(K(*(q + nn * hy * u + d * .125 * w)))[:2], z) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        F += [(b0 + 4, b0 + 5, b0 + 6, b0 + 7)] + [(b0 + j, b0 + (j + 1) % 4, b0 + 4 + (j + 1) % 4, b0 + 4 + j) for j in range(4)]; m += 1.02 + r.uniform(-.08, .08)
    s.ekle(duz(sahne.ag('travers', V, F, smooth=False)), 'tahta', renk=(1.15, 1.02, .95), sert=20, boya=benek(.35, 1.4)); V, F, W = [], [], [] # damarlar
    def damar(a, r0, r1, en, dal=True, z0=None):
        x, z = z0 if z0 is not None else (270 + math.sin(a) * r0, 260 - math.cos(a) * r0); P = [(x, z)]; q = a; R = r0
        while R < r1: q = a + r.uniform(-.75, .75); st = r.uniform(.8, 1.7); x += math.sin(q) * st; z -= math.cos(q) * st; P.append((x, z)); R = math.hypot(x - 270, z - 260)
        P = np.array(P); k0 = len(V); nP = len(P)
        for i in range(nP):
            d = P[min(i + 1, nP - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); nn = np.array([-d[1], d[0]]); w = en * (1 - .75 * i / (nP - 1)) * r.uniform(.6, 1.35) * (.4 if i == nP - 1 else .35 if i == 0 and (z0 is not None or r0 > 20) else 1)
            for u, h in ((-1, -.03), (0, .055), (1, -.03)): V.append(K(*(P[i] + nn * u * w), h)); W.append(.72 * (1 - .5 * i / nP) if u == 0 else 0)
        for i in range(nP - 1): F.extend([(k0 + i * 3 + j, k0 + i * 3 + 1 + j, k0 + i * 3 + 4 + j, k0 + i * 3 + 3 + j) for j in (0, 1)])
        if dal:
            for i in range(3, nP - 2, 3): damar(a + r.choice([-1, 1]) * r.uniform(.6, 1.1), 0, min(r1, math.hypot(P[i][0] - 270, P[i][1] - 260) + r.uniform(2.5, 5)), en * .6, False, tuple(P[i]))
    for i, a in enumerate(np.arange(7) / 7 * 2 * math.pi + .35): damar(a, 2.3, 22.6, .155 + .035 * (i % 2))
    for a in (5.6, .45, 1.1, 2.5): damar(a, 27.6, 32.4, .12, False)
    from scipy.spatial import cKDTree; W = np.array(W); ag_ = cKDTree(np.array(V)); s.ekle(duz(sahne.ag('damar', V, F)), 'mermer', renk=(.17, .16, .20), sert=70, agirlik=False, isikf=lambda P, N: W[ag_.query(P)[1]]); return s
M = dict(maden_rampa=maden_rampa, maden_arabasi=maden_arabasi, moloz=moloz, maden_zemin=maden_zemin, kristal1=kristal1, kristal2=kristal2, iskele_ahsap=iskele_ahsap, maden_agzi=maden_agzi, vinc=vinc)
if __name__ == '__main__':
    for a in (sys.argv[1:] or M): M[a]().yaz()
