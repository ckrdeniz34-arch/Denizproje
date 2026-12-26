"""Ayrı parçalar: boynuzlar, dişler, tırnaklar, dil, gözler, sırt levhaları, kuyruk yaprağı. Sağ yarı yapılır, aynalanır; boynuz ve levhada küçük bakışımsızlık."""
from alet import *
import kafa as kf
TIP = dict(boynuz=10, levha=11, dis=12, pence=13, dil=14, goz=15)
class Parca:
    def __init__(s): s.L = []
    def ekle(s, V, F, kok, tip, kemik, ad='', kb=None, ka=None):  # kemik: tek kemik adı ya da hazır kb/ka
        n = len(V); V = np.asarray(V, float); m = V.mean(0); hac = ((V[F[:, 0]] - m) * np.cross(V[F[:, 1]] - m, V[F[:, 2]] - m)).sum(); F = F if hac > 0 else F[:, ::-1]
        if kb is None: kb = np.zeros((n, 4), np.int32); kb[:, 0] = KN[kemik]; ka = np.zeros((n, 4), np.float32); ka[:, 0] = 1
        s.L.append(dict(v=np.asarray(V, float), f=np.asarray(F, np.int64), kok=np.asarray(kok, float), tip=np.full(n, TIP[tip]), kb=kb, ka=ka, ad=ad or tip)); return s
    def ayna(s, V, F, kok, tip, kemik, ad=''):  # sağ ve sol
        s.ekle(V, F, kok, tip, kemik, ad); s.ekle(V * [-1, 1, 1], F[:, ::-1], kok, tip, kemik[:-2] + '_l' if kemik.endswith('_r') else kemik, ad); return s
    def birles(s):
        n = 0; F = []
        for p in s.L: F.append(p['f'] + n); n += len(p['v'])
        return dict(v=np.concatenate([p['v'] for p in s.L]), f=np.concatenate(F), **{k: np.concatenate([p[k] for p in s.L]) for k in ('kok', 'tip', 'kb', 'ka')}, no=np.concatenate([np.full(len(p['v']), i) for i, p in enumerate(s.L)]))
def cati(P, n):  # eğri ve dönmesiz çatı (paralel taşıma)
    C = egri(P, n); T = birim(np.gradient(C, axis=0)); u = np.array([0, 1., 0]) if abs(T[0, 1]) < .8 else np.array([0, 0, -1.]); U = []
    for i in range(n): u = birim(u - T[i] * (u @ T[i])); U.append(u)
    return C, T, np.array(U), np.cross(T, np.array(U))
def koni(P, r, n=24, m=40, basik=1., dalga=None, yon=None):
    """eğri boyunca kapalı koni; r(t) yarıçap, basik: yan/yukarı oranı, dalga(t, a) yarıçap çarpanı"""
    C, T, U, W = cati(P, m)
    if yon is not None: U = birim(np.asarray(yon) - T * (T @ np.asarray(yon))[:, None]); W = np.cross(T, U)
    t = np.linspace(0, 1, m); a = np.arange(n) / n * 2 * np.pi; R = r(t)[:, None] * np.ones(n)
    if dalga is not None: R = R * dalga(t[:, None], a[None])
    V = C[:, None] + U[:, None] * (R * np.cos(a))[..., None] + W[:, None] * (R * np.sin(a) * basik)[..., None]; V = V.reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); A = i * n + j; B = i * n + (j + 1) % n; F = np.concatenate([np.stack([A, B, B + n], -1).reshape(-1, 3), np.stack([A, B + n, A + n], -1).reshape(-1, 3)])
    V = np.concatenate([V, C[:1], C[-1:] + T[-1:] * r(t[-1:])[0] * .8]); k = m * n; j = np.arange(n); F = np.concatenate([F, np.stack([np.full(n, k), (j + 1) % n, j], 1), np.stack([np.full(n, k + 1), (m - 1) * n + j, (m - 1) * n + (j + 1) % n], 1)]); return V, F, np.r_[np.repeat(t, n), 0, 1]
