"""Sisliköy modelleri: ev1 cumbalı ev, ev2 cihannümalı konak, ev3 ahşap kaplı küçük ev, saat_kulesi, kuyu, kalas, isikli_cam, camasir.  bl/bin/python ym_koy.py ev1 [ev2 ...]"""
import sys, time; from ym_ev import *
def tas_kat(s, x0, x1, y0, y1, h, yat=.12, k='tas', renk=TASR, kose=True, alt=-1.2, hatil=(1.55,)):
    """taş zemin kat: tabana doğru genişler, iri köşe taşları, ahşap hatıl"""
    c = lambda z: yat * (1 - max(0, z) / h) if z >= 0 else yat; q = lambda z: [(x0 - c(z), y0 - c(z), z), (x1 + c(z), y0 - c(z), z), (x1 + c(z), y1 + c(z), z), (x0 - c(z), y1 + c(z), z)]; rk = kir_duvar(1.0, .66, 1.8, renk); z = [alt, 0, h * .52, h]
    for a, b in zip(z[:-1], z[1:]):
        p, u = q(a), q(b)
        for i in range(4): s.dort(p[i], p[(i + 1) % 4], u[(i + 1) % 4], u[i], k, bol=2.4 if a >= 0 else 20, renk=rk, lod='0', kay=(.31 * i + .1, .24) if k == 'siva' else None)
    p, u = q(alt), q(h)
    for i in range(4): s.dort(p[i], p[(i + 1) % 4], u[(i + 1) % 4], u[i], k, nv=2, bol=5, renk=rk, lod='1')
    if kose:
        for sx in (0, 1):
            for sy in (0, 1):
                z = -.3
                for j in range(5):
                    b = h / 5 * (1.0 + (.12 if j == 0 else 0)); m = z + b / 2; a = c(m) + .05; l, w = (.62, .40) if j % 2 else (.40, .62); X, Y = (x1 + a if sx else x0 - a), (y1 + a if sy else y0 - a); s.kutu(X - (l if sx else 0), X + (0 if sx else l), Y - (w if sy else 0), Y + (0 if sy else w), z + .02, min(z + b - .02, h - .02), 'blok', yuz=('X' if sx else 'x') + ('Y' if sy else 'y') + 'Z', renk=A(renk) * s.r.uniform(.92, 1.08) * A([1.04, 1, .88]), lod='0'); z += b
    for zz in hatil:
        a = c(zz)
        for don, W, D in ((0, x1 - x0, -y0), (90, y1 - y0, x1), (180, x1 - x0, y1), (270, y1 - y0, -x0)):
            with s.yer((x0 + x1) / 2 if don % 180 == 0 else 0, (y0 + y1) / 2 if don % 180 else 0, 0, don): s.cita(-W / 2 - a, zz, W / 2 + a, zz, .16, .05, y=-(D + (((y0 + y1) / 2 if don % 180 else (x0 + x1) / 2) * 0)) - a, renk=AHS, lod='0')
def odun(s, x0, x1, z0, sira, y=0.0, r=.11, boy=.55):
    """duvara dayalı istif odun: uçları görünen kütükler"""
    n = int((x1 - x0) / (2 * r))
    for j in range(sira):
        for i in range(n - (j % 2)):
            x, z = x0 + r + i * 2 * r + (j % 2) * r, z0 + r + j * r * 1.72; a = s.r.random() * 6; e = s.r.uniform(-.05, .05); p = [(x + r * math.cos(a + t), z + r * math.sin(a + t)) for t in np.arange(6) / 6 * 2 * math.pi]
            s.ekle([[(p[0][0], y - boy + e, p[0][1]), (p[k][0], y - boy + e, p[k][1]), (p[k + 1][0], y - boy + e, p[k + 1][1])] for k in range(1, 5)], 'siva', renk=A((.86, .66, .42)) * s.r.uniform(.75, 1.1), lod='0', uvo=9)
    zt = z0 + r * 2 + (sira - 1) * r * 1.72; s.kutu(x0, x1, y - boy + .06, y, z0, zt - .02, 'kabuk', yuz='xXyZ', renk=(1.2, 1.1, 1), lod='h')
