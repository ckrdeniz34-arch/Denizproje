"""Gül Bahçesi: saray ön yüzü (tepesi ikiye yarılmış), gül meydanı (kuru havuz), gül kemeri, gül vazosu; ayrıca sütun (taht terasında da kullanılır).
bl/bin/python kuzey/bahce.py [taslak] [saray gul_meydan gul_kemeri gul_vazosu sutun]"""
import sys, math; sys.path[:0] = ['kuzey', 'bl_lib']
import numpy as np, sahne; from kit import *
TASLAK = 'taslak' in sys.argv; sahne.temiz(); HEP = ['saray', 'gul_meydan', 'gul_kemeri', 'gul_vazosu', 'sutun']; SEC = [a for a in sys.argv[1:] if a in HEP] or HEP; AOq = 12 if TASLAK else 40
SIVA, KIREC, MER, DEM = (1.10, 1.06, 1.12), (.98, .92, .95), (.92, .86, .86), (.85, 1.0, .92); GUL, YAP = (.50, .40, .42), (.30, .46, .30)
def gul(noktalar, r0=.13, tohum=0, isik=.5, ince=True):
    """gül: açılmış tomurcuk (beş yapraklı çanak, ortası çukur); ışıması toprağın sahibinin renginde açar"""
    g = np.random.default_rng(tohum); L = []
    for p in noktalar:
        r = r0 * g.uniform(.75, 1.3); f = g.uniform(0, 2); d = g.normal(size=3) * [1, 1, .4] + [0, -.3, .7]; d /= np.linalg.norm(d); u = np.cross(d, [.2, 1, .1]); u /= np.linalg.norm(u); w = np.cross(d, u)
        n = 5 if ince else 4; a = np.arange(n) / n * 2 * PI + f; h = lambda q, s, t: [u * math.cos(x) * q * r + w * math.sin(x) * q * r + d * r * (s + (t if i % 2 else 0)) for i, x in enumerate(q_ if False else a)]
        A, B = h(.72, -.25, .0), [u * math.cos(x + PI / n) * r * 1.02 + w * math.sin(x + PI / n) * r * 1.02 + d * r * .42 for x in a]; V = [-d * r * .8] + A + B + [d * r * .12]; k = 1 + 2 * n; F = []
        for i in range(n): j = (i + 1) % n; F += [(0, 1 + j, 1 + i), (1 + i, 1 + j, 1 + n + i), (1 + j, 1 + n + j, 1 + n + i), (1 + n + i, 1 + n + j, k)]
        L.append(kay(Ag(V, F), *p))
    return topla(L)
def yaprak(noktalar, r0=.22, tohum=0):
    g = np.random.default_rng(tohum + 50); L = []
    for p in noktalar: d = g.normal(size=3); d /= np.linalg.norm(d); u = np.cross(d, g.normal(size=3)); u /= np.linalg.norm(u); r = r0 * g.uniform(.7, 1.3); p = np.array(p); q = [p, p + d * r + u * r * .45, p + d * r * 2, p + d * r - u * r * .45]; L.append(Ag(q, [(0, 1, 2, 3), (3, 2, 1, 0)]))
    return topla(L)
