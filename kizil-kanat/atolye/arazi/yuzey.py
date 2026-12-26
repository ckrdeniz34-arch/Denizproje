"""Yükseklik alanından üç boyutlu kaya yüzeyi: yüzey ağı (surface nets) + eklem, levha, raf, kemer yer değiştirmesi. ag.py ve denemeler kullanır."""
from ortak import *
from ortak import _hash

@nb.njit(cache=True)
def yuzey_agi(H, i0, i1, j0, j1, d):
    """H düğümleri arasındaki hücrelerden ağ. Satır i0..i1-1, sütun j0..j1-1 hücreleri için dörtgenler (düğüm kenarı sahibine göre) ve gereken köşeler.
    Köşe kimliği küreseldir: aynı hücre her parçada aynı noktayı verir. Döner: P (n,3), F (m,3), K (n,3) hücre kimliği"""
    a0 = max(i0 - 1, 0); a1 = min(i1 + 1, H.shape[0] - 1); b0 = max(j0 - 1, 0); b1 = min(j1 + 1, H.shape[1] - 1); ni = a1 - a0; nj = b1 - b0; km = np.empty((ni, nj), np.int32); ks = np.empty((ni, nj), np.int32); bas = np.empty((ni, nj), np.int64); n = 0
    for i in range(ni):
        for j in range(nj):
            q = (H[a0 + i, b0 + j], H[a0 + i, b0 + j + 1], H[a0 + i + 1, b0 + j], H[a0 + i + 1, b0 + j + 1]); m = int(math.floor(min(q) / d)); M = int(math.floor(max(q) / d)); km[i, j] = m; ks[i, j] = M - m + 1; bas[i, j] = n; n += M - m + 1
    P = np.empty((n, 3), np.float64); K = np.empty((n, 3), np.int32)
    for i in range(ni):
        for j in range(nj):
            h = ((H[a0 + i, b0 + j], H[a0 + i, b0 + j + 1]), (H[a0 + i + 1, b0 + j], H[a0 + i + 1, b0 + j + 1]))
            for k in range(ks[i, j]):
                y0 = (km[i, j] + k) * d; y1 = y0 + d; sx = 0.; sy = 0.; sz = 0.; c = 0
                for a in range(2):
                    for b in range(2):
                        if y0 <= h[a][b] < y1: sx += b; sz += a; sy += (h[a][b] - y0) / d; c += 1
                for u in range(2):
                    y = y0 + u * d
                    for a in range(2):
                        if (h[a][0] >= y) != (h[a][1] >= y): sx += (y - h[a][0]) / (h[a][1] - h[a][0]); sz += a; sy += u; c += 1
                        if (h[0][a] >= y) != (h[1][a] >= y): sz += (y - h[0][a]) / (h[1][a] - h[0][a]); sx += a; sy += u; c += 1
                if c == 0: sx = .5; sz = .5; sy = .5; c = 1
                o = bas[i, j] + k; P[o, 0] = (b0 + j + .5 + sx / c) * d - 2048.; P[o, 1] = y0 + sy / c * d; P[o, 2] = (a0 + i + .5 + sz / c) * d - 2048.; K[o, 0] = a0 + i; K[o, 1] = b0 + j; K[o, 2] = km[i, j] + k
    F = np.empty((n * 6 + 16, 3), np.int64); f = 0
    for i in range(max(i0, a0 + 1), min(i1, a1)):
        for j in range(max(j0, b0 + 1), min(j1, b1)):
            p = i - a0; q = j - b0; k = int(math.floor(H[i, j] / d))
            v0 = bas[p - 1, q - 1] + k - km[p - 1, q - 1]; v1 = bas[p - 1, q] + k - km[p - 1, q]; v2 = bas[p, q] + k - km[p, q]; v3 = bas[p, q - 1] + k - km[p, q - 1]
            F[f, 0] = v0; F[f, 1] = v2; F[f, 2] = v1; F[f + 1, 0] = v0; F[f + 1, 1] = v3; F[f + 1, 2] = v2; f += 2
            for y in range(2):  # yatay kenarlar: sağa (i, j)-(i, j+1) ve aşağı (i, j)-(i+1, j)
                e, g = (i, j + 1) if y == 0 else (i + 1, j)
                if e >= H.shape[0] or g >= H.shape[1]: continue
                h0 = H[i, j]; h1 = H[e, g]; m = int(math.floor(min(h0, h1) / d)) + 1; M = int(math.floor(max(h0, h1) / d))
                for k in range(m, M + 1):
                    if (h0 >= k * d) == (h1 >= k * d): continue  # >= : tam sayıya denk gelen yükseklik de floor ile aynı yana düşsün, yoksa delik kalır
                    if y == 0: r, s, t, w = (p - 1, q), (p, q), (p, q), (p - 1, q)
                    else: r, s, t, w = (p, q), (p, q - 1), (p, q - 1), (p, q)
                    if s[0] >= ni or r[0] >= ni or r[1] >= nj: continue
                    c0 = bas[r] + k - 1 - km[r]; c1 = bas[s] + k - 1 - km[s]; c2 = bas[t] + k - km[t]; c3 = bas[w] + k - km[w]
                    if h0 > h1: F[f, 0] = c0; F[f, 1] = c2; F[f, 2] = c1; F[f + 1, 0] = c0; F[f + 1, 1] = c3; F[f + 1, 2] = c2
                    else: F[f, 0] = c0; F[f, 1] = c1; F[f, 2] = c2; F[f + 1, 0] = c0; F[f + 1, 1] = c2; F[f + 1, 2] = c3
                    f += 2
    return P, F[:f].copy(), K

