"""Sisli Liman'ın yapıları (yapilar.py ile aynı düzen: f(d) -> Yapi, d 0 yakın, 1 orta, 2 uzak). Tablolar en altta: TURL, SENL, YIGINL.
Çalıştır: uret_liman.sh [--hizli] [tür ...]   ya da   $PY liman_yapilar.py tür (yıkılma izleri scratch'te hazırsa onları kullanır)"""
from liman_kit import *; import yapilar as Y1
from yapilar import (KARA, CAM, KOSE, KAPAK, KEMER, SILME, DOSEME, TAHTA, KIRIS, DEMIR, KUSAK, konsollar, mazgal, pencere, cam, sonuk, sancak, flama, tepelik, kulah, kirisle, kapali_kutu, besik, egik, kalkan, baca, kosetasi, kose_u, silme, sivri, kemer_halka, tonoz, kutuk_yuvarlak, tam_tur, tk, piramit, mertek, sivri_pencere, hurdic)
SL = '/tmp/claude-0/s/783266936784/scratchpad/ej/liman/yapi/'; os.makedirs(SL, exist_ok=True)
BZ = lambda **k: mal('demir', serit=(1.2, 1.2), **k); IPM = dmal(2.4, .06); CUVAL = dmal(3.65, 1.1); AG = mal('saz', renk=.55, yan=140)
def camkare(s, k, p, derin=False, **kw):  # uzak düzeylerde ışıklı pencere yüzü. p: (u, v0, en, boy, e). derin: oyuğu derin (taş duvar): cam eğik bakışta yarı gizli kalır, küçük ve sönük çizilir
    u, v0, en, boy, e = p[:5]; en, boy, e = (en * .74, boy * .85, e * (.42 if derin is True else derin)) if derin else (en, boy, e)
    if sonuk(u, v0): return
    ofs = .32 if s.d == 2 else .06; s.kati(s.dortgen([k.yer(u + a, v0 + b, -ofs) for a, b in ((-en / 2, 0), (en / 2, 0), (en / 2, boy), (-en / 2, boy))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=e), **kw)
# ==================================================================== DENİZ FENERİ
FH = 27.4; FR = lambda v: 3.12 + 2.75 * math.exp(-max(v, 0.) / 5.6) + .28 * (1 - v / FH)  # gövde: dibe doğru meşe kütüğü gibi açılır (Eddystone, Bell Rock)
def fener(d):
    """beyaz, yıpranmış taş deniz feneri, 38 m. Deniz yüzü -Z, kapısı +Z. Gövde 27,4 · demir galeri 27,9 · fener odası 30,1-33,8 · mercek ortası 32 · kubbe ve rüzgârgülü 39"""
    s = YapiL('fener', d); r = s.r; n = bol(d, 26, 14, 8); y = Yol(halka(3.6, n)); L = y.U[-1]; ua = lambda f: ((-f / TAU - .5 / n) % 1) * L; W = cmal(renk=1.92, ton=-.17); G = cmal(renk=.78, ton=-.05)
    V = np.concatenate([[-2.9, -2.3, -1.6, -1.2, -.6], csatir(0, FH)]) if d == 0 else np.array([-3.5, 0, 1.9, 3.5, 5.4, 7, 10.5, 14, 17.5, 21, 24.5, FH]) if d == 1 else np.array([-3.5, 0, 3.5, 7, 10.5, 14, 17.5, 21, 24.5, FH])
    pen = [(ua(f), 3.5 * c + .6, .62, 1.3, e) for c, f, e in ((1, -.55, .8), (2, .75, .55), (3, 2.1, 1.), (4, 3.5, .7), (5, 4.9, .9), (6, 6.2, .6), (3, -1.5, .9), (5, 1.4, .75))]
    nis = ([cam(*p, w=.5) for p in pen] + [(ua(math.pi) - .62, ua(math.pi) + .62, 0., 2.3, .55, mal('tahta', dik=True, renk=.75), 0)]) if d == 0 else []
    us = [max(1, round(TAU * FR(max((a + b) / 2, 0)) / 4.8)) * 4.8 / L for a, b in zip(V[:-1], V[1:])]
    k = s.kabuk(y.yuz(V, lambda v: FR(v) - 3.6), y.yuz(V, lambda v: 1.85 - 3.6), y.U, V, dis=W, ic=mal('moloz', renk=.8), nis=nis, kapali=True, yuzluk=6, satir_us=us, blok=1.2, yumusak=45); s.govde = k
    for p in pen: pencere(s, k, *p[:4], cita=False) if d == 0 else camkare(s, k, p, derin=.25)
    # taş saçak: iki silme ve pahlı korniş
    if d < 2: silme(s, k, 24.5, h=.35, cik=.12, m=dict(SILME, renk=1.7, ton=-.15)); s.kati(s.cevir(dik(), [(FR(26.2) - .01, 26.1), (FR(26.2) + .16, 26.35), (FR(26.2) + .22, 26.6), (FR(27) + .62, 27.05), (FR(27) + .80, 27.2), (FR(27) + .80, 27.42)] if d == 0 else [(FR(26.2) - .01, 26.1), (FR(27) + .8, 27.42)], n, dict(KAPAK, renk=1.75, ton=-.15), yum=False, don_=-math.pi / n), sinif='ana')
    else: s.kati(s.cevir(dik(), [(FR(26.) - .01, 26.), (4.6, 27.5)], n, dict(KAPAK, renk=1.2, ton=.1), yum=False, don_=-math.pi / n), sinif='ana')
    # demir galeri: konsollar, döşeme, korkuluk
    gy, gr = 27.9, 4.95; kw = dict(kume='galeri'); ng = bol(d, 18, 9, 0); F0 = dik(); PASD = lambda q: dict(KUSAK, renk=1.5 * q, ton=.12)
    katid(s, s.cevir(F0, [(3.3, gy - .30), (gr, gy - .16), (gr, gy), (2.4, gy)] if d < 2 else [(3.6, gy - .35), (gr, gy - .1), (gr, gy + .05), (2.4, gy + .05)], bol(d, 36, 18, 10), dict(DEMIR, renk=1.35, ton=.10), yum=False), 36, 9, sinif='ana', **kw)
    for i in range(ng):
        f = TAU * (i + .5) / ng; e = yon(f); P = lambda R_, h: e * R_ + a3(0, h, 0)
        s.kati(s.boru([P(FR(25.6) + .02, 25.75), P(FR(25.6) + .30, 26.55), P(FR(25.6) + .95, 27.25), P(gr - .12, gy - .22)] if d == 0 else [P(FR(25.6), 25.75), P(gr - .15, gy - .22)], [.10, .09, .08, .07] if d == 0 else .10, PASD(1.), 4 if d == 0 else 3), **kw)
        if d == 0: s.kati(s.kutu((P(FR(26) + .05, 25.8), dik((0, 0, 0), f)[1]), (0, .1, 0), (.17, .32, .06), PASD(.9), yuz='xXyYZ'), **kw)
    kr = gr - .10; nk = bol(d, 36, 12, 0); R_ = dict(DEMIR, renk=1.5, ton=.15)
    for h, q in ((1.12, .045), (.76, .026), (.40, .026)) if d == 0 else ((1.12, .06), (.55, .04)) if d == 1 else (): halka_boru(s, kr, gy + h, q, R_, bol(d, 36, 16, 8), 4 if q > .03 and d == 0 else 3, ns=9, **kw)
    for i in range(nk):
        f = TAU * i / nk; e = yon(f) * kr; s.kati(s.boru([e + a3(0, gy, 0), e + a3(0, gy + 1.12, 0)], .034 if i % 3 or d else .055, R_, 4 if d == 0 else 3), **kw)
        if d == 0: e2 = yon(TAU * (i + 1) / nk) * kr; [s.kati(s.boru([e + a3(0, gy + a, 0), e2 + a3(0, gy + b, 0)], .016, R_, 3), **kw) for a, b in ((.06, .74), (.74, .06))]; (s.kati(s.cevir(dik(e + a3(0, gy + 1.12, 0)), [(.05, 0), (.10, .06), (.10, .14), (0, .20)], 6, R_), **kw) if i % 3 == 0 else None)
    # fener odasının kaidesi: perçinli demir levha
    k2 = dict(kume='kaide'); rm = 2.55; nm = bol(d, 24, 12, 8); ym = Yol(halka(rm, nm)); Vm = [0, .6, 1.2, 1.8, 2.2] if d == 0 else [0, 1.2, 2.2] if d == 1 else [0, 2.2]; km = s.kabuk(ym.yuz(Vm, 0, gy), ym.yuz(Vm, -.14, gy), ym.U, Vm, dis=mal('demir', serit=(0, .6), renk=1.5, us=tam_tur(ym.U[-1], 'demir'), ton=.02), kesik=DEMIR, kapali=True, blok=1.4, kume='kaide', sinif='ana', nis=[((-q / TAU - .5 / nm) % 1 * ym.U[-1] - .24, (-q / TAU - .5 / nm) % 1 * ym.U[-1] + .24, 1.2, 1.8, .07, CAM, .8) for q in (.8, 2.4, 4.3, 5.6)] if d == 0 else [])
    if d == 0: F = dik((0, gy, 0), math.pi); s.kati(s.kutu(F, (0, .92, rm + .02), (.42, .9, .05), dict(KUSAK, renk=1.1, ton=.25), yuz='xXyYZ', uzun=1), **k2); s.kati(s.cevir(git(F, .28, .9, rm + .10), [(.0, -.05), (.06, 0), (0, .05)], 5, DEMIR), **k2); [halka_boru(s, rm + .02, gy + h, .045, dict(DEMIR, renk=1.4), 24, 4, ns=6, **k2) for h in (.06, 2.16)]
    gl = gy + 2.2; katid(s, s.cevir(F0, [(rm - .1, gl - .12), (rm + .42, gl - .04), (rm + .42, gl + .04), (1.2, gl + .04)] if d < 2 else [(rm, gl - .1), (rm + .35, gl + .04), (.9, gl + .04)], bol(d, 24, 12, 8), dict(DEMIR, renk=1.4, ton=.08), yum=False), 24, 6, sinif='ana', **k2)
    if d == 0: halka_boru(s, rm + .38, gl + .82, .026, R_, 24, 3, ns=6, **k2); [s.kati(s.boru([yon(TAU * i / 12) * (rm + .38) + a3(0, gl, 0), yon(TAU * i / 12) * (rm + .38) + a3(0, gl + .82, 0)], .022, R_, 3), **k2) for i in range(12)]
    # fener odası: demir kaburgalar, çapraz çıtalar
    rl, h0, h1 = 2.28, gl, gl + 3.65; nl = bol(d, 12, 8, 6); kf = dict(kume='oda'); KB = dict(DEMIR, renk=1.25, ton=.04); w_ = lambda f, h, q=0.: yon(f) * (rl + q) + a3(0, h, 0)
    for i in range(nl):
        f = TAU * i / nl; Fk = dik((0, 0, 0), f); s.kati(s.kutu((w_(f, (h0 + h1) / 2), Fk[1]), (0, 0, 0), (bol(d, .05, .07, .10), (h1 - h0) / 2, bol(d, .09, .09, .10)), KB, yuz='xXzZ', uzun=1), sinif='ana', **kf)
        if d < 2:
            f2 = TAU * (i + 1) / nl; kt = bol(d, 3, 1, 1); dh = (h1 - h0) / kt
            for j in range(kt): [s.kati(s.boru([w_(f, h0 + j * dh + (0 if q else dh), .01 * q), w_(f2, h0 + j * dh + (dh if q else 0), .01 * q)], bol(d, .028, .04, 0), KB, 3), **kf) for q in (0, 1)]
    for h in (h0 + .05, h0 + (h1 - h0) / 3, h0 + (h1 - h0) * 2 / 3, h1 - .05) if d == 0 else (h1 - .05,) if d == 1 else (): halka_boru(s, rl, h, .045 if h in (h0 + .05, h1 - .05) else .03, KB, 24 if d == 0 else 8, 4 if d == 0 else 3, ns=6, **kf)
    # mercek: üst üste cam bilezikler, ortada göbekli kuşak
    ym0 = 32.02; nz = bol(d, 16, 8, 6); kz = dict(kume='mercek'); D_ = [(-1.55, .62, .74, .05), (-1.27, .72, .84, .07), (-.99, .82, .93, .09), (-.72, .90, 1.0, .13), (-.42, .98, 1.10, .22), (-.14, 1.06, 1.16, .50), (.14, 1.10, 1.02, .22), (.42, 1.0, .92, .13), (.72, .93, .84, .09), (.99, .84, .74, .07), (1.27, .74, .62, .05)] if d == 0 else [(-1.5, .66, .92, .06), (-.75, .95, 1.12, .17), (0., 1.14, .98, .25), (.75, .92, .66, .07)] if d == 1 else [(-1.5, .95, 1.1, .22), (0, 1.1, .95, .24)]
    db = bol(d, .25, .73, 1.5)
    for q, (h, a, b, e) in enumerate(D_):
        Yq = []
        for i in range(nz):
            f0, f1 = TAU * i / nz, TAU * (i + 1) / nz; c = lambda R_, f, hh: yon(f) * R_ + a3(0, ym0 + hh, 0); pr = (i * 7 + q * 5) % 11 / 11.; Yq.append(s.camli([c(a, f1, h), c(a, f0, h), c(b, f0, h + db), c(b, f1, h + db)], e * ((.35 + 1.1 * pr * pr) * (2. if pr > .85 else 1.) if d == 0 else .8), i * 3 + q))
            if d < 2 and q < len(D_) - 1: h2, a2 = D_[q + 1][0], D_[q + 1][1]; Yq.append(s.camli([c(b, f1, h + db), c(b, f0, h + db), c(a2, f0, h2), c(a2, f1, h2)], e * .05 if d == 0 else e * .3, i + q))
        katid(s, Yq, 0, 4, sira=lambda i, m=len(Yq): i / m, sinif='ana', **kz)
    if d == 0:
        [s.kati(s.boru([yon(TAU * (i + .5) / 8) * R_ + a3(0, ym0 + h, 0) for h, R_ in ((-1.6, .68), (-.7, 1.02), (0, 1.2), (.8, .95), (1.55, .64))], .022, dict(DEMIR, renk=1.2), 3), **kz) for i in range(8)]; [halka_boru(s, R_, ym0 + h, .03, dict(DEMIR, renk=1.1), 16, 3, ns=4, **kz) for h, R_ in ((-.86, .97), (-.45, 1.09), (.43, 1.09), (.98, .88))]
        for i in range(4):  # dört yanda göbek: iç içe cam halkalar
            Fm = dik((0, ym0, 0), .4 + i * math.pi / 2); Yq = []
            for q, (r0, r1, z0, z1, e) in enumerate(((0, .15, 1.34, 1.32, 1.), (.17, .27, 1.31, 1.25, .55), (.29, .40, 1.27, 1.17, .30))):
                for j in range(10): c = lambda R_, g, z: Fm[0] + Fm[1] @ a3(math.sin(-g) * R_, math.cos(g) * R_, z); g0, g1 = TAU * j / 10, TAU * (j + 1) / 10; Yq.append(s.camli([c(r1, g0, z1), c(r0, g0, z0), c(r0, g1, z0), c(r1, g1, z1)][::-1], e * (.5 + .5 * ((j * 3 + q) % 5) / 4), j + q))
            s.kati(Yq, **kz)
    s.kati(s.cevir(F0, [(.95, h0 + .04), (.55, h0 + .12), (.42, h0 + .30), (.70, h0 + .36)] if d < 2 else [(.7, h0), (.7, h0 + .4)], bol(d, 12, 8, 6), dict(DEMIR, renk=.9), yum=False), **kz); s.kati(s.cevir(F0, [(.66, ym0 + 1.55), (.30, ym0 + 1.72), (.10, h1)], bol(d, 12, 8, 6), dict(DEMIR, renk=.9)), **kz)
    # kubbe
    kc = dict(kume='kubbe'); nc = bol(d, 24, 12, 8); KU = dict(KUSAK, renk=1.55, ton=.06); prof = [(rl - .1, h1 - .06), (2.72, h1 + .02), (2.78, h1 + .16), (2.62, h1 + .22), (2.52, h1 + .55), (2.22, h1 + 1.02), (1.72, h1 + 1.46), (1.08, h1 + 1.80), (.52, h1 + 2.0), (.46, h1 + 2.22), (.46, h1 + 2.46), (.62, h1 + 2.50), (.40, h1 + 2.72), (.12, h1 + 2.86)] if d == 0 else [(rl, h1), (2.78, h1 + .14), (2.3, h1 + 1.), (1.2, h1 + 1.75), (.5, h1 + 2.05), (.5, h1 + 2.5), (.1, h1 + 2.85)] if d == 1 else [(rl, h1), (2.8, h1 + .15), (1.7, h1 + 1.45), (.1, h1 + 2.8)]
    katid(s, s.cevir(F0, prof, nc, KU, yum=d > 0), 24, 6, sinif='ana', **kc)
    if d == 0:
        for i in range(12): e = yon(TAU * i / 12); s.kati(s.boru([e * R_ + a3(0, h1 + h, 0) for R_, h in ((2.74, .2), (2.55, .57), (2.25, 1.05), (1.75, 1.49), (1.1, 1.83), (.5, 2.04))], .045, KU, 4), **kc); s.kati(s.kutu((e * 2.84 + a3(0, h1 + .10, 0), dik((0, 0, 0), TAU * i / 12)[1]), (0, 0, .05), (.07, .09, .10), KU, yuz='xXyYZ'), **kc)
    # rüzgârgülü: küçük gemi
    if d < 2:
        tp = h1 + 2.8; s.kati(s.boru([(0, tp, 0), (0, tp + 2.05, 0)], [.055, .03], KU, bol(d, 5, 3, 3)), **kc); Fv = dik((0, tp + 1.25, 0), 1.05); ince = dict(z0=-.02, z1=.02, m=dict(DEMIR, renk=1.1), yan=False); [s.kati(s.prizma(Fv, C, **ince), **kc) for C in ([(-.55, 0), (.5, 0), (.72, .2), (-.72, .2)], [(-.42, .26), (.02, .26), (.10, .80), (-.30, .74)], [(.08, .26), (.50, .26), (.42, .62), (.14, .70)])]; s.kati(s.kutu(Fv, (0, -.03, 0), (1.15, .025, .02), DEMIR), **kc) if d == 0 else None
        if d == 0: s.kati(s.cevir(dik((0, tp + .55, 0)), [(0, -.12), (.13, 0), (0, .12)], 6, KU), **kc)
    # sis çanı: galerinin deniz yüzünde demir kolda asılı
    if d < 2:
        e = yon(-.6); q = e * (gr + .75); s.kati(s.boru([e * (gr - .2) + a3(0, gy + 1.9, 0), e * (gr + .3) + a3(0, gy + 2.1, 0), q + a3(0, gy + 2.0, 0)] if d == 0 else [e * (gr - .2) + a3(0, gy + 1.9, 0), q + a3(0, gy + 2., 0)], .05, R_, 4 if d == 0 else 3), **kw); s.kati(s.boru([e * (gr - .15) + a3(0, gy, 0), e * (gr - .15) + a3(0, gy + 1.95, 0)], .055, R_, 4 if d == 0 else 3), **kw); s.kati(s.cevir(dik(q + a3(0, gy + .95, 0)), [(.44, 0), (.40, .08), (.30, .34), (.24, .66), (.17, .82), (0, .88)] if d == 0 else [(.44, 0), (.27, .5), (0, .88)], bol(d, 14, 8, 4), dmal(3., .6, renk=.95, ton=-.12)), **kw)
    # kaya üstündeki taş sahanlık, basamaklar, fırtına zinciri
    np_ = bol(d, 20, 12, 8); yp = Yol(halka(8.1, np_)); Vp = [-13., -8.4, -4.8, -2.4, -.6, .3] if d == 0 else [-13., -4., .3]; s.kabuk(yp.yuz(Vp, lambda v: .13 * (.3 - v)), yp.yuz(Vp, -2.2), yp.U, Vp, dis=mal('moloz', renk=.72, us=tam_tur(yp.U[-1], 'moloz')), ust=dict(DOSEME, renk=.8), kapali=True, bag='sabit', kume='sabit', blok=None); s.kati(s.cevir(F0, [(8.1 - 2.1, .3), (3., .3)], np_, dict(DOSEME, renk=.75), don_=-math.pi / np_), kume='sabit', bag='sabit', sinif='ana')
    if d == 0:
        F = dik((0, .3, 0), math.pi); s.kati(s.kutu(F, (0, -.02, FR(0) + .35), (1.15, .32, .5), DOSEME, pah=.04, yuz='xXyYZ', uzun=0)); s.kati(s.kutu(F, (0, -.17, FR(0) + .95), (1.35, .17, .5), DOSEME, pah=.04, yuz='xXyYZ', uzun=0)); kap = k.cer(ua(math.pi), .05); s.kati(s.kutu(kap, (0, 2.45, .05), (.95, .17, .16), dict(KOSE), pah=.03, yuz='xXyYZ', uzun=0)); [s.kati(s.kutu(kap, (q * .78, 1.15, .04), (.16, 1.15, .14), KOSE, pah=.03, yuz='xXZ', uzun=1)) for q in (-1, 1)]
        for i in range(14):
            f = TAU * (i + .5) / 14
            if abs(f - math.pi) < .3: continue
            e = yon(f) * 7.6; s.kati(s.boru([e + a3(0, .25, 0), e + a3(0, 1.25, 0)], [.07, .05], R_, 5), kume='sabit', bag='sabit'); f2 = TAU * (i + 1.5) / 14; (halat(s, e + a3(0, 1.15, 0), yon(f2) * 7.6 + a3(0, 1.15, 0), .22, .028, m=dict(DEMIR, renk=1.4, ton=.2), n=5, kn=3, kume='sabit', bag='sabit') if abs(f2 - math.pi) > .3 else None)
    # pas akıntıları: galeri konsollarının, pencere demirlerinin altında
    if d == 0:
        for i in range(ng): f = TAU * (i + .5) / ng; s.akinti(k, ua(f) + r.uniform(-.06, .06), 25.62, r.uniform(3., 9.) if i % 3 else r.uniform(8., 15.), r.uniform(.42, .95), r.uniform(.8, 1.25), dal=.05, sapma=r.uniform(-.02, .02))
        for i in range(16): f = r.uniform(0, TAU); s.akinti(k, ua(f), 26.05, r.uniform(1.2, 6.), r.uniform(.2, .5), r.uniform(.5, 1.), dal=.04)
        for p in pen: [s.akinti(k, p[0] + q * r.uniform(.12, .3), p[1] - .28, r.uniform(1.4, 4.2), r.uniform(.16, .34), r.uniform(.45, .85), dal=.03) for q in (-1, 1)]
        s.akinti(k, ua(math.pi) + .55, 2.3, 2.1, .3, .6)
        for i in range(26): f = r.uniform(0, TAU); s.akinti(k, ua(f), r.uniform(9., 25.), r.uniform(3., 9.), r.uniform(.5, 1.5), r.uniform(.25, .7), dal=.10, tur=2)
        for i in range(12): f = r.uniform(0, TAU); s.akinti(k, ua(f), r.uniform(5., 9.), r.uniform(2., 5.), r.uniform(.4, 1.1), r.uniform(.3, .7), dal=.08, tur=3)
    if d == 0:  # içerideki sarmal merdiven ve kat döşemeleri: yalnız yıkılınca görünür
        for i in range(74): f = i * TAU / 13; h = .5 + i * .36; e = yon(f); t = np.cross([0, 1, 0], e); q = [e * R_ + t * w * R_ * .24 + a3(0, h + g, 0) for g in (0, .3) for R_ in (.25, 1.9) for w in (-1, 1)]; s.kati([s._y([q[a] for a in F], mal('blok'), np.zeros((4, 2))) for F in ((4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 1, 0), (6, 7, 3, 2))], kume='duvar', sinif='ic')
    s.carp = carp_duz([dict(t='s', x=0, z=0, r=8.3, y0=-13., y1=.3, zem=1), dict(t='s', x=0, z=0, r=5.2, y0=0., y1=4.), dict(t='s', x=0, z=0, r=3.9, y0=4., y1=14.), dict(t='s', x=0, z=0, r=3.5, y0=14., y1=27.4), dict(t='s', x=0, z=0, r=gr, y0=27.3, y1=gy, zem=1), dict(t='s', x=0, z=0, r=2.7, y0=gy, y1=h1 + .2), dict(t='k', x=0, z=0, r=3., y0=h1 + .1, y1=h1 + 2.9)])
    s.durak = [[round(math.sin(f) * 3.75, 2), gy + .03, round(-math.cos(f) * 3.75, 2), round(f, 2)] for f in (-.9, 0., .9, 2.4, -2.4)]; s.balista = []; s.ates = [[0, 32., 0, 2.2], [0, 29., 0, 2.4], [0, 14., -3., 1.6], [2.5, 20, 2, 1.4]]; s.isik = [[0, 32.02, 0, 40.]]; s.boy_ref = 39.; s.parca = dict(duvar=60, galeri=14, kaide=7, oda=12, mercek=12, kubbe=8)
    s.kutuk = lambda x, y_, z: y_ < 9.5 + 1.2 * math.sin(math.atan2(x, -z) * 2 + 1) + .7 * math.sin(math.atan2(x, -z) * 5); s.bilgi = dict(can=420, mercek=[0, 32.02, 0], galeri=gy); return s
def _b_fener(P, N, kat, renk, ton, d):
    h = P[:, 1]; f = np.arctan2(P[:, 0], -P[:, 2]); R_ = np.hypot(P[:, 0], P[:, 2]); g = (kat == KNO['kesme']) & (h < 27.5) & (h > -4) & (renk > 1.25)
    lek = gur(P[:, 0] * 1.1, h * .42, P[:, 2] * 1.1); ince = gur(P[:, 0] * 2.9, h * 1.1, P[:, 2] * 2.9, 2)
    renk = np.where(g, renk * (1 + .10 * lek + .06 * ince), renk); ton = np.where(g, ton + .07 * lek, ton)
    ust = ss(15., 27., h) * (.35 + .65 * np.clip(gur(f * 9., 0, 0, 7) + .25, 0, 1)); pas = np.where(g, .24 * ust ** 1.4, 0)  # galerinin altında genel pas tülü
    soy = ss(.30, .55, gur(P[:, 0] * 1.9, h * .9, P[:, 2] * 1.9, 11) + .35 * gur(P[:, 0] * 4.1, h * 2.7, P[:, 2] * 4.1, 12)); renk = np.where(g, renk * (1 - .34 * soy), renk); ton = np.where(g, ton + .12 * soy, ton)  # boyası soyulmuş yerler
    dip = 1 - ss(1.2, 4.6, h + lek * 1.1 + ince * .4); renk = np.where(g, renk * (1 - .62 * dip), renk); ton = np.where(g, ton + .16 * dip, ton)  # boya dipte tutunmamış: çıplak granit
    tuz = ss(3.4, 5.2, h) * (1 - ss(6., 11., h)) * (.5 + .5 * ince) * (.4 + .6 * np.clip(-N[:, 0] * .6 + N[:, 2] * .8, 0, 1)); renk = np.where(g, renk * (1 + .12 * tuz), renk); return pas_uygula(renk, ton, pas, kat)
BOYA['fener'] = _b_fener
# ==================================================================== ortak süsler
def disk(s, R, y, n, m, f0=0., cx=0., cz=0., **kw):  # düz daire: doku düzlem izdüşümüyle, ezilmez
    m = M(m); kr = KARO[m['kat']]; C = [(cx + math.sin(-TAU * (i + .5) / n + f0) * R, cz - math.cos(-TAU * (i + .5) / n + f0) * R) for i in range(n)]; Y = []
    for i in range(1, n - 1): q = [C[0], C[i], C[i + 1], C[i + 1]]; Y.append(s._y([(a, y, b) for a, b in q], m, np.array([((a - cx + R) * m['us'], b - cz + R) for a, b in q]) / kr, np.tile([0, 1, 0], (4, 1))))
    s.kati(Y, **kw)
def dosek(s, w, z0, z1, y, m=DOSEME, sira=1.2, par=4., tekduze=1., **kw):
    """taş döşeme: x boyunca uzanan sıralar; w(z) -> (x0, x1). Her sıra parçalara bölünür ki kırılınca duvarla dağılsın"""
    m = M(m); v0 = m['serit'][0]; ns = max(1, int(round((z1 - z0) / sira))); dz = (z1 - z0) / ns
    for i in range(ns):
        a, b = z0 + i * dz, z0 + (i + 1) * dz; (xa0, xa1), (xb0, xb1) = w(a + 1e-3), w(b - 1e-3)
        if max(xa1 - xa0, xb1 - xb0) < .2: continue
        n = max(1, int(round((max(xa1, xb1) - min(xa0, xb0)) / par))); of = float(s.r.uniform(0, 4.8)); rn = 1 + s.r.uniform(-.10, .10) * tekduze
        for j in range(n): p = [(xa0 + (xa1 - xa0) * j / n, a), (xa0 + (xa1 - xa0) * (j + 1) / n, a), (xb0 + (xb1 - xb0) * (j + 1) / n, b), (xb0 + (xb1 - xb0) * j / n, b)][::-1]; s.kati([s._y([(x, y, z) for x, z in p], dict(m, renk=m['renk'] * rn), np.array([((x - min(xa0, xb0)) * m['us'] + of, v0 + (z - a) / dz * m['serit'][1]) for x, z in p]) / KARO[m['kat']], np.tile([0, 1, 0], (4, 1)))], **kw)
def kor(s, F, w, h, z=0., e0=.035, e1=.004, sivri_=False, goz=0, **kw):  # içeride ateş yanan karanlık göz: dipten yukarı sönen sıcak yüz
    o, R = F; q = [(-w, 0), (w, 0), (w, h), (-w, h)]; s.kati([s.camli([o + R @ a3(x, y, z) for x, y in q], np.array([e0, e0, e1, e1]), goz)], **kw)
def fener_as(s, p, boy=.42, kol=None, **kw):  # asılı demir fener (ışıklı): p tepe noktası; kol: duvardaki tutunma yeri
    p = a3(*p); d = s.d; w = boy * .30; F = dik(p - a3(0, boy, 0), .5)
    s.kati(s.kutu(F, (0, boy * .45, 0), (w, boy * .36, w), CAM, yuz='xXzZ', e=1.), **kw)
    if d < 2: s.kati(s.cevir(dik(p - a3(0, boy * .24, 0)), [(w * 1.75, 0), (w * .5, boy * .20), (0, boy * .24)], 4, dict(DEMIR, renk=.9), yum=False), **kw)
    if d == 0:
        s.kati(s.kutu(F, (0, boy * .05, 0), (w * 1.2, boy * .05, w * 1.2), DEMIR), **kw); [s.kati(s.kutu(F, (a * w, boy * .45, b * w), (boy * .035, boy * .38, boy * .035), DEMIR, yuz='xXzZ', uzun=1), **kw) for a in (-1, 1) for b in (-1, 1)]
        if kol is not None: k = a3(*kol); s.kati(s.boru([k, k + a3(0, .16, 0) + (p - k) * [.5, 0, .5], p + a3(0, .02, 0)], .028, DEMIR, 4), **kw)
    s.isik.append([round(float(p[0]), 2), round(float(p[1] - boy * .5), 2), round(float(p[2]), 2), 1.])
def kemerli_goz(s, k, u, v0, en, boy, isik=0., cik=.10, kal=.32, kume=None, m=KEMER):
    """dikdörtgen oyuğu yuvarlak kemere çeviren taş çerçeve; içinde sıcak ışık"""
    F = k.cer(u % k.U[-1] if k.kapali else u, v0); w = en / 2; ys = boy - w; n = bol(s.d, 7, 4, 3); kk = dict(kume=kume or k.kume); ic_ = [(w * math.cos(a), ys + w * math.sin(a)) for a in np.linspace(0, math.pi, n + 1)]; P = [(w, -.02)] + ic_ + [(-w, -.02)]; kemer_halka(s, F, P, kal, cik, m=m, **kk); Y = []; mm = dict(KOSE, renk=.8)
    for q in (-1, 1):
        A = [p for p in ic_ if p[0] * q >= -1e-6]; A = A if q > 0 else A[::-1]
        for a, b in zip(A[:-1], A[1:]): Q = [F[0] + F[1] @ a3(*p, -.10) for p in ((a[0], a[1]), (q * w, a[1]), (q * w, b[1] + .02), (b[0], b[1]))]; Q = Q if q > 0 else Q[::-1]; Y.append(s._y(Q, mm, s._uv(M(mm), np.array([p[0] for p in ((a[0], 0), (w, 0), (w, 0), (b[0], 0))]) + 1, np.array([a[1], a[1], b[1], b[1]]) - ys, boy - ys, 0)))
    s.kati(Y, **kk); (kor(s, F, w * .98, boy * .97, -.62, isik, isik * .12, goz=int(u * 3) % 6, **kk) if isik > 0 else None)
def fici(s, F, r=.36, h=.95, n=None, **kw):  # F: dip ortası çerçevesi (y ekseni boyunca)
    n = n or bol(s.d, 10, 6, 5); s.kati(s.cevir(F, [(r * .82, 0), (r, h * .3), (r, h * .7), (r * .82, h)] if s.d == 0 else [(r * .9, 0), (r, h * .5), (r * .9, h)], n, mal('tahta', serit=(2.4 + .4 * int(s.r.integers(0, 6)), .4), renk=s.r.uniform(.75, 1.05)), kapak=2 if s.d == 0 else True), sinif='ana', **kw); ([s.kati(s.cevir(F, [(r * .93, h * t - .035), (r * 1.05, h * t - .035), (r * 1.05, h * t + .035), (r * .93, h * t + .035)], n, DEMIR, yum=False), **kw) for t in (.2, .8)] if s.d == 0 else None)
def sandik_kutu(s, F, w, h, b, **kw):  # tahta sandık: çerçeve çıtalı
    m = mal('tahta', serit=(.24 * int(s.r.integers(0, 6)), .96), renk=s.r.uniform(.72, 1.15)); s.kati(s.kutu(F, (0, h / 2, 0), (w / 2, h / 2, b / 2), m, yuz='xXYzZ', uzun=0), sinif='ana', **kw)
    if s.d == 0:
        km = KIRIS(int(s.r.integers(0, 6)), renk=s.r.uniform(.8, 1.1))
        for q in (-1, 1):
            for z in (-1, 1): s.kati(s.kutu(F, (q * (w / 2 - .05), h / 2, z * (b / 2 + .005)), (.055, h / 2, .03), km, yuz='xXzZ', uzun=1), **kw)
            s.kati(s.kutu(F, (0, .06 if q < 0 else h - .05, 0), (w / 2 + .025, .055, b / 2 + .03), km, yuz='xXYyzZ', uzun=0), **kw)
def babalar(s, P, y, h=.75, r=.24, **kw):  # iskele babası: mantar başlı döküm; dibinde halat turları
    for x, z in P: F = dik((x, y, z)); s.kati(s.cevir(F, [(r * 1.25, 0), (r, .10), (r * .86, h * .55), (r * 1.35, h * .72), (r * 1.4, h * .86), (r * .9, h), (0, h * 1.04)] if s.d == 0 else [(r, 0), (r * .9, h * .6), (r * 1.4, h * .8), (0, h)], bol(s.d, 9, 6, 4), dict(DEMIR, renk=1.1, ton=.18)), **kw)
def halat_yumak(s, x, y, z, R=.42, tur=3, **kw):  # roda edilmiş halat
    for i in range(tur if s.d == 0 else 1): halka_boru(s, R - .05 * i, y + .06 + .085 * i, .055 if s.d == 0 else .11, IPM if s.d == 0 else mal('saz', renk=.8), bol(s.d, 12, 6, 5), bol(s.d, 4, 3, 3), cx=x, cz=z, **kw)
# ==================================================================== LİMAN BURCU
def burc(d):
    """yuvarlak liman tabyası, 27 m geniş. Deniz yüzü -Z. Alt kat seğirdimi 6,6 m (ahşap sundurmalı), top döşemesi 18 m: üç balista yeri, işaret sepeti, arkada merdiven kulesi. ±X yanlarında zincir ağzı, +Z'de kapı"""
    s = YapiL('burc', d); r = s.r; n = bol(d, 36, 20, 12); RA, hA, RB, H = 13.2, 6.6, 11.0, 18.; hg = H - .6; ua = lambda f, L: ((-f / TAU - .5 / n) % 1) * L; TB = dict(kat='blok'); uo = 3.7
    yA = Yol(halka(RA, n)); LA = yA.U[-1]; sev = lambda v: 1.7 * max(0, 1 - max(v, 0) / 5.4) ** 1.5; VA = np.array([-7.2, -4.8, -2.4, -1.2, 0, 1.2, 2.4, 3.6, 4.8, 6.0, hA] if d == 0 else [-7.2, 0, 2., 4.8, hA] if d == 1 else [-7.2, 0, 4., hA]); dar = [(ua(f, LA) - .16, ua(f, LA) + .16, 2.4, 3.6, 1.1, KARA, 0) for f in np.radians([-66, -48, -30, -10, 12, 32, 50, 68, 128, -128])] if d == 0 else []
    kap = [(ua(math.pi, LA) - 1.4, ua(math.pi, LA) + 1.4, 0., 3.6, .8, mal('tahta', dik=True, renk=.62), 0)] if d == 0 else []
    k = s.kabuk(yA.yuz(VA, lambda v: sev(v)), yA.yuz(VA, lambda v: 9.2 - RA), yA.U, VA, dis=tk(uo, 0, tam_tur(LA), renk=.74), ic=mal('moloz', renk=.8), ust=dict(DOSEME, renk=.8), nis=dar + kap, kapali=True, yuzluk=5, blok=1.4)
    if d == 0: silme(s, k, 5.95, h=.4, cik=.16)
    [disk(s, RA - .3, hA + .01, n, mal('blok', renk=.85), kume='duvar', sinif='ana')] if d else [s.kati(s.cevir(dik(), [(RA - .35 - 1.1 * i, hA + .01), (RA - 1.45 - 1.1 * i, hA + .01)], n, dict(DOSEME, renk=.78), don_=-math.pi / n), sinif='ana') for i in range(2)]
    yk = Yol(halka(RA - .02, n)); mazgal(s, yk, hA, T=.62, en=1.9, bos=1.0, h0=.7, h1=1.55, kume='altkor', uo=uo, kirik=.14)
    # üst gövde
    yB = Yol(halka(RB, n)); LB = yB.U[-1]; goz = [(ua(math.radians(a), LB), hA, 1.6, 2.4, r.uniform(.03, .06)) for a in (-93, -62, -31, 0, 31, 62, 93)]; pen = [(ua(math.radians(a), LB), 12., .8, 1.8, e) for a, e in ((-78, .8), (-46, .6), (-15.5, 1.), (15.5, .7), (46, .9), (78, .55), (130, .8), (-130, .7), (165, .6))]
    nis = ([(u - w / 2, u + w / 2, v, v + b, 1.3, KARA, 0) for u, v, w, b, e in goz] + [cam(*p, w=.5) for p in pen] + [(ua(math.radians(a), LB) - .15, ua(math.radians(a), LB) + .15, 14.4, 15.6, .9, KARA, 0) for a in (-62, -31, 0, 31, 62, 100, -100)]) if d == 0 else []
    VB = satir(hg, bol(d, 1.2, 5.4, 99), [x for q in nis for x in q[2:4]], hA - .6 if d < 2 else hA - .4); f_ = lambda v: .55 * max(0, 1 - (v - hA) / 5.) ** 1.6
    kb = s.kabuk(yB.yuz(VB, f_), yB.yuz(VB, -2.6), yB.U, VB, dis=tk(uo + 4, 0, tam_tur(LB), renk=.80), ic=mal('moloz', renk=.8), nis=nis, kapali=True, yuzluk=6, kume='ust', blok=1.3); s.govde = kb
    if d < 2:
        for g in goz: kemerli_goz(s, kb, *g[:4], isik=g[4]) if d == 0 else kor(s, kb.cer(g[0], g[1]), .55, 2.0, .08, g[4] * .5, .002, kume='ust')
        for p in pen: pencere(s, kb, *p[:4]) if d == 0 else camkare(s, kb, p, derin=True, kume='ust')
        silme(s, kb, 10.8, cik=.18); silme(s, kb, 10.8, cik=.2) if False else None
    else: [camkare(s, kb, p, derin=True, kume='ust') for p in pen]
    ro = RB + 1.5; yo = Yol(halka(ro, n)); nk = int(round(TAU * RB / 1.25))
    if d == 0: konsollar(s, kb, [(i + .5) * LB / nk for i in range(nk)], hg - 1.75, 1.75, 1.56, .46, kume='ust')
    else: s.kati(s.cevir(dik(), [(RB - .02, hg - 1.8), (ro, hg)], n, dict(KOSE, renk=.62), yum=False, don_=-math.pi / n), sinif='ana', kume='ust')
    kz = [0, .6]; s.kabuk(yo.yuz(kz, .1, hg), yo.yuz(kz, -3.6, hg), yo.U, kz, dis=SILME, ust=dict(DOSEME, renk=.8), kapali=True, alt_gor=True, kume='doseme', blok=2.4)
    rd = ro - .5; (dosek(s, lambda z: (-math.sqrt(max(rd * rd - z * z, 0)), math.sqrt(max(rd * rd - z * z, 0))), -rd, rd, H + .02, m=dict(DOSEME, renk=.82), kume='doseme', sinif='ana') if d == 0 else disk(s, rd, H + .02, n, mal('blok', renk=.8), kume='doseme', sinif='ana'))
    # korkuluk: üç balistanın önü alçak ve geniş
    BF = [math.radians(a) for a in (-62, 0, 62)]; Lo = yo.U[-1]; D = []; gen_ = [(ua(b, Lo), 1.9) for b in BF]; nm = int(round(Lo / 2.75)); w = Lo / nm
    for i in range(nm):
        c = (i + .5) * w
        if any(min(abs(c - u), Lo - abs(c - u)) < g + 1.15 for u, g in gen_): continue
        D.append((c - .46, c + .46, 1.1, 2.2))
    for u, g in gen_: a, b = u - g, u + g; D += [(a, b, .62, 2.2)] if a > 0 and b < Lo else [(a % Lo, Lo, .62, 2.2), (0, b % Lo, .62, 2.2)]
    Vm = np.array([0, .62, 1.1, 1.65, 2.2]) if d == 0 else np.array([0, .62, 1.1, 2.2]); km = s.kabuk(yo.yuz(Vm, .02, H), yo.yuz(Vm, -.72, H), yo.U, Vm, dis=tk(uo, .1, tam_tur(Lo), renk=.80), ust=dict(KAPAK, renk=.85), delik=D, kapali=True, ic_gor=d < 2, kume='korkuluk', blok=1.)
    for b in BF:  # balista kürsüleri
        F = dik(yon(b) * 8.5 + a3(0, H, 0), b); s.kati(s.cevir(F, [(2.55, 0), (2.45, .34)], bol(d, 16, 10, 7), KOSE, yum=False, kapak=False), kume='doseme'); disk(s, 2.45, H + .34, bol(d, 16, 10, 7), mal('blok', renk=.95), cx=F[0][0], cz=F[0][2], kume='doseme', sinif='ana')
    # merdiven kulesi
    cx, cz, rt, ht = 0., 8.1, 2.25, 5.6; nt = bol(d, 14, 9, 7); P = halka(rt, nt); yt = Yol([(x + cx, z + cz) for x, z in P]); Lt = yt.U[-1]; ut = lambda f: ((-f / TAU - .5 / nt) % 1) * Lt; pt = [(ut(.75), 3., .5, 1.2, .9), (ut(-.75), 3., .5, 1.2, .7), (ut(2.5), 3., .5, 1.2, .8)]; Vt = satir(ht, bol(d, 1.2, 9, 99), [3., 4.2, 2.4] if d == 0 else []); kt = s.kabuk(yt.yuz(Vt, 0, H), yt.yuz(Vt, -.5, H), yt.U, Vt, dis=tk(uo + 2, 0, tam_tur(Lt)), kapali=True, kume='kulecik', nis=([cam(*p, w=.25) for p in pt] + [(ut(0) - .5, ut(0) + .5, 0, 2.4, .22, mal('tahta', dik=True, renk=.8), 0)]) if d == 0 else [], blok=1.); [camkare(s, kt, p, kume='kulecik') for p in pt] if d == 1 else None
    s.kati(s.cevir(dik((cx, 0, cz)), [(rt, H + ht - .45), (rt + .3, H + ht - .05), (rt + .3, H + ht + .08)] if d < 2 else [(rt, H + ht - .3), (rt + .3, H + ht)], nt, KOSE, yum=False, don_=-math.pi / nt), kume='kulecik', sinif='ana'); kulah(s, rt + .12, H + ht + .2, 5.2, nt, merkez=(cx, cz), sacak=.4); tepelik(s, (cx, H + ht + 5.2, cz), h=2.4, f=.9)
    # işaret sepeti
    sp = yon(math.radians(-146)) * 9.6 + a3(0, H, 0); kd = dict(kume='sepet')
    if d < 2: [s.kati(s.boru([sp + yon(a) * .75, sp + yon(a) * .14 + a3(0, 2.4, 0), sp + yon(a) * .5 + a3(0, 3.3, 0)], .075, dict(DEMIR, renk=1.1), 4 if d == 0 else 3), **kd) for a in (0, 2.1, 4.2)]
    s.kati(s.cevir(dik(sp + a3(0, 2.7, 0)), [(.25, 0), (.85, .5), (1.05, 1.15)], bol(d, 10, 6, 4), dict(KUSAK, renk=1.1, ton=.1), yum=False), sinif='ana', **kd); s.kati(s.cevir(dik(sp + a3(0, 2.7, 0)), [(1.0, 1.12), (.2, .3)], bol(d, 10, 6, 4), dict(KUSAK, renk=.35), yum=False), **kd)
    # seğirdim sundurması: dikmeler, kiriş, padavra örtü (ön 220 derece)
    ns = bol(d, 20, 10, 5); A = np.radians(np.linspace(112, -112, ns + 1)); kh = dict(kume='sundurma', grup='hurdic'); JR = [(RA + .75, hA + 2.35), (RA - .75, hA + 3.2), (RB + .2, hA + 3.95)] if d < 2 else [(RA + .75, hA + 2.35), (RB + .2, hA + 3.95)]; O = np.array([[yon(f) * a + a3(0, b, 0) for a, b in JR] for f in A]); U = np.concatenate([[0], np.cumsum([math.radians(224 / ns) * RA] * ns)]); Vv = np.concatenate([[0], np.cumsum([math.hypot(JR[i + 1][0] - JR[i][0], JR[i + 1][1] - JR[i][1]) for i in range(len(JR) - 1)])]); s.kabuk(O, O - a3(0, .16, 0), U, Vv, dis=mal('padavra', uo=1.), ic=mal('tahta', serit=(0, 1.2), renk=.6), kesik=mal('tahta', serit=(0, .24), renk=.85), alt_gor=d < 2, blok=2.4, **kh)
    if d < 2:
        for i, f in enumerate(A):
            e = yon(f); (kirisle(s, e * (RA - .75) + a3(0, hA, 0), e * (RA - .75) + a3(0, hA + 3.05, 0), .22, .22, no=i % 6, ust=e, **kh) if d == 0 or i % 2 == 0 else None)
            if d == 0: kirisle(s, e * (RA + .6) + a3(0, hA + 2.24, 0), e * (RB + .1) + a3(0, hA + 3.76, 0), .14, .18, no=(i * 5) % 6, yuz='xyYzZ', **kh); (kirisle(s, e * (RA - .75) + a3(0, hA + 2.96, 0), yon(A[i + 1]) * (RA - .75) + a3(0, hA + 2.96, 0), .18, .2, no=2, **kh) if i < ns else None)
        for a in (-108, -47, 16, 78): e = yon(math.radians(a)) * (RA - .45); fener_as(s, e + a3(0, hA + 2.6, 0), .5, **kh)
    # zincir ağızları: iki yanda demir çerçeveli çıkma blok
    for q in (-1, 1):
        F = dik((0, 0, 0), q * math.pi / 2); z = RA + 1.05; kz_ = dict(kume='duvar', sinif='ana'); s.kati(s.kutu(F, (0, 3.1, z - .8), (2.1, 2.5, 1.1), mal('blok', renk=.95, uo=q * 2.), pah=.12 if d == 0 else 0, yuz='xXYyZ', uzun=0), **kz_)
        if d < 2: s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, z + .32) for a, b in ((-.95, 1.9), (.95, 1.9), (.95, 4.1), (-.95, 4.1))], KARA), kume='duvar'); [s.kati(s.kutu(F, c_, h_, dict(KUSAK, renk=1.3, ton=.3), yuz='xXyYZ'), kume='duvar') for c_, h_ in (((0, 4.3, z + .36), (1.3, .2, .12)), ((0, 1.72, z + .42), (1.3, .2, .2)), ((-1.12, 3., z + .36), (.18, 1.2, .12)), ((1.12, 3., z + .36), (.18, 1.2, .12)))]
    for a, en, by in ((-46, 1.9, 7.2), (46, 1.9, 7.2)) if d < 2 else (): sancak(s, dik(yon(math.radians(a)) * (RB + .05) + a3(0, 17., 0), math.radians(a)), en=en, boy=by, kat=6, kume='ust') if False else None
    for a in (-31, 31): sancak(s, dik(yon(math.radians(a)) * (RB + .08) + a3(0, 16.9, 0), math.radians(a)), en=2.1, boy=6.0, kat=6, kume='ust')
    if d == 0:
        F = k.cer(ua(math.pi, LA), .05); kemer_halka(s, F, [(1.4, 0), (1.4, 2.4), (1.0, 3.3), (0, 3.7), (-1.0, 3.3), (-1.4, 2.4), (-1.4, 0)], .5, .18); [s.kati(s.kutu(F, (0, h, .02), (1.4, .13, .05), dict(KUSAK, renk=1.2, ton=.2), yuz='xXyYZ')) for h in (.6, 1.6, 2.6)]
        for f in np.radians([-88, -52, -18, 21, 55, 86, 140, -140, 170]): s.akinti(k, ua(f, LA), 5.9, r.uniform(2, 4.5), r.uniform(.5, 1.3), r.uniform(.4, .8), dal=.08, tur=2)
        for f in np.radians([-90, 90]): [s.akinti(k, ua(f, LA) + g, 1.4, 2.2, .7, .9, tur=1) for g in (-1.2, 1.3)]
        for f in np.radians([-70, -38, -8, 8, 38, 70, 110, -110]): s.akinti(kb, ua(f, LB), 15.5, r.uniform(3, 6), r.uniform(.5, 1.2), r.uniform(.35, .7), dal=.08, tur=2)
        for f in np.radians([-78, -46, -15.5, 15.5, 46, 78]): s.akinti(kb, ua(f, LB) + .3, 11.8, r.uniform(1.5, 3), .3, r.uniform(.5, .9), tur=1)
        dosek(s, lambda z: (-math.sqrt(max(8.6 ** 2 - z * z, 0)), math.sqrt(max(8.6 ** 2 - z * z, 0))), -8.6, 8.6, 9.8, m=mal('tahta', serit=(0, 1.2)), kume='ust', sinif='ic')  # ara kat: yalnız yıkıntıda görünür
    s.carp = carp_duz([dict(t='s', x=0, z=0, r=RA + 1.1, y0=-7., y1=3.), dict(t='s', x=0, z=0, r=RA + .1, y0=3., y1=hA, zem=1), dict(t='s', x=0, z=0, r=RB + .4, y0=hA, y1=hg - 1.2), dict(t='s', x=0, z=0, r=ro + .1, y0=hg - 1.2, y1=H, zem=1), dict(t='s', x=0, z=cz, r=rt + .2, y0=H, y1=H + ht), dict(t='k', x=0, z=cz, r=rt + .5, y0=H + ht, y1=H + ht + 5.4, g=1)] + [dict(t='d', x=q * (RA + .7), z=0, hx=1.0, hz=2.1, a=0, y0=-4., y1=5.6) for q in (-1, 1)])
    dz_ = lambda f, R_, y: [round(math.sin(f) * R_, 2), y, round(-math.cos(f) * R_, 2), round(f, 3)]
    s.durak = [dz_(math.radians(a), 11.1, H + .04) for a in (-98, -82, -38, -24, 24, 38, 82, 98)] + [dz_(math.radians(a), 11.9, hA + .03) for a in (-100, -75, -47, -16, 16, 47, 75, 100)]; s.balista = [dz_(b, 8.5, H + .36) for b in BF]; s.ates = [[0, H + 1.2, -3., 3.2], [-7, hA + 2.5, -10., 2.2], [7, hA + 2.5, -10., 2.2], [0, H + ht + 1.5, cz, 2.]]; s.boy_ref = 18.
    s.parca = dict(duvar=34, ust=38, doseme=20, korkuluk=16, altkor=12, kulecik=7, cati=6, sundurma=14, sepet=2); a_ = r.uniform(0, 6, 3); s.kutuk = lambda x, y_, z: y_ < 3.9 + 1.4 * math.sin(math.atan2(x, -z) * 2 + a_[0]) + 1.0 * math.sin(math.atan2(x, -z) * 5 + a_[1]) + 2.6 * max(0., z / 13.); s.bilgi = dict(can=700, devril=[0, 1], isaret=[round(float(sp[0]), 2), round(float(sp[1]) + 3.7, 2), round(float(sp[2]), 2), 1.15], yanar=1, zincir=[[-(RA + 1.3), 3., 0], [RA + 1.3, 3., 0]]); return s
