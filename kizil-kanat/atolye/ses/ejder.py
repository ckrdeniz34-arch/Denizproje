"""Ejderhanın sesleri. Ses teli kayıtları: ElevenLabs çekimleri (HAM klasörü, atolye/ses/LISTE.md); gerisi sentez ve CC0 kayıtlar.
SES[ad] = dict(f=işlev(i) -> ses, n=çeşit, don=döngü mü)"""
from sentez import *
@njit(cache=True)
def _darbe(n, f0, jit, shim, sr, tohum):  # ses teli darbeleri: düzensiz aralık, düzensiz güç
    np.random.seed(tohum); y = np.zeros(n); t = 0.; a = 0.
    while t < n - 2:
        i = int(t); u = t - i; g = 1 + shim * np.random.standard_normal(); y[i] += g * (1 - u); y[i + 1] += g * u; a = .7 * a + .3 * np.random.standard_normal(); t += sr / f0[i] * (1 + jit * a + jit * .6 * np.random.standard_normal())
    return y
def hirilti(n, f0=28, jit=.16, shim=.4, form=((130, 7, 1.), (260, 8, .9), (520, 9, .7), (980, 10, .45), (1900, 9, .28), (3300, 8, .12)), hava=.35):  # timsah hırıltısı: tek tek duyulan darbeler boğaz boşluklarını çınlatır
    f = np.broadcast_to(np.asarray(f0, float), (n,)).copy(); p = _darbe(n, f, jit, shim, float(SR), int(R.integers(1 << 30))); e = izle(sg.fftconvolve(p, np.exp(-np.arange(ns(.02)) / SR / .006))[:n], .0003, .012); s = p * 6 + hava * R.standard_normal(n) * e * 1.2
    y = sum(g * svf(s, c * (1 + .05 * yavas(n, 2.5)), q) for c, q, g in form); return y / (np.std(y) + 1e-9)
def yogur(x, p):  # kükremeyi büyüt: perdeyi indir, başta yükselip sonda düşür, saniyede ~29 kez pürüzlendir (ayarları kulak buldu: ses sınıflandırıcıda "kükreme" en yüksek)
    y = ton(x, p['yt']) if abs(p['yt']) > .1 else x.copy(); T = len(y) / SR; y = bant_hiz(y, [(0, 2 ** (-p['g0'] / 12)), (.18 * T, 2 ** (p['g0'] * .5 / 12)), (.45 * T, 1), (T, 2 ** (-p['g1'] / 12)), (T * 1.6, 2 ** (-p['g1'] * 1.3 / 12))]); n = len(y); y = y / np.std(y)
    if p['okt'] > .03: d = ton(y, -12)[:n]; d = np.pad(d, (0, n - len(d))); y = y + p['okt'] * ag(d / np.std(d), 600, 2)
    ph = 2 * np.pi * np.cumsum(p['amf'] * (1 + .25 * yavas(n, 5))) / SR; y = y * (1 + p['am'] * np.sin(ph) * (.6 + .4 * yavas(n, 3))); y = doygun(y, p['doy'], 4) if p['doy'] > .3 else y; y = raf(raf(y, 2300, p['tiz'], .6), 350, p['govde'], .7); y = y / np.std(y)
    if p['nefes'] > .015: e = izle(y, .012, .06); h = bant(n, 1200, 7000, 1) * e * (1 + .5 * yavas(n, 22)); y = y + p['nefes'] * h / np.std(h)
    return yg(y, 45, 2)
