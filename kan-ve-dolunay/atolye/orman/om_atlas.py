"""Yaprak atlası: gerçek yaprak ve iğne ağlarını Blender'da dik (ortografik) çizer, 4x4 hücreye dizer.
Hücre uzayı: x -0.5..0.5, y 0 (tutunduğu yer) .. 1 (uç), z izleyiciye doğru. Gri değer = parlaklık.
Kullanım: bl/bin/python om_atlas.py [boy 1024|2048] [örnek] [hücreler virgülle]"""
import sys, math, os; sys.path.insert(0, 'bl_lib'); import bpy, numpy as np, sahne
from PIL import Image; from scipy.ndimage import gaussian_filter
R = np.random.default_rng(11); TAU = 2 * math.pi; rad = math.radians
class Ag:
    """toplu ağ: köşe, yüz (dörtgen/üçgen), köşe parlaklığı"""
    def __init__(s): s.V, s.F, s.C, s.n = [], [], [], 0
    def ekle(s, V, F, C): V = np.asarray(V, float).reshape(-1, 3); s.V.append(V); s.F += [tuple(int(i) + s.n for i in f) for f in F]; s.C.append(np.broadcast_to(np.asarray(C, float), (len(V),)).copy()); s.n += len(V)
    def igne(s, P, D, L, W, B0, B1, S=None):
        """toplu iğne/şerit: P (n,3) dip, D (n,3) yön, L boy, W en, B0 dip ve B1 uç parlaklığı. eşkenar dörtgen biçimli"""
        P, D = np.asarray(P, float), np.asarray(D, float); n = len(P); D = D / np.linalg.norm(D, axis=1, keepdims=True); L, W, B0, B1 = [np.broadcast_to(np.asarray(a, float), (n,)) for a in (L, W, B0, B1)]
        X = np.cross(D, [0, 0, 1.0]) if S is None else S; X = X / (np.linalg.norm(X, axis=1, keepdims=True) + 1e-9); m = P + D * (L * .42)[:, None]; V = np.stack([P - X * (W * .22)[:, None], P + X * (W * .22)[:, None], m + X * (W * .5)[:, None], P + D * L[:, None], m - X * (W * .5)[:, None]], 1).reshape(-1, 3); C = np.stack([B0, B0, (B0 + B1) / 2, B1, (B0 + B1) / 2], 1).ravel(); b = np.arange(n) * 5 + s.n; s.V.append(V); s.C.append(C); s.F += [tuple(int(k) for k in r) for r in np.stack([b, b + 1, b + 2, b + 3, b + 4], 1)]; s.n += len(V)
    def cubuk(s, P, r, b, seg=5):
        """eğri boyunca ince dal (şerit yerine yarım boru: gölgesi olsun)"""
        P = np.asarray(P, float); n = len(P); r = np.broadcast_to(r, (n,)); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; X = np.cross(T, [0, 0, 1.0]); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9; Z = np.cross(X, T); a = np.linspace(-1.35, 1.35, seg); V = (P[:, None] + X[:, None] * (np.sin(a) * r[:, None])[..., None] + Z[:, None] * (np.cos(a) * r[:, None])[..., None]).reshape(-1, 3); F = [(i * seg + k, i * seg + k + 1, (i + 1) * seg + k + 1, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg - 1)]; bb = np.broadcast_to(np.asarray(b, float), (n,)); C = (bb[:, None] * (.72 + .38 * np.sin(-a) * .5 + .2 * np.cos(a))).ravel(); s.ekle(V, F, C)
    def yap(s, name, pay): return np.concatenate(s.V), s.F, np.concatenate(s.C) * pay
def egri_yol(p0, a0, L, n, bukum=0.0, dalga=.0, z=0.0, dz=0.0):
    """düzlemde kıvrılan yol: başlangıç açısı a0 (0 = yukarı, + sağa), toplam bükülme (radyan)"""
    P = [np.array([p0[0], p0[1], z if len(p0) < 3 else p0[2]], float)]; f = R.random() * 6.28
    for i in range(n): t = (i + .5) / n; a = a0 + bukum * t + dalga * math.sin(t * 7 + f); P.append(P[-1] + np.array([math.sin(a), math.cos(a), dz]) * L / n)
    return np.array(P)
