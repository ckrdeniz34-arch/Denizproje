"""Kervansaray modelleri: kervansaray (surlar, taçkapı, revaklar, fener kulesi, yıkık köşe), kervan_kapi (inen parmaklık), kemer_isik, vagon.  bl/bin/python ym_kervan.py kervansaray ...
Kökeni avlunun ortası (330,-10). Blender: x doğu, y kuzey."""
import sys, time; from ym_ev import *
ST = (1.27, 1.12, .84); ST2 = (1.27, 1.18, .95); ST3 = (1.16, .94, .66); KOYUT = (.98, .80, .58)  # sarı-gri taş, açık söve, sıcak koyu
KIR, LAC, HAR, KRM, SYH, CAM = (1.27, .24, .17), (.30, .42, .82), (1.27, .80, .27), (1.27, 1.2, 1.0), (.28, .20, .18), (.34, .74, .70)
PAL = [KIR, LAC, HAR, KRM, SYH, CAM]
def sivri(a, hs, r, n=6):
    """sivri kemer: sağ üzengiden tepeye, oradan sol üzengiye (x, z) noktaları"""
    c = max((r * r - a * a) / (2 * a), 0); R = a + c; t1 = math.atan2(r, c) if c > 0 else math.pi / 2; sag = [(-c + R * math.cos(t), hs + R * math.sin(t) * (1 if c > 0 else r / a)) for t in np.linspace(0, t1, n + 1)]; return sag + [(-x, z) for x, z in sag[-2::-1]]
