"""Orman Kurdu (kurt) ve büyük kurt (buyukkurt): tek kalıp, iki ayar. Tilki hareketlerini (k_kurt) oynar.
Çalıştır: bl/bin/python karakter/kurt4.py kurt|buyukkurt [sil|bak|taslak|poz|pisir] [görüntü adı]
Uzay: Blender (z yukarı, baş -y'ye bakar, solu +x). Kalıp tilki iskeletinin kendi boyunda yontulur, en sonda dosya boyuna (OLCEK) küçültülür.
Zincirler: kuyruk (klibin tail_1..4 kemikleri üstünde; klip ne kadar kısılırsa kısılsın yaylanır, zemine yatar), büyük kurtta ayrıca yele0..3 (ikişer kemik).
ek: oran (kök yüksekliği çarpanı), omuz (oyundaki omuz boyu, m), carpan (oyunun birim ölçeği).
Başka karakterler de yardımcıları buradan alır: sdf (kapalı yüzey), tutam takımı (kürk), renk nitelikli malzeme, Yontu (LOD'lu Karakter)."""
import sys, time, math, os; sys.path.insert(0, 'bl_lib'); sys.path.insert(0, 'karakter')
import bpy, numpy as np, sahne, rig, giysi as g
from pisir import Karakter, uygula_mod, yaz_ag, ucgen, kopya
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1))
A3 = lambda *v: np.array(v, float)
birim = lambda v: v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-9)
# ---------------------------------------------------------------- kapalı yüzey (sdf) ----
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def don(rx=0, ry=0, rz=0):
    """derece; önce x, sonra y, sonra z ekseni çevresinde"""
    a, b, c = np.radians([rx, ry, rz]); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Z @ Y @ X
def elp(P, c, r, R=None):
    """elipsoit"""
    q = P - np.asarray(c, float); q = q @ R if R is not None else q; r = np.asarray(r, float); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / r ** 2, axis=1); return k0 * (k0 - 1) / (k1 + 1e-9)
def kap(P, a, b, ra, rb, yas=1.0):
    """yuvarlak uçlu koni; yas < 1: x yönünde yassı"""
    a, b = np.asarray(a, float), np.asarray(b, float); s = np.array([1 / yas, 1, 1]); d = b - a; q = P - a; t = np.clip((q @ d) / (d @ d + 1e-12), 0, 1); return np.linalg.norm((q - t[:, None] * d) * s, axis=1) - (ra + (rb - ra) * t)
def zinc(P, nok, yar, k=0, yas=1.0, ara=5):
    """noktalardan geçen, kalınlığı değişen boğumsuz boru"""
    N = np.array(nok, float); R = np.array(yar, float); t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(N, axis=0), axis=1))]); T = np.concatenate([np.linspace(t[i], t[i + 1], ara + 1)[:-1] for i in range(len(t) - 1)] + [[t[-1]]]); Q = np.stack([PchipInterpolator(t, N[:, i])(T) for i in range(3)], 1) if len(N) > 2 else N[0] + (N[1] - N[0]) * (T / t[-1])[:, None]; r = PchipInterpolator(t, R)(T) if len(N) > 2 else np.interp(T, t, R); d = np.full(len(P), 1e9)
    for i in range(len(Q) - 1): d = np.minimum(d, kap(P, Q[i], Q[i + 1], r[i], r[i + 1], yas))
    return d
def istasyon(P, tab, us=2.2):
    """y boyunca kesitler: (y, alt, üst, yarı en)"""
    T = np.array(tab, float); T = T[np.argsort(T[:, 0])]; y = np.clip(P[:, 1], T[0, 0], T[-1, 0]); al, uz, w = [PchipInterpolator(T[:, 0], T[:, i])(y) for i in (1, 2, 3)]; zc, h = (al + uz) / 2, (uz - al) / 2; f = ((np.abs(P[:, 0]) / w) ** us + (np.abs(P[:, 2] - zc) / h) ** us) ** (1 / us); d = (f - 1) * np.minimum(w, h); return np.where(P[:, 1] == y, d, np.hypot(P[:, 1] - y, np.maximum(d, 0)))
def yuzey_agi(f, lo, hi, h):
    """f(P) < 0 içi dolu; dörtgen ağ (naive surface nets) -> V, F"""
    lo = np.array(lo, float); n = np.ceil((np.array(hi) - lo) / h).astype(int) + 1; ax = [lo[i] + np.arange(n[i]) * h for i in range(3)]; D = np.empty(n, 'f4'); Y, Z = np.meshgrid(ax[1], ax[2], indexing='ij'); yz = np.stack([Y.ravel(), Z.ravel()], 1)
    for i, x in enumerate(ax[0]): D[i] = f(np.concatenate([np.full((len(yz), 1), x), yz], 1)).reshape(n[1], n[2])
    s = D < 0; c = sum(s[a:n[0] - 1 + a, b:n[1] - 1 + b, d:n[2] - 1 + d].astype('i1') for a in (0, 1) for b in (0, 1) for d in (0, 1)); act = np.argwhere((c > 0) & (c < 8)); no = -np.ones(np.array(n) - 1, int); no[tuple(act.T)] = np.arange(len(act)); P = np.zeros((len(act), 3)); K = np.zeros(len(act))
    for e in range(3):
        for a in (0, 1):
            for b in (0, 1): o = np.zeros(3, int); o[(e + 1) % 3] = a; o[(e + 2) % 3] = b; q = act + o; r = q.copy(); r[:, e] += 1; d0, d1 = D[tuple(q.T)], D[tuple(r.T)]; m = (d0 < 0) != (d1 < 0); t = d0[m] / (d0[m] - d1[m]); v = q[m].astype(float); v[:, e] += t; P[m] += v; K[m] += 1
    P = lo + P / K[:, None] * h; F = []
    for e in range(3):
        a, b = (e + 1) % 3, (e + 2) % 3; s0 = [slice(None)] * 3; s0[e] = slice(0, -1); s1 = [slice(None)] * 3; s1[e] = slice(1, None); q = np.argwhere(s[tuple(s0)] != s[tuple(s1)]); q = q[(q[:, a] > 0) & (q[:, b] > 0) & (q[:, a] < n[a] - 1) & (q[:, b] < n[b] - 1)]; ic = s[tuple(q.T)]; Q = []
        for da, db in ((-1, -1), (0, -1), (0, 0), (-1, 0)): z = q.copy(); z[:, a] += da; z[:, b] += db; Q.append(no[tuple(z.T)])
        Q = np.stack(Q, 1); Q[~ic] = Q[~ic][:, ::-1]; F.append(Q)
    return P, np.concatenate(F)
def duzelt(V, F, n=2, k=.5):
    """Laplace yumuşatma"""
    E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 3]], F[:, [3, 0]]]) if F.shape[1] == 4 else np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); say = np.bincount(E.ravel(), minlength=len(V)).astype(float)
    for _ in range(n): S = np.stack([np.bincount(E[:, 0], V[E[:, 1], i], len(V)) + np.bincount(E[:, 1], V[E[:, 0], i], len(V)) for i in range(3)], 1); V = V * (1 - k) + S / np.maximum(say, 1)[:, None] * k
    return V
# ---------------------------------------------------------------- iskelet ----
G_YUK, ORAN = 1.0, 1.0
def iskelet(p):
    """tilki iskeleti, kurt oranlarıyla: önkol uzun, dirsek yüksek, kuyruk aşağıda taşınır (bağlama duruşu = kurdun kendi duruşu)"""
    k = rig.Kaynak('fox'); J = {n: rig.bl(k.rp[k.id[n]]) for n in rig.DORT}
    for a, x in (('l', 1), ('r', -1)):
        u, l, b, f = [f'front_leg_{q}_{a}' for q in ('upper', 'lower', 'ankle', 'foot')]; v = J[l] - J[u]; J[l] = J[u] + v * (1 - .055 / abs(v[2])); J[b] = J[b] + [0, -.012, .035]; J[f] = J[f] + [0, -.006, .006]
        J['ear_1_' + a] = A3(x * .088, -.985, 1.475)
    J['mouth'] = A3(0, -1.045, 1.225); t = A3(0, .80, 1.095); J['tail_1'] = t
    for i, (aci, boy) in enumerate(((-48, .17), (-64, .19), (-71, .17), (-74, .17))): t = t + boy * A3(0, math.cos(math.radians(aci)), math.sin(math.radians(aci))); J[f'tail_{i + 2}' if i < 3 else 'uc'] = t
    return J
