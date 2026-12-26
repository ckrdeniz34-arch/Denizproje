"""Hızlı kil önizleme (embree): ağ kurulduğu süreçte resim çeker. bak2.py'deki açı adlarını kullanır."""
import numpy as np, math, re, time, os
try: import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
except ImportError: rs = None  # önizleme olmaz, köşe normali yine çalışır
from numba import njit, prange
ACI = {}
def _oku():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bak2.py')
    if not os.path.exists(p): return  # yalnız önizleme açıları; kurulum için gerekmez
    s = open(p).read(); m = re.search(r"ACI = dict\((.*?)\)\nfor a in aci_ek" if False else r"ACI = dict\((.*)\)", s); ACI.update(eval('dict(' + m.group(1) + ')')); L = re.search(r"_a\(\((.*?)\)\n", s, re.S); 
    for q in eval('[(' + L.group(1) + ']'): ACI[q[0]] = q[1:]
_oku()
@njit(cache=True)
def vnorm(v, f):
    n = np.zeros((len(v), 3))
    for i in range(len(f)):
        a, b, c = f[i]; ux, uy, uz = v[b, 0] - v[a, 0], v[b, 1] - v[a, 1], v[b, 2] - v[a, 2]; wx, wy, wz = v[c, 0] - v[a, 0], v[c, 1] - v[a, 1], v[c, 2] - v[a, 2]; x, y, z = uy * wz - uz * wy, uz * wx - ux * wz, ux * wy - uy * wx
        for q in (a, b, c): n[q, 0] += x; n[q, 1] += y; n[q, 2] += z
    for i in range(len(v)): l = 1 / (math.sqrt(n[i, 0] ** 2 + n[i, 1] ** 2 + n[i, 2] ** 2) + 1e-20); n[i, 0] *= l; n[i, 1] *= l; n[i, 2] *= l
    return n
_b = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def resim(parca, acilar, png, en=760, boy=None, ao=14, kil=True, sutun=2, isik=None, ss=1):
    """parca: [(v, f, renk|None, puruz|None)], acilar: ad listesi ya da (konum, hedef, açı)"""
    from PIL import Image
    import cv2
    boy = boy or int(en * .5625); V = []; F = []; R = []; P = []; n = 0
    for v, f, r, p in parca: V.append(np.asarray(v, np.float64)); F.append(np.asarray(f) + n); n += len(v); R.append(np.full((len(v), 3), (.42, .33, .27)) if (r is None or kil) else r); P.append(np.full(len(v), .5) if p is None or kil else p)
    V = np.concatenate(V); F = np.concatenate(F).astype(np.int64); R = np.concatenate(R); P = np.concatenate(P); N = vnorm(V, F); S = rs.EmbreeScene(); m = TriangleMesh(S, V[F].astype(np.float32)); rng = np.random.default_rng(1); im = []; W, H = en * ss, boy * ss
    for a in acilar:
        k, h, fv = ACI[a] if isinstance(a, str) else a; k = np.array(k, float); h = np.array(h, float); f = _b(h - k); s = _b(np.cross(f, [0, 1, 0]) if abs(f[1]) < .999 else np.array([1., 0, 0])); u = np.cross(s, f); t = math.tan(math.radians(fv) / 2)
        X, Y = np.meshgrid((np.arange(W) + .5) / W * 2 - 1, (1 - (np.arange(H) + .5) / H * 2) * H / W); d = _b(f + X[..., None] * t * s + Y[..., None] * t * u).reshape(-1, 3); o = np.broadcast_to(k, d.shape).astype(np.float32).copy(); q = S.run(o, d.astype(np.float32), output=True); g = q['primID'] >= 0
        zem = np.stack([.30 - .12 * Y, .33 - .10 * Y, .38 - .06 * Y], -1).reshape(-1, 3) * .9; c = np.clip(zem, 0, 1); i = q['primID'][g]; uu, vv = q['u'][g][:, None], q['v'][g][:, None]; T = F[i]; ps = o[g] + d[g] * q['tfar'][g][:, None]; nn = _b(N[T[:, 0]] * (1 - uu - vv) + N[T[:, 1]] * uu + N[T[:, 2]] * vv); al = R[T[:, 0]] * (1 - uu - vv) + R[T[:, 1]] * uu + R[T[:, 2]] * vv; pr = (P[T[:, 0]][:, None] * (1 - uu - vv) + P[T[:, 1]][:, None] * uu + P[T[:, 2]][:, None] * vv)[:, 0]
        gn = _b(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])); gn = np.where((gn * d[g]).sum(1, keepdims=True) > 0, -gn, gn); arka = (nn * d[g]).sum(1) > .25; b = (ps + gn * .004).astype(np.float32)
        L1 = _b(-.55 * s + .75 * u - .45 * f) if isik is None else _b(np.array(isik, float)); L2 = _b(.8 * s + .1 * u - .1 * f); L3 = _b(.3 * s + .5 * u + .9 * f)
        g1 = S.run(b, np.broadcast_to(L1, b.shape).astype(np.float32).copy()) < 0; A = np.zeros(len(b))
        for _ in range(ao): r = _b(rng.normal(size=b.shape)); r = _b(r + nn * 1.02); r = np.where((r * gn).sum(1, keepdims=True) < 0, r - 2 * (r * gn).sum(1, keepdims=True) * gn, r); A += S.run(b, r.astype(np.float32), dists=np.full(len(b), 1.2, np.float32)) < 0 if False else S.run(b, r.astype(np.float32)) < 0
        A /= max(ao, 1); y = -d[g]; hv = _b(L1 + y); sp = np.clip((nn * hv).sum(1), 0, 1) ** (2 / np.maximum(pr, .08) ** 3.2); fr = (1 - np.clip((nn * y).sum(1), 0, 1)) ** 4; ren = al * ((np.clip(nn @ L1, 0, 1) * g1)[:, None] * np.array([2.3, 2.15, 1.95]) + (A * (.55 + .45 * nn[:, 1]))[:, None] * np.array([.85, .95, 1.1]) + (np.clip(nn @ L2, 0, 1) * A)[:, None] * np.array([.35, .30, .25])) + (sp * g1 * .10 + fr * A * .06)[:, None]
        ren[arka] = (.8, .1, .8); c[g] = ren; c = c / (1 + .55 * c) * 1.25; r = (np.clip(c, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8).reshape(H, W, 3); r = cv2.bilateralFilter(r, 5, 14, 2) if ao < 40 else r
        if ss > 1: r = cv2.resize(r, (en, boy), interpolation=cv2.INTER_AREA)
        r = np.ascontiguousarray(r); cv2.putText(r, a if isinstance(a, str) else 'ek', (8, 18), cv2.FONT_HERSHEY_SIMPLEX, .5, (255, 255, 255), 1, cv2.LINE_AA); im.append(r)
    while len(im) % sutun: im.append(np.zeros_like(im[0]))
    Image.fromarray(np.concatenate([np.concatenate(im[i:i + sutun], 1) for i in range(0, len(im), sutun)], 0)).save(png)
