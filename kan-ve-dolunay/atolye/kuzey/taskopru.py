"""Taşköprü: 64 m taş köprü, ortada 28x28 m meydan, suya inen yarım daire göz (yansımasıyla tam halka olur), yıkık korkuluklar, iki fener sütunu ve arasında fener zinciri.
Merkez dünyada (0, 25, -190); y=0 döşeme. bl/bin/python kuzey/taskopru.py [taslak]"""
import sys, math; sys.path[:0] = ['kuzey', 'bl_lib']
import numpy as np, sahne; from kit import *; import arz; from kopru_kur import fener
TASLAK = 'taslak' in sys.argv; sahne.temiz(); M = Model('taskopru'); c = M.carp
W = lambda x, z: (x, -(z + 190)); P = lambda m, x, z, a=0, h=0: kay(don(m, a), *W(x, z), h); yer = lambda x, y: float(arz.y(x, -y - 190)) - 25
TAS, TAS2, SUS, KAL = (1.27, 1.10, .92), (1.12, .97, .82), (1.0, .90, .78), (1.14, 1.04, .96)
MR = lambda *a, **k: M.koy(*a, **k)
M.esle[('blok', SUS)] = ('mermer', (.70, .58, .46))
SU, R, H2, ZB = -14.5, 10.2, 14.0, -18.0   # su kotu, göz yarıçapı, meydanın yarısı, temel
# ---- meydanın gövdesi: doğu ve batı yüzünde büyük göz ----
for lv, n in ((0, 20), (1, 10)):
    m = duvar(28, 0, 28, [(14, R, -60, SU, R, n)], alt=ZB, bz=3.4 if lv == 0 else 30, bx=3.4 if lv == 0 else 30, tepe=False, uc=(False, False), ic=False)
    MR(P(m, -14, -204, -90), 'blok', TAS, lv, sert=30)     # yerel x kuzeyden güneye; ön yüz batıya bakar
    X, Z = kemer(R, R, n); X = np.concatenate([[-R], X, [R]]); Z = np.concatenate([[-3.5], Z, [-3.5]]); d = 8 if lv == 0 else 1; V, F = [], []  # tonoz
    for i in range(d + 1): V += [(-14 + 28 * i / d, x, SU + z) for x, z in zip(X, Z)]
    k = len(X); F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(d) for j in range(k - 1)]; MR(Ag(V, F), 'blok', TAS2, lv, sert=40)
    for y, a in ((-14, 0), (14, 180)): # güney ve kuzey yüzü
        MR(kay(don(duvar(28, 0, 1, alt=ZB + 1, bz=3.4 if lv == 0 else 30, bx=3.4 if lv == 0 else 30, arka=False, tepe=False), a), -14 if a == 0 else 14, y), 'blok', TAS, lv)
for a, x in ((-90, -14), (90, 14)):
    g = lambda m: P(m, x, -190, a); MR(g(soge2(0, R, SU - .3, SU + .02, R, 20, [(0, 0), (0, .34), (1.05, .34), (1.05, 0)])), 'blok', SUS, 0, sert=30); MR(g(soge(0, R, SU, SU, R, 10, 1.05, .3, 0, True, False)), 'blok', SUS, 1, sert=30)
    MR(g(topla(kutu(0, -.28, -.95, -.45, 28.8, .6, alt=True), kutu(0, -.16, -.45, -.02, 28.4, .5, alt=True))), 'blok', SUS, 0); MR(g(kutu(0, -.22, -.95, 0, 28.6, .6, alt=True)), 'blok', SUS, 1)
    MR(g(topla(*[kutu(-13.2 + i * 2.2, -.24, -1.55, -.92, .62, .52, alt=True) for i in range(13)])), 'blok', TAS2, 0)
    for s in (-1, 1): # selyaran: suyu yaran sivri ayak
        y = s * 12.1
        for lv in (0, 1):
            L = [np.array([(-2.0, 0, z), (0, -3.8 * k, z), (2.0, 0, z)]) for z, k in (((ZB, 1.1), (SU + 2, 1.0), (SU + 8.4, .92)) if lv == 0 else ((ZB, 1.1), (SU + 8.4, .92)))]; MR(g(kay(loft(L, False, False, None, False), y)), 'blok', TAS2, lv, sert=0); MR(g(kay(Ag([(-2.15, 0, SU + 8.3), (0, -3.75, SU + 8.3), (2.15, 0, SU + 8.3), (0, 0, SU + 12.2)], [(0, 1, 3), (1, 2, 3), (2, 1, 0)]), y)), 'blok', SUS, lv, sert=0)
        c.carp_kutu(*(W(x + (3.0 if x > 0 else -3.0) * .55, -190 - s * 12.1 * (1 if a > 0 else 1))), 3.0, 3.0, ZB, SU + 8.4)
