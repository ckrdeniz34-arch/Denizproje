"""Efektler 2: beden, güç, yaratık."""
from efekt1 import *
import d6, d10
PK = json.load(open('p_kukre.json')); PK3 = PK; UL = json.load(open('p_ulu_D5.json'))
from d5 import tek as kukreme
def hir(sn, k=1.0, **o): return norm(YR.kukre(sn, dict(PH, f0=PH['f0'] * k, **o)), 1)
def uluma(sn, nota, seed=0, **o): p = dict(UL, **o); return norm(d6.uluma(sn, nota, p), 1)
def disari(x, w=.10, kuyruk=1.2): return odali(odali(x, AVLU, .25, .2), VADI, w, kuyruk)
def ot(sn, y0, tau, f=(1700, 7000), g=1): return g * norm(yaprak(sn, lambda t: y0 * np.exp(-t / tau), f), 1)
def cakil_(sn, y0, tau, f=(500, 3400), t60=(.006, .03)): return norm(tane(sn, lambda t: y0 * np.exp(-t / tau), .0, f, t60, (.05, .8)), 1)
PC = json.load(open('p_cirpis.json'))
def kanatlar(sn, n, zar, boy=1.0, hz_=1.0):  # sürü: her yarasa düzenli çırpar, sırayla öne gelip uzaklaşır; biri hep baskın
    y = np.zeros(ns(sn))
    for k in range(n): m = r_(.45, .8) * sn; q = dict(PC, f=PC['f'] * r_(.72, 1.25) / boy); t0 = (k + r_(0, 1)) / n * max(.05, sn - m * .7) - m * .1; ekle(y, d10.cirpis(m, q, PC['hz'] * r_(.85, 1.25) * hz_, [(0, 0), (m * r_(.3, .5), 1), (m, 0)]), t0, r_(.25, 1) ** 1.6)
    return y * np.interp(np.arange(len(y)) / SR, [a[0] for a in zar], [a[1] for a in zar])
def ciyak(f=None):  # tek yarasa ciyaklaması
    sn = r_(.018, .045); n = ns(sn); t = np.linspace(0, 1, n); f = f or r_(5200, 8800); return np.sin(2 * np.pi * np.cumsum(f * (1.18 - .36 * t + .05 * np.sin(2 * np.pi * t * r_(1, 3)))) / SR) * np.sin(np.pi * t) ** 1.2
def hisirti(sn, yog=632, f1=2245, fo=3.7, us=2.7, hg=.73, am=.54, ah=17, zar=None):  # kuru yaprak hışırtısı (kulağa göre ayarlı)
    n = ns(sn); y = norm(tane(sn, lambda t: yog * np.interp(t, [0, .12, sn], [.5, 1, .1]), 0, (f1, f1 * fo), (.010, .040), (.05, 1), 'kuru', us=us), 1); y += hg * norm(svf(renkli(n, .3), f1 * 1.5 * (1 + .3 * yavas(n, 9)), .8) * (1 + am * yavas(n, ah)), 1); return y * zarf(zar or [(0, 0), (.07, 1), (sn, 0, -1.65)], n)
# ---- şekil değiştirme ----
@ses('kurda_don', 1, -3)
def _(i):
    y = np.zeros(ns(.80)); ekle(y, norm(kumas(.3, 20, 14, [(0, 0), (.03, 1), (.3, 0, -1)], (260, 900)), 1), 0, .45); ekle(y, ot(.35, 420, .10), 0, .22); t = .02
    for k in range(10): ekle(y, tahta(r_(420, 980) * (1 + .05 * k), ns(.10), 1, r_(.03, .055)), t, r_(.30, .52)); t += .046 * .88 ** k + r_(0, .008)
    ekle(y, hir(.50, .85, yk=.9, b0=.5), .10, .85); ekle(y, norm(savurma(.42, .2, 140, 700, 1.5, 1.6, .1, .3), 1), .06, .30)
    for a, g in ((.36, .8), (.415, .9), (.50, .55), (.54, .5)): ekle(y, yumruk(.18, s1=230, so=3, st=.05, d1=300, d2=130, dt=.09, ag=.4, kg=.05, dolu=1.3), a, g * .55)
    return odali(np.tanh(y * 1.2), AVLU, .28, .15)
@ses('insana_don', 1, -4)
def _(i):
    y = np.zeros(ns(.72)); ekle(y, hir(.42, 1.0, yk=.1, b1=.35, nef=.6), .0, .60); t = .05
    for k in range(8): ekle(y, tahta(r_(900, 1500) * .93 ** k, ns(.10), 1, r_(.03, .05)), t, r_(.28, .46)); t += .028 * 1.14 ** k
    ekle(y, norm(kumas(.36, 18, 12, [(0, 0), (.05, 1), (.36, 0, -1)], (260, 900)), 1), .12, .35); ekle(y, yumruk(.2, s1=260, so=3, st=.05, d1=280, d2=120, dt=.10, ag=.45, kg=.1, dolu=1.4), .40, .6); return odali(np.tanh(y * 1.2), AVLU, .28, .12)
# ---- ayak, iniş ----
def adim_(d1, d2, dt, dg, s1, so, st, sg, ay, ig, yog, tau, tg, k1=0, kg=0):  # topuk + burun + zemin kırıntısı
    y = np.zeros(ns(.24)); f = r_(.94, 1.06); ekle(y, darbe(d1 * f, d2 * f, dt, ns(.16), .01), 0, dg); ekle(y, patla(ns(.12), s1, s1 * so, st, .002), 0, sg); ekle(y, patla(ns(.10), s1 * 1.3, s1 * so * 1.3, st * .8, .004), ay, sg * ig); ekle(y, norm(tane(.18, lambda t: yog * np.exp(-t / tau), 0, (1300, 6000), (.003, .012), (.05, 1), 'kuru'), 1), .004, tg)
    if kg: ekle(y, tahta(k1 * f, ns(.07), 1, .02), 0, kg); ekle(y, tahta(k1 * 1.45 * f, ns(.06), 1, .016), ay, kg * .6)
    return y
