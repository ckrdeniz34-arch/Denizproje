"""Yapı kiti çekirdeği: taş örgülü kabuklar (duvar, kule, çatı, döşeme), katı süs parçaları, derzlerden kırılma, gök açıklığı, .kkv yazma.
Eksenler oyununki: ön -Z, sağ +X, yukarı +Y, metre; köken = yapının yerdeki ortası.
Kabuk: U x V düğümlü iki yüzey (dış O, iç I). Dışarıdan bakınca u sağa, v yukarı büyür. Satırlar (V) taş sıralarına oturur; her satır derzlerden bloklara bölünür, bloklar parçalara dağılır."""
import os, sys, json, math, numpy as np
BU = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(BU)); VERI = KOK + '/veri/'; S = '/tmp/claude-0/s/783266936784/scratchpad/ej/yapi/'; sys.path.insert(0, KOK + '/atolye')
KAT = ['blok', 'moloz', 'arduvaz', 'padavra', 'saz', 'tahta', 'siva', 'kesme', 'demir', 'ic']; KNO = {k: i for i, k in enumerate(KAT)}
KARO = dict(blok=9.6, moloz=9.6, arduvaz=6.0, padavra=4.8, saz=6.0, tahta=4.8, siva=7.2, kesme=4.8, demir=4.8, ic=6.0)
DERZ = json.load(open(BU + '/derz.json')) if os.path.exists(BU + '/derz.json') else {}
GRUP = dict(yok=0, cati=1, hurdic=2, sancak=3, doner=4, kapi=5, mazgal=6, yigin=7)
YOG = dict(blok=2.4, moloz=2.2, arduvaz=.9, padavra=.6, saz=.25, tahta=.6, siva=1.1, kesme=2.4, demir=3., ic=2.2)  # ton/m3
YANICI = dict(saz=250, padavra=190, tahta=130, siva=40, blok=0, moloz=0, arduvaz=0, kesme=0, demir=0, ic=0)
a3 = lambda *x: np.array(x, float)
def bir(v): v = np.asarray(v, float); return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)
def yon(f): return a3(math.sin(f), 0, -math.cos(f))  # saat yönünde kuzeyden açı -> yön
def cerceve(o, ex, ey): ex = bir(ex); ez = bir(np.cross(ex, ey)); ey = np.cross(ez, ex); return (np.asarray(o, float), np.stack([ex, ey, ez], 1))  # sütunlar: sağ, yukarı, dışarı
def dik(o=(0, 0, 0), f=0.): return cerceve(o, -a3(math.cos(f), 0, math.sin(f)), (0, 1, 0))  # f yönüne bakan düşey çerçeve (dışarı = f)
def git(F, x, y, z=0): return (F[0] + F[1] @ a3(x, y, z), F[1])
def don(F, eksen, aci):  # çerçeveyi kendi ekseni (0 sağ, 1 yukarı, 2 dışarı) çevresinde döndür
    c, s = math.cos(aci), math.sin(aci); R = np.eye(3); i, j = [(1, 2), (2, 0), (0, 1)][eksen]; R[i, i] = c; R[i, j] = -s; R[j, i] = s; R[j, j] = c; return (F[0], F[1] @ R)
def mal(kat, uo=0., vo=0., us=1., dik=False, serit=None, renk=1., ton=0., yan=None): return dict(kat=kat, uo=uo, vo=vo, us=us, dik=dik, serit=serit, renk=renk, ton=ton + (yan * 1000 if yan is not None else 0))  # yan (yanıcılık 0-255) ton'un içinde taşınır
def M(m): return m if isinstance(m, dict) else mal(m)
def aralik_cikar(a, b, L):  # [a,b] - L aralıkları
    o = [(a, b)]
    for c, d in L:
        n = []
        for x, y in o:
            if d <= x + 1e-6 or c >= y - 1e-6: n.append((x, y)); continue
            if c > x + 1e-6: n.append((x, c))
            if d < y - 1e-6: n.append((d, y))
        o = n
    return o
def satir(h, adim, kritik=(), y0=0.):  # y0..h arası satırlar; kritik kotlar satır sınırı olur, onlara çok yakın düşen ara satırlar silinir
    V = [y0, h] if adim is None or adim > 90 else [y0 + i * adim for i in range(int(math.ceil((h - y0) / adim - 1e-6)))] + [h]; K = sorted({round(float(k), 4) for k in kritik if y0 + .05 < k < h - .05}); K = [k for i, k in enumerate(K) if i == 0 or k - K[i - 1] > .02]; pay = min((adim or 9.) * .34, 1.6) if adim and adim <= 90 else 0.; V = [v for v in V if v in (y0, h) or all(abs(v - k) > pay for k in K)] + K; V = sorted(V); return np.array([v for i, v in enumerate(V) if i == 0 or v - V[i - 1] > 1e-3])
class Yol:
    """yatay kesit: köşeler (x, z) dışarıdan bakınca soldan sağa (kuzey yukarıda haritada saat yönünün tersi). pah: köşe kırma (m)"""
    def __init__(y, p, kapali=True, pah=0., ekle=None):
        p = [a3(a, 0, b) for a, b in p]; n = len(p); q, ph = [], []
        for i in range(n):
            if pah and (kapali or 0 < i < n - 1): a, b, c = p[i - 1], p[i], p[(i + 1) % n]; ph += [len(q)]; q += [b + bir(a - b) * pah, b + bir(c - b) * pah]
            else: q.append(p[i])
        if ekle:  # uzun kenarları böl
            w = []; ph2 = []
            for i in range(len(q) - (0 if kapali else 1)):
                if i in ph: ph2.append(len(w))
                a, b = q[i], q[(i + 1) % len(q)]; L = np.linalg.norm(b - a); k = max(1, int(round(L / ekle))) if i not in ph else 1; w += [a + (b - a) * t / k for t in range(k)]
            if not kapali: w.append(q[-1])
            q, ph = w, ph2
        if kapali: q.append(q[0])
        y.p = np.array(q); y.kapali = kapali; y.pah = set(ph); d = np.diff(y.p, axis=0); y.L = np.linalg.norm(d, axis=1); y.U = np.concatenate([[0], np.cumsum(y.L)]); d /= y.L[:, None]; y.nseg = np.cross(d, [0, 1, 0]); n = len(y.nseg); y.m = np.zeros_like(y.p)
        for i in range(n + 1):
            a = y.nseg[i - 1] if (i > 0 or kapali) else y.nseg[0]; b = y.nseg[i % n] if (i < n or kapali) else y.nseg[-1]; k = a + b; y.m[i] = k / max(k @ a, .2)
    def yuz(y, V, disa, y0=0.):  # dışa kayma: sayı ya da f(v)
        f = disa if callable(disa) else (lambda v: disa); return np.stack([y.p + y.m * f(v) + a3(0, y0 + v, 0) for v in V], 1)
