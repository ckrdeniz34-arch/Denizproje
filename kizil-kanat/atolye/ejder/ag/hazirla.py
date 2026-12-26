"""1. adım: yontuyu yeniden ağ örmeye hazırlar. Deriyi ~200 bin üçgene indirir, her yere istenen kenar boylarını (kemik boyunca, halka boyunca) yazar ve yüzeyi bu ölçüde gerer: gerilmiş yüzeyde her dörtgen 1 birimdir.
python hazirla.py -> S/ejder/ag/hazir.npz"""
import sys, os, time, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl, fast_simplification as fs; from ortak import *; from scipy.spatial import cKDTree
# kemik: (halka boyunca, kemik boyunca) kenar boyu, metre
BOY = dict(kok=(.14, .17), bel=(.13, .16), kalca=(.12, .14), kuyruk1=(.115, .16), kuyruk2=(.105, .18), kuyruk3=(.095, .19), kuyruk4=(.084, .19), kuyruk5=(.076, .19), kuyruk6=(.068, .18), kuyruk7=(.058, .165), kuyruk8=(.048, .14), kuyruk9=(.036, .10), gogus1=(.145, .17), gogus2=(.13, .14), boyun1=(.125, .14), boyun2=(.11, .135), boyun3=(.10, .135), boyun4=(.092, .135), boyun5=(.084, .13), boyun6=(.074, .11),
    kafa=(.040, .044), cene=(.040, .046), dil1=(.05, .05), dil2=(.05, .05), goz=(.03, .03), kapak=(.024, .026), kol=(.085, .085), on1=(.10, .115), on2=(.058, .10), on3=(.054, .075), onp=(.040, .055), ar1=(.115, .125), ar2=(.075, .115), ar3=(.058, .085), arp=(.042, .058))
def tablo(i): a = AD[i]; b = a[:-2] if a[-2:] in ('_r', '_l') else a; b = b if b in BOY else b[:-1] if b[:-1] in BOY else 'kol'; return BOY[b]
def eksen():
    """Kemik doğrultusu: çocuğa ya da uca doğru."""
    E = np.zeros((len(AD), 3)); co = {}
    for i, a in enumerate(ANA): co.setdefault(a, []).append(i)
    OZ = {'kok': (0, 0, 1), 'gogus2': (0, .18, -1), 'kalca': (0, 0, 1), 'boyun6': (0, .15, -1), 'kafa': (0, -.1, -1), 'cene': (0, -.1, -1), 'on3_r': (0, -1, -.4), 'on3_l': (0, -1, -.4), 'ar3_r': (0, -1, -.6), 'ar3_l': (0, -1, -.6), 'kol_r': (1, .1, 0), 'kol_l': (-1, .1, 0)}
    for i, a in enumerate(AD):
        if a in OZ: d = np.array(OZ[a], float)
        elif a in UC: d = UC[a] - EK[i]
        elif a == 'kuyruk9': d = UC['kuyruk'] - EK[i]
        elif i in co: d = EK[co[i][0]] - EK[i]
        else: d = np.array([0, 0, -1.])
        E[i] = bir(d)
    return E
