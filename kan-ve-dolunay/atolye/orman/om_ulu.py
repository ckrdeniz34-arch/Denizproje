"""Ulu Ağaç: iki burgulu gövdenin arasında "göz". Yerel uzay: ay ekseni +y (kuzey-kuzeybatı), taş halka (0.3, -47.4). Oyunda yön = 0.3201 ile konur.
bl/bin/python om_ulu.py [hizli]"""
import sys; sys.path.insert(0, '.'); from om_ortak import *
HIZ = 'hizli' in sys.argv; r = np.random.default_rng(77); YAW = math.atan2(.30, .905); C, S = math.cos(YAW), math.sin(YAW); OX, OZ = -15.0, 327.0
D = np.load('dunya/arazi.npz', allow_pickle=True); HH = D['H'].astype(float)
def yer(x, y):
    """yerel (x, y) noktasında toprağın ağacın dibine göre kotu"""
    zg = -y; wx = OX + x * C + zg * S; wz = OZ + zg * C - x * S; u, v = (wx + 640) / 1.25 - .5, (wz + 640) / 1.25 - .5; i, j = int(u), int(v); fx, fz = u - i, v - j; h = HH[j, i] * (1 - fx) * (1 - fz) + HH[j, i + 1] * fx * (1 - fz) + HH[j + 1, i] * (1 - fx) * fz + HH[j + 1, i + 1] * fx * fz; return h - TABAN
TABAN = 0; TABAN = yer(0, 0)
def spl(P, ad=1.0):
    """Catmull-Rom, eşit aralık"""
    P = np.asarray(P, float); o = []
    for i in range(len(P) - 1):
        a, b, c, e = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; n = max(2, int(np.linalg.norm(c[:3] - b[:3]) / ad))
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(o + [P[-1]])
Z = [] # zincirler: (P, R)
def zincir(N, ad=1.0, dal=0.0, tohum=None):
    """N: [(x, y, z, r)...]"""
    q = spl(N, ad); P, R = q[:, :3], np.maximum(q[:, 3], .12)
    if dal: g = np.stack([gurultu(P, 7.0, 50 + len(Z) * 3 + k, 2) for k in range(3)], -1); w = np.minimum(1, np.arange(len(P)) / 4)[:, None]; P = P + g * dal * w
    Z.append((P, R)); return P, R
def burgu(N, tel=4, oran=.62, ic=.545, tur=.55, faz=0.0, ad=1.0):
    """merkez çizgisi çevresinde dönen teller: burulmuş dev gövde"""
    q = spl(N, ad); P, R = q[:, :3], q[:, 3]; T = nrm(np.gradient(P, axis=0)); u = nrm(np.cross(T[0], [0, 1.0, 0.1])); L = np.linspace(0, 1, len(P)); X, Y = [], []
    for t in T: u = nrm(u - t * (u @ t)); X.append(u); Y.append(np.cross(t, u))
    X, Y = np.array(X), np.array(Y)
    for k in range(tel): a = faz + k / tel * TAU + tur * TAU * L; Z.append((P + (X * np.cos(a)[:, None] + Y * np.sin(a)[:, None]) * (R * oran)[:, None], R * ic * (1 + .10 * np.sin(L * 9 + k * 2))))
    return P, R
