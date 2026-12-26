"""Sisli Liman'ın yerleşimi: veri/kale_liman.json. Biçim kale_gol.json ile aynı (KK.Yapi.yerlestir okur): yer başına { yapilar, makineler, mangalar, canlilar, esyalar } + üç ek liste, DÜNYA koordinatıyla: isiklar [[x, y, z, yarıçap]] (duran fenerler: KK.Sis.fenerler'e olduğu gibi verilir), acik [[x, z, r]] (KK.Bitki.ac: yapıların içinden ağaç çıkmasın), fener.mercek { x, y, z } (huzmenin kaynağı).
Yerler veri/harita_liman.json'dan okunur, kasaba gerçek arazinin setlerine oturtulur: arazi değişince yeniden çalıştırmak yeter. Denetim: node atolye/yapi/denet_liman.js   Plan: --plan cikti.png
Yer adları ve gruplar: fener (yapı kimlik/grup 'fener') · burc1, burc2 (yapı grup 'burc1'/'burc2', balistalar grup 'savunma') · liman (kasaba: grup 'liman'; rıhtım sessiz) · zincir: burc1 yerinde tur zincir1, zincir2 (grup 'zincir', kimlik 'zincir1'/'zincir2')"""
import json, math, os, sys, random, numpy as np
from liman_yer import Yer, KOK, ZC
PI = math.pi; yuv = lambda v, n=2: round(float(v), n); YR = Yer(); R = random.Random(7)
def yer(): return dict(yapilar=[], makineler=[], mangalar=[], canlilar=[], esyalar=[], isiklar=[], acik=[])
ACIK = dict(liman_ev1=[(8., 0.)], liman_ev2=[(7.4, 0.)], liman_ev3=[(9., 0.)], balikci=[(7.5, 0.)], kulube=[(4.2, 0.)], ambar=[(10., -8.), (10., 8.)], liman_kilise=[(10., -8.), (10., 7.)], kule_y1=[(7., 0.)], burc_kule=[(6., 0.)], basamak=[(6., 0.)], cadir2=[(4.5, 0.)])  # tür -> [(yarıçap, eksende kayma)]
class Koyucu:
    """dünya koordinatıyla yazar, yerin kendi eksenine çevirir"""
    def __init__(s, ad): s.ad = ad; s.p = YR.yer[ad]; s.K = yer(); s.c, s.q = math.cos(s.p['yon']), math.sin(s.p['yon'])
    def yerel(s, x, z): dx, dz = x - s.p['x'], z - s.p['z']; return dx * s.c + dz * s.q, dx * s.q - dz * s.c
    def _o(s, x, z, yon, kot): a, f = s.yerel(x, z); d = (yon - s.p['yon'] + PI) % (2 * PI) - PI; o = dict(sag=yuv(a), ileri=yuv(f), don=yuv(d, 3)); o.update(kot=yuv(kot)) if kot is not None else o.update(zemin=1); return o
    def yapi(s, tur, x, z, yon, kot=None, **k):
        e = dict(tur=tur, **s._o(x, z, yon, kot), **k); s.K['yapilar'].append(e)
        for r, boy in ACIK.get(tur, ()): s.acik(*don(x, z, yon, *((boy, 0.) if tur == 'ambar' else (0., boy))), r)
        return e
    def makine(s, tur, x, z, yon, kot=None, **k): s.K['makineler'].append(dict(tur=tur, **s._o(x, z, yon, kot), **k))
    def manga(s, x, z, yon, n, grup, kot=None, hat=None, **k):
        o = dict(**s._o(x, z, yon, kot), n=n, grup=grup, **k)
        if hat: a, b = s.yerel(hat[0], hat[1]), s.yerel(hat[2], hat[3]); o['hat'] = [yuv(q) for q in (*a, *b)]
        s.K['mangalar'].append(o)
    def esya(s, tur, x, z, yon=0., kot=None): s.K['esyalar'].append(dict(tur=tur, **s._o(x, z, yon, kot)))
    def canli(s, tur, x, z, n, r, **k): a, f = s.yerel(x, z); s.K['canlilar'].append(dict(tur=tur, sag=yuv(a), ileri=yuv(f), n=n, r=r, **k))
    def isik(s, x, y, z, r=9.): s.K['isiklar'].append([yuv(x), yuv(y), yuv(z), r])
    def acik(s, x, z, r): s.K['acik'].append([yuv(x, 1), yuv(z, 1), r])
