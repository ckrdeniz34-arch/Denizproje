"""Ses üretimi: gürültü, süzgeç, kip, tanecik bulutu, çatırtı, yankı, doppler, perde ve süre değiştirme. 44,1 kHz tek kanal"""
import glob, os, numpy as np
from numba import njit
from alet import *
CC0 = IS + 'indir/'  # npm'den indirilen CC0 kayıtlar (atolye/KAYNAK.md)
_yol = {'o': CC0 + 'oyunses/package/public/sounds/opengameart/', 'f': CC0 + 'oyunses/package/public/sounds/freesound/', 'r': CC0 + 'oyunses/package/public/sounds/rpg-audio/', 'i': CC0 + 'oyunses/package/public/sounds/impact-sounds/', 's': CC0 + 'oyunses/package/public/sounds/sci-fi-sounds/', 'w': CC0 + 'wyzowl/package/sounds/*/', 'k': CC0 + 'kurgu/package/audio/', 'p': CC0 + 'sonicpi/package/samples/'}
_bel = {}
def kay(ad, cift=False):  # 'o/thunder-1' -> ses (bellekte tutulur)
    if (ad, cift) in _bel: return _bel[ad, cift].copy()
    if '/' in ad: a, b = ad.split('/'); p = [q for u in ('.mp3', '.flac', '.wav') for q in glob.glob(_yol[a] + b + u)]; assert p, ad; p = p[0]
    else: p = HAM + ad + '.mp3'
    x = oku(p, cift); _bel[ad, cift] = x; return x.copy()
def kirp(x, a, b=None): return x[..., ns(a):ns(b) if b is not None else None].copy()  # saniyeyle kes
def bastan(x, esik=-42):  # baştaki sessizliği at
    e = cerceve(x, .002); k = np.where(e > e.max() + esik)[0]; return x[max(0, (k[0] - 1) * ns(.002)):]
R = np.random.default_rng(7)
def tohum(s): R.bit_generator.state = np.random.default_rng(s).bit_generator.state; return R  # aynı nesne: bütün modüller aynı üreteci kullanır, sonuç tekrarlanabilir
def r_(a, b): return R.uniform(a, b)
def beyaz(n): return R.standard_normal(n)
def renkli(n, us=1., lo=20):  # 1/f^us güçlü gürültü, sapması 1
    m = next_fast_len(n); X = rfft(R.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR); X *= np.maximum(f, lo) ** (-us / 2); y = irfft(X, m)[:n]; return y / np.std(y)
def bant(n, a, b, d=2): y = bg(R.standard_normal(n + ns(.05)), a, min(b, 20000), d)[-n:]; return y / np.std(y)
def yavas(n, hiz, us=0.):  # yavaş rastgele eğri (sapması yaklaşık 1), hiz: Hz
    m = max(4, int(n / SR * hiz * 2) + 4); p = R.standard_normal(m); x = np.linspace(0, m - 3.001, n); i = x.astype(int); u = x - i; a, b, c, d = p[i], p[i + 1], p[i + 2], p[np.minimum(i + 3, m - 1)]
    return (.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)) * 1.1
def egri(p, n):  # logaritmik eğri: [(sn, Hz), ...]
    return np.exp(np.interp(np.arange(n) / SR, [a[0] for a in p], np.log([a[1] for a in p])))
def can_(n, tepe, yuk, dus, k=1.):  # çan biçimli zarf: tepe anı, yükselme ve sönme süreleri
    t = np.arange(n) / SR - tepe; return np.where(t < 0, np.exp(-(np.abs(t) / yuk) ** 2 * 2.3), np.exp(-(np.maximum(t, 0) / dus) ** k * 2.3))
def son_(n, t60, bas=0.): t = np.arange(n) / SR - bas; return np.where(t < 0, 0, 10 ** (-3 * np.maximum(t, 0) / t60))
@njit(cache=True)
def _svf(x, fc, q, kip, sr):
    a = b = 0.; y = np.zeros(len(x))
    for i in range(len(x)):
        f = min(max(fc[i], 5.), sr * .47); g = np.tan(np.pi * f / sr); k = 1. / q[i]; a1 = 1. / (1. + g * (g + k)); a2 = g * a1; a3 = g * a2; v3 = x[i] - b; v1 = a1 * a + a2 * v3; v2 = b + a2 * a + a3 * v3; a = 2 * v1 - a; b = 2 * v2 - b
        y[i] = v2 if kip == 0 else (v1 * k if kip == 1 else x[i] - k * v1 - v2)
    return y
def svf(x, fc, q=1., kip='bant'):
    n = len(x); return _svf(np.ascontiguousarray(x, float), np.ascontiguousarray(np.broadcast_to(np.asarray(fc, float), (n,))), np.ascontiguousarray(np.broadcast_to(np.asarray(q, float), (n,))), {'alcak': 0, 'bant': 1, 'yuksek': 2}[kip], float(SR))
