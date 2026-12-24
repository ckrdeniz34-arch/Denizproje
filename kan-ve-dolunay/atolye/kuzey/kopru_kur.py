"""Kale köprüsü parçaları: hem kale_koprusu modeli hem uzak siluet kullanır. Yerel: x köprü boyunca (0 güney burcu .. 80 kale), y kalınlık (-3.6..3.6), z: dünya kotu - 29."""
import math, numpy as np
from kit import *; import arz
KAP, BAS = (31.0, -251.0), (5.545, -322.67); KL = math.hypot(BAS[0] - KAP[0], BAS[1] - KAP[1]); KA = math.atan2(-(BAS[1] - KAP[1]), BAS[0] - KAP[0])  # Blender açısı (x ekseni köprü boyunca)
KT = 7.2; doz = lambda s: 22.0 * s / KL            # döşeme kotu (yerel)
def kyer(s): x, z = KAP[0] + (BAS[0] - KAP[0]) * s / KL, KAP[1] + (BAS[1] - KAP[1]) * s / KL; return float(arz.y(x, z)) - 29
GOZ = 5; AD = KL / GOZ; BOSL = {1: (.5, 5.0), 3: (.5, 5.0)}  # yıkık gözler: (gözdeki yeri, boşluk m)
def kopru(koy, lv, DUV, DUV2, SUS, KOYU):
    """koy(ağ, katman, renk, isik=, sert=)"""
    a, h, w = 5.5, 7.6, AD - 11.0   # yarı açıklık, yükseliş, ayak eni
    for i in range(GOZ):
        s0, s1, sm = i * AD, (i + 1) * AD, (i + .5) * AD; tepe = doz(sm) - 1.5; omz = tepe - h; ust = [(0, doz(s0)), (AD, doz(s1))]; g = BOSL.get(i)
        n = {0: 10, 1: 6, 2: 2}[lv]
        if g and lv < 2: # taç taşı düşmüş göz: iki yarım kemer
            b = g[1] / 2; X, Z = kemer(a, h, n); m0 = AD / 2
            for yan in (0, 1):
                L = m0 - b; k = np.linspace(0, L, 7 if lv == 0 else 4); r = np.random.default_rng(i * 7 + yan)
                P = [(0, omz)] + [(m0 + x, omz + z) for x, z in zip(X, Z) if x < -b - .02]; ze = omz + float(np.interp(-b, X, Z)); P += [(L + .5, ze - .1), (L - .3, ze + .9), (L + .15, doz(sm) - .7), (L - .35, doz(sm) - .02 * AD * 0)]
                zt0, ztL = 0, 0; Q = [(x if yan == 0 else AD - x, z) for x, z in P]; Q = Q[:-1] + [(Q[-1][0], doz(s0 + Q[-1][0]))]; Q.append((0 if yan == 0 else AD, doz(s0 if yan == 0 else s1)))
                Q = Q if yan == 0 else Q[::-1]; pr = Ag(np.array([(s0 + x, yy, z) for yy in (-KT / 2, KT / 2) for x, z in Q]), []); c = len(Q); F = [tuple(range(c)), tuple(range(c, 2 * c))[::-1]] + [((j + 1) % c, j, j + c, (j + 1) % c + c) for j in range(c)]; pr.F = F; koy(pr, 'blok', DUV, sert=30)
        else:
            m = kay(duvar(AD, 99, KT, [(AD / 2, a, -99, omz, h, n)], ust, alt=omz, bz=3.2 if lv < 2 else 30, bx=4 if lv < 2 else 30, tepe=lv == 2, uc=(False, False)), s0, -KT / 2, 0); koy(m, 'blok', DUV, sert=30)
        if lv == 0 and not g:
            for y, yn in ((-KT / 2, 1), (KT / 2, -1)):
                q = soge(AD / 2, a, omz, omz, h, 8, .75, .22, 0, True, False); q = kay(q, s0, -KT / 2) if yn > 0 else kay(don(q, 180), s0 + AD, KT / 2); koy(q, 'blok', SUS, sert=30)
        if i: # ayak
            z0 = min(kyer(s0 - 2), kyer(s0 + 2)) - 2; om = min(doz(s0 - AD / 2), doz(s0 + AD / 2)) - 1.5 - h; ud = max(om, doz(s0 + AD / 2) - 1.5 - h)
            if lv == 0:
                koy(direk(w, KT, [(z0, 1.3), (z0 + (om - z0) * .45, .75), (z0 + (om - z0) * .45 + .8, .45), (om - 1.0, .05), (om - .6, .35), (om, .35), (om + .05, 0), (ud, 0)], .5, False, False, s0, 0, 0, 5), 'blok', DUV, sert=30)
                for yy in (-1, 1): koy(kay(don(profil([(0, z0), (0, doz(s0) - 1.6), (-.5, doz(s0) - 1.9), (-1.5, om - 1), (-1.5, om - 5), (-2.3, om - 6.5), (-3.0, z0)], 1.7), 0 if yy < 0 else 180), s0, yy * KT / 2), 'blok', DUV2, sert=30)
            elif lv == 1: koy(direk(w, KT, [(z0, 1.2), (om, 0), (ud, 0)], 0, False, False, s0), 'blok', DUV, sert=30); [koy(kay(don(profil([(0, z0), (0, doz(s0) - 1.6), (-1.5, om - 3), (-3.0, z0)], 1.7), 0 if yy < 0 else 180), s0, yy * KT / 2), 'blok', DUV2, sert=30) for yy in (-1, 1)]
            else: koy(direk(w, KT, [(max(z0, om - 26), 1.0), (om, 0)], 0, False, False, s0), 'blok', DUV, sert=30)
    # döşeme ve korkuluk
    if lv < 2:
        for i in range(GOZ):
            g = BOSL.get(i); s0 = i * AD; par = [(0, AD)] if not g else [(0, AD / 2 - g[1] / 2 - .1), (AD / 2 + g[1] / 2 + .1, AD)]
            for p, q in par:
                n = max(1, int(round((q - p) / (3.2 if lv == 0 else 8)))); X = [s0 + p + (q - p) * k / n for k in range(n + 1)]; V, F = [], []; Y = (-KT / 2 + .55, -1.2, 1.2, KT / 2 - .55) if lv == 0 else (-KT / 2 + .5, KT / 2 - .5)
                for x in X: V += [(x, y, doz(x) + (.06 if abs(y) < 2 else 0)) for y in Y]
                c = len(Y); F = [(k * c + j, (k + 1) * c + j, (k + 1) * c + j + 1, k * c + j + 1) for k in range(n) for j in range(c - 1)]; koy(Ag(V, F), 'kaldirim', (1.12, 1.05, 1.08), sert=40)
                for yy in (-1, 1):
                    r = np.random.default_rng(i * 31 + int(p) + yy + 5); m = max(1, int(round((q - p) / 4)))
                    for k in range(m):
                        x0, x1 = s0 + p + (q - p) * k / m, s0 + p + (q - p) * (k + 1) / m; kirik = lv == 0 and r.random() < .2; hh = 1.05 if not kirik else .45; y = yy * (KT / 2 - .28)
                        koy(Ag([(x0, y - .28, doz(x0) - .1), (x1, y - .28, doz(x1) - .1), (x1, y + .28, doz(x1) - .1), (x0, y + .28, doz(x0) - .1), (x0, y - .28, doz(x0) + hh), (x1, y - .28, doz(x1) + hh * (1 if not kirik else .55)), (x1, y + .28, doz(x1) + hh * (1 if not kirik else .55)), (x0, y + .28, doz(x0) + hh)], [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), 'blok', SUS if not kirik else DUV, sert=30)
def fener(x, y, z, h=3.6, lv=0):
    """köprü ve teras feneri: taş kaide üstünde demir direk, köşeli cam. (ağ, katman, renk, isik) listesi"""
    if lv == 0: return [(direk(.9, .9, [(z - .2, .1), (z + 1.25, 0), (z + 1.4, .14), (z + 1.55, .14)], .12, x=x, y=y), 'mermer', (.62, .56, .62), 0), (torna([(.13, z + 1.5), (.09, z + h - .9), (.30, z + h - .75), (.12, z + h - .6)], 6, x, y, uv=False), 'demir', (.9, .8, .8), 0), (torna([(.20, z + h - .6), (.34, z + h + .15)], 4, x, y, .5, uv=False), 'cam', 1, 1.0), (torna([(.48, z + h + .12), (.40, z + h + .3), (.10, z + h + .62), (.02, z + h + 1.1)], 4, x, y, .5, True, uv=False), 'demir', (.9, .8, .8), 0)]
    return [(torna([(.40, z), (.40, z + 1.5), (.09, z + 1.6), (.09, z + h - .6)], 4, x, y, .5, uv=False), 'blok', (1, .95, 1), 0), (torna([(.26, z + h - .6), (.40, z + h + .2), (.05, z + h + .8)], 4, x, y, .5, uv=False), 'cam', 1, 1.0)]
