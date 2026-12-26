"""Ak Geçit'in yapıları (yapilar.py ile aynı düzen: f(d) -> Yapi, d 0 yakın, 1 orta, 2 uzak). Tablolar en altta: TURK, SENK, YIGINK.
Çalıştır: uret_karli.sh [--hizli] [tür ...]   ya da   $PY karli_yapilar.py tür   (yıkılma izleri scratch'te hazırsa onları kullanır). Kar kürtünleri ayrı: karli_kar.py
Manastır parça parçadır (her biri kendi başına yıkılır): man_nef (sunak kubbenin altında), can_kulesi (sallanan çan ayrı parça), man_revak, man_hucre, man_hucre2, man_kaya1, man_kaya2 (kayaya asılı), man_galeri, man_galeri_m, man_teras (balista), man_temel (uçurumun ağzındaki istinat; yıkılmaz).
Yerel eksen: ön -Z (uçurum, güney), sağ +X (batı); manastırda doğu -X, yani apsis -X ucundadır."""
from liman_kit import *; import yapilar as Y1
from yapilar import (KARA, CAM, KOSE, KAPAK, KEMER, SILME, DOSEME, TAHTA, KIRIS, DEMIR, KUSAK, konsollar, mazgal, pencere, cam, sonuk, sancak, flama, tepelik, kulah, kirisle, kapali_kutu, besik, egik, kalkan, baca, kosetasi, kose_u, silme, sivri, kemer_halka, tonoz, kutuk_yuvarlak, tam_tur, tk, piramit, mertek, sivri_pencere)
from liman_yapilar import camkare, disk, dosek, kor, fener_as, kemerli_goz, fici, sandik_kutu
SK = '/tmp/claude-0/s/783266936784/scratchpad/ej/karli/yapi/'; os.makedirs(SK, exist_ok=True)
TUNC = dmal(3., .6, renk=2.0, ton=-.35); ALTIN = dmal(3., .6, renk=3.0, ton=-.12); MO = lambda uo=0., r=1., **k: mal('moloz', uo=uo, renk=r, **k); BL = lambda uo=0., r=1., **k: mal('blok', uo=uo, renk=r, **k); SV = lambda uo=0., r=1., **k: mal('siva', uo=uo, renk=r, **k)
for _a in ('egik', 'piramit', 'kulah'):  # bu haritada yapılara aşağıdan bakılır: çatıların altı da çizilir
    def _s(f):
        def g(s, *a, **k): q = f(s, *a, **k); q.ic_gor = s.d < 2; return q
        return g
    globals()[_a] = _s(globals()[_a])
def besik(s, *a, **k): K = Y1.besik(s, *a, **k); [setattr(q, 'ic_gor', s.d < 2) for q in K]; return K
def ubul(y, x, z):  # planda (x, z) noktasına en yakın yol konumu (u)
    a, b = y.p[:-1][:, [0, 2]], y.p[1:][:, [0, 2]]; p = np.array([x, z], float); e = b - a; t = np.clip(((p - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-9), 0, 1); q = a + e * t[:, None]; i = int(((q - p) ** 2).sum(1).argmin()); return float(y.U[i] + t[i] * y.L[i])
SOGUK = np.array([.42, -.30, 0, 0, 0, 0, -.18, -.14, 0, 0])  # dağ taşı: katman renkleri sarıdan griye çekilir (blok, moloz, siva, kesme)
def yasli(y0, y1, alt=.62, lek=.13, ton_=0., genel=1.):  # köşe boyası: dibe doğru kayanın rengine koyulaşan, lekeli taş
    def f(P, N, kat, renk, ton, d): tas = np.isin(kat, (KNO['moloz'], KNO['blok'], KNO['kesme'])); a = ss(y0, y1, P[:, 1] + gur(P[:, 0] * .35, P[:, 2] * .35, 0, 2) * 2.4); l = gur(P[:, 0] * .5, P[:, 1] * .42, P[:, 2] * .5); return np.where(tas, renk * genel * (alt + (1 - alt) * a) * (1 + lek * l), renk * (1 + .08 * l)), np.where(tas, ton + SOGUK[kat] + .13 * l + ton_ * (1 - a), ton)
    return f
def payanda(s, F, prof, en, m=None, **kw):  # prof: [(dışa, yukarı)...] alttan başlayıp duvara dönen kesit
    G = (F[0] + F[1] @ a3(en / 2, 0, 0), np.stack([F[1][:, 2], F[1][:, 1], -F[1][:, 0]], 1)); s.kati(s.prizma(G, prof, 0, en, m or BL(uo=float(s.r.uniform(0, 9)), r=s.r.uniform(.86, 1.02))), sinif='ana', **kw)
def pen_kemer(s, k, L, w=.42, kal=.28, cik=.08, derin=.35, kume=None):  # yuvarlak kemerli pencerelerin çerçevesi (oyukları kabuğun nis listesinde: nisler(L))
    for p in L:
        if s.d == 0: kemerli_goz(s, k, *p[:4], cik=cik, kal=kal, kume=kume, m=KOSE); F = k.cer(p[0] % k.U[-1] if k.kapali else p[0], p[1]); s.kati(s.kutu(F, (0, -.10, .05), (p[2] / 2 + .24, .10, .15), KOSE, yuz='xXyYZ', uzun=0), kume=kume or k.kume)
        else: camkare(s, k, p, derin=derin, kume=kume or k.kume)
nisler = lambda s, L, w=.42: [cam(*p[:5], w=w) for p in L] if s.d == 0 else []
kritik = lambda L: [x for q in L for x in q[2:4]]
def kotlar(s, h, adim, L, alt): V = np.unique(np.concatenate([satir(h, adim, kritik(L), alt), [0.] if s.d < 2 else []])); return np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .16])
def lombard(s, k, u0, u1, v, n, boy=1.0, cik=.17, m=KOSE):  # sıra kemercikli kuşak (Alp kuleleri); uzakta düz bant
    if s.d == 2: return
    w = (u1 - u0) / n; kk = dict(kume=k.kume); t = lambda u: u % k.U[-1] if k.kapali else u; F = k.cer(t((u0 + u1) / 2), v + boy)
    s.kati(s.kutu(F, (0, .11, cik / 2 + .02), ((u1 - u0) / 2, .13, cik / 2 + .03), dict(m, renk=.95), yuz='xXyYZ', uzun=0), **kk)
    if s.d: return
    for i in range(n):
        F = k.cer(t(u0 + (i + .5) * w), v); q = w / 2 - .09; P = [(q, 0)] + [(q * math.cos(a), boy - q - .04 + q * math.sin(a)) for a in np.linspace(0, math.pi, 5)] + [(-q, 0)]; kemer_halka(s, F, P[1:-1], .17, cik, m=m, der=0., **kk)
    for i in range(n + 1): F = k.cer(t(min(max(u0 + i * w, u0 + .12), u1 - .12)), v); s.kati(s.kutu(F, (0, (boy - w / 2) / 2, cik / 2), (.10, (boy - w / 2) / 2 + .05, cik / 2), dict(m, renk=s.r.uniform(.85, 1.1)), yuz='xXyZ', uzun=1), **kk)
def balkon(s, x0, x1, z, y, der=1.8, boy=2.9, kume='balkon', dikme=True, asili=True, no=0, kapali=(), grup=0):
    """ön duvara (z, dışarı -Z) asılı ahşap balkon: hatıllar, eğik destekler, döşeme, dikmeler, çaprazlı tırabzan. kapali: tahtayla kapanmış gözler"""
    d = s.d; kw = dict(kume=kume, grup=grup); L = x1 - x0; n = bol(d, max(2, int(round(L / 2.3))), max(1, int(round(L / 4.6))), 1); X = np.linspace(x0, x1, n + 1); zd = z - der
    if d == 2: s.kati(s.kutu(dik(((x0 + x1) / 2, y + .42, z - der / 2)), (0, 0, 0), (L / 2, .50, der / 2), mal('tahta', serit=(0., 2.4), renk=.55), yuz='xXyYZ', uzun=0), sinif='ana', **kw); return
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
        s.kati(s.kutu(dik(((a + b) / 2, y, z - der / 2 - .03)), (0, 0, 0), ((b - a) / 2, .06, der / 2 + .06), dict(TAHTA, renk=s.r.uniform(.72, .95)), yuz='yYZ' + ('x' if i == n - 1 else '') + ('X' if i == 0 else ''), uzun=0), sinif='ana', **kw); mx = (a + b) / 2
        if d: s.kati(s.kutu(dik((mx, y + .55, zd)), (0, 0, 0), ((b - a) / 2, .42, .05), mal('tahta', serit=(0., .84), renk=.62), yuz='yYzZ', uzun=0), **kw); continue
        for h_, w_ in ((.98, .11), (.22, .08)): kirisle(s, (a, y + h_, zd + .04), (b, y + h_, zd + .04), .09, w_, no=i + no, yuz='yYzZ', **kw)
        if (i + no) in kapali: s.kati(s.kutu(dik((mx, y + boy / 2, zd + .06)), (0, 0, 0), ((b - a) / 2 - .06, boy / 2 - .1, .035), mal('tahta', dik=True, renk=.7), yuz='zZ', uzun=1), **kw)
        else: kirisle(s, (a + .07, y + .26, zd + .04), (b - .07, y + .94, zd + .04), .05, .07, no=2, yuz='yYzZ', **kw); kirisle(s, (b - .07, y + .26, zd + .04), (a + .07, y + .94, zd + .04), .05, .07, no=3, yuz='yYzZ', **kw)
    for i, x in enumerate(X):
        xi = x + (.10 if i == 0 else -.10 if i == n else 0)
        if asili: kirisle(s, (xi, y - .16, z + .1), (xi, y - .16, zd - .22), .17, .22, no=i % 6, yuz='xXyYZ' if d == 0 else 'yZz', **kw); kirisle(s, (xi, y - 1.45, z + .02), (xi, y - .26, zd + .22), .14, .17, no=1, yuz='yYzZ' if d == 0 else 'yzZ', **kw)
        if dikme and (d == 0 or i % 2 == 0): kirisle(s, (xi, y + .05, zd + .06), (xi, y + boy, zd + .06), .14, .14, no=(i * 2) % 6, yuz='yYzZ' if d == 0 else 'yZz', ust=(0, 0, 1), **kw)
    if d == 0:
        for q, x in ((0, x0 + .06), (n, x1 - .06)): kirisle(s, (x, y + .98, z), (x, y + .98, zd), .09, .11, no=q, yuz='yYzZ', **kw); kirisle(s, (x, y + .3, z), (x, y + .9, zd + .1), .05, .07, no=q, yuz='yYzZ', **kw)
        if dikme: [kirisle(s, (a, y + boy - .08, zd + .06), (b, y + boy - .08, zd + .06), .14, .17, no=4, yuz='yYzZ', **kw) for a, b in zip(X[:-1], X[1:])]
def tepegul(s, p, R=.5, grup='cati', kume='cati', bag=None):  # altın alem: küre ve güneş halkası
    F = dik(p); d = s.d; kw = dict(kume=kume, grup=grup, bag=bag); s.kati(s.cevir(F, [(.05, -.4), (.09, .0), (R * .52, .25 * R + .1), (R * .72, .8 * R), (R * .5, 1.35 * R), (.06, 1.6 * R), (.05, 3.4 * R)] if d == 0 else [(.08, -.3), (R * .7, .8 * R), (.07, 3.4 * R)], bol(d, 9, 6, 4), ALTIN), sinif='ana', **kw)
    if d == 0: s.kati(s.boru([a3(*p) + a3(math.sin(a) * R * .95, 4.1 * R + math.cos(a) * R * .95, 0) for a in np.linspace(0, TAU, 13)], .055, ALTIN, 4), **kw)
