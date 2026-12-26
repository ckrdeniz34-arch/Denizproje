"""Zar ağırlıkları: önce kemiklerden zar içine harmonik yayılım, sonra birçok pozda gerilme + eğilme + çarpışma enerjisini azaltan eniyileme (en çok 4 kemik)."""
from ortak import *
import poz as Z, scipy.sparse as sp, scipy.sparse.linalg as spl, time
from scipy.spatial.transform import Rotation as Ro
KB = ['gogus2', 'gogus1', 'kok', 'bel', 'kalca', 'kol_r', 'onkol_r', 'bilek_r'] + [f'{p}{h}_r' for p in ('p1', 'p2', 'p3', 'p4') for h in 'abc'] + ['basparmak_r']; KI = {k: i for i, k in enumerate(KB)}; KNO = np.array([NO[k] for k in KB])
def egitim_pozlari():
    """Hedef pozlar, ara değerleri ve sarsılmış halleri."""
    Q = Z.POZ; g = Q['suzulus']; L = [(a, Q[a], 1.) for a in ('inis', 'cikis', 'dalis', 'tunek')]; ara = lambda a, b, t: Z.karis(Q[a], Q[b], t)
    L += [('i5', ara('suzulus', 'inis', .5), .4), ('c5', ara('suzulus', 'cikis', .5), .6), ('d5', ara('suzulus', 'dalis', .5), .5), ('ct', ara('cikis', 'tunek', .5), .7), ('dt', ara('dalis', 'tunek', .5), .7), ('ct2', ara('cikis', 'tunek', .75), .6)]
    L += [('asagi', Z.poz(kal=-38, dir=4, kiv=(4, 7, 9)), .5), ('dirsek', Z.poz(dir=70), .5), ('bilek', Z.poz(bil=45, kap=(35, 20, 8, -4)), .5), ('kapa', Z.poz(kap=(60, 36, 14, -6)), .5), ('ac', Z.poz(kap=(-8, -4, 0, 6), dir=-14), .4)]
    R = [Z.dunya(y)[:2] for _, y, _ in L]; r = np.random.default_rng(4)
    for y, w in ((g, .4), (Q['cikis'], .4), (Q['tunek'], .4)):  # gövde de bükülür
        e = {k: Ro.from_euler('xyz', r.uniform(-9, 9, 3), degrees=True) for k in ('gogus1', 'gogus2', 'bel', 'kalca')}; L.append(('govde', y, w)); R.append(Z.dunya(y, e)[:2])
    HP = Z.hareket_pozlari(); GU = dict(suzulme=.6, asagi_vurus=.6, vurus_dibi=.6, yukari_vurus=.8, vurus_tepesi=.6, asili_asagi=.4, asili_yukari=.7, donus=.5, dalis=.7, dalistan_cikis=.6, fren=.5, tasima=.5, takla=.7, tunek=.9, olum=.3)  # oyunun gerçek hareketinden pozlar
    for a, w in GU.items(): L.append(('h_' + a, None, w)); R.append(HP[a][:2])
    return [a for a, _, _ in L], np.array([w for *_, w in L]), np.stack([r for r, _ in R]), np.stack([t for _, t in R])
def harmonik(X, F, sert):
    """Kotanjant Laplace ile sert köşelerin ağırlıklarını içeri yayar."""
    n = len(X); I, J, V = [], [], []
    for a, b, c in ((0, 1, 2), (1, 2, 0), (2, 0, 1)):
        u, v = X[F[:, a]] - X[F[:, c]], X[F[:, b]] - X[F[:, c]]; k = np.clip((u * v).sum(1) / np.maximum(np.linalg.norm(np.cross(u, v), axis=1), 1e-9), .02, 20) / 2; I += [F[:, a], F[:, b]]; J += [F[:, b], F[:, a]]; V += [k, k]
    A = sp.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), (n, n)); L = sp.diags(np.asarray(A.sum(1)).ravel()) - A; s = np.array([x is not None for x in sert]); W = np.zeros((n, len(KB)))
    for i in np.nonzero(s)[0]:
        for k, w in sert[i].items(): W[i, KI[k]] = w
    W[~s] = spl.spsolve(L[~s][:, ~s].tocsc(), -(L[~s][:, s] @ W[s])); W = np.clip(W, 0, None); return W / W.sum(1, keepdims=True), L
