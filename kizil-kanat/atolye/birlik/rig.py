"""KD iskeleti: MakeHuman gövdesine ya da serbest eklemlere oturur, CC0 hareketleri (anim_human / anim_fox) olduğu gibi taşır.
Uzay: glTF (y yukarı, karakter +z'ye bakar, sol el +x). Blender'dan dönüşüm: g(x,y,z) = (x, z, -y).
Mantık: her kemiğin bağlama çerçevesi, kaynak iskeletin duruş çerçevesinin en küçük dönüşle hedef kemik yönüne çevrilmiş halidir;
böylece animasyonda hedefin küresel dönüşü kaynağınkiyle birebir aynı olur."""
import json, numpy as np, os
H = '/tmp/claude-0/s/783266936784/scratchpad/kd/'  # hareket kaynakları (CC0) burada
# ---- kuaterniyon (x,y,z,w) ----
def qmul(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); x1, y1, z1, w1 = np.moveaxis(a, -1, 0); x2, y2, z2, w2 = np.moveaxis(b, -1, 0)
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2, w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2], -1)
def qinv(q): return np.asarray(q, float) * [-1, -1, -1, 1]
def qrot(q, v):
    q = np.asarray(q, float); v = np.asarray(v, float); u, w = q[..., :3], q[..., 3:]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
def qnorm(q): q = np.asarray(q, float); return q / np.linalg.norm(q, axis=-1, keepdims=True)
def qaxis(ax, deg): ax = np.asarray(ax, float); ax = ax / np.linalg.norm(ax); a = np.radians(np.asarray(deg, float)) / 2; return np.concatenate([np.sin(a)[..., None] * ax, np.cos(a)[..., None]], -1)
def qfromto(a, b):
    a = np.asarray(a, float) / np.linalg.norm(a); b = np.asarray(b, float) / np.linalg.norm(b); d = float(a @ b)
    if d < -0.99999: ax = np.cross(a, [1, 0, 0]); ax = np.cross(a, [0, 1, 0]) if np.linalg.norm(ax) < 1e-3 else ax; return qaxis(ax, 180.0)
    return qnorm(np.append(np.cross(a, b), 1 + d))
def qslerp(a, b, t):
    a, b = np.asarray(a, float), np.asarray(b, float); d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); return qnorm(a * (1 - t) + b * t)
def qmat(q):
    x, y, z, w = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)

# ---- kaynak hareketler ----
class Kaynak:
    _c = {}
    def __new__(c, rig):
        if rig not in c._c: s = super().__new__(c); s._yukle(rig); c._c[rig] = s
        return c._c[rig]
    def _yukle(s, rig):
        J = json.load(open(H + f'anim_{rig}.json')); s.names, s.parent, s.clips, s.fps = J['names'], J['parent'], J['clips'], J['fps']; s.D = np.fromfile(H + f'anim_{rig}.bin', '<f4'); s.id = {n: i for i, n in enumerate(s.names)}
        q = np.array([r['r'] for r in J['rest']]); t = np.array([r['t'] for r in J['rest']]); s.rq, s.rp = s.fk(q[None], t[None]); s.rq, s.rp = s.rq[0], s.rp[0]
    def fk(s, q, t):
        Q, P = np.zeros_like(q, float), np.zeros_like(t, float)
        for b, p in enumerate(s.parent):
            if p < 0: Q[:, b], P[:, b] = q[:, b], t[:, b]
            else: Q[:, b] = qmul(Q[:, p], q[:, b]); P[:, b] = P[:, p] + qrot(Q[:, p], t[:, b])
        return qnorm(Q), P
    def clip(s, name):
        c = s.clips[name]; n = len(s.names); a = s.D[c['off']:c['off'] + c['n'] * n * 7].reshape(c['n'], n, 7).astype(float); return s.fk(qnorm(a[..., :4]), a[..., 4:])

