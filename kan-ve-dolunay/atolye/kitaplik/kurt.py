"""Kurt adam kalıbı: kaslı gövde + kurt kafası + dikey tabanlı (digitigrade) bacak + kürk tutamları.
  k = Kurtadam(boy=2.0, kas=1.0); k.govde -> yüksek ayrıntılı gövde nesnesi, k.kafa(...), k.kurk(...), k.yele(...)
Uzay: Blender (z yukarı, karakter -y'ye bakar, sol eli +x). Bacak pozu: klip yazarken islev=digi"""
import bpy, math, numpy as np
import rig, giysi as g, sahne
from mh import MH
from pisir import uygula_mod, yaz_ag
from mathutils import Vector, noise
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
class Kurtadam:
    def __init__(s, boy=1.88, kas=1.0, kilo=.55, omuz=1.0, kol=1.0, ayak=1.55, el=1.0, ek=(), boylar=None, kallar=None, kay=None, height=.7, ideal=.6):
        """boylar/kallar/kay: rig.oranla çarpanları (GORSEL.md 2.1 tablosu). boy: baş dahil dik boy (m)"""
        m = s.m = MH().macro(muscle=kas, weight=kilo, height=height, ideal=ideal)
        for n, w in [('torso/torso-vshape-incr', .9 * omuz), ('torso/torso-muscle-dorsi-incr', omuz), ('torso/torso-muscle-pectoral-incr', .6), ('armslegs/#-upperarm-muscle-incr', .8 * kol), ('armslegs/#-upperarm-shoulder-muscle-incr', omuz), ('armslegs/#-lowerarm-muscle-incr', kol), ('armslegs/#-lowerarm-fat-incr', .4 * kol), ('armslegs/#-hand-scale-incr', el), ('armslegs/#-hand-fingers-length-incr', .8 * el), ('armslegs/#-upperleg-muscle-incr', .7), *ek]: m.target(n, w)
        m.ground()
        if boylar or kallar or kay: rig.oranla(m, boylar, kallar, kay)
        m.ground(); V = m.verts(); m.v *= boy / V[m.part('body')[0]][:, 2].max(); m.ground(); r = m.rig(); W = m.weights()
        # ayak tarağını uzat: bilekten parmak köküne kadar esner, parmaklar kayar (x yan, y yukarı, z öne; dm)
        for S in 'LR':
            a, b = [np.array(r[f'{n}.{S}'][0]) for n in ('foot', 'toe3-1')]; w = np.zeros(len(m.v))
            for n in ['foot'] + [f'toe{i}-{j}' for i in range(1, 6) for j in range(1, 4)]:
                for v, x in W.get(f'{n}.{S}', []): w[v] += x
            y0, y1 = -a[1] * 10, -b[1] * 10; z = m.v[:, 2]; t = np.clip((z - y0) / (y1 - y0), 0, 1); m.v[:, 2] += w * t * (y1 - y0) * (ayak - 1); cx = a[0] * 10; m.v[:, 0] += w * (m.v[:, 0] - cx) * .22 * t
        m.ground(); s.V = m.verts(); s.isk = rig.insan(m); s.J = {n: rig.bl(s.isk.J[i]) for i, n in enumerate(s.isk.names)}; s.A = rig.mh_agirlik(m, s.isk); s.body = m.part('body')[0]; s.p = []; s.R = np.random.default_rng(7)
    def taban(s): return rig.g(s.V[s.body]), s.A[s.body]
    def govde_ag(s, sis=.010, alt=1):
        """boyundan aşağısı, kürk payı kadar şişmiş; pençe parmakları dahil"""
        o = g.bolum(s.m, s.V, 'body', lambda c: c[2] < s.J['neck'][2] + .06, 'govde'); g.sisir(o, lambda v: sis * (1 - .75 * ss(.0, .10, np.abs(v[:, 0]) - abs(s.J['hand_l'][0])) - .5 * ss(.10, .0, v[:, 2]))); s.govde = g.alt(o, alt); return o
    # ---- kafa ----
    def kafa(s, olcek=1.0, burun=1.0, ac=8, kulak=1.0, ofs=(0, -.035, .015)):
        """kurt kafası: (kafatası, alt çene, kulaklar, gözler, burun, dişler) nesneleri. ac: çenenin bağlama duruşundaki açıklığı (derece)"""
        H = s.J['head'] + np.array(ofs); k = olcek; P = lambda x, y, z: (H[0] + x * k, H[1] + y * k, H[2] + z * k); E = lambda n, c, r, d=(0, 0, 0): g.elips(n, P(*c), tuple(a * k for a in r), d, 28); b = burun; O = []
        def tup(n, kes, seg=18): # kesitlerden gövde: (y, z, yarı en, yarı boy, köşelilik)
            VV, FF = [], []
            for y, z, w, h, q in kes:
                for i in range(seg): a = i / seg * 2 * math.pi; c, d = math.cos(a), math.sin(a); u = (abs(c) ** q) * math.copysign(1, c); v = (abs(d) ** q) * math.copysign(1, d); VV.append(P(u * w, y, z + v * h))
            for j in range(len(kes) - 1):
                for i in range(seg): FF.append((j * seg + i, (j + 1) * seg + i, (j + 1) * seg + (i + 1) % seg, j * seg + (i + 1) % seg))
            FF.append(tuple(range(seg))); FF.append(tuple(range((len(kes) - 1) * seg, len(kes) * seg))[::-1]); return sahne.ag(n, VV, FF)
        O += [E('a', (0, .005, .075), (.080, .110, .074)), E('b', (0, .060, .040), (.074, .085, .080)), tup('m', [(-.040, .044, .070, .062, .9), (-.085, .042, .058, .056, .82), (-.130 * b, .036, .049, .047, .75), (-.185 * b, .030, .043, .039, .70), (-.232 * b, .027, .039, .034, .72), (-.258 * b, .026, .029, .026, .85)])]
        for x in (-1, 1): O += [E('k', (x * .038, -.070, .092), (.036, .044, .019), (20, x * 30, x * -14)), E('z', (x * .062, -.040, .050), (.026, .050, .022), (0, x * 12, x * 10)), E('y', (x * .058, -.010, .026), (.040, .070, .050)), E('c', (x * .052, .055, .0), (.052, .075, .075)), E('d', (x * .031, -.200 * b, .012), (.017, .052, .024))]
        O += [E('e', (0, .075, -.045), (.082, .085, .11)), E('f', (0, .02, -.03), (.062, .07, .06))]
        kt = g.voksel(O, .0052 * k, 5, 'kafatasi'); goz = [P(x * .0415, -.098, .071) for x in (-1, 1)]
        def oy(V): # göz çukuru, alın oluğu, hırlama kırışıkları
            V = V.copy(); L = (V - np.array(P(0, 0, 0))) / k; sx = np.abs(L[:, 0])
            for c in goz: d = np.linalg.norm((V - c) / k * [1, .8, 1.25], axis=1); V += np.outer(np.exp(-(d / .021) ** 2) * .013 * k, [0, 1, -.1])
            V[:, 2] -= np.exp(-(sx / .010) ** 2) * ss(-.20, -.08, L[:, 1]) * ss(.02, -.05, L[:, 1]) * ss(.05, .09, L[:, 2]) * .007 * k; w = ss(.012, .030, sx) * ss(-.235 * b, -.16, L[:, 1]) * ss(-.085, -.12, L[:, 1]) * ss(.030, .052, L[:, 2]); V[:, 2] += w * np.sin(L[:, 1] * 330 + sx * 160) * .0030 * k; return V
        g.oynat(kt, oy); a = math.radians(ac); cy, cz = .012, -.012 # çene menteşesi
        def don(V): V = np.asarray(V); L = V - np.array(P(0, cy, cz)); y, z = L[:, 1].copy(), L[:, 2].copy(); L[:, 1] = y * math.cos(a) - z * math.sin(a); L[:, 2] = y * math.sin(a) + z * math.cos(a); return L + np.array(P(0, cy, cz))
        cn = tup('cene', [(.030, -.024, .052, .036, .9), (-.040, -.026, .050, .034, .82), (-.110 * b, -.022, .039, .026, .75), (-.180 * b, -.017, .033, .021, .72), (-.228 * b, -.013, .024, .015, .85)]); cn = g.voksel([cn], .0052 * k, 2, 'cene'); g.oynat(cn, don); dis, F, n0 = [], [], 0
        def dist(c, boy, r, yon, cene=False):
            nonlocal n0; v, f = g.tutam([P(*c), P(c[0] * 1.02, c[1] - .003, c[2] + yon * boy * .55), P(c[0] * .96, c[1] + .004, c[2] + yon * boy)], r * k, .9, 6, .06, .95); v = don(np.array(v)) if cene else np.array(v); dis.append(v); F.extend([tuple(i + n0 for i in q) for q in f]); n0 += len(v)
        for x in (-1, 1):
            dist((x * .029, -.226 * b, .002), .046, .0070, -1); dist((x * .024, -.212 * b, -.006), .036, .0062, 1, True)
            for i in range(6): t = i / 5; dist((x * g_l(.034, .046, t), (-.205 + .115 * t) * b, .000 - .006 * t), .019 - .004 * abs(t - .4), .0060, -1); dist((x * g_l(.027, .039, t), (-.190 + .115 * t) * b, -.004 - .002 * t), .015, .0055, 1, True)
            for i in range(2): dist((x * (.006 + .011 * i), -.248 * b, .004), .012, .0050, -1)
        ds = sahne.ag('disler', np.concatenate(dis), F); kl = []
        for x in (-1, 1):
            h = .130 * kulak; c0 = np.array([x * .056, .012, .108]); uc = np.array([x * .098, .052, .108 + h]); V, Fk = [], []; nu, nv = 9, 9
            for j in range(nv):
                v = j / (nv - 1); w = .045 * (1 - v) ** .80 * (1 + .35 * math.sin(math.pi * min(1, v * 1.35))) + .001; c = c0 * (1 - v) + uc * v + np.array([x * .014 * math.sin(math.pi * v), 0, 0])
                for i in range(nu): u = i / (nu - 1) * 2 - 1; V.append(P(c[0] + u * w, c[1] + (1 - u * u) * w * .75 - .012 * (1 - v) + x * u * w * .35, c[2]))
            for j in range(nv - 1):
                for i in range(nu - 1): q = (j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i); Fk.append(q)
            e = sahne.ag('kulak', V, Fk); g.kalin(e, .009 * k, 0); g.alt(e, 1); kl.append(uygula_mod(e))
        bn = E('burun', (0, -.262 * b, .044), (.0245, .019, .0170)); gz = [g.elips('goz', c, (.0150 * k, .0110 * k, .0080 * k), (0, x * -24, x * 16), 16) for c, x in zip(goz, (-1, 1))]; s.H = np.array(P(0, 0, 0)); s.kk = k
        return dict(kafatasi=kt, cene=cn, kulak=kl, goz=gz, burun=bn, dis=ds)
    # ---- kürk ----
    def yon(s, V):
        """kürkün aktığı yön (gövde boyunca aşağı ve arkaya, kolda ele, kafada buruna ters)"""
        V = np.asarray(V, float); D = np.tile([0, .18, -1.0], (len(V), 1)); J = s.J
        for S, x in (('l', 1), ('r', -1)):
            a, b, c = J['upperarm_' + S], J['lowerarm_' + S], J['hand_' + S]; d1, d2 = (b - a) / np.linalg.norm(b - a), (c - b) / np.linalg.norm(c - b); t = ss(abs(a[0]) - .02, abs(a[0]) + .05, V[:, 0] * x); q = ss(-.03, .03, ((V - b) @ (d1 + d2)))[:, None]; D = D * (1 - t[:, None]) + (d1 * (1 - q) + d2 * q + [0, .12, 0]) * t[:, None]
        h = ss(J['neck'][2] - .02, J['neck'][2] + .06, V[:, 2])[:, None]; D = D * (1 - h) + np.array([0, .75, -.65]) * h; f = ss(J['head'][2] - .02, J['head'][2] + .02, V[:, 2])[:, None]; D = D * (1 - f) + np.array([0, 1.0, .06]) * f; return D
    def kurk(s, o, adet, boy, en, name='kurk', kalk=.30, seg=4, olasi=None, sac=.35, uc=.06, kenar=4, tohum=1, boyf=None):
        """yüzeye tutam ek. boy/en: metre (sayı ya da aralık). kalk: yüzeyden kalkma. olasi: f(V)->0..1 nerede, ne sıklıkta. boyf: f(V)->boy çarpanı"""
        R = np.random.default_rng(tohum); uygula_mod(o); me = o.data; me.calc_loop_triangles(); V = yaz_ag(o); T = np.array([t.vertices[:] for t in me.loop_triangles]); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1); n /= ar[:, None] + 1e-12; w = ar * (olasi((a + b + c) / 3) if olasi else 1); i = R.choice(len(T), adet, p=w / w.sum()); u, v = R.random((2, adet)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; Pp = a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None]; N = n[i]; D = s.yon(Pp) + R.normal(size=(adet, 3)) * sac * .5; D -= N * (D * N).sum(1, keepdims=True); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-9; B = R.uniform(*boy, adet) if hasattr(boy, '__len__') else np.full(adet, boy); B = B * (boyf(Pp) if boyf else 1); E = R.uniform(*en, adet) if hasattr(en, '__len__') else np.full(adet, en); L = []
        for p, d, nn, l, e in zip(Pp, D, N, B, E): L.append(g.tutam([p - nn * .004 + d * l * t + nn * l * kalk * (t * 1.15 - .55 * t * t) for t in np.linspace(0, 1, seg)], e, .45, kenar, uc, .85, 0, nn))
        return g.tutamlar(name, L, np.tile(np.repeat(np.linspace(0, 1, seg), kenar), adet), (seg, kenar))
    def indir(s, o, tris, sis=0.0, name=None):
        """düşük çokgen kopya: şişir + sadeleştir (tutamlı yüksek modelin altlığı)"""
        from pisir import kopya, ucgen; q = kopya(o, name or o.name + '_d'); uygula_mod(q); g.sisir(q, sis) if sis is not None else None; d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / ucgen(q)); d.use_collapse_triangulate = True; uygula_mod(q); return q
    def birlestir(s, objs, name):
        """nesneleri malzemeleriyle tek nesnede topla"""
        from pisir import sec
        for o in objs: uygula_mod(o)
        sec(objs, objs[0]); bpy.ops.object.join(); objs[0].name = name; return objs[0]
    def pence(s, el=True, ayak=True, boy=.045, kalin=.0085):
        """el ve ayak pençeleri: (yan, 'el'|'ayak', nesne)"""
        r = s.m.rig(); O = []
        for S, x in (('l', 1), ('r', -1)):
            for tur, ok in (('el', el), ('ayak', ayak)):
                if not ok: continue
                q = []
                for f in range(1, 6):
                    kb = f'finger{f}-3.{S.upper()}' if tur == 'el' else (f'toe{f}-3.{S.upper()}' if f > 1 else f'toe1-2.{S.upper()}'); a, b = [np.array(z) for z in r[kb][:2]]; d = (b - a) / (np.linalg.norm(b - a) + 1e-9); u = np.array([0, 0, 1.0]); w = kalin * (1 if f > 1 else 1.15); q.append(g.tutam([b - d * .012 + u * .003, b + d * boy * .35 + u * .006, b + d * boy * .75 - u * boy * .10, b + d * boy * .95 - u * boy * .55], w, .8, 6, .05, .95))
                O.append((S, tur, g.tutamlar(tur + 'pence' + S, q)))
        return O
