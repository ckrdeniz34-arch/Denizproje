"""Benzetim alanlarından film karesi: örtü, ısı (ortalama parlaklık), dört yönden ışık, hız vektörü. Dik izdüşüm, göz +z'de."""
import numpy as np, math, cv2
from numba import njit, prange
F = np.float32

@njit(parallel=True, fastmath=True, cache=True)
def _kap(Q, ks, kf, t0, t1, e0, e1, K, A):  # sönme (K) ve alev payı (A) alanları
    nx, ny, nz = Q.shape[:3]
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                T = Q[i, j, k, 0]; x = min(max((T - F(t0)) / F(t1 - t0), F(0)), F(1)); a = F(kf) * x * x * (F(3) - F(2) * x); A[i, j, k] = a; S = max(Q[i, j, k, 2], F(0))
                if e1 > 0: x = min(max((S - F(e0)) / F(e1 - e0), F(0)), F(1)); S *= x * x * (F(3) - F(2) * x)
                K[i, j, k] = a + F(ks) * S

@njit(parallel=True, fastmath=True, cache=True)
def _yari(K, o):  # her eksende ikiye indir
    nx, ny, nz = o.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                a = 2 * i; b = 2 * j; c = 2 * k; o[i, j, k] = F(.125) * (K[a, b, c] + K[a + 1, b, c] + K[a, b + 1, c] + K[a, b, c + 1] + K[a + 1, b + 1, c] + K[a + 1, b, c + 1] + K[a, b + 1, c + 1] + K[a + 1, b + 1, c + 1])

@njit(parallel=True, fastmath=True, cache=True)
def _golge(K, G, h):  # G[..., 0..3]: sağdan, soldan, üstten, alttan gelen ışığın yoldaki toplam sönmesi (hücre ortasına kadar)
    nx, ny, nz = K.shape
    for k in prange(nz):
        for j in range(ny):
            t = F(0)
            for i in range(nx - 1, -1, -1): d = K[i, j, k] * h; G[i, j, k, 0] = t + d * F(.5); t += d
            t = F(0)
            for i in range(nx): d = K[i, j, k] * h; G[i, j, k, 1] = t + d * F(.5); t += d
        for i in range(nx):
            t = F(0)
            for j in range(ny - 1, -1, -1): d = K[i, j, k] * h; G[i, j, k, 2] = t + d * F(.5); t += d
            t = F(0)
            for j in range(ny): d = K[i, j, k] * h; G[i, j, k, 3] = t + d * F(.5); t += d

@njit(fastmath=True, cache=True)
def _coklu(t):  # çoklu saçılma yaklaşımı: ışık derine yumuşayarak iner
    return F(.62) * F(math.exp(-t * F(1.1))) + F(.27) * F(math.exp(-t * F(.30))) + F(.11) * F(math.exp(-t * F(.07)))

@njit(parallel=True, fastmath=True, cache=True)
def _bak(Q, K, A, h, us, O):  # ince ızgara. O: örtü, ışınım
    nx, ny, nz = K.shape
    for i in prange(nx):
        for j in range(ny):
            e = F(0); g = F(1)
            for k in range(nz - 1, -1, -1):
                kk = K[i, j, k]
                if kk < 1e-5: continue
                t = F(math.exp(-kk * h)); s = g * (F(1) - t); e += s * A[i, j, k] / kk * F(math.pow(max(Q[i, j, k, 0], F(0)), us)); g *= t
                if g < .003: break
            O[i, j, 0] = F(1) - g; O[i, j, 1] = e

@njit(parallel=True, fastmath=True, cache=True)
def _bak2(H, G, U, V, W, h, r, O):  # yarı ızgara: O: örtü, R L T B, hız x y, ağırlık. r: yarı ızgaradan hız ızgarasına oran
    nx, ny, nz = H.shape; mx, my, mz = U.shape[0] - 1, V.shape[1] - 1, W.shape[2] - 1
    for i in prange(nx):
        for j in range(ny):
            a0 = F(0); a1 = F(0); a2 = F(0); a3 = F(0); ax = F(0); ay = F(0); aw = F(0); g = F(1); x = min(int((i + .5) * r), mx - 1); y = min(int((j + .5) * r), my - 1)
            for k in range(nz - 1, -1, -1):
                kk = H[i, j, k]
                if kk < 1e-5: continue
                t = F(math.exp(-kk * h)); s = g * (F(1) - t); a0 += s * _coklu(G[i, j, k, 0]); a1 += s * _coklu(G[i, j, k, 1]); a2 += s * _coklu(G[i, j, k, 2]); a3 += s * _coklu(G[i, j, k, 3])
                z = min(int((k + .5) * r), mz - 1); ax += s * F(.5) * (U[x, y, z] + U[x + 1, y, z]); ay += s * F(.5) * (V[x, y, z] + V[x, y + 1, z]); aw += s; g *= t
                if g < .003: break
            O[i, j, 0] = F(1) - g; O[i, j, 1] = a0; O[i, j, 2] = a1; O[i, j, 3] = a2; O[i, j, 4] = a3; O[i, j, 5] = ax; O[i, j, 6] = ay; O[i, j, 7] = aw

