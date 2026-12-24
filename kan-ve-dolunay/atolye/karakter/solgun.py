"""Solgun: kalenin küçük kukuletalı uşağı. Çalıştır: bl/bin/python karakter/solgun.py [siluet|bak|bas|taslak|pisir] [çıktı adı]"""
import sys, time, math; sys.path[:0] = ['bl_lib', 'karakter']; T0 = time.time()
KIP = sys.argv[1] if len(sys.argv) > 1 else 'siluet'; CIK = sys.argv[2] if len(sys.argv) > 2 else 'muh_tmp/solgun'
import sahne, bpy, bmesh, rig, numpy as np, giysi as g; from mh import MH; import kale_ortak as ko; from kale_ortak import L, ss, birim, Boya, malz, isik, gur, Kesit, Figur; from mathutils import Vector
sahne.temiz(); Dn = np.deg2rad; kf = lambda x, a, w: np.exp(-((x - a) / w) ** 2); n_ = lambda *a: np.array(a, float); R_ = lambda *a: list(range(*a))
# ================================================================ beden: büyük baş, ince gövde, uzun kol ve parmak
m = MH().macro(muscle=.32, weight=.14, height=.42, ideal=.2)
for n, w in [('cheek/#-cheek-volume-decr', 1), ('cheek/#-cheek-inner-decr', .9), ('cheek/#-cheek-bones-incr', .9), ('head/head-age-incr', .55), ('head/head-invertedtriangular', .5), ('chin/chin-width-decr', .8), ('chin/chin-height-incr', .4), ('nose/nose-hump-incr', .8), ('nose/nose-point-down', .7), ('nose/nose-scale-vert-incr', .5), ('nose/nose-width2-decr', .4), ('eyes/#-eye-scale-incr', .7), ('eyes/#-eye-bag-incr', .7), ('eyes/#-eye-corner2-down', .3), ('eyebrows/eyebrows-angle-up', .5), ('mouth/mouth-scale-horiz-incr', .5), ('mouth/mouth-upperlip-height-decr', .6), ('mouth/mouth-angles-down', .7), ('ears/#-ear-shape-pointed', 1)]: m.target(n, w)
m.ground(); rig.oranla(m, boy=dict(upperarm=1.12, lowerarm=1.18, hand=1.25, fing1=1.45, neck=1.1), kal=dict(hand=1.2, fing1=1.15, fing2=1.15, thumb=1.15, lowerarm=1.08, thigh=.92, calf=.98, foot=1.12, ball=1.12), kay=dict(neck=(0, -.03, .05), head=(0, -.02, .05)), kafa=1.12); m.ground(); m.v *= 1.77 / m.verts()[m.part('body')[0]][:, 2].max(); m.ground(); isk = rig.insan(m); F = Figur('solgun', m, isk); V, J, ID = F.V, F.J, isk.id
kolW = lambda W, S: W[:, [ID(f'{n}_{S}') for n in ('upperarm', 'lowerarm', 'hand', 'fing1', 'fing2', 'thumb')]].sum(1); bacW = lambda W, S: W[:, [ID(f'{n}_{S}') for n in ('thigh', 'calf', 'foot', 'ball')]].sum(1)
H, N_ = J['head'], J['neck']; arka = lambda u: Dn(90) + 2 * np.pi * np.asarray(u, float); on_ = lambda a: np.abs((np.asarray(a) - Dn(270) + np.pi) % (2 * np.pi) - np.pi)
GB = ko.agac_sec(m, V, isk, lambda W, C: (kolW(W, 'l') + kolW(W, 'r') < .5) & (C[:, 2] < 1.50)); Z0, Z1 = .84, 1.42; GK = Kesit(GB, [(0, .045, Z0), (0, .025, 1.0), (0, .005, 1.2), (0, -.03, Z1)], (1, 0, 0), uz=.36, sinir=.17, yumusak=1.6); gz = lambda z: (np.asarray(z, float) - Z0) / (Z1 - Z0)
# ================================================================ malzeme
KUM, KUM2, ALT, ALT2, IC, KIZIL, TEN, TEN2, TENK, SARGI, KEMIK, KEMIKK, CELIK, CELIK2, DERI = '#33232c', '#42303b', '#4b4042', '#5b4f4e', '#1d151b', '#a5182b', '#bfafa5', '#a08e86', '#6b545c', '#a08d79', '#eadfcb', '#8a7358', '#868ca0', '#d5dae6', '#4b3428'
mKum = malz('kumas', .0014, 110, .50, .12); mTen = malz('ten', .0006, 140, .55, .08); mMet = malz('metal', .0006, 90, .55, .10); mKem = malz('kemik', .0010, 60, .50, .10); mCam = malz('cam', 0, 60, 0, .05, isima='#ff2438')
def kumas(P, N, a=KUM, b=KUM2, t=7): return Boya(P, a, b, .11, t, .88, 0).firca(.20, .05, t).carp(isik(N, .26))
def ten(P, N, t=3, k=1.): return Boya(P, TEN, TEN2, .06, t, .55, 0).carp(np.full(len(P), k)).firca(.10, .03, t).carp(isik(N, .16))
# ================================================================ kukuleta: öne sarkan ağız, arkaya düşen uzun uç
KV = np.array([0, .10, .24, .42, .56, .68, .78, .87, .94, 1]); KY = np.array([-.292, -.258, -.194, -.110, -.040, .040, .108, .150, .164, .160]); KZ = np.array([1.632, 1.638, 1.648, 1.672, 1.712, 1.738, 1.706, 1.622, 1.520, 1.400]); KX = np.array([.122, .146, .160, .152, .122, .086, .062, .047, .037, .016]); KR = np.array([.176, .186, .190, .184, .148, .098, .064, .046, .036, .016]); KT = Dn(np.array([-25, -18, -6, 8, 20, 40, 62, 78, 88, 94]))
def halka_(u, v, olc=1.):
    """kukuleta kesiti: u=0 tepe, açı saat yönünde"""
    th = 2 * np.pi * u; cy, cz, rx, rz, ta = [np.interp(v, KV, q) for q in (KY, KZ, KX, KR, KT)]; c, s = np.cos(th), np.sin(th); X = rx * s * (1 - .42 * np.clip(c, 0, 1) ** 1.5) * (1 + .10 * np.clip(-c, 0, 1) * ss(.5, .1, v)) * olc; q = rz * c * olc; return np.stack([X, cy + q * np.sin(ta), cz + q * np.cos(ta)], -1)
