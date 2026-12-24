"""Pençeli (genç kurt adam) ve kurt komutanı. Kayasırt da buradaki kalıbı kullanır.
Çalıştır: bl/bin/python karakter/penceli.py [bak|taslak|pisir|oran] [penceli|komutan_k]   (bak: yalnız kurar ve üçgen sayar; oran: k_kurtadam değişirse pişirmeden kök yüksekliğini yeniler, kayasirt için de)
Yol: iskelet MakeHuman'dan (kurt.Kurtadam), beden kas kas işaretli uzaklık alanıyla (Alan) kurulur, tüy tutamları serilir,
köşe köşe boyanır, az çokgenli kopyaya pişirilir. Ağırlıklar da kaslardan gelir."""
import sys, time, math, os; KD_ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [KD_ + '/bl_lib', KD_ + '/karakter']
import bpy, numpy as np, sahne, giysi as g, kurt, rig; from kurt import ss; from pisir import Karakter, uygula_mod, yaz_ag, kopya, ucgen, sec
L = lambda a, b, t: np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t; hx = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); X = np.array([1., 0, 0])
birim = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
# ---------------------------------------------------------------- biçim: işaretli uzaklık alanı
class Alan:
    """yuvarlak koni ve elipsoitleri yumuşak birleştirir, yüzeyi ağ olarak verir (Blender uzayı, metre). bag: kemik adı ya da {kemik: pay}"""
    def __init__(s, lo, hi, h): s.lo, s.h = np.array(lo, float), h; s.n = np.ceil((np.array(hi) - s.lo) / h).astype(int) + 1; s.D = np.full(s.n, .2, 'f4'); s.p, s.b = [], []
    def _yer(s, lo, hi, pay):
        a = np.clip(np.floor((np.asarray(lo) - pay - s.lo) / s.h).astype(int), 0, s.n - 1); b = np.clip(np.ceil((np.asarray(hi) + pay - s.lo) / s.h).astype(int) + 1, 1, s.n); ax = [s.lo[i] + s.h * np.arange(a[i], b[i]) for i in range(3)]; return tuple(slice(i, j) for i, j in zip(a, b)), np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    def uygula(s, f, lo, hi, k, tur=1, pay=.05):
        """tur 1: birleştir, -1: oy, 0: kesiştir"""
        sl, P = s._yer(lo, hi, pay + k); d = f(P).astype('f4'); D = s.D[sl]; d = -d if tur == -1 else d; h = np.maximum(k - np.abs(D - d), 0) / k; q = h * h * k * .25; s.D[sl] = np.minimum(D, d) - q if tur == 1 else np.maximum(D, d) + q
    def koni(s, a, b, ra, rb, k=.02, bag=None, tur=1):
        a, b = np.array(a, float), np.array(b, float); f = lambda P: koni_(P, a, b, ra, rb); r = max(ra, rb); s.uygula(f, np.minimum(a, b) - r, np.maximum(a, b) + r, k, tur); s.p.append((f, bag)) if bag and tur == 1 else None; s.b.append(f) if tur == 1 else None
    def elips(s, c, r, eks=None, k=.02, bag=None, tur=1):
        """eks: (z ekseninin yönü, x ekseninin yönü)"""
        c, r = np.array(c, float), np.array(r, float); R = cerceve(*eks) if eks else np.eye(3); f = lambda P: elips_(P, c, r, R); m = np.full(3, r.max()) if eks else r; s.uygula(f, c - m, c + m, k, tur); s.p.append((f, bag)) if bag and tur == 1 else None; s.b.append(f) if tur == 1 else None
    def ag(s, name='alan'):
        """yüzey ağları (surface nets) -> Blender nesnesi"""
        D = s.D; S = D < 0; c = sum(S[i:S.shape[0] - 1 + i, j:S.shape[1] - 1 + j, k:S.shape[2] - 1 + k].astype('i1') for i in (0, 1) for j in (0, 1) for k in (0, 1)); m = (c > 0) & (c < 8); I = np.argwhere(m); no = np.full(m.shape, -1, 'i4'); no[m] = np.arange(len(I)); T, n = np.zeros((len(I), 3)), np.zeros(len(I))
        for e in range(3):
            for u in (0, 1):
                for v in (0, 1):
                    o = np.zeros(3, int); o[(e + 1) % 3], o[(e + 2) % 3] = u, v; q = o.copy(); q[e] = 1; da, db = D[tuple((I + o).T)], D[tuple((I + q).T)]; x = (da < 0) != (db < 0); t = np.where(x, da / np.where(x, da - db, 1), 0); T += (o + t[:, None] * (q - o)) * x[:, None]; n += x
        V = s.lo + s.h * (I + T / n[:, None]); F = []
        for e in range(3):
            a, b = [slice(None)] * 3, [slice(None)] * 3; a[e], b[e] = slice(0, -1), slice(1, None); E = np.argwhere(S[tuple(a)] != S[tuple(b)]); u, v = (e + 1) % 3, (e + 2) % 3; E = E[(E[:, u] > 0) & (E[:, v] > 0) & (E[:, u] < m.shape[u]) & (E[:, v] < m.shape[v])]; ters = S[tuple(E.T)]; q = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)): G = E.copy(); G[:, u] -= du; G[:, v] -= dv; q.append(no[tuple(G.T)])
            q = np.stack(q, 1); q[~ters] = q[~ters][:, ::-1]; F.append(q)
        F = np.concatenate(F); o = hizli_ag(name, V, F[(F >= 0).all(1)]); o['h'] = float(s.h); return o
    def uzak(s, V): """V noktalarının biçime uzaklığı (içeride eksi)"""; return np.min(np.stack([f(V) for f in s.b], 1), 1)
    def agirlik(s, V, isk, gov, kap=.016):
        """köşe ağırlığı: her kasın uzaklığından yumuşak pay (V: Blender uzayı)"""
        D = np.stack([f(V) for f, _ in s.p], 1); W = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, .5) / kap); A = np.zeros((len(V), len(isk.names)))
        for i, (_, b) in enumerate(s.p):
            for n, w in (b if isinstance(b, dict) else {b: 1.}).items():
                if n == 'GOV': A += (W[:, i] * w)[:, None] * gov(V)
                else: A[:, isk.id(n)] += W[:, i] * w
        return A / A.sum(1, keepdims=True)
def cerceve(z, x=(1, 0, 0)): z = birim(np.array(z, float)); x = np.array(x, float); x = birim(x - z * (x @ z)); return np.stack([x, np.cross(z, x), z], 1)
def elips_(P, c, r, R): q = (P - c) @ R; a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1); return a * (a - 1) / np.maximum(b, 1e-9)
def koni_(P, a, b, r1, r2):
    ba = b - a; l2 = ba @ ba; rr = r1 - r2; a2 = l2 - rr * rr; il2 = 1 / l2; pa = P - a; y = pa @ ba; z = y - l2; x2 = ((pa * l2 - y[..., None] * ba) ** 2).sum(-1); y2, z2 = y * y * l2, z * z * l2; k = np.sign(rr) * rr * rr * x2
    return np.where(np.sign(z) * a2 * z2 > k, np.sqrt(x2 + z2) * il2 - r2, np.where(np.sign(y) * a2 * y2 < k, np.sqrt(x2 + y2) * il2 - r1, (np.sqrt(np.maximum(x2 * a2 * il2, 0)) + y * rr) * il2 - r1))
def hizli_ag(name, V, F, smooth=True):
    """numpy dizilerinden ağ (dörtgen ya da üçgen, hepsi aynı kenar sayısında)"""
    F = np.asarray(F, 'i4'); n = F.shape[1]; me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, 'f').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, n, dtype='i4')); me.update(calc_edges=True); me.validate(); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
# ---------------------------------------------------------------- iskelet ve beden
IKI = ((1, 'l'), (-1, 'r'))
class Kurt:
    """iskelet + beden alanı. o: kurt.Kurtadam ayarları, p: kalınlık çarpanları"""
    def __init__(s, o, p):
        s.k = k = kurt.Kurtadam(**o); s.isk, s.J, s.r = k.isk, k.J, k.m.rig(); s.p = p; J = s.J; z = [J[n][2] for n in ('pelvis', 'spine_01', 'spine_02', 'spine_03', 'neck')]; s.Z = lambda t: float(np.interp(t, range(5), z)); s.z = z
    def gov(s, V):
        """gövde köşeleri: omurga boyunca yumuşak geçiş"""
        z, q = V[:, 2], s.z; a = ss(q[1] - .06, q[1] + .04, z); b = ss(q[2] - .045, q[2] + .045, z); c = ss(q[3] - .05, q[3] + .06, z); A = np.zeros((len(V), len(s.isk.names))); b = np.minimum(a, b); c = np.minimum(b, c)
        for n, w in (('pelvis', 1 - a), ('spine_01', a - b), ('spine_02', b - c), ('spine_03', c)): A[:, s.isk.id(n)] = w
        return A
    def kol(s, A, S, x, q, qe):
        J = s.J; o, d, b = [J[n + '_' + S] for n in ('upperarm', 'lowerarm', 'hand')]; u, v = birim(d - o), birim(b - d); on = np.array([0, -1., 0]); on = birim(on - u * (on @ u)); on2 = birim(on - v * (on @ v)); n = lambda m: m + '_' + S
        A.elips(o + u * .045 + on * .004, np.array([.068, .064, .105]) * [q, q, 1], (u, on), .035, {n('upperarm'): .7, n('clavicle'): .3}); A.koni(o + u * .02, d, .050 * q, .036 * q, .03, n('upperarm')); A.elips(L(o, d, .55) + on * .024 * q, (.034 * q, .038 * q, .100), (u, on), .02, n('upperarm')); A.elips(L(o, d, .50) - on * .028 * q, (.033 * q, .038 * q, .120), (u, on), .02, n('upperarm'))
        A.koni(L(o, d, .96), d - on * .036 * q + u * .014, .036 * q, .017 * q, .018, n('lowerarm')); A.elips(L(d, b, .27) + on2 * .004, (.052 * q, .060 * q, .135), (v, on2), .025, n('lowerarm')); A.koni(d, b, .040 * q, .029 * q, .025, n('lowerarm')); A.koni(L(d, b, .35) - on2 * .026 * q, L(d, b, .92) - on2 * .014 * q, .018 * q, .012 * q, .012, n('lowerarm')); A.koni(L(d, b, .40) + on2 * .024 * q, L(d, b, .95) + on2 * .012 * q, .016 * q, .011 * q, .012, n('lowerarm'))
        A.elips(L(d, b, .985), np.array([.034, .027, .036]) * qe, (v, on2), .02, {n('hand'): .5, n('lowerarm'): .5}); s.on2 = getattr(s, 'on2', {}); s.on2[S] = on2
    def el(s, S, x, qe, h=.0034):
        """el ayrı ve sık ızgarada: yakından görünür"""
        J, r = s.J, s.r; U = S.upper(); d, b = J['lowerarm_' + S], J['hand_' + S]; v = birim(b - d); n = lambda m: m + '_' + S; F = {i: [np.array(r[f'finger{i}-{j}.{U}'][0]) for j in (1, 2, 3)] + [np.array(r[f'finger{i}-3.{U}'][1])] for i in range(1, 6)}; T = np.array([p for f in F.values() for p in f] + [L(d, b, .80)]); A = Alan(T.min(0) - .05 * max(1, qe * 1.1), T.max(0) + .05 * max(1, qe * 1.1), h); q = s.p.get('kol', 1); on2 = s.on2[S]
        A.koni(L(d, b, .80), b, .0315 * q, .030 * qe, .02, {n('hand'): .3, n('lowerarm'): .7}); A.elips(b, np.array([.036, .028, .036]) * qe, (v, on2), .02, {n('hand'): .6, n('lowerarm'): .4}); c = np.mean([F[i][0] for i in (2, 3, 4, 5)], 0); en = F[2][0] - F[5][0]; A.elips(L(b, c, .50), (.044 * qe, .0195 * qe, np.linalg.norm(c - b) * .60), (c - b, en), .02, n('hand')); A.elips(L(b, F[1][0], .75), (.019 * qe, .017 * qe, .034 * qe), (F[1][1] - b, X), .018, {n('hand'): .7, n('thumb'): .3})
        sirt = birim(np.cross(en, c - b)); sirt = sirt if sirt[2] > 0 else -sirt; s.sirt = getattr(s, 'sirt', {}); s.sirt[S] = sirt; s.uc = getattr(s, 'uc', {}); s.uc[S] = []
        for i in range(1, 6):
            P = F[i]; t = 1.10 if i == 1 else (.90 if i == 5 else 1.); kb = [n('thumb')] * 3 if i == 1 else [n('fing1'), n('fing2'), n('fing2')]
            if i > 1: A.koni(L(b, P[0], .12) + sirt * .008 * qe, P[0] + sirt * .003 * qe, .0125 * qe, .0150 * qe * t, .010, n('hand'))
            for j in range(3): R = [.0172, .0150, .0134, .0116]; A.koni(P[j], P[j + 1], R[j] * qe * t, R[j + 1] * qe * t, .006, kb[j]); A.elips(P[j] + sirt * .003 * qe, [R[j] * 1.22 * qe * t] * 3, None, .007, kb[j] if j else n('hand')); A.elips(L(P[j], P[j + 1], .5) - sirt * .006 * qe, [R[j] * .92 * qe * t] * 3, None, .008, kb[j])
            s.uc[S].append((P[2], P[3], kb[2], .0116 * qe * t))
        return A
    def bacak(s, A, S, x, q):
        J = s.J; H, K, B, T = [J[n + '_' + S] for n in ('thigh', 'calf', 'foot', 'ball')]; n = lambda m: m + '_' + S; Y = np.array([0, 1., 0]); u, v = birim(K - H), birim(B - K); q0, a_ = q, s.p.get('altbacak', 1.)
        A.elips(L(H, K, .28) + [x * -.004, .008, 0], np.array([.068, .108, .225]) * [q, q, 1], (u + [0, .08, 0], X), .055, {n('thigh'): .8, 'pelvis': .2}); A.koni(L(H, K, .28) - Y * .032 * q, K - Y * .008 + [0, 0, .05], .058 * q, .038 * q, .03, n('thigh')); A.koni(L(H, K, .30) + Y * .046 * q, K + Y * .030 * q, .050 * q, .026 * q, .03, n('thigh')); A.elips(K, (.041 * q, .043 * q, .048), None, .02, {n('thigh'): .5, n('calf'): .5}); A.elips(K - Y * .036 * q, (.022 * q, .018 * q, .028), None, .014, n('calf'))
        q = q0 * a_
        A.elips(L(K, B, .27) + Y * .032 * q, (.040 * q, .046 * q, .110), (v, X), .025, n('calf')); A.koni(K, B, .034 * q, .025 * q, .025, n('calf')); A.koni(L(K, B, .55) + Y * .038 * q, B + Y * .046, .016 * q, .014 * q, .012, n('calf')); A.elips(B + [0, .036, -.012], (.023 * q, .034, .028), None, .016, n('foot')); A.koni(B, T + [0, .012, .014], .030 * q, .034 * q, .02, n('foot')); A.koni(B + [x * .012, -.03, .02], T + [x * .020, .0, .030], .013 * q, .013 * q, .012, n('foot')); A.koni(B + [-x * .012, -.03, .02], T + [-x * .016, .0, .030], .013 * q, .013 * q, .012, n('foot'))
        A.elips(T + [0, -.028, -.004], (.050 * q, .052, .021), None, .015, n('ball')); s.parmak = getattr(s, 'parmak', {}); s.parmak[S] = []
        for i, a in enumerate((-1.5, -.5, .5, 1.5)): e = .012 * abs(a) ** 1.5; p0, p1, p2 = T + [x * a * .024 * q, -.020 + e * .5, .012], T + [x * a * .031 * q, -.068 + e, .016], T + [x * a * .034 * q, -.092 + e, -.002]; A.koni(p0, p1, .020 * q, .0205 * q, .008, n('ball')); A.koni(p1, p2, .0205 * q, .017 * q, .008, n('ball')); s.parmak[S].append((p1, p2))
    def govde(s, h=.007):
        J, p, Z = s.J, s.p, s.Z; q, en, de = p.get('kas', 1), p.get('en', 1), p.get('de', 1); M = np.abs(np.array([J[n] for n in s.isk.names])).max(0); A = s.A = Alan((-M[0] - .22, min(J['hand_l'][1], J['ball_l'][1]) - .42, -.09), (M[0] + .22, .44, s.z[4] + .40), h); N, H, G = J['neck'], J['head'], 'GOV'; sx, sz = abs(J['upperarm_l'][0]), J['upperarm_l'][2]
        A.elips((0, -.002, Z(3.30)), (.142 * en, .128 * de, .190), ((0, -.30, 1), X), .03, G); A.elips((0, -.080 * de, Z(3.10)), (.052 * en, .062 * de, .150), ((0, -.10, 1), X), .04, G); A.elips((0, -.030, Z(3.74)), (.170 * en, .078 * de, .082), None, .05, G)
        A.koni((0, .012, Z(2.6)), (0, .030, Z(.55)), .092 * p.get('bel', 1), .090 * p.get('bel', 1), .05, G); A.elips((0, .036, Z(.15)), (.112 * p.get('bel', 1), .094, .105), None, .05, G); A.elips((0, .012, Z(0) - .095), (.056, .075, .080), None, .045, 'pelvis'); A.elips((0, .070, Z(0) - .030), (.100 * p.get('bel', 1), .066, .120), None, .06, 'pelvis')
        for a, b, ra, rb in (((0, .030, Z(3.95)), (0, .108 * de, Z(3.50)), .046, .036), ((0, .108 * de, Z(3.50)), (0, .092 * de, Z(2.4)), .036, .030), ((0, .092 * de, Z(2.4)), (0, .112, Z(.2)), .030, .034)): A.koni(a, b, ra, rb, .03, G)
        for i in range(11): t = i / 10; z = L(Z(.3), Z(3.75), t); y = np.interp(z, [Z(.2), Z(2.4), Z(3.5), Z(3.95)], [.112, .092 * de, .108 * de, .030]) + .024; A.elips((0, y, z), (.013, .014, .012), None, .012, G) # omur çıkıntıları
        for x, S in IKI:
            c = 'clavicle_' + S; A.elips((x * .074 * en, -.092 * de, Z(3.52)), (.070 * en, .038, .056), ((x * .25, 0, 1), X), .025, {G: .85, c: .15}); A.elips((x * .098 * en, .088 * de, Z(3.62)), (.056 * en, .030, .098), ((x * .22, -.12, 1), X), .022, {G: .55, c: .45}); A.koni((x * .128 * en, .035, Z(3.50)), (x * .064, .060, Z(2.0)), .044 * en, .026, .035, G)
            A.koni((x * .030, .010, Z(4.02)), L((x * .03, .01, Z(4.02)), J['upperarm_' + S], .86) + [0, .012, .006], .044, .036 * q, .03, {c: .6, G: .4}); A.koni((x * .020, -.112, Z(3.80)), J['upperarm_' + S] + [-x * .03, -.022, .022], .014, .016, .016, {c: .7, G: .3}); A.koni((x * .040, -.050, Z(.42)), (x * .092 * p.get('bel', 1), .012, Z(.36)), .016, .022, .030, 'pelvis')
            s.kol(A, S, x, p.get('kol', 1), p.get('el', 1)); s.bacak(A, S, x, p.get('bacak', 1))
        A.uygula(lambda P: P[..., 2] - .003, (-.6, -.7, -.09), (.6, .3, .0), .010, -1, .02) # düz taban
        b = p.get('boyun', 1); A.koni(N + [0, .055, -.045], H + [0, .040, .030], .078 * b, .062 * b, .035, {'neck': .8, G: .2}); A.koni((0, -.075, Z(3.70)), H + [0, .005, -.045], .056 * b, .044 * b, .03, {'neck': .7, G: .3})
        for x, S in IKI: A.koni((x * .022, -.118, Z(3.76)), H + [x * .048, .040, .010], .013 * b, .017 * b, .012, 'neck')
        if s.p.get('ek'): s.p['ek'](s, A)
        return A
