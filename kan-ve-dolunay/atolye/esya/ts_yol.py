"""Yol ve kamp eşyaları. bl/bin/python ts_yol.py [ad ...]"""
from ts_ortak import *
DEM, ALTIN, AHS, ACIK = (.23, .20, .235), (.62, .44, .20), (1.27, 1.22, 1.18), (1.27, 1.27, 1.27)
bak = lambda f: (lambda P, N: f(P))
def demir(s, o, renk=DEM, **k): k.setdefault('sert', 50); k.setdefault('boya', lambda P, N: 1 + .45 * ss(.2, .9, N[:, 2])); return s.ekle(o, 'bez', renk=renk, **k)
def tahta(s, o, renk=AHS, **k): k.setdefault('boyuna', True); k.setdefault('sert', 30); return s.ekle(o, 'tahta', renk=renk, **k)
def dort(name, prof, merkez=(0, 0), don=45): # dört yüzlü (kare) döndürme: fener gövdesi, külah
    o = cevir(name, [(r * math.sqrt(2), z) for r, z in prof], 4, kapali=True); return cevir_m(o, (0, 0, don), (merkez[0], merkez[1], 0))
def fener(s, x, z0, k=1.0, isik=1.0, y=0.0):
    """asılı ya da duran fener: z0 cam altı. isik 0 = ölü"""
    s.ekle(dort('cam', [(.125 * k, z0), (.185 * k, z0 + .46 * k)], (x, y)), 'mermer', renk=(.16, .15, .17) if isik else (.30, .29, .34), sert=0, isikf=lambda P, N: isik * np.clip(.40 + .75 * np.exp(-((P[:, 2] - z0 - .17 * k) / (.17 * k)) ** 2), 0, 1), agirlik=False)
    demir(s, dort('kulah', [(.265 * k, z0 + .45 * k), (.235 * k, z0 + .50 * k), (.11 * k, z0 + .60 * k), (.055 * k, z0 + .74 * k), (0, z0 + .78 * k)], (x, y)), sert=30); demir(s, dort('dip', [(0, z0 - .09 * k), (.075 * k, z0 - .07 * k), (.155 * k, z0), (.13 * k, z0 + .03 * k)], (x, y)), sert=30); L = []
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): L.append(direk('c', (x + a * .13 * k, y + b * .13 * k, z0), (x + a * .19 * k, y + b * .19 * k, z0 + .47 * k), .038 * k, .038 * k))
    demir(s, birlestir(L, 'cubuk'), sert=20)
def lamba():
    s = yeni('lamba'); s.ekle(kutu('dip', (0, 0, .10), (.52, .52, .62), .06, (0, 0, 9), alt=False), 'kaya', renk=1.25, boya=carpim(yosun(.6), benek(.2, .4)), acilim='kutu', kenar=(.075, 1.25))
    demir(s, cevir('bilezik', [(.17, .40), (.09, .58)], 5, kapali=True), sert=30); demir(s, boru('direk', [(0, 0, .40), (.015, 0, 1.6), (-.01, .01, 2.74)], [.085, .068, .058], 5), sert=75)
    demir(s, boru('kanca', [(-.01, .01, 2.70), (.02, 0, 3.02), (.16, 0, 3.21), (.38, 0, 3.22), (.56, 0, 3.08), (.60, 0, 2.86)], [.060, .055, .050, .044, .038, .030], 4), sert=75); demir(s, boru('destek', [(.03, 0, 2.20), (.22, 0, 2.50), (.20, 0, 3.17)], [.032, .028, .026], 3), sert=75)
    s.ekle(cevir('halka', [(.085, 2.12), (.108, 2.17), (.085, 2.22)], 5, kapali=True), 'bez', renk=ALTIN, sert=70); fener(s, .60, 2.11, 1.0); s.carp_silindir(0, 0, .22, -.3, 3.1, ustu=False, ince=True); return s
