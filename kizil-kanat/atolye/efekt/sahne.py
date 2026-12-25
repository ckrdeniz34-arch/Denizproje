"""Film sahneleri: her işlev bir benzetimi yürütür, kareleri (yükseklik, en, 9) dizileri olarak döndürür. n: hız ızgarasının boyu (deneme 64, son 128)."""
import numpy as np, time, sys
from akis import *; from cek import cek
def kure(N, c): g = np.indices((N,) * 3 if np.isscalar(N) else N).astype(F); d = g - np.array(c, F)[:, None, None, None] + F(.5); return d, np.sqrt((d ** 2).sum(0)) + F(1e-3)
def itki(a, u):  # hücre ortası hız alanını yüzlere dağıt
    a.U[1:-1] += .5 * (u[0][1:] + u[0][:-1]); a.V[:, 1:-1] += .5 * (u[1][:, 1:] + u[1][:, :-1]); a.W[:, :, 1:-1] += .5 * (u[2][:, :, 1:] + u[2][:, :, :-1])
    if a.P: a.U[0] += .5 * (u[0][0] + u[0][-1]); a.U[-1] = a.U[0]
def vek(n, dalga, tohum, us, doner=(False,) * 3): return np.stack([gurultu3(n, dalga, tohum + i, us, doner) for i in range(3)])
def orta(a, eksen):  # duman ve ısının ağırlıklı ortalama hızı
    r = a.r; w = a.Q[r // 2::r, r // 2::r, r // 2::r]; w = w[..., 0] + w[..., 2]; A = (a.U, a.V, a.W)[eksen]; s = [slice(None)] * 3; s[eksen] = slice(0, -1); t = [slice(None)] * 3; t[eksen] = slice(1, None); return float((w * .5 * (A[tuple(s)] + A[tuple(t)])).sum() / (w.sum() + 1e-6))
def yurut(a, zaman, adim, cekim, gunluk='', once=None):  # zaman: karelerin zamanları; adim(a, dt): bir adım; en çok 2.2 hücre / adım
    K = []; t = 0.; t0 = time.time(); ns = 0
    for f, T in enumerate(zaman):
        while t < T - 1e-6:
            dt = min(2.4 / max(a.enhiz(), .6), 1.2, T - t); dt = T - t if T - t < dt * 1.3 else dt; adim(a, dt); t += dt; ns += 1
        o = cekim(a); K.append(o); q = o if isinstance(o, np.ndarray) else o[0]
        if gunluk and (f % 8 == 0 or f == len(zaman) - 1): print(gunluk, f, 'adım', ns, 'sn', round(time.time() - t0), 'hız', round(a.enhiz(), 2), 'T', round(float(a.Q[..., 0].max()), 2), 'örtü', round(float(q[..., 0].mean()), 3), 'M', round(float((q[..., 1] / np.maximum(q[..., 0], .05)).max()), 2), flush=True)
    return K

def patlama(n=64, kare=48, tohum=3):
    k = n / 64.; a = Akis((n,) * 3, 2, tohum=tohum, sunger=(5 * k, .3)); a.gk = .15; N = 2 * n; c = (.5, .40, .5); d, r = kure(N, [N * q for q in c]); r /= N; g = gurultu3((N,) * 3, N / 5., tohum, -1.3); R = np.random.default_rng(tohum); al = np.zeros((N,) * 3, F)
    dl, rl = kure(n, [n * q for q in c]); u = np.zeros((3, n, n, n), F)
    for i in range(13):  # merkezden savrulan yakıt topakları
        y = R.standard_normal(3); y /= np.linalg.norm(y); y[1] = y[1] * .8 + .18; L = R.uniform(.02, .085); b = R.uniform(.035, .062); q = np.sqrt(sum((d[m] / N - y[m] * L) ** 2 for m in range(3))); al = np.maximum(al, np.clip((b * (1 + .4 * g) - q) * N / 3 + .5, 0, 1)); q = np.sqrt(sum((dl[m] / n - y[m] * L) ** 2 for m in range(3))); h = R.uniform(1.6, 3.4) * k * np.exp(-(q / b) ** 2)
        for m in range(3): u[m] += y[m] * h
    a.Q[..., 0] = al * 1.05; a.Q[..., 1] = al * (1 + .25 * g); a.Q[..., 2] = al * .35; itki(a, u + vek((n,) * 3, n / 5., tohum + 5, -1.2) * .5 * k * np.exp(-(rl / n / .16) ** 2)); a.izdusum()
    ad = lambda a, dt: a.adim(dt, kaldirma=.034 * k, girdap=.30, surtunme=.012, yanma={'tut': .1, 'hiz': .075, 'isi': .75, 'is': 1.3, 'sogu': .020, 'sogu0': .0045, 'sicak': 1., 'gen': 3.6})
    return yurut(a, 128 * (np.arange(kare) / (kare - 1.)) ** 1.7 + .5, ad, lambda a: cek(a, ks=34, kf=20, us=3.6), 'patlama')

def nefes(n=64, kare=32, tohum=11):  # zamanda gelişen fıskiye: x döngülü, pencere alevle birlikte gider. Yandan ve uçtan iki bakış
    k = n / 64.; a = Akis((n,) * 3, 2, ('d', 'a', 'a'), tohum=tohum, sunger=(4 * k, .3)); a.gk = .2; N = 2 * n; y, z = np.meshgrid((np.arange(N) + .5) / N - .5, (np.arange(N) + .5) / N - .5, indexing='ij'); g = gurultu3((N,) * 3, N / 2.5, tohum, -1.1, (True, True, True)); g2 = gurultu3((N,) * 3, N / 7., tohum + 1, -1.2, (True, True, True)); r = np.sqrt(y * y + z * z)[None]
    al = np.clip((.105 * (1 + .30 * g + .22 * g2) - r) * N / 3. + .5, 0, 1); a.Q[..., 0] = al * (1 + .1 * g2); a.Q[..., 1] = al * np.clip(.9 + .5 * g, 0, 2); a.Q[..., 2] = al * .25
    yl, zl = np.meshgrid((np.arange(n) + .5) / n - .5, (np.arange(n) + .5) / n - .5, indexing='ij'); rl = np.sqrt(yl * yl + zl * zl)[None]; p = np.exp(-(rl / .13) ** 4); u = vek((n,) * 3, n / 3., tohum + 7, -1.0, (True,) * 3) * .55 * k * p; u[0] += 2.6 * k * p * (1 + .25 * gurultu3((n,) * 3, n / 2., tohum + 3, -1.4, (True,) * 3)); itki(a, u); a.izdusum()
    def ad(a, dt):
        a.adim(dt, kaldirma=.012 * k, girdap=.32, yanma={'tut': .1, 'hiz': .045, 'isi': .9, 'is': .8, 'sogu': .016, 'sogu0': .003, 'sicak': 1., 'gen': 1.5}); a.kaydir(-orta(a, 0), -orta(a, 1))
    return yurut(a, 78 * np.arange(kare) / (kare - 1.) + 4, ad, lambda a: (cek(a, ks=20, kf=16, us=3.6), cek(a, ks=20, kf=16, us=3.6, eksen='x')), 'nefes')

def yeralevi(n=64, kare=40, tohum=21, gec=8):  # döngülü alev: sürekli yanan yer. Son 'gec' kare başa karışır
    k = n / 64.; ne = (n, n * 5 // 4, n * 3 // 4); a = Akis(ne, 2, ('a', 'ka', 'a'), tohum=tohum, sunger=(5 * k, .3)); a.gk = .15; X, Z = np.meshgrid((np.arange(2 * ne[0]) + .5) / (2 * n) - .5, (np.arange(2 * ne[2]) + .5) / (2 * n) - .375, indexing='ij'); g = gurultu3((2 * ne[0], 2 * ne[2], 256), n / 3., tohum, -1.3); m = 1 - np.sqrt((X / .33) ** 2 + (Z / .23) ** 2)
    say = [0.]
    def ad(a, dt):
        say[0] += dt; q = np.clip((m + .30 * g[:, :, int(say[0] * .55) % 256] - .12) * 4, 0, 1).astype(F)[:, None, :]; h = max(2, int(3 * k)); b = a.Q[:, :h]; b[..., 1] = np.maximum(b[..., 1], q * .95); b[..., 0] = np.maximum(b[..., 0], q * .72)
        a.adim(dt, kaldirma=.052 * k, girdap=.34, yanma={'tut': .1, 'hiz': .050, 'isi': 1.15, 'is': .35, 'sogu': .062, 'sogu0': .010, 'sicak': 1., 'gen': 1.6}); a.Q[..., 2] *= F(np.exp(-.02 * dt))
    K = yurut(a, 95 + 2.1 * np.arange(kare + gec), ad, lambda a: cek(a, ks=8, kf=15, t0=.10, us=3.3), 'yeralevi'); return K

def topak(n=64, kare=40, tohum=31, tur='duman'):  # kabaran duman ya da toz topağı; pencere topakla birlikte yükselir
    k = n / 64.; a = Akis((n,) * 3, 2, tohum=tohum, sunger=(4 * k, .3)); a.gk = .18; N = 2 * n; d, r = kure(N, [N * .5] * 3); r /= N; g = gurultu3((N,) * 3, N / 4., tohum, -1.2); R = np.random.default_rng(tohum); toz = tur == 'toz'; al = np.zeros((N,) * 3, F); dl, rl = kure(n, [n * .5] * 3); u = np.zeros((3, n, n, n), F)
    for i in range(16 if toz else 11):
        y = R.standard_normal(3); y /= np.linalg.norm(y); L = R.uniform(.02, .12 if toz else .13); b = R.uniform(.05, .085); q = np.sqrt(sum((d[m] / N - y[m] * L) ** 2 for m in range(3))); al = np.maximum(al, np.clip((b * (1 + .45 * g) - q) * N / 4 + .5, 0, 1) * R.uniform(.7, 1.1)); q = np.sqrt(sum((dl[m] / n - y[m] * L) ** 2 for m in range(3))); h = (R.uniform(1.4, 3.) if toz else R.uniform(.5, 1.3)) * k * np.exp(-(q / b) ** 2)
        for m in range(3): u[m] += y[m] * h
    a.Q[..., 2] = al; a.Q[..., 0] = al * (.25 if toz else 1.); a.Q[..., 1] = al * (.6 if toz else .25); itki(a, u + vek((n,) * 3, n / 5., tohum + 5, -1.1) * (.55 if toz else .40) * k * np.exp(-(rl / n / .22) ** 2)); a.izdusum()
    def ad(a, dt):
        a.adim(dt, kaldirma=(.004 if toz else .016) * k, girdap=.30, surtunme=.015 if toz else .004, yanma={'tut': .01, 'hiz': .06, 'isi': 0., 'is': 0., 'sogu': 0., 'sogu0': .004, 'sicak': 1., 'gen': 4.2 if toz else 5.}); a.kaydir(0, -orta(a, 1))
    return yurut(a, (110 if toz else 120) * (np.arange(kare) / (kare - 1.)) ** 1.35 + 1, ad, lambda a: cek(a, ks=30, kf=0, us=3.), tur)
