"""Kan Cadısı: ayaksız süzülen çan elbise, geniş yassı şapka, soluk duvak, sol elde beş kırmızı ip. Çalıştır: bl/bin/python karakter/cadi.py [hizli|bak ad|taslak|pisir]"""
import sys, time, math; sys.path[:0] = ['bl_lib', 'karakter']; T0 = time.time(); KIP = sys.argv[1] if len(sys.argv) > 1 else 'hizli' # lod: dokuya dokunmadan yalnız ağları yeniden yaz
from cg_ortak import *; from mh import MH
sahne.temiz(); R = np.random.default_rng(5); pi = math.pi
m = MH().macro(sex='female', age='young', muscle=.45, weight=.12, height=.72, ideal=1.0)
for n, w in [('cheek/#-cheek-bones-incr', 1), ('cheek/#-cheek-volume-decr', 1), ('cheek/#-cheek-inner-decr', 1), ('chin/chin-width-decr', .8), ('chin/chin-height-incr', .4), ('nose/nose-scale-vert-incr', .6), ('nose/nose-hump-incr', .6), ('nose/nose-width1-decr', .5), ('nose/nose-width2-decr', .6), ('nose/nose-point-down', .4), ('eyes/#-eye-corner2-up', 1), ('eyes/#-eye-height2-decr', .4), ('eyes/#-eye-scale-incr', .5), ('mouth/mouth-angles-down', .5), ('head/head-age-incr', .55), ('head/head-scale-vert-incr', .3), ('eyebrows/eyebrows-angle-up', .6), ('neck/neck-scale-vert-incr', .4), ('armslegs/#-hand-fingers-length-incr', 1)]: m.target(n, w)
m.ground(); V = m.verts(); m.v *= 1.80 / V[m.part('body')[0]][:, 2].max(); m.ground(); rig.oranla(m, dict(neck=1.12, lowerarm=1.05, hand=1.05), dict(hand=1.06)); m.ground(); V = m.verts(); isk = rig.insan(m); J = {n: rig.bl(isk.J[i]) for i, n in enumerate(isk.names)}
# sabit duruş ekleri (bağlama çerçevesine işlenir, her klipte kalır): baş biraz kalkık ve yana yatık; sol el ipleri taşır, dışarıda ve önde; sağ el önde
kaydir(isk, 'head', (1, 0, 0), -8); kaydir(isk, 'head', (0, 1, 0), 6)
for k_, c_, y_ in (('upperarm_l', 'lowerarm_l', (.55, -.08, -.80)), ('lowerarm_l', 'hand_l', (.72, -.62, -.12)), ('upperarm_r', 'lowerarm_r', (-.42, .02, -.90)), ('lowerarm_r', 'hand_r', (-.02, -.66, -.75))): hedefle(isk, 'levitate-idle', .3, k_, c_, y_)
P = []
def ekle(ad, o, tris, bag='oto', onem=1.0, kafes=.012, low=None, yum=1, lod=None, ac_=None, ikiz=None): P.append((ad, o, tris, dict(bag=bag, onem=onem, low=low, kafes=kafes, yumusat=yum, lod=lod, ac_=ac_, ikiz=ikiz))); return o
def gizle(o): o.hide_render = True; return o
# --- malzemeler ---
ten = mal('ten', '#dccfc9', '#cbb8b3', .46, kabart=.0003, olcek=14, kabart_olcek=260, kirli=.55); kad = mal('kad', '#35212e', '#46293b', .72, kabart=.0009, olcek=6, kabart_olcek=150, kirli=.8, isik_oz=True); astar = mal('astar', '#8c1a30', '#a5223a', .5, kabart=.0006, olcek=6, kabart_olcek=60, kirli=.5); duvM = mal('duvM', '#e6dbcd', '#d6c9bc', .72, kabart=.0007, olcek=8, kabart_olcek=170, kirli=.6); sapM = mal('sapM', '#372a3e', '#463450', .7, kabart=.0012, olcek=12, kabart_olcek=130, kirli=.9); kemik = mal('kemik', '#e8dcc2', '#c9b998', .42, kabart=.0004, olcek=40, kirli=.9); sacM = mal('sacM', '#241d2b', '#3a2f46', .52, kabart=.0005, olcek=26, kabart_olcek=80, kirli=.7, esne=(1, 1, .08)); cam = mal('cam', '#ff2236', '#ff2236', .25, kirli=0, isik_oz=True); goz = mal('goz', '#ff2a40', '#ff2a40', .2, kirli=0, isik_oz=True); iplik = mal('iplik', '#b3203a', '#d02c48', .45, kabart=.0006, olcek=60, kirli=.6)
# --- uzun tırnak: son boğumu uzat ve sivrilt ---
r_ = m.rig(); W_mh = m.weights(); uclar = {}
for S in 'LR':
    for f in range(1, 6):
        a, b = [np.array(z) for z in r_[f'finger{f}-3.{S}'][:2]]; d = b - a; ln = np.linalg.norm(d); d /= ln; ids = np.array([v for v, x in W_mh[f'finger{f}-3.{S}'] if x > .35]); q = V[ids] - a; t = np.clip((q @ d / ln - .45) / .55, 0, 1.15); pr = q - (q @ d)[:, None] * d; V[ids] = a + (q @ d + t ** 1.5 * .030)[:, None] * d + pr * (1 - .80 * np.minimum(1, t) ** 1.2)[:, None] + np.outer(t ** 2, [0, 0, -.006]); uclar[S, f] = a + d * (ln + .032) + [0, 0, -.006]
