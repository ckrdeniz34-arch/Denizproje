"""İnsan türleri: gövdenin üstüne uzaklık alanıyla giysi ve zırh yontulur, sert eşyalar ayrı ağdır.
Kullanım: PY insanlar.py okcu [yontu|pisir]. Burada: ortak yontu aletleri (Kisi sınıfı)."""
from ortak import *
from govde import Govde, AD, ID, ANA
RENK = dict(deniz='#2f8474', deniz2='#21665a', altin='#c9a75a', krem='#d9ceb2', yun='#4b4a3b', yun2='#38392f', deri='#6a452b', deri2='#4a301f', celik='#9aa0a4', demir='#6c7176', zincir='#83888c', ten='#b98766', ten2='#a06f52', keten='#c3b394', keten2='#a8946f', pantolon='#544738', pantolon2='#43392e', cizme='#4a3526', cizme2='#33251b', odun='#7d5a37', saman='#c8a45b', sac='#3a281c')
def tac(x, y, w):
    """taç arması: (x, y) merkeze göre, w yarı genişlik -> maske 0..1 (1 = arma)"""
    x, y = np.asarray(x) / w, np.asarray(y) / w; ax = abs(x); e = .06
    bant = ss(e, -e, np.maximum(ax - .92, abs(y + .52) - .15)); govde_ = -1.
    ust = np.full(x.shape, -.40)
    for c, h, g in ((0, .72, .34), (.62, .50, .30)): t = 1 - abs(ax - c) / g; ust = np.maximum(ust, -.40 + np.maximum(t, 0) * (h + .40))
    ust = np.where(ax > .92, -9., ust); dis = ss(e, -e, np.maximum(y - ust, -.30 - y)); top = np.maximum(ss(.11 + e, .11 - e, np.hypot(ax - 0, y - .80)), ss(.095 + e, .095 - e, np.hypot(ax - .66, y - .58))); return np.maximum(np.maximum(bant, dis), top)
