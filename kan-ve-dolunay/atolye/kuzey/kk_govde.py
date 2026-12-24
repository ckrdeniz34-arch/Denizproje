_e = [0, 0, 0]
def SAY(ad): n = [M.ucgen(l) for l in R3]; print(f'   {ad:12}', [b - a for a, b in zip(_e, n)]); _e[:] = n
from kopru_kur import kopru, fener, KAP, BAS, KL, KA, doz
P = lambda m, x, z, a=0, h=0: kay(don(m, a), *W(x, z), h)
def pen(x, z, h0, a, w, h, lv=0, **k): X, Y = W(x, z); pencere(X, Y, h0, a, w, h, lv, **k)
def cati(L, en, z0, z1, x=0, y=0, nx=6, ny=3, sacak=.7, kal=.35):
    """beşik çatı: mahya x boyunca, L boy, en: duvardan duvara genişlik; çan eteği hafif"""
    e = en / 2 + sacak; h = z1 - z0; K = [(-e, z0 - sacak * .9)] + [(-e * (1 - t) ** 1.0, z0 - sacak * .9 + (h + sacak * .9) * (t ** 1.12)) for t in np.linspace(0, 1, ny + 1)[1:]]; Y = K + [(-a, b) for a, b in K[::-1][1:]]; V, F = [], []; m = len(Y)
    for i in range(nx + 1): V += [(x + L * i / nx, y + a, b) for a, b in Y]
    F = [(i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1) for i in range(nx) for j in range(m - 1)]; F = F + [f[::-1] for f in F] if kal == 0 else F
    A = Ag(V, F); S = [] # saçak altı ve alın
    for s in (0, 1): j = 0 if s == 0 else m - 1; a, b = Y[j]; q = Ag([(x, y + a, b), (x + L, y + a, b), (x + L, y + a * .9, b), (x, y + a * .9, b)], [(0, 3, 2, 1) if s == 0 else (0, 1, 2, 3)]); S.append(q)
    return topla(A, *S)
def kalkan(en, z0, z1, T=.6):
    """üçgen kalkan duvarı, -y'ye bakar, x -en/2..en/2"""
    e = en / 2; return Ag([(-e, 0, z0), (e, 0, z0), (0, 0, z1), (-e, T, z0), (e, T, z0), (0, T, z1)], [(0, 1, 2), (5, 4, 3), (1, 4, 5, 2), (3, 0, 2, 5)])
