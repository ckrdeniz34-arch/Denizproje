"""4. adım: UV adaları. Dikişler karın pulu kenarında, bacak içlerinde, ayak yanlarında, ağız çizgisinde; açma Blender'ın en az esneme yöntemiyle; paketleme kendi ızgara yerleştiricimizle (2048, 8 px ara).
python uv.py -> S/ejder/ag/uv.npz (köşeleri dikişte bölünmüş, parçalarla birleşmiş ağ)"""
import sys, os, time, numpy as np, scipy.sparse as sp, bpy; from ortak import *; from scipy.sparse.csgraph import connected_components, dijkstra; from scipy.spatial import cKDTree
YOG = dict(boyun=1.15, sirt=1.02, karin=.72, kuyruk1=1.15, kuyruk2=1.65, bas=1.78, cene=1.5, agiz_ust=1.1, agiz_alt=1.2, goz_r=.5, goz_l=.5, **{f'{a}{b}_{t}': y for a in ('on', 'ar') for b, y in (('', .92), ('ust', 1.1), ('taban', .62 if a == 'on' else .8), ('dort', .9)) for t in 'rl'})  # kuyruğun ucu oyun kamerasına en yakın yer
def nitelik(v, n):
    """Yontudan ağırlık ve tür: en yakın nokta."""
    from dortgen import Yuzey; g = np.load(CIK + 'ham.npz'); Y = Yuzey(g['v'], g['f'], 6); ti, bc = Y.bul(v, n); f = Y.f[ti]; W = np.zeros((len(v), len(AD)), np.float32); r = np.arange(len(v))
    for j in range(3):
        for k in range(4): np.add.at(W, (r, g['kb'][f[:, j], k]), (bc[:, j] * g['ka'][f[:, j], k]).astype(np.float32))
    W /= W.sum(1, keepdims=True); tip = g['tip'][f[r, bc.argmax(1)]]; return W, tip
def top(W, *ad): return W[:, [NO[a] for a in ad]].sum(1)
def etiketle(v, n, Q, W, tip):
    """Dörtgen başına ada adı."""
    p = v[Q].mean(1); m = bir(n[Q].sum(1)); w = W[Q].mean(1); t = lambda k: (tip[Q] == k).mean(1); x, y, z = p.T
    boy = top(w, *[f'boyun{i}' for i in range(1, 7)]); bas = top(w, 'kafa', 'kapak_r', 'kapak_l', 'goz_r', 'goz_l'); cen = top(w, 'cene', 'dil1', 'dil2'); kuy = top(w, *[f'kuyruk{i}' for i in range(1, 10)]); L = np.full(len(Q), 'sirt', dtype='U12')
    L[(z < -2.35)] = 'boyun'; L[z > 2.95] = 'kuyruk1'; L[z > 6.7] = 'kuyruk2'; kafa = (bas + cen > boy) & (z < -5.7); L[kafa] = 'bas'; L[kafa & (cen > .5)] = 'cene'
    ag = (t(2) > .5) & (z < -6.2); L[ag] = np.where(cen[ag] > .5, 'agiz_alt', 'agiz_ust')
    for s, S in ((1, 'r'), (-1, 'l')):
        c = EK[NO['goz_' + S]]; d = c - p; u = np.linalg.norm(d, axis=1); L[(u < .125) & ((m * d).sum(1) / u > .35)] = 'goz_' + S
        for a in ('on', 'ar'):
            K1, K2, K3 = [EK[NO[f'{a}{i}_{S}']] for i in (1, 2, 3)]; wl = top(w, *[f'{a}{i}_{S}' for i in (1, 2, 3)], *[f'{a}p{i}_{S}' for i in (1, 2, 3, 4)]); e = bir(K2 - K1); u = (p - K1) @ e; L[(wl > .45) & (u > (.40 if a == 'on' else .42)) & (s * x > .18)] = f'{a}_{S}'
            wa = top(w, f'{a}3_{S}', *[f'{a}p{i}_{S}' for i in (1, 2, 3, 4)]); ay = (wa > .5) & (s * x > .1) & (y < K3[1] - .10); arka4 = w[:, NO[f'{a}p4_{S}']] > .5; yon = np.where(arka4[:, None], [[0, 1., .2]], [[0, .62, -.78]]); g = (m * yon).sum(1); L[ay] = np.where(g[ay] > -.18, f'{a}ust_{S}', f'{a}taban_{S}'); L[ay & arka4] = f'{a}dort_{S}'
    kar = (t(1) >= .5) & (z > -6.25) & (z < 3.6) & (np.abs(x) < .42) & (m[:, 1] < .2) & ~ag; L[kar] = 'karin'; return L
