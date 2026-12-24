"""Efektler 3: taş, bölge savaşı, dünya, arayüz ve döngüler (dongu=True: baştan sona dikişsiz)."""
from efekt2 import *
D = lambda *a: [hz(q) for q in a]
def zincir(sn, n, f=(1300, 3800), g=1):  # kopan zincir halkaları
    y = np.zeros(ns(sn)); t = 0
    for k in range(n): ekle(y, metal(r_(*f), ns(.30), r_(.06, .16), 1, 7), t, r_(.35, 1) * g * .5); ekle(y, tik(ns(.006), 4000, .003), t, .35); t += sn / n * r_(.35, .85)
    return y
def alev(sn=.45, g=1):  # alev tutuşur: fup + çıtırtı
    n = ns(sn); y = svf(renkli(n, .7), np.concatenate([np.geomspace(300, 1500, ns(.05)), np.geomspace(1500, 420, n - ns(.05))]), .9) * zarf([(0, 0), (.03, 1), (.09, .6), (sn, 0, -1.5)], n) * (1 + .4 * yavas(n, 22)); return g * (norm(y, 1) + .35 * norm(tane(sn, lambda t: 70, 0, (1600, 5200), (.003, .010), (.05, 1), 'kuru'), 1) * zarf([(0, 1), (sn, .1)], n))
@ses('nobet_dustu', 1, -2)
def _(i):  # zincir gerilir, kopar, kırbaç gibi geri savrulur; taş levha patlar; ateş senin renginde tutuşur
    y = np.zeros(ns(2.1)); ekle(y, zincir(.22, 6), 0, .7); ekle(y, tik(ns(.012), 2500, .008), .16, 1.0); ekle(y, metal(740, ns(.8), .55, .8, 11, 71), .16, .55); ekle(y, norm(savurma(.42, .14, 300, 2600, 1.8, 2.6, .25, .3), 1), .17, .7); ekle(y, norm(yirt(.06, 1400, 5200, 1800), 1), .305, .35)
    ekle(y, yumruk(.6, s1=300, so=4.2, st=.20, d1=560, d2=125, dt=.28, dg=1, ag=1, kf=520, kg=.7, dolu=2.1), .38, .95); [ekle(y, kaya(r_(260, 620), 1, .22), .38 + .028 * k + r_(0, .01), .5) for k in range(6)]; ekle(y, cakil_(1.0, 330, .22), .42, .42); ekle(y, alev(.8), .62, .5)
    for k, q in enumerate(('D5', 'A5', 'D6')): ekle(y, cam(hz(q), ns(1.2), .95, 1, tut=(1, .4, .12, .04, 0)), .64 + .07 * k, .13)
    return odali(np.tanh(y * 1.15), AVLU, .35, .2)
@ses('muhur_kirildi', 1, -1.5)
def _(i):
    y = np.zeros(ns(2.6)); [ekle(y, zincir(.3, 7), t, .5) for t in (0, .09)]; ekle(y, yumruk(.8, s1=260, so=4.5, st=.26, d1=620, d2=105, dt=.36, dg=1, ag=1.2, kf=460, kg=.8, dolu=2.2), .24, 1); ekle(y, darbe(108, 36, .9, ns(1.2), .09), .24, .7); [ekle(y, kaya(r_(210, 560), 1, .26), .24 + .03 * k + r_(0, .015), .55 * .94 ** k) for k in range(10)]; ekle(y, norm(tane(1.6, lambda t: 420 * np.exp(-t / .34), 0, (380, 3600), (.008, .05), (.05, .8)), 1), .28, .5)
    for k, q in enumerate(('D4', 'A4', 'D5', 'A5')): ekle(y, cam(hz(q), ns(1.9), 1.7, 1, tut=(1, .45, .15, .05, 0)), .30 + .05 * k, .16)
    return odali(np.tanh(y * 1.15), SALON, .28, .3)
@ses('nota', 1, -6)
def _(i):  # can taşa akar: kalimba gibi yumuşak cam, re5. Hız çarpanıyla dizide yükselir
    n = ns(1.0); t = np.arange(n) / SR; f = hz('D5'); y = kip([f, f * 1.003, f * 2.0, f * 5.4, f * 8.9], [.8, .7, .4, .10, .04], [1, .5, .22, .16, .08], n) * np.minimum(1, t / .002); ekle(y, patla(ns(.03), 900, 3500, .012), 0, .12); ekle(y, norm(svf(renkli(ns(.35), .3), np.geomspace(900, 3200, ns(.35)), 3) * np.linspace(0, 1, ns(.35)) ** 2, 1), 0, .0); return odali(y, SALON, .30, .35)
