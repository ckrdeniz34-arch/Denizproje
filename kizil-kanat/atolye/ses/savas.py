"""Ateş, patlama, yıkım, savaş makineleri, oklar. Hepsi sentez ve CC0 kayıt katmanları"""
from sentez import *
from ejder import ates_doku, hirilti, _darbe, _cakil, _vuu, cene, SES as EJ
N1 = lambda x: x / (np.max(np.abs(x)) + 1e-9)
K1 = lambda ad, h=1.: N1(bant_hiz(kay(ad), h) if h != 1 else kay(ad))
# ---- madde darbeleri ----
def tik_(n, sn=.004, hz=1200): return yg(R.standard_normal(n) * np.exp(-np.arange(n) / SR / sn), hz, 1)
def tas(r=.4, sert=1.):  # taş taşa vurur. r: yarıçap m
    f = 760 / r ** .45; n = ns(.12 + .36 * min(1.2, r)); K_ = 11; o = np.sort(R.uniform(.55, 4.6, K_)); m = kipler(f * o, .075 * r ** .3 / o ** .4 * R.uniform(.5, 1.5, K_), R.uniform(.3, 1, K_) / o ** .4, n); b = np.zeros(n); a = 0.
    for k in range(1 + int(R.integers(1, 4) * min(1, r * 1.6))): ekle(b, bg(tik_(n, .004 + .012 * r * r_(.6, 1.3), 90), 170 / r ** .3, min(15000, 6500 / r ** .35), 1), a, (1, .7, .5, .35)[k]); a += r_(.008, .03) * (1 + r)
    p = dus(150 / r ** .3, 62 / r ** .2, .10 + .14 * r, n, .02) * min(.75, r * .9); return N1(m) * .7 + N1(b) * .95 * sert + p
def odun(f=320, t=.05, sert=1.):  # tahta
    n = ns(.28); o = np.array([1, 1.58, 2.24, 2.92, 3.7, 4.9, 6.3]) * R.uniform(.96, 1.05, 7); return N1(kipler(f * o, t / o ** .6, np.array([1, .8, .6, .5, .35, .3, .2]) * R.uniform(.5, 1.2, 7), n)) * .8 + tik_(n, .0022, 700) * .35 * sert
def kirac(kalin=1.):  # bir lif demeti kopar: şak + kıymık hışırtısı
    n = ns(.30); y = np.zeros(n); a = 0.
    for k in range(R.integers(3, 8)): ekle(y, odun(r_(260, 760) / kalin, r_(.018, .045), 1.4), a, r_(.35, 1) * (1 if k else 1.2)); a += r_(.003, .028)
    c = catirti(n, 420 * np.exp(-np.arange(n) / SR / .06), (1500, 8000), 1.2, (.0005, .002), .8); return N1(y) + .3 * N1(c) + .8 * ag(tik_(n, .006, 120), 6000 / kalin, 1) * .5
def demir(f, t60, n, sert=1.): o = np.array([1, 1.47, 2.09, 2.56, 3.39, 4.08, 5.25, 6.7, 8.1]) * R.uniform(.985, 1.015, 9); return N1(kipler(f * o, t60 / o ** .5 * R.uniform(.7, 1.2, 9), R.uniform(.35, 1, 9) / o ** .25, n)) + .4 * sert * tik_(n, .0015, 2500)
def gicir(n, f, alt=260, ust=3400, duzensiz=.38, kip_=13, q=30, his=0.):  # yapışıp kayan ip ya da tahta: düzensiz sıçramalar gövdenin çok sayıda dar kipini çınlatır, arada takılır
    f = np.broadcast_to(np.asarray(f, float), (n,)); p = np.zeros(n); t = 0.; g = 1.
    while t < n - 2:
        i = int(t); g = .6 * g + .4 * np.exp(R.normal(0, .6)); p[i] += g; ar = SR / f[i] * np.exp(R.normal(0, duzensiz)); t += ar * (R.uniform(2.5, 6) if R.random() < .06 else 1)
    m = np.exp(np.sort(R.uniform(np.log(alt), np.log(ust), kip_))); y = np.zeros(n); s = p + .012 * R.standard_normal(n) * izle(p, .0005, .02) / (np.mean(izle(p, .0005, .02)) + 1e-9)
    for c in m: k = svf(s, c * (1 + .015 * yavas(n, 2)), q * R.uniform(.6, 1.6)); y += k / (np.std(k) + 1e-9) * R.uniform(.25, 1) * (c / alt) ** -.35
    if his: h = bg(R.standard_normal(n), 300, 5000, 1) * np.abs(y); y = y / (np.std(y) + 1e-9) + his * h / (np.std(h) + 1e-9)  # sürtünme hışırtısı: gıcırtıyı 'müzik' olmaktan çıkaran budur
    return y / (np.std(y) + 1e-9)
def zincir(n, yog, f=(1700, 4300)): 
    y = np.zeros(n)
    for a in anlar(n, yog): ekle(y, demir(np.exp(r_(np.log(f[0]), np.log(f[1]))), r_(.05, .16), ns(.14)), a, r_(.15, 1))
    return y
