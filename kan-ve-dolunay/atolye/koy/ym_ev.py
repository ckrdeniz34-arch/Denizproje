"""ym_ev: Anadolu ahşap evinin parçaları (pencere, kapı, kırma çatı, eli böğründe, baca...). Duvar çerçevesi: x sağa, z yukarı, dışarısı -y, duvar yüzü y=0."""
from ym_lib import *
AHS, AHS2, KOYU = (1.27, 1.2, 1.12), (1.27, 1.1, .92), (.95, .88, .82)
KIREC, ASI, TOPRAK = (1.24, 1.22, 1.16), (1.22, .86, .60), (1.2, 1.08, .82)   # kireç, aşı boyası (gül kurusu), toprak sarısı
TASR = (1.22, 1.12, .98)
CIVIT, YESIL, KOK, SARI = (.42, .60, .70), (.46, .66, .54), (.74, .30, .22), (.95, .70, .32)  # boyalı doğrama ('bez' katmanı üstüne)
HUC = [(.25, .167), (.333, .917), (.667, .25), (.333, .083), (.583, .833), (.083, 0.0)]  # cam dokusunda düz bir elmasın ortası
def cam(s, x, z, w, h, y=-.015, isik=0.0, renk=(1, 1, 1), huc=0, nx=1, nz=1, f=None, lod='h', sar=.024):
    """tek cam yüzü. f(u, v) -> ışık çarpanı (u: -1..1, v: 0..1)"""
    cu, cv = HUC[huc % len(HUC)]; k = sar / max(w, h) * 1.3; P, U, I = [], [], []
    xs, zs = np.linspace(-w / 2, w / 2, nx + 1), np.linspace(0, h, nz + 1)
    for i in range(nx):
        for j in range(nz):
            q = [(xs[i], zs[j]), (xs[i + 1], zs[j]), (xs[i + 1], zs[j + 1]), (xs[i], zs[j + 1])]
            for t in ((0, 1, 2), (0, 2, 3)):
                P.append([(x + q[a][0], y, z + q[a][1]) for a in t]); U.append([(cu + q[a][0] * k, cv - (q[a][1] - h / 2) * k) for a in t]); I.append([isik * (f(q[a][0] / w * 2, q[a][1] / h) if f else 1.0) for a in t])
    s.ekle(P, 'cam', uv=U, isik=A(I).ravel(), renk=renk, lod=lod)
def perdeli(s, x, z, w, h, y=-.02, isik=1.0, n=8, huc=1, aralik=.16, lod='h'):
    """ışıklı pencere: iki yana çekilmiş kıvrımlı perde, ortasında ince aralık. Aralık yukarıda daralır"""
    cu, cv = HUC[huc % len(HUC)]; k = .026 / max(w, h) * 1.3; P, U, I = [], [], []; uz = lambda px, pz: (cu + px * k, cv - (pz - h / 2) * k); al, us = aralik * w / 2, aralik * w * .22
    def d(q, i): # q: 4 köşe (x,z), i: 4 ışık
        for t in ((0, 1, 2), (0, 2, 3)): P.append([(x + q[a][0], y, z + q[a][1]) for a in t]); U.append([uz(*q[a]) for a in t]); I.append([isik * i[a] for a in t])
    for sg in (-1, 1):
        m = n // 2; e0 = np.linspace(al, w / 2, m + 1); e1 = np.linspace(us, w / 2, m + 1)
        for j in range(m):
            q = [(sg * e0[j], 0), (sg * e0[j + 1], 0), (sg * e1[j + 1], h), (sg * e1[j], h)]; a, b = (.40, .62) if j % 2 else (.66, .42); L = [a * 1.0, b * 1.0, b * .62, a * .62]
            if sg < 0: q = [q[1], q[0], q[3], q[2]]; L = [L[1], L[0], L[3], L[2]]
            d(q, L)
    d([(-al, 0), (al, 0), (us, h), (-us, h)], [1, 1, .9, .9]); s.ekle(P, 'cam', uv=U, isik=A(I).ravel(), renk=(.34, .30, .26), lod=lod)
