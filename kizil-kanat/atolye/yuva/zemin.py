"""Yuvanın oturduğu çıkıntının kayası: arazinin gerçek çizim ağından (en ince düzey) yuvanın çevresini keser, yuva eksenine çevirir.
PY zemin.py -> CALISMA/zemin.npz (V, F: yerel; yer: x, y, z, yon). Arazi yeniden pişerse yeniden çalıştır."""
import json, math, os, sys, numpy as np
OYUN = '/home/user/Denizproje/kizil-kanat/'; CALISMA = os.environ.get('YUVA_CALISMA', '/tmp/claude-0/s/783266936784/scratchpad/ej/yuva') + '/'; os.makedirs(CALISMA, exist_ok=True); sys.path.insert(0, OYUN + 'atolye')
import kkv
# yuvanın yeri, ejderhanın durduğu noktaya (harita_gol.json 'yuva') göre: s sağ, g geri (m). js/24-yuva.js aynı sayıları yuva.kkv'den okur
YER = dict(s=-9.0, g=-1.0, don=0.0)
def yer():
    h = json.load(open(OYUN + 'veri/harita_gol.json'))['yer']['yuva']; c, n = math.cos(h['yon']), math.sin(h['yon']); return dict(x=h['x'] + YER['s'] * c - YER['g'] * n, y=float(h['y']), z=h['z'] + YER['s'] * n + YER['g'] * c, yon=h['yon'] + YER['don'])
def ag(kutu, lod=0):
    """dünya kutusuna (x0, z0, x1, z1) giren üçgenler"""
    k = kkv.oku(OYUN + 'veri/arazi_gol_ag.kkv'); B = k['bilgi']; PN = 16; pr = k['parca'].reshape(-1, 2); ks = k['ks']; p = k['p'].reshape(-1, 3); e = k['k0'].astype(int) | k['k1'].astype(int) << 8; sira = sorted((sum((i >> c & 1) << 2 * c + 1 | (j >> c & 1) << 2 * c for c in range(5)), i * PN + j) for i in range(PN) for j in range(PN)); y = tv = 0; VV, FF, n = [], [], 0
    for l in range(3):
        for _, t in sira:
            s, c = pr[l * 256 + t]
            if not c: continue
            m = int(ks[y]); y += 1; q = p[tv:tv + m]; tv += m
            if l != lod: continue
            x0, z0 = t % PN * 256 - 2048, t // PN * 256 - 2048
            if x0 > kutu[2] or x0 + 256 < kutu[0] or z0 > kutu[3] or z0 + 256 < kutu[1]: continue
            d = e[s:s + c]; h = np.concatenate([[0], np.cumsum(d == 0)[:-1]]); ix = np.where(d == 0, h, h - d); f = ix.reshape(-1, 3); v = np.stack([q[:, 0] / B['ox'] - 2048, q[:, 1] / B['oy'] + B.get('y0', 0), q[:, 2] / B['ox'] - 2048], 1); o = v[f].mean(1); i = (o[:, 0] > kutu[0]) & (o[:, 0] < kutu[2]) & (o[:, 2] > kutu[1]) & (o[:, 2] < kutu[3]); VV.append(v); FF.append(f[i] + n); n += len(v)
    V, F = np.concatenate(VV), np.concatenate(FF); u, i = np.unique(F.ravel(), return_inverse=True); return V[u], i.reshape(F.shape)
if __name__ == '__main__':
    B = kkv.oku(OYUN + 'veri/arazi_gol_ag.kkv')['bilgi']; print(B if len(str(B)) < 900 else list(B)); Y = yer(); V, F = ag((Y['x'] - 26, Y['z'] - 26, Y['x'] + 26, Y['z'] + 26)); c, n = math.cos(Y['yon']), math.sin(Y['yon']); d = V - [Y['x'], Y['y'], Y['z']]; L = np.stack([d[:, 0] * c + d[:, 2] * n, d[:, 1], -d[:, 0] * n + d[:, 2] * c], 1); print('üçgen', len(F), 'köşe', len(V), Y); np.savez(CALISMA + 'zemin.npz', V=L, F=F, yer=np.array([Y['x'], Y['y'], Y['z'], Y['yon']]))
    m = (np.hypot(L[:, 0], L[:, 2]) < 8); print('yakın köşe', m.sum(), 'yükseklik', (L[m, 1].min(), L[m, 1].max(), L[m, 1].mean()) if m.any() else 'düz levha')
