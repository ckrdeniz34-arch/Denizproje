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
    tohum(120 + i); x = (lambda: boga('a4b', g0=.4), lambda: boga('a1', 2.02, 4.0, g0=.6), lambda: boga('aci1', .12, 2.3), lambda: boga('a1', 3.0, 5.15, g0=.3, yt=-2.6, g1=3.5))[i](); return sonla(_kisa(x, (1.35, 1.25, 1.2, 1.3)[i], .16), .002, .15)
ACI = (('aci1', .1, 2.3, _Y(-1.7, -3., 7.8, .28, .58, 28.9, 1.6, 2.7, 3.9, .05), 1.5), ('a1', 2.3, 4.4, _Y(.4, -5.4, 7.5, .15, .56, 29.9, 1.2, 3.6, 2.5, .02), 1.2), ('a1', 1.95, 3.9, _Y(2.6, -5., 9., .15, .55, 33., 1.2, 3.6, 2., .03), .95))
def ejder_aci(i): tohum(140 + i); q = ACI[i]; return sonla(_kisa(yogur(kirp(kay(HAMK[q[0]][0]), q[1], q[2]), q[3]), q[4], .2), .002, .15)
def ejder_olum(i):
    tohum(160); n = ns(6.9); f = lambda x: np.pad(x[:n] / np.std(x), (0, max(0, n - len(x)))); s = f(boga('a1', yt=-3.5, g1=9., g0=2.)); o = f(raf(kay('kukre_olum1'), 700, 8, .5)); y = s * zarf([(0, 0), (.1, 1), (2.2, .9), (3.6, .3), (4.6, 0)], n) + .5 * o * zarf([(0, 0), (.8, .6), (3., 1), (5.4, .7), (6.6, 0)], n)
    h = hirilti(n, egri([(0, 34), (4, 25), (6.9, 13)], n), .22, .5, hava=.6) * zarf([(0, 0), (2.8, .1), (4.2, .8), (5.6, .6), (6.7, 0)], n); b = bant(n, 350, 2600, 1) * zarf([(0, 0), (4.7, 0), (5.3, .5), (6.7, 0)], n); return sonla(yansit(y + .42 * h + .34 * b, ACIK, .14), .01, .5)[:ns(7.6)]
def kukre_uzak(i):
    tohum(170 + i); x = boga(('a1', 'a4')[i], **(dict(b=4.9) if i else {})); x = ag(raf(x / np.std(x), 500, 4, .6), 1500, 2); y = yansit(x, VADI, 1.0, .35); return sonla(ag(yg(y, 90, 2), 2600, 1), .05, 1.6)[:ns(6.2)]
def hirla(i):  # gırtlaktan alçak hırıltı
    tohum(180 + i); n = ns((1.5, 1.5, 1.3, 2.0)[i]); t = np.arange(n) / SR; e = can_(n, (.35, .5, .25, .8)[i], (.3, .35, .22, .5)[i], (.95, .8, .85, 1.0)[i], 1.6)
    if i == 1: x = boga('aci1', .12, 2.3, g0=2.5, g1=3.); x = np.pad(x, (0, max(0, n - len(x))))[:n]; y = ag(x / np.std(x), 1900, 1) + .25 * hirilti(n, 27, .16, .4, hava=.6)
    else: h = hirilti(n, (31, 0, 36, 24)[i] * (1 + .22 * np.sin(np.pi * t / t[-1]) + .10 * yavas(n, 5)), .17, .4, hava=.6); k = (bant_hiz(kay('o/zombie-1'), .58), 0, bant_hiz(kay('o/zombie-4'), .5), bant_hiz(kirp(kay('kukre_olum1'), 3.2, 5.9), 1.1))[i]; k = np.pad(k, (0, max(0, n - len(k))))[:n]; k = raf(k, 700, 5, .5); y = doygun(h + (1.05, 0, 1.1, 1.2)[i] * k / (np.std(k) + 1e-9), 1.6, 3)
    return sonla(raf(yg(y * e, 50), 1500, 2, .6), .04, .3)
