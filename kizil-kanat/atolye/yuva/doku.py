"""Yuvanın dokuları: altı katman, 512 x 512 (tekrar eden). Yüksek ayrıntılı gerçek biçimlerden (boru dallar, ot telleri, yosun) dik ışınla pişer.
PY doku.py [katman ...]  -> CALISMA/k_<ad>.npz (renk doğrusal ışık, yon teğet xy, oyuk 0-1, ort örtü 0-1)      PY doku.py bak -> CALISMA/dokular.png
Katmanlar: 0 kabuk (v 0-.5 ağarmış sürüntü dalı, .5-1 kaba kabuk; u boyunca) · 1 orgu (sık dal örgüsü, 1.6 m) · 2 dolgu (kuru ot, yosun, tüy, 1.3 m) · 3 kart (ot, yosun, ince dal, tüy, pul: örtülü) · 4 esya (esya.py) · 5 yer (is, ayak izi, sürüme izi: örtülü)"""
import math, os, sys, time, numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, distance_transform_edt
OYUN = '/home/user/Denizproje/kizil-kanat/'; sys.path.insert(0, OYUN + 'atolye/birlik'); sys.path.insert(0, OYUN + 'atolye/yuva')
from ortak import Isin, birim, ss, kar, lin, srgb, yarikure, cerceve, gur
from zemin import CALISMA
N = 512
RG = np.random.default_rng(5)
# ---------------------------------------------------------------- döneminde tekrar eden gürültü (h x w resim)
def pgur(h, w, cy, cx, r, okt=1, kat=2):
    """dönemli değer gürültüsü -1..1; cy cx: karodaki hücre sayısı"""
    o = np.zeros((h, w)); a = 1.; t = 0.
    for _ in range(okt):
        g = r.normal(size=(int(cy), int(cx))); y, x = np.meshgrid((np.arange(h) + .5) * cy / h - .5, (np.arange(w) + .5) * cx / w - .5, indexing='ij'); o += a * map_coordinates(g, [y, x], order=3, mode='grid-wrap'); t += a * a; a *= .5; cy *= kat; cx *= kat
        if cy > h / 2 or cx > w / 2: break
    return o / math.sqrt(t)
def egim(h, dy, dx, guc=1.):
    """yükseklik (m) -> teğet xy (v aşağı doğru artar)"""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * dx); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * dy); n = birim(np.stack([-gx * guc, -gy * guc, np.ones_like(h)], -1)); return n[..., :2]
