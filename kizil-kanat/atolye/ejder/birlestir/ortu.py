"""Uzun erimli ortam örtüsü: ejderha süzülürken (kanatlar açık, bacaklar toplu) her doku noktasından yarımküreye ışın. Döner: (boy, boy) 0-1, dikişsiz doldurulmuş."""
from ortak import *
import numba as nb, cv2
from scipy.ndimage import distance_transform_edt
def poz(ad='suzulme'):
    """Hareket modülünden çıkan gerçek poz: her kemik için R, T (x' = R x + T)"""
    q = json.load(open(S + 'kanat/hareket_pozlar.json'))['poz'][ad]; Q = np.array(q['q']).reshape(-1, 4); t = np.array(q['t']).reshape(-1, 3); x, y, z, w = Q.T; r = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3)
    n = len(KEM); R, T, J = np.zeros((n, 3, 3)), np.zeros((n, 3)), np.zeros((n, 3))
    for i, k in enumerate(ISK['kemik']):
        p = np.array(k['p'], float); a = k['ana']
        if a < 0: R[i] = r[i]; J[i] = p + t[i]
        else: R[i] = R[a] @ r[i]; J[i] = J[a] + R[a] @ (p - np.array(ISK['kemik'][a]['p'], float) + t[i])
        T[i] = J[i] - R[i] @ p
    return R, T
def lbs(v, n, kb, ka, RT):
    R, T = RT; ka = ka / ka.sum(1, keepdims=True); kb = np.asarray(kb).astype(int); y = np.zeros_like(v, float); m = np.zeros_like(y)
    for k in range(4): w = ka[:, k:k + 1]; q = R[kb[:, k]]; y += w * (np.einsum('nab,nb->na', q, v) + T[kb[:, k]]); m += w * np.einsum('nab,nb->na', q, n)
    return y, birim(m)
AYNA = np.array([KEM.index(a[:-2] + ('_l' if a[-2:] == '_r' else '_r')) if a[-2:] in ('_r', '_l') else i for i, a in enumerate(KEM)])
def sahne(d, RT):
    """Pozlu gövde + iki kanat. Döner: konum, yüz, yüz başına örtme payı (zar 0.62), gövdenin pozlu köşe ve normalleri"""
    bv, bn = lbs(d['v'].astype(float), d['n'].astype(float), d['kb'], d['ka'], RT); k = oku(S + 'kanat/kanat.npz'); V, F, O = [bv], [d['f'].astype(np.int64)], [np.ones(len(d['f']))]; o = len(bv); zar = k['tur_v'][k['f'][:, 0]] == 1
    for s in (1, -1): kv, _ = lbs(k['v'] * [s, 1, 1], k['n'] * [s, 1, 1], k['kb'] if s > 0 else AYNA[k['kb']], k['ka'], RT); V.append(kv); F.append((k['f'] if s > 0 else k['f'][:, ::-1]).astype(np.int64) + o); O.append(np.where(zar, .62, 1.)); o += len(kv)
    return np.concatenate(V), np.concatenate(F), np.concatenate(O), bv, bn
