"""Karlı haritanın zemin dokuları (biçim ve araçlar doku.py'den). Kullanım: python doku_karli.py [kar_duvar buz_kaya kar kar_iri buz kar_moloz] [--taslak]   Çıktı: veri/arazi_doku_<ad>.png
kar_duvar  katmanlı kireçtaşı duvar: basamak basamak tabakalar, dik eklemler, eksik bloklar (36 m)      buz_kaya  yakın kaya: ince tabakalı killi şist, çatlakları buz dolu (9 m)
kar        rüzgârın sıkıştırdığı kar: sastrugi sırtları, kabuk basamakları, ince kırışık (12 m; rüzgâr resmin sağına)      kar_iri  uzaktan okunan kar: yığıntılar, rüzgâr olukları (56 m)
buz        şelale buzu: yan yana sütunlar, saçaklar, kabarcık (8 m; düşey eksen aşağı)      kar_moloz  çığ molozu: kar blokları ve arada taş (10 m)"""
import sys, time
from doku import *
from doku import _pnk, _h

def tabaka(n, L, s, kalin, genlik, en, wu, wv, fay=.0):
    """yatay tabakalar ve dik eklemler. kalin: (en ince, en kalın) m; genlik: tabakaların giriş çıkışı (m); en: blok eni / tabaka kalınlığı; fay: eklem kolonlarının düşey kayması (m). Döner: h, tabaka rastgelesi, blok rastgelesi, ekleme uzaklık (m), sınıra uzaklık (m), sert mi"""
    r = np.random.default_rng(s); b = [0.]
    while b[-1] < L: k = kalin[0] * (kalin[1] / kalin[0]) ** (r.random() ** 1.1); b.append(b[-1] + (k if r.random() < .72 else k * .35))
    b = np.array(b) * L / b[-1]; m = len(b) - 1; x = ((np.arange(n) + .5) / n * L).astype('f4'); X, Y = np.meshgrid(x, x); X = X + wu; Y = (Y + wv)
    if fay: kn = max(2, int(L / 5.5)); q = X / L * kn + 1.2 * pn(n, 3, 2, s + 5, 3); kc = np.floor(q).astype(int) % kn; Y = Y + bul((r.random(kn) - .5)[kc] * fay * 2, .8)
    Y = Y % L; i = np.clip(np.searchsorted(b, Y.ravel(), 'right').reshape(n, n) - 1, 0, m - 1); t = b[1:] - b[:-1]; T = t[i]; f = (Y - b[i]) / T; sert = r.random(m); p = (sert - .5) * 2 * genlik * np.clip(t / kalin[1] * 2.2, .35, 1.25)
    N = np.maximum(2, np.round(L / (t * en * r.uniform(.8, 1.7, m)))).astype(int); of = r.random(m); q = X / L * N[i] + of[i] * 7 + .22 * pn(n, 9, 9, s + 6, 3); j = np.floor(q); u = q - j; j = j.astype(int) % N[i]; w = L / N[i]; tablo = np.random.default_rng(s + 1).random((m, 1024, 4)).astype('f4'); R = tablo[i, j % 1024]; e = np.minimum(u, 1 - u) * w; dv = np.minimum(f, 1 - f) * T
    h = p[i] + (R[..., 0] - .5) * genlik * .9 + ((R[..., 1] - .5) * (u - .5) + (R[..., 2] - .5) * (f - .5)) * np.minimum(w, T * 2) * .16
    acik = smooth(.74, .95, R[..., 1]).astype('f4'); h = h - genlik * 1.5 * (R[..., 3] < .13) - np.clip(1 - e / (.03 * w + .014), 0, 1) ** 1.4 * genlik * .30 * acik   # eksik blok, eklem oyuğu
    h = h - .30 * genlik * smooth(.20, 0, f) * (T > kalin[0] * 2)   # blokların üst kenarı aşınmış (satır aşağı büyür: f = 0 üst)
    h = h - np.exp(-(dv / (.012 * L / 9)) ** 2) * genlik * .18 * (sert[i] > .45); return h.astype('f4'), sert[i].astype('f4'), R, e, dv, T
