"""Kan Cadısı ve Gulyabani'nin ortak araçları (cadi.py ve gulyabani.py kullanır): vertex boyası, esnek gürültü, saç lülesi, parça başına LOD, pişirmesiz hızlı önizleme."""
import bpy, math, json, os, sys, numpy as np
import sahne, rig, giysi as g
from pisir import Karakter, uygula_mod, yaz_ag, ucgen, kopya, sec
from scipy.spatial import cKDTree
from scipy.interpolate import make_interp_spline
from mathutils import Vector, noise
pi_ = math.pi; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
L = lambda a, b, t: a + (b - a) * t
lin = lambda h: np.array([((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)])
# ---- malzeme ----
def mal(ad, renk, renk2=None, *a, esne=None, isik_oz=False, **k):
    """g.mal + vertex boyası. Ağdaki isteğe bağlı nitelikler: 'boya' (renk) + 'boyaA' (ne kadar karışır; nitelik yoksa 0 okunur), 'ton' (-1..1, renk*(1+ton)), 'isi' (ışıma payı, isik_oz=True ise). esne: gürültü eksen çarpanları (saç teli için (1,1,.08))"""
    m = g.mal(ad, renk, renk2, *a, **k); nt = m.node_tree; N, B = nt.nodes, nt.nodes['Principled BSDF']; W = nt.links.new; m['ort'] = [float(x) for x in (lin(renk) + lin(renk2 or renk)) / 2]; m['isi'] = float(min(1, (k.get('isima') or (0, 0))[1])); m['met'] = float(k.get('metal', 0))
    if esne:
        tc = next(n for n in N if n.type == 'TEX_COORD'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = esne; hedef = [l.to_socket for l in tc.outputs['Object'].links]; W(tc.outputs['Object'], mp.inputs['Vector']); [W(mp.outputs[0], h) for h in hedef]
    kay = B.inputs['Base Color'].links[0].from_socket; at = N.new('ShaderNodeAttribute'); at.attribute_name = 'boya'; aa = N.new('ShaderNodeAttribute'); aa.attribute_name = 'boyaA'; mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; W(aa.outputs['Fac'], mx.inputs[0]); W(kay, mx.inputs[6]); W(at.outputs['Color'], mx.inputs[7]); t = N.new('ShaderNodeAttribute'); t.attribute_name = 'ton'; ad1 = N.new('ShaderNodeMath'); ad1.inputs[1].default_value = 1.0; W(t.outputs['Fac'], ad1.inputs[0]); vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; W(mx.outputs[2], vm.inputs[0]); W(ad1.outputs[0], vm.inputs['Scale']); W(vm.outputs[0], B.inputs['Base Color'])
    if isik_oz: # ışıma payı köşeden gelir; önizlemede kendi rengiyle ışır
        q = N.new('ShaderNodeAttribute'); q.attribute_name = 'isi'; W(q.outputs['Fac'], B.inputs['Emission Strength']); W(vm.outputs[0], B.inputs['Emission Color'])
    return m
def nitelik(o, ad, d, tip='FLOAT'): a = o.data.attributes.new(ad, tip, 'POINT'); a.data.foreach_set('color' if tip == 'FLOAT_COLOR' else 'value', np.asarray(d, 'f').ravel()); return o
def boyat(o, *kat):
    """kat: (renk '#hex', f(V) -> 0..1) katmanları sırayla üst üste; sonuç 'boya' niteliği"""
    uygula_mod(o); V = yaz_ag(o); C, A = np.zeros((len(V), 3)), np.zeros(len(V))
    for h, f in kat: c, a = lin(h), np.clip(np.broadcast_to(f(V), len(V)), 0, 1); yA = a + A * (1 - a); C = np.where(yA[:, None] > 1e-6, (c * a[:, None] + C * (A * (1 - a))[:, None]) / np.maximum(yA, 1e-6)[:, None], C); A = yA
    nitelik(o, 'boyaA', A); return nitelik(o, 'boya', np.concatenate([C, np.ones((len(V), 1))], 1), 'FLOAT_COLOR')
def tonla(o, f): uygula_mod(o); return nitelik(o, 'ton', np.broadcast_to(f(yaz_ag(o)), len(o.data.vertices)))
def isit(o, f): uygula_mod(o); return nitelik(o, 'isi', np.broadcast_to(f(yaz_ag(o)), len(o.data.vertices)))
def birlestir(objs, ad):
    for o in objs: uygula_mod(o)
    if len(objs) > 1: sec(objs, objs[0]); bpy.ops.object.join()
    objs[0].name = ad; return objs[0]
def doldur(o):
    """açık kenarları kapat (voksel birleştirme içi dolu cisim ister)"""
    import bmesh; uygula_mod(o); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.holes_fill(b, edges=[e for e in b.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); b.to_mesh(o.data); b.free(); return o
def dis_yuz(o, merkez):
    """başın iç yüzlerini (ağız boşluğu, göz çukurunun arkası) sil: merkezden dışarı bakınca önü başın kendisiyle kapalı olanlar"""
    import bmesh; from mathutils.bvhtree import BVHTree; V = yaz_ag(o); bv = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(p.vertices) for p in o.data.polygons]); m0 = np.array(merkez, float); sil = []
    for p in o.data.polygons:
        c = V[list(p.vertices)].mean(0); d = c - [m0[0], m0[1], min(c[2], m0[2])]; d /= np.linalg.norm(d) + 1e-9; q = float(np.array(p.normal) @ d); h = bv.ray_cast(Vector(c + d * .0015), Vector(d), .3); sil.append(h[0] is not None and ((q < -.2 and h[3] > .003) or h[3] > .045))
    m = bmesh.new(); m.from_mesh(o.data); m.faces.ensure_lookup_table(); bmesh.ops.delete(m, geom=[m.faces[i] for i, x in enumerate(sil) if x], context='FACES')
    ada = [] # kopuk kalan küçük parçaları da at
    gor = set()
    for f in m.faces:
        if f in gor: continue
        y, q = [f], [f]; gor.add(f)
        while q:
            for e in q.pop().edges:
                for k in e.link_faces:
                    if k not in gor: gor.add(k); y.append(k); q.append(k)
        ada.append(y)
    ada.sort(key=len); kucuk = [f for y in ada[:-1] for f in y]; bmesh.ops.delete(m, geom=kucuk, context='FACES') if kucuk else None; m.to_mesh(o.data); m.free(); print('  ic yuz silindi:', sum(sil), '+', len(kucuk), '/', len(sil)); return o
def gur(V, olcek, tohum=0, okt=3): q = Vector((tohum * 3.7, tohum * 1.9, tohum * .7)); return np.array([noise.fractal(Vector(v) / olcek + q, 1.0, 2.0, okt) for v in V])
# ---- eğri, lüle, boru ----
def egri(P, n): P = np.array(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); return make_interp_spline(d / d[-1], P, k=min(3 if len(P) > 3 else 2, len(P) - 1))(np.linspace(0, 1, n))
def lule(P, en, kal=.5, on=(0, -1, 0), tel=7, dalga=.012, burgu=.6, R=None, nh=12, nl=6, sl=5, kok=.55, uc=.06, sis=1.16, tel_en=.46, oz=.92):
    """saç / sakal lülesi: (yüksek [(V,F)...], düşük (V,F)). Yüksek: eğri boyunca burkulan 'tel' tane kalın tel; düşük: tek yassı şerit"""
    R = R or np.random.default_rng(1); c = egri(P, nh); on = np.array(on, float); hi = [disa(g.tutam(c, en * oz, kal * oz, 10, .05, kok, 0, on))]; T = np.gradient(c, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); W = np.cross(T, on); W /= np.linalg.norm(W, axis=1, keepdims=True) + 1e-9; Hh = np.cross(W, T); t = np.linspace(0, 1, nh); gen = en * (kok + (1 - kok) * np.sin(np.minimum(1, t / .35) * math.pi / 2)) * (1 - np.maximum(0, (t - .35) / .65) ** 1.7 * (1 - uc)); f0 = R.random() * 6.28
    for j in range(tel):
        a = j / tel * 2 * math.pi + f0; r = .62 if j else .0; b = burgu * t * 2.2; x, y = r * np.cos(a + b), r * np.sin(a + b); w = R.normal(size=2) * dalga; q = c + W * (gen * x + w[0] * np.sin(t * 7 + j))[:, None] + Hh * (gen * kal * y + w[1] * np.sin(t * 5 + j * 2) * .5)[:, None]; hi.append(disa(g.tutam(q, en * tel_en * R.uniform(.85, 1.15), .85, 6, .05, .75, 0, on)))
    return hi, disa(g.tutam(egri(P, nl), en * sis, kal * 1.05, sl, uc, kok, 0, on))
def boru(P, r, seg=8, kapak=True, yukari=(0, 0, 1)):
    """eğri boyunca yuvarlak boru (V, F). r: sayı ya da nokta başına dizi"""
    P = np.array(P, float); n = len(P); r = np.broadcast_to(r, n); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-9; w = np.cross(T[0], yukari); w = w / np.linalg.norm(w) if np.linalg.norm(w) > 1e-3 else np.array([1.0, 0, 0]); V = []
    for i in range(n): w = w - T[i] * (w @ T[i]); w /= np.linalg.norm(w) + 1e-9; h = np.cross(T[i], w); V += [P[i] + r[i] * (w * math.cos(a) + h * math.sin(a)) for a in np.arange(seg) / seg * 2 * math.pi]
    F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)]
    if kapak: F += [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]
    return V, F
