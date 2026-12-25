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
def yerlestir(v, n, akis, L, en, bozuk, sim, tohum, log=None):
    """Merkezleri bulur. L: pul boyu, en: en/boy oranı, bozuk: 0 düzgün kafes .. 1 çakıl gibi düzensiz. Döner: C, N, T, B, R (sıra adımı), W, guc, L"""
    rg = np.random.default_rng(tohum); yer = np.flatnonzero(v[:, 0] >= -1e-5) if sim else np.arange(len(v)); s = yer[ornekle(v[yer], L[yer], .235)]
    Q = v[s].astype(np.float64); N = n[s].astype(np.float64); sp = .235 * L[s].astype(np.float64); R = .75 * L[s].astype(np.float64); W = (en[s] * L[s]).astype(np.float64); bz = bozuk[s].astype(np.float64); bas, kom, ay = cizge(Q, N, sp, sim)
    T = akis[s].astype(np.float64); T -= (T * N).sum(1, keepdims=True) * N; T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12; T = yon_yay(T, N, bas, kom, ay, 12); B = np.cross(N, T)
    c = boyama(bas, kom); rs = np.argsort(c, kind='stable'); rb = np.concatenate([[0], np.cumsum(np.bincount(c))]); sirt = (np.abs(Q[:, 0]) < 1.1 * sp) & (N[:, 1] > .2); th = np.flatnonzero(sirt); th = th[np.argsort(np.abs(Q[th, 2] + 1.0))]
    if len(th) == 0: th = np.array([int(np.argmax(N[:, 1]))])
    P = konum_ilk(Q, N, T, B, R, W, bas, kom, ay, th); konum_yay(Q, N, T, B, R, W, bas, kom, ay, P, rb, rs, 110)
    q = np.linalg.norm(P - Q, axis=1) / W; al = merkez_sec(Q, T, B, R, W, bas, kom, ay, P, np.argsort(q, kind='stable'), .55) & (q < .45); C = P[al]; ag = cKDTree(Q)
    def baglan(C): return ag.query(C, workers=IP)[1]
    ns = len(C); o = baglan(C); b = bz[o]; C = C + (b * W[o] * .30)[:, None] * (rg.uniform(-1, 1, (ns, 1)) * T[o] + rg.uniform(-1, 1, (ns, 1)) * B[o]); g = np.exp(rg.normal(0, 1, ns) * (.05 + .17 * b))
    for t in range(9):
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
    F, es, my = cift(C, sim); o = baglan(C)[es]; sx = np.where(my, -1., 1.)[:, None] * np.array([1., 0, 0]) + np.array([0, 1., 1.]); return dict(C=F, N=N[o] * sx, T=T[o] * sx, B=np.cross(N[o] * sx, T[o] * sx), R=R[o], W=W[o], guc=g[es], es=es, my=my, bz=bz[o], ornek=s[o], ns=len(Q))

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
def hucreler(C, N, T, B, R, W, g, aday, ort, bos):
    """Her merkezin komşu düzlemleri (yerel u: akış, w: yan). ort: arka/ön bindirme payı, bos: aradaki boşluk (m). Döner: düzlemler (nx, ny, 1/d), sayı, erim"""
    n, k = aday.shape; D = np.zeros((n, 8, 3), np.float32); nd = np.zeros(n, np.int64); er = np.zeros(n)
    for i in nb.prange(n):
        s = 1.05; px = np.array([-R[i] * 1.33 * s, R[i] * 1.33 * s, R[i] * 1.33 * s, -R[i] * 1.33 * s] + [0.] * 28); py = np.array([-W[i] * s, -W[i] * s, W[i] * s, W[i] * s] + [0.] * 28); pe = np.full(32, -1); m = 4; qx = np.empty(32); qy = np.empty(32); qe = np.empty(32, np.int64)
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
C0, T0, B0, N0, BOY, GEN, UZN, KAL, EGM, YAT, OMU, OMG, KUB, KOS, TAB, KEN, CUK, HAL, CEN, TOH, OMY, CIZ, SNF, CAT, PSU = 0, 3, 6, 9, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32
def bagla(C, er, k=30):  # her merkezin üstüne uzanabilecek öteki pullar
    n = len(C); ag = cKDTree(C); buy = er > np.quantile(er, .80); e1 = float(er[~buy].max()); j1 = ag.query(C, k=min(k, n), workers=IP)[1]; I = [np.repeat(np.arange(n), j1.shape[1])]; J = [j1.ravel()]; b = np.flatnonzero(buy); j2 = cKDTree(C[b]).query(C, k=min(14, len(b)), workers=IP)[1]; I.append(np.repeat(np.arange(n), j2.shape[1])); J.append(b[j2.ravel()]); i = np.concatenate(I); j = np.concatenate(J); d = np.linalg.norm(C[i] - C[j], axis=1); ok = d < er[j] + er[i]
    a = np.unique(i[ok] * n + j[ok]); i, j = a // n, a % n; bas = np.zeros(n + 1, np.int64); np.add.at(bas, i + 1, 1); return np.cumsum(bas), j.astype(np.int32)
