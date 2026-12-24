# ---- avlu yolu, taht terası, Ay Penceresi, kemerli geçit, kuzey korkuluğu, kayalık ----
TX, TZ, TU = 0.0, -415.0, 1.45                         # taht terası: merkez, döşeme kotu
KOYUM, KAN, ALTIN, ACIKM = (.145, .12, .185), (.60, .085, .12), (1.2, 1.05, .85), (.50, .45, .55)
def yol():
    zs = [-352.5, -358, -363.5, -369, -374.5, -380, -385.5, -391.2]; X = (-4.4, -4.0, 4.0, 4.4); u = .25; V = [(*W(x, z), u) for z in zs for x in X]; n = len(zs)
    M.koy(Ag(V, [(i * 4 + 1, i * 4 + 2, i * 4 + 6, i * 4 + 5) for i in range(n - 1)]), 'kaldirim', (1.18, 1.1, 1.15), (0, 1)); M.koy(Ag(V, [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(n - 1) for j in (0, 2)]), 'mermer', ACIKM, (0, 1))
    for s in (-1, 1): M.koy(P(kutu(0, 0, -.6, u - .005, 39, .1, alt=False), s * 4.42, -372, 90), 'blok', DUV2, 0)
    M.carp.carp_kutu(*W(0, -371.9), 8.8, 38.8, -1, u)
yol(); SAY('yol')
LAMBA = [(-7.6, -361.8), (-11.3, -355.6), (-17.9, -350.6), (-5.8, -354.6), (-10.2, -350.4), (6.3, -358), (6.3, -368), (-6.3, -370), (6.3, -379), (-6.3, -381), (18.5, -371), (18.5, -391.5), (-20.5, -399)]
def lambalar():
    for x, z in LAMBA:
        X, Y = W(x, z)
        for lv in (0, 1):
            for m, kat, renk, i in fener(X, Y, .05, 4.1, lv): M.koy(m, kat, renk, lv, i, 30)
        M.carp.carp_silindir(X, Y, .5, 0, 1.6, ince=True)
lambalar(); SAY('lambalar')
ARD = (.66, .58, .76)                                  # taht döşemesi: koyu arduvaz levha (cilalı mermer ay altında bembeyaz parlıyor)
def taht():
    X, Y = W(TX, TZ); n = 36; a = np.arange(n) / n * 2 * PI; R = lambda r, z, k=1.0: np.stack([X + r * np.cos(a), Y + r * np.sin(a), np.full(n, z)], 1)
    for r, r0, z0, z1 in ((24.2, 23.1, -.5, .55), (23.1, 22.0, .5, 1.0), (22.0, 20.6, .95, TU)):
        M.koy(loft([R(r, z0), R(r, z1 - .06), R(r - .06, z1)]), 'mermer', KOYUM, 0, sert=30); M.koy(loft([R(r - .06, z1), R(r0, z1)]), 'mermer', ACIKM, 0, sert=30); M.carp.carp_silindir(X, Y, r, -1, z1)
    s1 = np.arange(20) / 20 * 2 * PI; Q = lambda r, z: np.stack([X + r * np.cos(s1), Y + r * np.sin(s1), np.full(20, z)], 1); M.koy(loft([Q(24.2, -.5), Q(24.2, .55), Q(22, TU)]), 'mermer', KOYUM, 1); M.koy(loft([Q(22, TU), Q(15, TU), Q(8, TU), Q(.05, TU)]), 'blok', ARD, 1); M.koy(loft([Q(24.4, -.5), Q(22, TU), Q(.05, TU)]), 'mermer', KOYUM, 2)
    # diken rozeti: düzlemde birbirini örtmeyen çokgenler
    z = TU; p = lambda r, t: (X + r * math.cos(t), Y + r * math.sin(t), z); K = 12; d = 2 * PI / K; G = {}
    def yaz(kat, renk, f): G.setdefault((kat, renk), []).append(Ag(f, [tuple(range(len(f)))]))
    A0 = PI / 2 + math.radians(18)
    for i in range(K):
        t = A0 + i * d; h = d / 2; r1, r2, rk, r3 = 2.4, 5.4, 4.0, 9.2                    # iç göbek, yan uç, boyun, diken ucu
        yaz('mermer', KAN, [(X, Y, z), p(r1, t - h), p(r1, t), p(r1, t + h)])
        yaz('altin', ALTIN, [p(r1, t - h), p(rk, t - h * .55), p(r2, t - h), ] if False else [p(r1, t), p(rk, t - h * .55), p(r3, t), p(rk, t + h * .55)])
        yaz('blok', ARD, [p(r1, t), p(r1, t + h), p(r2, t + h), p(rk, t + h * .55)]); yaz('blok', ARD, [p(r1, t - h), p(r1, t), p(rk, t - h * .55), p(r2, t - h)])
        yaz('mermer', KAN, [p(rk, t + h * .55), p(r2, t + h), p(r3, t)]); yaz('mermer', KAN, [p(r2, t - h), p(rk, t - h * .55), p(r3, t)])
        yaz('blok', ARD, [p(r2, t + h), p(9.9, t + h), p(9.9, t), p(r3, t)]); yaz('blok', ARD, [p(9.9, t - h), p(r2, t - h), p(r3, t), p(9.9, t)])
        for ra, rb, kat, rk_ in ((9.9, 10.5, 'altin', ALTIN), (10.5, 15.4, 'blok', ARD), (15.4, 16.0, 'altin', ALTIN), (16.0, 20.6, 'blok', ARD)):
            for k in range(2): yaz(kat, rk_ if rb - ra < 1 or (i + k) % 2 == 0 else (rk_[0] * .80, rk_[1] * .80, rk_[2] * .80), [p(ra, t - h + k * h), p(rb, t - h + k * h), p(rb, t + k * h), p(ra, t + k * h)])
    for (kat, renk), L in G.items(): M.koy(yukari(topla(L)), kat, renk, 0, sert=0)
    # halkanın dış kıyısı 40 köşe, iç desen 24 köşe: aradaki kama halka
    b = A0 - d / 2 + np.arange(24) / 24 * 2 * PI; B24 = np.stack([X + 20.6 * np.cos(b), Y + 20.6 * np.sin(b), np.full(24, z - .015)], 1); M.koy(loft([R(20.7, z - .012), R(20.0, z - .03)]), 'mermer', ACIKM, 0)