def kuk_kab(u, v): th = 2 * np.pi * u; return .007 * np.cos(th * 5 + v * 16) * ss(.12, .35, v) * ss(1, .8, v) + .005 * np.cos(v * 46 + 1.2 * np.cos(th)) * ss(.5, .7, v) + .005 * kf(v, .012, .014)
def kuk_b(u, v, P, N):
    th = 2 * np.pi * u; B = kumas(P, N).carp(1 + .16 * np.cos(th * 5 + v * 16) * ss(.12, .35, v)); B.kat('#8b796b', ss(.036, .030, v) * .85); B.kat(IC, kf(v, .037, .005) * .7); s_ = np.where(u > .5, u - 1, u) # açık ağız bandı, sırt yaması
    yx, yv = (s_ - .045) / .085, (v - .47) / .095; d = np.maximum(np.abs(yx + .2 * yv), np.abs(yv - .15 * yx)); B.kat('#8f7d78', ss(1.02, .96, d) * .95); B.kat(IC, kf(d, 1.02, .05) * .7); dk = np.minimum(np.abs(np.abs(yx) - .86), np.abs(np.abs(yv) - .86)); B.kat('#d8c9b4', ss(.95, .9, d) * kf(dk, 0, .06) * (np.sin(np.where(np.abs(yx) > np.abs(yv), yv, yx) * 17) > .1) * .8); return B
def bas_w(Vg): z = Vg[:, 1]; A = np.zeros((len(Vg), len(isk.names))); h = ss(H[2] - .13, H[2] - .04, z); A[:, ID('head')] = h; A[:, ID('neck')] = (1 - h) * .5; A[:, ID('spine_03')] = (1 - h) * .5; return A
def dilim(a, b): return lambda u, v: halka_(u, L(a, b, v))
F.izgara('kukuleta', dilim(0, .70), (160, 110), np.arange(16) / 16, np.array([0, .10, .24, .42, .56, .70]) / .70, mKum, lambda u, v, P, N: kuk_b(u, v * .70, P, N), lambda u, v: kuk_kab(u, v * .70), kapali=True, bag=bas_w, onem=.95, kafes=.022, lod=((R_(0, 16, 2), [0, 2, 3, 5]), (R_(0, 16, 2), [0, 3, 5])))
F.izgara('kukuc', dilim(.67, 1), (60, 90), np.arange(6) / 6, [0, .28, .56, .80, 1], mKum, lambda u, v, P, N: kuk_b(u, L(.67, 1, v), P, N), lambda u, v: kuk_kab(u, L(.67, 1, v)), kapali=True, bag='uc', onem=.8, kafes=.016, lod=((R_(0, 6, 2), [0, 2, 4]), (R_(0, 6, 2), [0, 4])))
F.izgara('kukic', lambda u, v: L(halka_(u, np.full_like(v, .004)), np.stack([.072 * np.sin(2 * np.pi * u), np.full_like(u, -.150), 1.640 + .100 * np.cos(2 * np.pi * u)], -1), v[..., None]), (96, 20), np.arange(16) / 16, [0, .5, 1], mKum, lambda u, v, P, N: Boya(P, '#33232d', None, .1, 1, .9).kat('#150f14', ss(0, .45, v)), kapali=True, ic=True, ref=(0, -.25, 1.64), bag='head', onem=.40, kafes=.016, lod=((R_(0, 16, 2), [0, 2]), (R_(0, 16, 2), [0, 2])))
uz = halka_(n_(0.), n_(1.))[0] + [0, -.012, -.014]
F.izgara('boncuk', lambda u, v: uz + np.stack([.024 * np.sin(np.pi * v) * np.cos(2 * np.pi * u), .024 * np.sin(np.pi * v) * np.sin(2 * np.pi * u), .032 * np.cos(np.pi * v)], -1), (24, 14), np.arange(5) / 5, [0, .5, 1], mKem, lambda u, v, P, N: Boya(P, KEMIK, '#d6c7ad', .03, 2, .5).kat(KEMIKK, kf(v, .5, .10) * .6), kapali=True, tepe=True, dip=True, bag='uc_son', onem=1.0, kafes=.006, lod=((R_(0, 5, 2), [0, 1, 2]), None))
# ================================================================ yüz: çökük yanak, koyu göz çukuru, iki küçük diş
GOZ = [V[m.part(f'helper-{s}-eye')[0]].mean(0) for s in 'lr']
yz = g.bolum(m, V, 'body', lambda c: abs(c[0]) < .102 and H[2] - .135 < c[2] < H[2] + .155 and c[1] < H[1] - .035, 'yuz'); ko.agiz_kapat(yz, H, dudak=(-.062, -.005), en=.042); g.uygula_mod(g.alt(yz, 1)); P = ko.yaz_ag(yz); N = g.normaller(yz); q = P - H; sx = np.abs(q[:, 0]); gd = np.min([np.linalg.norm((P - c) * [1, .6, 1.1], axis=1) for c in GOZ], 0); AGZ = -.0325; dz = q[:, 2] - AGZ + .010 * (sx / .026) ** 2 * .5
ten(P, N).kat(TENK, kf(gd, .010, .026) * .75).kat('#3a2530', kf(gd, .010, .014) * .85).kat(TENK, kf(q[:, 2], -.022, .026) * kf(sx, .054, .018) * .7).kat('#6d4550', ss(.010, .004, np.abs(dz)) * ss(.032, .020, sx) * .7).kat('#2c1820', ss(.0036, .0012, np.abs(dz)) * ss(.030, .022, sx)).kat(TENK, kf(np.abs(q[:, 2] - .098 - .005 * np.cos(sx * 60)), 0, .0025) * ss(.05, .03, sx) * .5).kat(TENK, kf(np.abs(q[:, 2] - .116 - .005 * np.cos(sx * 60)), 0, .0025) * ss(.045, .025, sx) * .4).yaz(yz, mTen)
F.ekle('yuz', yz, ko.uv_silindir(ko.indir(yz, 380), (0, H[1] + .02, H[2]), (0, -1, 0)), 'head', 1.75, .008, 0, lod=(110, 26))
for s, c in zip('lr', GOZ):
    r = np.linalg.norm(V[m.part(f'helper-{s}-eye')[0]] - c, axis=1).max(); i_ = g.uygula_mod(g.elips('iris' + s, c + np.array([0, -r * .80, 0]), (r * .68, r * .36, r * .50), seg=12)); P = ko.yaz_ag(i_); d = np.linalg.norm((P - P.mean(0)) / (np.ptp(P, axis=0) / 2 + 1e-9) * [1, 0, 1], axis=1); Boya(P, '#ff141c', None, .1, 1, .2).kat('#8a0810', ss(.45, 1., d) * .8).kat('#ff3420', ss(.45, .2, d) * .7).yaz(i_, mCam); F.ekle('iris' + s, i_, None, 'head', 1.4, .003, 0, tris=32, lod=(8, 4))