def oyukluk(h, s): b = sum(gaussian_filter(h, k, mode='wrap') for k in s) / len(s); return b - h
def kucult(a, k): s = a.shape; return a.reshape((s[0] // k, k, s[1] // k, k) + s[2:]).mean((1, 3))
# ---------------------------------------------------------------- 0: kabuk
def kabuk():
    K = 2; W = N * K; H = N * K // 2; r = np.random.default_rng(21); out = []
    # --- ağarmış sürüntü dalı: uzun lifler, kapanmamış çatlaklar, budaklar. u boyunca 1 m, v çevre .34 m
    dx, dy = 1. / W, .34 / H; Y, X = np.meshgrid(np.arange(H) / H, np.arange(W) / W, indexing='ij'); kay = .026 * pgur(H, W, 3, 2, r, 2)
    bud = np.zeros((H, W)); halka = np.zeros((H, W))
    for bx, by, br in ((.18, .30, .030), (.63, .72, .040), (.86, .22, .022)):
        ex = (X - bx + .5) % 1 - .5; ey = ((Y - by + .5) % 1 - .5) * .34; q = np.hypot(ex * .55, ey); kay += -np.sign(ey) * .085 * np.exp(-(q / (br * 1.7)) ** 2) * np.minimum(abs(ey) / br, 1); bud = np.maximum(bud, ss(br * 1.0, br * .55, np.hypot(ex * .8, ey))); halka += np.sin(np.hypot(ex * .8, ey) * 900) * ss(br * 1.05, br * .5, np.hypot(ex * .8, ey))
    def lif(cy, cx, okt, t): g = pgur(H, W, cy, cx, np.random.default_rng(t), okt); return map_coordinates(g, [((Y + kay) % 1) * H - .5, X * W - .5], order=1, mode='grid-wrap')
    l1, l2, l3 = lif(22, 3, 2, 31), lif(64, 6, 2, 32), lif(150, 9, 1, 33); cat = np.zeros((H, W))
    for i in range(26):
        cx, cy, L, e = r.random(), r.random(), r.uniform(.05, .22), r.uniform(.0016, .0050); ex = (X - cx + .5) % 1 - .5; ey = (((Y + kay * .9 + .012 * np.sin(X * 6.283 * 2 + i)) - cy + .5) % 1 - .5) * .34; t = np.clip(1 - (ex / L) ** 2, 0, 1); cat = np.maximum(cat, ss(e * t + 1e-5, e * t * .35, abs(ey)) * (t > .02) * ss(0, .25, t))
    h = .0030 * l1 + .0016 * l2 + .0007 * l3 - .0100 * cat + .006 * bud + .0004 * halka; h = gaussian_filter(h, .8, mode='wrap'); oy = np.clip(1 - 150 * np.maximum(oyukluk(h, (3, 9)), 0), 0, 1) * (1 - .85 * cat)
    ac = ss(-1.6, 1.8, .55 * l1 + .55 * l2 + .5 * l3); leke = ss(-.4, 1.3, pgur(H, W, 2, 3, r, 3)); c = kar(lin('#5d5146')[None, None], lin('#b9ae9c')[None, None], ac[..., None]); c = kar(c, lin('#7b6149'), (.42 * leke)[..., None]); c = c * (.45 + .55 * oy)[..., None]; c = kar(c, lin('#231a13'), (.88 * cat)[..., None]); c = kar(c, lin('#4a3524'), (.60 * bud * (1 - .16 * halka))[..., None]); lk = ss(1.15, 1.7, pgur(H, W, 14, 40, r, 2)) * ss(-.2, .9, pgur(H, W, 3, 5, r, 2)); c = kar(c, lin('#a7a884'), (.55 * lk)[..., None]); out.append((c, egim(h, dy, dx), oy))
    # --- kaba kabuk (çam, meşe): uzun levhalar, derin yarıklar, yarıkta yosun
    r = np.random.default_rng(77); nb_ = 120; P = np.stack([r.random(nb_), r.random(nb_)], 1); f1 = np.full((H, W), 9.); f2 = f1.copy(); kim = np.zeros((H, W), int); sx = 6.5; wx = X + .020 * pgur(H, W, 9, 7, r, 3); wy = Y + .020 * pgur(H, W, 9, 9, r, 3)
    for i, (px, py) in enumerate(P):
        d = np.hypot(((wx - px + .5) % 1 - .5) * 1. / sx, ((wy - py + .5) % 1 - .5) * .34); y1 = d < f1; f2 = np.where(y1, f1, np.minimum(f2, d)); kim = np.where(y1, i, kim); f1 = np.where(y1, d, f1)
    yar = ss(.0062, .0010, f2 - f1); lv = r.random(nb_)[kim]; ince = pgur(H, W, 70, 26, r, 2); kat = pgur(H, W, 26, 9, r, 2); h = .011 * (1 - yar) * (.65 + .5 * lv) + .0022 * kat + .0012 * ince; h = gaussian_filter(h, .8, mode='wrap'); oy = np.clip(1 - 95 * np.maximum(oyukluk(h, (4, 12)), 0), 0, 1) * (1 - .55 * yar)
    c = kar(lin('#3a2c22')[None, None], lin('#7d6a58')[None, None], ss(-1.4, 1.6, kat * .7 + ince * .6 + (lv - .5) * 1.8)[..., None]); c = c * (.35 + .65 * oy)[..., None]; ys = ss(.2, 1.1, pgur(H, W, 5, 7, r, 3)) * ss(.05, .8, yar + .25 * ss(.3, 1.4, ince)); c = kar(c, lin('#5c6428') * (.7 + .3 * oy)[..., None], (.70 * ys)[..., None]); lk = ss(1.2, 1.9, pgur(H, W, 30, 60, r, 2)) * ss(0, 1, pgur(H, W, 4, 5, r, 2)); c = kar(c, lin('#9aa08c'), (.5 * lk * (1 - yar))[..., None]); out.append((c, egim(h, dy, dx), oy))
    c, n, o = [np.concatenate([a[i] for a in out], 0) for i in range(3)]; return dict(renk=kucult(c, K), yon=kucult(n, K), oyuk=kucult(o, K), ort=np.ones((N, N)))
# ---------------------------------------------------------------- borulardan karo
def boru(P, R, k=6, burk=0.):
    """çizgi P (n,3), yarıçap R (n) -> V, F, (u boy, açı)"""
    P = np.asarray(P, float); T = birim(np.gradient(P, axis=0)); a = np.where(abs(T[:1, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]); S = birim(np.cross(a, T[:1]))[0]; V, U = [], []; al = np.arange(k) / k * 2 * math.pi; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for i in range(len(P)): S = birim(S - T[i] * (S @ T[i])); B = np.cross(T[i], S); q = al + burk * i; V.append(P[i] + R[i] * (np.cos(q)[:, None] * S + np.sin(q)[:, None] * B)); U.append(np.stack([np.full(k, L[i]), al / (2 * math.pi)], 1))
    n = len(P); i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing='ij'); a, b = (i * k + j).ravel(), (i * k + (j + 1) % k).ravel(); F = np.concatenate([np.stack([a, b, a + k], 1), np.stack([b, b + k, a + k], 1)]); c = len(V) * k; V.append(P[-1:]); U.append([[L[-1], 0]]); V.append(P[:1]); U.append([[0, 0]]); m = np.arange(k); F = np.concatenate([F, np.stack([(n - 1) * k + m, (n - 1) * k + (m + 1) % k, np.full(k, c)], 1), np.stack([(m + 1) % k, m, np.full(k, c + 1)], 1)]); return np.concatenate(V), F, np.concatenate(U)
class Karo:
    """karoya düşen biçimler; kenarı aşanlar öteki yana da konur"""
    def __init__(s, boy): s.b = boy; s.V, s.F, s.C, s.n, s.R = [], [], [], 0, []
    def ekle(s, V, F, C, tekrar=True):
        lo, hi = V.min(0), V.max(0)
        for ix in (-1, 0, 1) if tekrar else (0,):
            for iz in (-1, 0, 1) if tekrar else (0,):
                if hi[0] + ix * s.b < -.35 or lo[0] + ix * s.b > s.b + .35 or hi[2] + iz * s.b < -.35 or lo[2] + iz * s.b > s.b + .35: continue
                s.V.append(V + [ix * s.b, 0, iz * s.b]); s.F.append(F + s.n); s.C.append(C); s.n += len(V)
    def pisir(s, n=N, ornek=2, ao=28, uzak=.10, zemin=(.03, .025, .02), en=None, boy=None, dilim=None):
        """yukarıdan dik ışın -> renk, yon (v = +z), oyuk, örtü, yükseklik"""
        V, F, C = np.concatenate(s.V), np.concatenate(s.F), np.concatenate(s.C); I = Isin(V, F); nk = n * ornek; en = en or s.b; boy = boy or s.b; ny = int(round(nk * boy / en)); g = (np.arange(nk) + .5) / nk * en; gz = (np.arange(ny) + .5) / ny * boy
        if dilim: k, m = dilim; q = ny // ornek; gz = gz[q * k // m * ornek:q * (k + 1) // m * ornek]; ny = len(gz)
        Z, X = np.meshgrid(gz, g, indexing='ij'); O = np.stack([X.ravel(), np.full(X.size, 5.), Z.ravel()], 1); p, u, v, t = I.vur(O, np.tile([0, -1., 0], (len(O), 1))); m = p >= 0; T = F[p[m]]; w = np.stack([1 - u[m] - v[m], u[m], v[m]], 1); a = V[T[:, 0]]; gn = birim(np.cross(V[T[:, 1]] - a, V[T[:, 2]] - a)); gn = np.where(gn[:, 1:2] < 0, -gn, gn)
        kn = np.zeros_like(V); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); [np.add.at(kn, F[:, k], fn) for k in range(3)]; kn = birim(kn); nn = birim((kn[T] * w[..., None]).sum(1)); nn = np.where((nn * gn).sum(1, keepdims=True) < 0, -nn, nn); nn[:, 1] = np.maximum(nn[:, 1], .12); nn = birim(nn); R = np.tile(np.array(zemin, float), (len(O), 1)); R[m] = (C[T] * w[..., None]).sum(1); Y = np.where(m, 5 - t, 0.); A = np.zeros(len(O)); Q = O[m] - [0, 1., 0] * t[m][:, None] + nn * .0012; k0 = np.zeros(m.sum()); D = yarikure(ao); Tt, B = cerceve(nn); rs = np.random.default_rng(3).random(m.sum()) * 6.283
        for d in D: c, q = np.cos(rs), np.sin(rs); x, z = d[0] * c - d[1] * q, d[0] * q + d[1] * c; dd = Tt * x[:, None] + B * z[:, None] + nn * d[2]; hit = I.vur(Q, dd, uzak); k0 += np.where(hit[0] >= 0, np.clip(hit[3] / uzak, 0, 1) ** .7, 1.)
        A[m] = k0 / ao; f = lambda q, c=(): kucult(q.reshape((ny, nk) + c), ornek); Nn = np.zeros((len(O), 2)); Nn[m] = nn[:, [0, 2]]; return dict(renk=f(R, (3,)), yon=f(Nn, (2,)), oyuk=f(A), ort=f(m.astype(float)), yuk=f(Y), maske=m.reshape(ny, nk))
def egri(p, yon, boy, kiv, r, n=9, dik=0.):
    """yerde uzanan kıvrık çizgi: p orta nokta (x, y, z), yon radyan"""
    s = np.linspace(-.5, .5, n) * boy; a = yon + kiv * s / boy * 2 + .22 * np.cumsum(r.normal(0, .35, n)) / n ** .5; dx = np.gradient(s); x = np.cumsum(np.cos(a) * dx); z = np.cumsum(np.sin(a) * dx); o = n // 2; return np.stack([p[0] + x - x[o], np.full(n, p[1]) + dik * s + .004 * np.cumsum(r.normal(0, 1, n)) / n ** .5, p[2] + z - z[o]], 1)
DAL = ['#8f7f6b', '#6d5a48', '#a89a85', '#574536', '#7a6a58', '#4a3b2f', '#94806a', '#b3a793']; OT = ['#a89467', '#bba77c', '#8f7c55', '#c9b98f', '#786848', '#9d8a60', '#6b5d41']; YOS = ['#565b2c', '#686a38', '#474a24', '#7a7744']
def dal_koy(K, r, p, yon, boy, yar, kiv, ton, dik=0., n=9, k=6, ciz=True):
    P = egri(p, yon, boy, kiv, r, n, dik); q = np.linspace(0, 1, n); R = yar * (1 - .45 * q) * (1 + .10 * r.normal(size=n)); V, F, U = boru(P, R, k, .1); c = lin(ton); f = r.random() * 90; g = gur(np.stack([U[:, 0] * 9, U[:, 1] * 30, np.full(len(U), f)], 1), 1., 3, 2) if yar > .012 else .5 + .28 * np.sin(U[:, 0] * 31 + f) + .22 * np.sin(U[:, 1] * 12.6 + U[:, 0] * 47 + f * 3); C = c * (.62 + .76 * g)[:, None]; C[-2:] = lin('#a58c68') * r.uniform(.6, 1.1); K.ekle(V, F, C)
def dilimli(ad, K, son, **o):
    """her çağrıda bir dilim pişirir (DILIM=6); hepsi bitince birleştirip döndürür, bitmediyse None"""
    m = int(os.environ.get('DILIM', 1))
    if m == 1: return son(K().pisir(**o))
    y = lambda k: f'{CALISMA}d_{ad}_{k}.npz'; k = next((k for k in range(m) if not os.path.exists(y(k))), None)
    ag = f'{CALISMA}d_{ad}_ag.npz'
    if not os.path.exists(ag): q = K(); np.savez(ag, b=q.b, V=np.concatenate(q.V).astype('f4'), F=np.concatenate(q.F), C=np.concatenate(q.C).astype('f4')); return None
    if k is not None: z = np.load(ag); q = Karo(float(z['b'])); q.V, q.F, q.C = [z['V']], [z['F']], [z['C']]; np.savez(y(k), **q.pisir(dilim=(k, m), **o))
    if not all(os.path.exists(y(k)) for k in range(m)): return None
    P = [dict(np.load(y(k))) for k in range(m)]; [os.remove(y(k)) for k in range(m)]; os.remove(ag); return son({a: np.concatenate([p[a] for p in P], 0) for a in P[0]})
def orgu():
    """sık dal örgüsü: altta kalın dallar, üstte ince; hepsi yatık, karoda dönemli"""
    return dilimli('orgu', orgu_ag, orgu_son, ao=16, uzak=.09, zemin=(.055, .042, .030))
def orgu_son(o): o['renk'] *= (.32 + .68 * ss(.02, .11, o['yuk']))[..., None]; return o
def orgu_ag():
    r = np.random.default_rng(8); B = 1.6; K = Karo(B); y = 0.
    for i in range(46): dal_koy(K, r, (r.random() * B, .02 + .05 * r.random(), r.random() * B), r.normal(0, .55), r.uniform(.7, 1.5), r.uniform(.022, .038), r.normal(0, .35), r.choice(DAL), r.normal(0, .03))
    for i in range(170): dal_koy(K, r, (r.random() * B, .055 + .05 * r.random(), r.random() * B), r.normal(0, .75), r.uniform(.45, 1.1), r.uniform(.008, .018), r.normal(0, .6), r.choice(DAL), r.normal(0, .05), 8, 5)
    for i in range(420): dal_koy(K, r, (r.random() * B, .075 + .055 * r.random(), r.random() * B), r.uniform(0, 6.283), r.uniform(.15, .55), r.uniform(.002, .006), r.normal(0, .9), r.choice(DAL[:4] + OT[:3]), r.normal(0, .08), 6, 4)
    for i in range(150): # örgünün arasına sıkışmış ot demetleri
        x, z, a, t = r.random() * B, r.random() * B, r.normal(0, .8), r.choice(OT)
        for j in range(r.integers(3, 8)): dal_koy(K, r, ((x + r.normal(0, .02)) % B, .085 + .05 * r.random(), (z + r.normal(0, .02)) % B), a + r.normal(0, .16), r.uniform(.14, .42), r.uniform(.0016, .0032), r.normal(0, .6), t, r.normal(0, .10), 5, 3)
    return K
def yosun_top(K, r, x, z, y, b, renk):
    """yosun yastığı: kısa dik tüyler"""
    n = int(260 * (b / .06) ** 2); a = r.random(n) * 6.283; q = b * np.sqrt(r.random(n)); px, pz = x + np.cos(a) * q, z + np.sin(a) * q; yy = y + .45 * b * np.sqrt(np.clip(1 - (q / b) ** 2, 0, 1)); L = r.uniform(.007, .017, n); th = r.normal(0, .55, (n, 2)); w = r.uniform(.0010, .0018, n); d = birim(np.stack([th[:, 0] + .5 * np.cos(a) * q / b, np.ones(n), th[:, 1] + .5 * np.sin(a) * q / b], 1)); s = np.stack([np.cos(a * 3.1), 0 * a, np.sin(a * 3.1)], 1); P = np.stack([px, yy, pz], 1); V = np.concatenate([P - s * w[:, None], P + s * w[:, None], P + d * L[:, None]]); i = np.arange(n); c = lin(renk) * r.uniform(.55, 1.35, (n, 1)); K.ekle(V, np.stack([i, i + n, i + 2 * n], 1), np.concatenate([c * .45, c * .45, c * 1.25]))
def tuy_ag(b, r, ton, uc):
    """tüy: sap + iki yana ince tel dizisi. yerel: x boyunca uzanır, y yukarı"""
    V, F, C, n = [], [], [], 0; m = 46; t = np.linspace(0, 1, m); sap = np.stack([t * b, .05 * b * np.sin(t * 2.6) * .6, .10 * b * t * t], 1); v, f, _ = boru(sap, .0105 * b * (1 - .8 * t) + .0004, 4); V.append(v); F.append(f); C.append(np.tile(lin('#cfc4ae'), (len(v), 1))); n = len(v)
    for s in (-1, 1):
        for i in range(5, m):
            u = t[i]; L = b * .17 * math.sin(math.pi * min(1, .12 + u * .95)) ** .6 * (1.15 if s > 0 else .8) * r.uniform(.86, 1.06); yon = birim(np.array([.75, .10, s * 1.])); a = sap[i]; w = b * .012; q = np.stack([a, a + [w, 0, 0], a + yon * L * .6 + [0, .015 * b, 0], a + yon * L * .6 + [w, .015 * b, 0], a + yon * L]); V.append(q); F.append(np.array([[0, 1, 2], [1, 3, 2], [2, 3, 4]]) + n); n += 5; k = kar(lin(ton), lin(uc), ss(.45, .95, u) * (.7 + .3 * r.random())); C.append(np.stack([k * .8, k * .8, k, k, k * 1.15]))
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)
def koy(V, p, yon, egik=0., olcek=1.): c, s = math.cos(yon), math.sin(yon); ce, se = math.cos(egik), math.sin(egik); q = V * olcek; q = np.stack([q[:, 0] * ce - q[:, 1] * se, q[:, 0] * se + q[:, 1] * ce, q[:, 2]], 1); return np.stack([q[:, 0] * c - q[:, 2] * s, q[:, 1], q[:, 0] * s + q[:, 2] * c], 1) + p
def dolgu():
    """yuvanın içi: ezilmiş kuru ot, yosun yastıkları, ince dal, tüy"""
    return dilimli('dolgu', dolgu_ag, dolgu_son, ao=16, uzak=.07, zemin=(.085, .064, .040))
