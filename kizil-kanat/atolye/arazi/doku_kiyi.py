"""Kıyı haritalarının zemin dokuları (biçim ve araçlar doku.py'den). Kullanım: python doku_kiyi.py [kiyi_duvar kiyi cim kiyi_kum] [--taslak]   Çıktı: veri/arazi_doku_<ad>.png
kiyi_duvar  deniz yarı: dikine kırılmış kara bazalt, aralarda peteklenmiş kumtaşı bantları (44 m)      kiyi  su kenarı kayası: gözenekli, midyeli, küçük havuzlu (9 m)
cim         burun çayırı: sık, kısa, rüzgârda yatmış ot; arada yastık çiçekler (7 m)                     kiyi_kum  açık ince kum: dalga kırışığı, kabuk, seyrek çakıl (8 m)"""
import sys, time
from doku import *
from doku import _pnk

def petek(n, f, s, wx, wy, m):
    """tuz ve rüzgârın kumtaşında açtığı petek oyukları: m (0-1) olan yerde sık yuvarlak çukurlar; döner: derinlik 0-1"""
    F1, F2, C, X, Y = hucre(n, f, f, s, wx, wy, .7); e = smooth(.05, .30, F2) * (1 - .35 * F1 / .7); return e * (.45 + .55 * C) * m
def k_kiyi_duvar(n):
    L = 44.; px = L / n; r = np.random.default_rng(14); _pnk(n); wx = pn(n, 3, 3, 601, 4) * .034; wy = pn(n, 3, 3, 602, 4) * .030; wi = pn(n, 24, 24, 605, 4) * .006; h = pn(n, 2, 2, 603, 3) * .55 + pn(n, 5, 4, 604, 3) * .22
    # kaya türü: 0 bazalt (kırık yüzlü, dikine çatlaklı), 1 kumtaşı öbekleri (ince tabakalı, petekli)
    bant = smooth(.10, .46, pn(n, 2, 3, 612, 4) + .45 * pn(n, 5, 6, 613, 3)); kir = smooth(-.35, .35, pn(n, 3, 3, 671, 4) + .25 * pn(n, 7, 7, 672, 2)) * (1 - .45 * bant)
    d1, k1 = catlak(n, L, 620, 3, 1, 0, r, .060); of = np.array([-.45, .52, -.02]); h += gaussian_filter(of[k1], 1.6, mode='wrap'); a1 = smooth(-.05, .40, pn(n, 2, 4, 624, 3)); d2, k2 = catlak(n, L, 630, 13, 1, 0, r, .050); m2 = smooth(.05, .42, pn(n, 4, 3, 632, 4)) * (1 - .8 * bant); h += gaussian_filter(r.uniform(-.24, .24, 13)[k2], 1., mode='wrap') * m2
    P1, z1, e1 = levhalar(n, 8, 5, 691, wx * 1.4 + wi, wy * 1.4 + wi, .75); P2, z2, e2 = levhalar(n, 19, 11, 692, wx + wi, wy - wi, .42, .35 + .65 * kir); P3, z3, e3 = levhalar(n, 53, 33, 693, wx - wi, wy + wi, .15, .25 + .75 * kir); h += P1 + P2 + P3
    A, C1 = yuzler(n, 11, 7, 681, wx * 1.6 + wi, wy * 1.6 + wi); h += A * (.42 + .50 * kir); B, C2 = yuzler(n, 29, 18, 682, wx * 1.2 + wi, wy * 1.2 - wi); h += B * (.16 + .30 * kir); D, C3 = yuzler(n, 79, 53, 683, wx - wi, wy + wi); h += D * (.045 + .085 * kir)
    # kumtaşı: ince tabakalar ve petek oyukları
    ince = pn(n, 5, 90, 643, 3, .55, pn(n, 4, 3, 644, 3) * .020, pn(n, 5, 3, 645, 3) * .022); h += bant * ince * .075; pm = bant * smooth(.05, .40, pn(n, 5, 5, 646, 4)); p1 = petek(n, 74, 647, wx + wi * 3, wy - wi * 3, pm); p2 = petek(n, 131, 648, wx - wi * 3, wy + wi * 3, pm * smooth(-.1, .3, pn(n, 6, 6, 649, 3))); h -= p1 * .17 + p2 * .075
    c1 = np.exp(-(d1 / (.05 + .22 * a1)) ** 2) * a1; c2 = np.exp(-(d2 / .075) ** 2) * m2; c3 = e1 * smooth(-.2, .3, pn(n, 4, 4, 694, 3)) * .5 + e2 * kir * .5 + e3 * kir * .35; h -= c1 * .60 + c2 * .24 + c3 * .08; iz = np.maximum(z1 * .8, np.maximum(z2 * kir * .8, z3 * kir * .6)); h += pn(n, 34, 34, 650, 5, .62) * .042 + pn(n, 150, 150, 651, 3, .6) * .012
    sf = np.zeros((n, n), 'f4'); sut = pn(n, 17, 2, 660, 3, .55, pn(n, 3, 4, 661, 3) * .020, sf); us = smooth(.15, .9, sut + .8 * pn(n, 4, 3, 662, 4)); lek = pn(n, 3, 3, 663, 5, .6); lk = smooth(.30, .75, pn(n, 46, 46, 664, 4, .7) + .75 * pn(n, 5, 5, 665, 3)) * (.4 + .6 * kir)
    l = .27 + .060 * lek + .040 * pn(n, 17, 17, 666, 5, .65) + .022 * pn(n, 220, 220, 667, 2, .8) + .075 * (C1 - .5) + .065 * (C2 - .5) + .04 * (C3 - .5) * kir + .045 * bant + .03 * bant * ince; l *= 1 + .20 * iz; l *= 1 - .30 * us * (1 - .45 * iz); l = l * (1 - .45 * lk) + .40 * .45 * lk; l *= 1 - .55 * np.clip(c1 + c2 * .8 + c3 * .5, 0, 1); l *= 1 - .35 * np.clip(p1 + p2, 0, 1); return h, l, L, dict(egim=1.)
