"""Dal kartları: gerçek iğne ve yaprak geometrisinden (on binlerce üçgen) dokular. Çıkan: veri/bitki_renk.png (renk) ve scratch/atlas.npz (kaplama, yön, geçirgenlik, gölge)
Çalıştır: atolye/sira.sh $PY atolye/bitki/dal.py [yalnız bu kart adları]   Kartın dibi v=0'dadır (resmin ÜST satırı), ucu v=1."""
import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from ortak import *
AW, AH = 2048, 1024
# ad: (x, y, en, boy) piksel; gerçek boy (m)
YER = {'gok1': (0, 0, 288, 512, 2.1), 'gok2': (288, 0, 288, 512, 2.1), 'lad1': (576, 0, 240, 512, 2.3), 'lad2': (816, 0, 240, 512, 2.3), 'cam1': (1056, 0, 304, 512, 2.2), 'cam2': (1360, 0, 304, 512, 2.2),
       'mel1': (0, 512, 208, 512, 2.2), 'mel2': (208, 512, 208, 512, 2.2), 'kuru': (416, 512, 208, 512, 2.4), 'hus': (624, 512, 288, 512, 1.9), 'mese': (912, 512, 320, 512, 1.8), 'cali': (1232, 512, 240, 512, 1.5), 'kamis': (1472, 512, 192, 320, 2.3), 'ot': (1472, 832, 192, 192, .80)}
KABUK = {'k_gok': 1664, 'k_cam': 1760, 'k_hus': 1856, 'k_kuru': 1952}  # 96'şar piksel, boy 1024
def yol(p, a, L, n=9, egri=0., uc=0., z0=0., zu=0., r=None, tit=.0):
    """karttaki dal yolu: p dip (x,y,z), a açı (0 = +y, + sağa), egri: uca doğru açı değişimi, zu: uçta z"""
    t = np.linspace(0, 1, n); A = a + egri * t; 
    if r is not None and tit: A = A + np.cumsum(r.normal(0, tit, n)) * .5
    d = np.stack([np.sin(A), np.cos(A)], 1); q = np.zeros((n, 3)); q[1:, :2] = np.cumsum((d[1:] + d[:-1]) / 2, 0) * L / (n - 1); q[:, 2] = z0 + zu * t ** 1.6; return q + np.asarray(p)
def orn(Q, s):
    """yol üzerinde uzunluğa göre örnekle: s 0-1 -> yer, yön"""
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; d /= max(d[-1], 1e-9); T = brm(np.gradient(Q, axis=0)); return np.stack([np.interp(s, d, Q[:, k]) for k in range(3)], 1), brm(np.stack([np.interp(s, d, T[:, k]) for k in range(3)], 1))
def ignele(Y, r, Q, ara, boy, en, aci, renk, uc_renk, duz='yassi', bas=.0, son=1., kab=.35, dag=.14, zk=1., uc_kis=.35):
    """yol boyunca iğne: duz 'yassi' = iki yana taranmış (göknar), 'cep' = çepeçevre (ladin, çam). renk dipteki, uc_renk uçtaki"""
    L = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); n = max(2, int(L * (son - bas) / ara)); s = np.sort(bas + (son - bas) * r.random(n)); p, t = orn(Q, s); yan = brm(np.cross(t, (0, 0, 1)) + 1e-9); yuk = np.cross(yan, t)
    if duz == 'yassi': f = np.where(r.random(n) < .5, 0, np.pi) + r.normal(.0, .42, n) * np.where(r.random(n) < .5, 1, -1) + np.where(r.random(n) < .2, r.uniform(0, 6.28, n), 0)
    else: f = r.uniform(0, 6.2832, n)
    o = yan * np.cos(f)[:, None] + yuk * (np.sin(f) * zk)[:, None]; A = aci * (1 + r.normal(0, dag, n)) * (1 - .55 * ss(.86, 1., s)); d = brm(t * np.cos(A)[:, None] + o * np.sin(A)[:, None]); b = boy * r.uniform(.78, 1.12, n) * (1 - uc_kis * ss(.8, 1., s)) * (1 - .3 * ss(.1, 0, s)); nn = brm(o * .62 + np.array([0, 0, .62]) + brm(np.cross(d, yan) * np.sign(np.cross(d, yan)[:, 2:3] + 1e-9)) * kab)
    k = (s ** 1.4)[:, None]; c = np.asarray(renk) * (1 - k) + np.asarray(uc_renk) * k; c = c * np.exp(r.normal(0, .16, n))[:, None] * (.80 + .20 * ss(-.7, .9, np.sin(f)))[:, None]; Y.igne(p, d, b, en * r.uniform(.85, 1.15, n), c, nn, 1.)