for s, x in (('l', 1), ('r', -1)):
    b0 = np.array([x * .0165, H[1] - .1165, H[2] + AGZ + .004]); F.izgara('dis' + s, lambda u, v, b0=b0: b0 + np.stack([.0050 * (1 - v) * np.cos(2 * np.pi * u), .0045 * (1 - v) * np.sin(2 * np.pi * u) - .002 * v, -.0185 * v], -1), (8, 8), np.arange(3) / 3, [0, 1], mKem, lambda u, v, P, N: Boya(P, '#f1e8d6', None, .1, 1, .35), kapali=True, dip=True, ters=None, bag='head', onem=1.2, kafes=.003, lod=(None, None))
# ================================================================ omuz pelerini (panço): lime lime kenar
PV = np.array([0, .30, .65, 1.]); RS, ZS = np.array([.082, .220, .345, .425]), np.array([1.520, 1.492, 1.385, 1.265]); RO, ZO = np.array([.178, .205, .232, .255]), np.array([1.520, 1.420, 1.235, 1.020]); RA, ZA = np.array([.070, .150, .195, .235]), np.array([1.545, 1.480, 1.290, 1.030]); UP = 16
def lime(u, n, tohum): """yırtık kenar: sırayla uzun ve kısa uç, her biri farklı"""; k = np.arange(n + 1); h = np.where(k % 2 == 0, -1., .8) * (.75 + .5 * np.random.default_rng(tohum).random(n + 1)); h[-1] = h[0]; return np.interp(u * n, k, h)
def panco(u, v, ek=0.):
    a = arka(u); c, s = np.cos(a), np.sin(a); ws = np.abs(c) ** 2.2; wn = 1 - ws; f = lambda A, B, C: ws * np.interp(v, PV, A) + wn * np.where(s > 0, np.interp(v, PV, C), np.interp(v, PV, B)); r, z = f(RS, RO, RA), f(ZS, ZO, ZA); k = ss(.2, 1, v); kiv = .022 * np.cos(a * 8) * k; return np.stack([(r + kiv + ek) * c, -.050 + .02 * v + (r + kiv + ek) * s, z + .068 * lime(u, UP, 3) * ss(.66, 1, v)], -1)
