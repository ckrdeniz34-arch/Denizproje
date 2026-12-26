"""Oyun ağına (kanat.npz + üç doku) ortak ışıkta Cycles ile bakar. Kullanım: bakdoku.py cikti.png 'poz:açı,poz:açı,...' [--en 640] [--ornek 16] [--su 2] [--govde dosya.npz ...] [--kat 1.0]
Işık, gökyüzü ve açılar atolye/ejder/bak.py ile aynı."""
import bpy, sys, os, math, numpy as np
from ortak import *
import agirlik as AG, poz as Z, vekil as V
from mathutils import Vector
A = sys.argv[1:]; al = lambda k, d: type(d)(A[A.index(k) + 1]) if k in A else d
en, orn, su = al('--en', 640), al('--ornek', 16), al('--su', 2); boy = int(en * .5625); isler = [x.split(':') for x in A[1].split(',')]; gv = [x for x in A if x.endswith('.npz')]
src = open(OYUN + 'atolye/ejder/bak.py').read(); i = src.index('ACI = dict('); ACI = eval(src[i + 6:src.index('\n', i)]); ACI.update(tyan=((9.5, 3.2, 3.6), (.9, .5, 1.2), 46), tarka=((3.6, 3.4, 9.6), (.6, .5, 1.0), 44), ton=((5.2, 2.6, -7.2), (1.0, .6, -.6), 44), bilek=((6.3, 3.6, -.6), (6.1, 1.4, -1.9), 46), dirsek=((3.6, 3.0, 1.6), (3.0, 1.15, -.7), 44), parmak=((8.6, 2.9, .2), (8.2, 1.45, -1.4), 46), uc=((12.6, 2.6, 2.4), (11.8, 1.2, .4), 50), bileky=((7.4, 1.9, -5.0), (5.9, 1.45, -1.9), 36), koll=((2.9, 4.6, 1.6), (2.9, 1.1, -1.1), 62), yakin=((8.2, 4.4, 7.6), (7.6, 1.0, 1.6), 46), arkau=((0, 6.2, 18.5), (0, 1.6, -2.5), 70), isik=((-4.5, -1.2, 9.5), (5.5, 1.4, 0), 58), ters=((8.6, -2.2, 5.6), (8.0, 1.2, .2), 58))
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = orn; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 6; S.render.resolution_x, S.render.resolution_y = en, boy; S.render.threads_mode = 'FIXED'; S.render.threads = 3
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35; S.render.image_settings.file_format = 'PNG'
w = bpy.data.worlds.new('g'); S.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; t = n.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load('/tmp/claude-0/s/783266936784/scratchpad/ej/kaynak/gok/kloppenheim_06/environment_4k.hdr'); m = n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = math.radians(118); c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Generated'], m.inputs['Vector']); l.new(m.outputs['Vector'], t.inputs['Vector']); l.new(t.outputs['Color'], n['Background'].inputs['Color'])
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 5.5; sun.color = (1, .72, .42); sun.angle = .02; so = bpy.data.objects.new('s', sun); S.collection.objects.link(so); cev = lambda p: Vector((p[0], -p[2], p[1])); so.rotation_euler = cev((.52, .30, -.80)).normalized().to_track_quat('Z', 'Y').to_euler()
def ag(ad, v, f, nn=None, uv=None):
    me = bpy.data.meshes.new(ad); vb = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1).astype(np.float32); f = np.asarray(f, np.int32); me.vertices.add(len(v)); me.vertices.foreach_set('co', vb.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 3, np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool))
    if uv is not None: L = me.uv_layers.new(name='u'); L.data.foreach_set('uv', uv[f.ravel()].astype(np.float32).ravel())
    if nn is not None and '--n0' not in A: me.normals_split_custom_set_from_vertices(np.stack([nn[:, 0], -nn[:, 2], nn[:, 1]], 1).astype(np.float32))
    o = bpy.data.objects.new(ad, me); S.collection.objects.link(o); return o
