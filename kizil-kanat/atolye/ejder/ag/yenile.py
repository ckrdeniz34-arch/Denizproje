"""Gerilmiş uzayda düzgün ağ: uzun kenarı böl, kısayı daralt, köşegen çevir, yüzeyde yay (yarım gövde, x=0 sınırı korunur). QuadriFlow'un bozuk bıraktığı yerleri onarır; boyun ve kuyruk halkalı ızgaradır.
python yenile.py [kaynak.npz] -> S/ejder/ag/deri.npz"""
import sys, os, time, numpy as np, numba as nb, scipy.sparse as sp; from ortak import *; from dortgen import Yuzey, ucgenle; from scipy.spatial import cKDTree; from scipy.sparse.csgraph import connected_components
import hazirla
# ---------------- yerel işlemler ----------------
@nb.njit(cache=True)
def _csr(F, n):
    b = np.zeros(n + 1, np.int64)
    for f in range(len(F)):
        for k in range(3): b[F[f, k] + 1] += 1
    b = np.cumsum(b); d = np.empty(len(F) * 3, np.int64); y = b[:-1].copy()
    for f in range(len(F)):
        for k in range(3): v = F[f, k]; d[y[v]] = f; y[v] += 1
    return b, d
@nb.njit(cache=True)
def _nrm(a, b, c): return np.cross(b - a, c - a)
@nb.njit(cache=True)
def daralt(V, F, E, sira, sinir, ozel, Lmax):
    """E[sira]: kısa kenarlar. sinir: x=0 köşesi, ozel: oynamayan köşe. Dönüş: köşe eşlemesi, konumlar."""
    n = len(V); b, d = _csr(F, n); kil = np.zeros(n, np.bool_); y = np.arange(n); top = 0; isar = np.zeros(n, np.int64); im = 0
    for e in sira:
        p, q = E[e]
        if kil[p] or kil[q]: continue
        if ozel[p] and ozel[q]: continue
        # ortak komşu sayısı
        im += 1; ortf = 0
        for i in range(b[p], b[p + 1]):
            f = d[i]
            for k in range(3): isar[F[f, k]] = im
            if F[f, 0] == q or F[f, 1] == q or F[f, 2] == q: ortf += 1
        ort = 0; im2 = im + 1; im += 1
        for i in range(b[q], b[q + 1]):
            f = d[i]
            for k in range(3):
                w = F[f, k]
                if w != p and w != q and isar[w] == im2 - 1: ort += 1; isar[w] = im2
        if ort != ortf: continue
        if sinir[p] and sinir[q] and ortf != 1: continue  # sınırı birleştiren iç kenar
        if ozel[p] or (sinir[p] and not sinir[q]): h = V[p].copy()
        elif ozel[q] or (sinir[q] and not sinir[p]): h = V[q].copy()
        else: h = (V[p] + V[q]) * .5
        iyi = True
        for r in (p, q):
            o = q if r == p else p
            for i in range(b[r], b[r + 1]):
                f = d[i]
                if F[f, 0] == o or F[f, 1] == o or F[f, 2] == o: continue
                k = 0 if F[f, 0] == r else 1 if F[f, 1] == r else 2; a1, a2 = F[f, (k + 1) % 3], F[f, (k + 2) % 3]
                if kil[a1] or kil[a2]: iyi = False; break
                n0 = _nrm(V[r], V[a1], V[a2]); n1 = _nrm(h, V[a1], V[a2]); l0 = np.sqrt((n0 * n0).sum()); l1 = np.sqrt((n1 * n1).sum())
                if (n0 * n1).sum() < .55 * l0 * l1 or l1 < .10: iyi = False; break
                if ((h - V[a1]) ** 2).sum() > Lmax * Lmax: iyi = False; break
            if not iyi: break
        if not iyi: continue
        tut, at = (p, q) if (sinir[p] or ozel[p]) or not (sinir[q] or ozel[q]) else (q, p); V[tut] = h; y[at] = tut; top += 1
        for r in (p, q):
            for i in range(b[r], b[r + 1]):
                for k in range(3): kil[F[d[i], k]] = True
    return y, top
