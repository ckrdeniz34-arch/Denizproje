"""Gümüşgöl: yarı kule (kırık tacı ayı kadeh gibi tutar), iskele parçası, yarı batık kayık. bl/bin/python kuzey/gol.py [taslak] [yari_kule|iskele|kayik]"""
import sys, math; sys.path[:0] = ['kuzey', 'bl_lib']
import numpy as np, sahne; from kit import *; import arz
TASLAK = 'taslak' in sys.argv; sahne.temiz(); SEC = [a for a in sys.argv[1:] if a in ('yari_kule', 'iskele', 'kayik')] or ['yari_kule', 'iskele', 'kayik']; AOq = 12 if TASLAK else 40
D2 = PI / 180; ISLAK, ISLAK2, SUS = (1.12, 1.16, 1.24), (.96, 1.0, 1.08), (1.0, 1.0, 1.0); ODUN, ODUN2 = (1.24, 1.22, 1.20), (1.05, 1.02, 1.02)
if 'yari_kule' in SEC:
    TX, TZ, TY = -7.0, -4.0, 8.6; M = Model('yari_kule'); c = M.carp; M.esle[('blok', SUS)] = ('mermer', (.66, .66, .72)); yer = lambda x, y: float(arz.y(x + TX, -y + TZ)) - TY
    FA = math.atan2(-(70 - TZ), 18 - TX)  # kameranın yönü (Blender açısı); fi=0 kameraya bakan ön yüz, + yan kameradan bakınca sağ
    KF = [-180, -150, -128, -112, -96, -80, -62, -46, -30, -12, 8, 26, 44, 60, 76, 92, 108, 126, 150, 180]; KH = [16.2, 17.2, 21.4, 24.0, 23.2, 21.2, 15.0, 10.6, 6.2, 3.4, 2.6, 4.6, 7.6, 11.2, 16.4, 20.2, 19.0, 17.6, 16.6, 16.2]  # kırık taç
    H = lambda f: float(np.interp((f + 180) % 360 - 180, KF, KH)); ro = lambda z: 5.75 - .55 * min(1, max(0, z + 2) / 7) - .012 * max(0, z - 5); KAL = 1.15
    def govde(lv):
        n = 30 if lv == 0 else 12; fs = np.arange(n) * 360 / n - 180; r = np.random.default_rng(3); h = np.array([H(f) + (r.uniform(-.9, .9) if lv == 0 else 0) for f in fs]); zk = [-3.5, 1.2, 4.6, 8.4, 12.2, 15.6, 19.2] if lv == 0 else [-3.5, 8.4, 15.6]
        AC = {13: (9.4, 12.2, 13.4), 14: (9.4, 13.4, 12.2), 16: (9.4, 12.0, 13.2), 17: (9.4, 13.2, 12.0)} if lv == 0 else {}   # arka pencereler: parça -> (eşik, sol üst, sağ üst)
        AC = {(k + 15) % 30: v for k, v in AC.items()}; KAPI = {19: (-3.4, 2.5, 3.5), 20: (-3.4, 3.5, 2.5)} if lv == 0 else {}
        V, F = [], []; p = lambda f, z, ic: (FN(f, (ro(z) - (KAL if ic else 0)))) + (z,); FN = lambda f, q: (q * math.cos(FA + f * D2), q * math.sin(FA + f * D2))
        def q4(*P): b = len(V); V.extend(P); F.append((b, b + 1, b + 2, b + 3))
        for j in range(n):
            f0, f1 = fs[j], fs[j] + 360 / n; h0, h1 = h[j], h[(j + 1) % n]; ap = AC.get(j) or KAPI.get(j); par = [(-3.5, -3.5, h0, h1)] if not ap else ([(-3.5, -3.5, ap[0], ap[0])] if ap[0] > -3 else []) + [(ap[1], ap[2], h0, h1)]
            for a0, a1, t0, t1 in par:
                ks = [k for k in zk if min(a0, a1) + .8 < k < min(t0, t1) - .8]; E0, E1 = [a0] + ks + [t0], [a1] + ks + [t1]
                for i in range(len(E0) - 1): q4(p(f0, E0[i], 0), p(f1, E1[i], 0), p(f1, E1[i + 1], 0), p(f0, E0[i + 1], 0)); (q4(p(f1, E1[i], 1), p(f0, E0[i], 1), p(f0, E0[i + 1], 1), p(f1, E1[i + 1], 1)) if E1[i + 1] > -1 else None)
                q4(p(f0, t0, 0), p(f1, t1, 0), p(f1, t1, 1), p(f0, t0, 1)) if (t0, t1) == (h0, h1) else q4(p(f0, t0, 0), p(f1, t1, 0), p(f1, t1, 1), p(f0, t0, 1))
                if a0 > -3.4: q4(p(f0, a0, 1), p(f1, a1, 1), p(f1, a1, 0), p(f0, a0, 0))
            if ap: # açıklığın yan yüzleri: yalnız dış kenarlarda
                K = AC if j in AC else KAPI
                if j - 1 not in K: q4(p(f0, ap[0], 0), p(f0, ap[0], 1), p(f0, ap[1], 1), p(f0, ap[1], 0))
                if j + 1 not in K: q4(p(f1, ap[0], 1), p(f1, ap[0], 0), p(f1, ap[2], 0), p(f1, ap[2], 1))
        return Ag(V, F)
    M.koy(govde(0), 'blok', ISLAK, 0, sert=26); M.koy(govde(1), 'blok', ISLAK, 1, sert=32); FN = lambda f, q: (q * math.cos(FA + f * D2), q * math.sin(FA + f * D2))
    # kuşak taşları, kat izleri
    for z, a0, a1 in ((8.0, -190, -52), (8.0, 70, 171), (15.2, -150, -70), (15.2, 88, 150)):
        n = max(3, int((a1 - a0) / 12)); V = [(*FN(a0 + (a1 - a0) * i / n, q), z + dz) for i in range(n + 1) for q, dz in ((ro(z), -.05), (ro(z) + .28, .12), (ro(z) + .28, .5), (ro(z) - .02, .62))]; M.koy(Ag(V, [(i * 4 + j, (i + 1) * 4 + j, (i + 1) * 4 + j + 1, i * 4 + j + 1) for i in range(n) for j in range(3)]), 'blok', SUS, (0, 1) if z < 10 else 0, sert=30)
    # ahşap kat artıkları: birinci kat arkada yarım, ikinci kat sol boynuzda sahanlık
    def kat(z, a0, a1, ric, lv, sd=0):
        n = int((a1 - a0) / 15); r = np.random.default_rng(sd); R = [(FN(a0 + (a1 - a0) * i / n, ro(z) - KAL + .1), FN(a0 + (a1 - a0) * i / n, ric * r.uniform(.8, 1.25))) for i in range(n + 1)]; V = [(x, y, z + dz) for (o, i_) in R for x, y in (o, i_) for dz in (0, -.32)]; F = []
        for i in range(n): b = i * 4; F += [(b, b + 4, b + 6, b + 2), (b + 1, b + 3, b + 7, b + 5), (b + 2, b + 6, b + 7, b + 3)]
        return Ag(V, F + [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)])
    for z, a0, a1, ric, sd in ((8.4, 95, 265, 1.1, 1), (15.6, -148, -84, 2.4, 2)):
        M.koy(kat(z, a0, a1, ric, 0, sd), 'tahta', ODUN, (0, 1), sert=20)
        for a in np.arange(a0 + 12, a1 - 5, 34 if z < 10 else 28): p0, p1 = FN(a, ro(z) - KAL + .3), FN(a, ric + .2); d = np.array(p1) - p0; M.koy(kay(don(kutu(float(np.hypot(*d)) / 2, 0, z - .72, z - .32, float(np.hypot(*d)) + .9, .34, alt=True), math.degrees(math.atan2(d[1], d[0]))), *p0), 'kiris', ODUN2, 0)
    # dıştan dolanan merdiven: kapı yanından sağdan arkaya, oradan sol boynuza
    N = 33; S0, S1 = 62, 250; ST = lambda i: S0 + (S1 - S0) * i / (N - 1); eksik = {13, 14, 24}
    for i in range(N):
        a = ST(i); z = .35 + i * .5; rr = ro(z); x, y = FN(a, rr + .75)
        c.carp_kutu(x, y, 1.9, .95, z - .5, z, math.degrees(FA) + a) if i not in eksik else None
        if i not in eksik: M.koy(kay(don(direk(2.0, .86, [(z - .42, -.05), (z - .3, 0), (z, 0)], 0, True), math.degrees(FA) + a), x, y), 'blok', ISLAK2, 0, sert=0); (M.koy(kay(don(kutu(-.45, 0, z - 1.0, z - .42, .9, .5, alt=True), math.degrees(FA) + a), x, y), 'blok', ISLAK2, 0, sert=0) if i % 2 == 0 else None)
    for u0, u1 in ((0, 12), (15, 23), (25, 32)): # uzaktan: tek şerit
        V, F = [], []; k = 5
        for i in range(k + 1): a = ST(u0 + (u1 - u0) * i / k); z = .35 + (u0 + (u1 - u0) * i / k) * .5; V += [(*FN(a, ro(z) - .1), z), (*FN(a, ro(z) + 1.7), z), (*FN(a, ro(z) + 1.7), z - .5), (*FN(a, ro(z) - .1), z - .6)]
        M.koy(Ag(V, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(k) for j in range(3)]), 'blok', ISLAK2, 1, sert=20)
    # aynalı fener: sol boynuzun üstünde demir askı, yuvarlak ayna, konik başlık
    LF = -112; lx, ly = FN(LF, 4.4); LZ = 24.4; yon = math.degrees(math.atan2(-1, 0)) # ayna güneye bakar
    M.koy(topla(*[boruu([(lx + math.cos(a) * 1.15, ly + math.sin(a) * 1.15, LZ - 1.5), (lx + math.cos(a) * 1.15, ly + math.sin(a) * 1.15, LZ + 2.1)], .075, 4) for a in np.arange(4) / 4 * 2 * PI + PI / 4]), 'demir', (1.1, 1, 1), 0); M.koy(torna([(1.5, LZ - 1.0), (1.55, LZ - .7), (1.2, LZ - .6)], 8, lx, ly, ust=True, uv=False), 'demir', (1.1, 1, 1), (0, 1), sert=30)
    M.koy(torna([(.55, LZ - .5), (.92, LZ + .35), (.92, LZ + 1.15), (.5, LZ + 1.9)], 8, lx, ly, uv=False), 'cam', 1, (0, 1), 1.0, 40); M.koy(torna([(1.65, LZ + 2.0), (1.5, LZ + 2.25), (.5, LZ + 3.2), (.06, LZ + 4.4)], 8, lx, ly, 0, True, uv=False), 'demir', (1.2, 1.1, 1.1), (0, 1), sert=30)
    M.koy(kay(don(loft([np.stack([r * np.cos(a), np.full(10, y), r * np.sin(a)], 1) for r, y in ((1.02, .1), (1.12, -.05), (1.0, -.12), (.86, .02))] if False else [np.stack([r * np.cos(-a), np.full(10, y), r * np.sin(-a)], 1) for r, y in ((1.14, .12), (1.14, -.1), (.98, -.14), (.90, -.02))]), 0), lx, ly - 1.02, LZ + .75), 'altin', (1.2, 1.1, .95), 0, sert=30) if (a := np.arange(10) / 10 * 2 * PI) is not None else None
    # duvar artığı: kulenin batısında, 5 m açıkta; duvar tekmesi için
    ust = [(0, 2.6), (1.2, 3.6), (2.2, 5.6), (3.4, 6.8), (5.4, 7.4), (7.2, 7.0), (8.4, 5.2), (9.2, 5.5), (10.4, 3.2), (11.4, 1.4)]
    for lv, n in ((0, 8), (1, 4)): m = duvar(11.4, 0, 1.1, [(5.3, 1.05, 2.2, 3.9, 1.6, n)], ust, alt=-5.2, bz=2.8 if lv == 0 else 20, bx=2.6 if lv == 0 else 4); M.koy(kay(don(egrit(m, .10, 2.0, 4) if lv == 0 else m, 92), -10.1, -6.2), 'blok', ISLAK2, lv, sert=30)
    M.koy(kay(don(soge(5.3, 1.05, 2.2, 3.9, 1.6, 6, .34, .16, 0, True, True), 92), -10.1, -6.2), 'blok', SUS, 0); c.carp_kutu(-10.75, -1.6, 5.6, 1.2, -5, 6.9, 92); c.carp_kutu(-10.55, -4.6, 3.6, 1.2, -5, 3.4, 92); c.carp_kutu(-10.95, 3.0, 4.0, 1.2, -5, 4.2, 92)
    r = np.random.default_rng(9)
    for i in range(13): # dökülmüş bloklar
        f = [-6, 12, 30, -24, 46, 4, 20, 70, -40, 178, 100, -70, 140][i]; q = [7.4, 8.8, 7.0, 8.4, 9.0, 10.4, 6.6, 8.6, 8.6, 8.2, 9.2, 7.8, 9.4][i]; x, y = FN(f, q); k = r.uniform(.7, 1.35) * (1 if i < 9 else .8); z = yer(x, y); M.koy(egrit(kay(bok(don(kutu(0, 0, -.5 * k, .55 * k, 1.35 * k, .95 * k, alt=False, tpah=.08), r.uniform(0, 180)), lambda V: V + np.stack([0 * V[:, 0], 0 * V[:, 0], V[:, 0] * r.uniform(-.35, .35)], 1)), x, y, z), .06, .8, i), 'blok', ISLAK2, 0 if i > 6 else (0, 1), sert=25)
    for f0 in range(0, 360, 30): # duvar çarpışması
        h = min(H(f0 - 12), H(f0), H(f0 + 12)) if f0 else 2.4; x, y = FN(f0, ro(3) - KAL / 2); w = 2 * ro(3) * math.sin(15 * D2) + .25
        if f0 == 60: c.carp_kutu(x, y, KAL, w, 3.2, h, math.degrees(FA) + f0) # kapı boşluğu
        else: c.carp_kutu(x, y, KAL + .1, w, -4, h, math.degrees(FA) + f0)
    c.carp_kutu(*FN(180, 2.2), 3.4, 6.6, 8.05, 8.4, math.degrees(FA) + 180); c.carp_kutu(*FN(-116, 3.4), 1.7, 3.6, 15.2, 15.6, math.degrees(FA) - 116); c.carp_silindir(lx, ly, 1.6, LZ - 1.0, LZ - .6); c.carp_silindir(lx, ly, .8, LZ + 2, LZ + 3.0)
    def boya(PP, NN): n = np.array([noise.noise(Vector(p) / 2.7) for p in PP]); t = np.clip(1 - (PP[:, 2] + 1) / 6, 0, 1); y = np.clip(t * .8 + n * .5, 0, 1)[:, None]; return (np.ones(3) * (1 - y) + np.array([.62, .74, .60]) * y) * (1 + .12 * n[:, None])
    print('ucgen', M.ucgen(0), M.ucgen(1)); BK = [(12, -30, 0), (-20, -20, 3), (20, 20, 8), (0, 0, 4), (1, -2, 12), (-14, 0, 3), (0, -9, 3)]; [denetle(M, l, BK) for l in (0, 1)]; M.yaz(((0,), (1,)), ao=AOq, uzak=7, zemin=yer, ao_taban=.34, boya=boya); print('fener', round(lx + TX, 2), LZ + .8 + TY, round(-ly + TZ, 2), 'boynuz', [round(v, 1) for v in FN(-106, 4.6)])