def panco_b(u, v, P, N): a = arka(u); B = kumas(P, N, t=9).carp((1.08 - .10 * v) * (1 + .20 * np.cos(a * 8) * ss(.2, 1, v))); B.kat('#2a1c27', ss(.90, 1, v) * .45); B.kat('#8d7a70', (gur(P * [1, 1, .25], .012, 5) > .60) * ss(.84, 1.0, v) * .55); B.kat(IC, kf(v, .80, .012) * (np.sin(u * 300) > 0) * .5); return B
u18 = np.arange(UP) / UP
F.izgara('panco', panco, (216, 90), u18, PV, mKum, panco_b, lambda u, v: .004 * np.cos(arka(u) * 23 + 6 * v) * ss(.3, 1, v), kapali=True, bag='panco', onem=.85, kafes=.026, ref=(0, -.04, 1.2), lod=((R_(UP), [0, 1, 3]), (R_(0, UP, 2), [0, 1, 3])), bol=[0, 4, 8, 12, 16])
F.izgara('pancoic', lambda u, v: panco(u, L(.45, 1, v), -.006), (108, 30), u18, [0, 1], mKum, lambda u, v, P, N: Boya(P, '#2f2230', '#241a24', .1, 3, .9), kapali=True, ic=True, ref=(0, -.04, 1.2), bag='panco', onem=.35, kafes=.026, lod=((R_(0, UP, 2), [0, 1]), None), bol=[0, 8, 16])
# ================================================================ alt gömlek: dizüstü, yırtık etek; kızıl ip kuşak
GV = np.array([0, .08, .18, .34, .48, .73, 1.])
def gomlek(u, v):
    a = arka(u); z = np.interp(v, GV, [1.47, 1.40, 1.27, 1.10, 1.00, .84, .640]); r0 = np.linalg.norm(GK.nokta(gz(np.clip(z, .97, 1.40)), a, .016) - GK.cerceve(gz(np.clip(z, .97, 1.40)))[0], axis=-1) * L(1, .42, ss(1.40, 1.47, z)); k = ss(.98, .66, z); r = r0 * (1 - k) + k * np.hypot(.255 * np.cos(a), .215 * np.sin(a)) + .022 * np.cos(a * 7) * k; z2 = z + .072 * lime(u, 14, 8) * ss(.73, 1, v); c = GK.cerceve(gz(np.clip(z, .97, 1.42)))[0]; return np.stack([r * np.cos(a), c[..., 1] + r * np.sin(a), z2], -1)
def gomlek_b(u, v, P, N): a = arka(u); B = kumas(P, N, ALT, ALT2, 11).carp((1.10 - .28 * v) * (1 + .18 * np.cos(a * 7) * ss(.46, 1, v))); B.kat('#33282c', ss(.88, 1, v) * .55); B.kat('#33282c', kf(v, .48, .05) * .5); B.kat('#7d6b52', ss(.60, .72, gur(P, .045, 8)) * .30); return B
u14 = np.arange(14) / 14
F.izgara('gomlek', gomlek, (168, 120), u14, GV[[0, 1, 2, 4, 5, 6]], mKum, gomlek_b, lambda u, v: .004 * np.cos(arka(u) * 19) * ss(.45, .8, v), kapali=True, bag='etek', onem=.75, kafes=.024, ref=(0, .02, .9), lod=((R_(14), [0, 1, 3, 5]), (R_(0, 14, 2), [0, 1, 5])), bol=[0, 4, 10, 14])
F.izgara('gomlekic', lambda u, v: gomlek(u, L(.70, 1, v)) * [.975, .975, 1], (84, 24), u14, [0, 1], mKum, lambda u, v, P, N: Boya(P, '#33282c', '#281f23', .1, 3, .9), kapali=True, ic=True, ref=(0, .02, .9), bag='etek', onem=.35, kafes=.024, lod=((R_(0, 14, 2), [0, 1]), None), bol=[0, 4, 10, 14])
def ip(u, v): a = arka(u); z = 1.005 - .012 * np.cos(on_(a)); C = GK.cerceve(gz(z))[0]; P0 = GK.nokta(gz(z), a, .030); d = birim(P0 - C); fi = L(100, -100, v); return P0 + d * (.013 * np.cos(Dn(fi)))[..., None] + np.array([0, 0, 1.]) * (.017 * np.sin(Dn(fi)))[..., None]
F.izgara('ip', ip, (140, 16), np.arange(12) / 12, [0, .5, 1], mKum, lambda u, v, P, N: Boya(P, KIZIL, '#82101f', .05, 3, .7).carp(isik(N, .2)).kat('#4c0914', kf((u * 40 + v) % 1, .5, .16) * .7), lambda u, v: .003 * np.cos((u * 40 + v) * 2 * np.pi), kapali=True, bag={'pelvis': .5, 'spine_01': .5}, onem=.8, kafes=.012, lod=((R_(0, 12, 2), [0, 2]), None))
for i, (x0, bo) in enumerate(((.045, .30), (.085, .22))):
    def sark(u, v, x0=x0, bo=bo): w = np.interp(v, [0, .78, .80, 1], [.010, .010, .018, .022]); return np.stack([x0 + (2 * u - 1) * w + .012 * v, -.155 - .055 * v - .004 * (1 - np.abs(2 * u - 1)), 1.000 - bo * v], -1)
    for ad_, ic_ in (('sark', False), ('sarka', True)): F.izgara(f'{ad_}{i}', sark, (8, 40), [0, 1], [0, .5, 1], mKum, lambda u, v, P, N: Boya(P, KIZIL, '#82101f', .05, 3, .7).kat('#4c0914', kf((v * 16) % 1, .5, .16) * (v < .78) * .7 + kf(v, .79, .02)), ref=(0, .3, .9), ic=ic_, bag='ip', onem=.7, kafes=.010, lod=(None if ic_ else ([0, 1], [0, 2]), None))
