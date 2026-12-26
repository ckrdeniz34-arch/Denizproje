"""Ak Dev'in örtük yontusu: her parça (kemiğe bağlı bir kaya kütlesi) ilkellerden (elips, konik kapsül, yuvarlak kutu; her biri düzlemlerle yontulur) kurulur,
üstüne tabakalı kaya kabartması (sert ve yumuşak tabakalar, dikey ek yerleri, bloklar), yarıklar, buz dişlisi ve kar yastığı eklenir. Izgarada yüzey ağı (surface nets) çıkarılır.
Eksenler oyununki: ileri -Z, sağ +X, yukarı +Y, metre. Kök iki ayağın arasında yerde."""
import numpy as np, numba as nb, math
from numba import njit, prange
nb.set_num_threads(3)
J = dict(fastmath=True, cache=True, nogil=True); JI = dict(fastmath=True, cache=True, nogil=True, inline='always')
ELIPS, KAPSUL, KUTU = 0, 1, 2
# ilkel satırı: 0 tür, 1 kip (0 ekle, 1 çıkar), 2 yumuşaklık k, 3-5 merkez, 6-8 yarıçap (kapsül: alt r, yarı boy, üst r), 9-17 dönüş (satır satır: yerelden dünyaya), 18 köşe yuvarlağı, 19 düzlem başı, 20 düzlem sonu, 21 düzlem yumuşaklığı
NP = 22

@njit(**JI)
def smin(a, b, k):
    if k <= 0: return min(a, b)
    h = k - abs(a - b)
    if h <= 0: return min(a, b)
    return min(a, b) - h * h / (4 * k)
@njit(**JI)
def smax(a, b, k): return -smin(-a, -b, k)
@njit(**JI)
def gec(a, b, x):
    t = (x - a) / (b - a); t = 0.0 if t < 0 else (1.0 if t > 1 else t)
    return t * t * (3 - 2 * t)
@njit(**JI)
def ozut(i, j, k, s):
    h = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff
    h = ((h ^ (h >> 16)) * 2246822519) & 0xffffffff
    return h ^ (h >> 15)
@njit(**JI)
def ra(i, j, k, s): return ozut(i, j, k, s) / 4294967295.0
@njit(**J)
def gur(x, y, z, s):  # değer gürültüsü, -1..1
    i, j, k = math.floor(x), math.floor(y), math.floor(z); a, b, c = x - i, y - j, z - k; i, j, k = int(i), int(j), int(k)
    a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); c = c * c * (3 - 2 * c); t = 0.0
    for q in range(2):
        for r in range(2): t += (ra(i, j + q, k + r, s) * (1 - a) + ra(i + 1, j + q, k + r, s) * a) * (b if q else 1 - b) * (c if r else 1 - c)
    return t * 2 - 1
@njit(**J)
def fbm(x, y, z, s, n):
    t = 0.0; g = .5; w = 0.0
    for o in range(n): t += g * gur(x, y, z, s + o * 17); w += g; g *= .5; x = x * 2.03 + 3.1; y = y * 2.01 + 1.7; z = z * 2.05 + 5.3
    return t / w

