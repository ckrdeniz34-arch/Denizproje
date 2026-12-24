"""Gulyabani: iki büklüm masal devi; dizine inen ak sakal, şarap rengi lime lime cübbe, kopuk zincirli demir tasma, omuzlarında beşer mum, kocaman eller. Çalıştır: bl/bin/python karakter/gulyabani.py [hizli|bak ad|taslak|pisir]"""
import sys, time, math; sys.path[:0] = ['bl_lib', 'karakter']; T0 = time.time(); KIP = sys.argv[1] if len(sys.argv) > 1 else 'hizli'
from cg_ortak import *; from mh import MH; from mathutils.bvhtree import BVHTree
sahne.temiz(); R = np.random.default_rng(8); pi = math.pi
m = MH().macro(age='old', muscle=.80, weight=.60, height=.85, ideal=0)
for n, w in [('ears/#-ear-scale-incr', 1), ('ears/#-ear-shape-pointed', 1), ('ears/#-ear-scale-vert-incr', 1), ('ears/#-ear-wing-incr', 1), ('nose/nose-hump-incr', 1), ('nose/nose-scale-vert-incr', 1), ('nose/nose-scale-depth-incr', 1), ('nose/nose-point-down', 1), ('nose/nose-volume-incr', .7), ('nose/nose-point-width-incr', .6), ('cheek/#-cheek-bones-incr', 1), ('cheek/#-cheek-volume-decr', 1), ('cheek/#-cheek-inner-decr', .8), ('eyes/#-eye-bag-incr', 1), ('eyes/#-eye-eyefold-angle-down', .6), ('eyes/#-eye-push1-in', .6), ('eyes/#-eye-scale-incr', .9), ('eyebrows/eyebrows-trans-forward', 1), ('eyebrows/eyebrows-trans-down', .5), ('forehead/forehead-nubian-incr', .4), ('forehead/forehead-trans-backward', .5), ('head/head-age-incr', 1), ('chin/chin-prominent-incr', .6), ('mouth/mouth-laugh-lines-in', 1), ('head/head-scale-vert-incr', .4), ('armslegs/#-hand-fingers-length-incr', .5)]: m.target(n, w)
m.ground(); rig.oranla(m, dict(clavicle=1.30, upperarm=1.10, lowerarm=1.18, hand=1.72, fing1=1.65, thigh=.86, calf=.86), dict(spine_03=1.30, spine_02=1.18, spine_01=1.12, pelvis=1.06, upperarm=1.22, lowerarm=1.45, hand=2.0, fing1=2.05, fing2=2.05, thumb=1.95, neck=1.4, thigh=1.1, calf=1.22, foot=1.35, ball=1.35), dict(neck=(0, -.05, .10), head=(0, -.04, .08)), 1.22)
m.ground(); V = m.verts(); m.v *= 1.80 / V[m.part('body')[0]][:, 2].max(); m.ground(); V = m.verts(); isk = rig.insan(m); J = {n: rig.bl(isk.J[i]) for i, n in enumerate(isk.names)}; body = m.part('body')[0]; AW = rig.mh_agirlik(m, isk)
kaydir(isk, 'neck', (1, 0, 0), -10); kaydir(isk, 'head', (1, 0, 0), -36) # klipler yere baktırıyor; o ise yoluna bakar
P = []
def ekle(ad, o, tris, bag='oto', onem=1.0, kafes=.012, low=None, yum=1, lod=None, ac_=None, ikiz=None): P.append((ad, o, tris, dict(bag=bag, onem=onem, low=low, kafes=kafes, yumusat=yum, lod=lod, ac_=ac_, ikiz=ikiz))); return o
def es(ad, S, tur='ayna'): return (ad + 'l', tur) if S == 'r' else None # sağ parça dokusunu soldakinden alır
def gizle(o): o.hide_render = True; return o
H, N = J['head'], J['neck']; print({k: J[k].round(3).tolist() for k in ('pelvis', 'spine_02', 'neck', 'head', 'upperarm_l', 'hand_l', 'fing2_l', 'calf_l')})
# --- malzemeler ---
ten = mal('ten', '#d3c4b8', '#b9a498', .58, kabart=.0010, olcek=11, kabart_olcek=140, kirli=.9, isik_oz=True); cub = mal('cub', '#36161d', '#452026', .86, kabart=.0016, olcek=6, kabart_olcek=120, kirli=.9, isik_oz=True); astar = mal('astar', '#33181f', '#402026', .88, kabart=.0012, olcek=8, kabart_olcek=120, kirli=.7); sakM = mal('sakM', '#ddd4c6', '#f2ebdf', .66, kabart=.0004, olcek=24, kabart_olcek=90, kirli=.22, esne=(1, 1, .10)); mum = mal('mum', '#efe2c4', '#dfcb9f', .40, kabart=.0006, olcek=16, kabart_olcek=60, kirli=.5, isik_oz=True); alevM = mal('alevM', '#ff9c3a', '#ff9c3a', .3, kirli=0, isik_oz=True); demir = mal('demir', '#6f6b76', '#938f9c', .50, metal=.7, kabart=.0014, olcek=30, kabart_olcek=70, kirli=1.2); goz = mal('goz', '#ff2a40', '#ff2a40', .2, kirli=0, isik_oz=True); tirM = mal('tirM', '#6b5a4c', '#4a3d38', .4, kirli=.4); halat = mal('halat', '#57472f', '#443724', .8, kabart=.0012, olcek=40, kirli=1.0)
# --- duruş: her şey 'devyuru' klibindeki iki büklüm haline göre yerleşir ---
DURUS = ('zombie-walk-2', .72); PZ = Poz(isk, *DURUS); BVb = PZ.deri(V[body], AW[body]); ag_b = BVHTree.FromPolygons([Vector(v) for v in BVb], [tuple(f) for f in m.part('body')[1]]); taban = cKDTree(V[body])
def agir(v): d, i = taban.query(v, k=6); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); return np.einsum('nk,nkb->nb', w, AW[body][i])
# --- mum yerleri (duruşta omuzun tepesi) ---
MUM = {}; ALEV = [] # ALEV: duruşta alev merkezleri
DIZ = [(.0, .064, .31, .034), (-.070, .018, .22, .033), (.068, .024, .255, .032), (-.036, -.054, .145, .033), (.040, -.050, .185, .031)] # (yan, arka, boy, yarıçap)
for S, x in (('l', 1), ('r', -1)): om = PZ.ileri('clavicle_' + S, J['upperarm_' + S]); hit = np.array(ag_b.ray_cast(Vector((om[0] - x * .045, om[1] + .03, 3)), Vector((0, 0, -1)))[0]); MUM[S] = hit + [0, 0, .035]; ALEV += [MUM[S] + [x * dx, dy, h + .035] for dx, dy, h, r in DIZ]
ALEV = np.array(ALEV)
def sicak(Vb, Nb=None):
    """mumların duruşta düşürdüğü ışık (0..1): bağlama köşeleri -> duruş, uzaklık ve yüz yönü"""
    P_ = PZ.deri(Vb, agir(Vb)); e = np.zeros(len(Vb)); n = np.cross(*[np.zeros((1, 3))] * 2) if Nb is None else PZ.deri(Vb + Nb * .01, agir(Vb)) - P_
    if Nb is not None: n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    for a in ALEV: d = a - P_; r = np.linalg.norm(d, axis=1); e += np.exp(-(r / .17) ** 2) * (1 if Nb is None else np.clip((n * d).sum(1) / r * .75 + .35, 0, 1))
    return np.clip(e * .42, 0, 1)
