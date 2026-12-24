"""moloz rampasında yüzey ile şekil farkı, rampanın kendi ekseninde (u: yana, t: boyuna)"""
import sys; kod = open('ym_carp.py').read().split('ims = []')[0]; exec(kod)
j, T = yukle('kervansaray'); x0, z0, st = 16, 6, .12; nx = nz = int(34 / st); A = yuzey(T, x0, z0, st, nx, nz); B = sekil(j, x0, z0, st, nx, nz); X, Z = np.meshgrid(x0 + (np.arange(nx) + .5) * st, z0 + (np.arange(nz) + .5) * st)
r = [o for o in j['carp'] if o['t'] == 'r' and abs(o['hx'] - 3.7) < .02]; print([{k: round(float(v), 2) if isinstance(v, (int, float)) else v for k, v in o.items()} for o in r])
c = .7071; ox = np.mean([o['x'] for o in r]); oz = np.mean([o['z'] for o in r]); t = (X - ox) * c + (Z - oz) * c; u = -(X - ox) * c + (Z - oz) * c; D = B - A; ok = (B > -50) & (A > -50) & (abs(t) < 13)
for a, b in ((0, 1.2), (1.2, 2.4), (2.4, 3.6), (3.6, 5), (5, 7)):
    q = ok & (abs(u) >= a) & (abs(u) < b); d = D[q]; print(f'|u| {a}-{b}: {q.sum()} hücre, ort fark {d.mean():+.2f}, batma >.2 m %{100 * (d < -.2).mean():.0f}, >.35 m %{100 * (d < -.35).mean():.0f}, >.6 m %{100 * (d < -.6).mean():.0f}; havada >.2 m %{100 * (d > .2).mean():.0f}, en çok batma {d.min():.2f}')
