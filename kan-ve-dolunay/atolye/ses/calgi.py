"""Çalgılar: kanun, bağlama, çello, kemençe, kaval, cam, koro, bendir, darbuka, davul. Hepsi tek kanal 48 kHz"""
from malzeme import *
import kit as K
OLCU_N = 160002; OLCU = OLCU_N / SR; VUR = OLCU / 4  # bir ölçü 48 kHz'te 160002 örnek: 32 kHz'te tam 106668
_onb = {}
def G(ad):
    if ad in _onb: return _onb[ad]
    if ad == 'cello': seg = lambda f: .8 * np.exp(-((np.log2(f / 390)) / .5) ** 2) + 1.0 * np.exp(-((np.log2(f / 975)) / .5) ** 2) + .8 * np.exp(-((np.log2(f / 2025)) / .45) ** 2) + .08; h = govde([(98, 10, .3), (176, 12, .4), (218, 9, .34), (341, 11, .40), (525, 12, .38)], .16, .2, 60, (315, 7500), (14, 30), seg, 22)
    elif ad == 'kemence': seg = lambda f: .8 * np.exp(-((np.log2(f / 520)) / .5) ** 2) + 1.0 * np.exp(-((np.log2(f / 1300)) / .5) ** 2) + .8 * np.exp(-((np.log2(f / 2700)) / .45) ** 2) + .08; h = govde([(290, 9, .30), (455, 10, .34), (700, 12, .36)], .16, .16, 60, (420, 7500), (14, 30), seg, 22)
    elif ad == 'saz': seg = lambda f: .9 * np.exp(-((np.log2(f / 480)) / .8) ** 2) + .7 * np.exp(-((np.log2(f / 1900)) / .7) ** 2) + .15; h = govde([(148, 9, .35), (232, 13, .8), (342, 15, .8), (655, 16, .6)], .50, .16, 46, (380, 7500), (10, 24), seg, 23)
    elif ad == 'kanun': seg = lambda f: .9 * np.exp(-((np.log2(f / 720)) / .8) ** 2) + .8 * np.exp(-((np.log2(f / 2600)) / .7) ** 2) + .15; h = govde([(215, 9, .5), (330, 9, .6), (465, 10, .8), (640, 9, .6)], .55, .14, 46, (520, 9000), (8, 18), seg, 24)
    _onb[ad] = h; return h
# ---- mızraplı ----
def kanun(nota, vel=.7, sn=2.6, sus=None, bas=0):  # üç tel, mızrap telleri sırayla geçer
    f = hz(nota); n = ns(sn); y = np.zeros(n); T = float(np.interp(np.log2(f / 146.8), [0, 1, 2, 3], [3.2, 2.7, 1.9, 1.1]))
    for k, (d, a) in enumerate(((-2.2, .9), (.4, 1), (2.6, .8))): ekle(y, tel(f * 2 ** ((d + r_(-.7, .7)) / 1200), sn, a * vel, T * r_(.9, 1.1), .42 + .25 * vel, .085 + r_(-.01, .01), 3.0 + 5.5 * vel, .10, sus=sus), bas + k * r_(.0016, .0030))
    ekle(y, patla(ns(.03), 1500, 6500, .009) * .16 * vel, bas); y = sg.fftconvolve(y, G('kanun'))[:n]; return sonla(y, .0005, .12) * .33
def saz(nota, vel=.7, sn=2.0, sus=None, dem=True, yon=1, demler=('A3', 'D4'), dg=.42, kay=None):  # ince tel çifti + altında dem telleri
    f = hz(nota); n = ns(sn); y = np.zeros(n); T = float(np.interp(np.log2(f / 146.8), [0, 1, 2, 3], [2.8, 2.3, 1.6, 1.0])); s = lambda fr, v, t, su: ekle(y, tel(fr, sn, v, T * r_(.9, 1.1), .75 + .3 * vel, .12 + r_(-.015, .015), 4.0 + 6.5 * vel, .13, .22, 2, sus=su, kay=kay if fr > f * .9 else None), t)
    d = [(demler[0], dg), (demler[1], dg * .8)] if dem else []; L = [(nt, g) for nt, g in d] + [(f, 1), (f * 2 ** (2.4 / 1200), .85)]; L = L if yon > 0 else L[::-1]
    for k, (nt, g) in enumerate(L): s(hz(nt) * 2 ** (r_(-1, 1) / 1200), g * vel, k * r_(.0035, .0065), sus)
    ekle(y, patla(ns(.03), 1800, 7500, .008) * .20 * vel, 0); y = sg.fftconvolve(y, G('saz'))[:n]; return sonla(y, .0005, .10) * .30
