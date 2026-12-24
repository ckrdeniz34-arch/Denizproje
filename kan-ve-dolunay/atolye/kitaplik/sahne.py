"""Blender yardımcıları: temiz sahne, ağ kurma, stüdyo ışığıyla çevirme görüntüsü (temas sayfası)."""
import bpy, math, numpy as np, os
from mathutils import Vector, Matrix
def temiz():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = True; s.render.threads_mode = 'AUTO'; return s
def ag(name, verts, faces, uvs=None, uvf=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in verts], [], [tuple(f) for f in faces]); me.update()
    if uvs is not None:
        l = me.uv_layers.new(name='UV'); k = 0
        for p, f in zip(me.polygons, uvf):
            for li, t in zip(p.loop_indices, f): l.data[li].uv = tuple(uvs[t])
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
def mat(name, color=(0.6, 0.6, 0.6), rough=0.6, metal=0.0, emit=None, es=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = es
    return m
def isik():
    w = bpy.data.worlds.new('W'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.16, 0.19, 0.27, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.0
    for n, rot, e, c, a in [('key', (50, 0, 35), 4.2, (1, 0.96, 0.9), 0.1), ('rim', (-60, 0, 20), 3.0, (0.6, 0.75, 1), 0.1), ('fill', (60, 0, -70), 1.2, (0.8, 0.85, 1), 0.3)]:
        L = bpy.data.lights.new(n, 'SUN'); L.energy = e; L.color = c; L.angle = a; o = bpy.data.objects.new(n, L); o.rotation_euler = [math.radians(x) for x in rot]; bpy.context.collection.objects.link(o)
def goster(out, center=(0, 0, 0.95), size=2.1, views=(0, 35, 90, 180), res=(360, 640), samples=24, lens=70, elev=4, light=True):
    """views: derece, 0 = ön. Yan yana tek PNG yazar."""
    from PIL import Image
    out = os.path.abspath(out); s = bpy.context.scene
    if light and not bpy.data.lights: isik()
    s.cycles.samples = samples; s.render.resolution_x, s.render.resolution_y = res; s.render.film_transparent = False; s.view_settings.view_transform = 'AgX' if 'AgX' in [i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard'
    cam = bpy.data.cameras.new('cam'); cam.lens = lens; co = bpy.data.objects.new('cam', cam); bpy.context.collection.objects.link(co); s.camera = co; cam.sensor_fit = 'VERTICAL'; cam.sensor_height = 24
    dist = size / 2 / math.tan(cam.angle_y / 2) if hasattr(cam, 'angle_y') else size * lens / 24; ims = []; c = Vector(center)
    for i, a in enumerate(views):
        a = math.radians(a); e = math.radians(elev); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); co.location = c + d * dist; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); p = f'{out}.{i}.png'; s.render.filepath = p; bpy.ops.render.render(write_still=True); ims.append(Image.open(p).convert('RGB')); os.remove(p)
    W = sum(i.width for i in ims); I = Image.new('RGB', (W, ims[0].height)); x = 0
    for i in ims: I.paste(i, (x, 0)); x += i.width
    I.save(out); bpy.data.objects.remove(co); return out