def disa(VF):
    """parçanın yüzlerini dışa çevir (g.tutam içe dönük kuruyor: işaretli hacim eksi çıkıyor)"""
    V, F = VF; P_ = np.array(V, float); c = P_.mean(0); h = sum(np.cross(P_[f[i]] - P_[f[0]], P_[f[i + 1]] - P_[f[0]]) @ (P_[f[0]] - c) for f in F for i in range(1, len(f) - 1)); return VF if h >= 0 else (V, [tuple(f[::-1]) for f in F])
def kubbe(ad, c, r, yon, dilim=8, acilar=(0, 32, 68)):
    """göz için küçük küre kapağı: yon'a bakan dilim x 2 halka, 'elle' UV"""
    d = np.array(yon, float); d /= np.linalg.norm(d); w = np.cross(d, [0, 0, 1.0]); w /= np.linalg.norm(w); h = np.cross(w, d); V, U = [c + d * r], [(0.0, 0.0)]
    for a in acilar[1:]:
        for k in range(dilim): b = k / dilim * 2 * math.pi; q = math.radians(a); V.append(c + d * r * math.cos(q) + (w * math.cos(b) + h * math.sin(b)) * r * math.sin(q)); U.append((r * q * math.cos(b), r * q * math.sin(b)))
    F = [(0, 1 + k, 1 + (k + 1) % dilim) for k in range(dilim)] + [(1 + k, 1 + dilim + k, 1 + dilim + (k + 1) % dilim, 1 + (k + 1) % dilim) for k in range(dilim)]; n = np.cross(V[1] - V[0], V[2] - V[0]) @ d; F = [f[::-1] for f in F] if n < 0 else F; o = sahne.ag(ad, V, F); l = o.data.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.array([U[i] for f in F for i in f], 'f').ravel()); return o