_SL = ((.10, .66), (1.27, 1.98), (2.42, 3.10))
def _soluk(k, h, n): a, b = _SL[k]; x = bant_hiz(sonla(yg(kirp(kay('o/breath-3'), a, b), 300, 3), .04, .12), h); x = np.pad(x, (0, max(0, n - len(x))))[:n]; return x / np.std(x)
def _govde_hava(n, f, e): b = R.standard_normal(n); y = svf(b, f, .9) + .5 * svf(b, f * 2.2, 1.3) + .35 * svf(b, 190, 1.2); return y / np.std(y) * e
def nefes_al(i): tohum(200 + i); n = ns(1.25 - .1 * i); t = np.arange(n) / SR; e = can_(n, .62, .42, .30, 1.6); return sonla(_soluk(i * 2, .56, n) * 1.0 + .55 * _govde_hava(n, 360 + 420 * np.clip(t / .9, 0, 1), e), .08, .25)
def nefes_ver(i): tohum(210 + i); n = ns(1.7); t = np.arange(n) / SR; e = can_(n, .30, .2, .80, 1.2); return sonla(_soluk(1 + i, .44, n) + .6 * _govde_hava(n, 640 * np.exp(-t * .8) + 170, e) + .10 * hirilti(n, 21, .2, .5, hava=.8) * e, .05, .45)
def burun(i):  # dudakları titreten kısa soluk
    tohum(220 + i); x = bant_hiz(kirp(kay('burun1'), .30, .82), (.80, .68)[i]); x = raf(raf(yg(x, 90, 2), 1500, 6, .5), 4500, 5, .7); n = len(x); t = np.arange(n) / SR; e = can_(n, .10, .05, .42, 1.3); b = bant(n, 500, 5200, 1); return sonla((x / np.std(x) + 1.3 * b * (.8 + izle(x, .003, .02) / np.std(x) * .3)) * e, .008, .15)
def cene(i):
    tohum(230 + i); x = bant_hiz(kirp(kay('cene1'), .285, .75), (1., .86, 1.12)[i]); n = ns(.55); x = np.concatenate([x, np.zeros(n)])[:n]; k = kipler(np.array([310, 545, 870, 1420, 2350, 3700]) * r_(.92, 1.08), [.09, .07, .05, .035, .025, .02], [.5, .6, .7, .7, .5, .3], n); p = dus(170, 62, .14, n, .02); d = .009 + .012 * R.random(); y = kat((x / np.max(np.abs(x)), 0, 1), (k, .003, .22), (k, .003 + d, .12), (p, .002, .5), boy=n / SR); return sonla(y, .0005, .1)
# ---- kanat ----
_DERI = ('r/cloth1', 'r/cloth2', 'r/cloth3', 'r/cloth4', 'r/dropLeather', 'r/handleSmallLeather')
def deri(k, h, kes=3000): x = bant_hiz(kay(_DERI[k % 6]), h); return ag(x / np.max(np.abs(x)), kes, 1)
def _vuu(ad_, h, T_, n):  # stüdyo kaydı hava savrulması: tepe T_ anına gelsin
    x = bant_hiz(kay(ad_), h); e = ag(np.abs(x), 12, 2); k = int(np.argmax(e)) - ns(T_); x = x[k:] if k > 0 else np.concatenate([np.zeros(-k), x]); x = np.pad(x, (0, max(0, n - len(x))))[:n]; return x / np.max(np.abs(x))
KANAT = ((510, 1., 'hard'), (545, .93, 'medium'), (584, 1.07, 'hard'), (620, .96, 'hard'), (666, .98, 'soft'))  # tohum, boy, kayıt: telefon hoparlöründe de "Whoosh" sayılan, "Explosion" sayılmayanlar
def kanat(i):  # koca deri yelken aşağı iner: basınç, hava, zarın dalgalanması, deri gerilmesi. Tepe 285. milisaniyede
    to, q, tur = KANAT[i]; tohum(to); n = ns(1.25); t = np.arange(n) / SR; T_ = .285
    bs = bg(R.standard_normal(n), 36 * q, 120 * q, 2); bs = bs / np.std(bs) * can_(n, T_ - .01, .125, .26, 1.3); al = dus(88 * q, 43 * q, .5, n, .08) * can_(n, T_ - .01, .09, .28); lf = _vuu('o/wing_flap-1', (1., .9, 1.12, .84, .96)[i], T_, n)
    w = raf(_vuu('w/whoosh-medium-' + tur, .58 * q, T_, n), 1900, -8.3, .7, 'ust'); hv = svf(R.standard_normal(n), egri([(0, 133 * q), (T_, 800 * q), (T_ + .3, 200 * q), (1.2, 120)], n), 2.); hv = hv / np.std(hv) * can_(n, T_, .184, .26, 1.3)
    ph = 2 * np.pi * np.cumsum(np.interp(t, [0, T_, 1], [12, 23, 13]) * (1 + .15 * yavas(n, 6))) / SR; dal = 1 + np.clip((t - T_) / .10, 0, 1) * .19 * np.sin(ph) * np.exp(-np.maximum(0, t - T_) / .35)
    y = .62 * bs + .62 * al + .06 * lf + (1.25 * w + .6 * hv) * dal; y = kat((y, 0, 1), (deri(i, .33 * q), T_ - .13, .25), (deri(i + 2, .42 * q), T_ - .04, .23), (deri(i + 4, .52), T_ + .13, .10), boy=n / SR); return sonla(y, .04, .35)
