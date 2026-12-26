"""Kanat kökü halkaları: omuz topunun kola yakın kısmı, kol ekseni çevresinde düzgün halkalarla yeniden kurulur. Pişirme konumu yontunun üstünde kalır; oyundaki konum kolu saran, uca doğru incelen deri kılıfıdır.
yerles(w, F, rest) gerilmiş yarım ağa koyar; oyun_yeri() aynı köşelerin oyundaki yerini verir."""
import numpy as np, scipy.sparse as sp; from ortak import *; import kanat_kok as KK; from goz_yama import fermuar_kapali; from scipy.ndimage import gaussian_filter1d as gf
M = 26; YAY = (.33, .22, .11, .015, -.10)  # kolun yüzeyine göre yay boyu: + dışarı
def profil(v, f, K0, e, d):
    """Eksen + d yarım düzlemindeki deri kesiti: uçtan (r=0) dışa doğru çokgen (t, r)."""
    n_ = np.cross(e, d); q_ = (v - K0) @ n_; q = q_[f]; m = (q.min(1) < 0) & (q.max(1) >= 0); ff, qq = f[m], q[m]; dug, P, bag = {}, [], {}
    def dugum(a, b):
        k = (a, b) if a < b else (b, a)
        if k not in dug: s = q_[k[0]] / (q_[k[0]] - q_[k[1]]); dug[k] = len(P); P.append(v[k[0]] * (1 - s) + v[k[1]] * s)
        return dug[k]
    for g, h in zip(ff, qq):
        s = [dugum(g[i], g[(i + 1) % 3]) for i in range(3) if (h[i] < 0) != (h[(i + 1) % 3] < 0)]
        if len(s) == 2: bag.setdefault(s[0], []).append(s[1]); bag.setdefault(s[1], []).append(s[0])
    P = np.array(P); t, r = (P - K0) @ e, (P - K0) @ d; yk = np.abs(r) < .06; i0 = np.nonzero(yk)[0][np.argmax(t[yk])]; en = None
    for ilk in bag[i0]:
        L, son = [i0, ilk], i0
        while len(L) < 6000:
            k = [x for x in bag[L[-1]] if x != son]
            if not k: break
            son = L[-1]; L.append(k[0])
            if np.linalg.norm(P[L[-1]] - P[i0]) > 1.3: break
        j = min(len(L) - 1, 40)
        if en is None or r[L[j]] > en[0]: en = (r[L[j]], L)
    return P[en[1]]
