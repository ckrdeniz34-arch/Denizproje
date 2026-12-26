"""İlk kaba sürüm (v0): yontudan sadeleştirme + xatlas + en yakın köşenin ağırlığı. python v0.py [govde.npz parca.npz]"""
import sys, time, os, numpy as np, fast_simplification as fs, xatlas; from ortak import *; from scipy.spatial import cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True)
G, P = sys.argv[1:3] if len(sys.argv) > 2 else (CIK + 'ham.npz', CIK + 'ham_parca.npz') if os.path.exists(CIK + 'ham_parca.npz') else (S + 'form_a/govde.npz', S + 'form_a/parca.npz')
g, p = np.load(G), np.load(P); v, f = g['v'], g['f']; say(G, v.shape, f.shape)
# baş, ayaklar ve omuzlar büyütülerek sadeleştirilir: daha çok üçgen alırlar
w = v.astype(np.float32).copy(); k = np.interp(v[:, 2], [-8, -6.3, -5.5, 12], [1.75, 1.75, 1., 1.]); a = np.interp(v[:, 1], [-3.2, -2.5, -1.9, 9], [1.5, 1.5, 1., 1.]); w *= (np.maximum(k, a))[:, None]
q, h = fs.simplify(w, f.astype(np.int32), target_count=20000, agg=6); say('deri', h.shape); T = cKDTree(w); _, i = T.query(q); v1 = v[i]; tip = g['tip'][i]; kb, ka = g['kb'][i], g['ka'][i]
V, F, KB, KA, BO = [v1], [h], [kb], [ka], [np.where(tip == 1, 8, np.where(tip == 2, 6, np.where(v1[:, 2] < -6.0, 1, 0)))]; o = len(v1)
pv, pf = p['v'], p['f']; n, et = connected_components(coo_matrix((np.ones(len(pf) * 2), (np.r_[pf[:, 0], pf[:, 1]], np.r_[pf[:, 1], pf[:, 2]])), (len(pv),) * 2), False); say(n, 'parça'); BT = {10: 2, 11: 3, 12: 4, 13: 5, 14: 6, 15: 7}; HD = {10: 76, 11: 38, 12: 18, 13: 44, 14: 200, 15: 140}; fe = et[pf[:, 0]]; top = {}
for c in range(n):
    m = fe == c; vi = np.unique(pf[m]); ye = np.full(len(pv), -1); ye[vi] = np.arange(len(vi)); x = pv[vi].astype(np.float32); y = ye[pf[m]].astype(np.int32); t = int(p['tip'][vi[0]]); hd = HD[t]
    if t == 10 and np.ptp(x[:, 2]) > .9: hd = 300
    if len(y) > hd: q, h = fs.simplify(x, y, target_count=hd, agg=4)
    else: q, h = x, y
    if len(h) < 4: continue
    _, i = cKDTree(x).query(q); i = vi[i]; V.append(q); F.append(h + o); KB.append(p['kb'][i]); KA.append(p['ka'][i]); BO.append(np.full(len(q), BT[t])); o += len(q); top[t] = top.get(t, 0) + len(h)
v, f, kb, ka, bo = np.concatenate(V), np.concatenate(F), np.concatenate(KB), np.concatenate(KA), np.concatenate(BO); say('parça üçgenleri', top, 'toplam', len(f)); n = normal(v, f)
alan = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1).sum() / 2; tp = 2048 * np.sqrt(.80 / alan)
while True:  # tek kare 2048'e sığan en büyük yoğunluk
    at = xatlas.Atlas(); at.add_mesh(v.astype(np.float32), f.astype(np.uint32), n.astype(np.float32)); co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.2; co.max_cost = 4.; po = xatlas.PackOptions(); po.resolution = 2048; po.texels_per_unit = tp; po.padding = 6; po.bilinear = True; po.rotate_charts = True; at.generate(co, po, False)
    if at.atlas_count <= 1 and at.width <= 2048 and at.height <= 2048: break
    tp *= .96
vm, ff, uv = at[0]; uv = uv * np.array([at.width, at.height]) / 2048; say('uv', at.width, at.height, at.chart_count, 'ada, yoğunluk', round(tp), 'px/m')
v, n, kb, ka, bo = v[vm], n[vm], kb[vm], ka[vm], bo[vm]; d = dict(v=v, uv=uv, n=n, kb=kb, ka=ka / ka.sum(1, keepdims=True), bolge=bo); d['teg'] = teget(v, ff, uv, n)
# düzeyler: aynı köşeler, başka üçgenler (meshoptimizer)
import duzey; L = duzey.sade(v, ff, n, uv, d, [12000, 4000, 1100]); d['f'], d['f1'], d['f2'], d['f3'] = ff.astype(np.int32), *L; d['surum'] = 0
yaz_npz(CIK + 'dusuk.npz', **d); say(govde_yaz(VERI + 'ejder_govde.kkv', d, [d['f'], *L]))
