"""Birliklerin ve araçların ortak aletleri: gürültü, uzaklık alanı (SDF) yontusu, ağ işleri, hızlı önizleme, ışınla pişirme.
Uzay her yerde oyununki: ileri -Z, sağ +X, yukarı +Y, metre. Çalıştıran: Blender'lı python (PY), en çok 3 iş parçacığı."""
import math, os, sys, numpy as np, numba as nb
from scipy.spatial import cKDTree
nb.set_num_threads(3)
OYUN = '/home/user/Denizproje/kizil-kanat/'; EJ = '/tmp/claude-0/s/783266936784/scratchpad/ej/birlik/'; os.makedirs(EJ, exist_ok=True); sys.path.insert(0, OYUN + 'atolye')
import kkv
A3 = lambda *a: np.array(a, float)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
kar = lambda a, b, t: a + (b - a) * t
birim = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def lin(h):
    if not isinstance(h, str): return np.asarray(h, float)
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
srgb = lambda c: np.where(np.asarray(c) <= .0031308, np.asarray(c) * 12.92, 1.055 * np.power(np.maximum(c, 1e-7), 1 / 2.4) - .055)
# ---------------------------------------------------------------- kuaterniyon (x, y, z, w)
def qmul(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2], -1)
qinv = lambda q: np.asarray(q, float) * [-1, -1, -1, 1]
def qrot(q, v): q = np.asarray(q, float); v = np.asarray(v, float); u, w = q[..., :3], q[..., 3:]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
qnorm = lambda q: np.asarray(q, float) / np.linalg.norm(q, axis=-1, keepdims=True)
def qeks(ax, a): """eksen + radyan"""; ax = birim(ax); a = np.asarray(a, float) / 2; return np.concatenate([np.sin(a)[..., None] * ax, np.cos(a)[..., None]], -1)
def qmat(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
def qden(M):
    """dönüş matrisi -> kuaterniyon"""
    M = np.asarray(M, float); m = M.reshape(-1, 3, 3); q = np.empty((len(m), 4)); K = np.stack([1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2], 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]], 1); i = K.argmax(1); r = np.arange(len(m)); s = 2 * np.sqrt(np.maximum(K[r, i], 1e-12))
    a = [np.stack([.25 * s, (m[:, 0, 1] + m[:, 1, 0]) / s, (m[:, 0, 2] + m[:, 2, 0]) / s, (m[:, 2, 1] - m[:, 1, 2]) / s], 1), np.stack([(m[:, 0, 1] + m[:, 1, 0]) / s, .25 * s, (m[:, 1, 2] + m[:, 2, 1]) / s, (m[:, 0, 2] - m[:, 2, 0]) / s], 1), np.stack([(m[:, 0, 2] + m[:, 2, 0]) / s, (m[:, 1, 2] + m[:, 2, 1]) / s, .25 * s, (m[:, 1, 0] - m[:, 0, 1]) / s], 1), np.stack([(m[:, 2, 1] - m[:, 1, 2]) / s, (m[:, 0, 2] - m[:, 2, 0]) / s, (m[:, 1, 0] - m[:, 0, 1]) / s, .25 * s], 1)]
    for k in range(4): q[i == k] = a[k][i == k]
    return qnorm(q).reshape(M.shape[:-2] + (4,))
def qarasi(a, b):
    """a yönünü b yönüne götüren en kısa dönüş"""
    a, b = birim(a), birim(b); d = float(a @ b)
    if d < -.99999: ax = np.cross(a, [1, 0, 0]); ax = np.cross(a, [0, 1, 0]) if np.linalg.norm(ax) < 1e-3 else ax; return qeks(ax, math.pi)
    return qnorm(np.append(np.cross(a, b), 1 + d))
