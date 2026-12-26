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
    W = {a: alanlar(*H[a]).sum() ** .82 * pay(a) for a in H}; top = sum(W.values()); P = []
    for a in H:
        v, f = H[a]; h = max(int(HEDEF * W[a] / top), 24); v2, f2 = fs.simplify(v.astype(np.float32), f.astype(np.int32), target_count=min(h * 4, len(f) - 2), agg=6); v2, f2 = fs.simplify(v2, f2, target_count=h, agg=7); v2, f2 = kaynas(v2.astype(np.float64), f2); o = O[a]; bol = {0: 0, 1: 1, 3: 3, 5: 5}[o['mal']]; P.append([a, o['kemik'], bol, v2, f2, sik(a), i])
    for i, h in enumerate(HALKALAR): v, f = halka_ag(h, 26 if i == 0 else 20, False); P.append([f'halka{i}', h[0], 2, v, f, 1.0, 0])
    for i, (c, r) in enumerate(GOZ): v, f = kure_ag(c, r, 8, 5); P.append([f'goz{i}', 'kafa', 4, v, f, 1.0, 0])
    for i in range(2): v, f = bakla_ag(False, i); P.append([f'bakla{i}', 'zsag0', 2, v + [26 + i * 2, 8, 0], f, 1.6, 0])
    SL = sacaklar(); en = int(np.argmin([abs(L - 3) + abs(y - .3) * 5 for _, _, L, y, _ in SL])); k, p, L, y, t = SL[en]; v, f = sacak_ag(p, L, y, t, 3, 4, False); P.append([f'sacak{en}', k, 6, v, f, 1.5, 0])
    # UV: sıklık payı kadar büyütülmüş ağlar tek atlasa
    A = xatlas.Atlas(); [A.add_mesh((p[3] * p[5]).astype(np.float32), p[4].astype(np.uint32)) for p in P]; c = xatlas.ChartOptions(); c.max_cost = 9.; c.normal_deviation_weight = 1.0; c.roundness_weight = .02; c.straightness_weight = 3.; c.normal_seam_weight = 1.; c.max_iterations = 3; q = xatlas.PackOptions(); q.resolution = 2048; q.padding = 5; q.bilinear = True; q.bruteForce = '--iyi' in sys.argv; A.generate(c, q); print('atlas', A.width, A.height, 'doluluk', round(A.utilization, 3), 'ada', A.chart_count, round(time.time() - t0, 1), 'sn', flush=True)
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
