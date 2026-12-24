"""Efektler 1: dövüşün kalbi. Her işlev tek kanal 48 kHz ses döndürür; @ses adı, çeşit sayısı, tepe (dB)"""
from malzeme import *
import kit as K
import json, d3 as YR
PH = json.load(open('p_hirla2.json'))
SES = {}
def ses(ad, cesit=1, tepe=-3, **o):
    def d(f): SES[ad] = dict(f=f, cesit=cesit, tepe=tepe, **o); return f
    return d
def uret(ad, i): K.tohum(sum(map(ord, ad)) * 97 + i * 13 + 5); s = SES[ad]; x = s['f'](i); x = yg(x, 45, 2); x = sonla(x, .0008, s.get('kuyruk', .03)); return norm(x, db(s['tepe']))
def yumruk(sn, tf=1000, tg=.10, s1=590, so=3.2, st=.12, sg=1.2, d1=547, d2=261, dt=.14, di=.01, dg=.43, ag=.12, kf=980, kg=.45, dolu=3.0):
    y = np.zeros(ns(sn)); ekle(y, tik(ns(.03), tf, .014), 0, tg); ekle(y, patla(ns(st * 1.6), s1, s1 * so, st), 0, sg * 1.6); ekle(y, darbe(d1, d2, dt, ns(dt * 1.6), di), 0, dg * 1.3); ekle(y, darbe(190, 78, .22, ns(.32), .03), 0, ag); ekle(y, tahta(kf, ns(.08), 1, .035), .006, kg); return np.tanh(y * dolu)
RE, FA, LA = hz('D6'), hz('F#6'), hz('A6')
# ---- beyaz an: ince cam ----
@ses('tink', 1, -4)
def _(i):
    n = ns(.42); y = cam(hz('D7'), n, .42, 1, tut=(1, .5, .22, .1, .05)) + .55 * cam(hz('A7'), n, .26, 1, tut=(1, .4, .2, 0, 0)) + .5 * kip([hz('D6'), hz('D6') * 1.004], .3, [.7, .3], n); y *= np.minimum(1, np.arange(n) / 30); y[:ns(.012)] += tik(ns(.012), 6000, .005) * 1.1; return odali(y, AVLU, .35, .12)
@ses('tam_zamani', 1, -3)
def _(i):  # ters cam içeri çekilir, açılır; sonra dünya suyun altında kalır
    n = ns(1.15); y = np.zeros(n); a = ns(.20); c = cam(hz('D6'), ns(.5), .5) + .8 * cam(hz('A6'), ns(.5), .45) + .5 * cam(hz('D7'), ns(.5), .3); t = c[:a][::-1] * np.linspace(0, 1, a) ** 1.4; ekle(y, t, 0, .55); ekle(y, svf(beyaz(a), np.geomspace(500, 5200, a), 1.4) * np.linspace(0, 1, a) ** 3, 0, .32)
    ekle(y, cam(hz('D6'), ns(.9), .9, tut=(1, .45, .2, .1, .05)), .20, .42); ekle(y, cam(hz('A5'), ns(.9), .8, tut=(1, .3, .1, 0, 0)), .20, .35); ekle(y, darbe(330, 105, .34, ns(.5), .05), .20, .95); ekle(y, patla(ns(.3), 180, 900, .16), .20, .35)
    m = ns(.9); e = zarf([(0, 0), (.08, 1, -2), (.9, 0, -1.5)], m); ekle(y, svf(renkli(m, .7), np.geomspace(900, 260, m) * (1 + .22 * yavas(m, 5)), 2.2) * e, .22, .38); return odali(y, SALON, .22, .15)
def tepki(y, f=1100, g=.30, sn=.045):  # basış anında duyulan ilk kıpırtı: kumaş ve kavrama. Parmak cevabını hemen alsın
    n = ns(sn); t = np.arange(n) / SR; z = np.minimum(1, t / .0025) * np.exp(-t / (sn * .32)); x = svf(renkli(n, .4), f * (1 + .8 * np.exp(-t / .006)), 1.2) * z + .35 * bg(beyaz(n), 1800, 5200, 1) * z ** 2; return ekle(y, norm(x, 1), 0, g)
