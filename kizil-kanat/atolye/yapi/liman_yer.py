"""Sisli Liman'ın arazisi ve yerleri (yapı atölyesi için). Oyunun gördüğü zemin: veri/arazi_liman.kkv (4 m ızgara, KK.Arazi.yuk ile aynı okuma); o yoksa arazi atölyesinin taslağı.
Yer(): .yuk(x, z)  .yer[ad]  .dunya(ad, sag, ileri) -> x, z  .yerel(X, Z, yon) -> yerel (sağ, arka) işlevi"""
import os, sys, json, math, numpy as np
KOK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, KOK + '/atolye'); TASLAK = '/tmp/claude-0/s/783266936784/scratchpad/ej/liman/arazi/is/liman_h.npy'
FENER = dict(sag=0., ileri=33., don=0.)  # deniz feneri yerin (harita 'fener') önünde, yarın kenarında durur: devrilen yarısı denize insin
class Yer:
    def __init__(s, taslak=None):
        s.h = json.load(open(KOK + '/veri/harita_liman.json')); s.yer = s.h['yer']; f = KOK + '/veri/arazi_liman.kkv'
        if os.path.exists(f) and not taslak:
            import kkv; d = kkv.oku(f); s.H = d['yer'].astype(np.float32) * d['bilgi']['olcek']; s.kaynak = 'arazi_liman.kkv'
        else: H = np.load(TASLAK).astype(np.float32); s.H = (H[::2, ::2] + H[1::2, ::2] + H[::2, 1::2] + H[1::2, 1::2]) / 4; s.kaynak = 'taslak'
    def yuk(s, x, z): n = 1024; i = np.clip((np.asarray(x, float) + 2048) / 4 - .5, 0, n - 1.001); j = np.clip((np.asarray(z, float) + 2048) / 4 - .5, 0, n - 1.001); a, b = i.astype(int), j.astype(int); u, v = i - a, j - b; H = s.H; return (H[b, a] * (1 - u) + H[b, a + 1] * u) * (1 - v) + (H[b + 1, a] * (1 - u) + H[b + 1, a + 1] * u) * v
    def dunya(s, ad, sag, ileri): p = s.yer[ad]; c, q = math.cos(p['yon']), math.sin(p['yon']); return p['x'] + sag * c + ileri * q, p['z'] + sag * q - ileri * c
    def yerel(s, X, Z, yon, y=0.): c, q = math.cos(yon), math.sin(yon); return lambda x, z: s.yuk(X + np.asarray(x) * c - np.asarray(z) * q, Z + np.asarray(x) * q + np.asarray(z) * c) - y
    def fener(s): X, Z = s.dunya('fener', FENER['sag'], FENER['ileri']); q = np.arange(16) * math.pi / 8; y = float(np.median(s.yuk(X + np.sin(q) * 5, Z - np.cos(q) * 5))); return X, round(y + .05, 2), Z, s.yer['fener']['yon'] + FENER['don']
if __name__ == '__main__':
    y = Yer(); print(y.kaynak, {a: round(float(y.yuk(p['x'], p['z'])), 2) for a, p in y.yer.items()}); X, Y, Z, yon = y.fener(); print('fener', round(X, 1), Y, round(Z, 1), round(math.degrees(yon))); f = y.yerel(X, Z, yon, Y)
    for b in range(-130, 131, 10): a = math.radians(b); print(b, [round(float(f(math.sin(a) * r, -math.cos(a) * r))) for r in range(0, 101, 8)])
