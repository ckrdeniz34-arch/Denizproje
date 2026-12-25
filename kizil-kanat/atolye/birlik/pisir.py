"""Karakter pişirici: parçaları (yüksek ayrıntı) düşük çokgene indirir, tek atlasa açar, renk/normal/pürüz/AO/metal/ışıma pişirir,
kemik ağırlıklarını verir ve oyunun okuduğu .json + .bin + .png dosyalarını yazar.
Kullanım: k = Karakter('vampir', isk, taban=(V_glTF, yoğun ağırlık)); k.parca(...); k.bitir(1024)"""
import bpy, bmesh, json, math, os, numpy as np, time
from scipy.spatial import cKDTree
import rig, sahne
def sec(objs, active=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = active or objs[0]
def uygula_mod(o):
    """değiştiricileri uygula (yeni ağ olarak)"""
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); o.modifiers.clear(); old = o.data; o.data = me; return o
def ucgen(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def kopya(o, name): c = o.copy(); c.data = o.data.copy(); c.name = name; bpy.context.collection.objects.link(c); return c
def yaz_ag(o):
    me = o.data; n = len(me.vertices); a = np.empty(n * 3, 'f'); me.vertices.foreach_get('co', a); return a.reshape(n, 3) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)

class Karakter:
    def __init__(s, name, isk, taban=None, out='cikti'):
        s.name, s.isk, s.out, s.p = name, isk, os.path.abspath(out), []; os.makedirs(s.out, exist_ok=True); s.taban = None
        if taban is not None: V, A = taban; s.taban = (cKDTree(V), A)
    def parca(s, name, high, tris, bag='oto', onem=1.0, low=None, kafes=0.012, yumusat=2, keskin=None):
        """high: Blender nesnesi (değiştiricileri olabilir). tris: düşük çokgende üçgen sayısı (None = olduğu gibi).
        bag: 'oto' (gövdeden aktar) | kemik adı | {kemik: ağırlık} | f(V_glTF) -> yoğun (n, kemik) dizi. onem: dokuda kapladığı yer çarpanı.
        low: elle yapılmış düşük çokgen (yoksa high sadeleştirilir). kafes: pişirme ışını payı (m)."""
        uygula_mod(high)
        if low is None:
            low = kopya(high, name + '_low'); 
            if tris and ucgen(low) > tris:
                d = low.modifiers.new('d', 'DECIMATE'); d.ratio = tris / ucgen(low); d.use_collapse_triangulate = True; uygula_mod(low)
        else: uygula_mod(low)
        low.data.materials.clear(); low.data.polygons.foreach_set('use_smooth', [True] * len(low.data.polygons))
        if keskin: 
            sec([low]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(keskin))
        elle = 'elle' in low.data.uv_layers
        if elle: low.data.uv_layers['elle'].name = 'UV'
        else:
            while low.data.uv_layers: low.data.uv_layers.remove(low.data.uv_layers[0])
            low.data.uv_layers.new(name='UV')
        low['elle'] = int(elle); s.p.append(dict(name=name, high=high, low=low, bag=bag, onem=onem, kafes=kafes, yumusat=yumusat)); print(f'  {name}: yuksek {ucgen(high)} -> dusuk {ucgen(low)}'); return low
    # ---- UV ----
    def _uv(s, margin=0.004):
        for p in s.p:
            o = p['low']
            if not o.get('elle'): sec([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
            me = o.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
            V = yaz_ag(o); L = np.array([t.loops[:] for t in me.loop_triangles]); T = np.array([t.vertices[:] for t in me.loop_triangles]); a3 = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum(); e1, e2 = uv[L[:, 1]] - uv[L[:, 0]], uv[L[:, 2]] - uv[L[:, 0]]; a2 = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); uv *= math.sqrt(a3 / max(a2, 1e-9)) * p['onem']; me.uv_layers[0].data.foreach_set('uv', uv.ravel())
        sec([p['low'] for p in s.p]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin); bpy.ops.object.mode_set(mode='OBJECT')
    # ---- pişirme ----
    def _kanal(s, mats, ch):
        """bütün yüksek malzemeleri geçici olarak ışıma gölgelendiricisine çevir; geri alma listesi döner. ch: 'renk' | 'uclu' (pürüz, metal, ışıma tek görüntüde)"""
        undo = []
        for m in mats:
            nt = m.node_tree; nw = nt.nodes.new; ln = nt.links.new; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); old = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None; e = nw('ShaderNodeEmission'); extra = [e]
            def bag(sok, hedef):
                if sok.links: ln(sok.links[0].from_socket, hedef)
                else: v = sok.default_value; hedef.default_value = v if not hasattr(hedef.default_value, '__len__') else (tuple(v) if hasattr(v, '__len__') else (v, v, v, 1))
            if b is None: e.inputs[0].default_value = (0, 0, 0, 1)
            elif ch == 'renk': bag(b.inputs['Base Color'], e.inputs[0])
            else: c = nw('ShaderNodeCombineColor'); extra.append(c); bag(b.inputs['Roughness'], c.inputs[0]); bag(b.inputs['Metallic'], c.inputs[1]); c.inputs[2].default_value = min(1.0, b.inputs['Emission Strength'].default_value) * (1 if max(b.inputs['Emission Color'].default_value[:3]) > 0 or b.inputs['Emission Color'].links else 0); ln(c.outputs[0], e.inputs[0])
            ln(e.outputs[0], out.inputs['Surface']); undo.append((nt, out, old, extra))
        return undo
    def _geri(s, undo):
        for nt, out, old, ex in undo:
            if old: nt.links.new(old, out.inputs['Surface'])
            for n in ex: nt.nodes.remove(n)
    def _patlat(s):
        """parçaları birbirinden uzağa diz (katman katman giysi karışmasın) ve yüksekleri tek nesnede birleştir (ışın araması parça sayısı kadar hızlanır)"""
        VV, FF, UV, CC, HK, b = [], [], [], [], [], 0
        for i, p in enumerate(s.p):
            of = np.array([(i % 7 + 1) * 5.0, (i // 7) * 5.0, 0]); h = kopya(p['high'], '_y'); h.hide_render = False; h.location = h.location + type(h.location)(of); HK.append(h); me = p['low'].data; V = yaz_ag(p['low']); n = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('normal', n); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); VV.append(V + of); CC.append(V + of + n.reshape(-1, 3) * p['kafes']); FF += [tuple(k + b for k in f.vertices) for f in me.polygons]; UV.append(np.concatenate([uv[f.loop_indices[:]] for f in me.polygons])); b += len(V)
        bpy.context.view_layer.update(); sec(HK); bpy.ops.object.join() if len(HK) > 1 else None; hi = bpy.context.view_layer.objects.active
        lo = sahne.ag('_pat', np.concatenate(VV), FF); l = lo.data.uv_layers.new(name='UV'); l.data.foreach_set('uv', np.concatenate(UV).ravel().astype('f')); ka = sahne.ag('_kafes', np.concatenate(CC), FF); ka.hide_render = True; return lo, ka, hi
    def _bake(s, lo, img, typ, samples, margin, kaynak=None, kafes=None, **kw):
        sc = bpy.context.scene; sc.cycles.samples = samples; m = bpy.data.materials.new('_b'); m.use_nodes = True; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = img; m.node_tree.nodes.active = n; lo.data.materials.clear(); lo.data.materials.append(m)
        if kaynak: sec(kaynak + [lo], lo); bpy.ops.object.bake(type=typ, use_selected_to_active=True, use_cage=True, cage_object=kafes.name, margin=margin, margin_type='EXTEND', use_clear=True, **kw)
        else: sec([lo]); bpy.ops.object.bake(type=typ, margin=margin, margin_type='EXTEND', use_clear=True, **kw)
        lo.data.materials.clear(); bpy.data.materials.remove(m); a = np.empty(img.size[0] * img.size[1] * 4, 'f'); img.pixels.foreach_get(a); return a.reshape(img.size[1], img.size[0], 4)[::-1, :, :3].copy()
    def pisir(s, size=1024, ss=2, ao=32, ao_uz=0.35, ao_taban=.30, norm_guc=1.0):
        """kürklü karakterde ao_taban=.6, norm_guc=.6 iyi durur (yoksa kürk benek benek olur). taslak: 512, 1, 10"""
        t = time.time(); s._uv(); t1 = time.time(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = False; N = size * ss; img = bpy.data.images.new('pis', N, N, float_buffer=True, alpha=False); img.colorspace_settings.name = 'Non-Color'; w = sc.world or bpy.data.worlds.new('W'); sc.world = w
        try: w.light_settings.distance = ao_uz
        except Exception: pass
        diger = [(o, o.hide_render) for o in bpy.data.objects if o.type == 'MESH']
        for o, _ in diger: o.hide_render = True
        R = {}; lo, ka, hi = s._patlat(); mats = {m for m in hi.data.materials if m}; mg = 6 * ss; H = [hi]
        for ch in ['renk', 'uclu']: u = s._kanal(mats, ch); R[ch] = s._bake(lo, img, 'EMIT', 1, mg, H, ka); s._geri(u)
        R['normal'] = s._bake(lo, img, 'NORMAL', 1, mg, H, ka, normal_space='TANGENT'); a1 = s._bake(lo, img, 'AO', ao, mg, H, ka); hi.hide_render = True
        V = np.concatenate([yaz_ag(p['low']) for p in s.p]); lo.data.vertices.foreach_set('co', V.ravel().astype('f')); lo.data.update(); a2 = s._bake(lo, img, 'AO', ao, mg); R['ao'] = (ao_taban + (1 - ao_taban) * np.sqrt(np.clip(a1, 0, 1))) * (.45 + .55 * np.sqrt(np.clip(a2, 0, 1)))
        for o in (lo, ka, hi): bpy.data.objects.remove(o)
        for o, v in diger: o.hide_render = v
        from PIL import Image; kucult = lambda a: a.reshape(size, ss, size, ss, -1).mean((1, 3)); R = {k: kucult(v) for k, v in R.items()}; srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055); sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{s.out}/{s.name}_{n}.png')
        nr = .5 + (R['normal'] - .5) * norm_guc; sv(srgb(R['renk']), 'renk'); sv(np.stack([nr[..., 0], nr[..., 1], R['uclu'][..., 0]], -1), 'normal'); sv(np.stack([R['ao'].mean(-1), R['uclu'][..., 1], R['uclu'][..., 2]], -1), 'ek'); s.R = R; print(f'  pisirme: uv {t1 - t:.1f} sn, toplam {time.time() - t:.1f} sn', flush=True); return R
    # ---- ağırlık ----
    def _agirlik(s, p, V):
        B = len(s.isk.names); b = p['bag']
        if callable(b): A = np.asarray(b(V), float)
        elif isinstance(b, str) and b != 'oto': A = np.zeros((len(V), B)); A[:, s.isk.id(b)] = 1
        elif isinstance(b, dict):
            A = np.zeros((len(V), B))
            for k, w in b.items(): A[:, s.isk.id(k)] = w
        else:
            t, W = s.taban; d, i = t.query(V, k=6); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); A = np.einsum('nk,nkb->nb', w, W[i]); me = p['low'].data; E = np.array([e.vertices[:] for e in me.edges])
            for _ in range(p['yumusat']):
                S = np.zeros_like(A); c = np.zeros(len(V)); np.add.at(S, E[:, 0], A[E[:, 1]]); np.add.at(S, E[:, 1], A[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); A = A * .5 + S / np.maximum(c, 1)[:, None] * .5
        return A / np.maximum(A.sum(1, keepdims=True), 1e-9)
    # ---- dışarı ----
    def _topla(s, objs, decim=None):
        P, N, U, I, W, X = [], [], [], [], [], []; base = 0
        for p in objs:
            o = p['low']
            if decim and ucgen(o) > 60: o = kopya(o, 'lod'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = decim; d.use_collapse_triangulate = True; uygula_mod(o)
            me = o.data; me.calc_loop_triangles(); V = rig.g(yaz_ag(o)); q = dict(p); q['low'] = o; A = s._agirlik(q, V); ii, ww = rig.ilk4(A); L = np.array([t.loops[:] for t in me.loop_triangles]).ravel(); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); cn = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', cn); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv)
            nn = rig.g(cn.reshape(-1, 3))[L]; uu = uv.reshape(-1, 2)[L]; vv = lv[L]; key = np.concatenate([vv[:, None], np.round(nn * 60), np.round(uu * 8192)], 1).astype('i4'); k, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel()
            P.append(V[vv[f]]); N.append(nn[f]); U.append(uu[f]); I.append(ii[vv[f]]); W.append(ww[vv[f]]); X.append(inv + base); base += len(f)
            if decim and o is not p['low']: bpy.data.objects.remove(o)
        return [np.concatenate(a) for a in (P, N, U, I, W, X)]
    def yaz(s, lods=(1.0, .4, .14), ek=None):
        isk = s.isk; blob = b''; H = dict(ad=s.name, kemik=[dict(n=n, p=isk.parent[i], j=[round(float(x), 5) for x in isk.J[i]], b=[round(float(x), 6) for x in isk.B[i]], s=isk.src[i]) for i, n in enumerate(isk.names)], zincir=[dict(ad=z['name'], ids=z['ids'], son=[round(float(x), 5) for x in z['son']], stiff=z['stiff'], damp=z['damp'], grav=z['grav'], wind=z['wind'], r=z['r']) for z in isk.zincir], lod=[], ek=ek or {})
        def add(a):
            nonlocal blob; o = len(blob); b = a.tobytes(); blob += b + b'\0' * (-len(b) % 4); return o
        for r in lods:
            P, N, U, I, W, X = s._topla(s.p, None if r >= 1 else r); lo, hi = P.min(0), P.max(0); sc = float((hi - lo).max()); q = np.round((P - lo) / sc * 65535).astype('<u2'); w8 = np.round(W * 255).astype(int); w8[:, 0] += 255 - w8.sum(1); assert len(P) < 65536
            H['lod'].append(dict(v=len(P), t=len(X) // 3, min=[float(x) for x in lo], olcek=sc, pos=add(np.concatenate([q, np.zeros((len(q), 1), '<u2')], 1)), nor=add(np.concatenate([np.round(N * 127), np.zeros((len(N), 1))], 1).astype('i1')), uv=add(np.round(np.clip(U, 0, 1) * 65535).astype('<u2')), ki=add(I.astype('u1')), kw=add(np.clip(w8, 0, 255).astype('u1')), ix=add(X.astype('<u2'))))
        open(f'{s.out}/{s.name}.bin', 'wb').write(blob); json.dump(H, open(f'{s.out}/{s.name}.json', 'w')); print(f"  {s.name}: kemik {len(isk.names)}", ' '.join(f"LOD{i} {l['t']} ucgen {l['v']} kose" for i, l in enumerate(H['lod'])), f'{len(blob) / 1024:.0f} KB'); return H
    # ---- poz önizleme (Cycles, pişmiş dokuyla) ----
    def onizle(s, out, pozlar=(('idle-a', 0),), views=(0, 40, 180), size=2.4, res=(420, 620), center=(0, 0, 1.0), samples=16, dokulu=True, duzelt=None):
        from PIL import Image; P, N, U, I, W, X = s._topla(s.p); mt = bpy.data.materials.new('on'); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']
        def tex(n, cs):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{s.out}/{s.name}_{n}.png', check_existing=False); t.image.colorspace_settings.name = cs; return t
        if dokulu:
            r = tex('renk', 'sRGB'); nt.links.new(r.outputs[0], b.inputs['Base Color']); q = tex('normal', 'Non-Color'); sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(q.outputs[0], sp.inputs[0]); cb = nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(sp.outputs[0], cb.inputs[0]); nt.links.new(sp.outputs[1], cb.inputs[1]); cb.inputs[2].default_value = 1; nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(cb.outputs[0], nm.inputs['Color']); nt.links.new(nm.outputs[0], b.inputs['Normal']); nt.links.new(sp.outputs[2], b.inputs['Roughness']); e = tex('ek', 'Non-Color'); s2 = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(e.outputs[0], s2.inputs[0]); nt.links.new(s2.outputs[1], b.inputs['Metallic']); nt.links.new(r.outputs[0], b.inputs['Emission Color']); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 6; nt.links.new(s2.outputs[2], mu.inputs[0]); nt.links.new(mu.outputs[0], b.inputs['Emission Strength'])
        hid = [o for o in bpy.data.objects if o.type == 'MESH']; st = [o.hide_render for o in hid]; ims = []
        for o in hid: o.hide_render = True
        for clip, k in pozlar:
            Q, T = s.isk.k.clip(clip); RQ, RP = s.isk.poz(Q, T, duzelt=duzelt); M = s.isk.deri(RQ, RP); k = int(k * (len(M) - 1)) if isinstance(k, float) else min(k, len(M) - 1); V = s.isk.uygula(M[k], P, I, W); F = X.reshape(-1, 3); o = sahne.ag('on', rig.bl(V), F); l = o.data.uv_layers.new(name='UV'); l.data.foreach_set('uv', U[X].ravel().astype('f')); o.data.materials.append(mt); f = f'{out}.{clip}.png'; sahne.goster(f, center=center, size=size, views=views, res=res, samples=samples); ims.append(Image.open(f).convert('RGB')); os.remove(f); bpy.data.objects.remove(o)
        for o, h in zip(hid, st): o.hide_render = h
        W_ = max(i.width for i in ims); I_ = Image.new('RGB', (W_, sum(i.height for i in ims))); y = 0
        for i in ims: I_.paste(i, (0, y)); y += i.height
        I_.save(out); return out