def cizme(g=1, zemin='ot'): return g * (adim_(312, 146, .08, .9, 490, 3.6, .07, .75, r_(.05, .09),   .32, 420, .06, .13) if zemin == 'ot' else adim_(320, 160, .055, .75, 640, 3.8, .045, .72, .055, .36, 180, .045, .14, 1050, .26))
def pati(g=1): return g * (adim_(390, 165, .065, .95, 430, 3.6, .05, .85, r_(.02, .035), .4, 420, .05, .20))
@ses('adim_ot', 3, -9)
def _(i): return odali(cizme(1, 'ot'), AVLU, .12, .04)
@ses('adim_tas', 3, -8)
def _(i): return odali(cizme(1, 'tas'), AVLU, .30, .10)
@ses('adim_pati', 3, -9)
def _(i): return odali(pati(), AVLU, .12, .04)
@ses('inis_cizme', 2, -6)
def _(i): y = np.zeros(ns(.4)); ekle(y, cizme(1), 0, 1); ekle(y, cizme(1), .028, .8); ekle(y, yumruk(.25, s1=300, so=3.2, st=.07, d1=380, d2=150, dt=.12, ag=.5, kg=.1, dolu=1.5), 0, .8); ekle(y, norm(etek(.32, 15, 11, 900, [(0, 1), (.32, .05)]), 1), .01, .32); return odali(y, AVLU, .22, .08)
@ses('inis_pati', 2, -6)
def _(i): y = np.zeros(ns(.42)); ekle(y, pati(1), 0, 1); ekle(y, pati(1), .035, .9); ekle(y, yumruk(.28, s1=240, so=3, st=.09, d1=330, d2=120, dt=.14, ag=.7, kg=.08, dolu=1.5), 0, .85); ekle(y, ot(.3, 500, .08), .01, .28); return odali(y, AVLU, .22, .08)
@ses('inis_agir', 2, -2)
def _(i):  # yumruk yere iner: gövde, ikinci tok vuruş (300 Hz), saçılan taşlar
    y = np.zeros(ns(.95)); ekle(y, yumruk(.6, s1=260, so=3.6, st=.20, d1=420, d2=120, dt=.26, dg=.9, ag=1.0, kf=520, kg=.5, dolu=1.8), 0, 1); ekle(y, darbe(110, 44, .5, ns(.7), .06), 0, .6); ekle(y, darbe(430, 285, .16, ns(.3), .02), .052, .55); ekle(y, cakil_(.8, 210, .18), .04, .30); m = ns(.7); ekle(y, svf(renkli(m, .8), np.geomspace(1300, 260, m), .8) * zarf([(0, 0), (.03, 1), (.7, 0, -2.5)], m), .01, .22); return odali(np.tanh(y * 1.2), AVLU, .35, .2)
@ses('sicradi', 1, -1.5)
def _(i):  # büyük sıçrayışın inişi: toprak yarılır
    y = np.zeros(ns(1.35)); ekle(y, yumruk(.8, s1=230, so=4, st=.26, d1=520, d2=105, dt=.34, dg=1, ag=1.2, kf=460, kg=.6, dolu=2.0), 0, 1); ekle(y, darbe(105, 38, .75, ns(1.0), .08), 0, .75)
    for k, t in enumerate((.03, .075, .13, .20)): ekle(y, kaya(r_(260, 420) * (1 + .15 * k), .5), t, .55 * .85 ** k)
    ekle(y, cakil_(1.2, 330, .28, (420, 3400), (.008, .04)), .05, .42); m = ns(1.1); ekle(y, svf(renkli(m, .9), np.geomspace(1200, 220, m), .8) * zarf([(0, 0), (.04, 1), (1.1, 0, -2.2)], m), .02, .3); return odali(np.tanh(y * 1.2), AVLU, .4, .25)
def kaya(f, g=1, sn=.22):  # taş kırığı: kısa, düzensiz kipler + çatırtı
    n = ns(sn); o = np.array([1, 1.43, 1.93, 2.71, 3.6, 4.9, 6.3]) * K.R.uniform(.95, 1.05, 7); return g * (kip(f * o, .09 * o ** -.5 * K.R.uniform(.6, 1.3, 7), o ** -.25, n) * .45 + patla(n, f * 1.2, min(9000, f * 14), .035) * 1.2 + norm(yirt(min(sn, .06), f * 4, f * 9, 1500), .5) .__getitem__(slice(0, n)) .sum() * 0)
# ---- sıçrama, hava ----
@ses('zipla_v', 1, -8)
def _(i): y = np.zeros(ns(.4)); ekle(y, norm(savurma(.34, .08, 260, 1100 + 100 * i, 1.5, 1.4, .12, .3, 50, (.4, .35)), 1), 0, .7); ekle(y, norm(etek(.36, 16, 12, 950, [(0, 1), (.36, .1)]), 1), 0, .55); ekle(y, cizme(1), 0, .5); return odali(y, AVLU, .18, .06)
@ses('zipla_k', 1, -7)
def _(i): y = np.zeros(ns(.45)); ekle(y, pati(1), 0, .9); ekle(y, ot(.25, 700, .06), 0, .35); ekle(y, norm(savurma(.4, .10, 150, 780, 1.5, 1.5, .08, .3, 55, (.4, .35)), 1), 0, .7); ekle(y, hir(.24, 1.25 + .1 * i, nef=.7), .0, .30); return odali(y, AVLU, .2, .06)
@ses('cift_zipla', 1, -5)
def _(i): y = np.zeros(ns(.7)); ekle(y, norm(savurma(.3, .10, 380, 1700, 1.5, 2, .15, .3), 1), 0, .7); ekle(y, norm(savurma(.3, .10, 320, 1400, 1.5, 2, .15, .3), 1), .15, .55); ekle(y, norm(kanatlar(.62, 4, [(0, 1), (.62, .1)], 1.0, 1.2), 1), .02, .75); [ekle(y, ciyak(), t, .10) for t in (.05, .14, .23)]; return odali(y, AVLU, .22, .1)
@ses('yarasa_ol', 1, -3)
def _(i):  # beden sürüye dağılır
    y = np.zeros(ns(1.05)); a = ns(.10); ekle(y, svf(renkli(a, .3), np.geomspace(500, 3000, a), 1.6) * np.linspace(0, 1, a) ** 2, 0, .4); ekle(y, darbe(420, 130, .2, ns(.4), .04), .085, .8); ekle(y, norm(kanatlar(.95, 6, [(0, 1), (.2, .9), (.95, .1)], 1.0, 1.1), 1), .08, 1.1); [ekle(y, ciyak(), .10 + .55 * r_(0, 1) ** 1.5, r_(.06, .16)) for _ in range(9)]; m = ns(.8); ekle(y, svf(renkli(m, .5), np.geomspace(2200, 500, m), 1) * zarf([(0, 0), (.05, 1), (.8, 0, -2)], m), .08, .3); return odali(np.tanh(y * 1.2), AVLU, .28, .12)