# ---- kan kılıcı: üç kesik, dizi yükselir (re, fa diyez, la), son atılım ----
def kilic(sn, tp, nota, f1, f2, g=1, uz=.32):
    n = ns(sn); y = savurma(sn, tp, f1 * .7, f2 * .72, 1.7, 2.1, .30, .22, 70, (.32, .30), .25); y = norm(y, 1); m = n - ns(tp * .35); t = np.arange(m) / SR; e = np.minimum(1, t / (tp * .65)) ** 2 * 10 ** (-3 * np.maximum(0, t - tp * .7) / uz)
    c = topla(np.full(m, nota) * 2 ** (np.interp(t, [0, tp * .65, sn], [-70, 0, 6]) / 1200), np.array([[1], [0], [0]]) * .5) + kip(nota * np.array([1.003, 2.32, 2.327, 4.25]), 9, [.4, .5, .3, .22], m); c *= e * (1 + .25 * yavas(m, 30)); ekle(y, c, tp * .35, .30 * g); tepki(y, 1500, .30)
    ekle(y, yg(beyaz(ns(.09)), 4800) * zarf([(0, 0), (.035, 1, 1), (.09, 0, -1.5)], ns(.09)), tp - .035, .08); return y
@ses('kilic1', 2, -5, tp=.10)
def _(i): return odali(kilic(.34, .10, RE * (1 if i == 0 else 1.0), 420, 2500 + 200 * i), AVLU, .28, .12)
@ses('kilic2', 2, -5, tp=.15)
def _(i): return odali(kilic(.40, .15, FA, 520, 2900 - 250 * i), AVLU, .28, .12)
@ses('kilic3', 2, -4, tp=.22)
def _(i): return odali(kilic(.52, .22, LA, 380, 3300 + 200 * i, 1.15, .42), AVLU, .3, .14)
@ses('kilic4', 1, -4, tp=.30)
def _(i):  # atılım: çekilen nefes, uzayan hız, sonra yutulan ses
    y = savurma(.46, .27, 300, 3600, 2.2, 2.6, .5, .2, 80, (.5, .10)); y = norm(y, 1); n = len(y); t = np.arange(n) / SR; y += .3 * topla(np.geomspace(hz('D5'), hz('D6'), n), np.array([[1], [.35], [.2]])) * np.clip(t / .27, 0, 1) ** 2 * np.clip((.33 - t) / .06, 0, 1); return odali(sonla(y, .001, .05), AVLU, .22, .1)
def yirt(sn, f1, f2, yog=2600):  # kâğıt / kumaş yırtılması
    n = ns(sn); t = np.arange(n) / n; im = (K.R.random(n) < yog / SR * (.5 + t)) * K.R.exponential(1, n) * K.R.choice([-1, 1], n); fc = np.geomspace(f1, f2, n); return (svf(im, fc, 1.1) * 3 + svf(im, fc * 2.1, 1.4) * 2 + .10 * svf(beyaz(n), fc, 1)) * np.minimum(1, t / .05) * (1 - t) ** .5
@ses('v4_kesik', 1, -2.5)
def _(i):  # beş kesik bir anda açılır
    y = np.zeros(ns(.75))
    for k, (t, g) in enumerate(((0, 1), (.038, .8), (.071, .9), (.100, .75), (.127, 1))): ekle(y, norm(yirt(.075, 1500 + 420 * k, 5200 + 500 * k), 1), t, g * 1.25); ekle(y, patla(ns(.06), 420, 1900, .045), t, .6 * g); ekle(y, cam((hz('D6'), hz('F#6'), hz('A6'), hz('D7'), hz('F#7'))[k], ns(.5), .34, tut=(1, .5, .2, 0, 0)), t + .004, .17)
    ekle(y, darbe(420, 120, .22, ns(.4), .025), .0, .55); ekle(y, darbe(460, 150, .20, ns(.3), .025), .127, .50); return odali(np.tanh(y * 1.2), AVLU, .35, .16)