def gurul(x, tohum):  # ucuz yumuşak 1B gürültü
    r = np.random.default_rng(tohum); return sum(np.sin(x * r.uniform(3, 9) * 2 ** o + r.uniform(0, 6.3)) / 2 ** o for o in range(4)) / 1.9

def boynuz(P, r0, L_halka, tohum, m=230, n=40, basik=.86, gom=.12):
    """halkalı, boyuna çizgili boynuz"""
    r = lambda t: r0 * np.maximum((1 - t) ** .78 * (1 + .10 * np.exp(-((t - gom) / .07) ** 2)), .012)
    boy = np.linalg.norm(np.diff(egri(P, 60), axis=0), axis=1).sum()
    def dalga(t, a):
        s = t * boy; f = s / L_halka + .35 * gurul(s * 1.1, tohum) + .04 * np.sin(2 * a + 1) ; h = f - np.floor(f); hal = np.clip(1 - h, 0, 1) ** 1.5 * np.minimum(h / .12, 1)  # testere halka: önü dik, arkası yatık
        g = kay(gom * .6, gom * 1.4, t) * (1 - kay(.55, .85, t)); ciz = .016 * np.sin(a * 9 + 2 * gurul(s, tohum + 1)) + .008 * np.sin(a * 17 + 3 * gurul(s * 1.3, tohum + 2)); tri = .05 * np.cos(3 * a + .4)
        return 1 + .10 * hal * g - .02 * g + ciz * (1 - .5 * t) + tri * (1 - t) + .02 * gurul(s * 2, tohum + 3)
    return koni(P, r, n, m, basik, dalga)
def dis(kok_, uc, r, egim=.12, yon=(0, 0, 1)):
    """hafif geriye kıvrık, iki kenarı keskin diş; kok_: diş etindeki kök"""
    a, b = np.asarray(kok_, float), np.asarray(uc, float); L = np.linalg.norm(b - a); P = [a, a + (b - a) * .5 - np.asarray(yon) * L * egim, b]
    return koni(P, lambda t: r * np.maximum((1 - t ** 1.7) * (1 - .10 * np.exp(-(t / .12) ** 2)), .03), 12, 14, .72, lambda t, x: 1 + .05 * np.cos(2 * x), yon=yon)
def pence(P, r, m=34, n=18):
    """yanlardan basık, altı oluklu kıvrık tırnak"""
    return koni(P, lambda t: r * np.maximum((1 - t ** 1.45) * (1 + .12 * np.exp(-((t - .1) / .1) ** 2)), .02), n, m, .70, lambda t, a: 1 - .16 * np.exp(-((np.abs(np.abs(a - np.pi)) - .0) / .42) ** 2) * (1 - t) + .03 * np.sin(38 * t) * (1 - t) ** 2, yon=(0, 1, 0))

def goz():
    """göz küresi: saydam tabaka kabarığı, iris çanağı, oyulmuş dikey göz bebeği"""
    n, m = 84, 72; G, R = kf.GOZ, kf.GR - .001; ph = np.pi * np.linspace(0, 1, m) ** 1.30; a = np.arange(n) / n * 2 * np.pi; r = R * (1 + .040 * np.exp(-(ph / .62) ** 4)); r = r - .0011 * np.exp(-((ph - .72) / .05) ** 2); rr = r[:, None] * np.ones(n); s_, u_ = np.sin(ph)[:, None] * np.cos(a), np.sin(ph)[:, None] * np.sin(a)
    rr = rr + (ph[:, None] < .70) * (.00035 * np.sin(a * 34 + 3 * np.sin(a * 5)) * kay(.12, .3, ph)[:, None]); rr = rr - .0032 * kay(.135, .075, np.abs(s_) / np.sqrt(np.clip(1 - (u_ / .60) ** 2, .02, 1))) * (np.abs(u_) < .60) * (ph[:, None] < 1.2)
    V = G + (rr * np.cos(ph)[:, None])[..., None] * kf.gf + rr[..., None] * (s_[..., None] * kf.gs + u_[..., None] * kf.gu); V = V.reshape(-1, 3); i, j = np.meshgrid(np.arange(m - 1), np.arange(n), indexing='ij'); A = i * n + j; B = i * n + (j + 1) % n
    F = np.concatenate([np.stack([A, A + n, B + n], -1).reshape(-1, 3), np.stack([A, B + n, B], -1).reshape(-1, 3)]); F = np.where(F < n, 0, np.where(F >= (m - 1) * n, (m - 1) * n, F)); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; k = np.repeat(ph / np.pi, n); V, F, k = sadelestir(V, F, k); return V, F, k