def halka(r, n, don=0.): return [(r * math.sin(-2 * math.pi * (i + .5) / n + don), -r * math.cos(-2 * math.pi * (i + .5) / n + don)) for i in range(n)]
def dortgen(hx, hz, cx=0, cz=0): return [(cx + hx, cz + hz), (cx + hx, cz - hz), (cx - hx, cz - hz), (cx - hx, cz + hz)]
class Kabuk:
    """bkz. Yapi.kabuk"""
    def bol(k, u): return min(max(int(np.searchsorted(k.U, u + 1e-7)) - 1, 0), len(k.U) - 2)
    def yer(k, u, v, w=0.):
        if k.kapali: u = u % k.U[-1]
        i = k.bol(u); j = min(max(int(np.searchsorted(k.V, v + 1e-7)) - 1, 0), len(k.V) - 2); a = (u - k.U[i]) / (k.U[i + 1] - k.U[i]); b = (v - k.V[j]) / (k.V[j + 1] - k.V[j]); f = lambda G: (G[i, j] * (1 - a) + G[i + 1, j] * a) * (1 - b) + (G[i, j + 1] * (1 - a) + G[i + 1, j + 1] * a) * b; o = f(k.O); return o + (f(k.I) - o) * w / k.T if w else o
    def cer(k, u, v, w=0.):  # yüzeye oturan çerçeve (sağ, yukarı, dışarı)
        e = .02; u0, u1 = (u - e, u + e) if k.kapali else (max(k.U[0], u - e), min(k.U[-1], u + e)); v0, v1 = max(k.V[0], v - e), min(k.V[-1], v + e); return cerceve(k.yer(u, v, w), k.yer(u1, v) - k.yer(u0, v), k.yer(u, v1) - k.yer(u, v0))
