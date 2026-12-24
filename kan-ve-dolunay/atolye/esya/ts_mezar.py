"""Eski Mezarlık: mezar1..4, mahzen, basamak, duvar_alcak, fener_olu, mezar_kapi. bl/bin/python ts_mezar.py [ad ...]"""
from ts_ortak import *
from ts_yol import demir, tahta, fener, cubuklar, DEM, ALTIN, AHS, ACIK
TAS = (.62, .60, .64)
def tasyuz(s, o, renk=TAS, z=.5, katman='mermer', **k): k.setdefault('kenar', (.055, 1.3)); return s.ekle(o, katman, renk=renk, sert=k.pop('sert', 32), acilim='kutu', boya=carpim(zemin_kir(z, .62), yosun(.7, z1=9), benek(.30, .55), lambda P, N: 1 - .20 * ss(.2, .9, -N[:, 2])), **k)
def levha(name, prof, kal, pah=.028, arka=True):
    """2B dış çizgiden dik levha; yüzü -y. Yalnız ön kenarı pahlı (alt kenar ve sırt düz): az üçgen"""
    P = np.array(prof, float); n = len(P); c = P.mean(0); V, F = [], []; d = np.roll(P, -1, 0) - P; d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.stack([d[:, 1], -d[:, 0]], 1); m = nn + np.roll(nn, 1, 0); m /= np.maximum((m * nn).sum(1, keepdims=True), .3); ic = P - m * pah; ic[:2] = P[:2] + [[pah, 0], [-pah, 0]]
    V = [(x, -kal / 2, z) for x, z in ic] + [(x, -kal / 2 + pah, z) for x, z in P] + [(x, kal / 2, z) for x, z in P]; F = [tuple(range(n))] + [(j, n + j, n + (j + 1) % n, (j + 1) % n) for j in range(1, n)] + [(n + j, 2 * n + j, 2 * n + (j + 1) % n, n + (j + 1) % n) for j in range(1, n)] + ([tuple(range(2 * n, 3 * n))[::-1]] if arka else [])
    return duz(sahne.ag(name, V, F, smooth=False))
def yay(w, h0, h1, n=7, sivri=0.0):
    """yuvarlak (sivri=0) ya da sivri kemer tepeli profil"""
    p = [(-w, -.45), (w, -.45)]
    for i in range(n): a = i / (n - 1) * math.pi; x = w * math.cos(a); p.append((x, h0 + (h1 - h0) * (math.sin(a) * (1 - sivri) + (1 - abs(math.cos(a))) * sivri)))
    return p