def tuz(n, e): return bant(n, 260, 3800, 1) * e  # toz, moloz hışırtısı
TASLAR = None
def taslar():
    global TASLAR
    if TASLAR is None: s = R; tohum(9001); TASLAR = {b: [N1(tas(r_(*a))) for _ in range(26)] for b, a in dict(iri=(.7, 1.3), orta=(.3, .65), ufak=(.08, .24), cakil=(.025, .075)).items()}; TASLAR['iri'] += [K1(f'o/ground_slam-{k}', .38) for k in (1, 2, 4)] + [K1(f'o/ice-{k}', .42) for k in (1, 2)]; TASLAR['orta'] += [K1(f'o/ground_slam-{k}', .62) for k in (1, 2, 4, 5)] + [K1(f'o/ice-{k}', .7) for k in (1, 2, 4)] + [K1('o/dig-1', .6)]; TASLAR['ufak'] += [K1(f'i/footstep_concrete_00{k}', .9) for k in range(5)] + [K1('o/ice-3', 1.), K1('o/dig-1', 1.)]; globals()['R'] = s
    return TASLAR
def yagmur_tas(n, tur, yog, g=(.25, 1), h=(.85, 1.18), son_kis=0): L = taslar()[tur]; an = anlar(n, yog); return tane(n, L, an, R.uniform(*h, len(an)), np.exp(R.uniform(np.log(g[0]), np.log(g[1]), len(an))))
# ---- patlama ----
def _patla(n, boy=1., cak=1., koyu=1.):
    t = np.arange(n) / SR; b = R.standard_normal(n); f = svf(b, egri([(0, 11000 / koyu), (.06, 4600 / koyu), (.28 * boy, 1250 / koyu), (.9 * boy, 430), (2.4 * boy, 170)], n), .62, 'alcak'); e = np.minimum(1, t / .002) * (np.exp(-t / (.085 * boy)) * 1.35 + .85 * np.exp(-t / (.42 * boy)) + .30 * np.exp(-t / (1.15 * boy))) * (1 + .24 * yavas(n, 15)); govde = np.tanh(f * e * 1.7)
    s = tik_(n, .0025, 900) * cak * 1.3; p = dus(135, 36, 1.0 * boy, n, .07) * .95 + .7 * dus(240, 70, .42 * boy, n, .045); g = ag(renkli(n, 1.5), 240, 2); g = g / np.std(g) * np.exp(-t / (.75 * boy)) * np.minimum(1, t / .04) * np.clip(1 + .35 * yavas(n, 9), .1, 3); return govde * 1.1 + s + p + .34 * g
def patlama(i):
    tohum(600 + i); n = ns((3.1, 3.3, 2.8)[i]); x = _patla(n, (1., 1.15, .85)[i], (1., .7, 1.3)[i], (1., 1.25, .9)[i])
    k = (('p/misc_cineboom', .92, .0, 1.5), ('w/cinematic-thunder-massive', .85, .0, 1.3), ('f/firework-4', .55, .0, 1.4))[i]; r = bastan(K1(k[0], k[1]))[:n]; k2 = (('o/gunshot-1', .5), ('p/misc_cineboom', .7), ('p/misc_cineboom', 1.15))[i]; r2 = bastan(K1(*k2))[:n]; al = ates_doku(n, .7, 1., 14) * can_(n, .22, .13, .80, 1.); m = yagmur_tas(n, 'ufak', 26 * can_(n, .85, .35, .6)) * .24 + .22 * catirti(n, 60 * can_(n, .6, .3, .7), (900, 6000), 1., (.0004, .002), .7)
    y = kat((x, 0, 1), (sonla(r, .001, .6), k[2], k[3]), (sonla(r2, .001, .6), 0, .7), (al, 0, .30), (m, 0, .6), boy=n / SR); return sonla((yansit(doygun(dolgun(y, .5), 2.2), ACIK, .18)[:n]) * zarf([(0, 1), (.7, .95), (1.5, .5), (2.3, .2), (n / SR, 0)], n), .0005, .3)
def fici(i):
    tohum(610 + i); n = ns(2.0); x = _patla(n, .62, 1.6, .85); g = bastan(K1('o/gunshot-1', (.8, .68)[i]))[:ns(1.2)]; y = kat((x, 0, 1), (sonla(g, .0005, .5), 0, .9), (ates_doku(n, .5, 1.3, 30) * can_(n, .14, .08, .5), 0, .26), boy=n / SR)
    for k in range(7): ekle(y, kirac(r_(.7, 1.3)), .02 + abs(R.normal(0, .16)) + .05 * k, .5 * r_(.3, 1))
    ekle(y, zincir(ns(.8), 22), .22, .10); return sonla(yansit(doygun(dolgun(y, .5), 2.2), ACIK, .14), .0005, .5)[:n]
def tutustu(i):
    tohum(616 + i); n = ns(1.15); t = np.arange(n) / SR; x = ates_doku(n, .9, 1.2, 14); f = svf(x, egri([(0, 380), (.14, 3800), (.3, 5200), (1.1, 1600)], n), .7, 'alcak') * can_(n, .19, .10, .5, 1.1); p = dus(120, 62, .25, n, .05) * np.clip((t - .06) / .05, 0, 1); return sonla(f + .7 * p, .02, .35)