class Yapi:
    def __init__(s, ad, d=0, tohum=None):
        s.ad, s.d = ad, d; s.r = np.random.default_rng(abs(hash_(ad)) % 2**31 if tohum is None else tohum); s.kab, s.kat = [], []; s.carp, s.durak, s.balista, s.ates, s.duman, s.isik = [], [], [], [], [], []; s.F = []; s.parca = dict(duvar=1); s.kutuk = None; s.yigin = None; s.boy_ref = None; s.bilgi = {}
    # ---------------------------------------------------------------- kabuk
    def kabuk(s, O, I, U, V, dis='blok', ic=None, kesik='ic', ust=None, delik=(), nis=(), kume='duvar', grup=0, kapali=False, pah=(), ic_gor=False, alt_gor=False, ust_gor=True, uc=(True, True), bag=None, blok=1.1, satir_us=None, yumusak=38, yuzluk=0, sinif='ana', yan=None, en_az=.3):
        """O, I: (nu, nv, 3) dış ve iç düğümler. delik: (u0,u1,v0,v1) tam delik. nis: (u0,u1,v0,v1,derin,malzeme,e) oyuk: ön yüzü derinde. ust: üst yüzün malzemesi. kume: parça kümesi, bag: hep aynı parça adı (ya da 'sabit').
        yuzluk: dökülebilecek yüz taşı öbeği sayısı. satir_us: satır başına u ölçeği (külah)."""
        k = Kabuk(); k.O, k.I, k.U, k.V = np.asarray(O, float), np.asarray(I, float), np.asarray(U, float), np.asarray(V, float); k.T = float(np.median(np.linalg.norm(k.O - k.I, axis=-1))); k.dis, k.ic, k.kesik = M(dis), M(ic or dis), M(kesik); k.ust = M(ust) if ust else k.dis; k.delik = list(delik); k.nis = list(nis); k.kume, k.grup, k.kapali, k.pah = kume, GRUP[grup] if isinstance(grup, str) else grup, kapali, set(pah); k.ic_gor, k.alt_gor, k.ust_gor, k.uc, k.bag, k.blok, k.satir_us, k.yum, k.yuzluk, k.sinif, k.en_az = ic_gor, alt_gor, ust_gor, uc, bag, blok, satir_us, yumusak, yuzluk, sinif, en_az; k.yan = yan; s.kab.append(k); k.no = len(s.kab) - 1; s._normal(k); return k
    def _normal(s, k):  # hücre köşe normalleri: pahlar komşu yüzden alır, yuvarlaklar yumuşar
        a = k.O[1:, :-1] - k.O[:-1, :-1]; b = k.O[:-1, 1:] - k.O[:-1, :-1]; a2 = k.O[1:, 1:] - k.O[:-1, 1:]; b2 = k.O[1:, 1:] - k.O[1:, :-1]; N = bir(np.cross(a + a2, b + b2)); nu, nv = N.shape[:2]; k.N = N; K = np.zeros((nu, nv, 2, 2, 3)); c = math.cos(math.radians(k.yum))
        for i in range(nu):
            for p in (0, 1):
                i2 = i + (1 if p else -1); i2 = i2 % nu if k.kapali else i2; var = 0 <= i2 < nu
                for q in (0, 1):
                    T = N[i].copy()
                    if i in k.pah: T = N[i2].copy() if var else T
                    elif var and i2 not in k.pah: m = (N[i] * N[i2]).sum(-1) > c; T = np.where(m[:, None], N[i] + N[i2], T)
                    Tt = T.copy(); sh = np.roll(T, -1 if q else 1, 0); m = (bir(T) * bir(sh)).sum(-1) > c; m[-1 if q else 0] = False; K[i, :, p, q] = bir(np.where(m[:, None], T + sh, Tt))
        k.K = K
    def _bloklar(s, k):  # satır satır: [(ua, ub, [(w0, w1, birim)])]
        B = []; u0, u1 = k.U[0], k.U[-1]; tekst = DERZ.get(k.dis['kat']); T = k.T; dok = []
        for j in range(len(k.V) - 1):
            v0, v1 = k.V[j], k.V[j + 1]; vm = (v0 + v1) / 2; bos = [(a, b) for a, b, c, d in k.delik if c < vm < d]; dolu = aralik_cikar(u0, u1, bos); ns = [(a, b, w, m, e) for a, b, c, d, w, m, e in [tuple(q) + (0,) * (7 - len(q)) for q in k.nis] if c < vm < d]; R = []
            if s.d == 0 and k.blok:
                if tekst and not k.dis['dik']:
                    kr = tekst['karo']; sr = int(math.floor((v0 + k.dis['vo'] + .02) / tekst['sira'])) % len(tekst['x']); X = np.array(tekst['x'][sr]); us = k.dis['us']; a = u0 * us + k.dis['uo']; b = u1 * us + k.dis['uo']; X = np.concatenate([X + kr * q for q in range(int(math.floor(a / kr)) - 1, int(math.ceil(b / kr)) + 1)]); X = (X - k.dis['uo']) / us
                else: n = max(1, int(round((u1 - u0) / k.blok))); X = u0 + (np.arange(1, n) + .5 * (j % 2) - .25 + s.r.uniform(-.18, .18, n - 1)) * (u1 - u0) / n
            else: X = np.zeros(0)
            for a, b in dolu:
                kes = [(p, q, w, m, e) for p, q, w, m, e in ns if p < b - 1e-6 and q > a + 1e-6]; sn = sorted({a, b} | {x for p, q, *_ in kes for x in (max(p, a), min(q, b))})
                for x0, x1 in zip(sn[:-1], sn[1:]):
                    if x1 - x0 < 1e-5: continue
                    ni = next((n for n in kes if n[0] <= x0 + 1e-6 and n[1] >= x1 - 1e-6), None); c = [x for x in X if x0 + k.en_az < x < x1 - k.en_az]; c2 = []
                    for x in c:
                        if not c2 or x - c2[-1] > k.en_az * 1.3: c2.append(x)
                    p = [x0] + c2 + [x1]
                    for q0, q1 in zip(p[:-1], p[1:]): R.append([q0, q1, ni, None])
            B.append(R)
        if s.d == 0 and k.yuzluk:  # dökülebilecek yüz taşları: öbek öbek
            for t in range(k.yuzluk):
                j = int(s.r.integers(1, max(2, len(B) - 1)));
                if not B[j]: continue
                q = B[j][int(s.r.integers(len(B[j])))]; um = (q[0] + q[1]) / 2; ye = s.r.integers(1, 3) if len(B) > 6 else 1
                for jj in range(j, min(j + ye, len(B) - 1)):
                    yy = s.r.uniform(.7, 1.7)
                    for q in B[jj]:
                        if q[2] is None and abs((q[0] + q[1]) / 2 - um) < yy: q[3] = t
        for j, R in enumerate(B):
            for i, (a, b, ni, yz) in enumerate(R):
                w0 = ni[2] if ni else 0.; L = []; vm = (k.V[j] + k.V[j + 1]) / 2; al = (b - a) * (k.V[j + 1] - k.V[j])
                if yz is not None and T > 1.2: L.append((0., .5, s._birim(k.yer((a + b) / 2, vm, .25), al * .5 * YOG[k.dis['kat']], k.kume, k.grup, ('yuz', k.no, yz), k))); w0 = .5
                L.append((w0, T, s._birim(k.yer((a + b) / 2, vm, (w0 + T) / 2), al * (T - w0) * YOG[k.dis['kat']], k.kume, k.grup, k.bag, k, (a, b, k.V[j], k.V[j + 1], w0, T)))); R[i] = (a, b, L, ni)
        k.B = B
    def _birim(s, c, m, kume, grup, bag, k=None, kutu=None): s.birim.append(dict(c=np.asarray(c, float), m=m, kume=kume, grup=grup, bag=bag, k=k, kutu=kutu)); return len(s.birim) - 1
    # ---------------------------------------------------------------- katı parçalar: yüz listeleri
    def kati(s, Y, kume='duvar', grup=0, bag=None, sinif='ayrinti', ornek=None):
        """Y: [(P4, N4 | None, UV4, malzeme sözlüğü, e)]"""
        if not Y: return
        g = GRUP[grup] if isinstance(grup, str) else grup; P = np.concatenate([y[0] for y in Y]); lo, hi = P.min(0), P.max(0); hc = max(np.prod(np.maximum(hi - lo, .05)) * .5, .01) * YOG[KAT[Y[0][3]['_k']]]; s.kat.append(dict(Y=Y, c=(lo + hi) / 2, m=hc, kume=kume, grup=g, bag=bag, sinif=sinif, lo=lo, hi=hi, ornek=ornek))
    def _y(s, P, m, uv, N=None, e=0): m = dict(M(m)); m['_k'] = KNO[m['kat']]; return (np.asarray(P, float), None if N is None else np.asarray(N, float), np.asarray(uv, float), m, e)
    def _uv(s, m, a, b, h, ofs):  # a: uzun eksen (m), b: 0..h arası enine (m) -> karo uv
        k = KARO[m['kat']]
        if m['serit']: v0, sh = m['serit']; q = min(1., sh / max(h, 1e-4)); return np.stack([(a + ofs) / k * m['us'], (v0 + b * q) / k], -1)
        return np.stack([(a * m['us'] + m['uo'] + ofs) / k, (b + m['vo'] + ofs * .37) / k], -1)
    def kutu(s, F, c, h, m, pah=0., yuz='xXyYzZ', uzun=None, e=0, dagit=True, uvo=None):
        """F çerçevesinde kutu: c orta, h yarı boylar. yuz: çizilecek yüzler (küçük harf eksi yön). uzun: doku hangi eksen boyunca (0 1 2)"""
        o, R = F; c = np.asarray(c, float); h = np.asarray(h, float); m = M(m); uzun = int(np.argmax(h)) if uzun is None else uzun; ofs = float(s.r.uniform(0, 4.8)) if uvo is None else uvo; Y = []
        for ad in yuz:
            i = 'xyz'.index(ad.lower()); q = 1. if ad.isupper() else -1.; j, l = [(2, 1), (0, 2), (0, 1)][i]; n = np.zeros(3); n[i] = q; ij = h[j] - pah, h[l] - pah
            if uzun == l: j, l = l, j; ij = ij[::-1]
            P = []
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = np.zeros(3); p[i] = q * h[i]; p[j] = a * ij[0]; p[l] = b * ij[1]; P.append(p)
            P = np.array(P); uv = s._uv(m, P[:, j] + h[j], P[:, l] + h[l], 2 * h[l], ofs + (i * 1.37 if dagit else 0)); Y.append(s._y((P + c) @ R.T + o, m, uv, np.tile(R @ n, (4, 1)), e))
        if pah:
            for i in range(3):
                j, l = (i + 1) % 3, (i + 2) % 3
                for a in (-1, 1):
                    for b in (-1, 1):
                        if ('xyz'[j].upper() if a > 0 else 'xyz'[j]) not in yuz or ('xyz'[l].upper() if b > 0 else 'xyz'[l]) not in yuz: continue
                        P = np.zeros((4, 3)); P[:, i] = [-(h[i] - pah), h[i] - pah, h[i] - pah, -(h[i] - pah)]; P[:2, j] = a * h[j]; P[:2, l] = b * (h[l] - pah); P[2:, j] = a * (h[j] - pah); P[2:, l] = b * h[l]; na, nb_ = np.zeros(3), np.zeros(3); na[j] = a; nb_[l] = b; uv = s._uv(m, P[:, i] + h[i], np.array([0, 0, pah, pah]), 2 * h[l], ofs); Y.append(s._y((P + c) @ R.T + o, m, uv, np.stack([na, na, nb_, nb_]) @ R.T, e))
        return Y
    def prizma(s, F, cok, z0, z1, m, kapak=(True, True), pah=None, yan=True, yum=False, mk=None):
        """F'nin xy düzlemindeki çokgen (saat yönünün tersi, dışbükey ya da yıldız biçimli) dışarı (z) boyunca z0..z1. """
        o, R = F; m = M(m); mk = M(mk) if mk else m; C = np.asarray(cok, float); n = len(C); Y = []; ofs = float(s.r.uniform(0, 4.8)); t = 0.; d = np.roll(C, -1, 0) - C; L = np.linalg.norm(d, axis=1); nn = np.stack([d[:, 1], -d[:, 0]], 1) / L[:, None]
        if yan:
            for i in range(n):
                a, b = C[i], C[(i + 1) % n]; P = np.array([[*a, z1], [*a, z0], [*b, z0], [*b, z1]])[:, :]; N = np.array([[*nn[i], 0]] * 4)
                if yum: na = bir(nn[i - 1] + nn[i]) if nn[i - 1] @ nn[i] > .6 else nn[i]; nb_ = bir(nn[i] + nn[(i + 1) % n]) if nn[i] @ nn[(i + 1) % n] > .6 else nn[i]; N = np.array([[*na, 0], [*na, 0], [*nb_, 0], [*nb_, 0]])
                uv = s._uv(m, np.array([z1 - z0, 0, 0, z1 - z0]), np.array([0, 0, L[i], L[i]]), max(L[i], 1e-3), ofs + t) if m['serit'] and z1 - z0 > L[i] else s._uv(m, np.array([t, t, t + L[i], t + L[i]]), np.array([z1 - z0, 0, 0, z1 - z0]), max(z1 - z0, 1e-3), ofs); t += L[i]; Y.append(s._y(P @ R.T + o, m, uv, N @ R.T))
        lo, hi = C.min(0), C.max(0)
        for var, z, q in ((kapak[0], z1, 1), (kapak[1], z0, -1)):
            if not var: continue
            ix = list(range(n)); T = ucgenle(C)
            for a, b, c in T: P = np.array([[*C[x], z] for x in ((a, b, c, c) if q > 0 else (a, c, b, b))]); uv = s._uv(mk, P[:, 0] - lo[0], P[:, 1] - lo[1], max(hi[1] - lo[1], 1e-3), ofs); Y.append(s._y(P @ R.T + o, mk, uv, np.tile(R @ a3(0, 0, q), (4, 1))))
        return Y
    def cevir(s, F, prof, n, m, yum=True, us=1., don_=0., kapak=False):
        """prof: [(yarıçap, yükseklik)...] alttan üste; F'nin y ekseni çevresinde"""
        o, R = F; m = M(m); Y = []; p = np.asarray(prof, float); d = np.diff(p, axis=0); L = np.linalg.norm(d, axis=1); nn = np.stack([d[:, 1], -d[:, 0]], 1) / np.maximum(L, 1e-9)[:, None]; t = np.concatenate([[0], np.cumsum(L)]); ofs = float(s.r.uniform(0, 4)); nk = np.zeros((len(p), 2))
        for i in range(len(p)): a = nn[max(i - 1, 0)]; b = nn[min(i, len(nn) - 1)]; nk[i] = bir(a + b)
        rm = max(p[:, 0].max(), .01); C = [(math.sin(-2 * math.pi * i / n + don_), -math.cos(-2 * math.pi * i / n + don_)) for i in range(n + 1)]
        for j in range(len(L)):
            if L[j] < 1e-6: continue
            sert = yum is False
            for i in range(n):
                P = np.array([[C[i][0] * p[j, 0], p[j, 1], C[i][1] * p[j, 0]], [C[i + 1][0] * p[j, 0], p[j, 1], C[i + 1][1] * p[j, 0]], [C[i + 1][0] * p[j + 1, 0], p[j + 1, 1], C[i + 1][1] * p[j + 1, 0]], [C[i][0] * p[j + 1, 0], p[j + 1, 1], C[i][1] * p[j + 1, 0]]]); N = np.array([[C[a][0] * q[0], q[1], C[a][1] * q[0]] for a, q in ((i, nn[j] if sert else nk[j]), (i + 1, nn[j] if sert else nk[j]), (i + 1, nn[j] if sert else nk[j + 1]), (i, nn[j] if sert else nk[j + 1]))]); cv = 2 * math.pi * rm / n; uv = s._uv(m, np.array([i, i + 1, i + 1, i]) * cv * us, np.array([t[j], t[j], t[j + 1], t[j + 1]]), t[-1], ofs); Y.append(s._y(P @ R.T + o, m, uv, N @ R.T))
        if kapak:
            for z, r_, q in ((p[-1, 1], p[-1, 0], 1),) + (((p[0, 1], p[0, 0], -1),) if kapak == 2 else ()):
                if r_ < 1e-3: continue
                for i in range(1, n - 1): P = np.array([[C[a][0] * r_, z, C[a][1] * r_] for a in ((0, i, i + 1, i + 1) if q > 0 else (0, i + 1, i, i))]); Y.append(s._y(P @ R.T + o, m, s._uv(m, P[:, 0] + r_, P[:, 2] + r_, 2 * r_, ofs), np.tile(R @ a3(0, q, 0), (4, 1))))
        return Y
    def boru(s, P, r, m, n=6, us=1.):  # noktalar boyunca boru (r sayı ya da liste)
        P = np.asarray(P, float); k = len(P); R = np.full(k, r, float) if np.isscalar(r) else np.asarray(r, float); m = M(m); Y = []; up = None; H = []; nn = []
        for i in range(k):
            d = bir(P[min(i + 1, k - 1)] - P[max(i - 1, 0)]); u = np.cross(d, [0, 1, 0]) if up is None else up - d * (up @ d); u = a3(1, 0, 0) if np.linalg.norm(u) < 1e-3 else bir(u); up = u; w = np.cross(d, u); q = np.array([u * math.cos(2 * math.pi * a / n) + w * math.sin(2 * math.pi * a / n) for a in range(n + 1)]); H.append(P[i] + q * R[i]); nn.append(q)
        t = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); ofs = float(s.r.uniform(0, 4)); cv = 2 * math.pi * R.max()
        for i in range(k - 1):
            for a in range(n): q = [H[i][a], H[i][a + 1], H[i + 1][a + 1], H[i + 1][a]]; Y.append(s._y(q, m, s._uv(m, np.array([t[i], t[i], t[i + 1], t[i + 1]]) * us, np.array([a, a + 1, a + 1, a]) * cv / n, cv, ofs), [nn[i][a], nn[i][a + 1], nn[i + 1][a + 1], nn[i + 1][a]]))
        return Y
    def dortgen(s, P, m, uv=None, N=None, e=0): return [s._y(P, m, uv if uv is not None else s._uv(M(m), np.array([0, np.linalg.norm(np.subtract(P[1], P[0])), np.linalg.norm(np.subtract(P[1], P[0])), 0]), np.array([0, 0, 1, 1]) * np.linalg.norm(np.subtract(P[3], P[0])), max(np.linalg.norm(np.subtract(P[3], P[0])), 1e-3), 0), N, e)]
    # ---------------------------------------------------------------- parçalara böl
    def _parcala(s):
        B = s.birim; n = len(B); P = np.zeros(n, int); s.pno = {'sabit': 0}; s.pk = ['sabit']; ad = lambda q: s.pno.setdefault(q, len(s.pno)) if q in s.pno else (s.pk.append(q), s.pno.setdefault(q, len(s.pno)))[1]
        if s.d or n == 0: return P
        C = np.array([b['c'] for b in B]); W = np.array([b['m'] for b in B]); serb = []
        for i, b in enumerate(B):
            if b['bag'] is not None: P[i] = ad(b['bag'])
            elif s.kutuk and b['kume'] == 'duvar' and s.kutuk(*b['c']): P[i] = 0
            else: P[i] = -1
        for kume in sorted({b['kume'] for b in B}):
            I = np.array([i for i in range(n) if P[i] < 0 and B[i]['kume'] == kume], int); ns = s.parca.get(kume, 1)
            if len(I) == 0: continue
            if kume.startswith('sabit') or ns == 0: P[I] = 0; continue
            ns = min(ns, len(I)); c, w = C[I], W[I]; r = np.random.default_rng(7); T = [int(r.choice(len(I), p=w / w.sum()))]; d = ((c - c[T[0]]) ** 2).sum(1)
            while len(T) < ns: q = d ** 1.5 * (w + w.mean() * .2); T.append(int(r.choice(len(I), p=q / q.sum()))); d = np.minimum(d, ((c - c[T[-1]]) ** 2).sum(1))
            T = c[T]; gw = r.uniform(.72, 1.3, ns); sc = a3(1, 1.15, 1)
            for it in range(5):
                D = (((c[:, None] - T[None]) * sc) ** 2).sum(-1) * gw ** 2; a = D.argmin(1)
                if it < 4:
                    for q in range(ns):
                        m = a == q
                        if m.any(): T[q] = np.average(c[m], axis=0, weights=w[m])
            a = s._bagli(c, w, a)
            for q in np.unique(a): P[I[a == q]] = ad((kume, int(q)))
        return P
    def _bagli(s, c, w, a):  # kopuk artıkları komşu parçaya ver
        from scipy.spatial import cKDTree
        import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components
        if len(c) < 3: return a
        t = cKDTree(c); dd, _ = t.query(c, k=min(5, len(c))); R = float(np.median(dd[:, -1])) * 1.35 + .05; pr = t.query_pairs(R, output_type='ndarray')
        if len(pr) == 0: return a
        for _ in range(3):
            m = a[pr[:, 0]] == a[pr[:, 1]]; g = sp.coo_matrix((np.ones(m.sum()), (pr[m, 0], pr[m, 1])), (len(c), len(c))); nc, L = connected_components(g, directed=False); top = np.bincount(L, w, nc); buyuk = {}
            for q in range(nc): p = a[np.argmax(L == q)]; buyuk[p] = q if p not in buyuk or top[q] > top[buyuk[p]] else buyuk[p]
            kopuk = np.array([L[i] != buyuk[a[i]] and top[L[i]] < .6 * top[buyuk[a[i]]] for i in range(len(c))])
            if not kopuk.any(): break
            for q in np.unique(L[kopuk]):
                i = np.where(L == q)[0]; ko = pr[np.isin(pr[:, 0], i) ^ np.isin(pr[:, 1], i)]
                if len(ko): o = np.where(np.isin(ko[:, 0], i), ko[:, 1], ko[:, 0]); a[i] = np.bincount(a[o]).argmax()
        return a
    # ---------------------------------------------------------------- yüzleri çıkar
    def bitir(s):
        s.birim = []; s.F = []; [s._bloklar(k) for k in s.kab]; kk = {k.kume for k in s.kab}; kb_ = {}
        for i, k in enumerate(s.kat):  # kabuğu olmayan kümede her katı bir birimdir
            if s.d == 0 and k['kume'] not in kk and k['bag'] is None: kb_[i] = s._birim(k['c'], k['m'], k['kume'], k['grup'], None); s.birim[-1]['kati'] = True
        nb_ = len(s.birim); s.P = s._parcala(); C = np.array([b['c'] for b in s.birim]) if nb_ else np.zeros((0, 3)); s.kp = []
        for i, k in enumerate(s.kat):  # katılar en yakın bloğun parçasına katılır; kendi kümesi varsa onunkine
            if s.d: p = 0
            elif i in kb_: p = int(s.P[kb_[i]])
            elif k['bag'] is not None:
                if k['bag'] not in s.pno: s.pno[k['bag']] = len(s.pno); s.pk.append(k['bag'])
                p = s.pno[k['bag']]
            elif nb_: I = np.array([i for i in range(nb_) if s.birim[i]['kume'] == k['kume']], int); I = I if len(I) else np.arange(nb_); p = int(s.P[I[((C[I] - k['c']) ** 2).sum(1).argmin()]])
            else: p = 0
            s.kp.append(p); s._ekle(k['Y'], p, k['grup'], k['sinif'])
        [s._ciz(k) for k in s.kab]; F = s.F; s.n = len(F); return s
    def _ekle(s, Y, p, g, sinif):
        q = {'ayrinti': 0, 'ana': 1, 'ic': 2}[sinif]
        for P, N, uv, m, e in Y:
            if N is None: n = np.cross(P[1] - P[0], P[2] - P[0]); n = np.cross(P[2] - P[0], P[3] - P[0]) if n @ n < 1e-12 else n; N = np.tile(bir(n), (4, 1))
            s.F.append((P, N, uv, m['_k'], m['renk'], m['ton'], e, g, q, p))
    def _dok(s, m, u, v, j, i, k):  # dış yüzün doku yeri
        kr = KARO[m['kat']]; us = m['us'] * (k.satir_us[j] if k.satir_us is not None else 1.)
        if m['dik']: sh = m['serit'][1] if m['serit'] else kr; v0 = m['serit'][0] if m['serit'] else 0.; q = k.U[i]; en = k.U[i + 1] - q; a = v0 + (math.floor(q / max(en, .1) + .5) * en) % max(sh - en + 1e-6, 1e-6) if en < sh - 1e-3 else v0; return ((v + m['uo'] + i * 1.71) / kr, (a + (u - q)) / kr)
        if m['serit']: h = k.V[j + 1] - k.V[j]; n = max(1, int((m['serit'][1] + 1e-6) // h)); return ((u * us + m['uo'] + j * 1.37) / kr, (m['serit'][0] + h * (j % n) + min(v - k.V[j], m['serit'][1])) / kr)
        return ((u * us + m['uo']) / kr, (v + m['vo']) / kr)
    def _ciz(s, k):
        P = s.P; U, V, T = k.U, k.V, k.T; sat = []; KIC = 2; dis = {'ayrinti': 0, 'ana': 1}[k.sinif]
        for R in k.B:  # aynı parçadaki komşu blokları birleştir
            o = []
            for a, b, L, ni in R:
                L = [(w0, w1, int(P[q]) if s.d == 0 else 0) for w0, w1, q in L]
                if o and abs(o[-1][1] - a) < 1e-6 and o[-1][2] == L and o[-1][3] is ni: o[-1] = (o[-1][0], b, L, ni)
                else: o.append((a, b, L, ni))
            sat.append(o)
        def nok(u, j, w):  # satır sınırı j'de nokta
            i = k.bol(u); a = (u - U[i]) / (U[i + 1] - U[i]); o = k.O[i, j] * (1 - a) + k.O[i + 1, j] * a
            return o if w == 0 else o + (k.I[i, j] * (1 - a) + k.I[i + 1, j] * a - o) * (w / T)
        def par(a, b): return [a] + [float(x) for x in U if a + 1e-6 < x < b - 1e-6] + [b]
        def ekle(p4, n4, uv, m, sn, pc, e=0): s.F.append((np.array(p4), np.array(n4), np.array(uv), KNO[m['kat']], m['renk'], m['ton'], e, k.grup, sn, pc))
        def kes_uv(p4, n):  # kırık yüz: baskın eksene göre düzlem
            ax = int(np.argmax(abs(n))); q = [(2, 1), (0, 2), (0, 1)][ax]; kr = KARO[k.kesik['kat']]; p4 = np.array(p4); return p4[:, q] / kr + (.31 * ax if not k.kesik['serit'] else 0)
        def kesik(p4, yon_, pc, m=None, sn=KIC):
            n = np.cross(p4[1] - p4[0], p4[3] - p4[0]); L = np.linalg.norm(n)
            if L < 1e-7: return
            n /= L
            if n @ yon_ < 0: p4 = p4[::-1]; n = -n
            m = m or k.kesik
            if m is k.kesik and not m['serit']: uv = kes_uv(p4, n)
            else: h = max(np.linalg.norm(p4[3] - p4[0]), 1e-3); w = np.linalg.norm(p4[1] - p4[0]); mm = m; q = s._uv(mm, np.array([0, w, w, 0]), np.array([0, 0, h, h]), h, float(p4[0].sum() % 4)); uv = q
            ekle(p4, [n] * 4, uv, m, sn, pc)
        for j, R in enumerate(sat):
            v0, v1 = V[j], V[j + 1]
            for t, (a, b, L, ni) in enumerate(R):
                p = par(a, b)
                for w0, w1, pc in L:
                    on = w0 == 0. or (ni is not None and w0 == L[0][0]); m = k.dis; e = 0; sn = dis
                    if w0 > 0 and ni is not None and w0 == ni[2]: m = M(ni[3]) if ni[3] else k.dis; e = ni[4]
                    elif w0 > 0: m = k.kesik; sn = KIC
                    for x0, x1 in zip(p[:-1], p[1:]):  # ön yüz
                        i = k.bol((x0 + x1) / 2); A = (x0 - U[i]) / (U[i + 1] - U[i]); B_ = (x1 - U[i]) / (U[i + 1] - U[i]); K = k.K[i, j]; nn = [bir(K[0, 0] * (1 - A) + K[1, 0] * A), bir(K[0, 0] * (1 - B_) + K[1, 0] * B_), bir(K[0, 1] * (1 - B_) + K[1, 1] * B_), bir(K[0, 1] * (1 - A) + K[1, 1] * A)]; q4 = [nok(x0, j, w0), nok(x1, j, w0), nok(x1, j + 1, w0), nok(x0, j + 1, w0)]
                        if w0 > 0 and ni is not None and w0 == ni[2] and m['serit']: h = v1 - v0; vv = v0 - ni_alt(k, ni, j); u0 = ni[0]; uv = [((x - u0 + ni[0] * 3.1) / KARO[m['kat']], (m['serit'][0] + (y - v0) + (vv % max(m['serit'][1], 1e-3))) / KARO[m['kat']]) for x, y in ((x0, v0), (x1, v0), (x1, v1), (x0, v1))]
                        elif sn == KIC and m is k.kesik: uv = kes_uv(q4, k.N[i, j])
                        else: uv = [s._dok(m, x, y, j, i, k) for x, y in ((x0, v0), (x1, v0), (x1, v1), (x0, v1))]
                        ekle(q4, nn, uv, m, sn, pc, e)
                        if w1 == T or True:  # arka yüz
                            son = abs(w1 - T) < 1e-9; q4 = [nok(x1, j, w1), nok(x0, j, w1), nok(x0, j + 1, w1), nok(x1, j + 1, w1)]
                            if son: ek = k.ic; uv = [s._dok(ek, x, y, j, i, k) for x, y in ((x1, v0), (x0, v0), (x0, v1), (x1, v1))]; uv = [(-x, y) for x, y in uv]; ekle(q4, [-nn[1], -nn[0], -nn[3], -nn[2]], uv, ek, dis if k.ic_gor else KIC, pc)
                            else: kesik(np.array(q4), -k.N[i, j], pc)
                    for uc, kom, yy in ((a, R[t - 1] if t > 0 else (R[-1] if k.kapali and len(R) > 1 else None), -1), (b, R[t + 1] if t < len(R) - 1 else (R[0] if k.kapali and len(R) > 1 else None), 1)):  # yanlar
                        if kom is not None:
                            ku = kom[1] if yy < 0 else kom[0]; fark = abs(ku - uc)
                            if k.kapali: fark = min(fark, abs(fark - U[-1]))
                            if fark > 1e-5: kom = None
                        elif k.kapali and len(R) == 1 and abs(b - a - (U[-1] - U[0])) < 1e-6: continue
                        kl = kom[2] if kom else []; acik = aralik_cikar(w0, w1, [(x, y) for x, y, _ in kl]); ay = [(max(w0, x), min(w1, y)) for x, y, q in kl if q != pc and min(w1, y) - max(w0, x) > 1e-6]; ex = nok(min(max(uc + .01 * yy, U[0]), U[-1]), j, 0) - nok(min(max(uc - .01 * yy, U[0]), U[-1]), j, 0)
                        for x, y in acik:
                            uchu = (abs(uc - U[0]) < 1e-6 and not k.uc[0]) or (abs(uc - U[-1]) < 1e-6 and not k.uc[1]); q4 = np.array([nok(uc, j, x), nok(uc, j, y), nok(uc, j + 1, y), nok(uc, j + 1, x)]); kesik(q4, ex, pc, k.dis if not (k.dis['dik'] or k.dis['serit']) else k.dis, KIC if uchu and not k.kapali else dis)
                        for x, y in ay: kesik(np.array([nok(uc, j, x), nok(uc, j, y), nok(uc, j + 1, y), nok(uc, j + 1, x)]), ex, pc)
                    for jj, sj, yy in ((j + 1, j + 1, 1), (j - 1, j, -1)):  # üst ve alt
                        K2 = sat[jj] if 0 <= jj < len(sat) else []; kes = sorted({a, b} | {x for q in K2 for x in (q[0], q[1]) if a < x < b}); son = None; seg = []
                        for x0, x1 in zip(kes[:-1], kes[1:]):
                            um = (x0 + x1) / 2; q = next((q for q in K2 if q[0] - 1e-6 <= um <= q[1] + 1e-6), None); kl = q[2] if q else []; tur = (tuple(aralik_cikar(w0, w1, [(x, y) for x, y, _ in kl])), tuple((max(w0, x), min(w1, y)) for x, y, r_ in kl if r_ != pc and min(w1, y) - max(w0, x) > 1e-6))
                            if seg and seg[-1][2] == tur: seg[-1][1] = x1
                            else: seg.append([x0, x1, tur])
                        for x0, x1, (acik, ay) in seg:
                            for q0, q1 in zip(par(x0, x1)[:-1], par(x0, x1)[1:]):
                                i = k.bol((q0 + q1) / 2); yon_ = (k.O[i, min(j + 1, len(V) - 1)] - k.O[i, j]) * yy
                                for x, y in acik:
                                    kenar_ = not (0 <= jj < len(sat)); gor = (k.ust_gor if yy > 0 else k.alt_gor) if kenar_ else True; q4 = np.array([nok(q0, sj, x), nok(q1, sj, x), nok(q1, sj, y), nok(q0, sj, y)]); m = k.ust if yy > 0 else k.dis; sn = dis if gor else KIC
                                    if yy > 0 and gor: kr = KARO[m['kat']]; h = y - x; uv = s._uv(m, np.array([q0, q1, q1, q0]) + m['uo'], np.array([0, 0, h, h]), h, 0.); n = bir(np.cross(q4[1] - q4[0], q4[3] - q4[0])); f = n @ yon_ > 0; ekle(q4 if f else q4[::-1], [n if f else -n] * 4, uv if f else uv[::-1], m, sn, pc)
                                    else: kesik(q4, yon_, pc, m if gor else None, sn)
                                for x, y in ay: kesik(np.array([nok(q0, sj, x), nok(q1, sj, x), nok(q1, sj, y), nok(q0, sj, y)]), yon_, pc)
def ni_alt(k, ni, j): return next((q[2] for q in k.nis if q[0] == ni[0] and q[1] == ni[1] and q[2] <= k.V[j] + 1e-6 < q[3]), 0.)
def hash_(t):
    h = 2166136261
    for c in t.encode(): h = ((h ^ c) * 16777619) & 0xffffffff
    return h
def ucgenle(C):  # kulak kesme
    C = np.asarray(C, float); ix = list(range(len(C))); T = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); g = 0
    while len(ix) > 3 and g < 9999:
        g += 1; tamam = False
        for i in range(len(ix)):
            a, b, c = ix[i - 1], ix[i], ix[(i + 1) % len(ix)]
            if cr(C[a], C[b], C[c]) <= 1e-12: continue
            if any(cr(C[a], C[b], C[p]) >= -1e-12 and cr(C[b], C[c], C[p]) >= -1e-12 and cr(C[c], C[a], C[p]) >= -1e-12 for p in ix if p not in (a, b, c)): continue
            T.append((a, b, c)); ix.pop(i); tamam = True; break
        if not tamam: ix.pop(0)
    if len(ix) == 3: T.append(tuple(ix))
    return T
# ==================================================================== gök açıklığı ve dışa yazma
def _dizi(F):
    n = len(F); P = np.array([f[0] for f in F]).reshape(n, 4, 3); N = np.array([f[1] for f in F]).reshape(n, 4, 3); U = np.array([f[2] for f in F]).reshape(n, 4, 2); K = np.array([(f[3], f[4], f[5], 0., f[7], f[8], f[9]) for f in F], float); return P, N, U, K
def ucgen(F, siniflar=(0, 1)):  # (t,3,3)
    P, N, U, K = _dizi(F); P = P[np.isin(K[:, 5], siniflar)]; T = np.concatenate([P[:, [0, 1, 2]], P[:, [0, 2, 3]]]); a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); return T[a > 1e-8]
