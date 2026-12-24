"""Vampir kahraman. Çalıştır: bl/bin/python karakter/vampir.py [bak|pisir]"""
import sys, time, math, os; sys.path.insert(0, 'bl_lib'); T0 = time.time(); KIP = sys.argv[1] if len(sys.argv) > 1 else 'bak'
from mh import MH; import sahne, bpy, rig, numpy as np, giysi as g; from mathutils import Vector
sahne.temiz(); R = np.random.default_rng(4); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); L = lambda a, b, t: a + (b - a) * t
m = MH().macro(muscle=0.78, weight=0.38, height=0.62, ideal=1)
for n, w in [('ears/#-ear-shape-pointed', 1), ('ears/#-ear-scale-vert-incr', .5), ('cheek/#-cheek-bones-incr', 1), ('cheek/#-cheek-inner-decr', .7), ('cheek/#-cheek-volume-decr', .6), ('chin/chin-prominent-incr', .4), ('chin/chin-width-decr', .3), ('chin/chin-height-incr', .3), ('head/head-rectangular', .35), ('eyes/#-eye-corner2-up', .7), ('eyes/#-eye-height2-decr', .3), ('neck/neck-scale-vert-incr', .3), ('mouth/mouth-angles-down', .3)]: m.target(n, w)
m.ground(); V = m.verts(); m.v *= 1.88 / V[m.part('body')[0]][:, 2].max(); m.ground(); V = m.verts(); isk = rig.insan(m); J = {n: rig.bl(isk.J[i]) for i, n in enumerate(isk.names)}
bilek = lambda c: abs(c[0]) > .30 and np.dot(c * [np.sign(c[0]), 1, 1] - J['hand_l'], J['hand_l'] - J['lowerarm_l']) > -.012
P = []   # (ad, nesne, üçgen, bağ, önem, kafes)
def ekle(ad, o, tris, bag='oto', onem=1.0, kafes=.012, yum=1): P.append((ad, o, tris, bag, onem, kafes, yum)); return o
# --- malzemeler ---
ten = g.mal('ten', '#c8b4ae', '#b59a98', .42, kabart=.0004, olcek=14, kabart_olcek=260, kirli=.55); yun = g.mal('yun', '#1c1b22', '#27252e', .82, kabart=.0012, olcek=9, kabart_olcek=220, kirli=.9, cizgi=('DIAGONAL', 130)); astar = g.mal('astar', '#7d0f1e', '#9c1628', .42, kabart=.0006, olcek=6, kabart_olcek=60, kirli=.5); deri = g.mal('deri', '#1a1614', '#2a221e', .46, kabart=.0016, olcek=18, kabart_olcek=130, kirli=1.0); brokar = g.mal('brokar', '#3a0d18', '#4a1120', .5, kabart=.0008, olcek=20, kabart_olcek=260, damar=(58, '#7a5a52'), kirli=.6); gumus = g.mal('gumus', '#8f95a3', '#b9c0cc', .32, metal=.95, kabart=.0010, olcek=25, kabart_olcek=70, kirli=1.3); koyu = g.mal('koyu', '#565b69', '#7b8192', .34, metal=.92, kabart=.0005, olcek=7, kabart_olcek=40, damar=(34, '#a8894e'), kirli=1.4); sac = g.mal('sac', '#b9bcc8', '#e4e6ee', .38, kabart=.0010, olcek=30, kabart_olcek=90, kirli=.30)
pelk = g.mal('pelk', '#7a0c1a', '#94131f', .62, kabart=.0010, olcek=5, kabart_olcek=240, damar=(16, '#5d0813'), kirli=.8); islem = g.mal('islem', '#1d1216', '#2a171c', .5, kabart=.0008, olcek=20, kabart_olcek=150, damar=(60, '#c2a566'), kirli=.6); yakut = g.mal('yakut', '#ff1626', isima=('#ff1a2c', 3), kirli=0); goz = g.mal('goz', '#cfc4c0', puruz=.15, kirli=0); iris = g.mal('iris', '#ff2a1a', isima=('#ff2a18', 5), kirli=0); dudak = None
# --- ten: baş ve boyun ---
bas = g.bolum(m, V, 'body', lambda c: c[2] > 1.485 and abs(c[0]) < .16 and (c[2] > 1.56 or c[1] < .03), 'bas'); g.boya(g.alt(bas), ten); ekle('bas', bas, 2100, onem=2.6, kafes=.006, yum=0); BB = g.agac(g.bolum(m, V, 'body', lambda c: c[2] > 1.45, 'tmpb')); bpy.data.objects.remove(bpy.data.objects['tmpb'])
for s in 'lr':
    e = g.bolum(m, V, f'helper-{s}-eye', name='goz' + s); g.boya(e, goz); c = g.yaz_ag(e).mean(0); r = np.linalg.norm(g.yaz_ag(e) - c, axis=1).max(); d = np.array([.10 * (1 if s == 'l' else -1), -1, -.02]); d /= np.linalg.norm(d); i = g.elips('iris' + s, c + d * r * .78, (r * .46, r * .30, r * .46)); g.boya(i, iris); ekle('goz' + s, e, 90, 'head', 1.0, .004); ekle('iris' + s, i, 60, 'head', 1.6, .004)