def komsuluk(Q):
    """Dörtgen komşulukları: (i, j, a, b) ortak kenarlar."""
    k = Q.shape[1]; E = np.concatenate([np.stack([Q[:, i], Q[:, (i + 1) % k]], 1) for i in range(k)]); fi = np.tile(np.arange(len(Q)), k); s = np.sort(E, 1); an = s[:, 0].astype(np.int64) * (Q.max() + 1) + s[:, 1]; o = np.argsort(an, kind='stable'); an, s, fi = an[o], s[o], fi[o]; e = np.nonzero(an[1:] == an[:-1])[0]; return fi[e], fi[e + 1], s[e]
def duzle(L, Q, v, es_q, tur=14):
    """Çoğunluk süzgeci (kenar uzunluğu ağırlıklı) + küçük adacıkları komşuya katma."""
    i, j, ab = komsuluk(Q); l = np.linalg.norm(v[ab[:, 0]] - v[ab[:, 1]], axis=1); ad, y = np.unique(L, return_inverse=True); n = len(Q); r = np.arange(n)
    for t in range(tur):
        O = np.zeros((n, len(ad))); np.add.at(O, (i, y[j]), l); np.add.at(O, (j, y[i]), l); O[r, y] *= 1.02; O[r, y] += 1e-6; y = O.argmax(1)
    for _ in range(3):
        k = y[i] == y[j]; m, c = connected_components(sp.coo_matrix((np.ones(k.sum()), (i[k], j[k])), (n, n)), False); b = np.bincount(c)
        for q in np.argsort(b):
            ic = c == q; en = np.bincount(c[y == y[np.argmax(ic)]]).max()
            if b[q] < en: h = np.zeros(len(ad)); s = ic[i] & ~ic[j]; np.add.at(h, y[j[s]], l[s]); s = ic[j] & ~ic[i]; np.add.at(h, y[i[s]], l[s]); h[y[np.argmax(ic)]] = 0; y[ic] = h.argmax()
    return ad[y]
