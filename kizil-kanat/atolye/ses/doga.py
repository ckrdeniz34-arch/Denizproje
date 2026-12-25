"""Rüzgâr, su, gök, hayvanlar, insanlar, savaş borusu ve haritaların ortamı"""
from savas import *
import calgi as C
# ---- rüzgâr ----
def _esinti(n, a, b, dal, hiz, kay=.35):  # bant gürültüsü; gücü ve rengi birlikte dalgalanır
    g = np.clip(1 + dal * yavas(n, hiz) + dal * .5 * yavas(n, hiz * 3.1), .08, 3.); fc = np.sqrt(a * b) * np.clip(g, .3, 2.2) ** kay; x = svf(R.standard_normal(n), fc, .55); x = svf(x, fc * 1.6, .6, 'alcak') + .3 * x; return x / np.std(x) * g
def ruzgar1(i): tohum(900); n = ns(10); return don(.9 * _esinti(n, 90, 420, .30, .35) + .45 * _esinti(n, 300, 1500, .35, .5) + .10 * bant(n, 2000, 6000, 1), 9.2, .7)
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
def su_yala(i):
    tohum(912); n = ns(7.2); s = np.clip(1 + .5 * yavas(n, 26) + .4 * yavas(n, 61), .05, 3); y = .8 * bant(n, 900, 7500, 1) * s + .5 * bant(n, 240, 900, 1) * np.clip(1 + .5 * yavas(n, 9), .1, 3) + .35 * bg(R.standard_normal(n), 60, 200, 2) * 6; w = np.resize(N1(yg(kay('o/water_flow-3'), 120)), n); w2 = np.resize(N1(kay('p/ambi_sauna')), n); return don(y * .3 + 1.6 * w + .9 * w2 + .5 * damla(n, anlar(n, 60)), 6.4, .6)
def su_buyuk(i):
    tohum(915 + i); n = ns(2.9); t = np.arange(n) / SR; b = R.standard_normal(n); v = svf(b, egri([(0, 700), (.05, 1500), (.35, 3400), (1.2, 2600), (2.8, 1500)], n), .5, 'alcak') * (np.exp(-t / .05) * 1.2 + .9 * can_(n, .17, .12, .42) + .22 * can_(n, .75, .35, .9)) * np.clip(1 + .35 * yavas(n, 34), .1, 3)
    r = (('o/splash-3', .52), ('o/ocean_wave-3', .78), ('o/splash-3', .66))[i]; r2 = K1(('o/splash-2', 'o/splash-5', 'k/161-water-pour')[i], .42); y = kat((v, 0, .8), (bastan(K1(*r)), .015, 1.1), (r2, 0, .9), (dus(118, 40, .42, n, .05), 0, 1.6), (bg(R.standard_normal(n), 70, 260, 1) * np.exp(-t / .22) * 4, 0, .8), boy=n / SR); an = .25 + np.abs(R.normal(.35, .42, 170)); y += damla(n, an[an < 2.6], .55) + .16 * yg(b, 3500, 1) * can_(n, .8, .4, .8); return sonla(doygun(dolgun(y, .35), 1.5), .0008, .6)
def su_kucuk(i): tohum(920 + i); n = ns(1.0); t = np.arange(n) / SR; r = K1(('o/splash-2', 'o/splash-5', 'k/160-water-pour')[i], (.85, .8, .8)[i]); y = kat((r, 0, 1), (bant(n, 900, 7000, 1) * np.exp(-t / .07) * np.minimum(1, t / .004), 0, .22), (dus(210, 95, .1, n, .03), 0, .5), boy=n / SR); an = .04 + np.abs(R.normal(.1, .18, 34)); return sonla(y + damla(n, an, .5), .0008, .25)
def kiyi(i):  # küçük göl dalgaları
    tohum(925); n = ns(12.4); y = np.zeros(n); D = [bastan(yg(kay(f'o/ocean_wave-{k}'), 220, 2)) for k in (1, 2, 3, 4)]; t = .1; k = 0
    while t < 11.2: x = N1(bant_hiz(D[k % 4], r_(1.15, 1.6))); m = len(x); ekle(y, x * can_(m, m / SR * .32, .25, m / SR * .45), t, r_(.35, 1)); t += r_(.9, 1.9); k += R.integers(1, 4)
    return don(ag(y, 6500, 1) + .05 * bant(n, 400, 2600, 1) * np.clip(1 + .5 * yavas(n, .7), .1, 3) + .10 * damla(n, anlar(n, 7)), 11.4, .9)