def qslerp(a, b, t): a, b = np.asarray(a, float), np.asarray(b, float); d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); return qnorm(a * (1 - t) + b * t)
# ---------------------------------------------------------------- gürültü
@nb.njit(cache=True, fastmath=True)
def _h(x, y, z):
    n = (x * 374761393 + y * 668265263 + z * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
@nb.njit(parallel=True, cache=True, fastmath=True)
def _gur(P, okt, out):
    for i in nb.prange(len(P)):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]; t = 0.; a = 1.; s = 0.
        for _ in range(okt):
            ix, iy, iz = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x - ix, y - iy, z - iz; X, Y, Z = int(ix), int(iy), int(iz); fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz)
            c00 = _h(X, Y, Z) * (1 - fx) + _h(X + 1, Y, Z) * fx; c10 = _h(X, Y + 1, Z) * (1 - fx) + _h(X + 1, Y + 1, Z) * fx; c01 = _h(X, Y, Z + 1) * (1 - fx) + _h(X + 1, Y, Z + 1) * fx; c11 = _h(X, Y + 1, Z + 1) * (1 - fx) + _h(X + 1, Y + 1, Z + 1) * fx
            t += a * ((c00 * (1 - fy) + c10 * fy) * (1 - fz) + (c01 * (1 - fy) + c11 * fy) * fz); s += a; a *= .5; x = x * 2.03 + 7.7; y = y * 2.03 + 3.1; z = z * 2.03 + 5.3
        out[i] = t / s
def gur(P, olcek, tohum=0, okt=3):
    """3B değer gürültüsü 0..1; olcek sayı ya da (x, y, z)"""
    P = np.asarray(P, float).reshape(-1, 3) / np.asarray(olcek, float) + tohum * 17.31 + 100; o = np.empty(len(P)); _gur(P, okt, o); return o