def topla(ad, liste): return g.tutamlar(ad, [disa(q) for q in liste])
def seritler(ad, liste, h, sg, u0=0):
    """her biri h halka x sg kenarlı parçalar (tutam, boru, donel); her parça dokuda tek şerit ('elle' UV)"""
    VV, FF, UV, b = [], [], [], 0
    for t, (V, F) in enumerate(liste):
        P_ = np.array(V, float).reshape(h, sg, 3); c = P_.mean(1); uz = np.concatenate([[0], np.cumsum(np.maximum(np.linalg.norm(np.diff(c, axis=0), axis=1), np.linalg.norm(np.diff(P_, axis=0), axis=2).mean(1)))]); cv = max(np.linalg.norm(P_[i] - np.roll(P_[i], -1, 0), axis=1).sum() for i in range(h)); q = [[(i, k), (i, k + 1), (i + 1, k + 1), (i + 1, k)] for i in range(h - 1) for k in range(sg)]; f = [tuple(i * sg + k % sg for i, k in w) for w in q]; ters = disa((V, f))[1][0] != f[0]
        for w, y in zip(q, f): w, y = (w[::-1], y[::-1]) if ters else (w, y); FF.append(tuple(b + i for i in y)); UV += [(k / sg * cv + t * 5 + u0, uz[i]) for i, k in w]
        for i, y in ((0, tuple(range(sg))), (h - 1, tuple(range((h - 1) * sg, h * sg)))):
            r = np.linalg.norm(P_[i] - c[i], axis=1).max()
            if r < .004 or len(F) <= (h - 1) * sg: continue # sivri uç ya da açık boru: kapak yok
            n = np.cross(P_[i][1] - P_[i][0], P_[i][2] - P_[i][0]); d = c[i] - c[1 if i == 0 else h - 2]; y = y if n @ d > 0 else y[::-1]; FF.append(tuple(b + j for j in y)); UV += [(j % sg / sg * cv + t * 5 + u0, uz[i] + (-.0015 if i == 0 else .0015) * (1 + j % 2)) for j in y]
        VV += list(V); b += len(V)
    o = sahne.ag(ad, VV, FF); l = o.data.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.array(UV, 'f').ravel()); return o
def cevir(ad, prof, seg, merkez=(0, 0, 0), ex=1.0, ey=1.0, f=None):
    """döndürülmüş kesit: prof [(r, z)...]; r<=0 uçlar kapanır. f(a, i) -> (r çarpanı, z eki)"""
    V, F = [], []; n = len(prof)
    for i, (r, z) in enumerate(prof):
        for k in range(seg): a = k / seg * 2 * math.pi; q, dz = f(a, i) if f else (1, 0); V.append((merkez[0] + math.cos(a) * r * q * ex, merkez[1] + math.sin(a) * r * q * ey, merkez[2] + z + dz))
    for i in range(n - 1): F += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    return sahne.ag(ad, V, F)
