"""Yontu aletleri: eğri, kesit kafesi, kas demeti hacimleri, yüzey çıkarma, ağ işleri, fırçalar.
Eksenler oyununki: ileri -Z, sağ +X, yukarı +Y. Bütün işler sağ yarıda (x>=0) yapılır, sonda aynalanır."""
import numpy as np, numba as nb, time, json, os
from scipy.interpolate import Akima1DInterpolator, PchipInterpolator, CubicSpline
from scipy.spatial import cKDTree
from cekirdek import *
from cekirdek2 import belirsiz
nb.set_num_threads(3)
KOK = os.environ.get('EJ_K') or os.path.dirname(os.path.abspath(__file__))
ISK = json.load(open('/home/user/Denizproje/kizil-kanat/atolye/ejder/iskelet.json'))
KP = {b['ad']: np.array(b['p'], float) for b in ISK['kemik']}
KN = {b['ad']: i for i, b in enumerate(ISK['kemik'])}
UC = {k: np.array(v, float) for k, v in ISK['uc'].items()}
_t0 = time.time()
def sure(*a): print(f'[{time.time() - _t0:6.1f}]', *a, flush=True)
def birim(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def kay(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)  # yumuşak basamak

# ---------- eğriler ----------
def ara(x, y, q, tur='ak'):
    x = np.asarray(x, float); y = np.asarray(y, float); q = np.clip(q, x[0], x[-1])
    if len(x) < 3: return np.interp(q, x, y) if y.ndim == 1 else np.stack([np.interp(q, x, y[:, i]) for i in range(y.shape[1])], 1)
    return (Akima1DInterpolator(x, y, axis=0, method='makima') if tur == 'ak' else PchipInterpolator(x, y, axis=0))(q)
def egri(P, n=40, t_ver=False):
    """Noktalardan geçen eğri, eşit aralıklı n örnek; t_ver: denetim noktalarının yay oranı"""
    P = np.asarray(P, float)
    if len(P) == 2: E = P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]; return (E, np.array([0., 1.])) if t_ver else E
    u = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-6) ** .5)]
    q = np.unique(np.r_[np.linspace(0, u[-1], n * 8), u]); c = CubicSpline(u, P, bc_type='natural')(q)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]; E = np.stack([np.interp(np.linspace(0, s[-1], n), s, c[:, k]) for k in range(P.shape[1])], 1)
    return (E, np.interp(u, q, s) / s[-1]) if t_ver else E
def dizi(v, t, q):  # tek sayı ya da liste: eğri boyunca değer
    if np.isscalar(v): return np.full(len(q), float(v))
    v = np.asarray(v, float); tt = t if len(v) == len(t) else np.linspace(0, 1, len(v)); return ara(tt, v, q, 'pc')

# ---------- hacim çekirdekleri (D[z,y,x]) ----------

class Izgara:  # örnek ızgarası: D[k,j,i] -> (x0+i*h, y0+j*h, z0+k*h)
    def __init__(s, x0, y0, z0, h, nx, ny, nz, M=None): s.x0, s.y0, s.z0, s.h, s.nx, s.ny, s.nz = x0, y0, z0, h, nx, ny, nz; s.M = np.ones(((nz + 3) >> 2, (ny + 3) >> 2, (nx + 3) >> 2), bool) if M is None else M
    def kutu(s, a, b):
        i0 = max(0, int(np.floor((a[0] - s.x0) / s.h))); i1 = min(s.nx, int(np.ceil((b[0] - s.x0) / s.h)) + 1); j0 = max(0, int(np.floor((a[1] - s.y0) / s.h))); j1 = min(s.ny, int(np.ceil((b[1] - s.y0) / s.h)) + 1)
        k0 = max(0, int(np.floor((a[2] - s.z0) / s.h))); k1 = min(s.nz, int(np.ceil((b[2] - s.z0) / s.h)) + 1); return i0, i1, j0, j1, k0, k1

