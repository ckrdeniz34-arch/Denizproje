"""Deri bağını sınamak için basit iskelet bükme. python poz.py cikti.png acilar 'cene:35,0,0;boyun3:10,20,0' [--en 800] [--aci ..]  (derece; x: burun aşağı +, y: sola dönüş +, z)"""
import sys, numpy as np; from alet import ISK, KN; import hizli
from scipy.spatial.transform import Rotation as Ro
def bukum(rot):
    n = len(ISK['kemik']); R = np.repeat(np.eye(3)[None], n, 0); T = np.zeros((n, 3)); P = np.array([b['p'] for b in ISK['kemik']], float)
    for i, b in enumerate(ISK['kemik']):
        q = rot.get(b['ad'], (0, 0, 0)); q = (Ro.from_euler('xyz', q, degrees=True) if len(q) == 3 else Ro.from_rotvec(np.radians(q[3]) * np.array(q[:3]) / np.linalg.norm(q[:3]))).as_matrix(); a = b['ana']  # üç açı ya da eksen+açı
        if a < 0: R[i] = q; T[i] = P[i]
        else: R[i] = R[a] @ q; T[i] = T[a] + R[a] @ (P[i] - P[a])
    return R, T, P
def deri(d, rot):
    R, T, P = bukum(rot); v = d['v'].astype(float); kb, ka = d['kb'], d['ka']; Y = np.zeros_like(v)
    for q in range(4): i = kb[:, q]; Y += ka[:, q:q + 1] * (np.einsum('nij,nj->ni', R[i], v - P[i]) + T[i])
    return Y
def oku(s):
    r = {}
    for p in s.split(';'):
        if p: a, b = p.split(':'); r[a] = tuple(map(float, b.split(',')))
    return r
if __name__ == '__main__':
    A = sys.argv[1:]; ek = []; en = 800; dos = []; i = 0
    while i < len(A):
        if A[i] == '--aci': ek.append(A[i + 1]); i += 2
        elif A[i] == '--en': en = int(A[i + 1]); i += 2
        else: dos.append(A[i]); i += 1
    rot = oku(dos[2]); L = []
    for a in (dos[3:] or ['govde.npz', 'parca.npz']): d = dict(np.load(a)); q = dict(v=deri(d, rot), f=d['f']); q['renk'] = d['renk'] if 'renk' in d else np.repeat([[.40, .355, .32] if 'parca' not in a else [.27, .235, .20]], len(d['v']), 0); L.append(q)
    hizli.ciz(dos[0], dos[1], L, en, .6, 2, '--renk' in sys.argv, ek)
