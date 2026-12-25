"""Araçların beş malzeme katmanı (512, dikişsiz): 0 kiriş, 1 kalas, 2 demir, 3 yelken bezi, 4 halat. Hepsi yükseklik alanından üretilir.
PY dokular.py -> veri/arac_renk.png (512 x 2560, üst üste), veri/arac_ek.png (256 x 1280: normal xy, pürüz)"""
from ortak import *
from scipy.ndimage import gaussian_filter, gaussian_filter1d, map_coordinates
N = 512
@nb.njit(cache=True)
def _h2(x, y, t): n = (x * 374761393 + y * 668265263 + t * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1103515245) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
@nb.njit(parallel=True, cache=True)
def _dg(U, V, fu, fv, tohum, okt, out):
    H, W = U.shape
    for j in nb.prange(H):
        for i in range(W):
            t = 0.; a = 1.; s = 0.; pu, pv = fu, fv
            for o in range(okt):
                x, y = U[j, i] * pu, V[j, i] * pv; ix, iy = math.floor(x), math.floor(y); fx, fy = x - ix, y - iy; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); X, Y = int(ix) % pu, int(iy) % pv; X1, Y1 = (X + 1) % pu, (Y + 1) % pv; q = tohum * 31 + o * 7
                t += a * ((_h2(X, Y, q) * (1 - fx) + _h2(X1, Y, q) * fx) * (1 - fy) + (_h2(X, Y1, q) * (1 - fx) + _h2(X1, Y1, q) * fx) * fy); s += a; a *= .5; pu *= 2; pv *= 2
            out[j, i] = t / s
v_, u_ = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing='ij')
def dg(fu, fv, tohum=0, okt=4, u=None, v=None): """dikişsiz değer gürültüsü 0..1; fu, fv: kare boyunca lekelerin sayısı"""; o = np.empty((N, N)); _dg(u_ if u is None else u, v_ if v is None else v, fu, fv, tohum, okt, o); return o
yk = lambda a, s: gaussian_filter(a, s, mode='wrap')
def normal(h, guc): """h metre, guc: piksel/metre"""; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * guc[0]; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * guc[1]; n = birim(np.stack([-gx, -gy, np.ones_like(h)], -1)); return n
def oyuk(h, s=4): """çevresine göre çukurluk -1..1"""; d = h - yk(h, s); return d / (d.std() * 2.5 + 1e-9)
def damar(tohum, u=None, v=None, sik=26, budak=3, R=None):
    """ağaç lifi: v boyunca halkalar, u boyunca akar; budakların çevresinden dolanır -> (0..1 koyuluk, budak maskesi)"""
    u, v = (u_ if u is None else u), (v_ if v is None else v); r = np.random.default_rng(tohum); w = v + .045 * (dg(2, 3, tohum, 3) - .5) + .012 * (dg(5, 9, tohum + 1, 3) - .5); bm = np.zeros((N, N))
    for _ in range(budak):
        cu, cv, b = r.random(), r.random(), r.uniform(.010, .022); du = (u - cu + .5) % 1 - .5; dv = (v - cv + .5) % 1 - .5; q = np.hypot(du * .55, dv); w = w + np.sign(dv) * b * 1.3 * np.exp(-(q / (b * 2.4)) ** 2); bm = np.maximum(bm, np.exp(-(np.hypot(du * .9, dv) / b) ** 2))
    f = w * sik; k = dg(1, 24, tohum + 5, 2, u, np.mod(w, 1)); lif = .5 + .5 * np.sin(2 * math.pi * (f + .8 * k)); ince = dg(6, 128, tohum + 9, 3, u, np.mod(w, 1)); return np.clip(.42 * lif + .58 * ince, 0, 1), bm