def dolgu_son(o): o['renk'] *= (.42 + .58 * ss(.0, .06, o['yuk']))[..., None]; return o
def dolgu_ag():
    r = np.random.default_rng(14); B = 1.3; K = Karo(B); yk = lambda x, z: .018 * math.sin(x * 6.283 / B + 1) * math.cos(z * 6.283 / B) + .012 * math.sin((x + z) * 6.283 * 2 / B)
    for i in range(70): x, z = r.random(2) * B; dal_koy(K, r, (x, .01 + yk(x, z), z), r.uniform(0, 6.283), r.uniform(.2, .8), r.uniform(.004, .012), r.normal(0, .7), r.choice(DAL), r.normal(0, .05), 7, 5)
    for i in range(330): # yatırılmış kaba ot, saz: demetler birlikte akar
        x, z = r.random(2) * B; a = .8 * math.sin(x * 6.283 / B) + .9 * math.cos(z * 6.283 / B) + r.normal(0, .55); t = r.choice(OT); by = r.uniform(.22, .60)
        for j in range(r.integers(5, 12)): dal_koy(K, r, ((x + r.normal(0, .030)) % B, .020 + yk(x, z) + .036 * r.random(), (z + r.normal(0, .030)) % B), a + r.normal(0, .13), by * r.uniform(.7, 1.2), r.uniform(.0020, .0042), r.normal(0, .55), t, r.normal(0, .07), 6, 3)
    for i in range(13):
        x, z = r.random(2) * B
        for j in range(r.integers(2, 6)): yosun_top(K, r, (x + r.normal(0, .06)) % B, (z + r.normal(0, .06)) % B, .044 + yk(x, z), r.uniform(.030, .070), r.choice(YOS))
    for i in range(9): V, F, C = tuy_ag(r.uniform(.12, .24), r, r.choice(['#6a5a4c', '#8b7a68', '#3f342c']), r.choice(['#2e2520', '#d8ccb8'])); K.ekle(koy(V, [r.random() * B, .066, r.random() * B], r.uniform(0, 6.283), r.normal(0, .06)), F, C)
    for i in range(110): x, z = r.random(2) * B; dal_koy(K, r, (x, .055 + yk(x, z) + .02 * r.random(), z), r.uniform(0, 6.283), r.uniform(.12, .4), r.uniform(.0016, .0030), r.normal(0, 1.4), r.choice(OT[:4]), r.normal(0, .15), 6, 3)
    return K