# ==================================================================== NEF: kubbeli dağ kilisesi, sunak kubbenin altında
def man_nef(d):
    """33 x 18,4 m (apsisle 38), duvar 12,6 m, sırt 19,5 m, kasnaklı külah 38 m. Doğu (-X) ucunda apsis. Yıkılınca kubbe ve çatı uçurumdan yana (-Z) gider, güney duvarı açılır: sunak ve yumurta ortada kalır (bilgi.sunak)"""
    s = YapiL('man_nef', d); r = s.r; hz, x0, x1, h, T = 6.2, -13., 19., 12.6, 1.15; tc, tw, tz = -3., 5.4, 9.2; alt = bol(d, -6., -6., -3.); P = [(x1, hz), (x1, -hz), (tc + tw, -hz), (tc + tw, -tz), (tc - tw, -tz), (tc - tw, -hz), (x0, -hz), (x0, hz), (tc - tw, hz), (tc - tw, tz), (tc + tw, tz), (tc + tw, hz)]; y = Yol(P, pah=.10 if d == 0 else 0, ekle=bol(d, 3.6, None, None)); u = lambda x, z: ubul(y, x, z)
    pn = [(u(x, q * hz), 4.4, 1.45, 5.4, r.uniform(.45, .85)) for q in (-1, 1) for x in (16.9, 12.8, 8.65, 4.5, -10.7)] + [(u(tc, q * tz), 3.3, 2.5, 7.2, .62) for q in (-1, 1)] + [(u(tc + a, q * tz), 3.9, .95, 4.6, .9) for q in (-1, 1) for a in (-3.2, 3.2)]; pn = [(p[0], p[1], p[2], p[3], p[4] if (p[0] * 1.7) % 1 > .12 else .3) for p in pn]
    kp = (u(x1, 0) - 1.3, u(x1, 0) + 1.3, 0., 4.4, .7, mal('tahta', dik=True, renk=.55), 0); nis = nisler(s, pn) + ([kp] if d == 0 else []); ap_ = (u(x0, 0) - 3.4, u(x0, 0) + 3.4, .0, 8.4); V = kotlar(s, h, bol(d, 1.2, 6.3, 99), nis + [ap_] if d < 2 else [], alt)
    k = s.kabuk(y.yuz(V, lambda v: .20 if v < .3 else 0), y.yuz(V, -T), y.U, V, dis=BL(.8, .96), ic=SV(r=.9), nis=nis, delik=[ap_] if d < 2 else [], kapali=True, pah=y.pah, yuzluk=3, blok=1.25)
    pen_kemer(s, k, pn, kal=.34, cik=.12)
    for q in (-1, 1):  # payandalar: iki basamaklı, eğik karlı omuzlar
        for x in (18.6, 14.85, 10.7, 6.55, -8.95, -12.5): payanda(s, k.cer(u(x, q * hz), .05), [(0, alt), (2.3, alt), (2.1, 3.6), (1.45, 4.9), (1.35, 7.6), (.62, 9.0), (.58, 10.0), (0, 11.2)] if d < 2 else [(0, alt), (2.2, alt), (1.3, 5.), (0, 11.)], 1.05)
        for x in (tc - tw + .55, tc + tw - .55): payanda(s, k.cer(u(x, q * tz), .05), [(0, alt), (1.9, alt), (1.7, 4.2), (1.0, 5.6), (.95, 9.0), (0, 11.0)] if d < 2 else [(0, alt), (1.8, alt), (0, 11.)], 1.15)
    if d < 2:
        silme(s, k, 3.2, cik=.13, h=.34); kn = [u(*p) for p in P]
        for a, b, n in ((u(2.6, -hz), u(18.9, -hz), 15), (u(-8.6, -hz), u(-12.9, -hz), 4), (u(-12.9, hz), u(-8.6, hz), 4), (u(2.6, hz), u(18.9, hz), 15), (u(tc + tw - .1, -tz), u(tc - tw + .1, -tz), 10), (u(tc - tw + .1, tz), u(tc + tw - .1, tz), 10), (u(x1, 6.1), u(x1, -6.1), 11)):
            a, b = min(a, b), max(a, b); lombard(s, k, a, b, h - 1.45, n, 1.05)
    if d == 0: kosetasi(s, k, [q for q, p in zip(kose_u(y), range(99)) if True][:12], 0., h - 1.6, h=.6)
    # çatılar ve kalkanlar
    rh, rt = 6.9, 6.0; bs = dict(mm='arduvaz', cok=.08); besik(s, (x1 - x0) / 2, hz, h + .1, rh, sacak=.55, yan_s=.12, nu=7, nv=4, cx=(x0 + x1) / 2, **bs); besik(s, tz + .1, tw, h + .1, rt, sacak=.5, yan_s=.12, nu=4, nv=4, cx=tc, eksen=1, **bs)
    for F, w, hh, no in ((dik((x1, h, 0), PI2), 2 * hz + .1, rh + .7, 3), (dik((x0, h, 0), -PI2), 2 * hz + .1, rh + .7, 3), (dik((tc, h, -tz), 0), 2 * tw + .1, rt + .7, 3), (dik((tc, h, tz), math.pi), 2 * tw + .1, rt + .7, 3)):
        kalkan(s, F, w, hh, .8, BL(3. + no, .96), n=no, kume='kalkan')
        if d < 2 and hh < 7.: s.kati([s.camli([F[0] + F[1] @ a3(math.sin(-a) * R_, 2.5 + math.cos(a) * R_, .03) for a, R_ in ((b0, .0), (b0, .72), (b1, .72), (b1, .0))], .8, i) for i in range(8) for b0, b1 in ((TAU * i / 8, TAU * (i + 1) / 8),)], kume='kalkan'); (kemer_halka(s, F, [(math.cos(a) * .74, 2.5 + math.sin(a) * .74) for a in np.linspace(-.5 * math.pi, 1.5 * math.pi, 13)], .26, .12, kume='kalkan') if d == 0 else None)
    if d == 0:  # batı kapısı: iç içe üç kemer, üstünde gül pencere, basamak
        F = k.cer(u(x1, 0), .02)
        for i in range(3): w = 1.3 + .34 * i; kemer_halka(s, F, [(w, 0)] + [(w * math.cos(a), 3.1 + w * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(-w, 0)], .30, .30 - .10 * i, m=dict(KEMER, renk=(.75, 1.05, .8)[i]))
        G = k.cer(u(x1, 0), 8.0); s.kati([s.camli([G[0] + G[1] @ a3(math.sin(-a) * R_, math.cos(a) * R_, .03) for a, R_ in ((b0, .0), (b0, 1.5), (b1, 1.5), (b1, .0))], .8, i) for i in range(12) for b0, b1 in ((TAU * i / 12, TAU * (i + 1) / 12),)]); kemer_halka(s, G, [(math.cos(a) * 1.55, math.sin(a) * 1.55) for a in np.linspace(-.5 * math.pi, 1.5 * math.pi, 19)], .40, .20); [s.kati(s.kutu((G[0] + G[1] @ a3(0, 0, .07), don(G, 2, a)[1]), (0, .75, 0), (.05, .75, .06), dict(KOSE, renk=.7), yuz='xXZ', uzun=1)) for a in np.arange(6) * TAU / 6]; s.kati(s.cevir(G, [(0, .02)], 6, KOSE)) if False else None
        for i in range(3): s.kati(s.kutu(F, (0, .30 - .16 * i - .10, .55 + .42 * i), (2.1 + .3 * i, .12, .5), DOSEME, pah=.03, yuz='xXYZ', uzun=0), kume='sabit', bag='sabit')
    # apsis: beş yüzlü, altında cüce kemer dizisi
    ya = Yol([(x0 + .5, -5.1), (x0 - 3.2, -4.5), (x0 - 5.5, -1.85), (x0 - 5.5, 1.85), (x0 - 3.2, 4.5), (x0 + .5, 5.1)], kapali=False); ha = 9.6; pa = [((ya.U[i] + ya.U[i + 1]) / 2, 3.6, 1.05, 4.0, 1.) for i in (1, 2, 3)]; na = nisler(s, pa); Va = kotlar(s, ha, bol(d, 1.2, 6., 99), na, alt); kA = s.kabuk(ya.yuz(Va, lambda v: .16 if v < .3 else 0), ya.yuz(Va, -.95), ya.U, Va, dis=BL(5.5, .98), ic=SV(r=.9), nis=na, kume='apsis', blok=1.1); pen_kemer(s, kA, pa, kal=.3, cik=.1)
    if d < 2: silme(s, kA, 2.6, cik=.12, h=.3); [lombard(s, kA, ya.U[i] + .05, ya.U[i + 1] - .05, ha - 1.35, 4, .95) for i in range(5)]
    q = [a3(p[0], ha - .1, p[2]) + a3(m[0], 0, m[2]) * .5 for p, m in zip(ya.p, ya.m)]; tp = a3(x0 + .2, ha + 4.3, 0); kv = bol(d, 3, 2, 1)
    for a, b in zip(q[:-1], q[1:]):  # apsis çatısı: dilimler
        for j in range(kv): t0, t1 = j / kv, (j + 1) / kv; f = lambda p, t: p + (tp - p) * t + a3(0, .25 * math.sin(math.pi * t), 0); p4 = [f(a, t0), f(b, t0), f(b, t1), f(a, t1)]; w0, w1 = np.linalg.norm(b - a) * (1 - t0), np.linalg.norm(b - a) * (1 - t1); H = np.linalg.norm(tp - (a + b) / 2); s.kati([s._y(p4, mal('arduvaz'), np.array([[-w0 / 2, t0 * H], [w0 / 2, t0 * H], [w1 / 2, t1 * H], [-w1 / 2, t1 * H]]) / 6. + 1.)], kume='apsis', grup='cati', sinif='ana')
        s.kati([s._y([b, a, a - a3(0, .3, 0) - (a - a3(x0, a[1], 0)) * .05, b - a3(0, .3, 0) - (b - a3(x0, b[1], 0)) * .05][::-1] if False else [a - a3(0, .28, 0), b - a3(0, .28, 0), b, a], mal('tahta', serit=(0, .24), renk=.7), np.array([[0, 0], [np.linalg.norm(b - a), 0], [np.linalg.norm(b - a), .24], [0, .24]]) / 4.8)], kume='apsis', grup='cati') if d < 2 else None
    # kasnak ve taş külah
    R, n, yk, hk = 4.7, bol(d, 12, 12, 8), 14.4, 26.6; yy = Yol([(x + tc, z) for x, z in halka(R, n, 0.)]); Lk = yy.U[-1]; pk = [((i + .5) / n * Lk, 21.0, .62, 3.5, .9 if i % 3 else .4) for i in range(n)]; nk = nisler(s, pk, .4); Vk = np.array([yk, 16., 17.4, 18.6, 19.8, 21.0, 22.2, 23.4, 24.5, 25.5, hk]) if d == 0 else np.array([yk, 20.4, hk]) if d == 1 else np.array([yk, hk]); kk_ = s.kabuk(yy.yuz(Vk, 0), yy.yuz(Vk, -.8), yy.U, Vk, dis=BL(2., 1.03), ic=SV(r=.8), nis=nk, kapali=True, pah=set(), kume='kasnak', blok=1.1, yumusak=25)
    if d == 0:
        for i in range(n):  # kör kemerler: her yüz bir kemer, köşelerde ince sütunlar
            F = kk_.cer((i + .5) / n * Lk, 20.4); w = Lk / n / 2 - .13; kemer_halka(s, F, [(w, 0)] + [(w * math.cos(a), 3.6 + w * math.sin(a)) for a in np.linspace(0, math.pi, 6)] + [(-w, 0)], .16, .15, m=KOSE, kume='kasnak'); kemerli_goz(s, kk_, *pk[i][:4], cik=.06, kal=.16, kume='kasnak', m=KOSE); C = yy.p[i] + yy.m[i] * .05; s.kati(s.boru([C + a3(0, 20.2, 0), C + a3(0, 24.1, 0)], .12, dict(KOSE, renk=.9), 5), kume='kasnak')
    elif d == 1: [camkare(s, kk_, p, derin=.5, kume='kasnak') for p in pk[::2]]
    if d < 2: silme(s, kk_, 19.9, cik=.2, h=.3); silme(s, kk_, hk - .45, cik=.28, h=.4)
    kulah(s, R - .05, hk + .2, 10.8, n, sacak=.55, merkez=(tc, 0), kume='kule'); tepegul(s, (tc, hk + 11., 0), .42, kume='kule')
    # içerisi: döşeme, sunak, mumlar (çatı açılınca görünür)
    sb = dict(kume='sabit', bag='sabit'); ft = .30; ks = lambda m: dict(m, ton=m['ton'] + 252000.); m = ks(dict(DOSEME, renk=.8))  # yan 252: kar tutmaz (çatı yeni açıldı)
    if d == 0: dosek(s, lambda z: (x0 + .2, x1 - T + .2), -hz + T - .3, hz - T + .3, ft, m=m, sira=1.2, par=6., sinif='ana', **sb); [dosek(s, lambda z: (tc - tw + T - .3, tc + tw - T + .3), a, b, ft + .01, m=m, sira=1.2, par=5., sinif='ana', **sb) for a, b in ((-tz + T - .3, -hz + T), (hz - T, tz - T + .3))]
    else: s.kati(s.dortgen([(x0 - 3.5, ft, hz - .6), (x1 - .5, ft, hz - .6), (x1 - .5, ft, -hz + .6), (x0 - 3.5, ft, -hz + .6)], ks(BL(r=.7))), sinif='ana', **sb)
    for i, rr in enumerate((3.5, 2.75, 2.0)): yb = ft + .24 * i; s.kati(s.cevir(dik((tc, yb, 0)), [(rr, 0), (rr, .24)], bol(d, 20, 10, 6), ks(KAPAK), yum=False), sinif='ana', **sb); disk(s, rr, yb + .24, bol(d, 20, 10, 6), ks(dict(DOSEME, renk=.9)), cx=tc, cz=0., sinif='ana', **sb)
    s.kati(s.kutu(dik((tc, ft + .72 + .5, 0)), (0, 0, 0), (1.05, .5, .55), ks(KOSE), pah=.05 if d == 0 else 0, yuz='xXzZ', uzun=0), sinif='ana', **sb); s.kati(s.kutu(dik((tc, ft + .72 + 1.08, 0)), (0, 0, 0), (1.35, .09, .78), ks(dict(KAPAK, renk=1.15)), pah=.03 if d == 0 else 0, yuz='xXyYzZ', uzun=0), sinif='ana', **sb)
    if d < 2:
        for a, b in ((-2.1, -2.0), (2.1, -2.0), (-2.1, 2.0), (2.1, 2.0)): s.kati(s.cevir(dik((tc + a, ft + .24, b)), [(.26, 0), (.06, .12), (.05, 1.5), (.17, 1.6), (.17, 1.66)], bol(d, 7, 4, 3), TUNC), **sb); s.kati(s.cevir(dik((tc + a, ft + 1.9, b)), [(.055, 0), (.05, .28), (0, .34)], 4, dict(CAM, renk=2.), yum=False) if False else s.kutu(dik((tc + a, ft + 2.02, b)), (0, 0, 0), (.05, .13, .05), CAM, yuz='xXzZ', e=1.), **sb)
        for z in (-hz + T + .02, hz - T - .02):  # iç duvar ayakları (kırılınca görünen sahne)
            for x in (6.55, 10.7, 14.85): s.kati(s.kutu(dik((x, 4.2, z)), (0, 0, 0), (.42, 4.2, .28), dict(KOSE, renk=.8), yuz='xXzZ', uzun=1), kume='duvar')
    s.carp = carp_duz([dict(t='d', x=(x0 + x1) / 2, z=0, hx=(x1 - x0) / 2, hz=hz + .5, a=0, y0=-6., y1=h), dict(t='c', x=(x0 + x1) / 2, z=0, hx=(x1 - x0) / 2, hz=hz + .5, a=0, y0=h - .3, y1=h + rh, g=1), dict(t='d', x=tc, z=0, hx=tw, hz=tz + .3, a=0, y0=-6., y1=h), dict(t='c', x=tc, z=0, hx=tz + .1, hz=tw + .5, a=math.pi / 2, y0=h - .3, y1=h + rt, g=1), dict(t='s', x=x0 - .4, z=0, r=5.1, y0=-6., y1=ha + 1.), dict(t='s', x=tc, z=0, r=R + .2, y0=h, y1=hk + .3), dict(t='k', x=tc, z=0, r=R + .6, y0=hk, y1=hk + 10.8)])
    s.ates = [[tc, 15., -tz + 1., 3.], [10, h + 4, 0, 3.2], [-9, h + 4, 0, 2.6], [tc, 24, 0, 2.4]]; s.boy_ref = 19.; a_ = r.uniform(0, 6)
    s.kutuk = lambda x, yv, z: yv < ((7.4 + 1.6 * math.sin(x * .7 + a_) + .8 * math.sin(x * 2.1)) if z > 3.2 else (1.1 + .8 * math.sin(x * 1.1 + a_)) if z < -3.2 else 3.6 + 1.2 * math.sin(z * 1.3)); s.parca = dict(duvar=36, cati=18, kasnak=12, kule=8, apsis=9, kalkan=8); s.bilgi = dict(can=620, dumansiz=1, devril=[0, -1], sunak=[tc, round(ft + .72 + 1.17, 2), 0]); return s
PI2 = math.pi / 2
BOYA['man_nef'] = yasli(-5., 7., .70)
# ==================================================================== ÇAN KULESİ
CK = dict(yb=28.4, ym=32.15)  # çanın ağız kotu ve sallandığı eksenin kotu
def can_kulesi(d):
    """46 m kare çan kulesi: kemercik kuşaklı katlar, açıklıklar yukarı çıktıkça büyür; 27,4-35 m arasında dört yana açık çan odası, 3 m'lik tunç çan (grup 'doner': sallanır, ekseni yerel Z), üstünde sekizgen taş külah"""
    s = YapiL('can_kulesi', d); r = s.r; w = 4.0; T = 1.15; alt = bol(d, -9., -9., -5.); Hs = 35.2; ye, yu = 27.4, 33.9; y = Yol(dortgen(w, w), pah=.12 if d == 0 else 0, ekle=bol(d, 2.7, None, None)); L = y.U[-1]; yz = [L * (i + .5) / 4 for i in range(4)]; K4 = [L * i / 4 for i in range(4)]
    f = lambda v: .95 * max(0., 1 - max(v, -3.) / 5.2) ** 1.5 if v < 5.2 else 0.; ac = [(q - 1.95, q + 1.95, ye, yu) for q in yz] if d < 2 else []
    pn = [(q, 5.6, .5, 2.2, .7 if i in (0, 1) else .2) for i, q in enumerate(yz)] + [(q, 12.4, .8, 2.7, .8) for q in yz] + [(q + a, 19.6, .86, 3.4, .9) for q in yz for a in (-.72, .72)]; nis = nisler(s, pn, .5) + ([(yz[3] - 1.05, yz[3] + 1.05, .0, 3.2, .7, mal('tahta', dik=True, renk=.5), 0)] if d == 0 else []); V = kotlar(s, Hs, bol(d, 1.2, 9., 99), nis + ac if d < 2 else [], alt)
    k = s.kabuk(y.yuz(V, f), y.yuz(V, lambda v: -T + .0), y.U, V, dis=BL(1.3, 1.02), ic=MO(r=.7), nis=nis, delik=ac, kapali=True, pah=y.pah, kume='duvar', yuzluk=4, ic_gor=d < 2, blok=1.15); kc = dict(kume='duvar'); pen_kemer(s, k, pn, kal=.26, cik=.10)
    if d == 0: [s.kati(s.boru([k.yer(q, 19.62, .16), k.yer(q, 21.9, .16)], .13, KOSE, 6), **kc) for q in yz]
    if d < 2:  # kat silmeleri, kemercik kuşakları, köşe pilasterleri
        for v0, v1 in ((4.6, 10.2), (10.9, 17.6), (18.3, 25.6)):
            silme(s, k, v0 - .35 if v0 > 5 else 4.3, cik=.20, h=.4)
            for q in K4: lombard(s, k, q + .75, q + L / 4 - .75, v1 - 1.1, 7 if d == 0 else 1, 1.05, cik=.18)
            for q in yz:
                for a in (-1, 1): s.kati(s.kutu(k.cer(q + a * (w - .42), (v0 + v1) / 2), (0, 0, .09), (.42, (v1 - v0) / 2 + .1, .10), BL(q, .98), yuz='xXZ', uzun=1), sinif='ana' if d == 0 else 'ayrinti', **kc)
        silme(s, k, 26.2, cik=.34, h=.6); silme(s, k, Hs - .5, cik=.42, h=.7)
        for q in yz:  # çan odası kemerleri: ardı boş
            F = k.cer(q, ye); R_ = 1.95; ys = yu - ye - R_; ic_ = [(R_ * math.cos(a), ys + R_ * math.sin(a)) for a in np.linspace(0, math.pi, bol(d, 10, 6, 3) + 1)]; (kemer_halka(s, F, [(R_, -.02)] + ic_ + [(-R_, -.02)], .44, .16, m=KEMER, **kc) if d == 0 else None); Y = []; mm = BL(q * .3, .92)
            for w_ in (-1, 1):
                A = [p for p in ic_ if p[0] * w_ >= -1e-6]; A = A if w_ > 0 else A[::-1]
                for a, b in zip(A[:-1], A[1:]):
                    for zz in (0., -T + .04): Q = [F[0] + F[1] @ a3(*p, zz - .02) for p in ((a[0], a[1]), (w_ * R_, a[1]), (w_ * R_, b[1] + .02), (b[0], b[1]))]; Q = Q if (w_ > 0) == (zz == 0.) else Q[::-1]; Y.append(s._y(Q, mm, np.array([((p - F[0]) @ F[1][:, 0] + 3, (p - F[0]) @ F[1][:, 1]) for p in Q]) / 9.6))
                    q0, q1 = F[0] + F[1] @ a3(*a, -.02), F[0] + F[1] @ a3(*b, -.02); q2, q3 = F[0] + F[1] @ a3(*b, -T), F[0] + F[1] @ a3(*a, -T); Q = [q0, q1, q2, q3]; n_ = np.cross(q1 - q0, q3 - q0); Q = Q if n_ @ (F[0] + F[1] @ a3(0, ys, -.5) - q0) > 0 else Q[::-1]; Y.append(s._y(Q, dict(KOSE, renk=.8), np.array([[0, 0], [.5, 0], [.5, .55], [0, .55]]) / 4.8))
            s.kati(Y, sinif='ana', **kc); (s.kati(s.kutu(F, (0, .42, -.45), (R_, .42, .22), dict(KAPAK, renk=.95), yuz='yYzZ', uzun=0), **kc) if d == 0 else None)
    else: [s.kati(s.dortgen([k.yer(q + a, b, -.12) for a, b in ((-1.7, ye + .2), (1.7, ye + .2), (1.7, yu - .5), (-1.7, yu - .5))], KARA), **kc) for q in yz]
    if d < 2: s.kati(s.dortgen([(w - 1, ye - .05, w - 1), (w - 1, ye - .05, -w + 1), (-w + 1, ye - .05, -w + 1), (-w + 1, ye - .05, w - 1)], dict(DOSEME, renk=.6)), sinif='ana', **kc)
    # çan: 3 m, ağzında kalın dudak, omuzda kuşaklar; meşe boyunduruk (yerel Z boyunca) iki yatakta döner
    yb, ym = CK['yb'], CK['ym']; kz = dict(kume='zil', bag='zil', grup='doner'); pr = [(1.50, 0), (1.44, .16), (1.24, .42), (1.05, .95), (.92, 1.5), (.82, 1.98), (.66, 2.28), (.34, 2.46), (0, 2.5)]; s.kati(s.cevir(dik((0, yb, 0)), pr if d == 0 else [(1.5, 0), (1.05, .9), (.8, 2.), (0, 2.5)] if d == 1 else [(1.5, 0), (.75, 2.1), (0, 2.5)], bol(d, 22, 11, 6), TUNC), sinif='ana', **kz)
    if d < 2:
        s.kati(s.cevir(dik((0, yb, 0)), [(1.38, .02), (.98, .95), (.72, 2.1), (0, 2.3)], bol(d, 14, 7, 4), dict(KARA)), **kz); s.kati(s.kutu(dik((0, ym - .02, 0)), (0, 0, 0), (.24, .30, 2.35), KIRIS(1, renk=.8), yuz='xXyYzZ', uzun=2), sinif='ana', **kz); s.kati(s.kutu(dik((0, ym - .62, 0)), (0, 0, 0), (.16, .5, .42), DEMIR, yuz='xXzZ'), **kz)
        TOK = dict(DEMIR, ton=DEMIR['ton'] + 251000.); s.kati(s.boru([(0, yb + 2.2, 0), (0, yb + .18, 0)], .07, TOK, 5), **kz); s.kati(s.cevir(dik((0, yb + .05, 0)), [(0, -.26), (.2, -.12), (.2, .1), (0, .26)], 7, TOK), **kz)  # yan 251: tokmak, çandan ayrı salınır
        for z in (-2.45, 2.45): kirisle(s, (-w + .7, ym - .30, z), (w - .7, ym - .30, z), .34, .40, no=3, **kc)
    if d == 0: s.kati(s.boru([(math.sin(a) * 1.25, yb + .37, math.cos(a) * 1.25) for a in np.linspace(0, TAU, 21)], .035, TUNC, 3), **kz); s.kati(s.boru([(math.sin(a) * .87, yb + 1.86, math.cos(a) * .87) for a in np.linspace(0, TAU, 17)], .035, TUNC, 3), **kz); s.kati(s.boru([(.55, ym - .1, -1.9), (.62, yb - 1.4, -1.9)], .03, IPM_, 3), kume='zil', bag='zil')
    # sekizgen kasnak ve taş külah; dört köşede küçük kuleler
    n = 8; Rk = 3.55; yy = Yol(halka(Rk / math.cos(math.pi / 8), n)); hk = Hs + 2.6; Vk = np.array([Hs + .2, Hs + 1.4, hk]) if d == 0 else np.array([Hs + .2, hk]); kd = s.kabuk(yy.yuz(Vk, 0), yy.yuz(Vk, -.7), yy.U, Vk, dis=BL(4., 1.), kapali=True, kume='kulah', blok=1.3, yumusak=20); (silme(s, kd, 2.6 - .4, cik=.2, h=.35) if False else None)
    kulah(s, Rk - .1, hk + .15, 8.6, n, sacak=.55, kume='kulah', mm='arduvaz'); tepegul(s, (0, hk + 8.6, 0), .40, kume='kulah')
    if d < 2:
        for a in (-1, 1):
            for b in (-1, 1): F = dik((a * (w - .55), Hs + .18, b * (w - .55))); s.kati(s.cevir(F, [(.62, 0), (.62, 1.35), (.72, 1.4), (.70, 1.6), (0, 3.6)] if d == 0 else [(.62, 0), (.66, 1.5), (0, 3.6)], bol(d, 8, 5, 4), BL(r=1.), yum=False), sinif='ana', kume='kulah')
    if d == 0: kosetasi(s, k, kose_u(y), 0., 4.2, h=.7)
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=w + .3, hz=w + .3, a=0, y0=-9., y1=ye), dict(t='d', x=0, z=0, hx=w + .3, hz=w + .3, a=0, y0=yu, y1=Hs + .4)] + [dict(t='d', x=a * 3., z=b * 3., hx=1.05, hz=1.05, a=0, y0=ye, y1=yu) for a in (-1, 1) for b in (-1, 1)] + [dict(t='s', x=0, z=0, r=1.4, y0=yb, y1=ym + .4), dict(t='k', x=0, z=0, r=Rk + 1., y0=Hs + .3, y1=hk + 8.8)])
    s.ates = [[0, 28, 0, 2.], [0, 37, 0, 2.2], [0, 20.5, -w - .2, 1.4], [0, 13, w, 1.4]]; s.boy_ref = 35.; s.parca = dict(duvar=44, kulah=9); s.bilgi = dict(can=520, zil=[0, round(yb + 1.2, 2), 0], eksen=[0, ym], sallan=1); return s