def bez_kart(s, ad, en, boy, z, dilim, uc, renk, kenarboya, sutun=2, y=0.0, ruz=1.0, dalga=.05, sira=(0, .34, .70)):
    """asılı kumaş: eteği yarasa kanadı gibi oyuk; iki yüzlü, rüzgârda sallanır"""
    n = dilim * sutun; V, F = [], []
    for j, t in enumerate((*sira, 1)):
        for i in range(n + 1): u = i / n; q = (i % sutun) / sutun; et = boy - uc * math.sin(q * math.pi) ** .8 if sutun > 1 else boy; V.append(((u - .5) * en * (1 + .04 * t), y + dalga * math.sin(u * 9 + j * 1.3) * (.3 + t), z - (boy - uc) * t if j < len(sira) else z - et))
    for j in range(len(sira)):
        for i in range(n): F.append((j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1))
    m = len(V); V += [(a, b + .012, c) for a, b, c in V]; F += [tuple(q + m for q in f[::-1]) for f in F]; rz = lambda V: ruz * np.clip((z - V[:, 2]) / boy, 0, 1) ** 1.3; s.ekle(sahne.ag(ad, V, F), 'bez', renk=renk, sert=None, agirlik=False, boya=kenarboya, ruzgar=rz, uvk=.8); return rz
def flama():
    s = yeni('flama'); L = 3.95; demir(s, boru('direk', [(0, .0, -.3), (.01, 0, 2.0), (0, 0, L)], [.062, .055, .045], 6), sert=70); demir(s, cevir('uc', [(.05, L - .06), (.10, L + .02), (.04, L + .12), (.055, L + .16), (0, L + .46)], 6), renk=ALTIN, sert=40); demir(s, direk('kol', (-.60, -.07, L - .22), (.60, -.07, L - .22), .055), sert=30)
    for x in (-.60, .60): demir(s, cevir_m(cevir('top', [(0, -.07), (.06, 0), (0, .07)], 5), (0, 90, 0), (x, -.07, L - .22)), renk=ALTIN, sert=60)
    z, boy = L - .24, 2.15; kb = lambda P, N: np.where(((P[:, 2] < z - boy + .52))[:, None], np.array([[2.2, .80, 1.0]]), 1.0) * (1 + .25 * np.sin(P[:, 0] * 10))[:, None]; rz = bez_kart(s, 'bez', 1.02, boy, z, 5, .30, (.17, .085, .125), kb, y=-.10); V, F = [], [] # ortada düz altın yuvarlak: dolunay
    for yy, yon in ((-.165, 1), (-.02, -1)): b = len(V); V += [(.27 * math.cos(i / 10 * 6.283), yy, z - .78 + .27 * math.sin(i / 10 * 6.283)) for i in range(10)]; F.append(tuple(b + i for i in range(10))[::yon])
    s.ekle(sahne.ag('ay', V, F, smooth=False), 'mermer', renk=(.42, .25, .09), sert=0, ruzgar=rz, uvk=.5, isik=.20); s.carp_silindir(0, 0, .12, -.3, L, ustu=False, ince=True); return s
