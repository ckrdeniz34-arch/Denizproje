"""Çalgılar: VSCO 2 CE örnekleri (CC0) + sentez duduk, koro, çerçeve davul. Hepsi çift kanal (2, n), 44,1 kHz.
yayli/uflemeli örnekler perdeye göre en yakın kayıttan çalınır; uzun nota kaydın içinden kusursuz döngüyle uzar"""
import re, json
from sentez import *
V1, V2, MK = CC0 + 'minicut1/package/VSCO-2-CE/', CC0 + 'minicut2/package/VSCO-2-CE/', CC0 + 'minikork/package/samples/'
NOT = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def midi(s):  # 'F#4', 'Bb3' -> 66, 58
    if not isinstance(s, str): return float(s)
    k = NOT[s[0]]; i = 1
    while s[i] in '#bs': k += -1 if s[i] == 'b' else 1; i += 1
    return k + 12 * (int(s[i:]) + 1)
hz = lambda m: 440. * 2 ** ((midi(m) - 69) / 12)
# ---- örnek kitaplığı ---- [(midi, güç katmanı 0-1, dosya)]; VSCO'nun oktav adı bir eksik: +12
def _vsco(yol, kalip, kat):
    L = []
    for f in sorted(glob.glob(yol)):
        m = re.search(kalip, os.path.basename(f))
        if m: L.append((midi(m.group(1)) + 12, kat[m.group(2)], f))
    return L
KIT = {
    'cello_kisa': _vsco(V2 + 'Strings/Cello Section/spic/*.wav', r'spic_([A-G]#?\d)_(v\d)', dict(v1=.45, v2=1.)), 'cello': _vsco(V2 + 'Strings/Cello Section/susvib/*.wav', r'susvib_([A-G]#?\d)_(v\d)', dict(v1=.45, v3=1.)), 'keman': _vsco(V2 + 'Strings/Violin Section/susVib/*.wav', r'susVib_([A-G]#?\d)_(v\d)', dict(v1=.45, v2=1.)),
    'korno': _vsco(V1 + 'Brass/F Horn/sus/*.wav', r'sus_([A-G]#?\d)_(v\d)', dict(v1=.25, v2=.5, v3=.8, v4=1.)), 'trombon': _vsco(V1 + 'Brass/Tenor Trombone/sus/*.wav', r'sus_([A-G]#?\d)_(v\d)', dict(v1=.35, v2=.7, v3=1.)), 'tuba': _vsco(V1 + 'Brass/Tuba/sus/*.wav', r'sus_([A-G]#?\d)_(v\d)', dict(v1=.35, v2=.7, v3=1.)), 'piyano': []}
_mj = json.load(open(MK + 'manifest.json'))['instruments']; DON = {}
for ad_, yeni in (('violas', 'viyola'), ('basses', 'kontrbas'), ('harp', 'arp'), ('flute', 'flut'), ('oboe', 'obua'), ('clarinet', 'klarnet'), ('bassoon', 'fagot'), ('trumpet', 'trompet'), ('glockenspiel', 'cam'), ('celliPizz', 'cello_parmak'), ('violinsPizz', 'keman_parmak'), ('timpani', 'timpani'), ('timpaniRoll', 'timpani_uzun'), ('marimba', 'marimba')):
    if ad_ in _mj:
        KIT[yeni] = [(s['midi'] - s.get('tune', 0) / 100 * 0, s['vel'], MK + s['file']) for s in _mj[ad_]['samples']]
        for s in _mj[ad_]['samples']: DON[MK + s['file']] = (s.get('loopStart'), s.get('loopEnd'), s.get('offset', 0))
# timpaninin gerçek perdeleri dosya adından yarım sese kadar sapıyor (ölçüldü): ana kipin perdesi
_TP = {'timpani': {41: 41.48, 47: 46.83, 49: 49.48, 52: 52.43, 55: 54.55}, 'timpani_uzun': {42: 41.67, 45: 44.80, 48: 47.66, 49: 48.55, 52: 52.12}}
for ad_, t in _TP.items(): KIT[ad_] = [(t.get(int(q[0]), q[0]),) + tuple(q[1:]) for q in KIT[ad_]]
_or = {}
def ornek(f):
    if f not in _or: x = oku(f, True); e = np.abs(x).max(0); k = np.argmax(e > e.max() * .02); x = x[:, max(0, k - 90):]; _or[f] = x / (np.sqrt(np.mean(x[:, :ns(1.5)] ** 2)) + 1e-9) * .1
    return _or[f]