if 'saray' in SEC:
    M = Model('saray'); c = M.carp; g = lambda m, x=0, y=0, z=0: kay(m, x, y, z); X0 = 17.0; T = 1.5
    UST = [(-17, 14.5), (-15.62, 14.5), (-15.6, 15.5), (-12.6, 17.7), (-9.6, 19.8), (-7.2, 21.6), (-6.0, 22.9), (-5.55, 22.6), (-5.3, 21.0), (-4.9, 19.4), (-4.2, 18.7), (-3.9, 17.0), (-3.1, 15.6), (-2.5, 14.2), (-1.5, 13.4), (-.4, 12.5), (.7, 12.9), (1.6, 13.0), (2.4, 14.4), (3.3, 15.0), (3.8, 16.9), (4.7, 17.6), (5.2, 19.6), (6.0, 20.3), (6.5, 21.6), (7.4, 21.0), (9.6, 19.4), (12.6, 17.2), (15.6, 15.0), (15.62, 14.1), (17, 14.0)]
    UST1 = [(-17, 14.5), (-15.6, 15.5), (-6.0, 22.9), (-5.0, 19.4), (-3.1, 15.6), (-.4, 12.5), (2.4, 14.4), (3.8, 16.9), (6.5, 21.6), (15.6, 15.0), (17, 14.0)]
    AX = [7.3, 10.7, 14.1]; ALT = [(X0 + s * x, .95, 1.5, 5.2, 1.7) for x in AX for s in (-1, 1)] + [(X0, 1.75, -9, 4.3, 2.6)]; USTP = [(X0 + s * x, .85, 10.3, 12.3, 1.35) for x in AX for s in (-1, 1)]
    for lv, n in ((0, 6), (1, 3)):
        kw = dict(bz=3.8, bx=3.6) if lv == 0 else dict(bz=30, bx=30); ac = lambda L: [(*a, n if a[1] < 1.5 else n + 2) for a in L]
        M.koy(g(duvar(34, 9.2, T, ac(ALT), alt=-1.5, tepe=False, arka=False, **kw), -X0), 'siva', SIVA, lv, sert=30); M.koy(g(duvar(34, 0, T, ac(USTP), [(x + X0, z) for x, z in (UST if lv == 0 else UST1)], alt=9.2, arka=False, **kw), -X0), 'siva', SIVA, lv, sert=30)
        tr = lambda L: [(34 - q[0], *q[1:]) for q in L]; M.koy(kay(don(topla(duvar(34, 9.2, .1, tr(ac(ALT)), alt=-1.5, tepe=False, arka=False, ic=False, uc=(False, False), **kw), duvar(34, 0, .1, tr(ac(USTP)), [(X0 - x, z) for x, z in (UST if lv == 0 else UST1)[::-1]], alt=9.2, arka=False, ic=False, tepe=False, uc=(False, False), **kw)), 180), X0, T + .004), 'blok', (1.27, 1.2, 1.2), lv, sert=30)
        for s in (-1, 1): # yan duvar artıkları
            u = [(0, 14.2), (1.6, 13.0), (2.4, 10.2), (4.0, 9.0), (5.2, 6.2), (6.6, 5.4), (7.4, 2.2)]; m = duvar(7.4, 0, 1.2, (), u, alt=-1.5, **kw); m = kay(don(m, 90), X0, T - .02); M.koy(m if s > 0 else ayna(m), 'siva', KIREC, lv, sert=30)
    M.koy(topla(kutu(0, -.02, -1.5, .9, 34.5, .5), *[kutu(s * 11.2, -.14, 9.0, 9.55, 11.8, .75, alt=True, tpah=.08) for s in (-1, 1)], *[kutu(s * 11.3, -.20, 14.0 - (s > 0) * .4, 14.5 - (s > 0) * .4, 11.8, .9, alt=True, tpah=.1) for s in (-1, 1)]), 'mermer', MER, (0, 1))
    for s, za, zb, xb in ((-1, 15.6, 23.0, 6.05), (1, 15.1, 21.7, 6.55)): # kalkan silmesi
        A, B = np.array([s * 15.7, za]), np.array([s * xb, zb]); P = [(A[0], z) for z in (A[1] - .1, A[1] + .55)]; q = [(A[0], A[1] - .25), (B[0], B[1] - .25), (B[0], B[1] + .3), (A[0], A[1] + .3)]; q = q if s < 0 else q[::-1]; V = [(x, y, z) for y in (-.45, T + .15) for x, z in q]; M.koy(Ag(V, [(0, 1, 2, 3), (7, 6, 5, 4)] + [((i + 1) % 4, i, i + 4, (i + 1) % 4 + 4) for i in range(4)]), 'mermer', MER, (0, 1), sert=20)
    for x in (-15.95, -12.4, -9.0, -5.4, 5.4, 9.0, 12.4, 15.95): h = 14.0 - (x > 0) * .4; M.koy(direk(1.0, .5, [(-1.4, .15), (.9, .15), (1.1, 0), (h - 1.0, 0), (h - .8, .1), (h, .16)], 0, x=x, y=-.12), 'mermer', MER, 0, sert=20); M.koy(direk(1.1, .4, [(-1.4, 0), (h, 0)], 0, False, False, x=x, y=-.12), 'mermer', MER, 1)
    for xm, a, z0, zs, h in ALT[:-1] + USTP: M.koy(topla(soge(xm - X0, a, z0, zs, h, 5, .30, .20, 0, True, False), kutu(xm - X0, -.18, z0 - .28, z0, 2 * a + .9, .5, alt=True)), 'mermer', MER, 0, sert=30)
    M.koy(soge2(0, 1.75, 0, 4.3, 2.6, 8, [(0, 0), (0, .35), (.4, .35), (.45, .18), (.8, .18), (.82, 0)]), 'mermer', MER, 0, sert=30)
    for i in (0, 2, 4, 6, 8): pass
    for xm, a, z0, zs, h in USTP: # solda iki pencerede hâlâ ışık var
        if xm - X0 in (-10.7, -14.1): M.koy(kay(cam(2 * a, zs - z0, h, 4, .5, z0), xm - X0), 'cam', 1, (0, 1), 1.0, 0)
        elif xm - X0 > 0 or xm - X0 == -7.3: M.koy(topla(kutu(xm - X0, .6, z0, zs + h * .8, .10, .10), kutu(xm - X0, .6, z0 + 1.2, z0 + 1.3, 2 * a, .10)), 'demir', DEM, 0)
    for xm, a, z0, zs, h in ALT[:-1]: M.koy(topla(*[kutu(xm - X0 + k * .55, .5, z0, zs + 1.1 - abs(k) * .5, .07, .07) for k in (-1, 0, 1)], kutu(xm - X0, .5, 3.2, 3.28, 2 * a, .07)), 'demir', DEM, 0)
    # revak: dört sütun (biri kırık) üstünde balkon
    KY = -4.0; KX = (-4.7, -1.9, 1.9)
    for lv in (0, 1):
        for x in KX: M.koy(torna([(.72, .55), (.78, .75), (.62, .95), (.60, 4), (.52, 7.7), (.60, 7.85), (.78, 8.3), (.80, 8.6)] if lv == 0 else [(.68, .5), (.52, 8), (.8, 8.6)], 10 if lv == 0 else 5, x, KY), 'mermer', MER, lv, sert=35); M.koy(kutu(x, KY, 0, .58, 1.75, 1.75), 'mermer', KIREC, lv)
        M.koy(torna([(.72, .55), (.62, .95), (.60, 2.3), (.58, 2.9), (.2, 3.5)] if lv == 0 else [(.68, .5), (.58, 3), (.1, 3.4)], 10 if lv == 0 else 5, 4.7, KY, .3), 'mermer', MER, lv, sert=35); M.koy(kutu(4.7, KY, 0, .58, 1.75, 1.75), 'mermer', KIREC, lv)
        V = [(-5.7, -4.9), (2.9, -4.9), (3.3, -4.1), (3.0, -3.3), (4.1, -2.4), (4.3, -1.3), (5.2, -.7), (5.4, .1), (-5.7, .1)]; k = len(V); A = Ag([(x, y, z) for z in (8.6, 9.6) for x, y in V], [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]); M.koy(A, 'mermer', MER, lv, sert=20)
    M.koy(topla(kutu(-1.5, -4.95, 9.25, 9.65, 8.9, .35, alt=True, tpah=.05), kutu(-1.5, -4.75, 10.35, 10.55, 8.5, .36, alt=True), kutu(-5.55, -2.4, 10.35, 10.55, .36, 4.6, alt=True), *[direk(.5, .5, [(9.6, 0), (10.6, 0), (10.7, .06), (10.9, -.12)], 0, x=x, y=-4.75) for x in (-5.55, -2.7, .2, 2.6)], *[torna([(.10, 9.6), (.17, 9.85), (.08, 10.2), (.12, 10.36)], 4, x, -4.75, .5, uv=False) for x in (-4.85, -4.15, -3.45, -2.0, -1.3, -.55, .95, 1.65)], *[torna([(.10, 9.6), (.17, 9.85), (.08, 10.2), (.12, 10.36)], 4, -5.55, y, .5, uv=False) for y in (-3.9, -2.9, -1.9, -.9)]), 'mermer', MER, 0)
    M.koy(topla(kutu(-1.5, -4.75, 9.6, 10.5, 8.4, .3), kutu(-5.55, -2.4, 9.6, 10.5, .3, 4.6)), 'mermer', MER, 1)
    for k in range(3): M.koy(kutu(0, -2.9 - .28 * (2 - k), -.6 + .0, .2 * (k + 1) - .02, 13.4 - k * .9, 6.2 - k * .4 + .0), 'mermer', KIREC, (0, 1) if k == 2 else 0)
    r = np.random.default_rng(4); D = [(6.6, -5.6, 1.2, .62, 1.9, 74), (8.2, -7.4, .9, .56, 1.2, 20), (3.6, -7.8, .8, .60, 1.4, 130)] # düşmüş sütun gövdeleri
    for x, y, _, rr, L, a in D: q = torna([(rr, -L / 2), (rr * .97, L / 2)], 9, alt=True, ust=True); V = q.V[:, [2, 0, 1]]; M.koy(kay(don(Ag(V, q.F, q.U), a), x, y, rr * .8), 'mermer', MER, 0, sert=35)
    for i in range(12): x, y, k = [(-3.4, -9.2, 1.1), (.8, -10.5, .8), (5.6, -9.6, 1.3), (2.2, -6.6, .6), (-6.8, -7.2, .9), (9.6, -4.2, 1.0), (12.0, -3.2, .7), (-9.2, -3.0, .8), (4.2, 3.2, 1.4), (-2.4, 4.0, 1.2), (1.0, 6.0, .9), (7.4, 2.6, 1.0)][i]; M.koy(egrit(kay(bok(don(kutu(0, 0, -.4 * k, .5 * k, 1.5 * k, 1.0 * k, tpah=.07), r.uniform(0, 180)), lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], V[:, 0] * r.uniform(-.3, .3)], 1)), x, y, 0), .07, .8, i), 'siva' if i % 3 else 'mermer', KIREC, 0, sert=25)
    # duvara tırmanan güller
    def asma(P, r0, tohum, n, dag=.45):
        P = np.array(P, float); q = np.random.default_rng(tohum); t = np.linspace(0, len(P) - 1, 12); S = np.stack([np.interp(t, range(len(P)), P[:, k]) for k in range(3)], 1) + q.normal(size=(12, 3)) * [.12, .03, .12]; M.koy(boruu(S, np.linspace(r0, r0 * .3, 12), 5), 'kabuk', 1.1, 0, sert=None); f = lambda k, s: [tuple(S[q.integers(2, 12)] + q.normal(size=3) * [s, .10, s] + [0, -.16, 0]) for _ in range(k)]; M.koy(gul(f(int(n * .52), dag), .18, tohum), 'bez', GUL, 0, .42, 25); M.koy(yaprak(f(int(n * 1.3), dag * 1.1), .24, tohum), 'bez', YAP, 0, sert=0); B = f(n // 4, dag); M.koy(gul(B, .30, tohum, ince=False), 'bez', GUL, 1, .42, 0)
    asma([(-16.6, -.45, 0), (-15.2, -.5, 4), (-12.6, -.5, 7.6), (-11.6, -.5, 9.4), (-9, -.7, 9.8)], .16, 1, 34); asma([(-8.9, -.5, 0), (-9.1, -.55, 5), (-8.9, -.6, 10), (-7.6, -.6, 14.6), (-7.0, -.6, 18.4)], .14, 2, 30); asma([(16.2, -.45, 0), (14.6, -.5, 3), (12.5, -.55, 8), (12.3, -.6, 13.4)], .15, 3, 26); asma([(-4.0, -4.7, 0), (-5.3, -4.7, 4.4), (-4.9, -4.9, 8.8), (-2.6, -5.1, 10.2)], .12, 4, 24, .35)
    for a, b, h in ((-17, -9.4, 14.4), (-15.4, -9.4, 16.6), (-9.4, -5.5, 18.8), (9.2, 17, 14.0), (9.2, 15.4, 16.2), (5.4, 9.2, 18.4)): c.carp_kutu((a + b) / 2, T / 2, b - a, T, -1.5, h)
    c.carp_kutu(-3.6, T / 2, 3.8, T, -1.5, 13.4); c.carp_kutu(3.6, T / 2, 3.8, T, -1.5, 13.2); c.carp_kutu(0, T / 2, 3.6, T, 6.9, 12.4); [c.carp_kutu(s * 16.4, T + 2.2, 1.2, 4.4, -1, 9) for s in (-1, 1)]; [c.carp_kutu(s * 16.4, T + 5.6, 1.2, 2.4, -1, 5) for s in (-1, 1)]; c.carp_kutu(-1.3, -2.4, 8.8, 5.0, 8.6, 9.6); [c.carp_silindir(x, KY, .72, 0, 8.6) for x in KX]; c.carp_silindir(4.7, KY, .72, 0, 3.2); c.carp_kutu(0, -2.9, 11.6, 5.4, -.6, .58); c.carp_kutu(0, -3.2, 13.4, 6.8, -.6, .2); [c.carp_kutu(x, y, L, 1.1, 0, rr * 1.7, a) for x, y, _, rr, L, a in D]
    print('ucgen', M.ucgen(0), M.ucgen(1)); BK = [(0, -20, 3), (-14, -12, 4), (14, -14, 8), (0, -40, 14), (6, 20, 6), (-20, -4, 5)]; [denetle(M, l, BK) for l in (0, 1)]
    def boya(PP, NN): n = np.array([noise.noise(Vector(p) / 3.3) for p in PP]); t = np.clip(1 - PP[:, 2] / 4, 0, 1); y = np.clip(t * .6 + n * .5, 0, 1)[:, None]; return (np.ones(3) * (1 - y) + np.array([.66, .72, .60]) * y) * (1 + .10 * n[:, None])
    M.yaz(((0,), (1,)), ao=AOq, uzak=6, zemin=0, ao_taban=.34, boya=boya)
if 'gul_meydan' in SEC:
    M = Model('gul_meydan'); c = M.carp; n = 32; a = np.arange(n) / n * 2 * PI; C_ = lambda r, z: np.stack([r * np.cos(a), r * np.sin(a), np.full(n, float(z))], 1); Z = .32
    for r, z0, z1 in ((13.6, -.7, Z),): M.koy(loft([C_(r, z0), C_(r, z1 - .05), C_(r - .05, z1)]), 'mermer', MER, 0, sert=30); c.carp_silindir(0, 0, r, -1, z1)
    r = np.random.default_rng(6)
    for r0, r1, kat, renk in ((13.55, 12.5, 'mermer', MER), (12.5, 8.8, 'kaldirim', (1.12, 1.05, 1.08)), (8.8, 8.2, 'mermer', KIREC), (8.2, 4.95, 'kaldirim', (1.0, .94, .98)), (4.35, 2.0, 'mermer', (.55, .50, .55)), (2.0, .05, 'mermer', KIREC)): M.koy(yukari(loft([C_(r0, Z), C_(r1, Z)])), kat, renk, 0, sert=0)
    for k in range(8): # sekiz kol: mermer şerit
        t = k / 8 * 2 * PI + PI / 8; d = np.array([math.cos(t), math.sin(t)]); q = np.array([-d[1], d[0]]) * .28; M.koy(yukari(Ag([(*(d * 5 - q), Z + .012), (*(d * 12.5 - q), Z + .012), (*(d * 12.5 + q), Z + .012), (*(d * 5 + q), Z + .012)], [(0, 1, 2, 3)])), 'mermer', MER, 0, sert=0)
    for k in range(10): # kuru havuzun kenarı: on parça, ikisi kopmuş
        if k in (3, 8): continue
        t0, t1 = [(k + s) / 10 * 2 * PI for s in (.04, .96)]; m = 4; V = []
        for i in range(m + 1): t = t0 + (t1 - t0) * i / m; V += [(q * math.cos(t), q * math.sin(t), z) for q, z in ((4.95, Z), (4.95, Z + .30), (5.08, Z + .34), (5.08, Z + .46), (4.30, Z + .46), (4.38, Z))]
        M.koy(Ag(V, [(i * 6 + j, (i + 1) * 6 + j, (i + 1) * 6 + j + 1, i * 6 + j + 1) for i in range(m) for j in range(5)] + [tuple(range(6)), tuple(range(m * 6, m * 6 + 6))[::-1]]), 'mermer', MER, 0, sert=30); tm = (t0 + t1) / 2; c.carp_kutu(4.66 * math.cos(tm), 4.66 * math.sin(tm), .7, 2.7, 0, Z + .45, math.degrees(tm))
        M.koy(yukari(Ag([(q * math.cos(t), q * math.sin(t), Z + .44) for t in (t0, tm, t1) for q in (4.3, 5.08)], [(0, 1, 3, 2), (2, 3, 5, 4)])), 'mermer', MER, 1, sert=0)
    b = np.arange(16) / 16 * 2 * PI; B = lambda r, z: np.stack([r * np.cos(b), r * np.sin(b), np.full(16, float(z))], 1); M.koy(loft([B(13.6, -.7), B(13.6, Z)]), 'mermer', MER, 1); M.koy(loft([B(13.6, Z), B(5, Z), B(.05, Z)]), 'kaldirim', (1.1, 1.04, 1.08), 1)
    M.koy(gul([(math.cos(t) * q, math.sin(t) * q, Z + .06) for t, q in zip(r.uniform(0, 6.28, 26), r.uniform(5.3, 13, 26))][:16], .10, 7, .5, False), 'bez', GUL, 0, .42, 0) # yere dökülmüş güller
    print('ucgen', M.ucgen(0), M.ucgen(1)); M.yaz(((0,), (1,)), ao=AOq, uzak=2, zemin=0, ao_taban=.45)
if 'gul_kemeri' in SEC:
    M = Model('gul_kemeri'); c = M.carp; r = np.random.default_rng(11); aa, om, yu = 2.45, 2.55, 2.15; X, Zz = kemer(aa, yu, 8); YOL_ = [(-aa, 0), (-aa, 1.3)] + [(x, om + z) for x, z in zip(X, Zz)] + [(aa, 1.3), (aa, 0)]
    for y in (-.38, .38): M.koy(boruu([(x, y, z - .3 * (z == 0)) for x, z in YOL_], .05, 4), 'demir', DEM, 0, sert=None); 
    M.koy(topla(*[boruu([(x, -.38, z), (x, .38, z)], .032, 3) for x, z in YOL_[1:-1]]), 'demir', DEM, 0, sert=None); M.koy(topla(*[torna([(.05, om + yu + .0), (.11, om + yu + .25), (.02, om + yu + .75)], 4, 0, y, uv=False) for y in (-.38, .38)]), 'demir', DEM, 0, sert=None)
    P = np.array([(x, 0, z) for x, z in YOL_]); t = np.linspace(0, 1, 60); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); S = np.stack([np.interp(t * L[-1], L, P[:, k]) for k in range(3)], 1)
    for f, k0, k1 in ((0, 0, 40), (2.2, 59, 22)): idx = np.linspace(k0, k1, 11).astype(int); M.koy(boruu([tuple(S[i] + [.10 * math.sin(i * .5 + f), .30 * math.sin(i * .33 + f), .06 * math.cos(i * .5)]) for i in idx], np.linspace(.085, .03, 11), 4), 'kabuk', 1.1, 0, sert=None)
    sac = lambda n, s: [tuple(S[int(i)] + r.normal(size=3) * [s, .26, s] + [0, 0, .10]) for i in np.clip(r.normal(30, 15, n), 3, 56)]; M.koy(gul(sac(20, .13), .145, 3), 'bez', GUL, 0, .42, 25); M.koy(yaprak([tuple(np.array(p) * [1, .45, 1]) for p in sac(26, .07)], .20, 5), 'bez', YAP, 0, sert=0)
    k = len(YOL_); V = [(x * q, y, z * (1 if q == 1 else .985)) for (x, z) in YOL_ for q, y in ((1.03, -.3), (1.03, .3))]; m = Ag(V, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(k - 1)] + [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2)[::-1] for i in range(k - 1)]); M.koy(m, 'bez', YAP, 1, sert=0); M.koy(gul(sac(8, .10), .24, 4, ince=False), 'bez', GUL, 1, .42, 0)
    [c.carp_silindir(s * aa, 0, .3, -.3, 2.6, ustu=False, ince=True) for s in (-1, 1)]; print('ucgen', M.ucgen(0), M.ucgen(1)); M.yaz(((0,), (1,)), ao=AOq, uzak=1.5, zemin=0, ao_taban=.5)
