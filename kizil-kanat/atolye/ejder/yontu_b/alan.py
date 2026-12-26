"""Köşe alanları: kemik ağırlıkları (kb, ka), pul akışı, istenen pul boyu, bölge türü. Sağ yarıda hesaplanır, sonda aynalanır."""
from alet import *
import govde as gv, kafa as kf, firca as fr
from scipy.sparse import coo_matrix, diags
from scipy.sparse.linalg import cg
@nb.njit(cache=True, fastmath=True)
def _kot(V, F):
    n = len(F); W = np.empty((n, 3)); A = np.zeros(len(V))
    for f in range(n):
        for q in range(3):
            i, j, k = F[f, q], F[f, (q + 1) % 3], F[f, (q + 2) % 3]; ux = V[i, 0] - V[k, 0]; uy = V[i, 1] - V[k, 1]; uz = V[i, 2] - V[k, 2]; vx = V[j, 0] - V[k, 0]; vy = V[j, 1] - V[k, 1]; vz = V[j, 2] - V[k, 2]
            cx = uy * vz - uz * vy; cy = uz * vx - ux * vz; cz = ux * vy - uy * vx; s = np.sqrt(cx * cx + cy * cy + cz * cz) + 1e-14; W[f, q] = min(max((ux * vx + uy * vy + uz * vz) / s, .02), 20.)
            if q == 0:
                for t in (i, j, k): A[t] += s / 6
    return W, A
class Yayici:
    """yüzey boyunca ısı yayılımıyla yumuşatma: (M + r² L) x = M x0"""
    def __init__(s, V, F):
        s.n = len(V); W, s.A = _kot(V, F); s.i = F[:, [0, 1, 2]].ravel(); s.j = F[:, [1, 2, 0]].ravel(); s.w = .5 * W.ravel()
    def __call__(s, X, r, tol=2e-4):
        r = np.broadcast_to(np.asarray(r, float), (s.n,)); k = s.w * (.5 * (r[s.i] + r[s.j])) ** 2; L = coo_matrix((np.r_[-k, -k], (np.r_[s.i, s.j], np.r_[s.j, s.i])), (s.n, s.n)).tocsr(); g = -np.asarray(L.sum(1)).ravel(); K = L + diags(g + s.A); P = diags(1 / (g + s.A)); X = np.asarray(X, float); b = X.ndim == 1; X = X[:, None] if b else X; Y = np.empty_like(X)
        for q in range(X.shape[1]): Y[:, q] = X[:, q] if np.ptp(X[:, q]) < 1e-9 else cg(K, s.A * X[:, q], x0=X[:, q], rtol=tol, maxiter=400, M=P)[0]
        return Y[:, 0] if b else Y

def genis_yay(V, F, N, X, r):
    """geniş yarıçaplı yayılım: seyrek ağda çözülür, sık ağa taşınır"""
    import fast_simplification as fs
    v, f = fs.simplify(V.astype(np.float32), F.astype(np.int32), target_reduction=max(0., 1 - 70000 / len(F))); v, f = sadelestir(v.astype(float), f.astype(np.int64)); n = normal(v, f); t = cKDTree(np.concatenate([V, .05 * N], 1)); x = X[t.query(np.concatenate([v, .05 * n], 1))[1]]; x = Yayici(v, f)(x, r(v)); d, i = cKDTree(np.concatenate([v, .05 * n], 1)).query(np.concatenate([V, .05 * N], 1), k=5); w = 1 / (d + .004) ** 2; w /= w.sum(1, keepdims=True); return (x[i] * w[..., None]).sum(1)