def emis_(sn, kurt):  # bütün hava içeri emilir; vampirde tek kalp vuruşu, kurtta tek soluk. Son 40 ms sessiz
    y = np.zeros(ns(sn)); n = ns(sn - .04); t = np.linspace(0, 1, n); e = t ** (2.6 if sn > 1 else 1.9); ekle(y, norm(svf(renkli(n, .3), np.geomspace(240, 4600, n), 1.8) * e, 1), 0, .62); y[:n] += .22 * norm(ag(renkli(n, 1.2), 420, 2) * t ** 1.5, 1)
    for q, g in (('D5', .16), ('A5', .13), ('D6', .10)): c = cam(hz(q), ns(sn + .4), 1.0, 1)[::-1][-n:]; ekle(y, norm(c * t ** 1.6, 1), 0, g)
    if kurt: m = ns(min(.6, sn * .8)); z = np.sin(np.linspace(0, np.pi, m)) ** 1.3; f = np.geomspace(700, 1700, m); ekle(y, norm((svf(renkli(m, .2), f, 3) + .5 * svf(beyaz(m), f * 1.9, 3)) * z, 1), sn - .04 - m / SR, .40)
    else: ekle(y, kalp1(True), sn * .42, 1.0); ekle(y, kalp1(False), sn * .42 + .17, .6)
    return sonla(y, .01, .012)
@ses('emis_v', 1, -3, kuyruk=.012)
def _(i): return emis_(1.45, 0)
@ses('emis_k', 1, -3, kuyruk=.012)
def _(i): return emis_(.75, 1)
@ses('uyandir', 1, -1)
def _(i):  # taş uyanır: dünya patlar, camlar re-la üstünde çınlar
    y = np.zeros(ns(2.7)); T = 0; ekle(y, yumruk(1.0, s1=220, so=6, st=.34, d1=700, d2=98, dt=.46, dg=1.1, ag=1.4, kf=420, kg=.6, dolu=2.2), T, 1.1); ekle(y, darbe(140, 33, 1.5, ns(2.0), .10), T, .9); ekle(y, davul(1), T, .8); [ekle(y, kaya(r_(200, 460), 1, .26), T + .01 + .03 * k, .35) for k in range(5)]
    for k, (q, g) in enumerate((('D3', .5), ('A3', .5), ('D4', .6), ('A4', .5), ('D5', .5), ('A5', .35), ('D6', .3))): ekle(y, cam(hz(q), ns(2.9), 2.6, 1, tut=(1, .4, .14, .05, .02)), T + .006 * k, g * .30)
    m = ns(2.6); ekle(y, norm(svf(renkli(m, .5), np.geomspace(5200, 300, m), .8) * zarf([(0, 0), (.012, 1), (2.6, 0, -3.2)], m), 1), T, .55); return odali(np.tanh(y * 1.2), SALON, .30, .5)
def _(i):  # bütün hava içeri emilir, tek vuruş, .50 sn'de dünya patlar
    y = np.zeros(ns(3.6)); n = ns(.46); t = np.linspace(0, 1, n); e = t ** 2.6; ekle(y, norm(svf(renkli(n, .3), np.geomspace(260, 4200, n), 1.8) * e, 1), 0, .62); [ekle(y, (cam(hz(q), ns(.8), .8, 1)[::-1][-n:]) * t ** 1.3, 0, .16) for q in ('D5', 'A5', 'D6')]; ekle(y, kalp1(True), .10, .8); T = .50
    ekle(y, yumruk(1.0, s1=220, so=6, st=.34, d1=700, d2=98, dt=.46, dg=1.1, ag=1.4, kf=420, kg=.6, dolu=2.2), T, 1.1); ekle(y, darbe(140, 33, 1.5, ns(2.0), .10), T, .95); ekle(y, davul(1), T, .8); [ekle(y, kaya(r_(200, 460), 1, .26), T + .01 + .03 * k, .35) for k in range(5)]
    for k, (q, g) in enumerate((('D3', .5), ('A3', .5), ('D4', .6), ('A4', .5), ('D5', .5), ('A5', .35), ('D6', .3))): ekle(y, cam(hz(q), ns(2.9), 2.6, 1, tut=(1, .4, .14, .05, .02)), T + .006 * k, g * .30)
    m = ns(2.6); ekle(y, norm(svf(renkli(m, .5), np.geomspace(5200, 300, m), .8) * zarf([(0, 0), (.012, 1), (2.6, 0, -3.2)], m), 1), T, .55); return odali(np.tanh(y * 1.2), SALON, .30, .4)
