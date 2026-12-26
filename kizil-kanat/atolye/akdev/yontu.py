"""Ak Dev'in parçaları: her kemiğe bir kaya kütlesi, eklemlerde eski buz, sekiz buz levhası, demir halkalar, bakla, kaya, gürz (kopmuş kule).
$PY yontu.py [--h .07] [--yalniz ad,ad]  -> S/karli/dev/is/yuksek.npz (v, f, parca no)  ve parca.pkl (ayarlar; pişirme aynı işlevleri doku noktasında çağırır)"""
import sys, os, time, pickle, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); from alan import *; from iskelet import NO, YER
IS = '/tmp/claude-0/s/783266936784/scratchpad/ej/karli/dev/is/'
def tabakalar(tohum=5):
    """kalın, som tabakalar (iri bloklar), aralarında ince katlı yumuşak kuşaklar: gerçek bir uçurumun düzeni"""
    r = np.random.default_rng(tohum); s, L = -40., []
    while s < 90:
        q = r.random()
        if q < .46: t, h, c, lam = r.uniform(1.7, 3.6), r.uniform(.62, 1.), r.uniform(3.2, 6.), .0
        elif q < .74: t, h, c, lam = r.uniform(.8, 1.6), r.uniform(.3, .85), r.uniform(1.8, 3.4), .03
        else: t, h, c, lam = r.uniform(.5, 1.2), r.uniform(0., .25), r.uniform(1.2, 2.2), .09
        L.append((s, h, c, lam)); s += t
    return np.array(L + [(s, .5, 2, 0)])
LT = tabakalar()
def ayar(tohum, yon=(.05, .99, .12), pay=(.25, .24, .20, .07), kay=0., mal=0, kar=(0, .5), yarik=1., olcek=1.):
    u = np.array(yon, float); u /= np.linalg.norm(u); a = np.cross(u, [0, 0, 1.]); a /= np.linalg.norm(a); b = np.cross(u, a); return np.array([*u, *a, *b, *pay, tohum, kay, mal, *kar, yarik, olcek], float)
# buz levhaları: merkez, dışa yön, yarı boylar, kalınlık, tohum, bağlı olduğu kemik (sağ yan; solu aynası, başka tohum)
LEV = [('gogus2', (3.75, 27.5, -5.35), (.30, .08, -1), 2.55, 2.15, 1.0), ('gogus2', (4.5, 30.2, 5.6), (.32, .42, 1), 2.6, 2.1, 1.0), ('kurek', (12.55, 29.1, -2.3), (.80, .02, -.75), 2.25, 2.15, 1.0), ('baldir', (5.55, 8.9, -4.1), (.10, .22, -1), 1.75, 1.8, .85)]
def levhalar():
    O = []
    for i, (k, c, n, a, b, t) in enumerate(LEV):
        for j, s in enumerate((1, -1)):
            C, N = np.array(c) * [s, 1, 1], np.array(n, float) * [s, 1, 1]; N /= np.linalg.norm(N); Y = np.cross(N, [0, 1., 0]); Y /= np.linalg.norm(Y); U = np.cross(Y, N); ke = k if k == 'gogus2' else k + ('_r' if s > 0 else '_l'); O.append((ke, np.array([*C, *N, *Y, *U, a, b, t, 31 + i * 7 + j * 3])))
    return O
