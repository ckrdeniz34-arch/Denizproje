"""Kızılkale: kayalığın tepesindeki kale. Çıktı: kizilkale (yakın + orta), kizilkale_uzak (siluet, köprü dahil).
Model merkezi dünyada (0, 56, -400). Düzey 0 yakın, 1 orta, 2 siluet. Çalıştır: bl/bin/python kuzey/kizilkale.py [taslak]"""
import sys, math; sys.path[:0] = ['kuzey', 'bl_lib']
import numpy as np, sahne; from kit import *; import arz
TASLAK = 'taslak' in sys.argv; sahne.temiz(); M = Model('kizilkale'); M.siluet = 2
W = lambda x, z: (x, -(z + 400))                           # dünya (x, z) -> model (x, y)
yer = lambda x, y: float(arz.y(x, -y - 400)) - 56          # arazinin model kotu
R3 = (0, 1, 2)
# renkler: soğuk arduvaz duvar, koyu mor-lacivert çatı, kemik rengi süs, eski altın
DUV, DUV2, SUS, KOYU = (1.16, 1.13, 1.26), (1.02, .99, 1.12), (1.27, 1.24, 1.24), (.70, .68, .80)
CATI, ALT = (1.10, .92, 1.22), (1.2, 1.1, 1.0)
M.esle[('blok', SUS)] = ('mermer', (.78, .70, .76))   # süsler kemik rengi: karanlık duvarda biçimi okutur
def pencere(x, y, z, a, w, h, lv=0, tam=True, isik=1.0, hr=None, es=.22):
    """ışıklı sivri pencere: a = baktığı yön (derece, 0 = güney/-y)"""
    hr = w * .85 if hr is None else hr; hs = max(.2, h - hr); g = lambda m: kay(don(m, a), x, y, z)
    if lv == 0:
        M.koy(g(cam(w, hs, hr, 4, -.04)), 'cam', 1, 0, isik, 0)
        if tam: M.koy(g(soge(0, w / 2, 0, hs, hr, 4, w * .20 + .10, es, 0, True, True)), 'blok', SUS, 0); M.koy(g(kutu(0, -es * .6, -.30, 0, w * 1.55, es * 1.9, alt=True)), 'blok', SUS, 0)
        else: M.koy(g(soge(0, w / 2, 0, hs, hr, 2, w * .22 + .08, es, 0, False, True)), 'blok', SUS, 0)
    elif lv == 1: M.koy(g(cam(w * 1.12, hs, hr, 2, -.10)), 'cam', 1, 1, isik, 0)
    else: M.koy(g(cam(w * 1.7, h * 1.0, 0, 1, -.25)), 'cam', 0.0, 2, isik, 0)
def kulah(x, y, z, r, h, seg, lv, renk=CATI, eg=(0, 0), sacak=1.16, sivri=True, kat='padavra'):
    """çan etekli sivri külah + alem çubuğu (sade top ve diken)"""
    pr = {0: [(r * .96, z - .5), (r * sacak, z - .2), (r * .82, z + h * .15), (r * .47, z + h * .46), (r * .17, z + h * .81), (.05, z + h)], 1: [(r * sacak, z - .2), (r * .78, z + h * .16), (r * .40, z + h * .55), (.05, z + h)], 2: [(r * sacak, z - .3), (r * .74, z + h * .18), (r * .38, z + h * .55), (.05, z + h)]}[lv]
    b = lambda zz: ((zz - z) / h * eg[0], (zz - z) / h * eg[1]); M.koy(torna(pr, seg, x, y, .5, uv=False, bel=b), kat, renk, lv, sert=40 if seg > 8 else 30)
    if sivri:
        X, Y = x + eg[0], y + eg[1]; s = r / 4
        if lv == 0: M.koy(torna([(.10 * s + .05, z + h - .5), (.32 * s + .08, z + h + .3), (.08 * s + .04, z + h + .9), (.02, z + h + 2.2 + 1.2 * s)], 5, X, Y, uv=False), 'altin', ALT, 0, sert=None)
        else: M.koy(torna([(.16 * s + .06 + .06 * lv, z + h - .8), (.02, z + h + 2.2 + 1.2 * s)], 3 if lv == 2 else 4, X, Y, uv=False), 'altin', ALT, lv)