def dalga_(kurt):  # yaprak ya da kanattan bir deniz: önden gelir, içinden geçer, uzaklaşır
    sn = 3.6; n = ns(sn); t = np.arange(n) / SR; e = np.interp(t, [0, .25, .62, 1.5, sn], [.05, .45, 1, .5, 0]) ** 1.3; y = np.zeros(n); f = np.interp(t, [0, .62, sn], [.7, 1.5, .6])
    for k, (c, q, g) in enumerate(((420, 1.4, .55), (900, 1.6, .9), (1900, 1.6, .8), (3900, 1.2, .40))): y += g * svf(renkli(n, .5), c * f * 2 ** (.25 * yavas(n, 1.2)), q) * (1 + .22 * yavas(n, 2.5)) * e ** (1 + .25 * k)
    y = norm(y, 1); p = np.interp(t, [0, .45, .9, 1.9, sn], [.1, .6, 1, .5, 0])
    if kurt: y += .14 * norm(kanatlar(sn, 7, [(0, .3), (.7, 1), (1.8, .5), (sn, 0)], .75, 1.6), 1); nt = ('D6', 'A5', 'B5', 'D7', 'F6', 'A6', 'G6', 'E6')
    else: y += .42 * norm(hisirti(sn, 420, 2300, 3.0, 3.2, .5, .4, 9, zar=[(0, 0), (.7, 1), (sn, 0, -1)]), 1); nt = ('D6', 'A5', 'Bb5', 'D7', 'F#6', 'A6', 'G6', 'Eb6')
    for k in range(18): a = .30 + 2.5 * (k / 18) ** 1.15 + r_(0, .06); ekle(y, cam(hz(nt[k % 8]) * (1 if k % 3 else .5), ns(.9), .6, 1, tut=(1, .3, .08, .02, 0)) * np.minimum(1, np.arange(ns(.9)) / 200), a, .11 * .95 ** k)
    for k in range(8): a = .42 + .22 * k; m = ns(.16); ekle(y, norm(svf(renkli(m, .3), np.geomspace(500, 2200, m), 2.4) * np.sin(np.linspace(0, np.pi, m)) ** 2, 1), a, .15 * .88 ** k)  # bitkiler fırlar
    return odali(np.tanh(y * 1.1), SALON, .28, .4)
@ses('dalga_v', 1, -3)
def _(i): return dalga_(0)
@ses('dalga_k', 1, -3)
def _(i): return dalga_(1)
@ses('lamba', 1, -9)
def _(i): y = np.zeros(ns(.62)); ekle(y, alev(.40), 0, .7); ekle(y, cam((hz('D5'), hz('A5'), hz('D6'))[i], ns(.8), .65, 1, tut=(1, .35, .1, .03, 0)) * np.minimum(1, np.arange(ns(.8)) / ns(.006)), .02, .30); return odali(y, SALON, .22, .2)
@ses('boru', 1, -4)
def _(i):  # uzaktan öküz boynuzu: do'dan re'ye tırmanır, dudak titrer
    sn = 2.1; n = ns(sn); t = np.arange(n) / SR; f = np.exp(np.interp(t, [0, .10, .38, .50, 1.75, sn], np.log(D('A2', 'C3', 'C3', 'D3', 'D3', 'C3')))); f *= 2 ** ((5 * yavas(n, 4) + 3 * yavas(n, 25)) / 1200); z = np.interp(t, [0, .09, .36, .43, .62, 1.6, sn], [0, .7, .85, .65, 1, .9, 0]); K_ = 34; F = 200; ti = np.linspace(0, n - 1, F).astype(int); G = np.zeros((K_, F)); a = z[ti]
    for k in range(1, K_ + 1): h = k * f[ti]; G[k - 1] = np.exp(-h / (420 + 900 * a ** 1.5)) * (1 + .9 * np.exp(-((h - 480) / 220) ** 2) + .7 * np.exp(-((h - 1150) / 350) ** 2)) * a
    y = topla(f, G) + .55 * topla(f * 1.0035, G * .9); y = np.tanh(norm(y, 1) * 1.6) * (1 + .10 * yavas(n, 30)); y += .05 * norm(svf(beyaz(n), 900, 1) * z, 1); return ag(odali(y, VADI, .38, .8, .75), 4200, 1)
