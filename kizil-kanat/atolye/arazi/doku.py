"""Döşenebilir zemin dokuları, gerçek biçimden: her katman metre ölçekli bir yükseklik alanı olarak yontulur, sonra yön (normal), oyuk (AO) ve parlaklık pişirilir.
Kullanım: python doku.py [katman ...] [--taslak]   Çıktı: veri/arazi_doku_<katman>.png: 2n x 2n gri, dört düzlem: [parlaklık | normal x] / [normal y (aşağı +) | oyuk]
Katmanlar: duvar (granit duvar), kaya (yakın granit), moloz, orman (iğne yapraklı taban), ot (kuru çayır), kum (kıyı kumu ve çakıl)"""
import math, sys, time
import numpy as np, numba as nb
from scipy.ndimage import gaussian_filter, map_coordinates, minimum_filter, maximum_filter
from ortak import CALISMA, VERI, smooth

@nb.njit(cache=True, inline='always')
def _h(x, y, s):
    h = (x * 374761393 + y * 668265263 + s * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = ((h ^ (h >> 15)) * 2246822519) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff) / 16777215.
@nb.njit(cache=True, parallel=True)
def pn(n, fx, fy, s, kat=1, kaz=.5, wx=None, wy=None):
    """döşenebilir eğim gürültüsü, yaklaşık -1..1; fx, fy: karo başına dalga sayısı (tam sayı); wx, wy: çarpıtma (karo payı)"""
    o = np.zeros((n, n), np.float32)
    for i in nb.prange(n):
        for j in range(n):
            u0 = (j + .5) / n; v0 = (i + .5) / n
            if wx is not None: u0 += wx[i, j]; v0 += wy[i, j]
            a = 1.; t = 0.; r = 0.; X = fx; Y = fy
            for k in range(kat):
                x = u0 * X; y = v0 * Y; ix = math.floor(x); iy = math.floor(y); u = x - ix; v = y - iy; U = u * u * u * (u * (u * 6 - 15) + 10); V = v * v * v * (v * (v * 6 - 15) + 10); g = 0.
                for b in range(2):
                    for c in range(2):
                        q = _h(int((ix + c) % X), int((iy + b) % Y), s + 31 * k) * 6.2831853; w = (U if c else 1 - U) * (V if b else 1 - V); g += w * (math.cos(q) * (u - c) + math.sin(q) * (v - b))
                r += a * g * 1.55; t += a * a; a *= kaz; X *= 2; Y *= 2
            o[i, j] = r / math.sqrt(t)
    return o
@nb.njit(cache=True, parallel=True)
def hucre(n, fx, fy, s, wx, wy, oyna=.9):
    """döşenebilir hücreler: F1, F2 - F1 (hücre birimi), hücre kimliği 0-1, merkeze göre yer"""
    A = np.empty((n, n), np.float32); B = np.empty((n, n), np.float32); C = np.empty((n, n), np.float32); X = np.empty((n, n), np.float32); Y = np.empty((n, n), np.float32)
    for i in nb.prange(n):
        for j in range(n):
            x = ((j + .5) / n + wx[i, j]) * fx; y = ((i + .5) / n + wy[i, j]) * fy; ix = math.floor(x); iy = math.floor(y); f1 = 9.; f2 = 9.; c = 0.; dx1 = 0.; dy1 = 0.
            for b in range(-2, 3):
                for a in range(-2, 3):
                    p = int((ix + a) % fx); q = int((iy + b) % fy); dx = ix + a + .5 + (_h(p, q, s) - .5) * oyna - x; dy = iy + b + .5 + (_h(p, q, s + 1) - .5) * oyna - y; d = math.sqrt(dx * dx + dy * dy)
                    if d < f1: f2 = f1; f1 = d; c = _h(p, q, s + 2); dx1 = -dx; dy1 = -dy
                    elif d < f2: f2 = d
            A[i, j] = f1; B[i, j] = f2 - f1; C[i, j] = c; X[i, j] = dx1; Y[i, j] = dy1
    return A, B, C, X, Y