class Isin:  # embree
    def __init__(s, T):
        from embreex import rtcore_scene as rtcs; from embreex.mesh_construction import TriangleMesh
        s.sc = rtcs.EmbreeScene(); s.m = TriangleMesh(s.sc, np.ascontiguousarray(T.astype('f4')))
    def uz(s, o, d, m=1e4): return s.sc.run(np.ascontiguousarray(o.astype('f4')), np.ascontiguousarray(d.astype('f4')), dists=np.full(len(o), m, 'f4'), query='DISTANCE')
def kure(n): i = np.arange(n) + .5; y = 1 - 2 * i / n; f = np.pi * (1 + 5 ** .5) * i; r = np.sqrt(1 - y * y); return np.stack([np.cos(f) * r, y, np.sin(f) * r], 1)
def aciklik(isin, P, N, R=9., ornek=112, ofs=.035):
    """köşe başına göğe ve çevreye açıklık 0-1 (engelsiz duvar = 1)"""
    D = kure(ornek); o = np.empty(len(P)); B = 4000
    for s0 in range(0, len(P), B):
        p, n = P[s0:s0 + B], N[s0:s0 + B]; c = n @ D.T; m = c > .06; i, j = np.nonzero(m); d = D[j]; u = isin.uz(p[i] + n[i] * ofs, d); w = c[i, j]; bos = np.where(d[:, 1] > -.05, 1., .5); yer = p[i, 1] + u * d[:, 1] < -.2; k = np.clip(u / R, 0, 1); k = k * k * (3 - 2 * k); v = np.where(yer, bos, .10 + (bos - .10) * k); o[s0:s0 + B] = np.bincount(i, w * v, len(p)) / np.maximum(np.bincount(i, w * bos, len(p)), 1e-6)
    return np.clip(o, 0, 1)