@ses('yarasa_bit', 1, -5)
def _(i): y = np.zeros(ns(.62)); ekle(y, norm(kanatlar(.3, 3, [(0, .2), (.26, 1), (.3, .6)], 1.0, 1.35), 1), 0, .8); n = ns(.24); ekle(y, svf(renkli(n, .3), np.geomspace(600, 2600, n), 2) * np.linspace(0, 1, n) ** 2.5, 0, .5); ekle(y, norm(etek(.40, 15, 10, 900, [(0, 1), (.4, .05)]), 1), .235, .85); ekle(y, darbe(380, 140, .13, ns(.2), .03), .235, .7); return odali(y, AVLU, .25, .1)
@ses('kanat_bitti', 1, -7)
def _(i): y = np.zeros(ns(.6)); [ekle(y, kanat_cirp(None, (360 - 30 * k, 900 - 80 * k), .11 + .02 * k), .02 + .15 * k, .8 * .8 ** k) for k in range(3)]; n = ns(.5); ekle(y, svf(renkli(n, .6), np.geomspace(1300, 300, n), 1.8) * zarf([(0, 0), (.08, 1), (.5, 0, -1)], n), .04, .5); return odali(y, AVLU, .25, .1)
@ses('sicra', 1, -4)
def _(i): y = np.zeros(ns(.75)); ekle(y, yumruk(.4, s1=230, so=3.4, st=.13, d1=430, d2=130, dt=.18, ag=.8, kg=.2, dolu=1.6), 0, .8); ekle(y, ot(.4, 700, .10), 0, .35); ekle(y, norm(savurma(.7, .20, 150, 1150, 1.4, 1.7, .12, .3, 60, (.42, .38)), 1), .02, .85); ekle(y, hir(.34, 1.05), 0, .5); return odali(np.tanh(y * 1.15), AVLU, .25, .1)
@ses('cakil', 1, -5)
def _(i):  # düşen ıslık: hız arttıkça koyulaşır
    n = ns(.62); t = np.linspace(0, 1, n); f = np.geomspace(2100, 620, n); y = svf(renkli(n, .3), f, 4) + .6 * svf(beyaz(n), f * 1.9, 5) + .5 * svf(beyaz(n), f * .5, 1.5); y *= zarf([(0, 0), (.07, .7), (.5, 1), (.62, 0, -1)], n) * (1 + .2 * yavas(n, 40)); y = norm(y, 1); ekle(y, norm(kumas(.6, 26, 32, [(0, .3), (.5, 1), (.6, 0)], (500, 2200)), 1), 0, .4); return odali(y, AVLU, .2, .08)
@ses('yan_sicra', 1, -6)
def _(i): y = np.zeros(ns(.44)); ekle(y, norm(savurma(.40, .11, 130, 760 + 80 * i, 1.5, 1.8, .1, .28, 70, (.35, .34)), 1), 0, 1); ekle(y, ot(.32, 620, .08), 0, .30); ekle(y, pati(1), 0, .5); ekle(y, pati(1), .24, .45); return odali(y, AVLU, .22, .06)
@ses('duvar', 1, -5)
def _(i):  # tırnaklar taşı tırmalar
    y = np.zeros(ns(.66))
    for k in range(5): t = .02 + .115 * k + r_(0, .015); m = ns(.085); q = svf(beyaz(m), np.geomspace(3300, 1700, m) * r_(.85, 1.15), 2.2) * zarf([(0, 0), (.006, 1), (.085, 0, -1)], m) * (1 + .8 * np.sign(np.sin(2 * np.pi * r_(130, 210) * np.arange(m) / SR))); ekle(y, norm(q, 1), t, .5); ekle(y, pati(1), t, .55)
    ekle(y, cakil_(.6, 60, .5, (900, 4200)), .03, .25); return odali(y, AVLU, .3, .1)
