"""Değirmentepe modelleri: degirmen, kanat, samanlik, kuru_duvar, korkuluk, davul, ot_yigini, basak.  bl/bin/python ym_degirmen.py degirmen kanat ..."""
import sys, time; from ym_ev import *
BEYAZ = (1.26, 1.24, 1.18); GRI = (1.27, 1.24, 1.2); SAMAN = (1.27, 1.2, .95); GOBEK = 14.0; KOL = 4.85  # göbek yüksekliği, eksenden öne uzaklığı
def saz_ov(o, r, g): return A([o * (r / 255) ** 2, 0, 0])
def cuval(s, x, y, z, r=.42, don=0, renk=(1.2, 1.1, .92), tohum=0, yat=False, lod='h'):
    q = np.random.default_rng(tohum + 5); n = 14; i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5**.5) * i; D = np.stack([np.cos(th) * np.sin(ph) * .85, np.sin(th) * np.sin(ph) * .66, np.cos(ph) * 1.15], 1) * q.uniform(.9, 1.08, (n, 1)) * r
    if yat: D = D[:, [2, 1, 0]] * A([1, 1, .8])
    c, n_ = math.cos(math.radians(don)), math.sin(math.radians(don)); D = np.stack([D[:, 0] * c - D[:, 1] * n_, D[:, 0] * n_ + D[:, 1] * c, D[:, 2]], 1); D[:, 2] = np.maximum(D[:, 2], -r * (.95 if not yat else .55)); s.kabuk_(D + A([x, y, z + r * (.95 if not yat else .55)]), 'bez', yumusak=True, renk=renk, lod=lod)
    if not yat: s.cevir([(r * .16, z + r * 1.98), (r * .30, z + r * 2.28)], 6, 'bez', (x, y, 0), ust=True, renk=A(renk) * .9, lod='0')
