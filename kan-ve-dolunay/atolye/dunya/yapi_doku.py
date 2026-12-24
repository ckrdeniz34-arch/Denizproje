"""Yapı malzemeleri: 16 katman, 512x512, kenarı kenarına döşenir. Sıra bl_lib/statik.py KATMAN ile aynı. Çıktı: yapi_renk.png, yapi_normal.png (x, y, pürüz)"""
import sys; sys.path.insert(0, 'dunya'); import numpy as np, time
from scipy.ndimage import gaussian_filter, distance_transform_edt
from PIL import Image
from doku import pfbm, pnoise, voronoi, ramp, firca, normal, ss, hx, norm, warp
n = 512; T0 = time.time(); K = {}; Y, X = np.meshgrid(np.arange(n), np.arange(n), indexing='ij')
def kat(ad, c, h, r, kn, yum=.6): K[ad] = (np.clip(c, 0, 1), np.clip(r, 0, 1) * np.ones((n, n)), normal(gaussian_filter(h, yum, mode='wrap'), kn))
def sira(satir, adet, seed, derz=3.0, kay=.5, oyna=.35, yuv=4.0):
    """sıralı taş/tuğla: (kenara uzaklık yüksekliği 0..1, taş no, taşın içindeki u, v)"""
    r = np.random.default_rng(seed); hs = np.full(satir, n / satir); ys = np.concatenate([[0], np.cumsum(hs)]); D = np.zeros((n, n)); I = np.zeros((n, n), int); Uu, Vv = np.zeros((n, n)), np.zeros((n, n)); k = 0
    for s in range(satir):
        w = 1 + (r.random(adet) - .5) * 2 * oyna; w = w / w.sum() * n; xs = np.concatenate([[0], np.cumsum(w)]) + (kay * (s % 2) + r.random() * .2) * n / adet; y0, y1 = int(round(ys[s])), int(round(ys[s + 1])); yy = np.arange(y0, y1)
        for a in range(adet):
            x0, x1 = xs[a], xs[a + 1]; xx = np.arange(int(np.floor(x0)), int(np.ceil(x1))); g, h = np.meshgrid(xx, yy); dx = np.minimum(g - x0, x1 - g); dy = np.minimum(h - ys[s], ys[s + 1] - h); q = np.where((dx < yuv * 2) & (dy < yuv * 2), yuv * 2 - np.hypot(np.maximum(yuv * 2 - dx, 0), np.maximum(yuv * 2 - dy, 0)), np.minimum(dx, dy)); v = ss(derz * .5, derz * .5 + yuv, q); ok = q > 0; D[h[ok], g[ok] % n] = v[ok]; I[h[ok], g[ok] % n] = k; Uu[h[ok], g[ok] % n] = ((g - x0) / (x1 - x0))[ok]; Vv[h[ok], g[ok] % n] = ((h - ys[s]) / (ys[s + 1] - ys[s]))[ok]; k += 1
    return D, I, Uu, Vv
