"""Lâl Hatun: vampirlerin önderi. Fildişi çan etek, kara korse, dokuz bıçaklı yaka, cam dikenli taç, kalbinde kara gül, elinde camdan iğne kılıç.
Çalıştır: bl/bin/python karakter/lal.py [hizli ad|bak ad|taslak|pisir|ag|diken]"""
import sys, time, math, os; sys.path.insert(0, 'bl_lib'); T0 = time.time(); KIP = sys.argv[1] if len(sys.argv) > 1 else 'hizli'
import sahne, bpy, numpy as np, giysi as g, rig; from mh import MH, D as MHD; from mathutils import Vector, noise; from pisir import uygula_mod, yaz_ag; from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator as Pch; from scipy.spatial import cKDTree
PI = math.pi; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); L = lambda a, b, t: a + (b - a) * t; bir = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12)
sahne.temiz(); R = np.random.default_rng(11); P = []
g_tutamlar = g.tutamlar
def _disa(*a, **k): o = g_tutamlar(*a, **k); o.data.flip_normals(); return o  # kitaplıktaki g.tutam yüzleri içe dönük: hepsini dışa çevir
g.tutamlar = _disa
if KIP == 'diken': # ayrı küçük model: 50 cm cam diken (sırtındaki yelpaze ve fırlattığı dikenler). Kökü z = 0, ucu yukarı
    import statik as st; s = st.Statik('diken'); hal = [(0, .009), (.055, .0265), (.14, .0300), (.27, .0205), (.40, .0095), (.5, .0008)]; n = 5; VV, FF = [], []
    for j, (z, r_) in enumerate(hal): c = np.array([.010 * math.sin(z * 9), .016 * (z / .5) ** 2, z]); VV += [c + [r_ * math.cos(a) * 1.15, r_ * math.sin(a) * .85, 0] for a in np.arange(n) / n * 2 * PI + j * .16]
    FF = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(hal) - 1) for i in range(n)] + [tuple(range(n))[::-1]]; b = len(VV); gov = sahne.ag('govde', VV, FF, smooth=False)
    def yama(o): # doku: kiremit katmanındaki tek düz kırmızı kareye sıkıştır (toprak kurdun da olsa diken kızıl kalsın diye)
        uygula_mod(o); v = yaz_ag(o); li = np.array([o.data.loops[i].vertex_index for i in range(len(o.data.loops))]); return np.stack([.055 + .006 * np.sin(v[li, 0] * 60), .096 + .006 * (v[li, 2] * 4 - 1)], -1)
    s.ekle(gov, 'kiremit', (1.27, .10, .22), sert=0, isik=.42, uv=yama(gov))
    for z, a, by in ((.085, .5, .075), (.165, 3.4, .060)): u = np.array([math.cos(a), math.sin(a), 0]); c = np.array([0, .002, z]); q = [c + u * .018 + np.array([0, 0, -.016]), c + u * .018 + np.array([-u[1], u[0], 0]) * .009, c + u * .018 + np.array([0, 0, .016]), c + u * .018 - np.array([-u[1], u[0], 0]) * .009, c + u * (.022 + by * .62) + np.array([0, 0, by * .80])]; yo = sahne.ag('yan', q, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], smooth=False); s.ekle(yo, 'kiremit', (1.27, .16, .30), sert=0, isik=.72, uv=yama(yo))
    s.yaz(ao=False); st.onizle(s, 'ld_diken.png', views=(0, 90), size=.62, center=(0, 0, .25), res=(200, 360), samples=12); sys.exit()
def ekle(ad, o, tris=None, bag='oto', onem=1.0, kafes=.012, low=None, yum=1): P.append((ad, o, tris, bag, onem, kafes, low, yum)); return o
# ---------- gövde ----------
m = MH().macro(sex='female', age='young', muscle=.45, weight=.28, height=.72, ideal=1.0); m.v = m.v * .80 + MH().macro(sex='female', age='old', muscle=.45, weight=.28, height=.72, ideal=1.0).v * .20
for n, w in [('ears/#-ear-shape-pointed', 1), ('ears/#-ear-scale-vert-incr', .5), ('cheek/#-cheek-bones-incr', .9), ('cheek/#-cheek-volume-decr', .55), ('cheek/#-cheek-inner-decr', .4), ('chin/chin-width-decr', .45), ('chin/chin-triangle', .35), ('chin/chin-prominent-incr', .25), ('head/head-oval', .5), ('head/head-fat-decr', .4), ('eyes/#-eye-corner2-up', .85), ('eyes/#-eye-height2-decr', .30), ('eyes/#-eye-height3-decr', .25), ('eyes/#-eye-scale-incr', .35), ('eyebrows/eyebrows-angle-up', .7), ('nose/nose-scale-horiz-decr', .45), ('nose/nose-hump-incr', .22), ('nose/nose-width3-decr', .5), ('nose/nose-point-width-decr', .4), ('nose/nose-scale-vert-incr', .2), ('mouth/mouth-scale-horiz-decr', .25), ('mouth/mouth-angles-down', .45), ('mouth/mouth-cupidsbow-incr', .5), ('mouth/mouth-lowerlip-volume-incr', .3), ('neck/neck-scale-horiz-decr', .4), ('breast/female-young-averagemuscle-averageweight-mincup-averagefirmness', .7), ('armslegs/#-hand-fingers-length-incr', .7), ('armslegs/#-hand-fingers-diameter-decr', .4)]: m.target(n, w)
m.ground(); rig.oranla(m, boy=dict(neck=1.22, spine_02=1.05, lowerarm=1.06), kafa=.96); m.ground(); V = m.verts(); m.v *= 1.88 / V[m.part('body')[0]][:, 2].max(); m.ground(); V = m.verts(); isk = rig.insan(m); J = {n: rig.bl(isk.J[i]) for i, n in enumerate(isk.names)}; body = m.part('body')[0]; AG = rig.mh_agirlik(m, isk)
TI, TF, _ = m.part('helper-tights'); TV = V[TI]; kolagir = AG[TI][:, [isk.id(n) for n in isk.names if n.startswith(('upperarm', 'lowerarm', 'hand', 'fing', 'thumb'))]].sum(1); GB = g.agac(sahne.ag('govdebvh', TV, [f for f in TF if kolagir[f].mean() < .55])); BB = g.agac(g.bolum(m, V, 'body', lambda c: c[2] > 1.50, 'kafabvh'))
for n in ('govdebvh', 'kafabvh'): bpy.data.objects.remove(bpy.data.objects[n])
def goster_isin(bvh, o, d): r = bvh.ray_cast(Vector(o), Vector(d)); return np.array(r[0]) if r[0] else None
def nitelik(o, ad, deger): a = o.data.attributes.new(ad, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(deger, 'f')); return o
def yuz(ad, G, uv=None, ters=False, **nit):
    """G (nv, nu, 3) ızgarasından yüzey; v aşağı. uv (nv, nu, 2). nit: köşe nitelikleri (nv, nu)"""
    nv, nu, _ = G.shape; i = np.arange(nv * nu).reshape(nv, nu); F = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); F = F[:, ::-1] if ters else F; o = sahne.ag(ad, G.reshape(-1, 3), F.tolist(), None if uv is None else uv.reshape(-1, 2), None if uv is None else F.tolist()); [nitelik(o, k, np.broadcast_to(x, (nv, nu)).ravel()) for k, x in nit.items()]; return o
def izuv(o, G, bol=1, kay=0.0):
    """ızgara ağını (kaynatmadan önce) gerçek uzunluklarla, sütunları 'bol' dilime ayırarak aç; dikişler dilim sınırlarına gelir"""
    nv, nu, _ = G.shape; en = np.linalg.norm(np.diff(G, axis=1), axis=2); by = np.concatenate([np.zeros((1, nu)), np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2), 0)]); q = []; ks = np.array_split(np.arange(nu - 1), bol); U = np.zeros((nu - 1, nv, 2, 2))
    for d, k in enumerate(ks):
        c = np.concatenate([np.zeros((nv, 1)), np.cumsum(en[:, k], 1)], 1); c = c - c[:, -1:] / 2; Y = by[:, k[0]:k[-1] + 2].mean(1)
        for a, j in enumerate(k): U[j, :, 0] = np.stack([c[:, a] + d * 9 + kay, Y], -1); U[j, :, 1] = np.stack([c[:, a + 1] + d * 9 + kay, Y], -1)
    l = o.data.uv_layers.new(name='elle'); uv = np.zeros((len(o.data.loops), 2), 'f')
    for f in o.data.polygons:
        for li in f.loop_indices:
            v = o.data.loops[li].vertex_index; i, j = divmod(v, nu); js = [divmod(x, nu)[1] for x in f.vertices]; j0 = min(js); uv[li] = U[j0, i, j - j0]
    l.data.foreach_set('uv', uv.ravel()); return o
def acilim(o, aci=78): # az adalı otomatik açılım
    uygula_mod(o); [o.data.uv_layers.remove(u) for u in list(o.data.uv_layers)]; o.data.uv_layers.new(name='elle'); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(aci), island_margin=0.0, area_weight=.3, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); return o
