"""Kitin yapıları. Her işlev f(d) -> Yapi: d 0 yakın (kırılabilir), 1 orta, 2 uzak ve gölge. TUR tablosu en altta."""
from kit import *
KARA = mal('ic', renk=.10); CAM = mal('kesme', serit=(3.5, 1.3)); KOSE = mal('kesme', serit=(0., .6)); KAPAK = mal('kesme', serit=(.6, .6)); KEMER = mal('kesme', serit=(1.2, .7)); SILME = mal('kesme', serit=(1.9, .4)); DOSEME = mal('kesme', serit=(2.3, 1.2)); TAHTA = mal('tahta', serit=(0., 2.4)); KIRIS = lambda i=0, **k: mal('tahta', serit=(2.4 + .4 * (i % 6), .4), **dict(dict(yan=70), **k)); DEMIR = mal('demir', serit=(.6, .6)); KUSAK = mal('demir', serit=(0., .6)); IP = mal('demir', serit=(2.4, .06), uo=0)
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
    s.kati(s.kutu(F, (0, boy + .18, 0), (en / 2 + .34, .20, z), r(), yuz='xXyYZ', uzun=0), **kk); s.kati(s.kutu(F, (0, -.13, .02), (en / 2 + .32, .13, z + .08), r(), yuz='xXyYZ', uzun=0), **kk)
    for q in (-1, 1): s.kati(s.kutu(F, (q * (en / 2 + .13), boy / 2, 0), (.13, boy / 2, z * .8), r(), yuz='xXZ', uzun=1), **kk)
    if cita and en > .7: s.kati(s.kutu(F, (0, boy / 2, -.18), (.06, boy / 2, .10), r(), yuz='xXZ', uzun=1), **kk)
def sonuk(u, v0): return (u * 7.31 + v0 * 3.17) % 1 < .42  # pencerelerin bir bölümü karanlık
def cam(u, v0, en, boy, e=.7, w=.35): e = .03 if sonuk(u, v0) else e; return (u - en / 2, u + en / 2, v0, v0 + boy, w, CAM, e)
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
def flama(s, p, boy=2.6, en=1., bag=None, f=.7, grup='cati'):  # direk ucunda üçgen flama
    n = bol(s.d, 5, 2, 1); Y = []; e1 = yon(f); m = mal('demir', renk=1.); kr = KARO['demir']
    for q in (1, -1):
        for i in range(n):
            P, U, N, E = [], [], [], []
            for a, b in (((0, 0), (1, 0), (1, 1), (0, 1)) if q > 0 else ((1, 0), (0, 0), (0, 1), (1, 1))): x = (i + a) / n; h = en * (1 - x) / 2; P.append(a3(*p) + e1 * boy * x + a3(0, (h if b else -h) - en * .5, 0)); U.append(((1.3 + x * 1.) / kr, (3.3 + b * .5) / kr)); N.append(np.cross(e1, [0, 1, 0]) * q); E.append(x)
            Y.append((np.array(P), np.array(N), np.array(U), dict(m, _k=KNO['demir']), np.array(E)))
    s.kati(Y, bag=bag, grup=grup, kume='cati')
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
    for p in pen: pencere(s, k, *p[:4]) if d < 2 else None if sonuk(*p[:2]) else s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.32) for a, b in ((-.45, 0), (.45, 0), (.45, 1.9), (-.45, 1.9))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]))
    if d < 2:
        for t in (.36, .68): silme(s, k, round(h * t / .6) * .6, cik=.17)
    ro = r + cikma; yo = Yol(halka(ro, n)); nk = int(round(TAU * r / 1.12)); 
    if d == 0: konsollar(s, k, [(i + .5) * L / nk for i in range(nk)], hg - 1.25, 1.25, cikma + .06, .40)
    else: s.kati(s.cevir(dik(), [(r + f(hg) - .02, hg - 1.3), (ro, hg)], n, dict(KOSE, renk=.7), yum=False, don_=-math.pi / n), sinif='ana')
    kz = [0, .6]; s.kabuk(yo.yuz(kz, .08, hg), yo.yuz(kz, -(ro - .3), hg), yo.U, kz, dis=SILME, ust=DOSEME, kapali=True, alt_gor=True, kume='doseme', blok=2.); mk = mazgal(s, yo, h, T=.62, en=1.35, bos=.78, h0=1.05, h1=2.1, uo=uo)
    if cati:
        rd = r - .55; hd = 2.5; yd = Yol(halka(rd, n)); s.kabuk(yd.yuz([0, 1.25, hd] if d == 0 else [0, hd], 0, h), yd.yuz([0, 1.25, hd] if d == 0 else [0, hd], -.5, h), yd.U, [0, 1.25, hd] if d == 0 else [0, hd], dis=tk(uo + 2, 0, tam_tur(yd.U[-1])), kapali=True, grup='cati', kume='cati'); ch = r * cati_h; kulah(s, rd, h + hd, ch, n); tepelik(s, (0, h + hd + ch - .1, 0), bag=None if d else None, f=.7 + s.r.random())
    s.carp = [dict(t='s', x=0, z=0, r=round(r + .35, 2), y0=-3, y1=round(h - 1.3, 2)), dict(t='s', x=0, z=0, r=round(ro + .15, 2), y0=round(h - 1.3, 2), y1=round(h + (1.05), 2))] + ([dict(t='s', x=0, z=0, r=round(r - .2, 2), y0=h, y1=h + 2.5, g=1), dict(t='k', x=0, z=0, r=round(r + .1, 2), y0=h + 2.2, y1=round(h + 2.5 + r * cati_h, 2), g=1)] if cati else [])
    rr = r + cikma - .62 - (.5 if cati else 1.); s.durak = [[round(math.sin(a) * rr, 2), round(h + .03, 2), round(-math.cos(a) * rr, 2), round(a, 3)] for a in np.arange(6) * TAU / 6 + .3]; s.balista = [[0, round(h + .03, 2), 0, 0]]; s.ates = [[0, round(h + 1.5, 2), 0, round(r * .8, 2)]] + [[round(math.sin(p[0] / L * -TAU) * r, 2), round(p[1] + 1, 2), round(-math.cos(p[0] / L * -TAU) * r, 2), 1.1] for p in pen[:3]]; s.boy_ref = h; s.parca = dict(duvar=int(26 + h * .55), cati=12, doseme=2); s.kutuk = kutuk_yuvarlak(s, h * .20, r); return s
def kutuk_yuvarlak(s, h, r):  # yıkılınca ayakta kalan diş diş kütük
    a = s.r.uniform(0, 6.28, 3); g = lambda f: h * (1 + .55 * math.sin(f + a[0]) + .28 * math.sin(2 * f + a[1]) + .16 * math.sin(5 * f + a[2])); return lambda x, y, z: y < g(math.atan2(x, -z))

# ==================================================================== genel yardımcılar
def kirisle(s, p, q, w, h, no=0, renk=None, yan=None, yuz='xXyYzZ', kume='duvar', bag=None, grup=0, sinif='ayrinti', ust=(0, 1, 0), pah=0., mm=None):  # p'den q'ya ahşap kiriş (en w, boy h)
    p, q = a3(*p), a3(*q); d = q - p; L = np.linalg.norm(d); F = cerceve((p + q) / 2, d, ust if abs(bir(d) @ a3(*ust)) < .95 else (1, 0, 0)); m = mm or KIRIS(no, renk=renk or s.r.uniform(.8, 1.12)); s.kati(s.kutu(F, (0, 0, 0), (L / 2, h / 2, w / 2), m, uzun=0, yuz=yuz, pah=pah), kume=kume, bag=bag, grup=grup, sinif=sinif)
def kapali_kutu(s, hx, hz, T, V, dis='blok', ic=None, disa=0., y0=0., pah=.10, ekle=None, cx=0, cz=0, **kw):  # dört duvarlı gövde
    y = Yol(dortgen(hx, hz, cx, cz), pah=pah if s.d == 0 else 0, ekle=ekle if s.d == 0 else None); f = disa if callable(disa) else (lambda v: disa); return s.kabuk(y.yuz(V, f, y0), y.yuz(V, lambda v: -T, y0), y.U, V, dis=dis, ic=ic, kapali=True, pah=y.pah, **kw), y
def ayak(s, k, y, u): return k.cer(u, y)
def egik(s, o, eu, ev, L, H, kal, mm, ic=None, nu=1, nv=4, cok=0., kume='cati', grup='cati', bag=None, blok=1.2, renk=1., yan=None, uo=0., sacak_kes='tahta', delik=(), kir=0., V=None):
    """eğik çatı yüzü: o saçağın sol ucu (dışarıdan bakınca), eu saçak boyunca sağa, ev yukarı eğim boyunca; cok: ortadaki çökme (yaşlı çatı)"""
    eu, ev = bir(a3(*eu)), bir(a3(*ev)); n = np.cross(eu, ev); U = np.linspace(0, L, nu + 1); V = np.linspace(0, H, nv + 1) if V is None else np.asarray(V, float); O = np.array([[a3(*o) + eu * u + ev * v - a3(0, 1, 0) * cok * math.sin(math.pi * u / L) * (.35 + .65 * v / H) + n * kir * math.sin(u * 1.9 + v * 2.3) for v in V] for u in U]); return s.kabuk(O, O - n * kal, U, V, dis=mal(mm, renk=renk, uo=uo), ic=mal('tahta', serit=(0, 1.2), renk=.7), kesik=mal('saz', renk=.6) if mm == 'saz' else mal('tahta', serit=(0, .24), renk=.85), kume=kume, grup=grup, bag=bag, blok=blok, alt_gor=s.d < 2, ust_gor=True, uc=(True, True), yumusak=30)
def besik(s, hx, hz, y0, h, sacak=.55, yan_s=.45, kal=.26, mm='arduvaz', nu=3, nv=5, cok=.12, kume='cati', grup='cati', mahya=True, cx=0., cz=0., bag=None, blok=1.2, renk=1., kir=0., eksen=0):
    """beşik çatı: sırt x boyunca (eksen 1: z boyunca), saçak y0, sırt y0 + h"""
    d = s.d; e = h / hz; L = 2 * (hx + yan_s); H = math.hypot(hz + sacak, (hz + sacak) * e); R = (lambda x, y, z: a3(cx + x, y, cz + z)) if eksen == 0 else (lambda x, y, z: a3(cx - z, y, cz + x)); nu, nv = bol(d, nu, 1, 1), bol(d, nv, 2, 1); K = []
    for q in (-1, 1): eu = R(-q, 0, 0) - R(0, 0, 0); ev = R(0, h + sacak * e, -q * (hz + sacak)) - R(0, 0, 0); eu = eu if q < 0 else eu; o = R(q * -1 * (hx + yan_s) * (-1 if q < 0 else -1) * (1 if q < 0 else 1), y0 - sacak * e, q * (hz + sacak)); o = R((hx + yan_s) * (-1 if q > 0 else 1), y0 - sacak * e, q * (hz + sacak)); eu = R(1 if q > 0 else -1, 0, 0) - R(0, 0, 0); K.append(egik(s, o, eu, ev, L, H, kal, mm, nu=nu, nv=nv, cok=cok, kume=kume, grup=grup, bag=bag, blok=blok, renk=renk, uo=float(s.r.uniform(0, 5)), kir=kir))
    if mahya and d < 2:
        n = bol(d, max(3, int(L / 1.6)), 1, 1)
        for i in range(n): a, b = -hx - yan_s + L * i / n, -hx - yan_s + L * (i + 1) / n; f = lambda x: y0 + h + .08 - cok * math.sin(math.pi * (x + hx + yan_s) / L); m = mal('saz', renk=.8) if mm == 'saz' else mal('kesme', serit=(.6, .6), renk=.55) if mm == 'arduvaz' else KIRIS(1, renk=.8); w = .42 if mm == 'saz' else .2; F = cerceve((R(a, f(a), 0) + R(b, f(b), 0)) / 2, R(b, f(b), 0) - R(a, f(a), 0), (0, 1, 0)); hl = np.linalg.norm(R(b, f(b), 0) - R(a, f(a), 0)) / 2 + .02; s.kati(s.prizma((F[0], np.stack([F[1][:, 2], F[1][:, 1], -F[1][:, 0]], 1)), [(-w, -w * e * .9), (w, -w * e * .9), (w * .5, .06), (0, .14), (-w * .5, .06)], -hl, hl, m, yum=True, kapak=(i == n - 1, i == 0) if True else (1, 1)), kume=kume, grup=grup, bag=bag)
    return K
def kalkan(s, F, w, h, T, m, ic=None, n=3, kume='duvar', bag=None, sinif='ana', y_ek=0.):
    """üçgen kalkan duvarı: F taban ortası, dışa bakar. n dilime bölünür (kırılabilsin)"""
    n = n if s.d == 0 else 1; X = np.linspace(-w / 2, w / 2, n * 2 + 1)[::2] if n > 1 else np.array([-w / 2, w / 2]); f = lambda x: h * (1 - abs(x) / (w / 2))
    for a, b in zip(X[:-1], X[1:]):
        p = [(a, 0), (b, 0)] + ([(b, f(b))] if f(b) > .02 else []) + ([(0, h)] if a < -1e-6 < 1e-6 < b else []) + ([(a, f(a))] if f(a) > .02 else []); s.kati(s.prizma(F, p, -T, 0, m, kapak=(True, False), yan=False), kume=kume, bag=bag, sinif=sinif)
        if s.d == 0: s.kati(s.prizma(F, p, -T, -.01, ic or m, kapak=(False, True), yan=True), kume=kume, bag=bag, sinif='ic')
def baca(s, x, z, y0, y1, w=.5, bag=None):
    k, _ = kapali_kutu(s, w, w * .8, .22, satir(y1 - y0, bol(s.d, 1.2, 9, 99)), dis=mal('moloz', uo=x * 3, renk=.85), y0=y0, cx=x, cz=z, pah=.05, kume='cati', bag=bag, blok=9); s.kati(s.kutu(dik((x, y1 + .08, z)), (0, 0, 0), (w + .10, .10, w * .8 + .10), KOSE, pah=.03 if s.d == 0 else 0, yuz='xXyYzZ'), kume='cati', bag=bag); s.duman.append([x, round(y1 + .4, 2), z, .5])
def kosetasi(s, k, us, v0, v1, h=.6, a=.62, b=.38, cik=.05, m=KOSE):  # köşelerde bir uzun bir kısa bağ taşları
    if s.d: return
    n = int(round((v1 - v0) / h)); hh = (v1 - v0) / n
    for u in us:
        for i in range(n):
            for q in (0, 1):
                w = (a if (i + q) % 2 else b) + s.r.uniform(-.05, .05); u0 = u - .07 - w / 2 if q == 0 else u + .07 + .0 + w / 2; F = k.cer(u0 % k.U[-1], v0 + (i + .5) * hh); c = cik + s.r.uniform(-.015, .015); s.kati(s.kutu(F, (0, 0, c / 2), (w / 2 + (.05 if q == 0 else .05), hh / 2 - .012, c / 2), dict(m, renk=s.r.uniform(.82, 1.12)), yuz=('xZ' if q == 0 else 'XZ'), uzun=0), kume=k.kume)
def kose_u(y): return [(y.U[i] + y.U[i + 1]) / 2 for i in sorted(y.pah)]  # pahlı yolda köşe ortaları
def silme(s, k, v, h=.4, cik=.16, m=SILME, **kw):  # gövdeyi dolanan silme
    if s.d == 2: return
    U = [u for i, u in enumerate(k.U[:-1])]; n = len(U); P = [(0, 0), (cik, .10), (cik, h - .10), (0, h)] if s.d == 0 else [(cik, 0), (cik * .6, h)]; j = [k.cer(u + 1e-4, v) for u in U]
    for i in range(n):
        u0, u1 = k.U[i], k.U[i + 1]; F = k.cer((u0 + u1) / 2, v); a = k.yer(u0 + 1e-5, v); b = k.yer(u1 - 1e-5, v); f = lambda p, z, t: p + z * t
        def yon_u(u, s_): # köşede açıortay
            i2 = (i + s_) % n if k.kapali else min(max(i + s_, 0), n - 1); N1 = F[1][:, 2]; N2 = k.cer((k.U[i2] + k.U[i2 + 1]) / 2, v)[1][:, 2]; q = N1 + N2; return q / max(q @ N1, .3)
        na, nb_ = yon_u(u0, -1), yon_u(u1, 1); Y = []; t = 0.
        for (x0, y0), (x1, y1) in zip(P[:-1], P[1:]):
            Q = [a + na * x0 + a3(0, y0, 0), b + nb_ * x0 + a3(0, y0, 0), b + nb_ * x1 + a3(0, y1, 0), a + na * x1 + a3(0, y1, 0)]; L = math.hypot(x1 - x0, y1 - y0); w = u1 - u0; Y.append(s._y(Q, m, s._uv(M(m), np.array([u0, u1, u1, u0]), np.array([t, t, t + L, t + L]), sum(math.hypot(P[e + 1][0] - P[e][0], P[e + 1][1] - P[e][1]) for e in range(len(P) - 1)), 0.))); t += L
        s.kati(Y, kume=k.kume, **kw)
