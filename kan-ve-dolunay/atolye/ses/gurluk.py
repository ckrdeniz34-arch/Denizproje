"""Her sesin algılanan gürlüğü: telefon hoparlöründen, 120 ms pencerede en yüksek K ağırlıklı seviye. ara/gurluk.json yazar"""
import json; from kit import *
x, _ = oku('ara/efekt.wav'); h, _ = oku('ara/hikaye.wav'); O = {}
for ad, y in (('efekt', x), ('hikaye', h)):
    J = json.load(open(f'ara/{ad}.json'))['T']
    for k, v in J.items():
        L = []
        for a, n in v['p']:
            q = sg.resample_poly(y[a:a + n], 3, 2); q = np.concatenate([q, np.zeros(ns(.13))]); t = raf2(telefon(q), SR); d = raf2(q, SR); w = ns(.12); f = lambda z: 10 * np.log10(np.max(np.convolve(z * z, np.ones(w) / w, 'valid')[::64]) + 1e-12); L.append(.7 * f(t) + .3 * f(d))
        O[k] = round(float(np.mean(L)), 1)
json.dump(O, open('ara/gurluk.json', 'w')); s = sorted(O.items(), key=lambda q: q[1]); print(' '.join(f'{k}:{v}' for k, v in s))