# --- eldiven ve gümüş pençe ---
for s, x in (('l', 1), ('r', -1)):
    h = g.bolum(m, V, 'body', lambda c: bilek(c) and c[0] * x > 0, 'el' + s); g.boya(g.alt(g.sisir(h, .0035)), deri); ekle('el' + s, h, 900, onem=1.2, kafes=.006, yum=0); uc = m.rig(); q = []
    for f in range(1, 6): a, b = [np.array(z) for z in uc[f'finger{f}-3.{s.upper()}'][:2]]; d = (b - a) / np.linalg.norm(b - a); w = .0085 if f > 1 else .010; q.append(g.tutam([a + d * .012, b + d * .004, b + d * .020 + [0, 0, -.004], b + d * .034 + [0, 0, -.014]], w, .75, 6, .05, .95))
    ekle('pence' + s, g.boya(g.tutamlar('pence' + s, q), gumus), 200, onem=.9, kafes=.006, yum=0)
# --- pantolon ve çizme ---
pan = g.bolum(m, V, 'helper-tights', lambda c: .40 < c[2] < 1.10 and abs(c[0]) < .30, 'pantolon'); g.boya(g.alt(g.sisir(pan, .007)), deri); ekle('pantolon', pan, 800, yum=1)
for s, x in (('l', 1), ('r', -1)):
    kon = g.bolum(m, V, 'helper-tights', lambda c: c[2] < .47 and c[0] * x > 0, 'konc' + s); tb = g.yaz_ag(kon); tb = tb[tb[:, 2] < .04]; mx, my = tb[:, 0].mean(), tb[:, 1].mean()
    def cizme(v, mx=mx, my=my):
        z = v[:, 2]; q = ss(.055, .0, z); return np.stack([mx + (v[:, 0] - mx) * (1 + .16 * q), my + (v[:, 1] - my) * (1 + .07 * q), np.where(z < .012, -.004, z)], 1)
    g.sisir(kon, lambda v: .012 + .017 * ss(.38, .47, v[:, 2]) - .004 * ss(.05, .0, v[:, 2])); g.oynat(kon, cizme); g.kalin(kon, .008, 1); g.boya(g.alt(kon), deri); ekle('konc' + s, kon, 760, yum=1); top = g.kutu_topuk = sahne.ag('topuk' + s, *(lambda c, w, d, h: ([(c[0] + i * w, c[1] + j * d, k) for k in (-.002, h) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]))((mx, tb[:, 1].max() - .028), .034, .034, .03), smooth=False); g.boya(top, deri); ekle('topuk' + s, top, None, 'foot_' + s, .4)
    for z in (.20, .33): c = g.yaz_ag(kon); c = c[abs(c[:, 2] - z) < .03]; o = g.yuzey(f'kayis{s}{z}', lambda u, v, c=c: (lambda a: (c[:, 0].mean() + math.cos(a) * (np.ptp(c[:, 0]) / 2 + .006), c[:, 1].mean() + math.sin(a) * (np.ptp(c[:, 1]) / 2 + .006), z + .014 - .028 * v))(u * 2 * math.pi), 22, 2, True); g.kalin(o, .006, 1); g.boya(o, koyu); ekle(f'kayis{s}{z}', o, 88, 'calf_' + s, .5)
