"""Pul: pürüzsüz yontuyu ejderha derisine çevirir.
  pulla(v, f, akis, boyut, tip, tohum) -> dict(v, renk, puruz, oyuk, kimlik)
Her pul ayrı bir nesnedir: merkezi, yönü, boyu, komşularına göre çokgen kenarı, eğimi, omurgası, çentiği, rengi vardır.
Yol: örnek noktalar -> akışa hizalı şaşırtmalı kafes (konum alanı) -> merkezler, gevşetme -> hücre düzlemleri -> aralara dolgu taneleri -> yüzeyde en üstteki pul -> kabartma -> oyuk, aşınma, renk.
Eksenler oyununki (ileri -Z, sağ +X, yukarı +Y), metre."""
import os, json, time, tempfile
os.environ.setdefault('NUMBA_CACHE_DIR', os.path.join(tempfile.gettempdir(), 'kk_numba'))
import numpy as np, numba as nb
from scipy.spatial import cKDTree

KOK = os.path.dirname(os.path.abspath(__file__))
IP = 3  # iş parçacığı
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
def SS(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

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
        s = (o[0] >= 0) + (o[1] >= 0) + (o[2] >= 0); a, b, c = int(f[i, 0]), int(f[i, 1]), int(f[i, 2])
        if s == 0: g[m] = (a, b, c); m += 1
        elif s == 3: g[m] = (a, o[0], o[2]); g[m + 1] = (o[0], b, o[1]); g[m + 2] = (o[2], o[1], c); g[m + 3] = (o[0], o[1], o[2]); m += 4
        else:
            k = 0
            while not ((s == 1 and o[k] >= 0) or (s == 2 and o[k] < 0)): k += 1
            x, y, z = int(f[i, k]), int(f[i, (k + 1) % 3]), int(f[i, (k + 2) % 3])
            if s == 1: w = o[k]; g[m] = (x, w, z); g[m + 1] = (w, y, z); m += 2
            else: w1 = o[(k + 1) % 3]; w2 = o[(k + 2) % 3]; g[m] = (x, y, w1); g[m + 1] = (x, w1, w2); g[m + 2] = (w2, w1, z); m += 3
    return g[:m].copy(), np.array(ua), np.array(ub)
def sikla(v, f, alan, hedef, tur=5, en_cok=4_600_000):
    """Ağı istenen kenar boyuna kadar uyarlamalı sıklaştırır. alan: {ad: (N,..) dizi} birlikte taşınır; hedef(v, alan) -> köşe başına kenar boyu (m). Döner: v, f, alan"""
    v = np.ascontiguousarray(v, np.float32); f = np.ascontiguousarray(f, np.int32); alan = dict(alan)
    for _ in range(tur):
        g, a, b = _bol(v, f, (1.36 * hedef(v, alan)).astype(np.float32))
        if len(a) == 0 or len(v) + len(a) > en_cok: break
        n = normaller(v, f); m = (v[a] + v[b]) * .5; m = m + .375 * (((v[a] - m) * n[a]).sum(1, keepdims=True) * n[a] + ((v[b] - m) * n[b]).sum(1, keepdims=True) * n[b]); v = np.concatenate([v, m]).astype(np.float32); f = g
        for k, q in alan.items(): alan[k] = np.concatenate([q, np.maximum(q[a], q[b]) if q.dtype.kind in 'iu' else ((q[a] + q[b]) * .5).astype(q.dtype)])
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
@nb.njit(**tek)
def boyama(bas, kom):  # çizgeyi renklere ayır: aynı renktekiler birbirini etkilemez
    n = len(bas) - 1; c = np.full(n, -1, np.int64); m = 0
    for i in range(n):
        b = 0
        for e in range(bas[i], bas[i + 1]):
            if c[kom[e]] >= 0: b |= 1 << c[kom[e]]
        q = 0
        while (b >> q) & 1: q += 1
        c[i] = q; m = max(m, q)
    return c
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
@nb.njit(**hiz)
def konum_yay(Q, N, T, B, R, W, bas, kom, ay, P, rb, rs, tur):
    var = np.ones(len(Q), nb.boolean)
    for _ in range(tur):
        for c in range(len(rb) - 1):
            for a in nb.prange(rb[c], rb[c + 1]): _konum1(rs[a], Q, N, T, B, R, W, bas, kom, ay, P, var)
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
def cift(C, sim):  # ayna eşleriyle tam merkez listesi
    if not sim: return C, np.arange(len(C)), np.zeros(len(C), bool)
    y = np.flatnonzero(C[:, 0] > 1e-6); return np.concatenate([C, ayna(C[y])]), np.concatenate([np.arange(len(C)), y]), np.concatenate([np.zeros(len(C), bool), np.ones(len(y), bool)])
def yerlestir(v, n, akis, L, en, bozuk, iri, sim, tohum, log=None):
    """Merkezleri bulur. L: pul boyu, en: en/boy oranı, bozuk: 0 düzgün kafes .. 1 çakıl gibi düzensiz. Döner: C, N, T, B, R (sıra adımı), W, guc, L"""
    rg = np.random.default_rng(tohum); yer = np.flatnonzero(v[:, 0] >= -1e-5) if sim else np.arange(len(v)); s = yer[ornekle(v[yer], L[yer], .235)]
    Q = v[s].astype(np.float64); N = n[s].astype(np.float64); sp = .235 * L[s].astype(np.float64); R = .75 * L[s].astype(np.float64); W = (en[s] * L[s]).astype(np.float64); bz = bozuk[s].astype(np.float64); bas, kom, ay = cizge(Q, N, sp, sim)
    T = akis[s].astype(np.float64); T -= (T * N).sum(1, keepdims=True) * N; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; T = yon_yay(T, N, bas, kom, ay, 12); B = np.cross(N, T)
    c = boyama(bas, kom); rs = np.argsort(c, kind='stable'); rb = np.concatenate([[0], np.cumsum(np.bincount(c))]); sirt = (np.abs(Q[:, 0]) < 1.1 * sp) & (N[:, 1] > .2); th = np.flatnonzero(sirt); th = th[np.argsort(np.abs(Q[th, 2] + 1.0))]
    if len(th) == 0: th = np.array([int(np.argmax(N[:, 1]))])
    P = konum_ilk(Q, N, T, B, R, W, bas, kom, ay, th); konum_yay(Q, N, T, B, R, W, bas, kom, ay, P, rb, rs, 110)
    q = np.linalg.norm(P - Q, axis=1) / W; al = merkez_sec(Q, T, B, R, W, bas, kom, ay, P, np.argsort(q, kind='stable'), .55) & (q < .45); C = P[al]; ag = cKDTree(Q)
    def baglan(C): return ag.query(C, workers=IP)[1]
    ns = len(C); o = baglan(C); b = bz[o]; C = C + ((.02 + .32 * b) * W[o])[:, None] * (rg.uniform(-1, 1, (ns, 1)) * T[o] + rg.uniform(-1, 1, (ns, 1)) * B[o]); g = np.exp(rg.normal(0, 1, ns) * (.075 + .13 * b))
    for t in range(9):
        if t == 3:  # iri pullar: seyrek serpilir, komşuları küçülür
            o = baglan(C); si = rg.permutation(len(C)); al = np.zeros(len(C), bool); kap = np.zeros(len(C), bool); ag2 = cKDTree(C)
            for i in si:
                if kap[i] or rg.random() > iri[s[o[i]]]: continue
                al[i] = True; kap[ag2.query_ball_point(C[i], 2.35 * W[o[i]])] = True
            kom2 = np.zeros(len(C), bool); i = np.flatnonzero(al)
            if len(i): d, j = ag2.query(C[i], k=min(8, len(C)), workers=IP); kom2[j[(d < 1.25 * W[o[i]][:, None]) & (d > 0)]] = True; g[kom2] *= .91; g[i] = 1.18 + .16 * rg.random(len(i))
        if sim: C[np.abs(C[:, 0]) < .26 * W[baglan(C)], 0] = 0
        # çok yakın çiftleri ayıkla
        F, es, my = cift(C, sim); o = baglan(C); pr = cKDTree(F).query_pairs(float(W.max()) * .55, output_type='ndarray'); a, b_ = pr[:, 0], pr[:, 1]; oa = o[es[a]]; d = F[a] - F[b_]; sx = np.where(my[a], -1., 1.)[:, None] * np.array([1., 0, 0]) + np.array([0, 1., 1.]); du = (d * T[oa] * sx).sum(1) * .866 / R[oa]; dw = (d * B[oa] * sx).sum(1) / W[oa]; yak = (np.sqrt(du ** 2 + dw ** 2) < .56) & ((N[oa] * sx * N[o[es[b_]]] * (np.where(my[b_], -1., 1.)[:, None] * np.array([1., 0, 0]) + np.array([0, 1., 1.]))).sum(1) > .2); sil = np.zeros(len(C), bool)
        for i, j in zip(es[a[yak]], es[b_[yak]]):
            if i == j: C[i, 0] = 0
            elif not (sil[i] or sil[j]): sil[max(i, j)] = True
        C, g = C[~sil], g[~sil]
        F, es, my = cift(C, sim); k = min(7, len(F)); aday = cKDTree(F).query(Q, k=k, workers=IP)[1]; ei, uz = olcu(Q, T, B, R, W, F, g[es], aday.reshape(len(Q), k)); kendi = ~my[ei]; e = ei[kendi]; say = np.bincount(e, minlength=len(C)); top = np.stack([np.bincount(e, Q[kendi, k_], len(C)) for k_ in range(3)], 1); med = np.median(say[say > 0]); orta = C[:, 0] < 1e-6; bek = np.where(orta & sim, med / 2, med)
        ok = say > .30 * bek; m = top / np.maximum(say, 1)[:, None]; o = baglan(C); kz = (.30 + .35 * bz[o])[:, None]; x0 = C[:, 0].copy(); C = np.where(say[:, None] > 0, C + kz * (m - C), C)
        if sim: C[orta, 0] = 0
        o = baglan(C); C = C - ((C - Q[o]) * N[o]).sum(1, keepdims=True) * N[o]
        if sim: C[orta, 0] = 0
        C, g = C[ok], g[ok]
        if t < 7:  # boşlukları doldur
            bos = np.flatnonzero(uz > .80); bos = bos[np.argsort(-uz[bos])]; ek = []
            if len(bos):
                bt = cKDTree(Q[bos]); kap = np.zeros(len(bos), bool); by = bt.query_ball_point(Q[bos], W[bos] * .62)
                for i in range(len(bos)):
                    if not kap[i]: ek.append(bos[i]); kap[by[i]] = True
                C = np.concatenate([C, Q[ek]]); g = np.concatenate([g, np.exp(rg.normal(0, 1, len(ek)) * .10)])
        if log is not None: log.append((len(C), int(sil.sum()), int((~ok).sum()), 0 if t >= 7 else len(ek)))
    F, es, my = cift(C, sim); o = baglan(C)[es]; sx = np.where(my, -1., 1.)[:, None] * np.array([1., 0, 0]) + np.array([0, 1., 1.]); return dict(C=F, N=N[o] * sx, T=T[o] * sx, B=B[o] * sx, R=R[o], W=W[o], guc=g[es], es=es, my=my, bz=bz[o], ornek=s[o], ns=len(Q))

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
        q = np.sqrt((x / a) ** 2 + ((y - cy) / b) ** 2); d = max((q - 1) * min(a, b), 0) + abs(z - zz) * 1.5; w0 = np.exp(-d * 13); aci = np.arctan2(abs(x) / a, (y - cy) / b) / np.pi; w = np.zeros(5); w[0] = w0; tb = 0.; ub = 0.
        for s in range(len(S)):
            ux, uy, uz = S[s, 3] - S[s, 0], S[s, 4] - S[s, 1], S[s, 5] - S[s, 2]; L2 = ux * ux + uy * uy + uz * uz; t = kis(((x - S[s, 0]) * ux + (y - S[s, 1]) * uy + (z - S[s, 2]) * uz) / L2, 0., 1.)
            d = np.sqrt((x - S[s, 0] - ux * t) ** 2 + (y - S[s, 1] - uy * t) ** 2 + (z - S[s, 2] - uz * t) ** 2) - (S[s, 6] + (S[s, 7] - S[s, 6]) * t); m = int(S[s, 8]); g = np.exp(-max(d, 0) * 16)
            if m == 1: g *= ss(-6.05, -6.35, z) * 2
            w[m] = max(w[m], g); g = g ** 4; tb += g * (S[s, 9] + (S[s, 10] - S[s, 9]) * t); ub += g
        if w[1] > 0: w[0] *= 1 - min(w[1], 1.)
        top = w.sum() + 1e-9; ny = np.arccos(kis(n[i, 1], -1., 1.)) / np.pi
        for k in range(5): r[i, k] = w[k] / top
        r[i, 5] = .5 * aci + .5 * ny if w[1] < .5 else ny; r[i, 6] = tb / (ub + 1e-12); r[i, 7] = .5 + .5 * n[i, 0] * (1. if x > 0 else -1.)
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
C0, T0, B0, N0, BOY, GEN, UZN, KAL, EGM, YAT, OMU, OMG, KUB, KOS, TAB, KEN, CUK, HAL, CEN, TOH, OMY, CIZ, SNF, CAT, SIV, NS = 0, 3, 6, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33
def bagla(C, er, k=30):  # her merkezin üstüne uzanabilecek öteki pullar
    n = len(C); ag = cKDTree(C); buy = er > np.quantile(er, .80); e1 = float(er[~buy].max()); j1 = ag.query(C, k=min(k, n), workers=IP)[1]; I = [np.repeat(np.arange(n), j1.shape[1])]; J = [j1.ravel()]; b = np.flatnonzero(buy); j2 = cKDTree(C[b]).query(C, k=min(14, len(b)), workers=IP)[1]; I.append(np.repeat(np.arange(n), j2.shape[1])); J.append(b[j2.ravel()]); i = np.concatenate(I); j = np.concatenate(J); d = np.linalg.norm(C[i] - C[j], axis=1); ok = d < er[j] + er[i]
    a = np.unique(i[ok] * n + j[ok]); i, j = a // n, a % n; bas = np.zeros(n + 1, np.int64); np.add.at(bas, i + 1, 1); return np.cumsum(bas), j.astype(np.int32)
@nb.njit(**tek)
def pul_doku(u, w, L, W, t, ro, be, cuk, hal, ciz, cat, h):
    """Tek pulun kendi yüzeyi (m): pütür, ışınsal yivler, büyüme basamakları, çukurcuklar, çatlak. u, w: metre; be: kenara uzaklık"""
    un = 2 * u / L; d = 0.; iri = min(L / .13, 1.4)
    if cuk > 0:
        p = max(gur(u * 13 + t, w * 13, t * .3) + .30, 0.); a1, a2, q = hucre2(u / (.0150 * iri) + t, w / (.0125 * iri) - t, 5); c = max(1 - a1 / (.34 + .22 * ((q >> 5) & 255) / 255.), 0.); d -= cuk * 1.25 * c * (2 - c) * min(p * 1.6, 1.)  # çukurcuk
        d += cuk * 1.15 * fbm(u * 31 + t, w * 31, t, 3); g = gur(u * 85 + t, w * 85, t); d += cuk * .22 * g
    if ciz > 0:  # omurgadan kenara ışınsal yivler
        q = np.arctan2(w, u + .62 * L); g = gur(q * 13 + t, u / L * 1.6, t) + .5 * gur(q * 31 + t, u / L * 3., t + 4); d += ciz * g * ss(0., .35, ro)
    if hal > 0:  # büyüme basamakları: kenara koşut, kırık
        q = be / (.050 * L + .0016) + .8 * gur(u / L * 5 + t, w / L * 5, 3.) + .25 * gur(u / L * 17 + t, w / L * 17, 6.); q -= np.floor(q); d += hal * (ss(0., .22, q) * (1 - q) - .42) * ss(.36 * L, .06 * L, be) * (.25 + .75 * ss(-.35, .25, gur(u / L * 3 + t, w / L * 3, 9.)))
    if cat > 0: q = abs(w - W * (.24 * np.sin(t * 7.) + .09 * gur(un * 2.5 + t, 0., 4.) + .03 * gur(un * 9 + t, 2., 4.))); d -= cat * max(1 - q / (.0028 + h * .6), 0.) * ss(-.45, .6, un)
    return d
@nb.njit(**tek)
def _yuzey1(i, v, n, h, yak, bas, kom, S, D, nd, zem, buk, Z, K, E, U, V, A, O, G):
    x0, y0, z0 = float(v[i, 0]), float(v[i, 1]), float(v[i, 2]); c = yak[i]; f = 1 / (S[c, BOY] * .62); q = buk * S[c, BOY]; ax = abs(x0); sg = 1. if x0 >= 0 else -1.; hi = h[i]
    x = x0 + sg * q * gur(ax * f, y0 * f, z0 * f); y = y0 + q * gur(ax * f + 31.7, y0 * f, z0 * f); z = z0 + q * gur(ax * f, y0 * f + 17.3, z0 * f); bz = -1e9; bj = -1; be = bu = bw = ba = bx = by = bo = br = bq = 0.; enk = -1e9; aj = -1; am = ag = ah = aq = 0.; az = -1e9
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
        ro = g ** (1 / ps); gl = np.sqrt(gx * gx + gy * gy) + 1e-12; gx /= gl; gy /= gl; sm = r * (1 - ro) / max(ro, .08); L = S[j, BOY]
        if sm > -.6 * S[j, CEN] - .002 and sm < 2.2 * S[j, CEN] + .002:  # kenar çentiği
            t = S[j, TOH]; c1 = gur(u / L * 8 + t, w / L * 8, t * .37); c2 = gur(u / L * 21 + t, w / L * 21, t * .7); sm -= S[j, CEN] * (max(c1 - .10, 0) * 2.6 + .30 * c2 * min(L / (62 * hi), 1.) ** 2) * (.35 + .65 * max(gx, 0))
        enk = max(enk, sm)
        if sm < -.6 * hi: continue
        e = max(S[j, KEN], 1.7 * hi); q = ss(.02, .42, gx) if S[j, SNF] == 0 else 0.; et = .45 * e * q; un = 2 * u / L
        q2 = abs(w - S[j, OMY] - .07 * S[j, GEN] * gur(un * 1.3 + S[j, TOH], .5, 1.)); om = max(1 - q2 / S[j, OMG], 0.); om = om ** 1.4 * (1 - .28 * om * om) * 1.38 * ss(-1.35, .45, un) * (1 + .22 * gur(un * 3.5 + S[j, TOH], 2.5, 1.)); zt = S[j, TAB] + S[j, KAL] + S[j, EGM] * u + S[j, YAT] * w + S[j, KUB] * (1 - ro * ro) + S[j, OMU] * om
        if sm <= et:
            if q > .3 and zt > az: az = zt; aj = j; am = sm; ag = gx; ah = gy; aq = q
            if sm <= 0 or q >= 1: continue
        t = min((sm - et) / (e * (1 - q) + 1e-6), 1.)
        if t <= 0: continue
        kn = np.sqrt(t * (2 - t)); zz = zem + (zt - zem) * kn
        if zz > bz: bz = zz; bj = j; be = sm; bu = u; bw = w; ba = gx; bx = gx; by = gy; bo = om; br = ro; bq = q
    if bj < 0: Z[i] = zem + .0011 * gur(ax * 95, y0 * 95, z0 * 95); K[i] = -1; E[i] = max(enk, -.5)
    else:
        j = bj; L = S[j, BOY]; e = max(S[j, KEN], 1.7 * hi); d = pul_doku(bu, bw, L, S[j, GEN], S[j, TOH], br, be, S[j, CUK], S[j, HAL], S[j, CIZ], S[j, CAT], hi)
        Z[i] = bz + d * max(ss(0., 1.3 * e, be), .7 * bq); K[i] = j; E[i] = be; U[i] = 2 * bu / L; V[i] = 2 * bw / S[j, GEN]; A[i] = ba; O[i] = bo
    if aj >= 0 and az > (bz if bj >= 0 else zem) + .30 * S[aj, KAL]:  # dudağın altına çek
        g = aq * (am - .30 * hi)
        for k in range(3): G[i, k] = g * (ag * S[aj, T0 + k] + ah * S[aj, B0 + k])
        A[i] = -1.
    elif bq > 0 and be < 2.6 * e:  # dudağa çek
        j = bj; o = min(.22 * S[j, KAL], .5 * hi); et = .45 * e * bq; g = bq * (be + o) * (1 - ss(et + .75 * hi, 2.6 * e, be))
        for k in range(3): G[i, k] = g * (bx * S[j, T0 + k] + by * S[j, B0 + k])
@nb.njit(**hiz)
def yuzey(v, n, h, yak, bas, kom, S, D, nd, zem, buk):
    """Her köşede en üstteki pul. Döner: z (m), kimlik, kenara uzaklık (m), u, w (-1..1), kenarın arkaya bakışı, omurga payı, kayma (3).
    Arka kenar bir basamaktır: üstteki köşeler dudağa, alttakiler dudağın altına çekilir; yan kenarlar yumuşak oluktur."""
    m = len(v); Z = np.empty(m, np.float32); K = np.empty(m, np.int32); E = np.empty(m, np.float32); U = np.zeros(m, np.float32); V = np.zeros(m, np.float32); A = np.zeros(m, np.float32); O = np.zeros(m, np.float32); G = np.zeros((m, 3), np.float32)
    for i in nb.prange(m): _yuzey1(i, v, n, h, yak, bas, kom, S, D, nd, zem, buk, Z, K, E, U, V, A, O, G)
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
AYAR = dict(  # boya oran (çukur, halka, cizik, centik metre); sıra: levha, baklava, cakil
    kal=(.056, .050, .095), egim=(.125, .120, .035), yatik=(.070, .075, .070), omurga=(.125, .062, .000), omur_en=(.42, .30, .40), kubbe=(.010, .020, .105), kose=(9.0, 6.5, 4.2), kenar=(.036, .042, .170), sivri=(.17, .20, .00),
    cukur=(.0017, .0008, .0004), halka=(.0016, .0008, .0000), centik=(.0120, .0060, .0010), cizik=(.0018, .0009, .0), bosluk=(.030, .024, .055), bindirme=(.12, .24, .00), zemin=-.0055, bukum=.040)
def bicim(Y, bl, L, ger, rg, simet):
    """Merkezlere biçim değerleri verir. bl: bölge ağırlıkları, ger: derinin gerginliği 0-1 (pullar aralanır). Döner: S tablosu, bindirme, boşluk, tür payları"""
    n = len(L); es = Y['es'] if simet else np.arange(n); m = int(es.max()) + 1; r = lambda s=1., o=0.: (rg.normal(0, 1, m) * s + o)[es]; q = lambda: rg.random(m)[es]; g = Y['guc']; L = L * np.clip(g, .8, 1.3); pl = SS(.135, .185, L) * (1 - bl[:, 1]); pb = 1 - SS(.045, .085, L); fl = np.maximum(1 - pl - pb, 0); P = np.stack([pl, fl, pb], 1); P /= P.sum(1, keepdims=True); k = lambda ad: P @ np.array(AYAR[ad]); S = np.zeros((n, NS)); S[:, C0:C0 + 3] = Y['C']; S[:, N0:N0 + 3] = Y['N']
    a = r(.075) * np.where(Y['my'], -1, 1); c, s = np.cos(a)[:, None], np.sin(a)[:, None]; S[:, T0:T0 + 3], S[:, B0:B0 + 3] = c * Y['T'] + s * Y['B'], c * Y['B'] - s * Y['T']  # her pul biraz dönük
    sirt = 1 - bl[:, 5]; kuy = SS(2.6, 5., Y['C'][:, 2]) * bl[:, 0]; dik = SS(.45, .80, sirt); iri = SS(1.10, 1.24, g); boyun = SS(-2.2, -3.4, Y['C'][:, 2]) * (1 - bl[:, 1]); S[:, BOY] = L; S[:, GEN] = Y['W'] * np.clip(g, .85, 1.25)
    S[:, KAL] = L * k('kal') * np.exp(r(.16)) * (1 + .18 * iri); S[:, EGM] = k('egim') * (1 + r(.28)) * (1 + .25 * dik); S[:, YAT] = k('yatik') * r(.8); S[:, OMU] = L * (k('omurga') * (.30 + .80 * dik + .55 * iri) + (.055 * kuy + .035 * boyun) * dik) * np.exp(r(.25)); S[:, OMG] = S[:, GEN] * k('omur_en') * np.exp(r(.12)); S[:, KUB] = L * k('kubbe') * np.exp(r(.3)); S[:, KOS] = np.clip(k('kose') * np.exp(r(.20)), 3, 14); S[:, TAB] = L * (r(.010) + .012 * iri); S[:, KEN] = L * k('kenar') + .0008; S[:, SIV] = np.clip(k('sivri') * (.45 + .75 * dik + .35 * iri + .4 * kuy) * (1 + r(.3)), 0, .34)
    S[:, CUK] = k('cukur') * np.exp(r(.4)); S[:, HAL] = k('halka') * np.exp(r(.4)); S[:, CEN] = k('centik') * np.where(q() < .28, 1.8, .55); S[:, TOH] = q() * 900; S[:, OMY] = S[:, GEN] * r(.045); S[:, CIZ] = k('cizik') * np.exp(r(.3)); S[:, SNF] = 0; S[:, CAT] = np.where((q() < .16 * pl + .05 * fl) & (L > .09), .0032, 0)
    return S, k('bindirme') * np.exp(r(.25)) * (1 - .9 * ger), L * k('bosluk') * np.exp(r(.30)) + L * .16 * ger, P
def dolgu(v, n, akis, E, K, yer, sim, rg, simet, enb=.022, enk=.0052):
    """Pulların arasındaki geniş boşluklara küçük, yassı, köşeli taneler döşer; dar aralar çıplak deri kalır."""
    c = yer[(E[yer] < -enk) & (K[yer] < 0)]; r = np.minimum(-E[c] * 1.02, enb).astype(np.float64)
    if len(c) == 0: return None
    kes = .55 + .45 * _gurv(np.abs(v[c].astype(np.float64)) * 23. + 40.) + .3 * rg.random(len(c)); r = np.maximum(r * np.clip(kes + .25, .55, 1.), enk * .8); a = daire_dolgu(v[c].astype(np.float64), r, np.argsort(-r * (.7 + .3 * rg.random(len(r))), kind='stable'), .90); c, r = c[a], r[a]; F, es, my = cift(v[c].astype(np.float64), sim); r = r[es]; m = len(F); sx = np.where(my, -1., 1.)[:, None] * np.array([1., 0, 0]) + np.array([0, 1., 1.]); f = rg.random(len(c))[es] * 6.283; N = n[c][es] * sx; T = akis[c][es] * sx; T = T - (T * N).sum(1, keepdims=True) * N; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; B = np.cross(N, T) * np.where(my, -1., 1.)[:, None]; T, B = np.cos(f)[:, None] * T + np.sin(f)[:, None] * B, np.cos(f)[:, None] * B - np.sin(f)[:, None] * T; q = lambda: rg.random(len(c))[es]
    S = np.zeros((m, NS)); S[:, C0:C0 + 3] = F; S[:, T0:T0 + 3] = T; S[:, B0:B0 + 3] = B; S[:, N0:N0 + 3] = N; S[:, BOY] = 2.2 * r; S[:, GEN] = 2 * r; S[:, KAL] = r * (.16 + .30 * q()); S[:, EGM] = .16 * q(); S[:, YAT] = .30 * (q() - .5); S[:, OMG] = r; S[:, KUB] = r * (.10 + .20 * q()); S[:, KOS] = 3.2 + 2 * q(); S[:, KEN] = r * .60; S[:, TOH] = q() * 900; S[:, SNF] = 1; S[:, CUK] = .0003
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
def _karin1(i, p, h, ev, w, ad, kal, no0, Z, K, E, U, V, G, O):
    x, y, z = float(p[i, 0]), float(p[i, 1]), float(p[i, 2]); W = w[i]; a = ad[i]; aw = abs(W); sr = .60 + .035 * gur(z * 2.3, .5, 7.) + .012 * gur(z * 9., 1.5, 7.); yan = aw > sr; f = ev[i] + .30 * W * W + .040 * gur(x * 3.1, y * 3.1, z * 3.1) + .016 * gur(x * 11, y * 11, z * 11)
    if yan: f += .5
    no = int(np.floor(f)); u = f - no; kim = 4 * no + (0 if not yan else (1 if W > 0 else 2)); t = kim * 1.618; T = kal * a * (.88 + .24 * rnd(kim, 3, 1)) * (.86 if yan else 1.); bk = (1 - u) * a; bk -= .012 * max(gur(x * 12 + t, z * 5, t) - .20, 0.) * (a / .3) * 1.8 + .0020 * gur(x * 38 + t, 0., t); gn = a / .30 * .9 + .05; yk = (aw - sr if yan else sr - aw) * gn  # şerit kenarına uzaklık (m)
    e = max(.028 * a, 1.7 * h[i]); et = .45 * e; ka = 1. if bk > et else 0.; q = min(max(yk, 0.) / (1.5 * e), 1.); ky = np.sqrt(q * (2 - q)); uy = u if not yan else u
    zt = T * (.22 + .86 * uy) + .16 * T * (1 - min(yk / (.22 * a), 1.)) * (0. if yan else .6) + .26 * T * max(1 - aw / .10, 0.) * ss(.0, .8, u) * (0. if yan else 1.); d = .0018 * fbm(x * 15 + t, y * 15, z * 8, 3) + .0007 * gur(x * 60 + t, y * 60, z * 7); r = bk / (.060 * a) + .7 * gur(x * 4 + t, z * 4, t); r -= np.floor(r); d += .0015 * (ss(0., .22, r) * (1 - r) - .4) * ss(.40 * a, .03 * a, bk) * (.3 + .7 * ss(-.3, .3, gur(x * 3 + t, z * 3, 5.))); c1, c2, _ = hucre2(x * 38 + t, z * 38, 3); d -= .0012 * max(1 - c1 / .30, 0.) * max(gur(x * 6 + t, z * 6, 2.) + .1, 0.) * 2
    if ka == 0.: Z[i] = T * .20; K[i] = no0 + kim + 4; E[i] = max(bk, 0.); U[i] = -1.; G[i] = bk - .30 * h[i]; O[i] = -1.  # dudağın altı
    else:
        Z[i] = (zt + d) * ky - .004 * (1 - ky); K[i] = no0 + kim; E[i] = min(bk, 1.4 * max(yk, 0.) + .004); U[i] = 2 * u - 1; O[i] = ss(.55, 0., aw / .10) if not yan else 0.; o = min(.2 * T, .5 * h[i]); G[i] = (bk + o) * (1 - ss(et + .75 * h[i], 2.6 * e, bk))
    V[i] = yk
@nb.njit(**hiz)
def karin_yuzey(p, h, ev, w, ad, kal, no0):  # geniş, kalın, üst üste binen karın levhaları: ortada geniş şerit, yanlarda yarım adım kaymış dar şeritler
    m = len(p); Z = np.empty(m, np.float32); K = np.empty(m, np.int32); E = np.empty(m, np.float32); U = np.empty(m, np.float32); V = np.empty(m, np.float32); G = np.zeros(m, np.float32); O = np.zeros(m, np.float32)
    for i in nb.prange(m): _karin1(i, p, h, ev, w, ad, kal, no0, Z, K, E, U, V, G, O)
    return Z, K, E, U, V, G, O

# ------------------------------------------------------------------ renk
PAL = dict(  # doğrusal yansıtma renkleri: ışıkta görünen ton bundan parlaktır
    sirt=(.0125, .0078, .0077), koyu=(.030, .0058, .0055), kizil=(.056, .0062, .0052), kan=(.090, .0076, .0056), pas=(.115, .0210, .0088), karin=(.205, .088, .032), karin2=(.075, .0225, .0105), uc=(.0145, .0088, .0083), boynuz=(.36, .215, .120), kir=(.0060, .0042, .0038), deri=(.115, .0150, .0085), toz=(.190, .132, .092), kurum=(.0055, .0050, .0048), agiz=(.090, .0180, .0165))
@nb.njit(inline='always', fastmath=True)
def kr(c, r, t):
    for k in range(3): c[k] += (r[k] - c[k]) * t
@nb.njit(**hiz)
def boya(v, n, h, Z, K, E, U, V, A, O, oy, ince, dis, S, SR, SA, kn0, KR, L, deri, kurum, islak, soluk, P):
    """Köşe renkleri. oy: oyuk 0-1, ince/dis: küçük ölçekte çukur/tümsek 0-1, SR: pul rengi, SA: pul aşınması, KR: karın levhası rengi. P: palet satırları"""
    m = len(v); R = np.empty((m, 3), np.float32); F = np.empty(m, np.float32); boy, kir, toz, krm, agz = P[0], P[1], P[2], P[3], P[4]
    for i in nb.prange(m):
        x, y, z = float(v[i, 0]), float(v[i, 1]), float(v[i, 2]); c = np.empty(3); j = K[i]; q1 = gur(x * 26, y * 26, z * 26); q2 = fbm(x * 75 + 3, y * 75, z * 75, 2); q3 = gur(x * 5.2, y * 5.2, z * 5.2); karin = j >= kn0; dolgu = (not karin) and j >= 0 and S[j, SNF] == 1
        if j < 0 or dolgu:
            for k in range(3): c[k] = deri[i, k]
            if dolgu: a = .75 + .5 * rnd(j, 7, 1); c[0] *= a; c[1] *= a; c[2] *= a
            as_ = .35; Lp = .03; pr = .62
        elif karin:
            for k in range(3): c[k] = KR[j - kn0, k]
            q = min(ss(-.05, -1., U[i]) * .75 + .55 * ss(.030, .0, V[i]) + .35 * max(q3, 0.) + .25 * ss(.15, .6, q1), .92); e = P[5]; kr(c, e, q); as_ = .60; Lp = .24; pr = .56
        else:
            for k in range(3): c[k] = SR[j, k]
            as_ = SA[j]; Lp = S[j, BOY]; pr = .53 + .12 * (rnd(j, 5, 2) - .5)
        t = (.70 + .34 * ss(-1.1, .25, U[i])) * (1 + .13 * q3) * (1 + .20 * q2 + .10 * q1)
        for k in range(3): c[k] *= t
        if j >= 0:
            lk = max(c[0], .04); e = np.empty(3)
            for k in range(3): e[k] = .52 * c[k] + .48 * boy[k] * (.25 + 1.6 * min(lk, .3))
            q = as_ * (.55 * ss(.35, .95, dis[i]) * ss(-.25, .45, q1 + .6 * q3) + .75 * ss(.55, 1., O[i]) * ss(-.6, .5, U[i]) * ss(-.30, .40, q1 + q2)); q = min(q, 1.); kr(c, e, .70 * q); pr -= .08 * q  # aşınmış sırtlar
            if not dolgu:
                q = ss(.060 * Lp + .0015, .010 * Lp, E[i]) * ss(-.10, .5, A[i]) * (.30 + .70 * ss(-.45, .35, q1 + .5 * q2)) * (.45 + .75 * as_)
                for k in range(3): e[k] = .30 * c[k] + .70 * boy[k] * (.30 + 1.9 * min(lk, .3))
                kr(c, e, min(.72 * q, .9)); pr -= .06 * q  # boynuzsu solgun arka kenar
        q = ss(.05, .55, ince[i]); kr(c, kir, .50 * q); pr += .12 * q
        q = ss(.10, .62, oy[i]); e = np.empty(3)
        for k in range(3): e[k] = .16 * c[k] + .35 * kir[k]
        kr(c, e, .75 * q); q = ss(.45, .95, oy[i]); kr(c, kir, .85 * q); pr += .28 * q  # aralarda kir
        q = max(n[i, 1], 0.) * ss(.02, .22, oy[i]) * ss(.65, .30, oy[i]) * (.35 + .65 * ss(-.2, .5, q3 + .5 * q1)); kr(c, toz, .16 * q); pr += .15 * q  # üstte toz
        if islak[i] > 0: e = np.empty(3); e[0], e[1], e[2] = agz[0] * (1 + .3 * q1), agz[1], agz[2]; kr(c, e, islak[i]); pr += (.30 - pr) * islak[i]
        if soluk[i] > 0: e = np.array([.34, .125, .085]); kr(c, e, .60 * soluk[i] * (.7 + .3 * q1)); pr += (.40 - pr) * .7 * soluk[i]
        q = kurum[i]
        if q > 0: q = min(q * (1 + .55 * q1 + .5 * q3), 1.); q = max(q, 0.) * (.80 + .20 * oy[i]); kr(c, krm, .93 * q); pr += (.80 - pr) * .8 * q
        for k in range(3): R[i, k] = kis(c[k], .002, .85)
        F[i] = kis(pr, .18, .96)
    return R, F
def karis(a, b, t): t = np.asarray(t)[..., None]; return a + (b - a) * t
def gur_v(p, f, t=0.):  # numpy dizilerinde gürültü
    return _gurv(np.asarray(p, np.float64) * f + t)
@nb.njit(**hiz)
def _gurv(p):
    r = np.empty(len(p))
    for i in nb.prange(len(p)): r[i] = gur(p[i, 0], p[i, 1], p[i, 2])
    return r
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
def kivrim(v, n, L, sp=.028):
    """Yüzeyin birkaç santimlik kıvrımı (1/m): artı çukur, eksi tümsek. Döner: her köşe için değer"""
    s = seyrelt(v.astype(np.float64), np.full(len(v), sp), np.zeros(len(v), np.int64)); Q = v[s].astype(np.float64); N = n[s].astype(np.float64); ag = cKDTree(Q); d, j = ag.query(Q, k=13, workers=IP); e = Q[j[:, 1:]] - Q[:, None]; ok = (N[j[:, 1:]] * N[:, None]).sum(2) > 0; k = 2 * (e * N[:, None]).sum(2) / np.maximum((e * e).sum(2), 1e-9) * ok; k = k.sum(1) / np.maximum(ok.sum(1), 1)
    for _ in range(3): k = (k + (k[j[:, 1:]] * ok).sum(1)) / (1 + ok.sum(1))
    return k[ag.query(v, workers=IP)[1]]
def pulla(v, f, akis, boyut, tip, tohum=1, simetri=1, karin='yap', iskelet=None, guc=1., gunluk=None):
    """v (N,3), f (M,3), akis (N,3), boyut (N), tip (N) -> dict(v, renk (doğrusal), puruz, oyuk 0-1, kimlik).
    simetri: 0 yok, 1 yerleşim aynalı (çentik, eğim ve renk oynamaları serbest), 2 tam ayna. karin: 'yap' levha yap, 'var' yontuda hazır basamak var."""
    nb.set_num_threads(IP); t0 = time.time(); say = lambda *a: gunluk and gunluk(f'{time.time() - t0:6.1f} sn ', *a); v = np.ascontiguousarray(v, np.float32); f = np.ascontiguousarray(f, np.int32); tip = np.asarray(tip).astype(np.int32); nv = len(v); rg = np.random.default_rng(tohum); tam = simetri == 2
    if (np.cross(v[f[:, 0]].astype(np.float64), v[f[:, 1]]) * v[f[:, 2]]).sum() < 0: f = f[:, ::-1].copy()  # yüzler dışa baksın
    n = normaller(v, f); bas, kom = komsuluk(nv, f); h = aralik(v, bas, kom); hm = float(np.median(h)); I = iskelet_yukle(iskelet); akis = np.ascontiguousarray(akis, np.float32); q = v.copy(); q[:, 0] = np.abs(q[:, 0]); say(f'ağ {nv} köşe, aralık {hm * 1000:.1f} mm')
    kv = kivrim(v, n, boyut); L0 = np.ascontiguousarray(boyut, np.float32); L = L0 * (1 + .20 * gur_v(q, 1.5) + .11 * gur_v(q, 3.9, 9.)) * (1 - .45 * SS(3.5, 11., kv)); L = np.minimum(L, np.maximum(.95 / np.maximum(-kv, 1e-3), .030)); L = np.clip(L, .016, .30).astype(np.float32); bz = .12 + .88 * (1 - SS(.045, .085, L)) + .14 * SS(.10, .13, L) * SS(.17, .14, L); it = lambda s, k=.8: int(np.clip(np.ceil(2 * (s / hm) ** 2 / k), 1, 400))
    m1 = yay((tip == 1).astype(np.float32), bas, kom, it(.018), .8); m2 = yay((tip == 2).astype(np.float32), bas, kom, it(.006), .8); ku = m1 < .75; say('kıvrım, boy')
    # yerleşim yalnız pullu yerde
    sec = np.flatnonzero((m1 < .97) & (m2 < .9)); iri = np.clip(.22 + .55 * SS(.05, .09, L) * SS(.175, .13, L), 0, 1) * (1 - .7 * SS(3., 4.5, v[:, 2])); Y = yerlestir(v[sec], n[sec], akis[sec], L[sec], np.full(len(sec), .80, np.float32), bz[sec], iri[sec], simetri > 0, tohum); kk = sec[cKDTree(v[sec]).query(Y['C'], workers=IP)[1]]; tut = (m1[kk] < .50) & (m2[kk] < .30); bl = bolge(Y['C'], Y['N'], I['S'], I['K']); say(f'yerleşim {len(kk)} pul')
    c = np.abs(Y['C'] * [1, 0, 0]) + Y['C'] * [0, 1, 1]; ger = SS(.05, .55, gur_v(c, 1.35, 21.) + .5 * gur_v(c, 3.3, 2.)) * SS(.40, .62, bl[:, 5]) * bl[:, 0] * .8 + .35 * SS(2., 8., kv[kk]); ger = np.clip(ger, 0, 1)
    S, ort, bos, P = bicim(Y, bl, L[kk], ger, rg, tam); D, nd, er = hucreler(Y['C'], S[:, N0:N0 + 3].copy(), S[:, T0:T0 + 3].copy(), S[:, B0:B0 + 3].copy(), Y['R'], Y['W'], Y['guc'], cKDTree(Y['C']).query(Y['C'], k=min(18, len(kk)), workers=IP)[1], ort, bos, 1.05); S[:, UZN] = er / (1 - S[:, SIV]) * 1.02 + .004; S, D, nd, bl, P = S[tut], D[tut], nd[tut], bl[tut], P[tut]; es0 = Y['es'][tut]
    def olc(S, D, nd): b2, k2 = bagla(S[:, :3], S[:, UZN]); return yuzey(v, n, h, cKDTree(S[:, :3]).query(v, workers=IP)[1], b2, k2, S, D, nd, AYAR['zemin'], AYAR['bukum'])
    Z, K, E = olc(S, D, nd)[:3]; yer = np.flatnonzero(ku & (m2 < .5) & ((v[:, 0] >= -1e-5) | (simetri == 0))); say(f'ilk yüzey, boş %{100 * (K[ku] < 0).mean():.1f}'); dl = dolgu(v, n, akis, E, K, yer, simetri > 0, rg, tam); ns = len(S)
    if dl is not None: S = np.concatenate([S, dl[0]]); S[ns:, UZN] = dl[3]; D = np.concatenate([D, dl[1]]); nd = np.concatenate([nd, dl[2]])
    Z, K, E, U, V, A, O, G = olc(S, D, nd); say(f'dolgu {len(S) - ns}, yüzey, boş %{100 * (K[ku] < 0).mean():.1f}'); kn0 = len(S); KR = np.zeros((1, 3))
    kb = karin_alani(v, n, akis, np.where(m1 > .04, 1, 0)) if karin == 'yap' else None
    if kb is not None:
        k, ev, w, ad = kb; zk, kk_, ek, uk, vk, gk, okk = karin_yuzey(v[k], h[k], ev, w, ad, .070, kn0); ic = SS(.10, .60, m1[k]); zk = zk * ic - .004 * (1 - ic); a = zk > np.where(K[k] < 0, -1., Z[k]); b = k[a]; Z[b] = zk[a]; K[b] = kk_[a]; E[b] = ek[a]; U[b] = uk[a]; V[b] = vk[a]; A[b] = np.where(okk[a] < 0, -1, 1); O[b] = np.maximum(okk[a], 0); G[b] = gk[a][:, None] * akis[b]; K[b] = np.maximum(K[b], kn0); nk = int(K.max()) - kn0 + 1; r = rg.random((nk, 3)); c = np.array(PAL['karin'])[None] * (.78 + .44 * r[:, :1]); KR = karis(c, np.array(PAL['karin2']), .15 + .50 * r[:, 1] ** 2 + .15 * (np.arange(nk) % 4 > 0)); say(f'karın {len(np.unique(K[K >= kn0]))} levha')
    Z = Z * guc * (1 - m2); G = G * (guc * (1 - m2))[:, None]; y = v + n * Z[:, None] + G; dr = np.clip(.055 * L, .0025, .0090); dr = np.where(m1 > .5, .010, dr); ek = yay(Z, bas, kom, it(.0035), .8); ei = yay(ek, bas, kom, it(.0055), .8); eo = yay(ei, bas, kom, it(.0085), .8); eb = yay(eo, bas, kom, it(.021), .8); ince = np.clip((ek - Z) / (.16 * dr), 0, 1); dis = np.clip((Z - ei) / (.20 * dr), 0, 1) * np.clip((Z - eb) / (.30 * dr), 0, 1); oy = 1 - np.exp(-np.maximum(np.maximum((eo - Z) / (.62 * dr) - .22, (eb - Z) / (1.5 * dr) - .30), 0) * 1.5); oy = np.maximum(oy, .60 * (K < 0)); oy = np.maximum(oy, .85 * (A < -.5)); oy = yay(oy.astype(np.float32), bas, kom, 1, .5); say('oyuk')
    # renk
    m = int(es0.max()) + 1; r = lambda s: rg.normal(0, s, m)[es0] if tam else rg.normal(0, s, ns); SR = taban_renk(S[:ns, :3], bl, r(.040), r(.10)); t = rg.random(m)[es0] if tam else rg.random(ns); SR = np.where((t < .030)[:, None], SR * np.array([.45, .62, .75]), SR); SR = np.where((t > .975)[:, None], karis(SR, np.array(PAL['pas']), .35), SR); hu = r(1.); SR = SR * np.stack([1 + 0 * hu, 1 + .14 * hu, 1 + .07 * hu], 1); SR = np.concatenate([np.clip(SR, .003, .8), np.zeros((len(S) - ns, 3))]); SA = np.concatenate([np.clip(.55 + r(.22) + .15 * P[:, 0], .1, 1.2), np.full(len(S) - ns, .3)])
    bv = bolge(v, n, I['S'], I['K']); say('bölge'); d = taban_renk(v.astype(np.float64), bv); d = karis(d, np.array(PAL['deri']), .42) * .62
    u0 = I['U']['burun']; a2 = np.flatnonzero(tip == 2); ku_ = .85 * SS(.42, .06, np.linalg.norm((q - u0) * [1, 1.2, .8], axis=1))
    if len(a2): ku_ = np.maximum(ku_, .75 * SS(.11, .01, cKDTree(v[a2[::max(1, len(a2) // 40000)]]).query(v, distance_upper_bound=.2, workers=IP)[0]))
    R, F = boya(q if tam else v, n, h, Z, K, E, U, V, A, O, oy, ince.astype(np.float32), dis.astype(np.float32), S, SR, SA, kn0, KR, L, d.astype(np.float32), ku_.astype(np.float32), m2, np.zeros(nv, np.float32), np.array([PAL[k] for k in ('boynuz', 'kir', 'toz', 'kurum', 'agiz', 'karin2')])); say('renk')
    return dict(v=y.astype(np.float32), renk=R, puruz=F, oyuk=oy.astype(np.float32), kimlik=K, z=Z)
