"""Hızlı bakış (embree): perspektif görünüşler tek sayfada. resim(yol, parçalar, açılar, en, sütun)   parça: dict(v, f, renk=None (N,3) doğrusal, gec=None (N,) ışık geçirme, iki=False)
Açı: ad ya da (göz, hedef, görüş°). $PY gor.py kil [k] : yontunun kil sayfası"""
import sys, os, numpy as np
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K); IS = '/tmp/claude-0/s/783266936784/scratchpad/ej/karli/kanatli/is/'
ACI = dict(yan=((10.5, .6, .9), (0, -.05, .9), 48), on=((3.2, 1.0, -8.6), (.6, .1, -1), 46), arka=((-2.0, 2.6, 9.6), (0, .1, -.6), 56), ust=((.8, 11.5, .6), (.8, 0, .6), 62), alt=((3.5, -6.5, -5), (.8, 0, .2), 60), onust=((6.0, 3.8, -6.6), (.7, .0, .1), 52), kafa=((1.55, .95, -3.55), (0, .57, -2.72), 40), kafayan=((2.05, .62, -2.72), (0, .57, -2.72), 40), kafaon=((.35, .75, -4.9), (0, .55, -2.8), 36), kafaust=((.7, 2.2, -3.3), (0, .6, -2.7), 38),
    ayak=((2.4, -1.1, -1.1), (.33, -1.05, .75), 42), govde=((3.4, .5, -1.9), (.15, 0, -.1), 46), kanat=((5.2, 3.4, -4.2), (3.2, .6, .2), 56), kol=((1.9, 2.2, -3.0), (1.6, .55, -.3), 48), sirt=((1.8, 2.6, 2.4), (.1, .3, -.3), 48), binici=((2.7, 1.5, -2.9), (.05, .75, -.95), 42), biniciyan=((3.2, .95, -.95), (0, .72, -1.0), 42), biniciarka=((-1.5, 2.0, 1.7), (0, .75, -1.0), 42))
def kn(v, f):
    v = np.asarray(v, float); a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); n = np.stack([np.bincount(f.ravel(), np.repeat(a[:, k], 3), len(v)) for k in range(3)], 1); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-14)[:, None]
def resim(yol, P, acilar, en=640, sut=3, boy=None, gun=(.45, .55, -.55), ao=10, ss=1, gok=None, ad=True):
    from embreex.rtcore_scene import EmbreeScene; from embreex.mesh_construction import TriangleMesh; import cv2
    V, F, C, T, b = [], [], [], [], 0; Nn = []
    for p in P:
        v, f = np.asarray(p['v'], float), np.asarray(p['f'], np.int64); V.append(v); F.append(f + b); b += len(v); r = p.get('renk'); C.append(np.full((len(v), 3), .42) if r is None else np.asarray(r, float)); g = p.get('gec'); T.append(np.zeros(len(v)) if g is None else np.asarray(g, float)); Nn.append(kn(v, f) if p.get('n') is None else np.asarray(p['n'], float))
    V, F, C, T, N = map(np.concatenate, (V, F, C, T, Nn)); S = EmbreeScene(); TriangleMesh(S, V.astype(np.float32), F.astype(np.int32)); G = np.array(gun, float); G /= np.linalg.norm(G); boy = boy or int(en * .62); R = []
    at = lambda o, d, u=1e9: S.run(o.astype(np.float32), d.astype(np.float32), dists=np.full(len(o), u, np.float32), output=True)
    for ac in acilar:
        p, h, fov = ACI[ac] if isinstance(ac, str) else ac; p, h = np.array(p, float), np.array(h, float); w = h - p; w /= np.linalg.norm(w); u = np.cross(w, [0, 1, 0] if abs(w[1]) < .98 else [0, 0, -1]); u /= np.linalg.norm(u); y = np.cross(u, w); t = np.tan(np.radians(fov / 2)); W, H = en * ss, boy * ss
        X, Y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, (1 - (np.arange(H) + .5) / H * 2) * H / W); d = (w + u * (X * t)[..., None] + y * (Y * t)[..., None]).reshape(-1, 3); d /= np.linalg.norm(d, axis=1, keepdims=True); r = at(np.repeat(p[None], len(d), 0), d); i = np.flatnonzero(r['primID'] >= 0)
        im = np.array([.30, .36, .45])[None] * (1 + .35 * d[:, 1:2]); f = F[r['primID'][i]]; b_ = np.c_[1 - r['u'][i] - r['v'][i], r['u'][i], r['v'][i]]; al = lambda a: (a[f] * b_[..., None]).sum(1); Q = p + d[i] * r['tfar'][i][:, None]; n = al(N); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); ters = (n * d[i]).sum(1) > 0; gc = (T[f] * b_).sum(1); n = np.where(ters[:, None], -n, n); c = al(C)
        gr = (at(Q + n * .006, np.repeat(G[None], len(Q), 0), 60)['primID'] < 0).astype(float); nl = np.clip(n @ G, 0, 1) * gr; a = np.zeros(len(Q)); rg = np.random.default_rng(3); x = np.cross(n, np.where(np.abs(n[:, :1]) > .8, [[0, 1., 0]], [[1., 0, 0]])); x /= np.linalg.norm(x, axis=1, keepdims=True); z = np.cross(n, x)
        for _ in range(ao): q1, q2 = rg.random(len(Q)), rg.random(len(Q)) * 6.283; s = np.sqrt(q1); e = x * (s * np.cos(q2))[:, None] + z * (s * np.sin(q2))[:, None] + n * np.sqrt(1 - q1)[:, None]; a += (at(Q + n * .006, e, .9)['primID'] < 0) * 1.
        a /= max(ao, 1); gk = np.array([.42, .50, .64]) * (.62 + .38 * n[:, 1:2]); L = c * (nl[:, None] * np.array([2.7, 2.4, 2.0]) + gk * a[:, None] * 1.1)
        if gc.max() > 0: arka = np.clip(-(n @ G), 0, 1); L += (gc * arka)[:, None] * np.array([2.2, 1.35, .75]) * np.clip(c * 1.6 + .12, 0, 1)
        im[i] = L; im = im * (2.51 * im + .03) / (im * (2.43 * im + .59) + .14); im = np.clip(im, 0, 1) ** (1 / 2.2); im = im.reshape(H, W, 3); im = im.reshape(boy, ss, en, ss, 3).mean((1, 3)) if ss > 1 else im; im = (im[..., ::-1] * 255).astype(np.uint8).copy()
        if ad and isinstance(ac, str): cv2.putText(im, ac, (6, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA)
        R.append(im)
    R += [np.zeros_like(R[0])] * (-len(R) % sut); cv2.imwrite(yol, np.vstack([np.hstack(R[i:i + sut]) for i in range(0, len(R), sut)]), [1, 90])
def ayna(v, f): return np.concatenate([v, v * [-1, 1, 1]]), np.concatenate([f, f[:, ::-1] + len(v)])
if __name__ == '__main__':
    d = np.load(IS + ('yontu_k.npz' if 'k' in sys.argv else 'yontu.npz')); v, f = ayna(d['v'], d['f']); resim(IS + '../kil.jpg', [dict(v=v, f=f)], ['yan', 'on', 'arka', 'ust', 'alt', 'govde', 'kafa', 'kafayan', 'kafaon', 'kol', 'ayak', 'kafaust'], 620, 3)
