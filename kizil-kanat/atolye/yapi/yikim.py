"""Yıkılma benzetimi: her parça katı gövde (değme yüzeyi kürelerden), birbirine yapışık öbekler çarpınca dağılır. Kendi çözücümüz: küçük adımlı yay-sönüm teması, Coulomb sürtünmesi.
benzet(Yapi, senaryo) -> dict(iz: (kare, parça, 7) yer değiştirme + dördey, olay: [...], yigin: ...)"""
import math, numpy as np, numba as nb
from scipy.spatial import cKDTree
HZ = 20  # saklanan kare hızı
@nb.njit(cache=True, fastmath=True)
def _don(q, v):  # q (x,y,z,w) ile döndür
    x, y, z, w = q; tx = 2 * (y * v[2] - z * v[1]); ty = 2 * (z * v[0] - x * v[2]); tz = 2 * (x * v[1] - y * v[0]); return v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx
@nb.njit(cache=True, fastmath=True)
def _ters(I, rx, ry, rz, nx, ny, nz):  # (r x n) . I^-1 (r x n): dönmenin değme yerindeki ters kütlesi
    a, b, c = ry * nz - rz * ny, rz * nx - rx * nz, rx * ny - ry * nx; return a * (I[0, 0] * a + I[0, 1] * b + I[0, 2] * c) + b * (I[1, 0] * a + I[1, 1] * b + I[1, 2] * c) + c * (I[2, 0] * a + I[2, 1] * b + I[2, 2] * c)
