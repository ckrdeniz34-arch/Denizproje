"""Zifir: vampir kahraman (son hali). Çalıştır: bl/bin/python karakter/zifir.py [bak ad | taslak | pisir]
Kumaş: pelerin pl/po/pr (spine_03), palto eo_l eo_r ea_l ea_r (pelvis), uzun saç sac (head)."""
import sys, time, math, os; sys.path[:0] = ['bl_lib', 'karakter']; T0 = time.time(); KIP = sys.argv[1] if len(sys.argv) > 1 else 'bak'
from mh import MH; import sahne, bpy, bmesh, rig, numpy as np, giysi as g, kahraman as K; from kahraman import ss, L, birim, Boya, kumas, maden, cift_yuz, tutam, tutamlar, ayikla, kes, oznitelik, egri; from mathutils import Vector; from scipy.spatial import cKDTree
sahne.temiz(); R = np.random.default_rng(4); PI = math.pi; H = {}  # H: ad -> parça bilgisi
# --- gövde: vampir.py ile aynı yüz, biraz büyük baş ve eller ---
m = MH().macro(muscle=0.80, weight=0.38, height=0.62, ideal=1)
for n, w in [('ears/#-ear-shape-pointed', 1), ('ears/#-ear-scale-vert-incr', .5), ('cheek/#-cheek-bones-incr', 1), ('cheek/#-cheek-inner-decr', .7), ('cheek/#-cheek-volume-decr', .6), ('chin/chin-prominent-incr', .4), ('chin/chin-width-decr', .3), ('chin/chin-height-incr', .3), ('head/head-rectangular', .35), ('eyes/#-eye-corner2-up', .7), ('eyes/#-eye-height2-decr', .3), ('neck/neck-scale-vert-incr', .3), ('mouth/mouth-angles-down', .3)]: m.target(n, w)
m.ground(); rig.oranla(m, dict(clavicle=1.05, thigh=1.02, calf=1.05), dict(hand=1.12), kafa=1.04); m.ground(); V = m.verts(); m.v *= 1.88 / V[m.part('body')[0]][:, 2].max(); m.ground(); V = m.verts(); isk = rig.insan(m); J = {n: rig.bl(isk.J[i]) for i, n in enumerate(isk.names)}; UC = m.rig(); kid = isk.id
bilek = lambda c: abs(c[0]) > .30 and np.dot(c * [np.sign(c[0]), 1, 1] - J['hand_l'], J['hand_l'] - J['lowerarm_l']) > -.012
def ekle(ad, high, tris=None, bag='oto', onem=1.0, **k): H[ad] = dict(high=high, tris=tris, bag=bag, onem=onem, **k); return high
def serit_ekle(ad, low, bag, lod=None): H[ad] = dict(serit=1, low=low, bag=bag, lod=lod); return low
Z = lambda n: J[n][2]
# ================= malzemeler =================
ALT = [(0, '#5e4526'), (.5, '#a88548'), (1, '#f2dba4')]
def altin(b): return b.rampa(b.kes(.52 + b.siv() * .4 + (b.gur(34, 3) - .5) * .8), ALT)
def kenarli(k0=.007, k1=.019, i0=.028, i1=.0315, kab=None, desen=None):
    """kumaşın kenarına altın şerit: 'kenar' = kenara uzaklık (m). kab: kaburga dikişi rengi ('kab' özniteliği)"""
    def f(b, r, p):
        d = b.oz('kenar')
        if desen: r = desen(b, r)
        if kab: q = b.oz('kab'); r = b.kar(b.ss(.012, .0035, q) * .85, r, b.carp(r, .55)); r = b.kar(b.ss(.0045, .0025, q), r, kab)
        m1 = b.kes(b.bant(k0, k1, d, .0009) + b.bant(i0, i1, d, .0008)); r = b.kar(b.ss(k0 + .0005, k0 - .0015, d) * .6 + b.bant(k1, k1 + .004, d, .001) * .5, r, b.carp(r, .5)); return b.kar(m1, r, altin(b)), b.kes(p - m1 * .38), m1 * .45
    return f
def ogee(k, kz, renk, guc, ek=0.0): # damask: ağ gibi dalgalı baklava + göbekleri
    def f(b, r):
        x, y, z = b.yer(); a, c = x * k + ek, z * kz; q = b.sin(a) * .5 + b.sin(c) * .5; ag = b.ss(.13, .05, b.mutlak(q)); gb = b.ss(.90, .94, b.mutlak(q)); return b.kar(b.kes(ag + gb) * guc, r, renk)
    return f
yun = kumas('yun', '#1f1e27', '#302e3b', '#4a4757', .80)
astar = kumas('astar', '#450712', '#8a1222', '#c4243a', .50, km=.0003, isle=lambda b, r, p: kenarli(.004, .010, .5, .6)(b, r, p))
pelD = kumas('pelD', '#1e1c26', '#312e3c', '#4c4858', .80, dik=.03, isle=kenarli(kab='#5f596a', desen=ogee(24, 17, '#3d3946', .55)))
eteD = kumas('eteD', '#1f1e27', '#302e3b', '#4a4757', .80, isle=kenarli(.006, .015, .5, .6))
saten = kumas('saten', '#26242f', '#3f3c4b', '#666274', .46, isle=kenarli(.004, .0095, .5, .6))
def yakala(b, r, p): d = b.oz('kenar'); m1 = b.bant(.0015, .0095, d, .0009); return b.kar(m1, r, altin(b)), p, m1 * .45
yakaD = kumas('yakaD', '#1f1e27', '#302e3b', '#4a4757', .78, isle=yakala); yakaI = kumas('yakaI', '#4a0814', '#96142a', '#d2304a', .42, km=.0002, isle=yakala)
brokar = kumas('brokar', '#2a0912', '#4b111f', '#7c2536', .48, isle=lambda b, r, p: (ogee(140, 88, '#8a5648', .42, PI / 2)(b, r), p, 0.0))
deri = kumas('deri', '#1f1c1d', '#363031', '#6b5e5a', .44, boyuna=(1, 1, 1), km=.0009)
def cizmeB(b, r, p): x, y, z = b.yer(); m1 = b.bant(.500, .509, z + b.mutlak(x) * 0 + b.enb(0.0, -y - .05) * -.55, .0012); r = b.kar(b.ss(.020, .014, z), r, '#1a1718'); return b.kar(m1, r, altin(b)), p, m1 * .4
cizmeM = kumas('cizmeM', '#191718', '#2e2a2b', '#665a58', .44, boyuna=(1, 1, .6), km=.0009, isle=cizmeB)
gumus = maden('gumus', '#3f4352', '#8a91a1', '#dfe5ee', .30); koyu = maden('koyu', '#262732', '#565a6a', '#a7adbd', .36, isle=lambda b, r, p, me: (b.kar(b.bant(.86, .955, b.oz('pv'), .008), r, altin(b)), p, me))
levha = maden('levha', '#363a48', '#868d9d', '#dce2ec', .30, isle=lambda b, r, p, me: (b.kar(b.bant(.795, .870, b.oz('pv'), .010), b.carp(r, 1.0 - b.ss(.30, .0, b.oz('pv')) * .55), altin(b)), p, me)); yakut = Boya('yakut').bitir('#c40a1c', .12, 0, .16)
bez = kumas('bez', '#857a86', '#cfc4c2', '#f6efe9', .7, boyuna=(1, 1, .4), km=.0003)
def kenar_oz(o, us, vs, f, ust=False):
    """'kenar': yüzeyin yan ve alt kenarına uzaklık (m)"""
    u = np.linspace(0, 1, 400); q = [f(u, np.ones(400)), f(np.zeros(400), u), f(np.ones(400), u)] + ([f(u, np.zeros(400))] if ust else []); return oznitelik(o, 'kenar', cKDTree(np.concatenate(q)).query(K.yaz_ag(o))[0])
