"""Süvari: Demir Kral'ın kukuletalı okçusu (atolye/birlik, okcu) eyere oturtulur; üstüne kürk, pelerin, mızrak, tatar yayı, eyer ve kolanlar (az üçgenli, doğrudan) eklenir.
yuksek() -> dict(v, f, renk, pz, W (N, 7 süvari kemiği))   esya() -> [dict(ad, v, f, uv (karo içi 0-1), karo, kb adı ya da W, iki, tit)]"""
import pickle, numpy as np, iskelet, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../birlik')
from yontu import EK, UC, V, bir, gp
BJ = '/tmp/claude-0/s/783266936784/scratchpad/ej/birlik/'; BK = ['binici', 'b_govde', 'b_bas', 'b_kol_r', 'b_on_r', 'b_kol_l', 'b_on_l']
AD = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck', 'head', 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']; ANA = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 0, 17, 18]; ID = {a: i for i, a in enumerate(AD)}
HARITA = dict(pelvis=0, spine_01=0, spine_02=1, spine_03=1, neck=1, head=2, clavicle_r=1, upperarm_r=3, lowerarm_r=4, hand_r=4, clavicle_l=1, upperarm_l=5, lowerarm_l=6, hand_l=6, thigh_l=0, calf_l=0, foot_l=0, thigh_r=0, calf_r=0, foot_r=0)
def eks(a, d): a = bir(np.array(a, float)); d = np.radians(d); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + np.sin(d) * K + (1 - np.cos(d)) * K @ K
def goturen(a, b): a, b = bir(np.array(a, float)), bir(np.array(b, float)); c = np.cross(a, b); s = np.linalg.norm(c); return np.eye(3) if s < 1e-7 else eks(c, np.degrees(np.arctan2(s, a @ b)))
def iki(A, H, l1, l2, kutup):  # iki kemikli ters kinematik: orta eklem
    d = H - A; L = min(np.linalg.norm(d), (l1 + l2) * .995); d = bir(d); x = (L * L + l1 * l1 - l2 * l2) / (2 * L); k = np.array(kutup, float); k = bir(k - (k @ d) * d); return A + d * x + k * np.sqrt(max(l1 * l1 - x * x, 0)), A + d * L
def yuksek():
    from scipy.spatial import cKDTree
    p = pickle.load(open(BJ + 'okcu.pkl', 'rb')); d = np.load(BJ + 'okcu.npz'); X, F, J = p['V'], p['F'], np.array(p['J']); n = len(X); assert np.abs(d['V'][:n] - X).max() < 1e-6; A = p['sW'][cKDTree(p['sP']).query(X, workers=3)[1]]; R = np.zeros((20, 3, 3)); P = np.zeros((20, 3)); fark = lambda i: J[i] - J[ANA[i]]
    acl = dict(pelvis=-10, spine_01=-20, spine_02=-26, spine_03=-32, neck=-18, head=-4, clavicle_l=-32, clavicle_r=-32); P[0] = V(0, .645, -.80)
    for a in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck', 'head', 'clavicle_l', 'clavicle_r'):
        i = ID[a]; R[i] = eks((1, 0, 0), acl[a]); R[i] = eks((0, 1, 0), 6) @ R[i] if a in ('spine_03', 'clavicle_l', 'clavicle_r') else R[i]
        if i: P[i] = P[ANA[i]] + R[ANA[i]] @ fark(i)
    boy = lambda i: np.linalg.norm(fark(i))
    for s, S in ((1, 'r'), (-1, 'l')):
        t, c, f = ID['thigh_' + S], ID['calf_' + S], ID['foot_' + S]; P[t] = P[0] + R[0] @ fark(t); P[c], P[f] = iki(P[t], V(s * .345, -.03, -.99), boy(c), boy(f), (s * .55, .3, -1)); R[t] = eks((0, 1, 0), -s * 12) @ goturen(fark(c), P[c] - P[t]); R[t] = goturen(R[t] @ fark(c), P[c] - P[t]) @ R[t]; R[c] = goturen(fark(f), P[f] - P[c]); R[f] = eks((0, 1, 0), -s * 14) @ eks((1, 0, 0), 14)
        u, o, h = ID['upperarm_' + S], ID['lowerarm_' + S], ID['hand_' + S]; P[u] = P[ID['clavicle_' + S]] + R[ID['clavicle_' + S]] @ fark(u); H = V(.425, .800, -1.04) if s > 0 else V(-.270, .850, -1.27); P[o], P[h] = iki(P[u], H, boy(o), boy(h), (.8, -.3, .8) if s > 0 else (-1, -.5, .5)); R[u] = goturen(fark(o), P[o] - P[u]); R[o] = goturen(fark(h), P[h] - P[o]); R[h] = R[o]
    Q = np.zeros((n, 3))
    for i in range(20): Q += A[:, i:i + 1] * ((X - J[i]) @ R[i].T + P[i])
    W = np.zeros((n, 7))
    for a, k in HARITA.items(): W[:, k] += A[:, ID[a]]
    j = {a: P[i] for a, i in ID.items()}; return dict(v=Q, f=np.asarray(F, np.int64), renk=d['renk'][:n], pz=d['pz'][:n], W=W, j=j)