# --- baş ---
kulak = lambda c: abs(c[0]) > .082 and c[1] > -.232 and H[2] - .05 < c[2] < H[2] + .125
govdeden = lambda c: c[2] > N[2] - .03 and abs(c[0]) < .16 and c[1] < N[1] + .05 and not (c[2] < H[2] - .078 and c[1] < H[1] - .02)
bas = g.bolum(m, V, 'body', lambda c: govdeden(c) and not kulak(c), 'bas'); dis_yuz(bas, (0, H[1] - .02, H[2] + .06)); g.boya(g.alt(bas), ten); uygula_mod(bas); r_ = m.rig(); gm = np.array(r_['eye.L'][0])
isi_b = sicak(yaz_ag(bas), g.normaller(bas)); boyat(bas, ('#6d4c52', lambda v: .8 * np.exp(-(((np.abs(v[:, 0]) - gm[0]) / .034) ** 2 + ((v[:, 2] - gm[2]) / .024) ** 2) ** 1.4) * (v[:, 1] < H[1])), ('#b07a72', lambda v: .55 * np.exp(-((v[:, 0] / .030) ** 2 + ((v[:, 2] - gm[2] + .062) / .030) ** 2)) * (v[:, 1] < H[1] - .13)), ('#8d7a74', lambda v: .5 * ss(.52, .66, gur(v, .035, 3) * .5 + .5) * ss(H[2] + .08, H[2] + .16, v[:, 2])), ('#eda868', lambda v: .6 * isi_b)); isit(bas, lambda v: .20 * isi_b); ekle('bas', bas, 340, onem=1.9, kafes=.008, yum=0, lod=(.40, .17), ac_=('silindir', (H[1] - .02, .105, .45)))
for S, x in (('l', 1), ('r', -1)): k_ = g.bolum(m, V, 'body', lambda c: kulak(c) and c[0] * x > 0, 'kulak' + S); g.boya(g.alt(k_), ten); boyat(k_, ('#a86d68', lambda v: .5 * ss(.10, .15, np.abs(v[:, 0])))); ekle('kulak' + S, k_, 28, 'head', 1.0, .005, yum=0, lod=(.5, 0), ac_=('iki', (x, -.5, 0)), ikiz=es('kulak', S))
for S in 'lr': e = g.bolum(m, V, f'helper-{S}-eye', name='goz' + S); g.boya(e, goz); c = yaz_ag(e).mean(0); g.alt(e); isit(e, lambda v: .22 + .4 * np.exp(-((v[:, 0] - c[0]) ** 2 + (v[:, 2] - c[2]) ** 2) / .010 ** 2)); boyat(e, ('#ffb09a', lambda v: .8 * np.exp(-((v[:, 0] - c[0]) ** 2 + (v[:, 2] - c[2]) ** 2) / .0055 ** 2))); ekle('goz' + S, e, None, 'head', 1.0, .004, gizle(kubbe('goz_d' + S, c, np.linalg.norm(yaz_ag(e) - c, axis=1).max() * 1.01, (.12 if S == 'l' else -.12, -1, 0), 7)), lod=(1, .5), ikiz=es('goz', S))
# --- eller, ön kollar, ayaklar ---
def kol_t(c, S): a, b = J['lowerarm_' + S], J['hand_' + S]; return np.dot(np.asarray(c) - a, b - a) / np.dot(b - a, b - a)
W_mh = m.weights()
for S, x in (('l', 1), ('r', -1)):
    h = g.bolum(m, V, 'body', lambda c: c[0] * x > .3 and kol_t(c, S) > .30, 'el' + S); g.boya(g.alt(h), ten); U_ = [np.array(r_[f'finger{f}-3.{S.upper()}'][1]) for f in range(1, 6)]; E_ = [np.array(r_[f'finger{f}-{k}.{S.upper()}'][0]) for f in range(1, 6) for k in (1, 2, 3)]
    yuk = lambda v, L_, r: np.max([ss(r, r * .5, np.linalg.norm(v - q, axis=1)) for q in L_], 0)
    boyat(h, ('#a4716a', lambda v: .60 * yuk(v, E_, .034)), ('#9a8078', lambda v: .5 * ss(.5, .62, gur(v, .03, 5) * .5 + .5)), ('#4d4039', lambda v: .9 * yuk(v, U_, .030))); pn = np.cross(U_[2] - J['hand_' + S], U_[1] - U_[4]); ekle('el' + S, h, 178, onem=1.0, kafes=.009, yum=0, lod=(.36, .12), ac_=('iki', pn), ikiz=es('el', S))
    f = g.bolum(m, V, 'body', lambda c: c[0] * x > 0 and c[2] < .66, 'ayak' + S); g.boya(g.alt(f, 2), ten); uygula_mod(f); v = yaz_ag(f); bk, bl_ = J['calf_' + S], J['foot_' + S]; tz = (v[:, 2] - bl_[2]) / (bk[2] - bl_[2]); ax = L(bl_[:2], bk[:2], np.clip(tz, 0, 1)[:, None]); ac__ = np.arctan2(v[:, 1] - ax[:, 1], v[:, 0] - ax[:, 0]); fr = (tz * 6.2 + ac__ / (2 * pi) + .12 * np.sin(ac__ * 2 + tz * 9)) % 1; dm_ = ss(.06, .10, tz) * ss(.93, .89, tz + .05 * np.sin(ac__ * 3)); g.koy(f, v + g.normaller(f) * (dm_ * (.007 + .007 * fr))[:, None]); boyat(f, ('#7f655c', lambda v: .7 * ss(.10, .0, v[:, 2])), ('#a4716a', lambda v: .4 * np.exp(-((v[:, 2] - J['calf_l'][2] + .02) / .05) ** 2)), ('#8a785f', lambda v: dm_), ('#5a4a3b', lambda v: dm_ * .75 * ss(.80, 1.0, fr)), ('#a08d70', lambda v: dm_ * .6 * ss(.22, .02, fr))); ekle('ayak' + S, f, 82, onem=.65, kafes=.010, yum=0, lod=(.42, .12), ac_=('iki', (x, 0, 0)), ikiz=es('ayak', S))