BUYUK = [(.195, 2.10, -6.56), (.232, 2.255, -6.32), (.300, 2.405, -5.98), (.372, 2.515, -5.56), (.430, 2.63, -5.13), (.445, 2.80, -4.80)]
YAN = [([(.30, 1.985, -6.47), (.365, 2.02, -6.25), (.455, 2.065, -5.99), (.515, 2.14, -5.74)], .060), ([(.30, 1.81, -6.42), (.38, 1.797, -6.20), (.455, 1.795, -5.99), (.505, 1.835, -5.80)], .052), ([(.225, 1.505, -6.46), (.305, 1.472, -6.24), (.360, 1.462, -6.07), (.395, 1.485, -5.93)], .044)]
def bas_parcalari(p):
    for s, S in ((1, 'r'), (-1, 'l')):
        P = np.array(BUYUK) * [s, 1, 1]; r = np.random.default_rng(5 if s > 0 else 9); P[3:] += r.normal(0, .012, (len(P) - 3, 3)); V, F, k = boynuz(P, .098, .052, 11 if s > 0 else 23); F = F; p.ekle(V, F, k, 'boynuz', 'kafa')
        for i, (Q, rr) in enumerate(YAN): V, F, k = boynuz(np.array(Q) * [s, 1, 1] + r.normal(0, .004, (len(Q), 3)), rr, .034, 31 + i * 7 + (s > 0), 80, 26, .85, .25); p.ekle(V, F, k, 'boynuz', 'cene' if i == 2 else 'kafa')
    V, F, k = goz(); p.ayna(V, F, k, 'goz', 'goz_r'); disler(p); return p
def ayak_parcalari(p):
    import govde as gv
    for on, o in (('on', 1.06), ('ar', 1.20)):
        for i in range(4):
            _, T, d, L = gv.parmak_yolu(on, i); T = np.array(T); T[1:, 1] += [.012, .004, -.004]; V, F, k = pence(T, .043 * o * (1.12 if i == 1 else 1)); p.ayna(V, F, k, 'pence', f'{on}p{i + 1}_r')
    return p
UST_DIS = [(-7.885, .045, .019), (-7.835, .058, .022), (-7.775, .070, .025), (-7.705, .050, .021), (-7.545, .062, .023), (-7.470, .098, .030), (-7.385, .125, .035), (-7.295, .092, .030), (-7.215, .068, .025), (-7.140, .078, .026), (-7.065, .060, .023), (-6.995, .050, .021), (-6.930, .040, .018), (-6.870, .030, .015)]
ALT_DIS = [(-7.745, .040, .016), (-7.695, .050, .019), (-7.622, .108, .030), (-7.55, .045, .019), (-7.47, .040, .018), (-7.38, .042, .019), (-7.29, .050, .020), (-7.20, .050, .020), (-7.11, .044, .019), (-7.03, .038, .017), (-6.95, .032, .015)]
def disler(p):
    for z, L, r in UST_DIS:
        d, i, g = kf.Ust.hat(9, z), kf.Ust.hat(10, z), kf.Ust.hat(8, z); x, y = (d + i) * .5; x = d[0] * .38 + i[0] * .62; dz = .004; te = birim(np.append(kf.Ust.hat(9, z + dz) - kf.Ust.hat(9, z - dz), 2 * dz)); dis_ = birim(np.array([te[2], 0, -te[0]])); V, F, k = dis([x, y + .040, z], np.array([x, y - L, z + L * .16]) + dis_ * L * .10, r, yon=te); p.ayna(V, F, k, 'dis', 'kafa')
    for z, L, r in ALT_DIS:
        d, i = kf.Alt.hat(4, z), kf.Alt.hat(3, z); x = d[0] * (.45 if L < .09 else .9) + i[0] * (.55 if L < .09 else .1); y = max(d[1], i[1]); dz = .004; te = birim(np.append(kf.Alt.hat(4, z + dz) - kf.Alt.hat(4, z - dz), 2 * dz)); V, F, k = dis([x, y - .035, z], [x + (.046 if L > .09 else 0), y + L, z + L * .2], r, yon=te); p.ayna(V, F, k, 'dis', 'cene')