# ---------------------------------------------------------------- 3: kartlar. Hücreler (x0, y0, x1, y1) 512'lik karoda: js/24-yuva.js ve kur.py buradan okur
KART = dict(ot0=(0, 0, 128, 192), ot1=(128, 0, 256, 192), ot2=(256, 0, 384, 192), yosun=(384, 0, 512, 128), dal0=(0, 192, 192, 384), dal1=(192, 192, 384, 384), tuy0=(384, 128, 448, 320), tuy1=(448, 128, 512, 320), pul0=(384, 320, 512, 512), pul1=(0, 384, 128, 512), yaprak=(128, 384, 256, 512), dal2=(256, 384, 384, 512))
def yandan(V): return np.stack([V[:, 0], V[:, 2], -V[:, 1]], 1)  # dik duran şey yukarıdan bakışa yatırılır: yukarı = -z (v 0 üst)
def kart():
    r = np.random.default_rng(31); O = {k: np.zeros((N, N, 3)) if k == 'renk' else np.zeros((N, N, 2)) if k == 'yon' else np.zeros((N, N)) for k in ('renk', 'yon', 'oyuk', 'ort')}
    def yaz(ad, K, en, boy, ao=16, uzak=.05, or_=4): x0, y0, x1, y1 = KART[ad]; o = K.pisir(x1 - x0, or_, ao, uzak, (0, 0, 0), en, boy); q = np.maximum(o['ort'], 1e-3); O['renk'][y0:y1, x0:x1] = o['renk'] / q[..., None]; O['yon'][y0:y1, x0:x1] = o['yon'] / q[..., None]; O['oyuk'][y0:y1, x0:x1] = o['oyuk'] / q; O['ort'][y0:y1, x0:x1] = o['ort']
    for j, ad in enumerate(('ot0', 'ot1', 'ot2')): # ot tutamı: dipten yelpaze, .40 x .60 m
        K = Karo(9); en, by = .40, .60
        for i in range((70, 46, 30)[j]):
            x = en / 2 + r.normal(0, .045 + .02 * j); L = r.uniform(.30, .97) * by * (1, .85, .62)[j]; yt = r.normal(0, .23); kv = r.normal(0, .35) + yt * .9; t = np.linspace(0, 1, 9); px = x + L * (yt * t + .5 * kv * t * t); py = L * (t - .16 * abs(kv) * t ** 3); px = np.clip(px, .006, en - .006); w = r.uniform(.0018, .0042) * (1 - t ** 2.2) + .0003; c = lin(r.choice(OT)) * r.uniform(.75, 1.3); V, F, U = boru(np.stack([px, .02 * r.random() + .01 * t * r.normal(), by - py], 1), w, 4); V[:, 1] *= .6; g = U[:, 0] / U[:, 0].max(); K.ekle(V, F, c * (.38 + .72 * g)[:, None], False)
            if r.random() < .16 and j < 2: # başak
                for q in range(9): a = t[-1] - q * .02; e = np.array([px[-1] - q * .0016 * yt * 8, .03, by - py[-1] + q * .0062]); s = -1 if q % 2 else 1; v, f, _ = boru(np.stack([e, e + [s * .004, 0, -.006], e + [s * .005, 0, -.013]]), np.array([.0012, .0026, .0004]), 4); K.ekle(v, f, np.tile(lin('#c2a566'), (len(v), 1)), False)
        yaz(ad, K, en, by)
    K = Karo(9); # yosun yastığı yandan: .16 x .16
    for i in range(7): yosun_top(K, r, .08 + r.normal(0, .028), .04 * r.random(), .012 + .012 * r.random(), r.uniform(.030, .050), r.choice(YOS))
    K.V = [np.stack([v[:, 0], v[:, 2], .16 - v[:, 1] * 1.6], 1) for v in K.V]; yaz('yosun', K, .16, .16, 12, .02)
    def cali(ad, en, by, n0, kal, ton, tr): # kırık ince dal yelpazesi (üstten)
        K = Karo(9); rr = np.random.default_rng(tr)
        def kol(p, a, L, R, d):
            n = 7; aa = a + np.cumsum(rr.normal(0, .13, n)); P = [np.array(p)]; [P.append(P[-1] + np.array([math.cos(q), rr.normal(0, .06), math.sin(q)]) * L / n) for q in aa]; P = np.array(P); P[:, 0] = np.clip(P[:, 0], .004, en - .004); P[:, 2] = np.clip(P[:, 2], .004, by - .004); V, F, U = boru(P, R * np.linspace(1, .45, n + 1), 5); g = gur(np.stack([U[:, 0] * 20, U[:, 1] * 9, 0 * U[:, 0] + rr.random() * 50], 1), 1., 1, 2); K.ekle(V, F, lin(rr.choice(ton)) * (.6 + .8 * g)[:, None], False)
            if d < 3: [kol(P[q], aa[q - 1] + rr.choice((-1, 1)) * rr.uniform(.45, 1.0), L * rr.uniform(.40, .72), R * .58, d + 1) for q in range(2, n + 1) if rr.random() < (.72, .6, .35)[d]]
        for i in range(n0): kol((.01, .02 + .01 * i, by * (.5 + .16 * rr.normal())), rr.normal(0, .16), en * rr.uniform(.75, 1.02), kal, 0)
        yaz(ad, K, en, by, 12, .05)
    cali('dal0', .9, .9, 2, .0095, DAL, 5); cali('dal1', .9, .9, 3, .0070, DAL[2:] + ['#8d8468'], 9); cali('dal2', .7, .7, 2, .0085, DAL, 15)
    for ad, t, u in (('tuy0', '#75675a', '#2b221d'), ('tuy1', '#b9ab98', '#5d5045')): K = Karo(9); V, F, C = tuy_ag(.42, r, t, u); K.ekle(np.stack([V[:, 2] + .062, V[:, 1], .44 - V[:, 0]], 1), F, C, False); yaz(ad, K, .15, .45, 12, .03)
    # ananın dökülen pulu: damla biçimli, sırtında kaburga, dibi açık renk
    for ad, t0, t1 in (('pul0', '#4a0d0a', '#a02a18'), ('pul1', '#240a08', '#6e1c12')):
        x0, y0, x1, y1 = KART[ad]; h, w = (y1 - y0) * 4, (x1 - x0) * 4; Y, X = np.meshgrid((np.arange(h) + .5) / h, (np.arange(w) + .5) / w * 2 - 1, indexing='ij'); q = Y; gen = .86 * np.where(q < .40, (np.maximum(q, 1e-4) / .40) ** .55, np.maximum(1 - ((q - .40) / .57) ** 2.0, 0) ** .75); s = X / np.maximum(gen, 1e-3); m = (abs(s) < 1) & (q > .015) & (q < .97); ke = np.clip(1 - s * s, 0, 1); hl = np.sin((q + .10 * s * s) * 95 + 1.3 * np.sin(q * 9)) * .5 + .5; yk = .13 * ke ** .7 + .055 * np.exp(-(X / .07) ** 2) * ss(.02, .3, q) + .010 * hl + .012 * pgur(h, w, 9, 14, r, 3); g = egim(yk, 1.5 / h, 1.1 / w, .9); c = kar(lin(t0)[None, None], lin(t1)[None, None], (ss(.1, .95, q) * (.55 + .45 * hl) * (.6 + .4 * ke))[..., None]); c = kar(c, lin('#c9a071'), (ss(.17, .02, q) * .85)[..., None]); c = kar(c, lin('#0f0807'), (.5 * ss(.55, 1.4, pgur(h, w, 5, 6, r, 3)))[..., None]); mm = m[..., None].astype(float); q4 = lambda a: kucult(a, 4); ort = q4(m.astype(float)); pay = np.maximum(ort, 1e-3); O['renk'][y0:y1, x0:x1] = q4(c * mm) / pay[..., None]; O['yon'][y0:y1, x0:x1] = q4(g * mm) / pay[..., None]; O['oyuk'][y0:y1, x0:x1] = q4((.55 + .45 * ke) * m) / pay; O['ort'][y0:y1, x0:x1] = ort
    K = Karo(9) # kuru yapraklar .22 m
    for i in range(7):
        a, x, z = r.uniform(0, 6.283), r.uniform(.05, .17), r.uniform(.05, .17); t = np.linspace(0, 1, 9); L = r.uniform(.055, .085); w = L * .30 * np.sin(np.pi * t) ** .8; q = np.stack([t * L - L / 2, .012 + .02 * r.random() + .012 * np.sin(t * 3), 0 * t], 1); V = np.concatenate([q + np.stack([0 * t, .010 * t, w], 1), q, q + np.stack([0 * t, .008 * t, -w], 1)]); n = 9; F = np.concatenate([[[k * n + i_, k * n + i_ + 1, (k + 1) * n + i_], [k * n + i_ + 1, (k + 1) * n + i_ + 1, (k + 1) * n + i_]] for k in range(2) for i_ in range(n - 1)]); c = lin(r.choice(['#a4672a', '#8a4a1e', '#c08a3c', '#6d4422'])); K.ekle(koy(V, [x, 0, z], a), F, np.concatenate([np.tile(c * 1.05, (n, 1)), np.tile(c * .55, (n, 1)), np.tile(c * .9, (n, 1))]), False)
    yaz('yaprak', K, .22, .22, 12, .03); return O
