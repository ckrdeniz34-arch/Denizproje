"""Yuvanın ağı: dallar teker teker bırakılır, altındakilerin üstüne oturur (gerçek temas), sonra köşe başına gölgelenir ve yazılır.
PY kur.py [bak]  -> veri/yuva.kkv, veri/yuva_renk.png, veri/yuva_ek.png       Girdi: zemin.npz, k_*.npz, kafatasi.npz
Yerel eksen: yuvanın ortası, ileri -Z (gölün yönü), sağ +X, yukarı +Y. Açı a: ileriden saat yönünde (derece). Kaya düzlemi y = 0 dolayında.
Güneş 10 derecede batar: askerler halkayı o yanda söküp yumurtaları kenara sürüklemiş (gedik); ananın girdiği alçak yan 70 derecede."""
import json, math, os, sys, time, numpy as np, numba as nb
OYUN = '/home/user/Denizproje/kizil-kanat/'; sys.path.insert(0, OYUN + 'atolye/birlik'); sys.path.insert(0, OYUN + 'atolye/yuva'); sys.path.insert(0, OYUN + 'atolye')
from ortak import Isin, birim, ss, kar, lin, srgb, yarikure, cerceve, gur, koseN, yuzN
from zemin import CALISMA, YER
from doku import KART, YER5, N
from esya import HUCRE
import kkv
D2 = math.pi / 180; R = np.random.default_rng(2024); GEDIK, GIRIS = 10., 70.; CUKUR = [46., 334., 262., 190., 118.] # çukurların açısı; 0 Kor'un (girişe en yakın)
CUK_R = 1.24
Z_ = np.load(CALISMA + 'zemin.npz'); KAYA = Isin(Z_['V'], Z_['F'])
def yer(x, z): x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float)); o = np.stack([x.ravel(), np.full(x.size, 60.), z.ravel()], 1); p, _, _, t = KAYA.vur(o, np.tile([0, -1., 0], (len(o), 1))); return np.where(p >= 0, 60 - t, -9.).reshape(x.shape)
kut = lambda a, r: (math.sin(a * D2) * r, -math.cos(a * D2) * r)
fark = lambda a, b: (np.asarray(a, float) - b + 180) % 360 - 180
# ---------------------------------------------------------------- parça havuzu
class Havuz:
    def __init__(s): s.g = {}
    def ekle(s, grup, V, F, uv, kat, renk=(1, 1, 1), sal=0., nor=None, ao=None, gol=True):
        """renk: tek renk ya da köşe başına çarpan (doğrusal, 1 = dokunun kendisi, en çok 2); sal: rüzgâr payı 0-1; gol: ışın gölgesine katılsın mı"""
        V = np.asarray(V, float); n = len(V); F = np.asarray(F, int)
        if nor is not None and gol: t = (yuzN(V, F) * np.asarray(nor)[F].sum(1)).sum(1) < 0; F = np.where(t[:, None], F[:, ::-1], F) # sarım köşe yönüne uysun
        nor = koseN(V, F) if nor is None else nor; s.g.setdefault(grup, []).append(dict(V=V, F=F, uv=np.asarray(uv, float), kat=np.full(n, kat), renk=np.broadcast_to(np.asarray(renk, float), (n, 3)).copy(), sal=np.broadcast_to(np.asarray(sal, float), (n,)).copy(), N=nor, ao=ao, gol=gol))
    def topla(s, grup):
        L = s.g.get(grup, []); b = 0; o = {k: [] for k in ('V', 'F', 'uv', 'kat', 'renk', 'sal', 'N', 'ao')}
        for q in L:
            for k in o: o[k].append(q[k] + b if k == 'F' else np.full(len(q['V']), np.nan) if k == 'ao' and q['ao'] is None else np.broadcast_to(q[k], (len(q['V']),)) if k == 'ao' else q[k])
            b += len(q['V'])
        return {k: np.concatenate(v) if v else np.zeros((0, 3)) for k, v in o.items()}
    ucgen = lambda s, grup: sum(len(q['F']) for q in s.g.get(grup, []))
H_ = Havuz()
def hucre(ad, uv, T=None): x0, y0, x1, y1 = (T or HUCRE)[ad]; e = 1.2 / N; uv = np.asarray(uv, float); return np.stack([x0 / N + e + uv[:, 0] * ((x1 - x0) / N - 2 * e), y0 / N + e + uv[:, 1] * ((y1 - y0) / N - 2 * e)], 1)
# ---------------------------------------------------------------- boru
def boru(P, Rr, k, yari=0, uk=1., u0=0., don=0., uc=(.7, .7), kes=None):
    """köşeleri dikişli boru. yari: kabuk karosunun yarısı (0 ağarmış, 1 kaba); uc: baş ve son kapağın sivriliği (0 düz). -> V, F, uv, N, kapak maskesi"""
    P = np.asarray(P, float); n = len(P); T = birim(np.gradient(P, axis=0)); a = np.array([0, 1., 0]) if abs(T[0, 1]) < .9 else np.array([1., 0, 0]); S = birim(np.cross(a, T[0])); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); al = np.linspace(0, 2 * math.pi, k + 1) + don; V, Nn, U = [], [], []; ol = max(2 * math.pi * np.mean(Rr) / .34, .30) * uk; dr = np.gradient(Rr) / np.maximum(np.gradient(L), 1e-4)
    for i in range(n): S = birim(S - T[i] * (S @ T[i])); B = np.cross(T[i], S); d = np.cos(al)[:, None] * S + np.sin(al)[:, None] * B; V.append(P[i] + Rr[i] * d); Nn.append(birim(d - T[i] * dr[i])); U.append(np.stack([np.full(k + 1, u0 + L[i] / ol), .5 * yari + .008 + np.linspace(0, 1, k + 1) * .484], 1))
    i, j = np.meshgrid(np.arange(n - 1), np.arange(k), indexing='ij'); a = (i * (k + 1) + j).ravel(); F = np.concatenate([np.stack([a, a + k + 1, a + 1], 1), np.stack([a + 1, a + k + 1, a + k + 2], 1)]); V, Nn, U = np.concatenate(V), np.concatenate(Nn), np.concatenate(U); m = np.zeros(len(V))
    for s, i, yn in ((0, 0, -1), (1, n - 1, 1)):
        if uc[s] is None: continue
        tp = P[i] + T[i] * yn * Rr[i] * uc[s] + (V[i * (k + 1) + (3 * s) % k] - P[i]) * .45; b = len(V); q = V[i * (k + 1):i * (k + 1) + k]; V = np.concatenate([V, q, [tp]]); Nn = np.concatenate([Nn, birim((q - P[i]) * .8 / Rr[i] + T[i] * yn), [T[i] * yn]]); U = np.concatenate([U, np.stack([u0 + .13 + .05 * np.cos(al[:k]), .5 * yari + .25 + .10 * np.sin(al[:k])], 1), [[u0 + .13, .5 * yari + .25]]]); m = np.concatenate([m, np.ones(k + 1)]); j = np.arange(k); f = np.stack([b + j, b + (j + 1) % k, np.full(k, b + k)], 1); F = np.concatenate([F, f if s else f[:, ::-1]])
    return V, F, U, Nn, m