def sekiz(N): N = N / np.abs(N).sum(1, keepdims=True); x, y, z = N.T; a = np.where(z < 0, (1 - abs(y)) * np.where(x >= 0, 1, -1), x); b = np.where(z < 0, (1 - abs(x)) * np.where(y >= 0, 1, -1), y); return np.stack([a, b], 1)  # GLSL sekizAc'ın tersi
def orgu(F, isin, yan=None, kay=0.):
    """görünen yüzler -> kaynaklı köşe dizileri; sıra: ayrıntı, ana"""
    P, N, U, K = _dizi(F); E = np.array([np.broadcast_to(np.asarray(f[6], float), 4) for f in F]); m = K[:, 5] < 2; P, N, U, K, E = P[m], N[m], U[m], K[m], E[m]; g_ = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) + np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]); ters_ = (g_ * N.mean(1)).sum(1) < 0; ix_ = np.where(ters_[:, None], [[0, 3, 2, 1]], [[0, 1, 2, 3]]); s_ = np.arange(len(P))[:, None]; P, N, U, E = P[s_, ix_], N[s_, ix_], U[s_, ix_], E[s_, ix_]; sira = np.argsort(K[:, 5], kind='stable'); P, N, U, K, E = P[sira], N[sira], U[sira], K[sira], E[sira]; n = len(P); U = U - np.floor(U.min(1, keepdims=True) + 1e-6); assert abs(U).max() < 7.99, ('uv taşması', abs(U).max())
    q = np.round(P * 256).astype(np.int64); assert abs(q).max() < 32700, 'model çok büyük'; on = np.round(sekiz(N.reshape(-1, 3)) * 127).astype(np.int64).reshape(n, 4, 2); uv = np.round(U * 4096).astype(np.int64); kat = K[:, 0].astype(int); renk = np.clip(np.round(K[:, 1] * 127 / 6) * 6, 0, 255); yo_ = np.floor(K[:, 2] / 1000 + .2); ton = np.clip(np.round(127 + (K[:, 2] - yo_ * 1000) * 127), 0, 255); e = np.clip(np.round(E * 255), 0, 255); w = K[:, 6] + 256 * K[:, 4]; yk = np.array([(yan or YANICI)[KAT[k]] for k in kat]); yk = np.where(yo_ > 0, yo_, yk); tek = np.stack([w, renk, kat, w * 0, ton, yk], 1)[:, None].repeat(4, 1); tek[:, :, 3] = e; H = np.concatenate([q, on, uv, tek], 2).reshape(-1, 13).astype(np.int64)
    # K sütunları: 0 katman 1 renk 2 ton 3 - 4 grup 5 sınıf 6 parça
    _, ilk, ters = np.unique(H, axis=0, return_index=True, return_inverse=True); s2 = np.argsort(ilk); yeni = np.empty(len(ilk), int); yeni[s2] = np.arange(len(ilk)); ters = yeni[ters.ravel()]; H = H[ilk[s2]]; I = ters.reshape(n, 4); T = np.stack([I[:, [0, 1, 2]], I[:, [0, 2, 3]]], 1).reshape(-1, 3); sn = np.repeat(K[:, 5], 2); ok = (T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2]); vp = H[:, :3] / 256.; ar = np.linalg.norm(np.cross(vp[T[:, 1]] - vp[T[:, 0]], vp[T[:, 2]] - vp[T[:, 0]]), axis=1); ok &= ar > 1e-6; T, sn = T[ok], sn[ok]
    nn = N.reshape(-1, 3)[ilk[s2]]
    if isin is None: ao = np.ones(len(H))
    elif not kay: ao = aciklik(isin, vp, nn)
    else:  # seyrek köşeli düzeyler: köşenin kendisi değil, çevresindeki yüzün içi ölçülür (dipteki karanlık bütün yüze yayılmasın)
        tp = vp[T]; ob = tp.mean(1, keepdims=True); tq = tp + (ob - tp) * kay; ta = aciklik(isin, tq.reshape(-1, 3), nn[T].reshape(-1, 3), ofs=.55); w = np.repeat(np.linalg.norm(np.cross(tp[:, 1] - tp[:, 0], tp[:, 2] - tp[:, 0]), axis=1), 3) + 1e-6; ao = np.bincount(T.ravel(), ta * w, len(H)) / np.maximum(np.bincount(T.ravel(), w, len(H)), 1e-9)
    ao = np.round(ao * 20) * 255 / 20
    sayi = [int((sn == q).sum()) for q in (0, 1)]; oc = np.clip(H[:, 3:5] + 128, 0, 255); return dict(p=np.concatenate([H[:, :3], H[:, 7:8]], 1).astype('i2'), n=np.stack([oc[:, 0], oc[:, 1], ao, H[:, 8]], 1).astype('u1'), t=H[:, 5:7].astype('i2'), k=np.stack([H[:, 9], H[:, 10], H[:, 11], H[:, 12]], 1).astype('u1'), i=T.astype('u4' if len(H) > 65535 else 'u2'), sayi=sayi)
