"""Yıkılma benzetimi: her parça katı gövde (değme yüzeyi kürelerden), birbirine yapışık öbekler çarpınca dağılır. Kendi çözücümüz: küçük adımlı yay-sönüm teması, Coulomb sürtünmesi.
benzet(Yapi, senaryo) -> dict(iz: (kare, parça, 7) yer değiştirme + dördey, olay: [...], yigin: ...)"""
import math, numpy as np, numba as nb
from scipy.spatial import cKDTree
HZ = 20  # saklanan kare hızı
@nb.njit(cache=True, fastmath=True)
def _don(q, v):  # q (x,y,z,w) ile döndür
    x, y, z, w = q; tx = 2 * (y * v[2] - z * v[1]); ty = 2 * (z * v[0] - x * v[2]); tz = 2 * (x * v[1] - y * v[0]); return v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx
@nb.njit(cache=True, fastmath=True)
def _adim(P, Q, V, W, M, II, sab, SO, SR, SG, CI, CJ, CR, yer, n, dt, g, mu, sok, sokp, sar, SAR):
    """n küçük adım. SO: kürenin öbek çatısındaki yeri, SG: öbeği; CI, CJ: aday küre çiftleri; yer: zemin kotu (küre başına); sok: küre başına en sert çarpma hızı"""
    ng, ns = len(P), len(SO); w0 = 2 * math.pi * 17.; X = np.empty((ns, 3)); F = np.zeros((ng, 3)); TT = np.zeros((ng, 3)); nk = np.ones(ng)
    for a in range(n):
        F[:] = 0; TT[:] = 0
        for i in range(ns): k = SG[i]; r = _don(Q[k], SO[i]); X[i, 0] = r[0]; X[i, 1] = r[1]; X[i, 2] = r[2]
        ky = nk.copy(); nk[:] = 1
        for i in range(ns):  # zemin
            k = SG[i]
            if sab[k]: continue
            y = P[k, 1] + X[i, 1] - SR[i] - yer[i]
            if y >= 0: continue
            nk[k] += 1; vx = V[k, 0] + W[k, 1] * X[i, 2] - W[k, 2] * X[i, 1]; vy = V[k, 1] + W[k, 2] * X[i, 0] - W[k, 0] * X[i, 2]; vz = V[k, 2] + W[k, 0] * X[i, 1] - W[k, 1] * X[i, 0]; m = M[k] / max(ky[k], 1.) * 2.2; fn = m * (-y * w0 * w0 - 2 * .85 * w0 * vy); fn = max(fn, 0.)
            if -vy > sok[i]: sok[i] = -vy; sokp[i, 0] = P[k, 0] + X[i, 0]; sokp[i, 1] = P[k, 1] + X[i, 1]; sokp[i, 2] = P[k, 2] + X[i, 2]
            vt = math.sqrt(vx * vx + vz * vz) + 1e-9; ft = min(mu * 1.25 * fn, m * 160. * vt); fx = -vx / vt * ft; fz = -vz / vt * ft; F[k, 0] += fx; F[k, 1] += fn; F[k, 2] += fz; ry = X[i, 1] - SR[i]; TT[k, 0] += ry * fz - X[i, 2] * fn; TT[k, 1] += X[i, 2] * fx - X[i, 0] * fz; TT[k, 2] += X[i, 0] * fn - ry * fx
        for c in range(len(CI)):  # parça parçaya
            i, j = CI[c], CJ[c]; k, l = SG[i], SG[j]
            if sab[k] and sab[l]: continue
            dx = P[l, 0] + X[j, 0] - P[k, 0] - X[i, 0]; dy = P[l, 1] + X[j, 1] - P[k, 1] - X[i, 1]; dz = P[l, 2] + X[j, 2] - P[k, 2] - X[i, 2]; R = CR[c]; d2 = dx * dx + dy * dy + dz * dz
            if d2 >= R * R or d2 < 1e-10: continue
            d = math.sqrt(d2); nx, ny, nz = dx / d, dy / d, dz / d; pen = R - d; ax, ay, az = X[i, 0] + nx * SR[i], X[i, 1] + ny * SR[i], X[i, 2] + nz * SR[i]; bx, by, bz = X[j, 0] - nx * SR[j], X[j, 1] - ny * SR[j], X[j, 2] - nz * SR[j]
            ux = (V[l, 0] + W[l, 1] * bz - W[l, 2] * by) - (V[k, 0] + W[k, 1] * az - W[k, 2] * ay); uy = (V[l, 1] + W[l, 2] * bx - W[l, 0] * bz) - (V[k, 1] + W[k, 2] * ax - W[k, 0] * az); uz = (V[l, 2] + W[l, 0] * by - W[l, 1] * bx) - (V[k, 2] + W[k, 0] * ay - W[k, 1] * ax); un = ux * nx + uy * ny + uz * nz
            mk = 1e12 if sab[k] else M[k] / max(ky[k], 1.); ml = 1e12 if sab[l] else M[l] / max(ky[l], 1.); m = min(mk * ml / (mk + ml) * 2.2, 1e9); nk[k] += 1; nk[l] += 1; pn = min(pen, .25); fn = max(m * (pn * w0 * w0 - 2 * .8 * w0 * un), 0.)
            if -un > sok[i]: sok[i] = -un; sokp[i, 0] = P[k, 0] + ax; sokp[i, 1] = P[k, 1] + ay; sokp[i, 2] = P[k, 2] + az
            if -un > sok[j]: sok[j] = -un; sokp[j, 0] = P[k, 0] + ax; sokp[j, 1] = P[k, 1] + ay; sokp[j, 2] = P[k, 2] + az
            tx, ty, tz = ux - un * nx, uy - un * ny, uz - un * nz; vt = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9; ft = min(mu * fn, m * 120. * vt) / vt; fx, fy, fz = nx * fn + tx * -ft, ny * fn + ty * -ft, nz * fn + tz * -ft
            if not sab[l]: F[l, 0] += fx; F[l, 1] += fy; F[l, 2] += fz; TT[l, 0] += by * fz - bz * fy; TT[l, 1] += bz * fx - bx * fz; TT[l, 2] += bx * fy - by * fx
            if not sab[k]: F[k, 0] -= fx; F[k, 1] -= fy; F[k, 2] -= fz; TT[k, 0] -= ay * fz - az * fy; TT[k, 1] -= az * fx - ax * fz; TT[k, 2] -= ax * fy - ay * fx
        for k in range(ng):
            if sab[k]: continue
            for e in range(3): V[k, e] += F[k, e] / M[k] * dt
            V[k, 1] -= g * dt; h = 1 - .03 * dt; V[k] *= h
            q = Q[k]; qi = (-q[0], -q[1], -q[2], q[3]); t = _don(qi, TT[k]); b = II[k]; w = (b[0, 0] * t[0] + b[0, 1] * t[1] + b[0, 2] * t[2], b[1, 0] * t[0] + b[1, 1] * t[1] + b[1, 2] * t[2], b[2, 0] * t[0] + b[2, 1] * t[1] + b[2, 2] * t[2]); w = _don(q, w)
            for e in range(3): W[k, e] += w[e] * dt; W[k, e] *= 1 - (sar + SAR[k]) * dt
            wm = math.sqrt(W[k, 0] ** 2 + W[k, 1] ** 2 + W[k, 2] ** 2)
            if wm > 9.: W[k] *= 9. / wm
            for e in range(3): P[k, e] += V[k, e] * dt
            wx, wy, wz = W[k]; x, y, z, s = q; hd = .5 * dt; q0 = x + hd * (wx * s + wy * z - wz * y); q1 = y + hd * (wy * s + wz * x - wx * z); q2 = z + hd * (wz * s + wx * y - wy * x); q3 = s - hd * (wx * x + wy * y + wz * z); l = 1 / math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3); Q[k, 0] = q0 * l; Q[k, 1] = q1 * l; Q[k, 2] = q2 * l; Q[k, 3] = q3 * l
