"""Arazi yardımcısı: kot oku, kesit yaz, eşyükselti resmi çiz"""
import numpy as np
from PIL import Image, ImageDraw
Z_ = np.load('dunya/arazi.npz', allow_pickle=True); H, SU, YOL = Z_['H'], Z_['SU'], Z_['YOL']; N = 1024
def y(x, z, A=None):
    A = H if A is None else A; u = (np.asarray(x, float) / 1280 + .5) * N - .5; v = (np.asarray(z, float) / 1280 + .5) * N - .5; i = np.floor(u).astype(int); j = np.floor(v).astype(int); fx, fz = u - i, v - j; c = lambda a: np.clip(a, 0, N - 1)
    return (A[c(j), c(i)] * (1 - fx) + A[c(j), c(i + 1)] * fx) * (1 - fz) + (A[c(j + 1), c(i)] * (1 - fx) + A[c(j + 1), c(i + 1)] * fx) * fz
def resim(x0, x1, z0, z1, out, k=8, adim=2, isaret=()):
    W, Hh = int((x1 - x0) * k), int((z1 - z0) * k); X, Zz = np.meshgrid(x0 + (np.arange(W) + .5) / k, z0 + (np.arange(Hh) + .5) / k); h = y(X, Zz); su = SU[np.clip(((Zz / 1280 + .5) * N).astype(int), 0, N - 1), np.clip(((X / 1280 + .5) * N).astype(int), 0, N - 1)]
    gx = np.gradient(h, axis=1) * k; gz = np.gradient(h, axis=0) * k; n = np.stack([-gx, np.ones_like(gx), -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array([-.4, .7, -.6]); sh = np.clip((n @ (L / np.linalg.norm(L))), 0, 1); c = np.stack([.45 * sh + .2, .5 * sh + .2, .4 * sh + .2], -1); c = np.where((su > h)[..., None], [.15, .3, .5], c); yo = y(X, Zz, YOL); c = np.where((yo > .5)[..., None], c * .5 + np.array([.7, .55, .3]) * .5, c)
    f = np.abs((h / adim + .5) % 1 - .5) * adim / (np.hypot(gx, gz) + 1e-3) * k; c = np.where((f < .7)[..., None], c * .45, c); f = np.abs((h / (adim * 5) + .5) % 1 - .5) * adim * 5 / (np.hypot(gx, gz) + 1e-3) * k; c = np.where((f < 1.2)[..., None], [.9, .85, .3], c)
    im = Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im); g = 10
    for a in np.arange(np.ceil(x0 / g) * g, x1, g): d.line([((a - x0) * k, 0), ((a - x0) * k, Hh)], fill=(255, 255, 255, 60) if a % 50 == 0 else (110, 110, 120)); d.text(((a - x0) * k + 2, 2), str(int(a)), fill=(255, 255, 255))
    for b in np.arange(np.ceil(z0 / g) * g, z1, g): d.line([(0, (b - z0) * k), (W, (b - z0) * k)], fill=(110, 110, 120)); d.text((2, (b - z0) * k + 1), str(int(b)), fill=(255, 255, 255))
    for t in isaret:
        x, z, ad = t[:3]; r = (t[3] if len(t) > 3 else .8) * k; d.ellipse([(x - x0) * k - r, (z - z0) * k - r, (x - x0) * k + r, (z - z0) * k + r], outline=(255, 60, 60), width=2); d.text(((x - x0) * k + 4, (z - z0) * k + 4), ad, fill=(255, 200, 60))
    im.save(out); return im