taht(); SAY('taht')
PX, PZ, PA, PM = -8.0, -438.0, 18.34, 17.69            # Ay Penceresi: yeri, baktığı yön, orta kotu (kamera 3 m yüksekte, 42 m geride: ay tam içinde)
def ay():
    g = lambda m, h=0: P(m, PX, PZ, PA, h); ri, rd, YK = 5.5, 8.0, 9.3; ca, sa = math.cos(math.radians(PA)), math.sin(math.radians(PA)); w = lambda x, y: (W(PX, PZ)[0] + x * ca - y * sa, W(PX, PZ)[1] + x * sa + y * ca)
    def halka_(pr, n): # pr: (yarıçap, y) kesiti
        a = -np.arange(n) / n * 2 * PI + PI / 2; return loft([np.stack([r * np.cos(a), np.full(n, y), PM + r * np.sin(a)], 1) for r, y in pr])
    M.koy(g(halka_([(ri, 1.0), (ri, -1.0), (ri + .3, -1.35), (rd - .8, -1.35), (rd, -1.0), (rd, 1.0), (ri + .3, 1.3), (ri, 1.0)], 32)), 'blok', DUV, 0, sert=35); M.koy(g(halka_([(ri + .36, -1.42), (ri + .84, -1.42)], 32)), 'altin', ALTIN, 0, sert=20); M.koy(g(halka_([(ri + .98, -1.42), (ri + 1.14, -1.42)], 32)), 'cam', 1, 0, .6, 20); M.koy(g(halka_([(ri + 1.28, -1.42), (ri + 1.62, -1.42)], 32)), 'blok', SUS, 0, sert=20)
    M.koy(g(halka_([(ri, 1.0), (ri, -1.2), (rd, -1.2), (rd, 1.2), (ri, 1.0)], 16)), 'blok', DUV, 1, sert=35); M.koy(g(halka_([(ri + .3, -1.25), (ri + 1.5, -1.25)], 16)), 'blok', SUS, 1, sert=35); M.koy(g(halka_([(rd, -.6), (rd, .6), (ri, .6), (ri, -.6), (rd, -.6)], 14)), 'blok', DUV, 2, sert=35)
    r = np.random.default_rng(12); V, F = [], []; q = lambda rr, tt, y: (rr * math.cos(tt), y, PM + rr * math.sin(tt))
    for t, e, L in ((-2.62, .15, 1.9), (-2.35, .09, 1.0), (-1.95, .17, 2.4), (-1.62, .10, 1.2), (-1.28, .13, 1.8), (-1.02, .07, .8), (-.62, .16, 2.2), (-.33, .08, 1.0), (.22, .12, 1.4), (.52, .06, .7), (1.30, .10, 1.0), (1.95, .07, .6), (2.55, .14, 1.6), (2.86, .08, .9)): # çerçevede kalmış cam kırıkları: altta iri, üstte seyrek
        t += r.uniform(-.03, .03); b = len(V); V += [q(ri + .05, t - e, 0), q(ri + .05, t + e, 0), q(ri - L, t + r.uniform(-.09, .09), 0), q(ri - L * .55, t + e * .9, 0)]; F += [(b, b + 1, b + 3, b + 2), (b + 2, b + 3, b + 1, b)]
    M.koy(g(Ag(V, F)), 'cam', 1, (0, 1), .75, 0)
    # kaide duvarı halkayı çanak gibi taşır; yanlarda payanda kuleleri ve uçan yarım kemerler
    def kaide(n, T, bz=3.2):
        X = np.linspace(-YK, YK, n + 1); ust = [(x + YK, PM - math.sqrt(max(0, (rd - .4) ** 2 - min(abs(x), rd - .4) ** 2)) if abs(x) < 6.4 else 13.6) for x in X]; return g(kay(duvar(2 * YK, 0, T, (), ust, alt=.2, bz=bz, bx=3), -YK, -T / 2))
    M.koy(kaide(14, 3.0), 'blok', DUV, 0, sert=30); M.koy(kaide(8, 3.0, 9), 'blok', DUV, 1); M.koy(g(kutu(0, 0, -1, 11.5, 2 * YK, 2.4)), 'blok', DUV, 2)
    M.koy(g(topla(kutu(0, -1.75, 7.0, 7.6, 16.4, .5, alt=True), kutu(0, -1.7, .3, 1.9, 17, .5))), 'blok', SUS, 0)
    for s in (-1, 1): # kör nişler: tahtın iki yanında
        M.koy(g(soge(s * 5.0, 1.15, 2.0, 4.6, 1.7, 6, .34, .22, -1.5, True, True)), 'blok', SUS, 0); M.koy(g(kay(cam(2.3, 2.6, 1.7, 6, -1.53, 2.0), s * 5.0)), 'demir', .55, 0, sert=0)
        U = s * 10.3; M.koy(g(direk(3.0, 3.4, [(-1, .5), (1.9, .5), (2.2, 0), (9.6, 0), (10.2, .28), (11.0, -.1), (19.4, -.2), (20.0, .2), (20.6, .2)], .35, x=U)), 'blok', DUV2, 0, sert=30); M.koy(g(direk(3.0, 3.4, [(-1, .4), (11, 0), (20.6, 0)], 0, x=U)), 'blok', DUV2, 1); M.koy(g(direk(3.0, 3.4, [(-1, .2), (20.6, 0)], 0, x=U)), 'blok', DUV2, 2)
        for lv in R3: M.koy(g(torna([(2.0, 20.6), (1.2, 22.8), (.05, 28.5)] if lv < 2 else [(2.0, 20.6), (.05, 28.5)], 4, U, 0, .5, uv=False)), 'padavra', CATI, lv)
        M.koy(g(torna([(.1, 28.2), (.24, 28.7), (.05, 29.2), (.01, 30.8)], 4, U, 0, 0, uv=False)), 'altin', ALTIN, 0)
        M.koy(g(direk(2.2, 2.6, [(-1, .4), (1.9, .4), (2.2, 0), (9.2, 0), (10.1, .2)], .3, x=s * 15.6)), 'blok', DUV2, 0); M.koy(g(direk(2.2, 2.6, [(-1, .4), (10.1, .1)], 0, x=s * 15.6)), 'blok', DUV2, (1, 2)); M.koy(g(torna([(1.5, 10.1), (.05, 14.2)], 4, s * 15.6, 0, .5, uv=False)), 'padavra', CATI, R3)
        t = np.linspace(0, 1, 7); A = [(s * (15.0 - 3.6 * a), 7.4 + 7.2 * math.sin(a * PI / 2)) for a in t]; B = [(x, z + 1.0 + .5 * k) for (x, z), k in zip(A, t)]; V = [(x, y, z) for y in (-.45, .45) for x, z in A + B[::-1]]; c = 14; f = tuple(range(c)); Q = Ag(V, [f if s < 0 else f[::-1], tuple(i + c for i in (f[::-1] if s < 0 else f))] + [((i, (i + 1) % c, (i + 1) % c + c, i + c) if s > 0 else ((i + 1) % c, i, i + c, (i + 1) % c + c)) for i in range(c)]); M.koy(g(Q), 'blok', SUS, 0, sert=30); M.koy(g(Q), 'blok', DUV, 1, sert=30)
        pencere(*w(U, -1.52), 13.0, PA, 1.0, 3.8, 0); pencere(*w(U, -1.72), 13.0, PA, 1.2, 3.8, 1); pencere(*w(U, -1.8), 13.0, PA, 1.2, 3.8, 2)
    # taht: üç basamak, yüksek sırt, diken boynuzlar
    u = TU
    for k in range(3): M.koy(g(kutu(0, -3.6 + k * .28, u - .3, u + .28 * (k + 1), 6.6 - k * 1.1, 4.4 - k * .9, tpah=.05)), 'mermer', (KOYUM, ACIKM)[k % 2], 0)
    h = u + .84; M.koy(g(topla(kutu(0, -3.1, h, h + .95, 2.3, 1.7, tpah=.06), kutu(-1.05, -3.2, h + .9, h + 1.7, .42, 1.6, tpah=.08), kutu(1.05, -3.2, h + .9, h + 1.7, .42, 1.6, tpah=.08))), 'mermer', KOYUM, 0); sr = [(-1.15, h), (1.15, h), (1.35, h + 3.6), (.9, h + 4.4), (0, h + 6.2), (-.9, h + 4.4), (-1.35, h + 3.6)]; V = [(x, y, z) for y in (-2.55, -2.1) for x, z in sr]; M.koy(g(Ag(V, [tuple(range(7)), tuple(range(7, 14))[::-1]] + [((i + 1) % 7, i, i + 7, (i + 1) % 7 + 7) for i in range(7)])), 'mermer', KOYUM, (0, 1), sert=20)
    M.koy(g(Ag([(-.62, -2.6, h + 1.3), (.62, -2.6, h + 1.3), (.72, -2.6, h + 3.6), (0, -2.6, h + 4.9), (-.72, -2.6, h + 3.6)], [(0, 1, 2, 3, 4)])), 'bez', (.95, .16, .20), 0)
    for s in (-1, 1):
        for a0, L in ((0, 2.6), (1, 1.7)): M.koy(g(boruu([(s * (1.1 + .1 * a0), -2.3, h + 3.7 - a0 * 1.5), (s * (1.7 + .2 * a0), -2.35, h + 4.3 - a0 * 1.5), (s * (2.1 + .3 * a0), -2.4, h + 4.3 + L * .55 - a0 * 1.5), (s * (2.0 + .3 * a0), -2.5, h + 4.1 + L - a0 * 1.5)], [.20, .17, .11, .02], 5)), 'altin', ALTIN, 0, sert=None)
    c = M.carp; c.carp_kutu(*w(0, 0), 2 * YK, 3.0, -1, PM - rd, PA); [c.carp_kutu(*w(s * 7.9, 0), 2.8, 3.0, PM - rd, 13.6, PA) for s in (-1, 1)]; [c.carp_kutu(*w(s * 10.3, 0), 3.2, 3.6, -1, 20.7, PA) for s in (-1, 1)]; [c.carp_kutu(*w(s * 15.6, 0), 2.5, 2.9, -1, 10.2, PA) for s in (-1, 1)]; c.carp_kutu(*w(0, 0), 7, 2.7, PM + rd - 1.2, PM + rd, PA); c.carp_kutu(*w(0, -3.1), 3.0, 2.6, 0, h + .95, PA); c.carp_kutu(*w(0, -2.3), 2.6, .6, 0, h + 4.6, PA)
    for s in (-1, 1): c.carp_kutu(*w(s * 5.6, 0), 3.2, 2.7, PM + rd - 3.4, PM + rd - 2.0, PA); c.carp_kutu(*w(s * 6.9, 0), 1.9, 2.7, PM - 4.0, PM + 3.8, PA)
