"""Kol, parmak ve pençelerin derisi: (boy, çevre) ızgarasında pullar, sırt plakaları, boğum kıvrımları, boynuz; renk, pürüz, kovuk ve ayrıntılı normal."""
from ortak import *
import kol as K, kas, cv2, numba as nb
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, gaussian_filter1d
KD = 255.  # ayrıntı sıklığı (örnek/metre)
def ara(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def gur(sek, dal, r):
    """(satır, sütun) boyutunda yumuşak gürültü; dal: (satır, sütun) dalga boyu örnek cinsinden."""
    a, b = max(4, int(sek[0] / dal[0]) + 3), max(4, int(sek[1] / dal[1]) + 3); return cv2.resize(r.normal(size=(a, b)).astype(np.float32), (sek[1], sek[0]), interpolation=cv2.INTER_CUBIC) / .75
@nb.njit(cache=True)
def serp(ps, pa, pr, sira, hs, ha, hu):
    """Değişken yarıçaplı seyrek örnekleme: aralığı r'den yakın olanı atar."""
    W = int(ha / hu) + 3; H = int(hs / hu) + 3; bas = np.full(W * H, -1, np.int64); son = np.full(len(ps), -1, np.int64); al = np.zeros(len(ps), np.bool_)
    for i in sira:
        cy, cx = int(ps[i] / hu) + 1, int(pa[i] / hu) + 1; k = int(pr[i] / hu) + 1; ok = True
        for y in range(max(cy - k, 0), min(cy + k + 1, H)):
            for x in range(max(cx - k, 0), min(cx + k + 1, W)):
                j = bas[y * W + x]
                while j >= 0 and ok:
                    if (ps[i] - ps[j]) ** 2 + (pa[i] - pa[j]) ** 2 < (.5 * (pr[i] + pr[j])) ** 2: ok = False
                    j = son[j]
                if not ok: break
            if not ok: break
        if ok: al[i] = True; c = cy * W + cx; son[i] = bas[c]; bas[c] = i
    return al
def pullar(S, A, RO, r, uz=1., binme=False):
    """S, A: örnek koordinatları (m); RO: istenen pul boyu. uz: boya uzatma. Dönüş: yükseklik (RO birimsiz), kenar uzaklığı, kimlik, yerel (x, y)."""
    a0 = A.min(); s0 = S.min(); hs, ha = S.max() - s0, A.max() - a0; rm = max(float(RO.min()), .008); n = int(3.2 * hs / uz * ha / (rm * rm) * .55) + 50; n = min(n, 260000); ps, pa = r.uniform(0, hs / uz, n), r.uniform(0, ha, n)
    sat = np.clip(((ps * uz + s0 - S[0, 0]) / (S[-1, 0] - S[0, 0]) * (S.shape[0] - 1)), 0, S.shape[0] - 1).astype(int); oran = np.array([np.interp(pa[i] + a0, A[sat[i]], np.arange(A.shape[1])) for i in range(0, n)]) if n < 4000 else None
    if oran is None:  # hızlı: satır satır ara değer
        lo, hi = A[sat, 0], A[sat, -1]; oran = np.clip((pa + a0 - lo) / np.maximum(hi - lo, 1e-6), 0, 1) * (A.shape[1] - 1)
    ic = (pa + a0 >= A[sat, 0] - .01) & (pa + a0 <= A[sat, -1] + .01); pr = RO[sat, oran.astype(int)]; ps, pa, pr = ps[ic], pa[ic], pr[ic]; al = serp(ps, pa, pr, np.argsort(pr + r.uniform(0, .3, len(pr)) * pr), hs / uz, ha, rm); C = np.stack([ps[al], pa[al]], 1); R = pr[al]
    q = np.stack([(S.ravel() - s0) / uz, A.ravel() - a0], 1); d, i = cKDTree(C).query(q, k=4, workers=3); g = d / R[i]; o = np.argsort(g, 1); g = np.take_along_axis(g, o, 1); i = np.take_along_axis(i, o, 1); k = i[:, 0]; e = (g[:, 1] - g[:, 0]) * .5; x = (q[:, 0] - C[k, 0]) / R[k]; y = (q[:, 1] - C[k, 1]) / R[k]
    s = S.shape; bin_ = None
    if binme:  # üst üste binen yuvarlak pullar: uca doğru uzanır, köke yakın olan üstte
        d, i = cKDTree(C).query(q, k=9, workers=3); XX = (q[:, :1] - C[i, 0]) / R[i]; YY = (q[:, 1:] - C[i, 1]) / R[i]; f = (np.abs(YY) / .66) ** 2.3 + (np.maximum(XX, 0) / 1.02) ** 2.1 + (np.maximum(-XX, 0) / .70) ** 2.3; onc = np.where(f < 1, C[i, 0], 1e9); j = np.argmin(onc, 1); bos = onc[np.arange(len(j)), j] > 1e8; j = np.where(bos, np.argmin(f, 1), j); al2 = lambda A_: A_[np.arange(len(j)), j]; sec = al2(C[i, 0]); us = np.where((C[i, 0] < sec[:, None] - 1e-6) & (f >= 1), f - 1, 9.).min(1)
        bin_ = dict(x=al2(XX).reshape(s), y=al2(YY).reshape(s), f=al2(f).reshape(s), no=al2(i).reshape(s), ro=R[al2(i)].reshape(s), golge=np.exp(-us / .22).reshape(s) * (~bos).reshape(s), bos=bos.reshape(s))
    return dict(bin=bin_, e=e.reshape(s), no=k.reshape(s), x=x.reshape(s), y=y.reshape(s), ro=R[k].reshape(s), n=len(R))
def yuzey_normal(X):
    ds = np.gradient(X, axis=0); du = np.gradient(X, axis=1); n = np.cross(du, ds); return n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12)
