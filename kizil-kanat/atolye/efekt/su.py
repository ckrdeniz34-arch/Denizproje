"""Su sıçraması filmi. Fırlayan ince su perdeleri havada gerilir; içinde delikler açılıp büyür, geriye beyaz teller, sonra boncuk boncuk damlalar kalır.
Perde (u: çevre, s: dipten uca) balistik uçar; delikler ve teller perdenin üstündeki hücre deseninden (hücre merkezi delinir, hücre sınırı tel olur) çıkar. Tellerin kalınlığı ekranda sabittir: yüzey gerilimi onları toplar.
Kullanım: python su.py tac|perde  -> ej/efekt/su_<ad>.npy (kare, boy, boy, 2): örtü, ışık"""
import os, sys, time; os.environ.setdefault('NUMBA_CACHE_DIR', '/tmp/claude-0/s/783266936784/scratchpad/ej/efekt/nb'); sys.dont_write_bytecode = True
import math, numpy as np, cv2; from numba import njit
F = np.float32; C = '/tmp/claude-0/s/783266936784/scratchpad/ej/efekt/'

def egri(r, n, dalga, us=1.):  # döngülü 1B gürültü; dalga: en ince dalganın çevredeki sayısı
    k = np.fft.rfftfreq(n) * n; a = np.where((k > 0) & (k <= dalga), np.maximum(k, 1.5) ** -us, 0) * np.exp(2j * np.pi * r.random(len(k))); g = np.fft.irfft(a, n); return g / g.std()
def alan(r, n, m, du, ds, us=1.6):  # n x m yumuşak gürültü; du ds: eksenlerdeki en ince dalga sayısı
    kx, ky = np.meshgrid(np.fft.fftfreq(n) * n / du, np.fft.rfftfreq(2 * m) * m / ds, indexing='ij'); k = np.sqrt(kx * kx + ky * ky); g = np.fft.irfft2(np.fft.rfft2(r.standard_normal((n, 2 * m))) * np.where((k > 0) & (k < 1), np.maximum(k, .12) ** -us, 0), s=(n, 2 * m))[:, :m]; return g / g.std()

@njit(cache=True, fastmath=True)
def hucre(u, s, cu, cs, H, I1, I2, ID):  # en yakın iki hücre merkezi: I1 merkeze uzaklık, I2 sınıra uzaklık, ID hücre no. H: merkez kaymaları (cu, cs + 2, 3)
    for a in range(u.shape[0]):
        for b in range(s.shape[0]):
            x = u[a] * cu; y = s[b] * cs; i = int(x); j = int(y); d1 = 9.; d2 = 9.; k1 = 0; x1 = 0.; y1 = 0.; x2 = 0.; y2 = 0.
            for p in range(-2, 3):
                for q in range(-2, 3):
                    jj = j + q
                    if jj < -1 or jj > cs: continue
                    ii = (i + p) % cu; px = i + p + H[ii, jj + 1, 0]; py = jj + H[ii, jj + 1, 1]; d = (px - x) ** 2 + (py - y) ** 2
                    if d < d1: d2 = d1; x2 = x1; y2 = y1; d1 = d; x1 = px; y1 = py; k1 = ii * (cs + 2) + jj + 1
                    elif d < d2: d2 = d; x2 = px; y2 = py
            I1[a, b] = math.sqrt(d1); m = math.sqrt((x2 - x1) ** 2 + (y2 - y1) ** 2) + 1e-6; I2[a, b] = (d2 - d1) / (2 * m); ID[a, b] = k1

@njit(cache=True, fastmath=True)
def _nokta(I, x, y, r, w, l):
    H, B = I.shape[:2]; x0 = int(x - r); y0 = int(y - r); x1 = int(x + r) + 1; y1 = int(y + r) + 1
    if x0 < 0 or y0 < 0 or x1 >= B or y1 >= H: return
    for a in range(y0, y1 + 1):
        for b in range(x0, x1 + 1):
            d = ((b + .5 - x) ** 2 + (a + .5 - y) ** 2) / (r * r)
            if d < 1: q = (1 - d) * w; I[a, b, 0] += q; I[a, b, 1] += q * l