@njit(**J)
def ilkel(x, y, z, P, D, i):
    a = x - P[i, 3]; b = y - P[i, 4]; c = z - P[i, 5]
    u = P[i, 9] * a + P[i, 12] * b + P[i, 15] * c; v = P[i, 10] * a + P[i, 13] * b + P[i, 16] * c; w = P[i, 11] * a + P[i, 14] * b + P[i, 17] * c
    o = P[i, 0]; r0 = P[i, 6]; r1 = P[i, 7]; r2 = P[i, 8]
    if o == 0:
        p0 = u / r0; p1 = v / r1; p2 = w / r2; k0 = math.sqrt(p0 * p0 + p1 * p1 + p2 * p2); q0 = p0 / r0; q1 = p1 / r1; q2 = p2 / r2; k1 = math.sqrt(q0 * q0 + q1 * q1 + q2 * q2)
        d = k0 * (k0 - 1) / k1 if k1 > 1e-6 else -min(r0, r1, r2)
    elif o == 1:
        t = min(1.0, max(0.0, (v + r1) / (2 * r1))); d = math.sqrt(u * u + w * w + (v - (2 * t - 1) * r1) ** 2) - (r0 + (r2 - r0) * t)
    else:
        q = P[i, 18]; e0 = abs(u) - r0 + q; e1 = abs(v) - r1 + q; e2 = abs(w) - r2 + q; m0 = max(e0, 0.0); m1 = max(e1, 0.0); m2 = max(e2, 0.0)
        d = math.sqrt(m0 * m0 + m1 * m1 + m2 * m2) + min(max(e0, e1, e2), 0.0) - q
    k = P[i, 21]
    for j in range(int(P[i, 19]), int(P[i, 20])):
        e = D[j, 0] * x + D[j, 1] * y + D[j, 2] * z - D[j, 3]
        if e > d - k: d = smax(d, e, k)
    return d
@njit(**J)
def taban(x, y, z, P, D, S, n):  # S: bu blokta sayılan ilkeller
    d = 1e9
    for m in range(n):
        i = S[m]; e = ilkel(x, y, z, P, D, i); k = P[i, 2]
        d = smin(d, e, k) if P[i, 1] == 0 else smax(d, -e, k)
    return d
@njit(**J)
def yonu(x, y, z, P, D, S, n, e):
    d0 = taban(x + e, y - e, z - e, P, D, S, n); d1 = taban(x - e, y - e, z + e, P, D, S, n); d2 = taban(x - e, y + e, z - e, P, D, S, n); d3 = taban(x + e, y + e, z + e, P, D, S, n)
    a = d0 - d1 - d2 + d3; b = -d0 - d1 + d2 + d3; c = -d0 + d1 - d2 + d3; l = math.sqrt(a * a + b * b + c * c) + 1e-9
    return a / l, b / l, c / l

@njit(**J)
def voro2(a, b, s, k):  # iki boyutlu hücre: F1, kenara uzaklık, hücre no
    i, j = int(math.floor(a)), int(math.floor(b)); f1 = 1e9; bi = bj = 0; bx = by = 0.0
    for q in range(-1, 2):
        for r in range(-1, 2):
            x = i + q + .15 + .7 * ra(i + q, j + r, k, s) - a; y = j + r + .15 + .7 * ra(i + q, j + r, k, s + 1) - b; d = x * x + y * y
            if d < f1: f1 = d; bi = i + q; bj = j + r; bx = x; by = y
    e = 1e9
    for q in range(-2, 3):
        for r in range(-2, 3):
            if i + q == bi and j + r == bj: continue
            x = i + q + .15 + .7 * ra(i + q, j + r, k, s) - a; y = j + r + .15 + .7 * ra(i + q, j + r, k, s + 1) - b; X = x - bx; Y = y - by; l = math.sqrt(X * X + Y * Y) + 1e-9
            t = .5 * ((x + bx) * X + (y + by) * Y) / l
            if t < e: e = t
    return math.sqrt(f1), e, bi, bj, bx, by
@njit(**J)
def voro3(x, y, z, s):  # üç boyutlu hücre: kenara yaklaşık uzaklık, hücre no, merkeze yön
    i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); f1 = f2 = 1e9; b0 = b1 = b2 = 0; d0 = d1 = d2 = 0.0
    for q in range(-1, 2):
        for r in range(-1, 2):
            for t in range(-1, 2):
                a = i + q + ra(i + q, j + r, k + t, s) - x; b = j + r + ra(i + q, j + r, k + t, s + 1) - y; c = k + t + ra(i + q, j + r, k + t, s + 2) - z; d = a * a + b * b + c * c
                if d < f1: f2 = f1; f1 = d; b0 = i + q; b1 = j + r; b2 = k + t; d0 = a; d1 = b; d2 = c
                elif d < f2: f2 = d
    return math.sqrt(f2) - math.sqrt(f1), b0, b1, b2, d0, d1, d2