def dusur(o, tris, aci=78):
    from pisir import kopya, ucgen; uygula_mod(o); q = kopya(o, o.name + '_d'); n = ucgen(q)
    if n > tris: d = q.modifiers.new('d', 'DECIMATE'); d.ratio = tris / n; d.use_collapse_triangulate = True; uygula_mod(q)
    return acilim(q, aci)
# ---------- malzeme ekleri ----------
def _rengin(mt): b = mt.node_tree.nodes['Principled BSDF']; return mt.node_tree, b, b.inputs['Base Color'].links[0].from_socket
hexl = lambda h: (*[((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)], 1)
def kat(mt, nit, renk, a=0.0, b=1.0, guc=1.0, metal=None, puruz=None):
    """köşe niteliği a..b arasında malzemeye renk (ve metal/pürüz) kat"""
    nt, bs, src = _rengin(mt); N, K = nt.nodes.new, nt.links.new; at = N('ShaderNodeAttribute'); at.attribute_name = nit; r = N('ShaderNodeMapRange'); r.inputs[1].default_value, r.inputs[2].default_value, r.inputs[3].default_value, r.inputs[4].default_value = a, b, 0, guc; K(at.outputs['Fac'], r.inputs[0]); _kar(nt, bs, src, r.outputs[0], renk, metal, puruz); return mt
def desen(mt, im, renk, guc=1.0, kabart=0.0, metal=None, puruz=None):
    """uv ile giydirilen gri maske: renk ve kabartı"""
    nt, bs, src = _rengin(mt); N, K = nt.nodes.new, nt.links.new; uv = N('ShaderNodeUVMap'); uv.uv_map = 'UV'; t = N('ShaderNodeTexImage'); t.image = im; K(uv.outputs[0], t.inputs[0]); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = guc; K(t.outputs[0], mu.inputs[0]); _kar(nt, bs, src, mu.outputs[0], renk, metal, puruz)
    if kabart: bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = kabart; K(t.outputs[0], bp.inputs['Height']); (K(bs.inputs['Normal'].links[0].from_socket, bp.inputs['Normal']) if bs.inputs['Normal'].links else None); K(bp.outputs[0], bs.inputs['Normal'])
    return mt
def _kar(nt, bs, src, f, renk, metal, puruz):
    N, K = nt.nodes.new, nt.links.new; x = N('ShaderNodeMix'); x.data_type = 'RGBA'; K(f, x.inputs[0]); K(src, x.inputs[6]); x.inputs[7].default_value = hexl(renk); K(x.outputs[2], bs.inputs['Base Color'])
    for ad, h in (('Metallic', metal), ('Roughness', puruz)):
        if h is None: continue
        q = N('ShaderNodeMix'); K(f, q.inputs[0]); s = bs.inputs[ad]; (K(s.links[0].from_socket, q.inputs[2]) if s.links else setattr(q.inputs[2], 'default_value', s.default_value)); q.inputs[3].default_value = h; K(q.outputs[0], s)
# ---------- işleme deseni: dikenli gül dalları (metre ölçüsüyle çizilir, yüzey açılımındaki gerilme telafi edilir) ----------
class Tuval:
    def __init__(s, W, H, boy, yari, zemin=0): s.W, s.H, s.boy, s.r = W, H, boy, yari; s.im = Image.new('L', (W, H), zemin); s.d = ImageDraw.Draw(s.im)
    def cok(s, q, c=255): # q: [(açı, metre)] çokgen, dikişten taşarsa iki yana da
        p = [(a / (2 * PI) * s.W, y / s.boy * s.H) for a, y in q]
        for k in (-1, 0, 1): s.d.polygon([(x + k * s.W, y) for x, y in p], fill=c)
    def serit(s, pts, w, c=255):
        p = np.array(pts, float); r = np.array([s.r(min(1, max(0, y / s.boy))) for y in p[:, 1]]); d = np.gradient(p, axis=0); x, y = d[:, 0] * r, d[:, 1]; n = np.hypot(x, y) + 1e-9; w = np.broadcast_to(w, len(p)); nx, ny = -y / n * w / r, x / n * w; s.cok(list(zip(p[:, 0] + nx, p[:, 1] + ny)) + list(zip(p[::-1, 0] - nx[::-1], p[::-1, 1] - ny[::-1])), c)
    def daire(s, a, y, r, c=255, n=14, e=1.0, don=0.0): R0 = s.r(min(1, max(0, y / s.boy))); s.cok([(a + (math.cos(k) * r * math.cos(don) - math.sin(k) * r * e * math.sin(don)) / R0, y + math.cos(k) * r * math.sin(don) + math.sin(k) * r * e * math.cos(don)) for k in np.linspace(0, 2 * PI, n, endpoint=False)], c)
    def gul(s, a, y, r, on=255, arka=0):
        """üstten görünen gül: iç içe taç yaprakları"""
        q = R.random() * 6; R0 = s.r(min(1, max(0, y / s.boy)))
        for j, (n, k, rr) in enumerate([(5, .62, .52), (5, .40, .42), (3, .20, .30)]):
            for i in range(n): t = q + j * .6 + i / n * 2 * PI; s.daire(a + math.cos(t) * r * k / R0, y + math.sin(t) * r * k, r * rr, arka); s.daire(a + math.cos(t) * r * k / R0, y + math.sin(t) * r * k, r * rr * .86, on)
        s.daire(a, y, r * .13, arka); s.daire(a, y, r * .07, on)
    def dal(s, a, y, yon, boy, w, S=1, derin=0, gul=.03, c=255):
        """yon 0 = aşağı; S kıvrılma yönü"""
        ds = .008; n = max(6, int(boy / ds)); pts = [(a, y)]; Y = []; A1, f1, ph = R.uniform(.35, .75), R.uniform(.9, 1.5), R.uniform(0, 6)
        for i in range(n):
            t = i / n; th = yon + S * A1 * math.sin(2 * PI * f1 * t + ph) * (1 - t) - S * A1 * math.sin(ph) * (1 - t) + (S * 5.2 * max(0, t - .62) ** 1.3 / .38 ** .3 * (1.6 if derin else 1.0)); Y.append(th); r = s.r(min(1, max(0, pts[-1][1] / s.boy))); pts.append((pts[-1][0] + math.sin(th) * ds / r, pts[-1][1] + math.cos(th) * ds))
        W = np.array([w * (1 - .78 * k / n) for k in range(n + 1)]); s.serit(pts, W, c); sg = 1
        for i in range(4, n - 2, 5 if derin else 4): # dikenler
            sg = -sg; (pa, py), th, r = pts[i], Y[i], s.r(min(1, max(0, pts[i][1] / s.boy))); u, v_ = np.array([math.sin(th), math.cos(th)]), np.array([math.cos(th), -math.sin(th)]) * sg; b = .0045 + W[i] * .8; h = .010 + W[i] * 1.7; q = [u * -b, v_ * W[i] * .5 + u * b * .2 + v_ * h * .4, v_ * h - u * b * .9, u * b]; s.cok([(pa + e[0] / r, py + e[1]) for e in q], c)
        if derin < 1:
            for i in range(int(n * .16), int(n * .80), max(7, int(n * .21))): sg = -sg; s.dal(*pts[i], Y[i] + sg * R.uniform(.6, 1.1), boy * R.uniform(.30, .46) * (1 - .4 * i / n), W[i] * .74, sg, derin + 1, gul * .7, c)
            for i in range(int(n * .24), n - 6, 17): sg = -sg; th = Y[i] + sg * R.uniform(.7, 1.2); s.yaprak(*pts[i], th, R.uniform(.036, .054) * (1 - .25 * derin), c)
        if gul and derin < 2 and R.random() < (.95 if derin == 0 else .55): s.gul(*pts[-1], gul, c, 255 - c)
    def yaprak(s, a, y, th, b, c=255):
        r = s.r(min(1, max(0, y / s.boy))); u, v_ = np.array([math.sin(th), math.cos(th)]), np.array([math.cos(th), -math.sin(th)]); t = np.linspace(0, 1, 7); e = np.sin(PI * t ** .8) * b * .34; q = [u * b * k + v_ * w for k, w in zip(t, e)] + [u * b * k - v_ * w for k, w in zip(t[::-1], e[::-1])]; s.cok([(a + p[0] / r, y + p[1]) for p in q], c); s.serit([(a + u[0] * b * k / r, y + u[1] * b * k) for k in (.1, .5, .92)], .0009, 255 - c)
    def ver(s, ad): i = bpy.data.images.new(ad, s.W, s.H, float_buffer=False, alpha=False); i.colorspace_settings.name = 'Non-Color'; a = np.ones((s.H, s.W, 4), 'f'); a[..., :3] = np.asarray(s.im, 'f')[::-1, :, None] / 255; i.pixels.foreach_set(a.ravel()); i.pack(); return i
# ---------- etek ----------
GZ, KN = 1.135, 16  # bel yüksekliği, büyük kıvrım sayısı
_r = Pch([0, .05, .13, .26, .45, .65, .82, .94, 1.0], [.096, .164, .226, .288, .352, .424, .508, .585, .625]); EB = 1.32
def etek(p, v, pay=0.0, ince=0.0, kiv=1.0):
    """p: kıvrım açısı (-pi/2 ön), v: 0 bel .. 1 yer -> nokta. Eşit olmayan, sırtı yumuşak, dibi keskin kıvrımlar; arkada kuyruk"""
    p, v = np.broadcast_arrays(np.asarray(p, float), np.asarray(v, float)); q = p + PI / 2; a = p + .10 * np.sin(2 * q) + .045 * np.sin(5 * q) + .03 * np.sin(3 * q + 2.2 * v) * v; t = np.abs(np.sin(q * KN / 2)); k = kiv * (t ** .62 - .60) * (.004 + .064 * v ** 1.15) * (1 + .30 * np.sin(3 * q + 1) * np.cos(2 * q))
    if ince: k = k + ince * (.0030 * np.sin(q * KN * 3 + 1.1) * ss(.55, .0, v) + .0022 * np.sin(q * KN * 1.5 + 5 * v) * v)
    r = _r(v) + pay + k; ark = np.maximum(0, np.sin(a)); cy = L(-.040, .015, ss(0, .35, v)); on_ = np.maximum(0, -np.sin(a)); return np.stack([r * np.cos(a), cy + r * (.97 - .13 * on_ * ss(.45, .05, v)) * np.sin(a) + .34 * ark ** 2 * v ** 2.5, GZ * (1 - v) + .004 - .010 * v * np.sin(q * KN / 2) ** 2], -1)
HI = KIP != 'hizli'; NI = lambda n: n if HI else max(4, n // 4)
# ---------- malzemeler ----------
fil = g.mal('fil', '#efe6d8', '#dfd2bf', .46, kabart=.0004, olcek=7, kabart_olcek=190, kirli=.55); filk = g.mal('filk', '#c9bba9', '#b5a593', .62, kabart=.0004, olcek=9, kabart_olcek=200, kirli=.6); astar = g.mal('astar', '#8d1428', '#a81c33', .5, kabart=.0005, olcek=6, kabart_olcek=80, kirli=.5); dip = g.mal('dip', '#3a1420', '#2c121c', .8, olcek=6, kirli=0)
kadife = g.mal('kadife', '#24212b', '#2e2a36', .74, kabart=.0006, olcek=12, kabart_olcek=240, damar=(64, '#3a3444'), kirli=.8); saten = g.mal('saten', '#292631', '#34303c', .36, kabart=.0002, olcek=10, kabart_olcek=200, kirli=1.1); demir = g.mal('demir', '#5b5667', '#777084', .32, metal=.9, kabart=.0006, olcek=22, kabart_olcek=80, kirli=1.4); gumus = g.mal('gumus', '#a5a3b0', '#c6c4cf', .30, metal=.9, kabart=.0005, olcek=30, kabart_olcek=90, kirli=1.1)
cam = g.mal('cam', '#c4142e', isima=('#c4142e', .30), uc='#ff4a5e', puruz=.16, kirli=0); camk = g.mal('camk', '#ff2a30', isima=('#ff2a30', .42), puruz=.12, kirli=0); cak = g.mal('cak', '#d81a36', isima=('#d81a36', .30), uc='#ff3a50', puruz=.14, kirli=0); sac = g.mal('sac', '#1c1b22', '#26242d', .44, olcek=22, kirli=.8, uc='#302d39'); gulm = g.mal('gulm', '#211b27', '#2d2431', .40, kabart=.0005, olcek=40, kirli=1.0, uc='#8a2540'); tirnak = g.mal('tirnak', '#26202b', '#3a2f3f', .18, kirli=0)
ten = g.mal('ten', '#e4d7d1', '#d6c6c3', .44, kabart=.0003, olcek=14, kabart_olcek=260, kirli=.45); goza = g.mal('goza', '#b9aaa8', '#a89896', puruz=.30, olcek=60, kirli=0); iris = g.mal('iris', '#e01226', isima=('#e01226', .40), puruz=.3, kirli=0); bebek = g.mal('bebek', '#2a0a10', puruz=.1, kirli=0); kasm = g.mal('kasm', '#2b2630', puruz=.7, kirli=0)
# ---------- etek: üstten inen kara diken dalları, alttan yükselen soluk güller ----------
if HI:
    T1 = Tuval(4096, 1360, EB, lambda v: float(_r(v))); T2 = Tuval(4096, 1360, EB, lambda v: float(_r(v)))
    for i in range(11): T1.dal(-PI / 2 + (i + .5) / 11 * 2 * PI + R.normal() * .05, -.01, R.normal() * .15, R.uniform(.42, .78), .0105, 1 if i % 2 else -1, 0, .046)
    for i in range(13): T2.dal(-PI / 2 + (i + .2) / 13 * 2 * PI + R.normal() * .05, EB * .985, PI + R.normal() * .25, R.uniform(.36, .66), .0105, 1 if i % 2 else -1, 0, .058)
    if KIP == 'desen': s_ = Image.new('RGB', (2048, 680), (239, 230, 216)); s_.paste((176, 146, 100), mask=T2.im.resize((2048, 680))); s_.paste((42, 36, 48), mask=T1.im.resize((2048, 680))); s_.save('ld_desen.png'); print('desen', time.time() - T0); sys.exit()
    dkara, dsolgun = T1.ver('dkara'), T2.ver('dsolgun'); desen(fil, dsolgun, '#bfa273', .75, .0012); desen(fil, dkara, '#2b2632', .96, .0025, puruz=.4); kat(fil, 'kenar', '#a5865a', .040, .038, .9, metal=.35, puruz=.42); kat(fil, 'kenar', '#372f3a', .0062, .0052, .95)
ac = lambda v: .09 + .50 * np.asarray(v, float) ** .9  # önde açılan yakanın yarı açısı
def ustetek(nu, nv):
    u, t = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); NS = 10; vh = .985 - .120 * np.sin(PI * np.mod(u * NS, 1)) ** .8; v = t * (1 - t ** 3 * (1 - vh)); a = ac(v); p = L(-PI / 2 + a, 3 * PI / 2 - a, u); G = etek(p, v, 0, 1); gen = (2 * PI - 2 * a) * _r(v); return G, np.stack([p / (2 * PI), 1 - v], -1), np.minimum(np.minimum(u, 1 - u) * gen, (vh * 1.0 - v) * EB * .9 + (1 - t) * .02)
G, UV, ke = ustetek(NI(560), NI(120)); ue = yuz('ustetek', G, UV, kenar=ke); g.kalin(ue, .007, 1); g.boya(ue, fil)
u, v = np.meshgrid(np.linspace(0, 2 * PI, NI(760)), np.linspace(0, 1.075, NI(28))); G = etek(u - PI / 2, v, -.026, 0, .8); n = np.stack([np.cos(u - PI / 2), np.sin(u - PI / 2), 0 * u], -1); ae = yuz('altetek', G + n * (.0050 * np.sin(u * 95))[..., None] * ss(0, .3, v)[..., None]); g.boya(ae, filk)
VS = np.array([0, .05, .12, .22, .35, .50, .66, .81, .94, 1.075]); EK = 48
def etekdus(vs, pay=.004): pj = np.linspace(-PI / 2, 3 * PI / 2, EK + 1); return np.stack([etek(pj, x, pay) for x in vs])
G = etekdus(VS); el = izuv(yuz('etek_d', G), G, 4)
import bmesh
def kaynat(o, d=1e-4): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=d); b.to_mesh(o.data); b.free(); o.data.update(); return o
def topla(objs, ad):
    for o in objs: uygula_mod(o)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); objs[0].name = ad; return objs[0]
