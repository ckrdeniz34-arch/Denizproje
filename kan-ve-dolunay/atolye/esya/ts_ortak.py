"""Taş, maden, mezarlık ve yol eşyaları için ortak yardımcılar (statik.py üstüne kurulu, onu değiştirmez).
S = Statik + köşe başına boya, ışıma ve temas karanlığı; yontulmuş kaya, kristal, tahta gibi hazır şekiller."""
import sys, math, os, shutil, time
sys.path.insert(0, 'bl_lib')
import bpy, bmesh, numpy as np, sahne, rig, statik as st
from mathutils import Vector, Matrix, Euler
from statik import cevir, cek, boru, cogalt, egri
from pisir import uygula_mod, yaz_ag, sec
OYUN = '/home/user/Denizproje/kan-ve-dolunay/veri/'
RD = math.pi / 180
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))

class S(st.Statik):
    ao_uzak, ao_n, ao_boya = 1.6, 40, .42 # temas karanlığı: ışın boyu, sayı, renge yedirme payı
    def ekle(s, o, katman, renk=(1, 1, 1), boya=None, isikf=None, uvk=1.0, kenar=None, agirlik=True, sert=50, uvkay=None, acilim=None, **k):
        """boya: f(P, N) -> (n,) ya da (n,3) çarpan. isikf: f(P, N) -> 0..1. uvk: doku ölçeği. kenar: (en, çarpan) kırık kenarlar açık renk. P, N Blender uzayında"""
        if np.isscalar(renk): renk = (renk,) * 3
        super().ekle(o, katman, renk, sert=sert, **k)
        if agirlik and sert: m = o.modifiers.new('wn', 'WEIGHTED_NORMAL'); m.keep_sharp = True; uygula_mod(o)
        s.p[-1].update(boya=boya, isikf=isikf, uvk=uvk, kenar=kenar, uvkay=uvkay, acilim=acilim); return o
    def _parca(s, p):
        d = super()._parca(p); P, N = rig.bl(d['P']), rig.bl(d['N']); C = d['C'].astype(float)
        if s._af and s.ao_boya: a = s._af(d['P'], d['N']); C *= (1 - s.ao_boya + s.ao_boya * np.clip(a / .92, 0, 1))[:, None]
        if p['kenar']:
            T = P.reshape(-1, 3, 3); e = np.stack([np.linalg.norm(T[:, i] - T[:, (i + 1) % 3], axis=1) for i in range(3)], 1); ar = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); C *= np.repeat(np.where(ar / (e.max(1) + 1e-9) < p['kenar'][0], p['kenar'][1], 1.0), 3)[:, None]
        if p['boya']: b = np.asarray(p['boya'](P, N), float); C *= b[:, None] if b.ndim == 1 else b
        if p['isikf']: d['I'] = np.broadcast_to(np.asarray(p['isikf'](P, N), float), (len(P),)).copy()
        if p['acilim'] == 'kutu': # dünya eksenlerine izdüşüm: komşu yüzlerde doku sürer
            T = P.reshape(-1, 3, 3); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.argmax(np.abs(n) * [1, 1, .9], 1); a = np.where(k == 0, 1, 0); b = np.where(k == 2, 1, 2); i = np.arange(len(T)); d['U'] = (np.stack([T[i, :, a], T[i, :, b]], -1) / st.OLCEK[p['k']] + (k * .37)[:, None, None]).reshape(-1, 2)
        elif p['acilim']: # ('silindir', yarıçap): z ekseni çevresinde
            a = np.arctan2(P[:, 1], P[:, 0]).reshape(-1, 3); a = np.where(a - a[:, :1] > math.pi, a - 2 * math.pi, np.where(a - a[:, :1] < -math.pi, a + 2 * math.pi, a)); r = p['acilim'][1]; ust = np.abs(N[:, 2]) > .9; d['U'] = np.where(ust[:, None], P[:, :2], np.stack([a.ravel() * r, P[:, 2]], -1)) / st.OLCEK[p['k']]
        if p['uvk'] != 1: d['U'] = d['U'] * p['uvk']
        if p['uvkay']: d['U'] = d['U'] + np.array(p['uvkay'])
        d['C'] = np.clip(C, 0, 255); return d
    def ao(s, **k): return s._af
    def yaz(s, kopya=True, ao=True, **k):
        t = time.time(); s._af = st.Statik.ao(s, ornek=s.ao_n, uzak=s.ao_uzak) if ao else None; H = super().yaz(ao=ao, **k)
        V = np.concatenate([yaz_ag(p['o']) for p in s.p]); print('   boyut x %.2f..%.2f  y %.2f..%.2f  z %.2f..%.2f' % (V[:, 0].min(), V[:, 0].max(), V[:, 1].min(), V[:, 1].max(), V[:, 2].min(), V[:, 2].max()), 'carp', len(s.carp), round(time.time() - t, 1), 'sn')
        if kopya: [shutil.copy(f'{s.out}/{s.name}.{u}', OYUN) for u in ('json', 'bin')]
        return H

