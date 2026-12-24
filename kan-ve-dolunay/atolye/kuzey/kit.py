"""Kuzeyin taş yapıları için küçük kit. Parçalar numpy ağı (V, F, U), hepsi katman/renk/ışık kümesine toplanır, tek dosyaya yazılır.
Koordinat: Blender (x doğu, y kuzey, z yukarı, -y ön). Çıktı biçimi bl_lib/statik.py ile aynı; farkı: her ayrıntı düzeyi ayrı kurulur, köşe rengi işlevle boyanır, AO uzağı ayarlanır."""
import sys, math, json, os, time
sys.path.insert(0, 'bl_lib')
import numpy as np, bpy, sahne, rig, statik as st
from mathutils import noise, Vector
from mathutils.bvhtree import BVHTree
PI = math.pi
class Ag:
    """V: (n,3), F: köşe listeleri, U: yüz köşelerine doku (F ile aynı biçimde) ya da None = kendiliğinden"""
    __slots__ = ('V', 'F', 'U')
    def __init__(s, V, F, U=None): s.V = np.asarray(V, float).reshape(-1, 3); s.F = F; s.U = U
def topla(*ms):
    ms = [m for q in ms for m in (q if isinstance(q, (list, tuple)) else [q]) if m is not None and len(m.F)]
    if not ms: return Ag(np.zeros((0, 3)), [])
    V, F, U, b = [], [], [], 0; uv = any(m.U is not None for m in ms)
    for m in ms:
        V.append(m.V); F += [tuple(i + b for i in f) for f in m.F]; b += len(m.V)
        if uv: assert m.U is not None, 'uv karisik'; U += list(m.U)
    return Ag(np.concatenate(V), F, U if uv else None)
def don(m, a, ox=0, oy=0):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); V = m.V.copy(); x, y = V[:, 0] - ox, V[:, 1] - oy; V[:, 0], V[:, 1] = x * c - y * s + ox, x * s + y * c + oy; return Ag(V, m.F, m.U)
def kay(m, x=0, y=0, z=0): return Ag(m.V + [x, y, z], m.F, m.U)
def olcek(m, k): return Ag(m.V * np.asarray(k, float), m.F, m.U)
def ters(m): return Ag(m.V, [tuple(f)[::-1] for f in m.F], [tuple(u)[::-1] for u in m.U] if m.U is not None else None)
def ayna(m): V = m.V.copy(); V[:, 0] *= -1; return ters(Ag(V, m.F, m.U))
def bok(m, f): return Ag(f(m.V.copy()), m.F, m.U)
def egrit(m, siddet=.05, olc=1.5, tohum=0):
    """köşeleri gürültüyle oynat (aynı yerdeki köşeler birlikte oynar, çatlamaz)"""
    q = Vector((tohum * 7.3, tohum * 3.1, tohum * 5.7)); V = m.V.copy()
    for i, v in enumerate(m.V): V[i] += np.array(noise.noise_vector(Vector(v) / olc + q)) * siddet
    return Ag(V, m.F, m.U)
def yukari(m):
    """bütün yüzleri yukarı baktır (düz döşeme desenleri için)"""
    F = []
    for f in m.F:
        q = m.V[list(f)]; n = np.zeros(3)
        for i in range(len(f)): n += np.cross(q[i], q[(i + 1) % len(f)])
        F.append(tuple(f) if n[2] >= 0 else tuple(f)[::-1])
    return Ag(m.V, F, m.U)
def tahtauv(m, eksen=0, tohum=0, bant=6, olc=2.0):
    """her kutu tek bir tahta görünsün: 'tahta' dokusunun bir bandı enine, damar boyuna (eksen 0: x, 1: y boyunca uzanan tahta)"""
    r = np.random.default_rng(tohum); k = int(r.integers(bant)); of = r.random(); V = m.V; o = 1 - eksen; b0, b1 = V[:, o].min(), V[:, o].max(); U = []
    for f in m.F:
        q = V[list(f)]; n = np.abs(np.cross(q[1] - q[0], q[2] - q[0])); e = int(np.argmax(n)); t = (q[:, o] - b0) / max(b1 - b0, 1e-6) if e != o else (q[:, 2] - V[:, 2].min()) / 2.0; U.append(tuple(((k + .05 + .90 * a) / bant, (b / olc + of) if e != eksen else c / olc + of) for a, b, c in zip(t, q[:, eksen], q[:, 2])))
    return Ag(m.V, m.F, U)