# ---------------------------------------------------------------- 5: yer. Hücreler: iz (iki çizme izi, 0,0-256,256), sürüme (256,0-512,512), is (0,256-256,512)
YER5 = dict(iz=(0, 0, 256, 256), surume=(256, 0, 512, 512), isli=(0, 256, 256, 512))
def yer5():
    r = np.random.default_rng(3); K = 2; M = N * K; c = np.zeros((M, M, 3)); h = np.zeros((M, M)); o = np.zeros((M, M)); ky = lambda k: tuple(v * K for v in YER5[k]); mm = np.zeros((M, M)) # m/piksel
    # kül ve toprak üstünde iki çizme izi: 1.0 x 1.0 m
    x0, y0, x1, y1 = ky('iz'); n = y1 - y0; Y, X = np.meshgrid((np.arange(n) + .5) / n, (np.arange(n) + .5) / n, indexing='ij'); g1, g2, g3 = pgur(n, n, 4, 4, r, 5), pgur(n, n, 30, 30, r, 3), pgur(n, n, 90, 90, r, 1); H = .0035 * g1 + .0022 * g2 + .0013 * g3; IZ = np.zeros((n, n)); KE = np.zeros((n, n))
    for cx, cy, a, sol in ((.31, .66, -.10, 1), (.67, .33, .13, -1)):
        px, py = X - cx, Y - cy; ca, sa = math.cos(a), math.sin(a); u, v = px * ca + py * sa, -px * sa + py * ca; # v: topuk +, burun -
        L = .165; t = v / L; en = .054 + .012 * np.exp(-((t + .52) / .42) ** 2) - .013 * np.exp(-((t - .18) / .22) ** 2); u2 = u - sol * .012 * np.exp(-((t + .6) / .5) ** 2); d = np.maximum(abs(u2) - en, 0); uc = np.maximum(abs(t) - .80, 0) * L * 1.0; e = np.hypot(np.where(abs(t) > .80, np.maximum(abs(u2) - en * np.sqrt(np.clip(1 - ((abs(t) - .80) / .22) ** 2, 0, 1)), 0), d), np.maximum(abs(t) - 1.02, 0) * L); ic = ss(.006, -.001, e); kem = (abs(t - .30) < .10); de = ic * (1 - .75 * kem); kab = np.where(t < .15, ss(.2, .8, np.sin(t * 34) * .5 + .5), ss(.2, .8, np.sin(t * 40) * .5 + .5)) * ic * ss(.0, .012, en - abs(u2)); IZ = np.maximum(IZ, de); H += -.016 * de + .0055 * kab * de; KE = np.maximum(KE, ss(.030, .004, e) * (1 - ic))
    H += .0055 * KE * (.6 + .5 * g2); kum = kar(lin('#5b5046')[None, None], lin('#8a7b69')[None, None], ss(-1.2, 1.6, g1 * .6 + g2 * .7)[..., None]); kl = ss(-.3, .9, pgur(n, n, 3, 3, r, 4)); kum = kar(kum, lin('#2a2522'), (.62 * kl)[..., None]); kum = kum * (1 - .42 * IZ + .10 * KE)[..., None]; q = np.hypot((X - .5) / .5, (Y - .5) / .5); or_ = ss(.98, .45, q + .16 * pgur(n, n, 6, 6, r, 4)); c[y0:y1, x0:x1] = kum; h[y0:y1, x0:x1] = H * n; o[y0:y1, x0:x1] = or_
    # sürüme izi: yumurtanın yuvadan kenara sürüklenişi, 1.2 m en, 2.4 m boy (v boyunca)
    x0, y0, x1, y1 = ky('surume'); nx, ny = x1 - x0, y1 - y0; Y, X = np.meshgrid((np.arange(ny) + .5) / ny, (np.arange(nx) + .5) / nx, indexing='ij'); u = (X - .5) * 1.2 + .05 * np.sin(Y * 5.) + .02 * np.sin(Y * 13 + 1); g1, g2 = pgur(ny, nx, 12, 5, r, 5), pgur(ny, nx, 90, 45, r, 2); cz = pgur(ny, nx, 3, 70, r, 1); H = .003 * g1 + .0016 * g2; ol = ss(.36, .22, abs(u)); ke = ss(.10, .0, abs(abs(u) - .36)); H += -.016 * ol + .014 * ke * (.7 + .4 * g1) + .0040 * cz * ol; kum = kar(lin('#5a4e43')[None, None], lin('#94846f')[None, None], ss(-1.3, 1.5, g1 * .7 + g2 * .5 + cz * .6 * ol)[..., None]); kum = kar(kum, lin('#2b2521'), (.55 * ss(-.2, 1., pgur(ny, nx, 6, 3, r, 4)))[..., None]); c[y0:y1, x0:x1] = kum; h[y0:y1, x0:x1] = H * nx / 1.2; o[y0:y1, x0:x1] = ss(.60, .36, abs(u) + .07 * g1) * ss(0, .16, Y) * ss(1, .84, Y) * (.75 + .25 * ol)
    # is: yanmış kaya, yıldız gibi dağılan kurum (çarpan olarak kullanılır: renk = kalan ışık)
    x0, y0, x1, y1 = ky('isli'); n = x1 - x0; Y, X = np.meshgrid((np.arange(n) + .5) / n * 2 - 1, (np.arange(n) + .5) / n * 2 - 1, indexing='ij'); q = np.hypot(X, Y); a = np.arctan2(Y, X); dl = pgur(n, n, 5, 5, r, 5); an = np.interp((a / 6.283) % 1, np.linspace(0, 1, 64, endpoint=False), gaussian_filter(np.random.default_rng(9).normal(size=64), 1., mode='wrap') * 1.6, period=1); k = ss(1.0, .25, q + .16 * an + .13 * dl); c[y0:y1, x0:x1] = lin('#1c1714') * (.8 + .3 * ss(-1, 1, dl))[..., None]; h[y0:y1, x0:x1] = 0; o[y0:y1, x0:x1] = k * (.72 + .28 * ss(-1, 1.2, pgur(n, n, 24, 24, r, 3)))
    for ad in YER5: # yer resminin kenarında hiç iz kalmasın: düz çizgi görünmez
        x0, y0, x1, y1 = ky(ad); Y, X = np.meshgrid(np.linspace(-1, 1, y1 - y0), np.linspace(-1, 1, x1 - x0), indexing='ij'); o[y0:y1, x0:x1] *= ss(.97, .70, np.hypot(X, Y)) if ad == 'isli' else ss(.97, .80, np.abs(X)) * ss(.97, .80, np.abs(Y))
    yn = egim(h, 1., 1., 1.); by = oyukluk(h, (4, 12)); oy = np.clip(1 - .10 * np.maximum(by, 0), .25, 1); return dict(renk=kucult(c, K), yon=kucult(yn, K), oyuk=kucult(oy, K), ort=kucult(o, K))
