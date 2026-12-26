"""Ak Geçit'in yerleşimi: veri/kale_karli.json. Biçim kale_gol.json / kale_liman.json ile aynı (KK.Yapi.yerlestir okur): yer başına { yapilar, makineler, mangalar, canlilar, esyalar } + ek listeler DÜNYA koordinatıyla: isiklar [[x, y, z, r]], acik [[x, z, r]] (ağaç dikilmez), manastir.sunak { x, y, z }, manastir.can { x, y, z }.
Yerler veri/harita_karli.json'dan, kaya yüzleri gerçek ağdan okunur (karli_yer.py): arazi değişince yeniden çalıştırmak yeter. Denetim: node atolye/yapi/denet_karli.js
Gruplar ve kimlikler: manastir: nef ('nef'), canKulesi ('can'), manastir (hücreler), manastirBalista, manastirOkcu, manastirAsker · teras1, teras2: aynı gruplar · surlar: sur, surKule ('sk0'-'sk4'), gecitKapi ('gkapi') · kopru: kopru ('kemer1'-'kemer5', 'ayak1'-'ayak4') · kopru_bati, kopru_dogu: kopruKule ('kk1'-'kk4'), kopruBalista · kamp1, kamp2: aynı adlı gruplar + 'kampAsker', 'kampMancinik'"""
import json, math, os, sys, random, numpy as np
from karli_yer import Yer, isinci, KOK, SK
PI = math.pi; yuv = lambda v, n=2: round(float(v), n); YR = Yer(); R = random.Random(11)
def yer(): return dict(yapilar=[], makineler=[], mangalar=[], canlilar=[], esyalar=[], isiklar=[], acik=[])
class Koyucu:
    """yerin kendi ekseninde (sağ, ileri) çalışır; dünya koordinatı isteyenler .D(sag, ileri)"""
    def __init__(s, ad, kutu=None): s.ad = ad; s.p = YR.yer[ad]; s.K = yer(); s.c, s.q = math.cos(s.p['yon']), math.sin(s.p['yon']); r = kutu or 160; s.P, s.F = YR.ag(s.p['x'] - r, s.p['x'] + r, s.p['z'] - r, s.p['z'] + r); s.sc, s._m = isinci(s.P, s.F)
    def D(s, sag, ileri): return s.p['x'] + sag * s.c + ileri * s.q, s.p['z'] + sag * s.q - ileri * s.c
    def yerel(s, x, z): dx, dz = x - s.p['x'], z - s.p['z']; return dx * s.c + dz * s.q, dx * s.q - dz * s.c
    def isin(s, L):  # [(sag, ileri, y, yönSag, yönIleri, yönY)] -> uzaklık
        O = np.array([[*(lambda d: (d[0], a[2], d[1]))(s.D(a[0], a[1]))] for a in L], 'f4'); D = np.array([[a[3] * s.c + a[4] * s.q, a[5], a[3] * s.q - a[4] * s.c] for a in L], 'f4'); t = s.sc.run(O, D, dists=np.full(len(O), 1e4, 'f4'), query='DISTANCE'); return np.where(np.asarray(t) > 9e3, np.nan, t)
    def yuk(s, sag, ileri, ust=900.): t = s.isin([(sag, ileri, ust, 0, 0, -1)])[0]; return ust - float(t)  # görünen yüzeyin kotu
    def yapi(s, tur, sag, ileri, don=0., kot=None, **k):
        e = dict(tur=tur, sag=yuv(sag), ileri=yuv(ileri), don=yuv(don, 3)); e.update(kot=yuv(kot)) if kot is not None else e.update(zemin=1); e.update(k); s.K['yapilar'].append(e); r = ACIK.get(tur)
        if r: x, z = s.D(sag, ileri); s.K['acik'].append([yuv(x, 1), yuv(z, 1), r])
        return e
    def makine(s, tur, sag, ileri, don=0., kot=None, **k): e = dict(tur=tur, sag=yuv(sag), ileri=yuv(ileri), don=yuv(don, 3), **k); e.update(kot=yuv(kot)) if kot is not None else e.update(zemin=1); s.K['makineler'].append(e)
    def manga(s, sag, ileri, n, grup, don=0., kot=None, hat=None, **k): e = dict(sag=yuv(sag), ileri=yuv(ileri), don=yuv(don, 3), n=n, grup=grup, **k); e.update(kot=yuv(kot)) if kot is not None else e.update(zemin=1); e.update(hat=[yuv(q) for q in hat]) if hat else None; s.K['mangalar'].append(e)
    def esya(s, tur, sag, ileri, don=0., kot=None): e = dict(tur=tur, sag=yuv(sag), ileri=yuv(ileri), don=yuv(don, 3)); e.update(kot=yuv(kot)) if kot is not None else e.update(zemin=1); s.K['esyalar'].append(e)
    def isik(s, sag, ileri, y, r=9.): x, z = s.D(sag, ileri); s.K['isiklar'].append([yuv(x), yuv(y), yuv(z), r])
    def duvar(s, sag, ileri, y, don, hx, z1, boy=5., gom=.35, en=2.6):
        """açıktaki (sag, ileri) noktasından kayaya bakıp yapıyı kayaya oturtur: arkası (yerel +z1) kayanın içinde kalır. -> sag, ileri, don"""
        for _ in range(3):
            r = (math.cos(don), -math.sin(don)); o = (math.sin(don), math.cos(don)); L = [(sag + r[0] * a * hx, ileri + r[1] * a * hx, y + b * boy, -o[0], -o[1], 0) for b in (.1, .6) for a in (-1, -.33, .33, 1)]; t = s.isin(L).reshape(2, 4)
            if np.isnan(t).any(): return None
            m = np.median(t, 0); e = float(np.polyfit([-hx, -hx / 3, hx / 3, hx], m, 1)[0]); don += max(-.5, min(.5, math.atan(e))) * .8
        t0 = min(float(t.max()), float(t.min()) + en) + gom; return sag - o[0] * (t0 - z1), ileri - o[1] * (t0 - z1), don
    def kaya(s, tur, sag, ileri, y, don=0., **k):  # kayaya asılı yapı
        hx, z1, boy = dict(man_kaya1=(4.2, 3.4, 5.), man_kaya2=(3.7, 3.6, 7.), man_galeri=(6., 1.5, 3.), man_galeri_m=(6., 1.5, 7.))[tur]; q = s.duvar(sag, ileri, y, don, hx, z1, boy, en=1.6 if 'galeri' in tur else 2.8)
        if q is None: print('kaya bulunamadı', tur, sag, ileri, y); return None
        o = dict(sinif='yapi', grup='manastir', onem=.15, can=60, boy=6., r=5.) if 'kaya' in tur else dict(sessiz=1); return s.yapi(tur, q[0], q[1], q[2], y, **dict(o, **k))