def degirmen():
    s = Yapi('degirmen', 21); R = [(4.28, 2.3), (3.92, 5.0), (3.62, 7.8), (3.42, 10.3), (3.36, 12.3)]; rz = lambda z: float(np.interp(z, [q[1] for q in R], [q[0] for q in R]))
    kt = kir_duvar(1.0, .66, 2.2, TASR); kb = lambda V: A(BEYAZ)[None] * (.80 + .20 * np.clip((V[:, 2:3] - 2.2) / 3.5, 0, 1) - .10 * np.clip((V[:, 2:3] - 10.8) / 1.5, 0, 1))
    s.cevir([(5.0, -3.2), (4.78, 0), (4.58, 1.15), (4.42, 2.3)], 20, 'tas', renk=kt, yum=(1, 2), lod='0'); s.cevir([(4.95, -3.2), (4.42, 2.3)], 12, 'tas', renk=kt, lod='1'); s.cevir([(4.62, 2.14), (4.62, 2.42), (4.24, 2.42)], 20, 'blok', renk=(1.27, 1.2, 1.08), lod='0')
    s.cevir(R, 20, 'siva', renk=kb, yum=(1, 2, 3), uvo=5.2, vv=(.825, .985, .825, .985, .84), lod='0'); s.cevir([R[0], R[2], R[4]], 12, 'siva', renk=kb, yum=(1,), uvo=5.2, vv=(.825, .985, .825), lod='1') # dokunun temiz kuşağı, aynalı
    for don, z, en, bo, t in ((-18, 5.6, 1.5, .95, 1), (64, 8.3, 1.25, 1.2, 2), (-75, 10.6, 1.4, .8, 3), (128, 3.4, 1.8, 1.1, 4), (178, 10.9, 1.3, .9, 5), (238, 6.0, 1.6, 1.2, 6), (18, 11.4, .9, .6, 7)): # sıvası dökülmüş yerler: alttaki taş görünür
        q = np.random.default_rng(t); n = 9; hal = [(math.cos(a) * en / 2 * q.uniform(.7, 1.1), math.sin(a) * bo / 2 * q.uniform(.7, 1.1)) for a in np.arange(n) / n * 2 * math.pi]; pt = lambda u, v, o=.03: A([math.sin(math.radians(don) + u / rz(z + v)) * (rz(z + v) + o), -math.cos(math.radians(don) + u / rz(z + v)) * (rz(z + v) + o), z + v]); s.ekle([[pt(0, 0), pt(*hal[i]), pt(*hal[(i + 1) % n])] for i in range(n)], 'tas', renk=(1.15, 1.02, .88), lod='0')
    # başlık altı: kiriş halkası ve taşıyıcı uçlar
    s.cevir([(3.36, 12.05), (3.80, 12.35), (3.80, 12.72), (3.2, 12.72)], 20, 'kiris', renk=AHS2, boyuna=True, lod='0'); s.cevir([(3.36, 12.05), (3.80, 12.72)], 12, 'kiris', renk=AHS2, lod='1')
    for i in range(20): a = (i + .5) / 20 * 360; [s.kutu(-.11, .11, -4.12, -3.3, 12.42, 12.66, 'kiris', yuz='xXyz', renk=AHS, lod='0') for _ in [0] if s._M.append(s.M @ T(0, 0, 0, a)) is None]; s._M.pop()
    # külah: gri tahta kiremit
    kk = lambda V: A(GRI)[None] * (.86 + .2 * np.clip((V[:, 2:3] - 12.4) / 4, 0, 1)); s.cevir([(4.22, 12.50), (3.35, 13.55), (2.05, 15.05), (.95, 16.35), (.18, 17.15)], 20, 'padavra', renk=kk, yum=(1, 2, 3), lod='0'); s.cevir([(4.22, 12.50), (2.05, 15.05), (.18, 17.15)], 12, 'padavra', renk=kk, yum=(1,), lod='1'); s.cevir([(3.6, 12.55), (4.22, 12.47)][::-1], 20, 'tahta', renk=(1.1, 1, .95)); s.cevir([(.20, 17.05), (.26, 17.3), (.14, 17.5), (0, 17.56)], 8, 'kiris', renk=AHS2, yum=(1, 2))
    # öndeki mil yuvası: küçük kalkan çatı, mil
    y0, y1 = -3.95, -1.2; s.cek([(-1.0, 12.7), (1.0, 12.7), (1.0, 14.75), (0, 15.75), (-1.0, 14.75)], y0, y1, 'tahta', renk=GRI, atla=(0,)); [s.cita(sg * .92, 12.7, sg * .92, 14.8, .2, .07, y=y0, renk=AHS2, lod='0') for sg in (-1, 1)]
    for sg in (-1, 1): q = [(sg * 1.38, y0 - .45, 14.42), (sg * 1.38, y1, 14.42), (0, y1, 15.92), (0, y0 - .45, 15.92)]; s.dort(*(q if sg > 0 else q[::-1]), 'padavra', renk=GRI); s.dort(*[(a, b, c - .1) for a, b, c in (q[::-1] if sg > 0 else q)], 'tahta', renk=(1.1, 1, .95)); s.kiris((sg * 1.40, y0 - .46, 14.38), (0, y0 - .46, 15.90), .09, .2, (0, 0, 1), renk=AHS2)
    s.boru([(0, -1.5, GOBEK), (0, -KOL - .1, GOBEK)], .30, 8, 'kiris', renk=AHS2); s.cevir([(.42, 0), (.42, .16), (.3, .16)], 10, 'demir') if False else None
    # kapı, pencereler, balkon
    tap = lambda z: math.degrees(math.atan2(rz(z) - rz(z + 1), 1.0)) if z > 2.4 else 4.5
    s.kutu(-1.35, 1.35, -5.6, -4.2, -.8, .22, 'kaldirim', yuz='xXyZ', renk=(1.2, 1.15, 1.05)); s.pkutu(-1.05, 1.05, -5.15, -4.2, .1, .42, 'kaldirim', .05, renk=(1.25, 1.2, 1.1), lod='0')
    with s.yer(0, -4.62, .32, 0): kapi(s, 0, 1.5, 2.1, derin=.3, renk=YESIL, isik=.9, cerceve=(1.27, 1.18, 1.0))
    def pen(don, z, w=.7, h=1.0, isik=0, kep='acik', boya=YESIL):
        with s.yer(M=s.M @ T(0, 0, 0, don) @ T(0, -rz(z + h / 2) - .02, 0) @ T(0, 0, z) @ Rx(-tap(z)) @ T(0, 0, -z)): pencere(s, 0, z, w, h, isik=isik, kep=kep, boya=boya, kay=int(z), dog=AHS2, ince=True)
    pen(38, 4.1, isik=1); pen(-34, 6.6, isik=1); pen(150, 5.2, isik=1); pen(205, 8.6, isik=1); pen(22, 9.2, .62, .9, isik=1, kep='yari'); pen(-120, 9.4, isik=0); pen(100, 8.9, isik=0, kep='kapali')
    with s.yer(0, 0, 0, -88): # yan balkon: halat merdiveni olan küçük sahanlık
        zb = 5.0; r = rz(zb); s.kutu(-1.3, 1.3, -r - 1.25, -r + .3, zb - .14, zb, 'tahta', renk=GRI); s.kiris((-1.25, -r - 1.2, zb - .2), (1.25, -r - 1.2, zb - .2), .16, .18, renk=AHS2); [s.kiris((x, -r - 1.15, zb - .2), (x, -r + .05, zb - 1.5), .15, .15, (1, 0, 0), renk=AHS2, uc=False) for x in (-1.05, 1.05)]
        for x in (-1.24, 1.24): s.kiris((x, -r - 1.18, zb), (x, -r - 1.18, zb + 1.0), .1, .1, (1, 0, 0), renk=AHS2, uc=False); s.kiris((x, -r - 1.18, zb + .95), (x, -r + .05, zb + .95), .08, .08, renk=AHS2, uc=False)
        s.kiris((-1.28, -r - 1.18, zb + .95), (1.28, -r - 1.18, zb + .95), .09, .09, renk=AHS2); s.kiris((-1.28, -r - 1.18, zb + .5), (1.28, -r - 1.18, zb + .5), .06, .07, renk=AHS2, lod='0')
        with s.yer(M=s.M @ T(0, -r - .02, 0)): s.kutu(-.5, .5, -.08, 0, zb, zb + 1.9, 'bez', yuz='xXyZ', renk=YESIL); s.cita(-.57, zb, -.57, zb + 2.0, .14, .12, renk=AHS2); s.cita(.57, zb, .57, zb + 2.0, .14, .12, renk=AHS2); s.cita(-.66, zb + 2.0, .66, zb + 2.0, .16, .14, renk=AHS2); s.cita(0, zb + .05, 0, zb + 1.85, .05, .1, renk=KOYU, lod='0', yalin=True)
        fener(s, .95, -r - .6, zb + 1.35, .5, kol=None); s.kiris((.95, -r + .7, zb + 1.95), (.95, -r - .7, zb + 1.95), .06, .06, k='demir', lod='0'); s.kiris((.95, -r - .6, zb + 1.8), (.95, -r - .6, zb + 1.95), .03, .03, (1, 0, 0), 'demir', uc=False, lod='0')
        for x in (-.55, -.05): s.kiris((x - .45, -r - 2.45, -.2), (x - .45, -r - 1.3, zb + .3), .08, .1, (1, 0, 0), renk=AHS2, uc=False) # dayalı merdiven
        for j in range(9): t = (j + .7) / 10; yy, z = -r - 2.45 + 1.15 * t * 1.0, -.2 + (zb + .5) * t; s.kiris((-1.0, yy, z), (-.5, yy, z), .05, .06, renk=AHS2, uc=False, lod='0')
        s.carp_kutu(0, -r - .5, 2.6, 1.55, zb - .4, zb); s.carp_rampa(-.75, -r - 1.85, .8, 1.3, -.5, 0, zb - .2, ince=True)
    fener(s, 1.25, -4.95, 2.05, .56, kol=None); s.kiris((1.25, -4.3, 2.72), (1.25, -5.05, 2.72), .07, .07, k='demir', lod='0'); s.kiris((1.25, -4.95, 2.55), (1.25, -4.95, 2.72), .03, .03, (1, 0, 0), 'demir', uc=False, lod='0')
    # dibinde: değirmen taşları, un çuvalları
    for a, r, e, ya in ((-46, .82, .26, 14), (-58, .78, .24, 20)):
        with s.yer(M=s.M @ T(0, 0, 0, a) @ T(0, -4.95, r * .97) @ Rx(90 - ya)): s.cevir([(r, 0), (r, e), (.16, e)], 14, 'mermer', renk=(.86, .82, .76)); s.cevir([(.16, e), (.16, .02), (0, .02)], 8, 'demir', lod='0'); s.cevir([(r, 0), (0, 0)][::-1], 14, 'mermer', renk=(.7, .7, .66), lod='0')
    with s.yer(0, 0, 0, 52): cuval(s, 0, -5.15, 0, .42, 10, tohum=1); cuval(s, .85, -5.05, 0, .40, 60, tohum=2); cuval(s, .42, -5.6, 0, .36, 20, tohum=3, yat=True); cuval(s, .45, -5.05, .74, .34, 80, tohum=4, yat=True)
    s.bukul(.05, 4.5, 21, yat=(-.004, .002))
    s.carp_silindir(0, 0, 4.55, -3.2, 2.42); s.carp_silindir(0, 0, 3.95, 2.0, 7.0); s.carp_silindir(0, 0, 3.55, 6.8, 12.4)
    for z in np.arange(12.72, 17.2, .32): r = float(np.interp(z - .10, [12.50, 13.55, 15.05, 16.35, 17.15], [4.22, 3.35, 2.05, .95, .25])); s.carp_silindir(0, 0, r, z - .8, z)
    s.carp_kutu(0, -2.6, 2.05, 2.7, 12.5, 14.45); [s.carp_rampa(sg * .69, -2.8, 3.2, 1.38, 14.0, 14.42, 15.92, 90 * sg) for sg in (-1, 1)] # mil yuvasının çatısı
    s.carp_silindir(0, 0, .3, 16.5, 17.5); s.carp_kutu(0, -4.9, 2.6, 1.0, -.8, .4)
    s.ek['gobek'] = [0, GOBEK, KOL]; return s