# ================= palto üstü (gövde ve kollar) =================
OP = lambda z: np.interp(z, [1.05, 1.56], [.050, .086])  # ön açıklığın yarısı
pal = g.bolum(m, V, 'helper-tights', lambda c: 1.075 < c[2] < 1.60 and not (abs(c[0]) > .30 and np.dot(c * [np.sign(c[0]), 1, 1] - J['hand_l'], birim(J['hand_l'] - J['lowerarm_l'])) > -.055), 'palto')
for x in (1, -1): kes(pal, (x * .050, 0, 1.05), (-x * .51, 0, .036), lambda c, x=x: c[1] < .0 and c[0] * x > 0)
sr = lambda v: np.linalg.norm(np.stack([np.abs(v[:, 0]), v[:, 1], v[:, 2]], 1) - J['hand_l'], axis=1)
g.sisir(pal, lambda v: .021 + .017 * ss(.27, .33, np.abs(v[:, 0])) - .024 * ss(.17, .08, sr(v)) - .006 * ss(1.52, 1.58, v[:, 2])); g.alt(pal, 2)
def kiris(v): # dirsek içi ve koltuk altında birkaç iri kırışık, belde çapraz gerilme
    q = np.array(v); q[:, 0] = np.abs(q[:, 0]); a, b_ = J['upperarm_l'], J['lowerarm_l']; e = np.linalg.norm(q - b_ - [-.02, -.03, -.02], axis=1); al = (q - b_) @ birim(J['hand_l'] - a); d = .0075 * np.exp(-(e / .075) ** 2) * np.sin(al * 115 + (q[:, 1] + .1) * 55); e2 = np.linalg.norm(q - (a + [-.03, 0, -.10]), axis=1); d += .006 * np.exp(-(e2 / .10) ** 2) * np.sin((q[:, 2] - q[:, 0] * .8) * 100); return d + .003 * np.exp(-((q[:, 2] - 1.19) / .06) ** 2) * ss(.24, .16, q[:, 0]) * np.sin(q[:, 2] * 110 + q[:, 0] * 45)
g.sisir(pal, kiris); g.puruz(pal, .006, .20, 3); g.boya(pal, yun); PB = g.agac(pal); ekle('palto', pal, 1180, onem=.9, harita=9)
yl = g.bolum(m, V, 'helper-tights', lambda c: 1.02 < c[2] < 1.60 and abs(c[0]) < .16 and c[1] < .03, 'yelek'); g.sisir(yl, .011); g.alt(yl, 2); YB = g.agac(yl)
def onden(x, z, bvh=None, d=None): r = (bvh or PB).ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)), 1.1); return r[0][1] if r[0] else (onden(x, z, YB, 0) if d is None else -.12)
dg = [g.elips('dg', (0, onden(0, z, YB) - .002, z), (.0085, .006, .0085), seg=14) for z in np.arange(1.165, 1.42, .046)]; [g.boya(q, gumus) for q in dg]; g.boya(yl, brokar); K.uygula_mod(yl); yelek_low = K.dusuk(yl, 130, 'yelek_d'); ayikla(yelek_low, lambda c: c[1] > -.05); [kes(yelek_low, (x * .078, 0, 1.05), (x * .51, 0, -.036), lambda c, x=x: c[0] * x > 0) for x in (1, -1)]; ekle('yelek', K.topla([yl] + dg, 'yelek'), None, onem=1.2, harita=1, low=yelek_low, kafes=.010)
# --- klapa: açıklığın kenarını örten saten şerit ---
for s, x in (('l', 1), ('r', -1)):
    kw = lambda z: np.interp(z, [1.12, 1.20, 1.32, 1.428, 1.452, 1.49, 1.57], [.020, .026, .046, .074, .060, .050, .034]); gz = np.linspace(0, 1, 41); gu = np.linspace(0, 1, 13); KP = np.zeros((41, 13, 3))
    for j, v in enumerate(gz):
        z = L(1.575, 1.118, v)
        for i, u in enumerate(gu): q = OP(z) - .007 + kw(z) * u; yy = min(onden(x * max(q, OP(z) + .012), z), onden(x * (OP(z) + .02), z) + .02); KP[j, i] = (x * q, yy - .008 - .011 * math.sin(PI * min(1, u * 1.15 + .08)) ** .8 + .012 * ss(.35, 0, u), z + .020 * u * ss(1.36, 1.44, z) * ss(1.50, 1.44, z))
    from scipy.interpolate import RegularGridInterpolator as RG
    kf = (lambda G: lambda u, v: G(np.stack([np.asarray(v, float), np.asarray(u, float) if x > 0 else 1 - np.asarray(u, float)], -1)))(RG((gz, gu), KP)); kf2 = lambda u, v, kf=kf: kf(1 - np.asarray(u), v)
    kp, kl = K.cift('klapa', kf2, [0, .5, 1], [0, .16, .275, .33, .5, .75, 1], .006, (25, 81), solma=.05, tek=True); u0 = 0.0 if x > 0 else 1.0; ed = K.kose(kf2, [u0] * 7, [0, .16, .275, .33, .5, .75, 1]); oznitelik(kp, 'kenar', cKDTree(ed).query(K.yaz_ag(kp))[0]); K.boya2(kp, saten, saten); ekle('klapa' + s, kp, None, low=kl, onem=1.0, kafes=.012)
