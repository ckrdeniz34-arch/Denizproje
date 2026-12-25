"""İnsan gövdesi (MakeHuman, CC0) ve ortak iskelet, oyun uzayında (ileri -Z, sağ +X, yukarı +Y). Bütün insan türleri aynı iskeleti kullanır.
G = Govde(); G.J (20, 3) eklemler; G.ad, G.ana; G.V, G.F yumruklu gövde ağı; G.W (köşe, 20) ağırlık; G.uzak(P) -> (uzaklık, en yakın örnek no); G.sW[no] ağırlık"""
from ortak import *
import rig
from mh import MH
AD = ['pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck', 'head', 'clavicle_l', 'upperarm_l', 'lowerarm_l', 'hand_l', 'clavicle_r', 'upperarm_r', 'lowerarm_r', 'hand_r', 'thigh_l', 'calf_l', 'foot_l', 'thigh_r', 'calf_r', 'foot_r']
ANA = [-1, 0, 1, 2, 3, 4, 3, 6, 7, 8, 3, 10, 11, 12, 0, 14, 15, 0, 17, 18]; ID = {a: i for i, a in enumerate(AD)}
oy = lambda v: np.asarray(v, float) * [-1, 1, -1]            # glTF -> oyun (düşey eksende yarım tur)
class Govde:
    _c = {}
    def __new__(c, boy=1.76, kas=.72, kilo=.46, ek=(), sex='male', age='young', yumruk=(1., 1.), kafa=1.0, oran=None):
        k = (boy, kas, kilo, tuple(ek), sex, age, yumruk, kafa, str(oran))
        if k not in c._c: s = super().__new__(c); s._kur(*k[:-1], oran); c._c[k] = s
        return c._c[k]
    def _kur(s, boy, kas, kilo, ek, sex, age, yumruk, kafa, oran):
        m = MH().macro(sex=sex, age=age, muscle=kas, weight=kilo, height=.55, ideal=.5)
        for n, w in ek: m.target(n, w)
        m.ground(); o = dict(boy={}, kal={}); o.update(oran or {}); rig.oranla(m, o['boy'], o['kal'], kafa=kafa); m.ground(); V = m.verts(); b = m.part('body')[0]; m.v *= boy / V[b][:, 2].max(); m.ground(); isk = rig.insan(m); s.isk = isk; used, F, _ = m.part('body')
        V = rig.g(m.verts()[used]); A = rig.mh_agirlik(m, isk)[used]; J29 = np.array(isk.J); T = np.array([[f[0], f[i], f[i + 1]] for f in F for i in range(1, len(f) - 1)])
        # elleri sap tutacak gibi kapat: parmaklar avuca, başparmak üstüne
        n = len(isk.names); Q = np.tile([0, 0, 0, 1.], (n, 1))
        for q, g_ in zip('lr', yumruk):
            i = isk.id; el, f1, f2, bp = i('hand_' + q), i('fing1_' + q), i('fing2_' + q), i('thumb_' + q); d = birim(J29[f1] - J29[el]); a = birim(J29[bp] - J29[el]); av = birim(np.cross(d, a)) * (1 if q == 'l' else -1); ek_ = birim(np.cross(d, av)); s.__dict__.setdefault('avuc', {})[q] = (av, d, ek_)
            Q[f1] = qeks(ek_, 1.25 * g_); Q[f2] = qeks(ek_, 1.55 * g_); Q[bp] = qmul(qeks(d, (.55 if q == 'l' else -.55) * g_), qeks(ek_, .35 * g_))
        GQ, GP = np.zeros((n, 4)), np.zeros((n, 3))
        for b_ in range(n):
            p = isk.parent[b_]
            if p < 0: GQ[b_], GP[b_] = Q[b_], J29[b_]
            else: GQ[b_] = qmul(GQ[p], Q[b_]); GP[b_] = GP[p] + qrot(GQ[p], J29[b_] - J29[p])
        R = qmat(GQ); X = np.einsum('vb,bij,vj->vi', A, R, V) + A @ (GP - np.einsum('bij,bj->bi', R, J29))
        es = {'jaw': 'head', 'fing1_l': 'hand_l', 'fing2_l': 'hand_l', 'thumb_l': 'hand_l', 'ball_l': 'foot_l', 'fing1_r': 'hand_r', 'fing2_r': 'hand_r', 'thumb_r': 'hand_r', 'ball_r': 'foot_r'}; W = np.zeros((len(V), len(AD)))
        for b_, nm in enumerate(isk.names): W[:, ID[es.get(nm, nm)]] += A[:, b_]
        s.V, s.F, s.W, s.ad, s.ana = oy(X), T, W, AD, ANA; s.J = oy(J29[[isk.id(a) for a in AD]]); s.j = {a: s.J[i] for a, i in ID.items()}; s.uclar = {a: oy(J29[isk.id(a)]) for a in isk.names}
        s.uclar['tepe'] = A3(0, s.V[:, 1].max(), 0)
        for q in 'lr': # yumruğun ortası (sapın geçtiği yer) ve sap yönü
            f = W[:, ID['hand_' + q]] > .9; av, d, e = [oy(z) for z in s.avuc[q]]; c = s.j['hand_' + q] + d * .092 + av * .022; s.uclar['kavra_' + q] = c; s.avuc[q] = (av, d, e)
        # yüzey örnekleri: uzaklık alanı için
        n0 = yuzN(s.V, s.F); al = np.linalg.norm(n0, axis=1) / 2; rg = np.random.default_rng(3); t = rg.choice(len(s.F), 180000, p=al / al.sum()); r = np.sqrt(rg.random(len(t))); v_ = rg.random(len(t)); bc = np.stack([1 - r, r * (1 - v_), r * v_], 1); N = koseN(s.V, s.F); s.sP = (s.V[s.F[t]] * bc[..., None]).sum(1); s.sN = birim((N[s.F[t]] * bc[..., None]).sum(1)); s.sW = (W[s.F[t]] * bc[..., None]).sum(1); s.t = cKDTree(s.sP)
    def uzak(s, P):
        """işaretli uzaklık ve en yakın örnek; 6 cm'den uzakta kaba (eps) arama yeter"""
        P = np.asarray(P, np.float32); d, i = s.t.query(P, workers=3, eps=.35); y = d < .06
        if y.any(): d[y], i[y] = s.t.query(P[y], workers=3)
        e = ((P - s.sP[i]) * s.sN[i]).sum(1); return np.where(d < .02, e * .75 + np.sign(e) * d * .25, np.sign(e) * d), i
if __name__ == '__main__':
    import time; t = time.time(); G = Govde(); print(time.time() - t); [print(a, np.round(p, 3)) for a, p in G.j.items()]; print({k: np.round(v, 3) for k, v in G.uclar.items() if 'kav' in k or 'fing' in k}); print(G.V.min(0), G.V.max(0)); W = G.W; c = np.random.default_rng(2).random((20, 3)); bak(EJ + 'g0.png', G.V, G.F, W @ c)
