"""Yapı doku dizisi: 10 katman, her taş ve tahta tek tek yontulur (yükseklik alanı), oyuklar, normal ve renk buradan pişer.
Çalıştır (atolye/yapi içinden): ../sira.sh $PY doku.py [katman ...] [--paket]
Çıktı: scratch/doku_<ad>.npz (y, nx, ny, c + palet); --paket: veri/yapi_doku_<ad>.png (gri, alt alta dört bölme: Y, nx, ny, C) ve veri/yapi_doku.json
Yatay taş sıraları 0,6 m'nin katıdır; derz.json kırılma çizgilerinin derzlere oturması için taşların yerini saklar."""
import sys, os, json, time
from doku_alet import *
S = '/tmp/claude-0/s/783266936784/scratchpad/ej/yapi/'; KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); VERI = KOK + '/veri/'
KARO = dict(blok=9.6, moloz=9.6, arduvaz=6.0, padavra=4.8, saz=6.0, tahta=4.8, siva=7.2, kesme=4.8, demir=4.8, ic=6.0)
DERZ = {}
def rs(s): return np.random.default_rng(s)
def yerel(L, cx, cy, S_):  # her pikselin kendi taşının ortasına göre yeri (m)
    return (((X - cx[L] + .5) % 1 - .5) * S_).astype(np.float32), (((Y - cy[L] + .5) % 1 - .5) * S_).astype(np.float32)
def orta(L, n):  # etiketlerin döşemeye duyarlı ortası
    f = L.ravel(); w = np.bincount(f, minlength=n) + 1e-9; o = []
    for A in (X, Y): t = A.ravel() * 2 * np.pi; o.append((np.arctan2(np.bincount(f, np.sin(t), n) / w, np.bincount(f, np.cos(t), n) / w) / (2 * np.pi)) % 1)
    return o[0], o[1], w
@nb.njit(parallel=True, cache=True, fastmath=True)
def _kes(h, L, dx, dy, G, gur):  # köşe kırıkları: her taşın birkaç eğik düzlemle kesilmesi
    H, W = h.shape; o = h.copy()
    for r in nb.prange(H):
        for c in range(W):
            l = L[r, c]
            for k in range(G.shape[1]):
                if G[l, k, 5] <= 0: continue
                z = G[l, k, 4] + G[l, k, 5] * ((dx[r, c] - G[l, k, 0]) * G[l, k, 2] + (dy[r, c] - G[l, k, 1]) * G[l, k, 3]) + gur[r, c] * .010
                if z < o[r, c]: o[r, c] = z
    return o
def kirik(n, hw, hh, r, pay=.5, adet=3, derin=(.01, .05)):  # taş başına rastgele köşe ve kenar kırıkları (düzlem: z = -derin + eğim * içeri uzaklık)
    G = np.zeros((n, adet, 6), np.float32); kose = r.random((n, adet)) < .72; sx, sy = np.where(r.random((n, adet)) < .5, -1., 1.), np.where(r.random((n, adet)) < .5, -1., 1.); W, H = hw[:, None], hh[:, None]; yan = r.random((n, adet)) < .5; t = r.uniform(-.8, .8, (n, adet))
    px = np.where(kose, sx * W, np.where(yan, sx * W, t * W)); py = np.where(kose, sy * H, np.where(yan, t * H, sy * H)); f = r.uniform(.45, 1.12, (n, adet)); nx = np.where(kose, -sx * np.cos(f), np.where(yan, -sx, r.normal(0, .15, (n, adet)))); ny = np.where(kose, -sy * np.sin(f), np.where(yan, r.normal(0, .15, (n, adet)), -sy))
    G[..., 0] = px; G[..., 1] = py; G[..., 2] = nx; G[..., 3] = ny; G[..., 4] = -r.uniform(*derin, (n, adet)) * np.where(kose, 1.5, .7); G[..., 5] = r.uniform(.35, 1.0, (n, adet)) * (r.random((n, adet)) < pay); return G
def tas_yuz(L, n, S_, r, d, g, R, dis=1., egik=.012, kabar=.010, cukur=.25, pay=.5, faset=0., kirp=(.012, .05), kose=None, alet=1.):
    """tek tek yontulmuş taş yüzleri -> (yükseklik, taş maskesi, kenar uzaklığı, taş yerel dx, dy)"""
    px = S_ / N; yuvar.px = px; e = yuvar(d, g, kose or R * 1.1); cx, cy, w = orta(L, n); dx, dy = yerel(L, cx, cy, S_); al = w * px * px; f = L.ravel(); hw = np.sqrt(np.bincount(f, (dx * dx).ravel(), n) / w * 3).astype(np.float32); hh = np.sqrt(np.bincount(f, (dy * dy).ravel(), n) / w * 3).astype(np.float32)
    rb = (R * r.uniform(.5, 1.7, n)).astype(np.float32)[L]; t = np.clip(e / rb, 0, 1); h = rb * .9 * (np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)) - 1)
    h += (r.normal(0, egik, n).astype(np.float32))[L] * dx + (r.normal(0, egik, n).astype(np.float32))[L] * dy + (r.normal(0, kabar, n).astype(np.float32))[L]
    er = np.clip(r.exponential(cukur, n), 0, 1).astype(np.float32)[L]  # aşınma: ortası oyulmuş, pürüzlü taşlar
    h -= er * .026 * ss(.0, .16, e) * (1 + .5 * fbm(24, 3, 91))
    if faset:  # yarma taş: her taşın birkaç geniş yüzü
        for k in range(4): a = r.random(n) * 2 * np.pi; q = r.uniform(.03, .35, n) * faset; z = r.uniform(-.004, .03, n); h = np.minimum(h, (z[L] + (np.cos(a) * q)[L] * dx + (np.sin(a) * q)[L] * dy).astype(np.float32))
    ince = fbm(110, 3, 92, .5); orta_ = fbm(34, 4, 93); h += dis * (orta_ * .0045 + ince * .0022 * (1 + 2.4 * er))
    if alet:  # murç izleri: taş başına ayrı yönde kısa çentikler
        a = r.random(n).astype(np.float32) * np.pi; ca, sa = np.cos(a)[L], np.sin(a)[L]; q = r.random(n).astype(np.float32); u = (dx * ca + dy * sa) / 3 + q[L]; v = (-dx * sa + dy * ca) / 3 + q[L] * 3.7; z = per(64, 230, 94, u % 1, v % 1); h -= alet * (r.random(n) ** 1.5 * .0045).astype(np.float32)[L] * ss(.15, .7, z) * (1 - er)
    if pay: h = _kes(h.astype(np.float32), L, dx, dy, kirik(n, hw, hh, r, pay, derin=kirp), fbm(60, 3, 95))
    return h.astype(np.float32), e, er, dx, dy
