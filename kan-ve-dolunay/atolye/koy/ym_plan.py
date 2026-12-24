"""köy planı: kuşbakışı çizim + çatı aralıkları. python3 ym_plan.py -> ym_plan.png"""
import math, json, numpy as np
from PIL import Image, ImageDraw
from kd_arazi import y as Y
S = (-330, 0); D = math.degrees; R = math.radians
def kutup(t, r): return S[0] + r * math.sin(R(t)), S[1] - r * math.cos(R(t))
def bak(x, z, hx=S[0], hz=S[1], ek=0): return math.atan2(hx - x, hz - z) + R(ek)
EV = []
def ev(ad, m, t, r, ek=0, ol=1.0): x, z = kutup(t, r); EV.append([ad, m, round(x, 1), round(z, 1), round(bak(x, z, ek=ek), 3), ol])
def ev2(ad, m, x, z, yon, ol=1.0): EV.append([ad, m, x, z, round(R(yon), 3), ol])
exec(open('ym_plan_veri.py').read())
# model uzayı (x, z=-y): duvar ve çatı dikdörtgenleri, saçak kotu
GOV = dict(ev1=(-4.6, 4.6, -3.4, 4.55), ev2=(-5, 6.15, -3.95, 4.6), ev3=(-4.3, 5.3, -3.2, 4.3)); CAT = dict(ev1=(-5.45, 5.45, -4.25, 4.35), ev2=(-5.9, 5.9, -4.8, 5.5), ev3=(-5.15, 5.15, -4.05, 4.45)); SAC = dict(ev1=6.05, ev2=6.15, ev3=5.15)
def kose(e, q):
    ad, m, x, z, a, o = e; x0, x1, z0, z1 = q[m]; c, s = math.cos(a), math.sin(a); return [(x + (px * c + pz * s) * o, z + (pz * c - px * s) * o) for px, pz in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
K = 9; W, H = 130, 120; ox, oz = -400, -62; P = lambda x, z: ((x - ox) * K, (z - oz) * K)
im = Image.new('RGB', (W * K, H * K), (60, 84, 66)); d = ImageDraw.Draw(im)
for i in range(0, W, 2):
    for j in range(0, H, 2): h = Y(ox + i + 1, oz + j + 1); g = int(max(0, min(1, (h - 16) / 7)) * 90); d.rectangle([*P(ox + i, oz + j), *P(ox + i + 2, oz + j + 2)], fill=(50 + g, 70 + g, 56 + g))
d.ellipse([*P(S[0] - 16, S[1] - 16), *P(S[0] + 16, S[1] + 16)], outline=(255, 255, 255), width=2)
for a in (-8.6, 0, 8.6): t = math.atan2(.30, .92) + R(a); d.line([*P(-327, 10), *P(-327 - math.sin(t) * 60, 10 - math.cos(t) * 60)], fill=(200, 220, 255), width=1)
for a in (-19, 19): t = math.atan2(.30, .92) + R(a); d.line([*P(-327, 10), *P(-327 - math.sin(t) * 60, 10 - math.cos(t) * 60)], fill=(120, 140, 170), width=1)
RN = dict(ev1=(230, 226, 210), ev2=(214, 150, 110), ev3=(120, 86, 60))
for e in EV:
    d.polygon([P(*p) for p in kose(e, CAT)], fill=(150, 66, 48), outline=(40, 10, 10)); d.polygon([P(*p) for p in kose(e, GOV)], fill=RN[e[1]], outline=(0, 0, 0)); x, z, a = e[2:5]; d.line([*P(x, z), *P(x + math.sin(a) * 4.5, z + math.cos(a) * 4.5)], fill=(255, 0, 0), width=2); d.text(P(x - 1.5, z - .7), e[0] + ' ' + e[1], fill=(0, 0, 0))
for (x, z) in NOBET: d.ellipse([*P(x - 5, z - 5), *P(x + 5, z + 5)], outline=(255, 200, 60), width=2)
for (x, z) in DOGUS: d.ellipse([*P(x - 1.5, z - 1.5), *P(x + 1.5, z + 1.5)], fill=(255, 60, 60))
d.rectangle([*P(-341 - 2.8, -32 - 2.8), *P(-341 + 2.8, -32 + 2.8)], fill=(190, 190, 200), outline=(0, 0, 0)); d.ellipse([*P(KUYU[0] - 1.3, KUYU[1] - 1.3), *P(KUYU[0] + 1.3, KUYU[1] + 1.3)], fill=(90, 160, 220)); d.ellipse([*P(-352 - .8, -12 - .8), *P(-352 + .8, -12 + .8)], fill=(60, 40, 20)); d.ellipse([*P(-352 - 6, -12 - 6), *P(-352 + 6, -12 + 6)], outline=(60, 160, 60))
YOLS = {'gol-koy': [(-262, 14), (-300, 4)], 'koy-gul': [(-330, -30), (-352, -100)], 'koy-degirmen': [(-330, 30), (-342, 110)]}
for p in YOLS.values(): d.line([P(*q) for q in p], fill=(240, 220, 140), width=3)
def uzak(a, b): # iki çokgen arası en kısa (nokta örnekleme)
    f = lambda Q: np.concatenate([np.linspace(Q[i], Q[(i + 1) % 4], 40) for i in range(4)]); A, B = f(a), f(b); M = np.linalg.norm(A[:, None] - B[None], axis=2); i, j = np.unravel_index(M.argmin(), M.shape); return M[i, j], A[i], B[j]
print('catilar arasi (yakin ciftler):')
for i in range(len(EV)):
    for j in range(i):
        m, p, q = uzak(kose(EV[i], CAT), kose(EV[j], CAT)); g, _, _ = uzak(kose(EV[i], GOV), kose(EV[j], GOV))
        if m < 9: print(f'  {EV[j][0]}-{EV[i][0]} sacak {m:.1f} govde {g:.1f} orta ({(p[0] + q[0]) / 2:.1f},{(p[1] + q[1]) / 2:.1f})')
for e in EV: r = min(math.dist(p, S) for p in np.concatenate([np.linspace(kose(e, GOV)[i], kose(e, GOV)[(i + 1) % 4], 30) for i in range(4)])); hs = [Y(*p) for p in kose(e, GOV)]; print(f'  {e[0]} {e[1]} ({e[2]},{e[3]}) yon {e[4]} tasa {r:.1f} zemin {min(hs):.1f}..{max(hs):.1f} orta {Y(e[2], e[3]):.1f}')
for k in KALAS: x, z, a, y = k; c, s_ = math.cos(a), math.sin(a); p = [(x + (u * c + v * s_), z + (v * c - u * s_)) for u, v in ((-3.2, -.45), (3.2, -.45), (3.2, .45), (-3.2, .45))]; d.polygon([P(*q) for q in p], fill=(240, 200, 90), outline=(0, 0, 0))
im.save('ym_plan.png')
