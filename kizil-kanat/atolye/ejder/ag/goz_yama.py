"""Göz çevresi: kapak kenarı düzgün halkalarla yeniden kurulur (dış iki halka, kenar, iç halka, göz küresinin içine kapanan yelpaze). Yontudaki kapak kesitlerinden okunur.
yamala(v, F) -> v, F (iki göz, aynalı)"""
import numpy as np, scipy.sparse as sp; from ortak import *
def kesit(v, f, n, c, y, e, R):
    """c'den geçen, y ve e'nin gerdiği yarım düzlemde (r > 0) derinin kesiti. Kenardan (en küçük r) iki yana doğru yol: dış ve iç."""
    t = np.cross(y, e); d = (v - c) @ t; q = d[f]; m = (q.min(1) < 0) & (q.max(1) >= 0); ff, qq = f[m], q[m]; dug = {}; P = []; N = []; bag = {}
    def dugum(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in dug: s = d[k[0]] / (d[k[0]] - d[k[1]]); dug[k] = len(P); P.append(v[k[0]] * (1 - s) + v[k[1]] * s); N.append(n[k[0]] * (1 - s) + n[k[1]] * s)
        return dug[k]
    for g, h in zip(ff, qq):
        s = [dugum(g[i], g[(i + 1) % 3]) for i in range(3) if (h[i] < 0) != (h[(i + 1) % 3] < 0)]
        if len(s) == 2: bag.setdefault(s[0], []).append(s[1]); bag.setdefault(s[1], []).append(s[0])
    P, N = np.array(P), np.array(N); r, h = (P - c) @ e, (P - c) @ y; dis = (N * (P - c)).sum(1); ug = (r > .02) & (h > .10 * R) & (r < 2.6 * R); i0 = np.nonzero(ug)[0][np.argmin(r[ug])]; yol = []
    for ilk in bag[i0]:
        L, son = [i0, ilk], i0
        while len(L) < 4000:
            k = [x for x in bag[L[-1]] if x != son]
            if not k: break
            son = L[-1]; L.append(k[0])
            if np.linalg.norm(P[L[-1]] - P[i0]) > .16: break
        yol.append(P[L])
    # dış yol: dışarı doğru giden (uçta r büyük ve normali dışa bakan)
    def dislik(L): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; j = min(np.searchsorted(l, .03), len(L) - 1); x = L[j] - c; return np.linalg.norm(x)
    yol.sort(key=dislik, reverse=True); return yol
def yol_boyu(L, s): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; return np.array([np.interp(s, l, L[:, k]) for k in range(3)])
def halkalar(M=20, dis=(.062, .026), ic=.024):
    g = np.load(CIK + 'ham.npz'); gp = np.load(CIK + 'ham_parca.npz'); k = (gp['tip'] == 15) & (gp['v'][:, 0] > 0); gz, ko = gp['v'][k].astype(float), gp['kok'][k]; c = gz.mean(0); y = bir(gz[ko.argmin()] - c); R = np.linalg.norm(gz - c, axis=1).mean(); v = g['v'].astype(float); m = np.linalg.norm(v - c, axis=1) < .42; f = g['f'][m[g['f']].all(1)]; u = np.unique(f); z = np.full(len(v), -1); z[u] = np.arange(len(u)); v, f = v[u], z[f]; n = normal(v, f); s = bir(np.cross([0, 1, 0], y)); w = np.cross(y, s); K = 80; Y = []
    for a in np.arange(K) / K * 2 * np.pi: Y.append(kesit(v, f, n, c, y, np.cos(a) * s + np.sin(a) * w, R))
    kenar = np.array([q[0][0] for q in Y]); from scipy.ndimage import gaussian_filter1d as gf; ks = gf(kenar, 1.2, axis=0, mode='wrap'); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[ks, ks[:1]], axis=0), axis=1))]; hedef = np.arange(M) / M * l[-1]; ix = np.interp(hedef, l, np.arange(K + 1)); hal = []
    def al(fn): X = np.array([fn(q) for q in Y]); X = gf(X, 1.0, axis=0, mode='wrap'); X = np.r_[X, X[:1]]; return np.array([[np.interp(i, np.arange(K + 1), X[:, k]) for k in range(3)] for i in ix])
    for d in dis: hal.append(al(lambda q: yol_boyu(q[0], d)))
    hal.append(al(lambda q: q[0][0])); hal.append(al(lambda q: yol_boyu(q[1], ic))); return hal, c, y, s, w, R
def fermuar_kapali(X, A, B, polar_a, polar_b):
    """İki kapalı döngüyü aynı yönde sıralayıp üçgenle doldurur; X: uzaklığın ölçüldüğü konumlar."""
    aa = np.unwrap(polar_a); yon_a = aa[-1] > aa[0]; bb = np.unwrap(polar_b); yon_b = bb[-1] > bb[0]; A = A if yon_a else A[::-1]; B = B if yon_b else B[::-1]; D = np.linalg.norm(X[A][:, None] - X[B][None], axis=2); i0, j0 = np.unravel_index(D.argmin(), D.shape); A, B = np.roll(A, -i0), np.roll(B, -j0); A, B = np.r_[A, A[0]], np.r_[B, B[0]]; i = j = 0; T = []
    while i < len(A) - 1 or j < len(B) - 1:
        if j == len(B) - 1 or (i < len(A) - 1 and np.linalg.norm(X[A[i + 1]] - X[B[j]]) < np.linalg.norm(X[A[i]] - X[B[j + 1]])): T.append((A[i], A[i + 1], B[j])); i += 1
        else: T.append((A[i], B[j + 1], B[j])); j += 1
    return T