# ================================================================ kollar, sargı bezi, uzun pençeli eller
r_ = m.rig()
for S, x in (('l', 1), ('r', -1)):
    B_ = ko.agac_sec(m, V, isk, lambda W, C: kolW(W, S) > .35); s0, el, bi = J['upperarm_' + S], J['lowerarm_' + S], J['hand_' + S]; K = Kesit(B_, [s0, L(s0, el, .5), el, L(el, bi, .5), bi], (-x, .25, -.7), uz=.16, sinir=.075, na=48)
    def kol(u, v, K=K): t = L(.0, 1.02, v); return K.nokta(t, 2 * np.pi * u, .004 + .006 * ss(.60, .64, t) * ss(.90, .86, t))
    sg = lambda t: ss(.60, .62, t) * ss(.89, .87, t)
    def kol_b(u, v, P, N): t = L(.0, 1.02, v); B = ten(P, N, 3, .84); B.kat(TENK, kf(t, .507, .05) * .35 + ss(.92, 1.0, t) * .15); s_ = (t * 26 + .8 * np.sin(2 * np.pi * u)) % 1; B.kat('#8f7d6a', sg(t) * .95, .85); B.kat('#5f4e44', sg(t) * (kf(s_, 0, .11) + kf(s_, 1, .11)) * .85); return B
    F.izgara('kol' + S, kol, (72, 110), np.arange(8) / 8, [0, .20, .41, .50, .58, .64, .82, 1], mTen, kol_b, lambda u, v: .003 * sg(L(.0, 1.02, v)) * (1 - kf((L(.0, 1.02, v) * 26 + .8 * np.sin(2 * np.pi * u)) % 1, 0, .15)), kapali=True, bag='oto', onem=.80, kafes=.014, lod=((R_(0, 8, 2), [0, 1, 3, 5, 7], 1.08), (R_(0, 8, 2), [0, 3, 7], 1.25)))
    ust = birim(rig.bl(rig.qrot(isk.B[ID('hand_' + S)], [-x, 0, 0])))  # el sırtı yönü
    for f in range(1, 6):
        p = [np.array(r_[f'finger{f}-{k}.{S.upper()}'][0]) for k in (1, 2, 3)] + [np.array(r_[f'finger{f}-3.{S.upper()}'][1])]; d3 = birim(p[3] - p[2]); PZ = [L(p[0], p[1], -.10), p[1], p[2], p[3], p[3] + d3 * .030 - ust * .004, p[3] + d3 * .058 - ust * .022]; ka = [.0150, .0135, .0118, .0095, .0068, .0008] if f > 1 else [.0165, .0150, .0128, .0105, .0078, .0008]; sv = np.array([0, .30, .55, .72, .86, 1.])
        def parmak(u, v, PZ=PZ, ka=ka, ust=ust): C = np.stack([np.interp(v, sv, [q_[k] for q_ in PZ]) for k in range(3)], -1); T = birim(np.stack([np.interp(v, sv, np.gradient([q_[k] for q_ in PZ])) for k in range(3)], -1)); Y = birim(np.cross(T, ust)); Z_ = np.cross(Y, T); r = np.interp(v, sv, ka) * (1 + .16 * kf(v, .30, .05) + .14 * kf(v, .55, .045)); a = 2 * np.pi * u + np.pi / 2; return C + Y * (r * np.cos(a))[..., None] + Z_ * (r * np.sin(a) * 1.05)[..., None]
        def par_b(u, v, P, N, PZ=PZ): t = ss(.705, .73, v); B = ten(P, N, 5, .90); B.kat(TENK, (kf(v, .30, .035) + kf(v, .55, .03)) * .55 + ss(.6, .70, v) * .35); B.kat('#4a3a3c', t * .95, .4); B.kat('#8a7568', t * ss(.80, 1, v) * .7); return B
        F.izgara(f'par{S}{f}', parmak, (24, 60), np.arange(4) / 4, [0, .30, .55, .74, 1], mTen, par_b, lambda u, v: .0010 * np.cos(v * 90) * kf(v, .42, .3) * (v < .7), kapali=True, dip=True, bag='par' + ('1' if f == 1 else '2') + S, onem=.95, kafes=.006, lod=((R_(0, 4, 2), [0, 2, 4]), ([0, 1, 2], [0, 4]) if f in (2, 4) else None))
    # avuç: bilekten parmak köklerine yassı boru
    ho = birim(J['fing1_' + S] - bi); yanl = birim(np.cross(ho, ust)); pk = [np.array(r_[f'finger{f}-1.{S.upper()}'][0]) for f in (2, 3, 4, 5)]; uzb = np.dot(np.mean(pk, 0) - bi, ho)
    def avuc(u, v, bi=bi, ho=ho, yanl=yanl, ust=ust, uzb=uzb, pk=pk): a = 2 * np.pi * u + np.pi / 4 * 0; ge = np.interp(v, [0, .35, .75, 1], [.030, .040, .050, .047]); ka = np.interp(v, [0, .35, .75, 1], [.026, .027, .025, .016]); c = np.mean(pk, 0); C = bi + ho * (L(-.018, uzb + .012, v))[..., None] + yanl * (np.dot(c - bi, yanl) * v)[..., None] + ust * ((np.dot(c - bi, ust)) * v + .001)[..., None]; return C + yanl * (ge * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .8)[..., None] + ust * (ka * np.sin(a))[..., None]
    def avuc_b(u, v, P, N, yanl=yanl, bi=bi, ust=ust): B = ten(P, N, 5, .88); y_ = (P - bi) @ yanl; B.kat(TENK, kf((y_ / .0235) % 1, .5, .18) * ss(.2, .6, v) * ((N @ ust) > .3) * .45); return B
    F.izgara('avuc' + S, avuc, (60, 40), np.arange(8) / 8, [0, .40, 1], mTen, avuc_b, lambda u, v: .0015 * np.cos(2 * np.pi * u * 9) * ss(.2, .6, v), kapali=True, bag='hand_' + S, onem=.95, kafes=.010, lod=((R_(0, 8, 2), [0, 2]), (R_(0, 8, 2), [0, 2])))
    F.izgara('avuckapak' + S, lambda u, v, av=avuc, ho=ho: av(u, np.ones_like(v)) * (1 - v[..., None]) + av(u, np.ones_like(v)).mean(1, keepdims=True) * v[..., None] + ho * .010 * np.sqrt(v)[..., None], (32, 8), np.arange(8) / 8, [0, 1], mTen, lambda u, v, P, N: ten(P, N, 5).kat(TENK, .3), kapali=True, dip=True, ref=tuple(bi), bag='hand_' + S, onem=.6, kafes=.008, lod=(None, None))