# ---------------------------------------------------------------- baş (yerel uzay: ölçek 1 = burun-ense 0.36 m, burun -y, z yukarı)
def bas_alan(h=.0026, b=.94):
    A = Alan((-.13, -.29, -.09), (.13, .16, .20), h); Y = lambda y: y if y > -.07 else -.07 + (y + .07) * b
    A.elips((0, .020, .078), (.073, .094, .064)); A.koni((0, .035, .116), (0, -.066, .100), .034, .028, .03); A.elips((0, .065, .030), (.064, .058, .072), None, .03); A.koni((0, -.058, .080), (0, Y(-.234), .0535), .037, .0205, .03)
    for x in (-1, 1):
        A.koni((x * .016, -.086, .0925), (x * .056, -.046, .1025), .0150, .014, .022); A.koni((x * .046, -.084, .052), (x * .074, .012, .060), .0165, .026, .028); A.koni((x * .026, -.062, .038), (x * .0135, Y(-.222), .0375), .030, .0180, .022); A.elips((x * .0175, Y(-.206), .032), (.0165, .034, .0185), None, .014); A.elips((x * .049, .004, .026), (.033, .054, .052), None, .03)
    A.uygula(lambda P: np.maximum(P[..., 2] - .0150 - .06 * np.clip(-P[..., 1] - .12, 0, 1), P[..., 1] + .042), (-.09, -.29, -.09), (.09, -.042, .02), .006, -1)
    for x in (-1, 1):
        A.koni((x * .0385, -.052, .0150), (x * .0155, Y(-.225), .0225), .0070, .0062, .006); A.elips((x * .0455, -.1040, .0760), (.0170, .020, .0110), ((x * .32, .25, 1), (1, x * -.55, .34 * x * x)), .008, tur=-1)
        for i in range(3): A.koni((x * (.031 - .003 * i), Y(-.122 - .026 * i), .085 - .006 * i), (x * (.0385 - .004 * i), Y(-.146 - .026 * i), .058 - .004 * i), .0028, .0022, .008, tur=-1)
    A.koni((0, -.100, .110), (0, -.050, .134), .005, .004, .014, tur=-1); return A
def cene_alan(h=.0026, b=.94):
    Y = lambda y: y if y > -.07 else -.07 + (y + .07) * b; A = Alan((-.09, -.27, -.09), (.09, .07, .04), h); A.koni((0, -.02, -.026), (0, Y(-.196), -.021), .028, .0175, .02); A.elips((0, Y(-.204), -.020), (.021, .021, .0195), None, .012)
    for x in (-1, 1): A.koni((x * .040, .018, -.010), (x * .0185, Y(-.196), -.013), .026, .0150, .018)
    A.uygula(lambda P: np.maximum(-P[..., 2] - .002, P[..., 1] + .03), (-.09, -.29, -.004), (.09, -.03, .05), .005, -1)
    for x in (-1, 1): A.koni((x * .038, -.045, -.002), (x * .0145, Y(-.205), .0), .0060, .0055, .005)
    return A
def burun_alan(h=.0016, b=.94):
    y0 = -.07 - .18 * b; B = Alan((-.04, y0 - .04, .02), (.04, y0 + .05, .09), h); B.elips((0, y0, .0555), (.0200, .0165, .0155)); B.elips((0, y0 + .010, .040), (.010, .012, .012), None, .01)
    for x in (-1, 1): B.elips((x * .0125, y0 - .006, .0525), (.0110, .0125, .0110), None, .008); B.elips((x * .0118, y0 - .0165, .0515), (.0048, .0075, .0042), ((x * .4, 0, 1), X), .004, tur=-1); B.koni((x * .0150, y0 - .012, .0505), (x * .0205, y0 - .003, .0490), .0025, .002, .004, tur=-1)
    B.koni((0, y0 - .020, .058), (0, y0 - .012, .036), .0015, .0015, .004, tur=-1); return B
def kulak(x, boy, u, v, en=.040, c0=(.054, .020, .112), yon=(.30, .20, 1.), bak=.45, sivri=1.0, kalin=.0105):
    """kulak yüzeyi: u -1..1 yanda, v 0..1 yukarı -> (ön, arka) noktalar"""
    U = birim(np.array([yon[0] * x, yon[1], yon[2]])); F = np.array([math.sin(bak) * x, -math.cos(bak), 0]); F = birim(F - U * (F @ U)); W = np.cross(U, F); w = en * (1 + .28 * np.sin(np.clip(v * 1.5, 0, 1) * math.pi) * (1 - v)) * np.clip(1 - v ** (1.55 * sivri), 0, 1) ** .92
    P = np.array(c0) * [x, 1, 1] + U * (v * boy)[..., None] + W * (u * w)[..., None] + F * (-(1 - u ** 2) * w * .62 + .012 * v ** 2)[..., None]; return P, P - F * (kalin * (1 - u ** 4) * (1 - v * .75))[..., None]
def izgara_yuz(nu, nv, ters=False): q = np.array([(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]); return q[:, ::-1] if ters else q
def koniler(liste, seg, halka):
    """sivri uçlu eğri konileri topla. liste: [(noktalar(t)->(n,3), yarıçap(t), yan(W), üst(N), basıklık)] -> V, F(dörtgen), t, no"""
    t = np.linspace(0, 1, halka); VV, tt, no = [], [], []; a = np.arange(seg) / seg * 2 * np.pi + np.pi / seg
    for i, (f, r, W, N, k) in enumerate(liste): P = f(t); R = r(t); VV.append((P[:, None] + W * (np.cos(a)[None, :, None] * R[:, None, None]) + N * (np.sin(a)[None, :, None] * R[:, None, None] * k)).reshape(-1, 3)); tt.append(np.repeat(t, seg)); no.append(np.full(seg * halka, i))
    f = np.array([(j * seg + q, j * seg + (q + 1) % seg, (j + 1) * seg + (q + 1) % seg, (j + 1) * seg + q) for j in range(halka - 1) for q in range(seg)])[:, ::-1]; return np.concatenate(VV), np.concatenate([f + i * seg * halka for i in range(len(liste))]), np.concatenate(tt), np.concatenate(no)
# ---------------------------------------------------------------- tüy tutamları
def tuyler(P, N, D, boy, en, kalk, seg=5, ken=5, yas=.32, uc=.10):
    """yüzey noktalarına çok sayıda tutam (hepsi birden): V, F, t (dip 0, uç 1), no"""
    n = len(P); D = birim(D - N * (D * N).sum(1, keepdims=True)); W = np.cross(D, N); t = np.linspace(0, 1, seg); C = P[:, None] - N[:, None] * .004 + D[:, None] * (boy[:, None] * t)[..., None] + N[:, None] * (boy[:, None] * kalk[:, None] * (t * 1.15 - .55 * t * t))[..., None]; pr = np.where(t < .35, .5 + .5 * np.sin(np.minimum(t / .35, 1) * np.pi / 2), 1) * (1 - np.clip((t - .35) / .65, 0, 1) ** 1.6 * (1 - uc)); a = np.arange(ken) / ken * 2 * np.pi; T = birim(np.gradient(C, axis=1)); W2 = np.repeat(W[:, None], seg, 1); H = np.cross(W2, T); R = (en[:, None] * pr)[..., None, None]
    V = C[:, :, None] + W2[:, :, None] * (np.cos(a)[:, None] * R) + H[:, :, None] * (np.sin(a)[:, None] * R * yas); f = np.array([(j * ken + q, j * ken + (q + 1) % ken, (j + 1) * ken + (q + 1) % ken, (j + 1) * ken + q) for j in range(seg - 1) for q in range(ken)])[:, ::-1]; return V.reshape(-1, 3), (f[None] + np.arange(n)[:, None, None] * seg * ken).reshape(-1, 4), np.tile(np.repeat(t, ken), n), np.repeat(np.arange(n), seg * ken)
def ornekle(o, adet, olasi, R):
    """yüzeyden rastgele nokta: (konum, normal). olasi: f(P, N) -> 0..1"""
    me = o.data; me.calc_loop_triangles(); V = yaz_ag(o); T = np.empty(len(me.loop_triangles) * 3, 'i4'); me.loop_triangles.foreach_get('vertices', T); T = T.reshape(-1, 3); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1); n /= ar[:, None] + 1e-12; w = ar * np.clip(olasi((a + b + c) / 3, n), 0, None); i = R.choice(len(T), adet, p=w / w.sum()); u, v = R.random((2, adet)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; NN = np.empty(len(V) * 3, 'f'); me.vertices.foreach_get('normal', NN); NN = NN.reshape(-1, 3); q = T[i]; return a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None], birim(NN[q[:, 0]] * (1 - u - v)[:, None] + NN[q[:, 1]] * u[:, None] + NN[q[:, 2]] * v[:, None])
# ---------------------------------------------------------------- boya: renkler köşelerde durur, tek malzeme
def lin(c): c = np.clip(np.asarray(c, float), 0, 1); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def renkver(o, C, isik=0., puruz=.8, metal=0., kirli=.5):
    """C: sRGB 0-1 köşe renkleri; isik: ışıma payı"""
    n = len(o.data.vertices); q = np.ones((n, 4), 'f'); q[:, :3] = lin(np.broadcast_to(C, (n, 3))); q[:, 3] = isik; [o.data.attributes.remove(o.data.attributes[a]) for a in ('boya', 'oz') if a in o.data.attributes]; o.data.attributes.new('boya', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', q.ravel()); z = np.zeros((n, 3), 'f'); z[:, 0], z[:, 1], z[:, 2] = puruz, metal, kirli; o.data.attributes.new('oz', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', z.ravel()); o.data.materials.clear(); o.data.materials.append(BOYA()); return o