# ---- üç boyutlu gürültü ----
@nb.njit(cache=True, inline='always')
def _h3(x, y, z, s):
    h = (x * 374761393 + y * 668265263 + z * 1440662683 + s * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 15)) * 2246822519) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff) / 16777215.
@nb.njit(cache=True)
def g3(x, y, z, s):
    """değer gürültüsü -1..1"""
    ix = math.floor(x); iy = math.floor(y); iz = math.floor(z); u = x - ix; v = y - iy; w = z - iz; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); w = w * w * w * (w * (w * 6 - 15) + 10); ix = int(ix); iy = int(iy); iz = int(iz)
    a = _h3(ix, iy, iz, s) * (1 - u) + _h3(ix + 1, iy, iz, s) * u; b = _h3(ix, iy + 1, iz, s) * (1 - u) + _h3(ix + 1, iy + 1, iz, s) * u; c = _h3(ix, iy, iz + 1, s) * (1 - u) + _h3(ix + 1, iy, iz + 1, s) * u; e = _h3(ix, iy + 1, iz + 1, s) * (1 - u) + _h3(ix + 1, iy + 1, iz + 1, s) * u
    return ((a * (1 - v) + b * v) * (1 - w) + (c * (1 - v) + e * v) * w) * 2 - 1
@nb.njit(cache=True)
def fbm3(x, y, z, kat, s):
    v = 0.; a = 1.; t = 0.
    for k in range(kat): v += a * g3(x, y, z, s + k); t += a; a *= .5; x = x * 2.03 + 3.1; y = y * 2.03 - 7.7; z = z * 2.03 + 1.9
    return v / t
@nb.njit(cache=True, inline='always')
def _ss(a, b, x): t = min(max((x - a) / (b - a), 0.), 1.); return t * t * (3 - 2 * t)

@nb.njit(cache=True)
def aralik(x, s, a=0, b=0):
    """düzensiz bölünmüş doğru: (aralık no, içindeki yer 0-1, en yakın sınıra uzaklık). Boylar 0.3-1.7 arası değişir"""
    i = int(math.floor(x)); s0 = i + (_h3(i, a, b, s) - .5) * .7; s1 = i + 1 + (_h3(i + 1, a, b, s) - .5) * .7
    if x < s0: i -= 1; s1 = s0; s0 = i + (_h3(i, a, b, s) - .5) * .7
    elif x >= s1: i += 1; s0 = s1; s1 = i + 1 + (_h3(i + 1, a, b, s) - .5) * .7
    return i, (x - s0) / (s1 - s0), min(x - s0, s1 - x)

@nb.njit(cache=True)
def _oku(M, x, z):
    n = M.shape[0]; k = n / 4096.; u = (x + 2048.) * k - .5; v = (z + 2048.) * k - .5; u = min(max(u, 0.), n - 1.001); v = min(max(v, 0.), n - 1.001); i = int(u); j = int(v); u -= i; v -= j
    return (M[j, i] * (1 - u) + M[j, i + 1] * u) * (1 - v) + (M[j + 1, i] * (1 - u) + M[j + 1, i + 1] * u) * v

