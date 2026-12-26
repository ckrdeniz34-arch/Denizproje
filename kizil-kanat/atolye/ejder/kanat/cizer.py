"""Hızlı yazılım çizici: oyun gölgelendiricisine benzer (güneş + gökyüzü + zar geçirgenliği + normal haritası). Kuyruğa girmeden bakmak için.
Parça sözlüğü: v, f, (n), (uv), (renk) köşe rengi doğrusal, (puruz), (gecir) ya da doku={renk,normal,ek}; cift: iki yüzlü zar."""
import numpy as np, numba as nb, cv2, os, math
from ortak import B, birim
ACI = dict(arka=((0, 6.2, 18.5), (0, .7, -2.5), 62), arkayan=((10.5, 4.6, 15), (0, .4, -.5), 60), yan=((23, 1.5, 1.5), (0, .1, 1.6), 52), on=((9.5, 1.8, -15.5), (0, .5, -2.5), 60), ust=((0, 27, 1.6), (0, 0, 1.5), 60), alt=((-8, -7, -11), (0, 0, -1), 62), kanat=((9, 9, 9), (7, 1.2, 0), 52), govde=((5.5, 2.4, -4.5), (0, .1, -.6), 50),
           koll=((2.9, 4.6, 1.6), (2.9, 1.1, -1.1), 62), bilek=((6.3, 3.6, -.6), (6.1, 1.4, -1.9), 46), dirsek=((3.6, 3.0, 1.6), (3.0, 1.15, -.7), 44), parmak=((8.6, 2.9, .2), (8.2, 1.45, -1.4), 46), kolon=((3.4, 2.6, -6.2), (3.2, 1.1, -1.4), 44), kolalt=((3.4, -2.4, 1.8), (3.2, 1.1, -1.1), 56), uc=((12.6, 2.6, 2.4), (11.8, 1.2, .4), 50), bileky=((7.4, 1.9, -5.0), (5.9, 1.45, -1.9), 36), tyan=((9.5, 3.2, 3.6), (.9, .5, 1.2), 46), tust=((1.2, 9.5, 2.4), (1.0, .5, 1.5), 54), tarka=((3.6, 3.4, 9.6), (.6, .5, 1.0), 44), ton=((5.2, 2.6, -7.2), (1.0, .6, -.6), 44))
GUN = birim(np.array([.52, .30, -.80])); GRENK = np.array([1, .72, .42]) * 5.5 / math.pi
_env = None
def ortam():
    """HDR gökyüzü: arka plan için küçük kopya, dağınık ışık için SH9."""
    global _env
    if _env is None:
        y = B + 'ortam.npz'
        if not os.path.exists(y):
            os.environ['OPENCV_IO_ENABLE_OPENEXR'] = '1'; E = cv2.imread('/tmp/claude-0/s/783266936784/scratchpad/ej/kaynak/gok/kloppenheim_06/environment_4k.hdr', cv2.IMREAD_UNCHANGED)[..., ::-1].astype(np.float32); E = cv2.resize(E, (2048, 1024), interpolation=cv2.INTER_AREA); k = cv2.resize(E, (128, 64), interpolation=cv2.INTER_AREA); k = np.minimum(k, 30)
            v, u = np.mgrid[0:64, 0:128]; fi = ((u + .5) / 128 - .5) * 2 * np.pi; te = (.5 - (v + .5) / 64) * np.pi; b = np.stack([-np.cos(te) * np.cos(fi), np.cos(te) * np.sin(fi), np.sin(te)], -1)  # Blender: u = atan2(y,-x)/2pi+.5
            a = -np.radians(118.); q = np.stack([b[..., 0] * np.cos(a) - b[..., 1] * np.sin(a), b[..., 0] * np.sin(a) + b[..., 1] * np.cos(a), b[..., 2]], -1); d = np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1); w = np.cos(te) * (np.pi / 64) * (2 * np.pi / 128)
            S = np.stack([np.einsum('hw,hw,hwc->c', w, y_, k) for y_ in sh(d)]); np.savez(y, E=E.astype(np.float16), S=S)
        z = np.load(y); _env = (z['E'].astype(np.float32), z['S'])
    return _env