@ses('kilic_kos', 1, -4, tp=.17)
def _(i): return odali(kilic(.46, .17, hz('E6') if 0 else RE, 300, 3000, .9, .4), AVLU, .28, .14)
# ---- pençe: kumaş, hava, boğaz ----
def pence(sn, tp, f1, f2, kenar=.5):  # ağır hava + üç tırnağın ince ıslığı
    y = norm(savurma(sn, tp, f1, f2, 1.6, 2.0, .10, .24, 70, (.30, .32), .1), 1); u = 0
    for k in (-1, 0, 1): u = u + savurma(sn, tp + k * .012, f1 * 3 * (1 + .16 * k), f2 * 2.6 * (1 + .20 * k), 3.4, 4.5, 0, .25, 60, (.24, .16), .25)
    return tepki(y + kenar * norm(u, 1), 700, .42, .055)
@ses('pence1', 3, -4, tp=.14)
def _(i): return odali(pence(.40, .14, 118 + 12 * i, 700 + 70 * i, .55), AVLU, .25, .1)
def _(i): return odali(pence(.40, .165, 210 + 20 * i, 1500 + 160 * i, .42, 78 + 7 * i), AVLU, .25, .1)
@ses('pence3', 2, -3, tp=.29)
def _(i):  # üçüncü pençe: gırtlak + kocaman bir kol
    y = pence(.60, .29, 95, 800 - 60 * i, .6); h = norm(YR.kukre(.46, dict(PH, f0=PH['f0'] * (1 - .08 * i))), 1); ekle(y, h, .0, .62); return odali(np.tanh(y * 1.1), AVLU, .28, .14)
def _(i): return odali(pence(.58, .29, 170, 1750 - 150 * i, .72, 66 + 6 * i, 1), AVLU, .28, .14)
# ---- isabet ----
@ses('vurus_kilic', 3, -3)
def _(i):  # kesik: kısa sürtünme + kuru şak
    y = yumruk(.30, s1=700 + 60 * i, d1=640 + 40 * i, d2=250, st=.075, dt=.10, dg=.5, ag=.32, kg=.15, dolu=1.6); s = ns(.055); ekle(y, svf(beyaz(s), np.geomspace(7600 + 400 * i, 2000, s), 1.3) * zarf([(0, 0), (.002, 1), (.055, 0, -3)], s), 0, .62); ekle(y, cam(hz('D7') * (1, 1.122, .944, 1.05)[i], ns(.12), .09, tut=(1, .5, 0, 0, 0)), 0, .07); ekle(y, norm(yaprak(.24, lambda t: 260 * np.exp(-t / .07)), 1), .03, .12); return odali(y, AVLU, .25, .08)
def _(i):  # kesik: kısa sürtünme + kuru tok
    y = np.zeros(ns(.28)); s = ns(.05); ekle(y, svf(beyaz(s), np.geomspace(7200 + 500 * i, 2100, s), 1.3) * zarf([(0, 0), (.002, 1), (.05, 0, -3)], s), 0, 1.0); ekle(y, cam(hz('D7') * (1, 1.122, .944, 1.05)[i], ns(.12), .09, tut=(1, .5, 0, 0, 0)), 0, .13)
    ekle(y, darbe(900 + 60 * i, 300, .09, ns(.16), .011), .005, .85); ekle(y, darbe(260, 130, .13, ns(.2), .02), .006, .60); ekle(y, patla(ns(.12), 600, 2600, .055), .004, 1.25); ekle(y, norm(yaprak(.24, lambda t: 260 * np.exp(-t / .07)), 1), .03, .16); return odali(np.tanh(y * 1.5), AVLU, .22, .08)
