"""Yüksek ağ -> oyun ağı: gömülü üçgenleri at, her parçayı ayrı sadeleştir, halka/bakla/sarkıt gibi düzgün parçaların az üçgenli eşini ekle, UV aç (xatlas), köşe yönleri, ağırlıklar.
$PY ag.py -> S/karli/dev/is/dusuk.npz   (v, f, uv, n düz yön, nk kafes yönü, kb, ka, bol bölge, lev levha no, par parça no)
bölge: 0 kaya, 1 levha buzu, 2 demir, 3 eklem buzu, 4 göz, 5 kule taşı, 6 sarkıt"""
import sys, os, pickle, time, numpy as np, fast_simplification as fs, xatlas
sys.path.insert(0, os.path.dirname(__file__)); from yontu import *; from iskelet import NO, YER, HALKA; import numba as nb
@nb.njit(parallel=True, fastmath=True, cache=True)
def derin(X, P, D):  # noktanın parçanın tabanına uzaklığı
    O = np.empty(len(X), np.float32); S = np.arange(len(P))
    for i in nb.prange(len(X)): O[i] = taban(X[i, 0], X[i, 1], X[i, 2], P, D, S, len(S))
    return O
GOV = ('kok', 'bel', 'gogus', 'gogus2', 'boyun', 'kurek')
# üçgen payı ağırlığı: yüzün ve göğsün payı büyük, görünmeyen eklem buzu küçük
def pay(a): return 2.3 if a == 'kafa' else 1.9 if a == 'cene' else 1.15 if a == 'gogus2' else .75 if a.startswith('oz_') else 1.35 if a.startswith('levha') else .6 if a == 'gurz' else .8 if a.startswith('kaya') else .8 if a[:4] in ('kok', 'bel') else 1.15 if a[0] == 'p' or a[:3] in ('bas', 'el_') else 1.
def sik(a): return 1.75 if a == 'kafa' else 1.45 if a == 'cene' else 1.12 if a == 'gogus2' else .55 if a.startswith('oz_') else .5 if a == 'gurz' else .75 if a.startswith('kaya') else 1.05 if a.startswith('levha') else 1.1 if a[0] == 'p' or a[:3] in ('bas', 'el_') else .85 if a[:4] in ('ayak', 'parm') else 1.  # doku sıklığı
def kaynas(v, f):  # aynı yerdeki köşeleri birleştir, boş üçgeni at
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 2] != f[:, 0])]; u, i = np.unique(f, return_inverse=True); return v[u], i.reshape(-1, 3)
def alanlar(v, f): return np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
def yonler(v, f): a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.stack([np.bincount(f.ravel(), np.repeat(a[:, k], 3), len(v)) for k in range(3)], 1); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
ACIK = dict(bel=12, gogus=12, gogus2=13, boyun=20, kafa=24, cene=22, kurek=20, kol=78, onkol=70, el=36, bas1=35, bas2=45, p1a=55, p1b=60, p2a=55, p2b=60, p3a=55, p3b=60, but=55, baldir=60, ayak=30, parmak=25)
def pozlar(n, tohum=4):  # rastgele duruşlar: kemik -> 3x4 (dinlenmeden dünyaya); hangi üçgen hiç görünmüyor bulmak için
    from scipy.spatial.transform import Rotation as Rt; from iskelet import kemikler
    K = kemikler(); r = np.random.default_rng(tohum); O = []
    for i in range(n):
        M = []
        for k in K:
            p = np.array(k['p']); a = ACIK.get(k['ad'].split('_')[0], 0) * (i > 0); e = r.uniform(-1, 1, 3) * a * [1, .5, .6]; b = k['ad'].split('_')[0]
            if b == 'onkol': e[0] = abs(e[0]) * 1.3
            if b == 'baldir': e[0] = -abs(e[0]) * 1.4
            if b[0] == 'p' and len(b) == 3 or b in ('bas1', 'bas2'): e[0] = abs(e[0]) * 1.2
            L = np.eye(4); L[:3, :3] = Rt.from_euler('xyz', e, degrees=True).as_matrix(); L[:3, 3] = p - L[:3, :3] @ p; M.append(L if k['ana'] < 0 else M[k['ana']] @ L)
        O.append(np.array(M))
    return O