def don(x, z, yon, lx, lz): c, q = math.cos(yon), math.sin(yon); return x + lx * c - lz * q, z + lx * q + lz * c  # yapının yerel noktası -> dünya
KULLANILAN = []  # (x, z, yarı en, yarı boy, yon): yapılar birbirine girmesin
def kutu_deger(a, b):  # iki yatık kutu değiyor mu (ayıran eksen)
    def kose(q): x, z, hx, hz, y = q; return [don(x, z, y, sx * hx, sz * hz) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
    A, B = kose(a), kose(b)
    for q in (a, b):
        for e in ((math.cos(q[4]), math.sin(q[4])), (-math.sin(q[4]), math.cos(q[4]))):
            pa = [x * e[0] + z * e[1] for x, z in A]; pb = [x * e[0] + z * e[1] for x, z in B]
            if max(pa) < min(pb) or max(pb) < min(pa): return False
    return True
bos = lambda q, pay=0.: not any(kutu_deger((q[0], q[1], q[2] + pay, q[3] + pay, q[4]), k) for k in KULLANILAN)
# ayak izi: tür -> (yarı en, yarı boy, ortanın z kayması)
IZ = dict(liman_ev1=(3.3, 5.4, 0), liman_ev2=(3.0, 4.8, 0), liman_ev3=(3.7, 6.2, 0), balikci=(5.6, 3.1, 0), ev2=(4.9, 3.7, 0), ev3=(6.2, 4.2, 0), ev1=(5.2, 3.8, 0), ambar=(15., 7.2, 0), kuyu=(1.6, 1.6, 0), odun=(2.2, 1.1, 0), ag=(3.9, 1.3, 0), sandik=(3.4, 1.7, 0), bahce=(4.6, .45, 0), kulube=(2.1, 1.9, 0), sandal=(3.2, 2.6, 0))
CAN = dict(liman_ev1=80, liman_ev2=65, liman_ev3=100, balikci=60, ev2=60, ev3=80, ev1=60, ambar=160); BOY = dict(liman_ev1=12.8, liman_ev2=9.8, liman_ev3=16.1, balikci=6.3, ev2=9.6, ev3=10., ev1=7.3, ambar=15.4)
def zemin_iz(x, z, yon, tur):  # ayak izinin altındaki kotlar
    hx, hz, _ = IZ[tur]; return np.array([float(YR.yuk(*don(x, z, yon, a * hx, b * hz))) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1)])