def cog(m, yer):
    """[(x,y,z,dönme°,ölçek)] kopyalar, tek ağ"""
    L = []
    for q in yer: x, y, z, a, k = (tuple(q) + (0, 1)[len(q) - 3:])[:5] if len(q) < 5 else q[:5]; n = olcek(m, k) if k != 1 else m; L.append(kay(don(n, a) if a else n, x, y, z))
    return topla(L)
# ---- temel biçimler ----
def loft(R, alt=False, ust=False, uv=None, kapali=True):
    """aynı sayıda köşesi olan halkaları (saat yönünün tersi, alttan üste) birleştir. uv: (u listesi k+1, v listesi halka)"""
    R = [np.asarray(r, float) for r in R]; k = len(R[0]); V = np.concatenate(R); F, U = [], []; n = k if kapali else k - 1
    for i in range(len(R) - 1):
        for j in range(n):
            q = (j + 1) % k; F.append((i * k + j, i * k + q, (i + 1) * k + q, (i + 1) * k + j))
            if uv: u, v = uv; U.append(((u[j], v[i]), (u[j + 1], v[i]), (u[j + 1], v[i + 1]), (u[j], v[i + 1])))
    def kap(b, t):
        f = tuple(range(b, b + k)); f = f if t else f[::-1]; F.append(f)
        if uv: U.append(tuple((V[i][0] / 2.4, V[i][1] / 2.4) for i in f))
    if alt: kap(0, False)
    if ust: kap((len(R) - 1) * k, True)
    return Ag(V, F, U if uv else None)
def torna(prof, seg, x=0, y=0, faz=0, alt=False, ust=False, olc=2.4, uv=True, bel=None, r_uv=None, tam=None):
    """profil [(r, z)] döndür. uv: silindirik (dikişsiz). bel(z)->(dx,dy) eğiklik. tam: çevredeki doku tekrarı"""
    R = []; L = [0.0]
    for i, (r, z) in enumerate(prof):
        dx, dy = bel(z) if bel else (0, 0); a = (np.arange(seg) + faz) / seg * 2 * PI; R.append(np.stack([x + dx + r * np.cos(a), y + dy + r * np.sin(a), np.full(seg, z)], 1))
        if i: L.append(L[-1] + math.hypot(r - prof[i - 1][0], z - prof[i - 1][1]))
    if not uv: return loft(R, alt, ust)
    rm = r_uv or max(p[0] for p in prof); t = tam or max(1, round(2 * PI * rm / olc)); return loft(R, alt, ust, ([t * j / seg for j in range(seg + 1)], [(prof[0][1] + l) / olc for l in L]))
def dik(wx, wy, pah=0):
    """köşeleri kırık dikdörtgen çevre (saat yönünün tersi)"""
    x, y = wx / 2, wy / 2
    if not pah: return np.array([(-x, -y), (x, -y), (x, y), (-x, y)], float)
    p = min(pah, x * .9, y * .9); return np.array([(-x + p, -y), (x - p, -y), (x, -y + p), (x, y - p), (x - p, y), (-x + p, y), (-x, y - p), (-x, -y + p)], float)
def direk(wx, wy, prof, pah=0, alt=False, ust=True, x=0, y=0, a=0, bol=0):
    """dikdörtgen kesitli direk/kutu. prof: [(z, taşma)] taşma: her yana ek genişlik. bol: dikey bölme (AO için)"""
    P = []
    for i, (z, g) in enumerate(prof):
        if i and bol and z - prof[i - 1][0] > bol * 1.4:
            z0, g0 = prof[i - 1]; n = int(round((z - z0) / bol)); P += [(z0 + (z - z0) * k / n, g0 + (g - g0) * k / n) for k in range(1, n)]
        P.append((z, g))
    R = [np.concatenate([dik(max(.01, wx + 2 * g), max(.01, wy + 2 * g), pah), np.full((8 if pah else 4, 1), z)], 1) for z, g in P]; m = loft(R, alt, ust); return kay(don(m, a) if a else m, x, y, 0)
