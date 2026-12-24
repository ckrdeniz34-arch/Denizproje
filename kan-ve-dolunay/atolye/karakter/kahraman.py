"""İki kahramanın ortak araçları (zifir.py ve ayaz.py kullanır):
  Boya      : düğüm yerine formül yazarak boyama malzemesi (renk = b.rampa(t, ...) gibi)
  Serit     : saç/yele tutamları için elle boyanmış gibi duran telli şerit dokusu; bütün tutamlar aynı birkaç şeridi paylaşır
  Tutam     : düşük çokgen tutam (yassı, ucu sivri), UV'si şeride oturur
  Kahraman  : pisir.Karakter'in daha iyi UV açan (az ve büyük ada), boyanmış ışık katan, tutamları ayrı LOD'layan hali
Uzay: Blender (z yukarı, karakter -y'ye bakar, sol eli +x)."""
import bpy, bmesh, math, os, json, heapq, numpy as np
import rig, sahne, giysi as g, pisir
from pisir import Karakter, uygula_mod, yaz_ag, ucgen, kopya, sec
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.ndimage import gaussian_filter
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
L = lambda a, b, t: a + (b - a) * t
hx = lambda h: tuple(((c + .055) / 1.055) ** 2.4 if c > .04045 else c / 12.92 for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)))
birim = lambda v: np.asarray(v, float) / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

# ---------------- boyama malzemesi: soketlerle aritmetik ----------------
class If:
    """bir düğüm çıkışı; + - * / ** ile işlem yapılır"""
    def __init__(s, m, sk): s.m, s.s = m, sk
    def __add__(a, b): return a.m.mat('ADD', a, b)
    def __mul__(a, b): return a.m.mat('MULTIPLY', a, b)
    def __sub__(a, b): return a.m.mat('SUBTRACT', a, b)
    def __rsub__(a, b): return a.m.mat('SUBTRACT', b, a)
    def __truediv__(a, b): return a.m.mat('DIVIDE', a, b)
    def __pow__(a, b): return a.m.mat('POWER', a, b)
    def __neg__(a): return a.m.mat('MULTIPLY', a, -1.0)
    __radd__, __rmul__ = __add__, __mul__
