"""dusuk.npz -> veri/kanatli.kkv. poz i2x4 (kutuya göre, w: malzeme) · nor i1x4 (w: teğet işareti) · teg i1x4 · uv u2x2 · kb u1x4 · ka u1x4 · ek u1x4 (kabarma, titreme, yan 0/1 sağ/2 sol, -) · ind u2; bilgi.lod [[ilk, adet] x3]
Malzeme: 0 deri, 1 boynuz ve diş, 2 göz, 3 zar, 4 ince kumaş, 5 demir, 6 kürk tutamı, 7 süvari ve eyer. $PY paket.py"""
import sys, os, numpy as np
K = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [K, K + '/..']; import kkv, iskelet; IS = '/tmp/claude-0/s/783266936784/scratchpad/ej/karli/kanatli/is/'
z = np.load(IS + 'dusuk.npz'); d = {k: z[k] for k in z.files}; v = d['v']; lo, hi = v.min(0) - .01, v.max(0) + .01; n = len(v); F = [d['f'], d['f1'], d['f2']]
# köşe sırası: uzak düzeylerin köşeleri başa (önbellek), sonra yakınınkiler
yeni = np.full(n, -1); o = 0
for f in F[::-1]:
    u = f.ravel()[np.sort(np.unique(f.ravel(), return_index=True)[1])]; u = u[yeni[u] < 0]; yeni[u] = np.arange(o, o + len(u)); o += len(u)
s = np.argsort(np.where(yeni < 0, n, yeni), kind='stable')[:o]; q = lambda a: a[s]; F = [yeni[f] for f in F]; ind = np.concatenate(F).astype('u2'); L = np.r_[0, np.cumsum([f.size for f in F])]; b8 = lambda a: np.clip(np.round(a * 127), -127, 127).astype('i1'); ka = np.round(q(d['ka']) * 255).astype(int); ka[:, 0] += 255 - ka.sum(1); assert o < 65536 and ka.min() >= 0
poz = np.zeros((o, 4), 'i2'); poz[:, :3] = np.round((q(v) - lo) / (hi - lo) * 65534 - 32767); poz[:, 3] = q(d['mat']); nor = np.c_[b8(q(d['n'])), np.where(q(d['isr']) < 0, -127, 127).astype('i1')]; teg = np.c_[b8(q(d['t'])), np.zeros(o, 'i1')]; ek = np.c_[np.round(np.clip(q(d['ser']), 0, 1) * 255), np.round(np.clip(q(d['tit']), 0, 1) * 255), q(d['yan']), np.zeros(o)].astype('u1')
kkv.yaz(K + '/../../veri/kanatli.kkv', dict(lod=[[int(L[i]), int(F[i].size)] for i in range(3)], kutu=[*map(float, lo), *map(float, hi)], ucgen=[len(f) for f in F], kemik=[dict(ad=a, ana=[b[0] for b in iskelet.B].index(p) if p else -1, p=[round(x, 4) for x in c]) for a, p, c in iskelet.B], uc=iskelet.UC), fark=('poz', 'nor', 'teg', 'uv', 'ind'), poz=poz, nor=nor, teg=teg, uv=np.round(np.clip(q(d['uv']), 0, 1) * 65535).astype('u2'), kb=q(d['kb']).astype('u1'), ka=ka.astype('u1'), ek=ek, ind=ind.reshape(-1, 3))
print('köşe', o, 'üçgen', [len(f) for f in F], os.path.getsize(K + '/../../veri/kanatli.kkv') // 1024, 'KB')
