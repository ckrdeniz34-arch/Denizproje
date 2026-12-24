"""Kale ordusunun (solgun, muhafiz, komutan_v) ortak araçları: iki çözünürlüklü ızgara parçalar, elle boyama, beden kesiti, ucuz önizleme.
Uzay: Blender (z yukarı, karakter -y'ye bakar, sol eli +x). Yüksek ve düşük ağ aynı f(u, v) işlevinden çıkar: siluet temiz, pişirme tam oturur."""
import sys, os, math, numpy as np, bpy
sys.path.insert(0, 'bl_lib')
import sahne, rig, giysi as g
from pisir import Karakter, uygula_mod, yaz_ag, ucgen, sec
from pisir import kopya as g_kopya
from mathutils import Vector
from mathutils.bvhtree import BVHTree
KD = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
L = lambda a, b, t: a + (b - a) * t
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
birim = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def lin(h): c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
# ---------------------------------------------------------------- gürültü
def gur(P, olcek, tohum=0, okt=3):
    """3B değer gürültüsü, 0..1 (numpy, hızlı)"""
    P = np.asarray(P, float).reshape(-1, 3) / olcek + tohum * 17.31 + 100; t, a, s = 0., 1., 0.
    for _ in range(okt):
        i = np.floor(P).astype(np.int64); f = P - i; f = f * f * (3 - 2 * f)
        def h(x, y, z): n = ((i[:, 0] + x) * 374761393 + (i[:, 1] + y) * 668265263 + (i[:, 2] + z) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
        k = [[[h(x, y, z) for z in (0, 1)] for y in (0, 1)] for x in (0, 1)]; z = lambda x, y: k[x][y][0] * (1 - f[:, 2]) + k[x][y][1] * f[:, 2]; y_ = lambda x: z(x, 0) * (1 - f[:, 1]) + z(x, 1) * f[:, 1]
        t = t + a * (y_(0) * (1 - f[:, 0]) + y_(1) * f[:, 0]); s += a; a *= .5; P = P * 2.03 + 7.7
    return t / s
# ---------------------------------------------------------------- ağ
def ag_hizli(ad, V, F, uv=None):
    """dörtgen/üçgen listesinden (numpy, -1 dolgulu olabilir) hızlı ağ. uv: köşe-döngü başına (nF, 4, 2)"""
    V = np.asarray(V, 'f').reshape(-1, 3); F = np.asarray(F, np.int64); n = (F >= 0).sum(1); me = bpy.data.meshes.new(ad); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); D = F[F >= 0]; me.loops.add(len(D)); me.loops.foreach_set('vertex_index', D.astype('i')); me.polygons.add(len(F)); bas = np.concatenate([[0], np.cumsum(n)[:-1]]); me.polygons.foreach_set('loop_start', bas.astype('i')); me.polygons.foreach_set('loop_total', n.astype('i')); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True)
    if uv is not None: l = me.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.asarray(uv, 'f').reshape(-1, F.shape[1], 2)[F >= 0].ravel())
    o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); return o
def izgara_ag(ad, P, kapali=False, ters=False, uv=False, tepe=None, dip=None, kaynak=True, bol=None, hazir=None):
    """P: (nv, nu, 3). kapali: u yönünde kapanır. uv: yay boyundan 'elle' UV; bol: sütun sınırları [0, .., nu] -> açılım o sütunlardan kesilir. tepe/dip: ilk/son satır tek noktaya iniyorsa üçgenle.
    hazir: (K, sütunlar, satırlar) -> UV, pişmiş ağın K[grup, satır, sütun] tablosundan okunur (alt ayrıntı düzeyleri)"""
    nv, nu = P.shape[:2]; j, i = np.meshgrid(np.arange(nv - 1), np.arange(nu if kapali else nu - 1), indexing='ij'); j, i = j.ravel(), i.ravel(); k = (i + 1) % nu; F = np.stack([j * nu + i, (j + 1) * nu + i, (j + 1) * nu + k, j * nu + k], 1); IJ = np.stack([np.stack([i, j], 1), np.stack([i, j + 1], 1), np.stack([i + 1, j + 1], 1), np.stack([i + 1, j], 1)], 1); U = None; bs = np.array(bol or [0, 10 ** 6])
    if hazir is not None: K, su, sa = hazir; gr = np.searchsorted(bs, np.array(su)[i], 'right') - 1; U = K[gr[:, None], np.array(sa)[IJ[..., 1]], np.array(su)[IJ[..., 0]]]; IJ = IJ.copy()
    elif uv:
        gr = np.searchsorted(bs, i, 'right') - 1; Q = np.concatenate([P, P[:, :1]], 1) if kapali else P; du = np.linalg.norm(np.diff(Q, axis=1), axis=2); X = np.concatenate([np.zeros((nv, 1)), np.cumsum(du, 1)], 1); n = X.shape[1] - 1; sol, sag = np.minimum(bs[gr], n), np.minimum(bs[gr + 1], n); G = X[:, -1].max() * 1.1; dv = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1); Y = np.concatenate([[0], np.cumsum(dv)]); J_ = IJ[..., 1]; U = np.stack([X[J_, IJ[..., 0]] - (X[J_, sol[:, None]] + X[J_, sag[:, None]]) / 2 + gr[:, None] * G, -Y[J_]], -1); IJ = IJ.copy(); IJ[..., 0] += 1000 * gr[:, None]
    if tepe or dip: # tek noktaya inen uçta yozlaşmış dörtgen yerine üçgen
        F = F.copy()
        if tepe: F[j == 0, 3] = -1
        if dip: F[j == nv - 2, 2] = -1
    if ters: F = F[:, ::-1]; IJ = IJ[:, ::-1]; U = U[:, ::-1] if U is not None else None
    if tepe or dip: o = np.argsort(F < 0, axis=1, kind='stable'); F = np.take_along_axis(F, o, 1); IJ = np.take_along_axis(IJ, o[..., None], 1); U = np.take_along_axis(U, o[..., None], 1) if U is not None else None # -1'ler sona
    ob = ag_hizli(ad, P.reshape(-1, 3), F, U)
    if uv: l = ob.data.uv_layers.new(name='gij'); l.data.foreach_set('uv', IJ.astype('f').reshape(-1, F.shape[1], 2)[F >= 0].ravel()); ob.data.uv_layers.active_index = 0
    if kaynak and (tepe or dip): birlestir_yakin(ob, 1e-5)
    return ob