def k_kar_duvar(n):
    L = 36.; r = np.random.default_rng(3); _pnk(n); wv = pn(n, 2, 2, 301, 3) * .55 + pn(n, 7, 5, 302, 3) * .16; wu = pn(n, 4, 3, 303, 4) * .9 + pn(n, 24, 24, 304, 3) * .10; kop = pn(n, 38, 22, 309, 3, .6) * .11 + pn(n, 90, 60, 310, 2) * .03; h1, s1, R1, e1, d1, T1 = tabaka(n, L, 31, (.5, 4.6), .56, 2.6, wu * 1.6, wv + kop, .5); ince = smooth(-.10, .30, pn(n, 2, 4, 305, 3) + .6 * (s1 < .42)); h2, s2, R2, e2, d2, T2 = tabaka(n, L, 32, (.16, .9), .13, 3.8, wu * 1.2, wv * 1.05 + kop * .7, .3)
    h = pn(n, 2, 2, 306, 3) * .45 + pn(n, 5, 4, 307, 3) * .16 + h1 + h2 * (.35 + .9 * ince); wx, wy = wu / L * 1.3, wv / L; kir = smooth(-.15, .40, pn(n, 3, 3, 308, 4)); A, C1 = yuzler(n, 9, 8, 311, wx, wy); h += A * (.55 + .80 * kir); B, C2 = yuzler(n, 23, 21, 312, wx, -wy); h += B * (.16 + .46 * kir); D, C3 = yuzler(n, 67, 61, 313, -wx, wy); h += D * (.02 + .085 * kir) * (.5 + .9 * ince)
    dc, k1 = catlak(n, L, 320, 3, 1, 0, r, .085); ac = smooth(-.05, .40, pn(n, 4, 3, 321, 3)); c1 = np.exp(-(dc / (.04 + .10 * ac)) ** 2) * ac; h -= c1 * .30; h += gaussian_filter(r.uniform(-.30, .30, 3)[k1], 1.4, mode='wrap'); h += pn(n, 34, 34, 330, 5, .62) * .024 + pn(n, 170, 170, 331, 3, .6) * .006
    sf = np.zeros((n, n), 'f4'); us = smooth(.25, .95, pn(n, 15, 2, 340, 3, .55, pn(n, 3, 4, 341, 3) * .02, sf) + .6 * pn(n, 4, 3, 342, 3)); lek = pn(n, 3, 3, 343, 5, .6); l = .29 + .10 * (s1 - .5) + .045 * (s2 - .5) * ince + .055 * lek + .03 * pn(n, 19, 19, 344, 5, .65) + .05 * (R1[..., 2] - .5) + .05 * (C1 - .5) + .05 * (C2 - .5) * kir + .02 * pn(n, 220, 220, 345, 2, .8)
    l *= 1 - .34 * us; l *= 1 - .34 * np.clip(c1 + np.exp(-(e1 / .05) ** 2) * .3 * smooth(.74, .95, R1[..., 1]) + np.exp(-(d1 / .035) ** 2) * .3, 0, 1); return h, l, L, dict(egim=1.)
