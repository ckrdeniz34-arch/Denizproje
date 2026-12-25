"""Ağacın yakın biçiminden dik izdüşümlü resim: önizleme ve uzak kartlar (8 bakış yönü + renk, yön, derinlik, geçirgenlik).
Çalıştır:  uzak.py bak <cikti.png> [tür...]   (temas sayfası)     uzak.py pisir   (veri/bitki_uzak*.png)"""
import sys, json; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from ortak import *; import cv2
from agac import GS, GH, DS, DH, DN, KN, FN, OS, OH, ON, CN, TUR, CALI
def ucgenler(yak=True, cali=False):
    I = []; o = 0
    def izgara(w, h):
        nonlocal o
        for j in range(h - 1):
            for i in range(w - 1): a = o + j * w + i; b, c, d = a + 1, a + w, a + w + 1; I.extend([(a, b, c), (b, d, c)] if (i + j) % 2 == 0 or w > 3 else [(a, b, d), (a, d, c)])
        o += w * h
    if cali: [izgara(3, 2) for _ in range(CN)]
    elif yak: izgara(GS, GH); [izgara(DS, DH) for _ in range(DN)]; [izgara(3, 3) for _ in range(KN)]; [izgara(3, 2) for _ in range(FN)]
    else: izgara(OS, OH); [izgara(3, 2) for _ in range(ON)]
    return np.array(I)