@ses('cagil', 2, -4)
def _(i):  # sandık / küp parçalanır
    y = np.zeros(ns(.95)); ekle(y, yumruk(.3, s1=380, so=4, st=.09, d1=480, d2=170, dt=.13, ag=.5, kf=620, kg=.6, dolu=1.8), 0, .8)
    if i == 0: [ekle(y, tahta(r_(330, 1000), ns(.16), 1, r_(.05, .10)), .012 * k + r_(0, .012) + (.25 * r_(0, 1) if k > 6 else 0), r_(.35, .8) * (.6 if k > 6 else 1)) for k in range(13)]; ekle(y, norm(yirt(.10, 700, 2600, 1500), 1), .01, .35)
    else: [ekle(y, kip(r_(900, 2600) * np.array([1, 1.62, 2.41, 3.3]), r_(.05, .14), [1, .6, .4, .3], ns(.2)), .010 * k + r_(0, .01) + (.35 * r_(0, 1) if k > 7 else 0), r_(.2, .5)) for k in range(18)]; ekle(y, patla(ns(.12), 1500, 7000, .04), 0, .7)
    ekle(y, cakil_(.7, 130, .16, (900, 4200)), .05, .22); return odali(np.tanh(y * 1.1), AVLU, .3, .15)
def damlalar(sn, n, f=(420, 2200), g=1, t0=0, us=1):
    y = np.zeros(ns(sn))
    for _ in range(n): d = r_(.010, .032); ekle(y, kabarcik(ns(d * 1.5), np.exp(r_(np.log(f[0]), np.log(f[1]))), d, 1), t0 + (sn - t0 - .09) * r_(0, 1) ** us, r_(.1, 1) ** 2 * g)
    return y
@ses('su_adim', 2, -8)
def _(i): y = np.zeros(ns(.6)); m = ns(.32); ekle(y, norm(svf(renkli(m, .3), np.geomspace(900, 2300, m) * (1 + .2 * yavas(m, 20)), .9) * zarf([(0, 0), (.02, 1), (.32, 0, -2)], m) * (1 + .5 * yavas(m, 40)), 1), 0, .6); ekle(y, norm(damlalar(.5, 44, (900, 4200), us=1.6), 1), .02, .18); ekle(y, darbe(260, 130, .07, ns(.12), .02), 0, .4); return odali(y, AVLU, .2, .08)
@ses('su_dal', 1, -3)
def _(i): y = np.zeros(ns(1.9)); m = ns(1.3); ekle(y, yumruk(.4, s1=260, so=5, st=.16, d1=420, d2=120, dt=.2, ag=.9, kg=0, dolu=1.8), 0, .6); ekle(y, norm(svf(renkli(m, .4), np.interp(np.arange(m) / SR, [0, .08, .3, 1.3], [700, 2600, 1500, 700]), .7) * zarf([(0, 0), (.02, 1), (.16, .55), (.3, .75), (1.3, 0, -2)], m) * (1 + .4 * yavas(m, 30)), 1), .01, .9); ekle(y, norm(damlalar(1.8, 170, (700, 4200), t0=.12, us=1.8), 1), .02, .12); return odali(np.tanh(y * 1.1), AVLU, .28, .2)
@ses('tutulma', 1, -4, dosya='hikaye')
def _(i):  # dokuz ışık söner, dokuz ses iner
    y = np.zeros(ns(8.2)); L = ('D6', 'C6', 'A5', 'G5', 'F5', 'D5', 'C5', 'Bb4', 'A4')
    for k, q in enumerate(L):
        t = .60 * k + .05; f = hz(q); ekle(y, cam(f, ns(2.6), 2.0, 1, tut=(1, .5, .2, .08, .03)), t, .30); ekle(y, cam(f / 2, ns(2.6), 2.2, 1, tut=(1, .4, .1, 0, 0)), t, .24); ekle(y, darbe(330, 90, .3, ns(.5), .05), t, .42); m = ns(.5); ekle(y, norm(svf(renkli(m, .5), np.geomspace(2200, 240, m), 1.4) * zarf([(0, 0), (.02, 1), (.5, 0, -2)], m), 1), t, .22)
    n = ns(6.5); ekle(y, norm(ag(renkli(n, 1.4), 420, 2) * zarf([(0, 0), (4.8, 1), (5.4, .8), (6.5, 0)], n), 1), .6, .28); ekle(y, davul(1, .8), 5.55, .9); return odali(np.tanh(y * 1.1), SALON, .35, .6)