def k_buz_kaya(n):
    L = 9.; r = np.random.default_rng(5); _pnk(n); wv = pn(n, 3, 2, 401, 4) * .20 + pn(n, 13, 9, 402, 3) * .03; wu = pn(n, 5, 4, 403, 4) * .22 + pn(n, 34, 34, 404, 3) * .02; h1, s1, R1, e1, d1, T1 = tabaka(n, L, 41, (.07, .62), .062, 1.5, wu, wv, .10); h2, s2, R2, e2, d2, T2 = tabaka(n, L, 42, (.022, .10), .011, 2.4, wu, wv * 1.1, .0); ince = smooth(-.2, .3, pn(n, 3, 4, 405, 3)); h = pn(n, 3, 3, 406, 4) * .10 + h1 + h2 * ince
    wx, wy = wu / L * 1.2, wv / L; kir = smooth(-.1, .45, pn(n, 3, 3, 407, 4)); A, C1 = yuzler(n, 8, 7, 411, wx, wy); h += A * (.09 + .16 * kir); B, C2 = yuzler(n, 23, 19, 412, wx, -wy); h += B * (.022 + .070 * kir); D, C3 = yuzler(n, 61, 53, 413, -wx, wy); h += D * (.002 + .013 * kir); dc, k1 = catlak(n, L, 420, 3, 1, 0, r, .09); ac = smooth(-.2, .35, pn(n, 3, 4, 421, 3)); c1 = np.exp(-(dc / (.010 + .030 * ac)) ** 2) * ac; h -= c1 * .07
    # buz çatlakları ve eklemleri doldurur: yüzey düzleşir, parlaklık artar
    oy = bul(h, 9) - h; bz = smooth(.006, .030, oy + .010 * pn(n, 6, 6, 430, 4)) * smooth(-.05, .30, pn(n, 3, 3, 431, 4) + .12); h = h + np.maximum(bul(h, 5) - h, 0) * bz * .85; h += (pn(n, 64, 64, 432, 5, .66) * .006 + pn(n, 256, 256, 433, 3, .8) * .0022) * (1 - .8 * bz)
    l = .27 + .08 * (s1 - .5) + .05 * (R1[..., 2] - .5) + .05 * pn(n, 3, 3, 440, 5, .6) + .03 * pn(n, 24, 24, 441, 4) + .05 * (C1 - .5) + .05 * (C2 - .5) * kir + .03 * pn(n, 230, 230, 442, 2, .8); l *= 1 - .5 * np.clip(c1 + np.exp(-(d1 / .012) ** 2) * .25, 0, 1); l = l * (1 - bz * .85) + bz * .85 * (.62 + .10 * pn(n, 40, 40, 443, 4)); return h, l, L, dict(egim=1.)
