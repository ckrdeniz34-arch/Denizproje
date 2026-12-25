"""Kitin yapıları. Her işlev f(d) -> Yapi: d 0 yakın (kırılabilir), 1 orta, 2 uzak ve gölge. TUR tablosu en altta."""
from kit import *
KARA = mal('ic', renk=.10); CAM = mal('kesme', serit=(3.5, 1.3)); KOSE = mal('kesme', serit=(0., .6)); KAPAK = mal('kesme', serit=(.6, .6)); KEMER = mal('kesme', serit=(1.2, .7)); SILME = mal('kesme', serit=(1.9, .4)); DOSEME = mal('kesme', serit=(2.3, 1.2)); TAHTA = mal('tahta', serit=(0., 2.4)); KIRIS = lambda i=0, **k: mal('tahta', serit=(2.4 + .4 * (i % 6), .4), **k); DEMIR = mal('demir', serit=(.6, .6)); KUSAK = mal('demir', serit=(0., .6)); IP = mal('demir', serit=(2.4, .06), uo=0)
UST = '#'; TAU = 2 * math.pi
def tk(uo=0., vo=0., us=1., kat='blok', **k): return mal(kat, uo=uo, vo=vo, us=us, **k)
def tam_tur(L, kat='blok'): return max(1, round(L / KARO[kat])) * KARO[kat] / L  # halkada doku ek yeri olmasın
def bol(d, a, b, c): return (a, b, c)[d]
def konsollar(s, k, us, v, boy=1., cik=.8, en=.38, m=KOSE, **kw):  # mazgal altı taş dirsekler
    q = [(0, 0), (.10, .02), (.34, .22), (.40, .46), (.72, .58), (.98, .80), (1., 1.)]; P = [(x * cik, y * boy) for x, y in q] + [(0, boy)]
    for u in us:
        F = k.cer(u, v); o, R = F; G = (o + R[:, 0] * en / 2, np.stack([R[:, 2], R[:, 1], -R[:, 0]], 1)); s.kati([y for y in s.prizma(G, P, 0, en, dict(m, renk=s.r.uniform(.8, 1.12)), kapak=(True, True), yum=True) if abs(y[1][0] @ R[:, 1]) < .999 or y[0][:, :].min() < 1e9][:len(P) - 2 + 2 * (len(P) - 2)], **kw)
def mazgal(s, yol, y0, T=.7, en=1.5, bos=.8, h0=1.1, h1=2.15, m='blok', kume='duvar', bag=None, grup=0, kapak=True, disa=0., kirik=.10, blok=.8, uo=0.):
    """dişli korkuluk: yol boyunca; döner: kabuk"""
    d = s.d; V = np.array([0, h0, h1]) if d else np.array([0, h0 / 2, h0, h1]); D = []; L = yol.U[-1]; dis_ = []
    seg = [(yol.U[i], yol.U[i + 1]) for i in range(len(yol.L)) if yol.L[i] > 2.2] if len(yol.L) < 13 and yol.L.max() > 5 else [(0., L)]
    for a, b in seg:
        n = max(1, int(round((b - a) / (en + bos)))); w = (b - a) / n
        for i in range(n + (0 if (len(seg) == 1 and yol.kapali) else 0)):
            c = a + (i + .5) * w; D.append((c - bos / 2, c + bos / 2, h0, h1))
    if d == 0:
        for i, (a, b, c, e) in enumerate(D):
            if s.r.random() < kirik: D[i] = (a - s.r.uniform(.2, .5), b + s.r.uniform(0, .3), c, e)
    k = s.kabuk(yol.yuz(V, disa, y0), yol.yuz(V, disa - T, y0), yol.U, V, dis=tk(uo, .1, tam_tur(L) if yol.kapali else 1., kat=m), ic=tk(uo + 3, .1, 1., kat=m), ust=KAPAK, delik=D, kapali=yol.kapali, pah=yol.pah, ic_gor=d < 2, kume=kume, bag=bag, grup=grup, blok=blok)
    if d == 0 and kapak:  # harpuşta taşları
        kes = sorted((a % L if yol.kapali else a, b % L if yol.kapali else b) for a, b, _, _ in D); dolu = []
        if yol.kapali:
            for i in range(len(kes)): dolu.append((kes[i][1], kes[(i + 1) % len(kes)][0] + (L if i == len(kes) - 1 else 0)))
        else: dolu = aralik_cikar(0, L, kes)
        for a, b in dolu:
            if b - a < .3 or s.r.random() < kirik * .7: continue
            kn = [a] + [u for u in list(yol.U) + list(yol.U + L) if a + .15 < u < b - .15] + [b]
            for p, q in zip(kn[:-1], kn[1:]):
                F = k.cer((p + q) / 2 % L if yol.kapali else (p + q) / 2, h1 - .01, T / 2); w = (q - p) / 2 + (.07 if len(kn) == 2 else .0); s.kati(s.kutu(F, (0, .10 + s.r.uniform(-.02, .03), 0), (w, .11, T / 2 + .09), dict(KAPAK, renk=s.r.uniform(.85, 1.1)), pah=.05, yuz='xXYyzZ', uzun=0), kume=kume, bag=bag, grup=grup)
    return k