def hurdic(s, x0, x1, z, y, der=1.7, h=2.3, kume='hurdic'):
    """sur üstü ahşap savaş galerisi: çıkma kirişler, mazgallı tahta perde, padavra sundurma"""
    d = s.d; L = x1 - x0; n = bol(d, int(L / 2.2), 2, 1); g = dict(kume=kume, grup='hurdic'); X = np.linspace(x0, x1, n + 1)
    if d == 0:
        for x in X[:-1] + (X[1] - X[0]) / 2: kirisle(s, (x, y - .16, z + .7), (x, y - .16, z - der - .15), .26, .30, no=int(x * 3) % 6, yuz='XyYzZ', **g); kirisle(s, (x, y - 1.35, z + .02), (x, y - .30, z - der + .35), .2, .22, no=1, yuz='yYzZ', **g)
    for a, b in zip(X[:-1], X[1:]): s.kati(s.kutu(dik(((a + b) / 2, y + .04, z - der / 2)), (0, 0, 0), ((b - a) / 2, .06, der / 2 + .05), TAHTA, yuz='Yy' if d < 2 else 'y', uzun=0), sinif='ana', **g)
    U = np.linspace(0, L, n + 1); V = np.array([0, .9, 1.35, h]) if d == 0 else np.array([0, h]); O = np.array([[a3(x1 - u, y + v, z - der) for v in V] for u in U]); D = [(u + .5 * (U[1] - U[0]) - .35, u + .5 * (U[1] - U[0]) + .35, .9, 1.35) for u in U[:-1]] if d == 0 else []; s.kabuk(O, O + a3(0, 0, .09), U, V, dis=mal('tahta', serit=(0, 2.4), dik=True), ic=mal('tahta', serit=(0, 2.4), dik=True), kesik=TAHTA, delik=D, ic_gor=d == 0, alt_gor=True, blok=(U[1] - U[0]), **g)
    if d == 0:
        for u in U: kirisle(s, (x1 - u, y, z - der + .02), (x1 - u, y + h + .1, z - der + .02), .17, .17, no=2, yuz='xXzZ', **g)
    e = .62; o = a3(x1 + .25, y + h - .15, z - der - .35); H = math.hypot(der + 1.4, (der + 1.4) * e); egik(s, o, (-1, 0, 0), (0, e, 1), L + .5, H, .14, 'padavra', nu=bol(d, max(2, n // 2), 1, 1), nv=bol(d, 3, 1, 1), cok=.05, kume=kume, grup='hurdic')
def tahta_perde(s, F, w, h, kat=1): pass
# ==================================================================== sur
def sur(ad, h, d, L=24., ayakli=True, hurdicli=True, kume_say=22):
    """sur parçası: ön yüz -Z, yürüyüş yolu h kotunda; önde dişli korkuluk, arkada alçak korkuluk"""
    s = Yapi(ad, d); T = 3.0; zf = -T / 2; y = Yol([(L / 2, zf), (-L / 2, zf)], kapali=False, ekle=bol(d, 4., 8., None)); sev = lambda v: 1.15 * max(0, 1 - v / 3.6) ** 1.4; uo = float(s.r.uniform(0, 9)); nis = [(L * t - .13, L * t + .13, round(h * .42 / .6) * .6, round(h * .42 / .6) * .6 + 1.8, .9, KARA, 0) for t in ((.2, .5, .8) if L > 15 else (.5,))] if d < 2 else []
    V = satir(h, bol(d, 1.2, 5., 99), [x for q in nis for x in q[2:4]], -3. if d < 2 else -1.); V = np.unique(np.concatenate([V, bol(d, [1.2, 2.4], [1.8], [2.4])])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25]); mm = 'moloz'
    O = y.yuz(V, lambda v: sev(max(v, 0))); I = O.copy(); I[:, :, 2] = T / 2; k = s.kabuk(O, I, y.U, V, dis=mal(mm, uo=uo), ic=mal(mm, uo=uo + 3, renk=.92), ust=DOSEME, nis=nis, ic_gor=True, yuzluk=6, blok=1.); s.govde = k
    if ayakli:
        for t in ((.25, .75) if L > 15 else (.5,)):  # payandalar
            x = L / 2 - L * t; hb = h * .62; P = [(0, -2.5 if d < 2 else -1), (1.75, -2.5 if d < 2 else -1), (1.5, hb * .48), (1.05, hb * .58), (.98, hb * .90), (0, hb + .5)]; F = (a3(x - .95, 0, zf + .02), np.stack([a3(0, 0, -1), a3(0, 1, 0), a3(1, 0, 0)], 1)); P = [(p[0] + (.45 if p[1] < 0 else 0), p[1]) for p in P]; s.kati(s.prizma(F, P, 0, 1.9, mal('blok', uo=uo, renk=1.08), mk=mal('blok', uo=uo + 2, renk=1.08)), sinif='ana')
    yp = Yol([(L / 2, zf - .02), (-L / 2, zf - .02)], kapali=False); mazgal(s, yp, h, T=.72, en=1.55, bos=.85, m='blok', disa=.18, uo=uo, kume='korkuluk', blok=1.2)
    silme(s, k, h - .42) if d < 2 else None; ya = Yol([(-L / 2, T / 2), (L / 2, T / 2)], kapali=False); V3 = [0, .95]; s.kabuk(ya.yuz(V3, 0, h), ya.yuz(V3, -.38, h), ya.U, V3, dis=mal('blok', uo=uo), ust=KAPAK, ic_gor=d < 2, kume='korkuluk', blok=2.4)
    if hurdicli: hurdic(s, -L / 2 + 1.2, L / 2 - 1.2, zf - .2, h - .15)
    s.carp = [dict(t='d', x=0, z=0, hx=L / 2, hz=T / 2 + .25, a=0, y0=-3, y1=h, zem=1), dict(t='d', x=0, z=zf + .3, hx=L / 2, hz=.5, a=0, y0=h, y1=h + 2.)]; s.kutuk = (lambda a: lambda x, y_, z: y_ < h * (.16 + .20 * abs(2 * x / L) ** 2 + .07 * math.sin(x * 1.3 + a)))(s.r.uniform(0, 6)); s.durak = [[round(x, 2), h + .03, -.35, 0] for x in np.linspace(-L / 2 + 2, L / 2 - 2, int(L / 2.6))]; s.balista = [[0, h + .03, .1, 0]]; s.boy_ref = h; s.parca = dict(duvar=kume_say, korkuluk=9 if L > 15 else 5, hurdic=8, cati=1); s.ates = [[-L / 4, h + .5, 0, 1.6], [L / 4, h + .5, 0, 1.6], [0, h * .5, zf - .6, 1.2]]; return s
# ==================================================================== kare kule
def piramit(s, hx, hz, y0, h, sacak=.5, kal=.28, mm='arduvaz', nv=6, kume='cati', grup='cati', cx=0, cz=0, bag=None, kir=.0, kesik_u=None):
    """dört yüzlü sivri çatı, saçakta hafif kalkar; kesik_u: tepe yerine bu yarı boyda biten (sırtlı) çatı"""
    d = s.d; nv = bol(d, nv, 2, 1); t = np.linspace(0, 1, nv + 1); y = Yol(dortgen(hx + sacak, hz + sacak), ekle=bol(d, 3.2, None, None)); sc = (1 - t) * (1 - .09 * np.sin(np.pi * t)); sc = np.where(t < .15, sc + (.15 - t) * .22, sc); sc[-1] = .012; H = y0 - .3 + (h + .3) * t; tx = kesik_u or 0; C = lambda j: np.stack([np.sign(y.p[:, 0]) * np.maximum(np.abs(y.p[:, 0]) * sc[j], 0) + np.clip(y.p[:, 0], -tx, tx) * (1 - sc[j]) * (1 if tx else 0) + cx, np.full(len(y.p), H[j]), y.p[:, 2] * sc[j] + cz], 1); O = np.stack([C(j) for j in range(nv + 1)], 1); I = O.copy(); I[:, :, 1] -= kal * 1.2; I[:, :-1, 0] = cx + (I[:, :-1, 0] - cx) * .97; I[:, :-1, 2] = cz + (I[:, :-1, 2] - cz) * .97; V = np.concatenate([[0], np.cumsum(np.hypot((hx + sacak) * -np.diff(sc), np.diff(H)))]); k = s.kabuk(O, I, y.U, V, dis=mal(mm), ic=mal('tahta', serit=(0, 1.2), renk=.6), kesik=mal('tahta', serit=(0, .24), renk=.8), kume=kume, grup=grup, kapali=True, blok=1.3, satir_us=None if d == 2 else [max(.12, (sc[j] + sc[j + 1]) / 2) for j in range(nv)], bag=bag, alt_gor=d < 2, ust_gor=False, yumusak=25)
    if d == 0:  # mahya (köşe sırtları)
        for q in range(4):
            i = [i for i in range(len(y.p) - 1) if abs(abs(y.p[i, 0]) - hx - sacak) < 1e-6 and abs(abs(y.p[i, 2]) - hz - sacak) < 1e-6][q]
            for j in range(nv): a, b = O[i, j], O[i, j + 1]; kirisle(s, a + a3(0, .04, 0), b + a3(0, .04, 0), .24, .16, mm=mal('kesme', serit=(.6, .6), renk=.5), yuz='yYzZ', kume=kume, bag=bag, grup=grup, ust=bir(a3(a[0] - cx, .8 * abs(a[0] - cx), a[2] - cz)))
    return k
def kare(ad, w, h, d, cati=True, yarik=4, isikli=(.5, .8), cikma=.75, cati_h=2.1, uste=''):
    """kare kule: köşe bağ taşları, silmeler, dirsekli mazgal, içerlek sivri çatı"""
    s = Yapi(ad, d); hx = w / 2; sev = lambda v: 1.0 * max(0, 1 - v / 3.6) ** 1.4; hg = h - .6; uo = float(s.r.uniform(0, 9)); pen, nis = [], []; y = Yol(dortgen(hx, hx), pah=.12 if d == 0 else 0, ekle=bol(d, 4.2, None, None)); L = y.U[-1]
    kn = [i * L / 4 for i in range(4)]
    for q, t in enumerate(isikli):
        for a in range(4):
            if (a + q) % 4 == 3: continue
            u = kn[a] + L / 8 + (0 if q % 2 else (.18 if a % 2 else -.18) * w); pen.append((u, round(h * t / .6) * .6, .8 if q else .7, 1.8, s.r.uniform(.45, 1.)))
    for a in range(yarik): u = kn[a % 4] + L / 8; v = round(h * (.16 + .11 * a) / .6) * .6; nis.append((u - .13, u + .13, v, v + 1.8, .9, KARA, 0)) if d < 2 and all(abs(u - p[0]) > 1.4 or abs(v - p[1]) > 2.6 for p in pen) else None
    nis += [cam(*p) for p in pen] if d < 2 else []; V = satir(hg, bol(d, 1.2, 5.5, 99), [x for q in nis for x in q[2:4]], -3. if d < 2 else -1.); V = np.unique(np.concatenate([V, bol(d, [1.2, 2.4], [1.8], [2.4])])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25]); f = lambda v: sev(max(v, 0)); k = s.kabuk(y.yuz(V, f), y.yuz(V, lambda v: -1.7), y.U, V, dis=mal('blok', uo=uo), ic=mal('blok', uo=uo + 4, renk=.8), nis=nis, kapali=True, pah=y.pah, yuzluk=7); s.govde = k
    for p in pen: pencere(s, k, *p[:4]) if d < 2 else None if sonuk(*p[:2]) else s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.32) for a, b in ((-.45, 0), (.45, 0), (.45, 1.9), (-.45, 1.9))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]))
    if d == 0: kosetasi(s, k, kose_u(y), 3.6, hg - 1.2, h=.6)
    for t in (.34, .66): silme(s, k, round(h * t / .6) * .6)
    ro = hx + cikma; yo = Yol(dortgen(ro, ro)); nk = max(4, int(round(w / 1.15)))
    if d == 0: konsollar(s, k, [kn[a] + (i + .5) * (L / 4) / nk for a in range(4) for i in range(nk)], hg - 1.25, 1.25, cikma + .06, .40)
    else:
        for a in range(4): F = dik((0, 0, 0), -a * math.pi / 2); s.kati(s.dortgen([F[0] + F[1] @ a3(-hx, hg - 1.3, hx), F[0] + F[1] @ a3(hx, hg - 1.3, hx), F[0] + F[1] @ a3(ro, hg, ro), F[0] + F[1] @ a3(-ro, hg, ro)], dict(KOSE, renk=.7)), sinif='ana')
    kz = [0, .6]; kb = s.kabuk(yo.yuz(kz, .08, hg), yo.yuz(kz, -(ro - .3), hg), yo.U, kz, dis=SILME, ust=DOSEME, kapali=True, alt_gor=True, kume='doseme', blok=2.); mazgal(s, yo, h, T=.62, en=1.4, bos=.8, h0=1.05, h1=2.1, uo=uo)
    if cati:
        rd = hx - .5; hd = 2.4; kapali_kutu(s, rd, rd, .5, [0, 1.2, hd] if d == 0 else [0, hd], dis=mal('blok', uo=uo + 2), y0=h, pah=0, kume='cati', grup='cati'); ch = w * cati_h * .62; piramit(s, rd, rd, h + hd, ch); tepelik(s, (0, h + hd + ch - .15, 0), f=.7 + s.r.random())
    s.carp = [dict(t='d', x=0, z=0, hx=hx + .3, hz=hx + .3, a=0, y0=-3, y1=round(h - 1.2, 2)), dict(t='d', x=0, z=0, hx=ro + .1, hz=ro + .1, a=0, y0=round(h - 1.2, 2), y1=round(h + (1. if cati else 0.05), 2), zem=0 if cati else 1)] + ([dict(t='d', x=0, z=0, hx=hx - .4, hz=hx - .4, a=0, y0=h, y1=h + 2.4, g=1), dict(t='k', x=0, z=0, r=round(hx * 1.12, 2), y0=h + 2.2, y1=round(h + 2.4 + w * cati_h * .62, 2), g=1)] if cati else [])
    rr = ro - .62 - (.45 if cati else 1.1); s.durak = [[round(x, 2), round(h + .03, 2), round(z, 2), round(a, 3)] for x, z, a in ((-rr * .5, -rr, 0), (rr * .5, -rr, 0), (rr, 0, math.pi / 2), (0, rr, math.pi), (-rr, 0, -math.pi / 2), (rr, rr, 2.36))]; s.balista = [[0, round(h + .03, 2), 0, 0]]; s.ates = [[0, round(h + 1.5, 2), 0, round(hx * .8, 2)]] + [[round(float(q[0]), 2), round(float(q[1]) + 1, 2), round(float(q[2]), 2), 1.1] for q in [k.yer(p[0], p[1], -.4) for p in pen[:3]]]; s.boy_ref = h; s.parca = dict(duvar=int(24 + h * .62), cati=12, doseme=4); s.kutuk = kutuk_yuvarlak(s, h * .2, hx); return s

# ==================================================================== kapı evi
def sivri(w, y0, y1, n):  # sivri kemer iç çizgisi: sağ alttan tepeye, sola (x, y)
    H = y1 - y0; R = (H * H + w * w) / (2 * w); P = [(math.sqrt(max(R * R - (H * i / n) ** 2, 0)) - (R - w), y0 + H * i / n) for i in range(n)] + [(0., y1)]; return P + [(-x, y) for x, y in P[-2::-1]], (lambda y: w if y <= y0 else 0. if y >= y1 else math.sqrt(max(R * R - (y - y0) ** 2, 0)) - (R - w))
def kemer_halka(s, F, P, kal, cik, m=KEMER, der=.0, kume='duvar', bag=None, sinif='ayrinti'):
    """kemerin ön yüz taşları: P iç çizgi (soldan sağa ya da tersi), kal: taş boyu (dışa), cik: duvardan çıkma"""
    P = np.array(P); d = np.diff(P, axis=0); L = np.linalg.norm(d, axis=1); nn = np.stack([d[:, 1], -d[:, 0]], 1) / L[:, None]; k = np.zeros_like(P); k[0], k[-1] = nn[0], nn[-1]
    for i in range(1, len(P) - 1): q = nn[i - 1] + nn[i]; k[i] = q / max(q @ nn[i], .35)
    k = k if (P[len(P) // 2] + k[len(P) // 2])[1] > P[len(P) // 2][1] else -k; D = P + k * kal; t = np.concatenate([[0], np.cumsum(L)]); Y = []; o, R = F; w = lambda p, z: o + R @ a3(p[0], p[1], z)
    for i in range(len(P) - 1):
        for (a0, z0), (a1, z1), tv in ((('p', cik), ('d', cik), 0), (('d', cik), ('d', -.02), 1), (('p', -der), ('p', cik), 2)):
            A = {'p': P, 'd': D}; q = [w(A[a0][i], z0), w(A[a0][i + 1], z0), w(A[a1][i + 1], z1), w(A[a1][i], z1)]; n = np.cross(q[1] - q[0], q[3] - q[0]); dy = R @ a3(0, 0, 1) if tv == 0 else (R @ a3(*k[i], 0) if tv == 1 else -(R @ a3(*k[i], 0))); h = kal if tv == 0 else abs(z1 - z0); uv = s._uv(m, np.array([t[i], t[i + 1], t[i + 1], t[i]]), np.array([0, 0, h, h]), max(h, .3), 0.); f = n @ dy > 0; Y.append(s._y(q if f else q[::-1], m, uv if f else uv[::-1]))
    s.kati(Y, kume=kume, bag=bag, sinif=sinif)
def tonoz(s, P, z0, z1, T, m, kume='duvar', nv=3, kapali=False):  # kemerin altındaki geçit: P sağdan sola iç çizgi, yüzü içeri bakar
    P = np.array(P[::-1]); d = np.diff(P, axis=0); U = np.concatenate([[0], np.cumsum(np.linalg.norm(d, axis=1))]); V = np.linspace(0, abs(z1 - z0), nv + 1); nn = np.stack([d[:, 1], -d[:, 0]], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; k = np.concatenate([nn[:1], nn[:-1] + nn[1:], nn[-1:]]); k /= np.maximum(np.linalg.norm(k, axis=1), 1e-6)[:, None]; sg = 1 if (z1 > z0) else -1; O = np.array([[a3(p[0], p[1], z0 + sg * v) for v in V] for p in P]); I = np.array([[a3(p[0] - q[0] * T, p[1] - q[1] * T, z0 + sg * v) for v in V] for p, q in zip(P, k)]); kb = s.kabuk(O, I, U, V, dis=m, kume=kume, blok=1.4); c = O.mean((0, 1)); 
    if (kb.N[0, 0] @ (c - O[0, 0])) < 0: s.kab.pop(); O, I, U = O[::-1], I[::-1], U[-1] - U[::-1]; kb = s.kabuk(O, I, U, V, dis=m, kume=kume, blok=1.4)
    return kb
def kapi_evi(d):
    s = Yapi('kapi', d); h = 19.2; hg = h - .6; bx = 8.4; zf, za = -6.0, 6.0; w = 5.0; ys, yt = 6.6, 13.2; ic_, gen = sivri(w, ys, yt, bol(d, 6, 3, 2)); uo = 2.3
    # orta gövde: ön, arka duvar ve geçidin iki yanı
    R = satir(h - .6, bol(d, 1.2, 6., 99), [ys, ys + 1.2, ys + 2.4, ys + 3.6, ys + 4.8, ys + 6., yt], -3. if d < 2 else -1); R = np.unique(np.concatenate([R, np.arange(ys, yt + .1, bol(d, .6, 1.65, 3.3))])); R = np.array([v for i, v in enumerate(R) if i == 0 or v - R[i - 1] > .25]); del_ = []
    for a, b in zip(R[:-1], R[1:]):
        g = gen((a + b) / 2) if (a + b) / 2 < yt else 0
        if g > .05: del_.append((bx - g - .18, bx + g + .18, a, b))
    pen = [(bx + x, 15.0, .9, 2.4, e) for x, e in ((-5.6, .8), (-2.0, 1.), (2.0, .7), (5.6, .9))]
    for z, on in ((zf, 1), (za, 0)):
        y = Yol([(bx, z), (-bx, z)] if on else [(-bx, z), (bx, z)], kapali=False, ekle=bol(d, 2.8, None, None)); k = s.kabuk(y.yuz(R, 0), y.yuz(R, -2.2), y.U, R, dis=mal('blok', uo=uo + 5 * on), delik=del_, nis=[cam(*p) for p in pen] if d < 2 else [], yuzluk=5 if on else 0, blok=1.1)
        for p in pen: pencere(s, k, *p[:4]) if d < 2 else None if sonuk(*p[:2]) else s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.32) for a, b in ((-.45, 0), (.45, 0), (.45, 2.2), (-.45, 2.2))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]))
        if on: s.on = k
        F = dik((0, 0, z), 0 if on else math.pi); PP = [(x, y_) for x, y_ in ic_]; PP = [(PP[0][0], -1.)] + PP + [(PP[-1][0], -1.)]; kemer_halka(s, F, PP, .95, .16 if d < 2 else .02, der=.0, sinif='ana')
    PT = [(w, -1.)] + ic_ + [(-w, -1.)]; tonoz(s, PT, zf, za, 1.2, mal('blok', uo=1., renk=.9), nv=bol(d, 5, 2, 1))
    for q in (-1, 1): y = Yol([(q * bx, za), (q * bx, zf)] if q > 0 else [(q * bx, zf), (q * bx, za)], kapali=False); RR = satir(h - .6, bol(d, 2.4, 7, 99), (), -3 if d < 2 else -1); s.kabuk(y.yuz(RR, 0), y.yuz(RR, -2.0), y.U, RR, dis=mal('blok', uo=uo + 7), blok=2.4)
    ro = .85; yo = Yol(dortgen(bx + .1, 6.0 + ro)); kz = [0, .6]; s.kabuk(yo.yuz(kz, .06, hg), yo.yuz(kz, -5.5, hg), yo.U, kz, dis=SILME, ust=DOSEME, kapali=True, alt_gor=True, kume='doseme', blok=2.)
    if d == 0: [konsollar(s, k_, [(i + .5) * 2 * bx / 15 for i in range(15)], hg - 1.25, 1.25, ro + .04, .40) for k_ in (s.on, k)]
    else: [s.kati(s.dortgen([a3(q * bx, hg - 1.3, q * -6.0) * a3(1, 1, 1), a3(-q * bx, hg - 1.3, q * -6.0), a3(-q * bx, hg, q * (-6.0 - ro)), a3(q * bx, hg, q * (-6.0 - ro))], dict(KOSE, renk=.7)), sinif='ana') for q in (1, -1)]
    mazgal(s, Yol([(bx + .1, -6.0 - ro), (-bx - .1, -6.0 - ro)], kapali=False), h, T=.7, en=1.5, bos=.85, uo=uo, kume='korkuluk'); mazgal(s, Yol([(-bx - .1, 6.0 + ro), (bx + .1, 6.0 + ro)], kapali=False), h, T=.7, en=1.5, bos=.85, uo=uo, kume='korkuluk')
    # çatı katı: iki kule arasında dik kırma çatı
    kapali_kutu(s, 6.6, 3.9, .5, [0, 1.3, 2.6] if d == 0 else [0, 2.6], dis=mal('blok', uo=1), y0=h, pah=0, kume='cati', grup='cati'); piramit(s, 6.6, 3.9, h + 2.6, 7.4, nv=5, kesik_u=3.4)
    [tepelik(s, (x, h + 9.9, 0), h=1.6, bayrak=False) for x in (-3.4, 3.4)] if d < 2 else None
    # iki yan kule
    for q in (-1, 1): _yan_kule(s, q * 12.4, -3.4, 5.0, 24., bol(d, 16, 10, 8), q)
    # sancaklar
    for q in (-1, 1): sancak(s, git(dik((q * 6.75, 17.4, zf - .05)), 0, 0), en=1.9, boy=8.4, kume='duvar')
    s.carp = [dict(t='d', x=q * 6.7, z=0, hx=1.9, hz=6.1, a=0, y0=-3, y1=h) for q in (-1, 1)] + [dict(t='d', x=0, z=0, hx=5.2, hz=6.1, a=0, y0=yt - 1.4, y1=h, zem=1), dict(t='d', x=0, z=0, hx=6.4, hz=3.6, a=0, y0=h, y1=h + 5., g=1)] + [dict(t='s', x=q * 12.4, z=-3.4, r=5.7, y0=-3, y1=25.) for q in (-1, 1)] + [dict(t='k', x=q * 12.4, z=-3.4, r=4.8, y0=26.2, y1=38.8, g=1) for q in (-1, 1)]
    s.durak = [[x, h + .03, -5.9, 0] for x in (-6.5, -3.9, -1.3, 1.3, 3.9, 6.5)] + [[round(q * 12.4 + math.sin(a) * 4.7, 2), 24.03, round(-3.4 - math.cos(a) * 4.7, 2), round(a, 2)] for q in (-1, 1) for a in (-.7, 0, .7)]; s.balista = [[0, h + .03, -5.2, 0]]; s.ates = [[0, h + 3, 0, 3.], [-12.4, 26, -3.4, 3.], [12.4, 26, -3.4, 3.], [-2, 16, -6.4, 1.2]]; s.boy_ref = 24.; s.parca = dict(duvar=36, cati=16, doseme=4, korkuluk=6); s.kutuk = lambda x, y_, z: y_ < 6.5 + 2.2 * math.sin(x * .9) + 1.4 * math.sin(z * 1.3 + x) + (2.5 if abs(x) > 8 else 0); s.bilgi = dict(can=900, devril=[0, 1]); return s