def ayna_ag(o, x=-1):
    """x = -1 ise ağı yansıt (yerinde)"""
    if x > 0: return o
    V = yaz_ag(o) * [-1, 1, 1]; F = [tuple(f.vertices)[::-1] for f in o.data.polygons]; n = sahne.ag(o.name + '_a', V, F); bpy.data.objects.remove(o); return n
# ---- UV: az ve büyük ada ----
def ac(o, tur, yon=(0, 1, 0)):
    """düşük çokgeni elle aç. tur 'iki': yon'a bakan ve bakmayan iki yarım; 'kes': f(c1, c2) -> dikiş mi (yüz merkezleri)"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); C = np.array([f.calc_center_median() for f in b.faces]); N = np.array([f.normal for f in b.faces]); A = np.array([f.calc_area() for f in b.faces])
    if tur == 'silindir': # yon = (merkez y, yarıçap, ön büyütme): başın önü arkasından büyük yer kaplar
        y0, r, buyut = yon; V = yaz_ag(o); U = np.zeros((len(o.data.loops), 2), 'f'); a = np.arctan2(V[:, 0], -(V[:, 1] - y0)); G = lambda t: r * (t + buyut * np.sin(t))
        for p in o.data.polygons: v = list(p.vertices); t = a[v].copy(); t = np.where((t < 0) & (np.ptp(t) > pi_), t + 2 * pi_, t); U[list(p.loop_indices)] = np.stack([G(t), V[v, 2]], 1)
        o.data.uv_layers[0].data.foreach_set('uv', U.ravel()); b.free(); o['elle'] = 1; return o
    if tur == 'iki':
        q = N @ (np.array(yon, float) / np.linalg.norm(yon)); kom = [[k.index for e in f.edges for k in e.link_faces if k != f] for f in b.faces]
        for _ in range(5): q = np.array([(q[i] * A[i] * 1.5 + sum(q[k] * A[k] for k in ks)) / (A[i] * 1.5 + sum(A[k] for k in ks)) for i, ks in enumerate(kom)])
        dik = lambda i, j: (q[i] > 0) != (q[j] > 0)
    else: dik = lambda i, j: bool(yon(C[i], C[j]))
    for e in b.edges: e.seam = bool(len(e.link_faces) == 2 and dik(e.link_faces[0].index, e.link_faces[1].index))
    b.to_mesh(o.data); b.free(); sec([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=True, margin=.0); bpy.ops.object.mode_set(mode='OBJECT'); o['elle'] = 1; return o
def uv_aktar(kaynak, o, dar=.55):
    """o'nun UV'sini kaynak ağın yüzeyinden al (elle yapılmış LOD ağları aynı dokuyu kullansın). Her yüz tek adada kalır: ortasındaki üçgenin düzlemi uzatılır, dar < 1 ortaya doğru toplar"""
    from mathutils.bvhtree import BVHTree; me = kaynak.data; me.calc_loop_triangles(); V = yaz_ag(kaynak); T = [t.vertices[:] for t in me.loop_triangles]; TL = [t.loops[:] for t in me.loop_triangles]; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); bv = BVHTree.FromPolygons([Vector(v) for v in V], T); m2 = o.data; W = yaz_ag(o); U = np.zeros((len(m2.loops), 2), 'f')
    for p in m2.polygons:
        c = W[list(p.vertices)].mean(0); h, _, ti, _ = bv.find_nearest(Vector(c)); a, b, d = V[T[ti][0]], V[T[ti][1]], V[T[ti][2]]; e0, e1 = b - a, d - a; d00, d01, d11 = e0 @ e0, e0 @ e1, e1 @ e1; k = d00 * d11 - d01 * d01 + 1e-12; A, B, C = uv[TL[ti][0]], uv[TL[ti][1]], uv[TL[ti][2]]
        def al(q): e2 = q - a; d20, d21 = e2 @ e0, e2 @ e1; v = (d11 * d20 - d01 * d21) / k; w = (d00 * d21 - d01 * d20) / k; return A * (1 - v - w) + B * v + C * w
        o0 = al(np.array(h))
        for li, vi in zip(p.loop_indices, p.vertices): U[li] = o0 + (al(np.array(h) + (W[vi] - c)) - o0) * dar
    while m2.uv_layers: m2.uv_layers.remove(m2.uv_layers[0])
    l = m2.uv_layers.new(name='UV'); l.data.foreach_set('uv', U.ravel()); m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons)); return o
# ---- karakter: parça başına LOD, duruşta AO ----
class Kar(Karakter):
    """parca(..., lod=(LOD1, LOD2), ac=...): lod öğesi sayı (kalan üçgen oranı; 0 = o LOD'da yok, 1 = sadeleşmez) ya da elle yapılmış ağ. ac: ('iki', yön) | ('kes', f)"""
    def parca(s, name, high, tris, *a, lod=None, ac_=None, ikiz=None, **k):
        """ikiz: (parça adı, 'ayna' | 'ayni') dokusunu o parçayla paylaşır: 'ayna' o parçanın düşük ağının x'te birebir yansıması olur, 'ayni' aynı örgülü başka bir ağdır (low verilir)"""
        if ikiz and ikiz[1] == 'ayna': e = next(p for p in s.p if p['name'] == ikiz[0])['low']; k['low'] = sahne.ag(name + '_ay', yaz_ag(e) * [-1, 1, 1], [tuple(f.vertices)[::-1] for f in e.data.polygons]); k['low'].hide_render = True
        o = super().parca(name, high, tris, *a, **k); s.p[-1]['lod'] = lod; s.p[-1]['ikiz'] = ikiz
        if ikiz: return o
        if ac_ and not o.get('elle'): ac(o, *ac_)
        return o
    def yaz(s, lods=(1.0, .42, .15), ek=None): s.lods = lods; return super().yaz(lods, ek)
    def _topla(s, objs, decim=None):
        j = s.lods.index(decim) - 1 if decim else -1; out = []; b = 0
        for p in objs:
            r = 1 if not decim else p['lod'][j] if p.get('lod') else decim
            if hasattr(r, 'data'): uv_aktar(p['low'], r); q = super()._topla([dict(p, low=r)], None)
            elif r <= 0: continue
            else: q = super()._topla([p], None if r >= 1 else r)
            F = q[5].reshape(-1, 3); K = q[0][F]; F = F[(np.linalg.norm(np.cross(K[:, 1] - K[:, 0], K[:, 2] - K[:, 0]), axis=1) > 1e-9)]; var, ye = np.unique(F, return_inverse=True); q = [x[var] for x in q[:5]] + [ye.ravel()] # alansız üçgenleri at
            q[5] = q[5] + b; b += len(q[0]); out.append(q)
        return [np.concatenate(a) for a in zip(*out)]
    def _uv(s, margin=.004):
        t = s.p; s.p = [p for p in t if not p.get('ikiz')]; super()._uv(margin); s.p = t; ad = {p['name']: p for p in t}
        for p in t:
            if not p.get('ikiz'): continue
            k = ad[p['ikiz'][0]]['low']
            n = len(k.data.loops); assert n == len(p['low'].data.loops); u = np.empty(n * 2, 'f'); k.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2)
            if p['ikiz'][1] == 'ayna':
                for f in k.data.polygons: l = list(f.loop_indices); u[l] = u[l[::-1]]
            p['low'].data.uv_layers[0].data.foreach_set('uv', u.ravel())
    def pisir(s, size=512, ss=2, ao=20, ao_uz=.35, ao_taban=.42, cev_taban=.55, norm_guc=.9, poz=None, ao_renk=.22):
        """kitaplıktaki pisir ile aynı, farkları: çevre AO'su bağlama duruşunda değil poz'da (kol duvağın içinden geçmesin), AO'nun bir payı renge de işler (elde boyanmış dursun)"""
        import time; t = time.time(); s._uv(); t1 = time.time(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; N = size * ss; img = bpy.data.images.new('pis', N, N, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'; w = sc.world or bpy.data.worlds.new('W'); sc.world = w
        try: w.light_settings.distance = ao_uz
        except Exception: pass
        diger = [(o, o.hide_render) for o in bpy.data.objects if o.type == 'MESH']
        for o, _ in diger: o.hide_render = True
        Rr = {}; tum = s.p; s.p = [p for p in tum if not p.get('ikiz')]; lo, ka, hi = s._patlat(); mats = {m for m in hi.data.materials if m}; mg = 6 * ss
        for ch in ['renk', 'uclu']: u = s._kanal(mats, ch); Rr[ch] = s._bake(lo, img, 'EMIT', 1, mg, [hi], ka); s._geri(u)
        Rr['normal'] = s._bake(lo, img, 'NORMAL', 1, mg, [hi], ka, normal_space='TANGENT'); a1 = s._bake(lo, img, 'AO', ao, mg, [hi], ka); hi.hide_render = True; VV = []
        for p in s.p: V = yaz_ag(p['low']); VV.append(poz.deri(V, s._agirlik(p, rig.g(V))) if poz else V)
        lo.data.vertices.foreach_set('co', np.concatenate(VV).ravel().astype('f')); lo.data.update(); esler = []; s.p = tum
        for p in tum: # dokusu ortak parçalar yalnız gölge düşürür
            if p.get('ikiz'): V = yaz_ag(p['low']); esler.append(sahne.ag('_es', poz.deri(V, s._agirlik(p, rig.g(V))) if poz else V, [tuple(f.vertices) for f in p['low'].data.polygons]))
        a2 = s._bake(lo, img, 'AO', ao, mg); from scipy.ndimage import gaussian_filter; a2 = gaussian_filter(a2, (1.6 * ss, 1.6 * ss, 0)); q1, q2 = np.sqrt(np.clip(a1, 0, 1)), np.sqrt(np.clip(a2, 0, 1)); Rr['ao'] = (ao_taban + (1 - ao_taban) * q1) * (cev_taban + (1 - cev_taban) * q2); Rr['renk'] = Rr['renk'] * (1 - ao_renk + ao_renk * q1 * q2)
        for o in (lo, ka, hi, *esler): bpy.data.objects.remove(o)
        for o, v in diger: o.hide_render = v
        from PIL import Image; kucult = lambda a: a.reshape(size, ss, size, ss, -1).mean((1, 3)); Rr = {k: kucult(v) for k, v in Rr.items()}; srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055); sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{s.out}/{s.name}_{n}.png')
        nr = .5 + (Rr['normal'] - .5) * norm_guc; sv(srgb(Rr['renk']), 'renk'); sv(np.stack([nr[..., 0], nr[..., 1], Rr['uclu'][..., 0]], -1), 'normal'); sv(np.stack([Rr['ao'].mean(-1), Rr['uclu'][..., 1], Rr['uclu'][..., 2]], -1), 'ek'); s.R = Rr; print(f'  pisirme: uv {t1 - t:.1f} sn, toplam {time.time() - t:.1f} sn', flush=True); return Rr
    def _kanal(s, mats, ch):
        u = super()._kanal(mats, ch)
        if ch == 'uclu': # köşeden gelen ışıma payını mavi kanala bağla
            for m in mats:
                b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
                if b and b.inputs['Emission Strength'].links: c = next(e[3][1] for e in u if e[0] == m.node_tree); m.node_tree.links.new(b.inputs['Emission Strength'].links[0].from_socket, c.inputs[2])
        return u
    def hizli(s, out='cg_out', lods=(1.0,)):
        """pişirmeden yaz: köşe rengi malzemeden okunur -> cg_out/ad.{json,bin,npy}"""
        yer = s.out; s.out = os.path.abspath(out); os.makedirs(s.out, exist_ok=True); s.yaz(lods=lods); s.out = yer; C = []
        for p in s.p:
            h = p['high']; me = h.data; V = yaz_ag(h); n = len(V); mi = np.zeros(n, int)
            for q in me.polygons: mi[list(q.vertices)] = q.material_index
            ms = [m for m in me.materials]; K = np.array([list(m.get('ort', (.3, .3, .3))) for m in ms])[mi]; E = np.array([m.get('isi', 0) for m in ms], float)[mi]
            at = me.attributes
            if 'uc' in at: pass
            if 'boya' in at: a = np.empty(n * 4, 'f'); at['boya'].data.foreach_get('color', a); a = a.reshape(-1, 4); q = np.empty(n, 'f'); at['boyaA'].data.foreach_get('value', q); K = K * (1 - q[:, None]) + a[:, :3] * q[:, None]
            if 'ton' in at: a = np.empty(n, 'f'); at['ton'].data.foreach_get('value', a); K = K * (1 + a[:, None])
            if 'isi' in at: a = np.empty(n, 'f'); at['isi'].data.foreach_get('value', a); E = np.maximum(E, a)
            P = s._topla([p])[0]; _, i = cKDTree(V).query(rig.bl(P), k=min(4, n)); i = i.reshape(len(P), -1); C.append(np.concatenate([K[i].mean(1), E[i].mean(1)[:, None]], 1))
        np.save(f'{os.path.abspath(out)}/{s.name}.npy', np.concatenate(C).astype('f4'))
# ---- duruş yardımı ----
class Poz:
    """kaynak klibin t anındaki deri matrisleri; ileri: bağlama -> duruş, geri: duruş -> bağlama (Blender uzayı). sarkit: {zincir adı: Blender yönü} o zincirleri o yöne asılı say (kumaş hesabının denge hali)"""
    def __init__(s, isk, klip, t, sarkit=None):
        Q, P = isk.k.clip(klip); i = min(int(round(t * isk.k.fps)), len(Q) - 1); RQ, RP = isk.poz(Q[i:i + 1], P[i:i + 1]); RQ, RP = RQ[0], RP[0]
        for z in isk.zincir:
            if not sarkit or z['name'] not in sarkit: continue
            ids = z['ids']; uc = [isk.J[j] for j in ids] + [z['son']]; p = RP[ids[0]].copy(); hd = rig.g(np.array(sarkit[z['name']], float))
            for n, j in enumerate(ids): d = np.array(uc[n + 1]) - uc[n]; d1 = rig.qrot(rig.qmul(RQ[j], rig.qinv(isk.B[j])), d); q = rig.qfromto(d1, hd); RQ[j] = rig.qmul(q, RQ[j]); RP[j] = p; p = p + rig.qrot(q, d1)
        s.RQ, s.RP, s.isk = RQ, RP, isk; s.M = isk.deri(RQ[None], RP[None])[0]
    def ileri(s, k, p): M = s.M[s.isk.id(k)]; return rig.bl(np.einsum('ij,...j->...i', M[:, :3], rig.g(np.asarray(p, float))) + M[:, 3])
    def geri(s, k, p): M = s.M[s.isk.id(k)]; return rig.bl(np.einsum('ji,...j->...i', M[:, :3], rig.g(np.asarray(p, float)) - M[:, 3]))
    def yon(s, k, d): M = s.M[s.isk.id(k)]; return rig.bl(np.einsum('ji,...j->...i', M[:, :3], rig.g(np.asarray(d, float)))) # duruştaki yönü bağlamaya çevir
    def deri(s, V, A): I, W = rig.ilk4(A); return rig.bl(s.isk.uygula(s.M, rig.g(np.asarray(V, float)), I, W))
# ---- iki yüzlü kumaş: aynı f(u, v) yüzeyinden ayrıntılı ve düşük çokgen ----
def _izgara(f, nu, nv, kapali, v0=0.0, v1=1.0): return np.array([[f(i / (nu if kapali else nu - 1), L(v0, v1, j / (nv - 1))) for i in range(nu)] for j in range(nv)], float)
def _norm(G, kapali):
    du = np.roll(G, -1, 1) - np.roll(G, 1, 1) if kapali else np.gradient(G, axis=1); dv = np.gradient(G, axis=0); n = np.cross(dv, du); return n / (np.linalg.norm(n, axis=2, keepdims=True) + 1e-9)
KUM = {} # kumaş adı -> yüksek ağın köşe başına (u, v, dış yüz mü) değerleri
def kumas(ad, f, hi, lo, k=.007, kapali=True, ic_v=0.0, ic_lo=None, mat=None, ic_mat=None, yon=1, yelpaze=None, ic_uv=.6, pay=.002):
    """f(u, v) -> xyz, v yukarıdan aşağı. hi/lo: (nu, nv). k: kalınlık. ic_v: iç yüz v bunun altından başlar (1 = iç yüz yok), ic_lo: iç yüzün (nu, nv)'si. yon: dış yüz işareti. yelpaze: UV'nin açıldığı açı (radyan) ya da None (dikdörtgen)
    döner: (yüksek, düşük 'elle' UV'li)"""
    G = _izgara(f, *hi, kapali); N = _norm(G, kapali) * yon; nu, nv = hi; c = nu if kapali else nu - 1; V = np.concatenate([(G + N * k / 2).reshape(-1, 3), (G - N * k / 2).reshape(-1, 3)]); b = nu * nv; q = lambda j, i: j * nu + i % nu
    D = [(q(j, i), q(j + 1, i), q(j + 1, i + 1), q(j, i + 1)) for j in range(nv - 1) for i in range(c)]; I = [tuple(x + b for x in t[::-1]) for t in D]; K = []
    for j in (0, nv - 1): K += [(q(j, i), q(j, i + 1), q(j, i + 1) + b, q(j, i) + b) if j else (q(j, i + 1), q(j, i), q(j, i) + b, q(j, i + 1) + b) for i in range(c)]
    if not kapali: K += [(q(j + 1, 0), q(j, 0), q(j, 0) + b, q(j + 1, 0) + b) for j in range(nv - 1)] + [(q(j, nu - 1), q(j + 1, nu - 1), q(j + 1, nu - 1) + b, q(j, nu - 1) + b) for j in range(nv - 1)]
    cev = (lambda t: t[::-1]) if yon < 0 else (lambda t: t); F = [cev(t) for t in D + K + I]; h = sahne.ag(ad, V, F); h.data.materials.clear(); [h.data.materials.append(m) for m in (mat, ic_mat) if m]
    uu, vv = np.meshgrid(np.arange(nu) / c, np.linspace(0, 1, nv)); KUM[ad] = (np.tile(uu.ravel(), 2), np.tile(vv.ravel(), 2), np.repeat([1.0, 0.0], nu * nv))
    if ic_mat: h.data.polygons.foreach_set('material_index', [0] * (len(D) + len(K)) + [1] * len(I))
    VV, FF, UV = [], [], []; b = 0
    for yuz, (mu, mv), v0 in ((1, lo, 0.0), (-1, ic_lo or (lo[0], max(2, round((lo[1] - 1) * (1 - ic_v)) + 1)), ic_v)):
        if yuz < 0 and ic_v >= 1: continue
        G = _izgara(f, mu, mv, kapali, v0, 1.0); N = _norm(G, kapali) * yon; P = G + N * (k / 2 + pay) * yuz; c = mu if kapali else mu - 1; VV.append(P.reshape(-1, 3)); ol = 1.0 if yuz > 0 else ic_uv; dy = np.concatenate([np.zeros((1, mu)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)]); gen = np.linalg.norm(np.diff(np.concatenate([P, P[:, :1]], 1) if kapali else P, axis=1), axis=2).sum(1); boy = dy[-1].max()
        def uv(j, i):
            t = i / c
            if yelpaze: r0 = max(1e-3, gen[0] / yelpaze - .0); r = r0 + dy[j, i % mu]; a = (t - .5) * yelpaze * (1 if yuz > 0 else -1); return (math.sin(a) * r * ol, math.cos(a) * r * ol)
            return ((t - .5) * gen.max() * (1 if yuz > 0 else -1) * ol, -dy[j, i % mu] * ol)
        for j in range(mv - 1):
            for i in range(c):
                t = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]; t = t[::-1] if yon * yuz < 0 else t; FF.append(tuple(b + a * mu + e % mu for a, e in t)); UV += [np.array(uv(a, e)) + [0, 0 if yuz > 0 else 40] for a, e in t]
        b += mu * mv
    l = sahne.ag(ad + '_d', np.concatenate(VV), FF); w = l.data.uv_layers.new(name='elle'); w.data.foreach_set('uv', np.array(UV, 'f').ravel()); l.hide_render = True; return h, l