def pencere(s, k, u, v0, en, boy, e=.7, w=.35, tas=True, cita=True, kume=None, bag=None):
    """ışıklı pencerenin süsü (oyuğu kabuğun nis listesindedir): söve, eşik, lento, dikme"""
    if s.d == 2: return
    F = k.cer(u, v0); z = .07; kk = dict(kume=kume or k.kume, bag=bag, grup=0); r = lambda: dict(KOSE, renk=s.r.uniform(.88, 1.12))
    if s.d == 1: s.kati(s.kutu(F, (0, boy + .16, 0), (en / 2 + .28, .18, z), r(), yuz='yYZ', uzun=0) + s.kutu(F, (0, -.12, .02), (en / 2 + .28, .12, z + .06), r(), yuz='YZ', uzun=0), **kk); return
    s.kati(s.kutu(F, (0, boy + .18, 0), (en / 2 + .34, .20, z), r(), pah=.03, yuz='xXyYZ', uzun=0), **kk); s.kati(s.kutu(F, (0, -.13, .02), (en / 2 + .32, .13, z + .08), r(), pah=.03, yuz='xXyYZ', uzun=0), **kk)
    for q in (-1, 1): s.kati(s.kutu(F, (q * (en / 2 + .13), boy / 2, 0), (.13, boy / 2, z * .8), r(), yuz='xXZ', uzun=1), **kk)
    if cita and en > .7: s.kati(s.kutu(F, (0, boy / 2, -.18), (.06, boy / 2, .10), r(), yuz='xXZ', uzun=1), **kk)
def cam(u, v0, en, boy, e=.7, w=.35): return (u - en / 2, u + en / 2, v0, v0 + boy, w, CAM, e)
def sancak(s, F, en=1.6, boy=5., renk=0, arma=True, kat=6, kume='duvar', bag=None, direk=True):
    """duvara asılı sancak: F üst orta, dışa bakan çerçeve. Bez denizyeşili; siyah taç. Köşe ağırlığı (e) aşağı doğru artar: gölgelendirici sallar"""
    kat = bol(s.d, kat, 2, 1); nx = bol(s.d, 3, 1, 1); Y = []; o, R = F; m = mal('demir', renk=1.); kr = KARO['demir']; u0, u1 = (.02, 1.18) if arma else (1.22, 2.38)
    for q in (1, -1):
        for j in range(kat):
            for i in range(nx):
                P, U, N, E = [], [], [], []
                for a, b in (((0, 0), (1, 0), (1, 1), (0, 1)) if q > 0 else ((1, 0), (0, 0), (0, 1), (1, 1))):
                    x = (i + a) / nx; y = (j + b) / kat; uc = 0.
                    if y == 0 and nx == 3: uc = .45 * abs(x - .5) * 2 - .25  # kırlangıç kuyruğu
                    P.append(o + R @ a3((x - .5) * en, -(1 - y) * boy + uc, .16 + .01 * q)); U.append(((u0 + x * (u1 - u0)) / kr, (2.42 + y * 2.36) / kr)); N.append(R @ a3(0, 0, q)); E.append(1 - y)
                Y.append((np.array(P), np.array(N), np.array(U), dict(m, _k=KNO['demir']), np.array(E)))
    s.kati(Y, kume=kume, bag=bag, grup='sancak')
    if direk and s.d < 2: s.kati(s.boru([o + R @ a3(-en / 2 - .2, .06, .14), o + R @ a3(en / 2 + .2, .06, .14)], .05, DEMIR, bol(s.d, 6, 4, 3)), kume=kume, bag=bag, grup='sancak')