def sh(d): x, y, z = d[..., 0], d[..., 1], d[..., 2]; return [0 * x + .282095, .488603 * y, .488603 * z, .488603 * x, 1.092548 * x * y, 1.092548 * y * z, .315392 * (3 * z * z - 1), 1.092548 * x * z, .546274 * (x * x - y * y)]
def isinim(n, S): A = [np.pi, 2.094395, 2.094395, 2.094395] + [.785398] * 5; return np.maximum(sum((a * y)[..., None] * s for a, y, s in zip(A, sh(n), S)), 0) / np.pi
def gok(d, E):
    b = np.stack([d[..., 0], -d[..., 2], d[..., 1]], -1); a = np.radians(118.); q0 = b[..., 0] * np.cos(a) - b[..., 1] * np.sin(a); q1 = b[..., 0] * np.sin(a) + b[..., 1] * np.cos(a); u = np.arctan2(q1, -q0) / (2 * np.pi) + .5; v = .5 - np.arctan2(b[..., 2], np.hypot(q0, q1)) / np.pi
    return cv2.remap(E, (u * E.shape[1] - .5).astype(np.float32), (v * E.shape[0] - .5).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
@nb.njit(cache=True, fastmath=True)
def tara(P, F, no0, Z, I, U, V, W, H):
    """P: (x, y, 1/w) ekran; derinlik 1/w büyük = yakın."""
    for f in range(len(F)):
        a, b, c = F[f]; wa, wb, wc = P[a, 2], P[b, 2], P[c, 2]
        if wa <= 0 or wb <= 0 or wc <= 0: continue
        ax, ay, bx, by, cx, cy = P[a, 0], P[a, 1], P[b, 0], P[b, 1], P[c, 0], P[c, 1]; al = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
        if al == 0: continue
        x0 = max(0, int(np.ceil(min(ax, bx, cx) - .5))); x1 = min(W - 1, int(np.floor(max(ax, bx, cx) - .5))); y0 = max(0, int(np.ceil(min(ay, by, cy) - .5))); y1 = min(H - 1, int(np.floor(max(ay, by, cy) - .5))); ia = 1 / al
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; u = ((px - ax) * (cy - ay) - (py - ay) * (cx - ax)) * ia; v = ((bx - ax) * (py - ay) - (by - ay) * (px - ax)) * ia; t = 1 - u - v
                if u < 0 or v < 0 or t < 0: continue
                w = t * wa + u * wb + v * wc
                if w > Z[y, x]: Z[y, x] = w; I[y, x] = no0 + f; U[y, x] = u * wb / w; V[y, x] = v * wc / w
def kamera(aci, W, H):
    p, b, fv = ACI[aci] if isinstance(aci, str) else aci; p = np.array(p, float); z = birim(np.array(b, float) - p); x = birim(np.cross(z, [0, 1, 0])); y = np.cross(x, z); o = (W / 2) / math.tan(math.radians(fv) / 2); return p, np.stack([x, y, z]), o
def izd(v, K, W, H): p, M, o = K; q = (v - p) @ M.T; w = np.where(q[:, 2] > .05, 1 / np.maximum(q[:, 2], .05), 0); return np.stack([W / 2 + q[:, 0] * o * w, H / 2 - q[:, 1] * o * w, w], 1)
def kosenorm(v, f): n = np.zeros_like(v); c = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); [np.add.at(n, f[:, i], c) for i in range(3)]; return birim(n)
_AI = np.array([[.842479062253094, .0423282422610123, .0423756549057051], [.0784335999999992, .878468636469772, .0784336], [.0792237451477643, .0791661274605434, .879142973793104]]).T
_AO = np.array([[1.19687900512017, -.0528968517574562, -.0529716355144438], [-.0980208811401368, 1.15190312990417, -.0980434501171241], [-.0990297440797205, -.0989611768448433, 1.15107367264116]]).T
def agx(c, poz=.35):
    c = np.maximum(c * 2 ** poz, 0) @ _AI.T; x = (np.clip(np.log2(np.maximum(c, 1e-10)), -12.47393, 4.026069) + 12.47393) / 16.5; x2 = x * x; x4 = x2 * x2; y = 15.5 * x4 * x2 - 40.14 * x4 * x + 31.96 * x4 - 6.868 * x2 * x + .4298 * x2 + .1191 * x - .00232; y = np.clip(y, 0, 1) ** 1.18; l = (y * [.2126, .7152, .0722]).sum(-1, keepdims=True); return np.clip((l + (y - l) * 1.12) @ _AO.T, 0, 1)
@nb.njit(cache=True, fastmath=True)
def orn2(D, u, v):
    h, w, k = D.shape; n = len(u); R = np.empty((n, k), np.float32)
    for i in range(n):
        x = min(max(u[i] * w - .5, 0.), w - 1.001); y = min(max((1 - v[i]) * h - .5, 0.), h - 1.001); a = int(x); b = int(y); p = x - a; q = y - b
        for c in range(k): R[i, c] = (D[b, a, c] * (1 - p) + D[b, a + 1, c] * p) * (1 - q) + (D[b + 1, a, c] * (1 - p) + D[b + 1, a + 1, c] * p) * q
    return R