@nb.njit(**hiz)
def yuzey(v, n, h, yak, bas, kom, S, D, nd, zem, buk):
    """Her köşede en üstteki pul. Döner: z (m), kimlik, kenara uzaklık (m), u, w (-1..1), kenar yönünün arkaya bakışı, dışa kayma (3)"""
    m = len(v); Z = np.empty(m, np.float32); K = np.empty(m, np.int32); E = np.empty(m, np.float32); U = np.empty(m, np.float32); V = np.empty(m, np.float32); A = np.empty(m, np.float32); G = np.zeros((m, 3), np.float32)
    for i in nb.prange(m):
        x0, y0, z0 = float(v[i, 0]), float(v[i, 1]), float(v[i, 2]); c = yak[i]; f = 1 / (S[c, BOY] * .62); q = buk * S[c, BOY]; ax = abs(x0)
        x = x0 + q * gur(ax * f, y0 * f, z0 * f); y = y0 + q * gur(ax * f + 31.7, y0 * f, z0 * f); z = z0 + q * gur(ax * f, y0 * f + 17.3, z0 * f); bz = -1e9; bj = -1; be = -1e9; bu = bw = ba = 0.; bx = by = 0.; enk = -1e9
        for a in range(bas[c], bas[c + 1]):
            j = kom[a]; dx, dy, dz = x - S[j, 0], y - S[j, 1], z - S[j, 2]; r2 = dx * dx + dy * dy + dz * dz
            if r2 > S[j, UZN] * S[j, UZN]: continue
            nn = n[i, 0] * S[j, N0] + n[i, 1] * S[j, N0 + 1] + n[i, 2] * S[j, N0 + 2]
            if nn < .05: continue
            u = dx * S[j, T0] + dy * S[j, T0 + 1] + dz * S[j, T0 + 2]; w = dx * S[j, B0] + dy * S[j, B0 + 1] + dz * S[j, B0 + 2]; r = np.sqrt(u * u + w * w) + 1e-9; k = np.sqrt(r2) / r; k = min(k, 1.5); u *= k; w *= k; r *= k
            ps = S[j, KOS]; g = 0.; gx = gy = 0.
            for b in range(nd[j]):
                t = (u * D[j, b, 0] + w * D[j, b, 1]) * D[j, b, 2]
                if t > 0: t1 = t ** (ps - 1); g += t1 * t; gx += t1 * D[j, b, 0] * D[j, b, 2]; gy += t1 * D[j, b, 1] * D[j, b, 2]
            ro = g ** (1 / ps); gl = np.sqrt(gx * gx + gy * gy) + 1e-12; gx /= gl; gy /= gl; sm = r * (1 - ro) / max(ro, .08); e = max(S[j, KEN], 1.15 * h[i])
            if sm > -.6 * S[j, CEN] - .002 and sm < 2.2 * S[j, CEN] + .002:  # kenar çentiği
                t = S[j, TOH]; c1 = gur(u / S[j, BOY] * 9 + t, w / S[j, BOY] * 9, t * .37); c2 = gur(u / S[j, BOY] * 21 + t, w / S[j, BOY] * 21, t * .7); sm -= S[j, CEN] * (max(c1 - .12, 0) * 2.6 + .35 * c2) * (.35 + .65 * max(gx, 0))
            enk = max(enk, sm)
            if sm <= 0: continue
            un = u / S[j, BOY] * 2; wn = w / S[j, GEN] * 2; t = min(sm / e, 1.); kn = np.sqrt(t * (2 - t)); yy = 1 - ro if ro < 1 else 0.
            om = S[j, OMU] * max(1 - abs(w - S[j, OMY] - .10 * S[j, GEN] * gur(un * 1.3 + S[j, TOH], .5, 1.)) / S[j, OMG], 0.); om = om * om / (om + .22 * S[j, OMU] + 1e-9) * 1.22 * ss(-1.3, .55, un)
            zt = S[j, TAB] + S[j, KAL] + S[j, EGM] * u + S[j, YAT] * w + S[j, KUB] * (1 - ro * ro) + om; zz = zem + (zt - zem) * kn
            if zz > bz: bz = zz; bj = j; be = sm; bu = un; bw = wn; ba = gx; bx = gx; by = gy
        if bj < 0: Z[i] = zem; K[i] = -1; E[i] = max(enk, -.5); U[i] = 0; V[i] = 0; A[i] = 0
        else:
            j = bj; t = S[j, TOH]; L = S[j, BOY]; u = bu * L * .5; w = bw * S[j, GEN] * .5; ic = ss(0., 1.6 * S[j, KEN], be); d = 0.
            if S[j, CUK] > 0:  # kemiksi yüzey: çukurcuk ve pütür
                a1, a2, _ = hucre2(u / .017 + t, w / .017 - t, 5); d -= S[j, CUK] * max(1 - a1 / .48, 0.) ** 1.5 * (.4 + .6 * max(gur(u * 23 + t, w * 23, t), 0.)); d += S[j, CUK] * .8 * fbm(u * 40 + t, w * 40, t, 3)
            if S[j, HAL] > 0:  # büyüme halkaları kenara koşut, seyrek ve kırık
                q = be / (.055 * L + .0022) + .9 * gur(u / L * 7 + t, w / L * 7, 3.); q = q - np.floor(q); d += S[j, HAL] * (q * q - .33) * ss(.42 * L, .10 * L, be) * (.35 + .65 * max(gur(u / L * 4 + t, w / L * 4, 9.) + .35, 0))
            if S[j, CIZ] > 0: q = np.arctan2(w, u + .75 * L) * 26 + 2 * gur(u / L * 3 + t, w / L * 3, 1.); d += S[j, CIZ] * np.sin(q) * (.4 + .6 * gur(u / L * 6 + t, w / L * 14, 2.)) * ss(-.6, .5, bu)
            if S[j, CAT] > 0:  # çatlak: arka kenardan içeri
                q = abs(w - S[j, OMY] - S[j, GEN] * (.22 * np.sin(t * 7.) + .10 * gur(bu * 3 + t, 0., 4.))); d -= S[j, CAT] * max(1 - q / (.0045 + h[i] * .5), 0.) * ss(-.25, .7, bu)
            Z[i] = bz + d * ic; K[i] = j; E[i] = be; U[i] = bu; V[i] = bw; A[i] = ba
            q = .42 * S[j, KAL] * ss(1.7 * max(S[j, KEN], h[i]), 0., be) * max(ba, 0.)
            for k in range(3): G[i, k] = q * (bx * S[j, T0 + k] + by * S[j, B0 + k])
    return Z, K, E, U, V, A, G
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