# ------------------------------------------------------------------ KASABA
def liman():
    G = Koyucu('liman'); p = G.p; X0, ZR, ZK = p['x'], YR.rihtim_z(), YR.yer['iskele1']['z']; QY = YR.yer['iskele1']['y']; ev = dict(sinif='ev', grup='liman', onem=.3, say='ev', nisan=True)
    # rıhtım: taş yüz, iki uçta köşe; vinçler kenarda
    n = 8; x0 = X0 - 12 * n + 12; cins = YR.yer['iskele1'].get('uzun', 160)
    for i in range(n): G.yapi('rihtim' if i in (1, 4, 6) else 'rihtim_duz', x0 + 24 * i, ZR, PI, 0., sessiz=1); KULLANILAN.append((x0 + 24 * i, ZR - 1.5, 12, 1.4, 0.))
    G.yapi('rihtim_kose', x0 - 12 - 4.5, ZR - 4.5, PI, 0., sessiz=1); G.yapi('rihtim_kose', x0 + 24 * (n - 1) + 12 + 4.5, ZR - 4.5, PI / 2, 0., sessiz=1)  # -X ucu; +X ucunda çeyrek dönük: yüzleri güneye ve doğuya bakar
    for x, a in ((X0 - 51, .10), (X0 + 45, -.12)): G.yapi('vinc', x, ZR - 4.7, PI + a, QY, sinif='yapi', grup='liman', kimlik='vinc%d' % (1 + (x > X0)), can=120, onem=.45, boy=15., r=4., ad='Liman vinci'); KULLANILAN.append((x, ZR - 4.7, 4.2, 4.2, 0.))
    # ahşap iskeleler
    for ad in ('iskele2', 'iskele3'):
        q = YR.yer[ad]; m = int(round(q.get('uzun', 60) / 12.))
        for i in range(m): G.yapi('iskele', q['x'], q['z'] + 5.4 + 12 * i, PI / 2, .9, sinif='yapi', grup='liman', can=50, onem=.1, boy=2., r=5., sessiz=1)
        for i in (1, 3): G.yapi('fanus', q['x'] + 1.9, q['z'] + 5 + 12 * i, PI / 2, 1.95, sessiz=1); G.isik(q['x'] + 1.2, 5.1, q['z'] + 5 + 12 * i, 8.)
    KUL_ = lambda i: (min, max)[i](q[0] for q in ambarlar) + (-32., 30.)[i]
    # arsalar: arazi atölyesi evlerin, ambarların ve kilisenin düzlenmiş yerlerini verir (harita kasaba listesi: x z y yon en boy); sokak izleri onlara göre boyalıdır
    ARSA = YR.h.get('kasaba') or []; ambarlar = [(q['x'], q['z'], q['yon'], q['y']) for q in ARSA if q['tur'] == 'ambar'] or [(X0 - 74, ZK - 23.5, PI, QY), (X0 - 24, ZK - 23.5, PI, QY), (X0 + 26, ZK - 23.5, PI, QY), (X0 + 76, ZK - 23.5, PI, QY)]
    for i, (x, z, a, h) in enumerate(ambarlar):
        a += (.02, -.03, .03, -.02)[i % 4]; giz = (['hurdic'], ['mazgal'], [], ['hurdic', 'mazgal'])[i % 4]; G.yapi('ambar', x, z, a, h, **dict(ev, can=160, onem=.4), boy=15.4, r=11., ad='Ambar', **(dict(gizle=giz) if giz else {})); KULLANILAN.append((x, z, *IZ['ambar'][:2], a)); [G.isik(*(lambda q: (q[0], h + 3., q[1]))(don(x, z, a, dx, -6.8)), 8.) for dx in (-8.2, 8.2)]
    # setler: her set için düz aralık (z) ve kot; x boyunca örneklenir
    setler = []; zz = np.arange(ZK - 24, ZK - 360, -1.); XS = np.arange(X0 - 215, X0 + 216, 6.); H = np.stack([YR.yuk(np.full_like(zz, x), zz) for x in XS]); kot = QY; k = 0
    while k < 9:
        h = H.ravel(); a = h[(h > kot + 2.2) & (h < kot + 6.5)]
        if len(a) < 50: break
        hi, ke = np.histogram(a, 40); kot = float(ke[hi.argmax()] + (ke[1] - ke[0]) / 2); L = {}
        for i, x in enumerate(XS):
            m = np.abs(H[i] - kot) < .55
            if m.sum() > 8: j = np.where(m)[0]; L[float(x)] = (float(zz[j[0]]), float(zz[j[-1]]))
        setler.append((kot, L)); k += 1
    # setin iki kenarı düzgün eğriyle uydurulur; eğriden sapan yer (setleri kesen ana yol) boş bırakılır
    def uydur(L):
        X = np.array(sorted(L)); A = np.array([L[x] for x in X]); m = np.ones(len(X), bool)
        for _ in range(5): c = [np.polyfit(X[m] - X0, A[m, i], 4) for i in (0, 1)]; r = np.max([np.abs(np.polyval(c[i], X - X0) - A[:, i]) for i in (0, 1)], 0); m = r < max(1.4, np.median(r) * 2.2)
        return c, set(float(x) for x in X[~m]), float(X.min()), float(X.max())
    setler = [(k_, uydur(L)) for k_, L in setler]; yol_ = lambda L, x, pay=5.: any(abs(x - q) < pay for q in L[1])
    ara = lambda L, x: (float(np.polyval(L[0][0], x - X0)), float(np.polyval(L[0][1], x - X0))) if L[2] - 3 < x < L[3] + 3 else None
    egim = lambda L, x: math.atan2(float(np.polyval(L[0][0], x + 4 - X0) - np.polyval(L[0][0], x - 4 - X0)), 8.)  # setin deniz kenarının eğimi -> evin dönüklüğü
    global SETLER; SETLER = setler
    # kilise: üçüncü set, limanın solunda; ekseni set boyunca, kulesi batıda
    ki = next((q for q in ARSA if q['tur'] == 'kilise'), None); kot, L = setler[2]; xk = X0 - 62; zk = (sum(ara(L, xk)) / 2) - .5; yk = -PI / 2 - egim(L, xk) * .8
    if ki: xk, zk, kot = ki['x'], ki['z'], ki['y']; yk = -PI / 2; xk, zk = don(xk, zk, yk, -1.2, -1.8)
    G.yapi('liman_kilise', xk, zk, yk, kot + .1, sinif='yapi', grup='liman', kimlik='kilise', can=320, onem=.5, boy=34., r=9., ad='Liman kilisesi'); KULLANILAN.append((*don(xk, zk, yk, 1.4, 1.8), 7.4, 15.2, yk))
    # sokak merdivenleri: setler arasında, her sette başka yerde
    mer = []
    for k, xs in enumerate(((-57, 60), (0, 130), (-90, 60), (-57, 90), (0, -120), (60,), (-57,)) if ARSA else ((-96, 12, 104), (-30, 66), (-84, 30, 122), (-8, 78), (-58, 44), (2, 88), (-36,))):
        alt = (QY, None) if k == 0 else setler[k - 1]; ust = setler[k] if k < len(setler) else None
        if not ust: break
        for dx in xs:
            x = X0 + dx; u = ara(ust[1], x)
            if not u: continue
            zs = np.arange(u[0] + 16, u[0] - 4, -.5); h = YR.yuk(np.full_like(zs, x), zs); orta = (alt[0] + ust[0]) / 2; j = np.where(h > orta)[0]
            if not len(j): continue
            z = float(zs[j[0]]); yo = -egim(ust[1], x); fark = ust[0] - alt[0]
            if not 3.4 < fark < 5.2: continue
            if any(abs(x - e['x']) < e['en'] / 2 + 2.6 and abs(z - e['z']) < e['boy'] / 2 + 5.4 for e in ARSA): continue
            kt = ust[0] - 4.3 + .12; G.yapi('basamak', x, z, yo, kt, sessiz=1); mer.append((x, z, yo, k)); KULLANILAN.append((x, z, 2.4, 6.6, yo)); lx, lz = don(x, z, yo, -2.4, -5.2); G.yapi('fanus', lx, lz, yo + PI, ust[0], sessiz=1); G.isik(lx, ust[0] + 3.1, lz, 9.)
    # evler: set set; deniz kenarına yakın sıra, aralarında dar geçitler. (tür, sonraki boşluk)
    T = ['liman_ev1', 'liman_ev3', 'liman_ev2', 'balikci', 'liman_ev2', 'liman_ev1', 'liman_ev3', 'liman_ev1', 'balikci', 'liman_ev2']; tn = 0; evler = []; EV = sorted((q for q in ARSA if q['tur'] == 'ev'), key=lambda q: (q['y'], q['x']))
    def dene_koy(tur, x, z, yo, pay=.3):
        w = (x, z, *IZ[tur][:2], yo); return bos(w, pay) and (KULLANILAN.append(w) or True)
    for no, q in enumerate(EV):  # arsaya ev: bitişik ikizler, yanında kulübesi olan tek ev ya da alçak balıkçı evi. Cepheler hafif oynar, kimi öne kimi arkaya kayar
        k = min(range(len(setler)), key=lambda i: abs(setler[i][0] - q['y'])); W = lambda lx, lz: don(q['x'], q['z'], q['yon'], lx, lz); yo = q['yon'] + R.uniform(-.05, .05); hb = q['boy'] / 2; tip = (no * 7 + k * 3) % 9; tip = 0 if tip < 4 else 1 if tip < 7 else 2; kz = lambda hz: R.uniform(-1, 1) * max(0., hb - hz - .3)
        if k >= 6 and tip == 0 and R.random() < .5: tip = 2
        if tip == 0:
            a_, b_ = (('liman_ev1', 'liman_ev2'), ('liman_ev2', 'liman_ev3'), ('liman_ev2', 'liman_ev1'), ('liman_ev3', 'liman_ev2'))[(no + k) % 4]; wa, wb = IZ[a_][0], IZ[b_][0]; g = .5; za = kz(IZ[a_][1]); zb = max(-hb + IZ[b_][1], min(hb - IZ[b_][1], za + R.uniform(-1.6, 1.6)))
            for tur, lx, lz in ((a_, -(wb + g / 2), za), (b_, wa + g / 2, zb)):
                x, z = W(lx, lz); evler.append((tur, x, z, yo + R.uniform(-.025, .025), q['y'], k)); KULLANILAN.append((x, z, *IZ[tur][:2], yo))
        elif tip == 1:
            tur = ('liman_ev3', 'liman_ev1', 'liman_ev3')[no % 3]; s_ = 1 if R.random() < .5 else -1; x, z = W(-s_ * 2.9, kz(IZ[tur][1])); evler.append((tur, x, z, yo, q['y'], k)); KULLANILAN.append((x, z, *IZ[tur][:2], yo)); x, z = W(s_ * 4.6, hb - 2.6 - R.uniform(0, 1.)); G.yapi('kulube', x, z, yo + R.uniform(-.1, .1), q['y'] + .02, sinif='ev', grup='liman', can=30, onem=.1, boy=2.8, r=2.2); KULLANILAN.append((x, z, *IZ['kulube'][:2], yo)); x, z = W(s_ * 4.4, -hb + 2.2); (G.yapi('odun', x, z, yo + PI / 2 * R.choice((0, 1)), q['y'] + .02, sessiz=1) if R.random() < .6 else None)
        else: x, z = W(R.uniform(-.8, .8), hb - 3.6 - R.uniform(0, 1.5)); evler.append(('balikci', x, z, yo, q['y'], k)); KULLANILAN.append((x, z, *IZ['balikci'][:2], yo)); (G.yapi('bahce', *W(R.uniform(-1.5, 1.5), -hb + .6), yo + R.uniform(-.04, .04), q['y'], sessiz=1) if R.random() < .7 else None)
        for s_ in (-1, 1):  # yan bahçe duvarı
            if R.random() < .42:
                x, z = W(s_ * (q['en'] / 2 + 1.1), R.uniform(-1.5, 1.5)); w = (x, z, *IZ['bahce'][:2], q['yon'] + PI / 2); h = zemin_iz(x, z, q['yon'] + PI / 2, 'bahce')
                if bos(w, .1) and h.max() - h.min() < .9: KULLANILAN.append(w); G.yapi('bahce', x, z, q['yon'] + PI / 2 + R.uniform(-.06, .06), float(np.median(h)) + .02, sessiz=1)
    # (set, batı ucu, doğu ucu, ev sayısı, geri çekilme): evler ikişer üçer öbekler halinde, aralarında bahçe ve ağaç kalır
    for k, a, b, adet, pay in () if EV else ((0, -126, 132, 10, .55), (1, -112, 124, 8, .35), (2, -22, 112, 5, .5), (3, -96, 100, 7, .4), (4, -84, 92, 6, .6), (5, -74, 78, 6, .4), (6, -56, 60, 5, .5), (7, -30, 34, 3, .4)):
        if k >= len(setler): break
        kot, L = setler[k]; no = max(1, round(adet / 2.6)); kal = adet
        for o in range(no):
            m = min(kal, max(1, round(kal / (no - o) + R.uniform(-.7, .7)))); kal -= m; x = X0 + a + (b - a) * (o + .5) / no + R.uniform(-9, 9) - 4.2 * m
            for i in range(m):
                tur = T[tn % len(T)]; tn += 1; tur = 'balikci' if k >= 6 and R.random() < .4 else tur; hx, hz, _ = IZ[tur]
                for dene in range(26):
                    xx = x + hx + dene * 1.5; u = ara(L, xx)
                    if not u or yol_(L, xx, 6.5): continue
                    eg = egim(L, xx); yo = PI - eg + R.uniform(-.09, .09); z = u[0] - hz - 1.2 - max(0., u[0] - u[1] - 2 * hz - 3.) * pay * R.uniform(.2, 1.); h = zemin_iz(xx, z, yo, tur); q = (xx, z, hx, hz, yo)
                    if h.max() < kot + .75 and h.min() > kot - 1.5 and bos(q, .35): KULLANILAN.append(q); evler.append((tur, xx, z, yo, kot, k)); x = xx + hx + R.choice((.8, 1.2, 1.8, 2.6)); break
    for tur, x, z, yo, kot, k in evler: G.yapi(tur, x, z, yo, kot + .06, **dict(ev, can=CAN[tur]), boy=BOY[tur], r=5.5)
    for x, z, a, t2 in ((KUL_(0) - 20, ZK - 20, .22, 'balikci'), (KUL_(1) + 34, ZK - 21, -.18, 'balikci'), (KUL_(1) + 47, ZK - 24, -.3, 'balikci')):  # kıyıda, setlerin dışında balıkçı evleri
        h = zemin_iz(x, z, PI + a, t2); w = (x, z, *IZ[t2][:2], PI + a)
        if h.max() - h.min() < 1.6 and h.min() > 1.5 and bos(w): KULLANILAN.append(w); evler.append((t2, x, z, PI + a, float(h.max()) - .1, 0))
    # ev önü ve arkası: odun, küfe, ağ, kuyu
    r2 = random.Random(3)
    for i, (tur, x, z, yo, kot, k) in enumerate(evler):
        hx, hz, _ = IZ[tur]
        for tr, lx, lz, dn in ((('odun', hx + 1.15, r2.uniform(-1, 2), PI / 2 * r2.choice((1, -1))),) if i % 3 == 0 else ()) + ((('sandik', r2.uniform(-1.5, 1.5), -hz - 2.4, r2.uniform(-.3, .3)),) if i % 5 == 1 else ()) + ((('ag', r2.uniform(-1, 1), -hz - 2.6, r2.uniform(-.15, .15)),) if k < 2 and i % 4 == 2 else ()):
            wx, wz = don(x, z, yo, lx, lz); q = (wx, wz, *IZ[tr][:2], yo + dn); h = zemin_iz(wx, wz, yo + dn, tr)
            if h.max() - h.min() < .8 and bos(q, .1): KULLANILAN.append(q); G.yapi(tr, wx, wz, yo + dn, float(np.median(h)) + .02, sessiz=1)
    for x, z, a, in ((KUL_(0) - 6, ZK - 9.5, .3), (KUL_(1) + 22, ZK - 9., -.25), (KUL_(1) + 38, ZK - 12., .6), (X0 - 104, ZK - 7.5, .1)):  # kıyıya çekilmiş sandallar
        h = zemin_iz(x, z, a, 'sandal'); w = (x, z, *IZ['sandal'][:2], a)
        if h.max() - h.min() < 1. and h.min() > .8 and bos(w, .2): KULLANILAN.append(w); G.yapi('sandal', x, z, a, float(np.median(h)) + .02, sinif='yapi', grup='liman', can=20, onem=.05, boy=1.2, r=3., sessiz=1)
    for k in (0, 1, 3, 5):  # sokak fenerleri: setlerin deniz kenarı
        if k >= len(setler): break
        kot, L = setler[k]
        for dx in range(-128 + k * 9, 140 - k * 9, 44):
            u = ara(L, X0 + dx)
            if u and not yol_(L, X0 + dx, 6.) and bos((X0 + dx, u[0] - 1.4, .4, .4, 0.), .1): G.yapi('fanus', X0 + dx, u[0] - 1.4, PI * (dx % 3 == 0), kot, sessiz=1); G.isik(X0 + dx, kot + 3.1, u[0] - 1.4, 9.)
    for k, dx in ((0, 34), (2, 4), (3, -30)):
        kot, L = setler[k]; u = ara(L, X0 + dx); z = u[0] - 5.; q = (X0 + dx, z, 1.8, 1.8, 0.)
        if bos(q): KULLANILAN.append(q); G.yapi('kuyu', X0 + dx, z, .3, kot, sessiz=1)
    # set duvarları: dolu sokakların deniz kenarı
    for k, a, b in ((0, -150, 150), (1, -120, 130), (2, -100, 120), (3, -80, 90)):
        kot, L = setler[k]; x = X0 + a
        while x < X0 + b:
            u = ara(L, x); eg = egim(L, x)
            if u and not yol_(L, x, 7.) and not any(m[3] == k and abs(m[0] - x) < 9.4 for m in mer): z = u[0] + 3.4; h = float(YR.yuk(*don(x, z, PI - eg, 0, -2.2))); (G.yapi('istinat', x, z, PI - eg, kot + .05, sessiz=1, **dict(sx=yuv(1 / math.cos(eg), 3))) if h < kot - .6 else None)
            x += 13.8
    # meydan: vinçlerin arkası taş döşeli, ana yolun başına kadar
    for j in range(3):
        for i in range(14):
            x, z = X0 - 78 + 12 * i, ZR - 13.4 - 4.5 - 9 * j; h = YR.yuk(np.array([x - 5, x, x + 5] * 2), np.array([z - 4] * 3 + [z + 4] * 3))
            if h.max() - h.min() < .35: G.yapi('yol', x, z, PI * (i + j & 1), float(h.max()) + .02, sessiz=1)
    # rıhtım eşyası
    for x, dz, a, t in ((X0 - 78, 10.2, .1, 'sandik'), (X0 - 36, 9.4, -.2, 'sandik'), (X0 - 8, 10.4, .3, 'ag'), (X0 + 9, 9.0, .05, 'sandik'), (X0 + 62, 9.8, -.1, 'sandik'), (X0 + 84, 10.6, .2, 'ag'), (X0 - 64, 10.8, .0, 'ag')): G.yapi(t, x, ZR - dz, PI + a, QY, sessiz=1)
    for x in (X0 - 88, X0 - 34, X0 + 20, X0 + 74): G.yapi('fanus', x, ZR - 1.7, 0., QY + .15, sessiz=1); G.isik(x, QY + 3.2, ZR - 2.4, 10.)
    for x, z in ((X0 - 44, 12.4), (X0 - 42.7, 12.9), (X0 - 43.4, 11.6), (X0 + 34, 12.), (X0 + 35.3, 12.5), (X0 + 58, 11.4)): G.esya('fici', x, ZR - z, 0., QY)
    G.esya('araba', X0 - 12, ZR - 13., 1.2, QY); G.esya('araba', X0 + 50, ZR - 12.4, -.7, QY)
    # iki uçta liman kuleleri (üstü açık, balistalı) ve arkadaki sur: yalnız karaya karşı
    KUL = (min(q[0] for q in ambarlar) - 32., max(q[0] for q in ambarlar) + 30.)
    for q, ad in ((0, 'lk1'), (1, 'lk2')): x, z = KUL[q], ZK - 12.; h = float(YR.yuk(x, z)); G.yapi('kule_y1', x, z, PI, h, sinif='kule', kimlik=ad, grup='limanKule', can=250, onem=.9, boy=18., r=5.4, gizle=['cati'], ad='Liman kulesi'); G.makine('balista', x, z, PI, h + 18.03, grup='limanBalista', ust=ad); KULLANILAN.append((x, z, 6., 6., 0.))
    # sur: son setin ardında, yamacın kotunu en az değiştiren çizgide yürür (z her 4 m'de seçilir), 12 m'lik parçalar; her üç parçada bir kule
    kot, L = setler[-1]; xs = np.arange(X0 - 152., X0 + 153., 4.); z0 = np.array([(ara(L, x) or (None, np.nan))[1] for x in xs], float); iyi = ~np.isnan(z0)
    if iyi.sum() > 12:
        z0 = np.interp(xs, xs[iyi], z0[iyi]); z0 = np.convolve(np.pad(z0, 6, 'edge'), np.ones(13) / 13, 'valid') + 2.; ZZ = z0[:, None] + np.arange(-14., 9., 1.)[None]; HH = np.stack([YR.yuk(np.full(ZZ.shape[1], x), z) for x, z in zip(xs, ZZ)]); n = ZZ.shape[1]; M = np.zeros((len(xs), n)); G_ = np.zeros((len(xs), n), int)
        for q in range(1, len(xs)):
            D = np.abs(HH[q][:, None] - HH[q - 1][None]) * 1.5 + .12 * (ZZ[q][:, None] - ZZ[q - 1][None]) ** 2 + M[q - 1][None]; G_[q] = D.argmin(1); M[q] = D.min(1) + .02 * np.abs(np.arange(n) - 14)
        a = int(M[-1].argmin()); yol = [a]
        for q in range(len(xs) - 1, 0, -1): a = int(G_[q][a]); yol.append(a)
        W = [(float(xs[q]), float(ZZ[q][a])) for q, a in enumerate(yol[::-1])][::3]
        for i, ((xa, za), (xb, zb)) in enumerate(zip(W[:-1], W[1:])):
            yo = math.atan2(zb - za, xb - xa); u = np.linspace(0, 1, 7); e = np.array([-1.8, 0, 1.8]); h = YR.yuk((xa + (xb - xa) * u)[:, None] - math.sin(yo) * e, (za + (zb - za) * u)[:, None] + math.cos(yo) * e); lo, hi = float(h.min()), float(h.max()); G.yapi('sur_k', (xa + xb) / 2, (za + zb) / 2, yo, min(max(float(np.median(h)), hi - 1.6), lo + 2.8), sinif='sur', grup='limanSur', can=300, onem=.12, boy=10.2, r=6.5, sx=yuv(math.hypot(xb - xa, zb - za) / 12, 3), gizle=['hurdic'], sessiz=1)
            if i % 4 == 0 or i == len(W) - 2: x, z = (xa, za) if i % 4 == 0 else (xb, zb); h = YR.cevre(x, z, 4.8); G.yapi('kule_y1', x, z, yo, min(float(np.median(h)) + .9, float(h.min()) + 2.8), sinif='kule', grup='limanSur', can=250, onem=.2, boy=18., r=5.4, sessiz=1)
    # askerler ve halk
    for x, n_ in ((X0 - 68, 6), (X0 - 2, 6), (X0 + 66, 6)): G.manga(x, ZR - 5.2, PI, n_, 'limanAsker', QY + .03, hat=[x - 7, ZR - 3.6, x + 7, ZR - 3.6])
    for q, ad in ((0, 'lk1'), (1, 'lk2')): x, z = KUL[q], ZK - 12.; G.manga(x, z, PI, 4, 'limanOkcu', float(YR.yuk(x, z)) + 18.03, ust=ad, kule=3.2)
    G.canli('koylu', X0 + 10, ZR - 13, 10, 40, grup='halk'); G.canli('kadin', X0 - 20, ara(setler[0][1], X0 - 20)[0] - 6, 8, 40, grup='halk'); return G.K