def _yan_kule(s, cx, cz, r, h, n, q):  # kapı evinin ve iç kalenin bitişik kuleleri: yalın yuvarlak kule
    d = s.d; hg = h - .6; P = halka(r, n); y = Yol([(x + cx, z + cz) for x, z in P]); L = y.U[-1]; us = tam_tur(L); sev = lambda v: 1.1 * max(0, 1 - v / 4.2) ** 1.6; pen = [(((.5 + a) % 1) * L, v, .75, 1.8, s.r.uniform(.5, 1.)) for a, v in ((.05, 9.6), (-.12, 15.6), (.12, 16.8), (0., 19.8))]; nis = [cam(*p) for p in pen] + [((((.5 + a) % 1) * L) - .13, ((.5 + a) % 1) * L + .13, v, v + 1.8, .9, KARA, 0) for a, v in ((-.1, 5.4), (.14, 6.6), (-.03, 13.2))] if d < 2 else []; V = satir(hg, bol(d, 1.2, 6, 99), [x for p in nis for x in p[2:4]], -3. if d < 2 else -1); V = np.unique(np.concatenate([V, bol(d, [1.2, 2.4, 4.2], [1.8, 4.2], [4.2])])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25]); uo = 3.1 * q + 4; k = s.kabuk(y.yuz(V, lambda v: sev(max(v, 0))), y.yuz(V, lambda v: -1.6), y.U, V, dis=mal('blok', uo=uo, us=us), kapali=True, nis=nis, yuzluk=3)
    for p in pen: pencere(s, k, *p[:4]) if d < 2 else None if sonuk(*p[:2]) else s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.32) for a, b in ((-.45, 0), (.45, 0), (.45, 1.9), (-.45, 1.9))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]))
    ro = r + .85; F0 = dik((cx, 0, cz)); yo = Yol([(x * ro / r + cx, z * ro / r + cz) for x, z in P]); kz = [0, .6]
    silme(s, k, 12., cik=.17)
    if d == 0: nk = int(TAU * r / 1.15); konsollar(s, k, [(i + .5) * L / nk for i in range(nk)], hg - 1.25, 1.25, .91, .40)
    else: s.kati(s.cevir(F0, [(r - .02, hg - 1.3), (ro, hg)], n, dict(KOSE, renk=.7), yum=False, don_=-math.pi / n), sinif='ana')
    s.kabuk(yo.yuz(kz, .08, hg), yo.yuz(kz, -(ro - .3), hg), yo.U, kz, dis=SILME, ust=DOSEME, kapali=True, alt_gor=True, kume='doseme', blok=2.); mazgal(s, yo, h, T=.62, en=1.35, bos=.78, h0=1.05, h1=2.1, uo=uo); rd = r - .5; yd = Yol([(x * rd / r + cx, z * rd / r + cz) for x, z in P]); s.kabuk(yd.yuz([0, 2.4], 0, h), yd.yuz([0, 2.4], -.5, h), yd.U, [0, 2.4], dis=mal('blok', uo=uo + 2, us=tam_tur(yd.U[-1])), kapali=True, grup='cati', kume='cati'); ch = r * 2.45; kulah(s, rd, h + 2.4, ch, n, merkez=(cx, cz)); tepelik(s, (cx, h + 2.3 + ch, cz), f=.8 + .3 * q)
# ==================================================================== kapı kanatları ve kafes
def kapi_kanat(d):
    """geçidi kapatan demir kuşaklı iki kanat ve önündeki inen kafes"""
    s = Yapi('kapi_kanat', d); w = 4.95; ys, yt = 6.6, 13.1; P, gen = sivri(w, ys, yt, 6); zk = -2.6; nt = bol(d, 9, 3, 1)
    for q in (-1, 1):  # kanatlar: düşey tahtalar
        X = np.linspace(0, w, nt + 1)
        for i in range(nt):
            a, b = X[i], X[i + 1]; ya = next((y for y in np.linspace(ys, yt, 60) if gen(y) < b), yt); yb = next((y for y in np.linspace(ys, yt, 60) if gen(y) < a + .02), yt); C = [(a, .06), (b, .06), (b, ya), (a, yb)]; C = [(q * x, y) for x, y in C]; C = C if q > 0 else C[::-1]; z = s.r.uniform(-.02, .02); nb_ = bol(d, 3, 1, 1)
            for j in range(nb_):
                f = lambda c, t: c; y0, y1 = [(.06 + (yy - .06) * t) for yy, t in ((0, 0), (0, 0))] if False else (0, 0); K = [(C[0][0], C[0][1])]; lo = [c for c in C]; ylo = lambda x: .06; yhi = lambda x: (ya if abs(abs(x) - b) < 1e-6 else yb); t0, t1 = j / nb_, (j + 1) / nb_; xs = (a, b) if q > 0 else (-b, -a); K = [(xs[0], .06 + (yhi(xs[0]) - .06) * t0), (xs[1], .06 + (yhi(xs[1]) - .06) * t0), (xs[1], .06 + (yhi(xs[1]) - .06) * t1), (xs[0], .06 + (yhi(xs[0]) - .06) * t1)]; F = dik((0, 0, zk + z)); K = [(-x, y) for x, y in K][::-1]; s.kati(s.prizma(F, K, -.16, .08, mal('tahta', serit=(.24 * int(s.r.integers(0, 9)), .24) if d == 0 else (0, 2.4), renk=s.r.uniform(.72, .95)), yan=d == 0, mk=mal('tahta', dik=True, serit=None, uo=s.r.uniform(0, 4))), kume='kanat', sinif='ana')
        if d < 2:
            for y in (1.2, 3.6, 6.0, 8.4): g = min(gen(y + .2), w) - .1; s.kati(s.kutu(dik((q * g / 2 + q * .05, y, zk - .09)), (0, 0, .03), (g / 2, .22, .03), KUSAK, yuz='xXyYZ', uzun=0), kume='kanat')
    if d < 2:  # inen kafes
        zz = -5.1; n = bol(d, 9, 6, 1); b = .085
        for i in range(n): x = -w + (i + .5) * 2 * w / n; h = next((y for y in np.linspace(yt, ys, 40) if gen(y) > abs(x)), ys); s.kati(s.kutu(dik((x, h / 2 + .35, zz)), (0, 0, 0), (b, h / 2 - .25, b), DEMIR, yuz='xXzZ', uzun=1), kume='kafes', sinif='ana')
        for j in range(bol(d, 9, 6, 1)): y = 1.0 + j * bol(d, 1.35, 2.0, 1); g = gen(y); s.kati(s.kutu(dik((0, y, zz)), (0, 0, 0), (g, b, b * .8), DEMIR, yuz='yYzZ', uzun=0), kume='kafes', sinif='ana') if g > .4 else None
        if d == 0: [s.kati(s.cevir(dik((-w + (i + .5) * 2 * w / n, .12, zz)), [(.0, -.05), (b * 1.2, .5)], 4, DEMIR), kume='kafes') for i in range(n)]
    s.carp = [dict(t='d', x=0, z=-3.6, hx=5.2, hz=1.8, a=0, y0=-1, y1=yt, kapi=1)]; s.ates = [[-2.5, 3, -3.2, 2.2], [2.5, 3, -3.2, 2.2], [0, 7, -3.2, 2.]]; s.boy_ref = 13.; s.parca = dict(kanat=20, kafes=12); s.bilgi = dict(can=300, madde='ahsap', devril=[0, 1], dumansiz=1); return s

# ==================================================================== iç kale (donjon)
def kulecik(s, cx, cz, r, y0, h, n, ch, isik=(), kons=True, f0=0., bag=None, kume='kulecik'):
    """gövdeden çıkma küçük yuvarlak kule: y0'da konik ayak, h'de küçük mazgal, külah"""
    d = s.d; P = halka(r, n, f0); y = Yol([(x + cx, z + cz) for x, z in P]); L = y.U[-1]; us = tam_tur(L); pen = [(u * L, v, .55, 1.8 if d else 1.8, s.r.uniform(.6, 1.)) for u, v in isik]; V = satir(h, bol(d, 1.2, 6, 99), [x for p in pen for x in (p[1], p[1] + p[3])] if d < 2 else [], y0); uo = cx + 3; k = s.kabuk(y.yuz(V, 0), y.yuz(V, -.6), y.U, V, dis=mal('blok', uo=uo, us=us), kapali=True, nis=[cam(p[0], p[1], p[2], p[3], p[4], w=.3) for p in pen] if d < 2 else [], kume=kume, bag=bag); F0 = dik((cx, 0, cz)); dn = -math.pi / n + f0
    for p in pen: pencere(s, k, *p[:4], cita=False) if d < 2 else None if sonuk(*p[:2]) else s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.32) for a, b in ((-.35, 0), (.35, 0), (.35, 1.8), (-.35, 1.8))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]), kume=kume)
    if y0 > 2: s.kati(s.cevir(F0, [(.25, y0 - r * 1.5), (r * .45, y0 - r * 1.05), (r * .62, y0 - r * .62), (r * .86, y0 - r * .32), (r + .12, y0 - .05), (r + .12, y0 + .2), (r, y0 + .3)] if d == 0 else [(.25, y0 - r * 1.5), (r * .62, y0 - r * .7), (r + .08, y0)], n, KOSE, don_=dn), kume=kume, bag=bag, sinif='ana')
    ro = r + .42; s.kati(s.cevir(F0, [(r, h - .9), (r + .16, h - .7), (r + .16, h - .5), (ro, h - .15), (ro, h)] if d == 0 else [(r, h - .8), (ro, h)], n, KOSE, yum=False, don_=dn), kume=kume, bag=bag); yo = Yol([(x * ro / r + cx, z * ro / r + cz) for x, z in P]); mazgal(s, yo, h, T=.4, en=.95, bos=.6, h0=.75, h1=1.6, uo=uo, kume=kume, bag=bag, kapak=False); s.kati(s.cevir(F0, [(ro, h + .02), (.05, h + .02)], n, DOSEME, don_=dn), kume=kume, bag=bag); rd = r - .22; yd = Yol([(x * rd / r + cx, z * rd / r + cz) for x, z in P]); s.kabuk(yd.yuz([0, 1.7], 0, h), yd.yuz([0, 1.7], -.35, h), yd.U, [0, 1.7], dis=mal('blok', uo=uo, us=tam_tur(yd.U[-1])), kapali=True, grup='cati', kume='cati'); kulah(s, rd, h + 1.7, ch, n, sacak=.35, kal=.2, merkez=(cx, cz)); tepelik(s, (cx, h + 1.6 + ch, cz), h=1.9, r=.04, f=.6 + cx * .02); return k