def ic_orgu(F):
    """kırık yüzler: yalnız yer ve w = parça + 256 grup + 2048 katman. Normal ve doku gölgelendiricide bulunur; köşeler yüzler arasında ortaktır"""
    P, N, U, K = _dizi(F); m = K[:, 5] == 2; P, K = P[m], K[m]
    if not len(P): return None
    kat = K[:, 0].astype(int); kat = np.where(kat == KNO['kesme'], KNO['blok'], kat); w = (K[:, 6] + 256 * K[:, 4] + 2048 * kat).astype(np.int64); H = np.concatenate([np.round(P * 256).astype(np.int64), np.repeat(w[:, None, None], 4, 1)], 2).reshape(-1, 4); _, ilk, ters = np.unique(H, axis=0, return_index=True, return_inverse=True); s2 = np.argsort(ilk); yeni = np.empty(len(ilk), int); yeni[s2] = np.arange(len(ilk)); H = H[ilk[s2]]; I = yeni[ters.ravel()].reshape(-1, 4); T = np.stack([I[:, [0, 1, 2]], I[:, [0, 2, 3]]], 1).reshape(-1, 3); vp = H[:, :3] / 256.; ar = np.linalg.norm(np.cross(vp[T[:, 1]] - vp[T[:, 0]], vp[T[:, 2]] - vp[T[:, 0]]), axis=1); T = T[ar > 1e-5]; return dict(q=H.astype('i2'), j=T.astype('u4' if len(H) > 65535 else 'u2'))