# ---------------------------------------------------------------- yığın: 2,5 cm'lik yükseklik haritası
HA, HN = 4.6, 368; HB = 2 * HA / HN; g = -HA + (np.arange(HN) + .5) * HB; HX, HZ = np.meshgrid(g, g); KY = yer(HX, HZ); Y_ = KY.copy()
RHO, AZ = np.hypot(HX, HZ), np.degrees(np.arctan2(HX, -HZ)); gA = np.interp(AZ % 360, np.arange(0, 361, 12), (lambda q: np.append(q, q[0]))(R.normal(0, 1, 30)))
def profil(a):
    """halkanın tepe yüksekliği (m), açıya göre: gedikte yerle bir, girişte ezik"""
    a = np.asarray(a, float); h = .86 + .10 * np.sin(a * D2 * 3 + 1.) + .07 * np.sin(a * D2 * 7 + 2.); h = h * (1 - .52 * np.exp(-(fark(a, GIRIS) / 24) ** 2)); return kar(h, .10, np.exp(-(np.maximum(abs(fark(a, GEDIK)) - 10, 0) / 9.) ** 2))
ORTA = 2.62; HEDEF = KY + profil(AZ) * np.where(RHO < ORTA, ss(1.90, 2.45, RHO), ss(3.55, 2.80, RHO)); HEDEF += .035 * gA * (HEDEF - KY > .15)
@nb.njit(cache=True)
def _otur(Y, x, z, r, n, ha, hb, hn):
    """çubuğun altındaki yığına oturması: örnek noktalarının üst zarfında ağırlık merkezinin (n/2) iki yanındaki değme noktaları -> eğim, yükseklik"""
    h = np.empty(n)
    for i in range(n):
        ix, iz = int((x[i] + ha) / hb), int((z[i] + ha) / hb); k = max(1, int(r[i] / hb * .7)); m = -99.
        for a in range(-k, k + 1):
            for b in range(-k, k + 1):
                p, q = ix + a, iz + b
                if 0 <= p < hn and 0 <= q < hn and Y[q, p] > m: m = Y[q, p]
        h[i] = m + r[i]
    c = n // 2; en = -1e9; e0 = 0.; s = np.arange(n) - c
    # en alçak doğru: merkezdeki yüksekliği en küçük olan destek çifti (üst zarf)
    bi, bj = c, c; en = h[c]; eg = 0.
    for i in range(0, c + 1):
        for j in range(c, n):
            if i == j: continue
            e = (h[j] - h[i]) / (j - i); y = h[i] + e * (c - i)
            if y > en: en = y; eg = e; bi = i; bj = j
    return en, eg
@nb.njit(cache=True)
def _yaz(Y, x, y, z, r, pay, ha, hb, hn):
    for i in range(len(x)):
        k = int(r[i] / hb) + 1; ix, iz = int((x[i] + ha) / hb), int((z[i] + ha) / hb)
        for a in range(-k, k + 1):
            for b in range(-k, k + 1):
                p, q = ix + a, iz + b; d = math.hypot(a * hb, b * hb)
                if 0 <= p < hn and 0 <= q < hn and d < r[i] + hb * .5: v = y[i] + pay * math.sqrt(max(r[i] ** 2 - d * d, 0.)); Y[q, p] = max(Y[q, p], v)
al_ = lambda M, x, z: M[np.clip(((z + HA) / HB).astype(int), 0, HN - 1), np.clip(((x + HA) / HB).astype(int), 0, HN - 1)]
def dal_yolu(a, rho, L, sap, kiv, n=33, egr=.16):
    """halkaya teğet yatan kıvrık çizgi"""
    x0, z0 = kut(a, rho); s = np.linspace(-.5, .5, n) * L; yn = (a + 90) * D2 + sap; q = yn + kiv * s + egr * np.cumsum(R.normal(0, 1, n)) / n ** .5 + egr * .8 * np.sin(s * R.uniform(2, 5) + R.uniform(0, 6)); dx = np.gradient(s); x = np.cumsum(np.sin(q) * dx); z = np.cumsum(-np.cos(q) * dx); m = n // 2; return x0 + x - x[m], z0 + z - z[m]
