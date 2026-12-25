"""Yapı dokularının ortak aletleri: döşenen gürültü, taş etiket haritası, uzaklık, gök açıklığı, önizleme.
Bütün alanlar n x n, satır 0 = v 0 (duvarın altı), sütun = u. Yükseklikler metre, renkler doğrusal ışık."""
import math, numpy as np, numba as nb
from scipy.ndimage import distance_transform_edt, gaussian_filter, zoom
nb.set_num_threads(min(3, nb.config.NUMBA_NUM_THREADS))
N = 2048
_a = (np.arange(N, dtype=np.float32) + .5) / N
X, Y = np.meshgrid(_a, _a)  # 0..1 karo
@nb.njit(cache=True, fastmath=True)
def _h(i, j, s):
    k = (i * 374761393 + j * 668265263 + s * 1274126177) & 0xffffffff; k = ((k ^ (k >> 13)) * 1103515245) & 0xffffffff; k = ((k ^ (k >> 16)) * 2246822519) & 0xffffffff; return (k ^ (k >> 15)) & 0xffffffff
@nb.njit(parallel=True, cache=True, fastmath=True)
def _per(x, y, fx, fy, s):  # döşenen eğim gürültüsü, yaklaşık -1..1
    o = np.empty(x.shape, np.float32); h, w = x.shape
    for r in nb.prange(h):
        for c in range(w):
            a = x[r, c] * fx; b = y[r, c] * fy; i = math.floor(a); j = math.floor(b); u = a - i; v = b - j; i0 = int(i) % fx; j0 = int(j) % fy; i1 = (i0 + 1) % fx; j1 = (j0 + 1) % fy
            q = 0.0
            su = u * u * u * (u * (u * 6 - 15) + 10); sv = v * v * v * (v * (v * 6 - 15) + 10)
            t = _h(i0, j0, s) * 1.4629180792671596e-09; g0 = math.cos(t) * u + math.sin(t) * v
            t = _h(i1, j0, s) * 1.4629180792671596e-09; g1 = math.cos(t) * (u - 1) + math.sin(t) * v
            t = _h(i0, j1, s) * 1.4629180792671596e-09; g2 = math.cos(t) * u + math.sin(t) * (v - 1)
            t = _h(i1, j1, s) * 1.4629180792671596e-09; g3 = math.cos(t) * (u - 1) + math.sin(t) * (v - 1)
            p = g0 + (g1 - g0) * su; q = g2 + (g3 - g2) * su; o[r, c] = (p + (q - p) * sv) * 1.5
    return o
def per(fx, fy=None, s=0, x=None, y=None): return _per(X if x is None else x, Y if y is None else y, int(fx), int(fy or fx), int(s))
def fbm(fx, okt=5, s=0, kaz=.5, fy=None, x=None, y=None, sirt=False):
    """toplam gürültü; sirt: keskin sırtlı (1-|n|)"""
    fy = fy or fx; o = 0; a = 1; t = 0
    for i in range(okt):
        n = per(fx * 2 ** i, fy * 2 ** i, s + i * 17, x, y); n = 1 - 2 * np.abs(n) if sirt else n; o = o + n * a; t += a * a; a *= kaz
    return (o / math.sqrt(t)).astype(np.float32)
@nb.njit(parallel=True, cache=True, fastmath=True)
def _wor(x, y, fx, fy, s, jit, ox, oy):  # döşenen hücre gürültüsü: en yakın iki uzaklık (hücre birimi x ox, oy), hücre no
    h, w = x.shape; o1 = np.empty((h, w), np.float32); o2 = np.empty((h, w), np.float32); oi = np.empty((h, w), np.int32)
    for r in nb.prange(h):
        for c in range(w):
            a = x[r, c] * fx; b = y[r, c] * fy; i = int(math.floor(a)); j = int(math.floor(b)); d1 = 1e9; d2 = 1e9; k1 = 0
            for dj in range(-2, 3):
                for di in range(-2, 3):
                    ii = (i + di) % fx; jj = (j + dj) % fy; q = _h(ii, jj, s); p = _h(ii, jj, s + 7919); px = i + di + .5 + (q / 4294967296. - .5) * jit; py = j + dj + .5 + (p / 4294967296. - .5) * jit; dx = (a - px) * ox; dy = (b - py) * oy; d = dx * dx + dy * dy
                    if d < d1: d2 = d1; d1 = d; k1 = jj * fx + ii
                    elif d < d2: d2 = d
            o1[r, c] = math.sqrt(d1); o2[r, c] = math.sqrt(d2); oi[r, c] = k1
    return o1, o2, oi