@nb.njit(cache=True)
def cevir(V, F, A, sira, olc):
    """A: iç kenar -> (yüz1, yüz2). Delaunay ölçütüyle köşegen çevirme (bağımsız kenarlar)."""
    kil = np.zeros(len(F), np.bool_); say = 0; b_, d_ = _csr(F, len(V)); kk = np.zeros(len(V), np.bool_)
    for e in sira:
        f, g = A[e]
        if kil[f] or kil[g]: continue
        # ortak kenar p->q (f yönünde)
        p = q = r = s = -1
        for k in range(3):
            a, b = F[f, k], F[f, (k + 1) % 3]
            for m in range(3):
                if F[g, m] == b and F[g, (m + 1) % 3] == a: p, q, r, s = a, b, F[f, (k + 2) % 3], F[g, (m + 2) % 3]
        if p < 0 or r == s or kk[r] or kk[s] or kk[p] or kk[q]: continue
        var = False  # r-s kenarı zaten varsa çevirme
        for i in range(b_[r], b_[r + 1]):
            if F[d_[i], 0] == s or F[d_[i], 1] == s or F[d_[i], 2] == s: var = True
        if var: continue
        n1 = _nrm(V[p], V[q], V[r]); n2 = _nrm(V[q], V[p], V[s]); m1 = _nrm(V[r], V[p], V[s]); m2 = _nrm(V[s], V[q], V[r]); nt = n1 + n2; lt = np.sqrt((nt * nt).sum()) + 1e-12; k1 = (m1 * nt).sum() / lt; k2 = (m2 * nt).sum() / lt
        if k1 < .03 * lt or k2 < .03 * lt: continue
        if (m1 * m2).sum() < .5 * np.sqrt((m1 * m1).sum() * (m2 * m2).sum()) and (n1 * n2).sum() > (m1 * m2).sum(): continue
        def_ = 0.
        a1 = V[p] - V[r]; b1 = V[q] - V[r]; a2 = V[p] - V[s]; b2 = V[q] - V[s]; c1 = (a1 * b1).sum() / np.sqrt((a1 * a1).sum() * (b1 * b1).sum()); c2 = (a2 * b2).sum() / np.sqrt((a2 * a2).sum() * (b2 * b2).sum())
        if np.arccos(max(-1., min(1., c1))) + np.arccos(max(-1., min(1., c2))) > np.pi + olc: F[f, 0], F[f, 1], F[f, 2] = r, p, s; F[g, 0], F[g, 1], F[g, 2] = s, q, r; kil[f] = kil[g] = True; kk[r] = kk[s] = kk[p] = kk[q] = True; say += 1
    return say
def kenarlar(F, n):
    E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; fi = np.tile(np.arange(len(F)), 3); s = np.sort(E, 1); an = s[:, 0] * n + s[:, 1]; o = np.argsort(an, kind='stable'); an, s, fi = an[o], s[o], fi[o]; u, i, c = np.unique(an, return_index=True, return_counts=True); return s[i], c, fi, i
