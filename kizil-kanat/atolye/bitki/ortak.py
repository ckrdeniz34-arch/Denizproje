"""Bitki atölyesinin ortak aletleri: üçgen boyayıcı (numba), geometri toplayıcı, gürültü, doldurma, resim.
Bütün uzunluklar metre. Kart uzayı: x enine, y dal boyunca (0 dip, L uç), z karttan dışarı (bakana doğru)."""
import os
os.environ.setdefault('NUMBA_NUM_THREADS', '3'); os.environ.setdefault('NUMBA_CACHE_DIR', '/tmp/claude-0/s/783266936784/scratchpad/ej/bitki/nb')
import numpy as np, numba as nb, math
KARALAMA = os.environ.get('BITKI_KARALAMA', '/tmp/claude-0/s/783266936784/scratchpad/ej/bitki/'); os.makedirs(KARALAMA, exist_ok=True)
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + '/'

@nb.njit(parallel=True, fastmath=True, cache=True)
def boya(P, W, H, alfa, UV, esik, serit=24):
    """P (n,3,3): örnek uzayında köşeler (x sağa, y aşağı, z büyük = yakın). alfa: (h,w) kaplama dokusu ya da (1,1). Çıkan: üçgen no, b1, b2, derinlik, kat sayısı"""
    ID = np.full((H, W), -1, np.int32); B1 = np.zeros((H, W), np.float32); B2 = np.zeros((H, W), np.float32); Z = np.full((H, W), -1e30, np.float32); K = np.zeros((H, W), np.uint16); n = P.shape[0]; ah, aw = alfa.shape; dokulu = ah > 1
    for s in nb.prange(serit):
        ya, yb = s * H // serit, (s + 1) * H // serit
        for t in range(n):
            x0, y0, z0 = P[t, 0, 0], P[t, 0, 1], P[t, 0, 2]; x1, y1, z1 = P[t, 1, 0], P[t, 1, 1], P[t, 1, 2]; x2, y2, z2 = P[t, 2, 0], P[t, 2, 1], P[t, 2, 2]
            ya_ = max(int(math.ceil(min(y0, y1, y2) - .5)), ya); yb_ = min(int(math.floor(max(y0, y1, y2) - .5)), yb - 1)
            if ya_ > yb_: continue
            xa = max(int(math.ceil(min(x0, x1, x2) - .5)), 0); xb = min(int(math.floor(max(x0, x1, x2) - .5)), W - 1)
            if xa > xb: continue
            D = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if abs(D) < 1e-9: continue
            iD = 1. / D
            for j in range(ya_, yb_ + 1):
                py = j + .5 - y0
                for i in range(xa, xb + 1):
                    px = i + .5 - x0; b = (px * (y2 - y0) - (x2 - x0) * py) * iD
                    if b < 0: continue
                    c = ((x1 - x0) * py - px * (y1 - y0)) * iD
                    if c < 0 or b + c > 1: continue
                    if dokulu:
                        a = 1 - b - c; u = (UV[t, 0, 0] * a + UV[t, 1, 0] * b + UV[t, 2, 0] * c) * aw - .5; v = (UV[t, 0, 1] * a + UV[t, 1, 1] * b + UV[t, 2, 1] * c) * ah - .5
                        ui = int(math.floor(u)); vi = int(math.floor(v)); fu = u - ui; fv = v - vi; u0 = min(max(ui, 0), aw - 1); u1 = min(max(ui + 1, 0), aw - 1); v0 = min(max(vi, 0), ah - 1); v1 = min(max(vi + 1, 0), ah - 1)
                        if (alfa[v0, u0] * (1 - fu) + alfa[v0, u1] * fu) * (1 - fv) + (alfa[v1, u0] * (1 - fu) + alfa[v1, u1] * fu) * fv < esik: continue
                    K[j, i] += 1; z = z0 + (z1 - z0) * b + (z2 - z0) * c
                    if z > Z[j, i]: Z[j, i] = z; ID[j, i] = t; B1[j, i] = b; B2[j, i] = c
    return ID, B1, B2, Z, K

