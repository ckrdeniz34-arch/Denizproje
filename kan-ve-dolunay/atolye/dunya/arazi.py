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
BOLGE = {'kizilkale': (0, -390, 60), 'uluorman': (0, 390, 60), 'gulbahcesi': (-250, -260, 48), 'mezarlik': (260, -250, 46), 'sislikoy': (-330, 0, 50), 'gumusgol': (0, 10, 30), 'kervansaray': (330, -10, 46), 'degirmentepe': (-270, 250, 34), 'maden': (270, 260, 46), 'taskopru': (0, -190, 20), 'karacam': (0, 200, 40)}
R = np.hypot(X, Z); W = X + 26 * fbm(X, Z, 1 / 190, 3, 50), Z + 26 * fbm(X, Z, 1 / 190, 3, 60)
# --- büyük biçim ---
H = 16 + 9 * fbm(*W, 1 / 260, 4, 1) + 2.2 * fbm(X, Z, 1 / 60, 3, 5)
ang = np.arctan2(Z, X); edge = 505 + 26 * np.sin(ang * 3 + 1) + 18 * np.sin(ang * 5 - .6) + 30 * fbm(X, Z, 1 / 160, 3, 20); m = ss(-30, 150, np.maximum(R - edge, np.maximum(abs(X), abs(Z)) - 560)); mount = 46 + 105 * (fbm(*W, 1 / 210, 6, 30, ridge=True) * .5 + .5) ** 1.35; H = H + m * mount
def tepe(cx, cz, r, h, k=2.0, n=.18, seed=70):
    d = np.hypot(X - cx, Z - cz) / r * (1 + n * fbm(X, Z, 1 / 40, 3, seed)); return h * np.exp(-np.maximum(d, 0) ** k)
H += tepe(-270, 250, 95, 27, 2.4) + tepe(255, -255, 90, 11, 2.2, seed=71) + tepe(-20, 400, 120, 17, 2.6, seed=72) + tepe(-150, 110, 80, 9, 2, seed=73) + tepe(170, 90, 90, 10, 2, seed=74) + tepe(-130, -330, 70, 16, 2, seed=75) + tepe(140, -350, 80, 18, 2, seed=76)
# kale kayalığı: dik yamaçlı, tepesi düz; çevresinde yarık
d = np.hypot((X - 0) / 1.12, Z + 402) * (1 + .1 * fbm(X, Z, 1 / 34, 4, 90)); H = H - 20 * np.exp(-((d - 92) / 20) ** 2); top = 74 + 1.0 * fbm(X, Z, 1 / 30, 2, 91); H = H * ss(56, 76, d) + top * (1 - ss(56, 76, d))
# maden ocağı: basamaklı çukur
d = np.hypot(X - 280, Z - 268) * (1 + .12 * fbm(X, Z, 1 / 36, 3, 95)); pit = ss(74, 28, d); base = H.copy(); floor = 2.0; q = base * (1 - pit) + floor * pit; st = 4.2; terr = np.floor(q / st) * st + st * ss(.62, .98, q / st - np.floor(q / st)); H = np.where(d < 92, q * (1 - ss(92, 60, d)) + terr * ss(92, 60, d), H)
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
h5 = zoom(H, .5, order=1); e5 = asindir(h5); D = zoom(gaussian_filter(e5 - h5, .7), 2, order=1); keep = np.clip(ss(8, 40, R - 0) * 1.0, 0, 1); H = H + np.clip(D, -14, 9) * (.35 + .65 * ss(430, 540, R)); print('asinma', round(time.time() - T0, 1), 'sn', D.min().round(1), D.max().round(1))
# nehir yatağı aşınmadan sonra yeniden açılsın
for k, pl in enumerate((NEHIR1, NEHIR2)): d, i = uzak(pl[:, :2]); hw, lv = pl[i, 3], pl[i, 2]; H = np.where(d < hw + 1.5, np.minimum(H, lv - 2.6 * np.sqrt(np.maximum(0, 1 - (d / (hw + 1.5)) ** 2)) + .3), H)
H = np.where(gd < 92, np.minimum(H, np.maximum(Hs, -50) + .2), H)
# --- bölge düzlükleri ---
KOT = {}
for k, (cx, cz, r) in BOLGE.items():
    if k in ('taskopru', 'gumusgol'): continue
    d = np.hypot(X - cx, Z - cz); y = float(np.median(H[d < r * .8])); y = 74.0 if k == 'kizilkale' else y; KOT[k] = y; t = ss(r * 1.5, r * .8, d) if k != 'kizilkale' else ss(56, 48, np.hypot(X / 1.12, Z + 402)); H = H * (1 - t) + (y + .35 * fbm(X, Z, 1 / 22, 2, 130)) * t