@nb.njit(cache=True, parallel=True)
def yuzler(n, fx, fy, s, wx, wy, eg=1.):
    """kırık kaya yüzleri: her hücrede rastgele eğik bir düzlem, komşu düzlemlerin en alçağı (keskin sırtlı, düz yüzlü). Birim: hücre boyu. İkinci çıktı: kazanan düzlemin kimliği"""
    A = np.empty((n, n), np.float32); C = np.empty((n, n), np.float32)
    for i in nb.prange(n):
        for j in range(n):
            x = ((j + .5) / n + wx[i, j]) * fx; y = ((i + .5) / n + wy[i, j]) * fy; ix = math.floor(x); iy = math.floor(y); m = 1e9; c = 0.
            for b in range(-2, 3):
                for a in range(-2, 3):
                    p = int((ix + a) % fx); q = int((iy + b) % fy); dx = x - (ix + a + .5 + (_h(p, q, s) - .5) * .95); dy = y - (iy + b + .5 + (_h(p, q, s + 1) - .5) * .95); d = math.sqrt(dx * dx + dy * dy)
                    if d > 1.9: continue
                    t = _h(p, q, s + 3) * 6.2831853; e = eg * (.25 + .75 * _h(p, q, s + 4)); z = (_h(p, q, s + 2) - .5) * .5 + (dx * math.cos(t) + dy * math.sin(t)) * e + 1.1 * max(d - .75, 0.) ** 2
                    if z < m: m = z; c = _h(p, q, s + 5)
            A[i, j] = m; C[i, j] = c
    return A, C
def bul(a, s): return gaussian_filter(a, s, mode='wrap')
def kay(a, u, v):
    """a'yı (u, v) karo payı kadar çarpıtarak oku"""
    n = a.shape[0]; y, x = np.mgrid[0:n, 0:n].astype('f4'); return map_coordinates(a, [y + v * n, x + u * n], order=1, mode='grid-wrap')
def olc(a): return (a - a.min()) / (np.ptp(a) + 1e-9)

@nb.njit(cache=True, parallel=True)
def ao_h(h, px, yon=12, adim=14, buyume=1.33):
    """döşenebilir yükseklikten göğe açıklık (0-1); px: pikselin metresi"""
    n = h.shape[0]; o = np.empty((n, n), np.float32)
    for i in nb.prange(n):
        for j in range(n):
            s = 0.; z = h[i, j]
            for k in range(yon):
                a = (k + .5) * 6.2831853 / yon; c = math.cos(a); d = math.sin(a); t = 1.2; m = 0.
                for q in range(adim):
                    e = (h[int(i + d * t) % n, int(j + c * t) % n] - z) / (t * px)
                    if e > m: m = e
                    t = t * buyume + .3
                s += 1. / (1. + m * m)
            o[i, j] = s / yon
    return o

@nb.njit(cache=True)
def tas_dok(h, renk, kim, px, liste, duzlem, s, gom, ton):
    """taşları sırayla bırak: her taş rastgele yönlü düzlemlerle kesilmiş dışbükey cisim. liste: x, y (piksel), yarıçap (m), basıklık, uzama, açı; altındaki yüzeyin ortalamasına oturur"""
    n = h.shape[0]; pl = np.empty((duzlem, 4))
    for t in range(len(liste)):
        x0, y0, r, bas, uz, ac = liste[t]; R = int(r * uz / px * 1.5) + 2; ca = math.cos(ac); sa = math.sin(ac)
        for k in range(duzlem):
            a = _h(t, k, s) * 6.2831853; e = .10 + .95 * _h(t, k, s + 1) ** .8 if k > 0 else 1.35; pl[k, 0] = math.cos(a) * math.cos(e); pl[k, 1] = math.sin(a) * math.cos(e); pl[k, 2] = math.sin(e); pl[k, 3] = r * (.72 + .28 * _h(t, k, s + 2)) * (bas if k == 0 else 1.) * (.62 + .38 * math.cos(e))
        top = 0.; say = 0; taban = 0.
        for pas in range(2):
            for i in range(-R, R + 1):
                for j in range(-R, R + 1):
                    u = (j * ca + i * sa) * px / uz; v = (-j * sa + i * ca) * px; z = 1e9
                    for k in range(duzlem):
                        q = (pl[k, 3] - pl[k, 0] * u - pl[k, 1] * v) / pl[k, 2]
                        if q < z: z = q
                    if z < -.25 * r: continue
                    a = (int(y0) + i) % n; b = (int(x0) + j) % n
                    if pas == 0:
                        if z > 0: top += h[a, b]; say += 1
                    else:
                        g = taban + z
                        if g > h[a, b]: h[a, b] = g; renk[a, b] = ton + (1 - ton * 2) * _h(t, 7, s + 3); kim[a, b] = _h(t, 9, s + 4)
            if pas == 0:
                if say == 0: break
                taban = top / say - gom * r