def goknar(tohum):
    """göknar kolu: yassı, geniş, sık; uçları açık yeşil"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 2.1, .98; A = yol((r.uniform(-.02, .02), 0, 0), r.uniform(-.03, .03), L * .975, 14, r.uniform(-.06, .06), r=r, tit=.03); od = hx('#5a4330'); Y.boru(A, np.linspace(.0125, .0028, 14), [od * (1 - .3 * t) for t in np.linspace(0, 1, 14)])
    ic, dis = np.array([.026, .043, .019]), np.array([.060, .098, .032]); ignele(Y, r, A, .0012, .034, .0042, 1.0, ic, dis, 'cep', bas=.22)
    for yan in (-1, 1):
        s = .055 + r.uniform(0, .02); k = 0
        while s < .972:
            zarf = min(1., (s / .30) ** .62) * (1 - s) ** .80 * 1.24 + .035; b = Y2 * zarf * r.uniform(.58, 1.08) * (1.0 if k % 3 else .78); p, t = orn(A, np.array([s])); a0 = math.atan2(t[0, 0], t[0, 1]); aci = (.98 - .32 * s) * r.uniform(.86, 1.12)
            Q = yol(p[0] + [0, 0, r.uniform(-.012, .012)], a0 + yan * aci, b, 8, -yan * r.uniform(.12, .42), z0=0, zu=-r.uniform(.0, .10) * b, r=r, tit=.045); yas = r.uniform(.0, .35); c1 = ic * (1 - yas) + dis * yas
            Y.boru(Q, np.linspace(.0052, .0017, 8), od * .8, 4); ignele(Y, r, Q, .0016, .034, .0043, 1.02, c1, dis * r.uniform(.85, 1.2), bas=.06)
            m = int(b / .052)
            for j in range(m):
                q = .18 + .76 * (j + r.uniform(.2, .8)) / max(m, 1); y2 = 1 if j % 2 else -1; bb = b * .25 * (1 - q) ** .7 * r.uniform(.6, 1.2) + .032; pp, tt = orn(Q, np.array([q])); aa = math.atan2(tt[0, 0], tt[0, 1]); R = yol(pp[0], aa + y2 * r.uniform(.66, .92), bb, 5, -y2 * r.uniform(0, .3), zu=-.04 * bb, r=r, tit=.04)
                if bb > .07: Y.boru(R, np.linspace(.0026, .0012, 5), od * .9, 3)
                ignele(Y, r, R, .0017, .033, .0043, 1.0, c1 * 1.05, dis * r.uniform(.85, 1.25))
            s += r.uniform(.034, .050) * (1.0 if s > .2 else 1.2); k += 1
    return Y
def ladin(tohum):
    """ladin kolu: ana eksenden iki yana sarkan uzun, ince, aralıklı sürgünler (perde); kenarı saçaklı"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 2.3, .82; A = yol((0, 0, 0), r.uniform(-.03, .03), L * .975, 14, r.uniform(-.07, .07), r=r, tit=.03); od = hx('#4c3626'); Y.boru(A, np.linspace(.0135, .0028, 14), od)
    ic, dis = np.array([.021, .036, .018]), np.array([.046, .078, .031]); ignele(Y, r, A, .0009, .028, .0040, .95, ic, dis, 'cep', bas=.15)
    for yan in (-1, 1):
        s = .05 + r.uniform(0, .03)
        while s < .97:
            zarf = min(1., (s / .22) ** .7) * (1 - s) ** .52 * 1.03 + .03; b = Y2 * zarf * r.uniform(.45, 1.04); p, t = orn(A, np.array([s])); a0 = math.atan2(t[0, 0], t[0, 1]); aci = (1.30 - .55 * s) * r.uniform(.9, 1.08)
            Q = yol(p[0] + [0, 0, r.uniform(-.02, .02)], a0 + yan * aci, b, 9, -yan * r.uniform(-.10, .35), zu=-r.uniform(.05, .2) * b, r=r, tit=.06); yas = r.uniform(0, .4); c1 = ic * (1 - yas) + dis * yas
            Y.boru(Q, np.linspace(.0045, .0014, 9), od * .9, 4); ignele(Y, r, Q, .00085, .027, .0039, .90, c1, dis * r.uniform(.8, 1.25), 'cep', bas=.03)
            m = int(b / .062)
            for j in range(m):
                q = .12 + .80 * (j + r.uniform(.1, .9)) / max(m, 1); y2 = 1 if r.random() < .5 else -1; bb = r.uniform(.05, .17) * (1 - .55 * q); pp, tt = orn(Q, np.array([q])); aa = math.atan2(tt[0, 0], tt[0, 1]); R = yol(pp[0], aa + y2 * r.uniform(.45, .85), bb, 5, -y2 * r.uniform(0, .5), zu=-.10 * bb, r=r, tit=.05); ignele(Y, r, R, .0009, .026, .0038, .90, c1, dis * r.uniform(.85, 1.25), 'cep')
            s += r.uniform(.020, .040)
    return Y