def ev1():
    s = Yapi('ev1', 1); X, Y0, Y1, h, zt = 4.4, -3.2, 3.2, 2.85, 5.95
    tas_kat(s, -X, X, Y0, Y1, h); UX, U0, U1 = X + .2, Y0 - .3, Y1 + .2
    # üst kat dört yüz: çerçeve
    yuz = {'on': (0, U0, 0, 2 * UX), 'sag': (UX, (U0 + U1) / 2, 90, U1 - U0), 'arka': (0, U1, 180, 2 * UX), 'sol': (-UX, (U0 + U1) / 2, 270, U1 - U0)}
    s.dort((-UX, U1, h), (UX, U1, h), (UX, U0, h), (-UX, U0, h), 'tahta', renk=(1, .9, .8), bol=4) # çıkma altı
    c = 1.85; P0 = U0 - 1.05
    with s.yer(*yuz['on'][:2], 0, 0):
        ahsap_yuz(s, 2 * UX, h, zt, dik=(-c, c), kus=((-UX, h + 1.0, -c), (c, h + 1.0, UX)), cap=((-UX + .25, h + .3, -UX + .95, h + .92), (UX - .25, h + .3, UX - .95, h + .92)))
        pencere(s, -3.2, h + 1.12, kep='acik', kay=1); pencere(s, 3.2, h + 1.12, kep='yari', kay=2)
    with s.yer(*yuz['sag'][:2], 0, 90): W = yuz['sag'][3]; ahsap_yuz(s, W, h, zt, dik=(-1.15, 1.15), kus=((-W / 2, h + 1.0, W / 2),), cap=((-W / 2 + .25, h + .3, -1.3, h + .92), (W / 2 - .25, h + .3, 1.3, h + .92))); pencere(s, -2.1, h + 1.12, kay=3); pencere(s, 0, h + 1.12, kep='kapali'); pencere(s, 2.1, h + 1.12, kay=4, kep=None)
    with s.yer(*yuz['sol'][:2], 0, 270): ahsap_yuz(s, W, h, zt, dik=(-1.15, 1.15), kus=((-W / 2, h + 1.0, W / 2),), cap=((-1.0, h + .3, -.2, h + .92),)); pencere(s, -2.1, h + 1.12, kay=0); pencere(s, 2.1, h + 1.12, isik=1, kay=5)
    with s.yer(*yuz['arka'][:2], 0, 180): ahsap_yuz(s, 2 * UX, h, zt, dik=(-1.6, 1.6), kus=((-UX, h + 1.0, UX),), cap=((-UX + .25, h + .3, -1.9, h + .92), (UX - .25, h + .3, 1.9, h + .92))); pencere(s, -3.0, h + 1.12, kay=1); pencere(s, 0, h + 1.12, kay=2, kep='yari'); pencere(s, 3.0, h + 1.12, kep='kapali')
    # cumba
    s.kutu(-c, c, P0, U0, h - .16, h, 'kiris', yuz='xXyz', renk=AHS)
    with s.yer(0, P0, 0, 0):
        s.dort((-c, 0, h), (c, 0, h), (c, 0, zt), (-c, 0, zt), 'siva', renk=KIREC, nu=3, nv=2); s.dort((-c + .1, -.03, h + .16), (c - .1, -.03, h + .16), (c - .1, -.03, h + .92), (-c + .1, -.03, h + .92), 'bez', renk=CIVIT, nu=3)
        for i, x in enumerate((-1.17, 0, 1.17)): pencere(s, x, h + 1.12, .84, 1.5, isik=1 if i != 1 else 0, kep=None, kay=i, denizlik=False); s.dort((x - .42, -.036, h + .28), (x + .42, -.036, h + .28), (x + .42, -.036, h + .82), (x - .42, -.036, h + .82), 'bez', renk=A(CIVIT) * .74, lod='0')
        s.cita(-c, h + .08, c, h + .08, .18, .09, renk=AHS); s.cita(-c, h + 1.0, c, h + 1.0, .15, .12, renk=AHS); s.cita(-c, zt - .1, c, zt - .1, .2, .08, renk=AHS, lod='0'); [s.kutu(x - .1, x + .1, -.09, 0, h, zt, 'kiris', yuz='xXy', boy=(0, 0, 1), renk=AHS) for x in (-c + .1, c - .1)]; [s.cita(x, h + 1.05, x, zt - .2, .13, .07, renk=AHS, lod='0') for x in (-.585, .585)]
    for sg, don in ((1, 90), (-1, 270)):
        with s.yer(sg * c, (P0 + U0) / 2, 0, don): W2 = U0 - P0; s.dort((-W2 / 2, 0, h), (W2 / 2, 0, h), (W2 / 2, 0, zt), (-W2 / 2, 0, zt), 'siva', renk=A(KIREC) * .95, nv=2); s.dort((-W2 / 2 + .1, -.03, h + .16), (W2 / 2, -.03, h + .16), (W2 / 2, -.03, h + .92), (-W2 / 2 + .1, -.03, h + .92), 'bez', renk=A(CIVIT) * .92); pencere(s, .04, h + 1.12, .62, 1.5, isik=0, kep=None, kay=sg + 2, denizlik=False); s.cita(-W2 / 2, h + 1.0, W2 / 2, h + 1.0, .15, .10, renk=AHS, lod='0'); s.cita(-W2 / 2, h + .08, W2 / 2, h + .08, .18, .07, renk=AHS, lod='0')
    for x in (-c + .12, -.98, .98, c - .12): bogrune(s, x, Y0 - .06, P0 + .12, 1.75, h - .16)
    # çatı: ana + cumba üstü uzantı
    f, zm = kirma_cati(s, -UX - .85, UX + .85, U0 - .85, U1 + .85, zt + .1, duvar=(-UX, UX, U0, U1))
    g, zg = kirma_cati(s, -c - .7, c + .7, P0 - .72, P0 - .72 + 4.9, zt + .1, duvar=(-c, c, P0, P0 + 3.3), carp=2, tepe=c + .7, mertek=1.0, bol=2.6)
    baca(s, 2.5, 1.35, zt + .8, 9.3); baca(s, -3.3, -1.1, zt + .5, 8.3, .6, k='tas', renk=TASR)
    # kapı, basamak, fener, zemin kat pencereleri
    with s.yer(0, Y0 - .10, 0, 0): kapi(s, 0, 1.5, 2.15, renk=KOK, isik=.8)
    s.pkutu(-1.25, 1.25, Y0 - 1.05, Y0 - .1, -.4, .17, 'kaldirim', .05, renk=(1.2, 1.15, 1.1)); s.pkutu(-.95, .95, Y0 - .8, Y0 - .1, .1, .32, 'kaldirim', .04, renk=(1.25, 1.2, 1.1), lod='0'); fener(s, 1.38, P0 + .35, 2.02, .56, kol=h - .16)
    for x, l in ((-2.9, 1), (2.9, 0)):
        with s.yer(x, Y0 - .07, 0, 0): pencere(s, 0, 1.72, .62, .68, isik=l, kep='kapali' if not l else None, kay=2, denizlik=False, ince=True); [s.cita(a, 1.72, a, 2.40, .03, .12, k='demir', lod='0') for a in ((-.16, .16) if l else ())]
    # yandaki sundurma (tırmanma basamağı) ve odun istifi
    a = X + .1; s.dort((-a - 1.75, -.9, 2.15), (-a, -.9, 2.75), (-a, 2.9, 2.75), (-a - 1.75, 2.9, 2.15), 'kiremit', bol=2, renk=(1.05, .98, .92)) if False else None
    s.dort((-a - 1.75, 2.9, 2.08), (-a - 1.75, -.9, 2.08), (-a, -.9, 2.72), (-a, 2.9, 2.72), 'padavra', bol=2, renk=(1.2, 1.15, 1.05)); s.dort((-a, 2.9, 2.6), (-a, -.9, 2.6), (-a - 1.75, -.9, 1.97), (-a - 1.75, 2.9, 1.97), 'tahta'); s.kiris((-a - 1.75, -.95, 2.02), (-a - 1.75, 2.95, 2.02), .1, .16, uc=True); s.kiris((-a, -.9, 2.66), (-a - 1.78, -.9, 2.02), .1, .14, renk=AHS); s.kiris((-a, 2.9, 2.66), (-a - 1.78, 2.9, 2.02), .1, .14, renk=AHS)
    for y in (-.75, 2.75): s.kiris((-a - 1.6, y, -.5), (-a - 1.6, y, 2.0), .17, .17, (1, 0, 0), renk=AHS, uc=False)
    with s.yer(-a, 1.0, 0, 270): odun(s, -1.55, 1.6, 0.02, 6, y=0, r=.125, boy=.7)
    s.bukul(.055, 3.4, 1, yat=(.004, -.003))
    s.carp_kutu(0, (Y0 + Y1) / 2, 2 * X + .2, Y1 - Y0 + .2, -1, zt); s.carp_kutu(0, (U0 + U1) / 2, 2 * UX, U1 - U0, h - .1, zt); s.carp_kutu(0, (P0 + U0) / 2, 2 * c, U0 - P0, h - .15, zt); s.carp_rampa(-a - .87, 1.0, 3.8, 1.75, 1.85, 2.10, 2.74, -90); s.carp_kutu(-a - .35, 1.0, 3.2, .7, 0, 1.45, 90)
    return s
def golge_insan(s, x, z, boy=1.0, y=-.034, lod='h'):
    """perdenin arkasında kıpırdamadan duran biri: koyu siluet (omuz ve baş)"""
    p = [(-.27, 0), (.27, 0), (.25, .30), (.17, .40), (.075, .44), (.065, .50), (.11, .56), (.115, .66), (.07, .74), (0, .765), (-.07, .74), (-.115, .66), (-.11, .56), (-.065, .50), (-.075, .44), (-.17, .40), (-.25, .30)]
    s.cek([(x + a * boy, z + b * boy) for a, b in p], y, y, 'demir', yan=False, renk=(.75, .6, .55), lod=lod)
def korkuluk_(s, x0, x1, z, y=0.0, h=.92, ara=.32, renk=AHS2):
    """ahşap parmaklık (çerçeve yüzünde), iki yandan görünür"""
    s.kiris((x0, y, z + h), (x1, y, z + h), .09, .10, renk=renk); s.kiris((x0, y, z + .14), (x1, y, z + .14), .07, .08, renk=renk, lod='0', uc=False); n = max(2, round((x1 - x0) / ara))
    for i in range(1, n): x = x0 + (x1 - x0) * i / n; s.kutu(x - .035, x + .035, y - .02, y + .02, z + .16, z + h - .04, 'kiris', yuz='xXyY', renk=renk, lod='0')
    s.dort((x0, y, z + .3), (x1, y, z + .3), (x1, y, z + h - .1), (x0, y, z + h - .1), 'kiris', renk=A(renk) * .8, lod='1')