def selale(i): tohum(928); n = ns(8.9); a = kay('p/ambi_sauna'); a = np.resize(a / np.std(a), n); return don(.55 * a + .8 * _esinti(n, 90, 420, .10, 2.) + .5 * _esinti(n, 400, 2600, .08, 4.) + .10 * damla(n, anlar(n, 90)), 8.2, .6)
def gicirti(i):
    tohum(930 + i); n = ns((1.6, 1.3, 1.9)[i]); f = ((0, 18), (.5, 34), (1.0, 26), (1.9, 15)); g = gicir(n, egri(f, n) * (1, 1.25, .85)[i], ((240, 9, 1.), (560, 11, 1.), (1080, 11, .7), (2300, 10, .25)), .07, .3) * can_(n, .55, .4, .7) * np.clip(1 + .5 * yavas(n, 5), .1, 2); r = K1(('r/creak1', 'r/creak2', 'r/creak3')[i], .4); w = bastan(yg(kay('o/ocean_wave-2'), 200)); return sonla(kat((g, 0, .22), (r, .15, .35), (N1(w)[:ns(1.1)] * can_(ns(1.1), .3, .2, .4), .5, .16), boy=n / SR), .04, .35)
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
    q = ((160, 2100, 4, 3800, 5.6), (420, 2800, 5, 1500, 6.4), (900, 3000, 5, 620, 6.8), (110, 1500, 6, 6500, 5.0))[i]; tohum(940 + i); n = ns(q[4]); t = np.arange(n) / SR; y = _gurle(n, q[0], q[1], q[2], q[3], 50 + i); y = y / np.max(np.abs(y)); y = sik(y, -20, 2.6, .002, .2); k = K1(('o/thunder-1', 'w/cinematic-thunder-massive', 'o/thunder-1', 'w/cinematic-thunder-big')[i], (.95, .8, .7, .9)[i]); g = ag(renkli(n, 1.6, 25), 150, 2); g = g / np.std(g) * zarf([(0, 0), (.15, .7), (1.2, 1), (3., .5), (q[4], 0)], n) * np.clip(1 + .5 * yavas(n, 2.2), .1, 3)
    y = kat((y, 0, 1.), (k, .05, .75), (g, 0, .14), boy=n / SR); return sonla(yansit(doygun(dolgun(y, .7), 1.7), VADI, .28), .001 if i in (0, 3) else .05, 1.5)[:n]
def cig(i):  # çığ
    tohum(948); n = ns(7.4); z = zarf([(0, 0), (.4, .25), (2.6, 1), (4.6, .8), (6.3, .2), (7.4, 0)], n); u = ag(renkli(n, 1.5, 28), 320, 1); u = u / np.std(u) * np.clip(1 + .35 * yavas(n, 7), .1, 3); h = bant(n, 500, 5000, 1) * np.clip(1 + .4 * yavas(n, 14), .1, 3); y = z * (u + .30 * h) + yagmur_tas(n, 'iri', 7 * z) * .7 + yagmur_tas(n, 'orta', 16 * z) * .35; ekle(y, _patla(ns(1.4), .6, .9, 2.2), .02, .8); return sonla(yansit(doygun(dolgun(y, .5), 1.6), VADI, .2), .002, 1.2)[:n]
