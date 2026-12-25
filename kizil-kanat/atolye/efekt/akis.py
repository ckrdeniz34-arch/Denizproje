"""Akışkan çözücü: alev, patlama, duman, toz film karelerinin kaynağı (numba, kaymalı ızgara).
Hız kaba ızgarada (n), sıcaklık + yakıt + is ince ızgarada (n * ust) taşınır. Eksenler: x sağ, y yukarı, z derinlik; diziler [x, y, z].
Birim: hız ızgarasında hücre / zaman. Sınırlar eksen başına: 'd' döngülü, 'a' açık (basınç 0), 'k' kapalı duvar, 'ka' altı kapalı üstü açık."""
import math, numpy as np, numba as nb, scipy.fft as sf
from numba import njit, prange
F = np.float32; nb.set_num_threads(3)

@njit(fastmath=True, cache=True)
def _k(x, n, P):  # yer -> iki komşu ve pay. P > 0: P hücrede bir başa döner
    if P > 0:
        x = x - P * math.floor(x / P); i = int(x)
        if i >= P: i = 0; x = F(0)
        j = i + 1
        if j >= n: j = 0
        return i, j, F(x - i)
    if x < 0: x = F(0)
    elif x > n - 1.001: x = F(n - 1.001)
    i = int(x); return i, i + 1, F(x - i)

@njit(fastmath=True, cache=True)
def orn(A, x, y, z, P):  # üç doğrusal örnek
    i, a, u = _k(x, A.shape[0], P); j, b, v = _k(y, A.shape[1], 0); k, c, w = _k(z, A.shape[2], 0); w1 = F(1) - w
    p = (A[i, j, k] * w1 + A[i, j, c] * w) * (F(1) - v) + (A[i, b, k] * w1 + A[i, b, c] * w) * v
    q = (A[a, j, k] * w1 + A[a, j, c] * w) * (F(1) - v) + (A[a, b, k] * w1 + A[a, b, c] * w) * v
    return p * (F(1) - u) + q * u

@njit(fastmath=True, cache=True)
def _iz(U, V, W, x, y, z, dt, P):  # parçacığın dt önceki yeri (orta nokta yöntemi)
    h = F(.5) * dt; h5 = F(.5)
    a = orn(U, x + h5, y, z, P); b = orn(V, x, y + h5, z, P); c = orn(W, x, y, z + h5, P); xm = x - h * a; ym = y - h * b; zm = z - h * c
    a = orn(U, xm + h5, ym, zm, P); b = orn(V, xm, ym + h5, zm, P); c = orn(W, xm, ym, zm + h5, P); return x - dt * a, y - dt * b, z - dt * c

@njit(parallel=True, fastmath=True, cache=True)
def tasi_hiz(A, U, V, W, dt, ox, oy, oz, P, yb, c0, T1, G, O):  # hızın bir bileşeni, MacCormack. c0: dışarıdaki duran havanın bu eksendeki hızı (açık sınırdan giren hava durgun girer; yoksa içeri giren akış kendi kendini hızlandırır). ox oy oz: bileşenin hücre ortasına göre kayması. G: geldiği yer
    nx, ny, nz = A.shape; dt = F(dt); ox = F(ox); oy = F(oy); oz = F(oz)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                x, y, z = _iz(U, V, W, i + ox, j + oy, k + oz, dt, P); x -= ox; y -= oy; z -= oz; G[i, j, k, 0] = x; G[i, j, k, 1] = y; G[i, j, k, 2] = z
                T1[i, j, k] = F(c0) if (P == 0 and (x < 0 or x > nx - 1)) or (y < 0 and yb == 0) or y > ny - 1 or z < 0 or z > nz - 1 else orn(A, x, y, z, P)
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                gx = G[i, j, k, 0]; gy = G[i, j, k, 1]; gz = G[i, j, k, 2]
                if (P == 0 and (gx < 0 or gx > nx - 1)) or (gy < 0 and yb == 0) or gy > ny - 1 or gz < 0 or gz > nz - 1: O[i, j, k] = T1[i, j, k]; continue
                x, y, z = _iz(U, V, W, i + ox, j + oy, k + oz, -dt, P); g = orn(T1, x - ox, y - oy, z - oz, P); d = T1[i, j, k] + F(.5) * (A[i, j, k] - g)
                # sınırla: geldiği yerdeki sekiz komşunun arasında kalsın
                i0, i1, _u = _k(G[i, j, k, 0], nx, P); j0, j1, _v = _k(G[i, j, k, 1], ny, 0); k0, k1, _w = _k(G[i, j, k, 2], nz, 0)
                a = A[i0, j0, k0]; mn = a; mx = a
                for q in (A[i0, j0, k1], A[i0, j1, k0], A[i0, j1, k1], A[i1, j0, k0], A[i1, j0, k1], A[i1, j1, k0], A[i1, j1, k1]):
                    if q < mn: mn = q
                    if q > mx: mx = q
                O[i, j, k] = min(max(d, mn), mx)

