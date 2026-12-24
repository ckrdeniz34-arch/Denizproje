"""çarpışma denetimi: modelin yukarı bakan yüzeylerinin en yüksek kotu ile çarpışma şekillerinin üst kotunu karşılaştırır. python3 ym_carp.py ad ... -> ym_carp.png (kırmızı: şekil yüzeyin üstünde/havada durur, mavi: şekil altta/gömülür)"""
import sys, json, math, numpy as np
from PIL import Image, ImageDraw
def yukle(ad):
    j = json.load(open(f'cikti/{ad}.json')); b = open(f'cikti/{ad}.bin', 'rb').read(); T = []
    for d in j['lod'][0]: P = np.frombuffer(b, '<u2', d['v'] * 4, d['pos']).reshape(-1, 4)[:, :3] / 65535 * d['olcek'] + np.array(d['min']); I = np.frombuffer(b, '<u2', d['t'] * 3, d['ix']).reshape(-1, 3); T.append(P[I])
    return j, np.concatenate(T)
def yuzey(T, x0, z0, st, nx, nz, ust=1e9):
    H = np.full((nz, nx), -99.0); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); L = np.linalg.norm(n, axis=1) + 1e-12
    for t in T[(n[:, 1] / L > .25)]:
        if t[:, 1].min() > ust: continue
        a = np.floor((t[:, [0, 2]].min(0) - [x0, z0]) / st).astype(int).clip(0); c = np.ceil((t[:, [0, 2]].max(0) - [x0, z0]) / st).astype(int) + 1; X, Z = np.meshgrid(x0 + (np.arange(a[0], min(c[0], nx)) + .5) * st, z0 + (np.arange(a[1], min(c[1], nz)) + .5) * st)
        if not X.size: continue
        A, B, C = t[:, [0, 2]]; d = (B[0] - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (B[1] - A[1])
        if abs(d) < 1e-9: continue
        u = ((X - A[0]) * (C[1] - A[1]) - (C[0] - A[0]) * (Z - A[1])) / d; v = ((B[0] - A[0]) * (Z - A[1]) - (X - A[0]) * (B[1] - A[1])) / d; ok = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6); y = t[0, 1] + u * (t[1, 1] - t[0, 1]) + v * (t[2, 1] - t[0, 1]); S = H[a[1]:a[1] + X.shape[0], a[0]:a[0] + X.shape[1]]; S[ok] = np.maximum(S, np.where(ok, y, -99))[ok]
    return H
def sekil(j, x0, z0, st, nx, nz):
    X, Z = np.meshgrid(x0 + (np.arange(nx) + .5) * st, z0 + (np.arange(nz) + .5) * st); H = np.full((nz, nx), -99.0)
    for o in j['carp']:
        if o.get('at'): continue
        dx, dz = X - o['x'], Z - o['z']
        if o['t'] == 's': ok = dx * dx + dz * dz < o['r'] ** 2; y = o['y1']
        else: c, s = math.cos(o['a']), math.sin(o['a']); lx, lz = dx * c - dz * s, dx * s + dz * c; ok = (abs(lx) <= o['hx']) & (abs(lz) <= o['hz']); y = o['y1'] if o['t'] == 'k' else o['y1'] + (o['y2'] - o['y1']) * np.clip((lz + o['hz']) / (2 * o['hz']), 0, 1)
        H = np.where(ok, np.maximum(H, y), H)
    return H
ims = []
for ad in sys.argv[1:]:
    j, T = yukle(ad); lo, hi = T.reshape(-1, 3).min(0), T.reshape(-1, 3).max(0); st = max(.12, (hi - lo).max() / 560); nx, nz = int((hi[0] - lo[0]) / st) + 2, int((hi[2] - lo[2]) / st) + 2; A = yuzey(T, lo[0], lo[2], st, nx, nz); B = sekil(j, lo[0], lo[2], st, nx, nz); D = B - A; v = (A > .6) & (B > -50); k = (A > .6) & (B < -50); f = (B > .6) & (A < -50)
    print(f'{ad}: üst yüzey hücresi {int((A > .6).sum())}, |fark| ort {abs(D[v]).mean():.2f}, %90 {np.quantile(abs(D[v]), .9):.2f}; şekil >0.35 m yukarıda %{100 * (D[v] > .35).mean():.1f}, >0.35 m aşağıda %{100 * (D[v] < -.35).mean():.1f}; şekilsiz yüzey %{100 * k.sum() / max(1, (A > .6).sum()):.1f}, yüzeysiz şekil {int(f.sum())}')
    g = np.clip(A / max(hi[1], 1), 0, 1); R = np.stack([.25 + .5 * g] * 3, -1); R[A < -50] = .08; e = np.clip(abs(D) / .8, 0, 1)[..., None]; R = np.where((v & (D > .12))[..., None], R * (1 - e) + np.array([1, .15, .1]) * e, R); R = np.where((v & (D < -.12))[..., None], R * (1 - e) + np.array([.1, .4, 1]) * e, R); R[k] = R[k] * .5 + np.array([.1, .5, .1]); R[f] = [1, 1, 0]; im = Image.fromarray((R * 255).astype('u1')); s = 420 / max(im.size); im = im.resize((int(im.width * s), int(im.height * s)), 0); ImageDraw.Draw(im).text((4, 4), ad, fill=(255, 255, 255)); ims.append(im)
W = Image.new('RGB', (sum(i.width + 6 for i in ims), max(i.height for i in ims))); x = 0
for i in ims: W.paste(i, (x, 0)); x += i.width + 6
W.save('ym_carp.png')
