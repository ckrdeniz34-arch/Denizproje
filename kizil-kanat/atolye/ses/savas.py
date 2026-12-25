"""Ateş, patlama, yıkım, savaş makineleri, oklar. Hepsi sentez ve CC0 kayıt katmanları"""
from sentez import *
from ejder import ates_doku, hirilti, _darbe, _cakil, cene, SES as EJ
N1 = lambda x: x / (np.max(np.abs(x)) + 1e-9)
K1 = lambda ad, h=1.: N1(bant_hiz(kay(ad), h) if h != 1 else kay(ad))
# ---- madde darbeleri ----
def tik_(n, sn=.004, hz=1200): return yg(R.standard_normal(n) * np.exp(-np.arange(n) / SR / sn), hz, 1)
def tas(r=.4, sert=1.):  # taş taşa vurur. r: yarıçap m
    f = 520 / r ** .62; n = ns(.10 + .34 * min(1.2, r)); K_ = 9; o = np.sort(R.uniform(.8, 5.2, K_)); m = kipler(f * o, .055 * r ** .35 / o ** .45 * R.uniform(.6, 1.4, K_), R.uniform(.3, 1, K_) / o ** .55, n); b = ag(tik_(n, .0035 + .009 * r, 90), min(15000, 5200 / r ** .45), 1); p = dus(150 / r ** .3, 58 / r ** .22, .10 + .16 * r, n, .02) * min(1.6, r * 1.7); return N1(m) * .5 + N1(b) * .8 * sert + p
def odun(f=320, t=.05, sert=1.):  # tahta
    n = ns(.28); o = np.array([1, 1.58, 2.24, 2.92, 3.7, 4.9, 6.3]) * R.uniform(.96, 1.05, 7); return N1(kipler(f * o, t / o ** .6, np.array([1, .8, .6, .5, .35, .3, .2]) * R.uniform(.5, 1.2, 7), n)) * .8 + tik_(n, .0022, 700) * .35 * sert
def kirac(kalin=1.):  # bir lif demeti kopar: şak + kıymık hışırtısı
    n = ns(.30); y = np.zeros(n); a = 0.
    for k in range(R.integers(3, 8)): ekle(y, odun(r_(260, 760) / kalin, r_(.018, .045), 1.4), a, r_(.35, 1) * (1 if k else 1.2)); a += r_(.003, .028)
    c = catirti(n, 420 * np.exp(-np.arange(n) / SR / .06), (1500, 8000), 1.2, (.0005, .002), .8); return N1(y) + .3 * N1(c) + .8 * ag(tik_(n, .006, 120), 6000 / kalin, 1) * .5
def demir(f, t60, n, sert=1.): o = np.array([1, 1.47, 2.09, 2.56, 3.39, 4.08, 5.25, 6.7, 8.1]) * R.uniform(.985, 1.015, 9); return N1(kipler(f * o, t60 / o ** .5 * R.uniform(.7, 1.2, 9), R.uniform(.35, 1, 9) / o ** .25, n)) + .4 * sert * tik_(n, .0015, 2500)
def gicir(n, f, form=((330, 7, 1.), (760, 9, .9), (1480, 10, .6), (2900, 10, .25)), jit=.05, shim=.25):  # yapışıp kayan ip ya da tahta
    p = _darbe(n, np.broadcast_to(np.asarray(f, float), (n,)).copy(), jit, shim, float(SR), int(R.integers(1 << 30))); s = sg.fftconvolve(p, np.exp(-np.arange(200) / 22.) * np.sin(np.arange(200) * .5))[:n]; y = sum(g * svf(s, c * (1 + .04 * yavas(n, 3)), q) for c, q, g in form); return y / (np.std(y) + 1e-9)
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
    t = np.arange(n) / SR; b = R.standard_normal(n); f = svf(b, egri([(0, 11000 / koyu), (.05, 5200 / koyu), (.30, 1500 / koyu), (1.0 * boy, 420), (2.6 * boy, 150)], n), .62, 'alcak'); e = np.minimum(1, t / .002) * (np.exp(-t / (.07 * boy)) * 1.5 + .8 * np.exp(-t / (.33 * boy)) + .25 * np.exp(-t / (.9 * boy))) * (1 + .22 * yavas(n, 16)); govde = np.tanh(f * e * 1.6)
    s = tik_(n, .0025, 900) * cak * 1.3; p = dus(135, 31, 1.15 * boy, n, .07) * 1.25 + .6 * dus(230, 64, .4 * boy, n, .045); g = ag(renkli(n, 1.6), 170, 2); g = g / np.std(g) * np.exp(-t / (.55 * boy)) * np.minimum(1, t / .04); return govde + s + p + .30 * g
