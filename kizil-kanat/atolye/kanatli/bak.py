"""Oyun ağına dokusuyla bakış (embree), istenen pozda. $PY bak.py çıktı.jpg görünüş,görünüş [--duz 0|1|2] [--poz ad] [--en 620] [--sut 3]   POZ: kemik -> [(eksen, derece)...]"""
import sys, os, numpy as np, cv2
K = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, K); import iskelet; from gor import ACI, kn, IS; from embreex.rtcore_scene import EmbreeScene; from embreex.mesh_construction import TriangleMesh
KEM = [b[0] for b in iskelet.B]; NO = {a: i for i, a in enumerate(KEM)}; ANA = [NO[b[1]] if b[1] else -1 for b in iskelet.B]; J = np.array([b[2] for b in iskelet.B], float); al_ = lambda a, y: sys.argv[sys.argv.index(a) + 1] if a in sys.argv else y
def dn(e, d): e = np.array(dict(x=(1, 0, 0), y=(0, 1, 0), z=(0, 0, 1))[e], float); d = np.radians(d); Q = np.array([[0, -e[2], e[1]], [e[2], 0, -e[0]], [-e[1], e[0], 0]]); return np.eye(3) + np.sin(d) * Q + (1 - np.cos(d)) * Q @ Q
def iki(**o):  # sağ kemik için verilen açılar solda aynalanır (y ve z ters)
    r = {}
    for a, L in o.items():
        r[a] = L
        if a.endswith('_r') and not a.startswith('b_'): r[a[:-1] + 'l'] = [(e, d if e == 'x' else -d) for e, d in L]
    return r
KAPA = dict(cene=[('x', 14)]); BACAK = dict(but_r=[('x', -62)], baldir_r=[('x', 8)], tarak_r=[('x', -20)], ayak_r=[('x', -48)])
POZ = dict(dinlen={}, suz=iki(**KAPA, **BACAK), yukari=iki(**KAPA, **BACAK, kol_r=[('z', 48), ('y', -6)], onkol_r=[('z', 8), ('y', 22)], el_r=[('y', -26), ('z', -10)], p1a_r=[('y', -10)], p3a_r=[('y', 12)]), asagi=iki(**KAPA, **BACAK, kol_r=[('z', -38), ('y', 8)], onkol_r=[('z', 6)], el_r=[('z', 14)], p1b_r=[('z', 14)], p2b_r=[('z', 12)], p3b_r=[('z', 10)]), dalis=iki(**KAPA, **BACAK, kol_r=[('y', -38), ('z', 4)], onkol_r=[('y', 74)], el_r=[('y', -62)], p1a_r=[('y', -8)], p3a_r=[('y', 26)], p2a_r=[('y', 10)], boyun1=[('x', -10)], boyun2=[('x', -12)], kafa=[('x', 12)]), kapa=iki(**KAPA, kol_r=[('y', -66), ('z', -14)], onkol_r=[('y', 126)], el_r=[('y', -118)], p1a_r=[('y', -14)], p3a_r=[('y', 58)], p2a_r=[('y', 22)]),
    saldir=iki(cene=[('x', -14)], kol_r=[('z', 40), ('y', 14)], onkol_r=[('y', -4)], but_r=[('x', 48)], baldir_r=[('x', 22)], tarak_r=[('x', -30)], ayak_r=[('x', 40)], kuyruk1=[('x', 14)], kuyruk2=[('x', 14)], boyun1=[('x', 16)], boyun2=[('x', -6)], boyun3=[('x', -20)], kafa=[('x', -18)]))
def dik(poz):
    R = np.zeros((len(KEM), 3, 3)); P = np.zeros((len(KEM), 3))
    for i, a in enumerate(KEM):
        r = np.eye(3)
        for e, d in poz.get(a, []): r = r @ dn(e, d)
        if ANA[i] < 0: R[i] = r; P[i] = J[i]
        else: R[i] = R[ANA[i]] @ r; P[i] = P[ANA[i]] + R[ANA[i]] @ (J[i] - J[ANA[i]])
    return R, P