IPM_ = dmal(2.4, .06); BOYA['can_kulesi'] = yasli(-6., 9., .72)
# ==================================================================== REVAK, HÜCRELER
def man_revak(d):
    """revak dizisi, 12 m: önü (-Z) beş kemerli, arkası duvar; alttaki istinadın üstünde ya da avlunun çevresinde. Üstünde tek yana eğik padavra çatı"""
    s = YapiL('man_revak', d); r = s.r; hx, z0, z1, h = 6., -2.3, 2.3, 4.5; n = 5; L = 2 * hx; w = .92; ys = 2.5; yf = Yol([(hx, z0), (-hx, z0)], kapali=False); ac = [(L * (i + .5) / n - w, L * (i + .5) / n + w, .75, ys + w) for i in range(n)]
    V = np.array([-2.4 if d < 2 else -1., 0., .75, 1.6, ys, ys + w, h]) if d < 2 else np.array([-1., h]); k = s.kabuk(yf.yuz(V, 0), yf.yuz(V, -.55), yf.U, V, dis=BL(1., .98), ic=BL(3., .8), delik=ac if d < 2 else [], ic_gor=d < 2, blok=1.3)
    if d == 2: [s.kati(s.dortgen([k.yer(a, .75, -.05), k.yer(b, .75, -.05), k.yer(b, ys + .5, -.05), k.yer(a, ys + .5, -.05)], dict(KARA, renk=.22))) for a, b, *_ in ac]
    else:
        for i in range(n):
            F = k.cer((ac[i][0] + ac[i][1]) / 2, .75); ic_ = [(w * math.cos(a), ys - .75 + w * math.sin(a)) for a in np.linspace(0, math.pi, bol(d, 8, 4, 2) + 1)]; (kemer_halka(s, F, [(w, ys - .85)] + ic_ + [(-w, ys - .85)], .26, .08, m=KOSE) if d == 0 else None); Y = []; mm = BL(i * 1.1, .92)
            for q in (-1, 1):
                A = [p for p in ic_ if p[0] * q >= -1e-6]; A = A if q > 0 else A[::-1]
                for a, b in zip(A[:-1], A[1:]):
                    for zz in (0., -.55): Q = [F[0] + F[1] @ a3(*p, zz - .01) for p in ((a[0], a[1]), (q * w, a[1]), (q * w, b[1] + .02), (b[0], b[1]))]; Q = Q if (q > 0) == (zz == 0.) else Q[::-1]; Y.append(s._y(Q, mm, np.array([((p - F[0]) @ F[1][:, 0] + 3, (p - F[0]) @ F[1][:, 1]) for p in Q]) / 9.6))
            s.kati(Y, sinif='ana')
        for i in range(1, n):  # çift sütunlar
            x = hx - L * i / n; [s.kati(s.boru([(x, .75, z0 + .28 + q * .15), (x, ys - .2, z0 + .28 + q * .15)], .10, dict(KOSE, renk=r.uniform(.8, 1.1)), 5), kume='duvar') for q in (-1, 1)] if False else None
            if d == 0: F = k.cer(L * i / n, ys - .16); s.kati(s.kutu(F, (0, 0, -.26), (.24, .09, .36), dict(KOSE, renk=1.05), yuz='xXyYZ', uzun=0)); s.kati(s.kutu(k.cer(L * i / n, .82), (0, 0, -.26), (.24, .07, .34), dict(KOSE, renk=1.), yuz='xXYZ', uzun=0))
        s.kati(s.kutu(k.cer(L / 2, .75), (0, .05, -.25), (hx, .05, .36), KAPAK, yuz='yYZz', uzun=0), sinif='ana')
    yb = Yol([(-hx, z1), (hx, z1)], kapali=False); Vb = np.array([-2.4, 0., 1.5, 3., h + 1.5]) if d == 0 else np.array([-1., h + 1.5]); s.kabuk(yb.yuz(Vb, 0), yb.yuz(Vb, -.5), yb.U, Vb, dis=MO(4., .9), ic=MO(5., .62), ic_gor=d < 2, blok=1.6)
    if d < 2:  # arka duvarda kapı ve ışıklı pencereler, ikinci gözde asılı fener
        F = dik((0, 0, z1 - .5), 0); [s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .03) for a, b in ((x - .4, 1.3), (x + .4, 1.3), (x + .4, 2.5), (x - .4, 2.5))], CAM, uv=[(0, 3.55 / 4.8), (.16, 3.55 / 4.8), (.16, 4.55 / 4.8), (0, 4.55 / 4.8)], e=e)) for x, e in ((-4.7, .8), (-2.5, .04), (2.3, .7), (4.7, .03))]; s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .03) for a, b in ((-.55, .02), (.55, .02), (.55, 2.2), (-.55, 2.2))], mal('tahta', dik=True, renk=.55)))
    if d == 0: [fener_as(s, (x, 3.75, 0.), .46, kume='duvar') for x in (-2.4, 2.4)]
    for q in (-1, 1): F = dik((q * hx, 0, 0), q * PI2); C = [(-2.3 if q > 0 else 2.3, -2.), (2.3 if q > 0 else -2.3, -2.), (2.3 if q > 0 else -2.3, h if q < 0 else h + 1.5), (-2.3 if q > 0 else 2.3, h + 1.5 if q < 0 else h)]; C = C if q > 0 else C[::-1]; s.kati(s.prizma(F, [(-2.3, -2.), (2.3, -2.), (2.3, h if q > 0 else h + 1.5), (-2.3, h + 1.5 if q > 0 else h)] if q > 0 else [(-2.3, -2.), (2.3, -2.), (2.3, h + 1.5), (-2.3, h)], -.45, .02, MO(6. + q, .9), kapak=(True, d < 2), yan=False), sinif='ana') if False else None
    s.kati(s.dortgen([(-hx, .02, z1 - .4), (hx, .02, z1 - .4), (hx, .02, z0 + .5), (-hx, .02, z0 + .5)], dict(DOSEME, renk=.8), uv=np.array([[0, 0], [12, 0], [12, 1.2], [0, 1.2]]) / 4.8 + [0, 2.3 / 4.8]), kume='sabit', bag='sabit', sinif='ana')
    e = .36; o = a3(hx + .3, h - .28, z0 - .75); egik(s, o, (-1, 0, 0), (0, e, 1), L + .6, 5.9 * math.hypot(1, e) * .93, .16, 'padavra', nu=bol(d, 5, 1, 1), nv=bol(d, 3, 1, 1), cok=.05)
    if d == 0: [kirisle(s, (x, h - .32, z0 - .55), (x, h + 1.35, z1 - .1), .13, .16, no=int(x * 2) % 6, yuz='XxyzZ', kume='cati', grup='cati') for x in np.arange(-hx + .5, hx, 1.2)]
    s.carp = carp_duz([dict(t='d', x=0, z=z0 + .3, hx=hx, hz=.35, a=0, y0=-2.4, y1=h), dict(t='d', x=0, z=z1 - .25, hx=hx, hz=.3, a=0, y0=-2.4, y1=h + 1.4), dict(t='d', x=0, z=0, hx=hx, hz=2.9, a=0, y0=h, y1=h + 1.2, g=1)]); s.ates = [[-3, 4, 0, 1.8], [3, 4, 0, 1.8]]; s.boy_ref = 5.; s.kutuk = lambda x, yv, z: yv < .7 + .5 * math.sin(x * 1.3) + (1.6 if z > 1 else 0); s.parca = dict(duvar=16, cati=8); s.bilgi = dict(can=110, devril=[0, 1]); return s