if 'iskele' in SEC:
    M = Model('iskele'); r = np.random.default_rng(5); LB, EN = 6.3, 5.0; c = M.carp  # yerel: y boyunca 6,3 m, üstü z=0
    n = 11; w = LB / n
    for i in range(n):
        e = EN + r.uniform(-.45, .35); x = r.uniform(-.12, .12); y = -LB / 2 + (i + .5) * w; h = r.uniform(-.03, .02)
        if i == 7: M.koy(tahtauv(kay(don(kutu(0, 0, -.10, 0, 3.1, w * .9, alt=True), r.uniform(-1, 1)), -.95, y, h), 0, i), 'tahta', ODUN2, 0, sert=0); continue
        m = don(don(kutu(0, 0, -.11, 0, w * .92, e, alt=True), r.uniform(-1.2, 1.2)), 90); M.koy(tahtauv(kay(m, x, y, h), 0, i), 'tahta', (ODUN, ODUN2, (1.14, 1.10, 1.06))[i % 3], 0, sert=0)
    M.koy(topla(*[tahtauv(kutu(0, -LB / 2 + (i + .5) * LB / 4, -.12, 0, EN, LB / 4), 0, i, 1) for i in range(4)]), 'tahta', ODUN, 1, sert=0)
    for x in (-1.9, 1.9): M.koy(tahtauv(kutu(x, 0, -.42, -.11, .30, LB + .02, alt=True), 1), 'tahta', ODUN2, 0, sert=0)
    M.koy(kutu(0, 0, -.44, -.12, EN - .3, LB, ust=False), 'tahta', (.7, .66, .66), 1, sert=0)
    for x, y, h in ((-2.35, -2.1, .55), (2.35, -2.1, .35), (-2.35, 2.1, .30), (2.35, 2.1, 2.3)):
        dx = r.uniform(-.10, .10); M.koy(torna([(.23, -5.2), (.21, -.2), (.19, h - .05), (.10, h + .06)], 6, x, y, bel=lambda z: (dx * z / 5, 0), uv=False), 'kabuk', (1.27, 1.22, 1.18), 0, sert=40); M.koy(torna([(.24, -4.6), (.20, h)], 4, x, y, uv=False), 'kabuk', (1.27, 1.22, 1.18), 1, sert=20); (c.carp_silindir(x, y, .24, -4, h, ince=True) if h > 1 else None)
        if h < 1: M.koy(torna([(.25, -.30), (.29, -.18), (.25, -.05)], 6, x, y, uv=False), 'saz', (.9, .85, .8), 0, sert=None)
    for y in (-2.1, 2.1): M.koy(tahtauv(kutu(0, y, -.72, -.42, 4.9, .26, alt=True), 0, 3), 'tahta', ODUN2, 0, sert=0)
    M.koy(boruu([(2.35, 2.1, 2.05), (2.2, 1.75, 2.18), (2.05, 1.35, 2.12)], .06, 4), 'demir', 1, 0); X, Y, Z = 2.05, 1.35, 1.95 # askıda fener
    for lv in (0, 1): M.koy(torna([(.12, Z - .62), (.20, Z - .42), (.15, Z - .1)], 5 if lv == 0 else 4, X, Y, uv=False), 'cam', 1, lv, 1.0, 20)
    M.koy(torna([(.24, Z - .14), (.04, Z + .16)], 5, X, Y, 0, True, uv=False), 'demir', 1, 0)
    V = []; k = 7 # iki kazık arası halat
    M.koy(boruu([(-2.42, -2.1 + 4.2 * i / k, .32 - .42 * math.sin(PI * i / k)) for i in range(k + 1)], .045, 3), 'saz', (1, .95, .9), 0, sert=None)
    c.carp_kutu(0, 0, EN, LB + .1, -.45, 0); print('ucgen', M.ucgen(0), M.ucgen(1)); [denetle(M, l, [(5, -5, 3), (-5, 6, 2), (6, 0, -2), (-6, -5, -3)]) for l in (0, 1)]; M.yaz(((0,), (1,)), ao=AOq, uzak=3, zemin=None, ao_taban=.4)