@nb.njit(fastmath=True, parallel=True)
def ortu(X, N, K_, LL, LN, KZ, H, I, zar):
    """Uzaklık alanından kısa menzilli gölgelenme."""
    n, m, _ = X.shape; A = np.ones((n, m))
    for i in nb.prange(n):
        L = LL[i, :LN[i]]
        for j in range(m):
            t = 0.; w = 1.; tw = 0.
            for a in (.012, .03, .06, .11, .18): d = K.uzak(X[i, j, 0] + N[i, j, 0] * a, X[i, j, 1] + N[i, j, 1] * a, X[i, j, 2] + N[i, j, 2] * a, K_, L, KZ[i], .004, zar, -1, H, I); t += w * max(0., 1 - max(d, 0.) / a); tw += w; w *= .72
            A[i, j] = 1 - t / tw
    return A
def isle(T, zh, tohum=77, KOLR=None, paletler={}):
    """T: kol.yuzeyler(); zh: zar haritası örnekleyici zh(xz) -> dict(renk, puruz, ao, T, H). Dönüş: [(ad, yan, dict)]"""
    CIK = []
    if KOLR is None: from zar import PALET; KOLR = PALET['kizil']['kol']
    for ti, (ad, q) in enumerate(T.items()):
        m = q['m']; LL, LN = K.aday(q['C'], q['RB'] * 1.35)
        for yan in (0, 1):
            r = np.random.default_rng(tohum + ti * 10 + yan); X0_ = q['X'][:, yan * m:(yan + 1) * m]; N0 = q['NN'][:, yan * m:(yan + 1) * m]; aoy = ortu(X0_, N0, kas.KON, LL, LN, q['KZ'], K.ZH, K.ZI, ad != 'bp'); du = np.linalg.norm(np.diff(X0_, axis=1), axis=2).sum(1); ns = int((q['t'][-1] - q['t'][0]) * q['L'] * KD); mm = max(24, int(np.percentile(du, 96) * KD * 1.05)); bu = lambda A: np.stack([cv2.resize(A[..., k].astype(np.float32), (mm, ns), interpolation=cv2.INTER_CUBIC) for k in range(A.shape[2])], -1).astype(np.float64) if A.ndim == 3 else cv2.resize(A.astype(np.float32), (mm, ns), interpolation=cv2.INTER_LINEAR).astype(np.float64)
            # köşe hizalı büyütme: kenar satırları korunsun
            gi = np.linspace(0, X0_.shape[0] - 1, ns); gj = np.linspace(0, m - 1, mm); mj, mi = np.meshgrid(gj, gi); bu = lambda A: (np.stack([cv2.remap(A[..., k].astype(np.float32), mj.astype(np.float32), mi.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE) for k in range(A.shape[2])], -1) if A.ndim == 3 else cv2.remap(A.astype(np.float32), mj.astype(np.float32), mi.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)).astype(np.float64)
            X, N = bu(X0_), birim(bu(N0)); ao = bu(aoy); t = np.interp(gi, np.arange(len(q['t'])), q['t']); u = np.interp(gj, np.arange(m), q['u']); S = np.repeat((t * q['L'])[:, None], mm, 1); a = np.concatenate([np.zeros((ns, 1)), np.cumsum(np.linalg.norm(np.diff(X, axis=1), axis=2), axis=1)], 1); a -= np.array([np.interp(0., u, a[i]) for i in range(ns)])[:, None]; au = np.abs(u)[None]; U = u[None]; sek = (ns, mm); s1 = S[:, :1]
            fr = lambda uu: bu(np.zeros((2, 2))) if 0 else None; f0 = np.interp(t, q['t'], q['F0'])[:, None]; f1 = np.interp(t, q['t'], q['F1'])[:, None]; deri = np.where(U > 0, f1, f0) * ara(.66, .96, au)  # 1: zara karışan etek
            h = np.zeros(sek); C = np.zeros(sek + (3,)); pu = np.full(sek, .52)
            if ad == 'kol':
                Lk = q['L']; sd = K.KOL_DIR * Lk; ek = np.exp(-((s1 - sd) / .20) ** 2) + np.exp(-((s1 - Lk) / .22) ** 2); ek = np.clip(ek, 0, 1); ust = ara(.60, .10, np.abs(U - .02)) if yan == 0 else 0 * U; govde = ara(.56, .06, t)[:, None]
                RO = .034 + .050 * ust * (1 - .75 * ek) * (1 - .25 * ara(sd, Lk, s1)) - .013 * ara(.6, .9, au); RO = np.broadcast_to(np.maximum(RO * (1 - .30 * ek), .017), sek); iri = np.broadcast_to(ust * (1 - ek), sek)
            elif ad == 'bp': RO = np.full(sek, .017); ek = np.exp(-((s1 - .13) / .08) ** 2); iri = np.zeros(sek)
            else:
                rl = kas.PC[ad]['r'](np.minimum(t, 1.))[:, None]; _, ua, ub, uc, _ = kas.PC[ad]['d']; ek = np.exp(-((s1 - ub * q['L']) / .15) ** 2) + .95 * np.exp(-((s1 - uc * q['L']) / .115) ** 2) + np.exp(-((s1 - ua * q['L'] - .02) / .16) ** 2); ek = np.clip(ek, 0, 1); RO = np.broadcast_to(np.maximum(.24 * rl + .0065, .0095), sek); iri = np.zeros(sek)
            P_ = pullar(S, a, RO, r, uz=1.12, binme=ad == 'kol' and yan == 0); e = P_['e']; ro = P_['ro']; no = P_['no']; kr = r.uniform(size=(P_['n'] + 1, 5)); ke = kr[no]
            kub = 1 - np.exp(-np.maximum(e, 0) / .085); eg = np.clip(.5 + .62 * P_['x'], 0, 1.2); om = np.exp(-(P_['y'] / .12) ** 2) * ara(-.55, .1, P_['x']); pul = ro * kub * (.060 + .075 * eg * (.35 + .65 * iri) + .050 * iri * om + .020 * (ke[..., 0] - .5)); pul = pul + ro * .010 * gur(sek, (6, 4), r) * iri
            guc = np.ones(sek); bg = np.zeros(sek)
            if P_['bin'] is not None:  # kolun sırtı: binen, omurgalı iri pullar; yanlara doğru çakıla döner
                q_ = P_['bin']; kb_ = r.uniform(size=(P_['n'] + 1, 4))[q_['no']]; bk = ara(.10, .55, iri); x_ = q_['x'] + .05 * gur(sek, (9, 7), r); egm = np.clip((x_ + .70) / 1.72, 0, 1); sirt = np.exp(-(q_['y'] / (.075 + .05 * (1 - egm))) ** 2) * ara(-.45, .15, x_) * ara(1.05, .55, x_); kenr = ara(1.0, .78, q_['f'])
                hb = q_['ro'] * ((.028 + .125 * egm ** 1.25 * (.75 + .5 * kb_[..., 0])) * (.55 + .45 * kenr) + .050 * sirt - .030 * (np.abs(q_['y']) / .66) ** 2 * egm + .016 * (kb_[..., 1] - .5)) * np.where(q_['bos'], .25, 1.) + q_['ro'] * .006 * np.sin(q_['x'] * 26 + 3 * kb_[..., 2]) * egm * (1 - sirt)
                pul = pul * (1 - bk) + hb * bk; bg = bk * np.clip(q_['golge'] * .9 + q_['bos'] * .7, 0, 1); kub = kub * (1 - bk) + bk * (1 - .75 * bg); e = e * (1 - bk) + bk * np.where(bg > .3, .0, .3); ke = ke * (1 - bk[..., None]) + np.stack([kb_[..., 0], kb_[..., 1], kb_[..., 2], kb_[..., 3], kb_[..., 1]], -1) * bk[..., None]; asb = bk * ara(.80, 1.0, q_['f']) * ara(.1, .5, q_['x']) + .55 * bk * sirt; P_['x'] = P_['x'] * (1 - bk) + bk * (-.2)
            else: asb = 0.
            if ad[0] == 'p':  # sırt plakaları: enine, uca doğru binen
                gl = .62 * rl + .012; sy = [float(s1[0, 0])]
                while sy[-1] < s1[-1, 0]: i = min(int((sy[-1] - s1[0, 0]) * KD), ns - 1); sy.append(sy[-1] + float(gl[i, 0]) * 1.12 * r.uniform(.66, 1.38))
                sy = np.array(sy); eg_ = S + (a / np.maximum(rl, .01)) ** 2 * rl * .30 + .0050 * gur(sek, (48, 9), r); j = np.clip(np.searchsorted(sy, eg_) - 1, 0, len(sy) - 2); x = np.clip((eg_ - sy[j]) / (sy[j + 1] - sy[j]), 0, 1); kp = r.uniform(size=(len(sy) + 1, 3)); pl = (sy[j + 1] - sy[j]) * (.080 * x ** 1.5 * ara(1., .90, x) + .02 * ara(0, .15, x)) * (.55 + .7 * kp[j, 0]); yn = np.abs(a) / np.maximum(rl, .01); gen = .74 + .30 * (kp[j, 1] - .5); pk = ara(gen + .12, gen - .12, yn) * (1 - ek ** .7) * (yan == 0) * ara(uc + .10, uc - .02, t)[:, None] * ara(.02, .06, t)[:, None] * np.where(kp[j, 2] < .06, .35, 1.); pul = pul * (1 - pk) + (pl + .003 * rl / .06) * pk; ke[..., 0] = ke[..., 0] * (1 - pk) + kp[j, 2] * pk; ke[..., 1] = ke[..., 1] * (1 - pk) + kp[j, 0] * pk; kenar = pk * ara(.62, .9, x) * ara(1.0, .95, x); bos = pk * (1 - ara(0, .10, x)); guc = guc * (1 - .0 * pk)
            else: kenar = np.zeros(sek); bos = np.zeros(sek); pk = np.zeros(sek)
            kut = ara(.02, .075, np.minimum(a[:, -1], -a[:, 0]))[:, None] if ad == 'kol' else 1.  # bilek ucundaki kutup: desen sıkışmasın
            h += pul * (1 - .80 * deri) * kut
            # boğum kıvrımları: enine derin çizgiler
            kv = np.zeros(sek); sy = s1[0, 0]; yol = .006 * gur(sek, (90, 14), r) + .012 * (a / max(np.abs(a).max(), .05)) ** 2
            C1 = np.arange(s1[0, 0], s1[-1, 0], .021); C1 = C1 + r.uniform(-.006, .006, len(C1)); g1 = r.uniform(.35, 1., len(C1)); w1 = r.uniform(.0028, .0052, len(C1)); y = S + yol; j = np.clip(np.searchsorted(C1, y), 1, len(C1) - 1); 
            for jj in (j - 1, j): kv = np.maximum(kv, g1[jj] * np.exp(-((y - C1[jj]) / w1[jj]) ** 2))
            kv = kv * ek * (.45 + .55 * ara(.95, .5, au)); h -= .0036 * kv * (1 - .5 * deri); h += .0020 * ek * gur(sek, (7, 26), r) * (1 - deri)
            h += .0011 * gur(sek, (70, 5), r) * ara(.35, .75, au) * (1 - ek) + .0004 * gur(sek, (3, 3), r)  # boyuna ince buruşuk
            # boynuz: başparmak pençesi ve parmak tırnakları
            tk = K.BP_KOK if ad == 'bp' else 1.0 if ad[0] == 'p' else 9.; boy = ara(tk - (.012 if ad == 'bp' else .0012), tk + (.012 if ad == 'bp' else .0012), t)[:, None] * np.ones(sek); ic = np.clip((t[:, None] - tk) / (q['t'][-1] - tk), 0, 1) if tk < 5 else np.zeros((ns, 1))
            if tk < 5: h = h * (1 - boy) + boy * (.0011 * gur(sek, (160, 3.2), r) + .0009 * np.sin(S * 2 * np.pi / (.030 if ad == 'bp' else .016) + 1.5 * gur(sek, (200, 20), r)) * (1 - ic) + .0005 * gur(sek, (5, 3), r)); h += .0035 * np.exp(-((t[:, None] - tk) * q['L'] / .012 + 1.2) ** 2)
            Xd = X + N * h[..., None]; n1, n0 = yuzey_normal(Xd), yuzey_normal(X); sg = np.sign((n0 * N).sum(-1, keepdims=True)); Nd = birim(N + (n1 - n0) * sg * 1.0)
            # kovuk: ince ölçekli çukurlar
            b1 = gaussian_filter(h, 2.2); b2 = gaussian_filter(h, 7); cuk = np.clip((b1 - h) / .0016, 0, 1) * .5 + np.clip((b2 - h) / .003, 0, 1) * .4; dik = np.exp(-np.maximum(e, 0) / .05) * (1 - pk)
            # renk: köze yakın kara; pul ortası koyu, kenarı aşınmış, aralar kan kırmızısı
            ge = gur(sek, (260, 60), r); in_ = gur(sek, (40, 16), r); kar_ = np.clip(.30 + .40 * (ke[..., 1] - .5) + .22 * ge + .10 * in_ - .15 * ust if ad == 'kol' else .22 + .45 * (ke[..., 1] - .5) + .22 * ge + .10 * in_, 0, 1)
            ar_ = np.clip(dik + bos * .7 + .35 * kv, 0, 1) * .75; as_ = np.clip((kenar * .55 + ara(.10, .32, P_['x']) * ara(.02, .10, e) * (1 - pk) * (.18 + .30 * iri) + .32 * ek * kub * (1 - kv) + asb * .75) * np.clip(.65 + .5 * in_ + .6 * (ke[..., 2] - .5), 0, 1.2), 0, 1); pu = .50 + .10 * dik + .05 * (ke[..., 3] - .5) - .10 * as_ + .05 * kv + .03 * in_
            if tk < 5:
                kem = np.array([.33, .215, .125]); kar = np.array([.012, .0095, .0095]); kc = kem + (kar - kem) * np.clip(ara(.0, .62, ic + .06 * gur(sek, (60, 4), r)), 0, 1)[..., None]; kc = kc * (1 + .22 * gur(sek, (200, 3), r))[..., None]; kc = np.clip(kc, .006, 1); pu = pu * (1 - boy) + (.33 + .05 * gur(sek, (30, 4), r)) * boy; cuk = cuk * (1 - .6 * boy)
            z = zh(X[..., [0, 2]]); d3 = deri[..., None]
            def renkle(KR_, zr):
                koyu, orta, asi, aral, omuz = [np.array(x_) for x_ in KR_]; c = koyu + (orta - koyu) * kar_[..., None]
                if ad == 'kol': c = c + (omuz * (.62 + .75 * ke[..., 1])[..., None] - c) * (govde * (1 - .45 * ust))[..., None]  # omuza yakın gövdenin rengi
                c = c + (aral - c) * ar_[..., None]; c = c + (asi - c) * (as_ * .55)[..., None]
                if tk < 5: c = c * (1 - boy[..., None]) + kc * boy[..., None]
                return np.clip(c, .003, 1) * (1 - d3) + zr * d3
            c = renkle(KOLR, z['renk']); ek_r = {'renk_' + p_: renkle(k_, z['renk_' + p_]).astype(np.float32) for p_, k_ in paletler.items()}
            pu = pu * (1 - deri) + z['puruz'] * deri; Ts = z['T'] * deri ** 2; AO = np.clip(ao * (1 - cuk), .08, 1); AO = AO * (1 - deri) + np.minimum(AO, z['ao']) * deri
            CIK.append((ad, yan, dict(t=t, u=u, X=X, Xd=Xd, N=Nd, renk=c, puruz=np.clip(pu, .2, .9), ao=AO, T=Ts, kovuk=np.clip(1 - 1.05 * cuk - .35 * dik, 0, 1) * (1 - deri) + z['kovuk'] * deri, **ek_r)))
    return CIK