def gorunur(P, n=9, kac=26, pay=.035):  # parçaların üçgenleri: herhangi bir duruşta dışarıdan görünüyor mu
    from bakis import sahne, at, isinyon
    v = np.concatenate([p[3] for p in P]); b = np.cumsum([0] + [len(p[3]) for p in P]); f = np.concatenate([p[4] + b[i] for i, p in enumerate(P)]); kem = np.concatenate([np.full(len(p[3]), NO[p[1]]) for p in P]); en = np.zeros(len(f))
    for t, M in enumerate(pozlar(n)):
        A = M[kem]; w = (A[:, :3, :3] * v[:, None]).sum(2) + A[:, :3, 3]; S = sahne(w, f); N = np.cross(w[f[:, 1]] - w[f[:, 0]], w[f[:, 2]] - w[f[:, 0]]); N = np.where(np.linalg.norm(N, axis=1)[:, None] > 1e-9, N, [0, 1., 0]); N /= np.linalg.norm(N, axis=1)[:, None]; g = np.zeros(len(f)); r = np.random.default_rng(t)
        for e in isinyon(N, kac, t): u = r.random((len(f), 2)); q = u.sum(1) > 1; u[q] = 1 - u[q]; c = w[f[:, 0]] * (1 - u.sum(1))[:, None] + w[f[:, 1]] * u[:, :1] + w[f[:, 2]] * u[:, 1:]; g += at(S, c + N * .04, e, 60)[0] < 0
        en = np.maximum(en, g / kac)
    return [en[np.r_[0, np.cumsum([len(p[4]) for p in P])][i]:np.cumsum([len(p[4]) for p in P])[i]] > pay for i in range(len(P))]