_Y = lambda *v: dict(zip(('yt', 'g0', 'g1', 'okt', 'am', 'amf', 'doy', 'tiz', 'govde', 'nefes'), v))
HAMK = dict(a1=('kukre_a1', 1.75, 5.2, _Y(0, 3.6, .9, .18, .55, 28.7, .56, 5., 4.3, 0)), a2=('kukre_a2', 2.02, 6.6, _Y(-4.8, .6, 3.3, .67, .55, 32., .53, 3.5, 3.7, .02)), a3=('kukre_a3', .62, 4.0, _Y(-6.4, 1., 4.4, .48, 0, 29., 1.73, 0, 5., .04)), a4=('kukre_a4', .95, 6.65, _Y(-1.4, 4., .5, .11, .47, 28.7, 1.06, 6.9, 2.7, .05)), a4b=('kukre_a4', 5.12, 6.7, _Y(-2.2, 1.5, 4.1, .66, .37, 29.6, 1.39, .85, .84, .02)), aci1=('kukre_aci1', .05, 2.35, _Y(-7., 1.4, 4.8, .37, .24, 21.1, 2.26, 2.85, 4.25, 0)))
def boga(k, a=None, b=None, **ek): q = HAMK[k]; return yogur(kirp(kay(q[0]), q[1] if a is None else a, q[2] if b is None else b), dict(q[3], **ek))
A = lambda k, a, b: kirp(kay(f'kukre_a{k}'), a, b)
def kukreme(i):  # uzun, gururlu
    tohum(100 + i); x = boga(('a1', 'a4', 'a2')[i]); return sonla(yansit(x, ACIK, .09), .012, .45)
def _kisa(x, uz, son): n = min(len(x), ns(uz)); x = x[:n] / np.std(x[:n]); t = np.arange(n) / SR; e = np.minimum(1, (t / .022) ** .7) * np.where(t > uz - son * 3, np.exp(-(t - uz + son * 3) / son), 1); return vurgu(x * e, .35) + .5 * dus(125, 60, .2, n, .04)
def kukre_kisa(i):
    tohum(120 + i); x = (lambda: boga('a4b', g0=.4), lambda: boga('a1', 2.02, 4.0, g0=.6), lambda: boga('aci1', .28, 2.2, yt=-4), lambda: boga('a2', 2.25, 4.1, g0=.5, yt=-3))[i](); return sonla(_kisa(x, (1.35, 1.25, 1.2, 1.3)[i], .16), .002, .15)
ACI = (('aci1', .1, 2.3, _Y(2.5, -4., 7., .2, .5, 41., 1.6, 5., 1., .08), 1.5), ('a2', 2.3, 4.6, _Y(5., -5., 9., .25, .5, 38., 1.2, 4., 1., .08), 1.35), ('a1', 2.3, 4.4, _Y(6., -5., 10., .2, .55, 44., 1.4, 4., 1., .1), 1.05))
def ejder_aci(i): tohum(140 + i); q = ACI[i]; return sonla(_kisa(yogur(kirp(kay(HAMK[q[0]][0]), q[1], q[2]), q[3]), q[4], .2), .002, .15)
def ejder_olum(i):
    tohum(160); n = ns(6.9); f = lambda x: np.pad(x[:n] / np.std(x), (0, max(0, n - len(x)))); s = f(boga('a1', yt=-3.5, g1=9., g0=2.)); o = f(raf(kay('kukre_olum1'), 700, 8, .5)); y = s * zarf([(0, 0), (.1, 1), (2.2, .9), (3.6, .3), (4.6, 0)], n) + .5 * o * zarf([(0, 0), (.8, .6), (3., 1), (5.4, .7), (6.6, 0)], n)
    h = hirilti(n, egri([(0, 34), (4, 25), (6.9, 13)], n), .22, .5, hava=.6) * zarf([(0, 0), (2.8, .1), (4.2, .8), (5.6, .6), (6.7, 0)], n); b = bant(n, 350, 2600, 1) * zarf([(0, 0), (4.7, 0), (5.3, .5), (6.7, 0)], n); return sonla(yansit(y + .42 * h + .34 * b, ACIK, .14), .01, .5)[:ns(7.6)]
def kukre_uzak(i):
    tohum(170 + i); x = boga(('a1', 'a4')[i], **(dict(b=4.9) if i else {})); x = ag(raf(x / np.std(x), 500, 4, .6), 1500, 2); y = yansit(x, VADI, 1.0, .35); return sonla(ag(yg(y, 90, 2), 2600, 1), .05, 1.6)[:ns(6.2)]