ay(); SAY('ay')
SANCAK = (1.0, .10, .15)
def sancaklar():
    c, s = math.cos(math.radians(PA)), math.sin(math.radians(PA)); w = lambda x, y: (W(PX, PZ)[0] + x * c - y * s, W(PX, PZ)[1] + x * s + y * c)
    for k in (-1, 1): X, Y = w(k * 7.7, -1.55); M.koy(kay(don(sancak(1.7, 4.4), PA), X, Y, 12.6), 'bez', SANCAK, 0, sert=None); M.koy(kay(don(kutu(0, -.12, 12.55, 12.72, 2.1, .14, alt=True), PA), X, Y), 'altin', ALTIN, 0)
    for z in (-372.3, -387.7): X, Y = W(-24.5 + .72, z); M.koy(kay(don(sancak(1.25, 4.6), 90), X, Y, 11.6), 'bez', SANCAK, 0, sert=None)
    for z in (-374.3, -387.8): X, Y = W(22.5 - 1.85, z + (0.7 if z > -380 else -.6)); M.koy(kay(don(sancak(1.6, 6.5), -90), X, Y, 15.2), 'bez', SANCAK, 0, sert=None)
    for k in (-1, 1): X, Y = W(k * 4.95, -336 + .95); M.koy(kay(sancak(.9, 4.2, -.62, 3), X, Y, 1.2), 'bez', SANCAK, 0, sert=None) if False else None
