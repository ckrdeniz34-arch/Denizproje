# arazi kesitleri: maden ve mezarlık çevresinin eş yükselti haritası (benim taslak çizimim)
import numpy as np, sys
from PIL import Image, ImageDraw
d = np.load('dunya/arazi.npz', allow_pickle=True); H, SU, YM = d['H'], d['SU'], d['YOL']; print(dict(d['KOT']))
from scipy.ndimage import map_coordinates
def y(x, z): return float(map_coordinates(H, [[(z + 640) / 1.25 - .5], [(x + 640) / 1.25 - .5]], order=1)[0])
def cek(ad, cx, cz, r, adim, W=900):
    n = W; ax = np.linspace(cx - r, cx + r, n); az = np.linspace(cz - r, cz + r, n); X, Z = np.meshgrid(ax, az); h = map_coordinates(H, [(Z + 640) / 1.25 - .5, (X + 640) / 1.25 - .5], order=1); ym = map_coordinates(YM, [(Z + 640) / 1.25 - .5, (X + 640) / 1.25 - .5], order=1)
    gy, gx = np.gradient(h, 2 * r / n); nn = np.stack([-gx, np.ones_like(gx), -gy], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True); L = np.array([-.4, .6, -.6]); L = L / np.linalg.norm(L); s = np.clip((nn * L).sum(-1), 0, 1); c = np.stack([s * 200 + 40] * 3, -1); c = np.where(ym[..., None] > .5, c * [1, .85, .6], c); k = np.floor(h / adim); e = (np.abs(np.diff(k, axis=0, prepend=k[:1])) + np.abs(np.diff(k, axis=1, prepend=k[:, :1]))) > 0; c[e] = [30, 60, 160]
    im = Image.fromarray(np.clip(c, 0, 255).astype('u1')); dr = ImageDraw.Draw(im); st = 10
    for v in range(int((cx - r) // st * st), int(cx + r) + 1, st):
        p = (v - cx + r) / (2 * r) * n; dr.line([(p, 0), (p, n)], fill=(255, 80, 80) if v % 50 == 0 else (200, 200, 120), width=1); dr.text((p + 2, 2), str(v), fill=(255, 0, 0))
    for v in range(int((cz - r) // st * st), int(cz + r) + 1, st):
        p = (v - cz + r) / (2 * r) * n; dr.line([(0, p), (n, p)], fill=(255, 80, 80) if v % 50 == 0 else (200, 200, 120), width=1); dr.text((2, p + 2), str(v), fill=(255, 0, 0))
    for v in range(int((cx - r) // 20 * 20), int(cx + r) + 1, 20):
        for w in range(int((cz - r) // 20 * 20), int(cz + r) + 1, 20): dr.text(((v - cx + r) / (2 * r) * n + 3, (w - cz + r) / (2 * r) * n + 3), f'{y(v, w):.1f}', fill=(0, 0, 0))
    im.save(ad)
if __name__ == '__main__':
    cek('ts_h_maden.png', 270, 260, 72, 1.0); cek('ts_h_mezar.png', 260, -250, 72, 1.0)
    for n, (a, b) in dict(kamera=(283, 298), tas=(270, 260), rim=(228, 256), zincir=(266, 249)).items(): print(n, a, b, round(y(a, b), 2))
    for n, (a, b) in dict(kamera=(263, -240), tas=(260, -250), cinar=(253, -271), n1=(216, -236), n2=(284, -292), n3=(300, -214), mezar=(316, -268)).items(): print(n, a, b, round(y(a, b), 2))