def bez(P, t): P = np.asarray(P, float); t = np.asarray(t)[:, None]; return (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t * t * P[2] + t ** 3 * P[3]
def levha(b, h, k, tohum, nv=26, nu=17, gom=.07, yat=.42):
    """geriye yatık bıçak levha; yerel eksen: s (kuyruğa), y (yukarı), x (yan). Kenarları kırık, büyüme çizgili"""
    r = np.random.default_rng(tohum); tip = b / 2 + yat * h; v = np.linspace(0, 1, nv) ** .92; on = bez([(-b / 2, 0), (-b * .34, h * .58), (tip * .34, h * .98), (tip, h)], v); ar = bez([(b / 2, 0), (b * .47, h * .30), (b * .56, h * .66), (tip, h)], v)
    # kırıklar: iki kenarda birkaç çentik
    cen = lambda n, g: sum(r.uniform(.4, 1) * np.exp(-((v - r.uniform(.25, .92)) / r.uniform(.018, .05)) ** 2) for _ in range(n)) * g; w = np.linalg.norm(ar - on, axis=1, keepdims=True); y_ = (ar - on) / np.maximum(w, 1e-6); on = on + y_ * (np.minimum(cen(1, .022 * b), .25 * w[:, 0]))[:, None]; ar = ar - y_ * (np.minimum(cen(2, .042 * b), .25 * w[:, 0]))[:, None]
    u = .5 - .5 * np.cos(np.linspace(0, np.pi, nu)); S = on[:, None] * (1 - u)[None, :, None] + ar[:, None] * u[None, :, None]; mer = 1 - np.abs(np.clip(u, 0, 1) ** .80 * 2 - 1) ** 1.25; T = .5 * k * (1 - v ** 1.8 * .92)[:, None] * mer[None]
    e = np.minimum(np.minimum(u, 1 - u)[None] * w, (1 - v)[:, None] * h * .7 + .01) ; ec = e / (.012 + .02 * h) * 2.0 + 1.1 * np.sin(v[:, None] * 5 + r.uniform(0, 6)) + r.uniform(0, 6); cz = (np.abs(np.sin(ec * .5)) - .6) * .085 * k + np.sin(u[None] * 19 + 4 * v[:, None] + r.uniform(0, 6)) * .022 * k + np.sin(u[None] * 7 + 9 * v[:, None] + r.uniform(0, 6)) * .045 * k; T = np.maximum(T + cz * mer[None] * (1 - v)[:, None] ** .4, 0) + .0012; egr = r.normal(0, .035) * h * v[:, None] ** 2
    X = np.stack([np.stack([T + egr, S[..., 1], S[..., 0]], -1), np.stack([-T + egr, S[..., 1], S[..., 0]], -1)]); X[1, :, 0] = X[0, :, 0] = .5 * (X[0, :, 0] + X[1, :, 0]); X[1, :, -1] = X[0, :, -1] = .5 * (X[0, :, -1] + X[1, :, -1])
    # gömülü dip halkası
    D = X[:, :1].copy(); D[..., 1] -= gom; D[..., 0] *= .8; X = np.concatenate([D, X], 1); m = nv + 1; idx = np.arange(m * nu).reshape(m, nu); idy = idx + m * nu; idy[:, 0] = idx[:, 0]; idy[:, -1] = idx[:, -1]; X[:, -1] = X[:, -1].reshape(-1, 3).mean(0); idx[-1] = idy[-1] = idx[-1, 0]; F = []
    for I, ters in ((idx, False), (idy, True)):
        a, b_, c, d = I[:-1, :-1].ravel(), I[:-1, 1:].ravel(), I[1:, 1:].ravel(), I[1:, :-1].ravel(); q = [np.stack([a, c, b_], 1), np.stack([a, d, c], 1)]; F += [x[:, ::-1] if ters else x for x in q]
    alt = np.r_[idx[0], idy[0, 1:-1][::-1]]; F.append(np.stack([np.full(len(alt) - 2, alt[0]), alt[1:-1], alt[2:]], 1)); V = X.reshape(-1, 3); F = np.concatenate(F); F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; kk = np.r_[np.tile(np.r_[0, v][:, None], (1, nu)).ravel()] ; kk = np.r_[kk, kk]
    k_ = np.zeros(len(V), bool); k_[F.ravel()] = True; ye = np.cumsum(k_) - 1; V, F, kk = V[k_], ye[F], kk[k_]; n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); hac = (V[F[:, 0]] * n).sum() / 6; return V, (F if hac > 0 else F[:, ::-1]), kk
