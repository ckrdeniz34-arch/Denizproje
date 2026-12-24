"""Vadinin yükseklik haritası. x doğu, z güney, metre. Kapsam [-640,640], 1024x1024 (1.25 m). Çıktı: dunya/arazi.npz
Adımlar: büyük biçim (vadi, dağ halkası, kayalık, tepeler, ocak), nehir ve göl, hidrolik aşınma, bölge düzlükleri, yollar."""
import numpy as np, time
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt, zoom
N, S = 1024, 640.0; T0 = time.time()
ax = (np.arange(N) + .5) / N * 2 * S - S; X, Z = np.meshgrid(ax, ax)      # satır = z, sütun = x
rng = np.random.default_rng(7)
def grad_noise(x, y, seed):
    r = np.random.default_rng(seed); P = r.permutation(512); P = np.concatenate([P, P]); G = np.stack([np.cos(np.arange(512) / 512 * 2 * np.pi), np.sin(np.arange(512) / 512 * 2 * np.pi)], 1)
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); xf, yf = x - xi, y - yi; u, v = xf**3 * (xf * (xf * 6 - 15) + 10), yf**3 * (yf * (yf * 6 - 15) + 10); h = lambda i, j: G[P[(P[i & 511] + j) & 511]]; d = lambda i, j, a, b: (h(xi + i, yi + j) * np.stack([a, b], -1)).sum(-1)
    a, b, c, e = d(0, 0, xf, yf), d(1, 0, xf - 1, yf), d(0, 1, xf, yf - 1), d(1, 1, xf - 1, yf - 1); return (a + (b - a) * u) * (1 - v) + (c + (e - c) * u) * v
def fbm(x, y, f, o, seed, lac=2.03, gain=.5, ridge=False):
    s, a, t = 0, 1, 0
    for i in range(o):
        n = grad_noise(x * f + i * 17.3, y * f - i * 9.1, seed + i) * 1.42; n = (1 - 2 * abs(n)) if ridge else n; s = s + n * a; t += a; f *= lac; a *= gain
    return s / t
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
# taşların yeri (x, z), düzlük yarıçapı, istenen kot (None: arazinin kendi kotu)
BOLGE = {'kizilkale': (0, -390, 60, 56.0), 'uluorman': (0, 372, 30, 38.0), 'gulbahcesi': (-250, -262, 52, None), 'mezarlik': (260, -250, 17, None), 'sislikoy': (-330, 0, 46, None), 'gumusgol': (0, 16, 20, None), 'kervansaray': (330, -10, 42, None), 'degirmentepe': (-262, 262, 19, None), 'maden': (270, 260, 17, None), 'taskopru': (0, -190, 20, 24.5), 'karacam': (-15, 268, 15, 20.0)}
R = np.hypot(X, Z); W = X + 26 * fbm(X, Z, 1 / 190, 3, 50), Z + 26 * fbm(X, Z, 1 / 190, 3, 60)
# --- büyük biçim ---
H = 17 + 9 * fbm(*W, 1 / 260, 4, 1) + 5.2 * fbm(*W, 1 / 95, 3, 5) + 1.4 * fbm(X, Z, 1 / 38, 3, 6)
ang = np.arctan2(Z, X); edge = 505 + 26 * np.sin(ang * 3 + 1) + 18 * np.sin(ang * 5 - .6) + 30 * fbm(X, Z, 1 / 160, 3, 20); m = ss(-30, 150, np.maximum(R - edge, np.maximum(abs(X), abs(Z)) - 560)); mount = 46 + 105 * (fbm(*W, 1 / 210, 6, 30, ridge=True) * .5 + .5) ** 1.35; H = H + m * mount
def tepe(cx, cz, r, h, k=2.0, n=.18, seed=70):
    d = np.hypot(X - cx, Z - cz) / r * (1 + n * fbm(X, Z, 1 / 40, 3, seed)); return h * np.exp(-np.maximum(d, 0) ** k)
