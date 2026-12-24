"""Ayaz: kurt adam kahraman. Çalıştır: bl/bin/python karakter/ayaz.py [bak ad|pisir]"""
import sys, time, math; sys.path.insert(0, 'bl_lib'); T0 = time.time(); KIP = sys.argv[1] if len(sys.argv) > 1 else 'bak'
import sahne, bpy, numpy as np, giysi as g, kurt, rig; from kurt import ss; from pisir import uygula_mod, yaz_ag
sahne.temiz(); k = kurt.Kurtadam(boy=1.88, kas=1.0, kilo=.6, omuz=1.25, kol=1.1, el=1.15); isk, J, V = k.isk, k.J, k.V; L = lambda a, b, t: a + (b - a) * t; P = []
def ekle(ad, o, tris, bag='oto', onem=1.0, kafes=.012, low=None, yum=1): P.append((ad, o, tris, bag, onem, kafes, low, yum)); return o
kk = dict(puruz=.78, kabart=.0007, olcek=16, kabart_olcek=240, kirli=.6); deriK = g.mal('deriK', '#2a3652', '#394866', **kk); kurK = g.mal('kurK', '#2a3858', '#46587e', uc='#7f97c4', **kk); kurA = g.mal('kurA', '#5c6d8c', '#7f91b0', uc='#c3d2e8', **kk); yeleM = g.mal('yeleM', '#8f9fbd', '#b7c6de', uc='#f6faff', **kk); koyu = g.mal('koyu', '#101116', puruz=.3, kirli=0); pn = g.mal('pn', '#cdbf9f', '#8d7f66', .32, kabart=.0004, olcek=60, kirli=.6); dis = g.mal('dis', '#e4d9bf', '#c9b98f', .28, kirli=.4); goz = g.mal('goz', '#8ff0ff', isima=('#74ecff', 6), kirli=0); agz = g.mal('agz', '#5a1a24', '#7a2632', .4, kirli=.4); deri = g.mal('deri', '#3d2417', '#5a3722', .55, kabart=.0018, olcek=14, kabart_olcek=90, kirli=1.1); metal = g.mal('metal', '#7e8794', '#a9b3c0', .34, metal=.95, kabart=.0010, olcek=26, kabart_olcek=70, kirli=1.2); run = g.mal('run', '#9af4ff', isima=('#7cf0ff', 5), kirli=0); bezM = g.mal('bezM', '#27303c', '#35404f', .9, kabart=.0014, olcek=8, kabart_olcek=160, kirli=.8)
# --- gövde + kürk ---
go = k.govde_ag(.006); low = k.indir(go, 2900, .010, 'govde_d'); g.boya(go, deriK); on = lambda v: ss(.02, -.05, v[:, 1]) * ss(.17, .08, abs(v[:, 0])) * ss(.80, .95, v[:, 2]) * ss(1.62, 1.50, v[:, 2]); el_ = lambda v: 1 - ss(abs(J['hand_l'][0]) - .02, abs(J['hand_l'][0]) + .04, abs(v[:, 0])) * .97; ay = lambda v: .25 + .75 * ss(.02, .10, v[:, 2])
kr = k.kurk(go, 5200, (.050, .085), (.0075, .0115), 'kr', .26, 4, lambda v: el_(v) * ay(v) * (1 - .93 * on(v)), tohum=1); g.boya(kr, kurK); ka = k.kurk(go, 1300, (.045, .075), (.0075, .011), 'ka', .24, 4, lambda v: on(v) + .02, tohum=2); g.boya(ka, kurA); ekle('govde', k.birlestir([go, kr, ka], 'govde'), None, low=low, kafes=.045, onem=1.0)
# --- kafa ---
H = k.kafa(1.14, 1.0, 9); kf = H['kafatasi']; klow = k.indir(kf, 1150, .004, 'kafa_d'); hz = k.H[2]; g.boya(kf, kurK); KZ = lambda v: (v - k.H) / k.kk; kb = k.kurk(kf, 1500, (.030, .052), (.0042, .0064), 'kb', .22, 4, lambda v: ss(-.215, -.10, KZ(v)[:, 1]) * (1 - ss(.02, .0, KZ(v)[:, 2]) * .8), tohum=3, boyf=lambda v: .45 + .75 * ss(-.16, .02, KZ(v)[:, 1])); g.boya(kb, kurK); kc = k.kurk(kf, 700, (.028, .055), (.0042, .0064), 'kc', .24, 4, lambda v: ss(.045, .0, KZ(v)[:, 2]) * ss(-.23, -.12, KZ(v)[:, 1]) + .02, tohum=4, boyf=lambda v: .4 + .9 * ss(-.16, .02, KZ(v)[:, 1])); g.boya(kc, kurA); ekle('kafa', k.birlestir([kf, kb, kc], 'kafa'), None, 'head', 2.2, .030, klow, 0)
cn = H['cene']; g.boya(cn, kurA); ekle('cene', cn, 260, 'jaw', 1.5, .008); g.boya(H['dis'], dis); ekle('dis', H['dis'], 330, lambda v: disw(v), 1.0, .004, yum=0)
def disw(v): z = rig.bl(v); A = np.zeros((len(v), len(isk.names))); q = KZ(z); a = q[:, 2] < .004 - .16 * (q[:, 1] + .0) * 0 - .0; esik = -.012 + (q[:, 1] - .012) * math.tan(math.radians(9)) * -1 * -1 + .012; al = q[:, 2] < esik; A[al, isk.id('jaw')] = 1; A[~al, isk.id('head')] = 1; return A
for i, e in enumerate(H['kulak']): g.boya(e, kurK); ekle(f'kulak{i}', e, 90, 'head', 1.0, .006)
g.boya(H['burun'], koyu); ekle('burun', H['burun'], 80, 'head', .9, .004)
for i, e in enumerate(H['goz']): g.boya(e, goz); ekle(f'goz{i}', e, 56, 'head', 1.0, .003)
# --- pençeler ---
for S, t, o in k.pence(boy=.052, kalin=.0092): g.boya(o, pn); ekle(t + 'pence' + S, o, 210, onem=.7, kafes=.005, yum=0)
# --- yele, dirsek, baldır, yanak tutamları (siluet) ---
by, sr = J['neck'][2], abs(J['upperarm_l'][0]); gv = P[0][1]
def tut(ad, ust, adet, boy, en, kalk, ol, mal_, bag='oto', toh=5, onem=.8):
    hi = k.kurk(ust, adet, boy, en, ad, kalk, 7, ol, .30, .05, 6, toh); lo = k.kurk(ust, adet, boy, en, ad + '_d', kalk, 4, ol, .30, .05, 3, toh); g.boya(hi, mal_); ekle(ad, hi, None, bag, onem, .008, lo, 0)