def cam(tohum):
    """çam kolu: iç yarısı çıplak, dışı uzun iğneli püsküller"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 2.2, .60; A = yol((0, 0, 0), r.uniform(-.08, .08), L * .86, 12, r.uniform(-.2, .2), r=r, tit=.10); od = hx('#6a5646'); Y.boru(A, np.linspace(.021, .006, 12), od, 6)
    ic, dis = np.array([.034, .050, .018]), np.array([.070, .102, .032]); uclar = [(A, .80)]
    for k in range(17):
        s = .20 + .77 * (k + r.uniform(0, 1)) / 17; yan = 1 if k % 2 else -1; b = Y2 * r.uniform(.55, 1.0) * (1 - .50 * s) * min(1, s / .30); p, t = orn(A, np.array([s])); a0 = math.atan2(t[0, 0], t[0, 1]); Q = yol(p[0], a0 + yan * r.uniform(.70, 1.10), b, 8, -yan * r.uniform(.2, .8), zu=r.uniform(-.05, .16), r=r, tit=.10); Y.boru(Q, np.linspace(.0085, .0038, 8), od * .85, 5); uclar.append((Q, .42))
        for j in range(r.integers(1, 4)):
            q = r.uniform(.30, .85); y2 = r.choice([-1, 1]); pp, tt = orn(Q, np.array([q])); aa = math.atan2(tt[0, 0], tt[0, 1]); R = yol(pp[0], aa + y2 * r.uniform(.5, .95), b * r.uniform(.28, .50) + .05, 6, -y2 * r.uniform(.1, .6), zu=r.uniform(-.04, .1), r=r, tit=.08); Y.boru(R, np.linspace(.0052, .0030, 6), od * .8, 4); uclar.append((R, .15))
    for Q, bas in uclar:
        g = r.uniform(.8, 1.2); L_ = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); bs = max(bas, 1 - .30 / max(L_, .05)); ignele(Y, r, Q, .00070, .098, .0032, .74, ic * g, dis * g, 'cep', bas=bs, dag=.32, uc_kis=.12, zk=.8); p, t = orn(Q, np.array([.99])); n = 74; f = r.uniform(0, 6.28, n); a = np.abs(r.normal(0, .55, n)); x = brm(np.cross(t, (0, 0, 1)) + 1e-6); z = np.cross(x, t); o = x * np.cos(f)[:, None] + z * np.sin(f)[:, None]; d = brm(t * np.cos(a)[:, None] + o * np.sin(a)[:, None]); Y.igne(np.repeat(p, n, 0), d, .098 * r.uniform(.75, 1.1, n), .0030, dis * g * np.exp(r.normal(0, .18, n))[:, None], brm(o * .6 + [0, 0, .6]))
        # iki yıllık iğneler: daha içeride, kahverengiye dönük, seyrek
        if bs > .3: ignele(Y, r, Q, .0034, .080, .0028, 1.05, np.array([.085, .060, .022]), ic * 1.3, 'cep', bas=max(0, bs - .22), son=bs, dag=.3)
    return Y
def melez(tohum):
    """sonbaharda karaçam (melez): incecik dallar, küçük altın püsküller; arası açık, ışık geçirir"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 2.2, .43; A = yol((0, 0, 0), r.uniform(-.05, .05), L * .97, 13, r.uniform(-.12, .12), r=r, tit=.05); od = hx('#6b5138'); Y.boru(A, np.linspace(.0135, .0028, 13), od); K = [(A, .10)]
    for yan in (-1, 1):
        s = .06 + r.uniform(0, .04)
        while s < .96:
            b = Y2 * (min(1., (s / .2) ** .6) * (1 - s) ** .62 * 1.06 + .05) * r.uniform(.45, 1.05); p, t = orn(A, np.array([s])); a0 = math.atan2(t[0, 0], t[0, 1]); Q = yol(p[0], a0 + yan * (1.18 - .4 * s) * r.uniform(.85, 1.12), b, 8, -yan * r.uniform(-.25, .4), zu=-r.uniform(.05, .3) * b, r=r, tit=.08); Y.boru(Q, np.linspace(.0036, .0014, 8), od * .9, 4); K.append((Q, .03))
            for j in range(int(b / .13)):
                q = r.uniform(.2, .9); y2 = r.choice([-1, 1]); pp, tt = orn(Q, np.array([q])); aa = math.atan2(tt[0, 0], tt[0, 1]); R = yol(pp[0], aa + y2 * r.uniform(.5, .9), r.uniform(.06, .16), 5, 0, zu=-.02, r=r, tit=.05); K.append((R, .0))
            s += r.uniform(.026, .046)
    sari, tur, yes = np.array([.335, .262, .045]), np.array([.345, .200, .034]), np.array([.205, .215, .050])
    for Q, bas in K:
        L_ = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); n = max(1, int(L_ * (1 - bas) / .0155)); s = bas + (1 - bas) * (np.arange(n) + r.random(n)) / n; p, t = orn(Q, np.minimum(s, 1)); m = 30; P = np.repeat(p, m, 0); T_ = np.repeat(t, m, 0); f = r.uniform(0, 6.2832, n * m); a = r.uniform(.25, 1.35, n * m); x = brm(np.cross(T_, (0, 0, 1)) + 1e-6); z = np.cross(x, T_); yon = np.repeat(r.uniform(0, 6.28, n), m); o = x * np.cos(f)[:, None] + z * np.sin(f)[:, None]; d = brm(T_ * np.cos(a)[:, None] + o * np.sin(a)[:, None] + (x * np.cos(yon)[:, None] + z * np.sin(yon)[:, None]) * .55)
        w = r.random((n, 1)); w2 = r.random((n, 1)); c = sari * (1 - w * .75) + tur * w * .75; c = c * (1 - (w2 > .86) * .8) + yes * (w2 > .86) * .8; c = np.repeat(c * np.exp(r.normal(0, .14, (n, 1))), m, 0) * np.exp(r.normal(0, .10, (n * m, 1))); Y.igne(P, d, .031 * r.uniform(.7, 1.15, n * m), .0030, c, brm(o * .6 + [0, 0, .65]))
        ignele(Y, r, Q, .009, .022, .0024, .9, sari, sari * .95, 'cep', bas=.75)
    return Y