@njit(parallel=True, fastmath=True, cache=True)
def _dolu(Q, M, P):  # 8'lik küplerde bir şey var mı; dolu küpün komşuları da hesaba girer
    bx, by, bz = M.shape; N = np.zeros((bx, by, bz), np.uint8); K = Q.shape[3]
    for a in prange(bx):
        for b in range(by):
            for c in range(bz):
                t = 0
                for i in range(a * 8, min(a * 8 + 8, Q.shape[0])):
                    for j in range(b * 8, min(b * 8 + 8, Q.shape[1])):
                        for k in range(c * 8, min(c * 8 + 8, Q.shape[2])):
                            if Q[i, j, k, 0] > 2e-4 or Q[i, j, k, 1] > 2e-4 or Q[i, j, k, 2] > 2e-4: t = 1; break
                        if t: break
                    if t: break
                N[a, b, c] = t
    for a in prange(bx):
        for b in range(by):
            for c in range(bz):
                t = 0
                for d in range(-1, 2):
                    i = np.int64(a) + d
                    if P: i = i % bx
                    elif i < 0 or i >= bx: continue
                    for e in range(max(b - 1, 0), min(b + 2, by)):
                        for f in range(max(c - 1, 0), min(c + 2, bz)): t |= N[i, e, f]
                M[a, b, c] = t