def catlak(tohum, n, boy=(.12, .4), en=.0016):
    """kuruma çatlakları: u yönünde ince, dalgalı"""
    r = np.random.default_rng(tohum); m = np.zeros((N, N)); dal = .006 * (dg(5, 7, tohum, 2) - .5)
    for _ in range(n): cu, cv, L, e = r.random(), r.random(), r.uniform(*boy), en * r.uniform(.6, 1.8); du = abs((u_ - cu + .5) % 1 - .5) / (L / 2); dv = (v_ + dal - cv + .5) % 1 - .5; g = e * np.sqrt(np.clip(1 - du ** 2, 0, 1)); m = np.maximum(m, np.where(du < 1, np.exp(-(dv / (g + 1e-5)) ** 2), 0))
    return m
karis = lambda a, b, t: a + (b - a) * np.asarray(t)[..., None]
def k_kiris():
    """2 m x 1 m yontulmuş meşe: lif, keser izi, çatlak, güneşte ağarmış sırt"""
    d, b = damar(3, sik=17, budak=4); keser = dg(7, 5, 11, 2); c = catlak(5, 26, (.08, .45)); h = .0016 * d + .004 * yk(keser, 3) - .006 * c - .0015 * b; o = oyuk(h, 5); lek = dg(3, 3, 21, 4); g = ss(.35, .75, dg(3, 6, 22, 4)); r = karis(lin('#5c4634'), lin('#83694f'), d); r = karis(r, lin('#88837a'), .34 * g + .10); r = karis(r, lin('#3a271a'), .85 * b); r = r * (1 + .28 * o - .75 * c + .30 * (lek - .5))[..., None]; return r, h, .78 - .10 * d + .1 * c, (256, 512)
def k_kalas():
    """2.4 m x 1.2 m: altı sıra kalas (20 cm), derz, çivi, ek yerleri"""
    s_ = 6; k = np.floor(v_ * s_).astype(int); y = v_ * s_ - k; R = np.random.default_rng(8); kay = R.random(s_); ton = R.uniform(.80, 1.16, s_); d, b = damar(13, np.mod(u_ + kay[k], 1), v_, 44, 5); c = catlak(15, 30, (.05, .25), .0012); ek = np.array([.13, .62, .36, .87, .25, .71])[k]; du = (u_ - ek + .5) % 1 - .5; der = np.maximum(ss(.055, .02, np.minimum(y, 1 - y)), ss(.0028, .0012, abs(du))); yuv = ss(.0, .16, np.minimum(y, 1 - y)); h = .0012 * d + .004 * yuv - .009 * der - .003 * c; civ = np.zeros((N, N))
    for e in (-.022, .022):
        for q in (.24, .76): civ = np.maximum(civ, ss(.0062, .0042, np.hypot(((u_ - ek - e + .5) % 1 - .5), (y - q) / s_)))
    for e in (.25, .5, .75):
        for q in (.24, .76): civ = np.maximum(civ, ss(.0055, .0038, np.hypot(((u_ - ek - e + .5) % 1 - .5), (y - q) / s_)))
    akma = np.maximum(civ, np.roll(yk(civ, (6, 2)) * 3, 5, 0)); o = oyuk(h, 6); g = ss(.35, .8, dg(4, 4, 31, 4)); r = karis(lin('#5a4432'), lin('#7f654b'), d); r = karis(r, lin('#85807a'), .26 * g + .10); r = karis(r, lin('#38261a'), .8 * b); r = r * ton[k][..., None] * (1 + .22 * o - .82 * der - .6 * c)[..., None]; r = karis(r, lin('#2c2320'), np.clip(.55 * akma, 0, .8)); r = karis(r, lin('#3b3a3a'), civ); return r, h + .0015 * civ, .76 - .08 * d + .12 * der - .2 * civ, (512 / 2.4, 512 / 1.2)