H += tepe(-262, 262, 92, 26, 2.2, n=.10) + tepe(-20, 420, 120, 13, 2.6, seed=72) + tepe(-172, 128, 62, 19, 2.2, seed=73) + tepe(178, 104, 60, 21, 2.2, seed=74) + tepe(-196, -112, 54, 17, 2.2, seed=77) + tepe(196, -128, 58, 20, 2.2, seed=78) + tepe(-392, 132, 60, 18, 2, seed=79) + tepe(408, 118, 62, 20, 2, seed=80) + tepe(-404, -150, 60, 17, 2, seed=81) + tepe(404, -150, 60, 19, 2, seed=82) + tepe(-118, 330, 56, 15, 2, seed=83) + tepe(196, 356, 58, 17, 2, seed=84) + tepe(-88, -108, 38, 9, 2, seed=85) + tepe(112, 214, 40, 10, 2, seed=86) + tepe(-130, -330, 70, 16, 2, seed=75) + tepe(140, -350, 80, 18, 2, seed=76)
# kale kayalığı: dik yamaçlı, tepesi düz; çevresinde yarık
d = np.hypot((X - 0) / 1.12, Z + 402) * (1 + .1 * fbm(X, Z, 1 / 34, 4, 90)); H = H - 20 * np.exp(-((d - 92) / 20) ** 2); top = 56 + .5 * fbm(X, Z, 1 / 30, 2, 91); H = H * ss(56, 76, d) + top * (1 - ss(56, 76, d))
# maden ocağı: basamaklı çukur
d = np.hypot(X - 270, Z - 260) * (1 + .07 * fbm(X, Z, 1 / 30, 3, 95)); MB = float(np.median(H[(d > 46) & (d < 60)])); H = np.where(d < 74, H * ss(48, 74, d) + MB * (1 - ss(48, 74, d)), H); prof = MB - 7.3 * (1 - ss(43.5, 46, d)) - 7.3 * (1 - ss(33.5, 36, d)) - 7.4 * (1 - ss(23.5, 26, d)); H = np.where(d < 48, prof + .4 * fbm(X, Z, 1 / 9, 2, 96), H)
# mezarlık: doğuya tırmanan beş seki (taşın olduğu orta seki geniş)
u = X - 260 + 5 * fbm(X, Z, 1 / 40, 2, 97); mz = ss(66, 46, ((abs(u) * .98) ** 5 + abs((Z + 250) * 1.08) ** 5) ** .2 + 5 * fbm(X, Z, 1 / 24, 3, 101)); MZ = float(np.median(H[np.hypot(X - 215, Z + 250) < 14])); sek = MZ + 2.8 * (ss(-36, -32.5, u) + ss(-19, -16.5, u) + ss(16.5, 19, u) + ss(31, 34, u) + ss(44, 47, u)); H = H * (1 - mz) + sek * mz
# --- nehir ve göl ---
def spline(p, step=3.0):
    p = np.array(p, float); out = []
    for i in range(len(p) - 1):
        a, b, c, e = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, len(p) - 1)]; n = max(2, int(np.hypot(*(c - b)[:2]) / step))
        for t in np.linspace(0, 1, n, endpoint=False): out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3))
    return np.array(out + [p[-1]])
def uzak(pl):
    """çizgiye uzaklık ve en yakın noktanın parametre değeri (ızgarada yaklaşık)"""
    M = np.ones((N, N), bool); I = np.zeros((N, N), 'i4'); c = np.clip(((pl[:, 0] + S) / (2 * S) * N).astype(int), 0, N - 1); r = np.clip(((pl[:, 1] + S) / (2 * S) * N).astype(int), 0, N - 1); M[r, c] = False; I[r, c] = np.arange(len(pl)); d, (ri, ci) = distance_transform_edt(M, return_indices=True); return d * 2 * S / N, I[ri, ci]
# (x, z, su kotu, yarı genişlik)
NEHIR1 = spline([(-640, -100, 26, 7), (-470, -120, 22, 7), (-300, -140, 17, 8), (-130, -182, 12.5, 9), (0, -190, 10.5, 9), (95, -172, 8.5, 9), (135, -115, 6.5, 9), (95, -62, 5.2, 10), (40, -40, 5, 12)])
NEHIR2 = spline([(45, 70, 5, 11), (88, 122, 4.6, 8), (84, 190, 4.0, 7), (66, 262, 3.4, 7), (72, 330, 3.0, 8), (108, 392, 2.4, 8), (96, 470, 1.6, 8), (70, 640, 0, 9)])
SU = np.full((N, N), -99.0)
for k, pl in enumerate((NEHIR1, NEHIR2)):
    d, i = uzak(pl[:, :2]); lv, hw = pl[i, 2], pl[i, 3]; gorge = np.where(pl[i, 1] < -100, 1.0, 0.0) if k == 0 else 0; wall = hw + 7 + 16 * (1 - gorge) ; bed = lv - 2.6 * np.sqrt(np.maximum(0, 1 - (d / hw) ** 2)) - .2; bank = lv + .55 + (d - hw) * (.16 + .1 * gorge); t = ss(hw + (5 if k == 0 else 9), wall + 22, d); H = np.where(d < hw, np.minimum(H, bed), np.minimum(H, bank * (1 - t) + H * t)); SU = np.where(d < hw + 6, lv, SU)