class Boya:
    def __init__(s, ad): s.mt = bpy.data.materials.new(ad); s.mt.use_nodes = True; s.nt = s.mt.node_tree; s.b = s.nt.nodes['Principled BSDF']; s.on = {}
    def yeni(s, tip, **k):
        n = s.nt.nodes.new(tip)
        for a, v in k.items(): setattr(n, a, v)
        return n
    def bag(s, h, v):
        if isinstance(v, If): s.nt.links.new(v.s, h); return
        if isinstance(v, str): v = hx(v)
        d = h.default_value
        if hasattr(d, '__len__'): v = tuple(v) if hasattr(v, '__len__') else (v,) * 3; h.default_value = (v + (1.0,))[:len(d)]
        else: h.default_value = float(v)
    def mat(s, op, a, b=0.0, c=None): n = s.yeni('ShaderNodeMath', operation=op); s.bag(n.inputs[0], a); s.bag(n.inputs[1], b); s.bag(n.inputs[2], c) if c is not None else None; return If(s, n.outputs[0])
    def sin(s, a): return s.mat('SINE', a)
    def mutlak(s, a): return s.mat('ABSOLUTE', a)
    def enk(s, a, b): return s.mat('MINIMUM', a, b)
    def enb(s, a, b): return s.mat('MAXIMUM', a, b)
    def kes(s, a): return s.enk(s.enb(a, 0.0), 1.0)
    def ss(s, a, b, x):
        if a > b: return 1.0 - s.ss(b, a, x)
        n = s.yeni('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP'); n.inputs['From Min'].default_value = a; n.inputs['From Max'].default_value = b; s.bag(n.inputs['Value'], x); return If(s, n.outputs[0])
    def bant(s, a, b, x, y=.001): """a..b arasında 1 (kenarları y kadar yumuşak)"""; return s.ss(a - y, a + y, x) * s.ss(b + y, b - y, x)
    def kar(s, t, a, b, tur='MIX'): n = s.yeni('ShaderNodeMix', data_type='RGBA', blend_type=tur); s.bag(n.inputs[0], t); s.bag(n.inputs[6], a); s.bag(n.inputs[7], b); return If(s, n.outputs[2])
    def carp(s, a, k): """renk × sayı"""; n = s.yeni('ShaderNodeCombineColor'); [s.bag(n.inputs[i], k) for i in range(3)]; return s.kar(1.0, a, If(s, n.outputs[0]), 'MULTIPLY')
    def rampa(s, t, dur):
        """dur: [(0..1, '#renk'), ...] duraklar arasında yumuşak geçiş"""
        n = s.yeni('ShaderNodeValToRGB'); e = n.color_ramp.elements
        while len(e) < len(dur): e.new(.5)
        for q, (p, r) in zip(e, sorted(dur)): q.position = p; q.color = (*hx(r), 1)
        s.bag(n.inputs[0], t); return If(s, n.outputs[0])
    def oz(s, ad, cikis='Fac'): """köşe özniteliği"""; n = s.on.get(ad) or s.on.setdefault(ad, s.yeni('ShaderNodeAttribute', attribute_name=ad)); return If(s, n.outputs[cikis])
    def yer(s): """bağlama duruşundaki konum (x, y, z)"""; n = s.on.get('_yer') or s.on.setdefault('_yer', s.yeni('ShaderNodeSeparateXYZ')); s.bag(n.inputs[0], s.oz('p', 'Vector')); return tuple(If(s, n.outputs[i]) for i in range(3))
    def nor(s): n = s.on.get('_nor') or s.on.setdefault('_nor', s.yeni('ShaderNodeSeparateXYZ')); q = s.on.get('_geo') or s.on.setdefault('_geo', s.yeni('ShaderNodeNewGeometry')); s.nt.links.new(q.outputs['Normal'], n.inputs[0]); return tuple(If(s, n.outputs[i]) for i in range(3))
    def siv(s): """çıkıntı +, girinti - (yaklaşık -1..1)"""; q = s.on.get('_geo') or s.on.setdefault('_geo', s.yeni('ShaderNodeNewGeometry')); return (If(s, q.outputs['Pointiness']) - .5) * 14.0
    def vek(s, a, b, c): n = s.yeni('ShaderNodeCombineXYZ'); [s.bag(n.inputs[i], v) for i, v in enumerate((a, b, c))]; return If(s, n.outputs[0])
    def _v(s, sik, kay, v): m = s.yeni('ShaderNodeMapping'); m.inputs['Scale'].default_value = sik; m.inputs['Location'].default_value = (kay, kay * .7, kay * .3); s.nt.links.new((v or s.oz('p', 'Vector')).s, m.inputs['Vector']); return m.outputs[0]
    def gur(s, olcek, detay=3, sik=(1, 1, 1), kay=0.0, v=None): """0..1 gürültü (ortası .5)"""; n = s.yeni('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = olcek; n.inputs['Detail'].default_value = detay; s.nt.links.new(s._v(sik, kay, v), n.inputs['Vector']); return If(s, n.outputs[0])
    def hucre(s, olcek, sik=(1, 1, 1), kay=0.0, cik='Distance', oz='F1', v=None): n = s.yeni('ShaderNodeTexVoronoi', feature=oz); n.inputs['Scale'].default_value = olcek; s.nt.links.new(s._v(sik, kay, v), n.inputs['Vector']); return If(s, n.outputs[cik])
    def bitir(s, renk, puruz=.7, metal=0.0, isima=0.0, kabart=None, km=.001):
        """kabart: yükseklik ifadesi (0..1), km: metre cinsinden derinliği. isima: 0..1 (ek dokusunun mavi kanalı)"""
        b = s.b; s.bag(b.inputs['Base Color'], renk); s.bag(b.inputs['Roughness'], puruz); s.bag(b.inputs['Metallic'], metal)
        if isinstance(isima, If) or isima > 0: s.bag(b.inputs['Emission Color'], renk); s.bag(b.inputs['Emission Strength'], isima)
        if kabart is not None: n = s.yeni('ShaderNodeBump'); n.inputs['Strength'].default_value = 1; n.inputs['Distance'].default_value = km; s.bag(n.inputs['Height'], kabart); s.nt.links.new(n.outputs[0], b.inputs['Normal'])
        return s.mt
def oznitelik(o, ad, a):
    """köşe başına sayı (n,) ya da vektör (n,3)"""
    a = np.asarray(a, 'f'); t = 'FLOAT' if a.ndim == 1 else 'FLOAT_VECTOR'; q = o.data.attributes.get(ad) or o.data.attributes.new(ad, t, 'POINT'); q.data.foreach_set('value' if a.ndim == 1 else 'vector', a.ravel()); return o
def kumas(ad, koyu, orta, acik, puruz=.78, boyuna=(1, 1, .22), ek=None, dik=0.0, km=.0006, isle=None):
    """elle boyanmış kumaş/deri: kıvrım sırtı açık, dibi koyu, geniş fırça lekeleri. ek(b, t) -> t'ye eklenecek; isle(b, renk, puruz) -> (renk, puruz, metal)"""
    b = Boya(ad); x, y, z = b.yer(); nx, ny, nz = b.nor(); t = .42 + b.siv() * .30 + (b.gur(5, 3, boyuna) - .5) * .75 + (b.gur(26, 3, boyuna, 3) - .5) * .28 + nz * .16 + (z - 1.0) * dik
    if ek: t = t + ek(b)
    r = b.rampa(b.kes(t), [(0, koyu), (.45, orta), (1, acik)]); p = puruz + (b.gur(18, 2) - .5) * .16; me = 0.0
    if isle: r, p, me = isle(b, r, p)
    return b.bitir(r, p, me, 0, b.gur(150, 3), km)
def maden(ad, koyu, orta, acik, puruz=.34, metal=.85, isle=None, km=.0004):
    """dövme maden: kenarları parlak, girintileri koyu"""
    b = Boya(ad); nx, ny, nz = b.nor(); k = b.siv(); t = .46 + k * .55 + (b.gur(9, 3) - .5) * .55 + (b.gur(60, 2, (1, 1, .3), 4) - .5) * .22 + nz * .14; r = b.rampa(b.kes(t), [(0, koyu), (.5, orta), (1, acik)]); p = puruz + (b.gur(22, 3) - .5) * .22 - k * .06; me = metal
    if isle: r, p, me = isle(b, r, p, metal)
    return b.bitir(r, p, me, 0, b.gur(45, 3), km)

# ---------------- şerit dokusu ----------------
def rampa(t, dur): p = [d[0] for d in dur]; c = np.array([hx(d[1]) for d in dur]) ** (1 / 2.2); return np.stack([np.interp(t, p, c[:, i]) for i in range(3)], -1) ** 2.2
def serit_boya(w, h, tohum, dur, tel=9, guc=.55, kenar=.45, ayrik=.6, kok=.35, dalga=.05, puruz=.5):
    """telli tutam resmi. satır 0 = kök, sütun = en. dur: kökten uca renk durakları. guc: tel karşıtlığı, kenar: kenar karartması, ayrik: uçta tellerin ayrılması, kok: kökte koyuluk"""
    R = np.random.default_rng(tohum); W, H = w * 2, h * 2; v, u = np.mgrid[0:H, 0:W]; u = (u + .5) / W; v = (v + .5) / H
    def tel_(n, uz): # en boyunca n tel, boyunca yavaş değişir
        a = gaussian_filter(R.normal(size=(H + 64, W + 64)), (H * uz, W / n / 2.6))[32:-32, 32:-32]; return (a - a.mean()) / (a.std() + 1e-9)
    ku = u + dalga * np.sin(v * 5 + tohum) * v; ix = np.clip((ku * W).astype(int), 0, W - 1); iy = np.arange(H)[:, None]; A = tel_(tel, .30)[iy, ix] * .62 + tel_(tel * 2.4, .20)[iy, ix] * .30 + tel_(tel * 5, .10)[iy, ix] * .16; A = np.tanh(A * .9)
    yan = np.abs(u * 2 - 1); K = 1 - kenar * ss(.62, 1.0, yan); ao = K * (1 - kok * ss(.30, .0, v)) ; uc = ss(.55, 1.0, v); ao = ao * (1 - ayrik * uc * ss(.1, -.9, A)); c = rampa(np.clip(v + A * .06, 0, 1), dur) * (1 + guc * A * (.55 + .45 * v))[..., None] * ao[..., None]
    Hh = A * .5 - yan ** 2 * .8; gx = np.gradient(Hh, axis=1) * W / tel * .11; gy = np.gradient(Hh, axis=0) * .4; f = lambda a: a.reshape(h, 2, w, 2, -1).mean((1, 3)); n = np.stack([np.clip(-gx, -.75, .75), np.clip(-gy, -.4, .4)], -1)
    return dict(renk=np.clip(f(c), 0, 1), nor=f(n), puruz=f(np.clip(puruz - A * .10, .1, 1))[..., 0], ao=f(.45 + .55 * ao)[..., 0], isima=np.zeros((h, w)), metal=np.zeros((h, w)))
def serit_maden(w, h, dur, ek=.9):
    """pençe, diken: ortası sırtlı, uca doğru parlayan maden şeridi"""
    v, u = np.mgrid[0:h, 0:w]; u = (u + .5) / w; v = (v + .5) / h; y = u * 2 - 1; k = .72 + .42 * np.exp(-(y / .30) ** 2) - .22 * ss(.6, 1, np.abs(y)); c = rampa(v, dur) * k[..., None]; n = np.stack([y * .55, v * 0], -1); return dict(renk=np.clip(c, 0, 1), nor=n, puruz=np.full((h, w), .26), ao=np.clip(.75 + .25 * k, 0, 1) * 0 + .95, isima=np.zeros((h, w)), metal=np.full((h, w), ek))
class Serit:
    """yan yana şeritlerden oluşan blok; k numaralı şeridin UV'si (k + u) / n, v"""
    def __init__(s, liste): s.l = liste; s.n = len(liste); s.blok = {k: np.concatenate([q[k] for q in liste], 1) for k in ('renk', 'nor', 'puruz', 'ao', 'isima', 'metal')}; s.h, s.w = s.blok['ao'].shape
    def uv(s, k, u, v): e = .035; w = [q['ao'].shape[1] for q in s.l]; k = k % s.n; return ((sum(w[:k]) + (e + u * (1 - 2 * e)) * w[k]) / sum(w), .01 + v * .98)

# ---------------- düşük çokgen tutam ----------------
def egri(nok, n):
    """noktalardan geçen yumuşak eğri, eşit aralıklı n nokta"""
    P = np.asarray(nok, float); m = len(P)
    if m == 2: return P[0] + (P[1] - P[0]) * np.linspace(0, 1, n)[:, None]
    from scipy.interpolate import CubicSpline, make_interp_spline
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); f = make_interp_spline(d, P, k=min(3, m - 1)); q = f(np.linspace(0, d[-1], 160)); e = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); return np.stack([np.interp(np.linspace(0, e[-1], n), e, q[:, i]) for i in range(3)], 1)
def tutam(yol, en, kalin, ust, n=5, kesit=4, k=0, dolgun=.35, kok=.55, burgu=0.0, alt=.45, dizi=None, sivri=1.7):
    """yol: kökten uca noktalar; en: en geniş yarı genişlik (m); ust: dışa bakan yön (tek ya da nokta başına); k: şerit no. -> (V, F, UV(köşe başına değil, yüz köşesi başına))
    dizi: halka yerleri (0..1), verilmezse eşit"""
    Y = egri(yol, 61); t = np.asarray(dizi, float) if dizi is not None else np.linspace(0, 1, n); n = len(t); P = np.stack([np.interp(t, np.linspace(0, 1, 61), Y[:, i]) for i in range(3)], 1); D = birim(np.gradient(P, axis=0)); U = np.asarray(ust, float); U = np.tile(U, (n, 1)) if U.ndim == 1 else np.stack([np.interp(t, np.linspace(0, 1, len(U)), U[:, i]) for i in range(3)], 1)
    W = birim(np.cross(D, U)); H_ = np.cross(W, D); a = burgu * t[:, None]; W, H_ = W * np.cos(a) + H_ * np.sin(a), H_ * np.cos(a) - W * np.sin(a); e = en * np.where(t < dolgun, kok + (1 - kok) * np.sin(np.clip(t / dolgun, 0, 1) * math.pi / 2), 1 - np.clip((t - dolgun) / (1 - dolgun), 0, 1) ** sivri)
    kes = {3: [(-1, 0, 0), (0, 1, .5), (1, 0, 1)], 4: [(-1, 0, 0), (0, 1, .5), (1, 0, 1), (0, -alt, .5)], 5: [(-1, 0, 0), (-.45, .9, .275), (.45, .9, .725), (1, 0, 1), (0, -alt, .5)]}[kesit]; V = []; F = []; UV = []; c = len(kes)
    for i in range(n - 1):
        for x, y, _ in kes: V.append(P[i] + W[i] * x * e[i] + H_[i] * y * e[i] * kalin)
    uc = len(V); V.append(P[-1])
    for i in range(n - 1):
        for j in range(c):
            j2 = (j + 1) % c; u0, u1 = kes[j][2], kes[j2][2]; a_, b_ = i * c + j, i * c + j2
            if i == n - 2: F.append((a_, b_, uc)); UV.append([(u0, t[i]), (u1, t[i]), ((u0 + u1) / 2, 1.0)])
            else: F.append((a_, b_, b_ + c, a_ + c)); UV.append([(u0, t[i]), (u1, t[i]), (u1, t[i + 1]), (u0, t[i + 1])])
    F.append(tuple(range(c))[::-1]); UV.append([(kes[j][2], .0) for j in range(c)][::-1]); return V, F, UV, k