sancaklar(); SAY('sancaklar')
def gecit():
    """batı kanadından kuzeybatı kulesine üç yüksek kemer; üstünden yürünür"""
    x, z0, z1 = -33.0, -398.0, -437.2; L = z0 - z1; ad = L / 3
    for lv, n in ((0, 10), (1, 6), (2, 4)): M.koy(P(duvar(L, 12.4, 1.9, [((i + .5) * ad, 4.7, -9, 3.6, 6.2, n) for i in range(3)], alt=-.8, bz=3.4 if lv == 0 else 20, bx=3.4 if lv == 0 else 20, uc=(False, False)), x + .95, z0, 90), 'blok', DUV, lv, sert=30)
    for i in range(3): M.koy(P(soge(0, 4.7, -.5, 3.6, 6.2, 8, .6, .22, 0, True, False), x + .97, z0 - (i + .5) * ad, 90), 'blok', SUS, 0, sert=30)
    for i in range(4): k = max(1, min(L - 1, i * ad)); M.koy(P(direk(1.7, 2.9, [(-.8, .25), (1.6, .25), (2.0, 0), (9.5, 0), (10.8, -.35), (12.4, -.30), (13.4, .1), (15.6, -.7)], 0, x=k, y=.95), x + .95, z0, 90), 'blok', DUV2, 0, sert=30)
    M.koy(P(mazgal(L, 1.6, 1.3, 1.2, .5, -1, .3, 12.4), x + .95, z0, 90), 'blok', DUV2, 0); X, Y = W(x, (z0 + z1) / 2); M.carp.carp_kutu(X, Y, 1.9, L, 9.9, 12.4)
    for i in range(4): k = max(1.2, min(L - 1.2, i * ad)); M.carp.carp_kutu(*W(x, z0 - k), 2.4, 3.6, -1, 9.9)
