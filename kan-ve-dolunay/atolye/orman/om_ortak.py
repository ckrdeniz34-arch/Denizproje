"""Bitki kitaplığı: gövde, dal, kök boruları (kendi UV'siyle), kıvrık yaprak kartları, gölge/uzak düzeyi ve dışa yazım.
statik.Statik üstüne kurulu: s.ekle / carp_* aynen çalışır. Uzay Blender (z yukarı)."""
import sys, math, os, json; sys.path.insert(0, 'bl_lib'); import numpy as np, bpy, sahne, rig, statik as st
from mathutils import Vector; from mathutils.bvhtree import BVHTree
TAU = 2 * math.pi; KID = {k: i for i, k in enumerate(st.KATMAN)}
nrm = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
def kiv(p0, yon, boy, n, r, dagin=.25, cek=(0, 0, 0), kal=.0):
    """kıvrılan dal yolu: yon başlangıç yönü, cek her adımda eklenen eğilim (yerçekimi -, güneşe +), dagin: budaklılık"""
    P = [np.asarray(p0, float)]; d = nrm(yon); m = boy / n
    for i in range(n): d = nrm(d + np.asarray(cek, float) / n + r.normal(0, dagin, 3) / math.sqrt(n)); P.append(P[-1] + d * m)
    return np.array(P)
def yolda(P, t):
    """yol üstünde t'deki nokta ve teğet"""
    P = np.asarray(P); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s /= s[-1]; f = lambda u: np.array([np.interp(u, s, P[:, k]) for k in range(3)]); return f(t), nrm(f(min(1, t + .03)) - f(max(0, t - .03)))
