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
        top = 0.; say = 0; mx = -1e9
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
    p = [np.clip(kuc(luma), 0, 1) ** (1 / 2.2), kuc(nx) * .5 + .5, kuc(ny) * .5 + .5, kuc(a)]; im = np.concatenate([np.concatenate(p[:2], 1), np.concatenate(p[2:], 1)], 0); Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype('u1')).save(f'{VERI}/arazi_doku_{ad}.png')
    # göz denetimi: güneşli önizleme, 2 x 2 döşenmiş
    g = np.array([.55, -.45, .55]); g /= np.linalg.norm(g); l = np.clip(kuc(nx) * g[0] + kuc(ny) * g[1] + kuc(z) * g[2], 0, 1); c = kuc(luma) * (l * 2.2 + .5 * kuc(a)); c = c / (1 + .35 * c); o = (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype('u1'); Image.fromarray(np.tile(o, (2, 2))).resize((1024, 1024), Image.LANCZOS).save(f'{CALISMA}/doku_{ad}.png'); Image.fromarray(o).save(f'{CALISMA}/doku_{ad}_1.png'); print(ad, 'luma', round(float(luma.mean()), 3), 'eğim', round(float(np.hypot(gx, gy).mean()), 3), 'oyuk', round(float(a.mean()), 3), bilgi, flush=True)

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

def k_duvar(n):
    L = 44.; px = L / n; r = np.random.default_rng(4); _pnk(n); wx = pn(n, 3, 3, 1, 4) * .02; wy = pn(n, 3, 3, 2, 4) * .02
    h = pn(n, 2, 2, 3, 3) * .30 + pn(n, 9, 5, 4, 3) * .07
    d1, k1 = catlak(n, L, 10, 5, 1, 0, r, .035); of = r.uniform(-.28, .28, 5); h += gaussian_filter(of[k1], .8, mode='wrap')  # dihedral basamaklar
    d2, k2 = catlak(n, L, 20, 11, 1, 0, r, .05); m2 = smooth(-.1, .3, pn(n, 2, 3, 22, 2)); h += gaussian_filter(r.uniform(-.08, .08, 11)[k2], .8, mode='wrap') * m2
    iz = kabuklar(n, h, L, 5, 34, (2.2, 6.5), (.10, .38), r); iz = np.maximum(iz, kabuklar(n, h, L, 6, 90, (.7, 2.2), (.03, .14), r) * .7)
    # kısa eğik ve yatay çatlaklar
    F1, F2, C, _, _ = hucre(n, 7, 5, 31, wx * 2.2, wy * 2.2); m3 = smooth(.02, .3, pn(n, 3, 4, 33, 3)); h += (C - .5) * .16 * m3; yat = np.exp(-(F2 * L / 7 / .10) ** 2) * m3
    G1, G2, D, _, _ = hucre(n, 26, 17, 41, wx, wy); m4 = smooth(.1, .42, pn(n, 4, 5, 43, 3)); h += (D - .5) * .055 * m4; ince = np.exp(-(G2 * L / 26 / .045) ** 2) * m4
    c1 = np.exp(-(d1 / .13) ** 2) * (.45 + .55 * smooth(-.3, .3, pn(n, 2, 6, 24, 2))); c2 = np.exp(-(d2 / .07) ** 2) * m2; h -= c1 * .42 + c2 * .2 + yat * .14 + ince * .05
    h += pn(n, 40, 40, 50, 5, .6) * .022 + pn(n, 150, 150, 51, 3, .6) * .006 - np.maximum(pn(n, 90, 90, 52, 2), 0) ** 2 * .02
    # parlaklık: iri lekeler, taze sökük yerler açık, su izleri koyu, liken benekleri
    sut = pn(n, 46, 1, 60, 3, .6, pn(n, 4, 6, 61, 2) * .006, None if False else np.zeros((n, n), 'f4')); us = smooth(.05, .55, sut + .55 * pn(n, 5, 2, 62, 2)); lek = pn(n, 3, 3, 63, 4); bn = smooth(.35, .75, pn(n, 60, 60, 64, 3, .7) + .4 * lek)
    l = .33 + .055 * lek + .03 * pn(n, 14, 14, 65, 4) + .022 * pn(n, 200, 200, 66, 2, .8); l *= 1 + .16 * iz; l *= 1 - .50 * us * (1 - .5 * iz); l *= 1 - .22 * bn; l *= 1 - .5 * np.clip(c1 + c2 * .8 + yat * .7 + ince * .5, 0, 1); return h, l, L, dict(egim=1.)
def k_kaya(n):
    L = 9.; r = np.random.default_rng(7); _pnk(n); wx = pn(n, 4, 4, 101, 4) * .025; wy = pn(n, 4, 4, 102, 4) * .025; h = pn(n, 3, 3, 103, 4) * .10 + pn(n, 11, 11, 104, 3) * .018
    iz = kabuklar(n, h, L, 5, 26, (.45, 1.5), (.008, .045), r); iz = np.maximum(iz, kabuklar(n, h, L, 6, 80, (.12, .5), (.004, .016), r) * .6); F1, F2, C, _, _ = hucre(n, 4, 3, 111, wx * 2, wy * 2); m = smooth(-.25, .15, pn(n, 2, 2, 113, 2)); c1 = np.exp(-(F2 * L / 4 / .016) ** 2) * m; h += (C - .5) * .05 * m - c1 * .05
    G1, G2, D, _, _ = hucre(n, 17, 13, 121, wx, wy); m4 = smooth(.0, .35, pn(n, 3, 3, 123, 3)); c2 = np.exp(-(G2 * L / 17 / .010) ** 2) * m4; h += (D - .5) * .012 * m4 - c2 * .014
    kum = pn(n, 256, 256, 130, 3, .8); h += kum * .0026 + pn(n, 70, 70, 131, 4, .65) * .0062 - np.maximum(pn(n, 46, 46, 132, 3) - .25, 0) * .02
    A1, A2, E, _, _ = hucre(n, 13, 13, 141, wx, wy); lik = smooth(.30, .22, A1 + pn(n, 60, 60, 142, 3) * .12) * (E > .62); B1, _, E2, _, _ = hucre(n, 37, 37, 143, wx, wy); lik2 = smooth(.34, .22, B1 + pn(n, 120, 120, 144, 2) * .14) * (E2 > .72)
    tane = r.random((n // 2, n // 2)).repeat(2, 0).repeat(2, 1); tane = gaussian_filter(tane, .7, mode='wrap'); l = .34 + .05 * pn(n, 3, 3, 150, 4) + .03 * pn(n, 20, 20, 151, 4) + (tane - .5) * .16 + .02 * kum; l *= 1 + .14 * iz; l *= 1 - .55 * c1 - .4 * c2; l = l * (1 - .38 * lik) + lik2 * .05 * (1 - lik); h += lik * .0015 * (1 + kum); return h, l, L, dict(egim=1.)
def k_moloz(n):
    L = 11.; px = L / n; r = np.random.default_rng(11); h = (pn(n, 3, 3, 201, 3) * .16).astype('f8'); renk = np.full((n, n), .30); kim = np.zeros((n, n))
    for i, (ad, a, b, dz) in enumerate(((26, .55, .95, 11), (110, .26, .55, 10), (520, .12, .27, 9), (2600, .05, .12, 8), (9000, .022, .05, 7))):
        q = np.stack([r.random(ad) * n, r.random(ad) * n, r.uniform(a, b, ad), r.uniform(.45, .95, ad), r.uniform(1, 1.7, ad), r.random(ad) * 6.283], 1); tas_dok(h, renk, kim, px, q, dz, 300 + i * 17, .34 if i < 2 else .2, .28)
    h += pn(n, 60, 60, 210, 4, .6) * .008 + pn(n, 200, 200, 211, 2) * .003; l = .30 * (.62 + .76 * renk) + .02 * pn(n, 180, 180, 212, 3) + .018 * pn(n, 25, 25, 213, 3); return h.astype('f4'), l.astype('f4'), L, dict(egim=.85)
def k_orman(n):
    L = 7.; px = L / n; r = np.random.default_rng(21); h = (pn(n, 3, 3, 301, 4) * .06 + pn(n, 24, 24, 302, 4, .6) * .010).astype('f8'); renk = .30 + .10 * pn(n, 30, 30, 303, 4).astype('f8'); kim = np.zeros((n, n)); yos = smooth(.1, .45, pn(n, 3, 3, 304, 4)); h += yos * (.02 + .012 * pn(n, 90, 90, 305, 3)); renk = renk * (1 - yos) + yos * (.34 + .12 * pn(n, 110, 110, 306, 2))
    q = np.stack([r.random(60) * n, r.random(60) * n, r.uniform(.04, .16, 60), r.uniform(.5, .9, 60), r.uniform(1, 1.5, 60), r.random(60) * 6.283], 1); tas_dok(h, renk, kim, px, q, 9, 330, .4, .25); taban = gaussian_filter(h, 6, mode='wrap')
    M = 42000; x = r.random(M) * n; y = r.random(M) * n; yon = pn(n, 5, 5, 310, 2) * 5; kot = taban[y.astype(int), x.astype(int)] + r.uniform(-.004, .012, M); yo = yos[y.astype(int), x.astype(int)]; say = r.random(M) > yo * .75
    Lz = np.stack([x, y, r.uniform(.05, .13, M), r.uniform(.0035, .006, M), yon[y.astype(int), x.astype(int)] + r.normal(0, 1.1, M), r.normal(0, .35, M), kot, np.clip(r.normal(.58, .17, M), .15, 1), r.uniform(0, .008, M)], 1)[say]; cizgi(h, renk, px, Lz, 1)
    D = 130; x = r.random(D) * n; y = r.random(D) * n; cizgi(h, renk, px, np.stack([x, y, r.uniform(.15, .7, D), r.uniform(.008, .022, D), r.random(D) * 6.28, r.normal(0, .5, D), taban[y.astype(int), x.astype(int)] + .008, r.uniform(.25, .75, D), r.uniform(0, .015, D)], 1), 2)
    q = np.stack([r.random(46) * n, r.random(46) * n, r.uniform(.022, .034, 46), r.uniform(.8, 1, 46), r.uniform(1.3, 1.8, 46), r.random(46) * 6.283], 1); tas_dok(h, renk, kim, px, q, 12, 350, .1, .35)
    return h.astype('f4'), (.055 + .30 * np.clip(renk, 0, 1.2)).astype('f4'), L, dict(egim=.8)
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
    for i, (ad, a, b, es, gm) in enumerate(((46, .10, .24, .1, .62), (420, .045, .10, .02, .55), (3600, .018, .045, -.08, .5), (15000, .008, .018, -.3, .45))):
        x, y = sec(ad, es); ad = len(x); tas_dok(h, renk, kim, px, np.stack([x, y, r.uniform(a, b, ad), r.uniform(.45, .8, ad), r.uniform(1, 1.6, ad), r.random(ad) * 6.283], 1), 18, 520 + i * 17, gm, .12)
    h = gaussian_filter(h, 1.1, mode='wrap') + kum * .0016; return h.astype('f4'), (.30 * (.55 + .9 * renk) * (1 + .10 * kum) + .02 * pn(n, 6, 6, 510, 3)).astype('f4'), L, dict(egim=.9)
KATMAN = dict(duvar=k_duvar, kaya=k_kaya, moloz=k_moloz, orman=k_orman, ot=k_ot, kum=k_kum)
if __name__ == '__main__':
    nb.set_num_threads(3); tas = '--taslak' in sys.argv; ad = [a for a in sys.argv[1:] if not a.startswith('-')] or list(KATMAN)
    for a in ad: t = time.time(); h, l, L, ek = KATMAN[a](1024 if tas else 2048); yaz(a, h, l, L, 512 if tas else 1024, bilgi=f'karo {L} m, {time.time() - t:.0f} s', **ek)