def harc(h, e, der, s, dolu=.5):  # derz: gerideki harç, yer yer dökülmüş
    q = fbm(10, 4, s); m = -der - .022 * ss(.0, .8, q) + .004 * fbm(90, 3, s + 1) + .003 * fbm(260, 2, s + 2); m = m + ss(.25, .9, -q) * der * dolu; mask = (e > 0) & (h > m); return np.where(e > 0, np.maximum(h, m), m).astype(np.float32), mask.astype(np.float32)
def yaka(h, px, A=.10): o = ao(h, px, A, 12, 8); o2 = ao(bul(h, 5), px, .45, 8, 6); sivri = h - bul(h, .012 / px); return o, o2, sivri
def tas_renk(L, n, r, tonlar, agir, oy=.16, kum=.10, kume=.55):
    t = np.stack([hx(q) for q in tonlar]); q = np.argsort(t @ LUM); t = t[q]; a = np.array(agir, float)[q]; a = np.cumsum(a) / a.sum(); f = L.ravel(); w = np.bincount(f, minlength=n) + 1e-9; alan = np.bincount(f, fbm(4, 4, 70).ravel(), n) / w; alan = (np.argsort(np.argsort(alan)) + .5) / n; k = np.clip(kume * alan + (1 - kume) * r.random(n) + r.normal(0, .06, n), 0, .9999); i = np.searchsorted(a, k).clip(0, len(t) - 1); j = np.clip(i + r.integers(-1, 2, n), 0, len(t) - 1); m = (r.random(n) * .5)[:, None]; T = (t[i] * (1 - m) + t[j] * m) * np.exp(r.normal(0, oy, n))[:, None]
    c = T[L].astype(np.float32); b = fbm(9, 5, 71); f = fbm(70, 4, 72, .6); z = fbm(400, 1, 73); return c * np.exp(b * .13 + f * kum + z * .07)[..., None], b, f
def duvar_boya(c, h, mask, o, o2, siv, S_, r, harc_r, likit=1., yosun=1., kir=1.):
    """ortak kir, liken, yosun, kenar aşınması"""
    m = mask[..., None]; hb = harc_r * np.exp(fbm(30, 4, 74) * .22 + fbm(300, 2, 75) * .12)[..., None]; c = c * m + hb * (1 - m)
    ken = ss(.0008, .006, siv); c = c * (1 + .55 * ken * mask)[..., None]
    c = c * (.30 + .70 * ss(.42, .98, o))[..., None] * (.62 + .38 * ss(.5, .97, o2))[..., None]
    # koyu biyofilm lekeleri, alçak sıklıkta
    f = fbm(4, 5, 76, .55); c = c * (1 - .34 * kir * ss(.15, 1.0, f))[..., None]
    a, _, _ = wor(46, 46, 77, 1); b = fbm(6, 4, 78); g = fbm(80, 3, 79); li = ss(.36, .20, a + g * .10) * ss(.25, .9, b) * mask * likit; c = kar(c, hx('#9c9a86') * np.exp(g * .15)[..., None], (li * .55)[..., None])  # açık gri liken
    a, _, _ = wor(70, 70, 80, 1); b = fbm(7, 4, 81); li = ss(.30, .16, a + g * .10) * ss(.5, 1.1, b) * mask * likit; c = kar(c, hx('#a08443'), (li * .5)[..., None])  # sarımsı liken
    y = ss(.35, 1.0, fbm(5, 5, 82) + .55 * (1 - o)) * ss(.985, .80, o) * yosun; c = kar(c, hx('#3b4426') * np.exp(fbm(200, 2, 83) * .3)[..., None], (np.clip(y, 0, 1) * .75)[..., None]); return c, y
# ------------------------------------------------------------------ 0 kesme taş (kule, kale)
def blok():
    S_ = KARO['blok']; r = rs(10); n = 0; SIR = 16; LK = np.zeros((N, N), np.int32); wx = X + (fbm(26, 3, 1) * .0065 + fbm(90, 2, 2) * .0025) / S_ * 1.6; wy = Y + (fbm(26, 3, 3) * .0065 + fbm(90, 2, 4) * .0025) / S_ * 1.6; ry = np.mod(wy, 1) * SIR; si = np.floor(ry).astype(int) % SIR; sira = []
    for k in range(SIR):
        w = r.choice([.62, .78, .94, 1.12, 1.35], 14, p=[.16, .24, .26, .22, .12]) * r.uniform(.92, 1.08, 14); w = w[:np.searchsorted(np.cumsum(w), S_ - .3) + 1]; w = w / w.sum(); x = np.cumsum(w) - w[0] + r.random(); x = np.sort(x % 1); sira.append([round(float(q * S_), 3) for q in x]); m = si == k; LK[m] = n + np.searchsorted(x, np.mod(wx[m], 1)) % len(x); n += len(x)
    DERZ['blok'] = dict(karo=S_, sira=.6, x=sira)
    for _ in range(13):  # iki sırayı bağlayan iri taşlar ve ince ara sıralar
        k = r.integers(0, SIR - 1); x0 = r.random(); w = r.uniform(.8, 1.25) / S_; m = ((np.mod(wx - x0, 1)) < w) & (si >= k) & (si <= k + 1); LK[m] = n; n += 1
    for _ in range(12):
        k = r.integers(0, SIR); x0 = r.random(); w = r.uniform(.9, 1.9) / S_; f = ry - si; m = (np.mod(wx - x0, 1) < w) & (si == k); LK[m & (f < .5)] = n; LK[m & (f >= .5)] = n + 1; n += 2
    d = kenar(LK) * S_ / N; h, e, er, dx, dy = tas_yuz(LK, n, S_, r, d, .009, .032, dis=1.25, egik=.016, kabar=.013, pay=.5, cukur=.26, kirp=(.01, .05))
    h, mask = harc(h, e, .030, 20); px = S_ / N; o, o2, siv = yaka(h, px); c, b, f = tas_renk(LK, n, r, ['#827a6d', '#7a746a', '#8f8573', '#716d67', '#887b67', '#67635e', '#9d917b'], [5, 5, 3, 4, 2.4, 2, 1.2], .11, .11); c = c * (1 - .20 * er)[..., None]
    c, y = duvar_boya(c, h, mask, o, o2, siv, S_, r, hx('#8e836c')); return h, c