@njit(cache=True, fastmath=True)
def sac(X, Y, L, W, R, I, ag):  # örnekleri resme yay. ag: komşu örneklerin arası açılmışsa aradaki yolu da doldur (gerilen tel kesik görünmesin)
    n, m = X.shape
    for i in range(n):
        for j in range(m):
            w = W[i, j]
            if w <= 0: continue
            x = X[i, j]; y = Y[i, j]; k = 1; k2 = 1; dx = 0.; dy = 0.; ex = 0.; ey = 0.
            if ag and j + 1 < m: dx = X[i, j + 1] - x; dy = Y[i, j + 1] - y; k = min(int(math.sqrt(dx * dx + dy * dy) / .9) + 1, 24)
            if ag and i + 1 < n and W[i + 1, j] > 0: ex = X[i + 1, j] - x; ey = Y[i + 1, j] - y; k2 = min(int(math.sqrt(ex * ex + ey * ey) / 1.1) + 1, 8)
            for q in range(k):
                f = q / k
                for g in range(k2): h = g / k2; _nokta(I, x + dx * f + ex * h, y + dy * f + ey * h, R[i, j], w / k2, L[i, j])

yum = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
class Perde:  # tek su perdesi. kon(u, s): çıkış yeri (.., 3), hız (.., 3)
    def __init__(p, r, nu, ns, cu, cs, kon, om=(.10, .42), tel=1.):
        p.u = (np.arange(nu) + .5) / nu; p.s = (np.arange(ns) + .5) / ns; U, S = np.meshgrid(p.u, p.s, indexing='ij'); p.S = S; p.P, p.V = kon(U, S, r); p.cu, p.cs, p.tel = cu, cs, tel
        H = np.stack([r.random((cu, cs + 2)) * .9 + .05, r.random((cu, cs + 2)) * .9 + .05, r.random((cu, cs + 2))], -1); p.d1 = np.empty((nu, ns)); p.d2 = np.empty((nu, ns)); p.no = np.empty((nu, ns), np.int64); hucre(p.u, p.s, cu, cs, H, p.d1, p.d2, p.no)
        h = r.random(cu * (cs + 2)); p.del0 = (om[0] + (om[1] - om[0]) * h ** 1.5 * 1.5)[p.no] + .12 * (1 - S);  # delinme anı: çoğu erken, bir bölümü geç; perde birden değil parça parça dağılır
        p.boncuk = alan(r, nu, ns, cu * 11, cs * 13, .1); p.par = r.random(cu * (cs + 2))[p.no]; p.sap = np.stack([alan(r, nu, ns, cu * .7, cs * .7, 1.2) + .30 * alan(r, nu, ns, cu * 2.4, cs * 2.4, .6) for _ in range(3)], -1); p.inc = r.random((cu * (cs + 2)))[p.no]
    def yer(p, t, g, k):  # t: 0-1 film zamanı (1 = bütün uçuş)
        e = (1 - math.exp(-k * t)) / k; X = p.P + p.V * e; X[..., 1] -= .5 * g * t * t * (1 - .25 * k * t); return X + p.sap * (.010 + .062 * t) * np.minimum(t * 6, 1)
    def ciz(p, t, I, bak, boy, g, k):
        X = p.yer(t, g, k); a = np.gradient(X, axis=0) * len(p.u) / p.cu; b = np.gradient(X, axis=1) * len(p.s) / p.cs; ua = np.sqrt((a ** 2).sum(-1)) * boy; ub = np.sqrt((b ** 2).sum(-1)) * boy; c = np.cross(a, b); al = np.sqrt((c ** 2).sum(-1)) * boy * boy + 1e-6  # al: bir hücrenin ekrandaki alanı (piksel²)
        x, y = bak(X, boy); en = np.sqrt(al); d = p.d2 * np.minimum(ua, ub)  # tele uzaklık (piksel), dar yönde
        ro = np.clip((t - p.del0) / .20, 0, 1) ** .7 * 1.3; film = np.clip((p.d1 - ro) * 7, 0, 1) * np.clip(330. / al, .0, 1.) * .6  # delinmemiş ince zar
        kr = (.70 + 1.1 * p.inc ** 3) * p.tel * boy / 512. * (1 + .9 * p.S ** 3); kop = yum(.12 + .22 * p.par, .50 + .40 * p.par, t); var = yum(-.35, .35, p.boncuk + 2.5 - 3.5 * kop); kr = kr * (1 - .35 * kop); tel = np.clip(1.6 - d / kr, 0, 1) * var; uc = yum(.90, .99, p.S) * (1 - yum(.35, .95, t)) * .8  # telin kalınlığı, kopması; üst kenarın kalın dudağı
        ku = np.maximum(np.maximum(film, tel), uc * (p.d1 > ro * .6)) * yum(-.02, .015, X[..., 1]); adim = np.maximum(ub / (len(p.s) / p.cs), .9); ey = al / (len(p.u) / p.cu * len(p.s) / p.cs) * np.minimum(1, .9 / adim)  # bir noktaya düşen piksel² (gerilen yol ara noktalarla dolar)
        w = np.where(ku > .02, ku * np.clip(ey, .02, 3.) * 1.25, 0); n = c / (np.sqrt((c ** 2).sum(-1, keepdims=True)) + 1e-9); par = np.abs(n[..., 2] * .5 + n[..., 1] * .5); L = (.34 + .56 * yum(0., .30, X[..., 1])) * (.55 + .65 * p.inc) + .75 * par ** 7 * (tel > .3) + .25 * uc; R = np.clip(np.sqrt(np.clip(ey, .3, 9.)) * .9, .75, 2.4)
        sac(x.astype(F), y.astype(F), L.astype(F), w.astype(F), R.astype(F), I, True)