def sirt(p, ustu, agir=None):
    """ustu(z) -> derinin üst çizgisi y; agir(P) -> kb, ka (deriden)"""
    import firca as fr; r = np.random.default_rng(3)
    for i, (z, b, h, k) in enumerate(fr.sirt_levhalari()):
        V, F, kk = levha(b, h, k, 100 + i, nv=40 if h > .2 else 20, nu=25 if h > .2 else 13, gom=.05 + .05 * h, yat=np.interp(z, [-6, -4, -1, 3, 10], [.75, .60, .40, .62, .95])); e = max(b * .35, .03); y0, y1, y2 = ustu(z), ustu(z - e), ustu(z + e); T = birim(np.array([0, y2 - y1, 2 * e])); N = np.array([0, T[2], -T[1]]); q = np.radians(np.clip(r.normal(0, 5.0), -9, 9)); yw = np.radians(np.clip(r.normal(0, 3.5), -7, 7)); X = np.array([np.cos(q), np.sin(q), 0]); N = birim(N + X * 0 + np.array([-np.sin(q), 0, 0])); T = birim(T + np.array([np.sin(yw), 0, 0])); X = np.cross(N, T)
        P = np.array([0, min(y0, .5 * (y1 + y2)) - .004, z]) + V[:, :1] * X + V[:, 1:2] * N + V[:, 2:] * T
        if agir is None: p.ekle(P, F, kk, 'levha', 'gogus1')
        else: kb, ka = agir(np.array([[0, y0, z]])); p.ekle(P, F, kk, 'levha', None, kb=np.repeat(kb, len(P), 0), ka=np.repeat(ka, len(P), 0))
    return p
