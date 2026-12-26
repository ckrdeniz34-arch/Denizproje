"""Yerleşimlerin çiğnenmiş toprağı: yollar, teker izleri, çamur, çakıl, bostan. veri/arazi_<ad>_iz.png (1024²; R toprak, G çamur ve teker izi, B çakıl). 0.5 m/piksel karolar, dünya eksenlerinde.
Karoların yeri haritalar/<ad>.json 'oyun.iz' içindedir ([x, z, boy m, u, v, resimdeki pay]) ve harita_<ad>.json ile oyuna gider. Çizgiler 'izler' listesinden okunur; evlerin ve kulelerin yeri kale_<ad>.json'dan.
izler: { yer, tur: 'yol' (nokta: [[sag, ileri]...], en, teker), 'alan' (nokta: köşeler, guc, cakil), 'daire' (x, y, r, guc), 'bostan' (x, y, en, boy, yon) }   Kullanım: python iz.py gol"""
import os, sys, time
from ortak import *
from PIL import Image
def dunya(p, sag, ileri): c, s = math.cos(p['yon']), math.sin(p['yon']); return p['x'] + sag * c + ileri * s, p['z'] + sag * s - ileri * c
def egri(N, adim=2.):
    """köşeleri yumuşatılmış yol: noktaların arasından Catmull-Rom"""
    P = np.array([N[0]] + list(N) + [N[-1]], float); o = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]; k = max(2, int(np.linalg.norm(c - b) / adim))
        for t in np.arange(k) / k: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o + [P[-1]])
def yol_uz(X, Z, L):
    """çizgiye uzaklık ve hangi yanında olduğu"""
    D = np.full(X.shape, 1e9, 'f4'); Y = np.zeros(X.shape, 'f4')
    for (ax, az), (bx, bz) in zip(L[:-1], L[1:]):
        ex, ez = bx - ax, bz - az; L2 = ex * ex + ez * ez + 1e-9; t = np.clip(((X - ax) * ex + (Z - az) * ez) / L2, 0, 1); dx, dz = X - ax - ex * t, Z - az - ez * t; q = np.hypot(dx, dz); y = q < D; D[y] = q[y]; Y[y] = (np.sign(dx * ez - dz * ex) * q)[y]
    return D, Y
def cokgen(X, Z, N):
    ic = np.zeros(X.shape, bool); n = len(N); D = np.full(X.shape, 1e9, 'f4')
    for i in range(n):
        (ax, az), (bx, bz) = N[i], N[(i + 1) % n]; ex, ez = bx - ax, bz - az; t = np.clip(((X - ax) * ex + (Z - az) * ez) / (ex * ex + ez * ez + 1e-9), 0, 1); D = np.minimum(D, np.hypot(X - ax - ex * t, Z - az - ez * t)); k = (az > Z) != (bz > Z); ic ^= k & (X < ex * (Z - az) / (ez if abs(ez) > 1e-9 else 1e-9) + ax)
    return np.where(ic, -D, D)