# --- yelek ---
yl = g.bolum(m, V, 'helper-tights', lambda c: .98 < c[2] < 1.60 and abs(c[0]) < .185, 'yelek'); g.boya(g.alt(g.sisir(yl, .011)), brokar); ekle('yelek', yl, 620, onem=1.1)
ek = g.tutamlar('dugme', [(lambda o: (o[0], o[1]))(g.tutam([(0, yy - .004, z), (0, yy - .012, z)], .009, 1, 8, .9, .9)) for z, yy in [(1.10 + .055 * i, V[(abs(V[:, 0]) < .02) & (abs(V[:, 2] - 1.10 - .055 * i) < .02)][:, 1].min() - .011) for i in range(7)]]); g.boya(ek, gumus); ekle('dugme', ek, 160, onem=.6)
# --- palto üstü ---
def acik(z): return .045 + .075 * ss(1.05, 1.52, z)
pal = g.bolum(m, V, 'helper-tights', lambda c: c[2] > 1.055 and not (c[1] < .02 and abs(c[0]) < acik(c[2])) and not (c[2] > 1.585) and not bilek(c), 'palto'); g.sisir(pal, lambda v: .021 + .012 * ss(.30, .52, abs(v[:, 0]))); g.kalin(pal, .010, 1); g.alt(pal); g.boya(pal, yun); g.puruz(pal, .006, .16, 3); ekle('palto', pal, 2100, onem=1.1, yum=1); PB = g.agac(pal)
# --- palto eteği: a = -pi/2 ön, arkaya doğru iki yandan ---
def etek(u, v):
    t0 = L(.20, .62, v ** .8); a = L(-math.pi / 2 + t0, 3 * math.pi / 2 - t0, u); rx, ry = L(.172, .375, v ** .85), L(.142, .36, v ** .85); k = (.004 + .030 * v) * (math.cos(a * 9 + 1.3) + .5 * math.cos(a * 17 + 4)) ; ar = .02 * v * max(0, math.sin(a)); return ((rx + k) * math.cos(a), .035 + (ry + k + ar) * math.sin(a), L(1.10, .30 + .02 * math.cos(a * 5), v))
et = g.yuzey('etek', etek, 64, 18); g.boya(g.alt(g.kalin(et, .008, 0, 1)), yun, astar)
def zagirlik(cs, ust, ofs, bol):
    """zincir ağırlığı: cs = [(açı, [kemik adları])], ust = bağlandığı kemik; bol(V) -> (açı, v 0..1)"""
    def f(Vg):
        a, v = bol(rig.bl(Vg)); B = len(isk.names); A = np.zeros((len(Vg), B)); an = np.array([c[0] for c in cs]); n = len(cs[0][1])
        for i in range(len(Vg)):
            d = abs((a[i] - an + math.pi) % (2 * math.pi) - math.pi) if ofs else abs(a[i] - an); o = np.argsort(d)[:2]; w = 1 / (d[o] + .02) ** 1.6; w /= w.sum(); s = v[i] * n
            for q, ww in zip(o, w):
                if s < .5: A[i, isk.id(ust)] += ww * (1 - s * 2 * .85); A[i, isk.id(cs[q][1][0])] += ww * s * 2 * .85
                else: k = min(n - 1, int(s - .5)); fr = min(1, s - .5 - k); A[i, isk.id(cs[q][1][k])] += ww * (1 - fr); A[i, isk.id(cs[q][1][min(n - 1, k + 1)])] += ww * fr
        return A
    return f