def sastrugi(n, s, fx, fy, wx, wy, dik=.9):
    """rüzgâra (u ekseni) uzanan keskin burunlu sırtlar: çıkıntı ve kabuk basamakları"""
    a = 1 - np.abs(pn(n, fx, fy, s, 3, .55, wx, wy)) * 1.6; a = np.clip(a, 0, 1) ** 2.2; g = smooth(-.25, .35, pn(n, fx, max(3, fy // 3), s + 7, 3, .5, wx, wy)); a = a * g; return kay(a, a * dik / fx * .55, np.zeros_like(a))
def k_kar(n):
    L = 12.; px = L / n; wx = pn(n, 3, 4, 501, 3) * .030; wy = pn(n, 2, 5, 502, 3) * .022; taban = pn(n, 2, 4, 503, 3, .5, wx, wy) * .10 + pn(n, 4, 11, 504, 2, .5, wx, wy) * .030; bolge = smooth(-.22, .30, pn(n, 2, 3, 505, 3)); s1 = sastrugi(n, 511, 3, 13, wx, wy); s2 = sastrugi(n, 512, 6, 29, wx * 1.2, wy, .8); h = taban + bolge * (s1 * .115 + s2 * .050)
    # kabuk: aşınmış ince tabakalar basamak yapar
    q = h / .026 + .5 * pn(n, 7, 19, 520, 3); k = np.floor(q); f = q - k; h = h * .55 + .45 * .026 * (k + smooth(.0, .34, f)) * 1.0; h = h - .45 * .026 * .5 * pn(n, 7, 19, 520, 3); kr = pn(n, 74, 7, 530, 2, .45, wx + pn(n, 5, 5, 531, 3) * .012, wy); h += (1 - bolge) * np.abs(kr) ** .75 * np.sign(kr) * .0065  # yumuşak karda enine ince kırışık
    ta = pn(n, 200, 200, 540, 3, .75); h += ta * .0016 + pn(n, 40, 60, 541, 3) * .0030; l = .84 + .035 * pn(n, 3, 5, 550, 4) - .05 * smooth(.2, .8, f) * bolge + .016 * ta + .03 * (s1 - .3) * bolge; return h, np.clip(l, 0, .98), L, dict(egim=1.)
def k_kar_iri(n):
    L = 56.; wx = pn(n, 2, 3, 601, 3) * .035; wy = pn(n, 2, 4, 602, 3) * .030; b = pn(n, 2, 3, 603, 3, .5, wx, wy); d = np.clip(pn(n, 3, 7, 604, 3, .5, wx, wy) + .25, 0, 2); d = kay(d, d * .030, np.zeros_like(d)); s1 = sastrugi(n, 611, 6, 23, wx, wy); s2 = sastrugi(n, 612, 13, 61, wx, wy); bolge = smooth(-.15, .30, pn(n, 3, 4, 605, 3)); h = b * .55 + d * .62 + bolge * (s1 * .26 + s2 * .13) + pn(n, 40, 60, 620, 4, .6) * .022
    l = .84 + .04 * b + .03 * bolge * s1 + .015 * pn(n, 120, 120, 621, 3, .7); return h, np.clip(l, 0, .98), L, dict(egim=1.)
def k_buz(n):
    L = 8.; px = L / n; x = (np.arange(n) + .5) / n; X, Y = np.meshgrid(x, x); r = np.random.default_rng(9); w1 = pn(n, 2, 2, 701, 3) * .045 + pn(n, 6, 4, 702, 3) * .010; h = np.zeros((n, n), 'f4'); ton = np.zeros((n, n), 'f4'); dv = np.zeros((n, n), 'f4')
    # yan yana sütunlar: iri, orta; uçları saçak saçak kopar, üst üste binen katlar omuz yapar
    for i, (N, g) in enumerate(((5, .50), (13, .24), (37, .040))):
        b = np.sort((np.arange(N) + r.uniform(-.40, .40, N)) / N); u = (X + w1 * (1 + .5 * i) + pn(n, N // 2 + 2, 3 + i, 710 + i, 2) * .10 / N) % 1; k = np.searchsorted(b, u.ravel(), 'right').reshape(n, n) - 1; a = np.where(k < 0, b[-1] - 1, b[np.maximum(k, 0)]); c = np.where(k < 0, b[0], np.where(k + 1 >= N, b[0] + 1, b[np.minimum(k + 1, N - 1)])); t = (u - a) / (c - a); R = r.random(N)[k % N]; kat = 1 + (R > .5) if i == 0 else 2; boy = (Y * kat + R * 7 + .22 * pn(n, 5, 3, 715 + i, 2)) % 1; uc = .30 + .70 * smooth(1.0, .62, boy) * (.55 + .45 * R) + .25 * smooth(.10, .0, boy); sut = np.clip(1 - np.abs(2 * t - 1) ** 2.4, 0, 1) ** .6; h += sut * g * uc * (.55 + .75 * R); ton += (R - .5) * (.16 - .04 * i); dv += (1 - sut) ** 3 * g
    bog = pn(n, 5, 22, 720, 3, .5, w1, pn(n, 3, 3, 725, 2) * .02); h += np.abs(bog) ** .8 * .055 + pn(n, 14, 40, 721, 2) * .010; h = bul(h, 2.2) + pn(n, 60, 50, 722, 3, .6) * .0016; kab = smooth(.10, .75, pn(n, 4, 6, 723, 5, .62) + .4 * pn(n, 26, 18, 726, 3)); o = olc(h); l = .46 + .20 * (o - .45) + ton * .9 + .26 * kab - .30 * np.clip(dv, 0, .3) + .02 * pn(n, 180, 120, 724, 2, .8); return h, np.clip(l, .05, .97), L, dict(egim=.9)
@nb.njit(cache=True)
def _catlak_ciz(A, P, s):
    """kırık çizgiler: her satır x, y (piksel), açı, uzunluk, kalınlık (piksel), güç, dal sayısı. Gergin buz düz kırılır: uzun doğrular, seyrek keskin köşe, dar açılı dallar"""
    n = A.shape[0]; yig = np.empty((4000, 7)); m = 0
    for q in range(len(P)): yig[m] = P[q]; m += 1
    t = 0
    while m > 0 and t < 6000:
        m -= 1; t += 1; x, y, a, L, kal, guc, dal = yig[m]; gez = 0.; k = 0; dy = a
        while gez < L:
            k += 1; adim = .7; h = _h(t, k, s); f = gez / L; w = kal * (1 - .75 * f) * (.75 + .5 * _h(t, k // 9, s + 1)); g = guc * (1 - .5 * f) * (.55 + .6 * _h(t, k // 14, s + 2))
            if k % 26 == 0: a = dy + (_h(t, k, s + 3) - .5) * .16; dy += (_h(t, k, s + 4) - .5) * .05
            if k % 97 == 0 and _h(t, k, s + 5) < .30: a += (_h(t, k, s + 6) - .5) * 1.0; dy = a
            if dal > 0 and k % 61 == 0 and _h(t, k, s + 7) < .42 and m < 3990: yig[m, 0] = x; yig[m, 1] = y; yig[m, 2] = a + (1 if _h(t, k, s + 8) < .5 else -1) * (.35 + .6 * _h(t, k, s + 9)); yig[m, 3] = (L - gez) * (.25 + .45 * _h(t, k, s + 10)); yig[m, 4] = max(w * .62, .45); yig[m, 5] = guc * .8; yig[m, 6] = dal - 1; m += 1
            x += math.cos(a) * adim; y += math.sin(a) * adim; gez += adim; R = int(w * 2.4 + 1.5); ix = int(math.floor(x)); iy = int(math.floor(y))
            for i in range(-R, R + 1):
                for j in range(-R, R + 1):
                    d = math.hypot(ix + j + .5 - x, iy + i + .5 - y); v = g * math.exp(-(d / max(w, .5)) ** 2); u = (iy + i) % n; z = (ix + j) % n
                    if v > A[u, z]: A[u, z] = v
def k_golbuz(n):
    """göl buzu, veri resmi (js/13k-kar.js KK.Kar.gol; karo 56 m): R çatlaklar, G kabarcık ve kılcal kırık, B rüzgârın serdiği kar örtüsü"""
    r = np.random.default_rng(21); R = np.zeros((n, n), 'f4'); wx, wy = pn(n, 3, 3, 901, 4) * .035, pn(n, 3, 3, 902, 4) * .035; an = [.35, 1.5, 2.45]
    def sec(ad, L, kal, guc, dal): return np.stack([r.random(ad) * n, r.random(ad) * n, np.array([an[i] for i in r.integers(0, 3, ad)]) + r.normal(0, .28, ad) + 3.1416 * (r.random(ad) < .5), r.uniform(*L, ad) * n, r.uniform(*kal, ad), r.uniform(*guc, ad), np.full(ad, float(dal))], 1)
    _catlak_ciz(R, np.concatenate([sec(9, (.8, 1.7), (1.3, 2.4), (.8, 1.), 2), sec(26, (.25, .7), (.7, 1.3), (.5, .85), 1), sec(90, (.05, .22), (.5, .8), (.3, .6), 0)]), 31); R = np.clip(R * (.72 + .55 * pn(n, 90, 90, 961, 3, .7)) + .16 * bul(R, 4) * np.clip(1 + pn(n, 70, 70, 960, 3, .7), 0, 2), 0, 1)
    F1, F2, C, _, _ = hucre(n, 60, 60, 965, wx, wy, .9); ku = smooth(-.05, .35, pn(n, 4, 4, 966, 4)); q = F1 / (.08 + .28 * C); G = np.clip(1 - q ** 2, 0, 1) ** .5 * (C > .42) * ku * .8; F3, F4, C2, _, _ = hucre(n, 150, 150, 967, wx, wy, .9); G = np.maximum(G, np.clip(1 - (F3 / (.08 + .22 * C2)) ** 2, 0, 1) * (C2 > .5) * ku * .7); K2 = np.zeros((n, n), 'f4'); _catlak_ciz(K2, sec(170, (.04, .16), (.45, .7), (.4, .9), 1), 57); G = np.maximum(G, K2 * .7)
    B = .5 + .34 * pn(n, 2, 5, 971, 4, .55, wx * 1.4, wy) + .20 * pn(n, 5, 19, 972, 4, .55, wx, wy) + .10 * sastrugi(n, 973, 6, 31, wx, wy) + .05 * pn(n, 60, 120, 974, 3, .6); return R, np.clip(G, 0, 1), np.clip(B, 0, 1)
def k_kar_moloz(n):
    L = 10.; px = L / n; r = np.random.default_rng(13); h = (pn(n, 3, 3, 801, 3) * .14).astype('f8'); renk = np.full((n, n), .55); kim = np.zeros((n, n)); yer = pn(n, 3, 3, 802, 3)
    for i, (ad, a, b, dz, es) in enumerate(((3000, .05, .12, 9, -.4), (900, .12, .26, 11, -.25), (170, .28, .55, 12, -.1), (36, .55, .95, 13, -.15), (700, .06, .16, 9, -.2))): x, y = r.random(ad * 3) * n, r.random(ad * 3) * n; m = yer[y.astype(int), x.astype(int)] + r.normal(0, .2, ad * 3) > es; x, y = x[m][:ad], y[m][:ad]; ad = len(x); tas_dok(h, renk, kim, px, np.stack([x, y, r.uniform(a, b, ad), r.uniform(.5, .9, ad), r.uniform(1, 1.5, ad), r.random(ad) * 6.283], 1), dz, 810 + i * 17, .28, .10)
    h = h.astype('f4'); tas = (kim > .90); hs = bul(h, 7); do = np.maximum(hs - h, 0) * .75; h2 = h + do; h2 = np.where(tas, h2, bul(h2, 1.6)) + pn(n, 60, 60, 830, 4, .6) * .006; l = .80 + .10 * (renk - .5) + .02 * pn(n, 90, 90, 831, 3, .7); l = np.where(tas & (do < .012), .20 + .16 * renk, l); return h2.astype('f4'), np.clip(l, .03, .97).astype('f4'), L, dict(egim=.95)
KARLI = dict(kar_duvar=k_kar_duvar, buz_kaya=k_buz_kaya, kar=k_kar, kar_iri=k_kar_iri, buz=k_buz, kar_moloz=k_kar_moloz); YARIM = {'kar_iri', 'buz', 'kar_moloz'}
if __name__ == '__main__':
    nb.set_num_threads(2); tas = '--taslak' in sys.argv
    if 'golbuz' in sys.argv or len([a for a in sys.argv[1:] if not a.startswith('-')]) == 0:
        from PIL import Image
        q = np.stack(k_golbuz(1024), -1); Image.fromarray((q * 255 + .5).astype('u1')).save(f'{VERI}/su_buz.png'); print('su_buz', q.mean((0, 1)))
    for a in [a for a in sys.argv[1:] if not a.startswith('-') and a != 'golbuz'] or ([] if 'golbuz' in sys.argv else list(KARLI)): t = time.time(); h, l, L, ek = KARLI[a](1024 if tas else 2048); yaz(a, h, l, L, 512 if tas or a in YARIM else 1024, bilgi=f'karo {L} m, {time.time() - t:.0f} s', **ek)