def ev2():
    s = Yapi('ev2', 2); X, Y0, Y1, h, zt = 4.8, -3.6, 3.8, 3.0, 6.05; tas_kat(s, -X, X, Y0, Y1, h, renk=(1.27, 1.10, .90), hatil=(1.0, 2.05)); UX, U0, U1, GX, G1 = 5.0, -4.6, 3.95, 1.55, -1.7
    s.dort((-UX, U1, h), (UX, U1, h), (UX, U0, h), (-UX, U0, h), 'tahta', renk=(1.1, 1, .9), bol=3); s.dort((GX, U0, h + .12), (UX, U0, h + .12), (UX, G1, h + .12), (GX, G1, h + .12), 'tahta', renk=(1.27, 1.2, 1.1), bol=2)
    dv = dict(renk=ASI)
    # ön oda (solda, öne çıkık): iki geniş kafesli pencere çifti
    W = GX + UX
    with s.yer((GX - UX) / 2, U0, 0, 0):
        ahsap_yuz(s, W, h, zt, dik=(-1.95, 1.95), kus=((-W / 2, h + 1.02, W / 2),), cap=((-W / 2 + .25, h + .32, -2.05, h + .92), (W / 2 - .25, h + .32, 2.05, h + .92)), **dv)
        for i, x in enumerate((-1.35, -.45, .45, 1.35)): pencere(s, x, h + 1.14, .72, 1.5, isik=1 if i in (1, 2) else 0, kep=None, kay=i, kaf=i in (0, 3), denizlik=False)
        pencere(s, -2.62, h + 1.14, .66, 1.45, kep='kapali', boya=KOK); pencere(s, 2.62, h + 1.14, .66, 1.45, kep=None, kay=2)
        for x in (-W / 2 + .2, -1.42, 1.68, W / 2 - .2): bogrune(s, x, .93, .10, 1.85, h - .02)
    # sağda açık sofa (hayat): dikmeler, korkuluk, arka duvarı ışıklı
    W = UX - GX
    with s.yer((GX + UX) / 2, G1, 0, 0): ahsap_yuz(s, W, h, zt, dik=(), kose=False, **dv); kapi(s, -.75, 1.0, 1.95, isik=.9, renk=KOK) if False else None; s.kutu(-1.35, -.25, -.07, 0, h + .12, h + 2.15, 'bez', yuz='xXyZ', renk=KOK); s.cita(-.8, h + .15, -.8, h + 2.1, .05, .09, renk=KOYU, lod='0', yalin=True); s.cita(-1.42, h + .12, -1.42, h + 2.2, .14, .11, renk=AHS2, lod='0'); s.cita(-.18, h + .12, -.18, h + 2.2, .14, .11, renk=AHS2, lod='0'); s.cita(-1.5, h + 2.22, -.1, h + 2.22, .16, .12, renk=AHS2, lod='0'); pencere(s, .85, h + 1.05, .8, 1.3, isik=1, kep=None, kay=3)
    with s.yer(GX, (U0 + G1) / 2, 0, 90): W3 = G1 - U0; panel(s, -W3 / 2, W3 / 2, h, zt, renk=ASI); s.cita(-W3 / 2, h + 1.02, W3 / 2, h + 1.02, .16, .06, renk=AHS, lod='0'); pencere(s, 0, h + 1.14, .72, 1.4, isik=0, kep=None, kay=1)
    for x in (GX + .16, (GX + UX) / 2 + .1, UX - .12):
        s.kiris((x, U0 + .14, h + .1), (x, U0 + .14, zt), .20, .20, (1, 0, 0), renk=AHS2, uc=False); s.kiris((x, U0 + .14, -.5), (x, U0 + .14, h - .1), .24, .24, (1, 0, 0), renk=AHS2, uc=False) if x > GX + 1 else None
        for sg in (-1, 1):
            if (sg < 0 and x < GX + 1) or (sg > 0 and x > UX - 1): continue
            s.kiris((x + sg * .05, U0 + .14, zt - .75), (x + sg * .62, U0 + .14, zt - .12), .12, .12, (0, 1, 0), renk=AHS2, uc=False, lod='0')
    s.kiris((UX - .12, G1, h + .1), (UX - .12, G1, zt), .20, .20, (1, 0, 0), renk=AHS2, uc=False); s.kiris((GX, U0 + .14, zt - .08), (UX, U0 + .14, zt - .08), .2, .2, renk=AHS2, uc=False); s.kiris((UX - .12, U0, zt - .08), (UX - .12, G1, zt - .08), .2, .2, renk=AHS2, uc=False); s.kiris((GX, U0 + .1, h), (UX + .05, U0 + .1, h), .22, .24, renk=AHS); s.kiris((UX - .06, U0, h), (UX - .06, G1, h), .2, .24, renk=AHS)
    korkuluk_(s, GX + .25, UX - .2, h + .12, y=U0 + .14)
    s.kutu(GX + .7, GX + 1.75, U0 + .02, U0 + .06, h + .52, h + 1.10, 'bez', yuz='y', renk=(1.2, 1.12, .95), lod='0'); s.kutu(GX + 1.9, GX + 2.5, U0 + .02, U0 + .06, h + .60, h + 1.10, 'bez', yuz='y', renk=(.95, .42, .30), lod='0') # korkulukta havalanan örtüler
    fener(s, (GX + UX) / 2 + .1, U0 + .9, zt - 1.05, .56, kol=zt - .1)
    # öteki yüzler
    D = U1 - G1
    with s.yer(UX, (U1 + G1) / 2, 0, 90): ahsap_yuz(s, D, h, zt, dik=(-.95, .95), kus=((-D / 2, h + 1.02, D / 2),), cap=((D / 2 - .25, h + .32, 1.05, h + .92),), **dv); pencere(s, -1.85, h + 1.14, kay=1, kep=None); pencere(s, 0, h + 1.14, kay=2, boya=KOK); pencere(s, 1.95, h + 1.14, kay=4, kep='kapali', boya=KOK)
    D = U1 - U0
    with s.yer(-UX, (U1 + U0) / 2, 0, 270): ahsap_yuz(s, D, h, zt, dik=(-2.0, 0, 2.0), kus=((-D / 2, h + 1.02, D / 2),), cap=((-D / 2 + .25, h + .32, -2.1, h + .92), (D / 2 - .25, h + .32, 2.1, h + .92)), **dv); pencere(s, -3.1, h + 1.14, kay=1, boya=KOK); pencere(s, -1.0, h + 1.14, kay=2, isik=1, boya=KOK); pencere(s, 1.0, h + 1.14, kay=4, kep='kapali', boya=KOK); pencere(s, 3.1, h + 1.14, kay=4, kep=None)
    with s.yer(0, U1, 0, 180): ahsap_yuz(s, 2 * UX, h, zt, dik=(-2.2, 0, 2.2), kus=((-UX, h + 1.02, UX),), cap=((-UX + .25, h + .32, -2.4, h + .92), (UX - .25, h + .32, 2.4, h + .92)), **dv); pencere(s, -3.4, h + 1.14, kay=1, kep=None); pencere(s, -1.1, h + 1.14, kay=2, boya=KOK, kep='yari'); pencere(s, 1.1, h + 1.14, kay=4, kep='kapali', boya=KOK); pencere(s, 3.4, h + 1.14, kay=4, boya=KOK)
    f, zm = kirma_cati(s, -UX - .9, UX + .9, U0 - .9, U1 + .85, zt + .1, e1=.42, e2=.60, duvar=(-UX, UX, U0, U1), renk=(1.05, .95, .88))
    # cihannüma: çatının üstünde dört yanı camlı oda
    cx, cy, a, b, z0, z1 = -.9, -.1, 2.0, 1.75, 7.2, 9.95; zp = 8.42
    for don, W, d, m in ((0, 2 * a, b, 3), (90, 2 * b, a, 2), (180, 2 * a, b, 3), (270, 2 * b, a, 2)):
        with s.yer(cx, cy, 0, don):
            with s.yer(0, -d, 0, 0):
                panel(s, -W / 2, W / 2, z0, z1, renk=KIREC, oyna=.02); s.cita(-W / 2, zp - .12, W / 2, zp - .12, .16, .08, renk=AHS2); s.cita(-W / 2, z1 - .1, W / 2, z1 - .1, .2, .07, renk=AHS2); [s.kutu(sg * W / 2 - (.2 if sg > 0 else 0), sg * W / 2 + (0 if sg > 0 else .2), -.07, 0, z0, z1, 'kiris', yuz='xXy', boy=(0, 0, 1), renk=AHS2) for sg in (-1, 1)]
                for i in range(m):
                    x = (i - (m - 1) / 2) * 1.14; pencere(s, x, zp, .8, 1.18, isik=1, kep=None, kay=i, denizlik=False, dog=AHS2)
                    if don == 0 and i == 2: golge_insan(s, x + .06, zp, 1.28)
    kirma_cati(s, cx - a - .75, cx + a + .75, cy - b - .75, cy + b + .75, z1 + .08, e1=.42, e2=.60, kir=.9, duvar=(cx - a, cx + a, cy - b, cy + b), carp=2, mertek=.95, kal=.13); baca(s, 3.2, 1.9, zt + .9, 9.4, .74); baca(s, -3.9, 1.7, zt + .7, 8.8, .6, k='tas', renk=TASR)
    # zemin kat: kapı, pencere, dış merdiven
    with s.yer(-1.7, Y0 - .10, 0, 0): kapi(s, 0, 1.7, 2.2, renk=YESIL, isik=.8)
    s.pkutu(-3.0, -.4, Y0 - 1.0, Y0 - .1, -.4, .17, 'kaldirim', .05, renk=(1.2, 1.15, 1.1)); fener(s, -.35, Y0 - .55, 2.05, .56, kol=h - .1)
    for x, l in ((-4.05, 0), (1.1, 1), (3.4, 0)):
        with s.yer(x, Y0 - .07, 0, 0): pencere(s, 0, 1.55, .62, .72, isik=l, kep=None, kay=2, denizlik=False, ince=True); [s.cita(q, 1.55, q, 2.27, .03, .12, k='demir', lod='0', yalin=True) for q in (-.16, .16)]
    n = 9; y0, y1 = 2.7, G1 + .1
    for i in range(n): t0, t1 = i / n, (i + 1) / n; ya, yb = y0 + (y1 - y0) * t0, y0 + (y1 - y0) * t1; z = (h + .12) * (i + 1) / n; s.kutu(UX + .05, UX + 1.15, yb, ya + .06, z - .08, z, 'tahta', yuz='XYZ', renk=(1.27, 1.2, 1.1), lod='0'); s.dort((UX + .1, ya, z - .34), (UX + .1, yb, z - .34), (UX + .1, yb, z), (UX + .1, ya, z), 'kiris', lod='0') if False else None
    s.dort((UX + 1.12, y0 + .1, -.3), (UX + 1.12, y1, h - .2), (UX + 1.12, y1, h + .12), (UX + 1.12, y0 + .1, .06), 'kiris', renk=AHS, boy=(0, -1, .7)) if False else s.dort((UX + 1.12, y1, h - .22), (UX + 1.12, y0 + .1, -.3), (UX + 1.12, y0 + .1, .08), (UX + 1.12, y1, h + .14), 'kiris', renk=AHS, boy=(0, -1, .7)); s.dort((UX + .05, y0 + .1, .02), (UX + 1.12, y0 + .1, .02), (UX + 1.12, y1, h + .08), (UX + .05, y1, h + .08), 'tahta', renk=(1.1, 1, .9), lod='1')
    s.kiris((UX + 1.08, y0, .95), (UX + 1.08, y1, h + 1.05), .08, .09, renk=AHS2); [s.kiris((UX + 1.08, y0 + (y1 - y0) * t, (h + .12) * t), (UX + 1.08, y0 + (y1 - y0) * t, (h + .12) * t + .95), .07, .07, (1, 0, 0), renk=AHS2, uc=False, lod='0') for t in (.02, .33, .66, .98)]; s.kiris((UX + 1.08, y1 - .05, -.5), (UX + 1.08, y1 - .05, h), .2, .2, (1, 0, 0), renk=AHS2, uc=False); s.dort((UX - .05, G1 - 1.0, h + .12), (UX + 1.15, G1 - 1.0, h + .12), (UX + 1.15, G1 + .15, h + .12), (UX - .05, G1 + .15, h + .12), 'tahta', renk=(1.2, 1.1, 1)); s.kutu(UX, UX + 1.15, G1 - 1.0, G1 + .15, h - .08, h + .11, 'kiris', yuz='Xyz', renk=AHS)
    s.bukul(.06, 3.6, 2, yat=(-.004, -.004))
    s.carp_kutu(0, (Y0 + Y1) / 2, 2 * X + .2, Y1 - Y0 + .2, -1, h + .1); s.carp_kutu((GX - UX) / 2, (U0 + U1) / 2, GX + UX, U1 - U0, h - .1, zt); s.carp_kutu((GX + UX) / 2, (G1 + U1) / 2, UX - GX, U1 - G1, h - .1, zt); s.carp_kutu((GX + UX) / 2 + .05, (U0 + G1) / 2, UX - GX + .1, G1 - U0, h - .15, h + .12); s.carp_kutu(UX + .55, G1 - .42, 1.2, 1.15, h - .1, h + .12); s.carp_rampa(UX + .58, (y0 + y1) / 2 + .1, 1.15, y0 - y1, -.6, h + .12, 0); s.carp_kutu(cx, cy, 2 * a, 2 * b, z0, z1); [s.carp_silindir(x, U0 + .14, .16, -.5, h - .1, ustu=False, ince=True) for x in ((GX + UX) / 2 + .1, UX - .12)]
    return s