def kanat():
    """dört yelken kanadı; kökeni göbek, düzlemi xz, önü -y. Oyun y ekseninde (glTF z) döndürür"""
    s = Yapi('kanat', 22); L = 10.0; r0, r1, w = 2.3, 9.75, 1.8; bur = lambda r: math.radians(15 - 9 * (r - r0) / (r1 - r0)); N = 10; rr = np.linspace(r0, r1, N + 1)
    bez = [[1, 1, 1, 1, 0, 1, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1, 0, 0, 0, 0], [0, 0, 1, 1, 0, 0, 0, 1, 1, 0], [1, 1, 1, 0, 1, 1, 1, 1, 0, 0]]
    s.kutu(-.52, .52, -.62, .52, -.52, .52, 'kiris', renk=AHS2); s.kutu(-.58, .58, -.44, -.30, -.58, .58, 'demir', renk=(1.2, 1.1, 1.05), lod='0'); s.kutu(-.58, .58, .2, .34, -.58, .58, 'demir', renk=(1.2, 1.1, 1.05), lod='0')
    with s.yer(M=T(0, -.62, 0) @ Rx(90)): s.cevir([(.34, 0), (.30, .35), (.16, .75), (0, .85)], 10, 'demir', renk=(1.27, 1.2, 1.1), yum=(1, 2))
    for k in range(4):
        with s.yer(M=Ry(90 * k) @ T(0, -.12 if k % 2 else .12, 0)):
            P = lambda x, r: A([x * math.cos(bur(r)), -x * math.sin(bur(r)), r]) # burulma: kanat pervane gibi hafif bükük
            for a, b, e0, e1 in ((.2, 5.0, .36, .30), (5.0, L, .30, .16)): e = (e0 + e1) / 2; s.kiris((0, 0, a), (0, 0, b), e, e, (0, 1, 0), renk=AHS2, uc=b == L)
            for x, e in ((w, .10), (w * .5, .08), (-.42, .08)): [s.kiris(P(x, a), P(x, b), e, .07, (0, 1, 0), renk=AHS2, uc=False, lod='h' if x == w else '0') for a, b in ((r0, (r0 + r1) / 2), ((r0 + r1) / 2, r1))]
            for i, r in enumerate(rr): s.kiris(P(-.42, r), P(w + .06, r), .075, .08, (0, 1, 0), renk=AHS2, lod='0'); q = (P(-.42, r) + A([0, 0, -.045]), P(w, r) + A([0, 0, -.045]), P(w, r) + A([0, 0, .045]), P(-.42, r) + A([0, 0, .045])); s.dort(*q, 'kiris', renk=AHS2, lod='1'); s.dort(*q[::-1], 'kiris', renk=AHS2, lod='1')
            q = [P(-.42, r0), P(-.10, r0), P(-.10, r1), P(-.42, r1)]; s.dort(*q, 'tahta', renk=GRI, nv=2); s.dort(*q[::-1], 'tahta', renk=GRI, nv=2) # rüzgâr tahtası
            for i in range(N):
                if not bez[k][i]: continue
                a, b = rr[i], rr[i + 1]; t = s.r.uniform(.92, 1.05); sark = A([0, .10, 0]); yirt = s.r.random() < .3; q = [P(.12, a), P(w - .04, a), P(w - .04 - (.7 if yirt else 0), b), P(.12, b)]; m = [(q[0] + q[1]) / 2 + sark, (q[3] + q[2]) / 2 + sark]; rk = A((1.27, 1.2, 1.06)) * t
                for u in ((q[0], m[0], m[1], q[3]), (m[0], q[1], q[2], m[1])): s.dort(*u, 'bez', renk=rk, uvo=1.6, isik=.13); s.dort(*u[::-1], 'bez', renk=rk * .95, uvo=1.6)
            s.kiris((0, -1.25, 0), (0, -.12, 5.4), .035, .035, (1, 0, 0), 'saz', uc=False, lod='0')
    return s
