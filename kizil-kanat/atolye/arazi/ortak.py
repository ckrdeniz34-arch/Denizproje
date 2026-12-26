"""Arazi araçlarının ortak işleri: yollar, gürültü, uzaklık, gölge ve açıklık hesapları. Uzunluklar metre, dizi satırı = z, sütunu = x, hücre ortası (i + .5) * adım - 2048."""
import json, math, os, sys
import numpy as np, numba as nb
from scipy.ndimage import gaussian_filter, map_coordinates
BURASI = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BURASI)); VERI = KOK + '/veri'
CALISMA = os.environ.get('ARAZI_CALISMA', '/tmp/claude-0/s/783266936784/scratchpad/ej/arazi')
CIKTI = os.environ.get('ARAZI_CIKTI', VERI)  # deneme: sonuçlar veri/ yerine buraya yazılır, buradaki dosya veri/ olandan önce okunur
def girdi(f): return f'{CIKTI}/{f}' if os.path.exists(f'{CIKTI}/{f}') else f'{VERI}/{f}'
sys.path.insert(0, KOK + '/atolye')
import kkv  # noqa: E402
YARI = 2048.

def harita(ad): return json.load(open(f'{BURASI}/haritalar/{ad}.json'))
def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def izgara(n): d = 2 * YARI / n; c = (np.arange(n, dtype='f4') + .5) * d - YARI; return c, d
def ornek(H, x, z, sira=1):
    """H'yi dünya noktalarında oku"""
    d = 2 * YARI / H.shape[0]; return map_coordinates(H, [(np.asarray(z) + YARI) / d - .5, (np.asarray(x) + YARI) / d - .5], order=sira, mode='nearest')

@nb.njit(cache=True)
def _hash(x, y, s):
    h = (x * 374761393 + y * 668265263 + s * 2147483647) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff) / 16777215.
@nb.njit(cache=True, parallel=True)
def fbm(X, Z, boy, kat=4, tohum=1, kazanc=.5):
    """değer gürültüsü, -1..1; boy: en iri dalganın metresi"""
    o = np.empty(X.shape, np.float32)
    for i in nb.prange(X.shape[0]):
        for j in range(X.shape[1]):
            v = 0.; a = 1.; t = 0.; f = 1. / boy
            for k in range(kat):
                x = X[i, j] * f + 17.3 * k; z = Z[i, j] * f - 9.1 * k; ix = math.floor(x); iz = math.floor(z); u = x - ix; w = z - iz; u = u * u * u * (u * (u * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10); ix = int(ix); iz = int(iz); s = tohum + k
                q = (_hash(ix, iz, s) * (1 - u) + _hash(ix + 1, iz, s) * u) * (1 - w) + (_hash(ix, iz + 1, s) * (1 - u) + _hash(ix + 1, iz + 1, s) * u) * w
                v += a * (q * 2 - 1); t += a; a *= kazanc; f *= 2.03
            o[i, j] = v / t
    return o

@nb.njit(cache=True, parallel=True)
def gunes_golge(H, d, sx, sy, sz):
    """her hücrede güneşin kesildiği yükseklik ve kesen tepenin uzaklığı"""
    n = H.shape[0]; S = np.full((n, n), -1e6, np.float32); U = np.zeros((n, n), np.float32); L = math.hypot(sx, sz); ux = sx / L; uz = sz / L; tg = sy / L; mx = H.max()
    for i in nb.prange(n):
        for j in range(n):
            m = -1e6; t = 0.; q = 0.
            while True:
                t += 1. if t < 200 else 2.; x = j + ux * t; z = i + uz * t
                if x < 0 or z < 0 or x > n - 1.01 or z > n - 1.01 or mx - t * d * tg < m: break
                a = int(x); b = int(z); fx = x - a; fz = z - b; h = (H[b, a] * (1 - fx) + H[b, a + 1] * fx) * (1 - fz) + (H[b + 1, a] * (1 - fx) + H[b + 1, a + 1] * fx) * fz - t * d * tg
                if h > m: m = h; q = t * d
            S[i, j] = m; U[i, j] = q
    return S, U

@nb.njit(cache=True, parallel=True)
def acik(H, d, yon=16, uzak=900.):
    """göğe açıklık 0-1: ufuk açılarından, kosinüs ağırlıklı (düz ova = 1)"""
    n = H.shape[0]; O = np.zeros((n, n), np.float32)
    for i in nb.prange(n):
        for j in range(n):
            h0 = H[i, j] + .5; s = 0.
            for k in range(yon):
                a = (k + .5) * 2 * math.pi / yon; ux = math.cos(a); uz = math.sin(a); t = 1.; m = 0.
                while t * d < uzak:
                    x = j + ux * t; z = i + uz * t
                    if x < 0 or z < 0 or x > n - 1 or z > n - 1: break
                    e = (H[int(z), int(x)] - h0) / (t * d)
                    if e > m: m = e
                    t = t * 1.14 + .6
                s += 1. / (1. + m * m)  # cos^2(ufuk)
            O[i, j] = s / yon
    return O

@nb.njit(cache=True)
def akis(H, us=1.6):
    """su toplama alanı (hücre sayısı), çok yönlü akış: su alçak komşulara eğimin 'us' kuvvetiyle paylaşılır (tek yönlü akışın cetvel çizgileri olmaz)"""
    n, m = H.shape; A = np.ones(n * m, np.float32); s = np.argsort(-H.ravel()); f = H.ravel(); w = np.empty(8); g = np.empty(8, np.int64)
    for q in s:
        i = q // m; j = q % m; k = 0; top = 0.
        for a in range(-1, 2):
            for c in range(-1, 2):
                if (a or c) and 0 <= i + a < n and 0 <= j + c < m:
                    r = (i + a) * m + j + c; e = f[q] - f[r]
                    if e > 0: e = (e / math.sqrt(a * a + c * c)) ** us; w[k] = e; g[k] = r; top += e; k += 1
        for a in range(k): A[g[a]] += A[q] * w[a] / top
    return A.reshape(n, m)

def tepe_golge(H, d, az=315, alt=40):
    gz, gx = np.gradient(H, d); n = 1 / np.sqrt(1 + gx * gx + gz * gz); az, alt = math.radians(az), math.radians(alt)
    return np.clip((-gx * math.sin(az) * math.cos(alt) + gz * math.cos(az) * math.cos(alt) + math.sin(alt)) * n, 0, 1)
