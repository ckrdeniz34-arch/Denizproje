"""Uçuş denemelerinin (node, çizim yok) kaba ejderhası: oyun ağlarının üçüncü düzeyinden vekil.json. python vekil.py   (veri/ejder_*.kkv değişince)"""
import sys, os, json, numpy as np; B = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(B, '..', '..', '..'); sys.path.insert(0, os.path.join(K, 'atolye')); import kkv
P, KB, KA, RT, F = [], [], [], [], []; o = 0
for ad, l, yan in (('govde', 2, 1), ('kanat', 2, 1), ('kanat', 2, -1)):
    d = kkv.oku(f'{K}/veri/ejder_{ad}.kkv'); k = np.array(d['bilgi']['kutu']); s, m = d['bilgi']['lod'][l]; f = d['ind'][s:s + m].astype(int); u, t = np.unique(f, return_inverse=True); p = k[:3] + (k[3:] - k[:3]) * (d['poz'][u, :3] / 32767 * .5 + .5); b = d['kb'][u].astype(int); r = d['poz'][u, 3]
    if yan < 0: p[:, 0] *= -1; b = b + 32 * (b > 23)
    P.append(p); KB.append(b); KA.append(d['ka'][u]); RT.append(np.stack([(r == 1) * 1 if ad == 'kanat' else ((r > 1) & (r < 6)) * 2, d['nor'][u, 1] / 127, np.full(len(u), .5)], 1)); F.append(t.reshape(-1) + o); o += len(u)
json.dump(dict(position=np.round(np.concatenate(P), 3).ravel().tolist(), kb=np.concatenate(KB).ravel().tolist(), ka=np.concatenate(KA).astype(int).ravel().tolist(), rt=np.round(np.concatenate(RT), 2).ravel().tolist(), index=np.concatenate(F).tolist()), open(B + '/vekil.json', 'w'), separators=(',', ':')); print('köşe', o, 'üçgen', sum(map(len, F)) // 3)
