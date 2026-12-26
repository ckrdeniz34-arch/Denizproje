"""Kızıl'ın gövdesini baştan kurar: python yap.py [ölçek=1] -> govde.npz, parca.npz  (ölçek 2: iki kat kaba, deneme için; 'parca': yalnız sert parçalar, var olan govde.npz ile)
Alan kendi içinde simetrik; yalnız sağ yarım çıkarılır (gövde, kafa, ayaklar ve kuyruk ucu ayrı çözünürlükte), dikilir, aynalanır; en son küçük bakışımsız izler eklenir."""
import sys, time, os, numpy as np
t0 = time.time(); K = os.path.dirname(os.path.abspath(__file__)); os.chdir(K); sys.path.insert(0, K)
import alan as AL, sekil, parca as PC, oznitelik as OZ, kafa as KF, bakis
from kur import V, bir, EK, KEM
YALNIZ = __name__ == '__main__' and sys.argv[1:] == ['parca']; OL = float(sys.argv[1]) if __name__ == '__main__' and len(sys.argv) > 1 and not YALNIZ else 1.0; S = lambda *a: print('%6.1f s ' % (time.time() - t0), *a, flush=True)
def birlestir(A):
    hg, hk, ha, hu = .0122 * OL, .0047 * OL, .0072 * OL, .0052 * OL; zk, ya = -5.70, -1.90; zu = zk + round((8.6 - zk) / (8 * hg)) * 8 * hg; T = 3
    P, F, o, m = AL.cikar(A, hg, ((1.75,), (ya, 2.5), (zk, zu)), (1, 0, 1, 1), T); Pk, Fk, ok, mk = AL.cikar(A, hk, ((.80,), (1.0, 2.9), (-8.15, zk)), (0, 0, 0, 1), T); Pa, Fa, oa, ma = AL.cikar(A, ha, ((1.6,), (-3.4, ya), (-2.9, 3.4)), (0, 1, 0, 0), T); Pu, Fu, ou, mu = AL.cikar(A, hu, ((.4,), (-.45, .45), (zu, 11.6)), (0, 0, 1, 0), T); S('ağlar')
    n0 = len(P); mz0, my0, mz1 = m[2], m[0], m[3]; e = []
    P, F, q = AL.dik(P, F, mz0, Pk, Fk, mk[3]); e.append(q); o = np.r_[o, ok]; my0 = np.r_[my0, np.zeros(len(Pk), bool)]; mz1 = np.r_[mz1, np.zeros(len(Pk), bool)]
    P, F, q = AL.dik(P, F, my0, Pa, Fa, ma[1]); e.append(q); o = np.r_[o, oa]; mz1 = np.r_[mz1, np.zeros(len(Pa), bool)]
    P, F, q = AL.dik(P, F, mz1, Pu, Fu, mu[2]); e.append(q); o = np.r_[o, ou]; P[o, 0] = 0; S('dikiş, artan zincir', e); return P, F, o