def damlalar(r, n, kon):  # serbest damlalar: yer, hız, yarıçap (512'lik resimde piksel)
    P, V = kon(n, r); b = np.clip(.62 * r.random(n) ** -.40, .62, 4.2); return P, V, b, r.random(n)
def bakis(yk=13., alt=.055, olc=.86):  # hafif üstten; olc: birim yükseklik karenin ne kadarı
    c, s = math.cos(math.radians(yk)), math.sin(math.radians(yk)); return lambda X, boy: (boy * (.5 + X[..., 0] * olc), boy * (1 - alt - (X[..., 1] * c - X[..., 2] * s) * olc))
KARE = BOY = None  # deneme: yalnız bu kareler, bu boyda
def film(perdeler, dam, kare=24, boy=768, g=2., k=.35, T=1.62, us=1.15):
    K = []; bak = bakis(); P, V, b, h = dam; boy = BOY or boy
    for f in KARE or range(kare):
        t = T * ((f + .35) / kare) ** us; I = np.zeros((boy, boy, 2), F)
        for p in perdeler: p.ciz(t, I, bak, boy, g, k)
        kd = k * (1.6 / np.maximum(b, .8)); e = (1 - np.exp(-kd * t)) / kd; X = P + V * e[:, None]; X[:, 1] -= .5 * g * t * t; x, y = bak(X, boy); o = boy / 512.; w = (X[:, 1] > -.01) * 1.5; sac(x[:, None].astype(F), y[:, None].astype(F), (.62 + .75 * h[:, None] ** 3).astype(F), w[:, None].astype(F), (b[:, None] * o * .8).astype(F), I, False)
        a = 1 - np.exp(-I[..., 0] * 1.5); K.append(np.stack([a, np.clip(I[..., 1] / np.maximum(I[..., 0], 1e-3), 0, 1.6)], -1))
    return np.stack(K)

def tac(tohum=4):  # suya düşen gövde: dışa açılan taç, içinde ikinci perde, yanlarda parçalar. Birim: tepe yüksekliği 1
    r = np.random.default_rng(tohum); L = []
    def halka(R0, eg, hz, ge=1., a0=0., kay=(0, 0), dil=.17, alt=.26):
        def kon(U, S, r):
            n = U.shape[0]; l1 = egri(r, n, 9, .6)[:, None] * dil * .5 + egri(r, n, 26, .5)[:, None] * dil * .38; e1 = egri(r, n, 7, .8)[:, None] * .10; kn = np.clip(1.2 - np.abs(U * 2 - 1) ** 5, .1, 1) if ge < 1 else 1.; th = 2 * np.pi * (a0 + (U - .5) * ge) + egri(r, n, 14, .8)[:, None] * .05 * S; v = 2. * hz * (alt + (1 - alt) * S ** .85) * (1 + l1 * S) * kn; e = np.radians(eg) + e1 - .12 * (1 - S); rr = R0 * (1 + .10 * S)
            return np.stack([kay[0] + rr * np.cos(th), .004 + 0 * S, kay[1] + rr * np.sin(th)], -1), np.stack([v * np.cos(e) * np.cos(th), v * np.sin(e), v * np.cos(e) * np.sin(th)], -1)
        return kon
    L.append(Perde(r, 2800, 760, 46, 14, halka(.085, 64, .80)))
    L.append(Perde(r, 1900, 700, 30, 12, halka(.05, 77, .86, dil=.26), om=(.06, .3)))
    for i in range(6): g = r.uniform(.14, .30); L.append(Perde(r, int(2800 * g) + 200, 600, max(int(48 * g), 5), 11, halka(r.uniform(.08, .14), r.uniform(42, 68), r.uniform(.46, .80), g, r.random(), r.uniform(-.05, .05, 2), .24), om=(.03, .28)))
    def kd(n, r): q = r.integers(0, 150, n); d = np.random.default_rng(tohum + 1).standard_normal((150, 4)); th = d[q, 0] * 3 + r.normal(0, .05, n); e = np.radians(np.clip(64 + 13 * d[q, 1] + r.normal(0, 2.2, n), 25, 88)); v = 2. * np.clip(.70 + .25 * d[q, 2] + r.normal(0, .07, n), .12, 1.08); return np.stack([.09 * np.cos(th), np.full(n, .004), .09 * np.sin(th)], 1), np.stack([v * np.cos(e) * np.cos(th), v * np.sin(e), v * np.cos(e) * np.sin(th)], 1)
    return film(L, damlalar(r, 9000, kd))