def levha_yatik(m, b, don):
    x, y, z = [q / 2 for q in b]; k = .05; V = [(sx * x, sy * y, -z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * x, sy * y, z - k) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] + [(sx * (x - k), sy * (y - k), z) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; o = duz(sahne.ag('ly', V, [(j + q * 4, (j + 1) % 4 + q * 4, (j + 1) % 4 + 4 + q * 4, j + 4 + q * 4) for q in (0, 1) for j in range(4)] + [(8, 9, 10, 11)], smooth=False)); return cevir_m(o, don, m)
def mezar1():
    s = yeni('mezar1'); o = levha('t', yay(.41, 1.02, 1.42, 6), .21, .032); cevir_m(o, (-6.5, 3.5, 0)); tasyuz(s, o); tasyuz(s, kutu('dip', (0, .02, .03), (1.10, .52, .26), 0, (0, 2, 3), alt=False)); s.carp_silindir(0, 0, .36, -.2, 1.3, ustu=False, ince=True); return s
def mezar2():
    s = yeni('mezar2'); w = .50; p = [(-w, -.5), (w, -.5), (w * .92, .70), (w * .66, .80), (w * .62, .94), (0, 1.22), (-w * .62, .94), (-w * .66, .80), (-w * .92, .70)]; o = levha('t', p, .23); cevir_m(o, (5, -12, 4)); tasyuz(s, o, renk=(.54, .53, .59)); s.carp_silindir(0, 0, .40, -.2, 1.05, ustu=False, ince=True); return s
def mezar3():
    s = yeni('mezar3'); tasyuz(s, kutu('taban', (0, -.15, .06), (1.22, 2.35, .28), 0, (0, -2, 0), alt=False), renk=(.50, .49, .52)); tasyuz(s, levha_yatik((.04, -.18, .27), (1.0, 2.08, .19), (1.5, -3, 3))); o = levha('bas', yay(.36, .62, .88, 5), .19); cevir_m(o, (-9, -5, 4), (0, 1.02, 0)); tasyuz(s, o, renk=(.58, .56, .60)); s.carp_kutu(0, -.1, 1.15, 2.3, -.2, .36); return s
def mezar4():
    """aralık kapaklı taş lahit: içinden ışık sızar (savaşta düşman çıkaran dört mezar)"""
    s = yeni('mezar4'); w, d, h = 1.24, 2.40, .74; k = .15; L = [kutu('y', (x * (w / 2 - k / 2), 0, h / 2 - .1), (k, d, h + .2), 0, alt=False) for x in (-1, 1)] + [kutu('y', (0, y * (d / 2 - k / 2), h / 2 - .1), (w - 2 * k, k, h + .2), 0, alt=False) for y in (-1, 1)]; tasyuz(s, birlestir(L, 'lahit'), kenar=None, isikf=lambda P, N: .5 * ss(.3, .75, P[:, 2]) * (np.abs(P[:, 0]) < w / 2 - k + .01) * (np.abs(P[:, 1]) < d / 2 - k + .01)); tasyuz(s, kutu('etek', (0, 0, .02), (w + .24, d + .24, .26), 0, alt=False), renk=(.52, .50, .54))
    s.ekle(sahne.ag('isik', [(-w / 2 + k, -d / 2 + k, .30), (w / 2 - k, -d / 2 + k, .30), (w / 2 - k, d / 2 - k, .30), (-w / 2 + k, d / 2 - k, .30)], [(0, 1, 2, 3)], smooth=False), 'mermer', renk=.12, sert=0, isik=.95); tasyuz(s, levha_yatik((.30, .06, h + .10), (w + .12, d + .08, .20), (0, 5, 13)), renk=(.68, .66, .70)); s.carp_silindir(0, -.55, .72, -.2, .95); s.carp_silindir(0, .55, .72, -.2, .95); return s
def mahzen():
    """sade kubbeli mahzen 6 x 5 x 7 m; önü (Blender -y) üçgen alınlıklı, kapısı aralık"""
    s = yeni('mahzen'); s.ao_uzak = 3.0; Bl = (1.27, 1.24, 1.24); W, Dp, H = 5.7, 4.6, 3.35; by = lambda t=0: carpim(zemin_kir(1.1, .66), yosun(.6, z1=20), benek(.26, 1.3, t), lambda P, N: 1 + .10 * ss(2.5, 3.6, P[:, 2]))
    s.ekle(kutu('taban', (0, 0, -.45), (W + .9, Dp + .9, 1.9), .10, alt=False), 'blok', renk=Bl, boya=by(1), kenar=(.15, 1.25)); V, F = [], [] # gövde: hafif daralan dört duvar, köşe başına bölünmüş
    nx, nz = 6, 3; P0 = [(-W / 2, -Dp / 2), (W / 2, -Dp / 2), (W / 2, Dp / 2), (-W / 2, Dp / 2)]
    for q in range(4):
        a, b_ = np.array(P0[q]), np.array(P0[(q + 1) % 4]); b0 = len(V); n = nx if q % 2 == 0 else 4
        for j in range(nz + 1):
            for i in range(n + 1): t = i / n; p = (a + (b_ - a) * t) * (1 - .035 * j / nz); V.append((*p, .45 + (H - .45 + .05) * j / nz))
        F += [(b0 + j * (n + 1) + i, b0 + j * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i + 1, b0 + (j + 1) * (n + 1) + i) for j in range(nz) for i in range(n)]
    s.ekle(sahne.ag('govde', V, F, smooth=False), 'blok', renk=Bl, sert=20, boya=by()); L = [kutu('k', (x * (W / 2 - .12), y * (Dp / 2 - .12), 1.95), (.62, .62, 3.0), 0, alt=False) for x in (-1, 1) for y in (-1, 1)]; s.ekle(birlestir(L, 'kose'), 'blok', renk=(1.27, 1.27, 1.27), sert=20, boya=by(3), uvkay=(.3, .2))
    s.ekle(kutu('sacak', (0, 0, H + .16), (W + .42, Dp + .42, .34), .09), 'blok', renk=1.27, kenar=(.13, 1.3), boya=by(4), uvkay=(.1, .33)); s.ekle(kutu('sacak2', (0, 0, H + .44), (W - .25, Dp - .25, .26), .07), 'blok', renk=1.2, kenar=(.1, 1.2), boya=by(5))
    s.ekle(cevir('kasnak', [(2.16, H + .50), (2.10, H + 1.10), (2.26, H + 1.16), (2.26, H + 1.30), (2.12, H + 1.36)], 14, kapali=True), 'blok', renk=1.27, sert=30, acilim=('silindir', 2.1), boya=by(6)); kub = [(2.12, H + 1.34), (2.08, H + 1.78), (1.86, H + 2.30), (1.44, H + 2.76), (.84, H + 3.08), (.22, H + 3.20)]; o = cevir('kubbe', kub, 14, kapali=True); s.ekle(o, 'mermer', renk=(.40, .44, .50), sert=50, acilim=('silindir', 1.6), boya=carpim(benek(.35, 1.1, 7), lambda P, N: 1 - .22 * (np.cos(np.arctan2(P[:, 1], P[:, 0]) * 14) > .8)))
    s.ekle(cevir('top', [(.22, H + 3.16), (.13, H + 3.26), (.15, H + 3.32), (.29, H + 3.46), (.33, H + 3.64), (.26, H + 3.82), (0, H + 3.92)], 8), 'mermer', renk=(.72, .70, .72), sert=60)
    # ön cephe: iki yassı sütun, üçgen alınlık, kapı
    y0 = -Dp / 2; L = [kutu('s', (x * 1.18, y0 - .30, 1.72), (.42, .50, 2.55), 0, alt=False) for x in (-1, 1)] + [kutu('b', (x * 1.18, y0 - .30, .62), (.56, .62, .30), 0) for x in (-1, 1)] + [kutu('b', (x * 1.18, y0 - .30, 2.98), (.56, .62, .22), 0) for x in (-1, 1)]; s.ekle(birlestir(L, 'sutun'), 'mermer', renk=(.70, .68, .70), sert=20, acilim='kutu', boya=by(8)); s.ekle(levha('alin', [(-1.72, 3.08), (1.72, 3.08), (1.72, 3.30), (0, 4.28), (-1.72, 3.30)], .80, .05).copy() if False else cevir_m(levha('alin', [(-1.72, 3.08), (1.72, 3.08), (1.72, 3.30), (0, 4.28), (-1.72, 3.30)], .80, .05), (0, 0, 0), (0, y0 - .22, 0)), 'mermer', renk=(.74, .72, .74), sert=30, acilim='kutu', kenar=(.09, 1.25), boya=by(9))
    V = [(-.88, y0 - .10, .50), (.88, y0 - .10, .50), (.88, y0 - .10, 2.35), (.60, y0 - .10, 2.75), (0, y0 - .10, 2.96), (-.60, y0 - .10, 2.75), (-.88, y0 - .10, 2.35)]; s.ekle(sahne.ag('karanlik', V, [tuple(range(7))], smooth=False), 'mermer', renk=(.055, .05, .06), sert=0, isikf=lambda P, N: .34 * ss(2.4, .5, P[:, 2]))
    for sx, a in ((-1, 58), (1, -8)): o = kutu('kanat', (sx * -.44, 0, 1.55), (.86, .09, 2.2), .02); cevir_m(o, (0, 0, 0), (0, 0, 0)); cevir_m(o, (0, 0, -a if sx < 0 else -a), (sx * .88, y0 - .16, 0)); demir(s, o, renk=(.30, .24, .235), sert=30, kenar=(.04, 1.5))
    for i, (h, g) in enumerate(((.44, .55), (.20, 1.05))): s.ekle(kutu('basamak%d' % i, (0, y0 - .45 - g / 2, h - .45), (3.0 + i * .4, g + .1, .9), .05, alt=False), 'blok', renk=1.27, kenar=(.075, 1.25), boya=by(10 + i))
    V, F = [], []
    for x in (-1, 1): # yan duvarda dar pencere: içeride ölgün ışık
        for y in (-.9, .9): b0 = len(V); X = x * (W / 2 - .02); V += [(X, y - .17, 1.55), (X, y + .17, 1.55), (X, y + .17, 2.55), (X, y, 2.85), (X, y - .17, 2.55)]; F.append(tuple(b0 + i for i in range(5))[::1 if x > 0 else -1])
    s.ekle(sahne.ag('pencere', V, F, smooth=False), 'mermer', renk=(.08, .07, .08), sert=0, isik=.30); s.carp_kutu(0, 0, W + .3, Dp + .3, -1, H + .34); s.carp_kutu(0, y0 - .3, 3.4, .9, -1, 3.9); s.carp_silindir(0, 0, 2.2, H, H + 1.36); s.carp_silindir(0, 0, 1.75, H + 1.3, H + 2.45); s.carp_silindir(0, 0, .95, H + 2.4, H + 3.12); s.carp_kutu(0, y0 - .72, 3.0, .7, -1, .42); s.carp_kutu(0, y0 - 1.25, 3.2, .9, -1, .20); return s
def adsiz_mezar():
    """adsız mezar: tepenin arkasında, yamaca yaslı yarım yuvarlak taş sekide tek mezar; üstünde taze çiçekler, yanında yanan küçük fener. Üstü z=0"""
    s = yeni('adsiz_mezar'); r = np.random.default_rng(14); n = 14; R = 2.45; V, F = [], []
    for z, k in ((-4.4, 1.12), (-2.9, 1.07), (-1.4, 1.03), (0, 1.0)): V += [(R * k * math.cos(i / n * 6.2832) + r.uniform(-.04, .04), R * k * math.sin(i / n * 6.2832) + r.uniform(-.04, .04), z) for i in range(n)]
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(3) for i in range(n)]; s.ekle(sahne.ag('set', V, F), 'tas', renk=1.27, sert=30, acilim=('silindir', R), boya=carpim(yosun(.5), benek(.25, 1.0), lambda P, N: .62 + .38 * ss(-3.5, -.2, P[:, 2]))); U = [(R * .52 * math.cos(i / n * 6.2832), R * .52 * math.sin(i / n * 6.2832), .02) for i in range(n)] + [(R * 1.02 * math.cos(i / n * 6.2832), R * 1.02 * math.sin(i / n * 6.2832), 0) for i in range(n)] + [(0, 0, .02)]; s.ekle(sahne.ag('ust', U, [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)] + [(2 * n, i, (i + 1) % n) for i in range(n)]), 'kaldirim', renk=(.95, .94, .98), sert=60, acilim='kutu', boya=carpim(yosun(.7), benek(.3, .8)))
    L = [kutu('h', (R * 1.0 * math.cos(q), R * 1.0 * math.sin(q), .10 + r.uniform(-.02, .03)), (.52, .42, .30), 0, (r.uniform(-3, 3), r.uniform(-3, 3), math.degrees(q) + 90 + r.uniform(-5, 5)), alt=False) for q in (np.arange(15) - 7) / 15 * 4.1]; tasyuz(s, birlestir(L, 'harpusta'), renk=(.60, .58, .63), kenar=None) # doğu (aşağı) yanda korkuluk taşı
    tasyuz(s, kutu('taban', (-.15, .15, .10), (1.25, 2.30, .34), 0, (0, 0, 2), alt=False), renk=(.60, .58, .62)); tasyuz(s, levha_yatik((-.15, .12, .36), (1.02, 2.02, .20), (0, 0, 2)), renk=(.78, .76, .80)); o = levha('bas', yay(.44, 1.18, 1.62, 6), .22, .034); cevir_m(o, (-3, 0, 2), (-.19, 1.36, 0)); tasyuz(s, o, renk=(.72, .70, .75))
    V, F, KR = [], [], []; sap = [] # çiçekler: kırmızı ve beyaz, beşer yapraklı
    for i in range(15):
        x, y = -.18 + r.uniform(-.26, .26), .05 + r.uniform(-.40, .42); k = r.uniform(.075, .11); eg = np.array([r.uniform(-.5, .5), r.uniform(-.7, .1), 1.0]); eg /= np.linalg.norm(eg); u = np.cross(eg, [0, 1.0, 0]); u /= np.linalg.norm(u); w = np.cross(eg, u); c = np.array([x, y, .52 + r.uniform(0, .13)]); b0 = len(V); V.append(c - eg * k * .25)
        for j in range(5): q = j / 5 * 6.2832 + i; V.append(c + (u * math.cos(q) + w * math.sin(q)) * k + eg * k * .30); q += .63; V.append(c + (u * math.cos(q) + w * math.sin(q)) * k * .55)
        F += [(b0, b0 + 1 + j, b0 + 1 + (j + 1) % 10) for j in range(10)]; KR += [(1.27, .10, .14) if i % 3 else (1.27, 1.25, 1.15)] * 10; sap.append(direk('s', c - eg * .02, c + np.array([r.uniform(-.05, .05), -.36, -.07]), .018, .018, kapak=False))
    KR = np.repeat(np.array(KR), 3, axis=0); s.ekle(sahne.ag('cicek', V, F, smooth=False), 'mermer', renk=1, sert=0, boya=lambda P, N: KR, isikf=lambda P, N: .10); s.ekle(birlestir(sap, 'sap'), 'bez', renk=(.16, .30, .14), sert=0); s.ekle(cevir('bag', [(.05, -.05), (.065, 0), (.05, .05)], 5, kapali=True), 'bez', renk=(.75, .60, .35), sert=60); cevir_m(s.p[-1]['o'], (80, 0, 0), (-.18, -.25, .49))
    fener(s, .82, .12, .80, 1.0, y=.75); s.carp_silindir(0, 0, R, -4.2, .02); s.carp_silindir(-.17, 1.38, .42, 0, 1.5, ustu=False, ince=True); s.carp_kutu(-.15, .15, 1.2, 2.2, 0, .46); return s