def kuru_duvar():
    """kuru taş duvar parçası: x boyunca 4 m, 1.15 m yüksek; uç uca gelince kesintisiz"""
    s = Yapi('kuru_duvar', 23); q = np.random.default_rng(4); L, e = 2.06, .30; rk = kir_duvar(1.05, .70, .9, (1.2, 1.12, 1.0)); h = .86
    for sg, don in ((1, 0), (-1, 180)):
        with s.yer(0, 0, 0, don): s.dort((-L, -e - .10, -1.0), (L, -e - .10, -1.0), (L, -e, h), (-L, -e, h), 'tas', nu=3, nv=2, renk=rk, lod='h')
    s.dort((-L, -e, h), (L, -e, h), (L, e, h), (-L, e, h), 'tas', renk=(1.1, 1.05, .95)); s.dort((L, -e - .1, -1), (L, e + .1, -1), (L, e, h), (L, -e, h), 'tas', renk=rk); s.dort((-L, e + .1, -1), (-L, -e - .1, -1), (-L, -e, h), (-L, e, h), 'tas', renk=rk); x = -L + .05
    while x < L - .15: # üstünde yana yatık iri kapak taşları
        w = q.uniform(.34, .62); w = min(w, L - x + .05); z = q.uniform(.24, .40); a = q.uniform(-.14, .14); p = [(x + .02, h - .06), (x + w - .02, h - .06), (x + w - .05 + a, h + z), (x + .08 + a, h + z * q.uniform(.75, 1.05))]; d = q.uniform(-.05, .06); t = q.uniform(.86, 1.14); s.cek(p, -e - .07 + d, e + .07 + d, 'kaya', arka=True, atla=(0,), renk=A((1.25, 1.17, 1.05)) * t, uvo=2.6, lod='0'); x += w
    s.kutu(-L, L, -e, e, h, h + .24, 'kaya', yuz='xXyYZ', renk=(1.15, 1.08, .98), lod='1', uvo=2.6); s.carp_kutu(0, 0, 2 * L, .72, -1.0, h + .28); return s