# ---- arayüz ----
@ses('dokun', 1, -10)
def _(i): y = np.zeros(ns(.12)); ekle(y, tahta(920, ns(.09), 1, .028), 0, 1); ekle(y, kip([1840, 2760], [.03, .02], [.4, .2], ns(.08)), 0, 1); return y
@ses('kart', 1, -6)
def _(i):  # sisten bir sayfa açılır
    y = np.zeros(ns(1.0)); m = ns(.5); ekle(y, norm(svf(renkli(m, .3), np.geomspace(500, 3200, m), 1.4) * zarf([(0, 0), (.2, 1), (.5, 0)], m) * (1 + .3 * yavas(m, 30)), 1), 0, .5); [ekle(y, cam(hz(q), ns(.8), .7, 1, tut=(1, .35, .1, .02, 0)), .10 + .05 * k, .22) for k, q in enumerate(('D5', 'G5', 'A5'))]; return odali(y, SALON, .3, .3)
@ses('kart_sec', 1, -5)
def _(i): y = np.zeros(ns(1.4)); ekle(y, tahta(760, ns(.1), 1, .04), 0, .6); [ekle(y, cam(hz(q), ns(1.2), 1.1, 1, tut=(1, .4, .12, .04, 0)), .012 * k, .22) for k, q in enumerate(('D5', 'A5', 'D6', 'A6'))]; ekle(y, darbe(330, 146, .3, ns(.5), .04), 0, .5); return odali(y, SALON, .3, .4)
# ---- çevreden tek sesler ----
@ses('baykus', 1, -9)
def _(i):  # huu ... hu, hu-hu, huuuu (titrek)
    y = np.zeros(ns(2.2)); L = ((0, .50, 1, 0), (.80, .12, .55, 0), (1.02, .95, 1, 1)) if i == 0 else ((0, .16, .7, 0), (.30, .16, .8, 0), (.62, .80, 1, 1))
    for t, sn, g, tr in L: n = ns(sn); u = np.linspace(0, 1, n); f = (784 if i == 0 else 740) * (1 + .035 * np.sin(np.pi * u ** .6) - .05 * u); e = np.sin(np.pi * u ** .6) ** 1.1 * (1 - (.38 * tr) * (.5 + .5 * np.sin(2 * np.pi * 13 * u * sn)) * np.clip(u * 3, 0, 1)); ekle(y, (topla(f, np.array([[1], [.10], [.06], [.015]])) + .14 * norm(svf(beyaz(n), f, 7), 1)) * e, t, g * .6)
    return ag(odali(odali(y, AVLU, .25, .1), VADI, .14, .5), 3200, 1)
def _(i):  # hu, hu-hu, huu
    y = np.zeros(ns(2.6)); L = ((0, .30, 1), (.62, .16, .7), (.86, .20, .8), (1.22, .55, 1)) if i == 0 else ((0, .5, 1), (1.0, .14, .6), (1.2, .5, .9))
    for t, sn, g in L: n = ns(sn); u = np.linspace(0, 1, n); f = (392 if i == 0 else 349) * (1 + .05 * np.sin(np.pi * u) - .03 * u); e = np.sin(np.pi * u ** .7) ** 1.2; ekle(y, (topla(f, np.array([[1], [.16], [.07], [.02]])) + .10 * norm(svf(beyaz(n), f, 6), 1)) * e, t, g * .6)
    return ag(odali(y, VADI, .35, .9), 2600, 1)
@ses('kanat_uzak', 1, -12)
def _(i): sn = 1.5; return ag(odali(kanatlar(sn, 3, [(0, 0), (.5, 1), (1.5, 0)], 1.0, .95), SALON, .4, .4), 5200, 1)
@ses('dal', 1, -13)
def _(i):  # dal gıcırtısı
    sn = 1.1; n = ns(sn); im = np.zeros(n); p = np.cumsum(np.interp(np.linspace(0, 1, n), [0, .4, 1], [22, 46 + 10 * i, 18]) * (1 + .4 * yavas(n, 8))) / SR; im[1:] = (np.floor(p[1:]) > np.floor(p[:-1])) * K.R.uniform(.4, 1, n - 1); f = np.interp(np.linspace(0, 1, n), [0, .5, 1], [520, 700 - 60 * i, 560]); y = norm(svf(im, f, 11) + .6 * svf(im, f * 1.9, 12) + .4 * svf(im, f * 3.1, 9), 1) * zarf([(0, 0), (.15, 1), (sn, 0)], n); return ag(odali(y, SALON, .5, .5), 5000, 1)
