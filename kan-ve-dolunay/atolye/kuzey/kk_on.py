# ---- ön cephe: kapı burcu, kapı kulesi, teras ----
BX, BZ, BU = 2.8, -330.4, -5.0  # kapı önü burcu, döşemesi y 51
def burc():
    X, Y = W(BX, BZ); f = (math.degrees(KA) + 180) / 45 - .5; c8 = 1 / math.cos(PI / 8); zb = -50
    pr = {0: [(12.2, zb), (11.0, -34), (9.7, -20), (9.5, -19), (9.0, -18.8), (8.6, -9.6), (8.3, -8.2), (8.9, -6.6), (8.9, -5.15), (8.6, BU)], 1: [(12.2, zb), (9.6, -20), (8.4, -8), (8.8, -6.4), (8.7, BU)], 2: [(12, zb), (9.4, -20), (8.6, BU)]}
    for lv in R3: M.koy(torna([(r * c8, z) for r, z in pr[lv]], 8, X, Y, f, ust=lv > 0), 'blok', DUV, lv, sert=20)
    a = (np.arange(8) + f) / 8 * 2 * PI; R = lambda r, z: np.stack([X + r * c8 * np.cos(a), Y + r * c8 * np.sin(a), np.full(8, z)], 1); M.koy(loft([R(8.6, BU), R(5, BU + .02), R(.05, BU + .02)]), 'kaldirim', (1.1, 1.05, 1.08), 0)
    for i in range(8): # korkuluk: köprü ağzı ve kapı yanı boş
        b = (i + .5 + f) * 45; q = (b - math.degrees(KA) - 180) % 360
        if q < 5 or q > 355 or 130 < q < 230: continue
        d = math.radians(b); w = 2 * 8.35 * math.tan(PI / 8); m = topla(kutu(0, 0, BU - .1, BU + .95, w - .5, .5), direk(.9, .9, [(BU - .2, 0), (BU + 1.25, .06), (BU + 1.6, -.3)], 0, x=w / 2, y=0)); M.koy(kay(don(m, b + 90), X + 8.3 * math.cos(d), Y + 8.3 * math.sin(d), 0), 'blok', SUS, 0); M.carp.carp_kutu(X + 8.3 * math.cos(d), Y + 8.3 * math.sin(d), w, .5, BU - 1, BU + .95, b + 90)
        for z, ww in ((-15.5, 1.3), (-27, 1.2)): (pencere(X + 9.0 * math.cos(d), Y + 9.0 * math.sin(d), z, b + 90, ww, 3.6, 0, isik=1) if z > -20 else None)
        M.koy(kay(don(profil([(0, -46), (0, -9), (-.5, -10.5), (-1.3, -19), (-3.6, -46)], 1.5), b + 90 + 22.5), X + 9.0 * c8 * math.cos(d + PI / 8), Y + 9.0 * c8 * math.sin(d + PI / 8), 0), 'blok', DUV2, (0, 1), sert=30)
    M.carp.carp_silindir(X, Y, 8.7, -50, BU)
