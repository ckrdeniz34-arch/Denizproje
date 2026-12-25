"""Rüzgâr, su, gök, hayvanlar, insanlar, savaş borusu ve haritaların ortamı"""
from savas import *
from savas import _patla, _cokus
import calgi as C
# ---- rüzgâr ----
def _esinti(n, a, b, dal, hiz, kay=.35):  # bant gürültüsü; gücü ve rengi birlikte dalgalanır
    g = np.clip(1 + dal * yavas(n, hiz) + dal * .5 * yavas(n, hiz * 3.1), .08, 3.); fc = np.sqrt(a * b) * np.clip(g, .3, 2.2) ** kay; x = svf(R.standard_normal(n), fc, .55); x = svf(x, fc * 1.6, .6, 'alcak') + .3 * x; return x / np.std(x) * g
def ruzgar1(i): tohum(900); n = ns(10); return don(.8 * _esinti(n, 70, 330, .22, .9) + .48 * _esinti(n, 260, 1300, .28, 1.3) + .08 * bant(n, 2000, 6000, 1), 9.2, .7)
def ruzgar2(i): tohum(903); n = ns(9.2); return don(.85 * _esinti(n, 70, 330, .32, 1.6) + .75 * _esinti(n, 260, 1700, .30, 2.4) + .34 * _esinti(n, 1200, 6500, .30, 4.), 8.4, .7)
def ruzgar3(i): tohum(906); n = ns(8.4); b = 1 + .32 * yavas(n, 11); return don(doygun((.9 * _esinti(n, 55, 260, .40, 4.) + .85 * _esinti(n, 240, 1500, .30, 5.) + .55 * _esinti(n, 1500, 9000, .25, 7.)) * np.clip(b, .2, 2.4), 1.3), 7.6, .7)
def dalis(i):  # kanat uçlarının ıslığı
    tohum(909); n = ns(6.6); y = np.zeros(n)
    for f, q, g in ((930, 34, 1.), (1410, 42, .6), (640, 26, .55), (2230, 40, .22)): k = f * (1 + .018 * yavas(n, .9) + .006 * yavas(n, 7)); s = svf(svf(R.standard_normal(n), k, q), k, q * .5); y += g * s / np.std(s) * np.clip(1 + .4 * yavas(n, 1.8), .1, 3)
    return don(y + .35 * _esinti(n, 900, 5000, .3, 5.), 5.8, .7)
# ---- su ----
def damla(n, an, g=1.): 
    y = np.zeros(n)
    for a in an: m = ns(r_(.012, .04)); f0 = np.exp(r_(np.log(700), np.log(4200))); u = np.arange(m) / m; ekle(y, np.sin(2 * np.pi * np.cumsum(f0 * (1 + .5 * u)) / SR) * np.exp(-u * 5) * np.sin(np.pi * np.clip(u * 8, 0, .5)), a, g * np.exp(R.normal(-1, .7)))
    return y
def _yala(to, ince, orta_, kaba, akis, buhar, dam, hz, oyn, tiz, h):
    tohum(to); n = ns(7.2); s = np.clip(1 + oyn * yavas(n, 26) + oyn * .8 * yavas(n, 61), .05, 3); y = ince * bant(n, 900, 7500, 1) * s + orta_ * bant(n, 240, 900, 1) * np.clip(1 + .5 * yavas(n, 9), .1, 3) + kaba * bg(R.standard_normal(n), 60, 200, 2) * 6; w = np.resize(N1(bant_hiz(yg(kay('o/water_flow-3'), 260, 4), h)), n); w2 = np.resize(N1(kay('p/ambi_sauna')), n); w3 = np.resize(N1(kay('o/water_flow-2')), n)
    return don(raf(y * .3 + akis * w + .6 * akis * w3 + buhar * w2 + dam * damla(n, anlar(n, hz)), 3500, tiz, .7, 'ust'), 6.4, .6)