def _b_burc(P, N, kat, renk, ton, d):
    h = P[:, 1]; tas = np.isin(kat, (KNO['blok'], KNO['moloz'], KNO['kesme'])); lek = gur(P[:, 0] * .5, h * .35, P[:, 2] * .5); ince = gur(P[:, 0] * 1.7, h * 1.1, P[:, 2] * 1.7, 2); renk = np.where(tas, renk * (1 + .16 * lek + .07 * ince), renk); ton = np.where(tas, ton + .22 * lek + .12, ton)  # deniz havası: soğuk gri
    dip = 1 - ss(-.4, 2.6, h + lek * .9); renk = np.where(tas, renk * (1 - .45 * dip), renk); tuz = ss(2., 3.4, h) * (1 - ss(4., 6.4, h)) * np.clip(ince * .8 + .3, 0, 1); return np.where(tas, renk * (1 + .30 * tuz), renk), ton
BOYA['burc'] = _b_burc
# ==================================================================== İNCE GÖZETLEME KULESİ
def burc_kule(d):
    """ince gözetleme kulesi, 29 m: hafif daralan yuvarlak taş gövde, üstünde sekizgen ahşap bakı odası (sahanlık 19,8 m), arduvaz külah, içinde fener. Önü -Z, kapısı +Z"""
    s = YapiL('burc_kule', d); r = s.r; n = bol(d, 16, 10, 7); H = 19.2; R0 = 2.7; y = Yol(halka(R0, n)); L = y.U[-1]; ua = lambda f: ((-f / TAU - .5 / n) % 1) * L; uo = 5.1; f_ = lambda v: 1.1 * max(0, 1 - max(v, 0) / 4.6) ** 1.6 - .026 * max(v, 0)
    pen = [(ua(f), v, .5, 1.2, e) for f, v, e in ((.4, 4.8, .8), (-1.6, 8.4, 1.), (1.9, 12., .7), (-.3, 15.6, .9))]; nis = ([cam(*p, w=.35) for p in pen] + [(ua(math.pi) - .5, ua(math.pi) + .5, 0., 2.4, .4, mal('tahta', dik=True, renk=.7), 0)] + [(ua(f) - .12, ua(f) + .12, v, v + 1.2, .7, KARA, 0) for f, v in ((2.6, 6.), (-2.4, 10.8), (0., 10.8))]) if d == 0 else []
    V = satir(H, bol(d, 1.2, 5.4, 99), [x for q in nis for x in q[2:4]], -3.6 if d < 2 else -2.); V = np.unique(np.concatenate([V, bol(d, [1.2, 2.4, 4.8], [1.8, 4.8], [4.8])])); V = np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > .25])
    k = s.kabuk(y.yuz(V, f_), y.yuz(V, lambda v: f_(v) * .4 - 1.0), y.U, V, dis=mal('moloz', uo=uo, us=tam_tur(L, 'moloz'), renk=.82), nis=nis, kapali=True, yuzluk=3, blok=1.); [pencere(s, k, *p[:4], cita=False) if d == 0 else camkare(s, k, p, derin=True) for p in pen]
    if d < 2: silme(s, k, 11.4 if d == 0 else 10.8, h=.35, cik=.13)
    if d == 0: F = k.cer(ua(math.pi), .05); kemer_halka(s, F, [(.5, 0), (.5, 2.0), (.35, 2.4), (0, 2.6), (-.35, 2.4), (-.5, 2.0), (-.5, 0)], .3, .1)
    # bakı odası: sekizgen, dirsekli
    kw = dict(kume='ust'); ko = 8 if d < 2 else 6; Re = 3.35; rg = R0 - .026 * H; A = [TAU * (i + .5) / ko for i in range(ko)]; P = lambda f, R_, h: yon(f) * R_ + a3(0, h, 0)
    for i, f in enumerate(A):
        if d < 2: kirisle(s, P(f, rg - .3, H - .12), P(f, Re + .15, H - .12), .22, .26, no=i % 6, **kw); kirisle(s, P(f, rg - .02, H - 1.7), P(f, Re - .25, H - .22), .18, .2, no=2, yuz='yYzZ', **kw)
        kirisle(s, P(f, Re - .12, H), P(f, Re - .12, H + 3.5), .2, .2, no=i % 6, ust=yon(f), sinif='ana', **kw)
    G = [P(f, Re, 0) for f in A][::-1]; yg = Yol([(p[0], p[2]) for p in G]); Lg = yg.U[-1]; Vg = [0, 1.15] if d else [0, .6, 1.15]; s.kati(s.cevir(dik(), [(rg, H - .02), (Re + .1, H - .02), (Re + .1, H + .12), (0., H + .12)], ko, TAHTA, yum=False, don_=math.pi / ko), sinif='ana', kume='doseme')
    s.kabuk(yg.yuz(Vg, 0, H + .12), yg.yuz(Vg, -.09, H + .12), yg.U, Vg, dis=mal('tahta', serit=(0, 2.4), dik=True, renk=.9), ic=mal('tahta', serit=(0, 2.4), dik=True), kesik=TAHTA, kapali=True, ic_gor=d < 2, blok=1.3, **kw)
    if d < 2:
        for i in range(ko): a, b = A[i], A[(i + 1) % ko]; kirisle(s, P(a, Re - .10, H + 1.32), P(b, Re - .10, H + 1.32), .16, .12, no=i % 6, **kw); kirisle(s, P(a, Re - .12, H + 3.42), P(b, Re - .12, H + 3.42), .18, .22, no=(i + 2) % 6, **kw); ([kirisle(s, P(a, Re - .12, H + 2.8), P(a, Re - .12, H + 2.8) * [1, 0, 1] * .72 + P(b, Re - .12, 0) * .28 + a3(0, H + 3.36, 0), .10, .12, no=3, yuz='xyYzZ', **kw), kirisle(s, P(b, Re - .12, H + 2.8), P(b, Re - .12, H + 2.8) * [1, 0, 1] * .72 + P(a, Re - .12, 0) * .28 + a3(0, H + 3.36, 0), .10, .12, no=3, yuz='xyYzZ', **kw)] if d == 0 else None)
    kulah(s, Re, H + 3.5, 5.6, ko, sacak=.55, merkez=(0, 0)) if d < 2 else kulah(s, Re, H + 3.5, 5.6, ko, sacak=.5); tepelik(s, (0, H + 8.9, 0), h=2.2, f=.5); fener_as(s, (0, H + 3.15, 0), .72 if d < 2 else 1.2, kume='ust')
    if d < 2: sancak(s, dik((0, H - 1.9, -(rg + .16))), en=1.3, boy=5.6, kat=5)
    if d == 0: [s.akinti(k, ua(f), H - 1.8, r.uniform(3, 7), r.uniform(.3, .8), r.uniform(.4, .8), dal=.05, tur=2) for f in np.linspace(.2, 6., 9)]; [s.akinti(k, p[0], p[1] - .3, r.uniform(1, 2.4), .25, .8) for p in pen]
    s.carp = carp_duz([dict(t='s', x=0, z=0, r=3.3, y0=-3., y1=3.), dict(t='s', x=0, z=0, r=2.6, y0=3., y1=H), dict(t='s', x=0, z=0, r=Re, y0=H - .2, y1=H + .12, zem=1), dict(t='s', x=0, z=0, r=Re, y0=H + .1, y1=H + 1.3), dict(t='k', x=0, z=0, r=Re + .6, y0=H + 3.2, y1=H + 9.1, g=1)]); yy = round(H + .14, 2); s.durak = [[round(math.sin(a) * 2.2, 2), yy, round(-math.cos(a) * 2.2, 2), round(a, 2)] for a in (-.5, .5, 1.9, -1.9, 3.1)]; s.balista = [[0, yy, 0, 0]]
    s.ates = [[0, H + 1.6, 0, 2.2], [0, H + 5, 0, 1.8], [0, 8, -2.6, 1.]]; s.boy_ref = 20.; s.parca = dict(duvar=30, ust=16, doseme=3, cati=8); s.kutuk = kutuk_yuvarlak(s, 4.4, 2.6); s.bilgi = dict(can=220, devril=[1, 0]); return s