def boyunca(P, t):
    """yol üstünde t (0..1) noktaları ve teğetleri"""
    P = np.asarray(P); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]; t = np.atleast_1d(t); Q = np.stack([np.interp(t, s, P[:, k]) for k in range(3)], -1); e = .02; A = np.stack([np.interp(np.clip(t - e, 0, 1), s, P[:, k]) for k in range(3)], -1); B = np.stack([np.interp(np.clip(t + e, 0, 1), s, P[:, k]) for k in range(3)], -1); D = B - A; return Q, D / (np.linalg.norm(D, axis=1, keepdims=True) + 1e-9)
def don(D, a, z=0.0):
    """düzlemde a kadar çevir, z eğimi ekle"""
    c, s_ = np.cos(a), np.sin(a); return np.stack([D[:, 0] * c + D[:, 1] * s_, D[:, 1] * c - D[:, 0] * s_, D[:, 2] + z], -1)
def igneli(g, P, L=.05, W=.011, ara=.0095, aci=38, b0=.30, b1=.72, bas=.0, sap=.006, uc=True, parlak=1.0, gec=.75):
    """bir dalcığın iki yanına ve üstüne iğneler. gec: dipten uca parlaklık geçişi (0 yok, 1 tam)"""
    boy = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = max(3, int(boy * (1 - bas) / ara)); t = bas + (1 - bas) * (np.arange(n) + .5) / n; Q, D = boyunca(P, t); g.cubuk(P, np.linspace(sap, sap * .4, len(P)), .26 * parlak); gz = lambda u: 1 - gec + gec * 1.30 * u ** 1.15
    for y in (-1, 1): a = np.radians(aci + R.normal(0, 7, n)) * y; k = L * (1 - .45 * t ** 3) * R.uniform(.82, 1.12, n); br = parlak * gz(t); g.igne(Q + [0, 0, .002], don(D, a, R.uniform(-.05, .45, n)), k, W, b0 * br, np.clip(b1 * br * R.uniform(.78, 1.15, n), 0, 1))
    m = n // 2; q = R.integers(0, n, m); br = parlak * gz(t[q]); g.igne(Q[q] + [0, 0, .006], don(D[q], R.normal(0, .35, m), R.uniform(.5, 1.2, m)), L * .72 * R.uniform(.8, 1.1, m), W * .9, .5 * br, np.clip(b1 * R.uniform(1.0, 1.3, m) * br, 0, 1))
    if uc: g.igne(np.repeat(P[-1:], 5, 0), don(np.repeat(D[-1:], 5, 0), np.linspace(-.6, .6, 5), .1), L * 1.0, W, min(1, b1 * parlak), min(1, b1 * 1.45 * parlak))
# ---- geniş yapraklar: kalıp (u boy 0..1, v en) + orta damardan kırık ----
def kalip(ad):
    if ad == 'cinar': K = [(.0, .0), (.13, .16), (.10, .40), (.30, .30), (.36, .56), (.50, .52), (.55, .24), (.70, .30), (.80, .16), (1.0, .0)]
    elif ad == 'oval': K = [(0, 0), (.18, .20), (.45, .28), (.75, .19), (1, 0)]
    elif ad == 'sivri': K = [(0, 0), (.2, .13), (.5, .17), (.8, .09), (1, 0)]
    elif ad == 'sarmasik': K = [(.0, .0), (-.10, .20), (.05, .46), (.24, .34), (.42, .44), (.62, .22), (1.0, .0)]
    elif ad == 'gul': K = [(0, 0), (.12, .20), (.38, .33), (.66, .27), (.86, .12), (1, 0)]
    return np.array(K, float)
def yaprak(g, p, d, L, tur='oval', en=1.0, b=.6, kat=.22, z=.12, kiv=.12, donus=0.0):
    """tek yaprak: p sap, d düzlem yönü (x, y), kat: orta damardan kırılma, z: izleyiciye doğru yükselme, kiv: ucun sarkması"""
    K = kalip(tur); d = np.array([d[0], d[1], 0.0]); d /= np.linalg.norm(d) + 1e-9; x = np.array([d[1], -d[0], 0]); c, s_ = math.cos(donus), math.sin(donus); n = np.array([0, 0, 1.0]); x, n = x * c + n * s_, n * c - x * s_; o = []
    for y in (1, -1):
        V = [np.asarray(p) + d * u * L + x * (y * v * L * en) + n * (z * L * u - kiv * L * u * u + kat * v * L * en) for u, v in K]; m = len(K); isk = [0] + [m + i for i in range(m - 2)] + [m - 1]; V += [np.asarray(p) + d * u * L + n * (z * L * u - kiv * L * u * u) for u, v in K[1:-1]]
        F = [(i, i + 1, isk[i + 1], isk[i]) if y > 0 else (i + 1, i, isk[i], isk[i + 1]) for i in range(m - 1)]; F = [tuple(dict.fromkeys(f)) for f in F]; h = b * (1.0 if y > 0 else .74); g.ekle(V, [f for f in F if len(f) > 2], [h * .92] * m + [min(1, h * 1.22)] * (m - 2))