LV = levhalar()
def parcalar():
    O = {}
    def ek(p, Q, B=BOS): O[p.ad] = dict(ad=p.ad, kemik=p.kemik, P=p.dizi()[0], D=p.dizi()[1], Q=Q, L=np.array([l for k, l in LV if k == p.kemik] or np.zeros((0, 16))), B=B, mal=int(Q[15])); return p
    # ---- gövde ----
    p = Parca('kok', 'kok', 11); p.elips((0, 15.6, .7), (6.6, 3.2, 4.5)).elips((3.3, 14.6, 3.2), (3.2, 3.0, 2.4)).elips((-3.3, 14.7, 3.1), (3.1, 3.1, 2.5)); p.kutu((.3, 13.2, -3.4), (2.1, 2.9, .85), don(4, -6, 5)).kutu((3.2, 14.5, -3.0), (1.5, 1.9, .8), don(-18, -4, -9)).kutu((-3.1, 14.1, -3.0), (1.6, 2.4, .8), don(16, -3, 8)); p.kutu((6.3, 16.0, .6), (1.2, 2.2, 2.8), don(4, 0, -14)).kutu((-6.3, 15.8, .5), (1.2, 2.4, 2.6), don(-5, 0, 13)); ek(p, ayar(110, (.10, .98, .06), kar=(.5, .52)))
    p = Parca('bel', 'bel', 12); p.elips((0, 19.2, .3), (6.1, 2.9, 4.5)).kutu((2.1, 19.9, -3.7), (2.1, 1.3, .9), don(-10, 6, 3)).kutu((-2.1, 19.5, -3.7), (2.1, 1.4, .9), don(10, 5, -4)).kutu((.3, 18.0, -3.6), (2.7, .8, .8), don(3, 0, -2)); p.kutu((2.2, 19.6, 4.0), (2.2, 1.7, 1.2), don(10, -6, 4)).kutu((-2.3, 19.2, 4.0), (2.2, 1.8, 1.2), don(-12, -4, -5)).kutu((.2, 17.3, 4.3), (2.5, 1.2, 1.1), don(4, -8, 2)); ek(p, ayar(120, (-.06, .99, .04), pay=(.24, .2, .17, .07), kar=(.35, .62)))
    p = Parca('gogus', 'gogus', 13); p.elips((0, 23.1, .4), (7.1, 3.4, 5.1)).kutu((4.8, 22.9, -2.6), (2.3, 2.1, 1.5), don(-24, 6, -6)).kutu((-4.8, 22.7, -2.6), (2.3, 2.3, 1.5), don(24, 6, 7)).kutu((0, 23.5, -4.4), (1.9, 2.0, .9), don(0, 8, 2)).sivri((.3, 26.8, 7.0), 4.0, 2.8).kutu((3.5, 22.7, 4.3), (2.2, 2.0, 1.3), don(22, -6, -6)).kutu((-3.6, 22.5, 4.3), (2.2, 2.1, 1.3), don(-22, -6, 7)); ek(p, ayar(130, (.04, .985, .16), kar=(.45, .55)))
    p = Parca('gogus2', 'gogus2', 14); p.elips((0, 27.4, .5), (8.2, 4.4, 5.2), yont=(34, .04, .13)); p.kutu((3.9, 27.5, -4.0), (3.5, 2.7, 1.5), don(-15, 8, -5), q=.7).kutu((-3.9, 27.3, -4.0), (3.5, 2.8, 1.5), don(15, 8, 6), q=.7); p.elips((0, 31.0, 3.1), (6.5, 3.7, 3.8), yont=(30, .05, .15))
    p.kutu((4.3, 30.8, -3.0), (3.8, .75, 1.1), don(-14, 0, 5)).kutu((-4.4, 30.6, -3.0), (3.8, .8, 1.1), don(13, 0, -7)); p.kutu((7.4, 24.9, .4), (1.6, 2.3, 3.2), don(6, 0, -18)).kutu((-7.4, 24.8, .5), (1.6, 2.4, 3.0), don(-6, 0, 17))
    for t, b, e in (((.5, 36.6, 2.0), 5.0, 3.6), ((-1.7, 35.6, 4.8), 4.6, 3.3), ((1.4, 33.6, 7.0), 4.4, 3.1), ((-.7, 30.4, 8.0), 4.2, 2.9), ((4.3, 35.4, 3.0), 3.8, 2.8), ((-4.8, 35.9, 2.4), 4.2, 3.0)): p.sivri(t, b, e)  # sırttaki sıradağ
    ek(p, ayar(140, (.07, .985, .15), pay=(.27, .26, .22, .08), kar=(.85, .44)))
    p = Parca('boyun', 'boyun', 15); p.kapsul((0, 29.4, -.8), (0, 32.8, -3.5), 3.1, 2.5).kutu((0, 30.4, -3.6), (1.8, 1.3, .8), don(0, -28, 0)); ek(p, ayar(150, (0, .95, -.3), kar=(.3, .6)))
    # ---- baş: yüzü olan bir uçurum, tepesi bir doruk ----
    p = Parca('kafa', 'kafa', 16); p.elips((0, 34.4, -4.5), (2.75, 2.7, 2.9), yont=(22, .05, .14)); p.sivri((.45, 38.8, -4.0), 4.6, 3.1, n=5, k=.25).sivri((-1.9, 37.3, -3.6), 3.0, 1.9, n=4, k=.2).sivri((2.1, 36.9, -4.4), 2.6, 1.7, n=4, k=.2)
    p.kutu((1.35, 35.3, -7.0), (1.5, .52, 1.0), don(-14, 14, 13), q=.16, yont=(9, .0, .08), k=.18).kutu((-1.35, 35.25, -7.0), (1.5, .54, 1.0), don(15, 14, -15), q=.16, yont=(9, .0, .08), k=.18)  # kaş saçağı
    p.kutu((.03, 34.1, -7.5), (.42, 1.45, .8), don(5, 16, 1.5), q=.10, yont=(10, .02, .16), k=.12).kutu((.02, 32.95, -7.95), (.66, .36, .55), don(0, 8, -2), q=.12, yont=(8, .02, .12), k=.12)  # burun
    p.kutu((1.95, 33.5, -6.3), (.80, .62, 1.05), don(-30, -8, -16), q=.14, k=.15).kutu((-1.95, 33.45, -6.3), (.80, .66, 1.05), don(30, -8, 15), q=.14, k=.15)  # elmacık
    p.kutu((.75, 32.45, -7.1), (.95, .34, .75), don(-10, 6, -13), q=.12, k=.12).kutu((-.75, 32.4, -7.1), (.95, .34, .75), don(10, 6, 13), q=.12, k=.12)  # bıyık çıkıntısı
    p.kutu((2.85, 34.3, -4.4), (.55, 1.5, 1.3), don(10, 0, -8), q=.14, yont=(12, .05, .3), k=.2).kutu((-2.85, 34.2, -4.4), (.55, 1.6, 1.3), don(-10, 0, 7), q=.14, yont=(12, .05, .3), k=.2)
    p.elips((1.16, 34.22, -7.35), (.78, .46, 1.35), don(0, 0, 10), k=.10, cik=1).elips((-1.16, 34.2, -7.35), (.78, .46, 1.35), don(0, 0, -10), k=.10, cik=1).elips((1.55, 32.75, -7.5), (.5, .5, .8), k=.2, cik=1).elips((-1.55, 32.7, -7.5), (.5, .5, .8), k=.2, cik=1).elips((0, 31.5, -6.1), (1.45, .75, 1.9), k=.12, cik=1)
    ek(p, ayar(160, (.05, .99, .06), pay=(.13, .13, .11, .05), kar=(.55, .52), yarik=.8, olcek=.55))
    p = Parca('cene', 'cene', 17); p.kutu((0, 31.0, -5.7), (1.85, .62, 1.75), don(0, 5, 0), q=.3, k=.2).kutu((0, 30.75, -7.2), (1.15, .75, .55), don(0, 12, 0), q=.2, k=.2).kutu((1.75, 31.35, -5.0), (.42, .95, 1.1), don(-6, 0, -6), q=.18, k=.2).kutu((-1.75, 31.35, -5.0), (.42, .95, 1.1), don(6, 0, 6), q=.18, k=.2).elips((0, 31.95, -6.0), (1.25, .55, 1.5), k=.12, cik=1); ek(p, ayar(170, (.02, .99, -.08), pay=(.12, .12, .10, .05), kar=(0, .6), yarik=.7, olcek=.55))
    # ---- kollar, bacaklar ----
    for s, m, t in (('_r', 1, 0), ('_l', -1, 1000)):
        Y = lambda c: (c[0] * m, c[1], c[2]); W = lambda a, b, c: don(a * m, b, c * m); eg = lambda x, y, z: (x * m, y, z)
        p = Parca('kurek' + s, 'kurek' + s, 21 + t); p.elips(Y((9.3, 30.3, .3)), (4.4, 3.7, 4.5), yont=(30, .04, .14)).kutu(Y((11.3, 31.6, .5)), (2.6, 1.05, 3.6), W(0, 4, -19), q=.35, yont=(16, .02, .16)).kutu(Y((8.6, 33.1, 1.1)), (2.4, 1.0, 2.7), W(12, 6, -6), q=.3, yont=(14, .04, .2)); p.sivri(Y((10.4, 35.7, 2.7)), 3.8, 2.8).sivri(Y((13.4, 33.6, 1.2)), 2.8, 2.1); ek(p, ayar(210 + t, eg(-.20, .97, .06), pay=(.26, .25, .2, .08), kay=3.3 + 9 * (m < 0), kar=(1.0, .42)))
        p = Parca('kol' + s, 'kol' + s, 22 + t); p.kapsul(Y((10.5, 27.7, .3)), Y((12.8, 22.3, .8)), 3.0, 2.6).kutu(Y((11.9, 25.2, -2.0)), (1.8, 2.3, 1.1), W(-10, 6, 18), q=.4).kutu(Y((12.8, 25.3, 2.3)), (1.7, 2.5, 1.1), W(10, -6, 20), q=.4); ek(p, ayar(220 + t, eg(.36, .92, .05), pay=(.24, .24, .2, .07), kay=17 + 7 * (m < 0), kar=(.35, .6)))
        p = Parca('onkol' + s, 'onkol' + s, 23 + t); p.kapsul(Y((13.3, 20.2, .8)), Y((14.2, 13.8, -1.1)), 2.6, 3.15); p.kutu(Y((16.1, 17.2, .2)), (1.1, 4.0, 2.8), W(4, 14, 7), q=.3, yont=(14, .02, .14)).kutu(Y((13.6, 17.0, -3.0)), (2.1, 3.3, .95), W(-6, 15, 5), q=.35); p.sivri(Y((14.4, 23.4, 3.6)), 4.2, 2.4); ek(p, ayar(230 + t, eg(.22, .95, -.22), pay=(.27, .26, .22, .08), kay=29 + 5 * (m < 0), kar=(.4, .55)))
        p = Parca('el' + s, 'el' + s, 24 + t); p.kutu(Y((14.4, 9.9, -2.0)), (2.65, 2.45, 1.45), W(-22, 14, 4), q=.55); p.kutu(Y((12.75, 7.9, -3.4)), (1.1, 1.05, 1.1), W(-22, 12, 0), q=.25).kutu(Y((14.6, 7.5, -2.55)), (1.15, 1.1, 1.15), W(-22, 12, 0), q=.25).kutu(Y((16.25, 7.9, -1.3)), (1.05, 1.05, 1.1), W(-22, 10, 0), q=.25).kutu(Y((12.5, 10.3, -2.8)), (1.2, 1.4, 1.2), W(-10, 20, -20), q=.35); ek(p, ayar(240 + t, eg(.1, .96, -.2), pay=(.17, .18, .15, .06), kay=5, kar=(.2, .6), olcek=.8))
        for ad, a, b, r in (('bas1', 'bas1', 'bas2', 1.04), ('p1a', 'p1a', 'p1b', .92), ('p2a', 'p2a', 'p2b', 1.0), ('p3a', 'p3a', 'p3b', .90)):
            A, B = np.array(YER[a + s]), np.array(YER[b + s]); y = B - A; L = np.linalg.norm(y); y /= L; x = np.cross(y, [0, 0, 1.]); x /= np.linalg.norm(x); R = np.c_[x, y, np.cross(x, y)]
            p = Parca(ad + s, ad + s, 40 + t + len(O)); p.kutu(tuple(A + y * L * .48), (r, L * .5 + .22, r), R, q=.24, yont=(12, .02, .16)); ek(p, ayar(400 + t + len(O), tuple(y + [.1, 0, .1]), pay=(.09, .10, .10, .05), kay=len(O) * 3.1, yarik=.6, olcek=.6))
            u = ad[:-1] + ('2' if ad == 'bas1' else 'b'); L2 = (2.5 if ad == 'bas1' else 2.75); z = y + np.array([-.10 * m if ad == 'bas1' else 0, -.12, .10]); z /= np.linalg.norm(z); x = np.cross(z, [0, 0, 1.]); x /= np.linalg.norm(x); R = np.c_[x, z, np.cross(x, z)]
            p = Parca(u + s, u + s, 60 + t + len(O)); p.kutu(tuple(B + z * L2 * .44), (r * .86, L2 * .5 + .1, r * .86), R, q=.2, yont=(14, .04, .22), kd=.05); ek(p, ayar(500 + t + len(O), tuple(z + [.1, 0, -.1]), pay=(.08, .09, .10, .05), kay=len(O) * 2.3, yarik=.5, olcek=.6))
        p = Parca('but' + s, 'but' + s, 25 + t); p.kapsul(Y((4.4, 14.4, .5)), Y((5.5, 9.6, -.6)), 3.6, 2.95).kutu(Y((5.0, 12.3, -2.9)), (2.2, 2.8, 1.0), W(-8, 12, 9), q=.4).kutu(Y((7.5, 12.6, .6)), (1.1, 2.7, 2.4), W(8, 0, 10), q=.35); ek(p, ayar(250 + t, eg(.18, .96, -.18), kay=11 + 3 * (m < 0), kar=(.35, .6)))
        p = Parca('baldir' + s, 'baldir' + s, 26 + t); p.kapsul(Y((5.6, 7.8, -.6)), Y((5.9, 3.4, .6)), 2.75, 2.6).elips(Y((6.0, 6.0, 1.6)), (2.3, 2.4, 1.8)).kutu(Y((5.55, 8.8, -3.0)), (2.1, 2.0, 1.15), W(-5, 12, 0), q=.45).kutu(Y((5.7, 5.4, -2.1)), (1.8, 2.3, .85), W(-4, -8, 2), q=.35); ek(p, ayar(260 + t, eg(.05, .97, .22), kay=23 + 3 * (m < 0), kar=(.35, .58)))
        p = Parca('ayak' + s, 'ayak' + s, 27 + t); p.kutu(Y((6.05, 1.65, -.6)), (2.85, 1.5, 3.0), W(-7, -7, 0), q=.6, yont=(16, .02, .12)).elips(Y((5.9, 1.45, 2.5)), (2.3, 1.5, 1.8)); ek(p, ayar(270 + t, eg(.05, .99, .05), pay=(.2, .2, .17, .07), kay=8, kar=(.4, .5)))
        p = Parca('parmak' + s, 'parmak' + s, 28 + t); p.kutu(Y((4.35, 1.0, -3.9)), (1.02, .95, 1.55), W(6, -6, 0), q=.28, k=.1).kutu(Y((6.35, 1.05, -4.4)), (1.05, 1.0, 1.6), W(-6, -6, 0), q=.28, k=.1).kutu(Y((8.3, .95, -3.5)), (.95, .9, 1.45), W(-18, -6, 0), q=.28, k=.1); ek(p, ayar(280 + t, eg(.1, .98, .1), pay=(.12, .12, .13, .05), kay=4, kar=(.3, .5), yarik=.5, olcek=.7))
    # ---- eklemlerdeki eski buz ----
    BP = (0, 0, .16, .16)
    def oz(ad, k, ilk): p = Parca(ad, k, 300 + len(O)); [p.kapsul(*i, yont=None) for i in ilk]; ek(p, ayar(600 + len(O) * 7, pay=BP, mal=1)); O[ad]['mal'] = 3
    oz('oz_bel', 'bel', [((0, 14.5, .4), (0, 24.5, .2), 4.6, 4.9)]); oz('oz_gogus', 'gogus', [((0, 21.5, .2), (0, 27.5, 0), 5.0, 5.2)]); oz('oz_boyun', 'boyun', [((0, 28.8, -.4), (0, 34.0, -4.2), 2.7, 2.1)])
    for s, m in (('_r', 1), ('_l', -1)):
        Y = lambda c: (c[0] * m, c[1], c[2])
        oz('oz_omuz' + s, 'kol' + s, [(Y((7.4, 29.4, .3)), Y((10.7, 27.0, .3)), 2.7, 2.6)]); oz('oz_dirsek' + s, 'onkol' + s, [(Y((12.6, 23.0, .8)), Y((13.4, 19.4, .7)), 2.2, 2.2)]); oz('oz_bilek' + s, 'el' + s, [(Y((14.15, 14.0, -1.1)), Y((14.4, 10.4, -1.9)), 2.1, 1.7)])
        oz('oz_kalca' + s, 'but' + s, [(Y((3.2, 15.8, .6)), Y((4.7, 12.6, .3)), 3.1, 2.9)]); oz('oz_diz' + s, 'baldir' + s, [(Y((5.4, 10.2, -.6)), Y((5.7, 6.8, -.6)), 2.4, 2.25)]); oz('oz_ayak' + s, 'ayak' + s, [(Y((5.9, 4.1, .5)), Y((5.95, 1.8, .4)), 2.1, 2.0)])
    # ---- buz levhaları: altındaki parçanın tabanından kabuk ----
    for i, (k, l) in enumerate(LV): a = O[k]; O[f'levha{i}'] = dict(ad=f'levha{i}', kemik=k, P=a['P'], D=a['D'], Q=ayar(700 + i * 9, pay=(0, 0, .24, .2), mal=1), L=np.zeros((0, 16)), B=l[None], mal=1)
    # ---- atılan kaya ----
    for i in range(2): p = Parca(f'kaya{i}', f'kaya{i}', 81 + i); p.elips((26 + 9 * i, 3, 0), (2.7, 2.2, 2.5), yont=(26, .06, .22)).kutu((27 + 9 * i, 3.8, .4), (1.4, 1.2, 1.5), don(30, 12, 9), yont=(12, .04, .2)); ek(p, ayar(810 + i * 5, (.3, .9, .2), kar=(.45, .5), yarik=.3))
    # ---- gürz: surdan kopardığı kule. Kök tuttuğu yer; tepesi +Y ----
    p = Parca('gurz', 'gurz', 90); c = np.array(GURZ); p.kapsul(c + [0, -8, 0], c + [0, 15, 0], 2.35, 2.75, yont=None); D = p.D; D += [[0, 1, 0, c[1] + 11.2], [.18, -.96, .10, .18 * c[0] - .96 * (c[1] - 4.4)], [-.45, -.88, -.12, -.45 * c[0] - .88 * (c[1] - 4.9)]]; p.P[0][20] = len(D); p.P[0][21] = .15
    b = len(D); p.kapsul(c + [0, 3, 0], c + [0, 19, 0], 3.5, 3.5, yont=None, k=.12); D += [[0, 1, 0, c[1] + 11.6], [0, -1, 0, -(c[1] + 8.9)]]; p.P[1][19:22] = [b, len(D), .1]
    for i in range(8):
        a = i * np.pi / 4 + .2
        if i not in (2, 5): p.kutu(c + [3.05 * np.sin(a), 12.4, 3.05 * np.cos(a)], (.78, 1.15 - .5 * (i == 3), .48), don(np.degrees(a)), q=.08, k=.05, yont=(8, 0, .08))
    p.elips(c + [0, 13.4, 0], (2.55, 2.4, 2.55), k=.1, cik=1).elips(c + [.2, -5.2, 0], (1.75, 3.4, 1.75), k=.1, cik=1).kutu(c + [0, 6.2, 2.7], (.35, 1.0, .9), q=.08, k=.05, cik=1).kutu(c + [-2.4, 3.6, -1.0], (.9, .9, .32), don(0), q=.08, k=.05, cik=1); ek(p, ayar(900, pay=(0, 0, 0, .05), mal=5, kar=(.3, .6)))
    return O