def flama_kurt():
    """kurt toprağının sancağı: çemberde gerili post, üç pençe izi, sarkan kürk şeritleri, kemik boncuklar"""
    s = yeni('flama_kurt'); tahta(s, boru('direk', [(0, .06, -.3), (.05, .07, 1.3), (-.03, .05, 2.6), (.03, .06, 4.1)], [.075, .066, .058, .035], 5), sert=70); zc, R = 3.05, .56; s.ekle(halka('cember', (0, -.03, zc), R, .040, 12, 4), 'tahta', renk=ACIK, sert=60)
    r = np.random.default_rng(4); V = [(0, -.05, zc)] + [((R - .04) * (1 - .10 * (i % 2)) * math.cos(i / 14 * 6.283), -.03, zc + (R - .04) * (1 - .10 * (i % 2)) * math.sin(i / 14 * 6.283)) for i in range(14)]; F = [(0, 1 + (i + 1) % 14, 1 + i) for i in range(14)]; m = len(V); V += [(a, b + .02, c) for a, b, c in V]; F = [f[::-1] for f in F] + [tuple(q + m for q in f) for f in F]; s.ekle(sahne.ag('post', V, F, smooth=False), 'bez', renk=(.66, .57, .45), sert=0, boya=lambda P, N: .72 + .5 * ss(.5, 0, np.hypot(P[:, 0], P[:, 2] - zc)))
    V, F = [], []
    for y0, yon in ((-.075, 1), (.012, -1)):
        for i in range(3): x = (i - 1) * .21; b = len(V); V += [(x + dx, y0, zc + dz) for dx, dz in ((.17, .33), (.11, .10), (-.02, -.18), (-.14, -.34), (-.07, -.10), (.05, .15))]; F += [tuple(b + q for q in f)[::-yon] for f in ((0, 1, 5), (1, 2, 4, 5), (2, 3, 4))]
    s.ekle(sahne.ag('iz', V, F, smooth=False), 'mermer', renk=.2, sert=0, isik=.85); z0 = zc - R + .10; rz = lambda V: .9 * np.clip((z0 - V[:, 2]) / 1.5, 0, 1); V, F = [], []
    for i in range(5):
        x, L, w = (i - 2) * .19, (1.02, 1.36, 1.62, 1.28, .92)[i], .15; z1 = z0 - .02 - .10 * abs(i - 2) + .16 * (abs(i - 2) == 2); b = len(V)
        for j, (t, k) in enumerate(((0, .8), (.35, 1.1), (.72, .85), (1, .12))): V += [(x + r.uniform(-.02, .02) - w / 2 * k, -.04 - .03 * (i % 2), z1 - L * t), (x + r.uniform(-.02, .02) + w / 2 * k, -.04 - .03 * (i % 2), z1 - L * t)]
        F += [(b + j * 2, b + j * 2 + 2, b + j * 2 + 3, b + j * 2 + 1) for j in range(3)]
    m = len(V); V += [(a, q + .02, c) for a, q, c in V]; F += [tuple(q + m for q in f[::-1]) for f in F]; s.ekle(sahne.ag('kurk', V, F), 'saz', renk=(1.27, 1.27, 1.27), sert=None, agirlik=False, ruzgar=rz, uvk=.6, boya=lambda P, N: np.array([1.0, 1.15, 1.9]) * (.8 + .5 * (np.sin(P[:, 0] * 31) > 0))[:, None]); L = []
    for i in range(4): L.append(cevir_m(cevir('boncuk', [(0, -.07), (.048, 0), (0, .07)], 5), (0, 0, 0), ((i - 1.5) * .20, -.09, z0 - .20 - .12 * (i % 2))))
    s.ekle(birlestir(L, 'boncuk'), 'mermer', renk=(1.2, 1.12, .95), sert=60, ruzgar=rz); s.carp_silindir(0, .06, .12, -.3, 3.9, ustu=False, ince=True); return s
def cit_ahsap():
    s = yeni('cit_ahsap'); r = np.random.default_rng(2); L = [direk('d', (x, .02, -.45), (x + r.uniform(-.07, .07), r.uniform(-.09, .09), h), .16, .14, uc=.82, don=r.uniform(-9, 9)) for x, h in ((-1.88, 1.22), (-.62, 1.10), (.66, 1.30), (1.90, 1.12))]; s.ekle(birlestir(L, 'direk'), 'tahta', boyuna=False, renk=ACIK, sert=20, acilim='kutu', boya=carpim(zemin_kir(.35, .7), lambda P, N: 1 + .3 * ss(.5, .95, N[:, 2])))
    L = [direk('k', (-2.06, -.09, .92), (.72, -.11, 1.00), .06, .17, bol=2, egrilik=.05), direk('k', (.52, -.13, .96), (2.08, -.09, .86), .06, .16), direk('k', (-2.05, -.09, .48), (2.06, -.10, .42), .06, .17, bol=2, egrilik=-.05), direk('k', (-.70, -.15, .30), (1.35, -.17, .72), .05, .13)]; tahta(s, birlestir(L, 'kusak'), renk=ACIK, sert=20, boyuna=False, boya=lambda P, N: 1 + .25 * ss(.5, .95, N[:, 2])); s.carp_kutu(0, -.05, 4.1, .28, -.3, 1.02, ince=True); return s