# ================= kemer =================
BC = np.array([0, -.030]); BB2 = K.agac_cok([pal, H['yelek']['high']])
def bel(a, z, pay=.0): d = Vector((math.cos(a), math.sin(a), 0)); r = BB2.ray_cast(Vector((BC[0], BC[1], z)) + d * .6, -d); return (.6 - r[3] if r[0] else .17) + pay
BT = np.array([bel(a, 1.125) for a in np.linspace(0, 2 * PI, 73)[:-1]]); BT = np.convolve(np.concatenate([BT[-4:], BT, BT[:4]]), np.ones(9) / 9, 'valid'); belr = lambda a, pay=0.0: np.interp(np.mod(a, 2 * PI), np.linspace(0, 2 * PI, 73), np.append(BT, BT[0])) + pay
def kemer(u, v): a = -PI / 2 - .0 + np.asarray(u) * 2 * PI; v = np.asarray(v); r = belr(a, .012 - .003 * np.abs(v * 2 - 1) ** 2); return np.stack([BC[0] + np.cos(a) * r, BC[1] + np.sin(a) * r, L(1.150, 1.098, v) - .012 * np.sin(-a)], -1)
kemerM = kumas('kemerM', '#1f1c1d', '#3b3230', '#7b6a62', .42, boyuna=(1, 1, 1), km=.0008, isle=lambda b, r, p: (b.kar(b.bant(.07, .15, b.oz('pv'), .012) + b.bant(.85, .93, b.oz('pv'), .012), r, altin(b)), p, 0.0))
km, kl = K.cift('kemer', kemer, np.linspace(0, 1, 21), [0, 1], .008, (97, 13), kapali=True, tek=True, dis=lambda P: P * [1, 1, 0] - [0, BC[1], 0]); K.boya2(km, kemerM, kemerM); ekle('kemer', km, None, 'pelvis', .8, low=kl, kafes=.012)
def yarim(o, tris):
    """küçük yuvarlak süs: düşük ağın yalnız öne bakan yarısı, düz izdüşüm UV"""
    q = K.dusuk(o, tris * 2, o.name + '_d'); bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.y > .12], context='FACES'); bm.to_mesh(q.data); bm.free(); return K.uv_duz(q)
ky = BC[1] - belr(-PI / 2, .012); tk = [g.boya(g.elips('tk', (0, ky - .006, 1.136), (.043, .013, .036), seg=24), gumus), g.boya(g.elips('tkt', (0, ky - .018, 1.136), (.021, .010, .019), seg=18), yakut)]; tk = K.topla(tk, 'toka'); ekle('toka', tk, None, 'pelvis', 1.4, kafes=.008, low=yarim(tk, 70))
# ================= sağ kalçada kan kılıcının kabzası =================
def donel(ad, prof, seg, tb, ek):
    """profil [(yarıçap, boy)...] eksen boyunca döner; tb taban noktası, ek eksen"""
    ek = birim(np.array(ek, float)); a1 = birim(np.cross(ek, [0, 1.0, .1])); a2 = np.cross(ek, a1); V_ = [np.array(tb) + ek * h + (a1 * math.cos(i / seg * 2 * PI) + a2 * math.sin(i / seg * 2 * PI)) * r for r, h in prof for i in range(seg)]; F_ = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)] + [tuple(range(seg))[::-1], tuple(range((len(prof) - 1) * seg, len(prof) * seg))]; return K.yonu_duzelt(sahne.ag(ad, V_, F_))
KA0, KE = np.array([-.212, -.050, 1.030]), np.array([.10, -.34, 1.0])
def kabza(seg, k): # kın ağzı, balçak, sarılı kabza, topuz
    P1 = [(.013, -.075), (.020, -.02), (.022, .028)]; P2 = [(.010, .040), (.0125, .058), (.0110, .080), (.0125, .104), (.0095, .124)]; P3 = [(.008, .124), (.017, .132), (.019, .144), (.010, .157)]; o1, o2, o3 = donel('k1', P1, seg, KA0, KE), donel('k2', P2, seg, KA0, KE), donel('k3', P3, seg, KA0, KE); b = g.elips('k4', KA0 + birim(KE) * .034, (.047, .013, .010), (18, 12, 24), 16 if k else 8); g.boya(o1, deri); g.boya(o2, deri); g.boya(o3, gumus); g.boya(b, gumus); return [o1, o2, o3, b]
kbh = kabza(20, 1); [g.alt(o) for o in kbh[:3]]; ekle('kabza', K.topla(kbh, 'kabza'), None, 'pelvis', .9, low=K.topla(kabza(6, 0), 'kabza_d'), kafes=.008, harita=6)
# ================= pelerin =================
KB = 5; PZ0, PZ1 = 1.560, .185  # beş dilim; tepe ve uç yüksekliği
def pel_ham(u, v):
    """dilimlerin sınırı (kaburga) arkaya çıkık, ortası içeri çökük; etek ucu kaburgalarda sivri, arada 20 cm oyuk"""
    u, v = np.asarray(u, float), np.asarray(v, float); s = u * 2 - 1; fr = np.modf(u * KB)[0]; ark = np.sin(PI * fr) ** .78; ust = PZ0 + .030 - .034 * np.abs(s) ** 2.2; uc = PZ1 + .035 * np.abs(s) ** 2 + .215 * ark; z = ust + (uc - ust) * v; h = np.clip((ust - z) / (PZ0 - PZ1), 0, 1.05)
    w = L(.178, .60, h ** .70); A = .003 + .060 * h ** 1.05; k = A * (np.cos(2 * PI * KB * u) * .85 + .16 * np.cos(4 * PI * KB * u + 1)) + .012 * h * np.cos(u * 23 + 2); y = L(.090, .150, ss(0, .10, h)) + .25 * h ** .9 + k - .062 * s ** 2 * (1 - .10 * h); x = s * w * (1 - .035 * np.cos(2 * PI * KB * u) * h); return np.stack([x, y, z], -1)
