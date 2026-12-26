"""Ak Geçit'in arazisi ve yerleri (yapı atölyesi için). Oyunun sorduğu zemin: veri/arazi_karli.kkv (4 m ızgara, KK.Arazi.yuk ile aynı okuma); gözün gördüğü yüzey: veri/arazi_karli_ag.kkv'nin en ince ağı (yarlar 3 boyutlu).
Yer(): .yuk(x, z)  .yer[ad]  .dunya(ad, sag, ileri)  .yerel(X, Z, yon, y) -> yerel (sağ, arka) işlevi  .ag(x0, x1, z0, z1) -> P, F (o kutudaki üçgenler)  .ince(...) ince ızgara (tepeden ışınla)  .yuz(...) yar yüzü (güneyden ışınla)"""
import os, sys, json, math, numpy as np
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, KOK + '/atolye'); SK = '/tmp/claude-0/s/783266936784/scratchpad/ej/karli/yapi/'; os.makedirs(SK, exist_ok=True)
import kkv
class Yer:
    def __init__(s): s.h = json.load(open(KOK + '/veri/harita_karli.json')); s.yer = s.h['yer']; d = kkv.oku(KOK + '/veri/arazi_karli.kkv'); s.H = d['yer'].astype(np.float32) * d['bilgi']['olcek']; s._ag = None
    def yuk(s, x, z): n = 1024; i = np.clip((np.asarray(x, float) + 2048) / 4 - .5, 0, n - 1.001); j = np.clip((np.asarray(z, float) + 2048) / 4 - .5, 0, n - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; H = s.H; return (H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v
    def dunya(s, ad, sag, ileri): p = s.yer[ad]; c, q = math.cos(p['yon']), math.sin(p['yon']); return p['x'] + sag * c + ileri * q, p['z'] + sag * q - ileri * c
    def yerel(s, X, Z, yon, y=0.): c, q = math.cos(yon), math.sin(yon); return lambda x, z: s.yuk(X + np.asarray(x) * c - np.asarray(z) * q, Z + np.asarray(x) * q + np.asarray(z) * c) - y
    def coz(s):  # yayındaki ağın en ince düzeyi (16-yapi değil 13-arazi biçimi): köşeler dünya metresinde
        if s._ag is None:
            f = KOK + '/veri/arazi_karli_ag.kkv'; d = kkv.oku(f); b = d['bilgi']; s._agb = b; s._ag = d
        return s._ag
    def ag(s, x0, x1, z0, z1, npz='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/arazi/is/karli_ag0.npz'):
        q = np.load(npz); P, F = q['P'].astype(np.float64), q['F'].astype(np.int64); c = P[F].mean(1); m = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 2] > z0) & (c[:, 2] < z1); F = F[m]; u, i = np.unique(F, return_inverse=True); return P[u], i.reshape(-1, 3)
def isinci(P, F):
    from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
    sc = rtcs.EmbreeScene(); m = TriangleMesh(sc, np.ascontiguousarray(P[F].astype('f4'))); return sc, m
if __name__ == '__main__':
    y = Yer(); p = y.yer['manastir']; P, F = y.ag(40, 420, -1620, -1120); print('ağ', len(P), len(F), P.min(0).round(), P.max(0).round())
    sc, _m = isinci(P, F); xs = np.arange(60, 400.1, 1.); zs = np.arange(-1560, -1160.1 + 0, 1.); X, Z = np.meshgrid(xs, zs); O = np.stack([X.ravel(), np.full(X.size, 1500.), Z.ravel()], 1).astype('f4'); D = np.tile(np.array([0, -1, 0], 'f4'), (len(O), 1)); t = sc.run(O, D, dists=np.full(len(O), 1e5, 'f4'), query='DISTANCE'); H = np.where(t < 1e4, 1500 - t, np.nan).reshape(X.shape); np.savez(SK + 'man_ince.npz', H=H.astype('f4'), xs=xs, zs=zs); dh = H - y.yuk(X, Z); print('ince - kaba: ortanca', np.nanmedian(dh).round(2), 'yüzde 5/95', np.nanpercentile(dh, [5, 95]).round(1))
    # güney yüzü: yatay ışınlar (güneyden kuzeye)
    ys = np.arange(280, 520.1, 1.); X, Y = np.meshgrid(xs, ys); O = np.stack([X.ravel(), Y.ravel(), np.full(X.size, -1160.)], 1).astype('f4'); D = np.tile(np.array([0, 0, -1], 'f4'), (len(O), 1)); t = sc.run(O, D, dists=np.full(len(O), 1e5, 'f4'), query='DISTANCE'); W = np.where(t < 1e4, -1160 - t, np.nan).reshape(X.shape); np.savez(SK + 'man_yuz.npz', W=W.astype('f4'), xs=xs, ys=ys)
    f = lambda x, z: round(float(H[int(z + 1560), int(x - 60)]))
    print('x \\ z ', [int(z) for z in range(-1450, -1280, 10)]); [print(x, [f(x, z) for z in range(-1450, -1280, 10)]) for x in range(100, 341, 15)]
    print('yar yüzü z (y satır, x sütun)'); print('y\\x', list(range(100, 331, 15))); [print(yy, [int(W[int(yy - 280), int(x - 60)]) if np.isfinite(W[int(yy - 280), int(x - 60)]) else 0 for x in range(100, 331, 15)]) for yy in range(300, 501, 12)]
    # güneş: raf ne kadar güneş alıyor
    g = np.array(kkv.oku(KOK + '/veri/gok_ayaz.kkv')['bilgi']['gunYon']); print('güneş', g.round(3)); P2, F2 = y.ag(-200, 2000, -2048, -900); sc2, _m2 = isinci(P2, F2)
    for yy in (391, 400, 410, 420, 436): O = np.array([[x, yy, z] for z in (-1395, -1375, -1350) for x in range(130, 300, 15)], 'f4'); q = sc2.run(O, np.tile(g.astype('f4'), (len(O), 1)), dists=np.full(len(O), 1e5, 'f4'), query='OCCLUDED'); q = (np.asarray(q) == -1).astype(int).reshape(3, -1); print('kot', yy, ['' .join(map(str, r)) for r in q])
