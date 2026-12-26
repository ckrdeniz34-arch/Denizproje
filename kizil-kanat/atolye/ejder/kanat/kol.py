"""Kol, bilek ve parmak yüzeylerinin (s: boyunca, u: çevrede) ızgarasında çıkarılması. Üst ve alt yarı ayrı; u=-1 ön, u=+1 arka; zar tarafında deri zara yumuşak iner."""
from kas import *
import time, cv2, warnings
from numba.core.errors import NumbaWarning
warnings.simplefilter('ignore', NumbaWarning)
from scipy.ndimage import gaussian_filter1d
_d = np.load(B + 'yuzey.npz'); ZH = _d['H'].astype(np.float64); ZO = 2
_m = (_d['etiket'] > 0).astype(np.uint8); ZI = (cv2.distanceTransform(_m, cv2.DIST_L2, 5) - cv2.distanceTransform(1 - _m, cv2.DIST_L2, 5)).astype(np.float64) * ZO / PX  # zar içi +, dışı -
@nb.njit(fastmath=True, inline='always')
def orn(A, x, z):
    q = (x - X0) * PX / ZO - .5; w = (z - Z0) * PX / ZO - .5; h, g = A.shape; q = min(max(q, 0.), g - 1.001); w = min(max(w, 0.), h - 1.001); i = int(q); j = int(w); a = q - i; b = w - j
    return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b
@nb.njit(fastmath=True)
def uzak(x, y, z, K, L, kz, tz, zar, tup, H, I):
    """Birleşik uzaklık; L: aday koniler; kz: zar dolgusu; tup>=0: yalnız o tüpün demetleri, tup<=-2: o tüp dışındakiler."""
    d = 1e9; no = -1.; g = 1e9; gk = .03
    for ii in range(len(L)):
        q = K[L[ii]]
        if (tup >= 0 and q[9] != tup) or (tup <= -2 and q[9] == -2 - tup): continue
        e = koni(x, y, z, q)
        if q[10] != no:
            if g < 1e8: d = yumin(d, g, gk)
            no = q[10]; g = e; gk = q[8]
        elif e < g: g = e
    if g < 1e8: d = yumin(d, g, gk)
    if zar:
        ic = orn(H, x, z); di = orn(I, x, z); e = abs(y - ic) * .96 - tz
        if di < 0: e = (max(e, 0.) ** 2 + di * di) ** .5
        d = yumin(d, e, kz)
    return d
@nb.njit(fastmath=True, parallel=True)
def yanlar(C, S, F, RB, K, LL, LN, tup, sg):
    """Zar yokken tüpün yana doğru yarıçapı: dolgunun başlayacağı yer."""
    n = len(C); R = np.zeros(n)
    for i in nb.prange(n):
        L = LL[i, :LN[i]]; r = RB[i]
        for _ in range(24):
            d = uzak(C[i, 0] + S[i, 0] * r * sg, C[i, 1] + S[i, 1] * r * sg, C[i, 2] + S[i, 2] * r * sg, K, L, .01, .0, False, tup, ZH_, ZI_); r -= d * .9
            if r < .001: r = .001; break
            if d < .0003: break
        R[i] = r
    return R