# ---- hayvanlar ---- hepsi gerçek kayıt
def koyun(i): tohum(950 + i); x = K1(f'o/sheep-{i + 1}', (.96, 1., .94)[i]); return sonla(yansit(raf(yg(x, 140), 2600, 2, .7), ACIK, .06), .004, .2)
def inek(i): x = K1('o/cow-1', (1., .9)[i]); return sonla(yansit(yg(x, 80), ACIK, .08), .01, .3)
def at(i): x = K1('o/horse-1', (1., .91)[i]); return sonla(yansit(yg(x, 120), ACIK, .08), .01, .3)
def marti(i): x = K1(('o/seagull-2', 'o/seagull-4', 'o/seagull-5')[i]); return sonla(yansit(yg(x, 500, 2), ACIK, .22), .01, .3)
def karga(i): x = K1(('o/crow-1', 'p/misc_crow')[i], (.97, .93)[i]); y = np.zeros(ns(1.7)); ekle(y, x, 0); ekle(y, bant_hiz(x, .97), .62, .8); return sonla(yansit(yg(y, 350, 2), ACIK, .22), .005, .3)
# ---- insan sesi ---- harmonik toplam + gırtlak biçimi + pürüz; sözcük yok
UNLU = {'a': ((850, 110, 1.), (1300, 130, .75), (2700, 200, .45), (3600, 260, .28), (4600, 350, .12)), 'e': ((620, 100, 1.), (1750, 140, .6), (2600, 200, .5), (3650, 260, .28), (4600, 350, .1)), 'o': ((600, 100, 1.), (950, 120, .7), (2550, 220, .28), (3500, 260, .18), (4500, 350, .07)), 'u': ((420, 90, 1.), (900, 120, .4), (2400, 220, .15), (3400, 260, .1), (4500, 350, .04))}
def insan(f0, unlu, e, puruz=.3, hava=.12, boy=1., bask=.7):  # f0: örnek başına Hz; unlu: 'a' ya da ('a','o'); e: güç
    n = len(f0); F = max(6, int(n / SR * 110)); ti = np.linspace(0, n - 1, F).astype(int); f0 = f0 * (1 + .012 * yavas(n, 14) + .02 * puruz * yavas(n, 70)); fk = f0[ti]; K_ = int(min(48, 9000 / f0.min())); u = np.linspace(0, 1, F); A_ = np.zeros((K_, F)); a0, a1 = UNLU[unlu[0]], UNLU[unlu[-1]]
    for k in range(1, K_ + 1): f = fk * k / boy; A_[k - 1] = k ** -(1.25 - bask) * (_form_(f, a0) * (1 - u) + _form_(f, a1) * u)
    y = C._topla(n, float(SR), f0, A_, F); ph = 2 * np.pi * np.cumsum(f0 / 2) / SR; r = 1 + puruz * (.5 * np.sin(ph) + .6 * np.clip(yavas(n, 68), -1.4, 1.4)); b = R.standard_normal(n); nz = sum(g * svf(b, c * boy, 5) for c, w, g in a0); return (y / np.std(y) * np.clip(r, 0, 3) + hava * nz / np.std(nz)) * e
_form_ = lambda f, F: sum(a / (1 + ((f - c) / w) ** 2) for c, w, a in F) + .02
def _bagir(f, sn, unlu, tepe=.25, puruz=.3, boy=1., dusus=.72, bas='h'):  # bir haykırış: perde tırmanır, tepede durur, düşer
    n = ns(sn + .12); T_ = sn; k = egri([(0, f * .74), (tepe * T_, f), (.62 * T_, f * .97), (T_, f * dusus)], n); e = can_(n, tepe * T_ + .03, tepe * T_ + .03, T_ * .62, 2.2) * np.minimum(1, np.arange(n) / ns(.018)); y = insan(k, unlu, e, puruz, .16, boy); h = bant(n, 900, 5200, 1) * np.exp(-((np.arange(n) / SR - .02) / .025) ** 2) * .35 if bas == 'h' else 0; return sonla(y + h, .002, .06)