class Kisi:
    """alan(P, B) -> [(ad, uzaklık, (renk işlevi), pürüz, metal, sınıf)]: her katman bir kumaş/zırh; en dıştaki görünür"""
    def __init__(s, ad, govde, h=.0065, tohum=1): s.ad, s.G, s.h, s.R = ad, govde, h, np.random.default_rng(tohum); s.esya = []; s.tohum = tohum
    def yer(s, P):
        """bir nokta kümesi için gövde bilgileri: uzaklık, ağırlıklar, normal"""
        d, i = s.G.uzak(P); W = s.G.sW[i]; q = lambda *a: W[:, [ID[n] for n in a]].sum(1); return dict(P=P, d=d, W=W, x=P[:, 0], y=P[:, 1], z=P[:, 2], ax=abs(P[:, 0]), kol=q('upperarm_l', 'upperarm_r', 'lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r'), onk=q('lowerarm_l', 'lowerarm_r', 'hand_l', 'hand_r'), el=q('hand_l', 'hand_r'), bacak=q('thigh_l', 'thigh_r', 'calf_l', 'calf_r', 'foot_l', 'foot_r'), bas=q('head', 'neck'))
    def uzuv(s, B, a, b):
        """a-b eklemleri boyunca 0..1 yer (iki yan birlikte)"""
        J = s.G.j; P = B['P'] * [1, 1, 1]; Q = P.copy(); Q[:, 0] = abs(Q[:, 0]); A, C = J[a + '_r'], (J[b + '_r'] if b + '_r' in J else s.G.uclar[b + '_r']); d = C - A; return (Q - A) @ d / (d @ d), np.linalg.norm(d)
    def yontu(s, alan, lo=(-.66, -.02, -.48), hi=(.66, 2.0, .46), pay=.17, tohumlar=None):
        import time; t0 = time.time(); g = Izgara(lo, hi, s.h); k = 5; g0 = Izgara(lo, hi, s.h * k); d0, _ = s.G.t.query(g0.P, workers=3); a0 = (d0 < pay); a0 = a0 | tohumlar(g0.P) if tohumlar else a0; a0 = a0.reshape(g0.n); ix = [np.minimum((np.arange(n) + k // 2) // k, g0.n[i] - 1) for i, n in enumerate(g.n)]; m = a0[np.ix_(*ix)].ravel(); P = g.P[m]; B = s.yer(P); K = alan(P, B); D = np.full(len(g.P), .08); D[m] = np.min([q[1] for q in K], 0); V, F = g.ag(np.clip(D, -.08, .08))
        c = bilesen(F, len(V)); n = np.bincount(c); buyuk = n > 400; tut = buyuk[c]; F = F[tut[F].all(1)]; V, F, _ = temizle(V, F)  # kopuk kırıntıları at
        B = s.yer(V); K = alan(V, B); Dn = np.stack([q[1] for q in K], 1); no = Dn.argmin(1); N = koseN(V, F); s.V, s.F, s.N, s.B, s.no = V, F, N, B, no; s.renk = np.zeros((len(V), 3)); s.pz = np.zeros(len(V)); s.mt = np.zeros(len(V)); s.sn = np.zeros(len(V)); s.gec = np.zeros(len(V)); s.katad = [q[0] for q in K]
        for i, q in enumerate(K):
            k_ = no == i
            if not k_.any(): continue
            r = q[2](V[k_], N[k_]) if callable(q[2]) else np.tile(lin(q[2]), (k_.sum(), 1)); s.renk[k_] = r; s.pz[k_] = q[3]; s.mt[k_] = q[4]; s.sn[k_] = q[5]
        print(f'  {s.ad}: yontu {len(V)} köşe {len(F)} üçgen {time.time() - t0:.1f} sn', flush=True); return s
    def ekle(s, ad, V, F, renk, bag, puruz=.7, metal=0., sinif=0, dusuk=None, gecir=0., onem=1.0, lod=(1, 1, 1)):
        """sert eşya: kemik adına ya da ağırlık dizisine bağlı ayrı ağ. dusuk: (V, F) elle az çokgenli hâli; lod: her düzeyde çizilsin mi"""
        V = np.asarray(V, float); n = len(V); r = np.tile(lin(renk), (n, 1)) if isinstance(renk, str) else np.asarray(renk, float); s.esya.append(dict(ad=ad, V=V, F=np.asarray(F), renk=r, bag=bag, pz=np.broadcast_to(puruz, n).astype(float), mt=np.broadcast_to(metal, n).astype(float), sn=np.full(n, float(sinif)), gec=np.full(n, float(gecir)), dusuk=dusuk, onem=onem, lod=lod))
    def boya_son(s, kir='#3d3024', ao_uz=.5):
        """girinti karartma, kenar aşınması, ayak ucundan yukarı toz"""
        V, F, e = birles([(s.V, s.F, dict(renk=s.renk, pz=s.pz, mt=s.mt, sn=s.sn, gec=s.gec))] + [(q['V'], q['F'], dict(renk=q['renk'], pz=q['pz'], mt=q['mt'], sn=q['sn'], gec=q['gec'])) for q in s.esya]); N = koseN(V, F); I = Isin(V, F); a = ao(V, N, I, 40, ao_uz, .005, zemin=0.0); y = yumusat(V, F, 6, .6); ci = np.clip(((V - y) * N).sum(1) / .0035, -1, 1); g = gur(V, .09, 5, 4); r = e['renk'] * (1 + .10 * (gur(V, .035, 2) - .5) * 2)[:, None] * (1 + .16 * (g - .5) * 2)[:, None]; r = r * (1 + .30 * np.maximum(ci, 0) - .35 * np.maximum(-ci, 0))[:, None]; t = ss(.55, .0, V[:, 1]) * (.25 + .75 * ss(.35, .7, g)); r = r * (1 - .55 * t[:, None]) + lin(kir) * .55 * t[:, None]
        s.tum = dict(kat=np.concatenate([s.no, np.full(len(V) - len(s.no), -1)]), katad=np.array(s.katad), nb=len(s.V), nfb=len(s.F), V=V, F=F, N=N, ao=a, renk=np.clip(r, .004, .95), pz=np.clip(e['pz'] + .10 * (g - .5) - .06 * np.maximum(ci, 0) * e['mt'], .12, 1), mt=e['mt'], sn=e['sn'], gec=e['gec']); return s
    def bak(s, yol, **k): t = s.tum; return bak(yol, t['V'], t['F'], t['renk'] * (.35 + .65 * t['ao'])[:, None], N=t['N'], puruz=t['pz'], metal=t['mt'], **k)
# ---------------------------------------------------------------- hazır biçimler (eşya)
def cevir(prof, n=24, merkez=(0, 0, 0), eksen=(0, 1, 0), kapa=True, faz=0.):
    """(r, h) eğrisini eksen çevresinde döndür"""
    e = birim(np.asarray(eksen, float)); T, B = cerceve(e[None]); T, B = T[0], B[0]; a = np.arange(n) / n * 2 * math.pi + faz; V = [np.asarray(merkez, float) + e * h + (T * np.cos(a)[:, None] + B * np.sin(a)[:, None]) * r for r, h in prof]; V = np.concatenate(V); F = []; m = len(prof)
    for i in range(m - 1):
        for j in range(n): k = (j + 1) % n; a_, b, c, d = i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j; F += [(a_, b, c), (a_, c, d)]
    if kapa: V = np.concatenate([V, [np.asarray(merkez) + e * prof[0][1], np.asarray(merkez) + e * prof[-1][1]]]); F += [(m * n, (j + 1) % n, j) for j in range(n)] + [(m * n + 1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n) for j in range(n)]
    F = np.array(F); return (V, F[:, ::-1]) if _ters_mi(V, F) else (V, F)
def _ters_mi(V, F): a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; return (np.cross(a - V.mean(0), b - V.mean(0)) * (c - V.mean(0))).sum() < 0
def boru(noktalar, yaricap, n=8, kesit=(1, 1), yon=None, kapa=True):
    """nokta dizisi boyunca boru; yaricap sayı ya da nokta başına; kesit: (yan, dik) ezme; yon: kesitin dik ekseni"""
    P = np.asarray(noktalar, float); m = len(P); r = np.broadcast_to(np.asarray(yaricap, float), m); V = []; up = np.asarray(yon, float) if yon is not None else None; pr = None
    for i in range(m):
        d = birim(P[min(i + 1, m - 1)] - P[max(i - 1, 0)])
        if up is not None: s_ = np.cross(d, up); s_ = birim(s_) if np.linalg.norm(s_) > 1e-4 else pr
        else: s_ = cerceve(d[None])[0][0] if pr is None else birim(pr - d * (pr @ d))
        pr = s_; h = np.cross(s_, d); a = (np.arange(n) + .5) / n * 2 * math.pi; V.append(P[i] + (s_ * np.cos(a)[:, None] * kesit[0] + h * np.sin(a)[:, None] * kesit[1]) * r[i])
    V = np.concatenate(V); F = []
    for i in range(m - 1):
        for j in range(n): k = (j + 1) % n; a_, b, c, d = i * n + j, i * n + k, (i + 1) * n + k, (i + 1) * n + j; F += [(a_, b, c), (a_, c, d)]
    if kapa: F += [(0, j + 1, j) for j in range(1, n - 1)] + [((m - 1) * n, (m - 1) * n + j, (m - 1) * n + j + 1) for j in range(1, n - 1)]
    F = np.array(F); return (V, F[:, ::-1]) if _ters_mi(V, F) else (V, F)
def yuzey(f, nu, nv, kalin=0., ikiyuz=False):
    """f(u, v) dizi alır -> (…, 3). ızgara yüzeyi; kalin > 0: arka yüzü ve kenarıyla kapalı"""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = f(u, v).reshape(-1, 3); F = []
    for j in range(nv - 1):
        for i in range(nu - 1): a = j * nu + i; F += [(a, a + nu, a + nu + 1), (a, a + nu + 1, a + 1)]
    F = np.array(F)
    if kalin <= 0: return P, F
    N = koseN(P, F); V = np.concatenate([P + N * kalin / 2, P - N * kalin / 2]); n = len(P); G = [F, F[:, ::-1] + n]; k = [i for i in range(nu)] + [j * nu + nu - 1 for j in range(1, nv)] + [(nv - 1) * nu + i for i in range(nu - 2, -1, -1)] + [j * nu for j in range(nv - 2, 0, -1)]; E = []
    for a, b in zip(k, k[1:] + k[:1]): E += [(a, b, b + n), (a, b + n, a + n)]
    return V, np.concatenate(G + [np.array(E)])
