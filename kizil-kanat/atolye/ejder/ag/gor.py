"""Hızlı bakış (numba tarayıcı): kil, tel kafes, ağırlık rengi, pozlar. İçeriden: ciz(cikti, parcalar, acilar, ...).
Parça: dict(v, f, [n], [renk Nx3], [tel: kenar dizisi (E,2) ya da True], [cift: iki yüz]). Açılar bak.py'deki adlar ya da 'px,py,pz:tx,ty,tz:fov'."""
import sys, os, re, numpy as np, numba as nb, cv2; from ortak import *
_s = open(KOK + '/atolye/ejder/bak.py').read(); _a = _s.index('ACI = dict('); ACI = eval(_s[_a + 6:_s.index('\nfor a in aci_ek')])
ACI.update(omuz=((3.6, 2.6, -4.6), (.7, .4, -1.5), 40), omuzarka=((3.4, 2.8, 2.2), (.7, .5, -1.3), 40), koltuk=((3.4, -1.9, -4.2), (.7, .1, -1.4), 40), kalca=((3.4, .8, 5.2), (.5, -.5, 2.2), 44), kasik=((2.4, -2.6, -.8), (.4, -.7, 2.2), 44), boyunalt=((3.0, -.6, -6.6), (0, .9, -4.0), 46), boyunust=((1.6, 4.2, -1.2), (0, 1.0, -4.0), 46), agiz=((1.9, 1.5, -10.2), (0, 1.55, -7.0), 24), agizon=((.5, 1.55, -11.2), (0, 1.6, -7.2), 20), onayak=((2.7, -1.9, -4.0), (.92, -2.65, -1.7), 26), arkaayak=((2.7, -1.9, .1), (.88, -2.65, 1.95), 26), sirt=((0, 4.6, 3.6), (0, .5, -.8), 46), arka2=((0, 4.4, 15), (0, .8, -2.5), 34), goz=((1.55, 2.35, -7.75), (.2, 2.02, -6.75), 26), diz=((3.6, -1.2, 1.2), (.9, -1.4, 1.9), 30), dirsek=((3.6, -1.2, -1.4), (.9, -1.4, -1.2), 30))
@nb.njit(cache=True, fastmath=True, nogil=True)
def _tara(P, F, W, H, Z, I, B1, B2):
    for f in range(len(F)):
        a, b, c = F[f]; x0 = P[a, 0]; y0 = P[a, 1]; x1 = P[b, 0]; y1 = P[b, 1]; x2 = P[c, 0]; y2 = P[c, 1]
        if P[a, 2] <= .05 or P[b, 2] <= .05 or P[c, 2] <= .05: continue
        al = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if al == 0: continue
        xa = max(0, int(np.ceil(min(x0, x1, x2) - .5))); xb = min(W - 1, int(np.floor(max(x0, x1, x2) - .5))); ya = max(0, int(np.ceil(min(y0, y1, y2) - .5))); yb = min(H - 1, int(np.floor(max(y0, y1, y2) - .5)))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                px = x + .5; py = y + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / al; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / al; w0 = 1 - w1 - w2
                if w0 < -1e-6 or w1 < -1e-6 or w2 < -1e-6: continue
                iz = w0 / P[a, 2] + w1 / P[b, 2] + w2 / P[c, 2]; z = 1 / iz
                if z < Z[y, x]: Z[y, x] = z; I[y, x] = f; B1[y, x] = w1 * z / P[b, 2]; B2[y, x] = w2 * z / P[c, 2]
@nb.njit(cache=True, fastmath=True, nogil=True)
def _golge(P, F, S, Z):
    for f in range(len(F)):
        a, b, c = F[f]; x0 = P[a, 0]; y0 = P[a, 1]; x1 = P[b, 0]; y1 = P[b, 1]; x2 = P[c, 0]; y2 = P[c, 1]; al = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if al == 0: continue
        xa = max(0, int(min(x0, x1, x2))); xb = min(S - 1, int(max(x0, x1, x2))); ya = max(0, int(min(y0, y1, y2))); yb = min(S - 1, int(max(y0, y1, y2)))
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                px = x + .5; py = y + .5; w1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / al; w2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / al; w0 = 1 - w1 - w2
                if w0 < 0 or w1 < 0 or w2 < 0: continue
                z = w0 * P[a, 2] + w1 * P[b, 2] + w2 * P[c, 2]
                if z < Z[y, x]: Z[y, x] = z
