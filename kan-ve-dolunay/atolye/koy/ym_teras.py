"""Değirmentepe: eş yükselti boyunca kuru duvarlar ve buğday şeritleri. Çıktı: JS dizileri (x, z, yön) + plan resmi"""
import math, json, numpy as np
from PIL import Image, ImageDraw
from kd_arazi import y as Y
A2 = np.array(Image.open('/home/user/Denizproje/kan-ve-dolunay/veri/arazi2.png')); yolda = lambda x, z: A2[int((z + 640) / 1.25), int((x + 640) / 1.25), 0] / 255
C = (-262, 262); MIL = (-267, 248); SAM = (-290, 284); NOBET = [(-229, 274), (-262, 293), (-279.5, 246)]; DOGUS = [(-241, 296), (-230, 258), (-297, 262), (-246, 232), (-286, 300), (-232, 228), (-286, 265), (-257, 239), (-234, 262)]
def hat(m): # nöbetlerden ve dalga yerlerinden taşa giden doğrulara uzaklık: orada duvar olmaz, düşman düz yürür
    e = 1e9
    for q in NOBET + DOGUS: dx, dz = C[0] - q[0], C[1] - q[1]; u = max(0, min(1, ((m[0] - q[0]) * dx + (m[1] - q[1]) * dz) / (dx * dx + dz * dz))); e = min(e, math.hypot(m[0] - q[0] - u * dx, m[1] - q[1] - u * dz))
    return e
q = np.random.default_rng(3); duvar, bug, yok = [], [], []
uz = lambda p, a, r: math.hypot(p[0] - a[0], p[1] - a[1]) < r
def ybul(phi, h): # merkezden dışarı: kotun h'ye indiği ilk yarıçap
    c, s = math.cos(phi), math.sin(phi); r = 14.0
    while r < 95:
        if Y(C[0] + c * r, C[1] + s * r) < h: return r
        r += .25
    return None
for k, h in enumerate((41.4, 38.2, 35.0, 31.8)): # dört seki
    phi0, phi1 = math.radians(-38 + k * 3), math.radians(118 - k * 4); P = []
    for phi in np.linspace(phi0, phi1, 400):
        r = ybul(phi, h); P.append(None if r is None else (C[0] + math.cos(phi) * r, C[1] + math.sin(phi) * r))
    P = [p for p in P if p]; X = np.array(P); from scipy.ndimage import uniform_filter1d; X = uniform_filter1d(X, 25, axis=0, mode='nearest'); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(X, axis=0).T))]); n = int(d[-1] / 4.0); f = lambda t: np.array([np.interp(t, d, X[:, 0]), np.interp(t, d, X[:, 1])]); bosluk = 0
    for i in range(n):
        a, b = f(i * 4.0), f(i * 4.0 + 4.0); m = (a + b) / 2; t = b - a; yon = math.atan2(-t[1], t[0]); engel = any(yolda(*(a + (b - a) * u)) > .12 for u in (0, .25, .5, .75, 1)) or uz(m, SAM, 11) or any(uz(m, o, 6.5) for o in NOBET) or hat(m) < 4.0 or (q.random() < .16)
        nn = np.array([m[0] - C[0], m[1] - C[1]]); nn /= np.linalg.norm(nn); nr = np.array([t[1], -t[0]]) / np.linalg.norm(t); nr = nr if nr @ nn > 0 else -nr # dışarı (yokuş aşağı)
        if not engel: duvar.append((round(m[0], 1), round(m[1], 1), round(yon, 2)))
        for s_, (off, pay) in enumerate(((-2.4, .95), (-5.0, .90), (-7.6, .60 if k else 0), (2.6, .55))): # duvarın üst yanı: iki üç sıra başak, alt yanı seyrek
            p = m + nr * off + t / 4 * q.uniform(-.5, .5)
            if q.random() > pay or yolda(*p) > .10 or uz(p, SAM, 9.5) or any(uz(p, o, 6) for o in NOBET) or uz(p, C, 17.5) or uz(p, MIL, 8): continue
            if abs(Y(p[0] + nr[0], p[1] + nr[1]) - Y(p[0] - nr[0], p[1] - nr[1])) > 1.1: continue
            bug.append((round(p[0], 1), round(p[1], 1), round(yon + q.uniform(-.12, .12) + (math.pi if q.random() < .5 else 0), 2)))
print('duvar', len(duvar), 'basak', len(bug)); json.dump(dict(duvar=duvar, basak=bug), open('ym_teras.json', 'w'))
K = 7; ox, oz, W, H = -345, 185, 165, 165; P = lambda x, z: ((x - ox) * K, (z - oz) * K); im = Image.new('RGB', (W * K, H * K)); d = ImageDraw.Draw(im)
for i in range(0, W):
    for j in range(0, H): h = Y(ox + i + .5, oz + j + .5); g = max(0, min(1, (h - 20) / 26)); c = (int(40 + 90 * g), int(60 + 110 * g), int(46 + 70 * g)); c = (200, 180, 120) if yolda(ox + i + .5, oz + j + .5) > .3 else c; d.rectangle([*P(ox + i, oz + j), *P(ox + i + 1, oz + j + 1)], fill=c)
def kut(x, z, a, w, h, f): c, s = math.cos(a), math.sin(a); d.polygon([P(x + u * c + v * s, z + v * c - u * s) for u, v in ((-w, -h), (w, -h), (w, h), (-w, h))], fill=f, outline=(30, 30, 30))
for b in bug: kut(*b, 2, 1.3, (230, 190, 90))
for b in duvar: kut(*b, 2, .35, (170, 170, 170))
kut(*SAM, math.radians(151), 6, 3.5, (120, 80, 50)); d.ellipse([*P(MIL[0] - 4.5, MIL[1] - 4.5), *P(MIL[0] + 4.5, MIL[1] + 4.5)], fill=(240, 240, 235)); d.ellipse([*P(C[0] - 16, C[1] - 16), *P(C[0] + 16, C[1] + 16)], outline=(255, 255, 255), width=2)
for o in NOBET: d.ellipse([*P(o[0] - 5, o[1] - 5), *P(o[0] + 5, o[1] + 5)], outline=(255, 160, 40), width=2)
t = math.atan2(.30, .92); d.line([*P(*MIL), *P(MIL[0] + math.sin(t) * 75, MIL[1] + math.cos(t) * 75)], fill=(160, 200, 255), width=2)
im.save('ym_teras.png')