KAT = dict(kabuk=kabuk, orgu=orgu, dolgu=dolgu, kart=kart, yer=yer5)
if __name__ == '__main__':
    from PIL import Image
    ist = [a for a in sys.argv[1:] if a in KAT] or ([] if 'bak' in sys.argv else list(KAT))
    for a in ist:
        t = time.time(); o = KAT[a]()
        if o is None: print(a, 'dilim', round(time.time() - t, 1), 's'); continue
        np.savez_compressed(CALISMA + 'k_' + a + '.npz', **{k: v.astype('f4') for k, v in o.items() if k in ('renk', 'yon', 'oyuk', 'ort')}); print(a, 'tamam', round(time.time() - t, 1), 's  ort renk', o['renk'].reshape(-1, 3).mean(0).round(3))
    S = []
    for a in ('kabuk', 'orgu', 'dolgu', 'kart', 'yer', 'esya'):
        if not os.path.exists(CALISMA + 'k_' + a + '.npz'): continue
        o = np.load(CALISMA + 'k_' + a + '.npz'); n = np.concatenate([o['yon'] * .5 + .5, np.ones((N, N, 1))], 2); L = birim(np.array([-.5, -.45, .72])); nz = np.sqrt(np.clip(1 - (o['yon'] ** 2).sum(-1), 0, 1)); d = np.clip(o['yon'][..., 0] * L[0] + o['yon'][..., 1] * L[1] + nz * L[2], 0, 1); w = o['ort'][..., None]; is_ = o['renk'] * (d[..., None] * 2.1 * np.array([1.1, 1, .85]) + .55 * o['oyuk'][..., None]); is_ = is_ * w + np.array([.10, .14, .22]) * (1 - w); S.append(np.concatenate([srgb(np.clip(is_, 0, 1)), srgb(np.clip(o['renk'], 0, 1)) * w + .3 * (1 - w), n, np.repeat(o['oyuk'][..., None], 3, 2)], 0))
    Image.fromarray((np.clip(np.concatenate(S, 1), 0, 1) * 255).astype('u1')).save(CALISMA + 'dokular.png')