# ---- şekiller ----
def kutu(name, merkez, boyut, pah=0.0, don=(0, 0, 0), seg=1, alt=True):
    """pahlı kutu; don: derece (x, y, z). alt=False: altındaki yüz silinir (yere oturan)"""
    x, y, z = [b / 2 for b in boyut]; F = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)] + ([(0, 3, 2, 1)] if alt else [])
    o = sahne.ag(name, [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], F, smooth=False); o.location = merkez; o.rotation_euler = [a * RD for a in don]
    if pah: m = o.modifiers.new('b', 'BEVEL'); m.width = pah; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = .5
    bpy.context.view_layer.update(); return o
def direk(name, a, b, en, kalin=None, pah=0.0, don=0, uc=1.0, bol=1, egrilik=0.0, kapak=True):
    """a'dan b'ye dört köşe kiriş. uc: b ucunun incelme oranı; bol/egrilik: ortası bükük"""
    a, b = np.array(a, float), np.array(b, float); k = kalin or en; d = b - a; L = np.linalg.norm(d); d /= L; u = np.cross(d, [0, 0, 1.0]); u = np.array([1.0, 0, 0]) if np.linalg.norm(u) < 1e-3 else u / np.linalg.norm(u); w = np.cross(u, d); c, s_ = math.cos(don * RD), math.sin(don * RD); u, w = u * c + w * s_, w * c - u * s_; V, F = [], []
    for i in range(bol + 1):
        t = i / bol; q = a + d * L * t + w * egrilik * math.sin(t * math.pi); g = 1 + (uc - 1) * t
        for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): V.append(q + u * x * en / 2 * g + w * y * k / 2 * g)
    for i in range(bol):
        for j in range(4): F.append((i * 4 + j, i * 4 + (j + 1) % 4, i * 4 + 4 + (j + 1) % 4, i * 4 + 4 + j))
    F += [(3, 2, 1, 0), tuple(bol * 4 + j for j in range(4))]; o = sahne.ag(name, V, F, smooth=False); duz(o)
    if not kapak: b_ = bmesh.new(); b_.from_mesh(o.data); b_.faces.ensure_lookup_table(); bmesh.ops.delete(b_, geom=[b_.faces[len(F) - 2], b_.faces[len(F) - 1]], context='FACES_ONLY'); b_.to_mesh(o.data); b_.free() # uçları gömülü çubuk
    if pah: m = o.modifiers.new('b', 'BEVEL'); m.width = pah; m.segments = 1; m.limit_method = 'ANGLE'; m.angle_limit = .5
    return o
def duz(o):
    """yüz yönlerini dışa çevir"""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); o.data.update(); return o
