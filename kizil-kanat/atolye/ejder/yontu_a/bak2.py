"""Ejderha parçalarına aynı ışıkta, aynı açılardan bakmak için (Cycles).
Kullanım: python bak.py cikti.png 'arka,yan,on,kafa' parca1.npz parca2.npz ... [--en 720] [--ornek 24] [--gok kloppenheim_06] [--kil]   (Blender'lı python ile; --kil: tek renk kil)
npz: v (N,3) oyun eksenleri (ileri -Z, yukari +Y), f (M,3); isteğe bağlı: renk (N,3 doğrusal 0-1), puruz (N), tur ('govde' | 'zar' | 'boynuz'), kalin (N, 0-1: zarın geçirgenliği), duz (1: düz gölge)
Açı eklemek: --aci 'ad:x,y,z:bx,by,bz:fov' (oyun eksenleri). Birden çok açı tek resimde yan yana (iki sütun)."""
import bpy, sys, os, math, numpy as np
A = sys.argv[1:]; sec = {'--en': 720, '--ornek': 24, '--gok': 'kloppenheim_06', '--don': None}; aci_ek, kil, dosya = [], False, []
i = 0
while i < len(A):
    if A[i] == '--aci': aci_ek.append(A[i + 1]); i += 2
    elif A[i] == '--kil': kil = True; i += 1
    elif A[i] in sec: sec[A[i]] = A[i + 1]; i += 2
    else: dosya.append(A[i]); i += 1
cikti, acilar, parcalar = os.path.abspath(dosya[0]), dosya[1].split(','), dosya[2:]; en = int(sec['--en']); boy = int(en * .5625)
ACI = dict(arka=((0, 6.2, 18.5), (0, .7, -2.5), 62), arkayan=((10.5, 4.6, 15), (0, .4, -.5), 60), yan=((23, 1.5, 1.5), (0, .1, 1.6), 52), on=((9.5, 1.8, -15.5), (0, .5, -2.5), 60), kafa=((3.3, 2.7, -9.7), (0, 1.75, -6.75), 34), kafayan=((4.6, 2.0, -6.9), (0, 1.78, -6.85), 34), kafaarka=((1.9, 3.7, -3.4), (0, 1.8, -6.6), 40), ust=((0, 27, 1.6), (0, 0, 1.5), 60), alt=((-8, -7, -11), (0, 0, -1), 62), pul=((2.7, 3.3, .6), (.35, .6, -.8), 30), govde=((5.5, 2.4, -4.5), (0, .1, -.6), 50), bacak=((5.2, -.6, 5.2), (.4, -1.2, 1.9), 42), pence=((2.6, -1.8, -4.2), (.9, -2.6, -1.8), 34), kanat=((9, 9, 9), (7, 1.2, 0), 52), kuyruk=((5, 3, 11), (0, 0, 7), 50))

def _a(*L):
    for ad,p,b,f in L: ACI[ad]=(p,b,f)
