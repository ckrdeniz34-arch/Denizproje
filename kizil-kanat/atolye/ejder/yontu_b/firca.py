"""Yontu geçişleri: karın levhaları, levha dipleri, kas sınırları, kirişler, kaburga, deri katları, yüz ayrıntısı.
Bütün darbeler sağ yarı ağda; eğriler gövde açısı (z,a), bacak oranı (t,a) ya da yandan/üstten çizim olarak verilir."""
from alet import *
import govde as gv, kafa as kf

UYLUK = (KP['ar1_r'], KP['ar2_r'], (0, 0, -1.)); BALDIR = (KP['ar2_r'], KP['ar3_r'], (0, -.745, -.667)); ATARAK = (KP['ar3_r'], np.array([.885, -2.88, 2.0]), (0, .58, -.815))
USTKOL = (KP['on1_r'], KP['on2_r'], (0, -.46, -.88)); ONKOL = (KP['on2_r'], KP['on3_r'], (0, .47, -.88)); OTARAK = (KP['on3_r'], np.array([.91, -2.86, -1.80]), (0, .47, -.88))
class Cizim:
    """çizim düzlemlerinden yüzeye izdüşüm"""
    def __init__(s, y): s.y = y
    def _sik(s, L, n=24): L = np.asarray(L, float); return egri(L, max(n, 3 * len(L))) if len(L) > 1 else L
    def _temiz(s, P): P = P[~np.isnan(P[:, 0])]; return P
    def g(s, L):  # gövde: (z, açı)
        L = s._sik(L); a = np.radians(L[:, 1]); o = np.stack([0 * a + 1e-3, gv.merkez(L[:, 0]), L[:, 0]], 1); return s._temiz(s.y.isin(o, np.stack([np.sin(a) + 1e-4, np.cos(a), 0 * a], 1), False))
    def k(s, seg, L):  # kol/bacak: (t, açı) 0 ön, 90 dış, 180 arka, 270 iç
        A, B, u = seg; L = s._sik(L); T = birim(B - A); u = np.asarray(u, float); u = birim(u - T * (u @ T)); v = np.cross(T, u); a = np.radians(L[:, 1])[:, None]; o = A + (B - A) * L[:, :1]; return s._temiz(s.y.isin(o, np.cos(a) * u + np.sin(a) * v, False))
    def yan(s, L):  # yandan çizim: (z, y), dış yüze
        L = s._sik(L); return s._temiz(s.y.isin(np.stack([0 * L[:, 0] + 3, L[:, 1], L[:, 0]], 1), [[-1., 0, 0]] * len(L), False))
    def ust(s, L): L = s._sik(L); return s._temiz(s.y.isin(np.stack([L[:, 0], 0 * L[:, 0] + 4, L[:, 1]], 1), [[0, -1., 0]] * len(L), False))
    def alti(s, L): L = s._sik(L); return s._temiz(s.y.isin(np.stack([L[:, 0], 0 * L[:, 0] - 5, L[:, 1]], 1), [[0, 1., 0]] * len(L), False))

def belirginles(y, oran=.5):
    """kas ve kemik kabartısını güçlendirir: orta ölçekli kabartı = yüzey - geniş yayılmış yüzey; baş ve ayaklar dışarıda"""
    from alan import Yayici; import fast_simplification as fs
    v, f = fs.simplify(y.V.astype(np.float32), y.F.astype(np.int32), target_reduction=max(0., 1 - 110000 / len(y.F))); v, f = sadelestir(v.astype(float), f.astype(np.int64)); n = normal(v, f); yy, z = v[:, 1], v[:, 2]  # seyrek ağda çözülür
    r = .125 * np.interp(z, [-6, -4.5, -2.5, 2.5, 4, 6, 8, 10], [.62, .72, 1, 1, .85, .60, .36, .18]); r = np.where(yy < -1.0, np.interp(yy, [-2.3, -1.9, -1.3, -1.0], [.030, .040, .055, .10]), r); Y = Yayici(v, f); D = ((v - Y(v, r, 1e-3)) * n).sum(1); D = np.clip(D - Y(D, 2.4 * r, 1e-3), -.05, .05)
    d, i = cKDTree(np.concatenate([v, .05 * n], 1)).query(np.concatenate([y.V, .05 * y.N], 1), k=5); w = 1 / (d + .004) ** 2; D = (D[i] * w).sum(1) / w.sum(1); D = y.yay(D, 8); m = kay(-6.0, -5.5, y.V[:, 2]) * kay(-2.35, -2.15, y.V[:, 1]); y.V = y.V + y.N * (D * oran * m)[:, None]; y.V[y.orta, 0] = 0; return y

