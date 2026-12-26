"""Pul: pürüzsüz yontuyu ejderha derisine çevirir.

    from pul import sikla, hedef_kenar, pulla, giydir
    v, f, a = sikla(d['v'], d['f'], dict(akis=d['akis'], boyut=d['boyut'], tip=d['tip']), hedef_kenar)   # ağı pul boyuna göre sıklaştır (en çok 4,4 milyon köşe)
    s = pulla(v, f, a['akis'], a['boyut'], a['tip'], tohum=3, karin='var')                               # s: v, renk, puruz, oyuk, kimlik, z ; yüzler aynı f
    p = giydir(q['v'], q['f'], q['tip'], q['kok'])                                                       # boynuz, sırt levhası, diş, pençe, dil, göz (yüzler p['f'])

Her pul ayrı bir nesnedir: merkezi, yönü, boyu, komşularına göre çokgen kenarı, eğimi, omurgası, çentiği, dokusu, rengi vardır.
Yol: örnek noktalar -> akışa hizalı şaşırtmalı kafes (konum alanı) -> gevşetme, iri pullar -> hücre düzlemleri -> aralara dolgu taneleri -> yüzeyde en üstteki pul
  -> karın levhaları, yaralar -> kabartma -> oyuk, aşınma, renk. Ağın taşıyamayacağı kadar ince ayrıntı kendiliğinden söner.
Eksenler oyununki (ileri -Z, sağ +X, yukarı +Y), metre. Ayar: AYAR (pul biçimi), PAL (deri renkleri), PARCA (parça renkleri), IZLER (yara çizgileri)."""
import os, json, time, tempfile
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(tempfile.gettempdir(), 'kk_numba'))
import numpy as np, numba as nb
from scipy.spatial import cKDTree

KOK = os.path.dirname(os.path.abspath(__file__))
IP = min(3, nb.config.NUMBA_NUM_THREADS)  # iş parçacığı
hiz = dict(parallel=True, fastmath=True, cache=True)
tek = dict(fastmath=True, cache=True)

# ------------------------------------------------------------------ gürültü
@nb.njit(inline='always')
def kar(i, j, k):
    h = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791); h = (h ^ (h >> 13)) * 1274126177; h ^= h >> 16; return h & 0x7fffffff
@nb.njit(inline='always')
def rnd(i, j, k): return kar(i, j, k) / 2147483647.
@nb.njit(inline='always', fastmath=True)
def _gr(h, x, y, z):
    h &= 15; u = x if h < 8 else y; w = y if h < 4 else (x if h == 12 or h == 14 else z); return (u if h & 1 == 0 else -u) + (w if h & 2 == 0 else -w)
@nb.njit(fastmath=True, cache=True)
def gur(x, y, z):  # gradyan gürültüsü, yaklaşık -1..1
    i, j, k = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); x -= i; y -= j; z -= k
    a, b, c = x * x * x * (x * (x * 6 - 15) + 10), y * y * y * (y * (y * 6 - 15) + 10), z * z * z * (z * (z * 6 - 15) + 10)
    r = 0.
    for dk in range(2):
        wc = c if dk else 1 - c
        for dj in range(2):
            wb = (b if dj else 1 - b) * wc
            g0 = _gr(kar(i, j + dj, k + dk), x, y - dj, z - dk); g1 = _gr(kar(i + 1, j + dj, k + dk), x - 1, y - dj, z - dk); r += wb * (g0 + a * (g1 - g0))
    return r * 1.05
@nb.njit(fastmath=True, cache=True)
def fbm(x, y, z, n):
    r = 0.; a = .5
    for _ in range(n): r += a * gur(x, y, z); x = x * 2.03 + 11.3; y = y * 2.03 - 7.1; z = z * 2.03 + 3.7; a *= .5
    return r
@nb.njit(fastmath=True, cache=True)
def hucre2(x, y, t):  # iki boyutlu hücre gürültüsü: en yakın ve ikinci uzaklık, hücre numarası
    i, j = int(np.floor(x)), int(np.floor(y)); a = b = 9.; q = 0
    for di in range(-1, 2):
        for dj in range(-1, 2):
            h = kar(i + di, j + dj, t); dx = i + di + .15 + .7 * (h & 1023) / 1023. - x; dy = j + dj + .15 + .7 * ((h >> 10) & 1023) / 1023. - y; d = dx * dx + dy * dy
            if d < a: b = a; a = d; q = h
            elif d < b: b = d
    return np.sqrt(a), np.sqrt(b), q
