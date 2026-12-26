"""Sisli Liman'ın araçları: barut mavnası, çanlı şamandıra, yumurta sandığı, atılan ağlar (demirnine: liman_nine.py, balina: liman_balina.py).
PY liman_arac.py barut,samandira,...  -> LEJ/arac_<tür>.npz + önizleme;   PY liman_arac.py topla -> veri/arac_liman.kkv
Biçim js/26-arac.js'inkiyle aynıdır (kuantalama kutusu geniş). Çizen: js/29-arac-liman.js. Köken su çizgisinde, tabanın ortası; ön -Z.
Kat (malzeme) 0-5 eskilerin aynı; 6 katranlı borda, 7 dövme levha, 8-9 balina derisi, 10 ışıklı cam, 11 içeriden vuran ateş ışığı, 12 armalı yelken bezi (doku 3), 13 kurşunlu pencere, 14 ağ örgüsü (gözleri gölgelendirici açar)."""
import usta
from usta import *
from liman_doku import LEJ
from makineler import yanad, S1, Tekne, onizle, kaya_, BILGI as ESKI
KATRAN, PLAKA, BAL0, BAL1, ISIK, ICISIK, ARMA, PENC, AG = 6, 7, 8, 9, 10, 11, 12, 13, 14
usta.KARO = np.vstack([usta.KARO, [[4.8, 2.4], [4.8, 3.4], [1, 1], [1, 1], [1, 1], [1, 1], [2, 2], [1, 1], [1, 1]]])
RK.update(tar='#ffffff', tarkoyu='#b4aca6', levha='#ffffff', levhakoyu='#c4c4c6', isyel='#5a5552', yel='#4b4745', yelkenar='#8d8271', tunc='#c79a55', kizilbez='#b03a28', kemik='#d9cfb4', yosun='#59684a')
CAM = [.95, .52, .20]; CAMK = [1.0, .22, .10]
def kat_yap(U, kat, k0=0):
    """son eklenen parçaların katını değiştir (bez kesimi gibi çalışsın diye sonradan)"""
    for p in U.P[k0:]: p['kat'][:] = kat
def plaka(U, c, n, up, w, h, par, renk='levha', kalin=.075, pah=.055, hucre=None, egik=.030, ton=.26):
    """dövme levha: pahlı ön yüz, doku hücresi (perçinli 2,4 x 1,7) levhaya tam oturur; her biri azıcık başka yana bakar"""
    c = np.asarray(c, float); n, y, u = eksenler(n, up)
    if egik and U.d < 2: n, y, u = eksenler(n + y * U.R.normal(0, egik) + u * U.R.normal(0, egik), up)
    i, j = hucre if hucre is not None else (U.R.integers(2), U.R.integers(2)); fx = 1 if U.R.random() < .5 else -1; uv = lambda a, b: np.stack([(i + .5 + fx * np.asarray(a) / w) * 2.4, (j + .5 - np.asarray(b) / h) * 1.7], 1)
    if U.d: a, b = np.array([-1, 1, 1, -1]) * w / 2, np.array([-1, -1, 1, 1]) * h / 2; v = c + n * kalin * .7 + y * a[:, None] + u * b[:, None]; return U.koy(v, U._yon(v, np.array([(0, 1, 2), (0, 2, 3)]), np.tile(n, (4, 1))), np.tile(n, (4, 1)), uv(a, b), PLAKA, renk, par, ton=ton)
    a0, b0 = np.array([-1, 1, 1, -1]) * w / 2, np.array([-1, -1, 1, 1]) * h / 2; a1, b1 = a0 * (1 - 2 * pah / w), b0 * (1 - 2 * pah / h); s = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * .62; V = np.concatenate([c + n * kalin + y * a1[:, None] + u * b1[:, None], c - n * .02 + y * a0[:, None] + u * b0[:, None]]); N = np.concatenate([birim(n + (y * s[:, :1] + u * s[:, 1:]) * .22), birim(n * .25 + y * s[:, :1] + u * s[:, 1:])]); F = [(0, 1, 2), (0, 2, 3)] + [z for k in range(4) for z in ((k, 4 + k, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, (k + 1) % 4))]
    return U.koy(V, U._yon(V, np.array(F), N), N, uv(np.r_[a1, a0], np.r_[b1, b0]), PLAKA, renk, par, ton=ton)
def cubuk(U, a, b, w, k, n, renk, par, kat=DEMIR, uclar=True, pah=None, incel=1., ton=.10, arka=False):
    """yassı çubuk, takoz, pervaz: a -> b boyunca, n yönüne k kadar kabarık; beş yüz, on üçgen (arkası yok). Köşe normalleri yumuşak: pahlıymış gibi ışık tutar"""
    a, b, n = np.asarray(a, float), np.asarray(b, float), np.asarray(n, float); L = np.linalg.norm(b - a); d = (b - a) / max(L, 1e-9); n = birim(n - d * (n @ d)); y = np.cross(n, d); p = min(w * .28, k * .5, L * .28) if pah is None else pah
    V, N, uv = [], [], []; u0, v0 = U.R.random() * 3, U.R.random() * 3
    for t, e, kk in ((a, -1, 1.), (b, 1, incel)):
        for s in (-1, 1): V += [t - d * e * p + y * s * (w / 2 * kk - p) + n * k, t + y * s * w / 2 * kk]; N += [birim(n + y * s * .28 + d * e * .22), birim(n * .22 + y * s + d * e * .75)]; uv += [(u0 + (0 if e < 0 else L), v0 + (s * .5 + .5) * w), (u0 + (0 if e < 0 else L), v0 + (s * .5 + .5) * w + s * k)]
    F = [(0, 4, 6), (0, 6, 2), (0, 1, 5), (0, 5, 4), (2, 6, 7), (2, 7, 3)] + ([(0, 2, 3), (0, 3, 1), (4, 5, 7), (4, 7, 6)] if uclar else []); V, N = np.array(V), np.array(N)
    if arka: F += [(1, 3, 7), (1, 7, 5)]
    return U.koy(V, U._yon(V, np.array(F), N), N, np.array(uv), kat, renk, par, ton=ton)