class Atlas:
    def __init__(s): a = np.load(KARALAMA + 'atlas.npz'); s.A, s.C, s.N, s.G, s.O = (a[k].astype('f4') for k in 'ACNGO')
    def al(s, t, uv):
        h, w = s.A.shape; m = np.stack([uv[..., 0] * w - .5, uv[..., 1] * h - .5], -1).astype('f4'); return cv2.remap(t, m[..., 0], m[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
AT = None
def cek(F, I, az, el, olc, W, H, S=4, taban=8, merkez=(0, 0, 0), orn=1):
    """az, el: bakanın ağaca göre yönü (radyan). olc: piksel/m. taban: dipten aşağıda kalan piksel. Döner: A, C, N (bakış uzayı: x sağ, y yukarı, z bakana), G, AO, Z (m), IC, UC"""
    global AT; AT = AT or Atlas(); T = np.array([math.cos(az) * math.cos(el), math.sin(el), math.sin(az) * math.cos(el)]); X = brm(np.cross((0, 1, 0), T)); Yk = np.cross(T, X); M = np.stack([X, Yk, T]); p = (F['p'] - np.asarray(merkez)) @ M.T; q = np.stack([(p[:, 0] * olc + W / 2) * S, (H - taban - p[:, 1] * olc) * S, p[:, 2]], -1).astype('f4'); P = q[I]; uv = F['uv'][I].astype('f4')
    e = np.linalg.norm(np.cross(F['p'][I[:, 1]] - F['p'][I[:, 0]], F['p'][I[:, 2]] - F['p'][I[:, 0]]), axis=1) > 1e-7; I, P, uv = I[e], P[e], uv[e]
    ID, B1, B2, Z, K = boya(P, W * S, H * S, AT.A, uv, .5); m = ID >= 0; i = np.where(m, ID, 0); b = np.stack([1 - B1 - B2, B1, B2], -1); V = I[i]; g = lambda a: (a[V] * (b[..., None] if a.ndim == 2 else b)).sum(2); U = g(F['uv']); C = AT.al(AT.C, U); n3 = AT.al(AT.N, U); G = AT.al(AT.G, U) * g(F['tur']); O = AT.al(AT.O, U); n = g(F['n']); t = g(F['t']); bb = g(F['b']); ark = np.einsum('ijk,k->ij', n, T); tur = g(F['tur'])
    n = n + (t * n3[..., :1] + bb * n3[..., 1:2]) * .85; n = brm(n) @ M.T; ao = g(F['ao']) * (.35 + .65 * O); w = m.astype('f4'); say = lambda a: a.reshape(H, S, W, S, *a.shape[2:]).mean((1, 3)); A = say(w); ag = np.maximum(A, 1e-6); o = lambda a: say(a * (w if a.ndim == 2 else w[..., None])) / (ag if a.ndim == 2 else ag[..., None])
    return dict(A=A, C=o(C), N=o(n), G=o(G), O=o(ao), Z=o(np.where(m, Z, 0)), IC=o(g(F['ic'])), UC=o(g(F['uc'])))
def isikli(R, F_H, gun=(.55, .25, -.79), hava=(.62, .72, .86), zemin=None, ac=0, bil=None, az=0, taban=8, olc=1.):
    """kaba ışık: güneş (bakış uzayında yön; z<0 = arkadan), gök; tacın kendi gölgesi yaklaşık"""
    H, W = R['A'].shape; g = brm(np.array(gun)); n = R['N']; ndl = (n * g).sum(-1); xs = (np.arange(W) + .5 - W / 2) / olc; ys = (H - taban - np.arange(H) - .5) / olc; X, Y = np.meshgrid(xs, ys)
    if bil: t = np.clip((Y - bil['y0']) / (bil['H'] - bil['y0']), 0, 1); Rr = np.maximum(bil['R'] * ((1 - t) ** bil['us'] if bil['us'] > 0 else np.sqrt(np.maximum(1 - (2 * t - 1) ** 2, 0))), .12); l = np.array([g[0], g[2]]); l /= np.linalg.norm(l); px, pz = X, R['Z']; b = px * l[0] + pz * l[1]; c = px ** 2 + pz ** 2 - Rr ** 2; d = np.sqrt(np.maximum(b * b - c, 0)); L = np.maximum(-b + d, 0); gol = np.exp(-.62 * L)
    else: gol = 1.
    gs = np.array([4.7, 2.8, 1.3]); C = R['C']; Cy = C ** .75 * np.array([1.05, 1.0, .55]); dif = np.maximum(ndl, 0)[..., None] * C / np.pi; gec = R['G'][..., None] * Cy * (np.maximum(-ndl, 0) * .55 + .75 * max(-g[2], 0) ** 3)[..., None] / np.pi; sky = C * np.array(hava) * .55 * (R['O'] * (.55 + .45 * n[..., 1]))[..., None]; c = gs * (dif + gec) * np.asarray(gol)[..., None] + sky; a = R['A'][..., None]; bg = np.array([.75, .55, .36]) if zemin is None else np.array(zemin); return c * a + bg * (1 - a)
if __name__ == '__main__':
    d = np.load(KARALAMA + 'agac.npz'); bil = json.load(open(KARALAMA + 'agac.json')); al = lambda ad, i: {k: d[f'{ad}_{i}_{k}'] for k in ('p', 'n', 't', 'b', 'uv', 'ao', 'ic', 'esn', 'faz', 'uc', 'tur')}
    from PIL import Image
    if sys.argv[1] == 'bak':
        ad = sys.argv[3:] or TUR; IY, IO, IC = ucgenler(True), ucgenler(False), ucgenler(cali=True); sat = []
        for a in ad:
            if a in TUR:
                b = bil['tur'][TUR.index(a)]; F0, F1 = al(a, 0), al(a, 1); olc = 560 / 33.; O = []
                for F, I, az, gun in ((F0, IY, .4, (.35, .16, -.92)), (F0, IY, .4, (-.75, .3, .6)), (F1, IO, .4, (-.75, .3, .6)), (F1, IO, .4, (.35, .16, -.92))): R = cek(F, I, az, .12, olc, 190, 580, 3, 14); O.append(isikli(R, b['H'], gun, bil=b, taban=14, olc=olc))
                R = cek(F0, IY, .4, 1.0, olc, 190, 580, 3, 200); O.append(isikli(R, b['H'], (-.5, .8, .3), bil=None, taban=200, olc=olc, zemin=(.10, .085, .05)))
            else: b = None; F = al(a, 'c'); O = [isikli(cek(F, IC, .4, .2, 150, 480, 460, 3, 30), 1, g, taban=30, olc=150) for g in ((.35, .16, -.92), (-.75, .3, .6))]
            sat.append(np.concatenate(O, 1))
        w = max(s.shape[1] for s in sat); 
        im = np.concatenate([np.pad(s, ((0, 0), (0, w - s.shape[1]), (0, 0))) for s in sat], 0) if '-y' not in sys.argv else 0; im = im * .9; im = im / (1 + im * .35); yaz8(sys.argv[2], srgb(im)); print(im.shape)
    if sys.argv[1] == 'pisir':
        # 1024x1024: 16 sütun x 5 sıra 64x192 dikey karo (tür * 8 + yön), en altta 64x64 tepeden görünüşler (y = 960)
        sys.path.insert(0, KOK + 'atolye'); import kkv, os; N = 1024; IY = ucgenler(True); ist = sys.argv[2:]; yl = KARALAMA + 'uzak.npz'; e0 = dict(np.load(yl, allow_pickle=True)) if ist and os.path.exists(yl) else None; A = e0['A'] if e0 else np.zeros((N, N)); C = e0['C'] if e0 else np.zeros((N, N, 3)); E = e0['E'] if e0 else np.dstack([np.full((N, N, 3), .5), np.zeros((N, N))]); kb = json.loads(str(e0['kb'])) if e0 else [None] * len(TUR)  # tür adları verilirse yalnız onlar tazelenir
        for ti, ad in enumerate(TUR):
            if ist and ad not in ist: continue  # 'yaz' gibi olmayan bir ad: yalnız dosyaları yeniden yazar
            F = al(ad, 0); b = bil['tur'][ti]; mm = F['p'][np.unique(IY)]; gen = float(np.quantile(np.abs(np.hypot(F['p'][:, 0], F['p'][:, 2])), .9995)); boy = float(F['p'][:, 1].max()); tb = 3; ox = min(30.5 / gen, 14); oy = min((192 - tb - 3) / boy, 14); kb[ti] = dict(gen=32 / ox, alt=-tb / oy, ust=(192 - tb) / oy)
            F2 = dict(F); F2['p'] = F['p'] * [ox / oy, 1, ox / oy]  # karo dar: yatay ve dikey ölçek ayrı; yönler gerçek kalır
            for y in range(9):
                tepe = y == 8
                if tepe: R = cek(F2 | dict(p=F['p'] * (30.5 / gen)), IY, 0., math.pi / 2 - 1e-3, 1., 64, 64, 8, 32); x0, y0, w, h = ti * 64, 960, 64, 64
                else: k = ti * 8 + y; R = cek(F2, IY, y * math.pi / 4, .10, oy, 64, 192, 8, tb); x0, y0, w, h = k % 16 * 64, k // 16 * 192, 64, 192
                a = R['A']; z = R['Z'] / (32 / oy if not tepe else 32.); s = np.s_[y0:y0 + h, x0:x0 + w]; A[s] = a; C[s] = doldur(a, R['C'] * (.45 + .55 * np.clip(R['O'] / np.maximum(.42 + .58 * R['IC'] ** .8, .2), 0, 1.15))[..., None]); n = brm(doldur(a, R['N'])); E[s] = np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(doldur(a, z[..., None])[..., 0], -1, 1) * .5 + .5, doldur(a, R['G'][..., None])[..., 0]], -1)
            print(ad, 'en', round(64 / ox, 2), 'm, dolu', round(float(A[:, :][ti // 2 * 192:ti // 2 * 192 + 192].mean()), 2), flush=True)
        np.savez(yl, A=A, C=C, E=E, kb=json.dumps(kb))
        if None in kb: print('eksik türler:', [t for t, k in zip(TUR, kb) if k is None]); sys.exit()
        u = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype('u1'); yaz8(KOK + 'veri/bitki_uzak_renk.png', srgb(C)); kaba = lambda a, k: np.minimum((a.astype('i4') + k // 2) // k * k, 255).astype('u1'); Eu = u(E); kkv.yaz(KOK + 'veri/bitki_uzak_ek.kkv', dict(tur=kb), fark=('a', 'e'), a=kaba(u(A), 5)[..., None], e=np.dstack([kaba(Eu[..., 0], 6), kaba(Eu[..., 1], 6), kaba(Eu[..., 2], 6), kaba(Eu[..., 3], 8)])); g = A[..., None]; yaz8(KARALAMA + 'uzak_bak.png', srgb(C * g * 2 + (1 - g) * .3)); yaz8(KARALAMA + 'uzak_n.png', E[..., :3]); print('bayt', os.path.getsize(KOK + 'veri/bitki_uzak_renk.png'), os.path.getsize(KOK + 'veri/bitki_uzak_ek.kkv'))