def yontu(name, boyut, merkez=(0, 0, 0), tohum=0, kes=9, don=(0, 0, 0), pah=.03, dar=1.0, oran=(.72, .95), altsil=None, yatik=0.0, kose=4):
    """yontulmuş kaya: kutudan rastgele düzlemlerle köşeler kesilir. dar: üst ucun daralması. altsil: bu z'nin (yerel) altındaki yüzler atılır"""
    r = np.random.default_rng(tohum); x, y, z = [q / 2 for q in boyut]; b = bmesh.new(); kk = [(-1, -1), (1, -1), (1, 1), (-1, 1)] if kose == 4 else [(math.cos((j + r.random() * .5) / kose * 6.2832) * 1.06, math.sin((j + r.random() * .5) / kose * 6.2832) * 1.06) for j in range(kose)]; n_ = len(kk); vs = [b.verts.new((sx * x * (dar if sz > 0 else 1) + (yatik if sz > 0 else 0), sy * y * (dar if sz > 0 else 1), sz * z)) for sz in (-1, 1) for sx, sy in kk]
    for f in [tuple(range(n_))[::-1], tuple(range(n_, 2 * n_))] + [(j, (j + 1) % n_, (j + 1) % n_ + n_, j + n_) for j in range(n_)]: b.faces.new([vs[i] for i in f])
    ol = np.array([x, y, z])
    for i in range(kes):
        n = r.normal(size=3); n /= np.linalg.norm(n); n[2] = abs(n[2]) * .9 + .05 if r.random() < .75 else n[2]; n = n / ol; n /= np.linalg.norm(n); dv = max(v.co.dot(Vector(n)) for v in b.verts); p = Vector(n) * dv * r.uniform(*oran); g = b.verts[:] + b.edges[:] + b.faces[:]; q = bmesh.ops.bisect_plane(b, geom=g, plane_co=p, plane_no=Vector(n), clear_outer=True); e = [a for a in q['geom_cut'] if isinstance(a, bmesh.types.BMEdge)]
        if len(e) > 2: bmesh.ops.contextual_create(b, geom=e)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=.02); bmesh.ops.dissolve_limit(b, angle_limit=.09, verts=b.verts, edges=b.edges); bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if pah: bmesh.ops.bevel(b, geom=[e for e in b.edges], offset=pah, segments=1, affect='EDGES', profile=.5, clamp_overlap=True)
    if altsil is not None: bmesh.ops.delete(b, geom=[f for f in b.faces if max(v.co.z for v in f.verts) < altsil], context='FACES')
    me = bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o.location = merkez; o.rotation_euler = [a * RD for a in don]; bpy.context.view_layer.update(); return o
def prizma(name, taban, yon, boy, r, uc=.28, seg=6, tohum=0, sis=1.06, kay=.25, orta=True):
    """kristal: altıgen prizma, sivri eğik uç. yon: doğrultu, r: yarıçap, uc: ucun payı, sis: ortası şişkin"""
    q = np.random.default_rng(tohum); d = np.array(yon, float); d /= np.linalg.norm(d); u = np.cross(d, [0, 0, 1.0]); u = np.array([1.0, 0, 0]) if np.linalg.norm(u) < 1e-2 else u / np.linalg.norm(u); w = np.cross(d, u); p = np.array(taban, float); V, F = [], []; a0 = q.random() * 6.28; ra = 1 + (q.random(seg) - .5) * .26; an = a0 + (np.arange(seg) + (q.random(seg) - .5) * .34) / seg * 2 * math.pi; egk = (q.random(seg) - .5) * .5 * r
    halk = ((0, .92), (boy * (1 - uc) * .55, sis), (boy * (1 - uc), .96)) if orta else ((0, .96), (boy * (1 - uc), 1.0)); kn = len(halk)
    for h, k in halk:
        for i in range(seg): V.append(p + d * (h + (egk[i] if h > boy * .6 else 0)) + (u * math.cos(an[i]) + w * math.sin(an[i])) * r * k * ra[i])
    ka = q.random() * 6.28; V.append(p + d * boy + (u * math.cos(ka) + w * math.sin(ka)) * r * kay); t = kn * seg
    for h in range(kn - 1):
        for i in range(seg): j = (i + 1) % seg; F.append((h * seg + i, h * seg + j, h * seg + seg + j, h * seg + seg + i))
    for i in range(seg): F.append(((kn - 1) * seg + i, (kn - 1) * seg + (i + 1) % seg, t))
    return duz(sahne.ag(name, V, F, smooth=False))
