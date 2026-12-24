# kamplar için düz yerler ve yollardaki su geçişleri
import numpy as np, re
from ts_kes import y, H
d = np.load('dunya/arazi.npz', allow_pickle=True); SU, YM = d['SU'], d['YOL']; src = open('dunya/arazi.py').read(); m = re.search(r"YOL = (\{.*?\})\nYM", src, re.S); sp = 0; YOL = eval(m.group(1), dict(sp=[]))
def spline(p, step=2.0):
    p = np.array(p, float); out = []
    for i in range(len(p) - 1):
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]; n = max(2, int(np.hypot(*(c - b)) / step))
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out + [p[-1]])
su = lambda x, z: float(SU[int(np.clip((z + 640) / 1.25, 0, 1023)), int(np.clip((x + 640) / 1.25, 0, 1023))])
R = {k: spline(p) for k, p in YOL.items() if len(p)}; tum = np.concatenate(list(R.values())); top = 0
for k, p in R.items():
    L = np.hypot(*np.diff(p, axis=0).T).sum(); top += L; h = np.array([y(*q) for q in p]); s = np.array([su(*q) for q in p]); ıs = np.where(s > h)[0]; eg = np.abs(np.gradient(h, 2)).max(); print(f'{k:18s} boy {L:5.0f} m  kot {h.min():.1f}..{h.max():.1f} egim {eg:.2f}', 'SUDA:' if len(ıs) else '', [(round(p[i][0]), round(p[i][1]), round(h[i], 1), round(s[i], 1)) for i in ıs[:: max(1, len(ıs) // 4)]])
print('toplam', round(top))
hedef = dict(kopru=(-46, -256), kervan=(272, 30), koygul=(-366, -58), madenkara=(160, 270), golkoy=(-176, 40), kervanmaden=(322, 120), kopruMezar=(118, -276), ulu=(-200, 356), golkervan=(188, 24), koydeg=(-360, 118))
for n, (cx, cz) in hedef.items():
    best = []
    for x in np.arange(cx - 30, cx + 31, 3):
        for z in np.arange(cz - 30, cz + 31, 3):
            dy = np.hypot(tum[:, 0] - x, tum[:, 1] - z).min()
            if dy < 12 or dy > 24: continue
            q = [y(x + r * np.cos(a), z + r * np.sin(a)) for r in (3, 6, 9) for a in np.arange(8) * .785]; c = y(x, z); eg = max(q) - min(q)
            if su(x, z) > c - 1: continue
            best.append((round(eg + .02 * np.hypot(x - cx, z - cz), 2), round(eg, 2), int(x), int(z), round(dy, 1), round(c, 1)))
    print(n, sorted(best)[:3])