def kanat_kalk(i): tohum(330 + i); n = ns(.8); w = _vuu(('w/whoosh-medium-soft', 'w/whoosh-slow-soft', 'w/whoosh-medium-medium')[i], (.72, .95, .66)[i], .26, n); w = raf(w, 1800, -6, .7, 'ust'); hv = svf(R.standard_normal(n), 420., .8); hv = hv / np.std(hv) * can_(n, .26, .15, .24, 1.4); return sonla(kat((w, 0, 1), (hv, 0, .20), (deri(i + 1, .5), .12, .30), (deri(i + 3, .6), .30, .22), boy=n / SR), .04, .25)
def kanat_topla(i):  # deri toplanır, kemikler kapanır
    tohum(340 + i); n = ns(1.15); y = np.zeros(n); T_ = np.sort(R.uniform(.02, .62, 9))
    for j, a in enumerate(T_): ekle(y, deri(R.integers(6), r_(.42, .75), 3800), a, r_(.2, .55))
    w = _vuu('w/whoosh-slow-soft', (.9, .78)[i], .34, n); g = bant_hiz(kay('r/creak3'), .42); g = ag(g / np.max(np.abs(g)), 2200, 2); return sonla(kat((y, 0, 1), (raf(w, 1800, -5, .7, 'ust'), 0, 1.25), (g, .2, .22), (dus(110, 55, .2, ns(.4), .06), .68, .4), (deri(4, .45), .70, .4), boy=n / SR), .01, .25)
def _cakil(n, an, h, g): L = [kay(f'i/footstep_concrete_00{k}') for k in range(5)] + [kay('o/dig-1')]; return tane(n, [x / np.max(np.abs(x)) for x in L], an, h, g)
def inis(i):  # on iki ton yere kondu
    tohum(350 + i); n = ns(1.9); t = np.arange(n) / SR; k = kay(f'i/impactPunch_heavy_00{i}'); k = bant_hiz(k / np.max(np.abs(k)), .55); s = kay(f'i/impactSoft_heavy_00{i + 1}'); s = bant_hiz(s / np.max(np.abs(s)), .8); b = renkli(n, 1.4) * son_(n, .7) * np.clip(t / .003, 0, 1); m = 46; an = np.sort(.03 + np.abs(R.normal(0, .34, m))); c = _cakil(n, an, R.uniform(.45, 1.5, m), .5 * np.exp(-an * 2.4) * R.uniform(.2, 1, m)); p2 = dus(84, 36, .30, n, .05)
    y = kat((dus(96, 33, .75, n, .07), 0, .80), (p2, .11, .45), (yg(k, 55, 1), 0, 1.0), (yg(k, 55, 1), .115, .5), (s, .01, 1.1), (b, 0, .30), (dus(330, 130, .16, n, .03), 0, .5), (bant(n, 260, 1900, 1) * son_(n, .5), 0, .40), (c, 0, 1.1), boy=n / SR); return sonla(doygun(dolgun(y, .6), 1.8), .001, .5)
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
def ates_doku(n, guc=1., hisi=1., cit=6, bogaz=.0):  # alev: alçak gürleme, saniyede ~40 kez yırtılan orta uğultu, tıslama, kor çatırtısı (oranları kulak buldu: sınıflandırıcıda "ateş")
    al = renkli(n, 2.0, 105); al = al / np.std(al) * np.clip(1 + .30 * yavas(n, 8) + .15 * yavas(n, 3), .2, 2.5); yr = np.clip(1 + .72 * yavas(n, 42), 0, 4) ** 1.5; o1 = svf(R.standard_normal(n), 1150 * np.clip(1 + .22 * yavas(n, 7), .5, 1.8), .6); o2 = svf(R.standard_normal(n), 400 * np.clip(1 + .25 * yavas(n, 5), .5, 1.8), .7); o2 = np.tanh(o2 / np.std(o2) * np.clip(1 + .45 * yavas(n, 17), .1, 3)); ti = bant(n, 2800, 11000, 1) * (.4 * yr + .6)
    y = .85 * guc * al + .62 * o1 / np.std(o1) * yr + .62 * o2 + .15 * hisi * ti
    if cit: c = catirti(n, cit, (1500, 9000), 1.4, (.0002, .0011), .75); y = y + .34 * (cit / 29) ** .5 * c / (np.std(c) + 1e-9)
    return y + bogaz * hirilti(n, 37, .16, .4, hava=.5) if bogaz else y
