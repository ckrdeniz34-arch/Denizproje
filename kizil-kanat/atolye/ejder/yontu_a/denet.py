"""Ağ denetimi: parça sayısı, açık/çoklu kenar, üçgen kalitesi, hacim, öznitelik sınırları."""
import sys, numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
d = np.load(sys.argv[1], allow_pickle=True); v, f = d['v'].astype(float), d['f'].astype(np.int64); n = len(v)
E = np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1); u, c = np.unique(E[:, 0] * n + E[:, 1], return_counts=True); print(sys.argv[1], 'köşe', n, 'üçgen', len(f), 'açık', (c == 1).sum(), 'çoklu', (c > 2).sum())
k, l = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)), directed=False); s = np.bincount(l); o = np.argsort(-s)[:12]; print('bileşen', k, [(int(s[i]), v[l == i].mean(0).round(2).tolist()) for i in o])
a, b, e = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; ar = np.linalg.norm(np.cross(b - a, e - a), axis=1) / 2; L = np.stack([np.linalg.norm(b - a, axis=1), np.linalg.norm(e - b, axis=1), np.linalg.norm(a - e, axis=1)], 1); q = 4 * np.sqrt(3) * ar / (L ** 2).sum(1); print('alan %.1f m2, hacim %.2f m3, sıfır alan %d, kalite ort %.2f, <0.1: %d, kenar ort %.1f mm en uzun %.1f mm' % (ar.sum(), np.einsum('ij,ij->i', a, np.cross(b, e)).sum() / 6, (ar < 1e-10).sum(), q.mean(), (q < .1).sum(), L.mean() * 1000, L.max() * 1000)); print('kutu', v.min(0).round(2), v.max(0).round(2))
if 'ka' in d: print('ağırlık', d['ka'].sum(1).min(), d['ka'].min(), 'kemik sayısı', len(np.unique(d['kb'][d['ka'] > 0])))
if 'akis' in d: print('akış boy', np.linalg.norm(d['akis'], axis=1).min(), np.isnan(d['akis']).sum(), 'pul boyu', d['boyut'].min(), d['boyut'].max(), 'tip', np.bincount(d['tip']))
elif 'tip' in d: print('tip', np.unique(d['tip'], return_counts=True))