# ================================================================ ince bacak, büyük çıplak ayak
for S, x in (('l', 1), ('r', -1)):
    B_ = ko.agac_sec(m, V, isk, lambda W, C: bacW(W, S) > .5); hp, kn, ay, ba = [J[n + S] for n in ('thigh_', 'calf_', 'foot_', 'ball_')]; K = Kesit(B_, [hp, L(hp, kn, .5), kn, L(kn, ay, .5), ay], (-x, .25, 0), uz=.22, sinir=.095, na=48); bz = lambda z, K=K: np.interp(z, K.C[::-1, 2], K.t[::-1]); BZ = lambda v: L(.80, .070, v)
    def bacak(u, v, K=K, bz=bz, x=x): z = BZ(v); a = 2 * np.pi * u; ond = np.abs((a - Dn(90 if x < 0 else 270) + np.pi) % (2 * np.pi) - np.pi); return K.nokta(bz(z), a, .003 + .010 * kf(z, .525, .035) * kf(ond, 0, .8) + .006 * ss(.13, .15, z) * ss(.30, .28, z))
    sg2 = lambda z: ss(.13, .145, z) * ss(.30, .285, z)
    def bacak_b(u, v, P, N, S=S): z = BZ(v); B = ten(P, N, 3, .82); B.kat(TENK, kf(z, .525, .04) * .40 + ss(.62, .80, z) * .5); B.kat('#6b5a50', ss(.62, .75, gur(P, .035, 6)) * ss(.55, .1, z) * .45); s_ = (z * 30 + .7 * np.sin(2 * np.pi * u)) % 1; B.kat('#8f7d6a', sg2(z) * .95 * (S == 'l'), .85); B.kat('#5f4e44', sg2(z) * (kf(s_, 0, .11) + kf(s_, 1, .11)) * .85 * (S == 'l')); return B
    F.izgara('bacak' + S, bacak, (60, 120), np.arange(8) / 8, [0, .25, .34, .42, .58, .80, 1], mTen, bacak_b, None, kapali=True, bag='oto', onem=.62, kafes=.014, lod=((R_(0, 8, 2), [0, 2, 4, 6], 1.08), (R_(0, 8, 2), [0, 2, 6], 1.25)))
    h = g.bolum(m, V, 'body', lambda c: c[0] * x > 0 and c[2] < .105, 'ayak' + S); q = bmesh.new(); q.from_mesh(h.data); bmesh.ops.holes_fill(q, edges=[e for e in q.edges if e.is_boundary], sides=0); q.to_mesh(h.data); q.free(); g.uygula_mod(g.alt(h, 1)); P = ko.yaz_ag(h); N = g.normaller(h); ten(P, N, 4, .82).kat('#6b5a50', ss(.035, .0, P[:, 2]) * .65 + ss(.60, .75, gur(P, .03, 6)) * .35).kat('#4a3a3c', ss(.012, .018, P[:, 2]) * ss(-.225, -.235, P[:, 1]) * .7).yaz(h, mTen)
    F.ekle('ayak' + S, h, ko.uv_dikis(ko.indir(h, 84), (0, 0, 1)), 'oto', .62, .010, 0, lod=(26, 10))