def dal(grup, L, r0, tur, seg, kenar, sapma, aday=14, ro=(2.05, 3.15), tasma=.10, sik=.62, sivri=.45, yari=None, acik=None):
    """uygun boşluğu bul, bırak, yaz. -> yol"""
    en = None; n = 33; t = np.linspace(0, 1, n)
    for _ in range(aday):
        a = R.uniform(0, 360) if acik is None else R.normal(*acik); rho = R.uniform(*ro); x, z = dal_yolu(a, rho, L, R.normal(0, sapma), R.uniform(.05, .85) / rho * R.choice([1, 1, 1, -.3])); rr = r0 * (1 - sivri * t) * (1 + .06 * np.sin(t * 9 + a)); bos = al_(HEDEF, x, z) - al_(Y_, x, z); c = bos.mean() + .5 * bos.min() - .4 * np.maximum(-bos, 0).max()
        if en is None or c > en[0]: en = (c, x, z, rr)
    _, x, z, rr = en; y, e = _otur(Y_, x, z, rr, n, HA, HB, HN); e = np.clip(e, -.045, .045); yy = y + e * (np.arange(n) - n // 2) - rr * .22; yy = np.maximum(yy - .05 * rr[0], al_(KY, x, z) + rr * .55); yy += .030 * np.sin(t * 6 + x[0] * 9) * L * .3 * ss(0, .2, t); ust = al_(HEDEF, x, z)[n // 2] + tasma
    if yy[n // 2] + rr[0] > ust + .25 and aday > 1: return None
    _yaz(Y_, x, yy, z, rr, sik, HA, HB, HN); ix = np.unique(np.linspace(0, n - 1, seg + 1).round().astype(int)); P = np.stack([x, yy, z], 1)[ix]; return P, rr[ix]
def koy_dal(grup, q, tur, kenar, renk, yari, uc=(.5, .7), kapak=(1.25, 1.02, .74), budak=0):
    if q is None: return False
    P, rr = q
    for _ in range(budak):
        i = R.integers(1, len(P) - 1); T = birim(P[i + 1] - P[i - 1]); n = birim(np.cross(T, R.normal(size=3))); n[1] = abs(n[1]) * .8 + .15; n = birim(n + T * R.uniform(.2, .8)); L = rr[i] * R.uniform(2.2, 7.); koy_dal(grup, (np.stack([P[i], P[i] + n * L * .55, P[i] + birim(n + T * .35 + [0, -.1, 0]) * L]), rr[i] * np.array([.52, .42, .26])), tur, 4, renk, yari, (None, 1.1), kapak)
    V, F, U, Nn, m = boru(P, rr, kenar, yari, 1., R.random(), R.random() * 6.28, uc); c = np.asarray(renk) * (1 + .10 * np.sin(U[:, :1] * 5)); c = np.where(m[:, None] > 0, np.asarray(kapak) * .95, c); H_.ekle(grup, V, F, U, 0, np.clip(c, 0, 1.99), 0., Nn); return True
TON = [(1.0, .98, .95), (.86, .82, .78), (1.12, 1.08, 1.0), (.72, .66, .60), (.95, .86, .74), (1.05, 1.03, 1.02)]
def ton(k=1.): return np.asarray(TON[R.integers(len(TON))]) * R.uniform(.82, 1.12) * k
YOLLAR = []
def halka():
    say = dict(kutuk=0, dal=0, cop=0); i = 0
    while say['kutuk'] < 30 and i < 200: # kütükler ve kökler: çoğu yerde, tabanı kurar
        i += 1; L = R.uniform(1.7, 3.3); q = dal('ana', L, R.uniform(.060, .115), 0, 6, 7, .20, 18, (2.2, 3.1)); y = int(R.random() < .45)
        if koy_dal('ana', q, 0, 6, ton() if not y else ton(.95), y, budak=int(R.integers(0, 3))): say['kutuk'] += 1; YOLLAR.append((q, y, 0))
    i = 0
    while say['dal'] < 66 and i < 500:
        i += 1; L = R.uniform(1.0, 2.3); q = dal('ana', L, R.uniform(.024, .050), 1, 4, 5, .34, 16, (2.0, 3.3)); y = int(R.random() < .35)
        if koy_dal('ana', q, 1, 5, ton(), y, budak=int(R.random() < .40)): say['dal'] += 1; YOLLAR.append((q, y, 1))
    i = 0
    while say['cop'] < 72 and i < 900:
        i += 1; L = R.uniform(.55, 1.5); q = dal('ana', L, R.uniform(.010, .020), 2, 3, 3, .62, 14, (1.9, 3.45), .16)
        if koy_dal('ana', q, 2, 3, ton(1.05), int(R.random() < .25), (None, .6)): say['cop'] += 1
    # dış yüze örülenler: halkanın eteğine teğet, değişik yükseklikte; altlarındaki örgüye yaslanır
    for _ in range(58):
        a = R.uniform(0, 360)
        if abs(fark(a, GEDIK)) < 20: continue
        L = R.uniform(.9, 2.1); r_ = R.uniform(.016, .040); y0 = R.uniform(.05, .72) * float(profil(a)); eg = R.normal(0, .16); n = 9; t = np.linspace(-.5, .5, n); aa = a + t * L / 3.1 / D2; ro = np.linspace(3.75, 2.5, 60); X, Z = np.sin(aa * D2)[:, None] * ro, -np.cos(aa * D2)[:, None] * ro; yy = np.maximum(y0 + eg * t * L, .02); h = al_(Y_, X, Z) - yer(X, Z); h = np.where(np.isfinite(h), h, 0); ix = (h > (yy[:, None] - .03)).argmax(1); rr = ro[ix] + r_ * .5; rr = np.convolve(np.pad(rr, 2, mode='edge'), np.ones(5) / 5, 'valid'); x, z = np.sin(aa * D2) * rr, -np.cos(aa * D2) * rr; P = np.stack([x, np.maximum(yy + .02 * np.sin(t * 9 + a), .5 * r_) + yer(x, z), z], 1)[[0, 2, 4, 6, 8]]; koy_dal('ana', (P, np.linspace(1, .6, 5) * r_), 1, 5 if r_ > .026 else 4, ton(), int(R.random() < .35), (.8, 1.0), budak=int(R.random() < .3))
    # dışa ve yukarı bakan kırık uçlar: gölgeyi (siluet) canlandırır
    for _ in range(26):
        a = R.uniform(24, 356); rho = R.uniform(2.5, 3.0); x, z = kut(a, rho); x1, z1 = kut(a + R.normal(0, 26), rho + R.uniform(.35, .95)); y0 = float(al_(Y_, np.array([x]), np.array([z]))[0]) - .10; e = R.uniform(-.05, .75); L = math.hypot(x1 - x, z1 - z); t = np.linspace(0, 1, 4); P = np.stack([x + (x1 - x) * t, np.maximum(y0 + L * (e * t + .10 * np.sin(t * 3)), yer(x, z) + .03), z + (z1 - z) * t], 1); koy_dal('ana', (P, np.linspace(1, .5, 4) * R.uniform(.013, .034)), 2, 4, ton(), int(R.random() < .4), (None, 1.2))
    # gedikte kırılıp dışarı saçılanlar
    for _ in range(17):
        a, rho = R.normal(GEDIK, 13), R.uniform(2.3, 5.4); x, z = kut(a, rho); L = R.uniform(.35, 1.25); q = R.uniform(0, 6.283); t = np.linspace(-.5, .5, 4); xs, zs = x + np.sin(q) * t * L, z - np.cos(q) * t * L; r_ = R.uniform(.016, .050); P = np.stack([xs, yer(xs, zs) + r_ * .8, zs], 1); koy_dal('hikaye' if rho > 3.6 else 'ana', (P, np.linspace(1, .72, 4) * r_), 2, 5 if r_ > .03 else 4, ton(1.05), int(R.random() < .35), (1.1, 1.3))
    print('halka', say, 'üçgen', H_.ucgen('ana'))
# ---------------------------------------------------------------- iç: örgü keçesi ve çukurlu dolgu
def ic_yuk(x, z):
    rho, a = np.hypot(x, z), np.degrees(np.arctan2(x, -z)); h = .165 + .020 * np.sin(x * 5 + 1) * np.cos(z * 4.3) + .012 * np.sin(x * 11 + z * 7); h = h + .24 * ss(1.72, 2.30, rho) * np.clip(profil(a) / .8, .12, 1.1); c = 0
    for q in CUKUR: cx, cz = kut(q, CUK_R); d = np.hypot(x - cx, z - cz); h = h + .150 * np.exp(-((d - .64) / .15) ** 2) - .135 * ss(.66, .22, d)
    kn = ss(2.0, 2.28, rho) * np.exp(-(fark(a, GEDIK) / 24.) ** 2); return h * (1 - .92 * kn) + .02 * kn + yer(x, z) # gedikte kayaya iner
def ic():
    r = np.array([0, .34, .62, .84, 1.04, 1.24, 1.44, 1.66, 1.92, 2.24]); k = 44; X, Z, UV = [0.], [0.], []
    for i, q in enumerate(r[1:]): a = (np.arange(k) + .5 * (i % 2)) / k * 360; q = q + (.13 * np.sin(a * D2 * 5 + 1) + .09 * np.sin(a * D2 * 13) + .06 * np.sin(a * D2 * 19 + 2)) * (i == 8); x, z = np.sin(a * D2) * q, -np.cos(a * D2) * q; X += list(x); Z += list(z)
    X, Z = np.array(X), np.array(Z); V = np.stack([X, ic_yuk(X, Z), Z], 1); F = [[0, 1 + (j + 1) % k, 1 + j] for j in range(k)]
    for i in range(len(r) - 2):
        o, p = 1 + i * k, 1 + (i + 1) * k; s = i % 2
        for j in range(k): j1 = (j + 1) % k; F += [[o + j, o + j1, p + (j1 if s else j)], [o + j if s else o + j1, p + j1, p + j]] if s else [[o + j, p + j1, p + j], [o + j, o + j1, p + j1]]
    F = np.array(F); f = yuzN(V, F); F = np.where(f[:, 1:2] < 0, F[:, ::-1], F); dc = np.min([np.hypot(X - kut(q, CUK_R)[0], Z - kut(q, CUK_R)[1]) for q in CUKUR], 0); kr = np.clip(.62 + .60 * ss(.20, .70, dc), 0, 1.2); ye = ss(.45, .62, dc) * ss(.92, .70, dc) * (.5 + .5 * np.sin(X * 3.1 + Z * 4.7)) * .45; H_.ekle('ana', V, F, np.stack([X, Z], 1) / 1.3, 2, np.stack([kr * (1 - .25 * ye), kr * (1 + .06 * ye), kr * (1 - .30 * ye)], 1)) # çukurların dibi koyu, kıyısı yosunlu
    # halkanın içindeki keçe: dalların arasından taş değil sık örgü görünsün
    k = 46; q = np.array([1.98, 2.20, 2.42, 2.64, 2.86, 3.06, 3.26]); pr = np.array([.42, .80, .95, .97, .90, .66, .10]); V, U = [], []
    for i in range(len(q)): a = np.arange(k + 1) / k * 360; x, z = np.sin(a * D2) * q[i], -np.cos(a * D2) * q[i]; y = np.minimum(al_(Y_, x, z) + .01, yer(x, z) + profil(a) * pr[i] * (1. + .10 * np.sin(a * D2 * 9 + i * 1.7) + .07 * np.sin(a * D2 * 17 + i * 3))); y = np.maximum(y, yer(x, z) - .02); V.append(np.stack([x, y, z], 1)); U.append(np.stack([a / 360 * 10, np.full(k + 1, i * .30 / 1.6 * 1.05)], 1))
    V, U = np.concatenate(V), np.concatenate(U); F = []
    for i in range(len(q) - 1):
        for j in range(k): a, b = i * (k + 1) + j, (i + 1) * (k + 1) + j; F += [[a, b, a + 1], [a + 1, b, b + 1]]
    F = np.array(F); f = yuzN(V, F); F = np.where(f[:, 1:2] < 0, F[:, ::-1], F); H_.ekle('ana', V, F, U, 1, (1.0, .97, .94))
# ---------------------------------------------------------------- kartlar
def kart(grup, ad, p, yon, en, boy, egik=0., yat=0., renk=(1, 1, 1), sal=0., seg=2, kiv=.18, T=KART, dip=True):
    """dik duran kart: p dip orta, yon baktığı yön (derece), egik öne devrilme (radyan), kiv uca doğru bükülme; v 0 üst"""
    c, s = math.cos(yon * D2), math.sin(yon * D2); sag = np.array([c, 0, s]); on = np.array([s, 0, -c]); V, U, S = [], [], []; pos = np.array(p, float); a = egik; h = boy / seg
    for i in range(seg + 1): V += [pos - sag * en / 2, pos + sag * en / 2]; v = 1 - i / seg; U += [[0, v], [1, v]]; S += [sal * (i / seg) ** 1.6] * 2; pos = pos + h * (math.cos(a) * np.array([0, 1, 0]) + math.sin(a) * on); a += kiv / seg * 2
    V = np.array(V); F = np.concatenate([[[i * 2, i * 2 + 1, i * 2 + 2], [i * 2 + 1, i * 2 + 3, i * 2 + 2]] for i in range(seg)]); nr = np.tile(birim(np.array([on[0] * .35, 1., on[2] * .35])), (len(V), 1)) if dip else None; H_.ekle(grup, V, F, hucre(ad, U, T), 3 if T is KART else 4, renk, S, nr, None, False)
def yatik(grup, ad, p, yon, en, boy, egim=0., yan=0., renk=(1, 1, 1), kam=.0, seg=1, T=KART, kat=3, zemin=False, sal=0.):
    """yatan kart: yon (derece) v'nin 1'den 0'a gittiği yön; egim ucun kalkması, yan dönme (radyan), kam bombe"""
    f = np.array([math.sin(yon * D2) * math.cos(egim), math.sin(egim), -math.cos(yon * D2) * math.cos(egim)]); r_ = birim(np.cross(f, [0, 1., 0])); u = np.cross(r_, f); r_ = r_ * math.cos(yan) + u * math.sin(yan); V, U = [], []; n = seg + 1
    for i in range(n):
        for j in range(3 if kam else 2): x = j / (2 if kam else 1) - .5; t = i / seg; q = np.array(p) + f * (t - .5) * boy + r_ * x * en + np.array([0, 1, 0]) * kam * ((1 - 4 * x * x) + .6 * (1 - (2 * t - 1) ** 2)); V.append(q); U.append([x + .5, 1 - t])
    V = np.array(V); m = 3 if kam else 2; F = np.concatenate([[[i * m + j, i * m + j + 1, (i + 1) * m + j], [i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j]] for i in range(seg) for j in range(m - 1)])
    if zemin: V[:, 1] = yer(V[:, 0], V[:, 2]) + zemin
    H_.ekle(grup, V, F, hucre(ad, U, T), kat, renk, sal, None if kam else np.tile(birim(np.cross(r_, f)), (len(V), 1)), None, False)
YUK = lambda x, z: float(al_(Y_, np.array([x]), np.array([z]))[0])
def bitki():
    for _ in range(44): a = R.uniform(0, 360); rho = R.choice([R.uniform(1.75, 2.2), R.uniform(2.2, 3.3)]); x, z = kut(a, rho); y = max(YUK(x, z) - .10, float(ic_yuk(np.array([x]), np.array([z]))[0]) - .02) if rho < 2.2 else YUK(x, z) - .14; s = R.uniform(.55, 1.05); kart('anaK', R.choice(['ot0', 'ot1', 'ot2']), (x, y, z), R.uniform(0, 360), .40 * s, .60 * s, R.normal(0, .3), 0, (R.uniform(.85, 1.15),) * 3, .8)
    for q in CUKUR: # çukurların kıyısında ezilmiş otlar, yosun yastıkları
        cx, cz = kut(q, CUK_R)
        for _ in range(4): a = R.uniform(0, 360); x, z = cx + math.sin(a * D2) * R.uniform(.50, .66), cz - math.cos(a * D2) * R.uniform(.50, .66); kart('anaK', 'ot2', (x, float(ic_yuk(np.array([x]), np.array([z]))[0]) - .05, z), a, .30, .32, R.uniform(.5, 1.1), 0, (1, 1, 1), .5)
        for _ in range(5): a = R.uniform(0, 360); x, z = cx + math.sin(a * D2) * .62, cz - math.cos(a * D2) * .62; kart('anaK', 'yosun', (x, float(ic_yuk(np.array([x]), np.array([z]))[0]) - .03, z), a + R.normal(0, 25), R.uniform(.17, .27), R.uniform(.11, .17), 0, 0, (1.1, 1.1, 1.0), .05, 1, 0)
    for _ in range(30): a = R.uniform(20, 360); rho = R.uniform(2.3, 3.2); x, z = kut(a, rho); kart('anaK', 'yosun', (x, YUK(x, z) - .05, z), R.uniform(0, 360), R.uniform(.18, .32), R.uniform(.12, .20), 0, 0, (1, 1.05, .95), .05, 1, 0)
    for _ in range(46): # ince kırık dal yelpazeleri: halkanın sırtında ve dışında
        a = R.uniform(22, 358); rho = R.uniform(2.35, 3.35); x, z = kut(a, rho); s = R.uniform(.55, 1.15); yn = a + R.normal(0, 55); yatik('anaK', R.choice(['dal0', 'dal1', 'dal2']), (x, YUK(x, z) + .02 + .10 * s * R.random(), z), yn - 90, .9 * s, .9 * s, 0, R.normal(0, .5), ton(1.0), 0, 1)
    for _ in range(30): # kayanın çatlaklarındaki otlar
        a = R.uniform(60, 330); rho = R.uniform(3.5, 6.2); x, z = kut(a, rho); s = R.uniform(.35, .8); y = float(yer(x, z)); kart('anaK', R.choice(['ot0', 'ot1', 'ot2']), (x, y - .03, z), R.uniform(0, 360), .40 * s, .60 * s, R.normal(0, .15), 0, (R.uniform(.8, 1.1),) * 3, 1.)
    for _ in range(18): a = R.normal(GEDIK, 15); rho = R.uniform(1.9, 2.9); x, z = kut(a, rho); s = R.uniform(.7, 1.3); yatik('anaK', R.choice(['ot0', 'ot1', 'ot2']), (x, float(yer(x, z)) + .035, z), a + R.normal(0, 40), .40 * s, .60 * s, R.normal(0, .06), R.normal(0, .12), (R.uniform(.8, 1.1),) * 3, .02, 1) # gedikten dışarı sürüklenen ot
    for i in range(9): # dökülen pullar
        a = R.uniform(0, 360); rho = R.choice([R.uniform(.2, 1.9), R.uniform(3.3, 5.8), R.uniform(3.3, 5.8)]); x, z = kut(a, rho); s = R.uniform(.30, .52); y = float(ic_yuk(np.array([x]), np.array([z]))[0]) if rho < 2 else float(yer(x, z)); yatik('anaK', R.choice(['pul0', 'pul1']), (x, y + .035, z), R.uniform(0, 360), s * .72, s, R.normal(0, .14), R.normal(0, .16), (.62, .66, .66), .045 * s / .4, 2)
    for i in range(12): a = R.uniform(0, 360); rho = R.uniform(.5, 4.4); x, z = kut(a, rho); y = float(ic_yuk(np.array([x]), np.array([z]))[0]) if rho < 2 else max(YUK(x, z), float(yer(x, z))); yatik('anaK', R.choice(['tuy0', 'tuy1']), (x, y + .03, z), R.uniform(0, 360), .10 * 1.3, .30 * 1.3, R.uniform(0, .3), R.normal(0, .3), (1, 1, 1), .018, 2, sal=.25)
    for i in range(12): a = R.uniform(0, 360); rho = R.uniform(.4, 5.5); x, z = kut(a, rho); y = float(ic_yuk(np.array([x]), np.array([z]))[0]) if rho < 2 else max(YUK(x, z), float(yer(x, z))); yatik('anaK', 'yaprak', (x, y + .02, z), R.uniform(0, 360), .22, .22, R.normal(0, .1), R.normal(0, .1), (1, 1, 1), 0, 1)
    print('kart', H_.ucgen('anaK'))
# ---------------------------------------------------------------- kemikler, boynuzlar, ganimet
def don3(V, yon=0., egim=0., yan=0.):
    """önce kendi ekseninde yatış (z), sonra eğim (x), sonra yön (saat yönünde, derece)"""
    cz, sz = math.cos(yan), math.sin(yan); V = np.stack([V[:, 0] * cz - V[:, 1] * sz, V[:, 0] * sz + V[:, 1] * cz, V[:, 2]], 1); ce, se = math.cos(egim), math.sin(egim); V = np.stack([V[:, 0], V[:, 1] * ce - V[:, 2] * se, V[:, 1] * se + V[:, 2] * ce], 1); c, s = math.cos(yon * D2), math.sin(yon * D2); return np.stack([V[:, 0] * c - V[:, 2] * s, V[:, 1], V[:, 0] * s + V[:, 2] * c], 1)
def kemik_boru(grup, P, r_, k, renk=(1, 1, 1), uc=(.4, .4)): V, F, U, Nn, m = boru(P, np.asarray(r_), k, 0, 1., 0., 0., uc); L = U[:, 0] * max(2 * math.pi * np.mean(r_) / .34, .3); uv = np.stack([.5 + .48 * np.sin(L * 6.5), np.clip((U[:, 1] - .008) / .484, 0, 1)], 1); H_.ekle(grup, V, F, hucre('kemik', uv), 4, renk, 0., Nn)
def kemikler():
    K = np.load(CALISMA + 'kafatasi.npz'); yn, x, z = 158., *kut(156., 3.22); y = float(yer(x, z)) + .30; e = -.42; yan = .16; o = np.array([x, y, z]); T = lambda V: don3(V, yn, e, yan) + o; H_.ekle('ana', T(K['v']), K['f'], K['uv'], 4, (1, 1, 1), 0., don3(K['n'], yn, e, yan))
    for s in (-1, 1): t = np.linspace(0, 1, 7); P = np.stack([s * (.150 + .34 * np.sin(t * 1.75)), .112 + .02 * t + .34 * t ** 2.2, .212 - .26 * np.sin(t * 1.5) + .06 * t], 1); V, F, U, Nn, m = boru(P, .040 * (1 - .92 * t ** 1.3) + .001, 6, 0, .6, .2, 0, (None, .5)); H_.ekle('ana', T(V), F, U, 0, np.where((U[:, :1] > .9), (.30, .26, .24), (.72, .64, .54)) * np.ones(3), 0., don3(Nn, yn, e, yan))
    for a, rho, yn, L in ((128, 3.75, 40, .62), (171, 4.25, 100, .54), (224, 3.55, 10, .66), (300, 1.65, 70, .50), (36, 3.9, 150, .58)): x, z = kut(a, rho); t = np.linspace(-.5, .5, 7); q = np.stack([np.sin(yn * D2) * t * L, 0 * t, -np.cos(yn * D2) * t * L], 1); r_ = np.array([.046, .040, .023, .019, .022, .036, .050]) * L / .6; y = (float(ic_yuk(np.array([x]), np.array([z]))[0]) if rho < 2 else float(yer(x, z))) + .035; kemik_boru('ana', q + [x, y, z], r_, 6, (R.uniform(.85, 1.05),) * 3)
    x, z = kut(262, 3.75) # yarım göğüs kafesi, kayaya yarı gömülü
    for i in range(6): t = np.linspace(0, 1, 6); b = .46 - .03 * abs(i - 2.5); P = np.stack([(i - 2.5) * .115 + .02 * np.sin(t * 5), b * np.sin(t * 2.2) - .03, -b * .82 * np.cos(t * 2.2)], 1); kemik_boru('ana', don3(P, 62, .10, 0) + [x, float(yer(x, z)), z], np.array([.016, .015, .014, .012, .010, .005]), 5, (R.uniform(.8, 1.0),) * 3)
    def geyik(p, yn, egim, yan, s): # düşmüş geyik boynuzu
        t = np.linspace(0, 1, 6); ana = np.stack([.10 * np.sin(t * 3), .22 * np.sin(t * 2.4), -.92 * t], 1) * s; koyuk = lambda P, r_, k: (lambda q: H_.ekle('ana', don3(q[0], yn, egim, yan) + p, q[1], q[2], 0, (1.12, .98, .80), 0., don3(q[3], yn, egim, yan)))(boru(P, r_, k, 0, .55, R.random(), 0, (.5, .5))); koyuk(ana, np.linspace(.034, .012, 6) * s, 5)
        for q, b, d in ((.10, .26, (.55, .8, -.35)), (.34, .30, (-.35, .95, -.30)), (.60, .27, (.5, .85, -.35)), (.82, .20, (-.5, .75, -.45))): o = np.array([np.interp(q, t, ana[:, j]) for j in range(3)]); d = birim(np.array(d)); tt = np.linspace(0, 1, 4); koyuk(o + d * (tt * b * s)[:, None] + np.array([0, .05, 0]) * (tt ** 2)[:, None] * s, np.linspace(.019, .004, 4) * s, 4)
    x, z = kut(247, 2.95); geyik(np.array([x, YUK(x, z) + .03, z]), 330, .12, .5, 1.05); x, z = kut(98, 3.7); geyik(np.array([x, float(yer(x, z)) + .05, z]), 215, 0., -.9, .9)
def ganimet():
    def kilic(p, yn, egim, yan, bur=0., s=1.):
        n = 9; t = np.linspace(0, 1, n); V, U = [], []
        for i in range(n):
            for j, x in enumerate((-.5, 0, .5)): bk = bur * max(0, t[i] - .35) ** 2; V.append([x * .15 * s, .012 * s * (1 - 4 * x * x) - bk * 1.0 * s, (t[i] - .5) * 1.0 * s]); U.append([x + .5, t[i]])
        V = np.array(V); f = np.concatenate([[[i * 3 + j, i * 3 + j + 1, (i + 1) * 3 + j], [i * 3 + j + 1, (i + 1) * 3 + j + 1, (i + 1) * 3 + j]] for i in range(n - 1) for j in range(2)]); V = don3(V, yn, egim, yan) + p; H_.ekle('anaK', V, f[:, ::-1], hucre('kilic', U), 4, (1, 1, 1), 0., None, None, False)
    x, z = kut(176, 3.05); kilic(np.array([x, YUK(x, z) + .16, z]), 196, .95, .3, .10, 1.05); x, z = kut(232, 2.85); kilic(np.array([x, YUK(x, z) + .045, z]), 100, .06, .1, .30, 1.0); x, z = kut(120, 2.95); kilic(np.array([x, YUK(x, z) + .06, z]), 40, -.10, -.2, .22, .95)
    # yanık kalkan: halkanın dışına yaslanmış, yüzü başlık kamerasına (güneye)
    x, z = kut(191, 3.42); o = np.array([x, float(yer(x, z)) + .40, z]); n, m = 6, 7; X, Y = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, m)); V = np.stack([X.ravel() * .62, -Y.ravel() * .93, .16 * X.ravel() ** 2 * 1.0], 1); U = np.stack([X.ravel() + .5, Y.ravel() + .5], 1); F = np.concatenate([[[j * n + i, j * n + i + 1, (j + 1) * n + i], [j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i]] for j in range(m - 1) for i in range(n - 1)]); V2 = don3(V, 188 + 180, .34, .22) + o; H_.ekle('anaK', V2, F, hucre('kalkan', U), 4, (1.05, 1.05, 1.05), 0., None, None, True)