gd = np.hypot((X + 4) / 1.18, Z - 14) * (1 + .1 * fbm(X, Z, 1 / 46, 3, 110)); lake = ss(100, 74, gd); H = H * (1 - ss(128, 92, gd)) + np.minimum(H, 6.4 + (gd - 92) * .06) * ss(128, 92, gd); H = H * (1 - lake) + (5 - 5.5 * ss(94, 40, gd)) * lake; isl = np.hypot(X, Z - 10); H = np.maximum(H, (9.4 - 6.5 * ss(16, 33, isl * (1 + .16 * fbm(X, Z, 1 / 18, 2, 111)))) * (isl < 44) - 50 * (isl >= 44)); SU = np.where(gd < 104, 5.0, SU)
Hs = H.copy()
# --- hidrolik aşınma (boru modeli, 512) ---
def asindir(h, it=220, dt=.02, seed=3):
    n = h.shape[0]; l = 2 * S / n; w = np.zeros_like(h); s = np.zeros_like(h); f = [np.zeros_like(h) for _ in range(4)]; g = 9.81; Kc, Ks, Kd = .9, .16, .28; r = np.random.default_rng(seed); sh = lambda a, dx, dy: np.roll(a, (dy, dx), (0, 1))
    for i in range(it):
        w += dt * .9 * (0.6 + .8 * gaussian_filter(r.random(h.shape), 6) * 2); t = h + w
        for k, (dx, dy) in enumerate([(-1, 0), (1, 0), (0, -1), (0, 1)]): f[k] = np.maximum(0, f[k] * .995 + dt * g * l * (t - sh(t, -dx, -dy)))
        o = sum(f); K = np.minimum(1, w * l * l / (o * dt + 1e-9)); f = [a * K for a in f]; inn = sh(f[1], 1, 0) + sh(f[0], -1, 0) + sh(f[3], 0, 1) + sh(f[2], 0, -1); w2 = np.maximum(0, w + dt * (inn - sum(f)) / (l * l)); wm = (w + w2) / 2 + 1e-4; vx = (sh(f[1], 1, 0) - f[0] + f[1] - sh(f[0], -1, 0)) / 2 / (l * wm); vy = (sh(f[3], 0, 1) - f[2] + f[3] - sh(f[2], 0, -1)) / 2 / (l * wm); v = np.minimum(np.hypot(vx, vy), 6); gy, gx = np.gradient(h, l); sl = np.hypot(gx, gy); C = Kc * np.maximum(sl / np.sqrt(1 + sl * sl), .05) * v * np.minimum(1, w2 * 3); e = np.where(C > s, Ks * (C - s), Kd * (C - s)); e = np.clip(e, -.12, .12); h = h - e; s = s + e; ii, jj = np.meshgrid(np.arange(n), np.arange(n), indexing='ij'); s = map_coordinates(s, [ii - np.clip(vy, -4, 4) * dt / l * 2, jj - np.clip(vx, -4, 4) * dt / l * 2], order=1, mode='nearest'); w = w2 * (1 - .06)
        if i % 4 == 0: # ısıl aşınma
            for dx, dy in [(1, 0), (0, 1), (-1, 0), (0, -1)]: df = h - sh(h, dx, dy); mv = np.maximum(0, df - l * 1.25) * .12; h = h - mv; h = h + sh(mv, -dx, -dy)
    return h