def patlama(i):
    tohum(600 + i); n = ns((2.9, 3.2, 2.7)[i]); x = _patla(n, (1., 1.15, .88)[i], (1., .7, 1.3)[i], (1., 1.25, .9)[i]); t = np.arange(n) / SR
    k = (('p/misc_cineboom', .95, .02, .9), ('w/cinematic-thunder-massive', .9, .0, 1.), ('f/firework-4', .62, .0, 1.))[i]; r = K1(k[0], k[1]); r = bastan(r)[:n]; al = ates_doku(n, .6, 1.2, 26); al = al * can_(n, .16, .10, .62, 1.); m = yagmur_tas(n, 'ufak', 30 * can_(n, .75, .3, .6)) * .28 + .3 * catirti(n, 70 * can_(n, .5, .25, .7), (700, 6000))
    y = kat((x, 0, 1), (sonla(r, .001, .6), k[2], k[3]), (al, 0, .24), (m, 0, .6), boy=n / SR); return sonla(yansit(doygun(dolgun(y, .5), 2.3), ACIK, .16), .0005, .7)[:n]
def fici(i):
    tohum(610 + i); n = ns(2.0); x = _patla(n, .62, 1.6, .85); g = bastan(K1('o/gunshot-1', (.8, .68)[i]))[:ns(1.2)]; y = kat((x, 0, 1), (sonla(g, .0005, .5), 0, .9), (ates_doku(n, .5, 1.3, 30) * can_(n, .14, .08, .5), 0, .26), boy=n / SR)
    for k in range(7): ekle(y, kirac(r_(.7, 1.3)), .02 + abs(R.normal(0, .16)) + .05 * k, .5 * r_(.3, 1))
    ekle(y, zincir(ns(.8), 22), .22, .10); return sonla(yansit(doygun(dolgun(y, .5), 2.2), ACIK, .14), .0005, .5)[:n]
def tutustu(i):
    tohum(616 + i); n = ns(1.15); t = np.arange(n) / SR; x = ates_doku(n, .9, 1.2, 14); f = svf(x, egri([(0, 380), (.14, 3800), (.3, 5200), (1.1, 1600)], n), .7, 'alcak') * can_(n, .19, .10, .5, 1.1); p = dus(120, 62, .25, n, .05) * np.clip((t - .06) / .05, 0, 1); return sonla(f + .7 * p, .02, .35)
def ates(i):  # koca bir yangın, yakından
    tohum(620); n = ns(9.4); a = ates_doku(n, .75, .55, 0) * np.clip(1 + .25 * yavas(n, 1.2), .4, 2); c = catirti(n, 26 * np.clip(1 + .7 * yavas(n, .8), .1, 4), (600, 7500), 1., (.0008, .005), 1.15); pat = np.zeros(n)
    for a_ in anlar(n, 2.1): ekle(pat, N1(kirac(r_(.5, 1.1))), a_, np.exp(R.normal(-1.1, .6)))
    r1 = np.resize(N1(yg(kay('o/campfire-1'), 60)), n); r2 = np.resize(N1(np.concatenate([kay('o/campfire-2'), kay('o/campfire-3')])), n); return don(yg(.62 * a + .75 * c / np.std(c) * .22 + 1.5 * pat + .8 * r1 + .9 * r2, 45), 8.6, .7)