@nb.njit(cache=True, fastmath=True)
def _adim(P, Q, V, W, M, II, sab, SO, SR, SG, CI, CJ, CR, yer, n, dt, g, mu, sok, sokp, sar, SAR, HY):
    """n küçük adım. SO: kürenin öbek çatısındaki yeri, SG: öbeği; CI, CJ: aday küre çiftleri; yer: zemin kotu (küre başına); sok: küre başına en sert çarpma hızı"""
    ng, ns = len(P), len(SO); w0 = 2 * math.pi * 15.; X = np.empty((ns, 3)); F = np.zeros((ng, 3)); TT = np.zeros((ng, 3)); nk = np.zeros(ng); nc = len(CI); ac = np.empty(nc, np.int64); an = np.empty((nc, 4)); zg = np.empty(ns, np.int64); IW = np.zeros((ng, 3, 3)); RM = np.empty((3, 3))
    for a in range(n):
        for k in range(ng):  # dünya uzayında ters eylemsizlik
            if sab[k]: continue
            for e in range(3): r = _don(Q[k], (1. if e == 0 else 0., 1. if e == 1 else 0., 1. if e == 2 else 0.)); RM[0, e] = r[0]; RM[1, e] = r[1]; RM[2, e] = r[2]
            for e in range(3):
                for f in range(3):
                    t_ = 0.
                    for g_ in range(3):
                        for h_ in range(3): t_ += RM[e, g_] * II[k, g_, h_] * RM[f, h_]
                    IW[k, e, f] = t_
        F[:] = 0; TT[:] = 0; nk[:] = 0; na = 0; nz_ = 0
        for i in range(ns):
            k = SG[i]; r = _don(Q[k], SO[i]); X[i, 0] = r[0]; X[i, 1] = r[1]; X[i, 2] = r[2]
            if not sab[k] and P[k, 1] + r[1] - SR[i] < yer[i]: nk[k] += 1; zg[nz_] = i; nz_ += 1
        for c in range(nc):  # önce değenleri say: kuvvet değme sayısına bölünür, yığılma patlamaz
            i, j = CI[c], CJ[c]; k, l = SG[i], SG[j]
            if (sab[k] and sab[l]) or HY[k] > 0 or HY[l] > 0: continue
            dx = P[l, 0] + X[j, 0] - P[k, 0] - X[i, 0]; dy = P[l, 1] + X[j, 1] - P[k, 1] - X[i, 1]; dz = P[l, 2] + X[j, 2] - P[k, 2] - X[i, 2]; R = CR[c]; d2 = dx * dx + dy * dy + dz * dz
            if d2 >= R * R or d2 < 1e-10: continue
            d = math.sqrt(d2); ac[na] = c; an[na, 0] = dx / d; an[na, 1] = dy / d; an[na, 2] = dz / d; an[na, 3] = R - d; na += 1; nk[k] += 1; nk[l] += 1
        for q_ in range(nz_):  # zemin
            i = zg[q_]; k = SG[i]; y = P[k, 1] + X[i, 1] - SR[i] - yer[i]; vx = V[k, 0] + W[k, 1] * X[i, 2] - W[k, 2] * X[i, 1]; vy = V[k, 1] + W[k, 2] * X[i, 0] - W[k, 0] * X[i, 2]; vz = V[k, 2] + W[k, 0] * X[i, 1] - W[k, 1] * X[i, 0]; ry = X[i, 1] - SR[i]; m = 1.6 / (nk[k] * (1. / M[k] + _ters(IW[k], X[i, 0], ry, X[i, 2], 0., 1., 0.))); fn = max(m * (min(-y, .15) * w0 * w0 * (1. if vy < 1. else 0.) - 1.7 * w0 * vy), 0.)
            if -vy > sok[i]: sok[i] = -vy; sokp[i, 0] = P[k, 0] + X[i, 0]; sokp[i, 1] = P[k, 1] + X[i, 1]; sokp[i, 2] = P[k, 2] + X[i, 2]
            vt = math.sqrt(vx * vx + vz * vz) + 1e-9; mt = 1.2 / (nk[k] * (1. / M[k] + _ters(IW[k], X[i, 0], ry, X[i, 2], vx / vt, 0., vz / vt))); ft = min(mu * 1.25 * fn, mt * 110. * vt); fx = -vx / vt * ft; fz = -vz / vt * ft; F[k, 0] += fx; F[k, 1] += fn; F[k, 2] += fz; TT[k, 0] += ry * fz - X[i, 2] * fn; TT[k, 1] += X[i, 2] * fx - X[i, 0] * fz; TT[k, 2] += X[i, 0] * fn - ry * fx
        for q_ in range(na):  # parça parçaya
            c = ac[q_]; i, j = CI[c], CJ[c]; k, l = SG[i], SG[j]; nx, ny, nz, pen = an[q_, 0], an[q_, 1], an[q_, 2], an[q_, 3]; ax, ay, az = X[i, 0] + nx * SR[i], X[i, 1] + ny * SR[i], X[i, 2] + nz * SR[i]; bx, by, bz = X[j, 0] - nx * SR[j], X[j, 1] - ny * SR[j], X[j, 2] - nz * SR[j]
            ux = (V[l, 0] + W[l, 1] * bz - W[l, 2] * by) - (V[k, 0] + W[k, 1] * az - W[k, 2] * ay); uy = (V[l, 1] + W[l, 2] * bx - W[l, 0] * bz) - (V[k, 1] + W[k, 2] * ax - W[k, 0] * az); uz = (V[l, 2] + W[l, 0] * by - W[l, 1] * bx) - (V[k, 2] + W[k, 0] * ay - W[k, 1] * ax); un = ux * nx + uy * ny + uz * nz
            mk = 0. if sab[k] else nk[k] * (1. / M[k] + _ters(IW[k], ax, ay, az, nx, ny, nz)); ml = 0. if sab[l] else nk[l] * (1. / M[l] + _ters(IW[l], bx, by, bz, nx, ny, nz)); m = 1.6 / max(mk + ml, 1e-9); fn = max(m * (min(pen, .10) * w0 * w0 * (1. if un < 1. else 0.) - 1.6 * w0 * un), 0.)
            if -un > sok[i]: sok[i] = -un; sokp[i, 0] = P[k, 0] + ax; sokp[i, 1] = P[k, 1] + ay; sokp[i, 2] = P[k, 2] + az
            if -un > sok[j]: sok[j] = -un; sokp[j, 0] = P[k, 0] + ax; sokp[j, 1] = P[k, 1] + ay; sokp[j, 2] = P[k, 2] + az
            tx, ty, tz = ux - un * nx, uy - un * ny, uz - un * nz; vt = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9; mk = 0. if sab[k] else nk[k] * (1. / M[k] + _ters(IW[k], ax, ay, az, tx / vt, ty / vt, tz / vt)); ml = 0. if sab[l] else nk[l] * (1. / M[l] + _ters(IW[l], bx, by, bz, tx / vt, ty / vt, tz / vt)); ft = min(mu * fn, 1.2 / max(mk + ml, 1e-9) * 90. * vt) / vt; fx, fy, fz = nx * fn + tx * -ft, ny * fn + ty * -ft, nz * fn + tz * -ft
            if not sab[l]: F[l, 0] += fx; F[l, 1] += fy; F[l, 2] += fz; TT[l, 0] += by * fz - bz * fy; TT[l, 1] += bz * fx - bx * fz; TT[l, 2] += bx * fy - by * fx
            if not sab[k]: F[k, 0] -= fx; F[k, 1] -= fy; F[k, 2] -= fz; TT[k, 0] -= ay * fz - az * fy; TT[k, 1] -= az * fx - ax * fz; TT[k, 2] -= ax * fy - ay * fx
        for k in range(ng):
            if sab[k]: continue
            for e in range(3): V[k, e] += F[k, e] / M[k] * dt
            V[k, 1] -= g * dt * (1 - HY[k]); h = 1 - (.03 if nk[k] < 1 else .8 + sar) * dt; V[k, 0] *= h; V[k, 2] *= h
            q = Q[k]; qi = (-q[0], -q[1], -q[2], q[3]); t = _don(qi, TT[k]); b = II[k]; w = (b[0, 0] * t[0] + b[0, 1] * t[1] + b[0, 2] * t[2], b[1, 0] * t[0] + b[1, 1] * t[1] + b[1, 2] * t[2], b[2, 0] * t[0] + b[2, 1] * t[1] + b[2, 2] * t[2]); w = _don(q, w)
            if SAR[k] > 0:  # dik tut: yukarı ekseni düşeye çeken yay
                a0, a1, a2 = _don(q, (0., 1., 0.)); W[k, 0] += (-a2 * SAR[k] * SAR[k] - 2 * SAR[k] * W[k, 0]) * dt; W[k, 2] += (a0 * SAR[k] * SAR[k] - 2 * SAR[k] * W[k, 2]) * dt
            for e in range(3): W[k, e] += w[e] * dt; W[k, e] *= 1 - (.25 if nk[k] < 1 else sar + 2.4) * dt
            wm = math.sqrt(W[k, 0] ** 2 + W[k, 1] ** 2 + W[k, 2] ** 2)
            if wm > 8.: W[k] *= 8. / wm
            vm = math.sqrt(V[k, 0] ** 2 + V[k, 1] ** 2 + V[k, 2] ** 2)
            if vm > 30.: V[k] *= 30. / vm
            for e in range(3): P[k, e] += V[k, e] * dt
            wx, wy, wz = W[k]; x, y, z, s = q; hd = .5 * dt; q0 = x + hd * (wx * s + wy * z - wz * y); q1 = y + hd * (wy * s + wz * x - wx * z); q2 = z + hd * (wz * s + wx * y - wy * x); q3 = s - hd * (wx * x + wy * y + wz * z); l = 1 / math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3); Q[k, 0] = q0 * l; Q[k, 1] = q1 * l; Q[k, 2] = q2 * l; Q[k, 3] = q3 * l