GURZ = (60., 8., 0.)
def boru(yol, yar, n, uc=True, sekil=None):
    """yol (m,3) boyunca kesiti yar (m) olan boru; sekil(t, aci) yarıçap çarpanı"""
    yol, yar = np.asarray(yol, float), np.asarray(yar, float); m = len(yol); T = np.gradient(yol, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; r = np.array([1., 0, 0]) if abs(T[0, 0]) < .8 else np.array([0, 0, 1.]); V = []
    for i in range(m):
        x = r - T[i] * (r @ T[i]); x /= np.linalg.norm(x); r = x; y = np.cross(T[i], x); a = np.arange(n) / n * 2 * np.pi; k = np.array([sekil(i / (m - 1), b) for b in a]) if sekil else 1; V.append(yol[i] + (np.outer(np.cos(a) * k, x) + np.outer(np.sin(a) * k, y)) * yar[i])
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [((i + 1) * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n) for i in range(m - 1) for j in range(n)]; V = np.concatenate(V)
    if uc: k = len(V); V = np.vstack([V, yol[:1], yol[-1:]]); F += [(k, (j + 1) % n, j) for j in range(n)] + [(k + 1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n) for j in range(n)]
    return V, np.array(F)
def sacaklar():
    """buz sarkıtları: (kemik, kök yeri, boy, yarıçap, tohum). Uykuda oluşmuşlar: hepsi dinlenme duruşunda aşağı sarkar"""
    r = np.random.default_rng(77); O = []
    def dizi(k, yol, n, L0, L1, y, kum=.25, k2=None):
        yol = np.array(yol, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(yol, axis=0), axis=1))]; t = np.sort((np.arange(n) + r.uniform(-.38, .38, n)) / max(n - 1, 1)).clip(0, 1) * s[-1]; P = np.c_[[np.interp(t, s, yol[:, a]) for a in range(3)]].T
        for i, p in enumerate(P): u = L0 + (L1 - L0) * r.random() ** 1.8; u *= 1 if k2 is None else k2(t[i] / s[-1]); O.append((k, p + [r.uniform(-.1, .1), kum, r.uniform(-.14, .14)], u, min(y, .05 + .085 * u) * r.uniform(.8, 1.2), int(r.integers(1 << 30))))
    orta = lambda t: .34 + .66 * np.sin(np.pi * t) ** 1.5
    dizi('sakal', [(-1.75, 30.75, -5.2), (-1.35, 30.4, -6.9), (-.6, 30.1, -7.6), (.6, 30.1, -7.6), (1.35, 30.4, -6.9), (1.75, 30.75, -5.2)], 17, 2.6, 5.2, .34, k2=orta); dizi('sakal', [(-1.5, 30.6, -4.9), (-1.0, 30.3, -6.5), (0, 30.1, -7.0), (1.0, 30.3, -6.5), (1.5, 30.6, -4.9)], 11, 2.2, 4.4, .36, k2=orta)
    dizi('kafa', [(-1.7, 32.05, -7.1), (-.5, 32.3, -7.8), (.5, 32.3, -7.8), (1.7, 32.05, -7.1)], 9, .6, 1.5, .15, .15); dizi('kafa', [(-2.6, 34.95, -7.3), (-1.9, 34.9, -7.9)], 3, .3, .8, .09, .1); dizi('kafa', [(1.9, 34.95, -7.9), (2.6, 34.95, -7.3)], 3, .3, .8, .09, .1)
    dizi('gogus2', [(-6.6, 25.2, -4.0), (-4.2, 24.8, -5.5), (-1.6, 25.2, -5.3)], 8, .8, 2.6, .24); dizi('gogus2', [(1.6, 25.2, -5.3), (4.2, 24.9, -5.5), (6.6, 25.3, -4.0)], 7, .8, 2.4, .24); dizi('kok', [(-3.6, 12.2, -3.7), (.2, 10.9, -4.2), (3.4, 13.0, -3.6)], 9, .7, 2.0, .2)
    for s, m in (('_r', 1), ('_l', -1)):
        Y = lambda *c: [(a[0] * m, a[1], a[2]) for a in c]; dizi('kurek' + s, Y((10.6, 27.7, -3.6), (13.2, 28.2, -1.8), (13.7, 28.6, 1.6), (12.0, 28.2, 4.0)), 9, .9, 2.8, .26); dizi('onkol' + s, Y((15.6, 13.6, 2.4), (17.2, 13.9, .6), (16.6, 13.8, -2.4)), 6, .7, 2.1, .22); dizi('kol' + s, Y((12.6, 22.8, 3.0), (14.4, 23.4, 1.6), (13.6, 23.0, -1.8)), 5, .5, 1.6, .18); dizi('but' + s, Y((7.9, 10.4, 1.6), (7.7, 10.2, -1.6), (5.4, 9.9, -3.5)), 4, .5, 1.3, .16)
    return O