def malzeme(zar):
    mt = bpy.data.materials.new('zar' if zar else 'kol'); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; b = N['Principled BSDF']
    def im(ad, renk): x = N.new('ShaderNodeTexImage'); x.image = bpy.data.images.load(B + ad, check_existing=True); x.image.colorspace_settings.name = 'sRGB' if renk else 'Non-Color'; return x
    r, nr, ek = im('kanat_renk.png', True), im('kanat_normal.png', False), im('kanat_ek.png', False); sp = N.new('ShaderNodeSeparateColor'); L.new(ek.outputs['Color'], sp.inputs['Color']); nm = N.new('ShaderNodeNormalMap'); nm.uv_map = 'u'; L.new(nr.outputs['Color'], nm.inputs['Color']); mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = .75; L.new(r.outputs['Color'], mu.inputs[6]); L.new(sp.outputs['Green'], mu.inputs[7]); L.new(mu.outputs[2], b.inputs['Base Color']); L.new(sp.outputs['Red'], b.inputs['Roughness']); '--nm0' in A or L.new(nm.outputs['Normal'], b.inputs['Normal'])
    if zar: tr = N.new('ShaderNodeBsdfTranslucent'); L.new(r.outputs['Color'], tr.inputs['Color']); '--nm0' in A or L.new(nm.outputs['Normal'], tr.inputs['Normal']); mx = N.new('ShaderNodeMixShader'); ca = N.new('ShaderNodeMath'); ca.operation = 'MULTIPLY'; ca.inputs[1].default_value = al('--kat', .6); L.new(sp.outputs['Blue'], ca.inputs[0]); L.new(ca.outputs[0], mx.inputs['Fac']); L.new(b.outputs['BSDF'], mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2]); L.new(mx.outputs['Shader'], N['Material Output'].inputs['Surface'])
    return mt
import oyunbak as OB; HP = Z.hareket_pozlari(); HP.update({'h_' + k: v for k, v in HP.items()}); d = np.load(B + 'kanat.npz'); d = {k: d[k] for k in d.files}; MZ, MK = malzeme(True), malzeme(False); NES = {}
for p in dict.fromkeys(x[0] for x in isler):
    R, T, J = Z.dunya(Z.POZ[p]) if p in Z.POZ else HP[p]; v = AG.lbs(d['v'].astype(float), d['kb'], d['ka'], R, T); nn = birim(np.einsum('nk,nkab,nb->na', d['ka'], R[d['kb']], d['n'].astype(float))); NES[p] = []
    for z in (0, 1):
        f = d['f'][d['tur_v'][d['f'][:, 0]] == z]
        for sol in (0, 1): o = ag(f'{p}{z}{sol}', v * ([-1, 1, 1] if sol else 1), f[:, ::-1] if sol else f, nn * ([-1, 1, 1] if sol else 1), d['uv']); o.data.materials.append(MZ if z else MK); NES[p].append(o)
GM = bpy.data.materials.new('g'); GM.use_nodes = True; bb = GM.node_tree.nodes['Principled BSDF']; bb.inputs['Base Color'].default_value = (.16, .016, .011, 1); bb.inputs['Roughness'].default_value = .5
GV = [np.load(q) for q in gv or [B + 'v_govde.npz']]; hp = [p for p in NES if p not in Z.POZ]
for x in GV:
    if len(hp) < len(NES): o = ag('govde', x['v'], x['f']); o.data.materials.append(GM); [NES[p].append(o) for p in NES if p in Z.POZ]
    for p in hp: o = ag('govde' + p, OB.govde_poz((x['v'].astype(float), x['f']), HP[p]), x['f']); o.data.materials.append(GM); NES[p].append(o)
from PIL import Image, ImageDraw
kare = []
for p, a in isler:
    for q, L in NES.items():
        for o in L: o.hide_render = True
    for o in NES[p]: o.hide_render = False
    ps, bk, fv = ACI[a]; cm = bpy.data.cameras.new(a); cm.angle = math.radians(fv); cm.clip_end = 500; co = bpy.data.objects.new(a, cm); co.location = cev(ps); co.rotation_euler = (cev(bk) - cev(ps)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(co); S.camera = co; S.render.filepath = f'{B}{A[0]}.{p}.{a}.png'; bpy.ops.render.render(write_still=True); kare.append(S.render.filepath)
R = [Image.open(k).convert('RGB') for k in kare]; sa = (len(R) + su - 1) // su; O = Image.new('RGB', (en * su, boy * sa))
for i, r in enumerate(R):
    if '--yazi' in A: ImageDraw.Draw(r).text((8, 6), f'{isler[i][0]} / {isler[i][1]}', fill=(255, 255, 255))
    O.paste(r, ((i % su) * en, (i // su) * boy))
O.save(B + A[0]); [os.remove(k) for k in kare]