# ---------- karın levhaları ----------
_z = np.linspace(-6.35, 10.6, 2400); _y = ara(gv._Z, gv._T[:, 1], _z); _S = np.r_[0, np.cumsum(np.hypot(np.diff(_z), np.diff(_y)))]
LV_BOY = lambda z: np.interp(z, [-6.3, -5.5, -4, -2.4, -1, .6, 2, 3.6, 6, 9, 10.6], [.105, .135, .175, .225, .265, .255, .225, .20, .15, .09, .06])  # levha boyu
_FAZ = np.r_[0, np.cumsum(np.diff(_S) / LV_BOY(.5 * (_z[1:] + _z[:-1])))]
LV_ACI = lambda z: np.interp(z, [-6.3, -5.6, -4.4, -3, -1.5, 0, 1.2, 2.2, 3.4, 5, 7, 9, 10.6], [30, 38, 41, 42, 43, 43, 45, 40, 42, 42, 40, 36, 30])  # şeridin yarım açısı (alttan)
_kd = cKDTree(np.stack([_z, _y], 1))
_ktz = np.linspace(-6.4, 11.2, 400); _kta = np.linspace(0, 180, 61); _ktr = None
def _kafes_r(z, a):  # kesit kafesinin (z, açı) yarıçapı
    global _ktr
    if _ktr is None:
        X, Y = gv.dilimler(_ktz); c = gv.merkez(_ktz)[:, None]; A, R = np.degrees(np.arctan2(X, Y - c)), np.hypot(X, Y - c); _ktr = np.stack([np.interp(_kta, A[i], R[i]) for i in range(len(_ktz))])
    from scipy.ndimage import map_coordinates; return map_coordinates(_ktr, [np.interp(z, _ktz, np.arange(400)), np.clip(a, 0, 180) / 3], order=1)
def karin_alani(V):
    """her köşe için: levha fazı (tam sayı = arka kenar), yan konum u (0 orta .. 1 kenar), z"""
    z, y, x = V[:, 2], V[:, 1], V[:, 0]; _, i = _kd.query(np.stack([z, y], 1)[:, [0, 1]]); i = np.clip(i, 1, len(_z) - 2)
    tz, ty = _z[i + 1] - _z[i - 1], _y[i + 1] - _y[i - 1]; l = np.hypot(tz, ty); ds = ((z - _z[i]) * tz + (y - _y[i]) * ty) / l; faz = _FAZ[i] + ds / LV_BOY(_z[i]); zz = _z[i]
    a = np.degrees(np.arctan2(x, gv.merkez(zz) - y)); dn = (-(z - _z[i]) * ty + (y - _y[i]) * tz) / l; ora = np.hypot(x, gv.merkez(zz) - y) / _kafes_r(zz, a); bz = kay(-2.55, -2.25, zz) * kay(-.25, -.5, zz) + kay(.9, 1.15, zz) * kay(3.2, 2.9, zz); return faz, a / LV_ACI(zz) + 9 * kay(1.07, 1.19, ora) * bz + 9 * (dn < -.13) * (zz > -5.4), zz  # bacak hizasında kafesten taşanlar bacaktır
def karin(y, govde_mi):
    """üst üste binen geniş karın levhaları: gerçek basamak"""
    r = np.random.default_rng(4); V = y.V; faz, u, z = karin_alani(V); ok = govde_mi & (u < 1.25) & (z > -6.28) & (z < 10.3) & (y.N[:, 1] < .55)
    au = np.clip(u, 0, 1.3); no0 = np.floor(faz).astype(int); J = r.normal(0, 1, (400, 4))
    f = faz + np.interp(z, [-1, 2.5, 4], [.42, .30, .16]) * au ** 2.2 + .035 * np.sin(au * 7 + no0 * 1.7) ; no = np.floor(f).astype(int); f = f - no; jj = J[np.clip(no, 0, 399)]
    bas = np.interp(z, [-6.28, -6.0, -5.0, -3, -1, 1, 3, 5, 8, 10.3], [0, .010, .015, .022, .030, .029, .020, .012, .007, 0]) * (1 + .14 * jj[:, 0])
    ke = 1 - .055 * (1 + .5 * jj[:, 1]); yan = kay(ke + .035, ke - .035, au + .10 * np.abs(2 * f - 1) ** 5)  # yuvarlak uç
    bic = (.30 + .70 * f ** .9) * kay(1.0, .955, f) + .30 * kay(.955, 1., f) - .28 * np.exp(-((f - .035) / .045) ** 2)  # testere: öne gömülü, arkaya kalkık
    orta = 1 + .10 * np.cos(np.minimum(au, 1) * np.pi) ; asin = .12 * jj[:, 2] * np.sin(au * 5 + jj[:, 3] * 3)
    d = bas * (bic * yan * orta + asin * yan * .25 - .22 * np.exp(-((au - ke - .035) / .045) ** 2)); d = np.where(ok, d, 0)
    T = np.zeros_like(V); i = np.clip(np.searchsorted(_z, z), 1, len(_z) - 2); T[:, 2] = _z[i + 1] - _z[i - 1]; T[:, 1] = _y[i + 1] - _y[i - 1]; T = birim(T)
    it = np.where(ok, bas * .24 * np.exp(-((f - .955) / .06) ** 2) * yan, 0)  # arka kenarı geriye çek: hafif saçak
    y.V = V + y.N * d[:, None] + T * it[:, None]; y.V[y.orta, 0] = 0; y.karin_u = np.where(ok, au, 9.); y.karin_f = f; y.karin_ke = ke; return y

# ---------- sırt levhalarının yerleri ----------
def sirt_levhalari():
    """[(z, taban boyu, yükseklik, kalınlık)] enseden kuyruk ucuna"""
    r = np.random.default_rng(12); L = []; z = -6.02
    H = lambda z: np.interp(z, [-6.1, -5.2, -4, -3, -2, -1.2, -.2, .8, 1.8, 2.8, 4.2, 6, 8, 9.6, 10.2], [.13, .19, .27, .37, .49, .56, .52, .42, .33, .27, .21, .155, .11, .075, .05])
    while z < 10.05:
        h = H(z); b = np.interp(h, [.05, .12, .3, .56], [.11, .17, .30, .46]); L.append((z, b * (1 + .06 * r.normal()), h * (1 + .07 * r.normal()), np.interp(h, [.05, .3, .56], [.018, .042, .062]))); z += b * np.interp(z, [-6, 0, 4, 10], [.86, .84, .92, 1.0]) * (1 + .04 * r.normal())
    return L