@njit(cache=True)
def _okuD(x, h, n, a, b, kn):  # kesirli okuma; b > 0 ise [a, b) arasında döner, dikişte kn örnek kaynaştırır
    y = np.zeros(n); N = len(x); p = 1.
    for i in range(n):
        if b > 0 and p >= b: p -= b - a
        if p > N - 3: break
        k = int(p); u = p - k; c0, c1, c2, c3 = x[k - 1], x[k], x[k + 1], x[k + 2]; v = .5 * (2 * c1 + (c2 - c0) * u + (2 * c0 - 5 * c1 + 4 * c2 - c3) * u * u + (3 * c1 - c0 - 3 * c2 + c3) * u * u * u)
        if b > 0 and p > b - kn:
            q = p - (b - a); w = (p - (b - kn)) / kn
            if q > 1: k = int(q); u = q - k; d0, d1, d2, d3 = x[k - 1], x[k], x[k + 1], x[k + 2]; v2 = .5 * (2 * d1 + (d2 - d0) * u + (2 * d0 - 5 * d1 + 4 * d2 - d3) * u * u + (3 * d1 - d0 - 3 * d2 + d3) * u * u * u); v = v * np.cos(w * np.pi / 2) + v2 * np.sin(w * np.pi / 2)
        y[i] = v; p += h
    return y
def cal(ad, nota, sn, vel=.8, ac=.0, kap=.25, kayik=0, cent=0., bas=0., pan=0., gen=1.):
    """örnekten bir nota. sn: tutma süresi, ac: yumuşak giriş, kap: bırakma, kayik: komşu kayıttan çal (ikinci çalan), bas: kaydın başından atla"""
    m = midi(nota); L = KIT[ad]; P = sorted({q[0] for q in L}, key=lambda p: abs(p - m)); p0 = P[min(kayik, len(P) - 1)] if abs(P[min(kayik, len(P) - 1)] - m) < 5.5 else P[0]; C = [q for q in L if q[0] == p0]; kt = sorted({q[1] for q in C}); v0 = next((k for k in kt if k >= vel - .12), kt[-1]); C = [q for q in C if q[1] == v0]; f = C[R.integers(len(C))][2]; x = ornek(f); h = 2 ** ((m - p0) / 12 + cent / 1200); n = ns(sn + kap * 1.6); N = x.shape[1]
    x = x[:, ns(bas):] if bas else x; N = x.shape[1]; a = b = 0; kn = 1
    if n * h > N - 8:  # uzat: kaydın orta kısmını döndür
        d = DON.get(f)
        if d and d[0]: a, b, kn = ns(d[0] - .01), min(N - 8, ns(d[1] - .01)), ns(.05)
        else: a, b, kn = int(N * .42), int(N * .80), int(N * .12)
    y = np.stack([_okuD(np.ascontiguousarray(c), h, n, float(a), float(b), float(kn)) for c in x]); t = np.arange(n) / SR; e = np.where(t > sn, np.exp(-(t - sn) / (kap / 3.2)), 1); e = e * np.sin(np.clip(t / (ac if ac > 0 else .005 if bas else .0012), 0, 1) * np.pi / 2) ** 2; e[-min(n, 400):] *= np.linspace(1, 0, min(n, 400)); g = .25 + .75 * vel if len(kt) > 1 else vel ** 1.3
    y = y * e * g; mo = y.mean(0); y = mo + (y - mo) * gen; q = (pan + 1) * np.pi / 4; return y * np.array([[np.cos(q)], [np.sin(q)]]) * 1.414
def onbellek(k):  # aynı vuruş yeniden istenince k çeşitten birini ver (arka arkaya aynısı gelmez): davul ve koro vuruşları için
    def sar(f):
        B = {}; son = {}
        def g(*a, **o):
            q = (a, tuple(sorted(o.items()))); L = B.setdefault(q, [])
            if len(L) < k: L.append(f(*a, **o)); son[q] = len(L) - 1; return L[-1]
            i = int(R.integers(k)); i = (i + 1) % k if i == son[q] and k > 1 else i; son[q] = i; return L[i]
        return g
    return sar