# --- cübbe üstü: gövde + kambur + omuz, dikey kıvrımlar, balmumu akıntıları, yamalar ---
T = g.bolum(m, V, 'helper-tights', lambda c: .93 < c[2] and not (abs(c[0]) > .3 and kol_t(c * np.array([np.sign(c[0]), 1, 1]), 'l') > .10) and c[2] < N[2] + .03, 'ust'); g.sisir(T, lambda v: .024 + .022 * ss(.25, .45, abs(v[:, 0]))); doldur(T)
kam = [g.elips('k1', (0, .125, 1.40), (.215, .155, .185)), g.elips('k2', (0, .070, 1.22), (.195, .135, .18)), g.elips('k4', (0, .02, 1.04), (.185, .145, .10))] + [g.elips('k3', J['upperarm_' + S] + [-.035 * x, .03, .012], (.140, .120, .108)) for S, x in (('l', 1), ('r', -1))]; ust = g.voksel([T] + kam, .0095, 8, 'cubbe'); v = yaz_ag(ust); nn = g.normaller(ust); kol_ = ss(.24, .34, np.abs(v[:, 0]))
def kivrim(v): a = np.arctan2(v[:, 1] - .02, v[:, 0]); q = np.stack([np.cos(a) * 3.2, np.sin(a) * 3.2, v[:, 2] * 1.1], 1); b = gur(q, 1.0, 2, 3); c = gur(np.stack([v[:, 0] * 14, v[:, 1] * 20, v[:, 2] * 14], 1), 1.0, 4, 2); return b * (1 - kol_) + c * .55 * kol_
g.koy(ust, v + nn * (np.clip(kivrim(v), -.9, .9) * (.017 * (.45 + .55 * ss(1.50, 1.25, v[:, 2]))))[:, None]); g.boya(ust, cub)
Vb = yaz_ag(ust); Fb = [tuple(p.vertices) for p in ust.data.polygons]; Vd = PZ.deri(Vb, agir(Vb)); ag_c = BVHTree.FromPolygons([Vector(q) for q in Vd], Fb)
def bagla(p, n, fi, pay): # duruştaki yüzey noktası -> bağlama
    f = list(Fb[fi]); w = 1 / (np.linalg.norm(Vd[f] - p, axis=1) + 1e-5) ** 2; w /= w.sum(); return w @ Vb[f] + (w @ nn_[f]) * pay