OMURGA = ['boyun6', 'boyun5', 'boyun4', 'boyun3', 'boyun2', 'boyun1', 'gogus2', 'gogus1', 'kok', 'bel', 'kalca'] + [f'kuyruk{i}' for i in range(1, 10)]
def omurga_agirlik(V):
    """omurga boyunca bükülme payları; her eklemde (o kemiğin döndüğü yer) yumuşak geçiş"""
    P = [KP['kafa']] + [KP[a] for a in OMURGA] + [UC['kuyruk']]; P = np.array(P); c = egri(P[:, 1:], 3000); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; _, i = cKDTree(c).query(V[:, 1:]); i = np.clip(i, 1, len(c) - 2); T = birim(c[i + 1] - c[i - 1]); S = s[i] + ((V[:, 1:] - c[i]) * T).sum(1)
    sk = {a: s[cKDTree(c).query(KP[a][1:])[1]] for a in ['kafa'] + OMURGA}; g = lambda a, w, art=1: kay(-w, w, art * (S - sk[a])); W = {}
    on = ['kok', 'gogus1', 'gogus2', 'boyun1', 'boyun2', 'boyun3', 'boyun4', 'boyun5', 'boyun6', 'kafa']; en = [.0, .30, .40, .40, .34, .32, .32, .32, .32, .17]; B = [np.ones(len(V))] + [g(a, w, -1) for a, w in zip(on[1:], en[1:])]  # öne doğru
    for q, a in enumerate(on): W[a] = B[q] * (1 - B[q + 1] if q + 1 < len(on) else 1)
    ar = ['kok', 'bel', 'kalca'] + [f'kuyruk{q}' for q in range(1, 10)]; en = [0, .42, .40, .40, .42, .44, .46, .46, .46, .44, .40, .36]; B = [np.ones(len(V))] + [g(a, w) for a, w in zip(ar[1:], en[1:])]
    for q, a in enumerate(ar):
        w = B[q] * (1 - B[q + 1] if q + 1 < len(ar) else 1); W[a] = W['kok'] * w if a == 'kok' else w
    t = np.zeros((len(V), 3)); t[:, 1:] = T; return W, t, S
def eklem(V, on, son, w):  # açıortay düzlemine göre alt kemiğin payı
    a, b, c = on, son[0], son[1]; n = birim(birim(b - a) + birim(c - b)); return kay(-w, w, (V - b) @ n)

def kapak(V, Y):
    """üst göz kapağının payı: aralığın üst kıyısında tam, kaşa doğru söner; ön köşede et kalın olduğu için sınır geniş"""
    f, s_, u_, rr = kf._goz_aci(*V.T); fi = np.arctan2(s_, np.maximum(f, 1e-3)); ps = np.arctan2(u_, np.maximum(np.hypot(f, s_), 1e-3)); q = (fi + .02) / .88; qq = np.clip(np.abs(q), 0, 1); eg = .10 * np.clip(q, -1.25, 1.25); ust = eg + .36 * (1 - qq ** 2.2) * (1 + .25 * np.clip(q, -1, 1)); alt = eg - .33 * (1 - qq ** 2.0)
    R = np.interp(q, [-1.2, -.65, -.25, 1.1], [.225, .205, .134, .128]); kp = kay(R, R - .022, rr) * (f > 0); orta = .5 * (ust + alt); G = kp * (1 - kay(.02, .46, ps - ust)) * kay(-.02, .02, ps - orta) * (1 - np.clip(np.abs(q) / 1.16, 0, 1) ** 3); return np.clip(Y(G, np.where(kp > 0, .006, .002)), 0, 1)