# ---- insansı KD iskeleti: ad, ebeveyn, kaynak kemik, MH eklemi, MH ağırlık kemikleri ----
def _iki(l): return [(a + '_' + s, (p + '_' + s) if p.endswith('*') is False and p not in ('spine_03', 'pelvis') else p, c + '_' + s, j + '.' + s.upper(), [w + '.' + s.upper() for w in ws]) for s in 'lr' for a, p, c, j, ws in l]
INSAN = [('pelvis', None, 'pelvis', 'root', ['root', 'pelvis.L', 'pelvis.R']), ('spine_01', 'pelvis', 'spine_01', 'spine04', ['spine05', 'spine04']), ('spine_02', 'spine_01', 'spine_02', 'spine03', ['spine03']), ('spine_03', 'spine_02', 'spine_03', 'spine02', ['spine02', 'spine01', 'breast.L', 'breast.R']),
  ('neck', 'spine_03', 'neck_01', 'neck01', ['neck01', 'neck02', 'neck03']), ('head', 'neck', 'head', 'head', None), ('jaw', 'head', 'head', 'jaw', ['jaw', 'oris05', 'oris06', 'oris06.L', 'oris06.R', 'oris07.L', 'oris07.R', 'special04', 'tongue00', 'tongue01', 'tongue02', 'tongue03', 'tongue04', 'tongue05.L', 'tongue05.R', 'tongue06.L', 'tongue06.R', 'tongue07.L', 'tongue07.R'])] + _iki([
  ('clavicle', 'spine_03', 'clavicle', 'clavicle', ['clavicle', 'shoulder01']), ('upperarm', 'clavicle', 'upperarm', 'upperarm01', ['upperarm01', 'upperarm02']), ('lowerarm', 'upperarm', 'lowerarm', 'lowerarm01', ['lowerarm01', 'lowerarm02']), ('hand', 'lowerarm', 'hand', 'wrist', ['wrist', 'metacarpal1', 'metacarpal2', 'metacarpal3', 'metacarpal4']),
  ('fing1', 'hand', 'middle_01', 'finger3-1', ['finger2-1', 'finger3-1', 'finger4-1', 'finger5-1']), ('fing2', 'fing1', 'middle_02', 'finger3-2', ['finger2-2', 'finger3-2', 'finger4-2', 'finger5-2', 'finger2-3', 'finger3-3', 'finger4-3', 'finger5-3']), ('thumb', 'hand', 'thumb_01', 'finger1-1', ['finger1-1', 'finger1-2', 'finger1-3']),
  ('thigh', 'pelvis', 'thigh', 'upperleg01', ['upperleg01', 'upperleg02']), ('calf', 'thigh', 'calf', 'lowerleg01', ['lowerleg01', 'lowerleg02']), ('foot', 'calf', 'foot', 'foot', ['foot']), ('ball', 'foot', 'ball', 'toe3-1', ['toe%d-%d' % (a, b) for a in range(1, 6) for b in range(1, 4)])])
g = lambda v: np.stack([np.asarray(v)[..., 0], np.asarray(v)[..., 2], -np.asarray(v)[..., 1]], -1)   # blender -> glTF
bl = lambda v: np.stack([np.asarray(v)[..., 0], -np.asarray(v)[..., 2], np.asarray(v)[..., 1]], -1)  # glTF -> blender