def hirla(i):
    tohum(180 + i); n = ns((1.5, 1.8, 1.3, 2.0)[i]); t = np.arange(n) / SR; e = can_(n, (.35, .6, .25, .8)[i], .3, (.95, 1., .85, 1.1)[i], 1.6); f = (31, 26, 36, 23)[i]; h = hirilti(n, f * (1 + .18 * np.sin(np.pi * t / t[-1])), .13, .35, hava=.5)
    k = (bant_hiz(kay('o/zombie-1'), .58), A(1, .25, 2.05), bant_hiz(kay('o/zombie-4'), .5), bant_hiz(kirp(kay('kukre_olum1'), 3.2, 5.9), 1.1))[i]; k = np.concatenate([k, np.zeros(max(0, n - len(k)))])[:n]; k = raf(k, 700, 5, .5); k = k / (np.std(k) + 1e-9); y = doygun(h + .75 * k, 1.8, 4) * e; return sonla(raf(yg(y, 50), 1500, 3, .6), .03, .25)
def _soluk(n, f, e, fl):  # geniş burunlardan geçen hava
    b = R.standard_normal(n); y = svf(b, f, 1.1) + .6 * svf(b, f * 2.3, 1.6) + .22 * svf(b, f * 5.1, 1.2) + .5 * svf(b, 170, 1.5); return y * e * (1 + fl * yavas(n, 19))
def nefes_al(i):
    tohum(200 + i); n = ns(1.25 - .1 * i); t = np.arange(n) / SR; e = can_(n, .72, .5, .28, 1.5); y = _soluk(n, 380 + 520 * np.clip(t / .9, 0, 1) ** 1.5, e, .18); k = bant_hiz(yg(kirp(kay('o/breath-3'), .12, .62), 280, 3), .55); return sonla(kat((y / np.std(y), 0, 1), (sonla(k / np.std(k), .08, .2), .15, .5), boy=n / SR), .08, .2)
def nefes_ver(i):
    tohum(210 + i); n = ns(1.7); t = np.arange(n) / SR; e = can_(n, .28, .2, .95, 1.2); y = _soluk(n, 720 * np.exp(-t * .75) + 160, e, .35); h = hirilti(n, 21, .2, .5, hava=.8) * e; k = bant_hiz(yg(kirp(kay('o/breath-3'), 1.3 if i else .1, 1.95 if i else .75), 280, 3), .42); return sonla(kat((y / np.std(y), 0, 1), (h, 0, .30), (sonla(k / np.std(k), .05, .3), .05, .6), boy=n / SR), .05, .4)
def burun(i):
    tohum(220 + i); x = kirp(kay('burun1'), .29, .92); x = bant_hiz(x, (1.0, .84)[i]); x = raf(raf(yg(x, 70, 2), 1800, 7, .5), 6000, 4, .7); n = len(x); t = np.arange(n) / SR; b = bant(n, 700, 6000, 1) * izle(x, .004, .03); return sonla(x / np.std(x) + .5 * b / np.std(b), .012, .12)
def cene(i):
    tohum(230 + i); x = bant_hiz(kirp(kay('cene1'), .285, .75), (1., .86, 1.12)[i]); n = ns(.55); x = np.concatenate([x, np.zeros(n)])[:n]; k = kipler(np.array([310, 545, 870, 1420, 2350, 3700]) * r_(.92, 1.08), [.09, .07, .05, .035, .025, .02], [.5, .6, .7, .7, .5, .3], n); p = dus(170, 62, .14, n, .02); d = .009 + .012 * R.random(); y = kat((x / np.max(np.abs(x)), 0, 1), (k, .003, .22), (k, .003 + d, .12), (p, .002, .5), boy=n / SR); return sonla(y, .0005, .1)