def pencere(s, x, z, w=.78, h=1.45, isik=0, kep='acik', boya=CIVIT, dog=AHS, kay=0, kaf=False, ince=False, denizlik=True, sade=False):
    """isik 0: kör cam (yeri ek.pencere'ye yazılır, oyunda ışıklı cam konabilir), 1: hep yanan perdeli pencere. kep: acik | kapali | yari | None"""
    if kep == 'kapali':
        for sg in (-1, 1): s.kutu(x + (sg - 1) * w / 4 + (0 if sg < 0 else 0), x + (sg - 1) * w / 4 + w / 2, -.05, 0, z, z + h, 'bez', yuz='y', renk=A(boya) * (1 if sg < 0 else .92), lod='h')
        s.cita(x, z, x, z + h, .035, .062, k='kiris', renk=KOYU, lod='0'); [s.cita(x - w / 2 + .03, z + h * t, x + w / 2 - .03, z + h * t, .07, .068, k='bez', renk=A(boya) * .8, lod='0') for t in (.2, .8)]
    else:
        if isik: perdeli(s, x, z, w, h, isik=isik, huc=kay); s.isikla(x, -.55, z + h * .5, 2.3 if w > .7 else 1.7, .32, 'a')
        else: cam(s, x, z, w, h, renk=(.26, .36, .62), huc=0); p = s.M @ A([x, -.032, z + h / 2, 1]); s.ek.setdefault('pencere', []).append([round(float(p[0]), 3), round(float(p[2]), 3), round(float(-p[1]), 3), round(math.atan2(-s.M[0, 1], s.M[1, 1]), 3), round(h / 1.45, 3)])
        s.cita(x, z, x, z + h, .055, .055, k='bez', renk=dog, lod='0', yalin=True)
        for t in ((.36, .70) if not ince else (.5,)): s.cita(x - w / 2, z + h * t, x + w / 2, z + h * t, .05, .05, k='bez', renk=dog, lod='0', yalin=True)
        if kaf: # kafes: çapraz ince çıtalar
            for i in range(-1, 4): a = x - w / 2 + i * w / 3; [s.cita(*q, .035, .075, k='bez', renk=A(dog) * .8, lod='0', yalin=True) for q in (_kirp(a, z, a + h * .5, z + h * .5, x - w / 2, x + w / 2), _kirp(a + w / 3, z, a + w / 3 - h * .5, z + h * .5, x - w / 2, x + w / 2)) if q]
    e = .09
    s.cita(x - w / 2 - e / 2, z, x - w / 2 - e / 2, z + h, e, .095, k='bez', renk=dog, lod='0'); s.cita(x + w / 2 + e / 2, z, x + w / 2 + e / 2, z + h, e, .095, k='bez', renk=dog, lod='0'); s.kutu(x - w / 2 - e - .05, x + w / 2 + e + .05, -.13, 0, z + h, z + h + .13, 'bez', yuz='xXyzZ', renk=dog, lod='0')
    if denizlik: s.kutu(x - w / 2 - e - .07, x + w / 2 + e + .07, -.17, 0, z - .08, z, 'bez', yuz='xXyzZ', renk=dog, lod='0')
    s.dort((x - w / 2 - e, -.012, z - .06), (x + w / 2 + e, -.012, z - .06), (x + w / 2 + e, -.012, z + h + .1), (x - w / 2 - e, -.012, z + h + .1), 'bez', renk=A(dog) * .85, lod='1')
    if kep in ('acik', 'yari'):
        for sg in (-1, 1):
            if kep == 'yari' and sg > 0: continue
            with s.yer(x + sg * (w / 2 + e), -.05, z, don=sg * 9): # menteşe, biraz aralık durur
                a, b = (0, w * .52) if sg > 0 else (-w * .52, 0); s.kutu(a, b, -.045, 0, .02, h - .02, 'bez', yuz='xXy', renk=boya, lod='0'); [s.dort((a + .05, -.05, h * t - .05), (b - .05, -.05, h * t - .05), (b - .05, -.05, h * t + .05), (a + .05, -.05, h * t + .05), 'bez', renk=A(boya) * .72, lod='0') for t in (.18, .82)]
def _kirp(x0, z0, x1, z1, a, b):
    """doğruyu a<x<b içine kırp"""
    if abs(x1 - x0) < 1e-9: return (x0, z0, x1, z1) if a <= x0 <= b else None
    t0, t1 = sorted(((a - x0) / (x1 - x0), (b - x0) / (x1 - x0))); t0, t1 = max(t0, 0), min(t1, 1); return None if t1 - t0 < .08 else (x0 + (x1 - x0) * t0, z0 + (z1 - z0) * t0, x0 + (x1 - x0) * t1, z0 + (z1 - z0) * t1)
