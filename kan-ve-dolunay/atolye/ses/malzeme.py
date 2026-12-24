"""Ses malzemeleri: savurma, darbe, cam, taş, tahta, metal, kumaş, yaprak, su, gırtlak, uluma, kanat. efekt.py bunları katmanlar."""
from kit import *
import kit as K
r_ = lambda a, b: K.R.uniform(a, b)
# odalar (tek kanal, sabit tohum): AVLU kısa taş avlu, SALON, VADI uzak yankılı
AVLU = oda(.42, .5, on=.010, erken=9, ilk=.006, tiz=.45, bas=.8, cift=False, seed=11)
SALON = oda(1.3, 1.5, on=.018, erken=10, ilk=.02, tiz=.35, bas=.9, cift=False, seed=12)
VADI = oda(2.4, 2.6, on=.030, erken=6, ilk=.12, tiz=.22, bas=.8, cift=False, seed=13)
for _t, _g in ((.31, .30), (.52, .20), (.83, .12)): _i = ns(_t); VADI[_i:_i + ns(.12)] += _g * ag(np.random.default_rng(int(_t * 100)).standard_normal(ns(.12)), 2200, 1) * np.hanning(ns(.12)) * .05
VADI = ag(VADI, 5200, 1)
def odali(x, h, islak, kuyruk, kuru=1.0):  # kuru + oda, kuyruk saniye uzar
    y = np.concatenate([x, np.zeros(ns(kuyruk))]); w = sg.fftconvolve(x, h)[:len(y)]; y[:len(w)] += 0; return y * kuru + np.pad(w, (0, len(y) - len(w))) * islak
def savurma(sn, tp, f1, f2, sert=2.6, q=2.0, hava=.25, pur=.35, puhz=70, genis=(.42, .30), ikinci=.5):
    """Havayı yaran cisim: hız eğrisi tp anında tepe yapar; ses perdesi ve gürlüğü hızla büyür"""
    n = ns(sn); t = np.arange(n) / SR; s = np.where(t < tp, tp * genis[0], (sn - tp) * genis[1]); v = np.exp(-((t - tp) / s) ** 2 / 2)
    fc = f1 + (f2 - f1) * v ** 1.25; g = v ** sert; p = 1 + pur * np.clip(yavas(n, puhz), -2, 2)
    x = svf(beyaz(n), fc, q) + ikinci * svf(beyaz(n), fc * 2.17, q * 1.3) + .35 * svf(beyaz(n), fc * .52, 1.2) + hava * yg(beyaz(n), 4200) * v ** 2 * .5
    return x * g * p * .5
def darbe(f1, f2, t60, n, inis=.02):  # perdesi düşen gövde vuruşu
    t = np.arange(n) / SR; f = f2 + (f1 - f2) * np.exp(-t / inis); return np.sin(2 * np.pi * np.cumsum(f) / SR) * sondur(n, t60) * np.minimum(1, t / .0012)
def patla(n, a, b, t60, yuk=.0008):  # bantlı gürültü patlaması
    t = np.arange(n) / SR; return bg(beyaz(n), a, b, 2) * sondur(n, t60) * np.minimum(1, t / yuk)
def cam(f, n, t60=.6, g=1.0, oran=(1, 2.32, 4.25, 6.63, 9.38), cift=.0035, tut=(1, .62, .42, .28, .18), sus=(1, .62, .38, .22, .13)):  # cam kipleri, her biri ikiz: hafif vurur
    y = np.zeros(n)
    for o, a, s in zip(oran, tut, sus):
        if f * o < 15000: y += kip([f * o * (1 - cift * r_(.4, 1)), f * o * (1 + cift * r_(.4, 1))], t60 * s, [a * .6, a * .4], n)
    return y * g
def tik(n, f=5000, t60=.004): return yg(beyaz(n), f) * sondur(n, t60)
def tane(sn, yog, bas, f, t60, gen=(.05, 1), tur='kip', ag_=None, us=2.5):
    """Tanecikler: yog(t) saniyede kaç tane. f, t60 aralık. tur: kip (çınlayan), kuru (gürültü tıkırtısı)"""
    n = ns(sn); y = np.zeros(n); t = 0.0; R = K.R
    while t < sn - bas:
        y0 = max(1e-3, yog(t)); t += R.exponential(1 / y0); 
        if t >= sn - bas: break
        ff = np.exp(R.uniform(np.log(f[0]), np.log(f[1]))); T = np.exp(R.uniform(np.log(t60[0]), np.log(t60[1]))); g = gen[0] + (gen[1] - gen[0]) * R.random() ** us; m = min(ns(T * 1.3) + 40, n - ns(t + bas))
        if m < 8: continue
        if tur == 'kip': x = kip([ff, ff * R.uniform(1.4, 1.9), ff * R.uniform(2.3, 3.1)], [T, T * .6, T * .4], [1, .5, .3], m) * np.minimum(1, np.arange(m) / 14)
        else: x = svf(beyaz(m), ff, 1.6) * sondur(m, T) * 1.4
        ekle(y, x, t + bas, g)
    return y
