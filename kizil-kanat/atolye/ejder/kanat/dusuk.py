"""Oyun ağı: az üçgenli kol + parmak tüpleri + tek kat zar; köşe konumları yontudan, UV adaları, iskelet ağırlıkları."""
from ortak import *
import yuzey as Y, kol as K, kas, poz as Z, cv2, numba as nb
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
T = None; PAN = None; GOM = 0.
_z = np.load(B + 'yuzey.npz')['H'].astype(np.float64)
def zy(p): return np.array([K.orn(_z, float(a), float(b)) for a, b in np.asarray(p).reshape(-1, 2)])
def ara(x0, x1, t): t = np.clip((np.asarray(t, float) - x0) / (x1 - x0), 0, 1); return t * t * (3 - 2 * t)
# ---------------- satır oranları (parmak boyunca) ----------------
SAT_AB = [.0, .13, .29, .46, .63, .80, .945]; SAT_BC = [.055, .27, .52, .76, .945]; SAT_CU = [.07, .30, .56, .80, 1.]
def satir(p): _, a, b, c, _ = K.PC[p]['d']; return np.array([a + (b - a) * x for x in SAT_AB] + [b] + [b + (c - b) * x for x in SAT_BC] + [c] + [c + (1 - c) * x for x in SAT_CU])
NS = len(SAT_AB) + len(SAT_BC) + len(SAT_CU) + 2
KOLS = np.array([.02, .085, .16, .24, .315, .375, .42, 0, .49, .535, .60, .67, .745, .82, .89, .945, .985]); KOLS[7] = K.KOL_DIR  # kol boyunca sütunlar (dirsek dahil)
def tup_ara(q, t, u, X=None):
    """Tüp ızgarasından (t oranı, u, üst/alt) örneği."""
    X = q['X'] if X is None else X; i = np.interp(t, q['t'], np.arange(len(q['t']))); i0 = int(min(i, len(q['t']) - 2)); f = i - i0; return lambda yan, uu: (1 - f) * np.array([np.interp(uu, q['u'], X[i0, yan * q['m']:(yan + 1) * q['m'], k]) for k in range(3)]).T + f * np.array([np.interp(uu, q['u'], X[i0 + 1, yan * q['m']:(yan + 1) * q['m'], k]) for k in range(3)]).T
class Ag:
    def __init__(s): s.v, s.f, s.uv, s.n, s.tur, s.w, s.par = [], [], [], [], [], [], []  # par: (tüp no, t, u, yan)
    def ekle(s, v, uv, n, tur, w, par): s.v.append(v); s.uv.append(uv); s.n.append(n); s.tur.append(tur); s.w.append(w); s.par.append(par); return len(s.v) - 1
# ---------------- tüp ağırlıkları ----------------
def agirlik_kol(t, X):
    """Kol tüpü: gövde -> pazu -> ön kol -> bilek; dirsek çıkıntısı ön kolla gider."""
    L = K.W_ if hasattr(K, 'W_') else np.linalg.norm(DIRSEK - OMUZ) + np.linalg.norm(BILEK - DIRSEK); s = t * L; sd = K.KOL_DIR * L; bd = birim(birim(DIRSEK - OMUZ) + birim(BILEK - DIRSEK)); x = (X - DIRSEK) @ bd
    g = 1 - ara(-.12, .34, s); d = ara(-.13, .13, x) if abs(s - sd) < .8 else float(s > sd); ol = np.exp(-(np.linalg.norm(X - (DIRSEK - K.Da * .16 + K.Su * .06)) / .15) ** 4); d = max(d, ol * float(abs(s - sd) < .5)); b = ara(L - .26, L - .06, s)
    return {'gogus2': g, 'kol_r': (1 - g) * (1 - d), 'onkol_r': (1 - g) * d * (1 - b), 'bilek_r': (1 - g) * d * b}
def agirlik_parmak(p, t):
    q = K.PC[p]; L = q['L']; _, a, b, c, _ = q['d']; s = t * L; w1 = ara(b * L - .11, b * L + .11, s); w2 = ara(c * L - .09, c * L + .09, s); return {p + 'a_r': 1 - w1, p + 'b_r': w1 * (1 - w2), p + 'c_r': w1 * w2}