# ---------------------------------------------------------------- uzaklık alanları (P: (N, 3))
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
smax = lambda a, b, k: -smin(-a, -b, k)
def elp(P, c, r): r = np.asarray(r, float) * np.ones(3); q = (P - c) / r; k0 = np.linalg.norm(q, axis=1); k1 = np.linalg.norm(q / r, axis=1); return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
def kap(P, a, b, ra, rb=None):
    """uçları farklı yarıçaplı kapsül"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; t = np.clip((P - a) @ d / max(d @ d, 1e-12), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1) - (ra + ((ra if rb is None else rb) - ra) * t)
def boruY(P, noktalar, yaricaplar, k=.02):
    """nokta dizisi boyunca kapsül zinciri (yumuşak birleşik)"""
    d = None
    for i in range(len(noktalar) - 1): e = kap(P, noktalar[i], noktalar[i + 1], yaricaplar[i], yaricaplar[i + 1]); d = e if d is None else smin(d, e, k)
    return d
def kutuY(P, c, r, yuv=.01, M=None): q = P - np.asarray(c, float); q = q @ np.asarray(M) if M is not None else q; q = abs(q) - (np.asarray(r, float) - yuv); return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - yuv
class Izgara:
    """düzgün ızgara üstünde uzaklık alanı; ag(d) -> üçgen ağ"""
    def __init__(s, lo, hi, h):
        s.lo = np.asarray(lo, float); s.h = h; s.n = np.ceil((np.asarray(hi, float) - s.lo) / h).astype(int) + 1; g = [s.lo[i] + np.arange(s.n[i]) * h for i in range(3)]; s.P = np.stack(np.meshgrid(*g, indexing='ij'), -1).reshape(-1, 3)
    def ag(s, d, seviye=0.0):
        from skimage.measure import marching_cubes
        D = np.asarray(d, np.float32).reshape(s.n); D = np.pad(D, 1, constant_values=1.0); V, F, N, _ = marching_cubes(D, seviye, spacing=(s.h,) * 3); return V + s.lo - s.h, F[:, ::-1].astype(np.int64) if _ters(V, F) else F.astype(np.int64)
def _ters(V, F): a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; return (np.cross(a, b) * c).sum() < 0  # hacim eksi ise yüzler içe bakıyordur
def yuzN(V, F): a = V[F[:, 0]]; return np.cross(V[F[:, 1]] - a, V[F[:, 2]] - a)
def koseN(V, F):
    n = yuzN(V, F); N = np.zeros_like(V, float)
    for k in range(3): np.add.at(N, F[:, k], n)
    return birim(N)
def temizle(V, F):
    """kullanılmayan köşeleri at"""
    u, i = np.unique(F.ravel(), return_inverse=True); return V[u], i.reshape(F.shape), u
def birles(parcalar):
    """[(V, F, ek dizi sözlüğü)] -> tek ağ"""
    VV, FF, E, b = [], [], {}, 0
    for V, F, e in parcalar:
        VV.append(V); FF.append(F + b); b += len(V)
        for k, a in e.items(): E.setdefault(k, []).append(a)
    return np.concatenate(VV), np.concatenate(FF), {k: np.concatenate(a) for k, a in E.items()}
def yumusat(V, F, n=1, k=.5, sabit=None):
    from scipy.sparse import coo_matrix
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(V),) * 2).tocsr(); A.data[:] = 1; d = np.asarray(A.sum(1)).ravel(); V = V.copy()
    for _ in range(n):
        W = V + ((A @ V) / np.maximum(d, 1)[:, None] - V) * k; V = W if sabit is None else np.where(sabit[:, None], V, W)
    return V
def sadelestir(V, F, hedef, agirlik=None, saldir=5):
    """QEM ile üçgen sayısını hedefe indir. agirlik: (N,) 1 = olağan, büyük = ayrıntı korunur (uzayı şişirerek)"""
    import fast_simplification as fs
    if len(F) <= hedef: return V, F
    v, f = np.ascontiguousarray(V, np.float32), np.ascontiguousarray(F, np.int32)
    for a in (saldir, 7, 9, 11):
        v, f = fs.simplify(v, f, target_count=int(hedef), agg=a); v, f = np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.int32)
        if len(f) <= hedef * 1.06: break
    return np.asarray(v, float), np.asarray(f, np.int64)
def taubin(V, F, n=10, l=.5, m=-.53):
    """büzmeden yumuşat"""
    for _ in range(n): V = yumusat(V, F, 1, l); V = yumusat(V, F, 1, m)
    return V
def izdusum_renk(v, f, hv, hn, hc):
    """köşe rengi: yüksek ağın her köşesini en yakın üçgene düşür, rengini üç köşesine pay et (alan ortalaması)"""
    n = birim(yuzN(v, f)); c = v[f].mean(1); r = np.linalg.norm(v[f] - c[:, None], axis=2).max(1); t = cKDTree(c); d, i = t.query(hv, k=min(10, len(f))); i = i.reshape(len(hv), -1); a = v[f[i, 0]]; e0, e1 = v[f[i, 1]] - a, v[f[i, 2]] - a; p = hv[:, None] - a; d00, d01, d11, d20, d21 = [(x * y).sum(-1) for x, y in ((e0, e0), (e0, e1), (e1, e1), (p, e0), (p, e1))]; den = np.maximum(d00 * d11 - d01 ** 2, 1e-14); b1 = (d11 * d20 - d01 * d21) / den; b2 = (d00 * d21 - d01 * d20) / den; B = np.stack([1 - b1 - b2, b1, b2], -1); B = np.clip(B, 0, 1); B /= B.sum(-1, keepdims=True); q = (np.stack([a, a + e0, a + e1], 2) * B[..., None]).sum(2); uz = np.linalg.norm(hv[:, None] - q, axis=-1) + .06 * (1 - np.clip((n[i] * hn[:, None]).sum(-1), -1, 1)); k = uz.argmin(1); s_ = np.arange(len(hv)); T = f[i[s_, k]]; W = B[s_, k] ** 1.5; O = np.zeros((len(v), hc.shape[1])); g = np.zeros(len(v))
    for j in range(3): np.add.at(O, T[:, j], hc * W[:, j:j + 1]); np.add.at(g, T[:, j], W[:, j])
    bos = g < 1e-6; O /= np.maximum(g, 1e-9)[:, None]
    if bos.any(): O[bos] = hc[cKDTree(hv).query(v[bos])[1]]
    return O
def bilesen(F, n):
    """bağlı bileşen numarası (köşe başına)"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    e = np.concatenate([F[:, [0, 1]], F[:, [1, 2]]]); return connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), directed=False)[1]