def birlestir_yakin(o, d=1e-4):
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=d); bmesh.ops.dissolve_degenerate(b, dist=1e-7, edges=b.edges); b.to_mesh(o.data); b.free(); o.data.update(); return o
def normal_izgara(P, kapali=False, ters=False):
    """ızgara normalleri (sonlu fark). Yön izgara_ag yüzleriyle aynı"""
    du = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if kapali else np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(dv, du); n = birim(n); return -n if ters else n
def duz(nu, nv, kapali=False): u = np.arange(nu) / nu if kapali else np.linspace(0, 1, nu); return np.meshgrid(u, np.linspace(0, 1, nv))
# ---------------------------------------------------------------- boya
_mal = {}
def malz(ad, kabart=.0008, olcek=120, kirli=.35, benek=.10, isima=None, cizgi=None):
    """boyayı köşelerden okuyan malzeme: 'rk' renk, 'pm' (pürüz, metal). kirli: girinti koyu, çıkıntı açık. benek: ince ton oynaması. cizgi: (eksen, sıklık) dokuma"""
    if ad in _mal: return _mal[ad]
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; K = nt.links.new; b = N['Principled BSDF']; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'rk'; pm = N.new('ShaderNodeAttribute'); pm.attribute_name = 'pm'; s = N.new('ShaderNodeSeparateColor'); K(pm.outputs['Color'], s.inputs[0]); K(s.outputs[0], b.inputs['Roughness']); K(s.outputs[1], b.inputs['Metallic'])
    tc = N.new('ShaderNodeTexCoord'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = olcek * .35; no.inputs['Detail'].default_value = 5; K(tc.outputs['Object'], no.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = 1 - benek; r.inputs['To Max'].default_value = 1 + benek; K(no.outputs[0], r.inputs['Value'])
    ge = N.new('ShaderNodeNewGeometry'); q = N.new('ShaderNodeMapRange'); q.inputs['From Min'].default_value = .43; q.inputs['From Max'].default_value = .57; q.inputs['To Min'].default_value = 1 - kirli; q.inputs['To Max'].default_value = 1 + kirli; K(ge.outputs['Pointiness'], q.inputs['Value']); c = N.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; K(r.outputs[0], c.inputs[0]); K(q.outputs[0], c.inputs[1]); v = N.new('ShaderNodeVectorMath'); v.operation = 'SCALE'; K(a.outputs['Color'], v.inputs[0]); K(c.outputs[0], v.inputs['Scale']); K(v.outputs[0], b.inputs['Base Color'])
    n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = olcek; n2.inputs['Detail'].default_value = 4; K(tc.outputs['Object'], n2.inputs['Vector']); h = n2.outputs[0]
    if cizgi: w = N.new('ShaderNodeTexWave'); w.bands_direction = cizgi[0]; w.inputs['Scale'].default_value = cizgi[1]; w.inputs['Distortion'].default_value = 2; K(tc.outputs['Object'], w.inputs['Vector']); ad_ = N.new('ShaderNodeMath'); K(h, ad_.inputs[0]); K(w.outputs['Fac'], ad_.inputs[1]); h = ad_.outputs[0]
    if kabart: bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = kabart; K(h, bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
    if isima: b.inputs['Emission Color'].default_value = (*lin(isima), 1); b.inputs['Emission Strength'].default_value = 1
    _mal[ad] = m; return m
class Boya:
    """köşe köşe boyama. Boya(V, '#renk', '#renk2', olcek) -> .kat('#renk', maske, puruz, metal) -> .carp(dizi) -> .yaz(o, malzeme)"""
    def __init__(s, V, renk, renk2=None, olcek=.12, tohum=1, puruz=.75, metal=0.):
        s.V = np.asarray(V, float).reshape(-1, 3); n = ss(.32, .68, gur(s.V, olcek, tohum))[:, None]; s.c = lin(renk) * (1 - n) + lin(renk2 or renk) * n; s.p = np.full(len(s.V), float(puruz)); s.m = np.full(len(s.V), float(metal))
    def kat(s, renk, w, puruz=None, metal=None):
        w = np.clip(np.broadcast_to(np.asarray(w, float).ravel(), len(s.V)), 0, 1); s.c = s.c * (1 - w[:, None]) + lin(renk) * w[:, None]
        if puruz is not None: s.p = s.p * (1 - w) + puruz * w
        if metal is not None: s.m = s.m * (1 - w) + metal * w
        return s
    def carp(s, k): s.c = s.c * np.asarray(k, float).ravel()[:, None]; return s
    def firca(s, guc=.12, olcek=.05, tohum=3): """yumuşak fırça lekesi"""; return s.carp(1 + guc * (gur(s.V * [1, 1, .45], olcek, tohum) - .5) * 2)
    def yaz(s, o, m):
        me = o.data; n = len(me.vertices); assert n == len(s.V), (o.name, n, len(s.V)); a = me.attributes.new('rk', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.clip(s.c, .0008, 1), np.ones((n, 1))], 1).astype('f').ravel()); b = me.attributes.new('pm', 'FLOAT_COLOR', 'POINT'); b.data.foreach_set('color', np.stack([np.clip(s.p, .05, 1), np.clip(s.m, 0, 1), np.zeros(n), np.ones(n)], 1).astype('f').ravel()); me.materials.clear(); me.materials.append(m); return o
def isik(N, guc=.22): """boyalı ışık: yukarı bakan yüz açık, aşağı bakan koyu"""; return 1 + guc * np.asarray(N, float).reshape(-1, 3)[:, 2]
def indir(o, tris, ad=None, sis=0.):
    """düşük çokgen kopya"""
    q = g_kopya(o, ad or o.name + '_d'); uygula_mod(q); q.data.materials.clear()
    if sis: g.sisir(q, sis)
    d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / ucgen(q)); d.use_collapse_triangulate = True; uygula_mod(q); return q