bos = k.indir(P[0][6], 2600, 0.0, 'yuzey'); bos.hide_render = True; ksr = k.indir(klow, 900, 0.0, 'ksurface'); ksr.hide_render = True
tut('yele', bos, 74, (.15, .24), (.024, .036), .46, lambda v: ss(.0, .05, v[:, 1]) * ss(.17, .05, abs(v[:, 0])) * ss(1.18, 1.42, v[:, 2]) * ss(by + .06, by - .02, v[:, 2]), yeleM, toh=5)
tut('omuzT', bos, 26, (.10, .16), (.018, .026), .42, lambda v: ss(sr - .06, sr, abs(v[:, 0])) * ss(sr + .14, sr + .05, abs(v[:, 0])) * ss(.01, .05, v[:, 1] + (v[:, 2] - 1.42) * .8), kurK, toh=6)
tut('dirsek', bos, 26, (.10, .17), (.014, .021), .34, lambda v: ss(-.02, .05, (np.abs(v) * [1, 0, 0]).sum(1) - abs(J['lowerarm_l'][0])) * ss(.17, .10, (np.abs(v) * [1, 0, 0]).sum(1) - abs(J['lowerarm_l'][0])) * ss(-.02, .03, v[:, 1] - np.interp(abs(v[:, 0]), [abs(J['lowerarm_l'][0]), abs(J['hand_l'][0])], [J['lowerarm_l'][1], J['hand_l'][1]])), kurK, toh=7)
tut('baldir', bos, 28, (.09, .15), (.015, .022), .34, lambda v: ss(.02, .05, v[:, 1] - J['calf_l'][1]) * ss(.12, .22, v[:, 2]) * ss(.62, .50, v[:, 2]), kurK, toh=8)
tut('yanak', ksr, 30, (.08, .15), (.013, .020), .40, lambda v: ss(-.045, .02, KZ(v)[:, 1]) * ss(.035, .06, abs(KZ(v)[:, 0])) * ss(.085, .03, KZ(v)[:, 2]), kurA, 'head', 9)
tut('tepe', ksr, 26, (.10, .17), (.016, .024), .44, lambda v: ss(.03, .07, KZ(v)[:, 1]) * ss(.075, .04, abs(KZ(v)[:, 0])) * ss(-.03, .05, KZ(v)[:, 2]), yeleM, {'head': .6, 'neck': .4}, 10)
tut('gogus', bos, 26, (.10, .16), (.017, .025), .36, lambda v: ss(-.02, -.07, v[:, 1]) * ss(.12, .05, abs(v[:, 0])) * ss(1.36, 1.44, v[:, 2]) * ss(by + .05, by - .02, v[:, 2]), kurA, toh=11)
# --- kuyruk ---
kp = [np.array(q) for q in [(0, .10, 1.00), (0, .22, .90), (0, .32, .72), (0, .38, .52), (0, .40, .34)]]; isk.zincir_ekle('kuyruk', 'pelvis', [rig.g(q) for q in kp], stiff=.10, damp=.90, grav=.35, wind=.3, yaricap=.03)
kb0 = g.voksel([g.elips('q', L(kp[int(t)], kp[min(4, int(t) + 1)], t % 1), (r, r, r * 1.5)) for t, r in [(0, .036), (.5, .046), (1, .056), (1.5, .064), (2, .066), (2.5, .062), (3, .052), (3.5, .038), (4, .022)]], .012, 4, 'kuyruk'); klw = k.indir(kb0, 150, .008, 'kuyruk_d'); g.boya(kb0, kurK); yon0 = k.yon; k.yon = lambda v: np.tile([0, .35, -1.0], (len(v), 1)); kt = k.kurk(kb0, 420, (.07, .12), (.010, .016), 'kt', .32, 4, tohum=12); g.boya(kt, kurK); khi = k.kurk(kb0, 34, (.13, .21), (.020, .030), 'kh', .40, 6, None, .3, .05, 6, 13); klo = k.kurk(kb0, 34, (.13, .21), (.020, .030), 'kl', .40, 4, None, .3, .05, 3, 13); k.yon = yon0; g.boya(khi, yeleM)
def kw(v): z = v[:, 1]; A = np.zeros((len(v), len(isk.names))); s = np.interp(z, [p[2] for p in kp[::-1]], [4, 3, 2, 1, 0]); ids = [isk.id('pelvis')] + [isk.id(f'kuyruk{i}') for i in range(4)]; u = np.clip(s + .5, 0, 3.999); i0 = u.astype(int); f = u - i0; A[np.arange(len(v)), np.array(ids)[i0]] += 1 - f; A[np.arange(len(v)), np.array(ids)[np.minimum(i0 + 1, 4)]] += f; return A
ekle('kuyruk', k.birlestir([kb0, kt], 'kuyruk'), None, kw, .7, .04, klw); ekle('kuyrukT', khi, None, kw, .7, .008, klo, 0)
# --- kemer, önlük, bileklik, kol bandı, çapraz kayış ---
T = V[k.m.part('helper-tights')[0]]; bel = lambda z: (lambda q: (np.ptp(q[:, 0]) / 2, np.ptp(q[:, 1]) / 2, q[:, 1].mean()))(T[(abs(T[:, 2] - z) < .02) & (abs(T[:, 0]) < .3)])
rx, ry, cy = bel(1.03); km = g.yuzey('kemer', lambda u, v: (lambda a: ((rx + .026) * math.cos(a), cy + (ry + .026) * math.sin(a), 1.065 - .075 * v - .014 * math.cos(a + math.pi / 2)))(u * 2 * math.pi), 44, 3, True); g.kalin(km, .012, 1); g.boya(km, deri); ekle('kemer', km, 220, 'pelvis', .9)
tk = g.elips('toka', (0, cy - ry - .040, 1.035), (.050, .016, .046), (0, 0, 0), 20); g.boya(tk, metal); ekle('toka', tk, 130, 'pelvis', .8); tr = g.elips('tokar', (0, cy - ry - .055, 1.035), (.020, .010, .026), seg=12); g.boya(tr, run); ekle('tokar', tr, 50, 'pelvis', .6)
def onluk(ad, yn, gen, boy_, y0):
    f = lambda u, v: ((u - .5) * 2 * gen * (1 - .22 * v) + .010 * math.sin(v * 5), y0 + yn * (.045 + .10 * v ** 1.2) + .014 * math.cos((u - .5) * 14) * v, 1.02 - boy_ * v * (1 - .10 * abs(math.sin(u * 9.4 + yn))))
    o = g.yuzey(ad, f, 22, 14); g.boya(g.alt(g.kalin(o, .008, 0, 1)), deri, bezM); pts = [np.array(f(.5, v)) for v in (.02, .5, 1)]; isk.zincir_ekle(ad, 'pelvis', [rig.g(p) for p in pts], stiff=.08, damp=.90, grav=1, wind=.6, yaricap=.04); low_ = g.yuzey(ad + '_d', f, 6, 7); g.kalin(low_, .010, 0); ia, ib, ip = isk.id(ad + '0'), isk.id(ad + '1'), isk.id('pelvis')
    def w(v): t = np.clip((1.02 - v[:, 1]) / boy_, 0, 1); A = np.zeros((len(v), len(isk.names))); A[:, ip] = 1 - ss(0, .18, t); A[:, ib] = ss(.35, .75, t); A[:, ia] = np.clip(1 - A[:, ip] - A[:, ib], 0, 1); return A
    ekle(ad, o, None, w, 1.0, .014, low_)