# ---------------------------------------------------------------- yontu ----
KURT = dict(ad='kurt', gen=1.0, kalin=1.0, kafa=1.0, yaka=1.0, govde=1.0)
BUYUK = dict(ad='buyukkurt', centik=True, kulak=1.32, gen=1.15, kalin=1.14, kafa=1.06, yaka=1.14, govde=1.05)
EGIM = 12.0  # burun kaç derece aşağı bakar
class Yontma:
    def __init__(s, p):
        s.p = p; s.J = iskelet(p); s.O = A3(0, -1.045, 1.415); a = math.radians(EGIM); s.F, s.U = A3(0, -math.cos(a), -math.sin(a)), A3(0, -math.sin(a), math.cos(a)); s.kk = 1.16 * p['kafa']; s.J['mouth'] = s.kd(0, .005, -.055)
        for a, x in (('l', 1), ('r', -1)): s.J['ear_1_' + a] = s.kd(x * .070, -.045, .070)
    def kd(s, x, f, u): """baş uzayından dünyaya"""; return s.O + (A3(x, 0, 0) + s.F * f + s.U * u) * s.kk
    def kl(s, P): """dünyadan baş uzayına (x, ileri, yukarı)"""; q = (P - s.O) / s.kk; return np.stack([q[:, 0], q @ s.F, q @ s.U], 1)
    # --- gövde + boyun + bacak: hepsi |x| ile simetrik ---
    def govde(s, P):
        p, w = s.p, s.p['gen']; P = P * [1, 1, 1]; P[:, 0] = np.abs(P[:, 0]); T = [(.90, .99, 1.07, .045), (.84, .93, 1.12, .105), (.72, .87, 1.17, .148), (.55, .82, 1.185, .160), (.35, .765, 1.18, .156), (.12, .70, 1.175, .170), (-.12, .64, 1.195, .186), (-.32, .605, 1.235, .190), (-.48, .615, 1.255, .178), (-.60, .68, 1.24, .148), (-.68, .78, 1.19, .100), (-.72, .88, 1.10, .045)]; h = p['govde']
        t = istasyon(P, [(y, .92 + (a - .92) * h, .92 + (u - .92) * h, e * w) for y, a, u, e in T]); y = p['yaka']; b = zinc(P, [(0, -.36, 1.03), (0, -.54, 1.10), (0, -.70, 1.195), (0, -.86, 1.30), (0, -.985, 1.375)], [.236 * y, .234 * y, .216 * y, .190 * y, [.140 * y][0]], 0, 1.04); return smin(t, b, .10)
    def onbacak(s, P):
        J, k = s.J, s.p['kalin']; P = P * [1, 1, 1]; P[:, 0] = np.abs(P[:, 0]); u, l, b, f = [J[f'front_leg_{q}_l'] for q in ('upper', 'lower', 'ankle', 'foot')]; L = lambda a, b, t: a + (b - a) * t
        d = smin(elp(P, (.118 * s.p['gen'], -.36, 1.00), (.078 * k, .13, .20), don(-32)), elp(P, (.140 * s.p['gen'], -.470, .83), (.074 * k, .115, .17), don(12)), .08); d = smin(d, elp(P, l + [0, .030, .030], (.046 * k, .058, .070)), .06)
        d = smin(d, zinc(P, [L(u, l, .6), l, L(l, b, .35), L(l, b, .75), b], np.array([.080, .062, .055, .044, .043]) * k, 0, .92), .04); d = smin(d, elp(P, b + [0, -.004, 0], A3(.047, .047, .050) * k), .03); d = smin(d, kap(P, b, f + [0, .01, .012], .040 * k, .044 * k), .03); return smin(d, s.pati(P, A3(f[0], f[1] - .012, 0), k), .025)
    def arkabacak(s, P):
        J, k = s.J, s.p['kalin']; P = P * [1, 1, 1]; P[:, 0] = np.abs(P[:, 0]); H, K, A, F, T = [J[f'back_leg_{q}_l'] for q in ('upper', 'lower', 'ankle', 'foot', 'toe')]; w = s.p['gen']
        d = smin(elp(P, (.128 * w, .625, .885), (.082 * k, .160, .215), don(-14)), elp(P, (.092 * w, .745, 1.0), (.080 * k, .105, .140)), .08); d = smin(d, elp(P, K + [-.01, .03, .03], (.066 * k, .095, .105)), .07); d = smin(d, zinc(P, [K, K + (A - K) * .35, K + (A - K) * .72, A], np.array([.082, .064, .044, .040]) * k, 0, .84), .05)
        d = smin(d, kap(P, K + (A - K) * .30 + [0, .055, .02], A + [0, .030, .045], .040 * k, .020 * k), .04); d = smin(d, elp(P, A + [0, .026, .020], A3(.030, .036, .046) * k), .03); d = smin(d, kap(P, A, F, .038 * k, .040 * k, .92), .03); return smin(d, s.pati(P, A3(T[0], T[1] + .010, 0), k), .025)
    def pati(s, P, c, k):
        """dört parmaklı iri pati; c: parmak kökünün yerdeki izdüşümü"""
        d = elp(P, c + [0, .015, .046], A3(.056, .066, .044) * k)
        for x, y in ((-.042, -.038), (-.0145, -.062), (.0145, -.062), (.042, -.038)): d = smin(d, elp(P, c + A3(x, y, .034) * k, A3(.0185, .038, .031) * k), .010)
        return np.maximum(d, -P[:, 2])
    def kuyruk(s, P):
        J = s.J; pts = [J['hips'] + [0, .06, .0], J['tail_1'], J['tail_2'], J['tail_3'], J['tail_4'], J['uc']]; return zinc(P, pts, [.060, .058, .076, .084, .068, .012], 0, .95)
    def kafatasi(s, P):
        L = s.kl(P); L[:, 0] = np.abs(L[:, 0]); E = lambda c, r, R=None: elp(L, c, r, R); d = smin(E((0, -.01, .0), (.098, .125, .096)), E((0, -.10, .012), (.055, .075, .068)), .04); d = smin(d, E((.036, .092, .046), (.044, .066, .034), don(0, 0, 10)), .035); d = smin(d, E((.070, .060, -.018), (.036, .090, .040), don(0, 0, 12)), .035); d = smin(d, E((.068, -.005, -.055), (.046, .090, .066)), .05)
        M = [(.02, -.098, .062, .082), (.09, -.098, .052, .074), (.150, -.096, .030, .063), (.205, -.095, .016, .056), (.265, -.093, .009, .053), (.315, -.090, .006, .050), (.350, -.082, .000, .041), (.374, -.064, -.014, .020)]; d = smin(d, istasyon(L, M, 2.7), .030); d = smin(d, E((.030, .290, -.066), (.027, .064, .030)), .018)
        cuk = E((.064, .137, .026), (.020, .032, .017), don(0, 0, 24)); d = np.maximum(d, -cuk + .0) if False else -smin(-d, cuk, .020); return d * s.kk
    def cene(s, P):
        """kapalı ağız duruşunda alt çene"""
        L = s.kl(P); M = [(-.05, -.140, -.050, .050), (.05, -.146, -.070, .056), (.13, -.140, -.076, .048), (.21, -.132, -.076, .041), (.28, -.126, -.074, .036), (.322, -.118, -.076, .027), (.340, -.104, -.084, .010)]; return istasyon(L, M, 2.4) * s.kk
    def kulak_v(s, S): return [0, .36, .52, .64, .76, 1] if s.p.get('centik') and S > 0 else [0, .42, .78, 1]
    def kulak(s, S, nu=9, nv=10, vs=None):
        """kepçe kulak; S = 1 sol, -1 sağ. centik ayarı: sol kulağın dış kenarında V biçimli eski yırtık"""
        k = s.kk * s.p.get('kulak', 1.10); c = s.J['ear_1_' + ('l' if S > 0 else 'r')]; yuk = birim(s.U * 1.0 + A3(S * .30, 0, 0) - s.F * .10); yan = birim(A3(S * 1.0, 0, 0) - s.F * .28 * 1); yan = birim(yan - yuk * (yan @ yuk)); on = np.cross(yan, yuk) * (1 if S > 0 else -1); on = on if on @ s.F > 0 else -on; V = []
        for j in range(nv):
            v = j / (nv - 1) if vs is None else vs[j]; ck = 1 - .86 * max(0, 1 - abs(v - .64) / .115) if s.p.get('centik') and S > 0 else 1
            for i in range(nu): u = i / (nu - 1) * 2 - 1; w = .056 * (1 - v) ** .62 * (1 + .30 * v) + .0006; u = u * ck if u > 0 else u; V.append(c + (yuk * (.146 * v - .014) + yan * (u * w + .006 * v) - on * ((1 - u * u) * (.034 * (1 - .75 * v)) - .012 - .010 * v * v)) * k)
        return np.array(V), [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)], on
# ---------------------------------------------------------------- kürk ----
def yuzey_ornek(V, F, adet, olasi, tohum, esit=0):
    """üçgenlenmiş yüzeyden nokta + normal; esit > 0: aralıklı seç (adet*esit adaydan en uzakları)"""
    R = np.random.default_rng(tohum); T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]) if F.shape[1] == 4 else F; a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; n = np.cross(b - a, c - a); ar = np.linalg.norm(n, axis=1); w = ar * np.clip(olasi((a + b + c) / 3), 0, None); m = adet * max(1, esit); i = R.choice(len(T), m, p=w / w.sum()); u, v = R.random((2, m)); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]
    vn = np.zeros_like(V); [np.add.at(vn, T[:, k], n) for k in range(3)]; vn = birim(vn); P = a[i] + (b[i] - a[i]) * u[:, None] + (c[i] - a[i]) * v[:, None]; N = birim(vn[T[i, 0]] * (1 - u - v)[:, None] + vn[T[i, 1]] * u[:, None] + vn[T[i, 2]] * v[:, None])
    if esit > 1: # en uzak nokta seçimi, yoğunluğa göre ölçekli
        d = np.full(m, 1e9); sec = [0]; k = olasi(P) ** .5
        for _ in range(adet - 1): d = np.minimum(d, ((P - P[sec[-1]]) ** 2).sum(1)); sec.append(int(np.argmax(d * k ** 2)))
        P, N = P[sec], N[sec]
    return P, N
class Tutam:
    """tutam takımı: aynı tanımdan hem ayrıntılı (pişirilecek) hem az üçgenli (oyunda çizilecek) ağ çıkar"""
    def __init__(s, P, N, D, boy, en, kalk=.30, kal=.40, egri=0.0, tohum=1):
        n = len(P); f = lambda q: np.broadcast_to(np.asarray(q, float), (n,)).copy(); s.P, s.N = P, birim(N); D = D - s.N * (D * s.N).sum(1, keepdims=True); s.D = birim(D); s.W = np.cross(s.D, s.N); s.boy, s.en, s.kalk, s.kal, s.egri = f(boy), f(en), f(kalk), f(kal), f(egri); s.R = np.random.default_rng(tohum); s.n = n
    def orta(s, t, i=None):
        """t (n ya da sayı) noktasındaki orta çizgi"""
        i = slice(None) if i is None else i; t = np.broadcast_to(np.asarray(t, float), s.boy[i].shape); l = s.boy[i]; return s.P[i] - s.N[i] * .006 + s.D[i] * (l * t)[:, None] + s.N[i] * (l * s.kalk[i] * (t * 1.25 - .62 * t * t))[:, None] + s.W[i] * (l * s.egri[i] * t * t)[:, None]
    @staticmethod
    def kesit(t, uc, kok=.70): return (kok + (1 - kok) * np.sin(np.minimum(1, t / .22) * np.pi / 2)) * (1 - np.maximum(0, (t - .16) / .84) ** 1.30 * (1 - uc))
    def ayrinti(s, seg=6, kenar=6, tel=1, uc=.05, dagil=.9):
        """tel > 1: her tutam birkaç ince telden örülür. Dönen: V, F, t (0 dip 1 uç), no (hangi tutam), ton (tel başına -1..1)"""
        n, m = s.n, tel; i = np.repeat(np.arange(n), m); R = s.R; q = (np.tile(np.arange(m), n) - (m - 1) / 2) / max(1, (m - 1) / 2) if m > 1 else np.zeros(n); l = R.uniform(.72, 1.0, n * m) if m > 1 else np.ones(n); l[np.arange(n) * m + m // 2] = 1.0; e = s.en[i] * (1.0 if m == 1 else 1.55 / m); o0, o1 = q * s.en[i] * .74, (q * .22 + R.normal(size=n * m) * .10) * s.en[i] * dagil if m > 1 else q * 0; yuk = (1 - q * q) * s.en[i] * s.kal[i] * .55 if m > 1 else q * 0; VV = []; ts = np.linspace(0, 1, seg)
        for t in ts:
            c = s.orta(t * l, i) + s.W[i] * (o0 * (1 - t ** 1.5) + o1 * t ** 1.5)[:, None] + s.N[i] * (yuk * (1 - t))[:, None]; r = e * s.kesit(t, uc)
            for k in range(kenar): a = k / kenar * 2 * math.pi; VV.append(c + s.W[i] * (r * math.cos(a))[:, None] + s.N[i] * (r * s.kal[i] * (1.5 if m > 1 else 1) * math.sin(a))[:, None])
        V = np.stack(VV, 1); N_ = n * m; V = V.reshape(-1, 3); b = np.arange(N_)[:, None] * seg * kenar; F = np.concatenate([b + [[j * kenar + k, j * kenar + (k + 1) % kenar, (j + 1) * kenar + (k + 1) % kenar, (j + 1) * kenar + k]] for j in range(seg - 1) for k in range(kenar)]); F = F[:, ::-1]; s.golge = np.tile(.80 + .24 * np.clip(np.sin(np.arange(kenar) / kenar * 2 * math.pi), -.4, 1), N_ * seg)[:, None]; return V, F, np.tile(np.repeat(ts, kenar), N_), np.repeat(i, seg * kenar), np.repeat(R.uniform(-1, 1, N_), seg * kenar)
    def sade(s, sec=None, kapali=False, ara=.42, sis=1.10, ortak=0):
        """az üçgenli: halkalar + uç. ara: ara halka yeri (sayı, liste ya da None). kapali: alt yüz de var. Dönen: V, F, uv (yüz köşesi başına, metre), kök"""
        i = np.arange(s.n) if sec is None else np.asarray(sec); n = len(i); hal = [0.0] + ([] if ara is None else list(np.atleast_1d(ara))); VV = []
        for t in hal: r = s.en[i] * s.kesit(t if t else .16, .05) * sis; c = s.orta(t, i) - s.N[i] * (r * s.kal[i] * .35)[:, None]; VV += [c - s.W[i] * r[:, None], c + s.N[i] * (r * s.kal[i] * 1.75)[:, None], c + s.W[i] * r[:, None]]
        VV.append(s.orta(1.0, i)); V = np.stack(VV, 1).reshape(-1, 3); m = len(VV); b = np.arange(n) * m; F, U = [], []; K = [(0, 1), (1, 2)] + ([(2, 0)] if kapali else []); w = s.en[i] * 1.25; l = s.boy[i]; kay = np.zeros(n)
        if ortak: w, l = np.full(n, w.mean()), np.full(n, l.mean())  # hepsi aynı boy şeride açılır
        for h in range(len(hal)):
            v0 = hal[h] * l
            for q, (k0, k1) in enumerate(K):
                x0, x1 = kay + q * w, kay + (q + 1) * w
                if h + 1 < len(hal): v1 = hal[h + 1] * l; F += [np.stack([b + h * 3 + k0, b + h * 3 + k1, b + h * 3 + 3 + k1], 1), np.stack([b + h * 3 + k0, b + h * 3 + 3 + k1, b + h * 3 + 3 + k0], 1)]; U += [np.stack([x0, v0, x1, v0, x1, v1], 1), np.stack([x0, v0, x1, v1, x0, v1], 1)]
                else: F.append(np.stack([b + h * 3 + k0, b + h * 3 + k1, b + m - 1], 1)); U.append(np.stack([x0, v0, x1, v0, (x0 + x1) / 2, l], 1))
        return V, np.concatenate(F), np.concatenate(U).reshape(-1, 2), np.repeat(s.P[i], m, 0)
def aynala(o, ad):
    """x = 0 düzlemine göre ayna kopya (yüz sırası aynı, dönüş yönü ters)"""
    me = o.data; return ag_kur(ad, yaz_ag(o) * [-1, 1, 1], np.array([list(p.vertices)[::-1] for p in me.polygons]))
def ag_kur(ad, V, F, renk=None, uv=None, kok=None, renk2=None):
    """numpy ağından hızlı nesne. renk: köşe başına sRGB 0..1. uv: yüz köşesi başına (metre)"""
    F = np.asarray(F); me = bpy.data.meshes.new(ad); k = F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, 'f').ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype('i')); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype='i')); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.update(calc_edges=True); me.validate()
    if renk is not None: c = np.clip(renk, 0, 1); c = np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); a = me.attributes.new('renk', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([c, np.ones((len(c), 1))], 1).astype('f').ravel())
    if uv is not None: l = me.uv_layers.new(name='elle'); l.data.foreach_set('uv', np.asarray(uv, 'f').ravel())
    if kok is not None: a = me.attributes.new('kok', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.asarray(kok, 'f').ravel())
    o = bpy.data.objects.new(ad, me); bpy.context.collection.objects.link(o); return o