nn_ = g.normaller(ust); ak = []
for S, x in (('l', 1), ('r', -1)):
    for i in range(17):
        b = i / 17 * 2 * pi + R.normal() * .12; p = MUM[S] + np.array([math.cos(b), math.sin(b), 0]) * .088 + [0, 0, -.02]; boy = R.choice([.07, .12, .20, .32], p=[.2, .3, .3, .2]); r0 = R.uniform(.0085, .0125); iz = []; q, n_, fi, _ = ag_c.find_nearest(Vector(p)); s_ = 0
        while s_ < boy and len(iz) < 40:
            n_ = np.array(n_); d = np.array([R.normal() * .12, R.normal() * .12, -1.0]); d -= n_ * (d @ n_); ld = np.linalg.norm(d); iz.append(bagla(np.array(q), n_, fi, r0 * .35))
            if n_[2] < -.35 or ld < .05: break
            q, n_, fi, _ = ag_c.find_nearest(Vector(np.array(q) + d / ld * .013)); s_ += .013
        if len(iz) >= 3: t = np.linspace(0, 1, len(iz)); ak.append(boru(iz, r0 * (1.15 - .5 * t + .75 * np.exp(-((t - .97) / .07) ** 2)), 8))
isi_c = sicak(Vb, nn_); arka = Vb[:, 1] > .05
def yama(v, x0, z0, w, h, der, ark=True): c, s = math.cos(math.radians(der)), math.sin(math.radians(der)); a, b = (v[:, 0] - x0) * c + (v[:, 2] - z0) * s, -(v[:, 0] - x0) * s + (v[:, 2] - z0) * c; d = np.maximum(np.abs(a) / w, np.abs(b) / h); yer = (v[:, 1] > .05) == ark; return yer * ss(1.04, .97, d), yer * np.exp(-((d - .90) / .05) ** 2) * (np.sin((a + b) * 420) > .0)
Y = [(yama(Vb, *q), c) for q, c in (((.07, 1.17, .055, .070, 14), '#3f2a42'), ((-.12, 1.33, .050, .045, -20), '#6a3f2c'), ((-.05, 1.02, .060, .045, 6), '#37262e'))]; kat = []
for (d, s_), c in Y: kat += [(c, lambda v, d=d: .85 * d), ('#d6b78e', lambda v, s_=s_: .8 * s_)]
boyat(ust, ('#472b27', lambda v: .5 * ss(1.02, .92, v[:, 2])), *kat, ('#a5522c', lambda v: .55 * isi_c)); isit(ust, lambda v: .20 * isi_c); akm = g.boya(topla('akinti', ak), mum); isit(akm, lambda v: .06 * sicak(v)); cd = k_low = kopya(ust, 'cubbe_d'); uygula_mod(cd); dd = cd.modifiers.new('d', 'DECIMATE'); dd.ratio = 350 / ucgen(cd); dd.use_collapse_triangulate = True; uygula_mod(cd); ekle('cubbe', birlestir([ust, akm], 'cubbe'), None, onem=.95, kafes=.022, yum=2, low=gizle(cd), lod=(.35, .125), ac_=('iki', (0, 1, 0)))
# --- yırtık kol ağızları (sağ kol solun aynası) ---
A, B = J['lowerarm_l'], J['hand_l']; U0 = J['upperarm_l']; d = (B - A) / np.linalg.norm(B - A); e_ = (A - U0) / np.linalg.norm(A - U0); boy = np.linalg.norm(B - A); w = np.cross(d, [0, 0, 1.0]); w /= np.linalg.norm(w); h = np.cross(w, d); DK = [.02, -.09, .14, -.02, .09, -.06]
def kolag(u, v, x=1):
    b = u * 2 * pi; k = u * 6 % 6; i = int(k); s = max(0, 1 - abs(k - i - .5) / .5) ** .8; son = .46 + s * (.17 + DK[i]); t = L(-.16, son, v); r = L(.088, .108, v) + .006 * v * math.cos(b * 7) + .003 * math.cos(b * 13 + 2); alt = max(0, -math.sin(b)); mer = A + (d if t > 0 else e_) * boy * t; q = mer + w * r * math.cos(b) + h * r * math.sin(b) + np.array([0, 0, -1.0]) * alt * .035 * max(0, v - .2); return (q[0] * x, q[1], q[2])