# ---------------------------------------------------------------- hikâye: açılış filminin izleri
def yum_profil(v): t = (1 - np.asarray(v, float)) * math.pi; y = .5 + .5 * np.cos(t); r_ = np.sin(t) * (.375 - .055 * np.cos(t) + .012 * np.cos(2 * t)); return r_ * 1.5 * .98, y * 1.5
def kabuk(grup, p, yn, egim, yan, ust, tohum, k=26, m=4, dis=(1, 1, 1), ic_=(1, 1, 1)):
    """yumurtanın alt yarısı: kırık kenar; dış pullu, iç sedef"""
    q = np.random.default_rng(tohum); a = np.arange(k + 1) / k * 2 * math.pi; ke = ust + .075 * np.sin(a * 1 + q.uniform(0, 6)) + .055 * np.sin(a * 3 + q.uniform(0, 6)) + .026 * np.append(q.normal(size=k), 0); ke[-1] = ke[0]; V, U = [], []
    for i in range(m + 1): v = ke * (i / m) ** .8; r_, y = yum_profil(np.maximum(v, .002)); V.append(np.stack([np.sin(a) * r_, y, -np.cos(a) * r_], 1)); U.append(np.stack([np.abs((np.arange(k + 1) / k * 4) % 2 - 1), 1 - np.clip(v / .62, 0, 1)], 1))
    V, U = np.concatenate(V), np.concatenate(U); F = np.concatenate([[[i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j], [i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j]] for i in range(m) for j in range(k)]); f = yuzN(V, F); c = V[F].mean(1) - [0, .7, 0]; F = np.where(((f * c).sum(1) < 0)[:, None], F[:, ::-1], F); N0 = koseN(V, F); W = V - N0 * .022; w = lambda v: don3(v - [0, .30, 0], yn, egim, yan) + [0, .30, 0] + p; H_.ekle(grup, w(V), F, hucre('kabukdis', U), 4, dis, 0., don3(N0, yn, egim, yan)); H_.ekle(grup, w(W), F[:, ::-1], hucre('kabukic', U), 4, ic_, 0., don3(-N0, yn, egim, yan)); o, e = m * (k + 1), len(V); B = np.concatenate([V[o:], W[o:]]); j = np.arange(k); f = np.concatenate([np.stack([j, j + 1, j + k + 1], 1), np.stack([j + 1, j + k + 2, j + k + 1], 1)]); H_.ekle(grup, w(B), np.concatenate([f, f[:, ::-1]]), hucre('kabukic', np.tile([[.5, .5]], (len(B), 1))), 4, (1.3, 1.2, 1.05), 0.)