# ------------------------------------------------------------------ 1 moloz duvar
def moloz():
    S_ = KARO['moloz']; r = rs(30); SIR = 16; wx = np.mod(X + (fbm(20, 3, 101) * .018 + fbm(60, 3, 102) * .010) / S_ * 1.5, 1); wy = np.mod(Y + (fbm(20, 3, 103) * .016 + fbm(60, 3, 104) * .009) / S_ * 1.5, 1); T = []; sira = []
    for k in range(SIR):
        x = 0.
        while x < S_ - .12:
            t = r.random(); w = r.uniform(.46, .95) if t < .50 else r.uniform(.28, .50)
            if t < .50: T.append((x + w / 2, k * .6 + .3 + r.normal(0, .02), w * .5, .30))
            else:
                y = r.uniform(.22, .38); T.append((x + w / 2 + r.normal(0, .02), k * .6 + y / 2, w * .5, y / 2)); T.append((x + w / 2 + r.normal(0, .03), k * .6 + y + (.6 - y) / 2, w * .5, (.6 - y) / 2))
            x += w
    T = np.array(T, np.float32); L, d = _kaplama(wx, wy, T, S_); n = len(T) + 1; d = kenar(L) * S_ / N
    h, e, er, dx, dy = tas_yuz(L, n, S_, r, d, .010, .050, dis=1.7, egik=.035, kabar=.014, cukur=.10, pay=.6, faset=.42, kirp=(.010, .05), kose=.045, alet=.4)
    h, mask = harc(h, e, .050, 120, .35); px = S_ / N; o, o2, siv = yaka(h, px); c, b, f = tas_renk(L, n, r, ['#7e7668', '#6f6a62', '#8f836d', '#625e5a', '#82735e', '#73706b', '#9b8f78'], [5, 5, 3, 3, 3, 3, 1.4], .15, .13)
    c, y = duvar_boya(c, h, mask, o, o2, siv, S_, r, hx('#857860'), .7, .9); DERZ['moloz'] = dict(karo=S_, sira=.6, x=[sorted({round(float(t[0] - t[2]), 3) for t in T if int(t[1] / .6) == k}) for k in range(SIR)]); return h, c
@nb.njit(parallel=True, cache=True, fastmath=True)
def _kaplama(wx, wy, T, S_):  # en yakın taş: yuvarlak köşeli kutu ölçüsü (güç hücresi)
    H, W = wx.shape; L = np.zeros((H, W), np.int32); D = np.zeros((H, W), np.float32); n = len(T)
    for r in nb.prange(H):
        for c in range(W):
            x = wx[r, c] * S_; y = wy[r, c] * S_; b = 1e9; l = 0
            for k in range(n):
                dy = abs(y - T[k, 1]); dy = min(dy, S_ - dy)
                if dy > 1.1: continue
                dx = abs(x - T[k, 0]); dx = min(dx, S_ - dx)
                if dx > 1.2: continue
                u = dx / T[k, 2]; v = dy / T[k, 3]; q = (u ** 4 + v ** 4) ** .25; q = (q - 1) * min(T[k, 2], T[k, 3])
                if q < b: b = q; l = k
            L[r, c] = l; D[r, c] = b
    return L, D
# ------------------------------------------------------------------ 2 arduvaz çatı
def sirali_cati(S_, SIR, w0, w1, s, kal, egik, kay, dalga):  # üst üste binen levhalar -> etiket, h, sıra içi yer
    r = rs(s); wx = np.mod(X + fbm(30, 3, s + 1) * dalga / S_, 1); L = np.zeros((N, N), np.int32); ust = np.full((N, N), -9., np.float32); H = np.full((N, N), -1., np.float32); KY = np.zeros((N, N), np.float32); KX = np.zeros((N, N), np.float32); n = 0; bh = 1 / SIR
    par = []
    for k in range(SIR):
        x = []; q = r.random() * .3
        while q < S_ - w0 * .6: w = r.uniform(w0, w1); x.append((q, w)); q += w
        ol = S_ / q if q else 1
        for (a, w) in x: par.append((k, a, w)); n += 1
        # sırayı tam karoya sığdır
        t = [p for p in par if p[0] == k]; top = sum(p[2] for p in t); par = [p for p in par if p[0] != k]; a = t[0][1]
        for p in t: par.append((k, a, p[2] * S_ / top)); a += p[2] * S_ / top
    n = len(par); P = np.array(par, np.float64); alt = r.normal(0, kay, n); don = r.normal(0, .018, n); of = np.abs(r.normal(0, kal * .35, n)); tx = r.normal(0, egik, n); kis = r.random(n)
    P2 = np.concatenate([P, np.stack([alt, don, of, tx, kis], 1)], 1).astype(np.float32); L, H, KX, KY = _levha(wx * S_, Y * S_, P2, S_, SIR, kal); return L, H, KX, KY, n, r
@nb.njit(parallel=True, cache=True, fastmath=True)
def _levha(x, y, P, S_, SIR, kal):
    Hh, W = x.shape; L = np.zeros((Hh, W), np.int32); H = np.full((Hh, W), -1., np.float32); KX = np.zeros((Hh, W), np.float32); KY = np.zeros((Hh, W), np.float32); bh = S_ / SIR; n = len(P)
    ilk = np.zeros(SIR + 1, np.int64)
    for i in range(n): ilk[int(P[i, 0]) + 1] = i + 1
    for r in nb.prange(Hh):
        for c in range(W):
            b = -9.
            for dk in (0, -1, 1):  # kendi sırası, bir üstteki (üstüne biner), bir alttaki
                k0 = int(y[r, c] / bh) + dk; k = k0 % SIR
                for i in range(ilk[k], ilk[k + 1]):
                    xm = x[r, c] - (P[i, 1] + P[i, 2] * .5); xm = xm - S_ * math.floor(xm / S_ + .5); yb = y[r, c] - (k0 * bh + P[i, 3]); xr = xm + P[i, 4] * yb; yr = yb - P[i, 4] * xm; hw = P[i, 2] * .5 - .0025
                    if abs(xr) > hw or yr < 0 or yr > bh * 2.05: continue
                    t = yr / bh; z = kal * (1.9 - t) + P[i, 5] + P[i, 6] * xr
                    if z > b: b = z; L[r, c] = i; H[r, c] = z; KX[r, c] = xr / hw; KY[r, c] = yr
            if b < -5: H[r, c] = -kal; L[r, c] = 0; KY[r, c] = .5
    return L, H, KX, KY
