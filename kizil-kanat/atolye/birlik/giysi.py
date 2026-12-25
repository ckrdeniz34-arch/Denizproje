"""Giysi, saç, zırh yapmak için yardımcılar. Hepsi Blender uzayında (z yukarı, karakter -y'ye bakar, sol eli +x)."""
import bpy, math, numpy as np
import sahne, rig
from pisir import uygula_mod, yaz_ag
from mathutils import Vector, noise
from mathutils.bvhtree import BVHTree
def bolum(m, V, grup, kosul=None, name='bolum', uv=False):
    """MH grubundan (body, helper-tights, helper-skirt...) koşula uyan yüzleri ayrı nesne yapar. kosul(merkez xyz) -> bool"""
    used, F, FT = m.part(grup); P = V[used]
    if kosul is not None: ok = [kosul(P[f].mean(0)) for f in F]; F = [f for f, o in zip(F, ok) if o]
    u = sorted({i for f in F for i in f}); q = {v: k for k, v in enumerate(u)}; o = sahne.ag(name, P[u], [[q[i] for i in f] for f in F]); o['mh'] = [used[i] for i in u] if len(u) < 0 else 0; return o
def normaller(o): me = o.data; a = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('normal', a); return a.reshape(-1, 3)
def koy(o, V): o.data.vertices.foreach_set('co', np.asarray(V, 'f').ravel()); o.data.update(); return o
def sisir(o, d):
    """yüzeyi normal boyunca d metre şişir; d sayı ya da f(V)->dizi"""
    uygula_mod(o); V = yaz_ag(o); k = d(V) if callable(d) else d; return koy(o, V + normaller(o) * (np.asarray(k)[:, None] if not np.isscalar(k) else k))
def oynat(o, f): """V -> V dönüşümü uygula"""; uygula_mod(o); return koy(o, f(yaz_ag(o)))
def alt(o, n=1, basit=False): m = o.modifiers.new('sub', 'SUBSURF'); m.levels = n; m.subdivision_type = 'SIMPLE' if basit else 'CATMULL_CLARK'; return o
def kalin(o, k, ofs=0.0, ic=None): """kumaşa kalınlık ver; ic: iç yüz malzeme indisi (astar)"""; m = o.modifiers.new('sol', 'SOLIDIFY'); m.thickness = k; m.offset = ofs; m.use_even_offset = True; m.use_quality_normals = True; (setattr(m, 'material_offset', ic) if ic is not None else None); return o
def puruz(o, siddet, olcek, tohum=0, normalce=True):
    """gürültüyle kırıştır"""
    uygula_mod(o); V = yaz_ag(o); N = normaller(o); q = Vector((tohum * 3.7, tohum * 1.9, 0)); d = np.array([noise.fractal(Vector(v) / olcek + q, 1.0, 2.0, 3) for v in V]) * siddet; return koy(o, V + N * d[:, None])
def yuzey(name, f, nu, nv, kapali_u=False):
    """f(u, v) -> (x, y, z), u ve v 0..1. Izgara yüzeyi (etek, pelerin, yaka). v aşağı doğru düşünülür"""
    V = [f(i / (nu if kapali_u else nu - 1), j / (nv - 1)) for j in range(nv) for i in range(nu)]; n = nu; F = [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for j in range(nv - 1) for i in range(n if kapali_u else n - 1)]; return sahne.ag(name, V, F)