for S, x in (('l', 1), ('r', -1)):
    hy, ly = kumas('kolag' + S, lambda u, v: kolag(u, v, x), (72, 22), (12, 3), k=.009, ic_v=.5, ic_lo=(12, 2), mat=cub, ic_mat=astar, yon=x); yu, yv, yd = KUM['kolag' + S]; boyat(hy, ('#54382f', lambda v: yd * .7 * ss(.80, 1, yv))); ekle('kolag' + S, hy, None, 'oto', .8, .018, ly, 3, lod=(.42, .12), ikiz=es('kolag', S))
# --- etek: lime lime ---
DIL = list(zip(R.uniform(-.25, .25, 9), [.76, .60, .70, .55, .66, .58, .72, .56, .74], R.uniform(.7, 1.2, 9)))
def etek(u, v, ince=True):
    a = u * 2 * pi + pi / 2; n = len(DIL); q = (u * n) % n; i = int(q); d = q - i - .5 - DIL[i][0]; s = max(0, 1 - abs(d) / .55) ** (.55 * DIL[i][2]); boy = L(.42, DIL[i][1], s); w = v ** 1.05; t = w * boy / .74; si = math.sin(a); r = .180 + .145 * (1 - math.exp(-t * 2.8)) + .05 * t; r += (.004 + .034 * t) * math.cos(9 * a + .4) + (.011 * t * math.cos(23 * a + 3 * math.sin(2 * a)) + .005 * math.cos(37 * a) if ince else 0)
    return (r * 1.12 * math.cos(a), .040 + .03 * t + r * .98 * si, ETZ - w * boy)
ETZ = J['pelvis'][2] + .10; he, le = kumas('etek', etek, (198, 34), (27, 4), k=.010, ic_v=.4, ic_lo=(27, 2), mat=cub, ic_mat=astar, yelpaze=1.9); eu, ev, ed = KUM['etek']
def yamae(u0, v0, du, dv): d = np.maximum(np.abs(eu - u0) / du, np.abs(ev - v0) / dv); return ed * ss(1.05, .95, d), ed * np.exp(-((d - .88) / .06) ** 2) * (np.sin(eu * 700 + ev * 260) > 0)
kat = [('#4a2d28', lambda v: ed * .7 * ss(.50, 1.0, ev)), ('#6f5247', lambda v: ed * .6 * ss(.93, 1.0, ev))]
for q, c in (((.06, .42, .030, .15), '#3c2740'), ((.44, .38, .028, .13), '#6a3f2c'), ((.70, .55, .026, .14), '#3f2a42')): d_, s_ = yamae(*q); kat += [(c, lambda v, d_=d_: .85 * d_), ('#d6b78e', lambda v, s_=s_: .8 * s_)]
boyat(he, *kat); EZ = []
for ad, a in [('on', -pi / 2), ('ar', pi / 2)]: pts = [np.array([0, .045 + rr * math.sin(a), ETZ - zz]) for rr, zz in ((.20, .08), (.28, .38), (.33, .70))]; isk.zincir_ekle('etek_' + ad, 'pelvis', [rig.g(p) for p in pts], stiff=.05, damp=.90, grav=1, wind=.5, yaricap=.06); EZ.append((a % (2 * pi), [f'etek_{ad}{i}' for i in range(2)]))
ekle('etek', he, None, zagirlik(isk, EZ, 'pelvis', lambda v: (np.arctan2(v[:, 1] - .05, v[:, 0]) % (2 * pi), np.clip((ETZ - .06 - v[:, 2]) / .64, 0, 1)), guc=1.0), .85, .025, le, lod=(.42, .2))
# --- halat kuşak ---
hk = [boru([(.192 * math.cos(a) * 1.10, .035 + .192 * .92 * math.sin(a), ETZ - .012 + dz + .010 * math.cos(2 * a + f)) for a in np.linspace(0, 2 * pi, 50)], .0125, 8, False) for dz, f in ((0, 0), (.024, 1.5))]; hd_ = cevir('halat_d', [(.186, -.034), (.207, .0), (.186, .036)], 10, (0, .035, ETZ), 1.10, .92); ekle('halat', g.boya(topla('halat', hk), halat), None, {'pelvis': .7, 'spine_01': .3}, .5, .016, gizle(hd_), lod=(0, 0))
# --- sakal, bıyık, kaş, yan saçlar ---
CN = np.array([0, H[1] - .118, H[2] - .055]); hs, ls, uz2 = [], [], [] # uz2: en uzak LOD için beş kaba tutam
def sl_(x, y, z, boy, en, dis=.02, on=.03, kal=.62): c = CN + [x, y, z]; sx = np.sign(x) if x else 0; a, b = lule([c, c + [dis * .5 * sx, -on * .8, -boy * .18], c + [dis * sx, -on, -boy * .50], c + [dis * .6 * sx, -on * .4, -boy * .80], c + [dis * .15 * sx + .012 * math.sin(boy * 40), .006, -boy]], en, kal, (0, -1, 0), tel=9, R=R, nl=5, sl=4, dalga=.007, burgu=.22, kok=.38, tel_en=.52, oz=1.06); hs.extend(a); ls.append(b); uz2.append(disa(g.tutam(egri([c, c + [dis * sx, -on, -boy * .50], c + [dis * .15 * sx, .006, -boy]], 3), en * 1.25, kal, 3, .10, .62, 0, (0, -1, 0)))) if len(uz2) < 5 else None
for q in [(0, 0, -.005, .72, .070), (.056, .018, .012, .63, .060), (-.056, .018, .012, .58, .060), (.098, .058, .062, .49, .052), (-.098, .058, .062, .54, .052), (-.012, -.040, -.012, .36, .064)]: sl_(*q)
for x in (-1, 1): c = CN + [x * .010, -.052, .048]; a, b = lule([c, c + [x * .050, -.016, -.004], c + [x * .094, .006, -.075], c + [x * .108, .020, -.20]], .029, .7, (0, -1, 0), tel=7, R=R, nl=5, sl=4, burgu=.2, dalga=.005, tel_en=.52, oz=1.04); hs += a; ls.append(b)
sh, sd = g.boya(topla('sakal', hs), sakM), seritler('sakal_d', ls, 5, 4); boyat(sh, ('#b3a698', lambda v: .5 * ss(CN[2] - .05, CN[2] + .06, v[:, 2])), ('#c4ab88', lambda v: .5 * ss(CN[2] - .42, CN[2] - .70, v[:, 2]))); isk.zincir_ekle('sakal', 'head', [rig.g(CN + [0, -.01, -z]) for z in (.03, .25, .48, .72)], stiff=.006, damp=.90, grav=1, wind=.4, yaricap=.09)
def sakw(Vg): v = rig.bl(Vg); s = np.clip((CN[2] - .03 - v[:, 2]) / .69, 0, 1) * 3; x = np.minimum(np.where(s < .5, s * 2, s + .5), 3); A = np.zeros((len(v), len(isk.names))); [A.__setitem__((slice(None), isk.id(k)), np.clip(1 - np.abs(x - i), 0, 1)) for i, k in enumerate(['head', 'sakal0', 'sakal1', 'sakal2'])]; return A
ekle('sakal', sh, None, sakw, 1.0, .016, gizle(sd), 0, lod=(.46, gizle(topla('sakal_2', uz2)))); hs, ls = [], []
for x in (-1, 1): # kaşlar ve kulak arkasından sarkan seyrek saç (duruşta aşağı sarkar)
    e = np.array([x * .014, gm[1] - .034, gm[2] + .030]); a, b = lule([e, e + [x * .030, -.014, .010], e + [x * .062, .010, .002], e + [x * .084, .034, -.026]], .0115, .7, (0, -.4, 1), tel=6, R=R, nh=9, nl=4, sl=3, burgu=.2, dalga=.003); hs += a; ls.append(b)