ZH_, ZI_ = np.zeros((2, 2)), np.zeros((2, 2))
@nb.njit(fastmath=True, parallel=True)
def isle(C, N, S, W0, W1, F0, F1, KZ, RB, u, K, LL, LN, tup, tz, H, I, kt=.07):
    """Dönüş: konum (n, 2*m, 3), normal. F0/F1: 1 ise o kenarda zar var."""
    n = len(C); m = len(u); X = np.zeros((n, 2 * m, 3)); NN = np.zeros((n, 2 * m, 3))
    for i in nb.prange(n):
        L = LL[i, :LN[i]]
        for t in range(2):
            sg = 1. if t == 0 else -1.
            for j in range(m):
                v = abs(u[j]); yan = 1. if u[j] > 0 else -1.; f = (F1[i] if u[j] > 0 else F0[i]) > 0; w = W1[i] if u[j] > 0 else W0[i]
                mx, my, mz = S[i, 0] * yan, S[i, 1] * yan, S[i, 2] * yan; ox, oy, oz = C[i, 0], C[i, 1], C[i, 2]
                if f:
                    qx = C[i, 0] + mx * w; qz = C[i, 2] + mz * w; qy = orn(H, qx, qz); mx, my, mz = qx - C[i, 0], qy - C[i, 1], qz - C[i, 2]; l = (mx * mx + my * my + mz * mz) ** .5; mx /= l; my /= l; mz /= l
                    o = .90 * v ** 3.; a = np.radians(84.) * v * (1 - .34 * v ** 6); ox += (qx - ox) * o; oz += (qz - oz) * o; b = min(1., o * 2.2); b = b * b * (3 - 2 * b); oy = C[i, 1] * (1 - b) + orn(H, ox, oz) * b
                else: a = np.radians(90.) * v
                dn = mx * N[i, 0] + my * N[i, 1] + mz * N[i, 2]; ca, sa = np.cos(a), np.sin(a)
                # zar kola eğik girer: yan yön zara, dik yön zarın normaline döner
                px, py, pz = N[i, 0] - mx * dn, N[i, 1] - my * dn, N[i, 2] - mz * dn; l = (px * px + py * py + pz * pz) ** .5; px /= l; py /= l; pz /= l; q = v * v
                px = N[i, 0] * (1 - q) + px * q; py = N[i, 1] * (1 - q) + py * q; pz = N[i, 2] * (1 - q) + pz * q
                dx = px * ca * sg + mx * sa; dy = py * ca * sg + my * sa; dz = pz * ca * sg + mz * sa; l = (dx * dx + dy * dy + dz * dz) ** .5; dx /= l; dy /= l; dz /= l
                R = RB[i]
                for _ in range(16):  # önce kendi demetleri
                    d = uzak(ox + dx * R, oy + dy * R, oz + dz * R, K, L, KZ[i], tz, f, tup, H, I); R -= d * .85
                    if R < .001: R = .001; break
                    if abs(d) < .0004: break
                x, y, z = ox + dx * R, oy + dy * R, oz + dz * R; h = .004
                # öbür tüplerle birleşme: dikiş yerinde deri kabarır, normal ortaklaşır
                e = uzak(x, y, z, K, L, KZ[i], tz, False, -2 - tup, H, I); d = yumin(0., e, kt); q = min(-d, kt * .25); x += dx * q; y += dy * q; z += dz * q
                g = np.zeros(3)
                for a in range(3):
                    for w2 in (1., -1.): X_, Y_, Z_ = x + (h * w2 if a == 0 else 0.), y + (h * w2 if a == 1 else 0.), z + (h * w2 if a == 2 else 0.); g[a] += w2 * yumin(uzak(X_, Y_, Z_, K, L, KZ[i], tz, f, tup, H, I), uzak(X_, Y_, Z_, K, L, KZ[i], tz, False, -2 - tup, H, I), kt)
                gx, gy, gz = g[0], g[1], g[2]
                if f and v > .84:  # zarın üstüne oturt
                    b = (v - .84) / .16; b = b * b * (3 - 2 * b); x += (qx - x) * b; y += (qy - y) * b; z += (qz - z) * b
                l = (gx * gx + gy * gy + gz * gz) ** .5 + 1e-12; X[i, t * m + j, 0] = x; X[i, t * m + j, 1] = y; X[i, t * m + j, 2] = z; NN[i, t * m + j, 0] = gx / l; NN[i, t * m + j, 1] = gy / l; NN[i, t * m + j, 2] = gz / l
    return X, NN
def aday(C, R):
    """Her kesit için yakındaki koniler."""
    a, b = KON[:, :3], KON[:, 4:7]; r = np.maximum(KON[:, 3], KON[:, 7]); L = []
    for c, q in zip(C, R): e = b - a; t = np.clip(((c - a) * e).sum(1) / np.maximum((e * e).sum(1), 1e-12), 0, 1); L.append(np.nonzero(np.linalg.norm(a + e * t[:, None] - c, axis=1) - r < q + .10)[0])
    n = max(map(len, L)); M = np.zeros((len(L), n), np.int64); k = np.array(list(map(len, L)))
    for i, q in enumerate(L): M[i, :len(q)] = q
    return M, k