def _b(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
RK = dict(kil=(.42, .36, .32), koyu=(.20, .17, .15), zar=(.55, .16, .05))
def ciz(cikti, parcalar, acilar, en=700, oran=.62, sut=2, ss=2, golge=True, ark=True, tel_renk=(.02, .05, .12), tel_kal=.55):
    V, F, N, C, TE, CI, o = [], [], [], [], [], [], 0
    for p in parcalar:
        v = np.asarray(p['v'], float); f = np.asarray(p['f'], np.int64); V.append(v); F.append(f + o); N.append(np.asarray(p['n'], float) if p.get('n') is not None else normal(v, f)); r = p.get('renk'); r = RK[r] if isinstance(r, str) else r; C.append(np.broadcast_to(np.array(RK['kil'] if r is None else r, float), (len(v), 3))); t = p.get('tel')
        TE.append(np.full(len(f), 1. if t is not None and t is not False else 0.)); CI.append(np.full(len(f), 1 if p.get('cift') else 0)); o += len(v)
    V, F, N, C, TE, CI = map(np.concatenate, (V, F, N, C, TE, CI)); W, H = en * ss, int(en * oran) * ss; kare = []
    # tel kafes için: köşegenleri (dörtgenlerin iç kenarı) atlamak istenirse parçada 'kose' (M,3 bool: hangi kenar çizilsin) verilir
    KE = np.concatenate([np.asarray(p['kose'], bool) if p.get('kose') is not None else np.ones((len(p['f']), 3), bool) for p in parcalar])
    for a in acilar:
        if a in ACI: p, b, fv = ACI[a]
        else: q = a.split(':'); p, b, fv = tuple(map(float, q[0].split(','))), tuple(map(float, q[1].split(','))), float(q[2])
        p, b = np.array(p, float), np.array(b, float); g = _b(b - p); up = np.array([0, 1., 0]) if abs(g[1]) < .999 else np.array([0, 0, -1.]); s = _b(np.cross(g, up)); u = np.cross(s, g); Q = V - p; x, y, z = Q @ s, Q @ u, Q @ g; k = W / 2 / np.tan(np.radians(fv) / 2); zz = np.maximum(z, 1e-3); P = np.stack([W / 2 + x / zz * k, H / 2 - y / zz * k, z], 1)
        Z = np.full((H, W), 1e9); I = np.full((H, W), -1, np.int64); B1, B2 = np.zeros((H, W)), np.zeros((H, W)); _tara(P, F, W, H, Z, I, B1, B2); jy, jx = np.nonzero(I >= 0)
        if not len(jy): im = np.zeros((H // ss, W // ss, 3), np.uint8); im[:] = (155, 125, 105); cv2.putText(im, a[:40], (8, 16), 0, .45, (210, 210, 210), 1, cv2.LINE_AA); kare.append(im); continue
        i = I[jy, jx]; w1, w2 = B1[jy, jx], B2[jy, jx]; w0 = 1 - w1 - w2; T = F[i]; mix = lambda A: A[T[:, 0]] * w0[:, None] + A[T[:, 1]] * w1[:, None] + A[T[:, 2]] * w2[:, None]
        n = bir(mix(N)); D = mix(V); K = mix(C); ge = bir(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])); ters = (ge * (D - p)).sum(1) > 0; n[ters] *= -1; gerid = ters & (CI[i] == 0)
        L = _b(u * .75 - s * .62 - g * .45 + np.array([0, .35, 0])); L2 = _b(u * .25 + s * .9 + g * .45); ndl = np.clip(n @ L, 0, 1); gol = 1.
        if golge:
            ls = _b(np.cross(L, [0, 1, .01])); lu = np.cross(ls, L); m = D.mean(0); q = D[::7] - m; r = max(np.abs(q @ ls).max(), np.abs(q @ lu).max()) * 1.05; Sg = 2000; QQ = V - m; sp = np.stack([Sg / 2 + QQ @ ls / r * Sg / 2, Sg / 2 + QQ @ lu / r * Sg / 2, 1000 - QQ @ L], 1); SZ = np.full((Sg, Sg), 1e9); _golge(sp, F, Sg, SZ); q = D - m; sx, sy, sd = Sg / 2 + q @ ls / r * Sg / 2, Sg / 2 + q @ lu / r * Sg / 2, 1000 - q @ L; gol = 0
            for ox, oy in ((-.8, -.3), (.8, .3), (-.3, .8), (.3, -.8)): ix, iy = np.clip((sx + ox).astype(int), 0, Sg - 1), np.clip((sy + oy).astype(int), 0, Sg - 1); gol = gol + (sd < SZ[iy, ix] + 5 * r / Sg + .01 + .03 * (1 - ndl))
            gol = gol / 4
        dol = .5 + .5 * n[:, 1]; ken = np.clip(n @ L2, 0, 1); ao = 1.
        if ark:
            var = I >= 0; Mv = var.astype(np.float32); zl = np.where(var, Z, 0).astype(np.float32); pm = np.median(Z[jy, jx]) / k; A = np.zeros((H, W))
            for rr, gg in ((.03, .7), (.10, .9)): sg = float(np.clip(rr / pm, 1.2, 50)); bz = cv2.GaussianBlur(zl, (0, 0), sg); bm = cv2.GaussianBlur(Mv, (0, 0), sg); A += gg * np.clip(np.where(var, (zl - bz / np.maximum(bm, 1e-4)) / rr, 0), 0, 1) * np.clip(bm * 2 - 1, 0, 1)
            ao = np.exp(-A[jy, jx] * .8)
        c = K * ((ndl * gol)[:, None] * np.array([2.35, 2.2, 2.0]) + (dol * ao)[:, None] * np.array([.36, .42, .52]) + (ken * ao)[:, None] * np.array([.34, .40, .50])); c[gerid] = c[gerid] * .3 + np.array([.35, .0, .35])
        if TE.any():  # tel: kenara ekran uzaklığı
            Px = P[:, :2]; te = np.zeros(len(i))
            for e, (q0, q1) in enumerate(((1, 2), (2, 0), (0, 1))): A_, B_ = Px[T[:, q0]], Px[T[:, q1]]; X = np.stack([jx + .5, jy + .5], 1); d = np.abs((B_[:, 0] - A_[:, 0]) * (X[:, 1] - A_[:, 1]) - (B_[:, 1] - A_[:, 1]) * (X[:, 0] - A_[:, 0])) / (np.linalg.norm(B_ - A_, axis=1) + 1e-9); te = np.maximum(te, np.clip(1.25 * ss * .5 + .5 - d, 0, 1) * KE[i, e])
            te = te * TE[i] * tel_kal; c = c * (1 - te[:, None]) + np.array(tel_renk) * te[:, None]
        im = np.zeros((H, W, 3)); im[:] = (.105, .125, .155); im[jy, jx] = c; im = np.clip(im, 0, None); im = np.clip(im / (1 + im * .28), 0, 1) ** (1 / 2.2); im = cv2.resize(im, (W // ss, H // ss), interpolation=cv2.INTER_AREA); im = (im[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, a[:40], (8, 16), 0, .45, (210, 210, 210), 1, cv2.LINE_AA); kare.append(im)
    su = min(sut, len(kare)); sa = (len(kare) + su - 1) // su; h, w = kare[0].shape[:2]; T = np.zeros((h * sa, w * su, 3), np.uint8)
    for i, r in enumerate(kare): T[i // su * h:(i // su + 1) * h, i % su * w:(i % su + 1) * w] = r
    cv2.imwrite(cikti, T)
if __name__ == '__main__':  # python gor.py cikti.png acilar dosya.npz [f|f1|f2|f3] [--tel] [--en 700]
    q = sys.argv[1:]; en = int(q[q.index('--en') + 1]) if '--en' in q else 700; A = [a for j, a in enumerate(q) if a[:2] != '--' and (j == 0 or q[j - 1] != '--en')]; d = np.load(A[2], allow_pickle=True); al = A[3] if len(A) > 3 else 'f'; ciz(A[0], [dict(v=d['v'], f=d[al], n=d['n'] if 'n' in d and '--n' in sys.argv else None, tel='--tel' in sys.argv)], A[1].split(','), en=en)