def kir_duvar(ust=1.0, alt=.62, zk=1.6, r=(1, 1, 1), yesil=.10):
    """tabana doğru koyulaşan, hafif yosunlu duvar rengi"""
    r = A(r, float)
    def f(V): t = np.clip(V[:, 2] / zk, 0, 1)[:, None]; t = t * t * (3 - 2 * t); g = np.sin(V[:, 0:1] * 1.7 + V[:, 1:2] * 2.3) * .035 + np.sin(V[:, 0:1] * .6 - V[:, 2:3] * 1.1) * .035; k = alt + (ust - alt) * t + g; return r * k * (1 - (1 - t) * A([yesil, 0, yesil]))
    return f
def panel(s, x0, x1, z0, z1, k='siva', renk=KIREC, bol=2.3, y=0.0, lod='h', oyna=.07):
    """tek sıva/tahta alanı: her panel biraz başka tonda"""
    t = 1 + s.r.uniform(-oyna, oyna * .4); kay = None
    if k == 'siva' and lod != '1': m = ((z0 + z1) / 2 / 3.0) % 1; kay = (s.r.random(), ((.37 + s.r.uniform(-.05, .05)) if s.r.random() < .65 else s.r.random()) - m) # dökük sıva lekeleri aynı hizaya gelmesin
    s.dort((x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1), k, bol=bol, renk=lambda V: (A(renk) * t)[None] * (.90 + .10 * np.clip((V[:, 2:3] - 2.6) / 2.5, 0, 1)), lod=lod, kay=kay)
def ahsap_yuz(s, W, z0, z1, dik=(), kus=(), cap=(), renk=KIREC, k='siva', en=.21, cik=.07, ahs=AHS, kose=True, bol=2.2):
    """hımış duvar yüzü: sıva + ahşap iskelet. dik: dikme x'leri, kus: (x0, z, x1) kuşaklar, cap: (x0,z0,x1,z1) payandalar"""
    xs = sorted([-W / 2, W / 2] + [d for d in dik]); [panel(s, a, b, z0, z1, k, renk, bol, lod='0') for a, b in zip(xs[:-1], xs[1:]) if b - a > .05]; panel(s, -W / 2, W / 2, z0, z1, k, renk, 2.6, lod='1', oyna=0)
    for z, e in ((z0 + en * .55, en * 1.1), (z1 - en * .5, en)): s.cita(-W / 2, z, W / 2, z, e, cik, renk=ahs, lod='0'); s.dort((-W / 2, -cik * .6, z - e / 2), (W / 2, -cik * .6, z - e / 2), (W / 2, -cik * .6, z + e / 2), (-W / 2, -cik * .6, z + e / 2), 'kiris', renk=ahs, lod='1')
    for d in dik: s.cita(d, z0 + en, d, z1 - en, en * .85, cik * .9, renk=ahs, lod='0')
    for a, z, b in kus: s.cita(a, z, b, z, en * .75, cik * .8, renk=ahs, lod='0')
    for q in cap: s.cita(*q, en * .72, cik * .72, renk=ahs, lod='0')
    if kose:
        for sg in (-1, 1): s.kutu(sg * W / 2 - (en * 1.15 if sg > 0 else 0), sg * W / 2 + (0 if sg > 0 else en * 1.15), -cik * 1.15, 0, z0, z1, 'kiris', yuz='xXy', boy=(0, 0, 1), renk=ahs, lod='h', kay=tuple(s.r.random(2)))
def bogrune(s, x, y0, y1, z0, z1, en=.16, renk=AHS, lod='0'):
    """eli böğründe: cumbayı taşıyan kavisli payanda. y0 duvar yüzü, y1 (daha küçük) çıkmanın ucu"""
    n = 5; t = np.linspace(0, 1, n); d = .17; dis = [(y0 + (y1 - y0) * a, z0 + (z1 - z0) * (a ** 1.7 * .85 + a * .15)) for a in t]; ic = [(y0 + (y1 - y0) * a, z0 + (z1 - z0) * (a ** 1.7 * .85 + a * .15) + d + .10 * math.sin(a * math.pi)) for a in t]
    with s.yer(x, 0, 0, don=90): # yerel x = model y
        poly = [(p[0], min(p[1], z1)) for p in dis] + [(p[0], min(p[1], z1)) for p in ic[::-1]]; poly = [q for i, q in enumerate(poly) if i == 0 or math.dist(q, poly[i - 1]) > 1e-3]; s.cek(poly, -en / 2, en / 2, 'kiris', arka=True, boy=(1, 0, 1), renk=renk, lod=lod)