def voksel(objs, boy, yumusak=0, name='vox'):
    """nesneleri birleştirip tek kabuk yap (organik biçimler, çizme, kas, kafa)"""
    import bmesh; VV, FF, b = [], [], 0
    for o in objs: uygula_mod(o); V = yaz_ag(o); VV.append(V); FF += [tuple(i + b for i in p.vertices) for p in o.data.polygons]; b += len(V); bpy.data.objects.remove(o)
    o = sahne.ag(name, np.concatenate(VV), FF); r = o.modifiers.new('r', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = boy; r.use_smooth_shade = True
    if yumusak: s = o.modifiers.new('s', 'SMOOTH'); s.factor = .5; s.iterations = yumusak
    return uygula_mod(o)
def elips(name, merkez, yari, dondur=(0, 0, 0), seg=24):
    import bmesh; me = bpy.data.meshes.new(name); b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=seg, v_segments=seg // 2, radius=1); b.to_mesh(me); b.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.scale = yari if hasattr(yari, '__len__') else (yari,) * 3; o.location = merkez; o.rotation_euler = [math.radians(a) for a in dondur]; bpy.context.view_layer.update(); return o
def tutam(noktalar, en, kalinlik=.35, seg=5, uc=.08, kok=.5, burgu=0.0, yukari=None):
    """tek saç/kürk tutamı: noktalar boyunca yassı, ucu sivri şerit (V, F). en: en geniş yarı genişlik (m)"""
    P = np.array(noktalar, float); n = len(P); V, F = [], []; up = np.array([0, 0, 1.0]) if yukari is None else np.array(yukari, float)
    for i in range(n):
        t = i / (n - 1); d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; w = np.cross(d, up); w = w / (np.linalg.norm(w) + 1e-9) if np.linalg.norm(w) > 1e-3 else np.array([1.0, 0, 0]); h = np.cross(w, d); g = en * (kok + (1 - kok) * math.sin(min(1, t / .35) * math.pi / 2)) * (1 - max(0, (t - .35) / .65) ** 1.6 * (1 - uc)); a0 = burgu * t
        for k in range(seg): a = k / seg * 2 * math.pi; x, y = math.cos(a) * g, math.sin(a) * g * kalinlik; V.append(P[i] + w * (x * math.cos(a0) - y * math.sin(a0)) + h * (x * math.sin(a0) + y * math.cos(a0)))
    for i in range(n - 1):
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range((n - 1) * seg, n * seg))); return V, F
def tutamlar(name, liste, uc=None, serit=None):
    """[(V, F)...] tek nesne. uc: köşe başına 0 (dip) .. 1 (uç); malzemede uc='#hex' ile uçlar açılır"""
    V, F, b = [], [], 0
    for v, f in liste: V += list(v); F += [tuple(i + b for i in q) for q in f]; b += len(v)
    o = sahne.ag(name, V, F)
    if serit: # (halka, kenar): her tutam tek şerit olarak açılır, dokuda az yer kaplar
        h, s_ = serit; P = np.array(V).reshape(-1, h, s_, 3); c = P.mean(2); uz = np.concatenate([np.zeros((len(c), 1)), np.cumsum(np.linalg.norm(np.diff(c, axis=1), axis=2), 1)], 1); cv = np.linalg.norm(P[:, h // 3] - np.roll(P[:, h // 3], -1, 1), axis=2).sum(1); q = []
        for t in range(len(P)):
            for i in range(h - 1):
                for k in range(s_): u0, u1 = k / s_ * cv[t], (k + 1) / s_ * cv[t]; q += [(u0, uz[t, i]), (u1, uz[t, i]), (u1, uz[t, i + 1]), (u0, uz[t, i + 1])]
            q += [(k / s_ * cv[t], uz[t, 0] - .001 * (k % 2)) for k in range(s_)][::-1] + [(k / s_ * cv[t], uz[t, -1] + .001 * (k % 2)) for k in range(s_)]
        l = o.data.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.array(q, 'f').ravel())
    if uc is not None: a = o.data.attributes.new('uc', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(uc, 'f'))
    return o
def agac(o): """nesnenin BVH'si (yüzeye oturtma, ışın)"""; uygula_mod(o); return BVHTree.FromPolygons([Vector(v) for v in yaz_ag(o)], [tuple(p.vertices) for p in o.data.polygons])
def oturt(V, bvh, pay):
    """noktaları yüzeyin en az 'pay' dışına it (kumaş gövdeye girmesin)"""
    V = np.array(V, float)
    for i in range(len(V)):
        q, n, _, d = bvh.find_nearest(Vector(V[i]))
        if q is None: continue
        s = (Vector(V[i]) - q).dot(n)
        if s < pay: V[i] += np.array(n) * (pay - s)
    return V
# ---- malzeme: Principled düğümlü, gürültülü ----
def mal(name, renk, renk2=None, puruz=.6, metal=0.0, kabart=0.0, olcek=30.0, kabart_olcek=None, isima=None, cizgi=None, kirli=.35, damar=None, uc=None):
    """renk/renk2: '#rrggbb' iki ton gürültüyle karışır. kabart: normal kabartısı (m cinsinden küçük, ör .002). cizgi: (yön 'X'|'Y'|'Z', sıklık) dokuma/tel izi.
    kirli: girintileri koyult, çıkıntıları aç (Pointiness). damar: (sıklık, renk) işleme deseni"""
    lin = lambda h: tuple(((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)); m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new; b = N['Principled BSDF']; b.inputs['Metallic'].default_value = metal
    tc = N.new('ShaderNodeTexCoord'); no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = olcek; no.inputs['Detail'].default_value = 6; L(tc.outputs['Object'], no.inputs['Vector']); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*lin(renk), 1); mx.inputs[7].default_value = (*lin(renk2 or renk), 1); cr = N.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = .35; cr.inputs['From Max'].default_value = .65; L(no.outputs[0], cr.inputs['Value']); L(cr.outputs[0], mx.inputs[0]); son = mx.outputs[2]; hh = no.outputs[0]
    if damar:
        vo = N.new('ShaderNodeTexVoronoi'); vo.feature = 'SMOOTH_F1'; vo.inputs['Scale'].default_value = damar[0]; L(tc.outputs['Object'], vo.inputs['Vector']); w = N.new('ShaderNodeMath'); w.operation = 'PINGPONG'; w.inputs[1].default_value = .11; L(vo.outputs['Distance'], w.inputs[0]); s = N.new('ShaderNodeMapRange'); s.inputs['From Min'].default_value = .062; s.inputs['From Max'].default_value = .085; L(w.outputs[0], s.inputs['Value']); m2 = N.new('ShaderNodeMix'); m2.data_type = 'RGBA'; L(s.outputs[0], m2.inputs[0]); L(son, m2.inputs[6]); m2.inputs[7].default_value = (*lin(damar[1]), 1); son = m2.outputs[2]
    if uc: at = N.new('ShaderNodeAttribute'); at.attribute_name = 'uc'; mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; L(at.outputs['Fac'], mu.inputs[0]); L(son, mu.inputs[6]); mu.inputs[7].default_value = (*lin(uc), 1); son = mu.outputs[2]
    if kirli:
        g = N.new('ShaderNodeNewGeometry'); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .44; r.inputs['From Max'].default_value = .57; r.inputs['To Min'].default_value = 1 - kirli; r.inputs['To Max'].default_value = 1 + kirli * .9; L(g.outputs['Pointiness'], r.inputs['Value']); m3 = N.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MULTIPLY'; m3.inputs[0].default_value = 1; L(son, m3.inputs[6]); cc = N.new('ShaderNodeCombineColor'); [L(r.outputs[0], cc.inputs[i]) for i in range(3)]; L(cc.outputs[0], m3.inputs[7]); son = m3.outputs[2]
    L(son, b.inputs['Base Color']); pr = N.new('ShaderNodeMapRange'); pr.inputs['To Min'].default_value = max(.05, puruz - .12); pr.inputs['To Max'].default_value = min(1, puruz + .12); L(no.outputs[0], pr.inputs['Value']); L(pr.outputs[0], b.inputs['Roughness'])
    if kabart or cizgi:
        n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = kabart_olcek or olcek * 3; n2.inputs['Detail'].default_value = 5; L(tc.outputs['Object'], n2.inputs['Vector']); h = n2.outputs[0]
        if cizgi: wv = N.new('ShaderNodeTexWave'); wv.bands_direction = cizgi[0]; wv.inputs['Scale'].default_value = cizgi[1]; wv.inputs['Distortion'].default_value = 1.5; L(tc.outputs['Object'], wv.inputs['Vector']); ad = N.new('ShaderNodeMath'); L(h, ad.inputs[0]); L(wv.outputs['Fac'], ad.inputs[1]); h = ad.outputs[0]
        bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = kabart or .001; L(h, bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    if isima: b.inputs['Emission Color'].default_value = (*lin(isima[0]), 1); b.inputs['Emission Strength'].default_value = isima[1]; mx.inputs[6].default_value = mx.inputs[7].default_value = (*lin(isima[0]), 1)
    return m
def boya(o, *mats): o.data.materials.clear(); [o.data.materials.append(m) for m in mats]; return o
