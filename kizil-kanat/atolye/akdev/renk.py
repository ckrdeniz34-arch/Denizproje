"""Ak Dev'in boyası: noktanın yeri, ince yüzey yönü ve yontu nitelikleri -> doğrusal renk, pürüz, kor payı (çatlak), kar payı. Hem önizleme hem pişirme çağırır."""
from alan import *
# Glacier dağlarının taşları: koyu kiltaşı, boz kireçtaşı, kızıl argillit, yeşilimsi argillit, siyah diyorit (bir kat), açık mermerleşmiş kuşak
PAL = np.array([[.062, .062, .066], [.108, .102, .095], [.082, .072, .063], [.100, .066, .054], [.066, .071, .066], [.150, .140, .126], [.042, .044, .050], [.090, .087, .086]])
AG = np.cumsum(np.array([.22, .20, .15, .07, .08, .08, .08, .12]))
@njit(parallel=True, **J)
def boya(X, N, A, mal, oy, PAL, AG):
    n = len(X); O = np.empty((n, 6), np.float32)
    for i in prange(n):
        x, y, z = X[i, 0], X[i, 1], X[i, 2]; ny = N[i, 1]; kar, ya, ti, bl = A[i, 0], A[i, 1], int(A[i, 2]), A[i, 3]; o = oy[i]; m = mal[i]; k = 0.0; e = 0.0
        g1 = fbm(x * .9, y * .9, z * .9, 301, 4); g2 = fbm(x * 5.1, y * 5.1, z * 5.1, 311, 3)
        if m == 0:
            r = ra(ti, 3, 1, 900); j = 0
            while j < len(AG) - 1 and r > AG[j] / AG[-1]: j += 1
            c0, c1, c2 = PAL[j, 0], PAL[j, 1], PAL[j, 2]; q = (.80 + .42 * bl) * (1 + .30 * g1 + .26 * g2); c0 *= q; c1 *= q; c2 *= q
            t = gec(.10, .55, fbm(x * .35, y * .35, z * .35, 321, 3) + .25 * g2) * .55; c0 = c0 * (1 - t) + .150 * t * q; c1 = c1 * (1 - t) + .098 * t * q; c2 = c2 * (1 - t) + .062 * t * q  # demirli pas
            s = gec(.15, .60, gur(x * 1.5, y * .16, z * 1.5, 331) + .35 * gur(x * 4, y * .3, z * 4, 332)) * (1 - gec(.35, .75, abs(ny))); w = 1 - .50 * s; c0 *= w; c1 *= w; c2 *= w * 1.02  # ıslak akıntı izi
            l = gec(.42, .62, fbm(x * 2.6, y * 2.6, z * 2.6, 341, 3)) * gec(-.1, .5, ny + .3 * g1) * .5; c0 = c0 * (1 - l) + .17 * l; c1 = c1 * (1 - l) + .165 * l; c2 = c2 * (1 - l) + .10 * l  # liken
            p = .86 - .16 * s + .08 * g2; w = .58 + .42 * gec(.10, .70, o); c0 *= w; c1 *= w; c2 *= w
            e = ya; w = 1 - .45 * ya; c0 *= w; c1 *= w; c2 *= w
            u = gec(.42, .74, ny + .20 * g1 + .14 * g2) * gec(.18, .5, o + .2) * (1 - ya); k = max(kar * .98, u * .92)  # çıkıntılara konmuş eski kar
            f = gec(.25, .6, gur(x * .8, y * .8, z * .8, 351) + .4 * g2) * .22 * (1 - gec(.3, .8, o)); c0 = c0 * (1 - f) + .30 * f; c1 = c1 * (1 - f) + .40 * f; c2 = c2 * (1 - f) + .48 * f  # oyuklarda buz
        elif m == 1 or m == 3:
            d = gec(-.5, .7, g1 + .8 * (bl - .5)); c0 = .040 + .15 * d * d; c1 = .100 + .20 * d; c2 = .140 + .22 * d; v = gec(.35, .75, gur(x * 2.3, y * .7, z * 2.3, 361)) * .42 + .40 * ya; c0 = c0 * (1 - v) + .46 * v; c1 = c1 * (1 - v) + .54 * v; c2 = c2 * (1 - v) + .58 * v
            s = gec(.05, .5, fbm(x * .7, y * .7, z * .7, 371, 4)) * (.40 if m == 1 else .50) + (.45 if m == 3 else 0); c0 = c0 * (1 - s) + .070 * s; c1 = c1 * (1 - s) + .080 * s; c2 = c2 * (1 - s) + .086 * s; p = .22 + .22 * v + .10 * g2; w = .55 + .45 * o; c0 *= w; c1 *= w; k = gec(.62, .9, ny + .25 * g1) * .85
        elif m == 5:
            q = (.62 + .55 * bl) * (1 + .25 * g1 + .22 * g2); s = gec(.1, .6, gur(x * 1.5, y * .16, z * 1.5, 331)) * .4; w = (.5 + .5 * gec(.1, .7, o)) * (1 - s) * q; c0 = .215 * w; c1 = .200 * w; c2 = .178 * w; p = .88; k = max(kar * .98, gec(.45, .75, ny + .2 * g1 + .14 * g2) * .9)
        elif m == 4: c0 = .30; c1 = .55; c2 = .72; p = .2; e = 1.0
        else:
            r = gec(-.1, .5, g1 + .6 * g2); c0 = .040 + .115 * r; c1 = .037 + .045 * r; c2 = .036 + .012 * r; p = .46 + .34 * r; w = .4 + .6 * o; c0 *= w; c1 *= w; c2 *= w; k = gec(.70, .95, ny + .2 * g1) * .6
        s0 = .80 + .05 * g1; c0 = c0 * (1 - k) + s0 * .97 * k; c1 = c1 * (1 - k) + s0 * k; c2 = c2 * (1 - k) + (s0 + .035) * k; p = p * (1 - k) + .82 * k
        O[i, 0] = min(max(c0, .004), .95); O[i, 1] = min(max(c1, .004), .95); O[i, 2] = min(max(c2, .004), .95); O[i, 3] = min(max(p, .05), 1.0); O[i, 4] = e; O[i, 5] = k
    return O