# ---- kuleler ---- (dünya x, z, yarıçap, gövde, külah)
kule(-26, -355, 4.8, 26, 13, -12, (0, 180, 60), (-.4, 0), 1, ((.22, 0), (.44, 2), (.62, 0)))         # kapı kulesi, batı
kule(24, -355, 4.9, 31, 15, -12, (0, 180, -60), (.4, .2), 2, ((.24, 0), (.44, 2), (.64, 0)))         # kapı kulesi, doğu
kule(-49, -386, 4.8, 37, 16, -9, (-20, 100, -90), (-.6, .2), 3, ((.30, 0), (.50, 2), (.68, 0)))      # batı
kule(50, -406, 4.6, 33, 15, -9, (0, -90, 90), (.6, 0), 4, ((.34, 0), (.54, 1), (.70, 2)))            # doğu
kule(-33, -440, 4.1, 47, 18, -9, (0, 60, -80), (-.5, .6), 5, ((.34, 0), (.50, 1), (.64, 0), (.74, 2))) # kuzeybatı, ince uzun: terastan bakınca ayın önünde
dis_duvar([(-26, -355), (-40, -366), (-49, -386)]); dis_duvar([(-49, -386), (-51, -404), (-46, -424), (-33, -440)]); dis_duvar([(34, -439), (46, -424), (50, -406)]); dis_duvar([(50, -406), (49, -386), (40, -367), (24, -355)])
SAY('kuleler+sur')
# ---- ulu kule ----
KX, KZ, KE = 30.5, -381.0, 15.0
def ulu():
    X, Y = W(KX, KZ); D8 = lambda r, z, f=.5: np.stack([X + r * np.cos((np.arange(8) + f) / 8 * 2 * PI), Y + r * np.sin((np.arange(8) + f) / 8 * 2 * PI), np.full(8, z)], 1); K = lambda en, z, p: np.concatenate([dik(en, en, p) + [X, Y], np.full((8, 1), z)], 1)
    c8 = 1 / math.cos(PI / 8); sir = lambda a: np.roll(a, -1, 0)
    M.koy(direk(KE, KE, [(-4, 1.6), (0, .9), (1.6, 0), (9.2, 0), (9.3, .35), (9.9, .35), (10.0, 0), (17.2, 0), (17.6, .5), (18.6, .5)], 1.1, False, False, X, Y, 0, 3.4), 'blok', DUV, 0, sert=30); M.koy(direk(KE, KE, [(-4, 1.4), (1.6, 0), (18.4, 0)], 0, False, False, X, Y), 'blok', DUV, 1); M.koy(direk(KE, KE, [(-6, 1), (18.4, 0)], 0, False, False, X, Y), 'blok', DUV, 2)
    # etek çatı: kareden sekizgene
    for lv in R3:
        A = K(KE + 1.6, 18.4, 4.2); B = np.stack([X + 7.3 * c8 * np.cos((np.arange(8) - 2.5) / 8 * 2 * PI), Y + 7.3 * c8 * np.sin((np.arange(8) - 2.5) / 8 * 2 * PI), np.full(8, 23.2)], 1); M.koy(loft([A, B] if lv else [A, A * .55 + B * .45 - [0, 0, .35], B]), 'padavra', CATI, lv, sert=20)
        if lv == 0: M.koy(loft([K(KE + 1.0, 18.3, 4.0), A]), 'blok', SUS, 0)
        # gövde, konsol, galeri
        pr = {0: [(7.0, 22), (6.8, 27), (6.7, 33), (6.6, 38.6)], 1: [(7.0, 22), (6.6, 38.6)], 2: [(7.0, 21), (6.6, 38.6)]}[lv]; M.koy(torna([(r * c8, z) for r, z in pr], 8, X, Y, .5), 'blok', DUV, lv, sert=20)
        ko = {0: [(6.6, 38.6), (7.9, 40.6), (8.0, 41.2), (7.7, 41.3), (7.7, 45.9), (8.3, 46.5), (8.3, 47)], 1: [(6.6, 38.6), (7.9, 40.8), (7.9, 47)], 2: [(6.6, 38.6), (8.0, 41), (8.0, 47)]}[lv]; M.koy(torna([(r * c8, z) for r, z in ko], 8, X, Y, .5), 'blok', DUV, lv, sert=20)
        kulah(X, Y, 47, 8.2 * c8, 20, 8, lv, eg=(.5, -.4), sacak=1.10)
        for i in range(4): # köşe kuleleri
            a = PI / 4 + i * PI / 2 + PI / 8; tx, ty = X + 8.0 * math.cos(a), Y + 8.0 * math.sin(a); sg = {0: 8, 1: 6, 2: 5}[lv]
            M.koy(torna({0: [(.3, 33.5), (1.1, 35.5), (1.7, 38), (1.7, 47.4), (2.0, 48), (2.0, 49.4)], 1: [(.3, 34), (1.7, 38), (1.8, 49.4)], 2: [(1.9, 36), (1.9, 49.4)]}[lv], sg, tx, ty, .5), 'blok', DUV2, lv, sert=50 if lv == 0 else 30); kulah(tx, ty, 49.4, 2.0, 9 + (i % 2) * 1.5, sg, lv, sacak=1.2)
            if lv == 0: q = 1.72 * math.cos(PI / 8); b = 90 + math.degrees(a); pencere(tx + q * math.cos(a), ty + q * math.sin(a), 44, b, .7, 2.0, 0, False)
    for i in range(8): # sekizgen yüz pencereleri
        a = i * PI / 4; b = 90 + math.degrees(a); f = lambda r: (X + r * math.cos(a), Y + r * math.sin(a))
        if i != 7: M.koy(kay(don(kutu(0, 0, 22, 38.8, .8, .8, pah=.2), math.degrees(a)), X + 6.95 * c8 * math.cos(a + PI / 8), Y + 6.95 * c8 * math.sin(a + PI / 8), 0), 'blok', DUV2, 0)
        z = (26.5, 31.5)[i % 2]; pencere(*f(6.78), z, b, 1.3, 4.2, 0); pencere(*f(6.9), z, b, 1.5, 4.2, 1)
        if i in (6, 5, 7, 4): pencere(*f(6.7), z, b, 1.3, 4.0, 2)
        for k in (-1.7, 1.7):
            q = f(7.72); px, py = q[0] - math.sin(a) * k, q[1] + math.cos(a) * k; M.koy(kay(don(cam(1.25, 1.9, 1.1, 2, -.04), b), px, py, 42.2), 'cam', 1, 0, 1.0, 0)
        q = f(7.95); pencere(*q, 42.2, b, 2.2, 2.9, 1); pencere(*f(7.8), 42.4, b, 1.6, 2.6, 2) if i in (6, 5, 7, 4, 3) else None
    for sx in (-1, 1): # köşe payandaları ve sivri başlıkları
        for sy in (-1, 1):
            q = (X + sx * (KE / 2 - .1), Y + sy * (KE / 2 - .1)); M.koy(direk(2.7, 2.7, [(-5, 1.3), (1.4, .45), (9.0, .3), (9.6, .3), (10.2, 0), (19.5, 0), (19.8, .3), (20.6, .3)], .4, False, True, *q, 0, 4), 'blok', DUV2, 0, sert=30); M.koy(direk(2.7, 2.7, [(-5, 1.2), (10, 0), (20.6, .1)], 0, False, True, *q), 'blok', DUV2, 1)
            for lv in (0, 1): M.koy(torna([(1.75, 20.6), (1.1, 22.4), (.05, 27)], 4, *q, .5, uv=False), 'padavra', CATI, lv)
            M.koy(torna([(2.2, 0), (2.0, 20), (.05, 27)], 4, *q, .5, uv=False), 'blok', DUV2, 2)
    # yüz pencereleri: batı (avluya), güney, doğu
    e = KE / 2; w = KX - e
    for dz in (-4.6, 4.6): pen(w - .02, KZ + dz, 3.4, -90, 1.5, 5.0); pen(w - .1, KZ + dz, 3.4, -90, 1.7, 5.0, 1)
    for dz in (-4.4, 0, 4.4): pen(w - .02, KZ + dz, 11.4, -90, 1.5, 4.6); pen(w - .1, KZ + dz, 11.4, -90, 1.7, 4.6, 1); pen(KX + dz, KZ + e + .02, 11.4, 0, 1.5, 4.6); pen(KX + dz, KZ + e + .1, 11.4, 0, 1.7, 4.6, 1); pen(KX + dz, KZ + e + .2, 11.4, 0, 1.4, 4.4, 2) if dz else None
    for dz in (-3.4, 3.4): pen(KX + e + .02, KZ + dz, 9, 90, 1.4, 4.2); pen(KX + e + .1, KZ + dz, 9, 90, 1.5, 4.2, 1); pen(KX + e + .2, KZ + dz, 9, 90, 1.4, 4.2, 2); pen(KX + dz, KZ + e + .02, 3.6, 0, 1.3, 4.0)
    # kapı: iç içe üç kemer, kapalı ahşap kanat, basamaklar
    for k in range(3): M.koy(P(soge(0, 1.7 + k * .42, .7, 3.6, 2.5 + k * .3, 6, .42, .75 - k * .22, 0, True, True), w, KZ, -90), 'blok', SUS if k % 2 == 0 else DUV2, 0)
    M.koy(P(cam(3.4, 2.9, 2.5, 6, -.06, .7), w, KZ, -90), 'tahta', (.75, .55, .55), 0, sert=0); M.koy(P(cam(3.6, 3.0, 2.6, 4, -.12, .6), w, KZ, -90), 'tahta', (.75, .55, .55), 1, sert=0)
    for k in range(3): M.koy(P(kutu(0, -.9 - (2 - k) * .5, 0, .25 + (k + 1) * .16 + .1, 5.6 - k * .6, 1.8 + (2 - k) * 1.0), w, KZ, -90), 'blok', SUS, 0)
    c = M.carp; c.carp_kutu(X, Y, KE + 1.2, KE + 1.2, -6, 18.4); c.carp_silindir(X, Y, 9.2, 18.4, 21); c.carp_silindir(X, Y, 7.4, 18.4, 40.5); c.carp_silindir(X, Y, 8.9, 40.5, 47.2)
    for k in (.72, .46, .22): c.carp_silindir(X + .3, Y - .2, 9.4 * k, 47, 47 + 20 * (1 - k) * .88)
    for i in range(4): a = PI / 4 + i * PI / 2 + PI / 8; c.carp_silindir(X + 8.0 * math.cos(a), Y + 8.0 * math.sin(a), 1.9, 36, 49.6)