def levha_dip(y, govde_mi):
    """omurga boyunca her levhanın dibinde kabarık yuva"""
    V = y.V; X, Z = V[:, 0], V[:, 2]; ust = govde_mi & (y.N[:, 1] > .15) & (X < .30); d = np.zeros(len(V))
    for z, b, h, k in sirt_levhalari():
        i = np.where(ust & (np.abs(Z - z) < b * .85))[0]
        if not len(i): continue
        q = np.hypot(X[i] / (k * 1.35 + .012), np.maximum(np.abs(Z[i] - z) - b * .30, 0) / (b * .24)); hh = .020 + .055 * h; d[i] = np.maximum(d[i], hh * np.exp(-q ** 2.2)); d[i] -= .22 * hh * np.exp(-((q - 1.55) / .35) ** 2)
    y.V = V + y.N * d[:, None]; y.V[y.orta, 0] = 0; return y

def gurultu(P, dalga, tohum, n=5):  # yumuşak 3B gürültü (rastgele sinüs toplamı)
    r = np.random.default_rng(tohum); s = np.zeros(len(P))
    for i in range(n * 3): k = birim(r.normal(size=3)) * 2 * np.pi / (dalga * r.uniform(.7, 1.5)); s += np.sin(P @ k + r.uniform(0, 6.28) + .8 * np.sin(P @ np.roll(k, 1) * .7 + r.uniform(0, 6.28)))
    return s / np.sqrt(n * 3 / 2) * .5

# ---------- ortak el hareketleri ----------
def kirisik(y, f, A, B, n, r, h, tohum, prof=p_oluk, uc=(.28, .38), kisa=.30, dal=.30, dalga=.35, dagin=.38, **o):
    """A ile B rehberi arasında n kırışık: aralık, boy, güç, dalga rastgele; bazıları çatallanır. f: çizim düzlemi -> yüzey"""
    R = np.random.default_rng(tohum); A, B = np.asarray(A, float), np.asarray(B, float); q = np.linspace(0, 1, 12); m = np.linspace(0, 1, len(A)); Ai = np.stack([ara(m, A[:, i], q) for i in range(2)], 1); Bi = np.stack([ara(m, B[:, i], q) for i in range(2)], 1); al = lambda t, s: np.stack([np.interp(t, q, Ai[:, i] * 1) * (1 - s) + np.interp(t, q, Bi[:, i]) * s for i in range(2)], 1)
    for i in range(n):
        s0 = (i + .5 + R.uniform(-dagin, dagin)) / n; g = R.uniform(.95, 1.3) if R.random() < .4 else R.uniform(.40, .80); t0, t1 = R.uniform(0, kisa), 1 - R.uniform(0, kisa); t = np.linspace(t0, t1, 10); w = dalga / n * np.sin(6.28 * (t * R.uniform(.5, 1.3) + R.random())); P = f(al(t, s0 + w))
        if len(P) < 3: continue
        y.vur(P, r * (.65 + .45 * g), h * g, prof, uc, **o)
        if R.random() < dal:
            tb = R.uniform(.35, .6); t = np.linspace(tb, min(1, t1 + .1), 7); k = (t - t[0]) / (t[-1] - t[0]); P = f(al(t, s0 + np.interp(t, np.linspace(t0, t1, 10), w) + R.choice([-1, 1]) * k * .75 / n))
            if len(P) > 2: y.vur(P, r * .7, h * g * .7, prof, (.02, .5), **o)
    return y
def kas_ara(y, P, r, h, uc=(.25, .25), oz=.17):  # iki kas arası: geniş yumuşak vadi + ortasında ince çizgi
    y.vur(P, r, h, p_vadi, uc); return y