def samanlik():
    """samanlık: taş taban, tahta kaplama, kalın saz çatı, içinden ışık vuran açık kapı"""
    s = Yapi('samanlik', 24); X, Y, h, tp = 6.0, 3.5, 3.0, 6.5; rk = kir_duvar(1.0, .66, 1.2, TASR); E = 1.0
    for don, W, D in ((0, X, Y), (90, Y, X), (180, X, Y), (270, Y, X)):
        with s.yer(0, 0, 0, don):
            s.dort((-W - .18, -D - .18, -2.6), (W + .18, -D - .18, -2.6), (W + .12, -D - .12, 0), (-W - .12, -D - .12, 0), 'tas', renk=rk, bol=6)
            for a, b in (((-W - .12, -1.7), (1.7, W + .12)) if don == 0 else ((-W - .12, W + .12),)): s.dort((a, -D - .12, 0), (b, -D - .12, 0), (b, -D - .08, .95), (a, -D - .08, .95), 'tas', renk=rk, bol=3); s.dort((a, -D - .08, .95), (b, -D - .08, .95), (b, -D, .97), (a, -D, .97), 'tas', renk=(1.2, 1.1, 1))
            with s.yer(0, -D, 0, 0):
                bos = 1.7 if don == 0 else 0; ps = [(-W, -bos), (bos, W)] if bos else [(-W, W)]
                for a, b in ps: s.dort((a, 0, .95), (b, 0, .95), (b, 0, h), (a, 0, h), 'tahta', renk=GRI, bol=2.2)
                for x in ([-W + .15, -W / 2 - .3, W / 2 + .3, W - .15] if don % 180 == 0 else [-W + .15, 0, W - .15]): s.cita(x, .95, x, h, .24, .09, renk=AHS2)
                [s.cita(a, 1.02, b, 1.02, .2, .1, renk=AHS2, lod='0') for a, b in ps]; s.cita(-W, h - .1, W, h - .1, .24, .10, renk=AHS2)
                if don % 180: # kalkan duvarı
                    s.ekle([[(-W, 0, h), (W, 0, h), (0, 0, tp - .3)]], 'tahta', renk=GRI); s.cita(0, h, 0, tp - .4, .2, .08, renk=AHS2, lod='0'); s.cita(-W * .5, h + .1, 0, h + (tp - h) * .5, .16, .07, renk=AHS2, lod='0'); s.cita(W * .5, h + .1, 0, h + (tp - h) * .5, .16, .07, renk=AHS2, lod='0')
    # öndeki büyük kapı: içeride samanlar ve ışık
    b, zk = 1.7, 2.95; yi = -Y + 1.9; s.dort((-b, yi, 0), (b, yi, 0), (b, yi, zk), (-b, yi, zk), 'tahta', renk=(1.1, .9, .7), bol=1.5); s.dort((-b, -Y, 0), (-b, yi, 0), (-b, yi, zk), (-b, -Y, zk), 'tahta', renk=(1.1, .9, .7)); s.dort((b, yi, 0), (b, -Y, 0), (b, -Y, zk), (b, yi, zk), 'tahta', renk=(1.1, .9, .7)); s.dort((-b, -Y - .1, .03), (b, -Y - .1, .03), (b, yi, .03), (-b, yi, .03), 'saz', renk=SAMAN)
    for x, y, r, z, t in ((-.9, yi - .1, 1.05, .0, 1), (.75, yi + .1, 1.15, .1, 2), (0, yi + .2, .9, .9, 3), (-1.2, -Y - .35, .55, -.05, 4)): s.tas_(x, y, z, (r, r * .8, r), 'saz', bas=.95, tohum=t, n=18, yumusak=True, renk=SAMAN)
    s.kiris((-b - .14, -Y - .06, 0), (-b - .14, -Y - .06, h), .3, .26, (1, 0, 0), renk=AHS2, uc=False); s.kiris((b + .14, -Y - .06, 0), (b + .14, -Y - .06, h), .3, .26, (1, 0, 0), renk=AHS2, uc=False)
    for sg, a in ((-1, 104), (1, 118)): # açık kanatlar
        with s.yer(sg * (b + .02), -Y - .12, 0, sg * a if sg > 0 else -a):
            x0, x1 = (0, -b) if sg > 0 else (0, b); x0, x1 = min(x0, x1), max(x0, x1); s.kutu(x0, x1, -.05, .05, .06, zk - .05, 'tahta', yuz='xXyY', renk=GRI); s.cita(x0 + .06, .4, x1 - .06, zk - .5, .14, .10, renk=AHS2, lod='0'); s.cita(x0, .35, x1, .35, .16, .10, renk=AHS2, lod='0'); s.cita(x0, zk - .4, x1, zk - .4, .16, .10, renk=AHS2, lod='0')
    fener(s, 0, -Y + .55, 1.95, .6, kol=h - .1, renk='sicak'); s.isikla(0, -Y + 1.0, 1.7, 4.2, .75, 'a'); s.dort((-b + .15, yi - .01, .1), (b - .15, yi - .01, .1), (b - .3, yi - .01, 2.4), (-b + .3, yi - .01, 2.4), 'cam', uv=None, isik=.30, renk=(.5, .4, .3)) if False else None
    # saz çatı: kalın, uçları yuvarlanmış
    ex, ey, zs, kal = X + .7, Y + E, h - .42, .34; eg = (tp - zs) / ey
    kk = lambda V: A(SAMAN)[None] * (.78 + .30 * np.clip((V[:, 2:3] - zs) / 3.5, 0, 1) + .05 * np.sin(V[:, 0:1] * 1.9))
    for sg in (-1, 1):
        q = lambda y, z: [(-ex * sg * -1 if False else -ex, sg * y, z), (ex, sg * y, z)]; P = [(ey, zs - .02), (ey + .10, zs + kal * .55), (ey * .52, zs + kal + (ey * .48) * eg), (0, tp + kal)]
        for (ya, za), (yb, zb) in zip(P[:-1], P[1:]): a0, a1 = (-ex, sg * ya, za), (ex, sg * ya, za); b0, b1 = (-ex, sg * yb, zb), (ex, sg * yb, zb); s.dort(*((a0, a1, b1, b0) if sg < 0 else (a1, a0, b0, b1)), 'saz', bol=2.4, renk=kk)
        a0, a1, b1, b0 = (-ex, sg * ey, zs - .02), (ex, sg * ey, zs - .02), (ex, 0, tp - .25), (-ex, 0, tp - .25); s.dort(*((a1, a0, b0, b1) if sg < 0 else (a0, a1, b1, b0)), 'tahta', renk=(1.1, 1, .9), bol=4)
        for x, d in ((-ex, -1), (ex, 1)): a, b_, c, e = (x, sg * ey, zs - .02), (x, sg * (ey + .1), zs + kal * .55), (x, 0, tp + kal), (x, 0, tp - .25); s.dort(*((a, b_, c, e) if (sg > 0) == (d > 0) else (e, c, b_, a)), 'saz', renk=A(SAMAN) * .85, nu=1, nv=3) if False else s.dort(*((b_, c, e, a) if (sg > 0) == (d > 0) else (a, e, c, b_)), 'saz', renk=A(SAMAN) * .85)
        for x in (-ex - .02, ex + .02): s.kiris((x, sg * (ey + .02), zs - .1), (x, 0, tp + .02), .10, .22, renk=AHS2)
    s.boru([(-ex - .05, 0, tp + kal), (0, 0, tp + kal - .06), (ex + .05, 0, tp + kal)], [.26, .23, .26], 7, 'saz', renk=A(SAMAN) * 1.05)
    for i in range(6): x = -ex + .7 + i * (2 * ex - 1.4) / 5; [s.kiris((x, sg * .06, tp + kal + .18), (x + .1, sg * 1.25, tp + kal - 1.25 * eg + .12), .07, .07, renk=AHS2, lod='0') for sg in (-1, 1)] # rüzgâra karşı bastırma çıtaları
    s.kiris((X + .2, 0, tp - .9), (X + 1.35, 0, tp - .9), .16, .2, renk=AHS2); s.boru([(X + 1.15, 0, tp - 1.0), (X + 1.15, 0, tp - 2.9)], .025, 4, 'saz', kapak=(False, False), lod='0'); s.tas_(X + 1.15, 0, tp - 3.1, .24, 'bez', renk=(1.2, 1.1, .9), tohum=6, yumusak=True, lod='0')
    with s.yer(X, 0, 0, 90): s.kutu(-.75, .75, -.10, 0, h + .35, h + 1.95, 'bez', yuz='xXyzZ', renk=YESIL); s.cita(0, h + .35, 0, h + 1.95, .06, .13, renk=KOYU, lod='0', yalin=True)
    s.bukul(.07, 4.0, 24, yat=(.006, .004))
    s.carp_kutu(0, 0, 2 * X + .2, 2 * Y + .2, -2.6, h); [s.carp_rampa(0, sg * ey / 2, 2 * ex, ey + .1, zs - .3, zs + kal, tp + kal, 0 if sg < 0 else 180) for sg in (-1, 1)]; return s