@njit(parallel=True, fastmath=True, cache=True)
def tasi_sk(Q, U, V, W, dt, r, P, yb, M, T1, G, O, gur, gk, gz):  # ince ızgaradaki alanlar; r: ince / kaba oranı, P: ince ızgaranın döngüsü. gur: ince girdap (64^3 x 3), gk gücü, gz kayması
    nx, ny, nz, K = Q.shape; dt = F(dt); s = F(1. / r); PL = P // r; h5 = F(.5); g1 = int(gz) & 63; g2 = int(gz * .7) & 63; gk = F(gk)
    for i in prange(nx):
        for j in range(ny):
            for bk in range(0, nz, 8):
                if not M[i >> 3, j >> 3, bk >> 3]:
                    T1[i, j, bk:bk + 8] = F(0); continue
                for k in range(bk, min(bk + 8, nz)):
                    X = (i + h5) * s - h5; Y = (j + h5) * s - h5; Z = (k + h5) * s - h5; x, y, z = _iz(U, V, W, X, Y, Z, dt, PL)
                    if gk > 0:
                        h2 = (x - X) * (x - X) + (y - Y) * (y - Y) + (z - Z) * (z - Z); g = gk * F(math.sqrt(h2)); a = (i + g1) & 63; b = (j + g2) & 63; c = k & 63; x += g * gur[a, b, c, 0]; y += g * gur[a, b, c, 1]; z += g * gur[a, b, c, 2]
                    x = (x + h5) * r - h5; y = (y + h5) * r - h5; z = (z + h5) * r - h5; G[i, j, k, 0] = x; G[i, j, k, 1] = y; G[i, j, k, 2] = z
                    if (P == 0 and (x < 0 or x > nx - 1)) or (y < 0 and yb == 0) or y > ny - 1 or z < 0 or z > nz - 1:  # dışarıdan temiz hava gelir
                        for m in range(K): T1[i, j, k, m] = F(0)
                        continue
                    i0, i1, u = _k(x, nx, P); j0, j1, v = _k(y, ny, 0); k0, k1, w = _k(z, nz, 0); u1 = F(1) - u; v1 = F(1) - v; w1 = F(1) - w
                    for m in range(K): T1[i, j, k, m] = u1 * (v1 * (w1 * Q[i0, j0, k0, m] + w * Q[i0, j0, k1, m]) + v * (w1 * Q[i0, j1, k0, m] + w * Q[i0, j1, k1, m])) + u * (v1 * (w1 * Q[i1, j0, k0, m] + w * Q[i1, j0, k1, m]) + v * (w1 * Q[i1, j1, k0, m] + w * Q[i1, j1, k1, m]))
    for i in prange(nx):
        for j in range(ny):
            for bk in range(0, nz, 8):
                if not M[i >> 3, j >> 3, bk >> 3]:
                    O[i, j, bk:bk + 8] = F(0); continue
                for k in range(bk, min(bk + 8, nz)):
                    if Q[i, j, k, 0] + Q[i, j, k, 2] + T1[i, j, k, 0] + T1[i, j, k, 2] < 1e-5:
                        for m in range(K): O[i, j, k, m] = T1[i, j, k, m]
                        continue
                    x, y, z = _iz(U, V, W, (i + h5) * s - h5, (j + h5) * s - h5, (k + h5) * s - h5, -dt, PL); x = (x + h5) * r - h5; y = (y + h5) * r - h5; z = (z + h5) * r - h5
                    i0, i1, u = _k(x, nx, P); j0, j1, v = _k(y, ny, 0); k0, k1, w = _k(z, nz, 0); u1 = F(1) - u; v1 = F(1) - v; w1 = F(1) - w
                    a0, a1, _u = _k(G[i, j, k, 0], nx, P); b0, b1, _v = _k(G[i, j, k, 1], ny, 0); c0, c1, _w = _k(G[i, j, k, 2], nz, 0)
                    for m in range(K):
                        g = u1 * (v1 * (w1 * T1[i0, j0, k0, m] + w * T1[i0, j0, k1, m]) + v * (w1 * T1[i0, j1, k0, m] + w * T1[i0, j1, k1, m])) + u * (v1 * (w1 * T1[i1, j0, k0, m] + w * T1[i1, j0, k1, m]) + v * (w1 * T1[i1, j1, k0, m] + w * T1[i1, j1, k1, m]))
                        d = T1[i, j, k, m] + h5 * (Q[i, j, k, m] - g); mn = Q[a0, b0, c0, m]; mx = mn
                        for q in (Q[a0, b0, c1, m], Q[a0, b1, c0, m], Q[a0, b1, c1, m], Q[a1, b0, c0, m], Q[a1, b0, c1, m], Q[a1, b1, c0, m], Q[a1, b1, c1, m]):
                            if q < mn: mn = q
                            if q > mx: mx = q
                        O[i, j, k, m] = min(max(d, mn), mx)

@njit(parallel=True, fastmath=True, cache=True)
def _diverjans(U, V, W, D, o):
    nx, ny, nz = D.shape
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz): o[i, j, k] = U[i + 1, j, k] - U[i, j, k] + V[i, j + 1, k] - V[i, j, k] + W[i, j, k + 1] - W[i, j, k] - D[i, j, k]

@njit(parallel=True, fastmath=True, cache=True)
def _egim(U, V, W, p, bx0, bx1, by0, by1, bz0, bz1):  # b..: 0 duvar, 1 açık, 2 döngülü
    nx, ny, nz = p.shape
    for i in prange(nx + 1):
        for j in range(ny):
            for k in range(nz):
                if i == 0: d = F(0) if bx0 == 0 else (F(2) * p[0, j, k] if bx0 == 1 else p[0, j, k] - p[nx - 1, j, k])
                elif i == nx: d = F(0) if bx1 == 0 else (F(-2) * p[nx - 1, j, k] if bx1 == 1 else p[0, j, k] - p[nx - 1, j, k])
                else: d = p[i, j, k] - p[i - 1, j, k]
                if (i == 0 and bx0 == 0) or (i == nx and bx1 == 0): U[i, j, k] = F(0)
                else: U[i, j, k] -= d
    for i in prange(nx):
        for j in range(ny + 1):
            for k in range(nz):
                if j == 0:
                    if by0 == 0: V[i, j, k] = F(0)
                    else: V[i, j, k] -= F(2) * p[i, 0, k]
                elif j == ny:
                    if by1 == 0: V[i, j, k] = F(0)
                    else: V[i, j, k] += F(2) * p[i, ny - 1, k]
                else: V[i, j, k] -= p[i, j, k] - p[i, j - 1, k]
        for j in range(ny):
            for k in range(nz + 1):
                if k == 0:
                    if bz0 == 0: W[i, j, k] = F(0)
                    else: W[i, j, k] -= F(2) * p[i, j, 0]
                elif k == nz:
                    if bz1 == 0: W[i, j, k] = F(0)
                    else: W[i, j, k] += F(2) * p[i, j, nz - 1]
                else: W[i, j, k] -= p[i, j, k] - p[i, j, k - 1]