KOT['gumusgol'] = float(H[int((10 + S) / 1.25), int(S / 1.25)])
# --- yollar --- (köprü ayakları: gorge üstünde y ayrı, burada yalnız kıyılara kadar)
YOL = {'gol-kopru': [(0, -98), (6, -130), (0, -160)], 'kopru-kale': [(0, -220), (-14, -262), (-4, -300), (0, -318)], 'gol-koy': [(-112, 10), (-190, -14), (-262, 6), (-330, 0)], 'gol-kervan': [(114, 14), (190, 24), (262, 4), (330, -10)], 'kopru-gul': [(0, -226), (-70, -240), (-150, -232), (-250, -260)], 'kopru-mezar': [(0, -226), (80, -248), (160, -262), (260, -250)], 'koy-gul': [(-330, -30), (-352, -100), (-330, -172), (-250, -260)], 'koy-degirmen': [(-330, 30), (-342, 110), (-318, 190), (-270, 250)], 'kervan-mezar': [(330, -40), (356, -110), (326, -184), (260, -250)], 'kervan-maden': [(330, 20), (352, 100), (330, 180), (270, 260)], 'gol-karacam': [(-22, 116), (-34, 150), (0, 200)], 'karacam-ulu': [(0, 200), (-24, 262), (-14, 320), (0, 390)], 'degirmen-karacam': [(-270, 250), (-190, 236), (-96, 212), (0, 200)], 'maden-karacam': [(270, 260), (200, 246), (130, 226), (102, 216)], 'degirmen-ulu': [(-270, 250), (-214, 320), (-120, 372), (0, 390)], 'maden-ulu': [(270, 260), (230, 340), (168, 400), (124, 402)]}
YM = np.zeros((N, N)); 
for k, p in YOL.items():
    pl = spline(p, 2.0); c = (pl[:, 0] + S) / (2 * S) * N - .5; r = (pl[:, 1] + S) / (2 * S) * N - .5; y = map_coordinates(H, [r, c], order=1, mode='nearest'); y = gaussian_filter(y, 9, mode='nearest'); d, i = uzak(pl); t = ss(8.5, 2.2, d); H = H * (1 - t) + y[i] * t; YM = np.maximum(YM, ss(4.2, 1.6, d + 1.1 * fbm(X, Z, 1 / 7, 2, 140)))
H = gaussian_filter(H, .55)
Hn = H + 0; np.savez_compressed('dunya/arazi.npz', H=H.astype('f4'), SU=SU.astype('f4'), YOL=YM.astype('f4'), KOT=np.array(list(KOT.items()), dtype=object), NEHIR1=NEHIR1, NEHIR2=NEHIR2, GD=gd.astype('f4')); print('H', H.min().round(1), H.max().round(1), {k: round(v, 1) for k, v in KOT.items()}, round(time.time() - T0, 1), 'sn')
# önizleme: gölgeli kabartma
from PIL import Image
gy, gx = np.gradient(H, 1.25); n = np.stack([-gx, np.ones_like(gx), -gy], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); L = np.array([-.35, .62, -.70]); L = L / np.linalg.norm(L); sh = np.clip((n * L).sum(-1), 0, 1); col = np.stack([.34 + .1 * sh, .42 + .1 * sh, .36 + 0 * sh], -1) * (.35 + .9 * sh)[..., None]; col = np.where((SU > H)[..., None], [.12, .28, .42], col); col = np.where(YM[..., None] > .5, [.62, .52, .38], col); col += np.clip((H - 60) / 160, 0, .5)[..., None]; Image.fromarray((np.clip(col, 0, 1) * 255).astype('u1')).save('dunya/arazi.png')