EZ = []
for ad, a in [('eo_l', -math.pi / 2 + .75), ('eo_r', 3 * math.pi / 2 - .75), ('ea_l', math.pi / 2 - .62), ('ea_r', math.pi / 2 + .62)]:
    pts = [np.array([math.cos(a) * L(.172, .36, v ** .85), .035 + math.sin(a) * L(.142, .36, v ** .85), L(1.06, .32, v)]) for v in (0, .5, 1)]; isk.zincir_ekle(ad, 'pelvis', [rig.g(p) for p in pts], stiff=.10, damp=.90, grav=1, wind=.5, yaricap=.05); EZ.append((a % (2 * math.pi), [ad + '0', ad + '1']))
ekle('etek', et, 1500, zagirlik(EZ, 'pelvis', True, lambda v: (np.arctan2(v[:, 1] - .035, v[:, 0]) % (2 * math.pi), np.clip((1.10 - v[:, 2]) / .80, 0, 1))), 1.0, .02)
# --- yaka: dik ve geniş ---
def yaka(u, v): a = L(-math.pi / 2 + .62, 3 * math.pi / 2 - .62, u); ark = max(0, math.sin(a)); yan = abs(math.cos(a)); h = .055 + .15 * ark ** .7 + .075 * yan; r = L(.100, .118 + .070 * ark + .060 * yan, v ** 1.2); return (r * 1.02 * math.cos(a), -.012 + r * .98 * math.sin(a) + .045 * v * ark, 1.525 + .055 * ark + h * v + .012 * math.cos(a * 2))
yk = g.yuzey('yaka', yaka, 40, 8); g.boya(g.alt(g.kalin(yk, .009, 0, 1)), astar, yun); ekle('yaka', yk, 620, {'spine_03': .75, 'neck': .25}, 1.1, .014)
# --- pelerin ---
def pelerin(u, v):
    x = (u - .5) * 2; w = L(.235, .56, v ** .75); z = L(1.545 - .05 * x * x, .24 + .03 * math.cos(x * 7), v); k = (.010 + .040 * v) * (math.cos(x * 11) + .45 * math.cos(x * 23 + 1)); y = .115 + .05 * (1 - x * x) * (1 - v) + .40 * v ** .8 + k - .12 * x * x * (1 - .1 * v); return (x * w, y, z)
pe = g.yuzey('pelerin', pelerin, 52, 26); g.koy(pe, g.oturt(g.yaz_ag(pe), PB, .016)); pV = g.yaz_ag(pe); g.boya(g.alt(g.kalin(pe, .007, 1, 1)), yun, pelk); PZ = []
from scipy.interpolate import RegularGridInterpolator as RG
pG = RG((np.linspace(0, 1, 26), np.linspace(0, 1, 52)), pV.reshape(26, 52, 3)); pf = lambda u, v: tuple(pG([[v, u]])[0]); ser = []
for ad, f, nu, nv in [('sa', lambda u, v: pf(L(.0, 1, u), L(.925, 1.0, v)), 90, 4), ('sb', lambda u, v: pf(L(0, .045, u), v), 4, 60), ('sc', lambda u, v: pf(L(.955, 1, u), v), 4, 60)]:
    q = g.yuzey(ad, f, nu, nv); q = g.sisir(q, -.0045 if False else .0); n = g.normaller(q); g.koy(q, g.yaz_ag(q) + n * np.sign((n[:, 1]).mean()) * .006); g.boya(q, islem); ser.append(q)
