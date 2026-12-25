"""Su sıçraması: birbirini çeken parçacıklardan sıvı (yakında iter, az ötede çeker). İnce su perdesi gerilince delinir, delikler büyür, geriye beyaz teller ve damlalar kalır.
Kullanım: python su.py tac|perde [parçacık çarpanı]  -> ej/efekt/su_<ad>.npy (kare, boy, boy, 2): örtü, ışık"""
import os, sys, time; os.environ.setdefault('NUMBA_CACHE_DIR', '/tmp/claude-0/s/783266936784/scratchpad/ej/efekt/nb')
import math, numpy as np, numba as nb, cv2; from numba import njit, prange
F = np.float32; nb.set_num_threads(3); RC = 2.

@njit(cache=True, fastmath=True)
def _sirala(X, G, D, bas, sira, hc):  # hücre sırası (sayarak)
    n = len(X); nx, ny, nz = D; bas[:] = 0
    for i in range(n):
        a = int((X[i, 0] - G[0]) / RC); b = int((X[i, 1] - G[1]) / RC); c = int((X[i, 2] - G[2]) / RC); h = (a * ny + b) * nz + c if 0 < a < nx - 1 and 0 < b < ny - 1 and 0 < c < nz - 1 else 0
        hc[i] = h; bas[h + 1] += 1
    for k in range(nx * ny * nz): bas[k + 1] += bas[k]
    for i in range(n - 1, -1, -1): h = hc[i]; q = bas[h + 1] - 1; bas[h + 1] = q; sira[q] = i
    # bas[h+1] şimdi h'nin başı; bir kaydır
    for k in range(nx * ny * nz): bas[k] = bas[k + 1]
    bas[nx * ny * nz] = n

@njit(parallel=True, cache=True, fastmath=True)
def _kuvvet(X, V, A, D, bas, hc, k1, k2, g1, g2):  # X, V hücre sırasında
    nx, ny, nz = D; n = len(X); rc2 = F(RC * RC)
    for i in prange(n):
        ax = F(0); ay = F(0); az = F(0); h = hc[i]; say = 0
        if h > 0:
            for a in (-1, 0, 1):
                for b in (-1, 0, 1):
                    q = h + (a * ny + b) * nz; 
                    for j in range(bas[q - 1], bas[q + 2]):
                        dx = X[i, 0] - X[j, 0]; dy = X[i, 1] - X[j, 1]; dz = X[i, 2] - X[j, 2]; r2 = dx * dx + dy * dy + dz * dz
                        if r2 >= rc2 or r2 < F(1e-8): continue
                        r = F(math.sqrt(r2)); s = r / F(1.); f = F(k1) * (F(1) - s) if s < 1 else F(-k2) * F(math.sin(math.pi * (s - 1) / (RC - 1.))); m = F(1) / r; dx *= m; dy *= m; dz *= m; w = F(1) - r / F(RC); dvx = V[i, 0] - V[j, 0]; dvy = V[i, 1] - V[j, 1]; dvz = V[i, 2] - V[j, 2]; vn = dvx * dx + dvy * dy + dvz * dz
                        if vn > F(1.2) or vn < F(-1.2): continue  # çok hızlı geçenler birbirine yapışmaz
                        f -= F(g1) * w * vn; ax += f * dx - F(g2) * w * dvx; ay += f * dy - F(g2) * w * dvy; az += f * dz - F(g2) * w * dvz; say += 1
        A[i, 0] = ax; A[i, 1] = ay; A[i, 2] = az; A[i, 3] = say

class Sivi:
    def __init__(s, X, V, G=(-230., -14., -230.), D=(230, 200, 230)): s.X = X.astype(F); s.V = V.astype(F); s.G = np.array(G, F); s.D = D; n = len(X); s.bas = np.zeros(D[0] * D[1] * D[2] + 2, np.int32); s.sira = np.zeros(n, np.int32); s.hc = np.zeros(n, np.int32); s.A = np.zeros((n, 4), F); s.no = np.arange(n)
    def adim(s, yer=.023, hava=.0011, k1=.26, k2=.05, g1=.35, g2=.02):
        _sirala(s.X, s.G, s.D, s.bas, s.sira, s.hc); o = s.sira; s.X = s.X[o]; s.V = s.V[o]; s.hc = s.hc[o]; s.no = s.no[o]; _kuvvet(s.X, s.V, s.A, s.D, s.bas, s.hc, k1, k2, g1, g2); s.V += s.A[:, :3]; v = np.sqrt((s.V ** 2).sum(1, keepdims=True)); az = np.clip(s.A[:, 3:4] / 14., .12, 1.); s.V *= 1 / (1 + hava * v / az); s.V[:, 1] -= yer; s.X += s.V
        b = s.X[:, 1] < -10; s.X[b, 1] = -10; s.V[b] *= 0