def qcarp(a, b): ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0); bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def qdon(q, v): q, v = np.asarray(q, float), np.asarray(v, float); t = 2 * np.cross(q[..., :3], v); return v + q[..., 3:4] * t + np.cross(q[..., :3], t)
def qters(q): return np.asarray(q) * np.array([-1, -1, -1, 1.])
def ornekle(y, en_cok=34, adim=1.05):  # parça başına küreler
    n = len(y.pk); K = [[] for _ in range(n)]
    for b, p in zip(y.birim, y.P):
        k, q = b['k'], b['kutu']
        if b.get('kati'): continue
        if q is None: K[p].append((*b['c'], .28, b['m'])); continue
        u0, u1, v0, v1, w0, w1 = q; nn = [max(1, int(round((b_ - a) / adim))) for a, b_ in ((u0, u1), (v0, v1), (w0, w1))]; r = min((u1 - u0) / nn[0], (v1 - v0) / nn[1], max((w1 - w0) / nn[2], .55)) * .5; r = min(max(r, .20), .62); m = b['m'] / np.prod(nn)
        for a in range(nn[0]):
            for c in range(nn[1]):
                for d in range(nn[2]): K[p].append((*k.yer(u0 + (a + .5) * (u1 - u0) / nn[0], v0 + (c + .5) * (v1 - v0) / nn[1], w0 + (d + .5) * (w1 - w0) / nn[2]), r, m))
    for k, p in zip(y.kat, y.kp):
        h = (k['hi'] - k['lo']) / 2; e = int(np.argmax(h)); r = float(np.clip(np.sort(h)[1], .10, .5)); nn = max(1, min(6, int(round(h[e] / max(r, .35)))))
        if k['m'] < .02 and K[p]: continue
        for a in range(nn): c = k['c'].copy(); c[e] += (a + .5) / nn * 2 * h[e] - h[e]; K[p].append((*c, r, max(k['m'], .02) / nn))
    out = []
    for q in K:
        a = np.array(q, float).reshape(-1, 5); mt = a[:, 4].sum() if len(a) else 0
        if len(a) > en_cok:
            c = a[:, :3]; s = [int(((c - c.mean(0)) ** 2).sum(1).argmax())]; d = ((c - c[s[0]]) ** 2).sum(1)
            while len(s) < en_cok: s.append(int(d.argmax())); d = np.minimum(d, ((c - c[s[-1]]) ** 2).sum(1))
            f = (len(a) / en_cok) ** .33; a = a[s]; a[:, 3] = np.minimum(a[:, 3] * min(f, 1.25), .7); a[:, 4] = mt / en_cok
        out.append(a)
    return out