def orman_atesi(i):
    tohum(624); n = ns(10.2); a = ates_doku(n, 1.2, .8, 0); u = bant(n, 110, 900, 1) * np.clip(1 + .35 * yavas(n, 2.2), .2, 2); c = catirti(n, 95 * np.clip(1 + .5 * yavas(n, 1.1), .2, 3), (500, 6500), 1.1, (.0007, .004), 1.2); pat = np.zeros(n)
    for a_ in anlar(n, 5.5): ekle(pat, N1(kirac(r_(.6, 1.7))), a_, np.exp(R.normal(-1.3, .7)))
    return don(yg(a * .7 + .5 * u + .20 * c / np.std(c) + 1.1 * pat, 45), 9.4, .7)
def cizirti(i):
    tohum(630 + i); n = ns(2.1); t = np.arange(n) / SR; b = bant(n, 2600, 13000, 1); k = np.clip(1 + .55 * yavas(n, 55) + .3 * yavas(n, 140), .05, 3); r = N1(kirp(kay('f/frying_sizzle-2'), 2 + 5 * i, 4.2 + 5 * i)); y = b * k * (np.exp(-t / .12) * .9 + np.exp(-t / .62)) * np.minimum(1, t / .006) + 2.2 * np.concatenate([r, np.zeros(n)])[:n] * np.exp(-t / .8); bl = np.zeros(n)
    for a in anlar(n, 34 * np.exp(-t / .7)): m = ns(.05); f0 = r_(260, 900); ekle(bl, np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.2 * np.arange(m) / m)) / SR) * np.hanning(m), a, r_(.1, .5))
    return sonla(y + .8 * bl + .5 * dus(130, 60, .18, n, .03), .001, .5)
# ---- taş yıkım ----
def tas_vur(i):
    tohum(640 + i); n = ns(1.25); L = taslar(); y = kat((N1(tas((.9, .7, 1.15)[i], 1.3)), 0, 1), (L['iri'][20 + i], .004, .7), (N1(tas(.45)), .018 + .01 * i, .5), (dus(105, 44, .34, n, .04), 0, 1.1), (_patla(n, .28, 1., 1.6), 0, .35), boy=n / SR); an = np.sort(.05 + np.abs(R.normal(0, .30, 30))); y += tane(n, L['cakil'] + L['ufak'], an, R.uniform(.8, 1.3, 30), .42 * np.exp(-an * 2.6) * R.uniform(.2, 1, 30)); y += .10 * tuz(n, can_(n, .06, .05, .32)); return sonla(doygun(dolgun(y, .5), 1.8), .0005, .35)
def _cokus(n, bas, sure, guc=1.):  # taş duvarın çöküşü: iri bloklar, orta taşlar, moloz, uğultu, toz
    z = lambda a, b, c, d: zarf([(0, 0), (bas, 0), (bas + a, 1), (bas + b, .85), (bas + c, .3), (bas + d, 0)], n); T_ = sure
    y = yagmur_tas(n, 'iri', 9 * guc * z(.10, .38 * T_, .62 * T_, .85 * T_), (.4, 1)) * 1.15 + yagmur_tas(n, 'orta', 26 * guc * z(.14, .5 * T_, .75 * T_, T_), (.15, .9)) * .62 + yagmur_tas(n, 'ufak', 60 * guc * z(.25, .55 * T_, .85 * T_, 1.15 * T_), (.08, .7)) * .30 + yagmur_tas(n, 'cakil', 90 * z(.4, .6 * T_, .95 * T_, 1.3 * T_), (.05, .6)) * .15
    u = ag(renkli(n, 1.7, 30), 260, 2); u = u / np.std(u) * z(.18, .45 * T_, .8 * T_, 1.25 * T_) * np.clip(1 + .4 * yavas(n, 9), .1, 3); return y + .42 * u + .11 * tuz(n, z(.3, .6 * T_, 1.0 * T_, 1.45 * T_))
def tas_yikil(i):
    tohum(650 + i * 7); T_ = (2.5, 3.1, 2.1)[i]; n = ns(T_ * 1.5); y = _cokus(n, .10, T_, (1., 1.1, 1.2)[i]); ekle(y, N1(tas(1.2, 1.4)), 0, 1.3); ekle(y, _patla(ns(.9), .4, .8, 1.8), .0, .55); ekle(y, N1(tas(1.0)), .16, .9); ekle(y, dus(80, 34, .8, ns(1.2), .08), .05, 1.3); return sonla(yansit(doygun(dolgun(sik(y, -14, 2.2), .5), 1.7), ACIK, .13), .001, .9)[:n]
