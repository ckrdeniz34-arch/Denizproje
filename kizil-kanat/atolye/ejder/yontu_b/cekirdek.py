"""Derlenen çekirdekler (numba): hacim, yüzey ağı, yumuşatma, fırça uzaklığı. Az değişir ki önbellek geçerli kalsın."""
import numpy as np, numba as nb
nb.set_num_threads(3)
@nb.njit(inline='always', fastmath=True)
def smin(a, b, k):
    if k <= 0: return a if a < b else b
    h = k - abs(a - b)
    m = a if a < b else b
    return m - h * h * .25 / k if h > 0 else m
@nb.njit(parallel=True, fastmath=True, cache=True)
def _dilim(D, x0, y0, h, PX, PY, FC, M_):
    nz, ny, nx = D.shape; M = PX.shape[1]
    for k in nb.prange(nz):
        px = PX[k]; py = PY[k]; fc = FC[k]
        for j in range(ny):
            y = y0 + j * h
            for i in range(nx):
                if not M_[k >> 2, j >> 2, i >> 2]: continue
                x = abs(x0 + i * h); en = 1e18; c = 0; f = 1.
                for s in range(M - 1):
                    ax = px[s]; ay = py[s]; bx = px[s + 1] - ax; by = py[s + 1] - ay; qx = x - ax; qy = y - ay
                    l2 = bx * bx + by * by
                    t = (qx * bx + qy * by) / l2 if l2 > 1e-14 else 0.
                    t = 0. if t < 0 else (1. if t > 1 else t)
                    ex = qx - t * bx; ey = qy - t * by; e = ex * ex + ey * ey
                    if e < en: en = e; f = fc[s] + (fc[s + 1] - fc[s]) * t
                    if (ay > y) != (ay + by > y):
                        if ax + bx * (y - ay) / by > x: c ^= 1
                d = np.sqrt(en) * f
                D[k, j, i] = -d if c else d
@nb.njit(parallel=True, fastmath=True, cache=True)
def _kas(D, x0, y0, z0, h, C, W, N, G, K, BK, kar, oy, isl, ay, i0, i1, j0, j1, k0, k1, ust, M_, kp):
    m = len(C); rm2 = (max(G.max(), K.max()) * 1.15 + kar + 2.5 * h + 2. * np.sqrt(((C[1] - C[0]) ** 2).sum())) ** 2
    for kz in nb.prange(k0, k1):
        z = z0 + kz * h
        for jy in range(j0, j1):
            y = y0 + jy * h
            for ix in range(i0, i1):
                if not M_[kz >> 2, jy >> 2, ix >> 2] or (isl > 0 and D[kz, jy, ix] < -(kar * .3 + .05)): continue  # uzak ya da zaten içeride
                x = abs(x0 + ix * h) * ay
                en = 1e18; bs = 0; bt = 0.
                for s in range(0, m, 4):
                    e = (x - C[s, 0]) ** 2 + (y - C[s, 1]) ** 2 + (z - C[s, 2]) ** 2
                    if e < en: en = e; bs = s
                if en > rm2: continue
                en = 1e18; s0 = max(0, bs - 4); s1 = min(m - 1, bs + 4)
                for s in range(s0, s1):
                    bx = C[s + 1, 0] - C[s, 0]; by = C[s + 1, 1] - C[s, 1]; bz = C[s + 1, 2] - C[s, 2]
                    qx = x - C[s, 0]; qy = y - C[s, 1]; qz = z - C[s, 2]
                    t = (qx * bx + qy * by + qz * bz) / (bx * bx + by * by + bz * bz)
                    t = 0. if t < 0 else (1. if t > 1 else t)
                    ex = qx - t * bx; ey = qy - t * by; ez = qz - t * bz; e = ex * ex + ey * ey + ez * ez
                    if e < en: en = e; bs = s; bt = t
                s = bs; t = bt; u = 1 - t
                qx = x - (C[s, 0] * u + C[s + 1, 0] * t); qy = y - (C[s, 1] * u + C[s + 1, 1] * t); qz = z - (C[s, 2] * u + C[s + 1, 2] * t)
                wx = W[s, 0] * u + W[s + 1, 0] * t; wy = W[s, 1] * u + W[s + 1, 1] * t; wz = W[s, 2] * u + W[s + 1, 2] * t
                nx = N[s, 0] * u + N[s + 1, 0] * t; ny = N[s, 1] * u + N[s + 1, 1] * t; nz = N[s, 2] * u + N[s + 1, 2] * t
                g = G[s] * u + G[s + 1] * t; q = K[s] * u + K[s + 1] * t
                a = (qx * wx + qy * wy + qz * wz); b = (qx * nx + qy * ny + qz * nz); c2 = (en - a * a - b * b) / (kp * kp); c2 = c2 if c2 > 0 else 0.; aq = min(abs(a), 1.3 * g); b += (BK[s] * u + BK[s + 1] * t) * aq * aq
                if ust != 2.:  # kare kesite yakın demetler
                    aa = abs(a) / g; bb = abs(b) / q; k0_ = (aa ** ust + bb ** ust + (c2 / (q * q)) ** (ust * .5)) ** (1. / ust)
                    l = np.sqrt(en) + 1e-9; d = (k0_ - 1.) * l / (k0_ + 1e-9) if k0_ > 1e-4 else -min(g, q)
                else:
                    p0 = np.sqrt((a / g) ** 2 + (b / q) ** 2 + c2 / (q * q)); p1 = np.sqrt((a / (g * g)) ** 2 + (b / (q * q)) ** 2 + c2 / (q * q * q * q))
                    d = p0 * (p0 - 1.) / p1 if p1 > 1e-6 and p0 > 1e-4 else -min(g, q)
                if isl > 0:
                    e = D[kz, jy, ix]
                    if oy > 0: e = -smin(-e, d - oy, oy * 2.)
                    D[kz, jy, ix] = smin(e, d, kar)
                else: D[kz, jy, ix] = -smin(-D[kz, jy, ix], d, kar)
