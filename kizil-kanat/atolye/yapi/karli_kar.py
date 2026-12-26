"""Yapıların üstündeki kar: her türün en ince modelinden (veri/yapi_<tür>.kkv) kar kürtünleri çıkarır -> veri/yapi_kar.kkv (bütün türler tek dosyada; yalnız karlı haritada iner, js/16-yapi.js modele ekler).
Yol: tepeden ışın ızgarası -> yukarı bakan yüzeyler -> bağlı parçalar -> eğime ve kenara uzaklığa göre kalınlık (yuvarlak kenar) -> saçaktan taşan dudak ve kıvrılan etek -> sadeleştirme. Saçaklara buz sarkıtları. Duvar diplerine rüzgâr yığını.
Köşe biçimi modelinkiyle aynı (aP aN aT aK), anlamları: katman 10 kar, 11 buz | aT = (kalınlık m: kar erirken köşe bu kadar iner, öbek no 0-1: öbek öbek kayar) | aK.y yokuş aşağı yönü (0-255 = 0-2pi, yerel x'ten z'ye), aK.z eğim (0-255 = 0-1,5) | aN.z gök açıklığı
Çalıştır: $PY karli_kar.py [tür ...]   (tür verilmezse hepsi; tür verilirse ötekiler eski dosyadan korunur)"""
import os, sys, math, json, numpy as np
BU = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BU)); VERI = KOK + '/veri/'; sys.path.insert(0, KOK + '/atolye'); sys.path.insert(0, BU)
import kkv; from kit import Isin, aciklik, sekiz; from scipy import ndimage as nd; from scipy.spatial import cKDTree
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def gur(x, z, s=0): return (np.sin(x * 1.37 + z * .83 + s * 2.1) + np.sin(-x * .73 + z * 1.13 + s * 4.7 + 1.3) + np.sin(x * .59 + z * 1.71 + s * 1.9 + 4.1) + np.sin(x * 2.9 - z * 2.3 + s)) / 4
# tür -> kalınlık (m), ızgara (m), üçgen hedefi [yakın, orta], sarkıt yoğunluğu, dip yığını (m; 0 yok), özel
TUR = dict(
    man_merdiven=dict(k=.24, g=.45, u=(900, 200), b=0., enaz=1.4, kaymis=0), man_nef=dict(k=.62, g=.25, u=(3000, 520), b=1.), can_kulesi=dict(k=.42, g=.18, u=(520, 90), b=1.), man_revak=dict(k=.55, g=.22, u=(420, 70), b=1.), man_hucre=dict(k=.62, g=.25, u=(1500, 240), b=1.2), man_hucre2=dict(k=.55, g=.22, u=(620, 110), b=1.2), man_kaya1=dict(k=.62, g=.2, u=(420, 70), b=1.4), man_kaya2=dict(k=.55, g=.2, u=(460, 80), b=1.3), man_galeri=dict(k=.42, g=.22, u=(300, 50), b=1.2), man_galeri_m=dict(k=.38, g=.22, u=(320, 54), b=1.2), man_teras=dict(k=.42, g=.22, u=(620, 100), b=.6), man_temel=dict(k=.45, g=.22, u=(260, 40), b=.8), tas_kopru=dict(k=.42, g=.24, u=(560, 90), b=1.), tas_ayak=dict(k=.4, g=.2, u=(200, 30), b=.5), kar_seti=dict(k=.2, g=.22, u=(620, 110), b=0., ozel='set'),
    sur_y=dict(k=.45, g=.22, u=(620, 100), b=.8, dip=1.2), sur=dict(k=.45, g=.22, u=(620, 100), b=.8, dip=1.2), sur_k=dict(k=.45, g=.22, u=(360, 60), b=.8, dip=1.2), kapi=dict(k=.45, g=.25, u=(1200, 200), b=.8, dip=.8), kule_k1=dict(k=.42, g=.22, u=(420, 70), b=.8, dip=1.1), kule_k2=dict(k=.42, g=.22, u=(480, 80), b=.8, dip=1.1), kule_k3=dict(k=.42, g=.22, u=(520, 90), b=.8, dip=1.2), kule_y1=dict(k=.42, g=.2, u=(420, 70), b=.8, dip=1.), kule_y2=dict(k=.42, g=.2, u=(460, 80), b=.8, dip=1.1), kule_y3=dict(k=.42, g=.22, u=(520, 90), b=.8, dip=1.2),
    gozcu=dict(k=.40, g=.2, u=(420, 70), b=1., dip=.5), cadir1=dict(k=.22, g=.18, u=(420, 70), b=0., dip=.55), cadir2=dict(k=.20, g=.16, u=(260, 44), b=0., dip=.45), yigin=dict(k=.28, g=.12, u=(260, 40), b=0., dip=.4), kuyu=dict(k=.28, g=.12, u=(200, 34), b=.8, dip=.35), ahir=dict(k=.5, g=.2, u=(520, 80), b=1., dip=.7), odun=dict(k=.28, g=.12, u=(200, 34), b=0., dip=.35), teras=dict(k=.42, g=.3, u=(300, 50), b=.6), merdiven=dict(k=.22, g=.2, u=(200, 40), b=.4), salon=dict(k=.6, g=.25, u=(1400, 240), b=1.), korkuluk=dict(k=.3, g=.15, u=(160, 30), b=.5), sandik=dict(k=.24, g=.12, u=(260, 40), b=0., dip=.3))
