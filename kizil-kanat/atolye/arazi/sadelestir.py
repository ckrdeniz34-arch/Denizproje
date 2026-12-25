"""Ağ sadeleştirme: ikinci derece hata ile kenar çökertme (numba, yığınlı). Köşe önem ağırlığı, kilitli köşe, en uzun kenar sınırı, köşelerde birikmiş öznitelikler (alan ağırlıklı ortalama)."""
import math
import numpy as np, numba as nb

@nb.njit(cache=True, inline='always')
def _qe(q, x, y, z):
    return q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]

@nb.njit(cache=True)
def _aday(P, Q, W, u, v, kil, enuzun, duz, out):
    """u-v kenarının çökeceği yer ve bedeli. out: x, y, z"""
    q = np.empty(10)
    for i in range(10): q[i] = Q[u, i] + Q[v, i]
    dx = P[u, 0] - P[v, 0]; dy = P[u, 1] - P[v, 1]; dz = P[u, 2] - P[v, 2]; L2 = dx * dx + dy * dy + dz * dz; w = max(W[u], W[v]); best = 1e300
    if kil[u] and kil[v]: return 1e300
    if kil[u] or kil[v]:
        a = u if kil[u] else v; out[0] = P[a, 0]; out[1] = P[a, 1]; out[2] = P[a, 2]; best = max(_qe(q, out[0], out[1], out[2]), 0.)
    else:
        a, b, c, d, e, f, g, h, i, _ = q[0], q[1], q[2], q[3], q[4], q[5], q[6], q[7], q[8], q[9]
        det = a * (e * h - f * f) - b * (b * h - f * c) + c * (b * f - e * c); tr = a + e + h; ok = False
        if abs(det) > 2e-4 * tr * tr * tr:
            k = -1. / det; x = k * (d * (e * h - f * f) - b * (g * h - f * i) + c * (g * f - e * i)); y = k * (a * (g * h - f * i) - d * (b * h - f * c) + c * (b * i - g * c)); z = k * (a * (e * i - g * f) - b * (b * i - g * c) + d * (b * f - e * c))
            mx = (P[u, 0] + P[v, 0]) * .5; my = (P[u, 1] + P[v, 1]) * .5; mz = (P[u, 2] + P[v, 2]) * .5
            if (x - mx) ** 2 + (y - my) ** 2 + (z - mz) ** 2 < L2 * 1.2: out[0] = x; out[1] = y; out[2] = z; best = max(_qe(q, x, y, z), 0.); ok = True
        if not ok:
            for t in (0.5, 0., 1.):
                x = P[u, 0] * (1 - t) + P[v, 0] * t; y = P[u, 1] * (1 - t) + P[v, 1] * t; z = P[u, 2] * (1 - t) + P[v, 2] * t; s = max(_qe(q, x, y, z), 0.)
                if s < best * .98 - 1e-12: best = s; out[0] = x; out[1] = y; out[2] = z
    s = best * w * w + duz * L2 * L2 * w * w
    if L2 > enuzun * enuzun: s += (L2 - enuzun * enuzun) * 40.
    return s

@nb.njit(cache=True)
def _koy(hk, hu, hv, hs, ht, n, k, u, v, s, t):
    i = n
    while i > 0:
        p = (i - 1) >> 1
        if hk[p] <= k: break
        hk[i] = hk[p]; hu[i] = hu[p]; hv[i] = hv[p]; hs[i] = hs[p]; ht[i] = ht[p]; i = p
    hk[i] = k; hu[i] = u; hv[i] = v; hs[i] = s; ht[i] = t
@nb.njit(cache=True)
def _cek(hk, hu, hv, hs, ht, n):
    """en küçüğü yığından çıkar (n: çıkarmadan sonraki boy); kökün eski değeri çağırandadır"""
    k = hk[n]; u = hu[n]; v = hv[n]; s = hs[n]; t = ht[n]; i = 0
    while True:
        c = 2 * i + 1
        if c >= n: break
        if c + 1 < n and hk[c + 1] < hk[c]: c += 1
        if hk[c] >= k: break
        hk[i] = hk[c]; hu[i] = hu[c]; hv[i] = hv[c]; hs[i] = hs[c]; ht[i] = ht[c]; i = c
    hk[i] = k; hu[i] = u; hv[i] = v; hs[i] = s; ht[i] = t

