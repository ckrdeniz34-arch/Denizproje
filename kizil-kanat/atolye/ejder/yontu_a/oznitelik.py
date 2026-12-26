"""Köşe öznitelikleri: kemik ağırlıkları, pul yönü (akis), pul boyu, deri türü. Hepsi heykeli kuran işlevlerden: gövde koordinatı (s, açı), kısmi programların uzaklıkları, eklem zincirleri."""
import numpy as np, math
from numba import njit, prange
import alan as AL, kafa as KF
from kur import V, EK, UC, KEM, bir
KI = {a: i for i, a in enumerate(KEM)}
def yst(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
OMUR = ['kafa', 'boyun6', 'boyun5', 'boyun4', 'boyun3', 'boyun2', 'boyun1', 'gogus2', 'gogus1', 'kok', 'bel', 'kalca'] + [f'kuyruk{i}' for i in range(1, 10)]

@njit(parallel=True, cache=True)
def duzle(X, F, w, tur, sabit):
    """Köşe alanını ağ üstünde yay (komşu ortalaması). X (N,K)"""
    n, K = X.shape; S = np.empty_like(X)
    for t in range(tur):
        S[:] = 0; C = np.zeros(n)
        for i in range(len(F)):
            a, b, c = F[i]; C[a] += 2; C[b] += 2; C[c] += 2
            for k in range(K): S[a, k] += X[b, k] + X[c, k]; S[b, k] += X[a, k] + X[c, k]; S[c, k] += X[a, k] + X[b, k]
        for i in prange(n):
            if C[i] > 0 and not sabit[i]:
                for k in range(K): X[i, k] += w * (S[i, k] / C[i] - X[i, k])
    return X

def omurga_agirlik(k, s):
    """s (gövde ekseni) -> omurga kemiklerinin ağırlıkları (N, 21). Her kemik kendi eklemiyle sonraki eklem arasını taşır; geçişler geniş ve yumuşak."""
    E, T, ds = k.lo[0]; zs = E[:, 1]; S = np.arange(len(E)) * ds; J = {a: float(np.interp(EK[a][2], zs, S)) for a in OMUR}
    # sınırlar: ön zincirde kemik, eklemiyle bir öndeki eklem arasında; arka zincirde bir arkadaki eklem arasında
    on = OMUR[:9]; ar = OMUR[10:]; sn = [J[a] for a in on] + [J[a] for a in ar]; dz = [0.0] + sn + [S[-1]]; W = []; kum = []
    for q, j in enumerate(sn): lp = j - dz[q]; ln = dz[q + 2] - j; lp = min(lp, 1.4 * ln); ln = min(ln, 1.4 * lp); g = .62 * (lp + ln) / 2 * 1.15; kum.append(yst(j - g, j + g, s))
    kum = [np.ones_like(s)] + kum + [np.zeros_like(s)]
    for q in range(len(kum) - 1): W.append(np.maximum(kum[q] - kum[q + 1], 0))
    W = np.stack(W, 1); return W / W.sum(1, keepdims=True)

def hesapla(k, P, N, F, sabit=None):
    n = len(P); A = k.paket(); C = AL.govde_koor(P, A, 0); s, th, R = C[:, 0], C[:, 1], C[:, 2]; E, T_, ds = k.lo[0]; z = P[:, 2]; y = P[:, 1]; x = P[:, 0]; W = np.zeros((n, len(KEM)), np.float32); sabit = np.zeros(n, bool) if sabit is None else sabit
    d0 = AL.deger(P, k.A_on, 0); d1 = AL.deger(P, k.A_on, 1); d2 = AL.deger(P, k.A_ar, 2); d0b = AL.deger(P, k.A_ar, 0)
    won = np.where((z < .2) & (z > -3.2), yst(-.16, .20, d0 - d1), 0.0); war = np.where((z > .3) & (z < 3.6), yst(-.16, .22, d0b - d2), 0.0); won[y < -1.45] = np.where(z[y < -1.45] < 0, 1, 0); war[y < -1.45] = np.where(z[y < -1.45] > 0, 1, 0)
    X = duzle(np.stack([won, war], 1), F, .6, 30, sabit); won, war = X.T
    def zincir(ad, ust, bas, son):  # ad: üç eklem adı; döner: üst kemiğe geçiş katsayısı ve alt kemik payları
        S, D, B = [EK[a + '_r'] for a in ad]; u1 = bir(D - S); u2 = bir(B - D); L1 = np.linalg.norm(D - S); L2 = np.linalg.norm(B - D); a = yst(bas, son, (P - S) @ u1)
        n1 = bir(u1 + u2); kd = yst(-.21, .21, (P - D) @ n1); return a, kd, L1, L2
    a1, kd1, _, _ = zincir(('on1', 'on2', 'on3'), 0, -.34, .26); a2, kd2, _, _ = zincir(('ar1', 'ar2', 'ar3'), 0, -.30, .40); won = won * a1; war = war * a2
    def bilek(ad3, ad2, T): S, B = EK[ad2 + '_r'], EK[ad3 + '_r']; O = EK[T + '2_r']; nn = bir(bir(B - S) + bir(O - B)); return yst(-.13, .13, (P - B) @ nn)
    kb1 = bilek('on3', 'on2', 'onp'); kb2 = bilek('ar3', 'ar2', 'arp')
    def parmak(T, up, uzu):
        G = []; g = np.zeros((n, 4)); m = np.zeros(n)
        for j in range(4):
            B = EK[f'{T}{j+1}_r']; U = UC[f'{T}{j+1}_r']; d = U - B; d = d * [1, .35, 1]; L = np.linalg.norm(d); d = d / L; q = P - B; t = q @ d; c = np.linalg.norm(q - np.clip(t, 0, L)[:, None] * d, axis=1); G.append(c); g[:, j] = yst(-.07, .09, t)
        G = np.stack(G, 1); w = np.exp(-(G / .055) ** 2 / 2) + 1e-12; w = w / w.sum(1, keepdims=True); return w * g
    pa1 = parmak('onp', 0, 0); pa2 = parmak('arp', 0, 0)
    # kanat kökü
    K = EK['kol_r']; dk = bir(EK['onkol_r'] - K); q = P - K; t = q @ dk; c = np.linalg.norm(q - t[:, None] * dk, axis=1); wk = yst(-.22, .42, t) * (1 - yst(.40, .72, c)); wk = duzle(wk[:, None].copy(), F, .6, 20, sabit)[:, 0]
    go = 1 - np.clip(won + war + wk, 0, 1); O_ = omurga_agirlik(k, s)
    for q_, a in enumerate(OMUR): W[:, KI[a]] += go * O_[:, q_]
    W[:, KI['gogus2']] += 0; W[:, KI['on1_r']] = won * (1 - kd1); W[:, KI['on2_r']] = won * kd1 * (1 - kb1); W[:, KI['on3_r']] = won * kd1 * kb1 * (1 - pa1.sum(1)); W[:, KI['ar1_r']] = war * (1 - kd2); W[:, KI['ar2_r']] = war * kd2 * (1 - kb2); W[:, KI['ar3_r']] = war * kd2 * kb2 * (1 - pa2.sum(1)); W[:, KI['kol_r']] = wk
    for j in range(4): W[:, KI[f'onp{j+1}_r']] = won * kd1 * kb1 * pa1[:, j]; W[:, KI[f'arp{j+1}_r']] = war * kd2 * kb2 * pa2[:, j]
    # çene: ağız çizgisinin altı; köşede ve arkada yumuşar
    ka = z < -5.6; my = np.where(z < -6.56, KF.agiz_y(np.clip(z, -7.95, -6.56)), 1.658 + (np.clip(z, -6.56, -5.6) + 6.56) * .10); de = np.interp(z, [-6.66, -6.58, -6.45, -6.25, -5.9], [.002, .05, .13, .17, .20]); wc = yst(-de, de, my - y) * (1 - yst(-6.27, -5.84, z)) * ka
    wc2 = duzle(wc[:, None].copy(), F, .6, 24, sabit | (z < -6.63))[:, 0]; wc = np.where(z < -6.63, wc, wc2); hv = W[:, KI['kafa']] + W[:, KI['boyun6']] + W[:, KI['boyun5']]; W[:, KI['cene']] = wc * hv
    for a in ('kafa', 'boyun6', 'boyun5'): W[:, KI[a]] *= 1 - wc
    # göz kapağı
    q = P - KF.GOZ; r = np.linalg.norm(q, axis=1); u = q @ KF.GU; g = q @ KF.BAKIS; tt = q @ KF.GT; kapak = (r < .118) & (g > .0) & (z < -6.5); wu = np.where(kapak & (u > -.004 - tt * .22), (1 - yst(.036, .080, u)) * (1 - yst(.055, .092, np.abs(tt))) * (1 - yst(.098, .116, r)), 0.0); W[:, KI['kapak_r']] = wu * W[:, KI['kafa']]; W[:, KI['kafa']] *= 1 - wu
    # ---- akış ----
    Ty = np.interp(s, np.arange(len(E)) * ds, np.gradient(E[:, 0], ds)); Tz = np.interp(s, np.arange(len(E)) * ds, np.gradient(E[:, 1], ds)); ak = np.stack([np.zeros(n), Ty, Tz], 1) * go[:, None]; ak[z < -6.1] = (0, .10, 1)
    def yon(a, b): return bir(EK[b + '_r'] - EK[a + '_r'])
    ak += (won * (1 - kd1))[:, None] * (yon('on1', 'on2') + V(0, 0, .25)) + (won * kd1 * (1 - kb1))[:, None] * yon('on2', 'on3') + (won * kd1 * kb1 * (1 - pa1.sum(1)))[:, None] * yon('on3', 'onp2') + (war * (1 - kd2))[:, None] * (yon('ar1', 'ar2') + V(0, 0, .35)) + (war * kd2 * (1 - kb2))[:, None] * yon('ar2', 'ar3') + (war * kd2 * kb2 * (1 - pa2.sum(1)))[:, None] * yon('ar3', 'arp2') + wk[:, None] * dk
    for j in range(4):
        for pa, T, w in ((pa1, 'onp', won), (pa2, 'arp', war)): ak += (w * pa[:, j])[:, None] * bir((UC[f'{T}{j+1}_r'] - EK[f'{T}{j+1}_r']) * [1, .5, 1])
    ak -= (ak * N).sum(1, keepdims=True) * N; ak = duzle(ak, F, .6, 12, np.zeros(n, bool)); ak -= (ak * N).sum(1, keepdims=True) * N; l = np.linalg.norm(ak, axis=1); yed = np.cross(N, V(1, 0, 0)); yed = yed * np.sign(yed[:, 2:3] + 1e-9); ak = np.where((l > 1e-3)[:, None], ak / np.maximum(l, 1e-9)[:, None], bir(yed))
    # ---- pul boyu ----
    a = np.degrees(th); f = lambda zz, vv: np.interp(z, zz, vv); sirt = f([-6.2, -5.2, -3.5, -2.2, -.5, 1.5, 3.0, 5, 8, 10.5], [.075, .11, .15, .19, .20, .20, .17, .14, .09, .05]); yan = f([-6.2, -5.2, -3.5, -2.2, -.5, 1.5, 3.0, 5, 8, 10.5], [.055, .085, .11, .125, .13, .13, .13, .115, .08, .045]); alt = f([-6.2, -5.2, -3.5, -2.2, -.5, 1.5, 3.0, 5, 8, 10.5], [.045, .065, .085, .10, .105, .10, .10, .10, .075, .045]); ws = 1 - yst(28, 58, a); wa = yst(112, 150, a); bo = (sirt * ws + yan * (1 - ws) * (1 - wa) + alt * wa) * go
    dis1 = yst(-.3, .8, N[:, 0]); bo += won * ((1 - kd1) * (.075 + .055 * dis1) + kd1 * (1 - kb1) * (.060 + .055 * dis1) + kd1 * kb1 * .062) + war * ((1 - kd2) * (.080 + .070 * dis1) + kd2 * (1 - kb2) * (.065 + .055 * dis1) + kd2 * kb2 * .066) + wk * .075
    def yak(c, r1, r2): return 1 - yst(r1, r2, np.linalg.norm(P - V(*c), axis=1))
    ekl = np.zeros(n)
    for c, r1, r2, g in (((.97, -1.36, -1.20), .10, .30, 1), ((.99, -1.30, -.82), .08, .24, .7), ((.94, -1.42, 1.92), .10, .30, 1), ((.97, -1.24, 1.38), .08, .24, .7), ((.90, -2.16, 2.44), .08, .22, .7), ((.92, -2.30, -1.52), .07, .20, .7), ((.80, .20, -1.38), .16, .42, 1), ((.55, -.62, -1.0), .14, .36, .8), ((.40, -.55, 1.62), .16, .40, .9)): ekl = np.maximum(ekl, g * yak(c, r1, r2))
    ay = (y < -2.72); bo = bo * (1 - ekl) + .035 * ekl
    yuz = yst(-6.02, -6.38, z) if False else 1 - yst(-6.42, -6.0, z); bf = .040 + .013 * yst(-7.35, -6.85, z); bf = bf + .014 * yst(2.1, 2.25, y) - .020 * yak(KF.GOZ, .07, .17) - .012 * (1 - yst(.02, .09, np.abs(y - my))) * (z < -6.5) - .010 * yak((.11, 1.85, -7.74), .04, .12); bo = bo * (1 - yuz) + np.clip(bf, .026, .07) * yuz
    bo = duzle(bo[:, None].copy(), F, .6, 16, np.zeros(n, bool))[:, 0]
    # ---- deri türü ----
    tip = np.zeros(n, np.int32); o = [i for i, q in enumerate(k.oi) if q[0] == AL.SKUT][0]; tb = A[9]; pp, m = k.oi[o][3], k.oi[o][2]; Wk = np.interp(s, np.arange(m) * ds, tb[pp + m:pp + 2 * m]); Kk = np.interp(s, np.arange(m) * ds, tb[pp + 2 * m:pp + 3 * m]); v = (np.pi - th) * np.maximum(R, .02) / np.maximum(Wk, 1e-3); tip[(v < 1.0) & (Wk > .03) & (Kk > 1e-3) & (d0 < .03) & (won < .35) & (war < .35)] = 1
    yum = np.zeros(n)
    for q in k.of_kiris():
        c, aa, tt_, ra, rt, rn = q; aa = bir(aa); tt_ = bir(tt_); nn = np.cross(aa, tt_); e = P - c; mm = ((e @ aa) / ra) ** 2 + ((e @ tt_) / rt) ** 2 + ((e @ nn) / rn) ** 2; yum = np.maximum(yum, 1 - mm)
    tip[(yum > .45) & (tip != 1) & (z > -5.9)] = 3; tip[(ekl > .93) & (tip == 0)] = 3
    kk = z < -5.9; ic = np.nonzero(kk)[0]; dk_ = AL.deger(P[ic], k.A_agiz, 0); dg = AL.deger(P[ic], k.A_goz, 0); agz = (dk_ < -.006) & (z[ic] < -6.15) & (y[ic] < 1.86); tip[ic[agz]] = 2; gz = ((dg < -.004) & (r[ic] < .13)) | (kapak[ic] & (r[ic] < .104)); tip[ic[gz]] = 4; bur = (dg < -.006) & (z[ic] < -7.45) & (y[ic] > 1.74); tip[ic[bur]] = 3; dudak = (np.abs(y[ic] - my[ic]) < .022) & (z[ic] < -6.6); tip[ic[dudak]] = 2; bo[tip == 2] = np.minimum(bo[tip == 2], .024); bo[tip == 4] = .016
    # en ağır dört kemik
    W = np.maximum(W, 0); W /= np.maximum(W.sum(1, keepdims=True), 1e-9); ix = np.argpartition(-W, 4, axis=1)[:, :4]; ka_ = np.take_along_axis(W, ix, 1); o = np.argsort(-ka_, 1); ix = np.take_along_axis(ix, o, 1); ka_ = np.take_along_axis(ka_, o, 1); ka_ /= ka_.sum(1, keepdims=True)
    return dict(akis=ak.astype(np.float32), boyut=bo.astype(np.float32), tip=tip, kb=ix.astype(np.int32), ka=ka_.astype(np.float32))
AYNA = np.array([KI[a[:-2] + '_l'] if a.endswith('_r') else (KI[a[:-2] + '_r'] if a.endswith('_l') else i) for i, a in enumerate(KEM)])
