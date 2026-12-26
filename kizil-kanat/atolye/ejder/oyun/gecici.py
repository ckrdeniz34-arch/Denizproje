"""Geçici oyun dosyaları: son model gelmeden çizim denensin diye. Alçak ağ (dusuk.npz) ve kanat (kanat.npz) -> kkv; dokular köşe renklerinden kaba.
python gecici.py <çıktı klasörü>   (sonra: node atolye/motor/foto.cjs ... --ust <klasörün üstü>)"""
import sys, os, numpy as np, cv2; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); import kkv
S = '/tmp/claude-0/s/783266936784/scratchpad/ej/'; C = sys.argv[1]; os.makedirs(C, exist_ok=True)
def paket(yol, v, n, teg, uv, kb, ka, bolge, L, ek=None):
    a, b = v.min(0) - 1e-3, v.max(0) + 1e-3; q = np.round(((v - a) / (b - a) * 2 - 1) * 32767); poz = np.concatenate([q, bolge[:, None]], 1).astype('i2'); w = ka / ka.sum(1, keepdims=True); k = np.floor(w * 255).astype(int); k[np.arange(len(k)), w.argmax(1)] += 255 - k.sum(1)
    ind = np.concatenate([x.ravel() for x in L]); o = 0; lod = []
    for x in L: lod.append([int(o), int(x.size)]); o += x.size
    e = ek or {}; kkv.yaz(yol, dict(lod=lod, kutu=[*map(float, a), *map(float, b)], ucgen=[len(x) for x in L]), poz=poz, nor=np.round(np.concatenate([n, teg[:, 3:]], 1) * 127).astype('i1'), teg=np.round(np.concatenate([teg[:, :3], 0 * teg[:, 3:]], 1) * 127).astype('i1'), uv=np.round(np.clip(uv, 0, 1) * 65535).astype('u2'), kb=kb.astype('u1'), ka=k.astype('u1'), ind=ind.astype('u2' if len(v) < 65536 else 'u4'), **e); print(yol, len(v), [len(x) for x in L])
def boya(uv, f, r, n):
    im = np.zeros((n, n, 3), np.float32); m = np.zeros((n, n), np.uint8)
    for t in f: p = np.round(uv[t] * (n - 1) * 16).astype(np.int32); cv2.fillConvexPoly(im, p, r[t].mean(0).tolist(), shift=4); cv2.fillConvexPoly(m, p, 255, shift=4)
    for _ in range(6): d = cv2.dilate(im, np.ones((3, 3))); im = np.where(m[..., None] > 0, im, d); m = cv2.dilate(m, np.ones((3, 3), np.uint8))
    return im
K = np.load(S + 'kanat/kanat.npz')
if 'ag' in sys.argv: paket(C + '/ejder_kanat.kkv', K['v'].astype(float), K['n'], K['teg'], K['uv'], K['kb'], K['ka'], K['tur_v'], [K['f'], K['f1'], K['f2'], K['f3']], dict(sis=np.round(K['sis'] * 255).astype('u1'), titre=np.round(K['titre'] * 255).astype('u1')))
for a in ('renk', 'normal', 'ek'): cv2.imwrite(f'{C}/ejder_kanat_{a}.png', cv2.imread(f'{S}kanat/kanat_{a}.png')[::-1])  # kanat dokularının satır 0'ı v = 1'dir: oyunda satır 0 = v 0
D = np.load(S + 'ejder/dusuk.npz'); v, n, b = D['v'], D['n'], D['bolge']; f3 = D['f3'] if len(D['f3']) else D['f2'][::4]
if 'ag' in sys.argv: paket(C + '/ejder_govde.kkv', v, n, D['teg'], D['uv'], D['kb'], D['ka'], b, [D['f'], D['f1'], D['f2'], f3])
if not os.path.exists(S + 'ejder_rt/dokuyok'):
    r = np.zeros((len(v), 3)); y = n[:, 1]; r[:] = (.20, .016, .012); k = np.clip((y - .55) / .4, 0, 1)[:, None]; r = r * (1 - k) + np.array([.02, .012, .012]) * k; k = np.clip((-y - .75) / .2, 0, 1)[:, None] * (np.abs(v[:, :1]) < .5); r = r * (1 - k) + np.array([.36, .17, .06]) * k
    for i, c in {2: (.10, .075, .05), 3: (.05, .015, .012), 4: (.62, .52, .38), 5: (.06, .05, .04), 6: (.30, .06, .05), 7: (.7, .35, .05), 8: (.36, .17, .06)}.items(): r[b == i] = c
    im = boya(D['uv'], D['f'], r, 1024); g = np.random.default_rng(1).random((1024, 1024)); ho = cv2.GaussianBlur(g, (0, 0), 3); ho = (ho - ho.min()) / (ho.max() - ho.min()); srgb = lambda x: np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
    cv2.imwrite(C + '/ejder_govde_renk.png', np.round(srgb(np.clip(im * (.6 + .8 * ho[..., None]), 0, 1))[..., ::-1] * 255).astype('u1')); gx, gy = np.gradient(ho)[::-1]; N = np.stack([np.clip(ho * 1.4, 0, 1), .5 - gy * 6, .5 - gx * 6], 2); cv2.imwrite(C + '/ejder_govde_normal.png', np.round(np.clip(N, 0, 1) * 255).astype('u1'))
    isi = boya(D['uv'], D['f'], np.repeat((((b == 8) | (b == 6))[:, None]).astype(float), 3, 1), 1024)[..., 0]; cv2.imwrite(C + '/ejder_govde_ek.png', np.round(np.stack([isi * np.clip(1 - ho * 1.6, 0, 1), .6 + .4 * ho, .45 + .25 * (1 - ho)], 2) * 255).astype('u1'))