def _(i):  # kesik: ıslık gibi kısa sürtünme + kuru gövde
    y = np.zeros(ns(.26)); s = ns(.045); ekle(y, svf(beyaz(s), np.geomspace(6800 + 500 * i, 2300, s), 1.2) * zarf([(0, 0), (.003, 1), (.045, 0, -2)], s), 0, .75); ekle(y, cam(hz('D7') * (1, 1.122, .944, 1.05)[i], ns(.12), .09, tut=(1, .5, 0, 0, 0)), 0, .16)
    ekle(y, darbe(430 + 25 * i, 185, .13, ns(.2), .016), .006, 1.0); ekle(y, darbe(150, 82, .16, ns(.2), .02), .006, .55); ekle(y, patla(ns(.12), 420, 1700, .07), .005, .85); ekle(y, yaprak(.22, lambda t: 260 * np.exp(-t / .06)), .02, .22); return odali(np.tanh(y * 1.5), AVLU, .22, .08)
@ses('vurus_pence', 3, -2.5)
def _(i):  # etli, kemikli vuruş
    y = yumruk(.36, s1=560 + 45 * i, d1=540 - 25 * i, d2=225, st=.115, dt=.15, dg=.62, ag=.55, kf=900 + 90 * i, kg=.5, dolu=2.4); ekle(y, norm(yirt(.05, 1300, 3600, 1500), 1), .010, .09); return odali(y, AVLU, .32, .1)
def _(i):  # etli, kemikli vuruş: şak + tok gövde
    y = np.zeros(ns(.34)); ekle(y, tik(ns(.012), 1500, .010), 0, .75); ekle(y, patla(ns(.14), 700, 2400, .050), 0, 1.5); ekle(y, darbe(780 - 40 * i, 235, .13, ns(.24), .014), 0, 1.15); ekle(y, darbe(210, 88, .20, ns(.3), .03), 0, .75); ekle(y, patla(ns(.2), 260, 900, .11), .002, .9)
    ekle(y, tahta(760 + 90 * i, ns(.08), 1, .035), .005, .42); ekle(y, tahta(1250 + 70 * i, ns(.06), 1, .025), .017, .25); ekle(y, norm(yirt(.05, 1300, 3600, 1500), 1), .010, .13); return odali(np.tanh(y * 1.6), AVLU, .26, .1)
def _(i):  # kapkara, etli yumruk: tok gövde + kemik tıkırtısı + yırtık
    y = np.zeros(ns(.32)); ekle(y, tik(ns(.01), 2400, .006), 0, .5); ekle(y, darbe(390 - 18 * i, 150, .17, ns(.26), .02), 0, 1.15); ekle(y, darbe(125, 62, .22, ns(.3), .03), 0, .8); ekle(y, patla(ns(.16), 260, 1250, .10), .001, .95); ekle(y, tahta(720 + 90 * i, ns(.08), 1, .035), .004, .30); ekle(y, tahta(1150 + 60 * i, ns(.06), 1, .025), .016, .18); ekle(y, norm(yirt(.06, 1100, 3600, 1800), 1), .008, .20); return odali(np.tanh(y * 1.7), AVLU, .24, .1)
@ses('vurus_agir', 2, -2)
def _(i):  # kemik ve toprak
    y = yumruk(.72, s1=430 + 40 * i, d1=460, d2=160, st=.17, dt=.26, dg=.85, ag=.95, kf=700 + 80 * i, kg=.7, dolu=2.0); ekle(y, darbe(120, 48, .42, ns(.6), .05), 0, .55)
    for k in range(5): ekle(y, tahta(r_(560, 1500), ns(.09), 1, r_(.03, .06)), .012 + .015 * k + r_(0, .006), r_(.12, .26))
    ekle(y, tane(.45, lambda t: 170 * np.exp(-t / .12), .05, (700, 3600), (.008, .03), (.05, .5)), .03, .22); return odali(np.tanh(y * 1.2), AVLU, .36, .2)
def _(i):  # kemik ve toprak
    y = np.zeros(ns(.70)); ekle(y, tik(ns(.014), 1300, .012), 0, .9); ekle(y, patla(ns(.2), 500, 2100, .075), 0, 1.5); ekle(y, darbe(620, 165, .24, ns(.45), .022), 0, 1.3); ekle(y, darbe(150, 52, .40, ns(.6), .05), 0, 1.0); ekle(y, patla(ns(.32), 200, 900, .22), .001, 1.0)
    for k in range(5): ekle(y, tahta(r_(560, 1500), ns(.09), 1, r_(.03, .06)), .006 + .013 * k + r_(0, .006), r_(.3, .55))
    ekle(y, tane(.45, lambda t: 170 * np.exp(-t / .12), .05, (700, 3600), (.008, .03), (.05, .5)), .03, .45); return odali(np.tanh(y * 1.5), AVLU, .36, .2)