# ==================================================================== RIHTIM: deniz y = 0, döşeme y = 3,6 (harita_liman.json iskele1.y); yüzü -Z'ye (denize) bakar
QY, QW = 3.6, 13.6; TAS_R = lambda uo=0., renk=.80, v0=0.: cmal(v0=v0, renk=renk, ton=.02, uo=uo)
def _rihtim_yuz(s, yol, d, L, uo, uc=(True, True), delik=(), en_ic=4.2, pah=None, **kw):  # iri kesme taş rıhtım duvarı: sekiz metre dipten döşemeye, hafif yatık
    V = np.concatenate([csatir(-9.2 + .0, QY)]) if d == 0 else np.array([-9.2, -5.7, -2.2, 1.3, QY]) if d == 1 else np.array([-9.2, -5.7, -2.2, 1.3, QY]); f = lambda v: .06 * (QY - v)
    return s.kabuk(yol.yuz(V, f), yol.yuz(V, -en_ic), yol.U, V, dis=TAS_R(uo, v0=-9.2), ic=mal('moloz'), kesik='ic', ust=dict(DOSEME, renk=.8), delik=delik, uc=uc, blok=1.5, ust_gor=False, **kw)
def rihtim(d, ad='rihtim', merdiven=True):
    """taş rıhtım, 24 m (rihtim_duz: merdivensiz): ön duvar, harpuşta, iskele babaları, usturmaça kazıkları, halka demirler, suya inen basamaklar (x 4..11), taş döşeme 13,6 m içeri"""
    s = YapiL(ad, d); r = s.r; L, W = 24., QW; hx = L / 2; x0, x1, bw = 3.6, 10.8, 1.9; y = Yol([(hx, 0.), (-hx, 0.)], kapali=False, ekle=bol(d, 3., None, None)); sil = lambda y_: (hx - y_[1], hx - y_[0]); D = []; nb = 10
    # merdiven oyuğu: duvarın önü basamak basamak alçalır
    if d < 2 and merdiven:
        nb = 13 if d == 0 else 4; xb = np.linspace(x0, x1, nb + 1); yb = np.linspace(QY, -.7, nb + 1)
        for i in range(nb): D.append((hx - xb[i + 1], hx - xb[i], yb[i + 1], QY))
    Vc = csatir(-9.2, QY); V = np.unique(np.round(np.concatenate([Vc, [q for q in yb[1:-1] if np.abs(Vc - q).min() > .13] if merdiven else []]), 3)) if d == 0 else np.array([-9.2, -5.7, -2.2, 1.3, QY]); D2 = [(a, b, next(v for v in V if v >= c - .16), QY) for a, b, c, _ in D] if d == 0 else []
    f = lambda v: .05 * (QY - v); k = s.kabuk(y.yuz(V, f), y.yuz(V, lambda v: -bw), y.U, V, dis=TAS_R(1.3, v0=-9.2), ic=TAS_R(3.3, v0=-9.2, renk=.7), kesik='ic', ust=dict(DOSEME, renk=.8), delik=D2, uc=(False, False), blok=1.5, ust_gor=d > 0, ic_gor=d == 0)
    if d == 0 and merdiven:  # oyuğun arka duvarı ve basamaklar
        yi = Yol([(x1 + .02, bw), (x0 - .02, bw)], kapali=False, ekle=3.); Vi = csatir(-2.2, QY); s.kabuk(yi.yuz(Vi, 0), yi.yuz(Vi, -.8), yi.U, Vi, dis=TAS_R(2.2, v0=-2.2, renk=.72), ust=dict(DOSEME, renk=.8), kume='duvar', blok=1.5)
        for i in range(nb): a, b = xb[i], xb[i + 1]; yy = next(v for v in V if v >= yb[i + 1] - .16); s.kati(s.dortgen([(a, yy + .01, bw), (b, yy + .01, bw), (b, yy + .01, -.05), (a, yy + .01, -.05)], dict(DOSEME, renk=.7), uv=np.array([[0, 2.3], [b - a, 2.3], [b - a, 3.4], [0, 3.4]]) / 4.8 + [i * .21, 0]), sinif='ana')
    xy = [(-hx, x0), (x1, hx)] if d < 2 and merdiven else [(-hx, hx)]
    # harpuşta: iri kenar taşları
    for a, b in xy:
        nh = bol(d, max(1, int(round((b - a) / 1.7))), 2, 1)
        for i in range(nh): u0, u1 = a + (b - a) * i / nh, a + (b - a) * (i + 1) / nh; s.kati(s.kutu(dik(((u0 + u1) / 2, QY + .02 + r.uniform(-.015, .02) * (d == 0), .40)), (0, 0, 0), ((u1 - u0) / 2 - (.012 if d == 0 else 0), .17, .62), dict(KAPAK, renk=.95 * r.uniform(.85, 1.1)), pah=.05 if d == 0 else 0, yuz='xXyYzZ' if d == 0 else 'yYZ', uzun=0), kume='kapak', sinif='ana')
    if d == 0 and merdiven: [s.kati(s.kutu(dik((x, QY + .02, bw / 2)), (0, 0, 0), (.2, .17, bw / 2 + .1), dict(KAPAK, renk=.9), pah=.05, uzun=2), kume='kapak') for x in (x1 + .15,)]; s.kati(s.kutu(dik(((x0 + x1) / 2, QY + .02, bw + .2)), (0, 0, 0), ((x1 - x0) / 2 + .3, .17, .32), dict(KAPAK, renk=.92), pah=.05, uzun=0), kume='kapak')
    # döşeme
    m = dict(DOSEME, renk=.82) if d == 0 else mal('blok', renk=.70); z0 = 1.02; w = lambda z: (-hx, hx)
    if d == 0 and not merdiven: dosek(s, w, z0, W, QY + .01, m=m, kume='doseme', sinif='ana')
    elif d == 0: dosek(s, lambda z: (-hx, x0 - .3), z0, bw + .5, QY + .01, m=m, kume='doseme', sinif='ana', sira=1.38); dosek(s, lambda z: (x1 + .3, hx), z0, bw + .5, QY + .01, m=m, kume='doseme', sinif='ana', sira=1.38); dosek(s, w, bw + .5, W, QY + .01, m=m, kume='doseme', sinif='ana')
    else: s.kati(s.dortgen([(-hx, QY + .01, W), (hx, QY + .01, W), (hx, QY + .01, z0 if d == 1 else 0.), (-hx, QY + .01, z0 if d == 1 else 0.)], m, uv=np.array([[0, W], [L, W], [L, 0], [0, 0]]) / 9.6), kume='doseme', sinif='ana')
    babalar(s, [(-9.4, .62), (-3.0, .62), (2.2, .62)] + ([(11.4 if merdiven else 8.2, .62)] if d < 2 else []), QY + .18, kume='kapak') if d < 2 else None
    if d < 2:
        for x in (-10.8, -6.4, -1.6, 2.9) if d == 0 else (-6.4, 2.9): s.kati(s.boru([(x, -5.5, -.62), (x + r.uniform(-.05, .05), QY + .55, -.30)], [.19, .17], KIRIS(int(abs(x)) % 6, renk=.62), bol(d, 7, 4, 3)), kume='kazik'); (s.kati(s.cevir(dik((x, QY + .55, -.30)), [(.17, 0), (0, .05)], 7, KIRIS(1, renk=.8)), kume='kazik') if d == 0 else None)
    if d == 0:
        for x in (-7.9, -4.4, 1.2): F = dik((x, 2.1, -.07)); halka_boru(s, .19, 0, .035, dict(DEMIR, renk=1.2, ton=.3), 9, 4, kume='duvar') if False else s.kati(s.boru([F[0] + F[1] @ a3(math.sin(g) * .19, -math.cos(g) * .19 - .1, .06) for g in np.linspace(0, TAU, 10)], .032, dict(DEMIR, renk=1.2, ton=.3), 4)); s.akinti(k, hx - x, 2.0, 1.5, .35, .9)
        halat_yumak(s, -5.6, QY + .18, 1.9, kume='yuk'); halat_yumak(s, 1.4, QY + .02, 2.4, R=.36, kume='yuk'); s.kati(s.boru([(-9.4, QY + .62, .62), (-8.6, QY + .25, .9), (-7.4, QY + .06, 1.3), (-6.2, QY + .06, 1.75)], .05, IPM, 4), kume='yuk')
        for x in (-11, -8.4, -5.2, -2.2, .6, 3.2, 11.4): s.akinti(k, hx - x, QY - .25, r.uniform(1.4, 3.), r.uniform(.4, 1.1), r.uniform(.4, .8), dal=.06, tur=2 if r.random() < .7 else 3)
    s.carp = carp_duz([dict(t='d', x=0, z=W / 2 - .1, hx=hx, hz=W / 2 + .2, a=0, y0=-9., y1=QY + .02, zem=1)]); s.durak = [[x, QY + .05, 2.6, 0] for x in (-9, -5, -1, 3)]; s.ates = [[-5, QY + .5, 2., 1.2]]; s.boy_ref = 3.; s.parca = dict(duvar=18, kapak=8, doseme=8, kazik=4, yuk=2); s.kutuk = lambda x, y_, z: y_ < -2.2 + .8 * math.sin(x * .8); s.bilgi = dict(can=600, ust=QY, dumansiz=1); return s
