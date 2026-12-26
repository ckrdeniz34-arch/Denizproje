"""Oyun ağını kurar, UV adalarını yerleştirir, yoğun yontudan dokuları pişirir: kanat.npz, kanat_renk.png, kanat_normal.png, kanat_ek.png"""
from ortak import *
import dusuk as DU, kol as K, agirlik as AG, deri as DE, poz as Z, yuzey as Y, pickle, time, cv2, sys, os
from cizer import tara
from scipy.ndimage import distance_transform_edt, gaussian_filter1d
import scipy.sparse as sp, scipy.sparse.linalg as spl
TX = 2048
srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def adalar(ada, A, L, KD0=256.):
    """Tüp adalarını zarın altına yerleştirir (ufuk çizgisi yöntemi). Dönüş: köşe -> (sütun, satır) piksel ve ölçek."""
    ayr = {(a, y): q for a, y, q in L}
    for kd in np.arange(KD0, 150, -3.):
        ufuk = np.full(TX, YUK + 6., float); UV = {}; ok = True; ters = False
        for ad, yan in (('kol', 0), ('kol', 1), ('bp', 0), ('bp', 1), ('p1', 0), ('p2', 0), ('p3', 0), ('p4', 0), ('p1', 1), ('p2', 1), ('p3', 1), ('p4', 1)):
            H, tt = next((h, t) for a, y, h, t in ada if a == ad and y == yan); q = ayr[(ad, yan)]; L_ = K.PC[ad]['L'] if ad != 'kol' else T_['kol']['L']; k = kd * (1.25 if ad == 'bp' else 1.) * (.62 if yan and ad != 'bp' else 1.); a = np.concatenate([np.zeros((len(q['t']), 1)), np.cumsum(np.linalg.norm(np.diff(q['X'], axis=1), axis=2), axis=1)], 1); a -= np.array([np.interp(0., q['u'], r) for r in a])[:, None]
            uu = np.array([A.par[i][2] for i in H[0]]); ka = np.array([[np.interp(x, q['u'], a[min(int(round(np.interp(t, q['t'], np.arange(len(q['t']))))), len(a) - 1)]) for x in uu] for t in tt]); ka = np.maximum(np.abs(ka), .0025) * np.sign(ka + 1e-12 * (uu[None] + 1e-6)); x = (tt - tt[0]) * L_ * k; y = ka * k * (1 if yan == 0 else -1); en = x[-1]
            if en > TX - 12: ok = False; break
            if ad[0] == 'p': ters = not ters
            t_ = ters if ad[0] == 'p' else False
            if t_: x, y = en - x, -y
            o = np.argsort(x); ust = lambda c: np.interp(c, x[o], y.min(1)[o]); alt = lambda c: np.interp(c, x[o], y.max(1)[o])
            en_iyi = None  # soldan başlayıp en alçak yeri bul
            for x0 in np.arange(6, TX - en - 5, 24 if ad in ('bp',) else 200 if ad == 'kol' else 30):
                c = np.arange(int(x0), int(x0 + en) + 1); yer = (ufuk[c] - ust(c - x0)).max() + 7; 
                if en_iyi is None or yer < en_iyi[0] - .5: en_iyi = (yer, x0)
            y0, x0 = en_iyi; c = np.arange(max(int(x0) - 3, 0), min(int(x0 + en) + 4, TX)); ufuk[c] = np.maximum(ufuk[c], y0 + alt(np.clip(c - x0, 0, en)))
            for i, h in enumerate(H):
                for j, v in enumerate(h): UV[v] = (x0 + x[i], y0 + y[i, j])
        if ok and ufuk.max() < TX - 5: return UV, kd, ufuk.max()
    raise SystemExit('adalar sığmadı')
def sis_alani(X, F, sert):
    """Zarın hava ile şişme payı: kemikte 0, panel ortasında 1 (Poisson çözümü)."""
    _, L = AG.harmonik(X, F, sert); s = np.array([x is not None for x in sert]); a = np.zeros(len(X)); al = np.linalg.norm(np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]), axis=1) / 6; [np.add.at(a, F[:, i], al) for i in range(3)]; w = np.zeros(len(X)); w[~s] = spl.spsolve(L[~s][:, ~s].tocsc(), a[~s]); return w