# yol kolları: güney ve kuzey, uçlarda toprağa iner
EG = .267; dose = lambda q: 0.0 if q < 29.5 else -EG * (q - 29.5)  # q: merkezden uzaklık; uçlar toprağa iner (kuzey yakası daha alçak)
for yn, a, UC in ((-1, 0, 32.0), (1, 180, 34.6)):
    for lv in (0, 1):
        for s in (-1, 1): # yan duvar, küçük göz
            L = UC + .6 - 14; op = [(4.3, 2.0, -60, -5.2, 2.5, 8 if lv == 0 else 4)]; ust = [(0, 0), (15.5, 0), (L, dose(UC + .6) + .02)]
            m = duvar(L, 0, .6, op, ust, alt=-9.5, bz=3.4 if lv == 0 else 30, bx=3.4 if lv == 0 else 30, arka=False, tepe=False, uc=(False, False)); m = kay(don(m, -90), -4.6, -14); MR(don(m if s < 0 else ayna(m), a), 'blok', TAS, lv, sert=30)
        n = 7 if lv == 0 else 3; qs = [14, 18, 22, 26, 29.5, (29.5 + UC + .6) / 2, UC + .6] if lv == 0 else [14, 29.5, UC + .6]; V = [(x, -q, dose(q) + (.05 if x == 0 else 0)) for q in qs for x in (-4.6, 0, 4.6)]; MR(don(Ag(V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3)[::-1] for i in range(len(qs) - 1) for j in range(2)]), a), 'kaldirim', KAL, lv)
    MR(don(topla(*[soge(0, 2.0, -5.2, -5.2, 2.5, 6, .5, .2, 0, True, True)]), 0), 'blok', SUS, 0) if False else None
    c.carp_kutu(0, yn * (14 + 7.75), 9.2, 15.5, -7, 0); LU = UC + .6 - 29.5; c.carp_rampa(0, yn * (29.5 + LU / 2), 9.2, LU, -8, *((0, dose(UC + .6)) if yn > 0 else (dose(UC + .6), 0)), ince=True)
c.carp_kutu(0, 0, 28, 28, -4.3, 0); [c.carp_kutu(0, s * 12.1, 28, 3.8, ZB, -4) for s in (-1, 1)]; [c.carp_kutu(0, s * 9.4, 28, 1.8, SU + 3.8, -4) for s in (-1, 1)]; [c.carp_kutu(0, s * 7.4, 28, 2.4, SU + 7.0, -4) for s in (-1, 1)]
# ---- meydan döşemesi: taşın çevresinde halkalar ----
n = 24; a = (np.arange(n) + .5) / n * 2 * PI; C_ = lambda r: np.stack([r * np.cos(a), r * np.sin(a), np.full(n, 0.0)], 1); D = {}
def kare(r): t = 13.98 / np.maximum(abs(np.cos(a)), abs(np.sin(a))); return np.stack([t * np.cos(a), t * np.sin(a), np.zeros(n)], 1)
for r0, r1, kat, renk in ((0.05, 3.2, 'blok', SUS), (3.2, 3.7, 'mermer', (.80, .66, .55)), (3.7, 8.0, 'kaldirim', KAL), (8.0, 8.5, 'mermer', (.80, .66, .55)), (8.5, 12.6, 'kaldirim', (1.04, .95, .88)), (12.6, 13.2, 'mermer', (.80, .66, .55))): MR(yukari(loft([C_(r0), C_(r1)])), kat, renk, 0, sert=0)
MR(yukari(loft([C_(13.2), kare(0)])), 'kaldirim', KAL, 0, sert=0); K4 = [(sx * 13.98, sy * 13.98) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]; q = kare(0)
for x, y in K4: i = [j for j in range(n) if abs(q[j, 0] - x) < .02 or abs(q[j, 1] - y) < .02]; b = sorted(i, key=lambda j: math.hypot(q[j, 0] - x, q[j, 1] - y))[:2]; MR(yukari(Ag([q[b[0]], (x, y, 0), q[b[1]]], [(0, 1, 2)])), 'kaldirim', KAL, 0, sert=0)
MR(Ag([(-14, -14, 0), (14, -14, 0), (14, 14, 0), (-14, 14, 0)], [(0, 1, 2, 3)]), 'kaldirim', KAL, 1)
# ---- korkuluk: kırık, 6-8 m'de bir gedik ----
GEDIK = []; r = np.random.default_rng(8)
def korkuluk(p, q, bosluk, uclar=(1, 1)):
    """p -> q arası (dünya x, z), bosluk: [(baş, son)] metre. dış yan sağda"""
    A, B = np.array(W(*p)), np.array(W(*q)); d = B - A; L = float(np.hypot(*d)); an = math.degrees(math.atan2(d[1], d[0])); g = lambda m: kay(don(m, an), *A); par, s = [], 0.0
    for b0, b1 in bosluk: par.append((s, b0, s == 0, False)); s = b1; o = A + d / L * (b0 + b1) / 2; GEDIK.append((round(o[0], 2), round(-o[1] - 190, 2)))
    par.append((s, L, not bosluk, True))
    for s0, s1, k0, k1 in par:
        if s1 - s0 < .4: continue
        x = np.linspace(s0, s1, max(2, int((s1 - s0) / 1.3) + 1)); h = np.full(len(x), 1.05)
        if s0 > 0: h[0] = r.uniform(.35, .6); h[1:2] = r.uniform(.75, .95)
        if s1 < L - .1: h[-1] = r.uniform(.3, .55); h[-2:-1] = r.uniform(.8, 1.0) if len(x) > 3 else h[-2:-1]
        MR(g(kay(duvar(s1 - s0, 0, .52, (), [(a - s0, b) for a, b in zip(x, h)], alt=-.1, bx=9), s0, -.26)), 'blok', TAS, 0); MR(g(kutu((s0 + s1) / 2, 0, 0, 1.0, s1 - s0, .5)), 'blok', TAS, 1); cc = A + d / L * (s0 + s1) / 2; c.carp_kutu(*cc, s1 - s0, .52, -1, 1.0, an)
        for e, var in ((s0, k0 or s0 > 0), (s1, k1 or s1 < L)):
            if var and (e == 0 and uclar[0] or e == L and uclar[1]): MR(g(direk(.86, .86, [(-.2, 0), (1.25, 0), (1.35, .12), (1.55, .12), (2.0, -.34)], 0, x=e)), 'blok', SUS, 0)
        if s1 < L - .1: MR(g(egrit(topla(kay(don(kutu(0, 0, 0, .34, .7, .46), 24), s1 + .45, .3), kay(don(kutu(0, 0, 0, .26, .5, .4), -35), s1 + 1.0, -.1)), .05, .7, int(s1 * 7))), 'blok', TAS2, 0)