def tutamlar(ad, liste, serit):
    """tutam listesinden tek nesne; UV'ler şerit bloğunun 0..1 uzayında 'elle' katmanına yazılır"""
    V, F, U, b = [], [], [], 0
    for v, f, uv, k in liste: V += list(v); F += [tuple(i + b for i in q) for q in f]; U += [serit.uv(k, *c) for q in uv for c in q]; b += len(v)
    o = sahne.ag(ad, V, F); l = o.data.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.array(U, 'f').ravel()); bm = bmesh.new(); bm.from_mesh(o.data); sil = [f for f in bm.faces if f.calc_area() < 1e-10]; bmesh.ops.delete(bm, geom=sil, context='FACES'); bm.normal_update(); bm.to_mesh(o.data); bm.free(); return yonu_duzelt(o)
def yonu_duzelt(o): """yüz yönleri dışa baksın (kapalı parçalar)"""; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o

def tutamlar_kok(ad, liste, serit, kokler, pay=.0):
    """tutamlar + 'kok' özniteliği: köşenin kemik ağırlığı kökün altındaki gövdeden okunur (tutam bükülmeden, köküyle birlikte döner). pay: uca doğru kendi yerine kayma"""
    o = tutamlar(ad, liste, serit); q = []
    for (v, f, uv, k), c in zip(liste, kokler): v = np.asarray(v, float); t = np.linalg.norm(v - c, axis=1); t = (t / t.max())[:, None] * pay; q.append(c * (1 - t) + v * t)
    return oznitelik(o, 'kok', np.concatenate(q))
def hizli_ag(ad, V, F):
    """dizi köşe/dörtgenlerden ağ (büyük kürk için from_pydata'dan çok hızlı)"""
    V = np.asarray(V, 'f'); F = np.asarray(F, 'i'); me = bpy.data.meshes.new(ad); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F)) * F.shape[1]); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True); o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); return o
def ornekle(o, adet, olasi=None, tohum=1):
    """yüzeyde rastgele nokta ve normal; olasi(P) -> 0..1 sıklık"""
    R = np.random.default_rng(tohum); uygula_mod(o); me = o.data; me.calc_loop_triangles(); V = yaz_ag(o); T = np.empty(len(me.loop_triangles) * 3, 'i'); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1); n = n / (ar[:, None] + 1e-12); w = ar * (np.clip(olasi((a + b + c) / 3), 0, None) if olasi else 1); i = R.choice(len(T), adet, p=w / w.sum()); u, v = R.random((2, adet)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; return a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None], n[i], R
def kurk(ad, o, adet, yon, boy, en, kalk=.20, olasi=None, sac=.30, tohum=1, seg=5, boyf=None, yassi=.42, sac2=0.0):
    """yüksek ayrıntılı kürk (pişirmek için): her tutam 4 kenarlı yassı mızrak. yon(P) -> akış yönü. Öznitelikler: uc 0 kök..1 uç, rast tutam başına, en -1..1 enine, kok konumu"""
    P, N, R = ornekle(o, adet, olasi, tohum); D = yon(P) + R.normal(size=P.shape) * sac * .5; D -= N * (D * N).sum(1, keepdims=True); D = birim(D); B = R.uniform(*boy, adet) * (boyf(P) if boyf else 1); E = R.uniform(*en, adet) * np.clip(B / np.mean(boy), .45, 1.25); t = np.linspace(0, 1, seg); eg = R.normal(size=adet) * sac2; W = np.cross(D, N); C = P[:, None] - N[:, None] * .004 + D[:, None] * (B[:, None] * t)[..., None] + N[:, None] * (B[:, None] * kalk * (1.15 * t - .55 * t * t))[..., None] + W[:, None] * (B[:, None] * eg[:, None] * t * t)[..., None]
    gen = np.where(t < .35, .80 + .20 * np.sin(np.clip(t / .35, 0, 1) * math.pi / 2), 1 - np.clip((t - .35) / .65, 0, 1) ** 1.5 * .95); hx_, hy_ = np.array([-1, 0, 1, 0.]), np.array([0, 1, 0, -.6]) * yassi; g_ = (E[:, None] * gen)[:, :, None]; V = C[:, :, None] + W[:, None, None] * (g_ * hx_)[..., None] + N[:, None, None] * (g_ * hy_)[..., None]; n, r = adet, seg
    ix = np.arange(n * r * 4).reshape(n, r, 4); F = np.stack([ix[:, :-1], np.roll(ix, -1, 2)[:, :-1], np.roll(ix, -1, 2)[:, 1:], ix[:, 1:]], -1).reshape(-1, 4); q = hizli_ag(ad, V.reshape(-1, 3), F); oznitelik(q, 'uc', np.repeat(np.tile(t, n), 4)); oznitelik(q, 'rast', np.repeat(R.random(n), r * 4)); oznitelik(q, 'en', np.tile(hx_, n * r)); oznitelik(q, 'kok', np.repeat(P, r * 4, 0)); return q