def oku(ad, kl=None):
    for k in ([kl] if kl else []) + [VERI]:
        f = f'{k}yapi_{ad}.kkv'
        if os.path.exists(f): return kkv.oku(f)
    raise FileNotFoundError(ad)
def tabaka(ad, d, A, r):
    """-> P, T, üst köşelerin alanı: kar yüzeyi (üst + etek), köşe başına destek kotu, w, yokuş"""
    p = d['p0']; P = p[:, :3] / 256.; W = p[:, 3].astype(int) & 0xffff; T = d['i0'].reshape(-1, 3).astype(int); G = (W[T[:, 0]] >> 8) & 7; kat = d['k0'][T[:, 0], 0]; m = ~np.isin(G, (3, 4, 5)); m &= ~((kat == 8) & (d['k0'][T[:, 0], 1] > 0)); m &= d['k0'][T[:, 0], 3] != 252; T = T[m]; TR = P[T]; fn = np.cross(TR[:, 1] - TR[:, 0], TR[:, 2] - TR[:, 0]); al = np.linalg.norm(fn, axis=1); ok = al > 1e-8; T, TR, fn = T[ok], TR[ok], fn[ok] / al[ok][:, None]; w3 = W[T[:, 0]]; sc = Isin(TR)
    g = A['g']; x0, x1, z0, z1 = P[:, 0].min() - 1.2, P[:, 0].max() + 1.2, P[:, 2].min() - 1.2, P[:, 2].max() + 1.2; X = np.arange(x0, x1, g) + g * .5; Z = np.arange(z0, z1, g) + g * .5; nx, nz = len(X), len(Z); XX, ZZ = np.meshgrid(X, Z, indexing='ij'); O = np.stack([XX.ravel(), np.full(nx * nz, 90.), ZZ.ravel()], 1); D = np.tile([0, -1., 0], (len(O), 1)); u = sc.uz(O, D).reshape(nx, nz); pi = sc.sc.run(O.astype('f4'), D.astype('f4'), query='INTERSECT').reshape(nx, nz); vur = (u < 1e3) & (pi >= 0); H = np.where(vur, 90 - u, -99.); pi = np.where(vur, pi, 0); ny = np.where(vur, np.abs(fn[pi, 1]), 0.); nr = fn[pi] * np.sign(fn[pi, 1])[..., None]; wc = w3[pi]
    pay = A.get('egim', (.50, .80)); sf = ss(pay[0], pay[1], ny); yer = H > (d['bilgi']['y0'] if A.get('ozel') else max(d['bilgi']['y0'] + .3, -8.)); mask = vur & (sf > .03) & yer
    if A.get('kaymis', 1):  # dik çatılarda birkaç dilim çoktan kaymış: çatlaktan saçağa kadar kaplama açıkta
        dy_ = np.round(np.arctan2(nr[..., 2], nr[..., 0]) / (math.pi / 4)).astype(int) % 8; dk = mask & (ny < .84) & (ny > .3); c = -XX * np.sin(dy_ * math.pi / 4) + ZZ * np.cos(dy_ * math.pi / 4); oi = dy_ * 91 + np.floor(c / 4.6 + .35 * gur(XX * .3, ZZ * .3, 8)).astype(int) * 17; h1 = (np.sin(oi * 78.233) * 43758.5453) % 1
        for o in np.unique(oi[dk]):
            m = dk & (oi == o)
            if h1[m][0] < .13 and m.sum() * g * g > 14.: y0_, y1_ = H[m].min(), H[m].max(); mask &= ~(m & (H < y0_ + (y1_ - y0_) * (.30 + 2.6 * h1[m][0]) + .35 * gur(XX * 1.9, ZZ * 1.9, 4)))
    tan = np.sqrt(np.maximum(1 - ny ** 2, 0)) / np.maximum(ny, .2)
    # bağlı parçalar: komşu hücrelerle kot farkı eğimle uyumlu olmalı
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    no = np.arange(nx * nz).reshape(nx, nz); E = []
    for a, b in (((slice(None, -1), slice(None)), (slice(1, None), slice(None))), ((slice(None), slice(None, -1)), (slice(None), slice(1, None)))): dh = np.abs(H[a] - H[b]); c = mask[a] & mask[b] & (dh < np.maximum(tan[a], tan[b]) * g * 1.25 + .16); E.append(np.stack([no[a][c], no[b][c]], 1))
    E = np.concatenate(E); _, L = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (nx * nz,) * 2), directed=False); L = np.where(mask, L.reshape(nx, nz), -1); et, say = np.unique(L[L >= 0], return_counts=True); PV, PT, PS, PW, PY, PN, SR = [], [], [], [], [], [], []; b0 = 0
    for l in et[say * g * g > A.get('enaz', .7)]:
        i, j = np.where(L == l); a0, a1, c0, c1 = max(i.min() - 3, 0), min(i.max() + 4, nx), max(j.min() - 3, 0), min(j.max() + 4, nz); s = (slice(a0, a1), slice(c0, c1)); M = L[s] == l
        if (nd.distance_transform_edt(np.pad(M, 1)) * g).max() < g * 1.4 and M.sum() * g * g < 4: continue
        Hs, sfs = H[s], sf[s]; ek = nd.distance_transform_edt(~M, return_distances=False, return_indices=True); hx = Hs[ek[0], ek[1]]; nn = nr[s][ek[0], ek[1]]; dx = (np.arange(M.shape[0])[:, None] - ek[0]) * g; dz = (np.arange(M.shape[1])[None] - ek[1]) * g; sup = hx - (nn[..., 0] * dx + nn[..., 2] * dz) / np.maximum(nn[..., 1], .35)  # düzlem boyunca uzatılmış destek
        cev = nd.binary_dilation(M, iterations=1) & ~M; asagi = cev & (Hs < sup - .35); E1 = M | asagi  # saçaktan bir hücre taşan dudak
        dis_ = ~E1 & (Hs < sup - .25); serbest = nd.distance_transform_edt(np.pad(~dis_, 1, constant_values=False))[1:-1, 1:-1] * g - g * .45; duvar = nd.distance_transform_edt(~(~E1 & ~dis_)) * g; R = A.get('yar', .52); q = np.clip(serbest / R, 0, 1); r_ = np.sqrt(np.maximum(1 - (1 - q) ** 2, 0)); xw, zw = X[a0:a1][:, None], Z[c0:c1][None]; kn = A['k'] * (.82 + .30 * gur(xw * .55, zw * .55, 3) + .10 * gur(xw * 1.6, zw * 1.6, 5)) * nd.uniform_filter(sfs[ek[0], ek[1]], 3); kn = kn * (.22 + .78 * r_) * (1 + .55 * np.exp(-duvar / .5)); kn = np.maximum(kn, .05); ust = nd.gaussian_filter(sup, .6) * .5 + sup * .5 + kn; dudak = np.where(asagi, .10 + .55 * kn, .03)
        no2 = np.full(M.shape, -1); no2[E1] = np.arange(E1.sum()); a, b, c, e = no2[:-1, :-1], no2[1:, :-1], no2[1:, 1:], no2[:-1, 1:]; dolu = (a >= 0) & (b >= 0) & (c >= 0) & (e >= 0); K4 = lambda Q: np.stack([Q[:-1, :-1], Q[1:, :-1], Q[1:, 1:], Q[:-1, 1:]]); tn_ = np.sqrt(np.maximum(1 - nn[..., 1] ** 2, 0)) / np.maximum(nn[..., 1], .35); dolu &= np.ptp(K4(sup), 0) < K4(tn_).max(0) * g * 1.8 + .30  # aynı parçada yan yana ama kotları kopuk hücreler (kalkanın üstü ile dibindeki silme) bağlanmaz
        F = np.concatenate([np.stack([a[dolu], e[dolu], c[dolu]], 1), np.stack([a[dolu], c[dolu], b[dolu]], 1)]); ii, jj = np.where(E1)
        V = np.stack([X[a0 + ii], ust[E1], Z[c0 + jj]], 1)
        if not len(F): continue
        S_ = sup[E1]; dd = dudak[E1]; wv = wc[s][ek[0], ek[1]][E1]; nv = nn[E1]; kt = {}
        for t in F:
            for x, y in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])): kt[(x, y)] = 1
        ke = np.array([(x, y) for x, y in kt if (y, x) not in kt]);  # kenar kenarları
        if len(ke):
            kv = np.unique(ke); ic = np.zeros((len(V), 2)); t_ = V[ke[:, 1]] - V[ke[:, 0]]; nk = np.stack([-t_[:, 2], t_[:, 0]], 1); nk /= np.linalg.norm(nk, axis=1)[:, None] + 1e-9; orta = V[F].mean(1); np.add.at(ic, ke[:, 0], nk); np.add.at(ic, ke[:, 1], nk); ic /= np.linalg.norm(ic, axis=1)[:, None] + 1e-9; tr = cKDTree(orta[:, [0, 2]]); f_ = tr.query(V[kv][:, [0, 2]] + ic[kv] * g * .3)[0] < tr.query(V[kv][:, [0, 2]] - ic[kv] * g * .3)[0]; ic[kv] *= np.where(f_, 1, -1)[:, None]  # içeri yön
            yn = np.full(len(V), -1); yn[kv] = len(V) + np.arange(len(kv)); yn2 = np.full(len(V), -1); yn2[kv] = len(V) + len(kv) + np.arange(len(kv)); V1 = np.stack([V[kv, 0] + ic[kv, 0] * g * .12, S_[kv] - dd[kv], V[kv, 2] + ic[kv, 1] * g * .12], 1); ad_ = g * 1.35; V2 = np.stack([V[kv, 0] + ic[kv, 0] * ad_, S_[kv] - .06 - (nv[kv, 0] * ic[kv, 0] + nv[kv, 2] * ic[kv, 1]) * ad_ / np.maximum(nv[kv, 1], .35), V[kv, 2] + ic[kv, 1] * ad_], 1)
            x, y = ke[:, 0], ke[:, 1]; F = np.concatenate([F, np.stack([y, x, yn[x]], 1), np.stack([y, yn[x], yn[y]], 1), np.stack([yn[y], yn[x], yn2[x]], 1), np.stack([yn[y], yn2[x], yn2[y]], 1)]); SR.append(np.concatenate([V1, dd[kv][:, None], wv[kv][:, None], ic[kv]], 1)[asagi[E1][kv]]) if asagi.any() else None
            V = np.concatenate([V, V1, V2]); S_ = np.concatenate([S_, S_[kv], V2[:, 1] + .06]); wv = np.concatenate([wv, wv[kv], wv[kv]]); nv = np.concatenate([nv, nv[kv], nv[kv]])
        PV.append(V); PT.append(F + b0); PS.append(S_); PW.append(wv); PN.append(nv); b0 += len(V)
    if not PV: return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros(0), np.zeros(0, int), np.zeros((0, 3)), np.zeros((0, 7)), sc, TR
    return np.concatenate(PV), np.concatenate(PT), np.concatenate(PS), np.concatenate(PW), np.concatenate(PN), (np.concatenate(SR) if SR else np.zeros((0, 7))), sc, TR