@njit(**J)
def yarik(x, y, z, s, nx, ny, nz):  # hücre sınırı düzlemine uzaklık; yüzeye teğet düzlem sayılmaz (geniş leke olmasın)
    i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z)); f1 = f2 = 1e9; a0 = a1 = a2 = b0 = b1 = b2 = 0.0
    for q in range(-1, 2):
        for r in range(-1, 2):
            for t in range(-1, 2):
                a = i + q + ra(i + q, j + r, k + t, s) - x; b = j + r + ra(i + q, j + r, k + t, s + 1) - y; c = k + t + ra(i + q, j + r, k + t, s + 2) - z; d = a * a + b * b + c * c
                if d < f1: f2 = f1; b0 = a0; b1 = a1; b2 = a2; f1 = d; a0 = a; a1 = b; a2 = c
                elif d < f2: f2 = d; b0 = a; b1 = b; b2 = c
    u, v, w = b0 - a0, b1 - a1, b2 - a2; l = math.sqrt(u * u + v * v + w * w) + 1e-9; t = abs(u * nx + v * ny + w * nz) / l; e = .5 * (f2 - f1) / l; return e / max(math.sqrt(max(1 - t * t, 0.0)), .18), gec(.93, .70, t) if False else 1 - gec(.70, .93, t)

# parça ayarı Q: 0-2 tabaka yönü, 3-5 a ekseni, 6-8 b ekseni, 9 tabaka payı, 10 blok payı, 11 yontu yüzü payı, 12 ince pay, 13 tohum, 14 tabaka kayması, 15 malzeme (0 kaya, 1 buz, 2 demir), 16 kar kalınlığı, 17 kar eşiği, 18 yarık payı, 19 ölçek
NQ = 20
@njit(**J)
def tabaka(s, LT):  # LT: sınır, sertlik, blok boyu, ince kat payı
    n = LT.shape[0] - 1; a, b = 0, n
    while b - a > 1:
        m = (a + b) >> 1
        if LT[m, 0] <= s: a = m
        else: b = m
    return a, (s - LT[a, 0]) / (LT[a + 1, 0] - LT[a, 0]), LT[a + 1, 0] - LT[a, 0], LT[a, 1], LT[a, 2], LT[a, 3]
@njit(**J)
def buzyer(x, y, z, L, nl):
    """buz levhalarının yatağı: levha içinde pay (0-1), levha no, levha düzleminde yer. L: 0-2 merkez, 3-5 yön (dışa), 6-8 yan, 9-11 yukarı, 12 13 yarı boy, 14 kalınlık, 15 tohum"""
    en = 0.0; no = -1; pa = pb = 0.0
    for i in range(nl):
        a = x - L[i, 0]; b = y - L[i, 1]; c = z - L[i, 2]; h = a * L[i, 3] + b * L[i, 4] + c * L[i, 5]
        if abs(h) > 3.2: continue
        p = (a * L[i, 6] + b * L[i, 7] + c * L[i, 8]) / L[i, 12]; q = (a * L[i, 9] + b * L[i, 10] + c * L[i, 11]) / L[i, 13]; an = math.atan2(q, p); s = int(L[i, 15])
        r = 0.0
        for j in range(7): te = (j + .8 * ra(j, i, 1, s)) * .8976; r = max(r, (p * math.cos(te) + q * math.sin(te)) / (.74 + .30 * ra(j, i, 2, s)))
        r += .05 * gur(p * 2.2, q * 2.2, s * 1.7, s + 5); k = 1 - r
        if no < 0 or k > en: en = k; no = i; pa = p; pb = q
    return en, no, pa, pb