def alan(X, Z, m, yer, kale):
    F = lambda boy, k=3, t=1: fbm(X, Z, boy, k, t); f1, f3, f9, f25 = F(1.6, 2, 1), F(4.2, 3, 2), F(11, 3, 3), F(27, 3, 4); R = np.zeros(X.shape, 'f4'); G = R.copy(); B = R.copy()
    for q in m.get('izler', []):
        p = yer[q['yer']]; ln = [dunya(p, *a) for a in q.get('nokta', [])]
        if q['tur'] == 'yol':
            en = q.get('en', 3.); D, Y = yol_uz(X, Z, egri(ln)); D = D + en * (.30 * f3 + .34 * f9) + .4 * f1; w = smooth(en * .5 + .7, en * .5 - .7, D) * q.get('guc', 1.) * (.78 + .30 * f9); tk = q.get('teker', 0)
            if tk: t = np.exp(-((np.abs(Y + .5 * f9) - tk * .5) / .42) ** 2) * smooth(.7, -.4, f9 * .8 + f3 * .3); w = np.maximum(w * (.62 + .30 * smooth(tk * .25, tk * .5, np.abs(Y))), t * q.get('guc', 1.)); G = np.maximum(G, .85 * t)
            G = np.maximum(G, w * .7 * smooth(.30, .55, f9 + .4 * f25)); B = np.maximum(B, w * q.get('cakil', .3) * smooth(-.2, .4, f3 + .3 * f1)); R = np.maximum(R, w)
        elif q['tur'] == 'alan':
            D = cokgen(X, Z, ln) + 3.2 * f9 + 1.2 * f3; ic = -D; w = smooth(-1., 5., ic) * q.get('guc', .9) * np.clip(.72 + .55 * f9 + .35 * f3 + .3 * f25, .15, 1); ke = smooth(9., 2., ic) * smooth(-1.5, 1., ic); R = np.maximum(R, w * (1 - .55 * ke * smooth(-.2, .3, f3 + .5 * f9))); G = np.maximum(G, w * smooth(.16, .46, f25 * .7 + f9 * .6) * q.get('camur', .8)); B = np.maximum(B, w * q.get('cakil', .5) * smooth(-.25, .35, f9 * .5 + f3 * .6))
        elif q['tur'] == 'daire':
            x, z = dunya(p, q['x'], q['y']); D = np.hypot(X - x, Z - z) + q['r'] * (.75 * f9 + .55 * f25) + 1.3 * f3 + .5 * f1; w = smooth(q['r'], q['r'] * .30, D) * q.get('guc', .9) * np.clip(.80 + .6 * f9 + .3 * f3, .2, 1); R = np.maximum(R, w); G = np.maximum(G, w * smooth(.10, .45, f9) * q.get('camur', .6)); B = np.maximum(B, w * q.get('cakil', .3) * smooth(-.2, .4, f3))
        elif q['tur'] == 'bostan':
            x, z = dunya(p, q['x'], q['y']); t = p['yon'] + q.get('yon', 0); dx, dz = X - x, Z - z; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); w = smooth(.5, -.5, np.maximum(np.abs(U) - q['en'] / 2, np.abs(V) - q['boy'] / 2) + .3 * f3); sira = .5 + .5 * np.sin(U * 2 * math.pi / 1.6 + .5 * f9); R = np.maximum(R * (1 - w), w * (.45 + .5 * sira)); G = np.maximum(G * (1 - w), w * .55 * sira); B *= 1 - w
    # yapıların dibi: eşik, saçak altı
    for ad, k in kale.items():
        if ad not in yer: continue
        for b in k.get('yapilar', []):
            if b.get('sinif') not in ('ev', 'cadir') and b['tur'] not in ('kuyu', 'yigin', 'mangal', 'gozcu', 'degirmen') or b.get('dy', 0) < -1: continue
            x, z = dunya(yer[ad], b['sag'], b['ileri'])
            if x < X.min() - 20 or x > X.max() + 20 or z < Z.min() - 20 or z > Z.max() + 20: continue
            r = dict(ev=8.5, cadir=5.).get(b.get('sinif'), 5.5 if b['tur'] in ('kuyu', 'mangal') else 6.5); D = np.hypot(X - x, Z - z) + r * (.55 * f9 + .35 * f25) + 1.1 * f3 + .4 * f1; w = smooth(r, r * .35, D) * .85 * np.clip(.82 + .5 * f9, .3, 1); R = np.maximum(R, w); G = np.maximum(G, w * .75 * smooth(.05, .4, f9 + .3 * f3)); B = np.maximum(B, w * .25 * smooth(-.1, .4, f3))
    return np.stack([R * (.88 + .24 * f3), G, B], -1).clip(0, 1)
if __name__ == '__main__':
    ad = sys.argv[1]; t0 = time.time(); nb.set_num_threads(2); m = harita(ad); yer = json.load(open(f'{VERI}/harita_{ad}.json'))['yer']; y = f'{VERI}/kale_{ad}.json'; kale = json.load(open(y)) if os.path.exists(y) else {}; N = 1024; im = np.zeros((N, N, 3), 'f4')
    for x, z, boy, u, v, s in m['oyun']['iz']:
        n = round(s * N); c = (np.arange(n, dtype='f4') + .5) / n * boy - boy / 2; X, Z = np.meshgrid(c + x, c + z); a = alan(X, Z, m, yer, kale); k = np.minimum(1, np.minimum(np.arange(n) + .5, n - .5 - np.arange(n)) / (n * .045)); a *= (k[:, None] * k[None])[..., None]; im[round(v * N):round(v * N) + n, round(u * N):round(u * N) + n] = a
    Image.fromarray((im * 255 + .5).astype('u1')).save(f'{CIKTI}/arazi_{ad}_iz.png'); print('iz', im.mean((0, 1)), round(time.time() - t0, 1), 's')