# ---- doğrudan kurulan az üçgenli parçalar ----
def boru(yol, r, n, uclar=(True, True), basik=1.0):
    """yol boyunca n köşeli boru; uv: u çevre, v boy"""
    Y = np.asarray(yol, float); r = np.broadcast_to(np.asarray(r, float), len(Y)); T = bir(np.gradient(Y, axis=0)); a = np.cross(T[0], [0, 1, 0]); a = bir(a if np.linalg.norm(a) > .1 else np.cross(T[0], [1, 0, 0])); v, uv, f = [], [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Y, axis=0), axis=1))]; L /= L[-1]
    for i in range(len(Y)):
        a = bir(a - (a @ T[i]) * T[i]); b = np.cross(T[i], a)
        for k in range(n + 1): t = 2 * np.pi * k / n; v.append(Y[i] + (a * np.cos(t) + b * np.sin(t) * basik) * r[i]); uv.append((k / n, L[i]))
    for i in range(len(Y) - 1):
        for k in range(n): p = i * (n + 1) + k; q = p + n + 1; f += [(p, q, p + 1), (p + 1, q, q + 1)]
    return np.array(v), np.array(f), np.array(uv)
def izgara(P, uv0=(0, 0, 1, 1), cift=False):
    """P: (a, b, 3) nokta ızgarası -> ağ"""
    a, b = P.shape[:2]; v = P.reshape(-1, 3); U, W = np.meshgrid(np.linspace(uv0[0], uv0[2], b), np.linspace(uv0[1], uv0[3], a)); f = [q for i in range(a - 1) for j in range(b - 1) for p in [i * b + j] for q in ((p, p + b, p + 1), (p + 1, p + b, p + b + 1))]; return v, np.array(f), np.stack([U.ravel(), W.ravel()], 1)
def tutam(c, n, d, boy, en, kiv, rg):
    """kürk tutamı: iki parçalı şerit; ucunu doku keser (oyuk kanalı = örtü). c dip, n dışarı, d yatış yönü"""
    y = bir(np.cross(n, d)); a = rg.uniform(-.35, .35); y = bir(y * np.cos(a) + d * np.sin(a) * .6); o = c + d * boy * .52 + n * boy * (.26 + kiv); u = c + d * boy * 1.0 + n * boy * (.10 + kiv * .4); s = c + d * boy * .10; v = np.array([c - y * en * .8, c + y * en * .8, o - y * en, o + y * en, u - y * en * .9, u + y * en * .9]); return v, np.array([(0, 2, 1), (1, 2, 3), (2, 4, 3), (3, 4, 5)]), np.array([(0, 0), (1, 0), (0, .55), (1, .55), (0, 1), (1, 1)], float)