class Hacim:
    """Kesit kafesi (taban) + kas/kemik demetleri; istenen ızgarada değerlendirilir"""
    def __init__(s): s.p = []; s.taban = None
    def kas(s, P, g, k, n=(1, 0, 0), kar=.04, oyuk=0., isl=1, m=48, ust=2., ad='', buk=0., kapak=1.):
        """P: merkez çizgisi, g: yarım genişlik, k: yarım kalınlık (sayı/liste), n: dışa bakan yön (tek ya da nokta başına), buk: enine bükülme (1/2R)"""
        C, t = egri(P, m, True); q = np.linspace(0, 1, m); T = birim(np.gradient(C, axis=0)); n = np.asarray(n, float)
        NN = np.repeat(n[None], m, 0) if n.ndim == 1 else birim(np.stack([np.interp(q, t if len(n) == len(t) else np.linspace(0, 1, len(n)), n[:, a]) for a in range(3)], 1))
        NN = birim(NN - (NN * T).sum(1, keepdims=True) * T); W = np.cross(T, NN); G = np.maximum(dizi(g, t, q), .003); K = np.maximum(dizi(k, t, q), .003)
        s.p.append(('kas', C, W, NN, G, K, kar, oyuk, isl, float(ust), ad, dizi(buk, t, q), float(kapak))); return s
    def boru(s, P, R, u=(0, 0, -1), kar=.05, oyuk=0., isl=1, m=56, na=64, ad=''):
        """P: eksen, R: istasyon başına açısal yarıçaplar (0 = u yönü, sonra T x u yönüne doğru döner)"""
        C, t = egri(P, m, True); q = np.linspace(0, 1, m); T = birim(np.gradient(C, axis=0)); u = np.asarray(u, float); UU = np.repeat(u[None], m, 0) if u.ndim == 1 else np.stack([np.interp(q, t, u[:, a]) for a in range(3)], 1)
        UU = birim(UU - (UU * T).sum(1, keepdims=True) * T); VV = np.cross(T, UU); R = np.asarray(R, float); n = R.shape[1]; aa = np.arange(n + 1) / n
        RR = CubicSpline(aa, np.concatenate([R, R[:, :1]], 1), axis=1, bc_type='periodic')(np.arange(na) / na); RR = ara(t if len(RR) == len(t) else np.linspace(0, 1, len(RR)), RR, q, 'ak')
        s.p.append(('boru', C, UU, VV, np.maximum(RR, .004), None, kar, oyuk, isl, 2., ad)); return s
    def ozel(s, f, a, b, kar=.01, isl=1, ad=''):  # f(X,Y,Z) -> uzaklık; a,b: kutu
        s.p.append(('ozel', np.asarray(a, float), np.asarray(b, float), f, None, None, kar, 0, isl, 2., ad)); return s
    def sinir(s, p):
        if p[0] == 'ozel': return p[1], p[2]
        r = float(max(p[4].max(), 0 if p[5] is None else p[5].max())) + p[6] + .05; return p[1].min(0) - r, p[1].max(0) + r
    def uygula(s, D, iz, bas=0, son=None):
        for p in s.p[bas:son]:
            a, b = s.sinir(p)
            for ay in (1., -1.):
                aa, bb = (a, b) if ay > 0 else (np.array([-b[0], a[1], a[2]]), np.array([-a[0], b[1], b[2]]))
                if ay < 0 and bb[0] < 0: continue
                aa = aa.copy(); aa[0] = min(aa[0], iz.x0) if aa[0] < iz.h else aa[0]; i0, i1, j0, j1, k0, k1 = iz.kutu(aa, bb)
                if i0 >= i1 or j0 >= j1 or k0 >= k1: continue
                if p[0] == 'ozel':
                    X = np.abs(iz.x0 + np.arange(i0, i1) * iz.h)[None, None] * ay; Y = (iz.y0 + np.arange(j0, j1) * iz.h)[None, :, None]; Z = (iz.z0 + np.arange(k0, k1) * iz.h)[:, None, None]; d = p[3](*np.broadcast_arrays(X, Y, Z)); q = D[k0:k1, j0:j1, i0:i1]; g = 1 if p[8] > 0 else -1; e = q * g; m = np.minimum(e, d); w = np.maximum(p[6] - np.abs(e - d), 0); D[k0:k1, j0:j1, i0:i1] = g * (m - w * w * .25 / max(p[6], 1e-9))
                elif p[0] == 'kas': _kas(D, iz.x0, iz.y0, iz.z0, iz.h, p[1], p[2], p[3], p[4], p[5], p[11], p[6], p[7], p[8], ay, i0, i1, j0, j1, k0, k1, p[9], iz.M, p[12])
                else: _boru(D, iz.x0, iz.y0, iz.z0, iz.h, p[1], p[2], p[3], p[4], p[6], p[7], p[8], ay, i0, i1, j0, j1, k0, k1, iz.M)
        return D
    def alan(s, iz):
        D = s.taban(iz) if s.taban else np.full((iz.nz, iz.ny, iz.nx), 1., np.float32); return s.uygula(D, iz)