# ---- iz: döngüsel çok kanallı kayıt ----
class Iz:
    def __init__(s, sn): s.n = int(round(sn * SR)); s.b = {}
    def koy(s, iz, x, t, g=1.):  # taşan kısım başa sarar
        if iz not in s.b: s.b[iz] = np.zeros((2, s.n))
        y = s.b[iz]; i = int(round(t * SR)) % s.n; x = np.atleast_2d(x); x = np.repeat(x, 2, 0) if x.shape[0] == 1 else x; m = x.shape[1]; o = 0
        while o < m: k = min(m - o, s.n - i); y[:, i:i + k] += g * x[:, o:o + k]; o += k; i = 0
def salon(t60=2.5, sn=3.2, on=.022, tiz=.34, bas=1.15, seed=31, gen=.75):  # konser salonu tepkisi (2, n)
    r = np.random.default_rng(seed); n = ns(sn); t = np.arange(n) / SR; o = r.standard_normal(n); out = []; ke = [60, 160, 350, 800, 1700, 3500, 7000, 14000]; T = np.interp(np.log(ke), np.log([110, 900, 8000]), [t60 * bas, t60, t60 * tiz])
    for c in range(2):
        z = o * np.sqrt(1 - gen ** 2) + r.standard_normal(n) * gen; y = np.zeros(n)
        for a, b, T0 in zip(ke[:-1], ke[1:], T): y += bg(z, a, b, 2) * 10 ** (-3 * t / T0)
        y *= 1 - np.exp(-t / .035); y = np.concatenate([np.zeros(ns(on)), y])[:n]; y /= np.sqrt(np.sum(y ** 2)); e = np.zeros(n)
        for k in range(12): i = ns(.007 + r.uniform(0, .072) * (k + 1) / 12); m = 40; e[i:i + m] += .42 * r.choice([-1, 1]) * (1 - .06 * k) * np.exp(-np.arange(m) / r.uniform(2, 8)) / 2
        out.append(y + ag(e, 6000, 1) * .5)
    return np.stack(out)
def evris_don(x, h):  # döngüsel evrişim
    N = x.shape[-1]; hh = np.zeros((2, N)); L = h.shape[-1]
    for i in range(0, L, N): s = h[:, i:i + N]; hh[:, :s.shape[-1]] += s
    return irfft(rfft(x) * rfft(hh), N)
# ---- cümle çizgisi (nefesli ve ses): tek nefeste bağlı melodi ----
def cizgi(L, sn, kayma=.065, tit=(5.1, 20, .28), giris=.09, cikis=.16):
    """L: [(başla, süre, nota, güç, bayrak)]; bayrak: b bağlı, s uzun kayma, c önünde üst komşudan çarpma, t titreşimsiz. Döner: Hz, güç, atak, titreşim"""
    n = ns(sn); t = np.arange(n) / SR; lf = np.zeros(n); e = np.zeros(n); at = np.zeros(n); vb = np.zeros(n); pr = None; L = sorted(L, key=lambda q: q[0])
    for i, (b, d, nt, g, fl) in enumerate(L):
        f = np.log(hz(nt)); i0 = ns(b); so = L[i + 1][0] if i + 1 < len(L) else sn + 1; i1 = min(n, ns(so)); bag_ = 'b' in fl and pr is not None; lf[i0:i1] = f
        if i == 0: lf[:i0] = f
        ara = abs(f - pr) / np.log(2) * 12 if pr is not None else 0; k = kayma * (2.6 if 's' in fl else .8 if ara < 2.6 else .42) * r_(.85, 1.15)
        if bag_: a, c = max(0, ns(b - k * .5)), min(n, ns(b + k * .5)); u = np.linspace(0, 1, c - a); lf[a:c] = pr + (f - pr) * (u * u * (3 - 2 * u))
        else: c = min(n, ns(b + .09)); lf[i0:c] = f - np.linspace(60, 0, c - i0) ** 1. / 1200 * np.log(2)
        if 'c' in fl: a, c = i0, min(n, ns(b + .075)); m = c - a; lf[a:c] = f + np.log(2) / 12 * (1.6 * np.sin(np.linspace(0, np.pi, m)))
        dn = i + 1 < len(L) and 'b' in L[i + 1][4]; tt = np.arange(i1 - i0) / SR; z = np.minimum(1, ((.60 if ara < 2.6 else .32) + tt / .11 * .6) if bag_ else np.sin(np.clip(tt / (giris + .05 * min(1, d)), 0, 1) * np.pi / 2) ** 1.2); z = z * (1 + .16 * np.sin(np.pi * np.clip(tt / d, 0, 1)))
        if not dn: z = z * np.where(tt > d - cikis * .5, np.exp(-np.maximum(0, tt - d + cikis * .5) / (cikis * .5)), 1)
        e[i0:i1] = z * g; m = min(n - i0, ns(.10)); at[i0:i0 + m] += np.exp(-np.arange(m) / SR / .03) * g * (.3 if bag_ else 1)
        if 't' not in fl: vb[i0:i1] = np.clip((tt - tit[2]) / .45, 0, 1) * (1 if d > .6 else .3)
        pr = f
    k = np.hanning(801); k /= k.sum(); e = sg.fftconvolve(np.pad(e, 400, 'edge'), k, 'valid')[:n]; ph = 2 * np.pi * np.cumsum(tit[0] * (1 + .08 * yavas(n, 1.4))) / SR; c = tit[1] * vb * np.sin(ph) + 4 * yavas(n, 1.2) + 2 * yavas(n, 9); return np.exp(lf) * 2 ** (c / 1200), np.maximum(e, 0), at, vb * np.sin(ph)