@njit(cache=True)
def _kip(n, f, t60, a, faz, sr):
    y = np.zeros(n)
    for k in range(len(f)):
        d = 10 ** (-3 / (t60[k] * sr)); c = np.cos(2 * np.pi * f[k] / sr) * 2 * d; d2 = d * d; y1 = a[k] * np.sin(faz[k]); w = 2 * np.pi * f[k] / sr; y2 = a[k] * np.sin(faz[k] - w) / d; m = min(n, int(t60[k] * sr * 1.4))
        for i in range(m): v = y1; y[i] += v; yy = c * y1 - d2 * y2; y2 = y1; y1 = yy
    return y
def kipler(f, t60, a, n, faz=None):  # sönen sinüsler
    f = np.atleast_1d(np.asarray(f, float)); K = len(f); g = lambda v: np.broadcast_to(np.asarray(v, float), (K,)).copy(); ok = f < SR * .46
    return _kip(n, f[ok], g(t60)[ok], g(a)[ok], (R.uniform(0, 6.28, K) if faz is None else g(faz))[ok], float(SR))
def dus(f0, f1, t60, n, hiz=.03, t0=0.):  # perdesi düşen vuruş (davul, patlama tabanı)
    t = np.arange(n) / SR; f = f1 + (f0 - f1) * np.exp(-t / hiz); return np.sin(2 * np.pi * np.cumsum(f) / SR) * 10 ** (-3 * t / t60) * np.clip(t / .0015, 0, 1)
@njit(cache=True)
def _oku(x, p):  # kesirli yerden okuma (4 noktalı)
    n = len(x); y = np.zeros(len(p))
    for i in range(len(p)):
        q = p[i]
        if q < 1 or q > n - 3: continue
        k = int(q); u = q - k; a, b, c, d = x[k - 1], x[k], x[k + 1], x[k + 2]; y[i] = .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u * u * u)
    return y
def bant_hiz(x, oran, n=None):  # zamanla değişen plak hızı: oran sayı ya da [(sn (çıktıda), oran), ...]
    if not np.isscalar(oran):
        n = n or int(len(x) / min(o[1] for o in oran)) + 1; r = egri(oran, n)
    else: n = n or int(len(x) / oran); r = np.full(n, float(oran))
    if np.max(r) > 1.15: x = ag(x, min(20000, 20000 / np.max(r)), 4)
    p = np.concatenate([[0], np.cumsum(r)[:-1]]) + 1; y = _oku(np.concatenate([[0, 0], x, np.zeros(4)]), p); m = np.searchsorted(p, len(x) + 1); return y[:m]
@njit(cache=True)
def _wsola(x, hop, W, ara, k, m):
    y = np.zeros(m * hop + W + 1); w = .5 - .5 * np.cos(2 * np.pi * np.arange(W) / W); pr = 0
    for i in range(m):
        h = int(i * hop / k)
        if i > 0:
            best = -1e18; bi = 0; ref = pr + hop
            for d in range(-ara, ara + 1, 4):
                j = h + d
                if j < 0 or j + W >= len(x) or ref + W >= len(x): continue
                s = 0.; e = 1e-9
                for q in range(0, W, 8): s += x[j + q] * x[ref + q]; e += x[j + q] * x[j + q]
                s /= np.sqrt(e)
                if s > best: best = s; bi = d
            h += bi
        if h < 0: h = 0
        if h + W >= len(x): break
        for q in range(W): y[i * hop + q] += x[h + q] * w[q]
        pr = h
    return y
def esnet(x, k, pencere=.045):  # süreyi k katına çıkar, perde aynı
    W = ns(pencere) // 2 * 2; hop = W // 2; m = int(len(x) * k / hop); y = _wsola(np.concatenate([np.zeros(W), np.ascontiguousarray(x, float), np.zeros(W * 2)]), hop, W, ns(.012), float(k), m + 2); a = int(W * k); return y[a:a + int(len(x) * k)]
def ton(x, yarim, pencere=.045): k = 2 ** (yarim / 12); return perde(esnet(x, k, pencere), k)  # perde değişir, süre aynı
# ---- doku ----
def catirti(n, yogun, f=(700, 7000), sert=1., uz=(.0008, .006), agir=1.1):  # kor çatırtısı: yogun = saniyede kaç tane (sayı ya da dizi)
    y = np.zeros(n); d = np.broadcast_to(np.asarray(yogun, float), (n,)); p = np.where(R.random(n) < d / SR)[0]
    for i in p:
        m = ns(R.uniform(*uz) * 6); m = min(m, n - i)
        if m < 8: continue
        t60 = R.uniform(*uz) * 6; fc = np.exp(R.uniform(np.log(f[0]), np.log(f[1]))); g = np.exp(R.normal(0, agir) - agir ** 2 / 2); b = R.standard_normal(m) * np.exp(-np.arange(m) / SR / (t60 / 6.9)); k = kipler([fc, fc * R.uniform(1.4, 2.6)], [t60, t60 * .7], [1.4, .8], m); y[i:i + m] += g * (.5 * sert * b + k)
    return y