def alanlar(y, konus=True):
    V, F, N = y.V, y.F, y.N; n = len(V); Y = Yayici(V, F); x, yy, z = V.T; K = KP; W, tO, S = omurga_agirlik(V)
    # --- bacak ve kanat üyeliği (ham) sonra yüzeyde yay
    def uye(koksel, yon, esik, bolge): return ((V - koksel) @ birim(yon) > esik) & bolge
    arka = uye(K['ar1_r'], (.30, -.85, -.12), .16, (x > .20) & (z > .85) & (z < 3.2) & (yy < .25)) | ((yy < -.80) & (z > .9)); on = uye(K['on1_r'], (.30, -.86, .30), .10, (x > .34) & (z > -2.3) & (z < -.45) & (yy < .1)) | ((yy < -1.22) & (z < .2)); kan = uye(K['kol_r'], (.95, .14, .28), .10, (yy > .42) & (z > -2.2) & (z < -.6))
    U = genis_yay(V, F, N, np.stack([arka, on, kan], 1).astype(float), lambda v: np.where(v[:, 1] < -1.2, .05, np.where(v[:, 1] > .35, .21, .17))); U = y.yay(U, 6); U = np.clip(U, 0, 1); U = kay(.06, .94, U) * kay(.02, .16, x)[:, None]; tp = U.sum(1); U /= np.maximum(tp, 1)[:, None]; sure('üyelik') if konus else 0
    A = {}
    for a, w in W.items(): A[a] = w * (1 - U.sum(1))
    # --- bacak zincirleri
    akis = tO * (1 - U.sum(1))[:, None]
    for u, on_, k1, k2, k3, w2, w3 in ((U[:, 0], 'ar', 'ar1_r', 'ar2_r', 'ar3_r', .17, .11), (U[:, 1], 'on', 'on1_r', 'on2_r', 'on3_r', .16, .10)):
        o = .5 * (K[f'{on_}p1_r'] + K[f'{on_}p3_r']); b2 = eklem(V, K[k1], (K[k2], K[k3]), w2); b3 = eklem(V, K[k2], (K[k3], o), w3) * b2; Pd = []; Td = []
        for i in range(4):
            r, e = K[f'{on_}p{i + 1}_r'], UC[f'{on_}p{i + 1}_r']; d = birim((e - r) * [1, .35, 1]); q = np.clip(((V - r) @ d) / np.linalg.norm(e - r), -.4, 1); Pd.append(np.linalg.norm(V - (r + (e - r) * q[:, None]), axis=1)); Td.append(kay(-.07, .07, (V - r) @ d))
        Pd, Td = np.array(Pd).T, np.array(Td).T; en = np.argmin(Pd, 1); y0 = K[f'{on_}p1_r'][1]; alt = kay(y0 + .21, y0 + .07, yy); M = np.zeros((n, 4)); M[np.arange(n), en] = (yy < y0 + .22) * 1.; M = Y(M, .018) * Td * alt[:, None]; M = np.clip(M, 0, 1); M /= np.maximum(M.sum(1), 1)[:, None]
        A[k1] = u * (1 - b2); A[k2] = u * (b2 - b3); A[k3] = u * b3 * (1 - M.sum(1))
        for i in range(4): A[f'{on_}p{i + 1}_r'] = u * b3 * M[:, i]
        t1, t2, t3 = birim(K[k2] - K[k1]), birim(K[k3] - K[k2]), birim(o - K[k3]); akis += u[:, None] * (t1 * (1 - b2)[:, None] + t2 * (b2 - b3)[:, None] + t3 * (b3 * (1 - M.sum(1)))[:, None])
        for i in range(4): akis += (u * b3 * M[:, i])[:, None] * birim(UC[f'{on_}p{i + 1}_r'] - K[f'{on_}p{i + 1}_r'])
    A['kol_r'] = U[:, 2]; akis += U[:, 2:3] * birim(K['onkol_r'] - K['kol_r']); sure('zincirler') if konus else 0
    # --- baş: alt çene ve göz kapağı
    bas = z < -5.7; P0 = K['cene']; ci = z < -6.655; yu, ya = kf.Ust.hat(9, z)[:, 1], kf.Alt.hat(4, z)[:, 1]; orta = .5 * (yu + ya)
    alt_mi = _ic_dis(V)[1]; aci = np.degrees(np.arctan2(P0[1] - yy, P0[2] - z)); ham = np.where(ci, alt_mi, ((aci > 6) & (aci < 118 + 26 * (np.hypot(P0[1] - yy, P0[2] - z) < .36)) & (np.hypot(P0[1] - yy, P0[2] - z) > .05)) & (z < -6.15)); ham = (ham & bas).astype(float); C = np.clip(Y(ham, np.where(z < -6.75, .004, np.where(z < -6.2, .055, .09))), 0, 1); C = kay(.03, .97, C); yan_ = np.where(z > -6.60, 1, 1)
    G = kapak(V, Y)
    kf_ = A['kafa'].copy(); bn = A['boyun6'].copy(); A['cene'] = (kf_ + bn) * C; A['kapak_r'] = (kf_ * (1 - C)) * G; A['kafa'] = kf_ * (1 - C) * (1 - G); A['boyun6'] = bn * (1 - C)
    # --- dört etkiye indir
    ad = [a for a in A if A[a].max() > 1e-4]; X = np.stack([A[a] for a in ad], 1); X = np.clip(X, 0, 1); no = np.array([KN[a] for a in ad]); o = np.argpartition(-X, 4, axis=1)[:, :4]; w = np.take_along_axis(X, o, 1); so = np.argsort(-w, 1); o = np.take_along_axis(o, so, 1); w = np.take_along_axis(w, so, 1); w[w < .004] = 0; w /= w.sum(1, keepdims=True); kb = no[o]; kb[w == 0] = 0; sure('ağırlık') if konus else 0
    # --- akış: teğete indir, yay
    akis = np.where(bas[:, None], np.array([0, 0, 1.]) * np.ones((n, 1)), akis); akis -= (akis * N).sum(1, keepdims=True) * N; akis = birim(akis + 1e-9); 
    for _ in range(3): akis = y.yay(akis, 8); akis -= (akis * N).sum(1, keepdims=True) * N; akis = birim(akis)
    akis[y.orta, 0] = 0; akis = birim(akis)
    boy, tip = boyut_tip(y, Y, U, A); sure('boy, tür') if konus else 0
    return dict(kb=kb.astype(np.int32), ka=w.astype(np.float32), akis=akis.astype(np.float32), boyut=boy.astype(np.float32), tip=tip.astype(np.int32))