@njit(cache=True)
def _topla(n, sr, f0, A, F):  # A: (harmonik, kare) genlikler
    K = A.shape[0]; y = np.zeros(n); fs = (F - 1) / max(1, n - 1)
    for k in range(K):
        p = 0.; h = (k + 1) * 2 * np.pi / sr; a = A[k]; pos = k * .37 % 1
        p = pos * 6.28
        for i in range(n):
            q = i * fs; j = min(int(q), F - 2); u = q - j; g = a[j] * (1 - u) + a[j + 1] * u; p += f0[i] * h
            if p > 6.283185307: p -= 6.283185307
            if g > 1e-7 and f0[i] * (k + 1) < sr * .45: y[i] += g * np.sin(p)
    return y
def _form(f, F): return sum(a / (1 + ((f - c) / w) ** 2) for c, w, a in F)
@njit(cache=True)
def _okuH(x, h, a, b, kn, bas):  # örneği değişen hızla oku, [a, b) arasında dön
    n = len(h); y = np.zeros(n); N = len(x); p = bas
    for i in range(n):
        if p >= b: p -= b - a
        if p > N - 3: break
        k = int(p); u = p - k; c0, c1, c2, c3 = x[max(k - 1, 0)], x[k], x[k + 1], x[k + 2]; v = .5 * (2 * c1 + (c2 - c0) * u + (2 * c0 - 5 * c1 + 4 * c2 - c3) * u * u + (3 * c1 - c0 - 3 * c2 + c3) * u * u * u)
        if p > b - kn:
            q = p - (b - a); w = (p - (b - kn)) / kn
            if q > 1: k = int(q); u = q - k; v2 = x[k] + (x[k + 1] - x[k]) * u; v = v * np.cos(w * np.pi / 2) + v2 * np.sin(w * np.pi / 2)
        y[i] = v; p += h[i]
    return y