ACIK = dict(man_nef=22., can_kulesi=8., man_hucre=16., man_hucre2=9., man_revak=8., man_teras=11., man_temel=9., kapi=20., kule_y3=9., kule_k1=8., kule_k2=8., kule_k3=9., sur_y=14., sur_k=8., cadir1=6., cadir2=5., gozcu=6., kar_seti=6., yigin=4., ahir=8., salon=17.)
# ------------------------------------------------------------------ MANASTIR
def manastir():
    G = Koyucu('manastir', 210); Y0 = G.p['y']; ev = dict(sinif='yapi', grup='manastir'); on = lambda sg, y: 130 - float(G.isin([(sg, 130., y, 0, -1, 0)])[0])  # uçurum yüzünün yeri
    # uçurumun ağzında kemerli istinat duvarları: kayanın devamı. Yüzleri, 16-20 m aşağıda kayaya gömülecek kadar geride
    def temel(sg, don=0., dy=.3, pay=0.):
        y = Y0 + dy; b = min(on(sg + a, y - h) - .085 * h - 1.6 for a in (-7, -3.5, 0, 3.5, 7) for h in (15.5, 18.)) + pay; return G.yapi('man_temel', sg, b, don, y, sessiz=1), b
    KY = {}
    for sg, don in ((-90., -.10), (-41., .10), (-25.5, .20), (-10., .16), (5.5, .10), (21., .06)): KY[sg] = temel(sg, don)[1]
    # hücre bloğu ve hücre kulesi: solda (batı), kendi temelleri üstünde
    def kokle(tur, sg, y0, ek=0.): der, eg, hz, L = dict(man_hucre=(18., .105, 6., (-11, -6, 0, 6, 11)), man_hucre2=(13., .085, 5., (-5, 0, 5)))[tur]; return min(on(sg + a, y0 - der) for a in L) - eg * der - hz - .4 + ek
    f1 = kokle('man_hucre', 53., Y0); G.yapi('man_hucre', 53., f1, .03, Y0 + .4, **dict(ev, kimlik='hucre1', can=360, onem=.7, boy=16., r=13., ad='Hücreler'))
    f2 = kokle('man_hucre2', 32.5, Y0); G.yapi('man_hucre2', 32.5, f2, -.04, Y0 + .3, **dict(ev, kimlik='hucre2', can=240, onem=.6, boy=17., r=8., ad='Hücre kulesi'))
    # aşağı sıra: uçurumun yüzündeki basamaklarda, çatıları rafın altında kalan hücreler (manastır yardan yukarı büyür)
    for tur, sg, y, don, ad in (('man_hucre', -15.5, 370.6, .13, 'hucre3'), ('man_hucre2', -37., 365.5, .02, 'hucre4'), ('man_hucre2', 11., 366., .10, 'hucre5')): G.yapi(tur, sg, kokle(tur, sg, y), don, y, **dict(ev, kimlik=ad, can=360 if tur == 'man_hucre' else 240, onem=.5, boy=16., r=13. if tur == 'man_hucre' else 8., ad='Hücreler'))
    # kilise: 5,5 m yüksek set üstünde kubbeli nef, apsisi doğuda güneşe bakar; batısında merdiven
    YN = Y0 + 5.4; [G.yapi('teras', a, 19.2, .05, YN - 6.6, sessiz=1) for a in (-9.6, -33.4)]; G.yapi('merdiven', 7.9, 14., -PI / 2 + .05, YN - 6.6, sessiz=1)
    nx, nf = -21.5, 21.; G.yapi('man_nef', nx, nf, .05, YN + .05, sinif='yapi', grup='nef', kimlik='nef', can=620, onem=1.2, boy=20., r=15., ad='Manastır kilisesi'); c, q = math.cos(.05), math.sin(.05); sx = -3.; x, z = G.D(nx + sx * c, nf - sx * q); G.K['sunak'] = dict(x=yuv(x), y=yuv(YN + .05 + 2.19), z=yuv(z))
    # çan kulesi: doğuda, uçurumun en ileri çıkıntısında; güneş dibine kadar vurur
    cx, cf = -60., 40.4; G.yapi('can_kulesi', cx, cf, .0, Y0 + .3, sinif='kule', grup='canKulesi', kimlik='can', can=520, onem=1.4, boy=34., r=5., ad='Çan kulesi'); x, z = G.D(cx, cf); G.K['can'] = dict(x=yuv(x), y=yuv(Y0 + .3 + 29.6), z=yuv(z))
    # teraslar: deliklerinde balista
    for i, (sg, don) in enumerate(((-45.5, .06), (-78., -.12))):
        b = min(on(sg + a, Y0 - 15.) for a in (-7, -3, 0, 3, 7)) - 8.2 - 1.75 - .3; ad = 'mt%d' % (i + 1); G.yapi('man_teras', sg, b, don, Y0 + .4, sinif='yapi', grup='manastirTeras', kimlik=ad, can=260, onem=.5, boy=3., r=9., ad='Teras'); bal(G, sg, b, don, Y0 + .4, 'manastirBalista', ad); okcu(G, sg, b, don, Y0 + .4, 'manastirOkcu', ad)
    # avlu: revaklar; güneyde dışarı bakan sütunlu sofa, içeride kare avlu
    ys = Y0 + .35; so = min(KY[5.5], KY[21.]) - 3.2; G.yapi('man_revak', 5.5, KY[5.5] - 2.9, .10, ys, **dict(ev, can=110, onem=.2, boy=5., r=6.)); G.yapi('man_revak', 17.6, KY[21.] - 2.9, .06, ys, **dict(ev, can=110, onem=.2, boy=5., r=6.))
    av = (16., -4.); [G.yapi('man_revak', av[0] + a, av[1] + b, d_, ys, **dict(ev, can=110, onem=.1, boy=5., r=6., sessiz=1)) for a, b, d_ in ((6., -11.6, 0.), (-6., -11.6, 0.), (14.3, -1.5, -PI / 2), (-14.3, -1.5, PI / 2), (6., 10.6, PI), (-6., 10.6, PI))]; G.yapi('kuyu', av[0], av[1] - 1, .3, Y0, sessiz=1)
    # yemekhane (büyük salon) ve batı kapısının kulesi, ahır, odunluk
    G.yapi('salon', 46., -14., PI, Y0, **dict(ev, kimlik='yemekhane', can=420, onem=.4, boy=20., r=13., ad='Yemekhane')); G.yapi('kule_k2', 70., 12.5, -.35, Y0, sinif='kule', grup='manastirKule', kimlik='mk1', can=280, onem=.7, boy=25., r=6., ad='Kapı kulesi'); G.yapi('kule_k1', -84., -6., .5, Y0, sinif='kule', grup='manastirKule', kimlik='mk2', can=250, onem=.6, boy=18., r=6., ad='Doğu kulesi')
    G.yapi('ahir', -46., -18., PI, Y0, **dict(ev, can=60, onem=.2, boy=7., r=7., sessiz=1)); [G.yapi(t, a, b, d_, None, sessiz=1) for t, a, b, d_ in (('yigin', -30., -10., .4), ('yigin', 66., 2., 1.2), ('yigin', -62., 8., 2.), ('mangal', 22., -24., 0), ('mangal', -50., 22., 0), ('mangal', 60., 8., 0), ('mangal', -20., 2., 0))]
    # arka duvara ve uçuruma asılı hücreler, onları bağlayan galeriler
    for tur, sg, y in (('man_kaya1', -30., 404.), ('man_galeri', -20.2, 404.), ('man_kaya2', -10.5, 404.), ('man_galeri_m', -1., 404.), ('man_kaya1', 9.2, 410.), ('man_galeri', 19.2, 410.), ('man_kaya2', 28.8, 410.), ('man_galeri_m', 38.4, 410.), ('man_kaya1', 48.4, 416.), ('man_galeri', 58.2, 416.), ('man_kaya2', 67.6, 416.), ('man_kaya2', 55., 429.), ('man_kaya1', 31., 427.5), ('man_kaya2', 3., 424.), ('man_kaya1', 17., 428.), ('man_kaya1', 71., 432.), ('man_kaya2', -48., 411.), ('man_kaya2', -23., 420.), ('man_kaya1', -8., 431.)): G.kaya(tur, sg, -20., y)
    for tur, sg, ile, y, don in (('man_kaya2', 88., 12., 402., -.9), ('man_kaya1', 98., 20., 409., -.7), ('man_kaya2', 107., 24., 417., -.6), ('man_kaya1', 100., 26., 422., -.5)): G.kaya(tur, sg - 10 * math.sin(-don) * 0, ile, y, don)
    for tur, sg, y in (('man_kaya2', -52., 366.), ('man_galeri', -61., 366.), ('man_kaya1', -70., 366.), ('man_kaya1', 24., 362.), ('man_galeri', 33., 362.), ('man_kaya2', 42., 362.), ('man_kaya1', -4., 340.), ('man_kaya1', 60., 356.)): G.kaya(tur, sg, 95., y)
    # kayaya oyulu merdiven: köken yolun ortası (karli_yol.json)
    o = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/karli_yol.json')); a, b = G.yerel(o['orta'][0], o['orta'][2]); G.yapi('man_merdiven', a, b, -G.p['yon'], o['orta'][1], sessiz=1); G.K['merdiven'] = [[yuv(q[0] + o['orta'][0], 1), yuv(q[1] + o['orta'][1], 1), yuv(q[2] + o['orta'][2], 1)] for q in o['yol'][::8]]
    # askerler
    G.manga(-34., 30., 6, 'manastirOkcu', kot=Y0 + .32, hat=[-40., KY[-41.] - 3.4, -28., KY[-25.5] - 3.4]); G.manga(-53., 28., 5, 'manastirOkcu', kot=Y0, hat=[-56., 27., -49., 26.]); G.manga(58., 6., 6, 'manastirAsker', kot=Y0); G.manga(-54., 14., 6, 'manastirAsker', kot=Y0); G.manga(16., -4., 5, 'manastirAsker', kot=Y0)
    for a, b in ((-53., 18.), (-52., 19.), (60., 13.), (61., 12.), (62., 13.5), (-30., 0.), (-31., 1.)): G.esya('fici', a, b)
    return G