# --- baş, boyun, eller ---
H = J['head']; bas = g.bolum(m, V, 'body', lambda c: c[2] > 1.46 and abs(c[0]) < .13 and not (c[2] > 1.60 and abs(c[0]) > .078 and c[1] > -.075) and not (c[2] > H[2] and c[1] > .0) and c[2] < H[2] + .135, 'bas'); gk_ = [g.bolum(m, V, f'helper-{S}-eye', name='tmpg') for S in 'lr']; dis_yuz(bas, (0, H[1], H[2] + .05)); g.boya(g.alt(bas), ten); uygula_mod(bas)
gozler = [g.yaz_ag(o).mean(0) for o in gk_]; [bpy.data.objects.remove(o) for o in [o for o in bpy.data.objects if o.name.startswith('tmpg')]]; gm = gozler[0]; dudak = np.array([0, V[(abs(V[:, 0]) < .01) & (abs(V[:, 2] - (H[2] + .012)) < .03)][:, 1].min(), 0]); yag = V[m.part('body')[0]]
AZ = np.array([0, -.156, H[2] - .0325]) # ağız ortası
def halka_goz(v): return np.exp(-(((np.abs(v[:, 0]) - gm[0]) / .025) ** 2 + ((v[:, 2] - gm[2] - .003) / .0155) ** 2) ** 1.6) * (v[:, 1] < H[1])
def dudakm(v): x = np.abs(v[:, 0]) / .0235; z = v[:, 2] - AZ[2]; ust = .0125 * (1 - x ** 1.6) + .0012 * np.sin(np.minimum(1, x * 2.2) * pi); alt_ = -.0125 * (1 - x ** 2.2); return (v[:, 1] < H[1]) * ss(.0012, -.0008, np.maximum(z - ust, alt_ - z)) * (x < 1)
def kasm(v): x = np.abs(v[:, 0]); zk = gm[2] + .0125 + .012 * np.sin(np.clip((x - .008) / .050, 0, 1) * 2.0) ; return (v[:, 1] < H[1]) * ss(.0034, .0016, np.abs(v[:, 2] - zk)) * ss(.008, .012, x) * ss(.056, .044, x)
def yasm(v): x = np.abs(v[:, 0]) - gm[0] - .001; return (v[:, 1] < H[1]) * ss(.0026, .0012, np.abs(x)) * ss(gm[2] - .046, gm[2] - .036, v[:, 2]) * ss(gm[2] - .006, gm[2] - .010, v[:, 2])
boyat(bas, ('#6d3f50', lambda v: .85 * halka_goz(v)), ('#b08a8a', lambda v: .6 * np.exp(-(((np.abs(v[:, 0]) - .044) / .015) ** 2 + ((v[:, 2] - gm[2] + .060) / .028) ** 2))), ('#b09a9b', lambda v: .55 * ss(gm[2] + .02, gm[2] + .06, v[:, 2])), ('#3c2632', kasm), ('#7a1428', dudakm), ('#3a0a14', lambda v: .9 * (np.abs(v[:, 0]) < .021) * ss(.0014, .0005, np.abs(v[:, 2] - AZ[2] - .0008)) * (v[:, 1] < H[1])), ('#9c1c34', lambda v: .9 * yasm(v)))
am = mal('agizM', '#2a0c14', kirli=0); am_ = AZ + [0, .013, 0]; tik = lambda ad: g.oynat(kubbe(ad, am_, .020, (0, -1, 0), 6, (0, 60, 90)), lambda v: (v - am_) * [1, .25, .55] + am_); ekle('agiz', g.boya(tik('agiz'), am), None, 'head', .3, .004, low=gizle(tik('agiz_d')), lod=(0, 0)); ekle('bas', bas, 412, onem=2.6, kafes=.006, yum=0, lod=(.42, .12), ac_=('silindir', (H[1], .082, .55)))
for S, c in zip('lr', gozler):
    e = g.bolum(m, V, f'helper-{S}-eye', name='goz' + S); g.boya(e, goz); g.alt(e); isit(e, lambda v, c=c: .22 + .40 * np.exp(-((v[:, 0] - c[0]) ** 2 + (v[:, 2] - c[2]) ** 2) / .0085 ** 2)); boyat(e, ('#ffb09a', lambda v, c=c: .8 * np.exp(-((v[:, 0] - c[0]) ** 2 + (v[:, 2] - c[2]) ** 2) / .0045 ** 2))); ekle('goz' + S, e, None, 'head', 1.4, .004, gizle(kubbe('goz_d' + S, c, np.linalg.norm(yaz_ag(e) - c, axis=1).max() * 1.01, (.12 if S == 'l' else -.12, -1, 0))), lod=(1, .5), ikiz=('gozl', 'ayna') if S == 'r' else None)