def kule(i):
    tohum(670 + i * 5); n = ns(7.2); y = np.zeros(n); t = np.arange(n) / SR
    for a, g in ((0, 1), (.32, .7), (.75, .9), (1.05, .6)): ekle(y, N1(tas(r_(.8, 1.2), 1.5)), a + r_(0, .05), g); ekle(y, _patla(ns(.6), .25, 1., 1.7), a, .3 * g)
    g = gicir(ns(1.9), egri([(0, 26), (1.0, 38), (1.9, 74)], ns(1.9)), ((150, 6, 1.), (340, 8, .9), (720, 9, .6), (1500, 10, .3)), .10, .4) * can_(ns(1.9), 1.4, .9, .35); ekle(y, g, .15, .28); y += yagmur_tas(n, 'ufak', 26 * zarf([(0, 0), (.3, .5), (1.7, 1), (2.0, 0)], n)) * .35
    w = ag(renkli(n, 1.2), 900, 1); y += w / np.std(w) * can_(n, 1.95, .55, .25) * .35; C = _cokus(n, 1.95, 3.1, 1.35); y += C * 1.15; ekle(y, _patla(ns(2.4), 1.2, 1., 1.9), 1.97, 1.15); ekle(y, dus(74, 26, 1.7, ns(2.5), .11), 1.96, 2.1); ekle(y, _patla(ns(1.6), .8, .6, 2.4), 2.55, .6)
    return sonla(yansit(doygun(dolgun(sik(y, -13, 2.4), .6), 1.8), VADI, .22), .001, 1.8)[:n]
def moloz(i): tohum(690 + i); n = ns(2.1); y = yagmur_tas(n, 'cakil', 70 * can_(n, .25, .2, .8), (.1, 1)) * .8 + yagmur_tas(n, 'ufak', 22 * can_(n, .15, .1, .7), (.2, 1)) * .9 + yagmur_tas(n, 'orta', 5 * can_(n, .1, .1, .5)) * .7 + .06 * tuz(n, can_(n, .2, .15, .9)); return sonla(ag(y, 9000, 1), .003, .4)
def cam(i):
    tohum(700 + i); n = ns(1.5); t = np.arange(n) / SR; y = .9 * yg(tik_(n, .010, 1500), 1800, 1); an = np.sort(np.concatenate([np.abs(R.normal(0, .02, 16)), .03 + R.exponential(.24, 60)]))
    for a in an:
        f = np.exp(r_(np.log(1900), np.log(9500))); m = ns(.3); o = np.array([1, 2.32, 4.25]) * R.uniform(.97, 1.03, 3); ekle(y, kipler(f * o, np.array([.16, .09, .05]) * r_(.4, 1.6), [.9, .5, .3], m), a, .32 * np.exp(-a * 2.2) * r_(.15, 1))
    ekle(y, K1(f'f/porcelain-{2 + 2 * i}'), .002, .7); ekle(y, N1(tas(.12)), 0, .4); return sonla(y, .0003, .3)
def ahsap_kir(i):  # kalın kiriş kırılır
    tohum(710 + i * 3); n = ns(1.6); y = np.zeros(n); g = gicir(ns(.34), egri([(0, 42), (.34, 120)], ns(.34)), jit=.12, shim=.4) * can_(ns(.34), .27, .2, .06); ekle(y, g, 0, .10); a = .16 + .05 * i
    for k, d in enumerate((0, .045, .10, .19, .31)[:4 + i % 2]): ekle(y, N1(kirac(r_(1.2, 2.1) if k < 2 else r_(.8, 1.4))), a + d + r_(0, .02), (1.25, .9, .75, .5, .4)[k])
    for k in (1, 2): ekle(y, K1(f'o/twig_snap-{k}', (.34, .42, .3)[i]), a + .01 * k, .8)
    ekle(y, K1(f'i/impactPlank_medium_00{i}', .6), a + .02, .9); ekle(y, dus(125, 52, .26, ns(.6), .04), a, 1.); y += .45 * np.concatenate([np.zeros(ns(a)), catirti(n - ns(a), 150 * np.exp(-np.arange(n - ns(a)) / SR / .28), (900, 6500), 1.1, (.0006, .003), 1.)]); L = [N1(odun(r_(380, 900), .03)) for _ in range(12)]; an = np.sort(a + .3 + np.abs(R.normal(0, .3, 12))); y += tane(n, L, an, R.uniform(.8, 1.4, 12), R.uniform(.05, .28, 12)); return sonla(doygun(dolgun(y, .4), 1.6), .002, .35)