def kabak(s, x, y, r, tohum=0):
    """balkabağı"""
    s.cevir([(r * .35, 0), (r * .92, r * .32), (r, r * .75), (r * .72, r * 1.25), (r * .12, r * 1.36)], 8, 'bez', (x, y, 0), renk=(1.27, .52, .14), yum=(1, 2, 3), ust=True, lod='0'); s.kiris((x, y, r * 1.3), (x + r * .15, y, r * 1.75), r * .2, r * .2, (0, 1, 0), 'kabuk', renk=(1, 1.2, .7), lod='0')
def ev3():
    s = Yapi('ev3', 3); X, Y0, Y1, h, zt = 4.0, -3.0, 3.0, 2.6, 5.05; BOY = (1.27, 1.13, .97)
    tas_kat(s, -X, X, Y0, Y1, h, k='siva', renk=(1.22, 1.16, 1.02), hatil=(1.35,), yat=.16, kose=False); [s.kutu(sx * (X + .16) - (.34 if sx > 0 else 0), sx * (X + .16) + (0 if sx > 0 else .34), (Y1 + .16 - .34) if sy > 0 else (Y0 - .16), (Y1 + .16) if sy > 0 else (Y0 - .16 + .34), -.6, h, 'kiris', yuz=('X' if sx > 0 else 'x') + ('Y' if sy > 0 else 'y'), boy=(0, 0, 1), renk=AHS2, nv=2) for sx in (-1, 1) for sy in (-1, 1)]; s.cita(-X - .2, .30, X + .2, .30, .7, .05, y=Y0 - .17, k='tas', renk=TASR, lod='0'); UX, U0, U1 = X + .3, Y0 - .45, Y1 + .2
    s.dort((-UX, U1, h), (UX, U1, h), (UX, U0, h), (-UX, U0, h), 'tahta', renk=(1, .9, .8), bol=3)
    for i in range(9): x = -UX + .25 + i * (2 * UX - .5) / 8; s.kutu(x - .1, x + .1, U0 - .12, Y0, h - .24, h - .02, 'kiris', yuz='xXyz', renk=AHS, lod='0') # döşeme kirişlerinin uçları
    kpl = dict(k='tahta', renk=BOY, ahs=AHS, bol=2.4)
    with s.yer(0, U0, 0, 0):
        ahsap_yuz(s, 2 * UX, h, zt, dik=(-.35, 1.9), kus=((-.35, h + .92, UX),), **kpl); pencere(s, .78, h + 1.02, .78, 1.2, isik=1, kay=1, boya=SARI); pencere(s, 3.1, h + 1.02, .78, 1.2, kay=2, boya=SARI, kep='yari')
    # kafesli küçük cumba
    c0, c1, P0 = -3.55, -1.15, U0 - .85; zc = h + .15; W = c1 - c0; cm = (c0 + c1) / 2
    s.kutu(c0, c1, P0, U0, zc - .16, zc, 'kiris', yuz='xXyz', renk=AHS)
    for don, x, y, w in ((0, cm, P0, W), (90, c1, (P0 + U0) / 2, U0 - P0), (270, c0, (P0 + U0) / 2, U0 - P0)):
        with s.yer(x, y, 0, don):
            s.dort((-w / 2, 0, zc), (w / 2, 0, zc), (w / 2, 0, zt), (-w / 2, 0, zt), 'tahta', renk=BOY, nv=2, nu=2 if w > 1 else 1); nn = 3 if w > 1 else 1; ww = (w - .24) / nn
            for i in range(nn):
                xx = -w / 2 + .12 + ww * (i + .5); pw = ww - .12; perdeli(s, xx, zc + .72, pw, 1.35, isik=.95 if i != 1 or nn == 1 else .8, huc=i, n=6)
                for j in range(5): t = zc + .72 + 1.35 * (j + .5) / 5; s.cita(xx - pw / 2, t, xx + pw / 2, t, .035, .05, k='bez', renk=AHS2, lod='0', yalin=True)
                for j in range(3): q = xx - pw / 2 + pw * (j + 1) / 4; s.cita(q, zc + .72, q, zc + 2.07, .035, .055, k='bez', renk=AHS2, lod='0', yalin=True)
                s.dort((xx - pw / 2 + .06, -.03, zc + .14), (xx + pw / 2 - .06, -.03, zc + .14), (xx + pw / 2 - .06, -.03, zc + .56), (xx - pw / 2 + .06, -.03, zc + .56), 'bez', renk=SARI, lod='h')
            for i in range(nn + 1): q = -w / 2 + .12 + ww * i; s.cita(q, zc, q, zt, .12 if 0 < i < nn else .22, .08, renk=AHS2)
            for zz, e in ((zc + .06, .14), (zc + .64, .13), (zt - .12, .22)): s.cita(-w / 2, zz, w / 2, zz, e, .10, renk=AHS2)
    for x in (c0 + .15, cm, c1 - .15): bogrune(s, x, Y0 - .06, P0 + .1, 1.55, zc - .16)
    D = U1 - U0
    with s.yer(UX, (U0 + U1) / 2, 0, 90): ahsap_yuz(s, D, h, zt, dik=(0,), **kpl); pencere(s, -1.9, h + 1.02, .78, 1.2, kay=2, boya=SARI)
    with s.yer(-UX, (U0 + U1) / 2, 0, 270): ahsap_yuz(s, D, h, zt, dik=(-.9, .9), **kpl); pencere(s, -2.0, h + 1.02, .78, 1.2, kay=2, boya=SARI, isik=1); pencere(s, 2.0, h + 1.02, .78, 1.2, kay=2, boya=SARI, kep='kapali')
    with s.yer(0, U1, 0, 180): ahsap_yuz(s, 2 * UX, h, zt, dik=(-1.4, 1.4), **kpl); pencere(s, -2.8, h + 1.02, .78, 1.2, kay=2, boya=SARI); pencere(s, 0, h + 1.02, .78, 1.2, kay=2, boya=SARI, kep='kapali'); pencere(s, 2.8, h + 1.02, .78, 1.2, kay=2, boya=SARI, kep='yari')
    f, zm = kirma_cati(s, -UX - .85, UX + .85, U0 - 1.0, U1 + .85, zt + .1, e1=.42, e2=.62, duvar=(-UX, UX, U0, U1), renk=(1.15, .96, .84))
    # yan duvarda büyük taş ocak bacası
    b0, b1 = .05, 1.75
    with s.yer(UX, (b0 + b1) / 2, 0, 90):
        w = b1 - b0; pr = [(-w / 2 - .15, -.8), (w / 2 + .15, -.8), (w / 2 + .1, 2.7), (.42, 4.2), (.40, 7.6), (-.40, 7.6), (-.42, 4.2), (-w / 2 - .1, 2.7)]; s.cek(pr, -1.0, 0, 'tas', renk=kir_duvar(1.0, .7, 1.8, TASR), atla=(0, 4)); s.cek([(-.42, 4.2), (.42, 4.2), (.40, 7.6), (-.40, 7.6)], 0, .3, 'tas', on=False, arka=True, yan=False)
        s.kutu(-.52, .52, -1.12, .12, 7.55, 7.75, 'blok', renk=TASR); [s.kutu(x - .1, x + .1, y - .1, y + .1, 7.75, 8.05, 'tas', yuz='xXyY', renk=TASR, lod='0') for x in (-.36, .36) for y in (-.95, -.05)]; s.kutu(-.3, .3, -.9, -.1, 7.75, 8.05, 'demir', yuz='xXyY'); q = [(-.62, -1.22, 8.04), (.62, -1.22, 8.04), (.62, .22, 8.04), (-.62, .22, 8.04)]; tp = (0, -.5, 8.5); s.ekle([[q[i], q[(i + 1) % 4], tp] for i in range(4)], 'kiremit'); s.dort(*q[::-1], 'tahta'); p = s.nokta(0, -.5, 8.3); s.ek.setdefault('baca', []).append([round(float(p[0]), 2), round(float(p[2]), 2), round(float(-p[1]), 2)]); s.carp_kutu(0, -.5, w + .2, 1.0, -.8, 2.8); s.carp_kutu(0, -.5, .85, 1.0, 2.8, 8.2)
    # kapı ve sundurması
    with s.yer(1.3, Y0 - .14, 0, 0): kapi(s, 0, 1.3, 2.0, renk=CIVIT, isik=0.0); 
    s.pkutu(.2, 2.4, Y0 - 1.1, Y0 - .1, -.4, .18, 'kaldirim', .05, renk=(1.2, 1.15, 1.1)); fener(s, 2.55, Y0 - .5, 1.65, .52, kol=h - .1)
    with s.yer(-2.4, Y0 - .10, 0, 0): pencere(s, 0, 1.15, .7, .8, isik=1, kep=None, kay=4, denizlik=True, ince=True)
    # biber dizileri, balkabakları, süpürge, sedir
    for i, x in enumerate((-.75, -.45, 2.95, 3.25, 3.55)): L = .75 + .18 * (i % 3); s.ekle([[(x - .055, U0 - .13, h - .22), (x, U0 - .19, h - .22 - L), (x + .055, U0 - .13, h - .22)], [(x + .055, U0 - .13, h - .22), (x, U0 - .19, h - .22 - L), (x, U0 - .07, h - .22)], [(x, U0 - .07, h - .22), (x, U0 - .19, h - .22 - L), (x - .055, U0 - .13, h - .22)]], 'bez', renk=(1.1, .16, .10), lod='0')
    kabak(s, -.75, Y0 - .75, .34, 1); kabak(s, -.25, Y0 - .55, .25, 2); kabak(s, -1.2, Y0 - .5, .22, 3); s.kutu(2.75, 3.95, Y0 - .62, Y0 - .16, .40, .48, 'tahta', renk=(1.27, 1.2, 1.1), lod='0'); [s.kutu(x, x + .09, Y0 - .58, Y0 - .2, -.1, .40, 'kiris', yuz='xXy', renk=AHS, lod='0') for x in (2.85, 3.76)]
    s.bukul(.065, 3.0, 3, yat=(.006, -.005))
    s.carp_kutu(0, (Y0 + Y1) / 2, 2 * X + .25, Y1 - Y0 + .25, -1, zt); s.carp_kutu(0, (U0 + U1) / 2, 2 * UX, U1 - U0, h - .1, zt); s.carp_kutu(cm, (P0 + U0) / 2, W, U0 - P0, zc - .15, zt)
    return s