f3, f5, f8, f16 = pfbm(n, 3, 5, 301), pfbm(n, 5, 5, 302), pfbm(n, 8, 5, 303), pfbm(n, 16, 4, 304); rv = lambda I, s, k=1: np.random.default_rng(s).random((I.max() + 1, k))[I]
yosun = lambda c, m, k=.6, r='#46552f': c * (1 - k * m[..., None]) + hx(r) * k * m[..., None]
# 0 moloz taş duvar
d, i = voronoi(n, 74, 310, 4); w1, w2 = pfbm(n, 10, 3, 311) * 10, pfbm(n, 10, 3, 312) * 10; e = warp(d[..., 1] - d[..., 0], w1, w2); i = warp(i[..., 0], w1, w2); dm = np.sqrt(ss(.003, .040, e)); q = rv(i, 1, 2); c = ramp(q[..., 0] * .8 + f8 * .35 + .08, '#4d4d50', '#66645f', '#7d786e', '#93897a') * (.30 + .70 * dm)[..., None]; kat('tas', yosun(c, (1 - dm) * ss(0, .3, f5), .5), dm * (.8 + .4 * q[..., 1]) + f16 * .25, .88 - .1 * dm, 8.0)
# 1 kale bloğu
D, I, U, V = sira(4, 3, 320, 3.2, .5, .28, 5); q = rv(I, 2, 2); ch = f8 * .5 + f16 * .4; crk = ss(.03, .0, abs(pfbm(n, 4, 5, 321))) * ss(.1, .3, f3); c = ramp(q[..., 0] * .55 + ch * .35 + .22, '#43444b', '#5a5b63', '#70707a', '#85838a') * (.34 + .66 * D)[..., None] * (1 - .35 * crk)[..., None] * (.86 + .22 * V)[..., None]; kat('blok', yosun(c, ss(.05, .35, f5) * (1 - D * .6), .35), D * (.9 + .15 * q[..., 1]) + ch * .16 - crk * .25, .86 - .08 * D, 9.0)
# 2 sıva
crk = ss(.020, .0, abs(pfbm(n, 3, 6, 330))) * ss(.0, .25, f3); dok = ss(.26, .34, pfbm(n, 4, 5, 331)); D, I, U, V = sira(12, 4, 332, 3, .5, .15, 2.5); br = ramp(rv(I, 3)[..., 0], '#6b3f30', '#7f4c38', '#8c5a44') * (.4 + .6 * D)[..., None]; c = ramp(f3 * .5 + f8 * .25 + .5, '#8f8570', '#aa9f88', '#bfb59d', '#cfc6b0') * (1 - .45 * crk)[..., None]; c = c * (1 - dok[..., None]) + br * dok[..., None]; kat('siva', c, (1 - dok) * .9 + f16 * .10 - crk * .3 + dok * D * .5, .92, 6.0)
# 3 tahta kaplama (dikey)
def ahsap(seed, bant, koyu, acik, derz=3.0):
    r = np.random.default_rng(seed); xs = np.linspace(0, n, bant + 1); b = np.clip(np.searchsorted(xs, X + .5) - 1, 0, bant - 1); ed = np.minimum(X - xs[b], xs[b + 1] - X); D = ss(derz * .4, derz * .4 + 4, ed); of = r.integers(0, n, bant)[b]; g = np.zeros((n, n)); base = pnoise(n, 32, seed) * .5; st = np.stack([pfbm(n, 4, 5, seed + 3)]); yy = (Y + of) % n; ln = pfbm(n, 2, 3, seed + 5)[yy, X] * 26; a = np.sin((X - xs[b]) * .62 + ln + r.random(bant)[b] * 9) * .5 + .5; fine = pfbm(n, 64, 2, seed + 7)[(yy // 9) % n, X]; g = a * .6 + fine * .5; bud = np.zeros((n, n))
    for k in range(bant): cy, cx = r.random() * n, (xs[k] + xs[k + 1]) / 2 + r.normal() * 5; dy = np.minimum(abs(Y - cy), n - abs(Y - cy)); dd = np.hypot((X - cx) / 7, dy / 11); bud = np.maximum(bud, np.exp(-dd ** 2) * (r.random() < .7))
    t = .25 + .45 * g + .3 * (r.random(bant)[b] - .5); return ramp(np.clip(t, 0, 1), *koyu, *acik) * (.35 + .65 * D)[..., None] * (1 - .55 * bud)[..., None], D * .9 + g * .28 - bud * .2
c, h = ahsap(340, 6, ['#33261c', '#4a3828'], ['#604a35', '#766049']); kat('tahta', c, h, .82, 6.0)
# 4 kiriş (yatay damar: u boyunca)
c, h = ahsap(350, 2, ['#241a13', '#34261b'], ['#463425', '#574333'], 2.0); kat('kiris', c.transpose(1, 0, 2), h.T, .78, 6.5)
# 5 kiremit
rows, cols = 7, 10; ry = Y / n * rows; si = np.floor(ry).astype(int); fy = ry - si; cx = X / n * cols + .5 * (si % 2) * 0; ci = np.floor(cx).astype(int) % cols; fx = cx - np.floor(cx); pr = np.sqrt(np.clip(1 - (fx * 2 - 1) ** 2, 0, 1)); q = np.random.default_rng(5).random((rows, cols, 2))[si % rows, ci]; ust = ss(0, .10, fy); h = pr * .75 + fy * .55 + q[..., 1] * .10; c = ramp(q[..., 0] * .7 + f16 * .35 + .15, '#4c221b', '#6b3024', '#86402d', '#98553b') * (.30 + .70 * ss(.0, .5, pr))[..., None] * (.45 + .55 * ust)[..., None]; kat('kiremit', yosun(c, ss(.12, .4, f5) * (1 - pr * .5), .5, '#3c4a2c'), h, .84, 9.0)
# 6 padavra (tahta kiremit)
D, I, U, V = sira(8, 7, 360, 2.4, .5, .4, 2.0); q = rv(I, 6, 2); g = pfbm(n, 48, 2, 361)[(Y // 7), X]; c = ramp(q[..., 0] * .7 + g * .4 + .12, '#2b2724', '#3d3833', '#504a43', '#625a50') * (.35 + .65 * D)[..., None] * (.55 + .45 * ss(0, .35, V))[..., None]; kat('padavra', yosun(c, ss(.1, .4, f5), .35), D * .4 + V * .55 + q[..., 1] * .25 + g * .1, .9, 8.0)
# 7 mermer
v = abs(pfbm(n, 2, 6, 370, .55)); v2 = abs(pfbm(n, 4, 5, 371)); c = ramp(.75 + f3 * .3, '#8d8b88', '#aeaba6', '#c6c3bd') * (1 - .45 * ss(.035, .0, v) - .2 * ss(.02, .0, v2))[..., None]; kat('mermer', c, f16 * .12 - ss(.02, 0, v) * .1, .42 + .2 * ss(.1, .4, f5), 2.5)
# 8 demir
d, i = voronoi(n, 160, 380, 2); dn = ss(.0, .05, d[..., 0]); c = ramp(.4 + f8 * .5 + dn * .2, '#1d1d21', '#2c2c32', '#3e3d43'); pas = ss(.15, .4, f5); kat('demir', c * (1 - .5 * pas[..., None]) + hx('#4a2a1c') * .5 * pas[..., None], dn * .35 + f16 * .2, .46 + .3 * pas, 5.0)
# 9 cam (kurşun çerçeveli, içi ışıklı)
u, w = (X + Y) / n * 6 % 1, (X - Y) / n * 6 % 1; k = np.minimum(np.minimum(u, 1 - u), np.minimum(w, 1 - w)); a = ss(.045, .075, k); q = np.random.default_rng(9).random((12, 12))[np.floor((X + Y) / n * 6).astype(int) % 6, np.floor((X - Y) / n * 6).astype(int) % 6]; c = ramp(q * .6 + f5 * .3 + .25, '#a8541c', '#d98a32', '#f0b860', '#ffe0a0') * a[..., None] + hx('#141012') * (1 - a)[..., None]; kat('cam', c, a * .2 + (1 - a) * .7 + f8 * .06, .25 + .4 * (1 - a), 5.0)
# 10 bez
wv = (np.sin(X * 2 * np.pi / 4) * .5 + np.sin(Y * 2 * np.pi / 4) * .5) * .10; fl = pfbm(n, 3, 2, 390); c = ramp(.55 + fl * .5 + wv, '#6e6a66', '#9a948e', '#bdb6ae'); kat('bez', c, fl * 1.6 + wv, .94, 4.0, .4)
# 11 saz
c, h = firca(n, 5200, 60, 1.6, ['#7d6a42', '#93804f', '#6a5836', '#a8945f', '#55462c'], 400, yon=np.pi / 2, dagit=.10, taban=hx('#3a2f1d'), egri=.05); b = Y / n * 4 % 1; kat('saz', c * (.5 + .5 * ss(0, .3, b))[..., None], h * .8 + b * .5, .95, 4.5)
# 12 kaya
w1, w2 = pfbm(n, 3, 4, 411) * 55, pfbm(n, 3, 4, 412) * 55; a = warp(pfbm(n, 3, 7, 413, .56, True), w1, w2); kt = warp(np.sin((Y / n * 9 + pfbm(n, 2, 3, 414) * 1.4) * 2 * np.pi) * .5 + .5, w1 * .5, w2 * .5); cr = ss(.045, .0, abs(warp(pfbm(n, 4, 5, 415), w1, w2))); h = a * .9 + kt * .22 - cr * .45 + f16 * .12; c = ramp(norm(a) * .75 + kt * .15 + f16 * .2, '#33353b', '#4d4f57', '#686a72', '#85868b') * (1 - .45 * cr)[..., None]; kat('kaya', yosun(c, ss(.1, .45, f5), .3, '#4d5a3a'), h, .85, 9.0)
# 13 kabuk
g = warp(pfbm(n, 8, 4, 421, .55, True)[(Y // 3) % n, X], pfbm(n, 4, 4, 422) * 18, pfbm(n, 3, 3, 423) * 30); c = ramp(norm(g) * .9 + f16 * .2, '#15110e', '#2c231c', '#46382c', '#5c4c3d'); kat('kabuk', yosun(c, ss(.12, .4, f5), .4, '#3f4a2c'), norm(g) * 1.3 + f16 * .15, .93, 8.0)
# 14 kaldırım
d, i = voronoi(n, 60, 430, 9); e = d[..., 1] - d[..., 0]; dm = ss(.004, .030, e + f16 * .006); q = rv(i[..., 0], 14, 2); c = ramp(q[..., 0] * .6 + f8 * .35 + .15, '#4e4f55', '#64646a', '#7a7774', '#8d877e') * (.30 + .70 * dm)[..., None]; kat('kaldirim', yosun(c, (1 - dm) * ss(-.1, .3, f5), .7), dm * (.85 + .2 * q[..., 1]) + f16 * .18, .80 - .15 * dm, 8.0)
# 15 altın işleme
a = np.arctan2(Y - n / 2, X - n / 2); r = np.hypot(X - n / 2, Y - n / 2) / n; s = np.sin(X / n * 2 * np.pi * 4 + np.sin(Y / n * 2 * np.pi * 4) * 1.8) * np.sin(Y / n * 2 * np.pi * 4 + np.sin(X / n * 2 * np.pi * 4) * 1.8); h = ss(-.1, .25, s); c = ramp(h * .7 + f16 * .25 + .15, '#4a3112', '#8a6124', '#c0903c', '#e6c070'); kat('altin', c, h * .9 + f16 * .1, .34 + .2 * (1 - h), 6.0)
AD = ['tas', 'blok', 'siva', 'tahta', 'kiris', 'kiremit', 'padavra', 'mermer', 'demir', 'cam', 'bez', 'saz', 'kaya', 'kabuk', 'kaldirim', 'altin']; u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype('u1')
OUT = '/home/user/Denizproje/kan-ve-dolunay/veri/'; Image.fromarray(np.concatenate([u8(K[a][0]) for a in AD])).save(OUT + 'yapi_renk.png'); Image.fromarray(np.concatenate([u8(np.stack([K[a][2][..., 0], K[a][2][..., 1], K[a][1]], -1)) for a in AD])).save(OUT + 'yapi_normal.png')
g = [np.concatenate([u8(K[a][0])[::2, ::2] for a in AD[i:i + 8]], 1) for i in (0, 8)]; Image.fromarray(np.concatenate(g)).save('dunya/yapi_on.png'); print('yapi dokulari', round(time.time() - T0, 1), 'sn')