kaynat(el); ZE = []
for i in range(8): p = -PI / 2 + (i + .5) / 8 * 2 * PI; isk.zincir_ekle(f'etek{i}_', 'pelvis', [rig.g(etek(p, x, 0, 0, 0)) for x in (.10, .52, 1.0)], stiff=.055, damp=.90, grav=.45, wind=.5, yaricap=.03); ZE.append(p)
def etekw(Vg):
    X = rig.bl(Vg); n = len(X); A = np.zeros((n, len(isk.names))); v = np.clip(1 - X[:, 2] / GZ, 0, 1); C = np.stack([etek(p, v, 0, 0, 0)[:, :2] for p in ZE], 1); o = C.mean(1); th = np.arctan2(X[:, 1] - o[:, 1], X[:, 0] - o[:, 0]); tc = np.arctan2(C[..., 1] - o[:, None, 1], C[..., 0] - o[:, None, 0]); d = np.mod(th[:, None] - tc, 2 * PI); a = d.argmin(1); b = (a + 1) % 8; ar = np.mod(tc[np.arange(n), b] - tc[np.arange(n), a], 2 * PI); f = ss(0, 1, d[np.arange(n), a] / ar); w1 = ss(.05, .24, v); w2 = ss(.42, .68, v); A[:, isk.id('pelvis')] = 1 - w1
    for k, w in ((a, 1 - f), (b, f)): A[np.arange(n), [isk.id(f'etek{i}_0') for i in k]] += w * w1 * (1 - w2); A[np.arange(n), [isk.id(f'etek{i}_1') for i in k]] += w * w1 * w2
    return A