# ================================================================ hançer (sağ el: uç başparmak yönünde)
eks = birim(np.array([.06, .02, .997])); agz = np.array([0, 1., 0]); agz = birim(agz - eks * (agz @ eks)); O, (Ex, Ey, Ez) = ko.elden(isk, 'hand_r', np.array([-.030, .098, 0]), (agz, np.cross(eks, agz), eks)); elm = lambda x, y, z: O + np.asarray(x, float)[..., None] * Ex + np.asarray(y, float)[..., None] * Ey + np.asarray(z, float)[..., None] * Ez
def bicak(u, v): a = 2 * np.pi * u; z = np.interp(v, [0, .55, .85, 1], [.385, .190, .085, .058]); rx = np.interp(v, [0, .55, .85, 1], [.001, .033, .017, .020]); ry = np.interp(v, [0, .55, .85, 1], [.001, .009, .008, .010]); k = 1 / (np.abs(np.cos(a)) + np.abs(np.sin(a))); return elm(rx * np.cos(a) * k, ry * np.sin(a) * k, z)
F.izgara('bicak', bicak, (32, 60), np.arange(4) / 4, [0, .55, .85, 1], mMet, lambda u, v, P, N: Boya(P, CELIK, '#6f7488', .03, 5, .36, .7).kat('#5a4038', ss(.62, .78, gur(P, .02, 9)) * .5, .7, .2).kat(CELIK2, kf((u * 2) % 1, 0, .16) + kf((u * 2) % 1, 1, .16), .24, .8), kapali=True, tepe=True, bag='hand_r', onem=.9, kafes=.008, keskin=40, lod=((R_(4), [0, 1, 3]), (R_(4), [0, 1, 3])))
def balcak(u, v): s_ = 2 * v - 1; a = 2 * np.pi * u; r = .011 * (1 - .55 * np.abs(s_) ** 1.5); return elm(.052 * s_, r * np.cos(a) * 1.1, .048 + .020 * s_ ** 2 * np.sign(s_) + r * np.sin(a))
F.izgara('balcak', balcak, (20, 40), np.arange(4) / 4, [0, .5, 1], mMet, lambda u, v, P, N: Boya(P, '#6b5a48', '#8a7358', .03, 5, .45, .5), kapali=True, bag='hand_r', onem=.8, kafes=.006, lod=((R_(0, 4), [0, 2]), None))
F.izgara('kabza', lambda u, v: elm(np.interp(v, [0, .75, .78, .92, 1], [.013, .012, .019, .019, .003]) * np.cos(2 * np.pi * u), np.interp(v, [0, .75, .78, .92, 1], [.012, .011, .019, .019, .003]) * np.sin(2 * np.pi * u), L(.050, -.105, v)), (24, 60), np.arange(5) / 5, [0, .76, .92, 1], mMet, lambda u, v, P, N: Boya(P, DERI, '#5c4234', .03, 5, .6).kat('#2f211b', kf((v * 9 + u) % 1, .5, .16) * (v < .75) * .8).kat(KEMIK, ss(.755, .77, v), .5), kapali=True, dip=True, bag='hand_r', onem=.7, kafes=.006, lod=((R_(0, 5, 2), [0, 3]), None))
# ================================================================ zincirler ve ağırlıklar
Z = {}
def zincir(ad, ust, pts, **k): isk.zincir_ekle(ad, ust, [rig.g(np.asarray(p, float)) for p in pts], **k); Z[ad] = (np.array(pts), [ID(f'{ad}{i}') for i in range(len(pts) - 1)])
def yay_agirlik(ad, ust, V_, bas=.0, egri=False):
    """zincir boyunca ağırlık; egri: en yakın halkaya göre (kıvrık zincir), değilse düz izdüşüm"""
    pts, ids = Z[ad]; n = len(ids)
    if egri:
        D = []; 
        for i in range(n): a, b = pts[i], pts[i + 1]; t = np.clip((V_ - a) @ (b - a) / ((b - a) @ (b - a)), 0, 1); D.append((np.linalg.norm(V_ - a - t[:, None] * (b - a), axis=1), i + t))
        d = np.array([q[0] for q in D]); s = np.array([q[1] for q in D])[d.argmin(0), np.arange(len(V_))]
    else: s = np.clip((V_ - pts[0]) @ birim(pts[-1] - pts[0]) / np.linalg.norm(pts[-1] - pts[0]), 0, 1) * n
    A = np.zeros((len(V_), len(isk.names))); w0 = ss(.55, .05 + bas, s); A[:, ID(ust)] += w0; r = 1 - w0; k0 = np.clip(np.floor(s - .5), 0, n - 1).astype(int); fr = np.clip(s - .5 - k0, 0, 1); I = np.arange(len(V_)); A[I, np.array(ids)[k0]] += r * (1 - fr); A[I, np.array(ids)[np.minimum(k0 + 1, n - 1)]] += r * fr; return A