def ciglik(i):  # korku çığlığı, uzaktan geçerken; kan yok
    tohum(960 + i); f, sn, u, b, p = ((520, .95, 'ao', 1., .55), (640, .8, 'a', 1.06, .7), (430, 1.15, 'ae', .96, .5), (560, .62, 'ea', 1.02, .6), (470, 1.0, 'oa', .98, .65))[i]; x = _bagir(f, sn, u, .18, p, b, .55); s = bant_hiz(kirp(kay('o/scream-1'), .35, 1.68), [(0, f / 1240 * 1.05), (sn * .7, f / 1240), (sn, f / 1240 * .7)])[:len(x)]; s = np.pad(s, (0, len(x) - len(s))); e = izle(x, .004, .03); s = s * (1 + .8 * np.clip(yavas(len(x), 55), -1.1, 1.5)) * e / (e.max() + 1e-9)
    y = x / np.std(x) + .55 * s / (np.std(s) + 1e-9); return sonla(yansit(doygun(raf(yg(y, 220), 2800, 3, .7), 1.6), ACIK, .16), .003, .35)
def bagir(i): tohum(970 + i); f, sn, u, b = ((255, .42, 'ea', 1.), (215, .5, 'oa', .95), (290, .36, 'ae', 1.05), (235, .62, 'ao', .98))[i]; x = _bagir(f, sn, u, .3, .28, b, .8); g = kay(f"o/zombie-{(5, 3, 5, 3)[i]}"); g = bant_hiz(g, (1.1, 1.05, 1.25, .95)[i]); y = kat((x / np.std(x), 0, 1), (g / np.std(g), 0, .32), boy=len(x) / SR); return sonla(yansit(yg(y, 130), ACIK, .15), .002, .3)
def _kalabalik(n, sayi, korku):
    y = np.zeros(n); N_ = n - ns(1.2)
    for k in range(sayi):
        u = ('a', 'ae', 'ao', 'e', 'o', 'oa', 'ea')[R.integers(7)]; ince = R.random() < (.30 if korku else .08); f = np.exp(r_(np.log(300), np.log(560))) if ince else np.exp(r_(np.log(150), np.log(285))); sn = r_(.25, .8 if korku else 1.1); x = _bagir(f, sn, u, r_(.15, .4), r_(.15, .5), r_(.9, 1.12), r_(.6, .9)); d = r_(.25, 1.); x = ag(x / np.std(x), 1800 + 5200 * d * d, 1); a = R.integers(0, N_) / SR; ekle(y, x, a, d ** 1.6)
    return y
def _halk(tohum_, korku):
    tohum(tohum_); n = ns(11.6); y = _kalabalik(n, 150 if korku else 135, korku); c = kay('o/crowd-1'); c = np.concatenate([c, c])[ns(1.):ns(1.) + n]; c = bant_hiz(c, .93 if korku else .86); c = np.resize(c, n); y = y / np.std(y) + (.75 if korku else .55) * c / np.std(c); g = np.zeros(n)
    for a in anlar(n, 5 if korku else 9): ekle(g, (N1(tas(r_(.05, .1))) if korku else demir(r_(1500, 3200), .10, ns(.2))), a, r_(.1, .6))
    y = yansit(yg(y, 170, 2) + (.6 if korku else .8) * g, ACIK, .5, .8)[:n]; return don(raf(y, 1500, 2, .6), 10.4, .9)
def panik(i): return _halk(980, True)
def cenk(i): return _halk(984, False)
def boru(i):  # savaş borusu: üç boynuz, kaba ve alçak; pirinç örneklerinden
    tohum(990 + i); K_ = (('D2', 'D2', 'A2'), ('D2', 'F2', 'D2'), ('Eb2', 'D2', 'A2'))[i]; sn = (2.7, 2.2, 3.2)[i]; n = ns(sn + 1.); y = np.zeros(n)
    for k, (nt, a, v) in enumerate(((K_[0], 0, 1.), (K_[1], .012, .9), (K_[2], .03, .55))): x = C.cal(('trombon', 'tuba', 'trombon')[k], nt, sn, v, ac=.03, kap=.35, kayik=k % 2, cent=(-7, 5, 3)[k]).mean(0); m = min(n, len(x)); y[:m] += x[:m] / np.std(x[:ns(1.)]) * v
    y = bant_hiz(y, [(0, .90), (.16, 1.0), (sn * .8, 1.0), (sn, .97), (sn + .5, .90)], n); y = np.pad(y, (0, n - len(y))); y = doygun(y * zarf([(0, .5), (.25, 1), (sn * .75, 1.1), (sn, .8), (sn + 1, 0)], n), 2.6, 3); y = raf(raf(y, 520, 5, .8), 1250, 4, .8); return sonla(yansit(yg(y, 60), VADI, .34), .012, 1.2)[:ns(sn + 2.2)]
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
    for q, p, g in ((520, -.6, .5), (742, .5, .4), (1180, .1, .22)): k = q * (1 + .05 * yavas(n, .35)); s = svf(svf(R.standard_normal(n), k, 26), k, 12); y = y + _gez(s / np.std(s) * np.clip(.4 + .9 * yavas(n, .3), 0, 3), p) * g
    return don(y + .10 * _ikiz(lambda: bant(n, 4000, 11000, 1) * np.clip(1 + .6 * yavas(n, .8), .1, 3), 1023, 1024), 14., 1.1)
