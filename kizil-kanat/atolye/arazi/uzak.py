"""Haritanın dışındaki dağlar: 2 km'den 14 km'ye uzanan ucuz halka. Gerçek arazi (kaynak.py uzak), harita kenarına tam oturur, güneşin yolu açık tutulur.
Kullanım: python uzak.py gol   Girdi: CALISMA/ham/<ad>_uzakham.npz, <ad>_h.npy   Çıktı: veri/arazi_<ad>_uzak.kkv ve CALISMA/<ad>_uzak.npz (paket.py'nin ışın sahnesi için)"""
import sys, time
from yukseklik import *
from sadelestir import sadelestir, kose_alan
def yap(ad, hedef=26000, M=1024, K=52):
    from bak3b import Isin
    from paket import sekiz, _sirala, _filigran
    a = Alan.__new__(Alan); a.m = m = harita(ad); a.ad = ad; a.W = {}; a.d = 20.; H = np.load(f'{CALISMA}/{ad}_h.npy'); q = np.load(f'{CALISMA}/ham/{ad}_uzakham.npz'); U, R = q['H'], float(q['R']); nu = len(U)
    # kare halkalar: çevre M nokta, dışa doğru büyüyen aralık
    r = [YARI - 26, YARI]; d = 15.
    while r[-1] < 13900: r.append(r[-1] + d); d *= 1.105
    r = np.array(r); t = (np.arange(M) + .5) / M * 4; s = np.floor(t); f = (t - s) * 2 - 1; bx = np.select([s == 0, s == 1, s == 2, s == 3], [f, 1 + 0 * f, -f, -1 + 0 * f]); bz = np.select([s == 0, s == 1, s == 2, s == 3], [-1 + 0 * f, f, 1 + 0 * f, -f]); X = (r[:, None] * bx).astype('f4'); Z = (r[:, None] * bz).astype('f4')
    far = map_coordinates(gaussian_filter(U, .7), [(Z + R) / 20 - .5, (X + R) / 20 - .5], order=1, mode='nearest'); a.X, a.Z = X, Z; yak = a.oku(X, Z); u = np.maximum(np.abs(X), np.abs(Z)); w = 1 - smooth(3000, 3900, u); h = yak * w + far * (1 - w); kx = np.clip(X, -YARI + 1, YARI - 1); kz = np.clip(Z, -YARI + 1, YARI - 1); hk = ornek(H, kx, kz); hy = a.oku(kx, kz); h = h + (hk - hy) * np.exp(-np.maximum(u - YARI, 0) / 420)
    for o in m['isler']:  # güneş yolu: harita içindeki işin aynısı, dışarıda
        if o['tur'] != 'gunesli': continue
        g = kkv.oku(f"{VERI}/{m['gok']}.kkv")['bilgi']['gunYon']; L = math.hypot(g[0], g[2]); ux, uz = g[0] / L, g[2] / L; tg = math.tan(math.asin(g[1]) - math.radians(o.get('pay', 1.6) + .7)); A = np.full(h.shape, 1e4, 'f4')
        for x, z, y, rr in o['hedef']: dx, dz = X - x, Z - z; t1 = dx * ux + dz * uz; ac = np.maximum(np.abs(dx * uz - dz * ux) - rr * 1.6, 0); A = np.minimum(A, np.where(t1 > 0, y + t1 * tg + ac * .9, 1e4))
        k = np.clip(A / np.maximum(h * 1.05, 1), .15, 1); k = gaussian_filter(k, [1.5, 12], mode=['nearest', 'wrap']); h = np.where((h > 0) & (u > YARI + 40), h * k, h)
    h[0] -= 14.; su = h < .6; h = np.where(su & (u > YARI + 30), -3., h); P = np.stack([X, h, Z], -1).reshape(-1, 3).astype('f8'); n = len(r); i, j = np.meshgrid(np.arange(n - 1), np.arange(M), indexing='ij'); v0, v1, v2, v3 = i * M + j, i * M + (j + 1) % M, (i + 1) * M + (j + 1) % M, (i + 1) * M + j; F = np.concatenate([np.stack([v0, v1, v2], -1).reshape(-1, 3), np.stack([v0, v2, v3], -1).reshape(-1, 3)]); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); F = F if np.median(fn[:, 1]) > 0 else F[:, ::-1].copy()
    W = 1 / (1 + np.maximum(u.reshape(-1) - 1500, 0) / 700) ; kil = np.zeros(len(P), bool); kil[M:2 * M] = True; P, F, A, _, _, b = sadelestir(P, F, hedef, 1e30, W, kil, kose_alan(P, F, len(P)), 1400., 1e-7); N = A[:, :3] / np.linalg.norm(A[:, :3], axis=1)[:, None]; np.savez(f'{CALISMA}/{ad}_uzak.npz', P=P, F=F)
    I = Isin(P, F); g = np.array(kkv.oku(f"{VERI}/{m['gok']}.kkv")['bilgi']['gunYon']); rg = np.random.default_rng(1); o = P + N * 4; ao = np.zeros(len(P)); gu = np.zeros(len(P))
    for i in range(32): dd = rg.normal(size=(len(P), 3)); dd /= np.linalg.norm(dd, axis=1)[:, None]; dd += N; ao += (I.ilk(o, dd) < 0) & (dd[:, 1] > 0)
    for i in range(8): gu += I.ilk(o, g + rg.normal(size=(len(P), 3)) * .006) < 0
    ny = N[:, 1]; e = np.degrees(np.arccos(np.clip(ny, 0, 1))); x, z = P[:, 0].astype('f4')[None], P[:, 2].astype('f4')[None]; o2 = m.get('uzak', {}); us = o2.get('agac_kot', 900); orm = (1 - smooth(25, 40, e)) * (1 - smooth(us * .6, us, P[:, 1])) * smooth(-.35, .3, fbm(x, z, 900, 4, 5)[0] + .25); ton = np.clip(.5 + .5 * fbm(x, z, 1500, 4, 9)[0], 0, 1)
    mer = P[F].mean(1); di = ((np.arctan2(mer[:, 0], -mer[:, 2]) / (2 * np.pi) + 1) % 1 * 16).astype(int) % 16; F = np.concatenate([F[di == q][_sirala(F[di == q].astype('i8'), len(P))] for q in range(16)]); dil = np.cumsum([0] + [int((di == q).sum()) * 3 for q in range(16)]).tolist(); yeni, kd, s = _filigran(F.astype('i8'), len(P)); sr = np.argsort(np.where(yeni < 0, 1 << 40, yeni))[:s]; q = np.round(P[sr] * 2).astype('i2')
    kkv.yaz(f'{VERI}/arazi_{ad}_uzak.kkv', dict(olcek=.5, kose=int(s), ucgen=len(F), dilim=dil), fark=('p', 'n', 'b'), p=q, n=sekiz(N[sr]), b=np.round(np.stack([ao / 32, gu / 8, orm, ton], 1)[sr].clip(0, 1) * 255).astype('u1'), k=kd.astype('u2')); import gzip; print('halka', len(P), len(F), 'bedel', b, 'KB', len(gzip.compress(open(f'{VERI}/arazi_{ad}_uzak.kkv', 'rb').read(), 9)) // 1024, 'en yüksek', P[:, 1].max())
if __name__ == '__main__': nb.set_num_threads(2); yap(sys.argv[1])