def kuru(tohum):
    """kurumuş kol: kırık uçlu çıplak dallar, gri; yer yer liken"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 2.4, .40; od = hx('#8d857a'); A = yol((0, 0, 0), .0, L * .96, 14, r.uniform(-.1, .1), r=r, tit=.05); ren = lambda n: od * r.uniform(.72, 1.14, (n, 1)); Y.boru(A, np.linspace(.040, .010, 14), ren(14), 6)
    def cocuk(Q, b0, der, ka):
        for k in range(ka):
            s = (.10 + .87 * (k + r.random()) / ka) if der == 0 else r.uniform(.12, .97); yan = (1 if k % 2 else -1) if der == 0 else r.choice([-1, 1]); b = b0 * r.uniform(.35, 1.) * (1 - .5 * s); p, t = orn(Q, np.array([s])); a0 = math.atan2(t[0, 0], t[0, 1]); R = yol(p[0], a0 + yan * r.uniform(.55, 1.25), b, 8, -yan * r.uniform(-.5, .7), zu=r.uniform(-.1, .1), r=r, tit=.10); k0 = .0185 * .60 ** der; Y.boru(R, np.linspace(k0, k0 * .38, 8), ren(8), 5 if der < 1 else 4)
            if der < 2: cocuk(R, b * .66, der + 1, r.integers(2, 6))
    cocuk(A, Y2 * 1.75, 0, 15); return Y
def yaprak(Y, r, p, d, boy, en, renk, loblu=False, kiv=.25):
    """geniş yapraklar: her biri 6 üçgenli kıvrık kürek"""
    n = len(p); d = brm(d); yan = brm(np.cross(d, r.normal(0, 1, (n, 3)) * [.5, .5, .4] + [0, 0, 1.1])); nn = np.cross(yan, d); nn *= np.sign(nn[:, 2:3] + 1e-9); boy = np.broadcast_to(boy, n)[:, None]; en = np.broadcast_to(en, n)[:, None] * .5; S = [(0, .0), (.16, .62), (.42, 1.0), (.72, .66), (1.0, .0)]; G = np.exp(r.normal(0, .15, (n, 1)))
    if loblu: S = [(0, 0), (.14, .45), (.30, .95), (.42, .62), (.58, 1.0), (.72, .58), (1., .0)]
    c = np.asarray(renk) * G; kv = r.uniform(-kiv, kiv, (n, 1)); pt = [(p + d * boy * a + nn * boy * kv * (a * a), yan * en * b) for a, b in S]
    for (m0, w0), (m1, w1) in zip(pt[:-1], pt[1:]):
        for sg in (-1, 1): N = brm(nn + yan * sg * .28); Y.ekle(np.stack([m0, m0 + w0 * sg, m1 + w1 * sg], 1), c, N, 1.); Y.ekle(np.stack([m0, m1 + w1 * sg, m1], 1), c * .94, N, 1.)
def hus(tohum):
    """huş: ince sarkık sürgünler, küçük altın yapraklar"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 1.9, .50; od = hx('#4a3a30'); A = yol((0, 0, 0), 0, L * .95, 12, r.uniform(-.1, .1), r=r, tit=.07); Y.boru(A, np.linspace(.0125, .0028, 12), od); K = [(A, .3)]
    for k in range(30):
        s = .07 + .90 * (k + r.random()) / 30; yan = 1 if k % 2 else -1; b = Y2 * (min(1, (s / .25) ** .6) * (1 - s) ** .55 * 1.1 + .06) * r.uniform(.6, 1.08); p, t = orn(A, np.array([s])); a0 = math.atan2(t[0, 0], t[0, 1]); Q = yol(p[0], a0 + yan * r.uniform(.65, 1.15), b, 8, -yan * r.uniform(-.2, .7), zu=r.uniform(-.2, .15) * b, r=r, tit=.09); Y.boru(Q, np.linspace(.0034, .0013, 8), od, 4); K.append((Q, .06))
        for j in range(3): q = r.uniform(.2, .8); y2 = r.choice([-1, 1]); pp, tt = orn(Q, np.array([q])); aa = math.atan2(tt[0, 0], tt[0, 1]); R = yol(pp[0], aa + y2 * r.uniform(.4, .9), b * r.uniform(.25, .5), 6, 0, zu=r.uniform(-.05, .05), r=r, tit=.09); Y.boru(R, np.linspace(.002, .001, 6), od, 3); K.append((R, 0))
    for Q, bas in K:
        L_ = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); n = max(2, int(L_ * (1 - bas) / .0140)); s = bas + (1 - bas) * r.random(n); p, t = orn(Q, s); f = r.uniform(0, 6.28, n); x = brm(np.cross(t, (0, 0, 1)) + 1e-6); z = np.cross(x, t); o = x * np.cos(f)[:, None] + z * np.sin(f)[:, None] * .7; p = p + o * .012; w = r.random((n, 1)); c = np.array([.330, .245, .050]) * (1 - w) + np.array([.185, .190, .048]) * w; w = r.random((n, 1)) > .9; c = np.where(w, np.array([.255, .150, .045]), c); yaprak(Y, r, p, t * .35 + o + [0, -.0, .1], r.uniform(.034, .054, n), r.uniform(.026, .040, n), c)
    return Y