def temizle(P, F, o):
    """En büyük bileşen kalsın (iç boşluklar ve kırıntılar gider)."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(P); F = F.astype(np.int64); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); l = connected_components(coo_matrix((np.ones(len(E), np.int8), (E[:, 0], E[:, 1])), (n, n)), directed=False)[1]; F = F[l[F[:, 0]] == np.bincount(l).argmax()]
    kul = np.zeros(len(P), bool); kul[F.ravel()] = True; y = np.cumsum(kul) - 1; S('temizlik: %d köşe atıldı' % (~kul).sum()); return P[kul], y[F].astype(np.int32), o[kul]
def yumusat(P, F, o, merkez, r, tur):
    """Bir noktanın çevresini ağ üstünde yumuşat (burun ucundaki kutup izi gibi)."""
    m = np.linalg.norm(P - V(*merkez), axis=1); w = np.clip(1 - m / r, 0, 1); w = np.clip(w * 2, 0, 1); ix = np.nonzero(m < r * 1.4)[0]; fi = F[np.isin(F, ix).any(1)]; E = np.concatenate([fi[:, [0, 1]], fi[:, [1, 2]], fi[:, [2, 0]]])
    for _ in range(tur): S_ = np.zeros_like(P); C = np.zeros(len(P)); np.add.at(S_, E[:, 0], P[E[:, 1]]); np.add.at(S_, E[:, 1], P[E[:, 0]]); np.add.at(C, E[:, 0], 1); np.add.at(C, E[:, 1], 1); q = C > 0; P[q] += (.6 * w[q])[:, None] * (S_[q] / C[q][:, None] - P[q]); P[o, 0] = 0
    return P
def aynala(P, F, o, D):
    n = len(P); yan = ~o; y = np.empty(n, np.int64); y[yan] = n + np.arange(yan.sum()); y[o] = np.nonzero(o)[0]; P2 = np.concatenate([P, P[yan] * [-1, 1, 1]]); F2 = np.concatenate([F, y[F][:, ::-1]]); D2 = {}
    for k, d in D.items(): e = d[yan].copy(); e = OZ.AYNA[e] if k == 'kb' else (e * np.array([-1, 1, 1], np.float32) if k == 'akis' else e); D2[k] = np.concatenate([d, e])
    # orta çizgideki köşelerin ağırlığı iki yana eşit
    b, a = D['kb'][o], D['ka'][o]; W = np.zeros((o.sum(), len(KEM)), np.float32); r = np.arange(len(b))[:, None]; np.add.at(W, (r, b), a * .5); np.add.at(W, (r, OZ.AYNA[b]), a * .5); ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); D2['kb'][:n][o] = ix; D2['ka'][:n][o] = w / w.sum(1, keepdims=True); D2['kb'] = D2['kb'].astype(np.int32); return P2, F2, D2
def izler(P, N, tip):
    """Bakışımsız küçük izler: eski yara çizgileri, düşük genlikli dalga."""
    d = np.zeros(len(P)); rng = np.random.default_rng(5)
    IZ = [((.62, .52, .10), (.80, .10, .55), .020, .010), ((.70, .40, .18), (.84, .02, .62), .016, .008), ((-.42, 1.02, -3.55), (-.46, .74, -3.20), .018, .009), ((-.40, .92, -3.75), (-.48, .62, -3.36), .014, .007), ((-.98, -.35, 2.05), (-1.04, -.86, 1.86), .020, .010), ((.33, 1.98, -6.66), (.34, 1.84, -6.80), .007, .0045), ((-.17, 1.93, -7.42), (-.20, 1.76, -7.22), .008, .005), ((-.52, .72, .55), (-.70, .36, .92), .018, .008), ((.40, .30, 3.2), (.44, .0, 3.6), .016, .007)]
    for a, b, w, h in IZ:
        a, b = V(*a), V(*b); L = np.linalg.norm(b - a); u = (b - a) / L; m = np.linalg.norm(P - (a + b) / 2, axis=1) < L * .75; q = P[m]; t = np.clip((q - a) @ u, 0, L); ko = a + t[:, None] * u; yan = bir(np.cross(u, N[m])); e = ((q - ko) * yan).sum(1) + .25 * w * np.sin(t / L * 9) + .6 * w * np.sin(t / L * 3.1 + 1); e2 = np.abs((q - ko)[:, 0]) if False else np.linalg.norm(q - ko, axis=1); g = np.sin(np.pi * np.clip(t / L, .02, .98)) ** .5 * (e2 < .30); d[m] += g * (-h * np.exp(-(e / w) ** 2) + .45 * h * np.exp(-((np.abs(e) - 1.9 * w) / (.8 * w)) ** 2))
    g = np.empty(len(P)); X = P * 2.3; g = AL.gur_dizi3(X, 17); d += .0045 * g * (np.abs(P[:, 0]) > .02) * np.clip((P[:, 2] + 6.0) / .4, .25, 1) * (tip != 2) * (tip != 4); return d
def son(k, P, F, o):
    N = bakis.vnorm(P, F); N[o, 0] = 0; N = bir(N); D = OZ.hesapla(k, P, N, F, None); S('öznitelikler'); P, F, D = aynala(P, F, o, D); N = bakis.vnorm(P, F); P = P + izler(P, N, D['tip'])[:, None] * N; return P, F, D
def parcalar(k, P, D):
    from scipy.spatial import cKDTree
    T = PC.hepsi(k); v, f, tip, kok = PC.topla(T); kb = np.zeros((len(v), 4), np.int32); ka = np.zeros((len(v), 4), np.float32); ka[:, 0] = 1; i = 0; ag = None
    for kem, n in T.kem:
        if isinstance(kem, str) and kem == 'dil': z = v[i:i + n, 2]; w = np.stack([np.clip((z + 6.75) / .16 + .5, 0, 1), np.clip((-7.25 - z) / .20 + .5, 0, 1)], 1); kb[i:i + n, :3] = [KEM.index(q) for q in ('cene', 'dil1', 'dil2')]; ka[i:i + n, 0] = w[:, 0]; ka[i:i + n, 2] = w[:, 1]; ka[i:i + n, 1] = 1 - w.sum(1)
        elif isinstance(kem, str): kb[i:i + n, 0] = KEM.index(kem)
        else:
            if ag is None: m = np.abs(P[:, 0]) < .05; ix = np.nonzero(m)[0]; ag = cKDTree(P[ix])
            j = ix[ag.query(kem + V(0, .06, 0))[1]]; kb[i:i + n] = D['kb'][j]; ka[i:i + n] = D['ka'][j]
        i += n
    r, p = PC.renkle(v, tip, kok); return dict(v=v.astype(np.float32), f=f.astype(np.int32), tip=tip.astype(np.int32), kok=kok.astype(np.float32), kb=kb, ka=ka, renk=r.astype(np.float32), puruz=p.astype(np.float32), tur='boynuz')
def boya(k, P, N, D):
    """Basit renkler (yalnız son3 sayfası için): koyu sırt, kan kırmızı böğür, tozlu turuncu karın, kararan kol ve ayak uçları."""
    Q = np.abs(P * [1, 0, 0]) + P * [0, 1, 1]; C = AL.govde_koor(Q, k.paket(), 0); a = np.degrees(C[:, 1]); z = P[:, 2]; y = P[:, 1]; Y = OZ.yst; g = AL.gur_dizi3(P * 3.1, 31); g2 = AL.gur_dizi3(P * 9.0, 32); kar = lambda A, B, t: A * (1 - t[:, None]) + B * t[:, None]; R = lambda *c: np.tile(np.array(c, float), (len(P), 1))
    c = kar(R(.105, .0085, .0062), R(.175, .012, .0080), Y(38, 85, a + 14 * g)); c = kar(c, R(.013, .006, .0055), 1 - Y(12, 40, a + 13 * g)); uc = np.maximum(1 - Y(-2.75, -1.55, y + .16 * g), Y(7.2, 10.4, z + .5 * g)); c = kar(c, R(.016, .0065, .006), .92 * uc); kf = z < -6.0
    kas = kf * Y(2.06, 2.20, y + .02 * g) * .85; c = kar(c, R(.015, .0065, .006), kas); c = kar(c, R(.085, .010, .007), kf * (1 - kas) * .5); W = D['ka']; kol = (np.isin(D['kb'], [KEM.index('kol_r'), KEM.index('kol_l')]) * W).sum(1); c = kar(c, R(.026, .008, .007), np.clip(kol * 1.1, 0, .9))
    ic = Y(.15, -.75, N[:, 0] * np.sign(P[:, 0])) * (y < -.6) * .5; c = kar(c, R(.20, .035, .018), ic); t = D['tip']; c[t == 1] = (np.array([.26, .115, .042]) * (1 + .25 * g2[:, None]) * (.75 + .5 * Y(.0, 1., (np.pi - C[:, 1:2]) * 2)))[t == 1]; c[t == 2] = (.11, .020, .021); c[t == 3] = .5 * c[t == 3] + .5 * np.array([.13, .024, .017]); c[t == 4] = (.022, .008, .007); c *= (1 + .16 * g2)[:, None]; return np.clip(c, .004, 1).astype(np.float32), np.where(t == 2, .30, .58 + .06 * g2).astype(np.float32)
if YALNIZ:
    k = sekil.hepsi(); d = np.load('govde.npz'); T = parcalar(k, d['v'].astype(float), {q: d[q] for q in ('kb', 'ka')}); np.savez('parca.npz', **T); S('parçalar: köşe %d üçgen %d' % (len(T['v']), len(T['f'])))
elif __name__ == '__main__':
    k = sekil.hepsi(); A = k.paket(); S('kurulum: %d parça, %d işlem' % (len(k.pi), len(k.oi))); P, F, o = birlestir(A); P, F, o = temizle(P, F, o); P = yumusat(P, F, o, (0, 1.62, -7.917), .060, 40); P, F, D = son(k, P, F, o); S('köşe %d üçgen %d' % (len(P), len(F))); T = parcalar(k, P, D); S('parçalar: köşe %d üçgen %d' % (len(T['v']), len(T['f'])))
    ad = '' if OL == 1 else '_k'; np.savez(f'govde{ad}.npz', v=P.astype(np.float32), f=F.astype(np.int32), tur='govde', **D); np.savez(f'parca{ad}.npz', **T); r, pr = boya(k, P, bakis.vnorm(P, F), D); np.savez(f'renkli{ad}.npz', v=P.astype(np.float32), f=F.astype(np.int32), renk=r, puruz=pr, tur='govde'); S('yazıldı')
    E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1).astype(np.int64); u, c = np.unique(E[:, 0] * len(P) + E[:, 1], return_counts=True); print('açık kenar', (c == 1).sum(), 'çoklu kenar', (c > 2).sum(), 'ağırlık toplamı', D['ka'].sum(1).min(), D['ka'].sum(1).max(), 'tip', np.bincount(D['tip']))