def kesikler(v, n, Q, L):
    """Ada sınırları + halka biçimli adaları açan en ucuz yollar. Dönüş: dikiş kenarları kümesi."""
    i, j, ab = komsuluk(Q); N = len(v); dik = {tuple(e) for e in ab[L[i] != L[j]]}; al = np.linalg.norm(v[ab[:, 0]] - v[ab[:, 1]], axis=1)
    for ad in np.unique(L):
        ic = np.nonzero(L == ad)[0]; q = Q[ic]; m = (L[i] == ad) & (L[j] == ad); E = ab[m]; l = al[m]; sm = L[i] != L[j]; sk = ab[sm & ((L[i] == ad) | (L[j] == ad))]; kume = np.unique(q)
        while True:
            # sınır döngüleri: köşeleri sınır kenarlarıyla bağla
            if not len(sk): print('  sınırsız ada', ad); break
            c = sp.coo_matrix((np.ones(len(sk)), (sk[:, 0], sk[:, 1])), (N, N)); _, et = connected_components(c, False); d = np.unique(et[np.unique(sk)])
            if len(d) <= 1: break
            o = (v[E[:, 0]] + v[E[:, 1]]) / 2; nn = bir(n[E[:, 0]] + n[E[:, 1]]); s = np.sign(o[:, 0] + 1e-9); gor = np.clip(.5 + .5 * nn[:, 1], 0, 1) + (np.abs(o[:, 0]) > 1e-5) * .15 if ad[:2] not in ('on', 'ar') else np.clip(.5 + .5 * nn[:, 0] * s, 0, 1) + .25 * np.clip(-nn[:, 2] if ad[:2] == 'on' else nn[:, 2], 0, 1); w = l * (.15 + 4 * gor ** 1.5); G = sp.coo_matrix((np.r_[w, w], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)).tocsr(); say = [(et[np.unique(sk)] == a).sum() for a in d]; a0 = d[int(np.argmin(say))]; bas = np.unique(sk[et[sk[:, 0]] == a0]); dg = np.unique(sk[et[sk[:, 0]] != a0]); D, on, _ = dijkstra(G, False, bas, True, min_only=True); h = dg[np.argmin(D[dg])]
            if not np.isfinite(D[h]): print('  bağlanamadı', ad); break
            yol = []; a = h
            while on[a] >= 0: yol.append((min(a, on[a]), max(a, on[a]))); a = on[a]
            dik.update(yol); sk = np.concatenate([sk, np.array(yol)])
        if ad == 'kuyruk2' or 'dort' in ad:  # kapalı uçlu boru: halkadan uca, alttan kesik
            nn = bir(n[E[:, 0]] + n[E[:, 1]]); o = (v[E[:, 0]] + v[E[:, 1]]) / 2; w = l * (.12 + 5 * np.clip(.5 + .5 * nn[:, 1], 0, 1) ** 1.5 + (np.abs(o[:, 0]) > 1e-5) * .1 * (ad == 'kuyruk2')); G1 = sp.coo_matrix((np.r_[l, l], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)).tocsr(); G = sp.coo_matrix((np.r_[w, w], (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), (N, N)).tocsr(); bas = np.unique(sk); D1 = dijkstra(G1, False, bas, min_only=True); D1[~np.isfinite(D1)] = -1; uc = kume[np.argmax(v[kume, 2])] if ad == 'kuyruk2' else kume[np.argmax(D1[kume])]; D, on, _ = dijkstra(G, False, bas, True, min_only=True); a = uc
            while on[a] >= 0: dik.add((min(a, on[a]), max(a, on[a]))); a = on[a]
    return dik
def ac(v, F, L_f, dik, yon=None):
    """Blender ile aç: dönüş uv (köşe-üçgen, 3, 2)."""
    from dortgen import kur_mesh; bpy.ops.wm.read_factory_settings(use_empty=True); me = kur_mesh(v, F); o = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); ev = np.zeros(len(me.edges) * 2, np.int32); me.edges.foreach_get('vertices', ev); ev = np.sort(ev.reshape(-1, 2), 1); D = np.array(sorted(dik)); k = lambda e: e[:, 0].astype(np.int64) * len(v) + e[:, 1]; s = np.isin(k(ev), k(D)); me.edges.foreach_set('use_seam', s); me.uv_layers.new(name='uv')
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.001, fill_holes=True); bpy.ops.uv.unwrap(method='MINIMUM_STRETCH', no_flip=True, iterations=60, margin=.001, fill_holes=True); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.zeros(len(me.loops) * 2, np.float32); o.data.uv_layers[0].data.foreach_get('uv', uv); return uv.reshape(-1, 3, 2).astype(float)
c2 = lambda a, b: a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]
def olcu(v, F, uv):
    """Üçgen başına tekil değerler (uv birimi / m) ve yön işareti."""
    P = v[F]; e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; X = bir(e1); N = np.cross(e1, e2); al = np.linalg.norm(N, axis=1) / 2; Y = np.cross(bir(N), X); M = np.stack([np.stack([(e1 * X).sum(1), (e2 * X).sum(1)], 1), np.stack([(e1 * Y).sum(1), (e2 * Y).sum(1)], 1)], 1); U = np.stack([uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0]], 2); J = U @ np.linalg.inv(M + np.eye(2) * 1e-12); s = np.linalg.svd(J, compute_uv=False); return s, al, np.sign(np.linalg.det(U)), J, X, Y
def eksen_yonu(ad, p):
    """Adanın gövde üzerindeki ekseni (3B), köşe başına."""
    if ad[:2] in ('on', 'ar') and '_' in ad:
        a, S = ad[:2], ad[-1]; K1, K2, K3 = [EK[NO[f'{a}{i}_{S}']] for i in (1, 2, 3)]
        if 'ust' in ad or 'taban' in ad: return np.broadcast_to(bir(np.array([0, -.35, -1.])), p.shape)
        return np.where(((p - K2) @ (bir(K2 - K1) + bir(K3 - K2)) < 0)[:, None], bir(K2 - K1), bir(K3 - K2))
    return np.broadcast_to(np.array([0, 0, 1.]), p.shape)