_icd = None
def _ic_dis(V):
    """baş köşeleri: (ağız içi mi, alt çene mi) - kesit çizgilerinden en yakın hat"""
    global _icd
    if _icd is None:
        z = np.arange(-7.93, -5.98, .006); P, L = [], []
        for T, alt in ((kf.Ust, 0), (kf.Alt, 1)):
            zz = z[(z > T.z[0]) & (z < T.z[-1])]; X, Y = T.dilim(zz); hat = np.r_[np.repeat(np.arange(T.n - 1), T.alt) + np.tile(np.arange(T.alt) / T.alt, T.n - 1), T.n - 1]
            for i, q in enumerate(zz): P.append(np.stack([X[i], Y[i], np.full(X.shape[1], q)], 1)); L.append(np.stack([hat, np.full(X.shape[1], alt)], 1))
        _icd = cKDTree(np.concatenate(P)), np.concatenate(L)
    d, i = _icd[0].query(V, workers=2); h, a = _icd[1][i].T; b = V[:, 2] < -6.30; return b & (d < .05) & np.where(a > 0, h < 3.6, h > 9.3), (a > 0) & (V[:, 2] < -6.0)
def boyut_tip(y, Y, U, A):
    V, N = y.V, y.N; x, yy, z = V.T; n = len(V); a = np.degrees(np.arctan2(x, yy - gv.merkez(z))); I = np.interp
    sirt_ = 1 - kay(28, 52, a); govde = I(z, [-6.2, -5.6, -4.5, -3, -2, 2.5, 4, 7, 9.5, 11.2], [.060, .075, .10, .115, .13, .13, .12, .085, .055, .04]); sr = I(z, [-6.2, -5.6, -4.5, -3, -2, 2.5, 4, 7, 9.5, 11.2], [.070, .095, .13, .165, .20, .20, .155, .10, .062, .045]); b = govde + (sr - govde) * sirt_
    b = b * (1 - .25 * kay(100, 130, a))
    ar, on, kol = U.T; dis_ = kay(-.1, .55, N[:, 0]); t = np.clip((yy + 2.9) / 2.6, 0, 1); bb = I(yy, [-3.1, -2.8, -2.3, -2.0, -1.5, -1.0, -.3], [.055, .060, .060, .072, .10, .135, .150]); bi = I(yy, [-3.1, -2.8, -2.0, -1.0, -.3], [.045, .050, .050, .058, .07]); b = b * (1 - ar) + ar * (bi + (bb - bi) * dis_); bo = I(yy, [-3.1, -2.75, -2.35, -2.0, -1.5, -1.1, -.4], [.052, .058, .060, .088, .108, .10, .125]); b = b * (1 - on) + on * (bi + (bo - bi) * dis_); b = b * (1 - kol) + kol * .06
    # eklemler ve kıvrım yerleri: küçük çakıl
    J = [(KP['ar2_r'] + [0, 0, -.10], .20, .040), (KP['ar2_r'] + [0, .02, .26], .24, .035), (KP['ar3_r'], .15, .036), (KP['on2_r'] + [0, 0, -.12], .19, .036), (KP['on2_r'] + [0, 0, .14], .16, .045), (KP['on3_r'], .14, .036), (np.array([.62, -.62, -.92]), .36, .040), (np.array([.62, -.50, 1.42]), .30, .050), (np.array([.50, -.52, 2.75]), .28, .045), (np.array([.95, .55, -1.15]), .36, .050), (np.array([.95, .62, -1.75]), .32, .055), (np.array([.25, 1.68, -6.10]), .20, .040)]
    for p, r, h in J: w = np.exp(-(np.linalg.norm(V - p, axis=1) / r) ** 3); b = b * (1 - w) + h * w
    # yüz
    bas = kay(-6.02, -6.28, z); yuz = I(z, [-7.9, -7.6, -7.2, -6.9, -6.5, -6.2], [.034, .036, .042, .046, .056, .060]); yuz = yuz * (1 - .15 * kay(2.05, 2.15, yy)); gd = np.linalg.norm(V - kf.GOZ, axis=1); yuz = np.where(gd < .24, np.minimum(yuz, I(gd, [.09, .14, .24], [.022, .030, .060])), np.maximum(yuz, .030)); ag = np.minimum(np.abs(yy - kf.Ust.hat(9, z)[:, 1]), np.abs(yy - kf.Alt.hat(4, z)[:, 1])); yuz = np.where(z < -6.6, np.minimum(yuz, .030 + ag * .22), yuz); b = b * (1 - bas) + yuz * bas
    b = Y(b, .035)
    tip = np.zeros(n, int); ic, _ = _ic_dis(V); u, ke = y.karin_u, y.karin_ke; tip[u < ke] = 1
    # yumuşak kıvrım derisi: koltuk altı, kasık, diz ve dirsek içi, kanat dibi altı, çene arkası
    for p, r in ((np.array([.60, -.66, -.90]), .26), (np.array([.55, -.50, 1.50]), .22), (np.array([.45, -.58, 2.78]), .20), (KP['ar2_r'] + [0, .05, .26], .15), (KP['on2_r'] + [-.02, 0, -.15], .12), (np.array([.90, .42, -1.10]), .24), (np.array([.20, 1.60, -6.08]), .14)): tip[(np.linalg.norm(V - p, axis=1) < r) & (tip == 0)] = 3
    tip[ic] = 2; q, s_, u_, rr = kf._goz_aci(x, yy, z); d = np.degrees(np.arccos(np.clip(q / np.maximum(rr, 1e-6), -1, 1))); tip[(rr < kf.GR + .045) & (d < 78)] = 4; tip[(rr < kf.GR + .012) & (d >= 0) & (rr > kf.GR - .02) & (tip != 4)] = 4; return b, tip
def aynala_alan(d, k):
    """d: sağ yarının alanları, k: aynalanan köşelerin (x>0) maskesi"""
    es = np.arange(len(ISK['kemik']))
    for a, i in KN.items():
        if a.endswith('_r'): es[i] = KN[a[:-2] + '_l']
    c = {q: np.concatenate([v, v[k]]) for q, v in d.items()}; n = len(d['kb']); c['kb'][n:] = es[c['kb'][n:]]; c['akis'][n:, 0] *= -1; return c