def donjon(d):
    s = Yapi('donjon', d); Ax, Az, Ah = 12.6, 10.8, 25.2; Bx, Bz, By, Bh = 8.8, 7.4, 25.2, 38.4; bz = 1.6; uo = 1.7
    sev = lambda v: 1.6 * max(0, 1 - v / 6.) ** 1.5; y = Yol(dortgen(Ax, Az), pah=.14 if d == 0 else 0, ekle=bol(d, 3.6, None, None)); L = y.U[-1]; Lz, Lx = 2 * Az, 2 * Ax; kn = [0, Lz, Lz + Lx, 2 * Lz + Lx]; en = [Lz, Lx, Lz, Lx]; pen, nis = [], []
    for a in range(4):  # 0 sağ (+X), 1 ön (-Z), 2 sol, 3 arka
        for v, n_, w, b in ((8.4, 3, .8, 1.8), (13.8, 3 if a != 1 else 0, 1.0, 2.4), (19.2, 4 if a % 2 else 3, 1.1, 3.0)):
            for i in range(n_): t = (i + .5) / n_; pen.append((kn[a] + en[a] * (.5 + (t - .5) * .78), v, w, b, s.r.uniform(.35, 1.)))
    pen += [(kn[1] + Lx * t, 14.4, 1.2, 3.0, 1.) for t in (.36, .64)]; kapi_ = (kn[1] + Lx / 2 - 1.0, kn[1] + Lx / 2 + 1.0, 13.2, 16.2, .8, KARA, 0); nis = ([cam(*p) for p in pen] + [kapi_] + [(kn[a] + en[a] * t - .13, kn[a] + en[a] * t + .13, 4.2, 6., .9, KARA, 0) for a in range(4) for t in (.3, .7)]) if d < 2 else []
    hg = Ah - .6; V = satir(hg, bol(d, 1.8, 6., 99), [x for q in nis for x in q[2:4]], -3. if d < 2 else -1); V = np.unique(np.concatenate([V, bol(d, [1.8, 4.2, 6.], [2.4, 6.], [6.])])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25]); k = s.kabuk(y.yuz(V, lambda v: sev(max(v, 0))), y.yuz(V, lambda v: -2.2), y.U, V, dis=mal('blok', uo=uo), ic=mal('blok', uo=uo + 4, renk=.8), nis=nis, kapali=True, pah=y.pah, yuzluk=10, blok=1.2)
    for p in pen: pencere(s, k, *p[:4]) if d < 2 else None if sonuk(*p[:2]) else s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.32) for a, b in ((-p[2] / 2, 0), (p[2] / 2, 0), (p[2] / 2, p[3]), (-p[2] / 2, p[3]))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]))
    if d < 2:
        for a in range(4):  # yassı payandalar
            for t in ((.333, .667) if a != 1 else (.2, .8)):
                u = kn[a] + en[a] * t; F = k.cer(u, 6.05); s.kati(s.prizma((F[0] - F[1] @ a3(.75, 0, 0), np.stack([F[1][:, 2], F[1][:, 1], -F[1][:, 0]], 1)), [(0, -9.), (.95 if d else 1.3, -9.), (.62, .4), (.55, 12.), (0, 13.4)], -1.5, 0, mal('blok', uo=u, renk=.94)), sinif='ana')
    for v in (6.6, 12.6, 18.): silme(s, k, v, cik=.18)
    if d == 0: kosetasi(s, k, kose_u(y), 6., hg - 1.2, h=.6)
    ro = .95; yo = Yol(dortgen(Ax + ro, Az + ro)); kz = [0, .6]; s.kabuk(yo.yuz(kz, .08, hg), yo.yuz(kz, -5.2, hg), yo.U, kz, dis=SILME, ust=DOSEME, kapali=True, alt_gor=True, kume='doseme', blok=2.2)
    if d == 0: konsollar(s, k, [kn[a] + (i + .5) * en[a] / nk for a in range(4) for nk in (int(round(en[a] / 1.2)),) for i in range(nk)], hg - 1.4, 1.4, ro + .06, .45)
    else:
        for a in range(4):
            q = [(Ax, Az), (Ax, -Az), (-Ax, -Az), (-Ax, Az)]; p0, p1 = q[a], q[(a + 1) % 4]; sg = lambda p, o: a3(p[0] + math.copysign(o, p[0]), 0, p[1] + math.copysign(o, p[1])); s.kati(s.dortgen([sg(p0, 0) + a3(0, hg - 1.4, 0), sg(p1, 0) + a3(0, hg - 1.4, 0), sg(p1, ro) + a3(0, hg, 0), sg(p0, ro) + a3(0, hg, 0)], dict(KOSE, renk=.7)), sinif='ana')
    mazgal(s, yo, Ah, T=.7, en=1.55, bos=.85, uo=uo, kume='korkuluk')
    # üst kat
    yb = Yol(dortgen(Bx, Bz, 0, bz), pah=.12 if d == 0 else 0, ekle=bol(d, 3.6, None, None)); Lb = yb.U[-1]; eb = [2 * Bz, 2 * Bx, 2 * Bz, 2 * Bx]; kb = [0, eb[0], eb[0] + eb[1], 2 * eb[0] + eb[1]]; pb = [(kb[a] + eb[a] * (.5 + (t - .5) * .8), 4.2, 1.1, 3.6, s.r.uniform(.6, 1.)) for a in range(4) for n_ in (4 if a % 2 else 3,) for t in [(i + .5) / n_ for i in range(n_)]]; Hb = Bh - By - .6; Vb = satir(Hb, bol(d, 1.8, 6, 99), [x for p in pb for x in (p[1], p[1] + p[3])] if d < 2 else []); kB = s.kabuk(yb.yuz(Vb, 0, By), yb.yuz(Vb, -1.6, By), yb.U, Vb, dis=mal('blok', uo=uo + 5, vo=0.), ic=mal('blok', uo=2, renk=.8), nis=[cam(*p) for p in pb] if d < 2 else [], kapali=True, pah=yb.pah, kume='ust', yuzluk=4)
    for p in pb: pencere(s, kB, *p[:4]) if d < 2 else None if sonuk(*p[:2]) else s.kati(s.dortgen([kB.yer(p[0] + a, p[1] + b, -.32) for a, b in ((-.55, 0), (.55, 0), (.55, 3.6), (-.55, 3.6))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=p[4]), kume='ust')
    silme(s, kB, 2.4, cik=.16); silme(s, kB, 9., cik=.16)
    if d == 0: kosetasi(s, kB, kose_u(yb), 0, Hb - 1.2, h=.6)
    rb = .85; yp = Yol(dortgen(Bx + rb, Bz + rb, 0, bz)); s.kabuk(yp.yuz(kz, .08, Bh - .6), yp.yuz(kz, -(Bz + rb - .3), Bh - .6), yp.U, kz, dis=SILME, ust=DOSEME, kapali=True, alt_gor=True, kume='dam', blok=2.2)
    if d == 0: konsollar(s, kB, [kb[a] + (i + .5) * eb[a] / nk for a in range(4) for nk in (int(round(eb[a] / 1.15)),) for i in range(nk)], Hb - 1.25, 1.25, rb + .06, .42, kume='ust')
    else:
        q = [(Bx, Bz), (Bx, -Bz), (-Bx, -Bz), (-Bx, Bz)]
        for a in range(4): p0, p1 = q[a], q[(a + 1) % 4]; sg = lambda p, o, yy: a3(p[0] + math.copysign(o, p[0]), yy, p[1] + math.copysign(o, p[1]) + bz); s.kati(s.dortgen([sg(p0, 0, Bh - 1.9), sg(p1, 0, Bh - 1.9), sg(p1, rb, Bh - .6), sg(p0, rb, Bh - .6)], dict(KOSE, renk=.7)), sinif='ana', kume='ust')
    mazgal(s, yp, Bh, T=.62, en=1.5, bos=.95, h0=.9, h1=2., uo=uo + 2, kume='dam')
    # köşe kulecikleri: farklı boylarda; arka sol köşede büyük kule
    n1 = bol(d, 12, 8, 6); kulecik(s, Ax - .4, -Az + .4, 2.3, 15., 31.2, n1, 7.4, isik=((.62, 19.2), (.45, 26.4))); kulecik(s, -Ax + .4, -Az + .4, 2.3, 15., 28.8, n1, 6.8, isik=((.55, 19.2), (.4, 24.))); kulecik(s, Ax - .4, Az - .4, 2.2, 17.4, 30., n1, 6.6, isik=((.1, 24.6),)); kulecik(s, -Ax + .4, Az - .4, 4.2, -2.4, 46.2, bol(d, 14, 9, 7), 12.6, isik=((.45, 12.), (.62, 18.6), (.38, 27.6), (.55, 33.6), (.7, 37.8), (.3, 42.)))
    # büyük kuleden dama uzanan darağacı: yumurta kafesi buna asılıdır, üst kat çökünce havada kalır
    tk_ = a3(-Ax + .4, 0, Az - .4); uk = a3(-6., 0, 4.6); yb_ = bir(uk - tk_); s_ = lambda t, y_: tk_ + yb_ * t + a3(0, y_, 0); Lk = np.linalg.norm(uk - tk_); kw = dict(kume='kulecik', bag=None); kirisle(s, s_(2.8, 45.2), s_(Lk + .5, 45.2), .42, .46, no=2, sinif='ana', **kw); (kirisle(s, s_(4.0, 41.6), s_(Lk - 1.4, 45.0), .30, .34, no=1, **kw), kirisle(s, s_(Lk, 45.0), s_(Lk, 44.2), .12, .12, mm=DEMIR, ust=(1, 0, 0), **kw)) if d < 2 else None
    # balkon
    if d < 2:
        F = dik((0, 13.2, -Az)); s.kati(s.kutu(F, (0, -.2, .95), (3.4, .22, 1.0), KOSE, pah=.05 if d == 0 else 0, yuz='xXyYZ', uzun=0), sinif='ana')
        for x in (-2.8, -.95, .95, 2.8): s.kati(s.prizma((F[0] + a3(x + .2, -.42, 0), np.stack([a3(0, 0, -1), a3(0, 1, 0), a3(1, 0, 0)], 1)), [(0, -1.5), (.25, -1.45), (.6, -.9), (1.0, -.65), (1.6, -.25), (1.65, 0), (0, 0)], -.4, 0, KOSE, yum=True)) if d == 0 else None
        for x in np.linspace(-3.2, 3.2, 12 if d == 0 else 3): s.kati(s.kutu(F, (x, .45, 1.8), (.09, .45, .09), KOSE, yuz='xXzZ', uzun=1))
        s.kati(s.kutu(F, (0, .95, 1.8), (3.4, .09, .15), KOSE, yuz='xXyYzZ', uzun=0)); [s.kati(s.kutu(F, (q * 3.3, .95, .95), (.12, .09, .9), KOSE, yuz='xXyY', uzun=2)) for q in (-1, 1)]
        kemer_halka(s, dik((0, 0, -Az - .02)), [(1.02, 13.3), (1.02, 15.2)] + [(1.02 * math.cos(a), 15.2 + 1.02 * math.sin(a)) for a in np.linspace(.4, math.pi - .4, 5)] + [(-1.02, 15.2), (-1.02, 13.3)], .4, .12) if d == 0 else None
    for x in (-6.3, 6.3): sancak(s, dik((x, 23.2, -Az - .02)), en=2.5, boy=10.5, kat=7)
    sancak(s, dik((0, 11.9, -Az - .25)), en=2.2, boy=5.6, kat=5) if d < 2 else None
    for q in (-1, 1): sancak(s, dik((q * 4.4, Bh - 1.6, bz - Bz - .02)), en=1.8, boy=6.6, arma=False, kume='ust')
    s.carp = [dict(t='d', x=0, z=0, hx=Ax + .5, hz=Az + .5, a=0, y0=-3, y1=Ah, zem=1), dict(t='d', x=0, z=0, hx=Ax + ro, hz=Az + ro, a=0, y0=Ah - 1.6, y1=Ah + .9), dict(t='d', x=0, z=bz, hx=Bx + .4, hz=Bz + .4, a=0, y0=Ah, y1=Bh, zem=1), dict(t='d', x=0, z=bz, hx=Bx + rb, hz=Bz + rb, a=0, y0=Bh - 1.6, y1=Bh + .05, zem=1), dict(t='d', x=0, z=-Az - .95, hx=3.4, hz=1., a=0, y0=12.6, y1=13.2, zem=1)] + [dict(t='s', x=x, z=z, r=r + .3, y0=y0, y1=h + 1.7) for x, z, r, y0, h in ((Ax - .4, -Az + .4, 2.3, 13., 31.2), (-Ax + .4, -Az + .4, 2.3, 13., 28.8), (Ax - .4, Az - .4, 2.2, 15., 30.), (-Ax + .4, Az - .4, 4.2, -3, 46.2))] + [dict(t='k', x=x, z=z, r=r + .2, y0=h + 1.6, y1=h + 1.7 + c, g=1) for x, z, r, h, c in ((Ax - .4, -Az + .4, 2.3, 31.2, 7.4), (-Ax + .4, -Az + .4, 2.3, 28.8, 6.8), (Ax - .4, Az - .4, 2.2, 30., 6.6), (-Ax + .4, Az - .4, 4.2, 46.2, 12.6))]
    s.durak = [[x, Ah + .03, -Az - .05, 0] for x in (-8, -4, 0, 4, 8)] + [[Ax + .05, Ah + .03, z, math.pi / 2] for z in (-6, 0, 6)] + [[-Ax - .05, Ah + .03, z, -math.pi / 2] for z in (-6, 0)] + [[x, Ah + .03, Az + .05, math.pi] for x in (-3, 4)] + [[-2, 13.25, -Az - 1.2, 0], [2, 13.25, -Az - 1.2, 0]]; s.balista = [[0, Bh + .03, bz, 0]]; s.ates = [[0, Bh + 1, bz, 4.], [7, 27, -8, 2.5], [-8, 27, 6, 2.5], [0, 20, -11.4, 1.6]]; s.boy_ref = 38.; s.kutuk = lambda x, y_, z: y_ < 15.5 + 2.6 * math.sin(x * .55 + 1) + 2. * math.sin(z * .6) + 1.2 * math.sin((x + z) * 1.3); s.parca = dict(duvar=22, ust=13, dam=6, doseme=4, korkuluk=5, kulecik=10, cati=7); s.bilgi = dict(can=1500, devril=[.6, -.8], ust=52, kafes=[-6., 40.4, 4.6, 0]); return s
# ==================================================================== salon ve şapel
def sivri_pencere(s, k, u, v0, en, boy, e, kume=None):
    """sivri tepeli yüksek pencere: dikdörtgen oyuğun köşelerini kapatan taş çerçeve, dikme, yatay kayıt"""
    F = k.cer(u, v0); kk = dict(kume=kume or k.kume); w = en / 2; ys = boy - en * .85; n = bol(s.d, 4, 2, 1)
    if s.d == 2 and sonuk(u, v0): return
    if s.d == 2: s.kati(s.dortgen([k.yer(u + a, v0 + b, -.32) for a, b in ((-w, 0), (w, 0), (w, boy * .92), (-w, boy * .92))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=e), **kk); return
    ic_, _ = sivri(w, ys, boy, n); P = [(w, -.02)] + ic_ + [(-w, -.02)]; kemer_halka(s, F, P, .30, .10, m=KOSE, **kk); m = dict(KOSE, renk=.9); Y = []
    for q in (-1, 1):  # köşelikler
        A = [p for p in ic_ if p[0] * q >= -1e-6]; A = A if q > 0 else A[::-1]
        for a, b in zip(A[:-1], A[1:]): Q = [F[0] + F[1] @ a3(*p, -.12) for p in ((a[0], a[1]), (q * w, a[1]), (q * w, b[1] + .02), (b[0], b[1]))]; Q = Q if q > 0 else Q[::-1]; Y.append(s._y(Q, m, s._uv(M(m), np.array([p[0] for p in ((a[0], 0), (w, 0), (w, 0), (b[0], 0))]) + 1, np.array([a[1], a[1], b[1], b[1]]) - ys, boy - ys, 0)))
    s.kati(Y, **kk); s.kati(s.kutu(F, (0, -.13, .06), (w + .34, .13, .20), dict(KOSE), pah=.03 if s.d == 0 else 0, yuz='xXyYZ', uzun=0), **kk)
    if s.d == 0:
        s.kati(s.kutu(F, (0, boy * .46, -.16), (.07, boy * .46, .10), m, yuz='xXZ', uzun=1), **kk)
        for t in (.36, .70): s.kati(s.kutu(F, (0, ys * t, -.17), (w, .06, .08), m, yuz='yYZ', uzun=0), **kk) if boy > 3 else None
def salon(d):
    s = Yapi('salon', d); hx, hz, h = 15., 6.6, 10.8; uo = .6; y = Yol(dortgen(hx, hz), pah=.12 if d == 0 else 0, ekle=bol(d, 3.7, None, None)); L = y.U[-1]; Lz, Lx = 2 * hz, 2 * hx; kn = [0, Lz, Lz + Lx, 2 * Lz + Lx]; T = 1.3; pen = [(kn[a] + Lx * t, 3.6, 1.7, 5.4, s.r.uniform(.6, 1.)) for a in (1, 3) for t in ((.1, .26, .42, .58, .74, .9) if a == 3 else (.1, .26, .42, .74, .9))]; kapi_ = (kn[1] + Lx * .58 - 1.3, kn[1] + Lx * .58 + 1.3, 0., 3.6, .7, mal('tahta', serit=(0, 2.4), renk=.7), 0); nis = ([cam(p[0], p[1], p[2], p[3], p[4], w=.42) for p in pen] + [kapi_]) if d < 2 else []; V = satir(h, bol(d, 1.2, 5.4, 99), [x for q in nis for x in q[2:4]], -2.4 if d < 2 else -1); V = np.unique(np.concatenate([V, [0.]])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25]); k = s.kabuk(y.yuz(V, lambda v: .35 if v < .1 else 0), y.yuz(V, lambda v: -T), y.U, V, dis=mal('blok', uo=uo), ic=mal('siva'), nis=nis, kapali=True, pah=y.pah, yuzluk=5, blok=1.2)
    for p in pen: sivri_pencere(s, k, *p)
    for a in (1, 3):  # payandalar ve sivri tepeler
        for t in (.02, .18, .34, .5, .66, .82, .98):
            if d == 2: continue
            F = k.cer(kn[a] + Lx * t, .05); G = (F[0] + F[1] @ a3(.45, 0, 0), np.stack([F[1][:, 2], F[1][:, 1], -F[1][:, 0]], 1)); s.kati(s.prizma(G, [(0, -2.4), (1.7, -2.4), (1.6, 4.0), (1.05, 4.9), (1.0, 8.6), (.1, 10.2), (0, 10.2)], 0, .9, mal('blok', uo=t * 9, renk=.95)), sinif='ana')
    silme(s, k, 2.4, cik=.14); silme(s, k, h - .4, cik=.2) if d == 0 else None
    if d == 0: kosetasi(s, k, kose_u(y), 0., h, h=.6)
    rh = 11.4; besik(s, hx - .5, hz, h, rh, sacak=.75, yan_s=-.1, nu=6, nv=6, cok=.18)
    for q in (-1, 1): F = dik((q * hx, h, 0), q * math.pi / 2); kalkan(s, F, 2 * hz + .2, rh + .9, .9, mal('blok', uo=3), n=3); s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .03) for a, b in ((-.7, 2.), (.7, 2.), (.7, 5.), (-.7, 5.))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=.9)); (kemer_halka(s, F, [(.7, 2.), (.7, 4.2), (.42, 4.8), (0, 5.1), (-.42, 4.8), (-.7, 4.2), (-.7, 2.)], .3, .1) if d == 0 else None); tepelik(s, (q * (hx - .3), h + rh + .8, 0), h=1.3, bayrak=False) if d < 2 else None
    for x, z in ((-9.5, 2.2), (4.5, 2.2)): baca(s, x, z, h + rh * .5, h + rh + 1.6, .62) if d < 2 else None
    if d == 0:
        for x in (-10, -3.3, 3.3, 10):  # çatı pencereleri
            for q in (-1, 1): F = dik((x, h + 2.6, q * (hz - 1.5)), 0 if q < 0 else math.pi); s.kati(s.kutu(F, (0, .9, -.6), (.6, .9, 1.4), mal('siva', renk=.8), yuz='xXZ'), kume='cati', grup='cati'); s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .82) for a, b in ((-.4, .3), (.4, .3), (.4, 1.6), (-.4, 1.6))], CAM, uv=[(0, 3.6 / 4.8), (.16, 3.6 / 4.8), (.16, 4.7 / 4.8), (0, 4.7 / 4.8)], e=.8), kume='cati', grup='cati'); s.kati(s.prizma(F, [(-.85, 1.7), (.85, 1.7), (0, 2.9)], -2.4, 1.05, mal('arduvaz'), kapak=(True, False)), kume='cati', grup='cati')
    s.kati(s.kutu(dik((-hx + Lx * .42 - .0, 0, -hz)), (0, 3.9, .25), (1.9, .25, .4), KOSE, pah=.05 if d == 0 else 0, yuz='xXyYZ'), sinif='ana') if d < 2 else None
    s.carp = [dict(t='d', x=0, z=0, hx=hx, hz=hz + .6, a=0, y0=-3, y1=h), dict(t='c', x=0, z=0, hx=hx, hz=hz + .7, a=0, y0=h - .4, y1=h + rh, g=1)]; s.ates = [[-8, h + 5, 0, 3.2], [0, h + 7, 0, 3.6], [8, h + 5, 0, 3.2], [3, 5, -7, 1.8]]; s.boy_ref = 14.; s.kutuk = lambda x, y_, z: y_ < 3. + 1.3 * math.sin(x * .8) + .9 * math.sin(z + x * 1.7) + (2.4 if abs(x) > 12.5 else 0); s.parca = dict(duvar=34, cati=16); s.bilgi = dict(can=420, devril=[0, 1]); return s
def sapel(d):
    s = Yapi('sapel', d); hx, hz, h = 8.4, 4.4, 8.4; uo = 6.2; ap = [(hx + 3.0, -2.0), (hx + 3.0, 2.0)]; y = Yol([(hx, hz)] + [(hx + 3.0, 2.0), (hx + 3.0, -2.0)] + [(hx, -hz), (-hx, -hz), (-hx, hz)], pah=.10 if d == 0 else 0, ekle=bol(d, 3.4, None, None)); L = y.U[-1]; ko = np.cumsum([0, math.hypot(3, 2.4), 4., math.hypot(3, 2.4), 2 * hx, 2 * hz]); pen = [(ko[3] + 2 * hx * t, 3., 1.1, 4.2, s.r.uniform(.7, 1.)) for t in (.14, .38, .62, .86)] + [(ko[5] + 2 * hx * t, 3., 1.1, 4.2, s.r.uniform(.7, 1.)) for t in (.14, .38, .62, .86)] + [((ko[i] + ko[i + 1]) / 2, 3., 1.1, 4.2, 1.) for i in (0, 1, 2)]; nis = [cam(p[0], p[1], p[2], p[3], p[4], w=.36) for p in pen] if d < 2 else []; V = satir(h, bol(d, 1.2, 4.2, 99), [x for q in nis for x in q[2:4]], -2.4 if d < 2 else -1); k = s.kabuk(y.yuz(V, 0), y.yuz(V, -.9), y.U, V, dis=mal('blok', uo=uo), ic=mal('siva'), nis=nis, kapali=True, pah=y.pah, yuzluk=3)
    for p in pen: sivri_pencere(s, k, *p)
    if d < 2:
        for a, z in ((ko[3], 1), (ko[5], 1)):
            for t in (.02, .26, .5, .74, .98): F = k.cer(a + 2 * hx * t, .05); G = (F[0] + F[1] @ a3(.32, 0, 0), np.stack([F[1][:, 2], F[1][:, 1], -F[1][:, 0]], 1)); s.kati(s.prizma(G, [(0, -2.4), (1.2, -2.4), (1.1, 3.4), (.7, 4.2), (.65, 6.6), (0, 7.8)], 0, .64, mal('blok', uo=t * 7, renk=.95)), sinif='ana')
    silme(s, k, 1.8, cik=.12); rh = 8.6; besik(s, hx, hz, h, rh, sacak=.5, yan_s=.05, nu=4, nv=5, cok=.10); F = dik((-hx, h, 0), -math.pi / 2); kalkan(s, F, 2 * hz + .1, rh + .6, .8, mal('blok', uo=3), n=3); F2 = dik((hx, h, 0), math.pi / 2); kalkan(s, F2, 2 * hz + .1, rh + .4, .6, mal('blok', uo=5), n=3)
    ah = 5.2  # apsis çatısı
    q = [a3(hx, h, hz + .4), a3(hx + 3.5, h, 2.2), a3(hx + 3.5, h, -2.2), a3(hx, h, -hz - .4)]; tp = a3(hx - .1, h + ah, 0); m = mal('arduvaz')
    for a, b in zip(q[:-1], q[1:]): w = np.linalg.norm(b - a); hh = np.linalg.norm(tp - (a + b) / 2); s.kati([s._y([a, b, tp, tp], m, np.array([[0, 0], [w, 0], [w / 2, hh], [w / 2, hh]]) / 6.)], kume='cati', grup='cati', sinif='ana')
    # çan kulesi
    tw = 2.0; cx, cz = -hx - .6, 0.; hh = 18.; yt = Yol(dortgen(tw, tw, cx, cz), pah=.08 if d == 0 else 0); Lt = yt.U[-1]; ac = [(Lt * (i + .5) / 4 - .5, Lt * (i + .5) / 4 + .5, 14.4, 16.8) for i in range(4)]; Vt = satir(hh, bol(d, 1.2, 6, 99), [14.4, 16.8], -2.4 if d < 2 else -1); kt = s.kabuk(yt.yuz(Vt, 0), yt.yuz(Vt, -.6), yt.U, Vt, dis=mal('blok', uo=2.2), nis=[(a, b, c, e, .55, KARA, 0) for a, b, c, e in ac] if d < 2 else [], kapali=True, pah=yt.pah, kume='can'); [silme(s, kt, v, cik=.12) for v in (9., 13.8, 17.6)]; piramit(s, tw, tw, hh, 9.6, sacak=.3, nv=4, cx=cx, cz=cz, kume='can'); tepelik(s, (cx, hh + 9.4, cz), h=1.8, bayrak=False)
    if d < 2: F = dik((cx - tw, 0, 0), -math.pi / 2); kemer_halka(s, F, [(.9, 0), (.9, 2.2), (.5, 3.0), (0, 3.4), (-.5, 3.0), (-.9, 2.2), (-.9, 0)], .4, .15); s.kati(s.prizma(F, [(-.9, 0), (.9, 0), (.9, 2.2), (.5, 3.), (0, 3.4), (-.5, 3.), (-.9, 2.2)], -.1, .03, mal('tahta', dik=True, renk=.7), kapak=(True, False), yan=False))
    s.carp = [dict(t='d', x=1., z=0, hx=hx + 1.4, hz=hz + .4, a=0, y0=-3, y1=h), dict(t='c', x=0, z=0, hx=hx, hz=hz + .5, a=0, y0=h - .3, y1=h + rh, g=1), dict(t='d', x=cx, z=0, hx=tw + .1, hz=tw + .1, a=0, y0=-3, y1=hh), dict(t='k', x=cx, z=0, r=tw * 1.25, y0=hh, y1=hh + 9.6, g=1)]; s.ates = [[-3, h + 4, 0, 2.6], [3, h + 4, 0, 2.6], [cx, 15.5, 0, 1.4]]; s.boy_ref = 14.; s.kutuk = lambda x, y_, z: y_ < 2.4 + 1.1 * math.sin(x * .9) + .8 * math.sin(z * 1.1 + x) + (2.5 if x < -9 else 0); s.parca = dict(duvar=22, cati=10, can=12); s.bilgi = dict(can=260, devril=[-1, 0]); return s

