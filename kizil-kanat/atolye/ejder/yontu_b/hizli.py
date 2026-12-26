"""Hızlı kil bakışı (sırasız, yazılım tarayıcı): python hizli.py cikti.png 'ad,ad' parca.npz... [--en 800] [--or .6] [--sut 2] [--renk] [--aci ad:p:b:fov|oN]
gor.py ile aynı açılar; gölge haritası + derinlikten oyuk karartması"""
import sys, os, numpy as np, numba as nb, cv2, time, re
nb.set_num_threads(3)
@nb.njit(cache=True, fastmath=True)
def cizgi_tara(P, N, C, F, W, H, Z, B, K):
    for f in range(len(F)):
        a, b, c = F[f]; x0 = P[a, 0]; y0 = P[a, 1]; x1 = P[b, 0]; y1 = P[b, 1]; x2 = P[c, 0]; y2 = P[c, 1]
        if P[a, 2] <= 0 or P[b, 2] <= 0 or P[c, 2] <= 0: continue
        al = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if al == 0: continue
        xa = max(0, int(np.ceil(min(x0, x1, x2) - .5))); xb = min(W - 1, int(np.floor(max(x0, x1, x2) - .5))); ya = max(0, int(np.ceil(min(y0, y1, y2) - .5))); yb = min(H - 1, int(np.floor(max(y0, y1, y2) - .5)))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                px = x + .5; py = y + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / al; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / al; w0 = 1 - w1 - w2
                if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6: continue
                z = w0 * P[a, 2] + w1 * P[b, 2] + w2 * P[c, 2]
                if z < Z[y, x]:
                    Z[y, x] = z
                    if B.shape[0] > 1:
                        for q in range(3): B[y, x, q] = w0 * N[a, q] + w1 * N[b, q] + w2 * N[c, q]; K[y, x, q] = w0 * C[a, q] + w1 * C[b, q] + w2 * C[c, q]
@nb.njit(cache=True, fastmath=True)
def _n(V, F):
    N = np.zeros_like(V)
    for f in range(len(F)):
        a, b, c = F[f]; u0 = V[b, 0] - V[a, 0]; u1 = V[b, 1] - V[a, 1]; u2 = V[b, 2] - V[a, 2]; v0 = V[c, 0] - V[a, 0]; v1 = V[c, 1] - V[a, 1]; v2 = V[c, 2] - V[a, 2]; n0 = u1 * v2 - u2 * v1; n1 = u2 * v0 - u0 * v2; n2 = u0 * v1 - u1 * v0
        for i in (a, b, c): N[i, 0] += n0; N[i, 1] += n1; N[i, 2] += n2
    for i in range(len(V)):
        l = np.sqrt(N[i, 0] ** 2 + N[i, 1] ** 2 + N[i, 2] ** 2) + 1e-20
        for q in range(3): N[i, q] /= l
    return N