@nb.njit(parallel=True, fastmath=True, cache=True)
def _boru(D, x0, y0, z0, h, C, U, V, R, kar, oy, isl, ay, i0, i1, j0, j1, k0, k1, M_):
    m = len(C); na = R.shape[1]; rm2 = (R.max() * 1.1 + kar + 2.5 * h + 2. * np.sqrt(((C[1] - C[0]) ** 2).sum())) ** 2
    for kz in nb.prange(k0, k1):
        z = z0 + kz * h
        for jy in range(j0, j1):
            y = y0 + jy * h
            for ix in range(i0, i1):
                if not M_[kz >> 2, jy >> 2, ix >> 2] or (isl > 0 and D[kz, jy, ix] < -(kar * .3 + .05)): continue  # uzak ya da zaten içeride
                x = abs(x0 + ix * h) * ay
                en = 1e18; bs = 0; bt = 0.
                for s in range(0, m, 4):
                    e = (x - C[s, 0]) ** 2 + (y - C[s, 1]) ** 2 + (z - C[s, 2]) ** 2
                    if e < en: en = e; bs = s
                if en > rm2: continue
                en = 1e18; s0 = max(0, bs - 4); s1 = min(m - 1, bs + 4)
                for s in range(s0, s1):
                    bx = C[s + 1, 0] - C[s, 0]; by = C[s + 1, 1] - C[s, 1]; bz = C[s + 1, 2] - C[s, 2]
                    qx = x - C[s, 0]; qy = y - C[s, 1]; qz = z - C[s, 2]
                    t = (qx * bx + qy * by + qz * bz) / (bx * bx + by * by + bz * bz)
                    t = 0. if t < 0 else (1. if t > 1 else t)
                    ex = qx - t * bx; ey = qy - t * by; ez = qz - t * bz; e = ex * ex + ey * ey + ez * ez
                    if e < en: en = e; bs = s; bt = t
                s = bs; t = bt; u = 1 - t
                qx = x - (C[s, 0] * u + C[s + 1, 0] * t); qy = y - (C[s, 1] * u + C[s + 1, 1] * t); qz = z - (C[s, 2] * u + C[s + 1, 2] * t)
                a = qx * (U[s, 0] * u + U[s + 1, 0] * t) + qy * (U[s, 1] * u + U[s + 1, 1] * t) + qz * (U[s, 2] * u + U[s + 1, 2] * t)
                b = qx * (V[s, 0] * u + V[s + 1, 0] * t) + qy * (V[s, 1] * u + V[s + 1, 1] * t) + qz * (V[s, 2] * u + V[s + 1, 2] * t)
                f = np.arctan2(b, a) / (2 * np.pi) * na
                if f < 0: f += na
                i = int(f); w = f - i; i = i % na; i2 = (i + 1) % na
                r = (R[s, i] * (1 - w) + R[s, i2] * w) * u + (R[s + 1, i] * (1 - w) + R[s + 1, i2] * w) * t
                d = np.sqrt(en) - r
                if isl > 0:
                    e = D[kz, jy, ix]
                    if oy > 0: e = -smin(-e, d - oy, oy * 2.)
                    D[kz, jy, ix] = smin(e, d, kar)
                else: D[kz, jy, ix] = -smin(-D[kz, jy, ix], d, kar)
