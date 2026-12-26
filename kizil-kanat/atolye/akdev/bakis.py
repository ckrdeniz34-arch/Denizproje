"""Yüksek ağa hızlı bakış (embree): güneş, gölge, gök, dip karanlığı, boya. $PY bakis.py cikti.jpg [--giris yuksek.npz] [--aci on,yan,arka,bas,...] [--en 640] [--kil 1]"""
import sys, os, pickle, numpy as np, cv2, time
sys.path.insert(0, os.path.dirname(__file__)); from alan import *; from renk import *; from yontu import LT, IS; from embreex import rtcore_scene as rt; from embreex.mesh_construction import TriangleMesh
al = lambda a, y: sys.argv[sys.argv.index(a) + 1] if a in sys.argv else y
ACI = dict(on=((-7, 13, -62), (0, 19, 0), 38), onyan=((38, 10, -46), (0, 19, 0), 38), yan=((62, 20, -6), (0, 19, 0), 38), arka=((-24, 30, 56), (0, 20, 0), 38), bas=((-5, 33, -21), (0, 33.2, -5), 32), basyan=((13.5, 34.5, -17), (0, 33.2, -5), 32), govde=((-12, 25, -30), (0, 26, -2), 42), el=((22, 7, -16), (13.5, 7.5, -2), 46), omuz=((24, 41, -16), (8, 31, 0), 42), bacak=((14, 6, -20), (4, 6, 0), 48), sirt=((8, 40, 26), (0, 30, 2), 42), gurz=((48, 16, -26), (60, 11, 0), 42), dip=((-16, 3, -26), (0, 24, 0), 62))
def sahne(v, f): s = rt.EmbreeScene(); TriangleMesh(s, v.astype(np.float32), f.astype(np.int32)); return s
def at(s, o, d, uz=1e9):  # -> üçgen (-1), uzaklık, u, v
    r = s.run(o.astype(np.float32), d.astype(np.float32), dists=np.full(len(o), uz, np.float32), output=True); return r['primID'].astype(np.int64), r['tfar'], r['u'], r['v']
def kn(v, f):
    a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]).astype(np.float64); n = np.stack([np.bincount(f.ravel(), np.repeat(a[:, k], 3), len(v)) for k in range(3)], 1); return (n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]).astype(np.float32)
def isinyon(n, k, tohum):  # kosinüs ağırlıklı k yön
    r = np.random.default_rng(tohum); a, b = r.random((k, len(n))), r.random((k, len(n))) * 2 * np.pi; s = np.sqrt(a); t = np.where(np.abs(n[:, :1]) > .8, [[0, 1., 0]], [[1., 0, 0]]); x = np.cross(t, n); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(n, x); return [x * (s[i] * np.cos(b[i]))[:, None] + y * (s[i] * np.sin(b[i]))[:, None] + n * np.sqrt(1 - a[i])[:, None] for i in range(k)]
if __name__ == '__main__':
    t0 = time.time(); g = np.load(al('--giris', IS + 'yuksek.npz')); v, f, no, ad = g['v'], g['f'], g['no'], [str(a) for a in g['ad']]; O = pickle.load(open(IS + 'parca.pkl', 'rb')); s = sahne(v, f); N = kn(v, f); en = int(al('--en', 640)); boy = int(en * .66); G = np.array([-.55, .42, -.72]) if '--gun' not in sys.argv else np.array(list(map(float, al('--gun', '').split(',')))); G /= np.linalg.norm(G); R = []
    for ac in al('--aci', 'on,onyan,yan,arka').split(','):
        p, b, fov = ACI[ac]; p, b = np.array(p, float), np.array(b, float); w = b - p; w /= np.linalg.norm(w); u = np.cross(w, [0, 1, 0]); u /= np.linalg.norm(u); y = np.cross(u, w); h = np.tan(np.radians(fov / 2)); X, Y = np.meshgrid((np.arange(en) + .5) / en * 2 - 1, 1 - (np.arange(boy) + .5) / boy * 2); d = w + u * (X.ravel() * h * en / boy)[:, None] + y * (Y.ravel() * h)[:, None]; d /= np.linalg.norm(d, axis=1)[:, None]
        t, uz, a, c = at(s, np.repeat(p[None], len(d), 0), d); im = np.array([.42, .55, .74])[None] * (1.0 - .35 * np.clip(d[:, 1:2] * 2, 0, 1)); yer = (d[:, 1] < -.001) & (t < 0); im[yer] = [.55, .60, .68]; i = np.flatnonzero(t >= 0); F = f[t[i]]; w_ = np.c_[1 - a[i] - c[i], a[i], c[i]]; H = (v[F] * w_[..., None]).sum(1); n = (N[F] * w_[..., None]).sum(1); n /= np.linalg.norm(n, axis=1)[:, None]; q = no[F[:, 0]]
        g_ = at(s, H + n * .04, np.repeat(G[None], len(H), 0), 200)[0] < 0; ao = np.zeros(len(H)); K = 12
        for e in isinyon(n, K, 1): ao += (at(s, H + n * .03, e, 9)[0] < 0) * (.35 + .65 * np.clip(e[:, 1] * .5 + .5, 0, 1))
        ao = (ao / K).astype(np.float32)
        if '--kil' in sys.argv: C = np.full((len(H), 3), .45)
        else:
            C = np.zeros((len(H), 6), np.float32)
            AD = {i: a for i, a in enumerate(ad)}; ekl = [a for a in O if O[a].get('ek')]; AD.update({200 + i: a for i, a in enumerate(ekl)})
            for j in np.unique(q): m = q == j; o = O[AD[j]]; A = np.c_[np.zeros((m.sum(), 3)), np.full(m.sum(), .5), n[m]] if o.get('ek') else nitelik(H[m].astype(np.float64), o['P'], o['D'], o['Q'], LT, o['L'], len(o['L']), o['B']); C[m] = boya(H[m].astype(np.float64), n[m].astype(np.float64), A, np.full(m.sum(), o['mal']), np.clip(ao[m] * 1.4, 0, 1), PAL, AG)
        nl = np.clip(n @ G, 0, 1) * g_; gok = np.array([.34, .46, .68]) * (.55 + .45 * n[:, 1:2]) + np.array([.20, .21, .23]) * np.clip(-n[:, 1:2] * .5 + .5, 0, 1); L = C[:, :3] * (nl[:, None] * np.array([3.0, 2.65, 2.15]) + gok * ao[:, None] * 1.25)
        if C.shape[1] > 3 and '--kor' in sys.argv: L += C[:, 4:5] * np.array([5., 1.3, .16])
        im[i] = L; im = im * 1.05; im = im * (2.51 * im + .03) / (im * (2.43 * im + .59) + .14); im = np.clip(im, 0, 1) ** (1 / 2.2); R.append((im.reshape(boy, en, 3)[..., ::-1] * 255).astype(np.uint8))
    k = 2 if len(R) > 1 else 1; R += [np.zeros_like(R[0])] * (-len(R) % k); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(R[i:i + k]) for i in range(0, len(R), k)]), [1, 88]); print(round(time.time() - t0, 1), 'sn')
