"""Karaçam: asili_cam (devrilip iki gövdeye yaslanmış dev çam), tunek (9 m'lik ağaç platformu, dolanan merdiven), halat_kopru (36 m), fenerler (dallardan sarkan eski fenerler)."""
import sys; sys.path.insert(0, '.'); from om_agac import *; from om_kaya import yosun
TAH = (1.05, .92, .80)
def yosunlu(k=.9):
    def f(V): t = ss(.2, .9, gurultu(V, 1.6, 4, 2) + .35) * k; return np.array([1.27, 1.06, .86]) * (1 - t)[:, None] + np.array([.82, 1.14, .66]) * t[:, None]
    return f
def dev_govde(s, x, y, H, r0, tohum, tac=17.5, nk=10):
    """yaşayan dev çam: 17 m'ye kadar çıplak sütun (ay arkasından görünsün), üstünde sarkan kollar"""
    r = s.r; zs = [-1.2, 0, .6, 1.7, 5, 10, 15, 21, H]; rs = np.array([1.75, 1.72, 1.36, 1.14, 1.0, .90, .76, .46, .09]) * r0; f = tohum; yol = lambda z: np.array([x + .55 * math.sin(z * .16 + f) * min(1, max(z, 0) / 5), y + .4 * math.sin(z * .13 + f * 2) * min(1, max(z, 0) / 5), z]); P = np.array([yol(z) for z in zs]); s.boru(P, rs, 10, faz=0, oluk=lambda a, i, p: 1 + .55 * math.exp(-max(p[2], 0) / .8) * np.cos(5 * a) + (.05 * np.cos(5 * a) if p[2] < 9 else 0), renk=GOV, tekrar=3, uc=False); s.boru(P[[0, 2, 4, 6, 8]], rs[[0, 2, 4, 6, 8]], 5, renk=GOV, tekrar=3, lod=(1,), uc=False)
    for i in range(4): z = 6.0 + i * 2.6; a = i * 2.4 + tohum; d = np.array([math.cos(a), math.sin(a), .2]); s.boru([yol(z), yol(z) + d * .9, yol(z) + d * r.uniform(1.4, 2.2) + [0, 0, -.35]], [.13, .08, .025], 3, renk=GOV, uc=False)
    for i in range(nk): u = i / (nk - 1); z = tac + (H - 2.2 - tac) * u; iri_kol(s, yol(z), i * 2.39996 + tohum * 1.7, (4.6 * (1 - u) ** .8 + 1.1) * r.uniform(.85, 1.12), es=r.uniform(.18, .6), az=u > .45)
    for k in range(2): a = k * 1.57; s.kart(yol(H) - [0, 0, 2.6], (0, 0, 1), (math.cos(a), math.sin(a), 0), 3.3, 2.5, 1, .3 + .1 * k, .52, .8, merkez=yol(H) - [0, 0, 4], ton1=.8, ao1=1, lod=(0, 1))
    return P
def iri_kol(s, p, a, L, u=.2, es=.3, yap=True, az=False):
    """sarkan karaçam kolu (dev_cam'daki gibi)"""
    r = s.r; y2 = np.array([math.cos(a), math.sin(a), 0]); t = np.linspace(0, 1, 4); dus = .30 * L; P = np.asarray(p) + y2 * (L * t)[:, None] + np.array([0, 0, 1]) * (.36 * L * t * (1 - t) - dus * t ** 1.6 + .2 * dus * np.maximum(0, t - .7) / .3)[:, None]; s.boru(P, np.linspace(.17, .04, 4), 3, renk=GOV, uc=False); mk = np.asarray(p) + [0, 0, -3.0]
    for j, (t0, bk, ek) in enumerate([(.10, .62, .80), (.52, .66, .74)] if az else [(.16, .52, .74), (.46, .50, .80), (.74, .44, .66)]):
        q, D = yolda(P, t0); by = L * bk * 1.12 + .35; en = L * ek + .75
        if yap: s.kart(q + [0, 0, .05], D, (0, 0, 1), by, en, 0, np.clip(es + .05 * j, .14, .9), .40 + .07 * j, .32 + .16 * j, by * .10, merkez=mk, kat=.60, ton1=.60 + .06 * j, ao1=.68 + .14 * j, lod=(0, 1) if j == 1 else (0,))
        if j != 1: s.kart(q - [0, 0, .06], D, (0, 0, 1), by * 1.02, en * .74, 13, 0.0, .30, .8, by * .10, merkez=mk, uca=.3, kat=.72)
    if yap and not az: q, D = yolda(P, .5); s.kart(q + [0, 0, .15] - D * L * .30, D + [0, 0, -.42], np.cross(D, [0, 0, 1]) + [0, 0, .1], L * .62, 1.8, 0, min(.9, es + .05), .36, .30, merkez=mk, ton1=.54, ao1=.7, pivot=q)