# ---- savaş makineleri ----
def _mandal(n, hiz, f, g=.8):  # dişli çark ve mandal
    y = np.zeros(n); t = .03
    while t < n / SR - .06: ekle(y, kat((demir(f * r_(.94, 1.06), .05, ns(.09)), 0, .7), (N1(odun(420, .02)), 0, .6)), t, g * r_(.7, 1.1)); t += 1 / hiz * r_(.92, 1.08)
    return y
def balista_kur(i): tohum(730 + i); n = ns(2.2); c = gicir(n, egri([(0, 34), (2.2, 66 + 8 * i)], n), jit=.06) * np.clip(1 + .5 * yavas(n, 6), .1, 2); return sonla(kat((_mandal(n, 8.5, 1900), 0, .8), (c, 0, .10), (zincir(n, 5), 0, .12), (K1('r/creak1', .5), .25, .18), (K1('r/creak3', .42), 1.2, .18), boy=n / SR), .02, .3)
def mancinik_kur(i): tohum(735); n = ns(2.6); c = gicir(n, egri([(0, 22), (2.6, 44)], n), ((180, 7, 1.), (420, 8, 1.), (900, 9, .6), (1900, 9, .25)), .07) * np.clip(1 + .5 * yavas(n, 4), .1, 2); return sonla(kat((_mandal(n, 5.2, 1250), 0, .8), (c, 0, .13), (K1('r/creak2', .36), .5, .22), (K1('o/hammer-2', .5), 1.9, .3), boy=n / SR), .02, .35)
def balista_nisan(i):  # tehlike işareti: ip gerilir, demir kilit oturur
    tohum(738 + i); n = ns(1.05); c = gicir(n, egri([(0, 52), (.62, 175), (.7, 190)], n), ((420, 7, 1.), (980, 8, 1.), (2100, 8, .7), (3600, 8, .3)), .035, .2) * can_(n, .60, .42, .05); d = demir(1480 + 90 * i, .42, ns(.6)); return sonla(kat((c, 0, .16), (d, .66, .75), (N1(odun(300, .05)), .655, .6), (demir(2650, .30, ns(.4)), .70, .22), boy=n / SR), .02, .25)
def _firlatma(n, boy=1.):  # kalın ip boşalır, kol gövdeye çarpar, ok çıkar
    ip = dus(230 / boy, 82 / boy, .20 * boy, n, .025) + .5 * dus(470 / boy, 170 / boy, .10, n, .02); y = kat((ip, .004, 1.1), (tik_(n, .004, 700), 0, 1.), (K1('o/whip-1', .62 / boy), 0, .5), (N1(odun(190 / boy, .07, 1.3)), .012 * boy, 1.1), (N1(odun(270 / boy, .05)), .021 * boy, .7), (K1('i/impactPlank_medium_004', .72 / boy), .012, 1.), (dus(118 / boy, 46 / boy, .30 * boy, n, .04), .012, 1.1), boy=n / SR); w = svf(R.standard_normal(n), egri([(0, 2600), (.10, 1500), (.45 * boy, 420)], n), .8) * can_(n, .035, .025, .20 * boy); return y + w / np.std(w[:ns(.2)]) * .22
