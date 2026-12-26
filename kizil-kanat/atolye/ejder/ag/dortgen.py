"""2. adım: gerilmiş yüzeyde alan hizalı dörtgen ağ (Blender QuadriFlow, x aynalı), sonra gerçek yüzeye geri taşıma. python dortgen.py [dörtgen sayısı] [tohum] -> S/ejder/ag/dort.npz"""
import sys, time, numpy as np, bpy; from ortak import *; from scipy.spatial import cKDTree
def kur_mesh(v, f, ad='m'):
    me = bpy.data.meshes.new(ad); k = f.shape[1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', np.asarray(f, np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), k, np.int32)); me.update(calc_edges=True); return me
def al_mesh(me):
    v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); lt = np.zeros(len(me.polygons), np.int32); ls = lt.copy(); me.polygons.foreach_get('loop_total', lt); me.polygons.foreach_get('loop_start', ls); vi = np.zeros(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); return v.reshape(-1, 3).astype(float), [vi[a:a + k] for a, k in zip(ls, lt)]
@nb.njit(cache=True, parallel=True)
def en_yakin(P, NP, V, F, aday, N):
    """Aday köşelerin çevresindeki üçgenlerde en yakın nokta; ters bakan yüzey cezalı. Dönüş: üçgen, barisentrik."""
    n = len(P); TI = np.zeros(n, np.int64); BC = np.zeros((n, 3))
    for i in nb.prange(n):
        en = 1e18
        for t in aday[i]:
            if t < 0: continue
            a, b, c = V[F[t, 0]], V[F[t, 1]], V[F[t, 2]]; p = P[i]; ab = b - a; ac = c - a; ap = p - a; d1 = (ab * ap).sum(); d2 = (ac * ap).sum()
            if d1 <= 0 and d2 <= 0: u, w = 0., 0.
            else:
                bp = p - b; d3 = (ab * bp).sum(); d4 = (ac * bp).sum()
                if d3 >= 0 and d4 <= d3: u, w = 1., 0.
                else:
                    vc = d1 * d4 - d3 * d2
                    if vc <= 0 and d1 >= 0 and d3 <= 0: u, w = d1 / (d1 - d3), 0.
                    else:
                        cp = p - c; d5 = (ab * cp).sum(); d6 = (ac * cp).sum()
                        if d6 >= 0 and d5 <= d6: u, w = 0., 1.
                        else:
                            vb = d5 * d2 - d1 * d6
                            if vb <= 0 and d2 >= 0 and d6 <= 0: u, w = 0., d2 / (d2 - d6)
                            else:
                                va = d3 * d6 - d5 * d4
                                if va <= 0 and (d4 - d3) >= 0 and (d5 - d6) >= 0: w = (d4 - d3) / ((d4 - d3) + (d5 - d6)); u = 1 - w
                                else: q = 1 / (va + vb + vc); u = vb * q; w = vc * q
            r = a + ab * u + ac * w - p; d = (r * r).sum(); k = (N[t] * NP[i]).sum(); d = d * (1 + 8 * max(0., .5 - k)) + max(0., .1 - k) * .05 * 1.
            if d < en: en = d; TI[i] = t; BC[i, 0] = 1 - u - w; BC[i, 1] = u; BC[i, 2] = w
    return TI, BC
class Yuzey:
    """En yakın nokta aramaları için ince yüzey."""
    def __init__(s, v, f, k=14):
        s.v, s.f = np.asarray(v, float), np.asarray(f, np.int64); s.n = bir(np.cross(s.v[s.f[:, 1]] - s.v[s.f[:, 0]], s.v[s.f[:, 2]] - s.v[s.f[:, 0]])); s.ag = cKDTree(s.v); s.k = k; o = np.argsort(s.f.ravel(), kind='stable'); t = np.repeat(np.arange(len(s.f)), 3)[o]; kk = s.f.ravel()[o]; b = np.searchsorted(kk, np.arange(len(s.v))); say = np.diff(np.r_[b, len(kk)]); m = int(min(say.max(), 10)); s.kt = np.full((len(s.v), m), -1, np.int64)
        for j in range(m): u = say > j; s.kt[u, j] = t[b[u] + j]
    def bul(s, p, n): _, i = s.ag.query(p, k=s.k, workers=3); return en_yakin(np.asarray(p, float), np.asarray(n, float), s.v, s.f, s.kt[i].reshape(len(p), -1), s.n)