burc(); SAY('burc')
GZ = -336.0   # kapı kemeri: iki kulenin arasında yüksek, açık bir kemer; altından eğik yol avluya çıkar. Terastan bakınca vadiyi çerçeveler
KEM = (5.4, 4.5, .8, 5.6)  # duvarın yarı eni, açıklığın yarısı, omuz, yükseliş
def kapi():
    e, a, om, yu = KEM; T = 1.9; ust = [(0, 7.4), (1.6, 7.6), (1.62, 8.4), (3.2, 8.7), (3.22, 9.5), (e, 10.2), (2 * e - 3.22, 9.5), (2 * e - 3.2, 8.7), (2 * e - 1.62, 8.4), (2 * e - 1.6, 7.6), (2 * e, 7.4)]
    M.koy(P(duvar(2 * e, 0, T, [(e, a, -60, om, yu, 12)], ust, alt=-9, bz=3.2, bx=3), -e, GZ + T / 2), 'blok', DUV, 0, sert=30); M.koy(P(duvar(2 * e, 0, T, [(e, a, -60, om, yu, 6)], [(0, 7.4), (e, 10.2), (2 * e, 7.4)], alt=-9, bz=9, bx=9), -e, GZ + T / 2), 'blok', DUV, 1, sert=30); M.koy(P(duvar(2 * e, 0, T, [(e, a, -60, om, yu, 4)], [(0, 7.4), (e, 10.2), (2 * e, 7.4)], alt=-9, bz=30, bx=30), -e, GZ + T / 2), 'blok', DUV, 2, sert=30)
    for yn, z in ((0, GZ + T / 2), (180, GZ - T / 2)):
        M.koy(P(soge2(0, a, BU, om, yu, 12, [(0, 0), (0, .5), (.5, .5), (.56, .26), (1.06, .26), (1.1, 0)]), 0, z, yn), 'blok', SUS, 0, sert=30)
        M.koy(P(soge(0, a, BU, om, yu, 6, .8, .3, 0, True, False), 0, z, yn), 'blok', SUS, 1)
    for i in range(7): # yedi çentik: alınan taş sayısını gösterir (ışığını oyun yakar)
        t = PI * (.12 + .76 * i / 6); X_, Z_ = kemer(a + .82, yu + .82, 24); j = int(round(24 * i / 6 * .86 + 24 * .07)); x, zz = float(X_[j]), om + float(Z_[j]); M.centik.append((round(x, 2), round(56 + zz, 2), GZ + T / 2 + .55)); g7 = lambda k, y0, y1, ic: P(kay(Ag([(0, y1, .62 * k), (-.42 * k, y1, 0), (0, y1, -.62 * k), (.42 * k, y1, 0), (0, y0, 0)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]), x, 0, zz), 0, GZ + T / 2); M.koy(g7(1.35, -.34, -.24, 0), 'altin', (1.2, 1.05, .85), 0, sert=0); M.koy(g7(.86, -.62, -.27, 0), 'cam', 1, 0, .22, 0)
    # kemerden sarkan büyük fener
    X, Y = W(0, GZ); M.koy(boruu([(X, Y, om + yu), (X, Y, 4.5)], .05, 4), 'demir', .8, 0); M.koy(torna([(.42, 2.6), (.72, 4.1)], 6, X, Y, uv=False), 'cam', 1, (0, 1), 1.0, 20); M.koy(torna([(.92, 4.05), (.80, 4.3), (.25, 4.9), (.05, 5.2)], 6, X, Y, 0, True, uv=False), 'demir', (.9, .8, .8), (0, 1), sert=20); M.koy(torna([(.05, 1.9), (.5, 2.6)], 6, X, Y, uv=False), 'demir', (.9, .8, .8), 0, sert=20)
    for s in (-1, 1): # kapı kuleleri
        X, Y = W(s * 7.5, GZ)
        for lv in R3: sg = {0: 10, 1: 7, 2: 7}[lv]; M.koy(torna({0: [(3.7, -26), (3.1, -7), (2.65, -5.4), (2.6, 1.6), (2.85, 2.0), (2.6, 2.6), (2.5, 9.4), (3.15, 11.0), (3.15, 13.2)], 1: [(3.7, -26), (2.65, -5), (2.5, 9.4), (3.15, 11), (3.15, 13.2)], 2: [(3.3, -22), (2.5, 9.4), (3.1, 13.2)]}[lv], sg, X, Y, .5), 'blok', DUV, lv, sert=45); kulah(X, Y, 13.2, 3.1, 12, sg, lv, eg=(s * .3, 0))
        for z, y in ((5.0, 0), (5.0, 180), (-2.4, 0), (4.2, s * 90)): b_ = math.radians(y - 90); pencere(X + 2.5 * math.cos(b_), Y + 2.5 * math.sin(b_), z, y, .85, 2.6, 0); pencere(X + 2.6 * math.cos(b_), Y + 2.6 * math.sin(b_), z, y, 1.0, 2.6, 1)
        for z in (5.0, -2.4): pencere(X, Y - 2.75, z, 0, 1.0, 2.6, 2)
        for i in range(5): q = 2 * PI * (i + .5) / 5; M.koy(kay(don(cam(.85, .9, .6, 2, -.03), 90 + math.degrees(q)), X + 3.02 * math.cos(q), Y + 3.02 * math.sin(q), 11.4), 'cam', 1, 0, 1.0, 0)
        M.carp.carp_silindir(X, Y, 2.75, -26, 13.3); M.carp.carp_silindir(X, Y, 1.9, 13, 17.5); M.carp.carp_silindir(X, Y, .8, 13, 21.5)
        # yan blok: terasın uzantısı, eğik yolun duvarı
        x0, x1 = (4.4, 9.6) if s > 0 else (-9.6, -4.4); zf, zb = GZ - .8, -353.0; u = .25; xm = (x0 + x1) / 2
        V = [(*W(x, z), u) for z in (zf, -341, -345.8) for x in (x0, xm, x1)]; M.koy(Ag(V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(2) for j in range(2)]), 'kaldirim', (1.05, 1.0, 1.05), (0, 1))
        ic, dis_ = (x0, x1) if s > 0 else (x1, x0)
        M.koy(P(duvar(zf - zb, u, .3, alt=-5.6, bz=2.6, bx=3.4, arka=False, tepe=False, uc=(False, False)), ic, zb if s > 0 else zf, -90 if s > 0 else 90), 'blok', DUV, (0, 1)); M.koy(P(duvar(9.4, u, .3, alt=-16, bz=4, bx=4, arka=False, tepe=False, uc=(False, False)), dis_, zf if s > 0 else -346.2, 90 if s > 0 else -90), 'blok', DUV, (0, 1)); M.koy(P(direk(5.2, 9.4, [(-16, 0), (u, 0)], 0, False, True), xm, (zf - 346.2) / 2), 'blok', DUV, 2)
        M.koy(P(kutu(0, 0, u - .02, u + .34, 16, .55), s * 4.68, -345, 90), 'blok', SUS, 0); M.koy(P(kutu(0, 0, u, u + 1.0, 9.0, .5), dis_ - s * .28, -341.4, 90), 'blok', SUS, (0, 1)); M.carp.carp_kutu(*W(dis_ - s * .28, -341.4), .5, 9.0, u - 1, u + 1.0)
        M.carp.carp_kutu(*W(xm, (zf - 346.2) / 2), 5.2, 9.4, -20, u); M.carp.carp_kutu(*W(s * (e + .2), GZ), 1.9, T, -9, 7.4)
        M.koy(P(duvar(5.2, u, .3, alt=-16, bz=4, bx=4, arka=False, tepe=False, uc=(False, False)), x0, zf, 0), 'blok', DUV, (0, 1))
        for z in (-339.5, -347.5): M.koy(P(soge(0, .55, -3.4 if z > -343 else -1.3, -2.2 if z > -343 else -.7, .7, 4, .2, .14, 0, True, True), ic, z, -90 if s > 0 else 90), 'blok', SUS, 0); M.koy(P(cam(1.1, 1.2 if z > -343 else .6, .7, 3, -.05, -3.4 if z > -343 else -1.3), ic, z, -90 if s > 0 else 90), 'cam', 1, 0, 1.0, 0)
    c = M.carp; c.carp_kutu(*W(0, GZ), 5.0, T, om + yu, 9.6); [c.carp_kutu(*W(s * 3.6, GZ), 2.2, T, om + yu * .62, 8.7) for s in (-1, 1)]; c.carp_rampa(*W(0, -344.6), 8.8, 15.8, -28, BU, .25, ince=True)
    n = 7; V = []
    for i in range(n + 1): z = -336.6 - 15.9 * i / n; h = BU + 5.25 * i / n; V += [(*W(-4.42, z), h), (*W(0, z), h + .05), (*W(4.42, z), h)]
    M.koy(Ag(V, [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(n) for j in range(2)]), 'kaldirim', (1.1, 1.04, 1.08), (0, 1)); M.koy(P(kutu(0, 0, BU - .4, BU + .015, 9.2, 2.2), 0, GZ), 'blok', DUV2, 0)