def uv_iki_yuz(o, yon, yuk):
    """iki parça düz izdüşüm: yon'a bakan yüzler ve ona ters bakanlar (el, ayak). yuk: parçanın uzun ekseni"""
    y = birim(yon); a = birim(np.asarray(yuk, float) - y * (np.asarray(yuk, float) @ y)); b = np.cross(y, a); me = o.data; V = yaz_ag(o); l = me.uv_layers.new(name='elle'); U = np.zeros((len(me.loops), 2)); G = np.ptp(V @ b) * 1.3
    for f in me.polygons:
        n = np.array(f.normal); s_ = 1 if n @ y >= 0 else -1
        for li in f.loop_indices: p = V[me.loops[li].vertex_index]; U[li] = (p @ b * s_ + (0 if s_ > 0 else G), p @ a)
    l.data.foreach_set('uv', U.astype('f').ravel()); return o
def uv_dikis(o, yon):
    """iki parça açılım: dikiş, yon'a bakan ve ters bakan yüzlerin sınırında (el, ayak). Düz izdüşümün aksine yan yüzler ezilmez"""
    import bmesh; y = Vector(birim(yon)); b = bmesh.new(); b.from_mesh(o.data); yan = {f: f.normal.dot(y) >= 0 for f in b.faces}
    for _ in range(3): # tek kalmış yüzleri komşularına uydur
        for f in b.faces: k = [yan[g_] for e in f.edges for g_ in e.link_faces if g_ is not f]; yan[f] = (not yan[f]) if k and sum(q != yan[f] for q in k) >= 2 else yan[f]
    for e in b.edges: e.seam = len(e.link_faces) == 2 and yan[e.link_faces[0]] != yan[e.link_faces[1]]
    b.to_mesh(o.data); b.free(); l = o.data.uv_layers.new(name='elle'); o.data.uv_layers.active = l; gz = o.hide_get(); sec([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.02); bpy.ops.object.mode_set(mode='OBJECT'); return o
def uv_silindir(o, merkez, on, yuk=(0, 0, 1), r=None):
    """bir eksen çevresinde tek parça açılım; dikiş 'on' yönünün tam arkasında. r: açı birimi için yarıçap"""
    z = birim(yuk); f = birim(np.asarray(on, float) - z * (np.asarray(on, float) @ z)); x = np.cross(z, f); me = o.data; V = yaz_ag(o) - np.asarray(merkez, float); l = me.uv_layers.new(name='elle'); U = np.zeros((len(me.loops), 2)); a = np.arctan2(V @ x, V @ f); rr = np.hypot(V @ x, V @ f); R_ = r or np.median(rr); h = V @ z
    for p in me.polygons:
        c = V[list(p.vertices)].mean(0); a0 = math.atan2(c @ x, c @ f)
        for li in p.loop_indices: i = me.loops[li].vertex_index; d = (a[i] - a0 + math.pi) % (2 * math.pi) - math.pi; U[li] = ((a0 + d) * R_ * (.35 + .65 * min(1, rr[i] / R_)), h[i])
    l.data.foreach_set('uv', U.astype('f').ravel()); return o
def agiz_kapat(o, H, dudak=(-.055, -.005), en=.036, derin=-.03):
    """MH başındaki ağız boşluğunu sil, dudak arasını kapat. H: baş eklemi; dudak: (alt, üst) z payı"""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); t = BVHTree.FromBMesh(b); sil = []
    for f in b.faces:
        c = f.calc_center_median(); q = c - Vector(H)
        if abs(q.x) > en or not dudak[0] < q.z < dudak[1] or q.y > derin: continue
        r = t.ray_cast(c + Vector((0, -.0012, 0)), Vector((0, -1, 0)), .08)
        if r[0] is not None or f.normal.y > .35: sil.append(f)
    bmesh.ops.delete(b, geom=sil, context='FACES'); ad = [v for v in b.verts if not v.link_faces]; bmesh.ops.delete(b, geom=ad, context='VERTS')
    k = [e for e in b.edges if e.is_boundary and all(abs(v.co.x - H[0]) < en + .01 and dudak[0] - .01 < v.co.z - H[2] < dudak[1] + .01 and v.co.y - H[1] < derin + .01 for v in e.verts)]; n = len(bmesh.ops.holes_fill(b, edges=k, sides=0)['faces']); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 6]); b.normal_update(); b.to_mesh(o.data); b.free(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); print('  agiz: silinen', len(sil), 'kapanan', n); return o