def BOYA():
    m = bpy.data.materials.get('BOYA')
    if m: return m
    m = bpy.data.materials.new('BOYA'); m.use_nodes = True; T = m.node_tree; N = T.nodes.new; K = T.links.new; b = T.nodes['Principled BSDF']; a = N('ShaderNodeAttribute'); a.attribute_name = 'boya'; z = N('ShaderNodeAttribute'); z.attribute_name = 'oz'; s = N('ShaderNodeSeparateXYZ'); K(z.outputs['Vector'], s.inputs[0]); tc = N('ShaderNodeTexCoord'); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 26; no.inputs['Detail'].default_value = 4; K(tc.outputs['Object'], no.inputs['Vector']); r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .32; r.inputs['From Max'].default_value = .68; r.inputs['To Min'].default_value = .86; r.inputs['To Max'].default_value = 1.14; K(no.outputs[0], r.inputs['Value'])
    ge = N('ShaderNodeNewGeometry'); p = N('ShaderNodeMapRange'); p.inputs['From Min'].default_value = .43; p.inputs['From Max'].default_value = .57; p.inputs['To Min'].default_value = -1; p.inputs['To Max'].default_value = 1; K(ge.outputs['Pointiness'], p.inputs['Value']); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; K(p.outputs[0], mu.inputs[0]); K(s.outputs[2], mu.inputs[1]); ad = N('ShaderNodeMath'); K(mu.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 1; m2 = N('ShaderNodeMath'); m2.operation = 'MULTIPLY'; K(ad.outputs[0], m2.inputs[0]); K(r.outputs[0], m2.inputs[1]); v = N('ShaderNodeVectorMath'); v.operation = 'SCALE'; K(a.outputs['Color'], v.inputs[0]); K(m2.outputs[0], v.inputs['Scale']); K(v.outputs[0], b.inputs['Base Color']); K(s.outputs[0], b.inputs['Roughness']); K(s.outputs[1], b.inputs['Metallic']); K(a.outputs['Color'], b.inputs['Emission Color']); e = N('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.inputs[1].default_value = 4; K(a.outputs['Alpha'], e.inputs[0]); K(e.outputs[0], b.inputs['Emission Strength']); m['alfa'] = 1; return m
# ---------------------------------------------------------------- pişirici: elle yapılmış LOD'lar, aynı doku yerini paylaşan kopyalar
class Pis(Karakter):
    def ekle(s, ad, yuksek, dusuk, bag, onem=1., kafes=.012, yum=0, lodlar=None, **ek):
        """lodlar: [(nesne, ağırlık dizisi)] x3; nesnelerde 'elle' uv'si ve 'ada' yüz numarası var, yerleri 'dusuk' örneğinden alınır. ek: kopya, oranlar"""
        if lodlar: q = np.empty(len(dusuk.data.loops) * 2, 'f'); dusuk.data.uv_layers['elle'].data.foreach_get('uv', q); a = adalar(dusuk)
        s.parca(ad, yuksek, None, bag, onem, low=dusuk, kafes=kafes, yumusat=yum); s.p[-1].update(lodlar=lodlar, **ek)
        if lodlar: s.p[-1].update(uv0=q.reshape(-1, 2), ada=a)
        else: ac(s.p[-1]['low'], ek.get('ada', 78)); s.p[-1]['low']['elle'] = 1
    def pisir(s, size=512, ss=2, ao=20, ao_taban=.78, **k):
        """normal gücü ve gölge tabanı parçaya göre: kürkte az, taşta ve pençede çok (ek 'norm', 'golge')"""
        R = super().pisir(size, ss, ao, ao_taban=ao_taban, norm_guc=1.0, **k); from PIL import Image, ImageDraw, ImageFilter; q = 4; G = Image.new('RGB', (size * q, size * q), (0, 0, 0)); d = ImageDraw.Draw(G)
        for p in s.p:
            me = p['low'].data; u = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2) * [1, -1] + [0, 1]; c = (int(round(min(1.27, p.get('norm', .35)) * 200)), int(round(p.get('golge', .0) * 200)), 0)
            for f in me.polygons: P = [tuple(u[i] * size * q) for i in f.loop_indices]; d.polygon(P, fill=c); d.line(P + [P[0]], fill=c, width=q * 3)
        GG = np.asarray(G.resize((size, size), Image.BOX), 'f') / 200; g_, t_ = GG[..., 0], GG[..., 1]; y = f'{s.out}/{s.name}_ek.png'; e = np.asarray(Image.open(y), 'f').copy(); e[..., 0] = 255 * t_ + (1 - t_) * e[..., 0]; Image.fromarray(np.clip(e + .5, 0, 255).astype('u1')).save(y); y = f'{s.out}/{s.name}_normal.png'; n = np.asarray(Image.open(y), 'f'); n = n.copy(); n[..., :2] = 127.5 + (n[..., :2] - 127.5) * g_[..., None]; Image.fromarray(np.clip(n + .5, 0, 255).astype('u1')).save(y); return R
    bicim = 'CONCAVE'
    def _bake(s, *a, **k):
        """ışının ıskaladığı ve adaların dışında kalan pikselleri en yakın dolu pikselden doldurur"""
        from scipy.ndimage import distance_transform_edt as dt
        r = super()._bake(*a, **k); m = r.sum(-1) <= 1e-6
        if 0 < m.mean() < .98: i = dt(m, return_distances=False, return_indices=True); r = r[i[0], i[1]]
        return r
    def _uv(s, margin=.004):
        for p in s.p: # her parça gerçek alanı x önem kadar yer alır
            o = p['low']; me = o.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); V = yaz_ag(o); l = np.array([t.loops[:] for t in me.loop_triangles]); T = np.array([t.vertices[:] for t in me.loop_triangles]); a3 = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum(); e1, e2 = uv[l[:, 1]] - uv[l[:, 0]], uv[l[:, 2]] - uv[l[:, 0]]; uv *= math.sqrt(a3 / max(abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(), 1e-9)) * p['onem']; me.uv_layers[0].data.foreach_set('uv', uv.ravel())
        sec([p['low'] for p in s.p]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method=s.bicim); bpy.ops.object.mode_set(mode='OBJECT'); print('  doluluk', round(sum(abs(.5 * (np.dot(u[:, 0], np.roll(u[:, 1], -1)) - np.dot(u[:, 1], np.roll(u[:, 0], -1)))) for p in s.p for d in [p['low'].data] for w in [np.array([q.uv[:] for q in d.uv_layers[0].data])] for f in d.polygons for u in [w[list(f.loop_indices)]]), 3))
        for p in s.p:
            if not p['lodlar']: continue
            u = np.empty(len(p['low'].data.loops) * 2, 'f'); p['low'].data.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2); M = {}
            for i in np.unique(p['ada']): m = p['ada'] == i; M[i] = np.linalg.lstsq(np.c_[p['uv0'][m], np.ones(m.sum())], u[m], rcond=None)[0]
            for o, _ in p['lodlar']:
                if o is None: continue
                me = o.data; e = np.empty(len(me.loops) * 2, 'f'); me.uv_layers['elle'].data.foreach_get('uv', e); e = np.c_[e.reshape(-1, 2), np.ones(len(me.loops))]; a = adalar(o); r = np.zeros((len(e), 2)); [r.__setitem__(a == i, e[a == i] @ m) for i, m in M.items()]; me.uv_layers['elle'].name = 'UV'; me.uv_layers[0].data.foreach_set('uv', r.astype('f').ravel()); me.materials.clear()
    def _kanal(s, mats, ch):
        u = super()._kanal(mats, ch)
        if ch == 'uclu':
            for nt, out, old, ex in u:
                b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); q = b.inputs['Emission Strength']
                if q.links: nt.links.new(next(n for n in nt.nodes if n.type == 'ATTRIBUTE' and n.attribute_name == 'boya').outputs['Alpha'], ex[1].inputs[2])
        return u
    def _agirlik(s, p, V):
        if isinstance(p['bag'], np.ndarray): return p['bag']
        A = super()._agirlik(p, V)
        if callable(p['bag']) and p['yumusat']:
            E = np.array([e.vertices[:] for e in p['low'].data.edges])
            for _ in range(p['yumusat']): S = np.zeros_like(A); c = np.zeros(len(V)); np.add.at(S, E[:, 0], A[E[:, 1]]); np.add.at(S, E[:, 1], A[E[:, 0]]); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1); A = A * .5 + S / np.maximum(c, 1)[:, None] * .5
        return A
    def _topla(s, objs, decim=None):
        """lodlar: elle LOD; kopya: [(R, ölçek, taşıma, bağ)] aynı dokuyla çoğaltma; oranlar: parça başına sadeleştirme"""
        li = 0 if decim is None else 1 if decim > .3 else 2; a = []
        for p in objs:
            if p.get('lodlar'):
                o, A = p['lodlar'][li]
                if o is not None: a.append(super()._topla([dict(p, low=o, bag=A)], None))
                continue
            o = p['low']; r = p.get('oranlar', (1, .42, .15))[li]
            if li and r <= 0: continue
            q = azalt(o, max(4, round(ucgen(o) * r)), False) if li and ucgen(o) > 12 and r < 1 else o; t = super()._topla([dict(p, low=q)], None); bpy.data.objects.remove(q) if q is not o else None; a.append(t)
            for R, k, T, bag in p.get('kopya') or []: P, N, U, I, W, X = t; V = rig.g((rig.bl(P) @ R.T) * k + T); ii, ww = rig.ilk4(np.repeat(agirlik_satir(bag, s.isk)[None], len(V), 0)); a.append([V, rig.g(rig.bl(N) @ R.T), U, ii, ww, X])
        n = 0
        for t in a: t[5] = t[5] + n; n += len(t[0])
        return [np.concatenate(z) for z in zip(*a)]