import warnings; warnings.filterwarnings('ignore', category=DeprecationWarning)
def rmal(ad, puruz=.75, kabart=0.0, olcek=120, metal=0.0, isima=0.0, gurultu=0.0):
    """rengini köşelerdeki 'renk' niteliğinden alan malzeme"""
    m = bpy.data.materials.new(ad); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links.new; b = N['Principled BSDF']; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'renk'; b.inputs['Roughness'].default_value = puruz; b.inputs['Metallic'].default_value = metal; son = a.outputs['Color']
    if gurultu: no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = olcek; no.inputs['Detail'].default_value = 4; tc = N.new('ShaderNodeTexCoord'); L(tc.outputs['Object'], no.inputs['Vector']); r = N.new('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .3; r.inputs['From Max'].default_value = .7; r.inputs['To Min'].default_value = 1 - gurultu; r.inputs['To Max'].default_value = 1 + gurultu; L(no.outputs[0], r.inputs['Value']); x = N.new('ShaderNodeVectorMath'); x.operation = 'SCALE'; L(son, x.inputs[0]); L(r.outputs[0], x.inputs['Scale']); son = x.outputs[0]
    L(son, b.inputs['Base Color'])
    if kabart: no = N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = olcek; tc = N.new('ShaderNodeTexCoord'); L(tc.outputs['Object'], no.inputs['Vector']); bp = N.new('ShaderNodeBump'); bp.inputs['Distance'].default_value = kabart; L(no.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    if isima: L(son, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = isima
    return m
hexr = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def kar(a, b, t): t = np.asarray(t, float)[..., None]; return a * (1 - t) + b * t
# ---------------------------------------------------------------- renk ve kürk alanları ----
RENK_KURT = dict(sirt='#262f3a', sirt2='#1d252e', yan='#4f5c69', karin='#b4c0c9', yaka='#dce7ee', bacak='#6b7986', bacak2='#a3b0bb', pati='#4d5863', kuyruk='#475462', kuyruk2='#232b34', yuz='#4a5764', yanak='#dce7ee', burunust='#606d7a', kulak='#2c3540', kulakic='#8d8791', goz='#43d9f2', burun='#1b2028', pence='#3a3f46')
RENK_BUYUK = dict(sirt='#28343f', sirt2='#1f2933', yan='#37475a', karin='#7f91a2', yaka='#6f8294', bacak='#37475a', bacak2='#55677a', pati='#2e3843', kuyruk='#37475a', kuyruk2='#dbe5ed', yuz='#3b4b5f', yanak='#93a5b5', burunust='#43546a', kulak='#2f3d50', kulakic='#8b8894', goz='#43d9f2', run='#1fb6dc', burun='#1b2028', pence='#cfc3a6', yele='#e6eff6')
class Kurt(Yontma):
    def __init__(s, p, renk): super().__init__(p); s.c = {k: hexr(v) for k, v in renk.items()}; s.buyuk = p['ad'] == 'buyukkurt'; s.alt = PchipInterpolator(*zip(*[(-.72, .80), (-.60, .66), (-.32, .58), (.12, .68), (.35, .745), (.55, .80), (.90, .99)])); s.ust = PchipInterpolator(*zip(*[(-.72, 1.32), (-.48, 1.27), (-.32, 1.24), (.12, 1.18), (.55, 1.19), (.90, 1.07)]))
    def alan(s, P):
        """bölge maskeleri: h sırt-karın (1 üst), boyun, on (göğüs önü), obacak, abacak"""
        x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; h = np.clip((z - s.alt(np.clip(y, -.72, .9))) / (s.ust(np.clip(y, -.72, .9)) - s.alt(np.clip(y, -.72, .9))), 0, 1); a, b = A3(0, -.36, 1.03), A3(0, -.985, 1.375); u = (b - a) / np.linalg.norm(b - a); q = P - a; d = q @ A3(0, -u[2] * -1, u[1] * -1); hb = np.clip(.5 + .5 * d / (.21 * s.p['yaka']), 0, 1); bo = ss(.02, .22, q @ u); h = h * (1 - bo) + hb * bo
        ob = ss(.66, .52, z) * (y < .1); ab = ss(.80, .60, z) * (y > .1); return dict(h=h, boyun=bo, on=ss(-.50, -.62, y) * ss(1.12, .98, z), ob=ob, ab=ab, omuz=ss(-.62, -.5, y) * ss(-.12, -.28, y) * ss(.05, .12, x), but=ss(.40, .55, y) * ss(.04, .10, x))
    def renk_govde(s, P):
        c = s.c; a = s.alan(P); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; h = np.maximum(a['h'], .46 * ss(.36, .50, y) * ss(.07, .11, x)); C = kar(kar(c['karin'][None], c['yan'], ss(.16, .42, h)), c['sirt'], ss(.52, .74, h)); C = kar(C, c['sirt2'][None], ss(.86, .97, h) * .75)
        if s.buyuk: Y = kar(kar(c['yaka'][None], c['yan'], ss(.22, .5, h)), c['sirt'], ss(.66, .85, h))
        else: Y = kar(c['yaka'][None], c['sirt'], ss(.70, .84, h + .05 * np.sin(y * 34 + 2 * np.sin(z * 21))))
        C = kar(C, Y, a['boyun'])
        if s.buyuk: ye = ss(.155, .085, x + .012 * np.sin(y * 40)) * ss(.70, .80, h) * ss(.16, .02, y) * ss(-1.12, -1.0, y); C = kar(C, hexr('#a9b9c8')[None], ye)
        C = kar(C, c['yaka'][None], a['on'] * .92); bz = kar(c['bacak'][None], c['bacak2'], ss(.10, .0, x - .135) * .85); bz = kar(bz, c['pati'][None], ss(.16, .05, z)); C = kar(C, bz, np.maximum(a['ob'], a['ab'])); return kar(C, hexr('#23282f')[None], ss(.012, .004, z))  # taban yastığı koyu
    def yon_govde(s, P):
        a = s.alan(P); h = a['h'][:, None]; y, z = P[:, 1], P[:, 2]; sx = np.sign(P[:, 0]); n = len(P); T = lambda *v: np.tile(np.array(v, float), (n, 1)); D = T(0, 1, -.22) * h + T(0, .75, -.75) * (1 - h); D = D * (1 - a['boyun'][:, None]) + (T(0, .90, -.42) * h + T(0, .55, -.85) * (1 - h)) * a['boyun'][:, None]; D = D * (1 - a['on'][:, None]) + T(0, .22, -1) * a['on'][:, None]; o = np.maximum(a['ob'], a['omuz'] * ss(1.02, .80, z))[:, None]; D = D * (1 - o) + T(0, .26, -1) * o; D = D * (1 - a['ab'][:, None]) + T(0, .40, -1) * a['ab'][:, None]; b = (a['but'] * ss(1.1, .9, z) * (1 - a['ab']))[:, None]; D = D * (1 - b) + T(0, .62, -.9) * b; D[:, 0] += sx * .10 * (1 - a['boyun']); return D
    def boy_govde(s, P):
        """tutam boyu (m)"""
        a = s.alan(P); z = P[:, 2]; b = .098 + .045 * a['boyun'] + .035 * a['on'] - .012 * ss(.4, .1, a['h']); l = np.maximum(a['ob'], a['ab']); return b * (1 - l) + (.030 + .035 * ss(.10, .55, z)) * l
    # baş
    def renk_kafa(s, P):
        c = s.c; L = s.kl(P); x, f, u = np.abs(L[:, 0]), L[:, 1], L[:, 2]; C = np.tile(c['yuz'], (len(P), 1)); C = kar(C, c['burunust'][None], ss(.12, .22, f) * ss(-.03, .01, u)); alt = ss(.012, -.028, u - .02 * ss(.2, .1, f)); C = kar(C, c['yanak'][None], np.maximum(ss(.10, .17, f) * ss(-.012, -.040, u), (.55 if s.buyuk else 1) * ss(.13, .03, f) * alt * ss(.03, .055, x + .02 * ss(0, -.05, u)))); kas = np.exp(-(((x - .045) / .020) ** 2 + ((f - .125) / .035) ** 2 + ((u - .072) / .020) ** 2)); C = kar(C, c['yanak'][None], kas * (.55 if not s.buyuk else .35)); C = kar(C, (c['sirt2'] * .8)[None], np.exp(-(x / .012) ** 2) * ss(.02, .08, f) * ss(.30, .20, f) * .55)
        g_ = np.exp(-(((x - .0635) / .024) ** 2 + ((f - .137) / .034) ** 2 + ((u - .027) / .018) ** 2) ** 1.5); C = kar(C, hexr('#14181f')[None], np.clip(g_ * 1.25, 0, 1)); C = kar(C, hexr('#22272f')[None], ss(.335, .36, f) * ss(-.055, -.030, u))
        if s.buyuk: C = kar(C, hexr('#a9b9c8')[None], ss(-.055, -.095, f) * ss(.075, .045, x) * ss(-.02, .02, u))
        if s.buyuk: X = L[:, 0] + .052 - (u - .055) * .55; C = kar(C, hexr('#d8c6c2')[None], np.exp(-(X / .0055) ** 2) * ss(.030, .040, u) * ss(.110, .095, u) * ss(.04, .07, f) * .95)
        return C
    def yon_kafa(s, P):
        L = s.kl(P); x, f, u = L.T; sx = np.sign(x); g_ = ss(.16, .02, f); D = np.stack([sx * (.25 + .5 * g_ * ss(.02, -.05, u)), -np.ones(len(x)), .05 - .75 * g_ * ss(.03, -.06, u)], 1); return D[:, :1] * A3(1, 0, 0) + D[:, 1:2] * s.F + D[:, 2:] * s.U
# ---------------------------------------------------------------- LOD'lu karakter ----
class Yontu(Karakter):
    """Karakter + üç ek: tutamların kendi LOD'u (seyreltilir, bozulmaz), ağırlık tutamın kökünden okunur, dosya gerçek boya ölçeklenir"""
    def tutam(s, ad, T, malz, renk, bag='oto', onem=.7, kafes=.012, kapali=False, seg=6, kenar=6, tel=3, lod=(.5, .2), dip=.62, uc=1.1, oynak=.06, ust=None, ara=.42, sis=1.10, ortak=0):
        """T: Tutam. renk(P) -> kök rengi. lod: LOD1 ve LOD2'de kalan tutam payı (0 = hiç). Tutam sırası önem sırasıdır."""
        v, f, t, no, ton = T.ayrinti(seg, kenar, tel); c = renk(T.P)[no]; z = np.random.default_rng(5).normal(size=T.n) * oynak; c = c * (1 + z[no] + ton * oynak * 1.6)[:, None]; c = c * (dip + (uc - dip) * np.minimum(1, t * 1.25))[:, None]; c = kar(c, ust, ss(.35, 1.0, t)) if ust is not None else c; c = c * (T.golge if tel > 1 else 1) * (1 + ton * oynak)[:, None]; hi = ag_kur(ad, v, f, c); hi.data.materials.append(malz); V, F, U, K = T.sade(None, kapali, ara, sis, ortak); lo = ag_kur(ad + '_d', V, F, uv=U, kok=K); lo.hide_render = True; s.parca(ad, hi, None, bag, onem, low=lo, kafes=kafes, yumusat=0); q = s.p[-1]; tm = None
        if ortak and ortak < T.n: # benzer renktekiler bir temsilcinin şeridini paylaşır
            par = renk(T.P).mean(1) + np.arange(T.n) * 1e-6; sira = np.argsort(par); gr = np.empty(T.n, int); gr[sira] = np.arange(T.n) * ortak // T.n; tm = np.array([(lambda m: m[np.argmax((T.orta(.5, m) @ A3(0, 0, .4)) + (T.N[m] @ A3(0, 0, .5)))])(np.where(gr == k)[0]) for k in range(ortak)])[gr]
        q['tut'] = dict(tem=tm, n=T.n, k=len(V) // T.n, y=3 if kapali else 2, h=1 + (0 if ara is None else len(np.atleast_1d(ara))), lod=lod); return hi
    def esle(s, ad, asil, ters=False):
        """'ad' parçası 'asil' ile aynı ağdır (ters: aynası): dokuda yer kaplamaz, asıl parçanın yerini kullanır"""
        q = {p['name']: p for p in s.p}; q[ad]['es'] = (q[asil], ters)
    def _serit(s, p, f):
        """ortak şeritli parçada UV dizisini (yüz türü, tutam, 3, 2) f ile değiştir"""
        me = p['low'].data; U = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', U); U = f(U.reshape(-1, p['tut']['n'], 3, 2)); me.uv_layers[0].data.foreach_set('uv', U.ravel())
    def _uv(s, margin=.004):
        """ortak şeritlerde yalnız temsilci tutam paketlenir ve pişer; ötekiler pişirmeden sonra onun yerini alır"""
        mod = lambda m: bpy.ops.object.mode_set(mode=m)
        for p in s.p:
            o = p['low']; o.hide_set(False)
            if p.get('es'): o.data.uv_layers[0].data.foreach_set('uv', np.full(len(o.data.loops) * 2, -9.0, 'f')); continue
            if not o.get('elle'): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; mod('EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False); mod('OBJECT')
            me = o.data; me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); V = yaz_ag(o); L = np.array([t.loops[:] for t in me.loop_triangles]); T = np.array([t.vertices[:] for t in me.loop_triangles]); a3 = np.linalg.norm(np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]), axis=1).sum(); e1, e2 = uv[L[:, 1]] - uv[L[:, 0]], uv[L[:, 2]] - uv[L[:, 0]]; a2 = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]).sum(); uv *= math.sqrt(a3 / max(a2, 1e-9)) * p['onem']; me.uv_layers[0].data.foreach_set('uv', uv.ravel())
        bpy.ops.object.select_all(action='DESELECT'); gec = []
        for p in s.p:
            q = p.get('tut')
            if q and q['tem'] is not None: # yalnız temsilcilerden geçici ağ
                me = p['low'].data; V = yaz_ag(p['low']); F = np.empty(len(me.loops), 'i'); me.loops.foreach_get('vertex_index', F); U = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', U); t = np.unique(q['tem']); o = ag_kur('gecici', V, F.reshape(-1, q['n'], 3)[:, t].reshape(-1, 3), uv=U.reshape(-1, q['n'], 3, 2)[:, t].reshape(-1, 2)); o.data.uv_layers[0].name = 'UV'; gec.append((p, t, o)); o.select_set(True)
            elif not p.get('es'): p['low'].select_set(True)
        bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]; mod('EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=margin, shape_method='CONCAVE'); mod('OBJECT')
        for p, t, o in gec:
            U = np.empty(len(o.data.loops) * 2, 'f'); o.data.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, len(t), 3, 2)
            def yer(X, U=U, t=t): X[:] = -9.0; X[:, t] = U; return X
            s._serit(p, yer); bpy.data.objects.remove(o)
    def pisir(s, *a, **k):
        R = super().pisir(*a, **k)
        for p in s.p:
            q = p.get('tut')
            if q and q['tem'] is not None: s._serit(p, lambda U: U[:, q['tem']])
        for p in s.p:
            if p.get('es'):
                a, ters = p['es']; ma, me = a['low'].data, p['low'].data; U = np.empty(len(ma.loops) * 2, 'f'); ma.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 2)
                if ters: b = np.array([q.loop_start for q in ma.polygons]); n = np.array([q.loop_total for q in ma.polygons]); U = np.concatenate([U[i:i + k][::-1] for i, k in zip(b, n)])
                me.uv_layers[0].data.foreach_set('uv', U.ravel())
        return R
    def _tutam_lod(s, p, i):
        q = p['tut']; n = max(0, int(round(q['n'] * q['lod'][i])))
        if n == 0: return None
        me = p['low'].data; V = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', V); V = V.reshape(q['n'], q['k'], 3); K = np.empty(len(me.vertices) * 3, 'f'); me.attributes['kok'].data.foreach_get('vector', K); K = K.reshape(q['n'], q['k'], 3); K4 = K[:, :4]; U = np.empty(len(me.loops) * 2, 'f'); me.uv_layers[0].data.foreach_get('uv', U); U = U.reshape(-1, 3, 2); y, N = q['y'], q['n']; F, W = [], []
        for e in range(y): k0, k1 = [(0, 1), (1, 2), (2, 0)][e]; b = np.arange(n) * 4; F.append(np.stack([b + k0, b + k1, b + 3], 1)); u0 = 2 * y * (q['h'] - 1); d0 = U[e * 2 * N:(e * 2 + 1) * N] if q['h'] > 1 else U[e * N:(e + 1) * N]; d1 = U[(u0 + e) * N:(u0 + e + 1) * N]; W.append(np.stack([d0[:n, 0], d0[:n, 1], d1[:n, 2]], 1))
        g_ = 1.0 + .55 * (1 - q['lod'][i]) * (1 if i == 0 else 1.3); C = V[:n, 0:3].mean(1, keepdims=True); V2 = np.concatenate([C + (V[:n, 0:3] - C) * g_, V[:n, -1:]], 1); o = ag_kur('lod', V2.reshape(-1, 3), np.concatenate(F), kok=K4[:n].reshape(-1, 3)); l = o.data.uv_layers.new(name='UV'); l.data.foreach_set('uv', np.concatenate(W).ravel()); return o
    def _agirlik(s, p, V):
        me = p['low'].data
        if 'kok' in me.attributes and len(me.vertices) == len(V): K = np.empty(len(V) * 3, 'f'); me.attributes['kok'].data.foreach_get('vector', K); q = dict(p); V0 = rig.g(K.reshape(-1, 3)); return p['kokbag'](V, V0) if p.get('kokbag') else super()._agirlik(q, V0)
        return super()._agirlik(p, V)
    def _topla(s, objs, decim=None):
        if not decim: return super()._topla(objs)
        i = 0 if decim > .3 else 1; A, sil = [], []
        for p in objs:
            if p.get('lodsuz', 9) <= i: continue
            if p.get('tut'): o = s._tutam_lod(p, i)
            else:
                r = p['lodoran'][i] if p.get('lodoran') else (decim if ucgen(p['low']) > 40 else 1); o = p['low']
                if r < 1: o = kopya(o, 'lod'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = r; d.use_collapse_triangulate = True; uygula_mod(o)
            if o: A.append(dict(p, low=o)); o is p['low'] or sil.append(o)
        X = super()._topla(A); [bpy.data.objects.remove(o) for o in sil]; return X
    def yaz(s, lods=(1, .42, .15), olcek=1.0, ek=None):
        """olcek: yontu boyundan gerçek boya; konumlar dosyada küçültülür"""
        import json; H = super().yaz(lods, ek); r = lambda a: [round(float(x) * olcek, 5) for x in a]
        for k in H['kemik']: k['j'] = r(k['j'])
        for z in H['zincir']: z['son'] = r(z['son']); z['r'] = round(z['r'] * olcek, 4)
        for l in H['lod']: l['min'] = [x * olcek for x in l['min']]; l['olcek'] *= olcek
        json.dump(H, open(f'{s.out}/{s.name}.json', 'w')); return H
# ---------------------------------------------------------------- ağırlık: iskelet boyunca düzlemlerle ----
def zincir_agirlik(P, J, ad, isk, gec=.32):
    """eklem zinciri boyunca kemik payları; gec: eklemdeki geçiş genişliği (parça oranı). ad: kemik adları, J: eklemler (son eklem dahil, len = len(ad) + 1)"""
    J = np.array(J, float); n = len(ad); d = birim(np.diff(J, axis=0)); nor = [d[0]] + [birim(d[i - 1] + d[i]) for i in range(1, n)] + [d[-1]]; h = np.stack([(P - J[i]) @ nor[i] for i in range(n + 1)], 1); s = np.full(len(P), 0.0)
    for i in range(n): m = (h[:, i] >= 0) if i else np.ones(len(P), bool); s = np.where(m, i + np.clip(h[:, i] / np.maximum(h[:, i] - h[:, i + 1], 1e-6), 0, 1), s)
    A = np.zeros((len(P), len(isk.names)))
    for i in range(n): w = ss(i - gec, i + gec, s) if i else np.ones(len(P)); w = w * ((1 - ss(i + 1 - gec, i + 1 + gec, s)) if i < n - 1 else 1); A[:, isk.id(ad[i])] += w
    return A / np.maximum(A.sum(1, keepdims=True), 1e-9)
def kurt_agirlik(K, isk, P):
    J = K.J; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; sol = P[:, 0] >= 0; S = ['spine_5', 'spine_4', 'spine_3', 'spine_2', 'spine_1', 'hips']
    # omurga: baştan kalçaya. spine_k kemiği kendi ekleminden öne uzanır
    A = zincir_agirlik(P, [J['head'], J['spine_5'], J['spine_4'], J['spine_3'], J['spine_2'], J['spine_1'], J['hips'] + [0, .12, .0]], S, isk)
    hd = ss(-.90, -1.00, y + (z - 1.33) * .45); H = np.zeros_like(A); H[:, isk.id('head')] = 1; A = A * (1 - hd[:, None]) + H * hd[:, None]
    for a, m in (('l', sol), ('r', ~sol)):
        X = [1 if a == 'l' else -1, 1, 1]; f = lambda n: J[n + '_' + a]
        on = zincir_agirlik(P, [f('front_leg_shoulder'), f('front_leg_upper'), f('front_leg_lower'), f('front_leg_ankle'), f('front_leg_foot'), f('front_leg_foot') + [0, -.08, -.01]], [f'front_leg_{q}_{a}' for q in ('shoulder', 'upper', 'lower', 'ankle', 'foot')], isk, .24)
        w = ss(1.10, .74, z) * ss(.02, .10, x) * ss(-.72, -.58, y) * ss(-.10, -.30, y); w = np.where((y < .1) & (z < .62), np.maximum(w, ss(.66, .54, z)), w) * m; A = A * (1 - w[:, None]) + on * w[:, None]
        ar = zincir_agirlik(P, [f('back_leg_upper') + [0, .03, .10], f('back_leg_lower'), f('back_leg_ankle'), f('back_leg_foot'), f('back_leg_toe'), f('back_leg_toe') + [0, -.07, 0]], [f'back_leg_{q}_{a}' for q in ('upper', 'lower', 'ankle', 'foot', 'toe')], isk, .24)
        w = ss(1.08, .82, z) * ss(.0, .07, x) * ss(.30, .52, y); w = np.where((y > .1) & (z < .74), np.maximum(w, ss(.78, .62, z)), w) * m; A = A * (1 - w[:, None]) + ar * w[:, None]
    return A
def kuyruk_agirlik(K, isk, P):
    J = K.J; A = zincir_agirlik(P, [J['tail_1'] - [0, .10, 0], J['tail_1'], J['tail_2'], J['tail_3'], J['tail_4'], J['uc']], ['hips', 'tail_1', 'tail_2', 'tail_3', 'tail_4'], isk, .35); return A
def hiz_duz(A, V, F, n=6):
    """ağırlıkları yüzeyde yumuşat"""
    E = np.concatenate([F[:, [i, (i + 1) % F.shape[1]]] for i in range(F.shape[1])]); say = np.maximum(np.bincount(E.ravel(), minlength=len(V)), 1)[:, None]
    for _ in range(n): S = np.zeros_like(A); np.add.at(S, E[:, 0], A[E[:, 1]]); np.add.at(S, E[:, 1], A[E[:, 0]]); A = A * .4 + S / say * .6
    return A
def ag_ucgen(f, lo, hi, h, tris, sis=0.0, ad='d', duz=1):
    """kapalı yüzeyden az üçgenli ağ: sis kadar şişir, sadeleştir"""
    V, F = yuzey_agi((lambda P: f(P) - sis), lo, hi, h); V = duzelt(V, F, duz); o = ag_kur(ad, V, F); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = tris / (2 * len(F)); d.use_collapse_triangulate = True; uygula_mod(o); o.hide_render = True; return o
# ---------------------------------------------------------------- parçalar ----
CENE_AC = 36.5  # bağlama duruşunda ağız açıktır (tilki iskeleti böyle); klipler kapatır
def y_birlestir(objs, ad):
    from pisir import sec
    for o in objs: uygula_mod(o)
    sec(objs, objs[0]); bpy.ops.object.join(); objs[0].name = ad; return objs[0]
class Kurucu:
    """bir kurdun bütün parçalarını kurar; K.parca sırası önem sırası değildir"""
    def __init__(s, ad, tris):
        s.ad, s.t = ad, tris; p = KURT if ad == 'kurt' else BUYUK; K = s.K = Kurt(p, RENK_KURT if ad == 'kurt' else RENK_BUYUK); s.b = K.buyuk; isk = s.isk = rig.dortayak(1.0, {n: rig.g(v) for n, v in K.J.items() if n in rig.DORT}); isk.oran = lambda: 1.0; s.M = dict(kurk=rmal('kurk', .84), deri=rmal('deri', .45), burun=rmal('burun', .30, .0004, 420), dis=rmal('dis', .30), goz=rmal('goz', .35, isima=.85), kosele=rmal('kosele', .62, .0016, 150, gurultu=.16), run=rmal('run', .60, isima=.60)); s.y = Yontu(ad, isk); s.R = np.random.default_rng(11)
        ids = [isk.id(f'tail_{i}') for i in (1, 2, 3, 4)]; isk.zincir.append(dict(name='kuyruk', ids=ids, son=rig.g(K.J['uc']), stiff=.12, damp=.90, grav=.30, wind=.25, r=.05))
    # --- gövde ---
    def govde(s):
        K, y, b = s.K, s.y, s.b; f = lambda P: smin(smin(K.govde(P), K.onbacak(P), .045), K.arkabacak(P), .05); lo, hi = (-.40, -1.14, -.060), (.40, 1.16, 1.78); V, F = yuzey_agi(f, lo, hi, .014); V = duzelt(V, F, 2); s.V, s.F = V, F; W = hiz_duz(kurt_agirlik(K, s.isk, V), V, F, 8); y.taban = (cKDTree(rig.g(V)), W); s.bvh = None
        am = K.alan(V); o = ag_kur('ten', V, F, K.renk_govde(V) * (.60 + .22 * np.maximum(am['ob'], am['ab']))[:, None]); o.data.materials.append(s.M['kurk']); n = 2500 if b else 2000; R = s.R; ol = lambda P: ss(.045, .075, P[:, 2]) / np.maximum(K.boy_govde(P), .035) ** 1.7 * (1 + 1.3 * K.alan(P)['boyun']); P, N = yuzey_ornek(V, F, n, ol, 5, 3); boy = K.boy_govde(P) * R.uniform(1.10, 1.60, n); D = K.yon_govde(P) + R.normal(size=(n, 3)) * .15; T = Tutam(P, N, D, boy, boy * R.uniform(.145, .185, n), R.uniform(.10, .20, n), .36, R.normal(size=n) * .16, 7); v, ff, t, no, ton = T.ayrinti(5, 5, 3); c = K.renk_govde(P)[no]; z = R.normal(size=n) * .055; bc = np.maximum(*[K.alan(P)[q] for q in ('ob', 'ab')])[no]; c = c * (1 + (z[no] + ton * .06) * (1 - .6 * bc))[:, None] * (1 - (1 - (.58 + .54 * np.minimum(1, t * 1.15))) * (1 - .62 * bc))[:, None] * (T.golge * (1 - .5 * bc)[:, None] + .5 * bc[:, None]); q = ag_kur('kurkler', v, ff, c); q.data.materials.append(s.M['kurk']); low = ag_ucgen(f, lo, hi, .021, s.t['govde'], .013, 'govde_d', 2); y.parca('govde', y_birlestir([o, q], 'govde'), None, 'oto', 1.0, low=low, kafes=.050, yumusat=1)
    # --- kuyruk ---
    def kuyruk(s):
        K, y = s.K, s.y; J = K.J; lo, hi = (-.16, .66, .38), (.16, 1.24, 1.20); f = K.kuyruk; V, F = yuzey_agi(f, lo, hi, .012); V = duzelt(V, F, 1); w = lambda v: kuyruk_agirlik(K, s.isk, rig.bl(v)); s.kw = lambda v, v0: kuyruk_agirlik(K, s.isk, rig.bl(v0)); h = lambda P: np.clip((J['tail_1'][2] - P[:, 2]) / (J['tail_1'][2] - J['uc'][2]), 0, 1); c = K.c
        def renk(P): u = h(P); jz = [J[q][2] for q in ('uc', 'tail_4', 'tail_3', 'tail_2', 'tail_1')]; jy = [J[q][1] for q in ('uc', 'tail_4', 'tail_3', 'tail_2', 'tail_1')]; d = ss(-.05, .05, P[:, 1] - np.interp(P[:, 2], jz, jy)); C = kar(c['karin'][None] * (.82 if not s.b else .62), c['kuyruk'], d); C = kar(C, c['sirt'][None], ss(.45, .0, u) * d); return kar(C, c['kuyruk2'][None], ss(.60, .84, u) if not s.b else ss(.48, .78, u))
        s.kr = renk; yon = lambda P: np.stack([np.zeros(len(P)), np.interp(P[:, 2], [.5, .7, .9, 1.05], [.30, .36, .55, .85]), -np.ones(len(P))], 1); o = ag_kur('kten', V, F, renk(V) * .6); o.data.materials.append(s.M['kurk']); n = 330; R = s.R; P, N = yuzey_ornek(V, F, n, lambda P: np.ones(len(P)), 9, 3); T = Tutam(P, N, yon(P) + R.normal(size=(n, 3)) * .12, R.uniform(.11, .16, n), R.uniform(.017, .024, n), .20, .4, R.normal(size=n) * .15, 8); v, ff, t, no, ton = T.ayrinti(5, 5, 3); cc = renk(P + T.D * .05)[no] * (1 + R.normal(size=n)[no] * .05 + ton * .05)[:, None] * (.62 + .5 * t)[:, None] * T.golge; q = ag_kur('ktuy', v, ff, cc); q.data.materials.append(s.M['kurk'])
        y.parca('kuyruk', y_birlestir([o, q], 'kuyruk'), None, w, .8, low=ag_ucgen(f, lo, hi, .016, s.t['kuyruk'], .010, 'kuyruk_d', 1), kafes=.045, yumusat=0); s.kV, s.kF, s.kyon = V, F, yon
    # --- baş ---
    def bas(s):
        K, y, b = s.K, s.y, s.b; kk = K.kk; m = s.M; O = K.O; lo, hi = O + A3(-.19, -.52, -.24) * kk, O + A3(.19, .24, .20) * kk; V, F = yuzey_agi(K.kafatasi, lo, hi, .0068); V = duzelt(V, F, 1); C = K.renk_kafa(V); L = K.kl(V); ic = ss(-.078, -.088, L[:, 2]) * ss(.040, .032, abs(L[:, 0])) * ss(.0, .05, L[:, 1]) * ss(.352, .335, L[:, 1]); C = kar(C, hexr('#5e2430')[None], ic); o = ag_kur('kafa_h', V, F, C); o.data.materials.append(m['kurk']); s.hV, s.hF = V, F
        R = s.R; n = 760; ol = lambda P: (lambda q: ss(.165, .115, q[:, 1]) * ss(-.13, -.10, q[:, 2]))(K.kl(P)); P, N = yuzey_ornek(V, F, n, ol, 21, 3); q = K.kl(P); goz = np.exp(-(((abs(q[:, 0]) - .0635) / .022) ** 2 + ((q[:, 1] - .137) / .030) ** 2 + ((q[:, 2] - .027) / .020) ** 2)); sec = goz < .42; P, N, q = P[sec], N[sec], q[sec]; n = len(P); boy = (.022 + .060 * ss(.15, -.06, q[:, 1]) + .028 * ss(.0, -.06, q[:, 2]) * ss(.12, .02, q[:, 1])) * R.uniform(.85, 1.25, n) * kk; T = Tutam(P, N, K.yon_kafa(P) + R.normal(size=(n, 3)) * .10, boy, boy * R.uniform(.15, .19, n), .16, .38, R.normal(size=n) * .12, 9); v, ff, t, no, ton = T.ayrinti(5, 5, 3); c = K.renk_kafa(P)[no] * (1 + R.normal(size=n)[no] * .045 + ton * .04)[:, None] * (.70 + .42 * t)[:, None]; h2 = ag_kur('kafa_t', v, ff, c); h2.data.materials.append(m['kurk'])
        y.parca('kafa', y_birlestir([o, h2], 'kafa'), None, 'head', 2.0 if not b else 1.9, low=ag_ucgen(K.kafatasi, lo, hi, .010, s.t['kafa'], .0035, 'kafa_d', 1), kafes=.028, yumusat=0)
        # alt çene: kapalı kur, bağlama duruşunda aç
        J = K.J['mouth']; Q = don(CENE_AC); ac = lambda v: (np.asarray(v) - J) @ Q.T + J; s.ac = ac; V, F = yuzey_agi(K.cene, O + A3(-.10, -.50, -.22) * kk, O + A3(.10, .10, .02) * kk, .0062); C = K.renk_kafa(V); L = K.kl(V); C = kar(C, K.c['yanak'][None], .75); C = kar(C, hexr('#5e2430')[None], ss(-.086, -.079, L[:, 2]) * ss(.036, .028, abs(L[:, 0]))); C = kar(C, hexr('#22272f')[None], ss(-.094, -.088, L[:, 2]) * ss(.022, .032, abs(L[:, 0])) * .8); cn = ag_kur('cene', ac(V), F, C); cn.data.materials.append(m['kurk']); lw = ag_ucgen(K.cene, O + A3(-.10, -.50, -.22) * kk, O + A3(.10, .10, .02) * kk, .009, s.t['cene'], .0015, 'cene_d', 1); g.koy(lw, ac(yaz_ag(lw))); y.parca('cene', cn, None, 'mouth', 1.6, low=lw, kafes=.010, yumusat=0)
        dl = lambda P: (lambda q: smin(elp(q, (0, .20, -.082), (.026, .085, .010)), elp(q, (0, .28, -.078), (.022, .035, .008)), .02) * kk)(K.kl(P)); V, F = yuzey_agi(dl, O + A3(-.05, -.42, -.18) * kk, O + A3(.05, -.02, .0) * kk, .006); o = ag_kur('dil', ac(V), F, np.tile(hexr('#a8505e'), (len(V), 1))); o.data.materials.append(m['deri']); y.parca('dil', o, 26, 'mouth', .8, kafes=.005, yumusat=0); y.p[-1]['lodsuz'] = 0
        # burun
        bn = lambda P: (lambda q: -smin(-elp(q, (0, .366, -.014), (.029, .022, .0215)), elp(np.stack([np.abs(q[:, 0]), q[:, 1], q[:, 2]], 1), (.0145, .390, -.018), (.0075, .012, .0065)), .006) * kk)(K.kl(P)); a, b_ = K.kd(0, .366, -.014) - .05 * kk, K.kd(0, .366, -.014) + .05 * kk; V, F = yuzey_agi(bn, a, b_, .0032); o = ag_kur('burun', V, F, np.tile(K.c['burun'], (len(V), 1))); o.data.materials.append(m['burun']); y.parca('burun', o, 34, 'head', 1.5, kafes=.004, yumusat=0)
        s.goz(); s.kulak(); s.dis()
    def goz(s):
        """badem göz: siyah kenar, parlak halka, koyu bebek"""
        K, y, m = s.K, s.y, s.M; kk = K.kk
        for S in (1, -1):
            c = K.kd(S * .0665, .1375, .0270); n = birim(A3(S * .78, 0, 0) + K.F * .60 + K.U * .10); yan = birim(np.cross(K.U, n)); yan = birim(yan * 1.0 + K.U * (.38 if yan @ K.F < 0 else -.38)); up = np.cross(n, yan); up = up if up @ K.U > 0 else -up
            gen, ust, altk = .0235, .0098, .0128  # yarı en, üst kapak, alt kapak
            def kur(hal, dil): V = [c + n * .0070 * kk]; [V.append(c + (yan * math.cos(a) * r * gen + up * math.sin(a) * r * (altk if math.sin(a) < 0 else ust) * (1 - .22 * math.cos(a) * (1 if math.sin(a) > 0 else -1)) + n * (.0080 * math.sqrt(max(0, 1 - r * r)) - .001)) * kk) for r in np.linspace(0, 1, hal + 1)[1:] for a in np.linspace(0, 2 * math.pi, dil, endpoint=False)]; F = [(0, 1 + i, 1 + (i + 1) % dil) for i in range(dil)]; G = [(1 + (h - 1) * dil + i, 1 + h * dil + i, 1 + h * dil + (i + 1) % dil, 1 + (h - 1) * dil + (i + 1) % dil) for h in range(1, hal) for i in range(dil)]; return np.array(V), F + [q for a, b, c_, d in G for q in ((a, b, c_), (a, c_, d))]
            def cevir(V, F): F = np.array(F); a, b, d = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]; k = (np.cross(b - a, d - a) @ n) < 0; F[k] = F[k][:, ::-1]; return F
            V, F = kur(22, 40); F = cevir(V, F); X = (V - c) / kk; dx, dy = X @ yan, X @ up; ir = np.hypot(dx - .0010, dy - .0005); r = np.concatenate([[0], np.repeat(np.linspace(0, 1, 23)[1:], 40)]); isik = (ir < .0138) & (ir > .0042) & (r < .90); C = np.where(isik[:, None], K.c['goz'] * (.80 + .20 * ss(.004, .012, ir))[:, None], hexr('#0b1016')); o = ag_kur(f'goz{S}', V, F, C); [o.data.materials.append(m[q]) for q in ('deri', 'goz')]; o.data.polygons.foreach_set('material_index', (isik[F].mean(1) > .5).astype('i')); V, F = kur(1, 8); F = cevir(V, F); lw = ag_kur(f'goz{S}_d', V, F); lw.hide_render = True; y.parca(f'goz{S}', o, None, 'head', 2.4 if not s.b else 2.6, low=lw, kafes=.004, yumusat=0)
    def kulak(s):
        K, y, m = s.K, s.y, s.M; kk = K.kk
        for S in (1, -1):
            V, F, on = K.kulak(S, 17, 24); C = np.tile(K.c['kulak'], (len(V), 1)); o = ag_kur(f'kulak{S}', V, F, C); n = birim(np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])); t = .011 * kk; Vb = V - on * t; Vi = V.copy(); FF = np.array(F); fo = FF if (n @ on) > 0 else FF[:, ::-1]; nu, nv = 17, 24; Ci = np.tile(K.c['kulakic'], (len(V), 1)); u = np.tile(np.linspace(-1, 1, nu), nv); vv = np.repeat(np.linspace(0, 1, nv), nu); Ci = kar(Ci * (.72 + .4 * vv)[:, None], K.c['yanak'][None], ss(.70, .92, abs(u)) * .55 * ss(1, .7, vv)); Cb = kar(K.c['kulak'][None], K.c['sirt'], ss(.5, .0, vv)); Cb = kar(Cb, K.c['sirt2'][None], ss(.75, .97, vv) * .6); N0 = len(V); W = np.concatenate([Vi, Vb]); G = [tuple(f) for f in fo] + [tuple(f[::-1] + N0) for f in fo]
            ke = [j * nu for j in range(nv)] + [nv * nu - nu + i for i in range(nu)][1:] + [j * nu + nu - 1 for j in range(nv)][::-1][1:] + [i for i in range(nu)][::-1][1:-1]; kt = []; ke2 = ke + [ke[0]]
            for a, b in zip(ke2[:-1], ke2[1:]): kt.append((a, b, b + N0, a + N0))
            G += kt; bpy.data.objects.remove(o); o = ag_kur(f'kulak{S}', W, np.array(G), np.concatenate([Ci, Cb])); o.data.materials.append(m['kurk']); bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
            # kulak içi tüyleri
            R = s.R; q = 30; vi = R.uniform(.03, .50, q); ui = np.where(R.random(q) < .6, -R.uniform(.55, .92, q), R.uniform(.45, .9, q)); ix = np.clip((vi * (nv - 1)).astype(int), 0, nv - 1) * nu + np.clip(((ui + 1) / 2 * (nu - 1)).astype(int), 0, nu - 1); P = V[ix]; yuk = birim(K.U * 1.0 + A3(S * .30, 0, 0)); ic = np.tile(yuk, (q, 1)) - (ui * S)[:, None] * A3(.55, 0, 0) * (1 if True else 1); T = Tutam(P, np.tile(on, (q, 1)), ic + R.normal(size=(q, 3)) * .15, R.uniform(.040, .065, q) * kk, .0075 * kk, .12, .4, 0, 4); v, ff, tt, no, ton = T.ayrinti(4, 4, 2); h2 = ag_kur('kt', v, ff, np.tile(K.c['yanak'] * .5 + K.c['kulakic'] * .4, (len(v), 1)) * (.62 + .4 * tt)[:, None]); h2.data.materials.append(m['kurk'])
            # az üçgenli: kenarlar ortak, ortası çukur / kabarık
            vs = s.K.kulak_v(S); V, F, on = K.kulak(S, 3, len(vs), vs); m_ = len(vs); a = V.reshape(m_, 3, 3) ; W, G = [], []; yer = {}
            for j in range(m_ - 1): yer[j, 'l'], yer[j, 'f'], yer[j, 'r'], yer[j, 'b'] = [len(W) + i for i in range(4)]; W += [a[j, 0] - on * t * .5, a[j, 1], a[j, 2] - on * t * .5, a[j, 1] - on * t * 1.25]
            u_ = len(W); W.append(a[m_ - 1, 1] - on * t * .5)
            for j in range(m_ - 1):
                for p0, p1 in (('l', 'f'), ('f', 'r'), ('r', 'b'), ('b', 'l')):
                    if j < m_ - 2: G += [(yer[j, p0], yer[j, p1], yer[j + 1, p1]), (yer[j, p0], yer[j + 1, p1], yer[j + 1, p0])]
                    else: G.append((yer[j, p0], yer[j, p1], u_))
            lw = ag_kur(f'kulak{S}_d', np.array(W), np.array(G)); bpy.ops.object.select_all(action='DESELECT'); lw.select_set(True); bpy.context.view_layer.objects.active = lw; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); lw.hide_render = True; y.parca(f'kulak{S}', y_birlestir([o, h2], f'kulak{S}'), None, 'ear_1_' + ('l' if S > 0 else 'r'), 1.3, low=lw, kafes=.012, yumusat=0)
    def dis(s):
        K, y, m = s.K, s.y, s.M; kk = K.kk; ust, alt = [], []
        for S in (1, -1):
            ust += [(S * .030, .318, -.080, .050, .0082), (S * .037, .262, -.086, .020, .0066), (S * .041, .222, -.088, .023, .0072), (S * .046, .180, -.088, .026, .0080)] + ([(S * .012, .342, -.076, .016, .0055), (S * .049, .142, -.088, .022, .0078)] if s.b else [])
            alt += [(S * .0225, .306, -.084, .040, .0075), (S * .0265, .250, -.084, .016, .0060), (S * .031, .206, -.084, .020, .0068)] + ([(S * .008, .318, -.082, .013, .0050), (S * .035, .160, -.084, .020, .0072)] if s.b else [])
        for ad, L, yon, bag in (('disust', ust, -1, 'head'), ('disalt', alt, 1, 'mouth')):
            q = np.array(L); P = np.array([K.kd(a, b, c - yon * .006) for a, b, c in q[:, :3]]); n = len(q); D = np.tile(K.U * yon, (n, 1)) - K.F * .22; N = np.tile(K.F, (n, 1))
            if bag == 'mouth': P = s.ac(P); Q = don(CENE_AC); D, N = D @ Q.T, N @ Q.T
            T = Tutam(P, N, D, q[:, 3] * kk, q[:, 4] * kk, 0.0, 1.0, 0, 3); y.tutam(ad, T, m['dis'], lambda P: np.tile(hexr('#e9e0c8'), (len(P), 1)), bag, 1.0, .004, True, 6, 8, 1, (1, 0) if s.b else (0, 0), .72, 1.06, .02, ara=None, sis=1.0, ortak=3)
    def pence(s):
        K, y = s.K, s.y; J, k = K.J, K.p['kalin']; P, bg = [], []
        for on in (True, False):
            for S, a in ((1, 'l'), (-1, 'r')):
                c = J[('front_leg_foot_' if on else 'back_leg_toe_') + 'l']; c = A3(c[0], c[1] + (-.012 if on else .010), 0)
                for x, y_ in ((-.042, -.038), (-.0145, -.062), (.0145, -.062), (.042, -.038)): P.append(A3(S * (c[0] + x * k), c[1] + (y_ - .030) * k, .030 * k)); bg.append(('front_leg_foot_' if on else 'back_leg_toe_') + a)
        P = np.array(P); n = len(P); u = .040 if not s.b else .062; T = Tutam(P, np.tile(A3(0, -.35, 1), (n, 1)), np.tile(A3(0, -1, -.35), (n, 1)), u, .0085 if not s.b else .0115, -.25, 1.0, 0, 3); ix = [s.isk.id(q) for q in bg]
        def w(V, V0): A = np.zeros((len(V), len(s.isk.names))); d = ((rig.bl(V0)[:, None] - P[None]) ** 2).sum(2).argmin(1); A[np.arange(len(V)), np.array(ix)[d]] = 1; return A
        y.tutam('pence', T, s.M['dis'], lambda P: np.tile(K.c['pence'], (len(P), 1)), 'oto', .9, .004, True, 5, 6, 1, (0, 0), .7, 1.1, .03, ara=None, sis=1.0, ortak=3); y.p[-1]['kokbag'] = w
    # --- siluet tutamları ---
    def bacaksiz(s, P): A = s.kok_agirlik(rig.g(P)); ix = [i for i, n in enumerate(s.isk.names) if '_leg_' in n and 'shoulder' not in n]; return ss(.22, .10, A[:, ix].sum(1))
    def takim(s, ad, kay, adet, olasi, boy, en, kalk, yon, renk, tohum, sira=None, kal=.42, egri=.12, **k):
        V, F = kay; R = np.random.default_rng(tohum); P, N = yuzey_ornek(V, F, adet, olasi, tohum, 14); D = yon(P, N) + R.normal(size=(adet, 3)) * .08; b = R.uniform(*boy, adet) if hasattr(boy, '__len__') else boy(P) * R.uniform(.88, 1.15, adet); e = b * (R.uniform(*en, adet)); i = R.permutation(adet) if sira is None else np.argsort(sira(P)); P, N, D, b, e = P[i], N[i], D[i], b[i], e[i]; s.y.tutam(ad, Tutam(P, N, D, b, e, kalk, kal, R.normal(size=adet) * egri, tohum + 1), s.M['kurk'], renk, **k)
    def tutamlar(s):
        K, b = s.K, s.b; G, H = (s.V, s.F), (s.hV, s.hF); a = K.alan; c = K.c; yg = lambda P, N: K.yon_govde(P); rg = K.renk_govde; kk = K.kk; t = dict(tel=4, seg=6, kenar=5); q = 1.0 if not b else 1.12; on_ = lambda P, N: np.tile(A3(0, .12, -1), (len(P), 1))
        # yanak: başın iki yanında geniş kaş-çene tutamları
        def yy(P, N): L = K.kl(P); sx = np.sign(L[:, :1]); D = np.concatenate([sx * .85, -np.ones((len(P), 1)), -.42 + 1.6 * np.minimum(0, L[:, 2:] + .02)], 1); return D[:, :1] * A3(1, 0, 0) + D[:, 1:2] * K.F + D[:, 2:] * K.U
        s.takim('yanak', H, 12 if not b else 18, lambda P: (lambda L: ss(-.11, -.07, L[:, 1]) * ss(.045, .01, L[:, 1]) * ss(.050, .070, abs(L[:, 0])) * ss(-.125, -.10, L[:, 2]) * ss(-.002, -.03, L[:, 2]))(K.kl(P)), (.130 * kk, .175 * kk), (.19, .23), .30, yy, lambda P: np.tile(c['yanak'] if not b else c['yaka'], (len(P), 1)), 31, bag={'head': .8, 'spine_5': .2}, onem=1.0, lod=(.67, .34), ortak=4, **t)
        s.takim('yakaT', G, 32 if not b else 40, lambda P: (lambda q_: q_['boyun'] ** 2 * ss(.80, .62, q_['h']) * (1 - q_['on']) + .5 * q_['boyun'] * ss(.55, .3, q_['h']))(a(P)) * np.maximum(ss(1.40, 1.36, P[:, 2]), ss(-.92, -.86, P[:, 1])), (.20 * q, .265 * q), (.18, .22), .36, yg, rg, 32, onem=1.0, lod=(.5, .22), ortak=6, **t)
        s.takim('gogusT', G, 8 if not b else 14, lambda P: a(P)['on'] * ss(.12, .06, abs(P[:, 0])) * ss(.66, .74, P[:, 2]), (.20 * q, .26 * q), (.20, .24), .24, on_, lambda P: np.tile(c['yaka'], (len(P), 1)), 33, onem=1.0, lod=(.6, .3), kapali=True, ortak=3, **t)
        if not b: s.takim('sirtT', G, 24, lambda P: ss(.085, .03, abs(P[:, 0])) * ss(.84, .92, a(P)['h']) * ss(.42, .25, P[:, 1]) * ss(-.92, -.85, P[:, 1]) * (1 + 1.4 * ss(.1, -.2, P[:, 1])), lambda P: .135 + .070 * ss(.15, -.35, P[:, 1]), (.15, .19), .30, yg, lambda P: np.tile(c['sirt2'] * 1.12, (len(P), 1)), 34, onem=.9, lod=(.55, .27), ortak=4, **t)
        s.takim('karinT', G, 8 if not b else 14, lambda P: ss(.10, .05, abs(P[:, 0])) * ss(.16, .06, a(P)['h']) * ss(-.42, -.30, P[:, 1]) * ss(.46, .36, P[:, 1]) * s.bacaksiz(P), (.12 * q, .16 * q), (.22, .26), .20, lambda P, N: np.tile(A3(0, .9, -.75), (len(P), 1)), rg, 35, onem=.9, lod=(.5, 0), kapali=True, ortak=3, **t)
        s.takim('butT', G, 14 if not b else 24, lambda P: ss(.62, .74, P[:, 1]) * ss(.62, .72, P[:, 2]) * ss(1.12, 1.0, P[:, 2]) * ss(.05, .08, abs(P[:, 0])), (.14 * q, .19 * q), (.19, .23), .30, lambda P, N: np.tile(A3(0, .50, -.95), (len(P), 1)), lambda P: rg(P) * .72 + (c['karin'] if not b else c['bacak'] * 1.12) * .28, 36, onem=.9, lod=(.5, .15), ortak=4, **t)
        s.takim('dirsekT', G, 6 if not b else 12, lambda P: ss(-.36, -.32, P[:, 1]) * ss(-.22, -.27, P[:, 1]) * ss(.46, .52, P[:, 2]) * ss(.68, .60, P[:, 2]) * ss(.07, .10, abs(P[:, 0])), (.12 * q, .15 * q), (.20, .24), .30, lambda P, N: np.tile(A3(0, .75, -.8), (len(P), 1)), rg, 37, onem=.9, lod=(.5, 0), kapali=True, ortak=2, **t)
        if b: s.takim('omuzT', G, 34, lambda P: (lambda q_: q_['omuz'] * ss(.72, .80, P[:, 2]) * ss(1.2, 1.1, P[:, 2]) + .55 * ss(-.30, -.10, P[:, 1]) * ss(.62, .4, P[:, 1]) * ss(.45, .6, q_['h']) * ss(.93, .85, q_['h']))(a(P)), (.17, .23), (.18, .22), .28, yg, rg, 38, onem=.9, lod=(.45, .15), ortak=5, **t)
        kf = (s.kV, s.kF); s.takim('kuyrukT', kf, 20 if not b else 32, lambda P: ss(.80, .86, P[:, 1]) * ss(1.12, 1.0, P[:, 2]), lambda P: (.16 + .06 * ss(1.0, .7, P[:, 2])) * q, (.18, .22), .34, lambda P, N: s.kyon(P), lambda P: s.kr(P - [0, 0, .06]), 39, sira=lambda P: P[:, 2], onem=1.0, lod=(.55, .3), kapali=True, ust=c['kuyruk2'] if b else None, ortak=6, **t); s.y.p[-1]['kokbag'] = s.kw
    # --- büyük kurdun yelesi: başın tepesinden sırt ortasına gümüş tutamlar ---
    def yele(s):
        K = s.K; J = K.J; f = lambda P: np.minimum(smin(K.govde(P), K.onbacak(P), .045), K.kafatasi(P)); R = np.random.default_rng(77); a0, b0 = A3(0, -.36, 1.03), A3(0, -1.0, 1.385); P, D, B, E, KA, si = [], [], [], [], [], []; sat = 15; ys = np.linspace(0, 1, sat); st = []
        def orta(u): # satırın eksen noktası ve yukarı yönü
            y = -1.000 + 1.15 * u; z = np.interp(y, [-1.05, -.36, .2], [1.40, 1.02, 1.0]); yuk = birim(A3(0, np.interp(y, [-1.05, -.8, -.36, .2], [.12, .42, .20, .0]), 1)); return A3(0, y, z), yuk
        for i, u in enumerate(ys):
            c, yuk = orta(np.clip(u + R.normal() * .012, 0, 1)); n = (6 if i % 2 else 5) if 0 < i < sat - 1 else 3
            for j in range(n): q = (j - (n - 1) / 2) / ((n - 1) / 2); th = q * (66 if i < 11 else 52) + R.normal() * 5; d = birim(A3(math.sin(math.radians(th)), 0, 0) + yuk * math.cos(math.radians(th))); st.append((i, u, q, c, d))
        C = np.array([x[3] for x in st]); Dd = np.array([x[4] for x in st]); lo, hi = np.zeros(len(st)), np.full(len(st), .55)
        for _ in range(16): mi = (lo + hi) / 2; ic = f(C + Dd * mi[:, None]) < 0; lo = np.where(ic, mi, lo); hi = np.where(ic, hi, mi)
        P = C + Dd * (lo - .004)[:, None]; e = 2e-3; N = birim(np.stack([f(P + np.eye(3)[k] * e) - f(P - np.eye(3)[k] * e) for k in range(3)], 1)); u = np.array([x[1] for x in st]); q = np.array([x[2] for x in st]); n = len(st)
        D = np.stack([q * .50 + R.normal(size=n) * .13, np.interp(u, [0, .3, .6, 1], [1.0, .85, .95, 1.0]), np.interp(u, [0, .3, .6, 1], [-.05, -.38, -.30, -.12]) - .30 * np.abs(q)], 1); boy = np.interp(u, [0, .12, .35, .7, 1], [.20, .34, .48, .46, .32]) * (1 - .10 * np.abs(q)) * R.uniform(.78, 1.14, n); en = .036 * R.uniform(.85, 1.2, n) + boy * .018; kalk = np.interp(u, [0, .15, .5, 1], [.22, .46, .50, .34]) * (1 - .30 * np.abs(q)); sira = np.argsort([abs(a) * 1.2 + (i % 2) * .8 + R.random() * .3 for (i, _, a, _, _) in st]); P, N, D, boy, en, kalk, u, q = [w[sira] for w in (P, N, D, boy, en, kalk, u, q)]
        T = Tutam(P, N, D, boy, en, kalk, .50, R.normal(size=n) * .14 + q * .08, 78); s.yeleT = T
        # zincirler: orta çizgide dört nokta
        isk = s.isk; s.yz = []
        for ad, uu, eb in (('yele0', .10, 'head'), ('yele1', .32, 'spine_5'), ('yele2', .56, 'spine_3'), ('yele3', .82, 'spine_2')):
            i = int(np.argmin(np.abs(u - uu) + np.abs(q) * .5)); pts = [T.orta(t, np.array([i]))[0] for t in (.04, .50, 1.0)]; isk.zincir_ekle(ad, eb, [rig.g(p) for p in pts], stiff=.085, damp=.89, grav=.30, wind=.55, yaricap=.03); s.yz.append((uu, ad))
        uk = np.array([z[0] for z in s.yz]); tr = cKDTree(P)
        def w(V, V0):
            v0 = rig.bl(V0); i = tr.query(v0)[1]; t = np.clip(np.linalg.norm(rig.bl(V) - v0, axis=1) / boy[i], 0, 1); A = s.kok_agirlik(V0); w1, w2 = ss(.08, .45, t) * (1 - ss(.45, .85, t)), ss(.45, .85, t); d = np.abs(u[i][:, None] - uk[None]); o = np.argsort(d, 1)[:, :2]; d2 = np.take_along_axis(d, o, 1); p1 = d2[:, 1] / np.maximum(d2.sum(1), 1e-6); A = A * (1 - w1 - w2)[:, None]; B_ = np.arange(len(V))
            for k, pay in ((0, p1), (1, 1 - p1)):
                for h, ww in ((0, w1), (1, w2)): ix = np.array([isk.id(z[1] + str(h)) for z in s.yz])[o[:, k]]; A[B_, ix] += ww * pay
            return A
        s.y.tutam('yele', T, s.M['kurk'], lambda P: np.tile(hexr('#c9d6e0'), (len(P), 1)), 'oto', 1.5, .022, True, 9, 6, 5, (.55, .27), .60, 1.0, .06, ust=hexr('#eef5fa'), ara=.40, sis=1.10, ortak=16); s.y.p[-1]['kokbag'] = w
    def kok_agirlik(s, V0): t, W = s.y.taban; d, i = t.query(V0, k=4); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); A = np.einsum('nk,nkb->nb', w, W[i]); return np.pad(A, ((0, 0), (0, len(s.isk.names) - A.shape[1])))
    # --- büyük kurdun ön bacaklarındaki deri sargı ve ışıklı halka ---
    def halka(s):
        K, y, m = s.K, s.y, s.M; k = K.p['kalin']
        for S, a in ((1, 'l'), (-1, 'r')):
            A, B = K.J['front_leg_lower_' + a], K.J['front_leg_ankle_' + a]; d = birim(B - A); e1 = A3(1, 0, 0); e2 = np.cross(d, e1); L = np.linalg.norm(B - A); prof = [(.36, .062), (.365, .073), (.40, .0755), (.485, .074), (.49, .083), (.555, .083), (.56, .074), (.665, .071), (.70, .069), (.705, .057)]
            f = lambda pr, dil: (lambda P: (np.array(P), [(i * dil + j, i * dil + (j + 1) % dil, (i + 1) * dil + (j + 1) % dil, (i + 1) * dil + j) for i in range(len(pr) - 1) for j in range(dil)]))([A + d * L * t + (e1 * math.cos(q) * .96 + e2 * math.sin(q)) * r * k for t, r in pr for q in np.linspace(0, 2 * math.pi, dil, endpoint=False)])
            def disa(V, F): F = np.array(F); c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); r = c - (A + np.outer((c - A) @ d, d)); return F[:, ::-1] if ((n * r).sum(1)).mean() < 0 else F
            pr = [p for t0, t1 in zip(prof[:-1], prof[1:]) for p in [(t0[0] + (t1[0] - t0[0]) * i / 4, t0[1] + (t1[1] - t0[1]) * i / 4) for i in range(4)]] + [prof[-1]]; V, F = f(pr, 48); tt = np.repeat([p[0] for p in pr], 48); ay = (tt > .488) & (tt < .558); de = np.where(ay[:, None], K.c['run'], hexr('#7a5236')); de = np.where(((tt < .385) | (tt > .685))[:, None], hexr('#4a3022'), de); aci = np.tile(np.arange(48), len(pr)); dik = ((np.abs(tt - .405) < .006) | (np.abs(tt - .655) < .006)) & (aci % 4 < 2); de = np.where(dik[:, None], hexr('#d9c49a'), de); o = ag_kur('halka' + a, V, disa(V, F), de); [o.data.materials.append(m[q]) for q in ('kosele', 'run')]; ft = tt[np.array(F)].mean(1); o.data.polygons.foreach_set('material_index', ((ft > .490) & (ft < .555)).astype('i')); V, F = f([(.355, .060), (.365, .075), (.487, .075), (.49, .084), (.555, .084), (.56, .075), (.70, .071), (.71, .056)], 9); q = disa(V, F); lw = ag_kur('halka' + a + '_d', V, np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])); lw.hide_render = True; y.parca('halka' + a, o, None, 'front_leg_lower_' + a, 1.0, low=lw, kafes=.007, yumusat=0)