kd = seritler('kas_d', ls, 4, 3); ekle('kas', g.boya(topla('kas', hs), sakM), None, 'head', 1.0, .008, gizle(kd), 0, lod=(0, 0)); hs, ls = [], []
asg = PZ.yon('head', (0, 0, -1)); asg[0] = 0; asg /= np.linalg.norm(asg) # duruşta yer çekiminin başa göre yönü (iki yan eşit olsun diye yana yatıklık atılır)
for x in (-1, 1):
    for dx, dy, dz, boy, en in ((.090, .050, .075, .30, .028), (.072, .095, .105, .24, .030)): p0 = H + [x * dx, dy - .02, dz]; a, b = lule([p0, p0 + [x * .030, 0, 0] + asg * .02, p0 + [x * .044, 0, 0] + asg * boy * .5, p0 + [x * .034, 0, 0] + asg * boy], en, .55, (x, -.3, 0), tel=6, R=R, nh=10, nl=4, sl=3, burgu=.2, dalga=.006); hs += a; ls.append(b)
ekle('sac', g.boya(topla('sac', hs), sakM), None, 'head', .7, .012, gizle(seritler('sac_d', ls, 4, 3)), 0, lod=(.36, 0))
# --- mumlar: omuz başına bir balmumu topağı ve beş mum. Zincir yukarı çekilir (grav < 0): dev eğilse de mumlar dik durur ---
def donel(pro, seg, c, B2, f0=0.0): v = [B2(c + [math.cos(b) * q, math.sin(b) * q, z]) for q, z in pro for b in np.arange(seg) / seg * 2 * pi + f0]; n = len(pro); return v, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(n - 1) for j in range(seg)]
def igloo(c, seg, kac, B2): pro = [(.102 * math.cos(q), .075 * math.sin(q)) for q in np.linspace(-1.0, 1.40, kac)]; v, f = donel(pro, seg, c, B2); return v, f + [tuple(range((kac - 1) * seg, kac * seg)), tuple(range(seg))[::-1]]
def alevd(c, h, B2, bi=False): v = [B2(c + [0, 0, h - .002])] + [B2(c + [math.cos(b) * .0245, math.sin(b) * .0245, h + .030]) for b in np.arange(4) / 4 * 2 * pi] + [B2(c + [0, 0, h + .108])]; return v, [(0, 1 + (j + 1) % 4, 1 + j) for j in range(4)] + [(5, 1 + j, 1 + (j + 1) % 4) for j in range(4)]
EKALEV = []
for S, x in (('l', 1), ('r', -1)):
    kn = 'clavicle_l'; kk = MUM['l']; B2 = lambda p: PZ.geri(kn, np.asarray(p, float)); ay = np.array([x, 1, 1]); isk.zincir_ekle('mum_' + S, 'clavicle_' + S, [rig.g(B2(kk) * ay), rig.g(B2(kk + [0, 0, .22]) * ay)], stiff=.0, damp=.90, grav=-8.0, wind=.2, yaricap=0); hi_, lo_, al_, ad_, l1, l2, a2 = [], [], [], [], [], [], []
    for dx, dy, h, r in DIZ:
        c = kk + [dx, dy, 0]; pr = [(r * 1.22, .0), (r * 1.06, .05), (r * .98, h * .7), (r * 1.10, h - .016), (r * 1.05, h - .004), (r * .80, h), (r * .45, h - .012), (.0015, h - .014)]; hi_.append(donel(pr, 16, c, B2))
        for j in range(5): b = R.uniform(0, 2 * pi); ln = R.uniform(.25, .75) * h; hi_.append(boru([B2(c + [math.cos(b) * r * q_, math.sin(b) * r * q_, h - z_]) for q_, z_ in ((.95, .0), (1.08, .02), (1.05, ln * .6), (1.08, ln))], [.006, .0075, .006, .0095], 7))
        hi_.append(boru([B2(c + [0, 0, h - .014]), B2(c + [.002, 0, h + .012])], .0025, 5)); lo_.append(donel([(r * 1.22, .0), (r * 1.06, h), (r * .1, h - .004)], 5, c, B2)); l1.append(donel([(r * 1.2, .0), (r * 1.05, h)], 4, c, B2)); l2.append(donel([(r * 1.25, .0), (r * 1.1, h)], 3, c, B2)); a2.append((lambda q: (q[0][1:], [(4, j, (j + 1) % 4) for j in range(4)]))(alevd(c, h, B2))); al_.append(donel([(.0015, h - .004), (.012, h + .006), (.0205, h + .024), (.0175, h + .046), (.008, h + .080), (.0008, h + .108)], 12, c, B2)); ad_.append(alevd(c, h, B2)); EKALEV.append(rig.g(B2(c + [0, 0, h + .035]) * ay).round(4).tolist())
    hi_.append(igloo(kk, 28, 9, B2)); lo_.append(igloo(kk, 6, 3, B2)); l1.append(donel([(.092, -.03), (.088, .03), (.03, .07)], 5, kk, B2)); mh_ = g.boya(topla('mum' + S, hi_), mum); AL = ALEV[:5]; vd = PZ.ileri(kn, yaz_ag(mh_)); yuk = np.min(np.linalg.norm(vd[:, None, :] - AL[None], axis=2), 1)
    boyat(mh_, ('#ffb860', lambda v: .65 * np.exp(-(yuk / .062) ** 2)), ('#b99a72', lambda v: .5 * ss(.05, -.05, vd[:, 2] - kk[2]))); isit(mh_, lambda v: .11 * np.exp(-(yuk / .055) ** 2)); ekle('mum' + S, mh_, None, f'mum_{S}0', .75, .008, gizle(birlestir([seritler('mum_d' + S, lo_[:-1], 3, 5), seritler('mum_t' + S, lo_[-1:], 3, 6, 40)], 'mum_d' + S)), 0, lod=(gizle(ayna_ag(topla('mum_1' + S, l1), x)), gizle(ayna_ag(topla('mum_2' + S, l2), x))), ikiz=es('mum', S))
    ah = g.boya(topla('alev' + S, al_), alevM); vd2 = PZ.ileri(kn, yaz_ag(ah)); hz = vd2[:, 2] - AL[np.argmin(np.linalg.norm(vd2[:, None, :2] - AL[None, :, :2], axis=2), 1), 2]; boyat(ah, ('#ffe29a', lambda v: .9 * np.exp(-((hz + .006) / .026) ** 2)), ('#ff6a2a', lambda v: .7 * ss(.03, .07, hz))); isit(ah, lambda v: .42); ekle('alev' + S, ah, None, f'mum_{S}0', .7, .007, gizle(topla('alev_d' + S, ad_)), 0, lod=(1, gizle(ayna_ag(topla('alev_2' + S, a2), x))), ikiz=es('alev', S))