@njit(**J)
def kaya(x, y, z, nx, ny, nz, Q, LT, L, nl):
    """kaya kabartması: dışa + metre; ayrıca yarık payı (parlayacak çatlak), tabaka no, blok rastgelesi"""
    sd = int(Q[13]); ol = Q[19]; wx = 0.9 * gur(x * .13, y * .13, z * .13, sd + 3) + .25 * gur(x * .5, y * .5, z * .5, sd + 4)
    s = (x * Q[0] + y * Q[1] + z * Q[2]) / ol + Q[14] + wx; ti, f, t, h, c, lam = tabaka(s, LT); dn = abs(nx * Q[0] + ny * Q[1] + nz * Q[2]); w = 1 - gec(.62, .93, dn)
    a = (x * Q[3] + y * Q[4] + z * Q[5]) / ol; b = (x * Q[6] + y * Q[7] + z * Q[8]) / ol; a += .3 * gur(x * .4, y * .4, z * .4, sd + 9); b += .3 * gur(x * .4 + 9, y * .4, z * .4, sd + 9)
    F, e, ci, cj, bx, by = voro2(a / c, b / c, sd + 11, ti); e *= c; r1 = ra(ci, cj, ti, sd + 21); r2 = ra(ci, cj, ti, sd + 22) - .5; r3 = ra(ci, cj, ti, sd + 23) - .5; der = ra(ci, cj, ti, sd + 24)
    d = Q[9] * (h * 2 - 1) + Q[10] * ((r1 * 2 - 1) * (.6 + .12 * c) - (r2 * bx + r3 * by) * 1.4); u = min(f, 1 - f) * t; ust = (1 - f) * t
    d -= .15 * (1 - gec(0., .12, u)) + .16 * (1 - gec(0., .28 + .4 * r1, ust)) * h  # sert tabakanın üstü pahlı, altı keskin
    d -= (.07 + .22 * der * der) * (1 - gec(.0, .09 + .10 * der, e)); q = s * 4.3 + .3 * gur(x * 1.3, y * 1.3, z * 1.3, sd + 8); q -= math.floor(q); d -= lam * (1 - gec(0., .30, q)) * (.5 + .9 * r1); d *= w * ol
    v, c0, c1, c2, g0, g1, g2 = voro3(x * .62, y * .62, z * .62, sd + 31); q0 = ra(c0, c1, c2, sd + 41) - .5; q1 = ra(c0, c1, c2, sd + 42) - .5; q2 = ra(c0, c1, c2, sd + 43) - .5
    d += Q[11] * ((g0 * q0 + g1 * q1 + g2 * q2) * 1.9 + (ra(c0, c1, c2, sd + 44) - .5) * .5)
    v, c0, c1, c2, g0, g1, g2 = voro3(x * .27 / ol, y * .27 / ol, z * .27 / ol, sd + 35); q0 = ra(c0, c1, c2, sd + 45) - .5; q1 = ra(c0, c1, c2, sd + 46) - .5; q2 = ra(c0, c1, c2, sd + 47) - .5; d += Q[11] * 2.6 * ol * (g0 * q0 + g1 * q1 + g2 * q2)  # büyük kırık yüzler
    d += Q[12] * (fbm(x * 1.7, y * 1.7, z * 1.7, sd + 51, 4) - .6 * abs(gur(x * 1.1, y * 1.1, z * 1.1, sd + 61)))
    # uzun yarıklar: gövdeyi gezen derin çatlaklar (yaralandıkça içinden kor görünür)
    g1 = gur(x * 1.3, y * 1.3, z * 1.3, 71); qx = x * .17 + .09 * gur(x * .5, y * .5, z * .5, 71) + .03 * g1; qy = y * .17 + .09 * gur(x * .5 + 5, y * .5, z * .5, 72) - .03 * g1; qz = z * .17 + .09 * gur(x * .5, y * .5 + 5, z * .5, 73) + .03 * g1; v2, te_ = yarik(qx, qy, qz, 81, nx, ny, nz); en = .010 + .014 * gur(x * .35, y * .35, z * .35, 91)
    ya = (1 - gec(en * .4, en * 1.5 + .006, v2)) * Q[18] * te_ if en > 0 else 0.0; d -= .42 * ya
    # levha yatağı ve içindeki sık çatlaklar
    if nl > 0:
        k, no, pa, pb = buzyer(x, y, z, L, nl)
        if no >= 0 and k > -.12:
            m = gec(-.10, .12, k); r_ = math.sqrt(pa * pa + pb * pb); an = math.atan2(pb, pa); F, e2, i1, i2, bx, by = voro2(pa * 1.9 + .3 * gur(pa * 3, pb * 3, 1.5, no), pb * 1.9 + .3 * gur(pa * 3, pb * 3, 8.5, no), int(L[no, 15]) + 5, 1)
            isin_ = 1 - gec(.0, .10 + .05 * r_, e2); d = d * (1 - .7 * m) - m * (.50 + .30 * (1 - r_) + .12 * ra(i1, i2, no, 5)) - m * isin_ * .5; ya = max(ya * (1 - m), m * isin_)
    return d, ya, ti, r1
