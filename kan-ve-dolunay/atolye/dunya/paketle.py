"""arazi.npz -> oyunun okuduğu dosyalar (geliştirme sürümü): yuk.bin (float32), arazi1.png (nx, nz, ay gölgesi, gök açıklığı), arazi2.png (yol, orman, ıslak, taş)"""
import numpy as np, time, sys, os
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/user/Denizproje/kan-ve-dolunay/veri/'; D = np.load('dunya/arazi.npz', allow_pickle=True); H, SU, YOL = D['H'].astype(float), D['SU'], D['YOL']; N, S = 1024, 640.; c = 2 * S / N; t = time.time(); H.astype('<f4').tofile(OUT + 'yuk.bin')
gy, gx = np.gradient(H, c); n = np.stack([-gx, np.ones_like(gx), -gy], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
L = np.array([-.36, .6, -.715]); L /= np.linalg.norm(L); ii, jj = np.meshgrid(np.arange(N), np.arange(N), indexing='ij'); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
sh = np.ones((N, N)); hl = np.hypot(L[0], L[2]); dx, dz = L[0] / hl, L[2] / hl; tan = L[1] / hl; d = 2.0
while d < 320: h = map_coordinates(H, [ii + dz * d / c, jj + dx * d / c], order=1, mode='nearest'); sh = np.minimum(sh, ss(-1, 1, (H + .3 + d * tan - h) / (d * .05 + .5))); d *= 1.07
ao = np.zeros((N, N)); K = 12
for k in range(K):
    a = k / K * 2 * np.pi; m = np.zeros((N, N)); d = 3.0
    while d < 60: m = np.maximum(m, (map_coordinates(H, [ii + np.sin(a) * d / c, jj + np.cos(a) * d / c], order=1, mode='nearest') - H) / d); d *= 1.5
    ao += 1 - m / np.sqrt(1 + m * m)
ao /= K; sv = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1'), 'RGBA').save(OUT + f)
sv(np.stack([n[..., 0] * .5 + .5, n[..., 2] * .5 + .5, sh, ao], -1), 'arazi1.png'); kiyi = ss(1.6, .1, H - SU) * (SU > -50); ax = (np.arange(N) + .5) / N * 2 * S - S; X, Z = np.meshgrid(ax, ax); orm = ss(150, 90, np.hypot(X, Z - 220)) + ss(170, 120, np.hypot(X, Z - 400)) + ss(.05, .3, gaussian_filter(np.random.default_rng(1).normal(size=(N, N)), 26) * 60); tas = np.clip(ss(56, 48, np.hypot(X / 1.12, Z + 402)) + ss(17, 13, np.hypot(X + 330, Z)), 0, 1);
# biçilmiş ot: taş meydanlarında ve nöbet ateşlerinin çevresinde yol kanalı 0.08 olur; çimen gölgelendiricisi bunu kısa ot olarak okur (yerdeki uyarı işaretleri otun içinde kaybolmasın)
AVLU = [(-250, -260, 17), (260, -250, 16), (-330, 0, 16), (0, 16, 17), (330, -10, 16), (-262, 262, 16), (270, 260, 16), (0, -190, 15), (-15, 268, 15), (0, 372, 17), (0, -400, 22)] + [(x, z, 7) for x, z in ((-236, -214), (-296, -272), (-206, -284), (216, -236), (272, -288), (286, -220), (-288, 8), (-334, -46), (-350, 40), (-28, 102), (38, -66), (290, -10), (352, -10), (330, -46), (-232, 228), (-286, 300), (-282, 228), (216, 244), (286, 202), (322, 282), (0, -146), (0, -234), (-46, -236), (-54, 240), (18, 238), (-14, 220))]
bic = np.zeros((N, N))
for cx, cz, r in AVLU: bic = np.maximum(bic, .08 * ss(r + 3.5, r - .5, np.hypot(X - cx, Z - cz)))
sv(np.stack([np.maximum(np.maximum(np.maximum(YOL, tas), bic), .92 * ss(48, 45, np.hypot(X - 270, Z - 260))), np.clip(orm, 0, 1) * (1 - tas), kiyi, tas], -1), 'arazi2.png'); print('paket', round(time.time() - t, 1), 'sn')