def flama(s, p, boy=2.6, en=1., bag=None, f=.7):  # direk ucunda üçgen flama
    n = bol(s.d, 5, 2, 1); Y = []; e1 = yon(f); m = mal('demir', renk=1.); kr = KARO['demir']
    for q in (1, -1):
        for i in range(n):
            P, U, N, E = [], [], [], []
            for a, b in (((0, 0), (1, 0), (1, 1), (0, 1)) if q > 0 else ((1, 0), (0, 0), (0, 1), (1, 1))): x = (i + a) / n; h = en * (1 - x) / 2; P.append(a3(*p) + e1 * boy * x + a3(0, (h if b else -h) - en * .5, 0)); U.append(((1.3 + x * 1.) / kr, (3.3 + b * .5) / kr)); N.append(np.cross(e1, [0, 1, 0]) * q); E.append(x)
            Y.append((np.array(P), np.array(N), np.array(U), dict(m, _k=KNO['demir']), np.array(E)))
    s.kati(Y, bag=bag, grup='sancak', kume='cati')
def tepelik(s, p, h=2.2, r=.05, bag=None, grup='cati', bayrak=True, f=.7):  # çatı tepesi: top, direk, flama
    F = dik(p); s.kati(s.cevir(F, [(.0, -.3), (.24, -.1), (.12, .12), (.20, .32), (.17, .46), (r, .6), (r * .5, h)] if s.d == 0 else [(.12, 0), (r, h)], bol(s.d, 7, 4, 3), DEMIR), bag=bag, grup=grup, kume='cati')
    if bayrak: flama(s, (p[0], p[1] + h * .95, p[2]), bag=bag, f=f)
def kulah(s, r, y0, h, n, kume='cati', grup='cati', sacak=.45, kal=.28, mm='arduvaz', bag=None, merkez=(0, 0), parca_v=None):
    """koni çatı: saçağa doğru hafif açılan, satır satır arduvaz"""
    d = s.d; L = math.hypot(r + sacak, h); nv = bol(d, max(4, int(L / 1.15)), 3, 1); t = np.linspace(0, 1, nv + 1); R = (r + sacak) * ((1 - t) + .045 * np.sin(np.pi * t) * -1.6); R = np.where(t < .12, R + (.12 - t) / .12 * .28, R); R[-1] = .10; H = y0 - .35 + (h + .35) * (t ** .97); p = np.array(halka(1., n)); p = np.concatenate([p, p[:1]]); V = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R), np.diff(H)))]); U = np.arange(n + 1) * TAU / n * (r + sacak)
    O = np.stack([np.stack([p[:, 0] * R[j] + merkez[0], np.full(n + 1, H[j]), p[:, 1] * R[j] + merkez[1]], 1) for j in range(nv + 1)], 1); g = math.atan2(h, r); I = np.stack([np.stack([p[:, 0] * max(R[j] - kal / math.sin(g) * .6, .02) + merkez[0], np.full(n + 1, H[j] - kal * .5), p[:, 1] * max(R[j] - kal / math.sin(g) * .6, .02) + merkez[1]], 1) for j in range(nv + 1)], 1); kr = KARO[mm]; cev = TAU * (r + sacak); us = [max(1, round(TAU * (R[j] + R[j + 1]) / 2 / kr * 2) / 2) * kr / cev for j in range(nv)]
    if d == 2: us = [us[0]]
    return s.kabuk(O, I, U, V, dis=mal(mm), ic=mal('tahta', serit=(0, 1.2), renk=.6), kesik=mal('tahta', serit=(0, .24), renk=.8), kume=kume, grup=grup, kapali=True, blok=1.1, satir_us=us, bag=bag, alt_gor=d < 2, ust_gor=False, yumusak=50)