def cubuklar(L, z0=0.0, tepe=1.2, kal=.045):
    """demir parmaklık: üç yüzlü çubuk + sivri uç (altı kapaksız)"""
    V, F = [], []; A = [(math.cos(q) * .72, math.sin(q) * .72) for q in (-1.571, .5236, 2.618)]
    for x, y, h, ex, ey in L:
        b = len(V)
        for z, g, w in ((z0, 1, 0), (h - .14, 1, 1), (h - .12, 2.0, 1)): V += [(x + ex * w + a * kal * g, y + ey * w + c * kal * g, z) for a, c in A]
        V.append((x + ex * 1.1, y + ey * 1.1, h + .05)); F += [(b + j, b + (j + 1) % 3, b + 3 + (j + 1) % 3, b + 3 + j) for j in range(3)] + [(b + 6 + j, b + 6 + (j + 1) % 3, b + 9) for j in range(3)]
    return sahne.ag('cubuk', V, F, smooth=False)
def cit_demir():
    s = yeni('cit_demir'); r = np.random.default_rng(6); L = [(-1.17 + i * .335, 0, 1.12 + .05 * math.sin(i * 2.1), 0 if i != 5 else .11, 0 if i != 5 else -.12) for i in range(8)]; d = (.26, .225, .245); demir(s, cubuklar(L, -.25), renk=d, sert=20)
    for z in (.26, .92): demir(s, direk('r', (-1.5, 0, z), (1.5, 0, z), .055, .05), renk=d, sert=20)
    for x in (-1.5,): demir(s, direk('p', (x, 0, -.35), (x, 0, 1.24), .10, .10), renk=d, sert=20); demir(s, cevir_m(cevir('top', [(.03, -.02), (.09, .08), (0, .19)], 4, kapali=True), (0, 0, 0), (x, 0, 1.24)), renk=(.45, .30, .22), sert=60)
    s.carp_kutu(0, 0, 3.05, .16, -.3, 1.14, ince=True); return s
def sandik():
    s = yeni('sandik'); a = .92; s.ekle(kutu('ic', (0, 0, a / 2), (a - .08, a - .08, a - .06), 0, alt=False), 'tahta', renk=(1.0, .95, .92), sert=20, boya=zemin_kir(.3, .75)); L = []
    for x in (-1, 1):
        for y in (-1, 1): L.append(kutu('d', (x * (a / 2 - .055), y * (a / 2 - .055), a / 2), (.13, .13, a), 0, alt=False))
        L += [kutu('u', (0, x * (a / 2 - .03), a - .07), (a - .2, .09, .15), 0, alt=False), kutu('u', (x * (a / 2 - .03), 0, a - .07), (.09, a - .2, .15), 0, alt=False)]
    L += [direk('c', (-.33, -(a / 2 - .02), .10), (.33, -(a / 2 - .02), .80), .05, .13), direk('c', (.33, a / 2 - .02, .10), (-.33, a / 2 - .02, .80), .05, .13)]; tahta(s, birlestir(L, 'cerceve'), renk=ACIK, sert=20, boyuna=False, boya=carpim(zemin_kir(.3, .75), lambda P, N: 1 + .25 * ss(.5, .95, N[:, 2]))); s.carp_kutu(0, 0, a, a, -.2, a); return s
def fici():
    s = yeni('fici'); H = 1.08; p = [(.33, 0), (.41, .27), (.435, .54), (.41, .81), (.335, H), (.29, H), (.285, H - .06)]; s.ekle(cevir('govde', p, 11), 'tahta', renk=(1.27, 1.16, 1.08), sert=40, acilim=('silindir', .52), boya=carpim(zemin_kir(.35, .72), lambda P, N: 1 - .35 * (N[:, 2] > .9)))
    for z, R in ((.16, .382), (.42, .434), (.70, .431), (.95, .379)): s.ekle(cevir('cember', [(R + .012, z - .05), (R + .020, z + .05)], 11, kapali=True), 'bez', renk=(.34, .28, .29), sert=70, boya=lambda P, N: 1 + .2 * np.sin(P[:, 0] * 14))
    s.carp_silindir(0, 0, .43, -.2, H); return s
