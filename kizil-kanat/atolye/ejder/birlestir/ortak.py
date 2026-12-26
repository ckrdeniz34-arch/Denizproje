"""Ejderha montajının ortak aletleri: yollar, dosya yazma, ışın atma, ağ denetimi."""
import os, sys, json, time, zipfile, numpy as np
os.environ.setdefault('NUMBA_CACHE_DIR', '/tmp/kk_numba'); os.environ.setdefault('NUMBA_NUM_THREADS', '3')
KOK = os.path.dirname(os.path.abspath(__file__)); EJ = os.path.dirname(KOK); OYUN = os.path.dirname(os.path.dirname(EJ)); VERI = OYUN + '/veri/'
S = '/tmp/claude-0/s/783266936784/scratchpad/ej/'; D = S + 'ejder/'; os.makedirs(D, exist_ok=True); sys.path.insert(0, EJ)
ISK = json.load(open(EJ + '/iskelet.json')); KEM = [k['ad'] for k in ISK['kemik']]; KP = {k['ad']: np.array(k['p'], float) for k in ISK['kemik']}
T0 = time.time()
def yaz(*a): print(f'[{time.time() - T0:6.1f}]', *a, flush=True)
def birim(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-20)
def kay(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def kaydet(yol, **d):  # önce geçici ada yaz, sonra adını değiştir: kimse yarım dosya okumasın
    g = yol + '.yaz'
    with open(g, 'wb') as h: np.savez(h, **d)
    os.replace(g, yol); yaz('yazıldı', yol, {k: v.shape for k, v in d.items() if getattr(v, 'ndim', 0)})
def oku(yol): z = np.load(yol, allow_pickle=True); return {k: z[k] for k in z.files}
class Isin:
    """Embree sahnesi: at(o, d) -> (üçgen no, uzaklık, u, v); isabet yoksa no = -1"""
    def __init__(s, v, f):
        from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
        s.s = rs.EmbreeScene(); s.m = TriangleMesh(s.s, np.ascontiguousarray(v, np.float32), np.ascontiguousarray(f, np.int32)); s.f = f; s.v = v
    def at(s, o, d, uzak=None):
        r = s.s.run(np.ascontiguousarray(o, np.float32), np.ascontiguousarray(d, np.float32), dists=None if uzak is None else np.array(np.broadcast_to(uzak, len(o)), np.float32), query='INTERSECT', output=True); return r['primID'], r['tfar'], r['u'], r['v']
    def kapali(s, o, d, uzak): return s.s.run(np.ascontiguousarray(o, np.float32), np.ascontiguousarray(d, np.float32), dists=np.array(np.broadcast_to(uzak, len(o)), np.float32), query='OCCLUDED') >= 0
def denetle(v, f, ad=''):
    E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).astype(np.int64), 1); u, c = np.unique(E[:, 0] * len(v) + E[:, 1], return_counts=True); a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1) / 2
    hac = float((np.cross(v[f[:, 0]].astype(float), v[f[:, 1]].astype(float)) * v[f[:, 2]]).sum() / 6); yaz(ad, 'köşe', len(v), 'üçgen', len(f), 'açık kenar', int((c == 1).sum()), 'çoklu', int((c > 2).sum()), 'sıfır alan', int((a < 1e-12).sum()), 'alan m2', round(float(a.sum()), 2), 'hacim', round(hac, 2)); return int((c == 1).sum())