e = 13.72
korkuluk((e, -176.28), (e, -203.72), [(4.4, 6.8), (12.2, 14.8), (20.4, 22.8)]); korkuluk((-e, -203.72), (-e, -176.28), [(5.6, 8.0), (13.0, 15.4), (20.8, 23.2)])
korkuluk((-e, -176.28), (-4.8, -176.28), [(3.4, 5.6)]); korkuluk((4.8, -176.28), (e, -176.28), [(3.2, 5.6)]); korkuluk((-4.8, -203.72), (-e, -203.72), [(2.6, 4.8)]); korkuluk((e, -203.72), (6.6, -203.72), [(2.2, 4.6)])
for s in (-1, 1):
    p, q = ((4.34, -159.0), (4.34, -176.0)), ((-4.34, -176.0), (-4.34, -159.0)); korkuluk(*(p if s > 0 else q), [(6.0, 8.4)], (0, 0)); p, q = ((4.34, -204.0), (4.34, -221.0)), ((-4.34, -221.0), (-4.34, -204.0)); korkuluk(*(p if s > 0 else q), [(8.6, 11.0)], (0, 0))
# ---- fener sütunları ve zincir ----
FX = (-12.5, 5.7); FZ = -203.3; TEPE = 11.6
for x in FX:
    X, Y = W(x, FZ); MR(direk(1.9, 1.9, [(-.2, .25), (.5, .25), (.8, 0), (1.9, 0), (2.2, .2), (2.5, -.25)], .2, False, True, X, Y), 'blok', SUS, 0, sert=30); MR(torna([(.70, 2.3), (.56, 6), (.50, TEPE - .9), (.86, TEPE - .3), (.95, TEPE)], 8, X, Y, .5, ust=True), 'blok', TAS, 0, sert=30)
    MR(topla(direk(1.9, 1.9, [(-.2, .1), (2.4, -.1)], 0, False, True, X, Y), torna([(.70, 2.3), (.50, TEPE - .9), (.95, TEPE)], 5, X, Y, .5, uv=False)), 'blok', TAS, 1, sert=30)
    MR(torna([(.62, TEPE + .1), (.84, TEPE + 2.0)], 4, X, Y, .5, uv=False), 'cam', 1, (0, 1), 1.0, 20); MR(topla(*[kay(don(kutu(.74, 0, TEPE, TEPE + 2.05, .13, .13), 90 * i + 45), X, Y) for i in range(4)]), 'demir', (1, .9, .8), 0); MR(torna([(1.25, TEPE + 1.95), (1.12, TEPE + 2.25), (.45, TEPE + 3.3), (.06, TEPE + 4.6)], 4, X, Y, .5, True, uv=False), 'padavra', (1.1, .9, 1.0), (0, 1), sert=20); MR(torna([(.2, TEPE + 4.3), (.05, TEPE + 4.9), (.01, TEPE + 5.8)], 4, X, Y, uv=False), 'altin', 1, 0)
    c.carp_kutu(X, Y, 2.1, 2.1, -.2, 2.4); c.carp_silindir(X, Y, .75, 2.4, TEPE); c.carp_silindir(X, Y, 1.2, TEPE - .3, TEPE + 2.3)