def yerles(w, F, rest, M=20, say=print):
    """Sağ yarı ağda (gerilmiş w, dinlenme rest) göz çevresini siler, kapak halkalarını koyar. Dönüş: w2, F2, rest2, halka köşeleri (sondaki iç halka açık kalır)."""
    from dortgen import Yuzey; H = np.load(IS + 'hazir.npz'); hal, c, y, s, u_, R = halkalar(M); polar = lambda p: np.arctan2((p - c) @ u_, (p - c) @ s); d0 = hal[0]; a0, r0 = polar(d0), np.hypot((d0 - c) @ s, (d0 - c) @ u_); o = np.argsort(a0); a_, r_ = np.r_[a0[o] - 2 * np.pi, a0[o], a0[o] + 2 * np.pi], np.tile(r0[o], 3)
    n = normal(rest, F); a, r, h = polar(rest), np.hypot((rest - c) @ s, (rest - c) @ u_), (rest - c) @ y; uz = np.linalg.norm(rest - c, axis=1); dis = (n * (rest - c)).sum(1) > 0; ic = (~dis & (uz < 1.9 * R) & (h > -1.3 * R)) | (dis & (r < np.interp(a, a_, r_) + .004) & (h > -.2 * R) & (uz < 2.6 * R)); fs = ic[F].sum(1) >= 2
    from scipy.sparse.csgraph import connected_components; E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; fi = np.tile(np.arange(len(F)), 3); k = np.sort(E, 1); an = k[:, 0].astype(np.int64) * len(w) + k[:, 1]; q = np.argsort(an, kind='stable'); m = np.nonzero(an[q][1:] == an[q][:-1])[0]; i, j = fi[q[m]], fi[q[m + 1]]
    def parca(sec): t = sec[i] & sec[j]; return connected_components(sp.coo_matrix((np.ones(t.sum()), (i[t], j[t])), (len(F),) * 2), False)[1]
    et = parca(fs); bu = np.bincount(et[fs]); fs &= et == bu.argmax(); kal = ~fs; et = parca(kal); bu = np.bincount(et[kal]); fs |= kal & (et != bu.argmax()); G = F[~fs]; Eg = np.r_[G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]; an = Eg[:, 0].astype(np.int64) * len(w) + Eg[:, 1]; tr = Eg[:, 1].astype(np.int64) * len(w) + Eg[:, 0]; ac = Eg[~np.isin(an, tr)]; ac = ac[(np.linalg.norm(rest[ac].mean(1) - c, axis=1) < 4 * R) & (rest[ac][:, :, 0].min(1) > .01)]; son = {int(b): int(a) for a, b in ac}; L = [next(iter(son))]
    while son.get(L[-1]) is not None and son[L[-1]] != L[0]: L.append(son[L[-1]])
    say('  göz: silinen', int(fs.sum()), 'sınır', len(L), 'açık kenar', len(ac)); Hh = np.concatenate(hal); Y = Yuzey(H['v'], H['f'].astype(np.int64)); hn = []
    for k, X in enumerate(hal):  # halka noktalarının normali: iki komşu halkadan
        A, B = (hal[k + 1], X) if k < len(hal) - 1 else (X, hal[k - 1]); hn.append(bir(np.cross(np.roll(X, -1, 0) - np.roll(X, 1, 0), B - A)))
    hn = np.concatenate(hn); hn *= np.sign((hn[:M] @ y).sum()); ti, bc = Y.bul(Hh, hn); wh = (H['w'][H['f'][ti]] * bc[..., None]).sum(1); say('  halka gerilmiş boylar', [np.round(np.linalg.norm(np.roll(wh[k * M:k * M + M], 1, 0) - wh[k * M:k * M + M], axis=1).mean(), 2) for k in range(len(hal))], 'halka arası', [np.round(np.linalg.norm(wh[k * M:k * M + M] - wh[k * M + M:k * M + 2 * M], axis=1).mean(), 2) for k in range(len(hal) - 1)])
    n0 = len(w); W, Re = np.concatenate([w, wh]), np.concatenate([rest, Hh]); ri = [n0 + np.arange(M) + k * M for k in range(len(hal))]; L = np.array(L); T = fermuar_kapali(W, L, ri[0], polar(Re[L]), polar(Re[ri[0]]))
    for A, B in zip(ri[:-1], ri[1:]):
        for j in range(M):
            p, q, r1, s1 = A[j], A[(j + 1) % M], B[j], B[(j + 1) % M]; T += [(p, q, s1), (p, s1, r1)] if np.linalg.norm(Re[p] - Re[s1]) < np.linalg.norm(Re[q] - Re[r1]) else [(p, q, r1), (q, s1, r1)]
    return W, np.concatenate([G, np.array(T)]), Re, np.concatenate(ri), c + y * -.1 * R