BOYA['man_revak'] = yasli(-3., 2., .8)
def _oyma(s, k, u, v0, en, boy, der=1.5):  # istinattaki yüksek kör kemer: (nis, süs)
    return (u - en / 2, u + en / 2, v0, v0 + boy, der, MO(u, .42), 0)
def man_hucre(d):
    """manastırın keşiş hücreleri: uçurumun ağzında 26 x 12 m, kökü 19 m aşağı inen kemerli eğik istinat, üstünde dört kat ve üç sıra asılı ahşap balkon, kırma çatı. Kayanın devamı gibi yükselir"""
    s = YapiL('man_hucre', d); r = s.r; hx, hz = 13., 6.; alt = bol(d, -19., -19., -19.); T = 1.2; y = Yol(dortgen(hx, hz), pah=.12 if d == 0 else 0, ekle=bol(d, 4., None, None)); u = lambda x, z: ubul(y, x, z); ka = [(u(x, -hz), -15.5, 3.9, 12.6) for x in (-9.3, -3.1, 3.1, 9.3)] + [(u(q * hx, 0), -13., 3.4, 10.) for q in (-1, 1)]; nis = [_oyma(s, None, *q) for q in ka] if d < 2 else []; ps = [(u(x, -hz), v, .5, 1.1, .7) for x, v in ((-12, -4.), (-6.2, -6.8), (0, -4.2), (6.2, -7.4), (12, -3.6), (-6.2, -1.9), (6.2, -1.7), (0, -9.))]
    V = kotlar(s, 0., bol(d, 1.3, 6.4, 99), nis + (nisler(s, ps, .35)), alt); f = lambda v: .105 * -v; k = s.kabuk(y.yuz(V, f), y.yuz(V, -T), y.U, V, dis=MO(2.2, .92), nis=nis + nisler(s, ps, .35), kapali=True, pah=y.pah, kume='taban', yuzluk=3, blok=1.3, ust=KAPAK)
    if d < 2: [kemerli_goz(s, k, *q, cik=.14, kal=.55, kume='taban', m=dict(KEMER, renk=.9)) for q in ka]
    if d == 0: [pencere(s, k, *p[:4], cita=False) for p in ps]
    if d < 2:
        for x in (-12.4, -6.2, 0., 6.2, 12.4): payanda(s, k.cer(u(x, -hz), .0) if False else dik((x, 0, -hz), 0), [(0, alt), (3.3, alt), (1.5, -5.5), (.75, -1.6), (0, -.5)], 1.25, MO(x, .9), kume='taban')
    kh = 3.25; pen = [[(1, (i + .5) / 8, .55 if i % 2 == 0 else .0 + .95, 1.0 if i % 2 else 1.05, 1.25 if i % 2 else 2.0, r.uniform(.5, 1.) if r.random() < .75 else .03) for i in range(8)] + [(a, t, .95, .85, 1.2, r.uniform(.4, .9)) for a in (0, 2) for t in (.25, .7)] + [(3, t, .95, .85, 1.2, .6) for t in (.15, .5, .85)] for _ in range(4)]
    # iki taş kat, iki sıvalı kat
    en = [2 * hz, 2 * hx, 2 * hz, 2 * hx]; kn = [0, en[0], en[0] + en[1], 2 * en[0] + en[1]]; tas = 2 * kh; yt = Yol(dortgen(hx, hz), pah=.10 if d == 0 else 0, ekle=bol(d, 4.4, None, None)); pt = [(ubul(yt, *[(hx, hz - en[0] * t), (hx - en[1] * t, -hz), (-hx, -hz + en[0] * t), (-hx + en[1] * t, hz)][a]), i * kh + v, w, b, e) for i in (0, 1) for a, t, v, w, b, e in pen[i]]; nt = nisler(s, pt, .3); Vt = kotlar(s, tas, bol(d, 1.1, 9., 99), nt, 0.); kt = s.kabuk(yt.yuz(Vt, 0), yt.yuz(Vt, -.7), yt.U, Vt, dis=MO(4.4, 1.04), ic=SV(r=.8), nis=nt, kapali=True, pah=yt.pah, yuzluk=2, blok=1.2); (silme(s, kt, .0, h=.35, cik=.16) if d < 2 else None)
    [pencere(s, kt, *p[:4], cita=False) if d == 0 else camkare(s, kt, p, derin=.6) for p in pt]
    for i in (2, 3): ks = Y1.ev_duvar(s, hx + .25, hz + .25, i * kh, (i + 1) * kh, 3. * i, pen=pen[i], renk=1.12, capraz=False, tumu=d == 0, T=.3) if d < 2 else None
    if d == 2: yk = Yol(dortgen(hx + .25, hz + .25)); k2 = s.kabuk(yk.yuz([tas, 4 * kh], 0), yk.yuz([tas, 4 * kh], -.3), yk.U, [tas, 4 * kh], dis=SV(3., 1.1), kapali=True, blok=None); [camkare(s, k2, (ubul(yk, hx - en[1] * t, -hz), i * kh + v - tas, w, b, e)) for i in (2, 3) for a, t, v, w, b, e in pen[i] if a == 1]
    if d == 0: kosetasi(s, kt, kose_u(yt), 0., tas, h=.55)
    for i, zi in ((1, hz), (2, hz + .25), (3, hz + .25)): balkon(s, -hx + (.4 if i < 3 else -.2), hx - (.4 if i < 3 else -.2), -zi, i * kh + .05, der=1.9, boy=kh - .15, kume='balkon', no=i * 3, kapali=(2, 7) if i == 2 else (4, 9) if i == 3 else ())
    H = 4 * kh; piramit(s, hx + .25, hz + .25, H + .05, 5.0, sacak=1.15, nv=4, kesik_u=7.4); s.kati(s.kutu(dik((0, H + 5.0, 0)), (0, 0, 0), (7.4, .16, .22), dict(KAPAK, renk=.6), yuz='xXYzZ', uzun=0), kume='cati', grup='cati') if d < 2 else None
    for x, z in ((-7.5, 2.4), (1.5, 2.8), (8.6, 1.8)): baca(s, x, z, H + 1.6, H + 6.2, .55) if d < 2 else None
    if d < 2: [kiris_mertek(s, hx + .25, hz + .25, H, 1.1)] if d == 0 else None
    if d == 0: [fener_as(s, (x, 2 * kh + .05 - .35, -hz - 1.7), .42, kume='balkon') for x in (-8, 4.6)]
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=hx + .3, hz=hz + .5, a=0, y0=-19., y1=H), dict(t='d', x=0, z=-hz - 1.0, hx=hx, hz=1.1, a=0, y0=kh, y1=H), dict(t='d', x=0, z=-hz - .9, hx=hx, hz=.9, a=0, y0=-19., y1=-9.), dict(t='c', x=0, z=0, hx=hx - 2.4, hz=hz + 1., a=0, y0=H - .3, y1=H + 5., g=1)])
    s.ates = [[-7, 6.8, -hz - 1.4, 2.2], [6, 10., -hz - 1.4, 2.2], [0, H + 2, 0, 3.4], [8, 3.6, -hz - 1.4, 1.8]]; s.boy_ref = 14.; a_ = r.uniform(0, 6); s.kutuk = lambda x, yv, z: yv < 1.4 + 1.2 * math.sin(x * .6 + a_) + .8 * math.sin(x * 1.7) + (2.6 if z > 3 else 0); s.parca = dict(duvar=44, taban=0, cati=16, balkon=20); s.bilgi = dict(can=360, devril=[0, -1]); return s
def kiris_mertek(s, X, Z, y, sac):  # kırma çatının saçak altından görünen mertek uçları
    for q in (-1, 1): [kirisle(s, (x, y - .06, q * (Z - .1)), (x, y - .06 - sac * .42, q * (Z + sac - .12)), .13, .16, no=int(x * 2) % 6, yuz='XxyzZ', kume='cati', grup='cati') for x in np.arange(-X + .6, X, 1.45)]