def mese(tohum):
    """yuvarlak taçlı geniş yapraklı: sık yaprak kümesi, yeşilden pasa"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 1.8, .52; od = hx('#54443a'); A = yol((0, 0, 0), 0, L * .90, 10, r.uniform(-.2, .2), r=r, tit=.11); Y.boru(A, np.linspace(.019, .005, 10), od, 6); K = [(A, .45)]
    for k in range(18):
        s = .10 + .86 * (k + r.random()) / 18; yan = 1 if k % 2 else -1; b = Y2 * (min(1, (s / .30) ** .7) * (1 - s) ** .40 * 1.08 + .08) * r.uniform(.65, 1.05); p, t = orn(A, np.array([s])); a0 = math.atan2(t[0, 0], t[0, 1]); Q = yol(p[0], a0 + yan * r.uniform(.6, 1.1), b, 7, -yan * r.uniform(-.2, .6), zu=r.uniform(-.15, .2) * b, r=r, tit=.12); Y.boru(Q, np.linspace(.0062, .0022, 7), od, 4); K.append((Q, .22))
        for j in range(4): q = r.uniform(.25, .9); y2 = r.choice([-1, 1]); pp, tt = orn(Q, np.array([q])); aa = math.atan2(tt[0, 0], tt[0, 1]); R = yol(pp[0], aa + y2 * r.uniform(.5, 1.0), b * r.uniform(.25, .45) + .04, 5, 0, zu=r.uniform(-.05, .1), r=r, tit=.1); Y.boru(R, np.linspace(.0028, .0014, 5), od, 3); K.append((R, .15))
    for Q, bas in K:
        L_ = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); n = max(3, int(L_ * (1 - bas) / .0135)); s = bas + (1 - bas) * r.random(n) ** .8; p, t = orn(Q, s); f = r.uniform(0, 6.28, n); x = brm(np.cross(t, (0, 0, 1)) + 1e-6); z = np.cross(x, t); o = x * np.cos(f)[:, None] + z * np.sin(f)[:, None] * .8; w = r.random((n, 1)); c = np.array([.060, .100, .028]) * (1 - w) + np.array([.135, .125, .036]) * w; c = np.where(r.random((n, 1)) > .90, np.array([.170, .095, .034]), c); yaprak(Y, r, p + o * .01, t * .6 + o + [0, 0, .1], r.uniform(.066, .105, n), r.uniform(.042, .064, n), c, True)
    return Y
def cali(tohum):
    """çalı: dipten yelpaze gibi açılan ince gövdeler, küçük yapraklar"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 1.5, .35; od = hx('#5b3a2e'); K = []
    for k in range(17):
        a = np.linspace(-.40, .40, 17)[k] + r.normal(0, .05); b = L * r.uniform(.55, .97) * (1 - .55 * abs(a)); Q = yol((r.uniform(-.05, .05) + a * .12, 0, r.uniform(-.06, .06)), a, b, 11, r.uniform(-.3, .3) - a * .55, zu=r.uniform(-.15, .15), r=r, tit=.08); Y.boru(Q, np.linspace(.0062, .0016, 11), od * r.uniform(.8, 1.2), 4); K.append((Q, .22))
        for j in range(7): q = r.uniform(.22, .92); y2 = r.choice([-1, 1]); pp, tt = orn(Q, np.array([q])); aa = math.atan2(tt[0, 0], tt[0, 1]); R = yol(pp[0], aa + y2 * r.uniform(.3, .8), r.uniform(.10, .28) * (1.1 - q * .5), 6, -y2 * r.uniform(0, .4), zu=r.uniform(-.08, .08), r=r, tit=.09); Y.boru(R, np.linspace(.0026, .0011, 6), od, 3); K.append((R, .05))
    for Q, bas in K:
        L_ = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); n = max(3, int(L_ * (1 - bas) / .0125)); s = bas + (1 - bas) * r.random(n); p, t = orn(Q, s); f = r.uniform(0, 6.28, n); x = brm(np.cross(t, (0, 0, 1)) + 1e-6); z = np.cross(x, t); o = x * np.cos(f)[:, None] + z * np.sin(f)[:, None] * .8; w = r.random((n, 1)); c = np.array([.175, .140, .042]) * (1 - w) + np.array([.105, .115, .038]) * w; c = np.where(r.random((n, 1)) > .70, np.array([.205, .098, .036]), c); yaprak(Y, r, p + o * .006, t * .9 + o, r.uniform(.030, .052, n), r.uniform(.015, .024, n), c)
    return Y