def ac(o, sinir=78, kucuk=.02):
    """uv açılımı: yüzler normale göre az sayıda büyük adaya toplanır, dikişler adaların sınırı (smart_project'in kırıntıları olmaz)"""
    import bmesh, heapq
    b = bmesh.new(); b.from_mesh(o.data); b.faces.ensure_lookup_table(); b.normal_update(); n = len(b.faces); N = np.array([f.normal[:] for f in b.faces]); C = np.array([f.calc_center_median()[:] for f in b.faces]); A = np.array([f.calc_area() for f in b.faces]) + 1e-12; K = [[(e.link_faces[0] if e.link_faces[1] is f else e.link_faces[1]).index for e in f.edges if len(e.link_faces) == 2] for f in b.faces]; b.free(); es = math.cos(math.radians(sinir)); boyut = np.linalg.norm(np.ptp(C, 0)); no = np.full(n, -1); say = 0; kalan = A.copy()
    while (no < 0).any():
        t = int(np.argmax(np.where(no < 0, kalan * (1 + N[:, 2] * 0), -1))); yn = N[t].copy(); top = [t]
        for tur in range(3): # büyüt, ortalama normali tazele
            G, h, top_ = set(), [(0, t)], []; 
            while h:
                m, f = heapq.heappop(h)
                if f in G or no[f] >= 0: continue
                if N[f] @ yn < es: continue
                G.add(f); [heapq.heappush(h, (1 - N[k] @ yn + .25 * np.linalg.norm(C[k] - C[t]) / boyut, k)) for k in K[f] if k not in G and no[k] < 0]
            G = list(G) or [t]; yn = birim((N[G] * A[G][:, None]).sum(0)); d = N[G] @ yn; t = G[int(np.argmax(d - .3 * np.linalg.norm(C[G] - np.average(C[G], 0, A[G]), axis=1) / boyut))]
        no[G] = say; say += 1
    top = A.sum(); me = o.data; kose = [list(f.loop_indices) for f in me.polygons]; vi = np.empty(len(me.loops), 'i4'); me.loops.foreach_get('vertex_index', vi); VV = yaz_ag(o)
    def kat(no, siki):
        """küçük adaları en uyumlu komşuya kat; siki: birleşen ada tek yöne bakmalı"""
        no = no.copy()
        for _ in range(4):
            for i in np.unique(no):
                G = np.nonzero(no == i)[0]
                if A[G].sum() > kucuk * top or not len(G): continue
                y = birim((N[G] * A[G][:, None]).sum(0)); kom = {}
                for f in G:
                    for k in K[f]:
                        if no[k] != i: kom[no[k]] = kom.get(no[k], 0) + 1
                def uygun(j): H_ = np.concatenate([G, np.nonzero(no == j)[0]]); return (N[H_] @ birim((N[H_] * A[H_][:, None]).sum(0))).min() > .10
                if siki: kom = {j: v for j, v in kom.items() if uygun(j)}
                if kom: no[G] = max(kom, key=lambda j: kom[j] * .15 + 2 * (birim((N[no == j] * A[no == j][:, None]).sum(0)) @ y))
        return no
    def alan(u, F): return np.array([abs(.5 * (np.dot(u[kose[k]][:, 0], np.roll(u[kose[k]][:, 1], -1)) - np.dot(u[kose[k]][:, 1], np.roll(u[kose[k]][:, 0], -1)))) for k in F])
    def ac_(no):
        b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table()
        for e in b.edges: e.seam = bool(len(e.link_faces) != 2 or no[e.link_faces[0].index] != no[e.link_faces[1].index])
        b.to_mesh(me); b.free(); sec([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=0.0); bpy.ops.object.mode_set(mode='OBJECT'); u = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', u); u = u.reshape(-1, 2).copy(); boz = []
        for i in np.unique(no): f = np.nonzero(no == i)[0]; r = alan(u, f) / A[f]; (boz.append(i) if len(f) < 2 or r.max() > 14 * np.median(r) else None)
        return u, boz
    gevsek, siki = kat(no, False), kat(no, True); u, boz = ac_(gevsek)
    if boz: m = np.isin(gevsek, boz); gevsek = np.where(m, siki + 1000, gevsek); u, boz = ac_(gevsek)
    no = gevsek
    for i in np.unique(no):
        f = np.nonzero(no == i)[0]; l = np.concatenate([kose[k] for k in f])
        if i in boz: u[l] = VV[vi[l]] @ cerceve((N[f] * A[f][:, None]).sum(0), (.3, .9, .2))[:, :2] # çözülemeyen adada düz izdüşüm
        m = u[l].mean(0); u[l] = m + (u[l] - m) * math.sqrt(A[f].sum() / max(alan(u, f).sum(), 1e-12))
    me.uv_layers[0].data.foreach_set('uv', u.astype('f').ravel()); o['ada_say'] = int(len(np.unique(no))); return o
def adalar(o): me = o.data; q = np.empty(len(me.polygons), 'i4'); me.attributes['ada'].data.foreach_get('value', q); n = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('loop_total', n); return np.repeat(q, n)
def karma_ag(name, V, F4, F3, uv, ada):
    """dörtgen + üçgen karışık ağ, elle uv ve ada numarasıyla"""
    F4, F3 = np.asarray(F4, 'i4').reshape(-1, 4), np.asarray(F3, 'i4').reshape(-1, 3); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, 'f').ravel()); l = np.concatenate([F4.ravel(), F3.ravel()]); me.loops.add(len(l)); me.loops.foreach_set('vertex_index', l); n = len(F4) + len(F3); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.concatenate([np.arange(len(F4)) * 4, len(F4) * 4 + np.arange(len(F3)) * 3]).astype('i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * n); me.uv_layers.new(name='elle').data.foreach_set('uv', np.asarray(uv, 'f').ravel()); me.attributes.new('ada', 'INT', 'FACE').data.foreach_set('value', np.asarray(ada, 'i4')); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o
class Obek:
    """aynı türden sivri parçalar (tutam, pençe, diş): birkaç örneği pişer, hepsi o dokuyu paylaşır. LOD0 9 (basit olan 3), LOD1 ve LOD2 3 üçgen"""
    def __init__(s, ad, renk, tur='tutam', ornek=3, puruz=.8, tohum=3, yum=None, norm=None): s.ad, s.renk, s.tur, s.ornek, s.puruz, s.u, s.R = ad, renk, tur, ornek, puruz, [], np.random.default_rng(tohum); s.yum = (.42 if tur == 'tutam' else 0) if yum is None else yum; s.golge = .45 if tur == 'tutam' else .35; s.norm = (.10 if tur == 'tutam' else .8) if norm is None else norm
    carp = 1.0
    def koy(s, kok, D, N, boy, en, E=(0, 0, 0), kal=.8, bag=None, onc=0, basit=False):
        """kok: dip, D: yön, N: sırt yönü, E: bükülme (boy payı), kal: kalınlık/en, onc: 0 her LOD'da, 1 LOD0-1, 2 yalnız LOD0"""
        D = birim(np.array(D, float)); N = np.array(N, float); N = birim(N - D * (N @ D)); s.u.append(dict(k=np.array(kok, float), D=D, N=N, W=np.cross(D, N), boy=boy * s.carp, en=en * s.carp, E=np.array(E, float), kal=kal, bag=bag, onc=onc, basit=basit)); return s
    def cizgi(s, u, t): t = np.asarray(t, float); return u['k'] + u['D'] * (u['boy'] * t)[..., None] + u['E'] * (u['boy'] * t * t)[..., None]
    def halka(s, u, t, w): c = s.cizgi(u, np.array([t]))[0]; T = birim(u['D'] + 2 * t * u['E']); N = np.cross(u['W'], T) * -1; N = N if N @ u['N'] > 0 else -N; e = u['en'] * w; return [c - u['W'] * e - N * e * u['kal'] * .30, c + u['W'] * e - N * e * u['kal'] * .30, c + N * e * u['kal'] * .75]
    def dusuk(s, U, li, isk, genis=1.0):
        V, F4, F3, u4, u3, a4, a3, A = [], [], [], [], [], [], [], []; pr = ((.72, 1.0) if s.tur == 'tutam' else (1.0, .74)); tm = .40 if s.tur == 'tutam' else .50
        for i, u in enumerate(U):
            b = len(V); uc = s.cizgi(u, np.array([1.]))[0]; ada = i % s.ornek; tek = li > 0 or u['basit']; h0 = s.halka(u, .0 if not tek else .10 if s.tur == 'tutam' else 0, (pr[0] if not tek else .95) * genis); V += h0
            for k in range(3): k2 = (k + 1) % 3; x0, x1 = k / 3 * s.gen, (k + 1) / 3 * s.gen; ym = tm; (F3.append((b + k2, b + k, b + 3)), u3.append([(x1, 0), (x0, 0), ((x0 + x1) / 2, 1)]), a3.append(ada)) if tek else (F4.append((b + k2, b + k, b + 3 + k, b + 3 + k2)), u4.append([(x1, 0), (x0, 0), (x0, ym), (x1, ym)]), a4.append(ada), F3.append((b + 3 + k2, b + 3 + k, b + 6)), u3.append([(x1, ym), (x0, ym), ((x0 + x1) / 2, 1)]), a3.append(ada))
            if not tek: V += s.halka(u, tm, pr[1] * genis)
            V.append(uc); A.append(np.repeat(agirlik_satir(u['bag'], isk)[None], len(V) - b, 0))
        if not U: return None, None
        uv = [q for f in u4 for q in f] + [q for f in u3 for q in f]; o = karma_ag(s.ad + f'_l{li}', np.array(V), F4, F3, uv, a4 + a3)
        if s.yum: q = g.normaller(o); Nt = np.concatenate([np.repeat(u['N'][None], len(a), 0) for u, a in zip(U, A)]); o.data.normals_split_custom_set_from_vertices(birim(q * (1 - s.yum) + Nt * s.yum).tolist())
        return o, np.concatenate(A)
    def yuksek(s, U):
        """örneklerin ayrıntılı hâli: tutamda iç içe teller, pençede boğumlu eğri"""
        L_, C = [], []; t_ = None
        for u in U:
            if s.tur == 'tutam':
                for j in range(18):
                    a, b, l = (s.R.uniform(-.80, .80), s.R.uniform(-.15, .55) * u['kal'], s.R.uniform(.62, 1.03)) if j > 1 else (0, (.30, .02)[j] * u['kal'], 1.0); w = u['en'] * (s.R.uniform(.20, .34) if j > 1 else (.62, 1.10)[j]); b = b * (1 - .6 * abs(a)); f = lambda t, u=u, a=a, b=b, l=l: s.cizgi(u, t * l) + (u['W'] * a + u['N'] * b) * (u['en'] * (1 - .80 * t * l))[:, None]; L_.append((f, lambda t, w=w: w * np.where(t < .3, .62 + .38 * np.sin(np.minimum(t / .3, 1) * np.pi / 2), 1) * (1 - np.clip((t - .3) / .7, 0, 1) ** 1.5 * .97), u['W'], u['N'], .62)); C.append((s.R.uniform(.72, 1.16) if j > 1 else .78, l))
            else: L_.append((lambda t, u=u: s.cizgi(u, t), lambda t, e=u['en']: e * np.clip(1 - t ** 1.7, 0, 1) ** .8 * (1 + .10 * np.exp(-(t / .06) ** 2)), u['W'], u['N'], u['kal'] * 1.05)); C.append((1, 1))
        V, F, t, no = koniler(L_, 6 if s.tur == 'tutam' else 12, 8 if s.tur == 'tutam' else 14); o = hizli_ag(s.ad + '_y', V, F); C = np.array(C)[no]; k = np.clip(t * C[:, 1], 0, 1); r = [hx(c) for c in s.renk]; p = np.linspace(0, 1, len(r)); K = np.stack([np.interp(k, p, [q[i] for q in r]) for i in range(3)], 1) * C[:, :1]; return renkver(o, K, 0, s.puruz, 0, .35)
    def bitir(s, fig, onem=1.3, kafes=.02):
        if not s.u: return
        U = sorted(s.u, key=lambda u: u['onc']); isk = fig.isk; s.gen = float(np.clip(np.mean([5.0 * u['en'] * (.5 + .5 * u['kal']) / u['boy'] for u in U[:s.ornek]]), .25, 1.3)); lo, _ = s.dusuk(U[:s.ornek], 0, isk) if not U[0]['basit'] else s.dusuk([dict(u, basit=False) for u in U[:s.ornek]], 0, isk); hi = s.yuksek(U[:s.ornek]); l0 = s.dusuk(U, 0, isk); l1 = s.dusuk([u for u in U if u['onc'] < 2], 1, isk, 1.12); l2 = s.dusuk([u for u in U if u['onc'] < 1], 2, isk, 1.40); fig.ekle(s.ad, hi, lo, None, onem, kafes, lodlar=[l0, l1, l2], norm=s.norm, golge=s.golge)
def agirlik_satir(b, isk):
    if isinstance(b, np.ndarray): return b
    A = np.zeros(len(isk.names)); [A.__setitem__(isk.id(n), w) for n, w in (b.items() if isinstance(b, dict) else [(b, 1.)])]; return A / A.sum()
def azalt(o, tris, sim=True, name=None, sis=0.):
    """sadeleştirilmiş kopya; bir kenarı ikiden çok yüz paylaşıyorsa sadeleştirici takılır, önce vokselle temizlenir"""
    q = kopya(o, name or o.name + '_d')
    if 'h' in o:
        import bmesh; b = bmesh.new(); b.from_mesh(q.data); k = any(len(e.link_faces) != 2 for e in b.edges); b.free(); del q['h']
        if k: m = q.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = o['h'] * 1.05; uygula_mod(q)
    d = q.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / ucgen(q)); d.use_collapse_triangulate = True; d.use_symmetry = sim; d.symmetry_axis = 'X'; uygula_mod(q); return g.sisir(q, sis) if sis else q
def gizle(o, uzaklik, pay=.022):
    """bütün köşeleri başka bir parçanın içinde kalan yüzleri sil (üçgen ve doku yeri boşa gitmesin)"""
    import bmesh; V = yaz_ag(o); ic = uzaklik(V) < -pay
    if not ic.any(): return o
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); f = [q for q in b.faces if all(ic[v.index] for v in q.verts)]; bmesh.ops.delete(b, geom=f, context='FACES'); b.to_mesh(o.data); b.free(); return o
def birlestir(objs, name): sec(objs, objs[0]); bpy.ops.object.join() if len(objs) > 1 else None; objs[0].name = name; return objs[0]
def zincir_agirlik(isk, ad, pts, ust, V):
    """V (Blender): zincir boyunca yumuşak ağırlık"""
    P = np.array(pts); n = len(P) - 1; best, U = np.full(len(V), 9e9), np.zeros(len(V))
    for i in range(n): d = P[i + 1] - P[i]; t = np.clip((V - P[i]) @ d / (d @ d), 0, 1); q = np.linalg.norm(V - P[i] - t[:, None] * d, axis=1); m = q < best; best[m] = q[m]; U[m] = i + t[m]
    A = np.zeros((len(V), len(isk.names))); k = [isk.id(ust)] + [isk.id(f'{ad}{i}') for i in range(n)]; s = np.clip(U + .5, 0, n - 1e-4); i0 = s.astype(int); f = s - i0; A[np.arange(len(V)), np.array(k)[i0]] += 1 - f; A[np.arange(len(V)), np.array(k)[np.minimum(i0 + 1, n)]] += f; return A