def k_kiyi(n):
    L = 9.; px = L / n; r = np.random.default_rng(17); _pnk(n); wx = pn(n, 4, 4, 721, 4) * .02; wy = pn(n, 4, 4, 722, 4) * .02; wi = pn(n, 30, 30, 723, 3) * .004; h = pn(n, 3, 3, 724, 4) * .13; kir = smooth(-.2, .4, pn(n, 3, 3, 725, 4) + .3 * pn(n, 9, 9, 726, 2))
    A, C1 = yuzler(n, 7, 6, 731, wx * 1.5 + wi, wy * 1.5 + wi); h += A * (.12 + .17 * kir); B, C2 = yuzler(n, 19, 16, 732, wx + wi, wy - wi); h += B * (.034 + .070 * kir); D, C3 = yuzler(n, 53, 47, 733, wx - wi, wy + wi); h += D * (.003 + .018 * kir)
    d1, k1 = catlak(n, L, 740, 2, 1, 0, r, .16); a1 = smooth(-.3, .35, pn(n, 2, 4, 741, 3)); c1 = np.exp(-(d1 / (.010 + .030 * a1)) ** 2) * a1; h -= c1 * .09; h += gaussian_filter(np.array([-.03, .035])[k1], 1., mode='wrap')
    # gözenekler (bazalt kabarcıkları) ve küçük oyuk havuzlar
    g1 = petek(n, 143, 742, wx + wi * 2, wy - wi * 2, smooth(.12, .48, pn(n, 5, 5, 743, 4) + .3 * pn(n, 17, 17, 744, 2))); hv = smooth(.36, .60, pn(n, 6, 5, 745, 4) + .40 * pn(n, 15, 15, 746, 3)); h -= g1 * .016 + hv * .055; h += pn(n, 64, 64, 747, 5, .66) * .010 + pn(n, 256, 256, 748, 3, .8) * .003
    # midye ve kaya istiridyesi: çatlaklarda ve alçakta kümeler; küçük koyu ve açık kabarcıklar
    km = smooth(.05, .40, pn(n, 4, 4, 751, 4) + .5 * c1 - .8 * hv); F1, F2, C, X, Y = hucre(n, 150, 150, 752, wx, wy, .8); m1 = np.clip(1 - (F1 / .46) ** 2, 0, 1) * km * (C > .30); h += m1 * .020; G1, G2, E, _, _ = hucre(n, 230, 230, 755, wx, wy, .8); m2 = np.clip(1 - (G1 / .44), 0, 1) * smooth(.10, .45, pn(n, 5, 5, 756, 4) - .5 * km) * (E > .35); h += m2 * .011
    l = .29 + .055 * pn(n, 3, 3, 761, 5, .6) + .040 * pn(n, 20, 20, 762, 4) + .06 * (C1 - .5) + .06 * (C2 - .5) * kir + .03 * pn(n, 200, 200, 763, 2, .8); l *= 1 - .55 * c1; l *= 1 - .20 * g1; l = l * (1 - .32 * hv); l = l * (1 - (m1 > .02) * .75) + (m1 > .02) * .75 * (.10 + .16 * C); l = l * (1 - np.clip(m2 * 2.2, 0, .85)) + np.clip(m2 * 2.2, 0, .85) * (.46 + .2 * E); return h, l, L, dict(egim=1.)
