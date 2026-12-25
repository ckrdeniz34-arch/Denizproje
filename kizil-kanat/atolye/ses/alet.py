"""Ses atölyesinin aletleri: okuma, süzgeç, ölçüm, resim. Bütün sesler 44,1 kHz float dizileridir (tek kanal: (n,), çift: (2, n)).
Çalıştıran: PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python (numpy, scipy, soundfile, Pillow)"""
import os, subprocess, json, struct, csv
os.environ.setdefault('NUMBA_CACHE_DIR', '/tmp/claude-0/s/783266936784/scratchpad/ej/ses/numba'); os.environ.setdefault('NUMBA_NUM_THREADS', '1'); os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
from numba import njit
from scipy import signal as sg
from scipy.fft import rfft, irfft, next_fast_len
SR = 44100
IS = '/tmp/claude-0/s/783266936784/scratchpad/ej/ses/'   # geçici iş klasörü
HAM = os.path.dirname(os.path.abspath(__file__)) + '/ham/'  # ElevenLabs çekimleri (LISTE.md)
db = lambda x: 10 ** (x / 20)
DB = lambda x: 20 * np.log10(np.maximum(np.abs(x), 1e-9))
ns = lambda sn: int(round(sn * SR))
def oku(ad, cift=False, sr=SR):
    p = ad if os.path.exists(ad) else HAM + ad + ('' if ad.endswith('.mp3') else '.mp3')
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '2', '-ar', str(sr), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(b, '<f4').reshape(-1, 2).T.astype(np.float64)
    return x if cift else x.mean(0)
def yaz(ad, x, sr=SR):
    import soundfile as sf; sf.write(ad, np.clip(np.atleast_2d(x).T, -1, 1), sr, subtype='PCM_16')
# ---- süzgeç ----
def bw(x, f, kip, d=2): return sg.sosfilt(sg.butter(d, np.asarray(f, float) / (SR / 2), kip, output='sos'), x)
def bw0(x, f, kip, d=2): return sg.sosfiltfilt(sg.butter(d, np.asarray(f, float) / (SR / 2), kip, output='sos'), x)  # faz kaydırmaz
yg = lambda x, f, d=2: bw(x, f, 'highpass', d); ag = lambda x, f, d=2: bw(x, f, 'lowpass', d); bg = lambda x, a, b, d=2: bw(x, [a, b], 'bandpass', d)
def raf(x, f, gdb, q=.7, tip='tepe'):
    a = 10 ** (gdb / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q); c = np.cos(w); s = 2 * np.sqrt(a) * al
    if tip == 'tepe': B, D = [1 + al * a, -2 * c, 1 - al * a], [1 + al / a, -2 * c, 1 - al / a]
    elif tip == 'alt': B, D = [a * (a + 1 - (a - 1) * c + s), 2 * a * (a - 1 - (a + 1) * c), a * (a + 1 - (a - 1) * c - s)], [a + 1 + (a - 1) * c + s, -2 * (a - 1 + (a + 1) * c), a + 1 + (a - 1) * c - s]
    else: B, D = [a * (a + 1 + (a - 1) * c + s), -2 * a * (a - 1 + (a + 1) * c), a * (a + 1 + (a - 1) * c - s)], [a + 1 - (a - 1) * c + s, 2 * (a - 1 - (a + 1) * c), a + 1 - (a - 1) * c - s]
    return sg.lfilter(np.array(B) / D[0], np.array(D) / D[0], x)
def perde(x, k):  # plak gibi: k<1 kalın ve uzun, k>1 ince ve kısa
    from fractions import Fraction
    f = Fraction(1 / k).limit_denominator(400); return sg.resample_poly(x, f.numerator, f.denominator, axis=-1)
def sonla(x, a=.002, b=.02):
    x = np.array(x, float); n = x.shape[-1]; i, j = min(ns(a), n), min(ns(b), n); w = np.ones(n)
    if i: w[:i] = np.sin(np.linspace(0, np.pi / 2, i)) ** 2
    if j: w[-j:] *= np.cos(np.linspace(0, np.pi / 2, j)) ** 2
    return x * w
def zarf(p, n):  # kırık çizgi zarf: [(sn, değer), ...]
    return np.interp(np.arange(n) / SR, [a[0] for a in p], [a[1] for a in p])
@njit(cache=True)
def _iz(x, a, b):
    y = np.zeros(len(x)); e = 0.
    for i in range(len(x)):
        v = abs(x[i]); e += (v - e) * (a if v > e else b); y[i] = e
    return y
def izle(x, yuk=.001, dus=.05): return _iz(np.ascontiguousarray(x, float), 1 - np.exp(-1 / (yuk * SR)), 1 - np.exp(-1 / (dus * SR)))  # tepe izleyici
def ekle(y, x, sn, g=1.):
    i = ns(sn); j = 0
    if i < 0: j = -i; i = 0
    m = min(y.shape[-1] - i, x.shape[-1] - j)
    if m > 0: y[..., i:i + m] += g * x[..., j:j + m]
    return y