# ---------------------------------------------------------------- ışın (embree)
class Isin:
    def __init__(s, V, F):
        from embreex.mesh_construction import TriangleMesh; from embreex.rtcore_scene import EmbreeScene
        s.V, s.F = np.asarray(V, np.float32), np.asarray(F, np.int32); s.s = EmbreeScene(); TriangleMesh(s.s, s.V, s.F)
    def vur(s, o, d, uzak=None):
        """-> (yüz no ya da -1, u, v, t)"""
        r = s.s.run(np.ascontiguousarray(o, np.float32), np.ascontiguousarray(d, np.float32), dists=None if uzak is None else np.ascontiguousarray(np.broadcast_to(uzak, len(o)), np.float32), output=1); return r['primID'].astype(np.int64), r['u'], r['v'], r['tfar']
    def kapali(s, o, d, uzak=1e9): return s.s.run(np.ascontiguousarray(o, np.float32), np.ascontiguousarray(d, np.float32), dists=np.full(len(o), uzak, np.float32), query='OCCLUDED') == 0 if False else s.vur(o, d, uzak)[0] >= 0
def yarikure(n, tohum=1):
    """kosinüs ağırlıklı yarıküre yönleri (z yukarı), Fibonacci"""
    i = np.arange(n) + .5; r = np.sqrt(i / n); a = i * 2.399963 + tohum; return np.stack([r * np.cos(a), r * np.sin(a), np.sqrt(np.maximum(1 - r * r, 0))], 1)