def _dilim_z(E, iz, ic, PX, PY, FC):  # dilimlerin bir bölümü: maske z'de kaydırılır
    if iz.M.all(): _dilim(E, iz.x0, iz.y0, iz.h, PX, PY, FC, np.ones(((len(ic) + 3) >> 2, iz.M.shape[1], iz.M.shape[2]), bool)); return
    for k in range(ic[0] >> 2, (ic[-1] >> 2) + 1):
        q = np.where((ic >> 2) == k)[0]
        if len(q) and iz.M[k].any(): T = E[q[0]:q[-1] + 1]; _dilim(T, iz.x0, iz.y0, iz.h, PX[q], PY[q], FC[q], np.repeat(iz.M[k:k + 1], 1, 0))
class Kesit:
    """Çizilmiş hatlarla loft: her istasyonda aynı sayıda (x,y) noktası; hatlar z boyunca yumuşak ilerler. sert: nokta başına 0 yumuşak .. 1 köşe"""
    def __init__(s, ist, sert=None, alt=7):
        s.z = np.array([i[0] for i in ist], float); s.P = np.array([i[1] for i in ist], float); s.n = s.P.shape[1]; s.sert = np.zeros(s.n) if sert is None else np.asarray(sert, float); s.alt = alt
    def hat(s, i, z): return ara(s.z, s.P[:, i], z)  # i. boy çizgisi
    def dilim(s, z):
        z = np.atleast_1d(z); P = ara(s.z, s.P, z); P[:, 0, 0] = 0; P[:, -1, 0] = 0; m = np.array([-1., 1]); E = np.concatenate([P[:, 1:2] * m, P, P[:, -2:-1] * m], 1); d = np.maximum(np.linalg.norm(np.diff(E, axis=1), axis=2), 1e-5) ** .5
        d0, d1 = d[:, :-1, None], d[:, 1:, None]; T = (E[:, 1:-1] - E[:, :-2]) / d0 - (E[:, 2:] - E[:, :-2]) / (d0 + d1) + (E[:, 2:] - E[:, 1:-1]) / d1; T = T * (1 - s.sert)[None, :, None]; dd = d[:, 1:-1, None]; A, B, Ta, Tb = P[:, :-1], P[:, 1:], T[:, :-1] * dd, T[:, 1:] * dd
        t = np.linspace(0, 1, s.alt + 1)[:-1][None, None, :, None]; a, b, c, e = 2 * t**3 - 3 * t**2 + 1, t**3 - 2 * t**2 + t, -2 * t**3 + 3 * t**2, t**3 - t**2; C = a * A[:, :, None] + b * Ta[:, :, None] + c * B[:, :, None] + e * Tb[:, :, None]; C = np.concatenate([C.reshape(len(z), -1, 2), P[:, -1:]], 1); return C[..., 0], C[..., 1]
    def alan(s, iz):
        z = iz.z0 + np.arange(iz.nz) * iz.h; D = np.full((iz.nz, iz.ny, iz.nx), 1., np.float32); ic = np.where((z >= s.z[0]) & (z <= s.z[-1]))[0]
        if not len(ic): return D
        q = z[ic]; PX, PY = s.dilim(q); e = .004; X2, Y2 = s.dilim(np.minimum(q + e, s.z[-1])); X1, Y1 = s.dilim(np.maximum(q - e, s.z[0])); vx, vy = (X2 - X1) / (2 * e), (Y2 - Y1) / (2 * e); tx, ty = np.gradient(PX, axis=1), np.gradient(PY, axis=1); FC = 1 / np.sqrt(1 + ((vx * ty - vy * tx) / (np.hypot(tx, ty) + 1e-9)) ** 2)
        E = np.full((len(ic), iz.ny, iz.nx), 1., np.float32); _dilim_z(E, iz, ic, PX, PY, FC); D[ic] = E; return D