@nb.njit(cache=True)
def cizgi(h, renk, px, L, s):
    """ince çubuklar (iğne, sap, dal): x, y (piksel), boy (m), kalınlık (m), açı, eğrilik, kot (m), parlaklık, uç yüksekliği"""
    n = h.shape[0]
    for t in range(len(L)):
        x, y, boy, kal, ac, eg, kot, ton, uc = L[t]; N = int(boy / px * 1.4) + 2; r = kal / px * .5; R = int(r + 1.2)
        for k in range(N):
            f = k / (N - 1); a = ac + eg * (f - .3); x += math.cos(a) * boy / px / N; y += math.sin(a) * boy / px / N; rr = r * (1 - .55 * f); z = kot + uc * math.sin(f * 2.4)
            for i in range(-R, R + 1):
                for j in range(-R, R + 1):
                    e = math.sqrt((math.floor(x) + j + .5 - x) ** 2 + (math.floor(y) + i + .5 - y) ** 2)
                    if e > rr + .5: continue
                    w = min(rr + .5 - e, 1.); p = int(math.floor(y) + i) % n; q = int(math.floor(x) + j) % n; g = z + kal * .5 * math.sqrt(max(1 - (e / (rr + .5)) ** 2, 0.))
                    if g > h[p, q]: h[p, q] += (g - h[p, q]) * w; renk[p, q] += (ton - renk[p, q]) * w