def gul(g, p, r, b=.95):
    """kat kat gül: dıştan içe yapraklar"""
    p = np.asarray(p, float)
    for k, (rr, n, zz, bb) in enumerate([(1.0, 6, 0, .80), (.78, 5, .22, .95), (.54, 4, .40, .82), (.30, 3, .52, .62)]):
        for i in range(n):
            a = i / n * TAU + k * .7; c = np.array([math.cos(a), math.sin(a), 0]); t = np.array([-c[1], c[0], 0]); w = rr * r * 1.15 * math.sin(math.pi / n) * 1.25; m = p + [0, 0, zz * r]; V = [m, m + c * rr * r * .55 - t * w * .8 + [0, 0, .10 * r], m + c * rr * r - t * w * .45 + [0, 0, .20 * r], m + c * rr * r * 1.06 + [0, 0, .12 * r], m + c * rr * r + t * w * .45 + [0, 0, .20 * r], m + c * rr * r * .55 + t * w * .8 + [0, 0, .10 * r]]; q = b * bb * R.uniform(.9, 1.08); g.ekle(V, [(0, 1, 2, 3), (0, 3, 4, 5)], np.clip([q * .45, q * .8, q, q * 1.05, q * .92, q * .7], 0, 1))
# ---- hücreler ----
def yelpaze(g, S, n, zk, prl, seyrek=0, W=.0155):
    for i in range(n):
        for y in (-1, 1):
            t = .045 + (i + (.35 if y > 0 else 0) + R.uniform(-.14, .14)) / n * .92; Q, D = boyunca(S, t); q = Q[0]; a = rad(74 - 40 * t + R.normal(0, 4)); L = min(.47 / math.sin(a), (.50 * (1 - t) ** .92 + .055) * min(1, .55 + 3.2 * t)) * R.uniform(.84, 1.08); zi = zk + R.uniform(-.05, .05); a0 = math.atan2(D[0, 0], D[0, 1]) + a * y; P = egri_yol((q[0], q[1], zi), a0, L, 7, -.62 * y, .03, dz=-.12); pr = prl * R.uniform(.62, 1.22); igneli(g, P, .062, W, .0125, 42, .16, .78, .06, .007, parlak=pr)
            if L > .17 and not seyrek:
                for tt in np.arange(.40, .88, .27 if L > .3 else .34):
                    for yy in (-1, 1): Q2, D2 = boyunca(P, tt + R.uniform(-.05, .05)); L2 = L * .28 * (1 - tt * .45); P2 = egri_yol(tuple(Q2[0] + [0, 0, -.014]), math.atan2(D2[0, 0], D2[0, 1]) + rad(42) * yy, L2, 4, -.2 * yy, 0, dz=-.06); igneli(g, P2, .050, W * .96, .0135, 40, .16, .70, .05, .005, parlak=pr * (.45 + .55 * tt) * R.uniform(.8, 1.05), gec=.4)
def h0():
    g = Ag(); S = egri_yol((0, 0), .03, .925, 12, -.05, .03); g.cubuk(S, np.linspace(.014, .004, len(S)), .26); yelpaze(g, S, 13, -.22, .34, 1, .021); yelpaze(g, S, 12, .0, 1.0); return g
def h1():
    g = Ag(); S = egri_yol((0, 0), .0, .93, 14, .02, .02); igneli(g, S, .055, .0125, .010, 34, .3, .8, .02, .013); n = 10
    for i in range(n):
        for y in (-1, 1, 0):
            t = .02 + (i + .33 * (y + 1) + R.uniform(-.1, .1)) / n * .86; Q, D = boyunca(S, t); q = Q[0]; L = (.40 * (1 - t) ** .85 + .05) * R.uniform(.85, 1.08) * (1 if y else .55); a = rad(62 - 26 * t) * (y if y else R.uniform(-.5, .5)); P = egri_yol((q[0], q[1], .03 if y == 0 else R.uniform(-.04, .02)), a, L, 6, -.62 * (y if y else np.sign(a)), .02, dz=.12 if y == 0 else -.02); igneli(g, P, .060, .0150, .0118, 38, .18, .80, .04, .007, parlak=R.uniform(.72, 1.18) * (.62 + .5 * t))
    return g