def simpleks(W, M):
    """Her satırı (izinli kemiklerde) olasılık simpleksine izdüşürür."""
    V = np.where(M, W, -1e9); U = -np.sort(-V, 1); c = np.cumsum(np.where(U > -1e8, U, 0), 1) - 1; k = np.arange(1, V.shape[1] + 1); ok = (U - c / k > 0) & (U > -1e8); r = ok.shape[1] - 1 - np.argmax(ok[:, ::-1], 1); th = c[np.arange(len(V)), r] / (r + 1); return np.maximum(V - th[:, None], 0)
KAP = [('kol_r', .0, 1., .24, .20), ('onkol_r', .05, 1., .20, .13)] + [(f'{p}{h}_r', 0., 1., r0, r1) for p in ('p1', 'p2', 'p3', 'p4') for h, r0, r1 in (('a', .10, .075), ('b', .075, .055), ('c', .05, .02))]
KU = {'kol_r': (OMUZ, DIRSEK), 'onkol_r': (DIRSEK, BILEK)}
for p in ('p1', 'p2', 'p3', 'p4'): KU[p + 'a_r'] = (P[p + 'a_r'], P[p + 'b_r']); KU[p + 'b_r'] = (P[p + 'b_r'], P[p + 'c_r']); KU[p + 'c_r'] = (P[p + 'c_r'], UC[p + '_r'])
def kapsuller(R, T):
    """Poz başına kemik kapsülleri (dünya)."""
    return [np.stack([[R[q, NO[k]] @ KU[k][i] + T[q, NO[k]] for k, *_ in KAP] for q in range(len(R))]) for i in (0, 1)]
