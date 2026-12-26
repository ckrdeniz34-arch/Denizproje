"""Yontuyu oyun ağının dokularına pişirir: dusuk.npz + yuksek.npz -> veri/akdev_renk.png (kar altındaki taş), akdev_normal.png (rg yön, b eski karın payı), akdev_ek.png (r pürüz, g dip karanlığı, b yanacak çatlak)
$PY pisir.py [--boy 2048] [--ss 2] [--ao 24] [--klasor veri]"""
import sys, os, time, pickle, numpy as np, numba as nb, cv2; from scipy.ndimage import distance_transform_edt
sys.path.insert(0, os.path.dirname(__file__)); from yontu import *; from renk import *; from bakis import sahne, at, kn, isinyon
@nb.njit(cache=True, fastmath=True)
def tara(uv, f, W):  # uv uzayında üçgen no ve payları
    I = np.full((W, W), -1, np.int32); B = np.zeros((W, W, 2), np.float32); E = np.full((W, W), -1e9, np.float32)
    for t in range(len(f)):
        x0, y0 = uv[f[t, 0], 0] * W, uv[f[t, 0], 1] * W; x1, y1 = uv[f[t, 1], 0] * W, uv[f[t, 1], 1] * W; x2, y2 = uv[f[t, 2], 0] * W, uv[f[t, 2], 1] * W; ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-9: continue
        L = max(np.hypot(x1 - x0, y1 - y0), np.hypot(x2 - x1, y2 - y1), np.hypot(x0 - x2, y0 - y2)); pay = -.75 * L / abs(ar)
        for y in range(max(int(np.floor(min(y0, y1, y2) - 1)), 0), min(int(np.ceil(max(y0, y1, y2) + 1)), W - 1) + 1):
            for x in range(max(int(np.floor(min(x0, x1, x2) - 1)), 0), min(int(np.ceil(max(x0, x1, x2) + 1)), W - 1) + 1):
                px, py = x + .5, y + .5; b = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / ar; c = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / ar; e = min(b, c, 1 - b - c)
                if e > pay and e > E[y, x]: E[y, x] = e if e < 0 else 1.; I[y, x] = t; B[y, x, 0] = b; B[y, x, 1] = c
    return I, B
def ara(A, F, b): return (A[F] * np.c_[1 - b[:, 0] - b[:, 1], b][..., None]).sum(1)
@nb.njit(parallel=True, fastmath=True, cache=True)
def mikro(X, N, mal):  # ağın taşıyamadığı ince kabartma: yöne eklenir
    O = np.empty_like(X)
    for i in nb.prange(len(X)):
        x, y, z = X[i]; m = mal[i]; g = .022 if m in (0, 5) else .008; e = .025
        h = lambda x, y, z: g * (fbm(x * 4.7, y * 4.7, z * 4.7, 401, 3) - .7 * abs(gur(x * 3.1, y * 3.1, z * 3.1, 402))) + (.010 * abs(gur(x * 2.2, y * 11., z * 2.2, 403)) if m == 0 else 0.)
        h0 = h(x, y, z); a = (h(x + e, y, z) - h0) / e; b = (h(x, y + e, z) - h0) / e; c = (h(x, y, z + e) - h0) / e; nx, ny, nz = N[i]; d = a * nx + b * ny + c * nz; nx -= a - d * nx; ny -= b - d * ny; nz -= c - d * nz; l = np.sqrt(nx * nx + ny * ny + nz * nz); O[i, 0] = nx / l; O[i, 1] = ny / l; O[i, 2] = nz / l
    return O
def doldur(a, w, pay=12):  # adaların dışı: önce en yakın renk, ötesi yumuşayan ortalama
    u, ii = distance_transform_edt(~w, return_indices=True); y = a[ii[0], ii[1]]; P_, W_ = [np.where(w[..., None], a, 0).astype(np.float32)], [w.astype(np.float32)]; r = lambda x: x.reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2, x.shape[2]).mean((1, 3))
    while P_[-1].shape[0] > 4: P_.append(r(P_[-1])); W_.append(r(W_[-1][..., None])[..., 0])
    z = P_[-1] / np.maximum(W_[-1], 1e-6)[..., None]
    for p, q in zip(P_[-2::-1], W_[-2::-1]): z = cv2.resize(z, (p.shape[1], p.shape[0])).reshape(p.shape); k = np.clip(q * 1.5, 0, 1)[..., None]; z = z * (1 - k) + k * p / np.maximum(q, 1e-6)[..., None]
    k = np.clip((u - pay) / 14, 0, 1)[..., None]; return y * (1 - k) + z * k