# ---- kanat ----
_DERI = ('r/cloth1', 'r/cloth2', 'r/cloth3', 'r/cloth4', 'r/dropLeather', 'r/handleSmallLeather')
def deri(k, h): x = bant_hiz(kay(_DERI[k % 6]), h); return ag(x / np.max(np.abs(x)), 5200, 1)
def kanat(i):  # koca deri yelken aşağı iner: basınç, hava, zarın dalgalanması, deri gerilmesi
    tohum(300 + i * 3); n = ns(1.15); t = np.arange(n) / SR; T_ = .17 + .02 * (i % 3); q = (1., .92, 1.08, .86, 1.0)[i]; e = can_(n, T_, .085, .30, 1.15)
    bs = bg(R.standard_normal(n), 38 * q, 135 * q, 2); bs = bs / np.std(bs) * can_(n, T_ - .02, .07, .20, 1.2) * .9 + .8 * dus(105 * q, 46 * q, .38, n, .06) * can_(n, T_ - .03, .05, .24)
    fc = egri([(0, 210 * q), (T_, 760 * q), (T_ + .22, 380 * q), (1.1, 190 * q)], n); b = R.standard_normal(n); hv = svf(b, fc, .75) + .35 * svf(b, fc * 2.4, .9); hv = hv / np.std(hv) * e
    tz = bant(n, 1300, 6500, 1) * can_(n, T_ - .01, .055, .17); ph = 2 * np.pi * np.cumsum(np.interp(t, [0, T_, 1], [15, 27, 15]) * (1 + .12 * yavas(n, 6))) / SR; dal = 1 + np.clip((t - T_ + .04) / .12, 0, 1) * .75 * np.sin(ph) * np.exp(-np.maximum(0, t - T_) / .4)
    y = .75 * bs + (.85 * hv + .26 * tz) * dal; y = kat((y, 0, 1), (deri(i, .36 * q), T_ - .10, .95), (deri(i + 2, .5 * q), T_ - .03, .75), (deri(i + 4, .62), T_ + .10, .35), boy=n / SR); return sonla(doygun(y, 1.5), .02, .3)
def kanat_kalk(i):
    tohum(330 + i); n = ns(.75); e = can_(n, .24, .16, .28, 1.4); b = R.standard_normal(n); y = svf(b, egri([(0, 420), (.24, 620 + 60 * i), (.7, 300)], n), .9) * e * (1 + .4 * np.sin(2 * np.pi * (19 + i) * np.arange(n) / SR)); return sonla(kat((y / np.std(y), 0, 1), (deri(i + 1, .55) * .8, .08, 1.0), (deri(i + 3, .7), .26, .6), boy=n / SR), .03, .2)
def kanat_topla(i):
    tohum(340 + i); n = ns(1.15); y = np.zeros(n); T_ = np.sort(R.uniform(.02, .75, 11))
    for j, a in enumerate(T_): ekle(y, deri(R.integers(6), r_(.4, .85)), a, r_(.35, .9))
    b = bant(n, 250, 2400, 1) * can_(n, .35, .25, .4) * .3; g = bant_hiz(kay('r/creak3'), .42); g = ag(g / np.max(np.abs(g)), 2500, 2); return sonla(kat((y, 0, 1), (b, 0, 1), (g, .2, .3), (dus(120, 60, .2, ns(.4), .03), .78, .7), (deri(4, .45), .78, 1.), boy=n / SR), .01, .25)
def _cakil(n, an, h, g): L = [kay(f'i/footstep_concrete_00{k}') for k in range(5)] + [kay('o/dig-1')]; return tane(n, [x / np.max(np.abs(x)) for x in L], an, h, g)
def inis(i):  # on iki ton yere kondu
    tohum(350 + i); n = ns(1.9); t = np.arange(n) / SR; k = kay(f'i/impactPunch_heavy_00{i}'); k = bant_hiz(k / np.max(np.abs(k)), .55); s = kay(f'i/impactSoft_heavy_00{i + 1}'); s = bant_hiz(s / np.max(np.abs(s)), .8); b = renkli(n, 1.4) * son_(n, .7) * np.clip(t / .003, 0, 1); m = 46; an = np.sort(.03 + np.abs(R.normal(0, .34, m))); c = _cakil(n, an, R.uniform(.45, 1.5, m), .5 * np.exp(-an * 2.4) * R.uniform(.2, 1, m)); p2 = dus(84, 36, .30, n, .05)
    y = kat((dus(96, 33, .75, n, .07), 0, 1.5), (p2, .11, .8), (k, 0, 1.0), (k, .115, .5), (s, .01, .9), (b, 0, .42), (bant(n, 300, 2600, 1) * son_(n, .35), 0, .22), (c, 0, .8), boy=n / SR); return sonla(doygun(dolgun(y, .6), 1.8), .001, .5)