def adalar(o):
    """UV adaları: [(döngü noları, uv)] – komşu yüzler ortak kenarda aynı UV'yi paylaşıyorsa aynı ada"""
    me = o.data; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float); n = len(me.polygons); ust = list(range(n)); D = {}
    def kok(a):
        while ust[a] != a: ust[a] = ust[ust[a]]; a = ust[a]
        return a
    for f in me.polygons:
        li = list(f.loop_indices)
        for a, b in zip(li, li[1:] + li[:1]):
            va, vb = me.loops[a].vertex_index, me.loops[b].vertex_index; e = (va, vb) if va < vb else (vb, va); u = (uv[a], uv[b]) if va < vb else (uv[b], uv[a])
            for g_, w in D.setdefault(e, []):
                if np.abs(u[0] - w[0]).max() < 1e-5 and np.abs(u[1] - w[1]).max() < 1e-5: ust[kok(f.index)] = kok(g_)
            D[e].append((f.index, u))
    G = {}
    for f in me.polygons: G.setdefault(kok(f.index), []).extend(f.loop_indices)
    return [(np.array(l), uv[l]) for l in G.values()], uv
def en_kucuk_kutu(P):
    """en küçük alanlı dikdörtgene döndür -> (döndürülmüş noktalar 0'dan başlar, en, boy)"""
    from scipy.spatial import ConvexHull
    try: H = P[ConvexHull(P).vertices]
    except Exception: H = P
    e = np.diff(np.concatenate([H, H[:1]]), axis=0); en = None
    for a in np.unique(np.round(np.arctan2(e[:, 1], e[:, 0]) % (math.pi / 2), 4)):
        R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); q = H @ R.T; w = np.ptp(q, axis=0)
        if en is None or w[0] * w[1] < en[0]: en = (w[0] * w[1], R, q.min(0), w)
    return P @ en[1].T - en[2], en[3][0], en[3][1]