gu, gv = np.linspace(0, 1, 121), np.linspace(0, 1, 61); vv, uu = np.meshgrid(gv, gu, indexing='ij'); P0 = pel_ham(uu.ravel(), vv.ravel()); PH = P0.copy()
from scipy.ndimage import gaussian_filter
for pay in (.028, .026, .024): D_ = (K.oturt(PH, PB, pay + .010 * ss(.22, .04, vv.ravel())) - P0).reshape(61, 121, 3); PH = P0 + np.stack([gaussian_filter(D_[..., i], (1.2, 2.5), mode='nearest') for i in range(3)], -1).reshape(-1, 3)
pG = RG((gv, gu), PH.reshape(61, 121, 3)); pelerin = lambda u, v: pG(np.stack([np.clip(v, 0, 1), np.clip(u, 0, 1)], -1))
pe, plow = K.cift('pelerin', pelerin, np.linspace(0, 1, 21), [0, .05, .11, .20, .35, .52, .70, .86, 1], .010, (201, 141), ic=.75, solma=.06, dis=lambda P: P * 0 + [0, 1, 0]); qo = lambda o, n: (lambda a: (o.data.attributes[n].data.foreach_get('value', a), a)[1])(np.empty(len(o.data.vertices), 'f')); pu, pv = qo(pe, 'pu'), qo(pe, 'pv'); oznitelik(pe, 'kab', np.min([np.abs(pu - i / KB) * L(.42, 1.16, pv) for i in range(1, KB)], 0) + .2 * ss(.16, .06, pv)); oznitelik(pe, 'kenar', qo(pe, 'kenar') + .06 * ss(.24, .12, pv)); K.boya2(pe, pelD, astar); PZ = []
for ad, x in [('pl', .6), ('po', 0), ('pr', -.6)]: pts = pel_ham(np.full(5, x / 2 + .5), np.array([.05, .30, .54, .78, 1.0])); isk.zincir_ekle(ad, 'spine_03', [rig.g(p) for p in pts], stiff=.022, damp=.93, grav=1, wind=1, yaricap=.13); PZ.append((x, [ad + str(i) for i in range(4)]))
pbol = lambda v: (v[:, 0] / np.interp(v[:, 2], [.18, .7, 1.1, 1.56], [.60, .50, .395, .185]), np.clip((1.51 - v[:, 2]) / 1.30, 0, 1))
GT = cKDTree(rig.g(V[m.part('body')[0]])); GA = rig.mh_agirlik(m, isk)[m.part('body')[0]]; pzw = K.zincir_agirlik(isk, PZ, 'spine_03', pbol)
def pelw(Vg): # sırta bağlı pay, altındaki gövdenin ağırlığını alır (omuz inince pelerin de iner)
    A = pzw(Vg); q, i = GT.query(Vg, k=8); w = 1 / (q + .01) ** 2; w /= w.sum(1, keepdims=True); B = np.einsum('nk,nkb->nb', w, GA[i]); pay = A[:, kid('spine_03')].copy(); A[:, kid('spine_03')] = 0; n = min(B.shape[1], A.shape[1]); k = .75 * ss(.10, .0, pbol(rig.bl(Vg))[1]); A[:, :n] += B[:, :n] * (pay * k)[:, None]; A[:, kid('spine_03')] += pay * (1 - k); return A
ekle('pelerin', pe, None, pelw, 1.0, low=plow, kafes=.035)
# ================= palto eteği =================
def etek(u, v):
    u, v = np.asarray(u, float), np.asarray(v, float); t0 = L(.27, .66, v ** .8); a = L(-PI / 2 + t0, 3 * PI / 2 - t0, u); ar = np.clip(np.sin(a), 0, 1); r0 = belr(a, .002); rx, ry = L(0, .200, v ** .80), L(0, .335 - .16 - .085 * ar, v ** .85); k = (.002 + .032 * v) * (np.cos(a * 8 + .6) * .8 + .3 * np.cos(a * 16 + 2)); hem = .32 + .10 * ar ** 2 - .05 * ss(.10, .0, np.minimum(u, 1 - u)); return np.stack([BC[0] + (r0 + rx + k) * np.cos(a), BC[1] + (r0 + ry + k) * np.sin(a) + .05 * v, L(1.142, hem, v)], -1)
et, elow = K.cift('etek', etek, np.linspace(0, 1, 23), [0, .22, .48, .75, 1], .010, (181, 71), ic=.7, solma=.05, dis=lambda P: P * [1, 1, 0] - [0, BC[1], 0]); K.boya2(et, eteD, astar); EZ = []
for ad, u in [('eo_l', .125), ('eo_r', .875), ('ea_l', .375), ('ea_r', .625)]: pts = [etek(np.array(u), np.array(v)) for v in (.05, .52, 1.0)]; isk.zincir_ekle(ad, 'pelvis', [rig.g(p) for p in pts], stiff=.09, damp=.90, grav=1, wind=.4, yaricap=.09); EZ.append((u, [ad + '0', ad + '1']))
def ebol(v): a = np.mod(np.arctan2(v[:, 1] - BC[1] - .03, v[:, 0]) + PI / 2, 2 * PI); t = np.clip((1.12 - v[:, 2]) / .78, 0, 1); t0 = L(.27, .66, t ** .8); return (a - t0) / (2 * PI - 2 * t0), t
ezw = K.zincir_agirlik(isk, EZ, 'pelvis', ebol)
def etekw(Vg): # ön ve yan üst bölüm bacağı biraz izler: diz kumaştan çıkmasın
    A = ezw(Vg); P = rig.bl(Vg); u, t = ebol(P); yan = np.exp(-((np.minimum(u, 1 - u) - .23) / .13) ** 2); k = (.34 + .28 * yan) * ss(.02, .18, t) * (1 - .45 * ss(.55, 1.0, t)) * (1 - ss(.32, .42, u) * ss(.68, .58, u)); l = ss(-.05, .05, P[:, 0]); A *= (1 - k)[:, None]; A[:, kid('thigh_l')] += k * l; A[:, kid('thigh_r')] += k * (1 - l); return A
ekle('etek', et, None, etekw, .9, low=elow, kafes=.035)
# ================= yaka: iki yanda sivri, arkada alçak =================
def yaka(u, v):
    u, v = np.asarray(u, float), np.asarray(v, float); f = (u * 2 - 1) * 2.62; q = np.abs(f); tepe = .050 + .050 * ss(.30, 1.05, q) + .060 * np.exp(-((q - 1.22) / .34) ** 2) - .055 * ss(1.55, 2.62, q); r0 = .106; rt = r0 + .030 + .070 * np.exp(-((q - 1.25) / .60) ** 2) + .014 * ss(.6, .0, q); r = L(r0, rt, v ** 1.25); zb = 1.560 + .026 * np.cos(f) - .012; x = np.sin(f) * r * 1.02; y = -.018 + np.cos(f) * r * 1.02 + .020 * v * ss(2.0, .8, q); return np.stack([x, y, zb + (tepe + .09) * v], -1)
yk, ylow = K.cift('yaka', yaka, np.linspace(0, 1, 25), [0, .35, .72, 1], .010, (161, 41), solma=.06, dis=lambda P: [0, -.018, 0] - P * [1, 1, 0]); K.boya2(yk, yakaI, yakaD); ekle('yaka', yk, None, {'spine_03': .85, 'neck': .15}, 1.1, low=ylow, kafes=.014)
# ================= fular (yaka süsü) ve broş =================
FY = min(onden(0, 1.50, YB), onden(0, 1.44, YB))
def fular(i, b0, b1, z0, z1, yy):
    def f(u, v): u, v = np.asarray(u, float), np.asarray(v, float); s = 1 - u * 2; w = L(b0, b1, v ** .8); kv = .0075 * v ** 1.3 * np.sin(s * 17 + i); return np.stack([s * w + .004 * v * np.sin(s * 17 + i + 1.4), yy - .006 - .020 * np.sin(PI * np.clip(v * .62 + .06, 0, 1)) + kv + .022 * s ** 2, L(z0, z1 + .014 * s ** 2 - .005 * np.cos(s * 17 + i), v)], -1)
    return f