def kirik(grup, p, yn, egim, yan, a0, v0, b, tohum):
    """kabuk parçası: küçük, bombeli"""
    q = np.random.default_rng(tohum); m = 3; A, W = np.meshgrid(np.linspace(-1, 1, m), np.linspace(-1, 1, m)); A = A + q.normal(0, .18, A.shape); W = W + q.normal(0, .18, A.shape); r_, y = yum_profil(np.clip(v0 + W * b * .30, .02, .98)); a = a0 + A * b / np.maximum(r_, .15) * .5; V = np.stack([np.sin(a) * r_, y, -np.cos(a) * r_], -1).reshape(-1, 3); n0 = birim(V.mean(0) - [0, .70, 0]); V = V - V.mean(0); up = np.array([0, 1., 0]); ax = np.cross(n0, up); s_, c_ = np.linalg.norm(ax), n0 @ up; ax = ax / max(s_, 1e-6); V = V * c_ + np.cross(ax, V) * s_ + ax * (V @ ax)[:, None] * (1 - c_); U = np.stack([A.ravel() * .22 + .5, W.ravel() * .22 + .5], 1); F = np.array([[j * m + i, j * m + i + 1, (j + 1) * m + i] for j in range(m - 1) for i in range(m - 1)] + [[j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i] for j in range(m - 1) for i in range(m - 1)]); F = np.where(yuzN(V, F)[:, 1:2] < 0, F[:, ::-1], F); w = lambda v: don3(v, yn, egim, yan) + p; H_.ekle(grup, w(V), F, hucre('kabukdis', U), 4, (1, 1, 1)); H_.ekle(grup, w(V - koseN(V, F) * .018), F[:, ::-1], hucre('kabukic', U), 4, (1, 1, 1))