def yerlestir(B, m):
    """MaxRects: kutuları (en, boy) birim kareye sığdır; en büyük ölçeği ikiye bölerek ara. -> ölçek, [(x, y, döndü)]"""
    S = sorted(range(len(B)), key=lambda i: (-max(B[i]), -min(B[i])))
    def dene(k):
        bos = [(0., 0., 1., 1.)]; Y = [None] * len(B)
        for i in S:
            w0, h0 = B[i][0] * k + m, B[i][1] * k + m; en = None
            for x, y, W, H in bos:
                for don, (w, h) in enumerate(((w0, h0), (h0, w0))):
                    if w <= W + 1e-9 and h <= H + 1e-9:
                        p = (min(W - w, H - h), max(W - w, H - h))
                        if en is None or p < en[0]: en = (p, x, y, w, h, don)
            if en is None: return None
            _, X, Y_, w, h, don = en; Y[i] = (X, Y_, don); yeni = []
            for x, y, W, H in bos:
                if X >= x + W - 1e-9 or X + w <= x + 1e-9 or Y_ >= y + H - 1e-9 or Y_ + h <= y + 1e-9: yeni.append((x, y, W, H)); continue
                if X > x + 1e-6: yeni.append((x, y, X - x, H))
                if X + w < x + W - 1e-6: yeni.append((X + w, y, x + W - X - w, H))
                if Y_ > y + 1e-6: yeni.append((x, y, W, Y_ - y))
                if Y_ + h < y + H - 1e-6: yeni.append((x, Y_ + h, W, y + H - Y_ - h))
            bos = [a for j, a in enumerate(yeni) if not any(j != q and b[0] <= a[0] + 1e-9 and b[1] <= a[1] + 1e-9 and b[0] + b[2] >= a[0] + a[2] - 1e-9 and b[1] + b[3] >= a[1] + a[3] - 1e-9 and (b != a or q < j) for q, b in enumerate(yeni))]
        return Y
    lo, hi, son = 0., math.sqrt(1 / sum(w * h for w, h in B)) * 1.02, None
    for _ in range(13):
        k = (lo + hi) / 2; r = dene(k)
        if r: lo, son = k, (k, r)
        else: hi = k
    return son
# ---------------------------------------------------------------- parça listesi
class Figur:
    """parçaları toplar, önizler, pişirir. izgara(...) iki çözünürlüklü parça kurar; ekle(...) hazır nesne alır"""
    def __init__(s, ad, m, isk): s.ad, s.m, s.isk, s.P, s.V = ad, m, isk, [], m.verts(); s.J = {n: rig.bl(isk.J[i]) for i, n in enumerate(isk.names)}
    def ekle(s, ad, high, low=None, bag='oto', onem=1.0, kafes=.010, yum=1, tris=None, keskin=None, lod=None, iz=None):
        s.P.append(dict(ad=ad, high=high, low=low, bag=bag, onem=onem, kafes=kafes, yum=yum, tris=tris, keskin=keskin, lod=lod, iz=iz)); (setattr(low, 'hide_render', True) if low else None); return high
    def izgara(s, ad, f, yuk, us, vs, mal, boya, kab=None, kapali=False, ref=None, ters=None, ic=False, bag='oto', onem=1.0, kafes=.012, yum=1, tepe=False, dip=False, keskin=None, alt=None, lod=None, bol=None):
        """f(U, V) -> (..., 3) yüzey. yuk: (NU, NV) yüksek çözünürlük. us, vs: düşük ağın u ve v durakları. kab(U, V) -> yüksek ağa kabartı (m). boya(u, v, P, N) -> Boya.
        ref: iç nokta (yön buradan dışarı); verilmezse satır ortası. ic: iç yüz (yön ters). alt: düşük ağa özel f. bol: açılımın kesileceği düşük sütunlar.
        lod: (LOD1, LOD2); her biri (sütun nolar, satır nolar[, kalınlaştır]) | None (at) | sayı (sadeleştir)"""
        U, V = duz(*yuk, kapali); P = f(U, V)
        if ters is None: n = normal_izgara(P, kapali); m_ = P.mean(1, keepdims=True) if ref is None else np.asarray(ref, float); ters = float((n * birim(P - m_)).sum()) < 0
        t = bool(ters) != bool(ic); N = normal_izgara(P, kapali, t); P = P + N * kab(U, V)[..., None] if kab else P; hi = izgara_ag(ad, P, kapali, t, tepe=tepe, dip=dip, kaynak=False); N = normal_izgara(P, kapali, t); boya(U.ravel(), V.ravel(), P.reshape(-1, 3), N.reshape(-1, 3)).yaz(hi, mal)
        UL, VL = np.meshgrid(np.asarray(us, float), np.asarray(vs, float)); PL = (alt or f)(UL, VL); lo = izgara_ag(ad + '_d', PL, kapali, t, uv=True, tepe=tepe, dip=dip, bol=bol); s.ekle(ad, hi, lo, bag, onem, kafes, yum, keskin=keskin, lod=lod, iz=dict(P=PL, kapali=kapali, ters=t, tepe=tepe, dip=dip, bol=bol)); return hi, lo, t
    def karakter(s, out='cikti', ad=None):
        body = s.m.part('body')[0]; k = Kar(ad or s.ad, s.isk, (rig.g(s.V[body]), rig.mh_agirlik(s.m, s.isk)[body]), out)
        for p in s.P: k.parca(p['ad'], p['high'], p['tris'], p['bag'], p['onem'], low=p['low'], kafes=p['kafes'], yumusat=p['yum'], keskin=p['keskin']); k.p[-1]['lod'], k.p[-1]['iz'] = p['lod'], p['iz']
        k.paylar(); s.k = k; print('toplam LOD0:', sum(ucgen(q['low']) for q in k.p)); return k
