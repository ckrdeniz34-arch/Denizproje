"""Durağan nesneler (yapı, kaya, eşya, ağaç gövdesi): Blender nesnelerinden oyunun okuduğu tek ağ.
Malzeme adı = dokular dizisindeki katman. UV elle verilmez: her yüz kendi düzlemine (yatay eksen boyunca) metre ölçeğinde açılır.
Kullanım:
  s = Statik('kervansaray'); s.ekle(obj, 'tas'); s.ekle(obj2, 'kiris', boyuna=True, renk=(.9,.8,.7), detay=True); s.yaz(ao=True)
Koordinat: Blender (z yukarı, -y ön). Dışarıya glTF uzayı (x, z, -y) yazılır."""
import bpy, json, math, os, numpy as np
import rig, sahne
from pisir import uygula_mod, yaz_ag, sec, ucgen, kopya
KATMAN = ['tas', 'blok', 'siva', 'tahta', 'kiris', 'kiremit', 'padavra', 'mermer', 'demir', 'cam', 'bez', 'saz', 'kaya', 'kabuk', 'kaldirim', 'altin']
OLCEK = dict(tas=2.4, blok=2.4, siva=3.0, tahta=2.0, kiris=1.6, kiremit=2.0, padavra=2.0, mermer=2.0, demir=1.0, cam=1.0, bez=1.6, saz=2.0, kaya=4.0, kabuk=1.6, kaldirim=2.6, altin=1.0)  # doku kaç metrede bir tekrarlar
class Statik:
    def __init__(s, name, out='cikti'): s.name, s.out, s.p, s.kart, s.carp = name, os.path.abspath(out), [], [[], []], []; os.makedirs(s.out, exist_ok=True)
    def ekle(s, o, katman, renk=(1, 1, 1), boyuna=False, detay=False, ruzgar=None, isik=0.0, sert=35, uv=None):
        """renk: çarpan (0..1.27). boyuna: doku nesnenin en uzun ekseni boyunca (kiriş, direk). detay: uzaktan çizilmez. ruzgar: None | f(V_blender)->0..1.
        isik: kendi ışıması (pencere 0..1). sert: bu açıdan keskin kenarlar keskin görünür (None = hep yumuşak, 0 = hep düz)"""
        assert katman in KATMAN, katman; uygula_mod(o); o.data.materials.clear()
        if sert is None: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
        elif sert == 0: o.data.polygons.foreach_set('use_smooth', [False] * len(o.data.polygons))
        else: sec([o]); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(sert))
        s.p.append(dict(o=o, k=katman, renk=renk, boyuna=boyuna, detay=detay, ruzgar=ruzgar, isik=isik, uv=uv)); return o
    def _parca(s, p):
        o = p['o']; me = o.data; me.calc_loop_triangles(); V = yaz_ag(o); L = np.array([t.loops[:] for t in me.loop_triangles]).reshape(-1, 3); T = np.array([t.vertices[:] for t in me.loop_triangles]).reshape(-1, 3); cn = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', cn); R = np.array(o.matrix_world.to_3x3()); cn = cn.reshape(-1, 3) @ np.linalg.inv(R); cn /= np.linalg.norm(cn, axis=1, keepdims=True) + 1e-9
        a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; fn = np.cross(b - a, c - a); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-9; L, T, fn, ar = L[ok], T[ok], fn[ok], ar[ok]; fn = fn / ar[:, None]; ol = OLCEK[p['k']]
        if p['uv'] is not None: uv = np.asarray(p['uv'])[L]
        else:
            if p['boyuna']:
                C = V - V.mean(0); w, E = np.linalg.eigh(C.T @ C); ek = E[:, -1]; U = np.tile(ek, (len(fn), 1)); U = U - (U * fn).sum(1, keepdims=True) * fn; n = np.linalg.norm(U, axis=1, keepdims=True); alt = np.cross(fn, E[:, 0]); U = np.where(n > .2, U / np.maximum(n, 1e-6), alt / np.maximum(np.linalg.norm(alt, axis=1, keepdims=True), 1e-6)); W = np.cross(fn, U)
            else: U = np.cross([0, 0, 1.0], fn); n = np.linalg.norm(U, axis=1, keepdims=True); U = np.where(n > .05, U / np.maximum(n, 1e-6), [1.0, 0, 0]); W = np.cross(fn, U)
            P = V[T]; uv = np.stack([(P * U[:, None]).sum(-1), (P * W[:, None]).sum(-1)], -1) / ol; m = np.floor(uv.mean(1, keepdims=True)); uv = uv - m * (0 if p['boyuna'] else 0)
        rk = np.clip(np.array(p['renk'], float) * 200, 0, 255); wv = p['ruzgar'](V) if p['ruzgar'] else np.zeros(len(V)); n = len(T); vi = T.ravel(); return dict(P=rig.g(V[vi]), N=rig.g(cn[L.ravel()]), U=uv.reshape(-1, 2), K=np.full(n * 3, KATMAN.index(p['k'])), C=np.tile(rk, (n * 3, 1)), W=np.asarray(wv, float)[vi], I=np.full(n * 3, p['isik']), detay=p['detay'])
    def yaprak(s, p, yon, yukari, boy, en, hucre, esik=None, ton=1.0, ao=1.0, egim=.0, norm=None, lod=(0,), boy2=1):
        """yaprak kartı: p tutunduğu nokta (dal ucu), yon büyüdüğü yön, yukari kart yüzünün baktığı yön, boy/en metre, hucre atlas hücresi (0..15).
        esik 0..1: toprağın yaprak payı bunun altına inince bu kart dala çekilip kaybolur (None = rastgele). ton: renk çarpanı. ao: karanlıkta kalma. egim: ucun sarkması (m).
        norm: ışık yönü için sahte normal (taç merkezinden dışarı ver, yumuşak durur). lod: hangi ayrıntı düzeylerinde. boy2: boyuna bölme (kıvrılacaksa 2)"""
        p, d, u = np.array(p, float), np.array(yon, float), np.array(yukari, float); d /= np.linalg.norm(d) + 1e-9; x = np.cross(d, u); x /= np.linalg.norm(x) + 1e-9; n = np.cross(x, d); nn = np.array(norm, float) if norm is not None else n; nn = nn / (np.linalg.norm(nn) + 1e-9); r = np.random.default_rng(int(abs(p @ [917.3, 311.7, 71.9]) * 1000) % 2**31).random() if esik is None else esik
        for l in lod: s.kart[l].append((p, d, x, n, nn, boy, en, hucre, r, ton, ao, egim, boy2))
    # ---- çarpışma şekilleri (Blender uzayında yaz, oyun uzayına çevrilir). ustu=False: üstüne çıkılmaz, ince=True: kamera içinden geçer ----
    def _c(s, d, ustu, ince): d.update({} if ustu else {'at': 1}); d.update({'ince': 1} if ince else {}); s.carp.append({k: (round(float(v), 3) if not isinstance(v, str) else v) for k, v in d.items()})
    def carp_kutu(s, x, y, en_x, en_y, z0, z1, dondur=0, ustu=True, ince=False):
        """kutu: ortası (x, y), tam genişlikler en_x, en_y, alt z0, üst z1, dondur derece"""; s._c(dict(t='k', x=x, z=-y, hx=en_x / 2, hz=en_y / 2, a=math.radians(dondur), y0=z0, y1=z1), ustu, ince)
    def carp_silindir(s, x, y, r, z0, z1, ustu=True, ince=False): s._c(dict(t='s', x=x, z=-y, r=r, y0=z0, y1=z1), ustu, ince)
    def carp_rampa(s, x, y, en_x, en_y, z0, z_on, z_arka, dondur=0, ince=False):
        """üstü eğik kutu (merdiven, çatı yüzü, rampa): z_on = -y ucundaki üst kot, z_arka = +y ucundaki üst kot"""; s._c(dict(t='r', x=x, z=-y, hx=en_x / 2, hz=en_y / 2, a=math.radians(dondur), y0=z0, y1=z_arka, y2=z_on), True, ince)
    def _yaprak(s, K, add):
        P, V, N, U, C, I = [], [], [], [], [], []; b = 0
        for p, d, x, n, nn, boy, en, h, r, ton, ao, eg, b2 in K:
            hx_, hy_ = (h % 4) / 4, (h // 4) / 4; e = .004
            for j in range(b2 + 1):
                t = j / b2
                for k in (0, 1): P.append(p + d * boy * t + x * en * (k - .5) - np.array([0, 0, eg * t * t])); V.append((*p, r)); N.append(nn); U.append((hx_ + e + (.25 - 2 * e) * k, hy_ + e + (.25 - 2 * e) * (1 - t))); C.append((ton, ao * (.75 + .25 * t), t, 0))
            for j in range(b2): q = b + j * 2; I += [q, q + 1, q + 3, q, q + 3, q + 2]
            b += 2 * (b2 + 1)
        P, V, N = rig.g(np.array(P)), np.array(V), rig.g(np.array(N)); pv = rig.g(V[:, :3]); al = np.concatenate([P, pv]); lo, hi = al.min(0), al.max(0); sc = float((hi - lo).max()); q = lambda A, w: np.round(np.concatenate([(A - lo) / sc, w], 1) * 65535).astype('<u2'); m = len(P); assert m < 65536; C = np.array(C)
        return dict(v=m, t=len(I) // 3, min=[float(a) for a in lo], max=[float(a) for a in hi], olcek=sc, pos=add(q(P, np.zeros((m, 1)))), piv=add(q(pv, V[:, 3:])), nor=add(np.round(np.concatenate([N, np.zeros((m, 1))], 1) * 127).astype('i1')), tex=add(np.round(np.array(U) * 65535).astype('<u2')), ren=add(np.round(np.clip(C * [127, 255, 255, 0], 0, 255)).astype('u1')), ix=add(np.array(I, '<u2')))
    def ao(s, ornek=40, uzak=6.0, ofs=.02):
        """köşe başına gök açıklığı: Blender BVH ile yarı küre ışınları"""
        from mathutils.bvhtree import BVHTree; from mathutils import Vector
        VV, FF, b = [], [], 0
        for p in s.p: V = yaz_ag(p['o']); VV.append(V); FF += [tuple(i + b for i in f.vertices) for f in p['o'].data.polygons]; b += len(V)
        t = BVHTree.FromPolygons([Vector(v) for v in np.concatenate(VV)], FF); r = np.random.default_rng(1); D = r.normal(size=(ornek, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); memo = {}
        def f(P, N): # glTF uzayında
            P, N = rig.bl(P), rig.bl(N); out = np.empty(len(P))
            for i in range(len(P)):
                k = (*np.round(P[i], 2), *np.round(N[i], 1)); v = memo.get(k)
                if v is None:
                    n = N[i]; o = Vector(P[i] + n * ofs); h = 0.0; w = 0.0
                    for d in D:
                        c = float(d @ n)
                        if c < 0: d = -d; c = -c
                        if c < .08: continue
                        q = c * (1.0 if d[2] > -.2 else .55); w += q; hit = t.ray_cast(o, Vector(d), uzak)
                        if hit[0] is None: h += q if d[2] > -.2 else q * .7
                        else: h += q * min(1, hit[3] / uzak) ** 1.5 * .6
                    v = memo[k] = h / max(w, 1e-6)
                out[i] = v
            return out
        return f
    def yaz(s, ao=True, lod=None, ek=None, bol=60000):
        """tek dosya: parçalar 65 bin köşeyi aşarsa birden çok dilim. LOD0 = hepsi, LOD1 = detay olmayanlar (lod: ek sadeleştirme oranı)"""
        A = [s._parca(p) for p in s.p]; f = s.ao() if ao else None; blob = b''; H = dict(ad=s.name, lod=[], ek=ek or {}, carp=s.carp)
        def add(a):
            nonlocal blob; o = len(blob); b = a.tobytes(); blob += b + b'\0' * (-len(b) % 4); return o
        for lv in range(2):
            B = [a for a in A if lv == 0 or not a['detay']]
            if lv == 1 and len(B) == len(A): break
            G = {k: np.concatenate([b[k] for b in B]) for k in 'PNUKCWI'}; dil = []; n = len(G['P'])
            for s0 in range(0, n, bol // 3 * 3):
                g_ = {k: v[s0:s0 + bol // 3 * 3] for k, v in G.items()}; key = np.concatenate([np.round(g_['P'] * 500), np.round(g_['N'] * 50), np.round(g_['U'] * 512), g_['K'][:, None], np.round(g_['C'][:, :1])], 1).astype('i4'); _, fi, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); q = {k: v[fi] for k, v in g_.items()}; P = q['P']; lo, hi = P.min(0), P.max(0); sc = float((hi - lo).max()); um = float(abs(q['U']).max()) or 1.0; aoV = f(P, q['N']) if f else np.ones(len(P)); m = len(P)
                dil.append(dict(v=m, t=len(inv) // 3, min=[float(x) for x in lo], max=[float(x) for x in hi], olcek=sc, uv=um, pos=add(np.concatenate([np.round((P - lo) / sc * 65535), np.zeros((m, 1))], 1).astype('<u2')), nor=add(np.concatenate([np.round(q['N'] * 127), np.zeros((m, 1))], 1).astype('i1')), tex=add(np.round(q['U'] / um * 32767).astype('<i2')), ren=add(np.concatenate([q['C'], np.round(aoV * 255)[:, None]], 1).astype('u1')), kat=add(np.stack([q['K'], np.round(np.clip(q['W'], 0, 1) * 255), np.round(np.clip(q['I'], 0, 1) * 255), np.full(m, 255)], 1).astype('u1')), ix=add(inv.ravel().astype('<u2'))))
            H['lod'].append(dil)
        if s.kart[0]: H['yaprak'] = [s._yaprak(k, add) for k in s.kart if k]; print('  yaprak:', ' | '.join(f"LOD{i} {y['t']} ucgen" for i, y in enumerate(H['yaprak'])))
        open(f'{s.out}/{s.name}.bin', 'wb').write(blob); json.dump(H, open(f'{s.out}/{s.name}.json', 'w')); print(f"  {s.name}:", ' | '.join(f"LOD{i} " + '+'.join(str(d['t']) for d in l) + ' ucgen' for i, l in enumerate(H['lod'])), f'{len(blob) / 1024:.0f} KB'); return H
# ---- hızlı şekiller (Blender uzayı, metre) ----
def kutu(name, merkez, boyut, pah=0.0, dondur=0.0, seg=1):
    """merkez: (x,y,z) taban değil orta. pah: kenar kırma (m). dondur: z ekseninde derece"""
    x, y, z = [b / 2 for b in boyut]; o = sahne.ag(name, [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], smooth=False); o.location = merkez; o.rotation_euler[2] = math.radians(dondur)
    if pah: m = o.modifiers.new('b', 'BEVEL'); m.width = pah; m.segments = seg; m.limit_method = 'ANGLE'
    bpy.context.view_layer.update(); return o
def cevir(name, profil, seg=16, merkez=(0, 0, 0), kapali=False):
    """profil: [(yarıçap, z)...] z ekseninde döndürülür (sütun, kule, külah, kase)"""
    V, F = [], []; n = len(profil)
    for i in range(seg): a = i / seg * 2 * math.pi; V += [(r * math.cos(a), r * math.sin(a), z) for r, z in profil]
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1): F.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    if profil[0][0] > 1e-6 and not kapali: F.append(tuple(i * n for i in range(seg))[::-1])
    if profil[-1][0] > 1e-6 and not kapali: F.append(tuple(i * n + n - 1 for i in range(seg)))
    o = sahne.ag(name, V, F); m = o.modifiers.new('w', 'WELD'); m.merge_threshold = 1e-4; o.location = merkez; bpy.context.view_layer.update(); return o
def cek(name, cokgen, yukseklik, merkez=(0, 0, 0), eksen='z'):
    """2B çokgeni (saat yönünün tersi) yükselt. eksen='z': xy düzleminde, 'y': xz düzleminde (duvar profili, kalınlık y boyunca)"""
    n = len(cokgen); h = yukseklik; V = [(x, y, 0) for x, y in cokgen] + [(x, y, h) for x, y in cokgen]; F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    if eksen == 'y': V = [(x, h / 2 - z, y) for x, y, z in V]
    o = sahne.ag(name, V, F, smooth=False); o.location = merkez; bpy.context.view_layer.update(); return o
def boru(name, noktalar, yaricap, seg=8, ucu=None):
    """noktalar boyunca boru; yaricap sayı ya da liste (dal, halat, kök)"""
    P = np.array(noktalar, float); n = len(P); R = np.full(n, yaricap, float) if np.isscalar(yaricap) else np.array(yaricap, float); V, F = [], []; up = None
    for i in range(n):
        d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; u = np.cross(d, [0, 0, 1]) if up is None else up - d * (up @ d); u = np.array([1.0, 0, 0]) if np.linalg.norm(u) < 1e-3 else u; u /= np.linalg.norm(u); up = u; w = np.cross(d, u)
        for k in range(seg): a = k / seg * 2 * math.pi; V.append(P[i] + (u * math.cos(a) + w * math.sin(a)) * R[i])
    for i in range(n - 1):
        for k in range(seg): F.append((i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k))
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range((n - 1) * seg, n * seg))); return sahne.ag(name, V, F)
def cogalt(o, konumlar, name=None):
    """nesneyi [(x,y,z,dönme°,ölçek)] listesine göre çoğaltıp tek ağ yapar; asıl nesne silinir"""
    uygula_mod(o); V0 = yaz_ag(o); F0 = [tuple(p.vertices) for p in o.data.polygons]; V, F = [], []
    for q in konumlar:
        x, y, z, a, k = (list(q) + [0, 1])[:5] if len(q) < 5 else q[:5]; c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a)); b = len(V); V += [(x + (v[0] * c - v[1] * s_) * k, y + (v[0] * s_ + v[1] * c) * k, z + v[2] * k) for v in V0]; F += [tuple(i + b for i in f) for f in F0]
    n = name or o.name; bpy.data.objects.remove(o); return sahne.ag(n, V, F, smooth=False)
def egri(o, siddet=.04, olcek=1.5, tohum=0):
    """köşeleri gürültüyle hafifçe oynat: el yapımı, eskimiş dursun"""
    uygula_mod(o); from mathutils import noise, Vector; q = Vector((tohum * 7.3, tohum * 3.1, tohum * 5.7)); m = o.matrix_world
    for v in o.data.vertices: v.co += noise.noise_vector((m @ v.co) / olcek + q) * siddet
    o.data.update(); return o
def onizle(s, out, views=(20, 110, 200), size=None, center=None, res=(620, 520), samples=16, elev=16):
    """hızlı Cycles görünüşü (katman renkleriyle)"""
    R = dict(tas=(.42, .42, .44), blok=(.38, .38, .42), siva=(.68, .62, .52), tahta=(.35, .23, .14), kiris=(.2, .13, .08), kiremit=(.42, .16, .1), padavra=(.25, .22, .2), mermer=(.75, .74, .72), demir=(.12, .12, .14), cam=(1, .6, .2), bez=(.5, .05, .08), saz=(.55, .45, .25), kaya=(.35, .36, .38), kabuk=(.2, .15, .11), kaldirim=(.4, .39, .38), altin=(.8, .6, .2)); V = []
    for p in s.p: c = np.array(R[p['k']]) * np.array(p['renk']); p['o'].data.materials.clear(); p['o'].data.materials.append(sahne.mat('_', tuple(np.clip(c, 0, 1)), .75, emit=(1, .55, .2) if p['isik'] > 0 else None, es=3 * p['isik'])); V.append(yaz_ag(p['o']))
    V = np.concatenate(V); lo, hi = V.min(0), V.max(0); return sahne.goster(out, center=center or tuple((lo + hi) / 2), size=size or float(np.linalg.norm(hi - lo)) * .95, views=views, res=res, samples=samples, elev=elev)