def kamis(tohum):
    """göl kıyısı kamışı: dik saplar, kıvrık uzun yapraklar, tüylü başaklar"""
    r = np.random.default_rng(tohum); Y = Yigin(); L, Y2 = 2.3, .42; sap, alt, bas_ = np.array([.30, .225, .105]), np.array([.120, .110, .042]), np.array([.215, .145, .095])
    def serit(Q, en, c0, c1, gec=1.):
        n = len(Q); t = brm(np.gradient(Q, axis=0)); yan = brm(np.cross(t, (0, 0, 1)) + 1e-6); g = en * .5 * np.clip(np.minimum(np.linspace(0, 1, n) * 8 + .35, (1 - np.linspace(0, 1, n)) * 1.6), 0, 1)[:, None]; A, B = Q - yan * g, Q + yan * g; nn = np.cross(yan, t); nn *= np.sign(nn[:, 2:3] + 1e-9); k = np.linspace(0, 1, n)[:-1, None]; c = np.asarray(c0) * (1 - k) + np.asarray(c1) * k; Y.ekle(np.stack([A[:-1], B[:-1], A[1:]], 1), c, nn[:-1], gec); Y.ekle(np.stack([B[:-1], B[1:], A[1:]], 1), c, nn[:-1], gec)
    for k in range(30):
        x = float(np.clip(r.normal(0, .19), -.42, .42)); b = L * r.uniform(.50, .96) * (1 - .55 * abs(x)); a = x * .22 + r.normal(0, .05); g = r.uniform(.8, 1.2); Q = yol((x, 0, r.uniform(-.1, .1)), a, b, 16, r.normal(0, .10), zu=r.uniform(-.1, .1), r=r, tit=.012); t = np.linspace(0, 1, 16)[:, None]; Y.boru(Q, np.linspace(.0062, .0026, 16), (alt * (1 - ss(.05, .5, t)) + sap * ss(.05, .5, t)) * g, 4)
        for j in range(r.integers(4, 7)):
            q = r.uniform(.12, .86); y2 = r.choice([-1, 1]); pp, tt = orn(Q, np.array([q])); lb = r.uniform(.30, .62); R = yol(pp[0], a + y2 * r.uniform(.12, .34), lb, 9, y2 * r.uniform(.15, .95) * (1.6 if r.random() < .2 else 1), zu=r.uniform(-.08, .08)); kk = ss(.1, .6, q); serit(R, r.uniform(.016, .026), (alt * (1 - kk) + sap * kk) * g, sap * g * 1.1)
        if r.random() < .72:  # başak
            p, t_ = orn(Q, np.array([.985])); n = 210; s = r.random(n); y2 = r.choice([-1, 1]); pp, tt = orn(Q, .90 + .10 * s); f = r.uniform(0, 6.28, n); d = tt * .9 + np.stack([np.cos(f) * .32 + y2 * .22, np.zeros(n), np.sin(f) * .32], 1); Y.igne(pp, d, r.uniform(.05, .10, n) * (1 - .4 * s), .0075, bas_ * g * np.exp(r.normal(0, .16, n))[:, None], brm(np.stack([np.cos(f), np.zeros(n), np.abs(np.sin(f)) + .5], 1)), .9)
    return Y
def ot(tohum):
    """kuru ot öbeği: dipten açılan ince yapraklar, birkaç başak"""
    r = np.random.default_rng(tohum); Y = Yigin(); dip, uc, bs = np.array([.085, .078, .030]), np.array([.30, .235, .105]), np.array([.36, .265, .150])
    for k in range(300):
        x = r.normal(0, .17); a = x * 1.35 + r.normal(0, .20); b = r.uniform(.24, .74) * (1 - .5 * abs(x) / .4); Q = yol((x, 0, r.uniform(-.05, .05)), a, b, 9, np.sign(a + 1e-3) * r.uniform(0, .9), zu=r.uniform(-.06, .06)); n = 9; t = brm(np.gradient(Q, axis=0)); yan = brm(np.cross(t, (0, 0, 1)) + 1e-6); en = r.uniform(.0055, .0095); g = en * .5 * np.clip((1 - np.linspace(0, 1, n)) * 1.7, .12, 1)[:, None]; A, B = Q - yan * g, Q + yan * g; nn = brm(np.cross(yan, t) * np.sign(np.cross(yan, t)[:, 2:3] + 1e-9) + yan * r.uniform(-.7, .7)); kk = np.linspace(0, 1, n)[:-1, None] ** .8; v = np.exp(r.normal(0, .22)); w = r.random(); c = (dip * (1 - kk) + (uc * (1 - w * .45) + np.array([.16, .17, .055]) * w * .45) * kk) * v; Y.ekle(np.stack([A[:-1], B[:-1], A[1:]], 1), c, nn[:-1], 1.); Y.ekle(np.stack([B[:-1], B[1:], A[1:]], 1), c, nn[:-1], 1.)
        if r.random() < .22: p, tt = orn(Q, r.uniform(.86, 1., 26)); f = r.uniform(0, 6.28, 26); Y.igne(p, tt + np.stack([np.cos(f) * .4, np.zeros(26), np.sin(f) * .4], 1), r.uniform(.014, .024, 26), .0050, bs * v, brm(np.stack([np.cos(f), np.zeros(26), np.abs(np.sin(f)) + .5], 1)), .9)
    return Y