def arduvaz():
    S_ = KARO['arduvaz']; L, H, kx, ky, n, r = sirali_cati(S_, 25, .20, .36, 200, .013, .02, .010, .010); px = S_ / N; q = fbm(120, 4, 203, .55); h = H + q * .0010 + fbm(36, 4, 204) * .0016; alt = ss(.022, .0, ky + q * .008); h = h - alt * .007 * (.5 + r.random(n)[L]); h -= .012 * ss(.80, 1.0, np.abs(kx) + .10 * fbm(50, 2, 205)) * ss(.05, .0, ky - .02) * (r.random(n) < .5)[L]  # kırık alt köşe
    o, o2, siv = yaka(h, px, .06); c, b, f = tas_renk(L, n, r, ['#4c4d50', '#404245', '#58595b', '#494748', '#4f514d', '#38393c', '#676766'], [5, 5, 3, 3, 1.4, 3, 1], .17, .10); c = c * (.35 + .65 * ss(.45, .97, o))[..., None] * (.7 + .3 * ss(.5, .97, o2))[..., None] * (1 + .5 * ss(.0005, .003, siv))[..., None]
    f = fbm(3, 5, 206, .55); c = c * (1 - .28 * ss(.2, 1.1, f))[..., None]; a, _, _ = wor(60, 60, 207, 1); b = fbm(6, 4, 208); g = fbm(90, 3, 209); li = ss(.34, .17, a + g * .1) * ss(.35, 1., b); c = kar(c, hx('#94937f'), (li * .5)[..., None]); a, _, _ = wor(44, 44, 210, 1); li = ss(.32, .15, a + g * .1) * ss(.6, 1.1, fbm(5, 4, 211)); c = kar(c, hx('#9a7a36'), (li * .55)[..., None]); y = ss(.45, 1.2, fbm(4, 5, 212) + .8 * (1 - o)) * ss(1., .8, o); c = kar(c, hx('#3a3d28'), (np.clip(y, 0, 1) * .7)[..., None]); return h, c
# ------------------------------------------------------------------ 3 padavra (yarma tahta kiremit)
def damar(x, y, s, fx=5, fy=90, okt=4): return fbm(fx, okt, s, .55, fy=fy, x=x, y=y)
def padavra():
    S_ = KARO['padavra']; L, H, kx, ky, n, r = sirali_cati(S_, 16, .10, .22, 300, .019, .05, .022, .012); px = S_ / N; of = r.random(n).astype(np.float32); u = np.mod(Y + of[L], 1); v = np.mod(X + of[L] * .37, 1); g = damar(u, v, 301, 5, 130, 4); g2 = damar(u, v, 305, 9, 420, 2); cup = r.normal(0, .5, n).astype(np.float32)[L]; h = H + (g * .0026 + g2 * .0010) + cup * .006 * (kx * kx - .3)
    yar = ss(.16, .05, np.abs(kx - r.uniform(-.6, .6, n).astype(np.float32)[L] + g * .10)) * (r.random(n) < .32)[L] * ss(.30, .04, ky); h -= yar * .014; q = fbm(100, 3, 306); h -= ss(.03, 0, ky + q * .012) * .010
    o, o2, siv = yaka(h, px, .07); c, b, f = tas_renk(L, n, r, ['#6a645c', '#787167', '#5c554d', '#857f75', '#665a4c', '#4f4943', '#6f6152'], [5, 5, 4, 3, 2.5, 2.5, 1.6], .17, .05); c = c * np.exp(g * .20 + g2 * .12)[..., None] * (.26 + .74 * ss(.4, .97, o))[..., None] * (.65 + .35 * ss(.5, .97, o2))[..., None] * (1 - .45 * yar)[..., None] * (1 + .35 * ss(.0006, .004, siv))[..., None]
    f = fbm(3, 5, 307, .55); c = c * (1 - .30 * ss(.2, 1.1, f))[..., None]; y = ss(.30, 1.0, fbm(5, 5, 308) + .7 * (1 - o)); c = kar(c, hx('#40481f') * np.exp(fbm(160, 3, 309) * .3)[..., None], (np.clip(y, 0, 1) * .72)[..., None]); h = h + y * .004 * (1 + fbm(130, 3, 310)); return h, c
# ------------------------------------------------------------------ 4 saz
@nb.njit(cache=True, fastmath=True)
def _sap(H, I, T, n):  # sapları tek tek döşe (z tamponu); T: x, y, açı, boy, en, z, eğrilik (piksel)
    for t in range(len(T)):
        x, y, a, b, e, z, k = T[t]; m = int(b); da = k / max(m, 1)
        for s in range(m):
            a += da; x += math.sin(a); y -= math.cos(a); dz = z + s * .010  # uca doğru yükselir (y azalır = aşağı)
            hw = e * (1. if s < m * .85 else .7)
            for q in range(int(math.floor(-hw)), int(math.ceil(hw)) + 1):
                f = q / hw if hw > 0 else 0.
                if abs(f) > 1: continue
                i = int(x + q) % n; j = int(y) % n; zz = dz + e * .9 * math.sqrt(max(1 - f * f, 0.))
                if zz > H[j, i]: H[j, i] = zz; I[j, i] = t
def saz():
    S_ = KARO['saz']; px = S_ / N; r = rs(400); H = np.full((N, N), -40., np.float32); I = np.zeros((N, N), np.int32); SIR = 4; m = 52000; k = r.integers(0, SIR, m); t = r.random(m) ** .8; y0 = (k + 1 - t * 1.02) * N / SIR + r.normal(0, 10, m); T = np.stack([r.random(m) * N, y0 % N, r.normal(0, .12, m) + .10 * np.sin(r.random(m) * 6), r.uniform(60, 190, m), r.uniform(1.0, 2.3, m), (t * 9 + r.random(m) * 9), r.normal(0, .16, m)], 1).astype(np.float64); T = T[np.argsort(T[:, 5])]; _sap(H, I, T, N)
    q = np.mod(Y * SIR + (fbm(40, 3, 405, .6) * .030 + fbm(260, 2, 406) * .016 + fbm(5, 2, 407) * .05) * 1.2, 1); h = H * px * .55 + (1 - q) ** 1.5 * .050 * ss(.0, .06, q); h = np.maximum(h, -.05); o, o2, siv = yaka(h, px, .08); n = len(T); c, b, f = tas_renk(I, n, r, ['#857354', '#948262', '#736348', '#675a45', '#a39472', '#7f766a', '#57493b'], [5, 5, 4, 3, 2.2, 4, 2.4], .20, .04); c = c * (.20 + .80 * ss(.30, .95, o))[..., None] * (.55 + .45 * ss(.4, .97, o2))[..., None]; f = fbm(3, 5, 401, .55); c = kar(c, c.mean(-1, keepdims=True) * np.array([.92, .95, .98], np.float32), (.45 * ss(-.4, .8, f))[..., None]); c = c * (1 - .34 * ss(.2, 1.1, fbm(4, 5, 402)))[..., None]; y = ss(.75, 1.4, fbm(5, 5, 403)); c = kar(c, hx('#4b4a30') * np.exp(fbm(200, 2, 404) * .3)[..., None], (y * .6)[..., None]); return h, c