def alev(i): tohum(400); x = ates_doku(ns(7.2), 1.15, 1.2, 12, .30); return don(doygun(x, 1.5), 6.4, .6)
def alev_bas(i):
    tohum(410 + i); n = ns(1.25); t = np.arange(n) / SR; x = ates_doku(n, 1.1, 1.2, 5, .3); f = svf(x, egri([(0, 500), (.05, 2600), (.16, 9000), (.5, 6000), (1.2, 2200)], n), .7, 'alcak'); e = np.minimum(1, (t / .045) ** 1.6) * (1 + 1.3 * np.exp(-((t - .10) / .07) ** 2)) * np.where(t > .5, np.exp(-(t - .5) / .27), 1); h = bant(ns(.12), 1800, 8000, 1) * np.linspace(0, 1, ns(.12)) ** 2; p = dus(150, 48, .42, n, .05); k = boga('aci1', .28, 1.2)[:ns(.5)]; return sonla(kat((h, 0, .22), (f * e, .06, 1), (p, .07, 1.7), (sonla(k / np.std(k), .01, .3), .05, .38), boy=n / SR), .003, .3)
def alev_bit(i): tohum(420 + i); n = ns(1.15); t = np.arange(n) / SR; x = ates_doku(n, .9, 1, 16); f = svf(x, egri([(0, 7000), (.25, 2300), (.6, 700), (1.1, 260)], n), .7, 'alcak'); return sonla(f * np.exp(-t / .26) * (1 + .4 * np.exp(-((t - .12) / .06) ** 2)) + .12 * catirti(n, 26 * np.exp(-t / .4)) * np.exp(-t / .5) * 4, .004, .3)
def top_at(i):
    tohum(430 + i); n = ns(1.35); t = np.arange(n) / SR; k = kukre_kisa((0, 3, 1)[i])[:ns(.42)]; x = ates_doku(n, 1, 1.1, 10); f = svf(x, egri([(0, 6500), (.12, 4200), (.45, 1300), (1.3, 420)], n), .7, 'alcak') * np.minimum(1, t / .008) * (np.exp(-t / .085) * 1.7 + .75 * np.exp(-t / .33)); s = R.standard_normal(ns(.03)) * np.exp(-np.arange(ns(.03)) / SR / .004); return sonla(doygun(kat((sonla(k / np.std(k), .002, .22), 0, .5), (f, .035, 1), (dus(210, 50, .40, n, .035), .03, 2.1), (s, .034, .7), boy=n / SR), 1.5), .002, .35)
def top_uc(i): tohum(440); n = ns(4.2); x = ates_doku(n, .75, 1.5, 16); return don(yg(x, 80) * np.clip(1 + .42 * yavas(n, 13), .15, 2.4), 3.6, .5)
SES = {k: dict(f=f, n=n, don=d) for k, f, n, d in (
    ('kukreme', kukreme, 3, 0), ('kukre_kisa', kukre_kisa, 3, 0), ('ejder_aci', ejder_aci, 3, 0), ('ejder_olum', ejder_olum, 1, 0), ('kukre_uzak', kukre_uzak, 1, 0), ('hirla', hirla, 4, 0), ('nefes_al', nefes_al, 2, 0), ('nefes_ver', nefes_ver, 2, 0), ('burun', burun, 2, 0), ('cene', cene, 3, 0),
    ('kanat', kanat, 5, 0), ('kanat_kalk', kanat_kalk, 3, 0), ('kanat_topla', kanat_topla, 2, 0), ('inis', inis, 2, 0), ('pence', pence, 2, 0), ('pul', pul, 2, 0), ('ye', ye, 2, 0), ('firlat', firlat, 2, 0),
    ('alev', alev, 1, 1), ('alev_bas', alev_bas, 2, 0), ('alev_bit', alev_bit, 2, 0), ('top_at', top_at, 3, 0), ('top_uc', top_uc, 1, 1))}