# ------------------------------------------------------------------ BURÇLAR
def burc(ad):
    G = Koyucu(ad); X, Y, Z, yo = YR.burc(ad); no = ad[-1]; W = lambda lx, lz: don(X, Z, yo, lx, lz); H = 18.36
    G.yapi('burc', X, Z, yo, Y, sinif='kule', kimlik=ad, grup=ad, can=700, onem=1.3, boy=18., r=13.5, ad='Liman burcu')
    for f in (-62, 0, 62): a = math.radians(f); x, z = W(math.sin(a) * 8.5, -math.cos(a) * 8.5); G.makine('balista', x, z, yo + a, Y + H, grup='savunma', ust=ad)
    for f0, f1, n in ((-100, -76, 3), (-44, -20, 3), (20, 44, 3), (76, 100, 3)): a, b = math.radians(f0), math.radians(f1); p, q, m = W(math.sin(a) * 11., -math.cos(a) * 11.), W(math.sin(b) * 11., -math.cos(b) * 11.), W(math.sin((a + b) / 2) * 11., -math.cos((a + b) / 2) * 11.); G.manga(*m, yo + (a + b) / 2, n, 'burcOkcu', Y + 18.04, hat=[*p, *q], ust=ad)
    # avlu: burcun arkası (kara yanı). Gerçek zemine oturur
    def duz(lx, lz): x, z = W(lx, lz); return x, z, float(YR.yuk(x, z))
    x, z, h = duz(-6 if no == '1' else 7, 25); G.makine('mancinik', x, z, yo, h, grup='avluMancinik')
    q = 1 if no == '1' else -1; x, z, h = duz(q * 13.5, 17.5); G.yapi('burc_kule', x, z, yo, h, sinif='kule', kimlik='gk' + no, grup='burcKule', can=220, onem=.6, boy=19.3, r=3.6, ad='Gözetleme kulesi'); G.manga(x, z, yo, 3, 'burcOkcu', h + 19.34, ust='gk' + no, kule=2.0)
    for tur, lx, lz, dn in (('cadir2', q * -13, 20, .5), ('cadir2', q * -10.5, 24.5, .7), ('sandik', 1.5, 18.6, PI + .1), ('odun', q * 5.5, 19.6, .2), ('mangal', -3.2, 16.2, 0), ('mangal', 3.2, 16.2, 0), ('bayrak', q * -5.5, 17.2, 0), ('yigin', q * 9.5, 23.5, 1.)): x, z, h = duz(lx, lz); G.yapi(tur, x, z, yo + dn, h, sessiz=1)
    for lx, lz in ((-1.2, 20.4), (0.1, 20.9), (-.6, 21.6)): x, z, h = duz(lx, lz); G.esya('fici', x, z, 0., h)
    x, z, h = duz(q * 2.5, 22); G.manga(x, z, yo, 6, 'burcAsker')
    G.acik(X, Z, 34.)
    if no == '1':  # zincirin iki yarısı bu yerle gelir
        from liman_yapilar import zincir_eksen
        for i in (1, 2): L, (cx, cz, a) = zincir_eksen(i); G.yapi('zincir%d' % i, cx, cz, a, 0., sinif='yapi', kimlik='zincir%d' % i, grup='zincir', can=500, onem=.05, nisan=False, boy=6., r=6., sessiz=1)
        P, m = YR.zincir(); n = m
        for i0, i1, bas in ((0, m, 0), (m, len(P) - 1, m)): [G.isik(*(lambda q: (q[0], q[1] - 1.2, q[2]))((P[i] + P[i + 1]) / 2), 7.) for i in range(i0, i1) if (i - bas) % 29 == 14]
    return G.K