def desen(nx, ny, tur, q):
    """kilim deseni (renk numaraları): 0 zikzak kuşaklar, 1 iç içe basamaklı baklavalar (ortası 2x2, artı biçimi çıkmaz), 2 kum saatleri. Kenarda iki renkli bordür"""
    z, b, c, k = [(0, 3, 2, 4), (1, 3, 0, 2), (4, 2, 0, 3), (5, 3, 0, 4), (0, 2, 5, 1)][tur % 5]; M = np.zeros((ny, nx), int); cx = (nx - 1) / 2; R = [z, b, c, z, k, b]
    for j in range(ny):
        for i in range(nx):
            u = abs(i - cx)
            if tur % 3 == 0: M[j, i] = R[int(j + u) // 2 % 4]
            elif tur % 3 == 1: v = abs((j % 8) - 3.5); M[j, i] = R[min(int(u + v + .01) // 2, 5)]
            else: v = abs((j % 6) - 2.5); M[j, i] = c if u < v * 1.3 - .3 else (b if u < v * 1.3 + 1.0 else z)
    M[:, 0] = M[:, -1] = k; M[0] = M[-1] = k; M[1, 1:-1] = M[-2, 1:-1] = b; return M
def kilim(s, w, h, nx, ny, tur=0, sark=0.0, lod='0', ton=1.0, arka=False):
    """xz düzleminde (önü -y) w x h kilim, sol alt köşesi (−w/2, 0). Aynı renk komşular birleşir. sark: ortası sarkık"""
    M = desen(nx, ny, tur, None); xs, zs = np.linspace(-w / 2, w / 2, nx + 1), np.linspace(0, h, ny + 1); P, C = [], []; yb = lambda x: 0.0
    for j in range(ny):
        i = 0
        while i < nx:
            e = i
            while e + 1 < nx and M[j, e + 1] == M[j, i]: e += 1
            q = [(xs[i], 0, zs[j]), (xs[e + 1], 0, zs[j]), (xs[e + 1], 0, zs[j + 1]), (xs[i], 0, zs[j + 1])]; P += [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]; C += [[PAL[M[j, i]]] * 3] * 2; i = e + 1
    C = A(C, float).reshape(-1, 3) * ton; s.ekle(P, 'bez', renk=lambda _: C, lod=lod, uvo=1.6); s.dort((-w / 2, .012, 0), (w / 2, .012, 0), (w / 2, .012, h), (-w / 2, .012, h), 'bez', renk=A(PAL[M[ny // 2, 1]]) * .9 * ton, lod='1', uvo=1.6)
    if arka: s.dort((w / 2, .012, 0), (-w / 2, .012, 0), (-w / 2, .012, h), (w / 2, .012, h), 'bez', renk=(.7, .5, .4), lod=lod, uvo=1.6)
def cizgili(s, a, b, c, d, n, r1, r2, nv=2, alt=True, lod='0', wr=0.0):
    """dörtgen kumaş, a-b kenarına dik n şerit"""
    a, b, c, d = map(lambda q: A(q, float), (a, b, c, d))
    for i in range(n): u, v = i / n, (i + 1) / n; q = (a + (b - a) * u, a + (b - a) * v, d + (c - d) * v, d + (c - d) * u); r = r1 if i % 2 == 0 else r2; s.dort(*q, 'bez', nv=nv, renk=r, uvo=1.6, lod=lod, ruzgar=wr); s.dort(*q[::-1], 'bez', nv=nv, renk=A(r) * .75, uvo=1.6, lod=lod, ruzgar=wr) if alt else None
def minik(s, x, y, z, b=.42, ip=None, lod='0', isik=1.0):
    """küçük kehribar kandil lambası: dört yüzlü"""
    r = b * .30; s.cevir([(r * .6, z), (r, z + b * .55)], 4, 'cam', (x, y, 0), duz=True, isik=isik, lod=lod, uvo=8, a0=45, a1=405); s.cevir([(r * 1.3, z + b * .55), (.0, z + b)], 4, 'demir', (x, y, 0), duz=True, lod=lod, a0=45, a1=405); s.cevir([(0, z - .05), (r * .7, z)], 4, 'demir', (x, y, 0), duz=True, lod='0', a0=45, a1=405) if b > .5 else None
    if ip: s.kiris((x, y, z + b), (x, y, ip), .025, .025, (1, 0, 0), 'demir', uc=False, lod='0', yan='cd')
def lamba(s, x, y, z, g=1.0, r=5.0, pis=.40): s.isikla(x, y, z, r, pis * g, 'a'); p = s.nokta(x, y, z); s.ek.setdefault('isik', []).append([round(float(p[0]), 2), round(float(p[2]), 2), round(float(-p[1]), 2), g])
def kup(s, x, y, r=.38, h=.95, renk=(1.1, .72, .48), yat=False): s.cevir([(r * .45, 0), (r * .95, h * .38), (r, h * .58), (r * .55, h * .86), (r * .62, h)], 7, 'kiremit', (x, y, 0), yum=(1, 2, 3), renk=renk, uvo=9, lod='0'); s.cevir([(r * .52, h * .93), (0, h * .93)], 7, 'demir', (x, y, 0), lod='0')
def sandik(s, x, y, z, w, d, h, don=0, lod='0'):
    with s.yer(x, y, z, don): s.kutu(-w / 2, w / 2, -d / 2, d / 2, 0, h, 'tahta', yuz='xXyYZ', renk=(1.27, 1.15, 1.0), lod=lod); [s.cita(a, 0, a, h, .09, .03, y=-d / 2, renk=AHS2, lod='0', yalin=True) for a in (-w / 2 + .06, w / 2 - .06)]; s.cita(-w / 2, h * .5, w / 2, h * .5, .09, .03, y=-d / 2, renk=AHS2, lod='0', yalin=True)
def torba(s, x, y, z, r, t=0, renk=(1.2, 1.08, .86), lod='0'): s.tas_(x, y, z + r * .72, (r, r * .8, r * .95), 'bez', bas=.95, tohum=t + 1, n=10, yumusak=True, renk=renk, lod=lod)
def yildiz(s, x, z, r, y, renk=(.34, .78, .74), lod='0'):
    """düz geometrik sekiz köşe yıldız: taş yüzüne kakılmış firuze sır, ortasında küçük taş göbek"""
    p = [((x + math.sin(a) * (r if i % 2 == 0 else r * .58)), (z + math.cos(a) * (r if i % 2 == 0 else r * .58))) for i, a in enumerate(np.arange(16) / 16 * 2 * math.pi)]; m = (x, y - .03, z)
    F = [[m, (*[p[i][0]], y - .03, p[i][1]), (p[(i + 1) % 16][0], y - .03, p[(i + 1) % 16][1])] for i in range(16)]; F = [f if np.cross(A(f[1]) - A(f[0]), A(f[2]) - A(f[0]))[1] < 0 else [f[0], f[2], f[1]] for f in F]; s.ekle(F, 'bez', renk=renk, lod=lod); q = r * .30; s.ekle([[(x, y - .045, z + q), (x - q, y - .045, z), (x, y - .045, z - q)], [(x, y - .045, z + q), (x, y - .045, z - q), (x + q, y - .045, z)]], 'blok', renk=ST2, lod=lod)
B, KA, HS, TE = 5.4, 2.05, 2.7, 5.9   # revak: açıklık adımı, kemer yarı eni, üzengi, teras kotu
def revak(s, n, icler, kal=.9, der=5.0, uc=(True, True)):
    """n gözlü sivri kemerli revak. Önü y=0 düzleminde, -y'ye bakar; derinliği +y"""
    L = n * B / 2; rk = lambda V: A(ST)[None] * (.80 + .20 * np.clip(V[:, 2:3] / 2.5, 0, 1))
    for i in range(n):
        xc = -L + B * (i + .5)
        with s.yer(xc, 0, 0, 0):
            for lod, m in (('0', 5), ('1', 2)):
                K = sivri(KA, HS, 2.35, m); dis = [(-B / 2, 0), (-KA, 0)] + K[::-1] + [(KA, 0), (B / 2, 0), (B / 2, TE - .1), (0, TE - .1), (-B / 2, TE - .1)]
                s.cek(dis, 0, kal, 'blok', arka=True, yan=False, renk=rk, lod=lod)
                kn = [(KA, 0)] + K + [(-KA, 0)]
                for (x0, z0), (x1, z1) in zip(kn[:-1], kn[1:]): s.dort((x0, kal, z0), (x0, 0, z0), (x1, 0, z1), (x1, kal, z1), 'blok', renk=A(ST3) * (.9 if z0 > 1 else .8), lod=lod)
            K = sivri(KA, HS, 2.35, 5); K2 = sivri(KA + .42, HS, 2.35 + .52, 5)
            for j in range(len(K) - 1): s.dort((K2[j][0], -.05, K2[j][1]), (K2[j + 1][0], -.05, K2[j + 1][1]), (K[j + 1][0], -.05, K[j + 1][1]), (K[j][0], -.05, K[j][1]), 'blok', renk=ST2 if j % 2 else ST3, lod='0') if False else s.dort((K[j][0], -.045, K[j][1]), (K2[j][0], -.045, K2[j][1]), (K2[j + 1][0], -.045, K2[j + 1][1]), (K[j + 1][0], -.045, K[j + 1][1]), 'blok', renk=ST2 if j % 2 else KOYUT, lod='0')
            icler(s, i)
            s.dort((-B / 2, 4.9, .3), (B / 2, 4.9, .3), (B / 2, 4.9, 5.3), (-B / 2, 4.9, 5.3), 'tas', renk=(1.1, .95, .72), lod='1') if False else None
    for i in range(n + 1): # ayak dipleri ve yastıklar
        x = -L + B * i; w = (B / 2 - KA); a, b_ = (x - w if i else x), (x + w if i < n else x); s.kutu(a - .08, b_ + .08, -.10, kal + .08, -.6, .42, 'blok', yuz='xXyYZ', renk=ST2); s.kutu(a - .07, b_ + .07, -.09, kal + .07, HS - .12, HS + .12, 'blok', yuz='xXyYzZ', renk=ST2, lod='0'); s.carp_kutu((a + b_) / 2, kal / 2, b_ - a + .1, kal + .1, -.6, TE)
    s.kutu(-L, L, -.24, kal, TE - .18, TE + .02, 'blok', yuz='xXyz', renk=ST2); s.dort((-L, -.24, TE + .02), (L, -.24, TE + .02), (L, der, TE + .02), (-L, der, TE + .02), 'kaldirim', bol=4.5, renk=(1.27, 1.15, .95)); s.dort((L, kal, TE - .5), (-L, kal, TE - .5), (-L, der, TE - .5), (L, der, TE - .5), 'tahta', bol=5, renk=(1.2, 1.05, .9))
    for i in range(int(2 * L / 1.8)): x = -L + .9 + i * 1.8; s.kiris((x, kal, TE - .6), (x, der, TE - .6), .20, .22, yan='acd', uc=False, renk=AHS2, lod='0')
    s.dort((-L, .0, .30), (L, .0, .30), (L, der, .30), (-L, der, .30), 'kaldirim', bol=5, renk=(1.2, 1.1, .92)); s.dort((-L, 0, -.3), (L, 0, -.3), (L, 0, .30), (-L, 0, .30), 'blok', renk=ST2); s.carp_kutu(0, der / 2, 2 * L, der, -.4, .30); s.carp_kutu(0, der / 2, 2 * L, der, TE - .55, TE + .02)
def ic(s, tur, i):
    """revak gözünün içi (göz ortası x=0, y .9..5): yolcuların bıraktıkları"""
    zt = .30
    if tur == 'kilim': # duvarda asılı kilim, önünde minder
        with s.yer(0, 4.86, 1.35, 0): kilim(s, 2.3, 3.0, 10, 14, i)
        s.kutu(-1.35, 1.35, 3.9, 4.75, zt, zt + .28, 'bez', yuz='xXyZ', renk=PAL[i % 3], uvo=1.6, lod='0'); [torba(s, x, 4.55, zt + .2, .27, t, PAL[(i + t) % 4]) for t, x in enumerate((-1.0, 0, 1.0))]; minik(s, 0, 2.6, 3.5, .6, 5.35); lamba(s, 0, 2.4, 3.4)
    elif tur == 'perde': # gözü yarı kapatan çizgili kumaş
        for sg in (-1, 1): a = (sg * (KA + .1), .55, 4.35); b = (sg * .25, .6, 4.55); c = (sg * 1.15, .75, .35); d = (sg * (KA + .1), .6, .35); q = (d, c, b, a) if sg < 0 else (c, d, a, b); cizgili(s, *q, 5, PAL[(i * 2) % 6], KRM, nv=3, wr=lambda V: np.clip((3.6 - V[:, 2]) / 3.4, 0, 1) * .35)
        s.kiris((-KA - .2, .55, 4.5), (KA + .2, .55, 4.5), .07, .07, renk=AHS2, lod='0'); minik(s, .0, 2.9, 2.6, .5, 5.35); lamba(s, 0, 2.4, 2.8, .8)
    elif tur == 'yuk': # çuval, sandık, küp
        sandik(s, -1.2, 3.6, zt, 1.1, .8, .8, 8); sandik(s, -1.05, 3.65, zt + .8, .8, .65, .6, -12); [torba(s, x, y, zt + dz, r, t) for t, (x, y, dz, r) in enumerate(((.5, 3.9, 0, .48), (1.35, 3.7, 0, .44), (.95, 3.1, 0, .42), (.95, 3.75, .62, .40)))]; kup_yer = [(-.1, 2.6, .34, .9), (-1.75, 2.5, .30, .8)]
        for x, y, r, h in kup_yer:
            with s.yer(0, 0, zt, 0): kup(s, x, y, r, h)
    elif tur == 'oda': # örme duvarlı oda: kapı ve ışıklı pencere
        with s.yer(0, 1.25, 0, 0): s.dort((-KA - .1, 0, .3), (KA + .1, 0, .3), (KA + .1, 0, 5.2), (-KA - .1, 0, 5.2), 'siva', renk=(1.2, 1.05, .82), nu=2, nv=2); s.kutu(-1.35, -.25, -.09, 0, .3, 2.45, 'bez', yuz='xXyZ', renk=[YESIL, KOK, CIVIT][i % 3]); s.cita(-.8, .35, -.8, 2.4, .05, .11, renk=KOYU, lod='0', yalin=True); s.cita(-1.42, .3, -1.42, 2.5, .14, .12, renk=AHS2, lod='0'); s.cita(-.18, .3, -.18, 2.5, .14, .12, renk=AHS2, lod='0'); s.cita(-1.5, 2.52, -.1, 2.52, .17, .14, renk=AHS2); pencere(s, .95, 1.25, .95, 1.2, isik=1, kep=None, kay=i, dog=AHS2); pencere(s, 0, 3.25, .7, .8, isik=1 if i % 2 else 0, kep=None, kay=i + 1, dog=AHS2, denizlik=False, ince=True)
        s.carp_kutu(0, 1.6, 2 * KA, .7, .3, 5.2)
    elif tur == 'yatak': # serili döşekler: biri hâlâ kabarık
        for x, r in ((-1.1, KIR), (.9, LAC)): s.kutu(x - .55, x + .55, 2.5, 4.6, zt, zt + .16, 'bez', yuz='xXyZ', renk=KRM, uvo=1.6, lod='0'); s.tas_(x, 3.3, zt + .16, (.58, 1.0, .22), 'bez', bas=.8, tohum=i + 3, n=14, yumusak=True, renk=r, uvo=1.6, lod='0'); s.kutu(x - .4, x + .4, 4.2, 4.6, zt + .16, zt + .34, 'bez', yuz='xXyZ', renk=KRM, uvo=1.6, lod='0')
        with s.yer(M=T(0, 1.2, zt + .012) @ Rx(-90)): kilim(s, 2.6, 1.2, 12, 6, i + 1)
        minik(s, -.1, 4.2, 2.2, .5, 5.35); lamba(s, 0, 3.4, 2.4, .7)
    elif tur == 'ambar': # karanlık göz: iri küpler
        with s.yer(0, 0, zt, 0): [kup(s, x, y, r, h) for x, y, r, h in ((-1.3, 4.1, .52, 1.5), (-.2, 4.25, .50, 1.4), (.95, 4.1, .54, 1.55), (1.65, 3.1, .36, 1.0))]
        s.kiris((-1.9, 4.6, 2.9), (1.9, 4.6, 2.9), .08, .08, renk=AHS2, lod='0'); [torba(s, x, 4.55, 2.35, .16, int(x * 3) + 9, (1.27, .4, .2)) for x in (-1.2, -.6, 0, .7, 1.3)]
def sur_yuz(s, x0, x1, y, z1=8.3, yat=.28, ic_kal=3.2, mazgal=True, bas=None, ek=(0, 0)):
    """dış sur parçası (yüzü y'de, -y'ye bakar): dış yüz, korkuluk, seyirdim yolu, avlu yüzü"""
    rk = lambda V: A(ST)[None] * (.66 + .34 * np.clip((V[:, 2:3] + .3) / 3.2, 0, 1)) * (1 + .05 * np.sin(V[:, 0:1] * .7 + V[:, 1:2] * .9)); s.dort((x0, y - yat, -3), (x1, y - yat, -3), (x1, y - yat * .8, 0), (x0, y - yat * .8, 0), 'blok', bol=8, renk=rk); s.dort((x0, y - yat * .8, 0), (x1, y - yat * .8, 0), (x1, y, z1), (x0, y, z1), 'blok', bol=2.9, renk=rk, lod='0'); s.dort((x0, y - yat * .8, 0), (x1, y - yat * .8, 0), (x1, y, z1), (x0, y, z1), 'blok', bol=7, renk=rk, lod='1')
    D, a, b = 1.5, 1.7, 2.75; s.dort((x0, y - D - .12, -3), (x1, y - D - .12, -3), (x1, y - D, a), (x0, y - D, a), 'tas', nu=max(1, round((x1 - x0) / 5)), nv=2, renk=lambda V: A((1.2, 1.06, .82))[None] * (.72 + .28 * np.clip(V[:, 2:3] + .2, 0, 1))); s.dort((x0, y - D, a), (x1, y - D, a), (x1, y - .02, b), (x0, y - .02, b), 'blok', nu=max(1, round((x1 - x0) / 5)), renk=A(ST) * .95)
    for x, sg in ((x0, -1), (x1, 1)): q = [(x, y - D - .12, -3), (x, y, -3), (x, y - .02, b), (x, y - D, a)]; s.dort(*(q if sg > 0 else q[::-1]), 'tas', renk=(1.15, 1.0, .78))
    E = 2.4; s.carp_rampa((x0 - ek[0] + x1 + ek[1]) / 2, y - D / 2 + E / 2, x1 - x0 + ek[0] + ek[1], D + E, -3, a, b + (b - a) * E / D) # gövdenin içine uzar: şevin içinde kalan hep öne itilir, surla şev arasında sıkışmaz
    s.dort((x0, y, z1), (x1, y, z1), (x1, y + .5, z1), (x0, y + .5, z1), 'blok', renk=ST2); s.dort((x1, y + .5, 7.2), (x0, y + .5, 7.2), (x0, y + .5, z1), (x1, y + .5, z1), 'blok', renk=ST); s.dort((x0, y + .5, 7.2), (x1, y + .5, 7.2), (x1, y + ic_kal, 7.2), (x0, y + ic_kal, 7.2), 'kaldirim', bol=5, renk=(1.27, 1.12, .9)); s.kutu(x0, x1, y - .13, y, 6.75, 7.0, 'mermer', yuz='yzZ', renk=(.50, .45, .36), lod='0')
    s.dort((x1, y + ic_kal, 0), (x0, y + ic_kal, 0), (x0, y + ic_kal, 7.2), (x1, y + ic_kal, 7.2), 'tas', bol=3.4, renk=lambda V: A((1.25, 1.10, .85))[None] * (.8 + .2 * np.clip(V[:, 2:3] / 3, 0, 1)), lod='0'); s.dort((x1, y + ic_kal, 0), (x0, y + ic_kal, 0), (x0, y + ic_kal, 7.2), (x1, y + ic_kal, 7.2), 'tas', bol=8, renk=(1.2, 1.05, .8), lod='1')
    if mazgal:
        n = max(1, round((x1 - x0) / 2.85))
        for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; s.cek([(x - .70, z1), (x + .70, z1), (x + .70, z1 + .66), (x, z1 + 1.32), (x - .70, z1 + .66)], y + .02, y + .48, 'blok', arka=True, atla=(0,), renk=ST2, lod='0') if True else None
        s.dort((x0, y + .2, z1), (x1, y + .2, z1), (x1, y + .2, z1 + .55), (x0, y + .2, z1 + .55), 'blok', renk=A(ST2) * .9, lod='1'); s.dort((x1, y + .25, z1), (x0, y + .25, z1), (x0, y + .25, z1 + .55), (x1, y + .25, z1 + .55), 'blok', renk=A(ST2) * .9, lod='1')
def gecit(s, xc, y, ik=3.2, z1=8.3):
    """surda kemerli küçük geçit (arka kapı): 3.2 m en, iki yanında duvar biter. Kuzeyden ve güneyden gelenler avluya buradan girer"""
    w, h, hs, r = 1.6, 1.9, 2.45, 1.95; rk = lambda V: A(ST)[None] * (.70 + .30 * np.clip((V[:, 2:3] + .3) / 3.2, 0, 1))
    with s.yer(xc, y, 0, 0):
        for lod, m in (('0', 5), ('1', 2)):
            K = sivri(w, hs, r, m); s.cek([(-h, -3), (-w, -3)] + K[::-1] + [(w, -3), (h, -3), (h, z1), (0, z1), (-h, z1)], 0, 0, 'blok', yan=False, renk=rk, lod=lod); s.cek([(-h, 0), (-w, 0)] + K[::-1] + [(w, 0), (h, 0), (h, 7.2), (0, 7.2), (-h, 7.2)], ik, ik, 'tas', on=False, arka=True, yan=False, renk=(1.2, 1.05, .8), lod=lod)
            kn = [(w, -1)] + K + [(-w, -1)]; [s.dort((a[0], ik, a[1]), (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], ik, b[1]), 'blok', nu=2 if lod == '0' else 1, renk=KOYUT, lod=lod) for a, b in zip(kn[:-1], kn[1:])]
        K, K2 = sivri(w, hs, r, 5), sivri(w + .42, hs, r + .5, 5); [s.dort((K[j][0], -.05, K[j][1]), (K2[j][0], -.05, K2[j][1]), (K2[j + 1][0], -.05, K2[j + 1][1]), (K[j + 1][0], -.05, K[j + 1][1]), 'blok', renk=ST2 if j % 2 else KOYUT, lod='0') for j in range(len(K) - 1)]
        s.dort((-h, 0, z1), (h, 0, z1), (h, .5, z1), (-h, .5, z1), 'blok', renk=ST2); s.dort((h, .5, 7.2), (-h, .5, 7.2), (-h, .5, z1), (h, .5, z1), 'blok', renk=ST); s.dort((-h, .5, 7.2), (h, .5, 7.2), (h, ik, 7.2), (-h, ik, 7.2), 'kaldirim', renk=(1.27, 1.12, .9)); s.dort((-w, -2.2, .05), (w, -2.2, .05), (w, ik + .1, .05), (-w, ik + .1, .05), 'kaldirim', nv=3, renk=(1.25, 1.12, .92))
        s.cek([(-.70, z1), (.70, z1), (.70, z1 + .66), (0, z1 + 1.32), (-.70, z1 + .66)], .02, .48, 'blok', arka=True, atla=(0,), renk=ST2, lod='0'); yildiz(s, 0, 5.5, .46, 0); minik(s, 0, 1.6, 3.05, .5, 4.3); lamba(s, 0, 1.2, 2.9, .9); s.isikla(0, -.9, 2.8, 4.0, .35, 'a'); s.carp_kutu(0, ik / 2, 2 * h, ik, 4.3, 7.2); s.carp_kutu(0, .25, 2 * h, .5, 7, z1)
def payanda(s, x, y, w=2.6, d=1.5, h=8.9):
    """dış duvarda yarım sekizgen destek kulesi"""
    p = [(-w / 2, 0), (-w / 2, -d * .55), (-w * .28, -d), (w * .28, -d), (w / 2, -d * .55), (w / 2, 0)]; rk = lambda V: A(ST)[None] * (.66 + .34 * np.clip((V[:, 2:3] + .3) / 3.2, 0, 1)); g = lambda q, k: (x + q[0] * k, y + q[1] * k)
    for a, b in zip(p[:-1], p[1:]): s.dort((*g(a, 1.10), -3), (*g(b, 1.10), -3), (*g(b, 1), h), (*g(a, 1), h), 'blok', nv=3, renk=rk, lod='0'); s.dort((*g(a, 1.10), -3), (*g(b, 1.10), -3), (*g(b, 1), h), (*g(a, 1), h), 'blok', nv=2, renk=rk, lod='1'); s.ekle([[(*g(a, 1.09), h), (*g(b, 1.09), h), (x, y, h + 1.5)]], 'blok', renk=ST2); s.dort((*g(a, 1), h - .12), (*g(b, 1), h - .12), (*g(b, 1.09), h), (*g(a, 1.09), h), 'blok', renk=ST3, lod='0')
    s.carp_kutu(x, y - d * .45, w * .9, d * .9, 1.6, h)
def seki(s, sg, W, h=.50):
    """taçkapının iki yanı. Sur ayağı sığ bir açıyla kapı yüzüne kıvrılır (sur boyunca kayan kapıya varır; kahraman 0.6-1.35 m engele kendiliğinden çıkar, onun için 1.7 m). Önünde basılıp geçilen alçak taş set: fener babası, küpler, denkler, kilim"""
    g = lambda q, z: (sg * q[0], q[1], z); don = lambda q: q if sg > 0 else [q[1], q[0], q[3], q[2]]; rk = lambda V: A((1.2, 1.06, .82))[None] * (.72 + .28 * np.clip(V[:, 2:3] + .2, 0, 1)); UZ = 10.2; K0, K1 = (W, -.03), (W + UZ, 1.80)
    s.dort(*don([g(K0, -3), g(K1, -3), g(K1, 1.7), g(K0, 1.7)]), 'tas', nu=3, nv=2, renk=rk); s.ekle([[g(q, 1.7) for q in ((K0, K1, (W, 1.86)) if sg > 0 else ((W, 1.86), K1, K0))]], 'blok', renk=A(ST) * .95)
    u = math.hypot(UZ, 1.83); d = (UZ / u, 1.83 / u); s.carp_kutu(sg * ((K0[0] + K1[0]) / 2 - d[1] * 1.1), (K0[1] + K1[1]) / 2 + d[0] * 1.1, u, 2.2, -3, 1.7, dondur=sg * math.degrees(math.atan2(d[1], d[0])))
    P = [(3.75, 0), (8.6, -4.2), (10.4, -4.2), (10.4, .68), (W, 0)]
    for a, b, n in ((P[0], P[1], 3), (P[1], P[2], 1), (P[2], P[3], 2)): s.dort(*don([g(a, -1.5), g(b, -1.5), g(b, h - .02), g(a, h - .02)]), 'tas', nu=n, renk=rk); s.kiris(g(a, h - .06), g(b, h - .06), .34, .15, k='blok', renk=ST2, lod='0')
    s.ekle([[g(P[k], h) for k in (u_ if sg > 0 else u_[::-1])] for u_ in ((0, 1, 4), (1, 2, 4), (2, 3, 4))], 'kaldirim', renk=(1.27, 1.14, .92))
    x, y, r = sg * 9.5, -3.3, .27; s.cevir([(.36, h), (.29, h + .30), (.27, 1.95), (.40, 2.06), (.40, 2.18)], 8, 'blok', (x, y, 0), duz=True, ust=True, renk=ST2); s.cevir([(r * .62, 2.24), (r, 2.80)], 6, 'cam', (x, y, 0), duz=True, isik=1.0, uvo=9); s.cevir([(r * 1.35, 2.78), (r * 1.1, 2.93), (.04, 3.26)], 6, 'demir', (x, y, 0), duz=True, alt=True, renk=(1.2, 1.1, 1)); s.cevir([(.30, 2.16), (r * .62, 2.26)], 6, 'demir', (x, y, 0), duz=True, lod='0'); lamba(s, x, y - .35, 2.5, 1.0, 6.0, .55)
    with s.yer(M=T(sg * 6.7, -1.35, h + .015, 12 * sg) @ Rx(-90)): kilim(s, 1.9, 1.25, 12, 8, 2 if sg > 0 else 4)
    with s.yer(0, 0, h, 0):
        if sg > 0: kup(s, 8.75, -2.95, .34, .92); kup(s, 9.0, -2.3, .27, .70); sandik(s, 9.85, -2.35, 0, .85, .70, .62, -8)
        else: [s.boru([(-9.95 + dx, -2.95, zz), (-9.9 + dx, -1.65, zz)], .19, 7, 'bez', renk=rn, uvo=1.6, lod='0') for dx, zz, rn in ((0, .19, HAR), (.40, .19, LAC), (.20, .52, KRM))]; torba(s, -8.7, -3.0, 0, .42, 5); torba(s, -8.85, -2.25, 0, .36, 6, (1.05, .92, .70))
    s.carp_silindir(sg * 9.4, -2.8, 1.15, -1, 1.35); s.carp_silindir(x, y, .36, 1, 2.9)
    n_ = (.655, .756); s.carp_kutu(sg * 9.5, -1.5, 1.8, 5.4, -3, h); s.carp_kutu(sg * 7.65, .4, 1.9, 3.2, -3, h); s.carp_kutu(sg * (6.175 + n_[0] * 1.25), -2.1 + n_[1] * 1.25, 6.416, 2.5, -3, h, dondur=math.degrees(math.atan2(-4.2, 4.85)) * sg)
def tackapi(s):
    """batıya bakan taçkapı: kademe kademe daralan sivri niş, yıldızlı çerçeve, iki yanında iri fenerler. Yüzü y=0, derinliği +y"""
    W, H = 6.7, 12.4; rk = lambda V: A(ST)[None] * (.72 + .28 * np.clip((V[:, 2:3] + .2) / 3.5, 0, 1)); DA, DH, DR = 2.15, 3.7, 2.9 # kapı: yarı en, üzengi, yükseliş
    kad = [(3.55, 5.0, 5.0), (3.2, 4.85, 4.55), (2.86, 4.7, 4.1), (2.5, 4.4, 3.6)]; ad = .62
    for lod, m in (('0', 6), ('1', 2)):
        K = sivri(*kad[0], m); s.cek([(-W, -3), (-kad[0][0], -3)] + K[::-1] + [(kad[0][0], -3), (W, -3), (W, 4), (W, H), (0, H), (-W, H), (-W, 4)], 0, 0, 'blok', yan=False, renk=rk, lod=lod)
        KL = kad if lod == '0' else [kad[0], kad[3]]
        for i, k in enumerate(KL):
            K = sivri(*k, m); y0 = ad * i if lod == '0' else ad * 3 * i; y1 = ad * (i + 1) if lod == '0' else ad * (3 if i == 0 else 4); kn = [(k[0], -.5)] + K + [(-k[0], -.5)]
            for (x0, z0), (x1, z1) in zip(kn[:-1], kn[1:]): s.dort((x0, y1, z0), (x0, y0, z0), (x1, y0, z1), (x1, y1, z1), 'blok', renk=ST2 if i % 2 else ST3, lod=lod)
            ks = KL[i + 1] if i + 1 < len(KL) else None
            if ks: K2 = sivri(*ks, m); kd = [(ks[0], -.5)] + K2 + [(-ks[0], -.5)]; [s.dort((a[0], y1, a[1]), (b[0], y1, b[1]), (d[0], y1, d[1]), (c[0], y1, c[1]), 'blok', renk=ST if i % 2 else ST2, lod=lod) if True else None for a, b, c, d in zip(kd[:-1], kd[1:], kn[:-1], kn[1:])] if False else [s.dort((a[0], y1, a[1]), (c[0], y1, c[1]), (d[0], y1, d[1]), (b[0], y1, b[1]), 'blok', renk=ST if i % 2 else ST2, lod=lod) for a, b, c, d in zip(kd[:-1], kd[1:], kn[:-1], kn[1:])]
        # nişin dibi: kapı açıklığı
        yd = ad * 4; k = kad[3]; K = sivri(*k, m); G = sivri(DA, DH, DR, m); s.cek([(-k[0], -.5), (-DA, -.5)] + G[::-1] + [(DA, -.5), (k[0], -.5)] + K, yd, yd, 'blok', yan=False, renk=ST2, lod=lod); kn = [(DA, -.5)] + G + [(-DA, -.5)]
        for (x0, z0), (x1, z1) in zip(kn[:-1], kn[1:]): s.dort((x0, 6.6, z0), (x0, yd, z0), (x1, yd, z1), (x1, 6.6, z1), 'blok', nu=2 if lod == '0' else 1, renk=KOYUT, lod=lod)
    # mukarnas: kapının üstünde kat kat küçük bindirmeler
    for t, (n, z, w) in enumerate(((7, 6.35, 2.15), (6, 6.95, 1.75), (5, 7.5, 1.25), (3, 7.98, .75))):
        for i in range(n): x = -w + (i + .5) * 2 * w / n; e = w / n; y = yd - .02; o = .20 + .10 * t; q = [(x - e, y - o, z + .52), (x + e, y - o, z + .52), (x + e, y, z + .52), (x - e, y, z + .52)]; u = (x, y, z); s.ekle([[u, q[1], q[0]][::-1] if False else [u, q[1], q[0]], [u, q[2], q[1]], [u, q[0], q[3]]], 'blok', renk=A(ST2) * (1 if (i + t) % 2 else .86), lod='0')
    # çerçeve kuşağı ve yıldızlar
    for sg in (-1, 1):
        s.kutu(sg * W - (.55 if sg > 0 else 0), sg * W + (0 if sg > 0 else .55), -.16, 0, -3, H, 'blok', yuz='xXy', renk=ST2, bol=5); s.kutu(sg * 4.35 - .14, sg * 4.35 + .14, -.12, 0, 0, 10.95, 'blok', yuz='xXy', renk=ST2, bol=5, lod='0')
        for i in range(8): z = 1.55 + i * 1.26; yildiz(s, sg * 5.25, z, .56 if i % 2 == 0 else .34, 0, renk=(.34, .78, .74) if i % 2 == 0 else (1.1, .52, .26))
    s.kutu(-W, W, -.16, 0, 10.85, 11.15, 'blok', yuz='yzZ', renk=ST2, lod='0'); s.kutu(-W - .15, W + .15, -.30, 3.55, H - .32, H + .10, 'blok', yuz='xXyYzZ', renk=ST2)
    for i in range(7): yildiz(s, -3.9 + i * 1.3, 11.62, .42 if i % 2 == 0 else .28, 0, renk=(.34, .78, .74) if i % 2 == 0 else (1.1, .52, .26))
    for i in range(6): x = -W + .95 + i * (2 * W - 1.9) / 5; s.cek([(x - .66, H + .1), (x + .66, H + .1), (x + .66, H + .75), (x, H + 1.5), (x - .66, H + .75)], .1, .6, 'blok', arka=True, atla=(0,), renk=ST2)
    s.dort((W, 0, -3), (W, 3.4, -3), (W, 3.4, H), (W, 0, H), 'blok', nv=5, renk=rk); s.dort((-W, 3.4, -3), (-W, 0, -3), (-W, 0, H), (-W, 3.4, H), 'blok', nv=5, renk=rk); s.dort((W, 3.4, 7.2), (-W, 3.4, 7.2), (-W, 3.4, H), (W, 3.4, H), 'blok', nu=5, nv=2, renk=ST)
    # yan oturma nişleri, iri fenerler, taş yol
    for sg in (-1, 1):
        s.kutu(sg * 3.0 - .5, sg * 3.0 + .5, .5, 1.9, -.5, .55, 'blok', yuz='xXyZ', renk=ST2, lod='0'); x = sg * 5.25; s.kiris((x, .1, 6.4 - 1.0), (x, -1.15, 6.4 - 1.0), .12, .14, k='demir', renk=(1.27, 1.2, 1.1)); s.kiris((x, 0, 4.7), (x, -.85, 5.36), .08, .08, k='demir', uc=False, lod='0')
        r = .30; s.cevir([(r * .62, 4.12), (r, 4.72)], 6, 'cam', (x, -1.0, 0), duz=True, isik=1.0, uvo=9); s.cevir([(.05, 3.98), (r * .75, 4.12)], 6, 'demir', (x, -1.0, 0), duz=True, lod='0'); s.cevir([(r * 1.35, 4.70), (r * 1.1, 4.86), (.04, 5.18)], 6, 'demir', (x, -1.0, 0), duz=True, alt=True, renk=(1.2, 1.1, 1)); s.kiris((x, -1.0, 5.15), (x, -1.0, 5.4), .04, .04, (1, 0, 0), 'demir', uc=False, lod='0'); lamba(s, x, -1.3, 4.3, 1.1)
    minik(s, 0, 1.4, 5.0, 1.0, 7.4); lamba(s, 0, .9, 4.4, 1.3); minik(s, 0, 5.0, 4.6, .7, 6.4); lamba(s, 0, 5.0, 4.0, 1.0); s.dort((-DA, -2.2, .06), (DA, -2.2, .06), (DA, 7.2, .06), (-DA, 7.2, .06), 'kaldirim', bol=3, renk=(1.27, 1.15, .95))
    # nişin çarpışması görünen kademeleri izler: çapraz yanak, koşanı kapıya kaydırır (düz blok olsaydı nişin içinde görünmez duvar kalır, kahraman çakılırdı)
    for sg in (-1, 1):
        ND = ad * 4; n0 = kad[0][0]; uz_ = math.hypot(n0 - DA, ND); nx_, ny_ = ND / uz_, (n0 - DA) / uz_
        s.carp_kutu(sg * (W + n0) / 2, 1.7, W - n0, 3.4, -3, H + .1); s.carp_kutu(sg * (n0 + DA) / 2, (ND + 3.4) / 2, n0 - DA, 3.4 - ND, -3, H + .1); s.carp_kutu(sg * ((n0 + DA) / 2 + nx_ * .55), ND / 2 + ny_ * .55, uz_, 1.1, -3, H + .1, dondur=sg * math.degrees(math.atan2(ND, DA - n0))); s.carp_kutu(sg * (W + DA) / 2, 5.0, W - DA, 3.2, -3, 7.2)
    for sg in (-1, 1): seki(s, sg, W)
    s.carp_kutu(0, 1.9, 2 * DA, 3.0, 6.6, H + .1); s.carp_kutu(0, 5.0, 2 * DA, 3.2, 6.3, 7.2)
def fener_kulesi(s, x, y):
    """kuzey surundaki fener kulesi: sekizgen gövde, dört yanı açık kemerli oda, içinde asılı dev fener; ay tam arkasında durur"""
    with s.yer(x, y, 0, 0):
        rk = lambda V: A(ST)[None] * (.66 + .34 * np.clip((V[:, 2:3] + .3) / 3.2, 0, 1)); s.cevir([(3.75, -3), (3.55, 0), (3.25, 4.6), (3.15, 11.0)], 8, 'blok', duz=True, renk=rk, a0=22.5, a1=382.5); s.cevir([(3.15, 10.4), (3.62, 11.0), (3.62, 11.35), (0, 11.35)], 8, 'blok', duz=True, renk=ST2, a0=22.5, a1=382.5); z0, z1 = 11.35, 15.4
        for i in range(8): # sütunlar, korkuluk, küçük kemerler
            a = math.radians(22.5 + 45 * i); b = math.radians(67.5 + 45 * i); r = 3.02; p, q = A([math.cos(a) * r, math.sin(a) * r, 0]), A([math.cos(b) * r, math.sin(b) * r, 0]); s.cevir([(.30, z0), (.30, z0 + .25), (.21, z0 + .3), (.19, z1 - .75), (.30, z1 - .55), (.30, z1 - .3)], 6, 'mermer', p, renk=(1.0, .88, .68), lod='0'); s.cevir([(.25, z0), (.2, z1 - .3)], 5, 'mermer', p, renk=(1.0, .88, .68), lod='1')
            d = q - p; L = np.linalg.norm(d); don = math.degrees(math.atan2(d[1], d[0])); m = (p + q) / 2
            with s.yer(m[0], m[1], 0, don + 180 if False else don): # dışarısı bu çerçevede -y
                w = L / 2; K = sivri(w - .2, z1 - 1.05, .95, 3); s.cek([(-w, z1 - .3), (-w, z1 - 1.05), (-w + .2, z1 - 1.05)] + K[::-1][1:-1] + [(w - .2, z1 - 1.05), (w, z1 - 1.05), (w, z1 - .3)], -.18, .18, 'blok', arka=True, renk=ST2, atla=(0,), lod='0'); s.kutu(-w, w, -.2, .2, z1 - .32, z1, 'blok', yuz='yYz', renk=ST2); s.kutu(-w + .2, w - .2, -.13, .13, z0, z0 + .78, 'blok', yuz='yYZ', renk=ST2)
        s.cevir([(3.75, z1 - .02), (2.4, z1 + 1.15), (1.0, z1 + 2.3), (.16, z1 + 2.95)], 8, 'kiremit', duz=True, renk=(1.1, .98, .85), a0=22.5, a1=382.5); s.cevir([(3.0, z1), (3.75, z1 - .1)][::-1], 8, 'tahta', duz=True, renk=(1.1, 1, .9), a0=22.5, a1=382.5) if False else s.cevir([(3.76, z1 - .02), (0, z1 - .02)][::-1], 8, 'tahta', duz=True, renk=(1.2, 1.0, .8), a0=22.5, a1=382.5); s.cevir([(.0, z1 + 2.75), (.26, z1 + 2.95), (.32, z1 + 3.2), (.2, z1 + 3.42), (0, z1 + 3.5)], 8, 'mermer', yum=(1, 2, 3), renk=(1, .9, .7))
        s.cevir([(.42, z0 + .95), (.66, z0 + 2.1)], 8, 'cam', duz=True, isik=1.0, uvo=12); s.cevir([(.10, z0 + .72), (.46, z0 + .95)], 8, 'demir', duz=True, alt=True); s.cevir([(.80, z0 + 2.05), (.62, z0 + 2.32), (.10, z0 + 2.85)], 8, 'demir', duz=True, alt=True, renk=(1.2, 1.1, 1.0)); s.kiris((0, 0, z0 + 2.8), (0, 0, z1), .06, .06, (1, 0, 0), 'demir', uc=False)
        for i in range(8): a = math.radians(45 * i); s.kiris((.42 * math.cos(a), .42 * math.sin(a), z0 + .95), (.67 * math.cos(a), .67 * math.sin(a), z0 + 2.1), .05, .05, (math.cos(a), math.sin(a), 0), 'demir', uc=False, yan='bcd', lod='0')
        lamba(s, 0, 0, z0 + 1.6, 1.4); s.carp_silindir(0, 0, 3.45, -3, 11.35); s.carp_silindir(0, 0, .55, z0 + .7, z0 + 2.4, ustu=False, ince=True); [s.carp_silindir(0, 0, float(np.interp(z - .10, [z1 - .02, z1 + 1.15, z1 + 2.3, z1 + 2.95], [3.6, 2.35, .97, .2])), z - .5, z) for z in np.arange(z1 + .25, z1 + 3.3, .32)]
        [s.carp_silindir(3.02 * math.cos(math.radians(22.5 + 45 * i)), 3.02 * math.sin(math.radians(22.5 + 45 * i)), .24, z0, z1 - .3, ustu=False, ince=True) for i in range(8)]
        s.ek['kule'] = [round(float(x), 2), 18.4, round(float(-y), 2)]
def moloz(s, tohum=3):
    """güneydoğu köşesi: yıkılmış sur, içeriden dışarıya aşılan moloz yığını"""
    q = np.random.default_rng(tohum); X0, Y0 = 20.5, -14.5; d = A([.7071, -.7071]); w = A([.7071, .7071]); O = A([X0, Y0]); tepe = 3.7; uz = 12.7; dis = 13.5; al = lambda t: tepe * t / uz if t < uz else tepe - (tepe + 1.2) * (t - uz) / dis
    ts = np.linspace(-1.5, uz + dis + 1, 13); us = np.linspace(-7.5, 7.5, 8); G = np.zeros((len(ts), len(us), 3))
    for i, t in enumerate(ts):
        for j, u in enumerate(us): p = O + d * t + w * u; h = al(t) - max(0, abs(u) - 3.7) * .5 + (q.uniform(-.14, .10) if abs(u) < 3.3 else q.uniform(-.40, .25)); h = h if t > -1 else -.4; G[i, j] = (p[0], p[1], max(h, -1.6))
    for i in range(len(ts) - 1):
        for j in range(len(us) - 1): a, b, c, e = G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]; s.dort(a, b, c, e, 'tas', renk=A((1.22, 1.06, .80)) * q.uniform(.88, 1.08), lod='h')
    for i in range(50): # iri bloklar
        t = q.uniform(-1, uz + dis - 1); u = q.choice([-1, 1]) * q.uniform(2.6, 6.8) if q.random() < .8 else q.uniform(-2.5, 2.5); p = O + d * t + w * u; h = al(t) - max(0, abs(u) - 3.7) * .5; b = q.uniform(.5, 1.15) if abs(u) > 2.6 else q.uniform(.22, .42)
        with s.yer(M=T(p[0], p[1], h + b * (.12 if abs(u) > 2.6 else .02), q.uniform(0, 360)) @ Rx(q.uniform(-24, 24)) @ Ry(q.uniform(-20, 20))): s.kutu(-b * .75, b * .75, -b * .5, b * .5, -b * .4, b * .45, 'blok', renk=A(ST) * q.uniform(.85, 1.08), lod='h' if b > .9 else '0')
    a = 225; m = O + d * uz / 2; s.carp_rampa(m[0], m[1], 7.4, uz + .4, -2, 0, tepe, a); [s.carp_rampa(m[0] + w[0] * (3.7 + 1.1 * (j + .5)) * sg, m[1] + w[1] * (3.7 + 1.1 * (j + .5)) * sg, 1.12, uz + .4, -2, -.55 * (j + 1), tepe - .55 * (j + 1), a) for sg in (-1, 1) for j in range(3)]; m = O + d * (uz + dis / 2); s.carp_rampa(m[0], m[1], 7.4, dis, -3, -1.2, tepe, 45); [s.carp_rampa(m[0] + w[0] * (3.7 + 1.1 * (j + .5)) * sg, m[1] + w[1] * (3.7 + 1.1 * (j + .5)) * sg, 1.12, dis, -3, -1.2 - .55 * (j + 1), tepe - .55 * (j + 1), 45) for sg in (-1, 1) for j in range(3)]
def ates_yeri(s, x, y):
    """avludaki ateş: taş halka, kütükler, üç ayakta çaydanlık, yerde halılar, dayalı saz; az önce kalkmışlar gibi"""
    with s.yer(x, y, 0, 0):
        [s.tas_(math.cos(a) * .85, math.sin(a) * .85, .06, (.26, .22, .2), 'kaya', tohum=i, n=10, renk=(1.15, 1.05, .95), lod='0') for i, a in enumerate(np.arange(9) / 9 * 6.283)]; s.cevir([(.7, .07), (0, .12)], 9, 'kabuk', isik=.8, renk=(1.2, .8, .6), lod='h')
        for i in range(5): a = i / 5 * 6.283 + .3; s.boru([(math.cos(a) * .62, math.sin(a) * .62, .10), (math.cos(a) * .05, math.sin(a) * .05, .52)], [.10, .07], 6, 'kabuk', lod='0')
        for i in range(3): a = i / 3 * 6.283 + .6; s.kiris((math.cos(a) * .95, math.sin(a) * .95, 0), (0, 0, 1.75), .05, .05, k='demir', lod='0')
        s.kiris((0, 0, 1.7), (0, 0, 1.12), .025, .025, (1, 0, 0), 'demir', uc=False, lod='0'); s.cevir([(.12, .74), (.24, .84), (.22, 1.02), (.10, 1.12)], 8, 'demir', yum=(1, 2), renk=(1.27, 1, .8), ust=True, alt=True, lod='0')
        for a, L, r in ((100, 2.3, .26), (215, 2.0, .24), (330, 2.1, .25)): c = A([math.cos(math.radians(a)), math.sin(math.radians(a))]) * 2.35; t = A([-c[1], c[0]]) / 2.35 * L / 2; s.boru([(c[0] - t[0], c[1] - t[1], r * .8), (c[0] + t[0], c[1] + t[1], r * .8)], r, 7, 'kabuk', renk=(1.2, 1.1, 1), lod='h')
        for a, r, tur in ((157, 3.3, 0), (275, 3.2, 3), (35, 3.4, 1)):
            with s.yer(M=T(math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, .13, a + 8) @ Rx(-90)): kilim(s, 2.0, 1.35, 12, 8, tur)
        kup(s, -1.9, 1.6, .2, .5); [s.cevir([(.05, .14), (.075, .22)], 6, 'mermer', (x_, y_, 0), lod='0') for x_, y_ in ((-2.6, .9), (-2.75, 1.25), (2.6, 1.6))]
        with s.yer(M=T(1.95, 1.75, .18, 40) @ Rx(-20)): # kütüğe dayalı saz
            s.tas_(0, 0, .22, (.17, .13, .27), 'tahta', bas=1.0, tohum=2, n=14, yumusak=True, renk=(1.27, 1.0, .7), lod='0'); s.kiris((0, -.02, .4), (0, -.02, 1.25), .045, .04, (0, 1, 0), renk=AHS2, lod='0')
    s.ek['ates'] = [round(x, 2), .35, round(-y, 2)]
def kervansaray():
    s = Yapi('kervansaray', 31); X, Y = 32.0, 26.0; KL = 3.2
    # surlar: güney (x −32..19), doğu (y −12..26), kuzey, batı (kapı boşluğu)
    with s.yer(0, 0, 0, 0): sur_yuz(s, -X, -4.6, -Y); gecit(s, -2.7, -Y); sur_yuz(s, -.8, 19.0, -Y); [payanda(s, x, -Y) for x in (-31, -20, -9, 8, 18.2)]
    with s.yer(0, 0, 0, 90): sur_yuz(s, -11.5, Y, -X); [payanda(s, x, -X) for x in (-10.7, 2, 13.5, 25)]
    with s.yer(0, 0, 0, 180): sur_yuz(s, -X, -4.6, -Y); gecit(s, -2.7, -Y); sur_yuz(s, -.8, X, -Y); [payanda(s, x, -Y) for x in (-31, -20, -9, 20.5, 31)]
    with s.yer(0, 0, 0, 270): sur_yuz(s, 6.7, Y, -X, ek=(2.5, 0)); sur_yuz(s, -Y, -6.7, -X, ek=(0, 2.5)); [payanda(s, x, -X) for x in (-25, -15, 15, 25)]
    [(s.carp_kutu((a + b) / 2, -Y + KL / 2, b - a, KL, -3, 7.2), s.carp_kutu((a + b) / 2, -Y + .25, b - a, .5, 7, 8.3)) for a, b in ((-32, -4.3), (-1.1, 19))]; s.carp_kutu(X - KL / 2, 7.25, KL, 37.5, -3, 7.2); s.carp_kutu(X - .25, 7.25, .5, 37.5, 7, 8.3); [(s.carp_kutu((a + b) / 2, Y - KL / 2, b - a, KL, -3, 7.2), s.carp_kutu((a + b) / 2, Y - .25, b - a, .5, 7, 8.3)) for a, b in ((-32, 1.1), (4.3, 32))]
    for sg in (-1, 1): s.carp_kutu(-X + KL / 2, sg * 16.35, KL, 19.3, -3, 7.2); s.carp_kutu(-X + .25, sg * 16.35, .5, 19.3, 7, 8.3)
    with s.yer(-35.2, 0, 0, 270): tackapi(s)
    s.dort((-31.8, -6.7, 7.2), (-28.8, -6.7, 7.2), (-28.8, 6.7, 7.2), (-31.8, 6.7, 7.2), 'kaldirim', bol=5, renk=(1.27, 1.12, .9))
    with s.yer(-28.8, 0, 0, 90): # kapının avlu yüzü
        for lod, m in (('0', 5), ('1', 2)): G = sivri(2.15, 3.7, 2.9, m); s.cek([(-6.7, 0), (-2.15, 0)] + G[::-1] + [(2.15, 0), (6.7, 0), (6.7, 7.2), (0, 7.2), (-6.7, 7.2)], 0, 0, 'tas', yan=False, renk=(1.22, 1.08, .84), lod=lod)
        G, G2 = sivri(2.15, 3.7, 2.9, 5), sivri(2.65, 3.7, 3.5, 5); [s.dort((G[j][0], -.05, G[j][1]), (G2[j][0], -.05, G2[j][1]), (G2[j + 1][0], -.05, G2[j + 1][1]), (G[j + 1][0], -.05, G[j + 1][1]), 'blok', renk=ST2 if j % 2 else KOYUT, lod='0') for j in range(len(G) - 1)]
        # kapının avlu yüzü boş durmasın: at yalağı, bağlama direği, asılı kilim, küçük pencereler, istif
        for x in (-5.4, 5.2): pencere(s, x, 4.9, .62, .8, isik=1, kep=None, kay=int(x) % 5, dog=AHS2, ince=True)
        with s.yer(-5.3, -.05, 1.7, 0): kilim(s, 1.9, 2.4, 10, 12, 4)
        s.kutu(4.0, 6.3, -1.15, -.35, 0, .62, 'blok', yuz='xXy', renk=ST2, lod='0'); s.kutu(4.0, 6.3, -1.15, -.35, .62, .62, 'blok', yuz='', renk=ST2); s.dort((4.0, -1.15, .62), (6.3, -1.15, .62), (6.3, -1.0, .62), (4.0, -1.0, .62), 'blok', renk=ST2, lod='0'); s.dort((4.12, -1.0, .50), (6.18, -1.0, .50), (6.18, -.35, .50), (4.12, -.35, .50), 'cam', uvo=14, renk=(.14, .3, .6), lod='0')
        [s.kiris((x, -1.75, -.3), (x, -1.75, 1.05), .11, .11, (1, 0, 0), renk=AHS2, lod='0') for x in (4.1, 6.2)]; s.kiris((3.8, -1.75, .92), (6.5, -1.75, .92), .10, .10, renk=AHS2, lod='0')
        for sg in (-1, 1): minik(s, sg * 3.6, -.45, 3.0, .6); s.kiris((sg * 3.6, 0, 3.75), (sg * 3.6, -.5, 3.75), .06, .06, k='demir', lod='0'); lamba(s, sg * 3.6, -.8, 3.2)
    # revaklar
    kuzey = ['oda', 'yuk', 'kilim', 'perde', 'gecit', 'kilim', 'ambar', 'oda']; guney = ['ambar', 'kilim', 'gecit', 'yatak', 'oda', 'kilim']; dogu = ['perde', 'yatak', 'kilim', 'yuk'] # 'gecit' gözleri surdaki arka kapılara açılır
    with s.yer(0, 17.8, 0, 0): revak(s, 8, lambda s_, i: ic(s_, kuzey[i], i))
    with s.yer(-5.4, -17.8, 0, 180): revak(s, 6, lambda s_, i: ic(s_, guney[i], i + 2))
    with s.yer(23.8, 7.0, 0, 270): revak(s, 4, lambda s_, i: ic(s_, dogu[i], i + 1))
    # köşe blokları (revak uçlarını kapatır) ve uç duvarlar
    def blok(x0, x1, y0, y1, yuz, z=TE + .02): s.kutu(x0, x1, y0, y1, -.5, z, 'blok', yuz=yuz, bol=2.8, renk=lambda V: A(ST)[None] * (.8 + .2 * np.clip(V[:, 2:3] / 2.5, 0, 1))); s.dort((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z), 'kaldirim', bol=5, renk=(1.27, 1.15, .95)); s.carp_kutu((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, -.5, z)
    blok(21.6, 28.8, 17.8, 22.8, 'y'); blok(-28.8, -21.6, 17.8, 22.8, 'yX'); blok(-28.8, -21.6, -22.8, -17.8, 'YX'); blok(10.8, 11.7, -22.8, -17.7, 'X'); blok(23.7, 28.8, -4.7, -3.8, 'xy'); s.dort((21.6, 17.75, 0), (23.8, 17.75, 0), (23.8, 17.75, TE), (21.6, 17.75, TE), 'blok', renk=ST) if False else None
    with s.yer(-25.2, 17.8, 0, 0): kapi(s, .6, 1.5, 2.2, renk=KOK, isik=.9, cerceve=ST2, tur='a'); pencere(s, -2.2, 1.2, .8, 1.1, isik=1, kep='acik', boya=YESIL, kay=1); pencere(s, -1.6, 3.7, .8, 1.2, isik=1, kep=None, kay=2, dog=AHS2); pencere(s, .6, 3.7, .8, 1.2, isik=1, kep=None, kay=3, dog=AHS2); pencere(s, 2.4, 3.7, .8, 1.2, isik=0, kep=None, kay=3, dog=AHS2)
    with s.yer(-25.2, -17.8, 0, 180): kapi(s, -.4, 1.5, 2.2, renk=YESIL, isik=.9, cerceve=ST2, tur='a'); pencere(s, 2.2, 1.2, .8, 1.1, isik=1, kep=None, kay=1); pencere(s, -2.2, 3.6, .8, 1.2, isik=0, kep='kapali', boya=KOK); pencere(s, 1.2, 3.6, .8, 1.2, isik=1, kep=None, kay=4, dog=AHS2)
    lamba(s, -24.6, 16.6, 2.4); lamba(s, -24.8, -16.6, 2.4)
    # sur üstüne çıkan taş merdiven (batı duvarı, kapının güneyi)
    n = 15; y0, y1 = -5.2, -16.6
    for i in range(n): ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; z = 7.2 * (i + 1) / n; s.dort((-28.8, yb, z), (-26.5, yb, z), (-26.5, ya, z), (-28.8, ya, z), 'blok', renk=ST2, lod='0'); s.dort((-26.5, ya, z - 7.2 / n), (-28.8, ya, z - 7.2 / n), (-28.8, ya, z), (-26.5, ya, z), 'blok', renk=ST3, lod='0')
    s.dort((-28.8, y1, 7.2), (-26.5, y1, 7.2), (-26.5, y0, 0), (-28.8, y0, 0), 'blok', renk=ST2, lod='1', nv=2); s.ekle([[(-26.5, y1, -.3), (-26.5, y0, -.3), (-26.5, y1, 7.2)]], 'tas', renk=(1.2, 1.05, .82)); s.dort((-26.5, y1 - 1.2, -.3), (-26.5, y1, -.3), (-26.5, y1, 7.2), (-26.5, y1 - 1.2, 7.2), 'tas', nv=3, renk=(1.2, 1.05, .82)); s.dort((-28.8, y1 - 1.2, 7.2), (-26.5, y1 - 1.2, 7.2), (-26.5, y1, 7.2), (-28.8, y1, 7.2), 'kaldirim', renk=(1.27, 1.12, .9)); s.carp_rampa(-27.65, (y0 + y1) / 2, 2.3, y0 - y1, -.4, 7.22, .22); s.carp_kutu(-27.65, y1 - .6, 2.3, 1.2, -.3, 7.2)
    # yıkık köşenin iki kırık ucu: basamak basamak alçalan sur kalıntısı
    for x0, x1, h in ((19, 21.4, 6.1), (21.4, 23.6, 4.7), (23.6, 25.4, 3.6)): s.kutu(x0, x1, -Y - .1, -Y + KL, -2, h, 'blok', yuz='XyYZ', bol=2.6, renk=ST); s.carp_kutu((x0 + x1) / 2, -Y + KL / 2, x1 - x0, KL, -2, h)
    for y0_, y1_, h in ((-13.9, -11.5, 6.0), (-16.0, -13.9, 4.6), (-17.8, -16.0, 3.4)): s.kutu(X - KL, X + .1, y0_, y1_, -2, h, 'blok', yuz='xXyZ', bol=2.6, renk=ST); s.carp_kutu(X - KL / 2, (y0_ + y1_) / 2, KL, y1_ - y0_, -2, h)
    s.kiris((21.6, -21.2, 0), (19.4, -22.9, 5.6), .3, .3, renk=AHS2); s.kiris((23.9, -23.4, 2.0), (20.6, -22.7, 6.0), .26, .26, renk=AHS2, lod='0'); s.kiris((27.2, -12.4, 0), (28.9, -11.8, 5.4), .3, .3, renk=AHS2)
    moloz(s); fener_kulesi(s, -9.0, Y); ates_yeri(s, 16.0, -16.0); s.isikla(16, -16, 1.0, 10.5, .95, 's')
    with s.yer(15.4, -22.8, 0, 180): # güney duvarı: çerçevede -y avluya bakar
        with s.yer(-1.1, -.05, 1.9, 0): kilim(s, 2.6, 3.1, 12, 16, 1)
        for x, l in ((1.7, 1), (-3.0, 1)): pencere(s, x, 4.6, .62, .8, isik=l, kep=None, kay=2, dog=AHS2, ince=True)
        for x in (1.35, 2.05): s.kiris((x, -1.5, 0), (x, -.1, 4.3), .08, .09, (1, 0, 0), renk=AHS2, uc=False)
        for j in range(8): t = (j + .7) / 8.6; s.kiris((1.32, -1.5 + 1.4 * t, 4.3 * t), (2.08, -1.5 + 1.4 * t, 4.3 * t), .05, .06, renk=AHS2, uc=False, lod='0')
        s.kutu(-2.75, .55, -.09, -.02, 5.05, 5.17, 'kiris', yuz='xXyzZ', renk=AHS2, lod='0'); torba(s, 3.0, -.7, 0, .46, 5); torba(s, 3.7, -.6, 0, .40, 6); sandik(s, -3.0, -.65, 0, 1.0, .8, .75, 5)
    with s.yer(28.8, -8.1, 0, 270): # doğu duvarı
        with s.yer(.6, -.05, 2.1, 0): kilim(s, 2.2, 2.7, 10, 14, 3)
        pencere(s, -1.9, 4.5, .62, .8, isik=1, kep=None, kay=1, dog=AHS2, ince=True); s.kutu(-.7, 1.9, -.09, -.02, 4.85, 4.96, 'kiris', yuz='xXyzZ', renk=AHS2, lod='0'); [kup(s, x, -.55, r, h) for x, r, h in ((-2.3, .36, .95), (-1.5, .30, .8))]
    # avluya sarkan çizgili gölgelikler ve ayakları (taştan 16 m'nin dışında)
    for don, cx, cy, r in ((0, -5.4, 17.8, KIR), (0, 13.5, 17.8, LAC), (270, 23.8, 9.7, HAR)):
        with s.yer(cx, cy, 0, don): w = 2.5; cizgili(s, (-w, -1.75, 2.75), (w, -1.75, 2.75), (w, -.05, 4.15), (-w, -.05, 4.15), 8, r, KRM, nv=2); [s.kiris((x, -1.72, 0), (x, -1.72, 2.8), .09, .09, (1, 0, 0), renk=AHS2, uc=False) for x in (-w + .1, w - .1)]; [s.ekle([[(x, -1.76, 2.75), (x + .3125, -1.76, 2.45), (x + .625, -1.76, 2.75)]], 'bez', renk=r if i % 2 == 0 else KRM, uvo=1.6, lod='0') for i, x in enumerate(np.linspace(-w, w - .625, 8))]
        with s.yer(cx, cy - 0 if don == 0 else cy, 0, don): torba(s, -1.6, -1.0, 0, .42, 3); torba(s, -.8, -.95, 0, .38, 4); sandik(s, 1.2, -1.0, 0, 1.0, .7, .7, 6)
    for x, d, t in ((-13.5, 0, 2), (2.7, 0, 4)): # terastan sarkan kilimler
        with s.yer(x, 17.8 - .27, 3.95 if t != 4 else 3.7, 0): kilim(s, 1.7, 2.0, 8, 10, t)
    with s.yer(23.8 - .27, 1.6, 3.85, 270): kilim(s, 1.7, 2.0, 8, 10, 1)
    # duvar boyunca lamba ipleri
    for y, d, x0, x1, n in ((17.45, 0, -21.6, 21.6, 8), (-17.45, 0, -21.6, 10.8, 6)):
        for i in range(n): xa, xb = x0 + B * i, x0 + B * (i + 1); xm = (xa + xb) / 2; pts = [(xa + (xb - xa) * t, y, 5.45 - .42 * math.sin(math.pi * t)) for t in (0, .25, .5, .75, 1)]; [s.kiris(a, b, .022, .022, k='saz', uc=False, yan='c' if y > 0 else 'd', lod='0') for a, b in zip(pts[:-1], pts[1:])]; [minik(s, xa + (xb - xa) * t, y, 5.45 - .42 * math.sin(math.pi * t) - .36, .34, lod='0') for t in (.3, .7)]
    s.ek['kemer'] = [[-13.5, 0, -20.0, 0], [8.1, 0, -20.0, 0], [26.0, 0, -9.7, -1.5708], [-8.1, 0, 20.0, 3.1416]]; s.bukul(.06, 5.5, 31); return s
def kervan_kapi():
    """inen kapı: demir kuşaklı ahşap parmaklık, 4.3 x 6.7 m; kökeni alt ortası, önü -y"""
    s = Yapi('kervan_kapi', 32); G = sivri(2.15, 3.7, 2.9, 5); ust = lambda x: float(np.interp(abs(x), [p[0] for p in G[:6]][::-1], [p[1] for p in G[:6]][::-1]))
    for i in range(9): x = -2.0 + i * .5; h = ust(x) - .05; s.kiris((x, 0, .12), (x, 0, h), .16, .16, (0, 1, 0), renk=AHS2, uc=False); s.cevir([(0, -.22), (.10, .14)], 4, 'demir', (x, 0, 0), duz=True, lod='0')
    for z in (.7, 1.9, 3.1, 4.3, 5.4): w = float(np.interp(z, [p[1] for p in G[:6]], [p[0] for p in G[:6]])) if z > 3.7 else 2.15; s.kiris((-w, -.09, z), (w, -.09, z), .06, .20, k='demir', renk=(1.27, 1.15, 1.05)); s.kiris((-w, .09, z), (w, .09, z), .06, .20, k='demir', renk=(1.27, 1.15, 1.05)); [s.tas_(x, -.13, z, .055, 'demir', n=7, tohum=int(x * 9), renk=(1.27, 1.2, 1.1), lod='0') for x in np.arange(-2.0, 2.01, .5) if abs(x) < w]
    s.carp_kutu(0, 0, 4.3, .5, -.2, 6.6, ustu=False); return s
def kemer_isik():
    """dalganın çıkacağı kemerde parlayan ışık perdesi (gizli durur); kökeni kemer altı ortası, önü -y"""
    s = Yapi('kemer_isik', 33); K = [(KA - .03, 0)] + sivri(KA - .03, HS, 2.33, 4) + [(-KA + .03, 0)]; c = (0, 0, 2.0); F = [[c, (a[0], 0, a[1]), (b[0], 0, b[1])] for a, b in zip(K, K[1:] + K[:1])]; F = [f if np.cross(A(f[1]) - A(f[0]), A(f[2]) - A(f[0]))[1] < 0 else [f[0], f[2], f[1]] for f in F]; kk = lambda V: np.clip(1.15 - np.hypot(V[:, 0] / 2.1, (V[:, 2] - 1.6) / 3.4), .25, 1); s.ekle(F, 'mermer', isik=kk); s.ekle([f[::-1] for f in F], 'mermer', isik=kk); return s
def vagon():
    """kırık dökük kervan arabası: bir tekeri çıkmış, brandası yırtık"""
    s = Yapi('vagon', 34); q = np.random.default_rng(6); BZ = (1.27, 1.18, .98)
    def teker(x, y, z, R, yat=0, don=0, kir=False):
        with s.yer(M=T(x, y, z, don) @ Rx(90 + yat)):
            s.cevir([(R - .11, -.055), (R, -.055), (R, .055), (R - .11, .055)], 14, 'kiris', renk=AHS2, lod='0'); s.cevir([(R - .11, .055), (R - .11, -.055)], 14, 'kiris', renk=AHS2, lod='0'); s.cevir([(.13, -.14), (.15, 0), (.12, .16), (0, .17)], 7, 'kiris', renk=AHS2, alt=True, lod='0'); s.cevir([(R - .13, .05), (R, .05), (R, -.05), (R - .13, -.05)][::-1], 8, 'kiris', renk=AHS2, lod='1')
            for i, a in enumerate(np.arange(8) / 8 * 6.283):
                if not (kir and i in (2, 5)): s.kiris((math.cos(a) * .1, math.sin(a) * .1, 0), (math.cos(a) * (R - .08), math.sin(a) * (R - .08), 0), .06, .05, (0, 0, 1), renk=AHS2, uc=False, lod='0')
            for i in range(2): a = i * 1.5708 + .4; s.kiris((-math.cos(a) * R, -math.sin(a) * R, 0), (math.cos(a) * R, math.sin(a) * R, 0), .07, .05, (0, 0, 1), renk=AHS2, uc=False, lod='1')
    with s.yer(M=T(0, 0, 0) @ Rx(7) @ Ry(-5)): # yana yatmış gövde
        L, W, z = 1.9, .85, .92; s.kutu(-L, L, -W, W, z - .1, z, 'tahta', renk=(1.27, 1.15, 1.0)); [s.kiris((-L - .1, y, z - .18), (L + .1, y, z - .18), .14, .16, renk=AHS2) for y in (-.55, .55)]
        for sg in (-1, 1): s.kutu(-L, L, sg * W - .035, sg * W + .035, z, z + .52, 'tahta', yuz='xXyYZ', renk=(1.2, 1.05, .85)); [s.kutu(x - .05, x + .05, sg * W + sg * .035 - .03, sg * W + sg * .035 + .03, z - .1, z + .6, 'kiris', yuz='xXyYZ', renk=AHS2, lod='0') for x in (-1.75, -.6, .6, 1.75)]
        s.kutu(-L - .03, -L + .03, -W, W, z, z + .52, 'tahta', yuz='xXZ', renk=(1.2, 1.05, .85)); H = lambda a, r=1.0: (math.cos(a) * W * 1.04 * r, z + .5 + math.sin(a) * 1.18 * r); an = np.linspace(0, math.pi, 8)
        for x in (-1.75, -.6, .55, 1.7): pts = [(x, *H(a)) for a in an]; s.boru([(p[0], p[1], p[2]) for p in pts], .035, 4, 'kiris', renk=AHS2, kapak=(False, False), lod='0')
        xs = [-1.85, -.6, .55, 1.2]; WR = lambda V: np.clip((V[:, 2] - 1.4) / 1.2, 0, 1) * .12
        for i in range(3):
            for j in range(7):
                if (i, j) in ((2, 1), (2, 2), (1, 5), (2, 5), (2, 4)): continue
                p = [(xs[i], *H(an[j], 1.03)), (xs[i + 1], *H(an[j], 1.03)), (xs[i + 1], *H(an[j + 1], 1.03)), (xs[i], *H(an[j + 1], 1.03))]; t = q.uniform(.9, 1.05); s.dort(*p[::-1], 'bez', renk=A(BZ) * t, uvo=1.6, ruzgar=WR); s.dort(*p, 'bez', renk=A(BZ) * t * .8, uvo=1.6, ruzgar=WR)
        sandik(s, -1.0, .1, z, .8, .7, .6, 10); torba(s, -.1, .3, z, .4, 2); torba(s, .4, -.2, z, .38, 3); s.kiris((L, -.35, z - .18), (L + 1.9, -.12, .14), .09, .09, renk=AHS2); s.kiris((L, .35, z - .18), (L + 1.9, .12, .14), .09, .09, renk=AHS2); s.kiris((1.25, -1.15, .62), (1.25, 1.15, .62), .12, .12, renk=AHS2); s.kiris((-1.25, -1.15, .62), (-1.25, 1.15, .62), .12, .12, renk=AHS2)
    teker(-1.25, 1.08, .66, .66); teker(1.25, 1.10, .60, .60); teker(-1.25, -1.06, .60, .66, yat=6); teker(1.75, -1.75, .10, .60, yat=-82, kir=True); s.tas_(.7, -1.35, .1, .3, 'bez', tohum=4, yumusak=True, renk=(1.2, 1.08, .86), lod='0'); s.carp_kutu(.05, 0, 3.7, 1.9, -.3, 1.30); s.carp_kutu(-.55, .12, 2.55, 1.5, 1.2, 2.40); return s
if __name__ == '__main__':
    for a in sys.argv[1:]: t = time.time(); s = globals()[a](); s.yaz(uzak=6.0 if a == 'kervansaray' else 5.0, ornek=28 if a == 'kervansaray' else 40, bolkat=2.6 if a == 'kervansaray' else 1.0, **(dict(hassas=.005, uvh=1 / 256) if a == 'kervansaray' else dict(hassas=.0045, uvh=1 / 500))); print(f'  {a} {time.time() - t:.1f} sn')
