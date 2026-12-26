"""Yıkılma benzetimi, araziye ve suya düşen hali (yikim.py'nin gelişmişi, ona dokunmaz).
 * zemin: düz kot ya da yükseklik ızgarası (Arazi: gerçek yamaç, yüzey yönüyle sürtünme: parçalar kayadan aşağı kayar)
 * su: bu kotun altında taş ağırlaşarak batar, ahşap yüzer
 * uykuya yalnız bir yere değen ve duran parça geçer (havada donma olmaz)
benzet(Yapi, senaryo, zemin=0. | Arazi, su=None, hz=20) -> yikim.benzet ile aynı sözlük + hz
telafi(...): gerçek arazide benzetilen izi, oyunun kendi zemin kaydırmasını (16-yapi.js zeminYaz) hesaba katarak yazar: ek yama gerekmez, parçalar tam benzetimdeki yerine düşer
zincir(...): iki ucu asılı liman zinciri; bir ucu kopunca suya boşalması (konum tabanlı çözüm)"""
import math, numpy as np, numba as nb
from scipy.spatial import cKDTree
import yikim; from yikim import _don, _ters, qcarp, qdon, ornekle, komsuluk, olayla
class Arazi:
    """yerel eksende yükseklik ızgarası: H[j, i] = (x0 + i*ad, z0 + j*ad) noktasının kotu (yapının tabanı 0)"""
    def __init__(s, f, x0, z0, nx, nz, ad): X, Z = np.meshgrid(x0 + np.arange(nx) * ad, z0 + np.arange(nz) * ad); s.H = np.asarray(f(X, Z), np.float64); s.x0, s.z0, s.ad = x0, z0, ad
    @staticmethod
    def duz(y=0.): return Arazi(lambda X, Z: X * 0 + y, -200., -200., 3, 3, 200.)
    def yuk(s, x, z): i = np.clip((np.asarray(x, float) - s.x0) / s.ad, 0, s.H.shape[1] - 1.001); j = np.clip((np.asarray(z, float) - s.z0) / s.ad, 0, s.H.shape[0] - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; H = s.H; return (H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v
@nb.njit(cache=True, fastmath=True)
def _yer(H, x0, z0, ad, x, z):  # kot ve eğim
    nz, nx = H.shape; i = min(max((x - x0) / ad, 0.), nx - 1.001); j = min(max((z - z0) / ad, 0.), nz - 1.001); a = int(i); b = int(j); u = i - a; v = j - b; h0 = H[b, a]; h1 = H[b, a + 1]; h2 = H[b + 1, a]; h3 = H[b + 1, a + 1]; h = (h0 * (1 - u) + h1 * u) * (1 - v) + (h2 * (1 - u) + h3 * u) * v; gx = ((h1 - h0) * (1 - v) + (h3 - h2) * v) / ad; gz = ((h2 - h0) * (1 - u) + (h3 - h1) * u) / ad; return h, gx, gz
@nb.njit(cache=True, fastmath=True)
def _adim(P, Q, V, W, M, II, sab, SO, SR, SM, SG, CI, CJ, CR, pay, YG, H, hx, hz, ad, su, n, dt, g, mu, muz, sok, sokp, sar, SAR, HY, vaz, deg, BD):
    """n küçük adım (yikim._adim'in arazili, sulu hali). pay: baştan yere gömülü küreye tanınan derinlik; YG: öbeğin su yoğunluğuna oranı; muz: yer sürtünmesi; deg: öbek bu çağrıda bir yere değdi mi"""
    ng, ns = len(P), len(SO); w0 = 2 * math.pi * 15.; X = np.empty((ns, 3)); F = np.zeros((ng, 3)); TT = np.zeros((ng, 3)); nk = np.zeros(ng); nc = len(CI); ac = np.empty(nc, np.int64); an = np.empty((nc, 4)); zg = np.empty(ns, np.int64); zn = np.empty((ns, 4)); IW = np.zeros((ng, 3, 3)); RM = np.empty((3, 3)); sb = np.zeros(ng)
    for a in range(n):
        for k in range(ng):
            if sab[k]: continue
            for e in range(3): r = _don(Q[k], (1. if e == 0 else 0., 1. if e == 1 else 0., 1. if e == 2 else 0.)); RM[0, e] = r[0]; RM[1, e] = r[1]; RM[2, e] = r[2]
            for e in range(3):
                for f in range(3):
                    t_ = 0.
                    for g_ in range(3):
                        for h_ in range(3): t_ += RM[e, g_] * II[k, g_, h_] * RM[f, h_]
                    IW[k, e, f] = t_
        F[:] = 0; TT[:] = 0; nk[:] = 0; sb[:] = 0; na = 0; nz_ = 0
        for i in range(ns):
            k = SG[i]; r = _don(Q[k], SO[i]); X[i, 0] = r[0]; X[i, 1] = r[1]; X[i, 2] = r[2]
            if sab[k]: continue
            x = P[k, 0] + r[0]; y = P[k, 1] + r[1]; z = P[k, 2] + r[2]; h, gx, gz = _yer(H, hx, hz, ad, x, z); ny = 1 / math.sqrt(1 + gx * gx + gz * gz); d = (y - h) * ny - SR[i] + pay[i]
            if d < 0: nk[k] += 1; zg[nz_] = i; zn[nz_, 0] = -gx * ny; zn[nz_, 1] = ny; zn[nz_, 2] = -gz * ny; zn[nz_, 3] = -d; nz_ += 1; deg[k] = 1
            if y < su + SR[i]:  # su: kaldırma ve direnç
                q = min((su + SR[i] - y) / (2 * SR[i]), 1.); m = SM[i]; vx = V[k, 0] + W[k, 1] * r[2] - W[k, 2] * r[1]; vy = V[k, 1] + W[k, 2] * r[0] - W[k, 0] * r[2]; vz = V[k, 2] + W[k, 0] * r[1] - W[k, 1] * r[0]; vv = math.sqrt(vx * vx + vy * vy + vz * vz); c = m * q * min(1.1 + .30 * vv / YG[k], 14.); fx = -c * vx; fy = -c * vy + m * g * q / YG[k]; fz = -c * vz; F[k, 0] += fx; F[k, 1] += fy; F[k, 2] += fz; TT[k, 0] += r[1] * fz - r[2] * fy; TT[k, 1] += r[2] * fx - r[0] * fz; TT[k, 2] += r[0] * fy - r[1] * fx; sb[k] += q * m
        for c in range(nc):
            i, j = CI[c], CJ[c]; k, l = SG[i], SG[j]
            if (sab[k] and sab[l]) or HY[k] > 0 or HY[l] > 0: continue
            dx = P[l, 0] + X[j, 0] - P[k, 0] - X[i, 0]; dy = P[l, 1] + X[j, 1] - P[k, 1] - X[i, 1]; dz = P[l, 2] + X[j, 2] - P[k, 2] - X[i, 2]; R = CR[c]; d2 = dx * dx + dy * dy + dz * dz
            if d2 >= R * R or d2 < 1e-10: continue
            d = math.sqrt(d2); ac[na] = c; an[na, 0] = dx / d; an[na, 1] = dy / d; an[na, 2] = dz / d; an[na, 3] = R - d; na += 1; nk[k] += 1; nk[l] += 1; deg[k] = 1; deg[l] = 1
        for q_ in range(nz_):  # yer: yüzey yönünde itme, yüzey boyunca sürtünme
            i = zg[q_]; k = SG[i]; nx, ny, nz = zn[q_, 0], zn[q_, 1], zn[q_, 2]; rx, ry, rz = X[i, 0] - nx * SR[i], X[i, 1] - ny * SR[i], X[i, 2] - nz * SR[i]; vx = V[k, 0] + W[k, 1] * rz - W[k, 2] * ry; vy = V[k, 1] + W[k, 2] * rx - W[k, 0] * rz; vz = V[k, 2] + W[k, 0] * ry - W[k, 1] * rx; un = vx * nx + vy * ny + vz * nz; m = 1.6 / (nk[k] * (1. / M[k] + _ters(IW[k], rx, ry, rz, nx, ny, nz))); fn = max(m * (min(zn[q_, 3], .15) * w0 * w0 * (1. if un < 1. else 0.) - 1.7 * w0 * un), 0.)
            if -un > sok[i]: sok[i] = -un; sokp[i, 0] = P[k, 0] + rx; sokp[i, 1] = P[k, 1] + ry; sokp[i, 2] = P[k, 2] + rz
            tx, ty, tz = vx - un * nx, vy - un * ny, vz - un * nz; vt = math.sqrt(tx * tx + ty * ty + tz * tz) + 1e-9; mt = 1.2 / (nk[k] * (1. / M[k] + _ters(IW[k], rx, ry, rz, tx / vt, ty / vt, tz / vt))); ft = min(muz * fn, mt * 110. * vt) / vt; fx, fy, fz = nx * fn - tx * ft, ny * fn - ty * ft, nz * fn - tz * ft; F[k, 0] += fx; F[k, 1] += fy; F[k, 2] += fz; TT[k, 0] += ry * fz - rz * fy; TT[k, 1] += rz * fx - rx * fz; TT[k, 2] += rx * fy - ry * fx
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
            V[k, 1] -= g * dt * (1 - HY[k]); h = 1 - (.03 if nk[k] < 1 else (.8 + sar) * BD[k]) * dt; V[k, 0] *= h; V[k, 2] *= h
            q = Q[k]; qi = (-q[0], -q[1], -q[2], q[3]); t = _don(qi, TT[k]); b = II[k]; w = (b[0, 0] * t[0] + b[0, 1] * t[1] + b[0, 2] * t[2], b[1, 0] * t[0] + b[1, 1] * t[1] + b[1, 2] * t[2], b[2, 0] * t[0] + b[2, 1] * t[1] + b[2, 2] * t[2]); w = _don(q, w)
            if SAR[k] > 0: a0, a1, a2 = _don(q, (0., 1., 0.)); W[k, 0] += (-a2 * SAR[k] * SAR[k] - 2 * SAR[k] * W[k, 0]) * dt; W[k, 2] += (a0 * SAR[k] * SAR[k] - 2 * SAR[k] * W[k, 2]) * dt
            sd = min(sb[k] / M[k], 1.)
            for e in range(3): W[k, e] += w[e] * dt; W[k, e] *= 1 - ((.25 * min(BD[k] * 2, 1.) if nk[k] < 1 else (sar + 2.4) * BD[k]) + 1.6 * sd) * dt
            wm = math.sqrt(W[k, 0] ** 2 + W[k, 1] ** 2 + W[k, 2] ** 2)
            if wm > 8.: W[k] *= 8. / wm
            vm = math.sqrt(V[k, 0] ** 2 + V[k, 1] ** 2 + V[k, 2] ** 2)
            if vm > vaz: V[k] *= vaz / vm
            for e in range(3): P[k, e] += V[k, e] * dt
            wx, wy, wz = W[k]; x, y, z, s = q; hd = .5 * dt; q0 = x + hd * (wx * s + wy * z - wz * y); q1 = y + hd * (wy * s + wz * x - wx * z); q2 = z + hd * (wz * s + wx * y - wy * x); q3 = s - hd * (wx * x + wy * y + wz * z); l = 1 / math.sqrt(q0 * q0 + q1 * q1 + q2 * q2 + q3 * q3); Q[k, 0] = q0 * l; Q[k, 1] = q1 * l; Q[k, 2] = q2 * l; Q[k, 3] = q3 * l
def yogunluk(y):  # parça başına ortalama yoğunluk (su = 1)
    from kit import YOG, KAT; n = len(y.pk); a, b = np.full(n, 1e-6), np.full(n, 1e-6)
    for q, p in zip(y.birim, y.P): r = YOG[q['k'].dis['kat']] if q['k'] is not None else 2.; a[p] += q['m']; b[p] += q['m'] / r
    for k, p in zip(y.kat, y.kp): r = YOG[KAT[k['Y'][0][3]['_k']]]; a[p] += k['m']; b[p] += k['m'] / r
    return a / b
def benzet(y, sn, sure=8., tohum=1, zemin=0., su=None, hz=20, vaz=42.):
    """senaryo alanları yikim.benzet ile aynı; ek: muz (yer sürtünmesi), uyku (sn: bundan önce hiçbir şey uyumaz), hayalet(ad): öteki parçalara çarpmaz, yalnız yere (ipler: dimdik durup kirişi taşımasın)"""
    hs_ = np.array([bool(sn["hayalet"](a)) if sn.get("hayalet") else False for a in y.pk])
    r = np.random.default_rng(tohum); K = ornekle(y); n = len(K); ad = y.pk; K[0] = ornekle(y, sn.get('kok', 260))[0]; C = np.array([np.average(a[:, :3], axis=0, weights=a[:, 4]) if len(a) else np.zeros(3) for a in K]); m = np.array([a[:, 4].sum() if len(a) else .01 for a in K]); A = komsuluk(K); SG0 = np.concatenate([np.full(len(a), i) for i, a in enumerate(K)]); SC = np.concatenate([a[:, :3] for a in K]); SR = np.concatenate([a[:, 3] for a in K]) * .94; SM = np.concatenate([a[:, 4] for a in K]); yo = yogunluk(y); yo = np.maximum(yo, 1.35) if sn.get('batar') else yo
    p0 = cKDTree(SC).query_pairs(SR.max() * 2, output_type='ndarray'); d0 = np.linalg.norm(SC[p0[:, 0]] - SC[p0[:, 1]], axis=1); q0 = (d0 < SR[p0[:, 0]] + SR[p0[:, 1]]) & (SG0[p0[:, 0]] != SG0[p0[:, 1]]); p0, d0 = p0[q0], d0[q0]; ak = p0[:, 0].astype(np.int64) * len(SC) + p0[:, 1]; sr_ = np.argsort(ak); ak, d0 = ak[sr_], d0[sr_] * .97
    INCE = np.ones(n)  # uzun ince kiriş, direk, ip: dokunma sönümü az, dikine dengede kalmasın
    for i, a in enumerate(K):
        if len(a) > 3: g_ = np.sqrt(np.maximum(np.linalg.eigvalsh(np.cov(a[:, :3].T)), 0)) * 3.46; INCE[i] = .10 if g_[2] > 2.2 and g_[2] > 3.6 * max(g_[1], .2) else 1.
    G_ = zemin if isinstance(zemin, Arazi) else Arazi.duz(zemin); su_ = -1e9 if su is None else su; pay = np.maximum(G_.yuk(SC[:, 0], SC[:, 2]) + SR + .02 - SC[:, 1], 0.)  # baştan toprağa gömülü olanlar fırlamasın
    kir = sn.get('kir', 4.2) * np.array([sn['gevrek'](a) if sn.get('gevrek') else 1. for a in ad]); bek = np.array([sn['bekle'](C[i], ad[i]) if sn.get('bekle') else 0. for i in range(n)]); sabit = np.array([i == 0 or bool(sn['sabit'](C[i], ad[i])) for i in range(n)]); obek = [sn['obek'](C[i], ad[i]) if sn.get('obek') else i for i in range(n)]; G = []; pd = C.copy(); pq = np.tile([0, 0, 0, 1.], (n, 1)); alt_ = np.array([(C[i][1] - a[:, 1].min()) if len(a) else 0 for i, a in enumerate(K)]); ey = r.uniform(-1., 1.2, n)
    def kur(pl, V, W):
        I = np.where(np.isin(SG0, pl))[0]; w = SM[I]
        if not len(I): return dict(p=list(pl), P=np.zeros(3), Q=np.array([0, 0, 0, 1.]), V=np.zeros(3), W=np.zeros(3), M=1e9, J=np.eye(3), I=I, so=np.zeros((0, 3)), kd={p: (pd[p], pq[p].copy()) for p in pl}, yo=2.)
        x = pd[SG0[I]] + qdon(pq[SG0[I]], SC[I] - C[SG0[I]]); c = np.average(x, axis=0, weights=w); d = x - c; J = np.einsum('i,ijk->jk', w, np.eye(3)[None] * (d ** 2).sum(1)[:, None, None] - d[:, :, None] * d[:, None]) + np.eye(3) * (w * SR[I] ** 2 * .6).sum(); mm = m[pl]; return dict(p=list(pl), P=c, Q=np.array([0, 0, 0, 1.]), V=np.array(V, float), W=np.array(W, float), M=w.sum(), J=np.linalg.inv(J), I=I, so=d, kd={p: (pd[p] - c, pq[p].copy()) for p in pl}, yo=float(mm.sum() / (mm / yo[pl]).sum()))
    hiz = sn.get('hiz') or {}
    for o in dict.fromkeys(obek[i] for i in range(n) if not sabit[i]):
        pl = [i for i in range(n) if obek[i] == o and not sabit[i]]; g = kur(pl, (0, 0, 0), (0, 0, 0)); v, w = hiz(g['P'], o) if callable(hiz) else hiz.get(o, ((0, 0, 0), (0, 0, 0))); g['V'] += v; g['W'] += w; g['bek'] = max(bek[p] for p in pl); g['ad'] = o; g['uyku'] = 0; g['hay'] = bool(sn.get('ez')) and o in sn['ez']['grup']; G.append(g)
    Gs = kur([i for i in range(n) if sabit[i]], (0, 0, 0), (0, 0, 0)); ilk = np.concatenate([np.zeros((n, 3)), np.tile([0, 0, 0, 1.], (n, 1))], 1); kare = [ilk]; olay = []; ALT = 14; dt = 1 / 60 / ALT; ayir = list(sn.get('ayir') or []); ez = sn.get('ez'); T = int(sure * 60); mu = sn.get('mu', .62); muz = sn.get('muz', mu * 1.25); sonra = 0.; on = np.concatenate([pd - C, pq], 1); uy0 = sn.get('uyku', 1.)
    mil = sn.get('mil')  # menteşe: dict(ad: öbek, p: menteşe noktası, eksen, w: ilk hız, k: ters sarkaç katsayısı, birak: bu açıda (rad) serbest kalır). Kuleler ağaç gibi, ağır ağır başlayıp hızlanarak devrilir
    if mil:
        for g in G:
            if g['ad'] == mil['ad']: mil = dict(mil, g=g, P0=g['P'].copy(), th=.004, bek0=g['bek'], e=np.asarray(mil['eksen'], float)); g['bek'] = 1e9
    for t in range(1, T + 1):
        zt = t / 60
        if mil and zt > mil['bek0']:
            g = mil['g']; mil['w'] += mil['k'] * math.sin(mil['th']) / 60; mil['th'] += mil['w'] / 60; h = mil['th'] / 2; q = np.array([*(mil['e'] * math.sin(h)), math.cos(h)]); g['Q'] = q; g['P'] = mil['p'] + qdon(q, mil['P0'] - mil['p']); g['W'] = mil['e'] * mil['w']; g['V'] = np.cross(g['W'], g['P'] - mil['p'])
            if mil['th'] > mil['birak']: g['bek'] = 0; sn.setdefault('serbest', []).append(zt); mil = None
        L = [Gs] + G; P = np.array([g['P'] for g in L]); Q = np.array([g['Q'] for g in L]); V = np.array([g['V'] for g in L]); W = np.array([g['W'] for g in L]); MM = np.array([g['M'] for g in L]); II = np.array([g['J'] for g in L]); sab = np.array([i == 0 or g['bek'] > zt or g['uyku'] > 24 for i, g in enumerate(L)]); SO = np.empty((len(SC), 3)); SG = np.zeros(len(SC), np.int64); deg = np.zeros(len(L)); YG = np.array([g['yo'] for g in L])
        for i, g in enumerate(L): SO[g['I']] = g['so']; SG[g['I']] = i
        X = P[SG] + qdon(Q[SG], SO); pr = cKDTree(X).query_pairs(SR.max() * 2 + .6, output_type='ndarray'); ok = (SG[pr[:, 0]] != SG[pr[:, 1]]) & ~hs_[SG0[pr[:, 0]]] & ~hs_[SG0[pr[:, 1]]] & ~(sab[SG[pr[:, 0]]] & sab[SG[pr[:, 1]]]) & (np.linalg.norm(X[pr[:, 0]] - X[pr[:, 1]], axis=1) < SR[pr[:, 0]] + SR[pr[:, 1]] + .6) if len(pr) else np.zeros(0, bool); pr = pr[ok] if len(pr) else np.zeros((0, 2), int); sok = np.zeros(len(SC)); sokp = np.zeros((len(SC), 3)); CR = SR[pr[:, 0]] + SR[pr[:, 1]]; ky = pr[:, 0].astype(np.int64) * len(SC) + pr[:, 1]; ii = np.searchsorted(ak, ky).clip(0, max(len(ak) - 1, 0)); es = ak[ii] == ky if len(ak) else np.zeros(len(ky), bool); CR = np.where(es, np.minimum(CR, d0[ii] if len(ak) else 0), CR); gec = max(0., zt - (sure - 3.))
        _adim(P, Q, V, W, MM, II, sab, SO, SR, SM, SG, pr[:, 0].astype(np.int64), pr[:, 1].astype(np.int64), CR, pay, YG, G_.H, G_.x0, G_.z0, G_.ad, su_, ALT, dt, 9.81, mu, muz, sok, sokp, sn.get('sar', .25) + gec * 1.6, np.array([0.] + [(sn.get('dik') or {}).get(g['ad'], 0.) if g.get('hay') else 0. for g in G]), np.array([0.] + [(1.001 - ez['g']) if g.get('hay') else 0. for g in G]), vaz, deg, np.array([1.] + [(INCE[g['p'][0]] if len(g['p']) == 1 else 1.) if len(g['p']) < 6 else sn.get('iri', .06) for g in G]))
        for i, g in enumerate(L):
            if i and not sab[i]:
                g['P'], g['Q'], g['V'], g['W'] = P[i], Q[i], V[i], W[i]; h = np.linalg.norm(V[i]) + np.linalg.norm(W[i]) * .8; yuz = g['P'][1] < su_ + .6 and g['yo'] < 1; g['uyku'] = g['uyku'] + 1 if h < .22 + gec * .25 and (deg[i] or yuz) and zt > uy0 else 0
            for p, (c, q0) in g['kd'].items(): pd[p] = g['P'] + qdon(g['Q'], c); pq[p] = qcarp(g['Q'], q0)
        psok = np.zeros(n); np.maximum.at(psok, SG0, sok)
        for g in G:
            if g['uyku'] > 24 and max(psok[p] for p in g['p']) > 1.6: g['uyku'] = 0
        for p in np.where(psok > 2.2)[0]:
            if sabit[p]: continue
            i = np.where(SG0 == p)[0]; i = i[sok[i].argmax()]; (olay.append((zt, int(p), *sokp[i], float(psok[p]), float(m[p]))) if sokp[i, 1] > su_ + .3 else None)
        yeni = []
        if ez:
            for g in list(G):
                if not g.get('hay') or g['bek'] > zt: continue
                q = [p for p in g['p'] if pd[p][1] - alt_[p] < ez['y'] + ey[p]]
                if not q: continue
                G.remove(g); kal = [p for p in g['p'] if p not in q]
                if kal: h = kur(kal, g['V'], g['W']); h.update(bek=0, uyku=0, ad=g['ad'], hay=True); G.append(h)
                for p in q: n_ = np.array([pd[p][0], 0, pd[p][2]]) - ez.get('orta', np.zeros(3)); u_ = np.linalg.norm(n_) + 1e-6; ic = r.random() < ez.get('ic', .25); hz_ = r.uniform(*ez['hiz']) * (-.4 if ic else 1.); h = kur([p], g['V'] * .35 + n_ / u_ * hz_ + [0, r.uniform(0, 2.), 0] + r.normal(0, .6, 3) * [1, 0, 1], np.cross([0, 1, 0], n_ / u_) * hz_ * .28 + r.normal(0, .5, 3)); h.update(bek=0, uyku=0, ad='t'); G.append(h)
        for g in G:
            kop = [p for p in g['p'] if psok[p] > kir[p]] if len(g['p']) > 1 and g['bek'] <= zt and not g.get('hay') else []
            if kop:
                q = set(kop)
                for p in kop:
                    for k in np.where(A[p])[0]:
                        if k in g['p'] and r.random() < min(.75, (psok[p] - kir[p]) * .10 + .12): q.add(int(k))
                kal = [p for p in g['p'] if p not in q]; grp = [[p] for p in q]
            else: kal = g['p']; grp = []
            for a in list(ayir):
                if len(kal) > 1 and a[0](g, zt):
                    u = [p for p in kal if a[1](C[p])]
                    if u and len(u) < len(kal): grp.append(u); kal = [p for p in kal if p not in u]; ayir.remove(a) if len(a) < 3 else None
            if not grp: yeni.append(g); continue
            while kal:
                b = {kal[0]}; ac = [kal[0]]
                while ac:
                    x = ac.pop()
                    for k in kal:
                        if k not in b and A[x, k]: b.add(k); ac.append(k)
                grp.append(sorted(b)); kal = [p for p in kal if p not in b]
            for pl in grp: h = kur(pl, (0, 0, 0), (0, 0, 0)); h['V'] = g['V'] + np.cross(g['W'], h['P'] - g['P']) + (r.normal(0, .35, 3) if len(pl) < 4 else 0); h['W'] = g['W'] + (r.normal(0, .5, 3) if len(pl) < 4 else 0); h['bek'] = 0; h['uyku'] = 0; h['ad'] = g['ad']; yeni.append(h)
        G = yeni; simdi = np.concatenate([pd - C, pq], 1); sonra += hz / 60.
        while sonra >= 1. - 1e-9:  # hz karesi iki benzetim karesi arasına düşebilir
            sonra -= 1.; w = 1 - sonra * 60. / hz; s_ = np.sign((simdi[:, 3:] * on[:, 3:]).sum(-1, keepdims=True)); s_[s_ == 0] = 1; k = on * (1 - w); k[:, :3] += simdi[:, :3] * w; k[:, 3:] = on[:, 3:] * (1 - w) + simdi[:, 3:] * s_ * w; k[:, 3:] /= np.linalg.norm(k[:, 3:], axis=1, keepdims=True); kare.append(k)
        on = simdi
        if all(g['uyku'] > 24 for g in G) and zt > 1.5: kare.append(simdi.copy()); break
    F = np.array(kare); F[:, 0] = [0, 0, 0, 0, 0, 0, 1]
    if sn.get('dur', True):
        k = min(10, len(F) - 2); a = np.linspace(0, 1, k + 1)[1:, None, None]; a = a * a * (3 - 2 * a); F[-k:, :, :3] = F[-k:, :, :3] * (1 - a) + F[-1:, :, :3] * a; q = F[-k:, :, 3:]; e = F[-1:, :, 3:]; s_ = np.sign((q * e).sum(-1, keepdims=True)); q = q * s_ * (1 - a) + e * a; F[-k:, :, 3:] = q / np.linalg.norm(q, axis=-1, keepdims=True)
    for f in range(1, len(F)): s_ = np.sign((F[f, :, 3:] * F[f - 1, :, 3:]).sum(-1, keepdims=True)); F[f, :, 3:] *= np.where(s_ == 0, 1, s_)
    return dict(iz=F, C=C, m=m, sabit=sabit, olay=[(round(q[0] * hz / 20, 2),) + tuple(q[1:]) for q in olayla(olay, len(F) / hz, 22)], SC=SC, SR=SR, SG=SG0, hz=hz)
def telafi(R, yuk, zem0=0.):
    """yuk(x, z): yerel eksende, oyunun göreceği zemin (yapı tabanına göre). Oyun her parçaya dy = kıs(yuk - zem0, -45, 4) ekler (düşme payıyla orantılı); izin düşey bileşeni önceden buna göre ölçeklenir ki sonuç benzetimle aynı çıksın"""
    F = R['iz'].copy(); C = R['C']; son = F[-1]; k = 0
    for p in range(F.shape[1]):
        if R['sabit'][p]: continue
        dy = float(np.clip(yuk(C[p, 0] + son[p, 0], C[p, 2] + son[p, 2]) - zem0, -45, 4)); sy = son[p, 1]; h = sy - dy
        if abs(dy) < .05: continue
        if sy < -.3 and h < -.6: F[:, p, 1] *= h / sy  # düşen parça: ölçekle
        else: F[:, p, 1] -= dy * np.linspace(0, 1, len(F)); k += 1  # yerinden az oynayan: oyun payı zamana yayar
    return dict(R, iz=F, telafi=k)
# ==================================================================== zincir
@nb.njit(cache=True, fastmath=True)
def _zincir(X, E, sbt, L, su, H, hx, hz, ad, n, dt, it, g, vrc):
    """konum tabanlı ip: X düğümler, E önceki yerleri, sbt: sabit uçlar, L: bakla adımı. su altında ağır direnç; kayada ve dipte sürtünme"""
    N = len(X)
    for a in range(n):
        for i in range(N):
            if sbt[i]: continue
            sk = min(max((su - X[i, 1]) / .5, 0.), 1.); s = 1. - (.12 + 5.5 * sk) * dt
            for e in range(3): v = (X[i, e] - E[i, e]) * s; E[i, e] = X[i, e]; X[i, e] += v - (g * (1 - .13 * sk) * dt * dt if e == 1 else 0.)
            v = math.sqrt((X[i, 0] - E[i, 0]) ** 2 + (X[i, 1] - E[i, 1]) ** 2 + (X[i, 2] - E[i, 2]) ** 2) / dt
            if v > vrc:
                for e in range(3): E[i, e] = X[i, e] - (X[i, e] - E[i, e]) * vrc / v
        for q in range(it):
            for i0 in range(N - 1):
                i = i0 if q % 2 == 0 else N - 2 - i0; dx = X[i + 1, 0] - X[i, 0]; dy = X[i + 1, 1] - X[i, 1]; dz = X[i + 1, 2] - X[i, 2]; d = math.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                if d <= L: continue
                w0 = 0. if sbt[i] else 1.; w1 = 0. if sbt[i + 1] else 1.; w = w0 + w1
                if w == 0: continue
                k = (d - L) / d / w; X[i, 0] += dx * k * w0; X[i, 1] += dy * k * w0; X[i, 2] += dz * k * w0; X[i + 1, 0] -= dx * k * w1; X[i + 1, 1] -= dy * k * w1; X[i + 1, 2] -= dz * k * w1
            if q % 4 == 3 or q == it - 1:
                for i in range(N):
                    if sbt[i]: continue
                    h, gx, gz = _yer(H, hx, hz, ad, X[i, 0], X[i, 2]); d = h + .35 - X[i, 1]
                    if d > 0:
                        ny = 1 / math.sqrt(1 + gx * gx + gz * gz); d *= ny; X[i, 0] -= gx * ny * d; X[i, 1] += ny * d; X[i, 2] -= gz * ny * d
                        for e in range(3): E[i, e] = X[i, e] - (X[i, e] - E[i, e]) * .72
def zincir(P0, kopuk, A, su=0., sure=7., hz=20, tohum=1):
    """P0 (N,3): asılı duruş (dünya). kopuk: 0 baştaki uç, 1 sondaki uç boşalır. A: Arazi -> (kare, N, 3), bakla adımı"""
    X = P0.copy(); E = P0.copy(); N = len(X); L = float(np.linalg.norm(np.diff(P0, axis=0), axis=1).mean()); sbt = np.zeros(N, np.bool_); sbt[-1 if kopuk == 0 else 0] = True; r = np.random.default_rng(tohum); s = np.linspace(1, 0, N) if kopuk == 0 else np.linspace(0, 1, N); n = 10; dt = 1 / hz / n; E[:, 2] += np.sin(np.arange(N) * .21 + tohum) * .9 * dt * s; K = [X.copy()]  # kopan uç yana savrulsun
    for t in range(int(sure * hz)): _zincir(X, E, sbt, L, su, A.H, A.x0, A.z0, A.ad, n, dt, 48, 9.81, 36.); K.append(X.copy())
    return np.array(K), L
def dorde(a, b):  # a yönünü b yönüne çeviren en kısa dönüş (x, y, z, w)
    a = a / np.linalg.norm(a, axis=-1, keepdims=True); b = b / np.linalg.norm(b, axis=-1, keepdims=True); q = np.concatenate([np.cross(a, b), 1 + (a * b).sum(-1, keepdims=True)], -1); return q / np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), 1e-9)