def hikaye():
    x, z = kut(CUKUR[3], CUK_R); kabuk('hikaye', np.array([x, float(ic_yuk(np.array([x]), np.array([z]))[0]) - .02, z]), 20, .34, -.26, .36, 5)
    for i, (a, rho, s) in enumerate(((172, .50, .22), (205, .62, .17), (150, 1.55, .24), (226, 1.62, .16), (178, .10, .13), (14, 1.35, .20), (6, 3.0, .15), (18, 4.5, .20))): x, z = kut(a, rho); y = float(ic_yuk(np.array([x]), np.array([z]))[0]) if rho < 2 else float(yer(x, z)); s0 = 1 if i % 3 else math.pi; kirik('hikaye', np.array([x, y + .05, z]), R.uniform(0, 360), s0 + R.normal(0, .25) if i % 3 == 0 else R.normal(0, .25), R.normal(0, .2), R.uniform(0, 6), R.uniform(.35, .75), s, 40 + i)
    # flama: kırık mızrak sapı kenardaki çatlağa saplı
    x, z = -1.75, -5.55; y0 = float(yer(x, z)); t = np.linspace(0, 1, 5); eg = np.array([-.13, 1., .06]); P = np.array([x, y0 - .12, z]) + eg * (t * 2.05)[:, None]; V, F, U, Nn, m = boru(P, np.linspace(.021, .016, 5), 5, 0, .8, .3, 0, (None, 2.2)); H_.ekle('hikaye', V, F, U, 0, (.80, .68, .52), 0., Nn); n, m = 9, 4; X, Y = np.meshgrid(np.linspace(0, 1, n), np.linspace(-.5, .5, m)); ust = P[-1] - eg * .10; V = np.stack([X.ravel() * .78, -Y.ravel() * .52 - .26, 0 * X.ravel()], 1); V = don3(V, 28) + ust; F = np.concatenate([[[j * n + i, (j + 1) * n + i, j * n + i + 1], [j * n + i + 1, (j + 1) * n + i, (j + 1) * n + i + 1]] for j in range(m - 1) for i in range(n - 1)]); H_.ekle('hikayeK', V, F, hucre('flama', np.stack([X.ravel(), Y.ravel() + .5], 1)), 4, (.72, .70, .72), .50 + .50 * X.ravel(), None, None, False) # sal .5'ten büyükse kumaş: u ile dalgalanır
    # kanca ve kesik halat: kenara takılı. kn: kayanın aşağı kırıldığı yer (arazi yeniden pişince kenar da kayar)
    zz = np.arange(-5, -22, -.05); yy = yer(np.full(len(zz), .62), zz); kn = float(zz[np.argmax((yy < -.10) | ~np.isfinite(yy))]); print('çıkıntının kenarı z =', round(kn, 2)); kz = kn + 6.30
    hx, hz = .62, -6.35 + kz; hy = float(yer(hx, hz)); o = np.array([hx, hy + .06, hz]); dr = lambda P, r_, k, c=(1, 1, 1): (lambda q: H_.ekle('hikaye', q[0], q[1], hucre('demir', np.stack([abs((q[2][:, 0] * 2) % 2 - 1), np.clip((q[2][:, 1] - .008) / .484, 0, 1)], 1)), 4, c, 0., q[3]))(boru(P, np.asarray(r_), k, 0, 1, 0, 0, (.8, 1.5))); ek = birim(np.array([.18, .04, 1.])); dr(o + ek * np.linspace(-.22, .20, 3)[:, None], [.017, .017, .017], 5)
    for a in (0, 90, 180, 270): d = birim(np.cross(ek, [math.cos(a * D2), math.sin(a * D2), 0])); t = np.linspace(0, 1, 6); b = .19; P = o + ek * .19 + d * (b * np.sin(t * 2.5))[:, None] - ek * (b * 1.05 * (1 - np.cos(t * 2.5)) * .62)[:, None]; P[:, 1] = np.maximum(P[:, 1], yer(P[:, 0], P[:, 2]) + .008); dr(P, np.linspace(.015, .005, 6), 4)
    rz = [(.58, -6.58), (.50, -6.95), (.60, -7.35), (.50, -7.75), (.44, -8.1), (.40, -8.5)]; P = np.array([[a, max(float(yer(a, b + kz)), -9) + .03, b + kz] for a, b in rz]); P = np.concatenate([[o - ek * .22], P]); V, F, U, Nn, m = boru(P, np.full(len(P), .017), 5, 0, 1, 0, 0, (None, 1.)); H_.ekle('hikaye', V, F, hucre('ip', np.stack([np.clip((U[:, 1] - .008) / .484, 0, 1), (U[:, 0] * max(2 * math.pi * .017 / .34, .3) / .30 * .96) % 1.0001], 1)), 4, (1, 1, 1), 0., Nn)
    c = [(.95, -6.0), (1.22, -5.72), (1.55, -5.80), (1.62, -6.05), (1.40, -6.20), (1.18, -6.05), (1.36, -5.78), (1.80, -5.50), (2.05, -5.30)]; P = np.array([[a, float(yer(a, b + kz)) + .020 + .016 * (i in (6, 7)), b + kz] for i, (a, b) in enumerate(c)]); V, F, U, Nn, m = boru(P, np.full(len(P), .017), 4, 0, 1, 0, 0, (1.4, 1.4)); H_.ekle('hikaye', V, F, hucre('ip', np.stack([np.clip((U[:, 1] - .008) / .484, 0, 1), (U[:, 0] * .3 / .30) % 1.0001], 1)), 4, (1, 1, 1), 0., Nn) # yerde kalan kesik parça
    # söndürülmüş meşale
    x, z = kut(28, 4.35); y = float(yer(x, z)); d = np.array([math.sin(1.9), 0, -math.cos(1.9)]); P = np.array([x, y + .032, z]) + d * np.array([-.36, -.1, .16, .24])[:, None]; V, F, U, Nn, m = boru(P, np.array([.017, .019, .021, .022]), 5, 1, 1, .1, 0, (.6, None)); H_.ekle('hikaye', V, F, U, 0, (.9, .8, .7), 0., Nn); P = np.array([x, y + .046, z]) + d * np.array([.16, .22, .32, .40])[:, None]; V, F, U, Nn, m = boru(P, np.array([.030, .046, .046, .024]), 6, 0, 1, 0, 0, (.3, .5)); H_.ekle('hikaye', V, F, hucre('bez', np.stack([abs((U[:, 0] * 3) % 2 - 1), np.clip((U[:, 1] - .008) / .484, 0, 1)], 1)), 4, (1, 1, 1), 0., Nn)