onluk('on', -1, .125, .50, cy - ry); onluk('ar', 1, .150, .46, cy + ry - .02)
for S, x in (('l', 1), ('r', -1)):
    a, b = J['lowerarm_' + S], J['hand_' + S]; kl = g.bolum(k.m, V, 'helper-tights', lambda c: c[0] * x > .30 and .42 < np.dot(c - a, b - a) / np.dot(b - a, b - a) < .93, 'bileklik' + S); g.sisir(kl, .022); g.kalin(kl, .010, 1); g.boya(g.alt(kl), deri); ekle('bileklik' + S, kl, 260, 'lowerarm_' + S, .9)
    a, b = J['upperarm_' + S], J['lowerarm_' + S]; bn = g.bolum(k.m, V, 'helper-tights', lambda c: c[0] * x > .22 and .50 < np.dot(c - a, b - a) / np.dot(b - a, b - a) < .72, 'bant' + S); g.sisir(bn, .020); g.kalin(bn, .008, 1); g.boya(g.alt(bn), run if S == 'l' else deri); ekle('bant' + S, bn, 110, 'upperarm_' + S, .6)
print('kuruldu', round(time.time() - T0, 1), 'parca', len(P), 'kemik', len(isk.names))
if KIP == 'bak':
    a = sys.argv[2] if len(sys.argv) > 2 else 'a1'
    for ad, o, t, b, on_, kf, lw, yu in P:
        if lw: lw.hide_render = True
    sahne.goster(a + '.png', center=(0, 0, 1.0), size=2.3, views=(0, 40, 130, 180), res=(460, 700), samples=10); sahne.goster(a + 'b.png', center=tuple(k.H + [0, -.03, .02]), size=.80, views=(0, 45, 100), res=(480, 480), samples=12)
else:
    from pisir import Karakter; kr_ = Karakter('ayaz', isk, k.taban())
    for ad, o, t, b, on_, kf, lw, yu in P: kr_.parca(ad, o, t, b, on_, low=lw, kafes=kf, yumusat=yu)
    kr_.pisir(*((512, 1, 10) if KIP == 'taslak' else (1024, 2, 24)), ao_taban=.62, norm_guc=.55); kr_.yaz(lods=(1, .42, .15))
print('sure', round(time.time() - T0, 1))