def yaprak(sn, yog, f=(1800, 7500), t60=(.006, .03), us=2.2): return tane(sn, yog, 0, f, t60, (.08, 1), 'kuru', us=us)
def kumas(sn, hz1=22, hz2=9, zar=None, f=(380, 1900), diken=.0, tok=.5, us=2.0, duz=1.0):
    """Kumaş: dalgalanan eteğin hışırtısı. Çırpma hızı hz1'den hz2'ye iner; her çırpışta süzgeç açılır, altta hava itilir"""
    n = ns(sn); t = np.arange(n) / SR; h = np.geomspace(hz1, hz2, n) * (1 + .22 * duz * yavas(n, 7)); p = np.cumsum(h) / SR; c = np.sin(np.pi * (p % 1)) ** 2; c = c ** us; g = 1 + .45 * duz * np.repeat(K.R.standard_normal(int(p[-1]) + 2), 1)[p.astype(int)]; c = c * np.clip(g, .25, 1.9)
    z = zarf(zar or [(0, 1), (sn, 0, -2)], n); x = svf(renkli(n, .5), f[0] + (f[1] - f[0]) * c, 1.0) * (.16 + c) + .30 * bg(beyaz(n), 1800, 6500, 1) * (.08 + c ** 2) * (1 + diken)
    a = bg(renkli(n, 1.0), 120, 420, 1) * c * tok * 1.6; return (x + a) * z
def bicim(x, F):  # koşut biçimlendirici süzgeçler: [(f ya da dizi, q, g)]
    y = np.zeros(len(x)); 
    for f, q, g in F: y += g * svf(x, f, q)
    return y
def hirla(sn, f0, F, zar, alt=.5, jit=.05, shim=.35, nef=.6, ac=.5, dolu=2.2, hisir=0):
    """Boğaz: ses teli darbeleri + darbeyle titreyen nefes, ağız biçimi F. f0, F içindeki frekanslar eğri olabilir"""
    n = ns(sn); f0 = np.broadcast_to(f0, (n,)) * (1 + .025 * yavas(n, 9)); s = girtlak(f0, ac, jit, shim, alt); s2 = girtlak(f0 * 1.503, ac * .8, jit * 1.6, shim, alt * .6); e = izle(s, .0006, .004); e /= e.max() + 1e-9
    nz = renkli(n, .6) * (.25 + .9 * e) * nef; x = (s * .9 + s2 * .35 + nz * .5) * zar; x = np.tanh(x * dolu); y = bicim(x, F) + (hisir * svf(beyaz(n) * zar * (.3 + e), F[1][0], 1.0) if hisir else 0); return np.tanh(y * 1.6)
def ulu(sn, f, zar, nef=.05, tit=(5.2, 10), ac=None, us=1.35, k1=620, k2=1250, bog=0.0):
    """Uluma: f = [(t, Hz)] eğrisi. Az harmonik, dar ağız, hafif titrek, ucu kırılır"""
    n = ns(sn); t = np.arange(n) / SR; fp = np.exp(np.interp(t, [a[0] for a in f], np.log([hz(a[1]) for a in f]))); w = ns(.045) | 1; fp = np.exp(sg.fftconvolve(np.pad(np.log(fp), (w // 2, w // 2), 'edge'), np.hanning(w) / np.hanning(w).sum(), 'valid'))
    fp = fp * 2 ** ((tit[1] * np.sin(2 * np.pi * tit[0] * t + r_(0, 6)) * np.clip(t / sn * 1.4 - .3, 0, 1) + 9 * yavas(n, 3) + 5 * yavas(n, 22)) / 1200); KH = 14; Fm = 220; ti = np.linspace(0, n - 1, Fm).astype(int); fk = fp[ti]; G = np.zeros((KH, Fm)); a = np.ones(Fm) if ac is None else np.interp(ti / SR, [q[0] for q in ac], [q[1] for q in ac])
    for k in range(1, KH + 1): h = k * fk; e = 1 / (1 + ((h - k1 * a) / 330) ** 2) + .38 / (1 + ((h - k2 * a) / 380) ** 2) + .10 / (1 + ((h - 2700) / 600) ** 2) + .05; G[k - 1] = k ** -us * e * (1 + .16 * np.interp(np.linspace(0, 1, Fm), np.linspace(0, 1, 12), K.R.standard_normal(12)))
    y = topla(fp, G); y /= np.max(np.abs(y)) + 1e-9; nz = svf(beyaz(n), fp, 9) * 1.0 + .6 * svf(beyaz(n), fp * 2, 9) + .25 * bg(beyaz(n), 900, 3800, 1); nz /= np.std(nz) * 4; e = zarf(zar, n)
    if bog: y = np.tanh(y * (1 + bog * (1 + yavas(n, 38)))) 
    return (y + nz * nef * 4 * (.5 + .5 * e)) * e
def kanat_cirp(m=None, f=(420, 1300), sn=.075, g=1):  # tek deri kanat çırpışı
    n = ns(sn); t = np.arange(n) / SR; e = np.sin(np.pi * np.minimum(1, t / sn) ** .55) ** 2; c = r_(*f); return g * e * (svf(beyaz(n), c * (1 + .8 * e), 1.1) + .45 * bg(beyaz(n), 160, 420) + .22 * yg(beyaz(n), 3500))
def metal(f, n, t60, g=1, K_=9, seed=None): # çan olmayan metal: düzensiz oranlar
    r = np.random.default_rng(seed) if seed is not None else K.R; o = np.sort(np.concatenate([[1], r.uniform(1.3, 9, K_ - 1)])); return g * kip(f * o, t60 * o ** -.55 * r.uniform(.6, 1.3, K_), r.uniform(.4, 1, K_) * o ** -.35, n)
def tahta(f, n, g=1, t60=.05): o = np.array([1, 1.71, 2.64, 3.9, 5.2]); return g * (kip(f * o * K.R.uniform(.95, 1.05, 5), t60 * np.array([1, .7, .5, .35, .25]), [1, .7, .55, .4, .25], n) + .5 * patla(n, f, min(f * 6, 9000), .012))
def kabarcik(n, f, t60, g=1): t = np.arange(n) / SR; return g * np.sin(2 * np.pi * np.cumsum(f * (1 + .9 * t / t60 * .35)) / SR) * sondur(n, t60) * np.minimum(1, t / .0015)