def govde_ic(x):
    """Kılavuz gövdeye girme derinliği (yaklaşık, m) ve dışa yön; x (...,3)"""
    cy, g, u, a = [np.interp(x[..., 2], KESIT[:, 0], KESIT[:, i]) for i in range(1, 5)]; h = np.where(x[..., 1] > cy, u, a); X, Y_ = x[..., 0] / g, (x[..., 1] - cy) / h; r = np.sqrt(X * X + Y_ * Y_) + 1e-9; n = np.stack([X / g, Y_ / h, 0 * X], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-9; return (1 - r) * np.minimum(g, h), n
def eniyile(X, F, sert, tur=2600, w0=None, konus=True):
    ad, pw, R, T = egitim_pozlari(); n = len(X); W, L = harmonik(X, F, sert); s = np.array([x is not None for x in sert]); Rb, Tb = R[:, KNO], T[:, KNO]; Y_ = np.einsum('pkab,nb->npka', Rb, X) + Tb[None]  # n,p,k,3
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); l0 = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); A = sp.csr_matrix((1 / np.maximum(l0, .05), (E[:, 0], E[:, 1])), (n, n)); A = A + A.T; dg = np.asarray(A.sum(1)).ravel(); LN = sp.diags(1 / dg) @ A - sp.eye(n); LT = LN.T.tocsr(); LN = LN.tocsr()
    ea = l0 / l0.mean(); Ga = sp.csr_matrix((np.ones(len(E)), (E[:, 0], np.arange(len(E)))), (n, len(E))) - sp.csr_matrix((np.ones(len(E)), (E[:, 1], np.arange(len(E)))), (n, len(E))); Ga = Ga.tocsr()
    CA, CB = kapsuller(R, T); X_r = X[:, None]; a0, b0 = [np.array([KU[k][i] for k, *_ in KAP]) for i in (0, 1)]; d_ = b0 - a0; t = np.clip(((X_r - a0) * d_).sum(-1) / (d_ * d_).sum(-1), 0, 1); r0 = np.linalg.norm(X_r - a0 - d_ * t[..., None], axis=-1); kr0, kr1 = np.array([k[3] for k in KAP]), np.array([k[4] for k in KAP]); uzakta = r0 > (kr0 + (kr1 - kr0) * t) * 1.5 + .06
    WT = W.copy(); serb = ~s; Lg = sp.diags(np.asarray((A > 0).sum(1)).ravel()) - (A > 0).astype(float); sb = np.nonzero(serb)[0]; ON = {k: spl.splu((sp.eye(len(sb)) + k * Lg[sb][:, sb]).tocsc()) for k in (30., 6., 1.5)}
    kat = np.array([1. if a in ('tunek', 'dt', 'ct', 'ct2', 'dalis') else .35 for a in ad])  # katlı pozda lastik çekme güçlü: zar gövdeye yaslanır
    def enerji(W, gr=True):
        x = np.einsum('nk,npka->npa', W, Y_); e = x[E[:, 0]] - x[E[:, 1]]; l = np.linalg.norm(e, axis=-1) + 1e-9; q = l / l0[:, None]; h = .8 * kat
        f = np.maximum(q - 1.03, 0); Es = (pw * (60 * f * f + h * q * q)).sum(1) @ ea; z = (LN @ x.reshape(n, -1)).reshape(x.shape); Eb = 40. * (pw[None, :, None] * z * z).sum()
        dp, nn = govde_ic(x); k = np.where(serb[:, None], np.maximum(dp + .02, 0), 0); ox = np.where(serb[:, None], np.maximum(.10 - x[..., 0], 0), 0); Ec = 400 * (pw * k * k).sum() + 300 * (pw * ox * ox).sum(); lw = LN @ W; dW = W - WT; Er = 60 * (lw * lw).sum() + .05 * (dW * dW).sum(); g = None
        if gr:
            ge = (pw * (120 * f + 2 * h * q) / l0[:, None] / l)[..., None] * e * ea[:, None, None]; g = (Ga @ ge.reshape(len(E), -1)).reshape(x.shape); g += 80 * (LT @ (pw[None, :, None] * z).reshape(n, -1)).reshape(x.shape); g -= (800 * pw * k)[..., None] * nn; g[..., 0] -= 600 * pw * ox
        Ek = 0.
        for j in range(len(KAP)):
            u = uzakta[:, j] & serb; a, b = CA[:, j], CB[:, j]; d = b - a; xx = x[u]; t = np.clip(((xx - a) * d).sum(-1) / (d * d).sum(-1), 0, 1); c = xx - a - d * t[..., None]; r = np.linalg.norm(c, axis=-1) + 1e-9; rr = kr0[j] + (kr1[j] - kr0[j]) * t; k = np.maximum(rr + .02 - r, 0); Ek += 220 * (pw * k * k).sum()
            if gr: g[u] -= (440 * pw * k / r)[..., None] * c
        if gr: G = np.einsum('npa,npka->nk', g, Y_); G += 120 * (LT @ lw) + .10 * dW
        return (Es, Eb, Ec, Ek, Er), (G if gr else None), x
    def asama(W, M, tur, onk, ad_h):
        V = W.copy(); tk = 1.; e, _, _ = enerji(W, False); en = sum(e)
        for it in range(tur):
            ev, G, _ = enerji(V); G = np.where(M, G, 0); G -= np.where(M, G.sum(1, keepdims=True) / M.sum(1, keepdims=True), 0); D_ = np.zeros_like(G); D_[sb] = ON[onk].solve(G[sb]); hiz = (G * D_).sum()
            for _ in range(14):
                W2 = np.where(s[:, None], WT, simpleks(V - ad_h * D_, M)); e2, _, _ = enerji(W2, False); E2 = sum(e2)
                if E2 < sum(ev) - 1e-4 * ad_h * hiz: ad_h *= 1.25; break
                ad_h *= .5
            if E2 > en: V = W.copy(); tk = 1.; ad_h *= .7; continue  # hızlandırmayı sıfırla
            t2 = (1 + (1 + 4 * tk * tk) ** .5) / 2; V = W2 + (tk - 1) / t2 * (W2 - W); W, en, tk = W2, E2, t2
            if konus and it % 60 == 0: print(' ', onk, it, [round(float(k), 1) for k in e2], 'adım %.1e' % ad_h, round(time.time() - t0, 1), 's', flush=True)
        return W, ad_h
    t0 = time.time(); M = np.ones_like(W, bool); e, _, x = enerji(W, False); print('başlangıç', [round(float(k), 1) for k in e])
    W, h = asama(W, M, int(tur * .30), 30., 1e-4); W, h = asama(W, M, int(tur * .30), 6., h); q = np.argsort(-W, 1)[:, :4]; M = np.zeros_like(M); np.put_along_axis(M, q, True, 1); W = np.where(s[:, None], WT, simpleks(np.where(M, W, 0), M)); W, h = asama(W, M, int(tur * .25), 6., 1e-4); W, h = asama(W, M, int(tur * .15), 1.5, 1e-4)
    e, _, x = enerji(W, False); print('son', [round(float(k), 1) for k in e], round(time.time() - t0, 1), 's'); return W, dict(ad=ad, x=x, E=E, l0=l0, L=LN)