@nb.njit(cache=True)
def _ag1(D, no):
    nz, ny, nx = D.shape; n = 0
    for k in range(nz - 1):
        for j in range(ny - 1):
            for i in range(nx - 1):
                c = (D[k, j, i] < 0) + (D[k, j, i + 1] < 0) + (D[k, j + 1, i] < 0) + (D[k, j + 1, i + 1] < 0) + (D[k + 1, j, i] < 0) + (D[k + 1, j, i + 1] < 0) + (D[k + 1, j + 1, i] < 0) + (D[k + 1, j + 1, i + 1] < 0)
                if 0 < c < 8: no[k, j, i] = n; n += 1
                else: no[k, j, i] = -1
    return n
@nb.njit(cache=True)
def _ag2(D, no, n, kz0):
    nz, ny, nx = D.shape; P = np.zeros((n, 3), np.float64); A = np.zeros((n, 3), np.int64); Q = np.zeros((n * 3 + 16, 4), np.int64); q = 0
    for k in range(nz - 1):
        for j in range(ny - 1):
            for i in range(nx - 1):
                v = no[k, j, i]
                if v < 0: continue
                sx = 0.; sy = 0.; sz = 0.; c = 0
                for a in range(2):
                    for b in range(2):
                        p = D[k + a, j + b, i]; r = D[k + a, j + b, i + 1]
                        if (p < 0) != (r < 0): sx += p / (p - r); sy += b; sz += a; c += 1
                        p = D[k + a, j, i + b]; r = D[k + a, j + 1, i + b]
                        if (p < 0) != (r < 0): sy += p / (p - r); sx += b; sz += a; c += 1
                        p = D[k, j + a, i + b]; r = D[k + 1, j + a, i + b]
                        if (p < 0) != (r < 0): sz += p / (p - r); sx += b; sy += a; c += 1
                P[v, 0] = i + sx / c; P[v, 1] = j + sy / c; P[v, 2] = k + sz / c; A[v, 0] = i; A[v, 1] = j; A[v, 2] = k
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                p = D[k, j, i] < 0
                if i + 1 < nx and 0 < j < ny - 1 and 0 < k < nz - 1 and p != (D[k, j, i + 1] < 0):
                    a = no[k - 1, j - 1, i]; b = no[k - 1, j, i]; c = no[k, j, i]; d = no[k, j - 1, i]
                    if p: Q[q] = (a, b, c, d)
                    else: Q[q] = (a, d, c, b)
                    q += 1
                if j + 1 < ny and 0 < i < nx - 1 and 0 < k < nz - 1 and p != (D[k, j + 1, i] < 0):
                    a = no[k - 1, j, i - 1]; b = no[k, j, i - 1]; c = no[k, j, i]; d = no[k - 1, j, i]
                    if p: Q[q] = (a, b, c, d)
                    else: Q[q] = (a, d, c, b)
                    q += 1
                if k + 1 < nz and k >= kz0 and 0 < i < nx - 1 and 0 < j < ny - 1 and p != (D[k + 1, j, i] < 0):
                    a = no[k, j - 1, i - 1]; b = no[k, j - 1, i]; c = no[k, j, i]; d = no[k, j, i - 1]
                    if p: Q[q] = (a, b, c, d)
                    else: Q[q] = (a, d, c, b)
                    q += 1
    return P, A, Q[:q]
@nb.njit(cache=True, fastmath=True)
def _norm(V, F):
    N = np.zeros_like(V)
    for f in range(len(F)):
        a, b, c = F[f]; ux = V[b, 0] - V[a, 0]; uy = V[b, 1] - V[a, 1]; uz = V[b, 2] - V[a, 2]; vx = V[c, 0] - V[a, 0]; vy = V[c, 1] - V[a, 1]; vz = V[c, 2] - V[a, 2]
        x = uy * vz - uz * vy; y = uz * vx - ux * vz; z = ux * vy - uy * vx
        for i in (a, b, c): N[i, 0] += x; N[i, 1] += y; N[i, 2] += z
    return N
@nb.njit(parallel=True, fastmath=True, cache=True)
def _yumusat(X, bas, kom, w, lam, orta):
    n, c = X.shape; Y = np.empty_like(X)
    for i in nb.prange(n):
        l = lam[i]
        if l == 0.:
            for q in range(c): Y[i, q] = X[i, q]
            continue
        t = 0.
        s0 = np.zeros(c)
        for e in range(bas[i], bas[i + 1]):
            j = kom[e]; t += w[e]
            for q in range(c): s0[q] += w[e] * X[j, q]
        for q in range(c): Y[i, q] = X[i, q] + l * (s0[q] / t - X[i, q]) if t > 0 else X[i, q]
        if orta[i] and c == 3: Y[i, 0] = X[i, 0]
    return Y