FL = [fular(0, .026, .058, 1.470, 1.392, FY - .002), fular(2.1, .024, .052, 1.500, 1.428, FY - .012), fular(4.2, .018, .044, 1.526, 1.464, FY - .022)]; fc = [K.cift('fh', f, np.linspace(0, 1, 8), [0, .55, 1], .004, (81, 25), solma=.04, tek=True, dis=lambda P: P * 0 + [0, -1, 0]) for f in FL]; [K.boya2(q[0], bez, bez) for q in fc]; ekle('fular', K.topla([q[0] for q in fc], 'fular'), None, {'spine_03': .9, 'neck': .1}, 1.4, low=K.topla([q[1] for q in fc], 'fular_d'), kafes=.012)
by = FY - .030; br = [g.boya(g.elips('br', (0, by, 1.522), (.024, .010, .027), seg=24), gumus), g.boya(g.elips('brt', (0, by - .010, 1.522), (.0135, .009, .017), seg=18), yakut)]; br = K.topla(br, 'bros'); ekle('bros', br, None, {'spine_03': .9, 'neck': .1}, 1.8, kafes=.008, low=yarim(br, 64))
# ================= pantolon, çizme =================
pan = g.bolum(m, V, 'helper-tights', lambda c: .46 < c[2] < 1.10 and abs(c[0]) < .30, 'pantolon'); g.sisir(pan, .008); g.alt(pan, 1); g.boya(pan, deri); panl = K.dusuk(pan, 345, 'pan_d'); K.ayikla(panl, lambda c: c[2] > 1.030 and c[1] < .02 and abs(c[0]) < .10); ekle('pantolon', pan, None, onem=.65, harita=4, low=panl)
def cizme(s, x):
    """uzun binici çizmesi: dolgun konç, devrik ağız, sivri burun, ayrı ökçe"""
    A, B_ = J['foot_' + s], J['calf_' + s]; nh = 28
    def konc(u, v): # bilekten dize; bacağın eğimini izler, baldırda dolgun
        z = L(.045, .545, v); c = L(np.array([A[0], A[1] + .006]), np.array([B_[0], B_[1]]), (z - A[2]) / (B_[2] - A[2])); r = np.interp(z, [.04, .09, .13, .20, .32, .43, .49, .545], [.050, .053, .052, .060, .074, .072, .077, .087]); a = u * 2 * PI; arka = .014 * math.exp(-((z - .33) / .09) ** 2) * max(0, math.sin(a)); dil = .034 * ss(.45, .545, z) * max(0, -math.sin(a)) ** 3; return (c[0] + math.cos(a) * r * .94, c[1] + .008 + math.sin(a) * (r + arka), z + dil)
    k = g.yuzey('konc', konc, nh, 26, True); mx, yo = J['ball_' + s][0], J['ball_' + s][1]
    kes_ = [(.070, .026, .070), (.052, .040, .105), (.015, .043, .112), (-.035, .042, .100), (-.080, .043, .080), (-.125, .047, .062), (-.170, .046, .050), (-.212, .038, .041), (-.250, .023, .033), (-.274, .007, .026)]; VV, FF = [], []
    for y, w, h in kes_:
        cx = L(A[0], mx, np.clip((y - A[1]) / (yo - A[1]), 0, 1.6))
        for i in range(nh): a = i / nh * 2 * PI; ca, sa = math.cos(a), math.sin(a); VV.append((cx + w * abs(ca) ** .82 * np.sign(ca), y, .016 + h * (max(0, sa) ** .95 if sa > 0 else 0) - (.012 if sa < 0 else 0) * abs(sa) ** .3))
    for j in range(len(kes_) - 1): FF += [(j * nh + i, j * nh + (i + 1) % nh, (j + 1) * nh + (i + 1) % nh, (j + 1) * nh + i) for i in range(nh)]
    FF += [tuple(range(nh))[::-1], tuple(range((len(kes_) - 1) * nh, len(kes_) * nh))]; f = K.yonu_duzelt(sahne.ag('ayak', VV, FF)); g.kalin(k, .012, 0); return g.voksel([k, f], .0062, 6, 'cizme' + s)
for s, x in (('l', 1), ('r', -1)): cz = cizme(s, x); g.boya(cz, cizmeM); ekle('cizme' + s, cz, 310, 'oto', .8, harita=6)
# ================= eldivenler, pençeler, kolçak =================
PN = []
for s, x in (('l', 1), ('r', -1)):
    h = g.bolum(m, V, 'body', lambda c: bilek(c) and c[0] * x > 0, 'el' + s); g.sisir(h, .0035); g.alt(h, 1); g.boya(h, deri); ekle('el' + s, h, 450, onem=1.0, kafes=.006, harita=6); q = []
    for f in range(1, 6): a, b_ = [np.array(z) for z in UC[f'finger{f}-3.{s.upper()}'][:2]]; d = birim(b_ - a); w = .0100 if f > 1 else .0115; q.append(tutam(np.array([a + d * .004, b_ + d * .004, b_ + d * .026 + [0, 0, -.004], b_ + d * .050 + [0, 0, -.022]]), w, .85, np.array([0, 0, 1.0]), n=4, kesit=4, k=4, kok=.95, dolgun=.3, alt=.8))
    PN.append((s, q))
    a, b_ = J['lowerarm_' + s], J['hand_' + s]; d = birim(b_ - a); n1 = birim(np.cross(d, [0, 0, 1.0])); n2 = np.cross(n1, d); lb = np.linalg.norm(b_ - a)
    disk = lambda P, a=a, d=d: (P - a) - ((P - a) @ d)[:, None] * d
    def kolcak(u, v, a=a, d=d, n1=n1, n2=n2, lb=lb, x=x): u, v = np.asarray(u, float), np.asarray(v, float); an = u * 2 * PI; dis = np.cos(an) * -.5 * x + .5; t = L(1.02, .50 - .24 * dis ** 2.2 - .05 * (1 - dis) ** 3, v); r = np.interp(v, [0, .10, .32, .70, 1], [.050, .046, .054, .076, .096]); return a + d * (t * lb)[..., None] + (n1 * np.cos(an)[..., None] + n2 * np.sin(an)[..., None]) * r[..., None]
    kc, kcl = K.cift('kolcak' + s, kolcak, np.linspace(0, 1, 13), [0, .32, .72, 1], .008, (49, 17), ic=.5, dis=disk, kapali=True); K.boya2(kc, koyu, astar); ekle('kolcak' + s, kc, None, 'lowerarm_' + s, .9, low=kcl, kafes=.012)