def ort_firtina(i):
    n = ns(14.2); s = lambda x: x / np.std(x); r1 = np.resize(s(kay('o/rain-1')), n); r2 = np.resize(s(kay('o/rain-2')), n); w = _ikiz(lambda: 1. * _esinti(n, 70, 380, .5, .4) + .6 * _esinti(n, 350, 2000, .5, .6), 1030, 1031); h = _ikiz(lambda: bant(n, 1800, 9000, 1) * np.clip(1 + .3 * yavas(n, .7), .2, 2), 1032, 1033); return don(w + .5 * _gez(r1, -.5) + .5 * _gez(r2, .5) + .45 * h, 13., 1.1)
def ort_kul(i):
    n = ns(14.2)
    def f(): u = ag(renkli(n, 1.5, 25), 180, 2); return u / np.std(u) * np.clip(1 + .5 * yavas(n, .5) + .25 * yavas(n, 3), .1, 3) + .25 * _esinti(n, 200, 900, .4, .4) + .10 * _esinti(n, 2500, 9000, .5, .6)
    y = _ikiz(f, 1040, 1041); tohum(1042)
    for t, p, g in ((2.2, -.5, .8), (7.4, .4, 1.), (11.3, -.1, .6)): ekle(y, _gez(ag(_patla(ns(2.6), 1.3, .1, 3.), 420, 2), p), t, g * 1.4)
    return don(y + _gez(catirti(n, 5, (900, 5000)), .3) * .3, 13., 1.1)
def lav(i):
    tohum(1050); n = ns(9.2); y = .5 * _esinti(n, 60, 260, .4, 1.5) + .12 * _esinti(n, 2500, 9000, .5, 2.); B = [K1(f'o/bubbles-{k}', .30) for k in (1, 2, 3, 5)] + [K1(f'o/bubbles-{k}', .20) for k in (2, 3, 5)]
    for a in anlar(n, 3.4): x = B[R.integers(len(B))]; ekle(y, sonla(x[:ns(1.6)], .01, .3), a, r_(.4, 1.3))
    for a in anlar(n, 1.6): m = ns(.35); f = r_(45, 95); ekle(y, np.sin(2 * np.pi * np.cumsum(f * (1 + 1.3 * np.arange(m) / m)) / SR) * np.hanning(m), a, r_(.5, 1.4))
    return don(dolgun(y, .7), 8.4, .7)
SES = {k.__name__: dict(f=k, n=n, don=d) for k, n, d in ((ruzgar1, 1, 1), (ruzgar2, 1, 1), (ruzgar3, 1, 1), (dalis, 1, 1), (su_yala, 1, 1), (su_buyuk, 3, 0), (su_kucuk, 3, 0), (kiyi, 1, 1), (selale, 1, 1), (gicirti, 3, 0), (gok_gur, 4, 0), (cig, 1, 0), (koyun, 3, 0), (inek, 2, 0), (at, 2, 0), (marti, 3, 0), (karga, 2, 0), (ciglik, 5, 0), (bagir, 4, 0), (panik, 1, 1), (cenk, 1, 1), (boru, 3, 0), (ort_gol, 1, 1), (ort_liman, 1, 1), (ort_karli, 1, 1), (ort_firtina, 1, 1), (ort_kul, 1, 1), (lav, 1, 1))}