# ---------------------------------------------------------------- figür
class Figur(Kurt):
    def __init__(s, ad, o, p, c): super().__init__(o, p); s.ad, s.c, s.P, s.R = ad, c, [], np.random.default_rng(p.get('tohum', 7)); s.kk = p.get('kafa', 1.0); s.eg = math.radians(p.get('egim', 26)); s.H = s.J['head'] + np.array(p.get('kafa_kay', (0, 0, 0)))
    def ekle(s, ad, hi, lo, bag, onem=1., kafes=.012, yum=0, lodlar=None, **ek): s.P.append((ad, hi, lo, bag, onem, kafes, yum, lodlar, ek))
    # yerel baş uzayı <-> dünya (baş yukarı kalkık durur: hareketlerde baş öne eğiktir)
    def bd(s, Q): Q = np.asarray(Q, float); c, a = math.cos(s.eg), math.sin(s.eg); return s.H + s.kk * np.stack([Q[..., 0], Q[..., 1] * c + Q[..., 2] * a, -Q[..., 1] * a + Q[..., 2] * c], -1)
    def bdy(s, D): D = np.asarray(D, float); c, a = math.cos(s.eg), math.sin(s.eg); return np.stack([D[..., 0], D[..., 1] * c + D[..., 2] * a, -D[..., 1] * a + D[..., 2] * c], -1)
    def by(s, P): q = (np.asarray(P, float) - s.H) / s.kk; c, a = math.cos(s.eg), math.sin(s.eg); return np.stack([q[..., 0], q[..., 1] * c - q[..., 2] * a, q[..., 1] * a + q[..., 2] * c], -1)
    def akis(s, P):
        """tüyün aktığı yön"""
        J = s.J; x = np.sign(P[:, 0]); D = np.stack([P[:, 0] * np.where(P[:, 1] > 0, .9, -.5), np.where(P[:, 1] > 0, .10, -.02), np.full(len(P), -1.)], 1); sx = abs(J['upperarm_l'][0])
        for S, i in (('l', 1), ('r', -1)): a, b, c = [J[n + '_' + S] for n in ('upperarm', 'lowerarm', 'hand')]; u, v = birim(b - a), birim(c - b); t = ss(sx - .03, sx + .05, P[:, 0] * i)[:, None]; q = ss(-.04, .04, (P - b) @ birim(u + v))[:, None]; D = D * (1 - t) + (u * (1 - q) + v * q + np.array([0, .22, -.05])) * t
        z = P[:, 2]; bac = ss(s.z[0] + .02, s.z[0] - .10, z) * (abs(P[:, 0]) < sx); D = D * (1 - bac[:, None]) + np.array([0, .16, -1.]) * bac[:, None]; f = ss(J['foot_l'][2] + .05, J['foot_l'][2] - .01, z)[:, None] * (abs(P[:, 0]) < sx)[:, None]; D = D * (1 - f) + np.array([0, -1., -.25]) * f; b = ss(J['neck'][2] - .05, J['neck'][2] + .05, z)[:, None] * (abs(P[:, 0]) < sx * .7)[:, None]; return D * (1 - b) + np.array([0, .55, -.75]) * b
    def kolda(s, P):
        """kol boyunca yer: 0 omuz, 1 dirsek, 2 bilek; gövdede -1. İkinci dönen: kolun çevresindeki açı"""
        J = s.J; x = np.where(P[:, 0] >= 0, 1, -1); Q = P * np.stack([x, np.ones_like(x), np.ones_like(x)], 1); a, b, c = J['upperarm_l'], J['lowerarm_l'], J['hand_l']; t1 = (Q - a) @ (b - a) / ((b - a) @ (b - a)); t2 = (Q - b) @ (c - b) / ((c - b) @ (c - b)); d1 = np.linalg.norm(Q - a - np.clip(t1, 0, 1)[:, None] * (b - a), axis=1); d2 = np.linalg.norm(Q - b - np.clip(t2, 0, 1.6)[:, None] * (c - b), axis=1); t = np.where(d1 < d2, np.clip(t1, -.5, 1), 1 + np.clip(t2, 0, 2)); dis = np.minimum(d1, d2) > .13 * s.p.get('kol', 1); W = birim(np.cross(b - a, [0, 1., 0])); N = np.cross(W, birim(b - a)); return np.where(dis | (Q[:, 0] < a[0] - .06), -1, t), np.arctan2((Q - a) @ N, (Q - a) @ W)
    def boyaG(s, P, N):
        """gövde rengi (sRGB): koyu sırt, açık göğüs, koyu el ve ayak, aydınlık omuz"""
        c, Z = s.c, s.Z; x = abs(P[:, 0]) * 1.14 / s.p.get('en', 1.14); y, z = P[:, 1], P[:, 2]; t, _ = s.kolda(P); go = t < 0; C = np.tile(hx(c['ana']), (len(P), 1)); m = lambda w, r: C.__setitem__(slice(None), C + (hx(r) - C) * np.clip(w, 0, 1)[:, None])
        m(ss(.03, .10, y) * ss(.17, .06, x) * ss(Z(0), Z(1), z) * go * .8, c['sirt']); m(ss(.00, -.06, y) * ss(.155, .06, x) * ss(Z(.1), Z(.9), z) * go * .95, c['acik']); m(np.clip(-N[:, 0] * np.sign(P[:, 0]), 0, 1) ** 1.5 * .55 * (z < Z(0)), c['acik']); m(np.clip(-N[:, 0] * np.sign(P[:, 0]), 0, 1) ** 1.5 * .45 * (~go), c['acik'])
        m(ss(1.35, 2.0, t) * .85, c['koyu']); m(ss(.50, .10, z) * .85 * go, c['koyu']); C *= (.86 + .20 * ss(.2, 1.6, z))[:, None]; C *= (1 + .20 * ss(.35, .95, N[:, 2]) * ss(Z(3), Z(3.6), z))[:, None]; return s.p['boya_ek'](s, P, N, C) if s.p.get('boya_ek') else C
    def halkaB(s, P, C, I):
        """üst koldaki boya halkası: ışıyan fırça izi"""
        h = s.p.get('halka')
        if not h: return C, I
        t, a = s.kolda(P); w = .5 * h[1] * (1 + .16 * np.sin(a * 3 + 1) + .10 * np.sin(a * 7)); d = abs(t - h[0] - .02 * np.sin(a * 2)); k = ss(1.12, .80, d / w) * (t >= 0) * (t < .98); C = C * (1 - k[:, None]) + hx(s.c['isik']) * k[:, None]; return C, np.maximum(I, k * h[2])
    def tuyle(s, o, adet, olasi, boy, en, kalk, boya, ad='tuy', yas=.30, kok=.74, uc=1.20, akis=None, son=None):
        """yüzeye tutam ser ve boya: her tutam dipte koyu, uçta açık"""
        P, N = ornekle(o, adet, olasi, s.R); R = s.R; bo = boy(P, N) * R.uniform(.80, 1.18, adet); D = (akis or s.akis)(P); D = birim(D) + R.normal(size=(adet, 3)) * .16; V, F, t, no = tuyler(P, N, D, bo, en(P, N) * R.uniform(.85, 1.15, adet), np.full(adet, kalk) * R.uniform(.6, 1.4, adet), yas=yas); C = boya(P, N)[no] * (kok + (uc - kok) * t ** .8)[:, None] * R.uniform(.88, 1.12, adet)[no][:, None]; I = np.zeros(len(V)); C, I = son(V, C, I) if son else (C, I); q = hizli_ag(ad, V, F); return renkver(q, C, I, .90, 0, .25)
    def govde_yap(s, tris, adet=1750, h=.0065, sis=.007):
        A = s.govde(h); o = A.ag('govde'); V, N = yaz_ag(o), g.normaller(o); Z = s.Z; x = abs(V[:, 0]); go = s.kolda(V)[0] < 0; s.gh = o; D0 = A.D.copy(); A.D -= sis; k = A.ag('govde_k'); A.D = D0
        kab = ss(.035, .07, x) * ss(Z(2.2), Z(2.6), V[:, 2]) * ss(Z(3.75), Z(3.35), V[:, 2]) * go; fz = (V[:, 2] + abs(V[:, 1] - .10) * .42) / .040 * 2 * np.pi; g.koy(o, V + N * (kab * np.sin(fz) * .0042 * s.p.get('kemik', 1))[:, None]); s.kabur = lambda P: ss(.035, .07, abs(P[:, 0])) * ss(Z(2.2), Z(2.6), P[:, 2]) * ss(Z(3.75), Z(3.35), P[:, 2]) * (s.kolda(P)[0] < 0) * s.p.get('kemik', 1); s.kfaz = lambda P: np.sin((P[:, 2] + abs(P[:, 1] - .10) * .42) / .040 * 2 * np.pi)
        def boya(P, N): return s.boyaG(P, N) * (1 + .20 * s.kabur(P) * s.kfaz(P))[:, None]
        V = yaz_ag(o); C, I = s.halkaB(V, boya(V, N) * .80, np.zeros(len(V))); renkver(o, C, I, .86, 0, .5)
        def olasi(P, N): t, _ = s.kolda(P); return (1 - .55 * s.kabur(P)) * (1 - .97 * ss(1.80, 1.95, t)) * (.12 + .88 * ss(.03, .10, P[:, 2]))
        def boy(P, N): t, _ = s.kolda(P); return (.118 - .045 * s.kabur(P) - .035 * ss(1.5, 1.9, t) - .045 * ss(.30, .06, P[:, 2]) * (t < 0) - .022 * np.exp(-((t - .45) / .25) ** 2)) * s.p.get('tuy', 1)
        def en(P, N): t, _ = s.kolda(P); return (.0195 - .005 * ss(1.4, 1.9, t) - .004 * ss(.35, .10, P[:, 2]) * (t < 0)) * s.p.get('tuyen', 1)
        ty = s.tuyle(o, adet, olasi, boy, en, .16, boya, son=s.halkaB); low = azalt(k, tris); bpy.data.objects.remove(k); s.zemin = low; bag = lambda Vg: A.agirlik(rig.bl(Vg), s.isk, s.gov, s.p.get('kap', .018)); s.bagG = lambda P: A.agirlik(np.atleast_2d(P), s.isk, s.gov, .018)[0]; s.ekle('govde', birlestir([kopya(o, 'g2'), ty], 'govde_y'), low, bag, 1.0, .035, 1, norm=.30, oranlar=(1, .39, .125), ada=s.p.get('ada', 66)); s.bvh = g.agac(kopya(o, 'bv')); bpy.data.objects.remove(bpy.data.objects['bv'])
    def yuz(s, p, yon=None):
        """gövde yüzeyinde en yakın nokta ve normal; yon verilirse o yöne ışın atılır"""
        from mathutils import Vector
        q = s.bvh.ray_cast(Vector(p), Vector(yon)) if yon is not None else (None,)
        if q[0] is None: q = s.bvh.find_nearest(Vector(p))
        return np.array(q[0]), np.array(q[1])
    def el_yap(s, tris, h=.0034):
        c = s.c
        for x, S in IKI:
            A = s.el(S, x, s.p.get('el', 1), h); o = A.ag('el' + S); V, N = yaz_ag(o), g.normaller(o); b = s.J['hand_' + S]; r = np.linalg.norm(V - b, axis=1); ust = np.clip(N @ s.sirt[S], -1, 1); C = hx(c['koyu']) * (1.0 + .16 * ust)[:, None]; k = ss(.02, .10, r)[:, None]; C = C * k + s.boyaG(V, N) * (1 - k); C += (hx(c['avuc']) - C) * (ss(-.25, -.75, ust) * k[:, 0] * .8)[:, None]; renkver(o, C, 0, .66, 0, 1.0); lo = gizle(azalt(o, tris, False, sis=.001), s.A.uzak, .010)
            ty = s.tuyle(o, 130, lambda P, N, S=S, b=b: ss(-.1, .5, N @ s.sirt[S]) * ss(.17, .08, np.linalg.norm(P - b, axis=1)), lambda P, N: np.full(len(P), .040), lambda P, N: np.full(len(P), .0068), .12, lambda P, N: s.boyaG(P, N) * .5 + hx(c['koyu']) * .56, 'elt' + S); s.ekle('el' + S, birlestir([o, ty], 'el_y' + S), lo, lambda Vg, A=A: A.agirlik(rig.bl(Vg), s.isk, s.gov, .008), s.p.get('onem_el', 1.35), .012, 0, norm=.75, oranlar=(1, .36, .11))
    def boyaB(s, q, N=None):
        """baş rengi, yerel uzayda: koyu alın ve burun sırtı, açık yanak, dudak ve göz çevresi kara"""
        c = s.c; x, y, z = abs(q[:, 0]), q[:, 1], q[:, 2]; C = np.tile(hx(c['ana']), (len(q), 1)); m = lambda w, r: C.__setitem__(slice(None), C + (hx(r) - C) * np.clip(w, 0, 1)[:, None])
        m(ss(-.05, -.12, y) * ss(.070, .050, z) * .95, c['acik']); m(ss(.040, .066, x) * ss(.085, .055, z) * ss(-.10, -.06, y) * .85, c['acik']); m(ss(.026, .010, x) * ss(.060, .078, z) * ss(-.02, -.08, y) * .9, c['sirt']); m(ss(.100, .125, z) * ss(-.10, -.05, y) * .7, c['sirt']); m(ss(.018, .008, np.linalg.norm(q * [1, 1, 1] - np.stack([np.sign(q[:, 0]) * .026, np.full(len(q), -.082), np.full(len(q), .1125)], 1), axis=1)) * .8, c['acik'])
        d = np.linalg.norm((np.stack([x, y, z], 1) - [.0450, -.100, .076]) * [1, .8, 1.25], axis=1); m(ss(.026, .014, d), c['kara']); m(ss(.032, .024, d) * ss(.004, -.006, z - .068 - (x - .045) * .2) * ss(-.13, -.10, y) * .5, c['kara']); m(ss(-.2145, -.2300, y) * ss(.038, .046, z), c['kara']); return C
    def bas_yap(s, tris=330, tris_cene=90, adet=760, ac=8):
        c = s.c; A = bas_alan(); o = A.ag('kafa'); Q, N = yaz_ag(o), g.normaller(o); C = s.boyaB(Q); ic = ss(-.3, -.7, N[:, 2]) * (Q[:, 1] < -.04) * ss(.0225, .0165, Q[:, 2]) * ss(.040, .030, abs(Q[:, 0])); ic = np.maximum(ic, ss(-.3, -.7, N[:, 1]) * (abs(Q[:, 1] + .042) < .008) * (Q[:, 2] < .016)); dd = ss(.0265, .0200, Q[:, 2]) * (Q[:, 1] < -.045) * (1 - ic); C += (hx(c['kara']) - C) * (dd * .9)[:, None]; C += (hx(c['agiz']) - C) * ic[:, None]; renkver(o, C, 0, .70, 0, 1.1)
        akis = lambda q: np.stack([q[:, 0] * 1.6, np.full(len(q), 1.), -.25 - 4 * np.clip(.07 - q[:, 2], 0, .05) - 6 * np.clip(abs(q[:, 0]) - .03, 0, .05) * (q[:, 1] > -.08)], 1); lo = azalt(o, tris, sis=.0025); y0 = lambda q: ss(-.205, -.02, q[:, 1])
        ty = s.tuyle(o, adet, lambda q, N: (.16 + .84 * ss(-.16, -.06, q[:, 1])) * ss(.022, .034, q[:, 2] + (q[:, 1] > -.045) * .1) * (N[:, 2] > -.55) * (np.linalg.norm(np.stack([abs(q[:, 0]) - .045, q[:, 1] + .100, (q[:, 2] - .076) * 1.3], 1), axis=1) > .021) * (q[:, 1] > -.215), lambda q, N: .016 + .050 * y0(q), lambda q, N: .0045 + .0066 * y0(q), .12, lambda q, N: s.boyaB(q), 'kft', akis=akis, uc=1.20, kok=.72); hi = birlestir([o, ty], 'kafa_y'); [g.koy(k, s.bd(yaz_ag(k))) for k in (hi, lo)]; gizle(lo, s.A.uzak, .020); gizle(s.zemin, lambda V: A.uzak(s.by(V)) * s.kk, .022); s.kafa_lo = lo; s.ekle('kafa', hi, lo, 'head', s.p.get('onem_kafa', 2.2), .022 * s.kk, norm=.60, oranlar=(1, .43, .145))
        a = math.radians(ac); s.don = lambda V: np.stack([V[..., 0], .012 + (V[..., 1] - .012) * math.cos(a) - (V[..., 2] + .005) * math.sin(a), -.005 + (V[..., 1] - .012) * math.sin(a) + (V[..., 2] + .005) * math.cos(a)], -1); s.isk.J[s.isk.id('jaw')] = rig.g(s.bd([0, .012, -.005]))
        B = cene_alan(); B.elips((0, -.105, -.0045), (.0185, .080, .0075), None, .003); o = B.ag('cene'); Q, N = yaz_ag(o), g.normaller(o); C = np.tile(hx(c['acik']), (len(Q), 1)) * (.80 + .25 * ss(-.05, -.2, Q[:, 1]))[:, None]; ic = ss(-.0085, -.0035, Q[:, 2]) * ss(.2, .6, N[:, 2]) * (Q[:, 1] < -.025) * ss(1.02, .86, abs(Q[:, 0]) / np.interp(Q[:, 1], [-.21, -.04], [.0165, .040])); di = ic * ss(.0195, .0165, abs(Q[:, 0])) * ss(-.190, -.180, Q[:, 1]) * ss(-.0065, -.0035, Q[:, 2]); du = ss(-.0085, -.001, Q[:, 2]) * (1 - ic) * (Q[:, 1] < -.03); C += (hx(c['kara']) - C) * (du * .9)[:, None]; C += (hx(c['agiz']) - C) * ic[:, None]; C += (hx(c['dil']) - C) * di[:, None]; renkver(o, C, 0, .62 - .25 * ic, 0, .8); lo = azalt(o, tris_cene, sis=.0015); [g.koy(k, s.bd(s.don(yaz_ag(k)))) for k in (o, lo)]; s.ekle('cene', o, lo, 'jaw', 1.6, .010 * s.kk, norm=.8, oranlar=(1, .40, .13))
        o = burun_alan().ag('burun'); lo = azalt(o, 28, False, sis=.0012); [g.koy(k, s.bd(yaz_ag(k))) for k in (o, lo)]; renkver(o, hx(c['burun']), 0, .28, 0, .9); s.ekle('burun', o, lo, 'head', 1.5, .006, norm=1.0, oranlar=(1, .40, 0))
    def goz_yap(s, r=.0170, onem=1.7, isik=.42):
        """gözler: ışıyan iris, küçük gözbebeği, öfkeyle eğik göz kapağı (boyalı); iki göz aynalı olarak aynı dokuyu paylaşır"""
        from mathutils import Vector
        c = s.c; bv = g.agac(kopya(s.kafa_lo, 'kb')); bpy.data.objects.remove(bpy.data.objects['kb']); M = []
        for x in (1, -1): # W dışa, U yukarı
            d = birim(np.array([x * .52, -1., .06])); W = birim(np.cross([0, 0, 1.], d)) * x; U = birim(np.cross(d, W)) ; U = U if U[2] > 0 else -U; m = np.array([x * .0445, -.0960, .0765]); y = []
            for a_ in [None] + [2 * np.pi * i / 8 for i in range(8)]: q = m + (0 if a_ is None else (W * math.cos(a_) + U * math.sin(a_)) * r * .8); h = bv.ray_cast(Vector(s.bd(q + d * .06)), Vector(-s.bdy(d))); y.append((.06 - h[3] / s.kk) if h[0] else -.02)
            M.append((x, m + d * (np.mean(sorted(y)[-4:]) + .0008), d, W, U)); s.goz_yer = getattr(s, 'goz_yer', []) + [[round(float(q), 4) for q in rig.g(s.bd(M[-1][1] + d * r * .4))]]
        nokta = lambda m, d, W, U, R, T: m + d * (r * .42 * (1 - R ** 2))[..., None] + (W * np.cos(T)[..., None] + U * np.sin(T)[..., None]) * (R * r)[..., None]; x, m, d, W, U = M[0]; R, T = np.meshgrid(np.linspace(0, 1.04, 22), np.linspace(0, 2 * np.pi, 49)[:-1], indexing='ij'); V = nokta(m, d, W, U, R, T).reshape(-1, 3); F = np.array([(j * 48 + i, (j + 1) * 48 + i, (j + 1) * 48 + (i + 1) % 48, j * 48 + (i + 1) % 48) for j in range(21) for i in range(48)]); hi = hizli_ag('goz_y', s.bd(V), F); hi.data.flip_normals() if (g.normaller(hi) @ s.bdy(d)).mean() < 0 else None
        A_, B_ = (R * np.cos(T)).ravel(), (R * np.sin(T)).ravel(); ust = .16 + .46 * A_ - .34 * A_ ** 2; alt_ = -.70 + .34 * (A_ + .1) ** 2; ic = np.minimum(ss(.05, -.05, B_ - ust), ss(-.05, .05, B_ - alt_)) * ss(1.0, .90, abs(A_)); k = np.sqrt((A_ - .04) ** 2 + (B_ + .17) ** 2); C = np.stack([np.interp(k, [0, .15, .20, .40, .56, .62, 1], [hx(q)[i] for q in ('#071d26', '#071d26', c['isik2'], c['isik'], c['isik'], '#1d5a68', '#17404c')]) for i in range(3)], 1); I = np.interp(k, [0, .15, .20, .56, .62, 1], [0, 0, 1, 1, .30, .12]) * isik; renkver(hi, C * ic[:, None] + hx(c['kara']) * .85 * (1 - ic[:, None]), I * ic, .30, 0, 0)
        def dus(n, buyu):
            VV, F3, uv = [], [], []
            for x, m, d, W, U in M:
                b = len(VV); p = [(2 * np.pi * i / n + math.pi / n) for i in range(n)]; VV.append(m + d * r * .42); VV += [m + (W * math.cos(a) + U * math.sin(a)) * r * buyu for a in p]; uvp = [(.5, .5)] + [(.5 + .5 * math.cos(a), .5 + .5 * math.sin(a)) for a in p]
                for i in range(n): j = (i + 1) % n; q = (0, 1 + i, 1 + j) if x < 0 else (0, 1 + j, 1 + i); q = q if np.cross(np.subtract(VV[b + q[1]], VV[b]), np.subtract(VV[b + q[2]], VV[b])) @ d > 0 else q[::-1]; F3.append([b + e for e in q]); uv += [uvp[e] for e in q]
            o = karma_ag('goz_d', s.bd(np.array(VV)), [], F3, uv, np.zeros(len(F3))); return o, np.repeat(agirlik_satir('head', s.isk)[None], len(VV), 0)
        l0 = dus(7, 1.); q = kopya(l0[0], 'goz_o'); b = __import__('bmesh').new(); b.from_mesh(q.data); [b.faces.remove(f) for f in list(b.faces)[7:]]; b.to_mesh(q.data); b.free(); s.ekle('goz', hi, q, 'head', onem, .006, lodlar=[l0, dus(4, 1.15), dus(3, 1.7)], norm=0.)
    def kulak_yap(s, boy, onem=1.3, **k):
        """iki kulak aynı dokuyu paylaşır; ön yüz pembe-gri, arka yüz tüylü"""
        c = s.c; nu, nv = 21, 27; u, v = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nv) ** .9); O, Ar = kulak(1, boy, u, v, **k); R = s.R; V = np.concatenate([O.reshape(-1, 3), Ar.reshape(-1, 3)]); hi = hizli_ag('kulak_y', V, np.concatenate([izgara_yuz(nu, nv), izgara_yuz(nu, nv, True) + nu * nv])); uu, vv = u.ravel(), v.ravel(); on = np.outer(np.ones(nu * nv), hx(c['kulak'])); ke = ss(.55, .95, abs(uu))[:, None]; on = on * (1 - ke) + hx(c['ana']) * .9 * ke; on *= (.62 + .5 * vv ** .7 - .25 * np.exp(-(uu / .35) ** 2) * (1 - vv))[:, None]; ar = np.outer(np.ones(nu * nv), hx(c['ana'])) * (1.05 - .25 * vv)[:, None]; ar += (hx(c['kara']) - ar) * (ss(.70, 1, vv) * .8)[:, None]; renkver(hi, np.concatenate([on, ar]), 0, .75, 0, .5)
        # içte açık tüyler, arkada kısa kürk
        yv = lambda uq, vq, a: kulak(1, boy, np.asarray(uq, float), np.asarray(vq, float), **k)[a]; n = 26; uq = R.uniform(-.85, .85, n); P = yv(uq, R.uniform(.02, .30, n), 0); on_ = birim(np.array([math.sin(.45), -math.cos(.45), 0])); T, F, t, no = tuyler(P, np.repeat(on_[None], n, 0), np.stack([-uq * .25, np.full(n, -.1), np.ones(n)], 1), R.uniform(.05, .10, n), np.full(n, .0052), np.full(n, .30)); ty = renkver(hizli_ag('kt', T, F), hx(c['acik']) * (.65 + .55 * t)[:, None], 0, .8, 0, .2)
        n = 130; P = yv(R.uniform(-.80, .80, n), R.uniform(0, .80, n), 1) - on_ * .0035; T, F, t, no = tuyler(P, np.repeat(-on_[None], n, 0), np.tile([.12, .1, 1.], (n, 1)) + R.normal(size=(n, 3)) * .12, R.uniform(.03, .050, n), np.full(n, .0060), np.full(n, .10), yas=.2); C = hx(c['ana']) * (.72 + .42 * t)[:, None] * R.uniform(.88, 1.1, n)[no][:, None]; ty2 = renkver(hizli_ag('kt2', T, F), C, 0, .8, 0, .2); hi = birlestir([hi, ty, ty2], 'kulak_y'); g.koy(hi, s.bd(yaz_ag(hi)))
        def dus(vs, ince, yan=(1, -1)):
            VV, F4, F3, u4, u3, a4, a3 = [], [], [], [], [], [], []
            for x in yan:
                for yz in (0, 1):
                    b = len(VV); us = [-1, 0, 1]; m = len(us); G = [(uq, vq) for vq in vs for uq in us]
                    p = kulak(x, boy, np.array([q[0] for q in G], float), np.array([q[1] for q in G], float), **k)[yz]; VV += list(p); VV.append(kulak(x, boy, np.array([0.]), np.array([1.]), **k)[yz][0]); uvp = lambda uq, vq: ((uq * .5 * (1 - vq * .6) + .5) * .34 + yz * .36, vq); ters = yz == 1
                    G2 = lambda j, i: (us[i], vs[j])
                    for j in range(len(vs) - 1):
                        for i in range(m - 1): q = [(j, i), (j, i + 1), (j + 1, i + 1), (j + 1, i)]; q = q[::-1] if ters else q; F4.append([b + a * m + c_ for a, c_ in q]); u4 += [uvp(*G2(a, c_)) for a, c_ in q]; a4.append(yz)
                    for i in range(m - 1): q = [(len(vs) - 1, i), (len(vs) - 1, i + 1), None]; q = q[::-1] if ters else q; F3.append([b + len(vs) * m if e is None else b + e[0] * m + e[1] for e in q]); u3 += [uvp(0, 1) if e is None else uvp(*G2(*e)) for e in q]; a3.append(yz)
            o = karma_ag('kulak_d', s.bd(np.array(VV)), F4, F3, u4 + u3, a4 + a3); return o, np.repeat(agirlik_satir('head', s.isk)[None], len(VV), 0)
        l0 = dus([0, .30, .66], 1); s.ekle('kulak', hi, dus([0, .30, .66], 1, (1,))[0], 'head', onem, .012, lodlar=[l0, dus([0, .5], 1), dus([.02], 1)], norm=.35, golge=.6)
    def pence_yap(s, boy=.215, ayak=.052, onem=1.0):
        c = s.c; O = Obek('pence', c['pence'], 'pence', 2, .38)
        for x, S in IKI:
            sr = s.sirt[S]
            for i, (a, b, k, r) in enumerate(s.uc[S]): D = birim(b - a); l = boy * (.72 if i == 0 else (1., 1.04, 1., .88)[i - 1]); O.koy(b - D * .030, D * .92 + sr * .34, sr, l, r * 1.16, -sr * .52 + D * .06, 1.25, k)
        O.bitir(s, onem, .012); O = Obek('tirnak', c['pence'], 'pence', 1, .40)
        for x, S in IKI:
            for i, (a, b) in enumerate(s.parmak[S]): D = birim((b - a) * [1, 1, 0]); O.koy(b + [0, 0, .006] - D * .012, D + [0, 0, .20], (0, 0, 1), ayak * (.9 if i in (0, 3) else 1.05), .0115 * s.p.get('bacak', 1), (0, 0, -.55), 1.25, 'ball_' + S, 2, True)
        O.bitir(s, onem, .010)
    def dis_yap(s, onem=1.4):
        Y = lambda y: y if y > -.07 else -.07 + (y + .07) * .94; O = Obek('dis', s.c['dis'], 'pence', 1, .30); D = lambda d: s.bdy(d); up = lambda q: s.bd(q); alt_ = lambda q: s.bd(s.don(np.array(q, float))); k = s.kk; as_ = lambda a, b: alt_(b) - alt_(a)
        for x in (1, -1):
            O.koy(up([x * .0185, Y(-.219), .025]), D([x * .06, -.05, -1]), D([0, -1, 0]), .046 * k, .0088 * k, D([0, .30, 0]), 1.1, 'head', 0, True); p = [x * .0150, Y(-.203), -.004]; da = s.p.get('disalt', 1.); O.koy(alt_(p), as_(p, [x * (.0155 + .004 * (da - 1)), Y(-.206), .03]), D([0, -1, 0]), .036 * k * da, .0076 * k * (.5 + .5 * da), D([0, .28, 0]), 1.1, 'jaw', 1, True)
            for i in range(4): t = i / 3; O.koy(up([x * (.0225 + .0145 * t), Y(-.186 + .098 * t), .0225]), D([x * .1, 0, -1]), D([0, -1, 0]), (.015, .018, .023, .017)[i] * k, .0088 * k, (0, 0, 0), .8, 'head', 2, True)
            for i in range(3): t = i / 2; p = [x * (.0180 + .0140 * t), Y(-.170 + .085 * t), -.004]; O.koy(alt_(p), as_(p, [p[0], p[1], .03]), D([0, -1, 0]), .016 * k, .0084 * k, (0, 0, 0), .8, 'jaw', 2, True)
        for x in (.006, -.006): O.koy(up([x, Y(-.237), .026]), D([0, 0, -1]), D([0, -1, 0]), .012 * k, .0052 * k, (0, 0, 0), .8, 'head', 2, True)
        O.bitir(s, onem, .008)
    def kuyruk_yap(s, pts, kal, tris, adet=300, ad='kuyruk', renk=None, uc_renk=None, onem=.8, **z):
        c = s.c; pts = [np.array(p, float) for p in pts]; s.isk.zincir_ekle(ad, 'pelvis', [rig.g(p) for p in pts], **dict(dict(stiff=.10, damp=.90, grav=.35, wind=.3, yaricap=.03), **z)); P = np.array(pts); A = Alan(P.min(0) - .12, P.max(0) + .12, .008); n = len(pts) - 1
        for i in range(n): A.koni(pts[i], pts[i + 1], kal[i], kal[i + 1], .03)
        o = A.ag(ad); A.D -= .006; k = A.ag(ad + '_k'); lo = azalt(k, tris); bpy.data.objects.remove(k); w = lambda V: zincir_agirlik(s.isk, ad, pts, 'pelvis', V); U = lambda V: w(V) @ np.array([0. if q == s.isk.id('pelvis') else max(0, s.isk.names[q].startswith(ad) and int(s.isk.names[q][len(ad):]) + 1) for q in range(len(s.isk.names))]) / n
        def boya(P, N=None): t = np.clip(U(P), 0, 1)[:, None]; C = hx(renk or c['ana']) * (1 - t) + hx(c['sirt']) * t; k = ss(.72, .95, t[:, 0])[:, None]; return C * (1 - k) + hx(uc_renk or c['sirt']) * k
        def akis(P): d = np.zeros((len(P), 3)); i = np.clip((U(P) * n).astype(int), 0, n - 1); return birim(np.diff(P_, axis=0))[i] + np.array([0, .02, -.05])
        P_ = np.array(pts); renkver(o, boya(yaz_ag(o)) * .8, 0, .8, 0, .5); ty = s.tuyle(o, adet, lambda P, N: np.ones(len(P)), lambda P, N: np.full(len(P), .085), lambda P, N: np.full(len(P), .0125), .24, boya, ad + 't', akis=akis); s.ekle(ad, birlestir([o, ty], ad + '_y'), lo, lambda Vg: w(rig.bl(Vg)), onem, .035, 1, norm=.30, oranlar=(1, .5, .22), ada=100); s.kuyrukW = lambda P: w(np.atleast_2d(np.array(P, float)))[0]