bilek = lambda c: np.dot(c * [np.sign(c[0]), 1, 1] - J['hand_l'], J['hand_l'] - J['lowerarm_l']) > -.012
for S, x in (('l', 1), ('r', -1)):
    h = g.bolum(m, V, 'body', lambda c: abs(c[0]) > .3 and bilek(c) and c[0] * x > 0, 'el' + S); g.boya(g.alt(h), ten); boyat(h, ('#4a1626', lambda v: np.max([ss(.052, .034, np.linalg.norm(v - uclar[S.upper(), f], axis=1)) for f in range(1, 6)], 0)), ('#c4a39c', lambda v: .5 * ss(.10, .04, np.min([np.linalg.norm(v - uclar[S.upper(), f], axis=1) for f in range(1, 6)], 0)))); pn = np.cross(uclar[S.upper(), 3] - J['hand_' + S], uclar[S.upper(), 2] - uclar[S.upper(), 5]); ekle('el' + S, h, 140, onem=1.3, kafes=.005, yum=0, lod=(.42, .12), ac_=('iki', pn), ikiz=('ell', 'ayna') if S == 'r' else None)
# --- korse: boğaza kadar kapalı üst, önü ipli ---
ust = g.bolum(m, V, 'helper-tights', lambda c: c[2] > 1.05 and not bilek(c) and c[2] < J['neck'][2] + .05, 'korse'); g.sisir(ust, lambda v: .008 + .006 * ss(.2, .3, abs(v[:, 0]))); g.boya(g.alt(ust), kad); uygula_mod(ust); KB = g.agac(ust)
def onyuz(x, z): q = KB.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))[0]; return np.array(q) if q else np.array([x, -.12, z])
bag = []
for i in range(6): z0, z1 = 1.155 + .046 * i, 1.155 + .046 * (i + 1); w0, w1 = .020 + .0045 * i, .020 + .0045 * (i + 1); bag += [boru([onyuz(L(-w0, w1, t) * s_, L(z0, z1, t)) + [0, -.004 - .003 * s_, 0] for t in np.linspace(0, 1, 6)], .0032, 6) for s_ in (1, -1)]
bo = g.boya(topla('bag', bag), iplik); bz = onyuz(0, 1.475) + [0, .004, 0]; yas = lambda v: (v - bz) * [1, .45, 1.15] + bz; br = g.oynat(kubbe('bros', bz, .028, (0, -1, 0), 24, (0, 34, 70)), yas); g.boya(br, cam); g.alt(br); uygula_mod(br); brr = lambda v: np.hypot(v[:, 0] - bz[0], (v[:, 2] - bz[2]) / 1.15) / .028; boyat(br, ('#d8c6a2', lambda v: ss(.70, .78, brr(v))), ('#ff8a7a', lambda v: .8 * np.exp(-(((v[:, 0] - bz[0] + .006) / .006) ** 2 + ((v[:, 2] - bz[2] - .008) / .007) ** 2)))); isit(br, lambda v: .22 * ss(.74, .60, brr(v))); ekle('bros', br, None, 'spine_03', 1.5, .006, gizle(g.oynat(kubbe('bros_d', bz, .0292, (0, -1, 0), 8, (0, 34, 70)), yas)), lod=(1, 0)); boyat(ust, ('#2a1a26', lambda v: ss(.032, .024, np.abs(v[:, 0]) - .06 * (v[:, 2] - 1.15)) * (v[:, 1] < -.05) * ss(1.14, 1.16, v[:, 2]) * ss(1.46, 1.44, v[:, 2]) * .8)); kor_d = kopya(ust, 'korse_d'); uygula_mod(kor_d); dd = kor_d.modifiers.new('d', 'DECIMATE'); dd.ratio = 284 / ucgen(kor_d); dd.use_collapse_triangulate = True; uygula_mod(kor_d); ekle('korse', birlestir([ust, bo], 'korse'), None, onem=.95, kafes=.016, low=gizle(kor_d), lod=(.35, .12), ac_=('iki', (0, 1, 0)))
# --- elbise: yedi uçlu çan ---
BZ, UC = 1.125, 7
def dal(a): return abs((a - pi / 2 + pi / UC) % (2 * pi / UC) - pi / UC) / (pi / UC) # uçta 0, iki uç arasında 1
def elbise(u, v, ince=True):
    a = u * 2 * pi + pi / 2; d = dal(a); si = math.sin(a); s = .55 * (1 - d) ** 1.5 + .45 * (1 - math.sqrt(max(0, 1 - (1 - d) ** 2))); k_no = round(((a - pi / 2) % (2 * pi)) / (2 * pi / UC)) % UC; uz = [.10, -.02, .04, -.05, -.02, .05, .0][k_no]
    boy = L(.72, 1.04 + uz * (1 - d), s); w = v ** 1.15; t = w * boy / 1.10; arka = .5 + .5 * si; r = .108 + L(.180, .205, arka) * (1 - math.exp(-t * L(3.3, 5.4, arka))) + .165 * t ** 2.2; r += (.002 + .046 * t ** .8) * math.cos(UC * (a - pi / 2)) * (1 - .45 * t); r -= .09 * max(0, w - .80) * (1 - d)
    if ince: r += (.0015 + .015 * t) * math.cos(21 * a + 1.3 + 2 * math.sin(a * 2)) + (.007 * t) * math.cos(34 * a + 4 * math.sin(a * 3))
    return (r * 1.04 * math.cos(a), -.040 + .045 * ss(0, .25, t) + .17 * t + .19 * t ** 2 + r * .93 * si, BZ - w * boy)