class Iskelet:
    """names, parent (no), J: eklem konumu (glTF uzayı), B: bağlama dönüşü, src: kaynak kemik adı (None = ek kemik/zincir)"""
    def __init__(s, kaynak='human'): s.k = Kaynak(kaynak); s.names, s.parent, s.J, s.B, s.src, s.zincir, s.ek = [], [], [], [], [], [], {}
    def id(s, n): return s.names.index(n)
    def ekle(s, name, parent, pos, src=None, dir=None, B=None):
        p = s.id(parent) if parent else -1; s.names.append(name); s.parent.append(p); s.J.append(np.asarray(pos, float)); s.src.append(src); s.B.append(np.asarray(B, float) if B is not None else (s.B[p].copy() if p >= 0 else np.array([0, 0, 0, 1.0]))); s._dir = dir; return len(s.names) - 1
    def yonlendir(s, dirs=None):
        """bağlama çerçevelerini kemik yönlerinden kur; dirs: {ad: yön} elle verilenler"""
        k = s.k; dirs = dirs or {}
        for i, n in enumerate(s.names):
            if s.src[i] is None: continue
            b = k.id[s.src[i]]; y = qrot(k.rq[b], [0, 1.0, 0])
            if n in dirs: d = dirs[n]
            else:
                ch = [c for c in range(len(s.names)) if s.parent[c] == i and s.src[c] is not None and s.src[c] != s.src[i]]; pref = {'pelvis': 'spine_01', 'spine_03': 'neck', 'hand_l': 'fing1_l', 'hand_r': 'fing1_r', 'head': None}.get(n, ch[0] if ch else None)
                if isinstance(pref, str): pref = s.id(pref) if pref in s.names else None
                d = s.J[pref] - s.J[i] if pref is not None else None
            if d is None: p = s.parent[i]; s.B[i] = k.rq[b].copy() if n == 'head' or p < 0 else qmul(qmul(s.B[p], qinv(k.rq[k.id[s.src[p]]])), k.rq[b])
            else: s.B[i] = qmul(qfromto(y, d), k.rq[b])
        return s
    def zincir_ekle(s, name, parent, pts, stiff=0.12, damp=0.9, grav=1.0, wind=0.0, yaricap=0.0):
        """pts: glTF uzayında noktalar (ilk nokta bağlandığı yer). Kumaş, saç, kuyruk için yaylı kemik zinciri."""
        ids = []; par = parent
        for a in range(len(pts) - 1):
            d = np.asarray(pts[a + 1], float) - pts[a]; q = qfromto([0, 1, 0], d); ids.append(s.ekle(f'{name}{a}', par, pts[a], None, B=q)); par = f'{name}{a}'
        s.zincir.append(dict(name=name, ids=ids, son=np.asarray(pts[-1], float), stiff=stiff, damp=damp, grav=grav, wind=wind, r=yaricap)); return ids
    # --- hareket ---
    def oran(s):
        k = s.k; L = lambda P, a, b: np.linalg.norm(P[a] - P[b]); i = s.id; a = L(s.J, i('thigh_l'), i('calf_l')) + L(s.J, i('calf_l'), i('foot_l')); b = L(k.rp, k.id['thigh_l'], k.id['calf_l']) + L(k.rp, k.id['calf_l'], k.id['foot_l']); return a / b
    def poz(s, Q, P, olcek=None, duzelt=None):
        """kaynağın küresel dönüş/konum karelerini (F,B,4)/(F,B,3) hedefe taşı -> (dönüş F,b,4), (konum F,b,3)"""
        k = s.k; F = len(Q); n = len(s.names); o = olcek or s.oran(); RQ, RP = np.zeros((F, n, 4)), np.zeros((F, n, 3)); J = np.array(s.J)
        for b in range(n):
            p = s.parent[b]
            if s.src[b] is not None: RQ[:, b] = Q[:, k.id[s.src[b]]]
            elif p >= 0: RQ[:, b] = qmul(RQ[:, p], qmul(qinv(s.B[p]), s.B[b]))
            else: RQ[:, b] = s.B[b]
            if s.names[b] == 'jaw': RQ[:, b] = qmul(RQ[:, p], qmul(qinv(s.B[p]), s.B[b]))
            if duzelt and s.names[b] in duzelt: RQ[:, b] = qmul(RQ[:, b], duzelt[s.names[b]])
            RP[:, b] = P[:, k.id[s.src[b]]] * o if p < 0 else RP[:, p] + qrot(RQ[:, p], qrot(qinv(s.B[p]), J[b] - J[p]))
        return RQ, RP
    def deri(s, RQ, RP):
        """deri matrisleri (F,b,3,4): x' = M x (bağlama uzayından)"""
        R = qmat(qmul(RQ, qinv(np.array(s.B)))); t = RP - np.einsum('fbij,bj->fbi', R, np.array(s.J)); return np.concatenate([R, t[..., None]], -1)
    def uygula(s, M, V, I, W):
        """V: (n,3) glTF; I,W: (n,4)"""
        return np.einsum('nk,nkij,nj->ni', W, M[I], np.concatenate([V, np.ones((len(V), 1))], 1))

def insan(m, ek=()):
    """MH gövdesinden (mh.MH, ground() çağrılmış) insansı KD iskeleti"""
    r = m.rig(); s = Iskelet('human')
    for n, p, c, j, w in INSAN: s.ekle(n, p, g(r[j][0]), c)
    s.yonlendir({'head': g(r['head'][1]) - g(r['head'][0]), 'fing2_l': g(r['finger3-3.L'][1]) - g(r['finger3-2.L'][0]), 'fing2_r': g(r['finger3-3.R'][1]) - g(r['finger3-2.R'][0]), 'thumb_l': g(r['finger1-3.L'][1]) - g(r['finger1-1.L'][0]), 'thumb_r': g(r['finger1-3.R'][1]) - g(r['finger1-1.R'][0]), 'ball_l': g(r['toe3-3.L'][1]) - g(r['toe3-1.L'][0]), 'ball_r': g(r['toe3-3.R'][1]) - g(r['toe3-1.R'][0])}); return s