def bal(G, sg, il, don, kot, grup, ust=None, yerel=(0., 3.6)): c, q = math.cos(don), math.sin(don); G.makine('balista', sg + yerel[0] * c + yerel[1] * q, il - yerel[0] * q + yerel[1] * c, don, kot + .05, grup=grup, **(dict(ust=ust) if ust else {}))
def okcu(G, sg, il, don, kot, grup, ust):  # terasın iki yanındaki duraklar
    c, q = math.cos(don), math.sin(don); N = lambda a: (sg + math.sin(a) * 6.6 * c + math.cos(a) * 6.6 * q, il - math.sin(a) * 6.6 * q + math.cos(a) * 6.6 * c)
    for a, b in ((-1.25, -.8), (.8, 1.25)): p0, p1 = N(a), N(b); G.manga((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, 2, grup, don + (a + b) / 2, kot + .05, [*p0, *p1], ust=ust)
def teras(ad, no):
    G = Koyucu(ad, 60); Y0 = G.p['y']
    if no == 1: y = Y0 + 8.5; b = 3.; G.yapi('man_teras', 0., b, 0., y, sinif='yapi', grup='manastirTeras', kimlik=ad, can=260, onem=.6, boy=3., r=9., ad='Teras'); bal(G, 0., b, 0., y, 'manastirBalista', ad); okcu(G, 0., b, 0., y, 'manastirOkcu', ad); q = G.duvar(0., 4., y, 0., 4.2, 3.4); tur = 'man_kaya1'  # önünde 9 m kaya sırtı var: döşeme onun üstünden bakar
    else: y = Y0 + 9.; b = 3.; G.yapi('kule_k2', 0., b, 0., Y0, sinif='kule', grup='manastirKule', kimlik=ad, can=280, onem=.8, boy=25., r=6., ad='Yol kulesi', gizle=['cati']); G.makine('balista', 0., b, 0., Y0 + 25.23, grup='manastirBalista', ust=ad); G.manga(0., b, 3, 'manastirOkcu', 0., Y0 + 25.23, ust=ad, kule=4.); q = G.duvar(-9., 2., y, 0., 3.7, 3.6); tur = 'man_kaya2'  # önündeki 20 m'lik sırtın üstünden kule bakar
    G.yapi('mangal', 6. if no == 1 else -7., -5., 0, Y0, sessiz=1); G.manga(-10. if no == 1 else 9., 0., 4, 'manastirAsker', kot=Y0)
    if q and q[1] > -34: G.yapi(tur, q[0], q[1], q[2], y - .2, sinif='yapi', grup='manastir', can=60, onem=.15, boy=6., r=5.)
    return G
# ------------------------------------------------------------------ GEÇİDİN SURU
def surlar():
    G = Koyucu('surlar', 240); Y0 = G.p['y']; X = lambda x: G.p['x'] - x if abs(G.p['yon'] - PI) < .01 else x - G.p['x']; xk = YR.yer['kapi']['x']; GS = dict(grup='sur', sinif='sur')
    T = [(xk - 44., 'kule_y3', {}), (xk + 84., 'kule_y3', dict(gizle=['cati'])), (xk + 162., 'kule_k3', {}), (xk + 240., 'kule_y3', dict(gizle=['cati'])), (xk + 316., 'kule_y3', {})]; G.yapi('kapi', X(xk), 0., 0., Y0, sinif='yapi', kimlik='gkule', grup='gecitKapi', can=900, onem=.6, boy=24., r=17., ad='Geçit kapısı'); G.yapi('kapi_kanat', X(xk), 0., 0., Y0, sinif='kapi', kimlik='gkapi', grup='gecitKapi', can=300, onem=1.2, boy=13., r=6., ad='Geçit kapısı')
    for i, (x, tur, k) in enumerate(T): G.yapi(tur, X(x), 0., 0., Y0, sinif='kule', kimlik='sk%d' % i, grup='surKule', can=320, onem=.7, boy=34.2, r=7., ad='Sur kulesi', **k)
    yy = 14.43; n = 0; ara = [(T[0][0] + 4.6, xk - 15.2), (xk + 15.2, T[1][0] - 4.6), (T[1][0] + 4.6, T[2][0] - 4.8), (T[2][0] + 4.8, T[3][0] - 4.6), (T[3][0] + 4.6, T[4][0] - 4.6)]
    for a, b in ara:
        m = max(1, int(round((b - a) / 23.5))); L = (b - a) / m
        for j in range(m): n += 1; x = a + (j + .5) * L; ko = -.4 + .5 * math.sin(n * 2.1); G.yapi('sur_y', X(x), ko, 0., Y0, kimlik='gs%d' % n, can=400, onem=.35, boy=14.4, r=11., sx=yuv((L + .5) / 24., 3), ad='Geçit suru', **dict(GS, **(dict(gizle=['hurdic']) if n % 3 == 0 else {}))); (G.manga(X(x), .4, 4, 'surOkcu', 0., Y0 + yy, [X(x - 7.), ko + .35, X(x + 7.), ko + .35], ust='gs%d' % n) if n % 2 else None)
    for x, s in ((T[0][0] - 11.5, 1.), (T[4][0] + 11.5, 1.)): G.yapi('sur_k', X(x), 0., 0., Y0, sessiz=1, sx=s, can=300)
    for i in (1, 3): G.makine('balista', X(T[i][0]), 0., 0., Y0 + 34.23, grup='surBalista', ust='sk%d' % i)
    for i in (0, 4): G.manga(X(T[i][0]), 0., 4, 'surOkcu', 0., Y0 + 34.23, ust='sk%d' % i, kule=4.8) if False else None
    # içeride: koğuş, ahır, çadırlar, ateşler; dışarıda kapının önünde kar setleri
    for tur, x, il, don, k in (('ahir', xk + 58, -13.5, PI, dict(can=60, sinif='ev', grup='surIci', onem=.2, boy=7., r=7.)), ('ev3', xk + 30, -12.5, .05, dict(can=80, sinif='ev', grup='surIci', onem=.2, boy=10., r=7.)), ('cadir2', xk + 94, -11., .3, {}), ('cadir2', xk + 102, -13., -.2, {}), ('cadir2', xk + 111, -11., .1, {}), ('cadir1', xk + 124, -13., 0., {})): G.yapi(tur, X(x), il, don, None, **dict(dict(sinif='cadir', can=30, grup='surIci', onem=.15, boy=3., r=3.), **k))
    for x, il in ((xk + 12, -18.), (xk + 100, -16.), (xk - 9, 11.), (xk + 9, 11.)): G.yapi('mangal', X(x), il, 0, None, sessiz=1); q = G.D(X(x), il)
    for x, il, don in ((xk - 21, 19., -.15), (xk + 21, 19., .15), (xk + 36, 16., .05)): G.yapi('kar_seti', X(x), il, don, None, sinif='yapi', grup='surIci', can=55, onem=.1, boy=3.4, r=6.)
    [G.yapi('yigin', X(x), il, d_, None, sessiz=1) for x, il, d_ in ((xk + 44, -14., .5), (xk + 84, -14., 2.), (xk + 160, -15., .2))]; G.manga(X(xk), 14., 8, 'surAsker', hat=[X(xk - 8), 15., X(xk + 8), 15.]); G.manga(X(xk + 6), -14., 6, 'surAsker'); return G
# ------------------------------------------------------------------ KÖPRÜ
def kopru():
    G = Koyucu('kopru', 130); Y0 = G.p['y']; L = G.p.get('uzun', 150); n = int(round(L / 30.))
    for i in range(n): G.yapi('tas_kopru', (i - (n - 1) / 2) * 30., 0., 0., Y0, sinif='yapi', grup='kopru', kimlik='kemer%d' % (i + 1), can=300, onem=.5, boy=2., r=13., ad='Köprü')
    for i in range(n + 1): G.yapi('tas_ayak', (i - n / 2) * 30., 0., 0., Y0, sinif='yapi', grup='kopruAyak', kimlik='ayak%d' % i, can=700, onem=.25, boy=-16., r=6., ad='Köprü ayağı', dusur=['kemer%d' % k for k in (i, i + 1) if 1 <= k <= n], **(dict(sessiz=1) if i in (0, n) else {}))
    return G
def bas(ad, no):  # köprü başı: yolun iki yanında birer kule, üstlerinde balista; kar setleri, ateşler
    G = Koyucu(ad, 70); Y0 = G.p['y']; il = 13.
    for q in (-1, 1): k = 'kk%d' % (no * 2 + (q + 3) // 2); G.yapi('kule_k1', q * 11., il - 6., 0., Y0, sinif='kule', kimlik=k, grup='kopruKule', can=250, onem=.9, boy=18., r=6., ad='Köprü kulesi', gizle=['cati']); G.makine('balista', q * 11., il - 6., 0., Y0 + 18.03, grup='kopruBalista', ust=k); G.manga(q * 11., il - 6., 3, 'kopruOkcu', 0., Y0 + 18.03, ust=k, kule=3.3)
    [G.yapi('kar_seti', a, b, d_, None, sinif='yapi', grup='kopruBasi', can=55, onem=.1, boy=3.4, r=6.) for a, b, d_ in ((-12., il + 3., -.1), (12.5, il + 2.5, .12))]; [G.yapi(t, a, b, d_, None, **k) for t, a, b, d_, k in (('cadir2', -10., -8., .2, dict(sinif='cadir', grup='kopruBasi', can=30, onem=.1, boy=3., r=3.)), ('cadir2', 10., -9., -.3, dict(sinif='cadir', grup='kopruBasi', can=30, onem=.1, boy=3., r=3.)), ('mangal', -4.8, 0., 0, dict(sessiz=1)), ('mangal', 4.8, 0., 0, dict(sessiz=1)), ('yigin', 14., -2., .6, dict(sessiz=1)))]; G.manga(0., -3., 6, 'kopruAsker'); [G.esya('fici', a, b) for a, b in ((-6., -7.), (-7., -6.4), (6.6, -7.2))]; return G
# ------------------------------------------------------------------ ORDUGÂHLAR
def kamp(ad, no):
    G = Koyucu(ad, 80); w, h = G.p.get('en', 80) / 2 - 5, G.p.get('boy', 58) / 2 - 4; ks = lambda a, b, d_: G.yapi('kar_seti', a, b, d_, None, sinif='yapi', grup=ad, can=55, onem=.08, boy=3.4, r=6.); n = int((2 * w - 14) // 12 // 2)
    for q in (-1, 1): [ks(q * (7. + 6. + 12. * i), h + .5 * math.sin(i * 2 + q), q * .03) for i in range(n)]; [ks(q * w, h - 9. - 12. * i, q * PI / 2 + .05 * math.sin(i * 3)) for i in range(int((2 * h - 14) // 12))]
    cd = dict(sinif='cadir', grup=ad, onem=.25); G.yapi('cadir1', 0., -h * .45, 0., None, **dict(cd, can=40, boy=5.2, r=4., ad='Komutan çadırı')); (G.yapi('cadir1', w * .55, -h * .5, .3, None, **dict(cd, can=40, boy=5.2, r=4.)) if no == 2 else None); say = 0
    for a, b, d_ in ((-.62, .30, PI / 2), (-.62, -.05, PI / 2 + .1), (-.62, -.42, PI / 2 - .1), (-.34, -.72, .1), (.30, -.76, -.1), (.62, .30, -PI / 2), (.62, -.06, -PI / 2 + .1), (-.30, .32, PI / 2 + .15), (.32, .30, -PI / 2 - .1)) + (((.86, .10, -PI / 2), (-.86, .12, PI / 2)) if no == 2 else ()): G.yapi('cadir2', a * w, b * h, d_ + R.uniform(-.1, .1), None, **dict(cd, can=30, boy=2.6, r=2.6, say='cadir'))
    [G.yapi('mangal', a, b, 0, None, sessiz=1) for a, b in ((-3.6, h - 2.), (3.6, h - 2.), (0., 2.))]; [G.yapi(t, a * w, b * h, d_, None, sessiz=1) for t, a, b, d_ in (('yigin', -.25, .02, .5), ('yigin', .26, .0, 2.), ('odun', -.8, .55, .1), ('sandik', .82, .62, 1.6), ('bayrak', .10, -.18, 0))]; k = ad + '_kule'; G.yapi('gozcu', -w * .82, -h * .62, 0., None, sinif='kule', kimlik=k, grup=ad, can=140, onem=.8, boy=26., r=4.2, ad='Gözcü kulesi'); x, z = G.D(-w * .82, -h * .62); y = float(YR.yuk(x, z)); G.manga(-w * .82, -h * .62, 3, 'kampOkcu', 0., y + 25.99, ust=k, kule=3.8)
    if no == 2: G.makine('balista', -w * .82, -h * .62, 0., y + 25.99, grup='kampBalista', ust=k)
    for a in ((-.34, .34) if no == 2 else (.36,)): G.makine('mancinik', a * w, h * .62, 0., None, grup=ad + ('Mancinik' if no == 2 else 'Mancinik'))
    G.manga(0., h * .72, 7, 'kampAsker', hat=[-9., h * .72, 9., h * .72]); G.manga(w * .15, -h * .15, 6, 'kampAsker'); (G.manga(-w * .4, h * .55, 5, 'kampAsker') if no == 2 else None); [G.esya('fici', a * w, b * h) for a, b in ((-.40, .60), (-.42, .66), (-.38, .68), (.42, .58), (.44, .64), (.05, .1), (.09, .14))]; G.esya('araba', -.12 * w, -.02 * h, .7); G.esya('araba', .5 * w, -.2 * h, -.5); return G
def uzak(K):
    """uzaktan görünen pencere ışıkları, fenerler ve baca dumanları: harita_karli.json'un 'uzak' alanı (13-arazi.js uzakKur; biçim harita_gol.json ile aynı). Çıktı karli_uzak.json: arazi yazarı haritaya koyar"""
    N = dict(man_nef=[(x, 7.2, -6.4, .95, 1.1, 0) for x in (16.9, 12.8, 8.65, 4.5)] + [(-3., 7.2, -9.4, 1.3, 1.6, 0), (-3., 22.9, -4.9, .9, 1.1, 0)], can_kulesi=[(0, 21.4, -4.2, .9, 1.0, 0), (0, 13.8, -4.2, .7, .8, 0), (-4.2, 21.4, 0, .9, 1.0, 0)], man_hucre=[(x, y, -6.3, .8, .9, 0) for x, y in ((-9.8, 1.6), (-3.2, 1.6), (6.4, 1.6), (-6.4, 4.9), (3.2, 4.9), (9.8, 4.9), (-9.8, 8.2), (0., 11.4))], man_hucre2=[(-3.4, 1.8, -5.2, .7, .8, 0), (0, 7.9, -5.2, .7, .8, 0), (3.6, 13.9, -6.2, .8, .9, 0)], man_kaya1=[(-2.8, 1.6, -2.7, .7, .8, 0)], man_kaya2=[(-2.4, 4.6, -3.2, .7, .8, 0)], kapi=[(-2., 16.2, -6.2, .8, .9, 0), (5.6, 16.2, -6.2, .8, .9, 0)], kule_y3=[(0, 21., -6.2, .75, .8, 0)], kule_k3=[(0, 21., -5.8, .75, .8, 0)], mangal=[(0, 1.6, 0, .9, 1.0, 1)])
    I, B = [], []; BC = dict(man_hucre=(1.5, 20.4, 2.8, 55, 3.0, .38), man_hucre2=(2.8, 21.2, 2.6, 45, 2.8, .36), salon=(-9.5, 25., 2.2, 65, 3.6, .42))
    for a, s in K.items():
        p = YR.yer[a]; c, q_ = math.cos(p['yon']), math.sin(p['yon'])
        for q in s['yapilar']:
            X, Z = p['x'] + q['sag'] * c + q['ileri'] * q_, p['z'] + q['sag'] * q_ - q['ileri'] * c; Y = q['kot'] if 'kot' in q else float(YR.yuk(X, Z)); y = p['yon'] + q['don']; C, S = math.cos(y), math.sin(y); w = lambda l: [yuv(X + l[0] * C - l[2] * S, 1), yuv(Y + l[1], 1), yuv(Z + l[0] * S + l[2] * C, 1)]
            if a.startswith('kamp') and q['tur'] != 'mangal': continue
            I += [[*w(l), *l[3:], q.get('kimlik', '')] for l in N.get(q['tur'], [])]; B += [[*w(BC[q['tur']]), *BC[q['tur']][3:]]] if q['tur'] in BC else []
        for i, m in enumerate(s.get('merdiven', [])): I += [[m[0], yuv(m[1] + 1.8, 1), m[2], .55, .75, 1, '']] if i % 3 == 1 else []
    json.dump(dict(isik=I, baca=B), open(os.path.dirname(os.path.abspath(__file__)) + '/karli_uzak.json', 'w'), separators=(',', ':')); print('uzak:', len(I), 'ışık,', len(B), 'baca')
def yaz(K):
    for a in K: K[a] = {k: v for k, v in K[a].K.items() if v or k in ('yapilar', 'makineler', 'mangalar')}
    json.dump(K, open(KOK + '/veri/kale_karli.json', 'w'), ensure_ascii=False, separators=(',', ':')); n = sum(len(s['yapilar']) for s in K.values()); print('kale_karli.json:', n, 'yapı,', sum(len(s['makineler']) for s in K.values()), 'makine,', sum(m['n'] for s in K.values() for m in s['mangalar']), 'asker,', os.path.getsize(KOK + '/veri/kale_karli.json') // 1024, 'KB')
if __name__ == '__main__': K = dict(manastir=manastir(), teras1=teras('teras1', 1), teras2=teras('teras2', 2), surlar=surlar(), kopru=kopru(), kopru_bati=bas('kopru_bati', 0), kopru_dogu=bas('kopru_dogu', 1), kamp1=kamp('kamp1', 1), kamp2=kamp('kamp2', 2)); yaz(K); uzak(K)