@njit(**J)
def buz(x, y, z, nx, ny, nz, Q):
    """buz: kaşık izli, kırık yüzlü, içi çatlaklı"""
    sd = int(Q[13]); v, c0, c1, c2, g0, g1, g2 = voro3(x * .75, y * .6, z * .75, sd + 1); d = Q[11] * ((g0 * (ra(c0, c1, c2, sd + 2) - .5) + g1 * (ra(c0, c1, c2, sd + 3) - .5) + g2 * (ra(c0, c1, c2, sd + 4) - .5)) * 2.0 + (ra(c0, c1, c2, sd + 5) - .5) * 1.1)
    v2 = voro3(x * 1.9, y * 1.3, z * 1.9, sd + 11); d -= Q[12] * (v2[4] ** 2 + v2[5] ** 2 + v2[6] ** 2) * .9; d += .05 * fbm(x * .9, y * .35, z * .9, sd + 21, 3); ya = 1 - gec(.012, .05, v); return d - .07 * ya, ya, 0, ra(c0, c1, c2, sd + 6)
@njit(**J)
def demir(x, y, z, Q): return -.025 * abs(gur(x * 2.2, y * 2.2, z * 2.2, 5)) - .02 * max(0.0, gur(x * 6, y * 6, z * 6, 6)), 0.0, 0, 0.0
@njit(**J)
def orgu(x, y, z, Q):
    """kule duvarı: kesme taş sıraları, şaşırtmalı derzler, kırık taşlar (gürz; ekseni y, merkezi x 60)"""
    a = math.atan2(z, x - 60.) * 2.8; s = y / .62; i = int(math.floor(s)); f = s - i; en = 1.05 + .5 * ra(i, 3, 1, 5); q = a / en + .5 * (i & 1) + ra(i, 1, 1, 6); j = int(math.floor(q)); g = q - j; r = ra(i, j, 7, 7); u = min(min(f, 1 - f) * .62, min(g, 1 - g) * en)
    d = .10 * (r - .5) - .09 * (1 - gec(.0, .07, u)) + .05 * fbm(x * 1.9, y * 1.9, z * 1.9, 9, 3) - .5 * gec(.86, .93, r) * gec(.05, .2, u); return d, 0.0, i & 7, r
@njit(**J)
def kabart(x, y, z, nx, ny, nz, Q, LT, L, nl):
    m = Q[15]
    if m == 1: return buz(x, y, z, nx, ny, nz, Q)
    if m == 2: return demir(x, y, z, Q)
    if m == 5: return orgu(x, y, z, Q)
    return kaya(x, y, z, nx, ny, nz, Q, LT, L, nl)