# ================= omuzluk: dört kat gümüş levha =================
for s, x in (('l', 1), ('r', -1)):
    o = J['upperarm_' + s] + [x * .012, .006, .0]; YP, LW = [], []
    def lama(p0, p1, R1, Ry, tas):
        def f(u, v): u, v = np.asarray(u, float), np.asarray(v, float); th = (u - .5) * 2 * 1.42; sivri = .20 * np.exp(-(th / .30) ** 2) + .07 * np.exp(-((np.abs(th) - .85) / .22) ** 2); ps = np.radians(L(p0, p1, v) - np.where(v > .5, (v - .5) * 2, 0) * sivri * 57 * .55); r = R1 + tas * v ** 2 + .007 * np.exp(-(th / .10) ** 2); cx = np.cos(ps) * r * np.cos(th) ** .55; cz = np.sin(ps) * r * np.cos(th) ** .35 - .030 * np.abs(np.sin(th)) ** 3; return np.stack([o[0] + x * cx, o[1] + np.sin(th) * Ry * (1 + .10 * v), o[2] + cz], -1)
        return (lambda u, v: f(1 - np.asarray(u), v)) if x > 0 else f
    for i, q in enumerate([(130, 34, .122, .118, .020), (46, 12, .118, .112, .024), (24, -10, .111, .104, .026), (2, -33, .102, .095, .028)]):
        h_, l_ = K.cift('lm', lama(*q), np.linspace(0, 1, 11), [0, .25, .5, .75, 1] if i == 0 else [0, .55, 1], .007, (41, 17), ic=.3, solma=.05, dis=lambda P: P - o + [0, 0, .05]); YP.append(K.boya2(h_, levha, koyu)); LW.append(l_)
    ekle('omuz' + s, K.topla(YP, 'omuz' + s), None, {'upperarm_' + s: .55, 'clavicle_' + s: .45}, 1.0, low=K.topla(LW, 'omd' + s), kafes=.008)
# ================= baş: boyanmış ten =================
hc = J['head'] + [0, .034, .075]; GE = V[m.part('helper-l-eye')[0]].mean(0); gz0 = GE[2]
CZ = lambda a: np.interp(np.abs(a), [0, .20, .55, .80, 1.02, 1.20, 1.38, 1.50, 1.70, 1.88, 2.1, 2.6, 3.15], [.27, .36, .43, .27, .06, -.02, -.06, .02, -.04, -.40, -.70, -.90, -.95])  # saç çizgisi: alında V, şakakta oyuk, kulak önünde favori
def tenB():
    b = Boya('ten'); x, y, z = b.yer(); ax = b.mutlak(x); z = z - gz0; go = lambda cx, cz, rx, rz, X=ax: b.mat('EXPONENT', 0.0) if False else b.mat('POWER', 2.71828, ((X - cx) / rx) ** 2.0 * -1.0 + (b.mutlak((z - cz) / rz)) ** 2.0 * -1.0)
    on = b.ss(-.085, -.105, y); t = .56 + b.siv() * .16 + (b.gur(24, 4) - .5) * .30 + (b.gur(110, 3, (1, 1, 1), 2) - .5) * .10; r = b.rampa(b.kes(t), [(0, '#9c8b92'), (.5, '#cdc1bf'), (1, '#efe7e3')])
    r = b.kar(go(.050, -.058, .014, .026) * on * .75, r, '#8b7680'); r = b.kar(go(.0, .054, .05, .018) * on * .20, r, '#f4ebe6'); r = b.kar(b.ss(.066, .080, ax) * .35, r, '#a98f98')  # yanak oyuğu, alın, yan yüz
    r = b.kar(b.kes(go(.030, .004, .0215, .0125) * .95 + go(.0175, -.004, .009, .010) * .45) * on, r, '#5d3b4b'); r = b.kar(go(.031, -.013, .015, .0045) * on * .55, r, '#6b4354'); r = b.kar(b.ss(.0033, .0012, b.mutlak(z - (.0043 - (b.mutlak(ax - .031) / .017) ** 2.0 * .0042))) * b.ss(.019, .0165, b.mutlak(ax - .032)) * on, r, '#1c0f16')  # göz çukuru, alt kapak, kirpik çizgisi
    q = ax / .0302; ust = -.0786 + .0162 * (1.0 - b.mat('POWER', b.kes(q), 1.9)) - .0016 * b.mat('POWER', 2.71828, (ax / .0050) ** 2.0 * -1.0); al = -.0786 - .0090 * (1.0 - b.mat('POWER', b.kes(q), 2.2)); dud = b.ss(-.0008, .0008, ust - z) * b.ss(-.0008, .0008, z - al) * b.ss(.0305, .0290, ax) * on
    r = b.kar(dud * .72, r, b.rampa(b.kes(.5 + (b.gur(260, 2, (1, 1, .15)) - .5) * .9 + b.siv() * .4), [(0, '#7a5058'), (.55, '#a5777a'), (1, '#cfa7a5')])); sl = b.mutlak(z - (-.0742 - .0048 * q ** 2.0)); r = b.kar(b.ss(.0017, .0006, sl) * b.ss(.0305, .027, ax) * on * .9, r, '#2a0e16'); r = b.kar(go(.0, -.094, .016, .0035) * on * .35, r, '#8d7480')  # dudak, ağız çizgisi, çene gölgesi
    r = b.kar(go(.0095, -.0525, .0035, .0022) * on * .9, r, '#3a1c24'); r = b.kar(go(.0, -.046, .010, .007) * on * .22, r, '#c98f8c')  # burun
    ky = b.kes((ax - .009) / .050); kz = .0125 + .0142 * b.sin(ky * 2.15) + .001 * ky; ka = b.ss(.0058, .0030, b.mutlak(z - kz) + ky * .0026) * b.ss(.0, .06, ky) * b.ss(1.0, .90, ky) * on; tel = b.ss(.36, .52, b.gur(420, 2, (1, 1, .35), 1)); r = b.kar(ka * (.55 + tel * .45), r, '#57535f'); r = b.kar(go(.0055, .010, .0022, .009) * on * .40, r, '#7d6470'); r = b.kar(b.ss(.0030, .0008, b.mutlak(ax - (.0195 + (-.036 - z) * .42))) * b.ss(-.080, -.066, z) * b.ss(-.034, -.046, z) * on * .45, r, '#8a6f79')  # kaş
    sm = b.oz('sacm') + (b.gur(170, 2, (1, .25, 1), 5) - .5) * .20; sk = b.ss(-.03, .05, sm); r = b.kar(sk, r, b.rampa(b.gur(240, 2, (1, .16, .5), 7), [(.30, '#7c8194'), (.52, '#9da2b3'), (.75, '#bcc1ce')])); kul = b.oz('kulak'); r = b.kar(kul * .30, r, '#b9848c'); return b.bitir(r, .46 + sk * .15 - dud * .14, 0, 0, b.gur(420, 3), .00025)