def k_cim(n):
    L = 7.; px = L / n; r = np.random.default_rng(37); taban = pn(n, 3, 3, 801, 4) * .07 + pn(n, 11, 11, 802, 3) * .025; h = taban.astype('f8'); renk = np.full((n, n), .16); yon = pn(n, 3, 3, 803, 2) * 1.1 + .7; gur_ = pn(n, 7, 7, 804, 3)  # rüzgârın yatırdığı yön
    for tur in range(4):
        M = 30000; x, y = r.random(M) * n, r.random(M) * n; i, j = y.astype(int) % n, x.astype(int) % n; g = np.clip(.62 + .9 * gur_[i, j], .25, 1.3); cizgi(h, renk, px, np.stack([x, y, r.uniform(.07, .20, M) * g, r.uniform(.0045, .0085, M), yon[i, j] + r.normal(0, .75, M), r.normal(0, .7, M), taban[i, j] + tur * .020 * g + r.uniform(0, .018, M), np.clip(r.normal(.50 + .07 * tur, .15, M), .08, 1), r.uniform(.012, .055, M) * g], 1), 4)
    kim = np.zeros((n, n)); K = 420; kx, ky = r.random(26) * n, r.random(26) * n; q = r.integers(0, 26, K); x = kx[q] + r.normal(0, .22 / px, K); y = ky[q] + r.normal(0, .22 / px, K); tas_dok(h, renk, kim, px, np.stack([x, y, r.uniform(.012, .026, K), r.uniform(.4, .8, K), np.ones(K), r.random(K) * 6.28], 1), 14, 840, .1, .85)  # yastık çiçekleri (parlak benek)
    return h.astype('f4'), (.05 + .36 * np.clip(renk, 0, 1.15)).astype('f4'), L, dict(egim=.5)
def k_kiyi_kum(n):
    L = 8.; px = L / n; r = np.random.default_rng(43); wx = pn(n, 3, 3, 851, 3) * .05; wy = pn(n, 3, 3, 852, 3) * .035; km = smooth(-.35, .25, pn(n, 3, 3, 853, 3)); kirisik = pn(n, 4, 44, 854, 2, .4, wx, wy); h = (pn(n, 2, 2, 855, 3) * .04 + km * (np.abs(kirisik) ** .8 * np.sign(kirisik)) * .012).astype('f8'); renk = np.full((n, n), .55); kim = np.zeros((n, n)); yer = pn(n, 3, 4, 856, 3); kum = pn(n, 256, 256, 857, 2, .8)
    def sec(ad, es): x, y = r.random(ad * 5) * n, r.random(ad * 5) * n; m = yer[y.astype(int), x.astype(int)] + r.normal(0, .14, ad * 5) > es; return x[m][:ad], y[m][:ad]
    for i, (ad, a, b, es, gm) in enumerate(((26, .05, .13, .22, .30), (240, .022, .05, .16, .24), (1900, .009, .022, .08, .16), (5200, .005, .010, -.1, .1))): x, y = sec(ad, es); ad = len(x); tas_dok(h, renk, kim, px, np.stack([x, y, r.uniform(a, b, ad), r.uniform(.35, .7, ad), r.uniform(1, 1.7, ad), r.random(ad) * 6.283], 1), 18, 860 + i * 17, gm, .02)
    D = 60; x, y = sec(D, .10); D = len(x); cizgi(h, renk, px, np.stack([x, y, r.uniform(.10, .5, D), r.uniform(.006, .02, D), r.random(D) * 6.28, r.normal(0, .8, D), h[y.astype(int), x.astype(int)] + .004, r.uniform(.12, .45, D), r.uniform(0, .01, D)], 1), 5)  # yosun ve çöp şeridi
    h = gaussian_filter(h, .9, mode='wrap') + kum * .0016 + pn(n, 40, 40, 861, 4, .6) * .003; return h.astype('f4'), (.33 * (.52 + .88 * renk) * (1 + .13 * kum) + .015 * pn(n, 6, 6, 862, 3)).astype('f4'), L, dict(egim=.9)
KIYI = dict(kiyi_duvar=k_kiyi_duvar, kiyi=k_kiyi, cim=k_cim, kiyi_kum=k_kiyi_kum); YARIM = {'cim', 'kiyi_kum'}
if __name__ == '__main__':
    nb.set_num_threads(2); tas = '--taslak' in sys.argv
    for a in [a for a in sys.argv[1:] if not a.startswith('-')] or list(KIYI): t = time.time(); h, l, L, ek = KIYI[a](1024 if tas else 2048); yaz(a, h, l, L, 512 if tas or a in YARIM else 1024, bilgi=f'karo {L} m, {time.time() - t:.0f} s', **ek)
