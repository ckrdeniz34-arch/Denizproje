"""Oyun ağı: yontudan, süvariden, zardan ve küçük parçalardan üç düzey tek köşe dizisinde. $PY dusuk.py -> IS/dusuk.npz (pişirici ve paketleyici okur), IS/yontu_w.npz (yontunun ağırlıkları)"""
import sys, os, subprocess, time, numpy as np
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K); import iskelet, zar, binici as BN; from yontu import EK, UC, V, bir, gp, hepsi, AL, IS; sys.path.insert(0, K + '/../birlik'); from gor import kn
KEM = [b[0] for b in iskelet.B]; NO = {a: i for i, a in enumerate(KEM)}; ANA = [NO[b[1]] if b[1] else -1 for b in iskelet.B]; AY = np.array([NO[a[:-1] + ('l' if a[-1] == 'r' else 'r')] if a[-2:] in ('_r', '_l') and not a.startswith('b_') else i for i, a in enumerate(KEM)]); NK = len(KEM)
N_ = 1024; ZPX = 128; ZX0, ZZ0 = .06, -.92; ZW, ZH = 832, 420; SY = ZH + 4  # atlas: üst solda zar (düz açılım), sağında karolar, altta deri ve süvari parçaları
KARO = dict(tutam=(840, 4, 56, 88), tutam_gri=(900, 4, 56, 88), pence=(960, 4, 28, 88), goz=(840, 96, 56, 56), dis=(992, 4, 28, 40), demir=(900, 96, 56, 56), odun=(960, 96, 60, 56), pelerin=(840, 156, 112, 150), flama=(956, 156, 64, 60), kolan=(956, 220, 64, 86), post=(840, 310, 104, 104), deri=(948, 310, 72, 104))
def karoya(uv, ad): x, y, w, h = KARO[ad]; return (np.asarray(uv) * [w - 2, h - 2] + [x + 1, y + 1]) / N_
def isi_agirlik(v, f):
    """ısı yayılımıyla ağırlık: her köşe en yakın kemiğe bağlı, ağ boyunca yumuşar (sağ yarım)"""
    from scipy.sparse import coo_matrix, diags; from scipy.sparse.linalg import splu
    n = len(v); SEG = []; YR = dict(kok=.34, gogus=.40, kalca=.27, boyun1=.22, boyun2=.14, boyun3=.12, kafa=.10, cene=.03, kol_r=.13, onkol_r=.07, el_r=.05, but_r=.17, baldir_r=.08, tarak_r=.04, ayak_r=.05); SON = dict(kok='kalca', gogus='boyun1', boyun1='boyun2', boyun2='boyun3', boyun3='kafa', kalca='kuyruk1', kol_r='onkol_r', onkol_r='el_r', p1a_r='p1b_r', p2a_r='p2b_r', p3a_r='p3b_r', but_r='baldir_r', baldir_r='tarak_r', tarak_r='ayak_r')
    for a in KEM:
        if a.endswith('_l') or a.startswith('b_') or a == 'binici': continue
        if a == 'kafa': u = UC['burun'] + V(0, .06, .1)
        elif a == 'cene': u = UC['cene']
        elif a.startswith('kuyruk'): u = EK.get('kuyruk%d' % (int(a[-1]) + 1), UC['kuyruk'])
        elif a == 'el_r': u = UC['basparmak_r']
        elif a == 'ayak_r': u = V(.345, -1.58, .45)
        else: u = EK[SON[a]] if a in SON else UC[a]
        SEG.append((a, EK[a], u, YR.get(a, .03)))
    D = np.empty((n, len(SEG)))
    for k, (a, p, q, r) in enumerate(SEG): t = np.clip(((v - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1); D[:, k] = np.linalg.norm(v - p - t[:, None] * (q - p), axis=1)
    ic = [i for i, s in enumerate(SEG) if s[0] == 'cene']; R = D / np.array([max(s[3], .025) for s in SEG]); # çene: ağız köşesinin önünde ve ağız çizgisinin altında kalanlar
    ustcene = (v[:, 1] > .59 + (v[:, 2] + 2.60) * .28) & (v[:, 2] < -2.30); R[ustcene, ic[0]] = 99; altc = (~ustcene) & (v[:, 2] < -2.62); R[altc] += 50; R[altc, ic[0]] = 0
    # ayak parmakları ayağa, kanat parmakları yalnız kendi kemiğine
    b = R.argmin(1); d = np.maximum(D[np.arange(n), b], .012); e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); p, q, r = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; cot = lambda a, b_, c: ((a - c) * (b_ - c)).sum(1) / np.maximum(np.linalg.norm(np.cross(a - c, b_ - c), axis=1), 1e-9); w = np.clip(np.concatenate([cot(p, q, r), cot(q, r, p), cot(r, p, q)]) * .5, .02, 5); L = coo_matrix((np.r_[w, w], (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (n, n)).tocsr(); al = np.zeros(n); fa = np.linalg.norm(np.cross(q - p, r - p), axis=1) / 6; [np.add.at(al, f[:, k], fa) for k in range(3)]
    H = .55 * al / d ** 2; A = (diags(np.asarray(L.sum(1)).ravel() + H) - L).tocsc(); lu = splu(A, permc_spec='COLAMD' if n < 3000 else 'MMD_AT_PLUS_A', options=dict(SymmetricMode=True), diag_pivot_thresh=.0); W = np.zeros((n, NK))
    for k, s in enumerate(SEG): W[:, NO[s[0]]] = np.maximum(lu.solve(H * (b == k)), 0)
    return W / W.sum(1, keepdims=True)
def seyrelt(v, f, hedef, ek=None, ag=None, kil=None):
    """meshoptimizer (atolye/ejder/ag/duzey.mjs): hedeflerin listesi -> üçgen listeleri, köşeler aynı"""
    N = len(v); ek = np.zeros((N, 1), 'f4') if ek is None else np.asarray(ek, 'f4'); ag = [0.] * ek.shape[1] if ag is None else ag; kil = np.zeros(N, 'u1') if kil is None else kil.astype('u1'); kil = np.concatenate([kil, np.zeros(-N % 4, 'u1')]); g, c = IS + 'g%d.bin' % os.getpid(), IS + 'c%d.bin' % os.getpid()
    open(g, 'wb').write(np.array([N, len(f), ek.shape[1], len(hedef), *hedef], 'u4').tobytes() + np.array(ag, 'f4').tobytes() + np.asarray(v, 'f4').tobytes() + ek.tobytes() + kil.tobytes() + np.asarray(f, 'u4').tobytes()); subprocess.run(['node', K + '/../ejder/ag/duzey.mjs', g, c], check=True, capture_output=True); b = np.fromfile(c, 'u4'); L, o = [], 0
    for _ in hedef: k = int(b[o]); L.append(b[o + 1:o + 1 + k].reshape(-1, 3).astype(np.int64)); o += 1 + k
    os.remove(g); os.remove(c); return L
def sikistir(v, f): u, i = np.unique(f, return_inverse=True); return u, i.reshape(-1, 3)
def tek(ad): W = np.zeros(NK); W[NO[ad]] = 1; return W
if __name__ == '__main__':
    t0 = time.time(); S = lambda *a: print('%5.1f' % (time.time() - t0), *a, flush=True); d = np.load(IS + 'yontu.npz'); hv, hf, orta, bol = d['v'].astype(float), d['f'].astype(np.int64), d['orta'], d['bol']; W = isi_agirlik(hv, hf); S('ağırlık', len(hv)); np.savez(IS + 'yontu_w.npz', W=W.astype(np.float32)); PR = []  # parçalar: v, f0 f1 f2, uv, W, mat, ser, tit, yan, tip(pişirme)
    # ---- deri: sağ yarım seyreltilir; kafa, ayak ve eklemler sık kalsın diye uzay orada şişirilir
    c = V(0, .60, -2.72); r = np.linalg.norm((hv - c) * [1, 1, .8], axis=1); g = np.exp(-(r / .62) ** 4); q = hv + (hv - c) * (1.35 * g)[:, None]; c = V(.345, -1.0, .75); g = np.clip((-.30 - hv[:, 1]) / .3, 0, 1); q += (hv - c) * (1.05 * g * g * (3 - 2 * g))[:, None]; kolu = np.clip((hv[:, 0] - .55) / .4, 0, 1); sac = W[:, [NO[a] for a in ('cene', 'kol_r', 'onkol_r', 'el_r', 'but_r', 'baldir_r', 'tarak_r', 'boyun1', 'boyun2', 'boyun3')]]
    q[:, 1] = q[:, 1] * (1 + .5 * kolu); ff = seyrelt(q, hf, [2230], np.c_[sac, kn(hv, hf)], [.05] * sac.shape[1] + [.012] * 3)[0]; u, lf = sikistir(hv, ff); lv = hv[u]; lo = orta[u]; lw = W[u]; S('deri yarım', len(lf), 'köşe', len(lv), 'x=0:', lo.sum())
    # ---- süvari
    y = BN.yuksek(); rv, rf = y['v'], y['f']; c = y['j']['head'] + V(0, .06, -.02); g = np.exp(-(np.linalg.norm(rv - c, axis=1) / .22) ** 4); q = rv + (rv - c) * (.5 * g)[:, None]; ff = seyrelt(q, rf, [860], np.c_[y['W'], kn(rv, rf)], [.02] * 7 + [.006] * 3)[0]; u2, bf = sikistir(rv, ff); bv = rv[u2]; bw = np.zeros((len(u2), NK)); bw[:, [NO[a] for a in BN.BK]] = y['W'][u2]; S('süvari', len(bf), len(bv)); np.savez(IS + 'suvari.npz', v=rv.astype(np.float32), f=rf.astype(np.int32), renk=y['renk'].astype(np.float32), pz=y['pz'].astype(np.float32))
    # ---- açılım: deri + süvari birlikte
    from ortak import ac; A = np.concatenate([lv, bv]); Fa = np.concatenate([lf, bf + len(lv)]); on = np.ones(len(A)); on[:len(lv)] = 1 + .95 * np.exp(-(np.linalg.norm((lv - V(0, .6, -2.75)) * [1, 1, .85], axis=1) / .60) ** 4) + .25 * (lv[:, 2] < -1.0) * (lv[:, 0] < .3); on[:len(lv)] *= np.where(lv[:, 0] > .75, .92, 1) * np.where((lv[:, 1] < -.30) & (lv[:, 2] < .3), .8, 1); on[len(lv):] = 1.30; m, fu, uv, px = ac(A, Fa, N_, N_ - SY - 2, on, pay=2, maliyet=16.0); uv = uv * [1, (N_ - SY - 2) / N_] + [0, SY / N_]; S('açılım', len(m), 'px/m', round(px, 1)); nd = fu[:, 0] < 0; der = m[fu[:, 0]] < len(lv)
    kd = m < len(lv); id_ = np.flatnonzero(kd); y1 = np.full(len(m), -1); y1[id_] = np.arange(len(id_)); PR.append(dict(ad='deri', v=A[m[id_]], f=y1[fu[der]], uv=uv[id_], W=lw[m[id_]], mat=0, ayna=True, kaynak=u[m[id_]])); id_ = np.flatnonzero(~kd); y1[:] = -1; y1[id_] = np.arange(len(id_)); PR.append(dict(ad='suvari', v=A[m[id_]], f=y1[fu[~der]], uv=uv[id_], W=bw[m[id_] - len(lv)], mat=7, ayna=False))
    # ---- zar
    z = zar.birlestir(zar.kur(1.35), KEM); zu = lambda P: np.stack([(P[:, 0] - ZX0) * ZPX, (P[:, 2] - ZZ0) * ZPX], 1) / N_; PR.append(dict(ad='zar', v=z['v'], f=z['f'], uv=zu(z['v']), W=z['W'], mat=3, ayna=True, ser=z['ser'], tit=z['tit'], iki=True, dil=z['dil'], ab=z['ab'])); S('zar', len(z['f'])); assert PR[-1]['uv'][:, 0].max() * N_ < ZW and PR[-1]['uv'][:, 1].max() * N_ < ZH, PR[-1]['uv'].max(0) * N_
    # ---- küçük parçalar
    k = hepsi(); kA = k.paket(); yuz = lambda P, dis: (lambda Q, n: Q + n * dis)(*[a * np.where(P[:, :1] < 0, [[-1, 1, 1]], [[1, 1, 1]]) for a in AL.izdusur(np.abs(P * [1, 0, 0]) + P * [0, 1, 1], kA, 0)]); from scipy.spatial import cKDTree; tr = cKDTree(hv)
    def agir(P): i = tr.query(np.abs(P * [1, 0, 0]) + P * [0, 1, 1])[1]; w = W[i].copy(); s = P[:, 0] < 0; w[s] = w[s][:, AY]; return w
    rg = np.random.default_rng(11); T = []  # yele, gerdanlık kürkü, but tüyleri: (dip, dışarı, yatış, boy, en, kıvrım, sıra)
    for s_, (zz, nn, boy, kv) in enumerate(((-1.10, 17, .27, .02), (-1.24, 17, .30, .10), (-1.39, 15, .29, .20), (-1.53, 12, .22, .26))):
        for i in range(nn):
            a = 360 * (i + .5 * (s_ % 2) + rg.uniform(-.2, .2)) / nn; a = (a + 180) % 360 - 180
            if s_ == 0 and abs(a) < 62: continue  # eyerin altı
            p = gp(zz + rg.uniform(-.03, .03) + .10 * (abs(a) > 120), abs(a), -.02) * [np.sign(a) or 1, 1, 1]; o = bir(p - V(0, np.interp(zz, [-2, -1.35, -1.08, -.8], [.61, .42, .285, .165]), zz)); T.append((p, o, V(0, -.10, 1), boy * rg.uniform(.8, 1.2) * (1.15 if abs(a) > 110 else 1), .088, kv + rg.uniform(-.05, .08)))
    for i in range(12): zz = -1.64 - .065 * i; p = gp(zz, 0, -.015) + V(rg.uniform(-.02, .02), 0, 0); T.append((p, bir(V(rg.uniform(-.35, .35), 1, 0)), V(0, .15, 1), .17 * rg.uniform(.8, 1.15) * (1 - .035 * i), .045, .22))
    for s in (1, -1):
        for i in range(11): t = .30 + .055 * i; a = 2.4 * i; H, D_ = EK['but_r'], EK['baldir_r']; c = H + (D_ - H) * t; o = bir(V(abs(np.cos(a)) * .9 + .1, 0, np.sin(a))); p = AL.izdusur((c + o * .2)[None], kA, 0)[0][0] - o * .012; sg = V(s, 1, 1); T.append((p * sg, o * sg, bir(bir(D_ - H) + V(0, -.3, .55)) * sg, .21 * rg.uniform(.8, 1.2), .060, .02))
    tv, tf, tu, o = [], [], [], 0
    for q in T: a, b, c_ = BN.tutam(q[0], q[1], bir(q[2]), q[3], q[4], q[5], rg); tv.append(a); tf.append(b + o); tu.append(c_); o += 6
    kok = np.repeat(np.array([q[0] for q in T]), 6, 0); PR.append(dict(ad='tutam', v=np.concatenate(tv), f=np.concatenate(tf), uv=karoya(np.concatenate(tu), 'tutam'), W=agir(kok), mat=6, iki=True, tut=np.repeat(np.arange(len(T)), 6), kok=kok)); S('tutam', len(T))
    def kanca(p, y0, asagi, boy, r, n=3, m=3, yuk=V(0, 1, 0)):  # kıvrık pençe
        y0 = bir(y0); Y = [p - y0 * boy * .12]; c = p.copy(); yn = y0
        for i in range(1, m + 1): yn = bir(y0 * np.cos(asagi * i / m) - yuk * np.sin(asagi * i / m)); c = c + yn * boy / m; Y.append(c)
        return BN.boru(Y, [r, r * .92, r * .55, .002][:m + 1], n)
    B_ = []
    for s in (1, -1):
        sg = V(s, 1, 1); F_ = EK['ayak_r']
        for j in range(4): U = UC[f'ayak{j+1}_r']; y0 = bir((U - F_) * [1, 0, 1]) + V(0, .10, 0); B_.append((*kanca((U + V(0, .008, 0)) * sg, y0 * sg, 1.25, .19 if j != 3 else .21, .026), 'ayak_' + ('r' if s > 0 else 'l')))
        b = UC['basparmak_r']; B_.append((*kanca(b * sg, (b - EK['el_r'] + V(0, .05, 0)) * sg, 1.1, .19, .021), 'el_' + ('r' if s > 0 else 'l')))
    o = 0; v_, f_, u_, w_ = [], [], [], []
    for a, b, c_, ad in B_: v_.append(a); f_.append(b + o); u_.append(c_); w_.append(np.tile(tek(ad), (len(a), 1))); o += len(a)
    PR.append(dict(ad='pence', v=np.concatenate(v_), f=np.concatenate(f_), uv=karoya(np.concatenate(u_), 'pence'), W=np.concatenate(w_), mat=1))
    v_, f_, u_, w_, o = [], [], [], [], 0  # dişler: seyrek, iğne gibi
    for s in (1, -1):
        for zz, x, y_, h, ad in [(-3.24, .030, .520, .050, 'kafa'), (-3.13, .041, .543, .040, 'kafa'), (-3.03, .050, .553, .046, 'kafa'), (-2.93, .058, .562, .034, 'kafa'), (-3.13, .024, .372, -.044, 'cene'), (-3.03, .042, .402, -.034, 'cene'), (-2.92, .058, .434, -.030, 'cene')]:
            r = .010; p = V(x * s, y_, zz); a = np.array([p + V(-r * s, 0, -r), p + V(r * s, 0, 0), p + V(-r * s, 0, r), p + V(.004 * s, -h, .012)]); v_.append(a); f_.append(np.array([(0, 1, 3), (1, 2, 3), (2, 0, 3)]) + o); u_.append(np.array([(0, 0), (.5, 0), (1, 0), (.5, 1)])); w_.append(np.tile(tek(ad), (4, 1))); o += 4
    PR.append(dict(ad='dis', v=np.concatenate(v_), f=np.concatenate(f_), uv=karoya(np.concatenate(u_), 'dis'), W=np.concatenate(w_), mat=1, iki=True))
    v_, f_, u_, o = [], [], [], 0  # göz: dışa bakan kubbe, karo düz izdüşüm
    for s in (1, -1):
        c = UC['goz_r'] * V(s, 1, 1); y0 = bir(V(s * .90, .10, -.42)); x_ = bir(np.cross(V(0, 1, 0), y0)); z_ = np.cross(y0, x_); R_ = .034; a = [c + y0 * R_]; b = [(.5, .5)]
        for q in range(8): t = q * np.pi / 4; a.append(c + y0 * R_ * .62 + (x_ * np.cos(t) + z_ * np.sin(t)) * R_ * .80); b.append((.5 - s * .5 * np.cos(t), .5 - .5 * np.sin(t)))
        v_.append(np.array(a)); f_.append(np.array([(0, 1 + q, 1 + (q + 1) % 8) for q in range(8)]) + o); u_.append(np.array(b)); o += 9
    PR.append(dict(ad='goz', v=np.concatenate(v_), f=np.concatenate(f_), uv=karoya(np.concatenate(u_), 'goz'), W=np.tile(tek('kafa'), (18, 1)), mat=2, iki=True))
    # kulaklar (yarasa: geriye yatık, çanak) ve kuyruk yelesi: zar atlasından bir köşe kullanır (ince, ışık geçirir)
    for ad, B_ in (('kulak', [(V(.050, .775, -2.50), V(.118, .730, -2.36), V(.088, .885, -2.33), V(.195, .800, -2.15), V(.122, .920, -2.20), V(.215, .915, -1.95), V(.122, .800, -2.34), V(.165, .852, -2.16))]),):
        v_, f_, u_, w_, o = [], [], [], [], 0
        for s in (1, -1): a = np.array(B_[0]) * [s, 1, 1]; v_.append(a); f_.append(np.array([(0, 6, 2), (6, 1, 3), (6, 3, 7), (6, 7, 2), (2, 7, 4), (7, 3, 5), (7, 5, 4)]) + o); u_.append(np.array([(.1, .1), (.9, .1), (.1, .5), (.9, .5), (.25, .7), (.5, 1), (.5, .15), (.5, .6)])); w_.append(np.tile(tek('kafa'), (8, 1))); o += 8
        PR.append(dict(ad='kulak', v=np.concatenate(v_), f=np.concatenate(f_), uv=(np.concatenate(u_) * [84, 62] + [742, 6]) / N_, W=np.concatenate(w_), mat=3, iki=True))
    kz = [4.95, 5.35, 5.62, 6.12]; a = np.array([V(0, .055, kz[0]), V(.235, .075, kz[1]), V(.19, .06, kz[2]), V(0, .05, kz[3]), V(-.19, .06, kz[2]), V(-.235, .075, kz[1]), V(0, .052, kz[1] + .1)]); w = np.tile(tek('kuyruk5'), (7, 1)); PR.append(dict(ad='kuyrukzar', v=a, f=np.array([(0, 6, 1), (1, 6, 2), (2, 6, 3), (3, 6, 4), (4, 6, 5), (5, 6, 0)]), uv=(np.array([(.0, .5), (.35, 1), (.6, .9), (1, .5), (.6, .1), (.35, 0), (.45, .5)]) * [90, 64] + [738, 338]) / N_, W=w, mat=3, iki=True, tit=np.array([0, .25, .35, .3, .35, .25, 0])))
    for e in BN.esya(yuz=yuz) + BN.pelerin(y['j']) + [BN.kurk(y['j'])]:
        w = np.tile(tek(e['kb']), (len(e['v']), 1))
        if e['karo'] in ('post', 'kolan') : w = agir(e['v']); w[:, [NO[a] for a in ('kol_r', 'kol_l', 'boyun2')]] *= .5; w /= w.sum(1, keepdims=True)
        PR.append(dict(ad=e['ad'], v=e['v'], f=e['f'], uv=karoya(e['uv'], e['karo']), W=w, mat=dict(demir=5, pelerin=4, flama=4, tutam_gri=6).get(e['karo'], 7), iki=e['iki'], tit=e.get('tit')))
    # ---- düzeyler ve birleştirme
    H1 = dict(deri=780, suvari=330, zar=150, post=16, eyer=12, kolan=0, pelerin=20, pence=36); X = {a: [] for a in ('v', 'uv', 'W', 'mat', 'ser', 'tit', 'yan', 'parca', 'ayna', 'kaynak')}; FF = [[], [], []]; o = 0
    for pi, p in enumerate(PR):
        n = len(p['v']); ad = p['ad']; nn = kn(p['v'], p['f']); ek = np.c_[nn, p['uv'], p['W'][:, [NO[a] for a in ('kol_r', 'onkol_r', 'el_r', 'but_r', 'baldir_r', 'boyun2')]]]; ag = [.03] * 3 + [.0] * 2 + [.10] * 6
        if ad == 'zar': z2 = z; al = lambda q: seyrelt(p['v'], p['f'], q, ek, [.004] * 3 + [0] * 8)
        else: al = lambda q: seyrelt(p['v'], p['f'], q, ek, ag)
        if ad in ('deri', 'zar'): f1, f2 = al([H1[ad], dict(deri=112, zar=34)[ad]])
        elif ad == 'suvari': f1, f2 = al([H1[ad], 62])
        elif ad == 'tutam': s = p['tut']; f1 = p['f'][(s[p['f'][:, 0]] % 2) == 0]; f2 = p['f'][:0]
        elif ad == 'kurk': f1 = p['f'][(np.arange(len(p['f'])) // 4) % 2 == 0]; f2 = f1[:0]
        elif ad in ('dis', 'goz', 'kiris', 'ok', 'siper', 'kolan', 'yaykolu'): f1 = f2 = p['f'][:0]; f1 = p['f'] if ad in ('kiris',) else f1
        elif ad == 'mizrak': q = p['f'].reshape(3, 5, 2, 3); f1 = seyrelt(p['v'], p['f'], [8])[0]; f2 = f1[:4]
        elif ad == 'pelerin': f1, f2 = al([16, 4])
        elif ad == 'flama': f1, f2 = al([4, 2])
        elif ad in ('kuyrukzar',): f1 = f2 = p['f']
        elif ad in ('kulak',): f1 = f2 = p['f'][[1, 0, 5, 6, 8, 7, 12, 13]]
        elif ad == 'mizrakucu': f1 = p['f'][:6]; f2 = f1[:0]
        elif ad == 'kundak': f1 = p['f'][:10]; f2 = f1[:0]
        else: f1 = al([max(4, H1.get(ad, 10))])[0]; f2 = f1[:0]
        for s in ((1, -1) if p.get('ayna') else (1,)):
            X['v'].append(p['v'] * [s, 1, 1]); X['uv'].append(p['uv']); X['W'].append(p['W'] if s > 0 else p['W'][:, AY]); X['mat'].append(np.full(n, p['mat'])); X['ser'].append(np.asarray(p.get('ser', np.zeros(n)))); tt = p.get('tit'); X['tit'].append(np.zeros(n) if tt is None else np.asarray(tt)); X['yan'].append(np.full(n, (1 if s > 0 else 2) if ad == 'zar' else 0)); X['parca'].append(np.full(n, pi)); X['ayna'].append(np.full(n, s)); X['kaynak'].append(p.get('kaynak', np.full(n, -1)))
            for q, ff in enumerate((p['f'], f1, f2)): FF[q].append((ff if s > 0 else ff[:, ::-1]) + o)
            o += n
    X = {a: np.concatenate(b) for a, b in X.items()}; FF = [np.concatenate(a) for a in FF]
    # orta çizgi köşeleri iki yarıda ayrı durur (teğet işareti başka): normal ortak hesaplanır
    v = X['v']; f = FF[0]; ip = np.isin(X['mat'], (3, 4, 6)); anahtar = np.round(v * 2e4).astype(np.int64); grup = X['parca'] * 1; _, es = np.unique(np.c_[anahtar, grup], axis=0, return_inverse=True); es = es.ravel(); a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); nn = np.zeros((es.max() + 1, 3)); [np.add.at(nn, es[f[:, k]], a) for k in range(3)]; n = nn[es]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    di = X['kaynak'] >= 0; hn = kn(hv, hf); hn[orta, 0] = 0; hn /= np.linalg.norm(hn, axis=1, keepdims=True); n[di] = hn[X['kaynak'][di]] * np.c_[X['ayna'][di], np.ones((di.sum(), 2))]  # derinin normali yontudan
    tu = np.flatnonzero(X['mat'] == 6); ka = np.array([PR[i]['ad'] for i in range(len(PR))])  # kürk: normal gövdeninkine yakın, tek tek dilim gibi ışımasın
    for i in np.unique(X['parca'][tu]):
        j = np.flatnonzero(X['parca'] == i); w = v[j] - (np.array([0, .30, -1.2]) if PR[i]['ad'] == 'tutam' else y['j']['neck'] + V(0, -.12, .03)); w[:, 2] *= .35; e = n[j] * np.sign((n[j] * w).sum(1))[:, None]; n[j] = bir(bir(w) * .75 + e * .4)
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]; uv = X['uv']; d1, d2 = uv[f[:, 1]] - uv[f[:, 0]], uv[f[:, 2]] - uv[f[:, 0]]; det = d1[:, 0] * d2[:, 1] - d1[:, 1] * d2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); T_ = (e1 * d2[:, 1:2] - e2 * d1[:, 1:2]) / det[:, None]; Q_ = (e2 * d1[:, 0:1] - e1 * d2[:, 0:1]) / det[:, None]; bt = lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-12) * np.linalg.norm(np.cross(e1, e2), axis=1, keepdims=True); tt, qq = np.zeros_like(v), np.zeros_like(v); [(np.add.at(tt, f[:, k], bt(T_)), np.add.at(qq, f[:, k], bt(Q_))) for k in range(3)]; tt -= n * (tt * n).sum(1, keepdims=True); tt = np.where(np.linalg.norm(tt, axis=1, keepdims=True) < 1e-9, np.cross(n, [0, 1, 0.01]), tt); tt = bir(tt); isr = np.where((np.cross(n, tt) * qq).sum(1) < 0, -1., 1.)
    ix = np.argsort(-X['W'], 1)[:, :4]; wa = np.take_along_axis(X['W'], ix, 1); wa /= wa.sum(1, keepdims=True); np.savez(IS + 'dusuk.npz', v=v, f=FF[0], f1=FF[1], f2=FF[2], uv=uv, n=n, t=tt, isr=isr, kb=ix.astype(np.int32), ka=wa, **{a: X[a] for a in ('mat', 'ser', 'tit', 'yan', 'parca', 'ayna')}, ad=np.array([p['ad'] for p in PR]), pxm=px); S('üçgen', [len(a) for a in FF], 'köşe', len(v), {p['ad']: len(p['f']) * (2 if p.get('ayna') else 1) for p in PR})