class Kar(Karakter):
    """Karakter + hızlı/iyi UV yerleşimi seçimi (taslakta AABB 0.03 sn, sonda CONCAVE)"""
    yerlesim = 'KUTU'
    def pisir(s, *a, **k):
        """ışıyan yerde (göz, cam) AO sıfır: gök yansıması kızılı pembeye çevirmesin"""
        r = Karakter.pisir(s, *a, **k); from PIL import Image; f = f'{s.out}/{s.name}_ek.png'; e = np.asarray(Image.open(f).convert('RGB')).astype(float); e[..., 0] *= 1 - np.clip(e[..., 2] / 255, 0, 1); Image.fromarray((e + .5).astype('u1')).save(f); return r
    def paylar(s):
        """dokuda metre başına piksel tahmini ve en büyük parçalar"""
        A = {}
        for p in s.p: me = p['low'].data; me.calc_loop_triangles(); V = yaz_ag(p['low']); T = np.array([t.vertices[:] for t in me.loop_triangles]); A[p['name']] = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum() / 2 * p['onem'] ** 2
        t = sum(A.values()); d = math.sqrt(512 * 512 * .66 / t); print(f'  toplam pay {t:.2f} m2 -> onem 1 icin {d:.0f} px/m;', ' '.join(f'{k}={v / t * 100:.1f}%' for k, v in sorted(A.items(), key=lambda q: -q[1])[:14]))
    def _lod_ag(s, p, sv):
        """parçanın sv. ayrıntı düzeyindeki ağı (None: çizilmez). Izgara parçada satır/sütun seçilir: UV ve siluet birebir kalır"""
        d = p['lod'][sv - 1] if p.get('lod') is not None else max(8, int(ucgen(p['low']) * (.42, .15)[sv - 1])); o = p['low']
        if d is None: return None
        if isinstance(d, (int, np.integer)):
            if ucgen(o) <= d: return o
            o = g_kopya(o, '_lod'); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = d / ucgen(o); m.use_collapse_triangulate = True; uygula_mod(o); return o
        if d[0] == 'ucgen': # elle verilen üçgenler (köşe no); UV köşeden okunur
            me = o.data; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); K = np.zeros((len(me.vertices), 2)); K[lv] = uv.reshape(-1, 2); T = np.array(d[1]); u = np.unique(T); q = np.zeros(len(me.vertices), int); q[u] = np.arange(len(u)); return ag_hizli('_lod', yaz_ag(o)[u], q[T], K[T])
        z = p['iz']; P = z['P']; me = o.data; n = len(me.loops); a, b = np.empty(n * 2, 'f'), np.empty(n * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', a); me.uv_layers['gij'].data.foreach_get('uv', b); ij = np.round(b.reshape(-1, 2)).astype(int); gr = ij[:, 0] // 1000; K = np.zeros((gr.max() + 1, P.shape[0], P.shape[1] + 1, 2)); K[gr, ij[:, 1], ij[:, 0] % 1000] = a.reshape(-1, 2)
        c = sorted(set(d[0]) | set((z['bol'] or [0])[:-1])); r = list(d[1]); Q = P[r][:, c]; Q = (lambda o: o + (Q - o) * d[2])(Q.mean(1, keepdims=True)) if len(d) > 2 else Q; return izgara_ag('_lod', Q, z['kapali'], z['ters'], uv=True, tepe=z['tepe'] and r[0] == 0, dip=z['dip'] and r[-1] == P.shape[0] - 1, bol=z['bol'], hazir=(K, c + ([P.shape[1]] if z['kapali'] else []), r))
    def _topla(s, objs, decim=None):
        if not decim: return Karakter._topla(s, objs, None)
        sv = 1 if decim > .3 else 2; Q = []; yeni = []
        for p in objs:
            o = s._lod_ag(p, sv)
            if o is None: continue
            if o is not p['low']: yeni.append(o)
            if p.get('keskin') and o is not p['low']: sec([o]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(p['keskin']))
            q = dict(p); q['low'] = o; Q.append(q)
        r = Karakter._topla(s, Q, None); print(f'  LOD{sv}:', ' '.join(f"{q['name']}={ucgen(q['low'])}" for q in Q)); [bpy.data.objects.remove(o) for o in yeni]; return r
    def _uv(s, margin=0.0065):
        for p in s.p:
            o = p['low']
            if not o.get('elle'): sec([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
            me = o.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); V = yaz_ag(o); L_ = np.array([t.loops[:] for t in me.loop_triangles]); T = np.array([t.vertices[:] for t in me.loop_triangles]); a3 = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum(); e1, e2 = uv[L_[:, 1]] - uv[L_[:, 0]], uv[L_[:, 2]] - uv[L_[:, 0]]; a2 = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); uv *= math.sqrt(a3 / max(a2, 1e-9)) * p['onem']; me.uv_layers[0].data.foreach_set('uv', uv.ravel())
        if s.yerlesim == 'KUTU': # kendi yerleştiricim: hızlı ve sıkı
            Q = []
            for p in s.p:
                ad, uv = adalar(p['low'])
                for li, P in ad: P2, w, h = en_kucuk_kutu(P); Q.append([p, li, P2, w, h])
            k, Y = yerlestir([(q[3], q[4]) for q in Q], margin); UV = {id(p['low']): np.zeros((len(p['low'].data.loops), 2)) for p in s.p}
            for (p, li, P, w, h), (x, y, don) in zip(Q, Y): P = P * k; P = np.stack([h * k - P[:, 1], P[:, 0]], 1) if don else P; UV[id(p['low'])][li] = P + [x + margin / 2, y + margin / 2]
            for p in s.p: p['low'].data.uv_layers[0].data.foreach_set('uv', UV[id(p['low'])].astype('f').ravel())
            print(f'  yerlesim: {len(Q)} ada, 1 m = {k * 512:.0f} px'); return
        sec([p['low'] for p in s.p]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method=s.yerlesim); bpy.ops.object.mode_set(mode='OBJECT')
# ---------------------------------------------------------------- beden kesiti
class Kesit:
    """uzuv ya da gövde boyunca yarıçap tablosu r(t, a). eksen: (n, 3) noktalar; on: a=0 yönü (dik düzleme izdüşürülür). bvh: yalnız o uzvun yüzeyi"""
    def __init__(s, bvh, eksen, on, uz=.35, na=72, nt=56, yumusak=1.2, sinir=None):
        E = np.asarray(eksen, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]); s.boy = d[-1]; t = np.linspace(0, 1, nt); from scipy.ndimage import gaussian_filter1d as gf, gaussian_filter; s.C = np.stack([np.interp(t, d / d[-1], E[:, k]) for k in range(3)], 1); C2 = np.stack([gf(s.C[:, k], 2.5, mode='nearest') for k in range(3)], 1); s.C = C2 if len(E) > 2 else s.C
        T = birim(np.gradient(s.C, axis=0)); X = np.asarray(on, float); X = birim(np.broadcast_to(X, T.shape) - (np.broadcast_to(X, T.shape) * T).sum(1, keepdims=True) * T); s.X, s.Y, s.T = X, np.cross(T, X), T; s.t = t; s.na = na; R = np.full((nt, na), np.nan)
        for i in range(nt):
            for j in range(na):
                a = j / na * 2 * math.pi; q = s.X[i] * math.cos(a) + s.Y[i] * math.sin(a); r = bvh.ray_cast(Vector(s.C[i] + q * uz), Vector(-q), uz)
                if r[0] is not None: R[i, j] = uz - r[3]
        for i in range(nt):
            b = np.isnan(R[i]); R[i, b] = np.interp(np.flatnonzero(b), np.flatnonzero(~b), R[i, ~b], period=na) if (~b).any() else np.nan
        iyi = ~np.isnan(R[:, 0]); R = np.stack([np.interp(t, t[iyi], R[iyi, j]) for j in range(na)], 1); R = np.minimum(R, sinir) if sinir else R; s.R = gaussian_filter(R, (yumusak, yumusak * 1.3), mode=('nearest', 'wrap'))
    def cerceve(s, t): f = lambda A: np.stack([np.interp(t, s.t, A[:, k]) for k in range(3)], -1); return f(s.C), birim(f(s.X)), birim(f(s.Y)), birim(f(s.T))
    def r(s, t, a):
        t = np.clip(np.asarray(t, float), 0, 1) * (len(s.t) - 1); a = (np.asarray(a, float) / (2 * math.pi) % 1) * s.na; i = np.minimum(t.astype(int), len(s.t) - 2); j = a.astype(int) % s.na; k = (j + 1) % s.na; u, v = t - i, a - a.astype(int); R = s.R; return (R[i, j] * (1 - v) + R[i, k] * v) * (1 - u) + (R[i + 1, j] * (1 - v) + R[i + 1, k] * v) * u
    def nokta(s, t, a, pay=0., carp=1.): t, a = np.broadcast_arrays(np.asarray(t, float), np.asarray(a, float)); C, X, Y, T = s.cerceve(t); return C + (X * np.cos(a)[..., None] + Y * np.sin(a)[..., None]) * (s.r(t, a) * carp + pay)[..., None]