# ---------------------------------------------------------------- renkler ve ayarlar
R_PENCELI = dict(ana='#3c434e', sirt='#2d333c', acik='#9aa4af', koyu='#292e37', avuc='#5a5660', kara='#20262f', yele=('#98a4af', '#e2e9ef', '#ffffff'), tutK=('#252b33', '#3a424d', '#58626e'), tutA=('#84909c', '#bcc6cf', '#eaf0f5'), pence=('#4a4038', '#a8977a', '#e2d6bb', '#f4ecd8'), isik='#48dcff', isik2='#d2fbff', agiz='#5a2430', dil='#a8484e', burun='#22262f', kulak='#8a6f78', dis=('#c9b890', '#efe6cc', '#f8f2e0'))
R_KOMUTAN = dict(R_PENCELI, ana='#373e49', sirt='#2a3038', acik='#838d98', post='#b3bec8', post2='#76838f', deri='#8a7464', postT=('#7c8995', '#b6c1cb', '#e4ebf0'), cizgi='#55626f', ip='#5a3d28')
AYAR = {'penceli': (dict(boy=1.83, kas=.78, kilo=.22, omuz=.6, kol=.4, el=.6, ayak=1.55, height=.95, boylar=dict(clavicle=1.12, upperarm=1.18, lowerarm=1.30, hand=1.4, fing1=1.45, thigh=.95, calf=.88), kallar=dict(spine_03=1.12, spine_02=1.0, spine_01=.88, upperarm=1.05, lowerarm=1.12, thigh=1.05, calf=.95, neck=1.6, hand=1.4), kay=dict(neck=(0, -.05, .09), head=(0, -.05, .07))), dict(en=1.14, de=1.12, bel=1.05, kol=1.10, el=1.12, bacak=1.12, boyun=1.15, kafa=1.10, egim=26, halka=(.56, .15, .24), tohum=7), R_PENCELI),
        'komutan_k': (dict(boy=1.88, kas=.95, kilo=.35, omuz=1.0, kol=.8, el=.7, ayak=1.55, height=.95, boylar=dict(clavicle=1.30, upperarm=1.18, lowerarm=1.27, hand=1.4, fing1=1.45, thigh=.95, calf=.88), kallar=dict(spine_03=1.36, spine_02=1.15, spine_01=.98, upperarm=1.35, lowerarm=1.42, thigh=1.22, calf=1.08, neck=1.9, hand=1.5), kay=dict(neck=(0, -.05, .09), head=(0, -.05, .07))), dict(en=1.42, de=1.28, bel=1.25, kol=1.40, el=1.22, bacak=1.30, boyun=1.35, kafa=1.06, egim=26, halka=(.56, .15, .24), tohum=11), R_KOMUTAN)}