def rihtim_kose(d):
    """rıhtım köşesi, 9 x 9 m: iki yüzü denize bakar (-Z ve +X), köşesi yuvarlak; ucunda demir liman feneri ve top namlusundan baba"""
    s = YapiL('rihtim_kose', d); r = s.r; W = 9.; R = 3.; na = bol(d, 6, 3, 2); cx, cz = W / 2 - R, -W / 2 + R; K = [(W / 2, W / 2)] + [(cx + R * math.sin(a), cz - R * math.cos(a)) for a in np.linspace(math.pi / 2, 0, na + 1)] + [(-W / 2, -W / 2)]; y = Yol(K, kapali=False, ekle=bol(d, 3., None, None)); V = csatir(-9.2, QY) if d == 0 else np.array([-9.2, -5.7, -2.2, 1.3, QY]); f = lambda v: .05 * (QY - v); k = s.kabuk(y.yuz(V, f), y.yuz(V, -1.9), y.U, V, dis=TAS_R(.7, v0=-9.2), kesik='ic', ust=dict(DOSEME, renk=.8), uc=(False, False), blok=1.5, ust_gor=d > 0)
    yk = Yol(K, kapali=False, ekle=bol(d, 1.7, None, None)); Vk = [0, .34]; s.kabuk(yk.yuz(Vk, .22, QY - .15), yk.yuz(Vk, -1.02, QY - .15), yk.U, Vk, dis=KAPAK, ust=dict(KAPAK, renk=.92), kume='kapak', blok=1.6, alt_gor=d < 2)
    ic_ = lambda z: (-W / 2, W / 2 - 1.0 if z > cz else cx + math.sqrt(max((R - 1.0) ** 2 - (z - cz) ** 2, 0)) if z < cz else W / 2 - 1.0)
    if d == 0: dosek(s, ic_, -W / 2 + 1.0, W / 2, QY + .01, m=dict(DOSEME, renk=.82), kume='doseme', sinif='ana')
    else: C = [(p[0] * (1 if p[0] < 0 else (W / 2 - 1) / (W / 2)), p[1] * (1 if p[1] > 0 else (W / 2 - 1) / (W / 2))) for p in K] + [(-W / 2, W / 2)]; s.kati([s._y([(C[a][0], QY + .01, C[a][1]) for a in (len(C) - 1, i, i + 1, i + 1)][::1], mal('blok', renk=.70), np.array([(C[a][1] + 5, C[a][0] + 5) for a in (len(C) - 1, i, i + 1, i + 1)]) / 9.6, np.tile([0, 1, 0], (4, 1))) for i in range(len(C) - 2)], kume='doseme', sinif='ana')
    # köşe feneri: taş kaide, demir direk, ışıklı fener
    px, pz = 1.7, -1.7; kf = dict(kume='direk'); s.kati(s.cevir(dik((px, QY, pz)), [(.95, 0), (.95, .25), (.62, .35), (.55, .95), (.70, 1.05), (.70, 1.2)] if d == 0 else [(.9, 0), (.6, 1.2)], bol(d, 8, 6, 5), dict(KOSE, renk=.8), yum=False, kapak=True), sinif='ana', **kf); s.kati(s.boru([(px, QY + 1.15, pz), (px, QY + 4.4, pz)], [.11, .07], dict(DEMIR, renk=1.2, ton=.1), bol(d, 6, 4, 3)), sinif='ana', **kf); fener_as(s, (px, QY + 5.35, pz), .95 if d < 2 else 1.2, **kf)
    babalar(s, [(3.4, 2.6), (-2.6, -3.75)], QY + .19, h=.8, r=.26, kume='kapak') if d < 2 else None
    if d == 0: halat_yumak(s, -1.6, QY + .02, .4, kume='kapak'); [s.akinti(k, u, QY - .25, r.uniform(1.2, 2.6), r.uniform(.4, 1.), r.uniform(.4, .8), dal=.06, tur=2) for u in np.linspace(1, y.U[-1] - 1, 6)]
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=W / 2, hz=W / 2, a=0, y0=-9., y1=QY + .02, zem=1), dict(t='s', x=px, z=pz, r=.9, y0=QY, y1=QY + 1.2)]); s.durak = [[-2, QY + .05, 0, 0], [1, QY + .05, 2.4, 1.57]]; s.ates = [[1.7, QY + 4, -1.7, .8]]; s.boy_ref = 3.; s.parca = dict(duvar=10, kapak=6, doseme=4, direk=3); s.kutuk = lambda x, y_, z: y_ < -2. + .8 * math.sin(x * .8 + z); s.bilgi = dict(can=600, ust=QY, dumansiz=1); return s
def _b_rihtim(P, N, kat, renk, ton, d):
    h = P[:, 1]; tas = np.isin(kat, (KNO['kesme'], KNO['blok'], KNO['moloz'])); lek = gur(P[:, 0] * .7, h * .6, P[:, 2] * .7); ince = gur(P[:, 0] * 2.1, h * 1.7, P[:, 2] * 2.1, 2); renk = np.where(tas, renk * (1 + .14 * lek + .08 * ince), renk); ton = np.where(tas, ton + .16 * lek - .08, ton)
    b = 1 - ss(1.0, 1.9, h + .25 * ince); alt = 1 - ss(-.3, .6, h); renk = renk * (1 - .80 * b) * (1 - .35 * alt); ton = np.where(tas, ton - .16 * b, ton); tuz = ss(1.8, 2.3, h) * (1 - ss(2.6, 3.4, h)) * np.clip(.4 + ince, 0, 1); return np.where(tas, renk * (1 + .30 * tuz), renk), ton  # gelgit kuşağı
BOYA['rihtim'] = BOYA['rihtim_duz'] = BOYA['rihtim_kose'] = _b_rihtim
# ==================================================================== ayak çarklı liman vinci
def vinc(d):
    """ahşap ayak çarklı vinç: taş kaide üstünde döner gövde, iki yanında adam yürüten çarklar, denize (-Z) uzanan 10,5 m kol, ucunda makara ve asılı yük. Tepe 15,6 m"""
    s = YapiL('vinc', d); r = s.r; K = lambda p, q, w, h, no=0, **k: kirisle(s, p, q, w, h, no=no, **k); g = dict(kume='govde'); kc = dict(kume='kol')
    V = [-1.6, 0, .5, .95] if d == 0 else [-1.6, .95]; y = Yol(dortgen(3.1, 3.1), pah=.25 if d == 0 else 0, ekle=bol(d, 3.2, None, None)); s.kabuk(y.yuz(V, 0), y.yuz(V, -1.2), y.U, V, dis=mal('blok', renk=.75), ust=dict(DOSEME, renk=.8), kapali=True, kume='kaide', blok=1.4, pah=y.pah); disk(s, 2.7, .95, 4, mal('blok', renk=.72), kume='kaide', sinif='ana', f0=0.)
    bx, bz, y0, y1 = 1.75, 2.7, 1.25, 7.6  # gövde
    for q in (-1, 1): K((q * bx, y0 - .12, -bz - .5), (q * bx, y0 - .12, bz + .9), .42, .46, 1, sinif='ana', **g); K((-bx - .5, y0 + .28, q * bz * .72), (bx + .5, y0 + .28, q * bz * .72), .36, .36, 2, sinif='ana', **g)
    for qx in (-1, 1):
        for qz in (-1, 1): K((qx * bx, y0, qz * bz), (qx * (bx - .12), y1, qz * (bz - .25)), .34, .34, (qx + 2 * qz) % 6, ust=(0, 0, 1), sinif='ana', **g)
        if d < 2: K((qx * bx, y0 + .4, -bz + .1), (qx * (bx - .1), y1 - .4, bz - .5), .2, .22, 4, **g); K((qx * bx, y0 + .4, bz - .1), (qx * (bx - .1), y1 - .4, -bz + .5), .2, .22, 5, **g); K((qx * (bx - .06), 4.4, -bz + .1), (qx * (bx - .06), 4.4, bz - .1), .26, .28, 3, **g)
        K((qx * (bx - .1), y1, -bz - .1), (qx * (bx - .1), y1, bz + .1), .32, .34, 2, sinif='ana', **g)
    for qz in (-1, 1): K((-bx - .2, y1 + .28, qz * (bz - .3)), (bx + .2, y1 + .28, qz * (bz - .3)), .30, .30, 1, **g)
    # üst kat tahta kaplama (üç yan) ve çatı
    ya, yb = 5.3, y1 + .1; P = Yol([(bx + .02, -bz + .3), (bx + .02, bz)][::-1] + [(-bx - .02, -bz + .3), (-bx - .02, bz)], kapali=False) if False else Yol([(-bx, -bz + .4), (-bx, bz - .1), (bx, bz - .1), (bx, -bz + .4)], kapali=False, ekle=bol(d, 1.3, None, None)); Vt = [0, 1.2, yb - ya] if d == 0 else [0, yb - ya]; s.kabuk(P.yuz(Vt, .16, ya), P.yuz(Vt, .06, ya), P.U, Vt, dis=mal('tahta', serit=(0, 2.4), dik=True, renk=.78), ic=mal('tahta', serit=(0, 2.4), dik=True, renk=.6), kesik=TAHTA, ic_gor=True, alt_gor=d < 2, blok=1.3, **g)
    besik(s, bz + .2, bx + .25, yb + .22, 2.9, sacak=.65, yan_s=.55, kal=.16, mm='padavra', nu=4, nv=4, cok=.12, eksen=1); 
    if d < 2:
        for q in (-1, 1): kalkan(s, dik((0, yb + .2, q * (bz + .1)), 0 if q < 0 else math.pi), 2 * bx + .4, 2.7, .1, mal('tahta', dik=True, renk=.7), n=2, kume='cati')
    # ayak çarkları
    R = 2.25; yc = y0 + R + .55; nc = bol(d, 20, 12, 8)
    for q in (-1, 1):
        xc = q * (bx + .95); kk = dict(kume='cark%d' % (q > 0)); w = .62
        for i in range(nc):
            a, b = TAU * i / nc, TAU * (i + 1) / nc; pz = lambda f, R_, x: a3(x, yc + math.cos(f) * R_, math.sin(f) * R_)
            for x in (xc - w, xc + w): Q = [pz(a, R - .16, x), pz(b, R - .16, x), pz(b, R + .10, x), pz(a, R + .10, x)]; Q = Q if x < xc else Q[::-1]; s.kati(s.dortgen(Q, KIRIS(2, renk=.85)) + (s.dortgen(Q[::-1], KIRIS(2, renk=.6)) if d == 0 else []), sinif='ana', **kk)
            ic_ = [pz(a, R - .02, xc - w), pz(b, R - .02, xc - w), pz(b, R - .02, xc + w), pz(a, R - .02, xc + w)]; s.kati(s.dortgen(ic_, mal('tahta', serit=(.24 * (i % 9), .48), renk=.8)) + (s.dortgen(ic_[::-1], mal('tahta', serit=(.24 * (i % 7), .48), renk=.7)) if d < 2 else []), sinif='ana', **kk)
            if d == 0: K(pz(a, R - .10, xc - w), pz(a, R - .10, xc + w), .10, .07, i % 6, yuz='yYZz', ust=pz(a, 1, 0) - pz(a, 0, 0), **kk)
        for i in range(bol(d, 4, 2, 2)): f = math.pi * i / bol(d, 4, 2, 2) + .3; [K(pz(f, R - .1, x), pz(f, -R + .1, x), .14, .16, i, ust=(1, 0, 0), **kk) for x in ((xc - w, xc + w) if d == 0 else (xc,))]
        s.kati(s.boru([(q * (bx - .3), yc, 0), (xc + q * (w + .2), yc, 0)], .16, KIRIS(1), bol(d, 8, 5, 4)), **kk)
        if d < 2: K((xc + q * (w + .22), y0 - .6, -.2), (xc + q * (w + .16), yc + .3, 0), .24, .24, 3, ust=(0, 0, 1), **g)
    s.kati(s.boru([(-bx, yc, 0), (bx, yc, 0)], .30, dmal(2.4, .6), bol(d, 10, 6, 4)), **g)  # tambur, üstünde halat
    # kol: iki kiriş uçta birleşir, dikme ve gergiler
    tip = a3(0, 14.6, -10.6); kok = a3(0, 5.2, -bz + .4)
    for q in (-1, 1): K(kok + a3(q * 1.05, 0, 0), tip + a3(q * .16, 0, 0), .34, .46, 1 + (q > 0), sinif='ana', **kc)
    if d < 2:
        for t in (.22, .44, .66, .84) if d == 0 else (.4, .75): p = kok + (tip - kok) * t; w = 1.05 * (1 - t) + .16 * t; K(p + a3(-w, 0, 0), p + a3(w, 0, 0), .16, .2, 3, **kc)
        K((0, y1 + .3, -bz + .2), kok + (tip - kok) * .46 + a3(0, .1, 0), .26, .30, 5, **kc) if d == 0 else None
        for q in (-1, 1): halat(s, (q * .6, yb + 2.7, bz - .4), tip + a3(q * .1, .2, .3), -.12, .045, n=4, kume='kol', bag=('yuz', 'ip', 0))
    mk = dik(tip + a3(0, -.12, -.25), math.pi / 2); s.kati(s.cevir((mk[0], np.stack([mk[1][:, 0], mk[1][:, 2], -mk[1][:, 1]], 1)), [(0, -.09), (.40, -.09), (.34, 0), (.40, .09), (0, .09)] if d == 0 else [(0, -.09), (.4, -.09), (.4, .09), (0, .09)], bol(d, 12, 7, 5), dict(DEMIR, renk=1.2, ton=.15), yum=False), **kc)
    yt = a3(0, 0, tip[2] - .62); s.kati(s.boru([yt + a3(0, 14.5, 0), yt + a3(0, 8.6, 0)], .05, IPM, 4 if d == 0 else 3), kume='yuk', bag=('yuz', 'ip', 2)); (halat(s, (0, yc + .3, -.2), tip + a3(0, .22, .1), .0, .04, n=2, kume='kol', bag=('yuz', 'ip', 3)) if d == 0 else None); s.kati(s.dortgen([(-2.2, .4, 2.2), (2.2, .4, 2.2), (2.2, .4, -2.2), (-2.2, .4, -2.2)], mal('ic'), uv=np.zeros((4, 2))), kume='kaide', bag='sabit', sinif='ic')
    # yük: ağ içinde fıçılar
    ky = dict(kume='yuk'); Fy = dik(yt + a3(0, 6.45, 0), .4); fici(s, git(Fy, -.42, 0, .1), r=.42, h=1.1, **ky); fici(s, git(Fy, .44, .02, -.1), r=.42, h=1.1, **ky); (fici(s, git(Fy, 0, .0, .72), r=.40, h=1.05, **ky) if d < 2 else None)
    if d < 2: [s.kati(s.boru([Fy[0] + Fy[1] @ a3(a * 1.02, -.06, b * 1.02), Fy[0] + Fy[1] @ a3(a * 1.06, .75, b * 1.06), yt + a3(0, 8.6, 0)], .028, IPM, 3), **ky) for a, b in ((.8, .8), (-.8, .8), (.8, -.8), (-.8, -.8))]; s.kati(s.kutu(Fy, (0, -.07, .15), (1.0, .06, 1.0), TAHTA, yuz='xXyYzZ'), **ky)
    if d < 2:  # denge sandığı ve merdiven
        s.kati(s.kutu(dik((0, 3.1, bz + 1.0)), (0, 0, 0), (1.35, 1.0, .75), mal('tahta', serit=(0, 1.92), renk=.7), yuz='xXyYzZ', uzun=0), sinif='ana', **g); [K((q * 1.1, 4.0, bz + .9), (q * 1.1, 5.6, bz - .1), .14, .16, 2, **g) for q in (-1, 1)]
        if d == 0: [K((bx * .2 + q * .28, .95, -bz - .55), (bx * .2 + q * .28, 5.3, -bz - .05), .07, .09, 1, **g) for q in (-1, 1)]; [K((bx * .2 - .28, 1.3 + i * .38, -bz - .51 + i * .043), (bx * .2 + .28, 1.3 + i * .38, -bz - .51 + i * .043), .05, .05, 2, **g) for i in range(10)]; fener_as(s, (-bx - .2, 5.0, -bz - .5), .5, kol=(-bx, 5.0, -bz), **g)
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=3.1, hz=3.1, a=0, y0=-1.5, y1=.95, zem=1), dict(t='d', x=0, z=.4, hx=bx + 1.7, hz=bz + .8, a=0, y0=.9, y1=y1 + .3), dict(t='d', x=0, z=0, hx=bx + .6, hz=bz + .7, a=0, y0=y1, y1=y1 + 2.4)]); s.durak = [[2.4, .98, -2.4, .3], [-2.4, .98, -2.4, -.3]]
    s.ates = [[0, 8.6, 0, 2.2], [0, 5, -1.5, 1.8], [0, 10, -6, 1.4], [0, 2.5, 1.5, 1.6]]; s.boy_ref = 9.; s.parca = dict(kaide=6, govde=16, cark0=6, cark1=6, kol=8, cati=8, yuk=3); s.kutuk = None; s.bilgi = dict(can=120, madde='ahsap', devril=[0, -1]); return s
