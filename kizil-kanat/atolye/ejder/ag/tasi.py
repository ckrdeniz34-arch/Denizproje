"""3. adım: gerilmiş uzaydaki dörtgen ağı gerçek yüzeye taşır, yayar, iki yanı eşitler, yontuya en küçük karelerle oturtur. python tasi.py -> S/ejder/ag/deri.npz"""
import sys, os, time, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl; from ortak import *; from dortgen import Yuzey, ucgenle; from scipy.spatial import cKDTree
def komsu(n, Q):
    E = np.concatenate([np.stack([Q[:, i], Q[:, (i + 1) % 4]], 1) for i in range(4)]); E = E[(E >= 0).all(1)]; W = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)).tocsr(); W = ((W + W.T) > 0).astype(float); return sp.diags(1 / np.maximum(np.asarray(W.sum(1)).ravel(), 1)) @ W
def es_bul(w, tol):
    """x aynasındaki eş köşe."""
    T = cKDTree(w); d, i = T.query(w * [-1, 1, 1]); print('  eş bulunamayan', (d > tol).sum()); return i
def esitle(p, es): return (p + p[es] * [-1, 1, 1]) / 2
def oturt(v, F, Y, es, tur=2, orn=8, lam=.08, tohum=1, sabit=None):
    """Köşeleri kendi normali boyunca kaydırarak ağı yontuya en küçük karelerle yaklaştırır."""
    r = np.random.default_rng(tohum)
    def koy(v):  # sabit: (köşeler, konumlar) sağ yanda; sol yan aynası
        if sabit is not None: v = v.copy(); v[sabit[0]] = sabit[1]; v[es[sabit[0]]] = sabit[1] * [-1, 1, 1]
        return v
    v = koy(v)
    for t in range(tur):
        n = normal(v, F); b = r.dirichlet((1.2, 1.2, 1.2), (len(F), orn)).reshape(-1, 3); T = np.repeat(F, orn, 0); p = (v[T] * b[..., None]).sum(1); m = bir((n[T] * b[..., None]).sum(1)); ti, bc = Y.bul(p, m); q = (Y.v[Y.f[ti]] * bc[..., None]).sum(1); d = ((q - p) * m).sum(1); uz = np.linalg.norm(q - p, axis=1); iyi = (Y.n[ti] * m).sum(1) > .3; k = np.repeat(np.linalg.norm(np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]), axis=1), orn); w = np.sqrt(k / k.mean()) * iyi; A = sp.coo_matrix(((b * (n[T] * m[:, None]).sum(2) * w[:, None]).ravel(), (np.repeat(np.arange(len(T)), 3), T.ravel())), (len(T), len(v))).tocsr()
        E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; W = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (len(v),) * 2).tocsr(); W = ((W + W.T) > 0).astype(float); L = sp.diags(np.asarray(W.sum(1)).ravel()) - W; H = (A.T @ A + lam * L + 1e-3 * sp.eye(len(v))).tocsc(); s = spl.spsolve(H, A.T @ (d * w)); s = np.clip(s, -.05, .05); print(f'  oturt {t}: ortalama |hata| {np.abs(d[iyi]).mean() * 1000:.1f} mm, %99 {np.percentile(np.abs(d[iyi]), 99) * 1000:.1f} mm, ters {(~iyi).mean():.4f}'); v = v + n * s[:, None]
        if es is not None: v = esitle(v, es)
        v = koy(v)
    return v
if __name__ == '__main__':
    t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True); H = np.load(IS + 'hazir.npz'); D = np.load(IS + 'dort_ham.npz'); w, Q = D['w'], D['q'].astype(np.int64); Yw = Yuzey(H['w'], H['f']); F, _ = ucgenle(w, [q[q >= 0] for q in Q]); W = komsu(len(w), Q); es = es_bul(w, .15)
    e = np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1); u, c = np.unique(e, axis=0, return_counts=True); say('köşe', len(w), 'dörtgen', len(Q), 'üçgen', len(F), 'Euler', len(w) - len(u) + len(F), 'açık/fazla kenar', (c == 1).sum(), (c > 2).sum(), 'değerlik', np.bincount(np.asarray((W > 0).sum(1)).ravel())[:9])
    for t in range(12):  # gerilmiş uzayda yayma: teğet düzlemde komşu ortalamasına
        n = normal(w, F); d = (W @ w) - w; d -= n * (d * n).sum(1, keepdims=True); w = w + .5 * d; ti, bc = Yw.bul(w, n); w = (H['w'][H['f'][ti]] * bc[..., None]).sum(1); w = esitle(w, es)
    n = normal(w, F); ti, bc = Yw.bul(w, n); v = esitle((H['v'][H['f'][ti]] * bc[..., None]).sum(1), es); say('taşındı'); g = np.load(CIK + 'ham.npz') if os.path.exists(CIK + 'ham.npz') else np.load(S + 'form_a/govde.npz'); Y = Yuzey(g['v'], g['f'], 6); F, kose = ucgenle(v, [q[q >= 0] for q in Q]); v = oturt(v, F, Y, es); F, kose = ucgenle(v, [q[q >= 0] for q in Q]); say('oturdu')
    n = normal(v, F); np.savez(IS + 'deri.npz', v=v, f=F, q=Q, kose=kose, n=n, es=es, w=w)
    import gor; P = [dict(v=v, f=F, tel=True, kose=kose)]; gor.ciz(IS + 'd1.png', P, ['yan', 'arka2', 'omuz', 'kalca', 'kafa', 'boyunalt', 'onayak', 'ust'], en=900); gor.ciz(IS + 'd2.png', [dict(v=v, f=F)], ['yan', 'arka2', 'omuz', 'kalca', 'kafa', 'boyunalt', 'onayak', 'ust'], en=700)