def sacak_ag(p, L, y, t, n, m, uc=True):  # n köşeli, m halkalı sarkıt; burgulu, boğumlu
    r = np.random.default_rng(t); e = r.uniform(-.06, .06, 2); u = np.linspace(0, 1, m); yol = np.c_[p[0] + e[0] * L * u ** 2, p[1] - L * u, p[2] + e[1] * L * u ** 2]; b = 1 + (.16 * np.sin(u * L * 5 + r.uniform(0, 6)) + .10 * np.sin(u * L * 11)) * (m > 5); return boru(yol, np.maximum(y * (1 - u) ** .8 * b, .012), n, uc, (lambda q, a: 1 + .14 * np.sin(a * 3 + q * L * 2 + t % 7)) if n > 6 else None)
HALKALAR = [('gogus2', (0, 30.7, -2.0), (0, .93, -.37), 4.25, .34, .62, 3), ('onkol_r', (14.05, 14.6, -.95), (.12, .955, -.27), 3.45, .30, .78, 5), ('onkol_l', (-14.05, 14.6, -.95), (-.12, .955, -.27), 3.45, .30, .78, 9)]  # kemik, merkez, eksen, yarıçap, kalınlık, yarı en, tohum
def halka_ag(h, n, ince):
    """dövme demir bilezik: kenar bandı, perçinler, menteşe, kopuk zincirin halkası"""
    k, c, e, R, kal, en, t = h; e = np.array(e) / np.linalg.norm(e); x = np.cross(e, [0, 0, 1.]); x /= np.linalg.norm(x); y = np.cross(x, e); a = np.arange(n) / n * 2 * np.pi; r = np.random.default_rng(t); V, F = [], []
    kes = [(0, -en), (kal * .7, -en), (kal, -en * .78), (kal, -en * .62), (kal * .72, -en * .55), (kal * .72, en * .55), (kal, en * .62), (kal, en * .78), (kal * .7, en), (0, en)] if ince else [(0, -en), (kal * .95, -en), (kal * .95, en), (0, en)]; m = len(kes)
    for i, b in enumerate(a): q = 1 + (.012 * np.sin(b * 5 + t) + .010 * r.normal() if ince else .0); V += [np.array(c) + (x * np.cos(b) + y * np.sin(b)) * (R + u) * q + e * w for u, w in kes]
    for i in range(n):
        for j in range(m): p, q, s, z = i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j; F += [(p, q, s), (p, s, z)]
    V, F = [np.array(V)], [np.array(F)]; N = n * m; ek = []
    if ince:
        for b in np.arange(18) / 18 * 2 * np.pi + .1:
            for w in (-.36, .36): d = x * np.cos(b) + y * np.sin(b); ek.append(boru(np.array([np.array(c) + d * (R + kal * .6 + u) + e * w * en * .9 for u in (0, .10, .17, .20)]), [.13, .13, .09, .02], 10))
    for b in ((-1.2, 1.9) if k == 'gogus2' else (-1.57,)):  # zincirin takıldığı kulp
        d = x * np.cos(b) + y * np.sin(b); g = np.cross(d, e); u = np.linspace(-.5, np.pi + .5, 14 if ince else 6); ek.append(boru(np.array([np.array(c) + d * (R + kal * .8 + .55 * np.sin(q)) + g * .62 * np.cos(q) for q in u]), np.full(len(u), .17), 10 if ince else 4))
    for v, f in ek: V.append(v); F.append(f + N); N += len(v)
    return np.concatenate(V), np.concatenate(F)