def ates(i):  # koca bir yangın, yakından
    tohum(620); n = ns(9.4); a = ates_doku(n, .75, .8, 34) * np.clip(1 + .22 * yavas(n, 1.2), .4, 2); pat = np.zeros(n)
    for a_ in anlar(n, 1.6): ekle(pat, N1(kirac(r_(.5, 1.1))), a_, np.exp(R.normal(-.6, .5)))
    r2 = np.resize(N1(np.concatenate([kay('o/campfire-2'), kay('o/campfire-3')])), n); return don(yg(a + 1.6 * pat + 1.2 * r2, 45), 8.6, .7)
def orman_atesi(i):
    tohum(624); n = ns(8.8); a = ates_doku(n, 1.3, 1., 78) * np.clip(1 + .25 * yavas(n, .9), .4, 2); u = bant(n, 110, 700, 1) * np.clip(1 + .35 * yavas(n, 2.2), .2, 2); pat = np.zeros(n)
    for a_ in anlar(n, 4.5): ekle(pat, N1(kirac(r_(.6, 1.7))), a_, np.exp(R.normal(-.8, .6)))
    return don(yg(a + .45 * u + 1.7 * pat, 45), 8.0, .7)
def _cizir(to, kz, bz, lo, hi, d2, bul, kh, ds):  # ateş suya değer: tıslama, buhar, kaynama
    tohum(to); n = ns(2.1); t = np.arange(n) / SR; b = bant(n, lo, hi, 1); k = np.clip(1 + .35 * yavas(n, 55) + .2 * yavas(n, 140), .05, 3); r = kay('f/frying_sizzle-2'); a = int(R.integers(ns(1.), len(r) - ns(3.) * max(1, kh))); r = N1(bant_hiz(r[a:a + ns(2.3 * max(1, kh))], kh)); r = np.concatenate([r, np.zeros(n)])[:n]
    y = bz * b * k * (np.exp(-t / .12) * .9 + np.exp(-t / d2)) * np.minimum(1, t / .006) + kz * r * np.exp(-t / (d2 * 1.3)); bl = np.zeros(n)
    for a in anlar(n, 46 * np.exp(-t / .6)): m = ns(r_(.008, .02)); f0 = r_(500, 1900); ekle(bl, (np.sin(2 * np.pi * np.cumsum(f0 * (1 + .5 * np.arange(m) / m)) / SR) + .8 * R.standard_normal(m)) * np.hanning(m), a, r_(.05, .3))
    return sonla(y + bul * bl + ds * dus(130, 60, .18, n, .03), .001, .5)
def cizirti(i): return _cizir(*((9547, 3.65, .256, 3400., 11800., .857, .0549, 1.05, .0331), (6170, 3.75, .165, 1080., 10900., .766, .0825, .698, .161))[i])
# ---- taş yıkım ----
def tas_vur(i):
    tohum(640 + i); n = ns(1.25); L = taslar(); y = kat((N1(tas((.9, .7, 1.15)[i], 1.3)), 0, 1), (L['iri'][20 + i], .004, .7), (N1(tas(.45)), .018 + .01 * i, .5), (dus(105, 44, .34, n, .04), 0, 1.1), (_patla(n, .28, 1., 1.6), 0, .35), boy=n / SR); an = np.sort(.05 + np.abs(R.normal(0, .30, 30))); y += tane(n, L['cakil'] + L['ufak'], an, R.uniform(.8, 1.3, 30), .42 * np.exp(-an * 2.6) * R.uniform(.2, 1, 30)); y += .10 * tuz(n, can_(n, .06, .05, .32)); return sonla(doygun(dolgun(y, .5), 1.8), .0005, .35)
def _cokus(n, bas, sure, guc=1.):  # taş duvarın çöküşü: iri bloklar tek tek duyulur, aralarında orta taşlar, moloz, uğultu, toz
    z = lambda a, b, c, d: zarf([(0, 0), (bas, 0), (bas + a, 1), (bas + b, .85), (bas + c, .3), (bas + d, 0)], n); T_ = sure
    y = yagmur_tas(n, 'iri', 8 * guc * z(.10, .38 * T_, .62 * T_, .85 * T_), (.35, 1.3)) * 1.25 + yagmur_tas(n, 'orta', 26 * guc * z(.14, .5 * T_, .75 * T_, T_), (.12, 1.1)) * .75 + yagmur_tas(n, 'ufak', 52 * guc * z(.25, .55 * T_, .85 * T_, 1.15 * T_), (.06, .8)) * .42 + yagmur_tas(n, 'cakil', 60 * z(.4, .6 * T_, .95 * T_, 1.3 * T_), (.05, .7)) * .22
    u = ag(renkli(n, 1.7, 30), 240, 2); u = u / np.std(u) * z(.18, .45 * T_, .8 * T_, 1.25 * T_) * np.clip(1 + .5 * yavas(n, 9), .1, 3); return y + .27 * u + .075 * tuz(n, z(.3, .6 * T_, 1.0 * T_, 1.45 * T_))
def _ezilme(n, bas, i, uz):  # gerçek kırılma kayıtları ağırlaştırılmış: duvarın dokusu
    q = (('o/ice-2', .36, .0, 1.2), ('o/ice-1', .42, .35, 1.), ('s/explosionCrunch_004', .52, .05, .95), ('s/explosionCrunch_002', .42, .30, .9), ('o/ice-2', .55, uz * .45, .8), ('o/ground_slam-2', .30, uz * .30, .8)); y = np.zeros(n)
    for k, (a, h, t, g) in enumerate(q): x = yg(K1(a, h * (1., .92, 1.1)[(i + k) % 3]), 45, 2); ekle(y, sonla(x, .002, .3), bas + t, g)
    return y * zarf([(0, 1), (bas + uz * .8, 1), (bas + uz * 1.4, 0)], n)