def pence(i):
    tohum(360 + i); n = ns(.8); y = np.zeros(n); w = kanat(i)[ns(.05):ns(.4)]; ekle(y, w / np.max(np.abs(w)), 0, .35)
    for j in range(4): c = cene(j % 3); ekle(y, bant_hiz(c / np.max(np.abs(c)), 1.5 + .15 * j), .10 + .017 * j + r_(0, .006), .5)
    k = kay(f'i/impactPlank_medium_00{i}'); ekle(y, bant_hiz(k / np.max(np.abs(k)), .72), .11, .9); d = kay('o/dig-1'); ekle(y, bant_hiz(d / np.max(np.abs(d)), .75), .12, .7); ic = kay(f'o/ice-{i + 1}'); ekle(y, sonla(bant_hiz(ic / np.max(np.abs(ic)), .7)[:ns(.4)], .002, .2), .12, .55); ekle(y, dus(140, 60, .16, n, .03), .11, .8); return sonla(doygun(y, 1.4), .004, .2)
def pul(i):
    tohum(370 + i); n = ns(.95); y = np.zeros(n); an = anlar(n, 85 * can_(n, .3, .2, .4))
    for a in an: m = ns(.03); ekle(y, kipler(np.array([1, 1.7, 2.63]) * np.exp(r_(np.log(900), np.log(3100))), [.018, .013, .01], [1, .6, .4], m) + .3 * R.standard_normal(m) * np.exp(-np.arange(m) / 60), a, r_(.2, 1))
    return sonla(ag(y, 7000, 1), .01, .2)
def ye(i):
    tohum(380 + i); n = ns(1.3); y = np.zeros(n); c = cene(i); ekle(y, c / np.max(np.abs(c)), .02, .8)
    for j, a in enumerate((.06, .30, .52)): e = kay(f'o/eat-{1 + (j + i * 2) % 5}'); e = bant_hiz(e / np.max(np.abs(e)), .55); ekle(y, sonla(e[:ns(.35)], .003, .15), a, .6); ic = kay(f'o/ice-{1 + (j + i) % 4}'); ekle(y, sonla(bant_hiz(ic / np.max(np.abs(ic)), .6)[:ns(.25)], .003, .12), a + .01, .35)
    h = hirilti(ns(.6), 27) * can_(ns(.6), .2, .12, .3); ekle(y, h, .72, .16); return sonla(y, .002, .25)
def firlat(i):
    tohum(390 + i); k = kukre_kisa(1 + i)[:ns(.5)]; n = ns(.95); w = kanat(3 + i)[:ns(.9)]; b = bant(n, 400, 3800, 1) * can_(n, .24, .10, .22); return sonla(kat((sonla(k / np.max(np.abs(k)), .003, .25), 0, .55), (w / np.max(np.abs(w)), .06, .8), (b, 0, .13), boy=n / SR), .003, .25)
# ---- ateş ----
def ates_doku(n, guc=1., hisi=1., cit=6, bogaz=.0):  # alev püskürmesinin gövdesi: gürleme + orta uğultu + tıslama, hepsi aynı çalkantıyla
    a1 = np.clip(1 + .55 * yavas(n, 7) + .3 * yavas(n, 15), .1, 3); a2 = np.clip(1 + .42 * yavas(n, 13) + .35 * yavas(n, 27), .1, 3); g = R.standard_normal(n); al = bg(g, 45, 210, 2); al = al / np.std(al) * a1; oc = svf(g, 430 * (1 + .22 * yavas(n, 5)), .7) + .7 * svf(g, 950 * (1 + .25 * yavas(n, 8)), .8); oc = np.tanh(oc / np.std(oc) * a2 * .9) * 1.2; ti = bant(n, 2200, 9500, 1) * (.45 * a2 + .55 * np.clip(1 + .5 * yavas(n, 38), .1, 3))
    y = guc * .95 * al + .95 * oc + .27 * hisi * ti; y = y + .55 * catirti(n, cit, (900, 6000)); return y + bogaz * hirilti(n, 41, .1, .3) if bogaz else y
