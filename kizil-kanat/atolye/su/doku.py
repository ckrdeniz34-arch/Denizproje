"""Suyun hazır dokuları. Çalıştır: $PY atolye/su/doku.py   (numba'lı python)
Çıktı: veri/su_doku.png 1024x1024, karo olarak döşenir (oyunda 8 m): R köpük dantelası (eşik haritası: R > 1 - k olan yer, alanın k kadarıdır), G ince kabarcık, B suyun dibindeki ışık ağı (değer / 4)
veri/su_lav.png 1024x1024 (oyunda 48 m): R kabuk yüksekliği, G çatlağa uzaklık, B ince pürüz"""
import os, sys, math, numpy as np, numba as nb, cv2
K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); nb.set_num_threads(3); N = 1024
@nb.njit(cache=True, parallel=True)
def hucre(px, py, sx, sy, id_, g, W):  # her nokta için en yakın iki tohumun uzaklığı (karoda sarar)
    n = px.shape[0]; f1 = np.empty((n, n), np.float32); f2 = np.empty((n, n), np.float32); kim = np.empty((n, n), np.int32)
    for j in nb.prange(n):
        for i in range(n):
            x = px[j, i] % 1.; y = py[j, i] % 1.; a = int(x * g); b = int(y * g); d1 = 9.; d2 = 9.; k = -1
            for q in range(-2, 3):
                for p in range(-2, 3):
                    u = (a + p) % g; v = (b + q) % g; o = v * g + u; dx = sx[o] + (a + p - u) / g - x; dy = sy[o] + (b + q - v) / g - y; d = math.sqrt(dx * dx + dy * dy) * g - W[o]
                    if d < d1: d2 = d1; d1 = d; k = o
                    elif d < d2: d2 = d
            f1[j, i] = d1; f2[j, i] = d2; kim[j, i] = k
    return f1, f2, kim
def gurultu(b0, b1, us, seed):  # karoda dönen gürültü: b0..b1 dalga sayısı, güç k^-us
    r = np.random.default_rng(seed); fx = np.fft.fftfreq(N) * N; k = np.hypot(fx[None], fx[:, None]); a = np.where((k >= b0) & (k <= b1), np.maximum(k, 1.) ** -us, 0); z = np.fft.ifft2(np.fft.fft2(r.normal(size=(N, N))) * a).real; return (z / z.std()).astype(np.float32)
def esitle(a): s = np.argsort(a.ravel(), kind='stable'); o = np.empty(a.size, np.float32); o[s] = (np.arange(a.size) + .5) / a.size; return o.reshape(a.shape)
def tohum(g, seed, w=.0): r = np.random.default_rng(seed); i, j = np.meshgrid(np.arange(g), np.arange(g)); return ((i.ravel() + r.random(g * g)) / g).astype(np.float64), ((j.ravel() + r.random(g * g)) / g).astype(np.float64), (r.random(g * g) ** 2 * w).astype(np.float64)
Y, X = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing='ij'); yum = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def kopuk():
    # köpük: büyük gözlü ağ, içinde daha küçük ağlar, çalkantıyla bükülmüş; iplikler düğümde kalın, ortada ince
    psi = gurultu(1, 7, 2.0, 3); vy, vx = np.gradient(psi); s = np.hypot(vx, vy).std(); wx, wy = X + vy / s * .012, Y - vx / s * .012; psi = gurultu(6, 22, 1.8, 4); vy, vx = np.gradient(psi); s = np.hypot(vx, vy).std(); wx = wx + vy / s * .0026; wy = wy - vx / s * .0026
    t = np.zeros((N, N), np.float32); kal = 1 + .35 * gurultu(4, 30, 1.5, 7)  # ipliğin kalınlığı yer yer değişir
    for g, a, w, sd in ((8, 1.0, .7, 11), (17, .86, .6, 12), (37, .66, .5, 13), (83, .40, .4, 14)):
        x, y, W = tohum(g, sd, w); f1, f2, _ = hucre(wx, wy, x, y, None, g, W); e = np.exp(-np.maximum(f2 - f1, 0) / (.22 * np.clip(kal, .4, 2))); t = np.maximum(t, a * e) + .22 * a * e
    t += .13 * gurultu(2, 9, 1.4, 5) + .035 * gurultu(80, 420, .8, 6); R = esitle(cv2.GaussianBlur(np.tile(t, (3, 3)), (0, 0), .7)[N:2 * N, N:2 * N])
    k = np.zeros((N, N), np.float32)  # kabarcıklar: iki boy, parlak kenar
    for g, a, sd in ((130, .6, 21), (230, .4, 22)):
        x, y, W = tohum(g, sd, .35); f1, f2, _ = hucre(X, Y, x, y, None, g, W); k += a * (1 - np.clip(np.abs(f1 - .28) / .22, 0, 1)) + a * .5 * (1 - np.clip((f2 - f1) / .3, 0, 1))
    return R, np.clip(k / np.percentile(k, 99.5), 0, 1)