# ---- yaylı ve nefesli: cümleyi tek nefeste çalar ----
def cizgi(seq, sn, kayma=.075, tit=(5.4, 16, .22), kuyruk=.12, hece=.60, seed=None):
    """seq: [(başla, süre, nota, güç, bayrak)] sn. bayrak: 'b' bağlı (kayarak), 'k' kısa çarpma öncesi, 't' titreşimsiz. Döner: f0, güç zarfı, atak izi"""
    n = ns(sn); t = np.arange(n) / SR; r = np.random.default_rng(seed) if seed is not None else K.R; lf = np.zeros(n); e = np.zeros(n); at = np.zeros(n); vb = np.zeros(n); seq = sorted(seq, key=lambda q: q[0]); pr = None
    for i, q in enumerate(seq):
        b, d, nt, g = q[:4]; fl = q[4] if len(q) > 4 else ''; f = np.log(hz(nt)); i0 = ns(b); son = seq[i + 1][0] if i + 1 < len(seq) else sn + 1; bagli = 'b' in fl and pr is not None and b - pr[1] < .06; sb = i + 1 < len(seq) and 'b' in (seq[i + 1][4] if len(seq[i + 1]) > 4 else '') and son - (b + d) < .06
        i1 = min(n, ns(son)); lf[i0:i1] = f
        if i == 0: lf[:i0] = f
        k = kayma * (1.5 if 's' in fl else 1) * r.uniform(.8, 1.2)
        if bagli: a, c = max(0, ns(b - k * .55)), min(n, ns(b + k * .45)); u = np.linspace(0, 1, c - a); lf[a:c] = pr[0] + (f - pr[0]) * (u * u * (3 - 2 * u))
        else: c = min(n, ns(b + .05)); lf[i0:c] = f - np.linspace(22 if 'k' not in fl else 0, 0, c - i0) / 1200 * np.log(2)
        ya, yd = (.05, .05) if 'v' in fl else (hece * min(.16, d * .3) + .02, kuyruk); a = np.arange(max(0, min(n, ns(b + d + yd * 2.2)) - i0)) / SR; z = np.minimum(1, a / ya) ** 1.3 if not bagli else np.minimum(1, .62 + a / .09 * .38); z = z * (1 + .10 * np.sin(np.pi * np.clip(a / d, 0, 1)))
        if not sb: z = z * np.where(a > d - yd * .4, np.exp(-np.maximum(0, a - (d - yd * .4)) / (yd * .55)), 1)
        else: z = z[:max(0, i1 - i0)]
        m = min(len(z), n - i0); yeni = z[:m] * g; e[i0:i0 + m] = np.maximum(e[i0:i0 + m] * (0 if bagli or pr is None or True else 1), yeni)
        m2 = min(n - i0, ns(.09)); at[i0:i0 + m2] += np.exp(-np.arange(m2) / SR / .028) * g * (.35 if bagli else 1)
        if 't' not in fl: j = np.arange(i1 - i0) / SR; vb[i0:i1] = np.clip((j - tit[2]) / .30, 0, 1) * (1 if d > .35 else .25)
        pr = (f, b + d)
    e = np.maximum(0, sg.fftconvolve(np.pad(e, (240, 240), 'edge'), np.hanning(481) / np.hanning(481).sum(), 'valid')[:n]); ph = 2 * np.pi * np.cumsum(tit[0] * (1 + .07 * yavas(n, 1.6))) / SR; s = tit[1] * vb * np.sin(ph) + 2.5 * yavas(n, 7) + 1.2 * yavas(n, 31); return np.exp(lf) * 2 ** (s / 1200), e, at, vb * np.sin(ph)