def kur(oturt=True):
    global T_
    t0 = time.time(); K.nb.set_num_threads(3); T_ = DU.T = pickle.load(open(B + 'yontu.pkl', 'rb')); A = DU.Ag(); ada = DU.tupler_ekle(A); q, sert, F, H = DU.zar_ekle(A); y = DU.zy(q[:, :2]); X = np.stack([q[:, 0], y, q[:, 1]], 1); print('ağ', round(time.time() - t0, 1), 's', flush=True)
    W, bilgi = AG.oturt(X, F, sert, DU.PAN, konus=False, kenar=H['p4g'][1]) if oturt else (AG.harmonik(X, F, sert)[0], None); tw = np.zeros((len(A.v), len(AG.KB)))
    for i, w in enumerate(A.w):
        for k, a in w.items(): tw[i, AG.KI[k]] = a
    print('ağırlık', round(time.time() - t0, 1), 's', flush=True); d = dict(X=X, F=F, W=W, sert=[s is not None for s in sert], tv=np.array(A.v), tf=np.array(A.f), tw=tw, tn=np.array(A.n), par=A.par, ada=ada, pan=DU.PAN, H=H); pickle.dump(d, open(B + 'ag_ham.pkl', 'wb')); return d, A
def kordon(X, F, W, H, sis, tv0):
    """Arka ve ön kenara dik ince şerit: zarın kalın kıvrımı. Dönüş: ek köşeler (kaynak köşe no, konum, normal), üçgenler."""
    ek = []; uc = []
    for ad, yar in (('p1p2', .013), ('p2p3', .013), ('p3p4', .013), ('p4g', .015), ('on', .024)):
        ke = H[ad][1]; P_ = X[ke]; n = len(ke); l = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P_, axis=0), axis=1))]); l /= l[-1]; T = birim(np.gradient(P_, axis=0)); D = np.cross(T, [0, 1, 0]); D = birim(D); ic = X[H[ad][0][-1 if ad != 'on' else 1]].mean(0); D *= np.sign(((P_[n // 2] - ic) @ D[n // 2])); h = yar * np.clip(np.minimum(l, 1 - l) / .05, .25, 1); i0 = tv0 + len(ek)
        for i in range(n):
            for s in (1, -1): ek.append((ke[i], P_[i] + np.array([0, s * h[i], 0]) + D[i] * .002, birim(D[i] + np.array([0, .55 * s, 0]))))
        for i in range(n - 1):
            a, b, c, d = i0 + 2 * i, i0 + 2 * i + 1, i0 + 2 * i + 2, i0 + 2 * i + 3; t = [(a, b, c), (c, b, d)]; e1 = ek[a - tv0][1], ek[b - tv0][1], ek[c - tv0][1]; g = np.cross(e1[1] - e1[0], e1[2] - e1[0]) @ D[i]; uc += t if g > 0 else [x[::-1] for x in t]
    return ek, uc
def seyrek(d, V, uk, dz):
    """Uzak düzeyler (1..3): köşe dizisi ortak, yalnız üçgen dizisi değişir. Tüplerin halka/sütunları ve zar ızgarasının satır/sütunları seyreltilir."""
    nt = len(d['tv']); F = []; al = lambda L, k: [L[i] for i in k]; ay = {1: dict(p=(2, [0, 1, 3, 4], [0, 1, 3]), kol=(2, [0, 2, 4, 5, 7], [0, 2, 3, 5]), bp=(2, [0, 1, 2, 3], [0, 3]), sat=2, sut=2, tol=.022), 2: dict(p=(4, [0, 2, 4], [0, 3]), kol=(4, [0, 3, 7], [0, 5]), bp=(4, [0, 3], [0, 3]), sat=4, sut=3, tol=.06), 3: dict(p=None, kol=(9, [0, 3, 7], [0, 5]), bp=None, sat=9, sut=8, tol=.14)}[dz]
    def secim(n, k, zor=()): return sorted(set(range(0, n, k)) | {n - 1} | set(zor))
    for ad, yan, H, tt in d['ada']:
        a = ay['p' if ad[0] == 'p' else ad]
        if a is None: continue
        ri = secim(len(H), a[0], [] if dz > 1 else ([9, 15] if ad[0] == 'p' else [])); H2 = [al(H[i], a[1 + yan]) for i in ri]
        for x, y in zip(H2[:-1], H2[1:]):
            for j in range(len(x) - 1): f = [(x[j], y[j], x[j + 1]), (x[j + 1], y[j], y[j + 1])]; F += f if yan == 1 else [q[::-1] for q in f]
    Z_ = []; X = d['X']; xz_ = X[:, [0, 2]]; N0 = len(F)
    def izgara_(R, sut):  # satır listeleri aynı boyda
        for x, y in zip(R[:-1], R[1:]):
            for a, b in zip(sut[:-1], sut[1:]): Z_.extend([(x[a], y[a], x[b]), (x[b], y[a], y[b])])
    def kenar_(ke): q = xz_[ke]; k = DU.sade(q, ay['tol'], 9. if dz > 1 else .42); k = [i for i in k]; return al(ke, k)
    say = [0]
    for ad in ('p1p2', 'p2p3', 'p3p4'):
        R, ke = d['H'][ad]; m = len(R[0]); sut = {1: [0, 1, 3, 5, 7, 9, 10, 11], 2: [0, 4, 7, 11], 3: [0, 5, 11]}[dz] if m == 12 else secim(m, ay['sut']); ri = secim(len(R), ay['sat']); R2 = [R[i] for i in ri]; izgara_(R2, sut); DU.dik(al(R2[-1], sut), kenar_(ke), xz_, Z_, False)
    R, ke = d['H']['p4g']; ny = len(R[1]); sut = secim(ny, ay['sut'], [] if dz > 1 else [7]); ri = [1] + [i for i in secim(len(R), ay['sat']) if i > 1]; T_ = []
    for x, y in zip([R[i] for i in ri[:-1]], [R[i] for i in ri[1:]]):
        for a, b in zip(sut[:-1], sut[1:]): Z_.extend([(y[a], y[b], x[a]), (x[a], y[b], x[b])])
        if len(x) > ny: Z_.extend([(y[ny - 1], y[ny], x[ny - 1]), (x[ny - 1], y[ny], x[ny])])
        else: Z_.append((y[ny - 1], y[ny], x[ny - 1]))
    kole, LM = R[0], R[1]; [Z_.extend([(LM[a], LM[b], kole[a]), (kole[a], LM[b], kole[b])]) for a, b in zip(sut[:-1], sut[1:])]; so = R[ri[-1]]; DU.dik(kenar_(ke), al(so, sut) + ([so[ny]] if len(so) > ny else []), xz_, Z_, False)
    O = d['H']['on'][0]; R2 = [O[i] for i in {1: [0, 2, 4, 5], 2: [0, 5], 3: [0, 5]}[dz]]; izgara_(R2, sut); Zf = np.array(Z_); a = xz_[Zf]; al_ = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); Zf[al_ > 0] = Zf[al_ > 0][:, ::-1]  # üst yüz yukarı baksın
    return np.concatenate([np.array(F), Zf + nt, np.array(uk) if dz == 1 else np.zeros((0, 3), int)]).astype(np.int32)
def teget(V, N, uv, F):
    """Köşe tegeti (xyz) ve yön işareti w: B = cross(N, T) * w. Pişirme bununla yapılır; oyun da aynısını kullanmalı."""
    e1, e2 = V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]; s1, s2 = uv[F[:, 1]] - uv[F[:, 0]], uv[F[:, 2]] - uv[F[:, 0]]; de = s1[:, 0] * s2[:, 1] - s1[:, 1] * s2[:, 0]; ii = np.abs(de) > 1e-14; r = np.where(ii, 1 / np.where(ii, de, 1), 0)[:, None]; T_ = birim((e1 * s2[:, 1:] - e2 * s1[:, 1:]) * r); B_ = birim((e2 * s1[:, :1] - e1 * s2[:, :1]) * r); al = np.linalg.norm(np.cross(e1, e2), axis=1, keepdims=True); T, Q = np.zeros_like(V), np.zeros_like(V)
    for i in range(3): np.add.at(T, F[:, i], T_ * al); np.add.at(Q, F[:, i], B_ * al)
    yok = np.linalg.norm(T, axis=1) < 1e-12; T[yok] = (1, 0, 0); T = birim(T - N * (T * N).sum(1, keepdims=True)); w = np.where((np.cross(N, T) * Q).sum(1) < 0, -1., 1.); return np.concatenate([T, w[:, None]], 1)
def pisir(d, A, L, paletler=()):
    t0 = time.time(); X, F, W = d['X'], d['F'], d['W']; UV, kd, son = adalar(d['ada'], A, L); print('ada ölçeği', kd, 'px/m, son satır', round(son), 'zar', PX, 'px/m')
    # zar yüzeyinin yoğun normali (doku çözünürlüğünde)
    import zar as ZR; R = np.load(B + 'zar_harita.npz'); Hm = ZR.yukari(np.load(B + 'yuzey.npz')['H']); h = R['H'].astype(np.float32); M = ZR.M; ii = distance_transform_edt(~R['ic'], return_distances=False, return_indices=True); h = h[ii[0], ii[1]]; tam = Hm + h;  # kenar dışına taşı: dikişte sahte eğim olmasın
    gz, gx = np.gradient(tam, 1 / M); nz_ = np.stack([-gx, np.ones_like(gx), -gz], -1); kuc = lambda a: cv2.resize(a.astype(np.float32), (GEN, YUK), interpolation=cv2.INTER_AREA); Nz = birim(kuc(nz_)); ic = R['ic']; sm = cv2.GaussianBlur(Hm, (0, 0), 14); gz, gx = np.gradient(sm, 1 / M); Ns = birim(np.stack([-gx, np.ones_like(gx), -gz], -1)); orn = lambda A_, p: np.stack([cv2.remap(A_[..., k].astype(np.float32), ((p[:, 0] - X0) * M - .5).astype(np.float32)[None], ((p[:, 1] - Z0) * M - .5).astype(np.float32)[None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[0] for k in range(A_.shape[2])], 1)
    nzr = birim(orn(Ns, X[:, [0, 2]]).astype(float)); nt, nz = len(d['tv']), len(X); sis = sis_alani(X, F, [None if not s else {} for s in d['sert']]); pan = d['pan']; sis = np.array([sis[i] / sis[pan == pan[i]].max() for i in range(nz)])
    ek, uk = kordon(X, F, W, d['H'], sis, nt + nz); ei = np.array([e[0] for e in ek]); V = np.concatenate([d['tv'], X, np.array([e[1] for e in ek])]); N = np.concatenate([d['tn'], nzr, np.array([e[2] for e in ek])]); FF = np.concatenate([d['tf'][:, ::-1], F[:, ::-1] + nt, np.array(uk)]).astype(np.int32);  # ön yüz: normal tarafından saat yönünün tersi
    WW = np.concatenate([d['tw'], W, W[ei]]); tur = np.concatenate([np.zeros(nt, np.int32), np.ones(nz + len(ek), np.int32)]); si = np.concatenate([np.zeros(nt), sis, sis[ei]]); from scipy.spatial import cKDTree; dka = cKDTree(np.concatenate([ARKA[k] for k in ('p1p2', 'p2p3', 'p3p4', 'p4g')])).query(V[:, [0, 2]])[0]; titre = np.where(tur == 1, np.exp(-dka / .38), 0) * np.clip(si * 1.6, 0, 1)
    uvp = np.zeros((len(V), 2)); uvp[:nt] = np.array([UV[i] for i in range(nt)]); uvp[nt:] = np.stack([(V[nt:, 0] - X0) * PX, (V[nt:, 2] - Z0) * PX], 1); es = ek_ic = uvp[nt + nz:]  # şerit: kenarın 1.2 cm içinden renk alır
    cen = X.mean(0); ice = np.zeros((len(ek), 2))
    for ad in d['H']:
        ke = d['H'][ad][1]
    kom = {}; [kom.setdefault(int(a), set()).update(map(int, f)) for f in F for a in f]
    for i, e in enumerate(ei): g = np.mean([X[j][[0, 2]] for j in kom[int(e)]], 0) - X[e][[0, 2]]; uvp[nt + nz + i] += birim(g) * .013 * PX * (1.0 if i % 2 == 0 else .55)
    uv = np.stack([uvp[:, 0] / TX, 1 - uvp[:, 1] / TX], 1)
    # --- pişirme ---
    Zb, I, U, Vb = np.zeros((TX, TX)), np.full((TX, TX), -1, np.int64), np.zeros((TX, TX)), np.zeros((TX, TX)); fz = np.arange(len(d['tf']), len(d['tf']) + len(F)); tara(np.concatenate([uvp, np.ones((len(uvp), 1))], 1), FF[:len(d['tf']) + len(F)].astype(np.int64), 0, Zb, I, U, Vb, TX, TX); dolu = I >= 0; f = FF[I[dolu]]; u, v = U[dolu][:, None], Vb[dolu][:, None]; t = 1 - u - v; kar = lambda A_: A_[f[:, 0]] * t + A_[f[:, 1]] * u + A_[f[:, 2]] * v
    nl = birim(kar(N)); TG = teget(V, N, uv, FF); Tv = kar(TG[:, :3]); Tv = birim(Tv - nl * (Tv * nl).sum(1, keepdims=True)); Bv = np.cross(nl, Tv) * np.sign(kar(TG[:, 3:]))
    renk = np.zeros((TX, TX, 3)); ekd = np.zeros((TX, TX, 3)); NH = np.zeros((TX, TX, 3)); zarda = tur[f[:, 0]] == 1; nh = np.zeros_like(nl); c = np.zeros_like(nl); ekk = np.zeros_like(nl); kvk = np.ones(len(nl)); cp = {p: np.zeros_like(nl) for p in paletler}
    yy, xx = np.nonzero(dolu); a = lambda A_: A_[np.minimum(yy[zarda], YUK - 1), np.minimum(xx[zarda], GEN - 1)]; nh[zarda] = a(Nz); icf = ic.astype(np.float32); w = np.maximum(kuc(icf), 1e-3); g3 = lambda A_: np.stack([kuc(A_[..., k].astype(np.float32) * icf) / w for k in range(3)], -1); g1 = lambda A_: kuc(A_.astype(np.float32) * icf) / w; dis = kuc(icf) < .02
    if dis.any(): ii = distance_transform_edt(dis, return_distances=False, return_indices=True)
    dol = lambda A_: A_[ii[0], ii[1]]; ZC = dol(g3(R['renk'])); ZE = np.stack([dol(g1(R['puruz'])), dol(g1(R['ao'])), dol(g1(np.exp(-R['tau'].astype(np.float32))))], -1); c[zarda] = a(ZC); bi = {k[2:]: R[k] for k in R.files if k[:2] == 'b_'} if paletler else None
    for p in paletler: cp[p][zarda] = a(dol(g3(ZR.boyama(bi, p))))
    ekk[zarda] = a(ZE); kvk[zarda] = a(dol(g1(R['kovuk']))); Nzd = dol(Nz); nh[zarda] = a(Nzd)
    par = np.array([p[:4] for p in A.par] + [(0, 0, 0, 0)] * (nz + len(ek)), float); tp = ~zarda; par_t = kar(par)[tp]; no = par[f[tp, 0], 0].astype(int); yn = par[f[tp, 0], 3].astype(int); adn = ['kol', 'p1', 'p2', 'p3', 'p4', 'bp']; it = np.nonzero(tp)[0]
    for ad, yan, q in L:
        k = (no == adn.index(ad)) & (yn == yan)
        if not k.any(): continue
        gi = np.interp(par_t[k, 1], q['t'], np.arange(len(q['t']))).astype(np.float32); gj = np.interp(par_t[k, 2], q['u'], np.arange(len(q['u']))).astype(np.float32); o1 = lambda A_: cv2.remap(cv2.GaussianBlur(A_.astype(np.float32), (0, 0), .6), gj[:, None], gi[:, None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[:, 0] if len(gj) < 32000 else np.concatenate([cv2.remap(A_.astype(np.float32), gj[i:i + 30000, None], gi[i:i + 30000, None], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)[:, 0] for i in range(0, len(gj), 30000)]); ii_ = it[k]
        for j in range(3): nh[ii_, j] = o1(q['N'][..., j]); c[ii_, j] = o1(q['renk'][..., j])
        for p in paletler:
            for j in range(3): cp[p][ii_, j] = o1(q['renk_' + p][..., j])
        ekk[ii_, 0] = o1(q['puruz']); ekk[ii_, 1] = o1(q['ao']); ekk[ii_, 2] = o1(q['T']); kvk[ii_] = o1(q['kovuk'])
    nh = birim(nh); ts = birim(np.stack([(nh * Tv).sum(1), (nh * Bv).sum(1), np.maximum((nh * nl).sum(1), .06)], 1)); print('teğet işareti', np.unique(TG[:, 3], return_counts=True)); NH[dolu] = ts; renk[dolu] = c; ekd[dolu] = ekk
    ii = distance_transform_edt(~dolu, return_distances=False, return_indices=True); NH, renk, ekd = [a_[ii[0], ii[1]] for a_ in (NH, renk, ekd)]; bos = distance_transform_edt(~dolu) > 40; renk[bos] = renk[dolu].mean(0); NH[bos] = (0, 0, 1); ekd[bos] = (.5, 1, 0)
    y8 = lambda a_: (np.clip(a_, 0, 1) * 255 + .5).astype(np.uint8); cv2.imwrite(B + 'kanat_renk.png', y8(srgb(renk))[..., ::-1]); cv2.imwrite(B + 'kanat_normal.png', y8(NH * .5 + .5)[..., ::-1]); cv2.imwrite(B + 'kanat_ek.png', y8(ekd)[..., ::-1])
    kv_ = np.ones((TX, TX)); kv_[dolu] = kvk; cv2.imwrite(B + 'kanat_kovuk.png', y8(kv_[ii[0], ii[1]]))
    for p in paletler: r_ = np.zeros((TX, TX, 3)); r_[dolu] = cp[p]; r_ = r_[ii[0], ii[1]]; r_[bos] = cp[p].mean(0); cv2.imwrite(B + f'kanat_{p}_renk.png', y8(srgb(r_))[..., ::-1])
    dzl = {f'f{k}': seyrek(d, V, uk, k) for k in (1, 2, 3)}; print('düzeyler', {k: len(v) for k, v in dzl.items()})
    kb, ka = AG.dortle(WW); kay = lambda A_: A_[np.clip(uvp[:, 1].astype(int), 0, TX - 1), np.clip(uvp[:, 0].astype(int), 0, TX - 1)]
    np.savez(B + 'kanat.npz', v=V.astype(np.float32), f=FF, uv=uv.astype(np.float32), n=N.astype(np.float32), teg=TG.astype(np.float32), kb=kb, ka=ka, tur_v=tur, sis=si.astype(np.float32), titre=titre.astype(np.float32), **dzl, renk=kay(renk).astype(np.float32), puruz=kay(ekd)[:, 0].astype(np.float32), kalin=(.6 * kay(ekd)[:, 2]).astype(np.float32), tur='zar'); print('kanat.npz: üçgen', len(FF), '(tüp', len(d['tf']), 'zar', len(F), 'kordon', len(uk), ') köşe', len(V), round(time.time() - t0, 1), 's'); return V, FF
if __name__ == '__main__':
    # adımlar: 'hepsi' | 'doku' (ağ ve ağırlık önbellekten) | 'agirlik'
    ne = sys.argv[1] if len(sys.argv) > 1 else 'hepsi'; t = time.time()
    if ne != 'hepsi' and os.path.exists(B + 'ag_ham.pkl'):
        d = pickle.load(open(B + 'ag_ham.pkl', 'rb')); A = DU.Ag(); A.par = d['par']; T_ = DU.T = pickle.load(open(B + 'yontu.pkl', 'rb'))
    else: d, A = kur()
    from zar import PALET; PL = [p for p in PALET if p != 'kizil'] if 'renkler' in sys.argv else []
    if ne in ('hepsi', 'deri') or not os.path.exists(B + 'deri.pkl'): K.nb.set_num_threads(3); L = DE.isle(DU.T, DE.zar_ornek(paletler=PL), paletler={p: PALET[p]['kol'] for p in PL}); print('deri', round(time.time() - t, 1), 's'); pickle.dump(L, open(B + 'deri.pkl', 'wb'))
    else: L = pickle.load(open(B + 'deri.pkl', 'rb'))
    pisir(d, A, L, PL); Z.yaz()