GZ = [(3.0, 'kalca'), (2.1, 'bel'), (1.1, 'kok'), (-.0, 'gogus1'), (-.6, 'gogus2')]
def agirlik_govde(z):
    """Böğür çizgisi: omurga kemikleri, eklemlerde yumuşak geçiş. Bölge: kok 0..1.1, bel 1.1..2.1, kalca 2.1.., gogus1 -.6..0 (z<0 gogus1'e kadar kok), gogus2 z<-1.5"""
    e = [(-1.5, 'gogus2', 'gogus1'), (-.6, 'gogus1', 'kok'), (1.1, 'kok', 'bel'), (2.1, 'bel', 'kalca')]; w = {'gogus2': 1.}
    for x, a, b in e: k = ara(x - .35, x + .35, z); w[b] = w[a] * k; w[a] = w[a] * (1 - k)
    return w
UST = {'kol': [-1, -.80, -.55, -.22, .12, .45, .76, 1], 'p': [-1, -.52, .0, .52, 1], 'bp': [-1, -.33, .33, 1]}; ALT = {'kol': [-1, -.58, -.12, .35, .72, 1], 'p': [-1, -.38, .38, 1], 'bp': [-1, -.33, .33, 1]}
def tupler_ekle(A):
    """Kol, parmak, başparmak: üst ve alt ayrı UV adası. Dönüş: ada listesi [(ad, yan, halka indeksleri, t listesi)]"""
    ada = []; kn = {'kol': 0, 'p1': 1, 'p2': 2, 'p3': 3, 'p4': 4, 'bp': 5}
    for ad in ('kol', 'p1', 'p2', 'p3', 'p4', 'bp'):
        q = T[ad]; tt = {'kol': np.concatenate([[-.0195], KOLS[:-1], [.970, .974, 1.0, 1 + (q['t'][-1] - 1) * .55, 1 + (q['t'][-1] - 1) * .88, q['t'][-1]]]), 'bp': np.array([.06, .20, .30, K.BP_KOK - .012, K.BP_KOK + .012, .52, .65, .78, .90, .999])}.get(ad); tt = np.concatenate([[.0125, .034], satir(ad)[1:-1], [.9985, 1 + (q['t'][-1] - 1) * .45, q['t'][-1]]]) if tt is None else tt
        for yan, uu in enumerate((UST, ALT)):
            uu = np.array(uu['kol' if ad == 'kol' else 'bp' if ad == 'bp' else 'p'], float); H = []
            for t in tt:
                X = tup_ara(q, t, uu)(yan, uu); N = birim(tup_ara(q, t, uu, q['NN'])(yan, uu)); X[0] -= N[0] * GOM * (np.interp(t, q['t'], q['F0']) > .5); X[-1] -= N[-1] * GOM * (np.interp(t, q['t'], q['F1']) > .5); h = []  # etek ucu zarın biraz altına batar: derinlik titremesi olmasın
               
                for j, u in enumerate(uu): w = agirlik_kol(t, X[j]) if ad == 'kol' else agirlik_parmak(ad, t) if ad != 'bp' else {'basparmak_r': 1.}; h.append(A.ekle(X[j], (0, 0), N[j], 0, w, (kn[ad], t, u, yan)))
                H.append(h)
            for a, b in zip(H[:-1], H[1:]):
                for j in range(len(uu) - 1): f = [(a[j], b[j], a[j + 1]), (a[j + 1], b[j], b[j + 1])]; A.f += f if yan == 0 else [x[::-1] for x in f]
            ada.append((ad, yan, H, tt))
    return ada
# ---------------- zar ağı ----------------
def polar(c, W): r = np.hypot(c[:, 0] - W[0], c[:, 1] - W[1]); return r, np.arctan2(c[:, 1] - W[1], c[:, 0] - W[0])
def sade(Q, tol, uz=.42):
    """Douglas-Peucker; çentikleri korur."""
    k = np.zeros(len(Q), bool); k[0] = k[-1] = True; y = [(0, len(Q) - 1)]
    while y:
        a, b = y.pop()
        if b - a < 2: continue
        d = Q[b] - Q[a]; l = np.linalg.norm(d); e = np.abs((Q[a + 1:b, 0] - Q[a, 0]) * d[1] - (Q[a + 1:b, 1] - Q[a, 1]) * d[0]) / max(l, 1e-9); i = int(np.argmax(e)) + a + 1
        if e.max() > tol or l > uz: i = i if e.max() > tol else (a + b) // 2; k[i] = True; y += [(a, i), (i, b)]
    return np.nonzero(k)[0]