if 'kayik' in SEC:
    M = Model('kayik'); L, B, HB = 4.6, 1.55, .72; n = 9; c = M.carp # yerel: burun +y; su yüzü z=0
    def tekne(ic, n=9, k=5):
        V = []; 
        for i in range(n):
            t = i / (n - 1) * 2 - 1; g = (1 - abs(t) ** 2.4) ** .8; b = B / 2 * max(.05, g) * (1 - .06 * ic); s = HB * (1 + .55 * abs(t) ** 3); y = t * L / 2 * (1 - .02 * ic)
            for j in range(k): a = (j / (k - 1) - .5) * PI * .94; V.append((b * math.sin(a) * 1.02, y, (.06 * ic) + s * (1 - math.cos(a) ** .8) * (1 if abs(a) > .01 else 0) + .30 * abs(t) ** 4))
        return V, n, k
    def cevir_(m): # yan yatık ve kıçı batık
        A, Bb = math.radians(15), math.radians(-9); V = m.V.copy(); x, z = V[:, 0] * math.cos(A) - V[:, 2] * math.sin(A), V[:, 0] * math.sin(A) + V[:, 2] * math.cos(A); y, z = V[:, 1] * math.cos(Bb) - z * math.sin(Bb), V[:, 1] * math.sin(Bb) + z * math.cos(Bb); return Ag(np.stack([x, y, z - .34], 1), m.F, m.U)
    for lv in (0, 1):
        for ic in (0, 1):
            V, n_, k = tekne(ic, *((9, 6) if lv == 0 else (5, 4))); F = [(i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j) for i in range(n_ - 1) for j in range(k - 1)]; m = Ag(V, F if ic else [f[::-1] for f in F]); M.koy(cevir_(m), 'tahta', (ODUN if ic == 0 else ODUN2), lv, sert=50)
        V0, n_, k = tekne(0, *((9, 6) if lv == 0 else (5, 4))); V1, _, _ = tekne(1, *((9, 6) if lv == 0 else (5, 4)))
        for j, s in ((0, 0), (k - 1, 1)):
            V = [v for i in range(n_) for v in (V0[i * k + j], V1[i * k + j])]; V = [(x, y, z + .03) for x, y, z in V]; F = [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(n_ - 1)]; M.koy(cevir_(yukari(Ag(V, F))), 'tahta', (1.27, 1.25, 1.22), lv, sert=0)
    M.koy(cevir_(topla(tahtauv(kutu(0, .75, .36, .44, 1.36, .30, alt=True), 0, 1), tahtauv(kutu(0, -.85, .36, .44, 1.32, .30, alt=True), 0, 2))), 'tahta', ODUN, 0, sert=0); M.koy(cevir_(boruu([(.35, -1.9, .72), (.75, .4, .74), (1.05, 2.3, .70)], .04, 4)), 'tahta', ODUN, 0, sert=None); M.koy(cevir_(kay(kutu(0, 0, -.02, .02, .20, .62, alt=True), 1.08, 2.5, .69)), 'tahta', ODUN, 0, sert=0)
    c.carp_kutu(0, 0, 1.3, 4.0, -1, .30); print('ucgen', M.ucgen(0), M.ucgen(1)); [denetle(M, l, [(3, -3, 3), (-3, 3, 2), (0, 0, 5)]) for l in (0, 1)]; M.yaz(((0,), (1,)), ao=AOq, uzak=2, zemin=None, ao_taban=.4)
oyuna(*SEC)