def tas_yikil(i):
    tohum(650 + i * 7); T_ = (2.4, 2.9, 2.0)[i]; n = ns(T_ * 1.5); y = .85 * _cokus(n, .10, T_, (1., 1.05, 1.15)[i]) + 1.15 * _ezilme(n, .02, i, T_); ekle(y, N1(tas(1.2, 1.4)), 0, 1.4); ekle(y, _patla(ns(.9), .4, .8, 1.8), .0, .5); ekle(y, N1(tas(1.0)), .16, 1.); ekle(y, dus(80, 36, .7, ns(1.2), .08), .05, .9); return sonla(yansit(vurgu(doygun(dolgun(y, .5), 1.8), .2), ACIK, .16), .001, .8)[:n]
def kule(i):
    tohum(670 + i * 5); n = ns(6.4); y = np.zeros(n)
    for a, g in ((0, 1), (.30, .7), (.55, .5), (.82, .9), (1.12, .7), (1.36, 1.)): ekle(y, N1(tas(r_(.7, 1.2), 1.5)), a + r_(0, .05), g); ekle(y, _patla(ns(.6), .25, 1., 1.7), a, .25 * g); ekle(y, N1(kirac(1.8)), a + .02, .5 * g)
    ekle(y, sonla(K1('o/ice-1', .5)[:ns(1.7)], .01, .4), .1, .7); g = gicir(ns(1.7), egri([(0, 26), (.9, 44), (1.7, 120)], ns(1.7)), 140, 2200, .45) * can_(ns(1.7), 1.25, .8, .35) * np.clip(1 + .6 * yavas(ns(1.7), 7), 0, 3); ekle(y, g, .15, .10); y += yagmur_tas(n, 'ufak', 26 * zarf([(0, 0), (.3, .5), (1.6, 1), (1.9, 0)], n)) * .40 + yagmur_tas(n, 'orta', 6 * zarf([(0, 0), (.6, .4), (1.6, 1), (1.9, 0)], n)) * .5
    w = svf(R.standard_normal(n), egri([(0, 200), (1.2, 260), (1.8, 760), (2.1, 300), (6.9, 200)], n), .7); y += w / np.std(w) * can_(n, 1.80, .5, .2) * .22; T_ = 1.88; y += _cokus(n, T_, 2.7, 1.3) * 1.05 + 1.5 * _ezilme(n, T_, i, 2.7); ekle(y, _patla(ns(2.4), 1.1, 1.2, 1.7), T_, 1.2); b = bastan(K1('p/misc_cineboom', .8)); ekle(y, b, T_ - .55, .9); ekle(y, dus(78, 28, 1.5, ns(2.4), .11), T_, 1.5); ekle(y, N1(tas(1.3, 1.6)), T_, 1.6); ekle(y, _patla(ns(1.5), .7, .8, 2.), T_ + .52, .6); ekle(y, N1(tas(1.2, 1.4)), T_ + .52, 1.1)
    return sonla(yansit(vurgu(doygun(dolgun(sik(y, -12, 2.), .6), 1.8), .2), VADI, .26), .001, 1.6)[:n]
def _moloz(to, r1, r2, r3, tz, kes, ek, sk):  # arkadan dökülen kırıntı
    tohum(to); n = ns(2.2); e = can_(n, .22, .18, .85); y = yagmur_tas(n, 'cakil', r1 * e, (.15, .8)) * .9 + yg(yagmur_tas(n, 'ufak', r2 * can_(n, .15, .1, .75), (.2, .8)), 170, 1) * .85 + yg(yagmur_tas(n, 'orta', r3 * can_(n, .08, .08, .45), (.3, .7)), 120, 1) * .7 + tz * tuz(n, can_(n, .2, .15, .9))
    x = yg(K1('o/ice-2', .8), 200, 2); ekle(y, sonla(x[:ns(1.8)], .002, .6), .03, ek); return sonla(ag(sik(y, sk, 2.5), kes, 1), .003, .4)
def moloz(i): return _moloz(*((2422, 125., 22.6, 1.67, .0556, 3680., 1.19, -21.3), (44, 307., 26.6, 1.23, .0594, 6370., .918, -17.2))[i])
def cam(i):
    tohum(700 + i); n = ns(1.5); t = np.arange(n) / SR; y = .9 * yg(tik_(n, .010, 1500), 1800, 1); an = np.sort(np.concatenate([np.abs(R.normal(0, .02, 16)), .03 + R.exponential(.24, 60)]))
    for a in an:
        f = np.exp(r_(np.log(1900), np.log(9500))); m = ns(.3); o = np.array([1, 2.32, 4.25]) * R.uniform(.97, 1.03, 3); ekle(y, kipler(f * o, np.array([.16, .09, .05]) * r_(.4, 1.6), [.9, .5, .3], m), a, .32 * np.exp(-a * 2.2) * r_(.15, 1))
    ekle(y, K1(f'f/porcelain-{2 + 2 * i}'), .002, .7); ekle(y, N1(tas(.12)), 0, .4); return sonla(y, .0003, .3)