def _(i):  # kemik ve toprak
    y = np.zeros(ns(.62)); ekle(y, tik(ns(.012), 1800, .008), 0, .7); ekle(y, darbe(330, 118, .30, ns(.5), .03), 0, 1.2); ekle(y, darbe(105, 46, .42, ns(.6), .05), 0, 1.1); ekle(y, patla(ns(.3), 180, 900, .20), .001, 1.0)
    for k in range(5): ekle(y, tahta(r_(520, 1500), ns(.09), 1, r_(.03, .06)), .006 + .013 * k + r_(0, .006), r_(.22, .45))
    ekle(y, tane(.42, lambda t: 150 * np.exp(-t / .10), .05, (700, 3600), (.008, .03), (.05, .5)), .03, .35); ekle(y, renkli(ns(.45), 1.2) * zarf([(0, 0), (.02, 1), (.45, 0, -3)], ns(.45)), .01, .16); return odali(np.tanh(y * 1.6), AVLU, .34, .2)
@ses('kalkan', 2, -4)
def _(i):  # levhaya çarpan uç: kısa, boğuk çınlama
    n = ns(.5); y = metal((318, 356, 291)[i], n, .30, .5, 11, 31 + i) + metal((1240, 1120, 1390)[i], n, .16, .35, 7, 41 + i); y *= np.minimum(1, np.arange(n) / 20); ekle(y, tik(ns(.01), 3000, .005), 0, 1.2); ekle(y, darbe(260, 170, .10, ns(.2), .02), 0, 1.0); ekle(y, patla(ns(.1), 700, 3500, .03), 0, .7); return odali(np.tanh(y * 1.2), AVLU, .3, .14)
@ses('kalkan_kir', 1, -2)
def _(i):
    n = ns(.95); y = metal(236, n, .7, .55, 13, 51) + metal(610, n, .5, .4, 11, 52) + metal(1730, n, .3, .25, 9, 53); ekle(y, tik(ns(.012), 2500, .007), 0, 1.4); ekle(y, darbe(290, 96, .34, ns(.5), .035), 0, 1.5); ekle(y, patla(ns(.4), 300, 2600, .20), 0, .9)
    for k in range(6): ekle(y, metal(r_(700, 2600), ns(.25), r_(.08, .2), 1, 6), .06 + .07 * k + r_(0, .04), r_(.12, .3) * .9 ** k)
    ekle(y, tahta(420, ns(.12), 1, .07), .03, .8); return odali(np.tanh(y * 1.1), AVLU, .35, .2)
# ---- sis adımı, pelerin, yan sıçrayış ----
@ses('sis_adimi', 2, -5)
def _(i):  # içeri çekilen nefes, kesilir; öte yanda pelerin toplanır
    n = ns(.165); t = np.linspace(0, 1, n); e = (np.exp(3.2 * t) - 1) / (np.exp(3.2) - 1); f = np.geomspace(480 + 40 * i, 2300 + 250 * i, n); x = svf(renkli(n, .3), f, 2.6) + .7 * svf(beyaz(n), f * 2.35, 3.2) + .5 * svf(beyaz(n), 900, 1.2); y = np.zeros(ns(.62)); ekle(y, norm(sonla(x * e, .002, .004), 1), 0, .9)
    ekle(y, darbe(420, 130, .12, ns(.2), .03), .164, .55); m = ns(.42); g = svf(renkli(m, .5), np.geomspace(2100, 480, m) * (1 + .2 * yavas(m, 12)), 1.3) * zarf([(0, 0), (.012, 1), (.42, 0, -2.6)], m); ekle(y, norm(g, 1), .168, .50); ekle(y, norm(kumas(.4, 24, 13, [(0, 0), (.02, 1), (.4, 0, -2)]), 1), .17, .42); return odali(y, AVLU, .3, .1)