hi, lo = kumas('elbise', elbise, (196, 56), (28, 8), k=.008, ic_v=.45, ic_lo=(28, 3), mat=kad, ic_mat=astar, yelpaze=2.5); eu, ev, dis = KUM['elbise']; ea = eu * 2 * pi + pi / 2; ed = np.array([dal(a) for a in ea]); ew = ev ** 1.15
dikis = dis * np.exp(-(ed / .035) ** 2) * ss(.10, .16, ew) * (np.sin(ew * 150) > -.35); kenar = dis * np.exp(-((ew - .955) / .010) ** 2)
boyat(hi, ('#4c1628', lambda v: dis * .85 * ss(.42, .95, ew)), ('#7d3142', lambda v: dis * ss(.80, 1.0, ew) * (1 - ed) ** .8), ('#b87b84', lambda v: .8 * ss(.93, 1.0, ew) * ss(.55, .0, ed)), ('#c9a77c', lambda v: .75 * kenar), ('#ff3b55', lambda v: dikis)); isit(hi, lambda v: .16 * dikis)
EZ = []
for ad, a in [('on', -pi / 2), ('sol', pi / 6), ('sag', 5 * pi / 6)]:
    pts = [np.array([rr * math.cos(a) * 1.04, yy + rr * .93 * math.sin(a), zz]) for rr, yy, zz in ((.20, .03, 1.00), (.32, .13, .56), (.42, .32, .10))]; isk.zincir_ekle('etek_' + ad, 'pelvis', [rig.g(p) for p in pts], stiff=.055, damp=.93, grav=.7, wind=.7, yaricap=.12); EZ.append((a % (2 * pi), [f'etek_{ad}{i}' for i in range(2)]))