_a(('y1',(8.2,.9,-3.0),(0,.25,-2.6),52),('y2',(7.6,.2,2.4),(0,-.75,2.0),52),('s1',(2.6,5.2,5.2),(0,.5,-1.0),42),('o1',(4.2,-.2,-7.2),(.1,-.35,-1.2),44),('a1',(2.2,-4.6,-4.2),(0,-.6,-.6),50),
('sr',(0,7.5,3.2),(0,.4,-.6),44),('bo',(4.6,2.2,-7.2),(0,.9,-3.9),44),('bo2',(3.2,.2,-6.6),(0,.9,-4.3),46),('ob',(3.6,-1.2,-3.6),(.8,-1.45,-1.35),44),('ab',(4.3,-1.0,4.8),(.7,-1.35,1.9),44),('ay',(2.4,-2.2,-3.9),(.9,-2.75,-1.8),32),('ay2',(2.9,-2.0,-.2),(.9,-2.75,1.8),34),
('ks',(3.4,2.0,-7.0),(0,1.78,-6.95),34),('ko',(1.6,2.1,-10.6),(0,1.8,-6.9),28),('ka',(0,1.9,-11.2),(0,1.8,-6.9),26),('ku',(2.4,4.6,-6.6),(0,1.8,-6.85),32),('kal',(2.0,.2,-9.2),(0,1.65,-6.95),32),('kk',(4.2,.6,6.4),(0,0,4.4),46),('kub',(2.2,1.6,12.2),(0,0,10.7),34),('gz',(1.7,2.25,-7.55),(.2,2.02,-6.85),26),
('ga',(2.6,3.6,3.4),(0,.4,.2),46),('ic',(-1.2,-1.6,-4.6),(.9,-1.5,-1.4),40),('yn',(16,.6,1.6),(0,-.2,1.6),64),('gr',(0,4.6,9.5),(0,.2,-1.5),46),('kr',(1.9,3.3,-4.3),(0,1.85,-6.6),34),('alt2',(1.2,-6.2,-1.2),(0,0,-1.0),62),('od',(0,.2,-9.6),(0,-.6,-1.2),42),('ar',(0,.6,8.6),(0,-.7,1.6),44))
acilar=[q for q in acilar if q]
for a in aci_ek: ad, p, b, fv = a.split(':'); ACI[ad] = (tuple(map(float, p.split(','))), tuple(map(float, b.split(','))), float(fv)); acilar.append(ad)
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; S.cycles.samples = int(sec['--ornek']); S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 6; S.render.resolution_x, S.render.resolution_y = en, boy; S.render.threads_mode = 'FIXED'; S.render.threads = 3
S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .35; S.render.image_settings.file_format = 'PNG'
G = '/tmp/claude-0/s/783266936784/scratchpad/ej/kaynak/gok/' + sec['--gok'] + '/environment_4k.hdr'; w = bpy.data.worlds.new('g'); S.world = w; w.use_nodes = True; n, l = w.node_tree.nodes, w.node_tree.links; t = n.new('ShaderNodeTexEnvironment'); t.image = bpy.data.images.load(G); m = n.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value[2] = math.radians(float(sec['--don']) if sec['--don'] else 118); c = n.new('ShaderNodeTexCoord'); l.new(c.outputs['Generated'], m.inputs['Vector']); l.new(m.outputs['Vector'], t.inputs['Vector']); l.new(t.outputs['Color'], n['Background'].inputs['Color']); n['Background'].inputs['Strength'].default_value = 1.0
sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 5.5; sun.color = (1, .72, .42); sun.angle = .02; so = bpy.data.objects.new('s', sun); S.collection.objects.link(so)
from mathutils import Vector
cev = lambda p: Vector((p[0], -p[2], p[1]))
yon = cev((.52, .30, -.80)).normalized(); so.rotation_euler = yon.to_track_quat('Z', 'Y').to_euler()  # güneş önde, sağda, alçakta: kanatların arkasından vurur
for j, p in enumerate(parcalar):
    d = np.load(p, allow_pickle=True); v = d['v'].astype(np.float32); f = d['f'].astype(np.int32); me = bpy.data.meshes.new(f'm{j}'); vb = np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', vb.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(f), 3, np.int32)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.full(len(f), not ('duz' in d and int(d['duz'])), bool))
    tur = str(d['tur']) if 'tur' in d else 'govde'; mt = bpy.data.materials.new(f'mt{j}'); mt.use_nodes = True; N, L = mt.node_tree.nodes, mt.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .5
    def oz(ad, dizi, tip):
        at = me.attributes.new(ad, tip, 'POINT'); at.data.foreach_set('color' if tip == 'FLOAT_COLOR' else 'value', dizi.astype(np.float32).ravel()); x = N.new('ShaderNodeAttribute'); x.attribute_name = ad; return x
    if kil: b.inputs['Base Color'].default_value = (.42, .33, .27, 1)
    elif 'renk' in d: r = d['renk'].astype(np.float32); x = oz('renk', np.concatenate([r, np.ones((len(r), 1), np.float32)], 1), 'FLOAT_COLOR'); L.new(x.outputs['Color'], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = {'govde': (.22, .028, .018, 1), 'zar': (.42, .09, .03, 1), 'boynuz': (.05, .04, .035, 1)}.get(tur, (.3, .3, .3, 1))
    if 'puruz' in d and not kil: x = oz('puruz', d['puruz'], 'FLOAT'); L.new(x.outputs['Fac'], b.inputs['Roughness'])
    if tur == 'zar':  # ince deri: ışığın bir kısmı arkadan geçer
        tr = N.new('ShaderNodeBsdfTranslucent'); mx = N.new('ShaderNodeMixShader'); out = N['Material Output']
        if 'renk' in d and not kil: L.new(N['Attribute'].outputs['Color'], tr.inputs['Color'])
        else: tr.inputs['Color'].default_value = (.9, .24, .06, 1)
        mx.inputs['Fac'].default_value = .5
        if 'kalin' in d: x = oz('kalin', d['kalin'], 'FLOAT'); L.new(x.outputs['Fac'], mx.inputs['Fac'])
        L.new(b.outputs['BSDF'], mx.inputs[1]); L.new(tr.outputs['BSDF'], mx.inputs[2]); L.new(mx.outputs['Shader'], out.inputs['Surface'])
    me.materials.append(mt); S.collection.objects.link(bpy.data.objects.new(f'o{j}', me))
kare = []
for a in acilar:
    p, b, fv = ACI[a]; cm = bpy.data.cameras.new(a); cm.angle = math.radians(fv); cm.clip_end = 500; co = bpy.data.objects.new(a, cm); co.location = cev(p); co.rotation_euler = (cev(b) - cev(p)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(co); S.camera = co; S.render.filepath = f'{cikti}.{a}.png'; bpy.ops.render.render(write_still=True); kare.append(S.render.filepath)
from PIL import Image
R = [Image.open(k).convert('RGB') for k in kare]; su = 1 if len(R) == 1 else 2; sa = (len(R) + su - 1) // su; T = Image.new('RGB', (en * su, boy * sa)); [T.paste(r, ((i % su) * en, (i // su) * boy)) for i, r in enumerate(R)]; T.save(cikti); [os.remove(k) for k in kare]
