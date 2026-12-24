"""Kayasırt: sırtından dikili taşlar büyümüş ağır kurt adam. Kalıp ve araçlar penceli.py'den gelir. Oyun 1.6 kat büyütür.
Çalıştır: bl/bin/python karakter/kayasirt.py [bak|taslak|pisir]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from penceli import *; from mathutils import noise, Vector
RENK = dict(ana='#455649', sirt='#354338', acik='#74856f', koyu='#313c35', avuc='#6a6c66', kara='#252d2c', yele=('#4d5b53', '#74847a', '#98a89b'), tutK=('#36462f', '#4c6146', '#6d8562'), tutA=('#566359', '#7e8c81', '#a7b4a8'), pence=('#4a453f', '#978b75', '#d2c7ae', '#ece3cd'), isik='#48dcff', isik2='#d2fbff', agiz='#5a2a32', dil='#a04e54', burun='#2a3031', kulak='#84706f', dis=('#bcab84', '#e4dabd', '#f5eedb'), tas='#87959a', tas2='#5b666c', tas3='#b3bfbf', yosun=('#3a5c3b', '#699f5e', '#a0c882'))
def g1(P, olcek, t=0): q = Vector((t * 3.1, t * 1.7, t * 5.3)); return np.array([noise.fractal(Vector(p) * olcek + q, 1.0, 2.0, 3) for p in P]) # yumuşak gürültü, yaklaşık -1..1
def yosun_boya(s, P, N, C):
    """kürkün üstünde yosun lekeleri: yukarı ve arkaya bakan yerlerde"""
    m = ss(.02, .34, g1(P, 5.5, 4) + .30 * N[:, 2] - .06) * (.15 + .85 * ss(-.3, .5, N[:, 2] + .45 * N[:, 1])) * .50; return C + (hx(s.c['yosun'][1]) * .72 - C) * m[:, None]
def beden_ek(s, A):
    """kambur, kalın karın, kaya gibi omuz: gövdenin üstüne eklenen kütleler"""
    Z = s.Z; G = 'GOV'; sx, sz = abs(s.J['upperarm_l'][0]), s.J['upperarm_l'][2]; A.elips((0, .085, Z(3.72)), (.310, .170, .205), ((0, -.25, 1), X), .07, G); A.elips((0, -.03, Z(2.2)), (.235, .205, .210), None, .06, G); A.elips((0, .02, Z(.7)), (.215, .175, .160), None, .06, G)
    for x, S in IKI:
        A.elips((x * (sx - .035), .010, sz + .035), (.145, .140, .130), ((x * .5, 0, 1), X), .05, {'clavicle_' + S: .5, G: .25, 'upperarm_' + S: .25}); A.elips((x * .155, -.135, Z(3.45)), (.140, .075, .115), ((x * .25, 0, 1), X), .04, {G: .85, 'clavicle_' + S: .15}); e, w = s.J['lowerarm_' + S], s.J['hand_' + S]; A.elips(L(e, w, .38), (.105, .112, .170), (w - e, X), .04, 'lowerarm_' + S)
        for p, r, b in (((x * (sx - .02), .02, sz + .135), (.085, .080, .040), {'clavicle_' + S: .5, 'upperarm_' + S: .3, G: .2}), ((x * .205, .215, Z(3.78)), (.090, .055, .070), G), ((x * .10, .235, Z(3.15)), (.080, .045, .070), G)): A.elips(p, r, None, .02, b); s.yst.append((np.array(p), max(r)))
AY = (dict(boy=1.88, kas=1.0, kilo=.80, omuz=1.0, kol=1.0, el=.8, ayak=1.35, height=.95, boylar=dict(clavicle=1.32, upperarm=1.10, lowerarm=1.22, hand=1.30, fing1=1.1, thigh=.69, calf=.65), kallar=dict(spine_03=1.5, spine_02=1.5, spine_01=1.30, pelvis=1.30, clavicle=1.4, upperarm=1.75, lowerarm=1.95, hand=1.6, neck=2.2, thigh=1.45, calf=1.5), kay=dict(neck=(0, -.12, .12), head=(0, -.13, .10))),
      dict(en=1.72, de=1.48, bel=2.05, kol=1.80, el=1.85, bacak=1.90, altbacak=1.22, boyun=1.80, kafa=1.20, egim=24, kemik=0, tuy=1.25, tuyen=1.30, tohum=5, tutam=1.40, sacak=22, disalt=1.7, ek=beden_ek, boya_ek=yosun_boya, onem_el=1.0, onem_kafa=1.75), RENK)
# ---------------------------------------------------------------- dikili taşlar
def isaret(no, en, boy):
    """taşın yüzündeki oyma çizgiler (x, z parçaları): dolunay halkası, üç pençe izi, noktalar; yazı ya da rune harfi değil"""
    C = []; hal = lambda x, z, r, n=14: [((x + r * math.cos(a), z + r * math.sin(a)), (x + r * math.cos(b), z + r * math.sin(b))) for a, b in [(2 * np.pi * i / n, 2 * np.pi * (i + 1) / n) for i in range(n)]]; ciz = lambda x, z, w, h, k=3, ar=.040: [((x + (i - (k - 1) / 2) * ar - w / 2, z - h / 2), (x + (i - (k - 1) / 2) * ar + w / 2, z + h / 2)) for i in range(k)]; nok = lambda x, z: [((x, z), (x, z + .001))]
    if no == 0: C += hal(0, boy * .70, en * .46) + nok(0, boy * .70) + ciz(0, boy * .42, .030, .125)
    if no == 1: C += ciz(0, boy * .70, .030, .120, ar=.038) + hal(0, boy * .43, en * .34) + nok(0, boy * .27)
    return C
def tas(tohum, en, kal, boy, izler, h=.0055):
    """dikili taş, kendi uzayında: dip z=0, ön yüz -y; yontuk yüzler, küt kırık tepe, iki yüzde oyma"""
    R = np.random.default_rng(tohum); A = Alan((-en - .05, -kal - .05, -.16), (en + .05, kal + .05, boy + .06), h); yan = lambda z: (en * (1 - .20 * np.clip(z / boy, -.3, 1.1)), kal * (1 - .16 * np.clip(z / boy, -.3, 1.1)))
    def f(P): e, k = yan(P[..., 2]); q = np.stack([abs(P[..., 0]) - e, abs(P[..., 1]) - k, abs(P[..., 2] - (boy - .14) / 2) - (boy + .14) / 2], -1) + .016; return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(-1), 0) - .016
    A.uygula(f, (-en, -kal, -.14), (en, kal, boy), .01); kes = lambda n, c: A.uygula(lambda P: -((P - c) @ n), (-en - .04, -kal - .04, -.1), (en + .04, kal + .04, boy + .05), .005, -1, 0)
    kes(birim(np.array([.42 * R.choice([-1, 1]), .10, 1.])), np.array([0, 0, boy * .93])); kes(birim(np.array([-.75, -.2, .9])), np.array([-en * .66, 0, boy * .90])); kes(birim(np.array([.8, .25, .8])), np.array([en * .70, 0, boy * .88]))
    for i in range(6): z = R.uniform(.1, .8) * boy; sx, sy = (-1, 1)[i % 2], (-1, 1)[(i // 2) % 2]; n = birim(np.array([sx * R.uniform(.7, 1.3), sy * R.uniform(.7, 1.3), R.uniform(-.07, .05)])); e, k = yan(z); kes(n, np.array([sx * e, sy * k, z]) - n * R.uniform(.010, .026)) # uzun yontuk pahlar
    for i in range(9): z = R.uniform(.05, .95) * boy; sx, sy = R.choice([-1, 1]), R.choice([-1, 1]); e, k = yan(z); r = R.uniform(.035, .070); A.elips(np.array([sx * (e + r * .62), sy * (k + r * .30), z]), (r, r * .9, r * R.uniform(.8, 1.5)), None, .005, tur=-1) # köşe kırıkları
    for y in (-1, 1):
        for a, b in izler: A.koni((a[0] * -y, y * yan(a[1])[1], a[1]), (b[0] * -y, y * yan(b[1])[1], b[1]), .0125, .0125, .004, tur=-1)
    for i in range(4): z, a = R.uniform(.1, .9) * boy, R.uniform(-1, 1); x = R.uniform(-.8, .8) * en; y = R.choice([-1, 1]); A.koni((x, y * yan(z)[1] * 1.02, z), (x + a * .05, y * yan(z)[1] * 1.02, z - R.uniform(.05, .14)), .004, .002, .006, tur=-1)
    return A
def iz_uzak(P, izler):
    D = np.full(len(P), 9.); x = P[:, 0] * -np.sign(P[:, 1])
    for a, b in izler: a, b = np.array(a), np.array(b); q = np.stack([x, P[:, 2]], 1); t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a) + 1e-12), 0, 1); D = np.minimum(D, np.linalg.norm(q - a - t[:, None] * (b - a), axis=1))
    return D
def tas_boya(c, V, N, izler, boy, kal, tohum):
    n1, n2 = g1(V, 9, tohum), g1(V, 26, tohum + 3); C = hx(c['tas2']) + (hx(c['tas']) - hx(c['tas2'])) * ss(-.38, .30, n1 + .55 * n2)[:, None]; C *= (1 - .30 * ss(.10, .02, abs(g1(V, 6, tohum + 9))))[:, None]; C += (hx(c['tas3']) - C) * (ss(.45, .95, N[:, 2]) * .7)[:, None]; C *= (.80 + .26 * ss(-.05, boy * .8, V[:, 2]))[:, None]; m = np.clip(ss(.19, .02, V[:, 2] + .07 * n1) + ss(.30, .75, N[:, 2] + .5 * n1) * .75 + ss(.42, .60, n1) * .45, 0, 1); C += (hx(c['yosun'][1]) * (.72 + .35 * n2)[:, None] - C) * (m * .92)[:, None]
    yuz = (abs(N[:, 1]) > .05) | (abs(V[:, 1]) > kal * .45); d = iz_uzak(V, izler); hale = ss(.052, .008, d) * yuz * .55; ic = ss(.0150, .0095, d) * (abs(V[:, 1]) > kal * .5); C += (hx(c['isik']) * .62 - C) * hale[:, None]; C += (hx(c['isik']) - C) * ic[:, None]; return C, ic * .27
def alin_tasi(s, tris=40):
    """alın taşı: kaşların üstünden enseye, ortası sırtlı kalın levha (baş uzayında)"""
    c = s.c; A = Alan((-.14, -.17, .03), (.14, .12, .24), .0036); c0 = np.array([0, -.030, .126]); N0 = birim(np.array([0, -.50, .87])); U = birim(np.array([0, .87, .50])); R = np.random.default_rng(4); duz = []
    for w, u, n, d in ((.34, -.94, 0, .072), (-.34, -.94, 0, .072), (.97, -.22, 0, .090), (-.97, -.22, 0, .090), (.84, .54, 0, .090), (-.84, .54, 0, .090), (0, 1, .15, .108), (.24, -.10, .97, .034), (-.24, -.10, .97, .034), (0, .40, .92, .044), (.55, -.45, .70, .064), (-.55, -.45, .70, .064), (0, 0, -1, .060)): v = np.array([w, 0, 0]) + U * u + N0 * n; k = np.linalg.norm(v); duz.append((v / k, d / k))
    f = lambda P: np.max(np.stack([(P - c0) @ n - d for n, d in duz], -1), -1); A.uygula(f, (-.10, -.14, .06), (.10, .09, .20), .008)
    for w, u in ((.075, .03), (-.085, -.02), (.04, .10), (-.03, -.066)): n = birim(np.array([np.sign(w), 0, 0]) * .8 + U * np.sign(u) * .5 + N0 * .7); p = c0 + np.array([w, 0, 0]) + U * u + N0 * .020; A.uygula(lambda P, n=n, p=p: -((P - p) @ n), (-.13, -.16, .04), (.13, .11, .22), .003, -1, 0)
    iz = [((-.034 + i * .030 - .009, -.030), (-.034 + i * .030 + .012, .042)) for i in range(3)]; K = lambda w, u: c0 + np.array([w, 0, 0]) + U * u + N0 * (.034 - .24 * abs(w) + .10 * u)
    for a, b in iz: A.koni(K(*a), K(*b), .0062, .0050, .003, tur=-1)
    A.koni(K(.052, .085), K(.030, -.055), .0030, .0024, .004, tur=-1); o = A.ag('alin'); V, N = yaz_ag(o), g.normaller(o); n1 = g1(V, 22, 2); C = hx(c['tas2']) + (hx(c['tas']) - hx(c['tas2'])) * ss(-.35, .30, n1 + .4 * g1(V, 50, 5))[:, None]; C *= (1 - .30 * ss(.10, .02, abs(g1(V, 16, 8))))[:, None]; C += (hx(c['tas3']) - C) * (ss(.5, .95, N @ N0) * .55)[:, None]; q = V - c0; w, u = q[:, 0], q @ U; m = ss(.045, .10, u + .03 * n1) * .8 + ss(.35, .6, n1) * .35; C += (hx(c['yosun'][1]) * .85 - C) * np.clip(m, 0, .9)[:, None]
    d = np.full(len(V), 9.)
    for a, b in iz: a, b = np.array(a), np.array(b); t = np.clip((np.stack([w, u], 1) - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); d = np.minimum(d, np.linalg.norm(np.stack([w, u], 1) - a - t[:, None] * (b - a), axis=1))
    ic = ss(.0078, .0045, d) * (q @ N0 > -.01); C += (hx(c['isik']) * .7 - C) * (ss(.022, .004, d) * .4 * (q @ N0 > 0))[:, None]; C += (hx(c['isik']) - C) * ic[:, None]; renkver(o, C, ic * .20, .88, 0, 1.5); lo = azalt(o, tris, False); [g.koy(k, s.bd(yaz_ag(k))) for k in (o, lo)]; s.ekle('alin', o, lo, 'head', 1.5, .010, 0, norm=1.1, oranlar=(1, .55, .30))
def yosunla(s, adet=760):
    """omuz, sırt, kol ve taş diplerinde yosun yastıkları: gövdenin pişirme modeline eklenir"""
    c = s.c; Z, J_ = s.Z, s.J; Q = [(np.array(p), r) for p, r in s.yst]
    def olasi(P, N): t, _ = s.kolda(P); m = np.zeros(len(P)); [np.maximum(m, ss(r * 1.25, r * .55, np.linalg.norm(P - p, axis=1)), out=m) for p, r in Q]; return m * (N[:, 2] > -.5) + ss(1.1, 1.3, t) * ss(1.75, 1.5, t) * ss(.2, .7, N[:, 1]) * .45 + (t >= 0) * (t < 1) * ss(.3, .8, N[:, 2]) * .30 + (t < 0) * (P[:, 2] < Z(.4)) * (P[:, 2] > J_['calf_l'][2]) * ss(.0, .6, abs(N[:, 0])) * (g1(P, 6, 2) > .15) * .16
    boya = lambda P, N: hx(c['yosun'][0]) * .55 + hx(c['yosun'][1]) * .45 + (g1(P, 14, 1) * .10)[:, None]
    return s.tuyle(s.gh, adet, olasi, lambda P, N: np.full(len(P), .046), lambda P, N: np.full(len(P), .0165), .85, boya, 'yosun', yas=.7, kok=.62, uc=1.45)
def kayasirt_kur():
    s = Figur('kayasirt', *AY); s.yst = []; J, Z = s.J, s.Z; s.govde_yap(780, 1350, .008, .011); s.el_yap(144, .0046); s.bas_yap(280, 86); alin_tasi(s); s.goz_yap(.0165); s.kulak_yap(.125, en=.044, c0=(.078, .035, .092), yon=(.95, .50, .80), bak=.7); s.pence_yap(.085, .050); s.dis_yap()
    q = next(p for p in s.P if p[0] == 'govde'); birlestir([q[1], yosunla(s)], 'govde_y'); y = lambda x, z: s.yuz((x, .7, z), (0, -1, 0))[0]
    # dikili taşlar: iki ayrı taş pişer, ikisi de dönmüş kopyayla ikişer kez kullanılır (kopyanın önü arkadır)
    tasl = [(8, .130, .072, .60), (21, .112, .066, .50)]; yer = [((-.03, Z(3.60)), (-.05, .36, 1), 4, 1.0), ((.225, Z(3.52)), (.36, .26, 1), 14, 1.0)]; kop = [(0, (.055, Z(2.92)), (.14, .58, 1), 187, .70), (1, (-.245, Z(3.46)), (-.38, .30, 1), 168, .94)]; cer = lambda d, a: cerceve(d, (math.cos(math.radians(a)), math.sin(math.radians(a)), 0)); kok = lambda xz: y(*xz) - [np.sign(xz[0]) * .02, .095, .03]
    for i, ((th, e, k, b), (xz, d, a, _)) in enumerate(zip(tasl, yer)):
        iz = isaret(i, e, b); o = tas(th, e, k, b, iz).ag(f'tas{i}'); lo = azalt(o, 38, False); V, N = yaz_ag(o), g.normaller(o); C, I = tas_boya(s.c, V, N, iz, b, k, i); renkver(o, C, I, .88, 0, 1.4); Rm, T = cer(d, a), kok(xz); [g.koy(m, yaz_ag(m) @ Rm.T + T) for m in (o, lo)]
        kp = [(R2 @ Rm.T, kk, kok(x2) - (R2 @ Rm.T @ T) * kk, 'spine_03') for j, x2, d2, a2, kk in kop if j == i for R2 in [cer(d2, a2)]]; gizle(lo, s.A.uzak, .03); s.ekle(f'tas{i}', o, lo, 'spine_03', .95, .010, 0, None, kopya=kp, norm=1.0, oranlar=(1, .58, .32))
    tutamlar_ortak(s, kuyruk=False); O = Obek('yosunT', s.c['yosun'], ornek=3); O.golge = .6 # sarkan ve taşların arasında dikilen yosun
    for x, S in IKI:
        e, w = J['lowerarm_' + S], J['hand_' + S]
        for t, b, o_ in ((.18, .20, 0), (.42, .23, 0), (.66, .17, 1)): p = s.yuz(L(e, w, t) + [0, .05, -.2])[0]; O.koy(p + [0, 0, .02], (x * .10, .25, -1), (0, 1, .1), b, .036, (0, -.10, 0), .7, 'lowerarm_' + S, o_)
        p = y(x * .12, Z(3.30)); O.koy(p - [0, .03, 0], (x * .35, .55, .80), (0, .8, -.5), .15, .034, (0, .1, -.3), .8, 'spine_03', 1)
    O.bitir(s, .7, .03); return s
if __name__ == '__main__': calistir(kayasirt_kur, sys.argv)