def kume(g, n, tur, L, merkez, yari, en=1.0, dis=.7, b=(.32, .85), dal=True, sarkik=.0, kare=False):
    """yaprak kümesi: dipten çıkan dallar, dışa bakan yapraklar; arkadakiler koyu"""
    cx, cy = merkez; rx, ry = yari
    if dal:
        for i in range(4): a = rad(-54 + i * 36) + R.normal(0, .08); P = egri_yol((0, 0, -.06), a * .7, ry * 1.4, 6, a * .4, .08); g.cubuk(P, np.linspace(.0125, .004, len(P)), .20)
    for i in range(n):
        k = i / n; a = i * 2.39996 + R.normal(0, .3); r = math.sqrt(R.random()) if not kare else 1; x = cx + (math.cos(a) * r * rx if not kare else R.uniform(-rx, rx)); y = cy + (math.sin(a) * r * ry if not kare else R.uniform(-ry, ry)); d = np.array([(x - cx) / rx, (y - cy) / ry + .10 - sarkik]) * dis + R.normal(0, .42, 2); bb = (b[0] + (b[1] - b[0]) * (k * .75 + .25 * R.random())) * (.74 + .42 * np.clip((y - cy) / ry * .5 + .5, 0, 1)); l = L * R.uniform(.78, 1.15); d_ = d / (np.linalg.norm(d) + 1e-9); yaprak(g, (x - d_[0] * l * .45, y - d_[1] * l * .45, -.10 + .20 * k), d_, l, tur, en, bb, R.uniform(.10, .34), R.uniform(-.02, .30), R.uniform(.1, .35), R.normal(0, .35))
def h2(): g = Ag(); kume(g, 104, 'cinar', .185, (0, .52), (.37, .385), 1.0, .9); return g
def h3():
    g = Ag()
    for i in range(6):
        a = rad(-40 + i * 80 / 5) + R.normal(0, .05); P = egri_yol((0, 0, R.uniform(-.08, .04)), a * .8, .86 - .16 * abs(i - 2.5) / 2.5, 8, a * .10, .06); g.cubuk(P, np.linspace(.014, .004, len(P)), .24); m = 10
        for k in range(m):
            t = .22 + .78 * k / (m - 1); Q, D = boyunca(P, t); y = 1 if k % 2 else -1; aa = math.atan2(D[0, 0], D[0, 1]) + rad(52) * y * (1 - .85 * (k == m - 1)); l = .155 * R.uniform(.85, 1.15); yaprak(g, Q[0] + [0, 0, .01 * k * R.random()], (math.sin(aa), math.cos(aa)), l, 'cinar', 1.0, R.uniform(.38, .82) * (.75 + .3 * t), R.uniform(.12, .3), R.uniform(.0, .28), R.uniform(.1, .3), R.normal(0, .3))
    return g
def h4(): # söğüt: sarkan ince dallar. kart gerçekte ~4.5 x 1.3 m, bu yüzden boylar y'de kısa tutulur
    g = Ag(); xs = np.linspace(-.40, .40, 8) + R.normal(0, .012, 8)
    for i, x in enumerate(xs):
        L = [.80, .97, .72, .99, .88, .98, .78, .90][i]; P = egri_yol((x * .72, 0, (i % 3) * .03), math.atan2(x * .28, 1) , L, 14, 0, .010); P[:, 0] += np.sin(np.linspace(0, 5, len(P)) + i) * .010; g.cubuk(P, np.linspace(.0075, .0035, len(P)), .26); n = int(L / .0155); t = (np.arange(n) + .5) / n * .985 + .012; Q, D = boyunca(P, t)
        for y in (-1, 1): a = np.radians(R.uniform(26, 46, n)) * y; b1 = np.clip(R.uniform(.40, .92, n) * (.75 + .3 * t), 0, 1); g.igne(Q + np.array([0, 0, .004]), np.stack([np.sin(a) * 2.3, np.cos(a), R.uniform(0, .5, n)], -1), R.uniform(.050, .072, n) * (1 - .3 * t ** 4), .0150, b1 * .55, b1)
    return g