YAY = {'cello': dict(e0=.85, e1=.55, g=2.2, ga=2.0, tk=1.0, nf=2600, pr=0.0), 'kemence': dict(e0=.80, e1=.55, g=2.0, ga=2.0, tk=1.0, nf=3400, pr=0.0)}
def yayli(seq, sn, tip='cello', dolgun=1.0, tit=(5.4, 16, .22), gurultu=1.0, ay=None, **o):  # testere dalgası + yay hışırtısı -> gövde kipleri
    q = dict(YAY[tip], **(ay or {})); sn = sn + .25; f0, e, at, v = cizgi(seq, sn, tit=(tit[0], tit[1] * q['tk'], tit[2]), **o); n = len(f0); K_ = int(min(56, 11000 / f0.min())); F = max(4, int(sn * 90)); ti = np.linspace(0, n - 1, F).astype(int); ek = e[ti]; r = K.R; A_ = np.zeros((K_, F)); x = np.linspace(0, 1, F); m = max(4, int(sn * 7))
    for k in range(1, K_ + 1): A_[k - 1] = k ** -(q['e0'] + q['e1'] * (1 - np.clip(ek, 0, 1)) / dolgun) * ek * np.clip(1 + (.08 + .010 * min(k, 14)) * np.interp(x, np.linspace(0, 1, m), r.standard_normal(m)), 0, 3) * abs(np.sin(np.pi * k * .118 + .5) * .6 + .5)
    y = topla(f0, A_); ph = np.cumsum(f0) / SR % 1; p = np.exp(-ph * 5) + .22; nz = (svf(beyaz(n), q['nf'], .6) + .6 * svf(beyaz(n), q['nf'] * .4, .8) + .25 * yg(beyaz(n), 5000)) * p; y = y * .5 * (1 + .05 * yavas(n, 55) * np.clip(1.4 - e, 0, 1)) + gurultu * (nz * e * .030 * q['g'] + nz * at * .085 * q['ga']); y = np.concatenate([y, np.zeros(ns(.2))]); h = G('cello' if tip == 'cello' else 'kemence'); y = sg.fftconvolve(y, h)[:len(y)] * (.30 if tip == 'cello' else .24)
    if q['pr']: y = raf(y, 2700, q['pr'], .7)
    return sonla(y, .001, .2)
