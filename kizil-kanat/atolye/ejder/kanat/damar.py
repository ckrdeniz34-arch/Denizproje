"""Zarın damar ağı: kemiklerden çıkan kökler, boş noktalara doğru büyüyen dallar (space colonization), kalınlık Murray yasasıyla."""
from ortak import *
import yuzey as Y, numba as nb, time, cv2
@nb.njit(cache=True, fastmath=True)
def buyut(nx, nz, ana, dx_, dz_, n0, ax, az, akx, akz, di, dk, adim, atalet, akis, titre, tohum, cap, xmin, zmin, hg, hh):
    """Düğüm dizileri önceden ayrılmış; n0: mevcut düğüm sayısı. ak*: çekici noktanın akış yönü. Dönüş: yeni düğüm sayısı."""
    np.random.seed(tohum); m = len(ax); hu = di; W = int(hg / hu) + 3; Hh = int(hh / hu) + 3
    bas = np.full(W * Hh, -1, np.int64); son = np.full(m, -1, np.int64)
    for i in range(m): c = int((az[i] - zmin) / hu + 1) * W + int((ax[i] - xmin) / hu + 1); son[i] = bas[c]; bas[c] = i
    yakin = np.full(m, -1, np.int64); ud = np.full(m, di * di); can = np.ones(m, np.uint8); n = n0; i0 = 0; bos = 0
    tx = np.zeros(cap); tz = np.zeros(cap); tk = np.zeros(cap, np.int64)
    for tur in range(4000):
        for k in range(i0, n):  # yeni düğümler çekicilere bakar
            cx = int((nx[k] - xmin) / hu + 1); cz = int((nz[k] - zmin) / hu + 1)
            for b in range(max(cz - 1, 0), min(cz + 2, Hh)):
                for a in range(max(cx - 1, 0), min(cx + 2, W)):
                    i = bas[b * W + a]
                    while i >= 0:
                        if can[i]:
                            e = (ax[i] - nx[k]) ** 2 + (az[i] - nz[k]) ** 2
                            if e < dk * dk: can[i] = 0
                            elif e < ud[i]: ud[i] = e; yakin[i] = k
                        i = son[i]
        i0 = n; L = []
        for i in range(m):
            if can[i] and yakin[i] >= 0:
                k = yakin[i]; e = ud[i] ** .5
                if tk[k] == 0: L.append(k)
                tx[k] += (ax[i] - nx[k]) / e + akis * akx[i]; tz[k] += (az[i] - nz[k]) / e + akis * akz[i]; tk[k] += 1
        if len(L) == 0: break
        ek = 0
        for k in L:
            vx, vz = tx[k] / tk[k], tz[k] / tk[k]; l = (vx * vx + vz * vz) ** .5 + 1e-9; vx = vx / l + atalet * dx_[k]; vz = vz / l + atalet * dz_[k]; l = (vx * vx + vz * vz) ** .5 + 1e-9; vx /= l; vz /= l
            a = (np.random.random() - .5) * 2 * titre; c, s = np.cos(a), np.sin(a); vx, vz = vx * c - vz * s, vx * s + vz * c; tx[k] = tz[k] = 0.; tk[k] = 0
            if n >= cap: return n
            qx, qz = nx[k] + vx * adim, nz[k] + vz * adim
            # aynı yerde dönüp duran dalı durdur
            if ana[k] >= 0 and (qx - nx[ana[k]]) ** 2 + (qz - nz[ana[k]]) ** 2 < (adim * .6) ** 2: continue
            nx[n] = qx; nz[n] = qz; ana[n] = k; dx_[n] = vx; dz_[n] = vz; n += 1; ek += 1
        if ek == 0:
            bos += 1
            if bos > 3: break
        else: bos = 0
    return n