def birlestir(objs, name=None):
    for o in objs: uygula_mod(o)
    V, F = [], []
    for o in objs: b = len(V); V += [tuple(v) for v in yaz_ag(o)]; F += [tuple(i + b for i in p.vertices) for p in o.data.polygons]
    n = name or objs[0].name; [bpy.data.objects.remove(o) for o in objs]; return sahne.ag(n, V, F, smooth=False)
def cevir_m(o, don=(0, 0, 0), kay=(0, 0, 0), olc=1.0):
    """ağı yerinde döndür, kaydır (köşelere işler)"""
    uygula_mod(o); M = Matrix.Translation(Vector(kay)) @ Euler([a * RD for a in don]).to_matrix().to_4x4() @ Matrix.Scale(olc, 4) @ o.matrix_world; o.data.transform(M); o.matrix_world = Matrix.Identity(4); o.data.update(); bpy.context.view_layer.update(); return o
def halka(name, merkez, R, r, n=8, m=4, don=(0, 0, 0), yay=360, bas=0):
    """tekerlek çemberi, demir halka: eksen y"""
    V, F = [], []; k = n if yay == 360 else n + 1
    for i in range(k):
        a = (bas + yay * i / n) * RD
        for j in range(m): b = (j + .5) / m * 2 * math.pi; q = R + r * math.cos(b); V.append((q * math.cos(a), r * math.sin(b), q * math.sin(a)))
    for i in range(n if yay == 360 else n):
        for j in range(m): i2, j2 = (i + 1) % k, (j + 1) % m; F.append((i * m + j, i * m + j2, i2 * m + j2, i2 * m + j))
    o = duz(sahne.ag(name, V, F)); o.location = merkez; o.rotation_euler = [a * RD for a in don]; bpy.context.view_layer.update(); return o
def tekerlek(name, R, en=.10, cem=.11, n=12, kol=6, gob=.13):
    """araba tekeri: (tahta ağı). eksen y, merkez başlangıçta. Kesiti dikdörtgen çember + kollar + göbek"""
    V, F = [], []
    for i in range(n):
        a = i / n * 2 * math.pi
        for q, y in ((R - cem, -en / 2), (R, -en / 2), (R, en / 2), (R - cem, en / 2)): V.append((q * math.cos(a), y, q * math.sin(a)))
    for i in range(n):
        for j in range(4): F.append((i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + (j + 1) % 4, ((i + 1) % n) * 4 + j))
    L = [duz(sahne.ag(name, V, F, smooth=False))]
    for i in range(kol): a = (i + .3) / kol * 2 * math.pi; L.append(direk('k', (gob * .7 * math.cos(a), 0, gob * .7 * math.sin(a)), ((R - cem * .7) * math.cos(a), 0, (R - cem * .7) * math.sin(a)), .055, .05))
    g = cevir('g', [(gob, -en * .95), (gob * 1.05, 0), (gob, en * .95)], 8); g.rotation_euler[0] = math.pi / 2; bpy.context.view_layer.update(); L.append(g); return birlestir(L, name)
# ---- boyalar ----
def zemin_kir(z1=.5, k=.62, z0=0.0): return lambda P, N: k + (1 - k) * ss(z0, z1, P[:, 2])
def yosun(guc=.6, renk=(.62, .86, .55), z1=1e3, esik=.35): return lambda P, N: 1 + (np.array(renk) - 1) * (guc * ss(esik, .9, N[:, 2]) * (1 - ss(z1 * .6, z1, P[:, 2])))[:, None]
def carpim(*f):
    def g(P, N):
        c = np.ones((len(P), 3))
        for q in f: b = np.asarray(q(P, N), float); c = c * (b[:, None] if b.ndim == 1 else b)
        return c
    return g
def benek(siddet=.16, olcek=.5, tohum=0):
    """iri, yumuşak renk dalgası: tek tip görünmesin"""
    from mathutils import noise; k = Vector((tohum * 3.7, tohum * 1.9, tohum * 5.3))
    return lambda P, N: 1 + siddet * np.array([noise.noise(Vector(p) / olcek + k) for p in P]) * 1.6
def yeni(ad): sahne.temiz(); s = S(ad); s._af = None; return s
