"""Ses atölyesi: gürültü, süzgeç, kip, tel, yay, nefes, oda. Hepsi 48 kHz mono/stereo numpy dizileri."""
import ctypes, os, wave, numpy as np
from scipy import signal as sg
from scipy.fft import rfft, irfft, next_fast_len
SR = 48000
_d = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dsp.so'))
_P = np.ctypeslib.ndpointer(np.float64, flags='C_CONTIGUOUS'); _i, _f, _u = ctypes.c_int, ctypes.c_double, ctypes.c_uint
_d.svf.argtypes = [_P, _P, _P, _i, _f, _i, _P]; _d.kip.argtypes = [_P, _i, _f, _P, _P, _P, _P, _P, _i]
_d.ks.argtypes = [_P, _i, _f, _P, _f, _f, _f, _f, _f, _f, _f, _i, ctypes.c_void_p, _u]
_d.topla.argtypes = [_P, _i, _f, _P, _P, _i, _i, _P, _P]; _d.izle.argtypes = [_P, _i, _f, _f, _P]; _d.girtlak.argtypes = [_P, _i, _f, _P, _P, _f, _f, _f, _u]
R = np.random.default_rng(7)
def tohum(s): global R; R = np.random.default_rng(s); return R
A = lambda x: np.ascontiguousarray(x, dtype=np.float64)
ns = lambda sn: int(round(sn * SR))
NOT = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}
def hz(s):  # 'F#4', 'Bb3' -> Hz
    if not isinstance(s, str): return float(s)
    k = NOT[s[0]]; i = 1
    while s[i] in '#b': k += 1 if s[i] == '#' else -1; i += 1
    return 440.0 * 2 ** ((k + 12 * (int(s[i:]) + 1) - 69) / 12)
db = lambda x: 10 ** (x / 20)
def zarf(p, n=None, sn=None):  # kırık çizgi zarf: [(t, v[, eğri]), ...] eğri>0: geç hızlanır, <0: erken hızlanır
    n = n or ns(sn or p[-1][0]); y = np.zeros(n); 
    for a, b in zip(p[:-1], p[1:]):
        i, j = ns(a[0]), min(n, ns(b[0])); 
        if j <= i: continue
        u = np.arange(j - i) / max(1, ns(b[0]) - i); c = b[2] if len(b) > 2 else 0
        if c: u = (np.exp(c * u) - 1) / (np.exp(c) - 1)
        y[i:j] = a[1] + (b[1] - a[1]) * u
    j = ns(p[-1][0]); 
    if j < n: y[j:] = p[-1][1]
    return y
def egri(p, n):  # logaritmik frekans eğrisi
    return np.exp(np.interp(np.arange(n) / SR, [a[0] for a in p], np.log([a[1] for a in p])))
def sondur(n, t60, bas=0): t = np.arange(n) / SR - bas; return np.where(t < 0, 0, 10 ** (-3 * np.maximum(t, 0) / t60))
def beyaz(n): return R.standard_normal(n)
def renkli(n, us, lo=20):  # 1/f^us güç eğimli gürültü
    m = next_fast_len(n); X = rfft(R.standard_normal(m)); f = np.fft.rfftfreq(m, 1 / SR); X *= np.maximum(f, lo) ** (-us / 2); y = irfft(X, m)[:n]; return y / np.std(y)
def yavas(n, hiz, seed=None):  # yavaş rastgele dalga (birim sapma), hiz Hz
    r = np.random.default_rng(seed) if seed is not None else R; m = max(4, int(n / SR * hiz * 2) + 4); p = r.standard_normal(m); x = np.linspace(0, m - 3.001, n); 
    i = x.astype(int); u = x - i; a, b, c, d = p[i], p[i + 1], p[i + 2], p[np.minimum(i + 3, m - 1)]
    return (.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3)) * 1.1
def svf(x, fc, q=1.0, kip='bant'):
    n = len(x); fc = np.broadcast_to(np.asarray(fc, float), (n,)); q = np.broadcast_to(np.asarray(q, float), (n,)); y = np.zeros(n); _d.svf(A(x), A(fc), A(q), n, SR, {'alcak': 0, 'bant': 1, 'yuksek': 2}[kip], y); return y