x0, x1 = FX[0] + .5, FX[1] - .5; xm, dy = (x0 + x1) / 2, 3.5; zf = lambda x: TEPE - .5 - dy + dy * (abs(x - xm) / ((x1 - x0) / 2)) ** 1.8; X, Y = W(0, FZ); xs = np.linspace(x0, x1, 15)
MR(boruu([(x, Y, zf(x)) for x in xs], .055, 4), 'demir', (1.2, 1, .9), 0); MR(boruu([(x, Y, zf(x)) for x in xs[::2]], .07, 3), 'demir', 1, 1); FEN = []
for i in range(1, 8):
    x = x0 + (x1 - x0) * i / 8; z = zf(x) - .35; k = 1.0 + .22 * (i % 2); FEN.append((round(x, 2), round(z - .4 * k + 25, 2), FZ)); g = lambda m: kay(don(m, 17 * i), x, Y, z); MR(g(torna([(.18 * k, -.78 * k), (.34 * k, -.45 * k), (.24 * k, -.02)], 5, uv=False)), 'cam', 1, (0, 1), 1.0, 20); MR(g(torna([(.34 * k, -.05), (.05, .35)], 5, uv=False)), 'demir', (1, .9, .8), 0); MR(g(torna([(.03, -.98 * k), (.19 * k, -.76 * k)], 5, uv=False)), 'demir', (1, .9, .8), 0)
# gözün altında asılı fener, uçlarda lambalar, nehirde düşmüş bloklar, ayak dibinde sahanlık
MR(boruu([(0, 0, -4.4), (0, 0, -6.6)], .05, 4), 'demir', 1, 0); MR(torna([(.5, -9.0), (.85, -7.6)], 6, uv=False), 'cam', 1, (0, 1), 1.0, 20); MR(topla(torna([(1.05, -7.65), (.9, -7.4), (.06, -6.4)], 6, 0, 0, 0, True, uv=False), torna([(.05, -9.8), (.55, -8.98)], 6, uv=False)), 'demir', (1, .9, .8), (0, 1), sert=20)
for x in (-4.34, 4.34):
    for z in (-159.0, -221.0):
        for lv in (0, 1):
            for m, kat, renk, i in fener(*W(x, z), .3, 4.2, lv): MR(m, kat if kat != 'mermer' else 'blok', renk if kat != 'mermer' else SUS, lv, i, 30)
for i in range(7): x, z, s_, a_ = [(17.5, -187, 1.8, 20), (20.4, -192.5, 1.4, 50), (18.6, -195.6, 1.1, 10), (-17.8, -193, 1.6, 70), (-19.6, -187.4, 1.2, 35), (23.5, -189, 1.0, 5), (-16.6, -184.6, 1.0, 15)][i]; MR(egrit(kay(bok(don(kutu(0, 0, -1.6, .75 * s_, 1.5 * s_, 1.1 * s_, pah=.12, tpah=.1), a_), lambda V: V + np.stack([0 * V[:, 2], V[:, 2] * .22, V[:, 0] * .16], 1)), *W(x, z), SU - .1), .07, .9, i), 'blok', TAS2, 0, sert=30)
MR(kutu(0, -9.6, ZB, SU + 1.1, 28, 1.5), 'blok', TAS2, (0, 1)); c.carp_kutu(0, -9.6, 28, 1.5, ZB, SU + 1.1)
def boya(PP, NN):
    """aşağıya doğru yosun ve ıslaklık"""
    t = np.clip((PP[:, 2] + 3) / -11, 0, 1); n = np.array([noise.noise(Vector(p) / 3.1) for p in PP]); y = np.clip(t * 1.1 + n * .35, 0, 1)[:, None]; k = np.array([[1, 1, 1]]) * (1 - y) + np.array([[.52, .66, .46]]) * y; return k * (1 + .10 * n[:, None])
print('ucgen', M.ucgen(0), M.ucgen(1)); BK = [(0, -5, 4), (25, 0, -8), (-25, 5, -6), (0, -40, 5), (30, 20, 6), (0, 0, -12), (-20, -20, 3)]; [denetle(M, l, BK) for l in (0, 1)]
M.yaz(((0,), (1,)), ao=12 if TASLAK else 40, uzak=9, zemin=yer, ao_taban=.34, boya=boya); oyuna('taskopru'); print('gedik', GEDIK); print('fener', FEN)