h5 = zoom(H, .5, order=1); import hashlib, os; kl = 'dunya/asinma_' + hashlib.md5(np.round(h5, 2).tobytes()).hexdigest()[:10] + '.npy'
if not os.path.exists(kl): np.save(kl, (asindir(h5) - h5).astype('f4'))
D = zoom(gaussian_filter(np.load(kl).astype(float), .7), 2, order=1); keep = np.clip(ss(8, 40, R - 0) * 1.0, 0, 1); H = H + np.clip(D, -14, 9) * (.35 + .65 * ss(430, 540, R)); print('asinma', round(time.time() - T0, 1), 'sn', D.min().round(1), D.max().round(1))
# nehir yatağı aşınmadan sonra yeniden açılsın
for k, pl in enumerate((NEHIR1, NEHIR2)): d, i = uzak(pl[:, :2]); hw, lv = pl[i, 3], pl[i, 2]; H = np.where(d < hw + 1.5, np.minimum(H, lv - 2.6 * np.sqrt(np.maximum(0, 1 - (d / (hw + 1.5)) ** 2)) + .3), H)
H = np.where(gd < 92, np.minimum(H, np.maximum(Hs, -50) + .2), H)
# --- bölge düzlükleri ---
# Uluorman sekisi: (-15, 300) hattında 18 m'lik uçurum, güneyi yüksek
uc = Z - (300 + 4 * fbm(X, Z, 1 / 26, 3, 98)) - .10 * abs(X + 15); yan = ss(118, 78, abs(X + 8)); yuk = 38 + 1.0 * fbm(X, Z, 1 / 40, 2, 99); alt = 20 + 1.2 * fbm(X, Z, 1 / 40, 2, 100); g1 = ss(-1.4, 2.2, uc); up = ss(150, 96, np.hypot(X, Z - 360)) * yan * ss(10, 24, uzak(NEHIR2[:, :2])[0]); H = H * (1 - up * g1) + np.maximum(yuk, H * .25 + yuk * .75) * up * g1; dn = ss(72, 36, np.hypot(X + 15, Z - 262)) * (1 - g1); H = H * (1 - dn) + alt * dn
# köprü başları
for cx, cz in ((0, -150), (0, -230)): d = np.hypot(X - cx, (Z - cz)); t = ss(34, 16, d); H = H * (1 - t) + 24.4 * t
KOT = {}
for k, (cx, cz, r, ys) in BOLGE.items():
    if k in ('taskopru', 'gumusgol'): continue
    d = np.hypot(X - cx, Z - cz); y = ys if ys is not None else float(np.median(H[d < r * .8])); KOT[k] = y; t = ss(r * 1.5, r * .8, d) if k != 'kizilkale' else ss(56, 48, np.hypot(X / 1.12, Z + 402)); H = H * (1 - t) + (y + .35 * fbm(X, Z, 1 / 22, 2, 130)) * t
KOT['gumusgol'] = float(H[int((16 + S) / 1.25), int(S / 1.25)]); KOT['taskopru'] = 24.5
# nöbet ateşlerinin çevresi düz (7 m) olsun: noktalar oyunun js/30-veri.js dosyasındakilerle aynıdır
NOBET = [(-236, -214), (-296, -272), (-206, -284), (216, -236), (272, -288), (286, -220), (-288, 8), (-334, -46), (-350, 40), (-28, 102), (38, -66), (290, -10), (352, -10), (330, -46), (-232, 228), (-286, 300), (-282, 228), (216, 244), (286, 202), (322, 282), (0, -146), (0, -234), (-46, -236), (-54, 240), (18, 238), (-14, 220)]
for cx, cz in NOBET: d = np.hypot(X - cx, Z - cz); y = float(np.median(H[d < 5])); t = ss(12.5, 6.5, d); H = H * (1 - t) + y * t
# --- yollar --- (köprü ayakları: gorge üstünde y ayrı, burada yalnız kıyılara kadar)
sp = [(270 + (47.5 - 31 * t) * np.cos(-2.6 + 7.6 * t), 260 + (47.5 - 31 * t) * np.sin(-2.6 + 7.6 * t)) for t in np.linspace(0, 1, 26)]  # maden sarmal yolu
YOL = {'gol-kopru': [(30, -76), (22, -112), (4, -140), (0, -158)], 'kopru-kale': [(0, -222), (12, -238), (31, -251)], 'gol-koy': [(-104, 40), (-190, 16), (-262, 14), (-300, 4)], 'gol-kervan': [(112, -8), (190, 4), (262, -14), (296, -10)], 'kopru-gul': [(0, -226), (-70, -240), (-140, -232), (-196, -250), (-220, -260)], 'kopru-mezar': [(0, -226), (80, -248), (160, -262), (222, -250), (246, -250)], 'koy-gul': [(-330, -30), (-352, -100), (-330, -172), (-282, -232)], 'koy-degirmen': [(-330, 30), (-342, 110), (-326, 190), (-286, 248)], 'kervan-mezar': [(296, -14), (290, -80), (300, -150), (262, -200), (256, -236)], 'kervan-maden': [(296, -4), (296, 80), (306, 160), (300, 206)], 'gol-karacam': [(-40, 100), (-46, 150), (-30, 200), (-18, 252)], 'karacam-ulu': [(-6, 276), (12, 284), (34, 296), (34, 316), (12, 326), (2, 338), (0, 360)], 'degirmen-karacam': [(-244, 262), (-170, 244), (-100, 240), (-30, 262)], 'maden-karacam': [(222, 262), (160, 250), (112, 252), (52, 262), (0, 270)], 'degirmen-ulu': [(-262, 282), (-214, 340), (-120, 380), (-26, 374)], 'maden-ulu': [(270, 310), (230, 350), (168, 396), (122, 398)], 'maden-in': sp}
YM = np.zeros((N, N)); 
for k, p in YOL.items():
    pl = spline(p, 2.0); c = (pl[:, 0] + S) / (2 * S) * N - .5; r = (pl[:, 1] + S) / (2 * S) * N - .5; y = map_coordinates(H, [r, c], order=1, mode='nearest'); y = gaussian_filter(y, 9, mode='nearest') if k not in ('maden-in', 'karacam-ulu') else np.interp(np.linspace(0, 1, len(y)), [0, .06, .94, 1], [y[0], y[0], y[-1], y[-1]]); d, i = uzak(pl); t = ss(8.5, 2.2, d) if k not in ('maden-in', 'karacam-ulu') else ss(4.4, 2.4, d); H = H * (1 - t) + y[i] * t; YM = np.maximum(YM, ss(4.2, 1.6, d + 1.1 * fbm(X, Z, 1 / 7, 2, 140)))