def agac_sec(m, V, isk, kosul, grup='body'):
    """bedenin seçilen yüzlerinden BVH. kosul(A: yüz başına kemik ağırlığı (nF, nB), merkez (nF, 3)) -> bool dizi"""
    used, F, _ = m.part(grup); A = rig.mh_agirlik(m, isk)[used]; P = V[used]; Fa = [np.array(f) for f in F]; W = np.array([A[f].mean(0) for f in Fa]); C = np.array([P[f].mean(0) for f in Fa]); ok = kosul(W, C); return BVHTree.FromPolygons([Vector(v) for v in P], [tuple(int(i) for i in f) for f, o in zip(Fa, ok) if o])
# ---------------------------------------------------------------- duruş uzayı
def durus(isk, klip, kare): Q, P = isk.k.clip(klip); RQ, RP = isk.poz(Q[kare:kare + 1], P[kare:kare + 1]); return RQ[0], RP[0]
def durustan(isk, klip, kare, kemik, X):
    """klipteki duruşta (Blender uzayı) tasarlanan noktayı kemiğin bağlama uzayına geri taşı"""
    RQ, RP = durus(isk, klip, kare); i = isk.id(kemik); X = rig.g(np.asarray(X, float)); lo = rig.qrot(rig.qinv(RQ[i]), X - RP[i]); return rig.bl(isk.J[i] + rig.qrot(isk.B[i], lo))