def esya(rg=None, yuz=None):
    """yuz(P) -> gövde yüzeyine oturtur (yontu alanı); verilmezse kesit tablosu yeter"""
    rg = rg or np.random.default_rng(7); L = []; ek = lambda ad, m, karo, kb, iki=False, **o: L.append(dict(ad=ad, v=np.asarray(m[0], float), f=np.asarray(m[1]), uv=np.asarray(m[2], float), karo=karo, kb=kb, iki=iki, **o))
    a, b = UC['mizrak_dip'], UC['mizrak']; d = bir(b - a); t = lambda q: a + (b - a) * q; ek('mizrak', boru([t(0), t(.20), t(.55), t(.905)], [.021, .025, .021, .013], 5), 'odun', 'b_on_r'); y = bir(np.cross(d, V(0, 1, 0))); z = np.cross(y, d); u, c = b, t(.895)
    ek('mizrakucu', (np.array([c - y * .012, c + y * .012, t(.925) - y * .048, t(.925) + y * .048, u, t(.92) + z * .014, t(.92) - z * .014]), [(0, 2, 5), (0, 5, 1), (1, 5, 3), (2, 4, 5), (5, 4, 3), (0, 6, 2), (1, 6, 0), (1, 3, 6), (2, 6, 4), (6, 3, 4)], np.array([(.1, 0), (.9, 0), (0, .35), (1, .35), (.5, 1), (.5, .3), (.5, .3)])), 'demir', 'b_on_r')
    ek('siper', boru([t(.135), t(.165)], [.075, .026], 6), 'demir', 'b_on_r'); m = t(.865); G = np.array([[m + d * -.30 * s * 1.0 + V(.0, .0, .0) + V(.10 * np.sin(s * 4), -.17 * k * (1 - s) - .10 * s, .72 * s) + d * .02 * (1 - k) for k in (0, .5, 1)] for s in np.linspace(0, 1, 5)]); ek('flama', izgara(G), 'flama', 'b_on_r', True, tit=np.repeat(np.linspace(0, 1, 5), 3))
    # tatar yayı: kundak, kollar, kiriş
    k0, k1 = V(-.285, .850, -1.12), V(-.285, .845, -1.78); w = V(.026, 0, 0); h = V(0, .030, 0); K = lambda p, e, g: [p - w * e - h * g, p + w * e - h * g, p + w * e + h * g, p - w * e + h * g]; v = np.array(K(k0, .8, 1.3) + K(k1, .9, .8)); f = [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7), (0, 3, 2), (0, 2, 1), (4, 5, 6), (4, 6, 7)]; ek('kundak', (v, f, np.array([(0, 0), (.3, 0), (.6, 0), (.9, 0), (0, 1), (.3, 1), (.6, 1), (.9, 1)])), 'odun', 'b_on_l')
    for s in (1, -1): Y = [k1 + V(0, .01, .05), k1 + V(s * .16, .012, .02), k1 + V(s * .33, .01, .12)]; ek('yaykolu', boru(Y, [.020, .016, .008], 4), 'demir', 'b_on_l')
    kr = k0 + V(0, .035, -.16); ek('kiris', (np.array([k1 + V(.33, .01, .12), kr + V(0, 0, .008), kr + V(0, .008, 0), k1 + V(-.33, .01, .12)]), [(0, 1, 2), (3, 2, 1)], np.array([(0, .5), (1, 0), (1, 1), (0, .5)])), 'deri', 'b_on_l', True); ek('ok', boru([kr + V(0, .004, 0), k1 + V(0, .032, -.10)], [.008, .006], 3), 'odun', 'b_on_l')
    # eyer: koyun postu ve deri oturak (gövde kesitine oturur)
    A_ = np.radians(np.linspace(-78, 78, 9)); Zs = np.linspace(-1.10, -.50, 5); q = np.zeros((5, 9, 3))
    for i, zz in enumerate(Zs):
        for j, aa in enumerate(np.linspace(-78, 78, 9)): p = gp(zz, abs(aa), .030 - .022 * (abs(aa) > 70) - .02 * (i in (0, 4))); q[i, j] = p * [np.sign(aa) if aa else 0, 1, 1]
    q = yuz(q.reshape(-1, 3), .026).reshape(5, 9, 3) if yuz else q; ek('post', izgara(q), 'post', 'gogus')
    q = np.zeros((6, 5, 3)); hh = [.055, .030, .020, .022, .060, .155]
    for i, zz in enumerate(np.linspace(-1.02, -.60, 6)):
        for j, aa in enumerate((-52, -28, 0, 28, 52)): p = gp(zz, abs(aa), .042 + hh[i] * (1 - abs(aa) / 75) ** .8); q[i, j] = p * [np.sign(aa) if aa else 0, 1, 1]
    ek('eyer', izgara(q), 'deri', 'gogus')
    for zz, eg in ((-1.02, .10), (-.17, -.02)):  # kolanlar: göğsün altından dolanır
        q = np.zeros((2, 19, 3))
        for j, aa in enumerate(np.linspace(-180, 180, 19)):
            for i in range(2): p = gp(zz + (i * 2 - 1) * .032 + eg * (1 - np.cos(np.radians(aa))) * .5, abs(aa), .010); q[i, j] = p * [np.sign(aa) if abs(aa) not in (0, 180) else 0, 1, 1]
        q = yuz(q.reshape(-1, 3), .011).reshape(2, 19, 3) if yuz else q; ek('kolan', izgara(q), 'kolan', 'gogus')
    return L