def ot_yigini():
    """direkli saman yığını"""
    s = Yapi('ot_yigini', 25); rk = lambda V: A(SAMAN)[None] * (.70 + .34 * np.clip(V[:, 2:3] / 2.4, 0, 1) + .06 * np.sin(V[:, 0:1] * 3 + V[:, 1:2] * 2)); s.cevir([(1.35, -.5), (1.62, .35), (1.66, 1.0), (1.30, 1.85), (.62, 2.55), (.10, 2.95)], 11, 'saz', yum=(1, 2, 3, 4), renk=rk, lod='0'); s.cevir([(1.4, -.5), (1.66, .9), (1.2, 1.95), (.10, 2.95)], 7, 'saz', yum=(1, 2), renk=rk, lod='1')
    s.kiris((.03, 0, 2.7), (.1, .02, 3.55), .09, .09, (1, 0, 0), renk=AHS2); q = np.random.default_rng(3)
    for i in range(16): # dışarı taşan tutamlar
        a = q.random() * 6.28; z = q.uniform(.1, 2.2); r = float(np.interp(z, [0, .35, 1.0, 1.85, 2.55], [1.5, 1.62, 1.66, 1.3, .62])) - .03; c, d = math.cos(a), math.sin(a); p = A([c * r, d * r, z]); t = A([-d, c, 0]) * .10; u = p + A([c * .22, d * .22, -.20]); s.ekle([[p - t, u, p + t], [p + t, u, p - t]][:1] if False else [[p - t, u, p + t], [p + t, u, p - t]], 'saz', renk=A(SAMAN) * q.uniform(.8, 1.1), lod='0')
    s.tas_(1.7, -.7, .05, (.45, .4, .32), 'saz', tohum=2, yumusak=True, renk=A(SAMAN) * .95, lod='0'); s.bukul(.12, 2.2, 25, yat=(.03, .01)); [s.carp_silindir(0, 0, r, -.5, z) for r, z in ((1.6, 1.15), (1.45, 1.5), (1.25, 1.82), (1.0, 2.12), (.75, 2.42), (.45, 2.7), (.2, 2.95))]; return s
def basak():
    """ayakta buğday: 4 x 2.6 m, x boyunca sıralar. Her sıra üst kenarı diş diş tek şerit (dokusu dikey saplar), aralara ağır başlar serpili. Rüzgârda dalgalanır. Tek yüzlüdür: yerleşim dosyası malzemesini çift yüzlü yapar"""
    s = Yapi('basak', 26); q = np.random.default_rng(8); R = A((1.27, 1.10, .70)); vz = lambda z: .085 + np.clip(z, 0, 1.25) / 1.25 * .155 # dokunun tek saz katında kal: yatay bant çıkmasın
    def sira(y, dis, h0, h1, lod, ton, kisa=1.0):
        P, C = [], []; n = dis if lod == '0' else 0; x = -2.05; k = []
        while n and x < 2.0: w = 4.1 / n * q.uniform(.7, 1.3); k.append((x, x + w)); x += w
        for x0, x1 in k:
            u = abs((x0 + x1) / 2) / 2.05; h = q.uniform(h0, h1) * kisa * (1 - .42 * max(0, (u - .80) / .20) ** 1.3); o = q.uniform(-.05, .05); eg = q.uniform(-.09, .12); om = h * q.uniform(.50, .74); a, b_ = A([x0 - .015, y + o, -.55]), A([x1 + .015, y + o, -.55]); c, e = A([x1 + .02, y + o * 1.4, om]), A([x0 - .02, y + o * 1.4, om]); t = A([(x0 + x1) / 2 + eg, y + o * 1.8, h]); al, or_, us = ton * .46, ton * .86, ton * 1.22
            for f, cc in (([a, b_, c], (al, al, or_)), ([a, c, e], (al, or_, or_)), ([e, c, t], (or_, or_, us))): P += [f]; C += [[[v] * 3 for v in cc]]
            if lod == '0' and q.random() < .42: # öne eğilmiş ağır başak
                b0 = A([(x0 + x1) / 2 + q.uniform(-.05, .05), y - .06, h * q.uniform(.72, .92)]); d = A([q.uniform(-.09, .12), q.uniform(-.10, .02), .24]); w = A([.035, 0, 0]); m = b0 + d * .45
                for f in ([b0, m + w, b0 + d], [b0, b0 + d, m - w]): P += [f]; C += [[[ton * 1.27] * 3] * 3]
        if lod == '1': # uzak: sıranın gövdesi tek şerit, yalnız diş diş uçlar ayrı üçgen
            xs = np.linspace(-2.07, 2.07, 4); om = [q.uniform(.56, .70) * h1 * kisa * (.80 if i in (0, 3) else 1.0) for i in range(4)]; al, or_, us = ton * .46, ton * .88, ton * 1.22; yo = q.uniform(-.04, .04)
            for i in range(3): a, b_, c, e = A([xs[i], y, -.55]), A([xs[i + 1], y, -.55]), A([xs[i + 1], y + yo, om[i + 1]]), A([xs[i], y + yo, om[i]]); P += [[a, b_, c], [a, c, e]]; C += [[[al] * 3, [al] * 3, [or_] * 3], [[al] * 3, [or_] * 3, [or_] * 3]]
            ke = np.concatenate([[-2.07], np.sort(q.uniform(-1.95, 1.95, dis - 1) * .35 + np.linspace(-1.85, 1.85, dis - 1) * .65), [2.07]]); yk = lambda x_: float(np.interp(x_, xs, om))
            for x0, x1 in zip(ke[:-1], ke[1:]): u = abs((x0 + x1) / 2) / 2.05; h = max(q.uniform(h0, h1) * kisa * (1 - .42 * max(0, (u - .80) / .20) ** 1.3), yk((x0 + x1) / 2) + .10); P += [[A([x0 - .02, y + yo, yk(x0) - .03]), A([x1 + .02, y + yo, yk(x1) - .03]), A([(x0 + x1) / 2 + q.uniform(-.08, .11), y + yo * 1.6, h])]]; C += [[[or_] * 3, [or_] * 3, [us] * 3]]
        P = A(P); C = A(C).reshape(-1, 3) * R; V = P.reshape(-1, 3); uv = np.stack([V[:, 0] / .95 + y * .37, vz(V[:, 2])], 1).reshape(-1, 3, 2); s.ekle(P, 'saz', uv=uv, renk=lambda _: C, N=np.tile(A([0, 0, 1.0]), (len(P) * 3, 1)).reshape(-1, 3, 3), ruzgar=lambda V: np.clip(V[:, 2] / 1.2, 0, 1) ** 1.4 * .9, lod=lod)
    for j in range(5): sira(-1.04 + j * .52, 40, .82, 1.27, '0', q.uniform(.90, 1.08), .80 if j in (0, 4) else 1.0)
    for j in range(3): sira(-.92 + j * .92, 18, .86, 1.24, '1', q.uniform(.92, 1.05), .90 if j in (0, 2) else 1.0)
    return s