def saat_kulesi():
    s = Yapi('saat_kulesi', 4); TK = (1.24, 1.13, .97); KS = (1.27, 1.2, 1.08); zg, zo, zs = 1.2, 11.0, 14.9; w0, w1, wo = 2.05, 1.72, 2.42; w = lambda z: w0 + (w1 - w0) * (z - zg) / (zo - zg); rk = kir_duvar(1.0, .66, 3.5, TK)
    s.pkutu(-2.85, 2.85, -2.85, 2.85, -1.5, .62, 'blok', .10, renk=TK); s.pkutu(-2.45, 2.45, -2.45, 2.45, .5, 1.22, 'blok', .09, renk=TK)
    zz = [zg, 4.5, 7.8, zo + .25]
    for don in (0, 90, 180, 270):
        with s.yer(0, 0, 0, don):
            for a, b in zip(zz[:-1], zz[1:]): s.dort((-w(a), -w(a), a), (w(a), -w(a), a), (w(b), -w(b), b), (-w(b), -w(b), b), 'tas', bol=2.0, renk=rk, lod='0')
            s.dort((-w(zg), -w(zg), zg), (w(zg), -w(zg), zg), (w(zo), -w(zo), zo + .25), (-w(zo), -w(zo), zo + .25), 'tas', nv=3, renk=rk, lod='1')
            for z in (4.5, 7.8): a = w(z) + .22; s.kutu(-a, a, -a, -w(z) + .1, z - .15, z + .17, 'blok', yuz='yzZ', renk=KS)
            for i in range(5): x = (i - 2) * (2 * wo - .5) / 4; s.cek([(-wo, zo + .42), (-w1 + .05, zo + .42), (-w1 + .05, zo - .55), (-w1 - .18, zo - .5), (-w1 - .32, zo - .1), (-wo, zo + .05)], x - .19, x + .19, 'blok', renk=KS, atla=(0,), arka=True, lod='0') if False else None
        z = zg; j = 0
        while z < zo - .5: # köşe taşları
            with s.yer(0, 0, 0, don): a = w(z + .3) + .06; l = .85 if j % 2 else .52; m = .52 if j % 2 else .85; s.kutu(a - l, a, -a, -a + m, z + .03, z + .60, 'blok', yuz='xXyYzZ' if 0 else 'Xxy', renk=A(KS) * s.r.uniform(.93, 1.07), lod='0')
            z += .64; j += 1
        with s.yer(0, 0, 0, don): # bindirmelikler: saat odasını taşıyan taş dişler
            for i in range(5):
                x = (i - 2) * (2 * w1 + .35) / 4
                for k_, (d0, z0, z1) in enumerate(((.25, zo - .62, zo - .30), (.50, zo - .30, zo + .06))): s.kutu(x - .2, x + .2, -w1 - d0, -w1 + .1, z0, z1, 'blok', yuz='xXyz', renk=A(KS) * (.95 + .07 * k_), lod='0')
            s.kutu(-wo - .12, wo + .12, -wo - .12, -w1, zo + .06, zo + .36, 'blok', yuz='yzZ', renk=KS)
    # saat odası
    z0, z1, zc, R = zo + .36, zs, 13.15, 1.36
    for don in (0, 90, 180, 270):
        with s.yer(0, 0, 0, don):
            with s.yer(0, -wo, 0, 0):
                panel(s, -wo, wo, z0, z1, renk=KIREC, oyna=.02, bol=1.7); [s.kutu(sg * wo - (.34 if sg > 0 else 0), sg * wo + (0 if sg > 0 else .34), -.09, 0, z0, z1, 'kiris', yuz='xXy', boy=(0, 0, 1), renk=AHS2) for sg in (-1, 1)]; s.cita(-wo, z0 + .12, wo, z0 + .12, .24, .11, renk=AHS2); s.cita(-wo, z1 - .14, wo, z1 - .14, .28, .11, renk=AHS2)
                for q in ((-2.05, z0 + .26, -1.2, z0 + .95), (2.05, z0 + .26, 1.2, z0 + .95), (-2.05, z1 - .3, -1.2, z1 - .95), (2.05, z1 - .3, 1.2, z1 - .95)): s.cita(*q, .16, .06, renk=AHS2, lod='0')
                n = 20; an = [2 * math.pi * i / n for i in range(n)]; dn = 12
                with s.yer(M=T(0, 0, zc) @ Rx(90)): s.cevir([(R + .24, 0), (R + .22, .16), (R + .02, .17), (R, .05)], n, 'blok', renk=(1.27, 1.16, .92), lod='0'); s.cevir([(R + .24, 0), (R + .1, .16), (R, .05)], dn, 'blok', renk=(1.27, 1.16, .92), lod='1')
                r2 = lambda V: 1.0
                for lod, m in (('0', n), ('1', dn)): P = [[(0, -.05, zc)] + [(R * math.sin(-t), -.05, zc + R * math.cos(t)) for t in (2 * math.pi * i / m, 2 * math.pi * (i + 1) / m)][::-1] for i in range(m)]; s.ekle([p if np.cross(A(p[1]) - A(p[0]), A(p[2]) - A(p[0]))[1] < 0 else p[::-1] for p in P], 'mermer', isik=.62, renk=(.75, .75, .75), lod=lod, uvo=3.4)
                for i in range(12):
                    t = i / 12 * 2 * math.pi; L, e = (.30, .15) if i % 3 == 0 else (.19, .09); d = A([math.sin(t), 0, math.cos(t)]); nn_ = A([math.cos(t), 0, -math.sin(t)]); p = A([0, -.065, zc]) + d * (R - .07 - L); q = p + d * L; s.dort(p - nn_ * e / 2, p + nn_ * e / 2, q + nn_ * e * .62, q - nn_ * e * .62, 'demir', renk=(.8, .7, .7), lod='0' if i % 3 else 'h')
                for deg, L, e, k_ in ((117.5, .74, .20, .4), (330, 1.14, .14, .3)): # dörde beş kala
                    t = math.radians(deg); d = A([math.sin(t), 0, math.cos(t)]); nn_ = A([math.cos(t), 0, -math.sin(t)]); o = A([0, -.09, zc]); s.ekle([[o - d * .22 - nn_ * e * .4, o - d * .22 + nn_ * e * .4, o + d * L * .72 + nn_ * e], [o - d * .22 - nn_ * e * .4, o + d * L * .72 + nn_ * e, o + d * L], [o - d * .22 - nn_ * e * .4, o + d * L, o + d * L * .72 - nn_ * e]] if np.cross(nn_, d)[1] < 0 else [[o - d * .22 + nn_ * e * .4, o - d * .22 - nn_ * e * .4, o + d * L * .72 - nn_ * e], [o - d * .22 + nn_ * e * .4, o + d * L * .72 - nn_ * e, o + d * L], [o - d * .22 + nn_ * e * .4, o + d * L, o + d * L * .72 + nn_ * e]], 'demir', renk=(.8, .7, .7))
                with s.yer(M=T(0, -.09, zc) @ Rx(90)): s.cevir([(.15, 0), (.12, .05), (0, .06)], 8, 'demir', lod='0')
    f, zt = kirma_cati(s, -wo - .78, wo + .78, -wo - .78, wo + .78, zs + .1, e1=.48, e2=.98, kir=1.0, duvar=(-wo, wo, -wo, wo), tepe=wo + .78 - .62, mertek=.9, carp=3, renk=(1.05, .92, .84), bol=1.8)
    s.pkutu(-.72, .72, -.72, .72, zt - .12, zt + .10, 'blok', .05, renk=KS); s.carp_kutu(0, 0, 1.44, 1.44, zt - .5, zt + .10); s.kiris((0, .5, zt), (0, .5, zt + 1.75), .07, .07, (1, 0, 0), 'demir', uc=False)
    with s.yer(0, .5, zt + 1.45, 25): # rüzgâr oku: üstünde bir karga
        s.cita(-.75, 0, .75, 0, .07, .02, k='demir', yalin=True); s.cita(.75, 0, -.75, 0, .07, -.02, k='demir', yalin=True)
        kr = [(-.42, .10), (-.18, .16), (-.12, .06), (-.02, .06), (.02, .15), (.16, .22), (.26, .34), (.30, .45), (.40, .48), (.52, .42), (.42, .55), (.32, .58), (.22, .54), (.12, .40), (-.08, .32)]
        for y, r_ in ((-.02, 1), (.02, -1)): s.cek(kr, y, y, 'demir', yan=False, on=r_ > 0, arka=r_ < 0, renk=(.9, .8, .8))
        s.cek([(.75, .16), (1.05, 0), (.75, -.16)], -.02, .02, 'demir', yan=False, arka=True)
    # kapı, pencereler, fener
    with s.yer(0, -w(zg) - .02, zg, 0): kapi(s, 0, 1.25, 1.95, renk=YESIL, isik=.9, cerceve=KS)
    s.pkutu(-1.3, 1.3, -3.6, -2.7, -.8, .30, 'blok', .06, renk=TK); s.pkutu(-1.05, 1.05, -3.2, -2.4, .2, .92, 'blok', .06, renk=TK)
    for don, z, l in ((0, 5.5, 1), (0, 8.7, 0), (90, 3.0, 0), (90, 6.0, 1), (90, 9.0, 0), (270, 5.5, 1), (270, 8.8, 0), (180, 6.0, 0)):
        with s.yer(0, 0, 0, don):
            with s.yer(0, -w(z + .6) - .01, 0, 0): s.kutu(-.48, .48, -.10, 0, z - .18, z, 'blok', yuz='xXyzZ', renk=KS, lod='0'); perdeli(s, 0, z, .56, 1.1, isik=1, huc=2, n=4, y=-.03) if l else cam(s, 0, z, .56, 1.1, y=-.03, renk=(.26, .36, .62)); s.cek([(-.28, z + 1.1), (-.45, z + 1.1), (-.40, z + 1.42), (-.2, z + 1.62), (.2, z + 1.62), (.40, z + 1.42), (.45, z + 1.1), (.28, z + 1.1), (.18, z + 1.32), (-.18, z + 1.32)], -.12, 0, 'blok', renk=KS, lod='0'); s.cek([(-.28, z + 1.1), (.28, z + 1.1), (.18, z + 1.32), (-.18, z + 1.32)], -.03, -.03, 'demir', yan=False, lod='0'); [s.cita(sg * .36, z, sg * .36, z + 1.1, .16, .10, k='blok', renk=KS, lod='0') for sg in (-1, 1)]; s.cita(0, z, 0, z + 1.1, .05, .06, k='demir', yalin=True, lod='0'); s.cita(-.28, z + .55, .28, z + .55, .05, .06, k='demir', yalin=True, lod='0')
    fener(s, 1.35, -2.75, 2.75, .6, kol=None); s.kiris((1.35, -2.0, 3.45), (1.35, -2.85, 3.45), .07, .07, (1, 0, 0), 'demir', lod='0'); s.kiris((1.35, -2.75, 3.3), (1.35, -2.75, 3.45), .03, .03, (1, 0, 0), 'demir', uc=False, lod='0')
    s.bukul(.05, 4.5, 4, yat=(.004, .002))
    s.carp_kutu(0, 0, 5.6, 5.6, -1.5, .62); s.carp_kutu(0, 0, 4.8, 4.8, .5, 1.22); s.carp_kutu(0, 0, 4.1, 4.1, 1, 4.67); s.carp_kutu(0, 0, 3.9, 3.9, 4.5, 7.97); s.carp_kutu(0, 0, 3.5, 3.5, 7.8, zo + .4); s.carp_kutu(0, 0, 2 * wo + .15, 2 * wo + .15, zo + .06, zs + .1); s.carp_kutu(0, -3.1, 2.2, 1.0, -.8, .55)
    s.ek['saat'] = [0, zc, wo]; s.ek['tepe'] = [0, round(zt + .1, 2), 0]
    return s