def sacak(s, O, adet, olasi, boy=.15, en=.040, kalk=.40, onc=lambda i: 1 + i % 2, tohum=5):
    """gövdeye eşit aralıklı üç üçgenlik tutamlar serper (yalnız dış çizgiyi kırmak için)"""
    R = np.random.default_rng(tohum); s.R, R0 = R, s.R; P, N = ornekle(s.gh, 2400, olasi, R); s.R = R0; sec_ = [0]; d = np.linalg.norm(P - P[0], axis=1)
    while len(sec_) < adet: i = int(np.argmax(d)); sec_.append(i); d = np.minimum(d, np.linalg.norm(P - P[i], axis=1))
    P, N = P[sec_], N[sec_]; D = birim(birim(s.akis(P)) + N * kalk); ct = s.p.get('tutam', 1.)
    for i, (p, n, dd) in enumerate(zip(P, N, D)): O.koy(p - n * .020, dd, n, boy * R.uniform(.8, 1.2), en * R.uniform(.85, 1.15), (0, .02, -.22), .7, s.bagG(p), onc(i), True)
def ibik(s, O, bas, sirt, en=.050, ac_=38):
    """alından sırtın ortasına ibik: üst üste binen, sırayla iki yana dönen tutamlar. bas: [(yerel y, z, boy, D(y,z))], sirt: [(z, boy)]"""
    def don(D, N, i): D, N = birim(np.array(D, float)), np.array(N, float); N = birim(N - D * (N @ D)); a = math.radians(ac_) * (-1) ** i; return N * math.cos(a) + np.cross(D, N) * math.sin(a)
    for i, (y, z, b, d) in enumerate(bas): D = s.bdy([.13 * (-1) ** i, *d]); O.koy(s.bd([.006 * (-1) ** i, y, z]), D, don(D, s.bdy([0, -d[1], d[0]]), i), b, en * (.74 + .07 * i), s.bdy([0, .34, -.10]), .75, 'head', i % 2 if i else 0)
    for i, (z, b) in enumerate(sirt): p, n = s.yuz((.012 * (-1) ** i, .50, z), (0, -1, 0)); D = np.array([.15 * (-1) ** i, .80, .50]); O.koy(p - n * .02, D, don(D, (0, -.5, .85), i), b, en * (1.08 - .03 * i), (0, .05, -.45), .75, s.bagG(p), i % 2)
def ciftle(O, liste, kume=True):
    """iki yana aynalı tutam kümeleri: her yerde bir uzun, iki kısa sivri tutam. (P, D, N, boy, en, E, bag(yan), onc)"""
    for P, D, N, b, e, E, k, o in liste:
        for x, S in IKI:
            m = np.array([x, 1, 1]); P_, D_, N_ = np.array(P) * m, birim(np.array(D, float)) * m, np.array(N, float) * m; W = birim(np.cross(D_, N_)); bag = k(S) if callable(k) else k
            for j, (yan, l, w, o2) in enumerate(((0, .90, 1.10, o), (.46, .68, .92, o + 1), (-.44, .56, .86, 2)) if kume else ((0, 1., 1., o),)): O.koy(P_ + W * yan * e * 1.5, D_ + W * yan * .62 + birim(N_) * (.06 if j else 0), N_, b * l, e * w, np.array(E) * m, .8, bag, o2, True)
def tutamlar_ortak(s, kuyruk=True):
    """biçimi kıran kürk tutamları: omuz, dirsek, but, baldır, yanak, göğüs, kasık"""
    J, Z = s.J, s.Z; y = lambda *p: s.yuz(p, None if abs(p[1]) < .35 else (0, -np.sign(p[1]), 0))[0]; bg = lambda P: (lambda S: s.bagG(np.array(P) * [1 if S == 'l' else -1, 1, 1])); E, W, U, K, F = J['lowerarm_l'], J['hand_l'], J['upperarm_l'], J['calf_l'], J['foot_l']; ct = s.p.get('tutam', 1.); O = Obek('tutK', s.c['tutK'], ornek=3); O.carp, O.golge = ct, .58; p1, p2 = y(U[0] + .02, .10, U[2] + .02), y(U[0] + .06, .02, U[2] + .10); e1 = y(*(E + [0, .12, .01])); e2 = y(*(L(E, W, .30) + [0, .12, .02])); t1, t2 = y(.15, .30, Z(0) - .16), y(.17, .30, Z(0) - .30); b1, b2 = y(*(L(K, F, .22) + [0, .2, 0])), y(*(L(K, F, .52) + [0, .2, 0]))
    ciftle(O, [(p1, (.55, .65, -.45), (.4, .6, .7), .165, .044, (0, .1, -.3), bg(p1), 0), (p2, (.85, .25, -.25), (.2, .2, .9), .150, .040, (0, .1, -.4), bg(p2), 1), (e1, (.10, .90, -.30), (0, .3, .9), .170, .036, (0, 0, -.35), lambda S: 'lowerarm_' + S, 0), (e2, (.45, .70, -.55), (.3, .8, .3), .145, .031, (.1, 0, -.2), lambda S: 'lowerarm_' + S, 1), (t1, (.10, .55, -.85), (0, 1, .3), .185, .046, (0, -.1, -.2), bg(t1), 0), (t2, (.10, .50, -.85), (0, 1, .3), .165, .040, (0, -.1, -.2), bg(t2), 1), (b1, (.05, .62, -.80), (0, 1, .4), .155, .036, (0, -.1, -.2), lambda S: 'calf_' + S, 0), (b2, (.05, .66, -.75), (0, 1, .4), .130, .030, (0, -.1, -.2), lambda S: 'calf_' + S, 1)])
    for q, d, b, o in () if not kuyruk else ((.80, (0, .30, -1), .17, 0), (.62, (.10, .55, -.8), .13, 1), (.66, (-.12, .50, -.8), .13, 1)): P = L(*[np.array(z) for z in [(0, .24, Z(0) - .10), (0, .41, Z(0) - .51)]], q); O.koy(P, d, (0, 1, .2), b, .034, (0, .1, 0), .9, s.kuyrukW(P), o)
    def ol(P, N): t, _ = s.kolda(P); z = P[:, 2]; ark = ss(-.1, .6, N[:, 1]); yan = np.abs(N[:, 0]); return (t >= 0) * ss(1.70, 1.45, t) * (1 - np.exp(-((t - .56) / .16) ** 2)) * np.maximum(ark, ss(.3, .9, N[:, 2])) + (t < 0) * ((z < J['calf_l'][2] - .02) * ss(.14, .22, z) * ss(.2, .8, N[:, 1]) * 1.3 + (z > Z(1.2)) * (z < Z(3.7)) * ss(.06, .11, abs(P[:, 0])) * ss(-.1, .4, N[:, 1]) * yan * .8)
    sacak(s, O, s.p.get('sacak', 12), ol, .122, .044); O.bitir(s, 1.3, .03); O = Obek('tutA', s.c['tutA'], ornek=3); O.carp, O.golge = ct, .75; h = lambda q: s.bd(q); D = lambda q: s.bdy(q)
    ciftle(O, [(h((.066, .004, .052)), D((.62, .74, -.20)), D((.6, -.3, .6)), .130, .032, D((-.1, .2, -.2)), 'head', 0), (h((.066, .006, .016)), D((.55, .72, -.50)), D((.6, -.3, .4)), .140, .034, D((-.1, .2, -.2)), 'head', 1), (h((.050, .012, -.018)), D((.38, .62, -.80)), D((.6, -.3, .3)), .130, .032, D((-.1, .2, -.1)), 'head', 1)])
    for x, z, b, o in ((0, 3.72, .15, 0), (.055, 3.52, .13, 1), (-.055, 3.50, .13, 1), (0, 3.28, .12, 2)): P = y(x, -.4, Z(z)); O.koy(P + [0, .015, 0], (x * 1.2, -.42, -1), (0, -1, .3), b * 1.1, .040, (0, .15, -.1), .7, s.bagG(P), o)
    O.bitir(s, 1.3, .03); O = Obek('kasik', s.c['tutK'], ornek=2); O.carp = ct
    for x, yy, zz, b, o in ((.0, -.4, Z(.05), .19, 0), (.052, -.4, Z(.12), .16, 1), (-.052, -.4, Z(.12), .16, 1)): P = y(x, yy, zz); O.koy(P + [0, .02, 0], (x * .6, -.10, -1), (0, -1, .1), b, .046, (0, .06, 0), .6, s.bagG(P) * .5 + agirlik_satir('pelvis', s.isk) * .5, o)
    for x, zz, b, o in ((.0, Z(.30), .20, 0), (.070, Z(.12), .20, 0), (-.070, Z(.12), .20, 0)): P = y(x, .5, zz); O.koy(P - [0, .02, 0], (x * 2.2, .42, -1), (0, 1, .4), b, .062, (0, -.10, -.1), .6, agirlik_satir('pelvis', s.isk), o, True)
    O.bitir(s, 1.1, .03)
def penceli_kur(ad='penceli'):
    s = Figur(ad, *AYAR[ad]); J, Z = s.J, s.Z; s.govde_yap(770); s.el_yap(160); s.bas_yap(300, 88); s.goz_yap(); s.kulak_yap(.245, en=.045); s.pence_yap(); s.dis_yap(); s.kuyruk_yap([(0, .10, Z(.05)), (0, .24, Z(0) - .10), (0, .35, Z(0) - .29), (0, .41, Z(0) - .51)], (.040, .031, .025, .012), 50)
    N0 = J['neck'][2]; O = Obek('ibik', s.c['yele'], ornek=3, yum=.30); O.golge = .88; ibik(s, O, [(-.048, .128, .105, (.42, .90)), (-.012, .143, .140, (.58, .82)), (.026, .147, .165, (.74, .68)), (.062, .134, .185, (.90, .44)), (.092, .104, .205, (1, .12))], [(N0 + .03, .215), (N0 - .01, .22), (N0 - .05, .215), (N0 - .09, .205), (N0 - .13, .19), (N0 - .17, .175), (N0 - .21, .16), (N0 - .25, .14), (N0 - .29, .12)], .050); O.bitir(s, 1.3, .03)
    tutamlar_ortak(s); return s