def h5(): # servi tutamı: yukarı yalayan sık alev
    g = Ag(); n = 560
    for i in range(n):
        k = i / n; y0 = -.02 + .86 * R.random() ** .95; w = (.17 + .19 * math.sin(min(1, y0 / .34) * math.pi / 2)) if y0 < .34 else .36 * (1 - (y0 - .34) / .60) ** .72 if y0 < .94 else 0; x0 = R.uniform(-1, 1); x0 = np.sign(x0) * abs(x0) ** .8 * w; L = .125 * R.uniform(.7, 1.25) * (1 - .30 * y0); a = x0 * 1.25 + R.normal(0, .20) + .12 * math.sin(y0 * 9 + 1); dip = 1 - (abs(x0) / max(w, .02)) ** 2; P = egri_yol((x0, max(y0, .0), -.16 + .14 * dip + .14 * k), a, L, 3, -a * .9, 0, dz=.25); br = (.26 + .50 * k) * (.72 + .28 * dip) + R.normal(0, .07); m = 5; t = (np.arange(m) + .5) / m; Q, D = boyunca(P, t)
        for y in (-1, 0, 1): g.igne(Q + np.array([0, 0, .004 * (y == 0)]), don(D, np.radians(34 * y) + R.normal(0, .12, m), .15), .050 * (1 - .35 * t), .0165, max(.05, br * .50), np.clip(br * (.85 + .45 * t), 0, 1))
    return g
def h6(): # çit: sık küçük yapraklar, hücreyi doldurur, kenarı tırtıklı
    g = Ag(); kume(g, 900, 'oval', .092, (0, .5), (.450, .460), 1.3, .25, (.10, .95), False, kare=True); g.ekle([(-.42, .05, -.16), (.42, .05, -.16), (.42, .95, -.16), (-.42, .95, -.16)], [(0, 1, 2, 3)], .10); return g
def h7(): # gül çalısı: küçük yapraklar + açık güller
    g = Ag(); kume(g, 170, 'gul', .110, (0, .47), (.39, .38), 1.0, .8, (.06, .30))
    for x, y, r in [(-.20, .66, .094), (.15, .78, .088), (.29, .52, .082), (-.03, .44, .098), (-.31, .38, .074), (.17, .27, .076), (-.12, .20, .062), (.0, .90, .055)]: gul(g, (x, y, .16), r, 1.0)
    return g
def h8(): # sarmaşık: dipte dolu, uca doğru dillere ayrılır
    g = Ag()
    for i, (x, L) in enumerate([(-.33, .62), (-.21, .93), (-.06, .72), (.08, .98), (.21, .66), (.33, .84)]):
        P = egri_yol((x * .9, 0, 0), x * .12, L, 10, 0, .10); g.cubuk(P, np.linspace(.010, .004, len(P)), .22); m = int(L * 34)
        for k in range(m):
            t = (k + .5) / m; Q, D = boyunca(P, t); aa = R.uniform(-1.25, 1.25); l = .112 * R.uniform(.8, 1.2) * (1 - .35 * t); q = Q[0] + [R.normal(0, .052 * (1.25 - t)), 0, .05 * R.random() - .02]; q[0] = np.clip(q[0], -.38, .38); yaprak(g, (q[0], max(q[1] - l * .3, .0), q[2]), (math.sin(aa), math.cos(aa)), l, 'sarmasik', 1.0, R.uniform(.30, .82), R.uniform(.1, .3), R.uniform(0, .3), .2, R.normal(0, .3))
    return g
def h9(): # eğrelti: tek yaprak, seyrek tarak dişleri
    g = Ag(); S = egri_yol((0, 0), 0, .985, 16, .05, .02); g.cubuk(S, np.linspace(.015, .004, len(S)), .42); n = 15
    for i in range(n):
        for y in (-1, 1):
            t = .13 + .86 * (i + .45 * (y > 0)) / n; Q, D = boyunca(S, t); L = (.44 * min(1, .45 + (t - .13) * 3.4) * (1 - max(0, t - .26) / .76) ** .95 + .018) * R.uniform(.92, 1.06); a = rad(74 - 30 * t) * y; P = egri_yol(tuple(Q[0]), a, L, 6, -.38 * y, 0, dz=-.07); g.cubuk(P, np.linspace(.0060, .002, len(P)), .4, 4); m = max(3, int(L / .0215)); tt = (np.arange(m) + .5) / m; q, d = boyunca(P, tt); br = R.uniform(.50, .84) * (.74 + .35 * t)
            for yy in (-1, 1): g.igne(q, don(d, np.radians(56) * yy, .1), (.044 * (1 - tt) ** .7 + .009) * min(1, L / .13), .0225, br * (.60 + .1 * yy), np.clip(br * (1.05 + .3 * tt), 0, 1))
            g.igne(P[-1:], d[-1:], .030, .015, br, min(1, br * 1.3))
    return g