ekle('etek', topla([ue, ae], 'etek'), None, etekw, 1.0, .045, el, 0)
Gi = np.concatenate([etekdus([1.075], .002), etekdus([.82], -.05), etekdus([.62], -.10), np.broadcast_to(np.array([0, .03, .52]), (1, EK + 1, 3))]); ic = izuv(yuz('icetek', Gi), Gi, 2); kaynat(ic); g.boya(ic, dip); ekle('icetek', ic, None, etekw, .22, .01, yum=0)
# ---------- korse: gövdeye oturan, önde ve arkada sivri uçlu ----------
def yaricap(q, z): # gövdenin o açı ve yükseklikteki yarıçapı (q = 0 ön)
    h = goster_isin(GB, (0, -.045, z), (math.sin(q), -math.cos(q), 0)); return np.linalg.norm(h[:2] - [0, -.045]) if h is not None else .16
from scipy.ndimage import gaussian_filter
QG, ZG = np.linspace(-PI, PI, 73), np.linspace(.96, 1.56, 31); RG = np.array([[yaricap(q, z) for q in QG[:-1]] for z in ZG]); RG = gaussian_filter(RG, (1.2, 1.6), mode=('nearest', 'wrap')); RG = np.concatenate([RG, RG[:, :1]], 1)
from scipy.interpolate import RegularGridInterpolator as RGI
RI = RGI((ZG, QG), RG, bounds_error=False, fill_value=None); kust = lambda q: 1.372 + .174 * np.exp(-(np.abs(q) / .47) ** 1.8) + .055 * ss(2.0, 3.0, abs(q)); kalt = lambda q: 1.120 - .150 * np.exp(-(q / .36) ** 2) - .060 * np.exp(-((PI - abs(q)) / .45) ** 2)
def korse(q, t, pay, ince=0):
    q, t = np.broadcast_arrays(np.asarray(q, float), np.asarray(t, float)); zu, za = kust(q), kalt(q); z = L(zu, za, t); r = RI(np.stack([np.clip(z, .97, 1.555), q], -1)).reshape(z.shape) * (1 - .115 * np.exp(-((z - 1.185) / .055) ** 2)) + pay; ev = np.clip(1 - z / GZ, 0, 1); ro = _r(ev) * .985 + .014 * ss(0, .1, ev) + .014; r = np.where(z < GZ, np.maximum(r, ro + (pay - .013)), r)
    if ince:
        for s_ in (.24, .56, .95, 1.42, 1.95, 2.5): d = (np.abs(q) - s_ * L(1.0, .55, ss(.2, 1, t))) * r; r = r + .0050 * np.exp(-(d / .0050) ** 2)
        r = r + .0045 * (np.exp(-(((t) * (zu - za) - .006) / .006) ** 2) + np.exp(-(((1 - t) * (zu - za) - .006) / .006) ** 2)) + .0035 * np.exp(-((np.abs(q) * r - .012) / .0035) ** 2)
    return np.stack([r * np.sin(q), -.045 - r * np.cos(q), z], -1)
q, t = np.meshgrid(np.linspace(-PI, PI, NI(360)), np.linspace(0, 1, NI(110))); ko = yuz('korse', korse(q, t, .013, 1), kenar=np.minimum(t, 1 - t) * (kust(q) - kalt(q))); kat(saten, 'kenar', '#8d8998', .013, .011, .9, metal=.8, puruz=.3); g.kalin(ko, .006, -1); g.boya(ko, saten)
kl = g.boya(g.tutamlar('klips', [g.tutam([korse(s_ * .020, t_, .016), korse(s_ * .075, t_ + .018, .023), korse(s_ * .17, t_ + .050, .014)], .0065, .6, 6, .06, .8) for t_ in np.linspace(.06, .84, 11) for s_ in (-1, 1)]), gumus)
q, t = np.meshgrid(np.linspace(-PI, PI, 29), [0, .14, .35, .56, .78, 1]); kd = kaynat(izuv(yuz('korse_d', korse(q, t, .016)), korse(q, t, .016), 2)); KDA = cKDTree(V[body])
def korsew(Vg): # gövdeden aktar, bel altı leğenle gitsin (etekle ayrılmasın)
    d, i = KDA.query(rig.bl(Vg), k=8); w = 1 / (d + 1e-3) ** 2; A = (AG[body][i] * w[..., None]).sum(1) / w.sum(1)[:, None]; A = np.concatenate([A, np.zeros((len(A), len(isk.names) - A.shape[1]))], 1); t = ss(1.25, 1.15, Vg[:, 1])[:, None]; Q = np.zeros_like(A); Q[:, isk.id('pelvis')] = 1; return A * (1 - t) + Q * t
ekle('korse', topla([ko, kl], 'korse'), None, korsew, 1.15, .022, kd, 1)
# ---------- kadife üst beden ve kollar, sivri omuz ----------
bl_ = lambda c: abs(c[0]) > .30 and np.dot(c * [np.sign(c[0]), 1, 1] - J['hand_l'], J['hand_l'] - J['lowerarm_l']) > .002
ub = g.bolum(m, V, 'helper-tights', lambda c: (c[2] > 1.27 or abs(c[0]) > .27) and c[2] < 1.585 and not bl_(c), 'ust'); om = J['upperarm_l']
g.sisir(ub, lambda v: .007 - .006 * ss(.385, .42, abs(v[:, 0])) + .052 * np.exp(-((abs(v[:, 0]) - om[0] - .012) / .036) ** 2) * ss(om[2] - .015, om[2] + .05, v[:, 2]) + .010 * np.exp(-((abs(v[:, 0]) - .36) / .03) ** 2)); g.boya(g.alt(ub, 1 if HI else 0), kadife); (g.puruz(ub, .0025, .05, 3) if HI else None); ekle('ust', ub, None, 'oto', .9, .012, dusur(ub, 900))
def boyun(q, z): d = Vector((math.sin(q), -math.cos(q), 0)); r = BB.ray_cast(Vector((0, -.022 - .25 * (z - 1.60), z)) + d * .20, -d); return np.array(r[0]) if r[0] else np.array([0, -.022, z]) + np.array(d) * .05
q = np.linspace(-PI, PI, NI(120)); G = np.stack([np.array([boyun(x, L(1.612 + .010 * math.cos(x * 2) + (.007 * abs(math.sin(x * 9)) if HI else .004), 1.552, t_)) for x in q]) + np.stack([np.sin(q), -np.cos(q), 0 * q], -1) * (.0065 + .006 * t_ + (.003 if t_ in (0, 1) else 0)) for t_ in (0, .10, .5, .9, 1)]); bo = yuz('boyunluk', G, kenar=np.array([0, .01, .05, .01, 0])[:, None]); g.kalin(bo, .004, 1); g.boya(bo, kat(g.mal('saten2', '#2b2733', '#38323f', .34, olcek=10, kirli=1.0), 'kenar', '#8d8998', .012, .008, .9, metal=.8, puruz=.3)); q = np.linspace(-PI, PI, 17); Gb = np.stack([np.array([boyun(x, z) for x in q]) + np.stack([np.sin(q), -np.cos(q), 0 * q], -1) * o_ for z, o_ in ((1.619, .0065), (1.585, .0125), (1.552, .0165))]); ekle('boyunluk', bo, None, {'neck': .85, 'spine_03': .15}, .9, .010, kaynat(izuv(yuz('boyunluk_d', Gb), Gb)))
# ---------- baş: yüz boyası köşe nitelikleriyle ----------
hc = np.array([0, -.025, 1.800]); goz_ = {s: g.yaz_ag(g.bolum(m, V, f'helper-{s}-eye', name='tmp' + s)) for s in 'lr'}; [bpy.data.objects.remove(bpy.data.objects['tmp' + s]) for s in 'lr']; gm = {s: v.mean(0) for s, v in goz_.items()}; gr = np.linalg.norm(goz_['l'] - gm['l'], axis=1).max()
def yon_(c): d = np.asarray(c, float) - hc; return np.arctan2(d[..., 0], -d[..., 1]), np.arctan2(d[..., 2], np.hypot(d[..., 0], d[..., 1]))
_sc = Pch([0, .10, .28, .60, .92, 1.15, 1.36, 1.58, 1.92, 2.12, 2.4, PI], [.30, .35, .37, .28, .08, -.12, -.17, -.03, -.03, -.44, -.62, -.70]); sacc = lambda a: _sc(np.abs(a))  # saç çizgisi (yükseliş açısı)
yuzk = lambda c: c[2] > 1.578 and abs(c[0]) < .16 and (lambda q: q[1] < sacc(q[0]) + .10)(yon_(c))
bas = g.bolum(m, V, 'body', yuzk, 'bas'); g.alt(bas, 2 if HI else 0); uygula_mod(bas); X = yaz_ag(bas); du = np.zeros(len(m.v))
for t_ in ('mouth-upperlip-volume-incr', 'mouth-lowerlip-volume-incr'):
    for l in open(MHD + f'targets/mouth/{t_}.target'):
        q = l.split()
        if len(q) == 4 and q[0] != '#': du[int(q[0])] = max(du[int(q[0])], np.linalg.norm([float(x) for x in q[1:]]))