gecit(); SAY('gecit')
def kuzey_():
    pts = [(-33, -440), (-26, -445.5), (-14, -448.5), (0, -449.3), (14, -448.3), (26, -444), (34, -439)]; r = np.random.default_rng(5)
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(pts[:-1], pts[1:])):
        p, q = np.array(W(x1, z1)), np.array(W(x0, z0)); d = q - p; L = float(np.hypot(*d)); a = math.degrees(math.atan2(d[1], d[0])); g = lambda m: kay(don(m, a), p[0], p[1]); ust = [(0, 1.25), (L * .3, 1.25), (L * .36, .55), (L * .6, .7), (L * .68, 1.25), (L, 1.25)] if i in (1, 4) else None
        M.koy(g(duvar(L, 1.25, .8, (), ust, alt=-8, bz=4, bx=4, arka=False)), 'blok', DUV, 0); M.koy(g(duvar(L, 1.2, .8, alt=-8, bz=20, bx=20, arka=False)), 'blok', DUV, (1, 2)); M.koy(g(direk(1.2, 1.3, [(-6, .5), (1.7, 0), (2.0, .15), (3.4, -.5)], 0, y=.4)), 'blok', SUS, 0); c = (p + q) / 2; n = np.array([-d[1], d[0]]) / L * .4; M.carp.carp_kutu(c[0] + n[0], c[1] + n[1], L, .9, -8, 1.2, a)