def duduk(L, sn, vel=1., nefes=1., tit=(5.0, 24, .30), pan=0., alt=0.):  # kamış: klarnetin alçak boynu + obuanın genzi, tek nefeste kayan perde, titreme, soluk
    f0, e, at, v = cizgi(L, sn, tit=tit); n = len(f0); y = np.zeros(n); L = sorted(L, key=lambda q: q[0]); mt = 69 + 12 * np.log2(f0 / 440)
    for ad_, g, sem in (('klarnet', .7, 0), ('obua', 1., 0), ('fagot', .4, 0)):
        for i, (b, d, nt, _, _) in enumerate(L):
            so = L[i + 1][0] if i + 1 < len(L) else sn; bag_ = i + 1 < len(L) and 'b' in L[i + 1][4]; i0, i1 = max(0, ns(b - .05)), min(n, ns(so + .05) if bag_ else ns(min(so, b + d + .5))); C = sorted(KIT[ad_], key=lambda q: (abs(q[0] - midi(nt)), -q[1])); p0, _, f = C[0]; x = ornek(f).mean(0); q = DON[f]; h = 2 ** ((mt[i0:i1] - p0) / 12); z = _okuH(np.ascontiguousarray(x), h, float(ns(q[0])), float(min(len(x) - 8, ns(q[1]))), float(ns(.06)), float(ns(.10 if i and 'b' in L[i][4] else .012)))
            m = len(z); w = np.ones(m); k = min(ns(.10), m)
            if i and 'b' in L[i][4]: w[:k] *= np.sin(np.linspace(0, np.pi / 2, k))
            if bag_: w[-k:] *= np.cos(np.linspace(0, np.pi / 2, k))
            y[i0:i1] += z * w * g
    y = np.tanh(y / (np.std(y) + 1e-9) * .8) * 1.4; par_ = raf(raf(raf(y, 620, 5, .8), 1250, 4, .9), 3200, -3, .7, 'ust'); koyu = ag(par_, 1500, 1); y = koyu + (par_ - koyu) * np.clip(e, 0, 1.2) ** .8; b_ = R.standard_normal(n); nz = svf(b_, np.clip(f0 * 2, 300, 1200), 2.5) * .6 + .35 * svf(b_, 2300., 1.3) + .08 * yg(b_, 4500, 1); y = y * e ** 1.15 * (1 + .11 * v) * .16 + nefes * nz * (e ** .7 * .011 + at * .030); q = (pan + 1) * np.pi / 4; return np.stack([y * np.cos(q), y * np.sin(q)]) * 1.414 * vel
SES_F = {'u': ((340, 80, 1.), (820, 110, .28), (2450, 260, .05), (3300, 300, .03)), 'o': ((460, 90, 1.), (870, 120, .5), (2500, 260, .08), (3300, 300, .04)), 'a': ((720, 120, 1.), (1180, 150, .62), (2650, 260, .22), (3450, 320, .12))}
def koro(notalar, sn, vel=.7, ses='a', ac=.5, kap=.9, kisi=5, kadin=False, vurgu_=0.):  # sözsüz koro: her nota için birkaç kişi, her harmonik ayrı titrer
    n = ns(sn + kap); t = np.arange(n) / SR; y = np.zeros((2, n)); F = max(8, int((sn + kap) * 24)); x = np.linspace(0, 1, F); fk = 1.13 if kadin else 1.
    e0 = np.sin(np.clip(t / ac, 0, 1) * np.pi / 2) ** 1.6 * np.where(t > sn, np.exp(-(t - sn) / (kap * .28)), 1) * (1 + vurgu_ * np.exp(-t / .35))
    for nt in notalar:
        for k in range(kisi):
            g_ = r_(0, .06); f0 = hz(nt) * 2 ** ((r_(-11, 11) + 7 * yavas(n, .8) + r_(12, 26) * np.sin(2 * np.pi * r_(4.7, 6.1) * t + r_(0, 6)) * np.clip((t - .25) / .8, 0, 1) - 45 * np.exp(-t / .07)) / 1200); Kh = int(min(32, 5600 / hz(nt))); h = np.arange(1, Kh + 1) * hz(nt); s = r_(.95, 1.06); tilt = h ** -(.92 - .38 * vel); a = tilt * _form(h, [(c * fk * s, w, q) for c, w, q in SES_F[ses]]); a /= np.sqrt(np.sum(a ** 2)); A_ = np.outer(a, np.interp(x, np.linspace(0, 1, 9), 1 + .16 * R.standard_normal(9))) * (1 + .18 * R.standard_normal((Kh, F))); z = _topla(n, float(SR), f0, A_, F); z = np.roll(z, ns(g_)); z[:ns(g_)] = 0; q = (r_(-.75, .75) + 1) * np.pi / 4; y += z * np.array([[np.cos(q)], [np.sin(q)]])
    nz = sum(svf(R.standard_normal(n), c * fk, 6.) * a for c, w, a in SES_F[ses]) + .25 * bant(n, 3000, 9000, 1); y += nz * .12 * np.std(y) / (np.std(nz) + 1e-9); return y / (kisi * len(notalar)) ** .62 * e0 * vel * .34