dm, di = cKDTree(V[body]).query(X, k=4); w = 1 / (dm + 1e-4) ** 2; dud = ((du[body] / .02)[di] * w).sum(1) / w.sum(1); gd = np.minimum(*[np.linalg.norm((X - gm[s]) * [1, 1, 1.12], axis=1) - gr for s in 'lr']); nitelik(bas, 'dudak', dud); nitelik(bas, 'goz', gd)
yan = np.exp(-(((np.abs(X[:, 0]) - .050) / .016) ** 2 + ((X[:, 2] - 1.712) / .020) ** 2)) * (X[:, 1] < -.05); nitelik(bas, 'yanak', yan)
kat(ten, 'yanak', '#a88f98', 0, 1, .55); kat(ten, 'goz', '#7a4a5c', .022, .002, .62); kat(ten, 'goz', '#1f1620', .0042, .0016, .95); kat(ten, 'dudak', '#6e1428', .35, .75, .92, puruz=.28); g.boya(bas, ten); ekle('bas', bas, None, 'oto', 2.7, .006, dusur(bas, 1650, 80), 0)
def gozkap(ad, c, d, r_):
    u = bir(np.cross(d, [0, 0, 1.0])); w = np.cross(u, d); th, f = np.meshgrid(np.linspace(0, 1.45, 6), np.linspace(0, 2 * PI, 13), indexing='ij'); G = c + r_ * (np.cos(th)[..., None] * d + np.sin(th)[..., None] * (np.cos(f)[..., None] * u + np.sin(f)[..., None] * w)); o = yuz(ad, G); l = o.data.uv_layers.new(name='elle'); q = np.stack([th * np.cos(f), th * np.sin(f)], -1).reshape(-1, 2) * r_; l.data.foreach_set('uv', np.array([q[x_.vertex_index] for x_ in o.data.loops], 'f').ravel()); (o.data.flip_normals() if (g.normaller(o) @ d).mean() < 0 else None); return kaynat(o, 1e-6)
for s, x in (('l', 1), ('r', -1)):
    e = g.bolum(m, V, f'helper-{s}-eye', name='goz' + s); g.boya(e, goza); d = bir([.07 * x, -1, -.01]); c = gm[s]; i1 = g.elips('ir', c + d * gr * .80, (gr * .47, gr * .26, gr * .47), seg=20); g.boya(i1, iris); i2 = g.elips('be', c + d * gr * 1.025, (gr * .17, gr * .06, gr * .26), seg=12); g.boya(i2, bebek); ekle('goz' + s, topla([e, i1, i2], 'goz' + s), None, 'head', 5.0, .004, gozkap(f'goz{s}_d', c, d, gr * 1.02), 0)
def yuze(x, z, ofs=0): r = BB.ray_cast(Vector((x, -.4, z)), Vector((0, 1, 0))); return np.array(r[0]) + [0, -ofs, 0]
ks = [g.tutam([yuze(x * .0125, gm['l'][2] + .0205, .0015), yuze(x * .028, gm['l'][2] + .0290, .0022), yuze(x * .045, gm['l'][2] + .0315, .0020), yuze(x * .058, gm['l'][2] + .0225, .0006)], .0034, .5, 4, .12, .75, 0, (0, -1, .2)) for x in (-1, 1)]; ekle('kas', g.boya(g.tutamlar('kas', ks, None, (4, 4)), kasm), None, 'head', .9, .004, yum=0)
# ---------- saç: ortadan ayrık, geriye taranmış, beline kadar ----------
from scipy.interpolate import make_interp_spline as mis
def egri_(kn, n, k=2): kn = np.array(kn, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(kn, axis=0), axis=1))]); return mis(d / d[-1], kn, k=min(k, len(kn) - 1))(np.linspace(0, 1, n))
def kafada(a, e, pay=0.0): d = Vector((math.cos(e) * math.sin(a), -math.cos(e) * math.cos(a), math.sin(e))); r = BB.ray_cast(Vector(hc) + d * .4, -d); return (np.array(r[0]) if r[0] else hc + np.array(d) * .1) + np.array(d) * pay
def takkeag(ad, nu, nv, k, uv=0): # saç çizgisinden tepeye düzgün ızgara
    a, t = np.meshgrid(np.linspace(-PI, PI, nu), np.linspace(1, 0, nv) ** 1.15); e = L(sacc(a), PI / 2, t); Gt = np.array([[kafada(x, y, k * (.0015 + .0125 * float(ss(0, .20, q)))) for x, y, q in zip(*z)] for z in zip(a, e, t)]); o = yuz(ad, Gt); return kaynat(izuv(o, Gt, 4) if uv else o)
takke = takkeag('takke', 97 if HI else 25, 26 if HI else 6, .85); TK = []
for x in (-1, 1):
    for kt, (n, py) in enumerate(((44, .008), (34, .013))):
        for i in range(n):
            t_ = (i + R.random()) / n; e = L(.42, 2.05, t_); p0 = kafada(x * .02, e, py) if e < PI / 2 else kafada(PI - x * .02, PI - e, py); q = [p0] + [kafada(x * L(a0, a1, t_), L(sacc(a0) + .07, e1, t_), py + .004) for a0, a1, e1 in ((.50, 2.9, .74), (.98, 2.9, .40), (1.45, 2.9, .05))] + [kafada(x * L(2.16, 2.95, t_), L(-.42, -.52, t_), py + .006)]; q = g.oturt(egri_(q, 12), BB, py * .8); TK.append(g.tutam(q, R.uniform(.0060, .0092), .5, 5 if HI else 3, .30, .45, R.normal() * .3))
tkd = takkeag('takke_d', 25, 6, 1.12, 1)
g.boya(takke, sac); ekle('takke', topla([takke, g.boya(g.tutamlar('tel', TK, np.tile(np.repeat(np.linspace(0, .5, 12), 5 if HI else 3), len(TK))), sac)], 'takke'), None, 'head', 1.2, .014, tkd, 0)
def sirt(x, z): # sırt ve etek yüzeyinin arkadaki y'si
    r = GB.ray_cast(Vector((x, .6, z)), Vector((0, -1, 0))); y = r[0][1] if r[0] else -.02
    if z < 1.12: v = 1 - z / GZ; y = max(y, -.03 + _r(v) * math.sqrt(max(0, 1 - (x / _r(v)) ** 2)) + .34 * v ** 2.5)
    return y
def tutam_yol(k, kt): # k -1..1 yatay yer
    a = PI - k * 1.02; p0 = kafada(a, L(-.02, -.30, abs(k)), .010); p1 = np.array([k * .088, .056 + .024 * (1 - k * k) + .012 * kt, 1.625]); p2 = np.array([k * .122, 0, 1.47]); p3 = np.array([k * .136, 0, 1.30]); uz = 1.045 + .075 * abs(k) ** 1.5 + (.045 if kt == 0 else 0) + R.normal() * .012; p4 = np.array([k * .134 + R.normal() * .006, 0, L(1.30, uz, .55)]); p5 = np.array([k * .120 + R.normal() * .010, 0, uz])
    for p, o in ((p2, .036), (p3, .044), (p4, .036), (p5, .026)): p[1] = max(sirt(p[0], p[2]), .052) + o + .016 * kt
    return [p0, p1, p2, p3, p4, p5]
LK, LH = [], []
for kt, ks_ in ((0, np.linspace(-.88, .88, 6)), (1, np.linspace(-1, 1, 7))):
    for k in ks_:
        kn = tutam_yol(k, kt); en = .034 if kt else .036; yk = bir([k * .55, 1, .15]); LK.append(g.tutam(egri_(kn, 8), en, .42, 4, .10, .62, 0, (0, 0, 1))); c = egri_(kn, 22 if HI else 8); LH.append(g.tutam(c, en * .86, .40, 8 if HI else 4, .08, .62, 0, (0, 0, 1)))
        for j in range(10 if HI else 0):
            f = j / 10 * 2 * PI + R.normal() * .1; sx, sy = math.cos(f) * R.uniform(.75, 1.05), math.sin(f); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); w = np.cross(d, [0, 0, 1.0]); w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-6; w = w * np.sign(w[:, :1] + 1e-9) * [1, 1, 1]; h = np.cross(w, d); tt = np.linspace(0, 1, len(c)); gen = en * (.62 + .38 * np.sin(np.minimum(1, tt / .35) * PI / 2)) * (1 - np.maximum(0, (tt - .35) / .65) ** 1.6 * .80); LH.append(g.tutam(c + w * (sx * gen * .78)[:, None] + h * (sy * gen * .34)[:, None], en * R.uniform(.20, .30), .8, 5, .10, .8, R.normal() * .3))