def balista_at(i): tohum(740 + i); n = ns(1.15); y = _firlatma(n, (1., 1.12, .92)[i]); m = gicir(ns(.4), 62, jit=.15, shim=.5) * can_(ns(.4), .05, .04, .22); ekle(y, m, .07, .06); y += zincir(n, 22 * can_(n, .08, .05, .25)) * .10; return sonla(doygun(dolgun(y, .5), 1.7), .0005, .3)
def dev_balista(i): tohum(745 + i); n = ns(2.9); y = _firlatma(n, 1.7); ekle(y, _patla(ns(1.6), .55, 1.1, 1.5), .006, .75); ekle(y, _firlatma(ns(1.4), 1.3), .05, .6); ekle(y, N1(tas(1.1)), .03, .5); ekle(y, dus(92, 31, 1.1, ns(1.7), .08), .01, 1.5); y += zincir(n, 40 * can_(n, .16, .1, .55), (1100, 3300)) * .20; ekle(y, gicir(ns(.9), egri([(0, 60), (.9, 24)], ns(.9)), jit=.15, shim=.4) * can_(ns(.9), .1, .1, .5), .25, .07); return sonla(yansit(doygun(dolgun(y, .6), 2.), VADI, .20), .0005, .9)[:n]
def mancinik(i): tohum(750 + i); n = ns(1.9); y = kat((N1(odun(330, .05, 1.2)), .02, .7), (gicir(ns(.4), egri([(0, 70), (.4, 28)], ns(.4)), jit=.1) * can_(ns(.4), .1, .08, .2), .03, .09), boy=n / SR); w = svf(R.standard_normal(n), egri([(0, 220), (.30, 720), (.7, 240)], n), .8) * can_(n, .29, .15, .14); y += w / np.std(w[ns(.1):ns(.5)]) * .28; a = .37; ekle(y, _firlatma(ns(1.3), 1.45), a, 1.); ekle(y, N1(odun(150, .09, 1.2)), a + .01, .9); ekle(y, dus(96, 40, .45, ns(.8), .05), a, 1.2); ekle(y, K1('r/creak1', .4), a + .25, .22); ekle(y, zincir(ns(.8), 18), a + .05, .08); return sonla(doygun(dolgun(y, .5), 1.7), .003, .4)
# ---- mermiler ----
def civata_gec(i):  # kalın ok kulağın dibinden geçer: tepe 70. milisaniyede
    tohum(760 + i); m = ns(1.2); b = R.standard_normal(m); f = (980, 820, 1150)[i]; s = svf(b, f * (1 + .03 * yavas(m, 9)), 5) * 1.6 + .8 * svf(b, f * 2.05, 6) + .5 * bg(b, 260, 3800, 1) + .22 * yg(b, 4000, 1); ph = 2 * np.pi * np.cumsum(74 * (1 + .1 * yavas(m, 8))) / SR; s *= 1 + .45 * np.sin(ph); n = ns(.62); y = doppler(s, (118, 104, 126)[i], (2.6, 3.2, 2.2)[i], .075, n, 1.15); p = dus(150, 60, .09, n, .02) * can_(n, .078, .018, .05); return sonla(y / np.max(np.abs(y)) + .35 * p, .008, .18)
def ok_gec(i): tohum(765 + i); m = ns(1.); b = R.standard_normal(m); f = (2300, 2750, 1950)[i]; s = svf(b, f, 6) * 1.5 + .45 * yg(b, 2500, 1); n = ns(.42); y = doppler(s, 62, 1.4 + .3 * i, .07, n, 1.2); return sonla(y, .006, .12)
def ok_vizilti(i):
    tohum(770 + i); n = ns(1.7); y = np.zeros(n)
    for k in range(17): a = np.clip(R.normal(.62, .28), .05, 1.4); x = ok_gec(k % 3); ekle(y, bant_hiz(N1(x), r_(.8, 1.25)), a - .07, r_(.2, 1))
    return sonla(y + .10 * bant(n, 900, 5000, 1) * can_(n, .62, .3, .4), .01, .3)
def _yay(f=150): n = ns(.34); t = np.arange(n) / SR; return N1(kipler(f * np.array([1, 2.02, 3.05, 4.1, 5.2]), [.10, .07, .045, .03, .02], [1, .7, .5, .3, .2], n) * np.minimum(1, t / .0015) + .5 * tik_(n, .0025, 900) + .6 * N1(odun(f * 3.1, .03)) + .25 * bant(n, 900, 6000, 1) * np.exp(-t / .045))
def ok_at(i): tohum(775 + i); return sonla(ag(_yay((150, 172, 138, 160)[i]), 8000, 1), .0005, .1)
def yaylim(i):
    tohum(780 + i); n = ns(1.25); y = np.zeros(n)
    for k in range(26): ekle(y, bant_hiz(_yay(r_(118, 190)), r_(.9, 1.1)), abs(R.normal(0, .075)) + .01, r_(.25, 1))
    w = svf(R.standard_normal(n), egri([(0, 1400), (.25, 2600), (1.2, 900)], n), .7) * can_(n, .16, .09, .42); return sonla(y * .5 + w / np.std(w) * .35, .001, .35)