@njit(**J)
def deger(x, y, z, P, D, S, n, Q, LT, L, nl, B):
    """bir noktanın uzaklığı ve malzemesi: (uzaklık, kar mı, yarık, tabaka, blok). B: levha kabuğu ise levha satırı"""
    d0 = taban(x, y, z, P, D, S, n)
    if abs(d0) > 2.6: return d0, 0, 0.0, 0, 0.0
    nx, ny, nz = yonu(x, y, z, P, D, S, n, .16)
    if B.shape[0]:  # buz levhası: tabanın üstünde, sınırı girintili kabuk
        k, no, pa, pb = buzyer(x, y, z, B, 1)
        if no < 0: return 3.0, 0, 0.0, 0, 0.0
        h, ya, a, r = buz(x, y, z, nx, ny, nz, Q); kal = B[0, 14] * (.55 + .45 * gec(0., .5, k)) + h; m = min(B[0, 12], B[0, 13]); return smax(smax(d0 - kal, -(d0 + .75), .1), (-k) * m * .8 + .5 * h, .16), 0, ya, 0, r
    h, ya, a, r = kabart(x, y, z, nx, ny, nz, Q, LT, L, nl); d = d0 - h; T = Q[16]
    if T > 0:
        g = .5 + .5 * fbm(x * .33, y * .33, z * .33, 201, 3); up = gec(Q[17], Q[17] + .34, ny + .22 * (g - .5)); t = T * up * (.35 + .9 * g) - .16; e = d0 - t + .05 * gur(x * .9, y * .9, z * .9, 202)
        if up > .01 and e < d + .02: return smin(d, e, .12), 1, 0.0, a, r
        if up > .01: return smin(d, e, .12), 0, ya, a, r
    return d, 0, ya, a, r

@njit(**J)
def _sec(cx, cy, cz, R, P, D, S):  # blokta sayılacak ilkeller
    n = 0; m = 1e9; np_ = P.shape[0]; E = np.empty(np_)
    for i in range(np_):
        E[i] = ilkel(cx, cy, cz, P, D, i)
        if P[i, 1] == 0 and E[i] < m: m = E[i]
    for i in range(np_):
        if P[i, 1] == 0:
            if E[i] < m + 2 * R + 2 * P[i, 2]: S[n] = i; n += 1
        elif E[i] < R + 1.5: S[n] = i; n += 1
    return n, m
@njit(parallel=True, **J)
def _doldur(V, o, h, P, D, Q, LT, L, nl, B, pay, BL):
    nx, ny, nz = V.shape; bx, by, bz = (nx + BL - 1) // BL, (ny + BL - 1) // BL, (nz + BL - 1) // BL; say = np.zeros(bx * by * bz, np.int64); R = BL * h * .8661
    for t in prange(bx * by * bz):
        i, j, k = t // (by * bz), (t // bz) % by, t % bz; S = np.empty(P.shape[0], np.int64); cx = o[0] + (i + .5) * BL * h; cy = o[1] + (j + .5) * BL * h; cz = o[2] + (k + .5) * BL * h
        n, m = _sec(cx, cy, cz, R, P, D, S); e = taban(cx, cy, cz, P, D, S, n) if n else m
        if abs(e) > R + pay:
            for a in range(i * BL, min(nx, (i + 1) * BL)):
                for b in range(j * BL, min(ny, (j + 1) * BL)):
                    for c in range(k * BL, min(nz, (k + 1) * BL)): V[a, b, c] = 1.0 if e > 0 else -1.0
            continue
        for a in range(i * BL, min(nx, (i + 1) * BL)):
            for b in range(j * BL, min(ny, (j + 1) * BL)):
                for c in range(k * BL, min(nz, (k + 1) * BL)): V[a, b, c] = deger(o[0] + a * h, o[1] + b * h, o[2] + c * h, P, D, S, n, Q, LT, L, nl, B)[0]; say[t] += 1
    return say.sum()
