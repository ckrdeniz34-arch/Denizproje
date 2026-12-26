"""Yapı önizlemesi: tarayıcı açmadan, embree ile oyundakine yakın görüntü (16-yapi.js BOYA gölgelendiricisinin sadeleştirilmiş eşi: katman dokusu, normal, leke, güneş gölgesi, gök ışığı, pus, ton eğrisi).
Tek çekirdek, ~600 MB, resim başına birkaç saniye. Yalnız atölyede kullanılır; son söz her zaman oyundaki resimdedir.
   from bak_yapi import Sahne;  s = Sahne(gok='sis');  s.ekle('fener', y=0);  s.su();  s.ciz('cikti.png', goz=(60, 20, 60), hedef=(0, 18, 0), fov=50)
   s.ekle(ad, x, y, z, yon, lod=0, sx=1, v=değişke, sn=yıkılmanın saniyesi, gizle=('cati',), klasor=...)"""
import os, sys, json, math, numpy as np
BU = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BU)); VERI = KOK + '/veri/'; sys.path.insert(0, KOK + '/atolye'); sys.path.insert(0, BU)
import kkv
from PIL import Image
GR = dict(cati=1, hurdic=2, sancak=3, doner=4, kapi=5, mazgal=6, yigin=7)
YUZ = dict(blok=(.84, .10, 1, 1, 1), moloz=(.88, .06, 1, 1, 1), arduvaz=(.74, .20, .8, .2, 1), padavra=(.86, .08, .8, .3, 1), saz=(.95, 0, .8, .3, 1), tahta=(.80, .10, .8, .6, 1), siva=(.92, 0, .9, 1, 1), kesme=(.82, .10, .8, .8, 1), demir=(.55, .30, .4, .3, 1), ic=(.95, 0, .6, .3, 1))
f4 = np.float32
def _bir(v): return v / np.sqrt(np.maximum((v * v).sum(-1, keepdims=True), 1e-20))
def _gec(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _sekiz(e):  # GLSL sekizAc
    n = np.stack([e[:, 0], e[:, 1], 1 - np.abs(e[:, 0]) - np.abs(e[:, 1])], 1); t = np.maximum(-n[:, 2], 0); n[:, 0] += np.where(n[:, 0] >= 0, -t, t); n[:, 1] += np.where(n[:, 1] >= 0, -t, t); return _bir(n)
class Doku:
    """bütün katmanlar ve küçültülmüş boyları (0: tam boy)"""
    tek = None
    def __new__(c):
        if c.tek is None:
            s = c.tek = super().__new__(c); j = json.load(open(VERI + 'yapi_doku.json')); s.kat = j['kat']; s.karo = np.array(j['karo'], f4); s.pal = np.array(j['pal'], f4); s.yz = np.array([YUZ[a] for a in s.kat], f4); s.mip = []
            K = []
            for a in s.kat: im = np.asarray(Image.open(VERI + f'yapi_doku_{a}.png').convert('L')); n = im.shape[1]; K.append(np.stack([im[k * n:(k + 1) * n] for k in range(4)], -1)[::1])
            D = np.stack(K); s.mip.append(D)
            while D.shape[1] > 4: q = D.astype(np.uint16); D = ((q[:, ::2, ::2] + q[:, 1::2, ::2] + q[:, ::2, 1::2] + q[:, 1::2, 1::2] + 2) >> 2).astype('u1'); s.mip.append(D)
            im = np.asarray(Image.open(VERI + 'yapi_kir.png').convert('L')); n = im.shape[1]; s.kir = np.stack([im[k * n:(k + 1) * n] for k in range(4)], -1).astype(f4) / 255
        return c.tek
    def oku(s, kat, uv, lod):  # iki doğrultuda yumuşak, en yakın küçültme
        o = np.zeros((len(kat), 4), f4); l = np.clip(np.round(lod), 0, len(s.mip) - 1).astype(int)
        for q in np.unique(l):
            i = np.where(l == q)[0]; D = s.mip[q]; n = D.shape[1]; a = (uv[i, 0] % 1) * n - .5; b = (uv[i, 1] % 1) * n - .5; x, y = np.floor(a).astype(int), np.floor(b).astype(int); fx, fy = (a - x)[:, None], (b - y)[:, None]; k = kat[i]; g = lambda dx, dy: D[k, (y + dy) % n, (x + dx) % n].astype(f4)
            o[i] = (g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy
        return o / 255
    def leke(s, uv):
        n = s.kir.shape[0]; a = (uv[:, 0] % 1) * n; b = (uv[:, 1] % 1) * n; return s.kir[b.astype(int) % n, a.astype(int) % n]
class Gok:
    def __init__(s, ad):
        b = kkv.oku(VERI + f'gok_{ad}.kkv')['bilgi']; s.gun = np.array(b['gunYon'], f4); s.gun /= np.linalg.norm(s.gun); s.gr = np.array(b['gunRenk'], f4); s.sh = np.array(b['sh'], f4); s.e0 = b['e0']; im = Image.open(VERI + f'gok_{ad}.png').convert('RGB').resize((2048, 512), Image.LANCZOS); k = Image.open(VERI + f'gok_{ad}_k.png').convert('RGB').resize((2048, 512), Image.LANCZOS)
        s.g = (np.asarray(im).astype(f4) / 255) ** 2.2 * np.exp2(np.asarray(k).astype(f4)[..., :1] / 255 * b['kazanc']) * b['taban']; kk = s.g.reshape(32, 16, 64, 32, 3).mean((1, 3)); w = np.exp(-np.arange(-4, 5) ** 2 / 8.); w /= w.sum(); q = np.pad(kk, ((4, 4), (0, 0), (0, 0)), mode='edge'); q = sum(w[i] * np.roll(q, i - 4, 1) for i in range(9)); s.b = sum(w[i] * np.roll(q, i - 4, 0) for i in range(9))[4:-4].astype(f4)
        s.sis = dict(sis=(.00105, 1 / 150., 0, 7, .36, .70), altin=(.00019, 1 / 330., 0, 5, .42, .76)).get(ad, (.0003, 1 / 300., 0, 5, .3, .7)); s.doy = dict(sis=1.22, altin=1.30).get(ad, 1.2)
    def uv(s, d): return np.arctan2(d[:, 0], -d[:, 2]) / (2 * math.pi) + .5, np.clip((90 - np.degrees(np.arcsin(np.clip(d[:, 1], -1, 1)))) / (90 - s.e0), 0, .9999)
    def oku(s, d, bul=False):
        u, v = s.uv(d); G = s.b if bul else s.g; h, w = G.shape[:2]; a, b = u * w - .5, v * h - .5; x, y = np.floor(a).astype(int), np.floor(b).astype(int); fx, fy = (a - x)[:, None], (b - y)[:, None]; g = lambda i, j: G[np.clip(y + j, 0, h - 1), (x + i) % w]; return (g(0, 0) * (1 - fx) + g(1, 0) * fx) * (1 - fy) + (g(0, 1) * (1 - fx) + g(1, 1) * fx) * fy
    def ortam(s, n): x, y, z = n[:, 0:1], n[:, 1:2], n[:, 2:3]; S = s.sh; return np.maximum(S[0] + S[1] * y + S[2] * z + S[3] * x + S[4] * (x * y) + S[5] * (y * z) + S[6] * (3 * z * z - 1) + S[7] * (x * z) + S[8] * (x * x - y * y), 0)
    def pus(s, c, d, L, gy):
        yo, eg, tb, mx, g0, g1 = s.sis; h0 = np.clip((gy - tb) * eg, -3, 30); dh = d[:, 1] * L * eg; f = np.where(np.abs(dh) > .001, (1 - np.exp(-dh)) / np.where(np.abs(dh) > .001, dh, 1), 1 - dh * .5); t = np.minimum(yo * L * np.exp(-h0) * f, mx)[:, None]; T = np.exp(-t * np.array([.82, 1., 1.22], f4)); e = _bir(np.stack([d[:, 0], np.maximum(d[:, 1], 0) * .6 + .045, d[:, 2]], 1)); mu = d @ s.gun; sac = s.gr * ((1 - g1 * g1) / (12.566 * np.maximum(1 + g1 * g1 - 2 * g1 * mu, 1e-3) ** 1.5) * g0)[:, None]; return c * T + (s.oku(e, True) + sac) * (1 - T)
def agx(c, doy=1.22, karsit=(1.6, 1.3, .47)):
    A = np.array([[.842479062253094, .0423282422610123, .0423756549057051], [.0784335999999992, .878468636469772, .0784336], [.0792237451477643, .0791661274605434, .879142973793104]]).T; v = np.maximum(c, 1e-10) @ A.T; v = np.clip((np.log2(np.maximum(v, 1e-10)) + 12.47393) / 16.5, 0, 1); a = v * v; b = a * a; v = 15.5 * b * a - 40.14 * b * v + 31.96 * b - 6.868 * a * v + .4298 * a + .1191 * v - .00232; v = np.clip(v, 0, 1)
    w = karsit[2]; v = np.where(v < w, w * (np.maximum(v, 1e-6) / w) ** karsit[0], 1 - (1 - w) * ((1 - v) / (1 - w)) ** karsit[1]); l = (v @ np.array([.2126, .7152, .0722]))[..., None]; v = l + (v - l) * doy; B = np.array([[1.19687900512017, -.0528968517574562, -.0529716355144438], [-.0980208811401368, 1.15190312990417, -.0980434501171241], [-.0990297440797205, -.0989611768448433, 1.15107367264116]]).T; return np.clip(v @ B.T, 0, 1)
_on = {}
def model(ad, klasor=VERI):
    y = klasor + f'yapi_{ad}.kkv'; k = (y, os.path.getmtime(y))
    if k not in _on: _on[k] = kkv.oku(y)
    return _on[k]
def poz(d, v, kare):  # yıkılma izi: kare -> (yer değiştirme, dördey)
    n = d['bilgi']['parca']; q = np.cumsum(d[f'z{v}'].astype(int), 0).reshape(-1, n, 7).astype(f4); f = min(max(kare, 0), len(q) - 1); a = int(f); b = min(a + 1, len(q) - 1); w = f - a; D = (q[a, :, :3] * (1 - w) + q[b, :, :3] * w) / 64; R = _bir(q[a, :, 3:]) * (1 - w) + _bir(q[b, :, 3:]) * w; return D, _bir(R)
def zemin_payi(d, v, kare, yuk):  # 16-yapi.js zeminYaz: parça son yerindeki zemine göre kaydırılır, düşme payıyla orantılı. yuk(x, z): yerel eksende zemin
    b = d['bilgi']; n = b['parca']; q = np.cumsum(d[f'z{v}'].astype(int), 0).reshape(-1, n, 7).astype(float); C = d['m'][:, :3]; s = q[-1, :, :3]; K = len(q); dy = np.clip(yuk(C[:, 0] + s[:, 0] / 64, C[:, 2] + s[:, 2] / 64) - b.get('zem0', 0), -45, 4); oyn = np.abs(s).sum(1) > 15; f = np.arange(K)[:, None] / (K - 1); pay = np.where(s[:, 1] < -32, q[:, :, 1] / np.where(s[:, 1] < -32, s[:, 1], 1), f) * oyn; pay = np.maximum.accumulate(np.clip(pay, 0, 1), 0); k = min(max(kare, 0), K - 1); a = int(k); e = min(a + 1, K - 1); return dy * (pay[a] * (1 - (k - a)) + pay[e] * (k - a))
def don(q, v): t = 2 * np.cross(q[:, :3], v); return v + q[:, 3:4] * t + np.cross(q[:, :3], t)
class Sahne:
    def __init__(s, gok='sis'): s.gok = Gok(gok); s.d = Doku(); s.L = []; s.suVar = False; s.isikli = 1.
    def _koy(s, P, N, uv, kat, ek, tip, tri): ek = np.concatenate([ek, np.full((len(ek), 1), s.isikli)], 1); s.L.append((P.astype(f4), N.astype(f4), uv.astype(f4), kat.astype(np.int16), ek.astype(f4), tip, tri.astype(np.int64)))
    def ekle(s, ad, x=0, y=0, z=0, yon=0, lod=0, sx=1., v=None, sn=None, gizle=(), klasor=VERI, isik=1., toh=.3, hz=None, kare=None, yuk=None):
        d = model(ad, klasor); b = d['bilgi']; c, sn_ = math.cos(yon), math.sin(yon); g = {GR[q] for q in gizle}; cev = lambda p: np.stack([p[:, 0] * c - p[:, 2] * sn_, p[:, 1], p[:, 0] * sn_ + p[:, 2] * c], 1); yik = v is not None; o = np.array([x, y, z], f4); s.isikli = 0. if yik else 1.
        if yik: kr = kare if kare is not None else sn * (hz or (24 if v and b.get('madde') != 'ahsap' else 20)); D, R = poz(d, v, kr); C = d['m'][:, :3]; D = D.copy(); D[:, 1] += zemin_payi(d, v, kr, yuk) if yuk else 0
        def tasi(P, w): p = w & 255; return don(R[p], P - C[p]) + C[p] + D[p]
        p = d[f'p{lod}']; w = p[:, 3].astype(int); P = p[:, :3] / 256.; n = d[f'n{lod}']; N = _sekiz((n[:, :2].astype(f4) - 128) / 127); k = d[f'k{lod}']; T = d[f'i{lod}'].reshape(-1, 3).astype(int)
        if yik: P = tasi(P, w); N = don(R[w & 255], N)
        if g: T = T[~np.isin(w[T[:, 0]] >> 8, list(g))]
        P = P * [sx, 1, 1]; ek = np.stack([n[:, 2] / 255., n[:, 3] / 127., k[:, 2] / 127. - 1, k[:, 1] / 255. * (isik if not yik else 1), np.full(len(P), toh), P[:, 1]], 1); s._koy(cev(P) + o, cev(N), d[f't{lod}'] / 4096., k[:, 0], ek, 0, T)
        if yik and 'q' in d: q = d['q']; w = q[:, 3].astype(int) & 0xffff; P = q[:, :3] / 256.; R0 = P.copy(); P = tasi(P, w) * [sx, 1, 1]; ek = np.stack([np.full(len(P), 190 / 255.), np.full(len(P), 118 / 127.), np.zeros(len(P)), np.zeros(len(P)), np.full(len(P), toh), P[:, 1]], 1); T = d['j'].reshape(-1, 3).astype(int); T = T[~np.isin((w[T[:, 0]] >> 8) & 7, list(g))] if g else T; s._koy(cev(P) + o, R0, np.zeros((len(P), 2)), w >> 11, ek, 1, T)
        return b
    def ucgenler(s, P, T, renk=(.16, .15, .13), tip=2, pr=.9): P = np.asarray(P, f4); T = np.asarray(T, int); ek = np.zeros((len(P), 6), f4); ek[:, :3] = renk; ek[:, 3] = pr; s._koy(P, np.zeros_like(P), np.zeros((len(P), 2)), np.zeros(len(P), int), ek, tip, T)
    def zemin(s, y=0., r=400., renk=(.17, .155, .13)): s.ucgenler([[-r, y, -r], [r, y, -r], [r, y, r], [-r, y, r]], [[0, 2, 1], [0, 3, 2]], renk)
    def su(s, y=0., r=6000.): s.suVar = True; s.ucgenler([[-r, y, -r], [r, y, -r], [r, y, r], [-r, y, r]], [[0, 2, 1], [0, 3, 2]], (.008, .026, .030), 3, .06)
    def yukseklik(s, f, x0, x1, z0, z1, adim, renk=(.15, .14, .125)):  # f(X, Z) -> yükseklik; adım aralıklı ağ
        X, Z = np.meshgrid(np.arange(x0, x1 + .1, adim), np.arange(z0, z1 + .1, adim)); H = f(X, Z); P = np.stack([X, H, Z], -1).reshape(-1, 3); n, m = X.shape; i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); s.ucgenler(P, np.concatenate([np.stack([i, i + m, i + 1], 1), np.stack([i + 1, i + m, i + m + 1], 1)]), renk)
    def kur(s):
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        of = 0; P, N, U, K, E, TP, T = [], [], [], [], [], [], []
        for p, n, u, k, e, tip, t in s.L: P.append(p); N.append(n); U.append(u); K.append(k); E.append(e); T.append(t + of); TP.append(np.full(len(t), tip, np.int8)); of += len(p)
        s.P, s.N, s.U, s.K, s.E, s.TP, s.T = map(np.concatenate, (P, N, U, K, E, TP, T)); s.sc = rtcs.EmbreeScene(); s.mesh = TriangleMesh(s.sc, np.ascontiguousarray(s.P[s.T].astype(f4))); return s
    def _golge(s, g, h, dg, L):  # vuran ışınların rengi
        P, N, U, E = s.P, s.N, s.U, s.E; c = np.zeros((len(h['i']), 3), f4); T = s.T[h['i']]; u, v = h['u'][:, None], h['v'][:, None]; w = 1 - u - v; K = lambda A: A[T[:, 0]] * w + A[T[:, 1]] * u + A[T[:, 2]] * v; p = K(P); a, b, d_ = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ng = _bir(np.cross(b - a, d_ - a)); ng = np.where(((ng * dg).sum(1) > 0)[:, None], -ng, ng); ek = K(E); tip = s.TP[h['i']]; G = s.gok; d = s.d; kat = s.K[T[:, 0]].astype(int); n = np.where((tip == 0)[:, None], _bir(K(N)), ng); uv = K(U); e1, e2 = b - a, d_ - a; u1, u2 = U[T[:, 1]] - U[T[:, 0]], U[T[:, 2]] - U[T[:, 0]]
        ic = tip == 1
        if ic.any():  # kırık yüz: doku, parçanın kırılmadan önceki yerinden izdüşümle
            R0 = N; ra, rb, rc = R0[T[:, 0]], R0[T[:, 1]], R0[T[:, 2]]; nr = np.abs(np.cross(rb - ra, rc - ra)); ax = np.where((nr[:, 0] > nr[:, 1]) & (nr[:, 0] > nr[:, 2]), 0, np.where(nr[:, 1] > nr[:, 2], 1, 2)); q = np.array([[2, 1], [0, 2], [0, 1]])[ax]; al2 = lambda A: np.take_along_axis(A, q, 1) / d.karo[kat][:, None]; r = K(R0); uv = np.where(ic[:, None], al2(r), uv); u1 = np.where(ic[:, None], al2(rb) - al2(ra), u1); u2 = np.where(ic[:, None], al2(rc) - al2(ra), u2)
        det = u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det)[:, None]; Tn = (e1 * u2[:, 1:2] - e2 * u1[:, 1:2]) / det; Bn = (e2 * u1[:, 0:1] - e1 * u2[:, 0:1]) / det; bo = np.sqrt(np.maximum((Tn * Tn).sum(1), 1e-12)); ny = np.abs((n * dg).sum(1)).clip(.15); px = L * s.pb / np.sqrt(ny) / bo * d.mip[0].shape[1]; t = d.oku(kat, uv, np.log2(np.maximum(px, 1e-3)) - .3); yz = d.yz[kat]; Yl = t[:, 0:1] ** 2
        ao, renk, ton, em, toh = ek[:, 0:1], ek[:, 1:2], ek[:, 2:3], ek[:, 3:4], ek[:, 4]; al = Yl * (d.pal[kat, 0] + d.pal[kat, 1] * np.clip(t[:, 3:4] + ton, -.2, 1.2)) * renk; nm = (t[:, 1:3] * 255 - 128) / 127; nb = _bir(_bir(Tn) * nm[:, :1] + _bir(Bn) * nm[:, 1:2] + n * np.sqrt(np.maximum(1 - (nm * nm).sum(1, keepdims=True), .04)))
        an = np.abs(n); qa = np.stack([p[:, 0] + toh * 90, p[:, 1] + p[:, 2] * .7], 1); qb = np.stack([p[:, 2] + toh * 50, p[:, 1] + p[:, 0] * .7], 1); wz = (an[:, 2] ** 2 / (an[:, 0] ** 2 + an[:, 2] ** 2 + 1e-4))[:, None]; km = d.leke(qb / 27) * (1 - wz) + d.leke(qa / 27) * wz; ks = d.leke(qb * [.077, .024]) * (1 - wz) + d.leke(qa * [.077, .024]) * wz; duv = 1 - an[:, 1:2]; al = al * (1 + yz[:, 2:3] * (km[:, :1] - .5) * 1.3); al = al * (1 - yz[:, 2:3] * .55 * ks[:, 1:2] * duv); tb = _gec(5., 0., ek[:, 5:6] + (km[:, :1] - .5) * 7) * yz[:, 3:4]; al = al * (1 + (np.array([.60, .63, .52], f4) - 1) * tb); pr = np.clip(yz[:, 0:1] + yz[:, 1:2] * (t[:, :1] - .4), .25, 1)
        bez = ((kat == 8) & (em[:, 0] > .002))[:, None]; al = np.where(bez, al * (1 + (np.array([.085, .40, .35], f4) - 1) * _gec(.05, .3, t[:, :1])), al); cm = ((kat == 7) & (em[:, 0] > .002))[:, None]; isi = al * np.array([1, .60, .24], f4) * em * ek[:, -1:]; al = np.where(cm, al * .16, al); pr = np.where(cm, .22, pr); nb = np.where(cm, _bir(n * .7 + nb * .3), nb)
        z = tip >= 2; al = np.where(z[:, None], ek[:, :3], al); pr = np.where(z[:, None], ek[:, 3:4], pr); ao = np.where(z[:, None], 1, ao); nb = np.where(z[:, None], n, nb); su = tip == 3
        if su.any(): q = p[su]; nb[su] = _bir(np.stack([.030 * np.sin(q[:, 0] * .9 + q[:, 2] * .5) + .022 * np.sin(q[:, 0] * 2.3 - q[:, 2] * 1.7), np.ones(len(q)), .030 * np.sin(q[:, 2] * 1.1 - q[:, 0] * .4) + .022 * np.sin(q[:, 2] * 2.7 + q[:, 0] * 1.3)], 1))
        o = p + n * .05; gl = np.zeros(len(p), f4); nl = nb @ G.gun; i = np.where(((n @ G.gun) > -.05) & (nl > 0))[0]
        if len(i): r = s.r.normal(0, .006, (len(i), 3)); q = s.sc.run(np.ascontiguousarray(o[i].astype(f4)), np.ascontiguousarray(_bir(G.gun + r).astype(f4)), dists=np.full(len(i), 1e4, f4), query='OCCLUDED'); gl[i] = (np.asarray(q) != 0) if False else (np.asarray(q) == -1)
        V = -dg; f0 = .04; nv = np.maximum((nb * V).sum(1, keepdims=True), 1e-3); H = _bir(V + G.gun); nh = np.maximum((nb * H).sum(1, keepdims=True), 0); a_ = np.maximum(pr * pr, .008); a2 = a_ * a_; D = a2 / (math.pi * ((nh * nh) * (a2 - 1) + 1) ** 2); kk = a_ * .5; l = np.maximum(nl, 0)[:, None]; sm = .25 / ((nv * (1 - kk) + kk) * (np.maximum(l, 1e-3) * (1 - kk) + kk)); c = G.gr * (gl[:, None] * l) * (al / math.pi + f0 * np.minimum(D * sm, 40)); oy = np.maximum(ao, ((ao * (2.0404 * al - .3324) + (.6417 - 4.7951 * al)) * ao + (2.7552 * al + .6903)) * ao); c = c + al * G.ortam(nb) * oy; rf = dg - 2 * (nb * dg).sum(1, keepdims=True) * nb; kz = (1 - nv) ** 5; F = f0 + np.maximum(1 - pr - f0, 0) * kz; yn = G.oku(_bir(rf), True)
        if su.any():  # ayna: yansıyan ışın yapıya vurursa kaba renk
            i = np.where(su)[0]; d2 = rf[i]; d2[:, 1] = np.abs(d2[:, 1]); d2 = _bir(d2); yn[i] = G.oku(d2); fr = np.clip(.02 + .98 * (1 - nv[i]) ** 5, 0, 1);
            if s.derin < 1: s.derin += 1; q, L2 = s._iz(o[i], d2); s.derin -= 1; yn[i] = q
            c[i] = c[i] * 0 + al[i] * .6 * G.ortam(nb[i]) + yn[i] * fr + G.gr * (gl[i, None] * np.minimum(D[i] * .3, 12))
            j = ~su; c[j] += (yn * (f0 * .6 + F * .4) * ao * ao)[j]
        else: c = c + yn * (f0 * .6 + F * .4) * ao * ao
        c = c + np.where(cm, isi * 5, 0); return c
    def _iz(s, o, d, derin=0):
        r = s.sc.run(np.ascontiguousarray(o.astype(f4)), np.ascontiguousarray(d.astype(f4)), query='INTERSECT', output=1); i = np.asarray(r['primID']); var = i >= 0; c = s.gok.oku(d); L = np.full(len(d), 9000., f4); k = np.where(var)[0]; L[k] = np.asarray(r['tfar'])[k]; arka = np.zeros(len(d), bool); T = s.T[i[k]]; arka[k] = (s.TP[i[k]] == 0) & ((np.cross(s.P[T[:, 1]] - s.P[T[:, 0]], s.P[T[:, 2]] - s.P[T[:, 0]]) * d[k]).sum(1) > 0) & (derin < 6); g_ = np.where(arka)[0]; k = np.where(var & ~arka)[0]
        if len(g_): t_ = L[g_] + .002; c[g_], L2_ = s._iz(o[g_] + d[g_] * t_[:, None], d[g_], derin + 1); L[g_] = L2_ + t_  # arka yüz: oyunda çizilmez, ışın arkasına geçer
        if len(k): q = dict(i=i[k], u=np.asarray(r['u'])[k], v=np.asarray(r['v'])[k]); c[k] = s.gok.pus(s._golge(None, q, d[k], L[k]), d[k], L[k], o[k, 1])
        j = np.where(~var & ~arka)[0]; el = np.degrees(np.arcsin(np.clip(d[j, 1], -1, 1))); w = _gec(-1., 13., el)[:, None]; c[j] = s.gok.pus(c[j], d[j], L[j], o[j, 1]) * (1 - w) + c[j] * w; return c, L
    def ciz(s, yol, goz, hedef, fov=50, en=852, boy=393, ss=2, poz=1.26, tohum=1):
        if not hasattr(s, 'sc'): s.kur()
        s.r = np.random.default_rng(tohum); s.derin = 0; g = np.asarray(goz, float); f = _bir(np.asarray(hedef, float) - g); r = _bir(np.cross(f, [0, 1, 0])); u = np.cross(r, f); W, H = en * ss, boy * ss; t = math.tan(math.radians(fov) / 2); s.pb = 2 * t / boy; o = np.zeros((H, W, 3), f4)
        for y0 in range(0, H, 128):  # şerit şerit: bellek küçük kalsın
            y1 = min(y0 + 128, H); Y, X = np.meshgrid(np.arange(y0, y1), np.arange(W), indexing='ij'); a = ((X + .5) / W * 2 - 1) * t * en / boy; b = (1 - (Y + .5) / H * 2) * t; d = _bir((f + a[..., None] * r + b[..., None] * u).reshape(-1, 3)).astype(f4); c, _ = s._iz(np.tile(g.astype(f4), (len(d), 1)), d); o[y0:y1] = c.reshape(y1 - y0, W, 3)
        o = np.minimum(o, 24.); o = o / (1 + o.max(-1, keepdims=True)); o = o.reshape(boy, ss, en, ss, 3).mean((1, 3)); o = o / np.maximum(1 - o.max(-1, keepdims=True), .012); im = (agx(o.reshape(-1, 3) * poz, s.gok.doy).reshape(boy, en, 3) * 255 + .5).astype('u1'); im = Image.fromarray(im)
        if yol: im.save(yol)
        return im