@ses('tekme', 1, -5)
def _(i): y = np.zeros(ns(.4)); ekle(y, yumruk(.25, s1=320, so=3.4, st=.08, d1=450, d2=170, dt=.12, ag=.5, kf=600, kg=.4, dolu=1.7), 0, 1); ekle(y, norm(savurma(.34, .1, 200, 1000, 1.5, 1.8, .1, .3), 1), .02, .5); ekle(y, cakil_(.35, 200, .09), .02, .3); return odali(y, AVLU, .28, .1)
# ---- vampir güçleri ----
@ses('isirik', 1, -4)
def _(i):  # temas .42 sn: pelerin kapanır, iki kalp vuruşu, uzun soluk, yapraklar. Islak hiçbir şey yok
    y = np.zeros(ns(1.75)); ekle(y, norm(etek(.50, 12, 8, 700, [(0, .8), (.1, 1), (.36, .5), (.5, 0)]), 1), .0, .62); n = ns(.34); ekle(y, svf(renkli(n, .4), np.geomspace(500, 2100, n), 2.2) * np.linspace(0, 1, n) ** 2, .08, .4)
    for t, g in ((.42, 1), (.60, .62), (1.02, .9), (1.19, .55)): ekle(y, kalp1(g > .8), t, g * .72)
    m = ns(1.05); e = zarf([(0, 0), (.10, 1), (.5, .7), (1.05, 0, -1)], m); f = np.geomspace(1500, 620, m); ekle(y, norm((svf(renkli(m, .2), f, 2.6) + .6 * svf(beyaz(m), f * 1.75, 3) + .35 * svf(beyaz(m), 2900, 2)) * e, 1), .46, .50)
    c = topla(np.full(m, hz('D5')) * 2 ** (6 * yavas(m, 4) / 1200), np.outer([1, .10, .16, .04], np.sin(np.linspace(0, np.pi, 60)) ** 1.2)) + .55 * topla(np.full(m, hz('A5')) * 2 ** (6 * yavas(m, 4) / 1200), np.outer([1, .10, .10], np.sin(np.linspace(0, np.pi, 60)) ** 1.5)); ekle(y, norm(c, 1), .44, .20); ekle(y, norm(yaprak(.8, lambda t: 60 + 260 * np.sin(np.pi * t / .8) ** 2, (1800, 6500), (.006, .02)), 1), .82, .22); return odali(y, SALON, .22, .25)
def kalp1(buyuk=True):  # tek kapakçık sesi: yumuşak başlar; 150-320 Hz katı telefonda da duyulur
    n = ns(.26); f = 1.0 if buyuk else 1.25; y = darbe(105 * f, 48 * f, .20, n, .03) + .80 * darbe(250 * f, 140 * f, .11, n, .022) + .22 * patla(n, 170, 520, .05, .006); return y * np.minimum(1, np.arange(n) / ns(.007)) ** 1.5
@ses('yudum', 1, -5)
def _(i): y = np.zeros(ns(.85)); ekle(y, kalp1(True), .0, 1.0); ekle(y, kalp1(False), .14, .6); ekle(y, norm(hisirti(.65, 420, 2300), 1), .02, .30); m = ns(.45); ekle(y, norm(svf(renkli(m, .2), np.geomspace(1700, 700, m), 2.6) * zarf([(0, 0), (.06, 1), (.45, 0, -1)], m), 1), .03, .42); return odali(y, SALON, .15, .1)
@ses('diken', 1, -2.5)
def _(i):  # dokuz cam diken 320 ms içinde öne koşar
    y = np.zeros(ns(1.15)); ekle(y, yumruk(.4, s1=300, so=3.6, st=.12, d1=460, d2=140, dt=.18, ag=.7, kg=.3, dolu=1.7), 0, .7); T = np.linspace(0, .32, 9)
    for k, t in enumerate(T):
        b = hz(('D5', 'F#5', 'A5', 'Bb5', 'D6', 'F#6', 'A6', 'Bb6', 'D7')[k]); m = ns(.05); ekle(y, norm(svf(beyaz(m), np.geomspace(900 + 260 * k, 3400 + 420 * k, m), 2) * zarf([(0, 0), (.028, 1, 1.5), (.05, 0)], m), 1), t, .42); ekle(y, cam(b * 1.0, ns(.55), .30, 1, tut=(1, .7, .4, .2, .1)), t + .026, .15); ekle(y, kaya(520 + 60 * k, 1, .12), t + .022, .34)
        for q in range(3): ekle(y, cam(r_(2600, 6200), ns(.18), r_(.05, .14), 1, tut=(1, .5, 0, 0, 0)), t + .03 + r_(0, .06), r_(.05, .12))
    ekle(y, norm(tane(.7, lambda t: 190 * np.exp(-t / .22), .0, (2400, 7600), (.02, .10), (.04, .6)), 1), .30, .24); return odali(np.tanh(y * 1.25), AVLU, .35, .2)
@ses('kanli_ay', 1, -4)
def _(i):  # yaylanan tek cam durmadan yükselir; altında sekiz kan vuruşu (.6 sn'den, .33 aralık)
    sn = 3.45; n = ns(sn); t = np.arange(n) / SR; y = np.zeros(n); kat = np.zeros(n)
    for o in range(5): u = (o + t / sn * 1.0) ; f = hz('D3') * 2 ** u; a = np.exp(-((u - 2.7) / 1.25) ** 2 / 2); kat += a * np.sin(2 * np.pi * np.cumsum(f * 2 ** ((5 * np.sin(2 * np.pi * 5.1 * t + o) + 4 * yavas(n, 3)) / 1200)) / SR) * (1 + .18 * np.sin(2 * np.pi * (3.2 + o * .4) * t))
    for o in range(4): u = (o + t / sn); f = hz('A3') * 2 ** u; a = np.exp(-((u - 2.2) / 1.1) ** 2 / 2); kat += .5 * a * np.sin(2 * np.pi * np.cumsum(f) / SR)
    e = zarf([(0, 0), (.5, .5), (2.9, 1, 1), (3.36, 1), (3.45, 0)], n); y += norm(kat, 1) * e * .55; y += norm(svf(renkli(n, .4), np.geomspace(400, 3400, n), 2) * e ** 1.6, 1) * .32; y[:ns(.9)] += norm(uret('pelerin_ac', 0), .5)[:ns(.9)] * .7
    for k in range(8): ekle(y, kalp1(True), .60 + .33 * k, .42 + .05 * k); ekle(y, norm(savurma(.3, .17, 300, 1100 + 120 * k, 1.6, 2.4, .1, .3), 1), .52 + .33 * k, .13 + .012 * k)
    return odali(np.tanh(y * 1.1), SALON, .20, .1)