def kutu(x, y, z0, z1, wx, wy, a=0, alt=False, ust=True, pah=0, tpah=0, bol=0, kon=0):
    """kutu; tpah: üst kenar kırma, kon: yukarı doğru daralma (m, her yana)"""
    pr = [(z0, 0), (z1 - tpah, -kon)] + ([(z1, -kon - tpah)] if tpah else []); return direk(wx, wy, pr, pah, alt, ust, x, y, a, bol)
def profil(P, w, x=0):
    """(y,z) çokgenini (saat yönünün tersi, sağdan +x'ten bakınca) x boyunca w genişliğinde uzat; ortası x"""
    P = np.asarray(P, float); k = len(P); A = np.concatenate([np.full((k, 1), x - w / 2), P], 1); B = np.concatenate([np.full((k, 1), x + w / 2), P], 1); V = np.concatenate([A, B]); F = [tuple(range(k))[::-1], tuple(range(k, 2 * k))] + [(i, (i + 1) % k, (i + 1) % k + k, i + k) for i in range(k)]; return Ag(V, F)
def kemer(a, h, n):
    """yarı açıklık a, yükseliş h: h>a sivri, h=a yuvarlak, h<a basık. n parça; (x, z) dizileri -a..a"""
    if h > a * 1.001:
        R = (a * a + h * h) / (2 * a); c = R - a; m = max(1, n // 2); t = np.linspace(0, math.acos(max(-1, min(1, c / R))), m + 1); x = -(R * np.cos(t) - c); z = R * np.sin(t); return np.concatenate([x, -x[::-1][1:]]), np.concatenate([z, z[::-1][1:]])
    R = (a * a + h * h) / (2 * h); t0 = math.asin(min(1, a / R)); t = np.linspace(-t0, t0, n + 1); return R * np.sin(t), np.maximum(0, R * np.cos(t) - (R - h))
def duvar(W, H, T, ac=(), ust=None, alt=0, bz=3.5, bx=4, arka=True, tepe=True, uc=(True, True), ic=True, tepe_ac=False):
    """x 0..W, y 0..T (ön yüz y=0), z alt..H duvar. ac: [(orta x, yarı açıklık, eşik z, omuz z, yükseliş, parça)], ust: kırık üst çizgi [(x,z)...]"""
    xs = {0.0, float(W)}; E = []
    for (xm, a, z0, zs, h, n) in ac:
        X, Z = kemer(a, h, n); E.append((xm, a, z0, zs, xm + X, zs + Z)); xs |= set(np.round(xm + X, 5).tolist())
    if ust: xs |= {float(p[0]) for p in ust}
    xs = sorted(xs); q = [xs[0]]
    for x in xs[1:]:
        d = x - q[-1]
        if d < 1e-4: continue
        orta = (x + q[-1]) / 2; icte = any(e[0] - e[1] < orta < e[0] + e[1] for e in E); n = 1 if icte else max(1, int(math.ceil(d / bx - .2))); q += [q[-1] + d * k / n for k in range(1, n)] + [x]
    U = (lambda x: float(np.interp(x, [p[0] for p in ust], [p[1] for p in ust]))) if ust else (lambda x: H)
    V, F = [], []
    def yuz(p):
        b = len(V); V.extend(p); F.append(tuple(range(b, b + len(p))))
    def serit(x0, x1, a0, a1, t0, t1):
        """ön ve arka yüzde dikey şerit: alt a0,a1 üst t0,t1"""
        h = max(t0 - a0, t1 - a1)
        if h < .02: return
        n = max(1, int(math.ceil(h / bz - .3)))
        for k in range(n):
            f0, f1 = k / n, (k + 1) / n; zb0, zb1, zt0, zt1 = a0 + (t0 - a0) * f0, a1 + (t1 - a1) * f0, a0 + (t0 - a0) * f1, a1 + (t1 - a1) * f1; yuz([(x0, 0, zb0), (x1, 0, zb1), (x1, 0, zt1), (x0, 0, zt0)])
            if arka: yuz([(x1, T, zb1), (x0, T, zb0), (x0, T, zt0), (x1, T, zt1)])
    for x0, x1 in zip(q[:-1], q[1:]):
        o = (x0 + x1) / 2; e = next((e for e in E if e[0] - e[1] < o < e[0] + e[1]), None); t0, t1 = U(x0), U(x1)
        if e is None: serit(x0, x1, alt, alt, t0, t1)
        else:
            c0, c1 = float(np.interp(x0, e[4], e[5])), float(np.interp(x1, e[4], e[5]))
            if e[2] > alt + .01:
                serit(x0, x1, alt, alt, e[2], e[2])
                if ic: yuz([(x0, 0, e[2]), (x1, 0, e[2]), (x1, T, e[2]), (x0, T, e[2])])
            if t0 > c0 + .01 or t1 > c1 + .01:
                serit(x0, x1, c0, c1, max(t0, c0), max(t1, c1))
                if ic: yuz([(x0, 0, c0), (x0, T, c0), (x1, T, c1), (x1, 0, c1)])
        if tepe: yuz([(x0, 0, t0), (x1, 0, t1), (x1, T, t1), (x0, T, t0)])
    if ic:
        for (xm, a, z0, zs, X, Z) in E:
            zb = max(z0, alt); n = max(1, int(round((zs - zb) / bz)))
            for k in range(n):
                p, r = zb + (zs - zb) * k / n, zb + (zs - zb) * (k + 1) / n
                if r - p > .02: yuz([(xm - a, 0, p), (xm - a, T, p), (xm - a, T, r), (xm - a, 0, r)]); yuz([(xm + a, T, p), (xm + a, 0, p), (xm + a, 0, r), (xm + a, T, r)])
    for s, x in ((0, 0.0), (1, float(W))):
        if not uc[s]: continue
        t = U(x); n = max(1, int(math.ceil((t - alt) / bz - .3)))
        for k in range(n):
            p, r = alt + (t - alt) * k / n, alt + (t - alt) * (k + 1) / n; w = [(x, T, p), (x, 0, p), (x, 0, r), (x, T, r)]; yuz(w if s == 0 else w[::-1])
    return Ag(V, F)
def soge(xm, a, z0, zs, h, n, w, e, y=0, dis=True, ic=False):
    """kemer kaşı: açıklığın çevresinde öne (-y) e kadar taşan w enli bant"""
    X, Z = kemer(a, h, n); P = [(xm - a, z0)] * (zs - z0 > .02) + [(xm + x, zs + z) for x, z in zip(X, Z)] + [(xm + a, z0)] * (zs - z0 > .02); P = np.array(P); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; N = np.stack([-d[:, 1], d[:, 0]], 1)
    if zs - z0 > .02: N[0], N[-1] = (-1, 0), (1, 0); N[1] = (-1, .12); N[-2] = (1, .12)
    O = P + N * w; k = len(P); V, F = [], []
    for p, o in zip(P, O): V += [(p[0], y, p[1]), (p[0], y - e, p[1]), (o[0], y - e, o[1]), (o[0], y, o[1])]
    for i in range(k - 1):
        A, B = i * 4, i * 4 + 4; F.append((A + 1, B + 1, B + 2, A + 2))
        if dis: F.append((A + 2, B + 2, B + 3, A + 3))
        if ic: F.append((A, B, B + 1, A + 1))
    return Ag(V, F)
def soge2(xm, a, z0, zs, h, n, prof, y=0):
    """çok kademeli kemer kaşı. prof: [(dışa kayma, öne çıkma)...] içten dışa"""
    X, Z = kemer(a, h, n); j = zs - z0 > .02; P = np.array([(xm - a, z0)] * j + [(xm + x, zs + z) for x, z in zip(X, Z)] + [(xm + a, z0)] * j); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; N = np.stack([-d[:, 1], d[:, 0]], 1)
    if j: N[0], N[-1] = (-1, 0), (1, 0); N[1] = (-1, .12); N[-2] = (1, .12)
    R = [np.stack([P[:, 0] + N[:, 0] * w, np.full(len(P), y - e), P[:, 1] + N[:, 1] * w], 1) for w, e in prof]; return ters(loft(R[::-1], False, False, None, False)) if True else None
def cam(w, hs, hr, n=4, y=-.05, taban=0):
    """ışıklı pencere camı (tek çokgen), -y'ye bakar; alt orta (0, y, taban)"""
    X, Z = kemer(w / 2, hr, n) if hr > .02 else (np.array([-w / 2, w / 2]), np.array([0, 0.])); P = [(-w / 2, 0), (w / 2, 0)] + [(x, hs + z) for x, z in zip(X[::-1], Z[::-1])]; return Ag([(x, y, z + taban) for x, z in P], [tuple(range(len(P)))])
def mazgal(L, en=1.5, bos=1.1, h=1.5, kal=.7, sivri=.35, y=0, z=0, eksik=(), alt=False):
    """x 0..L boyunca dendanlar; sivri: tepe yüksekliği. eksik: kırık olanların sırası"""
    n = max(1, int(round((L + bos) / (en + bos)))); ad = L / n; e = ad * en / (en + bos); R = []
    for i in range(n):
        if i in eksik: continue
        R.append(direk(e, kal, [(z, 0), (z + h - sivri, 0), (z + h, -min(kal, e) * .36)] if sivri > 0 else [(z, .03), (z + h, -.10)], 0, alt, True, (i + .5) * ad, y))
    return topla(R)
def boruu(P, r, seg=6, uc=True, olc=1.0):
    """yol boyunca boru, r sayı ya da liste"""
    P = np.array(P, float); n = len(P); r = np.full(n, r, float) if np.isscalar(r) else np.array(r, float); R = []; u = None
    for i in range(n):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; u = (np.cross(d, [0, 0, 1.]) if abs(d[2]) < .95 else np.cross(d, [0, 1., 0])) if u is None else u - d * (u @ d); u /= np.linalg.norm(u) + 1e-9; w = np.cross(d, u); a = np.arange(seg) / seg * 2 * PI; R.append(P[i] + (u[None] * np.cos(a)[:, None] + w[None] * np.sin(a)[:, None]) * r[i])
    return loft(R, uc, uc)
def kaya(x, y, z0, z1, r, seg=6, tohum=0, kat=3, dar=.25, egik=(0, 0), basik=1.0, a=0, tepe=.35):
    """bazalt dişi: düzensiz köşeli, yukarı doğru daralan, tepesi eğik kırık"""
    g = np.random.default_rng(tohum); an = (np.arange(seg) + g.uniform(-.28, .28, seg)) / seg * 2 * PI; rr = r * g.uniform(.78, 1.18, seg); R = []; e = g.uniform(-1, 1, 2) * tepe
    for i in range(kat + 1):
        t = i / kat; k = (1 - dar * t) * (1 + (g.uniform(-.07, .07) if 0 < i < kat else 0)); px, py = rr * k * np.cos(an), rr * k * np.sin(an) * basik; z = np.full(seg, z0 + (z1 - z0) * t)
        if i == kat: z = z + (px * e[0] + py * e[1])
        R.append(np.stack([x + px * math.cos(a) - py * math.sin(a) + egik[0] * t, y + px * math.sin(a) + py * math.cos(a) + egik[1] * t, z], 1))
    m = loft(R[:-1] + [R[-1]], False, False); ic = R[-1] * .55 + R[-1].mean(0) * .45; ic[:, 2] += r * .16; return topla(m, loft([R[-1], ic], False, True))
def sancak(w, h, y=-.1, dis=5, boy=.5, dalga=.12):
    """asılı sancak: etek beş yarasa kanadı kemeri. üst orta (0, y, 0), aşağı sarkar; iki yüzlü, hafif dalgalı"""
    P = [(-w / 2, 0)]
    for i in range(dis):
        for t in (0, .28, .72): P.append((-w / 2 + w * (i + t) / dis, -h - (boy if t == 0 else -.10 * boy)))
    P += [(w / 2, -h - boy), (w / 2, 0)]; n = len(P); V = [(x, yy + dalga * math.sin(x * 4 + z) * (z < -.1), z) for yy in (y, y + .02) for x, z in P]; return Ag(V, [tuple(range(n)), tuple(range(n, 2 * n))[::-1]])
def bazalt(x, y, z0, z1, r, seg=6, tohum=0, dar=.10, olc=7.0, tepe=.25, kat=1):
    """bazalt sütunu: altıgen, dik, tepesi eğik; doku iri ölçekli ve silindirik"""
    g = np.random.default_rng(tohum); an = (np.arange(seg) + g.uniform(-.16, .16, seg) + g.random()) / seg * 2 * PI; rr = r * g.uniform(.88, 1.12, seg); e = g.uniform(-1, 1, 2) * tepe; R = []; u0 = g.random(); L = [0]
    for i in range(kat + 1): t = i / kat; k = 1 - dar * t; px, py = rr * k * np.cos(an), rr * k * np.sin(an); R.append(np.stack([x + px, y + py, np.full(seg, z0 + (z1 - z0) * t) + ((px * e[0] + py * e[1]) if i == kat else 0)], 1))
    c = 2 * PI * r / olc; u = [u0 + c * j / seg for j in range(seg + 1)]; m = loft(R, False, False, (u, [(z0 + (z1 - z0) * i / kat) / olc for i in range(kat + 1)])); T = R[-1]; return Ag(np.concatenate([m.V, T]), m.F + [tuple(range(len(m.V), len(m.V) + seg))], m.U + [tuple((p[0] / olc, p[1] / olc) for p in T)])
# ---- toplayıcı ----
class Model:
    def __init__(s, ad, out='cikti'): s.siluet = -1; s.ad, s.out, s.g, s.carp, s.ek, s.esle = ad, out, {}, st.Statik(ad, out), {}, {}
    def koy(s, m, katman, renk=1.0, lv=0, isik=0.0, sert=35, boyuna=False):
        """ağı kümeye ekle. lv: ayrıntı düzeyi (0 yakın, 1 uzak, 2 siluet) ya da düzey listesi"""
        assert katman in st.KATMAN, katman
        if m is None or not len(m.F): return
        if (katman, renk) in s.esle: katman, renk = s.esle[(katman, renk)]
        renk = tuple(np.round(np.broadcast_to(np.asarray(renk, float), 3), 3));
        kt0, rk0 = katman, renk
        for l in (lv if isinstance(lv, (tuple, list)) else (lv,)):
            katman, renk = ('mermer', (1., 1., 1.)) if l == s.siluet and kt0 != 'cam' else (kt0, rk0)
            k = (katman, renk, round(isik, 2), sert, m.U is not None) + ((len(s.g.get(l, {})),) if boyuna else (-1,)); s.g.setdefault(l, {}).setdefault(k, []).append(m)
    def ucgen(s, l=0): return sum(sum(len(f) - 2 for f in m.F) for L in s.g.get(l, {}).values() for m in L)
    def _dizi(s, l):
        """düzeydeki bütün kümeleri üçgen dizisine çevir (Statik._parca ile)"""
        A = []
        for (kat, renk, isik, sert, uvv, boy), L in s.g[l].items():
            m = topla(L); o = sahne.ag('_', m.V, m.F, smooth=False); o.data.update()
            if sert is None: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
            elif sert > 0: st.sec([o]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sert))
            uv = np.array([c for f in m.U for c in f], float) if uvv else None
            A.append(st.Statik._parca(s.carp, dict(o=o, k=kat, renk=renk, boyuna=boy >= 0, detay=False, ruzgar=None, isik=isik, uv=uv))); bpy.data.objects.remove(o)
        return {k: np.concatenate([a[k] for a in A]) for k in 'PNUKCWI'}
    def _ao(s, l, P, N, ornek, uzak, zemin):
        VV, FF, b = [], [], 0
        for L in s.g[l].values():
            for m in L: VV.append(m.V); FF += [tuple(i + b for i in f) for f in m.F]; b += len(m.V)
        if zemin is not None: # yer: ağın çevresinde düz levha ya da kot işlevi
            V = np.concatenate(VV); lo, hi = V.min(0) - 30, V.max(0) + 30; n = 24 if callable(zemin) else 1; gx, gy = np.linspace(lo[0], hi[0], n + 1), np.linspace(lo[1], hi[1], n + 1); q = [(x, y, zemin(x, y) if callable(zemin) else zemin) for y in gy for x in gx]; VV.append(np.array(q)); FF += [(b + j * (n + 1) + i, b + j * (n + 1) + i + 1, b + (j + 1) * (n + 1) + i + 1, b + (j + 1) * (n + 1) + i) for j in range(n) for i in range(n)]
        t = BVHTree.FromPolygons([Vector(v) for v in np.concatenate(VV)], FF); r = np.random.default_rng(1); D = r.normal(size=(ornek, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); Dv = [Vector(d) for d in D]; De = [Vector(-d) for d in D]; out = np.empty(len(P)); memo = {}
        PB, NB = rig.bl(P), rig.bl(N); C = NB @ D.T; ofs = .04
        for i in range(len(P)):
            k = (*np.round(PB[i], 1), *np.round(NB[i], 1)); v = memo.get(k)
            if v is None:
                o = Vector(PB[i] + NB[i] * ofs); h = w = 0.0; ci = C[i]
                for j in range(ornek):
                    c = ci[j]; d = Dv[j]
                    if c < 0: c = -c; d = De[j]
                    if c < .08: continue
                    asagi = d.z < -.2; q = c * (.55 if asagi else 1.0); w += q; hit = t.ray_cast(o, d, uzak)[3]
                    if hit is None: h += q * (.7 if asagi else 1)
                    else: h += q * min(1, hit / uzak) ** 1.4 * .62
                v = memo[k] = h / max(w, 1e-6)
            out[i] = v
        return out
    def yaz(s, duzeyler=((0,), (1,)), ao=32, uzak=9.0, zemin=0.0, boya=None, ao_taban=.12, ad=None, ek=None, lod_ek=None):
        """duzeyler: her dosya LOD'u için birleştirilecek düzeyler. boya(P, N) -> köşe renk çarpanı (Blender uzayı)."""
        t0 = time.time(); blob = b''; H = dict(ad=ad or s.ad, lod=[], ek=ek or s.ek, carp=[] if ad else s.carp.carp)  # başka adla yazılan siluetin çarpışması olmaz
        def add(a):
            nonlocal blob; o = len(blob); b = a.tobytes(); blob += b + b'\0' * (-len(b) % 4); return o
        for lv in duzeyler:
            for l in lv: assert l in s.g, l
            Gs = [s._dizi(l) for l in lv]; G = {k: np.concatenate([g[k] for g in Gs]) for k in 'PNUKCWI'}; dil = []
            # 65 bin köşeyi aşmayacak dilimler
            key = np.concatenate([np.round(G['P'] * 500), np.round(G['N'] * 40), np.round(G['U'] * 512), G['K'][:, None], np.round(G['C']), np.round(G['I'] * 100)[:, None]], 1).astype('i4'); n = len(key); s0 = 0
            while s0 < n:
                s1 = n
                while True:
                    _, fi, inv = np.unique(key[s0:s1], axis=0, return_index=True, return_inverse=True)
                    if len(fi) < 65500: break
                    s1 = s0 + int((s1 - s0) * 65000 / len(fi)) // 3 * 3
                sr = np.argsort(fi); yr = np.empty_like(sr); yr[sr] = np.arange(len(sr)); fi, inv = fi[sr], yr[inv.ravel()]  # ilk görülme sırası: gzip daha iyi sıkıştırır
                q = {k: v[s0:s1][fi] for k, v in G.items()}; P = q['P']; lo, hi = P.min(0), P.max(0); sc = float((hi - lo).max()); um = float(abs(q['U']).max()) or 1.0; m = len(P); kon = max(1, round(min(.010, max(.002, sc * 1.2e-4)) / sc * 65535)); kuv = max(1, round(.010 / um * 32767)); aoV = s._ao(lv[0], P, q['N'], ao, uzak, zemin) if ao else np.ones(m); aoV = np.clip(ao_taban + (1 - ao_taban) * aoV, 0, 1); C = q['C'].astype(float)
                if boya: C = C * np.asarray(boya(rig.bl(P), rig.bl(q['N']))).reshape(m, -1)
                inv = inv.ravel(); tr = inv.reshape(-1, 3); ok = (tr[:, 0] != tr[:, 1]) & (tr[:, 1] != tr[:, 2]) & (tr[:, 0] != tr[:, 2]); tr = tr[ok]
                dil.append(dict(v=m, t=len(tr), min=[float(x) for x in lo], max=[float(x) for x in hi], olcek=sc, uv=um, pos=add(np.concatenate([(np.round((P - lo) / sc * 65535 / kon) * kon).clip(0, 65535), np.zeros((m, 1))], 1).astype('<u2')), nor=add(np.concatenate([np.clip(np.round(q['N'] * 127 / 4) * 4, -127, 127), np.zeros((m, 1))], 1).astype('i1')), tex=add((np.round(q['U'] / um * 32767 / kuv) * kuv).clip(-32767, 32767).astype('<i2')), ren=add(np.concatenate([np.clip(np.round(C), 0, 255), (np.round(aoV * 255 / 4) * 4).clip(0, 255)[:, None]], 1).astype('u1')), kat=add(np.stack([q['K'], np.zeros(m), np.round(np.clip(q['I'], 0, 1) * 255), np.full(m, 255)], 1).astype('u1')), ix=add(tr.ravel().astype('<u2')))); s0 = s1
            H['lod'].append(dil)
        a = ad or s.ad; open(f'{s.out}/{a}.bin', 'wb').write(blob); json.dump(H, open(f'{s.out}/{a}.json', 'w')); import gzip; print(f"  {a}: gz {len(gzip.compress(blob, 9)) / 1024:.0f} KB,", ' | '.join(f"LOD{i} " + '+'.join(f"{d['t']}u/{d['v']}k" for d in l) for i, l in enumerate(H['lod'])), f'{len(blob) / 1024:.0f} KB, carp {len(H["carp"])}, {time.time() - t0:.1f} sn'); return H
KON, KUV = 4, 4 # konum ve doku basamağı (sıkıştırma için)
def gurultu(P, olc, tohum=0):
    """köşe başına -1..1 gürültü"""
    q = Vector((tohum * 3.7 + 11.3, tohum * 1.9, tohum * 5.1)); return np.array([noise.noise(Vector(p) / olc + q) for p in P])
def oyuna(*adlar, out='cikti', hedef='/home/user/Denizproje/kan-ve-dolunay/veri'):
    import shutil
    for a in adlar:
        for u in ('json', 'bin'): shutil.copy(f'{out}/{a}.{u}', f'{hedef}/{a}.{u}')
def denetle(M, lv, bakis, n=6000, uzak=160, zemin=None, tohum=3, yaz_=12):
    """ters dönmüş yüz avcısı: bakış noktalarından rastgele ışın at, ilk çarpılan yüz arkasını gösteriyorsa bildir"""
    VV, FF, G, b = [], [], [], 0
    for k, L in M.g[lv].items():
        for i, m in enumerate(L): VV.append(m.V); FF += [tuple(q + b for q in f) for f in m.F]; G += [(k[0], k[1], i)] * len(m.F); b += len(m.V)
    V = np.concatenate(VV); t = BVHTree.FromPolygons([Vector(v) for v in V], FF); r = np.random.default_rng(tohum); say = {}; top = 0
    for p in bakis:
        for _ in range(n // len(bakis)):
            d = r.normal(size=3); d[2] = abs(d[2]) * r.choice([1, .4, -.4]); d /= np.linalg.norm(d); h, nn, ix, L = t.ray_cast(Vector(p), Vector(d), uzak)
            if h is None: continue
            top += 1
            if nn.dot(Vector(d)) > .02: q = say.setdefault(G[ix], [0, []]); q[0] += 1; q[1].append(np.round(np.array(h), 1).tolist())
    print(f'  denetim LOD{lv}: {top} isabet, ters {sum(q[0] for q in say.values())}'); 
    for k, q in sorted(say.items(), key=lambda a: -a[1][0])[:yaz_]: print('   ', k, q[0], q[1][:3])