def kirma_cati(s, x0, x1, y0, y1, z, e1=.40, e2=.56, kir=1.3, duvar=None, renk=(1.1, 1.0, .95), kal=.16, bol=2.3, mahya=True, disli=True, mertek=.85, carp=3, tepe=None, alt=True, yanlar='onsa'):
    """kırma çatı: saçağa yakın yatık (e1), yukarıda dik (e2). x0..y1 saçak dış kenarı, z saçak üst kotu. duvar: (x0,x1,y0,y1) iç duvar çizgisi (saçak altı için). Döner: f(içeri mesafe) -> yükseklik, mahya kotu"""
    W, D = x1 - x0, y1 - y0; h = min(W, D) / 2 if tepe is None else tepe; f = lambda t: z + (e1 * t if t < kir else e1 * kir + e2 * (t - kir)); hal = [0, min(kir, h)] + ([h] if h > kir + .05 else []); R = lambda t: (x0 + t, x1 - t, y0 + t, y1 - t)
    kk = lambda V: A(renk)[None] * (.86 + .22 * np.clip((V[:, 2:3] - z) / 1.8, 0, 1) + .05 * np.sin(V[:, 0:1] * 2.1 + V[:, 1:2] * 1.3))
    for a, b in zip(hal[:-1], hal[1:]):
        A0, A1, B0, B1 = R(a); C0, C1, E0, E1 = R(b); za, zb = f(a), f(b)
        for q in (((A0, B0, za), (A1, B0, za), (C1, E0, zb), (C0, E0, zb)), ((A1, B0, za), (A1, B1, za), (C1, E1, zb), (C1, E0, zb)), ((A1, B1, za), (A0, B1, za), (C0, E1, zb), (C1, E1, zb)), ((A0, B1, za), (A0, B0, za), (C0, E0, zb), (C0, E1, zb))): s.dort(*q, 'kiremit', bol=bol, renk=kk)
    A0, A1, B0, B1 = R(0); kn = [(A0, B0), (A1, B0), (A1, B1), (A0, B1)]
    for i in range(4): # alın tahtası ve saçak altı
        a, b = kn[i], kn[(i + 1) % 4]; s.dort((*a, z - kal), (*b, z - kal), (*b, z), (*a, z), 'kiris', renk=AHS2, boy=(b[0] - a[0], b[1] - a[1], 0))
        if alt and duvar: d = [(duvar[0], duvar[2]), (duvar[1], duvar[2]), (duvar[1], duvar[3]), (duvar[0], duvar[3])]; p, q = d[i], d[(i + 1) % 4]; s.dort((*p, z - kal + .05), (*q, z - kal + .05), (*b, z - kal), (*a, z - kal), 'tahta', renk=(1.2, 1.1, 1.0), bol=3)
        L = math.dist(a, b); u = A([b[0] - a[0], b[1] - a[1], 0]) / L; n = A([u[1], -u[0], 0])
        if disli: # kiremit uçları: saçak kenarında diş diş
            m = max(6, round(L / .27)); w = L / m; P = []
            for j in range(m): p0 = A([*a, z]) + u * (j * w + .015) + n * .03; P += [[p0 + A([0, 0, .035]), p0 + u * w * .5 - A([0, 0, .115]), p0 + u * (w - .03) + A([0, 0, .035])]]
            s.ekle(P, 'kiremit', renk=A(renk) * 1.12, lod='0')
        if mertek and duvar:
            m = max(2, round(L / mertek)); d = [(duvar[0], duvar[2]), (duvar[1], duvar[2]), (duvar[1], duvar[3]), (duvar[0], duvar[3])][i]; g = abs((A([*a, 0]) - A([*d, 0])) @ n)
            for j in range(m): p = A([*a, 0]) + u * L * (j + .5) / m; q0 = p - n * .06; q1 = p - n * (g + .02); s.kiris((*q0[:2], z - kal - .05), (*q1[:2], z - kal - .02), .11, .13, yan='acd', uc=False, renk=AHS2, lod='0')
    if mahya:
        t = h; C0, C1, E0, E1 = R(t); tp = [(C0, E0), (C1, E0), (C1, E1), (C0, E1)]; M1 = R(min(kir, h)); mk = [(M1[0], M1[2]), (M1[1], M1[2]), (M1[1], M1[3]), (M1[0], M1[3])]
        for i in range(4): s.boru([(*kn[i], z + .02), (*mk[i], f(min(kir, h)) + .03), (*tp[i], f(t) + .03)], [.13, .12, .13], 5, 'kiremit', kapak=(True, False), renk=A(renk) * 1.05, lod='0')
        if tepe is None and max(C1 - C0, E1 - E0) > .1: s.boru([(tp[0][0] - .1, tp[0][1], f(t) + .05), ((tp[0][0] + tp[2][0]) / 2, (tp[0][1] + tp[2][1]) / 2, f(t) + .02), (tp[2][0] + .1, tp[2][1], f(t) + .05)], [.17, .15, .17], 6, 'kiremit', renk=A(renk) * 1.05, lod='h')
    if carp:
        tt = np.linspace(0, h, carp + 1)
        for a, b in zip(tt[:-1], tt[1:]):
            m = (a + b) / 2; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            for ax, ay, en, don in ((cx, y0 + m, W - 2 * m, 0), (cx, y1 - m, W - 2 * m, 180), (x1 - m, cy, D - 2 * m, 90), (x0 + m, cy, D - 2 * m, -90)):
                if en > .2: s.carp_rampa(ax, ay, en, b - a, z - .45, f(a), f(b), don)
        for a, b in zip(hal[:-1], hal[1:]): # mahya hatları: köşeden sırta çapraz şeritler (halka köşelerinde delik kalmasın)
            for (kx, ky), yn in (((x0, y0), 45 + 270), ((x1, y0), 45), ((x1, y1), 135), ((x0, y1), 225)):
                sx, sy = (1 if kx == x0 else -1), (1 if ky == y0 else -1); m = (a + b) / 2; s.carp_rampa(kx + sx * m, ky + sy * m, 1.35, (b - a) * 1.4142, z - .45, f(a) - .05, f(b) - .05, yn)
    return f, f(h)