def qcarp(a, b): ax, ay, az, aw = np.moveaxis(np.asarray(a, float), -1, 0); bx, by, bz, bw = np.moveaxis(np.asarray(b, float), -1, 0); return np.stack([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz], -1)
def qdon(q, v): q, v = np.asarray(q, float), np.asarray(v, float); t = 2 * np.cross(q[..., :3], v); return v + q[..., 3:4] * t + np.cross(q[..., :3], t)
def qters(q): return np.asarray(q) * np.array([-1, -1, -1, 1.])
def ornekle(y, en_cok=34, adim=1.05):  # parça başına küreler
    n = len(y.pk); K = [[] for _ in range(n)]
    for b, p in zip(y.birim, y.P):
        k, q = b['k'], b['kutu']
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
        I = np.where(np.isin(SG0, pl))[0]; w = SM[I]; x = np.array([S_yer(i) for i in I]); c = np.average(x, axis=0, weights=w); d = x - c; J = np.einsum('i,ijk->jk', w, np.eye(3)[None] * (d ** 2).sum(1)[:, None, None] - d[:, :, None] * d[:, None]) + np.eye(3) * (w * SR[I] ** 2 * .6).sum(); return dict(p=list(pl), P=c, Q=np.array([0, 0, 0, 1.]), V=np.array(V, float), W=np.array(W, float), M=w.sum(), J=np.linalg.inv(J), I=I, so=d, kd={p: (pd[p] - c, pq[p].copy()) for p in pl})
    pd = C.copy(); pq = np.tile([0, 0, 0, 1.], (n, 1))
    yer = np.minimum(yer, SC[:, 1] - SR - .02)
    def S_yer(i): p = SG0[i]; return pd[p] + qdon(pq[p], SC[i] - C[p])
    hz = sn.get('hiz') or {}
    for o in dict.fromkeys(obek[i] for i in range(n) if not sabit[i]):
        pl = [i for i in range(n) if obek[i] == o and not sabit[i]]; g = kur(pl, (0, 0, 0), (0, 0, 0)); v, w = hz(g['P'], o) if callable(hz) else hz.get(o, ((0, 0, 0), (0, 0, 0))); g['V'] += v; g['W'] += w; g['bek'] = max(bek[p] for p in pl); g['ad'] = o; g['uyku'] = 0; G.append(g)
    Gs = kur([i for i in range(n) if sabit[i]], (0, 0, 0), (0, 0, 0)); kare = [np.concatenate([np.zeros((n, 3)), np.tile([0, 0, 0, 1.], (n, 1))], 1)]; olay = []; ALT = 20; dt = 1 / 60 / ALT; ilk = np.zeros(n, bool); ayir = list(sn.get('ayir') or []); T = int(sure * 60); son_kare = 0; mu = sn.get('mu', .62)
    for t in range(1, T + 1):
        zt = t / 60; L = [Gs] + G; ng = len(L); P = np.array([g['P'] for g in L]); Q = np.array([g['Q'] for g in L]); V = np.array([g['V'] for g in L]); W = np.array([g['W'] for g in L]); MM = np.array([g['M'] for g in L]); II = np.array([g['J'] for g in L]); sab = np.array([i == 0 or g['bek'] > zt or g['uyku'] > 24 for i, g in enumerate(L)]); SO = np.empty((len(SC), 3)); SG = np.zeros(len(SC), np.int64)
        for i, g in enumerate(L): SO[g['I']] = g['so']; SG[g['I']] = i
        X = P[SG] + qdon(Q[SG], SO); pr = cKDTree(X).query_pairs(SR.max() * 2 + .5, output_type='ndarray'); ok = (SG[pr[:, 0]] != SG[pr[:, 1]]) & ~(sab[SG[pr[:, 0]]] & sab[SG[pr[:, 1]]]) & (np.linalg.norm(X[pr[:, 0]] - X[pr[:, 1]], axis=1) < SR[pr[:, 0]] + SR[pr[:, 1]] + .5) if len(pr) else np.zeros(0, bool); pr = pr[ok] if len(pr) else np.zeros((0, 2), int); sok = np.zeros(len(SC)); sokp = np.zeros((len(SC), 3)); CR = SR[pr[:, 0]] + SR[pr[:, 1]]; ky = pr[:, 0].astype(np.int64) * len(SC) + pr[:, 1]; ii = np.searchsorted(ak, ky).clip(0, max(len(ak) - 1, 0)); es = ak[ii] == ky if len(ak) else np.zeros(len(ky), bool); CR = np.where(es, np.minimum(CR, d0[ii] if len(ak) else 0), CR)
        _adim(P, Q, V, W, MM, II, sab, SO, SR, SG, pr[:, 0].astype(np.int64), pr[:, 1].astype(np.int64), CR, yer, ALT, dt, 9.81, mu, sok, sokp, sn.get('sar', .25), np.array([0.] + [(sn.get('dik') or {}).get(g['ad'], 0.) if len(g['p']) > 4 else 0. for g in G]))
        for i, g in enumerate(L):
            if i and not sab[i]: g['P'], g['Q'], g['V'], g['W'] = P[i], Q[i], V[i], W[i]; hizli = np.linalg.norm(V[i]) + np.linalg.norm(W[i]) * .8; g['uyku'] = g['uyku'] + 1 if hizli < .22 + max(0, zt - 4.5) * .25 else 0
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
        for g in G:
            kop = [p for p in g['p'] if psok[p] > kir] if len(g['p']) > 1 and g['bek'] <= zt else []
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