def kur(ad):
    b = ad != 'kurt'; s = Kurucu(ad, dict(govde=800, kuyruk=84, kafa=330, cene=76) if not b else dict(govde=1750, kuyruk=170, kafa=820, cene=160)); s.govde(); s.kuyruk(); s.bas(); s.pence(); s.tutamlar()
    if b: s.yele(); s.halka()
    return s
# ---------------------------------------------------------------- önizleme: poz, siluet ----
def durus(isk, clip, f, sonum=.25):
    """klibin f. karesi (sayı ya da 0..1); kuyruk kemikleri klibin 'sonum' kadarını alır (oyundaki kural). Deri matrisleri döner"""
    Q, T = isk.k.clip(clip); f = int(f * (len(Q) - 1)) if isinstance(f, float) else min(f, len(Q) - 1); RQ, RP = isk.poz(Q[f:f + 1], T[f:f + 1]); R0 = RQ.copy(); B, J = np.array(isk.B), np.array(isk.J)
    if 'tail_1' in isk.names:
        for n in ('tail_1', 'tail_2', 'tail_3', 'tail_4'): b = isk.id(n); p = isk.parent[b]; L = rig.qmul(rig.qinv(R0[:, p]), R0[:, b]); L0 = rig.qmul(rig.qinv(B[p]), B[b]); RQ[:, b] = rig.qmul(RQ[:, p], rig.qslerp(np.broadcast_to(L0, L.shape), L, sonum)); RP[:, b] = RP[:, p] + rig.qrot(RQ[:, p], rig.qrot(rig.qinv(B[p]), J[b] - J[p]))
    return isk.deri(RQ, RP)[0]