def kusakS(U, P, n, w, k, renk, par_f, kat=TAHTA, ton=.06):
    """eğri boyunca giden kabarık kuşak (borda kirişi, demir şerit): kesit başına dört köşe, dilim başına altı üçgen. par_f: dilimin ortası -> parça adı"""
    P, n = np.asarray(P, float), np.asarray(n, float); m = len(P); T = birim(np.gradient(P, axis=0)); n = birim(n - T * (n * T).sum(1, keepdims=True)); y = np.cross(n, T); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); K = [(-.5, 0., (-1, .15)), (-.36, 1., (-.45, 1)), (.36, 1., (.45, 1)), (.5, 0., (1, .15))]
    V = np.stack([P + y * (a * w) + n * (b * k) for a, b, _ in K], 1); N = np.stack([birim(y * c[0] + n * c[1]) for _, _, c in K], 1); uv = np.stack([np.stack([L, np.full(m, q)], 1) for q in np.cumsum([0, k, w * .72, k])], 1); ad = [par_f(P[i] * .5 + P[i + 1] * .5) for i in range(m - 1)]
    for a in sorted(set(ad)):
        ix = [i for i in range(m - 1) if ad[i] == a]; i0, i1 = min(ix), max(ix) + 1; v, nn, q = V[i0:i1 + 1].reshape(-1, 3), N[i0:i1 + 1].reshape(-1, 3), uv[i0:i1 + 1].reshape(-1, 2); F = np.array([z for i in range(i1 - i0) for j in range(3) for z in ((i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j), (i * 4 + j, i * 4 + 5 + j, i * 4 + 4 + j))]); U.koy(v, U._yon(v, F, nn), nn, q, kat, renk, a, ton=ton)
    return U
def zincir2(U, P, boy, r, par, renk='kara'):
    """iri baklalı hafif zincir: bakla başına 36 üçgen (yakında), uzakta ince boru"""
    P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda t: np.array([np.interp(t, L, P[:, k]) for k in range(3)])
    if U.d: return U.boru([at(t) for t in np.linspace(0, L[-1], 4 if U.d == 1 else 3)], r * 1.6, renk, par, DEMIR, 4, False)
    k = max(1, int(L[-1] / (boy * .72)))
    for i in range(k):
        t = (i + .5) * L[-1] / k; c = at(t); d = birim(at(min(t + .02, L[-1])) - at(max(t - .02, 0))); _, y, u = eksenler(d, A3(.3, 1, .2)); w = y if i % 2 else u; q = np.linspace(0, 2 * math.pi, 7); U.boru(c + d * np.cos(q)[:, None] * boy * .5 + w * np.sin(q)[:, None] * boy * .32, r, renk, par, DEMIR, 3, False)
    return U