def alanlar(v, n, kb, ka, tip):
    """Köşe başına (La, Lb, eksen yönü)."""
    T = np.array([tablo(i) for i in range(len(AD))]); X = eksen(); lb = np.exp((np.log(T[kb, 0]) * ka).sum(1)); la = np.exp((np.log(T[kb, 1]) * ka).sum(1)); e = X[kb[:, 0]]; ek = np.zeros_like(v)
    for j in range(4): x = X[kb[:, j]]; ek += x * np.sign((x * e).sum(1, keepdims=True) + 1e-9) * ka[:, j:j + 1]  # omurgada ön ve arka kemikler ters yöne bakar: işaret eşitle
    # eklemler: kemik boyunca sıklaş
    for a, r, k in (('on2', .30, .62), ('on3', .26, .66), ('ar2', .36, .62), ('ar3', .32, .62), ('on1', .45, .80), ('ar1', .5, .80)):
        for s in 'rl': d = np.linalg.norm(v - EK[NO[f'{a}_{s}']], axis=1); m = np.isin(kb[:, 0] , [NO[f'{b}_{s}'] for b in ('on1', 'on2', 'on3', 'ar1', 'ar2', 'ar3')] + [NO['gogus2'], NO['kalca']]); la *= 1 - (1 - k) * np.exp(-(d / r) ** 4) * m
    # kanat kökü omzu
    for s in 'rl': d = np.linalg.norm(v - EK[NO['kol_' + s]], axis=1); k = np.exp(-(d / .62) ** 4); la *= 1 - .36 * k; lb *= 1 - .30 * k
    # baş: göz, burun deliği, dudak ince; ağız içi ve kafanın arkası seyrek
    bas = (ka * np.isin(kb, [NO[a] for a in ('kafa', 'cene', 'kapak_r', 'kapak_l', 'goz_r', 'goz_l')])).sum(1) > .5; iso = np.ones(len(v))
    for s in 'rl': d = np.linalg.norm(v - EK[NO['goz_' + s]], axis=1); iso *= 1 - .42 * np.exp(-(d / .20) ** 4)
    ic = tip == 2
    if ic.any():
        T_ = cKDTree(v[ic & bas]); dd, _ = cKDTree(v[~ic & bas]).query(v[ic & bas]); q = np.zeros(len(v)); q[np.nonzero(ic & bas)[0]] = dd; iso *= 1 + 1.1 * np.clip((q - .05) / .12, 0, 1)  # içeride seyrek
        d2, _ = T_.query(v); iso = np.where(bas & ~ic, iso * (1 - .22 * np.exp(-(d2 / .06) ** 2)), iso)
    la = np.where(bas, la * iso, la); lb = np.where(bas, lb * iso, lb); ek = ek - n * (ek * n).sum(1, keepdims=True); return la, lb, ek
def yumusat(A, f, tur):
    n = len(A); E = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]; W = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)).tocsr(); W = W + W.T; W = sp.diags(1 / np.asarray(W.sum(1)).ravel()) @ W
    for _ in range(tur): A = A * .5 + (W @ A) * .5
    return A
def ger(v, f, la, lb, ek, tur=6):
    """Üçgen başına hedef biçim (eksen/La, halka/Lb) ile Poisson + yerel dönme (ARAP): dönüş gerilmiş konumlar."""
    a, b, c = f.T; e = [v[c] - v[b], v[a] - v[c], v[b] - v[a]]; N = bir(np.cross(e[1], e[2])); A = ek[f].mean(1); A = A - N * (A * N).sum(1, keepdims=True); zayif = np.linalg.norm(A, axis=1) < .15; A = bir(np.where(zayif[:, None], np.cross(N, [.3, .5, .8]), A)); B = np.cross(N, A); Ka = 1 / np.exp(np.log(la[f]).mean(1)); Kb = 1 / np.exp(np.log(lb[f]).mean(1)); g = np.sqrt(Ka * Kb); Ka = np.where(zayif, g, Ka); Kb = np.where(zayif, g, Kb)
    H = [A * ((x * A).sum(1) * Ka)[:, None] + B * ((x * B).sum(1) * Kb)[:, None] for x in e]  # hedef kenarlar (kendi düzleminde)
    al = np.linalg.norm(np.cross(H[1], H[2]), axis=1) + 1e-12; ct = [-(H[1] * H[2]).sum(1) / al, -(H[2] * H[0]).sum(1) / al, -(H[0] * H[1]).sum(1) / al]; ct = [np.clip(x, -5, 30) / 2 for x in ct]; n = len(v); I, J, V = [], [], []
    for (i, j), w in zip(((b, c), (c, a), (a, b)), ct): I += [i, j, i, j]; J += [j, i, i, j]; V += [-w, -w, w, w]
    L = sp.csc_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n, n)) + sp.eye(n, format='csc') * 1e-7; lu = spl.splu(L, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=0.); R = np.repeat(np.eye(3)[None], len(f), 0); x = None
    for t in range(tur):
        r = np.zeros_like(v)
        for (i, j), w, h in zip(((b, c), (c, a), (a, b)), ct, H): q = np.einsum('nij,nj->ni', R, h) * w[:, None]; np.add.at(r, j, q); np.add.at(r, i, -q)
        x = lu.solve(r)
        if t == tur - 1: break
        # yerel dönme: üçgenin kendi hali + komşu yumuşatması (köşe üzerinden)
        E = [x[c] - x[b], x[a] - x[c], x[b] - x[a]]; M = sum(np.einsum('ni,nj->nij', p, h) * w[:, None, None] for p, h, w in zip(E, H, [np.abs(q) for q in ct])); nn = bir(np.cross(E[1], E[2])); M += np.einsum('ni,nj->nij', nn, N) * (al * .5)[:, None, None]; P = np.zeros((n, 9))
        for i in (a, b, c): np.add.at(P, i, M.reshape(-1, 9))
        P = yumusat(P, f, 4); M = P[f].sum(1).reshape(-1, 3, 3); U, _, Vt = np.linalg.svd(M); d = np.sign(np.linalg.det(U @ Vt)); U[:, :, 2] *= d[:, None]; R = U @ Vt
    E = [x[c] - x[b], x[a] - x[c], x[b] - x[a]]; al2 = np.linalg.norm(np.cross(E[1], E[2]), axis=1); return x, al2 / al, al.sum() / 2