def siluet(y, png, pozlar, acilar=(90, 40, 0, 180), olcek=1.0, buyuk=150, kucuk=34, lod=0, bant=1.9):
    """az üçgenli ağın kara gölgesi: üstte büyük, altta oyundaki boyuyla"""
    from PIL import Image, ImageDraw
    P, N, U, I, W, X = y._topla(y.p, None if lod == 0 else (.42, .15)[lod - 1]); X = X.reshape(-1, 3); im = []; print('  LOD%d ucgen' % lod, len(X))
    for ppm in (buyuk, kucuk):
        h = int(bant * ppm); w = int(2.9 * ppm * olcek + 6); S = 3; I_ = Image.new('RGB', (w * len(pozlar) * len(acilar) * S, h * S), (128, 136, 160)); d = ImageDraw.Draw(I_); x0 = 0
        for clip, f in pozlar:
            V = y.isk.uygula(durus(y.isk, clip, f), P, I, W) * olcek
            for a in acilar:
                r = math.radians(a); px = -(V[:, 0] * math.cos(r) - V[:, 2] * math.sin(r)); q = np.stack([(x0 + w / 2 + px * ppm) * S, (h - 5 - V[:, 1] * ppm) * S], 1)
                for t in X: d.polygon([tuple(q[k]) for k in t], fill=(14, 15, 22))
                x0 += w
        im.append(I_.resize((I_.width // S, h), Image.LANCZOS))
    W_ = max(i.width for i in im); O = Image.new('RGB', (W_, sum(i.height for i in im)), (128, 136, 160)); yy = 0
    for i in im: O.paste(i, (0, yy)); yy += i.height
    O.save(png)
def pozla(y, png, pozlar, views=(90, 40, 0, -150), size=1.9, res=(560, 400), center=(0, -.15, .80), samples=8, olcek=1.0):
    """pişmiş dokulu az üçgenli model, kliplerin içinde (Cycles)"""
    from PIL import Image
    P, N, U, I, W, X = y._topla(y.p); mt = doku_malz(y); hid = [o for o in bpy.data.objects if o.type == 'MESH']; st = [o.hide_render for o in hid]; ims = []
    for o in hid: o.hide_render = True
    for clip, f in pozlar:
        V = y.isk.uygula(durus(y.isk, clip, f), P, I, W); o = sahne.ag('on', rig.bl(V), X.reshape(-1, 3)); l = o.data.uv_layers.new(name='UV'); l.data.foreach_set('uv', U[X].ravel().astype('f')); o.data.materials.append(mt); q = f'{png}.t.png'; sahne.goster(q, center=center, size=size, views=views, res=res, samples=samples); ims.append(Image.open(q).convert('RGB')); os.remove(q); bpy.data.objects.remove(o)
    for o, h in zip(hid, st): o.hide_render = h
    O = Image.new('RGB', (ims[0].width, sum(i.height for i in ims))); yy = 0
    for i in ims: O.paste(i, (0, yy)); yy += i.height
    O.save(png)
def doku_malz(y):
    mt = bpy.data.materials.new('on'); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new
    def tex(n, cs): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{y.out}/{y.name}_{n}.png', check_existing=False); t.image.colorspace_settings.name = cs; return t
    r = tex('renk', 'sRGB'); L(r.outputs[0], b.inputs['Base Color']); q = tex('normal', 'Non-Color'); sp = nt.nodes.new('ShaderNodeSeparateColor'); L(q.outputs[0], sp.inputs[0]); cb = nt.nodes.new('ShaderNodeCombineColor'); L(sp.outputs[0], cb.inputs[0]); L(sp.outputs[1], cb.inputs[1]); cb.inputs[2].default_value = 1; nm = nt.nodes.new('ShaderNodeNormalMap'); L(cb.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal']); L(sp.outputs[2], b.inputs['Roughness']); e = tex('ek', 'Non-Color'); s2 = nt.nodes.new('ShaderNodeSeparateColor'); L(e.outputs[0], s2.inputs[0]); L(s2.outputs[1], b.inputs['Metallic']); L(r.outputs[0], b.inputs['Emission Color']); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 4; L(s2.outputs[2], mu.inputs[0]); L(mu.outputs[0], b.inputs['Emission Strength']); return mt
OLCEK = dict(kurt=.896, buyukkurt=.871)  # yontu boyu -> dosya boyu; oyun kurdu 0.72, büyük kurdu 1.20 ile çarpar (KARAR 4.4): omuz 0.80 m ve 1.30 m
POZ = [('idle', 0), ('run', 2), ('run', 9), ('trot', 0), ('sneak', 20), ('bite', 8), ('howl', 30), ('sit', 10), ('jump', 28)]
if __name__ == '__main__':
    T0 = time.time(); AD = sys.argv[1] if len(sys.argv) > 1 else 'kurt'; KIP = sys.argv[2] if len(sys.argv) > 2 else 'bak'; CIK = sys.argv[3] if len(sys.argv) > 3 else f'k4/{AD}'; sahne.temiz(); s = kur(AD); y = s.y; o = OLCEK[AD]; GB = o * (.72 if AD == 'kurt' else 1.2); print('kuruldu', round(time.time() - T0, 1), 'kemik', len(s.isk.names), 'ucgen', sum(ucgen(p['low']) for p in y.p))
    for p in y.p: p['low'].hide_render = True
    if KIP == 'sil':
        siluet(y, CIK + '_sil.png', [('idle', 0), ('run', 2), ('sneak', 20)], olcek=GB); siluet(y, CIK + '_sil2.png', POZ[1:], (90,), olcek=GB, bant=2.6 if AD != 'kurt' else 1.9)
    elif KIP == 'bak':
        sahne.goster(CIK + '_y.png', center=(0, -.12, .80), size=1.95, views=(90, 40, 0, -150), res=(620, 440), samples=6); sahne.goster(CIK + '_yb.png', center=tuple(s.K.kd(0, .04, .0)), size=.80, views=(90, 40, 0, -150), res=(420, 420), samples=6)
    else:
        y.pisir(*((512, 1, 10) if KIP in ('taslak', 'poz') else (512, 2, 20) if AD == 'kurt' else (1024, 2, 24)), ao_taban=.62, norm_guc=.6); y.yaz(lods=(1, .42, .15), olcek=o, ek=dict(oran=o, omuz=[.80, 1.30][AD != 'kurt'], carpan=[.72, 1.20][AD != 'kurt'])); print('pisti', round(time.time() - T0, 1), flush=True); KIP == 'poz' and pozla(y, CIK + '_p.png', [('idle', 0), ('run', 2)]); KIP == 'poz' and pozla(y, CIK + '_pb.png', [('idle', 0), ('bite', 8)], size=.80, res=(420, 420), center=tuple(s.K.kd(0, .04, .0)))
    print('sure', round(time.time() - T0, 1))