def asili_cam():
    """yerel uzay: taş (0, -33.8), ay ekseni +y. Kamera taşın 8 m gerisinde: yatık gövdenin üstü x=0'da 10.9 m, ay tam üstünde durur. Sol ucu yerde, sağ ucu 18 m: rampa gibi çıkılır"""
    s = Bitki('asili_cam', 15); r = s.r; A = dev_govde(s, -8.0, .9, 26.0, .62, 1.0); B = dev_govde(s, 8.7, 1.0, 28.0, .66, 2.4, 18.2); ux = nrm([27.0, 0, 16.5]); P0 = np.array([-15.6, 0, .75]); T = lambda t: P0 + ux * t + np.array([0, .12 * math.sin(t * .22), .30 * math.sin(t / 30.4 * math.pi)]); G = np.array([T(t) for t in (0, 1.2, 4, 9, 14, 19, 24, 28.5, 31.5)]); R = [.98, .84, .78, .74, .68, .60, .50, .40, .30]; s.boru(G, R, 10, renk=(1, 1, 1), boya=yosunlu(), tekrar=3, oluk=lambda a, i, p: 1 + .05 * np.cos(4 * a), uc=True); s.boru(G[[0, 3, 5, 8]], [.95, .74, .58, .3], 5, renk=(1, 1, 1), boya=yosunlu(), tekrar=2, lod=(1,))
    # kök tablası: toprağıyla birlikte sökülmüş
    c = P0 - ux * .35; V, F = yontma(r, (1, 1, 1), 12, 3); V = V * [.62, 2.5, 2.35]; ey = np.array([-ux[2], 0, ux[0]]); V = np.stack([V[:, 0] * ux[0] + V[:, 2] * ey[0], V[:, 1], V[:, 0] * ux[2] + V[:, 2] * ey[2]], -1) + c + [0, 0, .35]; V = V + nrm(V - c) * (gurultu(V, .9, 8) * .35)[:, None]; V0, F0 = sadelestir(V, F, 90); s.kati(V0, F0, 'kabuk', (.95, .80, .66), (0, 1), 50, olc=2.0)
    for i in range(13): a = i / 13 * TAU + r.normal(0, .15); d = np.array([0, math.cos(a), math.sin(a)]); d = np.array([d[2] * ey[0], d[1], d[2] * ey[2]]); L = r.uniform(1.9, 3.4); q = c + d * 1.3; s.boru([q, q + d * L * .5 - ux * .25, q + d * L - ux * r.uniform(.3, .9) + r.normal(0, .25, 3)], [.26, .15, .03], 3, renk=GOV, uc=False)
    # gövdeyi tutan kütükler ve yatık gövdenin kırık dalları
    s.boru([[-8.0, .9, 4.1], [-7.2, .1, 4.95], [-6.2, -.9, 5.7]], [.42, .34, .12], 5, renk=GOV, uc=False); s.boru([[8.7, .9, 13.6], [8.1, .1, 14.4], [7.3, -1.1, 15.8]], [.42, .34, .10], 5, renk=GOV, uc=False); s.boru([[8.7, 1.0, 15.4], [9.8, -.4, 16.4], [10.4, -1.3, 18.2]], [.34, .24, .05], 5, renk=GOV, uc=False)
    for t, a, L in ((7, .6, 1.5), (12.5, 2.3, 1.2), (17.5, .9, 2.1), (22, 2.0, 1.7), (26.5, .5, 2.4), (29, 2.4, 2.0)):
        q = T(t); d = nrm(np.array([.35 * ux[0], math.cos(a) * .7, math.sin(a)]) + [0, 0, .15]); s.boru([q, q + d * (.7 + L * .4), q + d * (.6 + L) + [.3, 0, -.1]], [.16, .09, .02], 4, renk=GOV, uc=False)
    # yatık gövdeden sarkan ince sürgünler, yosun; uçta kalan iğneli dallar
    for t in (5, 8.5, 11.5, 16, 19.5, 23): q = T(t) - [0, 0, .45]; L = r.uniform(1.6, 3.4); s.kart(q, (r.normal(0, .06), r.normal(0, .06), -1), (.3 * r.choice([-1, 1]), 1, 0), L, 1.7, r.choice([8, 14]), r.uniform(.12, .5), .40, .7, 0, norm=(0, -.4, .6), ton1=.58, uca=1.3)
    for t in (4, 7, 10, 14, 18): q = T(t) + [0, 0, .55]; s.kart(q + [0, -.1, .12], (r.uniform(-.5, .5), -1, -.8), (0, -.6, .8), 1.2, 1.7, 8, r.uniform(.15, .5), .44, .7, 0, norm=(0, -.5, 1), ton1=.64, uca=.5)
    for t, a in ((27, -1.2), (28.5, 1.0), (30.5, -.3), (31.2, 2.2)): iri_kol(s, T(t), a, r.uniform(2.6, 3.6), es=r.uniform(.2, .5))
    s.carp_silindir(-7.8, .9, .72, -1, 21, ustu=False, ince=True); s.carp_silindir(8.6, 1.0, .76, -1, 24, ustu=False, ince=True); n = 6
    for i in range(n): a, b = T(31 * i / n), T(31 * (i + 1) / n); s.carp_rampa((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.5, b[0] - a[0] + .3, min(a[2], b[2]) - .7, a[2] + .74 - .012 * i * 5, b[2] + .72 - .012 * i * 5, -90)
    s.carp_silindir(-16.2, 0, 1.6, -1, 3.0, ustu=True); return s.yaz(ek=dict(pay=[.14, 1.1, .8]), ao_uzak=4)
def tunek():
    """ağaç platformu: ortasından dev çam geçer (ayrı model). Tahta döşeme, korkuluk, sundurma çatı, dışarıdan yarım tur dolanan merdiven"""
    s = Bitki('tunek', 8); r = s.r; RD, H = 3.7, 9.0; n = 14
    for i in range(n): # döşeme dilimleri: tahta araları açık, uçları eşit değil
        a0, a1 = i / n * TAU, (i + 1) / n * TAU; a = (a0 + a1) / 2; L = RD + r.uniform(-.15, .25); o = st.kutu('d', ((L + 1.05) / 2 * math.cos(a), (L + 1.05) / 2 * math.sin(a), H - .06 + r.normal(0, .015)), (L - 1.05, 2 * math.sin(math.pi / n) * RD * .80, .13), .0, math.degrees(a)); s.ekle(o, 'tahta', tuple(np.array(TAH) * r.uniform(.8, 1.2)), boyuna=True, sert=0)
    V, F, U = [], [], [] # döşemenin altını kapatan ince halka (tahta araları gökyüzü göstermesin diye koyu)
    for i in range(n + 1): a = i / n * TAU; V += [(math.cos(a) * 1.0, math.sin(a) * 1.0, H - .13), (math.cos(a) * RD * .96, math.sin(a) * RD * .96, H - .13)]; U += [(0, i * .8), (1.3, i * .8)]
    F = [(i * 2, (i + 1) * 2 + 1, i * 2 + 1) for i in range(n)] + [(i * 2, (i + 1) * 2, (i + 1) * 2 + 1) for i in range(n)]; s.ag(V + [tuple(v) for v in V], F + [(a + len(V), c + len(V), b + len(V)) for a, b, c in F], U + U, 'tahta', (.80, .70, .60), (0,), sert=True)
    for i in range(7): # payandalar: gövdeden çembere
        a = i / 7 * TAU + .2; d = np.array([math.cos(a), math.sin(a), 0]); s.boru([d * .45 + [0, 0, 5.6], d * 2.9 + [0, 0, H - .2]], [.15, .12], 5, 'kiris', (1.15, 1.0, .85), uc=False)
        s.boru([d * .5 + [0, 0, H - .26], d * 3.5 + [0, 0, H - .26]], [.12, .11], 4, 'kiris', (1.1, .95, .8), uc=False)
    ac = [(1.35, 1.95)] # merdivenin çıktığı aralık (radyan)
    bos = lambda a: any(x < a % TAU < y for x, y in ac)
    for i in range(11): # korkuluk dikmeleri ve halatları
        a = i / 11 * TAU + .02; d = np.array([math.cos(a), math.sin(a), 0]); 
        if bos(a): continue
        yk = 2.75 if i % 4 == 0 else 1.05; s.boru([d * 3.5 + [0, 0, H - .1], d * (3.5 + r.normal(0, .03)) + [0, 0, H + yk]], [.075, .06], 4, 'kiris', (1.15, 1.0, .85), uc=True)
        b = a + TAU / 11
        if not bos(b) and not bos(a + .28): e = np.array([math.cos(b), math.sin(b), 0]); [s.boru([d * 3.5 + [0, 0, H + z], (d + e) / 2 * 3.56 + [0, 0, H + z - .10], e * 3.5 + [0, 0, H + z]], .032, 3, 'saz', (1.1, 1.0, .8), uc=False) for z in (.55, .98)]
    # yarım sundurma: padavra
    for i in range(5): a0, a1 = 3.0 + i * .52, 3.0 + (i + 1) * .52; P = [np.array([math.cos(a) * R, math.sin(a) * R, z]) for a, R, z in ((a0, .75, H + 3.9), (a1, .75, H + 3.9), (a1, 4.15, H + 2.65), (a0, 4.15, H + 2.65))]; k = tuple(np.array([1.1, 1.0, .95]) * r.uniform(.85, 1.15)); s.ag(P, [(0, 3, 2), (0, 2, 1)], [(0, 1.9), (.35, 1.9), (1.1, 0), (0, 0)], 'padavra', k, (0, 1)); s.ag(np.array(P) - [0, 0, .08], [(0, 2, 3), (0, 1, 2)], [(0, 1.9), (.35, 1.9), (1.1, 0), (0, 0)], 'padavra', (.6, .55, .5), (0, 1))
    # merdiven: 1.35'ten geriye doğru iner
    m = 15; a1, RM = 1.62, 4.55; ac_ = lambda t: a1 - .15 - t * 3.25; zt = lambda t: H * (1 - t); PM = [np.array([math.cos(ac_(t)) * RM, math.sin(ac_(t)) * RM, zt(t)]) for t in np.linspace(0, 1, m + 1)]
    for i in range(m): t = (i + .5) / m; a = ac_(t); z = zt(t); o = st.kutu('b', (math.cos(a) * RM, math.sin(a) * RM, z - .05), (1.45, .74, .10), 0, math.degrees(a) + r.normal(0, 2)); s.ekle(o, 'tahta', tuple(np.array(TAH) * r.uniform(.8, 1.2)), sert=0, detay=False)
    for R in (RM - .62, RM + .62): s.boru([np.array([math.cos(ac_(t)) * R, math.sin(ac_(t)) * R, zt(t) - .22]) for t in np.linspace(0, 1.0, 7)], .10, 4, 'kiris', (1.1, .95, .8), uc=False)
    for i in range(6): t = (i + .3) / 6; a = ac_(t); q = np.array([math.cos(a) * (RM + .62), math.sin(a) * (RM + .62), 0]); s.boru([q + [0, 0, -1.0], q + [0, 0, zt(t) + .95]], .085, 4, 'kiris', (1.15, 1.0, .85), uc=True)
    s.boru([np.array([math.cos(ac_(t)) * (RM + .62), math.sin(ac_(t)) * (RM + .62), zt(t) + .85]) for t in np.linspace(.05, .88, 6)], .034, 3, 'saz', (1.1, 1.0, .8), uc=False); s.ekle(st.kutu('k', (math.cos(1.62) * 4.0, math.sin(1.62) * 4.0, H - .06), (1.5, 1.4, .12), 0, math.degrees(1.62)), 'tahta', TAH, sert=0)
    s.boru([(0, 0, H - .22), (0, 0, H)], [RD, RD], 9, 'tahta', TAH, lod=(1,), uc=True, tekrar=9); s.boru([(0, 0, H + 1.02), (0, 0, H + 1.08)], [3.5, 3.5], 9, 'saz', (.8, .7, .6), lod=(1,), uc=False)
    for k in range(4): a = k * TAU / 4; d = np.array([math.cos(a), math.sin(a), 0]); s.boru([d * .5 + [0, 0, 5.6], d * 3.3 + [0, 0, H - .2]], .14, 3, 'kiris', (1.1, .95, .8), lod=(1,), uc=False)
    s.boru(PM[::3], .5, 3, 'tahta', TAH, lod=(1,), uc=False)
    s.carp_silindir(0, 0, 3.72, H - .35, H); s.carp_kutu(math.cos(1.62) * 4.0, math.sin(1.62) * 4.0, 1.5, 1.6, H - .35, H, math.degrees(1.62)); nn = 7
    for i in range(nn): a, b = PM[int(i * m / nn)], PM[int((i + 1) * m / nn)]; d = b - a; s.carp_rampa((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 1.5, np.hypot(d[0], d[1]) + .35, min(a[2], b[2]) - .5, a[2], b[2], math.degrees(math.atan2(d[1], d[0])) - 90)
    for p in s.p: p['detay'] = True
    H_ = s.yaz(ek=dict(tepe=[0, H, 0], fener=[[3.5 * math.cos(.02), H + 2.4, -3.5 * math.sin(.02)]]), ao_uzak=3); return H_
def halat_kopru(L=36.0, sark=2.0):
    """iki platform arası halat köprü, x boyunca -18..18, uçları z=0'da"""
    s = Bitki('halat_kopru', 11); r = s.r; f = lambda x: -sark * (1 - (2 * x / L) ** 2); n = 46
    for i in range(n):
        x = -L / 2 + (i + .5) * L / n
        if i in (11, 12, 29, 37): continue # eksik tahtalar
        eg = math.degrees(math.atan(8 * sark * x / L / L)); o = st.kutu('t', (0, 0, 0), (L / n * .80, 1.45 + r.uniform(-.12, .18), .075)); o.rotation_euler = (r.normal(0, .03), -math.radians(eg) + r.normal(0, .03), r.normal(0, .05)); o.location = (x, r.normal(0, .03), f(x)); bpy.context.view_layer.update(); s.ekle(o, 'tahta', tuple(np.array(TAH) * r.uniform(.75, 1.25)), sert=0, detay=True)
    xs = np.linspace(-L / 2, L / 2, 13); s.ag([(x, y, f(x) - .03) for x in np.linspace(-L / 2, L / 2, 9) for y in (-.72, .72)], [t for i in range(8) for q in [i * 2] for t in ((q, q + 2, q + 3), (q, q + 3, q + 1), (q, q + 3, q + 2), (q, q + 1, q + 3))], [(x * .5, y) for x in np.linspace(-L / 2, L / 2, 9) for y in (0, .7)], 'tahta', TAH, (1,), sert=True)
    for y in (-.74, .74):
        s.boru([(x, y, f(x) - .06) for x in xs], .042, 3, 'saz', (1.1, 1.0, .8), uc=False); s.boru([(x, y * 1.12, f(x) * .86 + 1.02) for x in xs], .045, 3, 'saz', (1.15, 1.05, .85), uc=False); s.boru([(x, y * 1.12, f(x) * .86 + 1.02) for x in xs[::3]], .05, 3, 'saz', (1.1, 1.0, .8), lod=(1,), uc=False)
        for i in range(1, 24): x = -L / 2 + i * L / 24; s.boru([(x, y, f(x) - .05), (x, y * 1.12, f(x) * .86 + 1.02)], .020, 3, 'saz', (1.0, .9, .7), uc=False)
    for x in (-L / 2, L / 2):
        for y in (-.85, .85): s.boru([(x, y, -.6), (x, y, 1.45)], [.11, .09], 5, 'kiris', (1.15, 1.0, .85), lod=(0, 1))
    m = 9
    for i in range(m): a, b = -L / 2 + i * L / m, -L / 2 + (i + 1) * L / m; s.carp_rampa((a + b) / 2, 0, 1.5, b - a + .1, min(f(a), f(b)) - .22, f(a) + .03, f(b) + .03, -90)
    return s.yaz(ao=False)
def fenerler():
    """dev çama asılı yedi eski fener: halatlarla kollardan sarkar. Yerel (0,0) ağacın dibi"""
    s = Bitki('fenerler', 5); r = s.r; Y = []
    for i in range(9):
        a = i * 2.39996 + .5; R = [2.6, 3.6, 2.2, 3.2, 2.7, 3.8, 2.3, 3.0, 1.9][i]; z1 = 10.2 + i * .75; z = [3.4, 5.2, 4.3, 6.4, 7.6, 7.0, 8.8, 3.0, 9.6][i]; q = np.array([math.cos(a) * R, math.sin(a) * R, z]); s.boru([q + [0, 0, .62], q * [.92, .92, 0] + [0, 0, z1]], .018, 3, 'saz', (.9, .8, .6), uc=False); k = 1.25; Y.append([float(q[0]), float(q[2]), float(-q[1])])
        for zz, w, w2, h in ((.52, .24, .05, .20), (-.06, .15, .19, .07)): P = [q + np.array([math.cos(t) * w_, math.sin(t) * w_, zz + hh]) * [k, k, k] for hh, w_ in ((0, w), (h, w2)) for t in (np.arange(6) / 6 * TAU)]; s.ag(P, [t for j in range(6) for t in ((j, (j + 1) % 6, 6 + (j + 1) % 6), (j, 6 + (j + 1) % 6, 6 + j))], [(j / 6, h_) for h_ in (0, .2) for j in range(6)], 'demir', (1.2, 1.1, 1.0), (0, 1))
        P = [q + np.array([math.cos(t) * .155, math.sin(t) * .155, zz]) * k for zz in (0, .50) for t in (np.arange(6) / 6 * TAU)]; s.ag(P, [t for j in range(6) for t in ((j, (j + 1) % 6, 6 + (j + 1) % 6), (j, 6 + (j + 1) % 6, 6 + j))], [(j * .33, h_) for h_ in (0, .5) for j in range(6)], 'cam', (1.1, 1.0, .9), (0, 1), isik=1.0)
    return s.yaz(ek=dict(isik=Y), ao=False)
YAP2 = dict(asili_cam=asili_cam, tunek=tunek, halat_kopru=halat_kopru, fenerler=fenerler)
if __name__ == '__main__':
    sahne.temiz()
    for a in sys.argv[1:] or YAP2: YAP2[a]()