@nb.njit(cache=True)
def sadelestir(P0, F0, hedef, sinir, W, kil, A0, enuzun=1e9, duz=1e-5, kenar_ag=30.):
    """P0 (n,3) f8, F0 (m,3) i4/i8; hedef: üçgen sayısı; sinir: en büyük bedel (alan x uzaklık^2 x önem^2). A0 (n,k): biriken öznitelik toplamları (alanla çarpılmış). Döner P, F, A, son bedel"""
    n = len(P0); m = len(F0); P = P0.copy(); F = F0.astype(np.int32); A = A0.copy(); na = A.shape[1]; Q = np.zeros((n, 10)); can = np.ones(n, np.bool_); tc = np.ones(m, np.bool_); bas = np.full(n, -1, np.int32); son = np.full(n, -1, np.int32); nxt = np.full(3 * m, -1, np.int32); ver = np.zeros(n, np.int32); kal = 0
    for t in range(m):
        a, b, c = F[t]
        if a == b or b == c or a == c: tc[t] = False; continue
        kal += 1
        for k in range(3):
            v = F[t, k]; e = 3 * t + k
            if bas[v] < 0: bas[v] = e
            else: nxt[son[v]] = e
            son[v] = e
        e1 = P[b] - P[a]; e2 = P[c] - P[a]; nx = e1[1] * e2[2] - e1[2] * e2[1]; ny = e1[2] * e2[0] - e1[0] * e2[2]; nz = e1[0] * e2[1] - e1[1] * e2[0]; L = math.sqrt(nx * nx + ny * ny + nz * nz)
        if L < 1e-12: continue
        ar = L * .5 / 3; nx /= L; ny /= L; nz /= L; d = -(nx * P[a, 0] + ny * P[a, 1] + nz * P[a, 2]); q = (nx * nx, nx * ny, nx * nz, nx * d, ny * ny, ny * nz, ny * d, nz * nz, nz * d, d * d)
        for v in (a, b, c):
            for i in range(10): Q[v, i] += q[i] * ar
    # açık kenarlar: komşusuz kenara dik düzlem ekle, köşeleri işaretle
    isa = np.zeros(n, np.int32); ka = np.zeros(n, np.int32); sg = 0
    for v in range(n):
        sg += 1; e = bas[v]
        while e >= 0:
            t = e // 3
            for k in range(3):
                w = F[t, k]
                if w == v: continue
                if isa[w] != sg: isa[w] = sg; ka[w] = 0
                ka[w] += 1
            e = nxt[e]
        e = bas[v]
        while e >= 0:
            t = e // 3
            for k in range(3):
                w = F[t, k]
                if w > v and isa[w] == sg and ka[w] == 1:
                    ex = P[w, 0] - P[v, 0]; ey = P[w, 1] - P[v, 1]; ez = P[w, 2] - P[v, 2]; a, b, c = F[t]; e1 = P[b] - P[a]; e2 = P[c] - P[a]; fx = e1[1] * e2[2] - e1[2] * e2[1]; fy = e1[2] * e2[0] - e1[0] * e2[2]; fz = e1[0] * e2[1] - e1[1] * e2[0]; nx = ey * fz - ez * fy; ny = ez * fx - ex * fz; nz = ex * fy - ey * fx; L = math.sqrt(nx * nx + ny * ny + nz * nz)
                    if L > 1e-12:
                        nx /= L; ny /= L; nz /= L; d = -(nx * P[v, 0] + ny * P[v, 1] + nz * P[v, 2]); ar = kenar_ag * (ex * ex + ey * ey + ez * ez); q = (nx * nx, nx * ny, nx * nz, nx * d, ny * ny, ny * nz, ny * d, nz * nz, nz * d, d * d)
                        for i in range(10): Q[v, i] += q[i] * ar; Q[w, i] += q[i] * ar
            e = nxt[e]
    cap = 6 * m + 1024; hk = np.empty(cap); hu = np.empty(cap, np.int32); hv = np.empty(cap, np.int32); hs = np.empty(cap, np.int32); ht = np.empty(cap, np.int32); hn = 0; out = np.empty(3); y1 = np.empty(3)
    for t in range(m):
        if not tc[t]: continue
        for k in range(3):
            u = F[t, k]; v = F[t, (k + 1) % 3]
            if u > v:  # her iç kenar iki kez gelir; açık kenarı kaçırmamak için iki yönü de küçükten büyüğe koy ama yalnız u > v olanı al
                c = _aday(P, Q, W, u, v, kil, enuzun, duz, out)
                if c < 1e299: _koy(hk, hu, hv, hs, ht, hn, c, u, v, 0, 0); hn += 1
    kom = np.empty(4096, np.int32); sonb = 0.
    while hn > 0 and kal > hedef:
        c = hk[0]; u = hu[0]; v = hv[0]; s = hs[0]; t0 = ht[0]; hn -= 1; _cek(hk, hu, hv, hs, ht, hn)
        if not can[u] or not can[v] or ver[u] != s or ver[v] != t0: continue
        if c > sinir: break
        if kil[v]: u, v = v, u
        c = _aday(P, Q, W, u, v, kil, enuzun, duz, y1)
        # ortak komşu sayısı (çok katlılık) ve ters dönme denetimi
        sg += 1; e = bas[v]
        while e >= 0:
            t = e // 3
            if tc[t]:
                for k in range(3): isa[F[t, k]] = sg
            e = nxt[e]
        ort = 0; sg += 1; ok = True; e = bas[u]
        while e >= 0:
            t = e // 3
            if tc[t]:
                for k in range(3):
                    w = F[t, k]
                    if w != u and w != v and isa[w] == sg - 1: ort += 1; isa[w] = sg
            e = nxt[e]
        if ort > 2: continue
        for w, o in ((u, v), (v, u)):
            e = bas[w]
            while e >= 0 and ok:
                t = e // 3
                if tc[t]:
                    a, b, g = F[t]
                    if a != o and b != o and g != o:
                        i = e % 3; p = F[t, (i + 1) % 3]; r = F[t, (i + 2) % 3]; ax = P[p, 0] - P[w, 0]; ay = P[p, 1] - P[w, 1]; az = P[p, 2] - P[w, 2]; bx = P[r, 0] - P[w, 0]; by = P[r, 1] - P[w, 1]; bz = P[r, 2] - P[w, 2]; nx = ay * bz - az * by; ny = az * bx - ax * bz; nz = ax * by - ay * bx; ax = P[p, 0] - y1[0]; ay = P[p, 1] - y1[1]; az = P[p, 2] - y1[2]; bx = P[r, 0] - y1[0]; by = P[r, 1] - y1[1]; bz = P[r, 2] - y1[2]; gx = ay * bz - az * by; gy = az * bx - ax * bz; gz = ax * by - ay * bx; l1 = math.sqrt(nx * nx + ny * ny + nz * nz); l2 = math.sqrt(gx * gx + gy * gy + gz * gz); cx = P[p, 0] - P[r, 0]; cy = P[p, 1] - P[r, 1]; cz = P[p, 2] - P[r, 2]; ls = ax * ax + ay * ay + az * az + bx * bx + by * by + bz * bz + cx * cx + cy * cy + cz * cz
                        if l2 < .035 * ls or nx * gx + ny * gy + nz * gz < .25 * l1 * l2: ok = False
                e = nxt[e]
        if not ok: continue
        P[u, 0] = y1[0]; P[u, 1] = y1[1]; P[u, 2] = y1[2]; W[u] = max(W[u], W[v])
        for i in range(10): Q[u, i] += Q[v, i]
        for i in range(na): A[u, i] += A[v, i]
        can[v] = False; ver[u] += 1; e = bas[v]
        while e >= 0:
            t = e // 3; f = nxt[e]
            if tc[t]:
                F[t, e % 3] = u; a, b, g = F[t]
                if a == b or b == g or a == g: tc[t] = False; kal -= 1
            e = f
        nxt[son[u]] = bas[v]; son[u] = son[v]
        # ölü üçgenleri listeden at, yeni komşu kenarlarını yığına koy
        on = -1; e = bas[u]; nk = 0; sg += 1
        while e >= 0:
            t = e // 3; f = nxt[e]
            if not tc[t]:
                if on < 0: bas[u] = f
                else: nxt[on] = f
                if f < 0: son[u] = on
            else:
                on = e
                for k in range(3):
                    w = F[t, k]
                    if w != u and isa[w] != sg and nk < 4096: isa[w] = sg; kom[nk] = w; nk += 1
            e = f
        for i in range(nk):
            w = kom[i]; c2 = _aday(P, Q, W, u, w, kil, enuzun, duz, out)
            if c2 < 1e299 and hn < cap: _koy(hk, hu, hv, hs, ht, hn, max(c2, c), u, w, ver[u], ver[w]); hn += 1
        sonb = c
    yeni = np.full(n, -1, np.int32); nv = 0; kul = np.zeros(n, np.bool_)
    for t in range(m):
        if tc[t]:
            for k in range(3): kul[F[t, k]] = True
    for v in range(n):
        if kul[v]: yeni[v] = nv; nv += 1
    Pn = np.empty((nv, 3)); An = np.empty((nv, na)); Wn = np.empty(nv); ko = np.empty(nv, np.int32)
    for v in range(n):
        if kul[v]: i = yeni[v]; Pn[i] = P[v]; An[i] = A[v]; Wn[i] = W[v]; ko[i] = v
    Fn = np.empty((kal, 3), np.int32); i = 0
    for t in range(m):
        if tc[t]:
            for k in range(3): Fn[i, k] = yeni[F[t, k]]
            i += 1
    return Pn, Fn[:i], An, Wn, ko, sonb

@nb.njit(cache=True)
def kose_alan(P, F, n):
    """köşe başına alan ağırlıklı yüzey yönü (toplam) ve alan"""
    A = np.zeros((n, 4))
    for t in range(len(F)):
        a, b, c = F[t]; e1 = P[b] - P[a]; e2 = P[c] - P[a]; nx = e1[1] * e2[2] - e1[2] * e2[1]; ny = e1[2] * e2[0] - e1[0] * e2[2]; nz = e1[0] * e2[1] - e1[1] * e2[0]; L = math.sqrt(nx * nx + ny * ny + nz * nz)
        for v in (a, b, c): A[v, 0] += nx / 6; A[v, 1] += ny / 6; A[v, 2] += nz / 6; A[v, 3] += L / 6
    return A