def teget(v, f, uv, n):  # köşe teğeti (runtime ile aynı kurulur)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ua, ub, uc = uv[f[:, 0]], uv[f[:, 1]], uv[f[:, 2]]; e1, e2 = b - a, c - a; d1, d2 = ub - ua, uc - ua; r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]; s = np.sign(r) / np.maximum(np.abs(r), 1e-12); al_ = np.linalg.norm(np.cross(e1, e2), axis=1); T = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * s[:, None]; B = (e2 * d1[:, :1] - e1 * d2[:, :1]) * s[:, None]; T = T / np.maximum(np.linalg.norm(T, axis=1), 1e-12)[:, None] * al_[:, None]; B = B / np.maximum(np.linalg.norm(B, axis=1), 1e-12)[:, None] * al_[:, None]
    X = lambda A: np.stack([np.bincount(f.ravel(), np.repeat(A[:, k], 3), len(v)) for k in range(3)], 1); T, B = X(T), X(B); T = T - n * (T * n).sum(1)[:, None]; l = np.linalg.norm(T, axis=1); T = np.where(l[:, None] > 1e-9, T / np.maximum(l, 1e-9)[:, None], np.cross(n, [.31, .77, .55])); T /= np.maximum(np.linalg.norm(T, axis=1), 1e-9)[:, None]; return T, np.where((np.cross(n, T) * B).sum(1) < 0, -1., 1.)