@njit(parallel=True, fastmath=True, cache=True)
def _girdap(U, V, W, eps, dt, O, C, P):  # girdap güçlendirme: ızgaranın yuttuğu ince dönmeyi geri verir
    nx, ny, nz = C.shape[:3]; h = F(.5)
    for i in prange(nx):
        ia = i - 1 if i > 0 else (nx - 1 if P > 0 else 0); ib = i + 1 if i < nx - 1 else (0 if P > 0 else nx - 1)
        for j in range(ny):
            ja = max(j - 1, 0); jb = min(j + 1, ny - 1)
            for k in range(nz):
                ka = max(k - 1, 0); kb = min(k + 1, nz - 1)
                wy = (W[i, jb, k] + W[i, jb, k + 1] - W[i, ja, k] - W[i, ja, k + 1]); vz = (V[i, j, kb] + V[i, j + 1, kb] - V[i, j, ka] - V[i, j + 1, ka])
                uz = (U[i, j, kb] + U[i + 1, j, kb] - U[i, j, ka] - U[i + 1, j, ka]); wx = (W[ib, j, k] + W[ib, j, k + 1] - W[ia, j, k] - W[ia, j, k + 1])
                vx = (V[ib, j, k] + V[ib, j + 1, k] - V[ia, j, k] - V[ia, j + 1, k]); uy = (U[i, jb, k] + U[i + 1, jb, k] - U[i, ja, k] - U[i + 1, ja, k])
                a = (wy - vz) * F(.25); b = (uz - wx) * F(.25); c = (vx - uy) * F(.25); O[i, j, k, 0] = a; O[i, j, k, 1] = b; O[i, j, k, 2] = c; O[i, j, k, 3] = F(math.sqrt(a * a + b * b + c * c))
    e = F(eps * dt)
    for i in prange(nx):
        ia = i - 1 if i > 0 else (nx - 1 if P > 0 else 0); ib = i + 1 if i < nx - 1 else (0 if P > 0 else nx - 1)
        for j in range(ny):
            ja = max(j - 1, 0); jb = min(j + 1, ny - 1)
            for k in range(nz):
                ka = max(k - 1, 0); kb = min(k + 1, nz - 1); gx = O[ib, j, k, 3] - O[ia, j, k, 3]; gy = O[i, jb, k, 3] - O[i, ja, k, 3]; gz = O[i, j, kb, 3] - O[i, j, ka, 3]; m = F(1) / (F(math.sqrt(gx * gx + gy * gy + gz * gz)) + F(1e-4)); gx *= m; gy *= m; gz *= m
                a = O[i, j, k, 0]; b = O[i, j, k, 1]; c = O[i, j, k, 2]; C[i, j, k, 0] = e * (gy * c - gz * b); C[i, j, k, 1] = e * (gz * a - gx * c); C[i, j, k, 2] = e * (gx * b - gy * a)
    for q in prange(nx + 1):
        i = np.int64(q); i0 = i - 1 if i > 0 else (nx - 1 if P > 0 else 0); i1 = i if i < nx else (0 if P > 0 else nx - 1)
        for j in range(ny):
            for k in range(nz): U[i, j, k] += h * (C[i0, j, k, 0] + C[i1, j, k, 0])
    for i in prange(nx):
        for j in range(1, ny):
            for k in range(nz): V[i, j, k] += h * (C[i, j - 1, k, 1] + C[i, j, k, 1])
        for j in range(ny):
            for k in range(1, nz): W[i, j, k] += h * (C[i, j, k - 1, 2] + C[i, j, k, 2])