def yarim_yenile(V, F, Yz, tur=10, Lmin=float(os.environ.get('LMIN', .665)), Lmax=float(os.environ.get('LMAX', 1.48)), ozel=None, bagli=None, izgara=None, say=print):
    """V, F: yarım ağ (x>=0). ozel: köşe -> True ise hiç oynamaz. izgara: ağırlıklı korunan köşeler (yalnız az kayar)."""
    ozel = np.zeros(len(V), bool) if ozel is None else ozel.copy()
    for t in range(tur):
        # böl
        E, c, fi, i = kenarlar(F, len(V)); (V, oz), F = hazirla.bol([V, ozel[:, None].astype(float)], F, lambda L: L[0], Lmax * (1.12 if t < 3 else 1), 1 if t else 3, koru=1); ozel = oz[:, 0] > .99
        # daralt
        for _ in range(2):
            E, c, fi, i = kenarlar(F, len(V)); sn = np.zeros(len(V), bool); sn[E[c == 1].ravel()] = True; l = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); k = np.nonzero(l < Lmin)[0]; k = k[np.argsort(l[k])]; y, to = daralt(V, F, E, k, sn, ozel, Lmax * 1.15); F = y[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; u = np.unique(F); z = np.full(len(V), -1); z[u] = np.arange(len(u)); V, ozel, F = V[u], ozel[u], z[F]
            if to == 0: break
        # çevir
        for _ in range(8):
            E, c, fi, i = kenarlar(F, len(V)); m = np.nonzero(c == 2)[0]; A = np.stack([fi[i[m]], fi[i[m] + 1]], 1); r = np.random.default_rng(t * 7 + _).permutation(len(m)); ce = cevir(V, F, A, r, .02)
            if ce == 0: break
        # yay
        for _ in range(3 if t < tur - 1 else 8):
            E, c, fi, i = kenarlar(F, len(V)); sn = np.zeros(len(V), bool); sn[E[c == 1].ravel()] = True; n = normal(V, F); I, J = np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]]; cc = np.r_[c, c]; tut = ~sn[I] | (cc == 1); W = sp.coo_matrix((np.ones(tut.sum()), (I[tut], J[tut])), (len(V),) * 2).tocsr(); d = (W @ V) / np.asarray(W.sum(1)) - V; d -= n * (d * n).sum(1, keepdims=True); d[sn, 0] = 0; d[ozel] = 0; P = V + .5 * d; ti, bc = Yz.bul(P, n); P = (Yz.v[Yz.f[ti]] * bc[..., None]).sum(1); P[sn, 0] = 0; P[ozel] = V[ozel]; V = P
        if t % 3 == 0: E, c, *_ = kenarlar(F, len(V)); l = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); say(f'   tur {t} köşe {len(V)} üçgen {len(F)} kenar {np.percentile(l, [1, 10, 50, 90, 99, 100]).round(2)} fazla {(c > 2).sum()} açık {(c == 1).sum()}')
    E, c, fi, i = kenarlar(F, len(V)); l = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); say(f'  yarım: köşe {len(V)} üçgen {len(F)} kenar yüzdelik {np.percentile(l, [1, 10, 50, 90, 99, 100]).round(2)} fazla kenar {(c > 2).sum()}'); return V, F
# ---------------- omurga koordinatı ve halkalı borular ----------------
from scipy.interpolate import CubicSpline
_k = np.array(ISK['kesit']); _cy = CubicSpline(_k[:, 0], _k[:, 1]); _z = np.linspace(-6.4, 11.25, 7000); _P = np.stack([0 * _z, _cy(_z), _z], 1); _s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(_P, axis=0), axis=1))]; _T = bir(np.gradient(_P, axis=0)); _ag = cKDTree(_P[:, 1:]); zs = lambda z: float(np.interp(z, _z, _s))
def omurga(p):
    """s: omurga boyu (kafadan kuyruğa), a: açı (0 sırt, pi karın)."""
    s = _s[_ag.query(p[:, 1:])[1]]
    for _ in range(2): c = np.stack([np.interp(s, _s, _P[:, k]) for k in range(3)], 1); t = bir(np.stack([np.interp(s, _s, _T[:, k]) for k in range(3)], 1)); s = s + ((p - c) * t).sum(1)
    c = np.stack([np.interp(s, _s, _P[:, k]) for k in range(3)], 1); t = bir(np.stack([np.interp(s, _s, _T[:, k]) for k in range(3)], 1)); u = np.cross(t, [1., 0, 0]); u *= np.sign(u[:, 1:2]); d = p - c; return s, np.arctan2(np.abs(p[:, 0]), (d * u).sum(1))
def halka_kes(H, S, A, sk, bolge):
    """s = sk eş çizgisi (sağ yarı): gerilmiş konumlar açıya göre sıralı, x=0'dan x=0'a."""
    f = H['f'][bolge]; q = S[f] - sk; m = (q.min(1) < 0) & (q.max(1) >= 0); f, q = f[m], q[m]; W, AA, X = [], [], []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        k = (q[:, i] < 0) != (q[:, j] < 0); t = (q[k, i] / (q[k, i] - q[k, j]))[:, None]; a, b = f[k, i], f[k, j]; W.append(H['w'][a] * (1 - t) + H['w'][b] * t); AA.append(A[a] * (1 - t[:, 0]) + A[b] * t[:, 0]); X.append(H['v'][a, 0] * (1 - t[:, 0]) + H['v'][b, 0] * t[:, 0])
    W, AA, X = np.concatenate(W), np.concatenate(AA), np.concatenate(X); k = X > 0; W, AA = W[k], AA[k]; o = np.argsort(AA); W, AA = W[o], AA[o]; b = np.linspace(0, np.pi, 181); c = np.digitize(AA, b) - 1; Y = np.array([W[c == i].mean(0) for i in range(180) if (c == i).any()]); Y = np.concatenate([Y[:1] * [0, 1, 1], Y, Y[-1:] * [0, 1, 1]]); return Y