@njit(**J)
def _ag(V, o, h):  # surface nets
    nx, ny, nz = V.shape; ID = np.full((nx, ny, nz), -1, np.int32); n = 0
    for tur in range(2):
        if tur: VT = np.empty((n, 3), np.float32); n = 0
        for i in range(nx - 1):
            for j in range(ny - 1):
                for k in range(nz - 1):
                    s = 0
                    for q in range(8): s += V[i + (q & 1), j + (q >> 1 & 1), k + (q >> 2)] < 0
                    if s == 0 or s == 8: continue
                    if tur:
                        X = Y = Z = 0.0; m = 0
                        for q in range(8):
                            for ax in range(3):
                                if q >> ax & 1: continue
                                r = q | 1 << ax; a = V[i + (q & 1), j + (q >> 1 & 1), k + (q >> 2)]; b = V[i + (r & 1), j + (r >> 1 & 1), k + (r >> 2)]
                                if (a < 0) == (b < 0): continue
                                t = a / (a - b); m += 1; X += (q & 1) + (t if ax == 0 else 0); Y += (q >> 1 & 1) + (t if ax == 1 else 0); Z += (q >> 2) + (t if ax == 2 else 0)
                        VT[n, 0] = o[0] + (i + X / m) * h; VT[n, 1] = o[1] + (j + Y / m) * h; VT[n, 2] = o[2] + (k + Z / m) * h; ID[i, j, k] = n
                    n += 1
    F = np.empty((n * 4, 3), np.int32); m = 0
    for i in range(1, nx - 1):
        for j in range(1, ny - 1):
            for k in range(1, nz - 1):
                a = V[i, j, k] < 0
                for ax in range(3):
                    b = V[i + (ax == 0), j + (ax == 1), k + (ax == 2)] < 0
                    if a == b: continue
                    if ax == 0: q0, q1, q2, q3 = ID[i, j - 1, k - 1], ID[i, j, k - 1], ID[i, j, k], ID[i, j - 1, k]
                    elif ax == 1: q0, q1, q2, q3 = ID[i - 1, j, k - 1], ID[i - 1, j, k], ID[i, j, k], ID[i, j, k - 1]
                    else: q0, q1, q2, q3 = ID[i - 1, j - 1, k], ID[i, j - 1, k], ID[i, j, k], ID[i - 1, j, k]
                    if min(q0, q1, q2, q3) < 0: continue
                    if not a: q1, q3 = q3, q1
                    F[m] = (q0, q1, q2); F[m + 1] = (q0, q2, q3); m += 2
    return VT, F[:m]
BOS = np.zeros((0, 16))
def cikar(P, D, Q, LT, L, h, B=BOS, pay=1.5):
    """parça -> (v, f). Kutu ilkellerden; h hücre boyu"""
    ek = P[:, 1] == 0; r = np.where(P[:, 0:1] == 1, P[:, 7:8] + np.maximum(P[:, 6:7], P[:, 8:9]), np.linalg.norm(P[:, 6:9], axis=1, keepdims=True))[:, 0]
    R = P[:, 9:18].reshape(-1, 3, 3); ac = np.where(P[:, 0:1] == 2, np.abs(R * P[:, None, 6:9]).sum(2), np.sqrt(((R * P[:, None, 6:9]) ** 2).sum(2))); ac = np.where(P[:, 0:1] == 1, np.abs(R[:, :, 1]) * P[:, 7:8] + np.maximum(P[:, 6:7], P[:, 8:9]), ac); a = (P[ek, 3:6] - ac[ek]).min(0) - 1.3; b = (P[ek, 3:6] + ac[ek]).max(0) + 1.3
    if len(B): m = float(np.hypot(B[0, 12], B[0, 13])) * 1.25 + .5; a = np.maximum(a, B[0, :3] - m); b = np.minimum(b, B[0, :3] + m)
    n = np.ceil((b - a) / h).astype(int) + 2; V = np.ones(n, np.float32); s = _doldur(V, a, h, P, D, Q, LT, L, len(L), B, pay, 8); v, f = _ag(V, a, h); return v, f, int(s)
@njit(parallel=True, **J)
def nitelik(X, P, D, Q, LT, L, nl, B):  # verilen noktalarda: kar, yarık, tabaka, blok, taban yönü
    n = len(X); O = np.empty((n, 7), np.float32); S = np.arange(P.shape[0])
    for i in prange(n):
        x, y, z = X[i, 0], X[i, 1], X[i, 2]; d, k, ya, t, r = deger(x, y, z, P, D, S, len(S), Q, LT, L, nl, B); a, b, c = yonu(x, y, z, P, D, S, len(S), .25); O[i, 0] = k; O[i, 1] = ya; O[i, 2] = t; O[i, 3] = r; O[i, 4] = a; O[i, 5] = b; O[i, 6] = c
    return O

