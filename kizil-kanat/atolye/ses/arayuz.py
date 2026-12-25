"""Arayüz, yumurta ve yavru sesleri. Ton: re. Malzeme: çerçeve davul, arp, çan, koro, köz"""
from savas import *
from ejder import boga, kukre_kisa, HAMK, yogur, _Y
import calgi as C
m1 = lambda x: x.mean(0) if x.ndim == 2 else x
def koz(n, yog, g=1.): return g * catirti(n, yog, (1800, 7500), 1., (.0005, .0025), .7)
def dokun(i): tohum(1100 + i); n = ns(.16); return sonla(kat((m1(C.bendir('k', 1.)), 0, 1.), (N1(odun(610 + 60 * i, .03)), 0, .45), (dus(300, 170, .05, n, .01), 0, .5), boy=.16), .0005, .05)
def onay(i): tohum(1104); x = kat((m1(C.bendir('D', .8)), 0, 1.), (m1(C.cal('arp', 'D4', .8, .9)), 0, 2.2), (m1(C.cal('arp', 'A4', .8, .9)), .075, 2.2), (m1(C.cal('cam', 'D6', .6, .5)), .075, .35), (koz(ns(.5), 40), .02, .12), boy=1.0); return sonla(x, .0005, .4)
def geri(i): tohum(1106); x = kat((m1(C.bendir('t', .8)), 0, .7), (m1(C.cal('arp', 'A3', .5, .8)), 0, 1.5), (m1(C.cal('arp', 'D3', .5, .8)), .07, 1.5), boy=.6); return sonla(x, .0005, .25)
def yukselt(i):  # köz büyür, arp tırmanır, korno kapatır
    tohum(1108); n = ns(2.3); L = [(m1(C.cal('arp', nt, 1.2, .75 + .03 * k)), .055 * k, 1.5) for k, nt in enumerate(('D3', 'A3', 'D4', 'F#4', 'A4', 'D5', 'F#5', 'A5'))]; h = kat(*[(m1(C.cal('korno', nt, .95, .85, ac=.03, kap=.4)), .42, .9) for nt in ('D3', 'A3', 'F#4')]); a = tutustu(1); return sonla(kat(*L, (h, 0, .8), (a / np.max(np.abs(a)), .0, .16), (m1(C.davul(.8)), .42, .9), (m1(C.cal('cam', 'D6', 1., .6)), .44, .5), (koz(n, 60 * np.linspace(1, 0, n)), 0, .12), boy=2.3), .001, .8)
def yildiz(i): tohum(1110 + i); nt = (('D5', 'A5'), ('F#5', 'D6'), ('A5', 'F#6'))[i]; return sonla(kat((m1(C.cal('cam', nt[0], .7, .9)), 0, 1.), (m1(C.cal('cam', nt[1], 1., .9)), .06, 1.), (m1(C.cal('arp', nt[0], 1., .8)), 0, 1.4), (m1(C.bendir('t', .7)), 0, .7), (tutustu(0)[:ns(.5)], 0, .06), boy=1.5), .0005, .8)
def kilit(i):  # ağır kilit açılır, ardından ışık
    tohum(1114); x = kat((demir(980, .10, ns(.3)), .02, .5), (N1(odun(240, .06)), .02, .7), (demir(720, .16, ns(.4)), .20, .6), (dus(110, 48, .4, ns(.8), .05), .21, .9), (N1(tas(.5)), .21, .5), *[(m1(C.cal('arp', nt, 1.3, .8)), .40 + .06 * k, 1.4) for k, nt in enumerate(('D4', 'A4', 'D5', 'F#5'))], (m1(C.koro(['D3', 'A3', 'F#4'], 1.0, .6, 'a', .25, .7, 4)), .38, .75), boy=2.3); return sonla(x, .001, .7)