def cali(g, p, a, L, kal, derin, b, ac=1.0, dol=None):
    """çatallanan kuru dal; dol: dolu alanlar (dallar üst üste yığılmasın)"""
    dol = [] if dol is None else dol; n = 6; P = egri_yol(p, a, L, n, R.normal(0, .35), .18, dz=R.uniform(-.1, .1))
    if derin < 2: # kalabalıksa vazgeç
        u = P[-1][:2]; 
        if any(np.hypot(*(u - q)) < .062 for q in dol) or abs(u[0]) > .47 or u[1] > .975: return
    dol += [q[:2] for q in P[2::2]]; g.cubuk(P, np.linspace(kal, max(kal * .52, .0058), n + 1), b)
    if derin <= 0: return
    for k in range(4):
        t = [.36, .62, .86, 1.0][k]; Q, D = boyunca(P, t); y = (-1) ** k if t < .95 else R.choice([-1, 1]) * .35; aa = math.atan2(D[0, 0], D[0, 1]) + rad(R.uniform(30, 52)) * y * ac; q = Q[0]; L2 = L * R.uniform(.46, .66) * (1.12 - .35 * t)
        if abs(q[0] + math.sin(aa) * L2) > .455: aa *= .35
        if q[1] + math.cos(aa) * L2 > .965: L2 = max(.03, (.955 - q[1]) / max(.2, math.cos(aa)))
        cali(g, tuple(q), aa, L2, max(kal * .60, .0075), derin - 1, b * R.uniform(.9, 1.12), ac, dol)
def h10():
    g = Ag(); dol = []
    for a, L in ((-4, .62), (-34, .56), (30, .58)): cali(g, (0, 0, 0), rad(a + R.normal(0, 3)), L, .0185, 2, .40, 1.0, dol)
    return g
def h11(): # saz: uzun bıçak yapraklar ve püsküller
    g = Ag()
    for i in range(17):
        x = R.uniform(-.20, .20); a = x * 1.5 + R.normal(0, .07); L = R.uniform(.60, .98); P = egri_yol((x * .7, 0, R.uniform(-.05, .05)), a * .55, L, 9, a * 1.1 + R.normal(0, .12), 0); w = .017 * np.sin(np.clip(np.linspace(.25, 1, 10), 0, 1) * math.pi) ** .6 + .0035; br = R.uniform(.34, .78); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); X = np.stack([T[:, 1], -T[:, 0], T[:, 2] * 0], -1); V = np.concatenate([P - X * w[:, None], P + [0, 0, .006], P + X * w[:, None]]); m = len(P); F = [(i_ + k * m, i_ + (k + 1) * m, i_ + 1 + (k + 1) * m, i_ + 1 + k * m) for i_ in range(m - 1) for k in (0, 1)]; tt = np.linspace(.45, 1.1, m); g.ekle(V, F, np.concatenate([br * tt * .78, br * tt, br * tt * 1.12]))
    for x, L, e in [(-.10, .93, -.16), (.06, .98, .10), (.15, .84, .24)]:
        P = egri_yol((x * .6, 0, .05), e * .5, L, 10, e, 0); g.cubuk(P, np.linspace(.0085, .005, 11), .5); n = 90; t = R.uniform(.70, 1.0, n); Q, D = boyunca(P, t); g.igne(Q + np.array([0, 0, .01]), don(D, R.normal(0, .55, n), R.uniform(0, .6, n)), R.uniform(.035, .075, n), .014, .55, R.uniform(.7, 1.0, n))
    return g
def h12(): # karaçam yastığı: uzun iğneli püsküller, her biri üstten ışık alan bir top
    g = Ag()
    for a, L in ((-44, .52), (-14, .70), (16, .72), (42, .55)): P = egri_yol((0, 0, -.05), rad(a) * .75, L, 7, rad(a) * .35, .08, dz=.02); g.cubuk(P, np.linspace(.013, .005, len(P)), .20)
    for kat_, n, zk, pr, LL in ((0, 26, -.22, .30, .150), (1, 27, .0, 1.0, .148)):
        for i in range(n):
            a = i * 2.39996 + kat_; r = math.sqrt((i + .5) / n); x, y = math.cos(a) * r * .335 + R.normal(0, .012), .535 + math.sin(a) * r * .315 + R.normal(0, .012); k = R.random(); out = math.atan2(x * 1.1, y - .36); m = 46; aa = out + np.concatenate([R.normal(0, 1.0, m - 14), R.uniform(-3.14, 3.14, 14)]); dy = np.cos(aa); D = np.stack([np.sin(aa), dy, R.uniform(-.05, .9, m)], -1); L = LL * R.uniform(.74, 1.10, m); b = pr * (.62 + .50 * k) * (.80 + .35 * (y - .2)); is_ = np.clip(.42 + .62 * (dy * .5 + .5), 0, 1.05); g.igne(np.tile([x, y, zk + .10 * k], (m, 1)), D, L, .0165, b * .20, np.clip(b * is_ * R.uniform(.82, 1.15, m), 0, 1))
    return g