# ==================================================================== ahşap karkas evler
def ev_duvar(s, hx, hz, y0, y1, uo, pen=(), kapi_=None, T=.24, capraz=True, renk=1., tumu=True, kat=1, cx=0, cz=0):
    """sıvalı karkas kat: sıva duvar + meşe dikme, taban, başlık, çapraz. pen: [(yüz 0 sağ 1 ön 2 sol 3 arka, t, y, en, boy, e)]"""
    d = s.d; y = Yol(dortgen(hx, hz, cx, cz)); L = y.U[-1]; en = [2 * hz, 2 * hx, 2 * hz, 2 * hx]; kn = [0, en[0], en[0] + en[1], 2 * en[0] + en[1]]; P = [(kn[a] + en[a] * t, v, w, b, e) for a, t, v, w, b, e in pen]; nis = [cam(p[0], p[1], p[2], p[3], p[4], w=.12) for p in P] if d < 2 else []
    if kapi_: a, t, w, b = kapi_; nis += [(kn[a] + en[a] * t - w / 2, kn[a] + en[a] * t + w / 2, 0., b, .12, mal('tahta', dik=True, serit=None, renk=1.15), 0)] if d < 2 else []
    h = y1 - y0; V = satir(h, bol(d, 1.4, 9, 99), [x for q in nis for x in q[2:4]]) ; k = s.kabuk(y.yuz(V, 0, y0), y.yuz(V, -T, y0), y.U, V, dis=mal('siva', uo=uo, renk=renk), ic=mal('siva', renk=.8), kesik=mal('siva', renk=.7), nis=nis, kapali=True, blok=1.5, en_az=.25)
    for p in P:
        F = k.cer(p[0], p[1])
        if d == 2 and sonuk(*p[:2]): continue
        if d == 2: s.kati(s.dortgen([k.yer(p[0] + a, p[1] + b, -.28) for a, b in ((-p[2] / 2, 0), (p[2] / 2, 0), (p[2] / 2, p[3]), (-p[2] / 2, p[3]))], CAM, uv=[(0, 3.55 / 4.8), (.17, 3.55 / 4.8), (.17, 4.6 / 4.8), (0, 4.6 / 4.8)], e=p[4])); continue
        kirisle(s, F[0] + F[1] @ a3(-p[2] / 2 - .1, -.05, .03), F[0] + F[1] @ a3(p[2] / 2 + .1, -.05, .03), .12, .12, no=1, yuz='yYZz')
        if d == 0:
            kirisle(s, F[0] + F[1] @ a3(-p[2] / 2 - .1, p[3] + .05, .02), F[0] + F[1] @ a3(p[2] / 2 + .1, p[3] + .05, .02), .10, .12, no=1, yuz='yYZz'); [kirisle(s, F[0] + F[1] @ a3(q * p[2] / 2, 0, .02), F[0] + F[1] @ a3(q * p[2] / 2, p[3], .02), .10, .10, no=2, yuz='yYZz') for q in (-1, 1)]
            if (p[0] * 3.7) % 1 < .6:  # kepenk
                for q in (-1, 1): G = don(git(F, q * (p[2] / 2 + .06), p[3] / 2, .05), 1, q * -.35); s.kati(s.kutu(G, (q * .25, 0, 0), (.24, p[3] / 2, .025), mal('tahta', serit=(.24 * int(s.r.integers(0, 8)), .48), renk=.75), yuz='xXzZ', uzun=1))
    if tumu and d < 2:
        w = .22; c = .05; e = .02
        for a in range(4):
            u0, u1 = kn[a], kn[a] + en[a]; n = max(2, int(round(en[a] / bol(d, 1.7, 3.4, 9)))); X = np.linspace(u0 + .1, u1 - .1, n + 1); Fz = lambda u, v: k.yer(min(max(u, u0 + .001), u1 - .001), min(max(v, 0), h - .001), -.02); nn = k.cer((u0 + u1) / 2, h / 2)[1][:, 2]
            for v in (.10, h - .10) + ((h * .5,) if d == 0 else ()): kirisle(s, Fz(u0, v) , Fz(u1, v), w * .8, w, no=int(a + v * 3) % 6, yuz='xXyYZz' if d == 0 else 'Zz', ust=(0, 1, 0))
            for x in X[(0 if d == 0 else 0):]:
                if any(abs(x - p[0]) < p[2] / 2 + .08 for p in P) or (kapi_ and a == kapi_[0] and abs(x - kn[a] - en[a] * kapi_[1]) < kapi_[2] / 2): continue
                kirisle(s, Fz(x, .15), Fz(x, h - .15), w * .8, w, no=int(x * 5) % 6, yuz='yYzZ' if d == 0 else 'Zz', ust=nn if False else (0, 0, 1) if abs(nn[2]) < .5 else (1, 0, 0))
            if capraz and d == 0:
                for i in (0, n - 1):
                    if any(X[i] < p[0] + p[2] / 2 and X[i + 1] > p[0] - p[2] / 2 for p in P): continue
                    kirisle(s, Fz(X[i] + .1, .2 if i else h - .2), Fz(X[i + 1] - .1, h - .2 if i else .2), w * .6, w * .8, no=4, yuz='yYzZ', ust=(0, 1, 0))
    return k
def taban(s, hx, hz, h, uo, kapi_=None, T=.5, cx=0, cz=0, mm='moloz', pen=()):  # moloz taş zemin kat
    d = s.d; y = Yol(dortgen(hx, hz, cx, cz), pah=.07 if d == 0 else 0); en = [2 * hz, 2 * hx, 2 * hz, 2 * hx]; kn = [0, en[0], en[0] + en[1], 2 * en[0] + en[1]]; nis = []
    if kapi_ and d < 2: a, t, w, b = kapi_; nis = [(kn[a] + en[a] * t - w / 2, kn[a] + en[a] * t + w / 2, 0., b, .16, mal('tahta', dik=True, renk=1.15), 0)]
    P = [(kn[a] + en[a] * t, v, w, b, e) for a, t, v, w, b, e in pen]; nis += [cam(*p[:5], w=.25) for p in P] if d < 2 else []; V = satir(h, bol(d, .9, 9, 99), [x for q in nis for x in q[2:4]], -1.8 if d < 2 else -1); V = np.unique(np.concatenate([V, [0.]])); k = s.kabuk(y.yuz(V, lambda v: .06 if v < .1 else 0), y.yuz(V, lambda v: -T), y.U, V, dis=mal(mm, uo=uo), ust=mal(mm), nis=nis, kapali=True, pah=y.pah, blok=1.)
    if kapi_ and d < 2: a, t, w, b = kapi_; F = k.cer(kn[a] + en[a] * t, .05); s.kati(s.kutu(F, (0, b + .1, .02), (w / 2 + .3, .16, .10), KIRIS(2), yuz='xXyYZ', uzun=0)); [s.kati(s.kutu(F, (q * (w / 2 + .09), b / 2, .02), (.09, b / 2, .07), KIRIS(3), yuz='xXZ', uzun=1)) for q in (-1, 1)]; s.kati(s.kutu(F, (0, -.05, .45), (w / 2 + .3, .12, .45), DOSEME, yuz='xXYZ')) if d == 0 else None
    for p in P: pencere(s, k, *p[:4], cita=False) if d < 2 else None
    return k
def ev_kalkan(s, hx, hz, y, h, uo, yanlar=(-1, 1), renk=1., pen=True, x_ek=0.):  # çatı altı üçgenleri, karkaslı
    for q in yanlar:
        F = dik((q * (hx + x_ek), y, 0), q * math.pi / 2); kalkan(s, F, 2 * hz, h, .2, mal('siva', uo=uo + q, renk=renk), n=2)
        if s.d == 0: W = lambda x, v: F[0] + F[1] @ a3(x, v, .02); kirisle(s, W(-hz + .05, .1), W(hz - .05, .1), .16, .2, no=1, yuz='yYZz'); kirisle(s, W(0, .1), W(0, h - .25), .16, .2, no=3, yuz='yYZz', ust=(0, 0, 1)); [kirisle(s, W(c * hz * .5, .1), W(c * hz * .5, h * .5 - .15), .14, .16, no=4, yuz='yYZz', ust=(0, 0, 1)) for c in (-1, 1)]; kirisle(s, W(-hz * .55, h * .45), W(hz * .55, h * .45), .14, .16, no=2, yuz='yYZz')
        if pen and s.d < 2: s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .035) for a, b in ((.18, h * .16), (.78, h * .16), (.78, h * .16 + .75), (.18, h * .16 + .75))], CAM, uv=[(0, 3.6 / 4.8), (.12, 3.6 / 4.8), (.12, 4.4 / 4.8), (0, 4.4 / 4.8)], e=.8))
def mertek(s, hx, hz, y, h, sacak, yan_s, mm):  # saçaktan görünen mertek uçları ve kalkan pervazı
    if s.d: return
    e = h / hz
    for q in (-1, 1):
        for x in np.arange(-hx + .4, hx, 1.15): kirisle(s, (x, y + .25 * e - .2, q * (hz - .25)), (x, y - (sacak - .05) * e - .2, q * (hz + sacak - .05)), .13, .15, no=int(x * 3) % 6, yuz='XyzZ', kume='cati', grup='cati')
        for c in (-1, 1): X = c * (hx + yan_s + .02); kirisle(s, (X, y - sacak * e - .12, q * (hz + sacak)), (X, y + h - .06, q * .02), .06, .26, no=1, yuz='yYzZ', kume='cati', grup='cati')
def ev(ad, d, hx, hz, tas, kat, h, mm, tasma=.0, tohum=0, bacali=True, kir=.02, can=60, ek=None):
    """ev: tas m taş zemin, kat m karkas kat, h çatı yüksekliği, mm çatı örtüsü"""
    s = Yapi(ad, d, tohum=tohum); uo = tohum * 1.7; r = s.r; taban(s, hx, hz, tas, uo, kapi_=(1, .36, 1.1, 2.1) if tas > 2.2 else None, pen=[(1, .75, .95, .7, .85, .8), (3, .4, .95, .7, .85, .6)] if tas > 2.2 else ()); X, Z = hx + tasma, hz + tasma
    if tasma and d == 0:
        for q in (-1, 1): [kirisle(s, (x, tas + .02, q * (hz - .3)), (x, tas + .02, q * (Z + .02)), .18, .2, no=int(x * 2) % 6, yuz='xXyYzZ') for x in np.arange(-X + .5, X, 1.3)]
    if kat: ev_duvar(s, X, Z, tas + (.1 if tasma else 0), tas + kat, uo, pen=[(1, .22, .8, .8, 1.0, r.uniform(.5, 1.)), (1, .62, .8, .8, 1.0, r.uniform(.5, 1.)), (1, .86, .8, .7, 1.0, .5), (3, .3, .8, .8, 1.0, .7), (3, .7, .8, .8, 1.0, .5), (0, .5, .8, .8, 1.0, .9), (2, .5, .8, .8, 1.0, .7)] if kat > 1.6 else (), kapi_=(1, .4, 1.1, 2.0) if tas <= 2.2 else None, renk=r.uniform(.86, 1.05))
    y = tas + kat; ev_kalkan(s, X, Z, y, h, uo); sz = .85 if mm == 'saz' else .6; besik(s, X, Z, y, h, sacak=sz, yan_s=.5, kal=.42 if mm == 'saz' else .18, mm=mm, nu=max(3, int(X * .8)), nv=5 if mm != 'saz' else 4, cok=.16 + .1 * r.random(), kir=kir if mm != 'saz' else .05); mertek(s, X, Z, y, h, sz, .5, mm)
    if bacali: baca(s, X * .45, Z * .28, y * .5 if d == 0 else y + h * .4, y + h + 1.1, .42)
    if ek: ek(s, X, Z, y)
    s.carp = [dict(t='d', x=0, z=0, hx=X + .1, hz=Z + .1, a=0, y0=-2, y1=round(y, 2)), dict(t='c', x=0, z=0, hx=X + .4, hz=Z + .5, a=0, y0=round(y - .3, 2), y1=round(y + h, 2))]; s.ates = [[0, round(y + h * .6, 2), 0, 2.4], [-X * .6, round(y + h * .4, 2), -Z * .4, 1.8], [X * .6, round(y + h * .3, 2), Z * .4, 1.8], [-X * .3, 1.6, -Z - .2, 1.2]]; s.boy_ref = y + h; s.kutuk = lambda x, y_, z: y_ < min(tas * .8, 1.5) + .7 * math.sin(x * 1.4 + uo) + .5 * math.sin(z * 1.9); s.parca = dict(duvar=22, cati=14); s.bilgi = dict(can=can, madde='ahsap', devril=[0, 1]); return s
def _ev1(s, X, Z, y):  # yanda sundurma
    if s.d < 2: egik(s, (-X - .1 + (2 * X + .2) * .55, 2.0, Z + 2.1), (1, 0, 0), (0, .55, -1), X * .9, 2.5, .14, 'padavra', nu=2, nv=2, cok=.04); [kirisle(s, (x, 0, Z + 1.9), (x, 2.0, Z + 1.9), .16, .16, no=2, ust=(0, 0, 1)) for x in (X * .15, X * .98)]
def _ev3(s, X, Z, y):  # dış merdiven
    if s.d == 0:
        for i in range(8): s.kati(s.kutu(dik(), (X + .55, .14 + i * .3, -Z + .5 + i * .32), (.5, .05, .18), TAHTA, yuz='xXyYzZ', uzun=0))
        [kirisle(s, (X + .12 + q * .86, .0, -Z + .3), (X + .12 + q * .86, 2.5, -Z + 3.0), .08, .24, no=3) for q in (0, 1)]
def ahir(d):
    s = Yapi('ahir', d); hx, hz, h = 8.0, 3.8, 3.2; uo = 2.; y = Yol([(hx, -hz + .4), (hx, hz)][::-1] + [], kapali=False); T = .5
    p = Yol([(-hx, -hz), (-hx, hz), (hx, hz), (hx, -hz)], kapali=False, pah=.06 if d == 0 else 0, ekle=bol(d, 4, None, None)); V = np.unique(np.concatenate([satir(h, bol(d, .9, 9, 99), (), -1.6 if d < 2 else -1), [0.]])); s.kabuk(p.yuz(V, 0), p.yuz(V, -T), p.U, V, dis=mal('moloz', uo=uo), ic_gor=True, pah=p.pah, ust=mal('moloz'), blok=1.1)
    for x in np.linspace(-hx + .2, hx - .2, bol(d, 6, 4, 2)): kirisle(s, (x, 0, -hz + .1), (x, h, -hz + .1), .26, .26, no=int(x) % 6, ust=(0, 0, 1), sinif='ana'); (([kirisle(s, (x, h - .8, -hz + .1), (x + q * .7, h - .1, -hz + .1), .14, .16, no=2) for q in (-1, 1)]) if d == 0 else None)
    kirisle(s, (-hx, h + .02, -hz + .1), (hx, h + .02, -hz + .1), .26, .3, no=1, sinif='ana')
    if d == 0:
        for x in np.linspace(-hx + .2, hx - .2, 6)[1:-1]: s.kati(s.kutu(dik(), (x, .7, .2), (.05, .7, 3.2), mal('tahta', serit=(0, 1.4), renk=.85), yuz='xXYz', uzun=2))
        kirisle(s, (-hx + .4, .9, 2.6), (hx - .4, .9, 2.6), .5, .4, no=4); s.kati(s.kutu(dik(), (5.4, .5, 1.6), (1.3, .5, 1.1), mal('saz'), yuz='xXYz')); [kirisle(s, (x, h + .1, -hz), (x, h + .1, hz), .2, .24, no=3) for x in (-5, 0, 5)]
    rh = 4.4; ev_kalkan(s, hx, hz, h, rh, uo, pen=False, renk=.85); besik(s, hx, hz, h, rh, sacak=.9, yan_s=.5, kal=.42, mm='saz', nu=6, nv=4, cok=.3, kir=.05); mertek(s, hx, hz, h, rh, .9, .5, 'saz'); s.carp = [dict(t='d', x=0, z=0, hx=hx + .1, hz=hz + .1, a=0, y0=-2, y1=h), dict(t='c', x=0, z=0, hx=hx + .4, hz=hz + .6, a=0, y0=h - .3, y1=h + rh)]; s.ates = [[-4, h + 2.4, 0, 2.6], [1, h + 3, 0, 2.8], [5, h + 2, 1, 2.6], [5, 1.4, 1, 1.6]]; s.boy_ref = 7.; s.kutuk = lambda x, y_, z: y_ < 1.1 + .6 * math.sin(x * 1.1) + .4 * math.sin(z * 2); s.parca = dict(duvar=18, cati=16); s.bilgi = dict(can=60, madde='ahsap', devril=[0, 1], dumansiz=0); return s
# ==================================================================== değirmen, gözcü kulesi
def degirmen(d):
    s = Yapi('degirmen', d); n = bol(d, 14, 9, 7); r0, r1, h = 4.4, 3.2, 10.8; P = halka(1., n); y = Yol([(x * r0, z * r0) for x, z in P]); L = y.U[-1]; f = lambda v: (r1 - r0) * max(v, 0) / h; pen = [(L * u, v, .7, 1.2, e) for u, v, e in ((.5, 4.8, .9), (.27, 6.6, .7), (.77, 6.6, .6), (.5, 8.4, .8), (.02, 4.8, .5))]; nis = ([cam(*p) for p in pen] + [(L * .5 - .6, L * .5 + .6, 0., 2.4, .3, mal('tahta', dik=True, renk=1.1), 0)]) if d < 2 else []; V = satir(h, bol(d, 1.2, 6, 99), [x for q in nis for x in q[2:4]], -2.4 if d < 2 else -1); V = np.unique(np.concatenate([V, [0.]])); k = s.kabuk(y.yuz(V, f), y.yuz(V, lambda v: f(v) - .9), y.U, V, dis=mal('moloz', uo=3, us=tam_tur(L, 'moloz')), nis=nis, kapali=True, yuzluk=3)
    for p in pen: pencere(s, k, *p[:4], cita=False) if d < 2 else None
    if d < 2: F = k.cer(L * .5, .05); kemer_halka(s, F, [(.6, 0), (.6, 2.0), (.42, 2.42), (0, 2.6), (-.42, 2.42), (-.6, 2.0), (-.6, 0)], .3, .1)
    s.kati(s.cevir(dik(), [(r1 + .05, h - .15), (r1 + .75, h + .1), (r1 + .75, h + .3)] if d < 2 else [(r1, h), (r1 + .75, h + .3)], n, mal('tahta', serit=(0, .48), renk=.8), yum=False, don_=-math.pi / n), kume='cati'); kulah(s, r1 + .2, h + .5, 4.6, n, mm='padavra', sacak=.6, grup='cati'); zk = -r1 - 1.35; hk = h + 1.3
    if d < 2: kirisle(s, (0, hk - .1, 1.), (0, hk + .12, zk - .3), .5, .5, no=2, kume='cati', grup='cati'); s.kati(s.kutu(dik((0, hk - .1, -r1 + .4)), (0, .2, 0), (1.0, 1.2, 1.0), mal('tahta', dik=True, renk=.85), yuz='xXYZ'), kume='cati', grup='cati')
    # kanatlar: -Z yüzünde, (0, hk) çevresinde döner
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; F = don(dik((0, hk, zk)), 2, a); R = 8.2; kw = dict(kume='kanat%d' % i, grup='doner', bag=('kanat', i)); kirisle(s, F[0], F[0] + F[1] @ a3(0, R, 0), .22, .26, no=i, ust=F[1][:, 2], **kw)
        for q in ((1,) if d < 2 else (1,)):
            nb_ = bol(d, 9, 1, 1); b0, b1, en = 1.4, R - .1, 1.5
            if d == 0:
                for j in range(nb_ + 1): yj = b0 + (b1 - b0) * j / nb_; kirisle(s, F[0] + F[1] @ a3(-.25, yj, .02), F[0] + F[1] @ a3(en, yj, .06 + .10), .05, .07, no=j % 6, yuz='XyYzZ', ust=F[1][:, 2], **kw)
                kirisle(s, F[0] + F[1] @ a3(en, b0, .16), F[0] + F[1] @ a3(en, b1, .16), .05, .08, no=2, ust=F[1][:, 2], **kw)
            for yz in (1, -1): Q = [F[0] + F[1] @ a3(x, y_, .05 + .08 * x / en + .02 * yz) for x, y_ in ((.12, b0), (en, b0), (en, b1), (.12, b1))]; uv = np.array([[0, 1.25], [1.4, 1.25], [1.4, 1.25 + 1.1], [0, 1.25 + 1.1]]) / 4.8; Q, uv = (Q, uv) if yz > 0 else (Q[::-1], uv[::-1]); s.kati([s._y(Q, mal('demir', renk=.8), uv)], **kw, sinif='ana')
    s.kati(s.kutu(dik((0, hk, zk)), (0, 0, 0), (.34, .34, .3), DEMIR, yuz='xXyYZz'), kume='kanat', grup='doner', bag=('kanat', 0)); s.bilgi = dict(can=110, eksen=[0, hk], devril=[0, -1], madde='ahsap'); s.carp = [dict(t='s', x=0, z=0, r=r0 - .1, y0=-2, y1=h * .6), dict(t='s', x=0, z=0, r=r1 + .5, y0=h * .6, y1=h + .5), dict(t='k', x=0, z=0, r=r1 + .8, y0=h + .3, y1=h + 5.1, g=1)]; s.ates = [[0, h + 2, 0, 2.6], [0, hk, zk, 1.6], [0, 6, -4, 1.2]]; s.boy_ref = 14.; s.kutuk = kutuk_yuvarlak(s, 2.6, 4); s.parca = dict(duvar=24, cati=10); return s