def cek(ak, ks=30., kf=12., t0=.12, t1=.6, us=4., eksen='z', esik=None):
    """ak: Akis. Döner: (yükseklik, en, 9) dizi, satır 0 üstte; kanallar: örtü, ışınım (ön çarpılmış), R L T B (ön çarpılmış), hız x y (ön çarpılmış, hücre/zaman, y yukarı), ağırlık. esik: (a, b) dumanın seyrek kenarını keser, topaklar keskin kalır (en yoğun yere göre pay)"""
    Q, U, V, W = ak.Q, ak.U, ak.V, ak.W
    if eksen == 'x':  # akış ekseni boyunca bak: sağ = z, yukarı = y, derinlik = x
        Q = np.ascontiguousarray(Q.transpose(2, 1, 0, 3)); U, V, W = np.ascontiguousarray(W.transpose(2, 1, 0)), np.ascontiguousarray(V.transpose(2, 1, 0)), np.ascontiguousarray(U.transpose(2, 1, 0))
    n = Q.shape[:3]; K = np.empty(n, F); A = np.empty(n, F); e = Q[::3, ::3, ::3, 2]; e = float(np.percentile(e[e > 1e-3], 97)) if (e > 1e-3).any() else 1.; _kap(Q, ks, kf, t0, t1, esik[0] * e if esik else 0., esik[1] * e if esik else 0., K, A); H = np.empty(tuple(m // 2 for m in n), F); _yari(K, H); h = F(1. / n[1]); G = np.empty(H.shape + (4,), F); _golge(H, G, F(2) * h)
    O = np.empty(n[:2] + (2,), F); _bak(Q, K, A, h, us, O); P = np.empty(H.shape[:2] + (8,), F); _bak2(H, G, U, V, W, F(2) * h, 2. / ak.r, P)
    b = np.concatenate([cv2.resize(P[..., :4], (n[1], n[0]), interpolation=cv2.INTER_LINEAR), cv2.resize(P[..., 4:], (n[1], n[0]), interpolation=cv2.INTER_LINEAR)], -1); q = O[..., :1] / np.maximum(b[..., :1], 1e-4); q = np.where(b[..., :1] > 1e-4, np.minimum(q, 40.), 0); return np.concatenate([O, b[..., 1:] * q], -1).transpose(1, 0, 2)[::-1].copy()

def agx(v, doy=1.32):  # oyunun ton eğrisi (js/10-cizer.js mSon)
    A = np.array([[.842479062253094, .0423282422610123, .0423756549057051], [.0784335999999992, .878468636469772, .0784336], [.0792237451477643, .0791661274605434, .879142973793104]]).T; B = np.array([[1.19687900512017, -.0528968517574562, -.0529716355144438], [-.0980208811401368, 1.15190312990417, -.0980434501171241], [-.0990297440797205, -.0989611768448433, 1.15107367264116]]).T
    v = v @ A.T; v = np.clip((np.log2(np.maximum(v, 1e-10)) + 12.47393) / 16.5, 0, 1); a = v * v; b = a * a; v = 15.5 * b * a - 40.14 * b * v + 31.96 * b - 6.868 * a * v + .4298 * a + .1191 * v - .00232; l = (v @ [.2126, .7152, .0722])[..., None]; v = l + (np.maximum(v, 0) ** 1.18 - l) * doy; return np.clip(v @ B.T, 0, 1)

def alev_renk(m, kaz=1.):  # ortalama parlaklık (0-1) -> doğrusal ışık. Kenar koyu kızıl, gövde turuncu, öz sarı beyaz
    m = np.clip(m * kaz, 0, 2)[..., None]; return np.concatenate([16. * m ** 1.25, 7.2 * m ** 2.05, 2.1 * m ** 3.6], -1)

def boya(O, isik=(1, 0, .45, .05), gunes=(4.7, 2.8, 1.3), gok=(.32, .36, .45), is_=.10, kaz=1., zemin=(.35, .24, .16), alfa=1.):  # deneme görüntüsü: O'nun kanallarını oyundaki gibi renge çevirir
    a = np.clip(O[..., 0], 1e-4, 1); m = O[..., 1] / a; L = (O[..., 2:6] / a[..., None]) @ np.array(isik, F); amb = (O[..., 2:6] / a[..., None]).mean(-1); c = alev_renk(m, kaz) + is_ * (L[..., None] * np.array(gunes) + amb[..., None] * np.array(gok)); a = a[..., None] * alfa; return c * a + np.array(zemin) * (1 - a)

def pano(kareler, sut=8, **k):  # kareleri yan yana diz, 8 bit BGR
    kareler = [agx(boya(o, **k) * 1.05) for o in kareler]; h, w = kareler[0].shape[:2]; s = -(-len(kareler) // sut); P = np.zeros((s * h, sut * w, 3), F)
    for i, c in enumerate(kareler): P[i // sut * h:i // sut * h + h, i % sut * w:i % sut * w + w] = c
    return (P[..., ::-1] * 255 + .5).astype('u1')