def noktalar(poli, ara, rng, pay):
    """Panel içine sarsak ızgara nokta; pay: kenardan uzaklık."""
    a, b = poli.min(0), poli.max(0); g = np.stack(np.meshgrid(np.arange(a[0], b[0], ara), np.arange(a[1], b[1], ara * .87)), -1); g[1::2, :, 0] += ara / 2; q = g.reshape(-1, 2) + rng.uniform(-.42, .42, (g.size // 2, 2)) * ara
    s = 100.; h = np.zeros((int((b[1] - a[1]) * s) + 40, int((b[0] - a[0]) * s) + 40), np.uint8); cv2.fillPoly(h, [np.round((poli - a) * s + 20).astype(np.int32)], 1); d = cv2.distanceTransform(h, cv2.DIST_L2, 5) / s; i = np.round((q - a) * s + 20).astype(int); i[:, 0] = i[:, 0].clip(0, h.shape[1] - 1); i[:, 1] = i[:, 1].clip(0, h.shape[0] - 1); return q[d[i[:, 1], i[:, 0]] > pay]
def kokler():
    """Panel -> kök listesi (x, z, yön). Kemik boyunca düzensiz aralık; dar açıyla uca doğru çıkar."""
    rng = np.random.default_rng(11); R = {}
    def kemik(C, u0, u1, ara, yan, aci, L=None):
        c = xz(C); n = len(c); l = np.linalg.norm(np.diff(c, axis=0), axis=1).sum(); u = u0; Q = []
        while u < u1: i = int(u * (n - 1)); d = birim(c[min(i + 6, n - 1)] - c[max(i - 6, 0)]); a = np.radians(aci * rng.uniform(.8, 1.25)) * yan; Q.append((*c[i], *don2(d, a))); u += ara * rng.uniform(.65, 1.4) / l
        return Q
    for a, b in (('p1', 'p2'), ('p2', 'p3'), ('p3', 'p4')): R[a + b] = kemik(PARMAK[a][0], .10, .84, .92, 1, 34) + kemik(PARMAK[b][0], .16, .84, .92, -1, 34)
    R['p4g'] = kemik(PARMAK['p4'][0], .08, .86, .85, 1, 38) + kemik(Y.ZKOL[::-1], .07, .93, .78, -1, 70) + kemik(YAN, .14, .9, .95, -1, 58); R['on'] = kemik(Y.ZKOL, .10, .92, .80, -1, 58); return R
def ag(tohum=5, gecis=((.48, 2.2, .43, .035, 1.3, .95, .13), (.225, .85, .20, .024, .85, .42, .20), (.108, .42, .092, .016, .6, .12, .30), (.055, .21, .046, .011, .42, .04, .38))):
    rng = np.random.default_rng(tohum); K = kokler(); T = []
    for ad in Y.PAD:
        poli = Y.PANEL[ad]; cap = 90000; nx, nz, dx, dz = np.zeros(cap), np.zeros(cap), np.zeros(cap), np.zeros(cap); ana = np.full(cap, -1, np.int64); k = np.array(K[ad]); n = len(k); nx[:n], nz[:n], dx[:n], dz[:n] = k.T; nes = np.zeros(cap, np.int8); a, b = poli.min(0) - .5, poli.max(0) + .5
        for g, (ara, di, dk, adim, at, ak, ti) in enumerate(gecis):
            q = noktalar(poli, ara, rng, .05 if g == 0 else .022); W = xz(BILEK)
            v = birim(q - W) if ad not in ('on', 'p4g') else np.tile(np.array([-.12, 1.]) if ad == 'p4g' else np.array([.0, -1.]), (len(q), 1)); n1 = buyut(nx, nz, ana, dx, dz, n, q[:, 0], q[:, 1], v[:, 0], v[:, 1], di, dk, adim, at, ak, ti, tohum * 7 + g, cap, a[0], a[1], b[0] - a[0], b[1] - a[1]); nes[n:n1] = g; n = n1
        T.append((ad, nx[:n].copy(), nz[:n].copy(), ana[:n].copy(), nes[:n].copy()))
    return T
@nb.njit(cache=True)
def yaricap(ana, r0, us):
    n = len(ana); s = np.zeros(n); r = np.zeros(n)
    for i in range(n - 1, -1, -1):
        v = s[i] if s[i] > 0 else r0 ** us; r[i] = v ** (1 / us)
        if ana[i] >= 0: s[ana[i]] += v
    return r
def yumusat(x, z, ana, r, tekrar=9, g=.5):
    """Dalların köşelerini yuvarlatır: her düğüm atası ile en kalın çocuğunun ortasına çekilir; kökler yerinde kalır."""
    n = len(x); bc = np.full(n, -1); s = np.argsort(r, kind='stable'); s = s[ana[s] >= 0]; bc[ana[s]] = s; k = (ana >= 0) & (bc >= 0); q = np.stack([x, z], 1)
    for _ in range(tekrar): h = (q[ana[k]] + q[bc[k]]) / 2; q[k] += (h - q[k]) * g
    return q[:, 0], q[:, 1]
def agiz_agiza(x, z, ana, rng, uz=.085):
    """Uç dalları yakındaki başka dala bağlar: damar ağı kapanır."""
    from scipy.spatial import cKDTree
    n = len(x); cocuk = np.zeros(n, int); np.add.at(cocuk, ana[ana >= 0], 1); uc = np.nonzero((cocuk == 0) & (ana >= 0))[0]; q = np.stack([x, z], 1); T = cKDTree(q); L = []
    for i in uc:
        if rng.random() < .22: continue
        g = i; 
        for _ in range(4): g = ana[g] if ana[g] >= 0 else g
        d = birim(q[i] - q[g]); ata = set(); a = i
        for _ in range(14):
            if a < 0: break
            ata.add(int(a)); a = ana[a]
        A = np.array(T.query_ball_point(q[i], uz)); A = A[[int(k) not in ata for k in A]] if len(A) else A
        if not len(A): continue
        e = q[A] - q[i]; m = np.linalg.norm(e, axis=1); c = (e @ d) / np.maximum(m, 1e-9); s = np.where(c > .25, m * (1.6 - c), 9.); k = int(np.argmin(s))
        if s[k] < 9: L.append((i, int(A[k])))
    return np.array(L, int).reshape(-1, 2)
if __name__ == '__main__':
    t = time.time(); T = ag(); tum = dict(x0=[], z0=[], x1=[], z1=[], r0=[], r1=[], panel=[]); 
    for i, (ad, x, z, a, ns) in enumerate(T):
        r = np.minimum(yaricap(a, .00225, 2.22), .0255); x, z = yumusat(x, z, a, r); k = np.nonzero(a >= 0)[0]; bag = agiz_agiza(x, z, a, np.random.default_rng(i)); tum['x0'].append(x[a[k]]); tum['z0'].append(z[a[k]]); tum['x1'].append(x[k]); tum['z1'].append(z[k]); tum['r1'].append(r[k]); q = r[a[k]]; q = np.minimum(q, r[k] * 1.6 + .0008); tum['r0'].append(q); tum['panel'].append(np.full(len(k), i))
        for i0, i1 in bag:  # bağ: hafif kavisli üç parça
            p, q = np.array([x[i0], z[i0]]), np.array([x[i1], z[i1]]); o = (p + q) / 2 + np.array([q[1] - p[1], p[0] - q[0]]) * np.random.default_rng(i0).uniform(-.22, .22); W = [p, o, q]
            for j in range(2): tum['x0'].append([W[j][0]]); tum['z0'].append([W[j][1]]); tum['x1'].append([W[j + 1][0]]); tum['z1'].append([W[j + 1][1]]); tum['r0'].append([r[i0]]); tum['r1'].append([r[i0]]); tum['panel'].append([i])
        print(len(bag), 'bağ', ad, len(x), 'düğüm, en kalın', round(r.max() * 1000, 1), 'mm')
    np.savez(B + 'damar.npz', **{k: np.concatenate(v) for k, v in tum.items()}); print('damar', round(time.time() - t, 1), 's')
    im = np.full((YUK, GEN, 3), 255, np.uint8); q = {k: np.concatenate(v) for k, v in tum.items()}; p0 = Y.pik(np.stack([q['x0'], q['z0']], 1)); p1 = Y.pik(np.stack([q['x1'], q['z1']], 1))
    for i in np.argsort(q['r1']): cv2.line(im, tuple(np.round(p0[i] * 16).astype(int)), tuple(np.round(p1[i] * 16).astype(int)), (30, 20, 150), max(1, int(round(q['r1'][i] * 2 * PX))), cv2.LINE_AA, 4)
    cv2.imwrite(B + 'd_damar.png', im)