def wor(fx, fy=None, s=0, jit=1., ox=1., oy=1., x=None, y=None): return _wor(X if x is None else x, Y if y is None else y, int(fx), int(fy or fx), int(s), jit, ox, oy)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def kar(a, b, t): return a + (b - a) * t
def hx(h): h = h.lstrip('#'); c = np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4).astype(np.float32)
def ramp(t, *renk):  # t 0..1 -> renkler arasında
    c = np.stack([hx(r) if isinstance(r, str) else np.asarray(r, np.float32) for r in renk]); k = np.clip(t, 0, 1) * (len(c) - 1); i = np.minimum(k.astype(int), len(c) - 2); f = (k - i)[..., None]; return (c[i] * (1 - f) + c[i + 1] * f).astype(np.float32)
def uzak(maske):  # True olmayan yere uzaklık (piksel), döşenir
    p = 160; m = np.pad(maske, p, mode='wrap'); return distance_transform_edt(m)[p:-p, p:-p].astype(np.float32)
def kenar(L):  # etiket sınırına uzaklık (piksel)
    m = np.ones_like(L, bool); a = L != np.roll(L, 1, 1); b = L != np.roll(L, 1, 0); m &= ~a & ~b & ~np.roll(a, -1, 1) & ~np.roll(b, -1, 0); return uzak(m)
def yuvar(d, g, R):
    """d: sınıra uzaklık (m), g: derz payı, R: köşe yuvarlağı -> taşın kendi kenarına uzaklığı (dışarıda eksi)"""
    px_ = yuvar.px; S = d > R; o = uzak(~S) * px_; return np.where(S, d - g, R - g - o).astype(np.float32)
def bul(a, s): return gaussian_filter(a, s, mode='wrap')
@nb.njit(parallel=True, cache=True, fastmath=True)
def _ao(h, px, R, nd, ns):
    H, W = h.shape; o = np.empty((H, W), np.float32)
    dx = np.array([math.cos(2 * math.pi * (k + .5) / nd) for k in range(nd)]); dy = np.array([math.sin(2 * math.pi * (k + .5) / nd) for k in range(nd)]); st = np.array([R * ((k + 1) / ns) ** 1.6 for k in range(ns)])
    for r in nb.prange(H):
        for c in range(W):
            z = h[r, c]; t = 0.
            for k in range(nd):
                m = 0.
                for q in range(ns):
                    d = st[q]; i = int(round(c + dx[k] * d / px)) % W; j = int(round(r + dy[k] * d / px)) % H; e = (h[j, i] - z) / d
                    if e > m: m = e
                t += 1 - m * m / (1 + m * m)
            o[r, c] = t / nd
    return o
def ao(h, px, R=.12, nd=12, ns=8): return _ao(h.astype(np.float32), px, R, nd, ns)
def egim(h, px):  # dh/du, dh/dv
    return ((np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px)).astype(np.float32), ((np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px)).astype(np.float32)
def yari(a):  # 2048 -> 1024
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) * .25
LUM = np.array([.2126, .7152, .0722], np.float32)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
def onizle(col, nx, ny, gun=(-.45, .55, .55), goksel=.45, poz=2.6):
    """1024'lük önizleme: güneş + gök. Satır 0 alt olduğundan ters çevrilir"""
    g = np.array(gun, float); g /= np.linalg.norm(g); nz = np.sqrt(np.maximum(1 - nx * nx - ny * ny, .02)); d = np.clip(nx * g[0] + ny * g[1] + nz * g[2], 0, None); amb = .5 + .5 * (ny * .6 + nz * .4); c = col * (d[..., None] * np.array([1.0, .86, .68]) + goksel * amb[..., None] * np.array([.75, .88, 1.1])) * poz
    c = c / (1 + c * .35); return (srgb(c)[::-1] * 255 + .5).astype('u1')