def esit(Y, m): l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]; t = np.linspace(0, l[-1], m + 1); return np.stack([np.interp(t, l, Y[:, k]) for k in range(3)], 1), l[-1]
def fermuar(V, a, b, ters=False):
    """İki köşe şeridini üçgenle birleştirir (kısa köşegen)."""
    i = j = 0; F = []
    while i < len(a) - 1 or j < len(b) - 1:
        if j == len(b) - 1 or (i < len(a) - 1 and np.linalg.norm(V[a[i + 1]] - V[b[j]]) * (1 + .02 * (i - j * (len(a) - 1) / max(len(b) - 1, 1))) < np.linalg.norm(V[a[i]] - V[b[j + 1]])): t = (a[i], a[i + 1], b[j]); i += 1
        else: t = (a[i], b[j + 1], b[j]); j += 1
        F.append(t[::-1] if ters else t)
    return F
def boru(H, S, A, z0, z1, mk, uc=False, say=print):
    """z0..z1 arası halkalı ızgara (sağ yarı). mk(boy_w, sk) -> yarım halkadaki parça sayısı."""
    bolge = (H['v'][H['f']][:, :, 0].max(1) > -1e-9) & (np.abs(S[H['f']].mean(1)) < 99); s0, s1 = zs(z0), zs(z1); sk = [s0]; bk = [hazirla.BOY[a][1] for a in ('boyun6', 'boyun5', 'boyun4', 'boyun3', 'boyun2', 'boyun1', 'gogus2', 'kok', 'kalca', 'kuyruk1', 'kuyruk2', 'kuyruk3', 'kuyruk4', 'kuyruk5', 'kuyruk6', 'kuyruk7', 'kuyruk8', 'kuyruk9')]; bz = [-5.84, -5.24, -4.59, -3.94, -3.3, -2.64, -1.6, .5, 2.5, 3.5, 4.45, 5.45, 6.45, 7.45, 8.4, 9.3, 10.1, 10.9]
    while sk[-1] < s1: sk.append(sk[-1] + np.interp(np.interp(sk[-1], _s, _z), bz, bk))
    sk = np.array(sk); sk = s0 + (sk - s0) * (s1 - s0) / (sk[-1] - s0); V, R = [], []; m = None
    for x in sk:
        Y = halka_kes(H, S, A, x, bolge); _, l = esit(Y, 4); h = mk(l, x); m = h if m is None else max(min(m, h), m - 1); P, _ = esit(Y, m); R.append(np.arange(len(P)) + sum(map(len, V))); V.append(P)
    V = np.concatenate(V); F = []
    for a, b in zip(R[:-1], R[1:]):
        if len(a) == len(b):
            for j in range(len(a) - 1): F += [(a[j], a[j + 1], b[j]), (a[j + 1], b[j + 1], b[j])] if j % 2 else [(a[j], b[j + 1], b[j]), (a[j], a[j + 1], b[j + 1])]
        else: F += fermuar(V, a, b)
    if uc: k = H['v'][:, 2].argmax(); t = H['w'][k] * [0, 1, 1]; V = np.concatenate([V, t[None]]); F += [(R[-1][j], R[-1][j + 1], len(V) - 1) for j in range(len(R[-1]) - 1)]
    say('  boru', (z0, z1), 'halka', len(R), 'sütun', [len(r) - 1 for r in R]); return V, np.array(F), R