def bir(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def aci_listesi(): s = open(os.path.dirname(os.path.abspath(__file__)) + '/gor.py').read(); a = s.index('ACI = dict('); b = s.index("\ncikti, ad"); return eval(s[a + 6:b])
def ciz(cikti, adlar, parcalar, en=800, oran=.6, sut=2, renkli=False, ek=(), ss=2, zz_=None):
    A = aci_listesi(); ad = [a for a in adlar.split(',') if a]
    for e in ek: n, p, b, f = e.split(':'); A[n] = (tuple(map(float, p.split(','))), tuple(map(float, b.split(','))), f if f[0] == 'o' else float(f)); ad.append(n)
    V, F, N, C, o = [], [], [], [], 0
    for p in parcalar:
        d = np.load(p, allow_pickle=True) if isinstance(p, str) else p; v = d['v'].astype(np.float64); f = d['f'].astype(np.int64)
        if zz_: q = (v[f[:, 0], 2] > zz_[0]) & (v[f[:, 0], 2] < zz_[1]); f = f[q]
        V.append(v); F.append(f + o); N.append(_n(v, f)); o += len(v)
        C.append(d['renk'].astype(np.float64) if renkli and 'renk' in d else np.repeat([[.40, .355, .32] if not (isinstance(p, str) and 'parca' in p) else [.27, .235, .20]], len(v), 0))
    V, F, N, C = np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(C); W, H = en * ss, int(en * oran) * ss; kare = []; bos = np.zeros((1, 1, 3))
    for a in ad:
        p, b, fv = A[a]; p, b = np.array(p, float), np.array(b, float); g = bir(b - p); up = np.array([0, 1., 0]) if abs(g[1]) < .999 else np.array([0, 0, -1.]) * (1 if g[1] < 0 else 1); s = bir(np.cross(g, up)); u = np.cross(s, g); Q = V - p; x, y, z = Q @ s, Q @ u, Q @ g
        if isinstance(fv, str): k = W / float(fv[1:]); X, Y = x * k, y * k
        else: k = W / 2 / np.tan(np.radians(fv) / 2); zz = np.maximum(z, 1e-3); X, Y = x / zz * k, y / zz * k
        P = np.stack([W / 2 + X, H / 2 - Y, z], 1); Z = np.full((H, W), 1e9); Bn = np.zeros((H, W, 3)); K = np.zeros((H, W, 3)); cizgi_tara(P, N, C, F, W, H, Z, Bn, K); var = Z < 1e8
        # dünya konumu
        jy, jx = np.nonzero(var); zv = Z[jy, jx]; xs, ys = (jx + .5 - W / 2) / k, (H / 2 - jy - .5) / k
        if not isinstance(fv, str): xs, ys = xs * zv, ys * zv
        D = p + s * xs[:, None] + u * ys[:, None] + g * zv[:, None]; n = Bn[jy, jx]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        L = bir(u * .75 - s * .62 - g * .45 + np.array([0, .35, 0])); L2 = bir(u * .25 + s * .9 + g * .45)
        # gölge haritası
        ls = bir(np.cross(L, [0, 1, .01])); lu = np.cross(ls, L); m = D.mean(0); q = D[::7] - m; r = max(np.abs(q @ ls).max(), np.abs(q @ lu).max()) * 1.05; S = 2400; QQ = V - m; sp = np.stack([S / 2 + QQ @ ls / r * S / 2, S / 2 + QQ @ lu / r * S / 2, 1000 - QQ @ L], 1); SZ = np.full((S, S), 1e9); cizgi_tara(sp, N, C, F, S, S, SZ, bos, bos)
        q = D - m; sx, sy, sd = S / 2 + q @ ls / r * S / 2, S / 2 + q @ lu / r * S / 2, 1000 - q @ L; gol = 0
        for ox, oy in ((-.8, -.3), (.8, .3), (-.3, .8), (.3, -.8)): ix, iy = np.clip((sx + ox).astype(int), 0, S - 1), np.clip((sy + oy).astype(int), 0, S - 1); gol = gol + (sd < SZ[iy, ix] + 2.2 * r / S * 2 + .004 + .016 * (1 - np.clip(n @ L, 0, 1)))
        gol = gol / 4; ndl = np.clip(n @ L, 0, 1) * gol; dol = .5 + .5 * n[:, 1]; kenar = np.clip(n @ L2, 0, 1); h = bir(L - g); par = np.clip(n @ h, 0, 1) ** 28 * gol * .10
        # oyuk karartması: derinliğin bulanığından farkı, üç ölçek
        ao = np.zeros((H, W)); Zd = np.where(var, Z, 0).astype(np.float32); Mv = var.astype(np.float32); pm = (1 / k) * (1 if isinstance(fv, str) else np.median(zv))
        for rr, gg in ((.02, .8), (.06, .9), (.20, .9)):
            sg = np.clip(rr / pm, 1.2, 60); T = np.full((H, W), 0, np.float32); zl = np.where(var, Z, 0).astype(np.float32); bz = cv2.GaussianBlur(zl, (0, 0), sg); bm = cv2.GaussianBlur(Mv, (0, 0), sg); f_ = (Z - bz / np.maximum(bm, 1e-4)) / rr; ao += gg * np.clip(np.where(var, f_, 0), 0, 1.0) * np.clip(bm * 2 - 1, 0, 1)
        ao = np.exp(-ao[jy, jx] * .95); c = K[jy, jx] * (ndl[:, None] * np.array([2.35, 2.2, 2.0]) + (dol * ao)[:, None] * np.array([.36, .42, .52]) + (kenar * ao)[:, None] * np.array([.42, .50, .62]) * .8) + par[:, None]
        im = np.zeros((H, W, 3)); im[:] = np.array([.105, .125, .155]); im[jy, jx] = c * (.55 + .45 * ao)[:, None]; im = np.clip(im, 0, None); im = im / (1 + im * .28); im = np.clip(im, 0, 1) ** (1 / 2.2); im = cv2.resize(im, (W // ss, H // ss), interpolation=cv2.INTER_AREA); kare.append((im[..., ::-1] * 255).astype(np.uint8))
    su = min(sut, len(kare)); sa = (len(kare) + su - 1) // su; h, w = kare[0].shape[:2]; T = np.zeros((h * sa, w * su, 3), np.uint8)
    for i, r in enumerate(kare): T[i // su * h:(i // su + 1) * h, i % su * w:(i % su + 1) * w] = r; cv2.putText(T, ad[i], (i % su * w + 8, i // su * h + 18), 0, .5, (200, 200, 200), 1, cv2.LINE_AA)
    cv2.imwrite(cikti, T)
if __name__ == '__main__':
    A = sys.argv[1:]; sec = {'--en': 800, '--or': .6, '--sut': 2, '--ss': 2}; ek, dos, renk, zz_ = [], [], False, None; i = 0
    while i < len(A):
        if A[i] == '--aci': ek.append(A[i + 1]); i += 2
        elif A[i] == '--renk': renk = True; i += 1
        elif A[i] == '--z': zz_ = tuple(map(float, A[i + 1].split(','))); i += 2
        elif A[i] in sec: sec[A[i]] = float(A[i + 1]); i += 2
        else: dos.append(A[i]); i += 1
    t = time.time(); ciz(dos[0], dos[1], dos[2:], int(sec['--en']), sec['--or'], int(sec['--sut']), renk, ek, int(sec['--ss']), zz_); print(f'{time.time() - t:.1f} s')
