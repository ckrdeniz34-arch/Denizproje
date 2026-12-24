"""Döşenebilir (kenarı kenarına uyan) dokular. Her katman: renk (sRGB) + yükseklik -> normal + pürüz. Çıktı: zemin_renk.png, zemin_normal.png (üst üste katman şeridi)"""
import numpy as np, sys, time
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
T0 = time.time()
def pnoise(n, f, seed):
    """n x n, kenarda f periyotlu gradyan gürültüsü"""
    r = np.random.default_rng(seed); a = r.random((f, f)) * 2 * np.pi; g = np.stack([np.cos(a), np.sin(a)], -1); t = np.arange(n) / n * f; y, x = np.meshgrid(t, t, indexing='ij'); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); xf, yf = x - xi, y - yi; q = lambda t: t**3 * (t * (t * 6 - 15) + 10); u, v = q(xf), q(yf); d = lambda i, j: (g[(yi + j) % f, (xi + i) % f] * np.stack([xf - i, yf - j], -1)).sum(-1); return ((d(0, 0) * (1 - u) + d(1, 0) * u) * (1 - v) + (d(0, 1) * (1 - u) + d(1, 1) * u) * v) * 1.42
def pfbm(n, f, o, seed, gain=.5, ridge=False):
    s, a, t = 0, 1, 0
    for i in range(o): k = pnoise(n, f * 2**i, seed + i * 7); s = s + ((1 - 2 * abs(k)) if ridge else k) * a; t += a; a *= gain
    return s / t
def warp(img, dx, dy):
    n = img.shape[0]; y, x = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); return img[(y + dy).round().astype(int) % n, (x + dx).round().astype(int) % n]
def voronoi(n, cnt, seed, relax=3, k=2):
    r = np.random.default_rng(seed); p = r.random((cnt, 2)); y, x = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing='ij'); Q = np.stack([y.ravel(), x.ravel()], 1)
    for _ in range(relax): t = cKDTree(p % 1, boxsize=1); s = r.random((cnt * 60, 2)); i = t.query(s)[1]; p = np.stack([np.array([np.angle(np.exp(2j * np.pi * s[i == c, a]).mean()) / (2 * np.pi) % 1 if (i == c).any() else p[c, a] for c in range(cnt)]) for a in (0, 1)], 1)
    d, i = cKDTree(p % 1, boxsize=1).query(Q, k=k); return d.reshape(n, n, k), i.reshape(n, n, k)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); norm = lambda a: (a - a.min()) / (a.max() - a.min()); hx = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
def ramp(t, *c):
    c = np.array([hx(q) for q in c]); x = np.clip(t, 0, 1) * (len(c) - 1); i = np.minimum(x.astype(int), len(c) - 2); f = (x - i)[..., None]; return c[i] * (1 - f) + c[i + 1] * f
def firca(n, adet, boy, en, renkler, seed, yon=None, dagit=.6, taban=None, egri=.25):
    """kısa fırça darbeleri (ot, iğne, yaprak): renk ve yükseklik; kenardan taşan öbür yandan girer"""
    S = 2; N = n * S; r = np.random.default_rng(seed); im = Image.new('RGB', (N, N), tuple((np.array(taban) * 255).astype(int))); hi = Image.new('L', (N, N), 0); d, h = ImageDraw.Draw(im), ImageDraw.Draw(hi)
    for k in range(adet):
        x, y = r.random(2) * N; a = (yon if yon is not None else 0) + r.normal(0, dagit) if yon is not None else r.random() * 2 * np.pi; L = boy * S * r.uniform(.6, 1.3); w = max(1, int(round(en * S * r.uniform(.7, 1.3)))); c = hx(renkler[r.integers(len(renkler))]) * r.uniform(.75, 1.2) * (.55 + .45 * k / adet); c = tuple(int(v) for v in np.clip(c, 0, 1) * 255); z = int(40 + 215 * k / adet); b = a + r.normal(0, egri); p = [(x, y), (x + np.cos(a) * L * .5, y + np.sin(a) * L * .5), (x + np.cos(a) * L * .5 + np.cos(b) * L * .5, y + np.sin(a) * L * .5 + np.sin(b) * L * .5)]
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                q = [(u + ox, v + oy) for u, v in p]
                if max(u for u, v in q) < -9 or min(u for u, v in q) > N + 9 or max(v for u, v in q) < -9 or min(v for u, v in q) > N + 9: continue
                d.line(q, fill=c, width=w); h.line(q, fill=z, width=w)
    f = lambda i: np.asarray(i.resize((n, n), Image.LANCZOS), float) / 255; return f(im), f(hi)