def koni_sec(SR, A, r):  # saçak noktalarından sarkıtlar: öbek öbek, birkaçı uzun
    if not len(SR) or not A['b']: return np.zeros((0, 6))
    n = len(SR); y = gur(SR[:, 0] * 1.1, SR[:, 2] * 1.1, 9) * .5 + .5; olas = A['b'] * (.10 + .75 * y ** 2) * (A['g'] / .22); m = r.random(n) < olas; S = SR[m]; k = len(S); L = (.16 + .30 * r.random(k) + .85 * r.random(k) ** 4) * (.55 + .9 * y[m]) * min(1., A['k'] / .4); j = A['g'] * .45; return np.stack([S[:, 0] + r.uniform(-j, j, k) * np.abs(S[:, 6]), S[:, 1] + .05, S[:, 2] + r.uniform(-j, j, k) * np.abs(S[:, 5]), L, .028 + .055 * L * r.uniform(.8, 1.3, k), S[:, 4]], 1)
def dip_yigini(d, h0, r, kaba=False):  # duvar dibinde rüzgâr yığını: çarpışma kutularının dibinden dışa; dış kenarı toprağın altında
    V, F, S, b = [], [], [], 0; C = [q for q in d['bilgi'].get('carp', []) if q['y0'] <= .2 and q['y1'] > 1.2 and not q.get('g')]
    for q in C:
        if q['t'] in 'sk': n = 11 if kaba else 22; A = np.linspace(0, 2 * math.pi, n + 1); K = np.stack([q['x'] + np.cos(A) * q['r'], q['z'] + np.sin(A) * q['r']], 1); N = np.stack([np.cos(A), np.sin(A)], 1)
        else:
            a = q.get('a', 0); ca, sa = math.cos(a), math.sin(a); hx, hz = q['hx'], q['hz']; K, N = [], []
            for x0, z0, x1, z1, nx, nz in ((hx, -hz, hx, hz, 1, 0), (hx, hz, -hx, hz, 0, 1), (-hx, hz, -hx, -hz, -1, 0), (-hx, -hz, hx, -hz, 0, -1)):
                m = max(1, int(round(math.hypot(x1 - x0, z1 - z0) / (4. if kaba else 1.7))))
                for t in range(m): f = t / m; K.append((x0 + (x1 - x0) * f, z0 + (z1 - z0) * f)); k = .0 if t else 1.; pn = {(1, 0): (0, -1), (0, 1): (1, 0), (-1, 0): (0, 1), (0, -1): (-1, 0)}[(nx, nz)]; v = np.array([nx + pn[0] * k, nz + pn[1] * k], float); N.append(v / np.linalg.norm(v))
            K.append(K[0]); N.append(N[0]); K, N = np.array(K), np.array(N); R2 = np.array([[ca, -sa], [sa, ca]]); K = K @ R2.T + [q['x'], q['z']]; N = N @ R2.T
        kopru = np.clip(.62 + .45 * gur(K[:, 0] * .5, K[:, 1] * .5, 4) + .30 * (N @ np.array([.7, .7])), .22, 1.5) * h0; gen = 1.3 + 1.7 * kopru / max(h0, .1); L = [(-.25, 1.02, 0.), (.02, 1., .0), (.28, .62, 0), (.62, .22, -.10), (1., 0., -.45)]; L = [L[0], L[2], L[4]] if kaba else L
        P = np.concatenate([np.stack([K[:, 0] + N[:, 0] * gen * e, kopru * y + dy, K[:, 1] + N[:, 1] * gen * e], 1) for e, y, dy in L]); n = len(K); f = []
        for a in range(len(L) - 1):
            for i in range(n - 1): p, s_ = a * n + i, (a + 1) * n + i; f += [(p, p + 1, s_ + 1), (p, s_ + 1, s_)]
        V.append(P); F.append(np.array(f) + b); S.append(np.minimum(P[:, 1] - .02, -.5 * np.ones(len(P)))); b += len(P)
    if not V: return None
    V, F, S = np.concatenate(V), np.concatenate(F), np.concatenate(S); t = V[F]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); F = np.where(n[:, 1:2] < 0, F[:, [0, 2, 1]], F); return V, F, S