def ucgenle(v, Q, w=None):
    """Dörtgenleri böl: kısa köşegen / düz katlanma. Dönüş (F, kose): kose = tel çizimde görünecek kenarlar."""
    F, K_ = [], []
    for q in Q:
        if len(q) == 3: F.append(q); K_.append((1, 1, 1)); continue
        if len(q) > 4:
            for j in range(1, len(q) - 1): F.append((q[0], q[j], q[j + 1])); K_.append((1, j == len(q) - 2, j == 1))
            continue
        a, b, c, d = q; P = v[[a, b, c, d]]; n1 = np.cross(P[1] - P[0], P[2] - P[0]); n2 = np.cross(P[2] - P[0], P[3] - P[0]); m1 = np.cross(P[1] - P[0], P[3] - P[0]); m2 = np.cross(P[2] - P[1], P[3] - P[1]); ko = lambda x, y: (x @ y) / (np.linalg.norm(x) * np.linalg.norm(y) + 1e-20); s1 = ko(n1, n2) - .15 * np.linalg.norm(P[2] - P[0]) / (np.linalg.norm(P[3] - P[1]) + 1e-9); s2 = ko(m1, m2) - .15 * np.linalg.norm(P[3] - P[1]) / (np.linalg.norm(P[2] - P[0]) + 1e-9)
        if s1 >= s2: F += [(a, b, c), (a, c, d)]; K_ += [(1, 0, 1), (1, 1, 0)]
        else: F += [(a, b, d), (b, c, d)]; K_ += [(0, 1, 1), (1, 1, 0)] if False else [(0, 1, 1), (1, 0, 1)]
    return np.array(F, np.int64), np.array(K_, bool)
if __name__ == '__main__':
    t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True); H = np.load(IS + 'hazir.npz'); v, f, w = H['v'], H['f'], H['w']; hedef = int(sys.argv[1]) if len(sys.argv) > 1 else 10500; toh = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    iste = hedef * 1.36
    for deneme in range(4):  # QuadriFlow istenenden az verir: sayıya yaklaşana dek yeniden
        bpy.ops.wm.read_factory_settings(use_empty=True); me = kur_mesh(w, f); me.use_mirror_x = True; o = bpy.data.objects.new('g', me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True); r = bpy.ops.object.quadriflow_remesh(use_mesh_symmetry=True, use_preserve_sharp=False, use_preserve_boundary=False, smooth_normals=False, mode='FACES', target_faces=int(iste), seed=toh); q, Q = al_mesh(o.data); say(r, 'istenen', int(iste), 'dörtgen', len(Q), 'köşe', len(q), 'dörtgen olmayan', sum(len(x) != 4 for x in Q))
        if abs(len(Q) / hedef - 1) < .035: break
        iste *= (hedef / len(Q)) ** 1.05
    # iki yarı orta çizgide birleşir: açık kenar köşeleri aynadaki eşine kaynar, x = 0
    Q = np.array([x for x in Q if len(x) == 4], np.int64); E = np.sort(np.concatenate([np.stack([Q[:, i], Q[:, (i + 1) % 4]], 1) for i in range(4)]), 1); u, c = np.unique(E, axis=0, return_counts=True); ac = np.unique(u[c == 1]); d, i = cKDTree(q[ac]).query(q[ac] * [-1, 1, 1]); es = ac[i]; print('  orta çizgi', len(ac), 'en büyük eş uzaklığı', d.max()); y = np.arange(len(q)); y[ac] = np.minimum(ac, es); q[ac, 0] = 0; Q = y[Q]; k = np.unique(Q); z = np.full(len(q), -1); z[k] = np.arange(len(k)); q, Q = q[k], z[Q]
    E = np.sort(np.concatenate([np.stack([Q[:, i], Q[:, (i + 1) % 4]], 1) for i in range(4)]), 1); u, c = np.unique(E, axis=0, return_counts=True); say('kaynak sonrası köşe', len(q), 'dörtgen', len(Q), 'açık', (c == 1).sum(), 'fazla', (c > 2).sum(), 'Euler', len(q) - len(u) + len(Q)); np.savez(IS + 'dort_ham.npz', w=q, q=Q)