def perde(tohum=9):  # sudan geçen pençe: gidişin gerisine ve yana savrulan yelpazeler. Filmin sağı gidiş yönü
    r = np.random.default_rng(tohum); L = []
    def yelpaze(x0, en, yan, eg, hz, geri, dil=.2, alt=.24):
        def kon(U, S, r):
            n = U.shape[0]; l1 = egri(r, n, 6, .6)[:, None] * dil * .5 + egri(r, n, 18, .5)[:, None] * dil * .4; kn = np.clip(1.15 - np.abs(U * 2 - 1) ** 3, .12, 1); v = 2. * hz * (alt + (1 - alt) * S ** .85) * (1 + l1 * S) * kn; e = np.radians(eg) + egri(r, n, 5, .8)[:, None] * .12; w = (U - .5) * 1.1 + egri(r, n, 9, .8)[:, None] * .07 * S
            return np.stack([x0 + (U - .5) * en, .004 + 0 * S, yan * .03 + 0 * S], -1), np.stack([-v * geri + v * np.cos(e) * np.sin(w), v * np.sin(e), yan * v * np.cos(e) * np.cos(w)], -1)
        return kon
    for i in range(7): en = r.uniform(.16, .34); L.append(Perde(r, 1000, 700, int(r.integers(12, 19)), 12, yelpaze(r.uniform(.06, .30), en, -1 if i % 2 else 1, r.uniform(46, 72), r.uniform(.55, .86), r.uniform(.22, .46)), om=(.03, .30)))
    def kd(n, r): q = r.integers(0, 150, n); d = np.random.default_rng(tohum + 1).standard_normal((150, 5)); e = np.radians(np.clip(54 + 14 * d[q, 0] + r.normal(0, 2.2, n), 18, 86)); v = 2. * np.clip(.72 + .30 * d[q, 1] + r.normal(0, .06, n), .12, 1.3); w = d[q, 2] * .8 + r.normal(0, .05, n); return np.stack([.18 + .08 * d[q, 3], np.full(n, .004), .03 * d[q, 4]], 1), np.stack([-v * .36 + v * np.cos(e) * np.sin(w) * .6, v * np.sin(e), v * np.cos(e) * np.cos(w) * np.sign(d[q, 4])], 1)
    return film(L, damlalar(r, 9000, kd))

if __name__ == '__main__':
    t0 = time.time(); ad = sys.argv[1]
    if len(sys.argv) > 2: BOY = int(sys.argv[2]); KARE = [int(v) for v in sys.argv[3].split(',')]
    K = (tac if ad == 'tac' else perde)(); KARE or np.save(C + f'su_{ad}.npy', K.astype('f2')); s = 4 if KARE else 6; b = 384 if KARE else 256; P = np.zeros((-(-len(K) // s) * b, s * b, 3), F)
    for i, k in enumerate(K): q = cv2.resize(k, (b, b), interpolation=cv2.INTER_AREA); P[i // s * b:i // s * b + b, i % s * b:i % s * b + b] = np.array([.10, .13, .16]) * (1 - q[..., :1]) + q[..., :1] * q[..., 1:] * np.array([.62, .80, .98])
    cv2.imwrite(C + f'su_{ad}{"_d" if KARE else ""}.png', (np.clip(P, 0, 1) ** (1 / 2.2) * 255).astype('u1')); print(ad, 'sn', round(time.time() - t0, 1), K.shape)