@ses('kanli_ay_patla', 1, -1.5)
def _(i): y = np.zeros(ns(2.0)); ekle(y, yumruk(.8, s1=260, so=5, st=.28, d1=600, d2=110, dt=.38, dg=1, ag=1.2, kg=.3, dolu=2.0), 0, 1); ekle(y, darbe(120, 36, .95, ns(1.3), .09), 0, .8); [ekle(y, cam(hz(q), ns(1.5), 1.1, 1), .004 * k, .15) for k, q in enumerate(('D5', 'F#5', 'A5', 'D6', 'F#6'))]; ekle(y, norm(tane(1.2, lambda t: 420 * np.exp(-t / .26), .0, (1800, 7800), (.02, .13), (.04, .7)), 1), .01, .42); m = ns(1.5); ekle(y, svf(renkli(m, .6), np.geomspace(3200, 260, m), .8) * zarf([(0, 0), (.01, 1), (1.5, 0, -3)], m), 0, .5); return odali(np.tanh(y * 1.25), SALON, .3, .4)
# ---- kurt güçleri ----
@ses('yer_catlak', 1, -1.5)
def _(i):  # 350 ms'de dokuz metre: taş taş yarılır, çakıl akar
    y = np.zeros(ns(1.6)); ekle(y, yumruk(.6, s1=280, so=4.5, st=.20, d1=560, d2=120, dt=.28, dg=1, ag=1.1, kf=480, kg=.7, dolu=2.2), 0, 1); ekle(y, darbe(110, 40, .8, ns(1.1), .08), 0, .7)
    for k in range(11): t = .015 + .34 * (k / 10) ** .9; ekle(y, kaya(r_(230, 520), 1, .24), t + r_(0, .012), .75 * (1 - .035 * k)); ekle(y, norm(yirt(.05, 700, 3000, 1900), 1), t, .20)
    ekle(y, norm(tane(1.45, lambda t: 60 + 380 * np.exp(-t / .30), .0, (380, 3200), (.008, .045), (.05, .8)), 1), .05, .55); m = ns(1.3); ekle(y, svf(renkli(m, .9), np.geomspace(1500, 240, m), .8) * zarf([(0, 0), (.05, 1), (1.3, 0, -2)], m), .03, .30); return odali(np.tanh(y * 1.25), AVLU, .4, .25)
@ses('yere_vur', 2, -2)
def _(i): y = np.zeros(ns(.95)); ekle(y, yumruk(.6, s1=250 + 40 * i, so=4, st=.20, d1=480, d2=115, dt=.27, dg=1, ag=1.1, kf=500, kg=.5, dolu=2.0), 0, 1); ekle(y, darbe(108, 42, .6, ns(.8), .07), 0, .6); [ekle(y, kaya(r_(300, 560), 1, .2), .01 + .03 * k, .42) for k in range(3)]; ekle(y, cakil_(.85, 260, .2), .03, .38); return odali(np.tanh(y * 1.2), AVLU, .38, .2)
@ses('kukre', 1, -2)
def _(i): K.tohum(7); y = norm(odali(kukreme(1.1, PK), AVLU, .3, .25), 1); return odali(np.tanh(y * 1.15), VADI, .05, .6)
def _(i): K.tohum(7); y = norm(odali(kukreme(1.1, PK), AVLU, .3, .25), 1); ekle(y, norm(kukreme(1.0, dict(PK, f0=PK['f0'] * .74, boy=PK['boy'] * .9)), 1), .015, .42); m = ns(.8); ekle(y, svf(renkli(m, .7), np.geomspace(1600, 300, m), .9) * zarf([(0, 0), (.05, 1), (.8, 0, -1.5)], m), .02, .12); return odali(np.tanh(y * 1.15), VADI, .10, .7)
def H_(**o): return uluma(2.2, 'D5', **dict(dict(rs=.70, tr=.17, tf=.95, re=.52), **o))
@ses('uluma', 2, -4)
def _(i):  # tohumlar kulağın en çok "kurt uluması" dediği çekimlerdir
    if i == 0: K.tohum(113); return odali(odali(H_(), AVLU, .3, .1), VADI, .02, .5)
    K.tohum(117); y = np.zeros(ns(3.2)); ekle(y, H_(rs=.76, tr=.14, tf=1.1, re=.48), 0, 1); ekle(y, uluma(1.7, 'A5', rs=.7, tr=.16, tf=.8, re=.5), 1.25, .4); return odali(odali(y, AVLU, .3, .1), VADI, .02, .5)
def _(i): return disari(uluma(2.3, 'D5', rs=.70, tr=.17, tf=.95, re=.52) if i == 0 else suru((('D5', 0, 1, 2.1, 0), ('A5', .42, .42, 1.8, -8)), 2.4), .045, .9)
def _(i): return disari((uluma(2.3, 'D5', rs=.70, tr=.17, tf=.95, re=.52), uluma(2.5, 'A4', rs=.74, tr=.15, tf=1.0, re=.52, k1=980, k2=1050), uluma(2.0, 'D5', rs=.75, tr=.14, tf=.9, re=.5))[i], .045, .9)
@ses('uluma_uzak', 1, -7)
def _(i):  # uzakta biri ulur, biraz sonra öteki karşılık verir
    K.tohum(111); y = np.zeros(ns(3.0)); ekle(y, H_(rs=.74, tr=.15, tf=1.05, re=.50), 0, 1); ekle(y, uluma(1.6, 'A5', rs=.7, tr=.16, tf=.8, re=.5), 1.15, .28); return ag(odali(odali(y, AVLU, .4, .1), VADI, .05, .7), 4300, 1)
def _(i):  # uzak sürü: önce biri, sonra ötekiler; hava tizleri yutar
    return ag(odali(odali(suru((('D5', 0, 1, 2.0, 0), ('A5', .75, .42, 1.8, -7)), 2.7), AVLU, .3, .1), VADI, .20, .8, .8), 3600, 1)