def sinir_yolu(V, F, tas):
    """x=0 dışındaki açık kenarlardan, tas(köşe) koşulunu sağlayan en uzun yol: üst ortadan alt ortaya."""
    E, c, fi, i = kenarlar(F, len(V)); b = E[(c == 1) & ~((np.abs(V[E[:, 0], 0]) < 1e-6) & (np.abs(V[E[:, 1], 0]) < 1e-6))]; b = b[tas[b].all(1)]; kom = {}
    for p, q in b: kom.setdefault(int(p), []).append(int(q)); kom.setdefault(int(q), []).append(int(p))
    uc = [k for k in kom if abs(V[k, 0]) < 1e-6]; G = sp.coo_matrix((np.linalg.norm(V[b[:, 0]] - V[b[:, 1]], axis=1), (b[:, 0], b[:, 1])), (len(V),) * 2).tocsr(); from scipy.sparse.csgraph import dijkstra; en = (-1, None)
    for a in uc:
        D, on = dijkstra(G, False, a, True)
        for q in uc:
            if q != a and np.isfinite(D[q]) and D[q] > en[0]: en = (D[q], (a, q, on))
    a, q, on = en[1]; y = [q]
    while y[-1] != a: y.append(int(on[y[-1]]))
    return np.array(y)
def yari_yuzey(H, hedef):
    import subprocess; v, w, f = H['v'].copy(), H['w'].copy(), H['f']; e = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; l = np.full(len(v), 1e9); d = np.linalg.norm(v[e[:, 0]] - v[e[:, 1]], axis=1); np.minimum.at(l, e[:, 0], d); np.minimum.at(l, e[:, 1], d); m = np.abs(v[:, 0]) < .3 * l; v[m, 0] = 0; w[m, 0] = 0
    n = len(v); ek = np.stack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1).reshape(-1, 2); s = np.sort(ek, 1); an, ters = np.unique(s[:, 0] * n + s[:, 1], return_inverse=True); p, q = an // n, an % n; k = v[p, 0] * v[q, 0] < 0; t = (v[p[k], 0] / (v[p[k], 0] - v[q[k], 0]))[:, None]; yeni = np.full(len(an), -1); yeni[k] = n + np.arange(k.sum()); v = np.concatenate([v, v[p[k]] * (1 - t) + v[q[k]] * t]); w = np.concatenate([w, w[p[k]] * (1 - t) + w[q[k]] * t]); v[n:, 0] = 0; w[n:, 0] = 0; o = yeni[ters].reshape(-1, 3); F = []
    for g, h in zip(f[(v[f][:, :, 0] > 0).any(1)], o[(v[f][:, :, 0] > 0).any(1)]):  # her üçgenin x >= 0 parçası
        c = []
        for j in range(3):
            if v[g[j], 0] >= 0: c.append(g[j])
            if h[j] >= 0: c.append(h[j])
        for j in range(1, len(c) - 1): F.append((c[0], c[j], c[j + 1]))
    F = np.array(F); u = np.unique(F); z = np.full(len(v), -1); z[u] = np.arange(len(u)); v, w, F = v[u], w[u], z[F]; g, c = IS + 'y_g.bin', IS + 'y_c.bin'; open(g, 'wb').write(np.array([len(w), len(F), hedef], 'u4').tobytes() + w.astype('f4').tobytes() + F.astype('u4').tobytes()); print(subprocess.run(['node', K + '/seyrelt.mjs', g, c], check=True, capture_output=True, text=True).stdout.strip()); F = np.fromfile(c, 'u4').reshape(-1, 3).astype(np.int64); _, et = connected_components(sp.coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(w),) * 2), False); ce = et[F[:, 0]]; F = F[ce == np.bincount(ce).argmax()]; u = np.unique(F); z = np.full(len(v), -1); z[u] = np.arange(len(u)); return w[u], z[F], v[u]
def igne_sil(V, F, say, en=260):
    """Üç köşeli boğazları keser: yüz olmayan 3'lü kenar halkasının küçük yanı atılır, yerine tek üçgen konur (iğne gibi çukurlar)."""
    for tur in range(60):
        kom = {}; yuz = {}
        for i, t in enumerate(F.tolist()):
            for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): kom.setdefault(a, set()).add(b); kom.setdefault(b, set()).add(a); yuz.setdefault((min(a, b), max(a, b)), []).append(i)
        var = {tuple(sorted(t)) for t in F.tolist()}; bul = [(a, b, c) for a in kom for b in kom[a] if b > a for c in kom[a] & kom[b] if c > b and (a, b, c) not in var]; en_iyi = None
        for t in bul:
            kes = {(t[0], t[1]), (t[1], t[2]), (t[0], t[2])}; bas = yuz[(t[0], t[1])]
            for b0 in bas:
                gor = {b0}; y = [b0]
                while y and len(gor) <= en:
                    i = y.pop(); f = F[i].tolist()
                    for a, b in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0])):
                        k = (min(a, b), max(a, b))
                        if k in kes: continue
                        for j in yuz[k]:
                            if j not in gor: gor.add(j); y.append(j)
                if len(gor) <= en and (en_iyi is None or len(gor) > len(en_iyi[0])): en_iyi = (gor, t)
        if en_iyi is None: break
        gor, t = en_iyi; kal = np.ones(len(F), bool); kal[list(gor)] = False; G = F[kal]; e = {(int(p), int(q)) for x in G for p, q in ((x[0], x[1]), (x[1], x[2]), (x[2], x[0]))}; a, b, c = t; yeni = (b, a, c) if (a, b) in e else (a, b, c); F = np.concatenate([G, [yeni]]); say('  iğne kesildi', len(gor), V[list(t)].mean(0).round(1))
    return F