URET = {'ot': lambda: ot(4), 'gok1': lambda: goknar(11), 'gok2': lambda: goknar(29), 'lad1': lambda: ladin(5), 'lad2': lambda: ladin(18), 'cam1': lambda: cam(4), 'cam2': lambda: cam(21), 'mel1': lambda: melez(3), 'mel2': lambda: melez(14), 'kuru': lambda: kuru(8), 'hus': lambda: hus(6), 'mese': lambda: mese(9), 'cali': lambda: cali(12), 'kamis': lambda: kamis(2)}
EN = {}
def kart(ad, S=6):
    x, y, w, h, L = YER[ad]; P, R, N, G, E = URET[ad]().al(); pay = 5; m = np.abs(P[..., 0]).max(1); gen = float(np.quantile(m, .9995)); ox = (w / 2 - pay) / gen; EN[ad] = w / ox  # kartın gerçek eni (m); kenarda 5 piksel boşluk: komşu kart sızmaz
    Q = np.empty_like(P); Q[..., 0] = (P[..., 0] * ox + w / 2) * S; Q[..., 1] = (P[..., 1] * (h - pay) / L + 1) * S; Q[..., 2] = P[..., 2]; tas = m * ox > w / 2 - pay + .5  # hücreden taşan üçgenler atılır
    Q, R, N, G, E = Q[~tas], R[~tas], N[~tas], G[~tas], E[~tas]; b = boya(Q.astype('f4'), w * S, h * S, np.ones((1, 1), 'f4'), np.zeros((1, 3, 2), 'f4'), .5); A, C, Nn, Gg, Ee, Z = coz(*b, R, N, G, E, S, w, h); od = G < .5; W_ = (boya(Q[od].astype('f4'), w * S, h * S, np.ones((1, 1), 'f4'), np.zeros((1, 3, 2), 'f4'), .5)[0] >= 0).reshape(h, S, w, S).mean((1, 3))
    # derinlik gölgesi: çevresinden aşağıda kalan yer koyulaşır
    import cv2
    W_ = np.clip(cv2.dilate(W_.astype('f4'), np.ones((2, 2))) * 1.6, 0, 1); Gg = Gg * (1 - W_ * .72); m = np.maximum(cv2.GaussianBlur(A, (0, 0), 9), 1e-3); zb = cv2.GaussianBlur(Z * A, (0, 0), 9) / m; kat = cv2.GaussianBlur((A * b[4].reshape(h, S, w, S).mean((1, 3))).astype('f4'), (0, 0), 3); ao = np.clip(1 - 7. * np.maximum(zb - Z, 0) - .035 * np.maximum(kat - 1.5, 0), .35, 1)
    print(ad, 'üçgen', len(P), 'atılan', int(tas.sum()), 'dolu %', round(float(A.mean() * 100), 1), 'en', round(EN[ad], 2), 'm', flush=True); return A, C, Nn, Gg, ao