def gozcu(d):
    """gözcü kulesi: moloz taş gövde, üstünde çıkma ahşap kat, açık balista sahanlığı, köşede işaret ateşi sepeti. Sahanlık 26 m"""
    s = Yapi('gozcu', d); hx, h = 3.7, 15.6; uo = 1.1; y = Yol(dortgen(hx, hx), pah=.1 if d == 0 else 0, ekle=bol(d, 3.7, None, None)); f = lambda v: .9 * max(0, 1 - v / 5.) ** 1.3 - .012 * max(v, 0); L = y.U[-1]; pen = [(L * (.125 + .25 * a), v, .6, 1.2, e) for a, v, e in ((1, 9.6, .9), (0, 7.2, .6), (2, 8.4, .8), (3, 10.8, .7))]; nis = ([cam(*p) for p in pen] + [(L * .375 - .65, L * .375 + .65, 0., 2.4, .35, mal('tahta', dik=True, renk=1.1), 0)] + [(L * (.125 + .25 * a) - .12, L * (.125 + .25 * a) + .12, v, v + 1.2, .8, KARA, 0) for a, v in ((1, 5.4), (3, 4.8), (0, 12.), (2, 12.6))]) if d < 2 else []; V = satir(h, bol(d, 1.2, 6, 99), [x for q in nis for x in q[2:4]], -3. if d < 2 else -1.5); V = np.unique(np.concatenate([V, bol(d, [0., 2.4, 4.8], [0., 4.8], [4.8])])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25]); k = s.kabuk(y.yuz(V, f), y.yuz(V, lambda v: -1.1), y.U, V, dis=mal('moloz', uo=uo), nis=nis, kapali=True, pah=y.pah, yuzluk=5)
    for p in pen: pencere(s, k, *p[:4], cita=False) if d < 2 else None
    if d == 0: kosetasi(s, k, kose_u(y), 0., h - .6, h=.6); F = k.cer(L * .375, .05); kemer_halka(s, F, [(.65, 0), (.65, 2.0), (.45, 2.45), (0, 2.65), (-.45, 2.45), (-.65, 2.0), (-.65, 0)], .3, .1)
    # ahşap üst kat (15,6 - 26)
    bx = 4.7; y1 = h; y2 = 25.8; kw = dict(kume='ust')
    for q in (-1, 1):
        for t in ((-3.2, -1.1, 1.1, 3.2) if d == 0 else (-3.2, 3.2)): kirisle(s, (t, y1 + .12, q * 2.6), (t, y1 + .12, q * (bx + .3)), .28, .32, no=1, **kw); kirisle(s, (q * 2.6, y1 + .12, t), (q * (bx + .3), y1 + .12, t), .28, .32, no=2, **kw); ([kirisle(s, (t, y1 - 1.7, q * (hx - .05)), (t, y1 - .05, q * (bx - .1)), .2, .22, no=3, **kw), kirisle(s, (q * (hx - .05), y1 - 1.7, t), (q * (bx - .1), y1 - .05, t), .2, .22, no=3, **kw)] if d == 0 else None)
    yb = Yol(dortgen(bx, bx), ekle=bol(d, 2.35, None, None)); H = y2 - y1 - .3; Vb = [0, 1.2, 2.4, 3.6, 4.6] if d == 0 else [0, 4.6]; Lb = yb.U[-1]; pb = [(Lb * (.125 + .25 * a) + q, 2.4, .8, 1.2, e) for a in range(4) for q, e in ((-2., .8), (2., .5))]; kb = s.kabuk(yb.yuz(Vb, 0, y1 + .3), yb.yuz(Vb, -.14, y1 + .3), yb.U, Vb, dis=mal('tahta', serit=(0, 2.4), dik=True), ic=mal('tahta', serit=(0, 2.4), dik=True), kesik=TAHTA, kapali=True, nis=[cam(*p, w=.08) for p in pb] if d == 0 else [], kume='ust', blok=2.35, alt_gor=True)
    for a in range(4):  # köşe dikmeleri ve kuşaklar
        sx, sz = [(1, 1), (1, -1), (-1, -1), (-1, 1)][a]; kirisle(s, (sx * bx, y1 + .1, sz * bx), (sx * (bx - .35), y2, sz * (bx - .35)), .34, .34, no=a, ust=(0, 0, 1), sinif='ana', **kw)
    yk = y1 + 4.9  # ahşap kat bitti: açık karkas ve sahanlık
    for a in range(4):
        F = dik((0, 0, 0), a * math.pi / 2); W = lambda x, v, z: F[0] + F[1] @ a3(x, v, z)
        for v, e, b in ((yk + .05, bx + .1, .3), (y2 - .15, bx - .1, .34)): kirisle(s, W(-e, v, e), W(e, v, e), .28, b, no=a, **kw)
        if d == 0: kirisle(s, W(-bx + .1, yk + .3, bx - .1), W(bx - .5, y2 - .4, bx - .3), .2, .22, no=4, **kw); kirisle(s, W(bx - .1, yk + .3, bx - .14), W(-bx + .5, y2 - .4, bx - .34), .2, .22, no=5, **kw); [kirisle(s, W(t, yk + .2, bx - .1), W(t, y2 - .2, bx - .28), .2, .2, no=3, ust=F[1][:, 2], **kw) for t in (-1.55, 1.55)]
    e = bx + .55; s.kati(s.kutu(dik((0, y2 + .08, 0)), (0, 0, 0), (e, .10, e), mal('tahta', renk=.95), yuz='xXyYzZ', uzun=0), sinif='ana', kume='dam', bag=None)
    yp = Yol(dortgen(e - .05, e - .05), ekle=bol(d, 2.6, None, None)); Vp = [0, 1.25]; Lp = yp.U[-1]; s.kabuk(yp.yuz(Vp, 0, y2 + .18), yp.yuz(Vp, -.10, y2 + .18), yp.U, Vp, dis=mal('tahta', serit=(0, 2.4), dik=True, renk=.9), ic=mal('tahta', serit=(0, 2.4), dik=True), kesik=TAHTA, kapali=True, ic_gor=d < 2, kume='dam', blok=1.6)
    for a in range(4):
        F = dik((0, 0, 0), a * math.pi / 2); W = lambda x, v, z: F[0] + F[1] @ a3(x, v, z); kirisle(s, W(-e, y2 + 1.5, e), W(e, y2 + 1.5, e), .16, .14, no=a, kume='dam') if d < 2 else None
        if d == 0: [kirisle(s, W(t, y2 + .1, e + .02), W(t, y2 + 1.55, e + .02), .15, .15, no=2, ust=F[1][:, 2], kume='dam') for t in (-3.5, -1.2, 1.2, 3.5)]
    # işaret ateşi sepeti
    if d < 2: p = a3(3.9, y2 + .2, 3.9); s.kati(s.boru([p, p + a3(0, 2.2, 0)], .08, DEMIR, 5), kume='dam'); s.kati(s.cevir(dik(p + a3(0, 2.1, 0)), [(.12, 0), (.5, .35), (.62, .75)], bol(d, 9, 6, 4), KUSAK, yum=False), kume='dam'); s.kati(s.cevir(dik(p + a3(0, 2.1, 0)), [(.58, .74), (.10, .16)], bol(d, 9, 6, 4), dict(KUSAK, renk=.3), yum=False), kume='dam')
    sancak(s, dik((0, y1 + 4.4, -bx - .06)), en=1.7, boy=4.4, kume='ust'); tp = a3(-3.9, y2, 3.9); s.kati(s.boru([tp, tp + a3(0, 6.5, 0)], .07, KIRIS(1), bol(d, 6, 4, 3)), kume='dam', grup='sancak'); flama(s, tp + a3(0, 6.4, 0), boy=3.4, en=1.3, f=.9, grup='sancak')
    s.carp = [dict(t='d', x=0, z=0, hx=hx + .3, hz=hx + .3, a=0, y0=-3, y1=h), dict(t='d', x=0, z=0, hx=bx + .1, hz=bx + .1, a=0, y0=h - .1, y1=y2 + .2, zem=1), dict(t='d', x=0, z=-e, hx=e, hz=.15, a=0, y0=y2, y1=y2 + 1.5), dict(t='d', x=0, z=e, hx=e, hz=.15, a=0, y0=y2, y1=y2 + 1.5), dict(t='d', x=e, z=0, hx=.15, hz=e, a=0, y0=y2, y1=y2 + 1.5), dict(t='d', x=-e, z=0, hx=.15, hz=e, a=0, y0=y2, y1=y2 + 1.5)]; yy = round(y2 + .19, 2); s.durak = [[round(x, 2), yy, round(z, 2), round(a, 2)] for x, z, a in ((-3.2, -4.1, -.3), (3.2, -4.1, .3), (4.1, -1, 1.57), (-4.1, 0, -1.57), (0, 4.1, 3.14), (-2.6, 3.8, 3.5))]; s.balista = [[0, yy, 0, 0]]; s.ates = [[0, y2 + 1, 0, 2.8], [0, y1 + 3, -4.4, 2.2], [3, y2 - 2.5, 3, 2.], [-3, y2 - 2.5, -3, 2.]]; s.boy_ref = 26.; s.kutuk = kutuk_yuvarlak(s, 4.6, 3.5); s.parca = dict(duvar=26, ust=20, dam=9); s.bilgi = dict(can=250, isaret=[3.9, round(y2 + 2.9, 2), 3.9, .6], devril=[1, 0], ust=26, yanici=1); return s
# ==================================================================== köprü, iskele, çit, çadır, harabe, teras, küçük işler
def kopru(d, L=20., ad='kopru', su=4.5):
    """taş köprü gözü: yol kotu y = 0, aşağıda sivri kemer; uçları ayak ortası. Boyu X ekseninde, su yüzeyi yaklaşık -su"""
    s = Yapi(ad, d); W = 4.6; hw = L / 2 - 2.2; ys, yt = -su - .6, -1.35; ic_, gen = sivri(hw, ys, yt, bol(d, 6, 4, 2)); alt = -su - 7.; R = np.unique(np.concatenate([satir(0., None, (), alt), [ys, yt], np.linspace(ys, yt, bol(d, 7, 3, 2)), [alt + 3.5]])); R = np.array([v for i, v in enumerate(R) if i == 0 or v - R[i - 1] > .2]); del_ = []
    for a, b in zip(R[:-1], R[1:]):
        g = gen((a + b) / 2)
        if g > .05: del_.append((L / 2 - g - .12, L / 2 + g + .12, a, b))
    for z, q in ((-W, 1), (W, -1)):
        y = Yol([(L / 2, z), (-L / 2, z)] if q > 0 else [(-L / 2, z), (L / 2, z)], kapali=False, ekle=bol(d, 3.4, None, None)); k = s.kabuk(y.yuz(R, 0), y.yuz(R, -W + .02), y.U, R, dis=mal('moloz', uo=2 + q), ust=DOSEME, delik=del_, uc=(False, False), blok=1.2, ust_gor=True, yuzluk=2); F = dik((0, 0, z), 0 if q > 0 else math.pi); PP = [(ic_[0][0], ys - 1.5)] + ic_ + [(ic_[-1][0], ys - 1.5)]; kemer_halka(s, F, PP, .75, .10 if d < 2 else .02, sinif='ana')
        yk = Yol([(L / 2, z * 1.0), (-L / 2, z)] if q > 0 else [(-L / 2, z), (L / 2, z)], kapali=False); Vk = [0, .5, 1.05] if d == 0 else [0, 1.05]; s.kabuk(yk.yuz(Vk, .18), yk.yuz(Vk, -.32), yk.U, Vk, dis=mal('blok', uo=4 * q + 5), ust=KAPAK, ic_gor=d < 2, alt_gor=d == 0, kume='korkuluk', blok=2.); silme(s, k, -.05 + 0, h=.3, cik=.14) if False else None
        for x in (-L / 2, L / 2):  # selyaran
            G = dik((x, 0, z), 0 if q > 0 else math.pi); C = [(-2.0, 0), (-1.2, 1.5), (0, 2.1), (1.2, 1.5), (2.0, 0)]; o, M_ = G; B = np.stack([M_[:, 0], -M_[:, 2], M_[:, 1]], 1); C2 = [(a, -b) for a, b in C]; s.kati(s.prizma((o + a3(0, alt, 0), B), C2, 0, -alt - 2.6, mal('moloz', uo=x), kapak=(True, False), mk=KAPAK), sinif='ana')
    PT = [(hw, ys - 6.5)] + ic_ + [(-hw, ys - 6.5)]; tonoz(s, PT, -W, W, .9, mal('blok', uo=1., renk=.85), nv=bol(d, 3, 1, 1)); s.carp = [dict(t='d', x=0, z=0, hx=L / 2, hz=W + .1, a=0, y0=yt, y1=0., zem=1), dict(t='d', x=0, z=-W, hx=L / 2, hz=.3, a=0, y0=-1, y1=1.05), dict(t='d', x=0, z=W, hx=L / 2, hz=.3, a=0, y0=-1, y1=1.05), dict(t='d', x=-L / 2, z=0, hx=2.4, hz=W + .1, a=0, y0=alt, y1=0), dict(t='d', x=L / 2, z=0, hx=2.4, hz=W + .1, a=0, y0=alt, y1=0)]; s.durak = [[x, .03, z, 0] for x in (-5, 0, 5) for z in (-3, 3)]; s.boy_ref = 6.; s.kutuk = lambda x, y_, z: abs(x) > L / 2 - 2.6 or y_ < alt + 1.2; s.parca = dict(duvar=24, korkuluk=8); s.bilgi = dict(can=500, ust=0); s.ates = [[0, .5, 0, 2.]]; return s
def iskele(d):
    s = Yapi('iskele', d); L, W = 12., 1.8; n = bol(d, 24, 2, 1); X = np.linspace(-L / 2, L / 2, n + 1); kw = dict(kume='tahta')
    for a, b in zip(X[:-1], X[1:]):
        if d == 0 and s.r.random() < .04: continue
        e = s.r.uniform(-.12, .12) if d == 0 else 0; F = don(dik(((a + b) / 2, 1.1 + s.r.uniform(-.015, .015), e)), 1, s.r.normal(0, .02) if d == 0 else 0); s.kati(s.kutu(F, (0, 0, 0), ((b - a) / 2 - .02, .05, W), mal('tahta', serit=(.24 * int(s.r.integers(0, 10)), .24) if d == 0 else (0, 2.4), renk=s.r.uniform(.8, 1.1)), yuz='xXyYzZ' if d == 0 else 'xXYzZ', uzun=2 if d == 0 else 0), sinif='ana', **kw)
    for z in (-1.3, 1.3): kirisle(s, (-L / 2, .88, z), (L / 2, .88, z), .22, .3, no=1, **kw)
    for x in np.linspace(-L / 2 + .6, L / 2 - .6, bol(d, 5, 3, 2)):
        for z in (-1.65, 1.65): t = s.r.uniform(.5, 1.0) if d == 0 else .7; s.kati(s.boru([(x, -6.5, z * 1.06), (x + s.r.uniform(-.05, .05), 1.1 + t, z)], [.17, .15], KIRIS(int(abs(x)) % 6, renk=.8), bol(d, 7, 4, 3)), **kw); s.kati(s.cevir(dik((x, 1.1 + t, z)), [(.15, 0), (.0, .06)], bol(d, 7, 4, 3), KIRIS(2, renk=.9)), **kw) if d < 2 else None
        if d == 0: kirisle(s, (x, .62, -1.8), (x, .62, 1.8), .18, .24, no=2, **kw); kirisle(s, (x, -1.2, -1.6), (x, .5, 1.6), .12, .16, no=3, **kw)
    s.carp = [dict(t='d', x=0, z=0, hx=L / 2, hz=W, a=0, y0=.4, y1=1.15, zem=1)]; s.durak = [[x, 1.18, 0, 0] for x in (-4, 0, 4)]; s.ates = [[-3, 1.2, 0, 1.4], [3, 1.2, 0, 1.4]]; s.boy_ref = 3.; s.parca = dict(tahta=22); s.bilgi = dict(can=50, madde='ahsap', ust=1.2, dumansiz=1); return s
def cit(d):
    """kazık çit, 12 m: sivri uçlu tomruklar, arkada yürüme tahtası"""
    s = Yapi('cit', d); L = 12.; n = bol(d, 30, 14, 6); kw = dict(kume='kazik')
    for i in range(n): x = -L / 2 + (i + .5) * L / n; r = L / n / 2 * 1.08; h = 3.9 + s.r.uniform(-.3, .35); q = s.r.uniform(-.05, .05) if d == 0 else 0; s.kati(s.boru([(x, -1.2, 0), (x + q * .5, h - .55, q), (x + q * .5, h, q)], [r, r * .94, .02], KIRIS(int(s.r.integers(0, 6)), renk=s.r.uniform(.75, 1.05)), bol(d, 7, 5, 3)), sinif='ana', **kw)
    for y in (1.0, 2.7): kirisle(s, (-L / 2, y, r + .1), (L / 2, y, r + .1), .18, .22, no=2, **kw)
    if d < 2:
        s.kati(s.kutu(dik(), (0, 2.0, .85), (L / 2, .05, .55), TAHTA, yuz='xXyYzZ'), **kw)
        for x in (-4.5, 0, 4.5): kirisle(s, (x, 0, 1.3), (x, 2.0, 1.3), .16, .16, no=1, ust=(0, 0, 1), **kw); kirisle(s, (x, 0, 2.2), (x, 2.6, .3), .14, .16, no=4, **kw)
    s.carp = [dict(t='d', x=0, z=.1, hx=L / 2, hz=.35, a=0, y0=-1, y1=3.8), dict(t='d', x=0, z=.85, hx=L / 2, hz=.55, a=0, y0=1.9, y1=2.05, zem=1)]; s.durak = [[x, 2.08, .8, 0] for x in (-4, 0, 4)]; s.ates = [[-4, 2.5, 0, 1.5], [0, 2.8, 0, 1.5], [4, 2.5, 0, 1.5]]; s.boy_ref = 4.; s.parca = dict(kazik=18); s.bilgi = dict(can=60, madde='ahsap', devril=[0, 1], dumansiz=1); return s