def yuvarlak(ad, r, h, n, d, cati=True, kapi_y=0., cikma=.85, isikli=(.55, .82), kat_h=6., yarik=5, cati_h=2.5):
    """yuvarlak kule: şevli taban, taş gövde, silmeler, dirsekli mazgal, içerlek külah"""
    s = Yapi(ad, d); n = bol(d, n, max(8, int(n * .62) // 2 * 2), 8); y = Yol(halka(r, n)); L = y.U[-1]; us = tam_tur(L); sev = lambda v: 1.25 * max(0, 1 - v / 4.2) ** 1.6 - .010 * v; pen, nis = [], []; uo = float(s.r.uniform(0, 9)); hg = h - .6
    for q, t in enumerate(isikli):  # ışıklı pencereler, katlar
        for a in range(3 if q else 2): u = ((a + .15 + .33 * q) / (3 if q else 2)) % 1 * L; v = round(h * t / .6) * .6; pen.append((u, v, .72, 1.8, s.r.uniform(.45, 1.)))
    for a in range(yarik): u = ((a * .618 + .07) % 1) * L; v = round((h * (.18 + .13 * a)) / .6) * .6; nis.append((u - .13, u + .13, v, v + 1.8, .9, KARA, 0)) if d < 2 and v < h - 4 and all(abs(u - p[0]) > 1.4 or abs(v - p[1]) > 2.5 for p in pen) else None
    nis += [cam(*p) for p in pen] if d < 2 else []; kr = [x for q in nis for x in q[2:4]]; V = satir(hg, bol(d, 1.2, 5.5, 99), kr, -3. if d < 2 else -1.) ; V = np.unique(np.concatenate([V, bol(d, [1.2, 2.4, 4.2], [1.6, 4.2], [4.2])])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25]); f = lambda v: sev(max(v, 0)); k = s.kabuk(y.yuz(V, f), y.yuz(V, lambda v: -1.7), y.U, V, dis=tk(uo, 0, us), ic=tk(uo + 4, 0, us, renk=.8), nis=nis, kapali=True, yuzluk=7); s.govde = k
    for p in pen: pencere(s, k, *p[:4]) if d < 2 else s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.06) for a, b in ((-.45, 0), (.45, 0), (.45, 1.9), (-.45, 1.9))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]))
    if d < 2:
        for v in [round(h * t / .6) * .6 for t in (.36, .68)]: s.kati(s.cevir(dik((0, v, 0)), [(r + f(v) + .01, -.02), (r + f(v) + .17, .08), (r + f(v) + .17, .26), (r + f(v) + .01, .40)] if d == 0 else [(r + f(v), -.05), (r + f(v) + .16, .12), (r + f(v), .42)], n, SILME, yum=False, don_=-math.pi / n))
    ro = r + cikma; yo = Yol(halka(ro, n)); nk = int(round(TAU * r / 1.12)); V2 = V[-1]
    if d == 0: konsollar(s, k, [(i + .5) * L / nk for i in range(nk)], hg - 1.25, 1.25, cikma + .06, .40)
    else: s.kati(s.cevir(dik(), [(r + f(hg) - .02, hg - 1.3), (ro, hg)], n, dict(KOSE, renk=.7), yum=False, don_=-math.pi / n), sinif='ana')
    s.kati(s.cevir(dik(), [(ro + .1, hg - .02), (ro + .1, h)], n, SILME, yum=True, don_=-math.pi / n), sinif='ana'); dk = s.kabuk(yo.yuz([0, .001], 0, h), yo.yuz([0, .001], -ro + .3, h), yo.U, [0, .001]) if False else None
    s.kati(s.cevir(dik(), [(ro, h + .02), (.05, h + .02)] if d else [(ro, h + .02), (r * .55, h + .02), (.05, h + .02)], n, DOSEME, yum=True, don_=-math.pi / n), sinif='ana', kume='doseme'); mk = mazgal(s, yo, h, T=.62, en=1.35, bos=.78, h0=1.05, h1=2.1, uo=uo)
    if cati:
        rd = r - .55; hd = 2.5; yd = Yol(halka(rd, n)); s.kabuk(yd.yuz([0, 1.25, hd] if d == 0 else [0, hd], 0, h), yd.yuz([0, 1.25, hd] if d == 0 else [0, hd], -.5, h), yd.U, [0, 1.25, hd] if d == 0 else [0, hd], dis=tk(uo + 2, 0, tam_tur(yd.U[-1])), kapali=True, grup='cati', kume='cati'); ch = r * cati_h; kulah(s, rd, h + hd, ch, n); tepelik(s, (0, h + hd + ch - .1, 0), bag=None if d else None, f=.7 + s.r.random())
    s.carp = [dict(t='s', x=0, z=0, r=round(r + .35, 2), y0=-3, y1=round(h - 1.3, 2)), dict(t='s', x=0, z=0, r=round(ro + .15, 2), y0=round(h - 1.3, 2), y1=round(h + (1.05), 2))] + ([dict(t='s', x=0, z=0, r=round(r - .2, 2), y0=h, y1=h + 2.5, g=1), dict(t='k', x=0, z=0, r=round(r + .1, 2), y0=h + 2.2, y1=round(h + 2.5 + r * cati_h, 2), g=1)] if cati else [])
    rr = r + cikma - .62 - (.5 if cati else 1.); s.durak = [[round(math.sin(a) * rr, 2), round(h + .03, 2), round(-math.cos(a) * rr, 2), round(a, 3)] for a in np.arange(6) * TAU / 6 + .3]; s.balista = [[0, round(h + .03, 2), 0, 0]]; s.ates = [[0, round(h + 1.5, 2), 0, round(r * .8, 2)]] + [[round(math.sin(p[0] / L * -TAU) * r, 2), round(p[1] + 1, 2), round(-math.cos(p[0] / L * -TAU) * r, 2), 1.1] for p in pen[:3]]; s.boy_ref = h; s.parca = dict(duvar=26, cati=11, doseme=2); s.kutuk = kutuk_yuvarlak(s, h * .20, r); return s