def kat(*L, boy=None):  # katmanla: (ses, başlama sn, kazanç)
    n = max(ns(max(s, 0)) + x.shape[-1] for x, s, g in L) if boy is None else ns(boy); y = np.zeros(n)
    for x, s, g in L: ekle(y, x, s, g)
    return y
def norm(x, tepe=-1.): m = np.max(np.abs(x)); return x * (db(tepe) / m) if m > 0 else x
def doy(x, k=1.): return np.tanh(x * k) / np.tanh(k)
# ---- ölçüm ----
def kagir(v, sr=SR):  # K ağırlığı (BS.1770)
    def bq(f0, G, Q, tip):
        K = np.tan(np.pi * f0 / sr)
        if tip == 'raf': Vh = 10 ** (G / 20); Vb = Vh ** .4996667741545416; a0 = 1 + K / Q + K * K; return [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
        a0 = 1 + K / Q + K * K; return [1, -2, 1], [1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]
    b, a = bq(1681.974450955533, 3.999843853973347, .7071752369554196, 'raf'); v = sg.lfilter(b, a, v); b, a = bq(38.13547087602444, 0, .5003270373238773, 'yg'); return sg.lfilter(b, a, v)
def lufs(x, sr=SR):
    x = np.atleast_2d(x); B = int(.4 * sr); h = B // 4; e = 0
    for c in x: v = kagir(c, sr); v = np.pad(v, (0, max(0, B - len(v)))); s = np.concatenate([[0], np.cumsum(v * v)]); i = np.arange(0, max(1, len(v) - B + 1), h); e = e + (s[i + B] - s[i]) / B
    if x.shape[0] == 1: e = e * 2  # tek kanal iki hoparlörden çalar
    L = -.691 + 10 * np.log10(np.maximum(e, 1e-12)); g = e[L > -70]
    if not len(g): return -99.
    r = -.691 + 10 * np.log10(np.mean(g)) - 10; g = e[(L > -70) & (L > r)]; return float(-.691 + 10 * np.log10(np.mean(g)))
def telefon(x):  # telefon hoparlörü: 300 Hz altı yok, 1-3 kHz tepeli
    y = yg(yg(x, 330, 2), 220, 2); y = raf(y, 1100, 4, .8); y = raf(y, 2800, 4, .9); return ag(y, 11000, 2)
def anlik(x, sn=.12, sr=SR):  # en gürültülü anın K ağırlıklı seviyesi
    v = kagir(np.concatenate([x, np.zeros(int(sn * sr))]), sr); w = int(sn * sr); c = np.concatenate([[0], np.cumsum(v * v)]); return float(10 * np.log10(np.max(c[w:] - c[:-w]) / w + 1e-12) - .691 + 3.01)
def bantlar(x):  # enerji payları (dB): <120, 120-250, 250-500, 500-1k, 1-2k, 2-4k, 4-8k, 8k+
    m = x if x.ndim == 1 else x.mean(0); X = np.abs(rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); T = X.sum() + 1e-20; k = [0, 120, 250, 500, 1000, 2000, 4000, 8000, 24000]
    return [int(round(10 * np.log10(X[(f >= a) & (f < b)].sum() / T + 1e-9))) for a, b in zip(k[:-1], k[1:])]
def cerceve(x, sn=.01):  # 10 ms RMS dizisi (dB)
    h = ns(sn); n = len(x) // h; return 10 * np.log10((x[:n * h].reshape(n, h) ** 2).mean(1) + 1e-12)
def olc(x):
    m = x if x.ndim == 1 else x.mean(0); e = cerceve(m); pk = e.max(); ust = np.where(e > pk - 40)[0]; bas, son = ust[0] * .01, (ust[-1] + 1) * .01; tepe = int(e.argmax()) * .01
    kirp = int((np.abs(x) > .995).sum()); X = np.abs(rfft(m)) ** 2; f = np.fft.rfftfreq(len(m), 1 / SR); cen = (X * f).sum() / X.sum(); duz = np.exp(np.mean(np.log(X[(f > 100) & (f < 12000)] + 1e-12))) / np.mean(X[(f > 100) & (f < 12000)])
    return dict(sn=round(len(m) / SR, 2), bas=round(bas, 2), tepe_an=round(tepe, 2), son=round(son, 2), tepe=round(float(DB(np.max(np.abs(x)))), 1), lufs=round(lufs(x), 1), anlik=round(anlik(m), 1), kirp=kirp, merkez=int(cen), duzluk=round(float(duz), 3), bant=bantlar(m), gurultu=round(float(np.percentile(e, 5)), 0))
# ---- kulak: ses sınıflandırıcı (YAMNet, 521 sınıf) ----
_p = None; KULAK = IS + 'kulak/'; KPY = '/tmp/claude-0/s/783266936784/scratchpad/kd/ses/kulak/v/bin/python'
SINIF = [r[2] for r in list(csv.reader(open(KULAK + 'sinif.csv')))[1:]] if os.path.exists(KULAK + 'sinif.csv') else []
def puan(x):  # 521 olasılık
    global _p
    if _p is None: _p = subprocess.Popen([KPY, KULAK + 'sunucu.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    x = np.asarray(x); x = x if x.ndim == 1 else x.mean(0); x = sg.resample_poly(x, 160, 147).astype('<f4'); _p.stdin.write(struct.pack('<i', len(x)) + x.tobytes()); _p.stdin.flush(); return np.frombuffer(_p.stdout.read(521 * 4), '<f4')
def ad(x, k=5): q = puan(x); o = np.argsort(-q)[:k]; return ', '.join(f'{SINIF[j]} {q[j]:.2f}' for j in o)
# ---- resim: dalga biçimi + logaritmik frekans ----
def resim(liste, cik, en=420, boy=150, sutun=3, fmax=14000, fmin=40, yazi=True):
    from PIL import Image, ImageDraw
    sat = (len(liste) + sutun - 1) // sutun; S = Image.new('RGB', (en * sutun, (boy + 48) * sat), (12, 12, 20)); dr = ImageDraw.Draw(S)
    for i, (b, x) in enumerate(liste):
        X, Y = i % sutun * en, i // sutun * (boy + 48); m = x if x.ndim == 1 else x.mean(0); n = len(m); W = en - 6; nf = 4096 if n > SR * 4 else 2048 if n > SR else 1024; hop = max(1, n // W); q = np.pad(m, (nf // 2, nf)); k = np.arange(0, W) * hop
        k = k[k + nf <= len(q)]; W2 = len(k); fr = np.stack([q[j:j + nf] for j in k]) * np.hanning(nf); P = 20 * np.log10(np.abs(rfft(fr, axis=1)) / (nf / 4) + 1e-7); f = np.exp(np.linspace(np.log(fmax), np.log(fmin), boy)); ix = f / (SR / nf); i0 = ix.astype(int); u = ix - i0; Q = P[:, i0] * (1 - u) + P[:, i0 + 1] * u
        T = max(-60, Q.max()); v = np.clip((Q.T - T + 66) / 66, 0, 1); im = np.stack([np.clip(v * 2.2 - .5, 0, 1), np.clip(v * 1.7 - .75, 0, 1) + v * .12, np.clip(v * 1.5, 0, 1) * (1 - np.clip(v * 2 - 1, 0, 1) * .55)], -1); S.paste(Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')), (X + 2, Y + 46))
        for g, a in ((100, '100'), (250, '250'), (1000, '1k'), (4000, '4k')): yy = Y + 46 + int(boy * np.log(fmax / g) / np.log(fmax / fmin)); dr.line((X + 2, yy, X + 10, yy), fill=(230, 230, 120)); dr.text((X + 12, yy - 6), a, fill=(230, 230, 120))
        pk = np.max(np.abs(m)) + 1e-9
        for c, j in enumerate(k):
            if j >= n: break
            h = np.max(np.abs(m[j:j + hop])) / max(pk, .02) * 13; dr.line((X + 2 + c, Y + 30 - h, X + 2 + c, Y + 30 + h), fill=(120, 200, 255))
        for s in range(1, int(n / SR) + 1): c = X + 2 + int(s * SR / hop); dr.line((c, Y + 44, c, Y + 49), fill=(255, 255, 255))
        dr.text((X + 4, Y + 2), f'{b}  {n / SR:.2f}s tepe {20 * np.log10(pk):.1f}dB', fill=(255, 255, 255))
    S.save(cik)
def bak(adlar, cik=None, sutun=3, kulak=True, cift=False):  # çekimleri ölç, sınıflandır, resmini yap
    L = []
    for a in adlar:
        x = oku(a, True); m = x.mean(0); o = olc(x); print(f"{a}: {o['sn']}s bas {o['bas']} tepe@{o['tepe_an']} son {o['son']} | tepe {o['tepe']} LUFS {o['lufs']} an {o['anlik']} kirp {o['kirp']} | merkez {o['merkez']} duz {o['duzluk']} taban {o['gurultu']} | {o['bant']}" + (f"\n     {ad(m)}" if kulak else ''), flush=True); L.append((a, m))
    if cik: resim(L, cik, sutun=sutun)
if __name__ == '__main__':
    import sys; a = sys.argv[1:]; bak(a[1:], a[0])