# ---------- gövde ----------
def govde_firca(y):
    c = Cizim(y); r = np.random.default_rng(7); J = lambda s=1.: r.normal(0, s); g = c.g
    # düz yüzeyleri kıran hafif düzensizlik (yalnız gövde)
    m = kay(-6.0, -5.6, y.V[:, 2]) * kay(-1.9, -1.5, y.V[:, 1]); y.V = y.V + y.N * ((gurultu(y.V, .55, 1) * .006 + gurultu(y.V, .19, 2) * .0013) * m)[:, None]; y.V[y.orta, 0] = 0
    # boyun omurları: yan çizgi boyunca yumuşak tümsekler
    for z in np.arange(-5.72, -2.3, .58): y.vur(g([(z - .12, 58), (z + .04, 66), (z + .18, 76)]), .13, .013 + .003 * r.random(), p_sis, (.3, .3))
    # ense ve boyun kirişleri
    for a0, a1, h in ((42, 38, .012), (56, 60, .008), (78, 90, .008)): y.vur(g([(-6.02, a0), (-5.4, .5 * (a0 + a1) + 2), (-4.6, a1), (-3.7, a1 - 3)]), [.034, .042, .048, .05], h, p_sirt, (.12, .5))
    # çapraz boyun demetinin iki kıyısı
    for da, h in ((-12, .015), (11, .013)): kas_ara(y, g([(-6.0, 90 + da * .8), (-5.5, 98 + da), (-4.85, 110 + da), (-4.1, 124 + da), (-3.3, 139 + da * .9), (-2.6, 151 + da * .6)]), [.06, .08, .095, .105, .10], h, (.12, .3))
    kas_ara(y, g([(-5.1, 50), (-4.4, 62), (-3.6, 74), (-2.9, 82), (-2.35, 88)]), [.06, .09, .11, .11], .012, (.3, .3)); kas_ara(y, g([(-4.6, 24), (-3.8, 30), (-3.0, 36), (-2.4, 38)]), .09, .010, (.3, .3))
    # boğaz ve çene altı enine katlar; boyun dibi katları
    kirisik(y, g, [(-6.16, 92), (-6.08, 112), (-6.02, 130), (-6.02, 148)], [(-5.42, 104), (-5.34, 120), (-5.30, 134), (-5.32, 150)], 7, .052, .0085, 21, uc=(.3, .4))
    kirisik(y, g, [(-4.05, 66), (-4.16, 88), (-4.20, 110), (-4.12, 132)], [(-2.30, 66), (-2.42, 90), (-2.44, 112), (-2.36, 130)], 8, .080, .0055, 22, uc=(.4, .4), kisa=.35, dalga=.7)
    kirisik(y, g, [(-5.55, 26), (-5.62, 46), (-5.62, 64)], [(-3.6, 24), (-3.70, 44), (-3.72, 62)], 9, .055, .0060, 23)
    # kaburga izleri: sırt örtüsünün altında belirir, karına doğru söner
    for i in range(10):
        z = -.92 + .205 * i + J(.012); h = np.interp(i, [0, 3, 7, 9], [.012, .019, .019, .010]) * (1 + .2 * J()); y.vur(g([(z - .02, 70), (z + .10, 86), (z + .10, 104), (z - .02, 121), (z - .15, 133)]), [.07, .085, .085, .075], h, p_sis, (.38, .3))
    # göğüs kası ve sırt yelpazesi demetleri
    for i in range(7): a = (i + .3 * J(.5)) / 6; kas_ara(y, g([(-1.52 + .30 * a, 88 + 6 * a), (-1.60 + .62 * a, 110 + 2 * a), (-1.62 + 1.02 * a, 131 - 2 * a)]), .085, .0085 * r.uniform(.6, 1.3), (.3, .4))
    for i in range(6): a = (i + .3 * J(.5)) / 5; kas_ara(y, g([(-1.0, 50 + 26 * a), (-.45, 48 + 32 * a), (.15 - .1 * a, 46 + 36 * a), (.85 - .30 * a, 45 + 38 * a)]), .095, .0085 * r.uniform(.5, 1.3), (.3, .45))
    kas_ara(y, g([(-.72, 98), (-.25, 100), (.25, 98), (.72, 90)]), .10, .014, (.3, .35)); kas_ara(y, g([(-1.30, 126), (-.85, 118), (-.45, 104), (-.25, 88)]), .10, .015, (.2, .35))
    # kürek kemiği sırtı ve iç kıyısı
    y.vur([(.66, 1.08, -1.40), (.55, 1.02, -1.0), (.45, .93, -.5), (.38, .82, .05)], [.06, .075, .06, .045], [.018, .022, .015, .006], p_sirt, (.15, .35))
    kas_ara(y, [(.33, .98, -1.25), (.30, .93, -.85), (.285, .88, -.4), (.30, .80, .10)], .09, .018, (.25, .35)); kas_ara(y, [(.60, .98, -1.15), (.58, .90, -.75), (.52, .82, -.35)], .08, .012, (.25, .35))
    # kanat dibi ışınsal kırışıklar: arka-alt ve ön
    kirisik(y, g, [(-1.14, 64), (-.82, 62), (-.45, 61)], [(-1.02, 106), (-.66, 114), (-.34, 120)], 11, .056, .0105, 24, uc=(.25, .5), kisa=.30)
    kirisik(y, g, [(-1.88, 50), (-2.22, 50), (-2.72, 52)], [(-1.98, 92), (-2.34, 101), (-2.80, 110)], 4, .100, .0060, 25, uc=(.35, .5), kisa=.12, dal=0, dalga=.5)
    # karın yanı kat (uyluk önü) ve kasık
    kirisik(y, g, [(1.40, 60), (1.16, 76), (.86, 92), (.50, 104)], [(1.26, 98), (.96, 116), (.50, 127), (.12, 131)], 6, .080, .0165, 26, p_kat, uc=(.2, .45), kisa=.2, yan=.005)
    kirisik(y, g, [(2.72, 66), (2.84, 86), (2.80, 108)], [(3.10, 72), (3.22, 92), (3.16, 112)], 3, .070, .0050, 27)
    # kuyruk: yan ve sırt yanı çizgisi, kas dilimleri
    kas_ara(y, g([(3.2, 80), (4.3, 82), (5.6, 85), (7.2, 88), (9.0, 90)]), [.16, .15, .11, .08, .05], [.016, .016, .011, .007, .003], (.25, .25)); kas_ara(y, g([(3.0, 47), (4.1, 50), (5.6, 52), (7.4, 54)]), [.14, .13, .09, .06], [.010, .010, .007, .003], (.25, .3))
    z = 2.9
    while z < 9.8:
        s = np.interp(z, [3, 6, 10.2], [1, .62, .26]); k = r.uniform(.6, 1.25); y.vur(g([(z + .10 * s, 22), (z + .02 * s, 44), (z - .07 * s, 74), (z - .07 * s, 92), (z + .03 * s, 116), (z + .10 * s, 132)]), .115 * s + .012, .0040 * s * k, p_sis, (.25, .25)); y.vur(g([(z + .23 * s, 28 + J(4)), (z + .13 * s, 50), (z + .06 * s, 74)]), .040 * s + .006, .0024 * s * k, p_oluk, (.3, .4)); y.vur(g([(z + .06 * s, 94), (z + .15 * s, 112), (z + .23 * s, 128 + J(4))]), .040 * s + .006, .0024 * s * k, p_oluk, (.3, .4)); z += (.27 * s + .02) * r.uniform(.88, 1.12)
    # kuyruk ucunda bıçağı saran deri kıvrımları
    for i, z in enumerate((9.86, 9.95, 10.045, 10.15)): y.vur(g([(z - .03, 3), (z, 40), (z + .02, 88), (z, 135), (z - .03, 177)]), .030, .0060 - .0006 * i, p_oluk, (0, 0))
    # sırt sütununda omur aralıkları
    for z in np.arange(-2.2, 2.9, .30): y.vur(g([(z, 12), (z + .03, 20), (z + .09, 30)]), .085, .0068, p_sis, (.3, .4))
    return y

