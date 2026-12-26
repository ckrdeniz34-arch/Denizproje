"""Örtük hacim çekirdeği: parçalar (eğri boyunca süpürülen elips kesitler), kutupsal kesit tabloları (loft), kabartmalar ve özel işlemler tek bir küçük "program" olarak
her noktada değerlendirilir. Sonra seyrek ızgarada yüzey ağı çıkarılır (surface nets), köşeler alana izdüşürülür. Alan x'te simetriktir: hep |x| ile bakılır, yalnız sağ yarım çıkarılır."""
import numpy as np, numba as nb, math
from numba import njit, prange
nb.set_num_threads(3)
J = dict(fastmath=True, cache=True, nogil=True); JI = dict(fastmath=True, cache=True, nogil=True, inline='always')
# işlem kodları
KATI, OY, KABART, EKLE, UYGULA, BIRLES, LOFT, CIKAR, YIVLI, KIRIS, GURULTU, DUZLEM, EGRIKES, HALKA, SKUT, CUKUR, SIFIR, KESIS, TASI, DUDAK = range(20)

@njit(**JI)
def smin(a, b, k):
    if k <= 0: return min(a, b)
    h = k - abs(a - b)
    if h <= 0: return min(a, b)
    return min(a, b) - h * h / (4 * k)

@njit(**JI)
def smax(a, b, k): return -smin(-a, -b, k)

@njit(**JI)
def hmax(a, b, k):  # kabartma yüksekliklerinin yumuşak en büyüğü: ikisi de sıfıra giderken taban yükselmez
    if a < 0: return a + b  # çukurun üstüne kas: ekle, çukuru silme
    m = min(a, b); kk = min(k, 2.0 * m) if m > 0 else 0.0
    return smax(a, b, kk)

@njit(**JI)
def adim(e0, e1, x):
    t = (x - e0) / (e1 - e0); t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return t * t * (3 - 2 * t)