def cerceve(N): a = np.where(abs(N[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]); T = birim(np.cross(a, N)); return T, np.cross(N, T)
def ao(V, N, isin, n=48, uzak=.6, pay=.004, zemin=None, tohum=0):
    """köşe başına göğe açıklık 0..1; uzak: örtücünün etkisi (m), zemin: bu yükseklikte sonsuz yer"""
    T, B = cerceve(N); D = yarikure(n); t = np.zeros(len(V)); O = V + N * pay; ag = np.zeros(len(V))
    for k, d in enumerate(D):
        a = (k * 1.7 + np.arange(len(V)) * 2.4) % (2 * math.pi); c, s_ = np.cos(a), np.sin(a); x = d[0] * c - d[1] * s_; y = d[0] * s_ + d[1] * c; w = T * x[:, None] + B * y[:, None] + N * d[2]; p, _, _, tf = isin.vur(O, w, uzak); g = np.where(p >= 0, np.clip(tf / uzak, 0, 1) ** .5, 1.)
        if zemin is not None: yy = np.where(w[:, 1] < -1e-3, (O[:, 1] - zemin) / np.maximum(-w[:, 1], 1e-3), 1e9); g = np.minimum(g, np.where(yy < uzak, np.clip(yy / uzak, 0, 1) ** .5, 1))
        t += g
    return t / n
# ---------------------------------------------------------------- hızlı önizleme (embree, güneş + gök + kapanma)
def bak(yol, V, F, renk=None, acilar=(0, 40, 90, 180), boy=640, en=None, merkez=None, yukseklik=None, egim=8, N=None, puruz=None, metal=None, zemin=True, gunes=(.55, .5, .55), kil=False):
    """yan yana görünüşler. açı 0 = önden (karakter -Z'ye bakar), 90 = sağından, 180 = arkadan; egim: yukarıdan bakış derecesi (sayı ya da açı başına)"""
    from PIL import Image
    V = np.asarray(V, float); N = koseN(V, F) if N is None else N; lo, hi = V.min(0), V.max(0); merkez = (lo + hi) / 2 if merkez is None else np.asarray(merkez, float); H = yukseklik or (hi[1] - lo[1]) * 1.12; en = en or int(boy * .62); renk = np.full((len(V), 3), .45) if renk is None or kil else np.asarray(renk, float); isin = Isin(V, F); R = []; G = birim(A3(*gunes))
    for k, a in enumerate(acilar):
        e = math.radians(egim if np.isscalar(egim) else egim[k]); t = math.radians(a); f = A3(math.sin(t) * math.cos(e), math.sin(e), -math.cos(t) * math.cos(e)); r = birim(np.cross(A3(0, 1, 0), f)); u = np.cross(f, r); px = H / boy; X, Y = np.meshgrid((np.arange(en) - en / 2 + .5) * px, (boy / 2 - np.arange(boy) - .5) * px); O = merkez + f * 30 + r * X.ravel()[:, None] + u * Y.ravel()[:, None]; D = np.tile(-f, (len(O), 1)); p, uu, vv, tf = isin.vur(O, D); C = np.tile(A3(.30, .33, .38), (len(O), 1)); m = p >= 0
        if zemin:
            tz = (O[:, 1] - lo[1]) / np.maximum(f[1], 1e-6); z = ~m & (f[1] > .01); Z = O[z] + D[z] * tz[z][:, None]; g = np.clip(isin.vur(Z + [0, 1e-3, 0], np.tile(G, (len(Z), 1)))[0] < 0, .0, 1.); C[z] = A3(.20, .185, .16) * (.45 + .9 * g[:, None])
        T = F[p[m]]; w = np.stack([1 - uu[m] - vv[m], uu[m], vv[m]], 1); P = O[m] + D[m] * tf[m][:, None]; n = birim((N[T] * w[..., None]).sum(1)); n = np.where((n * D[m]).sum(1, keepdims=True) > 0, -n, n); c = (renk[T] * w[..., None]).sum(1); g = (isin.vur(P + n * .004, np.tile(G, (len(P), 1)))[0] < 0) * np.maximum(n @ G, 0); s_ = .35 + .30 * n[:, 1] + .12 * (n @ r)
        h = birim(G + f); pr = .6 if puruz is None else (puruz[T] * w).sum(1); mt = 0. if metal is None else (metal[T] * w).sum(1); us = 2 / np.maximum(pr, .12) ** 4; sp = np.maximum(n @ h, 0) ** us * (us + 2) / 8 * .25; dif = c * (1 - np.asarray(mt)[..., None] * .8); f0 = .04 * (1 - np.asarray(mt)[..., None]) + c * np.asarray(mt)[..., None]
        C[m] = dif * (g[:, None] * A3(2.5, 2.2, 1.8) + s_[:, None] * A3(.62, .70, .85)) + f0 * (np.minimum(sp, 6) * g)[:, None] * 3 + f0 * (.35 + .5 * np.maximum((2 * n * (n @ f)[:, None] - f)[:, 1:2], 0)) * 1.2; R.append(np.clip(srgb(1 - np.exp(-C * 1.15)), 0, 1).reshape(boy, en, 3))
    Image.fromarray((np.concatenate(R, 1) * 255).astype('u1')).save(yol); return yol
# ---------------------------------------------------------------- açılım ve pişirme
def ac(V, F, en, boy, onem=None, pay=2, maliyet=9.0, kaba=False):
    """xatlas ile parçalara aç, parçaları en x boy alana kendimiz diz: -> (köşe eşlemesi, F, uv 0..1, piksel/metre)"""
    import xatlas
    P = np.asarray(V, float); P = P * onem[:, None] if onem is not None else P; at = xatlas.Atlas(); at.add_mesh(np.ascontiguousarray(P, np.float32), np.ascontiguousarray(F, np.uint32)); co = xatlas.ChartOptions(); co.max_iterations = 6; co.normal_deviation_weight = 1.0; co.roundness_weight = .01; co.straightness_weight = 3.0; co.normal_seam_weight = .5; co.max_cost = maliyet; po = xatlas.PackOptions(); po.create_image = False; po.texels_per_unit = 200; at.generate(co, po); m, f, uv = at[0]; m, f = m.astype(np.int64), f.astype(np.int64); uv = uv * [at.width, at.height] / at.texels_per_unit if uv.max() <= 1.5 else uv / at.texels_per_unit
    c = bilesen(f, len(m)); n = c.max() + 1; L = []
    for k in range(n): # her parçayı en dar kutusuna çevir
        ix = np.where(c == k)[0]; q = uv[ix]; q = q - q.mean(0); iyi = min((np.ptp(q @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]), axis=0).prod(), a) for a in np.arange(0, 90, 6) * math.pi / 180); a = iyi[1]; q = q @ np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); q = q - q.min(0); L.append((ix, q))
    fc = c[f[:, 0]]; alan = np.linalg.norm(np.cross(np.pad(uv[f[:, 1]] - uv[f[:, 0]], ((0, 0), (0, 1))), np.pad(uv[f[:, 2]] - uv[f[:, 0]], ((0, 0), (0, 1)))), axis=1).sum() / 2; yer = np.zeros((len(m), 2)); K0 = math.sqrt(en * boy / alan); lo, hi, sonuc = .35 * K0, 1.0 * K0, None; tersle = np.zeros(len(m), int)
    for ix, q in L: tersle[ix] = np.arange(len(ix))
    for tur in range(9):
        k = (lo + hi) / 2; dolu = np.zeros((boy // 2, en // 2), np.uint8); ok = True; U = np.zeros((len(m), 2)); sira = np.argsort([-(np.ptp(q[:, 0]) * np.ptp(q[:, 1])) for _, q in L])
        for z in sira:
            ix, q = L[z]; ff = tersle[f[fc == z]]; en_iyi = None
            for r in range(2):
                qq = (q if r == 0 else np.stack([q[:, 1], q[:, 0].max() - q[:, 0]], 1)) * k + pay; w, h = (np.ptp(qq, axis=0) + 2 * pay + 1).astype(int) // 2 + 1
                if h >= dolu.shape[0] or w >= dolu.shape[1]: continue
                M = np.zeros((h, w), np.uint8); _maske(qq / 2, ff, M, pay / 2 + .3); y, x = _yerles(dolu, M)
                if y >= 0 and (en_iyi is None or y + h < en_iyi[0]): en_iyi = (y + h, y, x, M, qq)
            if en_iyi is None: ok = False; break
            _, y, x, M, qq = en_iyi; dolu[y:y + M.shape[0], x:x + M.shape[1]] |= M; U[ix] = qq + [x * 2, y * 2]
        if ok: sonuc = (U.copy(), k); lo = k
        else: hi = k
    assert sonuc, 'açılım sığmadı'; return m, f, sonuc[0] / [en, boy], sonuc[1]
@nb.njit(cache=True)
def _maske(P, F, M, pay):
    H, W = M.shape
    for t in range(len(F)):
        a, b, c = P[F[t, 0]], P[F[t, 1]], P[F[t, 2]]; x0 = max(int(min(a[0], b[0], c[0]) - pay - 1), 0); x1 = min(int(max(a[0], b[0], c[0]) + pay + 1), W - 1); y0 = max(int(min(a[1], b[1], c[1]) - pay - 1), 0); y1 = min(int(max(a[1], b[1], c[1]) + pay + 1), H - 1); d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]); sg = 1. if d > 0 else -1.
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; ic = True
                for (p, q) in ((a, b), (b, c), (c, a)):
                    ex, ey = q[0] - p[0], q[1] - p[1]; l = math.sqrt(ex * ex + ey * ey) + 1e-9
                    if ((ex * (py - p[1]) - ey * (px - p[0])) / l) * sg < -(pay + .5): ic = False; break
                if ic: M[y, x] = 1