# ---- döngüler: tam sayıda örnek, her şey dönerek eklenir ----
def donme_oda(y, h, w): return y + w * evris_don(y, np.pad(h, (0, max(0, len(y) - len(h))))[:max(len(y), len(h))])
def yavas_don(n, k, seed): r = np.random.default_rng(seed); t = np.arange(n) / n; return sum(r.normal() / (j ** .5) * np.sin(2 * np.pi * (j * t + r.random())) for j in range(1, k + 1)) / np.sqrt(np.log(k + 1.8))
def renkli_don(n, us, seed, lo=20): r = np.random.default_rng(seed); X = rfft(r.standard_normal(n)); f = np.fft.rfftfreq(n, 1 / SR); y = irfft(X * np.maximum(f, lo) ** (-us / 2), n); return y / np.std(y)
def bant_don(x, a, b, g=1): X = rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); return irfft(X / (1 + (a / np.maximum(f, 1)) ** 4) ** .5 / (1 + (f / b) ** 4) ** .5, len(x)) * g
SEK = 60 / 72 / 2  # sekizlik: dörtnalın bir adımı, .41667 sn
@ses('ruzgar', 1, -6, dongu=True)
def _(i):  # hız rüzgârı: üç bantta gezinen uğultu
    n = ns(SEK * 8); y = np.zeros(n)
    for k, (f, q, g) in enumerate(((330, 1.6, 1), (720, 2.0, .9), (1500, 2.2, .55), (3100, 1.4, .22))): z = np.tile(renkli_don(n, .6, 20 + k), 2); fc = np.tile(f * 2 ** (.35 * yavas_don(n, 5, 30 + k)), 2); y += g * svf(z, fc, q)[n:] * (1 + .30 * yavas_don(n, 7, 40 + k))
    return y
@ses('dortnal', 1, -5, dongu=True)
def _(i):  # dört adım, ızgarada: arka arka ön ön, sonra havada
    n = ns(SEK * 4); y = np.zeros(n)
    for s in range(4):
        for a, g in ((0, 1), (.068, .72), (.158, .95), (.222, .66)): ekle_don(y, pati(1) * r_(.85, 1), s * SEK + a + r_(-.004, .004), g); 
        ekle_don(y, norm(kumas(.2, 6, 5, [(0, 0), (.08, 1), (.2, 0)], (260, 700), -.8, .4), 1), s * SEK + .14, .10)
    return donme_oda(y, AVLU, .14)
@ses('yarasalar', 1, -7, dongu=True)
def _(i):
    n = ns(SEK * 6); y = np.zeros(n); T = n / SR
    for k in range(5): m = r_(1.0, 1.5); ekle_don(y, d10.cirpis(m, dict(PC, f=PC['f'] * r_(.75, 1.25)), PC['hz'] * r_(.85, 1.2), [(0, 0), (m * .45, 1), (m, 0)]), T * k / 5 + r_(0, .15), (1, .5, .85, .4, .7)[k])
    y = norm(y, 1); [ekle_don(y, ciyak(), r_(0, T), r_(.03, .08)) for _ in range(6)]; return donme_oda(y, AVLU, .15)
def _(i):
    n = ns(SEK * 6); y = np.zeros(n); T = n / SR
    for k in range(6): fc = r_(.75, 1.3); h = r_(11, 15); m = r_(.8, 1.4); ekle_don(y, kumas(m, h, h, [(0, 0), (m * .45, 1), (m, 0)], (540 * fc, 2600 * fc), .5, .28, 2.4, .3), T * k / 6 + r_(0, .2), r_(.45, 1))
    y = norm(y, 1); [ekle_don(y, ciyak(), r_(0, T), r_(.03, .08)) for _ in range(6)]; return donme_oda(y, AVLU, .2)
def _(i):
    n = ns(SEK * 6); y = np.zeros(n)
    for k in range(13): fc = r_(.7, 1.35); h = r_(9, 14); m = r_(.5, 1.3); ekle_don(y, kumas(m, h, h, [(0, 0), (m / 2, 1), (m, 0)], (430 * fc, 1500 * fc), -.72, .22, 1.5), r_(0, 2.5), r_(.4, 1))
    y = norm(y, 1); [ekle_don(y, ciyak(), r_(0, 2.5), r_(.03, .08)) for _ in range(6)]; return donme_oda(y, AVLU, .2)