def bakla_ag(ince, kirik=0):  # kökte, uzun ekseni y; 1.9 m boy
    n = 28 if ince else 10; u = np.arange(n + 1) / n * 2 * np.pi; p = np.c_[.42 * np.cos(u), .74 * np.sin(u) + .12 * np.sign(np.sin(u)) * (np.abs(np.sin(u)) > .2), 0 * u]
    if kirik: p = p[: int(n * .78) + 1]
    y = np.full(len(p), .15) * (1 + (.06 * np.sin(u[:len(p)] * 7) if ince else 0)); v, f = boru(p, y, 10 if ince else 4, bool(kirik)); return v, f
GOZ = [((1.13, 34.16, -6.62), .40), ((-1.13, 34.14, -6.62), .40)]
def kure_ag(c, r, n, m): a = np.linspace(0, np.pi, m); return boru(np.c_[np.full(m, c[0]), c[1] + r * np.cos(a), np.full(m, c[2])], np.maximum(r * np.sin(a), .004), n)
def ekler():
    """yüksek ağa doğrudan eklenenler: (ad, kemik, malzeme, v, f)"""
    O = [(f'sacak{i}', k, 1, *sacak_ag(p, L, y, t, 12, 18)) for i, (k, p, L, y, t) in enumerate(sacaklar())]; O += [(f'halka{i}', h[0], 2, *halka_ag(h, 96, True)) for i, h in enumerate(HALKALAR)]; O += [(f'goz{i}', 'kafa', 4, *kure_ag(c, r, 20, 14)) for i, (c, r) in enumerate(GOZ)]
    for i in range(2): v, f = bakla_ag(True, i); O.append((f'bakla{i}', 'zsag0', 2, v + [26 + i * 2, 8, 0], f))
    return O