ekle('elbise', hi, None, zagirlik(isk, EZ, 'pelvis', lambda v: (np.arctan2(v[:, 1] - .03 - .32 * np.maximum(0, 1 - v[:, 2]) ** 1.3, v[:, 0]) % (2 * pi), np.clip((1.04 - v[:, 2]) / .94, 0, 1))), 1.0, .025, lo, lod=(.45, .2))
# --- kuşak: bele üç kat sarılmış ip ---
BX = lambda z: float(np.interp(z, [1.06, 1.10, 1.14, 1.18], [.140, .121, .114, .112]))
ks = [boru([(1.04 * (BX(z) + .008) * math.cos(a), -.040 + .93 * (BX(z) - .016) * math.sin(a), z + .006 * math.cos(a + f)) for a in np.linspace(0, 2 * pi, 40)], .0085, 7, False) for z, f in ((1.108, 0), (1.126, 1.4), (1.143, 2.9))]; kd = cevir('kusak_d', [(1.0, 1.096), (1.09, 1.126), (1.0, 1.155)], 10, f=lambda a, i: (1.0, 0)); g.oynat(kd, lambda v: np.stack([v[:, 0] * 1.04 * (.121 + .008), -.040 + v[:, 1] * .93 * (.121 - .010), v[:, 2]], 1)); ekle('kusak', g.boya(topla('kusak', ks), iplik), None, {'spine_01': .6, 'pelvis': .4}, .7, .014, gizle(kd), lod=(.6, 0))
# --- şapka: yassı geniş siper, alçak tepe, kemik iğne ---
SM = np.array([0, -.048, H[2] + .090]); eg = math.radians(-8) # önü hafif kalkık: klipler başı öne eğiyor
def egil(v): v = np.asarray(v, float) - SM; y, z = v[:, 1].copy(), v[:, 2].copy(); v[:, 1] = y * math.cos(eg) + z * math.sin(eg); v[:, 2] = y * math.sin(eg) + z * math.cos(eg); return v + SM
prof = [(.110, -.010), (.150, -.012), (.250, -.020), (.372, -.034), (.381, -.030), (.381, -.022), (.372, -.017), (.300, -.004), (.220, .004), (.150, .010), (.124, .015), (.116, .030), (.112, .060), (.106, .088), (.096, .098), (.050, .102), (.0, .103)]
sp_ = cevir('sapka', prof, 96, SM, f=lambda a, i: (1.0, (.0030 * math.cos(a * 24) if 1 < i < 10 else 0) + (.012 * math.cos(2 * a) if 2 < i < 8 else .006 * math.cos(2 * a) if i in (2, 8) else 0))); g.boya(g.oynat(sp_, egil), sapM)
def srad(v): q = v - SM; z = -q[:, 1] * math.sin(eg) + q[:, 2] * math.cos(eg); y = q[:, 1] * math.cos(eg) + q[:, 2] * math.sin(eg); return np.hypot(q[:, 0], y), z, np.arctan2(y, q[:, 0])
boyat(sp_, ('#cdb58c', lambda v: ss(.369, .374, srad(v)[0])), ('#a5223a', lambda v: ss(.028, .032, srad(v)[1]) * ss(.062, .058, srad(v)[1]) * (srad(v)[0] < .13)), ('#5b4364', lambda v: .7 * np.exp(-((srad(v)[0] - .335) / .006) ** 2) * (srad(v)[1] > -.028)), ('#5b4364', lambda v: .6 * np.exp(-((srad(v)[0] - .255) / .006) ** 2)))
lp = cevir('sapka_d', [(.112, -.012), (.379, -.036), (.379, -.016), (.122, .013), (.105, .094), (.0, .102)], 22, SM, f=lambda a, i: (1.0, .012 * math.cos(2 * a) if i in (1, 2) else 0)); g.oynat(lp, egil); i0, i1 = egil([SM + [.20, -.10, .075], SM + [-.235, .115, .048]]); igne = topla('igne', [boru([i0 + (i0 - i1) * .09, L(i0, i1, .5), i1], [.0125, .0085, .002], 8)]); g.boya(igne, kemik); boyat(igne, ('#a5223a', lambda v: np.exp(-((np.linalg.norm(v - i0, axis=1)) / .012) ** 2))); igd = seritler('igne_d', [boru([i0 + (i0 - i1) * .085, i1], [.0125, .003], 4)], 2, 4); ekle('igne', igne, None, 'head', .7, .008, gizle(igd), 0, lod=(1, 0)); lod_s = [gizle(g.oynat(cevir(f'sapka_{i}', q_, n_, SM), egil)) for i, q_, n_ in ((1, [(.112, -.012), (.381, -.034), (.379, -.016), (.120, .013), (.105, .094), (.0, .102)], 15), (2, [(.10, -.012), (.383, -.028), (.120, .010), (.105, .098), (.0, .102)], 9))]; ekle('sapka', sp_, None, 'head', .85, .010, gizle(lp), lod=tuple(lod_s))
# --- duvak: şapkanın altından omuza, dirseğe açılan soluk örtü; eteği beş uçlu ---
DZ = [1.02, 1.20, 1.34, 1.44, 1.52, 1.62, SM[2] - .012]; DX = [.45, .425, .37, .285, .205, .172, .185]; DA = [.32, .275, .225, .175, .150, .150, .165]; DO = [.30, .27, .225, .18, .145, .140, .165]; DY = [.04, .03, .02, 0, -.02, SM[1], SM[1]]
def duvak(u, v, ince=True):
    t0 = L(.70, .98, v ** 1.2); a = L(-pi / 2 + t0, 3 * pi / 2 - t0, u); si, co = math.sin(a), math.cos(a); d = abs(u * 4 - round(u * 4)) * 2; uclu = .6 * (1 - d) ** 1.5 + .4 * (1 - math.sqrt(max(0, 1 - (1 - d) ** 2))); ar = max(0, si)
    zt = SM[2] - .012 + .18 * si * math.sin(eg); zb = 1.235 - .035 * ar - uclu * (.075 + .085 * ar ** 2); z = L(zt, zb, v); f = lambda T: float(np.interp(z, DZ, T)); rx, ry = f(DX), f(DA) if si > 0 else f(DO); q = ss(.10, 1, v); k = .042 * q * math.cos(4 * 2 * pi * u) + .005 * math.cos(a * 19) * (1 - q * .5)
    if ince: k += .012 * q * math.cos(8 * 2 * pi * u + .8) + .0055 * math.cos(a * 27 + 2 * math.sin(a * 3)) * (.3 + q)
    return ((rx + k) * co, f(DY) + (ry + k) * si, z)