# ---- iki gövde ve gözün altındaki eşik ----  ay (17.5° yukarıda, 13.6° geniş) halkadan bakınca 12..24.4 m arasında, ±5.9 m eninde durur
burgu([(-8.7, .2, -4, 4.7), (-8.6, 0, 1, 4.25), (-9.0, -.2, 7, 3.35), (-9.2, .1, 13, 2.85), (-9.0, .3, 19, 2.70), (-7.5, .2, 25, 2.95), (-4.2, 0, 30.0, 3.7), (-1.4, .1, 35.0, 4.6)], 4, tur=.62, faz=.4)
burgu([(8.9, -.2, -5, 4.9), (8.7, 0, 1, 4.4), (9.1, .3, 7, 3.45), (9.4, .1, 13, 2.95), (9.0, -.3, 19, 2.75), (7.3, -.2, 25, 3.0), (4.1, 0, 30.2, 3.8), (1.5, -.1, 35.0, 4.6)], 4, tur=-.58, faz=1.2)
for y0, h, rr, k in ((-2.4, 7.2, 1.20, -.5), (-.9, 6.7, 1.40, .4), (.7, 7.0, 1.45, -.4), (2.2, 6.8, 1.30, .5)): zincir([(-8.4, y0 * .7, 1.6, 1.7), (-6.0, y0, 4.7, 1.45), (-2.9, y0 + k, h - .1, rr), (0, y0 - k * .6, h + .15, rr * .96), (2.9, y0 + k * .7, h - .1, rr), (6.0, y0, 4.7, 1.45), (8.4, y0 * .7, 1.6, 1.7)], .8)
# ---- kökler: kemerlenerek yayılır. Avlu (yerel 10.8,-15.2), yol ve uçuruma giden geçit açık kalır ----
KOK = []
def kok(bas, noktalar, r0, r1, dal=.35):
    """noktalar: [(x, y, yerden yükseklik)...]"""
    N = [(*bas, r0)]; m = len(noktalar)
    for i, (x, y, h) in enumerate(noktalar): t = (i + 1) / m; N.append((x, y, yer(x, y) + h, r0 + (r1 - r0) * t ** .85))
    P, R = zincir(N, .8, dal); KOK.append((P, R, len(KOK))); return P
kok((9.6, -2.6, 5.4), [(14.4, -5.6, 7.7), (19.6, -9.6, 8.2), (24.6, -13.8, 3.8), (28.2, -17.8, -.7)], 1.70, 1.0)            # 0 kök kapısı: yolun üstünden atlar
kok((-9.6, -2.8, 4.6), [(-13.2, -7.6, 5.2), (-16.0, -13.2, 5.6), (-17.6, -19.2, 2.2), (-17.4, -23.4, -.6)], 1.65, .75)       # 1 avlunun sol kolu, altından geçilir
kok((-10.8, .6, 4.4), [(-17.0, -1.0, 4.8), (-23.4, -4.0, 3.4), (-29.0, -6.4, .4), (-31.6, -7.4, -.8)], 1.65, .7)             # 2 batı kemeri
kok((11.0, 1.4, 4.4), [(16.6, 3.4, 6.0), (22.4, 5.4, 5.2), (27.2, 8.0, 1.0), (29.8, 9.6, -.8)], 1.55, .7)                    # 3 doğu kemeri: uçuruma giden geçidin üstü
kok((-9.2, 3.0, 4.0), [(-12.8, 8.2, 3.4), (-15.6, 13.4, 3.0), (-18.4, 18.6, .4), (-19.4, 21.4, -1.6)], 1.45, .6)             # 4 uçurum kıyısı
kok((-7.2, -3.4, 2.8), [(-8.4, -8.2, 1.5), (-7.6, -12.2, .5), (-8.0, -16.0, -.6)], 1.15, .5)                                  # 5 küçük
kok((-11.4, -1.6, 2.6), [(-17.6, -8.0, 1.4), (-23.0, -13.4, .6), (-26.6, -16.6, -.7)], 1.25, .5)                              # 6 küçük
kok((7.4, 3.4, 2.4), [(7.8, 7.6, 1.0), (6.4, 11.4, .3), (6.0, 14.4, -.8)], 1.0, .45)                                          # 7 küçük
# ---- taç kolları ----
KOL = []
def kolu(a, el, L, r0, z0, kivr=0.0, sark=.10):
    """a: derece (yerel, 0 = +x), el: çıkış açısı, L: boy"""
    a = math.radians(a); d = np.array([math.cos(a), math.sin(a), 0]); y = np.array([-d[1], d[0], 0]); t = np.linspace(0, 1, 7); h = L * (math.sin(math.radians(el)) * t - sark * 2.2 * t ** 2.2); N = [(*(np.array([0, 0, z0]) + d * (L * math.cos(math.radians(el)) * u + 1.2) + y * (math.sin(u * 4 + kivr) * L * .055 + kivr * u * u * L * .12) + [0, 0, hh]), r0 * (1 - u) ** .8 + .22) for u, hh in zip(t, h)]; P, R = zincir(N, 1.2, .9); KOL.append((P, R)); return P, R