# ------------------------------------------------------------------ DENİZ FENERİ
def fener():
    G = Koyucu('fener'); X, Y, Z, yo = YR.fener(); W = lambda lx, lz: don(X, Z, yo, lx, lz); G.yapi('fener', X, Z, yo, Y, sinif='kule', kimlik='fener', grup='fener', can=420, onem=1.4, boy=38., r=5., ad='Deniz feneri')
    def duz(lx, lz): x, z = W(lx, lz); return x, z, float(YR.yuk(x, z))
    for tur, lx, lz, dn in (('balikci', -9., 25., .25), ('odun', -2.6, 27.5, 1.7), ('kuyu', 4.5, 22., .4), ('ag', 9.5, 27., -.5), ('sandik', 6., 31.5, 2.4), ('fanus', 2.2, 13.2, PI), ('fanus', -4.2, 20.6, PI + .4), ('mangal', 6.2, 14.4, 0)):
        x, z, h = duz(lx, lz); G.yapi(tur, x, z, yo + dn, h - (.06 if tur == 'balikci' else 0), **(dict(sinif='ev', grup='bekci', can=60, onem=.2, boy=6.3, r=5., ad='Bekçi evi') if tur == 'balikci' else dict(sessiz=1)))
        if tur == 'fanus': G.isik(x, h + 3.1, z, 9.)
    # kayadan aşağı inen basamaklar: arazinin eğimi merdivene en çok uyan hat aranır (üç kol, yoksa iki)
    en = None
    for n in (3, 2):
        for b in range(0, 360, 4):
            a = math.radians(b); sx, cz = math.sin(a), -math.cos(a)
            for r0 in range(22, 46, 2):
                for px in (-12, -6, 0, 6, 12):
                    ox, oz = X + px * math.cos(a), Z + px * math.sin(a); r = np.linspace(r0, r0 + 9.6 * n, 8 * n + 1); g = YR.yuk(ox + sx * r, oz + cz * r); y0 = float(g[0]); f_ = y0 + .05 - (r - r0) * 4.3 / 9.6 - g
                    if f_.min() > -.3 and f_.max() < 2.6 and (en is None or f_.max() - f_.min() < en[0]): en = (f_.max() - f_.min(), n, a, r0, ox, oz, y0)
        if en: break
    if en:
        _, n, a, r0, ox, oz, y0 = en; W2 = lambda r, q=0.: (ox + math.sin(a) * r + math.cos(a) * q, oz - math.cos(a) * r + math.sin(a) * q)
        for i in range(n): G.yapi('basamak', *W2(r0 + 9.6 * (i + .5)), a + PI, y0 + .05 - 4.3 * (i + 1), sessiz=1)
        for r, q in ((r0 - 1.2, 2.5), (r0 + 9.6 * n + 1.5, -2.4)): x, z = W2(r, q); h = float(YR.yuk(x, z)); G.yapi('fanus', x, z, a, h, sessiz=1); G.isik(x, h + 3.1, z, 9.)
    for lx, lz, n in ((3.5, 17.5, 5), (-10, 17, 4)): x, z, h = duz(lx, lz); G.manga(x, z, yo, n, 'fenerOkcu')
    for lx, lz in ((8.2, 18.4), (9.4, 19.)): x, z, h = duz(lx, lz); G.esya('fici', x, z, 0., h)
    G.acik(X, Z, 46.); G.K['mercek'] = dict(x=yuv(X), y=yuv(Y + 32.02), z=yuv(Z)); return G.K