@njit(**JI)
def ozut(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff
    return h ^ (h >> 15)

@njit(**J)
def gur(x, y, z, s):  # gradyan gürültüsü, yaklaşık -1..1
    i, j, k = math.floor(x), math.floor(y), math.floor(z); fx, fy, fz = x - i, y - j, z - k; i, j, k = int(i), int(j), int(k)
    ux = fx * fx * fx * (fx * (fx * 6 - 15) + 10); uy = fy * fy * fy * (fy * (fy * 6 - 15) + 10); uz = fz * fz * fz * (fz * (fz * 6 - 15) + 10); t = 0.0
    for a in range(2):
        wa = ux if a else 1 - ux
        for b in range(2):
            wb = uy if b else 1 - uy
            for c in range(2):
                wc = uz if c else 1 - uz; h = ozut(i + a, j + b, k + c, s)
                gx = (h & 1023) / 511.5 - 1; gy = ((h >> 10) & 1023) / 511.5 - 1; gz = ((h >> 20) & 1023) / 511.5 - 1
                t += wa * wb * wc * (gx * (fx - a) + gy * (fy - b) + gz * (fz - c))
    return t * 1.25

@njit(**J)
def gur_dizi(X, Y, z, s):
    o = np.empty(X.shape[0])
    for i in range(X.shape[0]): o[i] = gur(X[i], Y[i], z, s)
    return o

@njit(parallel=True, **J)
def gur_dizi3(P, s):
    o = np.empty(P.shape[0])
    for i in prange(P.shape[0]): o[i] = gur(P[i, 0], P[i, 1], P[i, 2], s) + 0.5 * gur(2.1 * P[i, 0] + 3.1, 2.1 * P[i, 1], 2.1 * P[i, 2], s + 1)
    return o

@njit(**J)
def ras(i, s): return ozut(i, 7, 13, s) / 4294967295.0

@njit(**JI)
def crw(t):
    t2 = t * t; t3 = t2 * t
    return 0.5 * (-t + 2 * t2 - t3), 0.5 * (2 - 5 * t2 + 3 * t3), 0.5 * (t + 4 * t2 - 3 * t3), 0.5 * (-t2 + t3)

@njit(**JI)
def crd(t):
    t2 = t * t
    return 0.5 * (-1 + 4 * t - 3 * t2), 0.5 * (-10 * t + 9 * t2), 0.5 * (1 + 8 * t - 9 * t2), 0.5 * (-2 * t + 3 * t2)

@njit(**J)
def yakin(x, y, z, O, s0, n, yar):
    """Eğri üstünde en yakın yer u (0..n-1). O'da her parçanın iki ucunda birer hayalet örnek var: gerçek örnekler s0+1 .. s0+n. yar=1: yarıçap da hesaba katılır."""
    en = 1e30; bu = 0.0
    for j in range(n - 1):
        a = s0 + 1 + j; b = a + 1
        ax, ay, az = O[a, 0], O[a, 1], O[a, 2]; dx, dy, dz = O[b, 0] - ax, O[b, 1] - ay, O[b, 2] - az; px, py, pz = x - ax, y - ay, z - az
        t = (px * dx + py * dy + pz * dz) / (dx * dx + dy * dy + dz * dz + 1e-18); t = 0.0 if t < 0 else (1.0 if t > 1 else t)
        ex, ey, ez = px - t * dx, py - t * dy, pz - t * dz; m = math.sqrt(ex * ex + ey * ey + ez * ez)
        if yar: m -= O[a, 10] * (1 - t) + O[b, 10] * t
        if m < en: en = m; bu = j + t
    for it in range(6):
        j = int(bu); j = n - 2 if j > n - 2 else j; t = bu - j; a = s0 + j
        w0, w1, w2, w3 = crw(t); d0, d1, d2, d3 = crd(t)
        cx = w0 * O[a, 0] + w1 * O[a + 1, 0] + w2 * O[a + 2, 0] + w3 * O[a + 3, 0]; cy = w0 * O[a, 1] + w1 * O[a + 1, 1] + w2 * O[a + 2, 1] + w3 * O[a + 3, 1]; cz = w0 * O[a, 2] + w1 * O[a + 1, 2] + w2 * O[a + 2, 2] + w3 * O[a + 3, 2]
        tx = d0 * O[a, 0] + d1 * O[a + 1, 0] + d2 * O[a + 2, 0] + d3 * O[a + 3, 0]; ty = d0 * O[a, 1] + d1 * O[a + 1, 1] + d2 * O[a + 2, 1] + d3 * O[a + 3, 1]; tz = d0 * O[a, 2] + d1 * O[a + 1, 2] + d2 * O[a + 2, 2] + d3 * O[a + 3, 2]
        F = (x - cx) * tx + (y - cy) * ty + (z - cz) * tz
        if yar: F += math.sqrt((x - cx) ** 2 + (y - cy) ** 2 + (z - cz) ** 2) * (d0 * O[a, 10] + d1 * O[a + 1, 10] + d2 * O[a + 2, 10] + d3 * O[a + 3, 10])  # küre süpürmesi: uzaklık - yarıçap en küçük
        du = F / (tx * tx + ty * ty + tz * tz + 1e-18); du = -0.7 if du < -0.7 else (0.7 if du > 0.7 else du)
        bu += du; bu = 0.0 if bu < 0 else (n - 1.0 if bu > n - 1.0 else bu)
        if abs(du) < 5e-4: break
    return bu

@njit(**J)
def yerel(x, y, z, O, s0, n, u):
    """u'daki çerçevede yerel koordinat: a (yan), b (dış), c (uçtan taşma), ra, rb, r ortalama."""
    j = int(u); j = n - 2 if j > n - 2 else j; t = u - j; a = s0 + j
    w0, w1, w2, w3 = crw(t); d0, d1, d2, d3 = crd(t)
    cx = w0 * O[a, 0] + w1 * O[a + 1, 0] + w2 * O[a + 2, 0] + w3 * O[a + 3, 0]; cy = w0 * O[a, 1] + w1 * O[a + 1, 1] + w2 * O[a + 2, 1] + w3 * O[a + 3, 1]; cz = w0 * O[a, 2] + w1 * O[a + 1, 2] + w2 * O[a + 2, 2] + w3 * O[a + 3, 2]
    tx = d0 * O[a, 0] + d1 * O[a + 1, 0] + d2 * O[a + 2, 0] + d3 * O[a + 3, 0]; ty = d0 * O[a, 1] + d1 * O[a + 1, 1] + d2 * O[a + 2, 1] + d3 * O[a + 3, 1]; tz = d0 * O[a, 2] + d1 * O[a + 1, 2] + d2 * O[a + 2, 2] + d3 * O[a + 3, 2]
    l = 1 / math.sqrt(tx * tx + ty * ty + tz * tz + 1e-18); tx *= l; ty *= l; tz *= l
    nx = w0 * O[a, 3] + w1 * O[a + 1, 3] + w2 * O[a + 2, 3] + w3 * O[a + 3, 3]; ny = w0 * O[a, 4] + w1 * O[a + 1, 4] + w2 * O[a + 2, 4] + w3 * O[a + 3, 4]; nz = w0 * O[a, 5] + w1 * O[a + 1, 5] + w2 * O[a + 2, 5] + w3 * O[a + 3, 5]
    k = nx * tx + ny * ty + nz * tz; nx -= k * tx; ny -= k * ty; nz -= k * tz; l = 1 / math.sqrt(nx * nx + ny * ny + nz * nz + 1e-18); nx *= l; ny *= l; nz *= l
    bx, by, bz = ty * nz - tz * ny, tz * nx - tx * nz, tx * ny - ty * nx; qx, qy, qz = x - cx, y - cy, z - cz
    p = qx * bx + qy * by + qz * bz; q = qx * nx + qy * ny + qz * nz; c = qx * tx + qy * ty + qz * tz
    ka = 8 if p > 0 else 9; kb = 6 if q > 0 else 7
    ra = w0 * O[a, ka] + w1 * O[a + 1, ka] + w2 * O[a + 2, ka] + w3 * O[a + 3, ka]; rb = w0 * O[a, kb] + w1 * O[a + 1, kb] + w2 * O[a + 2, kb] + w3 * O[a + 3, kb]
    return p, q, c, max(ra, 1e-4), max(rb, 1e-4)

@njit(**J)
def kati(x, y, z, O, s0, n, us, uc):
    """Süpürülmüş (süper)elips kesitli katının yaklaşık işaretli uzaklığı. us: üs (2 elips), uc: uç yuvarlaklığı."""
    u = yakin(x, y, z, O, s0, n, 1); a, b, c, ra, rb = yerel(x, y, z, O, s0, n, u)
    rc = uc * min(ra, rb)
    if us == 2.0:
        A, B, C = a / ra, b / rb, c / rc; k0 = math.sqrt(A * A + B * B + C * C); k1 = math.sqrt((A / ra) ** 2 + (B / rb) ** 2 + (C / rc) ** 2)
        if k1 < 1e-9: return -min(ra, rb)
        e = k0 * (k0 - 1) / k1
        return e if k0 >= 1 else max(e, 1.35 * (k0 - 1) * min(ra, rb))  # yassı parçanın içi abartılmasın
    A, B, C = abs(a / ra), abs(b / rb), abs(c / rc); s = A ** us + B ** us + C ** us
    if s < 1e-12: return -min(ra, rb)
    f = s ** (1 / us); g = f ** (1 - us); gx, gy, gz = g * A ** (us - 1) / ra, g * B ** (us - 1) / rb, g * C ** (us - 1) / rc
    e = f * (f - 1) / (math.sqrt(gx * gx + gy * gy + gz * gz) * f + 1e-9)
    return e if f >= 1 else max(e, 1.35 * (f - 1) * min(ra, rb))

@njit(**J)
def kabart(x, y, z, O, s0, n, ep, em, duz, uc):
    """Yüzeyde yatan kas/kabartı: eğriye dik uzaklığa göre kubbe. ep/em: + ve - yandaki kenar keskinliği (0.5 dik, 1 kırık, 2 yumuşak). duz: tepe düzlüğü (2 parabol)."""
    u = yakin(x, y, z, O, s0, n, 0); a, b, c, ra, rb = yerel(x, y, z, O, s0, n, u); v = (a / ra) ** 2
    v += (c / (uc * ra)) ** 2; b = abs(b) - 0.45 * ra - rb
    if b > 0: v += (b / (0.8 * ra)) ** 2
    if v >= 1: return 0.0
    if duz != 2.0: v = v ** (duz * 0.5)
    e = ep if a > 0 else em; t = 1 - v
    if e == 1.0: pass
    elif e == 2.0: t = t * t
    elif e == 0.5: t = math.sqrt(t)
    else: t = t ** e
    return rb * t

@njit(**J)
def loft(x, y, z, L, LF, LE, LT, i, cik):
    """Kutupsal kesit tablosu: ekseni x=0 düzleminde. cik[0..3] = s, açı (0 üst, pi alt), yarıçap R, r."""
    es, ns, ts, nt = L[i, 0], L[i, 1], L[i, 2], L[i, 3]; ds = LF[i, 0]; lo, hi = 0, ns - 1; yon = 1.0 if LE[es + ns - 1, 1] > LE[es, 1] else -1.0
    while hi - lo > 1:
        m = (lo + hi) >> 1
        if (LE[es + m, 1] - z) * yon > 0: hi = m
        else: lo = m
    u = lo + (z - LE[es + lo, 1]) / (LE[es + hi, 1] - LE[es + lo, 1]); u = 0.0 if u < 0 else (ns - 1.0 if u > ns - 1.0 else u); cy = cz = ty = tz = 0.0
    for it in range(6):
        j = int(u); j = ns - 2 if j > ns - 2 else j; t = u - j; w = crw(t); d = crd(t); cy = cz = ty = tz = 0.0
        for q in range(4):
            e = j - 1 + q; e = 0 if e < 0 else (ns - 1 if e > ns - 1 else e); e += es
            cy += w[q] * LE[e, 0]; cz += w[q] * LE[e, 1]; ty += d[q] * LE[e, 0]; tz += d[q] * LE[e, 1]
        if it == 5: break
        du = ((y - cy) * ty + (z - cz) * tz) / (ty * ty + tz * tz + 1e-18); u += du; u = 0.0 if u < 0 else (ns - 1.0 if u > ns - 1.0 else u)
        if abs(du) < 1e-4: it = 4
    l = 1 / math.sqrt(ty * ty + tz * tz); ty *= l; tz *= l
    if yon > 0: v = (y - cy) * tz - (z - cz) * ty   # yukarı bileşen
    else: v = -(y - cy) * tz + (z - cz) * ty
    c = (y - cy) * ty + (z - cz) * tz; r = math.sqrt(x * x + v * v); th = math.atan2(abs(x), v); f = th / math.pi * (nt - 1); k = int(f); k = nt - 2 if k > nt - 2 else k; tf = f - k
    j = int(u); j = ns - 2 if j > ns - 2 else j; t = u - j; w = crw(t); d = crd(t); e = crw(tf); g = crd(tf); R = Rs = Rt = 0.0
    for q in range(4):
        jj = j - 1 + q; jj = 0 if jj < 0 else (ns - 1 if jj > ns - 1 else jj); a = b = 0.0; o = ts + jj * nt
        for m in range(4):
            kk = k - 1 + m; kk = -kk if kk < 0 else (2 * (nt - 1) - kk if kk > nt - 1 else kk); T = LT[o + kk]; a += e[m] * T; b += g[m] * T
        R += w[q] * a; Rs += d[q] * a; Rt += w[q] * b
    Rs /= ds; Rt *= (nt - 1) / math.pi; cik[0] = u * ds; cik[1] = th; cik[2] = R; cik[3] = r; q = max(R, 0.3 * r) + 1e-6
    d_ = (r - R) / math.sqrt(1 + Rs * Rs + (Rt / q) ** 2)
    if (u <= 0 or u >= ns - 1) and abs(c) > 1e-6: return math.sqrt(d_ * d_ + c * c) if d_ > 0 else max(abs(c), d_)
    return d_

@njit(**JI)
def tabdeg(T, o, n, f):  # düzgün aralıklı tek boyutlu tablo, kübik
    f = 0.0 if f < 0 else (n - 1.0 if f > n - 1.0 else f); j = int(f); j = n - 2 if j > n - 2 else j; w = crw(f - j); r = 0.0
    for q in range(4):
        e = j - 1 + q; e = 0 if e < 0 else (n - 1 if e > n - 1 else e); r += w[q] * T[o + e]
    return r

@njit(**J)
def nokta(x, y, z, A, act, na, D, H, C):
    """Bir noktada programı yürüt. act[:na]: bu bölgede etkili işlemlerin sırası. D: uzaklık yazmaçları, H: kabartma yazmaçları, C: gövde koordinatları (s, açı, R, r)."""
    oi, of, pi, pf, O, L, LF, LE, LT, TB = A; x = abs(x)
    for q in range(D.shape[0]): D[q] = 1e3
    for q in range(H.shape[0]): H[q] = 0.0
    C[0] = C[1] = C[2] = C[3] = 0.0
    for q in range(na):
        i = act[q]; k = oi[i, 0]; a = oi[i, 1]; b = oi[i, 2]; p = oi[i, 3]
        if k == KATI: D[a] = smin(D[a], kati(x, y, z, O, pi[p, 0], pi[p, 1], pf[p, 0], pf[p, 3]), of[i, 0])
        elif k == OY: D[a] = smax(D[a], -kati(x, y, z, O, pi[p, 0], pi[p, 1], pf[p, 0], pf[p, 3]), of[i, 0])
        elif k == KABART: H[a] = hmax(H[a], kabart(x, y, z, O, pi[p, 0], pi[p, 1], pf[p, 1], pf[p, 2], pf[p, 4], pf[p, 3]), of[i, 0])
        elif k == EKLE: H[a] += of[i, 1] * kabart(x, y, z, O, pi[p, 0], pi[p, 1], pf[p, 1], pf[p, 2], pf[p, 4], pf[p, 3])
        elif k == UYGULA: D[a] -= H[b]; H[b] = 0.0
        elif k == BIRLES: D[a] = smin(D[a], D[b], of[i, 0])
        elif k == LOFT: D[a] = smin(D[a], loft(x, y, z, L, LF, LE, LT, p, C), of[i, 0])
        elif k == CIKAR: D[a] = smax(D[a], -D[b], of[i, 0])
        elif k == KESIS: D[a] = smax(D[a], D[b], of[i, 0])
        elif k == SIFIR: D[a] = 1e3
        elif k == TASI: D[a] = D[b]
        elif k == DUZLEM: D[a] = smax(D[a], of[i, 1] * x + of[i, 2] * y + of[i, 3] * z - of[i, 4], of[i, 0])
        elif k == EGRIKES:  # ağız yarığı: |y - m(z)| < g(z)/2 oyulur. of: k, z0, dz ; p: tablo başı (m, g), b: uzunluk
            u = (z - of[i, 1]) / of[i, 2]
            if u < b - 1:
                m = tabdeg(TB, p, b, u); e = tabdeg(TB, p + b, b, u); D[a] = smax(D[a], 0.5 * e - abs(y - m), of[i, 0])
        elif k == GURULTU:  # of: -, genlik, sıklık x,y,z, tohum, merkez xyz, yarıçap (0: her yer)
            m = 1.0
            if of[i, 9] > 0:
                e = math.sqrt((x - of[i, 6]) ** 2 + (y - of[i, 7]) ** 2 + (z - of[i, 8]) ** 2) / of[i, 9]; m = 0.0 if e >= 1 else (1 - e * e) ** 2
            if m > 0: H[a] += m * of[i, 1] * (gur(x * of[i, 2], y * of[i, 3], z * of[i, 4], int(of[i, 5])) + 0.45 * gur(x * of[i, 2] * 2.1 + 5.2, y * of[i, 3] * 2.1, z * of[i, 4] * 2.1, int(of[i, 5]) + 1))
        elif k == KIRIS: H[a] += kirisik(x, y, z, of[i])
        elif k == HALKA: H[a] += halka(C, x, y, z, of[i], TB, p, b)
        elif k == SKUT: H[a] = skut(H[a], C, x, y, z, of[i], TB, p, b)
        elif k == CUKUR:  # yumuşak küresel çukur ya da şişlik: of: -, genlik(+ şişlik), cx,cy,cz, rx,ry,rz, us
            e = ((x - of[i, 2]) / of[i, 5]) ** 2 + ((y - of[i, 3]) / of[i, 6]) ** 2 + ((z - of[i, 4]) / of[i, 7]) ** 2
            if e < 1: H[a] += of[i, 1] * (1 - e) ** of[i, 8]
        elif k == DUDAK: H[a] += dudak(x, y, z, of[i], TB, p, b)
    return D[0]

@njit(**J)
def kirisik(x, y, z, f):
    """Eklem kırışığı: merkez c, aralık yönü a (kıvrımlara dik), yüzey normali n; yarıçaplar ra (a boyunca), rt (kıvrım boyunca), derinlik rn. f: -, genlik, cx,cy,cz, ax,ay,az, tx,ty,tz, ra, rt, rn, aralik, keskin, tohum, yelpaze"""
    qx, qy, qz = x - f[2], y - f[3], z - f[4]; ax, ay, az, tx, ty, tz = f[5], f[6], f[7], f[8], f[9], f[10]; nx, ny, nz = ay * tz - az * ty, az * tx - ax * tz, ax * ty - ay * tx
    a = qx * ax + qy * ay + qz * az; t = qx * tx + qy * ty + qz * tz; n = qx * nx + qy * ny + qz * nz; m = (a / f[11]) ** 2 + (t / f[12]) ** 2 + (n / f[13]) ** 2
    if m >= 1: return 0.0
    m = (1 - m); m = m * m * (3 - 2 * m); s = int(f[16]); yel = 1 + f[17] * t / f[12]; w = a / yel
    w += 0.42 * f[14] * gur(t / f[12] * 1.7, a / f[14] * 0.45, 3.3, s) + 0.18 * f[14] * gur(t / f[12] * 5.1, a / f[14] * 0.8, 7.7, s + 1); w /= f[14]; j = math.floor(w); r = w - j
    g = 0.55 + 0.75 * ras(int(j) + 500, s); u = gur(t / f[12] * 2.2, float(j) * 3.7, 1.5, s + 3); g *= max(0.0, min(1.0, 0.75 + 0.9 * u))
    r = 1 - abs(2 * r - 1); r = r ** f[15]  # tepe yuvarlak, dip keskin
    return f[1] * m * g * (r - 0.35)

@njit(**J)
def halka(C, x, y, z, f, TB, p, n):
    """Boyunu/kuyruğu saran deri kıvrımları (gövde koordinatında). f: -, genlik, s0, s1, aci0, aci1 (rad), aralik, keskin, tohum, eğim, V biçimi"""
    s, th, R = C[0], C[1], C[2]
    if s < f[2] or s > f[3]: return 0.0
    m = min(1.0, min(s - f[2], f[3] - s) / (0.28 * (f[3] - f[2]))); m = m * m * (3 - 2 * m); g = 1.0 if th > f[5] - 1e-9 and f[5] > 3.1 else adim(f[5], f[5] - 0.5, th); g *= 1.0 if f[4] < 0.05 else adim(f[4], f[4] + 0.5, th); m *= g
    if m <= 0: return 0.0
    T = int(f[8]); w = s + f[9] * (th - 1.57) + f[10] * abs(th - 1.57) + 0.55 * f[6] * gur(th * 1.3, s / f[6] * 0.35, 1.1, T) + 0.22 * f[6] * gur(th * 4.1, s / f[6] * 0.7, 5.1, T + 1); w /= f[6]; j = math.floor(w); r = w - j
    g = 0.5 + 0.8 * ras(int(j) + 900, T); u = gur(th * 1.9, float(j) * 3.1, 2.5, T + 3); g *= max(0.0, min(1.0, 0.7 + 1.1 * u)); r = 1 - abs(2 * r - 1); r = r ** f[7]
    return f[1] * m * g * (r - 0.35)

@njit(**J)
def skut(h, C, x, y, z, f, TB, p, n):
    """Karın plakaları. TB[p + 3*i]: s boyunca sıra numarası S(s), yarı genişlik (yay uzunluğu), basamak yüksekliği. f: -, ds, yaylanma, kenar payı, tohum"""
    s, th, R, r = C[0], C[1], C[2], C[3]; u = s / f[1]
    if u < 0 or u > n - 1: return h
    W = tabdeg(TB, p + n, n, u); K = tabdeg(TB, p + 2 * n, n, u)
    if W < 0.02 or K < 1e-4: return h
    a = (math.pi - th) * max(R, 0.02); v = a / W
    if v > 1.35: return h
    T = int(f[4]); vv = min(v, 1.0); S = tabdeg(TB, p, n, u) + f[2] * vv * vv + 0.05 * gur(v * 2.3 * (1 if x >= 0 else -1), s * 2.1, 0.3, T); j = math.floor(S); q = S - j; rj = ras(int(j) + 77, T)
    ken = 1.0 + 0.05 * (rj - 0.5); d = v / ken  # yan kenar
    if d >= 1:  # plaka dışı: ince bir oluk, sonra deri
        e = (d - 1) / 0.35
        return h * (0.4 + 0.6 * adim(0.0, 1.0, e)) - 0.35 * K * (1 - e) ** 2 if e < 1 else h
    on = 0.12 + 0.88 * q ** 0.75; on += (0.42 - on) * adim(0.62, 1.0, d); pit = f[1] / max(1e-4, tabdeg(TB, p, n, u + 0.5) - tabdeg(TB, p, n, u - 0.5)); arka = min(1.0, (1 - q) / max(0.07, 0.030 / pit)); arka = math.sqrt(max(0.0, 1 - (1 - arka) ** 2)); yan = min(1.0, (1 - d) / 0.13); yan = math.sqrt(max(0.0, 1 - (1 - yan) ** 2))
    orta = 0.10 * (1 - min(1.0, abs(d) / 0.35)) ** 2  # hafif orta çıkıntı
    return K * (on * (0.85 + 0.3 * rj) + orta) * arka * yan - 0.35 * K * (1 - yan) + 0.4 * h

@njit(**J)
def dudak(x, y, z, f, TB, p, n):
    """Ağız çizgisinin altında yüzeyi içe çek (üst dudak alt çenenin üstüne biner). TB: m(z), içe çekme(z). f: -, z0, dz, geçiş"""
    u = (z - f[1]) / f[2]
    if u >= n - 1: return 0.0
    m = tabdeg(TB, p, n, u); e = tabdeg(TB, p + n, n, u); return -e * adim(m + f[3], m - f[3], y)

@njit(**J)
def ele_(cx, cy, cz, R, A, act, on, non):
    """Merkezi c, yarıçapı R olan bölgede etkisi olabilecek işlemleri seç. on[:non] verilirse yalnız onların içinden."""
    oi, of, pi, pf, O, L, LF, LE, LT, TB = A; na = 0; cx = abs(cx)
    for i_ in range(oi.shape[0] if non < 0 else non):
        i = i_ if non < 0 else on[i_]; k = oi[i, 0]
        if k <= EKLE:
            p = oi[i, 3]; s0 = pi[p, 0]; n = pi[p, 1]; en = 1e30
            for j in range(n - 1):
                a = s0 + 1 + j; b = a + 1; ax, ay, az = O[a, 0], O[a, 1], O[a, 2]; dx, dy, dz = O[b, 0] - ax, O[b, 1] - ay, O[b, 2] - az; px, py, pz = cx - ax, cy - ay, cz - az
                t = (px * dx + py * dy + pz * dz) / (dx * dx + dy * dy + dz * dz + 1e-18); t = 0.0 if t < 0 else (1.0 if t > 1 else t); m = math.sqrt((px - t * dx) ** 2 + (py - t * dy) ** 2 + (pz - t * dz) ** 2) - max(O[a, 11], O[b, 11])
                if m < en: en = m
            if en > 1.12 * R + 1.7 * of[i, 19] + 0.03: continue
        elif k == KIRIS:
            if math.sqrt((cx - of[i, 2]) ** 2 + (cy - of[i, 3]) ** 2 + (cz - of[i, 4]) ** 2) > R + max(of[i, 11], max(of[i, 12], of[i, 13])): continue
        elif k == CUKUR:
            if math.sqrt((cx - of[i, 2]) ** 2 + (cy - of[i, 3]) ** 2 + (cz - of[i, 4]) ** 2) > R + max(of[i, 5], max(of[i, 6], of[i, 7])): continue
        elif k == GURULTU and of[i, 9] > 0:
            if math.sqrt((cx - of[i, 6]) ** 2 + (cy - of[i, 7]) ** 2 + (cz - of[i, 8]) ** 2) > R + of[i, 9]: continue
        act[na] = i; na += 1
    return na

@njit(**J)
def ele(cx, cy, cz, R, A, act): return ele_(cx, cy, cz, R, A, act, act, -1)

ND, NH = 12, 8
@njit(parallel=True, **J)
def deger(P, A, reg=0, paket=48):
    """Noktalarda alan değeri. Ardışık noktalar birbirine yakınsa hızlıdır (paket paket elenir)."""
    n = len(P); out = np.empty(n); nop = A[0].shape[0]
    for b in prange((n + paket - 1) // paket):
        i0 = b * paket; i1 = min(n, i0 + paket); act = np.empty(nop, np.int64); D = np.empty(ND); H = np.empty(NH); C = np.empty(4); cx = cy = cz = 0.0
        for i in range(i0, i1): cx += abs(P[i, 0]); cy += P[i, 1]; cz += P[i, 2]
        m = i1 - i0; cx /= m; cy /= m; cz /= m; R = 0.0
        for i in range(i0, i1): R = max(R, (abs(P[i, 0]) - cx) ** 2 + (P[i, 1] - cy) ** 2 + (P[i, 2] - cz) ** 2)
        na = ele(cx, cy, cz, math.sqrt(R) + 0.02, A, act)
        for i in range(i0, i1): nokta(P[i, 0], P[i, 1], P[i, 2], A, act, na, D, H, C); out[i] = D[reg]
    return out

@njit(**J)
def deger_s(P, A, reg=0, paket=48):
    """Noktalarda alan değeri. Ardışık noktalar birbirine yakınsa hızlıdır (paket paket elenir)."""
    n = len(P); out = np.empty(n); nop = A[0].shape[0]
    for b in range((n + paket - 1) // paket):
        i0 = b * paket; i1 = min(n, i0 + paket); act = np.empty(nop, np.int64); D = np.empty(ND); H = np.empty(NH); C = np.empty(4); cx = cy = cz = 0.0
        for i in range(i0, i1): cx += abs(P[i, 0]); cy += P[i, 1]; cz += P[i, 2]
        m = i1 - i0; cx /= m; cy /= m; cz /= m; R = 0.0
        for i in range(i0, i1): R = max(R, (abs(P[i, 0]) - cx) ** 2 + (P[i, 1] - cy) ** 2 + (P[i, 2] - cz) ** 2)
        na = ele(cx, cy, cz, math.sqrt(R) + 0.02, A, act)
        for i in range(i0, i1): nokta(P[i, 0], P[i, 1], P[i, 2], A, act, na, D, H, C); out[i] = D[reg]
    return out

@njit(parallel=True, **J)
def govde_koor(P, A, li):
    """Noktaların loft (gövde) koordinatları: s, açı, R, r"""
    n = len(P); out = np.empty((n, 4))
    for i in prange(n):
        C = np.empty(4); loft(abs(P[i, 0]), P[i, 1], P[i, 2], A[5], A[6], A[7], A[8], li, C); out[i] = C
    return out

@njit(parallel=True, **J)
def egim(P, A, reg=0, e=0.002, paket=48):
    """Değer ve gradyan (dört yüzlü farkı)."""
    n = len(P); G = np.empty((n, 3)); V = np.empty(n); nop = A[0].shape[0]
    for b in prange((n + paket - 1) // paket):
        i0 = b * paket; i1 = min(n, i0 + paket); act = np.empty(nop, np.int64); D = np.empty(ND); H = np.empty(NH); C = np.empty(4); cx = cy = cz = 0.0
        for i in range(i0, i1): cx += abs(P[i, 0]); cy += P[i, 1]; cz += P[i, 2]
        m = i1 - i0; cx /= m; cy /= m; cz /= m; R = 0.0
        for i in range(i0, i1): R = max(R, (abs(P[i, 0]) - cx) ** 2 + (P[i, 1] - cy) ** 2 + (P[i, 2] - cz) ** 2)
        na = ele(cx, cy, cz, math.sqrt(R) + 0.02, A, act)
        for i in range(i0, i1):
            x, y, z = P[i, 0], P[i, 1], P[i, 2]
            nokta(x + e, y - e, z - e, A, act, na, D, H, C); a = D[reg]; nokta(x - e, y - e, z + e, A, act, na, D, H, C); b_ = D[reg]; nokta(x - e, y + e, z - e, A, act, na, D, H, C); c = D[reg]; nokta(x + e, y + e, z + e, A, act, na, D, H, C); d = D[reg]
            G[i, 0] = (a - b_ - c + d) / (4 * e); G[i, 1] = (-a - b_ + c + d) / (4 * e); G[i, 2] = (-a + b_ - c + d) / (4 * e); V[i] = (a + b_ + c + d) / 4
    return V, G

@njit(**J)
def egim_s(P, A, reg=0, e=0.002, paket=48):
    """Değer ve gradyan (dört yüzlü farkı)."""
    n = len(P); G = np.empty((n, 3)); V = np.empty(n); nop = A[0].shape[0]
    for b in range((n + paket - 1) // paket):
        i0 = b * paket; i1 = min(n, i0 + paket); act = np.empty(nop, np.int64); D = np.empty(ND); H = np.empty(NH); C = np.empty(4); cx = cy = cz = 0.0
        for i in range(i0, i1): cx += abs(P[i, 0]); cy += P[i, 1]; cz += P[i, 2]
        m = i1 - i0; cx /= m; cy /= m; cz /= m; R = 0.0
        for i in range(i0, i1): R = max(R, (abs(P[i, 0]) - cx) ** 2 + (P[i, 1] - cy) ** 2 + (P[i, 2] - cz) ** 2)
        na = ele(cx, cy, cz, math.sqrt(R) + 0.02, A, act)
        for i in range(i0, i1):
            x, y, z = P[i, 0], P[i, 1], P[i, 2]
            nokta(x + e, y - e, z - e, A, act, na, D, H, C); a = D[reg]; nokta(x - e, y - e, z + e, A, act, na, D, H, C); b_ = D[reg]; nokta(x - e, y + e, z - e, A, act, na, D, H, C); c = D[reg]; nokta(x + e, y + e, z + e, A, act, na, D, H, C); d = D[reg]
            G[i, 0] = (a - b_ - c + d) / (4 * e); G[i, 1] = (-a - b_ + c + d) / (4 * e); G[i, 2] = (-a + b_ - c + d) / (4 * e); V[i] = (a + b_ + c + d) / 4
    return V, G

def izdusur(P, A, reg=0, tur=6, adim_=0.9):
    """Noktaları yüzeye indir (Newton)."""
    P = np.array(P, float)
    for _ in range(tur):
        v, g = egim_s(P, A, reg, 0.003, 8); n2 = np.maximum((g ** 2).sum(1), .09); d = v / n2; m = np.minimum(1, .12 / np.maximum(np.abs(d) * np.sqrt(n2), 1e-9)); P -= adim_ * (d * m)[:, None] * g
    v, g = egim_s(P, A, reg, 0.003, 8); return P, g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)

@njit(parallel=True, **J)
def _blok_sec(M, A, R, pay):
    """Blok merkezlerinde alan küçükse blok etkindir."""
    n = len(M); ok = np.zeros(n, np.uint8); nop = A[0].shape[0]
    for i in prange(n):
        act = np.empty(nop, np.int64); D = np.empty(ND); H = np.empty(NH); C = np.empty(4); na = ele(M[i, 0], M[i, 1], M[i, 2], R, A, act)
        if abs(nokta(M[i, 0], M[i, 1], M[i, 2], A, act, na, D, H, C)) < pay * R + 0.02: ok[i] = 1
    return ok

@njit(parallel=True, **J)
def _blok_deg(I, o, h, A):
    """Her etkin 8'lik bloğun 9^3 köşesinde alan (float32)."""
    n = len(I); V = np.empty((n, 9, 9, 9), np.float32); nop = A[0].shape[0]; R4 = 2 * h * 1.7321
    for b in prange(n):
        act = np.empty(nop, np.int64); ac2 = np.empty(nop, np.int64); D = np.empty(ND); H = np.empty(NH); C = np.empty(4); x0, y0, z0 = o[0] + I[b, 0] * 8 * h, o[1] + I[b, 1] * 8 * h, o[2] + I[b, 2] * 8 * h
        na = ele(x0 + 4 * h, y0 + 4 * h, z0 + 4 * h, 4 * h * 1.7321, A, act); dol = np.zeros((9, 9, 9), np.uint8)
        for a in range(2):
            for c in range(2):
                for d in range(2):
                    m = nokta(x0 + (4 * a + 2) * h, y0 + (4 * c + 2) * h, z0 + (4 * d + 2) * h, A, act, na, D, H, C); yakn = abs(m) < 1.9 * R4 + 0.006
                    if yakn: na2 = ele_(x0 + (4 * a + 2) * h, y0 + (4 * c + 2) * h, z0 + (4 * d + 2) * h, R4, A, ac2, act, na)
                    for i in range(4 * a, 4 * a + 5):
                        for j in range(4 * c, 4 * c + 5):
                            for k in range(4 * d, 4 * d + 5):
                                if dol[i, j, k] == 2: continue
                                if yakn: V[b, i, j, k] = nokta(x0 + i * h, y0 + j * h, z0 + k * h, A, ac2, na2, D, H, C); dol[i, j, k] = 2
                                elif dol[i, j, k] == 0: V[b, i, j, k] = m; dol[i, j, k] = 1
    return V

@njit(**J)
def _esitle(V, I, HT, nb_):
    """Ortak köşelerde komşu bloklar aynı değeri görsün: köşenin sahibi onu 0..7 aralığında tutan bloktur."""
    for b in range(len(I)):
        for di in range(2):
            for dj in range(2):
                for dk in range(2):
                    if di + dj + dk == 0: continue
                    a0, a1, a2 = I[b, 0] + di, I[b, 1] + dj, I[b, 2] + dk
                    if a0 >= nb_[0] or a1 >= nb_[1] or a2 >= nb_[2]: continue
                    c = HT[a0, a1, a2]
                    if c < 0: continue
                    for i in range(8 * di, 8 + di):
                        for j in range(8 * dj, 8 + dj):
                            for k in range(8 * dk, 8 + dk): V[b, i, j, k] = V[c, i - 8 * di, j - 8 * dj, k - 8 * dk]

@njit(**J)
def _belirsiz(V, I, HT, nb_):
    """Köşegen iki köşesi içeride, ikisi dışarıda kalan ızgara yüzleri çoklu kenar doğurur: en küçük değerli köşenin işareti çevrilir. Döner: çevrilen sayısı."""
    say = 0
    for b in range(len(I)):
        for e in range(3):
            for i in range(9):
                for j in range(8):
                    for k in range(8):
                        c = np.empty((4, 3), np.int64)
                        for q in range(4):
                            u, w = ((0, 0), (1, 0), (1, 1), (0, 1))[q]
                            c[q, e] = i; c[q, (e + 1) % 3] = j + u; c[q, (e + 2) % 3] = k + w
                        v0, v1, v2, v3 = V[b, c[0, 0], c[0, 1], c[0, 2]], V[b, c[1, 0], c[1, 1], c[1, 2]], V[b, c[2, 0], c[2, 1], c[2, 2]], V[b, c[3, 0], c[3, 1], c[3, 2]]
                        if (v0 < 0) != (v2 < 0) or (v1 < 0) != (v3 < 0) or (v0 < 0) == (v1 < 0): continue
                        m = 0; en = abs(v0)
                        if abs(v1) < en: m = 1; en = abs(v1)
                        if abs(v2) < en: m = 2; en = abs(v2)
                        if abs(v3) < en: m = 3; en = abs(v3)
                        d0, d1, d2 = c[m, 0] >> 3, c[m, 1] >> 3, c[m, 2] >> 3; a0, a1, a2 = I[b, 0] + d0, I[b, 1] + d1, I[b, 2] + d2; t = b
                        if d0 + d1 + d2 > 0:
                            t = HT[a0, a1, a2] if (a0 < nb_[0] and a1 < nb_[1] and a2 < nb_[2]) else -1
                            if t < 0: t = b; d0 = d1 = d2 = 0
                        x = V[t, c[m, 0] - 8 * d0, c[m, 1] - 8 * d1, c[m, 2] - 8 * d2]; V[t, c[m, 0] - 8 * d0, c[m, 1] - 8 * d1, c[m, 2] - 8 * d2] = -x if abs(x) < 1e-5 else (-1e-5 if x > 0 else 1e-5); say += 1
    return say

def _duzelt(V, I, HT, nb_):
    _esitle(V, I, HT, nb_)
    for _ in range(12):
        if _belirsiz(V, I, HT, nb_) == 0: break
        _esitle(V, I, HT, nb_)

@njit(**J)
def _kose(V, I, o, h, sinir):
    """Hücre köşeleri (surface nets): hücre içindeki kesişmelerin ortalaması."""
    n = len(I); ID = np.full((n, 8, 8, 8), -1, np.int32); say = 0
    for b in range(n):
        for i in range(8):
            for j in range(8):
                for k in range(8):
                    s = 0
                    for q in range(8):
                        if V[b, i + (q & 1), j + ((q >> 1) & 1), k + (q >> 2)] < 0: s += 1
                    if 0 < s < 8: ID[b, i, j, k] = say; say += 1
    P = np.empty((say, 3)); HC = np.empty((say, 3), np.int32)
    for b in range(n):
        for i in range(8):
            for j in range(8):
                for k in range(8):
                    v = ID[b, i, j, k]
                    if v < 0: continue
                    sx = sy = sz = 0.0; m = 0
                    for q in range(8):
                        a0, a1, a2 = q & 1, (q >> 1) & 1, q >> 2; f0 = V[b, i + a0, j + a1, k + a2]
                        for e in range(3):
                            if (q >> e) & 1: continue
                            b0, b1, b2 = a0 + (e == 0), a1 + (e == 1), a2 + (e == 2); f1 = V[b, i + b0, j + b1, k + b2]
                            if (f0 < 0) != (f1 < 0): t = f0 / (f0 - f1); sx += a0 + t * (b0 - a0); sy += a1 + t * (b1 - a1); sz += a2 + t * (b2 - a2); m += 1
                    gi, gj, gk = I[b, 0] * 8 + i, I[b, 1] * 8 + j, I[b, 2] * 8 + k; P[v, 0] = o[0] + (gi + sx / m) * h; P[v, 1] = o[1] + (gj + sy / m) * h; P[v, 2] = o[2] + (gk + sz / m) * h; HC[v, 0] = gi; HC[v, 1] = gj; HC[v, 2] = gk
    return ID, P, HC

@njit(**J)
def _dortgen(V, I, ID, HT, nb_, simx):
    """İşaret değiştiren her kenar için bir dörtgen."""
    n = len(I); F = np.empty((4 * n * 200, 4), np.int32); say = 0; eksik = 0; EB = np.zeros((nb_[0], nb_[1], nb_[2]), np.uint8)
    for b in range(n):
        for i in range(8):
            for j in range(8):
                for k in range(8):
                    ic = V[b, i, j, k] < 0
                    for e in range(3):
                        if ic == (V[b, i + (e == 0), j + (e == 1), k + (e == 2)] < 0): continue
                        c = np.empty(4, np.int64); tam = True
                        for q in range(4):  # kenarı çevreleyen dört hücre
                            u, w = ((0, 0), (-1, 0), (-1, -1), (0, -1))[q]; g = [I[b, 0] * 8 + i, I[b, 1] * 8 + j, I[b, 2] * 8 + k]; g[(e + 1) % 3] += u; g[(e + 2) % 3] += w
                            if g[0] < 0 or g[1] < 0 or g[2] < 0: tam = False; break
                            bi, bj, bk = g[0] >> 3, g[1] >> 3, g[2] >> 3
                            if bi >= nb_[0] or bj >= nb_[1] or bk >= nb_[2]: tam = False; break
                            bb = HT[bi, bj, bk]
                            if bb < 0: tam = False; eksik += 1; EB[bi, bj, bk] = 1; break
                            c[q] = ID[bb, g[0] & 7, g[1] & 7, g[2] & 7]
                            if c[q] < 0: tam = False; eksik += 1; break
                        if not tam: continue
                        if say >= len(F): F2 = np.empty((2 * len(F), 4), np.int32); F2[:len(F)] = F; F = F2
                        if ic: F[say, 0] = c[0]; F[say, 1] = c[1]; F[say, 2] = c[2]; F[say, 3] = c[3]
                        else: F[say, 0] = c[3]; F[say, 1] = c[2]; F[say, 2] = c[1]; F[say, 3] = c[0]
                        say += 1
    return F[:say].copy(), eksik, EB

@njit(**J)
def _ucgen(P, Q):
    F = np.empty((2 * len(Q), 3), np.int32)
    for i in range(len(Q)):
        a, b, c, d = Q[i]; k1 = k2 = 0.0
        for q in range(3): k1 += (P[a, q] - P[c, q]) ** 2; k2 += (P[b, q] - P[d, q]) ** 2
        if k1 <= k2: F[2 * i] = (a, b, c); F[2 * i + 1] = (a, c, d)
        else: F[2 * i] = (a, b, d); F[2 * i + 1] = (b, c, d)
    return F

@njit(**J)
def _ortala(P, Q, n):  # dörtgen kenar komşularının ortalaması
    S = np.zeros((n, 3)); K = np.zeros(n)
    for i in range(len(Q)):
        for e in range(4):
            a, b = Q[i, e], Q[i, (e + 1) & 3]
            for q in range(3): S[a, q] += P[b, q]; S[b, q] += P[a, q]
            K[a] += 1; K[b] += 1
    for i in range(n):
        for q in range(3): S[i, q] = S[i, q] / K[i] if K[i] > 0 else P[i, q]
    return S

def cikar(A, h, kutu, kes=(0, 0, 0, 0), tur=3, sessiz=False):
    """Sağ yarımın ağını çıkar. kutu: ((x1),(y0,y1),(z0,z1)); x hep 0'dan başlar (hücre 0'ın merkezi x=0). kes: kutunun y0,y1,z0,z1 yüzlerinden hangisi başka ağla dikilecek (1)."""
    import time; t0 = time.time(); (x1,), (y0, y1), (z0, z1) = kutu
    if kes[3] and not kes[2]: z0 = z1 - math.ceil((z1 - z0) / h / 8) * 8 * h  # dikiş düzlemi köşe düzlemine denk gelsin
    if kes[1] and not kes[0]: y0 = y1 - math.ceil((y1 - y0) / h / 8) * 8 * h
    o = np.array([-h / 2, y0, z0]); n8 = [int(math.ceil((u - v) / h / 8 - 1e-6)) for u, v in ((x1, -h / 2), (y1, y0), (z1, z0))]; n8 = [max(1, k) for k in n8]
    B = np.stack(np.meshgrid(*[np.arange((k + 3) // 4) for k in n8], indexing='ij'), -1).reshape(-1, 3); ok = _blok_sec(o + (B * 32 + 16) * h, A, 16 * h * 1.7321, 1.6).astype(bool); B = B[ok]
    alt = np.stack(np.meshgrid(*[np.arange(4)] * 3, indexing='ij'), -1).reshape(-1, 3); I = (B[:, None] * 4 + alt[None]).reshape(-1, 3); I = I[(I < np.array(n8)).all(1)]; ok = _blok_sec(o + (I * 8 + 4) * h, A, 4 * h * 1.7321, 1.7).astype(bool); I = I[ok].astype(np.int64); t1 = time.time()
    V = _blok_deg(I, o, h, A); V[V == 0] = 1e-9; t2 = time.time(); HT = np.full(n8, -1, np.int32); HT[tuple(I.T)] = np.arange(len(I)); _duzelt(V, I, HT, np.array(n8)); ID, P, HC = _kose(V, I, o, h, None); Q, eksik, EB = _dortgen(V, I, ID, HT, np.array(n8), 1)
    for _ in range(8):  # yüzeyin kaçtığı komşu blokları ekle
        if not EB.any(): break
        Y = np.argwhere(EB).astype(np.int64); V2 = _blok_deg(Y, o, h, A); V2[V2 == 0] = 1e-9; I = np.concatenate([I, Y]); V = np.concatenate([V, V2]); HT[tuple(I.T)] = np.arange(len(I)); _duzelt(V, I, HT, np.array(n8)); ID, P, HC = _kose(V, I, o, h, None); Q, eksik, EB = _dortgen(V, I, ID, HT, np.array(n8), 1)
    t3 = time.time()
    orta = HC[:, 0] == 0; sinir = np.zeros(len(P), bool); ny, nz = n8[1] * 8, n8[2] * 8
    # sınır köşeleri: dikiş düzlemine komşu hücreler yerinde kalır (yalnız düzlem içinde kayar)
    skay = np.ones(len(P)); 
    SM = [HC[:, 1] == 0, HC[:, 1] == ny - 1, HC[:, 2] == 0, HC[:, 2] == nz - 1]
    for q in range(4):
        if kes[q]: sinir |= SM[q]
    skay[sinir] = 0; P[orta, 0] = 0
    for t in range(tur):
        v, g = egim(P, A, 0, .25 * h); n2 = np.maximum((g ** 2).sum(1), .2); nn = g / np.sqrt(n2)[:, None]; dl = np.clip(v / n2, -.6 * h, .6 * h); P -= dl[:, None] * g; P[orta, 0] = 0
        if t < tur - 1: S = _ortala(P, Q, len(P)) - P; S -= (S * nn).sum(1, keepdims=True) * nn; P += (.55 * skay)[:, None] * S; P[orta, 0] = 0
    F = _ucgen(P, Q); t4 = time.time()
    if not sessiz: print(f'  ağ h={h*1000:.1f}mm: {len(I)} blok, {len(P)} köşe, {len(F)} üçgen, eksik {eksik}, süre blok {t1-t0:.1f} alan {t2-t1:.1f} ağ {t3-t2:.1f} izdüşüm {t4-t3:.1f} s', flush=True)
    return P, F, orta, SM

# ---- dikiş ----
def _zincir(P, F, dz):
    """Sınır kenarlarından (tek üçgene ait) dikiş düzlemindeki zincirler; yönü üçgenin yönü."""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]).astype(np.int64); K = np.minimum(E[:, 0], E[:, 1]) * (len(P) + 1) + np.maximum(E[:, 0], E[:, 1]); u, ix, c = np.unique(K, return_index=True, return_counts=True); E = E[ix[c == 1]]; E = E[dz[E[:, 0]] & dz[E[:, 1]]]
    son = dict(); 
    for a, b in E: son.setdefault(int(a), []).append(int(b))
    gel = {int(b) for a, b in E}; kalan = {int(a) for a, b in E}; L = []
    while kalan:
        bas = [a for a in kalan if a not in gel]; a = bas[0] if bas else next(iter(kalan)); z = [a]
        while a in son and son[a]:
            b = son[a].pop(); kalan.discard(a) if not son[a] else None; z.append(b); a = b
            if b == z[0]: break
        else: kalan.discard(a)
        L.append(z)
    return [z for z in L if len(z) > 3]

def dik(P1, F1, s1, P2, F2, s2):
    """İki yarım ağı dikiş düzlemindeki sınır zincirlerinden fermuar gibi kapat."""
    n1 = len(P1); P = np.concatenate([P1, P2]); F = [F1, F2 + n1]; Z1 = _zincir(P1, F1, s1); Z2 = _zincir(P2, F2, s2); T = []
    for a in Z1:
        ka = a[0] == a[-1]; m = P1[a].mean(0); b = min(Z2, key=lambda q: ((P2[q].mean(0) - m) ** 2).sum()); Z2 = [q for q in Z2 if q is not b]; A_ = list(a); B_ = [i + n1 for i in b][::-1]
        if ka:  # kapalı halka: en yakın çiftten başlat
            A_ = A_[:-1]; B_ = B_[:-1]; d = ((P[A_][:, None] - P[B_][None]) ** 2).sum(-1); i, j = np.unravel_index(d.argmin(), d.shape); A_ = A_[i:] + A_[:i + 1]; B_ = B_[j:] + B_[:j + 1]
        i = j = 0
        while i < len(A_) - 1 or j < len(B_) - 1:
            da = ((P[A_[i + 1]] - P[B_[j]]) ** 2).sum() if i < len(A_) - 1 else 1e9; db = ((P[A_[i]] - P[B_[j + 1]]) ** 2).sum() if j < len(B_) - 1 else 1e9
            if da <= db: T.append((A_[i + 1], A_[i], B_[j])); i += 1
            else: T.append((A_[i], B_[j], B_[j + 1])); j += 1
    return P, np.concatenate(F + [np.array(T, np.int32).reshape(-1, 3)]), len(Z2)