def saran(bvh, A, B, pay, nu=48, nv=24, t0=0.0, t1=1.0, on=(0, -1, 0), yum=(1.0, 1.5), uzak=.6, rmax=None, ofs=None):
    """gövdeyi saran boru: f(u, v). A-B ekseninden dışa ışın atıp yüzeyi bulur, pay kadar dışına oturur. u=0 'on' yönünde. ofs(u, v) -> ek yarıçap; t0, t1 sayı ya da f(u)"""
    from scipy.ndimage import gaussian_filter; from scipy.interpolate import RegularGridInterpolator as RG
    A, B = np.asarray(A, float), np.asarray(B, float); d = birim(B - A); e1 = np.asarray(on, float); e1 = birim(e1 - d * (e1 @ d)); e2 = np.cross(d, e1); U = np.linspace(0, 1, nu + 1); W = np.linspace(-.1, 1.1, nv); T0 = t0 if callable(t0) else (lambda u: np.full_like(np.asarray(u, float), t0)); T1 = t1 if callable(t1) else (lambda u: np.full_like(np.asarray(u, float), t1)); lo, hi = min(np.min(T0(U)), np.min(T1(U))), max(np.max(T0(U)), np.max(T1(U))); q = np.linspace(lo, hi, nv); r = np.zeros((nv, nu))
    for j in range(nv):
        c = A + (B - A) * q[j]
        for i in range(nu): a = U[i] * 2 * math.pi; e = e1 * math.cos(a) + e2 * math.sin(a); h = bvh.ray_cast(Vector(c), Vector(e), uzak); r[j, i] = h[3] if h[0] else np.nan
    m = np.nanmedian(r); r = np.where(np.isnan(r), m, r); r = np.minimum(r, rmax) if rmax else r; r = gaussian_filter(r, (yum[0], yum[1]), mode=('nearest', 'wrap')); G = RG((q, U), np.concatenate([r, r[:, :1]], 1), bounds_error=False, fill_value=None)
    def f(u, v): u, v = np.asarray(u, float), np.asarray(v, float); t = T0(u) + (T1(u) - T0(u)) * v; R_ = G(np.stack([t, np.mod(u, 1.0) + (u >= 1) * 1.0], -1)) + pay + (ofs(u, v) if ofs else 0); a = u * 2 * math.pi; return A + (B - A) * t[..., None] + (e1 * np.cos(a)[..., None] + e2 * np.sin(a)[..., None]) * R_[..., None]
    f.dis = lambda P: (P - A) - ((P - A) @ d)[:, None] * d; return f
def loft(ad, kes_, ny, na, sekil=None, kapak=True):
    """kesitlerden organik biçim: kes_ = [(y, üst z, en geniş z, alt z, yarı en, köşelilik)...]; dolanım alt ortadan başlar. ny, na sayı ya da liste. sekil(P) -> P heykel düzeltmesi"""
    from scipy.interpolate import PchipInterpolator as PI_; K_ = np.array(kes_, float); s_ = np.linspace(0, 1, len(K_)); f = PI_(s_, K_); S = np.linspace(0, 1, ny) if np.isscalar(ny) else np.asarray(ny, float); th = np.linspace(-90, 270, na, endpoint=False) if np.isscalar(na) else np.asarray(na, float); th = np.radians(th); V = []
    for s in S: y, zt, zw, zb, w, e = f(s); c, d = np.cos(th), np.sin(th); x = w * np.sign(c) * np.abs(c) ** e; z = np.where(d > 0, zw + (zt - zw) * np.abs(d) ** e, zw - (zw - zb) * np.abs(d) ** e); V.append(np.stack([x, np.full_like(x, y), z], 1))
    V = np.concatenate(V); V = sekil(V) if sekil else V; n = len(th); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(S) - 1) for i in range(n)]
    if kapak: F += [tuple(range(n))[::-1], tuple(range((len(S) - 1) * n, len(S) * n))]
    return yonu_duzelt(sahne.ag(ad, V, F))
