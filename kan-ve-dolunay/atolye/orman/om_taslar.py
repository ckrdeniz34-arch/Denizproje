"""Aytaşı halkası: dikit1, dikit2 (dikili taşlar, üç çizik + dolunay oyması), aytasi (ortadaki yassı taş). Oymalar -y yüzünde (halkanın ortasına bakar)."""
import sys; sys.path.insert(0, '.'); from om_ortak import *; from om_kaya import yosun
def yassi(r, hx, hy, h, kes, eg=(0, 0), don=.72):
    """önü düz, köşeleri kırık dikili taş: üst, yan kesikler"""
    V, F = yontma(r, (1, 1, 1), 0, 5); V = np.sign(V) * abs(V / abs(V).max(0)) ** np.array([.40, .45, .30]); V = V * [hx, hy, h / 2 + .6] + [0, 0, h / 2 - .6]; t = np.clip(V[:, 2] / h, 0, 1.1); V[:, 0] *= 1 - .24 * t ** 1.4; V[:, 1] *= 1 - .20 * t; V[:, 0] += eg[0] * t; V[:, 1] = np.maximum(V[:, 1], -hy * .74 + t * .07)
    for d, m in kes: d = nrm(d); x = V @ d - m; V = V - d * np.maximum(0, x)[:, None]
    n = gurultu(V, .9, r.integers(99), 3); on = V[:, 1] < -hy * .66 + t * .07 + .02; return V + nrm(V * [1, 1, .1]) * (n * .06 * ~on)[:, None], F
def oyma(s, z0, k, hy, eg, lod=(0, 1)):
    """dolunay halkası ve altında üç çizik: ışıklı ince yüzler"""
    y = lambda z, h: -hy * .74 - .022 + np.clip(z / h, 0, 1.1) * .07; H = eg[1]; V, F = [], []
    def serit(P, w):
        P = np.array(P, float); T = nrm(np.gradient(P, axis=0)); N = np.stack([-T[:, 1], T[:, 0]], -1); b = len(V); m = len(P); ww = w * np.clip(np.sin(np.linspace(0.12, math.pi - .12, m)) ** .5, .2, 1) if m < 8 else np.full(m, w)
        for p, n, q in zip(P, N, ww): V.extend([(p[0] + n[0] * q, y(p[1] + n[1] * q, H), p[1] + n[1] * q), (p[0] - n[0] * q, y(p[1] - n[1] * q, H), p[1] - n[1] * q)])
        for i in range(m - 1): a = b + i * 2; F.extend([(a, a + 1, a + 3), (a, a + 3, a + 2)])
    c = z0 + 1.05 * k; serit([(math.cos(a) * .30 * k + eg[0] * c / H, c + math.sin(a) * .30 * k) for a in np.linspace(0, TAU, 17)], .040 * k)
    for i in range(3): x = (i - 1) * .24 * k + eg[0] * z0 / H; serit([(x + .16 * k, z0 + .50 * k), (x + .05 * k, z0 + .22 * k), (x - .02 * k, z0 - .06 * k), (x - .14 * k, z0 - .34 * k)], .052 * k)
    V, F = np.array(V), np.array(F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); F[fn[:, 1] > 0] = F[fn[:, 1] > 0][:, ::-1]; s.ag(V, F, V[:, [0, 2]] * .5, 'mermer', (1, 1, 1), lod, isik=1.0, sert=True)
def dikit(ad, tohum, hx, hy, h, kes, eg, z0, k):
    s = Bitki(ad, tohum); V, F = yassi(s.r, hx, hy, h, kes, eg); V0, F0 = sadelestir(V, F, 230); V1, F1 = sadelestir(V, F, 60); s.kati(V0, F0, 'kaya', (1.10, 1.10, 1.12), (0,), 34, yosun(tohum, .7), olc=2.8); s.kati(V1, F1, 'kaya', (1.10, 1.10, 1.12), (1,), 60, yosun(tohum, .7), olc=2.8); oyma(s, z0, k, hy, (eg[0], h))
    for i in range(3): V, F = yontma(s.r, (.30, .26, .20), 9, 3); a = [2.2, 4.4, 5.6][i]; V0, F0 = sadelestir(V + [math.cos(a) * (hx + .25), math.sin(a) * (hy + .22), .06], F, 26); s.kati(V0, F0, 'kaya', (1.05, 1.05, 1.05), (0,), 40, yosun(tohum + i, .8))
    s.carp_kutu(0, 0, hx * 1.8, hy * 1.6, -.5, h * .97); return s.yaz(ao_uzak=2.5)
def dikit1(): return dikit('dikit1', 31, .82, .50, 4.4, [((-.5, .1, 1), 4.02), ((.9, 0, .55), 2.85), ((-.9, .2, .25), 1.45)], (.16, 0), 2.10, 1.0)
def dikit2(): return dikit('dikit2', 44, .92, .46, 3.7, [((.7, .1, .8), 3.05), ((-.3, 0, 1), 3.50), ((.95, -.1, .1), .92)], (-.10, 0), 1.72, .96)
def aytasi():
    s = Bitki('aytasi', 12); r = s.r; V, F = yontma(r, (1, 1, 1), 0, 5); V = np.sign(V) * abs(V / abs(V).max(0)) ** np.array([.36, .36, .34]); V = V * [1.72, .84, .46] + [0, 0, .16]
    for d, m in (((1, .3, .2), 1.62), ((-1, .5, .1), 1.66), ((.6, -1, 0), 1.42), ((-.5, -1, .1), 1.40), ((.2, 1, .3), .92)): d = nrm(d); V = V - d * np.maximum(0, V @ d - m)[:, None]
    ust = V[:, 2] > .55; V = V + nrm(V * [1, 1, .2]) * (gurultu(V, .8, 5, 3) * .05 * ~ust)[:, None]; V0, F0 = sadelestir(V, F, 210); V1, F1 = sadelestir(V, F, 50); s.kati(V0, F0, 'kaya', (1.18, 1.18, 1.20), (0,), 34, yosun(3, .45), olc=2.6); s.kati(V1, F1, 'kaya', (1.18, 1.18, 1.20), (1,), 60, yosun(3, .45), olc=2.6)
    # üstte dolunay halkası, önde üç çizik
    P, F_ = [], []; a = np.linspace(0, TAU, 25)
    for t in a: P += [(math.cos(t) * .52, math.sin(t) * .52, .632), (math.cos(t) * .46, math.sin(t) * .46, .632)]
    for i in range(24): q = i * 2; F_ += [(q, q + 2, q + 3), (q, q + 3, q + 1)]
    s.ag(P, F_, np.array(P)[:, :2] * .5, 'mermer', (1, 1, 1), (0, 1), isik=1.0, sert=True)
    for V, k in ((np.array([1.9, -.9, 0]), .36), (np.array([-2.1, .5, 0]), .42), (np.array([.4, 1.25, 0]), .28)): W, G = yontma(r, (k * 1.2, k, k * .7), 9, 3); V0, F0 = sadelestir(W + V + [0, 0, k * .2], G, 30); s.kati(V0, F0, 'kaya', (1.05, 1.05, 1.05), (0,), 40, yosun(6, .8))
    s.carp_kutu(0, 0, 3.3, 1.55, -.3, .62); return s.yaz(ao_uzak=1.5)
if __name__ == '__main__': sahne.temiz(); dikit1(); dikit2(); aytasi()
