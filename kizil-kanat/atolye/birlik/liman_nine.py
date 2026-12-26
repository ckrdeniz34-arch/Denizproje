"""Demir Nine: 60 m'lik amiral gemisi. Katranlı ahşap tekne, üstünde eğik duvarlı demir kasa (her bordada dört kepenkli balista), baş kasara ve demir nine yüzü, mahmuz, üç katlı kıç kale, vinç, üç direk.
PY liman_nine.py [hizli]  -> LEJ/arac_demirnine.npz. Grup adları 'o' (ön yarı) ya da 'k' (kıç yarı) ile başlar: gemi z = 0,6 dolayında ikiye ayrılır (js/29-arac-liman.js).
Ölçüler: su çizgisi y 0; borda tahtası 2,9'a kadar, demir kasa 2,9-8,2, baş güverte 7,6, kıç kale 8,0 / 11,6 / 14,6; direk tepeleri 37 / 46 / 35."""
from liman_arac import *
ZK = .6; Z0, Z1 = -30., 30.; KAPI = (-12., -4., 4., 12.); PY0, PY1, PW = 3.55, 6.15, 4.4   # kepenk ağızları: alt, üst, en
class Nine(Tekne):
    def __init__(s): super().__init__(60, 15.4, 2.9, 1.9, 3.4, 1.7, 2.8, .62, 2.6, .80, .50)
T = Nine(); ha = lambda z: (np.asarray(z, float) + 30) / 60; Yy = yanad; yar = lambda z: 'o' if z < ZK else 'k'
wal = lambda z: float(T.kup(ha(z)))            # borda tahtasının üst çizgisi
def kw(z, y, s, pay=0.):
    """demir kasanın dış yüzü: yukarı doğru içeri yatar"""
    return A3(s * (float(T.b(ha(z))) + .28 - (y - 2.9) * .265 + pay), y, z)
KN = lambda s: birim(A3(s, .265, 0))
def pencere(U, c, n, w, h, par, tur='#3b2f27'):
    """çerçeveli, kayıtlı, ışıklı pencere"""
    c = np.asarray(c, float); n, y, u = eksenler(n); q = lambda a, b, o=0.: c + y * a + u * b + n * o
    kare(U, q(-w / 2, -h / 2, .02), q(w / 2, -h / 2, .02), q(w / 2, h / 2, .02), q(-w / 2, h / 2, .02), PENC, CAM, par, uv=(0, 0, (3 if w > 1.1 else 2) - 1e-3, 2.999), ton=.12, n=n)
    if U.d == 1: kare(U, q(-w / 2 - .17, -h / 2 - .16, .006), q(w / 2 + .17, -h / 2 - .16, .006), q(w / 2 + .17, h / 2 + .18, .006), q(-w / 2 - .17, h / 2 + .18, .006), TAHTA, tur, par, n=n)
    if U.d: return
    for a, b, k, g in ((q(-w / 2 - .07, -h / 2 - .1), q(-w / 2 - .07, h / 2 + .1), .11, .15), (q(w / 2 + .07, -h / 2 - .1), q(w / 2 + .07, h / 2 + .1), .11, .15), (q(-w / 2 - .20, -h / 2 - .08), q(w / 2 + .20, -h / 2 - .08), .20, .16), (q(-w / 2 - .20, h / 2 + .10), q(w / 2 + .20, h / 2 + .10), .20, .16)): cubuk(U, a, b, g, k, n, tur, par, TAHTA, U.d == 0)