# ---------- yüzey çıkarma (yüzey ağı: her hücrede bir köşe) ----------
def ucgenle(V, Q):  # dörtgenleri kısa köşegenden böl
    d1 = ((V[Q[:, 0]] - V[Q[:, 2]]) ** 2).sum(1); d2 = ((V[Q[:, 1]] - V[Q[:, 3]]) ** 2).sum(1); a = d1 <= d2
    F1 = np.where(a[:, None], Q[:, [0, 1, 2]], Q[:, [0, 1, 3]]); F2 = np.where(a[:, None], Q[:, [0, 2, 3]], Q[:, [1, 2, 3]]); return np.concatenate([F1, F2])
def seyrek(hc, iz, es=1.55):
    """önce 4 kat kaba ızgara, sonra yalnız yüzeye yakın bloklarda ince değerlendirme"""
    h = iz.h; ka = Izgara(iz.x0, iz.y0, iz.z0, 4 * h, ((iz.nx + 3) >> 2) + 1, ((iz.ny + 3) >> 2) + 1, ((iz.nz + 3) >> 2) + 1); X = iz.x0; K = hc.alan(ka); A = np.abs(K); m = np.full(tuple(q - 1 for q in K.shape), 9., np.float32); s0 = np.zeros(m.shape, np.int8)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): t = tuple(slice(o, o + n) for o, n in zip((a, b, c), m.shape)); m = np.minimum(m, A[t]); s0 += (K[t] < 0)
    M = (m < 4 * h * es) | ((s0 > 0) & (s0 < 8)); iz.M = M; D = hc.alan(iz); I = np.where(K[:-1, :-1, :-1] < 0, -1., 1.).astype(np.float32); B = np.repeat(np.repeat(np.repeat(~M, 4, 0), 4, 1), 4, 2)[:iz.nz, :iz.ny, :iz.nx]; IB = np.repeat(np.repeat(np.repeat(I, 4, 0), 4, 1), 4, 2)[:iz.nz, :iz.ny, :iz.nx]; D[B] = IB[B]; return D
def yuzey(hc, h, pencere, ekle=None):
    """pencere: [(zmin, zmax, xmax, ymin, ymax)] ardışık; ortak küresel ızgara, x=0 tam sınırda"""
    Y0, Z0 = -4., -9.; VV, FF, AA = [], [], []; K1o = None; n0 = 0
    for w, (za, zb, xm, ya, yb) in enumerate(pencere):
        Ka = int(round((za - Z0) / h)) if K1o is None else K1o - 1; Kb = int(round((zb - Z0) / h)); Ja = int(round((ya - Y0) / h)); Jb = int(round((yb - Y0) / h)); nx = int(round(xm / h)) + 2
        iz = Izgara(-h / 2, Y0 + Ja * h, Z0 + Ka * h, h, nx, Jb - Ja + 1, Kb - Ka + 1); D = seyrek(hc, iz)
        if ekle: D = ekle(D, iz)
        for _ in range(8):
            if not belirsiz(D): break
        D[:, :, 0] = D[:, :, 1]
        no = np.empty(D.shape, np.int32); n = _ag1(D, no); P, A, Q = _ag2(D, no, n, 0 if K1o is None else 1)
        P = P * h + np.array([iz.x0, iz.y0, iz.z0]); P[A[:, 0] == 0, 0] = 0; A += np.array([0, Ja, Ka]); AA.append((A[:, 2] * 100000 + A[:, 1]) * 100000 + A[:, 0]); VV.append(P); FF.append(Q + n0); n0 += len(P); K1o = Kb
    V = np.concatenate(VV); Q = np.concatenate(FF); A = np.concatenate(AA); _, ilk, ters = np.unique(A, return_index=True, return_inverse=True); V = V[ilk]; Q = ters[Q]
    F = ucgenle(V, Q); return sadelestir(V, F)
def sadelestir(V, F, *ek):  # kullanılmayan köşeleri at
    F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; k = np.zeros(len(V), bool); k[F.ravel()] = True; y = np.cumsum(k) - 1
    return (V[k], y[F]) + tuple(e[k] for e in ek)
def en_buyuk(V, F):  # yalnız en büyük bağlı parça
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(V); g = coo_matrix((np.ones(len(F) * 2, np.int8), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), (n, n)); c, e = connected_components(g, False)
    if c == 1: return V, F
    b = np.argmax(np.bincount(e)); return sadelestir(V, F[e[F[:, 0]] == b])

