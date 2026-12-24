"""Kale köprüsü: güney burcu (31,-251), rampalı yol, beş sivri gözlü köprü (iki gözün tacı düşmüş). Merkez (31, y 29, -251), yön 0. Ayrıca köprü kalası.
bl/bin/python kuzey/kale_koprusu.py [taslak]"""
import sys, math; sys.path[:0] = ['kuzey', 'bl_lib']
import numpy as np, sahne; from kit import *; import arz; from kopru_kur import *
TASLAK = 'taslak' in sys.argv; sahne.temiz(); M = Model('kale_koprusu'); KD_ = math.degrees(KA)
DUV, DUV2, SUS, KOYU = (1.16, 1.13, 1.26), (1.02, .99, 1.12), (1.27, 1.24, 1.24), (.70, .68, .80); M.esle[('blok', SUS)] = ('mermer', (.78, .70, .76)); CATI = (1.10, .92, 1.22)
yer = lambda x, y: float(arz.y(x + 31, -y - 251)) - 29
for lv in (0, 1): kopru(lambda m, kat, renk, isik=0, sert=35: M.koy(don(m, KD_), kat, renk, lv, isik, sert), lv, DUV, DUV2, SUS, KOYU)
isik = []
def lamba(x, y, z, a=0, h=3.6):
    for lv in (0, 1):
        for m, kat, renk, i in fener(0, 0, 0, h, lv): M.koy(kay(don(m, a), x, y, z), kat, renk, lv, i, 30)
    isik.append((round(x + 31, 2), round(z + 29 + h - .2, 2), round(-y - 251, 2)))
u = np.array([math.cos(KA), math.sin(KA)]); v = np.array([-u[1], u[0]])
for i in range(1, GOZ): 
    for s in (-1, 1): p = u * i * AD + v * s * (KT / 2 - .28); lamba(*p, doz(i * AD) + .85, KD_)
# güney burcu
RB = 6.5; f = KD_ / 45 - .5; c8 = 1 / math.cos(PI / 8); ZB = -13.5
for lv in (0, 1):
    pr = [(RB + 2.2, ZB), (RB + 1.1, -7), (RB + 1.0, -6.4), (RB + .5, -6.2), (RB + .2, -2.6), (RB + .7, -1.5), (RB + .7, -.15), (RB + .4, 0)] if lv == 0 else [(RB + 2, ZB), (RB + .3, -3), (RB + .6, -1.4), (RB + .4, 0)]
    M.koy(torna([(r * c8, z) for r, z in pr], 8, 0, 0, f, ust=lv == 1), 'blok', DUV, lv, sert=20)
a8 = (np.arange(8) + f) / 8 * 2 * PI; R8 = lambda r, z: np.stack([r * c8 * np.cos(a8), r * c8 * np.sin(a8), np.full(8, z)], 1); M.koy(loft([R8(RB + .4, 0), R8(3.6, .02), R8(.05, .02)]), 'kaldirim', (1.12, 1.05, 1.08), 0); M.carp.carp_silindir(0, 0, RB + .5, ZB, 0)
for i in range(8):
    b = (i + .5 + f) * 45; q = round((b - KD_) / 45) % 8; d = math.radians(b); w = 2 * (RB + .1) * math.tan(PI / 8)
    if q in (0, 2): continue
    M.koy(kay(don(topla(kutu(0, 0, -.1, .95, w - .5, .5), direk(.9, .9, [(-.2, 0), (1.25, 0), (1.35, .1), (1.6, -.3)], .1, x=w / 2)), b + 90), (RB + .1) * math.cos(d), (RB + .1) * math.sin(d)), 'blok', SUS, 0); M.koy(kay(don(kutu(0, 0, -.1, .95, w, .5), b + 90), (RB + .1) * math.cos(d), (RB + .1) * math.sin(d)), 'blok', SUS, 1); M.carp.carp_kutu((RB + .1) * math.cos(d), (RB + .1) * math.sin(d), w, .5, -1, .95, b + 90)
# köprü ağzında iki fener direği (iri, sivri başlıklı)
for s in (-1, 1):
    p = u * (RB - .1) + v * s * 4.3
    for lv in (0, 1):
        M.koy(kay(don(direk(1.7, 1.7, [(-3, .3), (1.0, .3), (1.3, 0), (5.2, -.12), (5.5, .15), (6.0, .15)] if lv == 0 else [(-3, .3), (6, 0)], .25 if lv == 0 else 0), KD_), *p), 'blok', DUV2, lv, sert=30); M.koy(kay(don(torna([(.62, 6.0), (.70, 7.3)], 4, 0, 0, .5, uv=False), KD_), *p), 'cam', 1, lv, 1.0, 20)
        M.koy(kay(don(torna([(1.05, 7.2), (.95, 7.5), (.45, 8.6), (.03, 10.6)], 4, 0, 0, .5, True, uv=False), KD_), *p), 'padavra', CATI, lv, sert=20)
    isik.append((round(p[0] + 31, 2), 36.0, round(-p[1] - 251, 2))); M.carp.carp_kutu(*p, 1.9, 1.9, -3, 7.4, KD_)