M.centik = []; kapi(); SAY('kapi')
def kanatlar():
    """kapının iki yanında çapraz kanat duvarı: birlikleri açıklığa yöneltir, üstünde fener"""
    for (xa, za), (xb, zb), bas in (((4.75, -335.6), (9.3, -330.2), 1), ((-5.6, -331.6), (-4.75, -335.6), 0)):
        p, q = np.array(W(xa, za)), np.array(W(xb, zb)); p, q = (q, p) if bas else (q, p); d = q - p; L = float(np.hypot(*d)); a = math.degrees(math.atan2(d[1], d[0])); g = lambda m: kay(don(m, a), *p)
        M.koy(g(direk(L, .9, [(BU - .3, .12), (BU + .5, .12), (BU + .7, 0), (BU + 2.5, 0), (BU + 2.7, .14), (BU + 3.0, .14)], 0, False, True, L / 2)), 'blok', DUV, 0, sert=20); M.koy(g(kutu(L / 2, 0, BU, BU + 3.0, L, .9)), 'blok', DUV, 1); c = (p + q) / 2; M.carp.carp_kutu(*c, L + .3, 1.0, BU - 1, BU + 3.0, a)
        if bas:
            for lv in (0, 1):
                for m, kat, renk, i in fener(0, 0, 0, 2.9, lv): M.koy(kay(don(m, a), *p, BU + 2.9), kat, renk, lv, i, 30)