def itme(x, kap, A_, B_, uz, serb, pay=.015, govde=True, gpay=None):
    """Gövdeden, karşı kanattan ve kemiklerden dışarı iter (x: n,3)."""
    if govde: dp, nn = govde_ic(x); k = np.where(serb, np.maximum(dp + (.06 if gpay is None else gpay), 0), 0); x = x + nn * k[:, None]
    x[:, 0] = np.where(serb, np.maximum(x[:, 0], .06), x[:, 0])
    for j in range(len(kap)):
        a, d = A_[j], B_[j] - A_[j]; t = np.clip(((x - a) @ d) / (d @ d), 0, 1); c = x - a - d * t[:, None]; r = np.linalg.norm(c, axis=1) + 1e-9; rr = kap[j][3] + (kap[j][4] - kap[j][3]) * t; k = np.where(serb & uz[:, j], np.maximum(rr + pay - r, 0), 0); x = x + c / r[:, None] * k[:, None]
    return x
def oturt(X, F, sert, pan, AGIR=(('tunek', 1., 1.), ('ct', .7, .9), ('ct2', .8, 1.), ('dt', .8, .95), ('dalis', .7, .8), ('cikis', .5, .5), ('h_yukari_vurus', 1., .85), ('h_asili_yukari', .8, .8), ('h_dalis', .7, .8), ('h_takla', .8, 1.), ('h_tunek', 1., 1.), ('h_tasima', .4, .4)), lam=6., konus=True, kenar=None):
    """Katlı pozlarda gergin zar (sabun filmi + çarpışma) hedefine dışbükey oturtma; öteki pozlarda harmonik ağırlığın verdiği şekil korunur."""
    t0 = time.time(); ad, pw, R, T = egitim_pozlari(); n = len(X); Wh, L = harmonik(X, F, sert); s = np.array([x is not None for x in sert]); serb = ~s; Y_ = np.einsum('pkab,nb->npka', R[:, KNO], X) + T[:, KNO][None]; xh = np.einsum('nk,npka->npa', Wh, Y_); H = xh.copy(); C = np.tile(pw[None] * .25, (n, 1)); CA, CB = kapsuller(R, T); agir = {k: (c, k_) for k, c, k_ in AGIR}
    a0, b0 = [np.array([KU[k][i] for k, *_ in KAP]) for i in (0, 1)]; d_ = b0 - a0; t = np.clip(((X[:, None] - a0) * d_).sum(-1) / (d_ * d_).sum(-1), 0, 1); r0 = np.linalg.norm(X[:, None] - a0 - d_ * t[..., None], axis=-1); kr = np.array([(k[3], k[4]) for k in KAP]); uz = r0 > (kr[:, 0] + (kr[:, 1] - kr[:, 0]) * t) * 1.45 + .05
    ic = np.isin(pan, (0, 1)); D_ = sp.diags(1 / np.maximum(L.diagonal(), 1e-9)); J = (sp.eye(n) - D_ @ L).tocsr(); kn = np.zeros(n, bool); ke = np.array(kenar if kenar is not None else [], int); kn[ke[1:-1]] = True; kn &= serb; ser2 = serb & ~kn; LU = spl.splu(L[ser2][:, ser2].tocsc())
    def kenar_hedef(xx, dr):  # arka kenar her pozda aynı yay: böğür ucu ile 4. parmak ucu arasında, açıklıkla orantılı derinlikte
        def cer(A, B_, M): u = B_ - A; l = np.linalg.norm(u); u = u / l; w = M - A; w = w - u * (w @ u); w = w / np.linalg.norm(w); return u, w, np.cross(u, w), l
        A0, B0 = X[ke[0]], X[ke[-1]]; u0, w0, n0, l0_ = cer(A0, B0, DIRSEK); A1, B1 = xx[ke[0]], xx[ke[-1]]; u1, w1, n1, l1 = cer(A1, B1, dr); q = X[ke] - A0; r = l1 / l0_; return A1 + np.outer(q @ u0, u1) * r + np.outer(q @ w0, w1) * r * min(1., .55 + .45 * r) + np.outer(q @ n0, n1) * r * .5
    ybas = np.clip((X[:, 0] - .45) / .55, 0, 1) * np.ones(n)
    for q, a in enumerate(ad):
        if a not in agir: continue
        x = xh[:, q].copy()
        if len(ke): y = kenar_hedef(x, R[q, NO['onkol_r']] @ DIRSEK + T[q, NO['onkol_r']]); x[ke[1:-1]] = np.where(kn[ke[1:-1]][:, None], y[1:-1], x[ke[1:-1]])
        x[ser2] = LU.solve(-(L[ser2][:, ~ser2] @ x[~ser2]))
        for _ in range(700): x[ser2] = (J @ x)[ser2]; x0_ = x.copy(); x = itme(x, KAP, CA[q], CB[q], uz, serb); x = x0_ + (x - x0_) * np.where(ic, .25 + .75 * ybas, 1.)[:, None]
        kr_ = agir[a][1]; H[:, q] = np.where(ic[:, None], x * kr_ + H[:, q] * (1 - kr_), H[:, q]); C[:, q] = np.where(ic, agir[a][0], C[:, q])
    A_ = np.einsum('np,npka,npla->nkl', C, Y_, Y_); b = np.einsum('np,npka,npa->nk', C, Y_, H); G0 = sp.diags(1 / np.maximum(L.diagonal(), 1e-9)) @ L; G0 = G0.tocsr(); GT = G0.T.tocsr(); mu = .02; M = np.ones_like(Wh, bool); M[:, KI['basparmak_r']] = False
    def coz(W, M, tur):
        lip = np.linalg.norm(A_, axis=(1, 2)) + lam * 4 + mu; V = W.copy(); tk = 1.
        for it in range(tur):
            g = np.einsum('nkl,nl->nk', A_, V) - b + lam * (GT @ (G0 @ V)) + mu * (V - Wh); W2 = np.where(s[:, None], Wh, simpleks(V - g / lip[:, None], M)); t2 = (1 + (1 + 4 * tk * tk) ** .5) / 2; V = W2 + (tk - 1) / t2 * (W2 - W); W = W2; tk = t2 if it % 400 else 1.
        return W
    def hata(W): x = np.einsum('nk,npka->npa', W, Y_); e = np.linalg.norm(x - H, axis=-1); return {a: (round(float(np.percentile(e[ic & serb, q], 90)), 3), round(float(e[ic & serb, q].max()), 3)) for q, a in enumerate(ad) if a in agir}
    W = coz(Wh, M, 3000)
    if konus: print('harmonik', hata(Wh)); print('oturan', hata(W), round(time.time() - t0, 1), 's', flush=True)
    for kac in (7, 6, 5, 4):  # kemikleri tek tek ele: en ucuz çıkarma
        d = np.where(M & (W > 0), W * W * np.einsum('nkk->nk', A_), 0) + np.where(M, W * .05, 0); q = np.argsort(-d, 1)[:, :kac]; M2 = np.zeros_like(M); np.put_along_axis(M2, q, True, 1); M = M & M2; M[s] = True; W = coz(np.where(s[:, None], Wh, simpleks(np.where(M, W, 0), M)), M, 1500)
    if konus: print('4 kemik', hata(W), round(time.time() - t0, 1), 's')
    E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); return W, dict(ad=ad, x=np.einsum('nk,npka->npa', W, Y_), E=E, l0=np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1), H=H)
def dortle(W):
    """(kb, ka) dörtlü; indeksler iskelet.json sırası."""
    q = np.argsort(-W, 1)[:, :4]; a = np.take_along_axis(W, q, 1); a[a < .004] = 0; a /= a.sum(1, keepdims=True); return KNO[q].astype(np.int32), a.astype(np.float32)
def lbs(X, kb, ka, R, T): return np.einsum('nk,nkab,nb->na', ka, R[kb], X) + np.einsum('nk,nka->na', ka, T[kb])