# ------------------------------------------------------------------ 5 tahta (alt yarı) ve kiriş (üst yarı); damar u boyunca
def ahsap(y0, y1, adet, s, bosluk, kesik, tonlar, agir, kalin, yontu, civi):
    S_ = KARO['tahta']; r = rs(s); en = r.uniform(.8, 1.2, adet); en = en / en.sum() * (y1 - y0); a = y0 + np.concatenate([[0], np.cumsum(en)]); yy = Y * S_ + fbm(5, 3, s + 1, fy=20) * .003; b = np.clip(np.searchsorted(a, yy) - 1, 0, adet - 1); u0 = r.random(adet); u = X; ic = (yy - a[b]) / en[b]; parca = np.zeros_like(b); k = r.random((adet, kesik)) if kesik else None; ek = np.full(X.shape, 9., np.float32)
    if kesik:
        k = np.sort((np.arange(kesik) / kesik)[None] + r.uniform(0, .6 / kesik, (adet, kesik)), 1); uu = X[..., None] - k[b]; parca = (uu > 0).sum(-1) % kesik; ek = (np.abs((uu + .5) % 1 - .5).min(-1) * S_).astype(np.float32)
    L = b * max(kesik, 1) + parca; n = adet * max(kesik, 1); d = np.minimum(np.minimum(ic, 1 - ic) * en[b], ek).astype(np.float32); of = r.random(n).astype(np.float32); U = np.mod(u + of[L], 1); V = np.mod(Y + of[L] * .61, 1)
    # budaklar: damar çizgileri budağın çevresinden dolanır
    bud = np.zeros_like(X); kay = np.zeros_like(X)
    for i in range(int(adet * 3.5)):
        q = r.integers(0, adet); cy = a[q] + en[q] * r.uniform(.2, .8); cx = r.random(); dx = ((X - cx + .5) % 1 - .5) * S_; dy = yy - cy; R = r.uniform(.012, .030); dd = np.sqrt((dx / 2.0) ** 2 + dy ** 2); m = b == q; bud = np.where(m, np.maximum(bud, np.exp(-(dd / R) ** 2)), bud); kay = kay + np.where(m, np.sign(dy) * R * 1.6 * np.exp(-(dx / (R * 7)) ** 2) * np.exp(-np.abs(dy) / (R * 3)), 0)
    V2 = np.mod(V + kay / S_ + fbm(3, 3, s + 2, fy=6, x=U, y=V) * .004, 1); g = damar(U, V2, s + 3, 3, 110, 4); g2 = damar(U, V2, s + 7, 7, 420, 2); hal = np.sin((V2 * S_ * 260 + fbm(2, 3, s + 9, fy=14, x=U, y=V2) * 9)) * .5 + .5; catlak = ss(.055, .0, np.abs(damar(U, V2, s + 11, 2, 26, 3))) * ss(.15, .8, fbm(3, 3, s + 12, fy=18, x=U, y=V)); rb = .010; t = np.clip((d - bosluk) / rb, 0, 1); h = kalin * (np.sqrt(np.maximum(1 - (1 - t) ** 2, 0)) - 1) + r.normal(0, .0035, n)[L] + (r.normal(0, .9, n)[L] * (ic - .5) ** 2 * .03) + g * .0022 + g2 * .0007 + hal * .0010 - catlak * .012 - bud * .002; h = np.where(d < bosluk, -.030, h)
    if yontu: h += yontu * (np.abs(per(22, 30, s + 14, U, V)) + .5 * np.abs(per(37, 40, s + 15, U, V))) * .011
    pas = np.zeros_like(X)
    if civi:
        for i in range(civi):
            cx = (i + .5) / civi
            for q in range(adet):
                for w in (.25, .75): dx = ((X - cx - r.normal(0, .002) + .5) % 1 - .5) * S_; dy = yy - (a[q] + en[q] * w); dd = np.sqrt(dx * dx + dy * dy); m = dd < .010; h = np.where(m, np.maximum(h, .003) + .004 * np.sqrt(np.maximum(1 - (dd / .010) ** 2, 0)), h); pas = np.maximum(pas, np.exp(-(dd / .022) ** 2) * .8 + 1. * m)
    px = S_ / N; o, o2, siv = yaka(h.astype(np.float32), px, .06); c, _, _ = tas_renk(L, n, r, tonlar, agir, .16, .03); c = c * np.exp(g * .22 + g2 * .10 + (hal - .5) * .16)[..., None] * (1 - .6 * bud)[..., None] * (1 - .55 * catlak)[..., None] * (.25 + .75 * ss(.4, .97, o))[..., None] * (1 + .30 * ss(.0005, .003, siv))[..., None]; c = kar(c, hx('#3a2618'), (np.clip(pas, 0, 1) * .75)[..., None]); f = fbm(3, 5, s + 20, .55); c = c * (1 - .28 * ss(.1, 1.1, f))[..., None]; return h.astype(np.float32), c.astype(np.float32)
def tahta():
    h1, c1 = ahsap(0, 2.4, 10, 500, .0035, 2, ['#77685a', '#87796a', '#66574a', '#94897b', '#7a6248', '#574b41', '#8a7053'], [5, 5, 4, 3, 3, 2, 2], .007, 0, 4); h2, c2 = ahsap(2.4, 4.8, 6, 540, .004, 0, ['#5f4d3c', '#6c5843', '#514236', '#76644f', '#48392e'], [5, 5, 4, 3, 3], .012, 1., 0); m = Y < .5; return np.where(m, h1, h2), np.where(m[..., None], c1, c2)