def top_hazir(i): tohum(1118); n = ns(.7); a = tutustu(0); return sonla(kat((sonla(a[ns(.05):ns(.6)], .02, .2), 0, .55), (m1(C.cal('arp', 'D4', .5, .7)), .05, .8), (koz(n, 30), 0, .10), boy=.7), .01, .25)
def top_yok(i): tohum(1120); n = ns(.42); b = bant(n, 300, 1800, 1) * can_(n, .05, .03, .10); return sonla(kat((m1(C.bendir('s', .9)), 0, .6), (b, 0, .22), (dus(140, 80, .12, n, .02), 0, .5), boy=.42), .002, .12)
def kor(i):  # köz toplanır: yumuşak, küçük, sıcak
    tohum(1124 + i); nt = ('D5', 'E5', 'F5', 'A5')[i]; n = ns(.55); return sonla(kat((m1(C.cal('marimba', nt, .3, .7)), 0, 1.), (m1(C.cal('cam', C.midi(nt) + 12, .3, .35)), .005, .35), (koz(n, 70 * np.exp(-np.arange(n) / SR / .1)), 0, .10), boy=.55), .001, .2)
def _vurus(f, sn=.3, uz=1.):  # bir kalp vuruşu: göğüste tok ses; üst sesleri küçük hoparlörde de duyulsun diye
    n = ns(sn); t = np.arange(n) / SR; return .7 * dus(f * 1.7, f, .16 * uz, n, .03) + .8 * bg(R.standard_normal(n), 60, 260, 1) * np.exp(-t / .04) + .9 * dus(f * 5.6, f * 3.6, .10 * uz, n, .022) + .4 * dus(f * 9, f * 6, .06 * uz, n, .018) + .6 * bg(R.standard_normal(n), 220, 750, 1) * np.exp(-t / .035)
def kalp_az(i):  # az can: kendi kalbimiz
    tohum(1130); return sonla(doygun(dolgun(kat((_vurus(52), .005, 1.), (_vurus(60), .205, .7), boy=.62), 1.3), 1.6), .003, .2)
def kalp(i):  # yumurtanın kalbi: sıcak uğultu içinde yavaş iki vuruş. Döngü 3.6 sn, içinde üç kalp atışı
    tohum(1134); N_ = ns(3.6); t = np.arange(N_) / SR; f = lambda h: round(h * 3.6) / 3.6; u = sum(a * np.sin(2 * np.pi * f(h) * t + p) * (1 + .3 * np.sin(2 * np.pi * k / 3.6 * t + p)) for h, a, p, k in ((73.4, .35, 0, 3), (146.8, .8, 1, 3), (220., .7, 2, 2), (293.7, .6, .5, 3), (370., .42, 3, 1), (440., .32, 1.7, 2), (587.3, .22, 4, 3), (740., .13, 2.2, 1))); y = .15 * u
    for k in range(3):
        for a, g, h in ((.10, 1., 55), (.34, .62, 63)): x = _vurus(h, .45, 1.3); j = (ns(a + 1.2 * k) + np.arange(len(x))) % N_; np.add.at(y, j, x * g * 1.5)
    return dolgun(np.tile(y, 3), .9)[N_:2 * N_]
def yumurta_al(i):  # yumurta geri alındı: sıcak kabarma, koro, arp, kalp
    tohum(1138); L = [(m1(C.cal('arp', nt, 1.6, .7 + .03 * k)), .05 + .062 * k, 1.5) for k, nt in enumerate(('D3', 'A3', 'D4', 'E4', 'F#4', 'A4', 'D5', 'E5', 'F#5', 'A5', 'D6'))]; k = kalp_az(0); x = kat(*L, (m1(C.koro(['D4', 'F#4', 'A4'], 2.0, .8, 'a', .55, 1.2, 4, kadin=True)), .25, .95), (m1(C.koro(['D3', 'A3'], 2.0, .7, 'o', .5, 1.2, 4)), .25, .8), (sum(m1(C.cal('cello', nt, 2.2, .8, ac=.3, kap=.8)) for nt in ('D2', 'A2', 'F#3')), .2, .7), (m1(C.cal('cam', 'D6', 2., .5)), .74, .4), (k, 0, .5), (k, .95, .5), (m1(C.zil(.5, 'swell')), .0, .25), boy=4.2); return sonla(yansit(x, VADI, .12)[:ns(4.4)], .003, 1.4)
