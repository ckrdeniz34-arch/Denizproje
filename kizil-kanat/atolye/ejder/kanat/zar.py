"""Zarın bütün haritaları (kuşbakışı düzlemde): kalınlık/ışık geçirgenliği, renk, pürüz, kovuk, kabartma. 2 kat sık hesaplanır."""
from ortak import *
import yuzey as Y, cv2, numba as nb, time
from scipy.spatial import cKDTree
import os
SS = int(os.environ.get('ZSS', 2)); W_, H_ = GEN * SS, YUK * SS; M = PX * SS  # piksel/metre
yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32); XM = X0 + (xx + .5) / M; ZM = Z0 + (yy + .5) / M
f32 = lambda a: np.asarray(a, np.float32)
def yum(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gurultu(dalga, tohum, oktav=1, uz=(1., 1.)):
    """Yumuşak değer gürültüsü, ortalama 0, yaklaşık ±1; dalga metre."""
    r = np.random.default_rng(tohum); T = np.zeros((H_, W_), np.float32); a = 1.; t = 0
    for o in range(oktav):
        gx = max(4, int(W_ / M / dalga * 2 ** o * uz[0]) + 3); gy = max(4, int(H_ / M / dalga * 2 ** o * uz[1]) + 3); q = f32(r.normal(size=(gy, gx))); T += a * cv2.resize(q, (W_, H_), interpolation=cv2.INTER_CUBIC); t += a * a; a *= .5
    return T / t ** .5 / .75
def uzaklik(C):
    """Eğriye uzaklık (m) ve en yakın noktanın oranı; kaba ızgarada bulunup büyütülür."""
    o = 4; g = np.stack([XM[::o, ::o] + (o - 1) / 2 / M, ZM[::o, ::o] + (o - 1) / 2 / M], -1).reshape(-1, 2); c = esit(np.asarray(C), 1500); d, i = cKDTree(c).query(g, workers=3); s = XM[::o, ::o].shape
    return cv2.resize(f32(d).reshape(s), (W_, H_), interpolation=cv2.INTER_LINEAR), cv2.resize(f32(i / 1499.).reshape(s), (W_, H_), interpolation=cv2.INTER_LINEAR)
def cizgi_doku(nq, ns, cizgi, tohum):
    """(q, s) uzayında çizgi demeti: cizgi = [(merkez, genişlik, güç, oynama, s0, s1)]; q ve s 0..1. Sırt profili: keskin tepe, geniş etek."""
    r = np.random.default_rng(tohum); I = np.zeros((ns, nq), np.float32); q = (np.arange(nq) + .5) / nq; s = (np.arange(ns) + .5) / ns
    for c, w, a, oy, s0, s1 in cizgi:
        k = np.linspace(0, 1, 7); yol = c + np.interp(s, k, r.normal(size=7)) * oy; yol = cv2.GaussianBlur(f32(yol)[None], (0, 0), ns / 16)[0]; g = a * np.clip(cv2.GaussianBlur(f32(np.interp(s, np.linspace(0, 1, 9), r.uniform(.45, 1.3, 9)))[None], (0, 0), ns / 20)[0], 0, 2); g = g * yum(s0 - .05, s0 + .07, s) * (1 - yum(s1 - .12, s1 + .02, s)); ge = w * np.interp(s, k, r.uniform(.8, 1.25, 7))
        d = np.abs(q[None] - yol[:, None]) / ge[:, None]; I += f32(g[:, None] / (1 + d * d * 1.6) * np.exp(-d * .55))
    return I
def orn_k(I, q, s, k):
    """Maskeli panelde doku örneği (yalnız kutusu işlenir), tam boy döner."""
    y = np.nonzero(k.any(1))[0]; x = np.nonzero(k.any(0))[0]; b = (slice(y[0], y[-1] + 1), slice(x[0], x[-1] + 1)); T = np.zeros(k.shape, np.float32); T[b] = ornek(I, q[b], s[b]) * k[b]; return T
def ornek(I, q, s): return cv2.remap(I, f32(q * I.shape[1] - .5), f32(s * I.shape[0] - .5), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
@nb.njit(cache=True, fastmath=True)
def damar_ciz(x0, z0, r0, x1, z1, r1, W, H, M, X0, Z0, sog):
    """Her piksele en kalın kiriş: optik derinlik ve kabartma."""
    D = np.zeros((H, W), np.float32); K = np.zeros((H, W), np.float32)
    for i in range(len(x0)):
        ax, ay, bx, by = (x0[i] - X0) * M - .5, (z0[i] - Z0) * M - .5, (x1[i] - X0) * M - .5, (z1[i] - Z0) * M - .5; ra, rb = r0[i] * M, r1[i] * M; r = max(ra, rb); e = r * 1.9 + 1.5; dx, dy = bx - ax, by - ay; L = dx * dx + dy * dy + 1e-9
        for y in range(max(0, int(min(ay, by) - e)), min(H, int(max(ay, by) + e) + 2)):
            for x in range(max(0, int(min(ax, bx) - e)), min(W, int(max(ax, bx) + e) + 2)):
                t = ((x - ax) * dx + (y - ay) * dy) / L; t = 0. if t < 0 else (1. if t > 1 else t); d = ((x - ax - dx * t) ** 2 + (y - ay - dy * t) ** 2) ** .5; rr = ra + (rb - ra) * t; rm = max(rr, .55); q = d / rm; olc = rr / rm
                if q < 1.0: c = (1 - q * q) ** .5
                else: c = 0.
                v = 2 * rr / M * c * (.35 + .65 * min(1., olc * 1.4)) / sog; k = rr / M * np.exp(-1.1 * q * q)
                if v > D[y, x]: D[y, x] = v
                if k > K[y, x]: K[y, x] = k
    return D, K
# boya derinliği -> doğrusal renk; damar: çarpan (ya da 'kor': kendi rengi), kol: deri.py'nin renkleri (koyu, orta, aşınmış, ara, omuz)
PALET = dict(
    kizil=dict(rampa=[[0, .605, .122, .0205], [.16, .510, .069, .0145], [.34, .360, .0355, .0108], [.55, .192, .0182, .0086], [.78, .076, .0104, .0073], [1, .026, .0078, .0065]], damar=(.34, .16, .30), yara=(.205, .0310, .0160), kol=((.0215, .0092, .0085), (.060, .0135, .0098), (.150, .085, .058), (.040, .0060, .0046), (.150, .0165, .0110))),
    zumrut=dict(rampa=[[0, .400, .440, .055], [.16, .240, .330, .042], [.34, .110, .205, .036], [.55, .042, .100, .028], [.78, .015, .040, .017], [1, .0070, .0150, .0095]], damar=(.22, .42, .30), yara=(.070, .100, .0230), kol=((.0085, .0150, .0115), (.0150, .0430, .0240), (.105, .125, .072), (.0110, .0170, .0060), (.0150, .0800, .0380))),
    altin=dict(rampa=[[0, .730, .370, .060], [.16, .600, .250, .036], [.34, .400, .140, .021], [.55, .190, .060, .0125], [.78, .070, .0245, .0082], [1, .0250, .0120, .0066]], damar=(.42, .24, .20), yara=(.235, .105, .0300), kol=((.0320, .0190, .0085), (.0900, .0480, .0150), (.260, .180, .085), (.0480, .0170, .0044), (.310, .155, .0320))),
    buz=dict(rampa=[[0, .430, .640, .740], [.16, .290, .490, .630], [.34, .150, .300, .440], [.55, .062, .135, .230], [.78, .0250, .0560, .1000], [1, .0120, .0220, .0370]], damar=(.42, .34, .52), yara=(.110, .175, .260), kol=((.0150, .0235, .0340), (.0370, .0640, .0900), (.230, .270, .290), (.0130, .0220, .0370), (.0750, .1380, .2000))),
    gece=dict(rampa=[[0, .370, .0300, .0560], [.16, .250, .0165, .0350], [.34, .140, .0095, .0225], [.55, .0560, .0058, .0125], [.78, .0200, .0043, .0082], [1, .0085, .0040, .0070]], damar=(.30, .30, .45), yara=(.075, .0120, .0210), kol=((.0062, .0062, .0095), (.0150, .0130, .0235), (.064, .054, .078), (.0125, .0032, .0082), (.0130, .0110, .0200))),
    kara=dict(rampa=[[0, .105, .0780, .0670], [.16, .074, .0530, .0460], [.34, .0450, .0320, .0285], [.55, .0235, .0172, .0158], [.78, .0118, .0092, .0087], [1, .0062, .0054, .0053]], damar=('kor', .820, .150, .0200), yara=(.330, .055, .0160), kol=((.0085, .0074, .0072), (.0200, .0165, .0155), (.090, .078, .070), (.0300, .0062, .0028), (.0180, .0150, .0145))))
def boyama(b, ad='kizil'):
    """Zar rengini bileşenlerinden kurar: p boya derinliği, va damar, sk yara, ca çarpan."""
    q = PALET[ad]; r = np.array(q['rampa']); p, va, sk = f32(b['p']), f32(b['va'])[..., None], .72 * f32(b['sk'])[..., None]; C = np.stack([np.interp(p, r[:, 0], r[:, k]) for k in (1, 2, 3)], -1).astype(np.float32); d = q['damar']; C = C * (1 - va) + (f32(d[1:]) * va if d[0] == 'kor' else C * f32(d) * va); C = C * (1 - sk) + f32(q['yara']) * sk; return np.clip(C * f32(b['ca'])[..., None], .002, 1)
def alanlar():
    """Panel etiketi, uzaklıklar ve panel içi (q: çapraz, s: boyunca) koordinatları."""
    et = np.zeros((H_, W_), np.uint8)
    for i, a in enumerate(Y.PAD): et[Y.maske(Y.PANEL[a], W_, H_, 1 / SS)] = i + 1
    ic = et > 0; A = dict(et=et, ic=ic); dp = {}
    import pickle; YN = pickle.load(open(B + 'yontu.pkl', 'rb'))
    def etek(ad):  # tüpün deri eteğinin kuşbakışı izi dışındaki uzaklık
        q = YN[ad]; m = q['m']; a = q['X'][:, 0][:, [0, 2]]; b = q['X'][:, m - 1][:, [0, 2]]; h = np.zeros((H_, W_), np.uint8); n = len(a)
        for i in range(0, n - 4, 3): j = min(i + 4, n - 1); cv2.fillConvexPoly(h, np.round((np.array([a[i], a[j], b[j], b[i]]) - [X0, Z0]) * M * 16 - 8).astype(np.int32), 1, cv2.LINE_8, 4)
        return cv2.distanceTransform(1 - h, cv2.DIST_L2, 5) / M
    for p in PARMAK: A['d_' + p] = f32(etek(p))
    A['d_kol'] = f32(etek('kol')); dy, uy = uzaklik(xz(YAN)); A['d_yan'] = dy; A['u_yan'] = uy
    ka = np.concatenate([ARKA[k] for k in ('p1p2', 'p2p3', 'p3p4', 'p4g')]); d, u = uzaklik(ka); 
    def kesin(d, C):  # kenara çok yakın piksellerde eğriye gerçek uzaklık: basamaklı maske dikişte tarak izi bırakmasın
        n = int(np.linalg.norm(np.diff(C, axis=0), axis=1).sum() / .001); k = (d < .16) & ic; e = d.copy(); e[k] = cKDTree(esit(C, n)).query(np.stack([XM[k], ZM[k]], 1), workers=3)[0]; e[~ic] = 0; return f32(e)
    A['d_arka'] = kesin(d, ka); d, u = uzaklik(ON); A['d_on'] = kesin(d, ON)
    A['d_kemik'] = np.minimum(np.minimum(np.minimum(A['d_p1'], A['d_p2']), np.minimum(A['d_p3'], A['d_p4'])), A['d_kol'])
    W = np.array([5.63, -1.99]); rx, rz = XM - W[0], ZM - W[1]; R = np.hypot(rx, rz); F = np.arctan2(rz, rx); A['r_bilek'] = R; Q = np.zeros_like(R); S = np.zeros_like(R)
    def kut(c): r = np.hypot(c[:, 0] - W[0], c[:, 1] - W[1]); f = np.unwrap(np.arctan2(c[:, 1] - W[1], c[:, 0] - W[0])); return r, f
    for i, (a, b) in ((3, ('p3', 'p4')), (4, ('p2', 'p3')), (5, ('p1', 'p2'))):
        k = et == i; fa, fb = [np.interp(R[k], *kut(xz(PARMAK[p][0])[8:])) for p in (a, b)]; Q[k] = np.clip((F[k] - fa) / (fb - fa), 0, 1); re, fe = kut(ARKA_DUZ[a + b]); o = np.argsort(fe); S[k] = R[k] / np.interp(F[k], fe[o], re[o])
    k = et == 2; Q[k] = dy[k] / (dy[k] + A['d_p4'][k] + 1e-6); S[k] = A['d_kol'][k] / (A['d_kol'][k] + A['d_arka'][k] + 1e-6)
    k = et == 1; Q[k] = np.clip((XM[k] - .6) / 5.0, 0, 1); S[k] = A['d_on'][k] / (A['d_on'][k] + A['d_kol'][k] + 1e-6); A['q'], A['s'] = Q, S; return A
def yelpaze(J, yon, acik, R, n, guc, tohum, gen=.05):
    """Bir noktadan yayılan gerilim kırışıkları."""
    r = np.random.default_rng(tohum); dx, dz = XM - J[0], ZM - J[1]; d = np.hypot(dx, dz); x0, x1 = max(int((J[0] - R - X0) * M), 0), min(int((J[0] + R - X0) * M), W_); y0, y1 = max(int((J[1] - R - Z0) * M), 0), min(int((J[1] + R - Z0) * M), H_); k = (slice(y0, y1), slice(x0, x1)); a = np.angle(np.exp(1j * (np.arctan2(dz[k], dx[k]) - np.arctan2(yon[1], yon[0]))))
    c = np.linspace(.06, .94, n) + r.uniform(-.5, .5, n) * .8 / n; I = cizgi_doku(700, 200, [(x, gen * r.uniform(.6, 1.3) / max(n / 7, 1), r.uniform(.5, 1.2), .022, r.uniform(.02, .16), r.uniform(.45, 1.)) for x in c], tohum); T = np.zeros((H_, W_), np.float32); q = (a / acik + 1) / 2; s = d[k] / R
    T[k] = ornek(I, q, s) * guc * (np.abs(q - .5) < .5) * yum(0, .12, s) * (1 - yum(.55, 1., s)); return T
def yonlu(Q, S, et, qf, sf, tohum, paneller=(1, 2, 3, 4, 5)):
    """Panel koordinatlarında yönlü gürültü: qf çapraz, sf boyuna dalga sayısı (kırışık ve lif yönünde uzar)."""
    T = np.zeros((H_, W_), np.float32)
    for i in paneller: r = np.random.default_rng(tohum + i); I = cv2.resize(f32(r.normal(size=(int(sf) + 4, int(qf * (1.9 if i == 2 else 1)) + 4))), (900, 900), interpolation=cv2.INTER_CUBIC) / .75; T += orn_k(I, Q, S, et == i)
    return T
def haritalar(ay=True):
    t0 = time.time(); A = alanlar(); et, ic, Q, S = A['et'], A['ic'], A['q'], A['s']; dk, da, don = A['d_kemik'], A['d_arka'], A['d_on']; rng = np.random.default_rng(21); H = np.zeros((H_, W_), np.float32); bul = gurultu(.9, 2, 3); ince = gurultu(.16, 3, 3)
    # --- pilise çizgileri: katlanınca kıvrılan yerler, bilekten açılır ---
    LIF = np.zeros((H_, W_), np.float32)
    for i, nk in ((3, 6), (4, 7), (5, 7)):
        k = et == i; c = np.linspace(.12, .88, nk) + rng.uniform(-.03, .03, nk); I = cizgi_doku(1400, 500, [(x, rng.uniform(.012, .022), rng.uniform(.6, 1.15), .012, rng.uniform(.02, .08), rng.uniform(.7, 1.02)) for x in c], 40 + i)
        H += orn_k(I, Q + .012 * bul, S, k) * .0070 * (1 - .50 * yum(.35, 1., S))
        n = 74; c = (np.arange(n) + rng.uniform(.1, .9, n)) / n; I = cizgi_doku(4096, 400, [(x, rng.uniform(.0009, .0017), rng.uniform(.25, 1.1), .0035, rng.uniform(-.1, .35), rng.uniform(.55, 1.1)) for x in c], 60 + i); LIF += orn_k(I, S + .006 * bul, Q, k)
    k = et == 2  # iç zar: koldan arka kenara inen kas şeritleri + enine lifler
    n = 15; c = np.linspace(.07, .95, n) + rng.uniform(-.018, .018, n); I = cizgi_doku(2400, 500, [(x, rng.uniform(.0035, .0065), rng.uniform(.55, 1.2), .010, rng.uniform(-.1, .06), rng.uniform(.75, 1.1)) for x in c], 71); SER = orn_k(I, Q + .006 * bul, S, k); H += SER * .0060
    n = 64; c = (np.arange(n) + rng.uniform(.1, .9, n)) / n; I = cizgi_doku(4096, 600, [(x, rng.uniform(.0010, .0020), rng.uniform(.25, 1.1), .006, rng.uniform(-.1, .5), rng.uniform(.5, 1.1)) for x in c], 72); LIF += orn_k(I, S + .008 * bul, Q, k)
    k = et == 1; n = 26; c = (np.arange(n) + rng.uniform(.1, .9, n)) / n; I = cizgi_doku(2048, 300, [(x, rng.uniform(.0018, .0032), rng.uniform(.15, .8), .006, -.1, 1.1) for x in c], 73); LIF += orn_k(I, Q + .01 * bul, S, k)
    n = 11; c = np.linspace(.08, .93, n) + rng.uniform(-.02, .02, n); I = cizgi_doku(1400, 300, [(x, rng.uniform(.006, .011), rng.uniform(.6, 1.2), .014, -.1, rng.uniform(.8, 1.1)) for x in c], 74); H += orn_k(I, Q + .01 * bul, S, k) * .005
    # --- boğumlardan, dirsekten, bilekten ve uçlardan yayılan gerilim kırışıkları ---
    KR = np.zeros((H_, W_), np.float32); sira = ['p1', 'p2', 'p3', 'p4']
    for p in sira:
        C, d = PARMAK[p]; c = xz(C)
        for j, (dd, R) in enumerate(((d[2], 1.05), (d[3], .85), (1., .75))):
            i = int(dd * (len(c) - 1)); J = c[i]; T = birim(c[min(i + 5, len(c) - 1)] - c[max(i - 5, 0)])
            for yan in (1, -1):
                if p == 'p1' and yan == -1: continue
                yon = don2(T, np.radians((82 if j < 2 else 152) * yan)); KR += yelpaze(J, yon, np.radians(56 if j < 2 else 26), R * 1.15, 6 if j < 2 else 4, .0040 if j < 2 else .0034, 100 + 10 * sira.index(p) + 3 * j + yan)
    dr = xz(DIRSEK) + np.array([-.02, .16]); KR += yelpaze(dr, np.array([.05, 1.]), np.radians(76), 2.1, 10, .0085, 151, .06); KR += yelpaze(xz(DIRSEK) + np.array([.02, -.22]), np.array([-.1, -1.]), np.radians(74), 1.2, 8, .0060, 152)
    b = xz(BILEK); KR += yelpaze(b + [-.05, .15], np.array([-.55, .84]), np.radians(38), 1.8, 9, .0085, 153); KR += yelpaze(b + [-.15, -.02], np.array([-1., .22]), np.radians(24), 1.5, 5, .0060, 154); KR += yelpaze(xz(OMUZ) + [.25, .30], np.array([.55, .84]), np.radians(48), 1.6, 9, .0085, 155); KR += yelpaze(GOVDE_UC + [.05, -.1], np.array([.72, -.70]), np.radians(40), 1.5, 8, .0070, 156)
    for (a, o, d, w, e) in CENTIK:
        q = ARKA[a]; i = int(o * (len(q) - 1)); j = i - 30 + int(np.argmin([np.hypot(*(q[x] - (xz(BILEK) if a != 'p4g' else [3., -.8]))) for x in range(i - 30, i + 30)])); J = q[j]; m = (ARKA_DUZ[a][max(int(o * (len(ARKA_DUZ[a]) - 1)) - 2, 0)] - J); KR += yelpaze(J - birim(m) * .02, -m, np.radians(75), .16 + d * 1.6, 7, .0040, 170 + int(o * 100))
    KR = cv2.GaussianBlur(KR, (0, 0), 2.2) * ic; H += KR
    # --- böğürden açılan deri kıvrımları: gövdeye yakın zar bollaşır ---
    n = 15; c = np.linspace(.04, .95, n) + rng.uniform(-.022, .022, n); I = cizgi_doku(1600, 400, [(x, rng.uniform(.010, .017), rng.uniform(.45, 1.15), .016, rng.uniform(-.1, .03), rng.uniform(.40, 1.0)) for x in c], 76); xf = np.interp(ZM, YAN[:, 2], YAN[:, 0]); s_ = (XM - xf - .10) / 1.35; q_ = (ZM + 1.0 + .16 * np.clip(s_, 0, 1) * 1.35) / 3.75; BOG = orn_k(I, q_ + .010 * bul, np.clip(s_, 0, 1), (et == 2) & (s_ < 1)) * (1 - yum(.45, 1., s_)); H += BOG * .0095
    # --- kemik dibinde çakıl pullar: kolun derisi zara eriyerek biter ---
    yk_ = (dk < .42) & ic & (dk > 0); py, px = np.nonzero(yk_); ar = .030; rg = np.random.default_rng(55); g_ = np.stack(np.meshgrid(np.arange(X0, X0 + W_ / M, ar), np.arange(Z0, Z0 + H_ / M, ar * .866)), -1); g_[1::2, :, 0] += ar / 2; g_ = g_.reshape(-1, 2) + rg.uniform(-.30, .30, (g_.size // 2, 2)) * ar; dd, _ = cKDTree(g_).query(np.stack([XM[py, px], ZM[py, px]], 1), k=2, workers=3); CAK = np.zeros((H_, W_), np.float32); CAK[py, px] = (1 - np.exp(-(dd[:, 1] - dd[:, 0]) / (.16 * ar))) * np.exp(-dk[py, px] / .115); H += CAK * .0019
    # --- arka kenar: katlı dikiş gibi kalın kordon, içe doğru büzgü ---
    kor = np.exp(-((da - .017) / .012) ** 2); H += kor * .0085 + np.exp(-((da - .052) / .016) ** 2) * -.0022; buz = cv2.GaussianBlur(np.random.default_rng(5).normal(size=(H_, W_)).astype(np.float32), (0, 0), 6); buz /= buz.std()
    kon = np.exp(-((don - .022) / .016) ** 2) * (et == 1); H += kon * .012
    H += .0022 * buz * np.exp(-da / .075) * yum(.02, .05, da)
    # --- damarlar ---
    v = np.load(B + 'damar.npz'); D, K = damar_ciz(v['x0'], v['z0'], v['r0'], v['x1'], v['z1'], v['r1'], W_, H_, M, X0, Z0, .0125); D = 1.9 * (1 - np.exp(-D / 1.9)); D = .55 * D + .45 * cv2.GaussianBlur(D, (0, 0), 1.7); D *= ic; K = np.minimum(K, .015) * ic; H += K * .60; hale = cv2.GaussianBlur(D, (0, 0), 13)
    # --- yaralar ---
    yara = np.zeros((H_, W_), np.float32); yk = np.zeros((H_, W_), np.float32); q = ARKA['p2p3']; i = int(.41 * 1199); j = i - 40 + int(np.argmin(np.hypot(*(q[i - 40:i + 40] - xz(BILEK)).T))); J = q[j]; y = birim(xz(BILEK) + [.35, .15] - J); n = np.array([-y[1], y[0]]); s = np.linspace(0, 1, 60); C = J + np.outer(s * 1.42, y) + np.outer(.075 * np.sin(s * 5.2 + .4) - .03 + .012 * np.sin(s * 23), n); d, u = uzaklik(C)
    ge = .0225 * (1 - .66 * u) * (1 + .25 * ince); yara += np.exp(-(d / ge) ** 2) * (u < .995); sag = ((XM - C[0, 0]) * n[0] + (ZM - C[0, 1]) * n[1]); dik = cizgi_doku(1400, 64, [(x, .0042, rng.uniform(.5, 1.2), .006, -.2, rng.uniform(.6, 1.1)) for x in np.arange(.03, .97, .047) + rng.uniform(-.012, .012, 20)], 88); yk += ornek(dik, u, np.clip(d / .13, 0, 1)) * (d < .13) * (1 - yum(.03, .13, d)) * (1 - .6 * u)
    H += yara * .0072 - np.exp(-((d - .034) / .014) ** 2) * .0018 * (1 - u) + yk * .0042
    delik = np.zeros((H_, W_), np.float32); halka = np.zeros((H_, W_), np.float32)
    for (px, pz, pr) in ((3.95, .62, .036), (9.55, -.55, .030), (4.35, 1.12, .022), (8.0, 2.05, .026)):
        d = np.hypot(XM - px, (ZM - pz) * 1.12); aa = np.arctan2(ZM - pz, XM - px); f_ = px * 7.; d = d * (1 + .24 * np.sin(2 * aa + f_) + .15 * np.sin(3 * aa + 2.1 * f_) + .10 * np.sin(5 * aa + 3.3 * f_)); delik += np.exp(-(d / pr) ** 4); halka += np.exp(-((d - pr * 1.32) / (pr * .42)) ** 2); H += halka * 0
        H += np.exp(-((d - pr * 1.30) / (pr * .40)) ** 2) * .0042 - np.exp(-(d / pr) ** 2) * .003; H += yelpaze((px, pz), np.array([1., 0]), np.pi, pr * 6.5, 11, .0032, int(px * 100), .035)
    ciz_ = np.zeros((H_, W_), np.float32)
    for (x0_, z0_, a_, L_, eg) in ((2.35, .95, 62, .95, .10), (2.50, .83, 59, 1.18, .11), (2.66, .74, 57, .82, .10), (8.35, -.95, 24, .70, -.08), (8.44, -1.10, 22, .52, -.07)):
        s_ = np.linspace(0, 1, 40); yn = np.array([np.cos(np.radians(a_)), np.sin(np.radians(a_))]); dn = np.array([-yn[1], yn[0]]); C_ = np.array([x0_, z0_]) + np.outer(s_ * L_, yn) + np.outer(eg * np.sin(np.pi * s_) + .006 * np.sin(s_ * 21), dn); d, u = uzaklik(C_); g_ = .0062 * np.sin(np.pi * np.clip(u, .02, .98)) ** .6; ciz_ += np.exp(-(d / g_) ** 2) * (u > .003) * (u < .997)
    H += ciz_ * .0028; yara = yara + .62 * ciz_
    yara, yk, delik, halka = [a * ic for a in (yara, yk, delik, halka)]
    # --- deri dokusu ---
    r = np.random.default_rng(8).normal(size=(H_, W_)).astype(np.float32); g1 = cv2.GaussianBlur(r, (0, 0), 2.3); g1 /= g1.std(); g2 = cv2.GaussianBlur(r, (0, 0), 4.6); g2 /= g2.std(); H += LIF * .0016 + .00030 * g1 + .00055 * g2 * (.4 + np.exp(-dk / .25)); H += (.0045 * gurultu(.42, 31, 2) + .0125 * yonlu(Q, S, et, 6.5, 1.6, 300) + .0042 * yonlu(Q, S, et, 15, 3.2, 320)) * yum(.03, .40, dk) * yum(-.05, .22, da)
    # --- optik derinlik ---
    cizgili = yonlu(S, Q, et, 46, 3.4, 340); kolya = np.exp(-A['d_kol'] / .30); kol2 = np.exp(-A['d_kol'] / 1.15); bile = np.exp(-A['r_bilek'] / .55); bile2 = np.exp(-A['r_bilek'] / 1.9)
    tau = .205 + .62 * np.exp(-dk / .13) + 1.25 * np.exp(-dk / .040) + .60 * kolya + .62 * kol2 + .45 * bile + .55 * bile2 + .45 * np.exp(-A['d_yan'] / .45) + .10 * (et == 2) + .16 * (et == 1); tau *= np.exp(.12 * bul + .035 * ince + .040 * cizgili * (1 - .7 * (et == 1)) * (1 - .45 * (et == 2))); lek = np.clip(gurultu(.30, 17, 3) - .85, 0, 2) * (.25 + .75 * np.exp(-dk / .5)); tau += .16 * lek
    tau += 1.35 * kor * (1 + .25 * ince) + .42 * np.exp(-da / .050) + .16 * np.exp(-da / .18) + 1.0 * kon + .085 * LIF + .20 * SER + .22 * np.maximum(H, 0) / .008 * .35 + .95 * yara + .26 * yk + .10 * BOG - .10 * CAK + .55 * halka; tau = tau * (1 - .45 * np.clip(delik, 0, 1)); boya = tau.copy(); tau += D + .16 * hale
    # --- renk ---
    p = 1 - np.exp(-.56 * np.maximum(boya - .20, 0)); p = np.clip(p + .020 * bul + .010 * ince + .012 * cizgili, 0, 1); va = 1 - np.exp(-1.05 * D); sk = np.clip(yara + .55 * yk + .35 * halka, 0, 1); ca = (1 - .16 * np.clip(hale * 1.3, 0, 1)) * (1 + .10 * np.clip(LIF, 0, 1.5)) * (1 + .025 * g2 + .030 * gurultu(.055, 91, 2)); bil = dict(p=p, va=va, sk=sk, ca=ca); C = boyama(bil)
    puruz = .705 - .06 * np.exp(-boya) + .05 * np.exp(-dk / .10) + .03 * ince - .06 * va + .05 * kor + .04 * g2 * .3 + .06 * np.clip(lek, 0, 1)
    # --- kovuk gölgesi: kabartmanın çukuru + kemik dibi ---
    b1 = cv2.GaussianBlur(H, (0, 0), 7); b2 = cv2.GaussianBlur(H, (0, 0), 22); cuk = np.clip((b1 - H) / .004, 0, 1) * .22 + np.clip((b2 - H) / .008, 0, 1) * .25; ao = np.clip(1 - cuk - .42 * np.exp(-dk / .05) - .22 * np.exp(-A['d_kol'] / .22), .25, 1)
    print('zar haritaları', round(time.time() - t0, 1), 's'); return dict(H=H, tau=tau, renk=C, **{'b_' + k: v for k, v in bil.items()}, puruz=np.clip(puruz, .25, .9), ao=ao, kovuk=np.clip(1 - 1.6 * cuk - .10 * np.clip(LIF, 0, 1), 0, 1), ic=ic, et=et, D=D, dk=dk, da=da)
def yukari(H, tip=None):
    """Gerilim yüzeyini harita çözünürlüğüne taşır."""
    return cv2.remap(H.astype(np.float32), (xx + .5) / (Y.OLC * SS) - .5, (yy + .5) / (Y.OLC * SS) - .5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
if __name__ == '__main__':
    R = haritalar(); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055); k = R['ic'][..., None]
    np.savez(B + 'zar_harita.npz', **{a: (b.astype(np.float16) if b.dtype == np.float32 else b) for a, b in R.items() if a not in ('dk', 'da', 'D')})
    kuc = lambda a: cv2.resize(f32(a), (GEN, YUK), interpolation=cv2.INTER_AREA)
    cv2.imwrite(B + 'd_renk.png', (kuc(np.where(k, srgb(R['renk']), 1))[..., ::-1] * 255).astype(np.uint8)); T = np.exp(-R['tau']); cv2.imwrite(B + 'd_gecir.png', (kuc(np.where(R['ic'], T, 1)) * 255).astype(np.uint8))
    L = np.array([-.45, -.5, .74]); gz, gx = np.gradient(R['H'], 1 / M); n = np.stack([-gx, -gz, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); cv2.imwrite(B + 'd_kab.png', (kuc(np.where(R['ic'], np.clip(n @ L, 0, 1), 1)) * 255).astype(np.uint8))
    # arkadan vuran ışık benzetimi
    G = R['renk'] * (.25 + 1.6 * T[..., None] ** 1.0) * np.array([1., .85, .6]) * 1.5; cv2.imwrite(B + 'd_isik.png', (kuc(np.where(k, srgb(np.clip(G, 0, 1)), 1))[..., ::-1] * 255).astype(np.uint8))
