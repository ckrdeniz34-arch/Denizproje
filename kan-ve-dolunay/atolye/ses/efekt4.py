"""Efektler 4: müzikli kısa cümleler (taş uyandı, bölge düştü, komutan, yer adı, son dalga)."""
from efekt3 import *
import calgi as C, muzik as MZ
def L_(s, q=.8, g=.85, b=0): return [(b + t * q, d * q, n, v, f) for t, d, n, v, f in MZ.cumle(s, 0, g)]
def cek(y, f, L, g=1, **o): b = L[0][0]; sn = max(t + d for t, d, *_ in L) - b + .1; ekle(y, f([(t - b, d, n, v, fl) for t, d, n, v, fl in L], sn, **o), b, g)
def boynuz(sn, notalar, g=1, z=None):  # kalın boynuz topluluğu
    n = ns(sn); t = np.arange(n) / SR; z = zarf(z or [(0, 0), (.12, .8), (sn * .7, 1), (sn, 0, -1)], n); y = np.zeros(n); F = 90
    for nt in notalar: f = np.full(n, hz(nt)) * 2 ** (5 * yavas(n, 4) / 1200); zz = np.interp(np.linspace(0, n - 1, F), np.arange(n), z); y += topla(f, np.array([np.exp(-k * hz(nt) / (320 + 1200 * zz)) * zz * (1 + .8 * np.exp(-((k * hz(nt) - 520) / 240) ** 2)) for k in range(1, 27)]))
    return np.tanh(norm(y, 1) * 1.5) * g
@ses('tas_uyandi_v', 1, -3)
def _(i):  # vampir teması tamamlanır: re la si♭ la fa♯ ... re
    y = np.zeros(ns(5.6)); L = L_('D4:.5 A4:1.25b@.95 Bb4:.25b A4:.25b F#4:.7b G4:.25 A4:.25b D5:2.4b@1'); cek(y, C.yay, L, 1.0 * .30, tip='kemence', ay=dict(pr=2, bas=2, vb=.17)); cek(y, C.yay, [(t, d, hz(n) / 2, v, f) for t, d, n, v, f in L], .22, tip='cello')
    for t, d, n, v, _ in L: ekle(y, C.kanun(n, v), t, .5); ekle(y, C.kanun(hz(n) * 2, v * .6), t + .02, .4); ekle(y, cam(hz(n) * 2, ns(1.6), 1.3, 1, tut=(1, .3, .1, .03, 0)), t, .06)
    T = L[-1][0]; ekle(y, C.davul_vur(.9), 0, .8); ekle(y, C.davul_vur(1), T, 1.0); ekle(y, C.koro(('D3', 'A3', 'D4', 'F#4'), 1.7, .9, 'o', .25, 1.2, 3), T - .1, .8); [ekle(y, C.kanun(n, .8 - .06 * k), T + .045 * k, .45) for k, n in enumerate('D3 A3 D4 F#4 A4 D5 F#5 A5'.split())]; return odali(np.tanh(y * 1.1), SALON, .30, .4)
@ses('tas_uyandi_k', 1, -3)
def _(i):  # kurt teması tamamlanır: re la si la fa ... re
    y = np.zeros(ns(5.6)); L = L_('D5:.5 A5:1.25b@.95 B5:.25b A5:.25b F5:.7b G5:.25 A5:.25b D6:2.4b@1'); cek(y, C.kaval, L, .50); cek(y, C.kaval, [(t, d, hz(n) / 2, v, f) for t, d, n, v, f in L], .30, koyu=.6)
    for t, d, n, v, _ in L: ekle(y, C.saz(hz(n) / 2, v, 2.0), t, .55)
    T = L[-1][0]; ekle(y, C.davul_vur(.9), 0, .8); ekle(y, C.davul_vur(1), T, 1.0); [ekle(y, C.bendir('tek', .4 + .08 * k), T - .42 + .07 * k, .6) for k in range(6)]; [ekle(y, C.saz(n, .85, 2.4, dem=False), T + .02 * k, .5) for k, n in enumerate('D3 A3 D4 F4 A4 D5'.split())]; ekle(y, uluma(2.0, 'D5', rs=.72, tr=.16, tf=.9), T + .15, .16); return odali(np.tanh(y * 1.1), SALON, .30, .4)
def dustu_(nota, cal, kaymak): 
    y = np.zeros(ns(3.4)); L = L_(f'D4:.5 A4:1.2b@.9 {'C5' if nota == 'C' else nota + '4'}:.25b@.8 A4:.55b@.6', .8); cek(y, cal, L if kaymak else [(t, d, hz(n) * 2, v, f) for t, d, n, v, f in L], .30 if kaymak else .5, **(dict(tip='kemence', ay=dict(pr=1)) if kaymak else {})); T = 2.15; ekle(y, C.davul_vur(1, .8), T, 1.0); ekle(y, cam(hz('D3'), ns(1.2), 1.1, 1, tut=(1, .8, .5, .2, .1)), T, .22); ekle(y, cam(hz('A3') * .994, ns(1.2), 1.0, 1), T + .01, .12); return odali(y, SALON, .35, .5)