def set_yigini(r, kaba=False):
    """kar_seti: önde kazıkların dibini örten düzensiz kürtün, arkada kesilmiş kar bloklarından üç sıra örülü siper"""
    X = np.linspace(-6., 6., 7 if kaba else 19); Z = np.array([-3., -1.2, -.2, .5, 1.3, 2.9] if kaba else [-3., -2.2, -1.5, -.9, -.45, 0., .5, 1.3, 2., 2.9]); f = np.interp(Z, [-3., -2.2, -1.2, -.5, .1, .5, 1.3, 2., 2.9], [-.5, .02, .52, .86, .92, .7, .34, .12, -.5]); XX, ZZ = np.meshgrid(X, Z, indexing='ij'); kn = np.exp(-((ZZ + .4) / 1.6) ** 2); H = f[None] * (1 + .55 * gur(XX * .62, ZZ * .25, 7)) + .22 * gur(XX * 1.3, ZZ * 1.5, 2) * kn; H[:, [0, -1]] = -.5; ZZ = ZZ + .35 * gur(XX * .5, ZZ * 0, 5) * (ZZ < -.6); V = np.stack([XX.ravel(), H.ravel(), ZZ.ravel()], 1); nx, nz = XX.shape; i = np.arange(nx * nz).reshape(nx, nz); a, b, c, e = i[:-1, :-1].ravel(), i[1:, :-1].ravel(), i[1:, 1:].ravel(), i[:-1, 1:].ravel(); F = [np.concatenate([np.stack([a, e, c], 1), np.stack([a, c, b], 1)])]; V = [V]; n = nx * nz
    for s in range(1 if kaba else 3):
        x = -6. - .45 * (s % 2) * (not kaba)
        while x < 5.7:
            L = 12. if kaba else min(r.uniform(.95, 1.45), 6.05 - x); h0, h1 = (0., 1.42) if kaba else (s * .47 - .06, (s + 1) * .47 - (r.uniform(.0, .20) if s == 2 else .02)); z0, z1 = .50 + (0 if kaba else r.uniform(-.05, .05)) + .03 * s, 1.22 - .03 * s + (0 if kaba else r.uniform(-.06, .06)); g = 0 if kaba else .035; x0, x1 = max(x, -6.) + g, x + L - g; x += L
            if s == 2 and r.random() < .12: continue  # sökülmüş blok
            q = np.array([[x0, h0, z0], [x1, h0, z0], [x1, h1, z0], [x0, h1, z0], [x0, h0, z1], [x1, h0, z1], [x1, h1, z1], [x0, h1, z1]]); V.append(q); F.append(np.array([[0, 3, 2], [0, 2, 1], [4, 5, 6], [4, 6, 7], [3, 7, 6], [3, 6, 2], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]]) + n); n += 8
    V = np.concatenate(V); return V, np.concatenate(F), np.full(len(V), -.5)