if __name__ == '__main__':
    t0 = time.time(); g = np.load(IS + 'yuksek.npz'); O = pickle.load(open(IS + 'parca.pkl', 'rb')); ad = [str(a) for a in g['ad']]; V, F, no = g['v'], g['f'], g['no']; HEDEF = int(al('--hedef', 20300)); fn = no[F[:, 0]]; H = {}
    for i, a in enumerate(ad):
        f = F[fn == i]; b = f.min(); v = V[b:f.max() + 1].astype(np.float64); f = f - b; o = O[a]; gm = np.zeros(len(v), bool)
        if a[:4] not in ('kaya', 'gurz'):
            for c in ad:
                if c == a or c[:4] in ('kaya', 'gurz') or c.startswith('levha'): continue
                q = O[c]
                if a.startswith('levha') and c[:3] != 'oz_' and q['kemik'] == o['kemik']: m = -.05
                elif q['kemik'] == o['kemik']: m = -.35 if c[:3] != 'oz_' else -.8
                elif c[:3] == 'oz_': m = -1.6
                elif a[:3] == 'oz_': m = -.55
                elif q['kemik'].split('_')[0] in GOV and o['kemik'].split('_')[0] in GOV: m = -1.0
                else: m = -1.45
                e = [k for k in range(len(q['P'])) if q['P'][k, 1] == 0]; r = max(np.linalg.norm(q['P'][k, 3:6] - v.mean(0)) + q['P'][k, 6:9].max() for k in e)
                if r > 60: continue
                gm |= derin(v, q['P'], q['D']) < m
        k = ~(gm[f].all(1)); H[a] = kaynas(v, f[k])
    # iki kat sıklıkta sadeleştir, hiçbir duruşta görünmeyeni at, sonra hedefe indir
    def indir(v, f, h): v2, f2 = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_count=min(h, len(f) - 2), agg=6 if h > 3000 else 7); return kaynas(v2.astype(np.float64), f2)
    W = {a: alanlar(*H[a]).sum() ** .82 * pay(a) for a in H}; top = sum(W.values()); Q = []
    for a in H: v, f = indir(*H[a], max(int(4 * HEDEF * W[a] / top), 200)); Q.append([a, O[a]['kemik'], 0, v, f])
    govde_ = [q for q in Q if q[0][:4] not in ('kaya', 'gurz')]; G_ = gorunur(govde_)
    for q, k in zip(govde_, G_):
        for _ in range(1): e = np.bincount(q[4][k].ravel(), minlength=len(q[3])) > 0; k = k | (e[q[4]].sum(1) >= 2)  # kıyıda bir sıra pay
        H[q[0]] = kaynas(q[3], q[4][k])
    print('görünen', round(sum(alanlar(*H[a]).sum() for a in H)), 'm2', sum(len(H[a][1]) for a in H), round(time.time() - t0, 1), 'sn', flush=True); W = {a: alanlar(*H[a]).sum() ** .82 * pay(a) for a in H}; top = sum(W.values()); P = []
    for a in H:
        v, f = H[a]; h = max(int(HEDEF * W[a] / top), 24); v2, f2 = indir(v, f, h); o = O[a]; bol = {0: 0, 1: 1, 3: 3, 5: 5}[o['mal']]; P.append([a, o['kemik'], bol, v2, f2, sik(a), i])
    for i, h in enumerate(HALKALAR): v, f = halka_ag(h, 26 if i == 0 else 20, False); P.append([f'halka{i}', f'bilezik{i}', 2, v, f, 1.0, 0])
    for i, (c, r) in enumerate(GOZ): v, f = kure_ag(c, r, 14, 8); P.append([f'goz{i}', 'kafa', 4, v, f, 1.0, 0])
    for i in range(2): v, f = bakla_ag(False, i); P.append([f'bakla{i}', 'zsag0', 2, v + [26 + i * 2, 8, 0], f, 1.6, 0])
    SL = sacaklar(); en = int(np.argmin([abs(L - 3) + abs(y - .3) * 5 for _, _, L, y, _ in SL])); k, p, L, y, t = SL[en]; v, f = sacak_ag(p, L, y, t, 3, 4, False); P.append([f'sacak{en}', k, 6, v, f, 1.5, 0])
    # UV: sıklık payı kadar büyütülmüş ağlar tek atlasa
    def yumusa(v, f, tur):  # pürüzlü kayada adalar parçalanmasın: yerleşim yumuşatılmış ağdan hesaplanır
        e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); w = np.bincount(e[:, 0], minlength=len(v)).astype(float)
        for _ in range(tur): v = .45 * v + .55 * np.stack([np.bincount(e[:, 0], v[e[:, 1], k], len(v)) for k in range(3)], 1) / np.maximum(w, 1)[:, None]
        return v
    YT = int(al('--yumusa', 3)); A = xatlas.Atlas(); [A.add_mesh(((yumusa(p[3], p[4], YT) if p[2] in (0, 1, 3) else p[3]) * p[5]).astype(np.float32), p[4].astype(np.uint32)) for p in P]; c = xatlas.ChartOptions(); c.max_cost = 26.; c.normal_deviation_weight = .8; c.roundness_weight = .01; c.straightness_weight = 2.; c.normal_seam_weight = .6; c.max_iterations = 2; q = xatlas.PackOptions(); q.resolution = 2048; q.padding = 5; q.bilinear = True; q.bruteForce = '--iyi' in sys.argv; A.generate(c, q); print('atlas', A.width, A.height, 'doluluk', round(A.utilization, 3), 'texel/m', round(A.texels_per_unit * 2048 / max(A.width, A.height), 1), 'ada', A.chart_count, round(time.time() - t0, 1), 'sn', flush=True)
    G_ = [A.get_mesh(j) for j in range(len(P))]; ra_ = np.concatenate([alanlar(P[j][3][m[0]], m[1].astype(int)) * P[j][5] ** 2 for j, m in enumerate(G_)]); ru = np.concatenate([alanlar(np.c_[m[2] * [A.width, A.height], np.zeros(len(m[2]))], m[1].astype(int)) for m in G_]) * (2048 / max(A.width, A.height)) ** 2; t_ = np.sqrt(ru / np.maximum(ra_, 1e-9)); o_ = np.argsort(t_); c_ = np.cumsum(ra_[o_]) / ra_.sum(); print('gerçek doluluk', round(ru.sum() / 2048 ** 2, 3), 'texel/m yüzdelikleri %5 %20 %50 %90:', [round(float(t_[o_][np.searchsorted(c_, q)]), 1) for q in (.05, .2, .5, .9)])
    if '--dene' in sys.argv: sys.exit()
    if A.atlas_count > 1 or max(A.width, A.height) > 2100: print('UYARI atlas', A.atlas_count)
    o = dict(v=[], f=[], uv=[], n=[], nk=[], kb=[], ka=[], bol=[], lev=[], par=[]); N = 0; ek = []; adl = [p[0] for p in P]; S = max(A.width, A.height)
    def ekle(j, v, f, uv, n, nk, kem, bol, lev=0, ag=None):
        global N
        m = len(v); kb = np.zeros((m, 4), np.uint8); ka = np.zeros((m, 4), np.float32); kb[:, 0] = NO[kem]; ka[:, 0] = 1
        if ag is not None: kb, ka = ag
        for a, b in zip(('v', 'f', 'uv', 'n', 'nk', 'kb', 'ka', 'bol', 'lev', 'par'), (v, f + N, uv, n, nk, kb, ka, np.full(m, bol, np.uint8), np.full(m, lev, np.uint8), np.full(m, j, np.int16))): o[a].append(b)
        N += m
    def karis(x, a, b, ka_, kb_, w):  # eklem buzu: a ucundan b ucuna yumuşak ağırlık
        a, b = np.array(a, float), np.array(b, float); d = b - a; t = ((x - a) @ d) / (d @ d); t = np.clip((t - .5) * w + .5, 0, 1); t = t * t * (3 - 2 * t); kb = np.zeros((len(x), 4), np.uint8); kw = np.zeros((len(x), 4), np.float32); kb[:, 0] = NO[ka_]; kb[:, 1] = NO[kb_]; kw[:, 0] = 1 - t; kw[:, 1] = t; return kb, kw
    for j, p in enumerate(P):
        vm, fi, uv = A.get_mesh(j) if hasattr(A, 'get_mesh') else A[j]; fi = fi.astype(np.int64); v = p[3][vm]; n = yonler(v, fi); nk = yonler(p[3], p[4])[vm]; uv = uv * [A.width / S, A.height / S]; a = p[0]; ag = None; lev = int(a[5:]) + 1 if a.startswith('levha') else 0
        if a.startswith('oz_'):
            s = a[-2:] if a[-2] == '_' else ''; t = a[3:].replace(s, '') if s else a[3:]; b = {'bel': ('kok', 'bel', 1.6), 'gogus': ('bel', 'gogus', 1.6), 'boyun': ('gogus2', 'boyun', 1.4), 'omuz': ('kurek', 'kol', 1.5), 'dirsek': ('kol', 'onkol', 1.8), 'bilek': ('onkol', 'el', 1.8), 'kalca': ('kok', 'but', 1.5), 'diz': ('but', 'baldir', 1.8), 'ayak': ('baldir', 'ayak', 1.8)}[t]; z = O[a]['P'][0]; R = z[9:18].reshape(3, 3); u0, u1 = z[3:6] - R[:, 1] * (z[7] + z[6]), z[3:6] + R[:, 1] * (z[7] + z[8]); s0 = '' if b[0] in ('kok', 'bel', 'gogus2') else s; ag = karis(v, u0, u1, b[0] + s0, b[1] + s, b[2])
        if a.startswith('bakla'): proto = (v, fi, uv, n, nk); ek.append((j, *proto, a)); continue
        if a.startswith('sacak'): SAC = (j, fi, uv, vm); continue
        ekle(j, v, fi, uv, n, nk, p[1], p[2], lev, ag)
    M0 = N; j, fi, uv, vm = SAC; gelen = 0
    for i, (k, p, L, y, t) in enumerate(SL):  # bütün sarkıtlar aynı ada: pişirilen örnek 'en'
        v, f = sacak_ag(p, L, y, t, 3, 4, False); n = yonler(v, f); ekle(j if i == en else -2, v[vm], fi, uv, n[vm], n[vm], k, 6)
    for a, m in HALKA.items():  # baklalar: kemik uzayında (kemik kökte), sıra ile çeyrek döner; son bakla kırık
        for i in range(m):
            b = 1 if i == m - 1 else 0; j, v, fi, uv, n, nk, _ = ek[b]; q = np.array([26 + b * 2, 8, 0]); ekle(j if a == 'zsag' and i in (0, m - 1) else -2, v - q, fi, uv, n, nk, f'{a}{i}', 2)
    o = {a: np.concatenate(b) for a, b in o.items()}; o['ad'] = np.array(adl); np.savez(IS + 'dusuk.npz', **o); al_ = alanlar(o['v'], o['f']); print(len(o['f']), 'üçgen', len(o['v']), 'köşe', 'alan', round(al_.sum()), 'm2', 'sarkıt', len(SL), round(time.time() - t0, 1), 'sn')
    for a in ('kafa', 'gogus2', 'kol_r', 'el_r', 'p1a_r', 'levha0', 'oz_bel', 'gurz', 'kaya0', 'halka0', 'bakla0'): j = adl.index(a); print(a, int((o['par'][o['f'][:, 0]] == j).sum()), end=' | ')