# ==================================================================== liman ambarı
def ambar(d):
    """liman ambarı, 26 x 12 m: taş zemin katta üç kemerli kapı (-Z, rıhtıma bakar), üstünde taşma yapan tahta kat, yük kapıları ve makaralı kollar, çökük padavra çatı 15,4 m. gizle: 'mazgal' yük kulübeleri, 'hurdic' yan sundurma"""
    s = YapiL('ambar', d); r = s.r; hx, hz, hA, hB, rh = 13., 6., 4.2, 8.0, 7.2; uo = 2.6; y = Yol(dortgen(hx, hz), pah=.10 if d == 0 else 0, ekle=bol(d, 3.7, None, None)); en = [2 * hz, 2 * hx] * 2; kn = [0, en[0], en[0] + en[1], 2 * en[0] + en[1]]; kapU = [kn[1] + hx + x for x in (-8.2, 0, 8.2)]; pen = [(kn[1] + hx + x, 1.8, .7, .9, e) for x, e in ((-4.1, .8), (4.1, .9))] + [(kn[3] + hx + x, 1.8, .7, .9, e) for x, e in ((-8, .5), (0, .8), (8, .6))] + [(kn[0] + 6., 1.8, .7, .9, .7), (kn[2] + 6., 1.8, .7, .9, .9)]
    nis = [(u - 1.45, u + 1.45, 0., 3.3, .55, mal('tahta', dik=True, renk=.55), 0) for u in kapU] + [cam(*p, w=.25) for p in pen] if d == 0 else []; V = np.unique(np.concatenate([satir(hA, bol(d, .9, 9, 99), [x for q in nis for x in q[2:4]], -2.4 if d < 2 else -1.5), [0.]])); k = s.kabuk(y.yuz(V, lambda v: .08 if v < .1 else 0), y.yuz(V, lambda v: -.8), y.U, V, dis=mal('moloz', uo=uo, renk=.86), ust=mal('moloz'), nis=nis, kapali=True, pah=y.pah, blok=1.2, yuzluk=4)
    for p in pen: pencere(s, k, *p[:4], cita=False) if d == 0 else camkare(s, k, p)
    if d == 0:
        kosetasi(s, k, kose_u(y), 0., hA, h=.6)
        for i, u in enumerate(kapU):
            kemerli_goz(s, k, u, 0., 2.9, 3.3, isik=0, cik=.12, kal=.42); F = k.cer(u, .02); [s.kati(s.kutu(F, (0, h, -.50), (1.4, .10, .03), dict(KUSAK, renk=1.1, ton=.25), yuz='yYZ')) for h in (.55, 1.9)]
            if i == 1: kor(s, F, .55, 2.5, -.44, .034, .004, goz=2)  # ortadaki kapı aralık: içeride ışık
            fener_as(s, F[0] + F[1] @ a3(1.95, 3.35, .55), .5, kol=F[0] + F[1] @ a3(1.95, 3.1, 0))
    elif d == 1: [s.kati(s.dortgen([k.yer(u + a, b, -.05) for a, b in ((-1.4, 0), (1.4, 0), (1.4, 3.2), (-1.4, 3.2))], mal('tahta', renk=.45), uv=np.array([[0, 0], [2.8, 0], [2.8, 2.3], [0, 2.3]]) / 4.8)) for u in kapU]
    # tahta kat
    X, Z = hx + .15, hz + .45; yB = Yol(dortgen(X, Z), ekle=bol(d, 2.4, None, None)); eB = [2 * Z, 2 * X] * 2; kB = [0, eB[0], eB[0] + eB[1], 2 * eB[0] + eB[1]]; VB = [0, 1.3, 2.6, hB - hA] if d == 0 else [0, hB - hA]; yuk = [kB[1] + X + x for x in (-8.2, 0, 8.2)]; pB = [(kB[1] + X + x, 1.3, .8, 1.3, e) for x, e in ((-11.2, .6), (-4.1, .9), (4.1, .7), (11.2, .8))] + [(kB[3] + X + x, 1.3, .8, 1.3, e) for x, e in ((-9, .8), (-3, .6), (3, .9), (9, .5))] + [(kB[a] + Z + x, 1.3, .8, 1.3, e) for a in (0, 2) for x, e in ((-2.5, .8), (2.5, .7))]
    nb = [cam(*p, w=.07) for p in pB] if d == 0 else []; kb = s.kabuk(yB.yuz(VB, 0, hA + .1), yB.yuz(VB, -.12, hA + .1), yB.U, VB, dis=mal('tahta', serit=(0, 2.4), dik=True, renk=.72), ic=mal('tahta', serit=(0, 2.4), dik=True, renk=.6), kesik=TAHTA, nis=nb, kapali=True, blok=1.6, alt_gor=d < 2, kume='ust'); ku = dict(kume='ust')
    if d:
        for p in pB: camkare(s, kb, p, kume='ust')
    if d < 2:
        for x in np.linspace(-hx + .4, hx - .4, bol(d, 14, 5, 0)): kirisle(s, (x, hA + .04, -hz + .4), (x, hA + .04, -Z - .12), .24, .26, no=int(x * 2) % 6, yuz='xyYzZ', **ku)
        nd = bol(d, 9, 5, 0)
        for x in np.linspace(-X, X, nd):
            for q in (-1, 1): kirisle(s, (x, hA + .1, q * (Z + .03)), (x, hB, q * (Z + .03)), .22, .16, no=int(x) % 6, ust=(0, 0, 1), **ku)
        for q in (-1, 1): [kirisle(s, (-X, h, q * (Z + .04)), (X, h, q * (Z + .04)), .16, .2, no=1 + (q > 0), **ku) for h in (hA + .2, hB - .06)]
    # yük kapıları: ortada açık ve ışıklı, kanatları yana açılmış; makaralı kol
    for i, x in enumerate((-8.2, 0, 8.2)):
        F = dik((x, hA + .35, -Z - .02)); kw = dict(kume='ust')
        s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .02) for a, b in ((-.95, 0), (.95, 0), (.95, 2.5), (-.95, 2.5))], KARA), **kw)
        if i != 1 or d: kor(s, F, .9, 2.4, .035, .026, .003, goz=i + 1, **kw)
        if d == 0:
            for q in (-1, 1): G = don(git(F, q * 1.0, 1.25, .04), 1, q * -.5); s.kati(s.kutu(G, (q * .47, 0, 0), (.46, 1.24, .04), mal('tahta', serit=(.24 * int(r.integers(0, 6)), .96), renk=.8), yuz='xXyYzZ', uzun=1), **kw)
            kirisle(s, F[0] + F[1] @ a3(-1.1, -.08, .08), F[0] + F[1] @ a3(1.1, -.08, .08), .2, .18, no=2, **kw); s.kati(s.boru([F[0] + F[1] @ a3(-.9, .95, .12), F[0] + F[1] @ a3(.9, .95, .12)], .03, DEMIR, 4), **kw)
    # çatı ve öne çıkan yük kulübeleri
    besik(s, X, Z, hB + .2, rh, sacak=.8, yan_s=.7, kal=.2, mm='padavra', nu=9, nv=6, cok=.42, kir=.03); mertek(s, X, Z, hB + .1, rh, .8, .7, 'padavra')
    for q in (-1, 1):
        F = dik((q * X, hB, 0), q * math.pi / 2); kalkan(s, F, 2 * Z, rh, .15, mal('tahta', dik=True, renk=.7), n=3, kume='cati')
        if d == 0: W_ = lambda a, v: F[0] + F[1] @ a3(a, v, .03); kirisle(s, W_(-Z * .62, rh * .38), W_(Z * .62, rh * .38), .18, .22, no=1, kume='cati'); kirisle(s, W_(0, .1), W_(0, rh - .3), .2, .22, no=2, ust=(0, 0, 1), kume='cati')
        s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .06) for a, b in ((-.45, 2.9), (.45, 2.9), (.45, 4.1), (-.45, 4.1))], CAM, uv=[(0, 3.55 / 4.8), (.19, 3.55 / 4.8), (.19, 4.7 / 4.8), (0, 4.7 / 4.8)], e=.8 if q > 0 else .03), kume='cati')
    for i, x in enumerate((-8.2, 8.2)):
        gz = dict(kume='cati', grup='mazgal'); zf = -Z - .55; F = dik((x, hB + .35, zf)); w = 1.35; h = 2.1
        s.kati(s.kutu(F, (0, h / 2, -2.2), (w, h / 2, 2.2), mal('tahta', dik=True, renk=.75), yuz='xXyZ' if d < 2 else 'xXZ', uzun=0), sinif='ana', **gz); s.kati(s.prizma(F, [(-w - .3, h - .12), (w + .3, h - .12), (0, h + 1.35)], -5.0, .35, mal('padavra'), kapak=(False, False)), sinif='ana', **gz); s.kati(s.prizma(F, [(-w, h - .02), (w, h - .02), (0, h + 1.2)], -.2, .02, mal('tahta', dik=True, renk=.75), kapak=(True, False), yan=False), sinif='ana', **gz)
        s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .02) for a, b in ((-.8, .15), (.8, .15), (.8, 1.95), (-.8, 1.95))], KARA), **gz); kor(s, F, .76, 1.75, .03, .020, .003, goz=i, **gz)
        if d < 2: kirisle(s, F[0] + F[1] @ a3(0, h + .35, -.6), F[0] + F[1] @ a3(0, h + .35, 1.55), .2, .24, no=2, **gz); s.kati(s.boru([F[0] + F[1] @ a3(0, h + .2, 1.35), F[0] + F[1] @ a3(0, -3.6 if i else -5.4, 1.35)], .035, IPM, 4 if d == 0 else 3), **gz)
        if d == 0: Fc = F[0] + F[1] @ a3(0, -4.55 if i else -6.3, 1.35); [s.kati(s.kutu(dik(Fc), (0, .35 + .0 * q, 0), (.42, .33, .36), CUVAL, pah=.12), **gz) for q in (0,)]
    # yan sundurma: odun ve fıçı altlığı
    if d < 2:
        kh = dict(kume='sundurma', grup='hurdic'); egik(s, (X + 3.4, 2.7, Z - .6), (0, 0, -1), (-1, .42, 0), 2 * Z - 1.2, 3.55, .14, 'padavra', nu=bol(d, 4, 1, 1), nv=bol(d, 2, 1, 1), cok=.08, kume='sundurma', grup='hurdic'); [kirisle(s, (X + 3.1, 0, z), (X + 3.1, 2.75, z), .2, .2, no=2, ust=(0, 0, 1), **kh) for z in ((-4.8, -1.6, 1.6, 4.8) if d == 0 else (-4.8, 4.8))]
        if d == 0: [fici(s, dik((X + 1.3 + .85 * (i % 2), 0, -4.2 + .85 * i)), **kh) for i in range(5)]; [sandik_kutu(s, dik((X + 1.6, 0, 2.2 + 1.2 * i), .1 * i), 1.0, .9, 1.0, **kh) for i in range(2)]
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=X, hz=Z, a=0, y0=-2., y1=hB), dict(t='c', x=0, z=0, hx=X + .6, hz=Z + .7, a=0, y0=hB - .4, y1=hB + rh)]); s.ates = [[-7, hB + 3, 0, 3.4], [0, hB + 4.2, 0, 3.8], [7, hB + 3, 0, 3.4], [0, 5.5, -6.5, 2.2]]; s.boy_ref = 14.; s.parca = dict(duvar=24, ust=22, cati=24, sundurma=6); s.kutuk = lambda x, y_, z: y_ < 1.7 + .9 * math.sin(x * .9 + uo) + .6 * math.sin(z * 1.3 + x * .4); s.bilgi = dict(can=160, madde='ahsap', devril=[0, 1]); return s
# ==================================================================== liman kilisesi
def liman_kilise(d):
    """liman kilisesi: önünde (-Z) 6,6 m kare çan kulesi (kemerli çan odası 15,6-19,8 m, içinde tunç çan), sivri arduvaz külah 34 m, tepesinde gemi; arkasında 21 m nef. Çan ayrı parçadır: yıkılınca düşer"""
    s = YapiL('liman_kilise', d); r = s.r; hx, z0, z1, h = 5.1, -5.6, 15.4, 7.2; uo = 4.4; cz_ = (z0 + z1) / 2; hz = (z1 - z0) / 2; y = Yol(dortgen(hx, hz, 0, cz_), pah=.10 if d == 0 else 0, ekle=bol(d, 3.6, None, None)); en = [2 * hz, 2 * hx] * 2; kn = [0, en[0], en[0] + en[1], 2 * en[0] + en[1]]
    pen = [(kn[a] + en[0] * t, 2.4, 1.15, 3.6, r.uniform(.6, 1.)) for a in (0, 2) for t in (.16, .39, .62, .85)] + [(kn[3] + en[1] / 2, 2.4, 2.0, 4.2, 1.)]; nis = [cam(*p, w=.38) for p in pen] if d < 2 else []; V = np.unique(np.concatenate([satir(h, bol(d, 1.2, 9, 99), [x for q in nis for x in q[2:4]], -2.4 if d < 2 else -1.5), [0.]])); k = s.kabuk(y.yuz(V, lambda v: .12 if v < .1 else 0), y.yuz(V, lambda v: -.95), y.U, V, dis=mal('moloz', uo=uo, renk=.92), ic=mal('siva'), nis=nis, kapali=True, pah=y.pah, yuzluk=3, blok=1.2)
    for p in pen: sivri_pencere(s, k, *p)
    if d == 0: kosetasi(s, k, kose_u(y), 0., h, h=.6)
    if d < 2:
        for a in (0, 2):
            for t in (.02, .275, .505, .735, .98): F = k.cer(kn[a] + en[0] * t, .05); G = (F[0] + F[1] @ a3(.35, 0, 0), np.stack([F[1][:, 2], F[1][:, 1], -F[1][:, 0]], 1)); s.kati(s.prizma(G, [(0, -2.4), (1.25, -2.4), (1.15, 2.9), (.72, 3.7), (.68, 5.6), (0, 6.7)], 0, .7, mal('blok', uo=t * 7, renk=.82)), sinif='ana')
        silme(s, k, 1.8, cik=.12)
    rh = 8.8; besik(s, hz - .1, hx, h + .24, rh, sacak=.55, yan_s=.10, nu=7, nv=5, cok=.12, eksen=1, cz=cz_); kalkan(s, dik((0, h, z1), math.pi), 2 * hx + .1, rh + .5, .8, mal('moloz', uo=3, renk=.92), n=3); kalkan(s, dik((0, h, z0), 0), 2 * hx + .1, rh + .4, .6, mal('moloz', uo=5, renk=.92), n=3)
    if d < 2: s.kati(s.boru([(0, h + rh + .3, z1 - .1), (0, h + rh + 2.0, z1 - .1)], .06, DEMIR, 4), kume='cati'); s.kati(s.kutu(dik((0, h + rh + 1.4, z1 - .1)), (0, 0, 0), (.45, .06, .05), DEMIR), kume='cati')
    # yan şapel (sacristy) ve baca
    if d < 2: kapali_kutu(s, 2.3, 2.6, .6, satir(3.0, bol(d, 1.0, 9, 9), (), -1.8), dis=mal('moloz', uo=8, renk=.9), cx=hx + 2.2, cz=11., pah=.06, blok=1.2); egik(s, (hx + 4.9, 2.8, 13.9), (0, 0, -1), (-1, .62, 0), 5.8, 5.6, .16, 'arduvaz', nu=2, nv=3, cok=.03); baca(s, hx + 3.6, 12.4, 3.2, 6.6, .42)
    # çan kulesi
    tw, cz, H = 3.3, -8.4, 21.; yt = Yol(dortgen(tw, tw, 0, cz), pah=.12 if d == 0 else 0, ekle=bol(d, 3.4, None, None)); Lt = yt.U[-1]; yz = [Lt * (i + .5) / 4 for i in range(4)]; ga = (15.6, 19.8); ac = [(u + q * 1.02 - .72, u + q * 1.02 + .72, *ga) for u in yz for q in (-1, 1)] if d < 2 else []; pt = [(yz[a], v, .55, 1.8, e) for a, v, e in ((0, 9., .8), (2, 9., .7), (3, 10.8, .9))] + [(yz[1] + q * .0, 11.4, .55, 1.8, .9) for q in (0,)]
    nt = ([cam(*p, w=.4) for p in pt] + [(yz[1] - 1.1, yz[1] + 1.1, 0., 3.6, .7, mal('tahta', dik=True, renk=.55), 0)]) if d == 0 else []; Vt = np.unique(np.concatenate([satir(H, bol(d, 1.2, 6, 99), [x for p in nt for x in p[2:4]] + (list(ga) if d < 2 else []), -2.4 if d < 2 else -1.5), [0.]])); Vt = np.array([v for i, v in enumerate(Vt) if i == 0 or v - Vt[i - 1] > .25]); kt = s.kabuk(yt.yuz(Vt, lambda v: .35 * max(0, 1 - max(v, 0) / 3.6)), yt.yuz(Vt, lambda v: -.95), yt.U, Vt, dis=mal('moloz', uo=2.2, renk=.95), ic=mal('moloz', renk=.75), delik=ac, nis=nt, kapali=True, pah=yt.pah, kume='can', yuzluk=3, ic_gor=d < 2, blok=1.1); kc = dict(kume='can')
    if d < 2:
        for p in pt: (pencere(s, kt, *p[:4], cita=False) if d == 0 else camkare(s, kt, p, derin=.25, **kc))
        for v in (6.6, 13.8, 20.5): silme(s, kt, v, cik=.18, m=dict(SILME, renk=.9))
    else: [s.kati(s.dortgen([kt.yer(u + a, b, -.1) for a, b in ((-1.7, ga[0]), (1.7, ga[0]), (1.7, ga[1]), (-1.7, ga[1]))], KARA), **kc) for u in yz]
    if d == 0: kosetasi(s, kt, kose_u(yt), 0., H - .6, h=.6)
    if d < 2:
        for u in yz:  # çan odasının sivri kemerleri: kapı aralığı boş, arkası görünür
            for q in (-1, 1):
                F = kt.cer(u + q * 1.02, ga[0]); ic_, _ = sivri(.72, 2.9, 4.2, bol(d, 4, 2, 1)); P = [(.72, -.02)] + ic_ + [(-.72, -.02)]; (kemer_halka(s, F, P, .24, .10, m=KOSE, kume='can') if d == 0 else None); Y = []; mm = dict(KOSE, renk=.8)
                for w in (-1, 1):
                    A = [p for p in ic_ if p[0] * w >= -1e-6]; A = A if w > 0 else A[::-1]
                    for a, b in zip(A[:-1], A[1:]):
                        for zz in (0., -.9): Q = [F[0] + F[1] @ a3(*p, zz - .02) for p in ((a[0], a[1]), (w * .72, a[1]), (w * .72, b[1] + .02), (b[0], b[1]))]; Q = Q if (w > 0) == (zz == 0.) else Q[::-1]; Y.append(s._y(Q, mm, s._uv(M(mm), np.array([p[0] for p in ((a[0], 0), (.72, 0), (.72, 0), (b[0], 0))]) + 1, np.array([a[1], a[1], b[1], b[1]]) - 2.9, 1.4, 0)))
                s.kati(Y, **kc)
    # çan: tunç, ahşap askıda; tokmağı içinde
    kz = dict(kume='zil', bag='zil'); yb = 17.0; bm = dmal(3., .6, renk=2.0, ton=-.35); s.kati(s.cevir(dik((0, yb, cz)), [(1.02, 0), (.94, .12), (.74, .5), (.62, 1.05), (.50, 1.36), (.24, 1.5), (0, 1.54)] if d == 0 else [(1.02, 0), (.66, .8), (0, 1.5)], bol(d, 16, 9, 6), bm), sinif='ana', **kz)
    if d < 2: s.kati(s.cevir(dik((0, yb, cz)), [(.90, .02), (.55, .9), (0, 1.4)], bol(d, 12, 6, 4), dict(KARA)), **kz); s.kati(s.boru([(0, yb + 1.3, cz), (0, yb - .12, cz)], .05, DEMIR, 4), **kz); s.kati(s.cevir(dik((0, yb - .22, cz)), [(0, -.12), (.14, 0), (0, .14)], 6, DEMIR), **kz); kirisle(s, (-tw + .5, yb + 1.78, cz), (tw - .5, yb + 1.78, cz), .30, .34, no=1, **kc); s.kati(s.kutu(dik((0, yb + 1.56, cz)), (0, 0, 0), (.16, .12, .16), DEMIR), **kz)
    piramit(s, tw + .05, tw + .05, H, 3.2, sacak=.45, nv=2, cx=0, cz=cz) if False else None
    n8 = 8 if d < 2 else 6; kulah(s, tw - .1, H + .2, 13.2, n8, sacak=1.0, merkez=(0, cz)); tp = H + 13.3; s.kati(s.boru([(0, tp - .2, cz), (0, tp + 2.2, cz)], .06, DEMIR, bol(d, 5, 3, 3)), kume='cati')
    if d < 2: Fv = dik((0, tp + 1.5, cz), .9); [s.kati(s.prizma(Fv, C, -.025, .025, dict(DEMIR, renk=1.4, ton=.3), yan=False), kume='cati') for C in ([(-.7, 0), (.62, 0), (.9, .26), (-.9, .26)], [(-.5, .32), (.05, .32), (.14, 1.0), (-.36, .9)], [(.12, .32), (.62, .32), (.5, .8), (.2, .88)])]; s.kati(s.cevir(dik((0, tp + .5, cz)), [(0, -.16), (.18, 0), (0, .16)], bol(d, 7, 4, 3), DEMIR), kume='cati')
    if d == 0:  # dört köşede küçük külahlar, kapı kemeri, gül pencere, basamaklar, fenerler
        for qx in (-1, 1):
            for qz in (-1, 1): s.kati(s.cevir(dik((qx * (tw - .28), H, cz + qz * (tw - .28))), [(.42, 0), (.42, .7), (.0, 2.7)], 6, mal('arduvaz'), yum=False), kume='cati', grup='cati')
        F = kt.cer(yz[1], .05); kemer_halka(s, F, [(1.1, 0), (1.1, 2.3), (.75, 3.2), (0, 3.75), (-.75, 3.2), (-1.1, 2.3), (-1.1, 0)], .5, .22, kume='can'); [s.kati(s.kutu(F, (0, hh, -.55), (1.05, .09, .04), dict(KUSAK, renk=1.1, ton=.2), yuz='yYZ'), **kc) for hh in (.6, 1.6, 2.6)]
        G = kt.cer(yz[1], 7.6); s.kati([s.camli([G[0] + G[1] @ a3(math.sin(-a) * R_, 1.1 + math.cos(a) * R_, .03) for a, R_ in ((b0, .0), (b0, .92), (b1, .92), (b1, .0))], .55, i) for i in range(10) for b0, b1 in ((TAU * i / 10, TAU * (i + 1) / 10),)], **kc); kemer_halka(s, G, [(math.cos(a) * .95, 1.1 + math.sin(a) * .95) for a in np.linspace(-.5 * math.pi, 1.5 * math.pi, 15)], .28, .14, kume='can'); [s.kati(s.kutu((G[0] + G[1] @ a3(0, 1.1, .06), don(G, 2, a)[1]), (0, .46, 0), (.045, .46, .05), dict(KOSE, renk=.7), yuz='xXZ', uzun=1), **kc) for a in np.arange(5) * TAU / 5]
        for i in range(3): s.kati(s.kutu(dik((0, .10 + .16 * i - .02, cz - tw - 1.35 + .42 * i)), (0, 0, 0), (2.1 - .25 * i, .10, .8), DOSEME, pah=.03, yuz='xXyYZ', uzun=0), **kc)
        [fener_as(s, F[0] + F[1] @ a3(q * 1.9, 3.2, .55), .5, kol=F[0] + F[1] @ a3(q * 1.9, 3.0, 0), **kc) for q in (-1, 1)]; [s.akinti(kt, u, 15.4, r.uniform(2, 6), r.uniform(.4, 1.), r.uniform(.4, .75), dal=.06, tur=2) for u in np.linspace(.8, Lt - .8, 11)]
    s.carp = carp_duz([dict(t='d', x=0, z=cz_, hx=hx + .5, hz=hz, a=0, y0=-3., y1=h), dict(t='c', x=0, z=cz_, hx=hz + .1, hz=hx + .5, a=math.pi / 2, y0=h - .3, y1=h + rh, g=1), dict(t='d', x=0, z=cz, hx=tw + .2, hz=tw + .2, a=0, y0=-3., y1=H), dict(t='k', x=0, z=cz, r=tw + .9, y0=H, y1=H + 13.3, g=1), dict(t='d', x=hx + 2.2, z=11., hx=2.4, hz=2.8, a=0, y0=-2., y1=4.4)])
    s.durak = [[0, 15.7, cz - 2.2, 0]] if False else []; s.ates = [[0, h + 4.5, 2, 3.], [0, h + 4.5, 9, 3.], [0, 17, cz, 1.8], [0, H + 3, cz, 2.]]; s.boy_ref = 21.; a_ = r.uniform(0, 6); s.kutuk = lambda x, y_, z: y_ < 2.6 + 1.2 * math.sin(z * .8 + a_) + .9 * math.sin(x * 1.1) + (2.6 if z < z0 else 0); s.parca = dict(duvar=26, cati=16, can=26); s.bilgi = dict(can=320, devril=[0, 1], zil=[0, yb + .7, cz]); return s