def alev(i): tohum(400); x = ates_doku(ns(7.2), 1, 1, 7, .28); return don(doygun(x, 1.7), 6.4, .6)
def alev_bas(i):
    tohum(410 + i); n = ns(1.25); t = np.arange(n) / SR; x = ates_doku(n, 1.1, 1.2, 5, .3); f = svf(x, egri([(0, 500), (.05, 2600), (.16, 9000), (.5, 6000), (1.2, 2200)], n), .7, 'alcak'); e = np.minimum(1, (t / .045) ** 1.6) * (1 + 1.3 * np.exp(-((t - .10) / .07) ** 2)) * np.where(t > .5, np.exp(-(t - .5) / .27), 1); h = bant(ns(.12), 1800, 8000, 1) * np.linspace(0, 1, ns(.12)) ** 2; p = dus(150, 48, .42, n, .05); k = boga('aci1', .28, 1.2)[:ns(.5)]; return sonla(kat((h, 0, .22), (f * e, .06, 1), (p, .07, 1.7), (sonla(k / np.std(k), .01, .3), .05, .38), boy=n / SR), .003, .3)
def alev_bit(i): tohum(420 + i); n = ns(1.15); t = np.arange(n) / SR; x = ates_doku(n, .9, 1, 16); f = svf(x, egri([(0, 7000), (.25, 2300), (.6, 700), (1.1, 260)], n), .7, 'alcak'); return sonla(f * np.exp(-t / .26) * (1 + .4 * np.exp(-((t - .12) / .06) ** 2)) + .12 * catirti(n, 26 * np.exp(-t / .4)) * np.exp(-t / .5) * 4, .004, .3)
def top_at(i):
    tohum(430 + i); n = ns(1.35); t = np.arange(n) / SR; k = kukre_kisa((0, 3, 1)[i])[:ns(.42)]; x = ates_doku(n, 1, 1.1, 10); f = svf(x, egri([(0, 6500), (.12, 4200), (.45, 1300), (1.3, 420)], n), .7, 'alcak') * np.minimum(1, t / .008) * (np.exp(-t / .085) * 1.7 + .75 * np.exp(-t / .33)); s = R.standard_normal(ns(.03)) * np.exp(-np.arange(ns(.03)) / SR / .004); return sonla(doygun(kat((sonla(k / np.std(k), .002, .22), 0, .5), (f, .035, 1), (dus(210, 50, .40, n, .035), .03, 2.1), (s, .034, .7), boy=n / SR), 1.5), .002, .35)
def top_uc(i): tohum(440); n = ns(4.2); x = ates_doku(n, .7, 1.4, 10); ph = 2 * np.pi * np.cumsum(17 * (1 + .25 * yavas(n, 4))) / SR; return don(yg(x, 90) * (1 + .5 * np.sin(ph)), 3.6, .5)
SES = {k: dict(f=f, n=n, don=d) for k, f, n, d in (
    ('kukreme', kukreme, 3, 0), ('kukre_kisa', kukre_kisa, 4, 0), ('ejder_aci', ejder_aci, 3, 0), ('ejder_olum', ejder_olum, 1, 0), ('kukre_uzak', kukre_uzak, 2, 0), ('hirla', hirla, 4, 0), ('nefes_al', nefes_al, 2, 0), ('nefes_ver', nefes_ver, 2, 0), ('burun', burun, 2, 0), ('cene', cene, 3, 0),
    ('kanat', kanat, 5, 0), ('kanat_kalk', kanat_kalk, 3, 0), ('kanat_topla', kanat_topla, 2, 0), ('inis', inis, 2, 0), ('pence', pence, 2, 0), ('pul', pul, 2, 0), ('ye', ye, 2, 0), ('firlat', firlat, 2, 0),
    ('alev', alev, 1, 1), ('alev_bas', alev_bas, 2, 0), ('alev_bit', alev_bit, 2, 0), ('top_at', top_at, 3, 0), ('top_uc', top_uc, 1, 1))}