# --- tasma ve kopuk zincir ---
ny = (H - N) / np.linalg.norm(H - N); mk = L(N, H, .28) + [0, 0, -.015]; a1 = np.array([1.0, 0, 0]); a2_ = np.cross(ny, a1); TR = .148
def halka(r0, r1, w, seg): v = []; [v.extend([mk + (a1 * math.cos(b) + a2_ * math.sin(b)) * r + ny * z for r, z in ((r0, -w), (r1, -w * .8), (r1, w * .8), (r0, w))]) for b in np.arange(seg) / seg * 2 * pi]; return v, [((i % seg) * 4 + j, (i % seg) * 4 + (j + 1) % 4, ((i + 1) % seg) * 4 + (j + 1) % 4, ((i + 1) % seg) * 4 + j) for i in range(seg) for j in range(4)]
perc = [boru([mk + (a1 * math.cos(b) + a2_ * math.sin(b)) * (TR + q) for q in (.0, .010)], [.0095, .006], 8) for b in np.arange(12) / 12 * 2 * pi]; td = topla('tasma_d', [(lambda vf: (vf[0], [f for i, f in enumerate(vf[1]) if i % 4 != 3]))(halka(TR - .018, TR + .005, .026, 10))]); ekle('tasma', g.boya(topla('tasma', [halka(TR - .018, TR, .025, 48)] + perc), demir), None, {'neck': .55, 'spine_03': .45}, .8, .012, gizle(td), 0, lod=(.5, 0))
b0 = math.radians(205); z0 = mk + (a1 * math.cos(b0) + a2_ * math.sin(b0)) * (TR + .006); hh, hl = [], []; LB = .092
def bakla(c, en, yn, seg, kes, k, f0=0.0, ac_=0):
    n = seg - ac_; P_ = [c + yn * math.sin(b) * en + np.array([0, 0, 1.0]) * math.cos(b) * LB * .64 for b in np.arange(seg) / seg * 2 * pi + f0]; T_ = np.cross(yn, [0, 0, 1.0]); v = []
    for i, p in enumerate(P_): o = (p - c) / np.linalg.norm(p - c); v += [p + (o * math.cos(q) + T_ * math.sin(q)) * k for q in np.arange(kes) / kes * 2 * pi]
    return v, [(i * kes + j, i * kes + (j + 1) % kes, ((i + 1) % seg) * kes + (j + 1) % kes, ((i + 1) % seg) * kes + j) for i in range(n) for j in range(kes)]