def kup():
    s = yeni('kup'); p = [(.17, 0), (.30, .16), (.415, .42), (.42, .62), (.33, .84), (.19, .96), (.17, 1.03), (.235, 1.10), (.215, 1.13), (.14, 1.06)]; s.ekle(cevir('govde', p, 11), 'bez', renk=(.60, .275, .165), sert=60, uvk=1.4, boya=carpim(zemin_kir(.4, .62), lambda P, N: np.where((abs(P[:, 2] - .70) < .10)[:, None], np.array([[1.5, 1.7, 1.7]]), 1.0) * (1 - .75 * (P[:, 2] > 1.0) * (N[:, 2] > .6) * (np.hypot(P[:, 0], P[:, 1]) < .19))[:, None]))
    for a in (0, 180): c = math.cos(a * RD); s.ekle(boru('kulp', [(c * .19, 0, .97), (c * .36, 0, .98), (c * .42, 0, .86), (c * .35, 0, .76)], .035, 4), 'bez', renk=(.50, .23, .14), sert=70)
    s.carp_silindir(0, 0, .42, -.2, 1.1); return s
def araba():
    """yolda kalmış kırık araba: bir teker yerinde, öteki sökülüp yaslanmış, kasa yana yatık"""
    s = yeni('araba'); R = .78; L = []; r = np.random.default_rng(3)
    for i in range(6): L.append(kutu('t', (-.55 + i * .22 + r.uniform(-.01, .01), r.uniform(-.06, .06), 0), (.205, 2.5 + r.uniform(-.15, .15), .06), 0, (0, 0, r.uniform(-1, 1))))
    for y in (-.95, 0, .95): L.append(kutu('a', (0, y, -.09), (1.42, .13, .12)))
    for x in (-.62, .62):
        for y in (-1.05, -.35, .35, 1.05): L.append(direk('k', (x, y, -.05), (x * 1.13, y, .62 + r.uniform(-.06, .06)), .07, .07))
        L += [direk('y', (x * 1.10, -1.24, .50), (x * 1.10, 1.2, .52), .05, .15), direk('y', (x * 1.05, -1.2, .24), (x * 1.05, 1.24, .22), .05, .13)]
    for x in (-.42, .42): L.append(direk('ok', (x, -1.1, -.10), (x * .55, -3.0, .02), .10, .10, bol=2, egrilik=.10))
    L.append(direk('dingil', (-.82, .15, -.20), (.86, .15, -.20), .12, .12)); k = birlestir(L, 'kasa'); cevir_m(k, (7, 17, 0), (0, 0, .74)); tahta(s, k, renk=ACIK, sert=20, boyuna=False, acilim='kutu', boya=carpim(zemin_kir(.4, .75), benek(.3, .9), lambda P, N: 1 + .22 * ss(.5, .95, N[:, 2]))); t = tekerlek('t1', R, .12, .13, 12, 6, .16); cevir_m(t, (0, 0, 90)); cevir_m(t, (0, 9, 0), (-.93, .15, .82)); tahta(s, t, sert=20, boyuna=False, acilim='kutu', boya=zemin_kir(.4, .7)); t = tekerlek('t2', R, .12, .13, 12, 6, .16); cevir_m(t, (0, 0, 90)); cevir_m(t, (0, -27, 24), (1.28, -.45, .68)); tahta(s, t, sert=20, boyuna=False, acilim='kutu', boya=zemin_kir(.4, .7))
    for i, (x, y, z, a) in enumerate(((.62, .55, .42, 20), (.30, .95, .50, 80))): o = yontu('cuval', (.52, .74, .42), (x, y, z), 60 + i, 7, (0, 14, a), pah=.05, dar=.7); s.ekle(o, 'bez', renk=(.46, .37, .24), sert=70, boya=zemin_kir(.5, .7))
    s.carp_kutu(0, 0, 1.7, 2.6, -.2, 1.25); s.carp_kutu(1.2, -.45, .5, 1.3, -.2, 1.3, 24, ustu=False); return s
def sira():
    s = yeni('sira'); s.ekle(kutu('oturak', (0, 0, .50), (1.95, .50, .13), .03, (1.5, 1.5, 0)), 'tahta', renk=ACIK, sert=50, kenar=(.045, 1.35), boya=benek(.2, .5), uvkay=(.1, .13))
    for x in (-.66, .68): s.ekle(kutu('ayak', (x, .01, .18), (.30, .44, .56), .045, (0, 0, x * 9), alt=False), 'kaya', renk=1.27, sert=50, kenar=(.06, 1.25), acilim='kutu', boya=carpim(yosun(.6), zemin_kir(.3, .72)))
    s.carp_kutu(0, 0, 1.95, .5, -.2, .56); return s