def post_yap(s, O):
    """komutanın postu: boyunda kalın kürk halka, sırtta yere yakın inen beyaz deri (üç zincir), göğüste diş kolye"""
    from scipy.interpolate import RegularGridInterpolator as RG
    c, J, Z = s.c, s.J, s.Z; G = 'GOV'; sx, sz = abs(J['upperarm_l'][0]), J['upperarm_l'][2]; A = Alan((-.50, -.36, Z(3)), (.50, .36, sz + .30), .0075)
    for x, S in IKI:
        k = 'clavicle_' + S; pts = [((0, -.205, Z(3.36)), .046, G), ((x * .115, -.185, Z(3.62)), .066, G), ((x * .215, -.105, sz + .030), .078, {G: .5, k: .5}), ((x * .235, .030, sz + .062), .086, {G: .4, k: .6}), ((x * .165, .130, sz + .030), .084, G), ((0, .165, sz + .020), .086, G)]
        for (a, ra, ka), (b, rb, kb) in zip(pts, pts[1:]): A.koni(a, b, ra * .86, rb * .86, .03, ka if ka != G else kb)
        Pt = np.array([p[0] for p in pts], float); uz = np.linspace(0, 1, len(pts)) # yumrular: dışa ve aşağı sarkan kürk öbekleri
        for i, t in enumerate((.10, .27, .42, .56, .70, .86)):
            q, q2 = [np.array([np.interp(np.clip(v, 0, 1), uz, Pt[:, a]) for a in range(3)]) for v in (t, t + .03)]; q[0] *= 1; dis = birim(q - np.array([0, -.02, Z(3.72)])); asagi = birim(dis * .75 + np.array([0, 0, -.9])); A.elips(q + dis * .030 + np.array([0, 0, -.012]), (.050 + .010 * (i % 2), .034, .092 + .014 * (i % 2)), (asagi, q2 - q), .014, {G: .5, k: .5})
    o = A.ag('post'); D0 = A.D.copy(); A.D -= .008; k = A.ag('post_k'); lo = lo_yaka = azalt(k, 236); AY_ = A; bpy.data.objects.remove(k); ak = lambda P: np.stack([P[:, 0] * 1.4, (P[:, 1] + .0) * 1.2, -1 - 2 * abs(P[:, 1])], 1)
    def boya(P, N): k = ss(-.4, .8, N[:, 2])[:, None]; return hx(c['post2']) * (1 - k) + hx(c['post']) * k
    renkver(o, boya(yaz_ag(o), g.normaller(o)) * .74, 0, .85, 0, .4); ty = s.tuyle(o, 620, lambda P, N: np.ones(len(P)), lambda P, N: np.full(len(P), .125), lambda P, N: np.full(len(P), .0185), .34, boya, 'postt', akis=ak, kok=.66, uc=1.10); s.ekle('post', birlestir([o, ty], 'post_y'), lo, lambda Vg: A.agirlik(rig.bl(Vg), s.isk, s.gov, .03), .85, .04, 2)
    # sırt postu
    H = lambda u: .50 + .10 * abs(math.sin((u * 5.0 + .15) * math.pi)) - .07 * math.cos((u - .5) * 2 * math.pi)
    def f(u, v): x = (u - .5) * 2; w = L(.235, .47, v ** .8); z = L(sz + .050 - .06 * x * x, H(u), v); kv = (.008 + .030 * v) * (math.cos(x * 8.5) + .4 * math.cos(x * 19 + 1)); return np.array([x * w * (1 + .10 * math.sin(v * 9 + 2) * abs(x) ** 3), .175 + .045 * (1 - x * x) * (1 - v) + .27 * v ** .85 + kv - .17 * x * x * (1 - .35 * v), z])
    nu, nv = 40, 44; pe = g.yuzey('sirtpostu', lambda u, v: tuple(f(u, v)), nu, nv); V = yaz_ag(pe); n = g.normaller(pe); ters = n[:, 1].mean() < 0; dis_ = n * (-1 if ters else 1); hi0 = hizli_ag('sp', np.concatenate([V, V - dis_ * .010]), np.concatenate([izgara_yuz(nu, nv, not ters)[:, ::-1] if False else izgara_yuz(nu, nv, ters), izgara_yuz(nu, nv, not ters) + nu * nv])); nn = g.normaller(hi0)[:nu * nv]
    if nn[:, 1].mean() < 0: hi0.data.flip_normals()
    uv = np.stack(np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)), -1).reshape(-1, 2); C1 = hx(c['post2']) * (.70 + .2 * uv[:, 1:]); C2 = np.outer(np.ones(len(V)), hx(c['deri'])) * (.85 + .25 * np.sin(uv[:, :1] * 31) ** 2); renkver(hi0, np.concatenate([C1, C2]), 0, .85, 0, .4)
    def post_boya(P, N): # sırtı koyu çizgili, etekte grileşen post
        k = ss(.80, .45, P[:, 2])[:, None] * .75; q = (ss(.105, .025, abs(P[:, 0]) * (1 + .25 * np.sin(P[:, 2] * 21))) * .85)[:, None]; C = hx(c['post']) * (1 - k) + hx(c['post2']) * k; return C * (1 - q) + hx(c['cizgi']) * q
    g.koy(pe, V); pe.data.flip_normals() if ters else None; ty = s.tuyle(pe, 820, lambda P, N: np.ones(len(P)), lambda P, N: np.full(len(P), .150), lambda P, N: np.full(len(P), .0205), .22, post_boya, 'spt', akis=lambda P: np.stack([P[:, 0] * .5, np.full(len(P), .25), np.full(len(P), -1.)], 1), kok=.60, uc=1.12); bpy.data.objects.remove(pe)
    mu, mv = 9, 7; us, vs = np.linspace(0, 1, mu), np.linspace(0, 1, mv) ** .95; P = np.array([f(u, v) + (0, 0, (-.055 if i % 2 else .045) if j == mv - 1 else 0) for j, v in enumerate(vs) for i, u in enumerate(us)]); F = izgara_yuz(mu, mv, ters); lo = hizli_ag('sp_d', np.concatenate([P + [0, .012, 0], P - [0, .016, 0]]), np.concatenate([F, F[:, ::-1] + mu * mv, np.array([(a, b, b + mu * mv, a + mu * mv) for a, b in [(i, i + 1) for i in range(mu - 1)][::(1)] + [((mv - 1) * mu + i + 1, (mv - 1) * mu + i) for i in range(mu - 1)] + [((j + 1) * mu, j * mu) for j in range(mv - 1)] + [(j * mu + mu - 1, (j + 1) * mu + mu - 1) for j in range(mv - 1)]])]))
    import bmesh; b = bmesh.new(); b.from_mesh(lo.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(lo.data); b.free(); ZN = [('post_l', .20), ('post_o', .5), ('post_r', .80)][::-1]; Zp = []
    for ad, u in ZN: pts = [f(u, v) for v in (.10, .40, .70, 1.0)]; s.isk.zincir_ekle(ad, 'spine_03', [rig.g(q) for q in pts], stiff=.06, damp=.92, grav=1., wind=.7, yaricap=.06); Zp.append(((u - .5) * 2, [s.isk.id(ad + str(i)) for i in range(3)]))
    xs = np.array([q[0] for q in Zp]); sp = s.isk.id('spine_03')
    def w(Vg):
        V = rig.bl(Vg); v = np.clip((sz - .02 - V[:, 2]) / (sz - .02 - .50), 0, 1); x = V[:, 0] / np.interp(v, [0, .5, 1], [.25, .38, .48]); A_ = np.zeros((len(V), len(s.isk.names))); d = abs(x[:, None] - xs[None]); q = 1 / (d + .06) ** 2; q /= q.sum(1, keepdims=True); t = v * 3 + .35
        for i, (_, ids) in enumerate(Zp):
            for k in range(3): A_[:, ids[k]] += q[:, i] * np.clip(1 - abs(t - 1 - k), 0, 1) if k < 2 else q[:, i] * np.clip(t - 2, 0, 1)
            A_[:, sp] += q[:, i] * np.clip(1 - t, 0, 1)
        return A_
    s.postW = lambda P: w(rig.g(np.atleast_2d(P)))[0]; s.ekle('sirtpostu', birlestir([hi0, ty], 'sp_y'), lo, w, .85, .045, 1); T = Obek('postT', c['postT'], ornek=3, yum=.35); T.golge = .75
    for i, (x, yy, zz, D, b_, on) in enumerate([(.235, -.06, .10, (.75, -.35, -.10), .17, 0), (.285, .03, .12, (.95, .10, -.05), .19, 0), (.25, .12, .09, (.75, .55, -.10), .17, 0), (.15, .20, .09, (.35, .85, .05), .16, 1), (.16, -.17, .00, (.45, -.70, -.40), .14, 1), (.08, -.22, -.07, (.15, -.65, -.75), .13, 1)]): ciftle(T, [((x, yy, sz + zz - .03), D, (0, -.1, 1), b_, .044, (.05, .03, -.42), lambda S, x=x: {'clavicle_' + S: .5, 'spine_03': .5}, on)])
    pts_ = [np.array(p) for p in ((.030, -.215, Z(3.34)), (.115, -.190, Z(3.60)), (.215, -.110, sz + .02), (.240, .030, sz + .05), (.165, .135, sz + .02))]; uz_ = np.array([0, .29, .55, .78, 1.])
    for i, t in enumerate((.34, .46, .58, .70)):
        q = np.array([np.interp(t, uz_, [p[a] for p in pts_]) for a in range(3)]); dis = birim(q - np.array([0, -.02, Z(3.80)])); ciftle(T, [(q + dis * .035 + np.array([0, -.03, .01]), birim(dis * .8 + np.array([.10, -.25, -.80])), birim(dis + np.array([0, -.5, .2])), .135, .050, (0, .05, -.15), lambda S: {'clavicle_' + S: .3, 'spine_03': .7}, 1 + i % 2)], kume=False)
    for i, (u, v, D, b_, on) in enumerate([(.02, .42, (.8, .25, -.8), .15, 0), (.0, .72, (.75, .25, -.9), .16, 0), (.10, .99, (.30, .2, -1), .17, 0), (.30, 1., (.10, .15, -1), .16, 1)]):
        for x, uu in ((-1, u), (1, 1 - u)): P = f(uu, v); T.koy(P - np.array([D[0] * x, D[1], D[2]]) * .05, (D[0] * x, D[1], D[2]), (0, 1, .1), b_, .044, (0, .05, -.2), .7, s.postW(P), on)
    T.koy(f(.5, 1.) + [0, 0, .04], (0, .15, -1), (0, 1, .1), .17, .046, (0, .05, -.1), .7, s.postW(f(.5, 1.)), 0); T.bitir(s, 1.2, .03)
    # diş kolye: göğse oturan ip ve yedi diş
    # postun üstünden sarkan kolye: ip yakanın dışına oturur
    from mathutils import Vector
    bv = g.agac(kopya(lo_yaka, 'yk')); bpy.data.objects.remove(bpy.data.objects['yk']); K = Obek('kolye', c['pence'], 'pence', 1, .34); ip = []
    for t in np.linspace(-1, 1, 7):
        q = np.array([np.interp(abs(t) * .27, uz_, [p_[a_] for p_ in pts_]) for a_ in range(3)]) * [np.sign(t) if t else 0, 1, 1]; dis = birim(q - np.array([0, .02, Z(3.80)]) + np.array([0, -.10, 0])); h = bv.ray_cast(Vector(q + dis * .30), Vector(-dis)); ip.append((np.array(h[0]) if h[0] else q + dis * .08) + dis * .012)
    kb = lambda p: AY_.agirlik(np.atleast_2d(p), s.isk, s.gov, .03)[0]
    for i, p in enumerate(ip): O_ = 1 - abs(i - 3) / 3; K.koy(p + [0, 0, .014], ((i - 3) * .10, -.38, -1), (0, -1, .3), .135 + .055 * O_, .0225 + .004 * O_, ((3 - i) * .04, .10, 0), 1.0, kb(p), 0 if i % 2 else 1, basit=False)
    K.bitir(s, .9, .012); q = np.array(ip); yan = np.array([0, 0, .011]); V = np.concatenate([q + yan + [0, -.004, 0], q - yan + [0, -.004, 0]]); F = np.array([(i, i + 7, i + 8, i + 1) for i in range(6)]); lo = hizli_ag('ip', V, F); b = bmesh.new(); b.from_mesh(lo.data); b.to_mesh(lo.data); b.free(); lo.data.flip_normals() if g.normaller(lo)[:, 1].mean() > 0 else None; hi = hizli_ag('ip_y', V + [0, -.001, 0], F); hi.data.flip_normals() if g.normaller(hi)[:, 1].mean() > 0 else None; renkver(hi, hx(c['ip']), 0, .7, 0, .2); Wp = np.array([kb(p) for p in ip]); s.ekle('ip', hi, lo, lambda Vg: Wp[np.argmin(np.linalg.norm(rig.bl(Vg)[:, None] - q[None], axis=2), 1)], .6, .01, 0)
def komutan_kur():
    """Pençeli bedeni daha geniş, kuyruk postun altında kalır; ibik yalnız başta"""
    s = Figur('komutan_k', *AYAR['komutan_k']); J, Z = s.J, s.Z; s.govde_yap(830); s.el_yap(160); s.bas_yap(300, 88); s.goz_yap(); s.kulak_yap(.215); s.pence_yap(.19); s.dis_yap(); O = Obek('ibik', s.c['yele'], ornek=3, yum=.30); O.golge = .88; ibik(s, O, [(-.058, .128, .110, (.45, .90)), (-.022, .142, .155, (.55, .84)), (.018, .146, .190, (.62, .78)), (.056, .134, .210, (.72, .70)), (.090, .104, .215, (.86, .50))], [(J['neck'][2] + .02, .215), (J['neck'][2] - .035, .205)], .046); O.bitir(s, 1.3, .03); tutamlar_ortak(s, kuyruk=False); post_yap(s, None); return s
KUR = {'penceli': penceli_kur, 'komutan_k': komutan_kur}
def oran_bul(s, klipler=(('dur', 0), ('kos', 1), ('yuru', 1), ('pence1', 0), ('dur2', 0)), dosya='/home/user/Denizproje/kan-ve-dolunay/veri/k_kurtadam'):
    """kök yüksekliği çarpanı: ayak tabanı hareketlerde yere bassın (bacak oranı klip iskeletinden farklı)"""
    import json
    H = json.load(open(dosya + '.json')); b = open(dosya + '.bin', 'rb').read(); isk = s.isk; n = len(H['kemik']); J, B = np.array(isk.J), np.array(isk.B); L_ = lambda a, c: np.linalg.norm(J[isk.id(a)] - J[isk.id(c)]); o0 = (L_('thigh_l', 'calf_l') + L_('calf_l', 'foot_l')) / .84; uc = []
    for S in 'lr': T = s.J['ball_' + S]; uc += [('ball_' + S, rig.g(T + [0, y, .002 - T[2]])) for y in (.02, -.06, -.09)] + [('foot_' + S, rig.g(T + [0, .03, .002 - T[2]]))]
    D, K = [], []
    for ad, kos in klipler:
        k = H['klip'][ad]; q = np.frombuffer(b, '<i2', k['n'] * n * 4, k['o']).reshape(k['n'], n, 4) / 32767.; r = np.frombuffer(b, '<f4', k['n'] * 3, k['k']).reshape(k['n'], 3); Q, P = np.zeros((k['n'], n, 4)), np.zeros((k['n'], n, 3))
        for i in range(n):
            p = isk.parent[i]
            if p < 0: Q[:, i], P[:, i] = rig.qnorm(q[:, i]), r * o0
            else: Q[:, i] = rig.qmul(Q[:, p], rig.qnorm(q[:, i])); P[:, i] = P[:, p] + rig.qrot(Q[:, p], rig.qrot(rig.qinv(B[p]), J[i] - J[p]))
        y = np.stack([(P[:, isk.id(a)] + rig.qrot(rig.qmul(Q[:, isk.id(a)], rig.qinv(B[isk.id(a)])), c - J[isk.id(a)]))[:, 1] for a, c in uc], 1).min(1); m = np.percentile(y, 12) if kos else np.median(y); D.append(m); K.append(r[:, 1].mean())
    o = o0 * (1 - np.mean(np.array(D) / (np.array(K) * o0))); print('  ayak tabanı', {a: round(float(d), 3) for (a, _), d in zip(klipler, D)}, 'oran', round(o0, 3), '->', round(o, 3)); return round(float(o), 4)
def oran_yenile(ad, yerler):
    """hareket dosyası değişirse: pişirmeden, yalnız json'daki kök yüksekliğini yenile"""
    import json; from types import SimpleNamespace as O; H = json.load(open(yerler[0] + ad + '.json')); n = [k['n'] for k in H['kemik']]; isk = O(names=n, parent=[k['p'] for k in H['kemik']], J=[np.array(k['j']) for k in H['kemik']], B=[np.array(k['b']) for k in H['kemik']], id=n.index); H['ek']['oran'] = oran_bul(O(isk=isk, J={a: rig.bl(isk.J[i]) for i, a in enumerate(n)})); [json.dump(H, open(y + ad + '.json', 'w')) for y in yerler if os.path.exists(y + ad + '.json')]
def calistir(kur, argv):
    """ortak son: önizleme ya da pişirme"""
    T0 = time.time(); kip = argv[1] if len(argv) > 1 else 'bak'
    if kip == 'oran': return oran_yenile(argv[2], [KD_ + '/cikti/', '/home/user/Denizproje/kan-ve-dolunay/veri/'])
    sahne.temiz(); s = kur(); n = [(q[0], ucgen(q[7][0][0]) if q[7] else ucgen(q[2]) * (1 + len(q[8].get('kopya') or []))) for q in s.P]; print('kuruldu', round(time.time() - T0, 1), 'kemik', len(s.isk.names), 'ucgen', sum(a for _, a in n), n, flush=True)
    if kip in ('taslak', 'pisir'):
        k = Pis(s.ad, s.isk, s.k.taban(), KD_ + '/cikti'); [k.ekle(*q[:8], **q[8]) for q in s.P]; k.bicim = 'CONVEX' if kip == 'taslak' else 'CONCAVE'; k.pisir(*((512, 1, 10) if kip == 'taslak' else (512, 2, 20))); print('  LOD ucgenleri', {p['name']: [ucgen(p['lodlar'][i][0]) if p['lodlar'][i][0] else 0 for i in range(3)] if p['lodlar'] else ucgen(p['low']) for p in k.p}); print('  adalar', {p['name']: p['low'].get('ada_say') for p in k.p if p['low'].get('ada_say')}); k.yaz(lods=(1, .42, .15), ek=dict(oran=oran_bul(s, **s.p.get('basim', {})), goz=getattr(s, 'goz_yer', []), **s.p.get('bilgi', {})))
    print('sure', round(time.time() - T0, 1)); return s
if __name__ == '__main__': calistir(KUR.get(sys.argv[2] if len(sys.argv) > 2 else 'penceli'), sys.argv)