def _(i):  # uzak sürü: önce biri, sonra ötekiler; hava tizleri yutar
    y = np.zeros(ns(2.9)); L = (('A4', 0, .8, 2.0), ('D5', .45, 1, 2.1), ('E5', .8, .5, 1.8)) if i == 0 else (('D5', 0, 1, 2.4), ('F5', .7, .55, 2.0), ('A4', .9, .7, 2.2))
    for nt, t, g, sn in L: ekle(y, uluma(sn, nt, rs=r_(.55, .72), tr=r_(.18, .3)), t, g)
    return ag(odali(y, VADI, .8, .8, .4), 3000, 1)
@ses('dolunay', 1, -2)
def _(i):  # göğüs davulu, kısa kükreme, re üstünde uluma
    K.tohum(109); y = np.zeros(ns(2.7)); ekle(y, davul(1.0), 0, 1.15); ekle(y, davul(.8), .21, .8); ekle(y, norm(kukreme(.7, PK), 1), .02, .35); ekle(y, H_(), .26, .75); return odali(odali(np.tanh(y * 1.1), AVLU, .3, .1), VADI, .03, .6)
def _(i):  # göğüs davulu, ardından re üstünde uzak sürü
    y = np.zeros(ns(2.6)); ekle(y, davul(1.0), 0, 1.15); ekle(y, davul(.8), .21, .8); ekle(y, norm(kukreme(.7, PK), 1), .02, .30); ekle(y, norm(suru((('D5', 0, 1, 1.9, 0), ('A5', .55, .45, 1.6, -8)), 2.3), 1), .28, .62); return disari(np.tanh(y * 1.1), .05, .8)
def _(i):  # göğüs davulu, ardından re üstünde uzak sürü
    y = np.zeros(ns(2.4)); ekle(y, davul(1.0), 0, 1.0); ekle(y, davul(.8), .21, .65); ekle(y, norm(kukreme(.9, PK), 1), .05, .45)
    for nt, t, g, sn in (('D5', .30, .75, 2.0), ('A4', .38, .6, 2.1), ('D4', .34, .55, 2.1), ('A5', .5, .28, 1.7)): ekle(y, uluma(sn, nt, tr=.2) if nt != 'D4' else uluma(sn, nt, k1=640, k2=1250, bw=260), t, g * .8)
    return disari(np.tanh(y * 1.1), .14, 1.0)
def davul(g=1, f=1.0):  # iri çift yüzlü davul: tokmak
    n = ns(1.0); return g * (darbe(150 * f, 62 * f, .75, n, .035) * .9 + darbe(420 * f, 215 * f, .22, n, .02) * .75 + kip(np.array([98, 141, 173, 236, 318]) * f, [.5, .35, .3, .22, .16], [.35, .3, .25, .22, .15], n) + patla(n, 300, 2200, .03) * .8 + tik(n, 1800, .006) * .3)
@ses('hirla', 3, -5)
def _(i): return odali(hir(.40 + .05 * i, (1, .86, 1.12, .78)[i], yk=(.48, .7, .3, .6)[i]), AVLU, .25, .1)
@ses('ruh_vur', 1, -7)
def _(i): y = np.zeros(ns(.5)); ekle(y, hir(.34, 1.5 + .2 * i, nef=.85), 0, .5); ekle(y, norm(savurma(.36, .12, 420, 1900, 1.6, 2.4, .2, .3), 1), 0, .7); return odali(y, SALON, .5, .3)
@ses('kapma', 1, -5)
def _(i): y = np.zeros(ns(.34)); ekle(y, hir(.22, 1.3 + .15 * i), 0, .55); [ekle(y, tahta(f, ns(.05), 1, .016), .10 + d, g) for f, d, g in ((1450, 0, .9), (2100, .004, .6), (1120, .009, .6))]; ekle(y, tik(ns(.01), 2600, .005), .10, .5); return odali(y, AVLU, .25, .08)
# ---- düşman sesleri ----
@ses('savur_hafif', 2, -7)
def _(i): return odali(norm(savurma(.30, .10, 210 + 30 * i, 1250 + 160 * i, 1.6, 2.1, .15, .25, 70, (.33, .30), .2), 1), AVLU, .22, .06)
@ses('savur_agir', 2, -5)
def _(i): y = norm(savurma(.52, .20, 90, 560 + 80 * i, 1.5, 1.9, .08, .3, 45, (.34, .32), .2), 1); ekle(y, norm(savurma(.5, .20, 340, 1500, 2.4, 3, .05, .25, 60, (.26, .2)), 1), 0, .4); return odali(y, AVLU, .28, .1)
@ses('tisla', 2, -7)
def _(i):  # solgun hizmetkâr: dişlerin arasından tıslama
    sn = .48 + .08 * i; n = ns(sn); t = np.arange(n) / SR; z = zarf([(0, 0), (.05, 1), (sn * .55, .8), (sn, 0, -1)], n); return odali(norm((svf(beyaz(n), np.interp(t, [0, .12, sn], [3100 + 300 * i, 5200, 4200]), 1.0) + .7 * bg(beyaz(n), 5000, 11000, 1)) * z * (1 + .06 * yavas(n, 14)), 1), AVLU, .2, .08)
def _(i):  # solgun hizmetkâr: dişlerin arasından tıslama
    sn = .46 + .06 * i; n = ns(sn); t = np.arange(n) / SR; z = zarf([(0, 0), (.035, 1), (sn * .55, .75), (sn, 0, -1)], n); f = np.interp(t, [0, .10, sn], [3000 + 300 * i, 4700, 3500]); y = svf(beyaz(n), f, 1.5) + .55 * bg(beyaz(n), 5200, 10500, 1) + .25 * svf(beyaz(n), 1700, 2.5); y = norm(y * z * (1 + .16 * yavas(n, 26)), 1); g = hirla(sn, np.interp(t, [0, .1, sn], [170, 240, 150]), [(800, 3, 1), (1900, 4, 1), (3200, 4, .8)], z, .3, .12, .6, 1.2); return odali(y * .85 + norm(g, 1) * .15, AVLU, .30, .12)