def normal(h, k):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; v = np.stack([-gx, -gy, np.ones_like(h)], -1); return v / np.linalg.norm(v, axis=-1, keepdims=True) * .5 + .5
n = 512; K = []
def kat(ad, c, h, r, kn): K.append((ad, np.clip(c, 0, 1), h, np.clip(r, 0, 1), normal(gaussian_filter(h, .6, mode='wrap'), kn))); print(ad, round(time.time() - T0, 1))
if __name__ == '__main__':
    # 0 ot altı
    f = pfbm(n, 4, 4, 1); c, h = firca(n, 5200, 30, 1.7, ['#4c6a3a', '#5d7d42', '#3c5832', '#6e8a4a', '#54623a', '#7a8450'], 2, taban=hx('#26331f')); c = c * (.82 + .5 * f)[..., None]; kat('ot', c, h * .8 + f * .4, .86 - .1 * h, 3.2)
    # 1 toprak yol
    f = pfbm(n, 3, 6, 11); d, i = voronoi(n, 420, 12, 1); rr = np.random.default_rng(3).random(420); peb = np.clip(1 - d[..., 0] / (.008 + .016 * rr[i[..., 0]] ** 3), 0, 1) * (rr[i[..., 0]] > .45); h = f * .5 + .5 + np.sqrt(peb) * .30; c = ramp(f * .7 + .5, '#4a3a2c', '#6b563f', '#7f694e', '#927d60'); c = c * (1 - .0 * peb[..., None]) + (ramp(rr[i[..., 0]], '#6f6659', '#8d8474', '#a59b88') - c) * (ss(.05, .5, peb))[..., None]; kat('toprak', c, h, .92 - .15 * peb, 5.0)
    # 2 kaya
    w1, w2 = pfbm(n, 3, 4, 21) * 60, pfbm(n, 3, 4, 22) * 60; a = warp(pfbm(n, 4, 6, 23, .55, True), w1, w2); d, i = voronoi(n, 26, 24, 2); cr = ss(.0, .022, warp(d[..., 1] - d[..., 0], w1 * .6, w2 * .6)); b = pfbm(n, 16, 4, 25); h = a * .75 + cr * .35 + b * .18; c = ramp(norm(a) * .8 + b * .25 + .05, '#3f4147', '#5d6068', '#7b7d84', '#9a9a9c') * (.5 + .5 * cr)[..., None]; m = ss(.1, .45, pfbm(n, 5, 4, 26)); c = c * (1 - .35 * m[..., None]) + hx('#4d5a3a') * .35 * m[..., None]; kat('kaya', c, h, .8 - .12 * b, 8.0)
    # 3 orman tabanı
    f = pfbm(n, 4, 5, 31); c, h = firca(n, 3800, 22, 1.3, ['#6b4a2c', '#7d5a35', '#54391f', '#8a6a42', '#3f4a2a', '#5b6236'], 32, taban=hx('#2a2018')); c2, h2 = firca(n, 420, 13, 6, ['#7a4a26', '#5f3a20', '#8f5f30', '#4d5a2c'], 33, taban=(0, 0, 0)); m = ss(.02, .1, h2)[..., None]; c = c * (1 - m) + c2 * m; kat('orman', c * (.8 + .55 * f)[..., None], h * .5 + h2 * .4 + f * .5, .9 - .1 * h, 4.2)
    # 4 kıyı çakılı
    d, i = voronoi(n, 520, 41, 4); rr = np.random.default_rng(5).random((520, 2)); e = d[..., 1] - d[..., 0]; dome = np.sqrt(ss(0, .034, e)); f = pfbm(n, 6, 4, 42); c = ramp(rr[i[..., 0], 0] * .8 + f * .2, '#4a4f55', '#63676a', '#7d7a72', '#8f8678', '#5a5f58') * (.35 + .65 * dome)[..., None]; kat('cakil', c, dome * (.7 + .5 * rr[i[..., 0], 1]) + f * .15, .62 - .2 * dome, 7.0)
    # 5 taş döşeme
    d, i = voronoi(n, 92, 51, 9); rr = np.random.default_rng(6).random((92, 2)); e = d[..., 1] - d[..., 0]; w1 = pfbm(n, 12, 3, 52); dome = ss(.004, .03, e + w1 * .006); f = pfbm(n, 10, 5, 53); c = ramp(rr[i[..., 0], 0] * .7 + f * .35 + .1, '#54555b', '#6a6a6c', '#7f7c78', '#928c82') * (.32 + .68 * dome)[..., None]; g = (1 - dome) * ss(-.1, .3, pfbm(n, 5, 3, 54)); c = c * (1 - .7 * g[..., None]) + hx('#46552f') * .7 * g[..., None]; kat('kaldirim', c, dome * (.8 + .25 * rr[i[..., 0], 1]) + f * .22, .78 - .2 * dome * (f > 0), 7.5)
    R = np.concatenate([np.concatenate([c, (norm(h))[..., None]], -1) for _, c, h, _, _ in K], 0); Nn = np.concatenate([np.stack([q[..., 0], q[..., 1], r], -1) for _, _, _, r, q in K], 0); Image.fromarray((R[..., :3] * 255).astype('u1')).save('dunya/zemin_renk.png'); Image.fromarray((R[..., 3] * 255).astype('u1')).save('dunya/zemin_yuk.png'); Image.fromarray((Nn * 255).astype('u1')).save('dunya/zemin_normal.png'); Image.fromarray(np.concatenate([(np.tile(c, (1, 1, 1)) * 255).astype('u1')[::2, ::2] for _, c, _, _, _ in K], 1)).save('dunya/zemin_on.png'); Image.fromarray(np.concatenate([(q * 255).astype('u1')[::2, ::2] for *_, q in K], 1)).save('dunya/zemin_on2.png'); print('bitti', round(time.time() - T0, 1))