H = gaussian_filter(H, .55)
# ay geçitleri: her taşın manzara noktasından bakınca dağ halkası dev ayı kapatmasın
KARE = dict(kopru=(4, -177), karacam=(-15, 268), koy=(-327, 10), gol=(18, 70), kervan=(333, 0), degirmen=(-255, 283), maden=(283, 298), bahce=(-246, -248), mezar=(263, -240), halka=(0, 372), kale=(6, -398)); AY = np.arctan2(.30, .92)
for k, (cx, cz) in KARE.items():
    y = H[int((cz + S) / 1.25), int((cx + S) / 1.25)] + 3; dx, dz = X - cx, Z - cz; d = np.hypot(dx, dz); a = np.degrees(abs((np.arctan2(-dx, -dz) - AY + np.pi) % (2 * np.pi) - np.pi)); t = ss(8, 15, a); iz = y + d * np.tan(np.radians(7.8)); iz = iz - (d - 150).clip(0, 260) * .075 * (1 + fbm(X, Z, 1 / 90, 5, 102, ridge=True)) + np.minimum(12, (H - iz).clip(0) * .10); H = np.where((d > 150) & (H > iz) & (t < 1) & (np.hypot(X / 1.12, Z + 402) > 80), iz * (1 - t) + H * t, H)
Hn = H + 0; np.savez_compressed('dunya/arazi.npz', H=H.astype('f4'), SU=SU.astype('f4'), YOL=YM.astype('f4'), KOT=np.array(list(KOT.items()), dtype=object), NEHIR1=NEHIR1, NEHIR2=NEHIR2, GD=gd.astype('f4')); print('H', H.min().round(1), H.max().round(1), {k: round(v, 1) for k, v in KOT.items()}, round(time.time() - T0, 1), 'sn')
# önizleme: gölgeli kabartma
from PIL import Image
gy, gx = np.gradient(H, 1.25); n = np.stack([-gx, np.ones_like(gx), -gy], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array([-.35, .62, -.70]); L = L / np.linalg.norm(L); sh = np.clip((n * L).sum(-1), 0, 1); col = np.stack([.34 + .1 * sh, .42 + .1 * sh, .36 + 0 * sh], -1) * (.35 + .9 * sh)[..., None]; col = np.where((SU > H)[..., None], [.12, .28, .42], col); col = np.where(YM[..., None] > .5, [.62, .52, .38], col); col += np.clip((H - 60) / 160, 0, .5)[..., None]; Image.fromarray((np.clip(col, 0, 1) * 255).astype('u1')).save('dunya/arazi.png')