def _(i):  # solgun hizmetkâr: tıslama
    sn = .42 + .06 * i; n = ns(sn); t = np.arange(n) / SR; z = zarf([(0, 0), (.04, 1), (sn * .6, .7), (sn, 0, -1)], n); f = np.interp(t, [0, .1, sn], [3300 + 300 * i, 4600, 3000]); y = svf(beyaz(n), f, 2.6) + .5 * svf(beyaz(n), 1500, 3) + .35 * svf(beyaz(n), 7000, 2); y = norm(y * z * (1 + .35 * yavas(n, 34)), 1); g = hirla(sn, np.interp(t, [0, .1, sn], [150, 230, 140]), [(700, 3, 1), (1700, 4, 1), (3100, 4, .8)], z, .3, .12, .6, 1.0); return odali(y * .6 + norm(g, 1) * .4, AVLU, .35, .15)
@ses('inle', 1, -5)
def _(i):  # dev iniltisi: kükremenin ağır, uykulu kardeşi
    x = kukreme(1.15, dict(PK, f0=PK['f0'] * .80, yk=.55, b0=.6, b1=.6, boy=PK['boy'] * .92, son=1.6)); return odali(norm(x, 1), SALON, .25, .3)
def _(i): sn = 1.1; n = ns(sn); u = np.linspace(0, 1, n); z = zarf([(0, 0), (.18, 1), (.7, .8), (sn, 0, -1)], n); g = hirla(sn, np.interp(u, [0, .3, 1], [66, 84 - 8 * i, 52]), [(np.interp(u, [0, .4, 1], [300, 560, 330]), 4, 1), (np.interp(u, [0, .4, 1], [800, 1050, 780]), 5, .8), (2300, 5, .3)], z, .35, .04, .3, .5, dolu=2.6); return odali(norm(g, 1), SALON, .3, .3)
@ses('mizrak', 1, -5)
def _(i):  # geçen ıslık: perde yaklaşırken yüksek, geçince düşer
    sn = .50; n = ns(sn); t = np.arange(n) / SR; d = np.tanh((t - .20) / .07); y = norm(savurma(sn, .20, 160, 900 + 80 * i, 1.6, 2.0, .10, .2, 70, (.34, .32), .1), 1); f = (1500 + 130 * i) * (1 - .20 * d); w = svf(beyaz(n), f, 14) + .4 * svf(beyaz(n), f * 2.01, 14); ekle(y, norm(w * np.exp(-((t - .2) / .085) ** 2) * (1 + .3 * np.sin(2 * np.pi * 43 * t)), 1), 0, .5); return odali(y, AVLU, .25, .1)
def _(i):  # geçen ıslık: perde yaklaşırken yüksek, geçince düşer
    n = ns(.52); t = np.arange(n) / SR; d = np.tanh((t - .2) / .06); f = (1750 + 150 * i) * (1 - .22 * d); e = np.exp(-((t - .2) / .10) ** 2) + .15 * np.exp(-t / .2); y = svf(beyaz(n), f, 7) + .5 * svf(beyaz(n), f * 2.02, 7) + .5 * svf(beyaz(n), f * .42, 1.6); y = norm(y * e * (1 + .35 * np.sin(2 * np.pi * 47 * t)), 1); ekle(y, norm(savurma(.22, .05, 260, 1100, 1.6, 2, .1, .3), 1), 0, .4); return odali(y, AVLU, .25, .1)
@ses('kan_kuresi', 1, -7)
def _(i): y = np.zeros(ns(.5)); [ekle(y, kabarcik(ns(.12), f * (1 + .1 * i), t, g), a) for f, t, g, a in ((330, .10, .9, 0), (520, .07, .5, .035), (760, .05, .3, .07))]; ekle(y, cam(hz('A5') * (1, .944)[i], ns(.4), .22, 1, tut=(1, .35, .1, 0, 0)), .005, .22); ekle(y, norm(savurma(.4, .12, 260, 900, 1.5, 2.4, .05, .3), 1), 0, .3); return odali(y, AVLU, .35, .15)
@ses('kure_patla', 1, -5)
def _(i):  # kan küresi: ince cam çatlar, damlalar saçılır
    y = np.zeros(ns(.55)); ekle(y, cam((hz('D6'), hz('E6'))[i], ns(.5), .30, 1, tut=(1, .8, .5, .3, .2)), .002, .55); ekle(y, norm(tane(.3, lambda t: 420 * np.exp(-t / .06), 0, (2200, 7200), (.01, .05), (.05, .7)), 1), 0, .5); ekle(y, patla(ns(.1), 600, 2600, .045), 0, .6); ekle(y, darbe(700, 260, .08, ns(.2), .012), 0, .45); return odali(y, AVLU, .3, .12)
def _(i): y = np.zeros(ns(.5)); ekle(y, patla(ns(.1), 700, 4200, .035), 0, .9); ekle(y, darbe(620, 210, .10, ns(.2), .015), 0, .8); [ekle(y, kabarcik(ns(.09), r_(500, 1900), r_(.03, .07), 1), r_(.01, .16), r_(.1, .3)) for _ in range(9)]; ekle(y, cam(hz('E6') if i else hz('D6'), ns(.4), .2, 1, tut=(1, .5, .2, 0, 0)), .003, .16); return odali(y, AVLU, .3, .12)
@ses('sersem', 1, -5)
def _(i):  # yalpalayan küçük çan: bitiriş hazır
    n = ns(.95); t = np.arange(n) / SR; w = 1 + .018 * np.sin(2 * np.pi * 6.5 * t) * np.exp(-t / .5); y = np.zeros(n)
    for o, a, d in ((1, 1, .8), (2.0, .45, .5), (2.76, .4, .35), (5.4, .2, .16)): y += a * np.sin(2 * np.pi * np.cumsum(hz('A5') * o * w) / SR) * sondur(n, d)
    for o, a, d in ((1, .8, .7), (2.76, .3, .3)): y += a * np.sin(2 * np.pi * np.cumsum(hz('D6') * o * w[::-1]) / SR) * sondur(n, d, .09)
    y *= np.minimum(1, t / .001) * (1 + .35 * np.sin(2 * np.pi * 6.5 * t + 1)); y = norm(y, .6); ekle(y, tik(ns(.01), 3500, .005), 0, .4); return odali(y, SALON, .2, .2)