def baca(s, x, y, z0, z1, en=.72, renk=KIREC, k='siva', carp=True):
    """kiremit külahlı baca"""
    e = en / 2; s.kutu(x - e, x + e, y - e, y + e, z0, z1, k, yuz='xXyY', bol=1.6, renk=renk); s.kutu(x - e - .09, x + e + .09, y - e - .09, y + e + .09, z1 - .02, z1 + .13, 'tas', renk=TASR); b = e + .02
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)): s.kutu(x + sx * b - .08, x + sx * b + .08, y + sy * b - .08, y + sy * b + .08, z1 + .13, z1 + .42, 'tas', yuz='xXyY', renk=TASR, lod='0')
    s.kutu(x - e + .05, x + e - .05, y - e + .05, y + e - .05, z1 + .13, z1 + .42, 'demir', yuz='xXyY', renk=(.8, .7, .6)); c = e + .22; tp = (x, y, z1 + .80); q = [(x - c, y - c, z1 + .40), (x + c, y - c, z1 + .40), (x + c, y + c, z1 + .40), (x - c, y + c, z1 + .40)]
    s.ekle([[q[i], q[(i + 1) % 4], tp] for i in range(4)], 'kiremit', renk=(1.1, 1, .95)); s.dort(*q[::-1], 'tahta'); p = s.nokta(x, y, z1 + .6); s.ek.setdefault('baca', []).append([round(float(p[0]), 2), round(float(p[2]), 2), round(float(-p[1]), 2)])
    if carp: s.carp_kutu(x, y, en, en, z0, z1 + .55)
def fener(s, x, y, z, boy=.52, kol=None, renk='sahip', lod='h'):
    """asılı ev feneri: demir kafes, sütlü cam (sahibin renginde yanar). z: alt uç. kol: askının bağlandığı yükseklik. Yeri ek.isik'e yazılır"""
    r = boy * .27; g = lambda zz, rr: [(x + rr * math.cos(a), y + rr * math.sin(a), zz) for a in np.arange(6) / 6 * 2 * math.pi]
    s.cevir([(r * .72, z + .04), (r, z + boy * .62)], 6, 'mermer' if renk == 'sahip' else 'cam', (x, y, 0), duz=True, isik=1.0, renk=(1.1, 1.1, 1.1), lod=lod, uvo=None if renk == 'sahip' else 9)
    s.cevir([(r * .3, z - .02), (r * .86, z + .05)], 6, 'demir', (x, y, 0), duz=True, alt=True, lod='0'); s.cevir([(r * 1.32, z + boy * .60), (r * 1.1, z + boy * .72), (.02, z + boy)], 6, 'demir', (x, y, 0), duz=True, alt=True, renk=(1.2, 1.2, 1.2), lod=lod)
    for a in np.arange(6) / 6 * 2 * math.pi: s.kiris((x + r * .76 * math.cos(a), y + r * .76 * math.sin(a), z + .03), (x + r * 1.04 * math.cos(a), y + r * 1.04 * math.sin(a), z + boy * .62), .03, .03, (math.cos(a), math.sin(a), 0), 'demir', uc=False, yan='bcd', lod='0')
    if kol: s.kiris((x, y, z + boy * .95), (x, y, kol), .03, .03, (1, 0, 0), 'demir', uc=False, lod='0')
    s.isikla(x, y, z + boy * .35, 4.6, .85, 's') if renk == 'sahip' else None; p = s.nokta(x, y, z + boy * .35); s.ek.setdefault('isik', []).append([round(float(p[0]), 2), round(float(p[2]), 2), round(float(-p[1]), 2)])