hd, ld = kumas('duvak', duvak, (170, 44), (17, 7), k=.005, kapali=False, ic_v=.0, ic_lo=(9, 4), mat=duvM, ic_mat=duvM, ic_uv=.5); du, dv, dd_ = KUM['duvak']
boyat(hd, ('#a5938f', lambda v: .65 * ss(.32, .0, dv)), ('#f3ebdf', lambda v: .5 * ss(.45, .9, dv)), ('#8f5a63', lambda v: .8 * (np.exp(-((dv - .955) / .008) ** 2) + .6 * np.exp(-((dv - .925) / .005) ** 2))), ('#b98d90', lambda v: .55 * ss(.93, .95, dv) * (np.sin(du * 420) > .2)))
def duvakw(Vg):
    v = rig.bl(Vg); A = np.zeros((len(v), len(isk.names))); z = v[:, 2]; a = np.arctan2(v[:, 1], v[:, 0]); yan = np.abs(np.cos(a)) ** 1.6; hb = ss(1.44, 1.62, z); kol = .70 * yan * ss(1.46, 1.28, z); A[:, isk.id('head')] = hb; ka = 1 - hb; A[:, isk.id('upperarm_l')] = ka * kol * (v[:, 0] > 0); A[:, isk.id('upperarm_r')] = ka * kol * (v[:, 0] <= 0); A[:, isk.id('neck')] = ka * (1 - kol) * .25; A[:, isk.id('spine_03')] = ka * (1 - kol) * .75; return A