def ciz(parcalar, acilar, en=800, ss=2, kil=False, golge=True, dosya=None, pozlama=.35, tel=False):
    """Bütün açıları iki sütunlu tek resimde çizer."""
    E, S = ortam(); W, H = en * ss, int(en * .5625) * ss; R = []; P_ = []
    for q in parcalar:
        q = dict(q); q['v'] = np.asarray(q['v'], np.float64); q['f'] = np.asarray(q['f'], np.int64); q['n'] = np.asarray(q['n'], float) if 'n' in q else kosenorm(q['v'], q['f']); P_.append(q)
    bas = np.cumsum([0] + [len(q['f']) for q in P_])
    if golge:  # güneş yönünde derinlik; zar ışığın bir kısmını geçirir
        gz = GUN; gx = birim(np.cross([0, 1, 0], gz)); gy = np.cross(gz, gx); GN = 3000; olc = GN / 30.
        def gp(v): return np.stack([(v @ gx) * olc + GN / 2, (v @ gy) * olc + GN / 2, (v @ gz) + 100], -1)
        G = [np.zeros((GN, GN)), np.zeros((GN, GN))]; t = np.zeros((GN, GN), np.int64); a, b = np.zeros((GN, GN)), np.zeros((GN, GN))
        for q in P_: tara(gp(q['v']), q['f'], 0, G[1 if q.get('zar') else 0], t, a, b, GN, GN)
    for ac in acilar:
        K = kamera(ac, W, H); Zb = np.zeros((H, W)); I = np.full((H, W), -1, np.int64); U, V = np.zeros((H, W)), np.zeros((H, W))
        for i, q in enumerate(P_): tara(izd(q['v'], K, W, H), q['f'], bas[i], Zb, I, U, V, W, H)
        yy, xx = np.mgrid[0:H, 0:W]; d = birim(np.stack([(xx + .5 - W / 2) / K[2], -(yy + .5 - H / 2) / K[2], np.ones((H, W))], -1) @ K[1]); C = gok(d, E)
        for i, q in enumerate(P_):
            k = (I >= bas[i]) & (I < bas[i + 1])
            if not k.any(): continue
            f = q['f'][I[k] - bas[i]]; u, v = U[k][:, None], V[k][:, None]; t = 1 - u - v; kar = lambda A: A[f[:, 0]] * t + A[f[:, 1]] * u + A[f[:, 2]] * v
            X = kar(q['v']); n = birim(kar(q['n'])); vd = -d[k]; e1, e2 = q['v'][f[:, 1]] - q['v'][f[:, 0]], q['v'][f[:, 2]] - q['v'][f[:, 0]]; gn = np.cross(e1, e2); on = np.sign((gn * vd).sum(1, keepdims=True)); on[on == 0] = 1; ao = np.ones(len(f)); T = np.zeros(len(f)); pu = np.full(len(f), .5)
            if kil: c = np.tile([.42, .33, .27], (len(f), 1)); T = np.full(len(f), .3 if q.get('zar') else 0.)
            else: c = kar(np.asarray(q['renk'], float)) if 'renk' in q else np.tile(q.get('duz', [.22, .028, .018]), (len(f), 1))
            if 'doku' in q:
                D = q['doku']; uv = kar(np.asarray(q['uv'], float)); 
                if 'normal' in D:
                    m = orn2(D['normal'], uv[:, 0], uv[:, 1]).astype(float); m = m / 127.5 - 1 if D['normal'].dtype == np.uint8 else m
                    if 'teg' in q: Tv = kar(np.asarray(q['teg'], float)[:, :3]); Tv = birim(Tv - n * (Tv * n).sum(1, keepdims=True)); Bv = np.cross(n, Tv) * np.sign(kar(np.asarray(q['teg'], float)[:, 3:]))
                    else: a, b, cc = [np.asarray(q['uv'], float)[f[:, j]] for j in range(3)]; s1, s2 = b - a, cc - a; Tv = np.cross(e2, n) * -s1[:, :1] * -1 + np.cross(n, e1) * s2[:, :1]; Bv = np.cross(e2, n) * s1[:, 1:] + np.cross(n, e1) * s2[:, 1:]; l = 1 / np.sqrt(np.maximum((Tv ** 2).sum(1), (Bv ** 2).sum(1)) + 1e-30)[:, None]; Tv, Bv = Tv * l, Bv * l
                    n = birim(Tv * m[:, :1] + Bv * m[:, 1:2] + n * m[:, 2:3])
                if not kil: c = orn2(D['renk'], uv[:, 0], uv[:, 1]).astype(float); c = (c / 255) ** 2.2 if D['renk'].dtype == np.uint8 else c
                ek = orn2(D['ek'], uv[:, 0], uv[:, 1]).astype(float); ek = ek / 255 if D['ek'].dtype == np.uint8 else ek; pu, ao, T = ek[:, 0], ek[:, 1], ek[:, 2]
            elif 'gecir' in q and not kil: T = kar(np.asarray(q['gecir'], float)[:, None])[:, 0]
            if 'puruz' in q and 'doku' not in q: pu = kar(np.asarray(q['puruz'], float)[:, None])[:, 0]
            n = n * on if q.get('cift') else n * np.where((n * vd).sum(1, keepdims=True) < 0, -1, 1) if q.get('zar') else n; nl = n @ GUN; g = np.ones(len(f))
            if golge:
                s = gp(X + np.asarray(n) * .03 + GUN * .05); sx, sy = s[:, 0].astype(int).clip(1, GN - 2), s[:, 1].astype(int).clip(1, GN - 2); a = np.zeros(len(f)); b = np.zeros(len(f))
                for ox in (-1, 0, 1):
                    for oy in (-1, 0, 1): a += G[0][sy + oy, sx + ox] > s[:, 2] + .02; b += G[1][sy + oy, sx + ox] > s[:, 2] + .06
                g = (1 - a / 9) * (1 - .62 * b / 9)
            ge = np.clip(T, 0, 1); on_i = c * (1 - .45 * ge[:, None]); h = birim(vd + GUN); nh = np.clip((n * h).sum(1), 0, 1); vh = np.clip((vd * h).sum(1), 0, 1); al = pu ** 2; D_ = al ** 2 / (np.pi * (nh ** 2 * (al ** 2 - 1) + 1) ** 2 + 1e-9); Fr = .04 + .96 * (1 - vh) ** 5; k_ = al / 2 + .06; nv = np.clip((n * vd).sum(1), .02, 1); nlp = np.clip(nl, 0, 1); G_ = 1 / ((nlp * (1 - k_) + k_) * (nv * (1 - k_) + k_) * 4)
            L_ = on_i * ((nlp * g)[:, None] * GRENK + isinim(n, S) * ao[:, None]) + ((D_ * Fr * G_) * nlp * g)[:, None] * GRENK * np.pi
            rf = birim(2 * (n * vd).sum(1, keepdims=True) * n - vd); fe = (.04 + (1 - pu) * .5 * (1 - nv) ** 5) * ao; L_ += isinim(rf, S) * fe[:, None]
            # arkadan geçen ışık: kalın yer kızıl, ince yer turuncu
            tr = np.clip(-nl, 0, 1) * .85 + .15 * np.clip(-nl + .3, 0, 1); gc = c * (.55 + .9 * ge[:, None]); L_ += gc * ge[:, None] * ((tr * g)[:, None] * GRENK * 1.25 + isinim(-n, S) * .9); C[k] = L_
        im = (agx(C, pozlama) * 255 + .5).astype(np.uint8); im = cv2.resize(im, (W // ss, H // ss), interpolation=cv2.INTER_AREA)
        if tel:
            Q = izd(np.concatenate([q['v'] for q in P_ if q.get('tel')]), K, W // ss, H // ss) if any(q.get('tel') for q in P_) else None
        R.append(im)
    su = 1 if len(R) == 1 else 2; sa = (len(R) + su - 1) // su; h, w = R[0].shape[:2]; O = np.zeros((h * sa, w * su, 3), np.uint8)
    for i, r in enumerate(R): O[(i // su) * h:(i // su + 1) * h, (i % su) * w:(i % su + 1) * w] = r
    if dosya: cv2.imwrite(B + dosya, O[..., ::-1])
    return O
def oku(ad): d = np.load(B + ad); return {k: d[k] for k in d.files if k in ('v', 'f', 'renk', 'puruz')} | ({'zar': True, 'gecir': d['kalin'] / .6 if 'kalin' in d.files else np.full(len(d['v']), .6)} if str(d['tur']) == 'zar' else {})
if __name__ == '__main__':
    import sys, time; t = time.time(); a = sys.argv; ciz([oku(x) for x in a[3:] if x.endswith('.npz')], a[2].split(','), dosya=a[1], kil='--kil' in a, en=int(a[a.index('--en') + 1]) if '--en' in a else 800); print(round(time.time() - t, 1), 's')