kanatlar(); SAY('kanatlar')
def teras():
    zt, u = -346.0, .25
    for x0, x1, kir in ((-22.5, -9.4, True), (9.4, 20.5, False)):
        L = x1 - x0; n = 3; ad = L / n; g = lambda m, h=0: P(m, x0, zt, 0, h)
        M.koy(g(duvar(L, u - .05, 1.0, [((i + .5) * ad, 1.6, -7.6, -4.4, 2.6, 6) for i in range(n)], alt=-17, bz=3.4, bx=3.4, arka=False, tepe=False, uc=(False, False))), 'blok', DUV, 0); M.koy(g(kay(duvar(L, u - .2, .3, alt=-9, bz=4, bx=5, arka=False, tepe=False, uc=(False, False)), 0, .95)), 'blok', DUV2, 0); M.koy(g(duvar(L, u, 1.0, alt=-17, bz=20, bx=20, arka=False, tepe=False, uc=(False, False))), 'blok', DUV, (1, 2))
        for i in range(n):
            pencere(*W(x0 + (i + .5) * ad, zt - .93), -6.2, 0, 1.1, 3.0, 0, False); (pencere(*W(x0 + (i + .5) * ad, zt + .1), -6.4, 0, 1.4, 3.4, 1), pencere(*W(x0 + (i + .5) * ad, zt + .2), -6.0, 0, 1.2, 3, 2) if i == 1 else None)
        for i in range(n + 1): M.koy(g(profil([(0, -17), (0, -.2), (-.5, -.9), (-.7, -5), (-1.5, -6.6), (-1.9, -17)], 1.15, max(.6, min(L - .6, i * ad)))), 'blok', DUV2, (0, 1), sert=30)
        M.koy(g(kutu(L / 2, .1, u - .75, u + .02, L, 1.0, alt=True)), 'blok', SUS, 0)
        # döşeme: kıyıdan avlunun toprağına
        nx, nz = int(L / 3.2), 4; xa, xb = (x0, -4.4) if kir else (4.4, x1); nx += 2; X = np.linspace(xa, xb, nx + 1); Z = np.linspace(zt - .2, -361, nz + 1); V = [(*W(x, z), u + .03 * math.sin(x * 3 + z)) for z in Z for x in X]; M.koy(Ag(V, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)]), 'kaldirim', (1.05, 1.0, 1.05), (0, 1)); M.carp.carp_kutu(*W((xa + xb) / 2, (zt - 361) / 2), xb - xa, 361 + zt, -16, u)
        par = [(0, L)] if not kir else [(0, 3.9), (L - 1.6, L)]  # gedik x -18,6 .. -11
        for a, b in par:
            M.koy(g(kutu((a + b) / 2, .35, u, u + 1.0, b - a, .5, bol=0)), 'blok', SUS, 0); M.koy(g(kutu((a + b) / 2, .35, u, u + 1.0, b - a, .5)), 'blok', SUS, 1); M.carp.carp_kutu(*W(x0 + (a + b) / 2, zt - .35), b - a, .5, u - 1, u + 1.0)
            k = max(1, int((b - a) / 3.4))
            for i in range(k + 1): M.koy(g(direk(.8, .8, [(u - .1, 0), (u + 1.25, .08), (u + 2.0, -.3)], 0, x=a + (b - a) * i / k, y=.35)), 'blok', DUV2, 0)
        if kir: # yıkık korkuluk: sarkan levhalar, devrik parçalar
            r = np.random.default_rng(4)
            for i in range(6): x = 4.4 + i * 1.3; M.koy(g(egrit(kay(don(kutu(0, 0, -.3, .06, 1.2, r.uniform(1.2, 2.2), alt=True), r.uniform(-9, 9)), x, r.uniform(-.55, .1), u - .02 * i % .1), .06, .8, i)), 'kaldirim', (1.12, 1.06, 1.1), 0)
            for x, w_, h, a_ in ((4.35, .8, .62, 14), (5.0, .55, .34, 50), (5.7, .45, .2, 20), (9.9, .5, .24, 70), (10.7, .7, .42, -12), (11.3, .5, .66, 8)): M.koy(g(egrit(kay(don(kutu(0, 0, 0, h, w_, .5, kon=.05), a_), x, .38 + (h < .4) * r.uniform(-.1, .7), u), .06, .7, int(x * 9))), 'blok', DUV if h > .5 else DUV2, 0)
teras(); SAY('teras')
for x, z1 in ((-22.3, -350.6), (20.3, -350.8)): M.koy(P(kutu(0, 0, .25, 1.25, abs(z1 + 346.2), .5), x, (z1 - 346.2) / 2, 90), 'blok', SUS, (0, 1)); M.carp.carp_kutu(*W(x, (z1 - 346.2) / 2), .5, abs(z1 + 346.2), -1, 1.25)