plow = g.yuzey('plow', lambda u, v: pf(u, v), 19, 15); g.kalin(plow, .010, 0)
for ad, x in [('pl', .62), ('po', 0), ('pr', -.62)]: pts = [np.array(pelerin(x / 2 + .5, v)) for v in (.06, .30, .54, .78, 1)]; isk.zincir_ekle(ad, 'spine_03', [rig.g(p) for p in pts], stiff=.05, damp=.92, grav=1, wind=1, yaricap=.06); PZ.append((x, [ad + str(i) for i in range(4)]))
g.uygula_mod(pe); [g.uygula_mod(q) for q in ser]; bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in ser + [pe]]; bpy.context.view_layer.objects.active = pe; bpy.ops.object.join(); PLOW = plow; plow.hide_render = True
ekle('pelerin', pe, 1500, zagirlik(PZ, 'spine_03', False, lambda v: (v[:, 0] / np.interp(v[:, 2], [.24, .7, 1.1, 1.545], [.56, .48, .40, .235]), np.clip((1.50 - v[:, 2]) / 1.24, 0, 1))), 1.1, .02)
# --- omuzluk, kolluk, kemer, broş ---
for s, x in (('l', 1), ('r', -1)):
    o = J['upperarm_' + s]; pl = []
    for i in range(3):
        rr = .105 - .008 * i; e = g.elips('om', o + [x * (.012 + .030 * i), .004, .030 - .052 * i], (rr * (1.0 - .04 * i), rr * 1.0, rr * .78), (0, x * (24 + 17 * i), 0), 28); c = g.yaz_ag(e); q = [p for p in e.data.polygons]; import bmesh; b = bmesh.new(); b.from_mesh(e.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().z < .10], context='FACES'); b.to_mesh(e.data); b.free(); g.kalin(e, .10, 1); pl.append(e)
        uygula = g.uygula_mod(e)
    for e in pl: e.data.materials.clear()
    bpy.ops.object.select_all(action='DESELECT'); [e.select_set(True) for e in pl]; bpy.context.view_layer.objects.active = pl[0]; bpy.ops.object.join(); om = pl[0]; g.boya(g.alt(om), koyu); ekle('omuz' + s, om, 520, {'upperarm_' + s: .55, 'clavicle_' + s: .45}, 1.0, .010)
    a, b_ = J['lowerarm_' + s], J['hand_' + s]; kl = g.bolum(m, V, 'helper-tights', lambda c: c[0] * x > .30 and .30 < np.dot(c - a, b_ - a) / np.dot(b_ - a, b_ - a) < .97, 'kolluk' + s); g.sisir(kl, .034); g.kalin(kl, .008, 1); g.boya(g.alt(kl), koyu); ekle('kolluk' + s, kl, 300, 'lowerarm_' + s, .9)