def adalari_kur(v, F, uv, L_f):
    """Her adayı metre ölçüsüne getirir (yoğunluk çarpanıyla) ve ekseni dik doğrultuya çevirir. Dönüş: ada listesi ve bozulma raporu."""
    s, al, isr, J, X, Y = olcu(v, F, uv); C = []; rapor = {}
    for ad in np.unique(L_f):
        m = np.nonzero(L_f == ad)[0]; e = np.concatenate([np.sort(F[m][:, [0, 1]], 1), np.sort(F[m][:, [1, 2]], 1), np.sort(F[m][:, [2, 0]], 1)])
        # aynı etiketli ama uv'de ayrı parçalar ayrı adadır
        k = np.round(uv[m].reshape(-1, 2) * 1e5).astype(np.int64); _, g = np.unique(np.concatenate([F[m].reshape(-1, 1), k], 1), axis=0, return_inverse=True); g = g.ravel().reshape(-1, 3); _, c = connected_components(sp.coo_matrix((np.ones(len(m) * 2), (np.r_[g[:, 0], g[:, 1]], np.r_[g[:, 1], g[:, 2]])), (g.max() + 1,) * 2), False); c = c[g[:, 0]]
        for q in np.unique(c):
            t = m[c == q]; ua = np.abs(c2(uv[t, 1] - uv[t, 0], uv[t, 2] - uv[t, 0])).sum() / 2; ol = np.sqrt(al[t].sum() / max(ua, 1e-12)); p = v[F[t]].mean(1); E = eksen_yonu(ad, p); d = np.einsum('nij,nj->ni', J[t], np.stack([(E * X[t]).sum(1), (E * Y[t]).sum(1)], 1)); d = (bir(d) * al[t][:, None]).sum(0); a = np.arctan2(d[0], d[1]); R = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]); u = uv[t] @ R.T * ol; C.append(dict(ad=ad, t=t, uv=u, yog=YOG.get(ad, 1.), alan=al[t].sum())); z = s[t] * ol; w = al[t] / al[t].sum(); rapor.setdefault(ad, []).append((len(t), round(al[t].sum(), 2), 'gerilme %5/%95', np.percentile(z[:, 1], 5).round(2), np.percentile(z[:, 0], 95).round(2), 'ters', int((isr[t] != np.sign((isr[t] * al[t]).sum())).sum())))
    return C, rapor
if __name__ == '__main__':
    t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True); d = np.load(IS + 'deri.npz'); v, F, Q, n, es, kose = [d[k] for k in ('v', 'f', 'q', 'n', 'es', 'kose')]; v[np.abs(v[:, 0]) < 1e-6, 0] = 0; W, tip = nitelik(v, n); say('nitelik'); L = etiketle(v, n, Q, W, tip); L = duzle(L, Q, v, None); u, c = np.unique(L, return_counts=True); say(dict(zip(u.tolist(), c.tolist())))
    # ayna eşliği: sol yan sağın aynısı olsun
    qm = v[Q].mean(1); _, eq = cKDTree(qm).query(qm * [-1, 1, 1]); sag = qm[:, 0] >= 0; cev = lambda a: a[:-1] + ('l' if a[-1] == 'r' else 'r') if a[-2:] in ('_r', '_l') else a; L = np.array([L[i] if sag[i] else cev(str(L[eq[i]])) for i in range(len(L))]); dik = kesikler(v, n, Q, L); say('dikiş kenarı', len(dik))
    # üçgenler dörtgen sırasıyla: her dörtgen iki üçgen
    L_f = L[np.repeat(np.arange(len(Q)), 2)] if len(F) == 2 * len(Q) else L; uv = ac(v, F, L_f, dik); say('açıldı'); C, rap = adalari_kur(v, F, uv, L_f)
    for a, r in rap.items(): print('   ', a, r)
    np.savez(IS + 'uv_ham.npz', v=v, f=F, uv=uv, L_f=L_f, W=W, tip=tip, dik=np.array(sorted(dik))); import cv2, gor
    # bakış: ada renkleri ve açılım
    r = np.random.default_rng(3); ad = np.unique(L); R = {a: r.uniform(.15, .75, 3) for a in ad}; V3 = v[F].reshape(-1, 3); N3 = n[F].reshape(-1, 3); C3 = np.repeat(np.array([R[a] for a in L_f]), 3, 0); s, al, isr, *_ = olcu(v, F, uv); u8 = (uv.reshape(-1, 2) * 40 % 1 > .5).sum(1) % 2; gor.ciz(IS + 'u1.png', [dict(v=V3, f=np.arange(len(V3)).reshape(-1, 3), n=N3, renk=C3, tel=True, kose=kose)], ['yan', 'kafa', 'alt', 'omuz', 'kasik', 'onayak', 'boyunalt', 'arkaayak'], en=800)
    T = np.zeros((1600, 1600, 3), np.uint8); x0 = y0 = 20; sat = 0
    for c in sorted(C, key=lambda c: -np.ptp(c['uv'][..., 1])):
        w, h = np.ptp(c['uv'].reshape(-1, 2), axis=0) * 90
        if x0 + w > 1580: x0 = 20; y0 += int(sat) + 12; sat = 0
        P = ((c['uv'] - c['uv'].reshape(-1, 2).min(0)) * 90 + [x0, y0]); [cv2.polylines(T, [np.round(p * 8).astype(np.int32).reshape(-1, 1, 2)], True, tuple(int(x * 255) for x in R[c['ad']][::-1]), 1, cv2.LINE_AA, 3) for p in P]; cv2.putText(T, c['ad'], (int(x0), int(y0) + 10), 0, .4, (255, 255, 255), 1); x0 += int(w) + 14; sat = max(sat, h)
    cv2.imwrite(IS + 'u2.png', T)