@nb.njit(inline='always', fastmath=True)
def ss(a, b, x): t = (x - a) / (b - a); t = 0. if t < 0 else (1. if t > 1 else t); return t * t * (3 - 2 * t)
@nb.njit(inline='always', fastmath=True)
def kis(x, a, b): return a if x < a else (b if x > b else x)
@nb.njit(inline='always', fastmath=True)
def sn(f, h): t = .30 / (f * h); return 1. if t > 1 else t * t  # ağın taşıyamayacağı kadar ince dalgayı söndür
def SS(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gur_v(p, f, t=0.):  # numpy dizilerinde gürültü
    return gurv(np.asarray(p, np.float64) * f + t)
@nb.njit(**hiz)
def gurv(p):
    r = np.empty(len(p))
    for i in nb.prange(len(p)): r[i] = gur(p[i, 0], p[i, 1], p[i, 2])
    return r

# ------------------------------------------------------------------ ağ yardımcıları
@nb.njit(**tek)
def komsuluk(nv, f):  # her köşe için halka komşuları (yarım kenar: her komşu bir kez)
    say = np.zeros(nv + 1, np.int64)
    for i in range(len(f)):
        for k in range(3): say[f[i, k] + 1] += 1
    for i in range(nv): say[i + 1] += say[i]
    yer = say[:-1].copy(); kom = np.empty(say[-1], np.int32)
    for i in range(len(f)):
        for k in range(3): a = f[i, k]; kom[yer[a]] = f[i, (k + 1) % 3]; yer[a] += 1
    return say, kom
@nb.njit(**tek)
def normaller(v, f):
    n = np.zeros((len(v), 3), np.float32)
    for i in range(len(f)):
        a, b, c = f[i, 0], f[i, 1], f[i, 2]; x1 = v[b, 0] - v[a, 0]; y1 = v[b, 1] - v[a, 1]; z1 = v[b, 2] - v[a, 2]; x2 = v[c, 0] - v[a, 0]; y2 = v[c, 1] - v[a, 1]; z2 = v[c, 2] - v[a, 2]
        nx = y1 * z2 - z1 * y2; ny = z1 * x2 - x1 * z2; nz = x1 * y2 - y1 * x2
        for k in (a, b, c): n[k, 0] += nx; n[k, 1] += ny; n[k, 2] += nz
    for i in range(len(v)): s = 1 / (np.sqrt(n[i, 0] ** 2 + n[i, 1] ** 2 + n[i, 2] ** 2) + 1e-20); n[i, 0] *= s; n[i, 1] *= s; n[i, 2] *= s
    return n
@nb.njit(**hiz)
def aralik(v, bas, kom):  # köşe çevresindeki ortalama kenar boyu
    r = np.empty(len(v), np.float32)
    for i in nb.prange(len(v)):
        s = 0.; a, b = bas[i], bas[i + 1]
        for q in range(a, b): j = kom[q]; s += np.sqrt((v[i, 0] - v[j, 0]) ** 2 + (v[i, 1] - v[j, 1]) ** 2 + (v[i, 2] - v[j, 2]) ** 2)
        r[i] = s / max(b - a, 1)
    return r
@nb.njit(**hiz)
def yay(x, bas, kom, tur, k):  # sayıl alanı ağ üstünde yumuşat
    a = x.copy(); b = np.empty_like(a)
    for _ in range(tur):
        for i in nb.prange(len(a)):
            s = 0.; p, q = bas[i], bas[i + 1]
            for e in range(p, q): s += a[kom[e]]
            b[i] = a[i] + k * (s / max(q - p, 1) - a[i])
        a, b = b, a
    return a

@nb.njit(**hiz)
def yay3(x, bas, kom, tur, k):  # vektör alanı yumuşat
    a = x.copy(); b = np.empty_like(a)
    for _ in range(tur):
        for i in nb.prange(len(a)):
            s0 = s1 = s2 = 0.; p, q = bas[i], bas[i + 1]; m = k / max(q - p, 1)
            for e in range(p, q): j = kom[e]; s0 += a[j, 0]; s1 += a[j, 1]; s2 += a[j, 2]
            b[i, 0] = a[i, 0] * (1 - k) + m * s0; b[i, 1] = a[i, 1] * (1 - k) + m * s1; b[i, 2] = a[i, 2] * (1 - k) + m * s2
        a, b = b, a
    return a
@nb.njit(**tek)
def _bol(v, f, t2):  # uzun kenarları ortadan böl (uyumlu): döner yeni yüzler, orta noktaların uçları
    n = len(v); M = 1024
    while M < 3 * n: M *= 2
    ta = np.full(M, -1, np.int64); tb = np.empty(M, np.int64); tn = np.empty(M, np.int64); ua = []; ub = []; g = np.empty((4 * len(f), 3), np.int32); m = 0
    for i in range(len(f)):
        o = [-1, -1, -1]
        for k in range(3):
            a, b = f[i, k], f[i, (k + 1) % 3]; d = (v[a, 0] - v[b, 0]) ** 2 + (v[a, 1] - v[b, 1]) ** 2 + (v[a, 2] - v[b, 2]) ** 2
            if d <= .25 * (t2[a] + t2[b]) ** 2: continue
            p, q = (a, b) if a < b else (b, a); h = kar(p, q, 11) & (M - 1)
            while ta[h] >= 0 and not (ta[h] == p and tb[h] == q): h = (h + 1) & (M - 1)
            if ta[h] < 0: ta[h] = p; tb[h] = q; tn[h] = n + len(ua); ua.append(p); ub.append(q)
            o[k] = tn[h]
        s = (o[0] >= 0) + (o[1] >= 0) + (o[2] >= 0); a, b, c = np.int64(f[i, 0]), np.int64(f[i, 1]), np.int64(f[i, 2])
        if s == 0: g[m] = (a, b, c); m += 1
        elif s == 3: g[m] = (a, o[0], o[2]); g[m + 1] = (o[0], b, o[1]); g[m + 2] = (o[2], o[1], c); g[m + 3] = (o[0], o[1], o[2]); m += 4
        else:
            k = 0
            while not ((s == 1 and o[k] >= 0) or (s == 2 and o[k] < 0)): k += 1
            x, y, z = np.int64(f[i, k]), np.int64(f[i, (k + 1) % 3]), np.int64(f[i, (k + 2) % 3])
            if s == 1: w = o[k]; g[m] = (x, w, z); g[m + 1] = (w, y, z); m += 2
            else: w1 = o[(k + 1) % 3]; w2 = o[(k + 2) % 3]; g[m] = (x, y, w1); g[m + 1] = (x, w1, w2); g[m + 2] = (w2, w1, z); m += 3
    return g[:m].copy(), np.array(ua), np.array(ub)
@nb.njit(**hiz)
def _kac(v, f, t2):  # bölünecek kenar sayısı (kapalı ağda her kenar iki yüzde)
    m = 0
    for i in nb.prange(len(f)):
        for k in range(3):
            a, b = f[i, k], f[i, (k + 1) % 3]
            if (v[a, 0] - v[b, 0]) ** 2 + (v[a, 1] - v[b, 1]) ** 2 + (v[a, 2] - v[b, 2]) ** 2 > .25 * (t2[a] + t2[b]) ** 2: m += 1
    return m // 2
def sikla(v, f, alan, hedef, tur=5, en_cok=4_400_000):
    """Ağı istenen kenar boyuna kadar uyarlamalı sıklaştırır; en_cok köşeyi aşacaksa hedefi eşit oranda gevşetir.
    alan: {ad: (N,..) dizi} birlikte taşınır; hedef(v, alan) -> köşe başına kenar boyu (m). Döner: v, f, alan"""
    v = np.ascontiguousarray(v, np.float32); f = np.ascontiguousarray(f, np.int32); alan = dict(alan); kat = 1.36
    for _ in range(tur):
        t = hedef(v, alan).astype(np.float32); s = 0
        while len(v) + _kac(v, f, kat * t) > en_cok and s < 40: kat *= 1.06; s += 1
        if s == 40: break
        g, a, b = _bol(v, f, kat * t)
        if len(a) < .002 * len(v): break
        n = normaller(v, f); m = (v[a] + v[b]) * .5; m = m + .375 * (((v[a] - m) * n[a]).sum(1, keepdims=True) * n[a] + ((v[b] - m) * n[b]).sum(1, keepdims=True) * n[b]); v = np.concatenate([v, m]).astype(np.float32); f = g
        for k, q in alan.items(): alan[k] = np.concatenate([q, q[a] if k in ('kb', 'ka') else np.maximum(q[a], q[b]) if q.dtype.kind in 'iu' else ((q[a] + q[b]) * .5).astype(q.dtype)])  # kemik payı bir uçtan kopyalanır
    return v, f, alan
def hedef_kenar(v, alan): return np.clip(.040 * alan['boyut'], .0030, .0056)

# ------------------------------------------------------------------ yerleşim
@nb.njit(**tek)
def seyrelt(v, hc, kad):  # her küpten merkeze en yakın bir köşe
    n = len(v); M = 1024
    while M < 2 * n: M *= 2
    tab = np.full(M, -1, np.int64); uz = np.empty(M, np.float32)
    for i in range(n):
        g = hc[i]; x, y, z = v[i, 0] / g, v[i, 1] / g, v[i, 2] / g; a, b, c = int(np.floor(x)), int(np.floor(y)), int(np.floor(z)); d = (x - a - .5) ** 2 + (y - b - .5) ** 2 + (z - c - .5) ** 2; h = kar(a + 7919 * kad[i], b, c) & (M - 1)
        while True:
            j = tab[h]
            if j < 0: tab[h] = i; uz[h] = d; break
            if kad[j] == kad[i] and int(np.floor(v[j, 0] / g)) == a and int(np.floor(v[j, 1] / g)) == b and int(np.floor(v[j, 2] / g)) == c:
                if d < uz[h]: tab[h] = i; uz[h] = d
                break
            h = (h + 1) & (M - 1)
    return tab[tab >= 0]
def ornekle(v, L, oran):
    sp = oran * L; s0 = float(sp.min()); kad = np.rint(2 * np.log2(sp / s0)).astype(np.int64); return np.sort(seyrelt(v.astype(np.float64), s0 * 2. ** (kad / 2), kad))
def ayna(p): q = p.copy(); q[..., 0] *= -1; return q
def cizge(Q, N, sp, sim, k=13):  # örnek noktaların komşuluk çizgesi; sim: x=0 düzleminin ötesinde aynadaki komşular
    n = len(Q); yak = np.flatnonzero(Q[:, 0] < 4 * sp) if sim else np.zeros(0, np.int64); A = np.concatenate([Q, ayna(Q[yak])]); NA = np.concatenate([N, ayna(N[yak])]); es = np.concatenate([np.arange(n), yak + n])
    d, j = cKDTree(A).query(Q, k=k, workers=IP); i = np.repeat(np.arange(n), k - 1); j = j[:, 1:].ravel(); d = d[:, 1:].ravel(); ok = (d < 4.5 * sp[i]) & ((N[i] * NA[j]).sum(1) > .25) & (es[j] % n != i); i = i[ok]; e = es[j[ok]]
    ay = e >= n; j = e % n; a = np.concatenate([i * (2 * n) + e, j * (2 * n) + i + n * ay]); a = np.unique(a); i = a // (2 * n); e = a % (2 * n); bas = np.zeros(n + 1, np.int64); np.add.at(bas, i + 1, 1); return np.cumsum(bas), (e % n).astype(np.int32), (e >= n)
@nb.njit(**hiz)
def yon_yay(T, N, bas, kom, ay, tur):  # akışı yumuşat, teğet tut
    A = T.copy()
    for _ in range(tur):
        B = np.empty_like(A)
        for i in nb.prange(len(A)):
            x, y, z = A[i, 0], A[i, 1], A[i, 2]
            for e in range(bas[i], bas[i + 1]):
                j = kom[e]; w = .35; s = -1. if ay[e] else 1.; x += w * s * A[j, 0]; y += w * A[j, 1]; z += w * A[j, 2]
            d = x * N[i, 0] + y * N[i, 1] + z * N[i, 2]; x -= d * N[i, 0]; y -= d * N[i, 1]; z -= d * N[i, 2]; l = 1 / (np.sqrt(x * x + y * y + z * z) + 1e-12); B[i, 0] = x * l; B[i, 1] = y * l; B[i, 2] = z * l
        A = B
    return A
@nb.njit(inline='always', fastmath=True)
def latis(u, w, R, W):  # şaşırtmalı kafeste (0,0)'a göre en yakın düğüm
    m = np.floor(u / R); bu = bw = 0.; bd = 1e18
    for s in range(2):
        q = m + s; o = .5 * (q - 2 * np.floor(q * .5)); x = q * R; y = (np.floor(w / W - o + .5) + o) * W; d = (u - x) ** 2 * .75 / (R * R) + (w - y) ** 2 / (W * W)
        if d < bd: bd = d; bu = x; bw = y
    return bu, bw
@nb.njit(inline='always', fastmath=True)
def _konum1(i, Q, N, T, B, R, W, bas, kom, ay, P, var):
    pu = (P[i, 0] - Q[i, 0]) * T[i, 0] + (P[i, 1] - Q[i, 1]) * T[i, 1] + (P[i, 2] - Q[i, 2]) * T[i, 2]; pw = (P[i, 0] - Q[i, 0]) * B[i, 0] + (P[i, 1] - Q[i, 1]) * B[i, 1] + (P[i, 2] - Q[i, 2]) * B[i, 2]; w = 0.
    for e in range(bas[i], bas[i + 1]):
        j = kom[e]
        if not var[j]: continue
        s = -1. if ay[e] else 1.; dx, dy, dz = s * P[j, 0] - Q[i, 0], P[j, 1] - Q[i, 1], P[j, 2] - Q[i, 2]; nn = s * N[j, 0] * N[i, 0] + N[j, 1] * N[i, 1] + N[j, 2] * N[i, 2]
        if nn < .2: continue
        eu = dx * T[i, 0] + dy * T[i, 1] + dz * T[i, 2] - pu; ew = dx * B[i, 0] + dy * B[i, 1] + dz * B[i, 2] - pw; mu, mw = latis(eu, ew, R[i], W[i]); g = nn * nn; w += g; pu += (eu - mu) * g / w; pw += (ew - mw) * g / w
    mu, mw = latis(pu, pw, R[i], W[i]); pu -= mu; pw -= mw
    for k in range(3): P[i, k] = Q[i, k] + pu * T[i, k] + pw * B[i, k]
@nb.njit(**tek)
def konum_ilk(Q, N, T, B, R, W, bas, kom, ay, tohumlar):  # sırt çizgisinden dalga gibi yayılan ilk dizilim
    n = len(Q); P = Q.copy(); var = np.zeros(n, nb.boolean); gor = np.zeros(n, nb.boolean); mid = np.zeros(n, nb.boolean); sira = np.empty(n, np.int64); a = b = 0
    for t in tohumlar: mid[t] = True
    for t in tohumlar:  # önce yalnız sırt çizgisi
        if gor[t]: continue
        gor[t] = True; sira[b] = t; b += 1
        while a < b:
            i = sira[a]; a += 1; _konum1(i, Q, N, T, B, R, W, bas, kom, ay, P, var); var[i] = True
            for e in range(bas[i], bas[i + 1]):
                j = kom[e]
                if mid[j] and not gor[j]: gor[j] = True; sira[b] = j; b += 1
    a = 0; t = 0
    while True:
        while a < b:
            i = sira[a]; a += 1
            if not var[i]: _konum1(i, Q, N, T, B, R, W, bas, kom, ay, P, var); var[i] = True
            for e in range(bas[i], bas[i + 1]):
                j = kom[e]
                if not gor[j]: gor[j] = True; sira[b] = j; b += 1
        while t < n and gor[t]: t += 1
        if t == n: break
        gor[t] = True; sira[b] = t; b += 1
    return P
@nb.njit(**tek)
def konum_yay(Q, N, T, B, R, W, bas, kom, ay, P, tur):  # sıralı gevşetme: kararlı ve kalabalık makinede daha hızlı
    var = np.ones(len(Q), nb.boolean)
    for t in range(tur):
        for a in range(len(Q)): _konum1(a if t % 2 == 0 else len(Q) - 1 - a, Q, N, T, B, R, W, bas, kom, ay, P, var)
@nb.njit(**tek)
def merkez_sec(Q, T, B, R, W, bas, kom, ay, P, sira, esik):  # aynı düğümü gösteren noktalardan biri kalır
    al = np.zeros(len(Q), nb.boolean)
    for i in sira:
        ok = True
        for e in range(bas[i], bas[i + 1]):
            j = kom[e]
            if not al[j]: continue
            s = -1. if ay[e] else 1.; dx, dy, dz = s * P[j, 0] - P[i, 0], P[j, 1] - P[i, 1], P[j, 2] - P[i, 2]; u = (dx * T[i, 0] + dy * T[i, 1] + dz * T[i, 2]) * .866 / R[i]; w = (dx * B[i, 0] + dy * B[i, 1] + dz * B[i, 2]) / W[i]
            if u * u + w * w < esik * esik: ok = False; break
        al[i] = ok
    return al
@nb.njit(**hiz)
def olcu(Q, T, B, R, W, C, g, aday):  # her örneğin ölçülü uzaklıkta en yakın merkezi (güç payıyla)
    n, k = aday.shape; en = np.empty(n, np.int64); uz = np.empty(n)
    for i in nb.prange(n):
        bd = 1e18; bj = 0
        for a in range(k):
            j = aday[i, a]; dx, dy, dz = C[j, 0] - Q[i, 0], C[j, 1] - Q[i, 1], C[j, 2] - Q[i, 2]; u = (dx * T[i, 0] + dy * T[i, 1] + dz * T[i, 2]) * .866 / R[i]; w = (dx * B[i, 0] + dy * B[i, 1] + dz * B[i, 2]) / W[i]; h = (dx * dx + dy * dy + dz * dz) / (W[i] * W[i]); d = max(u * u + w * w, .5 * h) - (g[j] * g[j] - 1) * .28
            if d < bd: bd = d; bj = j
        en[i] = bj; uz[i] = np.sqrt(max(bd, 0))
    return en, uz
def cift(C, sim):  # ayna eşleriyle tam merkez listesi. Döner: noktalar, eş numarası, aynadaki mi
    if not sim: return C, np.arange(len(C)), np.zeros(len(C), bool)
    y = np.flatnonzero(C[:, 0] > 1e-6); return np.concatenate([C, ayna(C[y])]), np.concatenate([np.arange(len(C)), y]), np.concatenate([np.zeros(len(C), bool), np.ones(len(y), bool)])
def ayna_carpan(my): return np.where(my, -1., 1.)[:, None] * [1., 0, 0] + [0, 1., 1.]
def yon_onar(T, N):  # akışı boş ya da bozuk kalan yerde kuyruk yönü
    k = ~(np.linalg.norm(T, axis=1) > .5)
    if k.any(): y = np.where(np.abs(N[k, 2:3]) < .9, [[0, 0, 1.]], [[0, -1., 0]]); y = y - (y * N[k]).sum(1, keepdims=True) * N[k]; T[k] = y / np.linalg.norm(y, axis=1, keepdims=True)
    return T
def yerlestir(v, n, akis, L, en, bozuk, iri, sim, tohum, log=None):
    """Pul merkezlerini bulur. L: pul boyu, en: en/boy oranı, bozuk: 0 düzgün kafes .. 1 çakıl gibi düzensiz, iri: iri pul olasılığı.
    Döner: C, N, T, B (yerel eksenler), R (sıra adımı), W (en), guc (irilik), es (ayna eşi numarası), my (aynadaki mi)"""
    rg = np.random.default_rng(tohum); yer = np.flatnonzero(v[:, 0] >= -1e-5) if sim else np.arange(len(v)); s = yer[ornekle(v[yer], L[yer], .235)]
    Q = v[s].astype(np.float64); N = n[s].astype(np.float64); sp = .235 * L[s].astype(np.float64); R = .75 * L[s].astype(np.float64); W = (en[s] * L[s]).astype(np.float64); bz = bozuk[s].astype(np.float64); bas, kom, ay = cizge(Q, N, sp, sim)
    T = akis[s].astype(np.float64); T -= (T * N).sum(1, keepdims=True) * N; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; T = yon_onar(yon_yay(T, N, bas, kom, ay, 12), N); B = np.cross(N, T)
    # kafes: sırt çizgisinden yayılır, gevşetilir; aynı düğümü gösteren noktalardan biri merkez olur
    th = np.flatnonzero((np.abs(Q[:, 0]) < 1.1 * sp) & (N[:, 1] > .2)); th = th[np.argsort(np.abs(Q[th, 2] + 1.0))]
    if len(th) == 0: th = np.array([int(np.argmax(N[:, 1]))])
    P = konum_ilk(Q, N, T, B, R, W, bas, kom, ay, th); konum_yay(Q, N, T, B, R, W, bas, kom, ay, P, 90); q = np.linalg.norm(P - Q, axis=1) / W
    C = P[merkez_sec(Q, T, B, R, W, bas, kom, ay, P, np.argsort(q, kind='stable'), .55) & (q < .45)]; ag = cKDTree(Q); ornek = lambda C: ag.query(C, workers=IP)[1]
    ns = len(C); o = ornek(C); b = bz[o]; C = C + ((.02 + .32 * b) * W[o])[:, None] * (rg.uniform(-1, 1, (ns, 1)) * T[o] + rg.uniform(-1, 1, (ns, 1)) * B[o]); g = np.exp(rg.normal(0, 1, ns) * (.075 + .13 * b))
    for t in range(9):
        if t == 3:  # iri pullar: seyrek serpilir, komşuları küçülür
            o = ornek(C); al = np.zeros(len(C), bool); kap = al.copy(); kom2 = al.copy(); ag2 = cKDTree(C)
            for i in rg.permutation(len(C)):
                if kap[i] or rg.random() > iri[s[o[i]]]: continue
                al[i] = True; kap[ag2.query_ball_point(C[i], 2.35 * W[o[i]])] = True
            i = np.flatnonzero(al)
            if len(i): d, j = ag2.query(C[i], k=min(8, len(C)), workers=IP); kom2[j[(d < 1.25 * W[o[i]][:, None]) & (d > 0)]] = True; g[kom2] *= .91; g[i] = 1.18 + .16 * rg.random(len(i))
        if sim: C[np.abs(C[:, 0]) < .26 * W[ornek(C)], 0] = 0
        # çok yakın çiftleri ayıkla
        F, es, my = cift(C, sim); o = ornek(C); a, b_ = cKDTree(F).query_pairs(float(W.max()) * .55, output_type='ndarray').T; oa = o[es[a]]; sx = ayna_carpan(my[a]); d = F[a] - F[b_]
        du = (d * T[oa] * sx).sum(1) * .866 / R[oa]; dw = (d * B[oa] * sx).sum(1) / W[oa]; yak = (np.sqrt(du ** 2 + dw ** 2) < .56) & ((N[oa] * sx * N[o[es[b_]]] * ayna_carpan(my[b_])).sum(1) > .2); sil = np.zeros(len(C), bool)
        for i, j in zip(es[a[yak]], es[b_[yak]]):
            if i == j: C[i, 0] = 0
            elif not (sil[i] or sil[j]): sil[max(i, j)] = True
        C, g = C[~sil], g[~sil]
        # örnekleri merkezlere dağıt, merkezleri ağırlık noktasına çek, cılız hücreleri at
        F, es, my = cift(C, sim); k = min(7, len(F)); ei, uz = olcu(Q, T, B, R, W, F, g[es], cKDTree(F).query(Q, k=k, workers=IP)[1].reshape(len(Q), k)); kendi = ~my[ei]; e = ei[kendi]
        say = np.bincount(e, minlength=len(C)); top = np.stack([np.bincount(e, Q[kendi, i], len(C)) for i in range(3)], 1); med = np.median(say[say > 0]); orta = C[:, 0] < 1e-6; ok = say > .30 * np.where(orta & sim, med / 2, med)
        o = ornek(C); kz = (.30 + .35 * bz[o])[:, None]; C = np.where(say[:, None] > 0, C + kz * (top / np.maximum(say, 1)[:, None] - C), C); o = ornek(C); C = C - ((C - Q[o]) * N[o]).sum(1, keepdims=True) * N[o]
        if sim: C[orta, 0] = 0
        C, g = C[ok], g[ok]; ek = []
        if t < 7:  # boşlukları doldur
            bos = np.flatnonzero(uz > .80); bos = bos[np.argsort(-uz[bos])]
            if len(bos):
                kap = np.zeros(len(bos), bool); by = cKDTree(Q[bos]).query_ball_point(Q[bos], W[bos] * .62)
                for i in range(len(bos)):
                    if not kap[i]: ek.append(bos[i]); kap[by[i]] = True
                C = np.concatenate([C, Q[ek]]); g = np.concatenate([g, np.exp(rg.normal(0, 1, len(ek)) * .10)])
        if log is not None: log.append((len(C), int(sil.sum()), int((~ok).sum()), len(ek)))
    F, es, my = cift(C, sim); o = ornek(C)[es]; sx = ayna_carpan(my); return dict(C=F, N=N[o] * sx, T=T[o] * sx, B=B[o] * sx, R=R[o], W=W[o], guc=g[es], es=es, my=my)

# ------------------------------------------------------------------ bölgeler (iskeletten)
def iskelet_yukle(yol=None):
    D = json.load(open(yol or os.path.join(KOK, 'iskelet.json'))); P = {b['ad']: np.array(b['p'], float) for b in D['kemik']}; U = {k: np.array(q, float) for k, q in D['uc'].items()}; S = []
    def ek(a, b, ra, rb, tur, t0, t1): S.append((*a, *b, ra, rb, tur, t0, t1))
    ek(P['kafa'], P['kafa'] + [0, .02, -.7], .36, .36, 1, 0, .4); ek(P['kafa'] + [0, .02, -.7], U['burun'], .34, .15, 1, .4, 1); ek(P['cene'], U['cene'], .24, .12, 1, .2, 1)
    for s in 'rl':
        ek(P['kol_' + s], P['onkol_' + s], .42, .26, 4, 0, .5); ek(P['onkol_' + s], P['bilek_' + s], .26, .17, 4, .5, 1)
        for a, r in (('on', (.36, .21, .12, .07, .035)), ('ar', (.54, .27, .13, .075, .035))):
            q = [P[f'{a}{i}_{s}'] for i in (1, 2, 3)]; ek(q[0], q[1], r[0], r[1], 2, 0, .4); ek(q[1], q[2], r[1], r[2], 2, .4, .8)
            for j in range(1, 5): p = P[f'{a}p{j}_{s}']; ek(q[2], p, r[2] * .8, r[3], 3, .8, .92); ek(p, U[f'{a}p{j}_{s}'], r[3], r[4], 3, .92, 1)
    return dict(S=np.array(S), K=np.array(D['kesit'], float), P=P, U=U)
@nb.njit(**hiz)
def bolge(p, n, S, K):  # sütunlar: gövde, kafa, bacak, ayak, kanat payı | sırt açısı (0 üst..1 alt) | uzuv boyunca konum | dış yüz
    r = np.zeros((len(p), 8), np.float32)
    for i in nb.prange(len(p)):
        x, y, z = p[i, 0], p[i, 1], p[i, 2]; zz = kis(z, K[0, 0], K[-1, 0]); k = 0
        while k < len(K) - 2 and K[k + 1, 0] < zz: k += 1
        t = (zz - K[k, 0]) / (K[k + 1, 0] - K[k, 0]); cy = K[k, 1] + (K[k + 1, 1] - K[k, 1]) * t; a = K[k, 2] + (K[k + 1, 2] - K[k, 2]) * t; bu = K[k, 3] + (K[k + 1, 3] - K[k, 3]) * t; bd = K[k, 4] + (K[k + 1, 4] - K[k, 4]) * t; b = bu if y > cy else bd
        q = np.sqrt((x / a) ** 2 + ((y - cy) / b) ** 2); dg = max((q - 1) * min(a, b), 0); d = dg + abs(z - zz) * 1.5; w0 = np.exp(-d * 13); aci = np.arctan2(abs(x) / a, (y - cy) / b) / np.pi; w = np.zeros(5); w[0] = w0; tb = 0.; ub = 0.
        for s in range(len(S)):
            ux, uy, uz = S[s, 3] - S[s, 0], S[s, 4] - S[s, 1], S[s, 5] - S[s, 2]; L2 = ux * ux + uy * uy + uz * uz; t = kis(((x - S[s, 0]) * ux + (y - S[s, 1]) * uy + (z - S[s, 2]) * uz) / L2, 0., 1.)
            r0 = S[s, 6] + (S[s, 7] - S[s, 6]) * t; d0 = np.sqrt((x - S[s, 0] - ux * t) ** 2 + (y - S[s, 1] - uy * t) ** 2 + (z - S[s, 2] - uz * t) ** 2); d = d0 - r0; m = int(S[s, 8]); g = np.exp(-max(d, 0) * 16)
            if m == 1: g *= ss(-6.05, -6.35, z) * 2
            if m == 4: g *= ss(.03, .26, dg)  # gövde yüzeyi kanada yakın olsa da gövdedir
            w[m] = max(w[m], g); g = g * (r0 / (d0 + .02)) ** 6; tb += g * (S[s, 9] + (S[s, 10] - S[s, 9]) * t); ub += g
        if w[1] > 0: w[0] *= 1 - min(w[1], 1.)
        top = w.sum() + 1e-9; ny = np.arccos(kis(n[i, 1], -1., 1.)) / np.pi
        for k in range(5): r[i, k] = w[k] / top
        r[i, 5] = .76 * aci + .24 * ny if w[1] < .5 else ny; r[i, 6] = tb / (ub + 1e-12); r[i, 7] = .5 + .5 * n[i, 0] * (1. if x > 0 else -1.)
    return r

# ------------------------------------------------------------------ pul biçimi
@nb.njit(**hiz)
def hucreler(C, N, T, B, R, W, g, aday, ort, bos, kutu):
    """Her merkezin komşu düzlemleri (yerel u: akış, w: yan). ort: arka/ön bindirme payı, bos: aradaki boşluk (m). Döner: düzlemler (nx, ny, 1/d), sayı, erim"""
    n, k = aday.shape; D = np.zeros((n, 8, 3), np.float32); nd = np.zeros(n, np.int64); er = np.zeros(n)
    for i in nb.prange(n):
        s = kutu; px = np.array([-R[i] * 1.33 * s, R[i] * 1.33 * s, R[i] * 1.33 * s, -R[i] * 1.33 * s] + [0.] * 28); py = np.array([-W[i] * s, -W[i] * s, W[i] * s, W[i] * s] + [0.] * 28); pe = np.full(32, -1); m = 4; qx = np.empty(32); qy = np.empty(32); qe = np.empty(32, np.int64)
        X = np.empty(k); Y = np.empty(k); Z = np.empty(k); mu = .866 / R[i]; mw = 1 / W[i]; mu *= mu; mw *= mw
        for a in range(k):
            j = aday[i, a]; Z[a] = -1
            if j == i: continue
            ex, ey, ez = C[j, 0] - C[i, 0], C[j, 1] - C[i, 1], C[j, 2] - C[i, 2]
            if N[i, 0] * N[j, 0] + N[i, 1] * N[j, 1] + N[i, 2] * N[j, 2] < -.1: continue
            u = ex * T[i, 0] + ey * T[i, 1] + ez * T[i, 2]; w = ex * B[i, 0] + ey * B[i, 1] + ez * B[i, 2]; l = np.sqrt(u * u + w * w) + 1e-12; c = np.sqrt(ex * ex + ey * ey + ez * ez) / l
            if c > 1.7: continue
            u *= c; w *= c; me = u * u * mu + w * w * mw; nx, ny = u * mu, w * mw; nl = np.sqrt(nx * nx + ny * ny); d = me * .5 * kis(1 + .55 * (g[i] ** 2 - g[j] ** 2) / me, .55, 1.6) / nl; nx /= nl; ny /= nl; X[a] = nx; Y[a] = ny; Z[a] = d; q = 0; giris = -1
            for b in range(m):  # çokgeni düzlemle kırp
                b2 = b + 1 if b + 1 < m else 0; d1 = nx * px[b] + ny * py[b] - d; d2 = nx * px[b2] + ny * py[b2] - d
                if d1 <= 0: qx[q] = px[b]; qy[q] = py[b]; qe[q] = pe[b]; q += 1
                if (d1 <= 0) != (d2 <= 0): t = d1 / (d1 - d2); qx[q] = px[b] + t * (px[b2] - px[b]); qy[q] = py[b] + t * (py[b2] - py[b]); qe[q] = a if d1 <= 0 else pe[b]; q += 1
                if q > 30: break
            if q >= 3:
                m = q
                for b in range(m): px[b] = qx[b]; py[b] = qy[b]; pe[b] = qe[b]
        uz = np.zeros(m); r = 0.
        for b in range(m): b2 = b + 1 if b + 1 < m else 0; uz[b] = np.sqrt((px[b2] - px[b]) ** 2 + (py[b2] - py[b]) ** 2); r = max(r, np.sqrt(px[b] ** 2 + py[b] ** 2))
        q = 0
        while q < 8:
            b = -1; bu = .04 * W[i]
            for a in range(m):
                if uz[a] > bu: bu = uz[a]; b = a
            if b < 0: break
            uz[b] = 0; a = pe[b]
            if a >= 0: nx, ny, d = X[a], Y[a], Z[a]
            else: b2 = b + 1 if b + 1 < m else 0; ex = px[b2] - px[b]; ey = py[b2] - py[b]; l = np.sqrt(ex * ex + ey * ey); nx, ny = ey / l, -ex / l; d = nx * px[b] + ny * py[b]
            if d < 0: nx, ny, d = -nx, -ny, -d
            c2 = nx * nx; d = d * (1 + ort[i] * c2) - bos[i] * (1 - .75 * c2); d = max(d, .12 * W[i]); D[i, q, 0] = nx; D[i, q, 1] = ny; D[i, q, 2] = 1 / d; q += 1
        nd[i] = q; er[i] = r * (1 + ort[i])
    return D, nd, er
C0, T0, B0, N0, BOY, GEN, UZN, KAL, EGM, YAT, OMU, OMG, KUB, KOS, TAB, KEN, CUK, HAL, CEN, TOH, OMY, CIZ, SNF, CAT, SIV, DUY, NS = 0, 3, 6, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34
def bagla(C, er, k=30):  # her merkezin üstüne uzanabilecek öteki pullar
    n = len(C); ag = cKDTree(C); buy = er > np.quantile(er, .80); e1 = float(er[~buy].max()); j1 = ag.query(C, k=min(k, n), workers=IP)[1]; I = [np.repeat(np.arange(n), j1.shape[1])]; J = [j1.ravel()]; b = np.flatnonzero(buy); j2 = cKDTree(C[b]).query(C, k=min(14, len(b)), workers=IP)[1]; I.append(np.repeat(np.arange(n), j2.shape[1])); J.append(b[j2.ravel()]); i = np.concatenate(I); j = np.concatenate(J); d = np.linalg.norm(C[i] - C[j], axis=1); ok = d < er[j] + er[i]
    a = np.unique(i[ok] * n + j[ok]); i, j = a // n, a % n; bas = np.zeros(n + 1, np.int64); np.add.at(bas, i + 1, 1); return np.cumsum(bas), j.astype(np.int32)
@nb.njit(**tek)
def ince_deri(u, w, t, g, h):  # 3-20 mm ölçeğinde kırışık ağı, gözenek, lif ve çizik (m); ağ kaldırmıyorsa kendiliğinden söner
    wx = gur(u * 70, w * 70, t); wy = gur(u * 70 + 9, w * 70, t); d = 0.; k = sn(62., h)
    if k > .02: a1, a2, q = hucre2((u + .0050 * wx) / .023 + t, (w + .0050 * wy) / .0145 - t, 17); d -= .00062 * k * ss(.42, .0, a2 - a1) * ss(-.42, .22, gur(u * 12 + t, w * 12, 4.))  # kaba kırışık
    k = sn(118., h)
    if k > .02:
        a1, a2, q = hucre2((u + .0022 * wx) / .0118 + t, (w + .0022 * wy) / .0082 - t, 7); d -= .00050 * k * ss(.46, .0, a2 - a1) * (.35 + .65 * ss(-.35, .25, gur(u * 21 + t, w * 21, 5.))); a1, a2, q = hucre2(u / .0150 - t, w / .0150 + t, 9)
        if q & 7 < 3: d -= .00055 * k * ss(.20, .05, a1) * ss(.0, .1, a2 - a1)  # gözenek
    d += .00022 * gur(u * 70 + t, w * 250, t) * sn(250., h) + .00014 * gur(u * 420 + t, w * 420, t) * sn(420., h); q = abs(gur(u * 9 + w * 31 + t, w * 7 - u * 3, 11.)); d -= .00055 * ss(.045, .0, q) * ss(.05, .30, gur(u * 7 + t, w * 7, 13.)) * sn(300., h); return d * g  # son: ince çizikler
@nb.njit(**tek)
def pul_doku(u, w, L, W, t, ro, be, cuk, hal, ciz, cat, duy, h):
    """Tek pulun kendi yüzeyi (m): pütür, lif, ışınsal yivler, büyüme basamakları, çukurcuklar, çatlak, duyu çukuru. u, w: metre; be: kenara uzaklık"""
    un = 2 * u / L; d = 0.; iri = min(L / .13, 1.4); wx = gur(u / L * 6 + t, w / L * 6, 2.); wy = gur(u / L * 6 + t, w / L * 6, 7.)
    if cuk > 0:
        p = ss(.05, .42, gur(u * 9 + t, w * 9, t * .3)); a1, a2, q = hucre2((u + .004 * wx) / (.0185 * iri) + t, (w + .004 * wy) / (.0125 * iri) - t, 5); r = .26 + .34 * ((q >> 5) & 255) / 255.; c = max(1 - a1 / r, 0.); d -= cuk * 1.5 * r * 2 * c * (1.7 - .7 * c) * ss(.0, .30, a2 - a1) * p  # düzensiz çukurcuklar
        d += cuk * (.62 * fbm(u * 19 + t, w * 27, t, 2) + .42 * gur(u * 44 + t, w * 52, t) + .46 * gur(u * 17 + t, w * 88, t) * sn(88., h) + .30 * gur(u * 44 + t, w * 185, t + 3) * sn(185., h)) + ince_deri(u, w, t, min(cuk / .0010, 1.25), h)
    if ciz > 0:  # omurgadan kenara ışınsal yivler
        q = np.arctan2(w, u + .75 * L) + .10 * wx; g = gur(q * 14 + t, u / L * 2.6, t) + .55 * gur(q * 33 + t, u / L * 4.5, t + 4); d += ciz * .8 * g * ss(0., .35, ro) * ss(-.35, .35, gur(u / L * 2.2 + t, w / L * 3, 15.))
    if hal > 0:  # büyüme basamakları: kenara koşut, kırık
        q = be / (.050 * L + .0016) + .8 * gur(u / L * 5 + t, w / L * 5, 3.) + .25 * gur(u / L * 17 + t, w / L * 17, 6.); q -= np.floor(q); d += hal * (ss(0., .22, q) * (1 - q) - .42) * ss(.36 * L, .06 * L, be) * (.25 + .75 * ss(-.35, .25, gur(u / L * 3 + t, w / L * 3, 9.)))
    if cat > 0: q = abs(w - W * (.24 * np.sin(t * 7.) + .09 * gur(un * 2.5 + t, 0., 4.) + .03 * gur(un * 9 + t, 2., 4.))); d -= cat * max(1 - q / (.0028 + h * .6), 0.) * ss(-.45, .6, un)
    if duy > 0: q = np.sqrt((u - .30 * L) ** 2 + (w - W * .13 * np.sin(t * 3.)) ** 2) / max(duy, .8 * h); d -= .22 * duy * ss(1.25, .10, q)
    return d
@nb.njit(**tek)
def _yuzey1(i, v, n, h, yak, bas, kom, S, D, nd, zemin, buk, Z, K, E, U, V, A, O, G):
    x0, y0, z0 = float(v[i, 0]), float(v[i, 1]), float(v[i, 2]); c = yak[i]; f = 1 / (S[c, BOY] * .62); q = buk * S[c, BOY]; ax = abs(x0); sg = 1. if x0 >= 0 else -1.; hi = h[i]; zem = zemin[i]
    x = x0 + sg * q * gur(ax * f, y0 * f, z0 * f); y = y0 + q * gur(ax * f + 31.7, y0 * f, z0 * f); z = z0 + q * gur(ax * f, y0 * f + 17.3, z0 * f); f *= 3.4; q *= .30 * sn(f, hi); x += sg * q * gur(ax * f, y0 * f, z0 * f); y += q * gur(ax * f + 31.7, y0 * f, z0 * f); z += q * gur(ax * f, y0 * f + 17.3, z0 * f); bz = -1e9; bj = -1; be = bu = bw = ba = bx = by = bo = br = bq = 0.; enk = -1e9; aj = -1; am = ag = ah = aq = 0.; az = -1e9
    for a in range(bas[c], bas[c + 1]):
        j = kom[a]; dx, dy, dz = x - S[j, 0], y - S[j, 1], z - S[j, 2]; r2 = dx * dx + dy * dy + dz * dz
        if r2 > S[j, UZN] * S[j, UZN]: continue
        nn = n[i, 0] * S[j, N0] + n[i, 1] * S[j, N0 + 1] + n[i, 2] * S[j, N0 + 2]
        if nn < .05: continue
        u = dx * S[j, T0] + dy * S[j, T0 + 1] + dz * S[j, T0 + 2]; w = dx * S[j, B0] + dy * S[j, B0 + 1] + dz * S[j, B0 + 2]; r = np.sqrt(u * u + w * w) + 1e-9; k = np.sqrt(r2) / r; k = min(k, 1.5); u *= k; w *= k; r *= k
        ps = S[j, KOS]; g = 0.; gx = gy = 0.; us = u * (1 - S[j, SIV] * max(1 - 2 * abs(w) / S[j, GEN], 0.)) if u > 0 else u  # sivri uç
        for b in range(nd[j]):
            t = (us * D[j, b, 0] + w * D[j, b, 1]) * D[j, b, 2]
            if t > 0: t1 = t ** (ps - 1); g += t1 * t; gx += t1 * D[j, b, 0] * D[j, b, 2]; gy += t1 * D[j, b, 1] * D[j, b, 2]
        ro = g ** (1 / ps); gl = np.sqrt(gx * gx + gy * gy) + 1e-12; gx /= gl; gy /= gl; L = S[j, BOY]; sm = (1 - ro) * (r / ro if ro > .10 else .45 * S[j, GEN])
        if sm > -.6 * S[j, CEN] - .002 and sm < 2.2 * S[j, CEN] + .002:  # kenar çentiği
            t = S[j, TOH]; c1 = gur(u / L * 8 + t, w / L * 8, t * .37); c2 = gur(u / L * 21 + t, w / L * 21, t * .7); sm -= S[j, CEN] * (max(c1 - .10, 0) * 2.6 + .30 * c2 * min(L / (62 * hi), 1.) ** 2) * (.35 + .65 * max(gx, 0))
        enk = max(enk, sm)
        if sm < -.6 * hi: continue
        e = max(S[j, KEN], min(1.7 * hi, .15 * L)); q = ss(.02, .42, gx) if S[j, SNF] == 0 else 0.; et = .45 * e * q; un = 2 * u / L
        q2 = abs(w - S[j, OMY] - .07 * S[j, GEN] * gur(un * 1.3 + S[j, TOH], .5, 1.)); om = max(1 - q2 / S[j, OMG], 0.); om = om ** 1.4 * (1 - .28 * om * om) * 1.38 * ss(-1.35, .45, un) * (1 + .22 * gur(un * 3.5 + S[j, TOH], 2.5, 1.)); zt = S[j, TAB] + S[j, KAL] + S[j, EGM] * u + S[j, YAT] * w + S[j, KUB] * (1 - ro * ro) + S[j, OMU] * om
        if sm <= et:
            if q > .3 and zt > az: az = zt; aj = j; am = sm; ag = gx; ah = gy; aq = q
            if sm <= 0 or q >= 1: continue
        t = min((sm - et) / (e * (1 - q) + 1e-6), 1.)
        if t <= 0: continue
        kn = np.sqrt(t * (2 - t)) * (1 - .34 * q * (1 - min(sm / (.075 * L + 1.2 * hi), 1.)) ** 2); zz = zem + (zt - zem) * kn
        if zz > bz: bz = zz; bj = j; be = sm; bu = u; bw = w; ba = gx; bx = gx; by = gy; bo = om; br = ro; bq = q
    if bj < 0: Z[i] = zem + .0011 * gur(ax * 95, y0 * 95, z0 * 95) * sn(95., hi) + ince_deri(ax + .7 * y0, z0 + .4 * y0, 3.3, 1.2, hi); K[i] = -1; E[i] = max(enk, -.5)
    else:
        j = bj; L = S[j, BOY]; e = max(S[j, KEN], min(1.7 * hi, .15 * L)); d = pul_doku(bu, bw, L, S[j, GEN], S[j, TOH], br, be, S[j, CUK], S[j, HAL], S[j, CIZ], S[j, CAT], S[j, DUY], hi)
        Z[i] = bz + d * max(ss(0., 1.3 * e, be), .7 * bq); K[i] = j; E[i] = be; U[i] = 2 * bu / L; V[i] = 2 * bw / S[j, GEN]; A[i] = ba; O[i] = bo
    if aj >= 0 and az > (bz if bj >= 0 else zem) + .30 * S[aj, KAL]:  # dudağın altına çek
        g = aq * (am - .30 * hi)
        for k in range(3): G[i, k] = g * (ag * S[aj, T0 + k] + ah * S[aj, B0 + k])
        A[i] = -2.
    elif bq > 0 and be < 2.6 * e:  # dudağa çek
        j = bj; o = min(.22 * S[j, KAL], .5 * hi); et = .45 * e * bq; g = bq * (be + o) * (1 - ss(et + .75 * hi, 2.6 * e, be))
        for k in range(3): G[i, k] = g * (bx * S[j, T0 + k] + by * S[j, B0 + k])
@nb.njit(**hiz)
def yuzey(v, n, h, yak, bas, kom, S, D, nd, zemin, buk):
    """Her köşede en üstteki pul. Döner: z (m), kimlik, kenara uzaklık (m), u, w (-1..1), kenarın arkaya bakışı (-1..1; -2: dudağın altı), omurga payı, kayma (3).
    Arka kenar bir basamaktır: üstteki köşeler dudağa, alttakiler dudağın altına çekilir; yan kenarlar yumuşak oluktur."""
    m = len(v); Z = np.empty(m, np.float32); K = np.empty(m, np.int32); E = np.empty(m, np.float32); U = np.zeros(m, np.float32); V = np.zeros(m, np.float32); A = np.zeros(m, np.float32); O = np.zeros(m, np.float32); G = np.zeros((m, 3), np.float32)
    for i in nb.prange(m): _yuzey1(i, v, n, h, yak, bas, kom, S, D, nd, zemin, buk, Z, K, E, U, V, A, O, G)
    return Z, K, E, U, V, A, O, G
@nb.njit(**tek)
def daire_dolgu(p, r, sira, sik):  # boşluklara büyükten küçüğe yuvarlak taneler
    n = len(p); hc = r.max() * 2; M = 1024
    while M < 2 * n: M *= 2
    bas = np.full(M, -1, np.int64); son = np.full(n, -1, np.int64); al = []
    for i in sira:
        a, b, c = int(np.floor(p[i, 0] / hc)), int(np.floor(p[i, 1] / hc)), int(np.floor(p[i, 2] / hc)); ok = True
        for x in range(-1, 2):
            for y in range(-1, 2):
                for z in range(-1, 2):
                    j = bas[kar(a + x, b + y, c + z) & (M - 1)]
                    while j >= 0 and ok:
                        d = (p[i, 0] - p[j, 0]) ** 2 + (p[i, 1] - p[j, 1]) ** 2 + (p[i, 2] - p[j, 2]) ** 2
                        if d < (sik * (r[i] + r[j])) ** 2: ok = False
                        j = son[j]
                if not ok: break
            if not ok: break
        if ok: h = kar(a, b, c) & (M - 1); son[i] = bas[h]; bas[h] = i; al.append(i)
    return np.array(al)

# ------------------------------------------------------------------ pul türleri: sütunlar levha (sırt, uyluk), baklava (yan, boyun), çakıl (eklem, yüz), kuyruk/pençe üstü
AYAR = dict(  # boya oran (çukur, halka, cizik, centik metre); sıra: levha, baklava, çakıl, yüz
    kal=(.038, .046, .046, .030), egim=(.074, .046, .026, .022), yatik=(.044, .044, .045, .035), omurga=(.105, .052, .000, .000), omur_en=(.36, .30, .40, .40), kubbe=(.010, .038, .046, .020), kose=(9.0, 6.0, 5.0, 6.5), kenar=(.036, .070, .120, .065), sivri=(.17, .15, .00, .00),
    cukur=(.0018, .0010, .0006, .0008), halka=(.0016, .0009, .0000, .0005), centik=(.0120, .0050, .0010, .0008), cizik=(.0016, .0010, .0002, .0006), bosluk=(.030, .034, .044, .038), bindirme=(.12, .10, .00, .00), zemin=-.0050, bukum=.040)
def bicim(Y, bl, L, ger, rg, simet):
    """Merkezlere biçim değerleri verir. bl: bölge ağırlıkları, ger: derinin gerginliği 0-1 (pullar aralanır). Döner: S tablosu, bindirme, boşluk, tür payları"""
    n = len(L); es = Y['es'] if simet else np.arange(n); m = int(es.max()) + 1; r = lambda s=1., o=0.: (np.clip(rg.normal(0, 1, m), -2, 2) * s + o)[es]; q = lambda: rg.random(m)[es]; g = Y['guc']; L = np.minimum(L * np.clip(g, .8, 1.3), .27); yz = np.clip(bl[:, 1] * (1 - .7 * SS(.075, .12, L)) + .60 * bl[:, 3], 0, 1); pl = SS(.135, .185, L) * (1 - yz); pb = (1 - SS(.045, .085, L)) * (1 - yz); fl = np.maximum(1 - pl - pb - yz, 0); P = np.stack([pl, fl, pb, yz], 1); P /= P.sum(1, keepdims=True); k = lambda ad: P @ np.array(AYAR[ad]); S = np.zeros((n, NS)); S[:, C0:C0 + 3] = Y['C']; S[:, N0:N0 + 3] = Y['N']
    a = r(.075) * np.where(Y['my'], -1, 1); c, s = np.cos(a)[:, None], np.sin(a)[:, None]; S[:, T0:T0 + 3], S[:, B0:B0 + 3] = c * Y['T'] + s * Y['B'], c * Y['B'] - s * Y['T']  # her pul biraz dönük
    sirt = 1 - bl[:, 5]; kuy = SS(2.6, 5., Y['C'][:, 2]) * bl[:, 0]; dik = np.maximum(SS(.45, .80, sirt), .8 * (bl[:, 2] + bl[:, 4]) * SS(.62, .90, bl[:, 7]) * (1 - pb)); iri = SS(1.10, 1.24, g); boyun = SS(-2.2, -3.4, Y['C'][:, 2]) * (1 - bl[:, 1]); S[:, BOY] = L; S[:, GEN] = Y['W'] * np.clip(g, .85, 1.25)
    S[:, KAL] = L * k('kal') * np.exp(r(.16)) * (1 + .18 * iri); S[:, EGM] = k('egim') * (1 + r(.28)) * (.85 + .55 * dik); S[:, YAT] = k('yatik') * r(.8); S[:, OMU] = L * (k('omurga') * (.30 + .80 * dik + .55 * iri) + (.055 * kuy + .035 * boyun) * dik) * np.exp(r(.25)); S[:, OMU] = np.minimum(S[:, OMU], .025); S[:, EGM] = np.minimum(S[:, EGM], .036 / L);  # en iri levhada bile kabartma 5-6 cm'yi aşmasın
    S[:, OMG] = S[:, GEN] * k('omur_en') * np.exp(r(.12)); S[:, KUB] = L * k('kubbe') * np.exp(r(.3)); S[:, KOS] = np.clip(k('kose') * np.exp(r(.20)), 3, 14); S[:, TAB] = L * (r(.010) + .012 * iri); S[:, KEN] = L * k('kenar') + .0008; S[:, SIV] = np.clip(k('sivri') * (.45 + .75 * dik + .35 * iri + .4 * kuy) * (1 + r(.3)), 0, .34)
    S[:, CUK] = k('cukur') * np.exp(r(.4)); S[:, HAL] = k('halka') * np.exp(r(.4)); S[:, CEN] = k('centik') * np.where(q() < .28, 1.8, .55); S[:, TOH] = q() * 900; S[:, OMY] = S[:, GEN] * r(.045); S[:, CIZ] = k('cizik') * np.exp(r(.3)); S[:, SNF] = 0; S[:, CAT] = np.where((q() < .16 * pl + .05 * fl) & (L > .09), .0032, 0); S[:, DUY] = np.where(q() < .75 * fl + .35 * (pb + yz) * (L > .028), np.clip(.034 * L, .0012, .0050), 0)  # duyu çukuru: timsahtaki gibi pul başına bir nokta
    return S, k('bindirme') * np.exp(r(.25)) * (1 - .9 * ger) * (.8 + .9 * dik * fl), L * k('bosluk') * np.exp(r(.30)) + L * .16 * ger, P
def dolgu(v, n, akis, E, K, yer, sim, rg, simet, enb=.022, enk=.0052):
    """Pulların arasındaki geniş boşluklara küçük, yassı, köşeli taneler döşer; dar aralar çıplak deri kalır."""
    c = yer[(E[yer] < -enk) & (K[yer] < 0)]; r = np.minimum(-E[c] * 1.02, enb).astype(np.float64)
    if len(c) == 0: return None
    kes = .55 + .45 * gurv(np.abs(v[c].astype(np.float64)) * 23. + 40.) + .3 * rg.random(len(c)); r = np.maximum(r * np.clip(kes + .25, .55, 1.), enk * .8); a = daire_dolgu(v[c].astype(np.float64), r, np.argsort(-r * (.7 + .3 * rg.random(len(r))), kind='stable'), .90); c, r = c[a], r[a]; F, es, my = cift(v[c].astype(np.float64), sim); r = r[es]; m = len(F); sx = np.where(my, -1., 1.)[:, None] * np.array([1., 0, 0]) + np.array([0, 1., 1.]); f = rg.random(len(c))[es] * 6.283; N = n[c][es] * sx; T = akis[c][es] * sx; T = T - (T * N).sum(1, keepdims=True) * N; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; B = np.cross(N, T) * np.where(my, -1., 1.)[:, None]; T, B = np.cos(f)[:, None] * T + np.sin(f)[:, None] * B, np.cos(f)[:, None] * B - np.sin(f)[:, None] * T; q = lambda: rg.random(len(c))[es]
    S = np.zeros((m, NS)); S[:, C0:C0 + 3] = F; S[:, T0:T0 + 3] = T; S[:, B0:B0 + 3] = B; S[:, N0:N0 + 3] = N; S[:, BOY] = 2.2 * r; S[:, GEN] = 2 * r; S[:, KAL] = r * (.12 + .22 * q()); S[:, EGM] = .16 * q(); S[:, YAT] = .30 * (q() - .5); S[:, OMG] = r; S[:, KUB] = r * (.08 + .14 * q()); S[:, KOS] = 3.2 + 2 * q(); S[:, KEN] = r * .60; S[:, TOH] = q() * 900; S[:, SNF] = 1; S[:, CUK] = .0006
    D, nd, er = hucreler(F, N, T, B, r * 1.65 * (.9 + .3 * q()), r * 2 * (.9 + .3 * q()), np.ones(m), cKDTree(F).query(F, k=min(10, m), workers=IP)[1], np.zeros(m), r * .12, .54); return S, D, nd, er * 1.02 + .002

# ------------------------------------------------------------------ karın levhaları
def karin_alani(v, n, akis, tip, pay=.0, tohum=0):
    """tip==1 bölgesinde akış boyunca artan evre (her tam sayı bir levha) ve yanlamasına konum. Döner: köşe dizini, evre, w (-1..1), adım (m)"""
    from scipy.sparse import coo_matrix, diags
    from scipy.sparse.linalg import spsolve
    k = np.flatnonzero(tip == 1)
    if len(k) < 200: return None
    p = v[k].astype(np.float64); s = k[seyrelt(p, np.full(len(k), .035), np.zeros(len(k), np.int64))]; Q = v[s].astype(np.float64); N = n[s]; T = akis[s].astype(np.float64)
    zb = np.linspace(p[:, 2].min(), p[:, 2].max() + 1e-6, 90); b = np.digitize(p[:, 2], zb); gen = np.array([np.quantile(np.abs(p[b == i, 0]), .985) if (b == i).sum() > 5 else np.nan for i in range(1, len(zb) + 1)]); x = np.arange(len(gen)); ok = ~np.isnan(gen); gen = np.interp(x, x[ok], gen[ok]); q = np.ones(7) / 7; gen = np.convolve(np.pad(gen, 3, mode='edge'), q, 'valid'); gz = lambda z: np.interp(z, zb, gen)
    ad = .085 + .30 * gz(Q[:, 2]); d, j = cKDTree(Q).query(Q, k=9, workers=IP); i = np.repeat(np.arange(len(Q)), 8); j = j[:, 1:].ravel(); ok = (d[:, 1:].ravel() < .12) & ((N[i] * N[j]).sum(1) > .3); i, j = i[ok], j[ok]
    e = Q[j] - Q[i]; g = .5 * ((e * T[i]).sum(1) / ad[i] + (e * T[j]).sum(1) / ad[j]); m = len(Q); A = coo_matrix((np.ones(len(i)), (i, j)), (m, m)).tocsr(); G = coo_matrix((g, (i, j)), (m, m)).tocsr(); G = (G - G.T); A = A + A.T; M = diags(np.asarray(A.sum(1)).ravel() + 1e-6) - A; r = -np.asarray(G.sum(1)).ravel(); f = spsolve(M.tocsc(), r); f -= f.min()
    d, j = cKDTree(Q).query(p, k=4, workers=IP); w = 1 / (d + .004) ** 2; w /= w.sum(1, keepdims=True); ev = np.zeros(len(k))
    for a in range(4): ev += w[:, a] * (f[j[:, a]] + ((p - Q[j[:, a]]) * T[j[:, a]]).sum(1) / ad[j[:, a]])
    return k, ev, p[:, 0] / gz(p[:, 2]), .085 + .30 * gz(p[:, 2])
@nb.njit(**tek)
def levha_doku(x, y, z, t, a, bk, h):  # karın levhasının ince yüzeyi (m): kenara koşut büyüme sırtları, boyuna kırışıklar, çukurcuk
    g = a / .30; q = bk / (.062 * a + .001) + .9 * gur(x * 3.5 + t, y * 5, z * 5) + .22 * gur(x * 17 + t, y * 17, z * 17); q -= np.floor(q); d = g * .0024 * (ss(0., .30, q) * (1 - q) - .40) * ss(.62 * a, .05 * a, bk) * (.25 + .75 * ss(-.30, .30, gur(x * 2.6 + t, y * 3, z * 3)))
    d += g * (.0016 * gur(x * 23 + t, y * 9, z * 4.) + .0010 * gur(x * 62 + t, y * 25, z * 8) * sn(62., h) + .0005 * gur(x * 150 + t, y * 60, z * 14) * sn(150., h) + .0016 * fbm(x * 9 + t, y * 9, z * 9, 3)); c1, c2, _ = hucre2(x * 41 + t, z * 41 + y * 13, 3); return d - g * .0014 * max(1 - c1 / .32, 0.) * ss(-.05, .3, gur(x * 6 + t, y * 6, z * 6))
@nb.njit(**tek)
def _karin1(i, p, h, ev, w, ad, kal, no0, Z, K, E, U, V, G, O):
    x, y, z = float(p[i, 0]), float(p[i, 1]), float(p[i, 2]); W = w[i]; a = ad[i]; aw = abs(W); sr = .58 + .045 * gur(z * 1.9, .5, 7.) + .020 * gur(z * 6., 1.5, 7.); yan = aw > sr; f = ev[i] + .28 * W * W + .050 * gur(x * 3.1, y * 3.1, z * 3.1) + .018 * gur(x * 11, y * 11, z * 11)
    if yan: f += .5 + .14 * (abs(aw - .5 * (sr + 1.04)) / (.5 * (1.04 - sr))) ** 5
    else: f += .13 * (aw / sr) ** 7  # arka köşeler yuvarlak
    no = int(np.floor(f)); u = f - no; kim = 4 * no + (0 if not yan else (1 if W > 0 else 2)); t = kim * 1.618; T = kal * a * (.85 + .30 * rnd(kim, 3, 1)) * (.80 if yan else 1.); bk = (1 - u) * a; bk -= .012 * max(gur(x * 12 + t, z * 5, t) - .20, 0.) * (a / .3) * 1.8 + .0020 * gur(x * 38 + t, 0., t); gn = a / .30 * .9 + .05; yk = (aw - sr if yan else sr - aw) * gn  # şerit kenarına uzaklık (m)
    e = max(.028 * a, 1.7 * h[i]); et = .45 * e; q = min(max(yk, 0.) / (1.6 * e), 1.); ky = np.sqrt(q * (2 - q))
    if bk <= et: Z[i] = T * .16; K[i] = no0 + kim + 4; E[i] = max(bk, 0.); U[i] = -1.; G[i] = bk - .30 * h[i]; O[i] = -1.  # dudağın altı
    else:
        pah = 1 - .40 * (1 - min(bk / (.055 * a + 1.2 * h[i]), 1.)) ** 2; zt = (T * (.16 + .92 * u ** 1.25) + (0. if yan else .22 * T + .30 * T * max(1 - aw / .13, 0.) * ss(.0, .8, u))) * pah
        Z[i] = (zt + levha_doku(x, y, z, t, a, bk, h[i])) * ky - .004 * (1 - ky); K[i] = no0 + kim; E[i] = min(bk, 1.4 * max(yk, 0.) + .004); U[i] = 2 * u - 1; O[i] = ss(.55, 0., aw / .13) if not yan else 0.; o = min(.2 * T, .5 * h[i]); G[i] = (bk + o) * (1 - ss(et + .75 * h[i], 2.6 * e, bk))
    V[i] = yk
@nb.njit(**hiz)
def karin_yuzey(p, h, ev, w, ad, kal, no0):  # geniş, kalın, üst üste binen karın levhaları: ortada geniş şerit, yanlarda yarım adım kaymış dar şeritler
    m = len(p); Z = np.empty(m, np.float32); K = np.empty(m, np.int32); E = np.empty(m, np.float32); U = np.empty(m, np.float32); V = np.empty(m, np.float32); G = np.zeros(m, np.float32); O = np.zeros(m, np.float32)
    for i in nb.prange(m): _karin1(i, p, h, ev, w, ad, kal, no0, Z, K, E, U, V, G, O)
    return Z, K, E, U, V, G, O
@nb.njit(**hiz)
def _akan(v, akis, bas, kom, yer, dur, yon):  # her köşenin akış yönündeki halka komşusu
    m = len(v); nx = np.empty(m, np.int64); uz = np.zeros(m, np.float32)
    for i in nb.prange(m):
        nx[i] = i
        if not yer[i] or dur[i]: continue
        en = .3
        for e in range(bas[i], bas[i + 1]):
            j = kom[e]; dx, dy, dz = v[j, 0] - v[i, 0], v[j, 1] - v[i, 1], v[j, 2] - v[i, 2]; l = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; c = yon * (dx * akis[i, 0] + dy * akis[i, 1] + dz * akis[i, 2]) / l
            if c > en: en = c; nx[i] = j; uz[i] = c * l
    return nx, uz
def basamak_oku(v, akis, m1, cuk, bas, kom):
    """Yontuda hazır duran levha basamaklarını okur. cuk: ince ölçekte çukurluk (m). Döner: arka kenara uzaklık (m), levha boyunca konum -1..1, levha numarası"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    yer = m1 > .5; dur = yer & (cuk > max(.0009, float(np.quantile(cuk[yer], .90)) * .8)); sonuc = []
    for yon in (1., -1.):
        nx, uz = _akan(v, akis, bas, kom, yer, dur, yon)
        for _ in range(9): uz = uz + uz[nx]; nx = nx[nx]
        sonuc.append((uz, nx))
    (E, son), (F, _) = sonuc; k = np.flatnonzero(dur); yr = np.full(len(v), -1, np.int64); yr[k] = np.arange(len(k)); i = np.repeat(np.arange(len(v)), np.diff(bas)); ok = dur[i] & dur[kom]; et = connected_components(coo_matrix((np.ones(ok.sum(), np.int8), (yr[i[ok]], yr[kom[ok]])), (len(k), len(k))), directed=False)[1] if len(k) else np.zeros(0, int)
    no = np.zeros(len(v), np.int64); s = yr[son]; no[s >= 0] = 1 + et[s[s >= 0]]; t = np.maximum(E + F, 1e-4); return yay(E.astype(np.float32), bas, kom, 3, .7), yay(((F - E) / t).astype(np.float32), bas, kom, 3, .7), no, yay(t.astype(np.float32), bas, kom, 6, .7)
@nb.njit(**hiz)
def karin_ince(p, h, e, a, no):  # hazır levhanın üstüne ince doku (m)
    r = np.empty(len(p), np.float32)
    for i in nb.prange(len(p)): r[i] = levha_doku(float(p[i, 0]), float(p[i, 1]), float(p[i, 2]), no[i] * 1.618, kis(a[i], .04, .35), float(e[i]), h[i]) * ss(.0, .012, e[i])
    return r

# ------------------------------------------------------------------ eski yara izleri: (noktalar, yarım genişlik m). Tek taraflı, bilerek simetrisiz
IZLER = [([(-.95, .42, -.42), (-.98, .02, -.05), (-.90, -.42, .30)], .013), ([(-.93, .52, -.24), (-.96, .10, .14), (-.88, -.34, .50)], .017), ([(-.90, .52, -.02), (-.92, .16, .34), (-.86, -.18, .62)], .011),
         ([(.36, 1.32, -4.10), (.47, 1.02, -3.62), (.44, .62, -3.22)], .014), ([(.92, -.20, 1.62), (1.02, -.62, 1.78), (.98, -1.00, 1.86)], .012), ([(-.20, 2.02, -7.12), (-.25, 1.88, -6.98), (-.24, 1.72, -6.90)], .006), ([(.34, .18, 4.75), (.36, -.02, 5.0), (.30, -.22, 5.28)], .010), ([(-.62, .60, 1.30), (-.70, .30, 1.62)], .009)]
def yara_alani(v, n, ag=None):
    """Yara çizgilerini yüzeye oturtur. Döner: yara dokusu 0-1, kabarık kenar 0-1, uzaklık (m)"""
    ag = ag or cKDTree(v); nk = []; gn = []
    for no, (p, w) in enumerate(IZLER):
        p = np.array(p, float); u = np.linspace(0, 1, 60); t = np.linspace(0, 1, len(p)); c = np.stack([np.interp(u, t, p[:, k]) if len(p) < 3 else np.polyval(np.polyfit(t, p[:, k], 2), u) for k in range(3)], 1); d, j = ag.query(c, workers=IP)
        if np.median(d) > .22: continue  # gövde orada değil
        c = v[j].astype(float)
        for _ in range(4): c[1:-1] = .25 * c[:-2] + .5 * c[1:-1] + .25 * c[2:]
        c = np.stack([np.interp(np.linspace(0, 1, 700), u, c[:, k]) for k in range(3)], 1); s = np.linspace(0, 1, 700); nk.append(c); gn.append(w * np.sqrt(np.sin(np.pi * np.clip(s, .003, .997))) * (1 + .35 * gur_v(np.stack([s * 9, s * 0 + no, s * 0], 1), 1.) + .25 * gur_v(np.stack([s * 31, s * 0 + no, s * 0], 1), 1.)))
    y = np.zeros(len(v), np.float32); kn = y.copy(); d = np.full(len(v), 1., np.float32)
    if nk:
        nk, gn = np.concatenate(nk), np.concatenate(gn); a, j = cKDTree(nk).query(v, distance_upper_bound=.12, workers=IP); k = np.flatnonzero(np.isfinite(a)); a, g = a[k] + .0035 * gur_v(v[k], 38.) + .002 * gur_v(v[k], 95.), gn[j[k]]; y[k] = SS(1.05, .55, a / g); kn[k] = SS(2.6, 1.15, a / g) * (1 - y[k]); d[k] = a
    return y, kn, d

# ------------------------------------------------------------------ renk
PAL = dict(  # doğrusal yansıtma renkleri: ışıkta görünen ton bundan parlaktır
    sirt=(.0125, .0078, .0077), koyu=(.033, .0052, .0049), kizil=(.063, .0048, .0040), kan=(.096, .0053, .0040), pas=(.110, .0160, .0063), karin=(.235, .122, .053), karin2=(.052, .0165, .0085), uc=(.0112, .0075, .0072), boynuz=(.36, .215, .120), kir=(.0060, .0042, .0038), deri=(.115, .0150, .0085), toz=(.150, .095, .066), kurum=(.0055, .0050, .0048), agiz=(.090, .0180, .0165), yara=(.235, .085, .060))
@nb.njit(inline='always', fastmath=True)
def kr(c, r, t):
    for k in range(3): c[k] += (r[k] - c[k]) * t
@nb.njit(**tek)
def _boya1(i, v, n, h, K, E, U, V, A, O, oy, ince, dis, S, SR, SA, kn0, tr, eksen, kurum, islak, soluk, P, R, F):
    boy, kir, toz, krm, agz, kar_, kar2, der, yar = P[0], P[1], P[2], P[3], P[4], P[5], P[6], P[7], P[8]; x, y, z = float(v[i, 0]), float(v[i, 1]), float(v[i, 2]); c = np.empty(3); e = np.empty(3); j = K[i]; q1 = gur(x * 26, y * 26, z * 26); q2 = fbm(x * 75 + 3, y * 75, z * 75, 2); q3 = gur(x * 5.2, y * 5.2, z * 5.2); karin = j >= kn0; dolgu = (not karin) and j >= 0 and S[j, SNF] == 1
    if j < 0 or dolgu:  # pulların arasındaki deri ve taneler
        a = (.75 + .5 * rnd(j, 7, 1) if dolgu else 1.) * .62
        lk = min(tr[i, 0] / .045, 1.) ** 1.5  # koyu yerde deri de koyu
        for k in range(3): c[k] = a * (.58 * tr[i, k] + .42 * der[k] * lk)
        asn = .35; Lp = .03; pr = .72
    elif karin:  # dipte koyu kızıl kahve, ortada tozlu toprak sarısı, kenarda solgun
        a = .78 + .40 * rnd(j, 11, 4); lk = eksen[i]; q = ss(-1.05, .45, U[i] + .35 * q1 + .25 * q3) * ss(.0, .035, V[i]) * (1 - .55 * ss(.05, .5, q3 + .3 * q1)) * (.72 + .28 * rnd(j, 5, 9)); t = 1 + .22 * gur(x * 58, y * 22, z * 7) + .12 * gur(x * 130, y * 50, z * 13)
        for k in range(3): c[k] = a * t * ((kar2[k] + (kar_[k] - kar2[k]) * q) * .80 + .20 * 1.6 * tr[i, k]) * lk + (1 - lk) * (1.25 * tr[i, k] + .004)
        asn = .75; Lp = .24; pr = .60
    else:
        for k in range(3): c[k] = SR[j, k]
        asn = SA[j]; Lp = S[j, BOY]; pr = .61 + .04 * ss(.085, .045, Lp) + .12 * (rnd(j, 5, 2) - .5) + .05 * ss(.045, .014, c[0])
    ug = U[i] + .20 * q1 + .16 * q3 + .10 * q2; t = (.46 + .60 * ss(-1.15, .50, ug)) * (1 + .15 * q3) * (1 + .20 * q2 + .10 * q1)  # dibi koyu, ucu açık
    if j >= 0 and not dolgu: t *= (1.08 - .20 * ss(.05 * Lp, .30 * Lp, E[i])) * (1 - .38 * ss(.02, .42, gur(x * 15 + 7, y * 15, z * 15) + .45 * q1 + .25 * q2))  # ortası koyu, kenarı açık, lekeli
    q4 = gur(x * 230, y * 230, z * 230) * sn(230., h[i]) + .8 * gur(x * 480, y * 480, z * 480) * sn(480., h[i]); t *= 1 + .16 * q4; pr += .06 * q3 + .07 * q2 + .06 * q4 + .03
    for k in range(3): c[k] *= t
    if j >= 0:
        if not dolgu and not karin: kr(c, kir, .42 * ss(-.30, -1.05, ug))
        lk = max(c[0], .02)
        for k in range(3): e[k] = 1.45 * c[k] + boy[k] * (.016 + .20 * min(lk, .3))
        q = asn * (.55 * ss(.35, .95, dis[i]) * ss(-.25, .45, q1 + .6 * q3) + .75 * ss(.55, 1., O[i]) * ss(-.6, .5, U[i]) * ss(-.30, .40, q1 + q2)); q = min(q, 1.); kr(c, e, .70 * q); pr -= .08 * q  # aşınmış sırtlar
        if not dolgu:  # boynuzsu solgun arka kenar
            for k in range(3): e[k] = (1.65 if not karin else 1.) * c[k] + boy[k] * ((.026 if not karin else .055) + (.36 if not karin else 1.6) * min(lk, .15))  # aşınma pulun kendi tonunun açığı, az kemik rengi
            q = ss(.085 * Lp + .0015, .012 * Lp, E[i]) * ss(-.10, .5, A[i]) * (.35 + .65 * ss(-.45, .30, q1 + .5 * q2)) * (.50 + .75 * asn); kr(c, e, min(.80 * q, .92)); pr -= .05 * q
            q = ss(.018 * Lp, .045 * Lp, E[i]) * ss(.19 * Lp, .07 * Lp, E[i]) * ss(-.12, .42, q1 + .55 * q2 + .35 * q3) * asn; kr(c, e, min(.62 * q, .8)); pr -= .04 * q  # yastığın omzunda aşınma halkası
    if j >= 0 and not dolgu and not karin and rnd(j, 21, 5) < .10:  # soyulan eski deri: ince, solgun zar
        q = ss(-.02, .10, gur(x * 17 + j, y * 17, z * 17) + .35 * q1 + .10) * ss(.25, .02, oy[i])
        for k in range(3): e[k] = .45 * c[k] + .22 * boy[k] * (.25 + 3. * min(tr[i, 0], .12))
        kr(c, e, .55 * q); pr += .10 * q
    if j >= 0 and not dolgu and not karin and S[j, DUY] > 0:  # duyu çukuru koyu nokta
        q = np.sqrt((.5 * U[i] - .30) ** 2 * Lp * Lp + (.5 * V[i] * S[j, GEN] - S[j, GEN] * .13 * np.sin(S[j, TOH] * 3.)) ** 2) / max(S[j, DUY], .8 * h[i]); kr(c, kir, .62 * ss(1.15, .45, q))
    if soluk[i] > 0:  # iyileşmiş yara: solgun, parlak, damarlı
        a = .75 + .35 * q1 + .25 * q2
        for k in range(3): e[k] = yar[k] * a * (.45 + .55 * min(tr[i, 0] / .06, 1.3))
        kr(c, e, min(.85 * soluk[i], 1.)); pr += (.42 - pr) * .8 * soluk[i]
    q = max(-ince[i], 0.) * .30 + 1.
    for k in range(3): c[k] *= q
    q = ss(.06, .75, ince[i]); kr(c, kir, .58 * q); pr += .14 * q
    q = ss(.10, .62, oy[i])
    for k in range(3): e[k] = .24 * c[k] + .22 * kir[k] + .15 * tr[i, k]
    kr(c, e, .72 * q); q = ss(.45, .95, oy[i])
    for k in range(3): e[k] = .50 * kir[k] + .24 * tr[i, k]
    kr(c, e, .85 * q); pr += .28 * q  # aralarda kir, yumuşak yerlerde koyu kızıl deri
    q = max(n[i, 1], 0.) * ss(.02, .22, oy[i]) * ss(.65, .30, oy[i]) * (.35 + .65 * ss(-.2, .5, q3 + .5 * q1)); kr(c, toz, (.03 + .8 * min(tr[i, 0], .12)) * q); pr += .15 * q  # üstte toz, koyu sırtta çok az
    if islak[i] > 0: a = (1 + .35 * q1 + .25 * q2) * (.55 + .55 * ss(-.4, .4, q3 + .4 * q1)); e[0] = agz[0] * a; e[1] = agz[1] * a; e[2] = agz[2] * a * (1.1 - .25 * q3); kr(c, e, islak[i]); pr += (.30 - pr) * islak[i]
    q = kurum[i]
    if q > 0: q = min(q * (1 + .55 * q1 + .5 * q3), 1.); q = max(q, 0.) * (.80 + .20 * oy[i]); kr(c, krm, .93 * q); pr += (.80 - pr) * .8 * q
    for k in range(3): R[i, k] = kis(c[k], .002, .85)
    F[i] = kis(pr, .18, .96)
@nb.njit(**hiz)
def boya(v, n, h, K, E, U, V, A, O, oy, ince, dis, S, SR, SA, kn0, tr, eksen, kurum, islak, soluk, P):
    """Köşe renkleri. oy: oyuk 0-1, ince/dis: küçük ölçekte çukur/tümsek 0-1, SR: pul rengi, SA: pul aşınması, tr: bölge rengi, eksen: 1 gövde/kafa 0 uzuv. P: palet satırları"""
    m = len(v); R = np.empty((m, 3), np.float32); F = np.empty(m, np.float32)
    for i in nb.prange(m): _boya1(i, v, n, h, K, E, U, V, A, O, oy, ince, dis, S, SR, SA, kn0, tr, eksen, kurum, islak, soluk, P, R, F)
    return R, F
def karis(a, b, t): t = np.asarray(t)[..., None]; return a + (b - a) * t
def taban_renk(p, bl, r1=0., r2=0.):
    """Bölgeye göre ana renk. bl: bolge() çıktısı, r1: sınır sapması (geçişler pul pul dağılsın), r2: parlaklık sapması"""
    c = {k: np.array(q) for k, q in PAL.items()}; q = p.copy(); q[:, 0] = np.abs(q[:, 0]); g1 = gur_v(q, 1.1); g2 = gur_v(q, 2.9, 5.); g3 = gur_v(q * [.35, .35, 1.], 1.9, 3.); cub = SS(-.05, .55, g3 + .35 * g2)  # sırttan inen koyu diller
    ac = bl[:, 5] + .045 * g1 + .040 * g2 + r1; ab = ac - .17 * cub * SS(.80, .30, ac); z = p[:, 2]
    g = karis(c['sirt'], c['koyu'], SS(.12, .24, ab)); g = karis(g, c['kizil'], SS(.20, .36, ab)); g = karis(g, c['kan'], SS(.36, .56, ab + .05 * g2)); g = karis(g, c['pas'], .75 * SS(.60, .76, ac)); g = karis(g, c['karin2'], .8 * SS(.72, .84, ac))
    g = karis(g, c['uc'], .85 * SS(5.0, 10.5, z + 1.2 * r1 + .5 * g2))
    b = karis(c['kizil'], c['kan'], SS(-.3, .5, g2)); b = karis(b, c['koyu'], SS(.42, .85, bl[:, 7] + .25 * g1 + r1) * .60); b = karis(b, c['uc'], SS(.36, .70, bl[:, 6] + .10 * g1 + .6 * r1))
    k = karis(c['sirt'], c['koyu'], SS(.16, .32, ac)); k = karis(k, c['kizil'], SS(.28, .50, ac)); k = karis(k, c['kan'], SS(.42, .62, ac) * .55); k = karis(k, c['karin2'], SS(.66, .86, ac) * .8)
    w = karis(c['koyu'], c['kizil'], SS(.3, .6, ac)); w = karis(w, c['uc'], SS(.15, .55, bl[:, 6]))
    r = g * bl[:, :1] + k * bl[:, 1:2] + b * (bl[:, 2:3] + bl[:, 3:4]) + w * bl[:, 4:5]; r = r / bl[:, :5].sum(1, keepdims=True); return r * np.exp(np.asarray(r2) * np.ones(len(p)) + .16 * g2 + .10 * gur_v(q, 6.7, 8.))[:, None]

# ------------------------------------------------------------------ ana işlev
def kivrim(v, n, sp=.028):
    """Yüzeyin birkaç santimlik kıvrımı (1/m): artı çukur, eksi tümsek"""
    s = seyrelt(v.astype(np.float64), np.full(len(v), sp), np.zeros(len(v), np.int64))
    Q = v[s].astype(np.float64); N = n[s].astype(np.float64); ag = cKDTree(Q); j = ag.query(Q, k=min(13, len(Q)), workers=IP)[1][:, 1:]
    e = Q[j] - Q[:, None]; ok = (N[j] * N[:, None]).sum(2) > 0; say = np.maximum(ok.sum(1), 1)
    k = (2 * (e * N[:, None]).sum(2) / np.maximum((e * e).sum(2), 1e-9) * ok).sum(1) / say
    for _ in range(3): k = (k + (k[j] * ok).sum(1)) / (1 + ok.sum(1))
    return k[ag.query(v, workers=IP)[1]]
def pul_renkleri(S, bl, P, es, rg, tam):
    """Pul başına ana renk ve aşınma. es: ayna eşi numaraları (tam aynada aynı pay)"""
    n = len(S); m = int(es.max()) + 1; r = (lambda s: rg.normal(0, s, m)[es]) if tam else (lambda s: rg.normal(0, s, n)); t = rg.random(m)[es] if tam else rg.random(n); hu = r(1.)
    c = taban_renk(S[:, :3], bl, r(.040), r(.10))
    c = np.where((t < .030)[:, None], c * [.45, .62, .75], c)      # tek tük kararmış pul
    c = np.where((t > .975)[:, None], c * [1.55, 1.9, 1.7], c)     # tek tük solgun pul
    c = c * np.stack([1 + 0 * hu, 1 + .14 * hu, 1 + .07 * hu], 1)  # hafif ton oynaması
    return np.clip(c, .003, .8), np.clip(.55 + r(.22) + .15 * P[:, 0], .1, 1.2)
def is_alani(v, q, tip, burun):
    """Ağız ve burun çevresinde is 0-1, geriye doğru yalanmış"""
    k = .95 * SS(.46, .08, np.linalg.norm((q - burun) * [1, 1.2, .8], axis=1) * (1 + .35 * gur_v(q * [1, 1, .4], 6.))); a = np.flatnonzero(tip == 2)
    if len(a):
        d = np.minimum(cKDTree(v[a[::max(1, len(a) // 40000)]]).query(v, distance_upper_bound=.3, workers=IP)[0], 1.)
        k = np.maximum(k, .92 * SS(.15, .012, d * (1 + .75 * gur_v(q * [1, 1, .35], 9., 4.) + .3 * gur_v(q, 31.))))
    return k.astype(np.float32)
def pulla(v, f, akis, boyut, tip, tohum=1, simetri=1, karin='yap', yara=True, iskelet=None, guc=1., kayma=1., gunluk=None):
    """Pürüzsüz derinin üstüne pul döşer. Köşe sayısı ve sırası değişmez.
    v (N,3), f (M,3), akis (N,3), boyut (N, metre), tip (N: 0 pul, 1 karın levhası, 2 ağız içi, 3 yumuşak kıvrım, 4 göz kapağı)
    simetri: 0 yok, 1 yerleşim aynalı (çentik, eğim, renk oynamaları serbest), 2 tam ayna (yara da olmaz)
    karin: 'yap' levhaları kendisi yapar, 'var' yontudaki hazır basamakları okur. guc: kabartma çarpanı. gunluk: ilerleme yazan işlev
    kayma: dudakların yana taşması; pulla doğrudan doku ızgarasında (texel = köşe) çalıştırılırsa 0 verin, normal haritası temiz çıkar
    Döner: dict(v, renk (doğrusal), puruz, oyuk (0 yüzey .. 1 pul arası), yansima (yansıma gücü 0-1: gölgelendiricide F0 çarpanı), kimlik (-1 çıplak deri), z (kabartma, m))"""
    nb.set_num_threads(IP); t0 = time.time(); tam = simetri == 2; rg = np.random.default_rng(tohum)
    say = lambda s: gunluk and gunluk(f'{time.time() - t0:6.1f} sn  {s}')
    v = np.ascontiguousarray(v, np.float32); f = np.ascontiguousarray(f, np.int32); nv = len(v); tip = np.asarray(tip).astype(np.int32)
    akis = np.nan_to_num(np.ascontiguousarray(akis, np.float32)); boyut = np.nan_to_num(np.asarray(boyut, np.float32), nan=.05)
    if (np.cross(v[f[:, 0]].astype(np.float64), v[f[:, 1]]) * v[f[:, 2]]).sum() < 0: f = f[:, ::-1].copy()  # yüzler dışa baksın

    # 1) ağ, bölgeler, kıvrımlar
    n = normaller(v, f); bas, kom = komsuluk(nv, f); h = aralik(v, bas, kom); hm = float(np.median(h)); I = iskelet_yukle(iskelet)
    q = v.copy(); q[:, 0] = np.abs(q[:, 0]); it = lambda s, k=.8: int(np.clip(np.ceil(2 * (s / hm) ** 2 / k), 1, 400))  # s metre yarıçaplı yumuşatmanın tur sayısı
    say(f'ağ {nv} köşe, aralık {hm * 1000:.1f} mm')
    m1 = yay((tip == 1).astype(np.float32), bas, kom, it(.018 if karin == 'yap' else .006), .8); m2 = yay((tip == 2).astype(np.float32), bas, kom, it(.006), .8)
    bv = bolge(v, n, I['S'], I['K']); kv = kivrim(v, n); yr, yk, yd = yara_alani(v, n) if yara and not tam else (np.zeros(nv, np.float32),) * 2 + (np.ones(nv, np.float32),)
    vy = yay3(v, bas, kom, it(.0065), .8); cuk = ((vy - v) * n).sum(1); vy = yay3(vy, bas, kom, it(.013), .8); cuk2 = ((vy - v) * n).sum(1); del vy  # yontunun ince ve orta çukurları
    say('bölge, kıvrım, yara')

    # 2) pul boyu ve düzen: kıvrımda ve yara çevresinde küçülür, ince uzuvda yarıçapı aşmaz
    L = boyut * (1 + .20 * gur_v(q, 1.5) + .11 * gur_v(q, 3.9, 9.)) * (1 - .45 * SS(3.5, 11., kv)) * (1 - .40 * SS(.075, .01, yd)); L = np.minimum(L, np.maximum(.95 / np.maximum(-kv, 1e-3), .030))
    L = np.where(tip == 3, np.minimum(L, .030), np.where(tip == 4, np.minimum(L, .017), L)); L = np.clip(L, .014, .30).astype(np.float32)
    bz = .12 + .88 * (1 - SS(.045, .085, L)) + .14 * SS(.10, .13, L) * SS(.17, .14, L); iri = np.clip(.22 + .55 * SS(.05, .09, L) * SS(.175, .13, L) + .25 * bv[:, 1], 0, 1) * (1 - .7 * SS(3., 4.5, v[:, 2]) * bv[:, 0])

    # 3) yerleşim: yalnız pullu yerde
    sec = np.flatnonzero((m1 < .97) & (m2 < .9)); Y = yerlestir(v[sec], n[sec], akis[sec], L[sec], np.full(len(sec), .80, np.float32), bz[sec], iri[sec], simetri > 0, tohum)
    C = Y['C']; kk = sec[cKDTree(v[sec]).query(C, workers=IP)[1]]; tut = (m1[kk] < .50) & (m2[kk] < .30) & (yr[kk] < .5); bl = bv[kk]; say(f'yerleşim {tut.sum()} pul')
    c = C.copy(); c[:, 0] = np.abs(c[:, 0]); ger = SS(.05, .55, gur_v(c, 1.35, 21.) + .5 * gur_v(c, 3.3, 2.)) * SS(.40, .62, bl[:, 5]) * bl[:, 0] * .8  # gergin deri: pullar aralanır
    ger = np.clip(ger + .35 * SS(2., 8., kv[kk]) + .55 * (tip[kk] == 3), 0, 1)

    # 4) biçim ve komşu düzlemleri
    S, ort, bos, P = bicim(Y, bl, L[kk], ger, rg, tam)
    D, nd, er = hucreler(C, S[:, N0:N0 + 3].copy(), S[:, T0:T0 + 3].copy(), S[:, B0:B0 + 3].copy(), Y['R'], Y['W'], Y['guc'], cKDTree(C).query(C, k=min(18, len(C)), workers=IP)[1], ort, bos, 1.05)
    S[:, UZN] = er / (1 - S[:, SIV]) * 1.02 + .004; S, D, nd, bl, P, es = S[tut], D[tut], nd[tut], bl[tut], P[tut], Y['es'][tut]; ns = len(S)

    # 5) yüzey, boşluklara dolgu, yeniden yüzey
    zm = (AYAR['zemin'] * np.clip(L / .12, .18, 1.)).astype(np.float32)
    def olc(S, D, nd): b, k = bagla(S[:, :3], S[:, UZN]); return yuzey(v, n, h, cKDTree(S[:, :3]).query(v, workers=IP)[1], b, k, S, D, nd, zm, AYAR['bukum'])
    Z, K, E = olc(S, D, nd)[:3]; ku = (m1 < .75) & (m2 < .5) & (yr < .3); dl = dolgu(v, n, akis, E, K, np.flatnonzero(ku & ((v[:, 0] >= -1e-5) | (simetri == 0))), simetri > 0, rg, tam)
    if dl is not None: S = np.concatenate([S, dl[0]]); S[ns:, UZN] = dl[3]; D = np.concatenate([D, dl[1]]); nd = np.concatenate([nd, dl[2]])
    Z, K, E, U, V, A, O, G = olc(S, D, nd); kn0 = len(S); say(f'yüzey, dolgu {kn0 - ns}, çıplak %{100 * (K[ku] < 0).mean():.1f}')

    # 6) karın levhaları (numaraları kn0'dan başlar); sınırda yan pullar üstte kalır
    k = np.flatnonzero(m1 > .04)
    if len(k) > 200 and karin == 'yap':
        k, ev, w, ad = karin_alani(v, n, akis, np.where(m1 > .04, 1, 0)); zk, kk_, ek, uk, vk, gk, okk = karin_yuzey(v[k], h[k], ev, w, ad, .078, kn0); ic = SS(.10, .60, m1[k]); zk = zk * ic - .004 * (1 - ic)
        a = zk > np.where(K[k] < 0, -1., Z[k]); b = k[a]; Z[b] = zk[a]; K[b] = np.maximum(kk_[a], kn0); E[b] = ek[a]; U[b] = uk[a]; V[b] = vk[a]; A[b] = np.where(okk[a] < 0, -2, 1); O[b] = np.maximum(okk[a], 0); G[b] = gk[a][:, None] * akis[b]
        say(f'karın {len(np.unique(K[K >= kn0]))} levha')
    elif len(k) > 200:
        ek, uk, no, ad = basamak_oku(v, akis, m1, cuk, bas, kom); d = karin_ince(v, h, ek, ad, no); b = np.flatnonzero((m1 > .5) & ~((K >= 0) & (K < ns)))
        Z[b] = d[b] + .002; K[b] = kn0 + no[b]; E[b] = ek[b]; U[b] = uk[b]; V[b] = .2; A[b] = 1; O[b] = 0; G[b] = 0; say(f'hazır basamaklı {len(np.unique(no[b]))} levha')

    # 7) yara dokusu, ağız içi, kabartma
    a = yr > 0
    if a.any(): p = v[a]; Z[a] = Z[a] * (1 - yr[a]) + yr[a] * (.0028 + .0022 * gur_v(p, 31.) + .0012 * gur_v(p, 80.)); G[a] *= (1 - yr[a])[:, None]; K[yr > .5] = -1; A[yr > .5] = 0
    Z = (Z + .0022 * yk) * (1 - m2); G = G * (guc * kayma * (1 - m2))[:, None]; a = m2 > .5
    if a.any(): p = v[a]; Z[a] += (.0007 * gur_v(p * [1, 1, .45], 62.) + .0004 * gur_v(p, 150.)) * m2[a]
    Z = (Z * guc).astype(np.float32); y = v + n * Z[:, None] + G

    # 8) oyuk: pul aralarından ve yontunun kendi kıvrımlarından; ince: kılcal çukur (+) / tümsek (-)
    dr = np.where(m1 > .5, .010, np.clip(.055 * L, .0025, .0090)); ek = yay(Z, bas, kom, it(.0035), .8); ei = yay(ek, bas, kom, it(.0055), .8); eo = yay(ei, bas, kom, it(.0085), .8); eb = yay(eo, bas, kom, it(.021), .8)
    ince = np.clip((ek - Z) / .00065, -1, 1); dis = np.clip((Z - ei) / (.20 * dr), 0, 1) * np.clip((Z - eb) / (.30 * dr), 0, 1); dis = np.maximum(dis, SS(.0006, .0022, -cuk))
    oy = 1 - np.exp(-1.5 * np.maximum(np.maximum((eo - Z) / (.62 * dr) - .22, (eb - Z) / (1.5 * dr) - .30), 0)); oy = np.maximum(oy, np.maximum(.60 * (K < 0) * (yr < .5), .85 * (A < -1.5)))
    oy = 1 - (1 - oy) * (1 - .80 * SS(.0005, .0032, cuk)) * (1 - .45 * SS(.0012, .0075, cuk2)); oy = yay(oy.astype(np.float32), bas, kom, 1, .5); say('oyuk')

    # 9) renk ve pürüz
    kb = yay(kv.astype(np.float32), bas, kom, it(.010), .8); form = (1 - .46 * SS(1.2, 9., kb)) * (1 + .34 * SS(1.2, 9., -kb))  # kas araları koyu, kas sırtları açık: gövdenin biçimi pulların altından okunsun
    SR, SA = pul_renkleri(S[:ns], bl, P, es, rg, tam); SR = np.concatenate([SR * form[kk[tut]][:, None], np.zeros((kn0 - ns, 3))]); SA = np.concatenate([SA, np.full(kn0 - ns, .3)]); tr = (taban_renk(v.astype(np.float64), bv) * form[:, None]).astype(np.float32)
    R, F = boya(q if tam else v, n, h, K, E, U, V, A, O, oy, ince.astype(np.float32), dis.astype(np.float32), S, SR, SA, kn0, tr, np.clip(bv[:, 0] + bv[:, 1], 0, 1), is_alani(v, q, tip, I['U']['burun']), m2, np.maximum(yr, .45 * yk), np.array([PAL[k] for k in ('boynuz', 'kir', 'toz', 'kurum', 'agiz', 'karin', 'karin2', 'deri', 'yara')])); say('renk')
    yn = (.42 + .10 * np.clip(bv[:, 1], 0, 1)) * (1 - .85 * oy); yn = np.where(m2 > .3, .9, yn).astype(np.float32)  # koyu pulun alçak güneşte boz görünmesini önler
    return dict(v=y.astype(np.float32), renk=R, puruz=F, oyuk=oy.astype(np.float32), yansima=yn, kimlik=K, z=Z)

# ------------------------------------------------------------------ ayrı parçalar: boynuz, sırt levhası, diş, pençe, dil, göz
PARCA = dict(  # tür: (kök, orta, uç rengi, kök/uç pürüzü)
    b10=((.225, .172, .118), (.066, .045, .033), (.0125, .0098, .0092), .70, .48), b11=((.034, .0070, .0058), (.0115, .0078, .0075), (.0135, .0100, .0090), .84, .74), b12=((.150, .070, .026), (.480, .370, .205), (.600, .510, .340), .42, .20),
    b13=((.210, .125, .070), (.030, .0185, .0140), (.0105, .0085, .0080), .64, .45), b14=((.085, .0150, .0150), (.120, .0230, .0220), (.070, .0130, .0150), .34, .30), b15=((.045, .0140, .0100), (.62, .27, .030), (.30, .070, .0090), .07, .07))
@nb.njit(**tek)
def _parca1(i, v, n, h, tip, kok, no, E, D, d):
    j = no[i]; x, y, z = float(v[i, 0]), float(v[i, 1]), float(v[i, 2]); k = tip[i]; s = kok[i]; t = j * 7.13; e1 = n[i, 0] * E[j, 3] + n[i, 1] * E[j, 4] + n[i, 2] * E[j, 5]; e2 = n[i, 0] * E[j, 6] + n[i, 1] * E[j, 7] + n[i, 2] * E[j, 8]; L = E[j, 9]; R = E[j, 10]; hi = h[i]; w = (x - E[j, 0]) * E[j, 6] + (y - E[j, 1]) * E[j, 7] + (z - E[j, 2]) * E[j, 8]; q = 0.; m = 0.
    if k == 10:  # boynuz: halka halka büyüme, boyuna lif, kök çatlağı
        p = 34 * L / 1.4 * (1 - (1 - s) ** 1.25) + .55 * gur(e1 * 1.6 + t, e2 * 1.6, s * 9) + .20 * gur(e1 * 5 + t, e2 * 5, s * 40); p -= np.floor(p); q = .0021 * (ss(0., .30, p) * (1 - p) - .40) * (1 - s) ** .7 * min(R / .06, 1.); q += .0011 * gur(e1 * 9 + t, e2 * 9, s * L * 7) + .0006 * gur(e1 * 26 + t, e2 * 26, s * L * 11) + .0005 * fbm(x * 45, y * 45, z * 45, 2); c = abs(gur(e1 * 3.1 + t, e2 * 3.1, s * 2.2)); q -= .0026 * ss(.035, .0, c) * ss(.55, .10, s); m = ss(.035, .0, c) * ss(.55, .10, s)
    elif k == 11:  # sırt levhası: kökten uca yivler, kat kat kenar
        q = .0022 * gur(w * 34 + t, s * 2.2, t) + .0013 * gur(w * 88 + t, s * 4, t + 3) * sn(88., hi) + .0011 * fbm(x * 30, y * 30, z * 30, 3); p = s * L / .034 + .8 * gur(w * 12 + t, s * 3, 5.); p -= np.floor(p); q += .0014 * (ss(0., .25, p) * (1 - p) - .4) * ss(-.3, .3, gur(w * 9 + t, s * 6, 8.)) + ince_deri(w, s * L, t, 1.1, hi)
    elif k == 12: q = .00022 * gur(e1 * 13 + t, e2 * 13, s * 3) * min(R / .012, 1.); c = abs(gur(e1 * 4 + t, e2 * 4, s * 2.)); m = ss(.028, .0, c) * .6; q -= .00018 * m  # diş: ince çatlak
    elif k == 13: q = .0008 * gur(e1 * 11 + t, e2 * 11, s * 2.2) * min(R / .025, 1.) + .0004 * gur(e1 * 30 + t, e2 * 30, s * 4) + .0003 * fbm(x * 60, y * 60, z * 60, 2)
    elif k == 14: a, b, c = hucre2(x / .0065, z / .0065, 21); q = .0010 * max(1 - a / .5, 0.) + .0012 * gur(x * 30, y * 30, z * 12)
    D[i] = q; d[i] = m
@nb.njit(**hiz)
def _parca(v, n, h, tip, kok, no, E):
    D = np.zeros(len(v), np.float32); d = np.zeros(len(v), np.float32)
    for i in nb.prange(len(v)): _parca1(i, v, n, h, tip, kok, no, E, D, d)
    return D, d
def goz_boya(u, yan, g2):
    """Göz küresi rengi: kehribar iris, dik yarık bebek. u: küre merkezinden birim yön, yan: +1 sağ, -1 sol"""
    kk, iris, dis = map(np.array, PARCA['b15'][:3]); gz = np.concatenate([.915 * yan, .10 + 0 * yan, -.39 + 0 * yan], 1); gz /= np.linalg.norm(gz, axis=1, keepdims=True)
    yk = np.array([[0, 1., 0]]) - gz[:, 1:2] * gz; yk /= np.linalg.norm(yk, axis=1, keepdims=True); yn = np.cross(yk, gz); X, Y = (u * yn).sum(1), (u * yk).sum(1); te = np.arccos(np.clip((u * gz).sum(1), -1, 1)); fi = np.arctan2(Y, X)
    lif = .5 + .5 * _gurv3(np.cos(fi) * 9, np.sin(fi) * 9, te * 5) + .35 * _gurv3(np.cos(fi) * 24, np.sin(fi) * 24, te * 9); c = karis(iris, dis, np.clip(SS(.16, .52, te) + .35 * (lif - .5), 0, 1)) * (.55 + .75 * lif)[:, None]
    c = karis(c, np.array([.012, .004, .003]), SS(.49, .585, te)); be = .062 * np.sqrt(np.clip(1 - (Y / .47) ** 2, 0, 1)); c = karis(c, np.array([.0012, .001, .001]), SS(be + .014, be - .006, np.abs(X)) * (np.abs(Y) < .47))  # iris çemberi, bebek
    return karis(kk * (1 + .5 * g2[:, None]), c, SS(.60, .56, te))
def giydir(v, f, tip, kok, tohum=1, en_cok=1_600_000, gunluk=None):
    """Ayrı parçaları (tip 10 boynuz, 11 sırt levhası, 12 diş, 13 pençe, 14 dil, 15 göz) dokular ve boyar. kok: 0 dip .. 1 uç.
    Ağı da sıklaştırır, yeni yüzler f içindedir. Döner: dict(v, f, renk, puruz, oyuk, tip, kok)"""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    nb.set_num_threads(IP); t0 = time.time(); sik = np.array([.0035, .0048, .0017, .0028, .0030, .0012], np.float32)  # tür başına kenar boyu (m)
    v, f, A = sikla(v, f, dict(tip=np.asarray(tip).astype(np.int32), kok=np.asarray(kok, np.float32)), lambda v, a: sik[a['tip'] - 10], 4, en_cok); tip, kok = A['tip'], np.clip(A['kok'], 0, 1); nv = len(v)
    no = connected_components(coo_matrix((np.ones(3 * len(f), np.int8), (f.T.ravel(), f[:, [1, 2, 0]].T.ravel())), (nv, nv)), directed=False)[1]; m = no.max() + 1; n = normaller(v, f); bas, kom = komsuluk(nv, f); h = aralik(v, bas, kom)
    # her parçanın ekseni: dipten uca
    ort = lambda a: np.stack([np.bincount(no, a * v[:, k], m) for k in range(3)], 1) / np.maximum(np.bincount(no, a, m), 1e-6)[:, None]; dip = np.exp(-kok * 14.); c0 = ort(dip); e0 = ort(np.exp(-(1 - kok) * 14.)) - c0; L = np.linalg.norm(e0, axis=1) + 1e-6; e0 /= L[:, None]
    ref = np.where(np.abs(e0[:, :1]) < .8, [[1., 0, 0]], [[0, 0, 1.]]); e1 = ref - (ref * e0).sum(1, keepdims=True) * e0; e1 /= np.linalg.norm(e1, axis=1, keepdims=True); e2 = np.cross(e0, e1); d = v - c0[no]; d = d - (d * e0[no]).sum(1, keepdims=True) * e0[no]; R = np.bincount(no, np.linalg.norm(d, axis=1) * dip, m) / np.maximum(np.bincount(no, dip, m), 1e-6)
    Z, ct = _parca(v, n, h, tip, kok, no, np.concatenate([c0, e1, e2, L[:, None], R[:, None]], 1).astype(np.float64)); y = v + n * Z[:, None]
    # çukur ve tümsek
    hm = float(np.median(h)); it = lambda s: int(np.clip(np.ceil(2 * (s / hm) ** 2 / .8), 1, 200)); cuk = ((yay3(v, bas, kom, it(.007), .8) - v) * n).sum(1); ince = np.clip((yay(Z, bas, kom, it(.004), .8) - Z) / .0007, -1, 1)
    oy = 1 - (1 - .75 * SS(.05, .8, ince)) * (1 - .85 * SS(.0006, .0035, cuk)); tum = np.maximum(SS(.0014, .0050, -cuk), .30 * SS(.45, 1., -ince)); q = v.astype(np.float64); g1 = gur_v(q, 9.); g2 = gur_v(q, 38., 3.); g3 = gur_v(q, 130., 5.); C = np.zeros((nv, 3)); F = np.full(nv, .5); pay = np.random.default_rng(tohum).random(m)[no]; kir = np.array(PAL['kir'])
    for k in range(10, 16):
        a = np.flatnonzero(tip == k)
        if len(a) == 0: continue
        r0, r1, r2, p0, p1 = PARCA[f'b{k}']; r0, r1, r2 = map(np.array, (r0, r1, r2)); s = kok[a]; G1, G2, G3, O, T = g1[a], g2[a], g3[a], oy[a], tum[a]
        if k == 15: u = v[a] - ort(np.ones(nv))[no[a]]; C[a] = goz_boya(u / np.linalg.norm(u, axis=1, keepdims=True), np.sign(v[a, :1]), G2); F[a] = p0; continue
        o = {10: .42, 11: .5, 12: .22, 13: .40, 14: .5}[k]; sg = np.clip(s + .10 * G1 + .05 * G2, 0, 1); c = karis(karis(r0, r1, SS(0, o, sg)), r2, SS(o, min(o + .45, 1.), sg)); c = c * np.exp(.22 * G1 + .16 * G2 + .12 * G3 + .18 * (pay[a] - .5))[:, None]; p = p0 + (p1 - p0) * SS(0, .8, s) + .05 * G2 + .04 * G3
        if k == 10:  # leke, aşınmış halka sırtı, dipte deri kiri, çatlak
            c = karis(c, c * [.52, .42, .36], .55 * SS(.1, .5, G2 + .4 * G3)); c = karis(c, np.array([.22, .165, .115]), .55 * T * SS(-.2, .4, G2) * SS(1., .45, s)); c = karis(c, np.array([.030, .0095, .0070]), .85 * SS(.075, .0, s + .02 * G1)); c = karis(c, kir, .75 * ct[a])
        elif k == 11: c = karis(c, np.array([.075, .046, .032]), .65 * T * SS(-.25, .35, G2 + .5 * G1)); c = karis(c, np.array([.048, .0072, .0055]), .80 * SS(.30, .02, s + .08 * G1)); p = p - .08 * T
        elif k == 12: c = karis(c, np.array([.060, .018, .010]), .75 * SS(.16, .0, s + .03 * G2)); c = karis(c, np.array([.10, .045, .02]), .55 * ct[a])
        elif k == 13: c = karis(c, np.array([.17, .115, .075]), .45 * T * SS(-.1, .4, G2) + .25 * SS(.90, 1., s) * SS(-.1, .3, G3)); c = karis(c, np.array([.020, .0095, .0080]), .7 * SS(.12, .0, s + .03 * G1))
        C[a] = karis(c, kir, .80 * O); F[a] = p + .22 * O
    if gunluk: gunluk(f'{time.time() - t0:6.1f} sn  parça {nv} köşe, {m} parça')
    return dict(v=y.astype(np.float32), f=f, renk=np.clip(C, .001, .9).astype(np.float32), puruz=np.clip(F, .05, .95).astype(np.float32), oyuk=oy.astype(np.float32), tip=tip, kok=kok)
def _gurv3(a, b, c): return gurv(np.stack([a, b, c], 1).astype(np.float64))
