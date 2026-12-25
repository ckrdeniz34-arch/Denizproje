"""Araçların modelleri: balista, Ejder Kıran, mancınık, kayık, gemi, araba, kafes, fıçı, kaya, mermiler. (Yumurta: yumurta.py)
PY makineler.py <tür>[,<tür>] -> EJ/arac_<tür>.npz + önizleme;  PY makineler.py topla -> veri/arac.kkv
Parça adı 'grup.parca': grup oyunda birlikte hareket eder (js/26-arac.js kurar), parça kırılınca ayrı uçar. Köken: tabanın ortası, ön -Z."""
from usta import *
S1 = (1, -1); yanad = lambda s: 'r' if s > 0 else 'l'
# ================================================================ BALİSTA
def balista_ust(U, on='', y=1.42, kucuk=False):
    """eğim ekseni üstündeki kısım: gövde, burulma çerçevesi, kollar, ip, kızak, çıkrık, cıvata. on: grup adı öneki; y: mil yüksekliği"""
    G, F, C = on + 'govde.on', on + 'govde.ar', on + 'govde.cer'; h = y + .12; zc = -1.25
    U.kiris((0, h, -1.85), (0, h, 1.80), .25, .22, 'mese', G, kirik=(.52, F)); [U.kiris((s * .075, h + .13, -1.80), (s * .075, h + .13, 1.45), .05, .05, 'acik', G, bol=2) for s in S1]; U.kusak((0, h, -.35), (0, 0, 1), .25, .22, .09, .014, G); U.kusak((0, h, .75), (0, 0, 1), .25, .22, .08, .014, F); U.kusak((0, h, 1.72), (0, 0, 1), .25, .22, .07, .014, F); U.cevir([(.05, -.42), (.05, .42)], (0, y, 0), (1, 0, 0), 'demir', F, DEMIR, 8)
    # çerçeve: üst ve alt kiriş, iki burulma halatı, demir levhalar
    for k in S1: U.kiris((-.86, h + k * .40, zc), (.86, h + k * .40, zc), .22, .13, 'mese', C); U.kiris((-.80, h + k * .475, zc), (.80, h + k * .475, zc), .16, .025, 'kara', C, DEMIR, bol=1)
    for s in S1:
        for q in (.24, .82): U.kiris((s * q, h - .34, zc), (s * q, h + .34, zc), .16, .09, 'koyu', C, yukari=(1, 0, 0))
        U.boru([(s * .54, h - .50, zc), (s * .54, h + .50, zc)], .105, 'halat', C, HALAT, 8, False); [U.cevir([(.06, .0), (.15, .0), (.15, .05), (.06, .07)], (s * .54, h + k * .47, zc), (0, k, 0), 'demir', C, DEMIR, 10) for k in S1]; [U.kiris((s * .54 - .17, h + k * .545, zc), (s * .54 + .17, h + k * .545, zc), .035, .035, 'demir', C, DEMIR, bol=1) for k in S1]
        U.levha((s * .66, h, zc - .125), (0, 0, -1), (0, 1, 0), .34, .50, .018, 'kara', C); U.kiris((s * .74, h - .36, zc + .08), (s * .12, h - .02, -.10), .09, .07, 'koyu', C, bol=1)
        # kol: içte kalın, dışta ince; dış yarısı ayrı kemik (gerilince esner)
        g, g2 = on + 'kol_' + yanad(s) + '.a', on + 'kol2_' + yanad(s) + '.a'; a = np.array([s * .54, h, zc]); d = A3(s, 0, 0); T = np.array([0, .22, .5, .75, 1.]); P = a + d * (T * 1.22)[:, None]; U.boru(P, [.075, .078, .066, .052, .034], 'acik', g, TAHTA, 8, par2=g2, w2=np.clip((T - .35) / .5, 0, 1), yassi=1.15, yukari=(0, 1, 0)); U.kiris(a - d * .16, a + d * .02, .10, .10, 'koyu', g); [U.cevir([(r + .004, -.03), (r + .012, -.03), (r + .012, .03), (r + .004, .03)], a + d * t * 1.22, d, 'kara', g if t < .5 else g2, DEMIR, 8) for t, r in ((.16, .078), (.48, .068), (.80, .050))]; U.boru([a + d * 1.20 + [0, -.05, 0], a + d * 1.25, a + d * 1.20 + [0, .05, 0]], .016, 'demir', g2, DEMIR, 5, False)
        # kiriş: uçtan kızağa. İki ucu ayrı kemiklerde (ip_l, ip_o, ip_r): yalnız yer değiştirir
        U.boru([a + d * 1.22, (0, h + .165, zc - .3)], .015, 'krem', on + 'ip_' + yanad(s) + '.a', HALAT, 4, False, par2=on + 'ip_o.a', w2=[0., 1.])
    K = on + 'kizak.a'; U.kiris((0, h + .15, zc - .30), (0, h + .15, zc + .10), .095, .07, 'koyu', K, bol=1); U.kiris((0, h + .215, zc - .20), (0, h + .215, zc - .02), .06, .07, 'demir', K, DEMIR, bol=1); U.boru([(0, h + .24, zc - .05), (0, h + .33, zc + .08)], .014, 'demir', K, DEMIR, 5)
    # çıkrık: kazan, iki yanında dört kollu tekerlek
    W = on + 'cikrik.a'; cz = (0, h + .02, 1.52); U.cevir([(.075, -.36), (.075, .36)], cz, (1, 0, 0), 'mese', W, n=10); U.cevir([(.10, -.10), (.10, .10)], cz, (1, 0, 0), 'halat', W, HALAT, 10)
    for s in S1:
        for i in range(4 if U.d < 2 else 2): q = i * math.pi / 2 + .4; w = A3(0, math.cos(q), math.sin(q)); U.boru([np.array(cz) + [s * .40, 0, 0], np.array(cz) + [s * .40, 0, 0] + w * .44], [.026, .018], 'acik', W, TAHTA, 6)
        U.cevir([(.05, -.03), (.07, -.03), (.07, .03), (.05, .03)], np.array(cz) + [s * .40, 0, 0], (1, 0, 0), 'demir', W, DEMIR, 8); U.kiris((s * .17, h - .02, 1.52), (s * .17, h + .16, 1.52), .05, .16, 'koyu', F, yukari=(0, 0, 1), bol=1)
    civata(U, on + 'civata.a', (0, h + .185, zc - .32), 1.95)
def civata(U, par, geri, boy, kalin=1.0, r=.034):
    """balista oku: geri = kirişe oturan ucu, -Z'ye uzanır; demir temren, üç tahta kanat"""
    g = np.asarray(geri, float); d = A3(0, 0, -1); U.boru([g, g + d * boy * .45, g + d * (boy - .30)], np.array([.026, r, r * .9]) * kalin, 'acik', par, TAHTA, 6); u = g + d * boy; b = g + d * (boy - .36)
    U.cevir([(.0, .36), (.022, .30), (.070, .13), (.030, .05), (.040, .0), (.038, -.10)] if U.d < 2 else [(.0, .36), (.070, .13), (.036, -.10)], b, d, 'celik', par, DEMIR, 4 if U.d == 0 else 4, keskin=20)
    for i in range(3): q = i * 2.0944 + math.pi / 2; w = A3(math.cos(q), math.sin(q), 0); v = np.array([g + d * .04 + w * .025, g + d * .02 + w * .105 * kalin, g + d * .26 + w * .10 * kalin, g + d * .42 + w * .03]); n = np.tile(np.cross(d, w), (4, 1)); U.koy(v, [(0, 1, 2), (0, 2, 3)], n, v[:, [2, 1]], BEZ, 'kizil' if i == 0 else 'krem', par)
def balista(U, on='', y=1.42, tas=True):
    T, D = on + 'taban.', on + 'doner.'
    if tas:
        U.cevir([(1.22, 0), (1.22, .15), (1.16, .19)], (0, 0, 0), (0, 1, 0), 'koyu', T + 'a', KALAS, 24, n2=10); U.disk((0, .19, 0), (0, 1, 0), 1.16, 'gri', T + 'a', KALAS, 24); U.cevir([(1.225, .03), (1.245, .03), (1.245, .11), (1.225, .11)], (0, 0, 0), (0, 1, 0), 'kara', T + 'a', DEMIR, 24, n2=10); U.cevir([(.80, .19), (.80, .215), (.70, .215), (.70, .19)], (0, 0, 0), (0, 1, 0), 'demir', T + 'b', DEMIR, 20, n2=8)
    U.kiris((0, .30, -1.15), (0, .30, 1.35), .20, .16, 'mese', D + 'a'); U.kiris((-.72, .29, .05), (.72, .29, .05), .18, .15, 'mese', D + 'b'); [U.kusak((0, .30, z), (0, 0, 1), .20, .16, .07, .012, D + 'a') for z in (-.95, 1.15)]
    for s in S1:
        C = D + 'c' + yanad(s); U.kiris((s * .27, .28, .0), (s * .27, y + .16, .0), .13, .20, 'mese', C, yukari=(0, 0, 1)); U.kiris((s * .27, .36, -.85), (s * .27, y - .22, -.06), .09, .10, 'koyu', C, bol=1); U.kiris((s * .27, .36, .85), (s * .27, y - .22, .06), .09, .10, 'koyu', C, bol=1); U.levha((s * .345, y, 0), (s, 0, 0), (0, 1, 0), .24, .30, .016, 'kara', C); U.cevir([(.0, .05), (.055, .045), (.06, 0)], (s * .355, y, 0), (s, 0, 0), 'demir', C, DEMIR, 8)
    # ön siper: eğik kalas kalkan, deniz yeşili, taçlı
    K = D + 'siper'; n = birim(A3(0, .42, -1)); o = A3(0, .82, -1.22); yk_ = birim(np.cross(A3(1, 0, 0), n)); yk_ = yk_ if yk_[1] > 0 else -yk_
    for i in range(6): x = (i - 2.5) * .262; U.kiris(o + [x, 0, 0] - yk_ * .50, o + [x, 0, 0] + yk_ * (.52 - .02 * abs(i - 2.5)), .25, .05, [.30, 1.5, 1.95] if i % 2 else [.24, 1.15, 1.5], K, TAHTA, yukari=n, bol=1, pah=.012)
    [U.kiris(o + yk_ * k + n * .035 - [.80, 0, 0], o + yk_ * k + n * .035 + [.80, 0, 0], .08, .018, 'kara', K, DEMIR, yukari=n, bol=1) for k in (-.34, .36)]; [U.kiris((s * .55, .34, -.55), o + [s * .55, .1, .03], .07, .07, 'koyu', K, bol=1) for s in S1]; U.bez(lambda u, v: o + n * .034 + yk_ * ((.5 - v) * .62)[..., None] + A3(1, 0, 0) * ((u - .5) * .74)[..., None], 2, 2, 'deniz', K, uvf=lambda u, v: np.stack([8 + (u - .5) * .74, 28 + (v - .5) * .62], 1)); balista_ust(U, on, y)
