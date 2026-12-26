"""Yavru ejderhanın gövdesi: yetişkin ağın bebek yüzlü, tombul biçimi -> veri/ejder_yavru.kkv ve S/ejder/yavru.json
Aynı UV, üçgen ve dokular. Yavrunun eklem yerleri J ve kemik başına 3x4 oran matrisi B dosyanın 'bilgi' bölümünde; köşeler o çarpımdan SONRA istenen biçim çıksın diye geriye çözülür: p = M^-1 (hedef - t).
Göz küresi (bölge 7) yetişkin yerinde kalır: göz deseni gölgelendiricide dinlenme yerinden çizilir.   python yavru.py [--deneme] [--resim cikti.png] [--doku] [--poz dur,uyu58,agiz,tunek] [--aci ...]"""
import sys, os, re, json, numpy as np, scipy.sparse as sp, scipy.sparse.linalg as spl; from ortak import *; from scipy.spatial import cKDTree; from scipy.spatial.transform import Rotation as Ro
SV = os.environ.get('SURUM', '')  # deneme: eski ara dosyalarla (oyun_v2.npz gibi)
def kay(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# kemik öbeği: [kalınlık, boy] ya da tek oran, kemiğin kendi ekseninde; çocuğun eklem yeri ananın oranıyla taşınır
ORAN = dict(kafa=[1.98, 1.22], cene=[1.90, 1.22], dil=[1.6, 1.1], goz=3.79, kapak=3.0, boyun1=[1.10, .46], boyun2=[1.16, .42], boyun3=[1.22, .40], boyun4=[1.30, .38], boyun5=[1.40, .38], boyun6=[1.52, .44], gogus=[1.22, .72], kok=[1.32, .70], bel=[1.26, .70], kalca=[1.16, .74], kuyruk=[1.14, .44],
    kol=[1.12, .50], onkol=[1.12, .50], bilek=1.05, p1=[1.2, .46], p2=[1.2, .46], p3=[1.2, .48], p4=[1.2, .50], basparmak=.9, on1=[1.36, .66], on2=[1.46, .58], on3=[1.50, .54], onp=1.26, ar1=[1.32, .68], ar2=[1.48, .58], ar3=[1.54, .54], arp=1.26)
# baş biçimi: baş ekleminden, yavru ölçüsünde metre (x yana, y yukarı, öne -z); [merkez, yarıçaplar]
YUZ = dict(tas=((0, .27, -.56), (.79, .69, .71)), burun=((0, -.23, -1.17), (.42, .29, .43)), yanak=((.40, -.25, -.68), (.42, .38, .46)), cene=((0, -.47, -.85), (.42, .27, .55)), delik=((.13, -.07, -1.51), (.07, .06, .07)))
GOZ = dict(yer=(.37, .19, -1.00), don=14., egim=17., yat=58., alt=30., geri=.60, asagi=.06, kalin=1.07, us=.55, ac=(24, 11, 0, 1), kal=(1.11, 1.10, 1.05, .91), agir=(.30, .66, 1, 1))  # göz: merkez, içe dönüş, kapak aralığı (derece), kapak ekleminin küre merkezinden geriye ve aşağı payı (yarıçap katı)
AGIZ = dict(eksen=-.80, uc=76., on=-.37, orta=-.42, kose=-.27, ic=.012)  # dudak çizgisi: ön, orta, köşe yüksekliği
A = dict(boynuz=.30, boynuz_kal=.62, yan_boynuz=.32, dis=.14, dis_ic=.06, kopek_dis=.40, tirnak=.50, levha=.50, levha_kal=1.35, yaprak=.62, gobek=.17, yag=.045)
def bul(Y, a):
    a = re.sub(r'_[rl]$', '', a)
    for k in (a, re.sub(r'[abc]$', '', a), re.sub(r'\d+$', '', a)):
        if k in Y: return Y[k]
    return 1
def iskelet(Y):
    """Yavrunun eklem yerleri J ve yetişkin dinlenmesinden yavru dinlenmesine 3x4 matrisler (R, T)."""
    n = len(AD); J = np.zeros((n, 3)); R = np.zeros((n, 3, 3)); T = np.zeros((n, 3)); SONRA = dict(kok='bel', gogus2='boyun1', kalca='kuyruk1'); BAS = ('kafa', 'cene', 'dil1', 'dil2')
    for i, a in enumerate(AD):
        q = bul(Y, a); r, l = q if isinstance(q, (list, tuple)) else (q, q); d = np.array([0, 0, 1.])
        if r != l:
            if a in BAS: c = EK[i] + [0, 0, -1]
            elif a in SONRA: c = EK[NO[SONRA[a]]]
            else: k = [j for j in range(n) if ANA[j] == i]; c = EK[k[0]] if k else UC.get(re.sub(r'^(p\d)c', r'\1', a), UC.get(a))
            d = bir(np.asarray(c) - EK[i]) if c is not None else d
        R[i] = np.eye(3) * r + (l - r) * np.outer(d, d); j = ANA[i]; J[i] = EK[i] if j < 0 else J[j] + R[j] @ (EK[i] - EK[j]); J[i] = R[i] @ EK[i] if j < 0 else J[i]
    H = J[NO['kafa']]
    for s, k in ((1, 'r'), (-1, 'l')):  # iri göz: yeri ve bakışı yüz biçimine göre, hafif içe dönük; kapak eklemi küre merkezinin gerisinde
        g, p = NO['goz_' + k], NO['kapak_' + k]; J[g] = H + np.array(GOZ['yer']) * [s, 1, 1]; R[g] = Ro.from_euler('y', s * GOZ['don'], degrees=True).as_matrix() * bul(Y, 'goz'); yy = goz_ekseni()[0]; yt = bir(yy * [1, 0, 1]); J[p] = J[g] - (yt * [s, 1, 1] * GOZ['geri'] + [0, GOZ['asagi'], 0]) * RG * bul(Y, 'goz')
    for i in range(n): T[i] = J[i] - R[i] @ EK[i]
    for a in ('cene', 'dil1', 'dil2', 'kapak_r', 'kapak_l'): R[NO[a]], T[NO[a]] = R[NO['kafa']], T[NO['kafa']]  # başın bütün kemikleri aynı oran: ağırlık karışımı temiz kalır (biçimi köşeler taşır)
    return J, R, T
RG = .0845; YON = np.array([.799, .060, -.599])  # yetişkin göz küresinin yarıçapı ve bakış ekseni
def goz_ekseni():
    """Sağ gözün yavrudaki bakış ekseni yy, yatay ss (öne/içe), dikey ww."""
    yy = bir(Ro.from_euler('y', GOZ['don'], degrees=True).as_matrix() @ YON); ss = bir(np.cross([0, 1, 0], yy)); return yy, ss, np.cross(yy, ss)
def lbs(v, kb, ka, R, T): M = np.einsum('nk,nkab->nab', ka, R[kb]); t = np.einsum('nk,nka->na', ka, T[kb]); return np.einsum('nab,nb->na', M, v) + t, M, t
def yum(a, b, k): h = np.clip(k - np.abs(a - b), 0, None) / k; return np.minimum(a, b) - h * h * k / 4
def elips(p, c, r): q = (p - c) / np.asarray(r); k0 = np.linalg.norm(q, axis=1); return k0 * (k0 - 1) / np.maximum(np.linalg.norm(q / np.asarray(r), axis=1), 1e-9)
def alan(p, rb):
    """Bebek başının işaretli uzaklığı (baş ekleminden, bakışık)."""
    a = np.array(p, float); a[:, 0] = np.abs(a[:, 0]); d = yum(yum(elips(a, *YUZ['burun']), elips(a, *YUZ['cene']), .22), elips(a, *YUZ['yanak']), .24); d = yum(d, elips(a, *YUZ['tas']), .20); d = yum(d, elips(a, *YUZ['delik']), .10); return yum(d, np.linalg.norm(a - GOZ['yer'], axis=1) - rb * GOZ['kalin'], .10)
def izdus(p, rb, tur=8, en=.12, pay=0.):
    p = p.copy(); h = 1e-3
    for _ in range(tur): d = alan(p, rb) + pay; g = np.stack([(alan(p + h * e, rb) - alan(p - h * e, rb)) / (2 * h) for e in np.eye(3)], 1); p -= (np.clip(d, -en, en) / np.maximum((g * g).sum(1), .3))[:, None] * g
    return p
def dudak_cizgisi(rb, n=80):
    """Sağ köşeden öne dudak çizgisi (baş ekleminden): yüksekliği verilen eğride yüzeye oturur."""
    s = np.linspace(0, 1, n); ps = np.radians(AGIZ['uc']) * (1 - s); y = np.interp(s, [0, .18, .5, .82, 1], [AGIZ['kose'], AGIZ['kose'] * .55 + AGIZ['orta'] * .45, AGIZ['orta'], AGIZ['on'] * .7 + AGIZ['orta'] * .3, AGIZ['on']]); from scipy.ndimage import gaussian_filter1d as gf; y = gf(y, 4, mode='nearest'); o = np.stack([np.zeros(n), y, np.full(n, AGIZ['eksen'])], 1); yon = np.stack([np.sin(ps), np.zeros(n), -np.cos(ps)], 1); u = np.linspace(.02, 1.6, 240); D = np.array([alan(o + yon * k, rb) for k in u]); j = np.array([np.nonzero(D[:-1, i] < 0)[0].max() for i in range(n)]); a, b = D[j, np.arange(n)], D[j + 1, np.arange(n)]; r = u[j] + (u[1] - u[0]) * a / (a - b) - AGIZ['ic']; q = o + yon * r[:, None]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; return l / l[-1], q
def bicim(d, Y):
    import goz_yama; J, R, T = iskelet(Y); v = d['v'].astype(float); kb, ka = d['kb'], d['ka'].astype(float); ka = ka / ka.sum(1, keepdims=True); W = yogun(kb, ka); bo, no, g = d['bolge'], d['no'], d['grup']; H = J[NO['kafa']]; rb = RG * bul(Y, 'goz')
    Q, _, _ = lbs(v, kb, ka, R, T); P0 = Q.copy(); top = lambda *q: W[:, [NO[a] for a in q]].sum(1); bas = top('kafa', 'cene', 'dil1', 'dil2', 'kapak_r', 'kapak_l')
    # 1) baş kabaca kısalır: burun ucu yeni burnun ucuna
    zg = H[2] + GOZ['yer'][2]; u = zg - Q[:, 2]; ucz = u[bas > .9].max(); uc = -(YUZ['burun'][0][2] - YUZ['burun'][1][2]) + GOZ['yer'][2]; kis = lambda z: np.where(zg - z > 0, zg - uc * ((zg - z) / ucz) ** .9 * np.sign(np.maximum(zg - z, 0)), z); Q[:, 2] = np.where(u > 0, Q[:, 2] * (1 - bas) + zg * bas - uc * np.clip(u / ucz, 0, None) ** .9 * bas, Q[:, 2])
    # 2) benzersiz deri köşeleri: hedef yüzeye yaklaşan, dudak ve kapak halkaları sabit yumuşak yüzey
    dr = np.load(IS + f'deri{SV}.npz'); N = len(dr['v']); ilk = np.full(N, -1); de = np.nonzero(no < 0)[0]; ilk[g[de][::-1]] = de[::-1]; x = Q[ilk]; pre = x.copy(); b_, F = bas[ilk], dr['f']; bd = np.zeros((N, 10), bool); bd[g[de], bo[de]] = True; E = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0); Adj = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (N, N)).tocsr(); Adj = Adj + Adj.T; deg = np.asarray(Adj.sum(1)).ravel(); L = (sp.diags(1 / deg) @ Adj - sp.eye(N)).tocsr(); agz = bd[:, 6]
    sabit = {}; dkap = {}; cen = top('cene')[ilk]; dudak = np.zeros(N, bool); ls, lq = dudak_cizgisi(rb)
    # dudak: ağız içi ile dış derinin ortak kenarları boyunca yürünür (üst orta -> köşe -> alt orta)
    ou = d['f'][(no[d['f']] < 0).all(1)]; ic6 = (bo[ou] == 6).all(1); an = lambda t: np.unique(np.sort(np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]], 1) @ np.array([N, 1])); ke = np.intersect1d(an(g[ou[ic6]].astype(np.int64)), an(g[ou[~ic6]].astype(np.int64))); kom = {}
    for e in ke: kom.setdefault(int(e // N), []).append(int(e % N)); kom.setdefault(int(e % N), []).append(int(e // N))
    orta = [i for i in kom if abs(x[i, 0]) < 1e-6]; bas_ = min(orta, key=lambda i: cen[i])
    for S_ in (1, -1):
        yol = [bas_, next(j for j in kom[bas_] if x[j, 0] * S_ > 1e-6)]
        while abs(x[yol[-1], 0]) > 1e-6: yol.append(next(j for j in kom[yol[-1]] if j != yol[-2]))
        yol = np.array(yol); kz = int(np.argmin(np.abs(cen[yol] - .5)))
        for o, dy in ((yol[:kz + 1][::-1], .002), (yol[kz:], -.002)):
            q = pre[o]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, [0, 2]], axis=0), axis=1))]; l /= l[-1]; y = np.stack([np.interp(l, ls, lq[:, k]) for k in range(3)], 1) + H; y[1:, 1] += dy; y[:, 0] *= S_; y[np.abs(x[o, 0]) < 1e-6, 0] = 0; sabit.update(zip(o.tolist(), y))
            wc = np.where(np.arange(len(o)) == 0, .5, np.where(dy > 0, .5 * (1 - kay(0, .16, l)), .5 + .5 * kay(0, .16, l))); dkap.update(zip(o.tolist(), wc))
    dudak[list(dkap)] = True
    # göz kapağı halkaları: önce KAPALI biçim tasarlanır (üst kenar alt kenara oturur), açık biçim 58 derecelik dönüşün tersinden
    hal, c, y0, s0, w0, Rg = goz_yama.halkalar(20); ag = cKDTree(dr['v']); C = J[NO['goz_r']]; PV = J[NO['kapak_r']]; yy, ss, ww = goz_ekseni(); eg_ = np.radians(GOZ['egim']); ss, ww = ss * np.cos(eg_) + ww * np.sin(eg_), ww * np.cos(eg_) - ss * np.sin(eg_); K58 = Ro.from_rotvec(bir(np.array([-.64, 0, -.77])) * np.radians(58)).as_matrix(); kap = {}
    def yon(a, e): return np.cos(e)[:, None] * (np.cos(a)[:, None] * yy + np.sin(a)[:, None] * ss) + np.sin(e)[:, None] * ww
    acik = lambda y, w: np.stack([np.linalg.solve((1 - q) * np.eye(3) + q * K58, p_ - q * (PV - K58 @ PV)) for p_, q in zip(y, w)]); kapali = lambda x_, w: (1 - w[:, None]) * x_ + w[:, None] * ((x_ - PV) @ K58.T + PV)
    from scipy.ndimage import gaussian_filter1d as gf, maximum_filter1d as mf
    for k, (X_, da, rk, wk) in enumerate(zip(hal, GOZ['ac'], GOZ['kal'], GOZ['agir'])):
        i = ag.query(X_)[1]; q = X_ - c; th = np.arctan2(q @ w0, q @ s0); t = np.cos(th); ust = np.sin(th) > 1e-6; ek = np.sqrt(np.clip(1 - t * t, 0, 1)); az = np.radians(GOZ['yat'] + da * .6) * t; w1 = np.where(ust, ek ** GOZ['us'], 0); w = w1 * wk; y = C + rb * rk * yon(az, -np.radians(GOZ['alt'] + da) * ek)
        if k >= 2: y[ust] = acik(C + rb * (1.10 if k == 2 else .92) * yon(az, -np.radians(GOZ['alt'] + (4 if k == 2 else 8)) * ek), w)[ust]
        else:  # üstte: açık kenarın üstünde, kapalıyken de kürenin dışında; bütün çevrede başın yüzeyinden içeride değil. Yarıçap halka boyunca yumuşar
            d_ = acik(C + rb * 1.10 * yon(np.radians(GOZ['yat']) * t, -np.radians(GOZ['alt'] + 4) * ek), w1) - C; el0 = np.arcsin(np.clip(bir(d_) @ ww, -1, 1)); e1 = np.where(ust, np.clip(el0 + np.radians(da) * (.35 + .65 * ek), -1.4, np.radians(84)), -np.radians(GOZ['alt'] + da) * ek); yn_ = yon(az, e1); ro = np.full(len(X_), 1 + (rk - 1) * .6); ro[ust] = rk
            for r_ in np.arange(1.04, 1.42, .01):
                y_ = C + rb * r_ * yn_; g1 = (np.linalg.norm(kapali(y_, w) - C, axis=1) / rb < 1.13) & ust; g2 = alan(y_ - H, rb) < 0; ro = np.where(g1, np.maximum(ro, r_ + .01), ro); ro = np.where(g2, np.maximum(ro, 1.04 + (r_ - 1.03) * (1 if k == 0 else .5)), ro)
            ro = gf(np.maximum(mf(ro, 3, mode='wrap'), ro), 1.1, mode='wrap'); y = C + rb * ro[:, None] * yn_
        sabit.update(zip(i.tolist(), y)); sabit.update(zip(dr['es'][i].tolist(), y * [-1, 1, 1])); kap.update(zip(i.tolist(), zip(['kapak_r'] * 20, w))); kap.update(zip(dr['es'][i].tolist(), zip(['kapak_l'] * 20, w)))
    icm = ag.query((c + y0 * -.1 * Rg)[None])[1][0]; sabit[int(icm)] = C; sabit[int(dr['es'][icm])] = C * [-1, 1, 1]
    # gövde: göbek ve bebek yağı
    n = normal(x, F); gv = (top('kok', 'bel', 'gogus1', 'gogus2'))[ilk]; bc = top(*[a for a in AD if re.match(r'(on|ar)[123]_', a)])[ilk]; al = np.clip(-(x[:, 1] - .1), 0, None); gz = np.exp(-((x[:, 2] - .1) / 1.4) ** 2); hd = x + n * (A['yag'] * (gv + 1.2 * bc))[:, None]; hd[:, 1] -= A['gobek'] * al * gv * gz; hd[:, 0] *= 1 + A['gobek'] * .8 * gv * gz * kay(.9, -.6, x[:, 1])
    prm = top(*[a for a in AD if re.match(r'(on|ar)p\d', a)])[ilk]; be = kay(.45, .97, b_) * ~agz; duz = 60 * kay(.35, .95, b_) + 14 * gv * (1 - b_) + 7 * bc + 5 * np.clip(1 - b_ - gv - bc - prm, 0, 1) + .6 * prm; duz[agz] = 25; mu = np.where(agz, .002, 1.); om = np.unique(dr['omuz'])
    for i in om: sabit.setdefault(int(i), x[i])
    di = np.nonzero(dudak)[0]; dy_ = np.array([sabit[int(i)] for i in di]); af = [np.linalg.lstsq(np.stack([pre[di, k], np.ones(len(di))], 1), dy_[:, k], rcond=None)[0] for k in range(3)]; af[1] = np.array([.8, dy_[:, 1].mean() - .8 * pre[di, 1].mean()]); af[0][1] = 0; pra = np.stack([pre[:, k] * af[k][0] + af[k][1] for k in range(3)], 1)
    for S_ in (1, -1): ks = (lq[0] + H) * [S_, 1, 1]; w_ = np.exp(-(np.linalg.norm(pra - ks, axis=1) / .20) ** 2); pra = pra + w_[:, None] * np.array([-.07 * S_, 0, .16])  # ağız köşesinde iç duvar arkada kalır
    sb = np.zeros(N, bool); si = np.array(list(sabit)); sb[si] = True; sr = np.nonzero(~sb)[0]; LA = sp.diags(np.sqrt(duz)) @ L; hl = np.where(agz[:, None], LA @ pra, 0); hd[agz] = pra[agz]; xs = np.array(list(sabit.values())); x[si] = xs; hd[si] = xs
    for tur in range(7):
        hb = hd * (1 - be[:, None]) + (izdus((x if tur else hd) - H, rb) + H) * be[:, None]
        if tur: ig = np.nonzero(agz & ~sb)[0]; y = x[ig] - H; dd = alan(y, rb) + np.where(cen[ig] < .5, .08, .09); disa = dd > 0; g_ = izdus(y, rb) - y; g_ /= np.maximum(np.linalg.norm(g_, axis=1, keepdims=True), 1e-6); g_ *= np.where(alan(y, rb) > 0, 1, -1)[:, None]; hb[ig] = np.where(disa[:, None], x[ig] + g_ * dd[:, None], x[ig]); mu[ig] = np.where(disa, 3., .02)
        if tur: dg = np.minimum(np.linalg.norm(x - C, axis=1), np.linalg.norm(x - C * [-1, 1, 1], axis=1)) / rb; mu = np.where(agz, mu, .03 + .97 * kay(1.10, 1.45, dg))  # gözün çevresi halkaların yumuşak devamı
        K_ = (LA.T @ LA + sp.diags(mu)).tocsr(); rhs = LA.T @ hl + mu[:, None] * hb; x[sr] = spl.spsolve(K_[sr][:, sr].tocsc(), rhs[sr] - K_[sr][:, si] @ xs)
    ig = np.nonzero(agz & ~sb)[0]; y = x[ig] - H; dd = alan(y, rb); m = dd > -.055; x[ig[m]] = izdus(y[m], rb, pay=.055) + H  # ağız içi derinin dışına taşmaz
    Q[de] = x[g[de]]
    # 3) sert parçalar kökünden küçülür, derinin kaymasıyla gider
    ag2 = cKDTree(P0[de]); fark = Q - P0; zem = agz & (cen > .5); az_ = cKDTree(P0[ilk][zem]); fz = (x - P0[ilk])[zem]
    for k in np.unique(no[no >= 0]):
        m = np.nonzero(no == k)[0]; b = bo[m[0]]; p = P0[m]
        if b == 7: continue
        if b == 6: uz, i = az_.query(p, 24); w = np.exp(-(uz / .25) ** 2) + 1e-6; q = p + (fz[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1); o = q.mean(0); Q[m] = o + (q - o) * [.85, .8, .85] + [0, .02, .03]; continue
        uz, i = ag2.query(p); s = np.argsort(uz)[:5]; kok = p[s].mean(0); yeni = kok + fark[de[i[s]]].mean(0); e = bir(p[np.argmax(np.linalg.norm(p - kok, axis=1))] - kok); q = p - kok; a = q @ e; dik = q - a[:, None] * e; buyuk = np.ptp(v[m], axis=0).max()
        if b == 2: l, r = (A['boynuz'], A['boynuz_kal']) if buyuk > 1.2 else (A['yan_boynuz'], .9)
        elif b == 4: q_ = A['kopek_dis'] if buyuk > .155 and P0[m, 1].mean() > kok[1] - 9 and W[m[0], NO['kafa']] > .5 else A['dis']; l, r = q_, q_ * 1.25
        elif b == 5: l, r = A['tirnak'], .92
        else: l, r = (A['yaprak'], A['yaprak'] * 1.1) if buyuk > 1.4 else (A['levha'], A['levha_kal'])
        if b == 4 and l < A['kopek_dis']: yeni = yeni + bir(H + [0, 0, AGIZ['eksen']] - yeni) * [1, 0, 1] * A['dis_ic']  # küçük dişler ağız kapalıyken görünmez
        if b == 4: a = np.where(a < 0, a * .3, a)
        if b == 2: ic = a < 0; a = np.where(ic, a * .35 / max(l, 1e-6), a); r = np.where(ic, r * .7, r)[:, None]; yeni = yeni - e * .03
        Q[m] = yeni + a[:, None] * e * l + dik * (np.array([r, .8, .8]) if b == 3 and buyuk <= 1.4 else r)
    for i, (ad, w) in kap.items(): m = np.nonzero((g == i) & (no < 0))[0]; W[m] = 0; W[m, NO[ad]] = w; W[m, NO['kafa']] = 1 - w  # kapak halkalarının kendi ağırlıkları
    for i, w in dkap.items(): m = np.nonzero((g == i) & (no < 0))[0]; W[m] = 0; W[m, NO['cene']] = w; W[m, NO['kafa']] = 1 - w  # ağız köşesi iki çeneye eşit bağlı
    kb2, ka2 = agirlik4(W); _, M, t = lbs(v, kb2, ka2, R, T); return Q, J, R, T, M, t, kb2, ka2
def yap():
    d = dict(np.load(IS + f'oyun{SV}.npz')); Y = ORAN; Q, J, R, T, M, t, kb2, ka2 = bicim(d, Y); d['kb'], d['ka'] = kb2, ka2; g = d['grup']; f = d['f']; no = d['no']; n = np.zeros_like(Q); m = no < 0; fd = f[m[f].all(1)]; nd = int(m.sum()); n[:nd] = normal(Q[:nd], fd, g[:nd] * 2 + (d['bolge'][:nd] == 6));  # dudakta dış ve iç yüz ayrı
    fp = f[~m[f].all(1)] - nd
    # parçalar: kenarda ayrık normaller korunur (ada başına)
    gp = np.unique(np.concatenate([np.round(Q[nd:], 5), d['ada'][nd:, None]], 1), axis=0, return_inverse=True)[1].ravel(); n[nd:] = normal(Q[nd:], fp, gp); tg = teget(Q, f, d['uv'], n); Mi = np.linalg.inv(M); goz = d['bolge'] == 7
    p = np.einsum('nab,nb->na', Mi, Q - t); np_ = bir(np.einsum('nab,nb->na', Mi, n)); tp = bir(np.einsum('nab,nb->na', Mi, tg[:, :3])); p[goz] = (d['v'][goz] - (mz := np.array([.27, 2.06, -6.78]) * np.stack([np.sign(d['v'][goz, 0]), np.ones(goz.sum()), np.ones(goz.sum())], 1))) * .962 + mz; np_[goz] = d['n'][goz]; tp[goz] = d['teg'][goz, :3]; Q[goz] = np.einsum('nab,nb->na', M[goz], p[goz]) + t[goz]; n[goz] = bir(np.einsum('nab,nb->na', M[goz], np_[goz]))
    o = {**d, 'v': p, 'n': np_, 'teg': np.concatenate([tp, tg[:, 3:]], 1)}; return o, dict(Q=Q, n=n, J=J, R=R, T=T, Y=Y)
def poz_matris(J, R, T, q, tt):
    """Yavru iskeletinde poz x oran."""
    n = len(AD); L = Ro.from_quat(q).as_matrix(); G = np.zeros((n, 3, 3)); K_ = np.zeros((n, 3)); A2, B2 = np.zeros((n, 3, 3)), np.zeros((n, 3))
    for i in range(n):
        a = ANA[i]
        if a < 0: G[i] = L[i]; K_[i] = J[i] + tt[i]
        else: G[i] = G[a] @ L[i]; K_[i] = K_[a] + G[a] @ (J[i] - J[a] + tt[i])
        x = K_[i] - G[i] @ J[i]; A2[i] = G[i] @ R[i]; B2[i] = G[i] @ T[i] + x
    return A2, B2
def poz_al(ad):
    import poz
    if ad[:3] == 'uyu': q, tt = poz.elle({}); ax = bir(np.array([-.64, 0, -.77])); q[NO['kapak_r']] = Ro.from_rotvec(ax * np.radians(float(ad[3:]))).as_quat(); q[NO['kapak_l']] = Ro.from_rotvec(ax * [1, -1, -1] * np.radians(float(ad[3:]))).as_quat(); return q, tt
    if ad == 'agiz': return poz.elle({'cene': (-32, 0, 0), 'dil1': (8, 0, 0)})
    return poz.hareket(ad) if ad != 'dur' else poz.elle({})
def resim(o, z, cikti, pozlar, aci, doku=False, en=620, sut=None, oran=.8):
    import gor, poz, cv2, kanat_yaz; bo = o['bolge']; dk = cv2.imread(VERI + 'ejder_govde_renk.png')[:, :, ::-1] / 255. if doku else None; RN = np.array([[.62, .16, .12], [.64, .18, .13], [.30, .24, .20], [.35, .2, .15], [.75, .7, .6], [.2, .17, .15], [.6, .22, .2], [.75, .5, .05], [.78, .6, .38]])[bo]
    if dk is not None: RN = dk[np.clip((o['uv'][:, 1] * 2048).astype(int), 0, 2047), np.clip((o['uv'][:, 0] * 2048).astype(int), 0, 2047)] ** 2.2 * 1.6 + .01
    d0 = bir(o['v'] - np.array([.27, 2.06, -6.78]) * np.stack([np.sign(o['v'][:, 0]), np.ones(len(bo)), np.ones(len(bo))], 1)); ax = np.stack([np.sign(o['v'][:, 0]) * YON[0], np.full(len(bo), YON[1]), np.full(len(bo), YON[2])], 1); co = (d0 * ax).sum(1); m = bo == 7; RN[m] = np.where(co[m, None] > .93, .01, np.where(co[m, None] > .72, [[.85, .45, .04]], [[.12, .06, .04]]))  # göz: gözbebeği, iris
    k = kanat_yaz.yukle(); C = []; rk = np.where(k['tur_v'][:, None] > 0, [[.75, .28, .10]], [[.40, .14, .10]])
    for ad in pozlar:
        A2, B2 = poz_matris(z['J'], z['R'], z['T'], *poz_al(ad)); y, _ = poz.deri(o['v'], None, o['kb'], o['ka'], A2, B2); n = bir(np.einsum('nab,nb->na', np.einsum('nk,nkab->nab', o['ka'], A2[o['kb']]), o['n'])); P = [dict(v=y, f=o['f'], n=n, renk=RN, tel='--tel' in sys.argv)]
        for s in (1, -1): kb = k['kb'] if s > 0 else AYNA[k['kb']]; y, _ = poz.deri(k['v'] * [s, 1, 1], None, kb, k['ka'], A2, B2); P.append(dict(v=y, f=k['f'] if s > 0 else k['f'][:, ::-1], renk=rk, cift=True))
        gor.ciz(IS + '_y.png', P, aci, en=en, sut=sut or len(aci), oran=oran); im = cv2.imread(IS + '_y.png'); cv2.putText(im, ad, (8, 34), 0, .55, (120, 220, 255), 1, cv2.LINE_AA); C.append(im)
    cv2.imwrite(cikti, np.concatenate(C))
def al(ad, yok): return sys.argv[sys.argv.index(ad) + 1] if ad in sys.argv else yok
if __name__ == '__main__':
    o, z = yap()
    if '--resim' in sys.argv: resim(o, z, al('--resim', ''), al('--poz', 'dur').split(','), al('--aci', '4.4,2.0,-8.2:0,.75,-2.6:42/1.2,1.4,-8.6:0,1.0,-3.4:32/6.0,1.4,-3.8:0,1.0,-3.6:32').split('/'), '--doku' in sys.argv, en=int(al('--en', 620)))
    if '--deneme' not in sys.argv:
        # düzeyler bebek biçimine göre; aynı düzey numaraları (0 ve 1: 12000), kullanılmayan köşeler atılır
        import duzey; no, f = o['no'], o['f']; nd = int((no < 0).sum()); pr = np.load(IS + f'parca{SV}.npz'); pf = [pr[f'f{i}'] + nd for i in (1, 2, 3)]; fd = f[(f < nd).all(1)]; L = duzey.sade(z['Q'][:nd], fd, z['n'][:nd], o['uv'][:nd], dict(kb=o['kb'][:nd], ka=o['ka'][:nd]), [h - len(q) for h, q in zip((12000, 4000, 1100), pf)]); L = [np.concatenate([x, y]) for x, y in zip(L, pf)]
        kul = np.unique(np.concatenate([x.ravel() for x in L])); yn = np.full(len(no), -1); yn[kul] = np.arange(len(kul)); k = {q: o[q][kul] for q in ('v', 'n', 'teg', 'uv', 'kb', 'ka', 'bolge')}; L = [yn[x] for x in L]; n1, n2, n3 = [x.size for x in L]; H = z['J'][NO['kafa']]; rb = RG * bul(ORAN, 'goz'); ag = dudak_cizgisi(rb)[1][-1]; bu = np.array(YUZ['delik'][0]) + [0, 0, -.09]; yv = lambda a: [round(float(q), 5) for q in np.ravel(a)]
        bilgi = dict(yavru=1, lod=[[0, n1], [0, n1], [n1, n2], [n1 + n2, n3]], ucgen=[len(L[0]), len(L[0]), len(L[1]), len(L[2])], J=[yv(q) for q in z['J']], B=[yv(np.concatenate([z['R'][i], z['T'][i][:, None]], 1)) for i in range(len(AD))], agiz=yv(ag), burun=yv(bu)); print(govde_yaz(VERI + 'ejder_yavru.kkv', k, L, None, bilgi))
        json.dump(dict(aciklama='oran: kemik öbeği -> [kalınlık, boy] ya da tek oran (kemiğin kendi ekseninde). Kayma kuralı: çocuğun eklem yeri J = J_ana + R_ana (p - p_ana); göz ve kapak eklemleri ayrıca yer (J ve B içinde hazır). J, B: veri/ejder_yavru.kkv bilgi bölümündekilerle aynı; B satır satır 3x4, yetişkin dinlenmesinden yavru dinlenmesine.', oran=ORAN, yuz=YUZ, goz=GOZ, agiz=AGIZ, parca=A, J={a: bilgi['J'][i] for i, a in enumerate(AD)}, B={a: bilgi['B'][i] for i, a in enumerate(AD)}), open(CIK + 'yavru.json', 'w'), ensure_ascii=False, indent=1)