sd = g.tutamlar('sac_d', LK, None, (8, 4)); sh = g.boya(g.tutamlar('sac', LH), sac); ZS = []
for ad, x in (('sacl', .078), ('saco', 0), ('sacr', -.078)): pts = [np.array([x * f, sirt(x, z) + o, z]) for z, f, o in ((1.625, .8, .010), (1.44, 1.1, .046), (1.25, 1.15, .050), (1.06, 1.0, .038))]; pts[0][1] = .072; isk.zincir_ekle(ad, 'neck', [rig.g(p) for p in pts], stiff=.018, damp=.93, grav=.8, wind=1.0, yaricap=-.055); ZS.append((x, [ad + str(i) for i in range(3)]))
def sacw(Vg):
    X = rig.bl(Vg); n = len(X); A = np.zeros((n, len(isk.names))); z = X[:, 2]; t = ss(1.70, 1.60, z); A[:, isk.id('head')] = 1 - t; s = np.clip((1.625 - z) / (1.625 - 1.06), 0, 1) * 3; xc = np.array([q[0] for q in ZS]); x = np.clip(X[:, 0], -.078, .078); f = [np.clip(1 - np.abs(x - c) / .078, 0, 1) for c in xc]
    for w, (_, ks_) in zip(f, ZS):
        for i in range(3): A[:, isk.id(ks_[i])] += t * w * (np.clip(1 - np.abs(s - (i + .5)), 0, 1) + (i == 0) * (s < .5) * (.5 - s) * 1.0 + (i == 2) * (s > 2.5) * (s - 2.5))
    return A
ekle('sac', sh, None, sacw, 1.0, .016, sd, 0)
# ---------- dokuz bıçaklı yaka ----------
BK, BH = [], []
for i, ang in enumerate((0, 33, -33, 66, -66, 98, -98, 128, -128)):
    r_ = math.radians(ang); u = np.array([math.sin(r_), math.cos(r_), 0]); c_ = (1 + math.cos(r_)) / 2; boy = L(.17, .345, c_ ** .8); b0 = np.array([0, -.014, 1.548 + .012 * math.cos(r_)]) + u * [.078, .070, 0]; e0, e1 = math.radians(L(34, 64, c_ ** .6)), math.radians(L(18, 38, c_ ** .6)); yol = [b0]; n = 7
    for k in range(n - 1): e = L(e0, e1, (k + .5) / (n - 1)); yol.append(yol[-1] + (u * math.cos(e) + np.array([0, 0, math.sin(e)])) * boy / (n - 1))
    yol = np.array(yol); en = L(.034, .052, c_)
    def bicak(yol, en, seg, kal, diken=0): # kesit: kenar, dış sırt, kenar, iç sırt
        VV, FF = [], []; n = len(yol); w = np.cross([0, 0, 1.0], u); pr = Pch([0, .16, .42, .74, .93, 1], [.42, .72, 1.0, .66, .24, .02])
        for k in range(n):
            t = k / (n - 1); d = bir(yol[min(k + 1, n - 1)] - yol[max(k - 1, 0)]); h = np.cross(d, w) * -1; h = h if h @ u < 0 else -h; b = en * float(pr(t)) * (1 + (diken * .18 * max(0, math.sin(t * PI * 7)) ** 6 if diken else 0)); q = kal * float(pr(t)) ** .5 * (1 if t < 1 else .1)
            for s_ in range(seg): f = s_ / seg * 2 * PI; x_, y_ = math.cos(f), math.sin(f); x_ = math.copysign(abs(x_) ** 1.0, x_); rd = (1 - abs(x_)) ** 1.0 if seg > 4 else abs(y_); VV.append(yol[k] + w * b * x_ + h * (b * .22 * (abs(x_) ** 2) + math.copysign(q * rd, y_)))
        for k in range(n - 1):
            for s_ in range(seg): FF.append((k * seg + s_, k * seg + (s_ + 1) % seg, (k + 1) * seg + (s_ + 1) % seg, (k + 1) * seg + s_))
        FF.append(tuple(range(seg))[::-1]); FF.append(tuple(range((n - 1) * seg, n * seg))); return VV, FF
    BK.append(bicak(yol, en, 4, .0085)); BH.append(bicak(egri_(yol, 40 if HI else 7), en, 16 if HI else 4, .0080, 1))
yd = g.tutamlar('yaka_d', BK, None, (7, 4)); yh = g.tutamlar('yaka', BH); X = np.array([v for q in BH for v in q[0]]).reshape(9, -1, 16 if HI else 4, 3); kn_ = np.abs(np.cos(np.arange(16 if HI else 4) / (16 if HI else 4) * 2 * PI)); nitelik(yh, 'kenar', np.tile(kn_, X.shape[0] * X.shape[1])); bk = g.mal('bk', '#34303b', '#433e4c', .44, metal=.25, olcek=14, kirli=.9); kat(bk, 'kenar', '#8a8497', .88, .97, .8, puruz=.34)
def disa(o): b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.update(); return o
disa(yd); disa(yh); g.boya(yh, bk); ekle('yaka', yh, None, {'spine_03': .70, 'neck': .30}, 1.15, .010, yd, 0)
# ---------- taç: başın üstünden geçen kara halka, beş cam diken, alında yakut ----------
def tacta(th, pay): d = Vector((math.sin(th), -.42 * math.cos(th) - .05, math.cos(th))).normalized(); c = hc + [0, 0, -.02]; r = BB.ray_cast(Vector(c) + d * .4, -d); return np.array(r[0]) + np.array(d) * pay, np.array(d)
bp = lambda t_: .019 - .017 * float(ss(1.0, 1.45, abs(t_))); TB = [tacta(t_, bp(t_))[0] for t_ in np.linspace(-1.45, 1.45, 40 if HI else 15)]; TD, TH, KD_ = [], [], []
def serit3(yol, en, kal, merkez): # yassı bant
    VV, FF = [], []; yol = np.array(yol); n = len(yol)
    for k in range(n): d = bir(yol[min(k + 1, n - 1)] - yol[max(k - 1, 0)]); h = bir(yol[k] - merkez); w = np.cross(d, h); t = abs(2 * k / (n - 1) - 1); e = en * (1 - .55 * t ** 2); VV += [yol[k] + w * e * x_ + h * kal * y_ for x_, y_ in ((-1, 0), (0, 1), (1, 0), (0, -1))]
    for k in range(n - 1): FF += [(k * 4 + s_, k * 4 + (s_ + 1) % 4, (k + 1) * 4 + (s_ + 1) % 4, (k + 1) * 4 + s_) for s_ in range(4)]
    return VV, FF + [(3, 2, 1, 0), tuple(range((n - 1) * 4, n * 4))]
bnd = disa(g.tutamlar('taband', [serit3(TB, .0100, .0065, hc)])); bndd = disa(g.tutamlar('taband_d', [serit3([tacta(t_, bp(t_))[0] for t_ in np.linspace(-1.45, 1.45, 13)], .0105, .0075, hc)])); g.boya(bnd, demir)
for i, (dg, boy) in enumerate(((0, .255), (31, .205), (-31, .205), (61, .150), (-61, .150))):
    p, d = tacta(math.radians(dg), .016); u = bir([math.sin(math.radians(dg)), .10, math.cos(math.radians(dg))]); yol = [p - u * .008, p + u * boy * .10, p + u * boy * .26, p + u * boy * .62 + np.array([0, .006, 0]), p + u * boy + np.array([0, .018, 0])]; TD.append(g.tutam(yol, .0165 if i < 3 else .0135, .85, 4, .03, .42, 0, (0, 1, 0))); TH.append(g.tutam(egri_(yol, 14), .0160 if i < 3 else .0130, .85, 5, .03, .42, .5, (0, 1, 0))); KD_ += [g.tutam([p + (np.cross(u, [0, 1, 0]) * math.cos(f) + np.array([0, 1, 0]) * math.sin(f)) * .012 - u * .004, p + (np.cross(u, [0, 1, 0]) * math.cos(f) + np.array([0, 1, 0]) * math.sin(f)) * .021 + u * .016, p + (np.cross(u, [0, 1, 0]) * math.cos(f) + np.array([0, 1, 0]) * math.sin(f)) * .015 + u * .040], .0050, .6, 5, .08, .9) for f in (.8, 2.4, 3.9, 5.5)]
tk = g.tutamlar('tacd', TH, np.tile(np.repeat(np.linspace(0, 1, 14) ** 1.6, 5), 5)); tk.data.polygons.foreach_set('use_smooth', [False] * len(tk.data.polygons)); g.boya(tk, cam); kd2 = g.boya(g.tutamlar('tirnaklar', KD_), demir); ya = tacta(0, .026)[0] + [0, -.004, -.006]; yt = g.boya(g.elips('yakut', ya, (.0068, .0050, .0105), seg=16), camk); yc = g.boya(g.elips('yuva', ya + [0, .002, 0], (.0095, .0045, .0135), seg=16), demir)
ekle('tac', topla([bnd, kd2, yt, yc], 'tac'), None, 'head', 1.1, .008, topla([bndd, g.elips('yk_d', ya + [0, 0, 0], (.0095, .0062, .0135), seg=8)], 'tac_d'), 0); ekle('tacdiken', tk, None, 'head', 1.0, .006, g.tutamlar('tacdiken_d', TD, None, (5, 4)), 0)
# ---------- kalbin üstünde kara gül ----------
r0 = GB.ray_cast(Vector((.068, -.5, 1.400)), Vector((0, 1, 0))); gn_ = bir([.34, -1, .22]); gp = np.array(r0[0]) + gn_ * .012; gx = bir(np.cross(gn_, [0, 0, 1])); gy = np.cross(gx, gn_)
def gulyap(ns, nt):
    VV, FF, TT = [], [], []; b = 0
    for j, (n, r_, h, kv, bk_) in enumerate(((5, .047, .004, .55, 1.12), (5, .034, .013, .75, 1.10), (4, .021, .021, .95, 1.25), (3, .010, .026, 1.1, 1.5))):
        for i in range(n):
            f0 = i / n * 2 * PI + j * .63 + (.10 if j % 2 else 0)
            for a_ in range(nt):
                t = a_ / (nt - 1)
                for s_ in range(ns): s = s_ / (ns - 1) * 2 - 1; f = f0 + s * PI / n * bk_; rr = r_ * (.18 + .82 * t ** .75) * (1 - .10 * s * s * t); y = h * (1 - .2 * t) + .016 * math.sin(t * PI * .72) * kv - .010 * (t > .8) * (t - .8) * 5 * (1.2 - abs(s)) * (j < 2); VV.append(gp + gx * math.cos(f) * rr + gy * math.sin(f) * rr + gn_ * (y + .0022 * (i % 2))); TT.append(max(0, t - .80) * 3.2)
            FF += [(b + a_ * ns + s_, b + a_ * ns + s_ + 1, b + (a_ + 1) * ns + s_ + 1, b + (a_ + 1) * ns + s_) for a_ in range(nt - 1) for s_ in range(ns - 1)]; b += ns * nt
    return VV, FF, TT