def _b_kilise(P, N, kat, renk, ton, d):
    tas = np.isin(kat, (KNO['moloz'], KNO['blok'], KNO['kesme'])); lek = gur(P[:, 0] * .6, P[:, 1] * .4, P[:, 2] * .6); return np.where(tas, renk * (1 + .13 * lek), renk), np.where(tas, ton + .15 * lek + .12, ton)
BOYA['liman_kilise'] = BOYA['ambar'] = BOYA['burc_kule'] = _b_kilise
# ==================================================================== küçük liman işleri
def sandik(d):
    """rıhtım yığını, 5 x 3 m: sandık istifi, brandalı yük, fıçılar, balık küfeleri, halat. Boyu X"""
    s = YapiL('sandik', d); r = s.r; kw = dict(kume='yuk'); S_ = lambda x, y_, z, a, w=1.05, h=.95, b=.95: sandik_kutu(s, dik((x, y_, z), a), w, h, b, **kw)
    S_(-1.7, 0, .1, .05, 1.2, 1.0, 1.1); S_(-.45, 0, .0, -.10, 1.1, 1.0, 1.0); S_(-1.2, 1.0, .05, .22, 1.1, .85, .95)
    if d < 2: S_(-1.85, 1.0, .25, -.3, .6, .55, .6); S_(-1.0, 0, -1.15, .35, .9, .6, .7)
    # brandalı yük
    o = a3(1.35, 0, .15); hx, hz, hh = 1.0, .85, 1.35; nx, nz = bol(d, 6, 3, 2), bol(d, 5, 3, 2); m = mal('demir', serit=(1.2, 1.2), renk=.62, ton=.12); G = np.zeros((nx + 1, nz + 1, 3))
    for i in range(nx + 1):
        for j in range(nz + 1): u, v = i / nx * 2 - 1, j / nz * 2 - 1; e = max(abs(u), abs(v)); hy = hh * (1 - max(0, (e - .62) / .38) ** 1.6 * .92) * (1 - .10 * math.sin(u * 5 + 1) * math.cos(v * 4)); G[i, j] = o + a3(u * hx * (1 + .22 * max(0, e - .6)), hy, v * hz * (1 + .22 * max(0, e - .6)))
    for i in range(nx):
        for j in range(nz): Q = [G[i, j + 1], G[i + 1, j + 1], G[i + 1, j], G[i, j]]; s.kati([s._y(Q, m, np.array([[i, j + 1], [i + 1, j + 1], [i + 1, j], [i, j]]) * [2 * hx / nx, 1.1 / nz] / 4.8 + [0, 1.25 / 4.8])], sinif='ana', **kw)
    if d == 0: [halat(s, o + a3(-hx * 1.1, .05, q * .35), o + a3(hx * 1.1, .05, q * .35), -hh * 1.02 * .25 * 4 * .25 * 1.02 - .33, .022, n=8, **kw) for q in (-1, 1)]
    fici(s, dik((2.9, 0, -.35)), **kw); fici(s, dik((3.05, 0, .5)), r=.34, h=.9, **kw)
    if d < 2: F = don(dik((.35, .36, -1.35), .5), 0, math.pi / 2); fici(s, F, **kw)
    if d == 0:
        halat_yumak(s, 2.2, 0, -1.15, R=.38, **kw)
        for x, z in ((1.0, -1.3), (1.55, -1.55)): s.kati(s.cevir(dik((x, 0, z)), [(.24, 0), (.33, .34), (.29, .34), (.20, .06), (0, .06)], 9, mal('saz', renk=.95)), **kw)  # küfe
    s.carp = carp_duz([dict(t='d', x=.4, z=0, hx=2.9, hz=1.2, a=0, y0=0, y1=1.3)]); s.ates = [[-1, .9, 0, 1.5], [1.4, .9, 0, 1.2]]; s.boy_ref = 1.8; s.parca = dict(yuk=16); s.kutuk = None; s.bilgi = dict(can=25, madde='ahsap', dumansiz=1); return s
def ag(d):
    """kuruyan balık ağları: iki çatal ayak üstünde sırık, üstünde asılı ağ; boyu X, 7 m"""
    s = YapiL('ag', d); r = s.r; kw = dict(kume='ag'); xs = (-3.2, 0, 3.2) if d < 2 else (-3.2, 3.2)
    for x in xs: [kirisle(s, (x, 0, q * .75), (x, 2.75, -q * .12), .11, .11, no=int(x + 4) % 6, ust=(1, 0, 0), **kw) for q in (-1, 1)]
    s.kati(s.boru([(-3.7, 2.5, 0), (0, 2.42, 0), (3.7, 2.5, 0)], .06, KIRIS(1), bol(d, 6, 4, 3)), sinif='ana', **kw); mi = mal('saz', renk=.42, ton=-.1)
    for no, (x0, x1, q, dip) in enumerate(((-3.0, -.3, -1, .35), (.2, 3.0, 1, .5), (-1.9, .9, 1, .9))[:3 if d == 0 else 2]):
        nx, ny = bol(d, 13, 5, 2), bol(d, 9, 4, 2); sark = lambda u: .16 * math.sin(u * math.pi * 2.3 + no); P = lambda u, v: a3(x0 + (x1 - x0) * u + .10 * math.sin(v * 5 + u * 3), 2.46 - v * (2.46 - dip) * (1 + .10 * math.sin(u * 6 + no)), q * (.07 + .42 * v ** 1.4 + sark(u) * v))
        w = bol(d, .013, .035, .12)
        if d < 2:
            for i in range(nx + 1): T_ = [P(i / nx, j / 4) for j in range(5)]; s.kati(s.boru(T_, w, mi, 3), **kw)
            for j in range(1, ny + 1): T_ = [P(i / 6, j / ny) for i in range(7)]; s.kati(s.boru(T_, w if j < ny else w * 2.4, mi if j < ny else IPM, 3), **kw)
            if d == 0:
                for i in range(7): p = P((i + .5) / 7, 1.); s.kati(s.cevir(dik(p - a3(0, .08, 0)), [(0, 0), (.09, .05), (.09, .12), (0, .17)], 6, mal('tahta', serit=(0, .24), renk=1.5 if i % 2 else 1.1)), **kw)  # mantar şamandıra
        else: s.kati(s.dortgen([P(0, 1), P(1, 1), P(1, 0), P(0, 0)], dict(mi, renk=.35)) + s.dortgen([P(0, 0), P(1, 0), P(1, 1), P(0, 1)], dict(mi, renk=.35)), sinif='ana', **kw)
    if d == 0: s.kati(s.cevir(dik((-3.6, 0, .9)), [(.24, 0), (.33, .34), (.29, .34), (.20, .06), (0, .06)], 9, mal('saz', renk=.95)), **kw)
    s.carp = []; s.ates = [[-1.5, 1.6, 0, 1.2], [1.6, 1.6, 0, 1.2]]; s.boy_ref = 2.6; s.parca = dict(ag=8); s.kutuk = None; s.bilgi = dict(can=12, madde='ahsap', dumansiz=1); return s
def odun(d):
    """istiflenmiş odun, padavra örtülü sundurma altında; boyu X, 3,6 m"""
    s = YapiL('odun', d); r = s.r; kw = dict(kume='odun'); L = 1.7; ny = bol(d, 6, 1, 1); dy = .225
    if d == 0:
        for j in range(ny):
            for i in range(13):
                x = -L + .14 + i * .27 + (.13 if j % 2 else 0); rr = r.uniform(.105, .135)
                if x > L: continue
                yy = .13 + j * dy; z = r.uniform(-.06, .04); C = [(x + math.sin(-a) * rr, yy + math.cos(a) * rr) for a in np.arange(6) * TAU / 6 + r.uniform(0, 1)]; F = dik((0, 0, 0)); s.kati(s.prizma(F, [(-a, b) for a, b in C][::-1], .52 + z, .53 + z, mal('ic', renk=1.05 * r.uniform(.8, 1.2), ton=.2), kapak=(True, False), yan=False) + s.prizma(F, [(-a, b) for a, b in C][::-1], .10, .53 + z, KIRIS(int(r.integers(0, 6)), renk=.7), kapak=(False, False)), **kw)
        s.kati(s.kutu(dik((0, .7, .1)), (0, 0, 0), (L, .7, .42), dict(KARA), yuz='xXYz'), **kw)
    else: s.kati(s.kutu(dik((0, .7, 0)), (0, 0, 0), (L, .7, .5), mal('ic', renk=.75, ton=.2), yuz='xXYzZ'), sinif='ana', **kw)
    for x in (-L - .08, L + .08): kirisle(s, (x, 0, .45), (x, 1.75, .45), .11, .11, no=1, ust=(0, 0, 1), **kw); kirisle(s, (x, 0, -.50), (x, 1.5, -.50), .11, .11, no=2, ust=(0, 0, 1), **kw)
    egik(s, (L + .35, 1.45, -.85), (-1, 0, 0), (0, .26, 1), 2 * L + .7, 1.55, .09, 'padavra', nu=bol(d, 2, 1, 1), nv=1, cok=.03, kume='ortu', grup=0)
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=L, hz=.6, a=0, y0=0, y1=1.7)]); s.ates = [[-.8, 1.2, 0, 1.2], [.8, 1.2, 0, 1.2]]; s.boy_ref = 1.8; s.parca = dict(odun=9, ortu=3); s.kutuk = None; s.bilgi = dict(can=15, madde='ahsap', dumansiz=1); return s
def bahce(d):
    """bahçe duvarı, 9 m: harçsız moloz, 1,1 m, üstünde dik dizilmiş taşlar; boyu X. Evlerin arasını böler"""
    s = YapiL('bahce', d); r = s.r; hx = 4.5; kw = dict(kume='sabit', bag='sabit'); y = Yol([(hx, -.24), (-hx, -.24)], kapali=False, ekle=bol(d, 1.5, None, None)); V = np.array([-1.6, 0., .95]) if d < 2 else np.array([-.8, .95]); O = y.yuz(V, lambda v: .06 * (1 - max(v, 0))); I = O.copy(); I[:, :, 2] = .24
    if d == 0: w = np.array([.05 * math.sin(u * 1.3) + r.uniform(-.05, .05) for u in y.U]); O[:, -1, 1] += w; I[:, -1, 1] += w
    s.kabuk(O, I, y.U, V, dis=mal('moloz', uo=2., renk=.82), ic=mal('moloz', uo=5., renk=.78), ust=mal('moloz', renk=.8), ic_gor=True, blok=None if d else 9., **kw)
    if d == 0:
        x = -hx + .12
        while x < hx - .15: w = r.uniform(.12, .24); s.kati(s.kutu(don(dik((x + w / 2, 1.04 + r.uniform(-.04, .05), 0), r.uniform(-.1, .1)), 2, r.uniform(-.16, .16)), (0, 0, 0), (w / 2 + .01, .15 + r.uniform(-.03, .04), .22), mal('ic' if r.random() < .3 else 'kesme', serit=None if False else (0., .6), renk=r.uniform(.6, .9)) if False else dict(KOSE, renk=r.uniform(.55, .85)), yuz='xXYzZ'), **kw); x += w + .01
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=hx, hz=.35, a=0, y0=-1., y1=1.15)]); s.boy_ref = 1.; s.kutuk = None; s.bilgi = dict(can=1e9, sabit=1); return s
def kulube(d):
    """tahta kulübe, 3,4 x 2,8 m: kümes, alet, balık isi. Sundurma çatılı, kapısı -Z"""
    s = YapiL('kulube', d); hx, hz = 1.7, 1.4; kw = dict(kume='duvar'); y = Yol(dortgen(hx, hz), ekle=bol(d, 1.7, None, None)); V = [0, 1.0, 2.0] if d == 0 else [0, 2.0]; m = mal('tahta', serit=(0, 2.4), dik=True, renk=.74); s.kabuk(y.yuz(V, 0), y.yuz(V, -.07), y.U, V, dis=m, ic=m, kesik=TAHTA, kapali=True, blok=1.2, **kw); s.kabuk(y.yuz([-.9, .16], .08), y.yuz([-.9, .16], -.2), y.U, [-.9, .16], dis=mal('moloz', renk=.8), kapali=True, bag='sabit', kume='sabit', blok=None if d else 9.)
    egik(s, (hx + .3, 1.95, -hz - .35), (-1, 0, 0), (0, .36, 1), 2 * hx + .6, 3.75, .11, 'padavra', nu=bol(d, 2, 1, 1), nv=bol(d, 2, 1, 1), cok=.05, kume='cati', grup=0)
    if d < 2: s.kati(s.prizma(dik((hx, 2.0, 0), math.pi / 2), [(-hz, 0), (hz, 0), (-hz, 1.02)] if False else [(-hz, 0), (hz, 0), (hz, .02), (-hz, 1.0)], -.06, 0, m, kapak=(True, False), yan=False), **kw); s.kati(s.prizma(dik((-hx, 2.0, 0), -math.pi / 2), [(-hz, 0), (hz, 0), (hz, 1.0), (-hz, .02)], -.06, 0, m, kapak=(True, False), yan=False), **kw); s.kati(s.kutu(dik((0, 2.5, hz)), (0, 0, 0), (hx, .5, .04), m, yuz='zZ', uzun=0) if False else s.kutu(dik((0, 2.5, hz), math.pi), (0, 0, 0), (hx, .5, .04), m, yuz='Z', uzun=0), **kw)
    if d == 0: F = dik((-.35, 0, -hz - .02)); s.kati(s.kutu(F, (0, .95, .02), (.45, .92, .03), mal('tahta', serit=(.24, .96), renk=.58), yuz='xXyYZ', uzun=1), **kw); [kirisle(s, (sx * hx, 0, sz * hz), (sx * hx, 2.0 + (1. if sz > 0 else 0.), sz * hz), .12, .12, no=1 + (sx > 0), ust=(0, 0, 1), **kw) for sx in (-1, 1) for sz in (-1, 1)]; fici(s, dik((1.15, 0, -hz - .5)), r=.3, h=.8, kume='duvar')
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=hx, hz=hz, a=0, y0=-.8, y1=2.6)]); s.ates = [[0, 2.2, 0, 1.4], [.6, 1., -1.3, 1.1]]; s.boy_ref = 2.8; s.parca = dict(duvar=8, cati=4); s.kutuk = None; s.bilgi = dict(can=30, madde='ahsap', devril=[0, 1], dumansiz=1); return s
def _tekne(s, F, ters, L=5.2, W=.92, H=.72, **kw):  # bindirme tahtalı sandal kabuğu; ters: ağzı yerde
    d = s.d; nu, nv = bol(d, 10, 6, 4), bol(d, 5, 3, 2); o, R = F; P = np.zeros((nu + 1, 2 * nv + 1, 3)); q = -1 if ters else 1
    for i in range(nu + 1):
        t = i / nu * 2 - 1; g = max(1 - abs(t) ** 2.6, 0.) ** .62; bas = .24 * abs(t) ** 2.2
        for j in range(2 * nv + 1): a = (j / nv - 1) * math.pi / 2; P[i, j] = (t * L / 2 * (1 + .05 * math.cos(a)), (H * (1 - math.cos(a) ** .8) if True else 0) * 1. + bas * (1 - math.cos(a) * .3), math.sin(a) * W * g)
    if ters: P[..., 1] = H + .10 - P[..., 1]; P[..., 2] *= 1
    G = P * [.985, 1, .95] + [0, -.035 if ters else .035, 0]; G = G @ R.T + o; P = P @ R.T + o; m = mal('tahta', serit=(0, 1.44), renk=.72); Y = []; mi = mal('tahta', serit=(0, 1.44), renk=.5)
    for i in range(nu):
        for j in range(2 * nv): Q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]; QG = [G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]]; uv = np.array([[i * L / nu, j * .24], [(i + 1) * L / nu, j * .24], [(i + 1) * L / nu, (j + 1) * .24], [i * L / nu, (j + 1) * .24]]) / 4.8; dn = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[3], Q[0])) @ (np.mean(Q, 0) - (o + R[:, 1] * (.2 if ters else .9))) > 0; Y += [s._y(Q if dn else Q[::-1], m, uv if dn else uv[::-1]), s._y(QG[::-1] if dn else QG, mi, uv[::-1] if dn else uv)]
    s.kati(Y, sinif='ana', **kw)
    if d < 2:
        for j in (0, 2 * nv): s.kati(s.boru([P[i, j] for i in range(nu + 1)], .045, KIRIS(1, renk=.8), bol(d, 4, 3, 3)), **kw)
        if not ters: [kirisle(s, P[i, 0] * .94 + P[i, -1] * .06 - R[:, 1] * .16, P[i, -1] * .94 + P[i, 0] * .06 - R[:, 1] * .16, .22, .05, no=i % 6, **kw) for i in ((3, 6) if d == 0 else (3,))]
def sandal(d):
    """kıyıya çekilmiş iki sandal: biri ters çevrilmiş, sehpa üstünde kalafat bekler, öbürü yan yatmış; kürekler ve kova. 7 x 5 m"""
    s = YapiL('sandal', d); kw = dict(kume='tekne'); _tekne(s, dik((-.2, .42, .9), .12), True, bag=('t', 0), **kw); _tekne(s, don(dik((.5, .10, -1.35), -.22), 0, .30) if False else don(dik((.5, .06, -1.4), -.2), 0, .26), False, L=4.7, bag=('t', 1), **kw)
    if d < 2:
        for x in (-1.7, 1.3): kirisle(s, (x, .40, .1), (x, .40, 1.75), .12, .14, no=2, **kw); [kirisle(s, (x, 0, z), (x, .40, z), .10, .10, no=1, ust=(0, 0, 1), **kw) for z in (.3, 1.55)]
        [s.kati(s.boru([(-1.9 + i * .5, .06, -.35 - .2 * i), (1.7 + i * .3, .10, -.30 - .12 * i)], .03, KIRIS(4, renk=1.2), 4 if d == 0 else 3), **kw) for i in range(2)]
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=2.7, hz=2.2, a=0, y0=-.2, y1=1.0)]); s.ates = [[0, .9, .8, 1.3], [.5, .6, -1.4, 1.1]]; s.boy_ref = 1.; s.parca = dict(tekne=6); s.kutuk = None; s.bilgi = dict(can=20, madde='ahsap', dumansiz=1); return s
AOK.update(basamak=.28, kulube=.7, rihtim=.45, rihtim_duz=.6, rihtim_kose=.7, seki=.7, istinat=.75)
def fanus(d):
    """sokak feneri: 3,6 m ahşap direk, demir kol (-Z'ye), ışıklı fener"""
    s = YapiL('fanus', d); kw = dict(kume='direk'); s.kati(s.boru([(0, -.8, 0), (0, 3.7, 0)], [.11, .085], KIRIS(2, renk=.8), bol(d, 6, 4, 3)), sinif='ana', **kw)
    if d < 2: s.kati(s.boru([(0, 3.45, 0), (0, 3.62, -.35), (0, 3.5, -.72)] if d == 0 else [(0, 3.45, 0), (0, 3.5, -.72)], .03, DEMIR, 4 if d == 0 else 3), **kw); kirisle(s, (0, 2.9, -.06), (0, 3.45, -.42), .05, .05, no=1, **kw) if d == 0 else None
    fener_as(s, (0, 3.46, -.72), bol(d, .62, .7, .9), **kw); s.carp = []; s.ates = []; s.boy_ref = 3.; s.parca = dict(direk=3); s.kutuk = None; s.bilgi = dict(can=8, madde='ahsap', dumansiz=1); return s