def yaz(ad, h, luma, L, n=1024, egim=1., oyuk=None, oyuk_k=1., bilgi=''):
    """h (m), luma 0-1 (doğrusal yansıtma payı): küçült, normal ve oyuk pişir, dört düzlemli gri png yaz"""
    from PIL import Image
    N = h.shape[0]; k = N // n; px = L / N; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px) * egim; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px) * egim; z = 1 / np.sqrt(1 + gx * gx + gy * gy); nx, ny = -gx * z, -gy * z
    a = ao_h(h.astype('f4'), px) if oyuk is None else oyuk; a = np.clip(1 - (1 - a) * oyuk_k, 0, 1)
    kuc = lambda q: q.reshape(n, k, n, k).mean((1, 3)) if k > 1 else q
    s = .75 if ad == 'duvar' else 1.; f = lambda q, g: gaussian_filter(q, g * s, mode='wrap'); p = [f(np.clip(kuc(luma), 0, 1) ** (1 / 2.2), .38), f(kuc(nx), .55) * .5 + .5, f(kuc(ny), .55) * .5 + .5, f(kuc(a), .55)];  # hafif yumuşatma: gözle görülmez, inen boyu dörtte bir küçültür
    im = np.concatenate([np.concatenate(p[:2], 1), np.concatenate(p[2:], 1)], 0); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('u1')).save(f'{VERI}/arazi_doku_{ad}.png')
    # göz denetimi: güneşli önizleme, 2 x 2 döşenmiş
    g = np.array([.62, -.52, .42]); g /= np.linalg.norm(g); l = np.clip(kuc(nx) * g[0] + kuc(ny) * g[1] + kuc(z) * g[2], 0, 1); c = kuc(luma) * (l * 2.6 + .55 * kuc(a) ** 1.5); c = c / (1 + .35 * c); o = (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype('u1'); Image.fromarray(np.tile(o, (2, 2))).resize((1024, 1024), Image.LANCZOS).save(f'{CALISMA}/doku_{ad}.png'); Image.fromarray(o).save(f'{CALISMA}/doku_{ad}_1.png'); print(ad, 'luma', round(float(luma.mean()), 3), 'eğim', round(float(np.hypot(gx, gy).mean()), 3), 'oyuk', round(float(a.mean()), 3), bilgi, flush=True)

# ---------------- katmanlar: her biri (h [m], luma, L [m], ek) döndürür ----------------
def kabuklar(n, h, L, s, adet, boy, kalin, r, sert=1.):
    """soyulma kabukları: eğri kenarlı ince levhalar ekler / söker. boy: (en az, en çok) metre"""
    px = L / n; y, x = np.mgrid[0:n, 0:n].astype('f4'); iz = np.zeros((n, n), 'f4')
    for k in range(adet):
        cx, cy = r.random(2) * n; b = r.uniform(*boy) / px; o = r.uniform(.7, 1.9); a = r.normal(0, .35); dx = (x - cx + n / 2) % n - n / 2; dy = (y - cy + n / 2) % n - n / 2; u = (dx * math.cos(a) + dy * math.sin(a)) / b; v = (-dx * math.sin(a) + dy * math.cos(a)) / (b * o)
        m = (np.abs(u) < 1.3) & (np.abs(v) < 1.3)
        if not m.any(): continue
        g = pn_k[k % len(pn_k)]; g = np.roll(g, (int(cx) % n, int(cy) % n), (0, 1)); us = r.uniform(1.6, 3.4); e = (np.abs(u) ** us + np.abs(v) ** us) ** (1 / us) + g * .22 + np.maximum(-v, 0) * .1; t = r.uniform(*kalin); w = 1 - smooth(1 - .02 * sert - 1.2 / b, 1, e)
        if r.random() < .55: h += w * t * (.75 + .5 * u * r.uniform(-1, 1) + .35 * v)
        else: h -= w * t * (.8 + .35 * v); iz = np.maximum(iz, w * r.uniform(.3, 1))
    return iz
def catlak(n, L, s, fx, fy, en, r, warp=.03):
    """uzun dikey çatlaklar: karo boyunca süren kıvrımlı çizgiler; şerit kimliği ve çizgiye uzaklık (m)"""
    x = (np.arange(n) + .5) / n; X = np.tile(x, (n, 1)).astype('f4'); w = pn(n, 2, 1, s, 3) * warp + pn(n, 3, 14, s + 5, 3) * warp * .16; b = np.sort((np.arange(fx) + r.uniform(-.32, .32, fx)) / fx); u = (X + w) % 1; d = np.full((n, n), 9., 'f4'); k = np.zeros((n, n), 'i4')
    for i, q in enumerate(b): e = (u - q + .5) % 1 - .5; d = np.minimum(d, np.abs(e)); k += (u > q)
    return d * L, k % fx
pn_k = []
def _pnk(n): 
    if not pn_k or pn_k[0].shape[0] != n: pn_k[:] = [pn(n, 7, 7, 900 + i, 4) for i in range(5)]

def levhalar(n, fx, fy, s, wx, wy, kal, mask=1.):
    """eklemlerin böldüğü çokgen levhalar: hücre başına derinlik ve eğiklik; kenarları düz, köşeleri kırık. Döner: yükseklik, taze yüz payı"""
    F1, F2, C, X, Y = hucre(n, fx, fy, s, wx, wy, .85); e = smooth(0, .035, F2); q = (C * 37.7) % 1; p = (C * 91.3) % 1; h = (C - .5) * .8 + (X * (q - .5) + Y * (p - .5)) * .9; return h * kal * mask, ((q > .72) * e).astype('f4'), np.exp(-(F2 / .028) ** 2)
def k_duvar(n):
    L = 44.; px = L / n; r = np.random.default_rng(4); _pnk(n); wx = pn(n, 3, 2, 1, 4) * .022; wy = pn(n, 3, 3, 2, 4) * .022; wi = pn(n, 24, 24, 5, 4) * .005; h = pn(n, 2, 2, 3, 3) * .34
    # dik eklemler: şeritler farklı derinlikte durur (dihedral köşeler); çatlak yer yer kapanır
    d1, k1 = catlak(n, L, 10, 3, 1, 0, r, .028); of = np.array([-.42, .50, -.05]); h += gaussian_filter(of[k1], 1.1, mode='wrap'); a1 = smooth(-.15, .30, pn(n, 2, 4, 24, 3)); d2, k2 = catlak(n, L, 20, 5, 1, 0, r, .035); m2 = smooth(.08, .42, pn(n, 2, 3, 22, 3)); h += gaussian_filter(r.uniform(-.22, .22, 5)[k2], 1., mode='wrap') * m2
    kir = smooth(-.15, .45, pn(n, 3, 2, 71, 4) + .25 * pn(n, 7, 7, 72, 2))  # kırıklı bölgeler
    P1, z1, e1 = levhalar(n, 6, 4, 91, wx * 1.2 + wi, wy * 1.2 + wi, .60); P2, z2, e2 = levhalar(n, 14, 10, 92, wx + wi, wy - wi, .34, .30 + .70 * kir); P3, z3, e3 = levhalar(n, 40, 26, 93, wx - wi, wy + wi, .11, .08 + .92 * kir); h += P1 + P2 + P3
    A, C1 = yuzler(n, 11, 7, 81, wx * 1.4 + wi, wy * 1.4 + wi); h += A * (.16 + .50 * kir); B, C2 = yuzler(n, 27, 17, 82, wx + wi, wy - wi); h += B * (.03 + .30 * kir); D, C3 = yuzler(n, 71, 53, 83, wx - wi, wy + wi); h += D * (.012 + .085 * kir)
    c1 = np.exp(-(d1 / (.05 + .16 * a1)) ** 2) * a1; c2 = np.exp(-(d2 / .09) ** 2) * m2; c3 = e1 * smooth(-.2, .3, pn(n, 4, 4, 94, 3)) * .5 + e2 * kir * .5 + e3 * kir * .35; h -= c1 * .55 + c2 * .22 + c3 * .07; iz = np.maximum(z1 * .8, np.maximum(z2 * kir * .8, z3 * kir * .6))
    h += pn(n, 34, 34, 50, 5, .62) * .030 + pn(n, 150, 150, 51, 3, .6) * .008 - np.maximum(pn(n, 80, 80, 52, 2) - .1, 0) ** 2 * .05
    # parlaklık: iri lekeler, taze sökük yerler açık, su izleri koyu, liken lekeleri
    sf = np.zeros((n, n), 'f4'); sut = pn(n, 17, 1, 60, 3, .55, pn(n, 3, 4, 61, 3) * .012, sf); us = smooth(.0, .85, sut + .85 * pn(n, 4, 2, 62, 4)); lek = pn(n, 3, 3, 63, 5, .6); bn = smooth(.25, .8, pn(n, 50, 50, 64, 4, .7) + .7 * lek)
    l = .33 + .060 * lek + .035 * pn(n, 17, 17, 65, 5, .65) + .020 * pn(n, 220, 220, 66, 2, .8) + .05 * (C1 - .5) + .05 * (C2 - .5) * kir + .035 * (C3 - .5) * kir; l *= 1 + .18 * iz; l *= 1 - .40 * us * (1 - .45 * iz); l *= 1 - .20 * bn; l *= 1 - .55 * np.clip(c1 + c2 * .8 + c3 * .5, 0, 1); return h, l, L, dict(egim=1.)
def k_kaya(n):
    L = 9.; r = np.random.default_rng(7); _pnk(n); wx = pn(n, 4, 4, 101, 4) * .02; wy = pn(n, 4, 4, 102, 4) * .02; wi = pn(n, 30, 30, 105, 3) * .004; h = pn(n, 3, 3, 103, 4) * .10; kir = smooth(-.1, .5, pn(n, 3, 3, 107, 4) + .3 * pn(n, 9, 9, 108, 2))
    A, C1 = yuzler(n, 6, 5, 111, wx * 1.5 + wi, wy * 1.5 + wi); h += A * (.045 + .13 * kir); B, C2 = yuzler(n, 17, 14, 112, wx + wi, wy - wi); h += B * (.010 + .055 * kir); D, C3 = yuzler(n, 47, 41, 113, wx - wi, wy + wi); h += D * (.002 + .016 * kir)
    iz = kabuklar(n, h, L, 5, 16, (.45, 1.6), (.012, .05), r); iz = np.maximum(iz, kabuklar(n, h, L, 6, 34, (.12, .5), (.004, .018), r) * .6); d1, k1 = catlak(n, L, 110, 2, 1, 0, r, .16); a1 = smooth(-.3, .35, pn(n, 2, 4, 114, 3)); c1 = np.exp(-(d1 / (.006 + .022 * a1)) ** 2) * a1; h -= c1 * .06; h += gaussian_filter(np.array([-.02, .025])[k1], 1., mode='wrap')
    kum = pn(n, 256, 256, 130, 3, .8); h += kum * .0030 + pn(n, 64, 64, 131, 5, .66) * .0085 - np.maximum(pn(n, 46, 46, 132, 3) - .2, 0) * .024
    lm = pn(n, 4, 4, 140, 3); lik = np.zeros((n, n), 'f4')
    for i, (f, es, si) in enumerate(((9, .80, .34), (21, .74, .30), (48, .72, .30), (110, .70, .30))): A1, _, E, _, _ = hucre(n, f, f, 141 + i * 5, wx + wi * 2, wy - wi * 2); lik = np.maximum(lik, smooth(si, si * .55, A1 + .22 * pn(n, 90, 90, 142 + i * 5, 3)) * (E + .35 * lm > es) * (.5 + .5 * E))
    tane = gaussian_filter(r.random((n // 2, n // 2)).repeat(2, 0).repeat(2, 1), .7, mode='wrap'); l = .34 + .055 * pn(n, 3, 3, 150, 5, .6) + .035 * pn(n, 20, 20, 151, 4) + (tane - .5) * .15 + .02 * kum + .05 * (C1 - .5) + .05 * (C2 - .5) * kir; l *= 1 + .16 * iz; l *= 1 - .6 * c1; l *= 1 - .34 * lik; h += lik * .0015 * (1 + kum); return h, l, L, dict(egim=1.)
def k_moloz(n):
    L = 11.; px = L / n; r = np.random.default_rng(11); h = (pn(n, 3, 3, 201, 3) * .16).astype('f8'); renk = np.full((n, n), .30); kim = np.zeros((n, n))
    for i, (ad, a, b, dz) in enumerate(((5200, .03, .07, 7), (2300, .06, .14, 8), (620, .13, .28, 9), (150, .27, .52, 10), (30, .5, .92, 11), (900, .03, .08, 7))):
        q = np.stack([r.random(ad) * n, r.random(ad) * n, r.uniform(a, b, ad), r.uniform(.45, .95, ad), r.uniform(1, 1.7, ad), r.random(ad) * 6.283], 1); tas_dok(h, renk, kim, px, q, dz, 300 + i * 17, (.06, .1, .22, .32, .40, .06)[i], .08)
    h += pn(n, 60, 60, 210, 4, .6) * .008 + pn(n, 200, 200, 211, 2) * .003; l = .30 * (.50 + 1.0 * renk) + .022 * pn(n, 180, 180, 212, 3) + .018 * pn(n, 25, 25, 213, 3); return h.astype('f4'), l.astype('f4'), L, dict(egim=.85)
def k_orman(n):
    L = 7.; px = L / n; r = np.random.default_rng(21); h = (pn(n, 3, 3, 301, 4) * .06 + pn(n, 24, 24, 302, 4, .6) * .010).astype('f8'); renk = .30 + .10 * pn(n, 30, 30, 303, 4).astype('f8'); kim = np.zeros((n, n)); yos = smooth(.1, .45, pn(n, 3, 3, 304, 4)); h += yos * (.02 + .012 * pn(n, 90, 90, 305, 3)); renk = renk * (1 - yos) + yos * (.34 + .12 * pn(n, 110, 110, 306, 2))
    q = np.stack([r.random(60) * n, r.random(60) * n, r.uniform(.04, .16, 60), r.uniform(.5, .9, 60), r.uniform(1, 1.5, 60), r.random(60) * 6.283], 1); tas_dok(h, renk, kim, px, q, 9, 330, .4, .25); taban = gaussian_filter(h, 6, mode='wrap')
    M = 42000; x = r.random(M) * n; y = r.random(M) * n; yon = pn(n, 5, 5, 310, 2) * 5; kot = taban[y.astype(int), x.astype(int)] + r.uniform(-.004, .012, M); yo = yos[y.astype(int), x.astype(int)]; say = r.random(M) > yo * .75
    Lz = np.stack([x, y, r.uniform(.05, .13, M), r.uniform(.0035, .006, M), yon[y.astype(int), x.astype(int)] + r.normal(0, 1.1, M), r.normal(0, .35, M), kot, np.clip(r.normal(.58, .17, M), .15, 1), r.uniform(0, .008, M)], 1)[say]; cizgi(h, renk, px, Lz, 1)
    D = 130; x = r.random(D) * n; y = r.random(D) * n; cizgi(h, renk, px, np.stack([x, y, r.uniform(.15, .7, D), r.uniform(.008, .022, D), r.random(D) * 6.28, r.normal(0, .5, D), taban[y.astype(int), x.astype(int)] + .008, r.uniform(.25, .75, D), r.uniform(0, .015, D)], 1), 2)
    q = np.stack([r.random(46) * n, r.random(46) * n, r.uniform(.022, .034, 46), r.uniform(.8, 1, 46), r.uniform(1.3, 1.8, 46), r.random(46) * 6.283], 1); tas_dok(h, renk, kim, px, q, 12, 350, .1, .35)
    return h.astype('f4'), (.035 + .36 * np.clip(renk, 0, 1.2) ** 1.25).astype('f4'), L, dict(egim=.8)
def k_ot(n):
    L = 7.; px = L / n; r = np.random.default_rng(31); h = (pn(n, 3, 3, 401, 4) * .06).astype('f8'); renk = np.full((n, n), .10); top = h.copy(); K = 520; kx, ky = r.random(K) * n, r.random(K) * n; kb = r.uniform(.5, 1.25, K); kt = np.clip(r.normal(.55, .15, K), .2, .95)
    for tur in range(3):
        M = 26000; k = r.integers(0, K, M); s = r.normal(0, .06, (M, 2)) / px * kb[k][:, None]; x = kx[k] + s[:, 0]; y = ky[k] + s[:, 1]; a = np.arctan2(s[:, 1], s[:, 0]) + r.normal(.5, .55, M); kot = top[(y.astype(int)) % n, (x.astype(int)) % n] + tur * .035 * kb[k] + r.uniform(0, .03, M)
        cizgi(h, renk, px, np.stack([x, y, r.uniform(.14, .38, M) * kb[k], r.uniform(.0045, .008, M), a, r.normal(0, .8, M), kot, np.clip(kt[k] + r.normal(0, .15, M) + .1 * (tur - 1), .05, 1), r.uniform(.02, .10, M) * kb[k]], 1), 3)
    return h.astype('f4'), (.05 + .36 * np.clip(renk, 0, 1.1)).astype('f4'), L, dict(egim=.45)
def k_kum(n):
    L = 8.; px = L / n; r = np.random.default_rng(41); h = (pn(n, 3, 3, 501, 4) * .05 + pn(n, 5, 13, 502, 2, .5, pn(n, 3, 3, 503, 2) * .05, pn(n, 3, 3, 504, 2) * .05) * .006).astype('f8'); renk = np.full((n, n), .5); kim = np.zeros((n, n)); yer = pn(n, 3, 3, 505, 3); kum = pn(n, 256, 256, 506, 2, .8)
    def sec(ad, es): 
        x, y = r.random(ad * 4) * n, r.random(ad * 4) * n; m = yer[y.astype(int), x.astype(int)] + r.normal(0, .18, ad * 4) > es; return x[m][:ad], y[m][:ad]
    for i, (ad, a, b, es, gm) in enumerate(((60, .09, .22, .12, .22), (620, .04, .09, .05, .18), (5200, .016, .040, -.05, .14), (17000, .007, .016, -.25, .08))):
        x, y = sec(ad, es); ad = len(x); tas_dok(h, renk, kim, px, np.stack([x, y, r.uniform(a, b, ad), r.uniform(.45, .8, ad), r.uniform(1, 1.6, ad), r.random(ad) * 6.283], 1), 18, 520 + i * 17, gm, .02)
    h = gaussian_filter(h, .9, mode='wrap') + kum * .0022 + pn(n, 40, 40, 507, 4, .6) * .004; return h.astype('f4'), (.30 * (.42 + 1.16 * renk) * (1 + .16 * kum) + .02 * pn(n, 6, 6, 510, 3)).astype('f4'), L, dict(egim=.9)
YARI_BOY = {'orman', 'ot', 'kum'}  # üstü otla, iğneyle örtülen katmanlar yarı çözünürlükte iner (tarayıcı büyütür)
KATMAN = dict(duvar=k_duvar, kaya=k_kaya, moloz=k_moloz, orman=k_orman, ot=k_ot, kum=k_kum)
if __name__ == '__main__':
    nb.set_num_threads(3); tas = '--taslak' in sys.argv; ad = [a for a in sys.argv[1:] if not a.startswith('-')] or list(KATMAN)
    for a in ad: t = time.time(); h, l, L, ek = KATMAN[a](1024 if tas else 2048); yaz(a, h, l, L, 512 if tas or a in YARI_BOY else 1024, bilgi=f'karo {L} m, {time.time() - t:.0f} s', **ek)