def ahsap_kir(i):  # kalın kiriş kırılır
    tohum(710 + i * 3); n = ns(1.6); y = np.zeros(n); g = gicir(ns(.34), egri([(0, 60), (.34, 190)], ns(.34)), 320, 4200, .4) * can_(ns(.34), .27, .2, .06); ekle(y, g, 0, .10); a = .16 + .05 * i
    for k, d in enumerate((0, .045, .10, .19, .31)[:4 + i % 2]): ekle(y, N1(kirac(r_(1.2, 2.1) if k < 2 else r_(.8, 1.4))), a + d + r_(0, .02), (1.25, .9, .75, .5, .4)[k])
    for k in (1, 2): ekle(y, K1(f'o/twig_snap-{k}', (.34, .42, .3)[i]), a + .01 * k, .8)
    ekle(y, K1(f'i/impactPlank_medium_00{i}', .6), a + .02, .9); ekle(y, dus(125, 52, .26, ns(.6), .04), a, 1.); y += .45 * np.concatenate([np.zeros(ns(a)), catirti(n - ns(a), 150 * np.exp(-np.arange(n - ns(a)) / SR / .28), (900, 6500), 1.1, (.0006, .003), 1.)]); L = [N1(odun(r_(380, 900), .03)) for _ in range(12)]; an = np.sort(a + .3 + np.abs(R.normal(0, .3, 12))); y += tane(n, L, an, R.uniform(.8, 1.4, 12), R.uniform(.05, .28, 12)); return sonla(doygun(dolgun(y, .4), 1.6), .002, .35)
# ---- savaş makineleri ----
def _mandal(n, hiz, f, g=.8):  # dişli çark ve mandal
    y = np.zeros(n); t = .03
    while t < n / SR - .06: ekle(y, kat((demir(f * r_(.94, 1.06), .05, ns(.09)), 0, .7), (N1(odun(420, .02)), 0, .6)), t, g * r_(.7, 1.1)); t += 1 / hiz * r_(.92, 1.08)
    return y
def _cark(n, to, sert, tf, of, ot, od, df, dt, de, hiz, f0, gi, zi):  # dişli çark ve mandal: ayarlar sınıflandırıcıyla arandı ("Ratchet, pawl", "Gears", "Mechanisms")
    tohum(to); y = np.zeros(n); t = .03; T_ = n / SR
    while t < T_ - .1: ekle(y, kat((tik_(ns(.05), sert, tf), 0, 1.), (N1(odun(of * r_(.95, 1.05), ot)), 0, od), (demir(df * r_(.94, 1.06), dt, ns(.09)), 0, de)), t, r_(.7, 1.1)); t += 1 / hiz * r_(.92, 1.08)
    c = gicir(n, egri([(0, f0), (T_, f0 * 2.2)], n), 223, 3774, .125, 11, 46, .75) * np.clip(1 + .8 * yavas(n, 12), .02, 2.5); return sonla(kat((y, 0, .8), (c, 0, gi), (zincir(n, 5), 0, zi), boy=T_), .02, .3)
def balista_kur(i): return _cark(ns(2.2), *((6668, .00266, 1890., 339., .041, .137, 946., .0424, .215, 12.6, 27.2, .0289, .0599), (7201, .00235, 1400., 453., .0483, .333, 1120., .0245, .166, 11.1, 33., .15, .0241))[i])
def mancinik_kur(i): return _cark(ns(2.2), 8114, .00117, 2380., 483., .0116, .271, 2150., .0296, .272, 6.8, 22.5, .0811, .0363)
def balista_nisan(i):  # tehlike işareti: ip gerilir, demir kilit oturur
    tohum(738 + i); n = ns(1.05); c = gicir(n, egri([(0, 70), (.62, 260), (.7, 290)], n), 520, 4600, .22, 11, 34) * can_(n, .60, .42, .05); d = demir(1480 + 90 * i, .42, ns(.6)); return sonla(kat((c, 0, .16), (d, .66, .75), (N1(odun(300, .05)), .655, .6), (demir(2650, .30, ns(.4)), .70, .22), boy=n / SR), .02, .25)
def _firlatma(n, boy=1., ipg=.95):  # kalın ip boşalır, kollar gövdeye çarpar, ok çıkar
    f = 112 / boy; ip = kipler(f * np.array([1, 2.01, 3.03, 4.07, 5.12, 6.2, 7.4]), np.array([.20, .16, .12, .09, .07, .05, .04]) * boy ** .5, [1, .9, .75, .55, .4, .28, .2], n) * np.minimum(1, np.arange(n) / 40) * (1 + .5 * np.sin(2 * np.pi * 57 / boy * np.arange(n) / SR)); sr = sonla(K1('o/whip-1', .62 / boy)[:ns(.10 * boy)], .0005, .07 * boy)
    y = kat((N1(ip), .003, ipg), (tik_(n, .0035, 500), 0, .9), (sr, 0, .42), (N1(odun(185 / boy, .08, 1.4)), .011 * boy, 1.2), (N1(odun(265 / boy, .06, 1.2)), .019 * boy, .9), (N1(odun(410 / boy, .045)), .027 * boy, .5), (K1('i/impactPlank_medium_004', .72 / boy), .011, 1.1), (dus(118 / boy, 46 / boy, .24 * boy, n, .04), .011, .95), boy=n / SR); w = svf(R.standard_normal(n), egri([(0, 2400), (.08, 1300), (.30 * boy, 420)], n), .8) * can_(n, .04, .02, .13 * boy); return y + w / np.std(w[:ns(.2)]) * .13