# ---------------------------------------------------------------- yer resimleri: kayaya serilen ince yüzeyler (saydam). renk alfayla; 'is' çarpan gibi koyulaştırır
def serme(grup, ad, x, z, yn, en, boy, renk=(1, 1, 1), n=5, m=5, pay=.012, kat=5): X, Y = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, m)); c, s = math.cos(yn * D2), math.sin(yn * D2); px, pz = X.ravel() * en, Y.ravel() * boy; V = np.stack([x + px * c - pz * s, 0 * px, z + px * s + pz * c], 1); V[:, 1] = yer(V[:, 0], V[:, 2]) + pay; U = np.stack([X.ravel() + .5, Y.ravel() + .5], 1); F = np.concatenate([[[j * n + i, (j + 1) * n + i, j * n + i + 1], [j * n + i + 1, (j + 1) * n + i, (j + 1) * n + i + 1]] for j in range(m - 1) for i in range(n - 1)]); H_.ekle(grup, V, F, hucre(ad, U, YER5), kat, renk, 0., np.tile([0, 1., 0], (len(V), 1)), None, False)
def yerler():
    serme('yer', 'isli', 0, 0, 25, 9.6, 9.6, (1, 1, 1), 13, 13, .010); serme('yer', 'isli', 4.4, -3.2, 140, 4.2, 3.4, (1, 1, 1), 5, 5, .012); serme('yer', 'isli', -3.6, 3.2, 70, 3.6, 3.8, (1, 1, 1), 5, 5, .012)
    a = GEDIK; x, z = kut(a, 3.35); serme('yerH', 'surume', x, z, a, 1.35, 2.7, (1, 1, 1), 5, 9, .020); x, z = kut(a - 1.5, 5.25); serme('yerH', 'surume', x, z, a - 4, 1.25, 2.6, (.95, .95, .95), 5, 9, .020)
    for (x, z, yn) in ((1.05, 4.55, -20), (.30, 5.35, -14), (1.62, 3.85, 200), (2.5, -3.3, 60), (1.3, -5.0, 5)): serme('yerH', 'iz', x, z, yn, 1.0, 1.0, (1, 1, 1), 4, 4, .018)
# ---------------------------------------------------------------- kurtarılan yumurtaların kabukları (n: 0-4)
def yavru_kabuk():
    for i, q in enumerate(CUKUR): x, z = kut(q, CUK_R); p = np.array([x, float(ic_yuk(np.array([x]), np.array([z]))[0]) - .02, z]); kabuk(f'y{i}', p, q + 140, .16, .12 * (-1) ** i, .33, 60 + i, 14, 4); a = q + 60; x2, z2 = kut(q, CUK_R + .1); kirik(f'y{i}', np.array([x2 + .42 * math.sin(a), p[1] + .14, z2 - .42 * math.cos(a)]), 40 * i, .2, .1, i, .6, .2, 80 + i)