def basamak(d, H=4.3, D=9.6, n=22):
    """sokak merdiveni: iki set arası, 4,3 m yükselir, 9,6 m uzun, 3,2 m geniş; alt başı +Z'de y 0, üst başı -Z'de. Ortada sahanlık, yanlarda taş kenar, bir yanında demir tırabzan, altı dolgu duvarı"""
    s = YapiL('basamak', d); W = 1.6; r = s.r; kw = dict(kume='sabit', bag='sabit', sinif='ana'); m = dict(DOSEME, renk=.72); P = [(D / 2, 0.)]; sah = 1.5; bd = (D - sah) / n; n = bol(d, n, 8, 1)
    if d < 2:
        bd = (D - sah) / n
        for i in range(n): z, y_ = P[-1]; P += [(z, y_ + H / n), (z - bd - (sah if i == n // 2 - 1 else 0), y_ + H / n)]
        for i in range(0, len(P) - 1):
            (za, ya), (zb, yb) = P[i], P[i + 1]; o = float(r.uniform(0, 4))
            if abs(za - zb) < 1e-6: s.kati(s.dortgen([(-W, ya, za), (W, ya, za), (W, yb, za), (-W, yb, za)], dict(KAPAK, renk=.80), uv=np.array([[0, .74], [2 * W, .74], [2 * W, .74 + yb - ya], [0, .74 + yb - ya]]) / 4.8 + [o / 4.8, 0]), **kw)
            else: h = min(za - zb, 1.2); s.kati(s.dortgen([(-W, ya, za), (W, ya, za), (W, ya, zb), (-W, ya, zb)], m, uv=np.array([[0, 2.3], [2 * W, 2.3], [2 * W, 2.3 + h], [0, 2.3 + h]]) / 4.8 + [o / 4.8, 0]), **kw)
    else: s.kati(s.dortgen([(-W, 0, D / 2), (W, 0, D / 2), (W, H, -D / 2), (-W, H, -D / 2)], mal('blok', renk=.6), uv=np.array([[0, 0], [2 * W, 0], [2 * W, D], [0, D]]) / 9.6), **kw)
    f = lambda z: H * (D / 2 - z) / D
    for q in (-1, 1):
        nx = bol(d, 4, 2, 1)
        for i in range(nx):
            a, b = D / 2 - D * i / nx, D / 2 - D * (i + 1) / nx; F = (a3(q * W, 0, 0), np.stack([a3(0, 0, -q), a3(0, 1, 0), a3(q, 0, 0)], 1)); C = [(-q * a, -4.), (-q * b, -4.), (-q * b, f(b) + .42), (-q * a, f(a) + .42)]; C = C if q > 0 else C[::-1]; s.kati(s.prizma(F, C, 0, .36, mal('moloz', uo=1. + 2 * q, renk=.70), kapak=(True, d == 0), yan=False), **kw); Q = [(q * W, f(a) + .42, a), (q * (W + .36), f(a) + .42, a), (q * (W + .36), f(b) + .42, b), (q * W, f(b) + .42, b)]; Q = Q if q > 0 else Q[::-1]; s.kati(s.dortgen(Q, dict(KAPAK, renk=.7), uv=np.array([[a, .6], [a, .9], [b, .9], [b, .6]] if q > 0 else [[b, .6], [b, .9], [a, .9], [a, .6]]) / 4.8 + [1., 0]), **kw)
    if d < 2:
        x = W + .18; R_ = dict(DEMIR, renk=1.3, ton=.2); s.kati(s.boru([(x, f(D / 2 - .2) + 1.35, D / 2 - .2), (x, f(-D / 2 + .2) + 1.35, -D / 2 + .2)], .035, R_, bol(d, 4, 3, 3)), kume='sabit', bag='sabit'); [s.kati(s.boru([(x, f(z) + .3, z), (x, f(z) + 1.35, z)], .03, R_, 3), kume='sabit', bag='sabit') for z in np.linspace(D / 2 - .2, -D / 2 + .2, bol(d, 7, 3, 0))]
    s.carp = carp_duz([dict(t='d', x=0, z=D / 2 - D * (i + .5) / 4, hx=W + .3, hz=D / 8, a=0, y0=-4., y1=round(H * (i + .8) / 4, 2), zem=1) for i in range(4)]); s.boy_ref = H; s.kutuk = None; s.bilgi = dict(can=1e9, sabit=1); return s
def istinat(d):
    """set duvarı, 14 m: sokağın aşağı kenarındaki moloz istinat duvarı ve üstündeki alçak korkuluk. Üstü (döşeme) y 0; önü -Z, 4 m içeri taş döşeli, 5,5 m aşağı iner"""
    s = YapiL('istinat', d); hx = 7.; kw = dict(kume='sabit', bag='sabit'); y = Yol([(hx, -.4), (-hx, -.4)], kapali=False, ekle=bol(d, 3.5, None, None)); V = np.array([-5.5, -4.2, -3., -1.8, -.6, .75]) if d == 0 else np.array([-5.5, -2., .75]) if d == 1 else np.array([-5.5, .75]); f = lambda v: -.08 * min(v, 0.); k = s.kabuk(y.yuz(V, f), y.yuz(V, -.5), y.U, V, dis=mal('moloz', uo=1., renk=.76), ust=dict(KAPAK, renk=.85), ic_gor=d < 2, blok=None if d else 9., uc=(True, True), **kw)
    s.kati(s.dortgen([(-hx, 0, 4.), (hx, 0, 4.), (hx, 0, .1), (-hx, 0, .1)], mal('blok', renk=.60), uv=np.array([[0, 0], [14, 0], [14, 3.9], [0, 3.9]]) / 9.6), sinif='ana', **kw)
    for q in (-1, 1): F = dik((q * hx, 0, 1.8), q * math.pi / 2); s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, 0) for a, b in ((-2.2, -5.5), (2.2, -5.5), (2.2, 0), (-2.2, 0))], mal('moloz', renk=.70)), sinif='ana', **kw)
    if d == 0:
        for i in range(8): x = -hx + .9 + i * 1.74; s.kati(s.kutu(dik((x, .80, -.4 + .25)), (0, 0, 0), (.85, .07, .36), dict(KAPAK, renk=s.r.uniform(.72, .95)), pah=.03, yuz='xXyYzZ', uzun=0), **kw)
        for u in (2.2, 5.1, 8.8, 11.6): s.akinti(k, u, -.8, s.r.uniform(1.4, 3.4), s.r.uniform(.4, .9), s.r.uniform(.4, .8), dal=.06, tur=2, kume='sabit', bag='sabit')
        for x in (-4.4, .6, 4.9): s.kati(s.kutu(dik((x, -2.1, -.75)), (0, 0, 0), (.13, .13, .16), KARA, yuz='Z'), **kw)
    s.carp = carp_duz([dict(t='d', x=0, z=1.6, hx=hx, hz=2.3, a=0, y0=-5.5, y1=.02, zem=1), dict(t='d', x=0, z=-.15, hx=hx, hz=.3, a=0, y0=-1., y1=.85)]); s.boy_ref = 1.; s.kutuk = None; s.bilgi = dict(can=1e9, sabit=1); return s
def seki(d):
    """(şimdilik kullanılmıyor, TURL listesinde yok) ev altı taş seki, 12 x 10 m: üstü y 0, istinat duvarı 6 m aşağı iner; önünde (-Z) yan basamak. Yamaçtaki evlerin düz tabanı"""
    s = YapiL('seki', d); hx, hz = 6., 5.; y = Yol(dortgen(hx, hz), pah=.10 if d == 0 else 0, ekle=bol(d, 4., None, None)); V = np.array([-6., -4.8, -3.6, -2.4, -1.2, 0.]) if d == 0 else np.array([-6., -3., 0.]) if d == 1 else np.array([-6., 0.]); s.kabuk(y.yuz(V, lambda v: -.10 * v), y.yuz(V, -1.), y.U, V, dis=mal('moloz', uo=2., renk=.74), ust=dict(KAPAK, renk=.75), kapali=True, pah=y.pah, blok=None if d else 9., bag='sabit', kume='sabit'); kw = dict(kume='sabit', bag='sabit', sinif='ana')
    s.kati(s.dortgen([(-hx + .9, 0, hz - .9), (hx - .9, 0, hz - .9), (hx - .9, 0, -hz + .9), (-hx + .9, 0, -hz + .9)], mal('blok', renk=.60), uv=np.array([[0, 0], [10.2, 0], [10.2, 8.2], [0, 8.2]]) / 9.6), **kw)
    if d == 0: [s.kati(s.kutu(dik((3.6 - .38 * i, -.2 - .3 * i, -hz - .75)), (0, 0, 0), (.24, .5, .6), dict(DOSEME, renk=.7), yuz='xXYZ'), **kw) for i in range(8)]
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=hx + .3, hz=hz + .3, a=0, y0=-6., y1=0.02, zem=1)]); s.boy_ref = 3.; s.kutuk = None; s.bilgi = dict(can=1e9, sabit=1); return s
# ==================================================================== liman evleri: dar ve yüksek
def cevir90(s):  # +X yüzünü öne (-Z) al: (x, z) -> (z, -x)
    R = lambda P: np.stack([P[..., 2], P[..., 1], -P[..., 0]], -1)
    for k in s.kab: k.O, k.I = R(k.O), R(k.I); s._normal(k)
    for k in s.kat: k['Y'] = [(R(P), None if N is None else R(N), uv, m, e) for P, N, uv, m, e in k['Y']]; P = np.concatenate([y[0] for y in k['Y']]); k['lo'], k['hi'] = P.min(0), P.max(0); k['c'] = (k['lo'] + k['hi']) / 2
    n = lambda q: [q[2], q[1], -q[0]] + list(q[3:]); s.ates = [n(q) for q in s.ates]; s.duman = [n(q) for q in s.duman]; s.isik = [n(q) for q in s.isik]
    for q in s.carp: q['x'], q['z'] = q['z'], -q['x']; q['a'] = q.get('a', 0) - math.pi / 2
    if s.kutuk: f = s.kutuk; s.kutuk = lambda x, y, z: f(-z, y, x)
    return s
def yuksek_ev(ad, d, hx, hz, tas, katlar, h, mm, tohum, can=80, renk=1., tasma=.32, ek=None):
    """dar cepheli liman evi: kalkanı sokağa (-Z) bakar; katlar yukarı doğru taşar; kalkanda yük kancası"""
    s = YapiL(ad, d, tohum=tohum); r = s.r; uo = tohum * 1.9; Y1.taban(s, hx, hz, tas, uo, kapi_=(0, .32, 1.15, 2.15), pen=[(0, .74, .9, .9, 1.0, .9), (1, .3, .95, .7, .85, .6), (3, .6, .95, .7, .85, .5)]); X, Z, yy = hx, hz, tas
    for no, kt in enumerate(katlar):
        X += tasma; Z += tasma * .35; nw = 3 if hz > 2.7 else 2; pen = [(0, (i + .5) / nw, .75, .72, 1.15, r.uniform(.45, 1.)) for i in range(nw)] + [(a, t, .75, .7, 1.0, r.uniform(.3, .9)) for a in (1, 3) for t in (.25, .72)] + [(2, .5, .75, .7, 1.0, .5)]
        if d == 0: [kirisle(s, (hx - .4, yy + .02, z), (X + .04, yy + .02, z), .18, .2, no=int(z * 2) % 6, yuz='xXyYzZ') for z in np.arange(-Z + .3, Z, 1.05)]
        Y1.ev_duvar(s, X, Z, yy + .1, yy + kt, uo + no * 2, pen=pen, renk=renk * r.uniform(.9, 1.05)); yy += kt
    Y1.ev_kalkan(s, X, Z, yy, h, uo, pen=False); besik(s, X, Z, yy + .18, h, sacak=.5, yan_s=.55, kal=.18, mm=mm, nu=max(3, int(X * .8)), nv=5, cok=.10 + .08 * r.random(), kir=.02); mertek(s, X, Z, yy + .1, h, .5, .55, mm); F = dik((X, yy, 0), math.pi / 2)
    if d < 2:
        s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .04) for a, b in ((-.55, .5), (.55, .5), (.55, 2.0), (-.55, 2.0))], KARA), kume='cati'); s.kati(s.dortgen([F[0] + F[1] @ a3(a, b, .05) for a, b in ((-.42, .6), (.42, .6), (.42, 1.9), (-.42, 1.9))], CAM, uv=[(0, 3.6 / 4.8), (.17, 3.6 / 4.8), (.17, 4.6 / 4.8), (0, 4.6 / 4.8)], e=.7 if r.random() < .6 else .03), kume='cati'); kirisle(s, F[0] + F[1] @ a3(0, h * .62, -.3), F[0] + F[1] @ a3(0, h * .62, 1.25), .15, .18, no=2, kume='cati')
        if d == 0: s.kati(s.boru([F[0] + F[1] @ a3(0, h * .62 - .1, 1.1), F[0] + F[1] @ a3(0, h * .62 - 2.2, 1.1)], .025, IPM, 4), kume='cati')
    baca(s, -X * .4, Z * .30, yy + h * .4, yy + h + 1.2, .45)
    if ek: ek(s, X, Z, yy)
    if d == 0: fener_as(s, (hx + .55, tas - .15, -hz * .05), .46, kol=(hx, tas - .4, -hz * .05))
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=X, hz=Z + .05, a=0, y0=-2., y1=yy), dict(t='c', x=0, z=0, hx=X + .45, hz=Z + .45, a=0, y0=yy - .3, y1=yy + h)]); s.ates = [[0, yy + h * .6, 0, 2.2], [X * .6, yy + h * .3, 0, 1.8], [-X * .6, yy + .5, 0, 1.8], [hx + .3, 1.6, 0, 1.2]]; s.boy_ref = yy + h; s.kutuk = lambda x, y_, z: y_ < min(tas * .7, 1.6) + .7 * math.sin(x * 1.4 + uo) + .5 * math.sin(z * 1.9); s.parca = dict(duvar=26, cati=14); s.bilgi = dict(can=can, madde='ahsap', devril=[0, 1]); return cevir90(s)
def balikci(d):
    """balıkçı evi: tek katlı kireç badanalı taş ev, arduvaz çatı, kalın ocak bacası, yanda padavra kulübe. Kapısı -Z"""
    s = YapiL('balikci', d); r = s.r; hx, hz, h, rh = 4.3, 2.7, 2.6, 3.5; pen = [(1, .16, .95, .7, .85, .9), (1, .74, .95, .7, .85, .8), (3, .3, .95, .7, .85, .5), (3, .7, .95, .7, .85, .7)]; Y1.taban(s, hx, hz, h, 1.4, kapi_=(1, .45, 1.0, 2.0), pen=pen, mm='siva'); Y1.ev_kalkan(s, hx, hz, h, rh, 2., pen=True); besik(s, hx, hz, h + .2, rh, sacak=.45, yan_s=.3, kal=.2, mm='arduvaz', nu=4, nv=4, cok=.12); baca(s, hx - .1, 0, 0. if d == 0 else 2., h + rh + 1.2, .55)
    if d < 2: egik(s, (-hx - .05, 2.35, -hz + .1), (0, 0, 1), (-1, -.45, 0), 2 * hz - .4, 2.5, .12, 'padavra', nu=1, nv=2) if False else egik(s, (-hx - 2.3, 1.45, -hz + .2), (0, 0, 1), (1, .46, 0), 2 * hz - .6, 2.6, .12, 'padavra', nu=bol(d, 2, 1, 1), nv=bol(d, 2, 1, 1), cok=.05); kapali_kutu(s, 1.0, hz - .55, .1, [0, 1.45], dis=mal('tahta', serit=(0, 2.4), dik=True, renk=.75), cx=-hx - 1.05, cz=0, pah=0, kume='duvar', blok=9)
    s.carp = carp_duz([dict(t='d', x=0, z=0, hx=hx + .1, hz=hz + .1, a=0, y0=-2., y1=h), dict(t='c', x=0, z=0, hx=hx + .3, hz=hz + .45, a=0, y0=h - .3, y1=h + rh)]); s.ates = [[0, h + 2, 0, 2.2], [-2.5, h + 1, -1, 1.6], [2.5, h + 1, 1, 1.6]]; s.boy_ref = h + rh; s.kutuk = lambda x, y_, z: y_ < 1.3 + .6 * math.sin(x * 1.4) + .5 * math.sin(z * 1.9); s.parca = dict(duvar=20, cati=12); s.bilgi = dict(can=60, madde='ahsap', devril=[0, 1]); return s
# ==================================================================== LİMAN ZİNCİRİ: ağzı kapatan asılı zincirin iki yarısı (zincir1: burc1'den en alçak yere, zincir2: oradan burc2'ye)
_zc = {}
def zincir_eksen(no):
    """yarının düğümleri ve yerel ekseni: köken iki ucun yatay ortası (deniz kotu), +X burc1'den burc2'ye. -> P yerel (N,3), (X, Z, yon)"""
    if no not in _zc:
        from liman_yer import Yer; P, m = Yer().zincir(); Q = P[:m + 1] if no == 1 else P[m:]; o = (Q[0] + Q[-1]) / 2; d = P[-1] - P[0]; yo = math.atan2(d[2], d[0]); c, s_ = math.cos(yo), math.sin(yo); L = np.stack([(Q[:, 0] - o[0]) * c + (Q[:, 2] - o[2]) * s_, Q[:, 1], -(Q[:, 0] - o[0]) * s_ + (Q[:, 2] - o[2]) * c], 1); _zc[no] = (L, (float(o[0]), float(o[2]), yo))
    return _zc[no]
def zincir(no, d):
    """dev demir baklalar (2,6 m boy, 34 cm kalınlık), alçak yerde yosun, arada fenerler. Her bakla ayrı parçadır. Değişke 0: burc1 ucu kopar, 1: burc2 ucu kopar"""
    s = YapiL('zincir%d' % no, d); r = s.r; P, _ = zincir_eksen(no); n = len(P) - 1; b, w = .17, .63; Lc = 1.92 + 2 * b; dz = Lc / 2 - w; ks = bol(d, 5, 3, 2); sira = sorted(range(n), key=lambda i: (i * 37) % n)  # parça sırası karışık: su sıçratan ilk parçalar zincire yayılsın
    A = np.linspace(-math.pi / 2, math.pi / 2, ks); yol_ = [(dz + math.cos(a) * w, math.sin(a) * w) for a in A] + [(-dz - math.cos(a) * w, -math.sin(a) * w) for a in A]
    for i in sira:
        a, e = P[i], P[i + 1]; t = bir(e - a); c = (a + e) / 2; yk = bir(np.cross(t, [0, 0, 1])); yk = yk if yk[1] > 0 else -yk; q = (math.pi / 2 if i % 2 else 0.) + r.uniform(-.14, .14); v = yk * math.cos(q) + a3(0, 0, 1) * math.sin(q); kw = dict(kume='zincir', bag=('bakla', i), sinif='ana'); m = dict(DEMIR, renk=r.uniform(1.0, 1.6), ton=r.uniform(.05, .5))
        if d < 2: Q = [c + t * x + v * y_ for x, y_ in yol_]; s.kati(s.boru(Q + [Q[0]], b, m, bol(d, 5, 3, 3)), **kw)
        else: u = bir(np.cross(t, v)); [s.kati(s.dortgen([c - t * Lc / 2 - x * .5, c + t * Lc / 2 - x * .5, c + t * Lc / 2 + x * .5, c - t * Lc / 2 + x * .5], dict(m, renk=.7)) + s.dortgen([c - t * Lc / 2 + x * .5, c + t * Lc / 2 + x * .5, c + t * Lc / 2 - x * .5, c - t * Lc / 2 - x * .5], dict(m, renk=.7)), **kw) for x in (v,)]
        if d == 0 and c[1] < 13 and r.random() < .75 * (1 - (c[1] - 5) / 9):  # sarkan yosun
            for j in range(int(r.integers(1, 4))): p = c + t * r.uniform(-.9, .9) + v * r.uniform(-.6, .6) - a3(0, .1, 0); h = r.uniform(.5, 1.9); g = yon(r.uniform(0, 6)) * r.uniform(.05, .12); Q = [p - g, p + g, p + g * .3 - a3(0, h, 0), p - g * .3 - a3(0, h, 0)]; ym = mal('saz', renk=.30, ton=-.3); s.kati(s.dortgen(Q, ym) + s.dortgen(Q[::-1], ym), kume='zincir', bag=('bakla', i))
        if i % 29 == 14: fener_as(s, c - a3(0, .75, 0), bol(d, .8, .8, 1.2), kume='zincir', bag=('bakla', i))
    if d == 0: s.kati(s.kutu(dik((0, -8., 0)), (0, 0, 0), (.1, .1, .1), KARA), kume='zincir', bag='sabit')
    N = 9; s.carp = carp_duz([dict(t='d', x=float((P[a][0] + P[min(a + N, n)][0]) / 2), z=0, hx=float(P[min(a + N, n)][0] - P[a][0]) / 2, hz=.7, a=0, y0=float(min(P[a][1], P[min(a + N, n)][1])) - .6, y1=float(max(P[a][1], P[min(a + N, n)][1])) + .6) for a in range(0, n, N)]); s.ates = []; s.boy_ref = 10.; s.parca = dict(zincir=0); s.kutuk = None; s.bilgi = dict(can=500, dumansiz=1, yikSes='demir_sek', ust=round(float(P[:, 1].max()), 1)); return s
