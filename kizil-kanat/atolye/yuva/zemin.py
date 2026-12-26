"""Yuvanın oturduğu çıkıntının kayası: arazinin gerçek çizim ağından (en ince düzey) yuvanın çevresini keser, yuva eksenine çevirir.
PY zemin.py -> CALISMA/zemin.npz (V, F: yerel; yer: x, y, z, yon). Arazi yeniden pişerse yeniden çalıştır."""
import json, math, os, sys, numpy as np
OYUN = '/home/user/Denizproje/kizil-kanat/'; CALISMA = os.environ.get('YUVA_CALISMA', '/tmp/claude-0/s/783266936784/scratchpad/ej/yuva') + '/'; os.makedirs(CALISMA, exist_ok=True); sys.path.insert(0, OYUN + 'atolye')
import kkv
# yuvanın yeri, ejderhanın durduğu noktaya (harita_gol.json 'yuva') göre: s sağ, g geri (m). js/24-yuva.js aynı sayıları yuva.kkv'den okur
YER = dict(s=-9.0, g=-1.0, don=0.0)
def yer():
    h = json.load(open(OYUN + 'veri/harita_gol.json'))['yer']['yuva']; c, n = math.cos(h['yon']), math.sin(h['yon']); return dict(x=h['x'] + YER['s'] * c - YER['g'] * n, y=float(h['y']), z=h['z'] + YER['s'] * n + YER['g'] * c, yon=h['yon'] + YER['don'])
SIRA = sorted((sum((i >> c & 1) << 2 * c + 1 | (j >> c & 1) << 2 * c for c in range(5)), i * 16 + j) for i in range(16) for j in range(16))
def parcalar(k, lod):
    """sürüm 1: dizinler yüksek su işaretiyle; her parça için (no, köşe yerleri, üçgenler)"""
    pr = k['parca'].reshape(-1, 2); ks = k['ks']; p = k['p'].reshape(-1, 3); e = k['k0'].astype(int) | k['k1'].astype(int) << 8; y = tv = 0
    for l in range(3):
        for _, t in SIRA:
            s, c = pr[l * 256 + t]
            if not c: continue
            m = int(ks[y]); y += 1; q = p[tv:tv + m]; tv += m
            if l == lod: d = e[s:s + c]; h = np.concatenate([[0], np.cumsum(d == 0)[:-1]]); yield t, q, np.where(d == 0, h, h - d).reshape(-1, 3)
def parcalar2(k, lod):
    """sürüm 2 (atolye/arazi/kodla.py; açan js/13-arazi.js agAc): üçgenler ortak kenardan yürür, köşe komşu üçgenin yansımasından tahmin edilir"""
    B = k['bilgi']; nv = B['kose']; kod = k['kod'].tolist(); ne = len(k['ek']) // 2; ek = (k['ek'][:ne].astype(int) | k['ek'][ne:].astype(int) << 8).tolist(); kon = k['kon'].reshape(6, nv).astype(int); v = kon[:3] | kon[3:] << 8; D = ((v >> 1) ^ -(v & 1)).T.tolist(); say = k['say'].reshape(-1, 3).tolist(); kp = ep = vb = 0
    for l in range(3):
        if l > lod: return
        for _, t in SIRA:
            nt, c, _b = say[l * 256 + t]
            if not nt: continue
            P, F, KA, KO, ka, ko = [], [], [(0, 0, 0)] * 16, [0] * 16, 0, 0
            for _i in range(nt):
                q = kod[kp]; kp += 1; T = []; dizi = [(q & 15, None)] if q < 240 else [(q & 15, 0), (kod[kp], 1), (kod[kp + 1], 2)]; kp += 0 if q < 240 else 2
                if q < 240: a, d, e = KA[(ka - 1 - (q >> 4)) & 15]
                for al, z in dizi:
                    if al == 0:
                        g = D[vb + len(P)]
                        if z is None: x, y, w = P[a], P[d], P[e]; P.append([(x[i] + y[i] - w[i] + g[i]) & 65535 for i in range(3)])
                        else: r = T[z - 1] if z else len(P) - 1; x = P[r] if r >= 0 else (0, 0, 0); P.append([(x[i] + g[i]) & 65535 for i in range(3)])
                        u = len(P) - 1; KO[ko & 15] = u; ko += 1
                    elif al < 15: u = KO[(ko - al) & 15]
                    else: u = len(P) - ek[ep]; ep += 1; KO[ko & 15] = u; ko += 1
                    T.append(u)
                if q < 240: u = T[0]; F.append((a, d, u)); KA[ka & 15] = (u, d, a); KA[(ka + 1) & 15] = (a, u, d); ka += 2
                else:
                    F.append(tuple(T))
                    for z in range(3): KA[ka & 15] = (T[(z + 1) % 3], T[z], T[(z + 2) % 3]); ka += 1
            assert len(P) == c; vb += c
            if l == lod: yield t, np.minimum(np.array(P) << np.array(B['kay'][l]), 65535), np.array(F)
def ag(kutu, lod=0):
    """dünya kutusuna (x0, z0, x1, z1) giren üçgenler"""
    k = kkv.oku(OYUN + 'veri/arazi_gol_ag.kkv'); B = k['bilgi']; VV, FF, n = [], [], 0
    for t, q, f in (parcalar2 if B.get('surum') == 2 else parcalar)(k, lod):
        x0, z0 = t % 16 * 256 - 2048, t // 16 * 256 - 2048
        if x0 > kutu[2] or x0 + 256 < kutu[0] or z0 > kutu[3] or z0 + 256 < kutu[1]: continue
        v = np.stack([q[:, 0] / B['ox'] - 2048, q[:, 1] / B['oy'] + B.get('y0', 0), q[:, 2] / B['ox'] - 2048], 1); o = v[f].mean(1); i = (o[:, 0] > kutu[0]) & (o[:, 0] < kutu[2]) & (o[:, 2] > kutu[1]) & (o[:, 2] < kutu[3]); VV.append(v); FF.append(f[i] + n); n += len(v)
    V, F = np.concatenate(VV), np.concatenate(FF); u, i = np.unique(F.ravel(), return_inverse=True); return V[u], i.reshape(F.shape)
if __name__ == '__main__':
    B = kkv.oku(OYUN + 'veri/arazi_gol_ag.kkv')['bilgi']; print(B if len(str(B)) < 900 else list(B)); Y = yer(); V, F = ag((Y['x'] - 26, Y['z'] - 26, Y['x'] + 26, Y['z'] + 26)); c, n = math.cos(Y['yon']), math.sin(Y['yon']); d = V - [Y['x'], Y['y'], Y['z']]; L = np.stack([d[:, 0] * c + d[:, 2] * n, d[:, 1], -d[:, 0] * n + d[:, 2] * c], 1); print('üçgen', len(F), 'köşe', len(V), Y); np.savez(CALISMA + 'zemin.npz', V=L, F=F, yer=np.array([Y['x'], Y['y'], Y['z'], Y['yon']]))
    m = (np.hypot(L[:, 0], L[:, 2]) < 8); print('yakın köşe', m.sum(), 'yükseklik', (L[m, 1].min(), L[m, 1].max(), L[m, 1].mean()) if m.any() else 'düz levha')
