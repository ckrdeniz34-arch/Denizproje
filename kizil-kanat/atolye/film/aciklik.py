"""Yuvanın yakınında geçen planlarda kameranın önü açık mı: yolun her yerinde, görüş konisinin içindeki en yakın dala uzaklık (m). Yuva yeniden kurulunca çalıştır:  PY atolye/film/aciklik.py
Sayılar js/52-film.js'teki planlardan elle alınır; 0,35 metreden yakın dal objektifin önünde koca levha gibi görünür"""
import math, os, sys, numpy as np
KOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); sys.path.insert(0, os.path.join(KOK, 'atolye')); import kkv
k = kkv.oku(os.path.join(KOK, 'veri/yuva.kkv')); B = k['bilgi']; P = k['p'].reshape(-1, 4).astype(float)[:, :3] / 32767 * B['kutu']; I = k['i'].astype(int)
def ornek(*gr):
    F = np.concatenate([I[B['grup'][g][0]:B['grup'][g][0] + B['grup'][g][1]] for g in gr]).reshape(-1, 3); a, b, c = P[F[:, 0]], P[F[:, 1]], P[F[:, 2]]; return np.concatenate([a * (i / 4) + b * (j / 4) + c * (1 - (i + j) / 4) for i in range(5) for j in range(5 - i)])
AC, SO = ornek('hikaye', 'ana'), ornek('ana', 'y0')
def pay(S, c, b, fov): c, b = np.array(c, float), np.array(b, float); f = (b - c) / np.linalg.norm(b - c); d = S - c; r = np.linalg.norm(d, axis=1); m = (d @ f) / r > math.cos(math.atan(math.tan(math.radians(fov / 2)) * 2.17 * 1.05)); i = np.argmin(np.where(m, r, 9)); return (r[i] if m.any() else 9.), S[i]
PLAN = [ # ad, örnek, p0, p1, b0, b1, açı
    ('açılış 1 yuvanın üstünden', AC, (2.05, .95, 6.9), (.75, 1.92, 3.25), (-.75, .95, -4), (-.02, .10, .42), 47), ('açılış 2 içeriden', AC, (-1.20, .76, 1.35), (-1.40, .75, 1.55), (4.6, 6.5, -9), (4.5, 2.9, -2.4), 63), ('açılış 3 portre', AC, (-2.55, 1.50, -3.2), (-1.95, 1.22, -2.75), (1.15, 2.1, -1.0), (1.15, 1.35, -.95), 37),
    ('son 2 yumurta', SO, (-1.95, 1.18, -2.55), (-1.35, 1.10, -2.25), (1.00, 1.50, -.90), (.94, 1.22, -.88), 40), ('son 3 kabuk', SO, (-1.42, .92, -.02), (-1.12, .86, -.14), (.85, .92, -.84), (.85, .82, -.84), 48), ('son 4 yüz', SO, (-.72, .92, -.10), (-.52, .98, -.22), (.6, .8, -.9), (.5, .9, -.9), 32), ('son 5 yuvarlanır', SO, (-2.05, .74, .55), (-1.95, .42, .35), (-.2, .5, -.9), (.3, 2.6, -1.4), 46),
    ('son 6 iki baş', SO, (1.18, 1.18, 2.62), (.92, 1.07, 2.40), (.10, 1.60, -1.6), (-.08, 1.50, -1.6), 48), ('son 7 karşıdan', SO, (-4.50, 1.74, -.02), (-4.30, 1.70, -.10), (.2, 1.34, -1.42), (.2, 1.36, -1.42), 48)]
if __name__ == '__main__':
    for ad, S, p0, p1, b0, b1, f in PLAN:
        L = [pay(S, np.array(p0) + (np.array(p1) - p0) * u, np.array(b0) + (np.array(b1) - b0) * u, f) for u in np.linspace(0, 1, 9)]; i = int(np.argmin([q[0] for q in L])); print('%-28s en yakın %.2f m (yolun %d/8 yerinde, dal %s)%s' % (ad, L[i][0], i, L[i][1].round(2).tolist(), '   YAKIN' if L[i][0] < .35 else ''))