if 'gul_vazosu' in SEC:
    M = Model('gul_vazosu'); r = np.random.default_rng(2); M.koy(kutu(0, 0, -.3, .5, .95, .95, tpah=.06), 'mermer', KIREC, (0, 1)); M.koy(torna([(.30, .5), (.36, .58), (.16, .74), (.18, .86), (.46, 1.12), (.54, 1.40), (.62, 1.50), (.60, 1.58), (.44, 1.52)], 9, uv=False), 'mermer', MER, 0, sert=40); M.koy(torna([(.3, .5), (.17, .8), (.56, 1.45), (.4, 1.55)], 5, uv=False), 'mermer', MER, 1, sert=40)
    f = lambda n, q, z0, z1: [(math.cos(t) * R, math.sin(t) * R, z0 + (z1 - z0) * (1 - (R / q) ** 2) * r.uniform(.7, 1)) for t, R in zip(r.uniform(0, 6.28, n), q * np.sqrt(r.uniform(0, 1, n)))]; M.koy(torna([(.50, 1.45), (.72, 1.75), (.52, 2.08), (.05, 2.22)], 7, uv=False), 'bez', (.22, .36, .23), (0, 1), sert=None); M.koy(gul(f(12, .78, 1.62, 2.30), .15, 1), 'bez', GUL, 0, .42, 25); M.koy(yaprak(f(14, .74, 1.55, 2.1), .22, 3), 'bez', YAP, 0, sert=0); M.koy(gul(f(5, .7, 1.6, 2.3), .22, 2, ince=False), 'bez', GUL, 1, .42, 0)
    M.carp.carp_silindir(0, 0, .58, -.3, 1.5); print('ucgen', M.ucgen(0), M.ucgen(1)); M.yaz(((0,), (1,)), ao=AOq, uzak=1.5, zemin=0, ao_taban=.45)