def sade(V, F, hed, agg, tr, sap, enk=0.):
    """bağlı parça parça sadeleştirme: üçgen payı alana göre; ince şeritlerin (kalkan harpuştası, silme) içbükey kenarı kapanıp boşlukta levha oluşmasın diye her sonuç eski yüzeyle karşılaştırılır, sapan parça daha az sadeleştirilir"""
    import fast_simplification as fs; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n, L = connected_components(coo_matrix((np.ones(3 * len(F)), (F.ravel(), F[:, [1, 2, 0]].ravel())), (len(V),) * 2), directed=False); lf = L[F[:, 0]]; al = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); say = np.bincount(lf, minlength=n); pay = np.bincount(lf, al, n) ** .8; pay = pay / pay.sum() * hed; OV, OF, b = [], [], 0
    for l in np.where(say > 0)[0]:
        if al[lf == l].sum() / 2 < enk: continue  # uzakta görünmeyen küçük parça
        f = F[lf == l]; u, i = np.unique(f, return_inverse=True); v, f = V[u], i.reshape(-1, 3); h = max(pay[l], 14 if hed > 260 else 8)
        for _ in range(9):
            if h >= len(f) * .9: v2, f2 = v, f; break
            v2, f2 = fs.simplify(v.astype('f4'), f.astype('i4'), target_reduction=float(np.clip(1 - h / len(f), 0, .997)), agg=agg); v2, f2 = np.asarray(v2, float), np.asarray(f2)
            if not len(f2): h = h * 1.5 + 4; continue
            q = v2[f2]; o = np.concatenate([q.mean(1), (q[:, 0] + q[:, 1]) / 2, (q[:, 1] + q[:, 2]) / 2, (q[:, 0] + q[:, 2]) / 2]); 
            if tr.query(o)[0].max() < sap: break
            h = h * 1.5 + 4
        OV.append(v2); OF.append(f2 + b); b += len(v2)
    return np.concatenate(OV), np.concatenate(OF)