def kule(x, z, r, h, kh, z0=-6, yonler=(180, 0, 90), eg=(0, 0), tohum=0, pen=((.30, 0), (.52, 1), (.72, 2)), gal=7, cat=2, carp=True, balkon=None):
    """yuvarlak kule: şevli dip, silme, konsollu galeri, külah. pen: (yükseklik oranı, yön sırası)"""
    X, Y = W(x, z); bel = lambda zz: (eg[0] * max(0, zz / h) ** 1.6, eg[1] * max(0, zz / h) ** 1.6); ex, ey = bel(h); g = h - 3.4
    P0 = [(r * 1.42, z0), (r * 1.12, 2.4), (r * 1.0, 4.0), (r * .97, h * .40), (r * .97 + .24, h * .40 + .15), (r * .97 + .24, h * .40 + .6), (r * .95, h * .40 + .75), (r * .91, g - 1.6)]
    UST = [(r * .91, g - 1.6), (r * 1.20, g), (r * 1.24, g + .5), (r * 1.16, g + .6), (r * 1.16, h - .35), (r * 1.28, h)]
    M.koy(torna(P0, 14, X, Y, uv=True, bel=bel), 'blok', DUV, 0, sert=40); M.koy(torna(UST, 14, X, Y, uv=True, bel=bel), 'blok', DUV, 0, sert=30)
    M.koy(torna([(r * 1.34, z0), (r * 1.06, 3.2), (r * .97, h * .5), (r * .91, g - 1.6), (r * 1.20, g + .3), (r * 1.20, h)], 9, X, Y, uv=True, bel=bel), 'blok', DUV, 1, sert=50)
    M.koy(torna([(r * 1.25, z0 + 4), (r * .94, g - 1.6), (r * 1.22, g + .3), (r * 1.22, h)], 8, X, Y, uv=False, bel=bel), 'blok', DUV, 2, sert=60)
    for lv, sg in ((0, 14), (1, 9), (2, 8)): kulah(X + ex, Y + ey, h, r * 1.22, kh, sg, lv, eg=(eg[0] * .6 + .02 * kh * (tohum % 3 - 1), eg[1] * .6))
    # galeri açıklıkları: bazıları ışıklı, ötekiler karanlık oyuk
    for i in range(gal):
        a = 360 / gal * (i + .5); c, s = math.sin(math.radians(a)), -math.cos(math.radians(a)); q = r * 1.16 * math.cos(PI / 14) + .02; px, py = X + ex + c * q, Y + ey + s * q; li = (i * 5 + tohum) % 3 != 0; ww = min(1.25, r * .34)
        if li: M.koy(kay(don(cam(ww, 1.2, .9, 2, -.03), a), px, py, g + .75), 'cam', 1, 0, 1.0, 0)
        else: M.koy(kay(don(cam(ww, 1.2, .8, 2, -.03), a), px, py, g + .75), 'demir', .5, 0, sert=0)
        if li and i % 2 == 0: pencere(px, py, g + .6, a, ww * 1.1, 2.1, 1)
    # gövde pencereleri
    for t, yi in pen:
        a = yonler[yi % len(yonler)]; zz = h * t; rr = (r * (.985 - .05 * t)); c, s = math.sin(math.radians(a)), -math.cos(math.radians(a)); bx, by = bel(zz); q = rr * math.cos(PI / 14)
        pencere(X + bx + c * q, Y + by + s * q, zz, a, .95, 2.7, 0, True); pencere(X + bx + c * q, Y + by + s * q, zz, a, 1.1, 2.7, 1); pencere(X + bx + c * rr * .92, Y + by + s * rr * .92, zz, a, 1.0, 2.6, 2)
    for i in range(cat): # külah pencereleri
        a = yonler[i % len(yonler)] + 20 * i; c, s = math.sin(math.radians(a)), -math.cos(math.radians(a)); rr = r * 1.22 * .74; px, py = X + ex + c * rr, Y + ey + s * rr; zz = h + kh * .15
        M.koy(kay(don(topla(kutu(0, .55, 0, 1.25, 1.0, 1.3), profil([(-.25, 1.2), (1.25, 1.2), (1.25, 2.3), (-.25, 1.9)], .02)), a), px, py, zz), 'blok', DUV2, 0); M.koy(kay(don(Ag([(-.72, -.25, 1.15), (.72, -.25, 1.15), (0, -.25, 2.25), (0, 1.5, 2.45), (-.72, 1.2, 1.15), (.72, 1.2, 1.15)], [(0, 1, 2), (1, 5, 3, 2), (4, 0, 2, 3)]), a), px, py, zz), 'padavra', CATI, 0); M.koy(kay(don(cam(.6, .7, .4, 2, -.13), a), px, py, zz + .15), 'cam', 1, 0, 1.0, 0)
    if carp:
        M.carp.carp_silindir(X + ex * .5, Y + ey * .5, r * 1.02, z0, g); M.carp.carp_silindir(X + ex, Y + ey, r * 1.24, g, h + .2)
        for k in (.70, .42, .18): M.carp.carp_silindir(X + ex, Y + ey, r * 1.22 * k, h, h + kh * (1 - k) * .86)
    return X + ex, Y + ey
