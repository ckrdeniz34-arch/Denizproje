"""Manastırın kayaya oyulu merdiveninin yolu: karın eteğinden (230, -1165) alttaki terasa, yarın altındaki basamak boyunca yol kulesine, oradan rafın batı ucuna. Gerçek ağın 1 m ızgarasında en yumuşak eğimli yol aranır (A*'ın yalın hali), düzleştirilir.
Çıktı: karli_yol.json { orta: [x, y, z], yol: [[x, y, z, vadi yanı -1|1], ...] (yaklaşık 1 m arayla, ortaya göre) }. Arazi değişince: $PY karli_yol.py (uret_karli.sh yer çalıştırır)"""
import heapq, math, json, os, numpy as np, numba as nb
from karli_yer import Yer, isinci; from scipy import ndimage as nd
BU = os.path.dirname(os.path.abspath(__file__))
@nb.njit(cache=False)
def ara(H, si, sj, ei, ej, smax):
    nz, nx = H.shape; G = np.full((nz, nx), 1e18); PR = np.full((nz, nx), -1, np.int64); G[sj, si] = 0.; h = [(0., si + sj * nx)]; D = [(a, b) for a in range(-3, 4) for b in range(-3, 4) if (a or b) and not (a % 2 == 0 and b % 2 == 0) and not (a % 3 == 0 and b % 3 == 0)]
    while h:
        c, k = heapq.heappop(h); i = k % nx; j = k // nx
        if c > G[j, i] + 1e-9: continue
        if i == ei and j == ej: break
        for a, b in D:
            x = i + a; z = j + b
            if x < 0 or z < 0 or x >= nx or z >= nz: continue
            L = math.sqrt(a * a + b * b); s = abs(H[z, x] - H[j, i]) / L; g = abs(H[(j + z) // 2, (i + x) // 2] - (H[z, x] + H[j, i]) / 2); s = s * 4 if s > smax else s; q = c + L * (1 + (s / .62) ** 3 + g * 2.5)
            if q < G[z, x]: G[z, x] = q; PR[z, x] = k; heapq.heappush(h, (q, x + z * nx))
    o = []; k = ei + ej * nx
    while k >= 0: o.append(k); k = PR[k // nx, k % nx]
    return o[::-1]
if __name__ == '__main__':
    Y = Yer(); X0, X1, Z0, Z1 = 40, 420, -1420, -1100; P, F = Y.ag(X0 - 10, X1 + 10, Z0 - 10, Z1 + 10); sc, _m = isinci(P, F); xs, zs = np.arange(X0, X1 + .1, 1.), np.arange(Z0, Z1 + .1, 1.); X, Z = np.meshgrid(xs, zs); O = np.stack([X.ravel(), np.full(X.size, 1500.), Z.ravel()], 1).astype('f4'); t = sc.run(O, np.tile(np.array([0, -1, 0], 'f4'), (len(O), 1)), dists=np.full(len(O), 1e5, 'f4'), query='DISTANCE'); H = np.where(t < 1e4, 1500 - t, 900.).reshape(X.shape).astype(float); Hs = nd.gaussian_filter(H, 1.); t1, t2, m = Y.yer['teras1'], Y.yer['teras2'], Y.yer['manastir']; bat = Y.dunya('manastir', 74., 6.)
    D = [(230, -1165), (t1['x'] - 6, t1['z'] + 9), (t2['x'] + 7, t2['z'] + 2), (round(bat[0]), round(bat[1]))]; yol = []
    for a, b in zip(D[:-1], D[1:]): q = ara(Hs, int(a[0] - X0), int(a[1] - Z0), int(b[0] - X0), int(b[1] - Z0), 1.25); yol += [(X0 + k % len(xs), Z0 + k // len(xs)) for k in q][(1 if yol else 0):]
    p = np.array(yol, float); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = int(s[-1]); u = np.linspace(0, s[-1], n + 1); p = np.stack([np.interp(u, s, p[:, k]) for k in (0, 1)], 1); q = np.stack([nd.gaussian_filter1d(p[:, k], 2.6, mode='nearest') for k in (0, 1)], 1); q[0], q[-1] = p[0], p[-1]; h = nd.map_coordinates(Hs, [q[:, 1] - Z0, q[:, 0] - X0], order=1); h = nd.gaussian_filter1d(h, 1.6, mode='nearest') + .22
    d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; sag = np.stack([-d[:, 1], d[:, 0]], 1); g = lambda e: nd.map_coordinates(Hs, [q[:, 1] + sag[:, 1] * e - Z0, q[:, 0] + sag[:, 0] * e - X0], order=1); v = np.sign(nd.gaussian_filter1d((g(-3.5) - g(3.5)) + .3 * (g(-7) - g(7)), 13.)); v[v == 0] = 1; o = np.round((np.array([q[:, 0].min() + q[:, 0].max(), h.min() + h.max(), q[:, 1].min() + q[:, 1].max()]) / 2)); json.dump(dict(orta=o.tolist(), yol=[[round(float(a), 2) for a in (x - o[0], y - o[1], z - o[2])] + [int(e)] for (x, z), y, e in zip(q, h, v)]), open(BU + '/karli_yol.json', 'w'), separators=(',', ':'))
    print('merdiven yolu:', n, 'm, kot', h.min().round(), '-', h.max().round(), 'tırmanış', np.abs(np.diff(h)).sum().round(), 'm = %d basamak' % (np.abs(np.diff(h)).sum() / .27), 'orta', o, 'en uzak', np.abs(np.array([[x - o[0], y - o[1], z - o[2]] for (x, z), y in zip(q, h)])).max(0).round())