def _b_zincir(P, N, kat, renk, ton, d): h = P[:, 1]; dm = kat == KNO['demir']; a = 1 - ss(6.5, 13., h + gur(P[:, 0] * .3, 0, 0, 3) * 1.5); return np.where(dm, renk * (1 - .45 * a), renk), np.where(dm, ton - .30 * a, ton)
BOYA['zincir1'] = BOYA['zincir2'] = _b_zincir
def iz_zincir(no):
    def f(y, tek_=None):
        from liman_yikim import zincir as ZN, Arazi, telafi, dorde; from liman_yer import Yer; Yr = Yer(); P, m = Yr.zincir(); L, (X0, Z0, yo) = zincir_eksen(no); A = Arazi(lambda x, z: Yr.yuk(x, z), 60., 160., 293, 76, 2.); o = []
        for v in (0, 1):
            K, _ = ZN(P, v, A, sure=6.6, hz=20 if v == 0 else 24, tohum=2 + v); K = K[:, :m + 1] if no == 1 else K[:, m:]; c, q = math.cos(yo), math.sin(yo); K = np.stack([(K[..., 0] - X0) * c + (K[..., 2] - Z0) * q, K[..., 1], -(K[..., 0] - X0) * q + (K[..., 2] - Z0) * c], -1); n = len(y.pk); F = np.tile([0, 0, 0, 0, 0, 0, 1.], (len(K), n, 1)); C = np.zeros((n, 3)); C[0] = (0, -8, 0); sab = np.zeros(n, bool); sab[0] = True
            for p, ad in enumerate(y.pk):
                if ad == 'sabit': continue
                i = ad[1]; C[p] = (L[i] + L[i + 1]) / 2; F[:, p, :3] = (K[:, i] + K[:, i + 1]) / 2 - C[p]; F[:, p, 3:] = dorde(np.tile(L[i + 1] - L[i], (len(K), 1)), K[:, i + 1] - K[:, i])
            F[0] = [0, 0, 0, 0, 0, 0, 1]
            for a in range(1, len(F)): s_ = np.sign((F[a, :, 3:] * F[a - 1, :, 3:]).sum(-1, keepdims=True)); F[a, :, 3:] *= np.where(s_ == 0, 1, s_)
            R = dict(iz=F, C=C, m=np.ones(n), sabit=sab, olay=[], SC=C.copy(), SR=np.full(n, 1.3), SG=np.arange(n)); f_ = Yr.yerel(X0, Z0, yo, 0.); o.append(telafi(R, f_))
        return None if tek_ is not None else o
    return f
# ==================================================================== tablolar
TURL = dict(fener=fener, burc=burc, burc_kule=burc_kule, rihtim=rihtim, rihtim_duz=lambda d: rihtim(d, 'rihtim_duz', False), rihtim_kose=rihtim_kose, vinc=vinc, ambar=ambar, liman_kilise=liman_kilise, zincir1=lambda d: zincir(1, d), zincir2=lambda d: zincir(2, d), sandik=sandik, ag=ag, odun=odun, fanus=fanus, balikci=balikci,
    basamak=basamak, istinat=istinat, bahce=bahce, kulube=kulube, sandal=sandal,
    liman_ev1=lambda d: yuksek_ev('liman_ev1', d, 4.4, 2.75, 2.8, (2.6, 2.4), 5.0, 'arduvaz', 21), liman_ev2=lambda d: yuksek_ev('liman_ev2', d, 3.9, 2.45, 2.7, (2.5,), 4.6, 'padavra', 22, can=65), liman_ev3=lambda d: yuksek_ev('liman_ev3', d, 5.0, 3.1, 3.0, (2.7, 2.5, 2.3), 5.6, 'arduvaz', 23, can=100, tasma=.26))
# ==================================================================== yıkılma senaryoları (düz zeminde, kitin çözücüsüyle). Fener ve zincir kendi çözücülerini kullanır: liman_yikim.py
from yapilar import sen_cok, sen_devril, sen_ev, sen_sac, sen_dus, tek, kr
def sen_burc():
    """0: üst gövde alt tabyanın içine çöker. 1: cephanelik patlar, denize bakan yarı dışa savrulur, arkası ardından öne yatar"""
    a = sen_cok(7.4, yk=4.6, hiz=4.2, sac=(3., 7.5), ic=.35, yuk=1.6)
    on = lambda c: c[2] < 1.5 + .25 * abs(c[0])
    def hz(c, o):
        if o == 'arka': return a3(0, .2, -1.4), a3(-.22, 0, 0)
        n = bir(a3(c[0], 0, c[2] - 2.5)); g = 6.2 + 4.5 * kr(c) + (1.5 if c[1] > 10 else 0); return n * g + a3(kr(c, 1) * 2, 2.6 + c[1] * .22 + 3 * kr(c, 2), kr(c, 3) * 2), a3(n[2], kr(c, 4), -n[0]) * (1.1 + kr(c, 5) * 2)
    b = dict(sabit=lambda c, ad: False, obek=lambda c, ad: tek(c) if on(c) or c[1] < 6 else 'arka', hiz=hz, kir=3.4, bekle=lambda c, ad: max(0., abs(math.atan2(c[0], -c[2])) - .35) * .28 + (0 if c[1] < 12 else .10)); return [a, b]
def sen_vinc():
    """0: kolun kökü kopar, kol suya düşer, gövde sonra çöker. 1: gövde öne, denize devrilir"""
    ip = lambda ad: ad[1] == 'ip'; tur_ = lambda ad: ('yuk' if ad[2] == 2 else 'kol') if ip(ad) else ad[0]; k = lambda ad: tur_(ad) in ('kol', 'yuk')
    a = dict(hayalet=ip, sabit=lambda c, ad: False, obek=lambda c, ad: tur_(ad) if k(ad) else tek(c), hiz=lambda c, o: ((a3(.4, -.3, -1.1), a3(-.42, .16, .10)) if o == 'kol' else (a3(0, -2, 0), a3(.4, .3, .2)) if o == 'yuk' else (a3(kr(c) * 1.2 - c[0] * .1, .3, kr(c, 1) * 1.2), a3(kr(c, 2) * 1.4, 0, kr(c, 3) * 1.4))), bekle=lambda c, ad: 0. if k(ad) else 1.5 + kr(c, 4) * .9, kir=5., mu=.7, zemin=None)
    b = dict(hayalet=ip, sabit=lambda c, ad: ad[0] == 'kaide', obek=lambda c, ad: tek(c) if ad[0] == 'kaide' or c[1] < 2.2 else 'govde', hiz=lambda c, o: ((0, 0, -.4), a3(-.42, .05, .12)) if o == 'govde' else (a3(kr(c) * 3, 1, -2 + kr(c, 1) * 2), a3(kr(c, 2), 0, kr(c, 3))), kir=3.4, mu=.7); return [a, b]
def sen_kilise():
    """0: çatı yanıp içe çöker, kule kendi üstüne iner, çan içinden düşer. 1: kule nefin üstüne devrilir"""
    kule = lambda c: c[2] < -4.9
    def h0(c, o):
        if o in ('ust', 'zil'): return (0, 0, 0), (0, 0, 0)
        if kule(c): n = bir(a3(c[0], 0, c[2] + 8.4)); return n * 3.6 + a3(0, 1, 0), (n[2] * .8, 0, -n[0] * .8)
        return a3(-c[0] * .20 + kr(c) * 1.2, -.3, kr(c, 1) * 1.4), a3(kr(c, 2) * 1.2, 0, kr(c, 3) * 1.2)
    a = dict(sabit=lambda c, ad: False, obek=lambda c, ad: 'zil' if ad == 'zil' else 'ust' if kule(c) and c[1] > 9 else tek(c), hiz=h0, bekle=lambda c, ad: (1.4 if ad == 'zil' else 1.0 + .2 * kr(c)) if kule(c) else ((.2 + kr(c, 4) * .5) if c[1] > 6.8 else 2.0 + kr(c, 5) * 1.2), kir=4., dik=dict(ust=3.), ez=dict(grup=('ust',), y=6., hiz=(2., 5.), g=.72, ic=.3, orta=a3(0, 0, -8.4)), sure=8.5)
    alt = lambda c: kule(c) and 5.4 < c[1] < 8.4 and c[2] > -9.6; zs = []
    def h1(c, o):
        if o in ('ust', 'zil'): return (0, 0, 0), (0, 0, 0)
        if kule(c): return a3(kr(c) * 2, 1, 3.4), (1.2, 0, 0)
        return a3(c[0] * .16 + kr(c) * 1.5, -.4, .8 + kr(c, 1) * 1.4), a3(kr(c, 2) * 1.2, 0, kr(c, 3) * 1.2)
    b = dict(sabit=lambda c, ad: kule(c) and c[1] < 7. and not alt(c), obek=lambda c, ad: (tek(c) if alt(c) else 'ust') if kule(c) else tek(c), hiz=h1, bekle=lambda c, ad: 0. if kule(c) else 1.55 + max(0., 6. - c[1]) * .05 + max(c[2] + 5, 0) * .035 + kr(c, 4) * .25, kir=3.8, sure=8.5, iri=.05, kok=300, gevrek=lambda ad: .6 if ad[0] == 'cati' else 1., mil=dict(ad='ust', p=a3(0, 6.9, -8.0), eksen=a3(1, 0, 0), w=.24, k=.62, birak=.92))
    b['ayir'] = [(lambda g, t: bool(b.get('serbest')) and t > b['serbest'][0] + .03 and g['ad'] == 'ust' and len(g['p']) > 5, lambda c: c[1] > 14.6), (lambda g, t: bool(b.get('serbest')) and t > b['serbest'][0] + .25 and g['ad'] == 'ust' and len(g['p']) > 5, lambda c: c[1] > 21.2)]; return [a, b]
def sen_agac(hk, R, aci=0., bol_=(), w=.2, k=.62, birak=1.0, ince=()):
    """ince kule: vurulan yandan oyulur, menteşesinden o yana ağaç gibi devrilir (sen_fener'in genel hali). bol_: serbest kaldıktan sonra kopan kuşaklar [(saniye, kot)]"""
    d = yon(math.radians(aci)); wx = np.cross([0, 1, 0], d); ac = lambda c: math.atan2(c[0], -c[2]); h1 = lambda c: hk + .5 * math.sin(ac(c) * 3 + 1) + .4 * math.sin(ac(c) * 5); yan_ = lambda c: (c[0] * d[0] + c[2] * d[2]) / (math.hypot(c[0], c[2]) + 1e-6); govde = lambda ad: ad[0] in ('duvar', 'yuz') or ad == 'sabit'; kama = lambda c, ad: govde(ad) and h1(c) - 1.5 < c[1] < h1(c) + 1. + 1.2 * max(yan_(c), 0) and yan_(c) > -.35
    def hz(c, o):
        if o == 'ust': return (0, 0, 0), (0, 0, 0)
        g = max(yan_(c), 0); return d * (1. + (5.5 + 4 * kr(c)) * g) + a3(kr(c, 3) * 1.6, (2. + 2 * kr(c, 1)) * g, kr(c, 4) * 1.6), wx * (.4 + 1.2 * g + kr(c, 2))
    sn = dict(sabit=lambda c, ad: govde(ad) and c[1] < h1(c) and not kama(c, ad), obek=lambda c, ad: tek(c) if kama(c, ad) else 'ust', hiz=hz, kir=4., gevrek=lambda ad: .6 if ad[0] in ince else 1., bekle=lambda c, ad: 0. if not kama(c, ad) else max(0., (.75 - yan_(c)) * .9 + kr(c, 5) * .3), iri=.05, kok=300, mil=dict(ad='ust', p=a3(0, hk - .2, 0) - d * R * .3, eksen=wx, w=w, k=k, birak=birak))
    sn['ayir'] = [((lambda es: lambda g, t: bool(sn.get('serbest')) and t > sn['serbest'][0] + es and g['ad'] == 'ust' and len(g['p']) > 4)(es), (lambda y0: lambda c: c[1] > y0)(y0)) for es, y0 in bol_]; return sn
SENL = dict(burc=lambda y: sen_burc(), burc_kule=lambda y: [sen_cok(8.2, yk=5.), sen_agac(6.2, 2.7, 90., [(.05, 12.4), (.25, 18.9)], ince=('ust', 'cati', 'doseme'))], rihtim=lambda y: [dict(q, su=0., batar=True) for q in sen_dus(yuk=.6, zem=-8.4, dis=1.3)], rihtim_duz=lambda y: [dict(q, su=0., batar=True) for q in sen_dus(yuk=.6, zem=-8.4, dis=1.3)], rihtim_kose=lambda y: [dict(q, su=0., batar=True) for q in sen_dus(yuk=.6, zem=-8.4, dis=1.3)], vinc=lambda y: sen_vinc(), ambar=lambda y: sen_ev(5.4, (0, 1), 5.), liman_kilise=lambda y: sen_kilise(),
    sandik=lambda y: sen_sac((0, 1), 4., 4., 3.), ag=lambda y: sen_sac((0, 1), 1.2, .8, 3.), odun=lambda y: sen_sac((0, 1), 3., 2.4, 3.), fanus=lambda y: sen_sac((1, 0), 1.2, .3, 2.5), balikci=lambda y: sen_ev(2.6), kulube=lambda y: sen_ev(1.9)[1:], sandal=lambda y: sen_sac((0, 1), 3., 2.2, 3.), liman_ev1=lambda y: sen_ev(5., (0, 1)), liman_ev2=lambda y: sen_ev(4.6, (0, 1)), liman_ev3=lambda y: sen_ev(6., (0, 1)))
YIGINL = dict(burc=1.1, burc_kule=1, ambar=.55, liman_kilise=.8, balikci=.5, liman_ev1=.5, liman_ev2=.5, liman_ev3=.55)
FY = [-85., -50., -20., 6., 30.]  # fenerin devrilebildiği yönler (yerel derece; 0 = ön yüz, deniz): hepsinde yar denize iner
def sen_fener(aci, hk=14.5, tohum=0):
    """vurulan yandan kama gibi oyulur; üst yarı menteşesinden o yana ağaç gibi yatar (ağır başlar, hızlanır), havada kuşaklara ayrılır, fener odası kopup dağılır, kalanı yardan aşağı denize iner"""
    d = yon(math.radians(aci)); wx = np.cross([0, 1, 0], d); ac = lambda c: math.atan2(c[0], -c[2]); h1 = lambda c: hk + .55 * math.sin(ac(c) * 3 + 1 + tohum) + .5 * math.sin(ac(c) * 5 + tohum); yan_ = lambda c: (c[0] * d[0] + c[2] * d[2]) / (math.hypot(c[0], c[2]) + 1e-6); govde = lambda ad: ad[0] in ('duvar', 'yuz') or ad == 'sabit'; birak = 1.05
    kama = lambda c, ad: govde(ad) and h1(c) - 1.7 < c[1] < h1(c) + 1.2 + 1.5 * max(yan_(c), 0) and yan_(c) > -.35
    def hz(c, o):
        if o == 'ust': return (0, 0, 0), (0, 0, 0)
        yn = a3(*c) - d * (a3(*c) @ d); g = max(yan_(c), 0); return d * (1.2 + (6.5 + 4 * kr(c)) * g) + a3(0, (2.4 + 2 * kr(c, 1)) * g, 0) + yn * a3(.9, 0, .9), wx * (.4 + 1.2 * g + kr(c, 2)) + a3(0, kr(c, 3) * 2, 0)
    son = {}
    def ayr(no, es):  # serbest kaldıktan es saniye sonra
        def f(g, t): z = sn.get('serbest'); return bool(z) and t > z[0] + es and g['ad'] == 'ust' and len(g['p']) > 5
        return f
    sn = dict(sabit=lambda c, ad: govde(ad) and c[1] < h1(c) and not kama(c, ad), obek=lambda c, ad: tek(c) if kama(c, ad) else 'ust', hiz=hz, kir=4.4, gevrek=lambda ad: .5 if ad[0] in ('mercek', 'oda', 'kubbe') else .8 if ad[0] in ('galeri', 'kaide') else 1., bekle=lambda c, ad: 0. if not kama(c, ad) else max(0., (.75 - yan_(c)) * 1.15 + kr(c, 5) * .3),
        mu=.5, muz=.30, uyku=4., kok=420, iri=.05, mil=dict(ad='ust', p=a3(0, hk - .3, 0) - d * .9, eksen=wx, w=.17, k=.66, birak=birak), ayir=[(ayr(0, .05), lambda c: c[1] > 21.4), (ayr(1, .22), lambda c: c[1] > 29.7)]); return sn
def iz_fener(y, tek_=None):
    """beş yöne devrilme, haritanın gerçek yarında ve denizinde. Oyunun kendi zemin kaydırması önceden telafi edilir"""
    from liman_yikim import benzet, telafi, Arazi; from liman_yer import Yer; Yr = Yer(); X, Y_, Z, yo = Yr.fener(); f = Yr.yerel(X, Z, yo, Y_); sah = lambda x, z: np.where(np.hypot(x, z) < 8.3, .3, -99.); A = Arazi(lambda x, z: np.maximum(f(x, z), sah(x, z)), -110., -110., 221, 221, 1.); L = []
    for i, a in enumerate(FY):
        yl = f'{SL}iz_fener_{i}.npz'
        if tek_ is not None and i != tek_: continue
        if tek_ is None and os.path.exists(yl): z = np.load(yl, allow_pickle=True); R = {k: z[k] for k in z.files}; R['olay'] = [tuple(e) for e in R['olay'].tolist()]
        else: R = benzet(y, sen_fener(a, tohum=i), sure=9.5, tohum=11 + i, zemin=A, su=-Y_, hz=24 if i else 20)
        if tek_ is not None: np.savez(yl, **{**R, 'olay': np.array(R['olay'], float).reshape(-1, 5)}); return
        assert R['iz'].shape[1] == len(y.pk), ('fener', i, 'eski iz'); L.append(telafi(R, f))
    y.bilgi.update(yonler=[round(math.radians(a), 4) for a in FY], kutuk=[dict(t='s', x=0, z=0, r=8.3, y0=-13., y1=.3), dict(t='s', x=0, z=0, r=5.2, y0=0., y1=4.), dict(t='s', x=0, z=0, r=3.8, y0=4., y1=13.6)]); return L
OZEL = dict(fener=iz_fener, zincir1=iz_zincir(1), zincir2=iz_zincir(2))  # ad -> f(y[, tek değişke no]) -> iz listesi (yeri bilinen, kendi arazisinde yıkılanlar)
def rihtim_ustu(ad):  # vinç rıhtım kenarında durur: kenarın ötesi deniz (yerel: döşeme 0, su -3,6, dip -11)
    from liman_yikim import Arazi; return Arazi(lambda x, z: np.where(z > -VK, 0., -11.), -40.25, -40.25, 161, 161, .5), -QY
VK = 4.6  # vincin ortasından rıhtım kenarına (m)
def izler(ad, y, tek_=None):
    from liman_yikim import benzet, telafi; L = []; ah = y.bilgi.get('madde') == 'ahsap'
    for i, q in enumerate(SENL[ad](y)):
        yl = f'{SL}iz_{ad}_{i}.npz'
        if tek_ is not None and i != tek_: continue
        if tek_ is None and os.path.exists(yl): z = np.load(yl, allow_pickle=True); R = {k: z[k] for k in z.files}; R['olay'] = [tuple(e) for e in R['olay'].tolist()]
        else:
            A, su = (rihtim_ustu(ad) if ad == 'vinc' else (q.get('zemin') or 0., q.get('su'))); q.setdefault('batar', ad == 'vinc'); R = benzet(y, q, tohum=3 + i, sure=q.get('sure', 8.), zemin=A, su=su, hz=20 if ah or not i else 24)
            if ad == 'vinc': R = telafi(R, A.yuk)
        if tek_ is not None: np.savez(yl, **{**R, 'olay': np.array(R['olay'], float).reshape(-1, 5)}); return
        assert R['iz'].shape[1] == len(y.pk), (ad, i, 'eski iz'); L.append(R); y.bilgi.update(zem0=q['zemin']) if q.get('zemin') else None
    y.bilgi['kutuk'] = Y1.kutuk_sekil(y, L)
    if ad in YIGINL: import yikim; yikim.yigin_ekle(y, L, pay=.62 * YIGINL[ad], enb=max(1.2, min(y.boy_ref * .17, 4.5)), hucre=1.5 if y.boy_ref < 20 else 1.9)
    return L
KUCUK = dict(sandik=520, ag=420, odun=360, fanus=700, bahce=420, kulube=520, sandal=420, basamak=650, istinat=900)  # bu uzaklıktan (m) ötede çizilmez; aynaya ve uzak gölgeye girmez (yama_16-yapi.md; yama yoksa etkisizdir)
def uretl(ad, kirik=True):
    Y = [TURL[ad](d).bitir() for d in (0, 1, 2)]; iz = None; Y[0].bilgi.update(uzak=KUCUK[ad]) if ad in KUCUK else None
    if kirik and not os.environ.get('KIRIKSIZ'): iz = OZEL[ad](Y[0]) if ad in OZEL else izler(ad, Y[0]) if ad in SENL else None
    return yazl(ad, Y, iz)
if __name__ == '__main__':
    import time, traceback
    if sys.argv[1:2] == ['--iz']:  # tek değişkenin benzetimi (kısa süreç): --iz tür no
        ad, no = sys.argv[2], int(sys.argv[3]); t = time.time()
        if ad in OZEL: OZEL[ad](TURL[ad](0).bitir(), no); print(f'   iz {ad} {no}: {time.time() - t:.0f} sn', flush=True)
        elif ad in SENL and no < len(SENL[ad](None)): izler(ad, TURL[ad](0).bitir(), no); print(f'   iz {ad} {no}: {time.time() - t:.0f} sn', flush=True)
        sys.exit()
    for a in ([q for q in sys.argv[1:] if q in TURL] or TURL):
        t = time.time()
        try: uretl(a); print(f'   {time.time() - t:.0f} sn', flush=True)
        except Exception: print('HATA', a, traceback.format_exc()[-900:], flush=True)