def kaba_orgu(F, oran=.11, enaz=10):
    """uzak enkaz: her parçanın bütün yüzü (dış + kırık) sadeleştirilir; biçim ic_orgu ile aynı (yer + w)"""
    import fast_simplification as fs; from scipy.spatial import cKDTree
    P, N, U, K = _dizi(F); kat = K[:, 0].astype(int); kat = np.where(kat == KNO['kesme'], KNO['blok'], kat); T = np.concatenate([P[:, [0, 1, 2]], P[:, [0, 2, 3]]]); W = np.tile((K[:, 6] + 256 * K[:, 4]).astype(np.int64), 2); kt = np.tile(kat, 2); sn = np.tile(K[:, 5], 2); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); a = np.linalg.norm(n, axis=1); ok = a > 1e-5; T, W, kt, sn, n, a = T[ok], W[ok], kt[ok], sn[ok], n[ok] / a[ok][:, None], a[ok] / 2; QV, QW, QI, b = [], [], [], 0
    for w in np.unique(W):
        m = W == w; t = T[m]; al = a[m].sum()
        if (sn[m] == 0).all() and al < 6.: continue  # küçük süsler uzaktan görünmez
        v, inv = np.unique(np.round(t.reshape(-1, 3) * 128).astype(np.int64), axis=0, return_inverse=True); v = v / 128.; f = inv.reshape(-1, 3); f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]; hed = max(enaz, int(len(f) * oran))
        if len(f) > hed * 1.2:
            try: v2, f2 = fs.simplify(v.astype('f4'), f.astype('i4'), target_reduction=float(np.clip(1 - hed / len(f), 0, .985)), agg=6.)
            except Exception: v2, f2 = v, f
            if len(f2) >= 4: v, f = np.asarray(v2, float), np.asarray(f2)
        c = v[f].mean(1); q = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); q /= np.linalg.norm(q, axis=1)[:, None] + 1e-12; tr = cKDTree(np.concatenate([t.mean(1), n[m] * 1.2], 1)); _, i = tr.query(np.concatenate([c, q * 1.2], 1)); k = kt[m][i]
        for g in np.unique(k): h, inv = np.unique(f[k == g].ravel(), return_inverse=True); QV.append(v[h]); QW.append(np.full(len(h), w + 2048 * g)); QI.append(inv.reshape(-1, 3) + b); b += len(h)
    V, w, I = np.concatenate(QV), np.concatenate(QW), np.concatenate(QI); H = np.concatenate([np.round(V * 256), w[:, None]], 1).astype('i2'); return dict(r=H, s=I.astype('u4' if b > 65535 else 'u2'))