def korkuluk():
    """korkuluk, 2.3 m: yırtık palto, çuval baş, geniş şapka; gözleri toprağın sahibinin renginde yanar. Önü -y"""
    s = Yapi('korkuluk', 27); q = np.random.default_rng(5); PAL = (.95, .66, .52); s.kiris((0, .04, -.6), (0, .04, 2.0), .11, .11, (1, 0, 0), renk=AHS2); s.kiris((-1.02, .03, 1.52), (1.02, .03, 1.60), .08, .08, renk=AHS2)
    def et(n, prof, seg, k, renk, **kw): s.cevir(prof, seg, k, renk=renk, **kw)
    # palto: iki kat, eteği dilim dilim
    seg = 11; an = np.arange(seg + 1) / seg * 2 * math.pi; r3 = [(.30, 1.66), (.36, 1.30), (.30, 1.02), (.50, .62)]; G = [[A([math.cos(a) * r * 1.05, math.sin(a) * r * .72, z]) for a in an] for r, z in r3]; et_ = []
    for i in range(seg): zz = .62 - q.uniform(.12, .40); a = (an[i] + an[i + 1]) / 2; et_.append(A([math.cos(a) * .60, math.sin(a) * .45, zz]))
    P = []
    for k in range(3):
        for i in range(seg): a, b, c, d = G[k][i], G[k][i + 1], G[k + 1][i + 1], G[k + 1][i]; P += [[a, c, b], [a, d, c]]
    s.ekle(P, 'bez', renk=PAL, uvo=1.6, ruzgar=lambda V: np.clip((1.2 - V[:, 2]) / 1.0, 0, 1) * .35); F = [[G[3][i], et_[i], G[3][i + 1]] for i in range(seg)]; s.ekle(F + [f[::-1] for f in F], 'bez', renk=A(PAL) * .9, uvo=1.6, ruzgar=lambda V: np.clip((1.2 - V[:, 2]) / 1.0, 0, 1) * .45)
    s.boru([(-.40, 0, 1.0), (0, -.02, .97), (.40, 0, 1.0)], .03, 5, 'saz', renk=SAMAN, lod='0') if False else None; s.cevir([(.325, .98), (.325, 1.06)], 9, 'saz', renk=SAMAN, lod='0')
    for sg in (-1, 1): # kollar: yırtık yen, saman eller
        s.boru([(sg * .20, .02, 1.58), (sg * .58, .02, 1.52), (sg * .86, .02, 1.50)], [.17, .15, .19], 7, 'bez', renk=PAL, kapak=(False, False)); y = [A([sg * .84, .02 + math.sin(a) * .19, 1.50 + math.cos(a) * .19]) for a in np.arange(8) / 7 * 2 * math.pi]
        F = [[y[i], y[i] + A([sg * .05, 0, -q.uniform(.10, .30)]), y[i + 1]] for i in range(7)]; s.ekle(F + [f[::-1] for f in F], 'bez', renk=A(PAL) * .85, uvo=1.6, ruzgar=.3, lod='0')
        for i in range(6): a = i / 6 * 6.28; p = A([sg * .84, .02, 1.52]); u = p + A([sg * q.uniform(.22, .34), math.sin(a) * .16, math.cos(a) * .16 - .04]); t = A([0, math.cos(a), -math.sin(a)]) * .03; s.ekle([[p - t, u, p + t], [p + t, u, p - t]], 'saz', renk=SAMAN)
    # baş ve şapka
    s.cevir([(.10, 1.62), (.22, 1.74), (.245, 1.92), (.19, 2.08), (0, 2.12)], 10, 'bez', (0, -.03, 0), yum=(1, 2, 3), renk=(1.2, 1.0, .68), uvo=1.6); s.cevir([(.21, 1.62), (.12, 1.70)], 9, 'saz', (0, -.02, 0), renk=SAMAN, lod='0')
    with s.yer(M=T(0, -.02, 2.02) @ Ry(7) @ Rx(-9)): s.cevir([(.52, -.03), (.50, .0), (.23, .04), (.20, .20), (.12, .36), (0, .40)], 11, 'saz', yum=(3, 4), renk=(1.05, .9, .62)); s.cevir([(.23, .02), (.52, -.03)][::-1], 11, 'saz', renk=(.8, .7, .5)); s.cevir([(.237, .05), (.225, .12)], 11, 'bez', renk=KOK, lod='0')
    for sg in (-1, 1): s.ekle([[(sg * .095 + math.cos(a) * .045, -.262, 1.915 + math.sin(a) * .045 * 1.25) for a in (t, t + 2.09, t + 4.19)] for t in (0, .52)], 'mermer', isik=1.0); s.cita(sg * .095 - .07, 1.99 + sg * .012, sg * .095 + .07, 1.99 - sg * .012, .025, .0, y=-.262, k='demir', yalin=True, lod='0')
    for i in range(5): x = -.10 + i * .05; s.cita(x, 1.775 + (.012 if i % 2 else -.012), x + .028, 1.80 + (-.012 if i % 2 else .012), .016, 0, y=-.242, k='demir', yalin=True, lod='0')
    # kolunda bir karga
    with s.yer(.62, .03, 1.66, 60): kr = [(-.26, .04), (-.10, .10), (-.03, .0), (.02, .0), (.06, .08), (.15, .14), (.19, .22), (.27, .20), (.18, .28), (.11, .27), (.03, .20), (-.08, .16)]; [s.cek(kr, y, y, 'demir', yan=False, on=o, arka=not o, renk=(.8, .75, .85)) for y, o in ((-.04, True), (.04, False))]
    s.carp_silindir(0, 0, .32, -.3, 2.1, ince=True); return s