BH, BD, BN = .56, .82, 5
def basamak():
    """seki basamağı: 6 m uzun, beş kat (0,56 x 0,82 m). Ön kenarı y=0'da, yukarı +y'ye çıkar; ön yüzü -y"""
    s = yeni('basamak'); s.ao_uzak = 1.2; r = np.random.default_rng(5); XS = ([-3.06, -1.5, .9, 3.06], [-3.06, -.4, 1.7, 3.06], [-3.06, -1.9, .2, 3.06], [-3.06, -.9, 1.9, 3.06], [-3.06, -1.4, .7, 3.06])
    for k in range(BN):
        z, y, xs = BH * (k + 1), BD * k, XS[k]; V, F = [], []
        for i in range(len(xs) - 1): # her kat ayrı taşlardan: biraz ileri geri, biraz eğik
            a, b_ = xs[i] + .012, xs[i + 1] - .012; dy, dz, e = r.uniform(-.06, .06), r.uniform(-.045, .035), r.uniform(-.03, .03); 
            if (k, i) in ((1, 2), (3, 0)): dy += .16; dz -= .10
            c = .055; b0 = len(V); V += [(a, y + dy, z - BH - .25), (b_, y + dy, z - BH - .25), (b_, y + dy, z + dz + e - c), (a, y + dy, z + dz - e - c), (b_, y + dy + c, z + dz + e), (a, y + dy + c, z + dz - e), (b_, y + BD + .25, z + dz + e), (a, y + BD + .25, z + dz - e)]; F += [(b0, b0 + 1, b0 + 2, b0 + 3), (b0 + 3, b0 + 2, b0 + 4, b0 + 5), (b0 + 5, b0 + 4, b0 + 6, b0 + 7)]
            if i == 0: F.append((b0, b0 + 3, b0 + 5, b0 + 7))
            if i == len(xs) - 2: F.append((b0 + 1, b0 + 6, b0 + 4, b0 + 2))
        s.ekle(sahne.ag('kat%d' % k, V, F, smooth=False), 'mermer', renk=(.47, .46, .50), sert=60, acilim='kutu', uvk=1.6, uvkay=(k * .31, k * .17), kenar=(.056, 1.4), boya=carpim(yosun(.75, (.70, .92, .62)), benek(.42, .9, k), lambda P, N, z=z: .60 + .40 * ss(z - BH, z - .05, P[:, 2]))); s.carp_kutu(0, y + BD / 2 + .1, 6.1, BD + .2, z - BH - .3, z)
    return s