def dis_duvar(noktalar, h=9.0, z0=-9, kal=2.4, ic=0.0, maz=True):
    """surlar: noktalar arası düz parçalar, dış yüz sağda (güneyden batıya saat yönünde gidilir)"""
    for (x0, z_0), (x1, z_1) in zip(noktalar[:-1], noktalar[1:]):
        p, q = np.array(W(x0, z_0)), np.array(W(x1, z_1)); d = q - p; L = float(np.hypot(*d)); a = math.degrees(math.atan2(d[1], d[0])); g = lambda m: kay(don(m, a), p[0], p[1])
        # yerel: x boyunca, dış yüz -y
        M.koy(g(direk(L, kal, [(z0, .9), (-1, .35), (0, .3), (.5, 0), (h - 1.7, 0), (h - 1.2, .35), (h - .1, .35)], 0, False, True, L / 2, 0, 0, 3.6) if False else sur(L, kal, z0, h)), 'blok', DUV, 0)
        M.koy(g(sur1(L, kal, z0, h)), 'blok', DUV, 1); M.koy(g(sur1(L, kal, z0 + 3, h + .7)), 'blok', DUV, 2)
        M.koy(g(mazgal(L, 1.7, 1.25, 1.7, .62, -1, -kal / 2 - .05, h - .1)), 'blok', DUV2, 0); M.koy(g(mazgal(L, 2.8, 2.1, 1.7, .62, -1, -kal / 2 - .05, h - .1)), 'blok', DUV2, 1)
        c = (p + q) / 2; M.carp.carp_kutu(c[0], c[1], L, kal + .4, z0, h, a); n = np.array([d[1], -d[0]]) / L; o = c + n * (kal / 2 + .05); M.carp.carp_kutu(o[0], o[1], L, .5, h, h + 1.1, a)
def sur(L, k, z0, h):
    """sur kesiti: şevli dip, silme, yürüme yolu"""
    Y = [(-k / 2 - 1.5, z0), (-k / 2 - .45, -.5), (-k / 2, 1.2), (-k / 2, h * .45), (-k / 2, h - 2.2), (-k / 2 - .4, h - 1.5), (-k / 2 - .4, h - .05), (k / 2 + .15, h - .05), (k / 2, h - .6), (k / 2, h * .45), (k / 2, -1)]; n = max(1, int(round(L / 4))); V, F = [], []; m = len(Y)
    for i in range(n + 1): V += [(L * i / n, y, z) for y, z in Y]
    for i in range(n):
        for j in range(m - 1): F.append((i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j)[::-1])
    return Ag(V, F)
def sur1(L, k, z0, h):
    Y = [(-k / 2 - 1.2, z0), (-k / 2, 1), (-k / 2 - .1, h), (k / 2, h), (k / 2, -1)]; V = [(x, y, z) for x in (0, L) for y, z in Y]; m = len(Y); return Ag(V, [(j, j + 1, m + j + 1, m + j)[::-1] for j in range(m - 1)])
exec(open('kuzey/kk_govde.py').read())