def ciz(d, D, poz, acilar, en, sut, duz=0, gun=(.45, .55, -.55), ao=8):
    R, P = dik(POZ[poz] if isinstance(poz, str) else poz); v = np.zeros_like(d['v']); n = np.zeros_like(v); t = np.zeros_like(v)
    for k in range(4): i = d['kb'][:, k]; w = d['ka'][:, k:k + 1]; v += w * (np.einsum('nij,nj->ni', R[i], d['v'] - J[i]) + P[i]); n += w * np.einsum('nij,nj->ni', R[i], d['n']); t += w * np.einsum('nij,nj->ni', R[i], d['t'])
    f = d[('f', 'f1', 'f2')[duz]]; mat = d['mat']; S = EmbreeScene(); TriangleMesh(S, v.astype(np.float32), f.astype(np.int32)); at = lambda o, y, u=1e9: S.run(o.astype(np.float32), y.astype(np.float32), dists=np.full(len(o), u, np.float32), output=True); G = np.array(gun, float); G /= np.linalg.norm(G); boy = int(en * .62); L_ = []; bir = lambda a: a / np.maximum(np.linalg.norm(a, axis=1, keepdims=True), 1e-9)
    def oku(I, uv): h, w = I.shape[:2]; x = np.clip(uv[:, 0] * w - .5, 0, w - 1.001); y_ = np.clip(uv[:, 1] * h - .5, 0, h - 1.001); i0, j0 = x.astype(int), y_.astype(int); a, b_ = (x - i0)[:, None], (y_ - j0)[:, None]; return (I[j0, i0] * (1 - a) + I[j0, i0 + 1] * a) * (1 - b_) + (I[j0 + 1, i0] * (1 - a) + I[j0 + 1, i0 + 1] * a) * b_
    for ac in acilar:
        p, h, fov = ACI[ac] if isinstance(ac, str) else ac; p, h = np.array(p, float), np.array(h, float); w = h - p; w /= np.linalg.norm(w); u = np.cross(w, [0, 1, 0] if abs(w[1]) < .98 else [0, 0, -1]); u /= np.linalg.norm(u); y = np.cross(u, w); tg = np.tan(np.radians(fov / 2)); X, Y = np.meshgrid((np.arange(en) + .5) / en * 2 - 1, (1 - (np.arange(boy) + .5) / boy * 2) * boy / en); dr = (w + u * (X * tg)[..., None] + y * (Y * tg)[..., None]).reshape(-1, 3); dr = bir(dr); r = {a: q.copy() for a, q in at(np.repeat(p[None], len(dr), 0), dr).items()}
        for _ in range(5):  # tutamların kesik uçları: delikten ötesini gör
            j = np.flatnonzero(r['primID'] >= 0); T = f[r['primID'][j]]; j = j[mat[T[:, 0]] == 6]; T = f[r['primID'][j]]; b = np.c_[1 - r['u'][j] - r['v'][j], r['u'][j], r['v'][j]]; k = oku(D['normal'], (d['uv'][T] * b[..., None]).sum(1))[:, 2] < .5; j = j[k]
            if not len(j): break
            o = p + dr[j] * (r['tfar'][j] + .002)[:, None]; q = at(o, dr[j]); r['tfar'][j] = r['tfar'][j] + .002 + q['tfar']; r['primID'][j] = q['primID']; r['u'][j] = q['u']; r['v'][j] = q['v']
        i = np.flatnonzero(r['primID'] >= 0); im = np.array([.36, .44, .56])[None] * (1 + .5 * dr[:, 1:2])
        T = f[r['primID'][i]]; b = np.c_[1 - r['u'][i] - r['v'][i], r['u'][i], r['v'][i]]; al = lambda a: (a[T] * b[..., None]).sum(1); Q = p + dr[i] * r['tfar'][i][:, None]; uv = al(d['uv']); N = bir(al(n)); tt = al(t); tt = bir(tt - N * (tt * N).sum(1, keepdims=True)); bb = np.cross(N, tt) * d['isr'][T[:, 0]][:, None]; c = oku(D['renk'], uv); nt = oku(D['normal'], uv); e = oku(D['ek'], uv); nx = nt[:, :2] * 2 - 1; N2 = bir(tt * nx[:, :1] + bb * nx[:, 1:] + N * np.sqrt(np.maximum(1 - (nx ** 2).sum(1, keepdims=True), .04))); ters = (N * dr[i]).sum(1) > 0; N2 = np.where(ters[:, None], -N2, N2); gr = at(Q + np.where(ters[:, None], -N, N) * .01, np.repeat(G[None], len(Q), 0), 60)['primID'] < 0
        nl = np.clip(N2 @ G, 0, 1) * gr; ak = e[:, 1] * (.45 + .55 * nt[:, 2]); gk = np.array([.42, .50, .64]) * (.62 + .38 * N2[:, 1:2]); C = c * (nl[:, None] * np.array([2.9, 2.55, 2.1]) + gk * ak[:, None] * 1.25); H = bir(G - dr[i]); pz = np.maximum(e[:, 0], .1) ** 2; nh = np.clip((N2 * H).sum(1), 0, 1); sp = pz ** 2 / (np.pi * ((nh ** 2 * (pz ** 2 - 1) + 1) ** 2)) * .04; C += (np.minimum(sp, 4) * nl)[:, None] * 1.2; ark = np.clip(-(N @ G) * np.where(ters, -1, 1), 0, 1); C += (e[:, 2] * ark * gr)[:, None] * np.array([2.5, 1.5, .85]) * np.clip(c * 1.5 + .10, 0, 1)
        im[i] = C; im = im * 1.05; im = im * (2.51 * im + .03) / (im * (2.43 * im + .59) + .14); im = (np.clip(im, 0, 1) ** (1 / 2.2)).reshape(boy, en, 3); im = (im[..., ::-1] * 255).astype(np.uint8).copy(); cv2.putText(im, (ac if isinstance(ac, str) else '') + ' ' + (poz if isinstance(poz, str) else ''), (6, 16), cv2.FONT_HERSHEY_SIMPLEX, .45, (255, 255, 255), 1, cv2.LINE_AA); L_.append(im)
    return L_
def yukle():
    z = np.load(IS + 'dusuk.npz'); d = {k: z[k] for k in z.files}; V_ = K + '/../../veri/kanatli_'; D = {}
    for a in ('renk', 'normal', 'ek'): q = cv2.imread(V_ + a + '.png')[..., ::-1].astype(np.float32) / 255; D[a] = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4).astype(np.float32) if a == 'renk' else q
    return d, D
def yaz(yol, L, sut): L += [np.zeros_like(L[0])] * (-len(L) % sut); cv2.imwrite(yol, np.vstack([np.hstack(L[i:i + sut]) for i in range(0, len(L), sut)]), [1, 90])
if __name__ == '__main__':
    d, D = yukle(); en = int(al_('--en', 620)); L = []
    for q in sys.argv[2].split(','): a, _, pz = q.partition(':'); L += ciz(d, D, pz or al_('--poz', 'dinlen'), [a], en, 1, int(al_('--duz', 0)))
    yaz(sys.argv[1], L, int(al_('--sut', 3)))