def _b_hucre(P, N, kat, renk, ton, d): renk, ton = yasli(-20., -1., .55)(P, N, kat, renk, ton, d); sv = kat == KNO['siva']; h = P[:, 1]; k = 1 - ss(0., 1.1, np.abs(((h - 6.5) % 3.25) - .3)); return np.where(sv, renk * (1 - .16 * k), renk), ton
BOYA['man_hucre'] = BOYA['man_hucre2'] = _b_hucre
def man_hucre2(d):
    """dar ve yüksek hücre kulesi: 11 x 10 m, kökü 14 m iner, beş kat; üstte dört yana dönen kapalı ahşap kat, sivri çatı"""
    s = YapiL('man_hucre2', d); r = s.r; hx, hz = 5.5, 5.; alt = -14.; kh = 3.1; H1 = 4 * kh; H = 5 * kh + .4; y = Yol(dortgen(hx, hz), pah=.12 if d == 0 else 0, ekle=bol(d, 3.7, None, None)); u = lambda x, z: ubul(y, x, z); pn = [(u(x, -hz), i * kh + .9, .75, 1.35, r.uniform(.5, 1.) if r.random() < .7 else .03) for i in range(4) for x in (-3.4, 0, 3.4) if not (i == 0 and x == 0)] + [(u(q * hx, z), i * kh + .9, .7, 1.25, r.uniform(.4, .9) if r.random() < .6 else .03) for i in range(4) for q in (-1, 1) for z in (-2.2, 2.2)] + [(u(x, -hz), -5.5, .5, 1.1, .6) for x in (-2.6, 2.6)]
    nis = nisler(s, pn, .4); V = kotlar(s, H1, bol(d, 1.2, 9., 99), nis, alt); f = lambda v: .085 * -min(v, 0.) + .03 * max(H1 - v, 0) / 3; k = s.kabuk(y.yuz(V, f), y.yuz(V, -1.0), y.U, V, dis=MO(1.7, 1.0), ic=SV(r=.8), nis=nis, kapali=True, pah=y.pah, yuzluk=3, blok=1.2); pen_kemer(s, k, pn, kal=.24, cik=.08, derin=.55)
    if d == 0: kosetasi(s, k, kose_u(y), -3., H1, h=.6)
    if d < 2: silme(s, k, 2 * kh + .1, cik=.14, h=.3)
    # taşan ahşap kat
    o = 1.0; Y1.ev_duvar(s, hx + o, hz + o, H1, H, 7., pen=[(a, t, .95, .8, 1.15, r.uniform(.5, 1.)) for a in range(4) for t in ((.18, .5, .82) if a in (1, 3) else (.25, .75))], renk=1.1, tumu=d < 2, T=.28)
    if d < 2:
        for q in (-1, 1): s.kati(s.kutu(dik((0, H1 - .02, q * (hz + o / 2))), (0, 0, 0), (hx + o, .07, o / 2 + .1), TAHTA, yuz='yYZ', uzun=0), sinif='ana', kume='balkon'); s.kati(s.kutu(dik((q * (hx + o / 2), H1 - .02, 0)), (0, 0, 0), (o / 2 + .1, .07, hz), TAHTA, yuz='yY', uzun=2), sinif='ana', kume='balkon')
    if d == 0:
        for q in (-1, 1):
            for x in np.linspace(-hx + .4, hx - .4, 5): kirisle(s, (x, H1 - 1.5, q * (hz + .02)), (x, H1 - .12, q * (hz + o - .12)), .16, .2, no=int(x) % 6, yuz='xXyzZ', kume='balkon'); kirisle(s, (x, H1 - .16, q * (hz - .2)), (x, H1 - .16, q * (hz + o + .12)), .16, .2, no=2, yuz='xXyzZ', kume='balkon')
            for z in np.linspace(-hz + .6, hz - .6, 4): kirisle(s, (q * (hx + .02), H1 - 1.5, z), (q * (hx + o - .12), H1 - .12, z), .16, .2, no=3, yuz='xXyzZ', kume='balkon')
    balkon(s, -3.2, 3.2, -hz - .04, 2 * kh + .05, der=1.5, boy=2.6, dikme=False, no=2); piramit(s, hx + o, hz + o, H + .05, 6.4, sacak=.8, nv=4); tepegul(s, (0, H + 6.3, 0), .28); baca(s, 2.8, 2.6, H + 1.4, H + 5.4, .5) if d < 2 else None
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=hx + .6, hz=hz + .6, a=0, y0=-14., y1=H1), dict(t='d', x=0, z=0, hx=hx + 1., hz=hz + 1., a=0, y0=H1, y1=H), dict(t='k', x=0, z=0, r=7.6, y0=H, y1=H + 6.4, g=1), dict(t='d', x=0, z=-hz - .8, hx=3.2, hz=.8, a=0, y0=2 * kh - .2, y1=2 * kh + 1.1)]); s.ates = [[0, H + 1.5, 0, 2.8], [0, H1 + 1.5, -hz - 1.1, 2.], [-3, 7, -hz - .3, 1.6]]; s.boy_ref = 17.; a_ = r.uniform(0, 6); s.kutuk = lambda x, yv, z: yv < 2.2 + 1.5 * math.sin(x * .8 + a_) + 1.1 * math.sin(z * .9); s.parca = dict(duvar=34, cati=10, balkon=8); s.bilgi = dict(can=240, devril=[0, -1]); return s
# ==================================================================== KAYAYA ASILI HÜCRELER VE GALERİLER (arkası +Z kayanın içinde)
def _altlik(s, hx, z0, z1, y=0., n=4, asag=3.6, kume='altlik'):  # kayadan çıkan hatıllar ve eğik destekler üstünde ahşap döşeme
    d = s.d; X = np.linspace(-hx + .3, hx - .3, bol(d, n, max(2, n // 2), 0)) if d < 2 else []; kw = dict(kume=kume)
    s.kati(s.kutu(dik((0, y - .08, (z0 + z1) / 2)), (0, 0, 0), (hx, .08, (z1 - z0) / 2), dict(TAHTA, renk=.8), yuz='xXyYZ', uzun=0), sinif='ana', **kw)
    for i, x in enumerate(X): kirisle(s, (x, y - .30, z1), (x, y - .30, z0 - .35), .26, .28, no=i % 6, yuz='xXyYzZ' if d == 0 else 'yzZ', sinif='ana', **kw); kirisle(s, (x, y - asag, z1 - .4), (x, y - .42, z0 + .35), .22, .24, no=(i + 2) % 6, yuz='yYzZ' if d == 0 else 'yzZ', sinif='ana', **kw)
    if d == 0: kirisle(s, (-hx + .1, y - .52, z0 + .2), (hx - .1, y - .52, z0 + .2), .2, .22, no=1, **kw)
def man_kaya1(d):
    """kaya hücresi, tek kat: 8,4 m geniş, taş ve sıva; arkası kayaya gömülü, önü kayadan çıkan kirişlerin üstünde; kaya duvarına yaslanan tek eğimli çatı"""
    s = YapiL('man_kaya1', d); r = s.r; hx, z0, z1, h = 4.2, -2.6, 3.4, 3.3; _altlik(s, hx + .55, z0 - 1.1, z1, n=5); y = Yol(dortgen(hx, (z1 - z0) / 2, 0, (z0 + z1) / 2), pah=.08 if d == 0 else 0, ekle=bol(d, 2.8, None, None)); u = lambda x, z: ubul(y, x, z); pn = [(u(x, z0), 1.0, .72, 1.15, e) for x, e in ((-2.8, .9), (2.9, .8))] + [(u(q * hx, -.6), 1.05, .6, .95, .6) for q in (-1, 1)]; kp = [(u(.1, z0) - .5, u(.1, z0) + .5, 0., 2.0, .25, mal('tahta', dik=True, renk=.7), 0)] if d == 0 else []; nis = nisler(s, pn, .22) + kp; V = kotlar(s, h, bol(d, .8, 9., 99), nis, 0.); k = s.kabuk(y.yuz(V, lambda v: .12 * max(0, 1 - v / 1.4)), y.yuz(V, -.45), y.U, V, dis=SV(1.9, 1.16), nis=nis, kapali=True, pah=y.pah, blok=1.2); [pencere(s, k, *p[:4], cita=False) if d == 0 else camkare(s, k, p) for p in pn]
    if d == 0: s.kati(s.kutu(k.cer(u(.1, z0), 2.0), (0, .1, .03), (.75, .12, .10), KIRIS(2), yuz='xXyYZ', uzun=0)); [s.kati(s.kutu(dik((x, .55, z0 - .02)), (0, 0, 0), (.7, .5, .12), MO(x, .9), yuz='xXYZ')) for x in (-3.4, 3.4)]
    for q in (-1, 1): F = dik((q * hx, h, 0), q * PI2); C = [(-z0 if q > 0 else z0, 0), (-z1 if q > 0 else z1, 0), (-z1 if q > 0 else z1, 2.0)]; C = C if q < 0 else C[::-1]; area = sum(C[i][0] * C[(i + 1) % 3][1] - C[(i + 1) % 3][0] * C[i][1] for i in range(3)); s.kati(s.prizma(F, C if area > 0 else C[::-1], -.3, 0, SV(4., 1.1), kapak=(True, False), yan=False), sinif='ana')
    e = 2.0 / (z1 - z0); o = a3(hx + .55, h - .75 * e + .05, z0 - .85); egik(s, o, (-1, 0, 0), (0, e, 1), 2 * hx + 1.1, (z1 - z0 + .85) * math.hypot(1, e), .2, 'padavra', nu=bol(d, 4, 1, 1), nv=bol(d, 3, 1, 1), cok=.08, kir=.02)
    if d == 0: [kirisle(s, (x, h - .30, z0 - .7), (x, h + 1.4, z1 - .8), .15, .18, no=int(x * 2) % 6, yuz='XxyzZ', kume='cati', grup='cati') for x in np.arange(-hx, hx + .1, 1.2)]
    balkon(s, -hx - .5, hx + .5, z0, .02, der=1.05, boy=2.4, asili=False, dikme=False, kume='altlik'); baca(s, -2.4, 1.2, h + .8, h + 3.0, .38) if d < 2 else None; fener_as(s, (1.15, 2.35, z0 - .55), .4, kol=(1.15, 2.2, z0)) if d == 0 else None
    s.carp = carp_duz([dict(t='d', x=0, z=.4, hx=hx + .5, hz=3.4, a=0, y0=-.5, y1=h + .6), dict(t='d', x=0, z=1.6, hx=hx, hz=1.8, a=0, y0=-3., y1=h + 1.8)]); s.ates = [[0, h + .8, 0, 2.], [2.5, 1.5, z0 - .5, 1.3]]; s.boy_ref = 5.; s.parca = dict(duvar=16, cati=8, altlik=9); s.kutuk = None; s.bilgi = dict(can=60, madde='ahsap', devril=[0, -1]); return s
BOYA['man_kaya1'] = BOYA['man_kaya2'] = yasli(-4., 1., .85)
def man_kaya2(d):
    """kaya hücresi, iki kat: altta taş, üstte öne taşan karkas kat ve balkon; kalkanı uçuruma bakan dik çatı"""
    s = YapiL('man_kaya2', d); r = s.r; hx, z0, z1, h1, h2 = 3.6, -2.3, 3.6, 3.1, 5.8; _altlik(s, hx + .5, z0 - .5, z1, n=4, asag=4.2); y = Yol(dortgen(hx, (z1 - z0) / 2, 0, (z0 + z1) / 2), pah=.08 if d == 0 else 0, ekle=bol(d, 2.6, None, None)); u = lambda x, z: ubul(y, x, z); pn = [(u(x, z0), .95, .65, 1.15, e) for x, e in ((-2.2, .9), (0, .03), (2.2, .8))]; nis = nisler(s, pn, .3); V = kotlar(s, h1, bol(d, .85, 9., 99), nis, 0.); k = s.kabuk(y.yuz(V, lambda v: .1 * max(0, 1 - v / 1.4)), y.yuz(V, -.5), y.U, V, dis=MO(3.9, 1.05), nis=nis, kapali=True, pah=y.pah, blok=1.); [pencere(s, k, *p[:4], cita=False) if d == 0 else camkare(s, k, p) for p in pn]
    zz = z0 - .75; cz_ = (zz + z1) / 2; hz2 = (z1 - zz) / 2; Y1.ev_duvar(s, hx + .35, hz2, h1, h2, 5., pen=[(1, .22, .8, .8, 1.15, .9), (1, .78, .8, .8, 1.15, .7), (0, .3, .85, .65, .95, .6), (2, .7, .85, .65, .95, .5)], kapi_=(1, .5, .9, 1.95), renk=1.14, tumu=d < 2, T=.24, cz=cz_); balkon(s, -hx - .3, hx + .3, zz, h1 + .02, der=1.35, boy=2.5, dikme=True, no=1, kume='altlik')
    rh = 3.6; besik(s, hz2, hx + .35, h2, rh, sacak=.75, yan_s=.55, nu=bol(d, 4, 1, 1), nv=3, mm='padavra', cok=.08, eksen=1, cz=cz_, kir=.02); F = dik((0, h2, zz), 0); kalkan(s, F, 2 * hx + .7, rh, .2, SV(8., 1.12), n=2); s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .035) for a, b in ((-.32, .8), (.32, .8), (.32, 1.7), (-.32, 1.7))], CAM, uv=[(0, 3.6 / 4.8), (.12, 3.6 / 4.8), (.12, 4.4 / 4.8), (0, 4.4 / 4.8)], e=.8)) if d < 2 else None; baca(s, 1.9, 1.6, h2 + 1.2, h2 + 4.3, .4) if d < 2 else None
    if d == 0: W = lambda x, v: F[0] + F[1] @ a3(x, v, .03); [kirisle(s, W(a, b), W(c, e), .16, .2, no=2, yuz='yYZz', ust=(0, 0, 1) if abs(a - c) < .1 else (0, 1, 0)) for a, b, c, e in ((-hx, .1, hx, .1), (0, 1.8, 0, rh - .3), (-hx * .5, .1, -hx * .5, rh * .45), (hx * .5, .1, hx * .5, rh * .45))]
    s.carp = carp_duz([dict(t='d', x=0, z=.2, hx=hx + .5, hz=3.6, a=0, y0=-.5, y1=h2), dict(t='c', x=0, z=cz_, hx=hz2 + .5, hz=hx + 1., a=PI2, y0=h2 - .3, y1=h2 + rh, g=1), dict(t='d', x=0, z=1.8, hx=hx, hz=1.8, a=0, y0=-3.6, y1=h2)]); s.ates = [[0, h2 + 1.4, 0, 2.3], [-1.5, h1 + 1.2, zz - .6, 1.5]]; s.boy_ref = 8.; s.parca = dict(duvar=22, cati=10, altlik=10); s.kutuk = None; s.bilgi = dict(can=80, madde='ahsap', devril=[0, -1]); return s
def man_galeri(d, yuk=0., ad='man_galeri'):
    """kaya boyunca asılı ahşap galeri, 12 m; yuk > 0: +X'e doğru yükselen örtülü merdiven"""
    s = YapiL(ad, d); hx = 6.; zd, zi = -1.7, 1.5; f = lambda x: yuk * (x + hx) / (2 * hx); n = bol(d, 5, 3, 1); X = np.linspace(-hx, hx, n + 1); kw = dict(kume='galeri')
    for i, (a, b) in enumerate(zip(X[:-1], X[1:])):
        if yuk and d == 0:
            m = 7
            for j in range(m): q0, q1 = a + (b - a) * j / m, a + (b - a) * (j + 1) / m; s.kati(s.kutu(dik(((q0 + q1) / 2, f(q1) - .04, (zd + zi) / 2)), (0, 0, 0), ((q1 - q0) / 2 + .03, .045, (zi - zd) / 2), dict(TAHTA, renk=s.r.uniform(.7, 1.)), yuz='xXyY', uzun=2), **kw)
        else: P = [(a, f(a), zi), (b, f(b), zi), (b, f(b), zd), (a, f(a), zd)]; s.kati([s._y(P, dict(TAHTA, renk=.85), np.array([[0, 0], [b - a, 0], [b - a, 2.4], [0, 2.4]]) / 4.8), s._y([(p[0], p[1] - .14, p[2]) for p in P[::-1]], dict(TAHTA, renk=.7), np.array([[0, 0], [b - a, 0], [b - a, 2.4], [0, 2.4]]) / 4.8)], sinif='ana', **kw)
        for z in ((zd + .05, zi - .3) if d == 0 else (zd + .05,)): kirisle(s, (a, f(a) - .18, z), (b, f(b) - .18, z), .14, .26, no=i, yuz='yYzZ', sinif='ana', **kw)
        if d < 2:
            for h_ in ((.95, .5) if d == 0 else (.8,)): kirisle(s, (a, f(a) + h_, zd + .06), (b, f(b) + h_, zd + .06), .08, .10 if d == 0 else .4, no=2, yuz='yYzZ', **kw)
        if d == 0: kirisle(s, (a, f(a) + 2.42, zd + .06), (b, f(b) + 2.42, zd + .06), .14, .16, no=4, yuz='yYzZ', **kw)
    for i, x in enumerate(X):
        if d == 2: continue
        kirisle(s, (x, f(x) - .42, zi + .8), (x, f(x) - .42, zd - .25), .2, .24, no=i % 6, yuz='xXyYZ' if d == 0 else 'yzZ', **kw); kirisle(s, (x, f(x) - 2.7, zi + .5), (x, f(x) - .5, zd + .25), .17, .2, no=(i + 1) % 6, yuz='yYzZ' if d == 0 else 'yzZ', **kw); kirisle(s, (x, f(x) - .1, zd + .06), (x, f(x) + 2.5, zd + .06), .14, .14, no=i % 6, yuz='xXyYzZ'[2:] if d == 0 else 'yZz', ust=(0, 0, 1), **kw)
    eu = bir(a3(-2 * hx, -yuk, 0)); LL = math.hypot(2 * hx + .5, yuk); e = .42; o = a3(hx + .25, f(hx) + 2.38, zd - .55); egik(s, o, eu, (0, e, 1), LL, 3.9 * math.hypot(1, e), .13, 'padavra', nu=bol(d, 4, 1, 1), nv=bol(d, 2, 1, 1), cok=.05, kir=.02, kume='galeri', grup=0)
    if d == 0: fener_as(s, (X[2], f(X[2]) + 2.3, zd + .3), .4, **kw)
    s.carp = carp_duz([dict(t='d', x=(X[i] + X[i + 1]) / 2 if n > 1 else 0, z=-.1, hx=hx / n, hz=1.7, a=0, y0=f(X[i]) - .4, y1=f(X[i + 1]) + 3.4) for i in range(n)]); s.ates = [[-3, f(-3) + 1.5, zd, 1.5], [3, f(3) + 1.5, zd, 1.5]]; s.boy_ref = 3.; s.parca = dict(galeri=14); s.kutuk = None; s.bilgi = dict(can=35, madde='ahsap', dumansiz=1, devril=[0, -1]); return s