ekle('duvak', hd, None, duvakw, 1.0, .02, ld, lod=(.45, .2))
# --- kol yenleri ---
for S, x in (('l', 1), ('r', -1)):
    A, B = J['lowerarm_' + S], J['hand_' + S]; d = (B - A) / np.linalg.norm(B - A); boy = np.linalg.norm(B - A); w = np.cross(d, [0, 0, 1.0]); w /= np.linalg.norm(w); h = np.cross(w, d)
    def yen(u, v, ince=True, A=A, d=d, w=w, h=h, boy=boy):
        b = u * 2 * pi; alt = max(0, -math.sin(b)) ** 1.6; s = L(.10, 1.02, v); r = L(.050, .092, v ** 1.6) + (.004 * v * math.cos(b * 9) if ince else 0); p = A + d * boy * s + w * r * math.cos(b) * L(1, 1.15, v) + h * r * math.sin(b); return tuple(p + np.array([0, .03 * alt * v, -1.0]) * alt * .36 * max(0, v - .18) ** 1.5 / .74)
    hy, ly = kumas('yen' + S, yen, (60, 24), (9, 5), k=.007, ic_v=.5, ic_lo=(9, 2), mat=kad, ic_mat=astar); yu, yv, yd = KUM['yen' + S]; boyat(hy, ('#54182b', lambda v: yd * .7 * ss(.4, 1, yv)), ('#c9a77c', lambda v: .75 * yd * np.exp(-((yv - .94) / .016) ** 2))); uc = B + np.array([0, .03, -.40]); kk = A + d * boy * .62 + np.array([0, 0, -.05]); isk.zincir_ekle('yen_' + S, 'lowerarm_' + S, [rig.g(kk), rig.g(uc)], stiff=.02, damp=.90, grav=1, wind=.4, yaricap=.0)
    def yw(Vg, S=S, A=A, d=d, boy=boy, w=w, h=h): v = rig.bl(Vg); q = v - A; s = q @ d / boy; dus = -(q - d * (q @ d)[:, None]) @ h; t = ss(.05, .20, dus) * .95; W_ = np.zeros((len(v), len(isk.names))); W_[:, isk.id(f'yen_{S}0')] = t; W_[:, isk.id('lowerarm_' + S)] = 1 - t; return W_
    ekle('yen' + S, hy, None, yw, .8, .015, ly, lod=(.45, .18), ikiz=('yenl', 'ayna') if S == 'r' else None)
# --- saç: iki yandan göğse inen koyu lüleler ---
hs, ls = [], []
for x in (-1, 1):
    for i, (dx, dy, bz, en) in enumerate([(.070, -.128, 1.24, .034), (.086, -.090, 1.17, .042)]): a, b = lule([(x * dx * .55, H[1] + dy + .015, H[2] + .092), (x * (dx + .012), H[1] + dy + .02, H[2] + .04), (x * (dx + .014), H[1] + dy + .02, H[2] - .08), (x * (dx + .024), H[1] + dy - .035, L(H[2] - .1, bz, .55)), (x * (dx + .010), H[1] + dy - .055, bz)], en, .55, (x * .5, -1, 0), R=R, nl=6, sl=4, burgu=.12, dalga=.006); hs += a; ls.append(b)