def cadir(ad, d, komutan):
    s = Yapi(ad, d); bz = lambda r=1., **k: mal('demir', serit=(1.2, 1.2), renk=r, **k); kw = dict(kume='bez', sinif='ana')
    if komutan:  # yuvarlak büyük çadır: dalgalı duvar, iki kademeli tepe
        n = bol(d, 16, 10, 7); R, h, H = 3.6, 2.3, 5.2; ring = lambda r, y, k=0.: [a3(math.sin(-TAU * (i + .5) / n) * (r + (k if i % 2 else 0)), y + (-.12 * k * 4 if i % 2 else 0), -math.cos(-TAU * (i + .5) / n) * (r + (k if i % 2 else 0))) for i in range(n + 1)]; K = [ring(R + .1, -.1), ring(R, h)], [ring(R + .5, h - .15, -.12), ring(R * .62, h + 1.1, .0), ring(R * .24, H - .5), ring(.05, H)]
        for no, T in enumerate(K):
            for j in range(len(T) - 1):
                for i in range(n):
                    if no == 0 and i == n // 2 - 1 and d < 2: continue
                    c = .58 if i % 2 else .80; q = [T[j][i], T[j][i + 1], T[j + 1][i + 1], T[j + 1][i]]; L = np.linalg.norm(q[1] - q[0]); hh = np.linalg.norm(q[3] - q[0]); m = bz(c * .95); s.kati([s._y(q, m, np.array([[0, 1.25], [L, 1.25], [L, 1.25 + min(hh, 1.1)], [0, 1.25 + min(hh, 1.1)]]) / 4.8, e=.012 if i % 2 else 0)], **kw)
                    if no == 0 and d == 0: s.kati([s._y(q[::-1], bz(.5), np.array([[0, 1.25], [L, 1.25], [L, 2.3], [0, 2.3]])[::-1] / 4.8)], **kw)
        if d < 2: s.kati(s.boru([(0, 0, 0), (0, H + 1.5, 0)], .07, KIRIS(1), 5), kume='bez'); flama(s, (0, H + 1.5, 0), boy=1.8, en=.8, f=.8, grup=0); [s.kati(s.boru([ring(R + .5, h - .2)[i], ring(R + 2.0, 0)[i]], .025, mal('demir', serit=(2.4, .06)), 3), kume='bez') for i in range(0, n, 2)] if d == 0 else None
        s.carp = [dict(t='s', x=0, z=0, r=R, y0=-1, y1=h), dict(t='k', x=0, z=0, r=R + .4, y0=h - .2, y1=H)]; s.boy_ref = 5.; s.ates = [[0, 3, 0, 2.2], [1.5, 1.5, -1, 1.4]]
    else:  # beşik çadır
        hx, hz, H = 2.6, 1.7, 2.5; nx = bol(d, 4, 3, 3)
        for q in (-1, 1):
            for i in range(nx):
                a, b = -hx + 2 * hx * i / nx, -hx + 2 * hx * (i + 1) / nx; sag = lambda x: .16 * math.sin(math.pi * (x + hx) / (2 * hx)); Q = lambda x, t: a3(x, H * t - sag(x) * t - .22 * math.sin(math.pi * t) * .8, q * hz * (1 - t) * 1.05); T = np.linspace(0, 1, bol(d, 3, 1, 1) + 1)
                for t0, t1 in zip(T[:-1], T[1:]):
                    P = [Q(a, t0), Q(b, t0), Q(b, t1), Q(a, t1)]; P = P if q > 0 else [Q(b, t0), Q(a, t0), Q(a, t1), Q(b, t1)]; uv = np.array([[2.5 + .1 * i, 3.65 + t0 * 1.1], [2.5 + .1 * i + b - a, 3.65 + t0 * 1.1], [2.5 + .1 * i + b - a, 3.65 + t1 * 1.1], [2.5 + .1 * i, 3.65 + t1 * 1.1]]) / 4.8; s.kati([s._y(P, bz(1.0 + .08 * (i % 2)), uv)], **kw); (s.kati([s._y(P[::-1], bz(.55), uv[::-1])], **kw) if d == 0 else None)
        F = dik((hx, 0, 0), math.pi / 2); s.kati(s.prizma(F, [(-hz, 0), (hz, 0), (0, H - .02)], -.02, 0, mal('demir', serit=(3.65, 1.1), renk=.9), kapak=(True, True), yan=False), **kw); F = dik((-hx, 0, 0), -math.pi / 2); [s.kati(s.prizma(F, C, -.02, 0, mal('demir', serit=(3.65, 1.1), renk=.95), kapak=(True, True), yan=False), **kw) for C in ([(-hz, 0), (-.55, 0), (0, H - .02)], [(.35, 0), (hz, 0), (0, H - .02)])]; kirisle(s, (-hx - .25, H, 0), (hx + .25, H, 0), .07, .07, no=1, kume='bez') if d < 2 else None; [kirisle(s, (x, 0, 0), (x, H + .15, 0), .08, .08, no=2, kume='bez', ust=(0, 0, 1)) for x in (-hx - .05, hx + .05)] if d < 2 else None
        s.carp = [dict(t='c', x=0, z=0, hx=hx, hz=hz, a=0, y0=0, y1=H)]; s.boy_ref = 2.6; s.ates = [[0, 1.4, 0, 1.6]]
    s.parca = dict(bez=14); s.bilgi = dict(can=30, madde='ahsap', dumansiz=1, bez=1); return s
def harabe(ad, d, tur):
    """ada harabeleri: 1 kırık kemerli duvar, 2 yarım kule, 3 sütunlu köşe"""
    s = Yapi(ad, d); r = s.r; uo = 3. * tur
    if tur == 1:
        L, T = 15., 1.5; w, ys, yt = 2.1, 3.4, 6.6; ic_, gen = sivri(w, ys, yt, bol(d, 5, 3, 2)); st = lambda u: 7.8 - 5.6 * max(0, (u - 9.5) / 5.5) ** 1.2 - 4.8 * max(0, (2.6 - u) / 2.6) ** .8 + .7 * math.sin(u * 2.1); R = np.unique(np.concatenate([np.arange(-1.8, 8.5, bol(d, .6, 1.2, 2.4)), [ys, yt]])); R = np.array([v for i, v in enumerate(R) if i == 0 or v - R[i - 1] > .2]); D = []
        for a, b in zip(R[:-1], R[1:]):
            m = (a + b) / 2; g = gen(m) if m > 0 else 0
            if g > .05: D.append((L * .45 - g - .1, L * .45 + g + .1, a, b))
            X = np.arange(0, L, .6); bos = [x for x in X if st(x + .3) < m]; D += [(x, x + .6, a, b) for x in bos]
        y = Yol([(L / 2, -T / 2), (-L / 2, -T / 2)], kapali=False, ekle=bol(d, 3, None, None)); O = y.yuz(R, 0); I = O.copy(); I[:, :, 2] = T / 2; s.kabuk(O, I, y.U, R, dis=mal('blok', uo=uo, renk=.95), ust=mal('ic'), delik=D, ic_gor=True, blok=.9)
        for z, a in ((-T / 2, 0), (T / 2, math.pi)): F = dik((L / 2 - L * .45, 0, z), a); kemer_halka(s, F, [(w, .1)] + ic_ + [(-w, .1)], .6, .10, sinif='ana')
        PT = [(L / 2 - L * .45 + x, y_) for x, y_ in [(w, -.5)] + ic_ + [(-w, -.5)]]; tonoz(s, PT, -T / 2, T / 2, .5, mal('blok', renk=.9), nv=1); s.carp = [dict(t='d', x=-3.6 - .3, z=0, hx=3.3, hz=T / 2, a=0, y0=-2, y1=5.), dict(t='d', x=4.6, z=0, hx=1.6, hz=T / 2, a=0, y0=-2, y1=7.), dict(t='d', x=.75, z=0, hx=2.4, hz=T / 2, a=0, y0=5.9, y1=8.)]; s.boy_ref = 6.
    elif tur == 2:
        n = bol(d, 16, 10, 8); rr = 4.2; y = Yol(halka(rr, n)); L = y.U[-1]; st = lambda u: 3.2 + 7.4 * (.5 - .5 * math.cos(TAU * (u / L - .12))) ** 1.6 + .8 * math.sin(u * 2.3) + .5 * math.sin(u * 5.1); V = np.arange(-1.8, 11.4, bol(d, .6, 1.2, 2.4)); D = []
        for a, b in zip(V[:-1], V[1:]): D += [(x, min(x + .6, L), a, b) for x in np.arange(0, L, .6) if st(x + .3) < (a + b) / 2]
        D += [(L * .52, L * .52 + 1.2, 0., 2.4)] if d < 2 else []; s.kabuk(y.yuz(V, lambda v: .5 * max(0, 1 - max(v, 0) / 2.4)), y.yuz(V, lambda v: -1.1), y.U, V, dis=mal('blok', uo=uo, us=tam_tur(L)), ust=mal('ic'), delik=D, kapali=True, ic_gor=True, blok=.9); s.carp = [dict(t='s', x=0, z=0, r=rr + .1, y0=-2, y1=4.5)]; s.boy_ref = 7.
        for k_ in range(3 if d == 0 else 0): kirisle(s, (-2.6 + k_ * 1.6, 4.6, 1.8), (-2.3 + k_ * 1.5, 4.9 - k_ * .8, -2.4 + k_), .28, .3, no=k_, renk=.75)
    else:
        for i, (x, z, h) in enumerate(((-4.2, -2.4, 5.4), (0, -2.6, 5.4), (4.2, -2.4, 3.1), (-4.4, 2.2, 1.7), (.2, 2.4, 4.3))): n = bol(d, 12, 8, 5); F = dik((x, 0, z)); s.kati(s.cevir(F, [(.95, -1), (.95, .22), (.78, .34), (.62, .5), (.60, h * .5), (.56, h)] if d < 2 else [(.8, -1), (.58, h)], n, mal('kesme', serit=(1.2, .7), renk=.95), kapak=True), kume='sutun', sinif='ana', bag=('sutun', i)); (s.kati(s.kutu(F, (0, h + .22, 0), (.8, .22, .8), KOSE, pah=.06 if d == 0 else 0), kume='sutun', bag=('sutun', i)) if h > 5 else None)
        s.kati(s.kutu(dik((-2.1, 6.2, -2.5)), (0, 0, 0), (3.0, .36, .62), KOSE, pah=.06 if d == 0 else 0), kume='sutun', sinif='ana', bag='lento'); s.kati(s.kutu(dik((0, 0, 0)), (0, -.32, 0), (6., .34, 4.), DOSEME, pah=.1 if d == 0 else 0, yuz='xXYzZ'), kume='sabit', sinif='ana', bag='sabit'); s.kati(s.boru([(2.4, .52, 0), (5.2, .50, 1.4)], .56, mal('kesme', serit=(1.2, .7)), bol(d, 12, 8, 5)), kume='sutun', sinif='ana', bag='yatik'); s.carp = [dict(t='s', x=x, z=z, r=.7, y0=-1, y1=h) for x, z, h in ((-4.2, -2.4, 6.4), (0, -2.6, 6.4), (4.2, -2.4, 3.1), (-4.4, 2.2, 1.7), (.2, 2.4, 4.3))] + [dict(t='d', x=0, z=0, hx=6, hz=4, a=0, y0=-1, y1=.02, zem=1)]; s.boy_ref = 5.
    s.kutuk = lambda x, y_, z: y_ < .9 + .5 * math.sin(x * 1.3 + z); s.parca = dict(duvar=20); s.bilgi = dict(can=150, devril=[0, 1], dumansiz=1); return s
def teras(d, ad='teras', hx=12., hz=12., h=6.6):
    """iç avlu yükseltisi: şevli taş istinat duvarı, taş döşeli üst. Üst kot h"""
    s = Yapi(ad, d); y = Yol(dortgen(hx, hz), pah=.12 if d == 0 else 0, ekle=bol(d, 4., 8., None)); V = np.unique(np.concatenate([satir(h, bol(d, 1.2, 3.3, 99), (), -4. if d < 2 else -2.), [0.]])); f = lambda v: .09 * (h - v); s.kabuk(y.yuz(V, f), y.yuz(V, lambda v: -1.5), y.U, V, dis=mal('moloz', uo=2.), ust=KAPAK, kapali=True, pah=y.pah, blok=None if d else 9., bag='sabit', kume='sabit'); n = bol(d, 5, 3, 1); X = np.linspace(-hx + 1.5, hx - 1.5, n + 1); Z = np.linspace(-hz + 1.5, hz - 1.5, n + 1)
    for a, b in zip(X[:-1], X[1:]):
        for c, e in zip(Z[:-1], Z[1:]): s.kati(s.dortgen([(b, h, e), (b, h, c), (a, h, c), (a, h, e)], mal('blok', renk=.82), uv=np.array([[e, b], [c, b], [c, a], [e, a]]) / 9.6), kume='sabit', bag='sabit', sinif='ana')
    s.carp = [dict(t='d', x=0, z=0, hx=hx + .25, hz=hz + .25, a=0, y0=-6, y1=h, zem=1)]; s.boy_ref = h; s.bilgi = dict(can=1e9, sabit=1); return s
def rampa(d):
    """basamaklı taş rampa, 20 m: alçak ucu -X (y = 0), yüksek ucu +X (y = 3,2); iki yanında korkuluk"""
    s = Yapi('rampa', d); L, H, W, n = 20., 3.2, 4.6, bol(d, 10, 4, 1); B = np.stack([a3(1, 0, 0), a3(0, 1, 0), a3(0, 0, 1)], 1); C = [(-L / 2, -9.)] + [(L / 2, -9.), (L / 2, H)] + [q for i in range(n - 1, -1, -1) for q in ((-L / 2 + L * i / n, H * (i + 1) / n), (-L / 2 + L * i / n, H * i / n))]; C = C[:-1] if d == 2 else C; kw = dict(kume='sabit', bag='sabit', sinif='ana'); m = mal('moloz', uo=3.)
    for i in range(n): x0, x1 = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n; y0, y1 = H * i / n, H * (i + 1) / n; Wi = W - .34; s.kati(s.dortgen([(x0, y1, Wi), (x1, y1, Wi), (x1, y1, -Wi), (x0, y1, -Wi)], DOSEME, uv=np.array([[0, 0], [0, x1 - x0], [2 * Wi, x1 - x0], [2 * Wi, 0]]) * [1 / 4.8, min(1., 1.2 / (x1 - x0)) / 4.8] + [i * .37, 2.3 / 4.8]), **kw); s.kati(s.dortgen([(x0, y0, Wi), (x0, y1, Wi), (x0, y1, -Wi), (x0, y0, -Wi)], KAPAK, uv=np.array([[0, .6], [0, .6 + y1 - y0], [2 * W, .6 + y1 - y0], [2 * W, .6]]) / 4.8), **kw)
    for q in (-1, 1):
        nx = bol(d, 5, 2, 1)
        for i in range(nx):
            x0, x1 = -L / 2 + L * i / nx, -L / 2 + L * (i + 1) / nx; f = lambda x: H * (x + L / 2) / L; P = [(x0, -9.), (x1, -9.), (x1, f(x1) + 1.15), (x0, f(x0) + 1.15)]; F = (a3(0, 0, q * W), B if q > 0 else np.stack([a3(-1, 0, 0), a3(0, 1, 0), a3(0, 0, -1)], 1)); P = P if q > 0 else [(-x, y) for x, y in P][::-1]; s.kati(s.prizma(F, P, -.3, .45, m, kapak=(True, True), yan=False), **kw); F2 = cerceve(((x0 + x1) / 2, (f(x0) + f(x1)) / 2 + 1.22, q * (W + .07)), (x1 - x0, f(x1) - f(x0), 0), (0, 1, 0)); s.kati(s.kutu(F2, (0, 0, 0), (math.hypot(x1 - x0, f(x1) - f(x0)) / 2, .12, .52), KAPAK, yuz='xXyYzZ' if d == 0 else 'YzZ', uzun=0), **kw)
        if d < 2:
            for x in (-L / 2, 0.): s.kati(s.kutu(dik((x, H * (x + L / 2) / L, q * (W + .1))), (0, .9, 0), (.5, .95, .62), KOSE, pah=.06 if d == 0 else 0, yuz='xXYzZ', uzun=0), **kw)
    s.carp = [dict(t='d', x=-L / 2 + L * (i + .5) / 5, z=0, hx=L / 10, hz=W + .5, a=0, y0=-9, y1=round(H * (i + .7) / 5, 2), zem=1) for i in range(5)]; s.boy_ref = H; s.bilgi = dict(can=1e9, sabit=1); return s
def merdiven(d):
    """geniş taş merdiven: 6,6 m yükselir; üst başı -Z'de (z = -5,5), alt başı +Z'de"""
    s = Yapi('merdiven', d); n = bol(d, 22, 6, 2); H, W, D = 6.6, 4.0, 11.; P = []
    for i in range(n): P += [(-D / 2 + D * i / n, H * i / n), (-D / 2 + D * i / n, H * (i + 1) / n)]
    P = P[1:] if False else P; C = [(-D / 2, -3.)] + [(x, y) for x, y in P] + [(D / 2, H), (D / 2, -3.)]; F = (a3(-W, 0, 0), np.stack([a3(0, 0, -1), a3(0, 1, 0), a3(1, 0, 0)], 1)); s.kati(s.prizma(F, C[::-1], 0, 2 * W, DOSEME, mk=mal('moloz')), sinif='ana', kume='sabit', bag='sabit')
    for x in (-W - .38, W + .38): F = (a3(x - .35, 0, 0), np.stack([a3(0, 0, -1), a3(0, 1, 0), a3(1, 0, 0)], 1)); s.kati(s.prizma(F, [(-D / 2 - .4, -3.), (D / 2, -3.), (D / 2, H + 1.), (D / 2 - .3, H + 1.), (-D / 2 - .1, 1.), (-D / 2 - .4, 1.)], 0, .7, mal('blok', uo=2), mk=mal('blok', uo=4)), sinif='ana', kume='sabit', bag='sabit')
    s.carp = [dict(t='d', x=0, z=D / 2 - D * (i + .5) / 6, hx=W + .6, hz=D / 12, a=0, y0=-3, y1=round(H * (i + 1) / 6, 2), zem=1) for i in range(6)]; s.boy_ref = H; s.bilgi = dict(can=1e9, sabit=1); return s
def yol(d):  # avlu döşemesi, 12 x 9 m
    s = Yapi('yol', d); n = bol(d, 3, 1, 1); X = np.linspace(-6, 6, n + 1); kw = dict(kume='sabit', bag='sabit', sinif='ana')
    for a, b in zip(X[:-1], X[1:]):
        for z in (-4.5, 0): s.kati(s.dortgen([(a, .07, z + 4.5), (b, .07, z + 4.5), (b, .07, z), (a, .07, z)], mal('blok', renk=.9), uv=np.array([[z + 4.5, a], [z + 4.5, b], [z, b], [z, a]]) / 9.6 + .3), **kw)
    s.carp = []; s.boy_ref = 1.; s.bilgi = dict(can=1e9, sabit=1); return s
def korkuluk(d):  # teras kenarı: 12 m alçak taş korkuluk, dişli; bir ucunda baba taşı
    s = Yapi('korkuluk', d); kw = dict(kume='sabit', bag='sabit', sinif='ana'); m = mal('blok', renk=.92); p = .05 if d == 0 else 0; n = bol(d, 5, 5, 0)
    s.kati(s.kutu(dik(), (0, .3 if n else .55, 0), (6., .6 if n else .85, .34), m, pah=p, yuz='XxYzZ' if d == 0 else 'YzZ', uzun=0), **kw)
    for i in range(n): x = -4.95 + 2.28 * i; s.kati(s.kutu(dik((x, 0, 0)), (0, 1.32, 0), (.72, .42, .34), dict(m, uo=i * 1.7, renk=.9 + .06 * (i % 3)), pah=p, yuz='xXYzZ', uzun=0), **kw); (s.kati(s.kutu(dik((x, 0, 0)), (0, 1.79, 0), (.80, .07, .42), KAPAK, pah=.02, yuz='xXYyzZ', uzun=0), **kw) if d == 0 else None)
    s.kati(s.kutu(dik((5.62, 0, 0)), (0, .92, 0), (.52, 1.22, .52), KOSE, pah=.07 if d == 0 else 0, yuz='xXYzZ', uzun=0), **kw); (s.kati(s.kutu(dik((5.62, 0, 0)), (0, 2.2, 0), (.60, .09, .60), KAPAK, pah=.03, yuz='xXYyzZ', uzun=0), **kw) if d == 0 else None)
    s.carp = []; s.boy_ref = 2.; s.bilgi = dict(can=1e9, sabit=1); return s
def mangal(d):  # üç ayaklı ateş sepeti
    s = Yapi('mangal', d); n = bol(d, 9, 6, 4); k = dict(kume='demir'); [s.kati(s.boru([(math.sin(a) * .55, 0, math.cos(a) * .55), (math.sin(a) * .18, 1.1, math.cos(a) * .18)], .035, DEMIR, 4 if d == 0 else 3), **k) for a in (0, 2.1, 4.2)]; s.kati(s.cevir(dik((0, 1.0, 0)), [(.16, 0), (.46, .28), (.52, .55)], n, KUSAK, yum=False), sinif='ana', **k); s.kati(s.cevir(dik((0, 1.0, 0)), [(.48, .54), (.1, .1)], n, dict(KUSAK, renk=.3), yum=False), **k); s.boy_ref = 1.6; s.carp = []; s.bilgi = dict(can=15, isaret=[0, 1.55, 0, .45], yanar=1, dumansiz=1); s.parca = dict(demir=4); return s
def kuyu(d):
    s = Yapi('kuyu', d); n = bol(d, 12, 8, 6); y = Yol(halka(1.2, n)); s.kabuk(y.yuz([-.8, 0, 1.0], 0), y.yuz([-.8, 0, 1.0], -.35), y.U, [-.8, 0, 1.0], dis=mal('moloz', us=tam_tur(y.U[-1], 'moloz') if False else 1.), ust=KAPAK, kapali=True, ic_gor=True, blok=1.); s.kati(s.cevir(dik(), [(.9, .3), (.02, .3)], n, dict(KARA)), kume='duvar')
    for x in (-1.15, 1.15): kirisle(s, (x, .6, 0), (x, 2.7, 0), .16, .16, no=1, ust=(0, 0, 1), kume='cati')
    kirisle(s, (-1.25, 2.1, 0), (1.25, 2.1, 0), .2, .2, no=2, kume='cati'); besik(s, 1.3, 1.0, 2.6, .9, sacak=.2, yan_s=.15, kal=.1, mm='padavra', nu=2, nv=2, cok=.02, grup=0); s.carp = [dict(t='s', x=0, z=0, r=1.2, y0=-1, y1=1.)]; s.boy_ref = 3.; s.parca = dict(duvar=6, cati=6); s.bilgi = dict(can=60, dumansiz=1); s.ates = [[0, 2.6, 0, 1.2]]; return s