# ---------------- iki yüzlü kumaş yüzeyi (düşük ve yüksek aynı formülden) ----------------
def cift_yuz(ad, f, nu, nv, kalinlik, us=None, vs=None, kenar_kapali=True, ic=1.0, dis=None):
    """f(u, v) -> nokta (dizi alabilir). Dış yüz + iç yüz, kenarda birleşir. Dış yüz = f'nin du x dv yönü.
    UV: metre ölçüsünde iki ada. Dönen nesnede 'yuz' özniteliği: 1 dış, 0 iç; 'pu','pv' parametreler; malzeme 0 dış, 1 iç"""
    if dis is not None: # dis(P) -> dışa bakan yön: ters dönmüşse u'yu çevir (dış yüz hep malzeme 0 olsun)
        q = np.array([[.3, .5, .7, .4, .6], [.3, .5, .7, .7, .3]]); a = np.asarray(f(q[0], q[1])); n = np.cross(np.asarray(f(q[0] + .01, q[1])) - a, np.asarray(f(q[0], q[1] + .01)) - a)
        if (n * np.asarray(dis(a))).sum() < 0: f0 = f; f = lambda u, v: f0(1 - np.asarray(u, float), v)
    U = np.linspace(0, 1, nu) if us is None else np.asarray(us, float); W = np.linspace(0, 1, nv) if vs is None else np.asarray(vs, float); nu, nv = len(U), len(W); uu, vv = np.meshgrid(U, W); P = np.asarray(f(uu.ravel(), vv.ravel()), float).reshape(nv, nu, 3); e = 1e-3; Pu = np.asarray(f(np.clip(uu + e, 0, 1).ravel(), vv.ravel())).reshape(nv, nu, 3) - np.asarray(f(np.clip(uu - e, 0, 1).ravel(), vv.ravel())).reshape(nv, nu, 3); Pv = np.asarray(f(uu.ravel(), np.clip(vv + e, 0, 1).ravel())).reshape(nv, nu, 3) - np.asarray(f(uu.ravel(), np.clip(vv - e, 0, 1).ravel())).reshape(nv, nu, 3)
    N = birim(np.cross(Pu, Pv)); k = kalinlik / 2 * np.ones((nv, nu))
    if kenar_kapali: k[0] = k[-1] = 0; k[:, 0] = k[:, -1] = 0
    A, B = P + N * k[..., None], P - N * k[..., None]; V = np.concatenate([A.reshape(-1, 3), B.reshape(-1, 3)]); n = nu * nv; F, M = [], []
    gx = np.concatenate([np.zeros((nv, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); gx -= gx[:, -1:] / 2; gy = np.concatenate([np.zeros((1, nu)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)], 0); gy = gy.mean(1, keepdims=True) * .35 + gy * .65; UV = []
    for j in range(nv - 1):
        for i in range(nu - 1):
            a, b, c, d = j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i; F.append((a, b, c, d)); M.append(0); UV += [(gx.flat[q], gy.flat[q]) for q in (a, b, c, d)]
    ofs = abs(gx).max() * 2 + .05
    for j in range(nv - 1):
        for i in range(nu - 1):
            a, b, c, d = j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i; F.append((a + n, d + n, c + n, b + n)); M.append(1); UV += [(ofs - gx.flat[q] * ic, gy.flat[q] * ic) for q in (a, d, c, b)]
    o = sahne.ag(ad, V, F); o.data.materials.append(None); o.data.materials.append(None); o.data.polygons.foreach_set('material_index', M); l = o.data.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.array(UV, 'f').ravel()); oznitelik(o, 'pu', np.tile(uu.ravel(), 2)); oznitelik(o, 'pv', np.tile(vv.ravel(), 2)); return o
def boya2(o, dis, ic):
    """çift yüzlü nesneyi boya: dış malzeme, iç malzeme (Blender materials.clear() yüz indislerini sıfırlar)"""
    n = len(o.data.polygons); o.data.materials.clear(); o.data.materials.append(dis); o.data.materials.append(ic); o.data.polygons.foreach_set('material_index', np.repeat([0, 1], n // 2)); o.data.update(); return o
def ayikla_ic(o):
    """çift yüzlü nesnenin iç yüzünü at (arkası hiç görünmeyen parçalar)"""
    n = len(o.data.polygons); bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in range(n // 2, n)], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def agac_cok(objs):
    """birkaç nesnenin ortak BVH'si"""
    VV, FF, b = [], [], 0
    for o in objs: uygula_mod(o); V = yaz_ag(o); VV.append(V); FF += [tuple(i + b for i in p.vertices) for p in o.data.polygons]; b += len(V)
    return BVHTree.FromPolygons([Vector(v) for v in np.concatenate(VV)], FF)
def serit_mal(s):
    """önizleme için şerit bloğunu gösteren malzeme"""
    im = bpy.data.images.new('srt', s.w, s.h, float_buffer=True); px = np.ones((s.h, s.w, 4), 'f'); px[..., :3] = s.blok['renk']; im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(px.ravel()); mt = bpy.data.materials.new('srt'); mt.use_nodes = True; t = mt.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; mt.node_tree.links.new(t.outputs[0], mt.node_tree.nodes['Principled BSDF'].inputs['Base Color']); mt.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .5; return mt
def ayir(o, aci=50):
    """keskin kenarlarda köşeleri ayır (pişirme ve oyun aynı normali görsün)"""
    uygula_mod(o); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.split_edges(bm, edges=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > math.radians(aci)]); bm.to_mesh(o.data); bm.free(); return o

def cift(ad, f, us, vs, kalinlik, ince=(160, 80), ic=1.0, dis=None, solma=.10, kapali=False, ust=False, tek=False):
    """aynı formülden (yüksek, düşük) çifti. Yüksek ağın KENARI düşük ağın çokgen kenarını izler (altın şerit tam kenara oturur, ışın boşa gitmez); ayrıntı içeride.
    'kenar' özniteliği: yan ve alt kenara (ust=True ise üste de) metre uzaklık. kapali: u çevrimi kapalı (yan kenar yok). tek: düşükte iç yüz yok"""
    from scipy.interpolate import RegularGridInterpolator as RG; from scipy.spatial import cKDTree
    if dis is not None:
        q = np.array([[.3, .5, .7, .4, .6], [.3, .5, .7, .7, .3]]); a = np.asarray(f(q[0], q[1])); n = np.cross(np.asarray(f(q[0] + .01, q[1])) - a, np.asarray(f(q[0], q[1] + .01)) - a)
        if (n * np.asarray(dis(a))).sum() < 0: f0 = f; f = lambda u, v: f0(1 - np.asarray(u, float), v)
    us, vs = np.asarray(us, float), np.asarray(vs, float); vv, uu = np.meshgrid(vs, us, indexing='ij'); G = RG((vs, us), np.asarray(f(uu.ravel(), vv.ravel())).reshape(len(vs), len(us), 3)); B = lambda u, v: G(np.stack([np.clip(v, 0, 1), np.clip(u, 0, 1)], -1))
    def F(u, v): u, v = np.clip(np.asarray(u, float), 0, 1), np.clip(np.asarray(v, float), 0, 1); w = ss(0, solma, 1 - v) * ss(0, solma, v) * (1 if kapali else ss(0, solma, u) * ss(0, solma, 1 - u)); b = B(u, v); return b + (np.asarray(f(u, v)) - b) * w[..., None]
    nu, nv = ince; U = np.unique(np.concatenate([np.linspace(0, 1, nu), us])); W = np.unique(np.concatenate([np.linspace(0, 1, nv), vs])); hi = cift_yuz(ad, F, 0, 0, kalinlik, us=U, vs=W); lo = cift_yuz(ad + '_d', f, 0, 0, kalinlik, us=us, vs=vs, ic=ic); t = np.linspace(0, 1, 500); q = [B(t, t * 0 + 1)] + ([] if kapali else [B(t * 0, t), B(t * 0 + 1, t)]) + ([B(t, t * 0)] if ust or kapali else []); oznitelik(hi, 'kenar', cKDTree(np.concatenate(q)).query(yaz_ag(hi))[0]); return hi, (ayikla_ic(lo) if tek else lo)
def oturt(V, bvh, pay):
    """giysi.oturt'un nokta başına paylı hali: noktaları yüzeyin en az pay[i] dışına it"""
    V = np.array(V, float); pay = np.broadcast_to(pay, len(V))
    for i in range(len(V)):
        q, n, _, d = bvh.find_nearest(Vector(V[i])); s = (Vector(V[i]) - q).dot(n) if q is not None else 9
        if s < pay[i]: V[i] += np.array(n) * (pay[i] - s)
    return V
def kose(f, us, vs, n=60): """parametre noktaları arasındaki kırık çizgi üstünde sık noktalar"""; P = np.asarray(f(np.asarray(us, float), np.asarray(vs, float))); return np.concatenate([P[i] + (P[i + 1] - P[i]) * np.linspace(0, 1, n)[:, None] for i in range(len(P) - 1)])
def uv_duz(o, eksen=1, olcek=1.0):
    """küçük yuvarlak parça: eksen boyunca düz izdüşüm (0 x, 1 y, 2 z); dışa bakan yarım için"""
    V = yaz_ag(o); me = o.data; lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); a, b = [(1, 2), (0, 2), (0, 1)][eksen]; q = V[lv][:, [a, b]] * olcek; l = me.uv_layers.new(name='elle'); l.data.foreach_set('uv', q.astype('f').ravel()); return o
# ---------------- UV: yüzleri az sayıda büyük haritaya böl ----------------
def haritala(o, k, tur=5):
    """VSA kümeleme: yüzleri yönüne göre k bağlı bölgeye ayır -> bölge no dizisi"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); n = len(bm.faces); N = np.array([f.normal[:] for f in bm.faces]); C = np.array([f.calc_center_median()[:] for f in bm.faces]); A = np.array([f.calc_area() for f in bm.faces]) + 1e-12; ko = [[(e.link_faces[0] if e.link_faces[1] is f else e.link_faces[1]).index for e in f.edges if len(e.link_faces) == 2] for f in bm.faces]; bm.free()
    boy = np.ptp(C, axis=0).max(); par = -np.ones(n, int); p = 0 # ayrık parçalar
    for i in range(n):
        if par[i] >= 0: continue
        s = [i]; par[i] = p
        while s:
            q = s.pop()
            for w in ko[q]:
                if par[w] < 0: par[w] = p; s.append(w)
        p += 1
    top = np.bincount(par, A); ky = np.maximum(1, np.round(k * top / top.sum())).astype(int); R = np.random.default_rng(3); toh = []
    for q in range(p): # uzak nokta örneklemesi (yön + yer)
        ix = np.where(par == q)[0]; X = np.concatenate([N[ix], C[ix] / boy * 1.6], 1); s = [int(np.argmax(A[ix]))]; d = np.linalg.norm(X - X[s[0]], axis=1)
        for _ in range(min(ky[q], len(ix)) - 1): j = int(np.argmax(d)); s.append(j); d = np.minimum(d, np.linalg.norm(X - X[j], axis=1))
        toh += [int(ix[j]) for j in s]
    K = len(toh); PN = N[toh].copy(); PC = C[toh].copy()
    for it in range(tur):
        lab = -np.ones(n, int); hp = []; md = lambda f, q: A[f] * (np.sum((N[f] - PN[q]) ** 2) + .55 * np.sum((C[f] - PC[q]) ** 2) / boy ** 2 * 4)
        for q, t in enumerate(toh): lab[t] = q
        for q, t in enumerate(toh):
            for w in ko[t]:
                if lab[w] < 0: heapq.heappush(hp, (md(w, q), w, q))
        while hp:
            e, f, q = heapq.heappop(hp)
            if lab[f] >= 0: continue
            lab[f] = q
            for w in ko[f]:
                if lab[w] < 0: heapq.heappush(hp, (md(w, q), w, q))
        for q in range(K):
            ix = np.where(lab == q)[0]
            if not len(ix): continue
            PN[q] = birim((N[ix] * A[ix, None]).sum(0)); PC[q] = (C[ix] * A[ix, None]).sum(0) / A[ix].sum(); toh[q] = int(ix[np.argmin([md(f, q) / A[f] for f in ix])])
    return lab
def ac(o, lab, olcek=None):
    """bölge sınırlarını dikiş yapıp aç. olcek: {bölge: doku payı}"""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table()
    for e in bm.edges: e.seam = bool(len(e.link_faces) != 2 or lab[e.link_faces[0].index] != lab[e.link_faces[1].index])
    bm.to_mesh(o.data); bm.free(); sec([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', fill_holes=False, correct_aspect=True, margin=0.0); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    if olcek:
        me = o.data; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); k = np.ones(len(me.loops))
        for p in me.polygons: k[p.loop_indices[:]] = olcek.get(int(lab[p.index]), 1.0)
        kay = np.zeros((len(me.loops), 2))
        for i, (q, z) in enumerate(sorted(olcek.items())): # ölçeklenen adalar birbirine binmesin (paketleyici yine yerleştirir)
            m = k == z; kay[m] = [3.0 * (i + 1), 0]
        me.uv_layers[0].data.foreach_set('uv', (uv * k[:, None] + kay).astype('f').ravel())

# ---------------- görünmeyen yüzleri at ----------------
def gizli_sil(o, ortenler, uzak=.35, ofs=.002, isin=26, esik=.0):
    """ortenler (Blender nesneleri) altında kalıp hiçbir yönden görünmeyen yüzleri siler"""
    VV, FF, b = [], [], 0
    for q in ortenler: V = yaz_ag(q); VV.append(V); FF += [tuple(i + b for i in f.vertices) for f in q.data.polygons]; b += len(V)
    t = BVHTree.FromPolygons([Vector(v) for v in np.concatenate(VV)], FF); R = np.random.default_rng(2); D = birim(R.normal(size=(isin, 3))); bm = bmesh.new(); bm.from_mesh(o.data); sil = []
    for f in bm.faces:
        n = np.array(f.normal[:]); gor = 0
        for c in [f.calc_center_median()] + [v.co * .7 + f.calc_center_median() * .3 for v in f.verts]:
            for d in D:
                d = d if d @ n > 0 else -d
                if d @ n < .08: continue
                if t.ray_cast(c + Vector(n) * ofs, Vector(d), uzak)[0] is None: gor += 1; break
            if gor: break
        if not gor: sil.append(f)
    n0 = len(bm.faces); bmesh.ops.delete(bm, geom=sil, context='FACES'); bm.to_mesh(o.data); bm.free(); print(f'  gizli: {o.name} {n0} -> {n0 - len(sil)}'); return o
def ayikla(o, kosul):
    """merkezi koşula uyan yüzleri sil"""
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if kosul(np.array(f.calc_center_median()[:]))], context='FACES'); bm.to_mesh(o.data); bm.free(); return o
def kes(o, nokta, normal, icer=None):
    """düzlemle kes, normal yönünde kalanı at (düz, temiz kenar). icer(merkez): yalnız bu yüzlere uygula"""
    uygula_mod(o); bm = bmesh.new(); bm.from_mesh(o.data); fs = [f for f in bm.faces if icer is None or icer(np.array(f.calc_center_median()[:]))]; ge = list({v for f in fs for v in f.verts}) + list({e for f in fs for e in f.edges}) + fs; bmesh.ops.bisect_plane(bm, geom=ge, plane_co=Vector(nokta), plane_no=Vector(normal), clear_outer=True); bm.to_mesh(o.data); bm.free(); return o
def sabitle(o):
    """nesnenin konum/ölçek/dönmesini ağa işle (elips gibi dönüşümlü nesnelerde ayikla/kes doğru yerde çalışsın)"""
    uygula_mod(o); V = yaz_ag(o); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0); o.scale = (1, 1, 1); o.data.vertices.foreach_set('co', V.astype('f').ravel()); o.data.update(); bpy.context.view_layer.update(); return o
def dusuk(o, tris, ad=None):
    """sadeleştirilmiş kopya"""
    q = kopya(o, ad or o.name + '_low'); uygula_mod(q); d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / ucgen(q)); d.use_collapse_triangulate = True; return uygula_mod(q)
def topla(nesneler, ad):
    for o in nesneler: uygula_mod(o)
    if len(nesneler) > 1: sec(nesneler, nesneler[0]); bpy.ops.object.join()
    nesneler[0].name = ad; return nesneler[0]

# ---------------- kahraman: parça, UV, pişirme, LOD ----------------
class Kahraman(Karakter):
    serit = None; serit_pay = .07; isik_guc = .30; ao_renk = .35
    def ekle(s, ad, high, tris=None, bag='oto', onem=1.0, low=None, kafes=.012, yumusat=1, harita=None, lod=None, bol=None):
        """harita: UV bölge sayısı (None: UV elle verilmiş). lod: {oran: nesne} elle yapılmış LOD'lar"""
        uygula_mod(high); oznitelik(high, 'p', yaz_ag(high)); lw = low if low is not None else dusuk(high, tris, ad + '_low') if tris else kopya(high, ad + '_low'); uygula_mod(lw)
        if lw.data.uv_layers.get('elle') is None:
            while lw.data.uv_layers: lw.data.uv_layers.remove(lw.data.uv_layers[0])
            lw.data.uv_layers.new(name='UV'); el = 0
        else:
            for n in [l.name for l in lw.data.uv_layers if l.name != 'elle']: lw.data.uv_layers.remove(lw.data.uv_layers[n])
            lw.data.uv_layers['elle'].name = 'UV'; el = 1
        lw.data.polygons.foreach_set('use_smooth', [True] * len(lw.data.polygons)); lw['elle'] = el; s.p.append(dict(name=ad, high=high, low=lw, bag=bag, onem=onem, kafes=kafes, yumusat=yumusat, harita=6 if harita is None else harita, lod=lod, serit=False)); print(f'  {ad}: yuksek {ucgen(high)} -> dusuk {ucgen(lw)}'); return lw
    def ekle_serit(s, ad, low, bag='oto', lod=None, yumusat=0, zfn=None): """tutam nesnesi: pişmez, dokusu şerit bloğundan"""; low.data.uv_layers['elle'].name = 'UV'; [setattr(q.data.uv_layers['elle'], 'name', 'UV') for q in (lod or {}).values()]; s.p.append(dict(name=ad, high=None, low=low, bag=bag, onem=1, kafes=0, yumusat=yumusat, harita=0, lod=lod, serit=True, zfn=zfn)); print(f'  {ad}: serit {ucgen(low)}'); return low
    def _uv(s, margin=.0045):
        al = 0; PK = [p for p in s.p if not p['serit']]
        for p in PK:
            o = p['low']
            if not o.get('elle'): h = p['harita'](o) if callable(p['harita']) else haritala(o, p['harita']); ac(o, *(h if isinstance(h, tuple) else (h,)))
            me = o.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); V = yaz_ag(o); Lp = np.array([t.loops[:] for t in me.loop_triangles]); T = np.array([t.vertices[:] for t in me.loop_triangles]); a3 = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum(); e1, e2 = uv[Lp[:, 1]] - uv[Lp[:, 0]], uv[Lp[:, 2]] - uv[Lp[:, 0]]; a2 = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); uv *= math.sqrt(a3 / max(a2, 1e-9)) * p['onem']; me.uv_layers[0].data.foreach_set('uv', uv.ravel()); al += a3 / 2 * p['onem'] ** 2
        secl = [p['low'] for p in PK]
        if s.serit: a = math.sqrt(al * s.serit_pay / (1 - s.serit_pay)); w, h = a * math.sqrt(s.serit.w / s.serit.h), a * math.sqrt(s.serit.h / s.serit.w); bl = sahne.ag('_blok', [(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)], [(0, 1, 2, 3)]); l = bl.data.uv_layers.new(name='UV'); l.data.foreach_set('uv', [0, 0, w, 0, w, h, 0, h]); secl.append(bl)
        sec(secl); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
        if s.serit: # blok nereye kondu: şerit uzayından atlasa doğrusal dönüşüm
            q = np.empty(8, 'f'); bl.data.uv_layers[0].data.foreach_get('uv', q); q = q.reshape(4, 2); s.M = np.stack([q[1] - q[0], q[3] - q[0]], 1); s.M0 = q[0]; bpy.data.objects.remove(bl)
            for p in s.p:
                if p['serit']:
                    for o in [p['low'], *(p['lod'] or {}).values()]: u = np.empty(len(o.data.loops) * 2, 'f'); o.data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2) @ s.M.T + s.M0; o.data.uv_layers[0].data.foreach_set('uv', u.ravel().astype('f'))
        n = sum(1 for p in PK); print(f'  uv: {n} parca, alan {al:.2f} m2')
    def _kanal(s, mats, ch):
        """üst sınıftaki gibi, ışıma gücü bağlı (desenli) olabilir"""
        undo = []
        for m in mats:
            nt = m.node_tree; nw = nt.nodes.new; ln = nt.links.new; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); old = out.inputs['Surface'].links[0].from_socket if out.inputs['Surface'].links else None; e = nw('ShaderNodeEmission'); extra = [e]
            def bag(sok, hedef):
                if sok.links: ln(sok.links[0].from_socket, hedef)
                else: v = sok.default_value; hedef.default_value = v if not hasattr(hedef.default_value, '__len__') else (tuple(v) if hasattr(v, '__len__') else (v, v, v, 1))
            if ch == 'renk': bag(b.inputs['Base Color'], e.inputs[0])
            else: c = nw('ShaderNodeCombineColor'); extra.append(c); bag(b.inputs['Roughness'], c.inputs[0]); bag(b.inputs['Metallic'], c.inputs[1]); bag(b.inputs['Emission Strength'], c.inputs[2]); ln(c.outputs[0], e.inputs[0])
            ln(e.outputs[0], out.inputs['Surface']); undo.append((nt, out, old, extra))
        return undo
    def _bake(s, lo, img, typ, samples, margin, kaynak=None, kafes=None, **kw):
        tt = [p['low'] for p in s.hep if p['serit']] if typ == 'AO' and not kaynak else [] # tutamlar da gölge düşürsün
        for o in tt: o.hide_render = False
        r = super()._bake(lo, img, typ, samples, margin, kaynak, kafes, **kw)
        for o in tt: o.hide_render = True
        return r
    def pisir(s, size=1024, ss_=2, ao=24, ao_uz=.35, ao_taban=.45, norm_guc=1.0):
        """üst sınıfın pişirmesi + boyanmış ışık (yukarı bakan yüzler açık, dipler koyu) + şerit bloğu"""
        hep = s.hep = s.p; s._uv(); s.p = [p for p in hep if not p['serit']]; uv_, s._uv = s._uv, lambda *a, **k: None
        try: R = super().pisir(size, ss_, ao, ao_uz, ao_taban, norm_guc)
        finally: s._uv = uv_; s.p = hep
        s._sonra(R, size, norm_guc); return R
    def _yon_harita(s, size):
        """her dokunun bağlama duruşundaki normali (z bileşeni) — üçgenleri elle tarar"""
        Z = np.zeros((size, size), 'f'); D = np.zeros((size, size), bool)
        for p in s.p:
            if p['serit']: continue
            o = p['low']; me = o.data; me.calc_loop_triangles(); cn = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)[:, 2]; uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2) * size
            for t in me.loop_triangles:
                l = list(t.loops); q = uv[l]; x0, y0 = np.floor(q.min(0) - 2).astype(int); x1, y1 = np.ceil(q.max(0) + 2).astype(int); x0, y0, x1, y1 = max(0, x0), max(0, y0), min(size, x1), min(size, y1); a, b, c = q; d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
                X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); w1 = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d; w2 = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d; w0 = 1 - w1 - w2; pay = 2.0 * np.sqrt(((q - np.roll(q, -1, 0)) ** 2).sum(1).max()) / abs(d); ok = np.minimum(np.minimum(w0, w1), w2) > -pay; ic = np.minimum(np.minimum(w0, w1), w2) >= 0; yz = ok & (~D[y0:y1, x0:x1] | ic); v = w0 * cn[l[0]] + w1 * cn[l[1]] + w2 * cn[l[2]]; Z[y0:y1, x0:x1][yz] = v[yz]; D[y0:y1, x0:x1] |= ic
        return np.clip(Z[::-1], -1, 1)
    def _sonra(s, R, size, norm_guc):
        from PIL import Image; r, ek, pr, nr = R['renk'].copy(), R['uclu'], R['uclu'][..., 0].copy(), .5 + (R['normal'] - .5) * norm_guc; ao = R['ao'].mean(-1).copy(); em = ek[..., 2]; nz = s._yon_harita(size); k = (1 + s.isik_guc * nz) * (1 - s.ao_renk + s.ao_renk * np.clip(ao * 1.25, 0, 1)); r = r * np.where(em > .05, 1, k)[..., None]; me, em = ek[..., 1].copy(), em.copy(); nr = nr[..., :2].copy()
        if s.serit: # blok: atlas pikseli -> şerit koordinatı
            q = np.array([s.M0, s.M0 + s.M[:, 0], s.M0 + s.M[:, 1], s.M0 + s.M.sum(1)]) * size; x0, y0 = np.floor(q.min(0) - 3).astype(int); x1, y1 = np.ceil(q.max(0) + 3).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, size), min(y1, size); X, Y = np.meshgrid((np.arange(x0, x1) + .5) / size, (np.arange(y0, y1) + .5) / size); st = np.linalg.solve(s.M, np.stack([X.ravel(), Y.ravel()]) - s.M0[:, None]); bl = s.serit.blok; H, W = bl['ao'].shape; from scipy.ndimage import map_coordinates as mc; ce = [np.clip(st[1], 0, 1) * H - .5, np.clip(st[0], 0, 1) * W - .5]; oku = lambda a: mc(a, ce, order=1, mode='nearest').reshape(X.shape); S = np.s_[size - y1:size - y0, x0:x1]; yz = lambda A, a: A.__setitem__(S, oku(a)[::-1])
            for c in range(3): yz(r[..., c], bl['renk'][..., c])
            yz(pr, bl['puruz']); yz(ao, bl['ao']); yz(em, bl['isima']); yz(me, bl['metal']); Mb = s.M / np.linalg.norm(s.M, axis=0); nx, ny = oku(bl['nor'][..., 0]), oku(bl['nor'][..., 1]); nr[S] = np.stack([.5 + .5 * (Mb[0, 0] * nx + Mb[0, 1] * ny), .5 + .5 * (Mb[1, 0] * nx + Mb[1, 1] * ny)], -1)[::-1]
        srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.power(np.maximum(c, 1e-6), 1 / 2.4) - .055); sv = lambda a, n: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{s.out}/{s.name}_{n}.png'); s.son = dict(renk=r, normal=nr, puruz=pr, ao=ao, metal=me, isima=em); sv(srgb(np.clip(r, 0, 1)), 'renk'); sv(np.stack([nr[..., 0], nr[..., 1], pr], -1), 'normal'); sv(np.stack([ao, me, em], -1), 'ek')
    def _topla(s, objs, decim=None):
        """üst sınıfla aynı biçim; elle yapılmış LOD'ları kullanır, düz (keskin) kenarları korur"""
        P, N, U, I, W, X = [], [], [], [], [], []; base = 0
        for p in objs:
            o = p['low']; gec = False
            if decim:
                if p['lod'] and decim in p['lod']: o = p['lod'][decim]
                elif ucgen(o) > 40: o = kopya(o, 'lod'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = decim; d.use_collapse_triangulate = True; uygula_mod(o); gec = True
            if o is None or not len(o.data.polygons): continue
            me = o.data; me.calc_loop_triangles(); V = rig.g(yaz_ag(o)); q = dict(p); q['low'] = o; A = s._agirlik(q, V); ii, ww = rig.ilk4(A); Lp = np.array([t.loops[:] for t in me.loop_triangles]).ravel(); lv = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', lv); cn = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', cn); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv)
            nn = rig.g(cn.reshape(-1, 3))[Lp]; uu = uv.reshape(-1, 2)[Lp]; vv = lv[Lp]; key = np.concatenate([vv[:, None], np.round(nn * 60), np.round(uu * 8192)], 1).astype('i4'); _, f, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); P.append(V[vv[f]]); N.append(nn[f]); U.append(uu[f]); I.append(ii[vv[f]]); W.append(ww[vv[f]]); X.append(inv + base); base += len(f)
            if gec: bpy.data.objects.remove(o)
        return [np.concatenate(a) for a in (P, N, U, I, W, X)]
    def _agirlik(s, p, V):
        o = p['low']; q = o.data.attributes.get('kok')
        if q is None or p['bag'] != 'oto': return super()._agirlik(p, V)
        a = np.empty(len(o.data.vertices) * 3, 'f'); q.data.foreach_get('vector', a); A = super()._agirlik(dict(p, yumusat=0), rig.g(a.reshape(-1, 3))); A = np.pad(A, ((0, 0), (0, len(s.isk.names) - A.shape[1]))); z = o.data.attributes.get('zt')
        if z is not None and p.get('zfn'): t = np.empty(len(o.data.vertices), 'f'); z.data.foreach_get('value', t); A = A * (1 - t[:, None]) + p['zfn'](V) * t[:, None]  # uçlar yaylı zinciri izler
        return A
    def yaz(s, lods=(1.0, .42, .15), ek=None, kucult=1.0):
        """üst sınıfın yazması; kucult: modeli oyundaki büyütme çarpanına göre küçültür (iskelet, zincir, köşeler)"""
        J_ = super().yaz(lods, ek)
        if kucult != 1.0:
            for k in J_['kemik']: k['j'] = [round(x * kucult, 5) for x in k['j']]
            for z in J_['zincir']: z['son'] = [round(x * kucult, 5) for x in z['son']]; z['r'] = round(z['r'] * kucult, 4)
            for l in J_['lod']: l['min'] = [x * kucult for x in l['min']]; l['olcek'] *= kucult
            json.dump(J_, open(f'{s.out}/{s.name}.json', 'w'))
        return J_
    def ozet(s): t = {p['name']: ucgen(p['low']) for p in s.p}; print('  ucgen:', t, 'toplam', sum(t.values())); return t