def mil_tasi():
    """yol taşı: kısa sütun, üstünde düz yuvarlak ay kabartması (yazı yok), hafif ışır"""
    s = yeni('mil_tasi'); s.ekle(kutu('dip', (0, 0, .08), (.78, .74, .46), .06, (0, 0, 7), alt=False), 'kaya', renk=1.27, kenar=(.08, 1.25), acilim='kutu', boya=carpim(yosun(.7), benek(.25, .4))); g = cevir('govde', [(.265, .20), (.25, .70), (.235, 1.16), (.31, 1.22), (.325, 1.33), (.27, 1.42), (.13, 1.50), (0, 1.53)], 10, kapali=True); cevir_m(g, (2.5, -3, 0)); s.ekle(g, 'mermer', renk=(.42, .41, .44), sert=35, acilim=('silindir', .28), boya=carpim(zemin_kir(.7, .6, .2), yosun(.6, z1=9), benek(.3, .35)))
    o = cevir_m(cevir('ay', [(.165, 0), (.15, .035), (0, .04)], 12, kapali=True), (90, 0, 0), (.03, -.232, .86)); cevir_m(o, (2.5, -3, 0)); s.ekle(o, 'mermer', renk=.35, sert=40, isikf=lambda P, N: .22 + .45 * (N[:, 1] < -.8)); s.carp_silindir(0, 0, .36, -.2, 1.5); return s
def kafes():
    """kafesli tutsak arabası: dört teker, demir parmaklık, tahta çatı"""
    s = yeni('kafes'); L = [kutu('d', (-.70 + i * .28, 0, .84), (.265, 2.9, .09)) for i in range(6)] + [kutu('u', (0, y, 2.66), (1.86, .34, .08), 0, (0, 0, 0)) for y in np.linspace(-1.22, 1.22, 7)] + [kutu('k', (x, 0, z), (.13, 3.0, .16)) for x in (-.80, .80) for z in (.80, 2.56)] + [kutu('k', (0, y, z), (1.6, .13, .16)) for y in (-1.44, 1.44) for z in (.80, 2.56)] + [kutu('p', (x, y, 1.70), (.14, .14, 1.66)) for x in (-.80, .80) for y in (-1.43, 1.43)] + [direk('ok', (x, -1.4, .70), (x * .6, -3.3, .42), .11, .11) for x in (-.40, .40)] + [direk('ok', (-.62, -3.12, .46), (.62, -3.12, .46), .10, .10)]
    tahta(s, birlestir(L, 'kasa'), renk=(1.27, 1.16, 1.10), sert=20, boyuna=False, acilim='kutu', boya=carpim(zemin_kir(1.0, .72), benek(.25, .8), lambda P, N: 1 + .28 * ss(.5, .95, N[:, 2]))); B = []
    for x in (-.80, .80): B += [(x, y, 2.62, 0, 0) for y in np.linspace(-1.14, 1.14, 7)]
    for y in (-1.43, 1.43): B += [(x, y, 2.62, 0, 0) for x in (-.40, 0, .40)]
    demir(s, cubuklar(B, .84, kal=.06), renk=(.30, .25, .27), sert=20)
    for z in (1.72,): demir(s, birlestir([direk('h', (-.82, -1.46, z), (.82, -1.46, z), .05, .10), direk('h', (-.82, 1.46, z), (.82, 1.46, z), .05, .10), direk('h', (-.82, -1.46, z), (-.82, 1.46, z), .05, .10), direk('h', (.82, -1.46, z), (.82, 1.46, z), .05, .10)], 'kusak'), renk=(.30, .25, .27), sert=20)
    for x in (-1.02, 1.02):
        for y in (-.98, .98): t = tekerlek('t', .56, .11, .11, 10, 5, .13); cevir_m(t, (0, 0, 90)); cevir_m(t, (0, 0, 0), (x, y, .56)); tahta(s, t, sert=20, boyuna=False, acilim='kutu', boya=zemin_kir(.35, .7), detay=False)
    demir(s, birlestir([direk('m', (-1.1, y, .56), (1.1, y, .56), .10, .10) for y in (-.98, .98)], 'mil'), sert=20); s.ekle(sahne.ag('ic', [(-.7, -1.35, .90), (.7, -1.35, .90), (.7, 1.35, .90), (-.7, 1.35, .90)], [(0, 1, 2, 3)], smooth=False), 'saz', renk=(1.1, 1.0, .9), sert=0); s.carp_kutu(0, 0, 1.9, 3.0, 0, 2.7); return s