@ses('bolge_dustu', 1, -4)
def _(i): return dustu_('C', C.yay, 1)
@ses('komutan', 1, -3)
def _(i):  # davul yuvarlanır, boynuz iner: biri geliyor
    y = np.zeros(ns(2.7)); t = 0
    for k in range(9): ekle(y, C.davul_vur(.25 + .07 * k, 1.05), t, .8); t += .15 * .90 ** k
    ekle(y, C.davul_vur(1.0, .9), t, 1.1); ekle(y, C.davul_vur(.8, .9), t + .625, .9); ekle(y, boynuz(1.5, ('D3', 'A3'), 1, [(0, 0), (.05, 1), (.3, .7), (.62, 1), (1.5, 0, -1.5)]), t, .42); ekle(y, boynuz(.8, ('C3', 'G3'), 1, [(0, 0), (.3, .5), (.8, 0)]), t - .62, .16)
    cek(y, C.yay, [(t + .02, 1.1, 'D3', 1, 't')], .30, tip='cello', ay=dict(bas=2.6, gur=.25, hv=.3)); return odali(np.tanh(y * 1.15), SALON, .28, .4)
@ses('yer_adi', 1, -7)
def _(i):  # yer adı belirir: uzak davul, iki cam, tek tel
    y = np.zeros(ns(2.4)); ekle(y, ag(C.davul_vur(.9, .9), 1500, 1), 0, .8); ekle(y, C.kanun('D4', .7, 2.6), .0, .7); ekle(y, C.kanun('A4', .5, 2.4), .16, .6); ekle(y, C.saz('D3', .6, 2.6, dem=False), 0, .5); [ekle(y, cam(hz(q), ns(2.6), 2.2, 1, tut=(1, .3, .1, .03, 0)) * np.minimum(1, np.arange(ns(2.6)) / ns(.02)), a, .10) for q, a in (('D5', .0), ('A5', .32), ('G5', .64))]; return odali(y, SALON, .42, .5)
@ses('son_dalga', 1, -1.5, dosya='hikaye')
def _(i):  # son dalga: iki dizinin içinden yükselir, dokuz buçukuncu saniyede bütün vadi
    y = np.zeros(ns(14.5)); T = 9.4; H = 'D3 Eb3 F#3 G3 A3 Bb3 C4 D4 Eb4 F#4 G4 A4'.split(); K2 = 'D4 E4 F4 G4 A4 B4 C5 D5 E5 F5 G5 A5'.split(); q = T / 24
    a1 = [(k * q, q, n, .55 + .035 * k, 'b' if k else '') for k, n in enumerate(H)]; a2 = [((12 + k) * q, q, n, .70 + .025 * k, 'b' if k else '') for k, n in enumerate(K2)]; cek(y, C.yay, a1, .32, tip='cello', ay=dict(bas=2.2, pr=2)); cek(y, C.yay, a2, .34, tip='kemence', ay=dict(bas=2.2, pr=2)); cek(y, C.yay, [(t, d, hz(n) / 2, v, f) for t, d, n, v, f in a2], .28, tip='cello')
    for k, n in enumerate(H + K2): ekle(y, C.kanun(n, .4 + .02 * k), k * q, .30); ekle(y, C.kanun(hz(n) * 2, .35 + .02 * k), k * q + q / 2, .22)
    t = 5.0; k = 0
    while t < T - .05: ekle(y, C.davul_vur(.25 + .65 * ((t - 5) / (T - 5)) ** 1.5, 1.0), t, .8); t += .42 * (1 - (t - 5) / (T - 5) * .72); k += 1
    ekle(y, C.koro(('D3', 'A3'), T, .8, 'u', 4.5, .5, 3) * 1.0, 0, .6); n = ns(T); ekle(y, norm(svf(renkli(n, .4), np.geomspace(300, 5200, n), 1.2) * np.linspace(0, 1, n) ** 3, 1), 0, .22)
    for z, g in ((0, 1.1), (.8333, .7), (1.6667, .8)): ekle(y, C.davul_vur(1, .85), T + z, g)
    ekle(y, C.koro(('D3', 'A3', 'D4', 'A4', 'D5'), 3.2, 1, 'a', .06, 1.6, 3), T, 1.0); ekle(y, boynuz(3.4, ('D3', 'A3', 'D4')), T, .30); cek(y, C.yay, [(T, 3.4, 'D5', 1, '')], .34, tip='kemence', ay=dict(bas=2.2)); cek(y, C.kaval, [(T, 3.2, 'A5', .9, '')], .3); [ekle(y, cam(hz(nt), ns(4.5), 4, 1), T + .01 * k, .10) for k, nt in enumerate('D4 A4 D5 A5 D6 A6'.split())]; m = ns(3); ekle(y, norm(svf(renkli(m, .5), np.geomspace(6000, 400, m), .8) * zarf([(0, 0), (.01, 1), (3, 0, -2.6)], m), 1), T, .30); return odali(np.tanh(y * 1.05), SALON, .32, .6)