def h13(): # kuru çam dalı: sarkan ince çatallar
    g = Ag(); S = egri_yol((0, 0), .04, .95, 12, -.12, .05); g.cubuk(S, np.linspace(.019, .0065, len(S)), .40); n = 7
    for i in range(n):
        for y in (-1, 1):
            t = .10 + .84 * (i + .5 * (y > 0) + R.uniform(-.15, .15)) / n; Q, D = boyunca(S, t); a = rad(58 - 18 * t) * y; L = min(.44, (.47 * (1 - t) ** .7 + .04) * R.uniform(.7, 1.05)); P = egri_yol(tuple(Q[0]), a, L, 6, -.45 * y, .10); g.cubuk(P, np.linspace(.0098, .0055, len(P)), .38)
            for iq, tt in enumerate((.38, .70) if L > .22 else (.6,)): Q2, D2 = boyunca(P, tt); yy = (1 if iq % 2 else -1) * y; P2 = egri_yol(tuple(Q2[0]), math.atan2(D2[0, 0], D2[0, 1]) + rad(40) * yy, L * .34, 4, -.3 * yy, .1); g.cubuk(P2, np.linspace(.0068, .0050, len(P2)), .36)
    return g
def h14(): # sarkan çıplak ince dallar / yosun
    g = Ag()
    for i, x in enumerate(np.linspace(-.40, .40, 7)): L = [.72, .95, .80, .99, .86, .97, .70][i]; P = egri_yol((x * .7, 0, 0), math.atan2(x * .3, 1), L, 14, 0, .014); P[:, 0] += np.sin(np.linspace(0, 6, len(P)) + i * 2) * .012; g.cubuk(P, np.linspace(.0095, .0055, len(P)), .34); [g.cubuk(egri_yol(tuple(boyunca(P, t)[0][0]), s_ * .30, .13 * (1.1 - t), 4, -s_ * .25, .05), np.linspace(.0070, .0050, 5), .32) for t, s_ in ((.2, 1), (.34, -1), (.5, 1), (.64, -1), (.78, 1))]
    return g
def h15(): # dolu yaprak kütlesi (saydamsız): çit özü, uzak taç
    g = Ag(); kume(g, 620, 'oval', .11, (0, .5), (.56, .56), 1.2, .15, (.10, .62), False, kare=True); g.ekle([(-.6, -.1, -.2), (.6, -.1, -.2), (.6, 1.1, -.2), (-.6, 1.1, -.2)], [(0, 1, 2, 3)], .10); return g