# ================================================================ TEKNE GÖVDESİ
class Tekne:
    """L boy, B en; s0 bordanın orta yüksekliği, s1 baş/kıç kalkıklığı; k0 karina derinliği. t: 0 baş .. 1 kıç; g: 0 omurga .. 1 küpeşte"""
    def __init__(s, L, B, s0, s1, k0, k1, p=2.4, q=.8, kus=3., kic=0., dol=.78): s.L, s.B, s.s0, s.s1, s.k0, s.k1, s.p, s.q, s.kus, s.kic, s.dol = L, B, s0, s1, k0, k1, p, q, kus, kic, dol
    def b(s, t): t = np.asarray(t, float); u = 2 * t - 1; w = np.maximum(1 - abs(u) ** s.p, 0) ** s.q; return s.B / 2 * np.where((u > 0) & (s.kic > 0), np.maximum(w, s.kic * ss(0, .6, u)), w)
    def kup(s, t): u = abs(2 * np.asarray(t, float) - 1); return s.s0 + s.s1 * u ** s.kus
    def kar(s, t): u = abs(2 * np.asarray(t, float) - 1); return -s.k0 + (s.k0 + s.k1) * u ** 4.5
    def z(s, t): return -s.L / 2 + s.L * np.asarray(t, float)
    def nok(s, t, g, ic=0.): f = np.asarray(g, float) * math.pi / 2; b, k, u = s.b(t) - ic, s.kar(t) + ic, s.kup(t); return np.stack(np.broadcast_arrays(np.maximum(b, .02) * np.sin(f) ** s.dol, k + (u - k) * (1 - np.cos(f)) ** .92, s.z(t)), -1)
    def en(s, t, y): """verilen yükseklikte bordanın iç yarı eni"""; k, u = s.kar(t), s.kup(t); f = np.arccos(np.clip(1 - np.clip((y - k) / (u - k), 0, 1) ** (1 / .92), -1, 1)); return s.b(t) * np.sin(f) ** s.dol
