"""bölge çevresinde düz yerler: python3 ym_duz.py x z r0 r1 yarıçap"""
import sys, math, numpy as np
from kd_arazi import y as Y
cx, cz, r0, r1, R = map(float, sys.argv[1:6]); L = []
for x in np.arange(cx - r1, cx + r1 + .1, 3):
    for z in np.arange(cz - r1, cz + r1 + .1, 3):
        d = math.hypot(x - cx, z - cz)
        if not r0 <= d <= r1: continue
        h = [Y(x + math.cos(a) * r, z + math.sin(a) * r) for a in np.arange(12) / 12 * 6.283 for r in (R * .5, R)]; L.append((max(h) - min(h), x, z, d, Y(x, z)))
L.sort(); out = []
for l in L:
    if all(math.hypot(l[1] - o[1], l[2] - o[2]) > 12 for o in out): out.append(l)
    if len(out) >= 22: break
for l in out: print(f'fark {l[0]:.2f}  ({l[1]:.0f},{l[2]:.0f}) uzak {l[3]:.0f} kot {l[4]:.1f}  yön {math.degrees(math.atan2(l[1] - cx, -(l[2] - cz))) % 360:.0f}')