ulu(); SAY('ulu')
# ---- doğu: büyük salon ----
def salon():
    x0, x1, zs, zn = 26.0, 41.0, -390.0, -423.0; L = zs - zn; en = x1 - x0; xm = (x0 + x1) / 2; H = 13.5; R = 26.5; n = 5; ad = L / n
    M.koy(P(duvar(L, H, .8, alt=-3, bz=3.4, bx=3.4, arka=False), x0, zn, -90), 'blok', DUV, 0); M.koy(P(duvar(L, H, .8, alt=-3, bz=5, bx=8, arka=False), x1, zs, 90), 'blok', DUV, 0); M.koy(P(duvar(en, H, .8, alt=-3, bz=4, bx=4, arka=False), x1, zn, 180), 'blok', DUV, 0)
    for lv in (1, 2): M.koy(direk(en, L, [(-3, .3), (H, 0)], 0, False, False, *W(xm, (zs + zn) / 2)), 'blok', DUV, lv)
    for lv in R3:
        M.koy(P(cati(L + 1.2, en, H, R, -.6, 0, {0: 6, 1: 1, 2: 1}[lv], {0: 3, 1: 1, 2: 1}[lv], .8), xm, zs + 0, 90), 'padavra', CATI, lv, sert=25)
        M.koy(P(kalkan(en, H - .1, R - .3), xm, zn - .02, 180), 'blok', DUV, lv); M.koy(P(kalkan(en, H - .1, R - .3), xm, zs, 0), 'blok', DUV, lv)
    M.koy(P(kutu(L / 2, -.18, H - .9, H - .15, L, .5, alt=True), x0, zn, -90), 'blok', SUS, 0); M.koy(P(kutu(L / 2, -.12, 1.9, 2.4, L, .4, alt=True), x0, zn, -90), 'blok', DUV2, 0)
    for i in range(n + 1):
        z = zn + i * ad; pr = profil([(0, -3), (0, H + .4), (-.55, H - .4), (-.9, H - 2.6), (-.95, 7.6), (-1.7, 6.2), (-1.8, -3)], 1.1); M.koy(P(pr, x0, z, -90), 'blok', DUV2, 0, sert=30); M.koy(P(profil([(0, -3), (0, H), (-.9, H - 2), (-1.8, -3)], 1.2), x0, z, -90), 'blok', DUV2, 1); M.koy(P(torna([(.75, H - .4), (.70, H + 1.2), (.9, H + 1.3), (.04, H + 4.6)], 4, 0, -.45, .5, uv=False), x0, z, -90), 'blok', SUS, 0); M.koy(P(torna([(.8, H), (.04, H + 4.6)], 4, 0, -.4, .5, uv=False), x0, z, -90), 'blok', SUS, 1)
    for i in range(n):
        z = zn + (i + .5) * ad; pen(x0 - .02, z, 3.0, -90, 2.7, 9.0); pen(x0 - .12, z, 3.0, -90, 2.9, 9.0, 1); M.koy(P(kutu(0, -.12, 3.0, 9.8, .16, .16), x0, z, -90), 'blok', SUS, 0); pen(x1 + .1, z, 5, 90, 1.6, 6.0, 1); pen(x1 + .02, z, 5, 90, 1.6, 6.0, 0, tam=False)
        if i % 2 == 0: pen(x1 + .2, z, 5.5, 90, 1.5, 5.5, 2)
    pen(xm, zn - .02, 4, 180, 3.6, 10); pen(xm, zn - .12, 4, 180, 3.8, 10, 1)
    for i in range(11): z = zs - 1 - i * (L - 2) / 10; M.koy(kay(torna([(.22, R - .3), (.05, R + .9), (.16, R + 1.1), (.01, R + 2.1)], 4, 0, 0, uv=False), *W(xm, z)), 'demir', .8, 0)
    zf = (zs + zn) / 2 - 2; X, Y = W(xm, zf) # mahya kulesi
    for lv in R3: sg = {0: 8, 1: 5, 2: 4}[lv]; M.koy(torna([(1.5, R - 2.2), (1.35, R + 4.5), (1.7, R + 5.2), (1.7, R + 5.6)] if lv == 0 else [(1.5, R - 2), (1.6, R + 5.6)], sg, X, Y, .5), 'blok', DUV2, lv); kulah(X, Y, R + 5.6, 1.7, 9, sg, lv, eg=(.2, 0))
    for a in (0, 90, 180, 270): b = math.radians(a - 90); pencere(X + 1.32 * math.cos(b), Y + 1.32 * math.sin(b), R + 1.6, a, .7, 2.3, 0, False)
    c = M.carp; X, Y = W(xm, (zs + zn) / 2); c.carp_kutu(X, Y, en + .4, L, -4, H); c.carp_rampa(X - en / 4 - .2, Y, L, en / 2 + .4, H - .5, H, R, -90); c.carp_rampa(X + en / 4 + .2, Y, L, en / 2 + .4, H - .5, H, R, 90); c.carp_silindir(*W(xm, zf), 1.6, R - 2, R + 6)