@ses('kumas_ruzgar', 1, -9, dongu=True)
def _(i):  # süzülürken pelerinin titremesi: kesilmeyen, dalgalanan hava
    n = ns(SEK * 6); T = n / SR; t = np.arange(n) / SR; p = 2 * np.pi * (21 * t / T + .9 * yavas_don(n, 6, 65)); c = .5 + .5 * np.sin(p); z = np.tile(renkli_don(n, .5, 66), 2); f = np.tile(520 * (1 + 1.5 * c ** 1.5), 2); y = svf(z, f, 1.2)[n:] * (.45 + .55 * c); w = np.tile(renkli_don(n, .6, 68), 2); return norm(y, 1) + .5 * norm(svf(w, np.tile(900 * 2 ** (.3 * yavas_don(n, 6, 67)), 2), 1.0)[n:], 1)
def _(i):  # süzülürken pelerinin titremesi
    n = ns(SEK * 6); y = np.zeros(n); [ekle_don(y, kumas(1.6, 13 + k, 13 + k * 1.3, [(0, 0), (.8, 1), (1.6, 0)], (420, 1700), -.3, .4, 1.5, .5), n / SR * k / 3, r_(.8, 1)) for k in range(3)]; z = np.tile(renkli_don(n, .6, 66), 2); return norm(y, 1) + .5 * norm(svf(z, np.tile(700 * 2 ** (.3 * yavas_don(n, 6, 67)), 2), 1.0)[n:], 1)
def _(i):  # süzülürken pelerinin titremesi
    n = ns(SEK * 6); y = np.zeros(n); h = 11; [ekle_don(y, kumas(1.25, h + k, h + 1.5 * k, [(0, 0), (.6, 1), (1.25, 0)], (400, 1500), -.5, .5, 1.6), .5 * k, r_(.7, 1)) for k in range(5)]; return y
@ses('kay', 1, -8, dongu=True)
def _(i): n = ns(SEK * 3); z = np.tile(renkli_don(n, .4, 61), 2); y = svf(z, np.tile(900 * 2 ** (.4 * yavas_don(n, 9, 62)), 2), .8)[n:] * (1 + .5 * yavas_don(n, 40, 63)); y = norm(y, 1); [ekle_don(y, cakil_(.3, 60, .2, (700, 3800)), r_(0, 1.2), .3) for _ in range(4)]; return y
@ses('tas', 1, -8, dongu=True)
def _(i):  # taşın mırıltısı: re üstünde ağır vuruşlu kristal
    n = ns(60 / 72 * 4); t = np.arange(n) / SR; T = n / SR; y = np.zeros(n); r = np.random.default_rng(3)
    for f, g in ((73.4, .5), (146.8, .8), (220, .5), (293.7, .75), (440, .42), (587.3, .34), (880, .16), (1174.7, .12), (1760, .05)):
        for d in (-1, 0, 1): c = round(f * T) + d * (1 if f < 300 else 2); y += g * (.6 if d else 1) * np.sin(2 * np.pi * (c * t / T + r.random())) * (1 + .4 * np.sin(2 * np.pi * (r.integers(1, 4) * t / T + r.random())))
    y = norm(y, 1); z = bant_don(renkli_don(n, .5, 5), 500, 2400); return y + .05 * z * (1 + .5 * np.sin(2 * np.pi * 2 * t / T))
@ses('nehir', 1, -8, dongu=True)
def _(i):
    n = ns(SEK * 6); y = np.zeros(n)
    for k, (f, g) in enumerate(((420, .8), (900, 1), (1900, .7), (3800, .35))): z = np.tile(renkli_don(n, .3, 80 + k), 2); y += g * svf(z, np.tile(f * 2 ** (.2 * yavas_don(n, 14, 90 + k)), 2), 1.2)[n:] * (1 + .25 * yavas_don(n, 30, 95 + k))
    y = norm(y, 1); [ekle_don(y, kabarcik(ns(.09), np.exp(r_(np.log(320), np.log(1800))), r_(.02, .06), 1), r_(0, n / SR), r_(.02, .13)) for _ in range(100)]; return y