def kapla(ad, d, A):
    r = np.random.default_rng(sum(map(ord, ad))); t = tabaka(ad, d, A, r); cik = {}
    V, F, S, W, N, SR, sc, TR = t; ek = []
    if A.get('dip'): ek = [(dip_yigini(d, A['dip'], r), dip_yigini(d, A['dip'], r, True))]; ek = ek if ek[0][0] else []
    if A.get('ozel') == 'set': ek.append((set_yigini(r), set_yigini(r, True)))
    if not len(F) and not ek: return None
    B = koni_sec(SR, A, r); alan = float(np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1).sum() / 2); top = cKDTree(V) if len(V) else None; tn = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(tn, F[:, k], fn) for k in range(3)]; tn /= np.linalg.norm(tn, axis=1)[:, None] + 1e-12
    say = []
    for l in (0, 1):
        hed = A['u'][l]; v, f = V.astype('f4'), F.astype('i4'); KP, KN, KT, KK_, I, o = [], [], [], [], [], 0
        if len(f):
            if len(f) > hed: v, f = sade(V, F, hed, 5. if l == 0 else 6., top, .62 if l == 0 else 1.2, 0. if l == 0 else 1.6)
            v, f = np.asarray(v, float), np.asarray(f); _, i = top.query(v); n = np.zeros_like(v); q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); al = np.linalg.norm(q, axis=1); f, q = f[al > 1e-6], q[al > 1e-6]; [np.add.at(n, f[:, k], q) for k in range(3)]; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; n = n * .45 + tn[i] * .55; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; sup = S[i] + (v[:, 1] - V[i, 1]) * 0
            c = v[f].mean(1); _, ci = top.query(c); fw = W[ci]; ob = 3.4; oi = np.floor(c[:, 0] / ob + .35 * gur(c[:, 2] * .9, c[:, 0] * .4, 1)).astype(int) * 57 + np.floor(c[:, 2] / ob + .35 * gur(c[:, 0] * .9, c[:, 2] * .4, 2)).astype(int) * 131 + np.round(c[:, 1] / 7).astype(int) * 17; oh = (np.sin(oi * 12.9898) * 43758.5453) % 1; oh = np.round(oh * 250).astype(int)
            yon = N[i]; aci = (np.arctan2(yon[:, 2], yon[:, 0]) / (2 * math.pi)) % 1; eg = np.hypot(yon[:, 0], yon[:, 2]) / np.maximum(yon[:, 1], .3); ao = aciklik(sc, v, n, R=5., ornek=64, ofs=.12)
            kal = np.clip(v[:, 1] - sup + .05, -3, 7.9); al_ = np.stack([f.ravel(), np.repeat(fw, 3), np.repeat(oh, 3)], 1); uq, ters = np.unique(al_, axis=0, return_inverse=True); j = uq[:, 0]; oc = np.clip(np.round(sekiz(n[j]) * 127) + 128, 0, 255)
            KP = [np.concatenate([np.round(v[j] * 256), uq[:, 1:2]], 1)]; KN = [np.stack([oc[:, 0], oc[:, 1], np.round(ao[j] * 255), np.full(len(j), 127)], 1)]; KT = [np.stack([np.round(kal[j] * 4096), uq[:, 2] * 16], 1)]; KK_ = [np.stack([np.full(len(j), 10), np.round(aci[j] * 255), np.clip(np.round(eg[j] * 170), 0, 255), np.full(len(j), 235)], 1)]; I = [ters.reshape(-1, 3)]; o = len(j)
        for q in ek:  # dip yığınları: sabit (0. parça), erimez gibi kalın
            v2, f2, s2 = q[l]; n2 = np.zeros_like(v2); t2 = np.cross(v2[f2[:, 1]] - v2[f2[:, 0]], v2[f2[:, 2]] - v2[f2[:, 0]]); [np.add.at(n2, f2[:, k], t2) for k in range(3)]; n2 /= np.linalg.norm(n2, axis=1)[:, None] + 1e-12; oc = np.clip(np.round(sekiz(n2) * 127) + 128, 0, 255); m = len(v2); ao2 = np.clip(aciklik(sc, v2 + [0, .15, 0], n2, R=6., ornek=48, ofs=.2), .25, 1)
            KP.append(np.concatenate([np.round(v2 * 256), np.zeros((m, 1))], 1)); KN.append(np.stack([oc[:, 0], oc[:, 1], np.round(ao2 * 255), np.full(m, 127)], 1)); KT.append(np.stack([np.round(np.clip((v2[:, 1] - s2), 0, 7.9) * 4096), np.full(m, 4095)], 1)); KK_.append(np.stack([np.full(m, 10), np.zeros(m), np.zeros(m), np.full(m, 0)], 1)); I.append(f2 + o); o += m
        bz = B if l == 0 else B[B[:, 3] > .62] if len(B) else B; ns = 4 if l == 0 else 3
        for x, y, z, L, R, w in bz:
            iri = l == 0 and L > .62; ns = 4 if iri else 3; a = np.arange(ns) * 2 * math.pi / ns + x * 7; e = np.stack([np.cos(a), np.zeros(ns), np.sin(a)], 1); v3 = np.concatenate([[[x, y, z]] + e * R, [[x, y - L * .45, z]] + e * R * .62, [[x + .02 * L, y - L, z]]]) if iri else np.concatenate([[[x, y, z]] + e * R * 1.25, [[x, y - L, z]]]); f3 = []
            hal = 2 if iri else 1
            for b in range(hal - 1): f3 += [q for k in range(ns) for q in ((k, (k + 1) % ns, ns + k), ((k + 1) % ns, ns + (k + 1) % ns, ns + k))]
            f3 += [((hal - 1) * ns + k, (hal - 1) * ns + (k + 1) % ns, hal * ns) for k in range(ns)]; f3 = np.array(f3); n3 = np.concatenate([e] * hal + [[[0, -1, 0]]]) + [0, -.18, 0]; n3 /= np.linalg.norm(n3, axis=1)[:, None]; t3 = v3[f3]; yn = np.cross(t3[:, 1] - t3[:, 0], t3[:, 2] - t3[:, 0]); f3 = np.where(((yn * n3[f3].mean(1)).sum(1) < 0)[:, None], f3[:, [0, 2, 1]], f3); oc = np.clip(np.round(sekiz(n3) * 127) + 128, 0, 255); m = len(v3)
            KP.append(np.concatenate([np.round(v3 * 256), np.full((m, 1), w)], 1)); KN.append(np.stack([oc[:, 0], oc[:, 1], np.full(m, 225), np.full(m, 127)], 1)); KT.append(np.stack([np.round((v3[:, 1] - y) * 4096), np.full(m, int((x * 1.7 + z * 2.3) % 1 * 4000))], 1)); KK_.append(np.stack([np.full(m, 11), np.zeros(m), np.zeros(m), np.full(m, 235)], 1)); I.append(f3 + o); o += m
        KP = np.concatenate(KP); assert abs(KP[:, :3]).max() < 32700; KP[:, 3] = np.where(KP[:, 3] > 32767, KP[:, 3] - 65536, KP[:, 3]); I = np.concatenate(I); cik.update({f'p{l}': KP.astype('i2'), f'n{l}': np.concatenate(KN).astype('u1'), f't{l}': np.clip(np.concatenate(KT), -32768, 32767).astype('i2'), f'k{l}': np.concatenate(KK_).astype('u1'), f'i{l}': I.ravel().astype('u4' if o > 65535 else 'u2')}); say.append(len(I))
    print(f"{ad}: alan {alan:.0f} m2, üçgen {len(F)} -> {say}, sarkıt {len(B)}", flush=True); return cik