def tane(n, L, an, hiz, gur, sag=None):  # tanecik bulutu: L kaynak listesi; an: başlama sn dizisi, hiz: perde dizisi, gur: gürlük dizisi
    y = np.zeros(n if sag is None else (2, n))
    for j, (t, h, g) in enumerate(zip(an, hiz, gur)):
        x = L[R.integers(len(L))]; x = perde(x, h) if abs(h - 1) > .01 else x; i = ns(t); m = min(len(x), n - i)
        if m <= 0 or i < 0: continue
        if sag is None: y[i:i + m] += x[:m] * g
        else: a = (sag[j] + 1) * np.pi / 4; y[0, i:i + m] += x[:m] * g * np.cos(a); y[1, i:i + m] += x[:m] * g * np.sin(a)
    return y
def anlar(n, yogun):  # Poisson: yogun(t) sn'de kaç tane -> başlama anları
    d = np.broadcast_to(np.asarray(yogun, float), (n,)); return np.where(R.random(n) < d / SR)[0] / SR
# ---- yankı ----
def acik_yanki(t60=1.6, sn=2., on=.02, koyu=2200, vuru=(), seed=3, tiz=.35):  # açık hava: seyrek yansımalar + koyulaşan kuyruk
    r = np.random.default_rng(seed); n = ns(sn); y = np.zeros(n); t = np.arange(n) / SR; ke = [90, 250, 600, 1400, 3200, 8000]
    for a, b, k in zip(ke[:-1], ke[1:], (1.15, 1, .8, .55, .3)): y += bg(r.standard_normal(n), a, b, 2) * 10 ** (-3 * t / (t60 * k)) * (1 if a < 1400 else tiz)
    y *= np.clip((t - on) / .03, 0, 1); y /= np.sqrt(np.sum(y ** 2)); e = np.zeros(n)
    for a, g in vuru: i = ns(a); m = min(ns(.12), n - i); e[i:i + m] += g * ag(r.standard_normal(m + 200) * np.exp(-np.arange(m + 200) / SR / .018), koyu, 1)[:m] * .16
    return y * .8 + e
def yansit(x, h, islak=.3, kuru=1.): w = sg.fftconvolve(x, h); w *= np.sqrt(np.mean(x ** 2) / (np.mean(w ** 2) + 1e-12)) * np.sqrt(len(w) / len(x)); y = w * islak; y[:len(x)] += x * kuru; return y
ACIK = acik_yanki(1.3, 1.6, .03, 2600, ((.09, .5), (.17, .35), (.31, .2)), 5); VADI = acik_yanki(2.6, 3.4, .12, 1500, ((.34, .9), (.58, .7), (.93, .5), (1.42, .32), (2.05, .18)), 9, .2); ODA = acik_yanki(.7, .9, .006, 5000, ((.012, .5), (.021, .4), (.037, .3)), 11, .5)
# ---- yoğurma ----
def doygun(x, k=2., on=0.): x = x / (np.max(np.abs(x)) + 1e-9); y = raf(x, 1200, on, .5) if on else x; y = np.tanh(y * k) / np.tanh(k); return raf(y, 1200, -on * .6, .5) if on else y
def dolgun(x, k=1.):  # telefon hoparlörü bası çalamaz: alt bandın üst seslerini üret
    m = np.max(np.abs(x)) + 1e-9; x = x / m; lo = ag(x, 220, 2); e = izle(lo, .002, .05); h = np.tanh(lo / (e + .02) * 2.2) * e; h = yg(ag(h, 1500, 2), 260, 2); return (x + 1.6 * k * h) * m
def sik(x, esik=-18, oran=3., yuk=.004, birak=.12, kaz=0.):  # sıkıştırma
    m = np.max(np.abs(x)) + 1e-9; x = x / m; e = DB(izle(x, yuk, birak)); g = np.minimum(0, (esik - e) * (1 - 1 / oran)); return x * db(g + kaz) * m
def vurgu(x, k=.5, sn=.02): e1 = izle(x, .0005, .02); e2 = izle(x, .02, .06); g = np.clip(1 + k * (e1 - e2) / (e2 + 1e-4), .4, 3); return x * g  # atağı öne çıkar
def don(x, uz, kay=.35):  # kusursuz döngü: sonu başa eşit güçle kaynat. uz: istenen süre
    n, k = ns(uz), ns(kay); assert x.shape[-1] >= n + k, (x.shape, n, k); a = np.sin(np.linspace(0, np.pi / 2, k)); b = np.cos(np.linspace(0, np.pi / 2, k)); y = x[..., :n].copy(); y[..., :k] = x[..., :k] * a + x[..., n:n + k] * b; return y
def doppler(x, hiz, yakin, t0, n, uzak_g=1., f0=0.):  # cisim t0 anında yakin metreden hiz m/sn ile geçer; x kaynağın kendi sesi
    t = np.arange(n) / SR; ti = t - t0; tau = t.copy()
    for _ in range(6): r = np.sqrt(yakin ** 2 + (hiz * (tau - t0)) ** 2); tau = t - (r - yakin) / 340.
    r = np.sqrt(yakin ** 2 + (hiz * (tau - t0)) ** 2); p = (tau - tau[0]) * SR; y = _oku(np.concatenate([np.zeros(4), np.resize(x, int(p[-1]) + 64)]), p + 5); return y * (yakin / r) ** uzak_g