def bitir(V, F, H, Yw, say, GW=None, GR_=None, gm=None, OW=None, OR=None, om=None):
    """Aynala, gerçek yüzeye taşı, yontuya oturt, yaz."""
    import tasi
    F = igne_sil(V, F, say); gi, gp = np.zeros(0, int), np.zeros((0, 3)); omuz_no = np.zeros(0, int)
    def kapa(W0, R0, M, orta, V, F, gi, gp):  # iç halkanın içine yelpaze; halka köşeleri yontudaki yerine döner
        i = cKDTree(V).query(W0)[1]; ic = i[-M:]; Y = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; an = Y[:, 0] * len(V) + Y[:, 1]; tr = Y[:, 1] * len(V) + Y[:, 0]; son = {int(q): int(p) for p, q in Y[~np.isin(an, tr)]}; L = [int(ic[0])]  # halkanın açık kenar döngüsü (kenarları bölünmüş olabilir)
        while son[L[-1]] != L[0]: L.append(son[L[-1]])
        k = len(V); V = np.concatenate([V, V[ic].mean(0, keepdims=True)]); F = np.concatenate([F, np.array([(L[j], L[(j + 1) % len(L)], k) for j in range(len(L))])]); return V, F, np.r_[gi, i, k], np.concatenate([gp, R0, orta[None]]), np.r_[i, k]
    if GW is not None: V, F, gi, gp, _ = kapa(GW, GR_, 20, gm, V, F, gi, gp)
    if OW is not None: import omuz_yama; V, F, gi, gp, omuz_no = kapa(OW, OR, omuz_yama.M, om, V, F, gi, gp)
    n = len(V); orta = np.abs(V[:, 0]) < 1e-6; y = np.arange(n) + n; y[orta] = np.nonzero(orta)[0]; W = np.concatenate([V, V * [-1, 1, 1]]); F2 = np.concatenate([F, y[F][:, ::-1]]); u = np.unique(F2); z = np.full(len(W), -1); z[u] = np.arange(len(u)); W, F2 = W[u], z[F2]; es = np.r_[y, np.where(orta, np.arange(n), np.arange(n))]; es = z[es[u]]
    E, c, *_ = kenarlar(F2, len(W)); say('bütün: köşe', len(W), 'üçgen', len(F2), 'Euler', len(W) - len(E) + len(F2), 'açık', (c == 1).sum(), 'fazla', (c > 2).sum(), 'değerlik', np.bincount(np.bincount(E.ravel()))); nn = normal(W, F2); ti, bc = Yw.bul(W, nn); v = tasi.esitle((H['v'][H['f'][ti]] * bc[..., None]).sum(1), es); g = np.load(CIK + 'ham.npz'); Y = Yuzey(g['v'], g['f'], 6); sab = (z[gi], gp) if len(gi) else None; v = tasi.oturt(v, F2, Y, es, 3, sabit=sab); n_ = normal(v, F2); P = v[F2]; k = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); say('oturdu; normali ters üçgen', ((bir(k) * n_[F2].mean(1)).sum(1) < .1).sum()); v2 = v.copy()
    if len(omuz_no): X, O, uc = omuz_yama.halkalar(); K0, e, *_ = kanat_kok_kol(); i = z[omuz_no]; O = np.concatenate([O.reshape(-1, 3), O[-1].mean(0, keepdims=True)]); v2[i] = O; v2[es[i]] = O * [-1, 1, 1]; omuz_no = i
    np.savez(IS + 'deri.npz', v=v, f=F2, q=F2, kose=np.ones((len(F2), 3), bool), n=n_, es=es, w=W, v2=v2, omuz=omuz_no)
    import gor; P = [dict(v=v, f=F2, tel=True)]; gor.ciz(IS + 'd1.png', P, ['yan', 'arka2', 'omuz', 'kalca', 'kafa', 'boyunalt', 'onayak', 'boyunust'], en=900); gor.ciz(IS + 'd2.png', [dict(v=v2, f=F2)], ['yan', 'arka2', 'omuz', 'kalca', 'kafa', 'boyunalt', 'onayak', 'kafaarka'], en=700)