# ---------------------------------------------------------------- uzak düzey: 3 bin üçgen
def uzak():
    n = 0
    for (P, rr), y, t in YOLLAR:
        if t == 0 or R.random() < .60: k = 4 if t == 0 else 3; ix = [0, len(P) // 2, len(P) - 1]; V, F, U, Nn, m = boru(P[ix], rr[ix] * 1.05, k, y, 1., 0, 0, (None, .3)); H_.ekle('uzak', V, F, U, 0, ton(.9), 0., Nn); n += len(F)
    for q in H_.g['ana']: # iç dolgu ve keçe seyrek değil, olduğu gibi az; ötekiler atlanır
        if q['kat'][0] in (1, 2): H_.g['uzak'].append(q); n += len(q['F'])
    print('uzak', n)
# ---------------------------------------------------------------- gölgeleme, yazma
def golgele():
    """köşe başına göğe açıklık: bütün opak parçalar + kaya; ince uçlar kendine takılmasın"""
    VV, FF, b = [Z_['V']], [Z_['F']], len(Z_['V'])
    for a in ('ana', 'hikaye'):
        for q in H_.g[a]: VV.append(q['V']); FF.append(q['F'] + b); b += len(q['V'])
    for q in H_.g['anaK']:
        if q['gol']: VV.append(q['V']); FF.append(q['F'] + b); b += len(q['V'])
    I = Isin(np.concatenate(VV), np.concatenate(FF)); D = yarikure(40)
    for a, L in H_.g.items():
        V, Nn = np.concatenate([q['V'] for q in L]), birim(np.concatenate([q['N'] for q in L])); 
        if a.startswith('yer'): Nn = np.tile([0, 1., 0], (len(V), 1))
        T, B = cerceve(Nn); O = V + Nn * .012; k = np.zeros(len(V)); f = np.random.default_rng(4).random(len(V)) * 6.283
        for d in D: c, s = np.cos(f), np.sin(f); x, z = d[0] * c - d[1] * s, d[0] * s + d[1] * c; w = T * x[:, None] + B * z[:, None] + Nn * d[2]; h = I.vur(O, w, 2.2); k += np.where(h[0] >= 0, np.clip(h[3] / 2.2, 0, 1) ** .6 * .85, 1.)
        k = k / len(D); o = 0
        for q in L: n = len(q['V']); q['ao'] = k[o:o + n]; o += n
def ayikla():
    """dalların altında, keçenin içinde kalıp hiçbir yerden görünmeyen üçgenleri at"""
    VV, FF, b = [Z_['V']], [Z_['F']], len(Z_['V'])
    for a in ('ana', 'hikaye'):
        for q in H_.g[a]: VV.append(q['V']); FF.append(q['F'] + b); b += len(q['V'])
    I = Isin(np.concatenate(VV), np.concatenate(FF)); D = yarikure(30); n0 = n1 = 0
    for a in ('ana', 'hikaye'):
        for q in H_.g[a]:
            V, F = q['V'], q['F']; n = birim(yuzN(V, F)); gor = np.zeros(len(F), bool); T, B = cerceve(n)
            for w in ((1/3, 1/3, 1/3), (.7, .15, .15), (.15, .7, .15), (.15, .15, .7)):
                O = (V[F] * np.array(w)[None, :, None]).sum(1) + n * .004
                for d in D: gor |= I.vur(O, T * d[0] + B * d[1] + n * d[2], 2.6)[0] < 0
            n0 += len(F); n1 += gor.sum(); F = F[gor]; u, i = np.unique(F.ravel(), return_inverse=True); q['F'] = i.reshape(F.shape)
            for k in ('V', 'uv', 'kat', 'renk', 'sal', 'N', 'ao'): q[k] = q[k][u] if q[k] is not None else None
    print('ayıkla', n0, '->', n1)
KUTU = 16.
def yaz():
    B = dict(kutu=KUTU, uv=4096, yer=YER, sinir=dict(r=7.5), cukur=[[*kut(q, CUK_R)] for q in CUKUR], grup={}, sayi={}); P, Q, U, C, F, b, f0 = [], [], [], [], [], 0, 0
    for a in ('hikaye', 'ana', 'y0', 'y1', 'y2', 'y3', 'y4', 'anaK', 'hikayeK', 'yer', 'yerH', 'uzak'): # sıra önemli: açılış = hikaye + ana, n yavru = ana + y0..; hepsi bitişik, tek çizim
        o = H_.topla(a)
        if not len(o['F']): continue
        V = o['V']; assert abs(V).max() < KUTU, (a, abs(V).max()); P.append(np.concatenate([(V / KUTU * 32767).round(), (np.clip(o['sal'], 0, 1) * 32767).round()[:, None]], 1).astype('i2')); Q.append(np.concatenate([(birim(o['N']) * 127).round(), o['kat'][:, None]], 1).astype('i1')); U.append((o['uv'] * 4096).round().clip(-32768, 32767).astype('i2')); C.append(np.concatenate([(np.clip(o['renk'], 0, 2) * 127.5).round(), (np.clip(np.nan_to_num(o['ao'], nan=1.), 0, 1) * 255).round()[:, None]], 1).astype('u1')); f = o['F'] + b; F.append(f); b += len(V); B['grup'][a] = [f0, len(f) * 3]; B['sayi'][a] = len(f); f0 += len(f) * 3
    F = np.concatenate(F).ravel(); assert b < 65536, b; Yx = [[float(x), float(ic_yuk(np.array([x]), np.array([z]))[0]), float(z)] for x, z in B['cukur']]; B['cukur'] = [[round(v, 4) for v in q] for q in Yx]; kkv.yaz(OYUN + 'veri/yuva.kkv', B, fark=('i',), p=np.concatenate(P), n=np.concatenate(Q), u=np.concatenate(U), c=np.concatenate(C), i=F.astype('u2')); print('yuva.kkv', os.path.getsize(OYUN + 'veri/yuva.kkv') // 1024, 'KB, köşe', b, B['sayi'], 'yakın toplam', sum(v for k, v in B['sayi'].items() if k in ('ana', 'anaK', 'hikaye', 'hikayeK', 'yer', 'yerH')))
def dokular():
    from PIL import Image
    R_, E = [], []; bos = lambda: dict(renk=np.full((N, N, 3), .2), yon=np.zeros((N, N, 2)), oyuk=np.ones((N, N)), ort=np.ones((N, N)))
    for i, a in enumerate(('kabuk', 'orgu', 'dolgu', 'kart', 'esya', 'yer')):
        y = CALISMA + 'k_' + a + '.npz'; o = np.load(y) if os.path.exists(y) else bos(); c = np.asarray(o['renk'], float); w = o['ort']
        if i >= 3: # örtülü katmanlar: boş piksellere komşu renk taşınır, b kanalı örtü olur; oyuk rengin içinde
            from scipy.ndimage import distance_transform_edt
            c = c * (.35 + .65 * o['oyuk'])[..., None] if a != 'esya' else c; d, ix = distance_transform_edt(w < .25, return_indices=True); c = c[ix[0], ix[1]]; yn = o['yon'][ix[0], ix[1]]; b = w
        else: yn = o['yon']; b = o['oyuk']
        R_.append(srgb(np.clip(c, 0, 1))); E.append(np.concatenate([yn * .5 + .5, np.asarray(b)[..., None]], 2))
    for ad, L in (('yuva_renk', R_), ('yuva_ek', E)): Image.fromarray((np.clip(np.concatenate(L, 0), 0, 1) * 255 + .5).astype('u1')).save(OYUN + 'veri/' + ad + '.png', optimize=True); print(ad, os.path.getsize(OYUN + 'veri/' + ad + '.png') // 1024, 'KB')
if __name__ == '__main__':
    t = time.time(); halka(); ic(); bitki(); kemikler(); ganimet(); hikaye(); yerler(); yavru_kabuk(); uzak(); print(round(time.time() - t, 1), 's'); golgele(); ayikla(); yaz(); dokular(); print(round(time.time() - t, 1), 's')