# ------------------------------------------------------------------ 6 sıva
def siva():
    S_ = KARO['siva']; px = S_ / N; r = rs(600); a = r.random(6); mala = fbm(9, 4, 601, .5, fy=16) * .006 + fbm(3, 3, 602) * .010; h = mala + fbm(140, 3, 603) * .0010 + ss(.1, .9, fbm(30, 3, 604, fy=60)) * .0014; f1, f2, _ = wor(7, 7, 605, 1, x=np.mod(X + fbm(12, 4, 606) * .012, 1), y=np.mod(Y + fbm(12, 4, 607) * .012, 1)); cat = ss(.030, .0, f2 - f1 + .01 * fbm(200, 2, 608)) * ss(-.1, .7, fbm(4, 3, 609)); h = h - cat * .006
    dok = ss(.50, .56, fbm(4, 6, 610, .55) * .8 + .10 * fbm(40, 3, 611)); ken = ss(.0, .5, dok) * ss(1., .5, dok); h2, c2 = ahsap_lata(S_); h = np.where(dok > .5, h2 - .022, h) - .004 * ken; o, o2, siv = yaka(h.astype(np.float32), px, .08); c = ramp(.5 + fbm(3, 5, 612, .55) * .34 + fbm(40, 3, 613) * .05, '#8f8268', '#ab9d80', '#bcae90', '#c9bd a3'.replace(' ', '')) * np.exp(fbm(200, 2, 614) * .05)[..., None]; aki = ss(.25, 1.1, fbm(26, 4, 615, .55, fy=3)) * ss(-.2, .8, fbm(4, 4, 616)); c = c * (1 - .30 * aki)[..., None] * (1 - .55 * cat)[..., None]; c = kar(c, c2, dok[..., None]); c = c * (.35 + .65 * ss(.45, .98, o))[..., None] * (.72 + .28 * ss(.5, .97, o2))[..., None]; y = ss(.7, 1.3, fbm(5, 5, 617)); c = kar(c, hx('#5a5b3a'), (y * .5)[..., None]); return h.astype(np.float32), c
def ahsap_lata(S_):  # dökülen sıvanın altındaki çıtalar ve çamur
    b = np.mod(Y * S_ / .06, 1); d = np.minimum(b, 1 - b) * .06; g = damar(X, Y, 620, 3, 200, 3); h = np.where(d > .008, .008 + g * .001, -.006 + fbm(80, 3, 621) * .004); c = np.where((d > .008)[..., None], hx('#6a563e') * np.exp(g * .25)[..., None], hx('#5a4a36') * np.exp(fbm(120, 3, 622) * .25)[..., None]); return h.astype(np.float32), c.astype(np.float32)
# ------------------------------------------------------------------ 7 kesme: şerit şerit süs taşları (v metre): 0-.6 köşe/söve, .6-1.2 harpuşta, 1.2-1.9 kemer taşı, 1.9-2.3 silme, 2.3-3.5 döşeme, 3.5-4.8 kurşunlu cam
def kesme():
    S_ = KARO['kesme']; px = S_ / N; r = rs(700); v = Y * S_; L = np.zeros((N, N), np.int32); n = 0; w = X * S_ + (fbm(24, 3, 701) * .008 + fbm(80, 2, 702) * .003); vw = v + (fbm(24, 3, 703) * .005 + fbm(80, 2, 704) * .002)
    def serit(a, b, en0, en1, sira=1):
        nonlocal n; m0 = (v >= a) & (v < b)
        for k in range(sira):
            q = [];
            while sum(q) < S_ - en0 * .5: q.append(r.uniform(en0, en1))
            q = np.array(q) / sum(q) * S_; x = np.sort((np.cumsum(q) + r.random() * S_) % S_); y0 = a + (b - a) * k / sira; y1 = a + (b - a) * (k + 1) / sira; m = m0 & (np.clip(vw, a, b - 1e-4) >= y0) & (np.clip(vw, a, b - 1e-4) < y1); L[m] = n + np.searchsorted(x, np.mod(w[m], S_)) % len(x); n += len(x)
    serit(0, .6, .55, 1.15); serit(.6, 1.2, .8, 1.3); serit(1.2, 1.9, .36, .48); serit(1.9, 2.3, 1.1, 1.7); serit(2.3, 3.5, .5, .95, 2); L[v >= 3.5] = n; n += 1
    d = kenar(L) * px; h, e, er, dx, dy = tas_yuz(L, n, S_, r, d, .0055, .022, dis=.8, egik=.010, kabar=.006, cukur=.14, pay=.5, alet=.8); sl = (v >= 1.9) & (v < 2.3); q = (v - 1.9) / .4; prof = .05 * np.sqrt(np.maximum(1 - ((q - .70) / .22) ** 2, 0)) + .03 * ss(.0, .06, q) * ss(.36, .30, q) - .02; h = np.where(sl, h * .5 + prof, h); hp = (v >= .6) & (v < 1.2); q = (v - .6) / .6; h = np.where(hp, h + .03 * (1 - (2 * q - 1) ** 2), h); ds = (v >= 2.3) & (v < 3.5); h = np.where(ds, h - .010 * ss(0, .3, e) * (1 + fbm(20, 3, 705)), h); h, mask = harc(h.astype(np.float32), e, .022, 710)
    cam = v >= 3.5; vv = v - 3.5; a = (X * S_ / .30 + vv / .433) ; b = (X * S_ / .30 - vv / .433); ia, ib = np.floor(a), np.floor(b); fa, fb = a - ia, b - ib; dk = np.minimum(np.minimum(fa, 1 - fa), np.minimum(fb, 1 - fb)); kur = ss(.060, .035, dk); rk = (np.mod(ia * 7 + ib * 13, 31) / 31).astype(np.float32); cer = ss(.05, .03, np.minimum(vv, 1.3 - vv)); hc = kur * .010 + (rk - .5) * .3 * ((fa - .5) * .02) + (1 - kur) * per(30, 30, 720) * .001; h = np.where(cam, np.maximum(hc, cer * .02), h).astype(np.float32); o, o2, siv = yaka(h, px, .07); c, _, _ = tas_renk(L, n, r, ['#928978', '#878074', '#a09580', '#7e7a72', '#958871'], [5, 5, 3, 3, 2], .09, .09); c, y = duvar_boya(c, h, mask, o, o2, siv, S_, r, hx('#8a7f69'), 1.3, .8, .8); g = fbm(12, 4, 721); cc = ramp(np.clip(.35 + rk * .5 + g * .25, 0, 1), '#8a5a22', '#c98a3a', '#f0bf68', '#fbe2a4') * (.55 + .45 * ss(.0, .25, dk))[..., None]; cc = kar(cc, hx('#17140f'), np.maximum(kur, cer)[..., None]); return h, np.where(cam[..., None], cc, c).astype(np.float32)