def _balis(to, boy, ipg, gc, zn, vuu, vh, od, ds):  # ağır balista: ip boşalır, kollar takoza vurur, ok havayı yırtar
    tohum(to); n = ns(1.15); y = _firlatma(n, boy, ipg); ekle(y, gicir(ns(.4), 85, 300, 3000, his=.5) * can_(ns(.4), .05, .04, .22), .07, gc); y += zincir(n, 22 * can_(n, .08, .05, .25)) * zn; ekle(y, N1(odun(140 / boy, .10, 1.2)), .012, od); ekle(y, dus(104, 42, .34, ns(.7), .04), .010, ds); y += vuu * raf(_vuu('w/whoosh-medium-hard', vh, .11, n), 2200, -4, .7, 'ust'); return sonla(doygun(dolgun(y, .5), 1.7), .0005, .3)
def balista_at(i): return _balis(*((5934, .971, .228, .183, .0559, .548, .713, .573, 1.43), (7540, 1.23, .362, .126, .0141, .773, .949, 1.26, .994), (9241, 1.15, .415, .0563, .0585, .568, 1.14, 1.22, 1.4))[i])
def dev_balista(i): tohum(745 + i); n = ns(2.9); y = _firlatma(n, 1.7); ekle(y, _patla(ns(1.6), .55, 1.1, 1.5), .006, .75); ekle(y, _firlatma(ns(1.4), 1.3), .05, .6); ekle(y, N1(tas(1.1)), .03, .5); ekle(y, dus(92, 31, 1.1, ns(1.7), .08), .01, 1.5); y += zincir(n, 40 * can_(n, .16, .1, .55), (1100, 3300)) * .20; ekle(y, gicir(ns(.9), egri([(0, 80), (.9, 30)], ns(.9)), 170, 2400) * can_(ns(.9), .1, .1, .5), .25, .07); return sonla(yansit(doygun(dolgun(y, .6), 2.), VADI, .20), .0005, .9)[:n]
def _mancin(to, ipg, vuu, f1, od, ds, gc, zn):  # kol savrulur, takoza çarpar, taş gider
    tohum(to); n = ns(1.9); y = kat((N1(odun(330, .05, 1.2)), .02, .7), (gicir(ns(.4), egri([(0, 90), (.4, 40)], ns(.4)), 240, 2600, his=.5) * can_(ns(.4), .1, .08, .2), .03, .09), boy=n / SR); w = raf(_vuu('w/whoosh-medium-hard', f1, .27, n), 1900, -6, .7, 'ust'); y += w * vuu; a = .37
    ekle(y, _firlatma(ns(1.3), 1.45, ipg), a, 1.); ekle(y, N1(odun(150, .09, 1.2)), a + .01, od); ekle(y, dus(96, 40, .45, ns(.8), .05), a, ds); ekle(y, gicir(ns(.7), egri([(0, 60), (.7, 28)], ns(.7)), 200, 2200, his=.6) * can_(ns(.7), .15, .12, .35), a + .22, gc); ekle(y, zincir(ns(.8), 18), a + .05, zn); return sonla(doygun(dolgun(y, .5), 1.7), .003, .4)
def mancinik(i): return _mancin(*((6009, .237, 2.1, .453, .88, 1.17, .161, .0828), (7332, .13, 1.45, .524, .7, .883, .0508, .00526))[i])
# ---- mermiler ----
def civata_gec(i):  # kalın ok kulağın dibinden geçer: tepe 70. milisaniyede
    tohum(760 + i); m = ns(1.2); b = R.standard_normal(m); f = (980, 820, 1150)[i]; s = svf(b, f * (1 + .03 * yavas(m, 9)), 5) * 1.6 + .8 * svf(b, f * 2.05, 6) + .5 * bg(b, 260, 3800, 1) + .22 * yg(b, 4000, 1); ph = 2 * np.pi * np.cumsum(74 * (1 + .1 * yavas(m, 8))) / SR; s *= 1 + .20 * np.sin(ph); n = ns(.80); y = doppler(s, (112, 100, 120)[i], (3.6, 4.4, 3.2)[i], .085, n, 1.05); w = bg(R.standard_normal(n), 90, 420, 1) * can_(n, .09, .035, .12); return sonla(y / np.max(np.abs(y)) + .55 * w / np.max(np.abs(w)), .010, .25)
def ok_gec(i): tohum(765 + i); m = ns(1.2); b = R.standard_normal(m); f = (1700, 2050, 1450)[i]; s = svf(b, f * (1 + .02 * yavas(m, 11)), 7) * 1.5 + .30 * bg(b, 900, 6500, 1); s *= 1 + .3 * np.sin(2 * np.pi * np.cumsum(118 * (1 + .1 * yavas(m, 9))) / SR); n = ns(.55); y = doppler(s, 58, 3. + .5 * i, .10, n, 1.1); return sonla(y, .012, .16)
def _vizilti(to, say, yay_, h0, h1, his):  # ok sürüsü geçer
    tohum(to); L = [ok_gec(k) for k in range(3)]; tohum(to); n = ns(1.7); y = np.zeros(n)
    for k in range(int(say)): a = np.clip(R.normal(.62, yay_), .05, 1.4); ekle(y, bant_hiz(N1(L[k % 3]), r_(h0, h1)), a - .10, r_(.2, 1))
    return sonla(y + his * bant(n, 900, 5000, 1) * can_(n, .62, .3, .4), .01, .3)