@nb.njit(parallel=True, fastmath=True, cache=True)
def _teget(V, N, bas, kom, w, lam, orta):  # yalnız yüzey boyunca gevşet
    n = len(V); Y = np.empty_like(V)
    for i in nb.prange(n):
        t = 0.; sx = 0.; sy = 0.; sz = 0.
        for e in range(bas[i], bas[i + 1]): j = kom[e]; t += w[e]; sx += w[e] * V[j, 0]; sy += w[e] * V[j, 1]; sz += w[e] * V[j, 2]
        if t == 0:
            Y[i, 0] = V[i, 0]; Y[i, 1] = V[i, 1]; Y[i, 2] = V[i, 2]; continue
        dx = sx / t - V[i, 0]; dy = sy / t - V[i, 1]; dz = sz / t - V[i, 2]; d = dx * N[i, 0] + dy * N[i, 1] + dz * N[i, 2]; l = lam[i]
        Y[i, 0] = V[i, 0] + (0. if orta[i] else l * (dx - d * N[i, 0])); Y[i, 1] = V[i, 1] + l * (dy - d * N[i, 1]); Y[i, 2] = V[i, 2] + l * (dz - d * N[i, 2])
    return Y
@nb.njit(cache=True, fastmath=True)
def _yakin(V, N, C, CN, R, kap):
    n = len(V); m = len(C); lo = np.array([1e9, 1e9, 1e9]); hi = -lo; rm = R.max()
    for i in range(m):
        for q in range(3): lo[q] = min(lo[q], C[i, q]); hi[q] = max(hi[q], C[i, q])
    lo -= rm; hi += rm; I = np.empty(n, np.int64); T = np.empty(n); U = np.empty(n); H = np.empty(n); c = 0
    for v in range(n):
        x = V[v, 0]; y = V[v, 1]; z = V[v, 2]
        if x < lo[0] or x > hi[0] or y < lo[1] or y > hi[1] or z < lo[2] or z > hi[2]: continue
        en = 1e18; bs = 0; bt = 0.
        if m == 1: en = (x - C[0, 0]) ** 2 + (y - C[0, 1]) ** 2 + (z - C[0, 2]) ** 2
        for s in range(m - 1):
            bx = C[s + 1, 0] - C[s, 0]; by = C[s + 1, 1] - C[s, 1]; bz = C[s + 1, 2] - C[s, 2]; qx = x - C[s, 0]; qy = y - C[s, 1]; qz = z - C[s, 2]
            t = (qx * bx + qy * by + qz * bz) / (bx * bx + by * by + bz * bz + 1e-18); t = 0. if t < 0 else (1. if t > 1 else t)
            ex = qx - t * bx; ey = qy - t * by; ez = qz - t * bz; e = ex * ex + ey * ey + ez * ez
            if e < en: en = e; bs = s; bt = t
        s2 = min(bs + 1, m - 1); r = R[bs] + (R[s2] - R[bs]) * bt
        if en >= r * r: continue
        nx = CN[bs, 0] * (1 - bt) + CN[s2, 0] * bt; ny = CN[bs, 1] * (1 - bt) + CN[s2, 1] * bt; nz = CN[bs, 2] * (1 - bt) + CN[s2, 2] * bt
        if N[v, 0] * nx + N[v, 1] * ny + N[v, 2] * nz < kap: continue
        bx = C[s2, 0] - C[bs, 0]; by = C[s2, 1] - C[bs, 1]; bz = C[s2, 2] - C[bs, 2]
        lx = ny * bz - nz * by; ly = nz * bx - nx * bz; lz = nx * by - ny * bx
        qx = x - (C[bs, 0] + bx * bt); qy = y - (C[bs, 1] + by * bt); qz = z - (C[bs, 2] + bz * bt)
        d = np.sqrt(en) / r; I[c] = v; T[c] = (bs + bt) / max(m - 1, 1); H[c] = d; U[c] = d if qx * lx + qy * ly + qz * lz >= 0 else -d; c += 1
    return I[:c].copy(), T[:c].copy(), U[:c].copy(), H[:c].copy()
@nb.njit(parallel=True, cache=True)
def _kenar(V, bas, kom):  # köşe başına ortalama kenar boyu
    n = len(V); L = np.zeros(n)
    for i in nb.prange(n):
        t = 0.
        for e in range(bas[i], bas[i + 1]): j = kom[e]; t += np.sqrt((V[i, 0] - V[j, 0]) ** 2 + (V[i, 1] - V[j, 1]) ** 2 + (V[i, 2] - V[j, 2]) ** 2)
        L[i] = t / max(1, bas[i + 1] - bas[i])
    return L
__all__ = [n for n in globals() if not n.startswith('__')]