def dik(a, b, V, F, ters):
    """İki köşe şeridi arasını üçgenler (kısa köşegen)."""
    i = j = 0
    while i < len(a) - 1 or j < len(b) - 1:
        if j == len(b) - 1 or (i < len(a) - 1 and np.linalg.norm(V[a[i + 1]] - V[b[j]]) < np.linalg.norm(V[a[i]] - V[b[j + 1]])): t = (a[i], b[j], a[i + 1]); i += 1
        else: t = (a[i], b[j], b[j + 1]); j += 1
        if len(set(t)) == 3: F.append(t[::-1] if ters else t)
def zar_ekle(A, NC=(8, 8, 8), TOL=.0065):
    W = np.array([5.63, -1.99]); V = {}; F0 = len(A.f); H = {}
    kon = []; sert = []  # konum (x,z), sabit ağırlık (yoksa None)
    def yeni(p, w=None, y=None): kon.append((float(p[0]), float(p[1]), np.nan if y is None else float(y))); sert.append(w); return len(kon) - 1
    F = []; eks = {}; pn = {}  # pn: köşe -> panel (0 ön, 1 iç, 2..4 parmak arası)
    for p in ('p1', 'p2', 'p3', 'p4'): c = PARMAK[p][0]; u = np.linspace(0, 1, len(c)); s = satir(p); eks[p] = [yeni([np.interp(t, u, c[:, 0]), np.interp(t, u, c[:, 2])], agirlik_parmak(p, t)) for t in s]
    def mercek(p, t, yan):  # tüpün deri ucu
        q = T[p]; w = np.interp(t, q['t'], q['W1' if yan > 0 else 'W0']); c = PARMAK[p][0]; x = np.linspace(0, 1, len(c)); o = np.array([np.interp(t, x, c[:, 0]), np.interp(t, x, c[:, 2])]); S = np.array([np.interp(t, q['t'], q['S'][:, 0]), np.interp(t, q['t'], q['S'][:, 2])]); return o + S * w * yan
    for (a, b), nc in zip((('p1', 'p2'), ('p2', 'p3'), ('p3', 'p4')), NC):
        re, fe = polar(ARKA_DUZ[a + b], W); o = np.argsort(fe); re, fe = re[o], fe[o]; rn, fn = polar(ARKA[a + b], W); sa, sb = satir(a), satir(b); R = []
        fh = np.linspace(fe[0], fe[-1], 240); cen = np.interp(fh, fe, re) - np.array([rn[np.abs(fn - x) < .045].min() for x in fh]); hed = np.interp(fh, fe, re) - gaussian_filter1d(np.maximum(cen + .10, .20), 9, mode='nearest')  # son ızgara satırı: çentiklerin içinde
        rA = np.array([np.hypot(*(np.array(kon[i][:2]) - W)) for i in eks[a]]); rB = np.array([np.hypot(*(np.array(kon[i][:2]) - W)) for i in eks[b]])
        for k in range(NS - 1):
            pa, pb = np.array(kon[eks[a][k]][:2]), np.array(kon[eks[b][k]][:2]); la, lb = mercek(a, sa[k], 1), mercek(b, sb[k], -1); (r0, r1), (f0, f1) = polar(np.array([pa, pb]), W); gen = max(np.linalg.norm(pa - pb), 1e-3)
            ta, tb = min(np.linalg.norm(la - pa) / gen, .30), min(np.linalg.norm(lb - pb) / gen, .30); h = [eks[a][k]]; kp = (k / (NS - 2)) ** .90
            tl = np.concatenate([[ta], ta + (1 - ta - tb) * np.arange(1, nc + 1) / (nc + 1), [1 - tb]])
            for j, t in enumerate(tl):
                f = f0 + (f1 - f0) * t; ic = 0 < j < len(tl) - 1; e = ara(0, .24, min(t, 1 - t)); fo = fe[0] + (fe[-1] - fe[0]) * (t if fe[0] == min(f0, fe[0]) or f0 < f1 else 1 - t); r_i = rA[0] * (1 - t) + rB[0] * t; r_i = r_i + (np.interp(f, fh, hed) - r_i) * kp; r = (r0 * (1 - t) + r1 * t) * (1 - e) + r_i * e; r = min(r, np.interp(f, fh, hed)) if ic else r
                q = W + r * np.array([np.cos(f), np.sin(f)])
                if j == 0 and ta < .30: q = la; h.append(yeni(q, agirlik_parmak(a, sa[k])))
                elif j == len(tl) - 1 and tb < .30: q = lb; h.append(yeni(q, agirlik_parmak(b, sb[k])))
                else: h.append(yeni(q))
            h.append(eks[b][k]); R.append(h)
        for x, y in zip(R[:-1], R[1:]):
            for j in range(len(x) - 1): F += [(x[j], y[j], x[j + 1]), (x[j + 1], y[j], y[j + 1])]
        Q = ARKA[a + b]; i = sade(Q, TOL); ke = [eks[a][-1]] + [yeni(Q[x]) for x in i[1:-1]] + [eks[b][-1]]; dik(R[-1], ke, np.array([k[:2] for k in kon]), F, False); H[a + b] = (R, ke)
    # iç zar: satırlar kola paralel, sütunlar bileğe doğru
    kx = np.linspace(0, 1, len(Y.ZKOL)); kole = [yeni([np.interp(t, kx, Y.ZKOL[:, 0]), np.interp(t, kx, Y.ZKOL[:, 2])], agirlik_kol(t, np.array([np.interp(t, kx, K.KOL_E[:, i]) for i in range(3)]))) for t in KOLS]
    def kmer(t, yan): q = T['kol']; w = np.interp(t, q['t'], q['W1' if yan > 0 else 'W0']); o = np.array([np.interp(t, q['t'], q['C'][:, 0]), np.interp(t, q['t'], q['C'][:, 2])]); S = np.array([np.interp(t, q['t'], q['S'][:, 0]), np.interp(t, q['t'], q['S'][:, 2])]); return o + S * w * yan
    s4 = satir('p4'); nr = NS - 1; Rk = [kole[:]]; ny = len(KOLS); yo = np.linspace(0, 1, 1200); Bk = ARKA_DUZ['p4g'][::-1]; bl = np.linspace(0, 1, len(Bk)); X4 = xz(PARMAK['p4'][0]); x4 = np.linspace(0, 1, len(X4))
    LM = [yeni(kmer(t, 1), agirlik_kol(t, np.array([*(lambda c: (c[0], 0, c[1]))(kmer(t, 1))]) + np.array([0, DIRSEK[1], 0]))) for t in KOLS]; Rk.append(LM)
    ALN = np.array(kon[LM[0]][:2]); sut = (KOLS - KOLS[0]) / (KOLS[-1] - KOLS[0]); satirlar = np.array([.10, .20, .31, .42, .53, .635, .735, .825, .90])
    zy0, zy1 = -1.02, UC['zar_govde_r'][2]
    def yanp(s): z = zy0 + (zy1 - zy0) * s; return np.array([np.interp(z, YAN[:, 2], YAN[:, 0]), z])
    def p4p(s): i = ara4(s); return np.array([np.interp(i, x4, X4[:, 0]), np.interp(i, x4, X4[:, 1])])
    # iç zarın sağ kenarı 4. parmağın satırlarını kullanır: satır sayısı eşit
    sr = np.array([(s4[k] - s4[0]) / (1 - s4[0]) for k in range(1, nr)]); G = []
    Bn = ARKA['p4g'][::-1]; bn = np.linspace(0, 1, len(Bn)); Tn = birim(np.gradient(Bk, axis=0)); In = np.stack([Tn[:, 1], -Tn[:, 0]], 1); In *= np.sign(((np.array([3., -.8]) - Bk[len(Bk) // 2]) * In[len(Bk) // 2]).sum()); de = ((np.stack([np.interp(bl, bn, Bn[:, i]) for i in (0, 1)], 1) - Bk) * In).sum(1); m_ = 22; de = np.array([de[max(i - m_, 0):i + m_].max() for i in range(len(de))]); Bh = Bk + In * gaussian_filter1d(np.maximum(de + .10, .21), 10, mode='nearest')[:, None]
    for k in range(1, nr):
        s0_ = sr[k - 1]; su = (k - .25) / (nr - 1.25); h = []; pr = np.array(kon[eks['p4'][k]][:2]); lm = mercek('p4', s4[k], 1); pl = yanp(su * .93)
        for j in range(ny):
            tau = j / (ny - 1); g = ara(.70, 1., tau); s = su * (1 - g) + s0_ * g; t = sut[j] * (1 - s) + tau * s; at = np.array(kon[LM[j]][:2]); tb_ = tau * .985; bt = np.array([np.interp(tb_, bl, Bh[:, 0]), np.interp(tb_, bl, Bh[:, 1])]); c00, c01, c10, c11 = np.array(kon[LM[0]][:2]), np.array(kon[LM[-1]][:2]), yanp(.93), mercek('p4', s4[nr - 1], 1)
            p = (1 - t) * yanp(s * .93) + t * lm + (1 - s) * at + s * bt - ((1 - s) * (1 - t) * c00 + (1 - s) * t * c01 + s * (1 - t) * c10 + s * t * c11); h.append(p)
        G.append(h)
    for k, h in enumerate(G):
        z = yanp((k + .75) / (nr - 1.25) * .93); row = [yeni(z, agirlik_govde(z[1]))] + [yeni(p) for p in h[1:-1]] + [yeni(mercek('p4', s4[k + 1], 1), agirlik_parmak('p4', s4[k + 1])), eks['p4'][k + 1]]; Rk.append(row)
    for x, y in zip(Rk[1:-1], Rk[2:]):
        n = min(len(x), len(y))
        for j in range(n - 1): F += [(y[j], x[j], y[j + 1]), (x[j], x[j + 1], y[j + 1])]
        if len(y) > len(x): F += [(y[n - 1], x[n - 1], y[n])]
    for j in range(ny - 1): F += [(LM[j], kole[j], LM[j + 1]), (kole[j], kole[j + 1], LM[j + 1])]
    F += [(LM[-1], eks['p4'][0], Rk[2][-1]), (LM[-1], kole[-1], eks['p4'][0])]
    Q = ARKA['p4g'][::-1]; i = sade(Q, TOL); ke = [yeni(Q[0], agirlik_govde(Q[0][1]))] + [yeni(Q[x]) for x in i[1:-1]] + [eks['p4'][-1]]; dik(ke, Rk[-1], np.array([k[:2] for k in kon]), F, False); H['p4g'] = (Rk, ke)
    # ön zar
    LO = [yeni(kmer(t, -1), agirlik_kol(t, np.array([kmer(t, -1)[0], DIRSEK[1], kmer(t, -1)[1]]))) for t in KOLS]; ox = np.linspace(0, 1, len(ON)); O = []
    for s in (0, .22, .48, .75):
        h = []
        for j, t in enumerate(sut): on = np.array([np.interp(t, ox, ON[:, 0]), np.interp(t, ox, ON[:, 1])]); lo = np.array(kon[LO[j]][:2]); h.append(yeni(on + (lo - on) * s, {'gogus2': 1.} if j == 0 else ({'bilek_r': .35, 'onkol_r': .65} if j == ny - 1 else None)))
        O.append(h)
    O += [LO, kole]
    for x, y in zip(O[:-1], O[1:]):
        for j in range(ny - 1): F += [(x[j], x[j + 1], y[j]), (x[j + 1], y[j + 1], y[j])]
    H['on'] = (O, O[0]); q = np.array(kon); ob = np.unique([i for t in F for i in t]); yer = -np.ones(len(q), int); yer[ob] = np.arange(len(ob)); global PAN; pn = np.full(len(q), 4); say = {'on': 0, 'p4g': 1, 'p3p4': 2, 'p2p3': 3, 'p1p2': 4}
    for a in ('p1p2', 'p2p3', 'p3p4', 'p4g', 'on'):
        for i in np.concatenate([np.concatenate([np.array(h) for h in H[a][0]]), np.array(H[a][1])]): pn[i] = say[a]
    PAN = pn[ob]; return q[ob], [sert[i] for i in ob], yer[np.array(F)], H
if __name__ == '__main__':
    import pickle, os, time
    nb.set_num_threads(3); T = K.yuzeyler(1.); A = Ag(); ada = tupler_ekle(A); print('tüp üçgen', len(A.f), 'köşe', len(A.v)); q, sert, F, H = zar_ekle(A); print('zar üçgen', len(F), 'köşe', len(q), 'sert', sum(x is not None for x in sert))
    s = 150; im = np.full((int(7.4 * s), int(12.9 * s), 3), 255, np.uint8); g = lambda p: np.round((np.asarray(p)[:2] - [.3, -2.5]) * s * 16).astype(int)
    alan = []
    for f in F: t = q[f][:, :2]; alan.append((t[1, 0] - t[0, 0]) * (t[2, 1] - t[0, 1]) - (t[1, 1] - t[0, 1]) * (t[2, 0] - t[0, 0])); cv2.polylines(im, [np.array([g(x) for x in t])], True, (160, 60, 0) if alan[-1] > 0 else (0, 0, 255), 1, cv2.LINE_AA, 4)
    for i in range(len(q)):
        if sert[i] is not None: cv2.circle(im, tuple((g(q[i]) // 16).astype(int)), 3, (0, 140, 0), -1)
    cv2.imwrite(B + 'd_ag.png', im); alan = np.array(alan); print('ters', (alan <= 0).sum(), 'dejenere', (np.abs(alan) < 1e-5).sum())