if 'sutun' in SEC:
    M = Model('sutun'); M.koy(topla(kutu(0, 0, -.4, .55, 2.0, 2.0, tpah=.07), kutu(0, 0, 8.45, 9.0, 1.95, 1.95, alt=True, tpah=.05)), 'mermer', (.80, .74, .80), (0, 1)); M.koy(torna([(.88, .55), (.96, .75), (.84, .95), (.72, 1.1), (.70, 3.6), (.66, 6.0), (.60, 7.5), (.70, 7.65), (.62, 7.8), (.92, 8.45)], 12), 'mermer', (.80, .74, .80), 0, sert=35); M.koy(torna([(.9, .55), (.70, 1.1), (.60, 7.6), (.92, 8.45)], 6), 'mermer', (.80, .74, .80), 1, sert=35)
    M.koy(topla(*[don(torna([(.05, 7.0), (.13, 7.5), (.02, 8.6)], 4, .86, 0, uv=False), 45 + 90 * i) for i in range(4)]), 'altin', (1.2, 1.05, .85), 0, sert=None); M.carp.carp_kutu(0, 0, 2.0, 2.0, -.4, .55); M.carp.carp_silindir(0, 0, .76, .5, 8.5); M.carp.carp_kutu(0, 0, 1.95, 1.95, 8.45, 9.0); print('ucgen', M.ucgen(0), M.ucgen(1)); M.yaz(((0,), (1,)), ao=AOq, uzak=3, zemin=0, ao_taban=.4)
oyuna(*SEC)