# ==================================================================== TERAS VE İSTİNAT
def man_teras(d):
    """balista terası: uçurumdan çıkan yarım daire burç; döşeme y 0 (yerleşimde kot buradan verilir), kökü 17 m iner. Ön yay -Z'ye bakar, arkası (+Z) araziye oturur"""
    s = YapiL('man_teras', d); r = s.r; R, zb = 8.2, 5.2; alt = -17.; n = bol(d, 12, 8, 5); A = np.linspace(-PI2, PI2, n + 1); P = [(R, zb)] + [(-math.sin(a) * R, -math.cos(a) * R) for a in A] + [(-R, zb)]; y = Yol(P, kapali=False); V = np.array([alt, -15., -12.5, -10., -7.5, -5., -2.8, -1.1, 0.]) if d == 0 else np.array([alt, -8., -1.1, 0.]) if d == 1 else np.array([alt, 0.]); f = lambda v: .115 * -min(v + 1.1, 0.); goz = [(y.U[-1] / 2 + a, -6.2, .55, 1.3, .7) for a in (-6., 0., 6.)] if d == 0 else []
    k = s.kabuk(y.yuz(V, f), y.yuz(V, -1.6), y.U, V, dis=MO(2.8, .95), kume='duvar', uc=(True, True), blok=1.4, yuzluk=3, yumusak=40); (silme(s, k, -1.35, cik=.30, h=.5) if d < 2 else None)
    if d < 2: konsollar(s, k, [y.U[-1] * (i + .5) / 21 for i in range(21)], -2.15, .95, .52, .34) if d == 0 else None
    yk = Yol([(R + .4, zb)] + [(-math.sin(a) * (R + .4), -math.cos(a) * (R + .4)) for a in A] + [(-R - .4, zb)], kapali=False); mazgal(s, yk, 0., T=.65, en=1.7, bos=.95, h0=.95, h1=1.85, uo=2., kume='korkuluk', m='blok')
    xb = lambda z: math.sqrt(max((R - .3) ** 2 - z * z, .01)) if z < 0 else R - .3
    if d == 0: dosek(s, lambda z: (-xb(z), xb(z)), -R + .4, zb, .02, m=dict(DOSEME, renk=.8), sira=1.3, par=5., sinif='ana', kume='doseme')
    else: C = [(R - .3, zb)] + [(-math.sin(a) * (R - .3), -math.cos(a) * (R - .3)) for a in A] + [(-R + .3, zb)]; s.kati([s._y([a3(C[i][0], .02, C[i][1]) for i in q], BL(r=.75), np.array([[C[i][0], C[i][1]] for i in q]) / 9.6 + 1.) for q in [(0, i, i + 1, i + 1) for i in range(1, len(C) - 1)]], sinif='ana', kume='doseme')
    if d < 2: x_ = R - 1.; [s.kati(s.kutu(dik((q * R, .6, zb - .3)), (0, 0, 0), (.6, 1.0, .6), KOSE, pah=.06 if d == 0 else 0, yuz='xXYzZ', uzun=0), kume='korkuluk') for q in (-1, 1)]
    s.carp = carp_duz([dict(t='s', x=0, z=0, r=R + .9, y0=alt, y1=.02, zem=1), dict(t='d', x=0, z=zb / 2, hx=R + .3, hz=zb / 2, a=0, y0=alt, y1=.02, zem=1)]); s.balista = [[0, .05, -3.6, 0]]; s.durak = [[round(-math.sin(a) * 6.6, 2), .05, round(-math.cos(a) * 6.6, 2), round(-a, 2)] for a in (-1.25, -.8, .8, 1.25)]; s.ates = [[0, 1., -4, 2.], [3, -4, -7, 1.6]]; s.boy_ref = 12.; s.kutuk = lambda x, yv, z: yv < -9.5 + 2.2 * math.sin(math.atan2(x, -z) * 2.3) or z > 3.6; s.parca = dict(duvar=22, korkuluk=9, doseme=8); s.bilgi = dict(can=260, devril=[0, -1], zem0=0); return s
BOYA['man_teras'] = yasli(-17., -2., .55)
def man_temel(d):
    """uçurumun ağzındaki istinat duvarı, 16 m: üstü y 0 (1 m korkuluk), kökü 21 m iner; iki yüksek kör kemer, üç payanda. Yıkılmaz"""
    s = YapiL('man_temel', d); hx = 8.; alt = -21.; kw = dict(kume='sabit', bag='sabit'); y = Yol([(hx, 0), (-hx, 0)], kapali=False, ekle=bol(d, 4., None, None)); ka = [(4., -16., 4.2, 11.8), (12., -14., 4.2, 10.8)]; nis = [_oyma(s, None, *q) for q in ka] if d < 2 else []; V = kotlar(s, 1.0, bol(d, 2.4, 7., 99), nis, alt); f = lambda v: .085 * -min(v, 0.); k = s.kabuk(y.yuz(V, f), y.yuz(V, -.9), y.U, V, dis=MO(1.3, .9), nis=nis, ust=dict(KAPAK, renk=.9), blok=None if d else 5.5, ic_gor=d < 2, **kw)
    if d < 2: [kemerli_goz(s, k, *q, cik=.16, kal=.6, kume='sabit', m=dict(KEMER, renk=.88)) for q in ka]; [payanda(s, dik((x, 0, 0), 0), [(0, alt), (3.1, alt), (1.5, -7.), (.7, -2.4), (0, -1.)], 1.35, MO(x, .88), **kw) for x in (-7.2, 0., 7.2)]; silme(s, k, -.25, cik=.2, h=.35, bag='sabit')
    s.kati(s.dortgen([(-hx, 0.02, 5.), (hx, .02, 5.), (hx, .02, .8), (-hx, .02, .8)], BL(r=.75), uv=np.array([[0, 0], [16, 0], [16, 4.2], [0, 4.2]]) / 9.6), sinif='ana', **kw)
    if d == 0: [s.kati(s.kutu(k.cer(u, -2.2), (0, 0, .06), (.16, .16, .1), KARA, yuz='Z'), **kw) for u in (2.2, 8., 13.8)]
    s.carp = carp_duz([dict(t='d', x=0, z=1.95, hx=hx, hz=3.05, a=0, y0=alt, y1=.02, zem=1), dict(t='d', x=0, z=.3, hx=hx, hz=.6, a=0, y0=-1., y1=1.), dict(t='d', x=0, z=0, hx=hx, hz=2.3, a=0, y0=alt, y1=-6.)]); s.boy_ref = 1.; s.kutuk = None; s.bilgi = dict(can=1e9, sabit=1); return s
BOYA['man_temel'] = yasli(-22., -1., .50)
# ==================================================================== TAŞ KÖPRÜ
def tas_kopru(d):
    """köprü kemeri: 30 m, ayak ortasından ayak ortasına; yol y 0, boyu X. Kemer karnı y -2,1'de, üzengi -15,4'te. Ayakları ayrı tür (tas_ayak)"""
    s = YapiL('tas_kopru', d); L, W = 30., 3.7; ap = 2.5; Rk = L / 2 - ap; ys = -15.4; n = bol(d, 16, 8, 5); hk = 13.2; ke = [(math.cos(a) * Rk, ys + math.sin(a) * hk) for a in np.linspace(0, math.pi, n + 1)]; gen = lambda v: Rk * math.sqrt(max(1 - ((v - ys) / hk) ** 2, 0)) if v > ys else Rk; R = np.unique(np.round(np.concatenate([[ys, -.45, 0.], np.array([ys + hk * math.sin(a) for a in np.linspace(0, PI2, bol(d, 9, 5, 3))]), np.arange(ys, 0, bol(d, 1.4, 3.9, 9.))]), 3)); R = np.array([v for i, v in enumerate(R) if i == 0 or v - R[i - 1] > .3]); R[-1] = 0.; de = []
    for a, b in zip(R[:-1], R[1:]):
        g = gen((a + b) / 2) if (a + b) / 2 < ys + hk else 0
        if g > .05: de.append((L / 2 - g - .1, L / 2 + g + .1, a, b))
    for z, q in ((-W, 1), (W, -1)):
        y = Yol([(L / 2, z), (-L / 2, z)] if q > 0 else [(-L / 2, z), (L / 2, z)], kapali=False, ekle=bol(d, 3.75, None, None)); k = s.kabuk(y.yuz(R, 0), y.yuz(R, -W + .02), y.U, R, dis=MO(2. + q, .98), ust=dict(DOSEME, renk=.8), delik=de, uc=(False, False), blok=1.3, ust_gor=True, yuzluk=2); F = dik((0, 0, z), 0 if q > 0 else math.pi); kemer_halka(s, F, ke, 1.15, .14 if d < 2 else .02, sinif='ana', m=dict(KEMER, renk=.95))
        if d < 2: s.kati(s.kutu(F, (0, -.32, .14), (L / 2, .20, .16), SILME, yuz='yYZ', uzun=0), sinif='ana'); [konsollar(s, k, [L * (i + .5) / 24 for i in range(24)], -.98, .48, .30, .30) for _ in (0,) if d == 0]
        yk = Yol([(L / 2, z), (-L / 2, z)] if q > 0 else [(-L / 2, z), (L / 2, z)], kapali=False, ekle=bol(d, 5., None, None)); Vk = [0, .5, 1.1] if d == 0 else [0, 1.1]; s.kabuk(yk.yuz(Vk, .24), yk.yuz(Vk, -.28), yk.U, Vk, dis=BL(4 * q + 5, .98), ust=KAPAK, ic_gor=d < 2, alt_gor=d == 0, kume='korkuluk', blok=2.4)
        if d < 2:
            for x in (-L / 2 + .02, L / 2 - .02): s.kati(s.kutu(dik((x, -7.6, z), 0 if q > 0 else math.pi), (0, 0, .30), (1.1, 7.8, .34), BL(x, .96), yuz='xXyZ', uzun=1), sinif='ana'); s.kati(s.kutu(dik((x, .75, z * 1.03)), (0, 0, 0), (.55, .85, .5), KOSE, pah=.06 if d == 0 else 0, yuz='xXYzZ', uzun=0), kume='korkuluk')
    tonoz(s, [(Rk, ys - .3)] + ke[1:-1] + [(-Rk, ys - .3)], -W, W, 1.0, BL(1., .85), nv=bol(d, 3, 1, 1)); s.carp = carp_duz([dict(t='d', x=0, z=0, hx=L / 2, hz=W + .2, a=0, y0=-2.2, y1=0., zem=1)] + [dict(t='d', x=0, z=q * W, hx=L / 2, hz=.3, a=0, y0=-1, y1=1.1) for q in (-1, 1)] + [dict(t='d', x=q * (L / 2 - a), z=0, hx=b, hz=W + .1, a=0, y0=c, y1=-2.) for q in (-1, 1) for a, b, c in ((1.4, 1.4, -15.4), (4.2, 1.6, -8.4), (7.4, 1.8, -4.4))]); s.durak = [[x, .03, z, 0] for x in (-9, 0, 9) for z in (-2.4, 2.4)]; s.boy_ref = 8.; s.kutuk = None; s.parca = dict(duvar=30, korkuluk=10); s.bilgi = dict(can=300, ust=0); s.ates = [[0, .5, 0, 2.]]; return s
BOYA['tas_kopru'] = yasli(-16., -6., .82)
def tas_ayak(d):
    """köprü ayağı: tepesi y -15,3 (kemerlerin üzengisi), kökü y -70; dört basamakta genişler, iki yanında sel yaran"""
    s = YapiL('tas_ayak', d); ust, alt = -15.3, -70.; ka = [(-15.3, 2.5, 3.75), (-28., 2.8, 4.2), (-42., 3.2, 4.8), (-70., 3.9, 5.7)]; m = 0
    for (v1, a1, b1), (v0, a0, b0) in zip(ka[:-1], ka[1:]):
        h = v1 - v0; y = Yol(dortgen(a1, b1), pah=.12 if d == 0 else 0, ekle=bol(d, 4., None, None)); V = satir(h, bol(d, 1.4, 14., 99)); g = (a0 - a1) * .75; s.kabuk(y.yuz(V, lambda v: g * (1 - v / h), v0), y.yuz(V, -1.6, v0), y.U, V, dis=MO(3. + m, .95), kapali=True, pah=y.pah, blok=1.4, yuzluk=1, ust=dict(KAPAK, renk=.9)); m += 1
        if d < 2 and m > 1: s.kati(s.kutu(dik((0, v1 + .0, 0)), (0, 0, 0), (a1 + .22, .24, b1 + .22), dict(SILME, renk=.95), yuz='xXyYzZ', uzun=0), sinif='ana')
    for q in (-1, 1):
        G = dik((0, -30., q * 4.2), 0 if q < 0 else math.pi); o, M_ = G; B = np.stack([M_[:, 0], -M_[:, 2], M_[:, 1]], 1); s.kati(s.prizma((o, B), [(-2.4, 0.), (0, -3.2), (2.4, 0.)], -40., 0., MO(q + 4., .92), kapak=(True, False), mk=dict(KAPAK, renk=.9)), sinif='ana') if d < 2 else None
    s.kati(s.kutu(dik((0, ust + .15, 0)), (0, 0, 0), (2.85, .35, 4.1), dict(SILME, renk=1.), pah=.06 if d == 0 else 0, yuz='xXyYzZ', uzun=0), sinif='ana')
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=2.8, hz=4.1, a=0, y0=-30., y1=ust + .3), dict(t='d', x=0, z=0, hx=3.4, hz=6., a=0, y0=-70., y1=-30.)]); s.boy_ref = 20.; s.kutuk = lambda x, yv, z: yv < -44. + 2 * math.sin(z); s.parca = dict(duvar=26); s.bilgi = dict(can=900, zem0=-58.); s.ates = []; return s
BOYA['tas_ayak'] = yasli(-60., -22., .60)
# ==================================================================== KAR SETİ
def kar_seti(d):
    """karlı şarampol, 12 m: öne yatık sivri kazıklar, arkasında kesilmiş kar bloklarından siper (kar kütlesi karli_kar.py'de)"""
    s = YapiL('kar_seti', d); L = 12.; n = bol(d, 26, 13, 5); kw = dict(kume='kazik'); r = s.r
    for i in range(n): x = -L / 2 + (i + .5) * L / n; q = L / n / 2 * 1.02; h = 3.5 + r.uniform(-.35, .4); ey = r.uniform(-.06, .06) if d == 0 else 0; s.kati(s.boru([(x, -1.2, .35), (x + ey, h - .5, -.55), (x + ey, h, -.70)], [q, q * .92, .02], KIRIS(int(r.integers(0, 6)), renk=r.uniform(.62, .95)), bol(d, 7, 5, 3)), sinif='ana', **kw)
    for y in (1.1, 2.5): kirisle(s, (-L / 2, y, .25 - .26 * y + .22), (L / 2, y, .25 - .26 * y + .22), .18, .22, no=2, **kw)
    if d < 2:
        for x in (-4.6, -.2, 4.4): kirisle(s, (x, 0, 2.3), (x, 2.4, -.1), .16, .18, no=4, **kw)
    s.carp = [dict(t='d', x=0, z=-.1, hx=L / 2, hz=.7, a=0, y0=-1, y1=3.3)]; s.durak = [[x, .15, 1.95, 0] for x in (-4, 0, 4)]; s.ates = [[-4, 2.2, -.3, 1.4], [0, 2.4, -.3, 1.4], [4, 2.2, -.3, 1.4]]; s.boy_ref = 4.; s.kutuk = None; s.parca = dict(kazik=16); s.bilgi = dict(can=55, madde='ahsap', devril=[0, 1], dumansiz=1); return s