KK = lambda v: np.array([0, np.interp(v, KV, KY), np.interp(v, KV, KZ)])
zincir('uc', 'head', [KK(.66), KK(.78), KK(.90), KK(1.)], stiff=.10, damp=.88, grav=1.0, wind=.6, yaricap=.02)
zincir('pa', 'spine_03', [panco(n_(0.), n_(q_))[0] for q_ in (.30, .66, 1.)], stiff=.26, damp=.88, grav=.6, wind=.6, yaricap=-.05)
ES = [('ol', 35), ('or', 325), ('ar', 180)]  # önden derece: iki ön, bir arka
for ad, d_ in ES: u_ = ((d_ + 180) % 360) / 360; zincir(ad, 'pelvis', [gomlek(n_(u_), n_(q_))[0] for q_ in (.50, .75, .98)], stiff=.09, damp=.90, grav=1, wind=.5, yaricap=.03)
def etek_w(Vg):
    V_ = rig.bl(Vg); a = np.degrees(np.arctan2(V_[:, 1] - .03, V_[:, 0]) - Dn(270)) % 360; W = np.stack([1 / (np.abs((a - d_ + 180) % 360 - 180) + 10) ** 2 for _, d_ in ES], 1); W /= W.sum(1, keepdims=True); A = sum(W[:, k:k + 1] * yay_agirlik(ad, 'pelvis', V_) for k, (ad, _) in enumerate(ES)); ya = np.abs(np.sin(np.radians(a))) ** 1.2 * ss(.96, .74, V_[:, 2]) * .58; A *= 1 - ya[:, None]; sol = V_[:, 0] > 0; A[sol, ID('thigh_l')] += ya[sol]; A[~sol, ID('thigh_r')] += ya[~sol]; ust = ss(1.0, 1.10, V_[:, 2]); A2 = np.zeros_like(A); u2 = ss(1.12, 1.22, V_[:, 2]); u3 = ss(1.22, 1.32, V_[:, 2]); A2[:, ID('spine_01')] = 1 - u2; A2[:, ID('spine_02')] = u2 * (1 - u3); A2[:, ID('spine_03')] = u2 * u3; return A * (1 - ust[:, None]) + A2 * ust[:, None]
def panco_w(Vg):
    """yanlar üst kolla, omuz başı köprücükle, ön göğüsle, arka kendi zinciriyle"""
    V_ = rig.bl(Vg); X, Y, Z3 = V_.T; r = np.hypot(X, Y + .045); c = np.abs(X) / (r + 1e-6); A = np.zeros((len(V_), len(isk.names))); kol = ss(.62, .92, c) * ss(.12, .26, np.abs(X)) * .88; kop = ss(.4, .85, c) * ss(.06, .16, np.abs(X)) * (1 - kol) * .6; sol = X > 0
    for S, w in (('l', sol), ('r', ~sol)): A[w, ID('upperarm_' + S)] = kol[w]; A[w, ID('clavicle_' + S)] = kop[w]
    ger = 1 - kol - kop; ar = ss(.0, .10, Y + .02) * ss(.80, .45, c); B = yay_agirlik('pa', 'spine_03', V_); al = ss(1.30, 1.10, Z3) * .5; G = np.zeros_like(A); G[:, ID('spine_03')] = 1 - al; G[:, ID('spine_02')] = al; return A + (ger * ar)[:, None] * B + (ger * (1 - ar))[:, None] * G
def par_w(S, bas):
    """parmak ağırlığı: kök -> fing1, orta eklemden sonra fing2 (başparmak tek kemik)"""
    def f(Vg):
        A = np.zeros((len(Vg), len(isk.names)))
        if bas: s = np.linalg.norm(Vg - isk.J[ID('thumb_' + S)], axis=1); w = ss(-.002, .016, s); A[:, ID('thumb_' + S)] = w; A[:, ID('hand_' + S)] = 1 - w; return A
        a, b = isk.J[ID('fing1_' + S)], isk.J[ID('fing2_' + S)]; d = birim(b - a); s = (Vg - a) @ d; L_ = np.linalg.norm(b - a); w1 = ss(-.012, .010, s); w2 = ss(L_ - .012, L_ + .012, s); A[:, ID('hand_' + S)] = 1 - w1; A[:, ID('fing1_' + S)] = w1 * (1 - w2); A[:, ID('fing2_' + S)] = w1 * w2; return A
    return f
AGW = {'etek': etek_w, 'uc': lambda Vg: yay_agirlik('uc', 'head', rig.bl(Vg), egri=True), 'uc_son': 'uc2', 'ip': lambda Vg: yay_agirlik('ol', 'pelvis', rig.bl(Vg)), 'panco': panco_w}
for S in 'lr': AGW['par1' + S] = par_w(S, True); AGW['par2' + S] = par_w(S, False)
for p in F.P: p['bag'] = AGW.get(p['bag'], p['bag']) if isinstance(p['bag'], str) else p['bag']
print('kuruldu', round(time.time() - T0, 1), 'parca', len(F.P), 'kemik', len(isk.names))
# ================================================================ çıktı
EK = dict(goz=[np.round(rig.g(c + [0, -.018, 0]), 4).tolist() for c in GOZ], silah=dict(kemik='hand_r', dip=np.round(rig.g(elm(0., 0., -.10)), 4).tolist(), uc=np.round(rig.g(elm(0., 0., .385)), 4).tolist()))
if KIP == 'siluet': k = F.karakter('muh_tmp'); ko.siluet(k, CIK + '_sil.png', (('sal_kos', .1), ('salyuru', .3), ('hancer', 12), ('saldur', .2)), boylar=(230, 60, 30))
elif KIP == 'bak': sahne.goster(CIK + '_bak.png', center=(0, 0, .92), size=2.0, views=(0, 40, 130, 180), res=(470, 640), samples=8)
elif KIP == 'bas': sahne.goster(CIK + '_bas.png', center=tuple(H + [0, 0, .02]), size=.62, views=(0, 40) if len(sys.argv) < 4 else [float(q) for q in sys.argv[3].split(',')], res=(480, 480), samples=8)
else: k = F.karakter('cikti' if KIP == 'pisir' else 'muh_tmp'); k.pisir(*((512, 1, 10) if KIP == 'taslak' else (512, 2, 20))); k.yaz(lods=(1, .42, .15), ek=EK)
print('sure', round(time.time() - T0, 1))