@nb.njit(cache=True)
def _yerles(D, M):
    H, W = D.shape; h, w = M.shape; ys = np.empty(h * w, np.int64); xs = np.empty(h * w, np.int64); n = 0
    for y in range(h):
        for x in range(w):
            if M[y, x] and (y == 0 or x == 0 or y == h - 1 or x == w - 1 or not (M[y - 1, x] and M[y + 1, x] and M[y, x - 1] and M[y, x + 1]) or (x % 3 == 0 and y % 3 == 0)): ys[n] = y; xs[n] = x; n += 1
    for y in range(H - h + 1):
        x = 0
        while x <= W - w:
            c = True
            for i in range(n):
                if D[y + ys[i], x + xs[i]]: c = False; break
            if c: return y, x
            x += 1
    return -1, -1
def tara(uv, F, en, boy):
    """uv üçgenlerini piksele dök -> (yüz no (boy, en), bary (boy, en, 2))"""
    Y = np.full((boy, en), -1, np.int64); B = np.zeros((boy, en, 2)); _tara(uv * [en, boy], F.astype(np.int64), Y, B); return Y, B
@nb.njit(cache=True)
def _tara(P, F, Y, B):
    H, W = Y.shape
    for t in range(len(F)):
        a, b, c = P[F[t, 0]], P[F[t, 1]], P[F[t, 2]]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-12: continue
        x0 = max(int(min(a[0], b[0], c[0]) - 1), 0); x1 = min(int(max(a[0], b[0], c[0]) + 1), W - 1); y0 = max(int(min(a[1], b[1], c[1]) - 1), 0); y1 = min(int(max(a[1], b[1], c[1]) + 1), H - 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5 - a[0], y + .5 - a[1]; u = (px * (c[1] - a[1]) - (c[0] - a[0]) * py) / d; v = ((b[0] - a[0]) * py - px * (b[1] - a[1])) / d; e = -.35 / math.sqrt(abs(d)) * 1.5
                if u >= e and v >= e and u + v <= 1 - e:
                    ic = u >= 0 and v >= 0 and u + v <= 1
                    if Y[y, x] < 0 or ic: Y[y, x] = t; B[y, x, 0] = u; B[y, x, 1] = v
def tasir(I, dolu, n=8):
    """dolu piksellerin rengini boş komşulara taşır (mip kenarları için), kalanı ortalamayla doldurur"""
    from scipy.ndimage import distance_transform_edt
    d, ix = distance_transform_edt(~dolu, return_indices=True); return I[ix[0], ix[1]]
def pisir(lv, lf, luv, hv, hf, hoz, en, boy, kafes=.03, ss_=2, hN=None, lN=None):
    """düşük ağ (lv köşeleri uv ile aynı sırada) <- yüksek ağ. hoz: {ad: (N, k)} köşe özellikleri. -> ({ad: (boy, en, k)}, 'normal' teğet uzayı xy, dolu maske)"""
    W, H = en * ss_, boy * ss_; Y, B = tara(luv, lf, W, H); m = Y >= 0; T = lf[Y[m]]; w = np.stack([1 - B[m].sum(1), B[m][:, 0], B[m][:, 1]], 1); lN = koseN(lv, lf) if lN is None else lN; P = (lv[T] * w[..., None]).sum(1); N = birim((lN[T] * w[..., None]).sum(1)); isin = Isin(hv, hf); hN = koseN(hv, hf) if hN is None else hN
    p, u, v, t = isin.vur(P + N * kafes, -N, kafes * 2.2); k = p < 0
    if k.any(): tr = cKDTree(hv); _, q = tr.query(P[k], workers=3)
    ht = hf[np.maximum(p, 0)]; hw = np.stack([1 - u - v, u, v], 1); O = {}
    def al(a): r = (a[ht] * hw[..., None]).sum(1); r[k] = a[q] if k.any() else r[k]; return r
    e1, e2 = lv[T[:, 1]] - lv[T[:, 0]], lv[T[:, 2]] - lv[T[:, 0]]; d1, d2 = luv[T[:, 1]] - luv[T[:, 0]], luv[T[:, 2]] - luv[T[:, 0]]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(abs(det) < 1e-14, 1e-14, det); S = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]; Q = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]; S -= N * (S * N).sum(1, keepdims=True); Q -= N * (Q * N).sum(1, keepdims=True); kk = 1 / np.sqrt(np.maximum(np.maximum((S * S).sum(1), (Q * Q).sum(1)), 1e-12))[:, None]; S *= kk; Q *= kk
    hn = birim(al(hN)); M = np.stack([S, Q, N], 2); c = np.linalg.solve(M + np.eye(3) * 1e-6, hn[..., None])[..., 0]; c = birim(c); c[:, 2] = np.maximum(c[:, 2], .08); c = birim(c); O['normal'] = c[:, :2]
    for ad, a in hoz.items(): O[ad] = al(a if a.ndim > 1 else a[:, None])
    R = {}
    for ad, a in O.items(): I = np.zeros((H, W, a.shape[1])); I[m] = a; I = tasir(I, m); R[ad] = I.reshape(boy, ss_, en, ss_, -1).mean((1, 3))
    return R, m.reshape(boy, ss_, en, ss_).any((1, 3))