def kuyu():
    s = Yapi('kuyu', 5); s.cevir([(1.28, -.6), (1.24, .20), (1.10, .24), (1.06, .86), (1.20, .90), (1.18, 1.06), (.84, 1.06), (.82, .9)], 14, 'blok', renk=(1.24, 1.16, 1.02), yum=(5,), lod='0'); s.cevir([(1.24, -.6), (1.10, .24), (1.10, 1.0), (.82, 1.0)], 10, 'blok', renk=(1.24, 1.16, 1.02), lod='1')
    s.cevir([(.82, .10), (.84, 1.02)][::-1], 14, 'tas', renk=(.8, .8, .75)); s.cevir([(.84, .13), (.45, .13), (0, .13)], 14, 'mermer', isik=lambda V: np.clip(1.05 - np.hypot(V[:, 0], V[:, 1]) * .85, .3, 1), uvo=3)
    for sg in (-1, 1): s.kiris((sg * 1.22, 0, -.3), (sg * 1.14, 0, 2.42), .2, .2, (1, 0, 0), renk=AHS2, uc=False); s.kiris((sg * 1.18, 0, 2.05), (sg * .75, 0, 2.42), .1, .12, renk=AHS2, uc=False, lod='0'); s.kiris((sg * 1.0, -.95, 2.02), (sg * 1.0, 0, 2.82), .12, .12, renk=AHS2, lod='0'); s.kiris((sg * 1.0, .95, 2.02), (sg * 1.0, 0, 2.82), .12, .12, renk=AHS2, lod='0')
    s.kiris((-1.3, 0, 2.42), (1.3, 0, 2.42), .16, .16, renk=AHS2)
    for sg in (-1, 1): q = [(-1.55, sg * 1.18, 1.98), (1.55, sg * 1.18, 1.98), (1.55, 0, 2.98), (-1.55, 0, 2.98)]; q = q if sg < 0 else [q[1], q[0], q[3], q[2]]; s.dort(*q, 'padavra', bol=1.3, renk=(1.27, 1.2, 1.1)); s.dort(*[(a, b, c - .09) for a, b, c in q[::-1]], 'tahta', renk=(1.2, 1.1, 1), nu=2); s.dort(*([(a, b, c - .1) for a, b, c in q[:2]] + [q[1], q[0]]), 'kiris', renk=AHS2)
    for x, d in ((-1.55, -1), (1.55, 1)): p = [(x, -1.18, 1.98), (x, 0, 2.98), (x, 1.18, 1.98)]; [s.dort(a, b, (b[0], b[1], b[2] - .11), (a[0], a[1], a[2] - .11), 'kiris', renk=AHS2) if (d > 0) else s.dort(b, a, (a[0], a[1], a[2] - .11), (b[0], b[1], b[2] - .11), 'kiris', renk=AHS2) for a, b in zip(p[:-1], p[1:])]
    s.kiris((-1.6, 0, 3.0), (1.6, 0, 3.0), .16, .10, renk=AHS2); s.boru([(-1.3, 0, 1.55), (1.32, 0, 1.55)], .055, 6, 'demir', lod='0'); s.boru([(-.62, 0, 1.55), (.62, 0, 1.55)], .16, 9, 'kiris', renk=AHS2); s.boru([(-.25, 0, 1.55), (.25, 0, 1.55)], .19, 8, 'saz', renk=(1.2, 1.1, 1), lod='0')
    s.kiris((1.32, 0, 1.55), (1.32, -.34, 1.40), .05, .05, k='demir', lod='0'); s.boru([(1.32, -.34, 1.40), (1.62, -.34, 1.40)], .035, 5, 'kiris', lod='0'); s.boru([(0, -.18, 1.5), (0, -.18, .98)], .022, 4, 'saz', renk=(1.27, 1.2, 1.1), kapak=(False, False), lod='0'); s.cevir([(.15, .62), (.20, .98)], 8, 'tahta', (0, -.18, 0), renk=AHS2, alt=True, lod='0'); s.cevir([(.17, 1.06), (.21, 1.40)], 8, 'tahta', (.98, -.12, 0), renk=(1.27, 1.2, 1.1), alt=True, lod='0'); s.cevir([(.20, 1.36), (0, 1.36)], 8, 'demir', (.98, -.12, 0), lod='0')
    fener(s, -.86, -.55, 1.52, .46, kol=2.3); s.bukul(.03, 1.6, 5, yat=(.012, -.006)); s.carp_silindir(0, 0, 1.15, -.6, 1.04); s.carp_rampa(0, -.6, 3.1, 1.2, 1.7, 2.0, 2.98, 0); s.carp_rampa(0, .6, 3.1, 1.2, 1.7, 2.0, 2.98, 180); return s