POZLAR = (('suzulme', .45), ('kapma', .30), ('fren', .25))  # ön ayak süzülürken göğse yapışır: tek pozda siyah leke olurdu
def hesapla(d, n=256, uzak=7.):
    """Kaynaklanmış köşelerde ve kenar ortalarında örtü (dikişsiz, gürültüsüz). Döner: işlev(üçgen no, b, c) -> 0-1"""
    f = d['f'].astype(np.int64); _, tek, es = np.unique(np.round(d['v'].astype(float) * 5e3).astype(np.int64), axis=0, return_index=True, return_inverse=True); es = es.ravel(); m = len(tek); g = es[f]
    E = np.sort(np.concatenate([g[:, [1, 2]], g[:, [2, 0]], g[:, [0, 1]]]), 1); ek, no = np.unique(E[:, 0] * m + E[:, 1], return_inverse=True); no = no.ravel().reshape(3, -1).T; a, b = ek // m, ek % m; M = m + len(a); i, j = np.concatenate([a, b, np.arange(m, M), np.arange(m, M)]), np.concatenate([np.arange(m, M), np.arange(m, M), a, b])
    def tekpoz(ad, n):
        V, F, O, bv, bn = sahne(d, poz(ad)); P_ = bv[tek]; N = np.zeros((m, 3)); np.add.at(N, es, bn); N = birim(N); Pt = np.concatenate([P_, (P_[a] + P_[b]) / 2]); Nt = np.concatenate([N, birim(N[a] + N[b])]); X = Isin(V, F); Fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])
        e = np.where(np.abs(Nt[:, :1]) < .8, [[1., 0, 0]], [[0, 0, 1.]]); t1 = birim(np.cross(Nt, e)); t2 = np.cross(Nt, t1); rg = np.random.default_rng(7); f0 = rg.random(M) * 2 * np.pi; o0 = (Pt + Nt * .014).astype(np.float32); top = np.zeros(M); ic = np.zeros(M)
        for q_ in range(n):  # kosinüs dağılımı, altın açı; nokta başına dönük
            r2 = (q_ + rg.random(M)) / n; r = np.sqrt(r2); q = f0 + q_ * 2.399963; dn = r[:, None] * (np.cos(q)[:, None] * t1 + np.sin(q)[:, None] * t2) + np.sqrt(1 - r2)[:, None] * Nt; h, uz, _, _ = X.at(o0, dn, uzak); k = np.maximum(h, 0); top += np.where(h >= 0, O[k] * (1 - np.clip(uz / uzak, 0, 1)) ** .7, 0); ic += (h >= 0) & ((Fn[k] * dn).sum(1) > 0) & (O[k] > .9) & (uz < 1.5)
        return 1 - top / n, ic < .30 * n
    R = [tekpoz(ad, max(int(n * .5), 24)) for ad, _ in POZLAR]; w = np.array([p for _, p in POZLAR])[:, None] * np.array([g_ for _, g_ in R]); gec = w.sum(0) > 0; A = (np.array([x for x, _ in R]) * w).sum(0) / np.maximum(w.sum(0), 1e-6); w = gec.astype(float); A = np.where(gec, A, 0)
    ag = np.zeros(m, bool); ag[es[np.isin(d['bolge'], (4, 6))]] = True; ag = np.concatenate([ag, ag[a] & ag[b]]); x, g_ = tekpoz('kukreme', max(n, 64)); k = ag & g_; A[k] = np.maximum(x[k], .16); w[k] = 1  # ağız içi ve dişler: çene açıkken
    for _ in range(40):  # başka parçanın içinde kalan noktalar komşudan dolar
        if (w > 0).all(): break
        s_ = np.bincount(i, A[j] * (w[j] > 0), M); c_ = np.bincount(i, (w[j] > 0).astype(float), M); y = (w == 0) & (c_ > 0); A[y] = s_[y] / c_[y]; w[y] = 1
    for _ in range(2): A = .5 * A + .5 * np.bincount(i, A[j], M) / np.maximum(np.bincount(i, minlength=M), 1)
    A = np.maximum(A, .10)
    yaz('örtü noktası', M, 'içeride', int((~gec).sum()), 'ortalama', round(float(A.mean()), 3))
    def oku_(t, b, c):
        a_ = 1 - b - c; ko, or_ = A[g[t]], A[m + no[t]]; r = np.empty(len(t), np.float32)  # or_: karşı kenar ortaları (bc, ca, ab)
        for k, u in ((0, a_), (1, b), (2, c)):
            z = u >= .5; k1, k2 = (k + 1) % 3, (k + 2) % 3; L = np.stack([a_, b, c], 1); r[z] = ko[z, k] * (2 * u[z] - 1) + or_[z, k2] * 2 * L[z, k1] + or_[z, k1] * 2 * L[z, k2]
        z = (a_ < .5) & (b < .5) & (c < .5); r[z] = or_[z, 0] * (1 - 2 * a_[z]) + or_[z, 1] * (1 - 2 * b[z]) + or_[z, 2] * (1 - 2 * c[z]); return r
    return oku_