# ---------------------------------------------------------------- tekne
def tekne(U):
    R = np.random.default_rng(3); nt, ng = ((41, 9), (25, 7), (13, 4))[U.d]; t = np.linspace(0, 1, nt); t = np.unique(np.r_[t, ha(ZK)]); nt = len(t); g = np.linspace(0, 1, ng) ** .85; tc = (t[1:] + t[:-1]) / 2; kir = ha(ZK)
    t_, g_, tc_ = t, g, tc
    for s in S1:
        for ic in (0, 1):
            if ic and U.d == 2: continue
            t, g = (np.unique(np.r_[np.linspace(.05, .97, 14 if U.d == 0 else 8), kir]), np.linspace(.2, 1, 5 if U.d == 0 else 3)) if ic else (t_, g_); nt, ng = len(t), len(g); tc = (t[1:] + t[:-1]) / 2
            P = T.nok(t[None, :], g[:, None], .30 * ic) * [s, 1, 1]; P[..., 1] = np.maximum(P[..., 1], .9) if ic else P[..., 1]; ad = np.empty((ng - 1, nt - 1), object); tz = T.z(tc)
            for j in range(ng - 1):
                kr = kir + (R.random() - .5) * .035 * (U.d == 0)
                for i in range(nt - 1): h = 'o' if tc[i] < kr else 'k'; ad[j, i] = h + '_govde.' + ('bas' if tz[i] < -17 else 'kic' if tz[i] > 16 else 'orta_' + Yy(s))
            yas = (1 - .25 * ss(.35, 0, g))[:, None, None]; U.yuzey(P, np.broadcast_to(renk_('tar' if not ic else 'tarkoyu') * yas, P.shape) * (1 + .10 * (R.random((ng, 1, 1)) - .5)), 'x', KATRAN, par_izgara=ad)
        # yumru kuşaklar (borda boyunca üç kalın kiriş) ve dikey demir şeritler
        if U.d < 2:
            m = (21, 11)[U.d]; pk = lambda c: yar(c[2]) + '_govde.kus_' + Yy(s)
            for gg, w, b in ((1.0, .50, .42), (.80, .36, .30), (.60, .30, .24)) if U.d == 0 else ((1.0, .50, .42), (.74, .34, .30)):
                tt = np.unique(np.r_[np.linspace(.012, 1, m + 1), kir])
                if gg == 1: # üst kuşak kasanın önünde kesilir: orada kasanın kendi eşiği var
                    for q0, q1 in ((.012, ha(-16.7)), (ha(15.7), 1)): t2 = np.linspace(q0, q1, max(4, m // 3)); p = T.nok(t2, gg, .04) * [s, 1, 1]; q = T.nok(t2, gg, -.5) * [s, 1, 1] - p; kusakS(U, p, q * [1, .3, 1] + [s * .2, 0, 0], w, b, 'koyu', pk, KALAS)
                    continue
                p = T.nok(tt, gg, .04) * [s, 1, 1]; q = T.nok(tt, gg, -.5) * [s, 1, 1] - p; kusakS(U, p, q * [1, .3, 1] + [s * .2, 0, 0], w, b, 'tarkoyu', pk, TAHTA)
            for z in np.arange(-26, 29, 4.6 if U.d == 0 else 9.2):
                f = np.linspace(.46, 1, 4 if U.d == 0 else 3); p = T.nok(ha(z), f, -.02) * [s, 1, 1]; kusakS(U, p, np.tile([s, .1, 0], (len(f), 1)), .30, .12, 'kara', pk, DEMIR)
    # omurga, bodoslamalar, kıç aynası
    b = np.linspace(0, 1, 9 if U.d == 0 else 5); st = np.stack([0 * b, kar(-3.0, 8.9, b), -28.2 - 3.2 * np.sin(b * 1.75) ** 1.1], 1); U.boru(st, kar(.42, .34, b), 'tarkoyu', 'o_govde.bas', TAHTA, 6, yukari=(1, 0, 0)); g2 = np.linspace(0, 1, (9, 5, 3)[U.d]); q = T.nok(1., g2); U.yuzey(np.stack([q * [-1, 1, 1], q * [0, 1, 1], q], 1), 'tar', 'k_govde.kic', KATRAN)
    for h, a, b in (('o_govde.bas', -28.4, ZK), ('k_govde.kic', ZK, 29.6)): z = np.linspace(a, b, (8, 5, 3)[U.d]); U.boru(np.stack([0 * z, T.kar(ha(z)) - .12, z], 1), .30, 'tarkoyu', h, TAHTA, 4, yukari=(1, 0, 0))
    # alt güverte ve yara yerinin içi: kaburgalar, kırık kirişler, kalaslar (gemi bütünken görünmez)
    if U.d < 2:
        for h, z0, z1 in (('o', -16, ZK), ('k', ZK, 16)):
            for y, n in ((.95, 4),): tt = np.linspace(ha(z0), ha(z1), n); e = np.maximum(T.en(tt, y) - .32, .1); X = np.linspace(-1, 1, 3); U.yuzey(np.stack([np.outer(X, e), np.full((3, n), y), np.tile(T.z(tt), (3, 1))], -1), 'koyu', h + '_govde.orlop', KALAS)
        for k, z in enumerate((-2.6, -1.0, 1.9, 3.5)):
            h = yar(z); f = np.linspace(.18, 1, 6 if U.d == 0 else 4); p = T.nok(ha(z), f, .36); [[U.kiris(p[i] * [s, 1, 1], p[i + 1] * [s, 1, 1], .30, .30, 'koyu', h + '_govde.orlop', uclar=(False, False), bol=1) for i in range(len(p) - 1)] for s in S1]
        if U.d == 0:
            for k in range(26):
                h = 'ok'[k % 2]; y = R.uniform(-1.6, 7.6); w = float(T.en(ha(ZK), min(y, 2.6))) - .7 if y < 2.8 else 6.0 - (y - 2.9) * .265; x = R.uniform(-w, w); zz = -1 if h == 'k' else 1; a = A3(x, y, ZK - zz * R.uniform(1.2, 2.6)); c = A3(x + R.normal(0, .25), y + R.normal(0, .30), ZK + zz * R.uniform(.5, 2.1)); cubuk(U, a, c, R.uniform(.22, .42), R.uniform(.09, .24), (R.normal(), 1, R.normal() * .3), 'koyu' if k % 3 else 'mese', f'{h}_dk{k // 2}.a' if k % 5 < 3 else h + '_govde.orlop', TAHTA, incel=.45 if k % 5 > 2 else .9, arka=True)
# ---------------------------------------------------------------- demir kasa: eğik levha duvarlar, dört kepenk, içi
def kasa_(U):
    ZB, ZS = -16.6, 15.6; YU = 8.2; uv7 = lambda z, y: (z % 4.8, (YU - y))
    # duvarın kendisi (levhalar düşünce altından çıkan kömürleşmiş tahta; uzakta levha dokulu)
    kat, rk = (PLAKA, 'levha') if U.d == 2 else (KATRAN, 'tarkoyu')
    def pano(z0, z1, y0, y1, s, par, iz=.0): a, b, c, d = kw(z0, y0, s, iz), kw(z1, y0, s, iz), kw(z1, y1, s, iz), kw(z0, y1, s, iz); u0 = (z0 + 40) * .92; kare(U, a, b, c, d, kat, rk, par, uv=(u0, (YU - y1) * .85, u0 + (z1 - z0) * .92, (YU - y0) * .85), n=KN(s), ton=.05)
    kes = [ZB] + [q for k in KAPI for q in (k - PW / 2, k + PW / 2)] + [ZS]
    for s in S1:
        y_ = Yy(s); D = 'IS'[s > 0]
        for a, b in ((ZB, -8.), (-8., 0.), (0., ZK), (ZK, 8.), (8., ZS)) if U.d < 2 else ((ZB, ZK), (ZK, ZS)): h = yar((a + b) / 2); pano(a, b, 2.75, PY0, s, h + '_govde.kasa_' + y_); pano(a, b, PY1, YU, s, h + '_govde.kasa_' + y_)
        for i in range(0, len(kes) - 1, 2):
            a, b = kes[i], kes[i + 1]
            for z0, z1 in ((a, min(b, ZK)), (max(a, ZK), b)):
                if z1 - z0 > .05: pano(z0, z1, PY0, PY1, s, yar((z0 + z1) / 2) + '_govde.kasa_' + y_)
        # levhalar: alt sıra, kepenk araları, üst sıra (üst sıradakiler tek tek düşebilir)
        if U.d < 2:
            zz = np.linspace(ZB + .05, ZS - .05, 14); zz[7] = ZK; [plaka(U, kw((zz[i] + zz[i + 1]) / 2, (2.8 + PY0) / 2 - .02, s, .05), KN(s), (0, 1, 0), zz[i + 1] - zz[i] - .05, PY0 - 2.82, yar((zz[i] + zz[i + 1]) / 2) + '_govde.lev_' + y_) for i in range(13)]
            for i in range(0, len(kes) - 1, 2):
                a, b = kes[i] + .05, kes[i + 1] - .05; n = max(1, int(round((b - a) / 1.8)))
                for j in range(n):
                    for k in range(2): z = a + (j + .5) * (b - a) / n; w = (b - a) / n - .05; y = PY0 + (k + .5) * (PY1 - PY0) / 2; plaka(U, kw(z, y, s, .05), KN(s), (0, 1, 0), w, (PY1 - PY0) / 2 - .05, (yar(z) + f'_lv{D}{i // 2}{k}.a') if j == 0 and 0 < i < 8 else yar(z) + '_govde.lev_' + y_)
            zz = np.linspace(ZB + .05, ZS - .05, 17); zz[9] = ZK + .02; [plaka(U, kw((zz[i] + zz[i + 1]) / 2, (PY1 + YU) / 2 + .04, s, .05), KN(s), (0, 1, 0), zz[i + 1] - zz[i] - .05, YU - PY1 - .10, yar((zz[i] + zz[i + 1]) / 2) + (f'_lu{D}{i}.a' if i % 2 else '_govde.lev_' + y_)) for i in range(16)]
        # köşe payandaları: eğik demir kirişler, küpeşte
        for z in [ZB + .1] + [k + e * (PW / 2 + .02) for k in KAPI for e in (-1, 1)] + [ZS - .1]:
            if U.d < 2: cubuk(U, kw(z, 2.7, s, .02), kw(z, YU + .1, s, .02), .34, .22, KN(s), 'kara', yar(z) + '_govde.cer_' + y_)
        for z0, z1 in ((ZB, ZK), (ZK, ZS)): m = (4, 2, 1)[U.d]; zz = np.linspace(z0, z1, m + 1); kusakS(U, [kw(z, YU, s, .0) for z in zz], np.tile(KN(s), (m + 1, 1)), .40, .26, 'kara', lambda c: yar(c[2]) + '_govde.cer_' + y_, DEMIR); kusakS(U, [kw(z, 2.78, s, .02) for z in zz], np.tile(KN(s), (m + 1, 1)), .42, .34, 'kara', lambda c: yar(c[2]) + '_govde.cer_' + y_, DEMIR)
        # kepenkler: üstten menteşeli ağır demir kapak, çaprazları ve dikenleriyle
        for i, k in enumerate(KAPI):
            h = yar(k); p = f'{h}_kp{D}{i}.a'; ym = (PY0 + PY1) / 2; c = kw(k, ym, s, .16); n = KN(s)
            if U.d == 2: kare(U, kw(k - PW / 2, PY0, s, .12), kw(k + PW / 2, PY0, s, .12), kw(k + PW / 2, PY1, s, .12), kw(k - PW / 2, PY1, s, .12), PLAKA, 'levhakoyu', p, uv=(0, 0, 4.8, 1.7), n=n); continue
            for e in (-1, 1): plaka(U, c + A3(0, 0, e * PW / 4), n, (0, 1, 0), PW / 2 - .03, PY1 - PY0 - .02, p, 'levhakoyu', .10, .06, egik=0)
            _, yy, uu = eksenler(n, (0, 1, 0)); [cubuk(U, c + uu * o - A3(0, 0, PW / 2 - .1) + n * .08, c + uu * o + A3(0, 0, PW / 2 - .1) + n * .08, .24, .10, n, 'kara', p) for o in ((-1.0, 0., 1.0) if U.d == 0 else ())]
            kare(U, c - n * .06 - uu * 1.28 - A3(0, 0, PW / 2), c - n * .06 - uu * 1.28 + A3(0, 0, PW / 2), c - n * .06 + uu * 1.28 + A3(0, 0, PW / 2), c - n * .06 + uu * 1.28 - A3(0, 0, PW / 2), KATRAN, 'koyu', p, n=-n)
            if U.d == 0: [diken(U, c + uu * o + A3(0, 0, q) + n * .10, n, .15, .55, p) for o in (-.52, .52) for q in (-1.5, -.5, .5, 1.5)]
            # içerisi: döşeme, sırt perdesi (ateş ışığı vurur), balista
            if U.d < 2:
                x1 = abs(kw(k, PY0, 1)[0]) - .1; kare(U, (s * .7, 3.35, k - PW / 2 - .4), (s * .7, 3.35, k + PW / 2 + .4), (s * x1, 3.35, k + PW / 2 + .4), (s * x1, 3.35, k - PW / 2 - .4), KALAS, 'koyu', h + '_govde.ic', n=(0, 1, 0)); X = .9
                a, b, c_, d_ = A3(s * X, 3.35, k - PW / 2 - .6), A3(s * X, 3.35, k + PW / 2 + .6), A3(s * X, 7.6, k + PW / 2 + .6), A3(s * X, 7.6, k - PW / 2 - .6); kare(U, a, b, c_, d_, ICISIK, [.42, .17, .055], f'{h}_ic{D}{i}.a', uv=(0, 0, 1, 1), n=(s, 0, 0), ton=0)
                for e in (-1, 1): z = k + e * (PW / 2 + .55); kare(U, (s * X, 3.35, z), (s * (x1 - .45), 3.35, z), (s * (x1 - 1.6), 7.6, z), (s * X, 7.6, z), ICISIK, [.20, .075, .022], f'{h}_ic{D}{i}.a', uv=(.5, 0, 1.6, 1), n=(0, 0, -e), ton=0)
                topcuk(U, f'{h}_t{D}{i}', A3(s * 4.35, 3.35, k), 1.22)
        # ön ve arka duvar, üst güverte
    for z, n, h in ((ZB, -1, 'o'), (ZS, 1, 'k')):
        a, b = abs(kw(z, 2.9, 1)[0]), abs(kw(z, YU, 1)[0]); kare(U, (-a, 2.9, z), (a, 2.9, z), (b, YU, z), (-b, YU, z), PLAKA, 'levhakoyu', h + '_govde.kasa_r', uv=(0, 0, 12, 5.1), n=(0, 0, n))
    for h, z0, z1 in (('o', ZB, ZK), ('k', ZK, ZS)):
        n = (5, 3, 2)[U.d]; zz = np.linspace(z0, z1, n); e = np.array([abs(kw(z, YU, 1)[0]) for z in zz]); X = np.linspace(-1, 1, 5 if U.d == 0 else 3); U.yuzey(np.stack([np.outer(X, e), np.full((len(X), n), YU), np.tile(zz, (len(X), 1))], -1), 'gri', h + '_govde.ust', KALAS); U.yuzey(np.stack([np.outer(X, e), np.full((len(X), n), YU - .28), np.tile(zz, (len(X), 1))], -1), 'koyu', h + '_govde.ust', KALAS) if U.d == 0 else None
    # mazgallı siper: demir yüzlü dişler
    for s in S1:
        n = (22, 22, 8)[U.d]; zz = np.linspace(ZB + .2, ZS - .2, n + 1)
        for i in range(n):
            z = (zz[i] + zz[i + 1]) / 2; w = (zz[i + 1] - zz[i]) * .66; c = kw(z, YU + .62, s, .10)
            if U.d == 1: kare(U, kw(z - w / 2, YU + .1, s, .06), kw(z + w / 2, YU + .1, s, .06), kw(z + w / 2, YU + 1.22, s, .06), kw(z - w / 2, YU + 1.22, s, .06), DEMIR, 'kara', yar(z) + '_govde.siper_' + Yy(s), n=KN(s))
            elif U.d < 2: cubuk(U, kw(z - w / 2, YU + .66, s, -.08), kw(z + w / 2, YU + .66, s, -.08), 1.12, .16, KN(s), 'kara', yar(z) + '_govde.siper_' + Yy(s), pah=.06)
            else: kare(U, kw(zz[i], YU, s, .1), kw(zz[i + 1], YU, s, .1), kw(zz[i + 1], YU + .9, s, .1), kw(zz[i], YU + .9, s, .1), PLAKA, 'levhakoyu', yar(z) + '_govde.siper_' + Yy(s), n=KN(s))
def diken(U, c, n, r, h, par, renk='celik'):
    """dört yüzlü demir diken"""
    n, y, u = eksenler(n, (0, 1, 0) if abs(birim(np.asarray(n, float))[1]) < .9 else (0, 0, 1)); q = [y, u, -y, -u]; V = np.array([w for k in range(4) for w in (c + q[k] * r, c + q[(k + 1) % 4] * r, c + n * h)]); N = np.repeat([birim(q[k] + q[(k + 1) % 4] + n * .35) for k in range(4)], 3, 0); z, U.zorla = U.zorla, True; U.koy(V, U._yon(V, np.arange(12).reshape(4, 3), N), N, V[:, [2, 1]] * .5 + 9, DEMIR, renk, par); U.zorla = z
def topcuk(U, on, p, s):
    """kepenk ardındaki ağır balista: az parça. on+'g' gövde (sapma, eğim), 'l' 'r' kollar, 'k' kızak ve cıvata. -Z'ye bakar; mil p + 1.42 s"""
    G, L, R_, K, CI = on + 'g.a', on + 'l.a', on + 'r.a', on + 'k.a', on + 'c.a'; q = lambda x, y, z: p + A3(x, y, z) * s; h = 1.54; zc = -1.25; d1 = U.d; z, U.zorla = U.zorla, True
    [cubuk(U, q(e * .27, .0, .0), q(e * .27, 1.62, .0), .30 * s, .14 * s, (e, 0, 0), 'koyu', on[0] + '_govde.ic', TAHTA) for e in S1]
    U.kiris(q(0, h, -1.85), q(0, h, 1.70), .27 * s, .24 * s, 'mese', G, bol=1); [cubuk(U, q(-.86, h + k * .40, zc + .11), q(.86, h + k * .40, zc + .11), .17 * s, .24 * s, (0, 0, -1), 'kara', G) for k in S1]
    for e in S1:
        U.boru([q(e * .54, h - .46, zc), q(e * .54, h + .46, zc)], .12 * s, 'halat', G, HALAT, 6, False)
        a = q(e * .54, h, zc); d = A3(e, 0, 0); par = R_ if e > 0 else L; U.boru([a, a + d * .62 * s, a + d * 1.22 * s], np.array([.085, .068, .038]) * s, 'acik', par, TAHTA, 5); U.boru([a + d * 1.20 * s, q(0, h + .165, zc - .3)], .020 * s, 'krem', on + ('r' if e > 0 else 'l') + '.ip', HALAT, 3, False, par2=K, w2=[0., 1.])
        if d1 == 0: cubuk(U, q(e * .70, h - .32, zc - .06), q(e * .70, h + .32, zc - .06), .30 * s, .07 * s, (0, 0, -1), 'levhakoyu', G)
    U.boru([q(0, h + .185, zc - .3), q(0, h + .185, zc - 1.95)], .045 * s, 'acik', CI, TAHTA, 4, False); b = q(0, h + .185, zc - 1.90); U.cevir([(0, .42 * s), (.085 * s, .12 * s), (.03 * s, -.06 * s)], b, (0, 0, -1), 'celik', CI, DEMIR, 4, keskin=20); cubuk(U, q(0, h + .12, zc - .30), q(0, h + .12, zc + .12), .12 * s, .10 * s, (0, 1, 0), 'demir', K); U.zorla = z
# ---------------------------------------------------------------- baş kasara, mahmuz, çapalar, baston
def bas(U):
    ZA = -16.6; YD = 7.6; YB = 8.75
    def bp(z, y, s, pay=0.): f = (y - 3.) / 5.7; return A3(s * (float(T.b(ha(z))) + .22 + .42 * f * f + pay - .10 * f), y, z)
    nt = (13, 7, 4)[U.d]; zz = -30 + 13.4 * np.linspace(0, 1, nt) ** 1.25; zz[0] = -29.93
    for s in S1:
        ny = (5, 3, 2)[U.d]; P = np.stack([[bp(z, kar(wal(z) - .1, YB, f), s) for z in zz] for f in np.linspace(0, 1, ny)]); U.yuzey(P, 'tar', 'o_govde.bas', KATRAN)
        if U.d < 2:
            Q = np.stack([[bp(z, kar(YD - .1, YB, f), s, -.20) for z in zz] for f in (0., 1.)]); U.yuzey(Q, 'koyu', 'o_govde.bas', KATRAN)
            # iki sıra levha: burnu saran zırh
            for r, (y0, y1) in enumerate(((4.75, 6.35), (6.40, 8.0))):
                n = (7, 4)[U.d]; a = np.linspace(-29.2, ZA - .1, n + 1) - (.5 if r else 0) * 0
                for i in range(n):
                    z = (a[i] + a[i + 1]) / 2; p0, p1, p2 = bp(a[i], (y0 + y1) / 2, s, .05), bp(a[i + 1], (y0 + y1) / 2, s, .05), bp(z, y1, s, .05); n_ = birim(np.cross(p1 - p0, p2 - (p0 + p1) / 2)); n_ = n_ if n_[0] * s > 0 else -n_; w = np.linalg.norm(p1 - p0); plaka(U, (p0 + p1) / 2 + n_ * .06, n_, (0, 1, 0), w - .05, y1 - y0, f'o_lb{Yy(s)}{i}.a' if r and i % 2 else 'o_govde.levbas')
            m = (12, 6)[U.d]; a = -30 + 13.3 * np.linspace(0.004, 1, m + 1) ** 1.2; kusakS(U, [bp(z, YB - .06, s, -.12) for z in a], np.tile([0, 1, 0], (m + 1, 1)), .42, .20, 'koyu', lambda c: 'o_govde.bas', KALAS)
            [cubuk(U, bp(z - .42, YB + .55, s, -.15), bp(z + .42, YB + .55, s, -.15), .95, .14, (s, 0, -.2), 'levhakoyu', 'o_govde.bas', pah=.05) for z in np.linspace(-27.2, ZA - .8, (8, 5)[U.d])]
    U.kiris((0, 8.2, -30.6), (0, 9.4, -30.3), .5, .5, 'koyu', 'o_govde.bas', bol=1)
    tt = zz; e = np.array([bp(z, YD, 1)[0] - .18 for z in tt]); X = np.linspace(-1, 1, 5 if U.d == 0 else 3); U.yuzey(np.stack([np.outer(X, e), np.full((len(X), nt), YD), np.tile(tt, (len(X), 1))], -1), 'gri', 'o_govde.bas', KALAS)
    a = bp(ZA, YD, 1)[0]; kare(U, (-a, 2.9, ZA), (a, 2.9, ZA), (a, YD, ZA), (-a, YD, ZA), KATRAN, 'tarkoyu', 'o_govde.bas', n=(0, 0, 1)); U.kiris((-a, YD + .5, ZA + .02), (a, YD + .5, ZA + .02), 1.0, .14, 'koyu', 'o_govde.bas', KALAS, yukari=(0, 0, 1), bol=2) if U.d < 2 else None
    [U.kiris((0, y, -29.2), (0, y, -30.5), w, .9, 'tarkoyu', 'o_govde.bas', bol=1) for y, w in ((3.4, 1.7), (5.2, 2.6), (7.2, 2.4))]  # yüzün oturduğu takozlar
    # baston (öne uzanan direk) ve altındaki payanda
    U.boru([(0, 8.0, -25.5), (0, 10.6, -31.5), (0, 13.6, -38.6)], [.36, .32, .16], 'koyu', 'o_govde.bas', TAHTA, 8); [U.kusak((0, y, z), (0, .42, -1), .74 - k * .08, .74 - k * .08, .20, .03, 'o_govde.bas', percin=False) for k, (y, z) in enumerate(((9.5, -28.9), (11.0, -32.4), (12.1, -35.0)))]
    # mahmuz: demir kaplı üç dişli gaga
    M = 'o_mahmuz.a'; z, U.zorla = U.zorla, True
    U.kiris((0, .25, -28.6), (0, .20, -36.0), 1.55, 1.75, 'levhakoyu', M, PLAKA, incel=.42, bol=(3 if U.d == 0 else 1), pah=.16)
    for y, w in ((.95, 1.0), (.20, 1.35), (-.55, 1.0)): U.kiris((0, y * 1.0 + .0, -32.6), (0, y * .72 + .10, -37.4), w * 1.5, .20, 'demir', M, DEMIR, incel=.34, bol=1, pah=.03)
    U.kiris((0, .95, -32.8), (0, .72, -37.2), .26, .30, 'demir', M, DEMIR, incel=.5, bol=1)
    if U.d < 2: [U.kusak((0, .22, z_), (0, 0, -1), 1.62 - k * .19, 1.84 - k * .21, .30, .05, M, percin=False) for k, z_ in enumerate((-29.6, -31.0, -32.4))]
    U.zorla = z
    # çapalar: iki yanda, zincirleriyle
    for s in S1:
        C = f'o_capa{Yy(s)}.a'; p = bp(-22.6, 6.6, s, .75); U.kiris(bp(-22.6, 8.4, s, -.8), bp(-22.6, 8.7, s, 1.0), .34, .38, 'koyu', 'o_govde.bas', bol=1) if U.d < 2 else None
        if U.d == 2: U.boru([p + [0, 1.3, 0], p + [0, -1.7, 0]], .16, 'kara', C, DEMIR, 3); U.boru([p + [0, -.9, -1.0], p + [0, -1.7, 0], p + [0, -.9, 1.0]], .16, 'kara', C, DEMIR, 3); continue
        U.boru([p + [0, 1.45, 0], p + [0, -1.7, 0]], [.11, .15], 'kara', C, DEMIR, 5, False); q = np.linspace(-1.05, 1.05, 7 if U.d == 0 else 4); U.boru([p + A3(0, -1.75 + 1.25 * (1 - math.cos(a)), 1.45 * math.sin(a)) for a in q], [.08, .15, .16, .18, .16, .15, .08] if U.d == 0 else .15, 'kara', C, DEMIR, 4, False); cubuk(U, p + [-s * .1, 1.15, -1.1], p + [-s * .1, 1.15, 1.1], .22, .20, (s, 0, 0), 'koyu', C, TAHTA); [cubuk(U, p + [0, -.95, e * 1.18], p + [0, -.55, e * 1.52], .42, .07, (0, 1, e), 'kara', C) for e in S1] if U.d == 0 else None
        zincir2(U, [p + [0, 1.55, 0], bp(-22.6, 8.5, s, .85)], .55, .06, C); zincir2(U, [bp(-26.4, 5.4, s, .06), kar(bp(-26.4, 5.4, s, .06), p + [0, 1.5, 0], .5) - [0, .9, 0], p + [0, 1.5, 0]], .92, .09, C)
    agatar(U, 'o_n0', A3(0, YD, -23.2))
def agatar(U, on, p):
    """ağ atar: döner tablada burulmalı kol, ucunda kepçe; ağ topak halinde bekler. on+'d' taban döner, 'k' kol (dönme ekseni p + 1.3 m), 'y' yük"""
    D, K, L = on + 'd.a', on + 'k.a', on + 'y.a'; q = lambda x, y, z: p + A3(x, y, z)
    if U.d == 2: U.kiris(q(0, .5, -1.1), q(0, .5, 1.3), 1.6, .8, 'koyu', D, bol=1); U.kiris(q(0, 1.3, 0), q(0, 1.7, 3.0), .3, .3, 'koyu', K, bol=1); return
    U.cevir([(1.55, 0), (1.55, .22), (1.35, .30)], p, (0, 1, 0), 'kara', D, DEMIR, 14, n2=6); U.disk(q(0, .30, 0), (0, 1, 0), 1.36, 'koyu', D, KALAS, 14)
    for s in S1: U.kiris(q(s * .78, .42, -1.35), q(s * .78, .42, 1.5), .22, .26, 'mese', D, bol=1); U.kiris(q(s * .78, .5, -.55), q(s * .78, 1.75, -.02), .18, .20, 'mese', D, yukari=(1, 0, 0), bol=1); U.kiris(q(s * .78, .5, .75), q(s * .78, 1.6, .06), .16, .18, 'koyu', D, yukari=(1, 0, 0), bol=1); U.cevir([(.26, 0), (.26, .10), (.12, .16)], q(s * .88, 1.3, 0), (s, 0, 0), 'demir', D, DEMIR, 8)
    U.kiris(q(-.82, 1.86, -.10), q(.82, 1.86, -.10), .24, .22, 'koyu', D, bol=1); U.boru([q(-.84, 1.3, 0), q(.84, 1.3, 0)], .19, 'halat', D, HALAT, 7, False)
    U.kiris(q(0, 1.3, -.1), q(0, 1.3, 2.75), .22, .24, 'acik', K, incel=.7, bol=2); [U.kusak(q(0, 1.3, z), (0, 0, 1), .21, .23, .12, .02, K, percin=False) for z in ((.6, 1.5, 2.3) if U.d == 0 else ())]
    U.cevir([(.0, -.02), (.34, .02), (.56, .22), (.62, .40), (.55, .40), (.32, .12), (0, .08)] if U.d == 0 else [(0, 0), (.40, .05), (.60, .40)], q(0, 1.42, 3.10), (0, 1, 0), 'demir', K, DEMIR, 9)
    z, U.zorla = U.zorla, True; kaya_agi(U, q(0, 1.98, 3.10), .52, L); U.zorla = z
def kaya_agi(U, c, r, par):
    """dürülmüş ağ topağı: halat yumağı, aralarından gülleler sarkar"""
    for k in range((3, 2)[min(U.d, 1)]): a = k * .9; e = birim(A3(math.sin(a * 2.1), math.cos(a * 1.3), math.cos(a * 2.7))); _, y, u = eksenler(e); w = np.linspace(0, 2 * math.pi, 8 if U.d == 0 else 5); U.boru(c + (y * np.cos(w)[:, None] + u * np.sin(w)[:, None] * .82) * r * (.82 + .06 * (k % 3)) + e * (k % 3 - 1) * r * .30, r * .24, 'halat', par, HALAT, 4, False)
    for k in range((6, 0)[min(U.d, 1)]): a = k * 1.05; w = A3(math.cos(a), -.30 + .5 * (k % 2), math.sin(a)); U.cevir([(0, .13), (.12, 0), (0, -.13)], c + w * r * 1.05, (0, 1, 0), 'kara', par, DEMIR, 6)
# ---------------------------------------------------------------- kıç kale
HARF = dict(D=(.70, [(0, 0, 0, 1), (0, 1, .42, 1), (.42, 1, .70, .74), (.70, .74, .70, .26), (.70, .26, .42, 0), (.42, 0, 0, 0)]), E=(.58, [(0, 0, 0, 1), (0, 1, .58, 1), (0, .52, .46, .52), (0, 0, .58, 0)]), M=(.88, [(0, 0, 0, 1), (0, 1, .44, .38), (.44, .38, .88, 1), (.88, 1, .88, 0)]), I=(.10, [(.05, 0, .05, .80)]), R=(.64, [(0, 0, 0, 1), (0, 1, .46, 1), (.46, 1, .64, .80), (.64, .80, .64, .66), (.64, .66, .46, .48), (.46, .48, 0, .48), (.26, .48, .64, 0)]), N=(.68, [(0, 0, 0, 1), (0, 1, .68, 0), (.68, 0, .68, 1)]))
def yazi(U, metin, c, n, boy, par, ara=.24):
    """tahtaya çakılmış dövme tunç harfler; İ'nin noktası ayrı perçin"""
    n, _, u = eksenler(n); y = np.cross(u, n); gen = [.42 if ch == ' ' else HARF['I' if ch == 'İ' else ch][0] + ara for ch in metin]; x = -(sum(gen) - ara) / 2 * boy; k = .17 * boy; c = np.asarray(c, float); zz, U.zorla = U.zorla, True
    for ch, g in zip(metin, gen):
        if ch != ' ':
            for a0, b0, a1, b1 in HARF['I' if ch == 'İ' else ch][1]:
                p, q = [c + y * (x + a * boy) + u * (b - .5) * boy for a, b in ((a0, b0), (a1, b1))]; d = birim(q - p) * k * .42; cubuk(U, p - d, q + d, k, .15 * boy, n, 'tunc', par, uclar=U.d == 0, pah=.03 * boy)
            if ch == 'İ': U.cevir([(0, .09 * boy), (.09 * boy, .05 * boy), (.115 * boy, 0)], c + y * (x + .05 * boy) + u * .53 * boy, n, 'tunc', par, DEMIR, 7)
        x += g * boy
    U.zorla = zz
KAT = [dict(z0=15.6, z1=30.4, y0=2.9, y1=8.0), dict(z0=18.6, z1=31.3, y0=8.0, y1=11.6), dict(z0=23.2, z1=32.0, y0=11.6, y1=14.6)]
kb0 = lambda z, y: float(T.b(np.minimum(ha(z), .999))) + .22 - (y - 2.9) * .10; kb1 = lambda z, y: 6.15 - (y - 8.0) * .10 - .012 * (z - 18.6); kb2 = lambda z, y: 5.45 - (y - 11.6) * .11 - .012 * (z - 23.2)
def kic(U):
    KB = (kb0, kb1, kb2)
    for i, K in enumerate(KAT):
        p = ('k_govde.kic', 'k_kale1.a', 'k_kale2.a')[i]; f = KB[i]; z0, z1, y0, y1 = K['z0'], K['z1'], K['y0'], K['y1']; n = (6, 4, 2)[U.d]; zz = np.linspace(z0, z1, n)
        for s in S1:
            alt = lambda z: max(wal(min(z, 30)) - .1, y0) if i == 0 else y0; P = np.stack([[A3(s * f(z, kar(alt(z), y1, q)), kar(alt(z), y1, q), z) for z in zz] for q in np.linspace(0, 1, 3 if U.d < 2 else 2)]); U.yuzey(P, 'tar', p, KATRAN)
            if U.d < 2: # köşe ve ara dikmeler, kat kirişleri
                [cubuk(U, A3(s * f(z, alt(z)), alt(z), z), A3(s * f(z, y1), y1, z), .30, .17, (s, 0, 0), 'koyu', p, TAHTA, False) for z in np.linspace(z0 + .15, z1 - .15, (5 if i == 0 else 4) if U.d == 0 else 3)]; cubuk(U, A3(s * f(z0, y1), y1 - .05, z0 - .1), A3(s * f(z1, y1), y1 - .05, z1 + .1), .38, .24, (s, 0, 0), 'koyu', p, TAHTA)
        # arka ve ön yüz, güverte
        for z, nz in ((z1, 1), (z0, -1)):
            if i == 0 and nz < 0: continue
            y00 = 3.4 if i == 0 else y0; a, b = f(z, y00), f(z, y1); kare(U, (-a, y00, z), (a, y00, z), (b, y1, z), (-b, y1, z), KATRAN, 'tar' if nz > 0 else 'tarkoyu', p, n=(0, 0, nz), uv=(0, 0, 2 * a, y1 - y00))
        X = np.linspace(-1, 1, 3); U.yuzey(np.stack([np.outer(X, [f(z, y1) for z in zz]), np.full((3, n), y1), np.tile(zz, (3, 1))], -1), 'gri', p, KALAS)
    # kaleyi kuşatan demir levhalar (kıç kale açılınca düşerler)
    if U.d < 2:
        no = 0
        for s in S1:
            for (y0, y1), f, za, zb, n in (((4.9, 6.7), kb0, 16.2, 29.6, 5 if U.d == 0 else 3), ((8.25, 9.3), kb1, 19.0, 30.8, 4 if U.d == 0 else 2)):
                for j in range(n): a, b = kar(za, zb, j / n), kar(za, zb, (j + 1) / n); z = (a + b) / 2; y = (y0 + y1) / 2; plaka(U, (s * (f(z, y) + .14), y, z), (s, .10, 0), (0, 1, 0), b - a - .06, y1 - y0 - .04, f'k_lk{no}.a' if j % 2 == 0 else ('k_govde.levkic' if f is kb0 else 'k_kale1.lev')); no += j % 2 == 0
        for x in ((-3.6, -1.2, 1.2, 3.6) if U.d == 0 else ()): plaka(U, (x, 4.35, 30.44), (0, 0, 1), (0, 1, 0), 2.34, 1.35, f'k_lk{no}.a' if x < 0 else 'k_govde.levkic'); no += x < 0
    # pencereler: arkada iki sıra, yanlarda birer
    [pencere(U, (x, 10.0, 31.32), (0, 0, 1), 1.25, 1.75, 'k_kale1.cam') for x in (-4.4, -2.2, 0, 2.2, 4.4)]; [pencere(U, (x, 13.05, 32.02), (0, 0, 1), 1.15, 1.45, 'k_kale2.cam') for x in (-3.45, -1.15, 1.15, 3.45)]
    [[pencere(U, (s * (kb1(z, 10.4) + .03), 10.45, z), (s, .10, 0), 1.0, 1.3, 'k_kale1.cam') for z in (21.4, 25.0, 28.6)] for s in S1]; [[pencere(U, (s * (kb2(z, 13.1) + .03), 13.15, z), (s, .10, 0), .95, 1.2, 'k_kale2.cam') for z in (25.4, 29.2)] for s in S1] if U.d < 2 else None
    # balkon: kıç galeri
    if U.d < 2:
        kare(U, (-5.7, 8.15, 31.3), (5.7, 8.15, 31.3), (5.7, 8.15, 32.75), (-5.7, 8.15, 32.75), KALAS, 'gri', 'k_kale1.balkon', n=(0, 1, 0)); U.kiris((-5.8, 8.05, 32.7), (5.8, 8.05, 32.7), .30, .26, 'koyu', 'k_kale1.balkon', bol=2); U.kiris((-5.8, 9.05, 32.7), (5.8, 9.05, 32.7), .14, .12, 'gri', 'k_kale1.balkon', bol=2); [cubuk(U, (x, 8.1, 32.68), (x, 9.0, 32.68), .12, .12, (0, 0, 1), 'koyu', 'k_kale1.balkon', TAHTA, False) for x in np.linspace(-5.7, 5.7, 15 if U.d == 0 else 7)]
        [U.kiris((x, 6.95, 30.5), (x, 8.0, 32.4), .26, .30, 'koyu', 'k_kale1.balkon', yukari=(1, 0, 0), bol=1) for x in ((-5.2, -2.6, 0, 2.6, 5.2) if U.d == 0 else (-5.2, 5.2))]; [[U.kiris((s * 5.75, h, 31.3), (s * 5.75, h, 32.7), .12, .12, 'gri', 'k_kale1.balkon', bol=1) for h in (9.05,)] for s in S1]
    # ad levhası
    U.kiris((-5.25, 6.35, 30.52), (5.25, 6.35, 30.52), 1.75, .22, '#59483b', 'k_ad.a', TAHTA, yukari=(0, 0, 1), bol=2, pah=.06); [U.kiris((-5.4, 6.35 + e * .92, 30.58), (5.4, 6.35 + e * .92, 30.58), .20, .30, 'tunc', 'k_ad.a', DEMIR, yukari=(0, 0, 1), bol=1) for e in S1] if U.d < 2 else None
    if U.d < 2: yazi(U, 'DEMİR NİNE', (0, 6.30, 30.68), (0, 0, 1), 1.12, 'k_ad.a')
    # küpeşteler: iki üst güvertenin mazgalları
    for (y, z0, z1, f, p) in ((8.0, 15.8, 18.4, kb0, 'k_govde.kic'), (11.6, 18.7, 23.0, kb1, 'k_kale1.a'), (14.6, 23.3, 31.9, kb2, 'k_kale2.a')):
        for s in S1:
            m = max(2, int((z1 - z0) / (1.35 if U.d == 0 else 2.6))); zz = np.linspace(z0, z1, m + 1)
            if U.d == 2: kare(U, (s * f(z0, y), y, z0), (s * f(z1, y), y, z1), (s * f(z1, y), y + .9, z1), (s * f(z0, y), y + .9, z0), PLAKA, 'levhakoyu', p, n=(s, 0, 0)); continue
            [cubuk(U, A3(s * (f(zz[i], y) - .06), y + .55, zz[i] + .1), A3(s * (f(zz[i + 1], y) - .06), y + .55, zz[i] + (zz[i + 1] - zz[i]) * .68), 1.05, .15, (s, 0, 0), 'levhakoyu', p, pah=.05) for i in range(m)]
    for y, z, w, p in ((14.6, 32.0, 5.0, 'k_kale2.a'), (14.6, 23.2, 5.0, 'k_kale2.a'), (11.6, 18.6, 5.7, 'k_kale1.a')):
        m = (7, 4, 1)[U.d]; xx = np.linspace(-w, w, m + 1); [cubuk(U, (xx[i] + .08, y + .55, z), (xx[i] + (xx[i + 1] - xx[i]) * (.68 if m > 1 else 1), y + .55, z), 1.05, .15, (0, 0, 1 if z > 30 else -1), 'levhakoyu', p, pah=.05) for i in range(m)]
    # tepedeki taç arması ve üç büyük fener
    if U.d < 2: tac3(U, (0, 15.0, 32.12), 2.1, 'k_kale2.a')
    for i, (x, y, k) in enumerate(((-3.7, 16.1, 1.55), (0, 17.6, 2.0), (3.7, 16.1, 1.55))):
        if U.d < 2: U.boru([(x, 14.4, 32.0), (x, y - .9, 32.5), (x, y - .30, 32.6)], [.13, .10, .09], 'kara', 'k_kale2.a', DEMIR, 6, False)
        fener(U, (x, y, 32.6), k, f'k_fener{i}.a', n=8 if U.d == 0 else 6)
    # dümen, dümen dolabı, vinç, ağ atar
    U.kiris((0, -3.1, 31.1), (0, 4.3, 30.6), 2.0, .34, 'tarkoyu', 'k_dumen.a', KATRAN, yukari=(1, 0, 0), bol=2); [U.kiris((0, y, 29.9), (0, y, 31.9), .42, .14, 'kara', 'k_dumen.a', DEMIR, bol=1) for y in (-1.6, .6, 2.8)] if U.d < 2 else None
    if U.d < 2: U.tekerlek((0, 12.95, 20.9 - 2.0), (0, 0, 1), .95, .10, 6, 'k_carh.a'); U.kiris((0, 11.6, 19.15), (0, 13.0, 19.15), .30, .30, 'koyu', 'k_kale1.a', bol=1)
    vinc(U); agatar(U, 'k_n1', A3(0, 11.6, 21.3)) if U.d < 2 else agatar(U, 'k_n1', A3(0, 11.6, 21.3))
def tac3(U, c, r, par):
    """Demir Kral'ın tacı: üç dişli, düz demirden kesme"""
    c = np.asarray(c, float); U.kiris(c + [-r * .92, 0, 0], c + [r * .92, 0, 0], .42, .16, 'tunc', par, DEMIR, yukari=(0, 0, 1), bol=1)
    for x, h, w in ((-.62, .95, .36), (0, 1.35, .42), (.62, .95, .36)): a = c + [x * r, .22, 0]; U.kiris(a, a + [0, h * r * .9, 0], w * r * 1.5, .14, 'tunc', par, DEMIR, yukari=(0, 0, 1), incel=.10, bol=1, pah=.02); U.cevir([(0, .17), (.17, 0), (0, -.17)], a + [0, h * r * .9 + .12, 0], (0, 0, 1), 'tunc', par, DEMIR, 6)
HOK = A3(-8.15, 18.3, 27.6)   # vincin ucu: kafes buradan sarkar
def vinc(U):
    V = 'k_vinc.a'; k = A3(-2.7, 14.6, 26.4); U.boru([k, k + [0, 5.2, 0]], [.26, .18], 'koyu', V, TAHTA, 7); U.boru([k + [0, .9, 0], HOK + [.25, .35, 0]], [.22, .13], 'mese', V, TAHTA, 6)
    if U.d < 2: [U.halat([k + [0, 5.0, 0], kar(k + [0, .9, 0], HOK + [.25, .35, 0], t)], .035, par=V) for t in (.55, .97)]; U.kiris(k + [-.7, .28, -.7], k + [.7, .28, .7], .22, .3, 'koyu', V, bol=1); U.kiris(k + [-.7, .28, .7], k + [.7, .28, -.7], .22, .3, 'koyu', V, bol=1); U.cevir([(.20, -.4), (.20, .4)], k + [.55, 1.3, 0], (0, 0, 1), 'halat', V, HALAT, 8); U.cevir([(0, .09), (.20, .07), (.20, -.07), (0, -.09)], HOK + [.05, .20, 0], (0, 0, 1), 'demir', V, DEMIR, 9)
# ---------------------------------------------------------------- direkler, yelkenler, armalar
DIREK = [dict(z=-18.2, y0=7.6, y1=27., y2=37., r=.44, alt=(21.0, 15.4, 12.6), ust=(31.6, 10.2, 22.3), can=26.0), dict(z=-1.3, y0=8.2, y1=33., y2=46., r=.54, alt=(26.2, 20.2, 13.2), ust=(39.4, 13.2, 27.6), can=32.0), dict(z=16.9, y0=8.0, y1=24., y2=35., r=.40, alt=None, ust=None, can=None)]
def yelken2(U, par, y0, y1, w0, w1, z, sis, arma=False, nu=19, nv=15, tohum=1, renk='yel'):
    """kara yelken: şişkin, eteği yıpranmış ve yırtık, kenarı halatlı; arma kat 12"""
    rn = np.random.default_rng(tohum); et = rn.uniform(-.5, .75, 40); f = lambda u, v: np.stack([(u - .5) * kar(w0, w1, v) * (1 - .04 * np.sin(math.pi * v)), kar(y0, y1, v) + .40 * np.sin(math.pi * u) * v ** 3 + v ** 7 * np.interp(np.asarray(u) * 39, np.arange(40), et) * .9, z - sis * np.sin(math.pi * np.clip(u, 0, 1)) ** .75 * np.sin(math.pi * np.clip(v * .82 + .06, 0, 1)) ** .8], -1); ym = kar(y0, y1, .46); k0 = len(U.P)
    def boya(u, v): e = np.minimum(np.minimum(u, 1 - u) * w0, np.minimum(v, 1 - v) * (y0 - y1)); q = np.floor(u * 9.999) * 7 + np.floor(v * 3.999) * 3; return kar(renk_(renk) * (.86 + .34 * ((q * 37.7) % 1))[:, None], renk_('yelkenar') * .55, ss(.34, .20, e)[:, None] * (U.d < 2))
    U.bez(f, nu, nv, renk, par, lambda u, v: .10 + .90 * (np.sin(math.pi * u) * np.sin(math.pi * np.clip(v, 0, .97))) ** .6, boya=boya, uvf=lambda u, v: np.stack([16 + (u - .5) * kar(w0, w1, v), 16 + ym - kar(y0, y1, v)], 1))
    if arma: kat_yap(U, ARMA, k0)
    if U.d == 0:
        for eks, sab in ((1, 0), (1, 1), (0, 1)): k = np.linspace(0, 1, 7); U.halat(f(np.full(7, float(sab)), k) if eks else f(k, np.full(7, 1.)), .05, par=par, n=3)
    return [f(np.array([a]), np.array([1.]))[0] for a in (0., 1.)]
def direkler(U):
    for i, D in enumerate(DIREK):
        h = 'ook'[i]; z, y0, y1, y2, r = D['z'], D['y0'], D['y1'], D['y2'], D['r']; A, B = f'{h}_dr{i}.a', f'{h}_dr{i}.b'; X = f'{h}_ip{i}.a'
        U.boru([(0, y0 - 1.2, z), (0, (y0 + y1) / 2, z), (0, y1, z)], [r, r * .94, r * .80], 'koyu', A, TAHTA, 10); U.boru([(0, y1 - 2.2, z - r * 1.5), (0, y2, z - r * 1.5)], [r * .60, r * .26], 'koyu', B, TAHTA, 8)
        if U.d < 2: [U.cevir([(r * 1.10, -.13), (r * 1.10, .13)], (0, y, z), (0, 1, 0), 'kara', A, DEMIR, 8) for y in np.arange(y0 + 1.6, y1 - 1, 3.1 if U.d == 0 else 6.2)]; [U.kusak((0, y, z - r * .75), (0, 1, 0), r * 1.6, r * 3.2, .34, .05, A, percin=False) for y in (y1 - 1.9, y1 - .25)]
        U.cevir([(0, .30), (.16, .20), (.20, 0), (.10, -.10)] if U.d == 0 else [(0, .3), (.18, 0)], (0, y2, z - r * 1.5), (0, 1, 0), 'tunc', B, DEMIR, 7); u0, v0 = y2 - .5, z - r * 1.5
        U.bez(lambda u, v: np.stack([.10 * np.sin(u * 7 + i), u0 - .35 * u - 1.25 * v * (1 - .72 * u) + .30 * (abs(v - .5) < .2) * ss(.6, 1, u) * 0, v0 + 6.4 * u], -1), 9, 3, 'deniz', B, lambda u, v: u)
        if D['can']: # demir dişli çanaklık
            c = D['can']; U.cevir([(.75, 0), (1.45, 1.15), (1.53, 1.15), (.85, -.10), (.0, -.10)] if U.d < 2 else [(.7, 0), (1.5, 1.15)], (0, c, z), (0, 1, 0), 'tarkoyu', A, KATRAN, 12, n2=6); U.disk((0, c + .12, z), (0, 1, 0), .92, 'koyu', A, KALAS, 10); U.cevir([(1.50, .92), (1.56, .94), (1.56, 1.16), (1.48, 1.18)], (0, c, z), (0, 1, 0), 'kara', A, DEMIR, 12) if U.d < 2 else None
            [U.boru([A3(math.cos(a) * 1.50, c + 1.1, z + math.sin(a) * 1.50), A3(math.cos(a) * 1.72, c + 1.85, z + math.sin(a) * 1.72)], [.06, .008], 'kara', A, DEMIR, 4, False) for a in np.arange(8) * math.pi / 4 + .2] if U.d == 0 else None
        if D['alt']: # iki dörtköşe yelken
            for k, (ys, w, yb) in enumerate((D['alt'], D['ust'])):
                S_ = f'{h}_se{i}{k}.a'; zs = z - r * (1.5 if k == 0 else 2.2) - .25; sk = .24 if k == 0 else .17; U.boru([(-w / 2 - .9, ys - .35, zs), (-w / 4, ys, zs), (0, ys + .06, zs), (w / 4, ys, zs), (w / 2 + .9, ys - .35, zs)], np.array([.45, .85, 1, .85, .45]) * sk, 'koyu', S_, TAHTA, 7); [U.kusak((x * w, ys - .02, zs), (1, 0, 0), sk * 2 * .95, sk * 2 * .95, .16, .03, S_, percin=False) for x in (-.30, .30)] if U.d == 0 else None
                kose = yelken2(U, f'{h}_ye{i}{k}.a', ys - .28, yb, w, w * 1.04, zs - .16, 2.3 if k == 0 else 1.5, i == 1 and k == 0, (17, 15)[k], (11, 9)[k], 3 + i * 2 + k)
                if U.d < 2: [U.halat([kose[a > 0], (a * (kw(z + 5, 8, 1)[0] - .2), y0 + 1.0, z + (6.5 if i else 5.2))] if k == 0 else [kose[a > 0], (a * D['alt'][1] * .46, D['alt'][0], z - .6)], .05, par=X, n=4) for a in S1]; [U.halat([(a * (w / 2 + .7), ys - .3, zs), (0, ys + 5.0 if k == 0 else y2 - 1.2, z - r)], .04, par=X, n=4) for a in S1]
        else: # kıçta latin yelken: uzun eğik seren
            S_ = 'k_se20.a'; a, b = A3(.55, 14.6, 8.4), A3(.55, 33.2, 23.6); U.boru([a, kar(a, b, .4), b], [.15, .24, .09], 'koyu', S_, TAHTA, 7); c = A3(.4, 17.6, 26.3); rn = np.random.default_rng(9)
            def f(u, v): p = a + (b - a) * (.05 + .92 * np.asarray(u)[..., None]); q = kar(a, c, .10) + (c - a) * .90 * np.asarray(u)[..., None] + [0, -.0, 0]; w = np.asarray(v)[..., None]; e = p * (1 - w) + q * w; e[..., 0] += 1.5 * np.sin(math.pi * np.clip(u, 0, 1)) ** .8 * np.sin(math.pi * np.clip(v, 0, 1)) ** .8; e[..., 1] += np.asarray(v) ** 6 * np.sin(np.asarray(u) * 31) * .22; return e
            U.bez(f, 15, 11, 'yel', 'k_ye20.a', lambda u, v: .10 + .90 * (np.sin(math.pi * u) * np.sin(math.pi * np.clip(v, 0, .97))) ** .6, uvf=lambda u, v: np.stack([4 + u * 20, 4 + v * 10], 1), boya=lambda u, v: renk_('yel') * (.86 + .34 * ((np.floor(u * 7.99) * 7 + np.floor(v * 2.99) * 3) * 37.7 % 1))[:, None])
            if U.d < 2: U.halat([c, (1.6, 15.4, 31.6)], .05, par=X, n=4); U.halat([kar(a, b, .42), (0, y2 - 1.4, z - .5)], .05, par=X, n=4); U.halat([a, (0, 8.6, 6.0)], .05, par=X, n=4)
        # çarmıhlar (bordaya inen halatlar), basamakları ve ana gergiler
        if U.d < 2:
            uc = A3(0, y1 - 1.2, z); n = (5, 3)[U.d]; zz = np.linspace(-.5, 5.4, n)
            for s in S1:
                y_ = (lambda q: 8.75 if i == 0 else 8.35 if i == 1 else 8.1)(0); xb = [(abs(kw(z + q, 8.2, 1)[0]) if i == 1 else 6.3 if i == 2 else float(T.b(ha(z + q))) + .3) for q in zz]; alt = [A3(s * xb[j], y_, z + zz[j]) for j in range(n)]; [U.halat([uc + [s * .35, 0, 0], a_], .055, par=X, n=4) for a_ in alt]
                if U.d == 0: [U.halat([kar(alt[j], uc + [s * .35, 0, 0], t) for j in range(0, n, 2)], .026, par=X, n=3) for t in np.linspace(.06, .82, 10 if i == 1 else 8)]
            U.halat([(0, y1 - .6, z), [(0, 13.4, -38.2), (0, 9.2, -16.0), (0, 9.4, .6)][i]], .07, par=X, n=4); U.halat([(0, y2 - .7, z - .6), [(0, 13.6, -38.5), (0, 26.6, -17.6), (0, 32.6, -.6)][i]], .05, par=X, n=4)
# ---------------------------------------------------------------- kürekler, güverte eşyası, demir yüz
KZN = [-13.6 + 2.72 * i for i in range(10)]; KMY = 1.95
def kurekler(U):
    for i, z in enumerate(KZN):
        for s in S1:
            x = float(T.en(ha(z), KMY)); h = yar(z); p = f'{h}_kr{i}{Yy(s)}.a'; U.boru([(s * (x - 2.6), KMY, z), (s * (x + 6.6), KMY, z)], [.095, .08], 'koyu', p, TAHTA, 4, False); [cubuk(U, (s * (x + 6.2), KMY, z), (s * (x + 8.6), KMY, z), .48, .05, (0, 0, e), 'acik', p, TAHTA, False) for e in S1] if U.d == 0 else kare(U, (s * (x + 6.2), KMY - .24, z), (s * (x + 8.6), KMY - .24, z), (s * (x + 8.6), KMY + .24, z), (s * (x + 6.2), KMY + .24, z), TAHTA, 'acik', p, n=(0, 0, 1))
            if U.d < 2: U.disk((s * (x + .13), KMY, z), (s, .12, 0), .34, 'siyah', h + '_govde.kus_' + Yy(s), DEMIR, 6)
def esya(U):
    if U.d == 2: return
    # üst güverte: ızgaralı ambar ağzı, filika, mangallar, sandıklar, halat kangalları, iskele yeri
    for z, h in ((-9.0, 'o'), (6.6, 'k')):
        U.kiris((-1.5, 8.35, z), (1.5, 8.35, z), 3.0, .34, 'koyu', h + '_govde.ust', KALAS, bol=1)
        if U.d == 0: [U.kiris((x, 8.56, z - 1.3), (x, 8.56, z + 1.3), .09, .09, 'kara', h + '_govde.ust', DEMIR, bol=1) for x in (-1.0, -.5, 0, .5, 1.0)]
    TB = Tekne(6.4, 1.9, .55, .35, .45, .30, 2.4, .7, 3, .5, .6); tt = np.linspace(0, 1, 9 if U.d == 0 else 5); gg = np.linspace(0, 1, 5 if U.d == 0 else 3); [U.yuzey(TB.nok(tt[None], gg[:, None]) * [s, 1, 1] * [1, -1, 1] + [2.9, 9.35, 11.3], 'gri', 'k_govde.ust', KALAS) for s in S1]; [U.kiris((1.7, 8.55, z), (4.1, 8.55, z), .2, .6, 'koyu', 'k_govde.ust', bol=1) for z in (9.8, 12.8)]
    for x, z in ((-3.4, -14.6), (3.4, -14.6), (-3.4, 14.2), (3.4, 14.2)): h = yar(z); U.boru([(x, 8.2, z), (x, 9.35, z)], .07, 'kara', h + '_govde.ust', DEMIR, 5, False); U.cevir([(.12, 1.12), (.42, 1.34), (.46, 1.52), (.38, 1.52), (.0, 1.30)], (x, 8.2, z), (0, 1, 0), 'demir', h + '_govde.ust', DEMIR, 7)
    rn = np.random.default_rng(6)
    for x, y, z, w in ((-3.9, 8.2, -6.4, .9), (-3.0, 8.2, -6.7, .7), (-3.8, 9.1, -6.5, .6), (3.6, 8.2, 2.4, .95), (3.4, 8.2, 3.6, .7), (4.3, 7.6, -19.4, .8), (-3.6, 8.2, 8.4, .85)): U.kiris((x, y + w / 2, z - w / 2), (x, y + w / 2, z + w / 2), w * 1.2, w, 'mese' if rn.random() < .5 else 'koyu', yar(z) + '_govde.ust', KALAS, bol=1)
    [fici2(U, (x, y + .5, z), (0, 1, 0), .38, 1.0, yar(z) + '_govde.ust', n=8) for x, y, z in ((3.5, 8.2, -7.0), (4.2, 8.2, -6.4), (-3.2, 8.2, 3.6))] if U.d == 0 else None
    for s in S1: [halka(U, (s * (float(T.en(ha(z), 1.55)) + .34), 1.75, z), (s, .1, 0), .62, yar(z) + '_govde.kus_' + Yy(s), 'siyah') for z in ((-8, 7.4) if U.d == 0 else ())]
    # iskele tarafında bordadan inen basamaklar
    [U.kiris(kw(9.2 - .55, y, -1, .22), kw(9.2 + .55, y, -1, .22), .16, .20, 'gri', 'k_govde.kus_l', bol=1, yukari=(-1, .2, 0)) for y in np.arange(3.2, 8.2, .62)] if False else None
ASF = [(-6.1, 9.9, -16.3), (6.1, 9.9, -16.3), (0, 12.3, -36.6), (-6.0, 9.9, 15.4), (6.0, 9.9, 15.4), (0, 25.4, -18.2), (0, 31.4, -1.3)]
def asma(U):
    """kancadan sarkan küçük fenerler: gemi yalpaladıkça sallanır (grup *_asf<i>, dönme noktası ASF)"""
    for i, (x, y, z) in enumerate(ASF):
        h = yar(z); k = .55 if i < 5 else .8; p = f'{h}_asf{i}.a'
        if U.d < 2 and i in (0, 1, 3, 4): U.boru([(x, 8.2, z), (x, y + .5, z), (x + .0, y + .62, z - .02)], .06, 'kara', h + '_govde.ust', DEMIR, 4, False)
        if U.d < 2: U.boru([(x, y, z), (x, y - k * .5, z)], .02, 'kara', p, DEMIR, 3, False)
        fener(U, (x, y - k * 2.0, z), k, p, n=5) if U.d else fener(U, (x, y - k * 2.0, z), k, p, n=6)
def demiryuz(U):
    D = np.load(LEJ + 'yuz.npz'); d = U.d; V, F = D[f'v{d}'], D[f'f{d}']; N = D[f'n{d}']; r = D[f'c{d}']; z, U.zorla = U.zorla, True; U.koy(V, F, N, D[f'u{d}'], DEMIR, r, 'o_yuz.a', ton=.04)
    for s in S1: # gözler: çukurda yanan iki fener camı
        c = D['goz'] * [s, 1, 1]; U.cevir([(.0, .24), (.20, .17), (.32, .0)] if d < 2 else [(0, .2), (.32, 0)], c, birim(D['gozn'] * [s, 1, 1]), CAM, 'o_goz.a', ISIK, 12 if d == 0 else 7, ton=0, n2=4); U.cevir([(.31, .02), (.36, .10), (.44, .06), (.46, -.06)] if d == 0 else [(.31, .02), (.45, .0)], c, birim(D['gozn'] * [s, 1, 1]), 'kara', 'o_yuz.a', DEMIR, 12, n2=5)
    U.zorla = z
def demirnine(U):
    tekne(U); kasa_(U); bas(U); kic(U); direkler(U); kurekler(U); esya(U); asma(U); demiryuz(U)
OK_ = [[-3.6, 7.6, -20.0, -1.2], [3.6, 7.6, -20.0, 1.2], [-2.0, 7.6, -26.3, -.4], [2.0, 7.6, -26.3, .4], [-4.9, 8.2, -9.6, -1.57], [4.9, 8.2, -9.6, 1.57], [-5.0, 8.2, 1.9, -1.57], [5.0, 8.2, 1.9, 1.57], [-4.8, 8.2, 12.2, -1.57], [4.8, 8.2, 12.2, 1.57], [-4.4, 11.6, 19.8, -1.2], [4.4, 11.6, 19.8, 1.2], [3.9, 14.6, 29.8, 2.2], [3.9, 14.6, 25.0, 1.4]]
BILGI = dict(demirnine=dict(can=2400, r=36, h=46, adet=2, su=1, kati=1, boyut=[60, 15.4, .95], kapi=dict(z=list(KAPI), x=4.35, y=3.35, s=1.22, mil=1.42), mentese=[[round(abs(kw(k, PY1 + .04, 1, .16)[0]), 3), PY1 + .04, k] for k in KAPI], asf=[list(a) for a in ASF], ag=[[0, 7.6, -23.2], [0, 11.6, 21.3]], direk=[[D['y0'], D['z'], D['y2'], round(D['z'] - D['r'] * 1.5, 2), D['alt'][0] if D['alt'] else 0, D['ust'][0] if D['ust'] else 0] for D in DIREK], kanca=HOK.tolist(), latin=[[.55, 14.6, 8.4], [.55, 33.2, 23.6]], mil=[[round(float(T.en(ha(z), KMY)), 3), KMY, z] for z in KZN], kirik=ZK,
    kutu=[[0, .6, -6, 7.4, 2.6, 13], [0, .6, 15, 6.9, 2.6, 13.5], [0, 1.4, -25.5, 4.2, 2.6, 4.6], [0, 5.6, -.5, 6.8, 2.7, 16.0], [0, 6.2, -23.4, 5.4, 2.6, 5.6], [0, .2, -34, .8, 1.0, 3.6], [0, 5.6, 23.1, 6.3, 2.5, 7.5], [0, 9.9, 25, 6.0, 1.8, 6.6], [0, 13.2, 27.7, 5.3, 1.7, 4.6], [0, 22, -18.4, .6, 15, .6], [0, 27, -1.6, .7, 19, .7], [0, 21, 16.7, .55, 14, .55], [0, 16.8, -19.6, 7.8, 4.2, .8, 1], [0, 27, -19.8, 5.2, 4.6, .8, 1], [0, 19.6, -3.0, 10.2, 6.5, .9, 2], [0, 33.4, -3.2, 6.7, 6.0, .9, 2], [.7, 22.5, 18.5, .9, 5.5, 6.5, 3]],
    alev=[[0, 8.8, 5.6, 3.2], [0, 9.0, -9.4, 3.0], [0, 12.4, 25, 3.0], [0, 8.6, -22.5, 2.6]],
    yer=dict(yelken=[[0, 22, -20.2], [0, 25.6, -3.2], [.8, 22.5, 18.8]], kapakI=[[-7.4, 4.85, z, -1.5708] for z in KAPI], kapakS=[[7.4, 4.85, z, 1.5708] for z in KAPI], kasara=[[0, 11, 25]], ag=[[0, 9.8, -23.6], [0, 13.8, 20.9]], fener=[[-3.7, 16.9, 32.6], [0, 18.7, 32.6], [3.7, 16.9, 32.6], [-1, 6.57, -31.7], [1, 6.57, -31.7], [0, 30.0, -1.3], [0, 24.0, -18.2]], kafes=[HOK.tolist()], mahmuz=[[0, .3, -37.4]], iskele=[[-7.6, 3.2, 9.2, -1.5708]], bas=[[0, 6.5, -24]], bel=[[0, 6, 0]],
        okcu=OK_, tayfa=[[-1.3, 7.6, -20.9, .2], [1.3, 7.6, -20.9, -.2], [-1.6, 11.6, 22.6, .3], [1.6, 11.6, 22.6, -.3], [-2.4, 8.2, -11.6, 1.2], [2.2, 8.2, -3.8, -.8], [-2.0, 8.2, 4.4, 2.0], [1.4, 8.2, 13.8, .1], [-2.6, 8.2, -15.2, 0], [-1.6, 14.6, 28.6, -1.4]], dumen=[[0, 11.6, 19.95, 0]]), yanSure=60))
GO = dict(boy=600, en=1180, yuk=50, egim=(10, 26))
if __name__ == '__main__':
    if 'hizli' in sys.argv:
        d = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else 0; hizli('demirnine', d, demirnine, **dict(GO, merkez=(0, 17, 0)))
    else: yap('demirnine', demirnine, ao_uz=3.2, **dict(GO, merkez=(0, 17, 0)))
