"""ym_lib: yaşanan yerlerin (köy, değirmen, kervansaray) hafif ağ kurucusu. Doğrudan üçgen yazar, çıktısı bl_lib/statik.py ile aynı biçim.
Blender uzayı: x sağ, -y ön, z yukarı, metre. Her çağrı o anki dönüşümde (with s.yer(...)) çalışır.
lod: 'h' iki düzeyde de, '0' yalnız yakın, '1' yalnız uzak (sade karşılığı)."""
import json, math, os, contextlib, numpy as np
KATMAN = ['tas', 'blok', 'siva', 'tahta', 'kiris', 'kiremit', 'padavra', 'mermer', 'demir', 'cam', 'bez', 'saz', 'kaya', 'kabuk', 'kaldirim', 'altin']
OLCEK = dict(tas=2.4, blok=2.4, siva=3.0, tahta=2.0, kiris=1.6, kiremit=2.0, padavra=2.0, mermer=2.0, demir=1.0, cam=1.0, bez=.5, saz=2.0, kaya=4.0, kabuk=1.6, kaldirim=2.6, altin=1.0)
GAME = '/home/user/Denizproje/kan-ve-dolunay/'
A = np.array
def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def T(x=0, y=0, z=0, don=0, ol=1.0):
    a = math.radians(don); c, s = math.cos(a) * ol, math.sin(a) * ol; return A([[c, -s, 0, x], [s, c, 0, y], [0, 0, ol, z], [0, 0, 0, 1]], float)