def yay_ger(i):
    tohum(785 + i); n = ns(1.1); y = np.zeros(n)
    for k in range(5): m = ns(r_(.4, .7)); c = gicir(m, egri([(0, r_(50, 80)), (m / SR, r_(120, 190))], m), ((700, 8, 1.), (1500, 9, .8), (3100, 9, .4)), .08, .4) * can_(m, m / SR * .6, .25, .12); ekle(y, c, r_(0, .4), r_(.3, 1))
    return sonla(y, .03, .2)
def ok_yagmuru(i):
    tohum(790 + i); n = ns(1.6); y = np.zeros(n)
    for a in np.sort(.02 + R.exponential(.24, 30)):
        if a > 1.35: continue
        x = N1(odun(r_(520, 1150), .035, 1.4)) if R.random() < .6 else kat((N1(tas(r_(.05, .12))), 0, 1), (demir(r_(2600, 4200), .07, ns(.1)), 0, .35)); ekle(y, x, a, r_(.2, 1) * np.exp(-a * .8))
        if R.random() < .4: ekle(y, N1(odun(r_(700, 1300), .03)), a + r_(.05, .14), r_(.1, .4))
    return sonla(y, .001, .3)
def ok_saplan(i): tohum(795 + i); n = ns(.42); t = np.arange(n) / SR; ti = N1(odun((390, 450, 350)[i], .05)) ; y = kat((K1('i/impactPunch_heavy_002', 1.35), 0, .7), (ti, .002, .5), (tik_(n, .002, 1500), 0, .6), boy=n / SR); y += .22 * np.sin(2 * np.pi * (92 + 9 * i) * t) * np.exp(-t / .09) * (1 + np.sin(2 * np.pi * 31 * t)); return sonla(y, .0005, .12)
def civata_saplan(i):  # ağır ok ejderhanın postuna saplanır
    tohum(800 + i); n = ns(.85); k = K1(f'i/impactPunch_heavy_00{i + 1}', .7); y = kat((k, 0, 1.2), (K1('i/impactSoft_heavy_003', .9), .003, .9), (dus(165, 50, .24, n, .03), 0, 1.3), (N1(cene(i)), .001, .55), (tik_(n, .005, 500), 0, .8), (K1(f'o/squish-{2 + i}', .6), .02, .20), (demir(1150, .12, ns(.3)), .003, .18), boy=n / SR); return sonla(doygun(dolgun(y, .5), 2.), .0004, .3)
def civata_yer(i):
    tohum(805 + i); n = ns(1.0); t = np.arange(n) / SR; y = kat((N1(odun(210, .06, 1.4)), 0, 1.), (N1(tas(.35)), .001, .8), (dus(135, 60, .16, n, .03), 0, .8), (demir(1700, .10, ns(.2)), 0, .22), boy=n / SR); tw = sum(np.sin(2 * np.pi * f * t) * a for f, a in ((148, 1), (296, .5), (447, .25))) * np.exp(-t / .16) * (1 + .9 * np.sin(2 * np.pi * (25 + 3 * i) * t)); y += .22 * tw; an = np.sort(.04 + np.abs(R.normal(0, .2, 14))); y += tane(n, taslar()['cakil'], an, R.uniform(.8, 1.3, 14), .35 * R.uniform(.2, 1, 14)); return sonla(y, .0004, .3)