def duldur(F):
    """duran parçanın titremesini sil: son yerine 5 cm ve 2,5 derece yaklaşan parça orada donar"""
    F = F.copy(); n = len(F)
    for p in range(F.shape[1]):
        d = np.linalg.norm(F[:, p, :3] - F[-1, p, :3], axis=1); a = 2 * np.degrees(np.arccos(np.clip(abs((F[:, p, 3:] * F[-1, p, 3:]).sum(1)), 0, 1))); w = np.where((d > .05) | (a > 2.5))[0]; f = (w[-1] + 1) if len(w) else 0; k = min(4, n - f)
        if f >= n - 1: continue
        for i in range(k): t = (i + 1) / k; F[f + i, p, :3] = F[f + i, p, :3] * (1 - t) + F[-1, p, :3] * t; q = F[f + i, p, 3:] * (1 - t) + F[-1, p, 3:] * t * (1 if F[f + i, p, 3:] @ F[-1, p, 3:] >= 0 else -1); F[f + i, p, 3:] = q / np.linalg.norm(q)
        F[f + k:, p] = F[f + k - 1, p] if f + k > 0 else F[-1, p]
        s_ = np.sign((F[1:, p, 3:] * F[:-1, p, 3:]).sum(1)); s_[s_ == 0] = 1; F[1:, p, 3:] *= np.cumprod(s_)[:, None]
    son = max(int(np.where(np.abs(np.diff(F, axis=0)).max((1, 2)) > 1e-6)[0].max(initial=0)) + 3, 8); return F[:son + 1] if son + 1 < n else F
def yaz(ad, Y, iz=None, ek=None, klasor=VERI):
    """Y: [yakın, orta, uzak] bitmiş yapılar. iz: [benzet() sonuçları] en çok iki değişke"""
    import kkv, gzip; isin = Isin(ucgen(Y[0].F)); D, lod = {}, []
    for l, y in enumerate(Y): o = orgu(y.F, isin, kay=(0., .34, .42)[l]); lod.append(o['sayi']); [D.__setitem__(a + str(l), o[a]) for a in 'pntki']
    y = Y[0]; P = D['p0'][:, :3] / 256.; r = float(np.hypot(P[:, 0], P[:, 2]).max()); b = dict(ad=ad, lod=lod, r=round(r, 2), y0=round(float(P[:, 1].min()), 2), y1=round(float(P[:, 1].max()), 2), carp=y.carp, durak=y.durak, balista=y.balista, ates=y.ates, duman=y.duman, isik=y.isik, **y.bilgi, **(ek or {}))
    if iz:
        o = ic_orgu(y.F) or dict(q=np.zeros((3, 4), 'i2'), j=np.zeros((1, 3), 'u2')); D.update(o); kb = kaba_orgu(y.F); D.update(kb); b['kaba'] = len(kb['s']); b['ic'] = len(o['j']); C = iz[0]['C']; n = len(C); sg_ = iz[0]['SG']; R = np.array([max([.3] + list(np.linalg.norm(iz[0]['SC'][sg_ == p] - C[p], axis=1) + iz[0]['SR'][sg_ == p])) for p in range(n)]); D['m'] = np.concatenate([C, R[:, None]], 1).astype('f4'); b['parca'] = n; b['tur'] = [0 if q == 'sabit' else 2 if q[0] == 'yuz' else 3 if q[0] == 'yigin' else 1 for q in y.pk]; R = np.concatenate([R, np.full(max(0, n - len(R)), 9.)]); b['iz'] = []
        for v, z in enumerate(iz): F = duldur(z['iz']); q = np.concatenate([np.round(np.clip(F[:, :, :3], -127, 127) * 64), np.round(F[:, :, 3:] * 1024)], 2).astype(int).reshape(len(F), -1); q[0] = np.tile([0, 0, 0, 0, 0, 0, 1024], n); D[f'z{v}'] = np.diff(q, axis=0, prepend=0).astype('i2'); b['iz'].append(dict(kare=len(F), olay=z['olay']))  # hız olarak saklanır (toplanınca yer: 1/64 m, dördey 1/1024)
    kkv.yaz(f'{klasor}yapi_{ad}.kkv', b, fark=tuple(a for a in D if a[0] in 'ptizqjrs' and D[a].dtype.kind in 'iu'), **D); bo = os.path.getsize(f'{klasor}yapi_{ad}.kkv'); gz = len(gzip.compress(open(f'{klasor}yapi_{ad}.kkv', 'rb').read(), 6)); print(f"{ad}: üçgen {' | '.join('+'.join(map(str, l)) for l in lod)} iç {b.get('ic', 0)} kaba {b.get('kaba', 0)}  köşe {' '.join(str(len(D['p' + str(l)])) for l in range(len(Y)))} iç {len(D.get('q', []))}  parça {len(y.pk) if hasattr(y, 'pk') else 0}  {bo / 1024:.0f} KB, gz {gz / 1024:.0f} KB"); return b