def yaz(turler, kl=None, cikti=VERI + 'yapi_kar.kkv'):
    D, b = {}, dict(tur=[])
    if turler and os.path.exists(cikti): e = kkv.oku(cikti); b['tur'] = [a for a in e['bilgi']['tur']]; D = {k: v for k, v in e.items() if k != 'bilgi'}
    for ad in turler or TUR:
        try: d = oku(ad, kl)
        except FileNotFoundError: print('yok:', ad); continue
        q = kapla(ad, d, TUR[ad])
        if q is None: print(ad, 'kar tutmuyor'); continue
        if ad not in b['tur']: b['tur'].append(ad)
        for a, v in q.items(): D[f'{ad}_{a}'] = v
    fark = tuple(a for a in D if a.rsplit('_', 1)[1][0] in 'pti'); kkv.yaz(cikti, b, fark=fark, **D); import gzip; print(cikti, os.path.getsize(cikti) // 1024, 'KB, gz', len(gzip.compress(open(cikti, 'rb').read(), 6)) // 1024, 'KB')
if __name__ == '__main__':
    a = sys.argv[1:]; kl = None; ck = VERI + 'yapi_kar.kkv'
    if a[:1] == ['--taslak']: kl = '/tmp/claude-0/s/783266936784/scratchpad/ej/karli/yapi/taslak/'; ck = kl + 'yapi_kar.kkv'; a = a[1:]
    yaz(a, kl, ck)