def catla(i): tohum(1142 + i); n = ns(.55); y = np.zeros(n); L = [K1(f'o/twig_snap-{1 + i % 2}', (1.1, .95, 1.25)[i]), K1(f'f/porcelain-{(2, 4, 3)[i]}', 1.2)]; ekle(y, bastan(L[0]), .01, 1.); ekle(y, ag(bastan(L[1]), 7000, 1), .012, .35); y += .8 * catirti(n, 130 * np.exp(-np.arange(n) / SR / .07), (1500, 6500), 1.2, (.0004, .0016), .8); ekle(y, N1(odun(780, .02)), .01, .5); ekle(y, dus(190, 110, .08, ns(.2), .02), .01, .4); return sonla(y, .0005, .15)
def cikcik(i, uz=None):  # yavru: annenin sesi, küçük bedende
    q = (('a1', 2.2, 3.3, 4.2, (.8, 1.35, 1.0)), ('a4', 5.15, 6.1, 3.8, (.7, 1.1, 1.45)), ('aci1', .3, 1.4, 4.6, (1.3, 1.0, .7)), ('a1', 3.0, 3.9, 5.2, (.9, 1.4, .85)), ('a2', 2.4, 3.9, 4.0, (.75, 1.15, 1.5)))[i]; tohum(1150 + i); x = kirp(kay(HAMK[q[0]][0]), q[1], q[2]); u = len(x) / SR / q[3]; x = bant_hiz(x, [(0, q[3] * q[4][0]), (u * .45, q[3] * q[4][1]), (u, q[3] * q[4][2])]); n = len(x); x = raf(yg(x, 350, 2), 2600, 4, .6); y = x / np.std(x) + .10 * bant(n, 2500, 8000, 1) * izle(x, .003, .02) / np.std(x); return sonla(y, .012, .06)
def yavru(i):
    a = cikcik(i); b = cikcik((i + 2) % 5) if i in (1, 4) else None; y = np.zeros(ns(.95)); ekle(y, N1(a), 0, 1.); 
    if b is not None: ekle(y, N1(b), len(a) / SR + .07, .8)
    return sonla(yansit(y, ODA, .10), .002, .15)
def dogum(i):  # çatlar, kabuk dökülür, ilk ses
    tohum(1146); n = ns(3.6); y = np.zeros(n)
    for k, a in enumerate((.05, .62, 1.0, 1.22, 1.36)): ekle(y, N1(catla(k % 3)), a, (.6, .7, .8, .9, 1.)[k])
    c = N1(cam(0)); ekle(y, ag(bant_hiz(c, .62), 4200, 1), 1.44, .5); ekle(y, N1(tas(.12)), 1.44, .7); L = [N1(odun(r_(620, 1500), .025)) for _ in range(10)]; an = np.sort(1.5 + R.exponential(.18, 16)); y += tane(n, L, an, R.uniform(.8, 1.4, 16), R.uniform(.1, .45, 16)); ekle(y, K1('o/squish-3', .8), 1.50, .22); ekle(y, N1(cikcik(0)), 2.12, .75); ekle(y, N1(cikcik(3)), 2.55, .8); ekle(y, m1(C.cal('arp', 'D5', 1., .6)), 1.46, .5); return sonla(y, .001, .4)
SES = {k.__name__: dict(f=k, n=n, don=d) for k, n, d in ((dokun, 2, 0), (onay, 1, 0), (geri, 1, 0), (yukselt, 1, 0), (yildiz, 3, 0), (kilit, 1, 0), (top_hazir, 1, 0), (top_yok, 1, 0), (kor, 4, 0), (kalp_az, 1, 0), (kalp, 1, 1), (yumurta_al, 1, 0), (catla, 3, 0), (yavru, 5, 0), (dogum, 1, 0))}