def bw(x, f, kip, d=2): return sg.sosfilt(sg.butter(d, np.asarray(f) / (SR / 2), kip, output='sos'), x)
yg = lambda x, f, d=2: bw(x, f, 'highpass', d); ag = lambda x, f, d=2: bw(x, f, 'lowpass', d); bg = lambda x, a, b, d=2: bw(x, [a, b], 'bandpass', d)
def raf(x, f, gdb, q=.7, tip='tepe'):  # parametrik düzeltme
    a = 10 ** (gdb / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w); s = 2 * np.sqrt(a) * al
    if tip == 'tepe': B, D = [1 + al * a, -2 * c, 1 - al * a], [1 + al / a, -2 * c, 1 - al / a]
    elif tip == 'alt': B, D = [a * (a + 1 - (a - 1) * c + s), 2 * a * (a - 1 - (a + 1) * c), a * (a + 1 - (a - 1) * c - s)], [a + 1 + (a - 1) * c + s, -2 * (a - 1 + (a + 1) * c), a + 1 + (a - 1) * c - s]
    else: B, D = [a * (a + 1 + (a - 1) * c + s), -2 * a * (a - 1 + (a + 1) * c), a * (a + 1 + (a - 1) * c - s)], [a + 1 - (a - 1) * c + s, 2 * (a - 1 - (a + 1) * c), a + 1 - (a - 1) * c - s]
    return sg.lfilter(np.array(B) / D[0], np.array(D) / D[0], x)
def kip(f, t60, a, n, kay=0.0, faz=None):  # sönen sinüsler
    f = A(np.atleast_1d(f)); K = len(f); y = np.zeros(n); g = lambda v: A(np.broadcast_to(np.asarray(v, float), (K,)).copy()); _d.kip(y, n, SR, f, g(t60), g(a), A(R.uniform(0, 6.28, K)) if faz is None else g(faz), g(kay), K); return y
def ekle(y, x, sn, g=1.0):  # y üstüne sn anında x koy (taşan kısım kesilir)
    i = ns(sn); j = 0
    if i < 0: j = -i; i = 0
    m = min(len(y) - i, len(x) - j)
    if m > 0: y[i:i + m] += g * x[j:j + m]
    return y
def ekle_don(y, x, sn, g=1.0):  # döngüsel ekle: sondan taşan başa sarar. x tek ya da çift kanal
    N = y.shape[-1]; i = ns(sn) % N; m = x.shape[-1]; o = 0
    while o < m: k = min(m - o, N - i); y[..., i:i + k] += g * x[..., o:o + k]; o += k; i = 0
    return y
