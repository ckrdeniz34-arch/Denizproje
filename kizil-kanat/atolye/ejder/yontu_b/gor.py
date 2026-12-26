"""Atölye ışığında yakın bakış: python gor.py cikti.png 'ad,ad' parca.npz... [--en 640] [--ornek 12] [--sut 2] [--renk] [--aci ad:p:b:fov|oN]"""
import bpy, sys, os, math, numpy as np
from mathutils import Vector
A = sys.argv[1:]; sec = {'--en': 640, '--ornek': 12, '--sut': 2, '--or': .6}; ek, dosya, renkli = [], [], False; i = 0
while i < len(A):
    if A[i] == '--aci': ek.append(A[i + 1]); i += 2
    elif A[i] == '--renk': renkli = True; i += 1
    elif A[i] in sec: sec[A[i]] = float(A[i + 1]); i += 2
    else: dosya.append(A[i]); i += 1
# fov yerine 'oN': N metre genişlikte dik izdüşüm
ACI = dict(yanT=((30, .3, 1.6), (0, -.2, 1.6), 'o19.6'), ustT=((0, 30, 1.6), (0, 0, 1.6), 'o19.6'), yanG=((20, 0, .3), (0, -.75, .3), 'o7.4'), onG=((0, .2, -20), (0, -.8, 0), 'o6.6'), arG=((0, .2, 20), (0, -.8, 0), 'o6.6'), ustG=((0, 20, -.2), (0, 0, -.2), 'o7.4'), altG=((0, -20, -.2), (0, 0, -.2), 'o7.4'),
  a34=((7.5, 3.6, 9.5), (0, -.6, .9), 42), o34=((8, 2.2, -9.5), (.2, -.5, -.9), 42), arka2=((0, 5.2, 11.5), (0, 0, -1), 42), omuz=((4.6, 2.2, -4.2), (.3, .2, -1.2), 42), but=((5.4, .6, 5.6), (.5, -1.0, 2.0), 40), butA=((1.6, .8, 7.2), (.4, -1.0, 2.0), 40), onb=((5.0, -.4, -4.8), (.7, -1.4, -1.3), 40), sirt=((3.2, 5.2, 2.6), (.1, .5, -.3), 45),
  byn=((6.5, 1.8, -4.4), (0, 1.2, -4.0), 'o4.6'), byn34=((4.5, 2.8, -8.2), (0, 1.1, -3.9), 42), kafaY=((6, 1.84, -6.9), (0, 1.84, -6.9), 'o2.7'), kafaO=((0, 1.95, -14), (0, 1.84, -7), 'o1.9'), kafaU=((0, 8, -6.9), (0, 1.8, -6.9), 'o2.7'), kafaA=((0, -4, -6.9), (0, 1.8, -6.9), 'o2.7'), kafa34=((2.6, 2.5, -10.0), (0, 1.86, -6.85), 32), kafaD=((2.3, 1.45, -9.6), (0, 1.85, -6.9), 34), kafaR=((2.6, 3.0, -4.0), (0, 1.9, -6.5), 40), goz=((1.6, 2.2, -8.0), (.25, 2.0, -6.9), 34),
  ayA=((2.6, -1.9, .3), (.85, -2.7, 1.9), 34), ayO=((2.4, -1.9, -3.9), (.85, -2.7, -1.75), 34), kyT=((3, 1.2, 12.2), (0, 0, 10.6), 34), kyY=((8, 0, 7.6), (0, 0, 7.6), 'o7.6'), karin=((4, -4.6, -5.5), (0, -.4, -1.2), 45))
cikti, ad, parca = os.path.abspath(dosya[0]), [a for a in dosya[1].split(',') if a], dosya[2:]
for e in ek:
    n, p, b, f = e.split(':'); ACI[n] = (tuple(map(float, p.split(','))), tuple(map(float, b.split(','))), f if f[0] == 'o' else float(f)); ad.append(n)
en = int(sec['--en']); boy = int(en * sec['--or'])
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.samples = int(sec['--ornek']); c.use_denoising = True; c.max_bounces = 3; c.diffuse_bounces = 2; S.render.use_persistent_data = True; S.render.resolution_x, S.render.resolution_y = en, boy; S.render.threads_mode = 'FIXED'; S.render.threads = 3
S.view_settings.view_transform = 'Standard'; S.view_settings.exposure = 0; S.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('g'); S.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs['Color'].default_value = (.20, .23, .28, 1); b.inputs['Strength'].default_value = .55
cev = lambda p: Vector((p[0], -p[2], p[1]))
isik = []
for ad2, g, r, a in (('ana', 3.4, (1, .95, .88), .12), ('arka', 1.5, (.75, .86, 1), .2)):
    s = bpy.data.lights.new(ad2, 'SUN'); s.energy = g; s.color = r; s.angle = a; o = bpy.data.objects.new(ad2, s); S.collection.objects.link(o); isik.append(o)
for j, p in enumerate(parca):
    d = np.load(p, allow_pickle=True); v = d['v'].astype(np.float32); f = d['f'].astype(np.int32); me = bpy.data.meshes.new(f'm{j}'); vb = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', vb.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 3, np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    mt = bpy.data.materials.new(f'mt{j}'); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; q = N['Principled BSDF']; q.inputs['Roughness'].default_value = .52; q.inputs['Base Color'].default_value = (.40, .36, .33, 1) if 'parca' not in p else (.30, .27, .24, 1)
    if renkli and 'renk' in d:
        r = d['renk'].astype(np.float32); at = me.attributes.new('renk', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.concatenate([r, np.ones((len(r), 1), np.float32)], 1).ravel()); x = N.new('ShaderNodeAttribute'); x.attribute_name = 'renk'; L.new(x.outputs['Color'], q.inputs['Base Color'])
    me.materials.append(mt); S.collection.objects.link(bpy.data.objects.new(f'o{j}', me))
kare = []
for a in ad:
    p, h, fv = ACI[a]; cm = bpy.data.cameras.new(a); cm.clip_end = 500; co = bpy.data.objects.new(a, cm); co.location = cev(p); yon = cev(h) - cev(p); co.rotation_euler = yon.to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(co); S.camera = co
    if isinstance(fv, str): cm.type = 'ORTHO'; cm.ortho_scale = float(fv[1:])
    else: cm.angle = math.radians(fv)
    bpy.context.view_layer.update(); M = co.matrix_world.to_3x3(); sag, yuk, geri = M @ Vector((1, 0, 0)), M @ Vector((0, 1, 0)), M @ Vector((0, 0, 1))
    k = (yuk * .75 - sag * .62 + geri * .45 + Vector((0, 0, .35))).normalized(); isik[0].rotation_euler = k.to_track_quat('Z', 'Y').to_euler(); k = (yuk * .25 + sag * .9 - geri * .45).normalized(); isik[1].rotation_euler = k.to_track_quat('Z', 'Y').to_euler()
    S.render.filepath = f'{cikti}.{a}.png'; bpy.ops.render.render(write_still=True); kare.append(S.render.filepath)
from PIL import Image
R = [Image.open(k).convert('RGB') for k in kare]; su = min(len(R), int(sec['--sut'])); sa = (len(R) + su - 1) // su; T = Image.new('RGB', (en * su, boy * sa)); [T.paste(r, ((i % su) * en, (i // su) * boy)) for i, r in enumerate(R)]; T.save(cikti); [os.remove(k) for k in kare]