def bol(L, f, uz, sinir, tur=8, koru=None):
    """uz(L) konumlarında sınırdan uzun kenarları ortadan böler (uyumlu); L: köşe dizileri listesi, hepsi doğrusal ara değerlenir."""
    for t in range(tur):
        x = uz(L); e = np.stack([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); s = np.sort(e.reshape(-1, 2), 1); n = len(x); an, ters = np.unique(s[:, 0] * n + s[:, 1], return_inverse=True); a, b = an // n, an % n; l = np.linalg.norm(x[a] - x[b], axis=1); m = l > sinir
        if koru is not None: k_ = L[koru][:, 0] > .99; m &= ~(k_[a] & k_[b])  # iki ucu sabit kenar bölünmez
        if not m.any(): break
        yeni = np.full(len(an), -1); yeni[m] = n + np.arange(m.sum()); L = [np.concatenate([A, (A[a[m]] + A[b[m]]) / 2]) for A in L]; k = yeni[ters].reshape(-1, 3); say = (k >= 0).sum(1); F = [f[say == 0]]
        q = say == 3; F += [np.stack([f[q, 0], k[q, 0], k[q, 2]], 1), np.stack([k[q, 0], f[q, 1], k[q, 1]], 1), np.stack([k[q, 2], k[q, 1], f[q, 2]], 1), k[q]]
        for j in range(3):  # tek kenar
            q = (say == 1) & (k[:, j] >= 0); A, B, C = f[q, j], f[q, (j + 1) % 3], f[q, (j + 2) % 3]; M = k[q, j]; F += [np.stack([A, M, C], 1), np.stack([M, B, C], 1)]
            q = (say == 2) & (k[:, j] < 0); A, B, C = f[q, j], f[q, (j + 1) % 3], f[q, (j + 2) % 3]; M, N = k[q, (j + 1) % 3], k[q, (j + 2) % 3]; F += [np.stack([M, C, N], 1)]; x2 = uz(L); d = np.linalg.norm(x2[A] - x2[M], axis=1) <= np.linalg.norm(x2[B] - x2[N], axis=1); F += [np.stack([np.where(d, A, A), np.where(d, B, B), np.where(d, M, N)], 1), np.stack([np.where(d, A, B), M, N], 1)]
        f = np.concatenate(F)
    return L, f
DURUS = {'cene': (-34, 0, 0), **{f'{b}_{t}': (x, 0, z * (1 if t == 'r' else -1)) for b, x, z in (('on1', 22, 48), ('ar1', -20, 44), ('on2', -10, 0), ('ar2', 14, 0), ('ar3', -10, 0)) for t in 'rl'}}  # bacaklar yana açık, ağız açık: gerilince uzuvlar birbirine değmesin
def seyrelt(v, w, f, hedef):
    import subprocess; g, c = IS + 'sey_g.bin', IS + 'sey_c.bin'; open(g, 'wb').write(np.array([len(v), len(f), hedef], 'u4').tobytes() + w.astype('f4').tobytes() + f.astype('u4').tobytes()); print(subprocess.run(['node', K + '/seyrelt.mjs', g, c], check=True, capture_output=True, text=True).stdout.strip()); h = np.fromfile(c, 'u4').reshape(-1, 3).astype(np.int64); os.remove(g); os.remove(c)
    return temizle(v, h)
def temizle(v, f):
    """Kapalı ve düzgün (manifold) hale getirir: en büyük parça, çift kenar denetimi, delik kapama."""
    for tur in range(8):
        f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; e = np.sort(np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]], 1); an = e[:, 0] * (len(v) + 1) + e[:, 1]; u, ters, say = np.unique(an, return_inverse=True, return_counts=True); kotu = (say[ters] > 2).reshape(3, -1).any(0); print('  tur', tur, 'fazla kenar', (say > 2).sum(), 'açık kenar', (say == 1).sum())
        if kotu.any(): f = f[~kotu]; continue
        if not (say == 1).any(): break
        # açık kenar döngülerini yelpazeyle kapat
        yon = np.r_[f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]][say[ters] == 1]; son = {}; 
        for a, b in yon: son.setdefault(int(b), []).append(int(a))
        ek = []
        while son:
            a0 = next(iter(son)); L = [a0]; a = a0
            while True:
                q = son.get(a)
                if not q: break
                b = q.pop(); 
                if not q: del son[a]
                if b == a0: break
                L.append(b); a = b
            for j in range(1, len(L) - 1): ek.append((L[0], L[j], L[j + 1]))
        f = np.r_[f, np.array(ek, np.int64).reshape(-1, 3)]
    m = sp.coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (len(v),) * 2); from scipy.sparse.csgraph import connected_components; _, et = connected_components(m, False); c = np.bincount(et[f[:, 0]]).argmax(); f = f[et[f[:, 0]] == c]; i = np.unique(f); y = np.full(len(v), -1); y[i] = np.arange(len(i)); f = y[f]; print('  köşe', len(i), 'yüz', len(f), 'Euler', len(i) - len(f) // 2); return v[i], f, i
if __name__ == '__main__':
    t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True); G = sys.argv[1] if len(sys.argv) > 1 else CIK + 'ham.npz' if os.path.exists(CIK + 'ham.npz') else S + 'form_a/govde.npz'
    g = np.load(G); v, f = g['v'].astype(np.float64), g['f']; tip = g['tip']; kb, ka = g['kb'], g['ka']; k = np.interp(v[:, 2], [-8, -6.3, -5.5, 12], [2., 2., 1., 1.]); q = np.interp(v[:, 1], [-3.2, -2.5, -1.9, 9], [1.8, 1.8, 1., 1.]); w = (v * np.maximum(k, q)[:, None]).astype(np.float32); say(G, len(f)); HED = int(sys.argv[2]) if len(sys.argv) > 2 else 240000
    V, F, i = seyrelt(v, w, f, HED); say('indirildi', F.shape); kb, ka, tip = kb[i], ka[i].astype(np.float64), tip[i]; ka /= ka.sum(1, keepdims=True); n = normal(V, F)
    la, lb, ek = alanlar(V, n, kb, ka, tip); la, lb = np.exp(yumusat(np.stack([np.log(la), np.log(lb)], 1), F, 6)).T; ek = yumusat(ek, F, 6)
    import poz; R, T = poz.matris(*poz.elle(DURUS)); P, ek = poz.deri(V, ek, kb, ka, R, T); W, oran, alan = ger(P, F, la, lb, ek); say('gerildi', 'hedef dörtgen', round(alan), 'alan oranı yüzdelikleri', np.percentile(oran, [2, 10, 50, 90, 98]).round(2))
    Y = yogun(kb, ka); (V, W, P, tipk), F = bol([V, W, P, tip[:, None].astype(float)], F, lambda L: L[1], .42); say('bölündü', F.shape); np.savez(IS + 'hazir.npz', v=V, f=F, w=W, p=P)