for a, el, L, r0, z0, kv in ((8, 26, 33, 2.5, 33, .4), (52, 34, 29, 2.2, 34, -.5), (100, 30, 27, 2.2, 34, .5), (146, 36, 30, 2.2, 33.5, -.3), (186, 24, 34, 2.6, 33, .3), (236, 30, 28, 2.1, 34, -.4), (282, 34, 27, 2.1, 34.5, .4), (326, 30, 30, 2.2, 34, -.5), (70, 66, 19, 1.9, 36, .3), (250, 68, 19, 1.8, 36, -.3)): kolu(a, el, L, r0, z0, kv)
UC = [] # ince dallar ve yaprak yerleri
for i, (P, R) in enumerate(KOL):
    for j, t in enumerate((.36, .55, .74, .90)):
        q, d = yolda(P, t); b = math.atan2(d[1], d[0]) + (1 if (i + j) % 2 else -1) * r.uniform(.65, 1.05); e = r.uniform(.05, .65); d2 = np.array([math.cos(b) * math.cos(e), math.sin(b) * math.cos(e), math.sin(e)]); L = r.uniform(8.0, 11.5) * (1.12 - .55 * t); Q = kiv(q, d2, L, 5, r, .30, (0, 0, .10)); r0 = float(np.interp(t, np.linspace(0, 1, len(R)), R)) * .50; N = np.concatenate([Q, np.linspace(r0, .16, 6)[:, None]], 1); zincir(N, 1.0, .0); UC.append((Q, .5 * t + .5))
    UC.append((P[-5:], 1.0))
# ---- kabuk: teller tek ağ olur ----
def tup(P, R, n=14):
    T = nrm(np.gradient(P, axis=0)); u = nrm(np.cross(T[0], [.2, .9, .3])); V, F = [], []; k = np.arange(n) / n * TAU
    for i in range(len(P)): u = nrm(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); f = 1 + .055 * np.cos(4 * k + i * .10) + .035 * np.cos(7 * k - i * .13); V.append(P[i] + (u * np.cos(k)[:, None] + w * np.sin(k)[:, None]) * (R[i] * f)[:, None])
    V = np.concatenate(V); m = len(P); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)] + [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]; return V, F
sahne.temiz(); s = Bitki('ulu_agac', 77); PZ = [tup(P, R) for P, R in Z]; V, F = voksel(PZ, .42 if HIZ else .27, 1); print('voksel', len(V), len(F))
# kabuk oyukları: akış yönünde uzun gürültü
from scipy.spatial import cKDTree
SG = np.concatenate([np.concatenate([(P[:-1] + P[1:]) / 2, nrm(P[1:] - P[:-1]), R[:-1, None], np.full((len(P) - 1, 1), k), np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])[:-1, None]], 1) for k, (P, R) in enumerate(Z)]); tr = cKDTree(SG[:, :3])
def en_yakin(P):
    d, i = tr.query(P, k=8); m = SG[i]; dd = P[:, None] - m[..., :3]; al = np.clip((dd * m[..., 3:6]).sum(-1), -1, 1)[..., None]; e = np.linalg.norm(dd - m[..., 3:6] * al, axis=-1) / m[..., 6]; j = np.argmin(e, 1); return m[np.arange(len(P)), j]