@nb.njit(cache=True)
def _bloklar(x, y, z, boy, yuk, aci, amp, oyuk, gen, s):
    """bir ölçekte eklem blokları: blok başına kayma ve eğiklik; dik eklemlerde iki yandan aynı dibe inen çatlak (yüzey kopmaz)"""
    ca = math.cos(aci); sa = math.sin(aci); a = (x * ca + z * sa) / boy; b = (-x * sa + z * ca) / (boy * 1.15); i, u, e1 = aralik(a, s); j, v, e2 = aralik(b, s + 1, i); c = y / yuk + (_h3(i, j, 5, s) - .5) * 1.3; k, w, e3 = aralik(c, s + 2, i, j)
    h = _h3(i, j, k, s + 3) * 2 - 1; t1 = _h3(i, j, k, s + 4) - .5; t2 = _h3(i, j, k, s + 5) - .5; t3 = _h3(i, j, k, s + 6) - .5; hs = _h3(i, j, 0, s + 8) * 2 - 1
    d = amp * (hs * .42 + h * .40 + 1.0 * (t1 * (u - .5) * 2 + t2 * (v - .5) * 2) + 1.2 * t3 * (w - .5))
    d = amp * hs * .42 + (d - amp * hs * .42) * _ss(0., gen * 1.3, e3 * yuk)  # yatay eklem: yumuşak basamak, çatlaksız
    g = min(e1, e2 * 1.15) * boy; c = .5 + .5 * _ss(-.35, .25, g3((x + z) / 19., y / 31., (x - z) / 23., s + 9)); q = 1 - (1 - _ss(0., gen * (.75 + .5 * c), g)) * c; return d * q + (-amp * .62 - oyuk * _h3(i, j, 9, s)) * (1 - q)