# ---- vurmalı ----
ZAR = np.array([1, 1.594, 2.136, 2.296, 2.653, 2.918, 3.156, 3.501, 3.6, 4.06])
def zar(f, t60, n, sert=1.): a = np.array([1, .75, .6, .3, .45, .3, .28, .2, .2, .12]) ** (1 / max(.3, sert)); return kipler(f * ZAR * R.uniform(.985, 1.015, 10), t60 * ZAR ** -.85, a, n)
_pan = lambda y, p: np.stack([y * np.cos((p + 1) * np.pi / 4), y * np.sin((p + 1) * np.pi / 4)]) * 1.414
def bendir(v='D', vel=.8, pan=0.):  # büyük çerçeve davul, kirişi zırlar. D göbek (la), t kenar, k parmak, s avuç
    n = ns(1.0); q = r_(.988, 1.012)
    if v == 'D': y = zar(110 * q, .42, n, .5) * .5 + dus(190 * q, 110 * q, .42, n, .025) * .8 + tik_n(n, .010, 160, 1400) * .6 + tik_n(n, .003, 2200, 8000) * .35; z = .12
    elif v == 't': y = zar(220 * q, .20, n, 2.) * .35 + kipler([610 * q, 905 * q, 1350 * q, 1820 * q], [.10, .08, .06, .05], [.5, .45, .35, .25], n) + tik_n(n, .005, 900, 6500) * .8 + tik_n(n, .0025, 3000, 10000) * .4; z = .08
    elif v == 'k': y = kipler([600 * q, 1050 * q, 1580 * q], [.06, .05, .04], [.5, .4, .3], n) + tik_n(n, .004, 1100, 8000) * .6; z = .05
    else: y = tik_n(n, .012, 420, 4600) * 1.1 + zar(147 * q, .12, n, 1.5) * .5; z = .08
    e = izle(y, .001, .05); return _pan((y + z * 2.2 * bant(n, 900, 6500, 1) * e * .4) * vel * .42, pan)
def tik_n(n, sn, a, b): return bg(R.standard_normal(n), a, b, 1) * np.exp(-np.arange(n) / SR / sn) * 1.6
_BD = [(V2 + 'VSCO 1 Percussion/drums/bass/bdrum_fff_1.wav', .857), (V2 + 'VSCO 1 Percussion/drums/bass/bdrum_fff_2.wav', .970)]
def davul(vel=.9, f=1., pan=0.):  # savaş davulu: re'ye akortlu, tokmağı duyulur
    n = ns(1.5); q = f * r_(.994, 1.006); y = dus(168 * q, 73.4 * q, .48, n, .03) + zar(73.4 * q, .40, n, .6) * .26 + .75 * dus(430 * q, 220 * q, .15, n, .02) + .7 * tik_n(n, .018, 260, 2300) + .55 * tik_n(n, .004, 2000, 8500); y = _pan(y * .40, pan); g, h = _BD[R.integers(2)]; b = ornek(g); b = np.stack([bant_hiz(c, h * f) for c in b]); m = min(n, b.shape[1]); y[:, :m] += b[:, :m] * .9 * np.exp(-np.arange(m) / SR / .6); return y * vel * .55
_TM = dict(lo=.777, mid=.887, hi=.950)
def tom(vel=.8, ses='lo', pan=0., h=1.): x = kay(f"p/drum_tom_{ses}_{'hard' if vel > .5 else 'soft'}", True); x = np.stack([bant_hiz(c, h * _TM[ses]) for c in x]); x = x / np.max(np.abs(x)) * vel * .55; q = (pan + 1) * np.pi / 4; return x * np.array([[np.cos(q)], [np.sin(q)]]) * 1.414
def zil(vel=.5, tur='crash', pan=0.):
    L = [s for s in _mj['cymbal']['samples']]; f = [s for s in L if tur in s['file']] or L; x = ornek(MK + f[0]['file']); return _mk(x, vel, pan)
def _mk(x, vel, pan): q = (pan + 1) * np.pi / 4; return x / np.max(np.abs(x)) * vel * .5 * np.array([[np.cos(q)], [np.sin(q)]]) * 1.414
def trampet(vel=.5, uzun=False, pan=0.): L = _mj['snareRoll' if uzun else 'snare']['samples']; return _mk(ornek(MK + L[-1]['file']), vel, pan)