def plan(K, yol, x0=0, x1=660, z0=-1130, z1=-640, o=2.4):
    from PIL import Image, ImageDraw
    X, Z = np.meshgrid(np.arange(x0, x1, 1 / o), np.arange(z0, z1, 1 / o)); H = YR.yuk(X, Z); gy, gx = np.gradient(H, 1 / o); s = np.clip((gx * .5 + gy * .5 + .7) / np.sqrt(1 + gx ** 2 + gy ** 2), 0, 1); im = np.stack([s * 200] * 3, -1); im[H < 0] = [30, 60, 110]; im = Image.fromarray(im.astype('u1')); D = ImageDraw.Draw(im); RN = dict(basamak=(255, 220, 90), istinat=(170, 120, 80), rihtim=(150, 150, 170), rihtim_kose=(150, 150, 170), fanus=(255, 250, 120), sur=(120, 60, 60))
    for ad, k in K.items():
        p = YR.yer[ad]; c, q = math.cos(p['yon']), math.sin(p['yon'])
        for e in k['yapilar']:
            x, z = p['x'] + e['sag'] * c + e['ileri'] * q, p['z'] + e['sag'] * q - e['ileri'] * c; yo = p['yon'] + e['don']; hx, hz = dict(basamak=(1.8, 4.8), istinat=(7, 2.), rihtim=(12, 4.5), rihtim_kose=(4.5, 4.5), liman_kilise=(5.4, 13.5), sur=(12, 1.5), burc=(13.5, 13.5), kule_y1=(4.5, 4.5), burc_kule=(3, 3), fener=(8, 8), vinc=(3, 3), iskele=(6, 1.8)).get(e['tur'], IZ.get(e['tur'], (1, 1, 0))[:2]); C = [don(x, z, yo, a * hx, b * hz) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))]; D.polygon([((a - x0) * o, (b - z0) * o) for a, b in C], outline=RN.get(e['tur'], (255, 90, 60)), fill=None if e['tur'] in ('istinat', 'rihtim') else (120, 50, 40) if 'ev' in e['tur'] or e['tur'] in ('ambar', 'balikci') else None); fx, fz = don(x, z, yo, 0, -hz); D.line([((x - x0) * o, (z - z0) * o), ((fx - x0) * o, (fz - z0) * o)], fill=(255, 255, 255))
        for e in k['makineler']: x, z = p['x'] + e['sag'] * c + e['ileri'] * q, p['z'] + e['sag'] * q - e['ileri'] * c; D.ellipse([(x - x0) * o - 4, (z - z0) * o - 4, (x - x0) * o + 4, (z - z0) * o + 4], outline=(90, 255, 120))
    im.save(yol)
if __name__ == '__main__':
    K = dict(fener=fener(), burc1=burc('burc1'), burc2=burc('burc2'), liman=liman()); f = KOK + '/veri/kale_liman.json'; json.dump(K, open(f, 'w'), ensure_ascii=False, separators=(',', ':')); print({a: {b: len(c) for b, c in v.items() if isinstance(c, list) and c} for a, v in K.items()}, os.path.getsize(f) // 1024, 'KB', YR.kaynak); say = {}
    for v in K.values():
        for e in v['yapilar']: say[e['tur']] = say.get(e['tur'], 0) + 1
    print(say)
    if '--plan' in sys.argv: plan(K, sys.argv[sys.argv.index('--plan') + 1])