def kabuk(ad):
    """gövde şeridi 96x1024: yatayda kendini tekrar eder (u bir tur), v=0 dip"""
    w, h = 96, 1024; S = 3; H, W = h * S, w * S; r = np.random.default_rng(M_hash(ad)); g = lambda hy, hx_, t, o=4, k=.5: gur2((H, W), (hy, hx_), t, o, True, k); yy = np.linspace(0, 1, H)[:, None]
    if ad == 'k_gok': y = .60 * np.clip(np.abs(g(34, 11, 1) * 2 - 1) * 2.2, 0, 1) + .40 * g(240, 26, 2); y = y * (1 - .3 * yy); c = hx('#5d5247') * (.45 + 1.0 * y)[..., None]; c = c * (1 - .28 * (g(16, 3, 3) > .60)[..., None]) + .07 * hx('#8e9a86') * ss(.56, .74, g(28, 5, 4))[..., None] * 2.0; yos = ss(.14, .0, yy) * ss(.40, .62, g(30, 6, 7)); c = c * (1 - yos[..., None] * .7) + hx('#4c5a2a') * yos[..., None] * .5; gc = 0
    elif ad == 'k_cam':  # levhalı kabuk: dikey uzamış Voronoi
        n = 330; P = np.c_[r.random(n) * W, r.random(n) * H]; P3 = np.r_[P, P + [W, 0], P - [W, 0]]; from scipy.spatial import cKDTree; t = cKDTree(P3 * [1, .30]); X, Y_ = np.meshgrid(np.arange(W), np.arange(H)); X = X + (g(60, 6, 5) - .5) * 26; Y_ = Y_ + (g(60, 6, 6) - .5) * 60; d, i = t.query(np.c_[X.ravel(), Y_.ravel() * .30], k=2); e = ((d[:, 1] - d[:, 0]) / 11.).reshape(H, W); lev = ss(.05, .42, e); ton = r.random(n)[i[:, 0] % n].reshape(H, W); y = lev * (.62 + .38 * g(300, 16, 8)); a, b = hx('#6f5443'), hx('#93796a'); c = (a * (1 - ton[..., None]) + b * ton[..., None]) * (.35 + .75 * y)[..., None]; c = c * (1 - (1 - lev)[..., None] * .62); ust = ss(.45, .8, yy)[..., None]; c = c * (1 - ust * .55) + hx('#a87350') * (.45 + .6 * g(200, 10, 9))[..., None] * ust * .55; y = y * (1 - .5 * ust[..., 0])
    elif ad == 'k_hus': k = g(150, 3, 1, 3); iz = ss(.62, .72, g(330, 2.2, 2, 3)); koyu = ss(.60, .80, g(26, 4, 3)) * ss(1., .2, yy) + ss(.13, .02, yy) * ss(.25, .6, g(40, 6, 5)); koyu = np.clip(koyu, 0, 1); c = hx('#cfc6b6') * (.72 + .34 * k)[..., None]; c = c * (1 - iz[..., None] * .62); c = c * (1 - koyu[..., None] * .82) + hx('#2a2420') * koyu[..., None] * .8; y = .6 - .3 * iz - .35 * koyu * (1 - g(120, 14, 6))
    else: k = np.abs(gur2((H, W), (12, 13), 1, 4, True) * 2 - 1); cat = ss(.10, .0, k); cat2 = ss(.07, .0, np.abs(gur2((H, W), (7, 22), 2, 3, True) * 2 - 1)); lif = gur2((H, W), (26, 34), 3, 3, True, .6); y = np.clip(.75 * lif + .3 - .8 * cat - .35 * cat2, 0, 1); c = hx('#9a938a') * (.42 + .80 * y)[..., None]; sic = ss(.52, .75, g(9, 3, 4))[..., None]; c = c * (1 - sic * .35) + hx('#8a6a4c') * y[..., None] * sic * .30; ko = ss(.60, .8, g(12, 3, 9))[..., None]; c = c * (1 - .45 * ko)
    kuc = lambda a: a.reshape(h, S, w, S, *a.shape[2:]).mean((1, 3)); y = kuc(y); c = kuc(c); dx = (np.roll(y, -1, 1) - np.roll(y, 1, 1)) * 1.5; dy = np.gradient(y, axis=0) * 1.5; n = brm(np.stack([-dx, -dy, np.ones_like(y)], -1)); ao = np.clip(.55 + .6 * y, 0, 1); return np.ones((h, w)), c, n, np.zeros((h, w)), ao
def M_hash(s): return sum(ord(c) * 31 ** i for i, c in enumerate(s)) % 2 ** 31
if __name__ == '__main__':
    import os, json; ist = sys.argv[1:]; yol_ = KARALAMA + 'atlas.npz'; tam = dict(np.load(yol_)) if os.path.exists(yol_) else dict(A=np.zeros((AH, AW), 'f4'), C=np.zeros((AH, AW, 3), 'f4'), N=np.zeros((AH, AW, 3), 'f4') + np.array([0, 0, 1], 'f4'), G=np.zeros((AH, AW), 'f4'), O=np.ones((AH, AW), 'f4')); EN.update(json.load(open(KARALAMA + 'en.json')) if os.path.exists(KARALAMA + 'en.json') else {})
    for ad in list(YER) + list(KABUK):
        if ist and ad not in ist: continue
        if ad in YER: x, y, w, h, _ = YER[ad]; A, C, N, G, O = kart(ad)
        else: x, y, w, h = KABUK[ad], 0, 96, 1024; A, C, N, G, O = kabuk(ad)
        s = np.s_[y:y + h, x:x + w]; tam['A'][s] = A; tam['C'][s] = doldur(A, C); N = doldur(A, N); tam['N'][s] = brm(N); tam['G'][s] = doldur(A, G[..., None])[..., 0]; tam['O'][s] = doldur(A, O[..., None])[..., 0]
    np.savez(yol_, **tam); json.dump(EN, open(KARALAMA + 'en.json', 'w')); yaz8(KARALAMA + 'atlas_renk.png', srgb(tam['C'])); g = tam['A'][..., None]; yaz8(KARALAMA + 'atlas_bak.png', srgb(tam['C'] * g * 2.2 + (1 - g) * .22)); yaz8(KARALAMA + 'atlas_n.png', tam['N'] * .5 + .5); yaz8(KARALAMA + 'atlas_g.png', np.stack([tam['G'], tam['O'], tam['A']], -1))