m = en_yakin(V); al = ((V - m[:, :3]) * m[:, 3:6]).sum(1, keepdims=True); n_ = nrm(V - m[:, :3] - m[:, 3:6] * al); bs = m[:, 7] * 3.7; g = np.array([0.0] * len(V)); from mathutils import noise
for i in range(len(V)): p = n_[i] * 2.6; L_ = (m[i, 8] + al[i, 0]) * .16; g[i] = abs(noise.noise(Vector((p[0] + bs[i], p[1] + L_, p[2] - L_ * .6)))) * 2 + .5 * noise.noise(Vector((p[0] * 2.3, p[1] * 2.3 + L_ * 2, p[2] * 2.3 + bs[i])))
V = V + n_ * ((g - .45) * np.minimum(m[:, 6] * .26, .52))[:, None]
def renk(P, N): # üstü yosunlu, alçakta koyu, damar çukurları koyu
    n = gurultu(P, 5.0, 3, 2); u = ss(.35, .9, N[:, 2] + n * .4) * ss(46, 20, P[:, 2]) * .75; c = np.array([1.27, 1.10, .92]) * (1.0 + .14 * n)[:, None]; return c * (1 - u)[:, None] + np.array([.86, 1.16, .70]) * u[:, None]
def uvle(V, F):
    c = V[F].mean(1); m = en_yakin(c); P = V[F]; d = m[:, None, 3:6]; q = P - m[:, None, :3]; a = (q * d).sum(-1); h = q - d * a[..., None]; ref = nrm(np.cross(m[:, 3:6], np.where(abs(m[:, 5:6]) < .9, [[0, 0, 1.0]], [[1.0, 0, 0]]))); ref2 = np.cross(m[:, 3:6], ref); an = np.arctan2((h * ref2[:, None]).sum(-1), (h * ref[:, None]).sum(-1)); an = an[:, :1] + (an - an[:, :1] + math.pi) % TAU - math.pi; rp = np.maximum(1, np.round(TAU * m[:, 6] / 3.0))[:, None]; return np.stack([an / TAU * rp + m[:, 7:8] * .37, (a + m[:, 8:9]) / 6.4 + m[:, 7:8] * .21], -1).reshape(-1, 2)
for lv, hd in ((0, 6400), (1, 1500)): V_, F_ = sadelestir(V, F, hd); s.kati(V_, F_, 'kabuk', (1, 1, 1), (lv,), 60, renk, uv=uvle(V_, F_), isik=.075)
# ---- gözün ışıklı kenarı: halkaya bakan yüzde kesik kesik damar ----
def goz(t): # t 0..1 çevre
    a = t * TAU; x, z = math.sin(a) * 6.1, 18.0 - math.cos(a) * 9.8; k = abs(math.sin(a)); return np.array([x * (1 - .16 * max(0, z - 19) / 8), 0, z])
V_, F_ = sadelestir(V, F, 6400); bv = BVHTree.FromPolygons([Vector(v) for v in V_], [tuple(int(k) for k in f) for f in F_])
def yuzey(p, d): h = bv.ray_cast(Vector(p), Vector(d), 60); return None if h[0] is None else np.array(h[0])
G0 = np.array([.3, -47.4, 3.2]); NA = 180; RO, YD = np.full(NA, np.nan), np.full(NA, np.nan)
for i in range(NA): # halkadaki gözün gördüğü boşluk: her yönde ilk değen uzaklık
    a = i / NA * TAU; lo, hi = 2.0, 13.0
    for _ in range(18):
        ro = (lo + hi) / 2; h = bv.ray_cast(Vector(G0), Vector(nrm(np.array([math.sin(a) * ro, 0, 18.0 - math.cos(a) * ro * 1.15]) - G0)), 62)
        if h[0] is not None and abs(h[0][1]) < 7: hi = ro; YD[i] = h[0][1]; RO[i] = hi
        else: lo = ro