def zar_ornek(harita=B + 'zar_harita.npz', paletler=()):
    """Zar haritasından (x, z) örnekleyici."""
    R = np.load(harita); M = PX * 2; A = {k: R[k].astype(np.float32) for k in ('renk', 'puruz', 'ao', 'kovuk')}; A['T'] = np.exp(-R['tau'].astype(np.float32))
    if paletler:
        from zar import boyama; bi = {k[2:]: R[k] for k in R.files if k[:2] == 'b_'}
        for p in paletler: A['renk_' + p] = boyama(bi, p)
    from yuzey import genislet
    def f(q):
        x = ((q[..., 0] - X0) * M - .5).astype(np.float32); y = ((q[..., 1] - Z0) * M - .5).astype(np.float32); return {k: cv2.remap(a, x, y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float64) for k, a in A.items()}
    return f
def ag(q):
    """Ayrıntılı ızgaradan yoğun ağ."""
    n, m = q['Xd'].shape[:2]; a = (np.arange(n - 1)[:, None] * m + np.arange(m - 1)[None]).ravel(); return q['Xd'].reshape(-1, 3), np.concatenate([np.stack([a, a + m, a + 1], 1), np.stack([a + 1, a + m, a + m + 1], 1)])
if __name__ == '__main__':
    import time, pickle; nb.set_num_threads(3); t = time.time(); T = K.yuzeyler(1.); print('yontu', round(time.time() - t, 1)); L = isle(T, zar_ornek()); print('deri', round(time.time() - t, 1), sum(q['X'].shape[0] * q['X'].shape[1] for *_, q in L)); pickle.dump(L, open(B + 'deri.pkl', 'wb'))
    from vekil import birlestir, ayna
    v, f = birlestir([(lambda vf: (vf[0], vf[1][:, ::-1] if yan == 0 else vf[1]))(ag(q)) for _, yan, q in L]); c = np.concatenate([(q['renk'] * (.3 + .7 * q['ao'][..., None])).reshape(-1, 3) for *_, q in L]); p = np.concatenate([q['puruz'].ravel() for *_, q in L]); a, b = ayna(v, f); v, f = birlestir([(v, f), (a, b)]); np.savez(B + 'kol_yuksek.npz', v=v.astype(np.float32), f=f.astype(np.int32), renk=np.tile(c, (2, 1)).astype(np.float32), puruz=np.tile(p, 2).astype(np.float32), tur='govde'); print('üçgen', len(f))