def cadir():
    """kamp çadırı: dik etekli, tek direkli, sarkık külahlı; saçağı dişli, kapısı aralık ve içi ışıklı"""
    s = yeni('cadir'); n = 12; r = np.random.default_rng(9); V, F = [], []; H = 3.45; Rk = [(1.98, -.12), (1.90, .55), (1.86, 1.22)]; at = lambda i: (i + .5) / n * 2 * math.pi - math.pi / 2
    for k, (R, z) in enumerate(Rk):
        for i in range(n): q = 1 if i % 2 == 0 else .955; V.append((R * q * math.cos(at(i)), R * q * math.sin(at(i)), z))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(2) for i in range(n - 1)]; pan = lambda P, N: np.repeat(np.where((np.floor((np.arctan2(*(P.reshape(-1, 3, 3).mean(1)[:, [1, 0]].T)) + math.pi / 2) / (2 * math.pi) * n - .5) % 2 == 0)[:, None], np.array([[1.0, 1.0, 1.0]]), np.array([[.70, .55, .60]])), 3, axis=0)
    s.ekle(sahne.ag('duvar', V, F), 'bez', renk=(.60, .47, .37), sert=50, agirlik=False, boya=carpim(zemin_kir(.8, .60), pan), uvk=.8, acilim=('silindir', 1.9)); V, F = [], []; Rk = [(2.16, 1.14), (1.62, 1.62), (1.02, 2.16), (.50, 2.76), (.07, H)]
    for k, (R, z) in enumerate(Rk):
        for i in range(n): q = 1 if i % 2 == 0 else (1 - .07 * (0 < k < 4)); V.append((R * q * math.cos(at(i)), R * q * math.sin(at(i)), z + (.05 * r.uniform(-1, 1) if 0 < k < 4 else 0) - (.05 if i % 2 and 0 < k < 4 else 0)))
    F = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(4) for i in range(n)]; s.ekle(sahne.ag('dam', V, F), 'bez', renk=(.64, .50, .39), sert=50, agirlik=False, boya=carpim(pan, lambda P, N: .80 + .32 * ss(1.1, 3.2, P[:, 2])), uvk=.8, acilim=('silindir', 1.3))
    V, F = [], [] # saçak: aşağı bakan dişler
    for i in range(n * 2): a0, a1 = [(j / (n * 2)) * 2 * math.pi - math.pi / 2 + math.pi / n for j in (i, i + 1)]; am = (a0 + a1) / 2; k0, k1 = [2.17 * (1 if abs(((a + math.pi / 2) / (2 * math.pi) * n - .5) % 1 - .5) > .25 else .985) for a in (a0, a1)]; b_ = len(V); V += [(k0 * math.cos(a0), k0 * math.sin(a0), 1.16), (k1 * math.cos(a1), k1 * math.sin(a1), 1.16), (2.20 * math.cos(a1), 2.20 * math.sin(a1), .98), (2.21 * math.cos(am), 2.21 * math.sin(am), .74), (2.20 * math.cos(a0), 2.20 * math.sin(a0), .98)]; F.append((b_ + 1, b_, b_ + 4, b_ + 3, b_ + 2)[::-1])
    s.ekle(sahne.ag('sacak', V, F, smooth=False), 'bez', renk=(.40, .13, .13), sert=0, boya=lambda P, N: .8 + .5 * ss(1.0, .75, P[:, 2]))
    p = lambda R, a, z: (R * math.cos(a), R * math.sin(a), z); a0, a1 = at(n - 1), at(n); s.ekle(sahne.ag('ic', [p(1.66, a0, -.1), p(1.66, a1, -.1), p(1.66, a1, 1.3), p(1.66, a0, 1.3)], [(0, 1, 2, 3)], smooth=False), 'mermer', renk=(.10, .08, .09), sert=0, isikf=lambda P, N: .55 * ss(1.4, -.1, P[:, 2]) + .10)
    V = [p(1.94, a0, -.1), p(1.90, a0, 1.22), (-.62, -2.02, 1.18), (-1.02, -2.28, -.05), p(1.94, a1, -.1), p(1.90, a1, 1.22), (.60, -2.00, 1.18), (.88, -2.30, -.05)]; s.ekle(sahne.ag('kanat', V, [(0, 1, 2, 3), (3, 2, 1, 0), (7, 6, 5, 4), (4, 5, 6, 7)], smooth=False), 'bez', renk=(.72, .54, .42), sert=0)
    s.ekle(cevir('tepe', [(.075, H - .06), (.13, H + .08), (.05, H + .20), (.035, H + .26), (0, H + .62)], 6), 'bez', renk=ALTIN, sert=50); L = []
    for q in (.35, 1.3, 2.2, 3.3, 4.05, 5.3): L += [direk('kz', (2.95 * math.cos(q), 2.95 * math.sin(q), -.15), (3.02 * math.cos(q), 3.02 * math.sin(q), .32), .08, .08), direk('ip', (2.98 * math.cos(q), 2.98 * math.sin(q), .22), (2.12 * math.cos(q), 2.12 * math.sin(q), 1.16), .026, .026)]
    s.ekle(birlestir(L, 'ip'), 'tahta', renk=ACIK, sert=20); s.carp_silindir(0, 0, 1.92, -.2, 1.3); s.carp_silindir(0, 0, 1.2, 1.2, 2.1); s.carp_silindir(0, 0, .55, 2.0, 3.0); return s