def oranla(m, boy=None, kal=None, kay=None, kafa=1.0):
    """MH gövdesinin oranlarını değiştir (yerinde): boy {kemik: uzunluk çarpanı}, kal {kemik: kalınlık çarpanı}, kay {eklem: glTF metre kayma, altındakiler de kayar}, kafa: baş büyüklüğü.
    Kemik adı '_l/_r' olmadan yazılırsa iki yana da uygulanır. Eklem küpleri ve yardımcı ağlar da birlikte gider, sonra insan(m) çağrılır."""
    from scipy.spatial import cKDTree
    boy, kal, kay = boy or {}, kal or {}, kay or {}; r = m.rig(); par = {x[0]: x[1] for x in INSAN}; J0 = {x[0]: g(r[x[3]][0]) for x in INSAN}; f = lambda d, n: d.get(n, d.get(n[:-2], 1.0) if n[-2:] in ('_l', '_r') else 1.0)
    kid = {'pelvis': 'spine_01', 'spine_01': 'spine_02', 'spine_02': 'spine_03', 'spine_03': 'neck', 'neck': 'head'}
    for a in 'lr': kid.update({f'{x}_{a}': f'{y}_{a}' for x, y in (('clavicle', 'upperarm'), ('upperarm', 'lowerarm'), ('lowerarm', 'hand'), ('hand', 'fing1'), ('fing1', 'fing2'), ('thigh', 'calf'), ('calf', 'foot'), ('foot', 'ball'))})
    def off(n):
        if n in kay: return np.array(kay[n], float)
        if n[:-2] in kay and n[-2:] in ('_l', '_r'): return np.array(kay[n[:-2]], float) * ([1, 1, 1] if n.endswith('_l') else [-1, 1, 1])
        return np.zeros(3)
    J1 = {}
    for n, p, *_ in INSAN:
        if p is None: J1[n] = J0[n].copy(); continue
        d = J0[n] - J0[p]
        if p == 'pelvis' and n.startswith('thigh'): d = d * [f(kal, 'pelvis'), 1, 1]
        elif p == 'spine_03' and n.startswith('clavicle'): d = d * [f(kal, 'spine_03'), f(boy, 'spine_03'), 1]
        elif kid.get(p) == n: d = d * f(boy, p)
        elif p in ('hand_l', 'hand_r'): d = d * f(kal, p)
        J1[n] = J1[p] + d + off(n)
    A = np.zeros((len(m.v), len(INSAN))); W = m.weights(); ad = {x[0]: i for i, x in enumerate(INSAN)}; kul = set()
    for n, p, c, j, ws in INSAN:
        for w in ws or []:
            kul.add(w)
            for v, x in W.get(w, []): A[v, ad[n]] += x
    for w, l in W.items():
        if w not in kul:
            for v, x in l: A[v, ad['head']] += x
    V0 = m.v * .1; t = A.sum(1); var = t > 1e-6; _, i = cKDTree(V0[var]).query(V0[~var]); A[~var] = A[var][i]; A /= A.sum(1, keepdims=True); V1 = np.zeros_like(V0)
    for n, i in ad.items():
        c = kid.get(n); th = f(kal, n)
        if n in ('head', 'jaw'): X = J1['head'] + (V0 - J0['head']) * kafa
        elif c is None: X = J1[n] + (V0 - J0[n]) * th
        else: a0, a1 = J0[c] - J0[n], J1[c] - J1[n]; L0 = np.linalg.norm(a0); u = a0 / L0; R = qmat(qfromto(a0, a1)); d = V0 - J0[n]; al = d @ u; pr = d - al[:, None] * u; X = J1[n] + ((al * np.linalg.norm(a1) / L0)[:, None] * u + pr * th) @ R.T
        V1 += A[:, i:i + 1] * X
    m.v = V1 * 10; return m
DORT = ['hips', 'spine_1', 'spine_2', 'spine_3', 'spine_4', 'spine_5', 'head', 'mouth', 'ear_1_l', 'ear_1_r'] + [f'{a}_{b}_{s}' for s in 'lr' for a, bs in (('front_leg', ('shoulder', 'upper', 'lower', 'ankle', 'foot')), ('back_leg', ('upper', 'lower', 'ankle', 'foot', 'toe'))) for b in bs] + ['tail_1', 'tail_2', 'tail_3', 'tail_4']
def dortayak(olcek=1.0, degis=None):
    """dört ayaklı kurt iskeleti: tilki hareketleriyle (anim_fox) birebir. degis: {ad: glTF konumu} ile eklem kaydır (oran değiştirmek için)"""
    s = Iskelet('fox'); k = s.k
    for n in DORT:
        p = k.parent[k.id[n]]
        while p >= 0 and k.names[p] not in DORT: p = k.parent[p]
        s.ekle(n, k.names[p] if p >= 0 else None, (degis or {}).get(n, k.rp[k.id[n]]) * np.array(olcek), n, B=k.rq[k.id[n]])
    return s

def mh_agirlik(m, isk):
    """MH köşelerinin KD kemiklerine yoğun ağırlık matrisi (köşe, kemik)"""
    W = m.weights(); N = len(m.v); A = np.zeros((N, len(isk.names))); used = set()
    for n, p, c, j, ws in INSAN:
        if ws is None: continue
        for w in ws:
            used.add(w)
            for v, x in W.get(w, []): A[v, isk.id(n)] += x
    for w, l in W.items():
        if w not in used:
            for v, x in l: A[v, isk.id('head')] += x
    s = A.sum(1, keepdims=True); A = np.where(s > 0, A / np.maximum(s, 1e-9), 0); return A

def ilk4(A, k=4, esik=0.02):
    """yoğun ağırlık -> en büyük 4 (indis, ağırlık)"""
    I = np.argsort(-A, 1)[:, :k]; W = np.take_along_axis(A, I, 1); W[W < esik] = 0; W /= np.maximum(W.sum(1, keepdims=True), 1e-9); return I, W