def su_yala(i): return _yala(5669, .332, .348, .121, .694, .0818, .543, 24.4, .156, -5.04, 1.)  # suyu yalayan karın: yırtılan su, köpük (aranan ayar: Water .7, Stream .7; eskisi güvercin sanılıyordu)
def su_buyuk(i):
    tohum(915 + i); n = ns(2.9); t = np.arange(n) / SR; b = R.standard_normal(n); v = svf(b, egri([(0, 700), (.05, 1500), (.35, 3400), (1.2, 2600), (2.8, 1500)], n), .5, 'alcak') * (np.exp(-t / .05) * 1.2 + .9 * can_(n, .17, .12, .42) + .22 * can_(n, .75, .35, .9)) * np.clip(1 + .35 * yavas(n, 34), .1, 3)
    r = (('o/splash-3', .52), ('o/ocean_wave-3', .78), ('o/splash-3', .66))[i]; r2 = K1(('o/splash-2', 'o/splash-5', 'k/161-water-pour')[i], .42); y = kat((v, 0, .8), (bastan(K1(*r)), .015, 1.1), (r2, 0, .9), (dus(118, 40, .42, n, .05), 0, 1.6), (bg(R.standard_normal(n), 70, 260, 1) * np.exp(-t / .22) * 4, 0, .8), boy=n / SR); an = .25 + np.abs(R.normal(.35, .42, 170)); y += damla(n, an[an < 2.6], .55) + .16 * yg(b, 3500, 1) * can_(n, .8, .4, .8); return sonla(doygun(dolgun(y, .35), 1.5), .0008, .6)
def su_kucuk(i): tohum(920 + i); n = ns(1.0); t = np.arange(n) / SR; r = K1(('o/splash-2', 'o/splash-5', 'k/160-water-pour')[i], (.85, .8, .8)[i]); y = kat((r, 0, 1), (bant(n, 900, 7000, 1) * np.exp(-t / .07) * np.minimum(1, t / .004), 0, .22), (dus(210, 95, .1, n, .03), 0, .5), boy=n / SR); an = .04 + np.abs(R.normal(.1, .18, 34)); return sonla(y + damla(n, an, .5), .0008, .25)
def kiyi(i):  # küçük göl dalgaları
    tohum(925); n = ns(9.8); y = np.zeros(n); D = [bastan(yg(kay(f'o/ocean_wave-{k}'), 220, 2)) for k in (1, 2, 3, 4)]; t = .1; k = 0
    while t < 8.6: x = N1(bant_hiz(D[k % 4], r_(1.15, 1.6))); m = len(x); ekle(y, x * can_(m, m / SR * .32, .25, m / SR * .45), t, r_(.35, 1)); t += r_(.9, 1.9); k += R.integers(1, 4)
    return don(ag(y, 6500, 1) + .05 * bant(n, 400, 2600, 1) * np.clip(1 + .5 * yavas(n, .7), .1, 3) + .10 * damla(n, anlar(n, 7)), 8.8, .9)
def selale(i): tohum(928); n = ns(8.9); a = kay('p/ambi_sauna'); a = np.resize(a / np.std(a), n); return don(.55 * a + .8 * _esinti(n, 90, 420, .10, 2.) + .5 * _esinti(n, 400, 2600, .08, 4.) + .10 * damla(n, anlar(n, 90)), 8.2, .6)
def _gemi(to, f0, yuk, alt, ust, duz, kip_, q, oyn, hiz, his, kes):
    tohum(to); n = ns(1.6); g = gicir(n, egri([(0, f0), (.5, f0 * yuk), (1.0, f0 * 1.3), (1.6, f0 * .8)], n), alt, ust, duz, kip_, q, his) * can_(n, .55, .4, .7) * np.clip(1 + oyn * yavas(n, hiz), .02, 2.5); w = bastan(yg(kay('o/ocean_wave-2'), 200)); return sonla(kat((ag(g, kes, 1), 0, .22), (N1(w)[:ns(1.1)] * can_(ns(1.1), .3, .2, .4), .5, .10), boy=n / SR), .04, .35)