def levhacik(y, E, ust, p, h, w1, w2, tohum, rm=.20):
    """E ekseni boyunca, 'ust' yönündeki yüzde enine örtüşen levhacıklar; w1..w2 derece arasında söner"""
    r = np.random.default_rng(tohum); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]; T = birim(np.gradient(E, axis=0)); d, i = cKDTree(E).query(y.V, distance_upper_bound=rm); k = np.where(np.isfinite(d) & (i > 0) & (i < len(E) - 1))[0]
    if not len(k): return y
    i = i[k]; q = y.V[k] - E[i]; t = (q * T[i]).sum(1); S = s[i] + t; q -= t[:, None] * T[i]; u = np.asarray(ust, float); U = birim(u - T[i] * (T[i] @ u)[:, None]); W = np.cross(T[i], U); a = np.degrees(np.arctan2((q * W).sum(1), (q * U).sum(1))); f = S / p + .30 * (np.abs(a) / w1) ** 2 + .02 * np.sin(a * .09 + 5); n = np.floor(f).astype(int); f = f - n; J = r.uniform(.75, 1.2, 200)[np.clip(n, 0, 199)]
    m = kay(w2, w1, np.abs(a)) * kay(0, .5 * p, S) * kay(0, .5 * p, s[-1] - S) * (((q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)) * y.N[k]).sum(1) > .25); b = (.15 + .85 * f ** .8) * kay(1., .90, f) - .35 * np.exp(-((f - .05) / .07) ** 2); kn = -.30 * np.exp(-((np.abs(a) - w1 * 1.08) / 7) ** 2) * kay(0, .5 * p, S) * kay(0, .5 * p, s[-1] - S); y.V[k] += y.N[k] * (h * (b * J * m + kn * (m > 0)))[:, None] + T[i] * (h * .5 * np.exp(-((f - .90) / .08) ** 2) * m)[:, None]; return y