def duvar_alcak():
    """alçak moloz duvar 4 m x 1 m, üstünde eğri harpuşta"""
    s = yeni('duvar_alcak'); V, F = [], []; r = np.random.default_rng(3); xs = np.linspace(-2.05, 2.05, 6); h = [1.0, .93, 1.02, .97, .86, .95]
    for q, sg in ((-.27, 1), (.27, -1)):
        b0 = len(V)
        for i, x in enumerate(xs): V += [(x, q * 1.15, -1.1), (x, q * 1.05 + r.uniform(-.03, .03), h[i] * .5), (x, q * .92, h[i])]
        F += [tuple([b0 + i * 3 + j, b0 + i * 3 + 3 + j, b0 + i * 3 + 4 + j, b0 + i * 3 + 1 + j][::sg]) for i in range(5) for j in range(2)]
    F += [(0, 1, 2, 20, 19, 18), (15, 33, 34, 35, 17, 16)]; o = duz(sahne.ag('govde', V, F, smooth=False)); s.ekle(o, 'tas', renk=1.27, sert=30, boya=carpim(zemin_kir(.6, .66), yosun(.6, z1=9), benek(.2, .8)))
    L = []
    for i in range(5): x = (xs[i] + xs[i + 1]) / 2; L.append(kutu('h', (x, r.uniform(-.03, .03), (h[i] + h[i + 1]) / 2 + .055), (.80, .74, .17), 0, (r.uniform(-3, 3), math.degrees(math.atan2(h[i] - h[i + 1], .82)), r.uniform(-3, 3)), alt=False))
    tasyuz(s, birlestir(L, 'harpusta'), renk=(.66, .64, .68), kenar=(.05, 1.3)); s.carp_kutu(0, 0, 4.1, .62, -.8, 1.06); return s