def kare(U, a, b, c, d, kat, renk, par, uv=None, bol=(1, 1), ton=.08, n=None):
    """dört köşe düz yüzey (a-b alt kenar, d-c üst kenar); uv verilmezse metre"""
    a, b, c, d = [np.asarray(q, float) for q in (a, b, c, d)]; m, k = bol; s, t = np.meshgrid(np.linspace(0, 1, m + 1), np.linspace(0, 1, k + 1)); s, t = s.ravel()[:, None], t.ravel()[:, None]; V = (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t; n = birim(np.cross(b - a, d - a)) if n is None else np.asarray(n, float); F = [z for j in range(k) for i in range(m) for z in ((j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i + 1), (j * (m + 1) + i, (j + 1) * (m + 1) + i + 1, (j + 1) * (m + 1) + i))]
    L, H = np.linalg.norm(b - a), np.linalg.norm(d - a); q = np.concatenate([s * L, (1 - t) * H], 1) if uv is None else np.concatenate([uv[0] + s * (uv[2] - uv[0]), uv[3] + t * (uv[1] - uv[3])], 1); N = np.tile(n, (len(V), 1)); return U.koy(V, U._yon(V, np.array(F), N), N, q, kat, renk, par, ton=ton)
def bogum(U, par, w):
    """isik katında renk 1'den büyük olabilir"""
    return U
def fener(U, c, k, par, camp=None, cam=CAM, n=6, renk='kara', kol=True):
    """gemi feneri: altıgen demir kafes, içinde ışıyan cam, kubbe başlık. c: tabanın ortası, k: camın boyu"""
    c = np.asarray(c, float); camp = camp or par; y = A3(0, 1, 0); z, U.zorla = U.zorla, True
    U.cevir([(.10 * k, -.16 * k), (.34 * k, -.05 * k), (.36 * k, .02 * k), (.30 * k, .06 * k)] if U.d < 2 else [(.34 * k, -.10 * k), (.30 * k, .06 * k)], c, y, renk, par, DEMIR, n, n2=4); U.cevir([(.27 * k, .06 * k), (.37 * k, 1.0 * k)] if U.d else [(.27 * k, .06 * k), (.345 * k, .55 * k), (.37 * k, 1.0 * k)], c, y, cam, camp, ISIK, n, ton=0, n2=4)
    U.cevir([(.46 * k, .99 * k), (.42 * k, 1.09 * k), (.24 * k, 1.22 * k), (.10 * k, 1.34 * k), (.11 * k, 1.44 * k), (.0, 1.52 * k)] if U.d == 0 else [(.45 * k, 1.0 * k), (.10 * k, 1.36 * k), (0, 1.5 * k)] if U.d == 1 else [(.45 * k, 1.0 * k), (0, 1.42 * k)], c, y, renk, par, DEMIR, n, n2=4)
    if U.d == 0 and k > .85: # kafes çubukları, iki çember
        for i in range(n): q = (i + .0) / n * 2 * math.pi; w = A3(math.cos(q), 0, math.sin(q)); e, T, B = eksenler(y, A3(0, 0, -1)); w = T * math.cos(q) + B * math.sin(q); U.boru([c + w * .30 * k + y * .02 * k, c + w * .395 * k + y * 1.0 * k], .026 * k, renk, par, DEMIR, 4, False)
        U.cevir([(.365 * k, .50 * k), (.385 * k, .53 * k), (.375 * k, .56 * k)], c, y, renk, par, DEMIR, n)
    U.zorla = z; return U
def fici2(U, c, eksen, r=.34, boy=.95, par='govde.a', renk='mese', serit=None, n=10):
    """az çokgenli fıçı: bir düzey yakınken de hafif"""
    c = np.asarray(c, float); e = birim(np.asarray(eksen, float)); T = np.linspace(0, 1, 3); pr = lambda t: r * (1 - .20 * (t * 2 - 1) ** 2); U.cevir([(pr(t), (t - .5) * boy) for t in T], c, e, renk, par, TAHTA, n, cita=n, n2=5)
    [U.disk(c + e * s * (boy / 2 - .03), e * s, pr(0) * .98, renk_(renk) * .8, par, TAHTA, n) for s in ((1, -1) if abs(e[1]) < .7 else (1,))]
    if U.d < 2: [U.cevir([(pr(t) + .012, (t - .5) * boy - .024), (pr(t) + .012, (t - .5) * boy + .024)], c, e, 'kara', par, DEMIR, n) for t in (.16, .84)]
    if serit: U.cevir([(pr(.40) + .008, -.10 * boy), (pr(.60) + .008, .10 * boy)], c, e, serit, par, BEZ, n, n2=5)
# ================================================================ BARUT MAVNASI (14 m)
MT = Tekne(14, 5.4, 1.12, .62, .62, .42, 5.2, .46, 3.0, .88, .34)
def barut(U):
    G = 'govde.'; ha = lambda z: (np.asarray(z, float) + 7) / 14; T = MT; R = np.random.default_rng(5); bol = np.array([.22, .50, .78]); ads = ['bas', 'orta1_{y}', 'orta2_{y}', 'kic']; pn = lambda t, s: G + ads[int((t > bol).sum())].format(y=yanad(s))
    for s in S1:
        for ic in ((0, 1) if U.d < 2 else (0,)):
            nt, ng = (((19, 7), (12, 5), (7, 4)), ((9, 3), (6, 3), (5, 3)))[ic][U.d]; t = np.linspace(.0, 1, nt) if not ic else np.linspace(.03, .985, nt); g = np.linspace(.0 if not ic else .3, 1, ng) ** .9; P = T.nok(t[None], g[:, None], .14 * ic) * [s, 1, 1]; P[..., 1] = np.maximum(P[..., 1], .05) if ic else P[..., 1]; tc = (t[1:] + t[:-1]) / 2; ad = np.array([[pn(q + (R.random() - .5) * .05 * (U.d == 0), s) for q in tc] for _ in range(ng - 1)], object); U.yuzey(P, renk_('tar') * (1.0 if not ic else .8), 'x', KATRAN, par_izgara=ad)
        if U.d < 2:
            for gg, w, b, rk in ((1., .22, .16, 'gri'), (.80, .16, .12, 'koyu')): t = np.linspace(.004, 1, (13, 7)[U.d]); p = T.nok(t, gg, .02) * [s, 1, 1]; kusakS(U, p, (T.nok(t, gg, -.3) * [s, 1, 1] - p) * [1, .2, 1] + [s * .1, 0, 0], w, b, rk, lambda c: pn(ha(c[2]), s))
    q = T.nok(1., np.linspace(0, 1, 6 if U.d == 0 else 4)); P = np.stack([q * [-1, 1, 1], q * [0, 1, 1], q], 1); U.yuzey(P, 'tarkoyu', G + 'kic', KATRAN)
    def guv(z0, z1, y, par, n, renk): tt = np.linspace(ha(z0), ha(z1), n if U.d == 0 else 2); e = np.maximum(T.en(np.clip(tt, 0, .995), y) - .05, .05); X = np.linspace(-1, 1, 5 if U.d == 0 else 3); U.yuzey(np.stack([np.outer(X, e), np.full((len(X), len(tt)), y), np.tile(T.z(tt), (len(X), 1))], -1), renk, par, KALAS)
    guv(-6.6, -3.9, 1.18, G + 'guvbas', 4, 'gri'); guv(4.1, 6.9, 1.12, G + 'guvkic', 4, 'gri'); guv(-3.9, 4.1, .34, G + 'guvorta', 6, 'koyu'); [U.kiris((-2.3, (y + .34) / 2, z), (2.3, (y + .34) / 2, z), y - .30, .09, 'koyu', p, KALAS, yukari=(0, 0, 1), bol=1) for z, y, p in ((-3.9, 1.16, G + 'guvbas'), (4.1, 1.10, G + 'guvkic'))]
    [[cubuk(U, (s * (float(T.b(ha(z))) - .01), -.15, z), (s * (float(T.b(ha(z))) + .02), 1.28, z), .16, .09, (s, 0, 0), 'kara', G + ('orta1_' if z < 0 else 'orta2_') + yanad(s)) for z in (-4.4, -2.2, 0, 2.2, 4.4)] for s in S1]  # borda demirleri
    for s in S1: U.kiris((s * .62, 1.05, -6.35), (s * .62, 1.86, -6.35), .22, .22, 'koyu', G + 'guvbas', yukari=(0, 0, 1), bol=1); U.kiris((s * .95, 1.0, 6.3), (s * .95, 1.74, 6.3), .20, .20, 'koyu', G + 'guvkic', yukari=(0, 0, 1), bol=1)
    U.kiris((-.95, 1.62, -6.35), (.95, 1.62, -6.35), .16, .14, 'koyu', G + 'guvbas', bol=1); U.halat([(.62 + .17 * math.cos(a) * .9, 1.38 + a * .012, -6.35 + .17 * math.sin(a)) for a in np.linspace(0, 9.4, 8)], .05, par=G + 'guvbas', n=4); U.halat([(-.62, 1.4, -6.45), (-.9, 1.25, -7.2), (-1.3, .4, -8.2), (-1.5, -.6, -9.0)], .035, par=G + 'guvbas')
    # barut fıçıları: başta ve kıçta açıkta, ortada yelken bezinin altında yığın
    R = np.random.default_rng(4); no = 0
    for z in (-3.35, -2.62):
        for x in (-1.62, -.82, .0, .82, 1.62): fici2(U, (x + R.normal(0, .03), .34 + .50, z + R.normal(0, .03)), (0, 1, 0), .37, 1.0, f'fici{no % 5}.{no}', serit='kizilbez' if (no * 7) % 3 == 0 else None, n=9); no += 1
    for x in (-1.2, -.35, .5): fici2(U, (x, 1.84, -3.0), (0, 1, 0), .37, 1.0, f'fici{no % 5}.{no}', serit='kizilbez'); no += 1
    for i, (x, z) in enumerate(((-1.5, 3.55), (-.7, 3.6), (1.35, 3.5))): fici2(U, (x, .84, z), (0, 1, 0), .37, 1.0, f'fici{no % 5}.{no}', serit='kizilbez' if i == 1 else None); no += 1
    X = np.linspace(-1, 1, (12, 7, 4)[U.d]); Z = np.linspace(-2.25, 3.15, (10, 7, 4)[U.d]); x, z = np.meshgrid(X, Z); kab = .13 * abs(np.sin(x * 2.05 * math.pi / .82 * .5)) * abs(np.sin((z + 2.25) * math.pi / .80 * .5)); h = 1.92 * (1 - abs(x) ** 5) ** .5 * ss(3.25, 2.5, z) ** .6 * ss(-2.4, -1.6, z) ** .5; y = .40 + h * (.92 + .10 * np.sin(z * 1.1)) + kab * (h > .6) - .05 * np.sin(x * 9 + z * 4) * (abs(x) > .8); V = np.stack([x * 2.32, np.maximum(y, .42), z], -1)
    kr = renk_('#8f7f63') * np.where((np.arange(len(Z)) % 4 == (2 if U.d < 2 else 1))[:, None, None], [1.15, .16, .10], [1, 1, 1]); U.yuzey(V, np.broadcast_to(kr, V.shape), 'ortu.a', BEZ, ton=.03)
    [U.halat([(s_, .55, z_), (s_ * .95, 1.45, z_), (s_ * .70, 2.10, z_), (0, 2.36, z_), (-s_ * .70, 2.10, z_), (-s_ * .95, 1.45, z_), (-s_, .55, z_)], .035, par='ortu.a', n=4) for z_ in (-1.3, .4, 2.1) for s_ in (2.42,)]
    # kıçta uzun kürek (dümen), fener direği, kızıl tehlike flaması, kova
    U.boru([(.1, 1.95, 5.1), (.12, 1.55, 6.9), (.2, -.35, 10.2)], [.05, .065, .05], 'acik', 'dumen.a', TAHTA, 5); U.kiris((.19, -.05, 9.6), (.24, -.75, 11.0), .55, .06, 'acik', 'dumen.a', bol=1, yukari=(1, .2, 0)); U.kiris((-.32, 1.42, 6.9), (.52, 1.42, 6.9), .16, .20, 'koyu', G + 'guvkic', bol=1)
    U.boru([(-1.75, .9, 6.35), (-1.75, 4.55, 6.35)], [.07, .045], 'koyu', 'direk.a', TAHTA, 5); U.boru([(-1.75, 3.4, 6.35), (-1.75, 3.62, 5.85), (-1.75, 3.55, 5.55)], .022, 'kara', 'direk.a', DEMIR, 4, False); fener(U, (-1.75, 2.72, 5.55), .50, 'direk.a', 'direk.cam', CAMK); U.bez(lambda u, v: np.stack([-1.75 + .05 * np.sin(u * 7), 4.50 - .10 * u - .62 * v * (1 - .5 * u), 6.35 + 2.3 * u], -1), 7, 3, 'kizilbez', 'direk.a', lambda u, v: u * .8); U.cevir([(.15, 0), (.19, .30)], (1.5, 1.14, 5.3), (0, 1, 0), 'koyu', G + 'guvkic', TAHTA, 8)
    U.kiris((2.1, .40, -1.9), (2.1, 1.45, -3.7), .10, .05, 'gri', G + 'guvorta', bol=1); [halka(U, (s * 2.78, .75, z), (s, 0, 0), .30, G + ('orta1_' if z < 0 else 'orta2_') + yanad(s)) for s in S1 for z in (-1.1,)]
def halka(U, c, n, r, par, renk='halat'):
    """borda yastığı: kalın halat simit"""
    if U.d == 2: return
    n, y, u = eksenler(n); q = np.linspace(0, 2 * math.pi, 8 if U.d == 0 else 6); U.boru(np.asarray(c) + y * np.cos(q)[:, None] * r + u * np.sin(q)[:, None] * r, r * .33, renk, par, HALAT, 4 if U.d == 0 else 3, False)
# ================================================================ ÇANLI ŞAMANDIRA
def samandira(U):
    G = 'govde.a'; U.zorla = U.d < 2; y = A3(0, 1, 0); U.cevir([(.35, -1.25), (1.12, -.65), (1.34, .10), (1.18, .62), (.80, .82)] if U.d < 2 else [(.5, -1.0), (1.32, .0), (.95, .75)], (0, 0, 0), y, 'tar', G, KATRAN, 14, n2=7); U.disk((0, .82, 0), y, .82, 'tarkoyu', G, KATRAN, 12)
    if U.d < 2: [U.cevir([(r + .03, h - .07), (r + .02, h + .07)], (0, 0, 0), y, 'kara', G, DEMIR, 14) for r, h in ((1.33, .16), (1.20, .58))]
    for i in range(4): # dört ayaklı demir kafes
        a = i * math.pi / 2 + math.pi / 4; w = A3(math.cos(a), 0, math.sin(a)); w2 = A3(math.cos(a + math.pi / 2), 0, math.sin(a + math.pi / 2)); P = [w * 1.02 + y * .60, w * .78 + y * 2.2, w * .40 + y * 3.65]; U.boru(P, [.055, .048, .040], 'kara', G, DEMIR, 5 if U.d == 0 else 3, False)
        if U.d < 2: [U.boru([w * r + y * h, w2 * r + y * h], .030, 'kara', G, DEMIR, 4, False) for r, h in ((.82, 2.02), (.44, 3.52))]
        if U.d == 0: U.boru([w * .97 + y * .95, w2 * .84 + y * 1.95], .022, 'kara', G, DEMIR, 4, False)
    U.kiris((-.62, 2.02, 0), (.62, 2.02, 0), .07, .10, 'kara', G, DEMIR, bol=1); U.cevir([(.02, .0), (.17, -.03), (.23, -.18), (.27, -.48), (.40, -.72), (.24, -.44)] if U.d == 0 else [(.05, 0), (.20, -.10), (.25, -.42), (.40, -.72)], (0, 1.94, 0), y, 'tunc', 'can.a', DEMIR, 11, n2=6)
    U.boru([(0, 1.80, 0), (0, 1.16, 0)], .022, 'demir', 'tokmak.a', DEMIR, 4, False); U.cevir([(0, .09), (.085, .03), (.085, -.03), (0, -.09)], (0, 1.12, 0), y, 'demir', 'tokmak.a', DEMIR, 7, n2=4)
    U.cevir([(.52, 0), (.52, .06)], (0, 3.62, 0), y, 'kara', G, DEMIR, 12, n2=5); U.disk((0, 3.68, 0), y, .52, 'kara', G, DEMIR, 12); fener(U, (0, 3.82, 0), .92, G, 'cam.a'); U.boru([(0, 5.18, 0), (0, 5.62, 0)], .022, 'kara', G, DEMIR, 4, False); U.zorla = False
    zincir2(U, [(0, -1.2, 0), (.1, -2.0, .1), (.35, -3.2, .3)], .62, .055, G) if U.d == 0 else None
# ================================================================ YUMURTA SANDIĞI (köpüğün içinde yüzer)
def kasa(U):
    G = 'govde.a'; w, d, h = 1.32, 1.02, .98; rn = np.random.default_rng(8); U.don = (np.eye(3), A3(0, .40, 0))  # fıçılar sandığı suyun üstünde tutar
    for s in S1:
        for i in range(4): y = -.42 + i * .30; ek = rn.uniform(-.25, .06) if i == 3 else 0; cubuk(U, (s * (w - .03), y, -d - .06), (s * (w - .03), y, d + .06 + ek * 2), .27, .06, (s, 0, 0), 'mese' if (i + s) % 2 else 'koyu', G, KALAS, arka=True); cubuk(U, (-w - .06 - ek, y, s * (d - .03)), (w + .06, y, s * (d - .03)), .27, .06, (0, 0, s), 'koyu' if (i + s) % 2 else 'mese', G, KALAS, arka=True)
        for z in (-1, 1): U.kiris((s * (w - .07), -.58, z * (d - .07)), (s * (w - .07), .70 + .12 * z * s, z * (d - .07)), .13, .13, 'koyu', G, yukari=(0, 0, 1), bol=1); cubuk(U, (s * (w + .02), -.62, z * (d - .12)), (s * (w + .02), -.38, z * (d - .12)), .24, .03, (s, 0, 0), 'kara', G)
        fici2(U, (s * (w + .42), -.06, .05), (0, .04, 1), .36, 1.25, G, 'koyu', n=9); [U.halat([(s * (w - .02), .30, z), (s * (w + .45), .40, z), (s * (w + .80), -.02, z), (s * (w + .46), -.46, z), (s * (w - .02), -.36, z)], .032, par=G) for z in (-.32, .40)]
    U.kiris((0, -.56, -d), (0, -.56, d), 2 * w, .06, 'koyu', G, KALAS, bol=1); U.kiris((-w - .1, .74, -d + .1), (-w + .55, 1.10, -d - .35), .28, .05, 'mese', G, KALAS, bol=1); U.zorla = True
    U.cevir([(1.16, .0), (.92, .30), (.50, .16), (.36, .02)] if U.d < 2 else [(1.1, .05), (.4, .2)], (0, -.12, 0), (0, 1, 0), '#a5813f', G, BEZ, 12, n2=6)
    for i in range((34, 12, 0)[U.d]): a = rn.uniform(0, 6.283); q = A3(math.cos(a), 0, math.sin(a) * .8); u = A3(-q[2], 0, q[0]); c = q * rn.uniform(.55, 1.12) + [0, .05 + rn.uniform(0, .24), 0]; cubuk(U, c - u * .30 + [0, rn.uniform(-.05, .12), 0], c + u * .30 + [0, rn.uniform(-.05, .12), 0], .07, .03, (0, 1, 0), '#c9a25a' if i % 3 else '#a78345', G, BEZ, uclar=False)
    U.zorla = False; U.don = None
# ================================================================ AĞLAR (gülleli; uçarken açılır, tutunca sarar)
def _ag(U, f, uz, n, gulle, boya='halat'):
    """ağ: gözleri gölgelendiricide açılan örtü (kat AG; uv birimi iki göz = 0,9 m), kalın kenar halatı, uçlarında demir gülleler. f(açı, r 0-1) -> nokta; uz(açı, r) -> örgünün düz yer ölçüsü (m)"""
    U.zorla = True; na, nr = n[U.d]; a = np.linspace(0, 2 * math.pi, na + 1); r = np.linspace(0, 1, nr + 1); A, R_ = np.meshgrid(a, r, indexing='ij'); P = f(A, R_); q = uz(A, R_); e = 1e-3
    N = birim(np.cross(f(A + e, np.maximum(R_, .02)) - f(A - e, np.maximum(R_, .02)), f(A, np.minimum(R_ + e, 1)) - f(A, np.maximum(R_ - e, 0)))); F = [z for i in range(na) for k in range(nr) for z in ([((i, k), (i + 1, k + 1), (i, k + 1))] + ([((i, k), (i + 1, k), (i + 1, k + 1))] if k else []))]; ix = lambda t: t[0] * (nr + 1) + t[1]
    U.koy(P.reshape(-1, 3), np.array([[ix(t) for t in z] for z in F]), N.reshape(-1, 3), (8 + q / .9).reshape(-1, 2), AG, renk_(boya), 'govde.a', ton=.05); U.P[-1]['kumas'] = (R_ * (1 - R_)).reshape(-1) * 1.9  # kenarı halattan ayrılmasın
    b = np.linspace(0, 2 * math.pi, gulle * (4, 2, 1)[U.d] + 1); U.boru(f(b, np.ones(len(b))), (.050, .060, .085)[U.d], boya, 'govde.a', HALAT, 3, False)
    for c in f(np.arange(gulle) / gulle * 2 * math.pi, np.ones(gulle)): U.cevir([(0, .25), (.19, .13), (.19, -.13), (0, -.25)] if U.d == 0 else [(0, .24), (.20, 0), (0, -.24)], c, (.2, 1, .1), 'kara', 'govde.a', DEMIR, 7 if U.d == 0 else 5 if U.d == 1 else 4, n2=3)
    U.zorla = False
GUL = 9; _sal = lambda a: abs(np.sin(a * GUL / 2)) # güllelerin arası içeri ve geri kaçar
def ag(U):
    """uçan ağ: gülleler önde çeker, örtü arkada paraşüt gibi şişer; ortasında düğüm ve kuyruk halatı"""
    kat = lambda a, r: r * (1 - .115 * _sal(a) * r ** 3) * (1 + .05 * np.sin(a * 2 + .7) + .035 * np.sin(a * 3 + 2)); f = lambda a, r: np.stack([np.cos(a) * kat(a, r) * 4.25, np.sin(a) * kat(a, r) * 4.25, 2.15 - 3.25 * np.asarray(r) ** 1.75 + .62 * _sal(a) * np.asarray(r) ** 3 + .16 * np.sin(a * 5 + 1) * r + .10 * np.sin(a * 3 + np.asarray(r) * 7) * r], -1)
    _ag(U, f, lambda a, r: np.stack([np.cos(a) * r * 5.2, np.sin(a) * r * 5.2], -1), ((27, 5), (18, 3), (9, 2)), GUL); U.zorla = True
    if U.d < 2: U.cevir([(0, .16), (.15, .05), (.13, -.10), (0, -.16)], (0, 0, 2.2), (0, 0, 1), 'halat', 'govde.a', HALAT, 6, n2=3); U.boru([(0, 0, 2.2), (.10, -.12, 2.9), (-.12, -.05, 3.7), (.10, .22, 4.5)], .040, 'halat', 'govde.a', HALAT, 3, False)
    U.zorla = False
def agsarili(U):
    """ejderin üstüne çökmüş ağ: sırtı ve toplanmış kanatları örter, yanlardan sarkar, gülleler altta salınır"""
    def f(a, r):
        a, r = np.asarray(a, float), np.asarray(r, float); th = 1.98 * r ** .92; y = np.cos(th); u = np.sin(np.minimum(th, 1.9)); dal = .13 * np.sin(a * 6 + 1.) * r + .09 * np.sin(a * 11 + r * 5) * r ** 2
        return np.stack([np.cos(a) * u * (2.75 + dal), 1.72 * y - .10 + .30 * _sal(a) * r ** 4 + dal * .5, np.sin(a) * u * (3.75 + dal)], -1)
    _ag(U, f, lambda a, r: np.stack([np.cos(a) * r * 5.6, np.sin(a) * r * 6.4], -1), ((27, 6), (18, 4), (9, 2)), GUL)
# ================================================================ kayıt
TUR = dict(barut=barut, samandira=samandira, kasa=kasa, ag=ag, agsarili=agsarili); OLCEK = dict(barut=1.0, demirnine=2.6)
def yap(ad, tur=None, bak_=True, duzey=(0, 1, 2), ao_uz=1.6, **bk):
    import time; t = time.time(); O = {}; f = tur or TUR[ad]
    for d in duzey:
        U = Usta(ad, d, olcek=OLCEK.get(ad, 1.)); f(U); D = U.bitir(ao_uz=ao_uz, ao_n=36); O.update({f'{k}{d}': v for k, v in D.items()}); a = (D['kat'] == ISIK) | (D['kat'] == ICISIK) | (D['kat'] == PENC); O[f'ao{d}'][a] = 1.
        if bak_: onizle2(D, LEJ + f'm{d}.png', **dict(dict(boy=520, en=640, egim=(12, 34)), **bk))
    np.savez(LEJ + f'arac_{ad}.npz', **{k: (v.astype('U') if v.dtype == object else v) for k, v in O.items()}); print(f'  {ad}:', ' '.join(f"L{d} {len(O[f'F{d}'])} üçgen {len(O[f'V{d}'])} köşe" for d in duzey), 'parça', len(set(O['par0']) | set(O['par20'])), f'{time.time() - t:.1f} sn', flush=True)
    if bak_:
        from PIL import Image; I = [Image.open(LEJ + f'm{d}.png') for d in duzey]; X = Image.new('RGB', (I[0].width, I[0].height + (I[1].height // 2 if len(I) > 1 else 0))); X.paste(I[0], (0, 0)); [X.paste(q.resize((q.width // 2, q.height // 2)), (k * I[0].width // 2, I[0].height)) for k, q in enumerate(I[1:])]; X.save(LEJ + f'arac_{ad}.png')
def hizli(ad, d=0, tur=None, **bk):
    import time; t = time.time(); U = Usta(ad, d, olcek=OLCEK.get(ad, 1.)); (tur or TUR[ad])(U); U_ = __import__('ortak'); V, F, e = birles([(p['V'], p['F'], {k: p[k] for k in ('N', 'uv', 'kat', 'renk', 'par')}) for p in U.P]); say = {}; [say.__setitem__(p['par'][0], say.get(p['par'][0], 0) + len(p['F'])) for p in U.P]; D = dict(V=V, F=F, ao=np.ones(len(V)), **e); onizle2(D, LEJ + f'h_{ad}.png', **dict(dict(boy=520, en=640, egim=(12, 34)), **bk)); print(ad, 'd', d, len(F), 'üçgen', len(V), 'köşe', len(set(e['par'])), 'parça', f'{time.time() - t:.1f} sn', sorted(say.items(), key=lambda x: -x[1])[:14]); return D
RENKB = np.array([[.30, .20, .13], [.27, .18, .12], [.30, .31, .32], [.62, .55, .42], [.36, .27, .15], [.40, .38, .34], [.060, .046, .038], [.15, .155, .165], [.05, .05, .055], [.05, .05, .055], [2., 2., 2.], [1.4, 1.4, 1.4], [.62, .55, .42], [2., 2., 2.], [.36, .27, .15]])
def onizle2(D, yol, acilar=(35, 145), **k):
    c = D['renk'] * RENKB[D['kat'].astype(int)] * (.25 + .75 * D['ao'])[:, None]; m = (D['kat'] == DEMIR) | (D['kat'] == PLAKA); return bak(yol, D['V'], D['F'], np.clip(c, 0, 1.5), N=birim(D['N']), metal=m * .55, puruz=np.where(m, .45, .8), acilar=acilar, yukseklik=k.pop('yuk', max(np.ptp(D['V'], axis=0).max() * .80, np.ptp(D['V'][:, 1]) * 1.1)), zemin=k.pop('zemin', False), **k)
# tür bilgisi (biçim: makineler.py BILGI). kutu: çarpışma ve ışın; alev: yanınca ateşin yerleri [x, y, z, r]; yer: [x, y, z, yon]
BILGI = dict(
    barut=dict(can=30, r=7.6, h=4.6, adet=5, su=1, kati=1, patlar=1, boyut=[14, 5.4, 2.4], kutu=[[0, .6, 0, 2.6, .9, 6.6], [0, 1.6, .3, 2.2, 1.0, 2.9]], alev=[[0, 1.9, .4, 1.8], [0, 1.4, -3.0, 1.3], [.4, 1.3, 5.2, 1.0]], yer=dict(okcu=[[1.45, 1.18, -5.35, .5], [.95, 1.12, 5.6, 2.7]], fener=[[-1.75, 2.98, 5.55]], yuk=[[0, 1.4, 0]]), yanSure=5),
    samandira=dict(can=60, r=1.7, h=5.6, adet=8, su=1, kati=1, boyut=[2.9, 2.9, 3.2], kutu=[[0, .2, 0, 1.2, .9, 1.2], [0, 2.4, 0, .7, 1.6, .7]], alev=[[0, 1.2, 0, .7]], yer=dict(fener=[[0, 4.3, 0]]), yanSure=14),
    kasa=dict(can=999, r=2.4, h=1.3, adet=2, su=1, boyut=[2.6, 3.0, 3.6], kutu=[[0, 0, 0, 1.8, .7, 1.1]], yer=dict(yuk=[[0, .36, 0]]), ekY=.36),
    ag=dict(mermi=1, r=4.6, h=2., adet=8, ince=0, acilir=.5), agsarili=dict(mermi=1, r=5.6, h=3., adet=3, ince=0))
GIZLI = ('.ip', 'halat.', 'cam.')
KUTU = [-40., -16., -40., 80.]
SIRA = ['demirnine', 'barut', 'samandira', 'kasa', 'balina', 'ag', 'agsarili']
def topla():
    import gzip; Bf = [dict(p=[], n=[], t=[], c=[], k=[], i=[]) for _ in range(3)]; nv, ni = [0] * 3, [0] * 3; T = {}; K0, K1 = A3(*KUTU[:3]), KUTU[3]
    import importlib
    for m in ('liman_nine', 'liman_balina'):
        try: BILGI.update(importlib.import_module(m).BILGI)
        except ModuleNotFoundError: print('  yok:', m)
    for ad in SIRA:
        if not os.path.exists(LEJ + f'arac_{ad}.npz'): print('  yok:', ad); continue
        D = np.load(LEJ + f'arac_{ad}.npz'); parca = sorted(set(D['par0']) | set(D['par20']) | set(D['par1']) | set(D['par2'])); grup = []
        for q in parca: g = q.split('.')[0]; grup.append(g) if g not in grup else None
        assert len(parca) <= 250, (ad, len(parca)); P = []; V, pr = D['V0'], D['par0']; b = dict(BILGI.get(ad, {})); sab = b.pop('sabitParca', ()); batar = b.pop('batan', {})
        for q in parca:
            v = V[pr == q]; v = v if len(v) else V[D['par20'] == q]; v = v if len(v) else D['V1'][D['par1'] == q]; lo, hi = v.min(0), v.max(0); e = hi - lo; r = float(np.linalg.norm(e) * .42); o = dict(ad=q, g=grup.index(q.split('.')[0]), m=((lo + hi) / 2).round(3).tolist(), r=round(r, 3), e=int(e.argmin()), i=round(float(e.min()) / 2, 3), a=round(float(np.clip(.55 + r * .55, .6, 4)), 2))
            if any(z in q for z in GIZLI): o['gizli'] = 1
            if q in sab: o['sabit'] = 1
            for z, w in batar.items(): o.update(bat=w) if q.startswith(z) else None
            if '_ye' in q: o['yd'] = [round(float(lo[1]), 2), round(float(hi[1]), 2)]
            P.append(o)
        ix = {q: i for i, q in enumerate(parca)}; lod = []
        for d in range(3):
            v, f = D[f'V{d}'], D[f'F{d}']; n = len(v); q = np.round((v - K0) / K1 * 65535); assert q.min() >= 0 and q.max() <= 65535, (ad, v.min(0), v.max(0)); w2 = np.round(np.clip(D[f'w2{d}'], 0, 1) * 255); z = Bf[d]; uv = D[f'uv{d}'] / 16; assert uv.min() >= -1e-6 and uv.max() <= 1, (ad, d, uv.min(), uv.max())
            z['p'].append(np.concatenate([q, np.zeros((n, 1))], 1).astype('u2')); z['n'].append(np.concatenate([np.round(np.clip(D[f'N{d}'], -1, 1) * 127), D[f'kat{d}'][:, None]], 1).astype('i1')); z['t'].append(np.round(np.clip(uv, 0, 1) * 65535).astype('u2')); z['c'].append(np.round(np.concatenate([np.sqrt(np.clip(D[f'renk{d}'] / 2, 0, 1)), np.clip(D[f'ao{d}'], 0, 1)[:, None]], 1) * 255).astype('u1')); z['k'].append(np.stack([[ix[a] for a in D[f'par{d}']], [ix[a] for a in D[f'par2{d}']], w2, np.round(np.clip(D[f'kumas{d}'], 0, 1) * 255)], 1).astype('u1')); z['i'].append(f.ravel() + nv[d]); lod.append([ni[d], int(f.size)]); nv[d] += n; ni[d] += f.size
        T[ad] = dict(b, grup=grup, parca=P, lod=lod); print(f"  {ad}: üçgen {[x[1] // 3 for x in lod]}, parça {len(parca)}, grup {len(grup)}")
    Z = {}
    for d in range(3): Z.update({f'{k}{d}': np.concatenate(a).astype('u4' if nv[d] > 65535 else 'u2') if k == 'i' else np.concatenate(a) for k, a in Bf[d].items()})
    y = OYUN + 'veri/arac_liman.kkv'; kkv.yaz(y, dict(kutu=KUTU, tur=T), fark=tuple(f'{k}{d}' for k in 'pnti' for d in range(3)), **Z); print('arac_liman.kkv', os.path.getsize(y) // 1024, 'KB, gz', len(gzip.compress(open(y, 'rb').read(), 6)) // 1024, 'köşe', nv, 'üçgen', [x // 3 for x in ni])
if __name__ == '__main__':
    if sys.argv[1] == 'topla': topla()
    elif 'hizli' in sys.argv: [hizli(a) for a in sys.argv[1].split(',')]   # yalnız önizleme: örtülme yok, dosya yok
    else: [yap(a) for a in sys.argv[1].split(',')]
