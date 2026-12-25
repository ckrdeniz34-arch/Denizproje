"""Ejderha yumurtası: sarmal dizilmiş, üst üste binen iri pullar. PY yumurta.py -> EJ/arac_yumurta.npz + veri/arac_yumurta.png (normal xy, oyuk; 1024x512), arac_yumurta2.png (pul boyu 0 kök..1 uç, pul kimliği, yükseklik)
Renk, sırlı parıltı ve içten gelen sıcak ışık gölgelendiricide; beş renk takımı js/26-arac.js'te. Kabuk 11 parçadır: çatlayınca (film, son) ayrılır."""
from ortak import *
from scipy.ndimage import gaussian_filter
W, HH, BOY = 1024, 512, 1.5; RG = np.random.default_rng(12)
def profil(v):
    """v 0 alt .. 1 üst -> (yarıçap, yükseklik)"""
    t = (1 - np.asarray(v, float)) * math.pi; y = .5 + .5 * np.cos(t); r = np.sin(t) * (.375 + .055 * np.cos(t) * -1 + .012 * np.cos(2 * t)); return r * BOY * .98, y * BOY
def yuzey_(u, v): r, y = profil(v); a = np.asarray(u) * 2 * math.pi; return np.stack([np.sin(a) * r, y, -np.cos(a) * r], -1)
# --- pul merkezleri: altın açıyla sarmal, eşit alan
N_ = 360; vv = np.linspace(0, 1, 4001); r_, y_ = profil(vv); al = np.concatenate([[0], np.cumsum((r_[1:] + r_[:-1]) / 2 * np.hypot(np.diff(r_), np.diff(y_)))]); al /= al[-1]; kv = np.interp((np.arange(N_) + .5) / N_, al, vv); ku = (np.arange(N_) * .6180339887 + .02 * RG.random(N_)) % 1
@nb.njit(cache=True, parallel=True)
def _pul(H, S, K, P, C, Y, U, Nn, by, en, yan):
    """P: piksellerin yüzey yeri; pul çerçevesi: merkez C, yan Y, yukarı U, dış N"""
    h, w = H.shape
    for y in nb.prange(h):
        for x in range(w):
            for i in range(len(C)):
                dx, dy, dz = P[y, x, 0] - C[i, 0], P[y, x, 1] - C[i, 1], P[y, x, 2] - C[i, 2]
                if dx * dx + dy * dy + dz * dz > (by[i] * 1.3) ** 2: continue
                b = dx * Y[i, 0] + dy * Y[i, 1] + dz * Y[i, 2]; t = (dx * U[i, 0] + dy * U[i, 1] + dz * U[i, 2]) / by[i]
                if t < -1. or t > 1. or dx * Nn[i, 0] + dy * Nn[i, 1] + dz * Nn[i, 2] < -.3: continue
                k = (t + 1) * .5; g = en[i] * ((k / .42) ** .55 if k < .42 else max(0., 1 - ((k - .42) / .58) ** 2.1) ** .72)
                if g <= 0 or abs(b) > g: continue
                s = b / g; ke = 1 - s * s; bom = .55 + .45 * ke; sirt = math.exp(-(b / (en[i] * .10)) ** 2) * (.25 + .75 * k); z = (.16 + .84 * k ** .85) * bom + .10 * sirt + .018 * math.sin(k * 46. + 3. * s * s); kn = min((g - abs(b)) / (en[i] * .13), (1 - t) * by[i] / (en[i] * .13)); z *= .55 + .45 * min(1., max(0., kn)) ** .5
                if z > H[y, x]: H[y, x] = z; S[y, x] = k; K[y, x] = yan[i]
def pullar():
    H, S, K = np.zeros((HH, W)), np.zeros((HH, W)), np.zeros((HH, W)); cr, _ = profil(kv); s_ = np.sqrt(4 * math.pi * .52 ** 2 / N_) * (.62 + .38 * np.sqrt(np.clip(cr / .55, 0, 1))); by = s_ * 1.18 * RG.uniform(.92, 1.10, N_); en = s_ * .70 * RG.uniform(.92, 1.08, N_); v, u = np.meshgrid(1 - (np.arange(HH) + .5) / HH, (np.arange(W) + .5) / W, indexing='ij'); P = yuzey_(u, v); C = yuzey_(ku, kv); e = 1e-4; Uy = birim(yuzey_(ku, np.minimum(kv + e, 1)) - yuzey_(ku, np.maximum(kv - e, 0))); a = ku * 2 * math.pi; Y = np.stack([np.cos(a), 0 * a, np.sin(a)], 1); Nn = np.cross(Y, Uy); Nn = np.where((Nn * (C - [0, BOY * .45, 0])).sum(1, keepdims=True) < 0, -Nn, Nn); q = RG.normal(0, .09, N_)[:, None]; Y, Uy = Y * np.cos(q) + Uy * np.sin(q), Uy * np.cos(q) - Y * np.sin(q); _pul(H, S, K, P, C, Y, Uy, Nn, by, en, RG.random(N_)); return H, S, K