@nb.njit(cache=True)
def _kayma(x, y, z, ny, KIR, kemer, kbas, ksay, kadim, o):
    """tek noktada yüzeye dik kayma (m)"""
    w = _ss(o[0], o[1], ny)
    # çarpıtma: eklemler cetvelle çizilmiş gibi durmasın
    wx = 5.5 * fbm3(x / 60, y / 90, z / 60, 2, 11); wy = 7. * fbm3(x / 70, y / 60, z / 70, 2, 12); wz = 5.5 * fbm3(x / 60, y / 90, z / 60, 2, 13)
    kir = min(max(.54 + 1.4 * fbm3(x / 170, y / 130, z / 170, 3, 21) + _oku(KIR, x, z), 0.), 1.)  # 0 düz levha, 1 çok kırıklı
    d = 0.
    if w > .003:
        f = .6 * fbm3(x / 105, y / 230, z / 105, 2, 31) + .4 * fbm3(x / 60, y / 70, z / 60, 3, 36); d += w * o[2] * f  # iri şişkinlik ve girinti
        d += w * _bloklar(x + wx, y + wy, z + wz, o[3], o[4], o[14], o[5] * (.40 + .80 * kir), .6 + 1.4 * kir, 1.7, 101)
        d += w * (.08 + .92 * _ss(.22, .75, kir)) * _bloklar(x + wx * .6, y + wy * .6, z + wz * .6, o[6], o[7], o[14] + .06, o[8], .7, 1.35, 201)
        d += w * (.05 + .95 * _ss(.42, .92, kir)) * _bloklar(x + wx * .3, y + wy * .3, z + wz * .3, o[9], o[10], o[14] - .05, o[11], .3, 1.05, 301)
        # raflar: yatık bantlar, altı çıkıntılı (üstte düzlük, altta gölge)
        r = (y + wy * 1.6 + 16 * fbm3(x / 150, y / 400, z / 150, 2, 41)) / o[12]; i, t, e = aralik(r, 401); m = _ss(.05, .45, fbm3(x / 85, i * 3.7, z / 85, 2, 42)); d += w * m * o[13] * (1 - t) ** 1.7 * _ss(0., .05, t) * (.5 + _h3(i, 7, 7, 43))
    # soğan zarı gibi soyulma: yamaç aşağı bakan kavisli kabuk kenarları; her kenar yer yer kaybolur
    lv = 1 - _ss(.88, .972, ny)
    if lv > .003:
        for s in range(2):
            ara = o[15] if s == 0 else o[15] * .43; r = (y + wy * .7 + ara * .95 * fbm3(x / (ara * 3.4), y / (ara * 9), z / (ara * 3.4), 3, 51 + s * 7)) / ara; i, t, e = aralik(r, 411 + s); m = _ss(-.12, .30, g3(x / (ara * 3.9), i * 5.3, z / (ara * 3.9), 53 + s)); T = o[17] * (1. if s == 0 else .42) * (.4 + .9 * _h3(i, 3, s, 55)) * (.55 + .45 * w)
            d += lv * m * T * ((1 - t) ** 1.25 * _ss(0., .9 / ara, t) - .25)
    # soyulma kemerleri: tek tek yerleştirilmiş kavisli tavanlar
    if w > .05:
        ci = int((z + 2048) // kadim); cj = int((x + 2048) // kadim); nk = kbas.shape[0]
        for a in range(max(ci - 1, 0), min(ci + 2, nk)):
            for b in range(max(cj - 1, 0), min(cj + 2, nk)):
                for e in range(kbas[a, b], kbas[a, b] + ksay[a, b]):
                    kx = kemer[e]; dx = x - kx[0]; dy = y - kx[1]; dz = z - kx[2]; u = (dx * kx[3] + dz * kx[4]) / kx[5]; out = dx * kx[4] - dz * kx[3]
                    if abs(u) > 1.25 or abs(out) > 45: continue
                    u += .10 * g3(x / 11, y / 11, z / 11, 61); ust = kx[6] * (1 - abs(u) ** 2.3) + 1.4 * g3(x / 9, y / 13, z / 9, 62) + kx[9] * u * kx[5]; t = (ust - dy) / kx[7]  # t > 0: tavanın altı
                    if t <= -.02: continue
                    yan = 1 - _ss(.86, 1.12, abs(u)); g = _ss(0., .05, t) * math.exp(-max(t, 0.) * 1.5) * (1 - _ss(1.2, 2.2, t)); d -= w * kx[8] * g * yan
                    if t < .5:  # iç içe ikinci kabuk
                        ic = ust - kx[7] * .16 - 2.; t2 = (ic - dy) / kx[7]; d -= w * kx[8] * .45 * _ss(0., .045, t2) * math.exp(-max(t2, 0.) * 2.2) * yan
    return d

@nb.njit(cache=True, parallel=True)
def yer_degis(P, N, KORU, KIR, kemer, kbas, ksay, kadim, o):
    """P: noktalar, N: yumuşatılmış yüzey yönü. Döner: yüzeye dik kayma (m). Basamaklarda testere dişi olmasın diye dik yerlerde üç komşu örneğin ortalaması"""
    n = len(P); D = np.empty(n, np.float32)
    for q in nb.prange(n):
        x = P[q, 0]; y = P[q, 1]; z = P[q, 2]; nx = N[q, 0]; ny = N[q, 1]; nz = N[q, 2]; ko = _oku(KORU, x, z)
        if ko < .01 or ny > .985: D[q] = 0; continue
        if ny > .8: D[q] = ko * _kayma(x, y, z, ny, KIR, kemer, kbas, ksay, kadim, o); continue
        L = math.sqrt(nx * nx + nz * nz) + 1e-9; tx = -nz / L; tz = nx / L; bx = -nx * ny / L; by = L; bz = -nz * ny / L; s = 0.; r = o[16]
        for k in range(3): c = math.cos(2.094 * k + .5) * r; e = math.sin(2.094 * k + .5) * r; s += _kayma(x + tx * c + bx * e, y + by * e, z + tz * c + bz * e, ny, KIR, kemer, kbas, ksay, kadim, o)
        D[q] = ko * s / 3
    return D

#        diklik (ny) iri  blok1: en boy genlik  blok2            blok3          raf: ara çıkma  eklem yönü  kabuk arası  yumuşatma  kabuk kalınlığı
AYAR = np.array([.80, .52, 8.5, 33., 74., 3.6, 11., 24., 1.75, 4.2, 8., .80, 46., 4.2, .42, 17., .55, 1.9], np.float64)

def kemer_yap(H, Hs, tohum, sayi=760, enaz_ny=.5):
    """dik duvarlara soyulma kemerleri serp: x, y, z, teğet x z, yarı en, yükseklik, sönme boyu, derinlik, eğim"""
    r = np.random.default_rng(tohum); n = Hs.shape[0]; d = 2 * YARI / n; gz, gx = np.gradient(Hs, d); ny = 1 / np.sqrt(1 + gx * gx + gz * gz); s = np.argwhere(ny < enaz_ny); o = []
    if len(s) == 0: return np.zeros((0, 10)), np.zeros((16, 16), 'i4'), np.zeros((16, 16), 'i4'), 256.
    for i, j in s[r.choice(len(s), min(sayi, len(s)), replace=False, p=None)]:
        h = float(Hs[i, j]); 
        if h < 14: continue
        g = np.array([gx[i, j], gz[i, j]]); g /= np.hypot(*g) + 1e-6; tx, tz = -g[1], g[0]; en = r.uniform(5, 15) * (1 + 2.2 * r.random() ** 2.5); o.append([(j + .5) * d - YARI, h, (i + .5) * d - YARI, tx, tz, en, en * r.uniform(.55, 1.15), en * r.uniform(1.1, 2.4), min(en * r.uniform(.07, .16), 4.2), r.uniform(-.35, .35)])
    o = np.array(o); kad = 64.; m = int(4096 / kad); ci = ((o[:, 2] + YARI) // kad).astype(int).clip(0, m - 1); cj = ((o[:, 0] + YARI) // kad).astype(int).clip(0, m - 1); sr = np.lexsort((cj, ci)); o = o[sr]; ci = ci[sr]; cj = cj[sr]; bas = np.zeros((m, m), 'i4'); say = np.zeros((m, m), 'i4'); np.add.at(say, (ci, cj), 1); bas.ravel()[1:] = np.cumsum(say.ravel())[:-1]; return o, bas, say, kad