def zincir_agirlik(isk, cs, ust, bol, sar=False, gecis=.85):
    """yaylı zincire deri ağırlığı. cs: [(yer, [kemik adları])], ust: bağlandığı kemik ya da {kemik: w}; bol(V_blender) -> (yer dizisi, v 0..1). sar: yer açı (dolanır)"""
    B = len(isk.names); an = np.array([c[0] for c in cs]); n = len(cs[0][1]); ID = np.array([[isk.id(k) for k in c[1]] for c in cs]); UW = ust if isinstance(ust, dict) else {ust: 1.0}
    def f(Vg):
        a, v = bol(rig.bl(Vg)); m = len(Vg); A = np.zeros((m, B)); d = a[:, None] - an[None]; d = np.abs((d + math.pi) % (2 * math.pi) - math.pi) if sar else np.abs(d)
        if not sar: # sıralı zincirler arasında doğrusal karışım: gerilince kanat zarı gibi durur
            o = np.argsort(an); xs = an[o]; w = np.zeros((m, len(cs))); j = np.clip(np.searchsorted(xs, a) - 1, 0, len(xs) - 2); t = np.clip((a - xs[j]) / (xs[j + 1] - xs[j]), 0, 1); w[np.arange(m), o[j]] = 1 - t; w[np.arange(m), o[j + 1]] = t
        else: w = 1 / (d + .02) ** 2.2; w /= w.sum(1, keepdims=True); s2 = np.sort(w, 1)[:, -2][:, None]; w = np.where(w >= s2, w, 0); w /= w.sum(1, keepdims=True)
        s = np.clip(v, 0, 1) * n
        for q in range(len(cs)):
            u = np.where(s < .5, 1 - s * 2 * gecis, np.where(s < 1.0, (1 - gecis) * (1 - (s - .5) * 2), 0)); u = np.clip(u, 0, 1)
            for k, x in UW.items(): A[:, isk.id(k)] += w[:, q] * u * x
            k0 = np.clip((s - .5).astype(int), 0, n - 1); fr = np.clip(s - .5 - k0, 0, 1); fr = np.where(s < .5, 0, fr); k1 = np.minimum(k0 + 1, n - 1); r = w[:, q] * (1 - u); np.add.at(A, (np.arange(m), ID[q][k0]), r * (1 - fr)); np.add.at(A, (np.arange(m), ID[q][k1]), r * fr)
        return A
    return f