_h = None
def halkalar():
    """Dönüş: pişirme halkaları (5, M, 3), oyun halkaları (5, M, 3), uç noktası."""
    global _h
    if _h is not None: return _h
    g = np.load(CIK + 'ham.npz'); v = g['v'].astype(float); K0, e, u, w, tt, a = KK.kol(); m = np.linalg.norm(v - K0 - e * .5, axis=1) < 1.5; f = g['f'][m[g['f']].all(1)]; y = np.unique(f); z = np.full(len(v), -1); z[y] = np.arange(len(y)); v, f = v[y], z[f]; K = 78; X = np.zeros((len(YAY), K, 3)); T0 = np.zeros(K); uc = []
    for i in range(K):
        fi = i / K * 2 * np.pi; d = np.cos(fi) * u + np.sin(fi) * w; L = profil(v, f, K0, e, d); t, r = (L - K0) @ e, (L - K0) @ d; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; ar = KK.yaricap(t, np.full(len(t), fi)); dis = np.nonzero((r > ar + .004) & (l > .05))[0]; j = dis[0]; T0[i] = l[j]; uc.append(L[0]); X[:, i] = [[np.interp(max(l[j] + s, .06), l, L[:, k]) for k in range(3)] for s in YAY]
    X = gf(X, 1.6, axis=1, mode='wrap'); X = X[:, ::K // M]; fi = np.arange(M) / M * 2 * np.pi; O = np.zeros_like(X); s, r, f2 = KK.koor(X.reshape(-1, 3)); s, r = s.reshape(len(YAY), M), r.reshape(len(YAY), M); yon = np.cos(fi)[:, None] * u + np.sin(fi)[:, None] * w; ust = np.clip(yon @ bir(np.array([-.1, 1., .45])), 0, 1) ** 1.5; uz = .10 + .20 * ust  # üstte sivri uzayan omuz kası
    sC = s[3] + uz; sD = sC - .05; O[0] = X[0]
    def koy(k, ss, rr): O[k] = K0 + ss[:, None] * e + rr[:, None] * yon
    # kolun zarfı: çevrede ve boyda komşuların en büyüğü (kılıfın kenarı kolun kaslarına batmasın)
    def A(ss): q = np.max([KK.yaricap(ss + b, (fi + a) % (2 * np.pi)) for a in np.radians([-9, 0, 9]) for b in (-.03, 0, .03)], 0); return gf(q, 1.0, mode='wrap')
    koy(3, sC, A(sC) + .017); koy(4, sD, KK.yaricap(sD, fi) - .09); s2 = s[2] + .72 * (sC - s[3]) ; koy(2, s2, A(s2) + .026 + .30 * np.clip(r[2] - A(s[2]), 0, .3)); s1 = s[1] + .38 * (sC - s[3]); koy(1, s1, A(s1) + .045 + .72 * np.clip(r[1] - A(s[1]), 0, .5)); O[1:4] = gf(O[1:4], .7, axis=1, mode='wrap'); _h = (X, O, np.mean(uc, 0)); return _h
def yerles(w, F, rest, say=print):
    from dortgen import Yuzey; from scipy.sparse.csgraph import connected_components; H = np.load(IS + 'hazir.npz'); X, O, uc = halkalar(); K0, e, u, w_, tt, a = KK.kol(); s, r, fi = KK.koor(rest); sA, rA, fA = KK.koor(X[0]); o = np.argsort(fA); f3 = np.r_[fA[o] - 2 * np.pi, fA[o], fA[o] + 2 * np.pi]; sg, rg = np.interp(fi, f3, np.tile(sA[o], 3)), np.interp(fi, f3, np.tile(rA[o], 3)); n = normal(rest, F); uz = np.linalg.norm(rest - uc, axis=1)
    # A halkasının kol tarafında kalan yüzler: yayılma ile (uç noktasından başla, A halkasını geçme)
    ic = ((s > sg + .012 - .25 * np.clip(rg - r, -1, .5)) & (r < rg + .05) & (uz < 1.0) & (rest[:, 0] > .6)); fs = ic[F].sum(1) >= 2; E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; fi_ = np.tile(np.arange(len(F)), 3); k = np.sort(E, 1); an = k[:, 0].astype(np.int64) * len(w) + k[:, 1]; q = np.argsort(an, kind='stable'); m = np.nonzero(an[q][1:] == an[q][:-1])[0]; i, j = fi_[q[m]], fi_[q[m + 1]]
    def parca(sec): t = sec[i] & sec[j]; return connected_components(sp.coo_matrix((np.ones(t.sum()), (i[t], j[t])), (len(F),) * 2), False)[1]
    et = parca(fs); b0 = np.argmin(np.where(fs, np.linalg.norm(rest[F].mean(1) - uc, axis=1), 9e9)); fs &= et == et[b0]; kal = ~fs; et = parca(kal); bu = np.bincount(et[kal]); fs |= kal & (et != bu.argmax()); G = F[~fs]; Eg = np.r_[G[:, [0, 1]], G[:, [1, 2]], G[:, [2, 0]]]; an = Eg[:, 0].astype(np.int64) * len(w) + Eg[:, 1]; tr = Eg[:, 1].astype(np.int64) * len(w) + Eg[:, 0]; ac = Eg[~np.isin(an, tr)]; ac = ac[(np.linalg.norm(rest[ac].mean(1) - uc, axis=1) < 1.2) & (rest[ac][:, :, 0].min(1) > .3)]; son = {int(b): int(a_) for a_, b in ac}; L = [next(iter(son))]
    while son.get(L[-1]) is not None and son[L[-1]] != L[0]: L.append(son[L[-1]])
    Hh = X.reshape(-1, 3); Y = Yuzey(H['v'], H['f'].astype(np.int64)); hn = []
    for k in range(len(X)): A, B = (X[k + 1], X[k]) if k < len(X) - 1 else (X[k], X[k - 1]); hn.append(bir(np.cross(np.roll(X[k], -1, 0) - np.roll(X[k], 1, 0), B - A)))
    hn = np.concatenate(hn); hn *= np.sign(((hn * (Hh - K0 - e * .3)).sum(1))[:3 * M].sum()); ti, bc = Y.bul(Hh, hn); wh = (H['w'][H['f'][ti]] * bc[..., None]).sum(1); rh = (H['v'][H['f'][ti]] * bc[..., None]).sum(1); say('  omuz: silinen', int(fs.sum()), 'sınır', len(L), len(ac), 'halka boyu', [np.round(np.linalg.norm(np.roll(wh[k * M:k * M + M], 1, 0) - wh[k * M:k * M + M], axis=1).mean(), 2) for k in range(5)], 'arası', [np.round(np.linalg.norm(wh[k * M:k * M + M] - wh[k * M + M:k * M + 2 * M], axis=1).mean(), 2) for k in range(4)], 'yontuya uzaklık', np.linalg.norm(rh - Hh, axis=1).max().round(3))
    n0 = len(w); W, Re = np.concatenate([w, wh]), np.concatenate([rest, Hh]); ri = [n0 + np.arange(M) + k * M for k in range(len(X))]; L = np.array(L); aci = lambda p: KK.koor(p)[2]; T = fermuar_kapali(W, L, ri[0], aci(Re[L]), aci(Re[ri[0]]))
    for A, B in zip(ri[:-1], ri[1:]):
        for j in range(M): p, q, r1, s1 = A[j], A[(j + 1) % M], B[j], B[(j + 1) % M]; T += [(p, q, s1), (p, s1, r1)] if j % 2 else [(p, q, r1), (q, s1, r1)]
    return W, np.concatenate([G, np.array(T)]), Re, np.concatenate(ri), uc
if __name__ == '__main__':
    X, O, uc = halkalar(); print('uç', uc.round(3)); K0, e, *_ = KK.kol(); print('t', ((X - K0) @ e).mean(1).round(2), 'oyun t', ((O - K0) @ e).mean(1).round(2)); import gor; d = np.load(S + 'kanat/kanat.npz'); g = np.load(IS + 'hazir.npz')
    def ag(R): n = len(R); return np.array([x for k in range(n - 1) for j in range(M) for x in ((k * M + j, k * M + (j + 1) % M, (k + 1) * M + (j + 1) % M), (k * M + j, (k + 1) * M + (j + 1) % M, (k + 1) * M + j))])
    k = dict(v=d['v'], f=d['f'], cift=True, renk='koyu'); A = ['3.2,2.6,-3.6:1.1,.7,-1.35:40', '3.0,2.6,1.2:1.2,.8,-1.3:40', '3.2,-1.6,-3.2:1.1,.6,-1.35:40']; gor.ciz(IS + 'o1.png', [k, dict(v=X.reshape(-1, 3), f=ag(X), cift=True, tel=True)], A, en=600, sut=3); gor.ciz(IS + 'o2.png', [k, dict(v=O.reshape(-1, 3), f=ag(O), cift=True, tel=True)], A, en=600, sut=3); import cv2; cv2.imwrite(IS + 'o.png', np.concatenate([cv2.imread(IS + 'o1.png'), cv2.imread(IS + 'o2.png')]))