def kanat_kok_kol(): import kanat_kok; return kanat_kok.kol()
if __name__ == '__main__':
    import tasi; t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True); H = {k: v for k, v in np.load(IS + 'hazir.npz').items()}; H['f'] = H['f'].astype(np.int64); Yw = Yuzey(H['w'], H['f']); S, A = omurga(H['v'])
    # sağ yarı: x = 0'da kesilmiş ince yüzey, gerilmiş uzayda seyreltilmiş
    
    if '--son' in sys.argv: z = np.load(IS + 'yari1.npz'); bitir(z['v'], z['f'], H, Yw, say, z['gw'], z['gr'], z['gm'], z['ow'], z['oR'], z['om']); sys.exit()
    w, F, rest = yari_yuzey(H, int(os.environ.get('YARI', 15000))); import goz_yama; w, F, rest, gh, gm = goz_yama.yerles(w, F, rest, 20, say); GW, GR_ = w[gh].copy(), rest[gh].copy(); import omuz_yama; w, F, rest, oh, om = omuz_yama.yerles(w, F, rest, say); OW, OR = w[oh].copy(), rest[oh].copy(); s, a = omurga(rest); say('sağ yarı', len(F))
    NB = (-5.80, -2.95); KB = (3.45, 11.12); at = np.zeros(len(F), bool); sf = s[F].mean(1); zf = rest[F].mean(1)[:, 2]; yf = rest[F].mean(1)[:, 1]
    for z0, z1 in (NB, KB): at |= (sf > zs(z0) - .10) & ((sf < zs(z1) + .12) | (z1 > 11)) & (yf > -1.0)
    F = F[~at]; _, et = connected_components(sp.coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (len(w),) * 2), False); ce = et[F[:, 0]]; bu = np.bincount(ce); en = np.argsort(-bu)[:2]; say('kalan parçalar', np.sort(bu)[::-1][:6]); F = F[np.isin(ce, en)]
    Vn, Fn, Rn = boru(H, S, A, *NB, lambda l, x: 15); Vk, Fk, Rk = boru(H, S, A, *KB, lambda l, x: int(np.clip(round(l / 1.02), 5, 15)), True); o1 = len(w); o2 = o1 + len(Vn); V = np.concatenate([w, Vn, Vk]); Rn = [r + o1 for r in Rn]; Rk = [r + o2 for r in Rk]; tas = lambda z, g: np.abs(np.r_[s, np.full(len(Vn) + len(Vk), 1e9)] - zs(z)) < g; EK_ = []
    for z, r in ((NB[0], Rn[0]), (NB[1], Rn[-1]), (KB[0], Rk[0])):
        y = sinir_yolu(V, F, tas(z, .9)); y = y if a[y[0]] < a[y[-1]] else y[::-1]; f = np.array(fermuar(V, y, r)); EK_.append(f); say('  dikildi', z, len(y), len(r))
    F = np.concatenate([F, Fn + o1, Fk + o2, *EK_]); ozel = np.zeros(len(V), bool); 
    for R in (Rn[1:-1], Rk[1:]): ozel[np.concatenate(R)] = True
    ozel[-1] = True; ozel[cKDTree(V[:o1]).query(np.concatenate([GW, OW]))[1]] = True; u = np.unique(F); z = np.full(len(V), -1); z[u] = np.arange(len(u)); V, F, ozel = V[u], z[F], ozel[u]
    # yön tutarlılığı: yüzey normaline göre çevir
    P = V[F]; g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); m = P.mean(1); ti, bc = Yw.bul(m, g * 0); 
    ters = (Yw.n[ti] * g).sum(1) < 0; say('ters üçgen', ters.sum()); F[ters] = F[ters][:, ::-1]
    def yonlendir(V, F):  # komşu yönleri eşitle (yayılma), sonra çoğunluğa göre
        E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; fi = np.tile(np.arange(len(F)), 3); k = np.sort(E, 1); an = k[:, 0] * len(V) + k[:, 1]; o = np.argsort(an, kind='stable'); m = np.nonzero(an[o][1:] == an[o][:-1])[0]; i, j = o[m], o[m + 1]; ayni = (E[i, 0] == E[j, 0]); kom = {}
        for p, q, x in zip(fi[i], fi[j], ayni): kom.setdefault(p, []).append((q, x)); kom.setdefault(q, []).append((p, x))
        cv = np.full(len(F), -1); 
        for b in range(len(F)):
            if cv[b] >= 0: continue
            cv[b] = 0; y = [b]
            while y:
                p = y.pop()
                for q, x in kom.get(p, []):
                    if cv[q] < 0: cv[q] = cv[p] ^ int(x); y.append(q)
        F = F.copy(); F[cv == 1] = F[cv == 1][:, ::-1]; P = V[F]; g = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ti, _ = Yw.bul(P.mean(1), g * 0); d = (Yw.n[ti] * g).sum(1); return F[:, ::-1] if d.sum() < 0 else F
    def delikler(V, F):  # orta çizgi dışındaki açık döngüleri yelpazeyle kapat
        E, c, fi, i = kenarlar(F, len(V)); print('  açık (orta dışı)', ((c == 1) & ~((np.abs(V[E[:, 0], 0]) < 1e-6) & (np.abs(V[E[:, 1], 0]) < 1e-6))).sum(), 'fazla', (c > 2).sum()); kotu = np.isin(np.arange(len(E)), np.nonzero(c > 2)[0]); sil = np.zeros(len(F), bool)
        for e in np.nonzero(c > 2)[0]: sil[fi[i[e] + 2:i[e] + c[e]]] = True
        F = F[~sil]; Y = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; an = Y[:, 0] * len(V) + Y[:, 1]; tr = Y[:, 1] * len(V) + Y[:, 0]; ac = Y[~np.isin(an, tr)]; son = {}; orta = (np.abs(V[ac[:, 0], 0]) < 1e-6) & (np.abs(V[ac[:, 1], 0]) < 1e-6)
        for p, q in ac: son.setdefault(int(q), []).append(int(p))
        ek = []; dongu = []
        while son:
            a0 = next(iter(son)); L = [a0]; yer = {a0: 0}; a = a0
            while a in son:
                b = son[a].pop()
                if not son[a]: del son[a]
                if b in yer: dongu.append(L[yer[b]:]); [yer.pop(x) for x in L[yer[b] + 1:]]; L = L[:yer[b] + 1]; a = b
                else: yer[b] = len(L); L.append(b); a = b
        dongu.sort(key=len, reverse=True); print('  döngüler', [len(x) for x in dongu][:12]); 
        for L in dongu:
            if len(L) < 3 or (np.abs(V[L, 0]) < 1e-6).mean() > .55 or ozel[L].all(): continue
            for j in range(1, len(L) - 1): ek.append((L[0], L[j], L[j + 1]))
        return np.r_[F, np.array(ek, np.int64).reshape(-1, 3)] if ek else F
    F = yonlendir(V, F); F = delikler(V, F); F = yonlendir(V, F); E, c, *_ = kenarlar(F, len(V)); say('başlangıç: açık', (c == 1).sum(), 'fazla', (c > 2).sum()); np.savez(IS + 'yari0.npz', v=V, f=F, ozel=ozel)
    if '--son' in sys.argv: z = np.load(IS + 'yari1.npz'); bitir(z['v'], z['f'], H, Yw, say, z['gw'], z['gr'], z['gm'], z['ow'], z['oR'], z['om']); sys.exit()
    V, F = yarim_yenile(V, F, Yw, int(os.environ.get('TUR', 12)), ozel=ozel, say=say); np.savez(IS + 'yari1.npz', v=V, f=F, gw=GW, gr=GR_, gm=gm, ow=OW, oR=OR, om=om); bitir(V, F, H, Yw, say, GW, GR_, gm, OW, OR, om)
