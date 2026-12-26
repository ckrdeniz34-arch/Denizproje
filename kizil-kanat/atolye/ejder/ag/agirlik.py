"""Ağırlık düzeltmeleri: sert parçaların çevresindeki deri o kemiğe kilitlenir, sırt levhaları kökündeki derinin ağırlığını taşır, kanat kökü halkaları kolla gider."""
import numpy as np; from ortak import *; from scipy.spatial import cKDTree
def kay(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def karis(W, k, hedef): return W * (1 - k[:, None]) + hedef * k[:, None]
def tek(ad): w = np.zeros(len(AD), np.float32); w[NO[ad]] = 1; return w
def yay(W, v, F, k, tur=60):
    """Ağırlıkları yüzeyde yayar; k (N, 0-1): ne kadar serbest."""
    import scipy.sparse as sp; E = np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]; l = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); A = sp.coo_matrix((1 / np.maximum(l, .01), (E[:, 0], E[:, 1])), (len(v),) * 2).tocsr(); A = A + A.T; A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A; k = k[:, None]
    for _ in range(tur): W = W * (1 - .6 * k) + (A @ W) * .6 * k
    return W
def duzelt(d, W, P, gev=True):
    """d: deri.npz; W: (N,88); P: parca.npz sözlüğü (kb, ka yerinde güncellenir). Dönüş W, P."""
    v = d['v']; W = W.copy(); T = cKDTree(v); F = d['f']; z = v[:, 2]
    # ense ve boğaz: kafa-boyun geçişi yarım metreye yayılır (kafatası ve çene sabit)
    kafa = W[:, NO['kafa']] + W[:, NO['cene']]; k = kay(-6.50, -6.22, z) * (1 - kay(-5.5, -5.0, z)); alt = kay(-.2, -.8, d['n'][:, 1]); k = np.maximum(k, alt * kay(-6.62, -6.40, z) * (1 - kay(-5.5, -5.0, z)) * (v[:, 1] < 1.60)); W = yay(W, v, F, k, 90)
    for S in 'rl': W = yay(W, v, F, 1 - kay(.13, .22, np.linalg.norm(v - EK[NO['goz_' + S]], axis=1)), 7); j = NO['kapak_' + S]; k0 = W[:, j].copy(); k1 = np.clip(k0 * 1.42, 0, 1); W = W * ((1 - k1) / np.maximum(1 - k0, 1e-6))[:, None]; W[:, j] = k1  # göz kapağı: kenar dişlenmesin, tam kapansın
    for no in np.unique(P['no']):
        m = P['no'] == no; b = P['bolge'][m][0]; p = P['v'][m]; kb, ka = P['kb'][m][0], P['ka'][m][0]
        if b in (2, 5):  # boynuz ve tırnak: kökün çevresi
            w = yogun(kb[None], ka[None])[0]; uz, i = T.query(p); yk = p[uz < (.07 if b == 2 else .05)]; yk = yk if len(yk) else p[:4]; D = cKDTree(yk).query(v)[0]; k = 1 - (kay(.05, .20, D) if b == 2 else kay(.02, .08, D)); W = karis(W, k, w)
        elif b == 3:  # levha: köke en yakın deri köşelerinin ortalaması, bütün levhada aynı
            uz, i = T.query(p); s = np.argsort(uz)[:4]; q, j = T.query(p[s].mean(0), k=6); g = np.exp(-(q / .12) ** 2); w = (W[j] * g[:, None]).sum(0) / g.sum(); kb2, ka2 = agirlik4(w[None]); P['kb'][m], P['ka'][m] = kb2, ka2
    # hareket karelerinde aşırı uzayan yerler: geçişi genişlet (kafa, ayaklar, boynuz ve tırnak dipleri sabit)
    if gev:
        import gevset; rijit = np.zeros(len(v)); 
        for no in np.unique(P['no']):
            m = P['no'] == no
            if P['bolge'][m][0] in (2, 5): rijit = np.maximum(rijit, 1 - kay(.05, .20, cKDTree(P['v'][m]).query(v)[0]))
        serbest = (1 - rijit) * kay(-6.35, -6.05, z) * kay(-2.95, -2.6, v[:, 1]); W = gevset.gevset(v, F, W, serbest)
    if 'omuz' in d and len(d['omuz']):  # halkalar: A deri gibi, B1, B2, C, D kolla
        import omuz_yama as O; M = O.M; k = np.repeat([0, .55, .95, 1, 1], M); k = np.r_[k, 1.]
        for S, i in (('r', d['omuz']), ('l', d['es'][d['omuz']])): W[i] = karis(W[i], k, tek('kol_' + S))
    return W / W.sum(1, keepdims=True), P