def _(i):  # içeri çekilen nefes, kesilir; öte yanda pelerin toplanır
    n = ns(.165); t = np.linspace(0, 1, n); e = (np.exp(3.4 * t) - 1) / (np.exp(3.4) - 1); f = np.geomspace(480 + 40 * i, 2300 + 250 * i, n); x = svf(renkli(n, .3), f, 2.6) + .7 * svf(beyaz(n), f * 2.35, 3.2) + .4 * svf(beyaz(n), 900, 1.2); y = np.zeros(ns(.56)); ekle(y, norm(sonla(x * e, .002, .004), 1), 0, .9)
    ekle(y, tik(ns(.008), 2500, .004), .163, .35); ekle(y, darbe(240, 110, .12, ns(.2), .03), .166, .75); m = ns(.36); g = svf(renkli(m, .5), np.geomspace(1900, 520, m) * (1 + .2 * yavas(m, 12)), 1.3) * zarf([(0, 0), (.012, 1), (.36, 0, -2.6)], m); ekle(y, norm(g, 1), .17, .42); ekle(y, norm(kumas(.3, [(0, .9), (.052 + .01 * i, .6), (.115, .35)]), 1), .175, .34); return odali(y, AVLU, .3, .1)
def etek(sn, hz1, hz2, f, zar, ta=.022, td=.045, tiz=.22):  # dalgalanan ağır kumaş: yumuşak başlayan çırpmalar, yavaşlar
    n = ns(sn); y = np.zeros(n); t = 0.0
    while t < sn - .02:
        u = t / sn; per = 1 / (hz1 * (hz2 / hz1) ** u) * r_(.88, 1.14); g = np.interp(t, [a[0] for a in zar], [a[1] for a in zar]) * r_(.7, 1.1)
        for d, k, q in ((0, 1, 1), (per * .46, .62, .7)):
            m = min(ns(ta + td * 3.2), n - ns(t + d)); 
            if m < 60: continue
            a = np.arange(m) / SR; e_ = np.where(a < ta, np.sin(np.pi / 2 * a / ta) ** 2, np.exp(-(a - ta) / td)); c = f * q * (1 + .7 * (e_ - .5)) * r_(.85, 1.15); ekle(y, yg((svf(renkli(m, .8), np.maximum(90, c), 1.3) + tiz * bg(beyaz(m), 2200, 6000, 1) * e_ + .5 * bg(renkli(m, 1), 150, 420, 1)) * e_, 110, 1), t + d, g * k)
        t += per
    return y
def pelerin(p, i=0):  # yelken gibi dolan ağır kumaş: yükselen hava, yumuşak fump, birkaç geniş çırpınış
    y=np.zeros(ns(1.1)); T=p['yuk']; m=ns(T+.10); a=np.arange(m)/SR; e=np.where(a<T,(a/T)**p['eg'],np.exp(-(a-T)/.035)); ekle(y,norm(svf(renkli(m,.5),np.geomspace(p['f0'],p['f1'],m),p['q'])*e,1),0,p['hg']); m=ns(.42); a=np.arange(m)/SR; e=np.minimum(1,a/p['at'])**1.5*np.exp(-np.maximum(0,a-p['at'])/p['dt']); ekle(y,norm(svf(renkli(m,.8),p['ff']*(1+.6*e),1.0)*e,1),T-.01,p['fg']); ekle(y,darbe(300,140,.16,ns(.3),.04)*np.minimum(1,np.arange(ns(.3))/ns(.012)),T,p['dg'])
    ekle(y,norm(etek(.86,p['h1'],p['h2'],p['fe']*(1+.08*i),[(0,1),(.15,.8),(.5,.4),(.86,.02)],p['ta'],p['td'],p['tiz']),1),T+.04,p['eg2']); return odali(np.tanh(y*1.1),AVLU,.18,.08)
PPEL = dict(json.load(open('p_pel.json')), yuk=.125)
@ses('pelerin_ac', 2, -3)
def _(i): return pelerin(PPEL, i)