YF = {'cello': dict(vb=.17, bas=1.8, beta=.12, gur=.12, kay=.45, at=1.4, pr=2, hv=.10, tk=1.0), 'kemence': dict(vb=.17, bas=2.2, beta=.12, gur=.14, kay=.35, at=1.4, pr=4, hv=.14, tk=1.2)}
def yay(seq, sn, tip='cello', tit=(5.4, 16, .22), ay=None, **o):  # fiziksel yaylı tel: sürtünme eğrisi, reçine gürültüsü, gövde
    q = dict(YF[tip], **(ay or {})); sn += .3; f0, e, at, v = cizgi(seq, sn, tit=(tit[0], tit[1] * q['tk'], tit[2]), **o); n = len(f0); hiz = q['vb'] * (e ** .75) * (1 + q['at'] * .25 * at) + 1e-4
    y = yay_ham(f0, hiz, q['bas'] * (1.15 - .30 * e + .25 * at), q['beta'] * (1 + .10 * yavas(n, 1.3)), q['kay'], .95, q['gur'], q['kay'] / (1 - q['kay']) - .1); y = y - ag(y, 25, 1); g = np.clip(e * 1.6, 0, 1); y = y * g
    y = y + q['hv'] * .05 * (svf(beyaz(n), 3000, .6) + .5 * svf(beyaz(n), 1200, .8)) * (e + 1.5 * at); y = np.concatenate([y, np.zeros(ns(.2))]); y = sg.fftconvolve(y, G(tip))[:len(y)]
    if q['pr']: y = raf(y, 2700, q['pr'], .7)
    # her nota eşit duyulsun: gövde kipleri bazı perdeleri 15 dB öne çıkarır, usta çalan bunu yayla düzeltir
    w = yg(raf(y, 1800, 3, .6), 180, 1); r = np.sqrt(izle(w * w, .03, .07) + 1e-9); h = np.concatenate([np.clip(e, 0, 1.2) ** 1.15, np.zeros(len(y) - n)]); g = np.clip((h * .30 + .004) / (r + .004), .2, 5) ** .85; k = ns(.06); g = sg.fftconvolve(np.pad(g, (k // 2, k - k // 2 - 1), 'edge'), np.hanning(k) / np.hanning(k).sum(), 'valid'); return sonla(y * g, .001, .2)
def kaval(seq, sn, nefes=1.0, koyu=0.0, tit=(4.9, 11, .30), **o):  # hava sütunu: ikinci harmonik güçlü, nefes harmoniklerin çevresinde
    sn += .3; f0, e, at, v = cizgi(seq, sn, tit=tit, kayma=.06, hece=.35, kuyruk=.10, **o); n = len(f0); F = max(4, int(sn * 90)); ti = np.linspace(0, n - 1, F).astype(int); ek = e[ti]; ref = f0[ti]; e = e * (1 + .10 * v); A_ = np.zeros((9, F)); x = np.linspace(0, 1, F)
    for k, g in enumerate((1, .62 + .5 * koyu, .30 + .5 * koyu, .16 + .35 * koyu, .085, .05, .03, .018, .01), 1): m = max(4, int(sn * 6)); A_[k - 1] = g * ek ** (1 + .28 * (k - 1)) * (1 + .13 * np.interp(x, np.linspace(0, 1, m), K.R.standard_normal(m))) / (1 + (k * ref / 4200) ** 2)
    y = topla(f0, A_) * (1 + .10 * v); b = beyaz(n); nz = svf(b, f0, 11) * .8 + svf(b, f0 * 2, 13) * .7 + svf(b, f0 * 3, 13) * .35 + .22 * bg(b, 1800, 7000, 1) + .10 * bg(b, 500, 1500, 1); at2 = np.concatenate([np.zeros(ns(.004)), at])[:n]; y = y * .42 + nefes * nz * (e ** .8 * .080 + at2 * .16); y += .35 * at2 * topla(f0 * 2.01, np.array([[.35], [.12]])); return sonla(raf(raf(y, 950, 3, .8), 3200, 2, .8), .001, .2) * .55
def cam_yay(nota, sn, vel=.6, ac=.35, kap=.6, vur=4.3):  # yaylanan / parmakla çalınan cam
    f = hz(nota); n = ns(sn + kap); t = np.arange(n) / SR; e = np.clip(t / ac, 0, 1) ** 1.5 * np.where(t > sn, np.exp(-(t - sn) / (kap * .28)), 1); ff = f * 2 ** ((2.5 * yavas(n, 2.5) + 1.2 * yavas(n, 12)) / 1200); y = np.zeros(n)
    for o, a, d in ((1, 1, 0), (1.0022, .55, 1), (2.003, .16, 0), (2.32, .10, .3), (4.24, .035, .5)): y += a * np.sin(2 * np.pi * np.cumsum(ff * o) / SR + r_(0, 6)) * (1 + .16 * np.sin(2 * np.pi * (vur + d) * t + r_(0, 6)))
    y += .05 * norm(svf(beyaz(n), f * 2.32, 9), 1) + .03 * norm(svf(beyaz(n), 5200, 1.4), 1); return y * e * vel * .30
def koro(notalar, sn, vel=.5, ses='u', ac=.9, kap=1.0, kisi=4):  # alçak koro, sözsüz
    n = ns(sn + kap); t = np.arange(n) / SR; e = np.clip(t / ac, 0, 1) ** 1.4 * np.where(t > sn, np.exp(-(t - sn) / (kap * .3)), 1); y = np.zeros(n); F = 40; ti = np.linspace(0, n - 1, F).astype(int)
    fm = {'u': ((330, 90, 1), (760, 110, .30), (2500, 300, .035)), 'o': ((430, 100, 1), (880, 120, .5), (2600, 300, .06)), 'a': ((680, 130, 1), (1150, 160, .7), (2700, 300, .14))}[ses]
    for nt in notalar:
        for k in range(kisi): f = hz(nt) * 2 ** ((r_(-9, 9) + 9 * yavas(n, .9) + r_(8, 16) * np.sin(2 * np.pi * r_(4.6, 5.8) * t + r_(0, 6)) * np.clip(t / 1.4, 0, 1)) / 1200); Kh = int(min(26, 3600 / hz(nt))); h = np.arange(1, Kh + 1) * hz(nt); g = h ** -.9 * sum(a / (1 + ((h - c * r_(.96, 1.04)) / w) ** 2) for c, w, a in fm); g = g / g.max(); y += topla(f, np.outer(g, np.interp(np.linspace(0, 1, F), np.linspace(0, 1, 9), 1 + .14 * K.R.standard_normal(9))))
    y += .10 * norm(sum(svf(beyaz(n), c, 5) * a for c, w, a in fm), np.std(y) * 3); return y / (kisi * len(notalar)) ** .6 * e * vel * .28
def nefes_dem(notalar, sn, vel=.5):  # soluk gibi dem: gürültü dar rezonanslardan geçer
    n = ns(sn); y = np.zeros(n); t = np.arange(n) / SR
    for nt in notalar: f = hz(nt); y += svf(beyaz(n), f, 60) * 2.6 + .7 * svf(beyaz(n), f * 2, 60) + .3 * svf(beyaz(n), f * 3, 50); y += .10 * topla(np.full(n, f) * 2 ** (3 * yavas(n, 1.5) / 1200), np.array([[1], [.5], [.25], [.12]]))
    return y * vel * .22 * np.sin(np.pi * np.clip(t / sn, 0, 1)) ** .8
# ---- vurmalı ----
ZAR = np.array([1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.501, 3.600, 4.060])
def zar_vur(f, t60, g, n, inis=.10, sert=1): a = np.array([1, .75, .6, .3, .45, .3, .28, .2, .2, .12]) ** (1 / max(.3, sert)); return kip(f * ZAR * K.R.uniform(.985, 1.015, 10), t60 * ZAR ** -.85, a * g, n, inis)
def bendir(vur='dum', vel=.7):  # çerçeve davul, içinde kiriş teli zırlar
    n = ns(.9); t = np.arange(n) / SR; q = r_(.97, 1.03)
    if vur == 'dum': y = zar_vur(92 * q, .42, .55, n, .18, .5) + darbe(340 * q, 220 * q, .20, n, .02) * .55 + patla(n, 180, 900, .035) * .55; z = .10
    elif vur == 'tek': y = zar_vur(220 * q, .20, .4, n, .04, 2.0) + kip([587 * q, 880 * q, 1320 * q, 1760 * q], [.10, .08, .06, .05], [.5, .45, .35, .25], n) + patla(n, 900, 5200, .016) * .7; z = .07
    elif vur == 'ka': y = kip([587 * q, 1047 * q, 1568 * q], [.06, .05, .04], [.5, .4, .3], n) + patla(n, 1100, 6000, .012) * .6; z = .05
    else: y = patla(n, 420, 3600, .035) * 1.2 + zar_vur(180 * q, .12, .5, n, .06, 1.5); z = .08  # şak
    e = izle(y, .001, .05); y = y + z * 2.2 * bg(beyaz(n), 700, 4200, 1) * e; return y * vel * .55
def darbuka(vur='dum', vel=.7):
    n = ns(.6); q = r_(.98, 1.02)
    if vur == 'dum': return (darbe(210 * q, 110 * q, .28, n, .018) + .7 * darbe(420 * q, 220 * q, .16, n, .014) + .5 * patla(n, 300, 1800, .02)) * vel * .55
    if vur == 'tek': return (kip(np.array([880, 1320, 2093, 3136, 4186]) * q, [.12, .09, .07, .05, .04], [.6, .55, .4, .3, .2], n) + .8 * patla(n, 1500, 8000, .012) + .3 * darbe(380, 330, .06, n)) * vel * .42
    return (kip(np.array([784, 1175, 1760, 2637]) * q, [.07, .06, .05, .04], [.5, .45, .3, .2], n) + .6 * patla(n, 1200, 7000, .009)) * vel * .38
def davul_vur(vel=.8, f=1.0):  # tokmak: derin zar + telefonda duyulan 200-450 Hz katı
    n = ns(1.3); f *= r_(.985, 1.015); return (darbe(158 * f, 73.4 * f, .62, n, .03) + zar_vur(73.4 * f, .50, .22, n, .1, .6) + .85 * darbe(466 * f, 220 * f, .20, n, .018) + .35 * darbe(300 * f, 293.7 * f, .15, n) + .55 * patla(n, 260, 2000, .028) + .18 * tik(n, 2000, .006)) * vel * .60
def cubuk(vel=.6):  # davulun ince çubuğu: kuru, tiz
    n = ns(.35); q = r_(.97, 1.03); return (kip(np.array([294, 523, 784, 1175, 2093, 2960]) * q, [.10, .09, .07, .05, .035, .03], [.35, .4, .4, .35, .3, .2], n) + .9 * patla(n, 1300, 7500, .014)) * vel * .42
def zil(vel=.5, sn=.35): n = ns(sn); return kip(K.R.uniform(3800, 11500, 26), sn * K.R.uniform(.4, 1, 26), K.R.uniform(.1, .4, 26), n) * vel * .10
SALON_ST = oda(2.1, 2.6, on=.020, erken=11, ilk=.03, tiz=.30, bas=1.0, seed=31, gen=.62)
GENIS_ST = oda(3.3, 3.8, on=.034, erken=9, ilk=.08, tiz=.26, bas=.95, seed=32, gen=.70)
class Kayit:
    """Döngüsel çok kanallı kayıt: koy() taşanı başa sarar; bitir() yankıyı da dönerek ekler"""
    def __init__(s, olcu): s.n = OLCU_N * olcu; s.b = {}
    def koy(s, iz, x, t, g=1.0): ekle_don(s.b.setdefault(iz, np.zeros(s.n)), x, t, g)
    def bitir(s, ayar, oda_=None, don=True):  # ayar: {iz: (hedef gürlük LUFS, pan -1..1, yankı, süzgeç işlevi)}
        L = np.zeros((2, s.n)); W = np.zeros((2, s.n))
        for iz, x in s.b.items():
            d, p, w = ayar[iz][:3]; f = ayar[iz][3] if len(ayar[iz]) > 3 else None
            if f: x = f(np.tile(x, 2))[s.n:]
            x = x * db(d - lufs(x)); a = (p + 1) * np.pi / 4; g = np.array([np.cos(a), np.sin(a)]) * 1.414; L += x * g[:, None]; W += x * (.5 + .5 * g[:, None]) * w
        return L + evris_don(W, oda_ if oda_ is not None else SALON_ST)
def usta(x, hedef=-16, tavan=-1.5, don=True, sik=.35):  # son dokunuş: alt kesme, hafif parlaklık, bant sıkıştırma, sınırlama, gürlük
    x = np.atleast_2d(x); N = x.shape[1]; q = np.tile(x, 3) if don else x; q = np.stack([raf(raf(raf(yg(c, 38, 2), 240, -1.5, .7), 2600, 1.8, .6), 9000, 2.0, .7, 'ust') for c in q]); g0 = db(hedef - lufs(q)); q = q * g0
    e = izle(np.max(np.abs(ag_st(q)), 0), .012, .22); g = np.minimum(1, (db(-13) / np.maximum(e, 1e-6)) ** sik) ; q = q * g; 
    for _ in range(3):
        q = q * db(hedef - lufs(q)); p = np.max(np.abs(q), 0); w = ns(.004); pk = maks(p, w); gl = np.minimum(1, db(tavan) / np.maximum(pk, 1e-9)); gl = -izle_t(1 - gl); q = q * (1 + gl)
    return q[:, N:2 * N] if don else q
def ag_st(q): return np.stack([yg(c, 90, 1) for c in q])
def maks(p, w):
    from scipy.ndimage import maximum_filter1d; return maximum_filter1d(p, 2 * w + 1)
def izle_t(v): y = izle(v, .0012, .09); return np.maximum(y, sg.fftconvolve(np.pad(v, (96, 96), 'edge'), np.hanning(193) / np.hanning(193).sum(), 'valid'))
def don_ornek(x, hedef_n):  # döngüyü kusursuz yeniden örnekle (periyodik FFT)
    X = rfft(x); n = x.shape[-1]; m = hedef_n // 2 + 1; Y = np.zeros(x.shape[:-1] + (m,), complex); k = min(m, X.shape[-1]); Y[..., :k] = X[..., :k]; return irfft(Y, hedef_n) * hedef_n / n