# rampalı yol: plato (6.5,-242.3) -> burç
b = math.radians(KD_ + 90); e = np.array([math.cos(b), math.sin(b)]); n = np.array([-e[1], e[0]]); s0, s1 = RB, 26.6; h1 = yer(*(e * s1)) + .12; YK = lambda s: h1 * (s - s0) / (s1 - s0); g = lambda m: don(m, math.degrees(b)); L = s1 - s0
for lv in (0, 1):
    k = 6 if lv == 0 else 2; X = np.linspace(s0, s1, k + 1); M.koy(g(Ag([(x, y, YK(x)) for x in X for y in (-3.4, 0, 3.4)], [(i * 3 + j, i * 3 + j + 3, i * 3 + j + 4, i * 3 + j + 1) for i in range(k) for j in range(2)])), 'kaldirim', (1.12, 1.05, 1.08), lv)
    for y, a in ((-3.6, 0), (3.6, 180)): m = duvar(L, 9, .5, (), [(0, YK(s0) + .85), (L, YK(s1) + .85)] if a == 0 else [(0, YK(s1) + .85), (L, YK(s0) + .85)], alt=-12, bz=3.4 if lv == 0 else 20, bx=3.4 if lv == 0 else 30, uc=(True, True)); M.koy(g(kay(m, s0, -3.9, 0) if a == 0 else kay(don(m, 180), s1, 3.9, 0)), 'blok', DUV, lv)
    if lv == 0:
        for y in (-3.65, 3.65):
            for x in np.linspace(s0 + 1, s1 - .3, 5): M.koy(g(direk(.9, .9, [(-9, 0), (YK(x) + 1.1, 0), (YK(x) + 1.2, .1), (YK(x) + 1.5, -.25)], .1, x=x, y=y)), 'blok', SUS, 0)
p = e * (s0 + s1) / 2; M.carp.carp_rampa(*p, 7.4, L, -13, h1, 0, KD_ + 0) if False else M.carp.carp_rampa(*p, 7.4, L, -13, 0, h1, math.degrees(b) - 90, ince=True)
for y in (-3.65, 3.65): q = p + n * y; M.carp.carp_rampa(*q, .5, L, -13, .85, h1 + .85, math.degrees(b) - 90, ince=True)
for s in (-1, 1): q = e * (s1 - .4) + n * s * 3.65; lamba(*q, YK(s1) + .9, math.degrees(b))
# köprü çarpışması: dilim dilim eğik döşeme, korkuluk, ayak
for i in range(GOZ):
    gp = BOSL.get(i); par = [(0, AD)] if not gp else [(0, AD / 2 - gp[1] / 2), (AD / 2 + gp[1] / 2, AD)]
    for a, c in par:
        s0_, s1_ = i * AD + a, i * AD + c; m = u * (s0_ + s1_) / 2; M.carp.carp_rampa(*m, KT, s1_ - s0_, doz(s0_) - 1.8, doz(s0_), doz(s1_), KD_ - 90, ince=True)
        for s in (-1, 1): q = m + v * s * (KT / 2 - .28); M.carp.carp_rampa(*q, .56, s1_ - s0_, doz(s0_) - 1, doz(s0_) + 1.0, doz(s1_) + 1.0, KD_ - 90, ince=True)
    if i: q = u * i * AD; M.carp.carp_kutu(*q, AD - 11, KT + 1.4, kyer(i * AD) - 2, doz(i * AD) - 2.2, KD_)
print('ucgen', M.ucgen(0), M.ucgen(1)); BK = [(20, 5, 4), (-30, 5, 2), (-10, 60, 6), (0, 0, 2), (0, 20, -6), (-25, 60, -20)]; [denetle(M, l, BK) for l in (0, 1)]
sy = lambda P, N: 1 - .30 * np.clip((-P[:, 2] - 8) / 30, 0, 1)
M.yaz(((0,), (1,)), ao=12 if TASLAK else 40, uzak=10, zemin=yer, ao_taban=.34, boya=sy); print('isik =', isik)
# kalas köprü: düşen tacın üstüne atılmış ahşap (boşluk 5 m, eğim köprününki)
K = Model('kopru_kalas'); eg = 22 / KL; r = np.random.default_rng(3); Z = lambda x: x * eg
for y in (-1.25, 0, 1.25): K.koy(Ag((lambda c: c)([(x, y + dy, Z(x) + dz) for x in (-3.9, 3.9) for dy, dz in ((-.16, -.42), (.16, -.42), (.16, -.06), (-.16, -.06))]), [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), 'kiris', (1.2, 1.1, 1.1), 0, boyuna=True)
for i in range(13):
    x = -3.6 + i * .6 + r.uniform(-.05, .05); m = kutu(0, 0, -.06, .05, .50, 3.5 + r.uniform(-.25, .35), alt=True); m = don(m, r.uniform(-4, 4)); m = kay(m, x, r.uniform(-.12, .12), Z(x)); K.koy(tahtauv(bok(m, lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], (V[:, 0] - x) * eg], 1)), 1, i), 'tahta', (1.15, 1.0, 1.0) if i % 3 else (.9, .8, .85), 0, sert=20)
K.carp.carp_rampa(0, 0, 3.4, 7.6, -.6, Z(-3.8) + .05, Z(3.8) + .05, -90, ince=True); K.yaz(((0,),), ao=16, uzak=3, zemin=None, ao_taban=.4); oyuna('kale_koprusu', 'kopru_kalas')
print('kalas yerleri', [tuple(np.round(((u * (i + .5) * AD)[0] + 31, 29 + doz((i + .5) * AD), -(u * (i + .5) * AD)[1] - 251), 2)) for i in BOSL], 'yon', round(KA, 4))