@ses('ates', 1, -9, dongu=True)
def _(i):
    n = ns(SEK * 6); y = norm(bant_don(renkli_don(n, .9, 101), 220, 1500), 1) * (1 + .35 * yavas_don(n, 26, 102)) * .30; T = n / SR
    for _ in range(200): m = ns(r_(.004, .018)); ekle_don(y, norm(svf(beyaz(m), np.exp(r_(np.log(1300), np.log(6800))), 1.6) * sondur(m, m / SR), 1), r_(0, T), r_(.05, 1) ** 3 * .75)
    [ekle_don(y, tahta(r_(500, 1100), ns(.07), 1, .03), r_(0, T), r_(.10, .25)) for _ in range(3)]; return donme_oda(y, AVLU, .10)
def _(i):
    n = ns(SEK * 10); y = norm(bant_don(renkli_don(n, 1.0, 101), 180, 900), 1) * (1 + .4 * yavas_don(n, 22, 102)) * .4; 
    for _ in range(46): m = ns(r_(.006, .03)); ekle_don(y, norm(svf(beyaz(m), r_(1200, 5200), 2.2) * sondur(m, m / SR), 1), r_(0, n / SR), r_(.05, 1) ** 2.2 * .9)
    [ekle_don(y, tahta(r_(500, 1100), ns(.07), 1, .03), r_(0, n / SR), r_(.2, .5)) for _ in range(5)]; return donme_oda(y, AVLU, .12)
@ses('ortam_v', 1, -10, dongu=True)
def _(i):  # çıplak dallarda rüzgâr, alçak sis
    n = ns(SEK * 16); y = np.zeros(n)
    for k, (f, q, g) in enumerate(((260, 2.0, .7), (430, 5, .9), (690, 8, .75), (1180, 11, .42), (2600, 1.5, .12))): z = np.tile(renkli_don(n, .8, 120 + k), 2); y += g * svf(z, np.tile(f * 2 ** (.22 * yavas_don(n, 4, 130 + k)), 2), q)[n:] * np.clip(1 + .5 * yavas_don(n, 5, 140 + k), .1, 3)
    return y
@ses('ortam_k', 1, -11, dongu=True)
def _(i):  # çam ormanı gecesi: iğnelerde yumuşak hava, aralıklı cırcırlar
    n = ns(SEK * 16); T = n / SR; y = np.zeros(n)
    for k, (f, q, g) in enumerate(((520, 1.4, .7), (1150, 1.6, .8), (2400, 1.2, .5))): z = np.tile(renkli_don(n, .6, 160 + k), 2); y += g * svf(z, np.tile(f * 2 ** (.2 * yavas_don(n, 4, 165 + k)), 2), q)[n:] * np.clip(1 + .45 * yavas_don(n, 5, 170 + k), .15, 3)
    y = norm(y, 1) * .55; t = np.arange(ns(.055)) / SR
    for b, (f, g, per, say, a0, a1) in enumerate(((4100, .24, .74, 3, 0, 3.4), (4550, .15, .95, 4, 2.6, 6.0), (3650, .13, 1.17, 5, 4.4, 7.4))):
        m = round(T / per)
        for j in range(m):
            u = (j + .13 * b) * T / m; w = np.sin(np.pi * np.clip((u - a0) / (a1 - a0), 0, 1)) ** .5 if a0 <= u <= a1 or a0 <= u + T <= a1 else 0
            if w < .05: continue
            for q in range(say): ekle_don(y, np.sin(2 * np.pi * f * r_(.995, 1.005) * t) * np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.5, u + q * .062, g * w * r_(.7, 1))
    return donme_oda(y, SALON, .12)
def _(i):  # cırcır böcekleri, iğne yapraklarda yumuşak hava
    n = ns(SEK * 16); y = norm(bant_don(renkli_don(n, .5, 160), 500, 3200) * np.clip(1 + .35 * yavas_don(n, 6, 161), .2, 3), 1) * .16; t = np.arange(ns(.055)) / SR; T = n / SR
    for b, (f, g, per, say) in enumerate(((4300, .42, .72, 3), (4750, .26, .93, 4), (3850, .20, 1.15, 5), (5300, .12, .61, 2))):
        m = round(T / per); 
        for j in range(m):
            if r_(0, 1) < .12: continue
            for q in range(say): e = np.sin(np.pi * np.linspace(0, 1, len(t))) ** 1.5; ekle_don(y, np.sin(2 * np.pi * f * r_(.995, 1.005) * t) * e, (j + .13 * b) * T / m + q * .062, g * r_(.7, 1))
    return donme_oda(y, SALON, .10)