AO = {0: (.13, 1.2), 1: (.12, 1.1), 2: (.16, 1.0), 3: (.14, .9), 4: (.05, .7), 5: (.10, 1.1), 6: (.09, 1.2), 7: (.12, 1.0), 8: (.10, 1.0), 9: (.06, .6), 10: (.03, .4), 11: (.06, .8), 12: (.14, 1.1), 13: (.03, .4), 14: (.03, .4), 15: (.09, 1.2)}
HALE = {4: (.33, 3.5), 9: (.30, 3.0), 10: (.20, 2.5), 11: (.34, 4.0), 13: (.20, 2.5), 14: (.30, 4.0), 0: (.30, 2.0), 1: (.30, 2.0), 12: (.30, 2.5)}  # ince şekiller: eşiğin altında hale, küçülürken kaybolmasın
def ciz(k, px, ornek):
    s = sahne.temiz(); g = globals()[f'h{k}'](); V, F, C = g.yap('h', 1.0); o = sahne.ag('h', V, F, smooth=False); a = o.data.attributes.new('par', 'FLOAT', 'POINT'); a.data.foreach_set('value', C.astype('f')); m = bpy.data.materials.new('m'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new; at = N('ShaderNodeAttribute'); at.attribute_name = 'par'; ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = AO[k][0]; ao.samples = 6; pw = N('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = AO[k][1]; L(ao.outputs['AO'], pw.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L(pw.outputs[0], mu.inputs[0]); L(at.outputs['Fac'], mu.inputs[1]); em = N('ShaderNodeEmission'); L(mu.outputs[0], em.inputs['Color']); out = N('ShaderNodeOutputMaterial'); L(em.outputs[0], out.inputs['Surface']); o.data.materials.append(m)
    s.render.film_transparent = True; s.cycles.samples = ornek; s.cycles.use_denoising = False; s.cycles.max_bounces = 0; s.cycles.filter_width = 1.2; s.render.resolution_x = s.render.resolution_y = px; s.view_settings.view_transform = 'Raw'; s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'; s.render.image_settings.color_depth = '16'; c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1.0; co = bpy.data.objects.new('c', c); co.location = (0, .5, 5); bpy.context.collection.objects.link(co); s.camera = co; f = os.path.abspath(f'om_out/_h{k}.png'); s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); im.colorspace_settings.name = 'Non-Color'; q = np.array(im.pixels[:], 'f').reshape(px, px, 4)[::-1]; os.remove(f); print('hucre', k, len(F), 'yuz ortme %.2f' % (q[..., 3] > .42).mean(), 'parlaklik %.2f' % (q[..., 0][q[..., 3] > .6].mean() if (q[..., 3] > .6).any() else 0)); return q
def bitir_(q, k, C):
    """q: (px, px, 4) düz RGBA (Raw, çarpılmamış) -> hücre boyuna indir, hale, renk taşır"""
    n = q.shape[0] // C; a = q[..., 3]; p = q[..., 0] * a; f = lambda x: x.reshape(C, n, C, n).mean((1, 3)); a2, p2 = f(a), f(p); g = np.where(a2 > 1e-3, p2 / np.maximum(a2, 1e-3), 0)
    e = min(8, C // 32); m = np.ones(C);
    for i in range(e): m[i] = m[-1 - i] = min(m[i], i / e)
    if k != 15: a2 = a2 * m[None, :]; ust = np.ones(C); ust[:e] = np.arange(e) / e; a2 = a2 * ust[:, None]
    al = a2.copy()
    if k in HALE: h, sg = HALE[k]; b = gaussian_filter(np.maximum(a2, 0), sg * C / 256); b = b / max(b.max(), 1e-6); hl = np.clip(gaussian_filter((a2 > .4).astype(float), sg * C / 256) * 3.2, 0, 1) * h; al = np.maximum(al, hl); al[:e] *= np.arange(e)[:, None] / e; al = al * m[None, :]
    c = g.copy(); w = (a2 > .5).astype(float); b0 = c * w; ww = w.copy()
    for sg in (1.2, 3, 8, 20): bl = gaussian_filter(b0, sg); wl = gaussian_filter(ww, sg); y = (w < .5) & (wl > .02); c[y] = bl[y] / wl[y]; b0 = np.where(y, c, b0); ww = np.where(y, 1, ww); w = ww
    c[w < .5] = g[a2 > .5].mean() if (a2 > .5).any() else .3; return c, al
if __name__ == '__main__':
    os.makedirs('om_out', exist_ok=True); boy = int(sys.argv[1]) if len(sys.argv) > 1 else 1024; orn = int(sys.argv[2]) if len(sys.argv) > 2 else 8; hc = [int(a) for a in sys.argv[3].split(',')] if len(sys.argv) > 3 else list(range(16)); C = 256
    for k in hc: R = np.random.default_rng(100 + k); q = ciz(k, boy // 4 * 2 if boy >= 2048 else boy // 2, orn); np.save(f'om_out/h{k}.npy', np.stack(bitir_(q, k, C)).astype('f4'))
    A = np.zeros((1024, 1024, 4), 'u1'); A[..., :3] = 80
    for k in range(16):
        f = f'om_out/h{k}.npy'
        if os.path.exists(f): c, al = np.load(f); y, x = k // 4 * C, k % 4 * C; A[y:y + C, x:x + C, :3] = np.clip(c * 255 + .5, 0, 255).astype('u1')[..., None]; A[y:y + C, x:x + C, 3] = np.clip(al * 255 + .5, 0, 255).astype('u1')
    Image.fromarray(A).save('om_out/yaprak.png'); a = A.astype(float); t = (a[..., 3:] / 255 > .42); bg = np.array([150, 185, 205.]); O = np.where(t, a[..., :3], bg); Image.fromarray(O.astype('u1')).save('om_out/yaprak_on.png'); print('yazildi')