def kolaj(resimler, sut, yol, yazi=None, olcek=1.):
    from PIL import ImageDraw
    w, h = resimler[0].size; w, h = int(w * olcek), int(h * olcek); n = len(resimler); T = Image.new('RGB', (w * sut, h * math.ceil(n / sut))); D = ImageDraw.Draw(T)
    for i, r in enumerate(resimler): x, y = i % sut * w, i // sut * h; T.paste(r.resize((w, h), Image.LANCZOS) if olcek != 1 else r, (x, y)); (D.text((x + 6, y + 4), str(yazi[i]), fill=(255, 240, 120)) if yazi else None)
    T.save(yol, quality=90) if yol.endswith('.jpg') else T.save(yol); return T
if __name__ == '__main__':  # bak_yapi.py cikti.png tür [uzaklık] : dört yandan bakış
    import time
    a = sys.argv[1:]; ad = a[1]; b = model(ad)['bilgi']; h = b['y1']; R = float(a[2]) if len(a) > 2 else max(b['r'] * 2.6, h * 1.5); t0 = time.time(); s = Sahne('sis'); s.ekle(ad); s.zemin(); s.kur(); K = []
    for q in (.6, 2.2, 3.7, 5.3): K.append(s.ciz(None, (math.sin(q) * R, h * .55 + 2, -math.cos(q) * R), (0, h * .45, 0), 46, 640, 420))
    kolaj(K, 2, a[0]); print('tamam', round(time.time() - t0, 1), 'sn')