VV, FF, TT = gulyap(9, 8); gh = sahne.ag('gul', VV, FF); nitelik(gh, 'uc', TT); g.kalin(gh, .0014, 1); g.boya(g.alt(gh), gulm); kor = g.boya(g.elips('kor', gp + gn_ * .024, (.0062,) * 3, seg=12), camk); VV, FF, _ = gulyap(3, 3); gd_ = sahne.ag('gul_d', VV, FF)
YP = [g.tutam([gp + (gx * math.cos(f) + gy * math.sin(f)) * .028 - gn_ * .004, gp + (gx * math.cos(f) + gy * math.sin(f)) * .052 + gn_ * .002, gp + (gx * math.cos(f) + gy * math.sin(f)) * .078 - gn_ * .006], .013, .22, 5, .05, .5, 0, gn_) for f in (.5, 2.7, 4.1)]
ekle('gul', topla([gh, kor, g.boya(g.tutamlar('yprk', YP), demir)], 'gul'), None, 'spine_03', 1.6, .008, topla([gd_, g.elips('kor_d', gp + gn_ * .024, (.0062,) * 3, seg=6), g.tutamlar('yprk_d', [(v, f) for v, f in [g.tutam([gp + (gx * math.cos(f) + gy * math.sin(f)) * .028 - gn_ * .004, gp + (gx * math.cos(f) + gy * math.sin(f)) * .052 + gn_ * .002, gp + (gx * math.cos(f) + gy * math.sin(f)) * .078 - gn_ * .006], .013, .22, 4, .05, .5, 0, gn_) for f in (.5, 2.7, 4.1)]])], 'gul_d'), 0); acilim(P[-1][6], 85)
# ---------- geniş kollar: dirsekten açılır, bilekten sarkar ----------
if HI:
    T3 = Tuval(2048, 900, .62, lambda v: .06 + .14 * v)
    for i in range(5): T3.dal((i + .5) / 5 * 2 * PI + R.normal() * .1, -.01, R.normal() * .2, R.uniform(.22, .36), .0075, 1 if i % 2 else -1, 0, .032)
    dkol = T3.ver('dkol')
filkol = g.mal('filkol', '#efe6d8', '#dfd2bf', .46, kabart=.0004, olcek=7, kabart_olcek=190, kirli=.55)
if HI: desen(filkol, dkol, '#2b2632', .96, .002, puruz=.4)
kat(filkol, 'bant', '#8d8998', .092, .090, .9, metal=.8, puruz=.3); kat(filkol, 'bant', '#2b2733', .078, .076, 1, puruz=.35); kat(filkol, 'kenar', '#a5865a', .030, .028, .9, metal=.35, puruz=.42); kat(filkol, 'kenar', '#372f3a', .0052, .0042, .95)
HKM = kat(g.mal('hkm', '#292631', '#34303c', .36, olcek=10, kirli=.9), 'kenar', '#a5a3b0', .24, .20, .9, metal=.7, puruz=.36)
for S, x in (('l', 1), ('r', -1)):
    E, W_ = J['lowerarm_' + S], J['hand_' + S]; d = bir(W_ - E); Lf = np.linalg.norm(W_ - E); yn = bir(np.cross(d, [0, 0, 1.0])); up = np.cross(yn, d); hz = bir(d * [1, 1, 0])
    def kol(f, v, pay=0.0, ince=0.0, E=E, d=d, Lf=Lf, yn=yn, up=up, hz=hz):
        """f 0 üst .. pi alt; v 0 dirsek .. 1 ağız"""
        f, v = np.broadcast_arrays(np.asarray(f, float), np.asarray(v, float)); c = (1 - np.cos(f)) / 2; T_ = E + d * (.015 + (Lf - .010) * v)[..., None] + up * ((.046 + .003 * v) * (.70 + .30 * ss(0, .05, v)))[..., None]; Bt = E + d * (.015 + (Lf - .045) * np.minimum(1, v * 1.05) ** 1.15)[..., None] - up * (.046 * (1 - v) * (.70 + .30 * ss(0, .05, v)))[..., None] - np.array([0, 0, 1.0]) * (.50 * v ** 1.55)[..., None] - hz * (.055 * v ** 2.5)[..., None]
        bas_ = .74 + .26 * ss(0, .05, v); w = L(.051, .088, v ** .8) * bas_ * np.sin(f) * (1 - .30 * c * v); kv = .013 * v * np.sin(f * 5 + 1.0 + v) * np.sin(f) ** 2 + ince * (.0035 * np.sin(f * 14 + 6 * v) * v + .0020 * np.sin(v * 60) * ss(.25, .0, v)); w = w + (pay + kv) * np.sign(np.sin(f) + 1e-9) * np.abs(np.sin(f)) ** .5
        return T_ * (1 - c)[..., None] + Bt * c[..., None] + yn * w[..., None] - up * (pay * np.cos(f) * -1)[..., None]
    f, v = np.meshgrid(np.linspace(0, 2 * PI, NI(200)), np.linspace(0, 1, NI(90))); G = kol(f, v, 0, 1); kh = yuz('kol' + S, G, np.stack([f / (2 * PI), 1 - v], -1), ters=True, kenar=(1 - v) * L(.24, .52, (1 - np.cos(f)) / 2), bant=v); g.kalin(kh, .006, 0, 1); g.boya(kh, filkol, astar); f, v = np.meshgrid(np.linspace(0, 2 * PI, 13), [0, .18, .40, .64, .85, 1.0]); G0 = kol(f, v, .003); f, v = np.meshgrid(np.linspace(0, 2 * PI, 13), [1.0, .85, .60, .30]); G1 = kol(f, v, np.array([.003, -.007, -.007, -.007])[:, None]); kd = kaynat(topla([izuv(yuz(f'kol{S}_d', G0, ters=True), G0, 2), izuv(yuz('i', G1, ters=True), G1, 2, 50)], f'kol{S}_d'))
    def halka(f, h, pay): return E + d * (.008 + .028 * h)[..., None] + (yn * np.cos(f)[..., None] + up * np.sin(f)[..., None]) * (.0560 + pay)[..., None]
    f, h_ = np.meshgrid(np.linspace(0, 2 * PI, NI(60)), np.linspace(0, 1, NI(16))); hk = yuz('hk', halka(f, h_, .0015 * np.exp(-((h_ - .5) / .16) ** 2) - .012 * (np.abs(h_ - .5) > .49)), ters=True, kenar=np.minimum(h_, 1 - h_)); g.boya(hk, HKM); f, h_ = np.meshgrid(np.linspace(0, 2 * PI, 13), np.array([0, .04, .96, 1.0])); Gh = halka(f, h_, .0015 - .016 * (np.abs(h_ - .5) > .49)); hd_ = izuv(yuz('hk_d', Gh, ters=True), Gh, 1, 90)
    kh = topla([kh, hk], 'kol' + S); kd = topla([kd, kaynat(hd_)], f'kol{S}_d')
    p0, p1, p2 = [E + d * Lf * .82 - np.array([0, 0, 1.0]) * h for h in (.03, .26, .50)]; isk.zincir_ekle('kol' + S, 'lowerarm_' + S, [rig.g(p) for p in (p0, p1, p2)], stiff=.007, damp=.92, grav=1.0, wind=.8, yaricap=.03)
    def kolw(Vg, S=S, E=E, d=d, Lf=Lf):
        X = rig.bl(Vg); al = np.clip((X - E) @ d, 0, Lf); q = np.maximum(0, ((E + d * al[:, None]) - X)[:, 2]) / .50; A = np.zeros((len(X), len(isk.names))); w1, w2 = ss(.07, .26, q), ss(.42, .68, q); A[:, isk.id('lowerarm_' + S)] = 1 - w1; A[:, isk.id(f'kol{S}0')] = w1 * (1 - w2); A[:, isk.id(f'kol{S}1')] = w1 * w2; return A
    ekle('kol' + S, kh, None, kolw, 1.0, .020, kd, 0)
    # el, tırnak
    bilek = lambda c, x=x: c[0] * x > .30 and np.dot(c * [x, 1, 1] - J['hand_l'], J['hand_l'] - J['lowerarm_l']) > -.010
    h = g.bolum(m, V, 'body', bilek, 'el' + S); g.boya(g.alt(h, 2 if HI else 0), ten_el := g.mal('ten_el' + S, '#e4d7d1', '#d6c6c3', .44, kabart=.0003, olcek=14, kabart_olcek=260, kirli=.6)); ekle('el' + S, h, None, 'oto', 1.5, .005, dusur(h, 540, 80), 0); uc = m.rig(); q = []
    for f in range(1, 6): a, b = [np.array(z) for z in uc[f'finger{f}-3.{S.upper()}'][:2]]; dd = bir(b - a); w = .0052 if f > 1 else .0062; q.append(g.tutam([b - dd * .010 + [0, 0, .002], b + dd * .006 + [0, 0, .002], b + dd * .024 - [0, 0, .003]], w, .55, 4, .10, .95))
    ekle('tirnak' + S, g.boya(g.tutamlar('tirnak' + S, q, None, (3, 4)), tirnak), None, 'oto', .9, .004, None, 0)