# ---- tüpler: eksen, çerçeve, zar tarafı, dolgu genişliği ----
def tupler(sik=1.):
    R = {}; W = np.linalg.norm(np.diff(KOL_E, axis=0), axis=1).sum(); n = int(6.35 / .006 * sik); us = np.linspace(0, .4, 200); L0 = np.nonzero(KON[:, 9] == T_KOL)[0]; du = np.array([uzak(*(BILEK + Da * a), KON, L0, .05, .004, False, T_KOL, ZH, ZI) for a in us]); t = np.linspace(-.02, 1 + (us[np.argmax(du > 0)] - .002) / W, n)  # son halka: bilek topuzunun ucu
    x = np.linspace(0, 1, len(KOL_E)); C = np.stack([np.interp(t, x, KOL_E[:, k]) for k in range(3)], 1); C[t > 1] = BILEK + Da * ((t[t > 1] - 1) * W)[:, None]; C[t < 0] = OMUZ + Du * (t[t < 0] * W)[:, None]
    D = birim(np.gradient(C, axis=0)); D, N, S = cerceve(D); yb = np.interp(t, [-.03, .1, .25, .42, .5, .62, .85, .97, 1.01, 1.056], [.42, .42, .345, .30, .30, .30, .225, .235, .23, .16])
    R['kol'] = dict(C=C, N=N, S=S, t=t, L=W, F0=(t < .972).astype(float), F1=(t < .985).astype(float), KZ=np.interp(t, [0, .3, .6, 1], [.10, .075, .06, .05]), RB=yb * 1.75, tup=T_KOL, dol=np.interp(t, [0, .3, .6, .90, .972], [.10, .075, .06, .05, 0]), ys=.05)
    for p in ('p1', 'p2', 'p3', 'p4'):
        q = PC[p]; n = int(q['L'] / .0065 * sik); t = np.linspace(.012, q['uc'], n); C = pnok(p, t); D, N, S = cerceve(np.gradient(C, axis=0)); r = q['r'](t)
        R[p] = dict(C=C, N=N, S=S, t=t, L=q['L'], F0=np.zeros(n) if p == 'p1' else (t < 1).astype(float), F1=(t < 1).astype(float), KZ=r * .30 + .012, RB=r * 2.1 + .05, tup=q['no'], dol=(r * .30 + .018) * np.clip((1 - t) * q['L'] / .10, 0, 1), ys=.03)
    q = BP; n = int(q['L'] / .004 * sik); t = np.linspace(.0, .999, n); C = pnok('bp', t); D, N, S = cerceve(np.gradient(C, axis=0)); r = bp_r(t); R['bp'] = dict(C=C, N=N, S=S, t=t, L=q['L'], F0=np.zeros(n), F1=np.zeros(n), KZ=r * .5, RB=r * 1.8 + .02, tup=T_BP, dol=r * 0, ys=.02); return R
MU = dict(kol=80, p1=34, p2=34, p3=34, p4=34, bp=26)
def yuzeyler(sik=1.):
    T = tupler(sik)
    for ad, q in T.items():
        m = int(MU[ad] * sik) | 1; u = np.linspace(-1, 1, m); LL, LN = aday(q['C'], q['RB'] * 1.35)
        for k, sg in (('W0', -1.), ('W1', 1.)): w = yanlar(q['C'], q['S'], q['F0'], q['RB'], KON, LL, LN, q['tup'], sg); q[k] = gaussian_filter1d(w, q['ys'] / q['L'] * len(w), mode='nearest') + q['dol']
        X, NN = isle(q['C'], q['N'], q['S'], q['W0'], q['W1'], q['F0'], q['F1'], q['KZ'], q['RB'], u, KON, LL, LN, q['tup'], .004, ZH, ZI); q.update(u=u, X=X, NN=NN, m=m)
    return T
def izgara(X, m):
    """(n, 2m) ızgarayı ağa çevirir (üst + alt)."""
    n = X.shape[0]; F = []
    for t in range(2):
        a = np.arange(n - 1)[:, None] * 2 * m + t * m + np.arange(m - 1)[None]; a = a.ravel(); q = np.concatenate([np.stack([a, a + 2 * m, a + 1], 1), np.stack([a + 1, a + 2 * m, a + 2 * m + 1], 1)]); F.append(q if t == 0 else q[:, ::-1])
    return X.reshape(-1, 3), np.concatenate(F)
if __name__ == '__main__':
    nb.set_num_threads(3); t = time.time(); T = yuzeyler(); print('yüzey', round(time.time() - t, 1), 's', {a: q['X'].shape for a, q in T.items()})
    import pickle; pickle.dump(T, open(B + 'yontu.pkl', 'wb'))
    from vekil import birlestir, ayna
    v, f = birlestir([izgara(q['X'], q['m']) for q in T.values()]); a, b = ayna(v, f); v, f = birlestir([(v, f), (a, b)]); np.savez(B + 'k_kol.npz', v=v.astype(np.float32), f=f, tur='govde'); print(len(f))
