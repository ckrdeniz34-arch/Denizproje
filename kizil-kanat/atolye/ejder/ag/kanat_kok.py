"""Kanat kökü: omuz kütlesini kanat koluna doğru inceltip kola sarar (deri yeni gibi koldan çıkar). Yalnız oyun dosyasındaki biçim değişir: dusuk.npz pişirme için yontuyla aynı kalır, teğet uzayı ayrıntısı yeni biçime taşınır.
sar(v) -> v'   (iki yan aynalı)"""
import numpy as np; from ortak import *
import embreex.rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
_k = None
def kol():
    """Kanat kolunun yüzeyi: eksen çevresinde yarıçap haritası a(t, fi)."""
    global _k
    if _k is None:
        d = np.load(S + 'kanat/kanat.npz'); K0, K1 = EK[NO['kol_r']], EK[NO['onkol_r']]; e = bir(K1 - K0); u = bir(np.cross(e, [0, 0, 1.])); w = np.cross(e, u); f = d['f'][(d['tur_v'][d['f']] == 0).all(1)]; m = ((d['v'][f].mean(1) - K0) @ e < 2.0); f = f[m]; sc = rs.EmbreeScene(); TriangleMesh(sc, d['v'][f].astype(np.float32)); t = np.linspace(-.2, 1.7, 96); fi = np.linspace(0, 2 * np.pi, 121)[:-1]; T, P = np.meshgrid(t, fi, indexing='ij'); yon = np.cos(P)[..., None] * u + np.sin(P)[..., None] * w; o = K0 + T[..., None] * e + yon * 1.2; q = sc.run(o.reshape(-1, 3).astype(np.float32), (-yon).reshape(-1, 3).astype(np.float32), output=True); a = np.where(q['primID'] >= 0, 1.2 - q['tfar'], np.nan).reshape(T.shape); a = np.where(a < .05, np.nan, a)
        for j in range(a.shape[1]): c = a[:, j]; o_ = ~np.isnan(c); a[:, j] = np.interp(t, t[o_], c[o_]) if o_.any() else .25
        _k = (K0, e, u, w, t, a)
    return _k
def koor(p):
    K0, e, u, w, t, a = kol(); d = p - K0; s = d @ e; x, y = d @ u, d @ w; return s, np.hypot(x, y), np.arctan2(y, x) % (2 * np.pi)
def yaricap(s, fi):
    *_, t, a = kol(); i = np.clip((s - t[0]) / (t[1] - t[0]), 0, len(t) - 1.001); j = fi / (2 * np.pi) * a.shape[1]; i0, j0 = i.astype(int), np.floor(j).astype(int); p, q = i - i0, j - j0; g = lambda x, y: a[x, y % a.shape[1]]; return (g(i0, j0) * (1 - q) + g(i0, j0 + 1) * q) * (1 - p) + (g(i0 + 1, j0) * (1 - q) + g(i0 + 1, j0 + 1) * q) * p
def kay(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def sar_sag(v, uzat=.22, d0=.05, d1=.014):
    K0, e, u, w, t, a = kol(); s, r, fi = koor(v); al = yaricap(s, fi); yer = (v[:, 0] > .5) & (s > .1) & (r < .95) & (r > al * .98)  # omuz topu, kolun dışında kalan deri
    k = kay(.34, .80, s) * yer * (1 - kay(.62, .90, r - al)); s2 = s + uzat * kay(.45, .85, s) * k; a2 = yaricap(s2, fi); r2 = r * (1 - k) + (a2 + d0 + (d1 - d0) * kay(.5, .95, s)) * k; r2 = np.minimum(r2, r + .02); y = K0 + s2[:, None] * e + r2[:, None] * (np.cos(fi)[:, None] * u + np.sin(fi)[:, None] * w); return np.where((k > 0)[:, None], y, v)
def sar(v, **o): v = np.asarray(v, float); s = sar_sag(v, **o); l = sar_sag(v * [-1, 1, 1], **o) * [-1, 1, 1]; return np.where(v[:, :1] > 0, s, l)
if __name__ == '__main__':
    import gor, poz, cv2; from scipy.spatial import cKDTree; d = np.load(IS + 'deri.npz'); g = np.load(CIK + 'ham.npz'); _, i = cKDTree(g['v']).query(d['v']); kb, ka = g['kb'][i], g['ka'][i]; k = dict(np.load(S + 'kanat/kanat.npz')); r = np.where(k['tur_v'][:, None] > 0, [[.55, .16, .05]], [[.30, .13, .09]]); v2 = sar(d['v']); print('en çok oynayan', np.linalg.norm(v2 - d['v'], axis=1).max()); K_ = []
    for vv in (d['v'], v2): P = [dict(v=vv, f=d['f'], n=normal(vv, d['f']), kb=kb, ka=ka, renk=np.full((len(vv), 3), (.42, .12, .09))), dict(v=k['v'].astype(float), f=k['f'], n=k['n'].astype(float), kb=k['kb'], ka=k['ka'], renk=r, cift=True)]; [(gor.ciz(IS + '_k.png', poz.pozla(P, *(poz.hareket(z) if z != 'dur' else poz.elle({}))), ['3.2,2.6,-3.6:1.1,.7,-1.35:44', '3.0,2.6,1.2:1.2,.8,-1.3:44', '.9,3.6,3.2:1.2,.7,-1.2:40', '3.2,-1.6,-3.2:1.1,.6,-1.35:44'], en=480, sut=4, oran=.75), K_.append(cv2.imread(IS + '_k.png'))) for z in ('dur', 'vurus_dibi')]
    cv2.imwrite(IS + 'k2.png', np.concatenate([K_[0], K_[2], K_[1], K_[3]]))