def ok_vizilti(i): return _vizilti(*((1233, 8, .195, .606, 1.4, .0864), (8652, 7, .163, .733, 1.15, .0778))[i])
def _yay(f=150):  # yay kirişi: kısa, boğuk
    n = ns(.34); t = np.arange(n) / SR; return N1(kat((kipler(f * np.array([1, 2.02, 3.05, 4.1, 5.2]), [.10, .07, .045, .03, .02], [1, .7, .5, .3, .2], n) * np.minimum(1, t / .0015), 0, 1), (tik_(n, .0025, 900), 0, .5), (N1(odun(f * 3.1, .03)), 0, .6), (bant(n, 900, 6000, 1) * np.exp(-t / .045), 0, .16), boy=n / SR))
def ok_at(i): tohum(775 + i); return sonla(ag(_yay((150, 172, 138, 160)[i]), 8000, 1), .0005, .1)
def yaylim(i):
    tohum(780 + i); n = ns(1.25); y = np.zeros(n)
    for k in range(26): ekle(y, bant_hiz(_yay(r_(118, 190)), r_(.9, 1.1)), abs(R.normal(0, .075)) + .01, r_(.25, 1))
    w = svf(R.standard_normal(n), egri([(0, 1400), (.25, 2600), (1.2, 900)], n), .7) * can_(n, .16, .09, .42); return sonla(y * .5 + w / np.std(w) * .35, .001, .35)
def _yayger(to, say, f0, yuk, alt, ust, q, his):
    tohum(to); n = ns(1.); y = np.zeros(n)
    for k in range(say): m = ns(r_(.4, .7)); c = gicir(m, egri([(0, f0 * r_(.8, 1.2)), (m / SR, f0 * yuk)], m), alt, ust, .22, 11, q, his) * can_(m, m / SR * .6, .25, .12); ekle(y, c, r_(0, .35), r_(.3, 1))
    return sonla(y, .03, .2)
def yay_ger(i): return _yayger(*((993, 2, 81.6, 1.57, 859., 5320., 10.5, .526), (6661, 3, 110., 1.67, 965., 5150., 15.1, 1.02))[i])  # kirişler gerilir ("Creak")
def ok_yagmuru(i):
    tohum(790 + i); n = ns(1.6); y = np.zeros(n)
    for a in np.sort(.02 + R.exponential(.24, 30)):
        if a > 1.35: continue
        x = N1(odun(r_(520, 1150), .035, 1.4)) if R.random() < .6 else kat((N1(tas(r_(.05, .12))), 0, 1), (demir(r_(2600, 4200), .07, ns(.1)), 0, .35)); ekle(y, x, a, r_(.2, 1) * np.exp(-a * .8))
        if R.random() < .4: ekle(y, N1(odun(r_(700, 1300), .03)), a + r_(.05, .14), r_(.1, .4))
    return sonla(y, .001, .3)
def ok_saplan(i): tohum(795 + i); n = ns(.42); t = np.arange(n) / SR; ti = N1(odun((390, 450, 350)[i], .05)) ; y = kat((yg(K1('i/impactPunch_heavy_002', 1.35), 110, 2), 0, .55), (ti, .002, .85), (tik_(n, .002, 1500), 0, .9), (bant(n, 380, 1700, 1) * np.exp(-t / .018), 0, .30), (N1(K1('i/impactSoft_heavy_001', 1.5)), .001, .4), boy=n / SR); y += .08 * np.sin(2 * np.pi * (92 + 9 * i) * t) * np.exp(-t / .07) * (1 + np.sin(2 * np.pi * 31 * t)); return sonla(y, .0005, .12)
def civata_saplan(i):  # ağır ok ejderhanın postuna saplanır
    tohum(800 + i); n = ns(.85); k = K1(f'i/impactPunch_heavy_00{i + 1}', .7); y = kat((yg(k, 60, 1), 0, .9), (K1('i/impactSoft_heavy_003', .9), .003, 1.), (dus(165, 50, .24, n, .03), 0, .75), (dus(520, 210, .10, n, .02), 0, .55), (bant(n, 320, 1500, 1) * np.exp(-np.arange(n) / SR / .045), .002, .34), (N1(cene(i)), .001, .9), (tik_(n, .005, 500), 0, 1.), (K1(f'o/squish-{2 + i}', .6), .02, .20), (demir(1150, .12, ns(.3)), .003, .18), boy=n / SR); return sonla(doygun(dolgun(y, .5), 2.), .0004, .3)
def civata_yer(i):
    tohum(805 + i); n = ns(1.0); t = np.arange(n) / SR; y = kat((N1(odun(210, .06, 1.4)), 0, 1.), (N1(tas(.35)), .001, .8), (dus(135, 60, .16, n, .03), 0, .8), (demir(1700, .10, ns(.2)), 0, .22), boy=n / SR); tw = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((148, 1), (296, .5), (447, .25))) * np.exp(-t / .13) * (1 + .7 * np.sin(2 * np.pi * (25 + 3 * i) * t)); y += .06 * tw; an = np.sort(.04 + np.abs(R.normal(0, .2, 14))); y += tane(n, taslar()['cakil'], an, R.uniform(.8, 1.3, 14), .35 * R.uniform(.2, 1, 14)); return sonla(y, .0004, .3)