def pelerin(j):
    """omuzlardan arkaya akan kısa pelerin ve kürk yaka; j: süvari eklemleri"""
    L = []; sg, sl, n = j['upperarm_r'], j['upperarm_l'], j['neck']; o = (sg + sl) / 2 + V(0, .055, .055); G = np.zeros((7, 5, 3)); W = np.zeros((7, 5, 7))
    for i, t in enumerate(np.linspace(0, 1, 7)):
        for k, u in enumerate(np.linspace(-1, 1, 5)): en = .215 + .16 * t; G[i, k] = o + V(u * en, -.10 * (1 - t) * u * u - .34 * t - .20 * t * t + .03 * np.cos(u * 5 + 1) * t, 1.22 * t - .02 * u * u * (1 - t)); W[i, k, 1] = 1
    v, f, uv = izgara(G); L.append(dict(ad='pelerin', v=v, f=f, uv=uv, karo='pelerin', kb='b_govde', iki=True, tit=np.repeat(np.linspace(0, 1, 7), 5) ** 1.3)); return L
def kurk(j, n=34):
    rg = np.random.default_rng(3); c = j['neck'] + V(0, -.055, .02); L = []; e = eks((1, 0, 0), -26)
    for s, (nn, r, y, boy) in enumerate(((16, .135, .035, .15), (20, .185, -.035, .19))):
        for i in range(nn):
            a = 2 * np.pi * (i + .5 * s + rg.uniform(-.15, .15)) / nn; q = V(np.sin(a) * 1.18, 0, np.cos(a) * .82); N = bir(e @ bir(q + V(0, .55, 0))); D = bir(e @ bir(q * .55 + V(0, -.85, 0)) + V(0, 0, .25)); L.append(tutam(c + e @ (q * r + V(0, y, 0)), N, D, boy * rg.uniform(.85, 1.2), .062, rg.uniform(-.05, .12), rg))
    v, f, uv, o = [], [], [], 0
    for a, b, d in L: v.append(a); f.append(b + o); uv.append(d); o += len(a)
    return dict(ad='kurk', v=np.concatenate(v), f=np.concatenate(f), uv=np.concatenate(uv), karo='tutam_gri', kb='b_govde', iki=True)
if __name__ == '__main__':
    from gor import *; import zar; d = np.load(IS + 'yontu.npz'); v, f = ayna(d['v'], d['f']); KEM = [b[0] for b in iskelet.B]; z = zar.birlestir(zar.kur(2), KEM); zv, zf = ayna(z['v'], z['f']); y = yuksek(); R = dict(odun=(.16, .09, .045), demir=(.35, .36, .38), flama=(.03, .17, .13), deri=(.07, .035, .018), post=(.42, .38, .32), kolan=(.06, .03, .016), pelerin=(.02, .20, .15), tutam_gri=(.36, .35, .33))
    print({a: np.round(q, 3).tolist() for a, q in y['j'].items() if a in ('pelvis', 'spine_02', 'head', 'upperarm_r', 'lowerarm_r', 'hand_r', 'upperarm_l', 'lowerarm_l', 'hand_l', 'neck')}); es = esya() + pelerin(y['j']) + [kurk(y['j'])]; print({e['ad']: len(e['f']) for e in es}, sum(len(e['f']) for e in es))
    P = [dict(v=v, f=f, renk=np.full((len(v), 3), (.12, .095, .075))), dict(v=zv, f=zf, renk=np.full((len(zv), 3), (.34, .26, .2)), gec=np.full(len(zv), .8)), dict(v=y['v'], f=y['f'], renk=y['renk'])] + [dict(v=e['v'], f=e['f'], renk=np.full((len(e['v']), 3), R[e['karo']])) for e in es]
    resim(IS + '../bin.jpg', P, ['binici', 'biniciyan', 'biniciarka', 'onust', 'yan', ((-5.5, 1.6, -7.5), (0, .4, -1.2), 40)], 620, 3)