def gicirti(i): return _gemi(*((2583, 16.8, 2.18, 667., 4190., .187, 11, 31.3, .856, 10.2, .35, 2560.), (6451, 19.9, 2.4, 680., 4680., .124, 16, 31., .529, 3.7, .425, 6610.), (3065, 29.1, 2.22, 524., 3180., .137, 24, 25.4, .945, 7.14, .97, 8310.))[i])  # gemi gövdesi gıcırdar ("Creak"): tahta, ip, dalga
# ---- gök gürültüsü ---- şimşek kanalının her parçası bir N dalgası yollar; uzaklar geç ve koyu gelir
def _gurle(n, yakin, boy, kol, koyu, tohum_):
    r = np.random.default_rng(tohum_); y = np.zeros(n); c = 340.
    for b in range(kol):
        p = np.array([yakin, 0., 0.]) if b == 0 else P[r.integers(len(P) // 3, len(P))].copy(); P = [p.copy()]; d = np.array([r.normal(0, .5), r.normal(0, .5), 1. if b == 0 else r.normal(.3, .4)])
        for k in range(int(boy / (1 if b == 0 else 2.5) / 7)): d = d * .72 + r.normal(0, .55, 3) + np.array([.05, .05, .28 if b == 0 else .1]); d /= np.linalg.norm(d); p = p + d * 7; P.append(p.copy())
        P = np.array(P); D = np.linalg.norm(P, axis=1); T_ = (D - yakin * .92) / c
        for a, q in zip(T_, D):
            m = ns(.006 + q * 1.1e-5); i = ns(a) + r.integers(0, 200)
            if i < 0 or i + m >= n: continue
            u = np.linspace(1, -1, m); y[i:i + m] += u * r.uniform(.3, 1.4) * (yakin / q) ** 1.05 * (1 if b == 0 else .5)
    return ag(y, koyu, 1)
def gok_gur(i):
    q = ((160, 2100, 4, 9000, 5.6), (420, 2800, 5, 3600, 6.2), (900, 3000, 5, 1700, 6.6), (110, 1500, 6, 13000, 5.0))[i]; tohum(940 + i); n = ns(q[4]); t = np.arange(n) / SR; y = _gurle(n, q[0], q[1], q[2], q[3], 50 + i); y = sik(y / np.max(np.abs(y)), -22, 3., .002, .2); y = raf(raf(y, 110, -5, .7), 700, 7, .5); y = y / np.max(np.abs(y)); k = K1(('o/thunder-1', 'o/thunder-1', 'o/thunder-1', 'w/cinematic-thunder-big')[i], (.95, .80, .66, .9)[i]); k = raf(k, 600, 7, .5); z = zarf([(0, 0), (.10, (.8, .4, .2, .9)[i]), (1.1, 1), (2.6, .45), (q[4], 0)], n)
    g = bg(renkli(n, 1.2, 40), 60, 900, 1); g = g / np.std(g) * z * np.clip(1 + .6 * yavas(n, 2.4) + .3 * yavas(n, 8), .05, 3); c = _patla(ns(1.6), .8, 1.6, 1.) if i in (0, 3) else np.zeros(10); y = kat((y, 0, 1.), (sonla(k, .002, .6), .04, 1.1), (g, 0, .10), (c, .015, .55), boy=n / SR); return sonla(yansit(doygun(dolgun(y, .7), 1.9), VADI, .30), .001 if i in (0, 3) else .05, 1.5)[:n]
def cig(i):  # çığ
    tohum(948); n = ns(7.4); z = zarf([(0, 0), (.4, .25), (2.6, 1), (4.6, .8), (6.3, .2), (7.4, 0)], n); u = ag(renkli(n, 1.5, 28), 320, 1); u = u / np.std(u) * np.clip(1 + .35 * yavas(n, 7), .1, 3); h = bant(n, 500, 5000, 1) * np.clip(1 + .4 * yavas(n, 14), .1, 3); y = z * (u + .30 * h) + yagmur_tas(n, 'iri', 7 * z) * .7 + yagmur_tas(n, 'orta', 16 * z) * .35; ekle(y, _patla(ns(1.4), .6, .9, 2.2), .02, .8); return sonla(yansit(doygun(dolgun(y, .5), 1.6), VADI, .2), .002, 1.2)[:n]
# ---- hayvanlar ---- hepsi gerçek kayıt
def koyun(i): tohum(950 + i); x = K1(f'o/sheep-{i + 1}', (.96, 1., .94)[i]); return sonla(yansit(raf(yg(x, 140), 2600, 2, .7), ACIK, .06), .004, .2)
def inek(i): x = K1('o/cow-1', (1., .9)[i]); return sonla(yansit(yg(x, 80), ACIK, .08), .01, .3)
def at(i): x = K1('o/horse-1', (1., .91)[i]); return sonla(yansit(yg(x, 120), ACIK, .08), .01, .3)
def marti(i): x = K1(('o/seagull-2', 'o/seagull-4', 'o/seagull-5')[i], (1., 1.1, .92)[i]); return sonla(yansit(yg(x, 500, 2), ACIK, .13), .01, .3)
def karga(i): x = K1(('o/crow-1', 'p/misc_crow')[i], (.97, .93)[i]); y = np.zeros(ns(1.7)); ekle(y, x, 0); ekle(y, bant_hiz(x, .97), .62, .8); return sonla(yansit(yg(y, 350, 2), ACIK, .22), .005, .3)
# ---- insan sesi ---- harmonik toplam + gırtlak boşlukları + pürüz; sözcük yok. Ayarları kulak buldu (sınıflandırıcıda "çığlık", "bağırma")
AGIZ = {'a': ((850, 90, 1.), (1350, 110, .8), (2750, 160, .7), (3700, 200, .5), (4700, 280, .25)), 'e': ((620, 80, 1.), (1850, 120, .7), (2650, 160, .7), (3700, 200, .4), (4700, 280, .2)), 'o': ((560, 80, 1.), (980, 100, .8), (2600, 180, .4), (3500, 220, .3), (4500, 300, .12))}
_K = ('sn', 'f', 'bas', 'tepe', 'tut', 'dus', 'jit', 'boy', 'tiz', 'egim', 'bw', 'alt', 'am', 'am2', 'am2h', 'ac', 'son', 'hava', 'doy', 'yanki')
BAGIR = dict(zip(_K, (.54, 416, .8, .26, .56, .75, .005, .99, .96, .40, 1.75, 2.44, .07, .27, 107, .074, .2, .04, 3.06, .21))); CIG = dict(zip(_K, (.85, 615, .79, .08, .57, .77, .015, 1.06, 2.2, .82, 1.88, 3.34, .16, 0., 52, .053, .094, .08, 4., .175))); AGLA = dict(zip(_K, (.86, 610, .57, .34, .53, .63, .024, 1.02, 1.48, .03, 1.68, 3.08, .23, .47, 50, .04, .116, .10, 1.66, .11))); INLE = dict(zip(_K, (.44, 207, .97, .27, .63, .58, .024, .97, 1.6, .01, 1.54, 3.93, .43, .05, 85, .033, .33, .005, .54, .035)))
def haykir(p, u='a', yanki=None, **ek):
    p = dict(p, **ek); sn = p['sn']; n = ns(sn + .1); t = np.arange(n) / SR; f0 = egri([(0, p['f'] * p['bas']), (p['tepe'] * sn, p['f']), (p['tut'] * sn, p['f'] * .98), (sn, p['f'] * p['dus'])], n) * (1 + p['jit'] * yavas(n, 25) + .01 * yavas(n, 5)); F = max(8, int(n / SR * 160)); ti = np.linspace(0, n - 1, F).astype(int); fk = f0[ti]; K_ = int(min(60, 10000 / fk.min())); A_ = np.zeros((K_, F)); F_ = [(c * p['boy'], w, a if k == 0 else a * p['tiz']) for k, (c, w, a) in enumerate(AGIZ[u])]
    for k in range(1, K_ + 1): A_[k - 1] = k ** -p['egim'] * (sum(a / (1 + ((fk * k - c) / (w * p['bw'])) ** 2) for c, w, a in F_) + .015) * (1 + .15 * R.standard_normal(F))
    y = C._topla(n, float(SR), f0, A_, F); ph = 2 * np.pi * np.cumsum(f0 / p['alt']) / SR; am = 1 + p['am'] * np.sin(ph) + p['am2'] * np.clip(yavas(n, p['am2h']), -1.3, 1.3); e = np.minimum(1, t / p['ac']) * np.where(t > p['tut'] * sn, np.exp(-(t - p['tut'] * sn) / (p['son'] * sn)), 1); nz = sum(a * svf(R.standard_normal(n), c, 6) for c, w, a in F_); y = (y / np.std(y) * np.clip(am, 0, 3) + p['hava'] * nz / np.std(nz)) * e; y = yg(np.tanh(y * p['doy'] * .5), 150); g = p['yanki'] if yanki is None else yanki
    return sonla(yansit(y, ACIK, g), .003, .2)[:ns(sn + .5)] if g > 0 else sonla(y, .003, .05)
def _soyle(L, i): kip, to, ek = L[i]; ek = dict(ek); u = ek.pop('u', 'a'); tohum(to); return haykir(kip, u, **ek)
_AY = ('hava', 'doy', 'am', 'f', 'sn', 'dus', 'tepe', 'am2', 'jit', 'boy')
def ciglik(i):  # korku çığlığı; kan yok (değerler sınıflandırıcıyla arandı: Screaming/Yell yüksek, Baby cry/Opera düşük)
    kip, to, *v = ((CIG, 7021, .132, 4.52, .2, 646., .703, .796, .31, .245, .0141, 1.1), (BAGIR, 4954, .0751, 4.84, .0699, 439., .666, .69, .301, .478, .00542, .967), (CIG, 6181, .0826, 6.09, .117, 604., .816, .638, .184, .087, .0187, 1.01), (BAGIR, 1715, .0797, 4.62, .357, 438., .581, .644, .332, .301, .00972, .971), (CIG, 5951, .157, 3.79, .079, 627., .834, .627, .325, .135, .0181, 1.08))[i]; return _soyle(((kip, to, dict(zip(_AY, v))),), 0)
def bagir(i):  # nöbetçi haykırır
    to, *v = ((6687, .089, 4.4, .0179, 398., .59, .745, .258, .456, .00498, .97), (2799, .0622, 4.71, .0122, 400., .486, .773, .388, .337, .00306, .927), (9439, .0541, 4.07, .0112, 442., .578, .601, .244, .372, .00333, .947), (1133, .0482, 3.61, .0519, 443., .534, .574, .357, .239, .00398, .922))[i]; return _soyle(((BAGIR, to, dict(zip(_AY, v))),), 0)
def _kalabalik(n, sayi, korku):
    y = np.zeros(n); N_ = n - ns(1.4)
    for k in range(sayi):
        z = R.random(); T_ = (CIG if z < .32 else AGLA if z < .42 else INLE if z < .52 else BAGIR) if korku else (INLE if z < .22 else CIG if z < .27 else BAGIR); f = T_['f'] * np.exp(R.normal(0, .16)) * (.80 if T_ is BAGIR else 1); x = haykir(T_, ('a', 'a', 'o', 'e')[R.integers(4)], 0, f=f, sn=T_['sn'] * r_(.7, 1.5), boy=T_['boy'] * r_(.92, 1.08), dus=np.clip(T_['dus'] * r_(.8, 1.15), .4, 1), tepe=r_(.1, .4)); d = r_(.25, 1.); x = ag(x / np.std(x), 1800 + 5200 * d * d, 1); ekle(y, x, R.integers(0, N_) / SR, d ** 1.6)
    return y
def _halk(tohum_, korku):
    tohum(tohum_); n = ns(9.3); y = _kalabalik(n, 84 if korku else 76, korku); c = kay('o/crowd-1'); c = np.concatenate([c, c])[ns(1.):ns(1.) + n]; c = bant_hiz(c, .93 if korku else .86); c = np.resize(c, n); y = y / np.std(y) + (1.05 if korku else .95) * c / np.std(c); g = np.zeros(n)
    for a in anlar(n, 5 if korku else 9): ekle(g, (N1(tas(r_(.05, .1))) if korku else demir(r_(1500, 3200), .10, ns(.2))), a, r_(.1, .6))
    y = yansit(yg(y, 170, 2) + (.6 if korku else .8) * g, ACIK, .5, .8)[:n]; return don(raf(y, 1500, 2, .6), 8.2, .9)
def panik(i): return _halk(980, True)
def cenk(i): return _halk(984, False)
def boru(i):  # savaş borusu: üç boynuz, kaba ve alçak; pirinç örneklerinden
    tohum(990 + i); K_ = (('D2', 'D2', 'A2'), ('D2', 'F2', 'D2'), ('Eb2', 'D2', 'A2'))[i]; sn = (2.7, 2.2, 3.2)[i]; n = ns(sn + 1.); y = np.zeros(n)
    for k, (nt, a, v) in enumerate(((K_[0], 0, 1.), (K_[1], .012, .9), (K_[2], .03, .55))): x = C.cal(('trombon', 'tuba', 'trombon')[k], nt, sn, v, ac=.03, kap=.35, kayik=k % 2, cent=(-7, 5, 3)[k]).mean(0); m = min(n, len(x)); y[:m] += x[:m] / np.std(x[:ns(1.)]) * v
    y = bant_hiz(y, [(0, .90), (.16, 1.0), (sn * .8, 1.0), (sn, .97), (sn + .5, .90)], n); y = np.pad(y, (0, n - len(y))); y = doygun(y * zarf([(0, .5), (.25, 1), (sn * .75, 1.1), (sn, .8), (sn + 1, 0)], n), 2.6, 3); y = raf(raf(y, 520, 5, .8), 1250, 4, .8); return sonla(yansit(yg(y, 60), VADI, .30), .012, 1.)[:ns(sn + 1.6)]
# ---- ortam: çift kanal döngüler ----
def _ikiz(f, tohum1, tohum2): tohum(tohum1); a = f(); tohum(tohum2); b = f(); n = min(len(a), len(b)); return np.stack([a[:n], b[:n]])
def _gez(x, pan): q = (pan + 1) * np.pi / 4; return np.stack([x * np.cos(q), x * np.sin(q)]) * 1.414
def ort_gol(i):  # altın göl, akşamüstü: hafif esinti, kuşlar, cırcır böcekleri, kıyı
    n = ns(17.2); w = _ikiz(lambda: .5 * _esinti(n, 120, 600, .3, .3) + .25 * _esinti(n, 900, 3800, .45, .5), 1000, 1001); tohum(1002); b = yg(kay('o/forest-1'), 900, 2); b2 = np.concatenate([b, b])[ns(6):ns(6) + n]; b1 = np.concatenate([b, b])[:n]; k = yg(kay('o/crickets-1'), 1500, 2); k = np.concatenate([k, k])[:n]; k2 = yg(kay('o/crickets-4'), 1500, 2); k2 = np.concatenate([k2, k2])[ns(2):ns(2) + n]; s = lambda x: x / np.std(x); D = kiyi(0); D = np.concatenate([D, D])[:n]
    y = .55 * w + _gez(s(b1), -.55) * .30 + _gez(s(b2), .6) * .22 + _gez(s(k), .35) * .10 + _gez(s(k2), -.4) * .08 + _gez(s(D), 0) * .30; return don(y, 16., 1.1)
def ort_liman(i):
    n = ns(17.2); w = _ikiz(lambda: .5 * _esinti(n, 90, 480, .35, .3) + .2 * _esinti(n, 700, 3000, .4, .5), 1010, 1011); tohum(1012); y = .5 * w
    for t, k, p, g in ((1.4, 0, -.6, .5), (4.9, 1, .5, .4), (8.2, 2, -.2, .45), (11.6, 0, .7, .35), (14.1, 1, -.5, .4)): ekle(y, _gez(ag(marti(k), 3500, 1), p), t, g * .5)
    for t, k, p in ((2.6, 0, .4), (6.4, 1, -.5), (10.2, 2, .2), (13.4, 0, -.3)): ekle(y, _gez(N1(gicirti(k)), p), t, .35)
    D = [bastan(yg(kay(f'o/ocean_wave-{k}'), 150, 2)) for k in (1, 2, 3, 4)]; t = 0.
    while t < 16: x = N1(bant_hiz(D[R.integers(4)], r_(.8, 1.1))); m = len(x); ekle(y, _gez(x * can_(m, m / SR * .32, .4, m / SR * .5), r_(-.7, .7)), t, r_(.5, 1.)); t += r_(.8, 1.8)
    for t in (3.2, 3.9, 12.1, 12.7): ekle(y, _gez(demir(1180, 1.1, ns(1.4)), .6), t, .10)
    return don(y, 16., 1.1)
def ort_karli(i): 
    n = ns(15.2); f = lambda: .8 * _esinti(n, 110, 520, .45, .25) + .5 * _esinti(n, 380, 1700, .5, .35); w = _ikiz(f, 1020, 1021); tohum(1022); y = w
    for q, p, g in ((520, -.6, .30), (742, .5, .24), (1180, .1, .13)): k = q * (1 + .10 * yavas(n, .5)); s = svf(svf(R.standard_normal(n), k, 9), k, 5); y = y + _gez(s / np.std(s) * np.clip(.4 + .9 * yavas(n, .3), 0, 3), p) * g
    return don(y + .10 * _ikiz(lambda: bant(n, 4000, 11000, 1) * np.clip(1 + .6 * yavas(n, .8), .1, 3), 1023, 1024), 14., 1.1)
def ort_firtina(i):
    n = ns(11.4); s = lambda x: x / np.std(x); r1 = np.resize(s(kay('o/rain-1')), n); r2 = np.resize(s(kay('o/rain-2')), n); w = _ikiz(lambda: 1. * _esinti(n, 70, 380, .5, .4) + .6 * _esinti(n, 350, 2000, .5, .6), 1030, 1031); h = _ikiz(lambda: bant(n, 1800, 9000, 1) * np.clip(1 + .3 * yavas(n, .7), .2, 2), 1032, 1033); return don(w + .5 * _gez(r1, -.5) + .5 * _gez(r2, .5) + .45 * h, 10.4, .95)
def ort_kul(i):
    n = ns(14.2)
    def f(): u = ag(renkli(n, 1.5, 25), 180, 2); return .75 * u / np.std(u) * np.clip(1 + .5 * yavas(n, .5) + .25 * yavas(n, 3), .1, 3) + .55 * _esinti(n, 220, 1000, .4, .4) + .16 * _esinti(n, 2500, 9000, .5, .6)
    y = _ikiz(f, 1040, 1041); tohum(1042)
    for t, p, g in ((2.2, -.5, .8), (7.4, .4, 1.), (11.3, -.1, .6)): ekle(y, _gez(ag(_patla(ns(2.6), 1.3, .1, 3.), 420, 2), p), t, g * 1.4)
    return don(y + _gez(catirti(n, 5, (900, 5000)), .3) * .3, 13., 1.1)
def lav(i):  # ağır lav fokurtusu
    tohum(1050); n = ns(9.2); y = .08 * _esinti(n, 60, 260, .4, 1.5) + .03 * _esinti(n, 2500, 9000, .5, 2.); B = [K1(f'o/bubbles-{k}', .30) for k in (1, 2, 3, 5)] + [K1(f'o/bubbles-{k}', .20) for k in (2, 3, 5)]
    for a in anlar(n, 6): x = B[R.integers(len(B))]; ekle(y, sonla(x[:ns(1.6)], .01, .3), a, r_(.4, 1.3))
    for a in anlar(n, 1.): m = ns(.35); f = r_(45, 95); ekle(y, np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * np.arange(m) / m)) / SR) * np.hanning(m), a, r_(.5, 1.4))
    for a in anlar(n, 20): x = N1(sonla(K1(f'o/bubbles-{(1, 2, 3, 5)[R.integers(4)]}', r_(.45, .8))[:ns(.7)], .005, .2)); ekle(y, x, a, r_(.5, 1.5) * 1.5)
    return don(dolgun(y, .9), 8.4, .7)
SES = {k.__name__: dict(f=k, n=n, don=d) for k, n, d in ((ruzgar1, 1, 1), (ruzgar2, 1, 1), (ruzgar3, 1, 1), (dalis, 1, 1), (su_yala, 1, 1), (su_buyuk, 3, 0), (su_kucuk, 3, 0), (kiyi, 1, 1), (selale, 1, 1), (gicirti, 3, 0), (gok_gur, 4, 0), (cig, 1, 0), (koyun, 3, 0), (inek, 2, 0), (at, 2, 0), (marti, 3, 0), (karga, 2, 0), (ciglik, 5, 0), (bagir, 4, 0), (panik, 1, 1), (cenk, 1, 1), (boru, 3, 0), (ort_gol, 1, 1), (ort_liman, 1, 1), (ort_karli, 1, 1), (ort_firtina, 1, 1), (ort_kul, 1, 1), (lav, 1, 1))}