bas = g.bolum(m, V, 'body', lambda c: c[2] > Z('neck') - .10 and abs(c[0]) < .17 and (c[2] > Z('neck') - .02 or c[1] < .03), 'bas'); BB = g.agac(bas); basl = K.dusuk(bas, 1420, 'bas_d'); g.alt(bas, 2); K.uygula_mod(bas); q = K.yaz_ag(bas); d = q - hc; aa = np.arctan2(d[:, 0], -d[:, 1]); ee = np.arctan2(d[:, 2], np.hypot(d[:, 0], d[:, 1])); kul = ss(.074, .084, np.abs(q[:, 0])) * ss(1.70, 1.715, q[:, 2] - gz0 + 1.767) * ss(1.80, 1.79, q[:, 2] - gz0 + 1.767); oznitelik(bas, 'sacm', (ee - CZ(aa)) * (1 - kul) - kul); oznitelik(bas, 'kulak', kul); g.boya(bas, tenB())
def bas_harita(o):
    """yüz tek parça; kafatasının arkası ve kulaklar ayrı"""
    bm = bmesh.new(); bm.from_mesh(o.data); C = np.array([f.calc_center_median()[:] for f in bm.faces]); N = np.array([f.normal[:] for f in bm.faces]); bm.free(); lab = np.zeros(len(C), int); lab[(C[:, 1] > .012) | ((C[:, 2] > hc[2] + .055) & (C[:, 1] > -.05))] = 1; k = (np.abs(C[:, 0]) > .080 * 1.0) & (np.abs(C[:, 2] - gz0 + .01) < .045); lab[k & (C[:, 0] > 0)] = 2; lab[k & (C[:, 0] < 0)] = 3; bo = (lab == 0) & (C[:, 2] < gz0 - .135 + .40 * np.clip(C[:, 1] + .10, 0, .2)); lab[bo] = 4; return lab, {0: 1.0, 1: .45, 2: .7, 3: .7, 4: .42}
ekle('bas', bas, None, onem=2.5, kafes=.006, yumusat=0, harita=bas_harita, low=basl)
def gozB():
    b = Boya('goz'); gx = b.oz('gx'); gy = b.oz('gy'); r = b.mat('SQRT', gx * gx + gy * gy); ir = b.ss(.0068, .0062, r); s = b.ss(.0015, .0010, b.mutlak(gx) + b.ss(.0, .0050, b.mutlak(gy)) * .0011); isin = b.gur(900, 2, (1, 1, .2)); c = b.rampa(b.kes(r / .0066), [(0, '#ff9a4a'), (.45, '#ff3a26'), (.85, '#d4101c'), (1, '#50060c')]); k = b.rampa(b.kes((gy + .006) / .010), [(0, '#cbb6b4'), (.6, '#a08a90'), (1, '#4a3340')]); c = b.kar(ir, k, c); c = b.kar(s * ir, c, '#160206'); return b.bitir(c, .12, 0, ir * (1.0 - s) * .22)
gozM = gozB()
for s, x in (('l', 1), ('r', -1)): e = g.bolum(m, V, f'helper-{s}-eye', name='goz' + s); el = K.dusuk(e, 60, 'gd' + s); ayikla(el, lambda c, x=x: c[1] > GE[1] - .002); g.alt(e, 2); K.uygula_mod(e); q = K.yaz_ag(e) - (GE * [x, 1, 1]) - [x * -.0010, 0, -.0006]; oznitelik(e, 'gx', q[:, 0]); oznitelik(e, 'gy', q[:, 2]); g.boya(e, gozM); ekle('goz' + s, e, None, 'head', 2.4, kafes=.003, harita=1, low=el)
# ================= saç: alından arkaya, yakanın üstünden sırta =================
SDUR = [(0, '#7d8295'), (.06, '#a5aabb'), (.20, '#c6cad7'), (.6, '#d8dce6'), (1, '#f0f2f8')]; sac_serit = K.Serit([K.serit_boya(64, 320, 11 + i, SDUR, tel=7, guc=.62, kenar=.44, kok=.25, dalga=.05, ayrik=.8) for i in range(4)] + [K.serit_maden(40, 320, [(0, '#6b7080'), (.35, '#b4bac7'), (1, '#f4f7fb')])])
for s, q in PN: serit_ekle('pence' + s, tutamlar('pence' + s, q, sac_serit), 'oto')
def kafa(a, e): d = Vector((math.cos(e) * math.sin(a), math.cos(e) * -math.cos(a), math.sin(e))); r = BB.ray_cast(Vector(hc) + d * .4, -d); return np.array(r[0]) if r[0] else hc + np.array(d) * .10
def yuzde(w): r = BB.ray_cast(Vector(hc) + Vector(w) * .4, -Vector(w)); return np.array(r[0]) if r[0] else hc + w * .1
SC = []
def uzun(a, boy, kab=1.0, en=.026, dx=0.0, t0=0.0, kat=0, bas_=0.0):
    """saç çizgisinden kafanın üstünden arkaya, yakayı aşıp sırta inen tek tutam. a: başlangıç açısı, boy: yakadan sonra kaç metre, kab: kabarıklık"""
    c = math.sin(np.clip(a, -1.75, 1.75)) * (1 if abs(a) < 1.6 else .95); p0 = kafa(a, float(CZ(a)) + bas_); d0 = birim(p0 - hc); d1 = birim(np.array([c * .55, 1.0, .02])); P, U = [], []
    for t in np.array([0, .07, .18, .34, .55, .78, 1]) * (1 - t0) + t0: w = birim(d0 * (1 - t) + d1 * t + np.array([0, 0, .55]) * math.sin(PI * t) * max(0, math.cos(a) * .5 + .5)); f = (t - t0) / (1 - t0); P.append(yuzde(w) + w * (kabar(a, f) - .004 + .0085 * kab * ss(.02, .30, f))); U.append(w)
    y0 = .006 * kat; P += [np.array([c * .060 + dx * .3, .146 + y0, 1.738]), np.array([c * .060 + dx * .6, .186 + y0, 1.670]), np.array([c * .064 + dx * .9, .196 + y0, 1.560]), np.array([c * .080 + dx * 1.3, .204 + y0, 1.685 - boy])]; U += [birim([c * .2, .55, .8]), birim([c * .2, 1, .35]), birim([c * .15, 1, .05]), birim([c * .1, 1, .05])]; SC.append((np.array(P), en, .24, np.array(U), dict(dizi=[0, .03, .075, .135, .205, .28, .365, .46, .57, .70, .85, 1] if t0 == 0 else [0, .06, .14, .24, .36, .50, .68, .85, 1], kok=.45, dolgun=.22)))