# ==================================================================== KAYA MERDİVENİ
def man_merdiven(d):
    """kayaya oyulu merdiven (karli_yol.py'nin yolu: karın eteğinden rafın batı ucuna, yaklaşık 500 m). Köken yolun ortası; vadi yanında alçak duvar, 24 m'de bir fener. Yıkılmaz"""
    s = YapiL('man_merdiven', d); J = json.load(open(BU + '/karli_yol.json')); Q = np.array(J['yol'], float); n = len(Q); W = 1.35; kw = dict(kume='sabit', bag='sabit', sinif='ana'); T = np.gradient(Q[:, [0, 2]], axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-9; S_ = np.stack([-T[:, 1], T[:, 0]], 1); nok = lambda i, e, y: a3(Q[i, 0] + S_[i, 0] * e, y, Q[i, 2] + S_[i, 1] * e); bs = .42; Z_ = np.round(Q[:, 1] / bs) * bs if d == 0 else Q[:, 1]
    def dg(P, m, u0, u1, h, **k): P = [np.asarray(p, float) for p in P]; s.kati([s._y(P, m, np.array([[u0, 0], [u1, 0], [u1, h], [u0, h]]) / KARO[M(m)['kat']] + (np.array([0, M(m)['serit'][0]]) / KARO[M(m)['kat']] if M(m)['serit'] else 0))], **dict(kw, **k))
    ad_ = bol(d, 3, 4, 9); i = 0
    while i < n - 1:  # basamaklar: aynı kottaki noktalar bir basamak yüzü, kot değişince rıht
        if d == 0:
            j = i
            while j < n - 1 and Z_[j] == Z_[i] and j - i < 4: j += 1
            y = Z_[i]; dg([nok(i, W, y), nok(j, W, y), nok(j, -W, y), nok(i, -W, y)][::-1], dict(DOSEME, renk=.8), 0, math.hypot(*(Q[j, [0, 2]] - Q[i, [0, 2]])), 1.2)
            if Z_[j] != y: a, b = sorted((y, Z_[j])); m_ = max(1, int(round((b - a) / bs))); f = [nok(j, W, a), nok(j, -W, a), nok(j, -W, b), nok(j, W, b)]; dg(f if Z_[j] > y else f[::-1], dict(KAPAK, renk=.62), 0, 2 * W, .5)
        else: j = min(i + ad_, n - 1); dg([nok(i, W, Q[i, 1]), nok(j, W, Q[j, 1]), nok(j, -W, Q[j, 1]), nok(i, -W, Q[i, 1])][::-1], BL(r=.7), 0, 3., 2 * W)
        i = j
    for i in range(0, n - 1, ad_):  # vadi yanında korkuluk duvarı, yamaç yanında kayaya gömülen kenar
        j = min(i + ad_, n - 1); v = Q[i, 3]; ya, yb = Q[i, 1], Q[j, 1]; h = .78 if (i // ad_) % 7 else 1.05
        if d == 2: P = [nok(i, v * (W + .3), ya - 3.2), nok(j, v * (W + .3), yb - 3.2), nok(j, v * (W + .3), yb + .7), nok(i, v * (W + .3), ya + .7)]; dg(P if v > 0 else P[::-1], MO(1., .62), 0, 9., 3.9); continue
        A = [nok(i, v * W, ya - .3), nok(j, v * W, yb - .3), nok(j, v * W, yb + h), nok(i, v * W, ya + h)]; B = [nok(i, v * (W + .42), ya - 3.6), nok(j, v * (W + .52), yb - 3.6), nok(j, v * (W + .42), yb + h), nok(i, v * (W + .42), ya + h)]; dg(A[::-1] if v > 0 else A, MO(i * .3, .72), i, i + ad_, h); dg(B if v > 0 else B[::-1], MO(i * .3, .66), i, i + ad_, 4.4); C = [A[3], A[2], B[2], B[3]]; dg(C[::-1] if v > 0 else C, dict(KAPAK, renk=.85), i, i + ad_, .42); u_ = [nok(i, -v * (W + .1), ya - 1.6), nok(j, -v * (W + .1), yb - 1.6), nok(j, -v * W, yb + .05), nok(i, -v * W, ya + .05)]; dg(u_ if v < 0 else u_[::-1], MO(3., .6), i, i + ad_, 1.6)
        if d == 0: E_ = [B[0], A[0], A[3], B[3]]; [dg(q, MO(2., .7), 0, .42, 1.) for q in (E_, E_[::-1])] if (i // ad_) % 7 in (0, 1) else None
    s.bilgi_f = []
    for i in range(10, n - 4, 24):  # fenerler: taş babanın üstünde demir fener; uzaktan da seçilen sıcak noktalar
        v = Q[i, 3]; p = nok(i, v * (W + .22), Q[i, 1] + 1.0); s.bilgi_f.append([round(float(q), 2) for q in (p[0], p[1] + .75, p[2])]); F = dik(p, i * .7)
        if d < 2: s.kati(s.kutu(F, (0, -.1, 0), (.30, .42, .30), KOSE, yuz='xXYzZ', uzun=1), **kw)
        if d == 0: s.kati(s.kutu(F, (0, .58, 0), (.13, .22, .13), CAM, yuz='xXzZ', e=1.), **kw); s.kati(s.cevir(dik(p + a3(0, .80, 0)), [(.26, 0), (0, .22)], 4, DEMIR, yum=False), **kw); [s.kati(s.kutu(F, (a * .14, .58, b * .14), (.02, .26, .02), DEMIR, yuz='xXzZ', uzun=1), **kw) for a in (-1, 1) for b in (-1, 1)]
        else: w_ = (.17, .34)[d - 1]; s.kati(s.kutu(F, (0, .62, 0), (w_, w_ * 1.3, w_), CAM, yuz='xXzZ' + ('Y' if d == 2 else ''), e=1.), **kw)
    s.carp = []; s.boy_ref = 1.; s.kutuk = None; s.bilgi = dict(can=1e9, sabit=1, fener=s.bilgi_f); return s
BOYA['man_merdiven'] = yasli(-200., -199., 1.)
TURK = dict(man_merdiven=man_merdiven, man_nef=man_nef, can_kulesi=can_kulesi, man_revak=man_revak, man_hucre=man_hucre, man_hucre2=man_hucre2, man_kaya1=man_kaya1, man_kaya2=man_kaya2, man_galeri=man_galeri, man_galeri_m=lambda d: man_galeri(d, 6., 'man_galeri_m'), man_teras=man_teras, man_temel=man_temel, tas_kopru=tas_kopru, tas_ayak=tas_ayak, kar_seti=kar_seti)
# ==================================================================== yıkılma senaryoları. Nef ve çan kulesi tek yerdedir: gerçek yarda benzetilir; ötekiler düz zeminde, oyun parçaları arazinin kotuna kaydırır
from yapilar import sen_cok, sen_ev, sen_sac, sen_dus, tek, kr
CY = [-62., -16., 30.]  # çan kulesinin devrilebildiği yönler (yerel derece; 0 ön yüz, uçurum)
def sen_kule(aci, hk=9.6, tohum=0):
    """vurulan yandan oyulur, menteşesinden o yana ağaç gibi yatar; havada çan odası gövdeden, çan da çan odasından ayrılır: çan tek başına yardan aşağı yuvarlanır"""
    d = yon(math.radians(aci)); wx = np.cross([0, 1, 0], d); ac = lambda c: math.atan2(c[0], -c[2]); h1 = lambda c: hk + .6 * math.sin(ac(c) * 3 + 1 + tohum) + .5 * math.sin(ac(c) * 5 + tohum); yan_ = lambda c: (c[0] * d[0] + c[2] * d[2]) / (math.hypot(c[0], c[2]) + 1e-6); govde = lambda ad: ad[0] in ('duvar', 'yuz') or ad == 'sabit'; kama = lambda c, ad: govde(ad) and h1(c) - 1.9 < c[1] < h1(c) + 1.4 + 1.6 * max(yan_(c), 0) and yan_(c) > -.35
    def hz(c, o):
        if o == 'ust': return (0, 0, 0), (0, 0, 0)
        g = max(yan_(c), 0); return d * (1.2 + (6. + 4 * kr(c)) * g) + a3(kr(c, 3) * 1.6, (2.2 + 2 * kr(c, 1)) * g, kr(c, 4) * 1.6), wx * (.4 + 1.2 * g + kr(c, 2))
    sn = dict(sabit=lambda c, ad: govde(ad) and c[1] < h1(c) and not kama(c, ad), obek=lambda c, ad: tek(c) if kama(c, ad) else 'ust', hiz=hz, kir=4.2, gevrek=lambda ad: .7 if ad[0] == 'kulah' else 9. if ad == 'zil' else 1., bekle=lambda c, ad: 0. if not kama(c, ad) else max(0., (.75 - yan_(c)) * 1.0 + kr(c, 5) * .3), mu=.5, muz=.34, uyku=5., kok=420, iri=.05, mil=dict(ad='ust', p=a3(0, hk - .3, 0) - d * 1.3, eksen=wx, w=.16, k=.62, birak=.98)); zil = lambda c: abs(c[0]) < 1.1 and abs(c[2]) < 1.1 and 28.2 < c[1] < 32.8
    F = lambda es: lambda g, t: bool(sn.get('serbest')) and t > sn['serbest'][0] + es and g['ad'] == 'ust' and len(g['p']) > 2
    sn['ayir'] = [(F(.05), lambda c: c[1] > 25.6), (F(.10), zil), (F(.45), lambda c: c[1] > 34.6)]; return sn
def sen_nef(tc=-3.):
    """kubbe güneye, uçurumdan yana yatar, düşerken güney duvarını ve çatıyı götürür; çatının kuzey yüzü arkaya kayar. Ortası, sunak, boş kalır"""
    kub = lambda ad: ad[0] in ('kasnak', 'kule'); s_ = {}
    def hz(c, o):
        if o == 'kubbe': return (0, 0, 0), (0, 0, 0)
        g = 1 if c[2] > .4 else -1; yuk_ = c[1] > 12.4
        if c[0] < -13.2: return a3(-2.2 - 2 * abs(kr(c)), .4, c[2] * .35), a3(0, kr(c), 1.2)  # apsis doğuya
        if c[0] > 17.6 and abs(c[2]) < 5.8: return a3(2.4 + 2 * abs(kr(c)), .5, c[2] * .2), a3(0, kr(c), -1.1)
        if yuk_: return a3((c[0] - tc) * .10 + kr(c) * 1.6, 1.2 + kr(c, 2), g * (3.6 + 2.4 * kr(c, 1))), a3(g * 1.1, kr(c, 3), kr(c, 4))
        return (a3((c[0] - tc) * .12 + kr(c) * 1.6, .9 + c[1] * .10, -4.2 - 2.6 * abs(kr(c, 1))), a3(-1.1, kr(c, 3) * 1.5, kr(c, 4))) if g < 0 else (a3(kr(c), .3, 2.2 + 1.4 * abs(kr(c, 1))), a3(.8, kr(c, 3), kr(c, 4)))
    def bk(c, ad): u = abs(c[0] - tc); return 0. if kub(ad) else .55 + u * .055 + (.25 if c[2] > .4 else 0) + kr(c, 5) * .2 if c[1] > 12.4 or c[2] < -3 else 1.1 + u * .07 + kr(c, 5) * .3
    return dict(sabit=lambda c, ad: False, obek=lambda c, ad: 'kubbe' if kub(ad) else tek(c), hiz=hz, bekle=bk, kir=3.6, mu=.6, iri=.05, sure=9., mil=dict(ad='kubbe', p=a3(tc, 15., -3.6), eksen=a3(-1, 0, 0), w=.34, k=1.25, birak=.86))
def sen_hucre(hx, hz, hd, sure=7.5):
    """0: yanar: çatı içe çöker, balkonlar uçuruma dökülür, duvarlar ardından. 1: ön yüz uçuruma patlar, gerisi üstüne yıkılır"""
    bal_ = lambda c: c[2] < -hz - .35
    def h0(c, o): return (a3(kr(c) * 1.2, .2, -1.4 - abs(kr(c, 1)) * 2), a3(-1.2, kr(c, 2), kr(c, 3))) if bal_(c) else (a3(-c[0] * .10 + kr(c) * 1.5, -.3, -c[2] * .25 + kr(c, 1)), a3(kr(c, 2) * 1.2, 0, kr(c, 3))) if c[1] > hd else (a3(np.sign(c[0]) * abs(kr(c)) * 1.6, 0, np.sign(c[2]) * (.5 + kr(c, 1)) * 2.), a3(np.sign(c[2]) * .5, 0, -np.sign(c[0]) * .5))
    a = dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=h0, bekle=lambda c, ad: (.35 + abs(c[0]) * .035 + kr(c, 4) * .4) if bal_(c) else (.2 + kr(c, 4) * .5) if ad[0] == 'cati' else 1.0 + abs(c[0]) * .03 + (hd - c[1]) * .06 + kr(c, 5) * .7, kir=99., mu=.7, sure=sure)
    def h1(c, o): g = max(0., .6 - c[2] / hz * .6); return a3(c[0] * .16 + kr(c, 1) * 2.4, 1.2 + c[1] * .14 + kr(c, 2) * 2, -(2.2 + 5.2 * g + 2.4 * kr(c))), a3(-1.3 + kr(c, 4) * 2, kr(c, 5) * 1.6, kr(c, 6) * 2)
    b = dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=h1, bekle=lambda c, ad: max(0., (c[2] + hz) * .06 + abs(c[0]) * .035) + max(0., hd - c[1]) * .02, kir=99., mu=.7, sure=sure); return [a, b]
def sen_yar(zem=-14., sure=5.5, on=2.2, dis=.2):  # kayaya asılı ahşap ve teraslar: destekleri kopar, yardan aşağı dökülür
    return [dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=lambda c, o: (a3(c[0] * dis + kr(c) * 1.4, .5 + kr(c, 1), -on * (.6 + abs(kr(c, 2)) * 1.6)), a3(-.9 + kr(c, 3) * 1.6, kr(c, 5), kr(c, 4) * 1.6)), bekle=lambda c, ad: .04 + abs(c[0]) * .05 + abs(kr(c, 5)) * .35 + (.25 if c[1] > 2.5 else 0), kir=99., zemin=zem, sure=sure)]