@nb.njit(cache=True)
def sac(gx, gy, d, n, us):  # ışınları yüzeyden dibe kır, düştükleri yeri say
    o = np.zeros((n, n), np.float32); m = gx.shape[0]
    for j in range(m):
        for i in range(m):
            x = ((i + .5) / m - gx[j, i] * d) * n - .5; y = ((j + .5) / m - gy[j, i] * d) * n - .5; a = math.floor(x); b = math.floor(y); f = x - a; g = y - b; a = int(a) % n; b = int(b) % n; c = (a + 1) % n; e = (b + 1) % n
            o[b, a] += (1 - f) * (1 - g); o[b, c] += f * (1 - g); o[e, a] += (1 - f) * g; o[e, c] += f * g
    return o * (n * n / (m * m))
def isikagi():
    h = gurultu(3, 26, 2.35, 31); h = cv2.resize(np.tile(h, (3, 3))[N - 8:2 * N + 8, N - 8:2 * N + 8], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC)[24:-24, 24:-24]; m = h.shape[0]; gy, gx = np.gradient(h); gy *= m; gx *= m; s = np.hypot(gx, gy).std(); top = 0
    for d, a in ((.0115, .5), (.0145, .5)): top = top + a * sac(gx / s, gy / s, d, N, 0)
    c = cv2.GaussianBlur(np.tile(top, (3, 3)), (0, 0), 1.1)[N:2 * N, N:2 * N]; return np.clip(c / 4, 0, 1)
def lav():
    # lav: birbirine sürtünen kabuk levhaları, aralarında kor; levhanın üstünde halat gibi kıvrımlar
    a = gurultu(1, 7, 1.8, 41); b = gurultu(1, 7, 1.8, 42); wx, wy = X + a * .020, Y + b * .020; a = gurultu(6, 60, 1.5, 43); b = gurultu(6, 60, 1.5, 44); wx = wx + a * .0042; wy = wy + b * .0042
    x, y, W = tohum(7, 51, .55); f1, f2, kim = hucre(wx, wy, x, y, None, 7, W); e1 = (f2 - f1); x, y, W2 = tohum(19, 52, .5); g1, g2, k2 = hucre(wx, wy, x, y, None, 19, W2); e2 = (g2 - g1); r = np.random.default_rng(6); lv = r.random(49)[kim]; l2 = r.random(361)[k2]
    acik = np.minimum(e1 * 1.0, e2 * (.55 + 1.3 * lv) + .10 + .5 * yum(.45, .9, lv)); G = np.clip(acik / .9, 0, 1)
    ha = gurultu(2, 10, 1.6, 45); fz = (ha * 5 + e1 * 9 + gurultu(12, 90, 1.5, 46) * .8); halat = .5 + .5 * np.sin(fz * 2.2); R = np.clip(.15 + .45 * yum(.02, .5, acik) + .22 * (lv - .5) + .16 * l2 * yum(.05, .3, e2) + .16 * halat * yum(.05, .5, acik) + .05 * gurultu(30, 300, 1.2, 47), 0, 1)
    B = np.clip(.5 + .17 * gurultu(20, 420, .95, 48), 0, 1); return R, G, B
if __name__ == '__main__':
    R, G = kopuk(); B = isikagi(); w = lambda ad, k: cv2.imwrite(f'{K}/veri/{ad}.png', (np.clip(np.stack(k[::-1], -1), 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9]); w('su_doku', (R, G, B)); print('ışık ağı ort', B.mean() * 4, 'en', B.max() * 4); w('su_lav', lav())
