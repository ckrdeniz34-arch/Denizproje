"""Basit renkler: koyu kızıl, sırt ve uçlar kara, karın toprak turuncusu, boynuz dibi kemik rengi"""
from alet import *; import govde as gv, kafa as kf
S = lambda h: np.array([((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92 for c in (int(h[i:i + 2], 16) for i in (0, 2, 4))])
def oyukluk(y, n=6):  # yüzeyin çukurluğu: yumuşatılmış hâle göre içeride kalan yer
    A = _yumusat(y.V, *y.kom, np.full(len(y.V), .6), y.orta); 
    for _ in range(n - 1): A = _yumusat(A, *y.kom, np.full(len(y.V), .6), y.orta)
    return ((y.V - A) * y.N).sum(1)
def deri_rengi(y, d):
    V, N = y.V, y.N; x, yy, z = V.T; a = np.degrees(np.arctan2(x, yy - gv.merkez(z))); g = fr_g(V, .5, 5); g2 = fr_g(V, .12, 6); uz = kay(-1.6, -2.8, yy); bas = kay(-6.1, -6.4, z)
    K, C, F, O = S('520d0a'), S('6d130d'), S('120807'), S('80491f'); r = K + (C - K) * (kay(45, 95, a) * (1 - kay(120, 150, a)))[:, None] * .9
    sirt = np.clip((1 - kay(12, 44, a + 6 * g)) * kay(-3.2, .4, yy) + uz * .92 + .75 * bas * kay(2.02, 2.16, yy) + .5 * bas * kay(-7.55, -7.85, z), 0, .95); r = r + (F - r) * sirt[:, None]; r = r * (1 + .10 * g + .10 * g2)[:, None]
    t = d['tip']; w = (kay(1.03, .90, y.karin_u) * kay(-6.25, -5.75, z))[:, None]; r = r * (1 - w) + (O * (1 + .12 * g + .12 * g2)[:, None]) * w; r[t == 2] = S('5a1512'); r[t == 4] = S('3a100c'); r[t == 3] = r[t == 3] * .85; h = np.clip(oyukluk(y) / .0022, -1, 1); r = r * (1 + np.where(h > 0, .45 * h, .60 * h))[:, None]; return np.clip(r, .002, 1).astype(np.float32)
def fr_g(V, d, t): import firca as fr; return fr.gurultu(V, d, t)
def parca_rengi(p):
    k, t, V = p['kok'], p['tip'], p['v']; r = np.zeros((len(k), 3)); g = fr_g(V, .06, 9); ke, si = S('b59a6c'), S('17120f')
    for q, a, b in ((10, .10, .62), (13, .05, .60)): m = t == q; w = kay(a, b, k[m] + .05 * g[m])[:, None]; r[m] = ke * (1 - w) + si * w
    m = t == 11; w = kay(.0, .75, k[m])[:, None]; r[m] = S('2a100d') * (1 - w) + S('5b3a2c') * w; m = t == 12; w = kay(.0, .45, k[m])[:, None]; r[m] = S('8a6a3e') * (1 - w) + S('d8cba8') * w; m = t == 14; r[m] = S('7a2420'); m = t == 15
    if m.any():
        q = V[m] * [1, 1, 1]; q = np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1) - kf.GOZ; q = birim(q); f, s, u = q @ kf.gf, q @ kf.gs, q @ kf.gu; ac = np.degrees(np.arccos(np.clip(f, -1, 1))); b = np.degrees(np.arctan2(u, s)); iris = S('e08a12') * (1 + .25 * np.sin(np.radians(b * 23)))[:, None]; iris = iris * (1.25 - .75 * kay(10, 40, ac))[:, None]; c = np.where((ac < 42)[:, None], iris, S('2a0d08')); c = np.where(((ac > 38) & (ac < 45))[:, None], S('120605'), c); yar = (np.abs(s) < .115 * np.sqrt(np.clip(1 - (u / .58) ** 2, 0, 1))) & (np.abs(u) < .58); c = np.where(yar[:, None], np.array([.001, .001, .001]), c); r[m] = c
    return np.clip(r * (1 + .10 * g)[:, None], .001, 1).astype(np.float32)