def davul():
    """büyük savaş davulu: ayaklı kütük gövde, gergi ipleri, iki tokmak. Derisi -y yanında (davulcu orada durur)"""
    s = Yapi('davul', 28); R, D = .92, .62; zc = 1.42; KIZ = (.92, .30, .22)
    with s.yer(M=T(0, 0, zc) @ Rx(82)): # z ekseni -> -y (hafif yukarı bakar)
        s.cevir([(R, -D), (R * 1.07, -D * .4), (R * 1.07, D * .4), (R, D)], 16, 'bez', renk=KIZ, yum=(1, 2)); s.cevir([(R * 1.05, D - .13), (R * 1.05, D + .02), (R * .97, D + .05)], 16, 'kiris', renk=AHS2, boyuna=True); s.cevir([(R * .97, -D - .05), (R * 1.05, -D - .02), (R * 1.05, -D + .13)], 16, 'kiris', renk=AHS2, boyuna=True)
        s.cevir([(R * .97, D + .04), (R * .5, D + .035), (0, D + .035)], 16, 'siva', renk=lambda V: A((1.27, 1.2, 1.02))[None] * np.where(np.hypot(V[:, 0:1], V[:, 2:3] - zc) < .3, .80, 1.0), uvo=8); s.cevir([(R * .97, -D - .04), (0, -D - .04)][::-1], 16, 'siva', renk=(1.1, 1.0, .85), uvo=8)
        for i in range(12): a, b = i / 12 * 6.2832, (i + .5) / 12 * 6.2832; f = lambda t, z, r: (math.cos(t) * r, math.sin(t) * r, z); [s.kiris(f(u, z0, R * 1.07), f(v, z1, R * 1.07), .035, .03, (math.cos(u), math.sin(u), 0), 'saz', renk=(1.27, 1.25, 1.1), uc=False, yan='bcd', lod='0') for u, v, z0, z1 in ((a, b, D - .1, -D + .1), (b, a + 6.2832 / 12, -D + .1, D - .1))]
        for i in range(8): a = (i + .5) / 8 * 6.2832; s.tas_(math.cos(a) * R * 1.06, math.sin(a) * R * 1.06, D - .05, .045, 'altin', n=8, tohum=i, lod='0')
    for sg in (-1, 1): s.kiris((sg * 1.02, -.75, -.3), (sg * .92, .12, zc + .12), .16, .18, renk=AHS2); s.kiris((sg * 1.02, .85, -.3), (sg * .92, -.05, zc + .12), .16, .18, renk=AHS2); s.kiris((sg * 1.02, -.62, .22), (sg * 1.02, .72, .22), .11, .13, renk=AHS2, lod='0')
    s.kiris((-1.05, .72, .24), (1.05, .72, .24), .12, .14, renk=AHS2); s.kiris((-1.05, -.6, .24), (1.05, -.6, .24), .12, .14, renk=AHS2, lod='0')
    for sg in (-1, 1): s.kiris((sg * 1.16, -.45, .95), (sg * 1.12, -.62, .25), .05, .05, renk=(1.27, 1.2, 1.1), lod='0'); s.tas_(sg * 1.165, -.43, 1.02, .11, 'bez', tohum=sg + 3, n=12, yumusak=True, renk=(1.2, 1.1, .9), lod='0')
    s.carp_kutu(0, 0, 2.1, 1.5, -.3, 2.3, ince=True); return s
if __name__ == '__main__':
    for a in sys.argv[1:]: t = time.time(); s = globals()[a](); s.yaz(ao_taban=dict(kuru_duvar=.62, korkuluk=.45, kanat=.45).get(a, .30)); print(f'  {a} {time.time() - t:.1f} sn')