# ---------- iğne kılıç (sağ elde) ----------
rg = m.rig(); k_ = np.array(rg['finger2-1.R'][0]) - np.array(rg['finger5-1.R'][0]); f_ = bir(J['fing1_r'] - J['hand_r']); av = bir(np.cross(k_, f_)); kc = (J['hand_r'] + J['fing1_r']) / 2 + (J['fing1_r'] - J['hand_r']) * .10; av = av if av[2] < 0 else -av; kc = kc + av * .022; kd_ = bir(bir(k_) * .90 + f_ * .30); print('kılıç yönü', kd_.round(2), 'avuç', av.round(2), 'kemer', bir(k_).round(2))
kx = bir(np.cross(kd_, av)); kiz = lambda *z: [kc + kd_ * a for a in z]
kb = g.tutam([kc + kd_ * a for a in (-.082, -.074, -.02, .035, .052)], .0105, .9, 10 if HI else 6, .9, .95); kab = g.tutamlar('kabza', [kb]); g.boya(kab, g.mal('kabm', '#3a3441', '#4a4252', .55, cizgi=('DIAGONAL', 60), kabart=.001, kirli=.9)); tp = g.boya(g.elips('topuz', kc - kd_ * .094, (.0145,) * 3, seg=14), camk)
KR = [g.tutam([kc + kd_ * .050, kc + kd_ * .058 + (kx * math.cos(f) + av * math.sin(f)) * .030, kc + kd_ * (.082 if j % 2 else .040) + (kx * math.cos(f) + av * math.sin(f)) * (.072 if j % 2 == 0 else .050)], .0072, .8, 6 if HI else 4, .06, .9) for j, f in enumerate((0, PI / 2, PI, 3 * PI / 2))]; kr = g.boya(g.tutamlar('korkuluk', KR), gumus)
NM = 26 if HI else 6; t = np.linspace(0, 1, NM); nm = g.tutam([kc + kd_ * (.052 + 1.02 * a) + av * (-.012 * math.sin(a * PI)) for a in t], .0125, .40, 4, .06, .85, 0, av); nml = g.boya(g.tutamlar('namlu', [nm], np.repeat(ss(.45, 1, t) * .9, 4)), cak); oz = g.boya(g.tutamlar('ozu', [g.tutam([kc + kd_ * (.052 + .97 * a) + av * (-.012 * math.sin(a * PI)) for a in t], .0045, 1.9, 4, .2, 1, 0, av)]), camk)
kl_d = topla([g.tutamlar('kb_d', [g.tutam(kiz(-.105, -.09, -.02, .052), .0120, .9, 5, .9, .8)], None, (4, 5)), g.tutamlar('kr_d', [g.tutam([kc + kd_ * .050, kc + kd_ * .058 + (kx * math.cos(f) + av * math.sin(f)) * .030, kc + kd_ * (.082 if j % 2 else .040) + (kx * math.cos(f) + av * math.sin(f)) * (.072 if j % 2 == 0 else .050)], .0080, .8, 3, .06, .9) for j, f in enumerate((0, PI / 2, PI, 3 * PI / 2))], None, (3, 3)), g.tutamlar('nm_d', [g.tutam([kc + kd_ * (.052 + 1.02 * a) + av * (-.012 * math.sin(a * PI)) for a in np.linspace(0, 1, 6)], .0130, .42, 4, .06, .85, 0, av)], None, (6, 4))], 'kilic_d')
ekle('kilic', topla([kab, tp, kr, nml, oz], 'kilic'), None, 'hand_r', 1.0, .006, kl_d, 0)
# ---------- çıktı ----------
print('kuruldu', round(time.time() - T0, 1), 'parça', len(P), 'kemik', len(isk.names))
from pisir import Karakter
def doldur(ad):
    """adaların arasındaki (ve ışının ıskaladığı) siyah noktaları en yakın dolu renkle kapat: kenar ve uzak görünüşte kara çizgi kalmaz"""
    from PIL import Image; from scipy.ndimage import distance_transform_edt as edt; a = {t: np.asarray(Image.open(f'cikti/{ad}_{t}.png').convert('RGB')) for t in ('renk', 'normal', 'ek')}; i = edt(a['renk'].max(2) < 4, return_distances=False, return_indices=True)
    for t, q in a.items(): Image.fromarray(q[i[0], i[1]]).save(f'cikti/{ad}_{t}.png', optimize=True)
class Pisirici(Karakter):
    """uzak düzeylerde küçük tutamları at, yele şeritlerini daha az sadeleştir (yoksa incecik kara kıymıklar kalıyor)"""
    AT, ORAN = ('kas', 'tirnakl', 'tirnakr'), dict(sac=.36, yaka=.36, tacdiken=.5)
    def _topla(s, objs, decim=None):
        if not decim: return super()._topla(objs, None)
        O, b = [], 0
        for p in objs:
            if decim < .3 and p['name'] in s.AT: continue
            a = super()._topla([p], max(decim, s.ORAN.get(p['name'], 0) if decim < .3 else 0)); a[5] = a[5] + b; b += len(a[0]); O.append(a)
        O = [np.concatenate(q) for q in zip(*O)]; n = np.linalg.norm(O[1], axis=1, keepdims=True); O[1] = np.where(n > .3, O[1] / np.maximum(n, 1e-6), [0, 1.0, 0]); return O
def kur():
    k = Pisirici('lal', isk, (rig.g(V[body]), AG[body]))
    for ad, o, t, b, on, kf, lw, yu in P: k.parca(ad, o, t, b, on, low=lw, kafes=kf, yumusat=yu)
    print('düşük üçgen toplam', sum(sum(len(f.vertices) - 2 for f in p['low'].data.polygons) for p in k.p)); return k
if KIP == 'hizli':
    sys.path.insert(0, '.'); from ld_onizle import hizli; hizli(kur(), sys.argv[2] if len(sys.argv) > 2 else 'ld_lal1', dict(etek='#e6dccd', icetek='#4a1a28', korse='#3a3542', ust='#4a4356', boyunluk='#5a5464', bas='#e4d7d1', gozl='#ff4050', gozr='#ff4050', kas='#2b2630', takke='#37333f', sac='#37333f', yaka='#6a6478', tac='#777084', tacdiken='#ff3b57', gul='#5a2a40', koll='#e6dccd', kolr='#e6dccd', ell='#e4d7d1', elr='#e4d7d1', tirnakl='#26202b', tirnakr='#26202b', kilic='#ff5a70'), isilti=('gozl', 'gozr', 'tacdiken', 'kilic'), pozlar=[('idle-sword', .3), ('levitate-idle', .5), ('sword-dash-rm', .4), ('spell-simple-shoot', .2)], digi=False)
elif KIP == 'bak':
    a = sys.argv[2] if len(sys.argv) > 2 else 'ld_lal_b'; [setattr(q, 'hide_render', True) for p in P for q in ((p[6],) if p[6] else ()) + ((p[1],) if p[0] == 'icetek' else ())]; vw = tuple(int(x) for x in sys.argv[3].split(',')) if len(sys.argv) > 3 else (0, 40, 180); [sahne.goster(a + '.png', center=(0, .04, 1.05), size=2.35, views=vw, res=(460, 700), samples=10)] if 'y' not in sys.argv[4:] else None
    if 'b' not in sys.argv[4:]: sahne.goster(a + 'y.png', center=(0, -.02, 1.70), size=.80, views=(0, 35, 100), res=(520, 520), samples=14)
elif KIP == 'ag': k = kur(); k._uv(); k.yaz(lods=(1, .42, .15))  # doku pişmişse yalnız ağı yeniden yaz
elif KIP in ('taslak', 'pisir'): k = kur(); k.pisir(*((512, 1, 10) if KIP == 'taslak' else (1024, 2, 10))); doldur('lal'); k.yaz(lods=(1, .42, .15))
print('sure', round(time.time() - T0, 1))
