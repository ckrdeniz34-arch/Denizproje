"""Yontucuların taslak gövdelerini küçültüp önizleme için alır; zarın böğür çizgisi gövdenin içinde mi diye ölçer."""
import numpy as np, fast_simplification as fs, trimesh
from ortak import *
S = '/tmp/claude-0/s/783266936784/scratchpad/ej/'
def al(ad, yol, parca=None, ayna=False):
    d = np.load(S + yol); v, f = d['v'].astype(np.float32), d['f'].astype(np.int32)
    if ayna: n = len(v); v, f = np.concatenate([v, v * [-1, 1, 1]]).astype(np.float32), np.concatenate([f, f[:, ::-1] + n]).astype(np.int32)
    v, f = fs.simplify(v, f, target_count=160000)
    if parca: p = np.load(S + parca); a, b = fs.simplify(p['v'].astype(np.float32), p['f'].astype(np.int32), target_count=60000); f = np.concatenate([f, b + len(v)]); v = np.concatenate([v, a])
    np.savez(B + f'g_{ad}.npz', v=v, f=f, tur='govde'); return v, f
d = np.load(B + 'kanat.npz'); D_ = __import__('pickle').load(open(B + 'ag_ham.pkl', 'rb')); H = D_['H']['p4g'][0]; X = D_['X']; yan = np.array([h[0] for h in H[2:]])
for ad, a in (('a', ('form_a/d1.npz', 'form_a/d1_p.npz')), ('b', ('form_b/_y1.npz', None, True))):
    v, f = al(ad, *a); m = trimesh.Trimesh(v, f, process=False); p = X[yan]; r = m.ray.intersects_location(np.concatenate([p, p]), np.concatenate([np.tile([1., 0, 0], (len(p), 1)), np.tile([0, 1., 0], (len(p), 1))]), multiple_hits=False); dis = np.full(2 * len(p), np.nan); dis[r[1]] = np.linalg.norm(r[0] - np.concatenate([p, p])[r[1]], axis=1); print(ad, 'yana doğru deriye uzaklık (boş: gövde dışında)'); [print('  z=%.2f y=%.2f x=%.2f  yan %.3f  üst %.3f' % (*q[[2, 1, 0]], dis[i], dis[i + len(p)])) for i, q in enumerate(p) if i % 2 == 0]