def gur1(n, r, us=-1.2, en=40):  # döngülü 1B gürültü
    f = np.fft.rfftfreq(n) * n; a = np.where((f > 0) & (f < en), np.maximum(f, 1) ** us, 0) * np.exp(2j * np.pi * r.random(len(f))); g = np.fft.irfft(a, n); return (g / g.std()).astype(F)
def tac(kat=1., tohum=4):  # suya düşen gövde: üst üste binen yay parçaları, her biri yukarı ve dışa açılan perde
    r = np.random.default_rng(tohum); X, V = [], []
    for p in range(9):
        n = int(34000 * kat * r.uniform(.6, 1.3)); a0 = r.uniform(0, 2 * np.pi); ge = r.uniform(.7, 2.0) if p else 2 * np.pi; R0 = r.uniform(16, 34); boy = r.uniform(10, 20); kal = n / (ge * R0 * boy); s = r.random(n); th = a0 + (r.random(n) - .5) * ge; T = (th * 512 / (2 * np.pi)).astype(int) % 512; g1 = gur1(512, r, -1.0, 60)[T]; g2 = gur1(512, r, -.8, 90)[T]; g3 = gur1(512, r, -.9, 50)[T]
        egim = np.radians(r.uniform(52, 78)) + .09 * g2; hiz = r.uniform(1.9, 3.3) * (1 + .15 * g1); v = hiz * (.18 + .90 * s ** .8) ; d = (r.random(n) - .5) * kal; rr = R0 + d * np.sin(egim) + s * boy * np.cos(egim); y = s * boy * np.sin(egim) - d * np.cos(egim) * .5; kx = np.clip(1 - np.abs((th - a0) / (ge * .5)) ** 6, .15, 1) if p else 1.
        cx, cz = r.uniform(-14, 14, 2) if p else (0, 0); X.append(np.stack([cx + rr * np.cos(th), y, cz + rr * np.sin(th)], 1)); vr = v * np.cos(egim) * kx; V.append(np.stack([vr * np.cos(th + .12 * g3), v * np.sin(egim) * kx, vr * np.sin(th + .12 * g3)], 1))
    n = int(16000 * kat); th = r.random(n) * 2 * np.pi; h = r.uniform(.8, 3.6, n); e = np.radians(r.normal(66, 14, n)); q = r.integers(0, 260, n); dg = np.random.default_rng(1).standard_normal((260, 3)); th = dg[q, 0] * 3 + r.normal(0, .02, n); e = np.radians(66 + 13 * dg[q, 1]) + r.normal(0, .015, n); h = np.clip(2.5 + .8 * dg[q, 2], .7, 4.4) * (1 + r.normal(0, .035, n)); X.append(np.stack([18 * np.cos(th), r.random(n) * 8, 18 * np.sin(th)], 1) + r.normal(0, 1.2, (n, 3))); V.append(np.stack([h * np.cos(e) * np.cos(th), h * np.sin(e), h * np.cos(e) * np.sin(th)], 1))
    return np.concatenate(X), np.concatenate(V)
def perde(kat=1., tohum=9):  # sudan geçen pençe: arkaya ve yana savrulan yelpaze. Filmin sağı gidiş yönü
    r = np.random.default_rng(tohum); X, V = [], []
    for p in range(8):
        n = int(34000 * kat * r.uniform(.6, 1.2)); en = r.uniform(26, 60); u = r.random(n); s = r.random(n); U = (u * 511).astype(int); g1 = gur1(512, r, -1.0, 60)[U]; g2 = gur1(512, r, -.8, 80)[U]; g3 = gur1(512, r, -.9, 60)[U]; boy = r.uniform(8, 15); kal = n / (en * boy); x0 = r.uniform(-34, 24); yan = r.choice([-1, 1]) * r.uniform(.25, 1.); egim = np.radians(r.uniform(38, 70)) + .10 * g2; hiz = r.uniform(1.7, 3.1) * (1 + .17 * g1) * (.55 + .45 * np.sin(np.pi * np.clip(u * 1.1, 0, 1))); v = hiz * (.16 + .9 * s ** .85); d = (r.random(n) - .5) * kal; yaw = np.radians(r.uniform(-28, 28)) + .10 * g3
        X.append(np.stack([x0 + (u - .5) * en, s * boy * np.sin(egim), yan * (6 + s * boy * np.cos(egim)) + d], 1)); V.append(np.stack([-v * .42 + v * np.cos(egim) * np.sin(yaw), v * np.sin(egim), yan * v * np.cos(egim) * np.cos(yaw)], 1))
    n = int(22000 * kat); q = r.integers(0, 320, n); dg = np.random.default_rng(2).standard_normal((320, 4)); e = np.radians(52 + 16 * dg[q, 0]) + r.normal(0, .015, n); h = np.clip(2.3 + .8 * dg[q, 1], .5, 4.2) * (1 + r.normal(0, .04, n)); yaw = dg[q, 2] * .9 + r.normal(0, .015, n); X.append(np.stack([dg[q, 3] * 16, r.random(n) * 6, dg[q, 2] * 6], 1) + r.normal(0, 1.1, (n, 3))); V.append(np.stack([-h * np.cos(e) * .8, h * np.sin(e), h * np.cos(e) * np.sin(yaw)], 1))
    return np.concatenate(X), np.concatenate(V)