# ---- ölümler ----
@ses('petal_ol', 2, -7)
def _(i):  # kuru yapraklara dağılır, kül üfler
    sn = .85; y = norm(yg(hisirti(sn, 560 + 70 * i, 2100 + 120 * i, zar=[(0, 0), (.13, 1), (.85, 0, -1.4)]), 500, 1), .8); m = ns(sn); ekle(y, norm(yg(svf(renkli(m, .3), np.geomspace(1500, 700, m) * (1 + .15 * yavas(m, 8)), 1.5), 400, 1) * zarf([(0, 0), (.14, 1), (sn, 0, -1.4)], m), 1), 0, .16); return odali(y, SALON, .12, .12)
def _(i):  # kuru yapraklara dağılır, kül üfler
    sn = .85; y = norm(yaprak(sn, lambda t: 80 + 620 * np.exp(-((t - .12) / .16) ** 2) * (1 + .1 * i), (1500, 6800), (.005, .022)), .8); m = ns(sn); ekle(y, svf(renkli(m, .5), np.geomspace(700, 2300, m) * (1 + .15 * yavas(m, 8)), 1.4) * zarf([(0, 0), (.12, 1), (sn, 0, -1.6)], m), 0, .45); ekle(y, kanat_cirp(None, (500, 1100), .09), .05, .3); ekle(y, kanat_cirp(None, (500, 1100), .09), .16, .22); return odali(y, SALON, .15, .15)
@ses('guve_ol', 2, -8)
def _(i):  # güvelere dağılır: kadife kanatlar + minicik çanlar
    sn = 1.0; y = norm(kanatlar(sn, 9, [(0, .7), (.12, 1), (1.0, .05)], .62, 1.9), .5); nt = ('D6', 'A6', 'E6', 'D7', 'G6', 'A5', 'C7')
    for k in range(7): a = .02 + .10 * k + r_(0, .04); ekle(y, cam(hz(nt[(k * 3 + i) % 7]), ns(.5), .32, 1, tut=(1, .25, .06, 0, 0)), a, .17 * .93 ** k)
    m = ns(.7); ekle(y, svf(renkli(m, .4), np.geomspace(1200, 3600, m), 1.6) * zarf([(0, 0), (.1, 1), (.7, 0, -1.5)], m), 0, .16); return odali(y, SALON, .25, .25)
# ---- kahraman ----
@ses('hasar_v', 2, -4)
def _(i): y = yumruk(.36, s1=420, so=3, st=.10, d1=430, d2=170, dt=.16, dg=.8, ag=.8, kg=.25, dolu=2); n = ns(.26); z = zarf([(0, 0), (.02, 1), (.26, 0, -1.4)], n); ekle(y, norm((svf(beyaz(n), 1250 + 120 * i, 3) + .7 * svf(beyaz(n), 2700, 3)) * z, 1), .035, .33); ekle(y, norm(kumas(.3, 22, 14, [(0, 0), (.02, 1), (.3, 0, -2)]), 1), .01, .25); return odali(y, AVLU, .28, .1)
@ses('hasar_k', 2, -4)
def _(i): y = yumruk(.40, s1=380, so=3, st=.11, d1=400, d2=150, dt=.17, dg=.8, ag=.85, kg=.2, dolu=2); ekle(y, hir(.30, 1.35 + .15 * i, yk=.15, b1=.4), .03, .62); return odali(y, AVLU, .28, .1)
@ses('dusus_v', 1, -3)
def _(i): y = np.zeros(ns(1.9)); ekle(y, davul(.8), 0, .55); ekle(y, norm(kanatlar(1.7, 9, [(0, .2), (.35, 1), (.9, .7), (1.7, .03)], 1.0, 1.0), 1), .12, .9); [ekle(y, ciyak(), r_(.3, 1.2), r_(.05, .10)) for _ in range(5)]; m = ns(1.6); ekle(y, svf(renkli(m, .5), np.geomspace(2600, 320, m), 1.4) * zarf([(0, 0), (.25, 1), (1.6, 0, -1)], m), .05, .45); ekle(y, cam(hz('F#5'), ns(1.2), .9, 1, tut=(1, .4, .1, 0, 0)), .02, .2); return odali(y, SALON, .3, .3)
@ses('dusus_k', 1, -3)
def _(i): y = np.zeros(ns(2.0)); ekle(y, davul(1, .86), 0, 1.0); ekle(y, davul(.6, .8), .55, .5); ekle(y, hir(.6, .7, nef=.7, b1=.3), .03, .4); m = ns(1.8); f = np.geomspace(500, 1500, m) * (1 + .15 * yavas(m, 4)); ekle(y, norm((svf(renkli(m, .5), f, 2.6) + .5 * svf(beyaz(m), f * 1.9, 3)) * zarf([(0, 0), (.7, 1), (1.8, 0, -.6)], m), 1), .12, .5); return odali(y, SALON, .3, .3)
@ses('kalkti', 1, -5)
def _(i): y = np.zeros(ns(1.1)); n = ns(.7); t = np.linspace(0, 1, n); ekle(y, norm(svf(renkli(n, .4), np.geomspace(300, 2400, n), 2.4) * t ** 2.2, 1), 0, .5); [ekle(y, cam(hz(q), ns(.7), .5, 1)[::-1][-ns(.6):] * np.linspace(0, 1, ns(.6)) ** 1.5, .1, .16) for q in ('D5', 'A5')]; ekle(y, kalp1(True), .70, 1.0); ekle(y, kalp1(False), .86, .6); return odali(y, SALON, .25, .25)
@ses('kalp', 1, -4)
def _(i): y = np.zeros(ns(.55)); ekle(y, kalp1(True), 0, 1); ekle(y, kalp1(False), .17, .66); return odali(y, AVLU, .1, .02)