def k_demir():
    """1 m: dövme demir: çekiç izleri, tufal, girintide pas; pürüz > .7 olan yer pastır (metal değil)"""
    r_ = np.random.default_rng(4); P = r_.random((420, 2)); t = cKDTree(P, boxsize=1.0); d, _ = t.query(np.stack([u_, v_], -1).reshape(-1, 2), k=2); d = d.reshape(N, N, 2); cek = np.minimum(d[..., 0] / .036, 1) ** 2; h = .0007 * yk(cek, 5) + .0016 * dg(9, 9, 41, 5); ps = dg(5, 5, 42, 6); pas = ss(.54, .70, ps + .10 * (dg(40, 40, 43, 3) - .5)); h = h - .0006 * pas * dg(60, 60, 44, 3); o = oyuk(h, 9) * .6; c = np.tile(lin('#85888b'), (N, N, 1)) * (.82 + .36 * dg(6, 6, 45, 4))[..., None]; c = karis(c, lin('#4b4d52'), .6 * ss(.4, .7, dg(7, 7, 46, 4))); c = karis(c, karis(lin('#5a3320'), lin('#8a5430'), dg(24, 24, 47, 4)), pas * .85); return c * (1 + .22 * o)[..., None], h, np.clip(.40 + .10 * dg(12, 12, 48, 3) + .48 * pas, 0, 1), (512, 512)
def k_bez():
    """2 m: yelken bezi: her 50 cm'de dikey dikiş, dokuma, leke, yumuşak kırışık"""
    kir = dg(5, 3, 51, 4); ince = dg(16, 11, 52, 4); s_ = u_ * 4; y = s_ - np.floor(s_); dik = ss(.045, .03, abs(y - .5)); ip = dik * (.5 + .5 * np.sin(v_ * 2 * math.pi * 48)) * ss(.032, .022, abs(abs(y - .5) - .036)); dok = .5 + .25 * np.sin(u_ * 2 * math.pi * 128) + .25 * np.sin(v_ * 2 * math.pi * 128); h = .012 * kir + .003 * ince + .0010 * dik + .0006 * ip + .00012 * dok; o = oyuk(h, 9); lek = ss(.45, .85, dg(3, 3, 53, 5)); c = np.tile(lin('#d3c8ae'), (N, N, 1)) * (.94 + .12 * ince)[..., None]; c = karis(c, lin('#a5946f'), .38 * lek); c = c * (1 + .10 * o - .16 * dik - .30 * ip)[..., None]; return c, h, np.full((N, N), .88), (256, 256)
def k_halat():
    """u: 1 m boy, v: çevre (0..1): üç kollu bükme"""
    f = u_ * 20 + v_ * 3; a = f - np.floor(f); kol = np.sin(a * math.pi) ** .7; lif = dg(16, 8, 61, 3); ince = .5 + .5 * np.sin((u_ * 20 + v_ * 3) * 2 * math.pi * 4 + 1.2 * lif); h = .012 * kol + .0012 * ince; c = karis(lin('#4c3a26'), lin('#a98e63'), np.clip(kol * .9 + .15 * ince - .05, 0, 1)); return c * (.86 + .28 * dg(4, 2, 62, 3))[..., None], h, np.full((N, N), .92), (512, 4200)
if __name__ == '__main__':
    from PIL import Image
    C, E = [], []
    for f in (k_kiris, k_kalas, k_demir, k_bez, k_halat): c, h, p, g = f(); n = normal(h, g); C.append(np.clip(c, .003, .95)); e = np.concatenate([n[..., :2] * .5 + .5, np.clip(p, 0, 1)[..., None]], -1); E.append(e.reshape(N // 2, 2, N // 2, 2, 3).mean((1, 3))); print(f.__name__, 'ort', np.round(c.mean((0, 1)), 3), 'normal', np.round(abs(n[..., :2]).mean(), 3))
    im = lambda a, y: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(y); im(srgb(np.concatenate(C)), OYUN + 'veri/arac_renk.png'); im(np.concatenate(E), OYUN + 'veri/arac_ek.png'); L = np.concatenate([srgb(np.clip(np.concatenate(C, 1), 0, 1)), np.repeat(np.repeat(np.concatenate(E, 1), 2, 0), 2, 1)]); im(L, EJ + 'dokular.png')