def sen_kemer():  # kilit taşı düşer, kemer ortadan iki yana çöker
    return [dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c), hiz=lambda c, o: (a3(-c[0] * .06 + kr(c) * 1.4, .1 + kr(c, 1) * .6, kr(c, 2) * 1.8), (kr(c, 3) * 1.4, 0, -c[0] * .05 + kr(c, 4))), bekle=lambda c, ad: .05 + abs(c[0]) * .11 + (.12 if ad[0] == 'korkuluk' else 0) + abs(kr(c, 5)) * .22, kir=99., zemin=-58., sure=7.)]
def sen_ayak():  # köprü ayağı: ortasından kırılır, boğaz boyunca (yerel +Z) yatar
    d = a3(0, 0, 1); hk = -47.; al = lambda c: hk - 3 < c[1] < hk + 3 + max(c[2], 0) * .8 and c[2] > -2.
    return [dict(sabit=lambda c, ad: c[1] < hk - 1 and not al(c), obek=lambda c, ad: tek(c) if al(c) else 'ust', hiz=lambda c, o: ((0, 0, 0), (0, 0, 0)) if o == 'ust' else (d * (3 + 3 * abs(kr(c))) + a3(kr(c, 1) * 2, 1, 0), a3(1, 0, 0)), kir=3.4, iri=.05, zemin=-58., sure=7.5, mil=dict(ad='ust', p=a3(0, hk, 1.5), eksen=a3(1, 0, 0), w=.14, k=.5, birak=.6))]
SENK = dict(man_revak=lambda y: sen_ev(3.2, (0, -1), 3.5), man_hucre=lambda y: sen_hucre(13., 6., 12.8), man_hucre2=lambda y: sen_hucre(5.5, 5., 15.6), man_kaya1=lambda y: sen_yar(), man_kaya2=lambda y: sen_yar(), man_galeri=lambda y: sen_yar(-12., 5., 1.4, .1), man_galeri_m=lambda y: sen_yar(-12., 5., 1.4, .1), man_teras=lambda y: sen_yar(-22., 6., 2.6, .28), tas_kopru=lambda y: sen_kemer(), tas_ayak=lambda y: sen_ayak(), kar_seti=lambda y: sen_ev(9., (0, 1), 4.)[1:])
YIGINK = dict(man_hucre=.62, man_hucre2=.7, man_revak=.45)
def konum(tur, kimlik=None):  # yerleşimdeki yeri: X, Y, Z, yon + çevredeki basılan yüzeyler (oyunun Y.zemin'i)
    from karli_yer import Yer; Yr = Yer(); K = json.load(open(KOK + '/veri/kale_karli.json')); Z_ = []; o = None; on = {}
    def carp(t):
        if t not in on: on[t] = TURK[t](2).carp if t in TURK else __import__('kkv').oku(f'{VERI}yapi_{t}.kkv')['bilgi'].get('carp', [])
        return on[t]
    for a, s_ in K.items():
        p = Yr.yer[a]
        for q in s_['yapilar']:
            X, Z = Yr.dunya(a, q['sag'], q['ileri']); Y_ = q['kot'] if 'kot' in q else float(Yr.yuk(X, Z)) if q.get('zemin') else p['y']; yo = p['yon'] + q.get('don', 0)
            if q['tur'] == tur and (kimlik is None or q.get('kimlik') == kimlik): o = (X, Y_, Z, yo)
            c, n = math.cos(yo), math.sin(yo)
            for b in carp(q['tur']):
                if b.get('zem'): lx = b['x'] * q.get('sx', 1.); e = b.get('a', 0) + yo; Z_.append((b['t'], X + lx * c - b['z'] * n, Z + lx * n + b['z'] * c, b.get('r', 0), b.get('hx', 0) * q.get('sx', 1.), b.get('hz', 0), math.cos(e), math.sin(e), Y_ + b['y1']))
    X, Y_, Z, yo = o; c, n = math.cos(yo), math.sin(yo)
    def f(x, z, ince=None):
        x, z = np.asarray(x, float), np.asarray(z, float); wx, wz = X + x * c - z * n, Z + x * n + z * c; h = (ince(wx, wz) if ince else Yr.yuk(wx, wz)) - Y_
        for t, qx, qz, r_, hx, hz, a, b, y1 in Z_:
            if y1 > Y_ + 2.2: continue
            dx, dz = wx - qx, wz - qz; m = dx * dx + dz * dz < r_ * r_ if t == 's' else (np.abs(dx * a + dz * b) < hx) & (np.abs(-dx * b + dz * a) < hz); h = np.where(m, np.maximum(h, y1 - Y_), h)
        return h
    def ince(wx, wz):  # görünen yüzey: ince ağa tepeden ışın
        from karli_yer import isinci; P, F = Yr.ag(X - 150, X + 150, Z - 150, Z + 150); sc, _m = isinci(P, F); s0 = wx.shape; O = np.stack([wx.ravel(), np.full(wx.size, Y_ + 160.), wz.ravel()], 1).astype('f4'); t = sc.run(O, np.tile(np.array([0, -1, 0], 'f4'), (len(O), 1)), dists=np.full(len(O), 1e4, 'f4'), query='DISTANCE'); return np.where(np.asarray(t) < 9e3, Y_ + 160. - np.asarray(t), Yr.yuk(wx, wz).ravel()).reshape(s0)
    return f, ince, o
def iz_yerinde(ad, SN, kare=(20, 24)):  # gerçek arazide benzetilen değişkeler
    def g(y, tek_=None):
        from liman_yikim import benzet, telafi, Arazi; f, ince, o = konum(ad); A = Arazi(lambda x, z: f(x, z, ince), -118., -118., 237, 237, 1.); L = []
        for i, sn in enumerate(SN()):
            yl = f'{SK}iz_{ad}_{i}.npz'
            if tek_ is not None and i != tek_: continue
            if tek_ is None and os.path.exists(yl): z = np.load(yl, allow_pickle=True); R = {k: z[k] for k in z.files}; R['olay'] = [tuple(e) for e in R['olay'].tolist()]
            else: R = benzet(y, sn, sure=sn.get('sure', 10.), tohum=11 + i, zemin=A, hz=kare[1 if i else 0])
            if tek_ is not None: np.savez(yl, **{**R, 'olay': np.array(R['olay'], float).reshape(-1, 5)}); return
            assert R['iz'].shape[1] == len(y.pk), (ad, i, 'eski iz'); R = sahne_ac(R) if ad == 'man_nef' else R; L.append(telafi(R, f))
        if ad == 'can_kulesi': y.bilgi.update(yonler=[round(math.radians(a), 4) for a in CY], kutuk=[dict(t='d', x=0, z=0, hx=4.6, hz=4.6, a=0, y0=-9., y1=7.6)], canVur=[can_vuruslari(y, R, 20 if not i else 24) for i, R in enumerate(L)])
        else: y.bilgi['kutuk'] = [dict(t='d', x=3., z=5.6, hx=16., hz=.8, a=0, y0=-6., y1=7.2), dict(t='s', x=-13.4, z=0, r=5., y0=-6., y1=3.2), dict(t='d', x=3., z=0, hx=16., hz=6., a=0, y0=-6., y1=.30, zem=1), dict(t='d', x=-3., z=0, hx=1.4, hz=.8, a=0, y0=0, y1=2.1)]
        return L
    return g
def sahne_ac(R, tc=-3.):
    """nef yıkılınca ortası sahne olur: sunağın çevresine düşen, içeride yüksek yaslanan parçalar toz kalkmadan döşemenin altına iner"""
    F, C, SG = R['iz'].copy(), R['C'], R['SG']; n = 0
    for p in range(F.shape[1]):
        if R['sabit'][p]: continue
        i = np.where(SG == p)[0]; r = max([.5] + list(np.linalg.norm(R['SC'][i] - C[p], axis=1) + R['SR'][i])); s = C[p] + F[-1, p, :3]; ic = -13. < s[0] < 18.5 and abs(s[2]) < 5.6 or abs(s[0] - tc) < 5.4 and -9.4 < s[2] < 9.; yakin = math.hypot(s[0] - tc, s[2]) < 5.2 + r * .75 or abs(s[0] - tc) < 3.8 + r * .5 and -9.6 < s[2] < 0
        if not (yakin and s[1] < 11 or ic and s[1] + r > 3.4 or s[1] > 7.6): continue
        ha = np.linalg.norm(np.diff(F[:, p, :3], axis=0), axis=1); k1 = max(int(np.where(ha > .04)[0].max(initial=20)), 30); k0 = max(int(k1 * .55), 18); q = np.clip((np.arange(len(F)) - k0) / max(k1 - k0, 1), 0, 1); q = q * q * (3 - 2 * q); F[:, p, 1] -= q * (s[1] + r + .6); n += 1
    print('   sahne: gömülen parça', n, '/', F.shape[1]); return dict(R, iz=F)
def can_vuruslari(y, R, hz):  # çanın yere çarptığı kareler: [kare, güç 0-1]; 16-yapi.js her birinde çanı çaldırır
    p = y.pk.index('zil'); X = R['iz'][:, p, :3]; v = np.diff(X, axis=0) * hz; o = []; ku = -9
    for k in range(1, len(v)):
        g = float(np.linalg.norm(v[k] - v[k - 1] - np.array([0, -9.81 / hz, 0])))
        if g > 2.6 and k - ku > 3: o.append([k, round(min(1., g / 14.), 2), *[round(float(q), 1) for q in X[k] + R['C'][p]]]); ku = k
    print('   çan vuruşları', o, 'son yer', X[-1].round(1)); return o
YAKIN = dict(man_kaya1=.55, man_kaya2=.6, man_galeri=.5, man_galeri_m=.5, man_temel=.65, man_revak=.65, man_teras=.7, man_hucre=.85, man_hucre2=.75, tas_ayak=.8, kar_seti=.5)  # en ince modelin çizildiği uzaklık payı (16-yapi.js AYAR.yakin x bu)
OZELK = dict(can_kulesi=iz_yerinde('can_kulesi', lambda: [sen_kule(a, tohum=i) for i, a in enumerate(CY)]), man_nef=iz_yerinde('man_nef', lambda: [sen_nef()]))
def izler(ad, y, tek_=None):
    from liman_yikim import benzet; L = []; ah = y.bilgi.get('madde') == 'ahsap'
    for i, q in enumerate(SENK[ad](y)):
        yl = f'{SK}iz_{ad}_{i}.npz'
        if tek_ is not None and i != tek_: continue
        if tek_ is None and os.path.exists(yl): z = np.load(yl, allow_pickle=True); R = {k: z[k] for k in z.files}; R['olay'] = [tuple(e) for e in R['olay'].tolist()]
        else: R = benzet(y, q, tohum=3 + i, sure=q.get('sure', 8.), zemin=q.get('zemin') or 0., hz=20 if ah or not i else 24)
        if tek_ is not None: np.savez(yl, **{**R, 'olay': np.array(R['olay'], float).reshape(-1, 5)}); return
        assert R['iz'].shape[1] == len(y.pk), (ad, i, 'eski iz'); L.append(R); y.bilgi.update(zem0=q['zemin']) if q.get('zemin') else None
    y.bilgi['kutuk'] = Y1.kutuk_sekil(y, L) + ([dict(t='d', x=0, z=0, hx=13.8, hz=7., a=0, y0=-19., y1=.2), dict(t='d', x=0, z=-7.4, hx=13., hz=1., a=0, y0=-19., y1=-9.)] if ad == 'man_hucre' else [])
    if ad in YIGINK: import yikim; yikim.yigin_ekle(y, L, pay=.62 * YIGINK[ad], enb=max(1.2, min(y.boy_ref * .17, 3.6)), hucre=1.5)
    return L
def uretk(ad, kirik=True):
    Y = [TURK[ad](d).bitir() for d in (0, 1, 2)]; iz = None
    if kirik and not os.environ.get('KIRIKSIZ'): iz = OZELK[ad](Y[0]) if ad in OZELK else izler(ad, Y[0]) if ad in SENK else None
    if ad in YAKIN: Y[0].bilgi['yk'] = YAKIN[ad]
    return yazl(ad, Y, iz)
if __name__ == '__main__':
    import time, traceback
    if sys.argv[1:2] == ['--iz']:  # tek değişkenin benzetimi (kısa süreç): --iz tür no
        ad, no = sys.argv[2], int(sys.argv[3]); t = time.time()
        if ad in OZELK: OZELK[ad](TURK[ad](0).bitir(), no)
        elif ad in SENK and no < len(SENK[ad](None)): izler(ad, TURK[ad](0).bitir(), no)
        else: sys.exit()
        print(f'   iz {ad} {no}: {time.time() - t:.0f} sn', flush=True); sys.exit()
    if sys.argv[1:2] == ['--uret']:
        for a in [q for q in sys.argv[2:] if q in TURK] or TURK:
            t = time.time()
            try: uretk(a); print(f'   {time.time() - t:.0f} sn', flush=True)
            except Exception: print('HATA', a, traceback.format_exc()[-900:], flush=True)
        sys.exit()
    if sys.argv[1:2] == ['--taslak']:  # kırıksız, scratch'e: yalnız görünüş denemesi
        kl = SK + 'taslak/'; os.makedirs(kl, exist_ok=True)
        for a in sys.argv[2:] or TURK:
            t = time.time()
            try: yazl(a, [TURK[a](d).bitir() for d in (0, 1, 2)], None, klasor=kl); print(f'   {time.time() - t:.1f} sn', flush=True)
            except Exception: print('HATA', a, traceback.format_exc()[-1500:], flush=True)
        sys.exit()