# ---------- ağ işleri ----------
def normal(V, F, orta=None):
    N = _norm(V, F)
    if orta is not None: N[orta, 0] = 0
    return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-20)
def kenarlar(F):  # tekil kenarlar
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1).astype(np.int64); n = int(F.max()) + 1; k, i, s = np.unique(E[:, 0] * n + E[:, 1], return_inverse=True, return_counts=True); return np.stack([k // n, k % n], 1), i.reshape(3, -1).T, s
def komsu(F, n, orta=None):
    E, _, _ = kenarlar(F); a = np.r_[E[:, 0], E[:, 1]]; b = np.r_[E[:, 1], E[:, 0]]; o = np.argsort(a, kind='stable'); a = a[o]; b = b[o]; bas = np.zeros(n + 1, np.int64); np.add.at(bas, a + 1, 1); bas = np.cumsum(bas)
    w = np.ones(len(b), np.float32)
    if orta is not None: w[orta[a] & ~orta[b]] = 2
    return bas, b.astype(np.int64), w
def incelt(V, F, hedef, tur=1, ek=()):
    """hedef: köşe başına istenen kenar boyu; uzun kenarlar ortadan bölünür (çatlaksız)"""
    ek = list(ek)
    for _ in range(tur):
        E, fe, _s = kenarlar(F); L = np.linalg.norm(V[E[:, 0]] - V[E[:, 1]], axis=1); b = L > 1.38 * .5 * (hedef[E[:, 0]] + hedef[E[:, 1]])
        if not b.any(): break
        yeni = np.full(len(E), -1, np.int64); yeni[b] = len(V) + np.arange(b.sum()); m = E[b]; V = np.concatenate([V, .5 * (V[m[:, 0]] + V[m[:, 1]])]); hedef = np.concatenate([hedef, .5 * (hedef[m[:, 0]] + hedef[m[:, 1]])]); ek = [np.concatenate([e, .5 * (e[m[:, 0]] + e[m[:, 1]])]) for e in ek]
        M = yeni[fe]; c = (M >= 0).sum(1); G = [F[c == 0]]
        i = c == 3; f, q = F[i], M[i]; G += [np.stack([f[:, 0], q[:, 0], q[:, 2]], 1), np.stack([q[:, 0], f[:, 1], q[:, 1]], 1), np.stack([q[:, 2], q[:, 1], f[:, 2]], 1), q]
        for r in range(3):  # tek kenar bölünmüş
            i = (c == 1) & (M[:, r] >= 0); f, q = np.roll(F[i], -r, 1), M[i][:, r]; G += [np.stack([f[:, 0], q, f[:, 2]], 1), np.stack([q, f[:, 1], f[:, 2]], 1)]
        for r in range(3):  # iki kenar bölünmüş: r ve r+1
            i = (c == 2) & (M[:, (r + 2) % 3] < 0); f, q = np.roll(F[i], -r, 1), np.roll(M[i], -r, 1); a, b1, c1, p, s = f[:, 0], f[:, 1], f[:, 2], q[:, 0], q[:, 1]; G.append(np.stack([p, b1, s], 1))
            k = np.linalg.norm(V[a] - V[s], axis=1) < np.linalg.norm(V[c1] - V[p], axis=1); G += [np.where(k[:, None], np.stack([a, p, s], 1), np.stack([a, p, c1], 1)), np.where(k[:, None], np.stack([a, s, c1], 1), np.stack([p, s, c1], 1))]
        F = np.concatenate(G)
    return (V, F, hedef) + tuple(ek)
def aynala(V, F, *ek):  # yarımı bütün yap; ek dizileri (N,...) kopyalanır
    o = V[:, 0] == 0; n = len(V); y = np.arange(n); d = ~o; y[d] = n + np.arange(d.sum()); V2 = V[d] * np.array([-1., 1, 1]); FF = np.concatenate([F, y[F][:, ::-1]])
    return (np.concatenate([V, V2]), FF, d) + tuple(np.concatenate([e, e[d]]) for e in ek)
def kes(V, F, z, yon, *ek):
    """z düzleminde kırp; yon=+1: z'den büyük taraf kalır"""
    s = (V[:, 2] - z) * yon; s = np.where(np.abs(s) < 1e-6, 1e-6, s); ic = s > 0; say = ic[F].sum(1); G = [F[say == 3]]; VV = [V]; EE = [[e] for e in ek]; n = len(V); D = {}
    f = F[(say == 1) | (say == 2)]; E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); E = E[ic[E[:, 0]] != ic[E[:, 1]]]; E = np.unique(E, axis=0); t = s[E[:, 0]] / (s[E[:, 0]] - s[E[:, 1]]); VV.append(V[E[:, 0]] + (V[E[:, 1]] - V[E[:, 0]]) * t[:, None])
    for q, e in zip(EE, ek): q.append(e[E[:, 0]] + (e[E[:, 1]] - e[E[:, 0]]) * (t[:, None] if e.ndim > 1 else t))
    D = {(a, b): n + i for i, (a, b) in enumerate(E.tolist())}; al = lambda a, b: D[(min(a, b), max(a, b))]; Y = []
    for a, b, c in f.tolist():
        q = [ic[a], ic[b], ic[c]]
        while not (q[0] and not q[2]): a, b, c = b, c, a; q = q[1:] + q[:1]
        if q[1]: x = al(b, c); y = al(a, c); Y += [(a, b, x), (a, x, y)]
        else: x = al(a, b); y = al(a, c); Y.append((a, x, y))
    G.append(np.array(Y, np.int64).reshape(-1, 3)); return sadelestir(np.concatenate(VV), np.concatenate(G), *[np.concatenate(q) for q in EE])
def sinir_yolu(V, F):  # açık kenar zincirleri
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = len(V); k = E[:, 0] * n + E[:, 1]; t = E[:, 1] * n + E[:, 0]; a = E[~np.isin(k, t)]; return a
def dik(Va, Fa, Vb, Fb, z):
    """z düzlemindeki iki açık halkayı fermuar gibi diker (yarım ağ: üst orta noktadan alt orta noktaya)"""
    def yol(V, F):
        a = sinir_yolu(V, F); a = a[(np.abs(V[a, 2] - z) < 2e-2).all(1) & ~((V[a, 0] == 0).all(1))]; son = {}
        for p, q in a.tolist(): son.setdefault(p, []).append(q); son.setdefault(q, []).append(p)
        uc = [p for p, q in son.items() if len(q) == 1]; b = max(uc, key=lambda i: V[i, 1]); Y = [b]; g = {b}
        while True:
            s = [q for q in son[Y[-1]] if q not in g]
            if not s: break
            Y.append(s[0]); g.add(s[0])
        return np.array(Y)
    ya, yb = yol(Va, Fa), yol(Vb, Fb); n = len(Va); L = lambda V, y: np.r_[0, np.cumsum(np.linalg.norm(np.diff(V[y], axis=0), axis=1))]; la, lb = L(Va, ya), L(Vb, yb); la /= la[-1]; lb /= lb[-1]; i = j = 0; G = []
    while i < len(ya) - 1 or j < len(yb) - 1:
        if j == len(yb) - 1 or (i < len(ya) - 1 and la[i + 1] <= lb[j + 1]): G.append((ya[i], ya[i + 1], yb[j] + n)); i += 1
        else: G.append((ya[i], yb[j + 1] + n, yb[j] + n)); j += 1
    V = np.concatenate([Va, Vb]); G = np.array(G); nm = np.cross(V[G[:, 1]] - V[G[:, 0]], V[G[:, 2]] - V[G[:, 0]]); m = V[G].mean(1); c = np.array([0, V[ya + 0, 1].mean(), z])
    if ((m - c) * nm).sum() < 0: G = G[:, ::-1]
    return V, np.concatenate([Fa, Fb + n, G])

# ---------- fırçalar ----------
# profil işlevleri: u in [-1,1] (işaretli yan uzaklık / yarıçap)
def p_sis(u): return (1 - u * u) ** 2
def p_sirt(u): return np.exp(-(np.abs(u) / .33) ** 1.5) * (1 - u * u)
def p_serit(u): return kay(1, .55, np.abs(u))
def p_oluk(u): return -np.exp(-(u / .22) ** 2) + .42 * np.exp(-((np.abs(u) - .55) / .22) ** 2)  # derin çizgi, iki yanı kabarık
def p_yariq(u): return -np.exp(-(np.abs(u) / .16) ** 1.3) * (1 - u * u)
def p_kat(u): return np.where(u > -.03, np.exp(-(np.maximum(u, 0) / .42) ** 1.6) * kay(-.03, .15, u), -.35 * np.exp(-(u / .28) ** 2)) * kay(1, .8, np.abs(u))  # deri katı: u>0 yanı kabarır, dibinde oluk
def p_vadi(u): return -np.exp(-(np.abs(u) / .38) ** 1.25) * (1 - u * u) + .15 * np.exp(-((np.abs(u) - .74) / .16) ** 2)  # geniş yumuşak kas arası
def p_yan(u): return np.where(u > 0, (1 - u) ** 2 * kay(0, .18, u), 0) * kay(1, .8, np.abs(u))

ENAZ = dict(p_oluk=4.6, p_yariq=5.6, p_kat=5.0, p_sirt=3.2, p_vadi=3.0, p_sis=2.0)  # yarıçap en az kaç kenar boyu olmalı
class Yontu:
    """Sık ağ üstünde fırça darbeleri; x=0 kenarı sabit kalır"""
    def __init__(s, V, F, bilgi=True): s.V = np.ascontiguousarray(V, np.float64); s.F = np.ascontiguousarray(F, np.int64); s.tazele()
    def tazele(s): s.orta = s.V[:, 0] == 0; s.kom = komsu(s.F, len(s.V), s.orta); s.kenar = _kenar(s.V, s.kom[0], s.kom[1]); s.norm(); s.agac()
    def norm(s, yum=2):
        s.N0 = normal(s.V, s.F, s.orta); N = s.N0
        for _ in range(yum): N = _yumusat(N, *s.kom, np.full(len(N), .6), np.zeros(len(N), bool)); N[s.orta, 0] = 0
        s.N = birim(N)
    def agac(s): s.kd = cKDTree(s.V[::2]); s._isin = None
    def yuzde(s, P, k=1):  # en yakın yüzey noktası ve normali
        d, i = s.kd.query(np.atleast_2d(P), k=4); i = i * 2; w = 1 / (d + 1e-4); w /= w.sum(1, keepdims=True); return (s.V[i] * w[..., None]).sum(1), birim((s.N[i] * w[..., None]).sum(1))
    def isin(s, o, d, son=True):  # o noktasından d yönüne: son (en dış) ya da ilk çarpma
        import trimesh
        if s._isin is None: from trimesh.ray.ray_pyembree import RayMeshIntersector; s._isin = RayMeshIntersector(trimesh.Trimesh(s.V, s.F, process=False))
        o = np.atleast_2d(o).astype(float); d = birim(np.atleast_2d(d)); L, r, _ = s._isin.intersects_location(o, d, multiple_hits=son); S = np.full((len(o), 3), np.nan)
        t = ((L - o[r]) * d[r]).sum(1); ii = np.argsort(t if son else -t); S[r[ii]] = L[ii]; return S
    def cizgi(s, P, adim=.012, otur=True, duz=2):  # denetim noktalarından yüzeye oturan sık eğri
        P = np.asarray(P, float).reshape(-1, 3)
        if len(P) == 1: C = P
        else: L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); C = egri(P, int(np.clip(L / adim, 6, 160)))
        if not otur: return C, s.yuzde(C)[1]
        C, N = s.yuzde(C)
        for _ in range(duz):
            if len(C) > 3: C[1:-1] = .5 * C[1:-1] + .25 * (C[:-2] + C[2:]); N[1:-1] = .5 * N[1:-1] + .25 * (N[:-2] + N[2:])
        return C, birim(N)
    def bul(s, P, r, kap=.15, otur=True, adim=None):
        rr = r if np.isscalar(r) else float(np.mean(r)); C, CN = s.cizgi(P, adim or max(.006, rr * .3), otur); q = np.linspace(0, 1, len(C)); R = dizi(r, q, q) if not np.isscalar(r) else np.full(len(C), float(r))
        i, t, u, d = _yakin(s.V, s.N, C, CN, R, kap); return i, t, u, d, C, CN, R
    def vur(s, P, r, h, prof=p_sis, uc=(.2, .2), cek=0., yan=0., kap=.15, otur=True, maske=None, yon=None):
        """r: yarıçap, h: yükseklik (sayı/liste), uc: baş/son incelme payı, cek: çizgiye doğru sıkıştırma, yan: +u yanını çizgi üstüne taşıma (bindirme)"""
        P = np.asarray(P, float).reshape(-1, 3); P = P[~np.isnan(P[:, 0])]
        if len(P) == 0: return s
        el = float(np.mean(s.kenar[s.kd.query(P[::max(1, len(P) // 4)])[1] * 2])); k = ENAZ.get(getattr(prof, '__name__', ''), 2.) * el; rm = r if np.isscalar(r) else float(np.mean(r))
        if rm < k: h = (h if np.isscalar(h) else np.asarray(h, float)) * (rm / k) ** .8; r = np.maximum(r, k) if not np.isscalar(r) else k  # ağ taşımıyorsa genişlet
        i, t, u, d, C, CN, R = s.bul(P, r, kap, otur)
        if not len(i): return s
        a = np.ones(len(i))
        if len(C) > 1:
            if uc[0] > 0: a *= kay(0, uc[0], t)
            if uc[1] > 0: a *= kay(0, uc[1], 1 - t)
        H = (h if np.isscalar(h) else dizi(h, np.linspace(0, 1, len(h)), t)) * a
        if maske is not None: H = H * maske[i]
        dv = (prof(u) * H)[:, None] * (s.N[i] if yon is None else birim(yon)[None])
        if (cek or yan) and len(C) > 1:
            f = t * (len(C) - 1); k = np.minimum(f.astype(int), len(C) - 2); w = (f - k)[:, None]; c = C[k] * (1 - w) + C[k + 1] * w; q = c - s.V[i]; n = s.N[i]; q -= (q * n).sum(1, keepdims=True) * n
            if cek: dv += q * (cek * a * (1 - d) ** 2)[:, None]
            if yan: T = birim(C[k + 1] - C[k]); Lt = np.cross(birim(CN[k]), T); dv -= Lt * (yan * a * np.exp(-((u - .12) / .16) ** 2) * (u > -.15))[:, None]
        dv[s.orta[i], 0] = 0; s.V[i] += dv; s.V[i, 0] = np.maximum(s.V[i, 0], np.where(s.orta[i], 0, 1e-5)); return s
    def yumusat(s, n=1, lam=.5, maske=None):
        l = np.full(len(s.V), float(lam)) if maske is None else maske * lam
        for _ in range(n): s.V = _yumusat(s.V, *s.kom, l, s.orta)
        s.V[~s.orta, 0] = np.maximum(s.V[~s.orta, 0], 1e-5); return s
    def taubin(s, n=1, lam=.55, mu=-.57, maske=None):
        m = np.ones(len(s.V)) if maske is None else maske
        for _ in range(n): s.V = _yumusat(s.V, *s.kom, m * lam, s.orta); s.V = _yumusat(s.V, *s.kom, m * mu, s.orta)
        return s
    def ger(s, n=5, lam=.5, don=.0, maske=None):
        """deri gerilmesi: yalnız çukurlar dolar, sırtlar kalır; don: sırtlara uygulanan pay"""
        for _ in range(n):
            Y = _yumusat(s.V, *s.kom, np.full(len(s.V), lam), s.orta); N = normal(s.V, s.F, s.orta); d = ((Y - s.V) * N).sum(1); d = np.where(d > 0, d, d * don); d = d if maske is None else d * maske; s.V = s.V + N * d[:, None]; s.V[s.orta, 0] = 0
        return s
    def gevset(s, n=1, lam=.5):
        l = np.full(len(s.V), float(lam))
        for _ in range(n): N = normal(s.V, s.F, s.orta); s.V = _teget(s.V, N, *s.kom, l, s.orta)
        return s
    def yay(s, X, n, lam=.6):  # köşe alanını yüzeyde yay (yumuşat)
        X = np.asarray(X, float); b = X.ndim == 1; X = X[:, None] if b else X; l = np.full(len(X), float(lam)); z = np.zeros(len(X), bool)
        for _ in range(n): X = _yumusat(X, *s.kom, l, z)
        return X[:, 0] if b else X
    def sik(s, hedef, tur=1): s.V, s.F, _ = incelt(s.V, s.F, hedef, tur); s.V[np.abs(s.V[:, 0]) < 1e-9, 0] = 0; s.tazele(); return s

def kaydet(ad, V, F, **k): np.savez(ad, v=V.astype(np.float32), f=F.astype(np.int32), **k)
__all__ = [n for n in globals() if not n.startswith('__')]