def bacak_firca(y):
    c = Cizim(y); r = np.random.default_rng(17); J = lambda s=1.: r.normal(0, s); K = c.k; sg = lambda seg: (lambda L: K(seg, L)); A = lambda L, *a, **o: kas_ara(y, L, *a, **o)
    # --- arka bacak: uyluk kas sınırları
    A(K(UYLUK, [(.02, 128), (.30, 124), (.62, 120), (.92, 112)]), [.12, .13, .11, .06], [.022, .028, .022, .010], uc=(.2, .15)); A(K(UYLUK, [(.10, 52), (.38, 48), (.70, 40), (.95, 26)]), [.10, .12, .09, .05], [.014, .018, .014, .006], uc=(.25, .15))
    A(K(UYLUK, [(-.05, 90), (.18, 86), (.46, 74), (.74, 62)]), .11, .014, uc=(.3, .3)); A(K(UYLUK, [(.24, 166), (.50, 164), (.75, 160), (.98, 150)]), [.11, .12, .09], [.012, .018, .014], uc=(.35, .2)); A(K(UYLUK, [(.25, 218), (.50, 222), (.80, 230)]), .10, .012, uc=(.35, .3))
    kirisik(y, sg(UYLUK), [(-.10, 40), (.05, 20), (.20, 0)], [(.22, 62), (.34, 36), (.46, 10)], 5, .055, .0080, 31)
    # diz, diz arkası
    kirisik(y, sg(UYLUK), [(.80, -58), (.775, -20), (.775, 20), (.80, 62)], [(1.10, -58), (1.075, -20), (1.075, 20), (1.10, 62)], 9, .024, .0065, 32); kirisik(y, sg(BALDIR), [(-.02, 128), (.0, 160), (.0, 192), (-.02, 226)], [(.24, 132), (.26, 160), (.26, 192), (.24, 222)], 7, .026, .0070, 33)
    # baldır: iki baş arası, topuk kirişinin iki yanı, kaval sırtı
    A(K(BALDIR, [(.08, 176), (.24, 180), (.42, 182), (.58, 180)]), [.08, .085, .06], [.014, .020, .010], uc=(.25, .3))
    for a in (146, 216): A(K(BALDIR, [(.42, a), (.60, a), (.80, a + (4 if a < 180 else -4)), (.97, a)]), [.065, .07, .06], [.012, .022, .016], uc=(.3, .2))
    y.vur(K(BALDIR, [(.10, 6), (.4, 4), (.75, 0), (.95, 0)]), .040, [.006, .009, .007], p_sirt, (.2, .2)); A(K(BALDIR, [(.08, 62), (.3, 64), (.6, 58), (.85, 40)]), [.07, .075, .05], [.012, .016, .008], uc=(.2, .25)); A(K(BALDIR, [(.06, 112), (.3, 116), (.55, 112), (.8, 104)]), [.07, .075, .05], [.012, .016, .008], uc=(.2, .25))
    kirisik(y, sg(BALDIR), [(.86, -78), (.845, -30), (.845, 30), (.86, 80)], [(1.04, -78), (1.02, -30), (1.02, 30), (1.04, 80)], 6, .022, .0042, 34); kirisik(y, sg(BALDIR), [(.96, 120), (.97, 160), (.97, 200), (.96, 240)], [(1.12, 120), (1.13, 160), (1.13, 200), (1.12, 240)], 5, .020, .0050, 35)
    # --- ön bacak: omuz başı, üç başlı araları, pazı
    A(K(USTKOL, [(-.32, 40), (.05, 62), (.42, 58), (.72, 46)]), [.10, .11, .08], [.016, .022, .010], uc=(.25, .2)); A(K(USTKOL, [(-.10, 112), (.25, 112), (.60, 108), (.92, 104)]), [.095, .10, .07], [.016, .022, .012], uc=(.25, .2)); A(K(USTKOL, [(.05, 146), (.40, 142), (.75, 138), (.98, 140)]), [.08, .085, .06], [.012, .017, .010], uc=(.25, .2)); A(K(USTKOL, [(.30, 24), (.55, 34), (.85, 48)]), .07, .016, uc=(.25, .25))
    kirisik(y, sg(USTKOL), [(.82, -48), (.835, -15), (.835, 15), (.82, 46)], [(1.10, -48), (1.11, -15), (1.11, 15), (1.10, 46)], 8, .023, .0065, 36); kirisik(y, sg(USTKOL), [(.90, 138), (.915, 165), (.915, 195), (.90, 226)], [(1.10, 138), (1.115, 165), (1.115, 195), (1.10, 226)], 6, .022, .0060, 37)
    # ön kol demetleri, bilek, koltuk altı
    for a0, a1, h in ((40, 24, .013), (84, 66, .016), (128, 118, .014), (176, 172, .011), (300, 320, .010)): A(K(ONKOL, [(.06, a0), (.28, .6 * a0 + .4 * a1), (.55, a1), (.84, a1 - 4)]), [.06, .065, .045, .03], [h, h * 1.1, h * .7, h * .4], uc=(.2, .25))
    kirisik(y, sg(ONKOL), [(.88, -82), (.865, -30), (.865, 30), (.88, 84)], [(1.03, -82), (1.015, -30), (1.015, 30), (1.03, 84)], 6, .021, .0040, 38); kirisik(y, sg(ONKOL), [(.92, 125), (.935, 160), (.935, 200), (.92, 235)], [(1.08, 125), (1.095, 160), (1.095, 200), (1.08, 235)], 5, .018, .0048, 39)
    kirisik(y, c.g, [(-1.0, 98), (-.80, 110), (-.64, 124)], [(-.66, 108), (-.46, 121), (-.34, 131)], 4, .068, .0070, 40, uc=(.35, .45), kisa=.2)
    # --- tarak ve parmak üstü enine levhalar (yırtıcı kuş ayağı gibi)
    for seg, p in ((ATARAK, .070), (OTARAK, .064)): A_, B_, u = seg; levhacik(y, egri(np.array([A_, B_]) , 60)[8:], u, p, .0070, 50, 72, int(p * 1e4))
    for on in ('on', 'ar'):
        o = 1.06 if on == 'on' else 1.20
        for i in range(4): P, _, d, L = gv.parmak_yolu(on, i); E = egri(np.array(P), 90); levhacik(y, E[(11 if i < 3 else 50):], (0, 1, 0), .046 * o, .0052 * o, 66, 92, 7 * i + (on == 'ar'), rm=.105 * o)
    return y

# ---------- baş ----------
def goz_nok(q, ek, ust=True):
    """göz kapağı kenarına koşut çizgi: q -1 (ön) .. 1 (arka), ek: kenardan açısal uzaklık"""
    q = np.asarray(q, float); eg = .10 * q; ps = eg + .36 * (1 - np.abs(q) ** 2.2) * (1 + .25 * q) + ek if ust else eg - .33 * (1 - np.abs(q) ** 2.0) - ek; fi = -.02 + .88 * q * (1 + .10 * abs(ek) / .2)
    return kf.GOZ + (kf.GR + .021) * ((np.cos(ps) * np.cos(fi))[:, None] * kf.gf + (np.cos(ps) * np.sin(fi))[:, None] * kf.gs + np.sin(ps)[:, None] * kf.gu)