def demir_sek(i): tohum(810 + i); n = ns(1.1); m = ns(1.4); f = (2150, 1750, 2600)[i]; s = kipler(f * np.array([1, 1.52, 2.27, 2.91]), [.8, .6, .4, .3], [1, .6, .5, .3], m) + .15 * svf(R.standard_normal(m), f, 9); z = doppler(np.concatenate([np.zeros(400), s]), 46, 3.5, .02, n, .7); return sonla(kat((demir(f * .62, .35, ns(.6)), 0, .8), (tik_(n, .002, 2500), 0, 1.), (z * .8 / (np.max(np.abs(z)) + 1e-9), .004, .75), (N1(tas(.2)), 0, .5), boy=n / SR), .0004, .35)
def fici_gec(i): tohum(815 + i); m = ns(3.2); s = ates_doku(m, .9, 1.2, 22); ph = 2 * np.pi * np.cumsum(5.5 * (1 + .05 * yavas(m, 3))) / SR; s *= 1 + .55 * np.sin(ph); n = ns(1.7); y = doppler(s, 44, 4. + i, .55, n, 1.1); return sonla(raf(y, 900, 3, .5), .08, .5)
def carpma(i):  # koca gövde kayaya sürter
    tohum(820 + i); n = ns(1.35); y = kat((K1('i/impactPunch_heavy_000', .5), 0, 1.), (K1('i/impactSoft_heavy_004', .7), .004, 1.), (dus(105, 38, .4, n, .05), 0, 1.4), (N1(tas(.9)), .005, .7), (N1(kay('burun1')[ns(.3):ns(.9)]), .06, .35), boy=n / SR); s = svf(R.standard_normal(n), 900 * (1 + .3 * yavas(n, 14)), 1.2) * np.clip(1 + yavas(n, 40), 0, 3) * can_(n, .16, .09, .3); y += .11 * s / np.std(s) + yagmur_tas(n, 'ufak', 45 * can_(n, .2, .12, .4)) * .35 + yagmur_tas(n, 'cakil', 50 * can_(n, .35, .2, .45)) * .25; return sonla(doygun(dolgun(y, .5), 1.8), .0005, .4)
def can(i):  # çan kulesi: hızlı alarm. Döngü dört vuruş
    tohum(830); f = 311.; o = np.array([.5, .502, 1, 1.004, 1.19, 1.193, 1.5, 2., 2.006, 2.52, 3.01, 4.18, 5.43, 6.8, 8.2]); g = np.array([.5, .4, .42, .3, .7, .5, .25, 1, .7, .35, .6, .42, .3, .2, .12]); d = np.array([7, 7, 3.6, 3.6, 3., 3., 2.2, 1.7, 1.7, 1.2, 1., .7, .5, .35, .25]); N_ = ns(2.72); m = ns(7.); y = np.zeros(N_)
    for k, (a, v) in enumerate(((0, 1), (.66, .82), (1.36, .96), (2.03, .8))):
        x = kipler(f * o * (1 + .0006 * (k % 2)), d, g * (np.array([.8, .9][k % 2]) ** np.arange(15) * v), m) + 1.1 * v * tik_(m, .003, 1500) + .5 * v * demir(f * 5.1, .06, m); i0 = ns(a)
        for s in range(0, m, N_): z = x[s:s + N_]; j = (i0 + np.arange(len(z))) % N_; np.add.at(y, j, z)
    return y
SES = {k.__name__: dict(f=k, n=n, don=d) for k, n, d in ((patlama, 3, 0), (fici, 2, 0), (tutustu, 2, 0), (ates, 1, 1), (orman_atesi, 1, 1), (cizirti, 2, 0), (tas_vur, 3, 0), (tas_yikil, 3, 0), (kule, 2, 0), (moloz, 2, 0), (cam, 2, 0), (ahsap_kir, 3, 0), (balista_kur, 2, 0), (mancinik_kur, 1, 0), (balista_nisan, 2, 0), (balista_at, 3, 0), (dev_balista, 2, 0), (mancinik, 2, 0), (civata_gec, 3, 0), (ok_gec, 3, 0), (ok_vizilti, 2, 0), (ok_at, 4, 0), (yaylim, 2, 0), (yay_ger, 2, 0), (ok_yagmuru, 2, 0), (ok_saplan, 3, 0), (civata_saplan, 2, 0), (civata_yer, 2, 0), (demir_sek, 3, 0), (fici_gec, 2, 0), (carpma, 2, 0), (can, 1, 1))}