def kapi(s, x, w=1.5, h=2.25, derin=.32, kemer=True, renk=KOK, isik=1.0, cerceve=TASR, tur='s'):
    """duvar yüzünde iki kanatlı ahşap kapı, taş söve, üstünde ışıklı yarım daire pencere. Duvarda delik yok: kapı öne çıkan söveyle derinleşir"""
    s.grup = ('kapi', tur); r = w / 2; e = .26; n = 8; a = np.linspace(0, math.pi, n + 1); ic = [(x + r * math.cos(t), h + r * .62 * math.sin(t)) for t in a]; dis = [(x + (r + e) * math.cos(t), h + (r * .62 + e) * math.sin(t)) for t in a]
    for sg in (-1, 1): # söve taşları
        for j, (z0, z1) in enumerate(((0, h * .36), (h * .36, h * .68), (h * .68, h))): g = e + (.06 if j % 2 else 0); s.kutu(x + sg * r - (0 if sg > 0 else g), x + sg * r + (g if sg > 0 else 0), -derin, 0, z0, z1, 'blok', yuz='xXyZ', renk=A(cerceve) * (1.06 if j % 2 else .96))
    P = [];
    for i in range(n): p, q, u, v = ic[i], ic[i + 1], dis[i + 1], dis[i]; s.dort((v[0], -derin, v[1]), (u[0], -derin, u[1]), (q[0], -derin, q[1]), (p[0], -derin, p[1]), 'blok', renk=A(cerceve) * (1.06 if i % 2 else .94)); s.dort((p[0], -derin, p[1]), (q[0], -derin, q[1]), (q[0], 0, q[1]), (p[0], 0, p[1]), 'blok', renk=A(cerceve) * .8); s.dort((v[0], 0, v[1]), (u[0], 0, u[1]), (u[0], -derin, u[1]), (v[0], -derin, v[1]), 'blok', renk=cerceve)
    s.cek([(x - r, h)] + ic[::-1][1:], -.03, 0, 'bez', yan=False, renk=A(renk) * .5, lod='h')
    cu, cv = HUC[0]; F = kulak([(q[0], q[1]) for q in ic]); s.ekle([[(ic[t][0], -.05, ic[t][1]) for t in f] for f in F], 'cam', uv=[[(cu + (ic[t][0] - x) * .02, cv - (ic[t][1] - h) * .02) for t in f] for f in F], isik=isik)
    for t in a[2:-1:2]: s.cita(x, h, x + r * math.cos(t), h + r * .62 * math.sin(t), .05, .08, k='kiris', renk=AHS2, lod='0')
    s.cita(x - r, h, x + r, h, .12, .12, renk=AHS2, lod='h')
    for sg in (-1, 1):
        c = x + sg * w / 4; s.dort((c - w / 4 + .01, -.05, 0), (c + w / 4 - .01, -.05, 0), (c + w / 4 - .01, -.05, h - .05), (c - w / 4 + .01, -.05, h - .05), 'bez', nv=3, renk=A(renk) * (1 if sg > 0 else .9))
        for z0, z1 in ((.18, h * .46), (h * .54, h - .22)): s.kutu(c - w / 4 + .12, c + w / 4 - .12, -.085, -.05, z0, z1, 'bez', yuz='xXyzZ', renk=A(renk) * 1.12, lod='0')
        s.kutu(x + sg * .10 - .03, x + sg * .10 + .03, -.13, -.05, h * .46, h * .54, 'demir', renk=(1.2, 1.1, .9), lod='0')
    s.cita(x, .05, x, h, .05, .07, renk=KOYU, lod='0')
    s.grup = None
    if isik > .2: s.isikla(x, -derin - .35, h + .3, 2.2, .34, 'a')