def Rx(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return A([[1, 0, 0, 0], [0, c, -s, 0], [0, s, c, 0], [0, 0, 0, 1]], float)
def Ry(d): a = math.radians(d); c, s = math.cos(a), math.sin(a); return A([[c, 0, s, 0], [0, 1, 0, 0], [-s, 0, c, 0], [0, 0, 0, 1]], float)
_pahidx = None
def kulak(poly):
    """basit çokgeni üçgenle (kulak kesme). poly saat yönünün tersi, döner: üçgen indisleri"""
    p = [tuple(q) for q in poly]; ix = list(range(len(p))); out = []
    cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    g = 0
    while len(ix) > 3 and g < 4000:
        g += 1; best = None
        for i in range(len(ix)):
            a, b, c = ix[i - 1], ix[i], ix[(i + 1) % len(ix)]; k = cr(p[a], p[b], p[c])
            if k <= 1e-10: continue
            if any(j not in (a, b, c) and cr(p[a], p[b], p[j]) >= -1e-10 and cr(p[b], p[c], p[j]) >= -1e-10 and cr(p[c], p[a], p[j]) >= -1e-10 for j in ix): continue
            L = [math.dist(p[a], p[b]), math.dist(p[b], p[c]), math.dist(p[c], p[a])]; q = k / max(L) ** 2
            if best is None or q > best[0]: best = (q, i, a, b, c)
        if best is None: # dejenere: en küçük köşeyi at
            ks = [(abs(cr(p[ix[i - 1]], p[ix[i]], p[ix[(i + 1) % len(ix)]])), i) for i in range(len(ix))]; ix.pop(min(ks)[1]); continue
        out.append(best[2:]); ix.pop(best[1])
    if len(ix) == 3: out.append(tuple(ix))
    return out
class Yapi:
    def __init__(s, ad, tohum=1): s.lam = []; s.grup = None; s.ad, s.par, s.carp, s.ek, s._M, s.r = ad, [], [], {}, [np.eye(4)], np.random.default_rng(tohum)
    @property
    def M(s): return s._M[-1]
    @contextlib.contextmanager
    def yer(s, x=0, y=0, z=0, don=0, M=None, ol=1.0):
        s._M.append(s.M @ (T(x, y, z, don, ol) if M is None else M)); yield s; s._M.pop()
    def nokta(s, x, y, z): return (s.M @ A([x, y, z, 1.0]))[:3]
    # ---- çekirdek ----
    def ekle(s, P, k, renk=(1, 1, 1), N=None, uv=None, boy=None, isik=0.0, ruzgar=0.0, lod='h', kay=None, uvo=None):
        """P: (n,3,3). boy: dokunun u ekseni (yerel yön). uv: (n,3,2) hazır. renk/isik/ruzgar: sayı ya da f(V model uzayı)"""
        boyali = k == 'bez' and uvo is None and uv is None; k = 'siva' if boyali else k; P = np.asarray(P, float).reshape(-1, 3, 3); M = s.M; P = P @ M[:3, :3].T + M[:3, 3]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-9; fn = fn / np.maximum(ar, 1e-12)[:, None]
        if N is None: NN = np.repeat(fn[:, None], 3, 1)
        else: NN = nrm(np.asarray(N, float).reshape(-1, 3, 3) @ M[:3, :3].T)
        ol = uvo or OLCEK[k]
        if uv is None:
            if boy is not None: d = nrm(M[:3, :3] @ np.asarray(boy, float)); U = d - (fn @ d)[:, None] * fn; n = np.linalg.norm(U, axis=1, keepdims=True); alt = np.cross(fn, [0, 0, 1.0]); alt = np.where(np.linalg.norm(alt, axis=1, keepdims=True) > .1, alt, [1.0, 0, 0]); U = np.where(n > .15, U / np.maximum(n, 1e-6), nrm(alt)); W = np.cross(fn, U)
            else: U = np.cross([0, 0, 1.0], fn); n = np.linalg.norm(U, axis=1, keepdims=True); U = np.where(n > .05, U / np.maximum(n, 1e-6), [1.0, 0, 0]); W = np.cross(fn, U)
            uv = np.stack([(P * U[:, None]).sum(-1), (P * W[:, None]).sum(-1)], -1) / ol
            if boyali: # 'bez' + ölçü verilmemiş = boyalı ahşap: sıva dokusunun temiz kuşağından düz bir parça
                q = uv * ol / 8.0; mr = q.reshape(-1, 2).mean(0); uv = np.stack([q[..., 0] - mr[0] + (abs(mr[0] * 7.31 + mr[1] * 3.17) % 1), .905 + np.clip(q[..., 1] - mr[1], -.08, .08)], -1)
            elif kay is not None: uv = uv + np.asarray(kay, float)
        else: uv = np.asarray(uv, float).reshape(-1, 3, 2)
        V = P.reshape(-1, 3); ev = lambda f, w: (np.asarray(f(V), float) if callable(f) else np.asarray(f, float).reshape(-1, 3) if w > 1 and np.size(f) == 3 * len(V) and len(V) > 1 else np.tile(np.asarray(f, float), (len(V), 1)) if w > 1 else np.full(len(V), float(f)) if np.isscalar(f) else np.asarray(f, float).ravel())
        C = ev(renk, 3).reshape(-1, 3, 3) * (A([.82, .87, 1.07]) if boyali else 1.0); I = ev(isik, 1).reshape(-1, 3); W_ = ev(ruzgar, 1).reshape(-1, 3)
        s.par.append(dict(P=P[ok], N=NN[ok], U=uv[ok], K=np.full(ok.sum(), KATMAN.index(k)), C=C[ok], I=I[ok], W=W_[ok], lod=lod, g=s.grup)); return s
    # ---- düz parçalar ----
    def dort(s, a, b, c, d, k, bol=None, nu=1, nv=1, **kw):
        """dörtgen a-b-c-d (dışarıdan bakınca saat yönünün tersi), nu x nv bölünür (bol: en çok kaç metrede bir)"""
        a, b, c, d = map(lambda q: np.asarray(q, float), (a, b, c, d))
        if bol: nu = max(nu, math.ceil(max(np.linalg.norm(b - a), np.linalg.norm(c - d)) / bol - .01)); nv = max(nv, math.ceil(max(np.linalg.norm(d - a), np.linalg.norm(c - b)) / bol - .01))
        u = np.linspace(0, 1, nu + 1)[:, None]; G = np.stack([(a + (b - a) * u) * (1 - t) + (d + (c - d) * u) * t for t in np.linspace(0, 1, nv + 1)]); q0, q1, q2, q3 = G[:-1, :-1], G[:-1, 1:], G[1:, 1:], G[1:, :-1]
        return s.ekle(np.concatenate([np.stack([q0, q1, q2], 2).reshape(-1, 3, 3), np.stack([q0, q2, q3], 2).reshape(-1, 3, 3)]), k, **kw)
    def kutu(s, x0, x1, y0, y1, z0, z1, k, yuz='xXyYzZ', bol=None, **kw):
        """eksenlere paralel kutu; yuz: çizilecek yüzler (küçük harf eksi yön)"""
        F = dict(x=((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)), X=((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)), y=((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)), Y=((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)), z=((x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)), Z=((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)))
        for f in yuz: s.dort(*F[f], k, bol=bol, **kw)
        return s
    def ob(s, x, y, z, en, der, yuk, k, **kw): return s.kutu(x - en / 2, x + en / 2, y - der / 2, y + der / 2, z, z + yuk, k, **kw)
    def pkutu(s, x0, x1, y0, y1, z0, z1, k, pah=.05, **kw):
        """kenarları kırık kutu (44 üçgen): iri taş, sandık, basamak"""
        global _pahidx
        from scipy.spatial import ConvexHull
        L = []
        for sx in (0, 1):
            for sy in (0, 1):
                for sz in (0, 1):
                    for e in range(3): L.append((sx, sy, sz, e))
        def V(h): return A([[(x1 - x0) * sx + (0 if e == 0 else (h if sx == 0 else -h)) + x0, (y1 - y0) * sy + (0 if e == 1 else (h if sy == 0 else -h)) + y0, (z1 - z0) * sz + (0 if e == 2 else (h if sz == 0 else -h)) + z0] for sx, sy, sz, e in L])
        if _pahidx is None:
            U = A([[sx * 2 - 1 + (0 if e == 0 else (.2 if sx == 0 else -.2)), sy * 2 - 1 + (0 if e == 1 else (.2 if sy == 0 else -.2)), sz * 2 - 1 + (0 if e == 2 else (.2 if sz == 0 else -.2))] for sx, sy, sz, e in L]); H = ConvexHull(U, qhull_options='Qt'); F = H.simplices.copy()
            for i, f in enumerate(F):
                n = np.cross(U[f[1]] - U[f[0]], U[f[2]] - U[f[0]])
                if n @ U[f].mean(0) < 0: F[i] = f[::-1]
            _pahidx = F
        return s.ekle(V(pah)[_pahidx], k, **kw)
    def kabuk_(s, nok, k, yumusak=False, **kw):
        """noktaların dışbükey kabuğu (kaya, çuval, moloz)"""
        from scipy.spatial import ConvexHull
        nok = np.asarray(nok, float); H = ConvexHull(nok); F = H.simplices.copy(); m = nok[H.vertices].mean(0)
        for i, f in enumerate(F):
            if np.cross(nok[f[1]] - nok[f[0]], nok[f[2]] - nok[f[0]]) @ (nok[f].mean(0) - m) < 0: F[i] = f[::-1]
        P = nok[F]; N = None
        if yumusak: vn = np.zeros_like(nok); fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); [np.add.at(vn, F[:, j], fn) for j in range(3)]; N = nrm(vn)[F]
        return s.ekle(P, k, N=N, **kw)
    def tas_(s, x, y, z, r, k='tas', bas=.75, tohum=0, n=16, **kw):
        """yuvarlakça taş: r yarıçap (sayı ya da üçlü)"""
        q = np.random.default_rng(int(tohum * 977 + x * 31 + y * 17) % 2**31); i = np.arange(n) + .5; ph = np.arccos(1 - 2 * i / n); th = np.pi * (1 + 5**.5) * i; D = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph) * bas], 1) * q.uniform(.82, 1.12, (n, 1)); return s.kabuk_(D * np.asarray(r, float) + A([x, y, z]), k, **kw)
    # ---- kirişler ----
    def kiris(s, p0, p1, en=.2, yuk=.2, ust=(0, 0, 1), k='kiris', uc=True, yan='abcd', bol=None, **kw):
        """p0'dan p1'e serbest kiriş. yan: a alt, b ust, c sol, d sağ. uc: iki uç yüzü"""
        p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = nrm(p1 - p0); u = np.asarray(ust, float); u = u - d * (u @ d)
        if np.linalg.norm(u) < 1e-3: u = np.cross(d, [1.0, 0, 0])
        u = nrm(u); w = np.cross(d, u); e, h = w * en / 2, u * yuk / 2; kw.setdefault('kay', tuple(s.r.random(2))); kw.setdefault('boy', d); L = np.linalg.norm(p1 - p0); nu = max(1, math.ceil(L / bol - .01)) if bol else 1
        F = dict(b=(p0 - e + h, p0 + e + h, p1 + e + h, p1 - e + h), a=(p0 + e - h, p0 - e - h, p1 - e - h, p1 + e - h), c=(p0 - e - h, p0 - e + h, p1 - e + h, p1 - e - h), d=(p0 + e + h, p0 + e - h, p1 + e - h, p1 + e + h))
        for f in yan: q = F[f]; s.dort(q[0], q[1], q[2], q[3], k, nv=nu, **kw) if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), (q[0] + q[1]) / 2 - p0) > 0 else s.dort(q[1], q[0], q[3], q[2], k, nv=nu, **kw)
        if uc:
            for p, sg in ((p0, -1), (p1, 1)): q = (p - e - h, p + e - h, p + e + h, p - e + h); q = q if np.dot(np.cross(q[1] - q[0], q[2] - q[0]), d) * sg > 0 else q[::-1]; s.dort(*q, k, **kw)
        return s
    def cita(s, x0, z0, x1, z1, en=.2, cik=.06, y=0.0, k='kiris', uc=False, yalin=False, **kw):
        """duvar yüzüne (y düzlemi, dışarı -y) yapışık ahşap çıta: ön yüz + iki yan (6 üçgen)"""
        a, b = A([x0, y, z0], float), A([x1, y, z1], float); d = nrm(b - a); w = A([-d[2], 0, d[0]]) * en / 2; o = A([0, -cik, 0]); kw.setdefault('kay', tuple(s.r.random(2))); kw.setdefault('boy', d)
        Q = [(a - w + o, b - w + o, b + w + o, a + w + o), (a - w, b - w, b - w + o, a - w + o), (a + w + o, b + w + o, b + w, a + w)]
        if yalin: Q = Q[:1]
        if uc: Q += [(a + w + o, a + w, a - w, a - w + o), (b - w + o, b - w, b + w, b + w + o)]
        for q in Q: s.dort(*q, k, **kw)
        return s
    # ---- döndürme ve boru ----
    def cevir(s, prof, seg=16, k='siva', merkez=(0, 0, 0), alt=False, ust=False, duz=False, boyuna=False, a0=0.0, a1=360.0, yum=(), vv=None, **kw):
        """profil [(r, z)...] z ekseninde döner, alttan üste. duz: yüzleri düz (çokgen kule). yum: birleşimi yumuşak kalacak profil köşeleri"""
        n = len(prof); R = A([p[0] for p in prof], float); Z = A([p[1] for p in prof], float); tam = abs(a1 - a0) >= 359.9; th = np.radians(np.linspace(a0, a1, seg + 1)); cs = np.cos(th); sn_ = np.sin(th)
        if tam: cs[-1], sn_[-1] = cs[0], sn_[0]
        ol = kw.pop('uvo', None) or OLCEK[k]; rm = max(R.max() * .5 + R.mean() * .5, .05); tur = max(1, round(2 * math.pi * rm / ol)) / (2 * math.pi) if tam else rm / ol; sL = np.concatenate([[0], np.cumsum(np.hypot(np.diff(R), np.diff(Z)))]) / ol if vv is None else A(vv, float); P, N, UV = [], [], []; mm = np.asarray(merkez, float)
        sn = [nrm(A([Z[i + 1] - Z[i], 0, -(R[i + 1] - R[i])])) for i in range(n - 1)]
        for i in range(n - 1):
            n0 = nrm(sn[i] + sn[i - 1]) if i in yum and i > 0 else sn[i]; n1 = nrm(sn[i] + sn[i + 1]) if (i + 1) in yum and i + 1 < n - 1 else sn[i]
            for j in range(seg):
                t0, t1 = th[j], th[j + 1]; cc = {t0: (cs[j], sn_[j]), t1: (cs[j + 1], sn_[j + 1])}; c = lambda t, r, z: A([cc[t][0] * r, cc[t][1] * r, z]) + mm; m = lambda t, q: A([math.cos(t) * q[0], math.sin(t) * q[0], q[2]]); tm = (t0 + t1) / 2
                q = [c(t0, R[i], Z[i]), c(t1, R[i], Z[i]), c(t1, R[i + 1], Z[i + 1]), c(t0, R[i + 1], Z[i + 1])]; nn = [m(tm, sn[i])] * 4 if duz else [m(t0, n0), m(t1, n0), m(t1, n1), m(t0, n1)]; uu = [(t0 * tur, sL[i]), (t1 * tur, sL[i]), (t1 * tur, sL[i + 1]), (t0 * tur, sL[i + 1])]
                if boyuna: uu = [(b, a) for a, b in uu]
                for f in ((0, 1, 2), (0, 2, 3)):
                    if (R[i] < 1e-6 and f == (0, 1, 2)) or (R[i + 1] < 1e-6 and f == (0, 2, 3)): continue
                    P.append([q[a] for a in f]); N.append([nn[a] for a in f]); UV.append([uu[a] for a in f])
        s.ekle(P, k, N=N, uv=UV, **kw)
        for var, i, sg in ((alt, 0, -1), (ust, n - 1, 1)):
            if var:
                p = [(math.cos(t) * R[i] + mm[0], math.sin(t) * R[i] + mm[1], Z[i] + mm[2]) for t in th[:-1]]; F = [(0, j, j + 1) for j in range(1, seg - 1)]; s.ekle([[p[a] for a in (f if sg > 0 else f[::-1])] for f in F], k, **kw)
        return s
    def boru(s, nok, r, seg=6, k='kiris', kapak=(True, True), boyuna=True, duz=False, **kw):
        """noktalar boyunca boru (halat, kütük, dal, mahya)"""
        P = np.asarray(nok, float); n = len(P); R = np.full(n, r, float) if np.isscalar(r) else np.asarray(r, float); up = None; H, Nn = [], []; ol = OLCEK[k]
        for i in range(n):
            d = nrm(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]); u = np.cross(d, [0, 0, 1.0]) if up is None else up - d * (up @ d)
            if np.linalg.norm(u) < 1e-3: u = np.cross(d, [1.0, 0, 0])
            u = nrm(u); up = u; w = np.cross(d, u); a = np.arange(seg + 1) / seg * 2 * math.pi; q = np.cos(a)[:, None] * u + np.sin(a)[:, None] * w; Nn.append(q); H.append(P[i] + q * R[i])
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / ol; tu = max(1, round(2 * math.pi * R.mean() / ol)) if R.mean() * 6.28 > ol * .5 else 2 * math.pi * R.mean() / ol; k0 = s.r.random(2); T_, N_, U_ = [], [], []
        for i in range(n - 1):
            for j in range(seg):
                q = [H[i][j], H[i][j + 1], H[i + 1][j + 1], H[i + 1][j]]; m = [Nn[i][j], Nn[i][j + 1], Nn[i + 1][j + 1], Nn[i + 1][j]]; uu = [(L[i], j / seg * tu), (L[i], (j + 1) / seg * tu), (L[i + 1], (j + 1) / seg * tu), (L[i + 1], j / seg * tu)]; uu = uu if boyuna else [(b, a) for a, b in uu]
                if duz: mm = nrm(m[0] + m[1]); m = [mm] * 4
                for f in ((0, 1, 2), (0, 2, 3)): T_.append([q[a] for a in f]); N_.append([m[a] for a in f]); U_.append([(uu[a][0] + k0[0], uu[a][1] + k0[1]) for a in f])
        T_ = np.asarray(T_)
        if (np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]) * np.asarray(N_).mean(1)).sum() < 0: T_ = T_[:, ::-1]; N_ = np.asarray(N_)[:, ::-1]; U_ = np.asarray(U_)[:, ::-1]
        s.ekle(T_, k, N=N_, uv=U_, **kw)
        for var, i in zip(kapak, (0, n - 1)):
            if var:
                d = nrm(P[min(i + 1, n - 1)] - P[max(i - 1, 0)]) * (1 if i else -1); f = [[H[i][0], H[i][j], H[i][j + 1]] for j in range(1, seg - 1)]; f = [q if np.cross(q[1] - q[0], q[2] - q[0]) @ d > 0 else q[::-1] for q in f]; s.ekle(f, k, **kw)
        return s
    # ---- çokgenler ----
    def cek(s, poly, y0, y1, k, on=True, arka=False, yan=True, atla=(), yank=None, yanyum=False, **kw):
        """xz düzleminde çokgen (önden bakınca saat yönünün tersi), y0 (ön) ile y1 (arka) arasında. atla: çizilmeyecek kenar numaraları"""
        p = [tuple(map(float, q)) for q in poly]
        if sum(p[i - 1][0] * p[i][1] - p[i][0] * p[i - 1][1] for i in range(len(p))) < 0: p = p[::-1]
        F = kulak(p)
        if on: s.ekle([[(p[a][0], y0, p[a][1]) for a in f] for f in F], k, **kw)
        if arka: s.ekle([[(p[a][0], y1, p[a][1]) for a in f[::-1]] for f in F], k, **kw)
        if yan:
            ky = dict(kw); n = len(p)
            for i in range(n):
                if i in atla: continue
                a, b = p[i], p[(i + 1) % n]; s.dort((a[0], y0, a[1]), (a[0], y1, a[1]), (b[0], y1, b[1]), (b[0], y0, b[1]), yank or k, **ky)
        return s
    # ---- çarpışma ----
    def _c(s, d, ustu, ince): d.update({} if ustu else {'at': 1}); d.update({'ince': 1} if ince else {}); s.carp.append({k: (round(float(v), 3) if not isinstance(v, str) else v) for k, v in d.items()})
    def _cy(s, x, y): p = s.nokta(x, y, 0); return p[0], p[1], p[2], math.degrees(math.atan2(s.M[1, 0], s.M[0, 0]))
    def carp_kutu(s, x, y, en_x, en_y, z0, z1, dondur=0, ustu=True, ince=False): X, Y_, Z, a = s._cy(x, y); s._c(dict(t='k', x=X, z=-Y_, hx=en_x / 2, hz=en_y / 2, a=math.radians(dondur + a), y0=z0 + Z, y1=z1 + Z), ustu, ince)
    def carp_silindir(s, x, y, r, z0, z1, ustu=True, ince=False): X, Y_, Z, a = s._cy(x, y); s._c(dict(t='s', x=X, z=-Y_, r=r, y0=z0 + Z, y1=z1 + Z), ustu, ince)
    def carp_rampa(s, x, y, en_x, en_y, z0, z_on, z_arka, dondur=0, ince=False): X, Y_, Z, a = s._cy(x, y); s._c(dict(t='r', x=X, z=-Y_, hx=en_x / 2, hz=en_y / 2, a=math.radians(dondur + a), y0=z0 + Z, y1=z_arka + Z, y2=z_on + Z), True, ince)
    # ---- pişmiş lamba ışığı ----
    def isikla(s, x, y, z, r=4.5, g=.8, tur='s'):
        """duvarlara pişen lamba ışığı. tur: 's' toprağın sahibinin rengi (sokak feneri), 'a' hep kehribar (pencere, ocak)"""
        p = s.nokta(x, y, z); s.lam.append((float(p[0]), float(p[1]), float(p[2]), r, g, tur))
    def _bol(s, p, kat=1.0):
        """lambaya yakın uzun kenarları böl (karar yalnız kenara bağlı: komşu yüzler aynı yerden bölünür, çatlak olmaz)"""
        L = A([q[:4] for q in s.lam]); T = {k: p[k] for k in 'PNUCIW'}; K = p['K']; n0 = len(K)
        if not len(L) or not len(K) or KATMAN[K[0]] not in ('tas', 'siva', 'tahta', 'blok', 'kaldirim', 'mermer') or p['I'].max() > 0: return p
        for it in range(5):
            P = T['P']; m = (P + np.roll(P, -1, 1)) / 2; u = np.linalg.norm(P - np.roll(P, -1, 1), axis=2); d = np.linalg.norm(m[:, :, None] - L[None, None, :, :3], axis=3); yk = d - L[None, None, :, 3]; j = yk.argmin(2); dm = np.take_along_axis(d, j[..., None], 2)[..., 0]; E = (np.take_along_axis(yk, j[..., None], 2)[..., 0] < 0) & (u > (np.maximum(1.05, .62 + .46 * dm)) * kat); c = E.sum(1)
            if not c.any(): break
            out = {k: [T[k][c == 0]] for k in T}; ko = [K[c == 0]]
            for nn in (1, 2, 3):
                ix = np.where(c == nn)[0]
                if not len(ix): continue
                if nn == 1: rot = E[ix].argmax(1)
                elif nn == 2: rot = ((~E[ix]).argmax(1) + 1) % 3
                else: rot = np.zeros(len(ix), int)
                q = {k: np.stack([T[k][ix, (rot + i) % 3] for i in range(3)], 1) for k in T}; o = lambda k, a, b: (q[k][:, a] + q[k][:, b]) / 2
                for k in T:
                    a, b, c_ = q[k][:, 0], q[k][:, 1], q[k][:, 2]; ab, bc, ca = o(k, 0, 1), o(k, 1, 2), o(k, 2, 0); S = {1: [(a, ab, c_), (ab, b, c_)], 2: [(ab, b, bc), (a, ab, bc), (a, bc, c_)], 3: [(a, ab, ca), (ab, b, bc), (ca, bc, c_), (ab, bc, ca)]}[nn]; out[k] += [np.stack(t, 1) for t in S]
                ko += [K[ix]] * {1: 2, 2: 3, 3: 4}[nn]
            T = {k: np.concatenate(v) for k, v in out.items()}; K = np.concatenate(ko)
        r = dict(p); r.update(T); r['K'] = K; r['N'] = nrm(r['N']); return r
    def _isik(s, B):
        """köşe başına lamba katkısı + üçgen başına kehribar işareti"""
        import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
        for p in B: p['A'] = np.zeros(len(p['K']), bool)
        if not s.lam: return B
        BP = np.concatenate([p['P'] for p in B if p['lod'] != 'x']); t = BVHTree.FromPolygons([Vector(v) for v in BP.reshape(-1, 3)], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(BP))])
        for p in B:
            if p['I'].max(initial=0) > 0 or p.get('isiksiz'): continue
            V, N = p['P'].reshape(-1, 3), p['N'].reshape(-1, 3); top = {'s': np.zeros(len(V)), 'a': np.zeros(len(V))}
            for x, y, z, r, g, tur in s.lam:
                D = A([x, y, z]) - V; d = np.linalg.norm(D, axis=1); ix = np.where(d < r)[0]
                for i in ix:
                    l = D[i] / max(d[i], 1e-4); c = float(N[i] @ l)
                    if c < -.25: continue
                    v = g * max(0, c * .75 + .25) * (1 - (d[i] / r) ** 2) ** 2
                    if v < .012: continue
                    if d[i] > .55 and t.ray_cast(Vector(V[i] + N[i] * .05), Vector(l), d[i] - .5)[0] is not None: continue
                    top[tur][i] += v
            a, b = top['a'].reshape(-1, 3), top['s'].reshape(-1, 3); Q = p['P']; ek = np.linalg.norm(Q - np.roll(Q, -1, 1), axis=2).argmax(1); ii = np.arange(len(Q)); k = a[ii, ek] + a[ii, (ek + 1) % 3] > b[ii, ek] + b[ii, (ek + 1) % 3]; k = k if p.get('g') is None else np.full(len(Q), p['g'][1] == 'a'); p['I'] = np.clip(np.where(k[:, None], a + b * .3, b + a * .3), 0, .95); p['A'] = k
        return B
    # ---- bitirme ----
    def bukul(s, siddet=.05, olcek=3.2, tohum=0, yat=(0, 0), ek=None):
        """bütün parçaları aynı gürültüyle eğ: eski, el yapımı dursun. yat: metre başına yana yatma (x, y)"""
        q = np.random.default_rng(900 + tohum); G = q.normal(size=(17, 17, 17, 3)); G[16] = G[0]; G[:, 16] = G[:, 0]; G[:, :, 16] = G[:, :, 0]; from scipy.ndimage import map_coordinates
        def f(V):
            W = (V / olcek) % 16; D = np.stack([map_coordinates(G[..., c], W.T, order=1, mode='wrap') for c in range(3)], 1) * siddet; h = np.clip(V[:, 2:3], 0, None); D *= np.clip(.25 + h / 3, 0, 1); D[:, 0] += h[:, 0] * yat[0]; D[:, 1] += h[:, 0] * yat[1]; return V + D
        s._f = f
        for p in s.par: p['P'] = f(p['P'].reshape(-1, 3)).reshape(-1, 3, 3); p['P'] = ek(p['P'].reshape(-1, 3)).reshape(-1, 3, 3) if ek else p['P']
        return f
    def ucgen(s, lv): return sum(len(p['P']) for p in s.par if p['lod'] == 'h' or p['lod'] == str(lv))
    def _ao(s, P, N, BP, ornek, uzak, ofs):
        import bpy; from mathutils.bvhtree import BVHTree; from mathutils import Vector
        t = BVHTree.FromPolygons([Vector(v) for v in BP.reshape(-1, 3)], [(i * 3, i * 3 + 1, i * 3 + 2) for i in range(len(BP))]); r = np.random.default_rng(1); D = r.normal(size=(ornek, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); DV = [Vector(d) for d in D]; DE = [Vector(-d) for d in D]; out = np.empty(len(P)); memo = {}
        for i in range(len(P)):
            key = (*np.round(P[i], 2), *np.round(N[i], 1)); v = memo.get(key)
            if v is None:
                n = N[i]; o = Vector(P[i] + n * ofs); C = D @ n; h = w = 0.0
                for j in range(ornek):
                    c = C[j]; d = DV[j]
                    if c < 0: c = -c; d = DE[j]
                    if c < .08: continue
                    dz = d[2]; q = c * (1.0 if dz > -.2 else .55); w += q; hit = t.ray_cast(o, d, uzak)
                    if hit[0] is None: h += q if dz > -.2 else q * .7
                    else: h += q * min(1, hit[3] / uzak) ** 1.5 * .6
                v = memo[key] = h / max(w, 1e-6)
            out[i] = v
        return out
    def yaz(s, out='cikti', ao=True, zemin=0.0, ornek=44, uzak=5.0, bol=60000, kopyala=True, ao_taban=.30, bolkat=1.0, hassas=.0016, uvh=1 / 900):
        """zemin: AO için yer düzlemi kotu (None = yok); hassas: konum yuvarlama adımı (m), uvh: doku adımı; büyük yapılarda kabası dosyayı küçültür (adımlar ikinin kuvvetine yuvarlanır, daha iyi sıkışır)"""
        os.makedirs(out, exist_ok=True); blob = bytearray(); H = dict(ad=s.ad, lod=[], ek=s.ek, carp=s.carp); bilgi = []
        def add(a):
            o = len(blob); b = a.tobytes(); blob.extend(b + b'\0' * (-len(b) % 4)); return o
        iki = any(p['lod'] in '01' for p in s.par)
        for lv in range(2 if iki else 1):
            B = s._isik([s._bol(p, bolkat if lv == 0 else 1.75 * bolkat) for p in s.par if p['lod'] == 'h' or p['lod'] == str(lv)]); K4 = np.repeat(np.concatenate([p['A'] for p in B]), 3); P = np.concatenate([p['P'] for p in B]).reshape(-1, 3); N = np.concatenate([p['N'] for p in B]).reshape(-1, 3); U = np.concatenate([p['U'] for p in B]).reshape(-1, 2); K = np.repeat(np.concatenate([p['K'] for p in B]), 3); C = np.concatenate([p['C'] for p in B]).reshape(-1, 3); I = np.concatenate([p['I'] for p in B]).ravel(); W = np.concatenate([p['W'] for p in B]).ravel(); BP = P.reshape(-1, 3, 3)
            if zemin is not None: g = 60.0; BP = np.concatenate([BP, [[(-g, -g, zemin), (g, -g, zemin), (g, g, zemin)], [(-g, -g, zemin), (g, g, zemin), (-g, g, zemin)]]])
            C = np.minimum(np.round(np.clip(C * 200, 0, 255) / 5) * 5, 255); I = np.round(np.clip(I, 0, 1) * 51) * 5; W = np.round(np.clip(W, 0, 1) * 51) * 5; dil = []; n = len(P)
            for s0 in range(0, n, bol // 3 * 3):
                sl = slice(s0, s0 + bol // 3 * 3); key = np.concatenate([np.round(P[sl] * 500), np.round(N[sl] * 50), np.round(U[sl] * 512), K[sl][:, None], C[sl], I[sl][:, None], W[sl][:, None], K4[sl][:, None]], 1).astype('i4'); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); sr = np.argsort(fi); yr = np.empty(len(sr), int); yr[sr] = np.arange(len(sr)); fi, inv = fi[sr], yr[inv.ravel()]; q = lambda a: a[sl][fi]; p_, n_, u_ = q(P), nrm(q(N)), q(U); x = np.stack([p_[:, 0], p_[:, 2], -p_[:, 1]], 1); y = np.stack([n_[:, 0], n_[:, 2], -n_[:, 1]], 1); lo, hi = x.min(0), x.max(0); sc = float((hi - lo).max()); um = float(abs(u_).max()) or 1.0; m = len(x); ps = max(1, int(round(hassas / (sc / 65535)))); us = max(1, int(round(uvh / (um / 32767)))); ps, us = (2 ** round(math.log2(ps)), 2 ** round(math.log2(us))) if hassas > .0016 else (ps, us); a_ = s._ao(p_, n_, BP, ornek, uzak, .025) if ao else np.ones(m); a_ = ao_taban + (1 - ao_taban) * a_; inv = inv.ravel()
                dil.append(dict(v=m, t=len(inv) // 3, min=[round(float(v), 4) for v in lo], max=[round(float(v), 4) for v in hi], olcek=sc, uv=um, pos=add(np.concatenate([np.round((x - lo) / sc * 65535 / ps) * ps, np.zeros((m, 1))], 1).clip(0, 65535).astype('<u2')), nor=add(np.concatenate([np.round(y * 127), np.zeros((m, 1))], 1).astype('i1')), tex=add((np.round(u_ / um * 32767 / us) * us).clip(-32767, 32767).astype('<i2')), ren=add(np.concatenate([q(C), (np.round(np.clip(a_, 0, 1) * 51) * 5)[:, None]], 1).astype('u1')), kat=add(np.stack([q(K), q(W), q(I), np.where(q(K4), 0, 255)], 1).astype('u1')), ix=add(inv.astype('<u2')))); bilgi.append(f"LOD{lv} {len(inv) // 3} üçgen {m} köşe")
            H['lod'].append(dil)
        open(f'{out}/{s.ad}.bin', 'wb').write(bytes(blob)); json.dump(H, open(f'{out}/{s.ad}.json', 'w'), separators=(',', ':')); print(f"  {s.ad}: {' | '.join(bilgi)} | {len(blob) / 1024:.0f} KB, gz {len(__import__('gzip').compress(bytes(blob), 9)) / 1024:.0f} KB | çarpışma {len(s.carp)}")
        if kopyala:
            for u in ('json', 'bin'): open(f'{GAME}veri/{s.ad}.{u}', 'wb').write(open(f'{out}/{s.ad}.{u}', 'rb').read())
        return H