def kalas():
    """damdan dama uzanan kalas köprü: x boyunca 7.2 m, üstü z=0 kotunda"""
    s = Yapi('kalas', 6); L = 3.6; sark = lambda x: -.10 * (1 - (x / L) ** 2)
    for i, (y, w, e) in enumerate(((-.32, .27, .05), (-.02, .29, -.08), (.30, .27, .10))):
        xs = np.linspace(-L + e, L + e * .5, 5)
        for a, b in zip(xs[:-1], xs[1:]): s.kiris((a, y, sark(a) - .035), (b, y, sark(b) - .035), w, .07, k='tahta', renk=A((1.27, 1.2, 1.1)) * s.r.uniform(.85, 1), uc=False, yan='abcd')
        for x, d in ((xs[0], -1), (xs[-1], 1)): s.kiris((x, y, sark(x) - .035), (x + d * .01, y, sark(x) - .035), w, .07, k='tahta', renk=(1.27, 1.2, 1.1))
    for x in (-3.0, -1.0, 1.0, 3.0): s.kiris((x, -.47, sark(x) - .11), (x, .47, sark(x) - .11), .12, .08, renk=AHS2)
    for x in (-3.15, 3.15): s.boru([(x, -.5, sark(x) - .02), (x, 0, sark(x) + .03), (x, .5, sark(x) - .02)], .03, 5, 'saz', renk=(1.27, 1.2, 1.1))
    s.carp_kutu(0, 0, 2 * L, .95, -.16, -.02, ince=True); return s