@njit(cache=True, fastmath=True)
def _sac(P, r, k, I, W):  # noktaları resme yay (ikinci derece çekirdek), yarıçap r piksel
    H, B = I.shape[:2]
    for i in range(len(P)):
        x = P[i, 0]; y = P[i, 1]; R = r[i]; x0 = max(int(x - R), 0); x1 = min(int(x + R) + 1, B - 1); y0 = max(int(y - R), 0); y1 = min(int(y + R) + 1, H - 1); q = k[i] / (R * R)
        for a in range(y0, y1 + 1):
            for b in range(x0, x1 + 1):
                d = ((b - x) ** 2 + (a - y) ** 2) / (R * R)
                if d < 1: w = (1 - d) * q; I[a, b, 0] += w; I[a, b, 1] += w * W[i]
def resim(S, boy=512, en=330., yk=14., alt=-.06):  # yandan ve hafif üstten bakış. Işık: üst arkadan gelen güneşin suyun içindeki kaybı + tek tek damlaların parıltısı
    X = S.X; c, s = math.cos(math.radians(yk)), math.sin(math.radians(yk)); u = X[:, 0]; v = X[:, 1] * c - X[:, 2] * s * 1.; derin = X[:, 2] * c + X[:, 1] * s; olc = boy / en; P = np.stack([boy / 2 + u * olc, boy * (1 + alt) - v * olc], 1).astype(F); sr = np.random.default_rng(5).random(len(X))[S.no]
    # kaba ışık: yoğunluk ızgarasında üst arkadan toplam
    m = 72; g = np.clip(((np.stack([u, X[:, 1], X[:, 2]], 1) + [en / 2, 12, en / 2]) / en * m).astype(int), 0, m - 1); D = np.zeros((m, m, m), F); np.add.at(D, (g[:, 0], g[:, 1], g[:, 2]), 1.); D *= 1. / (en / m) ** 2 / 1.2; T = np.zeros_like(D)
    for j in range(m - 2, -1, -1): T[:, j, 1:] = (T[:, j + 1, :-1] * .72 + T[:, j + 1, 1:] * .28) + D[:, j + 1, 1:]  # ışık arkadan (-z) ve üstten
    is_ = .30 + .70 * np.exp(-T[g[:, 0], g[:, 1], g[:, 2]] * .55); ks = S.A[:, 3]; is_ = is_ * (.62 + .55 * sr ** 2) + (sr > .985) * .9; R = np.where(ks < 3, 1.25, 1.0) * olc * (.95 + .5 * sr); k = np.where(ks < 3, 2.4, 1.0) * olc * olc * .55
    su = X[:, 1] > -6; I = np.zeros((boy, boy, 2), F); _sac(P[su], np.maximum(R[su], .8).astype(F), k[su].astype(F), I, is_[su].astype(F)); a = 1 - np.exp(-I[..., 0] * 1.15); return np.stack([a, I[..., 1] / np.maximum(I[..., 0], 1e-4)], -1)

if __name__ == '__main__':
    ad = sys.argv[1]; kat = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; X, V = (tac if ad == 'tac' else perde)(kat); S = Sivi(X, V); t0 = time.time(); K = []; kare = 24; top = 300; f = 0; print(len(X), 'parçacık', flush=True); ara = top * (np.arange(kare) / (kare - 1.)) ** 1.25 + 6
    for i in range(top + 8):
        while f < kare and i >= ara[f] - 1e-6:
            K.append(resim(S)); f += 1
            if f % 6 == 0: print(f, i, round(time.time() - t0), 'yükseklik', round(float(np.percentile(S.X[:, 1], 99.5))), 'en', round(float(np.percentile(np.abs(S.X[:, 0]), 99))), 'komşu', round(float(S.A[:, 3].mean()), 1), flush=True)
        S.adim()
    K = np.stack(K); C = '/tmp/claude-0/s/783266936784/scratchpad/ej/efekt/'; np.save(C + f'su_{ad}.npy', K.astype('f2')); s = 6; b = 256; P = np.zeros((-(-len(K) // s) * b, s * b, 3), F)
    for i, k in enumerate(K): q = cv2.resize(k, (b, b), interpolation=cv2.INTER_AREA); P[i // s * b:i // s * b + b, i % s * b:i % s * b + b] = np.array([.10, .13, .16]) * (1 - q[..., :1]) + q[..., :1] * q[..., 1:] * np.array([.62, .80, .98])
    cv2.imwrite(C + f'su_{ad}.png', (np.clip(P, 0, 1) ** (1 / 2.2) * 255).astype('u1'))