def durusa(isk, klip, kare, kemik, X): RQ, RP = durus(isk, klip, kare); i = isk.id(kemik); X = rig.g(np.asarray(X, float)); lo = rig.qrot(rig.qinv(isk.B[i]), X - isk.J[i]); return rig.bl(RP[i] + rig.qrot(RQ[i], lo))
def elden(isk, kemik, O, eks): """kemiğin yerel çerçevesinden bağlama uzayına: (köken, 3 eksen)"""; i = isk.id(kemik); B = isk.B[i]; return rig.bl(isk.J[i] + rig.qrot(B, O)), [rig.bl(rig.qrot(B, e)) for e in eks]
# ---------------------------------------------------------------- önizleme
KLIP = dict(dur='idle-subtle', sirikdur='polearm-idle', sirikkos='polearm-run', durt='spear-thrust', yatay='two-handed-horizontal-swing', kalkan='weapon-block', kalkankir='idle-shield-break', saldur='zombie-idle', salyuru='zombie-walk', sal_kos='zombie-run', hancer='dagger-stab', vurul1='hit-chest', vurul2='hit-head', savrul='hit-knockback', sersem='dizzy', olum1='death-a', olum2='death-b', geri='walk-backwards', kos='jog', yuru='walk-formal', inis3='land-three-point', balyoz='two-handed-overhead-slam', bagir='zombie-yell', cok='tired-kneeling', dovusdur='idle-sword', tirmala='zombie-scratch', bag=None)
def pozla(k, klip, kare, lod=None):
    """(V bl uzayında, yüzler, parça no) – Karakter'in düşük ağlarını kliple bük"""
    P, N, U, I, W, X = k._topla(k.p, lod); F = X.reshape(-1, 3)
    if KLIP.get(klip, klip) is None: return rig.bl(P), F, U
    Q, T = k.isk.k.clip(KLIP.get(klip, klip)); n = len(Q); f = int(kare * (n - 1)) if isinstance(kare, float) else kare; RQ, RP = k.isk.poz(Q[f:f + 1], T[f:f + 1]); M = k.isk.deri(RQ, RP)[0]; return rig.bl(k.isk.uygula(M, P, I, W)), F, U
def siluet(k, png, pozlar, boylar=(240, 60, 30), acilar=(0, 40, 90, 180), zemin=(142, 147, 174), olcek=2.9, lod=None, ek=()):
    """siyah gölgeler: her poz bir satır, her açı bir sütun; ardından gerçek küçük boylar. PIL ile, ucuz"""
    from PIL import Image, ImageDraw; sat = []
    for klip, kare in pozlar:
        V, F, _ = pozla(k, klip, kare, lod)
        for b in boylar:
            r = []
            for a in acilar:
                S = 4 if b < 200 else 2; pm = b / 2.0 * S; w = int(b * 1.35 * S); h = int(b * 1.45 * S); q = math.radians(a); x = V[:, 0] * math.cos(q) + V[:, 1] * math.sin(q); y = V[:, 2]; im = Image.new('RGB', (w, h), zemin); d = ImageDraw.Draw(im); X = w / 2 + x * pm; Y = h - 6 * S - y * pm; T = np.stack([X, Y], 1)[F]
                for t in T: d.polygon([tuple(p) for p in t], fill=(18, 14, 22))
                r.append(im.resize((w // S, h // S), Image.LANCZOS))
            W = sum(i.width for i in r); I = Image.new('RGB', (W, r[0].height)); x0 = 0
            for i in r: I.paste(i, (x0, 0)); x0 += i.width
            sat.append((klip, b, I))
    buyuk = [s for s in sat if s[1] == boylar[0]]; rest = [s for s in sat if s[1] != boylar[0]]; W = max(s[2].width for s in buyuk) + max([sum(q[2].width for q in rest if q[0] == s[0]) for s in buyuk] + [0]); H = sum(s[2].height for s in buyuk); I = Image.new('RGB', (W, H), zemin); y = 0
    for s in buyuk:
        I.paste(s[2], (0, y)); x = s[2].width
        for q in rest:
            if q[0] == s[0]: I.paste(q[2], (x, y + s[2].height - q[2].height)); x += q[2].width
        y += s[2].height
    I.save(png); return png
