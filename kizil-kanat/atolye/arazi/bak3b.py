"""Hızlı kil önizleme (embree): ağın biçimini oyuna girmeden görmek için. goster(P, F, png, kamera listesi) kamera: x,y,z,yön,eğim,açı"""
import sys
from ortak import *
import embreex.rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
class Isin:
    def __init__(s, P, F): s.P = P; s.F = F; s.sahne = rs.EmbreeScene(); s.ag = TriangleMesh(s.sahne, P[F].astype('f4'))
    def ilk(s, o, d): return s.sahne.run(o.astype('f4'), d.astype('f4'))
    def tam(s, o, d): return s.sahne.run(o.astype('f4'), d.astype('f4'), output=True)
def goster(P, F, png, kam, w=640, h=300, gun=(0.40173, 0.15643, -0.9023), N=None, ao=10, sutun=2, renk=None):
    from PIL import Image
    I = Isin(P, F); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-9; g = np.array(gun); g = g / np.linalg.norm(g); im = []; r = np.random.default_rng(1)
    for k in kam:
        x, y, z, yon, eg, fov = k; a, e = math.radians(yon), math.radians(eg); f = np.array([math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e)]); s = np.array([math.cos(a), 0, math.sin(a)]); u = np.cross(s, f); t = math.tan(math.radians(fov) / 2)
        X, Y = np.meshgrid((np.arange(w) + .5) / w * 2 - 1, 1 - (np.arange(h) + .5) / h * 2); d = f + X[..., None] * t * w / h * s + Y[..., None] * t * u; d = (d / np.linalg.norm(d, axis=-1)[..., None]).reshape(-1, 3); o = np.broadcast_to(np.array([x, y, z], 'f4'), d.shape).copy(); q = I.tam(o, d); v = q['primID'] >= 0; c = np.tile(np.array([.62, .72, .85]), (len(d), 1)); T = q['tfar']; ps = o[v] + d[v] * T[v][:, None]; n = fn[q['primID'][v]] if N is None else None
        if N is not None: tri = F[q['primID'][v]]; uu, vv = q['u'][v][:, None], q['v'][v][:, None]; n = N[tri[:, 0]] * (1 - uu - vv) + N[tri[:, 1]] * uu + N[tri[:, 2]] * vv; n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9
        n = np.where((n * d[v]).sum(1)[:, None] > 0, -n, n) if N is None else n; b = ps + n * .06; gl = I.ilk(b, np.tile(g, (len(b), 1))) < 0; A = np.zeros(len(b))
        for i in range(ao): rr = r.normal(size=(len(b), 3)); rr /= np.linalg.norm(rr, axis=1)[:, None]; rr = rr + n; rr /= np.linalg.norm(rr, axis=1)[:, None] + 1e-9; A += I.ilk(b, rr) < 0
        A /= max(ao, 1); L = np.maximum(n @ g, 0) * gl; al = np.array([.62, .58, .54]) if renk is None else renk[F[q['primID'][v]]].mean(1); c[v] = al * (L[:, None] * np.array([2.6, 1.9, 1.2]) + A[:, None] * np.array([.42, .47, .55])); sis = 1 - np.exp(-T[v] / 2600); c[v] = c[v] * (1 - sis[:, None]) + np.array([.75, .62, .45]) * sis[:, None]; c = c / (1 + c * .55); im.append((np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype('u1').reshape(h, w, 3))
    while len(im) % sutun: im.append(np.zeros_like(im[0]))
    Image.fromarray(np.concatenate([np.concatenate(im[i:i + sutun], 1) for i in range(0, len(im), sutun)], 0)).save(png)