def sonla(x, a=.002, b=.02):  # uçları yumuşat
    x = x.copy(); n = x.shape[-1]; i, j = min(ns(a), n), min(ns(b), n); w = np.ones(n)
    if i: w[:i] = np.sin(np.linspace(0, np.pi / 2, i)) ** 2
    if j: w[-j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2
    return x * w
def doy(x, k=1.0): return np.tanh(x * k) / np.tanh(k)
def evris(x, h):  # normal evrişim (tek kanal x, h tek ya da çift)
    if h.ndim == 1: return sg.fftconvolve(x, h)
    return np.stack([sg.fftconvolve(x if x.ndim == 1 else x[c], h[c]) for c in range(2)])
def evris_don(x, h):  # döngüsel evrişim: çıktı x boyunda, kuyruk başa sarar
    N = x.shape[-1]; hh = np.zeros(h.shape[:-1] + (N,)); L = h.shape[-1]
    for i in range(0, L, N): s = h[..., i:i + N]; hh[..., :s.shape[-1]] += s
    return irfft(rfft(x) * rfft(hh), N)
def oda(t60, sn, on=.012, erken=8, ilk=.02, tiz=.35, bas=1.1, cift=True, seed=3, gen=.6, taban=120):
    """Yapay oda tepkisi: erken yansımalar + bant bant sönen gürültü. t60: orta frekans sönümü, tiz/bas: çarpanları, gen: sağ-sol ayrılığı"""
    r = np.random.default_rng(seed); n = ns(sn); C = 2 if cift else 1; out = []; ort = r.standard_normal(n)
    for c in range(C):
        z = r.standard_normal(n); z = (ort * np.sqrt(1 - gen ** 2) + z * gen) if cift else z; y = np.zeros(n); t = np.arange(n) / SR
        ke = [taban, 250, 500, 1000, 2000, 4000, 8000, 15000]; T = np.interp(np.log(ke), np.log([125, 1000, 9000]), [t60 * bas, t60, t60 * tiz])
        for a, b, T0 in zip(ke[:-1], ke[1:], T): y += bg(z, a, b, 2) * 10 ** (-3 * t / T0)
        y *= 1 - np.exp(-t / max(1e-4, ilk)); y = np.concatenate([np.zeros(ns(on)), y])[:n]; y /= np.sqrt(np.sum(y ** 2))
        e = np.zeros(n)
        for k in range(erken): i = ns(.004 + on * .6 + r.uniform(0, on * 3.2 + .012) * (k + 1) / erken); g = .5 * r.choice([-1, 1]) * (1 - .8 * k / max(1, erken)); m = min(n - i, 40); e[i:i + m] += g * np.exp(-np.arange(m) / r.uniform(1.5, 6)) / 2
        out.append(y + ag(e, 7000, 1) * .55)
    return np.stack(out) if cift else out[0]
def yansit(x, h, islak, kuru=1.0):  # kuru + ıslak (tek kanal)
    w = sg.fftconvolve(x, h); w[:len(x)] += 0; y = w * islak; y[:len(x)] += x * kuru; return y
def norm(x, tepe=.95): m = np.max(np.abs(x)); return x * (tepe / m) if m > 0 else x
# ---- çalgı gövdeleri: çok sayıda dar kip, içinden titreyen ses geçince canlı renk verir ----
def govde(kipler, dogru=.4, sn=.25, ek=0, aralik=(300, 6000), q=(18, 40), seg=lambda f: 1, seed=5):
    r = np.random.default_rng(seed); f, Q, a = [list(z) for z in zip(*kipler)]
    for g in np.exp(np.linspace(np.log(aralik[0]), np.log(aralik[1]), ek)) if ek else []: g = g * r.uniform(.96, 1.04); f.append(g); Q.append(r.uniform(*q)); a.append(seg(g) * r.uniform(.5, 1.3) * r.choice([-1, 1]))
    f, Q, a = np.array(f), np.array(Q), np.array(a); n = ns(sn); t = np.arange(n) / SR; y = np.zeros(n)
    for fi, qi, ai in zip(f, Q, a): y += ai * fi / qi * 2 * np.pi * np.exp(-np.pi * fi * t / qi) * np.sin(2 * np.pi * fi * t) / SR * 2
    y[0] += dogru; return y
# ---- telli ----
def tel(f, sn, vel=1, t0=2.0, t1=.5, b=.1, w=6, gur=.1, disp=0.0, M=0, sus=None, kay=None, tit=None, seed=None):
    """f: Hz, sn: süre. sus: bırakma anı, kay: [(t, sent)...] kaydırma, tit: (hız, sent, başla)"""
    n = ns(sn); ff = np.full(n, float(f)); t = np.arange(n) / SR
    if kay: ff *= 2 ** (np.interp(t, [p[0] for p in kay], [p[1] for p in kay]) / 1200)
    if tit: ff *= 2 ** (tit[1] * np.sin(2 * np.pi * tit[0] * t) * np.clip((t - tit[2]) / .15, 0, 1) / 1200)
    y = np.zeros(n); s = None
    if sus is not None: s = A(np.where(t < sus, 1, 1 - np.clip((t - sus) / .012, 0, 1) * .06))
    _d.ks(y, n, SR, A(ff), vel, t0, t1, b, w, gur, disp, M, s.ctypes.data if s is not None else None, int(R.integers(1 << 30)) if seed is None else seed); return y
def topla(f0, gen, oran=None, faz=None):  # f0: örnek başına Hz, gen: K x kare
    n = len(f0); gen = np.atleast_2d(gen); K, F = gen.shape
    if F == 1: gen = np.repeat(gen, 2, 1); F = 2
    y = np.zeros(n); _d.topla(y, n, SR, A(f0), A(gen), K, F, A(np.arange(1, K + 1) if oran is None else oran), A(R.uniform(0, 6.28, K) if faz is None else faz)); return y
def girtlak(f0, ac=.6, jit=.02, shim=.1, alt=0., seed=None): n = len(f0); y = np.zeros(n); _d.girtlak(y, n, SR, A(f0), A(np.broadcast_to(ac, (n,)).copy()), jit, shim, alt, int(R.integers(1 << 30)) if seed is None else seed); return y
def izle(x, yuk, dus): y = np.zeros(len(x)); _d.izle(A(x), len(x), 1 - np.exp(-1 / (yuk * SR)), 1 - np.exp(-1 / (dus * SR)), y); return y
# ---- ölçüm ----
def lufs(x, sr=SR):  # ITU-R BS.1770: K süzgeci + kapılı ortalama
    x = np.atleast_2d(x); 
    def kf(v): v = raf2(v, sr); return v
    B = ns(.4) if sr == SR else int(.4 * sr); h = B // 4; e = 0
    for c in x: v = kf(c); s = np.concatenate([[0], np.cumsum(v * v)]); i = np.arange(0, max(1, len(v) - B + 1), h); e = e + (s[np.minimum(i + B, len(v))] - s[i]) / B
    if x.shape[0] == 1: e = e * 1.0
    L = -0.691 + 10 * np.log10(np.maximum(e, 1e-12)); g = e[L > -70]
    if len(g) == 0: return -99
    r = -0.691 + 10 * np.log10(np.mean(g)) - 10; g = e[(L > -70) & (L > r)]; return -0.691 + 10 * np.log10(np.mean(g))
def raf2(v, sr):
    if sr == 48000: v = sg.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], v); return sg.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], v)
    g = int(np.gcd(sr, 48000)); return raf2(sg.resample_poly(v, 48000 // g, sr // g), 48000)[:: 1]
def telefon(x):  # telefon hoparlörü: 300 Hz altı yok, 0.9-3 kHz tepeli
    y = yg(yg(x, 330, 2), 220, 2); y = raf(y, 1100, 4, .8); y = raf(y, 2800, 4, .9); return ag(y, 11000, 2)
def yaz(ad, x, sr=SR):
    x = np.atleast_2d(x); v = (np.clip(x.T, -1, 1) * 32767).round().astype('<i2'); w = wave.open(ad, 'wb'); w.setnchannels(x.shape[0]); w.setsampwidth(2); w.setframerate(sr); w.writeframes(v.tobytes()); w.close()
def oku(ad):
    w = wave.open(ad, 'rb'); c = w.getnchannels(); x = np.frombuffer(w.readframes(w.getnframes()), '<i2').reshape(-1, c).T / 32768; return (x[0] if c == 1 else x), w.getframerate()
def resim(liste, ad, en=420, boy=150, sutun=3, fmax=12000, fmin=60, tavan=None):
    """Spektrogram sayfası: [(başlık, x), ...]; üstte dalga biçimi, altta logaritmik frekans"""
    from PIL import Image, ImageDraw
    sat = (len(liste) + sutun - 1) // sutun; S = Image.new('RGB', (en * sutun, (boy + 48) * sat), (12, 12, 20)); dr = ImageDraw.Draw(S)
    for i, (b, x) in enumerate(liste):
        X, Y = i % sutun * en, i // sutun * (boy + 48); m = x if x.ndim == 1 else x.mean(0); n = len(m); W = en - 6; nf = 2048 if n > SR else 1024; hop = max(1, n // W); q = np.pad(m, (nf // 2, nf)); k = np.arange(0, W) * hop
        fr = np.stack([q[j:j + nf] * np.hanning(nf) for j in k]); P = 20 * np.log10(np.abs(rfft(fr, axis=1)) / (nf / 4) + 1e-7); f = np.exp(np.linspace(np.log(fmax), np.log(fmin), boy)); ix = f / (SR / nf); i0 = ix.astype(int); u = ix - i0; Q = P[:, i0] * (1 - u) + P[:, i0 + 1] * u
        T = tavan if tavan is not None else max(-60, Q.max()); v = np.clip((Q.T - T + 66) / 66, 0, 1); im = np.stack([np.clip(v * 2.2 - .5, 0, 1), np.clip(v * 1.7 - .75, 0, 1) + v * .12, np.clip(v * 1.5, 0, 1) * (1 - np.clip(v * 2 - 1, 0, 1) * .55)], -1); S.paste(Image.fromarray((im * 255).astype('u1')), (X + 2, Y + 46))
        for g, a in ((100, '100'), (250, '250'), (1000, '1k'), (4000, '4k')): yy = Y + 46 + int(boy * np.log(fmax / g) / np.log(fmax / fmin)); dr.line((X + 2, yy, X + 10, yy), fill=(230, 230, 120)); dr.text((X + 12, yy - 6), a, fill=(230, 230, 120))
        pk = np.max(np.abs(m)) + 1e-9; w = [np.max(np.abs(m[j:j + hop])) if j < n else 0 for j in k]
        for c, a in enumerate(w): h = a / max(pk, .05) * 13; dr.line((X + 2 + c, Y + 30 - h, X + 2 + c, Y + 30 + h), fill=(120, 200, 255))
        dr.text((X + 4, Y + 2), f'{b}  {n / SR:.2f}s tepe {20 * np.log10(pk):.1f}dB', fill=(255, 255, 255))
    S.save(ad)
def bantlar(x):  # enerji payları (dB) : <120, 120-250, 250-500, 500-1k, 1-2k, 2-4k, 4-8k, 8k+
    m = x if x.ndim == 1 else x.mean(0); X = np.abs(rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); T = X.sum() + 1e-20; k = [0, 120, 250, 500, 1000, 2000, 4000, 8000, 24000]
    return [round(10 * np.log10(X[(f >= a) & (f < b)].sum() / T + 1e-9), 0) for a, b in zip(k[:-1], k[1:])]
_d.yay_.argtypes = [_P, _i, _f, _P, _P, _P, _P, _f, _f, _f, _f, _u]
def yay_ham(f, hiz, bas, beta=.127, kay=.55, kaz=.95, gur=.05, duz=0., seed=None):
    n = len(f); y = np.zeros(n); g = lambda v: A(np.broadcast_to(np.asarray(v, float), (n,)).copy()); _d.yay_(y, n, SR, A(f), g(hiz), g(bas), g(beta), kay, kaz, gur, duz, int(R.integers(1 << 30)) if seed is None else seed); return y