def kutuk_yuvarlak(s, h, r):  # yıkılınca ayakta kalan diş diş kütük
    a = s.r.uniform(0, 6.28, 3); g = lambda f: h * (1 + .55 * math.sin(f + a[0]) + .28 * math.sin(2 * f + a[1]) + .16 * math.sin(5 * f + a[2])); return lambda x, y, z: y < g(math.atan2(x, -z))
TUR = dict(
    kule_y1=lambda d: yuvarlak('kule_y1', 4.0, 18., 16, d),
    kule_y2=lambda d: yuvarlak('kule_y2', 5.0, 25.2, 18, d, yarik=7),
    kule_y3=lambda d: yuvarlak('kule_y3', 6.0, 34.2, 20, d, isikli=(.4, .62, .86), yarik=9, cati_h=2.7),
)
# ==================================================================== yıkılma senaryoları
def tek(c): return ('t',) + tuple(np.round(c, 3))
def sen_cok(h1, h2=None, hiz=5., kir=4., dik=5., cati=True, yuk=1.2):
    """olduğu yere çöker: h1'in altındaki halka dışa patlar, üstü bütün halinde iner ve alttan ufalanır"""
    def hz(c, o):
        if o in ('ust', 'cati'): return (0, 0, 0), (.015, 0, .02)
        n = bir(a3(c[0], 0, c[2])); return n * hiz + a3(0, yuk, 0), (n[2] * .8, 0, -n[0] * .8)
    return dict(sabit=lambda c, ad: False, obek=lambda c, ad: ('cati' if ad[0] == 'cati' and not cati else 'ust') if c[1] > h1 else tek(c), hiz=hz, kir=kir, dik=dict(ust=dik, cati=dik))
def sen_devril(h1, yon_=(1, 0), hiz=5., kir=4.2, kop=None, w=.10):
    """bir yana devrilir: o yandaki alt parçalar fırlar, üstü ağaç gibi yatar, havada ortadan kopar"""
    d = a3(yon_[0], 0, yon_[1]); wx = np.cross([0, 1, 0], d)
    def hz(c, o):
        if o in ('ust', 'cati'): return (0, 0, 0), wx * w
        return d * hiz + a3(0, 1.4, 0) + (a3(*c) - d * (a3(*c) @ d)) * a3(.5, 0, .5), wx * 1.2
    return dict(sabit=lambda c, ad: c[1] < h1 and a3(*c) @ d < -.5, obek=lambda c, ad: 'ust' if c[1] > h1 or a3(*c) @ d < -.5 else tek(c), hiz=hz, kir=kir, ayir=[(lambda g, t: g['ad'] == 'ust' and len(g['p']) > 5 and g['Q'][3] < math.cos(.17), lambda c: c[1] > kop)] if kop else [])
SEN = dict(kule_y1=lambda y: [sen_cok(8.), sen_devril(8., kop=13.)], kule_y2=lambda y: [sen_cok(9.5), sen_devril(10., kop=17.)], kule_y3=lambda y: [sen_cok(12.), sen_devril(13., kop=24.)])
def uret(ad, kirik=True):
    f = TUR[ad]; Y = [f(d).bitir() for d in (0, 1, 2)]; iz = None
    if kirik and ad in SEN: import yikim; iz = [yikim.benzet(Y[0], q, tohum=3 + i) for i, q in enumerate(SEN[ad](Y[0]))]
    return yaz(ad, Y, iz)
if __name__ == '__main__':
    for a in (sys.argv[1:] or TUR): uret(a)