salon(); SAY('salon')
# ---- batı kanadı: kemer altı, üstte pencereler ----
def kanat():
    x0, x1, zs, zn = -24.5, -38.5, -362.0, -398.0; L = zs - zn; en = x0 - x1; xm = (x0 + x1) / 2; H, R, n = 12.4, 22.5, 7; ad = L / n
    M.koy(P(duvar(L, H, .9, [((i + .5) * ad, 1.85, -9, 3.0, 2.5, 8) for i in range(n)], alt=-.6, bz=3.2, bx=3), x0, zs, 90), 'blok', DUV, 0); M.koy(P(duvar(L, H, .9, [((i + .5) * ad, 1.85, -9, 3.0, 2.5, 4) for i in range(n)], alt=-.6, bz=9, bx=9, arka=False), x0, zs, 90), 'blok', DUV, 1)
    M.koy(P(duvar(L, 6.4, .4, alt=-.6, bz=3.2, bx=5, arka=False, tepe=False), x0 - 4.0, zs, 90), 'blok', DUV2, (0, 1)); V = lambda z, t: Ag([(0, .9, z), (L, .9, z), (L, 4.0, z), (0, 4.0, z)], [(0, 1, 2, 3)] if t else [(3, 2, 1, 0)]); M.koy(P(V(6.0, False), x0, zs, 90), 'tahta', .6, (0, 1)); M.koy(P(topla(V(.34, True), Ag([(0, -.5, .34), (L, -.5, .34), (L, .9, .34), (0, .9, .34), (0, -.5, -.3), (L, -.5, -.3)], [(0, 1, 2, 3), (4, 5, 1, 0)])), x0, zs, 90), 'kaldirim', SUS, 0)
    M.koy(P(duvar(L, H, .8, alt=-3, bz=5, bx=9, arka=False), x1, zn, -90), 'blok', DUV, 0); M.koy(P(duvar(en, H, .8, alt=-3, bz=3.6, bx=3.6, arka=False, uc=(False, False)), x1, zs, 0), 'blok', DUV, 0); M.koy(P(duvar(en, H, .8, alt=-3, bz=4, bx=4, arka=False, uc=(False, False)), x0, zn, 180), 'blok', DUV, 0)
    M.koy(topla(P(duvar(L, H, .8, alt=-3, bz=20, bx=40, arka=False), x1, zn, -90), P(duvar(en, H, .8, alt=-3, bz=20, bx=20, arka=False), x1, zs, 0), P(duvar(en, H, .8, alt=-3, bz=20, bx=20, arka=False), x0, zn, 180)), 'blok', DUV, 1); M.koy(direk(en, L, [(-3, .3), (H, 0)], 0, False, False, *W(xm, (zs + zn) / 2)), 'blok', DUV, 2)
    for lv in R3:
        M.koy(P(cati(L + 1.2, en, H, R, -.6, 0, {0: 7, 1: 1, 2: 1}[lv], {0: 3, 1: 1, 2: 1}[lv], .8), xm, zs, 90), 'padavra', CATI, lv, sert=25); M.koy(P(kalkan(en, H - .1, R - .3), xm, zn - .02, 180), 'blok', DUV, lv); M.koy(P(kalkan(en, H - .1, R - .3), xm, zs + .02, 0), 'blok', DUV, lv)
    M.koy(P(topla(kutu(L / 2, -.15, 6.3, 6.9, L, .5, alt=True), kutu(L / 2, -.2, H - .8, H - .1, L, .6, alt=True)), x0, zs, 90), 'blok', SUS, 0)
    for i in range(n + 1):
        z = zs - i * ad; k = max(.5, min(L - .5, i * ad)); M.koy(P(direk(1.0, .9, [(-.6, .18), (1.0, .18), (1.2, 0), (6.3, 0), (6.9, .15), (7.1, -.08), (H + 1.0, -.08), (H + 1.2, .14), (H + 3.6, -.42)], 0, x=k, y=-.2), x0, zs, 90), 'blok', DUV2, 0, sert=30)
        if i < n:
            z = zs - (i + .5) * ad; M.koy(P(soge(0, 1.85, 3.0, 3.0, 2.5, 6, .40, .2, 0, True, False), x0, z, 90), 'blok', SUS, 0); pen(x0 + .02, z, 7.7, 90, 1.5, 3.6); pen(x0 + .1, z, 7.7, 90, 1.7, 3.6, 1); (pen(x0 + .2, z, 7.7, 90, 1.3, 3.4, 2) if i % 2 else None)
            if i % 2 == 0: pen(x0 - 3.98, z, 1.4, 90, 1.3, 3.2, 0, tam=False); pen(x0 - 3.9, z, 1.4, 90, 1.5, 3.2, 1)
            else: M.koy(P(cam(1.9, 2.4, 1.3, 4, -.05, .3), x0 - 3.98, z, 90), 'tahta', (.7, .5, .5), 0, sert=0)
            if i in (1, 3, 5): # çatı pencereleri
                yy = en / 2 - 2.6; zz = H + 1.6; g = lambda m: P(m, x0, z, 90); M.koy(g(topla(kutu(0, 3.0, zz, zz + 2.5, 1.9, 3.4), profil([(1.2, zz + 2.4), (4.8, zz + 2.4), (4.8, zz + 4.2), (1.2, zz + 4.2)], .02))), 'blok', DUV2, 0); M.koy(g(Ag([(-1.25, 1.0, zz + 2.3), (1.25, 1.0, zz + 2.3), (0, 1.0, zz + 4.4), (0, 5.4, zz + 4.4), (-1.25, 4.2, zz + 2.3), (1.25, 4.2, zz + 2.3)], [(0, 1, 2), (1, 5, 3, 2), (4, 0, 2, 3)])), 'padavra', CATI, (0, 1)); pen(x0 - 1.28, z, zz + .5, 90, 1.0, 1.9, 0, tam=False)
    pen(xm - 3, zs + .02, 6.5, 0, 1.3, 3.6); pen(xm + 3, zs + .02, 6.5, 0, 1.3, 3.6); pen(xm, zs + .04, H + .6, 0, 2.0, 4.0); pen(xm, zs + .14, H + .6, 0, 2.2, 4.0, 1); pen(xm, zs + .2, H + .3, 0, 2.0, 4.0, 2); pen(xm - 3, zs + .1, 6.5, 0, 1.5, 3.6, 1); pen(xm + 3, zs + .1, 6.5, 0, 1.5, 3.6, 1)
    for z in (-374, -389): pen(x1 - .02, z, 6, -90, 1.4, 4, 0, tam=False); pen(x1 - .1, z, 6, -90, 1.6, 4, 1); pen(x1 - .2, z, 6, -90, 1.5, 4, 2)
    for z, t in ((-368, 0), (-392, 1)): M.koy(direk(1.5, 1.1, [(H + 4, 0), (R + 1.2, 0), (R + 1.4, .2), (R + 2, .2)], 0, False, True, *W(x1 + 4.2, z)), 'blok', DUV2, (0, 1, 2) if t else (0, 1))
    c = M.carp; X, Y = W((x0 - 4 + x1) / 2, (zs + zn) / 2); c.carp_kutu(X, Y, en - 4, L, -4, H - .4); c.carp_kutu(*W(x0 - 2, (zs + zn) / 2), 4.6, L, 6.0, H)
    for i in range(n + 1): c.carp_kutu(*W(x0 - .45, zs - max(.7, min(L - .7, i * ad))), 1.2, 1.5, -1, 6.2)
    X, Y = W(xm, (zs + zn) / 2); c.carp_rampa(X - en / 4 - .2, Y, L, en / 2 + .4, H - .5, H, R, -90); c.carp_rampa(X + en / 4 + .2, Y, L, en / 2 + .4, H - .5, H, R, 90)