from scipy.ndimage import median_filter, gaussian_filter1d
iy = ~np.isnan(RO); ii = np.arange(NA); RO = np.interp(ii, ii[iy], RO[iy], period=NA); YD = np.interp(ii, ii[iy], YD[iy], period=NA); RO = gaussian_filter1d(median_filter(RO, 9, mode='wrap'), 2.2, mode='wrap'); YD = gaussian_filter1d(median_filter(YD, 15, mode='wrap'), 4, mode='wrap')
def kenar_yolu(a0, a1, n, dis): # kenarın dis kadar dışında, gövdenin görünen yüzünün hemen önünde
    o = []; g = np.full(n, np.nan)
    for j, d in enumerate(np.linspace(a0, a1, n)):
        a = math.radians(d); ro = np.interp((d / 360 * NA) % NA, ii, RO, period=NA) + dis; yn = nrm(np.array([math.sin(a) * ro, 0, 18.0 - math.cos(a) * ro * 1.15]) - G0); h = bv.ray_cast(Vector(G0), Vector(yn), 62); o.append(yn); g[j] = h[3] if h[0] is not None and h[3] < 52 else np.nan
    k = np.arange(n); ok = ~np.isnan(g); g = np.interp(k, k[ok], g[ok]); g = np.minimum(gaussian_filter1d(g, 1.6), g) - .10; g = gaussian_filter1d(g, .8); return G0 + np.array(o) * g[:, None]
for a0, a1, r0 in ((30, 168, .22), (192, 330, .22), (342, 378, .15)): Pk = kenar_yolu(a0, a1, 34 if a1 - a0 > 60 else 11, .42); s.boru(Pk, np.maximum(r0 * np.sin(np.linspace(.10, math.pi - .10, len(Pk))) ** .55, .03), 4, 'mermer', (.9, .9, .9), (0, 1), isik=.85, uc=False)
print('goz yaricapi', RO.min().round(1), RO.max().round(1), 'derinlik', YD.min().round(1), YD.max().round(1))
# ---- yapraklar ----
mk = np.array([0, 0, 34.0]); say = 0
for i, (Q, k) in enumerate(UC):
    es = float(np.clip(r.uniform(.16, .62), .14, .9)); 
    for j, t in enumerate((.55, 1.0) if len(Q) == 6 else (1.0,)):
        q, d = yolda(Q, t); by = r.uniform(6.4, 8.2) * (.86 if t < 1 else 1.0); a0 = r.random() * 3.14; h = np.clip((q[2] - 32) / 16, 0, 1); t0, t1 = .36 + .10 * h, .60 + .16 * h
        for w in range(2): a = a0 + w * 1.57; x = np.array([math.cos(a), math.sin(a), 0]); u = nrm(np.array([0, 0, 1.0]) + d * .5 + r.normal(0, .14, 3)); s.kart(q - u * by * .46, u, np.cross(x, YK_ := np.array([0, 0, 1.0])), by * .98, by * 1.12, (2, 3)[w], es + .02 * w, t0, .34 + .30 * h, merkez=mk - [0, 0, 6], ton1=t1, ao1=.95, pivot=q, uca=.8)
        d2 = nrm(d * [1, 1, 0] + r.normal(0, .3, 3) * [1, 1, 0]); s.kart(q - d2 * by * .52 + [0, 0, by * .16], d2, YK_, by * 1.05, by * 1.10, 2, es, t0 + .08, .6 + .2 * h, by * .18, merkez=mk - [0, 0, 6], kat=.40, ton1=t1 + .05, ao1=1, pivot=q, uca=.8)
        a = r.random() * 3; [s.kart(q - d * 2.2, d + [0, 0, .1], (math.cos(a + w * 1.57), math.sin(a + w * 1.57), .2), 5.2, 5.0, 10, 0.0, .28, .7, merkez=mk, uca=.4) for w in range(2 if t == 1 else 1)]; say += 1
    if i % 5 != 2: q, d = yolda(Q, .9); d2 = nrm(d * [1, 1, 0]); by = 11.5; a = r.random() * 3; s.kart(q - [0, 0, by * .44], YK_ + d * .3, (math.cos(a), math.sin(a), 0), by * .9, by * 1.1, 2, es, .40, .45, merkez=mk - [0, 0, 6], ton1=.68, ao1=.95, pivot=q, lod=(1,)); s.kart(q - d2 * by * .5 + [0, 0, 1.0], d2, YK_, by, by * 1.05, 2, es, .48, .7, 1.8, merkez=mk - [0, 0, 6], kat=.4, ton1=.74, ao1=1, pivot=q, lod=(1,)); s.kart(q - d * 2.5, d, (math.cos(a), math.sin(a), .2), 7.5, 7.0, 10, 0.0, .28, .7, merkez=mk, uca=.4, lod=(1,))