class Yigin:
    """Üçgen toplayıcı: köşeler, renk (doğrusal), yön, geçirgenlik (1 yaprak, 0 odun), ek"""
    def __init__(s): s.P = []; s.R = []; s.N = []; s.G = []; s.E = []
    def ekle(s, P, R, N, G, E=0.):
        n = len(P); s.P.append(np.asarray(P, 'f4').reshape(n, 3, 3)); b = lambda a, k: np.broadcast_to(np.asarray(a, 'f4'), (n, k) if k else (n,)).copy(); s.R.append(b(R, 3)); s.N.append(b(N, 3)); s.G.append(b(G, 0)); s.E.append(b(E, 0))
    def al(s): return tuple(np.concatenate(a) for a in (s.P, s.R, s.N, s.G, s.E))
    # yassı iğneler / ince yapraklar: dipten uca, ortası geniş uçurtma (2 üçgen)
    def igne(s, p, d, boy, en, renk, nrm, gecir=1., yan=None, orta=.38, ek=0.):
        p = np.asarray(p, 'f4'); d = brm(d); n = len(p); boy = np.broadcast_to(boy, n)[:, None]; en = np.broadcast_to(en, n)[:, None] * .5
        if yan is None: yan = brm(np.cross(d, (0, 0, 1)) + 1e-6)
        m = p + d * boy * orta; u = p + d * boy; s.ekle(np.concatenate([np.stack([p, m + yan * en, m - yan * en], 1), np.stack([m - yan * en, m + yan * en, u], 1)]), cift(renk, n), cift(nrm, n), cift1(gecir, n), cift1(ek, n))
    # ince dal: k kenarlı boru; Q (m,3) yol, r (m) yarıçap
    def boru(s, Q, r, renk, k=5, ek=0., gecir=0.):
        Q = np.asarray(Q, 'f4'); r = np.broadcast_to(np.asarray(r, 'f4'), len(Q)); t = np.gradient(Q, axis=0); t = brm(t); a = brm(np.cross(t, (.13, .21, .97)) + 1e-6); b = np.cross(t, a); th = np.arange(k) * 2 * np.pi / k; h = a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None]; V = Q[:, None] + h * r[:, None, None]; j = (np.arange(k) + 1) % k
        A, B, C, D = V[:-1], V[:-1][:, j], V[1:], V[1:][:, j]; n = ((h[:-1] + h[:-1][:, j] + h[1:] + h[1:][:, j]) / 4).reshape(-1, 3); R = np.broadcast_to(np.asarray(renk, 'f4'), (len(Q) - 1, k, 3)) if np.ndim(renk) < 2 else np.repeat(np.asarray(renk, 'f4')[:-1, None], k, 1)
        s.ekle(np.stack([A, B, C], 2).reshape(-1, 3, 3), R.reshape(-1, 3), n, gecir, ek); s.ekle(np.stack([B, D, C], 2).reshape(-1, 3, 3), R.reshape(-1, 3), n, gecir, ek)
def cift(a, n): a = np.broadcast_to(np.asarray(a, 'f4'), (n, 3)); return np.concatenate([a, a])
def cift1(a, n): a = np.broadcast_to(np.asarray(a, 'f4'), (n,)); return np.concatenate([a, a])
def brm(v): v = np.asarray(v, 'f8'); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def srgb(l): l = np.clip(l, 0, 1); return np.where(l <= .0031308, l * 12.92, 1.055 * np.power(np.maximum(l, 1e-9), 1 / 2.4) - .055)
def dogrusal(s): s = np.asarray(s, 'f8'); return np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
def hx(h): return dogrusal(np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255)

def coz(ID, B1, B2, Z, K, R, N, G, E, S, W, H):
    """örnekleri S x S küçült: renk alfa ağırlıklı. Döner: kaplama, renk, yön, geçirgenlik (kat sayısıyla azalır), ek, derinlik"""
    m = ID >= 0; w = m.astype('f4'); i = np.where(m, ID, 0); kat = np.exp(-.30 * np.maximum(K.astype('f4') - 1, 0)); say = lambda a: a.reshape(H, S, W, S, *a.shape[2:]).mean((1, 3)); A = say(w); ag = np.maximum(A, 1e-6)
    o = lambda a: say(a * (w if a.ndim == 2 else w[..., None])) / (ag if a.ndim == 2 else ag[..., None]); return A, o(R[i]), o(N[i]), o(G[i] * kat), o(E[i]), o(np.where(m, Z, 0))

def doldur(A, C, tur=9):
    """saydam yerleri en yakın dolu renkle doldur (it-çek piramidi): kenarda koyu ya da açık saçak kalmaz"""
    import cv2
    C = np.asarray(C, 'f4'); A = np.asarray(A, 'f4'); py = [(C * A[..., None], A)]
    for _ in range(tur):
        c, a = py[-1]
        if min(a.shape) < 2: break
        w, h = max(1, a.shape[1] // 2), max(1, a.shape[0] // 2); py.append((cv2.resize(c, (w, h), interpolation=cv2.INTER_AREA).reshape(h, w, -1), cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).reshape(h, w)))
    c, a = py[-1]; alt = c / np.maximum(a, 1e-6)[..., None]
    for c, a in py[-2::-1]:
        h, w = a.shape; b = cv2.resize(alt, (w, h), interpolation=cv2.INTER_LINEAR).reshape(h, w, -1); k = np.clip(a * 1.0, 0, 1)[..., None]; alt = c / np.maximum(a, 1e-6)[..., None] * k + b * (1 - k)
    return alt

def gur2(sekil, hucre, tohum=0, okt=4, periyot=False, kes=.5):
    """değer gürültüsü 0-1; hucre: (y, x) hücre sayısı; periyot: yatay eksende kendini tekrar eder"""
    r = np.random.default_rng(tohum); H, W = sekil; o = np.zeros(sekil, 'f8'); g = 1.; t = 0.
    for k in range(okt):
        hy, hx_ = max(1, int(round(hucre[0] * 2 ** k))), max(1, int(round(hucre[1] * 2 ** k))); T = r.random((hy + 2, hx_ + 2))
        if periyot: T[:, hx_] = T[:, 0]; T[:, hx_ + 1] = T[:, 1]
        y = np.linspace(0, hy, H, endpoint=False); x = np.linspace(0, hx_, W, endpoint=False); yi = y.astype(int); xi = x.astype(int); fy = (y - yi)[:, None]; fx = (x - xi)[None]; fy = fy * fy * (3 - 2 * fy); fx = fx * fx * (3 - 2 * fx)
        o += g * ((T[yi][:, xi] * (1 - fx) + T[yi][:, xi + 1] * fx) * (1 - fy) + (T[yi + 1][:, xi] * (1 - fx) + T[yi + 1][:, xi + 1] * fx) * fy); t += g; g *= kes
    return o / t
def yaz8(yol, a):
    from PIL import Image
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(yol)