# ------------------------------------------------------------------ 8 demir ve bez (v metre): 0-.6 perçinli kuşak, .6-1.2 dövme çubuk, 1.2-2.4 kaba bez, 2.4-4.8 sancak (u 0-1.2 taçlı, 1.2-2.4 düz şeritli) ve u 2.4-4.8 halat/deri/çuval
def demir():
    S_ = KARO['demir']; px = S_ / N; r = rs(800); v = Y * S_; u = X * S_; h = np.zeros((N, N), np.float32); c = np.zeros((N, N, 3), np.float32); dov = fbm(60, 4, 801) * .0016 + ss(.3, .1, wor(90, 90, 802, 1)[0]) * -.0016; pas = ss(.0, 1.0, fbm(8, 5, 803, .6) + .3 * fbm(90, 3, 804)); fe = ramp(.4 + .35 * fbm(20, 4, 805) + .1, '#2c2b2c', '#3d3b3b', '#514d4a') ; fe = kar(fe, ramp(.5 + .4 * fbm(60, 4, 806), '#40281c', '#573724', '#6b4a34'), (pas * .70)[..., None]); m = v < .6; q = np.mod(v, .3); ken = np.minimum(q, .3 - q); hk = .012 * ss(.0, .008, ken - .004); hk = np.where(ken < .004, -.01, hk); pu = np.mod(u, .24) - .12; pv = np.mod(v, .3) - .15; rr = np.sqrt(pu ** 2 + (np.abs(pv) - .085) ** 2); hk = hk + .013 * np.sqrt(np.maximum(1 - (rr / .024) ** 2, 0)); h = np.where(m, hk + dov, h); c = np.where(m[..., None], fe * (1 + .5 * ss(.8, .2, rr / .024))[..., None], c)
    m = (v >= .6) & (v < 1.2); q = np.mod(v - .6, .15); ken = np.minimum(q, .15 - q); h = np.where(m, .02 * np.sqrt(np.maximum(1 - (1 - np.clip(ken / .02, 0, 1)) ** 2, 0)) + dov * 1.6, h); c = np.where(m[..., None], fe * .9, c)
    dk = lambda s1, a: (np.sin(X * 2 * np.pi * s1) * .5 + np.sin(Y * 2 * np.pi * s1) * .5) * a; kiv = fbm(5, 3, 810, fy=2) * .012; bz = v >= 1.2; ip = dk(340, .0010); h = np.where(bz, kiv + ip, h); ton = np.exp(fbm(6, 5, 811, .55) * .13 + fbm(170, 2, 812) * .07 + ip * 60 - .05)[..., None]; c = np.where(bz[..., None], np.array([.46, .46, .46], np.float32) * ton, c)
    # sancak: açık zemin (renk oyunda çarpılır), siyah taç ve altında kale duvarı
    m = (v >= 2.4) & (u < 2.4); su = np.mod(u, 1.2) - .6; sv = v - 2.4; bir = (u < 1.2)
    def kutu(cx, cy, hx_, hy_): return np.maximum(np.abs(su - cx) - hx_, np.abs(sv - cy) - hy_)
    def ucg(cx, y0, hw, hh): return np.maximum((np.abs(su - cx) / hw + (sv - y0) / hh - 1) * min(hw, hh) * .7, y0 - sv)
    su, sv = su / 1.28, (sv - 1.28) / 1.28 + 1.28  # iri arma
    ta = np.minimum.reduce([kutu(0, 1.50, .34, .040), kutu(0, 1.585, .34, .022)] + [ucg(x, 1.60, .070, a) for x, a in ((-.29, .30), (-.145, .22), (0, .42), (.145, .22), (.29, .30))]); du = np.minimum.reduce([kutu(0, 1.05, .33, .20)] + [kutu(x, 1.30, .055, .06) for x in (-.275, -.092, .092, .275)]); kap = np.minimum(kutu(0, .93, .075, .08), np.sqrt(su ** 2 + (sv - 1.01) ** 2) - .075); du = np.maximum(du, -(kap - .0)); derz = np.minimum(np.abs(np.mod(sv - .85, .1) - .05) , 1) ; am = np.minimum(ta, du) + fbm(120, 2, 813) * .003; am = np.where(bir, am, 9.); su, sv = su * 1.28, (sv - 1.28) * 1.28 + 1.28; ker = np.minimum(.6 - np.abs(su), np.minimum(sv, 2.4 - sv)); bor = np.minimum(np.abs(ker - .075), 9) - .018; bor2 = np.where(bir, 9., np.abs(np.abs(su) - .2) - .06); ko = ss(.006, -.006, np.minimum(np.minimum(am, bor), bor2)); dkz = ss(.004, .0, np.abs(np.minimum(am, bor))) * ss(.0, .5, np.sin(u * 400)); c = np.where(m[..., None], kar(c, np.array([.012, .012, .013], np.float32) * ton, ko[..., None]), c); h = np.where(m, h + ko * .0016 + dkz * .001, h)
    m = (v >= 2.4) & (u >= 2.4); q = np.mod(v, .06); hal = .028 * np.sqrt(np.maximum(1 - (1 - np.minimum(q, .06 - q) / .03) ** 2, 0)); bk = np.sin((u * 2 * np.pi / .05) + (q / .06 - .5) * 5.); hr = hal * (1 + .16 * bk) + dk(420, .0006); hal_m = m & (v < 3.0); h = np.where(hal_m, hr, h); c = np.where(hal_m[..., None], hx('#8a7449') * np.exp(bk * .18 + fbm(150, 2, 814) * .12)[..., None], c); dm = m & (v >= 3.0) & (v < 3.6); h = np.where(dm, fbm(70, 4, 815) * .002 + kiv * .3, h); c = np.where(dm[..., None], hx('#4a2e1c') * np.exp(fbm(20, 5, 816) * .25)[..., None], c); cm = m & (v >= 3.6); c = np.where(cm[..., None], hx('#8d7b5a') * np.exp(dk(200, .16) + fbm(12, 5, 817) * .16)[..., None], c); h = np.where(cm, kiv * 1.4 + dk(200, .0022), h); h = h.astype(np.float32); o = ao(h, px, .05, 12, 7); siv = h - bul(h, 4); c = c * (.35 + .65 * ss(.5, .98, o))[..., None] * np.where(bz, 1., 1 + .6 * ss(.0004, .003, siv))[..., None]; return h, c.astype(np.float32)