# ---------------- ilkelleri kuran yardımcılar ----------------
def don(yaw=0, pitch=0, roll=0):  # derece; önce yatış (z), sonra yunus (x), sonra yön (y)
    a, b, c = np.radians([yaw, pitch, roll]); Y = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); X = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
class Parca:
    """bir parçanın ilkelleri. yont: düzlemle yontma [kaç düzlem, en az pay, en çok pay]"""
    def __init__(s, ad, kemik, tohum): s.ad, s.kemik, s.P, s.D, s.r = ad, kemik, [], [], np.random.default_rng(tohum); s.tohum = tohum
    def _ekle(s, tur, kip, k, c, r, R, q, yont, kd, destek):
        b = len(s.D)
        if yont:
            n, e0, e1 = yont; i = np.arange(n) + .5; fi = np.arccos(1 - 2 * i / n); te = np.pi * (1 + 5 ** .5) * i; V = np.c_[np.cos(te) * np.sin(fi), np.cos(fi), np.sin(te) * np.sin(fi)] + s.r.normal(0, .22, (n, 3)); V = V @ np.linalg.qr(s.r.normal(size=(3, 3)))[0]; V /= np.linalg.norm(V, axis=1)[:, None]
            for v in V: h = destek(R.T @ v); s.D.append([*v, float(v @ np.array(c) + h * (1 - s.r.uniform(e0, e1)))])
        s.P.append([tur, kip, k, *c, *r, *R.ravel(), q, b, len(s.D), kd]); return s
    def elips(s, c, r, R=None, k=.6, cik=0, yont=(26, .03, .11), kd=.10): R = np.eye(3) if R is None else R; return s._ekle(ELIPS, cik, k, c, r, R, 0, None if cik else yont, kd, lambda n: np.linalg.norm(np.array(r) * n))
    def kutu(s, c, r, R=None, q=.4, k=.35, cik=0, yont=(14, .02, .10), kd=.08): R = np.eye(3) if R is None else R; return s._ekle(KUTU, cik, k, c, r, R, q, None if cik else yont, kd, lambda n: float((np.abs(n) * (np.array(r) - q)).sum() + q))
    def kapsul(s, a, b, ra, rb, k=.6, yont=(30, .03, .10), kd=.10):
        a, b = np.array(a, float), np.array(b, float); y = b - a; L = np.linalg.norm(y); y = y / L; x = np.cross(y, [0, 0, 1.]); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-3 else np.array([1., 0, 0]); R = np.c_[x, y, np.cross(x, y)]; h = L / 2
        return s._ekle(KAPSUL, 0, k, (a + b) / 2, (ra, h, rb), R, 0, yont, kd, lambda n: max(n[1] * h + rb, -n[1] * h + ra))
    def sivri(s, tepe, boy, en, n=5, k=.25, yat=0):
        """doruk: tepesi verilen, yanları dik düzlemlerle kesilmiş sivri kaya"""
        t = np.array(tepe, float); b = len(s.D); fa = s.r.uniform(0, 6.28); c = t - [0, boy / 2, 0]
        for i in range(n * 2):
            a = fa + (i + s.r.uniform(-.3, .3)) * np.pi / n; dik = s.r.uniform(.75, 1.25) if i % 2 else s.r.uniform(1.15, 1.6); v = np.array([np.cos(a), en / boy * dik, np.sin(a)]); v /= np.linalg.norm(v); p = t - [0, 0 if i % 2 == 0 else boy * s.r.uniform(-.12, .10), 0]; s.D.append([*v, float(v @ p)])
        s.P.append([KUTU, 0, k, *c, en * 1.3, boy / 2 + .4, en * 1.3, *np.eye(3).ravel(), .1, b, len(s.D), .03]); return s
    def dizi(s): return np.array(s.P, float), np.array(s.D, float).reshape(-1, 4)