def fener_olu():
    s = yeni('fener_olu'); fener(s, 0, .16, .95, 0); demir(s, halka('kulp', (0, 0, .94), .085, .018, 6, 3), sert=60); s.ekle(kutu('tas', (0, 0, .02), (.44, .44, .14), .02, (0, 0, 20), alt=False), 'mermer', renk=TAS, sert=40, boya=yosun(.6)); return s
def mezar_kapi():
    """mezarlık girişi: iki taş ayak, demir kemer, biri kopuk iki demir kanat. Açıklık 5 m, yolu y ekseni"""
    s = yeni('mezar_kapi'); s.ao_uzak = 2.2
    for sx in (-1, 1): x = sx * 3.05; e = 2.5 * sx; s.ekle(cevir_m(kutu('ayak', (0, 0, 1.75), (1.05, 1.05, 4.9), .07, alt=False), (1.2, e * .6, 0), (x, 0, 0)), 'blok', renk=1.27, kenar=(.1, 1.25), boya=carpim(zemin_kir(1.2, .66), yosun(.6, z1=9), benek(.25, 1.0, sx))); tasyuz(s, cevir_m(kutu('dip', (0, 0, .12), (1.40, 1.40, .8), .08, alt=False), (0, 0, 0), (x, 0, 0)), z=.8); tasyuz(s, cevir_m(kutu('bas', (0, 0, 4.26), (1.42, 1.42, .28), .08), (1.2, e * .6, 0), (x, 0, 0)), renk=(.70, .68, .72)); tasyuz(s, cevir_m(cevir('top', [(.42, 4.38), (.24, 4.52), (.24, 4.60), (.46, 4.86), (.50, 5.10), (.38, 5.36), (0, 5.50)], 9), (1.2, e * .6, 0), (x, 0, 0)), renk=(.74, .72, .76), sert=60, kenar=None)
    n = 10; P = [(2.55 * math.cos(i / n * math.pi), 0, 3.55 + 1.75 * math.sin(i / n * math.pi)) for i in range(n + 1)]; P2 = [(2.55 * math.cos(i / n * math.pi) * .86, 0, 3.35 + 1.50 * math.sin(i / n * math.pi)) for i in range(n + 1)]; demir(s, boru('k1', P, .055, 4), sert=70); demir(s, boru('k2', P2, .045, 4), sert=70); demir(s, birlestir([direk('m', P[i], P2[i], .045, .045) for i in range(1, n)] + [direk('z', (0, 0, 4.86), (0, 0, 4.52), .035, .035)], 'cubuk'), sert=20); fener(s, 0, 3.70, 1.15, 0)
    for sx, a, eg in ((-1, 64, 0), (1, -28, 7)): # kanatlar
        L = [(sx * -.18 * 0 + sx * -(.12 + i * .29), 0, 2.35 + .55 * math.sin((i / 7) * math.pi / 2), 0, 0) for i in range(8)]; o = cubuklar(L, .10, kal=.055); r_ = birlestir([direk('r', (0, 0, z), (sx * -2.25, 0, z), .06, .06) for z in (.25, 1.25, 2.12)] + [direk('d', (0, 0, .05), (0, 0, 2.5), .10, .10)], 'r'); q = birlestir([o, r_], 'kanat'); cevir_m(q, (0, eg, 0)); cevir_m(q, (0, 0, a), (sx * 2.42, 0, -.05)); demir(s, q, renk=(.27, .23, .24), sert=20)
        c, k = math.cos(a * RD), math.sin(a * RD); s.carp_kutu(sx * 2.42 + sx * -1.12 * c, sx * -1.12 * k, 2.3, .16, -.2, 2.4, a, ince=True)
    for sx in (-1, 1): s.carp_kutu(sx * 3.05, 0, 1.15, 1.15, -1, 4.45)
    return s
M = dict(adsiz_mezar=adsiz_mezar, mezar1=mezar1, mezar2=mezar2, mezar3=mezar3, mezar4=mezar4, mahzen=mahzen, basamak=basamak, duvar_alcak=duvar_alcak, fener_olu=fener_olu, mezar_kapi=mezar_kapi)
if __name__ == '__main__':
    for a in (sys.argv[1:] or M): M[a]().yaz()