def yap():
    from PIL import Image
    H, S, K = pullar(); v, u = np.meshgrid(1 - (np.arange(HH) + .5) / HH, (np.arange(W) + .5) / W, indexing='ij'); P = yuzey_(u, v); r, _ = profil(v); KAL = .030; ince = .0016 * (gur(P.reshape(-1, 3), .03, 4, 4).reshape(HH, W) - .5) + .0010 * (gur(P.reshape(-1, 3), .009, 5, 2).reshape(HH, W) - .5); h = H * KAL + ince; hs = np.where(True, h, h)
    dxu = 2 * math.pi * np.maximum(r, .02) / W; dyv = np.gradient(y_, vv)[np.clip((v * 4000).astype(int), 0, 4000)]; drv = np.gradient(r_, vv)[np.clip((v * 4000).astype(int), 0, 4000)]; ds = np.hypot(dyv, drv) / HH; gx = (np.roll(hs, -1, 1) - np.roll(hs, 1, 1)) / (2 * dxu); gy = np.gradient(hs, axis=0) / ds; n = birim(np.stack([-gx, -gy, np.ones_like(gx)], -1)); bl = sum(gaussian_filter(H, s, mode=('nearest', 'wrap')) for s in (3, 7, 14)) / 3; oy = np.clip(.72 + (H - bl) * 1.5, 0, 1) * ss(-.02, .30, H)
    im = lambda a, y: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(y); im(np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, oy], -1), OYUN + 'veri/arac_yumurta.png'); bb = np.stack([S, K, H], -1); im(bb[::2, ::2], OYUN + 'veri/arac_yumurta2.png')
    # ağ: üç düzey; kabuk parçaları
    tk = birim(RG.normal(size=(11, 3)) * [1, 1.1, 1]); tk[0] = [0, -1, 0]; tk[1] = [0, 1, 0]; O = {}
    for d, (nu, nv) in enumerate(((64, 34), (26, 15), (12, 8))):
        U_, V_ = np.meshgrid(np.linspace(0, 1, nu + 1), .5 - .5 * np.cos(np.linspace(0, 1, nv + 1) * math.pi) * 1.0); V_ = np.linspace(0, 1, nv + 1)[:, None] * np.ones((1, nu + 1)); q = yuzey_(U_, V_); f = [z for j in range(nv) for i in range(nu) for z in ((j * (nu + 1) + i, j * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i + 1), (j * (nu + 1) + i, (j + 1) * (nu + 1) + i + 1, (j + 1) * (nu + 1) + i))]; f = np.array(f); V = q.reshape(-1, 3); e = 1e-3; Nn = birim(np.cross(yuzey_(U_ + e, np.clip(V_, .004, .996)) - yuzey_(U_ - e, np.clip(V_, .004, .996)), yuzey_(U_, np.clip(V_ + e, .002, .999)) - yuzey_(U_, np.clip(V_ - e, .001, .998)))).reshape(-1, 3); Nn = np.where((Nn * (V - [0, BOY * .45, 0])).sum(1, keepdims=True) < 0, -Nn, Nn); Nn[V_.ravel() == 0] = [0, -1, 0]; Nn[V_.ravel() == 1] = [0, 1, 0]
        uvx = np.stack([U_.ravel(), 1 - V_.ravel()], 1); hh = H[np.clip((uvx[:, 1] * HH).astype(int), 0, HH - 1), (uvx[:, 0] * W).astype(int) % W]; V = V + Nn * (hh * KAL * .8)[:, None] * (d < 2); V[:, 1] -= V[:, 1].min(); f = f[np.linalg.norm(yuzN(V, f), axis=1) > 1e-9]; n_ = yuzN(V, f); t = (n_ * Nn[f].sum(1)).sum(1) < 0; f[t] = f[t][:, ::-1]
        c = birim((V[f].mean(1) - [0, BOY * .46, 0]) / [.52, .74, .52]); pr = (c @ tk.T + (.05 * (gur(V[f].mean(1), .06, 9) - .5))[:, None]).argmax(1); VV, FF, NN, UU, PP, b = [], [], [], [], [], 0
        for k in range(11):
            g = f[pr == k]
            if not len(g): continue
            u2, iv = np.unique(g.ravel(), return_inverse=True); VV.append(V[u2]); NN.append(Nn[u2]); UU.append(uvx[u2]); FF.append(iv.reshape(-1, 3) + b); PP += [f'kabuk.{k:02d}'] * len(u2); b += len(u2)
        V, F, Nn, uv, pa = np.concatenate(VV), np.concatenate(FF), np.concatenate(NN), np.concatenate(UU), np.array(PP); m = len(V); O.update({f'V{d}': V, f'F{d}': F, f'N{d}': Nn, f'uv{d}': uv * 16 * .999, f'kat{d}': np.zeros(m), f'renk{d}': np.ones((m, 3)), f'par{d}': pa, f'par2{d}': pa, f'w2{d}': np.zeros(m), f'kumas{d}': np.zeros(m), f'ao{d}': np.ones(m)})
    np.savez(EJ + 'arac_yumurta.npz', **O); print('yumurta', [len(O[f'F{d}']) for d in range(3)], 'pul', N_, 'kapalı', round(float((H > 0).mean()), 3)); X = np.concatenate([np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, oy], -1), bb], 0); im(X, EJ + 'yumurta_doku.png')
if __name__ == '__main__': yap()
