"""Film sahneleri: her işlev bir benzetimi yürütür, kareleri (yükseklik, en, 9) dizileri olarak döndürür. n: hız ızgarasının boyu, ust: ince ızgaranın katı.
Kullanım: atolye/sira.sh $PY atolye/efekt/sahne.py nefes,patlama,yeralevi,duman,toz 64 3   -> ej/efekt/<ad>_64x3.npy ve bakılacak .png"""
import os, sys; os.environ.setdefault('NUMBA_CACHE_DIR', '/tmp/claude-0/s/783266936784/scratchpad/ej/efekt/nb'); sys.dont_write_bytecode = True
import numpy as np, time
from akis import *; from cek import cek, pano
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

def patlama(n=64, kare=48, tohum=3, ust=2):
    k = n / 64.; a = Akis((n,) * 3, ust, tohum=tohum, sunger=(5 * k, .3)); a.gk = .07; N = ust * n; c = (.5, .40, .5); d, r = kure(N, [N * q for q in c]); r /= N; g = gurultu3((N,) * 3, N / 5., tohum, -1.3); R = np.random.default_rng(tohum); al = np.zeros((N,) * 3, F)
    dl, rl = kure(n, [n * q for q in c]); u = np.zeros((3, n, n, n), F)
    for i in range(13):  # merkezden savrulan yakıt topakları
        y = R.standard_normal(3); y /= np.linalg.norm(y); y[1] = y[1] * .8 + .18; L = R.uniform(.02, .085); b = R.uniform(.035, .062); q = np.sqrt(sum((d[m] / N - y[m] * L) ** 2 for m in range(3))); al = np.maximum(al, np.clip((b * (1 + .4 * g) - q) * N / 3 + .5, 0, 1)); q = np.sqrt(sum((dl[m] / n - y[m] * L) ** 2 for m in range(3))); h = R.uniform(1.6, 3.4) * k * np.exp(-(q / b) ** 2)
        for m in range(3): u[m] += y[m] * h
    a.Q[..., 0] = al * 1.05; a.Q[..., 1] = al * (1 + .25 * g); a.Q[..., 2] = al * .35; itki(a, u + (vek((n,) * 3, n / 5., tohum + 5, -1.0) * .8 + vek((n,) * 3, n / 14., tohum + 15, -.8) * .7) * k * np.exp(-(rl / n / .15) ** 2)); a.izdusum()
    ad = lambda a, dt: a.adim(dt, kaldirma=.080 * k, girdap=.34, surtunme=.004, yanma={'tut': .1, 'hiz': .075, 'isi': .80, 'is': 1.3, 'sogu': .017, 'sogu0': .0040, 'sicak': 1., 'gen': 3.4})
    return yurut(a, 92 * (np.arange(kare) / (kare - 1.)) ** 1.6 + 1.5, ad, lambda a: cek(a, ks=40, kf=20, t0=.16, us=3.4, esik=(.06, .34)), 'patlama')

def nefes(n=64, kare=32, tohum=11, ust=2):  # zamanda gelişen fıskiye: x döngülü, pencere alevle birlikte gider. Yandan ve uçtan iki bakış
    k = n / 64.; a = Akis((n,) * 3, ust, ('d', 'a', 'a'), tohum=tohum, sunger=(4 * k, .3)); a.gk = .09; N = ust * n; y, z = np.meshgrid((np.arange(N) + .5) / N - .5, (np.arange(N) + .5) / N - .5, indexing='ij'); g = gurultu3((N,) * 3, N / 2.5, tohum, -1.1, (True, True, True)); g2 = gurultu3((N,) * 3, N / 7., tohum + 1, -1.2, (True, True, True)); r = np.sqrt(y * y + z * z)[None]
    al = np.clip((.105 * (1 + .30 * g + .22 * g2) - r) * N / 3. + .5, 0, 1); a.Q[..., 0] = al * (1 + .1 * g2); a.Q[..., 1] = al * np.clip(.9 + .5 * g, 0, 2); a.Q[..., 2] = al * .25
    yl, zl = np.meshgrid((np.arange(n) + .5) / n - .5, (np.arange(n) + .5) / n - .5, indexing='ij'); rl = np.sqrt(yl * yl + zl * zl)[None]; p = np.exp(-(rl / .13) ** 4); u = vek((n,) * 3, n / 3., tohum + 7, -1.0, (True,) * 3) * .55 * k * p; u[0] += 2.6 * k * p * (1 + .25 * gurultu3((n,) * 3, n / 2., tohum + 3, -1.4, (True,) * 3)); itki(a, u); a.izdusum()
    def ad(a, dt):
        a.adim(dt, kaldirma=.012 * k, girdap=.32, yanma={'tut': .1, 'hiz': .045, 'isi': .9, 'is': .8, 'sogu': .016, 'sogu0': .003, 'sicak': 1., 'gen': 1.5}); a.kaydir(-orta(a, 0), -orta(a, 1))
    return yurut(a, 66 * np.arange(kare) / (kare - 1.) + 5, ad, lambda a: (cek(a, ks=16, kf=16, t0=.18, us=3.4, esik=(.05, .3)), cek(a, ks=14, kf=13, t0=.18, us=3.4, eksen='x', esik=(.05, .3))), 'nefes')