class Bitki(st.Statik):
    def __init__(s, name, tohum=1, out='cikti'): super().__init__(name, out); del s.kart; s.r = np.random.default_rng(tohum); s.od, s.K, s.engel = [], [[], []], []
    # ---- odun ----
    def ag(s, V, F, uv, katman='kabuk', renk=(1, 1, 1), lod=(0,), boya=None, isik=0.0, ruzgar=0.0, N=None, sert=None):
        """ham ağ: V köşe, F üçgen, uv köşe başına (tekrar cinsinden). boya: f(V)->(n,3) çarpan. sert: düz yüz normali"""
        V, F, uv = np.asarray(V, float), np.asarray(F, int), np.asarray(uv, float); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b - a, c - a); ok = np.linalg.norm(fn, axis=1) > 1e-10; F, fn = F[ok], fn[ok]
        if N is None:
            if sert: n = np.repeat(nrm(fn), 3, 0)
            else: _, inv = np.unique(np.round(V, 4), axis=0, return_inverse=True); inv = inv.ravel(); A = np.zeros((inv.max() + 1, 3)); [np.add.at(A, inv[F[:, k]], fn) for k in range(3)]; n = nrm(A)[inv][F.ravel()]
        else: n = np.asarray(N, float)[F.ravel()]
        vi = F.ravel(); rk = np.asarray(renk, float) * (boya(V)[vi] if boya else 1.0); rk = np.broadcast_to(rk, (len(vi), 3)); s.od.append(dict(P=rig.g(V[vi]), N=rig.g(n), U=uv[vi], K=np.full(len(vi), KID[katman]), C=np.clip(rk * 200, 0, 255), W=np.broadcast_to(np.asarray(ruzgar, float), (len(V),))[vi], I=np.broadcast_to(np.asarray(isik, float), (len(V),))[vi], lod=lod)); return len(F)
    def boru(s, P, R, kenar=8, katman='kabuk', renk=(1, 1, 1), lod=(0,), oluk=None, uc=True, boya=None, tekrar=None, faz=None, ruzgar=0.0, bas=False, isik=0.0):
        """yol boyunca gövde: R yarıçaplar, oluk: f(açı, i (halka), P) -> çarpan (kök oluğu, burgu). tekrar: doku kaç kez dolanır"""
        P = np.asarray(P, float); n = len(P); R = np.broadcast_to(np.asarray(R, float), (n,)); T = np.gradient(P, axis=0); T = nrm(T); u = np.cross(T[0], [0, 0, 1.0]); u = np.array([1.0, 0, 0]) if np.linalg.norm(u) < .05 else nrm(u); faz = s.r.random() * TAU if faz is None else faz; V, U = [], []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); ol = st.OLCEK[katman]; tk = tekrar or max(1, round(TAU * float(np.mean(R)) / ol)); v0 = s.r.random() * 3
        for i in range(n):
            u = nrm(u - T[i] * (u @ T[i])); w = np.cross(T[i], u); a = np.arange(kenar + 1) / kenar * TAU + faz; m = oluk(a, i, P[i]) if oluk is not None else 1.0; r = R[i] * np.broadcast_to(m, a.shape); r[-1] = r[0]; V.append(P[i] + (u * np.cos(a)[:, None] + w * np.sin(a)[:, None]) * r[:, None]); U.append(np.stack([np.arange(kenar + 1) / kenar * tk, np.full(kenar + 1, L[i] / ol + v0)], -1))
        V, U = np.concatenate(V), np.concatenate(U); q = kenar + 1; F = [(i * q + k, i * q + k + 1, (i + 1) * q + k + 1) for i in range(n - 1) for k in range(kenar)] + [(i * q + k, (i + 1) * q + k + 1, (i + 1) * q + k) for i in range(n - 1) for k in range(kenar)]
        if uc and R[-1] > .02: b = len(V); V = np.concatenate([V, [P[-1]]]); U = np.concatenate([U, [U[-1]]]); F += [((n - 1) * q + k, (n - 1) * q + k + 1, b) for k in range(kenar)]
        return s.ag(V, F, U, katman, renk, lod, boya, isik, ruzgar)
    def kati(s, V, F, katman='kaya', renk=(1, 1, 1), lod=(0,), aci=40, boya=None, uv='kutu', yon=None, isik=0.0, olc=None):
        """köşeli katı ağ (kaya, heykel): baskın eksene göre doku, aci'den keskin kenarlar keskin. yon: f(P)->akış yönü (kabuk damarı o yönde)"""
        V, F = np.asarray(V, float), np.asarray(F, int); a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-9; F, fn, ar = F[ok], fn[ok], ar[ok]; un = fn / ar[:, None]; _, inv = np.unique(np.round(V, 3), axis=0, return_inverse=True); inv = inv.ravel(); ko = inv[F]; m = len(F); sira = np.argsort(ko.ravel(), kind='stable'); kk = ko.ravel()[sira]; bas = np.searchsorted(kk, np.arange(inv.max() + 2)); N = np.empty((m, 3, 3)); ct = math.cos(math.radians(aci))
        for i in range(m):
            for k in range(3): q = sira[bas[ko[i, k]]:bas[ko[i, k] + 1]] // 3; w = un[q] @ un[i] > ct; N[i, k] = fn[q[w]].sum(0)
        N = nrm(N.reshape(-1, 3)); P = V[F].reshape(-1, 3); ol = olc or st.OLCEK[katman]
        if isinstance(uv, str): ax = np.argmax(abs(un) * [1, 1, .92], axis=1).repeat(3); U = np.where((ax == 0)[:, None], P[:, [1, 2]], np.where((ax == 1)[:, None], P[:, [0, 2]], P[:, [0, 1]])) / ol
        else: U = np.asarray(uv, float).reshape(-1, 2)
        rk = np.asarray(renk, float) * (boya(P, N) if boya else 1.0); rk = np.broadcast_to(rk, (len(P), 3)); s.od.append(dict(P=rig.g(P), N=rig.g(N), U=U, K=np.full(len(P), KID[katman]), C=np.clip(rk * 200, 0, 255), W=np.zeros(len(P)), I=np.broadcast_to(np.asarray(isik, float), (len(P),)).copy(), lod=lod)); return m
    # ---- yapraklar ----
    def kart(s, p, yon, yukari, boy, en, hucre, esik=None, ton=1.0, ao=1.0, egim=0.0, norm=None, lod=(0,), b2=1, kat=None, ayna=None, pivot=None, uca=1.0, kay=0.0, merkez=None, alt=(0, 1), ton1=None, ao1=None, daral=0.0):
        """yaprak kartı. kat: None düz, sayı = çadır gibi orta damardan kırık (kenarlar bu oranda aşağı). ayna: sağ-sol çevir (None rastgele). pivot: çekildiği nokta.
        egim: ucun sarkması (m). merkez: taç merkezi (ışık normali oradan dışarı). ton1/ao1: uçtaki değer. alt: hücrenin boyuna kullanılan aralığı. daral: ucta en daralması"""
        p, d, u = np.asarray(p, float), nrm(np.asarray(yon, float)), np.asarray(yukari, float); x = np.cross(d, u); x = nrm(x) if np.linalg.norm(x) > 1e-4 else nrm(np.cross(d, [.3, .9, .1])); n = np.cross(x, d); es = s.r.random() if esik is None else esik; ay = s.r.random() < .5 if ayna is None else ayna; kl = (-1, 1) if kat is None else (-1, 0, 1); hx, hy = (hucre % 4) / 4, (hucre // 4) / 4; e = .003; V, N, U, C = [], [], [], []; ton1 = ton if ton1 is None else ton1; ao1 = ao if ao1 is None else ao1
        for j in range(b2 + 1):
            t = j / b2; g = 1 - daral * t
            for k in kl:
                v = p + d * boy * t + x * (en / 2 * k * g + kay) - np.array([0, 0, 1.0]) * egim * t * t - (n * (kat or 0) * abs(k) * en / 2 * g); V.append(v); nn = nrm(np.asarray(norm, float)) if norm is not None else nrm(v - np.asarray(merkez, float)) if merkez is not None else n; N.append(nrm(nn + n * .25 + x * k * .18)); q = .5 + (k if not ay else -k) / 2; tt = alt[0] + (alt[1] - alt[0]) * t; U.append((hx + e + (.25 - 2 * e) * q, hy + e + (.25 - 2 * e) * (1 - tt))); C.append((ton + (ton1 - ton) * t, ao + (ao1 - ao) * t, t * uca, 0))
        m = len(kl); F = []
        for j in range(b2):
            for k in range(m - 1): a = j * m + k; F += [(a, a + 1, a + m + 1), (a, a + m + 1, a + m)]
        for l in lod: s.K[l].append((np.array(V), np.tile(p if pivot is None else np.asarray(pivot, float), (len(V), 1)), np.full(len(V), es), np.array(N), np.array(U), np.array(C), np.array(F)))
    def serit(s, P, X, en, hucre, esik, ton=(.45, .7), ao=(.6, .95), merkez=(0, 0, 0), pivot=None, lod=(0,), uca=1.0, kat=None, ayna=None, us=1.0):
        """yol boyunca kart (söğüt dalı, sarkan sarmaşık): P noktalar, X yan yön (tek ya da nokta başına), en sayı ya da liste"""
        P = np.asarray(P, float); n = len(P); X = np.broadcast_to(np.asarray(X, float), (n, 3)); en = np.broadcast_to(np.asarray(en, float), (n,)); T = nrm(np.gradient(P, axis=0)); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L = L / L[-1]; ay = s.r.random() < .5 if ayna is None else ayna; kl = (-1, 1) if kat is None else (-1, 0, 1); hx, hy = (hucre % 4) / 4, (hucre // 4) / 4; e = .003; V, N, U, C, F = [], [], [], [], []
        for j in range(n):
            t = L[j]; x = nrm(X[j] - T[j] * (X[j] @ T[j])); m_ = np.cross(x, T[j])
            for k in kl: v = P[j] + x * en[j] / 2 * k - m_ * (kat or 0) * abs(k) * en[j] / 2; V.append(v); N.append(nrm(nrm(v - np.asarray(merkez, float)) + m_ * .2 + x * k * .2)); q = .5 + (k if not ay else -k) / 2; U.append((hx + e + (.25 - 2 * e) * q, hy + e + (.25 - 2 * e) * (1 - t))); C.append((ton[0] + (ton[1] - ton[0]) * t, ao[0] + (ao[1] - ao[0]) * t, uca * t ** us, 0))
        m = len(kl)
        for j in range(n - 1):
            for k in range(m - 1): a = j * m + k; F += [(a, a + 1, a + m + 1), (a, a + m + 1, a + m)]
        for l in lod: s.K[l].append((np.array(V), np.tile(P[0] if pivot is None else np.asarray(pivot, float), (len(V), 1)), np.full(len(V), s.r.random() if esik is None else esik), np.array(N), np.array(U), np.clip(np.array(C), 0, 2), np.array(F)))
    def yag(s, V, F, U, N, C, pivot, esik, lod=(0,)):
        """ham yaprak ağı (öz kütle gibi)"""
        V = np.asarray(V, float); n = len(V); [s.K[l].append((V, np.broadcast_to(np.asarray(pivot, float), (n, 3)).copy(), np.broadcast_to(np.asarray(esik, float), (n,)).copy(), np.asarray(N, float), np.asarray(U, float), np.broadcast_to(np.asarray(C, float), (n, 4)).copy(), np.asarray(F, int))) for l in lod]
    # ---- dışa yazım ----
    def _y(s, K, add):
        b = 0; P, V, E, N, U, C, I = [], [], [], [], [], [], []
        for k in K: P.append(k[0]); V.append(k[1]); E.append(k[2]); N.append(k[3]); U.append(k[4]); C.append(k[5]); I.append(k[6] + b); b += len(k[0])
        P, V, E, N, U, C, I = [np.concatenate(a) for a in (P, V, E, N, U, C, I)]; P, V, N = rig.g(P), rig.g(V), rig.g(N); al = np.concatenate([P, V]); lo, hi = al.min(0), al.max(0); sc = float((hi - lo).max()); m = len(P); assert m < 65536; q = lambda A, w: np.round(np.clip(np.concatenate([(A - lo) / sc, w[:, None]], 1), 0, 1) * 65535).astype('<u2')
        return dict(v=m, t=len(I), min=[float(a) for a in lo], max=[float(a) for a in hi], olcek=sc, pos=add(q(P, np.zeros(m))), piv=add(q(V, E)), nor=add(np.round(np.concatenate([N, np.zeros((m, 1))], 1) * 127).astype('i1')), tex=add(np.round(U * 65535).astype('<u2')), ren=add(np.round(np.clip(C * [127, 255, 255, 0], 0, 255)).astype('u1')), ix=add(I.ravel().astype('<u2')))
    def ao_kur(s, parcalar, ornek=40, uzak=5.0, yer=True, yaprak=0):
        VV = [rig.bl(a['P']) for a in parcalar]; V = np.concatenate(VV + s.engel); n = len(V); F = [(i, i + 1, i + 2) for i in range(0, n, 3)]; V = [Vector(v) for v in V]
        if yer: b = len(V); V += [Vector(v) for v in [(-60, -60, -.02), (60, -60, -.02), (60, 60, -.02), (-60, 60, -.02)]]; F += [(b, b + 1, b + 2), (b, b + 2, b + 3)]
        t = BVHTree.FromPolygons(V, F); r = np.random.default_rng(1); D = r.normal(size=(ornek, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); memo = {}
        def f(P, N):
            P, N = rig.bl(P), rig.bl(N); out = np.empty(len(P))
            for i in range(len(P)):
                k = (*np.round(P[i], 2), *np.round(N[i], 1)); v = memo.get(k)
                if v is None:
                    o = Vector(P[i] + N[i] * .03); h = w = 0.0
                    for d in D:
                        c = float(d @ N[i]); d = d if c > 0 else -d; c = abs(c)
                        if c < .08: continue
                        q = c * (1.0 if d[2] > -.1 else .5); w += q; hit = t.ray_cast(o, Vector(d), uzak); h += q if hit[0] is None else q * min(1, hit[3] / uzak) ** 1.3 * .7
                    v = memo[k] = h / max(w, 1e-6)
                out[i] = v
            return out
        return f
    def yaz(s, ek=None, ao=True, bol=60000, ao_uzak=5.0, ao_taban=.0, yer=True, ao_ornek=40):
        A = s.od + [dict(s._parca(p), lod=(0,) if p['detay'] else (0, 1)) for p in s.p]; blob = b''; H = dict(ad=s.name, lod=[], ek=ek or {}, carp=s.carp); f = s.ao_kur([a for a in A if 0 in a['lod']], ao_ornek, ao_uzak, yer) if ao and A else None
        def add(a):
            nonlocal blob; o = len(blob); b = a.tobytes(); blob += b + b'\0' * (-len(b) % 4); return o
        nl = 2 if any(1 in a['lod'] for a in A) or s.K[1] else 1
        for lv in range(nl):
            B = [a for a in A if lv in a['lod']]; dil = []
            if B:
                G = {k: np.concatenate([b[k] for b in B]) for k in 'PNUKCWI'}; n = len(G['P'])
                for s0 in range(0, n, bol // 3 * 3):
                    g_ = {k: v[s0:s0 + bol // 3 * 3] for k, v in G.items()}; um0 = np.floor(g_['U'].reshape(-1, 3, 2).mean(1, keepdims=True)); key = np.concatenate([np.round(g_['P'] * 500), np.round(g_['N'] * 50), np.round(g_['U'] * 512), g_['K'][:, None], np.round(g_['C'])], 1).astype('i4'); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); q = {k: v[fi] for k, v in g_.items()}; P = q['P']; lo, hi = P.min(0), P.max(0); sc = float((hi - lo).max()); um = float(abs(q['U']).max()) or 1.0; aoV = np.clip(f(P, q['N']) * (1 - ao_taban) + ao_taban, 0, 1) if f else np.ones(len(P)); m = len(P)
                    dil.append(dict(v=m, t=len(inv) // 3, min=[float(x) for x in lo], max=[float(x) for x in hi], olcek=sc, uv=um, pos=add(np.concatenate([np.round((P - lo) / sc * 65535), np.zeros((m, 1))], 1).astype('<u2')), nor=add(np.concatenate([np.round(q['N'] * 127), np.zeros((m, 1))], 1).astype('i1')), tex=add(np.round(q['U'] / um * 32767).astype('<i2')), ren=add(np.concatenate([q['C'], np.round(aoV * 255)[:, None]], 1).astype('u1')), kat=add(np.stack([q['K'], np.round(np.clip(q['W'], 0, 1) * 255), np.round(np.clip(q['I'], 0, 1) * 255), np.full(m, 255)], 1).astype('u1')), ix=add(inv.ravel().astype('<u2'))))
            H['lod'].append(dil)
        if s.K[0]: H['yaprak'] = [s._y(k, add) for k in s.K if k]
        open(f'{s.out}/{s.name}.bin', 'wb').write(blob); json.dump(H, open(f'{s.out}/{s.name}.json', 'w')); od = [sum(d['t'] for d in l) for l in H['lod']]; yp = [y['t'] for y in H.get('yaprak', [])]; alt = min([d['min'][1] for l in H['lod'] for d in l] + [y['min'][1] for y in H.get('yaprak', [])]); ust = max([d['max'][1] for l in H['lod'] for d in l] + [y['max'][1] for y in H.get('yaprak', [])]); x = [max(abs(d[k][j]) for l in H['lod'] + [H.get('yaprak', [])] for d in l for k in ('min', 'max')) for j in (0, 2)]; print(f"  {s.name}: odun {od} yaprak {yp} | toplam LOD0 {od[0] + (yp[0] if yp else 0)}" + (f" LOD1 {(od[1] if len(od) > 1 else od[0]) + yp[1]}" if len(yp) > 1 else f" LOD1 {od[1]}" if len(od) > 1 else '') + f" | y {alt:.1f}..{ust:.1f} m, x {x[0]:.1f} z {x[1]:.1f} | {len(blob) / 1024:.0f} KB"); return H

# ---- organik ağ araçları (Blender) ----
def ag_al(o): me = o.data; me.calc_loop_triangles(); return st.yaz_ag(o), np.array([t.vertices[:] for t in me.loop_triangles])
def sadelestir(V, F, hedef, name='sade'):
    """üçgen sayısını hedefe indir"""
    o = sahne.ag(name, V, F); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, hedef / max(1, len(F))); m.use_collapse_triangulate = True; st.uygula_mod(o); r = ag_al(o); bpy.data.objects.remove(o); return r
def voksel(parca, boy, yumusak=0, name='vox'):
    """[(V, F)...] ağlarını tek kabuk yap"""
    VV, FF, b = [], [], 0
    for V, F in parca: VV.append(V); FF += [tuple(int(k) + b for k in f) for f in F]; b += len(V)
    o = sahne.ag(name, np.concatenate(VV), FF); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = boy; r.use_smooth_shade = True
    if yumusak: q = o.modifiers.new('s', 'SMOOTH'); q.factor = .5; q.iterations = yumusak
    st.uygula_mod(o); r = ag_al(o); bpy.data.objects.remove(o); return r
def gurultu(P, olcek, tohum=0, oktav=3):
    """(n,3) noktada -1..1 gürültü"""
    from mathutils import noise; q = Vector((tohum * 7.31, tohum * 3.17, tohum * 5.71)); return np.array([noise.fractal(Vector(p) / olcek + q, 1.0, 2.0, oktav) for p in np.asarray(P, float)])
def yontma(r, boy, n=14, bol=4, duzluk=(.62, .95), taban=-.25):
    """rastgele düzlemlerle yontulmuş taş: (V, F). boy: (x, y, z) yarı ölçüler"""
    import bmesh; me = bpy.data.meshes.new('t'); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=bol, radius=1); b.to_mesh(me); b.free(); o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o); V, F = ag_al(o); bpy.data.objects.remove(o)
    for i in range(n):
        d = nrm(r.normal(size=3) * [1, 1, .8]); h = r.uniform(*duzluk); x = V @ d; V = V - d * np.maximum(0, x - h)[:, None]
    return V * boy, F