def kuyruk_yaprak(p):
    """iki yana açılan dar yaprak bıçaklar: ortası sırtlı, kenarı pahlı, geriye bakan iki kanca"""
    from scipy.interpolate import PchipInterpolator as PI
    D = np.array([(.030, 9.98), (.086, 10.07), (.146, 10.22), (.190, 10.40), (.212, 10.57), (.217, 10.70), (.227, 10.79), (.191, 10.832), (.172, 10.91), (.146, 11.00), (.118, 11.12), (.086, 11.24), (.050, 11.37), (.022, 11.46), (.003, 11.52)]); g = np.r_[0, np.cumsum(np.linalg.norm(np.diff(D, axis=0), axis=1))]; g /= g[-1]
    q = np.unique(np.r_[np.linspace(0, 1, 130), g[[6, 7]]]); O = np.stack([PI(g, D[:, 0])(q), PI(g, D[:, 1])(q)], 1); n, m = len(q), 17; u = np.linspace(0, 1, m) ** .9; yo = lambda z: ara(gv_Z(), gv_Y(), np.clip(z, 0, 11.2))
    zi = 9.98 + 1.50 * q ** 1.02; I_ = np.stack([np.full(n, -.004), zi], 1); S = I_[:, None] * (1 - u)[None, :, None] + O[:, None] * u[None, :, None]; en = O[:, :1]; L = np.linalg.norm(O - I_, axis=1)[:, None]; e = (1 - u)[None] * L  # kenara uzaklık
    kal = np.interp(e, [0, .030, .036, .075, .20], [.0010, .0150, .0165, .0215, .030]) * (1 - .55 * q[:, None] ** 2.5); kal = kal + .0011 * np.sin(e / .0085) * kay(.036, .05, e) * kay(.04, .12, u)[None] + .0008 * np.sin(S[..., 1] * 70 + 5 * u[None]) * (e < .034) * (e > .004); y = yo(zi)[:, None] + .20 * S[..., 0] - .10 * S[..., 0] ** 2 * 2
    A = np.stack([S[..., 0], y + kal, S[..., 1]], -1); B = np.stack([S[..., 0], y - kal * .8, S[..., 1]], -1); B[:, -1] = A[:, -1] = .5 * (A[:, -1] + B[:, -1]); V = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]); I = np.arange(n * m).reshape(n, m); J = I + n * m; J[:, -1] = I[:, -1]; F = []
    for K, te in ((I, 0), (J, 1)): a, b, c, d = K[:-1, :-1].ravel(), K[:-1, 1:].ravel(), K[1:, 1:].ravel(), K[1:, :-1].ravel(); w = np.concatenate([np.stack([a, d, c], 1), np.stack([a, c, b], 1)]); F.append(w[:, ::-1] if te else w)
    F.append(np.concatenate([np.stack([I[:-1, 0], J[1:, 0], I[1:, 0]], 1), np.stack([I[:-1, 0], J[:-1, 0], J[1:, 0]], 1)])[:, ::-1]); F.append(np.concatenate([np.stack([I[0, :-1], I[0, 1:], J[0, 1:]], 1), np.stack([I[0, :-1], J[0, 1:], J[0, :-1]], 1)])); F.append(np.concatenate([np.stack([I[-1, :-1], J[-1, 1:], I[-1, 1:]], 1), np.stack([I[-1, :-1], J[-1, :-1], J[-1, 1:]], 1)])); F = np.concatenate(F); kk = np.r_[np.tile(u, n), np.tile(u, n)]
    k_ = np.zeros(len(V), bool); k_[F.ravel()] = True; ye = np.cumsum(k_) - 1; V, F, kk = V[k_], ye[F], kk[k_]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; hac = (V[F[:, 0]] * np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])).sum(); F = F if hac > 0 else F[:, ::-1]; p.ayna(V, F, kk, 'levha', 'kuyruk9', 'yaprak'); return p
def gv_Z(): import govde as gv; return gv._Z
def gv_Y(): import govde as gv; return .5 * (gv._T[:, 0] + gv._T[:, 1])
def dil(p):
    P = [(0, 1.572, -6.58), (0, 1.590, -6.80), (0, 1.596, -7.05), (0, 1.590, -7.30), (0, 1.600, -7.50), (0, 1.622, -7.63)]; w = lambda t: np.interp(t, [0, .15, .5, .8, .95, 1], [.070, .085, .072, .050, .026, .012])
    V, F, k = koni(P, w, 26, 60, 1., lambda t, a: np.interp(np.abs(np.cos(a)), [0, 1], [1., .40]) * (1 - .16 * np.exp(-((a - 0) / .35) ** 2) - .16 * np.exp(-((a - 2 * np.pi) / .35) ** 2)) * (1 + .012 * np.sin(60 * t)), yon=(0, 1, 0)); z = V[:, 2]; n = len(V); a = kay(-6.62, -6.88, z); b = kay(-7.05, -7.42, z); ka = np.stack([1 - a, a * (1 - b), a * b, 0 * a], 1); kb = np.zeros((n, 4), int); kb[:, :3] = [KN['cene'], KN['dil1'], KN['dil2']]; p.ekle(V, F, k, 'dil', None, kb=kb, ka=ka); return p