def yeralevi(n=64, kare=40, tohum=21, gec=8, ust=2):  # döngülü alev: sürekli yanan yer. Son 'gec' kare başa karışır
    k = n / 64.; ne = (n, n * 5 // 4, n * 3 // 4); a = Akis(ne, ust, ('a', 'ka', 'a'), tohum=tohum, sunger=(5 * k, .3)); a.gk = .15; X, Z = np.meshgrid((np.arange(ust * ne[0]) + .5) / (ust * n) - .5, (np.arange(ust * ne[2]) + .5) / (ust * n) - .375, indexing='ij'); g = gurultu3((ust * ne[0], ust * ne[2], 256), ust * n / 7., tohum, -1.3); m = 1 - np.sqrt((X / .25) ** 2 + (Z / .19) ** 2)
    say = [0.]
    def ad(a, dt):
        say[0] += dt; q = np.clip((m + .55 * g[:, :, int(say[0] * .7) % 256] - .06) * 5, 0, 1).astype(F)[:, None, :]; h = max(2, int(ust * 1.5 * k)); b = a.Q[:, :h]; b[..., 1] = np.maximum(b[..., 1], q); b[..., 0] = np.maximum(b[..., 0], q * .45); a.V[:, 1:3] += F(.10 * k * dt) * q[ust // 2::ust, :, ust // 2::ust]
        a.adim(dt, kaldirma=.115 * k, girdap=.30, yanma={'tut': .1, 'hiz': .070, 'hava': .92, 'isi': 1.25, 'is': .10, 'sogu': .034, 'sogu0': .006, 'sicak': 1., 'gen': .22}); a.Q[..., 2] *= F(np.exp(-.03 * dt))
    return yurut(a, 85 + 1.45 * np.arange(kare + gec), ad, lambda a: cek(a, ks=1.5, kf=13, t0=.30, t1=.62, us=2.4), 'yeralevi')

def topak(n=64, kare=40, tohum=31, tur='duman', ust=2):  # kabaran duman ya da toz topağı; pencere topakla birlikte yükselir
    k = n / 64.; a = Akis((n,) * 3, ust, tohum=tohum, sunger=(4 * k, .3)); a.gk = .05; N = ust * n; d, r = kure(N, [N * .5] * 3); r /= N; g = gurultu3((N,) * 3, N / 4., tohum, -1.2); R = np.random.default_rng(tohum); toz = tur == 'toz'; al = np.zeros((N,) * 3, F); dl, rl = kure(n, [n * .5] * 3); u = np.zeros((3, n, n, n), F)
    for i in range(16 if toz else 11):
        y = R.standard_normal(3); y /= np.linalg.norm(y); L = R.uniform(.02, .12 if toz else .13); b = R.uniform(.05, .085); q = np.sqrt(sum((d[m] / N - y[m] * L) ** 2 for m in range(3))); al = np.maximum(al, np.clip((b * (1 + .45 * g) - q) * N / 4 + .5, 0, 1) * R.uniform(.7, 1.1)); q = np.sqrt(sum((dl[m] / n - y[m] * L) ** 2 for m in range(3))); h = (R.uniform(1.4, 3.) if toz else R.uniform(.5, 1.3)) * k * np.exp(-(q / b) ** 2)
        for m in range(3): u[m] += y[m] * h
    a.Q[..., 2] = al; a.Q[..., 0] = al * (.25 if toz else 1.); a.Q[..., 1] = al * (.6 if toz else .25); itki(a, u + (vek((n,) * 3, n / 5., tohum + 5, -1.0) * (.8 if toz else .6) + vek((n,) * 3, n / 13., tohum + 15, -.8) * .7) * k * np.exp(-(rl / n / .20) ** 2)); a.izdusum()
    def ad(a, dt):
        a.adim(dt, kaldirma=(.020 if toz else .060) * k, girdap=.34, surtunme=.008 if toz else .003, yanma={'tut': .01, 'hiz': .06, 'isi': 0., 'is': 0., 'sogu': 0., 'sogu0': .004, 'sicak': 1., 'gen': 4.2 if toz else 5.}); a.kaydir(0, -orta(a, 1))
    return yurut(a, (84 if toz else 88) * (np.arange(kare) / (kare - 1.)) ** 1.35 + 1, ad, lambda a: cek(a, ks=46, kf=0, us=3., esik=(.10, .42)), tur)

if __name__ == '__main__':
    import cv2; C = '/tmp/claude-0/s/783266936784/scratchpad/ej/efekt/'; n = int(sys.argv[2]) if len(sys.argv) > 2 else 64; ust = int(sys.argv[3]) if len(sys.argv) > 3 else 2; ek = f'{n}' if ust == 2 else f'{n}x{ust}'
    for q in sys.argv[1].split(','):
        K = topak(n, tur=q, ust=ust) if q in ('duman', 'toz') else {'nefes': nefes, 'patlama': patlama, 'yeralevi': yeralevi}[q](n, ust=ust); L = [(f'{q}_yan', [o[0] for o in K]), (f'{q}_uc', [o[1] for o in K])] if isinstance(K[0], tuple) else [(q, K)]
        for ad, k in L: np.save(f'{C}{ad}_{ek}.npy', np.stack(k).astype('f2')); cv2.imwrite(f'{C}{ad}_{ek}.png', pano(k, 8, is_=.45 if q == 'toz' else .12))