def isikli_cam():
    """karanlık pencerelerin önüne konan ışıklı, perdeli cam. Merkezi pencerenin ortası, önü -y"""
    s = Yapi('isikli_cam', 7); perdeli(s, 0, -.725, .78, 1.45, y=0, n=8, huc=1, aralik=.2); return s
def camasir():
    """iki ev arasına gerilmiş çamaşır ipi: x boyunca 7 m, uçları z=4.9. Gömlek, şalvar, örtüler; rüzgârda sallanır"""
    s = Yapi('camasir', 8); L = 3.6; ip = lambda x: 4.9 - .42 * (1 - (x / L) ** 2); xs = np.linspace(-L, L, 7); s.boru([(x, 0, ip(x)) for x in xs], .018, 4, 'saz', renk=(1.27, 1.25, 1.2), kapak=(False, False))
    ortu = lambda w, h: [(-w / 2, 0), (-w / 2 + .03, -h * .5), (-w / 2 - .02, -h), (0, -h - .05), (w / 2 + .03, -h + .02), (w / 2 - .02, -h * .5), (w / 2, 0)]
    gomlek = [(-.24, 0), (-.72, -.10), (-.68, -.34), (-.30, -.27), (-.33, -.92), (.33, -.94), (.30, -.27), (.68, -.36), (.72, -.12), (.24, 0), (.10, -.08), (-.10, -.08)]
    salvar = [(-.30, 0), (-.44, -.62), (-.30, -1.05), (-.14, -1.04), (-.05, -.58), (.05, -.58), (.14, -1.06), (.30, -1.04), (.44, -.60), (.30, 0)]
    for x, p, r in ((-2.75, ortu(.9, 1.15), (1.25, 1.2, 1.1)), (-1.55, gomlek, (1.27, 1.22, 1.12)), (-.35, salvar, (.42, .56, .74)), (.75, gomlek, (1.05, .36, .26)), (1.95, ortu(1.25, 1.3), (1.27, .98, .55)), (3.05, ortu(.5, .62), (1.2, 1.15, 1.05))):
        q = [(x + a, ip(x + a) + b) for a, b in p]; wr = lambda V, x=x: np.clip((ip(x) - V[:, 2]) / 1.2, 0, 1) ** 1.4; F = kulak(q[::-1] if sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) < 0 else q); Q = q[::-1] if sum(q[i - 1][0] * q[i][1] - q[i][0] * q[i - 1][1] for i in range(len(q))) < 0 else q
        s.ekle([[(Q[i][0], 0, Q[i][1]) for i in f] for f in F], 'bez', renk=r, ruzgar=wr, uvo=3.0); s.ekle([[(Q[i][0], 0, Q[i][1]) for i in f[::-1]] for f in F], 'bez', renk=A(r) * .92, ruzgar=wr, uvo=3.0)
        for a in (p[0][0] * .8, p[-1][0] * .8) if len(p) != 12 else (-.5, .5): s.kutu(x + a - .02, x + a + .02, -.03, .03, ip(x + a) - .07, ip(x + a) + .05, 'tahta', yuz='yY', renk=(1.27, 1.2, 1.1))
    return s
def kedi():
    """oturan kara kedi, 0.45 m; önü -y, kuyruğu arkadan aşağı sarkar (saçak, sandık, kuyu ağzı). Gözleri toprağın sahibinin renginde"""
    s = Yapi('kedi', 9); K = dict(k='demir', renk=(.92, .84, .90)); q = lambda c, r, n=14: [A(c) + A(r) * v for v in _kure(n)]
    s.kabuk_(q((0, .04, .11), (.115, .145, .12), 16) + q((0, -.045, .22), (.072, .068, .10), 10), yumusak=True, **K); s.kabuk_(q((0, -.085, .345), (.070, .066, .062), 14) + [A([0, -.158, .332])], yumusak=True, **K)
    for sg in (-1, 1):
        s.ekle([[(sg * .022, -.075, .395), (sg * .068, -.070, .375), (sg * .056, -.080, .465)][::1 if sg > 0 else -1], [(sg * .068, -.070, .375), (sg * .022, -.075, .395), (sg * .056, -.080, .465)][::1 if sg > 0 else -1], [(sg * .022, -.055, .395), (sg * .068, -.055, .375), (sg * .056, -.080, .465)][::-1 if sg > 0 else 1]], **K)
        s.boru([(sg * .038, -.085, .20), (sg * .040, -.105, .0)], [.028, .022], 5, 'demir', renk=K['renk'], kapak=(False, False)); s.ekle([[(sg * .030 - .013, -.152, .352), (sg * .030 + .013, -.152, .352), (sg * .030, -.150, .368)], [(sg * .030 - .013, -.152, .352), (sg * .030, -.150, .336), (sg * .030 + .013, -.152, .352)]], 'mermer', isik=1.0)
    s.boru([(0, .15, .07), (.01, .215, .03), (.03, .235, -.12), (.05, .225, -.27), (.10, .215, -.34)], [.024, .024, .022, .019, .010], 5, 'demir', renk=K['renk'], ruzgar=lambda V: np.clip((.05 - V[:, 2]) / .4, 0, 1) * .5); return s
def _kure(n): i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5**.5) * i; return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
if __name__ == '__main__':
    for a in sys.argv[1:]: t = time.time(); s = globals()[a](); s.yaz(**(dict(hassas=.0045, uvh=1 / 500) if a in ('ev1', 'ev2', 'ev3', 'saat_kulesi') else {})); print(f'  {a} {time.time() - t:.1f} sn')