@njit(parallel=True, fastmath=True, cache=True)
def _indir(Q, r, B, m):  # ince alanın kaba ızgaradaki ortalaması
    nx, ny, nz = B.shape; s = F(1. / (r * r * r))
    for i in prange(nx):
        for j in range(ny):
            for k in range(nz):
                t = F(0)
                for a in range(r):
                    for b in range(r):
                        for c in range(r): t += Q[i * r + a, j * r + b, k * r + c, m]
                B[i, j, k] = t * s

@njit(parallel=True, fastmath=True, cache=True)
def _yanma(Q, M, dt, tut, hiz, isi, is_, sogu, sogu0, sicak, D, r, gen, Do, hava):  # yakıt yanar: ısı, is, genleşme; ışıma ile soğuma
    nx, ny, nz, K = Q.shape; dt = F(dt); s = F(1. / (r * r * r))
    for I in prange(D.shape[0]):
        for J in range(D.shape[1]):
            for L in range(D.shape[2]):
                t = F(0)
                if not M[(I * r) >> 3, (J * r) >> 3, (L * r) >> 3]: D[I, J, L] = F(0); continue
                for a in range(r):
                    for b in range(r):
                        for c in range(r):
                            i = I * r + a; j = J * r + b; k = L * r + c; T = Q[i, j, k, 0]; Y = Q[i, j, k, 1]; y = F(0)
                            if Y > 1e-4 and T > tut:
                                y = min(Y, F(hiz) * dt * (F(.25) + T) * (F(1) - F(hava) * min(Y, F(1)))); Y -= y;  # hava: havayla karışmamış yakıt yanamaz (0-1)
                                T += F(isi) * y; Q[i, j, k, 1] = Y; Q[i, j, k, 2] += F(is_) * y; t += y
                            if T > 0:
                                q = T / F(sicak); T -= dt * (F(sogu) * q * q * q * q + F(sogu0) * T); Q[i, j, k, 0] = max(T, F(0))
                D[I, J, L] = t * s * F(gen) / dt * Do

@njit(parallel=True, fastmath=True, cache=True)
def _seyrelt(Q, M, D, dt, r, P):  # genleşen gaz seyrelir: yakıt ve is azalır, sıcaklık kalır
    nx, ny, nz, K = Q.shape; s = F(1. / r); dt = F(dt); h5 = F(.5)
    for i in prange(nx):
        for j in range(ny):
            for bk in range(0, nz, 8):
                if not M[i >> 3, j >> 3, bk >> 3]: continue
                for k in range(bk, min(bk + 8, nz)):
                    d = orn(D, (i + h5) * s - h5, (j + h5) * s - h5, (k + h5) * s - h5, P)
                    if d > 1e-6: e = F(math.exp(-d * dt)); Q[i, j, k, 1] *= e; Q[i, j, k, 2] *= e