sh, sl = g.boya(topla('sac', hs), sacM), seritler('sac_d', ls, 6, 4)
def sacw(Vg): z = Vg[:, 1]; A = np.zeros((len(Vg), len(isk.names))); t = ss(J['neck'][2] + .08, J['neck'][2] - .12, z); A[:, isk.id('head')] = 1 - t; A[:, isk.id('spine_03')] = t; return A
ekle('sac', sh, None, sacw, .8, .012, gizle(sl), 0, lod=(.4, 0))
# --- beş ip ---
boylar = [.50, .64, .74, .62, .52]; yay = [(-.05, -.05), (-.01, -.08), (.02, -.03), (.05, .02), (.07, .07)]
def ipcik(i): p = uclar['L', i + 1]; dx, dy = yay[i]; return [p, p + [dx * .6, dy * .6, -boylar[i] * .5], p + [dx, dy, -boylar[i]]]
for ad, i, k, da in (('ip_a', 0, 'thumb_l', .95), ('ip_b', 2, 'fing2_l', .955), ('ip_c', 4, 'fing2_l', .945)): isk.zincir_ekle(ad, k, [rig.g(ipcik(i)[0]), rig.g(ipcik(i)[2])], stiff=0, damp=da, grav=1.2, wind=.5, yaricap=.12)
IK = [dict(ip_a0=1), dict(ip_a0=.35, ip_b0=.65), dict(ip_b0=1), dict(ip_b0=.5, ip_c0=.5), dict(ip_c0=1)]
for i in range(5):
    q = ipcik(i); hi_ = topla(f'ip{i}', [boru(egri(q, 9), .0070, 6), disa(g.tutam([q[2] + [0, 0, .014], q[2] + [0, 0, -.018], q[2] + [0, 0, -.064]], .021, 1, 8, .05, .5))]); lo_ = seritler(f'ip{i}_d', [boru(egri(q, 3), .0085, 4, False), boru([q[2] + [0, 0, .016], q[2] + [0, 0, -.018], q[2] + [0, 0, -.066]], [.004, .0235, .0015], 4, False)], 3, 4); g.boya(hi_, cam)
    def iw(Vg, p=uclar['L', i + 1], q=IK[i], k='thumb_l' if i == 0 else 'fing2_l'):
        v = rig.bl(Vg); t = np.clip((p[2] - v[:, 2]) / .03, 0, 1); A = np.zeros((len(v), len(isk.names)))
        for b, w in q.items(): A[:, isk.id(b)] = t * w
        A[:, isk.id(k)] = 1 - t; return A
    isit(hi_, lambda v: .35); l1 = topla(f'ip{i}_1', [boru([q[0], q[2]], .010, 3, False), boru([q[2] + [0, 0, .016], q[2] + [0, 0, -.018], q[2] + [0, 0, -.066]], [.002, .023, .002], 3, False)]); ekle(f'ip{i}', hi_, None, iw, .5, .006, gizle(lo_), 0, lod=(gizle(l1), 0), ikiz=('ip0', 'ayni') if i else None)
print('kuruldu', round(time.time() - T0, 1), 'parca', len(P), 'kemik', len(isk.names))
if KIP == 'bak':
    a = sys.argv[2] if len(sys.argv) > 2 else 'cg_out/c1'; sahne.goster(a + '.png', center=(0, 0, .95), size=2.05, views=(0, 40, 90, 180), res=(400, 640), samples=8)
else:
    body = m.part('body')[0]; k = Kar('cadi', isk, (rig.g(V[body]), rig.mh_agirlik(m, isk)[body]))
    for ad, o, t, q in P: k.parca(ad, o, t, **q)
    if KIP == 'hizli': k.hizli(lods=(1, .42, .15))
    elif KIP == 'lod': k._uv()
    else: k.pisir(*((512, 1, 10) if KIP == 'taslak' else (512, 2, 20)), poz=Poz(isk, 'levitate-idle', .3, {'ip_a': (0, 0, -1), 'ip_b': (0, 0, -1), 'ip_c': (0, 0, -1), 'yen_l': (0, 0, -1), 'yen_r': (0, 0, -1)}))
    if KIP != 'hizli': k.yaz(lods=(1, .42, .15), ek=dict(ip=[rig.g(ipcik(i)[2]).round(4).tolist() for i in range(5)], ipKemik=['ip_a0', 'ip_b0', 'ip_b0', 'ip_c0', 'ip_c0']))
print('sure', round(time.time() - T0, 1))