for i in range(5): c = z0 + [0, 0, -LB * (.35 + i * .90)]; yn = np.array([.8, -.6, 0]) if i % 2 else np.array([.6, .8, 0]); hh.append(bakla(c, .037, yn, 20, 8, .0135, 0, 5 if i == 4 else 0)); hl.append(bakla(c, .040, yn, 4, 3, .017, 0, 1 if i == 4 else 0))
isk.zincir_ekle('zincir', 'neck', [rig.g(z0), rig.g(z0 + [0, 0, -.21]), rig.g(z0 + [0, 0, -.42])], stiff=.002, damp=.94, grav=1.4, wind=.1, yaricap=.03)
def zw(Vg): v = rig.bl(Vg); s = np.clip((z0[2] - v[:, 2]) / .42, 0, 1) * 2; x = np.minimum(np.where(s < .2, s * 5, s + .8), 2); A = np.zeros((len(v), len(isk.names))); [A.__setitem__((slice(None), isk.id(k)), np.clip(1 - np.abs(x - i), 0, 1)) for i, k in enumerate(['neck', 'zincir0', 'zincir1'])]; return A
ekle('zincir', g.boya(topla('zincir', hh), demir), None, zw, .6, .008, gizle(topla('zincir_d', hl)), 0, lod=(gizle(topla('zincir_1', [boru([z0 + [0, 0, -.42 * t + .0] for t in (0, .2, .4, .6, .8, 1)], [.018, .034, .018, .034, .018, .030], 3)])), 0))
print('kuruldu', round(time.time() - T0, 1), 'parca', len(P), 'kemik', len(isk.names))
SARK = {'sakal': (0, .05, -1), 'zincir': (0, 0, -1), 'mum_l': (0, 0, 1), 'mum_r': (0, 0, 1), 'etek_on': (0, -.25, -1), 'etek_ar': (0, .3, -1)}
if KIP == 'bak':
    a = sys.argv[2] if len(sys.argv) > 2 else 'cg_out/g1'; sahne.goster(a + '.png', center=(0, 0, .95), size=2.05, views=(0, 40, 90, 180), res=(400, 640), samples=8)
else:
    k = Kar('gulyabani', isk, (rig.g(V[body]), AW[body]))
    for ad, o, t, q in P: k.parca(ad, o, t, **q)
    if KIP == 'hizli': k.hizli(lods=(1, .42, .15))
    elif KIP == 'lod': k._uv() # dokuya dokunmadan yalnız ağları yeniden yaz
    else: k.pisir(*((512, 1, 10) if KIP == 'taslak' else (512, 2, 20)), poz=Poz(isk, *DURUS, SARK))
    if KIP != 'hizli': k.yaz(lods=(1, .42, .15), ek=dict(alev=EKALEV, alevKemik=['mum_l0'] * 5 + ['mum_r0'] * 5))
print('sure', round(time.time() - T0, 1))