kuzey_(); SAY('kuzey_')
def ucan():
    """ulu kuleden kapı kulesine uçan köprü"""
    (x0, z0), (x1, z1) = (25.4, -359.0), (28.4, -374.5); p, q = np.array(W(x0, z0)), np.array(W(x1, z1)); d = q - p; L = float(np.hypot(*d)); a = math.degrees(math.atan2(d[1], d[0])); g = lambda m: kay(don(m, a), p[0], p[1])
    for lv, n in ((0, 10), (1, 5), (2, 4)): M.koy(g(kay(duvar(L, 15.6, 2.6, [(L / 2, 5.6, -9, 9.4, 4.4, n)], alt=9.4, bz=4, bx=4, uc=(False, False)), 0, -1.3)), 'blok', DUV, lv, sert=30)
    for s in (-1, 1): M.koy(g(kutu(L / 2, s * 1.1, 15.5, 16.7, L, .4)), 'blok', DUV2, (0, 1))
    c = (p + q) / 2; M.carp.carp_kutu(c[0], c[1], L, 2.7, 14, 15.6, a)
ucan(); SAY('ucan')
def kayalik():
    """kayalığın yüzü: yan yana altıgen bazalt sütunları, kümeler halinde; aralarında koyu çatlaklar"""
    g = np.random.default_rng(21); TUTAM = lambda th, d: (1.12 * d * math.sin(th), -402 - d * math.cos(th)); top0 = lambda th: noise.noise(Vector((math.sin(th) * 2.1, math.cos(th) * 2.1, 3.3)))  # th: 0 kuzey, pi güney
    SIRA = ((54.6, 4.4, -.6, 5.5, 2.5, 3.5, -.15), (58.4, 4.8, -4, 9, 2.6, 3.8, -.05), (62.6, 5.4, -12, 12, 2.8, 4.2, .02), (67.6, 6.4, -23, 12, 3.0, 4.8, .10))
    for kat, (d0, ara, t0, tv, r0, r1, es) in enumerate(SIRA):
        n = int(2 * PI * 1.06 * d0 / ara)
        for i in range(n):
            th = (i + g.uniform(-.22, .22) + kat * .5) / n * 2 * PI; d = d0 + g.uniform(-1.3, 1.3); x, z = TUTAM(th, d); X, Y = W(x, z); kume = noise.noise(Vector((math.sin(th) * 5.2, math.cos(th) * 5.2, kat * 1.7 + 8)))
            if kume < es: continue
            if abs(x - BX) < 9.8 and -346 < z < -318 or abs(x) < 9 and z > -362 or kat == 0 and abs(x) < 23 and z > -362: continue  # burcun ve eğik yolun önü açık
            y0 = yer(X, Y); top = t0 - tv * (.5 - .5 * top0(th * 1.0 + kat)) * g.uniform(.35, 1.0); top = max(top, y0 + 2.2); r = g.uniform(r0, r1); s = int(g.integers(1e6)); t = float(g.choice([.80, .90, 1.0])); renk = (.86 * t, .82 * t, .94 * t)
            if top - y0 > 24: top = y0 + 24
            M.koy(bazalt(X, Y, y0 - 3.5, top, r, 6, s, kat=2 if top - y0 > 9 else 1), 'kaya', renk, 0, sert=20)
            if (i + kat) % 2 == 0: M.koy(bazalt(X, Y, y0 - 3.5, top, r * 1.4, 5, s), 'kaya', renk, 1, sert=20)
            if (i + kat) % 5 == 0 and kat < 3: M.koy(bazalt(X, Y, y0 - 2, top, r * 1.7, 4, s), 'kaya', renk, 2, sert=20)
            if (i + kat) % 2 == 0 and top - y0 > 4: M.carp.carp_silindir(X, Y, r * 1.1, y0 - 4, top)
kayalik(); SAY('kayalik')
# uzak siluete köprü
K2 = lambda m, kat, renk, isik=0, sert=35: M.koy(kay(don(m, math.degrees(KA)), KAP[0], -(KAP[1] + 400), 29 - 56), kat, renk, 2, isik, sert)
kopru(K2, 2, DUV, DUV2, SUS, KOYU); SAY('kopru')
