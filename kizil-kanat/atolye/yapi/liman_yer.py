"""Sisli Liman'ın arazisi ve yerleri (yapı atölyesi için). Oyunun gördüğü zemin: veri/arazi_liman.kkv (4 m ızgara, KK.Arazi.yuk ile aynı okuma); o yoksa arazi atölyesinin taslağı.
Yer(): .yuk(x, z)  .yer[ad]  .dunya(ad, sag, ileri) -> x, z  .yerel(X, Z, yon) -> yerel (sağ, arka) işlevi"""
import os, sys, json, math, numpy as np
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, KOK + '/atolye'); TASLAK = '/tmp/claude-0/s/783266936784/scratchpad/ej/liman/arazi/is/liman_h.npy'
# deniz feneri yerin (harita 'fener') önünde, yarın kenarında durur (devrilen yarısı denize insin); burçlar ağza doğru kayar (zincir yardan açılsın). Kaydırma araziden bulunur: temelin (fener 13 m, burç 7 m) örtebildiği en ileri yer
ZC = (14.6, 3.05); ZDIP = 5.2; ZADIM = 1.92  # zincir ağzının burç ortasından uzaklığı ve tabandan yüksekliği (yapi_burc ile aynı); zincirin en alçak yeri (deniz üstü), bakla adımı
class Yer:
    def __init__(s, taslak=None):
        s.h = json.load(open(KOK + '/veri/harita_liman.json')); s.yer = s.h['yer']; f = KOK + '/veri/arazi_liman.kkv'
        if os.path.exists(f) and not taslak:
            import kkv; d = kkv.oku(f); s.H = d['yer'].astype(np.float32) * d['bilgi']['olcek']; s.kaynak = 'arazi_liman.kkv'
        else: H = np.load(TASLAK).astype(np.float32); s.H = (H[::2, ::2] + H[1::2, ::2] + H[::2, 1::2] + H[1::2, 1::2]) / 4; s.kaynak = 'taslak'
    def yuk(s, x, z): n = 1024; i = np.clip((np.asarray(x, float) + 2048) / 4 - .5, 0, n - 1.001); j = np.clip((np.asarray(z, float) + 2048) / 4 - .5, 0, n - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; H = s.H; return (H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v
    def dunya(s, ad, sag, ileri): p = s.yer[ad]; c, q = math.cos(p['yon']), math.sin(p['yon']); return p['x'] + sag * c + ileri * q, p['z'] + sag * q - ileri * c
    def yerel(s, X, Z, yon, y=0.): c, q = math.cos(yon), math.sin(yon); return lambda x, z: s.yuk(X + np.asarray(x) * c - np.asarray(z) * q, Z + np.asarray(x) * q + np.asarray(z) * c) - y
    def cevre(s, X, Z, r, n=24): q = np.arange(n) * 2 * math.pi / n; return s.yuk(X + np.sin(q) * r, Z - np.cos(q) * r)
    def fener(s):
        if not hasattr(s, '_f'):
            yo = s.yer['fener']['yon']; y0 = s.yer['fener']['y']; en = None
            for il in np.arange(0, 44, 1.):
                X, Z = s.dunya('fener', 0., il); y = float(np.median(np.concatenate([s.cevre(X, Z, r) for r in (2., 4.5)]))); h = s.cevre(X, Z, 7.8) - y
                if h.min() > -9. and h.max() < 2.2 and np.median(h) > -3.2 and y > y0 - 3.: en = (X, round(y + .05, 2), Z, yo, il)
            s._f = en or (*[float(q) for q in (s.yer['fener']['x'], y0, s.yer['fener']['z'])], yo, 0.)
        return s._f[:4]
    def rihtim_z(s):  # rıhtım yüzünün çizgisi: önünde en az bir metre su olan ilk yer
        z0 = s.yer['iskele1']['z']; x = np.arange(s.yer['iskele1']['x'] - 100, s.yer['iskele1']['x'] + 101, 4.); return next((float(z) for z in np.arange(z0 + 1, z0 + 9.6, .5) if s.yuk(x, np.full_like(x, z)).max() < -.85), z0 + 8.)
    def burc(s, ad):
        if not hasattr(s, '_b'): s._b = {}
        if ad not in s._b:
            p = s.yer[ad]; u = 1 if ad == 'burc1' else -1; en = None; L = abs(s.yer['burc2']['x'] - s.yer['burc1']['x']) / 2 - ZC[0]; d = np.arange(1.5, L, 1.5)  # burc1 doğuya, burc2 batıya (ağza)
            for k in np.arange(-6, 26, 1.):  # taban örtülebilsin; zincir ağızdan çıkınca yere en az 1,8 m yukarıdan geçsin (sarkan zincir ~ parabol)
                X, Z = p['x'] + u * k, p['z']; y = float(np.median(np.concatenate([s.cevre(X, Z, r) for r in (3., 7., 11.)]))); h = s.cevre(X, Z, 13.) - y
                if h.min() < -6.2 or h.max() > 1.6 or y < p['y'] - 2.5: continue
                ac = float((ZDIP + (y + ZC[1] - ZDIP) * (1 - d / L) ** 2 - s.yuk(X + u * (ZC[0] + d), np.full_like(d, Z - 2.5))).min()); puan = min(ac, 1.8) - abs(k) * .004
                if en is None or puan > en[5] + 1e-6: en = (X, round(y, 2), Z, p['yon'], k, puan)
            s._b[ad] = en or (float(p['x']), float(p['y']), float(p['z']), p['yon'], 0.)
        return s._b[ad][:4]
    def zincir(s):
        """iki burç arasındaki zincirin asılı eğrisi: eşit aralı düğümler (dünya) ve ikiye bölündüğü yer. -> P (N,3), en alçak düğüm"""
        U = []
        for ad in ('burc1', 'burc2'): X, Y, Z, yo = s.burc(ad); e = min((-1, 1), key=lambda q: math.hypot(X + q * ZC[0] * math.cos(yo) - 350, Z + q * ZC[0] * math.sin(yo) - 230)); U.append((X + e * ZC[0] * math.cos(yo), Y + ZC[1], Z + e * ZC[0] * math.sin(yo)))
        A, B = np.array(U[0]), np.array(U[1]); D = math.hypot(B[0] - A[0], B[2] - A[2]); r = math.sqrt((B[1] - ZDIP) / (A[1] - ZDIP)); a1 = D / (1 + r); k = (A[1] - ZDIP) / a1 ** 2; t = np.linspace(0, D, 20001); y = ZDIP + k * (t - a1) ** 2; u = np.concatenate([[0], np.cumsum(np.hypot(np.diff(t), np.diff(y)))]); n = int(round(u[-1] / ZADIM / 2)) * 2; q = np.interp(np.linspace(0, u[-1], n + 1), u, t); P = np.stack([A[0] + (B[0] - A[0]) * q / D, ZDIP + k * (q - a1) ** 2, A[2] + (B[2] - A[2]) * q / D], 1); return P, int(np.argmin(P[:, 1]))
if __name__ == '__main__':
    y = Yer(); print(y.kaynak, {a: round(float(y.yuk(p['x'], p['z'])), 2) for a, p in y.yer.items()}); [print(a, [round(q, 2) for q in y.burc(a)], 'kayma', y._b[a][4], 'çevre', [round(float(q)) for q in y.cevre(*[y.burc(a)[i] for i in (0, 2)], 13., 12) - y.burc(a)[1]]) for a in ('burc1', 'burc2')]; P, m = y.zincir(); print('zincir', len(P), m, P[0].round(1), P[m].round(1), P[-1].round(1), 'yerden en az', round(float((P[:, 1] - y.yuk(P[:, 0], P[:, 2])).min()), 1), 'nerede', P[int((P[:, 1] - y.yuk(P[:, 0], P[:, 2])).argmin())].round(1)); X, Y, Z, yon = y.fener(); print('fener', round(X, 1), Y, round(Z, 1), round(math.degrees(yon)), 'ileri', y._f[4], 'çevre', [round(float(q)) for q in y.cevre(X, Z, 7.8, 12) - Y]); f = y.yerel(X, Z, yon, Y)
    for b in range(-130, 131, 10): a = math.radians(b); print(b, [round(float(f(math.sin(a) * r, -math.cos(a) * r))) for r in range(0, 101, 8)])