def govde_kur(U, T, kir, on='govde.', dis='mese', ic='koyu', sira=(27, 9), kusaklar=(1.0,), kalin=.09, ic_dip=.0, tohum=3):
    """kir: [(t sınırı, ad)] baştan kıça parça adları ({y} yan eki alır). dış ve iç kabuk, küpeşte, omurga, postalar"""
    R = np.random.default_rng(tohum); nt, ng = [(sira[0], sira[1]), (sira[0] * 3 // 5, max(4, sira[1] * 2 // 3)), (max(7, sira[0] // 3), 4)][U.d]; t = np.linspace(0, 1, nt); g = np.linspace(0, 1, ng) ** .9; tc = (t[1:] + t[:-1]) / 2; bol = np.array([k[0] for k in kir[:-1]])
    for s_ in S1:
        P = T.nok(t[None, :], g[:, None]) * [s_, 1, 1]; jit = (R.random((ng - 1, len(bol))) - .5) * (.075 if U.d == 0 else 0); ad = np.empty((ng - 1, nt - 1), object)
        for j in range(ng - 1): k = (tc[:, None] > bol + jit[j]).sum(1); ad[j] = [on + kir[q][1].format(y=yanad(s_)) for q in k]
        yas = 1 - .22 * ss(.35, .0, g)[:, None, None]; U.yuzey(P, np.broadcast_to(renk_(dis) * yas, P.shape) * (1 + .12 * (R.random((ng, 1, 1)) - .5)), on + 'x', KALAS, par_izgara=ad)
        Q = T.nok(t[None, :], g[:, None], (.07, .16, .34)[U.d] * max(1, T.B / 6)) * [s_, 1, 1]; Q[..., 1] = np.maximum(Q[..., 1], ic_dip); U.yuzey(Q, renk_(ic) * .8, on + 'x', KALAS, par_izgara=ad)
        if U.d < 2: # küpeşte ve borda kuşakları: parça sınırlarında bölünür
            for h_, w, bb in [(1.0, kalin * 1.5, kalin)] + [(h, kalin * .8, kalin * .9) for h in kusaklar if h < 1]:
                sinir = [0] + list(bol) + [1]
                for q in range(len(kir)):
                    a, e = sinir[q], sinir[q + 1]; m = max(2, int((e - a) * (11 if U.d == 0 else 5)) + 1); p = T.nok(np.linspace(a, e, m), h_) * [s_, 1, 1] + [0, .02 if h_ == 1 else 0, 0]; U.boru(p, 1.0, dis if h_ < 1 else 'gri', on + kir[q][1].format(y=yanad(s_)), TAHTA, 4) if False else [U.kiris(p[i], p[i + 1], w, bb, 'gri' if h_ == 1 else dis, on + kir[q][1].format(y=yanad(s_)), uclar=(i == 0, i == m - 2), bol=1, pah=.02) for i in range(m - 1)]
def halka_kalkan(U, c, n, r, renk, par):
    """borda kalkanı: bombeli tahta, demir çember ve göbek"""
    c, n = np.asarray(c, float), birim(np.asarray(n, float)); U.cevir([(.0, .085), (r * .5, .07), (r * .95, .02), (r, 0)] if U.d == 0 else [(.0, .08), (r, 0)], c, n, renk, par, BEZ, 14, n2=6, uvk=.0 + 1); U.cevir([(r * .93, .035), (r * 1.02, .02), (r * 1.02, -.02)], c, n, 'kara', par, DEMIR, 14); U.cevir([(.0, .16), (.07, .14), (.11, .08)], c, n, 'demir', par, DEMIR, 8)
def yelken(U, par, y0, y1, w0, w1, z, sis, orta, em, nu=17, nv=13, renk='deniz'):
    """dört köşe yelken: üstte seren (y0), altta y1; sis: karın derinliği (öne), em: (u, v) arma merkezi metre"""
    yc = orta; f = lambda u, v: np.stack([(u - .5) * kar(w0, w1, v) * (1 - .035 * np.sin(math.pi * v)), kar(y0, y1, v) + .28 * np.sin(math.pi * u) * v ** 3, z - sis * np.sin(math.pi * np.clip(u, 0, 1)) ** .75 * np.sin(math.pi * np.clip(v * .82 + .06, 0, 1)) ** .8], -1)
    def boya(u, v): e = np.minimum(np.minimum(u, 1 - u) * w0, np.minimum(v, 1 - v) * (y0 - y1)); return kar(renk_(renk) * .92, renk_('krem') * .80, ss(.30, .22, e)[:, None])
    U.bez(f, nu, nv, renk, par, lambda u, v: .06 + .94 * (np.sin(math.pi * u) * np.sin(math.pi * np.clip(v, 0, .97))) ** .6, uvf=lambda u, v: np.stack([em[0] + (u - .5) * kar(w0, w1, v), em[1] - (kar(y0, y1, v) - yc)], 1)); g = [f(np.array([u_]), np.array([v_]))[0] for u_, v_ in ((0, 1), (1, 1))]
    if U.d == 0: # kenar halatı
        for sab, eks in ((0, 1), (1, 1), (1, 0)): k = np.linspace(0, 1, 9); p = f(np.full(9, float(sab)), k) if eks else f(k, np.full(9, 1.)); U.halat(p, .03, par=par)
    return g
def bas_oyma(U, p, d, olcek, par):
    """baş bodoslamasındaki oyma canavar: boyun, çene, boynuz. p: boynun ucu, d: baktığı yön"""
    d, y, u = eksenler(d); k = olcek; p = np.asarray(p, float); U.boru([p - u * .55 * k + d * .02 * k, p - u * .2 * k, p + d * .12 * k + u * .06 * k], np.array([.17, .19, .17]) * k, 'koyu', par, TAHTA, 8, yukari=y); U.kiris(p + d * .02 * k + u * .10 * k, p + d * .80 * k + u * .02 * k, .24 * k, .20 * k, 'koyu', par, incel=.55, bol=2); U.kiris(p + d * .02 * k - u * .08 * k, p + d * .66 * k - u * .20 * k, .18 * k, .09 * k, 'koyu', par, incel=.6, bol=1); U.kiris(p + d * .10 * k + u * .21 * k, p + d * .42 * k + u * .17 * k, .26 * k, .06 * k, 'altin', par, TAHTA, bol=1)
    for s_ in S1: U.boru([p + u * .16 * k + y * s_ * .09 * k, p - d * .25 * k + u * .34 * k + y * s_ * .17 * k, p - d * .52 * k + u * .36 * k + y * s_ * .16 * k], np.array([.055, .042, .012]) * k, 'acik', par, TAHTA, 6)
# ================================================================ SAVAŞ KAYIĞI (18 m)
KZ = [-4.15 + 1.36 * i for i in range(7)]; KY = .95; KK_ = Tekne(18, 3.7, 1.30, 1.25, .60, .75, 2.5, .80, 3.2)
def kayik(U):
    T = KK_; G = 'govde.'; ha = lambda z: (z + 9) / 18; govde_kur(U, T, [(.27, 'bas'), (.50, 'orta1_{y}'), (.74, 'orta2_{y}'), (1, 'kic')], G, sira=(27, 9), kusaklar=(.80,), ic_dip=.10)
    # bodoslamalar
    t = np.linspace(0, 1, 7); U.boru(np.stack([0 * t, kar(-.45, 3.15, t), -8.35 - 1.30 * np.sin(t * 1.9) + .30 * t ** 3], 1), kar(.13, .10, t), 'koyu', G + 'bas', TAHTA, 7, yukari=(1, 0, 0)); bas_oyma(U, (0, 3.15, -9.30), (0, -.12, -1), .95, G + 'bas'); U.boru(np.stack([0 * t, kar(-.45, 2.95, t), 8.35 + 1.20 * np.sin(t * 1.9) - .10 * t ** 3], 1), kar(.13, .07, t), 'koyu', G + 'kic', TAHTA, 7, yukari=(1, 0, 0)); U.boru([(0, 2.95, 9.38), (0, 3.35, 9.10), (0, 3.30, 8.72), (0, 3.02, 8.78)], [.07, .06, .05, .03], 'koyu', G + 'kic', TAHTA, 6, yukari=(1, 0, 0))
    # güverteler: baş ve kıç kasara, ortada kürekçi döşemesi
    def guverte(z0, z1, y, par, n=7, renk='gri'):
        tt = np.linspace(ha(z0), ha(z1), n if U.d == 0 else max(2, n // 2)); e = np.maximum(T.en(tt, y) - .05, .03); X = np.linspace(-1, 1, 5 if U.d == 0 else 3); P = np.stack([np.outer(X, e), np.full((len(X), len(tt)), y), np.tile(T.z(tt), (len(X), 1))], -1); U.yuzey(P, renk, par, KALAS)
    guverte(-7.9, -4.9, 1.15, G + 'guv1'); guverte(4.75, 8.0, 1.05, G + 'guv2'); guverte(-4.9, 4.75, .33, G + 'guv3', 9, 'koyu'); U.kiris((-1.55, .74, -4.9), (1.55, .74, -4.9), .06, .82, 'koyu', G + 'guv1', bol=2); U.kiris((-1.50, .69, 4.75), (1.50, .69, 4.75), .06, .72, 'koyu', G + 'guv2', bol=2)
    # postalar (kaburgalar) ve oturaklar
    if U.d < 2:
        for z in np.arange(-4.6, 4.7, 1.36): q = T.nok(np.full(6, ha(z)), np.linspace(.35, 1, 6), .12); [[U.kiris(q[i] * [s_, 1, 1], q[i + 1] * [s_, 1, 1], .09, .08, 'koyu', G + ('orta1_' if z < 0 else 'orta2_') + yanad(s_), uclar=(False, False), bol=1) for i in range(5)] for s_ in S1]
    for i, z in enumerate(KZ): e = float(T.en(ha(z - .5), .78)) - .06; U.kiris((-e, .78, z - .50), (e, .78, z - .50), .30, .06, 'gri', G + ('otur1' if i < 4 else 'otur2'))
    # kürekler: 14 ayrı kemik; +X'e uzanır, mil küpeştenin altındaki delikte
    for i, z in enumerate(KZ):
        for s_ in S1:
            x = float(T.b(ha(z))) * s_; p = f'kurek{i}_{yanad(s_)}.a'; U.boru([(x - s_ * 1.05, KY, z), (x - s_ * .75, KY, z), (x + s_ * 2.75, KY, z)], [.026, .036, .030], 'acik', p, TAHTA, 6); U.kiris((x + s_ * 2.70, KY, z), (x + s_ * 3.72, KY, z), .22, .035, 'acik', p, bol=1, pah=.01, yukari=(0, 0, 1)); U.cevir([(.0, .012), (.10, .012), (.12, 0)], (x + s_ * .012, KY - .02, z), (s_, 0, 0), 'siyah', G + ('orta1_' if z < 0 else 'orta2_') + yanad(s_), TAHTA, 8)
            if i < 7: zz = z + .68; n = A3(s_, .10, 0); halka_kalkan(U, (float(T.b(ha(zz))) * s_ + s_ * .06, 1.34, zz), n, .41, ('deniz', 'demir', 'krem')[(i + (s_ > 0)) % 3], G + f'kalk{i // 3}_{yanad(s_)}')
    # direk, seren, yelken, halatlar
    U.boru([(0, -.3, -.55), (0, 4.2, -.55)], [.14, .125], 'mese', 'direk.a', TAHTA, 9); U.boru([(0, 4.2, -.55), (0, 9.3, -.55)], [.125, .075], 'mese', 'direk.b', TAHTA, 9); U.cevir([(.0, .12), (.07, .08), (.09, 0)], (0, 9.3, -.55), (0, 1, 0), 'altin', 'direk.b', TAHTA, 8); U.boru([(-3.75, 8.10, -.78), (-1.9, 8.28, -.78), (0, 8.32, -.78), (1.9, 8.28, -.78), (3.75, 8.10, -.78)], [.045, .075, .085, .075, .045], 'acik', 'direk.seren', TAHTA, 7); [U.boru([(0, 8.32 + k, -.66)] * 1 + [(0, 8.32 + k, -.80)], .10, 'halat', 'direk.b', HALAT, 6) for k in (0,)]
    kose = yelken(U, 'yelken.a', 8.22, 3.05, 6.9, 7.3, -.90, 1.15, 5.75, (16, 8)); U.bez(lambda u, v: np.stack([u * 0 + .03 * np.sin(u * 7), 9.62 - .10 * u - .42 * v * (1 - .55 * u), -.55 + 1.9 * u], -1), 6, 3, 'deniz', 'direk.b', lambda u, v: u * .9)
    for s_ in S1:
        for z in (-1.4, .35, 1.7): e = float(T.b(ha(z))); U.halat([(s_ * .05, 8.75, -.55), (s_ * e, 1.42, z)], .018, par='halat.' + yanad(s_))
        U.halat([kose[0 if s_ < 0 else 1], (s_ * 1.55, 1.40, 4.3)], .016, par='halat.y' + yanad(s_)); U.halat([(s_ * 3.7, 8.1, -.78), (s_ * 1.1, 1.75, 6.2)], .013, par='halat.y' + yanad(s_))
    U.halat([(0, 8.9, -.55), (0, 3.2, -9.0)], .02, par='halat.on'); U.halat([(0, 8.9, -.55), (0, 2.8, 9.2)], .02, par='halat.ar')
    # dümen küreği, sandıklar
    U.boru([(1.15, 2.15, 6.95), (1.28, 1.35, 7.25), (1.42, -.55, 7.85)], [.045, .055, .05], 'acik', 'dumen.a', TAHTA, 6); U.kiris((1.40, -.15, 7.72), (1.52, -1.15, 8.10), .42, .05, 'acik', 'dumen.a', bol=1, yukari=(1, 0, 0)); U.kiris((1.15, 2.05, 6.98), (.35, 2.02, 6.85), .05, .05, 'acik', 'dumen.a', bol=1); [U.kiris((x, .33 + .20, z - .3), (x, .33 + .20, z + .3), .42, .38, 'koyu', G + 'guv3', bol=1) for x, z in ((-.55, 4.2), (.6, 4.25))]; U.fici((.0, .33 + .36, 4.15), (0, 1, 0), .24, .70, G + 'guv3')
    U.don = (np.eye(3) * .62, A3(0, 1.15, -5.95)); balista(U, 'b', 1.42); U.don = None
# ================================================================ MANCINIK (karşı ağırlıklı)
MY = 4.7; UZ, KI = 6.3, 1.75
def mancinik(U):
    G = 'govde.'
    for s_ in S1:
        x = s_ * 1.05; Y = yanad(s_); U.kiris((x, .22, -2.7), (x, .22, 3.6), .26, .26, 'mese', G + 'taban_' + Y, kirik=(.5, G + 'taban2_' + Y)); U.kiris((x, .30, -2.15), (x * .82, MY + .10, -.08), .22, .20, 'mese', G + 'ayak1_' + Y, yukari=(1, 0, 0)); U.kiris((x, .30, 2.15), (x * .82, MY + .10, .08), .22, .20, 'mese', G + 'ayak2_' + Y, yukari=(1, 0, 0)); U.kiris((x * .92, 2.25, -1.25), (x * .92, 2.25, 1.25), .14, .16, 'koyu', G + 'ayak1_' + Y); U.kiris((x * 1.0, .38, .0), (x * .84, MY - .25, .0), .16, .16, 'koyu', G + 'ayak2_' + Y, yukari=(1, 0, 0)); U.kiris((s_ * 2.35, .30, .35), (x * .95, 2.9, .15), .13, .13, 'koyu', G + 'payanda_' + Y); U.levha((x * .86 + s_ * .13, MY + .02, 0), (s_, 0, 0), (0, 1, 0), .44, .46, .03, 'kara', G + 'ayak1_' + Y)
        for z in (-2.25, 2.9): U.tekerlek((s_ * 1.42, .50, z), (s_, 0, 0), .50, .13, 6, G + ('teker1_' if z < 0 else 'teker2_') + Y)
        [U.kusak((x, .22, z), (0, 0, 1), .26, .26, .08, .014, G + ('taban_' if z < .4 else 'taban2_') + Y) for z in (-2.4, -.6, 1.6, 3.3)]
    for z, p in ((-2.45, 'taban_l'), (.0, 'taban_r'), (2.0, 'taban2_l'), (3.35, 'taban2_r')): U.kiris((-1.45 if z != 0 else -2.4, .30 if z != 0 else .28, z), (1.45 if z != 0 else 2.4, .30 if z != 0 else .28, z), .22, .18, 'mese', G + p)
    U.boru([(-1.12, MY, 0), (1.12, MY, 0)], .095, 'demir', G + 'mil', DEMIR, 10); [U.cevir([(.10, -.05), (.15, -.05), (.15, .05), (.10, .05)], (s_ * .62, MY, 0), (1, 0, 0), 'kara', G + 'mil', DEMIR, 10) for s_ in S1]; U.disk((0, .40, 2.3), (0, 1, 0), .01, 'mese', G + 'mil') if False else None; U.kiris((0, .36, -.6), (0, .36, 3.3), .80, .05, 'gri', G + 'oluk', KALAS); [U.kiris((s_ * .42, .44, -.6), (s_ * .42, .44, 3.3), .06, .12, 'koyu', G + 'oluk') for s_ in S1]
    # çıkrık
    for s_ in S1: U.kiris((s_ * .95, .30, 3.0), (s_ * .95, 1.30, 3.0), .14, .18, 'koyu', G + 'taban2_' + yanad(s_), yukari=(0, 0, 1))
    U.cevir([(.10, -1.0), (.10, 1.0)], (0, 1.08, 3.0), (1, 0, 0), 'mese', 'cikrik.a', n=10); U.cevir([(.15, -.35), (.15, .35)], (0, 1.08, 3.0), (1, 0, 0), 'halat', 'cikrik.a', HALAT, 10)
    for s_ in S1:
        for i in range(4): q = i * math.pi / 2; U.boru([(s_ * 1.12, 1.08, 3.0), (s_ * 1.12, 1.08 + .50 * math.cos(q), 3.0 + .50 * math.sin(q))], [.03, .02], 'acik', 'cikrik.a', TAHTA, 6)
    # kol: +Z uzun, -Z kısa (modelde yatay)
    K = 'kol.'; U.kiris((0, MY, -KI - .25), (0, MY, UZ * .48), .30, .34, 'mese', K + 'a', bol=3); U.kiris((0, MY, UZ * .46), (0, MY, UZ), .26, .30, 'mese', K + 'b', incel=.42, bol=4); [U.kusak((0, MY, z), (0, 0, 1), w, h, .10, .018, K + p) for z, w, h, p in ((-1.35, .30, .34, 'a'), (-.45, .30, .34, 'a'), (.45, .30, .34, 'a'), (1.5, .30, .34, 'a'), (3.4, .24, .27, 'b'), (4.8, .17, .2, 'b'))]; [U.halat([(.17 * a, MY + .19 * b, z) for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1), (1, 1))], .025, par=K + ('a' if z < 2.9 else 'b')) for z in (2.35, 2.45, 2.55, 2.8)]; U.boru([(0, MY, UZ - .02), (0, MY + .06, UZ + .22)], .022, 'demir', K + 'b', DEMIR, 5)
    # karşı ağırlık sandığı: mafsaldan sarkar (modelde kısa kolun ucunun altında)
    W = 'agirlik.'; m = A3(0, MY, -KI); [U.kiris(m + [s_ * .32, .06, 0], m + [s_ * .42, -1.0, 0], .10, .10, 'koyu', W + 'aski', bol=1, yukari=(0, 0, 1)) for s_ in S1]; U.boru([m - [.5, 0, 0], m + [.5, 0, 0]], .05, 'demir', W + 'aski', DEMIR, 8); c = m + [0, -1.72, 0]
    for s_ in S1: U.kiris(c + [s_ * .72, 0, -.62], c + [s_ * .72, 0, .62], 1.42, .10, 'koyu', W + 'yan_' + yanad(s_), KALAS, yukari=(s_, 0, 0), bol=1); U.kiris(c + [-.76, 0, s_ * .62], c + [.76, 0, s_ * .62], 1.42, .10, 'mese', W + ('on' if s_ < 0 else 'ar'), KALAS, yukari=(0, 0, s_), bol=1)
    U.kiris(c + [0, -.66, -.60], c + [0, -.66, .60], 1.40, .10, 'koyu', W + 'dip', KALAS, bol=1); [U.kiris(c + [-.80, y, s_ * .685], c + [.80, y, s_ * .685], .09, .02, 'kara', W + ('on' if s_ < 0 else 'ar'), DEMIR, yukari=(0, 0, s_), bol=1) for y in (-.5, .5) for s_ in S1]; R = np.random.default_rng(5)
    for i in range(9 if U.d == 0 else 4): q = c + [R.uniform(-.48, .48), .66 + R.uniform(0, .10), R.uniform(-.40, .40)]; kaya_(U, q, R.uniform(.17, .27), '#8b867c', W + 'tas', i, 1)
    # sapan ve yanan fıçı (modelde kolun ucundan -Z'ye, yatay)
    e = A3(0, MY, UZ + .10); SA = 2.5; [U.halat([e + [s_ * .03, 0, 0], e + [s_ * .20, 0, -SA + .35]], .020, par='sapan.' + yanad(s_)) for s_ in S1]; U.bez(lambda u, v: np.stack([(u - .5) * .62, MY - .30 * np.sin(math.pi * u) - .02, UZ + .10 - SA + .36 - .72 * v], -1), 5, 3, '#6d4f36', 'sapan.bez'); U.fici(e + [0, .02, -SA], (1, 0, 0), .30, .84, 'varil.a', 'mese', 'kara', '#d8772a')
def kaya_(U, c, r, renk, par, tohum=1, d=0):
    """yontulmuş gülle/kaya: pürüzlü küre"""
    import trimesh; m = trimesh.creation.icosphere(subdivisions=max(0, (2 if d == 0 else 1) - U.d)); v = np.asarray(m.vertices); v = v * (1 + .46 * (gur(v, .9, tohum) - .5) + .26 * (gur(v, .42, tohum + 3) - .5))[:, None] * r; F = np.asarray(m.faces); N = koseN(v, F); uv = np.stack([np.arctan2(v[:, 2], v[:, 0]) * r, v[:, 1]], 1); U.zorla = True; U.koy(v + np.asarray(c), F, N, uv, TAS, renk_(renk) * [.97, .99, 1.01], par); U.zorla = False
# ================================================================ EJDER KIRAN (üç kat büyük balista)
def ejder_kafatasi(U, p, k, par):
    """asılı ejderha kafatası: uzun burun, göz çukuru, dişler, iki büyük boynuz. p: alnın yeri, k: ölçek; -Z'ye bakar"""
    p = np.asarray(p, float); R = '#d2c6a6'; R2 = '#8d8068'; e = lambda x, y, z: p + A3(x, y, z) * k; U.zorla = U.d < 2
    U.boru([e(0, .16, .42), e(0, .22, .10), e(0, .10, -.30), e(0, -.04, -.80), e(0, -.12, -1.18)], np.array([.16, .30, .24, .17, .08]) * k, R, par, BEZ, 10, yassi=.80, yukari=(1, 0, 0), uvk=.6)
    for s_ in S1:
        U.boru([e(s_ * .12, .30, .22), e(s_ * .40, .56, .62), e(s_ * .62, .62, 1.15), e(s_ * .66, .50, 1.70)], np.array([.12, .095, .06, .012]) * k, R2, par, BEZ, 7, uvk=.8); U.boru([e(s_ * .20, .05, .20), e(s_ * .42, .10, .62), e(s_ * .50, .02, .95)], np.array([.07, .05, .01]) * k, R2, par, BEZ, 6); U.cevir([(.0, .03), (.085, .03), (.10, .0)], e(s_ * .205, .20, -.10), (s_, .45, -.5), 'siyah', par, TAHTA, 8); U.boru([e(s_ * .24, .27, -.02), e(s_ * .20, .28, -.24)], np.array([.055, .03]) * k, R, par, BEZ, 5)
        for i in range(7 if U.d == 0 else 0): z = -.28 - i * .125; U.boru([e(s_ * (.165 - .014 * i), -.10 - .012 * i, z), e(s_ * (.165 - .014 * i), -.25 - .012 * i - .03 * (i % 2), z - .03)], np.array([.026, .003]) * k, '#e6dcc2', par, BEZ, 4, False)
        U.boru([e(s_ * .23, -.16, .34), e(s_ * .21, -.36, -.20), e(s_ * .09, -.42, -1.02)], np.array([.07, .055, .035]) * k, R, par, BEZ, 6)
    U.zorla = False
def ejderkiran(U):
    T, D = 'taban.', 'doner.'
    # taş damın üstünde demir ray, tekerlekli döner tabla
    U.cevir([(4.85, 0), (4.85, .16), (4.55, .16), (4.55, 0)], (0, 0, 0), (0, 1, 0), 'kara', T + 'ray', DEMIR, 40, n2=16)
    for i in range(12 if U.d < 2 else 0): q = i / 12 * 2 * math.pi; w = A3(math.sin(q), 0, -math.cos(q)); U.cevir([(.0, .17), (.17, .15), (.17, -.15), (.0, -.17)], w * 4.70 + [0, .33, 0], w, 'demir', D + 'dis', DEMIR, 9); U.kiris(w * 4.35 + [0, .52, 0], w * 5.0 + [0, .52, 0], .40, .10, 'kara', D + 'dis', DEMIR, bol=1)
    for i in range(8):  # tabla sekiz dilim: kırılınca ayrılır
        U.cevir([(4.95, .46), (4.95, .74), (4.80, .80)], (0, 0, 0), (0, 1, 0), 'koyu', D + f'dilim{i // 2}', KALAS, 5, a0=i * 45, a1=i * 45 + 45, n2=2); U.cevir([(4.97, .52), (5.01, .52), (5.01, .70), (4.97, .70)], (0, 0, 0), (0, 1, 0), 'kara', D + f'dilim{i // 2}', DEMIR, 5, a0=i * 45, a1=i * 45 + 45, n2=2)
    for k in range(4): x0, x1 = -4.8 + k * 2.4, -2.4 + k * 2.4; X = np.linspace(x0, x1, 4 if U.d == 0 else 2); Z = np.linspace(-1, 1, 7 if U.d == 0 else 3); P = np.stack([np.tile(X, (len(Z), 1)), np.full((len(Z), len(X)), .80), Z[:, None] * np.sqrt(np.maximum(4.82 ** 2 - np.minimum(abs(X), 4.8) ** 2, 0))], -1); U.yuzey(P.transpose(1, 0, 2), 'gri', D + f'dos{k}', KALAS)
    U.disk((0, .74, 0), (0, 1, 0), 4.9, 'koyu', D + 'dos1', KALAS, 28)
    # iki demirli kule: eğim mili 4.26'da
    for s_ in S1:
        Y = yanad(s_); C = D + 'kule_' + Y; x = s_ * 1.18; U.kiris((x, .80, -1.75), (x * .80, 4.55, -.22), .46, .50, 'mese', C, yukari=(1, 0, 0), bol=3); U.kiris((x, .80, 1.75), (x * .80, 4.55, .22), .46, .50, 'mese', C, yukari=(1, 0, 0), bol=3); U.kiris((x * .96, 2.35, -1.15), (x * .96, 2.35, 1.15), .34, .40, 'koyu', C, bol=2); U.levha((x * .80 + s_ * .27, 4.20, 0), (s_, 0, 0), (0, 1, 0), 1.25, 1.20, .06, 'kara', C, (3, 3)); U.cevir([(0, .28), (.24, .24), (.30, .06), (.34, 0)], (x * .80 + s_ * .30, 4.26, 0), (s_, 0, 0), 'demir', C, DEMIR, 12); [U.kusak(kar(A3(x, .80, z_), A3(x * .80, 4.55, z_ * .125), t), A3(x * .80, 4.55, z_ * .125) - A3(x, .80, z_), .46, .50, .22, .03, C, yukari=(1, 0, 0)) for z_ in (-1.75, 1.75) for t in (.16, .52)]; U.kiris((s_ * 3.6, .85, 1.6), (x * .92, 3.4, .70), .26, .26, 'koyu', D + 'payanda_' + Y); U.kiris((s_ * 3.6, .85, -1.6), (x * .92, 3.4, -.70), .26, .26, 'koyu', D + 'payanda_' + Y)
        # ateş kâsesi ve sancak
        b = A3(s_ * 3.75, .80, 2.6); U.boru([b, b + [0, 1.15, 0]], .06, 'kara', D + 'payanda_' + Y, DEMIR, 6); U.cevir([(.10, 1.12), (.42, 1.34), (.46, 1.50), (.40, 1.50), (.32, 1.36), (0, 1.30)], b, (0, 1, 0), 'demir', D + 'payanda_' + Y, DEMIR, 10); [U.boru([b + [math.cos(q) * .42, 1.46, math.sin(q) * .42], b + [math.cos(q) * .58, 1.78, math.sin(q) * .58]], [.03, .006], 'kara', D + 'payanda_' + Y, DEMIR, 4) for q in np.arange(6) * 1.047]
        U.zincir([kar(A3(s_ * 2.4, 5.55, -3.6), A3(s_ * 4.3, .95, -1.6), t) - [0, .55 * math.sin(t * math.pi), 0] for t in np.linspace(0, 1, 9)], .30, .034, 'doner.zincir_' + Y)
    # tayfa sahanlığı: çıkrığın iki yanında yüksek iskele, ortası boş (gövdenin arkası oradan iner), merdivenli
    G = D + 'sahan'; H = 3.28
    for s_ in S1:
        Y = G + '_' + yanad(s_); [U.kiris((s_ * x, H, 3.7), (s_ * x, H, 6.35), .42, .08, 'gri', Y, bol=2) for x in (1.00, 1.45, 1.90, 2.35)]; [U.kiris((s_ * .80, H - .13, z), (s_ * 2.58, H - .13, z), .18, .18, 'koyu', Y, bol=1) for z in (3.95, 6.1)]; [U.kiris((s_ * x, .78, z * 1.0), (s_ * x, H - .2, z), .20, .20, 'koyu', Y) for x in (.92, 2.45) for z in (3.95, min(6.1, math.sqrt(4.7 ** 2 - x * x) + 1.5))]; U.kiris((s_ * 2.45, .95, 3.95), (s_ * 2.45, H - .3, 6.0), .10, .10, 'koyu', Y); U.kiris((s_ * .92, .95, 6.0), (s_ * .92, H - .3, 3.95), .10, .10, 'koyu', Y); [U.kiris((s_ * 2.50, H, z), (s_ * 2.50, H + 1.05, z), .09, .09, 'koyu', Y, bol=1) for z in (3.75, 5.0, 6.3)]; [U.kiris((s_ * 2.50, H + h_, 3.7), (s_ * 2.50, H + h_, 6.35), .08, .08, 'gri', Y, bol=2) for h_ in (.55, 1.05)]; [U.kiris((s_ * .82, H + h_, 6.32), (s_ * 2.5, H + h_, 6.32), .08, .08, 'gri', Y, bol=1) for h_ in (.55, 1.05)]
    [U.kiris((x, .80, 8.0 - 1.1), (x, H + .1, 6.45), .10, .12, 'koyu', G + '_r') for x in (1.35, 1.95)]; [U.kiris((1.35, y, 6.9 - (y - .8) / 2.6 * .45), (1.95, y, 6.9 - (y - .8) / 2.6 * .45), .06, .06, 'gri', G + '_r', bol=1) for y in np.arange(1.1, 3.2, .36)]
    # üst: balistanın kendisi, üç kat; demir levhalar, kollarda kuşaklar
    U.don = (np.eye(3) * 3, A3(0, 0, 0)); es = U.esik; U.esik = es / 3; balista_ust(U, '', 1.42); g, F, C = 'govde.on', 'govde.ar', 'govde.cer'; h, zc = 1.54, -1.25
    [U.kusak((0, h, z), (0, 0, 1), .25, .22, .06, .016, g if z < 0 else F) for z in (-1.70, -.85, -.55, .25, .50, 1.15)]
    for s_ in S1:
        U.levha((s_ * .52, h + .02, zc - .150), (0, 0, -1), (0, 1, 0), .62, .74, .022, 'kara', C, (3, 4)); [U.boru([(s_ * q, h + y, zc - .15), (s_ * q * 1.04, h + y * 1.04, zc - .33)], [.030, .003], 'celik', C, DEMIR, 5) for q, y in ((.34, .28), (.70, .28), (.34, -.24), (.70, -.24), (.52, .02))]
        a = np.array([s_ * PX_, h, zc]); d = A3(s_, 0, 0); [U.cevir([(r + .006, -.045), (r + .020, -.045), (r + .020, .045), (r + .006, .045)], a + d * t * 1.22, d, 'kara', ('kol_' if t < .5 else 'kol2_') + yanad(s_) + '.a', DEMIR, 8) for t, r in ((.30, .075), (.40, .071), (.62, .060), (.72, .056))]
        # demir kepenkler: her yanda bir kanat, menteşesi dışta
        K = 'kepenk_' + yanad(s_) + '.a'; x0, x1 = s_ * .98, s_ * .02; c = (x0 + x1) / 2; U.levha((c, h + .02, zc - .70), (0, 0, -1), (0, 1, 0), abs(x0 - x1) - .02, 1.14, .030, 'kara', K, (5, 5)); [U.kiris((x0, h + y, zc - .725), (x1, h + y, zc - .725), .07, .020, 'demir', K, DEMIR, yukari=(0, 0, 1), bol=1) for y in (-.42, .02, .46)]; [U.boru([(s_ * q, h + y, zc - .72), (s_ * q, h + y, zc - .92)], [.032, .003], 'celik', K, DEMIR, 5) for q in (.25, .75) for y in (-.20, .24)]; U.boru([(x0, h - .58, zc - .70), (x0, h + .62, zc - .70)], .035, 'demir', K, DEMIR, 7); [U.kiris((x0, h + y, zc - .70), (s_ * .84, h + y * .8, zc - .06), .05, .05, 'kara', C, DEMIR, bol=1) for y in (-.50, .54)]
    ejder_kafatasi(U, (0, h + .60, zc - .16), .46, C); U.don = None; U.esik = es
    for s_ in S1: U.zincir([kar(A3(s_ * 1.95, 5.75, -3.7), A3(s_ * .52, 5.05, 3.6), t) - [0, .35 * math.sin(t * math.pi), 0] for t in np.linspace(0, 1, 9)], .26, .030, 'govde.ar')
PX_ = .54
# ================================================================ SAVAŞ GEMİSİ (32 m)
GT = Tekne(32, 8.8, 3.3, 1.5, 1.9, .9, 2.9, .60, 2.6, .74, .60); GB = [(0, 4.72, -11.6, 0.), (0, 6.95, 13.0, math.pi), (-2.75, 2.25, -4.6, -.9), (2.75, 2.25, -4.6, .9)]
def gemi(U):
    T = GT; G = 'govde.'; ha = lambda z: (z + 16) / 32; govde_kur(U, T, [(.24, 'bas'), (.46, 'orta1_{y}'), (.68, 'orta2_{y}'), (1, 'kic')], G, sira=(31, 11), kusaklar=(.92, .78), kalin=.17, ic_dip=.4, tohum=7)
    # kıç aynası, bodoslama, dümen
    g = np.linspace(0, 1, 9 if U.d == 0 else 5); q = T.nok(1., g); P = np.stack([q * [-1, 1, 1], q * [0, 1, 1], q], 1); U.yuzey(P, 'mese', G + 'kic', KALAS); t = np.linspace(0, 1, 8); U.boru(np.stack([0 * t, kar(-1.7, 6.2, t), -14.9 - 2.1 * np.sin(t * 1.7) ** 1.2], 1), kar(.26, .20, t), 'koyu', G + 'bas', TAHTA, 8, yukari=(1, 0, 0)); bas_oyma(U, (0, 6.3, -17.2), (0, .05, -1), 1.7, G + 'bas'); U.kiris((0, -1.6, 16.35), (0, 3.1, 16.15), .95, .16, 'koyu', 'dumen.a', KALAS, yukari=(1, 0, 0), bol=2); [U.kiris((0, y, 15.8), (0, y, 16.7), .20, .06, 'kara', 'dumen.a', DEMIR, bol=1) for y in (-.6, 1.2, 2.6)]
    def guverte(z0, z1, y, par, n=9, renk='gri', tas=0., b=None):
        tt = np.linspace(ha(z0), ha(z1), n if U.d == 0 else max(2, n // 2)); e = (np.maximum(T.en(np.clip(tt, 0, .995), min(y, 3.2)) - .08, .05) if b is None else np.interp(T.z(tt), [z0, (z0 + z1) / 2, z1], b)) + tas; X = np.linspace(-1, 1, 7 if U.d == 0 else 3); P = np.stack([np.outer(X, e), np.full((len(X), len(tt)), y), np.tile(T.z(tt), (len(X), 1))], -1); U.yuzey(P, renk, par, KALAS); return T.z(tt), e
    guverte(-13.8, -1.0, 2.25, G + 'guv1', 9); guverte(-1.0, 15.7, 2.25, G + 'guv2', 11)
    U.kiris((-.9, 2.40, 2.6), (.9, 2.40, 2.6), 1.5, .26, 'koyu', G + 'guv2', KALAS, bol=1); [U.kiris((-.95, 2.55, z), (.95, 2.55, z), .05, .05, 'kara', G + 'guv2', DEMIR, bol=1) for z in (2.1, 2.6, 3.1)]
    # kasaralar: kutu gövde, mazgallı korkuluk
    def kasara(ad, z0, z1, y0, y1, b, mazgal=1.05):
        par = G + ad; Z, e = guverte(z0, z1, y1, par, 6, 'gri', 0, b); k = len(Z)
        for s_ in S1:
            H = np.array([y0, (y0 + y1) / 2, y1]) if U.d == 0 else np.array([y0, y1]); U.yuzey(np.stack([np.stack([s_ * e, np.full(k, y), Z], 1) for y in H]), 'mese', par, KALAS); p = np.stack([s_ * e, np.full(k, y1), Z], 1); [U.kiris(p[i] - [0, .10, 0], p[i + 1] - [0, .10, 0], .16, .22, 'koyu', par, bol=1, uclar=(False, False)) for i in range(k - 1)]; L = abs(z1 - z0); m = max(3, int(L / 1.05))
            for i in range(m): t0, t1 = i / m, (i + (.62 if i < m - 1 else 1.)) / m; a = [np.array([s_ * np.interp(z, Z, e), y1 + mazgal / 2, z]) for z in (kar(z0, z1, t0), kar(z0, z1, t1))]; U.kiris(a[0], a[1], mazgal, .07, 'koyu', par, KALAS, yukari=(s_, 0, 0), bol=1, pah=.015)
        for z, w in ((z0, e[0]), (z1, e[-1])): U.kiris((-w, (y0 + y1) / 2, z), (w, (y0 + y1) / 2, z), y1 - y0, .10, 'mese', par, KALAS, yukari=(0, 0, 1), bol=2); m = max(3, int(w * 2 / 1.0)); [U.kiris((-w + 2 * w * i / m, y1 + mazgal / 2, z), (-w + 2 * w * (i + .62) / m, y1 + mazgal / 2, z), mazgal, .07, 'koyu', par, KALAS, yukari=(0, 0, 1), bol=1, pah=.015) for i in range(m)]; U.kiris((-w - .05, y1 - .08, z), (w + .05, y1 - .08, z), .18, .24, 'koyu', par)
        for s_ in S1: [halka_kalkan(U, (s_ * (np.interp(z, Z, e) + .08), y1 + .30, z), (s_, 0, 0), .50, ('deniz', 'demir')[i % 2], par) for i, z in enumerate(np.linspace(z0 + .8, z1 - .8, int(L / 1.5)))]
    kasara('kasara1', -14.6, -8.6, 3.6, 4.72, [1.5, 3.1, 3.7]); kasara('kasara2', 6.4, 15.9, 2.3, 4.55, [3.95, 3.85, 3.45]); kasara('kasara3', 10.2, 16.2, 4.6, 6.95, [3.35, 3.3, 3.1], .95)
    # ana direk, seren, yelken, çanaklık; mizana
    U.boru([(0, -1.2, .4), (0, 9.5, .4)], [.36, .32], 'mese', 'direk.a', TAHTA, 10); U.boru([(0, 9.5, .4), (0, 22.6, .4)], [.32, .16], 'mese', 'direk.b', TAHTA, 10); [U.kusak((0, y, .4), (0, 1, 0), .66 - y * .012, .66 - y * .012, .16, .02, 'direk.a' if y < 9 else 'direk.b', percin=False) for y in (3.4, 6.2, 8.8, 12., 15.)]; U.cevir([(.62, 0), (1.05, .95), (1.12, .95), (.70, -.05), (.0, -.05)], (0, 20.4, .4), (0, 1, 0), 'koyu', 'direk.b', KALAS, 12); U.boru([(-7.3, 18.85, .0), (-3.6, 19.25, .0), (0, 19.35, .0), (3.6, 19.25, .0), (7.3, 18.85, .0)], [.10, .17, .20, .17, .10], 'acik', 'direk.seren', TAHTA, 8)
    k = yelken(U, 'yelken.a', 19.1, 7.7, 13.6, 14.2, -.25, 2.6, 13.6, (16, 20), 21, 17); U.bez(lambda u, v: np.stack([.05 * np.sin(u * 7), 23.0 - .3 * u - .9 * v * (1 - .55 * u), .4 + 4.2 * u], -1), 8, 3, 'deniz', 'direk.b', lambda u, v: u)
    U.boru([(0, 2.2, 10.9), (0, 15.2, 10.9)], [.22, .11], 'mese', 'mizana.a', TAHTA, 8); U.boru([(-3.4, 13.7, 10.6), (0, 13.95, 10.6), (3.4, 13.7, 10.6)], [.07, .12, .07], 'acik', 'mizana.a', TAHTA, 7); k2 = yelken(U, 'yelken2.a', 13.75, 8.7, 6.3, 6.7, 10.45, 1.2, 0, (3, 3), 11, 9, 'krem'); U.bez(lambda u, v: np.stack([.04 * np.sin(u * 7), 15.5 - .2 * u - .55 * v * (1 - .55 * u), 10.9 + 2.4 * u], -1), 6, 3, 'deniz', 'mizana.a', lambda u, v: u)
    for s_ in S1:
        e = [float(T.b(ha(z))) + .10 for z in (-.6, .6, 1.8, 3.0)]; uc = A3(s_ * .5, 19.9, .4); alt = [A3(s_ * e[i], 3.35, z) for i, z in enumerate((-.6, .6, 1.8, 3.0))]; [U.halat([uc, a], .040, par='halat.' + yanad(s_)) for a in alt]
        if U.d == 0: [U.halat([kar(alt[0], uc, t), kar(alt[1], uc, t), kar(alt[2], uc, t), kar(alt[3], uc, t)], .020, par='halat.' + yanad(s_), n=3) for t in np.linspace(.05, .90, 17)]
        U.halat([k[0 if s_ < 0 else 1], (s_ * 3.9, 3.5, 5.6)], .035, par='halat.y' + yanad(s_)); U.halat([(s_ * 7.2, 18.85, 0), (s_ * 3.4, 7.8, 10.4)], .028, par='halat.y' + yanad(s_)); [U.halat([(s_ * .1, 14.6, 10.9), (s_ * 3.25, 7.1, z)], .028, par='halat.m') for z in (10.6, 12.2)]
    U.halat([(0, 20.2, .4), (0, 5.8, -16.6)], .045, par='halat.on'); U.halat([(0, 15.0, 10.9), (0, 9.0, .8)], .03, par='halat.m')
    # borda kalkanları, çapa, fıçılar
    [[halka_kalkan(U, (s_ * (float(T.b(ha(z))) + .16), 3.42, z), (s_, .06, 0), .55, ('deniz', 'demir', 'krem')[(i + (s_ > 0)) % 3], G + ('orta1_' if z < -1.3 else 'orta2_') + yanad(s_)) for i, z in enumerate(np.arange(-7.4, 5.6, 1.45))] for s_ in S1]; [U.fici((x, 2.71, z), (0, 1, 0), .34, .92, G + ('guv1' if z < -1 else 'guv2'), serit=c) for x, z, c in ((1.9, 4.2, None), (2.6, 4.4, None), (2.2, 5.0, '#a5402c'), (-2.4, -8.0, None))]
    d0, e0 = U.d, U.esik; U.d = min(2, d0 + 1); U.esik = (0, .17, .55)[U.d]
    for i, (x, y, z, yn) in enumerate(GB):
        U.don = (np.eye(3) * .80, A3(x, y, z)); o = f'b{i}'; U.esle = [(o + a, o + a.rstrip('.') + '.a') for a in ('taban.', 'doner.', 'govde.')]; balista(U, o, 1.42); U.don = None; U.esle = None
    U.d, U.esik = d0, e0
# ================================================================ YUMURTA KAFESİ
def kafes(U):
    G = 'govde.'; U.cevir([(1.46, 0), (1.50, .08), (1.50, .24), (1.40, .32)], (0, 0, 0), (0, 1, 0), 'koyu', G + 'dip', KALAS, 24, n2=10); U.disk((0, .32, 0), (0, 1, 0), 1.40, 'gri', G + 'dip', KALAS, 24); U.cevir([(1.505, .10), (1.535, .10), (1.535, .22), (1.505, .22)], (0, 0, 0), (0, 1, 0), 'kara', G + 'dip', DEMIR, 24, n2=10); R = 1.28; n = 16; t = np.linspace(0, 1, 9 if U.d == 0 else 6)
    pr = np.stack([R * np.cos(np.clip((t - .55) / .45, 0, 1) * math.pi / 2 * .93), .30 + 2.0 * np.minimum(t / .55, 1) + 1.05 * np.sin(np.clip((t - .55) / .45, 0, 1) * math.pi / 2)], 1)
    for i in range(n):
        q = (i + .5) / n * 2 * math.pi; w = A3(math.sin(q), 0, -math.cos(q)); kap_ = i in (n - 2, n - 1, 0, 1); par = 'kapak.a' if kap_ else G + f'cubuk{(i - 2) // 2}'; P = w * pr[:, :1] + A3(0, 1, 0) * pr[:, 1:]; m = 6 if U.d == 0 else 4
        if kap_: U.boru(P[:m], .034, 'demir', par, DEMIR, 6, False); U.boru(P[m - 1:], .034, 'demir', G + 'tepe', DEMIR, 6, False)
        else: U.boru(P, .034, 'demir', par, DEMIR, 6, False)
        [U.percin(w * (R + .03) + [0, y, 0], w, .028, par) for y in (.62, 1.30, 2.0)]
    def cember(y, r, a0, a1, par, rr=.030): a = np.radians(np.linspace(a0, a1, max(4, int((a1 - a0) / (14 if U.d == 0 else 24))))); U.boru(np.stack([np.sin(a) * r, np.full(len(a), y), -np.cos(a) * r], 1), rr, 'kara', par, DEMIR, 5, False)
    for y in (.62, 1.30, 2.0): cember(y, R + .015, -45, 45, 'kapak.a'); [cember(y, R + .015, 45 + 90 * k, 135 + 90 * k, G + f'cubuk{k * 2}') for k in range(3)]
    cember(.40, R, -45, 45, 'kapak.a', .035); cember(2.86, .86, 0, 360, G + 'tepe'); U.kiris((-.16, 1.30, -R - .06), (.16, 1.30, -R - .06), .30, .10, 'kara', 'kapak.a', DEMIR, bol=1); U.cevir([(.0, .05), (.06, .04), (.07, 0)], (0, 1.30, -R - .11), (0, 0, -1), 'altin', 'kapak.a', DEMIR, 8); U.cevir([(.12, 3.30), (.20, 3.34), (.16, 3.50), (.07, 3.56), (.05, 3.72)], (0, 0, 0), (0, 1, 0), 'demir', G + 'tepe', DEMIR, 10); [U.boru([(s_ * R * .95, .35, -.62 * 0), (s_ * R * .95, .35, 0)], .01, 'demir', G + 'dip', DEMIR, 3) for s_ in ()]
    q = np.arange(9) / 8 * 2 * math.pi; U.boru(np.stack([np.cos(q) * .16, 3.86 + np.sin(q) * .16, 0 * q], 1), .035, 'demir', G + 'tepe', DEMIR, 5, False); U.zincir([(0, 4.0, 0), (0, 5.2, 0)], .26, .032, 'zincir.a')
    r = np.random.default_rng(3); U.zorla = True  # saman yatak
    for i in range(46 if U.d == 0 else 16 if U.d == 1 else 0): a = r.uniform(0, 6.283); w = A3(math.cos(a), 0, math.sin(a)); u = A3(-w[2], 0, w[0]); c = w * r.uniform(.45, 1.05) + [0, .36 + r.uniform(0, .16), 0]; U.kiris(c - u * .28 + [0, r.uniform(-.05, .08), 0], c + u * .28 + [0, r.uniform(-.05, .08), 0], .055, .02, '#c9a25a' if i % 3 else '#a78345', G + 'dip', BEZ, bol=1, pah=.004)
    U.zorla = False
# ================================================================ KÜÇÜKLER
def araba(U):
    G = 'govde.'; U.kiris((0, .98, -1.55), (0, .98, 1.55), 1.40, .07, 'gri', G + 'dip', KALAS, bol=2); [U.kiris((s_ * .62, .90, -1.60), (s_ * .62, .90, 1.60), .11, .13, 'mese', G + 'dip') for s_ in S1]; [U.kiris((s_ * .74, 1.26, -1.55), (s_ * .84, 1.26, 1.55), .48, .05, 'koyu', G + 'yan_' + yanad(s_), KALAS, yukari=(s_, .25, 0), bol=2) for s_ in S1]; [[U.kiris((s_ * .73, .95, z), (s_ * .90, 1.62, z), .07, .07, 'mese', G + 'yan_' + yanad(s_), bol=1) for z in (-1.35, 0, 1.35)] for s_ in S1]; U.kiris((-.75, 1.24, 1.56), (.75, 1.24, 1.56), .44, .05, 'koyu', G + 'arka', KALAS, yukari=(0, 0, 1), bol=1)
    for z in (-1.0, 1.0): U.kiris((-1.0, .62 if z > 0 else .56, z), (1.0, .62 if z > 0 else .56, z), .12, .12, 'mese', G + 'dingil', bol=1); [U.tekerlek((s_ * .98, .62 if z > 0 else .52, z), (s_, 0, 0), .62 if z > 0 else .52, .09, 8, G + ('t1_' if z < 0 else 't2_') + yanad(s_)) for s_ in S1]
    [U.kiris((s_ * .16, .66, -1.35), (s_ * .42, .52, -3.35), .075, .075, 'mese', G + 'ok_' + yanad(s_)) for s_ in S1]; U.kiris((-.55, .54, -3.2), (.55, .54, -3.2), .07, .07, 'mese', G + 'ok_l', bol=1)
    for i, (x, z) in enumerate(((-.34, -1.05), (.34, -1.02), (-.35, -.20), (.33, -.18), (-.33, .66), (.36, .68))): U.fici((x, 1.02 + .46, z), (0, 1, 0), .31, .92, G + f'fici{i}', 'mese', 'kara', '#a5402c')
    U.fici((0, 2.28, -.60), (1, .06, 0), .30, .86, G + 'fici6', 'mese', 'kara', '#a5402c'); [U.halat([(-.84, 1.55, z), (-.35, 1.98, z), (0, 2.02 if z > 0 else 2.30, z), (.35, 1.98, z), (.84, 1.55, z)], .018, par=G + 'dip') for z in (-1.05, .30)]
def fici(U): U.fici((0, .46, 0), (0, 1, 0), .33, .92, 'govde.a', 'mese', 'kara', '#a5402c'); U.boru([(0, .92, 0), (.03, 1.02, .02), (.10, 1.06, .02)], .014, 'halat', 'govde.a', HALAT, 5)
def kaya(U): kaya_(U, (0, .62, 0), .66, '#9a9488', 'govde.a', 4)
def ok(U):
    d = A3(0, 0, -1); g = A3(0, 0, .38); U.zorla = True; U.boru([g, g + d * .72], .0065, 'acik', 'govde.a', TAHTA, 5 if U.d == 0 else 3); U.cevir([(0, .085), (.014, .02), (.006, 0)], g + d * .72, d, 'celik', 'govde.a', DEMIR, 4, n2=4)
    for i in range(3): q = i * 2.0944; w = A3(math.cos(q), math.sin(q), 0); v = np.array([g + d * .02, g + d * .02 + w * .030, g + d * .11 + w * .028, g + d * .16]); U.koy(v, [(0, 1, 2), (0, 2, 3)], np.tile(np.cross(d, w), (4, 1)), v[:, :2], BEZ, 'krem', 'govde.a')
    U.zorla = False
def mizrak(U): d = A3(0, 0, -1); g = A3(0, 0, .95); U.zorla = True; U.boru([g, g + d * 1.1, g + d * 2.2], [.014, .017, .015], 'acik', 'govde.a', TAHTA, 6); U.cevir([(0, .32), (.045, .12), (.018, .02), (.020, -.06)], g + d * 2.18, d, 'celik', 'govde.a', DEMIR, 4, n2=4, keskin=20); U.zorla = False
def civata1(U): U.zorla = True; civata(U, 'govde.a', (0, 0, .95), 1.95); U.zorla = False
def devcivata(U):
    U.zorla = True; civata(U, 'govde.a', (0, 0, 2.7), 5.4, 1.0, .10); g = A3(0, 0, -2.4); d = A3(0, 0, -1)
    U.cevir([(.0, 1.0), (.05, .80), (.21, .30), (.10, .12), (.13, .0), (.12, -.30)], g + d * -.2, d, 'celik', 'govde.a', DEMIR, 4, keskin=20, n2=4)
    for i in range(4): q = i * math.pi / 2 + .785; w = A3(math.cos(q), math.sin(q), 0); U.boru([g + w * .10 + d * .05, g + w * .30 - d * .28, g + w * .36 - d * .46], [.04, .03, .008], 'demir', 'govde.a', DEMIR, 4)
    [U.cevir([(.105, -.05), (.125, -.05), (.125, .05), (.105, .05)], (0, 0, z), d, 'kara', 'govde.a', DEMIR, 8) for z in (2.2, 1.0, -.4, -1.6)]; U.zorla = False
def bakla(U): U.zorla = True; q = np.arange(13) / 12 * 2 * math.pi; U.boru(np.stack([np.cos(q) * 0, np.sin(q) * .15, np.cos(q) * .36], 1), .048, 'demir', 'govde.a', DEMIR, 5, False); U.zorla = False
# ================================================================ kayıt
def onizle(D, yol, acilar=(35, 145), **k):
    c = D['renk'] * np.array([[.30, .20, .13], [.27, .18, .12], [.30, .31, .32], [.62, .55, .42], [.36, .27, .15], [.40, .38, .34]])[D['kat'].astype(int)] * (.25 + .75 * D['ao'])[:, None]; return bak(yol, D['V'], D['F'], np.clip(c, 0, 1), N=birim(D['N']), metal=(D['kat'] == DEMIR) * .8, puruz=np.where(D['kat'] == DEMIR, .4, .8), acilar=acilar, yukseklik=max(np.ptp(D['V'], axis=0).max() * .80, np.ptp(D['V'][:, 1]) * 1.1), **k)
TUR = dict(balista=balista, ejderkiran=ejderkiran, gemi=gemi, kafes=kafes, kayik=kayik, mancinik=mancinik, araba=araba, fici=fici, kaya=kaya, ok=ok, mizrak=mizrak, civata=civata1, devcivata=devcivata, bakla=bakla)
SUDA = ('kayik', 'gemi'); OLCEK = dict(gemi=2.2, ejderkiran=1.7, kayik=1.15, kafes=.5)
def yap(ad, bak_=True):
    import time; t = time.time(); O = {}
    for d in range(3):
        U = Usta(ad, d, olcek=OLCEK.get(ad, 1.)); TUR[ad](U); D = U.bitir(zemin=0.0 if ad not in SUDA + ('ok', 'mizrak', 'civata', 'devcivata', 'bakla') else None); O.update({f'{k}{d}': v for k, v in D.items()})
        if bak_: onizle(D, EJ + f'm{d}.png', boy=520, en=560, egim=(12, 38))
    np.savez(EJ + f'arac_{ad}.npz', **{k: (v.astype('U') if v.dtype == object else v) for k, v in O.items()}); print(f'  {ad}:', ' '.join(f"L{d} {len(O[f'F{d}'])} üçgen {len(O[f'V{d}'])} köşe" for d in range(3)), 'parça', len(set(O['par0']) | set(O['par20'])), f'{time.time() - t:.1f} sn', flush=True)
    if bak_: from PIL import Image; I = [Image.open(EJ + f'm{d}.png') for d in range(3)]; X = Image.new('RGB', (I[0].width, sum(i.height for i in I[:2]))); X.paste(I[0], (0, 0)); X.paste(I[1].crop((0, 0, 560, 520)), (0, 520)); X.paste(I[2].crop((0, 0, 560, 520)), (560, 520)); X.save(EJ + f'arac_{ad}.png')
# tür bilgisi: can, r (yatay yarıçap), kutular (merkez, yarı boy), alev noktaları, yerler [x, y, z, yon, grup?]
_ha = lambda z: (z + 9) / 18
KMIL = [[round(float(KK_.b(_ha(z))), 3), KY, round(z, 3)] for z in KZ]
BILGI = dict(yumurta=dict(can=999, r=.62, h=1.5, adet=8, orta=1, sabitParca=('kabuk.00',), kutu=[[0, .72, 0, .5, .72, .5]]),
    balista=dict(can=60, r=2.3, h=2.1, olcek=1.3, adet=20, sabit=1, sabitParca=('taban.a', 'taban.b'), kutu=[[0, .1, 0, 1.2, .12, 1.2], [0, 1.1, 0, .5, 1.0, .5], [0, 1.55, 0, 1.0, .55, 1.6]], alev=[[0, 1.3, -.6, .9], [0, 1.2, .9, .6]], yer=dict(tayfa=[[-.62, 0, 2.10, .12, 1], [.62, 0, 2.10, -.12, 1]]), yanSure=13),
    ejderkiran=dict(can=900, r=6.4, h=7.6, adet=2, sabit=1, kati=1, sabitParca=('taban.ray',), kutu=[[0, .4, 0, 4.9, .42, 4.9], [0, 2.8, 0, 1.6, 2.2, 2.0], [0, 4.7, -4.2, 2.9, 1.9, 1.5], [0, 4.6, 1.5, .5, .5, 3.9], [-1.7, 1.9, 5.0, .9, 1.5, 1.4], [1.7, 1.9, 5.0, .9, 1.5, 1.4]], alev=[[0, 4.6, -3.0, 1.9], [0, 4.2, 2.4, 1.6], [1.7, 3.4, 5.0, 1.3], [-1.8, 1.4, .8, 1.4]], yer=dict(tayfa=[[-1.22, 3.32, 5.02, 0, 1], [1.22, 3.32, 5.02, 0, 1], [-1.75, 3.32, 5.9, .5, 1], [3.2, .80, -.6, -.4, 1]]), yanSure=30, kase=[[3.75, 2.35, 2.6], [-3.75, 2.35, 2.6]]),
    mancinik=dict(can=80, r=4.4, h=6.6, adet=8, sabit=1, kutu=[[0, .4, .4, 1.6, .5, 3.4], [0, 2.8, 0, 1.2, 2.4, 1.5]], alev=[[0, 1.3, .6, 1.5], [0, 3.6, 0, 1.1], [0, .8, 3.0, .9]], yer=dict(tayfa=[[-1.12, 0, 3.47, 0], [1.12, 0, 3.47, 0], [2.3, 0, -1.2, -.7]]), yanSure=16),
    kayik=dict(can=120, r=9.8, h=9.8, adet=8, su=1, kati=1, boyut=[18, 3.7, 2.6], mil=KMIL, kutu=[[0, .35, 0, 1.55, .95, 7.4], [0, .8, -8.2, .5, 1.3, 1.0], [0, .8, 8.2, .5, 1.3, 1.0], [0, 5.0, -.55, .16, 4.4, .16], [0, 5.65, -1.3, 3.3, 2.5, .45]], alev=[[0, 1.1, 3.0, 1.7], [0, 1.0, -3.2, 1.6], [0, 5.2, -.8, 1.4], [0, 1.3, 6.4, 1.2]], batan=dict(govde_=2.), yer=dict(kurek=[[s_ * .66, .33, round(z - .52, 2), round(math.pi, 4)] for z in KZ for s_ in S1], tayfa=[[-.46, 1.15, -4.62, .1], [.46, 1.15, -4.62, -.1]], dumen=[[.22, 1.05, 6.62, 0]], okcu=[[-.62, 1.05, 5.35, -.5], [.70, 1.05, 5.55, .5], [-.45, 1.05, 6.55, -1.2], [.0, .33, 3.55, 0]]), yanSure=17),
    gemi=dict(can=600, r=17.5, h=23.6, adet=3, su=1, kati=1, boyut=[32, 8.8, 1.45], topY=[list(b) for b in GB], kutu=[[0, 1.0, 0, 4.1, 2.4, 13.6], [0, 2.4, -14.6, 1.8, 2.4, 1.6], [0, 4.6, -11.6, 3.4, 1.1, 3.0], [0, 4.6, 11.4, 3.9, 2.3, 4.7], [0, 11, .4, .4, 11, .4], [0, 13.4, -.9, 6.6, 5.6, .9], [0, 8.6, 10.9, .25, 6.4, .25]], alev=[[0, 3.2, 3.2, 2.8], [0, 5.4, -11.2, 2.3], [0, 7.4, 13.0, 2.5], [0, 11.0, .2, 2.4]], yer=dict(tayfa=[[-.5, 4.72, -9.95, .1], [.5, 6.95, 14.75, -.1], [-2.2, 2.25, -2.9, .2], [2.2, 2.25, -2.9, -.2]], dumen=[[0, 6.95, 11.2, 0]], okcu=[[-2.6, 4.72, -10.4, -1.2], [2.6, 4.72, -10.4, 1.2], [-2.2, 4.72, -13.2, -.8], [2.2, 4.72, -13.2, .8], [-3.3, 2.25, 1.4, -1.5], [3.3, 2.25, 1.8, 1.5], [-3.2, 4.55, 8.0, -1.4], [3.2, 4.55, 8.2, 1.4], [-2.6, 6.95, 12.0, -1.5], [2.6, 6.95, 12.4, 1.5], [0, 20.4, .95, 0]]), yanSure=34),
    araba=dict(can=30, r=2.1, h=2.7, adet=6, patlar=1, kutu=[[0, 1.2, 0, .95, 1.0, 1.7]], alev=[[0, 1.8, 0, 1.2]], yanSure=8),
    kafes=dict(can=200, r=1.6, h=3.9, adet=6, kutu=[[0, 1.8, 0, 1.4, 1.8, 1.4]]), fici=dict(can=8, r=.42, h=.95, adet=60, orta=1, patlar=1, kutu=[[0, .46, 0, .34, .46, .34]], alev=[[0, .9, 0, .5]], yanSure=3), kaya=dict(can=999, r=.75, h=1.3, adet=24, orta=1, kutu=[[0, .62, 0, .6, .6, .6]]),
    ok=dict(mermi=1, ince=.011, r=.5, h=.1), mizrak=dict(mermi=1, ince=.017, r=1.2, h=.1), civata=dict(mermi=1, ince=.04, r=1., h=.1), devcivata=dict(mermi=1, ince=.12, r=2.8, h=.4), bakla=dict(mermi=1, adet=260, r=.4, h=.3))
GIZLI = ('ip_', 'civata', 'halat.', 'sapan.')
def topla():
    import gzip; Bf = [dict(p=[], n=[], t=[], c=[], k=[], i=[]) for _ in range(3)]; nv, ni = [0] * 3, [0] * 3; T = {}; K0, K1 = A3(-20, -6, -20), 40.
    for ad in SIRA:
        if not os.path.exists(EJ + f'arac_{ad}.npz'): print('  yok:', ad); continue
        D = np.load(EJ + f'arac_{ad}.npz'); parca = sorted(set(D['par0']) | set(D['par20'])); grup = []
        for q in parca: g = q.split('.')[0]; grup.append(g) if g not in grup else None
        assert len(parca) <= 80, (ad, len(parca)); P = []; V, pr = D['V0'], D['par0']; b = dict(BILGI.get(ad, {})); sab = b.pop('sabitParca', ()); batar = b.pop('batan', {})
        for q in parca:
            v = V[pr == q]; v = v if len(v) else V[D['par20'] == q]; lo, hi = v.min(0), v.max(0); e = hi - lo; r = float(np.linalg.norm(e) * .42); o = dict(g=grup.index(q.split('.')[0]), m=((lo + hi) / 2).round(3).tolist(), r=round(r, 3), e=int(e.argmin()), i=round(float(e.min()) / 2, 3), a=round(float(np.clip(.55 + r * .55, .6, 4)), 2))
            if any(z in q for z in GIZLI): o['gizli'] = 1
            if q in sab: o['sabit'] = 1
            for z, w in batar.items(): o.update(bat=w) if q.startswith(z) else None
            P.append(o)
        ix = {q: i for i, q in enumerate(parca)}; lod = []
        for d in range(3):
            v, f = D[f'V{d}'], D[f'F{d}']; n = len(v); q = np.round((v - K0) / K1 * 65535); assert q.min() >= 0 and q.max() <= 65535, ad; w2 = np.round(np.clip(D[f'w2{d}'], 0, 1) * 255); z = Bf[d]; uv = D[f'uv{d}'] / 16; assert uv.min() >= -1e-6 and uv.max() <= 1, (ad, d, uv.min(), uv.max())
            z['p'].append(np.concatenate([q, np.zeros((n, 1))], 1).astype('u2')); z['n'].append(np.concatenate([np.round(np.clip(D[f'N{d}'], -1, 1) * 127), D[f'kat{d}'][:, None]], 1).astype('i1')); z['t'].append(np.round(np.clip(uv, 0, 1) * 65535).astype('u2')); z['c'].append(np.round(np.concatenate([np.sqrt(np.clip(D[f'renk{d}'] / 2, 0, 1)), np.clip(D[f'ao{d}'], 0, 1)[:, None]], 1) * 255).astype('u1')); z['k'].append(np.stack([[ix[a] for a in D[f'par{d}']], [ix[a] for a in D[f'par2{d}']], w2, np.round(np.clip(D[f'kumas{d}'], 0, 1) * 255)], 1).astype('u1')); z['i'].append(f.ravel() + nv[d]); lod.append([ni[d], int(f.size)]); nv[d] += n; ni[d] += f.size
        T[ad] = dict(b, grup=grup, parca=P, lod=lod); print(f"  {ad}: üçgen {[x[1] // 3 for x in lod]}, parça {len(parca)}, grup {len(grup)}")
    Z = {}
    for d in range(3): Z.update({f'{k}{d}': np.concatenate(a).astype('u4' if nv[d] > 65535 else 'u2') if k == 'i' else np.concatenate(a) for k, a in Bf[d].items()})
    kkv.yaz(OYUN + 'veri/arac.kkv', dict(kutu=[-20, -6, -20, 40], tur=T), fark=tuple(f'{k}{d}' for k in 'pnti' for d in range(3)), **Z); y = OYUN + 'veri/arac.kkv'; print('arac.kkv', os.path.getsize(y) // 1024, 'KB, gz', len(gzip.compress(open(y, 'rb').read(), 6)) // 1024, 'köşe', nv, 'üçgen', [x // 3 for x in ni])
SIRA = ['yumurta', 'balista', 'ejderkiran', 'mancinik', 'kayik', 'gemi', 'araba', 'kafes', 'fici', 'kaya', 'ok', 'mizrak', 'civata', 'devcivata', 'bakla']
if __name__ == '__main__':
    if sys.argv[1] == 'topla': topla()
    else: [yap(a) for a in sys.argv[1].split(',')]