def kabar(a, f): kb = max(0, math.cos(a * .82)) ** 1.2; return float(.0015 + (.008 + .024 * kb) * ss(-.02, .22, f) * (1 - .30 * f) + (.0035 * math.cos(a * 13 + .6) + .002 * math.cos(a * 23)) * ss(.0, .25, f))
def ortu(ad, ns, nt):
    """alından enseye tek parça taranmış saç kütlesi"""
    A_ = np.linspace(-2.0, 2.0, ns); V_, U_, F_ = [], [], []
    for a in A_:
        c = math.sin(np.clip(a, -1.6, 1.6)); p0 = kafa(a, float(CZ(a))); d0 = birim(p0 - hc); d1 = birim(np.array([c * .74, 1.0, -.16])); kb = max(0, math.cos(a * .82)) ** 1.2
        for j in range(nt): f = (j / (nt - 1)) ** 1.55; w = birim(d0 * (1 - f) + d1 * f + np.array([0, 0, .55]) * math.sin(PI * f) * max(0, math.cos(a) * .5 + .5)); V_.append(yuzde(w) + w * kabar(a, f))
    for i in range(ns - 1):
        for j in range(nt - 1):
            n4 = max(1, (ns - 1) // 6); k = i // n4; u0, u1 = (i % n4) / n4, (i % n4 + 1) / n4; q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; f = [a * nt + b for a, b in q]; uv = [(u0, j), (u1, j), (u1, j + 1), (u0, j + 1)]; n = np.cross(V_[f[1]] - V_[f[0]], V_[f[3]] - V_[f[0]])
            if n @ (V_[f[0]] - hc) < 0: f, uv = f[::-1], uv[::-1]
            F_.append(f); U_ += [sac_serit.uv((k * 7 + 1) % 4, a, b / (nt - 1) * .62) for a, b in uv]
    o = sahne.ag(ad, V_, F_); l = o.data.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.array(U_, 'f').ravel()); return o
def dokul(c, boy, dx, kat, en, z0=1.80):
    """başın arkasından yakanın üstünden sırta dökülen tutam. c: -1..1 yan yer"""
    y0 = .007 * kat; p0 = yuzde(birim(np.array([c * .80, 1.0, .45 + .05 * kat]))); w0 = birim(p0 - hc); P = [p0 + w0 * .006, yuzde(birim(np.array([c * .70, 1.0, .02]))) + np.array([0, .020 + y0, 0]), [c * .062 + dx * .3, .150 + y0, 1.735], [c * .062 + dx * .6, .188 + y0, 1.668], [c * .068 + dx * .9, .198 + y0, 1.560], [c * .084 + dx * 1.3, .206 + y0, 1.685 - boy]]; SC.append((np.array(P, float), en, .24, np.array([w0, [c * .3, 1, .1], birim([c * .2, .6, .8]), birim([c * .2, 1, .35]), [c * .15, 1, .05], [c * .1, 1, .05]]), dict(dizi=[0, .10, .22, .33, .44, .56, .70, .86, 1], kok=.60, dolgun=.35)))
for c, boy, dx, kat, en in [(-1.0, .20, -.022, 0, .026), (-.72, .27, -.006, 1, .029), (-.42, .31, -.012, 0, .030), (-.14, .36, .004, 1, .031), (.15, .34, -.006, 0, .030), (.44, .37, .010, 1, .031), (.74, .28, .008, 0, .029), (1.0, .22, .024, 1, .026), (-.28, .25, .010, 2, .022), (.30, .24, -.012, 2, .022)]: dokul(c, boy, dx, kat, en)
for a, boy, kab, en, dx in [(-.66, .24, .8, .023, -.015), (-.20, .28, 1.0, .027, .006), (.26, .26, 1.0, .026, -.004), (.78, .23, .8, .022, .014)]: uzun(a, boy, kab, en, dx, 0, 2)
for x, z1, e1 in [(1, 1.672, .0115), (-1, 1.706, .0100)]: p0 = kafa(x * .74, float(CZ(.74)) + .05); SC.append((np.array([p0, p0 + [x * .012, -.016, -.006], [x * .086, -.124, gz0 + .018], [x * .089, -.121, gz0 - .028], [x * .076, -.130, z1]]), e1, .35, birim(np.array([x * .8, -.6, .1])), dict(n=6, kok=.4, dolgun=.35)))
def saclar(ad, seyrek, kesit, en=1.0): return tutamlar(ad, [tutam(P, e * en, kl, up, k=i % 4, kesit=kesit, **(dict(o, dizi=o['dizi'][::seyrek] + ([1] if o['dizi'][::seyrek][-1] != 1 else [])) if 'dizi' in o else dict(o, n=max(3, 1 + (o['n'] - 1) // seyrek)))) for i, (P, e, kl, up, o) in enumerate(SC)], sac_serit)
sz = [(0, .060, 1.775), (0, .164, 1.705), (0, .200, 1.570), (0, .206, 1.40)]; isk.zincir_ekle('sac', 'head', [rig.g(np.array(p)) for p in sz], stiff=.17, damp=.86, grav=1, wind=.4, yaricap=-.05)
def sacw(Vg):
    P = rig.bl(Vg); A = np.zeros((len(P), len(isk.names))); s = np.interp(P[:, 2], [1.40, 1.570, 1.695, 1.775], [3, 2, 1, 0]) * ss(.045, .12, P[:, 1]); ids = np.array([kid('head'), kid('sac0'), kid('sac1'), kid('sac2')]); k0 = np.clip(s.astype(int), 0, 2); f = np.clip(s - k0, 0, 1); n = np.arange(len(P)); A[n, ids[k0]] += 1 - f; A[n, ids[k0 + 1]] += f; return A
serit_ekle('sac', K.topla([saclar('sac', 1, 3), ortu('or0', 21, 8)], 'sac'), sacw, {.42: K.topla([saclar('sac1', 2, 3, 1.08), ortu('or1', 13, 5)], 'sac1'), .15: K.topla([saclar('sac2', 4, 3, 1.15), ortu('or2', 7, 4)], 'sac2')})
print('kuruldu', round(time.time() - T0, 1), 'parca', len(H), 'kemik', len(isk.names))
# ================= çıktı =================
if KIP == 'bak':
    a = sys.argv[2] if len(sys.argv) > 2 else 'zf/z1'
    for ad, q in H.items():
        for l in ([q['low']] if q.get('low') and not q.get('serit') else []) + list((q.get('lod') or {}).values()): l.hide_render = True
        if q.get('high'): oznitelik(K.uygula_mod(q['high']), 'p', K.yaz_ag(q['high']))
    mt = K.serit_mal(sac_serit); [g.boya(q['low'], mt) for q in H.values() if q.get('serit')]; bl = 'yuz' in sys.argv
    if 'tam' in sys.argv or not bl: sahne.goster(a + '.png', center=(0, 0, .95), size=2.05, views=(0, 40, 180), res=(420, 640), samples=8)
    if bl: sahne.goster(a + 'b.png', center=tuple(J['head'] + [0, 0, .0]), size=.62, views=(0, 40, 100), res=(460, 460), samples=10)
else:
    k = K.Kahraman('zifir', isk, (rig.g(V[m.part('body')[0]]), rig.mh_agirlik(m, isk)[m.part('body')[0]])); k.serit = sac_serit
    for ad, q in H.items():
        q = dict(q)
        if q.pop('serit', 0): k.ekle_serit(ad, q['low'], q['bag'], q['lod'])
        else: k.ekle(ad, q.pop('high'), q.pop('tris'), q.pop('bag'), q.pop('onem'), **q)
    k.ozet(); k.pisir(*((512, 1, 8) if KIP == 'taslak' else (1024, 2, 10))); k.yaz(lods=(1, .42, .15))
print('sure', round(time.time() - T0, 1))