def kafa_firca(y):
    from parca import UST_DIS, ALT_DIS
    c = Cizim(y); r = np.random.default_rng(29); J = lambda s=1.: r.normal(0, s); U, A = kf.Ust, kf.Alt; N3 = lambda T, i, z: np.array([*T.hat(i, z), z]); q = np.linspace(-1, 1, 15)
    # burun yanı oluğu, elmacık altı ve üstü, şakak
    y.vur(c.yan([(-7.60, 1.800), (-7.38, 1.800), (-7.15, 1.835), (-6.99, 1.895)]), [.026, .034, .036, .03], [.004, .008, .010, .008], p_yariq, (.25, .15))
    y.vur(c.yan([(-7.05, 1.792), (-6.88, 1.828), (-6.68, 1.852), (-6.48, 1.842)]), [.03, .036, .038, .03], .010, p_yariq, (.25, .25))
    y.vur(c.yan([(-6.97, 1.915), (-6.85, 1.958), (-6.68, 1.986), (-6.50, 1.978)]), .026, .008, p_yariq, (.2, .3))
    kirisik(y, c.yan, [(-6.63, 2.085), (-6.53, 2.092), (-6.43, 2.072)], [(-6.60, 1.985), (-6.50, 1.990), (-6.40, 1.980)], 5, .020, .0045, 51, uc=(.25, .4))
    # çene kası: ön kıyı, lifler, arka kat
    kas_ara(y, c.yan([(-6.575, 1.845), (-6.548, 1.73), (-6.562, 1.60), (-6.610, 1.475), (-6.70, 1.42)]), [.045, .055, .055, .035], .012, (.15, .25))
    for i, z in enumerate((-6.475, -6.395)): kas_ara(y, c.yan([(z + .012, 1.86), (z, 1.74), (z - .015, 1.60), (z - .040, 1.48)]), .042, .0055 - .001 * i, (.3, .35))
    y.vur(c.yan([(-6.50, 1.80), (-6.505, 1.68), (-6.53, 1.56)]), .055, .009, p_sis, (.3, .3)); kirisik(y, c.yan, [(-6.27, 1.90), (-6.235, 1.76), (-6.245, 1.62), (-6.295, 1.50)], [(-6.09, 1.92), (-6.045, 1.76), (-6.055, 1.60), (-6.11, 1.47)], 3, .048, .0060, 52, uc=(.3, .35), kisa=.15)
    # ağız köşesi: köşeyi saran yay katlar
    for i, (d, h) in enumerate(((.022, .0065), (.045, .0075), (.074, .0055), (.105, .0040))): b_ = np.radians(np.linspace(-78 + 6 * i, 74 - 5 * i, 9)); y.vur(c.yan(np.stack([-6.640 + d * np.cos(b_), 1.655 + d * 1.25 * np.sin(b_) - .10 * d], 1)), .012 + .003 * i, h, p_oluk, (.3, .3))
    y.vur(c.yan([(-6.60, 1.60), (-6.68, 1.555), (-6.78, 1.535), (-6.90, 1.53)]), .020, .0050, p_yariq, (.2, .4))
    # elmacık üstünde boynuzsu levhacıklar, çukurcuklar; yanakta damar
    for z in (-6.905, -6.80, -6.69, -6.575, -6.455): dy = .10 * (z + 6.69); y.vur(c.yan([(z - .012, 1.972 + .3 * dy), (z + .008, 1.932 + .3 * dy), (z - .006, 1.880 + .5 * dy)]), .026, .0068 * r.uniform(.8, 1.2), p_kat, (.25, .25), yan=.002)
    for L, h in (([(-6.62, 1.80), (-6.72, 1.775), (-6.80, 1.79), (-6.90, 1.765), (-7.00, 1.772), (-7.10, 1.742)], .0032), ([(-6.80, 1.79), (-6.86, 1.752), (-6.95, 1.738)], .0024), ([(-7.24, 1.79), (-7.33, 1.765), (-7.42, 1.775), (-7.52, 1.755)], .0026)): y.vur(c.yan(L), .0085, h, p_sirt, (.2, .4))
    # diş kökü kabarıkları ve dudak kıvrımları
    for z, L, rr in UST_DIS:
        a, b, e = N3(U, 9, z), N3(U, 8, z), N3(U, 7, z); y.vur([a * .4 + b * .6, b, e, e + [0, .035 * L / .1, .01]], [.032, .034, .028], .0045 + .070 * L * L / .1, p_sis, (.0, .5), kap=-.2)
    for z in np.arange(-7.735, -6.72, .050): a, b, e = N3(U, 9, z), N3(U, 8, z), N3(U, 7, z); y.vur([a, .5 * (a + b), b, .5 * (b + e) + [0, 0, .006]], .010, .0032 + .001 * r.random(), p_yariq, (.0, .4), kap=-.3)
    for z in np.arange(-7.70, -6.74, .052): a, b, e = N3(A, 4, z), N3(A, 5, z), N3(A, 6, z); y.vur([a, .5 * (a + b), b, .5 * (b + e) + [0, 0, .006]], .010, .0030, p_yariq, (.0, .4), kap=-.3)
    y.vur([N3(U, 7, z) * .45 + N3(U, 8, z) * .55 for z in np.linspace(-7.76, -6.80, 14)], .016, .0035, p_yariq, (.1, .2))
    y.vur([N3(A, 5, z) * .5 + N3(A, 6, z) * .5 for z in np.linspace(-7.66, -6.78, 14)], .018, .0050, p_yariq, (.1, .2))
    # alt çene kenarı: geriye bakan levhacıklar
    for i, z in enumerate(np.arange(-7.62, -6.42, .072)): y.vur([N3(A, 6, z) * .6 + N3(A, 7, z) * .4 - [0, 0, .012], N3(A, 7, z) + [0, 0, .002], N3(A, 7, z) * .3 + N3(A, 8, z) * .7 + [0, 0, -.004]], .026, .0060, p_kat, (.25, .25), yan=.002)
    # gaga ucu: boynuzsu kılıf
    y.vur(np.concatenate([[(.001, 1.822, -7.812), (.055, 1.812, -7.826)], c.yan([(-7.846, 1.775), (-7.838, 1.725), (-7.818, 1.660), (-7.790, 1.598)])]), .024, .0055, p_kat, (0, .08), yan=.002)
    # burun kanadı kırışıkları
    for i in range(3): y.vur(c.yan([(-7.700 + .030 * i, 1.862), (-7.660 + .032 * i, 1.812), (-7.680 + .034 * i, 1.752)]), .013, .0042 - .0008 * i, p_oluk, (.25, .3))
    # göz kapakları
    y.vur(goz_nok(q, .045), .009, .0022, p_sirt, (.12, .12)); y.vur(goz_nok(q, .045, False), .009, .0022, p_sirt, (.12, .12))
    y.vur(goz_nok(q, .17), .014, .0070, p_yariq, (.15, .12)); y.vur(goz_nok(q, .30), .016, .0050, p_yariq, (.2, .2))
    y.vur(goz_nok(q, .15, False), .013, .0060, p_yariq, (.15, .15)); y.vur(goz_nok(q, .28, False), .015, .0050, p_yariq, (.2, .2)); y.vur(goz_nok(q * .9, .42, False), .017, .0040, p_yariq, (.25, .25))
    k = goz_nok(np.array([1.]), .0)[0]
    for i in range(6): b = np.radians(-58 + 21 * i); v = kf.gs * np.cos(b) + kf.gu * np.sin(b); y.vur([k + v * .016, k + v * .05 + kf.gu * .003, k + v * .088], .011, .0045, p_oluk, (.15, .5))
    k = goz_nok(np.array([-1.]), .0)[0]; y.vur([k, k - kf.gs * .03 - kf.gu * .012, k - kf.gs * .075 - kf.gu * .034], .013, .0060, p_yariq, (.05, .5))
    # kaş levhaları sınırları
    for z, h in ((-6.905, .005), (-6.835, .006), (-6.755, .007), (-6.670, .007), (-6.580, .006)): y.vur([[*(U.hat(3, z) + [-.075, .012]), z - .02], [*(U.hat(3, z) + [-.02, .020]), z + .004], [*(U.hat(3, z) + [.022, .006]), z + .004], [*(U.hat(3, z) + [.012, -.030]), z - .012]], .019, h, p_kat, (.2, .2), yan=.002)
    # kafa üstü kalkanları, burun üstü bölmeleri
    y.vur([(0, 2.13, -6.80), (0, 2.21, -6.6), (0, 2.23, -6.42), (0, 2.20, -6.22)], [.03, .04, .04], [.004, .009, .010], p_sirt, (.2, .2))
    for L in ([(.0, -6.845), (.07, -6.825), (.135, -6.755), (.150, -6.655)], [(.150, -6.655), (.10, -6.575), (.0, -6.555)], [(.135, -6.755), (.22, -6.79), (.29, -6.825)], [(.10, -6.575), (.105, -6.47), (.06, -6.39), (0, -6.375)], [(.0, -6.975), (.06, -6.955), (.12, -6.90), (.135, -6.755)], [(.12, -6.90), (.20, -6.935), (.245, -6.965)]): y.vur(c.ust(L), .013, .0042, p_yariq, (.08, .08))
    for i, z in enumerate((-7.58, -7.44, -7.29, -7.13)): y.vur(c.ust([(.022, z - .035), (.055, z - .045), (.098, z - .070)]), .012, .0035, p_yariq, (.1, .25))
    # çene altı boyuna katlar
    for i, x in enumerate((.030, .066, .104)): y.vur(c.alti([(x * .5, -7.52 + .05 * i), (x, -7.20), (x * 1.35, -6.85), (x * 1.5, -6.48)]), .019, .0048, p_oluk, (.25, .3))
    # damak yivleri ve diş dipleri (ağız içi)
    for z in np.arange(-7.70, -6.86, .066): p, m = N3(U, 11, z), N3(U, 12, z); y.vur([p * .92 + m * .08 + [0, .004, 0], .5 * (p + m) + [0, .012, .014], m + [0, 0, .022]], .015, .0050, p_sirt, (.2, .0), kap=0)
    # boynuz dipleri: tek derin halka + çevresinde düzensiz pul çiçeği
    for P, rr in kf.BOYNUZ_DIP:
        E = egri(np.array(P), 20); T = birim(E[-1] - E[8]); u = birim(np.cross(T, [0, 1, 0])); v = np.cross(T, u); R = float(np.mean(rr[-2:])); n = 11 if R > .08 else 8
        for t, h in ((18, .055), (12, .030)): a = np.linspace(0, 2 * np.pi, 33); y.vur(E[t] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * v) * R * 1.05 + T * (.010 * np.sin(3 * a + t) * R / .1)[:, None], .16 * R + .004, h * R + .001, p_oluk, (0, 0))
        for sat, (t0, t1, h) in enumerate(((13.5, 17, .075), (7.5, 11.5, .055))):
            for j in range(n):
                a = (j + .5 * sat + r.uniform(-.16, .16)) / n * 2 * np.pi; q = np.array([t0, .5 * (t0 + t1), t1]); y.vur(E[np.clip(q.astype(int), 0, 19)] + (np.cos(a) * u + np.sin(a) * v) * R * 1.06, [.22 * R, .30 * R, .20 * R], h * R * r.uniform(.7, 1.25), p_sis, (.15, .1))
    return y
