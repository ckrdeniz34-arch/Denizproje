"""Ağırlık sınaması: kemikleri döndür, ağı ve parçaları derisiyle taşı. python poz.py cikti.png poz aci en [renkli]  (govde_k/parca_k varsa onları, yoksa tam olanı kullanır: --tam)"""
import sys, json, numpy as np, bakis
from kur import EK, KEM, ANA
from scipy.spatial.transform import Rotation as RR
R = lambda x=0, y=0, z=0: RR.from_euler('xyz', [x, y, z], degrees=True).as_matrix()  # x: yunus (+ burun yukarı), y: sapma, z: yatış
ik = lambda ad, **o: {ad + '_r': R(**o), ad + '_l': R(o.get('x', 0), -o.get('y', 0), -o.get('z', 0))}
POZ = dict(
 agiz={'cene': R(x=-34), 'dil1': R(x=10), 'dil2': R(x=12)}, dur={}, kapak={**ik('kapak', x=0), **{'kapak_r': R(x=-48), 'kapak_l': R(x=-48)}},
 boyun={f'boyun{i}': R(x=12, y=9) for i in range(1, 7)} | {'kafa': R(x=-20, y=14), 'cene': R(x=-25)},
 boyunalt={f'boyun{i}': R(x=-13) for i in range(1, 7)} | {'kafa': R(x=-18)},
 kuyruk={f'kuyruk{i}': R(x=-7 if i < 5 else 8, y=13) for i in range(1, 10)} | {'bel': R(y=8), 'gogus1': R(y=-6)},
 bacak={**ik('ar1', x=38), **ik('ar2', x=-55), **ik('ar3', x=40), **ik('on1', x=-40), **ik('on2', x=62), **ik('on3', x=-40)},
 bacak2={**ik('ar1', x=-42, z=10), **ik('ar2', x=30), **ik('ar3', x=-20), **ik('on1', x=45, z=14), **ik('on2', x=-10), **ik('on3', x=25), **{k: v for j in range(1, 4) for k, v in ik(f'onp{j}', x=-35).items()}, **{k: v for j in range(1, 4) for k, v in ik(f'arp{j}', x=35).items()}},
 kahraman={'boyun1': R(x=9, y=-6), 'boyun2': R(x=10, y=-9), 'boyun3': R(x=8, y=-10), 'boyun4': R(x=-2, y=-10), 'boyun5': R(x=-12, y=-8), 'boyun6': R(x=-16, y=-6), 'kafa': R(x=-14, y=-8, z=-6), 'cene': R(x=-27), 'dil1': R(x=9), 'dil2': R(x=12), 'gogus1': R(x=3), **{f'kuyruk{i}': R(x=-3 if i < 5 else 7, y=-(5 + i)) for i in range(1, 10)}, **ik('on1', x=26, z=4), **ik('on2', x=-14), **ik('on3', x=20), **ik('ar1', x=-16), **ik('ar2', x=26), **ik('ar3', x=-22), **{k: v for j in range(1, 4) for k, v in ik(f'onp{j}', x=-22).items()}},
 kanat={**ik('kol', z=38)}, kanat2={**ik('kol', z=-40, y=30)})
def pozla(v, kb, ka, poz):
    n = len(KEM); M = np.zeros((n, 3, 3)); T = np.zeros((n, 3))
    for i, a in enumerate(KEM):
        r = poz.get(a, np.eye(3)); p = EK[a]
        if ANA[i] < 0: M[i] = r; T[i] = p - r @ p
        else: q = ANA[i]; M[i] = M[q] @ r; T[i] = M[q] @ (p - r @ p) + T[q]
    o = np.zeros_like(v, dtype=float)
    for j in range(4): b = kb[:, j]; o += ka[:, j:j + 1] * (np.einsum('nij,nj->ni', M[b], v) + T[b])
    return o
if __name__ == '__main__':
    ek = '' if '--tam' in sys.argv else '_k'; L = []
    for d in (np.load(('t_govde' if '--t' in sys.argv else f'govde{ek}') + '.npz'), np.load(('t_parca' if '--t' in sys.argv else f'parca{ek}') + '.npz')): v = pozla(d['v'], d['kb'], d['ka'], POZ[sys.argv[2]]); L.append((v, d['f'], d['renk'] if 'renk' in d else np.full((len(v), 3), (.22, .028, .018)), None))
    if '--npz' in sys.argv: [np.savez(f'poz_{q}.npz', v=l[0].astype(np.float32), f=l[1], renk=(np.load('renkli.npz')['renk'] if q == 'g' else l[2]), tur=('govde' if q == 'g' else 'boynuz')) for q, l in zip('gp', L)]
    a = sys.argv[3]; ac = [tuple(tuple(map(float, q.split(','))) if ',' in q else float(q) for q in b.split(':')) if ':' in b else b for b in a.split('/')] if ('/' in a or ':' in a) else a.split(','); bakis.resim(L, ac, sys.argv[1], en=int(sys.argv[4]), kil='renkli' not in sys.argv)