class Akis:
    def __init__(s, n, ust=2, sinir=('a', 'a', 'a'), alan=3, tohum=1, sunger=(6, .35)):
        s.sunger = sunger; s._sg = None; s.cevre = [0., 0., 0.]  # cevre: pencere kaydıkça duran havanın görünen hızı
        s.n = nx, ny, nz = n; s.r = ust; s.sinir = sinir; s.P = nx if sinir[0] == 'd' else 0; s.t = 0.
        s.U = np.zeros((nx + 1, ny, nz), F); s.V = np.zeros((nx, ny + 1, nz), F); s.W = np.zeros((nx, ny, nz + 1), F); s.D = np.zeros(n, F)
        s.Q = np.zeros((nx * ust, ny * ust, nz * ust, alan), F); s._q1 = np.zeros_like(s.Q); s._q2 = np.zeros_like(s.Q); s._o = np.zeros((nx, ny, nz, 4), F); s._c = np.zeros((nx, ny, nz, 3), F); s._b = np.zeros(n, F); s._gy = np.zeros(s.Q.shape[:3] + (3,), F); s._m = np.zeros(tuple((m * ust + 7) // 8 for m in n), np.uint8)
        s.b = [dict(d=(2, 2), a=(1, 1), k=(0, 0), ka=(0, 1))[q] for q in sinir]; e = []
        for N, q in zip(n, sinir):
            k = np.arange(N); w = dict(d=2 * np.pi * np.where(k <= N // 2, k, k - N) / N, a=np.pi * (k + 1) / N, k=np.pi * k / N, ka=np.pi * (k + .5) / N)[q]; e.append(2 - 2 * np.cos(w))
        s.oz = e; s.gur = girdap_gurultusu(64, tohum); s.gk = 0.; s.rng = np.random.default_rng(tohum)
    def _don(s, a, ters):  # her eksende sınırına uygun kosinüs / sinüs dönüşümü
        for i, q in enumerate(s.sinir):
            if q == 'd': continue
            f = {'a': (sf.idst if ters else sf.dst), 'k': (sf.idct if ters else sf.dct), 'ka': (sf.idct if ters else sf.dct)}[q]; a = f(a, type=4 if q == 'ka' else 2, axis=i, norm='ortho', workers=3, overwrite_x=True)
        return a
    def izdusum(s):  # sıkışmazlık: basıncı çöz, hızdan çıkar
        d = s._b; _diverjans(s.U, s.V, s.W, s.D, d); a = s._don(d.copy(), False); e = s.oz
        if s.sinir[0] == 'd':
            a = sf.rfft(a, axis=0, workers=3); L = (e[0][:a.shape[0]][:, None, None] + e[1][None, :, None] + e[2][None, None, :]).astype(F)
        else: L = (e[0][:, None, None] + e[1][None, :, None] + e[2][None, None, :]).astype(F)
        if L.flat[0] < 1e-9: L.flat[0] = 1; a[0, 0, 0] = 0
        a = a / -L
        if s.sinir[0] == 'd': a = sf.irfft(a, n=s.n[0], axis=0, workers=3)
        p = s._don(a.astype(F), True); b = s.b; _egim(s.U, s.V, s.W, np.ascontiguousarray(p), b[0][0], b[0][1], b[1][0], b[1][1], b[2][0], b[2][1])
    def adim(s, dt, kaldirma=0., agirlik=0., girdap=0., yanma=None, surtunme=0.):
        r, P = s.r, s.P; U, V, W = s.U, s.V, s.W
        # alanlar
        _dolu(s.Q, s._m, P); tasi_sk(s.Q, U, V, W, dt, r, P * r, 1 if s.b[1][0] == 0 else 0, s._m, s._q1, s._gy, s._q2, s.gur, s.gk, s.t * .9 % 64); s.Q, s._q2 = s._q2, s.Q
        # hız
        T = [np.empty_like(U), np.empty_like(V), np.empty_like(W)]; O = [np.empty_like(U), np.empty_like(V), np.empty_like(W)]
        yb = 1 if s.b[1][0] == 0 else 0
        for A, t, o, k, c in ((U, T[0], O[0], (-.5, 0, 0), s.cevre[0]), (V, T[1], O[1], (0, -.5, 0), s.cevre[1]), (W, T[2], O[2], (0, 0, -.5), s.cevre[2])): tasi_hiz(A, U, V, W, dt, *k, P, yb, c, t, np.empty(A.shape + (3,), F), o)
        s.U, s.V, s.W = O
        if P: s.U[-1] = s.U[0]
        if surtunme:
            k = F(math.exp(-surtunme * dt))
            for A, c in zip((s.U, s.V, s.W), s.cevre): A *= k; A += F(c) * (1 - k)
        if yanma: _yanma(s.Q, s._m, dt, yanma.get('tut', .15), yanma.get('hiz', 1.), yanma.get('isi', 1.), yanma.get('is', .5), yanma.get('sogu', .5), yanma.get('sogu0', .0), yanma.get('sicak', 1.), s.D, r, yanma.get('gen', 0.), F(1), yanma.get('hava', 0.))
        if yanma and yanma.get('gen', 0.): _seyrelt(s.Q, s._m, s.D, dt, r, P)
        if kaldirma or agirlik:
            b = np.empty(s.n, F); _indir(s.Q, r, b, 0); f = kaldirma * dt * b
            if agirlik: _indir(s.Q, r, b, 2); f -= agirlik * dt * b
            s.V[:, 1:-1] += .5 * (f[:, 1:] + f[:, :-1])
        if girdap: _girdap(s.U, s.V, s.W, girdap, dt, s._o, s._c, P)
        if s.sunger: s._sunger(dt)
        s.izdusum(); s.t += dt
    def _sunger(s, dt):  # açık kenarlarda sünger: dışarı çıkan girdap geri dönüp büyümesin, resim kenarında kesik görünmesin. sunger: (kalınlık hücre, güç)
        if s._sg is None:
            m, g = s.sunger; s._sg = []
            for i, q in enumerate(s.sinir):
                N = s.n[i]; x = np.arange(N) + .5; d = np.full(N, 1e9)
                if q in 'a': d = np.minimum(x, N - x)
                if q == 'ka': d = N - x
                f = lambda d: (np.clip(1 - d / m, 0, 1) ** 2 * g).astype(np.float64); xi = (np.arange(N * s.r) + .5) / s.r; di = np.full(N * s.r, 1e9)
                if q == 'a': di = np.minimum(xi, N - xi)
                if q == 'ka': di = N - xi
                s._sg.append((f(d), f(di) * .6))
        b = [(-1, 1, 1), (1, -1, 1), (1, 1, -1)]
        for i in range(3):
            if s.sinir[i] == 'd': continue
            h, q = (np.exp(-x * dt).astype(F) for x in s._sg[i]); h = h.reshape(b[i])
            for A, c in zip((s.U, s.V, s.W), s.cevre): L = [slice(None)] * 3; L[i] = slice(0, s.n[i]); A[tuple(L)] = A[tuple(L)] * h + F(c) * (1 - h)
            s.Q *= q.reshape(b[i] + (1,))
    def kaydir(s, vx=0., vy=0., vz=0.): s.U += F(vx); s.V += F(vy); s.W += F(vz); s.cevre = [s.cevre[0] + vx, s.cevre[1] + vy, s.cevre[2] + vz]  # bakılan pencere akışla birlikte gitsin
    def enhiz(s): return float(max(np.abs(s.U).max(), np.abs(s.V).max(), np.abs(s.W).max()))

def girdap_gurultusu(N, tohum=1, dalga=(5., 13.)):  # döngülü, ıraksamasız ince gürültü (N^3 x 3), ortalama büyüklüğü 1. dalga: hücre cinsinden dalga boyu aralığı
    r = np.random.default_rng(tohum + 99); k = np.fft.fftfreq(N) ; kx, ky, kz = np.meshgrid(k, k, np.fft.rfftfreq(N), indexing='ij'); m = np.sqrt(kx * kx + ky * ky + kz * kz); s = ((m > 1 / dalga[1]) & (m < 1 / dalga[0])) * np.where(m > 0, m, 1) ** (-1.8)
    A = [np.fft.rfftn(r.standard_normal((N, N, N))) * s for _ in range(3)]; i2 = 2j * np.pi; c = [i2 * (ky * A[2] - kz * A[1]), i2 * (kz * A[0] - kx * A[2]), i2 * (kx * A[1] - ky * A[0])]; g = np.stack([np.fft.irfftn(a, s=(N, N, N), axes=(0, 1, 2)) for a in c], -1); return (g / np.sqrt((g ** 2).sum(-1).mean())).astype(F)

def gurultu3(n, dalga, tohum=0, us=-1.7, doner=(False, False, False)):  # n boyunda düzgün rasgele alan, ortalama 0, sapma 1. dalga: en büyük dalga boyu (hücre), us: genliğin dalga sayısıyla azalışı
    r = np.random.default_rng(tohum); N = [m if d else int(m * 1.0) for m, d in zip(n, doner)]; f = [np.fft.fftfreq(m) for m in N[:2]] + [np.fft.rfftfreq(N[2])]; kx, ky, kz = np.meshgrid(*f, indexing='ij'); m = np.sqrt(kx * kx + ky * ky + kz * kz); s = np.where(m >= 1 / dalga, np.where(m > 0, m, 1) ** (us - 1.), 0)
    g = sf.irfftn(sf.rfftn(r.standard_normal(N).astype(F), workers=3) * s, s=N, workers=3); return ((g - g.mean()) / g.std()).astype(F)