def demir_sek(i):  # demir uç pula ya da taşa çarpar, vızlayıp gider
    tohum(810 + i); n = ns(.85); f = (2350, 2900, 1980)[i]; t = np.arange(n) / SR; z = svf(svf(R.standard_normal(n), egri([(0, 5600), (.10, 4300), (.5, 2300), (.85, 1900)], n), 12), egri([(0, 5600), (.10, 4300), (.5, 2300), (.85, 1900)], n), 8); z = z / np.std(z) * can_(n, .05, .03, .30); k = K1(f'i/impactMetal_heavy_00{(1, 3, 0)[i]}', 1.1); return sonla(kat((k, 0, .8), (demir(f, .15, n), 0, .8), (demir(f * 1.71, .09, ns(.4)), .001, .6), (demir(f * .43, .10, ns(.4)), .001, .4), (tik_(n, .002, 2200), 0, .9), (z, .004, .10), (N1(tas(.18)), 0, .45), boy=n / SR), .0004, .3)
def fici_gec(i): tohum(815 + i); m = ns(3.2); s = ates_doku(m, .9, 1.2, 22); ph = 2 * np.pi * np.cumsum(5.5 * (1 + .05 * yavas(m, 3))) / SR; s *= 1 + .55 * np.sin(ph); n = ns(1.7); y = doppler(s, 44, 4. + i, .55, n, 1.1); return sonla(raf(y, 900, 3, .5), .08, .5)
def carpma(i):  # koca gövde kayaya sürter
    tohum(820 + i); n = ns(1.35); y = kat((K1('i/impactPunch_heavy_000', .5), 0, 1.), (K1('i/impactSoft_heavy_004', .7), .004, 1.), (dus(105, 38, .4, n, .05), 0, 1.4), (N1(tas(.9)), .005, .7), (N1(kay('burun1')[ns(.3):ns(.9)]), .06, .35), boy=n / SR); s = svf(R.standard_normal(n), 900 * (1 + .3 * yavas(n, 14)), 1.2) * np.clip(1 + yavas(n, 40), 0, 3) * can_(n, .16, .09, .3); y += .11 * s / np.std(s) + yagmur_tas(n, 'ufak', 45 * can_(n, .2, .12, .4)) * .35 + yagmur_tas(n, 'cakil', 50 * can_(n, .35, .2, .45)) * .25; return sonla(doygun(dolgun(y, .5), 1.8), .0005, .4)
def can(i):  # kale çanı: hızlı alarm. Döngü dört vuruş
    tohum(830); f = 572.; o = np.array([.5, 1, 1.004, 1.19, 1.193, 1.5, 2., 2.006, 2.52, 2.66, 3.01, 4.18, 5.43, 6.8, 8.2]); g = np.array([.3, .3, .2, .5, .4, .2, .8, .6, .5, .5, 1, .9, .8, .6, .5]); d = 2.1 * np.array([2.6, 1.9, 1.9, 1.9, 1.9, 1.4, 1.4, 1.4, 1.0, .9, .9, .65, .45, .3, .22]); N_ = ns(2.72); m = ns(6.5); y = np.zeros(N_)
    for k, (a, v) in enumerate(((0, 1), (.66, .82), (1.36, .96), (2.03, .8))):
        x = kipler(f * o * (1 + .0008 * (k % 2)), d, g * (np.array([.92, 1.])[k % 2] ** np.arange(15) * v), m) + .7 * v * tik_(m, .003, 1500); x[:ns(.2)] += .6 * v * demir(f * 5.1, .05, ns(.2)); x = kat((x, 0, 1), (sum(np.roll(x, ns(q)) * w * (np.arange(m) > ns(q)) for q, w in ((.083, .22), (.19, .15))), 0, 1), boy=m / SR); i0 = ns(a)
        for s_ in range(0, m, N_): z = x[s_:s_ + N_]; j = (i0 + np.arange(len(z))) % N_; np.add.at(y, j, z)
    return y
SES = {k.__name__: dict(f=k, n=n, don=d) for k, n, d in ((patlama, 3, 0), (fici, 2, 0), (tutustu, 2, 0), (ates, 1, 1), (orman_atesi, 1, 1), (cizirti, 2, 0), (tas_vur, 3, 0), (tas_yikil, 3, 0), (kule, 2, 0), (moloz, 2, 0), (cam, 2, 0), (ahsap_kir, 3, 0), (balista_kur, 2, 0), (mancinik_kur, 1, 0), (balista_nisan, 2, 0), (balista_at, 3, 0), (dev_balista, 2, 0), (mancinik, 2, 0), (civata_gec, 3, 0), (ok_gec, 3, 0), (ok_vizilti, 2, 0), (ok_at, 4, 0), (yaylim, 2, 0), (yay_ger, 2, 0), (ok_yagmuru, 2, 0), (ok_saplan, 3, 0), (civata_saplan, 2, 0), (civata_yer, 2, 0), (demir_sek, 3, 0), (fici_gec, 2, 0), (carpma, 2, 0), (can, 1, 1))}