def ocak():
    s = yeni('ocak'); r = np.random.default_rng(7); L = []
    for i in range(8): a = i / 8 * 2 * math.pi + r.uniform(-.1, .1); L.append(yontu('t', (.34, .28, .30), (.66 * math.cos(a), .66 * math.sin(a), .06), i + 3, 3, (r.uniform(-15, 15), r.uniform(-15, 15), math.degrees(a)), pah=0, altsil=-.12))
    s.ekle(birlestir(L, 'taslar'), 'kaya', renk=1.27, sert=20, acilim='kutu', boya=carpim(benek(.3, .4), lambda P, N: 1 - .5 * ss(.62, .4, np.hypot(P[:, 0], P[:, 1])))); L = [direk('o', (.52 * math.cos(q), .52 * math.sin(q), .02), (-.16 * math.cos(q), -.16 * math.sin(q), .50 + .05 * i), .13, .13, uc=.7, don=20 * i) for i, q in enumerate((.4, 1.7, 3.0, 4.2, 5.4))]
    s.ekle(birlestir(L, 'odun'), 'kabuk', renk=(.9, .8, .8), sert=20, acilim='kutu', isikf=lambda P, N: .8 * np.exp(-((P[:, 2] - .22) / .12) ** 2) * ss(.45, .15, np.hypot(P[:, 0], P[:, 1]))); V = [(0, 0, .12)] + [(.50 * math.cos(i / 9 * 6.283), .50 * math.sin(i / 9 * 6.283), .02) for i in range(9)]; s.ekle(sahne.ag('kor', V, [(0, 1 + i, 1 + (i + 1) % 9) for i in range(9)], smooth=False), 'mermer', renk=(.12, .10, .10), sert=0, isikf=lambda P, N: .75 * ss(.5, .1, np.hypot(P[:, 0], P[:, 1]))); return s
M = dict(lamba=lamba, flama=flama, flama_kurt=flama_kurt, cit_ahsap=cit_ahsap, cit_demir=cit_demir, sandik=sandik, fici=fici, kup=kup, araba=araba, sira=sira, mil_tasi=mil_tasi, kafes=kafes, cadir=cadir, ocak=ocak)
if __name__ == '__main__':
    for a in (sys.argv[1:] or M): M[a]().yaz()