# ------------------------------------------------------------------ 9 kırık yüz: duvarın içi
def ic():
    S_ = KARO['ic']; px = S_ / N; r = rs(900); wx = np.mod(X + fbm(16, 4, 901) * .008, 1); wy = np.mod(Y + fbm(16, 4, 902) * .008, 1); f1, f2, i = wor(15, 17, 903, 1, x=wx, y=wy); g1, g2, j = wor(34, 36, 904, 1, x=wx, y=wy); iri = (np.mod(i * 7919, 100) < 58); L = np.where(iri, i, 15 * 17 + j); n = 15 * 17 + 34 * 36; d = kenar(L) * px; h, e, er, dx, dy = tas_yuz(L, n, S_, r, d, .012, .05, dis=2.2, egik=.16, kabar=.035, cukur=.2, pay=.9, faset=1.6, kirp=(.0, .07), kose=.04, alet=0); q = fbm(8, 5, 905); m = -.035 + .035 * q + .012 * fbm(50, 4, 906) + .006 * fbm(200, 2, 907); mask = ((e > 0) & (h > m)).astype(np.float32); h = np.where(e > 0, np.maximum(h, m), m).astype(np.float32); h = h + fbm(6, 3, 908) * .03; o, o2, siv = yaka(h, px, .14); c, b, f = tas_renk(L, n, r, ['#857a68', '#736b60', '#9a8b70', '#65605a', '#8a7656', '#7b7a77', '#a89a7f'], [5, 5, 4, 3, 3, 3, 2], .22, .15); hb = ramp(.5 + .4 * q + .2 * fbm(60, 3, 909), '#6a5c46', '#8a7b61', '#a39677'); c = c * mask[..., None] + hb * np.exp(fbm(300, 2, 910) * .16)[..., None] * (1 - mask)[..., None]; c = c * (1 + .5 * ss(.001, .008, siv))[..., None] * (.22 + .78 * ss(.35, .96, o))[..., None] * (.55 + .45 * ss(.45, .97, o2))[..., None]; return h, c
KAT = ['blok', 'moloz', 'arduvaz', 'padavra', 'saz', 'tahta', 'siva', 'kesme', 'demir', 'ic']
NGUC = dict(blok=1.25, moloz=1.1, arduvaz=1.25, padavra=1.2, saz=.9, tahta=1.25, siva=1.3, kesme=1.2, demir=1.1, ic=1.0)
def pisir(ad):
    t = time.time(); h, c = globals()[ad](); px = KARO[ad] / N; gx, gy = egim(h, px); k = NGUC[ad]; gx, gy = yari(np.clip(gx, -3, 3)) * k, yari(np.clip(gy, -3, 3)) * k; sf = dict(saz=.9, ic=.7, blok=.55, moloz=.55, kesme=.55).get(ad, .35); gx, gy = bul(gx, sf), bul(gy, sf); b = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * b, -gy * b; c = np.stack([yari(c[..., q]) for q in range(3)], -1); c = np.clip(c, .003, .95)
    # renk = parlaklık x (k0 + k1 C): kroma tek eksene indirilir (asıl bileşen)
    Yl = c @ LUM; K = c / Yl[..., None]; w = Yl.ravel()[::7]; Q = K.reshape(-1, 3)[::7]; k0 = np.average(Q, axis=0, weights=w); D = (Q - k0) * w[:, None]; _, _, vt = np.linalg.svd(D - D.mean(0), full_matrices=False); e = vt[0]; e = e - e @ LUM * np.ones(3); p = ((K - k0) @ e) / (e @ e); lo, hi = np.percentile(p, [.5, 99.5]); C = bul(np.clip((p - lo) / (hi - lo), 0, 1), 1.6); K0 = k0 + e * lo; K1 = e * (hi - lo); hata = np.abs(Yl[..., None] * (K0 + K1 * C[..., None]) - c).mean()
    np.savez(S + f'doku_{ad}.npz', y=np.sqrt(Yl).astype('f4'), nx=nx.astype('f4'), ny=ny.astype('f4'), c=C.astype('f4'), k0=K0, k1=K1); g = Yl[..., None] * (K0 + K1 * C[..., None]); im = onizle(g, nx, ny)
    from PIL import Image; Image.fromarray(im).save(S + f'on_{ad}.png'); print(f'{ad}: {time.time() - t:.1f} sn  Y ort {Yl.mean():.3f} (5-95: {np.percentile(Yl, 5):.3f} {np.percentile(Yl, 95):.3f}) kroma hatasi {hata:.4f} normal ort {np.abs(nx).mean():.2f}')
def kir():
    """512'lik geniş ölçek dokusu: leke, su izi, çatlak ağı (0 = çizgi; büyüdükçe daha çok hasarda görünür), tane"""
    leke = fbm(3, 7, 950, .56); leke = ss(-1.3, 1.3, leke); iz = fbm(44, 4, 951, .55, fy=3) * .8 + fbm(110, 3, 952, fy=5) * .4; iz = ss(-.1, 1.2, iz) * ss(-.7, .7, fbm(5, 4, 953)); wx = np.mod(X + fbm(7, 5, 954) * .030, 1); wy = np.mod(Y + fbm(7, 5, 955) * .030, 1); k = []
    for f, s_, g in ((4, 956, 0.), (9, 957, .30), (19, 958, .58)): a, b, _ = wor(f, f, s_, 1, x=wx, y=wy); k.append(np.clip((b - a) * (9 / f) * 1.4, 0, 1) * (1 - g) + g + .22 * ss(-.4, .9, fbm(5, 3, s_ + 20)))
    cat = np.clip(np.minimum.reduce(k), 0, 1); tane = ss(-1.4, 1.4, fbm(60, 5, 959, .65)); return [yari(yari(a.astype(np.float32))) for a in (leke, iz, cat, tane)]
def paket():
    from PIL import Image; u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype('u1'); pal = {}
    for a in KAT:
        z = np.load(S + f'doku_{a}.npz'); Image.fromarray(np.concatenate([u8(z['y']), u8(z['nx'] * .5 + .5019608), u8(z['ny'] * .5 + .5019608), u8(z['c'])])).save(VERI + f'yapi_doku_{a}.png'); pal[a] = [[round(float(q), 4) for q in z['k0']], [round(float(q), 4) for q in z['k1']]]
    from yapilar import TUR; json.dump(dict(kat=KAT, karo=[KARO[a] for a in KAT], pal=[pal[a] for a in KAT], tur=list(TUR)), open(VERI + 'yapi_doku.json', 'w'), separators=(',', ':')); print('paket tamam')
if __name__ == '__main__':
    ist = [a for a in sys.argv[1:] if a in KAT] or ([] if '--paket' in sys.argv or 'kir' in sys.argv else KAT)
    for a in ist: pisir(a)
    if 'kir' in sys.argv: from PIL import Image; Image.fromarray(np.concatenate([(np.clip(a, 0, 1) * 255 + .5).astype('u1') for a in kir()])).save(VERI + 'yapi_kir.png'); print('kir tamam')
    if '--paket' in sys.argv: paket()
    if DERZ: d = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/derz.json')) if os.path.exists(os.path.dirname(os.path.abspath(__file__)) + '/derz.json') else {}; d.update(DERZ); json.dump(d, open(os.path.dirname(os.path.abspath(__file__)) + '/derz.json', 'w'), separators=(',', ':'))