if __name__ == '__main__':
    t0 = time.time(); BOY, SS, KA = int(al('--boy', 2048)), int(al('--ss', 2)), int(al('--ao', 24)); W = BOY * SS; g, y = np.load(IS + 'dusuk.npz'), np.load(IS + 'yuksek.npz'); O = pickle.load(open(IS + 'parca.pkl', 'rb')); v, f, uv, n, nk, par = [g[a] for a in ('v', 'f', 'uv', 'n', 'nk', 'par')]; adl = [str(a) for a in g['ad']]; fp = par[f[:, 0]]; k = fp >= 0; F = f[k]; I, B = tara(uv.astype(np.float64), F.astype(np.int64), W); yy, xx = np.nonzero(I >= 0); T, isa = teget(v, f, uv, n); print('doluluk', round(len(yy) / W / W, 3), round(time.time() - t0, 1), flush=True)
    V, FY, no = y['v'], y['f'], y['no']; yad = [str(a) for a in y['ad']]; ekl = [a for a in O if O[a].get('ek')]; NO_ = {a: i for i, a in enumerate(yad)}; NO_.update({a: 200 + i for i, a in enumerate(ekl)}); NY = kn(V, FY); fn = no[FY[:, 0]]; dur = np.array([not any(b in ('kaya', 'gurz', 'bakl') for b in ([yad[j][:4]] if j < 200 else [ekl[j - 200][:4]])) for j in fn]); HEP = sahne(V, FY[dur]); hn = fn[dur]
    im = np.zeros((W, W, 9), np.float32); tp = fp[k][I[yy, xx]]; kayip = 0
    for j in np.unique(tp):
        a = adl[j]; o = O[a]; m = np.flatnonzero(tp == j); Y, X = yy[m], xx[m]; t = I[Y, X]; b = B[Y, X]; ft = F[t]; p = ara(v, ft, b); q = ara(nk, ft, b); q /= np.maximum(np.linalg.norm(q, axis=1), 1e-9)[:, None]; N0 = ara(n, ft, b); N0 /= np.maximum(np.linalg.norm(N0, axis=1), 1e-9)[:, None]; T0 = ara(T, ft, b); T0 -= N0 * (T0 * N0).sum(1)[:, None]; T0 /= np.maximum(np.linalg.norm(T0, axis=1), 1e-9)[:, None]; B0 = np.cross(N0, T0) * isa[ft[:, 0]][:, None]
        fj = FY[fn == NO_[a]]; b0 = fj.min(); vj = V[b0:fj.max() + 1]; nj = NY[b0:fj.max() + 1]; fj = fj - b0; S = sahne(vj, fj); dis = .12 if o.get('ek') else .95; r = np.full(len(p), -1, np.int64); U = np.zeros(len(p), np.float32); Z = U.copy()
        for pay in ((dis * .3, dis * .3), (dis, dis), (dis * 1.6, dis * 2.)):
            e = r < 0
            if e.any(): r[e], _, U[e], Z[e] = at(S, p[e] + q[e] * pay[0], -q[e], sum(pay))
        e = r < 0; kayip += int(e.sum()); r2 = np.where(e, 0, r); H = np.where(e[:, None], p, ara(vj, fj[r2], np.c_[U, Z])); M = np.where(e[:, None], N0, ara(nj, fj[r2], np.c_[U, Z])); M /= np.maximum(np.linalg.norm(M, axis=1), 1e-9)[:, None]
        # dip karanlığı: seyrek noktada, komşu parçaların payı yarım (hareket edince açılırlar)
        s = np.flatnonzero((Y % SS == 0) & (X % SS == 0)); A0 = np.zeros((BOY + 1, BOY + 1), np.float32); D0 = np.zeros((BOY + 1, BOY + 1), np.float32)
        if len(s):
            ao = np.zeros(len(s), np.float32)
            for e2 in isinyon(M[s], KA, j + 1): tt, uz, _, _ = at(HEP, H[s] + M[s] * .035, e2, 6.5); bn = hn[np.maximum(tt, 0)] == NO_[a]; ao += np.where(tt < 0, 1., np.where(bn, np.clip(uz / 6.5, 0, 1) ** 2 * .5, .45 + .4 * np.clip(uz / 6.5, 0, 1)))
            A0[Y[s] // SS, X[s] // SS] = ao / KA; D0[Y[s] // SS, X[s] // SS] = 1
            A1 = cv2.blur(A0, (3, 3)) * 9; D1 = cv2.blur(D0, (3, 3)) * 9; A0 = np.where(D1 > 0, A1 / np.maximum(D1, .5), .7)
        else: A0[:] = .7
        ao = A0[Y // SS, X // SS]; mal = np.full(len(H), o['mal']); H = H.astype(np.float64); A = np.c_[np.zeros((len(H), 3)), np.full(len(H), .5), M] if o.get('ek') else nitelik(H, o['P'], o['D'], o['Q'], LT, o['L'], len(o['L']), o['B']); M2 = mikro(H, M.astype(np.float64), mal); kar = A[:, 0].copy(); A = A.astype(np.float64); C = boya(H, M2, A, mal, np.clip(ao * 1.25, 0, 1).astype(np.float64), PAL, AG); kr = C[:, 5].copy(); A[:, 0] = 0; X3 = M2.copy(); X3[:, 1] = -1.0  # kar altındaki taş: yukarı bakmıyormuş gibi boya
        C0 = boya(H, X3, A, mal, np.clip(ao * 1.25, 0, 1).astype(np.float64), PAL, AG); M3 = np.where((kar > .5)[:, None], M, M2); im[Y, X, 0:3] = C0[:, :3]; im[Y, X, 3] = (M3 * T0).sum(1); im[Y, X, 4] = (M3 * B0).sum(1); im[Y, X, 5] = kr; im[Y, X, 6] = C0[:, 3]; im[Y, X, 7] = ao; im[Y, X, 8] = C0[:, 4]
        if j % 10 == 0: print(a, round(time.time() - t0, 1), flush=True)
    w = np.zeros((W, W), np.float32); w[yy, xx] = 1; r = lambda x: x.reshape(BOY, SS, BOY, SS, -1).mean((1, 3)); w2 = r(w[..., None])[..., 0]; im = r(im) / np.maximum(w2, 1e-6)[..., None]; im = doldur(im, w2 > 0); srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055); y8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); K = al('--klasor', os.path.join(os.path.dirname(__file__), '../../veri')) + '/'
    xy = im[..., 3:5]; l = np.maximum(np.linalg.norm(xy, axis=2), 1e-9)[..., None]; xy = xy * np.minimum(1, .98 / l); cv2.imwrite(K + 'akdev_renk.png', y8(srgb(im[..., :3]))[..., ::-1]); cv2.imwrite(K + 'akdev_normal.png', np.dstack([y8(im[..., 5]), y8(xy[..., 1] * .5 + .5), y8(xy[..., 0] * .5 + .5)])); cv2.imwrite(K + 'akdev_ek.png', np.dstack([y8(im[..., 8]), y8(im[..., 7]), y8(im[..., 6])]))
    np.savez(IS + 'teget.npz', t=T, s=isa); print('ıska', kayip, 'bitti', round(time.time() - t0, 1), 'sn')