kanat(); SAY('kanat')
exec(open('kuzey/kk_on.py').read()); exec(open('kuzey/kk_taht.py').read())
print('ucgen', M.ucgen(0), M.ucgen(1), M.ucgen(2)); print('centik', M.centik)
BK = [(0, 20, 6), (-15, -20, 3), (12, -25, 4), (0, 40, 30), (-10, -70, 5), (20, -90, 0), (0, -30, 60), (-45, 30, 25), (60, 20, 20), (-80, 0, 10), (0, 100, 10), (-28, -20, 3), (0, -52, 0), (-60, -60, 10)]
for l in R3: denetle(M, l, BK)
M.yaz(((0,), (1,)), ao=12 if TASLAK else 40, uzak=12, zemin=yer, ao_taban=.34); AYL = np.array([-.36, .715, .6]); AYL /= np.linalg.norm(AYL)
ORT = .033
def uzak_boya(PP, NN):
    """siluet: ay alan yüzler öbürleriyle eşit koyulukta (oyun ton çarpanını eksiye indirip siluet yapar), aşağıya doğru sise karışır"""
    d = np.clip((NN @ AYL + .12) / 1.12, 0, 1); d = d * (d * (3 - 2 * d) * .35 + .65); k = ORT / (1.5 * d + ORT); t = np.clip((PP[:, 2] + 34) / 32, 0, 1); yk = 1 - .28 * np.clip((PP[:, 2] - 24) / 40, 0, 1); return (k * yk * (.12 + .88 * t * t * (3 - 2 * t)))[:, None] * np.array([.85, 1.25, .93])  # renk oranı: iki gecede de sisin rengiyle eşit azalsın
M.yaz(((2,),), ao=12 if TASLAK else 40, uzak=14, zemin=yer, ad='kizilkale_uzak', ao_taban=.5, boya=uzak_boya); oyuna('kizilkale', 'kizilkale_uzak')
if 'anahtar' in sys.argv:
    for k, L in M.g[0].items(): print(k, sum(len(m.F) for m in L))