def yigin(d):
    """avlu ve iskele yığını: sandık, fıçı, çuval, odun"""
    s = Yapi('yigin', d); r = s.r; kw = dict(kume='yuk')
    def sandik(x, y, z, w, a): F = dik((x, y + w / 2, z), a); s.kati(s.kutu(F, (0, 0, 0), (w / 2, w / 2, w / 2), mal('tahta', serit=(.24 * int(r.integers(0, 6)), .96), renk=r.uniform(.85, 1.1)), yuz='xXYzZ', uzun=0), sinif='ana', **kw); ([s.kati(s.kutu(F, (0, q * (w / 2 - .05), 0), (w / 2 + .02, .05, w / 2 + .02), KIRIS(2), yuz='xXYyzZ', uzun=0), **kw) for q in (-1, 1)] if d == 0 else None)
    def fici(x, y, z, yat=0): F = dik((x, y, z)); F = don(git(F, 0, .38, 0), 0, math.pi / 2) if yat else F; s.kati(s.cevir(F, [(.30, 0), (.38, .28), (.38, .66), (.30, .95)] if d == 0 else [(.32, 0), (.37, .48), (.32, .95)], bol(d, 10, 7, 5), mal('tahta', dik=True, renk=.8) if False else KIRIS(1, renk=.85), kapak=2 if yat else True), sinif='ana', **kw); ([s.kati(s.cevir(F, [(.355, t - .04), (.40, t - .04), (.40, t + .04), (.355, t + .04)], 10, DEMIR, yum=False), **kw) for t in (.2, .75)] if d == 0 else None)
    sandik(-1.2, 0, 0, 1.0, .1); sandik(-.1, 0, .2, .9, -.2); sandik(-.8, 1.0, .05, .8, .3); fici(1.0, 0, -.2); fici(1.8, 0, .2); fici(1.35, 0, .75); fici(.3, 0, -1.2, 1)
    for i in range(4 if d < 2 else 2): x, z = -1.6 + i * .55, 1.1 + .1 * (i % 2); s.kati(s.kutu(dik((x, .2 + (.32 if i == 3 else 0), z), i * .5), (0, 0, 0), (.38, .2, .27), mal('demir', serit=(3.65, 1.1), uo=2.5), pah=.12 if d == 0 else 0, yuz='xXYzZ'), **kw)
    s.carp = [dict(t='d', x=0, z=0, hx=2., hz=1.1, a=0, y0=0, y1=1.1)]; s.boy_ref = 1.6; s.parca = dict(yuk=10); s.bilgi = dict(can=20, madde='ahsap', dumansiz=1); s.ates = [[0, .8, 0, 1.4]]; return s
def bayrak(d):  # yerden uzun sancak direği
    s = Yapi('bayrak', d); s.kati(s.boru([(0, -.5, 0), (0, 9.5, 0)], [.13, .08], KIRIS(1), bol(d, 7, 5, 3)), kume='direk', sinif='ana'); s.kati(s.cevir(dik((0, 9.5, 0)), [(.1, -.05), (.16, .1), (0, .4)], bol(d, 7, 5, 3), DEMIR), kume='direk'); F = cerceve((0, 9.2, 0), yon(.6), (0, 1, 0)); n = bol(d, 7, 3, 1); m = mal('demir', renk=1.); Y = []
    for q in (1, -1):
        for i in range(n):
            P, U, N, E = [], [], [], []
            for a, b in (((0, 0), (1, 0), (1, 1), (0, 1)) if q > 0 else ((1, 0), (0, 0), (0, 1), (1, 1))): x = (i + a) / n; P.append(F[0] + F[1] @ a3(x * 4.2, (b - 1) * 2.1, 0)); U.append(((.02 + b * 1.16) / 4.8, (4.78 - x * 2.36) / 4.8)); N.append(F[1] @ a3(0, 0, q)); E.append(max(x, .01))
            Y.append((np.array(P), np.array(N), np.array(U), dict(m, _k=KNO['demir']), np.array(E)))
    s.kati(Y, kume='direk', grup='sancak'); s.boy_ref = 9.; s.carp = [dict(t='s', x=0, z=0, r=.2, y0=0, y1=9.5)]; s.bilgi = dict(can=20, madde='ahsap', dumansiz=1); s.parca = dict(direk=2); s.ates = [[0, 7, 0, 1.2]]; return s
TUR = dict(
    kule_y1=lambda d: yuvarlak('kule_y1', 4.0, 18., 16, d),
    kule_y2=lambda d: yuvarlak('kule_y2', 5.0, 25.2, 18, d, yarik=7),
    kule_y3=lambda d: yuvarlak('kule_y3', 6.0, 34.2, 20, d, isikli=(.4, .62, .86), yarik=9, cati_h=2.7),
    kule_k1=lambda d: kare('kule_k1', 8.4, 18., d, isikli=(.62,)),
    kule_k2=lambda d: kare('kule_k2', 9.6, 25.2, d),
    kule_k3=lambda d: kare('kule_k3', 11.4, 34.2, d, isikli=(.4, .6, .84), yarik=7, cati_h=2.5),
    sur=lambda d: sur('sur', 10.2, d), sur_y=lambda d: sur('sur_y', 14.4, d, kume_say=28), sur_k=lambda d: sur('sur_k', 10.2, d, L=12., kume_say=12),
    kapi=kapi_evi, kapi_kanat=kapi_kanat, donjon=donjon, salon=salon, sapel=sapel,
    ev1=lambda d: ev('ev1', d, 4.6, 3.2, 2.7, 0., 4.6, 'saz', tohum=1, ek=_ev1), ev2=lambda d: ev('ev2', d, 4.2, 3.0, 2.7, 2.7, 4.2, 'padavra', tasma=.45, tohum=2), ev3=lambda d: ev('ev3', d, 5.6, 3.5, 2.7, 2.5, 4.8, 'arduvaz', tasma=.3, tohum=3, ek=_ev3, can=80), ev4=lambda d: ev('ev4', d, 3.6, 2.7, .7, 2.3, 4.0, 'saz', tohum=4, bacali=False, can=45),
    ahir=ahir, degirmen=degirmen, gozcu=gozcu, kopru=kopru, iskele=iskele, cit=cit, cadir1=lambda d: cadir('cadir1', d, True), cadir2=lambda d: cadir('cadir2', d, False), harabe1=lambda d: harabe('harabe1', d, 1), harabe2=lambda d: harabe('harabe2', d, 2), harabe3=lambda d: harabe('harabe3', d, 3),
    teras=teras, merdiven=merdiven, rampa=rampa, yol=yol, korkuluk=korkuluk, mangal=mangal, kuyu=kuyu, yigin=yigin, bayrak=bayrak,
)
# ==================================================================== yıkılma senaryoları
def tek(c): return ('t',) + tuple(np.round(c, 3))
def sen_cok(h1, yk=None, hiz=4.5, kir=4., g=.78, sac=(2.5, 6.), yuk=1.2, orta=(0, 0), ic=.25, sabit=None):
    """olduğu yere çöker: h1'in altındaki halka dışa patlar, üstü bütün halinde dik iner, yk kotunda ufalanıp saçılır"""
    def hz(c, o):
        if o in ('ust', 'cati'): return (0, 0, 0), (0, 0, 0)
        n = bir(a3(c[0] - orta[0], 0, c[2] - orta[1])); return n * hiz + a3(0, yuk, 0), (n[2] * .8, 0, -n[0] * .8)
    return dict(sabit=sabit or (lambda c, ad: False), obek=lambda c, ad: 'ust' if c[1] > h1 else tek(c), hiz=hz, kir=kir, dik=dict(ust=3.), ez=dict(grup=('ust',), y=yk if yk is not None else h1 * .62, hiz=sac, g=g, ic=ic, orta=a3(orta[0], 0, orta[1])))
def sen_devril(h1, yon_=(1, 0), hiz=5., kir=3.4, kop=None, w=.42, egim=.95, r=5., cati=True):
    """bir yana devrilir: o yanın altından kama biçimli bir parça fırlar, üstü ağaç gibi yatar, havada kopar"""
    d = a3(yon_[0], 0, yon_[1]); wx = np.cross([0, 1, 0], d); alt = lambda c: c[1] < h1 + max(a3(*c) @ d + r * .25, 0) * egim and a3(*c) @ d > -r * .55
    def hz(c, o):
        if o in ('ust', 'cati'): return (0, 0, 0), wx * w
        yn = a3(*c) - d * (a3(*c) @ d); return d * hiz + a3(0, 1.2, 0) + yn * a3(.6, 0, .6), wx * 1.4
    return dict(sabit=lambda c, ad: not alt(c) and c[1] < h1, obek=lambda c, ad: tek(c) if alt(c) and ad[0] != 'cati' else 'cati' if ad[0] == 'cati' and not cati else 'ust', hiz=hz, kir=kir, ayir=[(lambda g, t: g['ad'] == 'ust' and len(g['p']) > 5 and g['Q'][3] < math.cos(.16), lambda c: c[1] > kop)] if kop else [])
def sen_duvar(h, L, yon_=-1, hiz=4.):
    """0: gedik açılır, ortası çöker; 1: ön yüze (yon_ -1) doğru yatar"""
    a = dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=lambda c, o: (a3(c[0] * .10, 1.2 + .5 * (c[1] < h * .5), (2.2 if c[1] > h else 1.1) * (1 if c[2] > 0 else -1) * (1.6 - abs(c[0]) / L * 2)), (.5 * (1 if c[2] > 0 else -1), 0, 0)), kir=4., bekle=lambda c, ad: abs(c[0]) / L * 1.5 + (0 if c[1] < h * .6 else .12))
    def hz(c, o): return (a3(kr(c) * .5, .2, yon_ * 2.2), a3(yon_ * .85, 0, 0)) if isinstance(o, str) else (a3(c[0] * .06 + kr(c, 1) * 2, .6 + kr(c, 2), yon_ * hiz * (.7 + kr(c, 3) * .8)), a3(yon_ * .9, kr(c, 4), kr(c, 5)))
    b = dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c) if c[1] < h * .46 else 'o%d' % int((c[0] + L / 2) / L * 2.999), hiz=hz, kir=3.6, bekle=lambda c, ad: .22 * int((c[0] + L / 2) / L * 2.999))
    return [a, b]
def kr(c, k=0): return (math.sin(c[0] * 12.9898 + c[1] * 78.233 + c[2] * 37.719 + k * 4.1) * 43758.5453) % 1 - .5  # yere bağlı rastgele, -.5..+.5
def sen_ev(hd, yon_=(0, 1), hiz=5., can=()):
    """0: çatı içe çöker, duvarlar ardından yıkılır (yangın); 1: patlama hepsini bir yana savurur"""
    d = a3(yon_[0], 0, yon_[1]); cati = lambda ad: ad[0] in ('cati', 'ust', 'dam', 'can')
    a = dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=lambda c, o: ((a3(-c[0] * .22 + kr(c), -.4, -c[2] * .35 + kr(c, 1)), (kr(c, 2) * 1.2, 0, kr(c, 3) * 1.2)) if c[1] > hd else (a3(np.sign(c[0]) * abs(kr(c)) * 1.6, 0, np.sign(c[2]) * (.5 + kr(c, 1)) * 1.8), (np.sign(c[2]) * .5, 0, -np.sign(c[0]) * .5))), bekle=lambda c, ad: (.25 + kr(c, 4) * .5) if cati(ad) else 1.1 + kr(c, 5) * 1.3, kir=99., mu=.7)
    b = dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=lambda c, o: (d * hiz * (.7 + kr(c) * .8) * (.6 + .5 * min(c[1] / hd, 1.6)) + a3(kr(c, 1) * 3.5 + c[0] * .25, 1.6 + c[1] * .35 + kr(c, 2) * 2, kr(c, 3) * 3 + c[2] * .2), (d[2] * 1.6 + kr(c, 4) * 2.5, kr(c, 5) * 2, -d[0] * 1.6 + kr(c, 6) * 2.5)), bekle=lambda c, ad: max(0., (a3(*c) @ d) * .035), kir=99., mu=.7)
    return [a, b]
def sen_sac(yon_=(0, 1), hiz=8., yuk=2.5, sure=4.): d = a3(yon_[0], 0, yon_[1]); return [dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=lambda c, o: (d * hiz * (.75 + kr(c) * .9) + a3(kr(c, 1) * hiz * .7, yuk + kr(c, 2) * yuk * 1.4, kr(c, 3) * hiz * .5), (d[2] * 3 + kr(c, 4) * 5, kr(c, 5) * 4, -d[0] * 3 + kr(c, 6) * 5)), kir=99., mu=.6, sure=sure)]
def sen_dus(yuk=.4, sure=4., zem=-9., dis=1.): return [dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=lambda c, o: (a3(kr(c) * 1.6 * dis, yuk * kr(c, 1), kr(c, 2) * 1.8 * dis), (kr(c, 3) * 1.6, 0, kr(c, 4) * 1.6)), bekle=lambda c, ad: .1 + abs(c[0]) * .06 + abs(kr(c, 5)) * .5, kir=99., zemin=zem, sure=sure)]
SEN = dict(
    kule_y1=lambda y: [sen_cok(8.), sen_devril(6., kop=13., r=4.)], kule_y2=lambda y: [sen_cok(9.5), sen_devril(7.5, kop=17., r=5.)], kule_y3=lambda y: [sen_cok(12.), sen_devril(10., kop=23., r=6.)],
    kule_k1=lambda y: [sen_cok(8.), sen_devril(6., kop=13., r=4.2)], kule_k2=lambda y: [sen_cok(9.5), sen_devril(7.5, kop=17., r=4.8)], kule_k3=lambda y: [sen_cok(12.), sen_devril(10., kop=23., r=5.7)],
    sur=lambda y: sen_duvar(10.2, 24.), sur_y=lambda y: sen_duvar(14.4, 24.), sur_k=lambda y: sen_duvar(10.2, 12.),
    kapi=lambda y: [sen_cok(11., yk=7.), sen_devril(6.5, (0, 1), kop=17., r=7., w=.5, egim=1.9)], kapi_kanat=lambda y: sen_sac((0, 1), 9., 2.2),
    donjon=lambda y: [sen_cok(25.5, yk=17., hiz=3.2, sac=(2.5, 7.), ic=.4, sabit=lambda c, ad: (ad[0] == 'kulecik' or ad[0] == 'cati') and math.hypot(c[0] + 12.2, c[2] - 10.4) < 5.6), sen_devril(19., (.6, -.8), kop=31., r=11., w=.26)],
    salon=lambda y: sen_ev(10., (0, 1)), sapel=lambda y: sen_ev(8.2, (-1, 0), 4.), ev1=lambda y: sen_ev(2.6), ev2=lambda y: sen_ev(5.), ev3=lambda y: sen_ev(5.), ev4=lambda y: sen_ev(2.8), ahir=lambda y: sen_ev(3.1),
    degirmen=lambda y: [sen_cok(5., yk=3.4, sac=(2., 4.5)), sen_devril(4., (0, -1), kop=9., r=4.)], gozcu=lambda y: [sen_cok(8., yk=5.), sen_devril(6.5, (1, 0), kop=15.5, r=3.8, w=.42)],
    kopru=lambda y: sen_dus(zem=-10.), iskele=lambda y: sen_dus(zem=-3.2, dis=1.4), cit=lambda y: sen_ev(9., (0, 1), 4.)[1:], cadir1=lambda y: sen_sac((0, 1), 2.2, 1.2, 3.), cadir2=lambda y: sen_sac((0, 1), 2., 1., 3.), harabe1=lambda y: sen_ev(9., (0, 1), 3.)[:1], harabe2=lambda y: sen_ev(12., (0, 1), 3.)[:1], harabe3=lambda y: sen_ev(9., (0, 1), 3.)[1:],
    kuyu=lambda y: sen_sac((0, 1), 3., 2., 3.), yigin=lambda y: sen_sac((0, 1), 4., 4., 3.), mangal=lambda y: sen_sac((0, 1), 3., 2., 2.5), bayrak=lambda y: sen_sac((1, 0), 1.2, .2, 3.))
YIGIN = dict(kule_y1=1, kule_y2=1, kule_y3=1, kule_k1=1, kule_k2=1, kule_k3=1, sur=1, sur_y=1, sur_k=1, kapi=1, donjon=1, salon=.8, sapel=.8, ev1=.5, ev2=.5, ev3=.5, ev4=.4, ahir=.5, degirmen=1, gozcu=1, harabe1=.6, harabe2=.6)
def kutuk_sekil(y, iz):
    """yıkıntıda ayakta kalan kısmın çarpışma kutuları: eski şekillerin tabanı, sabit parçaların boyu kadar"""
    R = iz[0]; m = R['sabit'][R['SG']]; X, r = R['SC'][m], R['SR'][m]; o = []
    for q in y.carp:
        if q.get('g') or q['y0'] > 2 or q.get('kapi') or not len(X): continue
        if q['t'] == 's': i = np.hypot(X[:, 0] - q['x'], X[:, 2] - q['z']) < q['r'] + .6
        else: a = q.get('a', 0); dx, dz = X[:, 0] - q['x'], X[:, 2] - q['z']; c_, s_ = math.cos(a), math.sin(a); i = (abs(dx * c_ + dz * s_) < q['hx'] + .6) & (abs(-dx * s_ + dz * c_) < q['hz'] + .6)
        if i.sum() < 3: continue
        t = float(np.percentile((X[:, 1] + r)[i], 62)); q = {k: v for k, v in q.items() if k != 'zem'}; q['y1'] = round(min(t, q['y1']), 2); (o.append(q) if q['y1'] > .8 else None)
    return o
def benzetler(ad, y, tekiz=None):
    """değişkelerin benzetimi. tekiz: yalnız o değişke hesaplanır, scratch'e yazılır (kısa işlere bölmek için: yapilar.py --iz tur no)"""
    import yikim; iz = []
    for i, q in enumerate(SEN[ad](y)):
        f = f'{S}iz_{ad}_{i}.npz'
        if tekiz is not None and i != tekiz: continue
        if tekiz is None and os.path.exists(f): z = np.load(f, allow_pickle=True); R = {k: z[k] for k in z.files}; R['olay'] = [tuple(e) for e in R['olay'].tolist()]
        else: R = yikim.benzet(y, q, tohum=3 + i, sure=q.get('sure', 8.), zemin=(lambda *c, z=q['zemin']: z) if q.get('zemin') else 0.)
        if tekiz is not None: np.savez(f, **{**R, 'olay': np.array(R['olay'], float).reshape(-1, 5)}); return
        assert R['iz'].shape[1] == len(y.pk), (ad, i, 'eski iz'); iz.append(R); y.bilgi.update(zem0=q['zemin']) if q.get('zemin') else None
    y.bilgi['kutuk'] = kutuk_sekil(y, iz)
    if ad in YIGIN: yikim.yigin_ekle(y, iz, pay=.62 * YIGIN[ad], enb=max(1.2, min(y.boy_ref * .17, 4.5)), hucre=1.5 if y.boy_ref < 20 else 1.9)
    return iz
def uret(ad, kirik=True):
    f = TUR[ad]; Y = [f(d).bitir() for d in (0, 1, 2)]; iz = None
    if kirik and ad in SEN and not os.environ.get('KIRIKSIZ'): iz = benzetler(ad, Y[0])
    return yaz(ad, Y, iz)
if __name__ == '__main__':
    import time, traceback
    if sys.argv[1:2] == ['--iz']:
        y = TUR[sys.argv[2]](0).bitir(); n = len(SEN[sys.argv[2]](y)) if sys.argv[2] in SEN else 0; (benzetler(sys.argv[2], y, int(sys.argv[3])) if int(sys.argv[3]) < n else None); sys.exit()
    for a in ([q for q in sys.argv[1:] if q in TUR] or TUR):
        t = time.time()
        try: uret(a); print(f'   {time.time() - t:.0f} sn', flush=True)
        except Exception: print('HATA', a, traceback.format_exc()[-420:], flush=True)