for a, rr, z, by in ((0, 0, 45.5, 9), (1.2, 7, 43.5, 9), (3.3, 7.5, 43.5, 9), (5.3, 7, 44, 9)): q = np.array([math.cos(a) * rr, math.sin(a) * rr, z]); [s.kart(q - [0, 0, by * .45], YK_ + r.normal(0, .1, 3), (math.cos(a + w * 1.57), math.sin(a + w * 1.57), 0), by, by * 1.15, 2, .28 + .05 * w, .46, .6, merkez=mk - [0, 0, 6], ton1=.78, ao1=1, pivot=q - [0, 0, 5], lod=(0, 1)) for w in range(2)]; s.kart(q - [by * .5, 0, -by * .2], (1, 0, 0), YK_, by, by * 1.1, 2, .3, .56, .9, 1.5, merkez=mk, kat=.4, ton1=.78, ao1=1, pivot=q - [0, 0, 5], lod=(0, 1))
# kollardan sarkan sarmaşık ve yosun
for i, (P, R) in enumerate(KOL[:8]):
    for t in (.22, .38, .52, .68):
        q, d = yolda(P, t + r.uniform(-.05, .05)); L = r.uniform(5.0, 9.5); x = np.array([math.cos(r.random() * 6), math.sin(r.random() * 6), 0]); ts = np.array([0, .5, 1.0]); Pq = q - [0, 0, float(np.interp(t, np.linspace(0, 1, len(R)), R)) * .6] + np.array([0, 0, -1.0]) * (L * ts)[:, None] + x * (np.array([0, .25, .1]))[:, None]; s.serit(Pq, np.cross(x, YK_), np.array([1.6, 2.0, 1.7]) * r.uniform(.8, 1.2), 8 if r.random() < .6 else 4, r.uniform(.12, .5), (.34, .60), (.5, .85), (0, 0, 60), uca=2.0); s.serit(Pq * [1, 1, 1] + x * .1, x, 1.3, 14, 0.0, (.28, .28), (.6, .6), (0, 0, 60), uca=1.6)
# ---- çarpışma ----
for x in (-8.8, 8.9): s.carp_silindir(x, 0, 3.9, -6, 8.4, ustu=False); s.carp_silindir(x * 1.03, 0, 3.1, 8.4, 22, ustu=False); s.carp_silindir(x * .66, 0, 3.4, 22, 30, ustu=False)
s.carp_kutu(0, 0, 12.6, 5.6, 5.4, 8.0); s.carp_silindir(0, 0, 5.4, 29, 37.2)
for P, R, k in KOK:
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(3, int(L[-1] / 4.2)); T_ = np.linspace(0, L[-1], n + 1); q = np.stack([np.interp(T_, L, P[:, j]) for j in range(3)], -1); rr = np.interp(T_, L, R)
    for i in range(n):
        a, b = q[i], q[i + 1]; w = (rr[i] + rr[i + 1]) * .92; d = b - a; en = np.hypot(d[0], d[1]); tz = lambda p, ra: p[2] + ra * .88
        if max(tz(a, rr[i]) - yer(a[0], a[1]), tz(b, rr[i + 1]) - yer(b[0], b[1])) < .5: continue
        s.carp_rampa((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, w, en + .12, min(a[2] - rr[i], b[2] - rr[i + 1]), tz(a, rr[i]), tz(b, rr[i + 1]), math.degrees(math.atan2(d[1], d[0])) - 90)
H = s.yaz(ek=dict(pay=[.10, 1.12, .75]), ao=True, ao_uzak=9, ao_ornek=24 if HIZ else 48, yer=False); print('kok', len(KOK), 'carp', len(s.carp), 'yaprak kumesi', say)
