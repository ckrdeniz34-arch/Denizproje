"""Karayel: kurtların önderi. Kara kürk, kalçaya inen rüzgârlı yele, omuzlarında altı dikili taş, göğsünde üç yarık, avcı kemerinde sönük fener. Boy 1.0 ölçekte; oyun x1.75 çizer.
Çalıştır: bl/bin/python karakter/karayel.py [hizli ad|bak ad|taslak|pisir|ag]"""
import sys, time, math; sys.path.insert(0, 'bl_lib'); T0 = time.time(); KIP = sys.argv[1] if len(sys.argv) > 1 else 'hizli'
import sahne, bpy, bmesh, numpy as np, giysi as g, kurt, rig; from kurt import ss; from mathutils import Vector, noise; from mathutils.bvhtree import BVHTree; from pisir import uygula_mod, yaz_ag, kopya, ucgen; from scipy.spatial import cKDTree; from scipy.interpolate import make_interp_spline as mis
PI = math.pi; L = lambda a, b, t: a + (b - a) * t; bir = lambda v: np.asarray(v, float) / (np.linalg.norm(v) + 1e-12); HI = KIP != 'hizli'; R = np.random.default_rng(5); RT = np.random.default_rng(55); P = []
sahne.temiz()
g_tutamlar = g.tutamlar
def _disa(*a, **k): o = g_tutamlar(*a, **k); o.data.flip_normals(); return o  # kitaplıktaki g.tutam yüzleri içe dönük: hepsini dışa çevir
g.tutamlar = _disa
def ekle(ad, o, tris=None, bag='oto', onem=1.0, kafes=.012, low=None, yum=1): P.append((ad, o, tris, bag, onem, kafes, low, yum)); return o
k = kurt.Kurtadam(boy=1.88, kas=1, kilo=.55, omuz=.7, kol=.5, el=.6, height=.95, boylar=dict(clavicle=1.55, upperarm=1.20, lowerarm=1.28, hand=1.22, thigh=.95, calf=.88), kallar=dict(spine_03=1.50, spine_02=1.28, spine_01=1.10, pelvis=1.08, clavicle=1.45, upperarm=1.62, lowerarm=1.72, hand=1.40, neck=2.2, thigh=1.42, calf=1.25, foot=1.25, ball=1.25), kay=dict(neck=(0, -.05, .09), head=(0, -.05, .07)))
isk, J, V = k.isk, k.J, k.V; NB = 64  # ağırlık dizileri en çok kemik sayısında tutulur, yazarken kırpılır
# ---------- malzeme ----------
kk = dict(puruz=.76, olcek=14, kirli=.65); kurK = g.mal('kurK', '#18191d', '#212329', uc='#393e4a', **kk); kurB = g.mal('kurB', '#22242b', '#2d3039', uc='#525866', **kk); yeleM = g.mal('yeleM', '#434d60', '#566279', uc='#c3ccd9', puruz=.76, olcek=14, kirli=.35); bozM = g.mal('bozM', '#6a7280', '#828a97', uc='#b4bcc7', **kk); derK = g.mal('derK', '#16171b', '#1d1f25', **kk)
koyu = g.mal('koyu', '#191a20', puruz=.28, kirli=0); pn = g.mal('pn', '#d3cabb', '#968b79', .38, olcek=50, kirli=.6); dis = g.mal('dis', '#e6dcc4', '#cdbf98', .30, kirli=.4); goz = g.mal('goz', '#48dcff', isima=('#48dcff', .42), kirli=0); run = g.mal('run', '#4fdcff', isima=('#4fdcff', .30), kirli=0); kor = g.mal('kor', '#7ceeff', isima=('#7ceeff', .36), kirli=0)
tas = g.mal('tas', '#b1afa6', '#918f88', .84, kabart=.0007, olcek=9, kabart_olcek=45, kirli=1.3); deri = g.mal('deri', '#5c4433', '#70533d', .56, kabart=.0012, olcek=12, kabart_olcek=80, kirli=1.1); deriK = g.mal('deriK', '#4a3a2e', '#5a4736', .7, kabart=.0012, olcek=10, kabart_olcek=90, kirli=1.0); demir = g.mal('demir', '#565c66', '#7a818c', .42, metal=.85, kabart=.0008, olcek=26, kabart_olcek=70, kirli=1.3); is_ = g.mal('is_', '#4a4438', '#5e5644', .3, olcek=20, kirli=.8)
dil = g.mal('dil', '#7a2a38', '#93394a', .35, olcek=40, kirli=.5)
hexl = lambda h: (*[((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 if int(h[i:i + 2], 16) > 10 else int(h[i:i + 2], 16) / 255 / 12.92 for i in (1, 3, 5)], 1)
def nitelik(o, ad, deger): a = o.data.attributes.new(ad, 'FLOAT', 'POINT'); a.data.foreach_set('value', np.asarray(deger, 'f')); return o
def kat(mt, nit, renk, guc=1.0):
    """malzemenin rengine köşe niteliği kadar (0..1) başka renk kat"""
    nt = mt.node_tree; bs = nt.nodes['Principled BSDF']; src = bs.inputs['Base Color'].links[0].from_socket; N, K = nt.nodes.new, nt.links.new; at = N('ShaderNodeAttribute'); at.attribute_name = nit; mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; mu.inputs[1].default_value = guc; K(at.outputs['Fac'], mu.inputs[0]); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; K(mu.outputs[0], x.inputs[0]); K(src, x.inputs[6]); x.inputs[7].default_value = hexl(renk); K(x.outputs[2], bs.inputs['Base Color']); return mt
# ---------- gövde ----------
go = k.govde_ag(.006); low = k.indir(go, 2080, .012, 'govde_d'); GB = g.agac(kopya(go, 'gb')); bpy.data.objects.remove(bpy.data.objects['gb']); gz = lambda o, d: (lambda r: (np.array(r[0]), np.array(r[1])) if r[0] else (None, None))(GB.ray_cast(Vector(o), Vector(d)))
def onden(x, z): return gz((x, -1.2, z), (0, 1, 0))
def arkadan(x, z): # sırt yüzeyi; ıskalarsa içeri doğru ara
    for f in (1, .92, .84, .76, .66, .5, 0):
        p, n = gz((x * f, 1.2, z), (0, -1, 0))
        if p is not None: return p, n
    return np.array([x, .06, z]), np.array([0, 1.0, 0])
# göğüsteki üç yarık (///): gövde yüzeyinde eğri çizgiler
YR = []
for i, (x0, z0, x1, z1) in enumerate(((-.135, 1.360, -.055, 1.545), (-.040, 1.325, .050, 1.560), (.062, 1.330, .150, 1.525))):
    q = []
    for t in np.linspace(0, 1, 13): x, z = L(x0, x1, t) + .010 * math.sin(t * PI), L(z0, z1, t); p, n = onden(x, z); q.append((p, n))
    YR.append(q)
YK = cKDTree(np.array([p for q in YR for p, n in q]))
def yarikuzak(v): return YK.query(v)[0]
el_ = lambda v: 1 - ss(abs(J['hand_l'][0]) - .02, abs(J['hand_l'][0]) + .05, abs(v[:, 0])) * .97; ay = lambda v: .25 + .75 * ss(.03, .12, v[:, 2]); on = lambda v: ss(.0, -.08, v[:, 1]) * ss(.20, .10, abs(v[:, 0])) * ss(1.02, 1.15, v[:, 2]) * ss(1.70, 1.58, v[:, 2])
if HI:
    kr = k.kurk(go, 2100, (.090, .150), (.0150, .0230), 'kr', .25, 5, lambda v: el_(v) * ay(v) * (1 - .9 * on(v)) * ss(.018, .034, yarikuzak(v)), tohum=1, boyf=lambda v: .55 + .45 * ss(.05, .20, v[:, 2])); g.boya(kr, kurK); ka = k.kurk(go, 520, (.080, .125), (.0140, .0205), 'ka', .24, 5, lambda v: (on(v) + .01) * ss(.018, .036, yarikuzak(v)), tohum=2); g.boya(ka, kurB); g.boya(go, derK); ekle('govde', k.birlestir([go, kr, ka], 'govde'), None, low=low, kafes=.050, onem=1.0)
else: ekle('govde', g.boya(go, derK), None, low=low, kafes=.05)
# ---------- kafa: yaşlı, çatık kaşlı kurt; boz burun, sağ kulağı yırtık ----------
H = k.kafa(1.32, 1.06, 6, 1.12, ofs=(0, -.02, .0)); kf = H['kafatasi']; KZ = lambda v: (np.asarray(v) - k.H) / k.kk; EG, PV = math.radians(30), J['head'] + np.array([0, .035, -.01]); BASP = []  # KZ: eğilmemiş baş uzayı
def don(v, a=None): a = EG if a is None else a; q = np.asarray(v, float) - PV; return np.stack([q[..., 0], q[..., 1] * math.cos(a) + q[..., 2] * math.sin(a), -q[..., 1] * math.sin(a) + q[..., 2] * math.cos(a)], -1) + PV
def sabit(o): v = yaz_ag(uygula_mod(o)); o.location, o.rotation_euler, o.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1); bpy.context.view_layer.update(); g.koy(o, v); return o  # elips gibi dönüşümlü nesneleri yerine oturt
def basa(*a, **kw): BASP.append(len(P)); return ekle(*a, **kw)
isk.J[isk.id('jaw')] = rig.g(don(k.H + np.array([0, .012, -.012]) * k.kk))
def cat(V_): # kaşları indir, alnı düzleştir, burun köprüsünü kemiklendir
    v = V_.copy(); q = KZ(v); sx = np.abs(q[:, 0]); w = np.exp(-(((sx - .044) / .022) ** 2 + ((q[:, 1] + .092) / .026) ** 2 + ((q[:, 2] - .098) / .020) ** 2)); v[:, 1] -= w * .016 * k.kk; v[:, 2] -= w * .010 * k.kk; w = np.exp(-((sx / .016) ** 2)) * ss(-.24, -.18, q[:, 1]) * ss(-.09, -.13, q[:, 1]) * ss(.03, .05, q[:, 2]); v[:, 2] += w * .006 * k.kk; return v
g.oynat(kf, cat); klow = k.indir(kf, 900, .004, 'kafa_d'); X = yaz_ag(kf); q = KZ(X); sx = np.abs(q[:, 0])
def cizgiye(a, b): a, b = np.array(a), np.array(b); t = np.clip((q - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(q - a - t[:, None] * (b - a), axis=1)
nitelik(kf, 'boz', ss(-.085, -.17, q[:, 1]) * ss(.092, .055, q[:, 2]) + .8 * ss(.05, .0, q[:, 2]) * ss(.0, -.08, q[:, 1])); nitelik(kf, 'goz', np.exp(-((np.linalg.norm((np.stack([sx, q[:, 1], q[:, 2]], -1) - [.0415, -.104, .072]) * [1, .8, 1.3], axis=1) / .027) ** 2))); nitelik(kf, 'agiz', np.exp(-((q[:, 2] - .002 + .02 * ss(-.14, -.02, q[:, 1])) / .0075) ** 2) * ss(-.02, -.06, q[:, 1])); nitelik(kf, 'iz', np.maximum.reduce([ss(.0070, .0030, cizgiye(a, b)) for a, b in (((-.012, -.212, .071), (.030, -.165, .062)), ((-.004, -.186, .076), (.038, -.138, .070)), ((-.060, -.115, .108), (-.022, -.060, .148)))]))
kurY = g.mal('kurY', '#191a1f', '#24262d', **kk); kat(kurY, 'boz', '#7f8895', .92); kat(kurY, 'agiz', '#1b1c23', .9); kat(kurY, 'iz', '#b39a9c', .9); kat(kurY, 'goz', '#14161c', .95)
if HI:
    kb = k.kurk(kf, 1100, (.032, .058), (.0052, .0080), 'kb', .22, 4, lambda v: ss(-.150, -.08, KZ(v)[:, 1]) * (1 - ss(.02, .0, KZ(v)[:, 2]) * .8), tohum=3, boyf=lambda v: .40 + .80 * ss(-.16, .02, KZ(v)[:, 1])); g.boya(kb, kurK); kc = k.kurk(kf, 620, (.026, .060), (.0050, .0076), 'kc', .22, 4, lambda v: ss(.045, .0, KZ(v)[:, 2]) * ss(-.15, -.07, KZ(v)[:, 1]), tohum=4, boyf=lambda v: .30 + .95 * ss(-.18, .02, KZ(v)[:, 1])); g.boya(kc, bozM); g.boya(kf, kurY); basa('kafa', k.birlestir([kf, kb, kc], 'kafa'), None, 'head', 2.3, .030, klow, 0)
else: basa('kafa', g.boya(kf, kurY), None, 'head', 2.3, .03, klow, 0)
cn = H['cene']; cnd = k.indir(cn, 200, .003, 'cene_d'); g.boya(cn, bozM); dl = g.elips('dil', k.H + np.array([0, -.105, -.018]) * k.kk, (.021 * k.kk, .085 * k.kk, .008 * k.kk), (-7, 0, 0), 14); sabit(dl); g.boya(dl, dil); yy = k.yon; k.yon = lambda v: np.tile([0, .55, -1.0], (len(v), 1)); cs = lambda v: ss(-.018, -.034, KZ(v)[:, 2]) + .25 * ss(-.05, .0, KZ(v)[:, 1])
sak = k.kurk(cn, 8, (.080, .130), (.018, .026), 'sakal', .30, 6, lambda v: ss(-.022, -.040, KZ(v)[:, 2]) * ss(-.27, -.20, KZ(v)[:, 1]), .25, .05, 6, 21); sakd = k.kurk(cn, 8, (.080, .130), (.018, .026), 'sakal_d', .30, 4, lambda v: ss(-.022, -.040, KZ(v)[:, 2]) * ss(-.27, -.20, KZ(v)[:, 1]), .25, .05, 3, 21); g.boya(sak, g.mal('sakM', '#343944', '#454b58', uc='#8b94a2', **kk))
if HI: ck = k.kurk(cn, 420, (.020, .040), (.0045, .0070), 'ck', .20, 4, cs, tohum=22); g.boya(ck, bozM); cn = k.birlestir([cn, ck], 'cene')
k.yon = yy; basa('cene', cn, None, 'jaw', 1.4, .022, cnd, 0); basa('dil', dl, 44, 'jaw', .7, .004); basa('sakal', sak, None, 'jaw', .8, .008, sakd, 0)
DV = yaz_ag(H['dis']); DB = np.zeros((len(DV), NB)); alt_ = np.array(([0, 1] * 7 + [0, 0]) * 2)[np.arange(len(DV)) // 18]; DB[alt_ == 1, isk.id('jaw')] = 1; DB[alt_ == 0, isk.id('head')] = 1; DT = cKDTree(DV)  # diş sırası kurt.kafa'daki gibi: her diş bütünüyle ya üst ya alt çeneye bağlı
def disw(v): return DB[DT.query(don(rig.bl(v), -EG))[1]]
H['dis'].data.flip_normals(); g.boya(H['dis'], dis); basa('dis', H['dis'], 210, disw, 1.0, .004, yum=0)
for i, e in enumerate(H['kulak']):
    if i == 0: g.oynat(e, lambda v: v - np.outer(np.exp(-(((KZ(v)[:, 2] - .200) / .012) ** 2)) * ss(-.085, -.100, KZ(v)[:, 0]) * .022, [-1, 0, .3]))
    g.boya(e, kurK); basa(f'kulak{i}', e, 84, 'head', 1.1, .006)
g.oynat(sabit(H['burun']), lambda v: (v - v.mean(0)) * [1.32, 1.2, 1.35] + v.mean(0) + [0, .004, .001]); g.boya(H['burun'], koyu); basa('burun', H['burun'], 64, 'head', .9, .004)
for i, e in enumerate(H['goz']): g.oynat(sabit(e), lambda v: (v - v.mean(0)) * 1.35 + v.mean(0) + [0, -.007, .0]); g.boya(e, goz); basa(f'goz{i}', e, 40, 'head', 1.0, .003)
for S, t, o in k.pence(boy=.128, kalin=.0135, ayak=False): g.boya(o, pn); ekle(t + 'pence' + S, o, 150, onem=.8, kafes=.005, yum=0)
for S, t, o in k.pence(boy=.062, kalin=.0110, el=False): g.boya(o, pn); ekle(t + 'pence' + S, o, 90, onem=.6, kafes=.005, yum=0)
# ---------- zincirler ----------
def zincir(ad, ust, pts, **kw): isk.zincir_ekle(ad, ust, [rig.g(np.array(p, float)) for p in pts], **kw); return [isk.id(f'{ad}{i}') for i in range(len(pts) - 1)], np.array(pts, float)
RZ = dict(stiff=.0045, damp=.94, grav=.42, wind=4.2); by = arkadan(0, 1.60)[0][1]
Zc = {'o': zincir('yeleo', 'spine_03', [(0, by + .03, 1.62), (0, .215, 1.42), (0, .235, 1.21), (0, .225, 1.00)], yaricap=-.01, **{**RZ, 'stiff': .014, 'wind': 2.6})}
for S, x in (('l', 1), ('r', -1)): Zc[S] = zincir('yele' + S, 'spine_03', [(x * .15, by + .02, 1.62), (x * .20, .19, 1.42), (x * .225, .205, 1.21), (x * .22, .20, 1.01)], yaricap=.01, **{**RZ, 'stiff': .011, 'wind': 3.6})
Zc['t'] = zincir('tepe', 'head', [don(q) for q in ((0, -.09, 1.90), (0, .06, 1.93), (0, .20, 1.86))], yaricap=0, **{**RZ, 'grav': .5, 'stiff': .070, 'wind': 3.0})
# ---------- yele tutamları ----------
def yakin(V0, A0): t = cKDTree(V0); return lambda Vg: A0[t.query(rig.bl(Vg))[1]]
def egri_(kn, n): kn = np.array(kn, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(kn, axis=0), axis=1))]); return mis(d / d[-1], kn, k=min(2, len(kn) - 1))(np.linspace(0, 1, n))
class Yele: # düşük şerit tutamlar + yüksek ayrıntılı kümeler + ağırlık
    def __init__(s, hal): s.hal = hal; s.L, s.H, s.U, s.A = [], [], [], []
    def ekle(s, kn, en, zz, kokk, ton=1.0, yuk=(0, 1, .2)):
        """kn: yol noktaları, zz: [(zincir, pay)], kokk: kökün bağlı olduğu kemik, ton: uçların aklığı"""
        h_, c = s.hal, egri_(kn, s.hal); s.L.append(g.tutam(c, en, .60, 4, .05, .66, 0, yuk)); s_ = np.repeat(np.linspace(0, 1, h_), 4); A = np.zeros((h_ * 4, NB)); W = np.array(s.L[-1][0]); kw = 1 - ss(.04, .34, s_); A[:, isk.id(kokk)] = kw
        for z_, pay in zz:
            ids, pts = Zc[z_]; n = len(ids); d = pts[-1] - pts[0]; q = np.clip((W - pts[0]) @ d / (d @ d), 0, 1) * n
            for i in range(n): A[:, ids[i]] += (1 - kw) * pay * (np.clip(1 - np.abs(q - (i + .5)), 0, 1) + (i == 0) * np.maximum(0, .5 - q) + (i == n - 1) * np.maximum(0, q - n + .5))
        s.A.append(A / np.maximum(A.sum(1, keepdims=True), 1e-9)); m_ = 14 if HI else h_; ch = egri_(kn, m_); tt = np.linspace(0, 1, m_); d = np.gradient(ch, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); w = np.cross(d, yuk); w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-6; h = np.cross(w, d); gen = en * (.66 + .34 * np.sin(np.minimum(1, tt / .35) * PI / 2)) * (1 - np.maximum(0, (tt - .35) / .65) ** 1.6 * .90); u = ss(.10, .74, tt) * ton
        s.H.append(g.tutam(ch, en * .80, .50, 6, .05, .66, 0, yuk)); s.U.append(np.repeat(u * .42, 6))
        if not HI: return
        def tel(f, y, e, kisa, ofs, kn_):
            t2 = tt * kisa; I = lambda a: np.stack([np.interp(t2, tt, a[:, i]) for i in range(3)], 1); gg = np.interp(t2, tt, gen); s.H.append(g.tutam(I(ch) + I(w) * (f * gg * (1 + .25 * tt) + .10 * en * np.sin(tt * RT.uniform(5, 9) + RT.random() * 6) * tt)[:, None] + I(h) * (y * gg)[:, None], e, .8, kn_, .05, .75, RT.normal() * .3)); s.U.append(np.repeat(np.clip(np.interp(t2, tt, u) + ofs * np.minimum(1, tt * 2.5), 0, 1), kn_))
        for j in range(9): f = j / 9 * 2 * PI + RT.normal() * .10; tel(.66 * math.cos(f), .42 * math.sin(f), en * RT.uniform(.27, .36), RT.uniform(.80, 1.0), RT.choice([-.55, -.38, -.18, 0, .08]) + RT.normal() * .04, 6)
    def yaz(s, ad, onem, mal_): lo = g.tutamlar(ad + '_d', s.L, None, (s.hal, 4)); hi = g.boya(g.tutamlar(ad, s.H, np.concatenate(s.U)), mal_); ekle(ad, hi, None, yakin(np.concatenate([np.array(v) for v, f in s.L]), np.concatenate(s.A)), onem, .013, lo, 0); print(ad, len(s.L))
YE, GE = Yele(6), Yele(4); tutamekle = YE.ekle
def paylas(x): # yatay yere göre sol/orta/sağ zincir payı
    a = np.clip(x / .17, -1, 1); return [('o', 1 - abs(a)), ('l' if a > 0 else 'r', abs(a))]
for z0, gx, n, boy, en, cik, ac_, ton in ((1.71, .090, 5, .56, .036, .110, 1.9, 1.0), (1.66, .200, 8, .68, .046, .092, 1.38, 1.0), (1.57, .275, 10, .62, .042, .062, 1.20, .95), (1.42, .235, 8, .50, .040, .030, 1.14, .80)):
    for i in range(n):
        x = L(-1, 1, (i + .5) / n) * gx + R.normal() * .010; p, nr = arkadan(x, z0 - .10 * (abs(x) / .24) ** 2 * (z0 < 1.65)); B = boy * R.uniform(.78, 1.18); y = lambda x_, z_: (lambda q: q[1] if q is not None else .06)(arkadan(np.clip(x_, -.22, .22), z_)[0]); S_ = R.choice([-1, 1]) * R.uniform(.010, .024); pts = [p - nr * .015, p + nr * (cik * .75 + .03) + [x * .10, 0, .030 if z0 > 1.6 else .012]]
        for t in (.36, .68, 1.0): z = p[2] - B * t; x_ = x * L(1, ac_, t) + S_ * math.sin(t * 4.2); pts.append(np.array([x_, max(y(x_, z), y(x_, z + .1) - .03) + cik * (1 - .35 * t) + .035 + (.055 + .03 * R.random()) * t ** 2, z]))
        tutamekle(pts, en * R.uniform(.78, 1.18), paylas(x), 'spine_03', ton)
for i, (y0, boy, en) in enumerate(((-.115, .20, .026), (-.06, .27, .034), (.0, .33, .042), (.05, .36, .046))): # tepe sorgucu
    for x in ((0,) if i % 2 == 0 else (-1, 1)):
        o_ = k.H + np.array([x * .034, y0, .30]); BK = g.agac(kopya(klow, 'bk')); bpy.data.objects.remove(bpy.data.objects['bk']); r_ = BK.ray_cast(Vector(o_), Vector((0, 0, -1))); p = np.array(r_[0]) if r_[0] else k.H + [0, y0, .15]; pts = [p - [0, 0, .012], p + [x * .010, .040, .050], p + [x * .028, boy * .55, .062 - .05 * i / 3], p + [x * .035, boy, .020 - .10 * i / 3]]; GE.ekle([don(q) for q in pts], en, [('t', 1.0)], 'head', .9, (0, 0, 1))
YE.yaz('yele', 1.4, yeleM); GE.yaz('sorguc', 1.2, yeleM)
# ---------- siluet tutamları: omuz, dirsek, kalça, baldır, yanak ----------
sr, le, hd = abs(J['upperarm_l'][0]), J['lowerarm_l'], J['hand_l']; bos = k.indir(low, 2300, 0.0, 'yuzey'); bos.hide_render = True; ksr = k.indir(klow, 900, 0.0, 'ksurface'); ksr.hide_render = True
def tut(ad, ust, adet, boy, en, kalk, ol, mal_, bag='oto', toh=5, onem=.75):
    hi = k.kurk(ust, adet, boy, en, ad, kalk, 7, ol, .30, .05, 6, toh); lo = k.kurk(ust, adet, boy, en, ad + '_d', kalk, 4, ol, .30, .05, 3, toh); g.boya(hi, mal_); ekle(ad, hi, None, bag, onem, .009, lo, 0)
by_ = J['neck'][2]; gerM = g.mal('gerM', '#1c1e24', '#272a33', uc='#5b6474', **kk)
tut('gerdan1', bos, 17, (.13, .20), (.030, .042), .22, lambda v: ss(-.02, -.10, v[:, 1]) * ss(.25, .16, abs(v[:, 0])) * ss(1.555, 1.60, v[:, 2]) * ss(by_ + .10, by_ + .02, v[:, 2]) * ss(.05, .075, yarikuzak(v)), gerM, {'spine_03': .8, 'neck': .2}, toh=17, onem=1.0)
tut('gerdan2', bos, 11, (.16, .24), (.032, .044), .30, lambda v: ss(.10, .16, abs(v[:, 0])) * ss(.30, .22, abs(v[:, 0])) * ss(1.60, 1.64, v[:, 2]) * ss(-.16, -.08, v[:, 1]) * ss(.09, .03, v[:, 1]), gerM, {'spine_03': .8, 'neck': .2}, toh=19, onem=1.0)
tut('omuzT', bos, 15, (.13, .21), (.026, .037), .40, lambda v: ss(sr - .10, sr - .02, abs(v[:, 0])) * ss(sr + .20, sr + .08, abs(v[:, 0])) * ss(-.06, .04, v[:, 1] + (v[:, 2] - 1.50) * .7), kurK, toh=6)
tut('dirsek', bos, 11, (.13, .21), (.022, .032), .34, lambda v: ss(-.04, .06, abs(v[:, 0]) - le[0]) * ss(.20, .10, abs(v[:, 0]) - le[0]) * ss(-.02, .04, v[:, 1] - np.interp(abs(v[:, 0]), [le[0], hd[0]], [le[1], hd[1]])), kurK, toh=7)
tut('baldir', bos, 13, (.12, .19), (.022, .031), .34, lambda v: np.maximum(ss(.0, .05, v[:, 1] - J['calf_l'][1]) * ss(.14, .24, v[:, 2]) * ss(.66, .52, v[:, 2]), .5 * ss(.16, .24, abs(v[:, 0])) * ss(.62, .72, v[:, 2]) * ss(1.0, .90, v[:, 2])), kurK, toh=8)
tut('yanak', ksr, 15, (.11, .19), (.020, .030), .38, lambda v: ss(-.055, .01, KZ(v)[:, 1]) * ss(.035, .06, abs(KZ(v)[:, 0])) * ss(.085, .02, KZ(v)[:, 2]) * ss(-.13, -.06, KZ(v)[:, 2]), kurB, 'head', 9); BASP.append(len(P) - 1)
# ---------- kuyruk ----------
kp = [np.array(q) for q in [(0, .10, 1.06), (0, .29, .92), (0, .40, .66), (0, .43, .36)]]; Zc['k'] = zincir('kuyruk', 'pelvis', kp, stiff=.06, damp=.92, grav=.4, wind=.8, yaricap=.02); kc_ = egri_(kp, 10); rr = [.040, .054, .066, .076, .080, .080, .074, .062, .044, .018]
kb0 = g.voksel([g.elips('q', c, (r_, r_, r_ * 1.35), seg=14) for c, r_ in zip(kc_, rr)], .014, 4, 'kuyruk'); klw = k.indir(kb0, 120, .010, 'kuyruk_d'); yon0 = k.yon; k.yon = lambda v: np.tile([0, .35, -1.0], (len(v), 1)); g.boya(kb0, kurK)
if HI: kt = k.kurk(kb0, 330, (.09, .15), (.013, .021), 'kt', .30, 5, tohum=12); g.boya(kt, kurK); kb0 = k.birlestir([kb0, kt], 'kuyruk')
def kw(v):
    X = rig.bl(v); A = np.zeros((len(v), NB)); s = np.interp(-X[:, 2], [-q[2] for q in kp], [0, 1, 2, 3]); u = np.clip(s + .5, 0, 3); ids = [isk.id('pelvis')] + Zc['k'][0]; i0 = np.minimum(u.astype(int), 2); f = u - i0; A[np.arange(len(v)), np.array(ids)[i0]] += 1 - f; A[np.arange(len(v)), np.array(ids)[i0 + 1]] += f; return A
ekle('kuyruk', kb0, None, kw, .7, .045, klw); khi = k.kurk(kb0 if not HI else klw, 11, (.18, .28), (.028, .040), 'kh', .36, 6, None, .3, .05, 6, 13); klo = k.kurk(kb0 if not HI else klw, 11, (.18, .28), (.028, .040), 'kl', .36, 4, None, .3, .05, 3, 13); k.yon = yon0; g.boya(khi, g.mal('kuyM', '#23262e', '#30343f', uc='#9aa5b6', **kk)); ekle('kuyrukT', khi, None, kw, .7, .009, klo, 0)
# ---------- omuzlardan çıkan altı dikili taş (her biri kendi kemiğinde: oyun kırıp düşürebilir) ----------
def tasyap(ad, B_, u, x, boy, en, kal, toh):
    r_ = np.random.default_rng(toh); u = bir(u); rx = bir(np.cross([0, 1.0, 0], u)); ry = np.cross(u, rx); K = [(-1, -.55), (-.52, -1), (.55, -1), (1, -.45), (.68, 1), (-.72, 1)]; VV = []
    for t, s in ((-.22, 1.02), (.30, 1.0), (.70, .90), (1, .74)):
        for i, (a, b) in enumerate(K): h = boy * (t + (0 if t < 1 else (.20 * a * (1 if toh % 2 else -1) + r_.normal() * .03 - .06))); VV.append(np.array(B_) + rx * a * en * s * (1 + r_.normal() * .05) + ry * b * kal * s * (1 + r_.normal() * .05) + u * h + rx * .012 * r_.normal() * t)
    F = [(j * 6 + i, j * 6 + (i + 1) % 6, (j + 1) * 6 + (i + 1) % 6, (j + 1) * 6 + i) for j in range(3) for i in range(6)] + [tuple(range(18, 24))]; lo = sahne.ag(ad + '_d', VV, F, smooth=False); b = bmesh.new(); b.from_mesh(lo.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(lo.data); b.free(); hi = kopya(lo, ad)
    if HI:
        q = hi.modifiers.new('b', 'BEVEL'); q.width = .007; q.segments = 2; q = hi.modifiers.new('s', 'SUBSURF'); q.subdivision_type = 'SIMPLE'; q.levels = 4; uygula_mod(hi); g.puruz(hi, .0045, .075, toh); g.puruz(hi, .0011, .020, toh + 3)
    g.boya(hi, tas); f0 = lambda a, t, yz: np.array(B_) + rx * a * en * .80 + ry * yz * kal * 1.0 * L(1.0, .86, t) + u * boy * t; Q = []
    for yz in (-1, 1): # yazı değil: üst üste üç yarık (kurtların imzası)
        for q_ in range(3 if toh % 3 < 2 else 2): t0 = .20 + .19 * q_ * (.32 / boy) ** .3; Q.append(g.tutam([f0(-.44, t0, yz), f0(-.02, t0 + .075 * .32 / boy + .02, yz), f0(.46, t0 + .19 * .32 / boy + .02, yz)], .0105, .55, 6, .18, .45, 0, ry * yz))
    hi = k.birlestir([hi, g.boya(g.tutamlar('ryz', Q), run)], ad); return hi, lo
for S, x in (('l', 1), ('r', -1)):
    for i, (dx, z_, boy, en, kal, egim, geri) in enumerate(((.165, 1.650, .45, .066, .048, .10, .66), (.290, 1.635, .37, .058, .043, .30, .70), (.400, 1.585, .28, .049, .037, .58, .66))): # geri: gövde kliplerde 50 derece öne eğik, geriye yatık taş oyunda dik durur
        b_ = np.array([x * dx, .055 - .01 * i, z_]); u = bir([x * egim, geri, 1]); n = f'tas_{S}{i}'; isk.ekle(n, 'clavicle_' + S if i < 2 else 'clavicle_' + S, rig.g(b_)); hi, lo = tasyap('tas' + S + str(i), b_ - u * .02, u, x, boy * (1 if S == 'l' else [.86, 1.12, .95][i]), en, kal, i + (0 if S == 'l' else 3)); ekle('tas' + S + str(i), hi, None, n, 1.0, .022, lo, 0)
# ---------- göğüste üç parlak yarık ----------
YHi, YCo, YLo = [], [], []
for q in YR:
    pt = lambda o, n: egri_([p + nn * o for p, nn in q], n); nn = np.mean([n for p, n in q], 0); YHi.append(g.tutam(pt(.016, 24), .0150, .30, 8, .04, .10, 0, nn)); YCo.append(g.tutam(pt(.0205, 24), .0062, .5, 6, .04, .10, 0, nn)); YLo.append(g.tutam(pt(.022, 6), .0155, .22, 4, .04, .12, 0, nn))
ekle('yarik', k.birlestir([g.boya(g.tutamlar('yh', YHi), run), g.boya(g.tutamlar('yc', YCo), kor)], 'yarik'), None, 'oto', 1.5, .012, g.tutamlar('yarik_d', YLo, None, (6, 4)), 0)
# ---------- avcı kemeri, tokası, boynuz, kese, sönük fener ----------
def bel(a, z): # kürkün üstünden bel çevresi (a = 0 ön)
    d = np.array([math.sin(a), -math.cos(a), 0]); p, n = gz(np.array([0, -.03, z]) + d * .7, -d); return np.linalg.norm((p - [0, -.03, z])[:2])
AA = np.linspace(-PI, PI, 49)[:-1]; from scipy.ndimage import gaussian_filter1d
BR = gaussian_filter1d([max(bel(a, 1.075), bel(a, 1.12) - .01) for a in AA], 1.6, mode='wrap'); belr = lambda a: np.interp(np.mod(a + PI, 2 * PI) - PI, np.append(AA, PI), np.append(BR, BR[0])); belz = lambda a: 1.098 - .020 * np.sin(a) - .014 * np.cos(a); kemerp = lambda a, h, o: np.array([(belr(a) + o) * math.sin(a), -.03 - (belr(a) + o) * math.cos(a), belz(a) + h])
km = g.yuzey('kemer', lambda u, v: kemerp(u * 2 * PI - PI, .045 - .09 * v, .026 + .004 * math.sin(v * PI)), 88 if HI else 22, 5 if HI else 3, True); g.kalin(km, .013, 1); g.boya(g.alt(km) if HI else km, deri); dg = [g.tutam([kemerp(a, h, .030), kemerp(a, h, .045)], .0075, 1, 6, .9, .9) for a in np.arange(-PI + .2, PI, .26) if abs(a) > .30 for h in (.028, -.028)]; kmd = g.yuzey('kemer_d', lambda u, v: kemerp(u * 2 * PI - PI, .047 - .094 * v, .040), 20, 2, True); g.kalin(kmd, .016, -1); ekle('kemer', k.birlestir([km, g.boya(g.tutamlar('perc', dg), demir)], 'kemer'), None, 'pelvis', .9, .014, kmd)
tc_ = kemerp(0, .002, .052); tkh = [g.boya(g.elips('toka', tc_, (.056, .013, .056), seg=28), demir), g.boya(g.elips('tk2', tc_ - [0, .006, 0], (.041, .012, .041), seg=24), g.mal('ayt', '#b9bfc8', '#8f97a3', .45, metal=.6, kabart=.002, olcek=60, kabart_olcek=60, kirli=1.0))]; ekle('toka', k.birlestir(tkh, 'toka'), None, 'pelvis', .9, .010, g.elips('toka_d', tc_ - [0, .002, 0], (.057, .017, .057), seg=10), 0)
bz = kemerp(-1.05, -.03, .045); bo = g.tutam(egri_([bz + [.02, -.01, .03], bz + [-.02, -.035, -.045], bz + [-.055, -.02, -.12], bz + [-.12, .02, -.165]][::-1], 12 if HI else 5), .030, .95, 12 if HI else 5, .95, .30); ekle('boynuz', k.birlestir([g.boya(g.tutamlar('boynuz', [bo]), g.mal('bynz', '#c9b48e', '#7a6246', .38, kabart=.0008, olcek=22, kabart_olcek=70, kirli=.9)), g.boya(g.tutamlar('bhal', [g.tutam([bz + [.018, -.010, .028], bz + [.006, -.020, .006]], .034, .95, 12, .95, .95)]), demir)], 'boynuz'), None, 'pelvis', .8, .008, g.tutamlar('boynuz_d', [g.tutam(egri_([bz + [.02, -.01, .03], bz + [-.02, -.035, -.045], bz + [-.055, -.02, -.12], bz + [-.12, .02, -.165]][::-1], 5), .031, .95, 5, .95, .30)], None, (5, 5)), 0)
fz = kemerp(1.12, -.035, .060); from statik import cevir
prf = [(.0, -.196), (.034, -.196), (.040, -.188), (.040, -.176), (.030, -.170), (.030, -.092), (.043, -.086), (.045, -.080), (.017, -.052), (.012, -.040), (.0, -.036)]; fh = cevir('fener', prf, 24, tuple(fz)); g.boya(fh, demir); cm = cevir('fcam', [(.0265, -.168), (.0285, -.132), (.0265, -.094)], 24, tuple(fz), True); g.boya(cm, is_); cb = [g.tutam([fz + [math.cos(a) * .031, math.sin(a) * .031, -.172], fz + [math.cos(a) * .033, math.sin(a) * .033, -.13], fz + [math.cos(a) * .031, math.sin(a) * .031, -.088]], .0042, 1, 6, .95, .95) for a in np.arange(6) / 6 * 2 * PI + .3] + [g.tutam([fz + [math.cos(a) * .017 * 1.0, 0, -.024 + math.sin(a) * .020] for a in np.linspace(0, 2 * PI, 14)], .0036, 1, 6, 1, 1, 0, (0, 1, 0))]
Zc['f'] = zincir('fener', 'pelvis', [fz + [0, 0, -.004], fz + [0, 0, -.19]], stiff=.012, damp=.96, grav=1, wind=.3, yaricap=.035); fd = cevir('fener_d', [(.041, -.196), (.041, -.174), (.032, -.168), (.032, -.094), (.046, -.084), (.012, -.040), (.012, -.006)], 6, tuple(fz)); ekle('fener', k.birlestir([fh, cm, g.boya(g.tutamlar('fcub', cb), demir)], 'fener'), None, 'fener0', 1.2, .010, fd, 0)
def onluk(ad, yn, gen, boy_, y0, z0):
    f = lambda u, v: ((u - .5) * 2 * gen * (1 - .18 * v) + .012 * math.sin(v * 5 + yn), y0 + yn * (.030 + .10 * v ** 1.2) + .018 * math.cos((u - .5) * 13 + 1) * v, z0 - boy_ * v * (1 - .16 * abs(math.sin(u * 8.6 + yn * 1.3)) - .06 * abs(math.sin(u * 21))))
    o = g.yuzey(ad, f, 34 if HI else 7, 20 if HI else 6); g.boya(g.kalin(o, .009, 0), deriK); ids, pts = zincir(ad, 'pelvis', [f(.5, v) for v in (.02, .5, 1)], stiff=.05, damp=.91, grav=1, wind=.7, yaricap=.04); lo = g.yuzey(ad + '_d', f, 7, 5); g.kalin(lo, .011, 0)
    def w(v): t = np.clip((z0 - v[:, 1]) / boy_, 0, 1); A = np.zeros((len(v), NB)); A[:, isk.id('pelvis')] = 1 - ss(0, .18, t); A[:, ids[1]] = ss(.35, .75, t); A[:, ids[0]] = np.clip(1 - A[:, isk.id('pelvis')] - A[:, ids[1]], 0, 1); return A
    ekle(ad, o, None, w, .9, .016, lo)
onluk('on', -1, .135, .44, kemerp(0, 0, .02)[1] + .012, 1.075); onluk('ar', 1, .150, .40, kemerp(PI, 0, .02)[1] - .012, 1.09)
# ---------- çıktı ----------
for i in BASP:
    for o in (P[i][1], P[i][6]):
        if o is not None and not o.get('egik'): g.oynat(o, don); o['egik'] = 1
KS = len(isk.names); print('kuruldu', round(time.time() - T0, 1), 'parça', len(P), 'kemik', KS)
from pisir import Karakter
def doldur(ad):
    """adaların arasındaki (ve ışının ıskaladığı) siyah noktaları en yakın dolu renkle kapat: kenar ve uzak görünüşte kara çizgi kalmaz"""
    from PIL import Image; from scipy.ndimage import distance_transform_edt as edt; a = {t: np.asarray(Image.open(f'cikti/{ad}_{t}.png').convert('RGB')) for t in ('renk', 'normal', 'ek')}; i = edt(a['renk'].max(2) < 4, return_distances=False, return_indices=True)
    for t, q in a.items(): Image.fromarray(q[i[0], i[1]]).save(f'cikti/{ad}_{t}.png', optimize=True)
class Pisirici(Karakter):
    """uzak düzeylerde küçük tutamları at, yele şeritlerini daha az sadeleştir (yoksa incecik kara kıymıklar kalıyor)"""
    AT, ORAN = ('gerdan1', 'gerdan2', 'dirsek', 'baldir', 'sakal', 'dil'), dict(yele=.36, sorguc=.36, kuyrukT=.36, omuzT=.36)
    def _topla(s, objs, decim=None):
        if not decim: return super()._topla(objs, None)
        O, b = [], 0
        for p in objs:
            if decim < .3 and p['name'] in s.AT: continue
            a = super()._topla([p], max(decim, s.ORAN.get(p['name'], 0) if decim < .3 else 0)); a[5] = a[5] + b; b += len(a[0]); O.append(a)
        O = [np.concatenate(q) for q in zip(*O)]; n = np.linalg.norm(O[1], axis=1, keepdims=True); O[1] = np.where(n > .3, O[1] / np.maximum(n, 1e-6), [0, 1.0, 0]); return O
kirp = lambda f: lambda v: f(v)[:, :KS]
def kur():
    Vt, At = k.taban(); kr_ = Pisirici('karayel', isk, (Vt, np.concatenate([At, np.zeros((len(At), KS - At.shape[1]))], 1)))
    for ad, o, t, b, on_, kf_, lw, yu in P: kr_.parca(ad, o, t, kirp(b) if callable(b) else b, on_, low=lw, kafes=kf_, yumusat=yu, keskin=28 if ad.startswith('tas') else None)
    print('düşük üçgen toplam', sum(ucgen(p['low']) for p in kr_.p)); return kr_
if KIP == 'hizli':
    RN = dict(govde='#363e4d', kafa='#363e4d', cene='#8e97a5', dis='#e6dcc4', kulak0='#363e4d', kulak1='#363e4d', burun='#191a20', goz0='#7df0ff', goz1='#7df0ff', elpencel='#dccfb2', elpencer='#dccfb2', ayakpencel='#dccfb2', ayakpencer='#dccfb2', yele='#aab6c6', sorguc='#aab6c6', gerdan1='#6d7685', gerdan2='#6d7685', dil='#93394a', sakal='#959eac', omuzT='#3c4556', dirsek='#3c4556', baldir='#3c4556', yanak='#59637a', kuyruk='#363e4d', kuyrukT='#aab6c6', yarik='#7df0ff', kemer='#80583c', toka='#b9bfc8', boynuz='#c9b48e', fener='#6b727d', on='#58422f', ar='#58422f', **{f'tas{s}{i}': '#a4b0b8' for s in 'lr' for i in range(3)})
    sys.path.insert(0, '.'); from ld_onizle import hizli; hizli(kur(), sys.argv[2] if len(sys.argv) > 2 else 'ld_kar1', RN, isilti=('goz0', 'goz1', 'yarik'), pozlar=[('zombie-idle-2', .3), ('zombie-yell', 1.2), ('attack-ground-pound', .45), ('melee-hook', .25)], digi=True, boy=2.7, merkez=(0, .05, 1.10), res=(320, 420), sark={'*': 0})
elif KIP == 'bak':
    a = sys.argv[2] if len(sys.argv) > 2 else 'ld_kar_b'; [setattr(p[6], 'hide_render', True) for p in P if p[6]]; vw = tuple(int(x) for x in sys.argv[3].split(',')) if len(sys.argv) > 3 else (0, 40, 180)
    if 'y' not in sys.argv[4:]: sahne.goster(a + '.png', center=(0, .02, 1.05), size=2.35, views=vw, res=(500, 640), samples=8)
    if 'b' not in sys.argv[4:]: sahne.goster(a + 'y.png', center=tuple(k.H + [0, .0, .02]), size=1.0, views=(0, 45, 100), res=(480, 480), samples=10)
elif KIP == 'ag': kr_ = kur(); kr_._uv(); kr_.yaz(lods=(1, .42, .15))  # doku pişmişse yalnız ağı yeniden yaz
elif KIP in ('taslak', 'pisir'): kr_ = kur(); kr_.pisir(*((512, 1, 10) if KIP == 'taslak' else (1024, 2, 10)), ao_taban=.62, norm_guc=.6); doldur('karayel'); kr_.yaz(lods=(1, .42, .15))
print('sure', round(time.time() - T0, 1))