def komsuluk(K, pay=.45):  # parçalar arası bitişiklik
    C = np.concatenate([a[:, :3] for a in K if len(a)]); R = np.concatenate([a[:, 3] for a in K if len(a)]); no = np.concatenate([np.full(len(a), i) for i, a in enumerate(K)]); n = len(K); A = np.zeros((n, n), bool)
    for i, j in cKDTree(C).query_pairs(R.max() * 2 + pay, output_type='ndarray'):
        if no[i] != no[j] and np.linalg.norm(C[i] - C[j]) < R[i] + R[j] + pay: A[no[i], no[j]] = A[no[j], no[i]] = True
    return A
class Sen(dict): __getattr__ = dict.get
def benzet(y, sn, sure=6.5, tohum=1, zemin=0., yaz=None):
    """sn(senaryo): sabit(c, ad) -> bool | küme; obek(c, ad) -> öbek adı; hiz: {öbek|parça: (v, w)} ya da f(c, ad); bekle: f(c, ad) -> sn (o ana dek sabit); kir: kırılma hızı; ayir: [(koşul(öbek durumu, t), f(c) -> bool)] havada bölünme"""
    r = np.random.default_rng(tohum); K = ornekle(y); n = len(K); ad = y.pk; C = np.array([np.average(a[:, :3], axis=0, weights=a[:, 4]) if len(a) else np.zeros(3) for a in K]); m = np.array([a[:, 4].sum() if len(a) else .01 for a in K]); A = komsuluk(K); SG0 = np.concatenate([np.full(len(a), i) for i, a in enumerate(K)]); SC = np.concatenate([a[:, :3] for a in K]); SR = np.concatenate([a[:, 3] for a in K]) * .94; SM = np.concatenate([a[:, 4] for a in K])
    p0 = cKDTree(SC).query_pairs(SR.max() * 2, output_type='ndarray'); d0 = np.linalg.norm(SC[p0[:, 0]] - SC[p0[:, 1]], axis=1); q0 = (d0 < SR[p0[:, 0]] + SR[p0[:, 1]]) & (SG0[p0[:, 0]] != SG0[p0[:, 1]]); p0, d0 = p0[q0], d0[q0]; ak = p0[:, 0].astype(np.int64) * len(SC) + p0[:, 1]; sr_ = np.argsort(ak); ak, d0 = ak[sr_], d0[sr_] * .97  # başta iç içe olan küreler birbirini itmesin
    yer = np.full(len(SC), 0.) if not callable(zemin) else np.array([zemin(*c) for c in SC]); kir = sn.get('kir', 4.2); bek = np.array([sn['bekle'](C[i], ad[i]) if sn.get('bekle') else 0. for i in range(n)]); sabit = np.array([i == 0 or bool(sn['sabit'](C[i], ad[i])) for i in range(n)]); obek = [sn['obek'](C[i], ad[i]) if sn.get('obek') else i for i in range(n)]
    G = []  # öbekler: dict(p: parça listesi, P, Q, V, W)
    def kur(pl, V, W, Q=None, P0=None):  # P0,Q: parçaların şimdiki dünya yeri
        I = np.where(np.isin(SG0, pl))[0]; w = SM[I]
        if not len(I): return dict(p=list(pl), P=np.zeros(3), Q=np.array([0, 0, 0, 1.]), V=np.zeros(3), W=np.zeros(3), M=1e9, J=np.eye(3), I=I, so=np.zeros((0, 3)), kd={p: (pd[p], pq[p].copy()) for p in pl})
        x = np.array([S_yer(i) for i in I]); c = np.average(x, axis=0, weights=w); d = x - c; J = np.einsum('i,ijk->jk', w, np.eye(3)[None] * (d ** 2).sum(1)[:, None, None] - d[:, :, None] * d[:, None]) + np.eye(3) * (w * SR[I] ** 2 * .6).sum(); return dict(p=list(pl), P=c, Q=np.array([0, 0, 0, 1.]), V=np.array(V, float), W=np.array(W, float), M=w.sum(), J=np.linalg.inv(J), I=I, so=d, kd={p: (pd[p] - c, pq[p].copy()) for p in pl})
    pd = C.copy(); pq = np.tile([0, 0, 0, 1.], (n, 1))
    yer = np.minimum(yer, SC[:, 1] - SR - .02)
    def S_yer(i): p = SG0[i]; return pd[p] + qdon(pq[p], SC[i] - C[p])
    alt_ = np.array([(C[i][1] - a[:, 1].min()) if len(a) else 0 for i, a in enumerate(K)]); ey = r.uniform(-1., 1.2, n)
    hz = sn.get('hiz') or {}
    for o in dict.fromkeys(obek[i] for i in range(n) if not sabit[i]):
        pl = [i for i in range(n) if obek[i] == o and not sabit[i]]; g = kur(pl, (0, 0, 0), (0, 0, 0)); v, w = hz(g['P'], o) if callable(hz) else hz.get(o, ((0, 0, 0), (0, 0, 0))); g['V'] += v; g['W'] += w; g['bek'] = max(bek[p] for p in pl); g['ad'] = o; g['uyku'] = 0; g['hay'] = bool(sn.get('ez')) and o in sn['ez']['grup']; G.append(g)
    Gs = kur([i for i in range(n) if sabit[i]], (0, 0, 0), (0, 0, 0)); kare = [np.concatenate([np.zeros((n, 3)), np.tile([0, 0, 0, 1.], (n, 1))], 1)]; olay = []; ALT = 13; dt = 1 / 60 / ALT; ilk = np.zeros(n, bool); ayir = list(sn.get('ayir') or []); ez = sn.get('ez'); T = int(sure * 60); son_kare = 0; mu = sn.get('mu', .62)
    for t in range(1, T + 1):
        zt = t / 60; L = [Gs] + G; ng = len(L); P = np.array([g['P'] for g in L]); Q = np.array([g['Q'] for g in L]); V = np.array([g['V'] for g in L]); W = np.array([g['W'] for g in L]); MM = np.array([g['M'] for g in L]); II = np.array([g['J'] for g in L]); sab = np.array([i == 0 or g['bek'] > zt or g['uyku'] > 24 for i, g in enumerate(L)]); SO = np.empty((len(SC), 3)); SG = np.zeros(len(SC), np.int64)
        for i, g in enumerate(L): SO[g['I']] = g['so']; SG[g['I']] = i
        X = P[SG] + qdon(Q[SG], SO); pr = cKDTree(X).query_pairs(SR.max() * 2 + .5, output_type='ndarray'); ok = (SG[pr[:, 0]] != SG[pr[:, 1]]) & ~(sab[SG[pr[:, 0]]] & sab[SG[pr[:, 1]]]) & (np.linalg.norm(X[pr[:, 0]] - X[pr[:, 1]], axis=1) < SR[pr[:, 0]] + SR[pr[:, 1]] + .5) if len(pr) else np.zeros(0, bool); pr = pr[ok] if len(pr) else np.zeros((0, 2), int); sok = np.zeros(len(SC)); sokp = np.zeros((len(SC), 3)); CR = SR[pr[:, 0]] + SR[pr[:, 1]]; ky = pr[:, 0].astype(np.int64) * len(SC) + pr[:, 1]; ii = np.searchsorted(ak, ky).clip(0, max(len(ak) - 1, 0)); es = ak[ii] == ky if len(ak) else np.zeros(len(ky), bool); CR = np.where(es, np.minimum(CR, d0[ii] if len(ak) else 0), CR)
        _adim(P, Q, V, W, MM, II, sab, SO, SR, SG, pr[:, 0].astype(np.int64), pr[:, 1].astype(np.int64), CR, yer, ALT, dt, 9.81, mu, sok, sokp, sn.get('sar', .25) + max(0., zt - 3.2) * 1.8, np.array([0.] + [(sn.get('dik') or {}).get(g['ad'], 0.) if g.get('hay') else 0. for g in G]), np.array([0.] + [(1.001 - ez['g']) if g.get('hay') else 0. for g in G]))
        for i, g in enumerate(L):
            if i and not sab[i]: g['P'], g['Q'], g['V'], g['W'] = P[i], Q[i], V[i], W[i]; hizli = np.linalg.norm(V[i]) + np.linalg.norm(W[i]) * .8; g['uyku'] = g['uyku'] + 1 if hizli < .25 + max(0, zt - 3.6) * .45 else 0
            for p, (c, q0) in g['kd'].items(): pd[p] = g['P'] + qdon(g['Q'], c); pq[p] = qcarp(g['Q'], q0)
        # uyuyana sert çarpan olursa uyanır
        psok = np.zeros(n); np.maximum.at(psok, SG0, sok)
        for g in G:
            if g['uyku'] > 24 and max(psok[p] for p in g['p']) > 1.6: g['uyku'] = 0
        for p in np.where(psok > 2.2)[0]:
            if sabit[p]: continue
            i = np.where(SG0 == p)[0]; i = i[sok[i].argmax()]; olay.append((zt, int(p), *sokp[i], float(psok[p]), float(m[p])))
        # kırılma: sert çarpan parça ve komşuları öbekten kopar
        yeni = []
        if ez:  # ezilme cephesi: çöken gövdenin bu kotun altına inen parçaları kopup dışa saçılır
            for g in list(G):
                if not g.get('hay') or g['bek'] > zt: continue
                q = [p for p in g['p'] if pd[p][1] - alt_[p] < ez['y'] + ey[p]]
                if not q: continue
                G.remove(g); kal = [p for p in g['p'] if p not in q]
                if kal: h = kur(kal, g['V'], g['W']); h.update(bek=0, uyku=0, ad=g['ad'], hay=True); G.append(h)
                for p in q:
                    n_ = np.array([pd[p][0], 0, pd[p][2]]) - ez.get('orta', np.zeros(3)); u_ = np.linalg.norm(n_) + 1e-6; ic = r.random() < ez.get('ic', .25); hz_ = r.uniform(*ez['hiz']) * (-.4 if ic else 1.); h = kur([p], g['V'] * .35 + n_ / u_ * hz_ + [0, r.uniform(0, 2.), 0] + r.normal(0, .6, 3) * [1, 0, 1], np.cross([0, 1, 0], n_ / u_) * hz_ * .28 + r.normal(0, .5, 3)); h.update(bek=0, uyku=0, ad='t'); G.append(h)
        for g in G:
            kop = [p for p in g['p'] if psok[p] > kir] if len(g['p']) > 1 and g['bek'] <= zt and not g.get('hay') else []
            if kop:
                q = set(kop)
                for p in kop:
                    for k in np.where(A[p])[0]:
                        if k in g['p'] and r.random() < min(.75, (psok[p] - kir) * .10 + .12): q.add(int(k))
                kal = [p for p in g['p'] if p not in q]; grp = [[p] for p in q]
            else: kal = g['p']; grp = []
            for a in list(ayir):
                if len(kal) > 1 and a[0](g, zt):
                    u = [p for p in kal if a[1](C[p])];
                    if u and len(u) < len(kal): grp.append(u); kal = [p for p in kal if p not in u]; ayir.remove(a) if len(a) < 3 else None
            if not grp: yeni.append(g); continue
            while kal:  # kalanlar bitişik mi
                b = {kal[0]}; ac = [kal[0]]
                while ac:
                    x = ac.pop()
                    for k in kal:
                        if k not in b and A[x, k]: b.add(k); ac.append(k)
                grp.append(sorted(b)); kal = [p for p in kal if p not in b]
            for pl in grp:
                h = kur(pl, (0, 0, 0), (0, 0, 0)); h['V'] = g['V'] + np.cross(g['W'], h['P'] - g['P']) + (r.normal(0, .35, 3) if len(pl) < 4 else 0); h['W'] = g['W'] + (r.normal(0, .5, 3) if len(pl) < 4 else 0); h['bek'] = 0; h['uyku'] = 0; h['ad'] = g['ad']; yeni.append(h)
        G = yeni
        if t % (60 // HZ) == 0:
            kare.append(np.concatenate([pd - C, pq], 1))
            if all(g['uyku'] > 24 for g in G) and zt > 1.5: break
    F = np.array(kare); F[:, 0] = [0, 0, 0, 0, 0, 0, 1]
    if sn.get('dur', True):  # sonda titremesin: son yarım saniyede son yere yumuşak otur
        k = min(8, len(F) - 2); a = np.linspace(0, 1, k + 1)[1:, None, None]; a = a * a * (3 - 2 * a); F[-k:, :, :3] = F[-k:, :, :3] * (1 - a) + F[-1:, :, :3] * a; q = F[-k:, :, 3:]; e = F[-1:, :, 3:]; s_ = np.sign((q * e).sum(-1, keepdims=True)); q = q * s_ * (1 - a) + e * a; F[-k:, :, 3:] = q / np.linalg.norm(q, axis=-1, keepdims=True)
    for f in range(1, len(F)): s_ = np.sign((F[f, :, 3:] * F[f - 1, :, 3:]).sum(-1, keepdims=True)); F[f, :, 3:] *= np.where(s_ == 0, 1, s_)
    return dict(iz=F, C=C, m=m, sabit=sabit, olay=olayla(olay, len(F) / HZ), SC=SC, SR=SR, SG=SG0)
def olayla(O, son, en=18):  # yakın çarpmaları birleştir -> (t, x, y, z, güç)
    if not O: return []
    O = np.array(O); e = O[:, 6] ** .5 * O[:, 5]; s = np.argsort(-e); al = np.zeros(len(O), bool); L = []
    for i in s:
        if al[i]: continue
        y = (abs(O[:, 0] - O[i, 0]) < .30) & (np.linalg.norm(O[:, 2:5] - O[i, 2:5], axis=1) < 5.); al |= y; L.append((round(float(O[i, 0]), 2), *[round(float(q), 1) for q in O[i, 2:5]], round(float(min(np.sqrt((e[y] ** 2).sum()) / 60, 2.)), 2)))
        if len(L) >= en: break
    return sorted(L)

# ==================================================================== moloz yığını: dökülenlerin altını dolduran tepe
def yigin_ekle(y, RL, kat='ic', pay=.62, enb=None, hucre=1.5, tas=22):
    """her değişkenin son halinden bir yığın ağı çıkarır (iç yüz akışına, ayrı parça olarak). Yığın önce yerin altındadır, yıkılırken yükselir"""
    from kit import KNO, bir; r = np.random.default_rng(5); n0 = len(y.pk); DER = 14.
    for v, R in enumerate(RL):
        F = R['iz'][-1]; C = R['C']; SC, SR, SG = R['SC'], R['SR'], R['SG']; oy = ~R['sabit'][SG] | (SC[:, 1] < 3); X = C[SG] + F[SG, :3] + qdon(F[SG, 3:], SC - C[SG]); V = 4.2 * SR ** 3; m = (X[:, 1] < 7) & oy; X, V = X[m], V[m]
        if len(X) < 4 or not np.isfinite(X).all(): R['yg'] = None; continue
        lo, hi = X.min(0) - 3, X.max(0) + 3; lo, hi = np.maximum(lo, np.percentile(X, 4, axis=0) - 4), np.minimum(hi, np.percentile(X, 96, axis=0) + 4); nx, nz = [int(np.clip(math.ceil((hi[a] - lo[a]) / hucre), 4, 22)) for a in (0, 2)]; gx, gz = np.linspace(lo[0], hi[0], nx + 1), np.linspace(lo[2], hi[2], nz + 1); G = np.zeros((nx + 1, nz + 1)); s2 = 2 * 1.7 ** 2
        for p, vo in zip(X, V): w = np.exp(-((gx[:, None] - p[0]) ** 2 + (gz[None] - p[2]) ** 2) / s2); G += vo * w / (math.pi * s2)
        G = G * pay; G = np.minimum(G, enb) if enb else G; G = np.where(G < .10, -.5, G); G += (r.random(G.shape) - .5) * np.clip(G, 0, .5) * .9; G[[0, -1]] = -.5; G[:, [0, -1]] = -.5; jx, jz = (r.random(G.shape) - .5) * hucre * .5, (r.random(G.shape) - .5) * hucre * .5; P = np.stack([gx[:, None] + jx, G - DER, gz[None] + jz], -1); pc = n0 + v; k = KNO[kat]; uv0 = np.zeros((4, 2)); N0 = np.zeros((4, 3))
        yuz = lambda q, kk=None: y.F.append((np.asarray(q, float), N0, uv0, kk if kk is not None else k, 1., 0., 0, 0, 2, pc))
        for i in range(nx):
            for j in range(nz):
                if max(G[i, j], G[i + 1, j], G[i, j + 1], G[i + 1, j + 1]) > .02: yuz([P[i, j], P[i, j + 1], P[i + 1, j + 1], P[i + 1, j]] if (i + j) % 2 else [P[i + 1, j], P[i, j], P[i, j + 1], P[i + 1, j + 1]])
        wg = np.clip(G[:-1, :-1], 0, None).ravel() + 1e-9; wg = wg / wg.sum(); kb = KNO[y.kab[0].dis['kat']] if y.kab else k
        for t in range(tas):  # üstüne saçılmış kesme taşlar
            c = int(r.choice(len(wg), p=wg)); i, j = divmod(c, nz); a, b = r.random(2); o = P[i, j] * (1 - a) * (1 - b) + P[i + 1, j] * a * (1 - b) + P[i, j + 1] * (1 - a) * b + P[i + 1, j + 1] * a * b; h = np.array([r.uniform(.28, .62), r.uniform(.2, .34), r.uniform(.25, .45)]); q = r.normal(size=4); q = q * [.5, 1, .5, 1]; q /= np.linalg.norm(q); K = np.array([[sx, sy, sz] for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]) * h; K = o + qdon(q, K) + [0, h[1] * .4, 0]; [yuz(K[list(f)], kb if t % 3 else k) for f in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
        R['yg'] = np.array([(lo[0] + hi[0]) / 2, -DER + .5, (lo[2] + hi[2]) / 2]); vt = np.array([np.percentile(X[:, 1], 80)])
    for v, R in enumerate(RL):
        T = len(R['iz']); ek = np.zeros((T, len(RL), 7)); ek[..., 6] = 1
        if R.get('yg') is not None:
            # yükseliş: yere inen kütlenin zaman içindeki payı
            F = R['iz']; y0 = R['C'][:, 1]; m = R['m'] * ~R['sabit']; dus = (F[:, :, 1] / np.minimum(F[-1:, :, 1], -.3)).clip(0, 1); a = (dus * m).sum(1) / max(m.sum(), 1e-9); a = np.maximum.accumulate(np.clip((a - .45) / .5, 0, 1)); a = a * a * (3 - 2 * a); a[-1] = 1; ek[:, v, 1] = DER * a
        R['iz'] = np.concatenate([R['iz'], ek], 1); R['C'] = np.concatenate([R['C'], np.array([Q['yg'] if Q.get('yg') is not None else [0, -DER, 0] for Q in RL])]); R['sabit'] = np.concatenate([R['sabit'], np.ones(len(RL), bool)])
    for v in range(len(RL)): y.pk.append(('yigin', v))