al = lambda a, y: sys.argv[sys.argv.index(a) + 1] if a in sys.argv else y
if __name__ == '__main__':
    os.makedirs(IS, exist_ok=True); H = float(al('--h', .07)); O = parcalar(); sec = al('--yalniz', ''); sec = [a for a in O if any(a.startswith(b) for b in sec.split(','))] if sec else list(O); VV, FF, NN, n, t0, top = [], [], [], 0, time.time(), 0
    for a in sec:
        q = O[a]; h = H * (.5 if a in ('kafa', 'cene') else .62 if a[:-3] in ('p', 'bas') or a[:2] == 'p1' or a[:2] == 'p2' or a[:2] == 'p3' or a[:3] == 'bas' or a[:2] == 'el' else 1.25 if a[:3] == 'oz_' else 1); v, f, s = cikar(q['P'], q['D'], q['Q'], LT, q['L'], h, q['B'], .75 if q['mal'] in (1, 3) else 1.35); q['h'] = h; VV.append(v); FF.append(f + n); NN.append(np.full(len(v), list(O).index(a), np.int16)); n += len(v); top += s
    for i, (a, k, m, v, f) in enumerate(ekler()): VV.append(v); FF.append(f + n); NN.append(np.full(len(v), 200 + i, np.int16)); n += len(v); O[a] = dict(ad=a, kemik=k, mal=m, ek=1)
    np.savez(al('--cikti', IS + 'yuksek.npz'), v=np.concatenate(VV), f=np.concatenate(FF), no=np.concatenate(NN), ad=np.array([a for a in O if not O[a].get('ek')])); pickle.dump(O, open(IS + 'parca.pkl', 'wb')); print(len(sec), 'parça', n, 'köşe', sum(map(len, FF)), 'üçgen', top, 'örnek', round(time.time() - t0, 1), 'sn')