km = g.yuzey('kemer', lambda u, v: (lambda a: (.178 * math.cos(a), .030 + .150 * math.sin(a), 1.085 - .055 * v - .012 * math.cos(a + math.pi / 2)))(u * 2 * math.pi), 40, 2, True); g.kalin(km, .010, 1); g.boya(km, deri); ekle('kemer', km, 160, 'pelvis', .8)
tk = g.elips('toka', (0, -.132, 1.055), (.048, .014, .040), (0, 0, 0), 20); g.boya(tk, gumus); ekle('toka', tk, 160, 'pelvis', .9); tk2 = g.elips('tokatas', (0, -.146, 1.055), (.019, .010, .023), seg=14); g.boya(tk2, yakut); ekle('tokatas', tk2, 60, 'pelvis', .7)
gy = V[(abs(V[:, 0]) < .02) & (abs(V[:, 2] - 1.50) < .02)][:, 1].min(); br = g.elips('bros', (0, gy - .030, 1.495), (.030, .012, .034), seg=18); g.boya(br, gumus); ekle('bros', br, 120, 'spine_03', .9); bt = g.elips('brostas', (0, gy - .042, 1.495), (.015, .009, .019), seg=14); g.boya(bt, yakut); ekle('brostas', bt, 60, 'spine_03', .7)
# --- saç: geriye taranmış uzun tutamlar ---
hc = J['head'] + [0, .030, .085]; TT = []
def kafa(a, e): d = Vector((math.cos(e) * math.sin(a), math.cos(e) * -math.cos(a), math.sin(e))); r = BB.ray_cast(Vector(hc) + d * .4, -d); return np.array(r[0]) if r[0] else hc + np.array(d) * .1
cizgi = lambda a: np.interp(abs(a), [0, .45, .85, 1.25, 1.6, 2.1, 3.15], [.56, .50, .40, .30, .20, -.12, -.30])
for kat, (n, up, boy, en) in enumerate([(27, 0.0, .30, .0125), (23, .20, .34, .0145), (19, .42, .36, .016), (15, .66, .34, .017), (9, .92, .32, .018), (22, .09, .26, .013)]):
    for i in range(n):
        a = L(-3.0, 3.0, (i + .5) / n) + R.normal() * .03; e0 = min(1.45, cizgi(a) + up + R.normal() * .02); p0 = kafa(a, e0); on = max(0, math.cos(a)); yan = math.sin(a); al = np.array([p0[0] * 1.0, p0[1] + .030 * on, p0[2] + .030 * on]); tepe = np.array([p0[0] * .80 + yan * .012, hc[1] + .070, hc[2] + .115 * (1 - .75 * abs(yan) ** 1.5) - .05 * (e0 < .1)]); ens = np.array([yan * .075 + p0[0] * .15, hc[1] + .098 + .012 * R.random(), J['neck'][2] + .070]); uc = ens + [yan * .022 + R.normal() * .008, -.004 + R.random() * .012, -.045 - boy * .16 * R.uniform(.7, 1.2)]; pts = []
        kn = np.array([p0, al + [0, .003, .004], tepe, ens, uc] if e0 > .12 else [p0, (p0 + ens) / 2 + [yan * .012, .016, 0], ens, uc]); tt = np.linspace(0, 1, 11); nk = 5; from scipy.interpolate import make_interp_spline as mis; d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(kn, axis=0), axis=1))]); sp_ = mis(d / d[-1], kn, k=2); pts = g.oturt(sp_(tt), BB, .0065 + .0045 * (kat % 3)); pts[0] = p0 - (pts[1] - p0) * .15 - (np.array(p0) - hc) * .03; TT.append(g.tutam(pts, en * R.uniform(.9, 1.2), .45, 6, .10, .34, R.normal() * .25))
sc = g.boya(g.tutamlar('sac', TT), sac); hd, nk, sp = isk.id('head'), isk.id('neck'), isk.id('spine_03')
def sacw(Vg): z = Vg[:, 1]; A = np.zeros((len(Vg), len(isk.names))); t = ss(J['neck'][2] + .10, J['neck'][2] - .06, z); A[:, hd] = 1 - .55 * t; A[:, nk] = .30 * t; A[:, sp] = .25 * t; return A
ekle('sac', sc, 2300, sacw, 1.3, .010)
kas = [g.tutam([kafa(x * .16, -.12 + .02) + [0, -.002, .012], kafa(x * .30, -.05) + [0, -.004, .010], kafa(x * .52, -.03) + [0, -.001, .004]], .0062, .5, 5, .1, .8) for x in (-1, 1)]; ka = g.boya(g.tutamlar('kas', kas), g.mal('kasm', '#5c5a60', puruz=.7, kirli=0)); ekle('kas', ka, 60, 'head', .8, .005)
print('kuruldu', round(time.time() - T0, 1), 'parca', len(P), 'kemik', len(isk.names))
if KIP == 'bak':
    a = sys.argv[2] if len(sys.argv) > 2 else 'v2'; sahne.goster(a + '.png', center=(0, 0, .96), size=2.15, views=(0, 40, 130, 180), res=(430, 700), samples=14)
    sahne.goster(a + 'b.png', center=tuple(J['head'] + [0, 0, .0]), size=.62, views=(0, 40, 100), res=(480, 480), samples=18)
else:
    from pisir import Karakter; body = m.part('body')[0]; k = Karakter('vampir', isk, (rig.g(V[body]), rig.mh_agirlik(m, isk)[body]))
    for ad, o, t, b, on, kf, yu in P: k.parca(ad, o, t, b, on, low=PLOW if ad == 'pelerin' else None, kafes=kf, yumusat=yu)
    k.pisir(*((512, 1, 10) if KIP == 'taslak' else (1024, 2, 24))); k.yaz(lods=(1, .42, .15))
print('sure', round(time.time() - T0, 1))