def zagirlik(isk, cs, ust, bol, tur=True, guc=1.6):
    """kumaş zinciri ağırlığı. cs = [(açı ya da yer, [kemik adları])], ust: bağlandığı kemik adı ya da {ad: pay}; bol(V Blender) -> (açı/yer, v 0..1 zincir boyunca)"""
    def f(Vg):
        a, v = bol(rig.bl(Vg)); A = np.zeros((len(Vg), len(isk.names))); an = np.array([c[0] for c in cs]); n = len(cs[0][1]); d = np.abs(a[:, None] - an); d = np.abs((d + math.pi) % (2 * math.pi) - math.pi) if tur else d; w = 1 / (d + .02) ** guc
        if len(cs) > 2: w = np.where(w >= np.sort(w, 1)[:, -2:-1], w, 0) # yalnız en yakın iki zincir
        w /= w.sum(1, keepdims=True); s = np.clip(v, 0, 1) * n; x = np.minimum(np.where(s < .5, s * 2, s + .5), n); U = ust if isinstance(ust, dict) else {ust: 1.0} # x: 0 üst kemik, i zincirin i. kemiği
        for i in range(n + 1):
            t = np.clip(1 - np.abs(x - i), 0, 1)
            if i == 0:
                for b, p in U.items(): A[:, isk.id(b)] += t * p
            else:
                for q, (_, ks) in enumerate(cs): A[:, isk.id(ks[i - 1])] += w[:, q] * t
        return A
    return f
def hedefle(isk, klip, t, kemik, cocuk, yon):
    """kemiğe öyle bir sabit ek dönüş ver ki o kaynak klibin t anında cocuk eklemine doğru yönü 'yon' (Blender uzayı) olsun; ek dönüş bütün kliplerde kalır"""
    Q, P = isk.k.clip(klip); f = min(int(round(t * isk.k.fps)), len(Q) - 1); RQ, _ = isk.poz(Q[f:f + 1], P[f:f + 1]); i = isk.id(kemik); h = rig.qrot(rig.qinv(rig.qmul(RQ[0, i], rig.qinv(isk.B[i]))), rig.g(np.array(yon, float))); isk.B[i] = rig.qmul(rig.qinv(rig.qfromto(np.array(isk.J[isk.id(cocuk)]) - isk.J[i], h)), isk.B[i])
def kaydir(isk, kemik, eksen, der):
    """kemiğe bütün kliplerde geçerli sabit ek dönüş ver (bağlama çerçevesini kaydırır). eksen: Blender uzayı, bağlama duruşunda"""
    i = isk.id(kemik); isk.B[i] = rig.qmul(rig.qinv(rig.qaxis(rig.g(np.array(eksen, float)), der)), isk.B[i])