def g_l(a, b, t): return a + (b - a) * t
def digi(aci=52, one=.15):
    """insan bacağını kurt bacağına çevir: parmak ucu basar, topuk havada. klip.yaz(..., islev=digi()) ile kullanılır"""
    def f(RQ, RP, isk):
        k = isk.k; J = np.array(isk.J); B = np.array(isk.B); i = isk.id; o = isk.oran(); src = k.rp
        for S in 'lr':
            t, c, a, b = i('thigh_' + S), i('calf_' + S), i('foot_' + S), i('ball_' + S); H, K, A, T0 = RP[:, t], RP[:, c], RP[:, a], RP[:, b]; la, lb, lc = np.linalg.norm(J[c] - J[t]), np.linalg.norm(J[a] - J[c]), np.linalg.norm(J[b] - J[a]); ls = np.linalg.norm(src[k.id['ball_' + S]] - src[k.id['foot_' + S]]) * o
            d0 = (T0 - A) / lc; T = A + d0 * ls; yan = rig.qrot(RQ[:, a], rig.qrot(rig.qinv(B[a]), np.cross([0, 1.0, 0], J[b] - J[a]))); yan /= np.linalg.norm(yan, axis=1, keepdims=True); q = np.stack([rig.qaxis(y, aci) for y in yan]); dm = rig.qrot(q, d0); A2 = T - dm * lc; h = A2 - H; D = np.linalg.norm(h, axis=1); mx = (la + lb) * .985; f_ = np.minimum(1, mx / D); A2 = H + h * f_[:, None]; h = A2 - H; D = np.linalg.norm(h, axis=1); hn = h / D[:, None]
            one_ = rig.qrot(RQ[:, a], rig.qrot(rig.qinv(B[a]), np.array([0, 0, 1.0]))); po = (K - (H + A) / 2) + one_ * one; po -= hn * (po * hn).sum(1, keepdims=True); po /= np.linalg.norm(po, axis=1, keepdims=True) + 1e-9; x = (la * la - lb * lb + D * D) / (2 * D); y = np.sqrt(np.maximum(la * la - x * x, 1e-6)); K2 = H + hn * x[:, None] + po * y[:, None]
            ark = lambda u, v: np.stack([rig.qfromto(p, r) for p, r in zip(u, v)]); RQ[:, t] = rig.qmul(ark(K - H, K2 - H), RQ[:, t]); RQ[:, c] = rig.qmul(ark(A - K, A2 - K2), RQ[:, c]); RQ[:, a] = rig.qmul(q, RQ[:, a]); RP[:, c], RP[:, a] = K2, A2; RP[:, b] = A2 + rig.qrot(RQ[:, a], rig.qrot(rig.qinv(B[a]), J[b] - J[a]))
        return RQ, RP
    return f
