"""Heykel kurucusu: şekil dosyası buradaki işlevlerle parça ekler, sonunda alan.py'nin okuyacağı dizilere çevrilir."""
import numpy as np, json, math, os
from scipy.interpolate import CubicSpline, PchipInterpolator
import alan as AL
_k = [q for q in (os.path.join(os.path.dirname(os.path.abspath(__file__)), y, 'iskelet.json') for y in ('.', '..', '../..')) if os.path.exists(q)] + ['/home/user/Denizproje/kizil-kanat/atolye/ejder/iskelet.json']; D = json.load(open(_k[0])); KEM = [b['ad'] for b in D['kemik']]; EK = {b['ad']: np.array(b['p'], float) for b in D['kemik']}; UC = {k: np.array(v, float) for k, v in D['uc'].items()}; ANA = [b['ana'] for b in D['kemik']]
V = lambda *a: np.array(a, float)
def bir(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)

class Kur:
    def __init__(s): s.oi, s.of, s.pi, s.pf, s.O, s.ns, s.tb, s.nt, s.lo, s._p = [], [], [], [], [], 0, [], 0, [], None; s.ad = []
    # ---- paketleme ----
    def paket(s):
        if s._p is None:
            L = np.zeros((max(1, len(s.lo)), 4), np.int32); LF = np.zeros((max(1, len(s.lo)), 2)); LE, LT, e, t = [], [], 0, 0
            for i, (eks, tab, ds) in enumerate(s.lo): L[i] = (e, len(eks), t, tab.shape[1]); LF[i, 0] = ds; LE.append(eks); LT.append(tab.ravel()); e += len(eks); t += tab.size
            oi = np.array(s.oi, np.int32).reshape(-1, 4); of = np.array(s.of, float).reshape(-1, 20); kr = np.zeros(16)  # eleme payı: yazmaçta sonradan gelecek en büyük kaynaşma
            for i in range(len(oi))[::-1]:
                c, a, b = oi[i, :3]
                if c == AL.BIRLES: kr[a] = max(kr[a], of[i, 0]); kr[b] = max(kr[b], kr[a])
                elif c in (AL.KATI, AL.OY, AL.LOFT, AL.EGRIKES): kr[a] = max(kr[a], of[i, 0]); of[i, 19] = kr[a]
            s._p = (oi, of, np.array(s.pi or [(0, 2)], np.int32).reshape(-1, 2), np.array(s.pf or [(2, 1, 1, 1, 2)], float).reshape(-1, 5), np.concatenate(s.O) if s.O else np.zeros((4, 12)), L, LF, np.concatenate(LE) if LE else np.zeros((2, 2)), np.concatenate(LT) if LT else np.zeros(4), np.concatenate(s.tb) if s.tb else np.zeros(4))
        return s._p
    def op(s, kod, a=0, b=0, p=0, *f, ad=''):
        f = [float(q) for q in f]; s.oi.append((kod, a, b, p)); s.of.append(f + [0.0] * (20 - len(f))); s._p = None; s.ad.append(ad)
    def tablo(s, *dizi): o = s.nt; d = np.concatenate([np.asarray(q, float) for q in dizi]); s.tb.append(d); s.nt += len(d); s._p = None; return o
    # ---- eğri parçası ----
    def parca(s, P, N, rn, rb, us=2.0, ep=1.0, em=1.0, uc=1.0, duz=2.0, m=16, yan=None, kab=False, izdus=None, yum=6):
        """P: denetim noktaları; N: dış yön (tek ya da nokta başına); rn: dış yarı kalınlık ya da (dış, iç); rb: yarı genişlik ya da (yan tarafı, öbür taraf)."""
        P = np.asarray(P, float); K = len(P); t = np.r_[0, np.cumsum(np.maximum(np.linalg.norm(np.diff(P, axis=0), axis=1), 1e-6))]; t /= t[-1]
        cs = CubicSpline(t, P) if K > 2 else (lambda q: P[0] + (P[1] - P[0]) * np.asarray(q)[..., None]); ince = np.linspace(0, 1, 400); C = cs(ince); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = np.interp(np.linspace(0, L[-1], m), L, ince); Q = cs(u)
        def ara(r):
            r = np.asarray(r, float)
            if r.ndim == 0: return np.full(m, float(r))
            if len(r) != K: tr = np.linspace(0, 1, len(r))
            else: tr = t
            return np.maximum(PchipInterpolator(tr, r)(u), 1e-4) if len(r) > 2 else np.interp(u, tr, r)
        ikili = lambda r: (ara(r[0]), ara(r[1])) if isinstance(r, tuple) else (ara(r),) * 2
        n1, n2 = ikili(rn); b1, b2 = ikili(rb); N = np.asarray(N, float) if N is not None else None
        if izdus is not None:
            Q, Ns = AL.izdusur(Q, s.paket(), izdus)
            for _ in range(yum):
                Q[1:-1] = .5 * Q[1:-1] + .25 * (Q[:-2] + Q[2:]); Ns[1:-1] = .5 * Ns[1:-1] + .25 * (Ns[:-2] + Ns[2:])
        if izdus is not None: Nn = Ns
        elif N.ndim == 1: Nn = np.repeat(bir(N)[None], m, 0)
        else: Nn = bir(np.stack([np.interp(u, t if len(N) == K else np.linspace(0, 1, len(N)), N[:, q]) for q in range(3)], 1))
        T = bir(np.gradient(Q, axis=0)); Nn = bir(Nn - (Nn * T).sum(1, keepdims=True) * T); B = np.cross(T, Nn)
        if yan is not None:
            y = np.asarray(yan, float)
            if (B @ y).sum() < 0: b1, b2 = b2, b1; ep, em = em, ep
        O = np.zeros((m + 2, 12)); O[1:-1, :3] = Q; O[1:-1, 3:6] = Nn; O[1:-1, 6] = n1; O[1:-1, 7] = n2; O[1:-1, 8] = b1; O[1:-1, 9] = b2; O[0] = O[1]; O[-1] = O[-2]; O[0, :3] = 2 * O[1, :3] - O[2, :3]; O[-1, :3] = 2 * O[-2, :3] - O[-3, :3]; O[0, 3:6] = O[1, 3:6]
        O[:, 10] = (O[:, 6] + O[:, 7] + O[:, 8] + O[:, 9]) / 4; ust = O[:, 6:10].max(1) if not kab else O[:, 8:10].max(1) * 1.32 + np.abs(O[:, 6]); O[:, 11] = ust * (1.42 if us > 2 else 1.0) * max(1.0, uc)
        s.pi.append((s.ns, m)); s.pf.append((us, ep, em, uc, duz)); s.O.append(O); s.ns += m + 2; s._p = None; return len(s.pi) - 1
    def kas(s, P, N, en, kal, k=.03, reg=0, ad='', **o): p = s.parca(P, N, kal, en, **o); s.op(AL.KATI, reg, 0, p, k, ad=ad); return p
    def kasy(s, P, en, yuk, ic=None, k=.05, reg=0, yuz=0, ad='', m=20, yum=8, **o):
        """Yüzeye oturan kas: P yaklaşık noktalar, o anki yüzeye indirilir; yuk kadar dışarı taşar, ic kadar gömülür. Kabartmadan farkı: gerçek katı, kaynaşarak birleşir."""
        ic = np.maximum(np.asarray(yuk, float), .07) if ic is None else ic; p = s.parca(P, None, (yuk, ic), en, izdus=yuz, m=m, yum=yum, **o); s.op(AL.KATI, reg, 0, p, k, ad=ad); return p
    def oy(s, P, N, en, kal, k=.03, reg=0, ad='', **o): p = s.parca(P, N, kal, en, **o); s.op(AL.OY, reg, 0, p, k, ad=ad); return p
    def kabar(s, P, en, yuk, k=.012, reg=0, yuz=0, ad='', m=18, **o):
        """Yüzeye yatan kabartma (kas karnı). P yaklaşık noktalar; o anki yüzeye indirilir (yazmaç yuz)."""
        p = s.parca(P, None, yuk, en, kab=True, izdus=yuz, m=m, **o); s.op(AL.KABART, reg, 0, p, k, ad=ad); return p
    def ek(s, P, en, yuk, carp=1.0, reg=0, yuz=0, ad='', m=18, **o): p = s.parca(P, None, yuk, en, kab=True, izdus=yuz, m=m, **o); s.op(AL.EKLE, reg, 0, p, 0.0, carp, ad=ad); return p
    def oluk(s, P, en, der, **o): return s.ek(P, en, der, carp=-1.0, **{**dict(ep=1.6, em=1.6), **o})
    def uygula(s, a=0, b=0): s.op(AL.UYGULA, a, b)
    def birles(s, a, b, k): s.op(AL.BIRLES, a, b, 0, k)
    # ---- loft ----
    def loft(s, eks, kesit, ds=.05, nt=65, k=0.0, reg=0):
        """eks(z)->y; kesit(z)-> (n,2) sağ yarım kesit noktaları (x, y göreli) üstten alta. zler eksen boyunca."""
        zz, fy, kes = eks; ince = np.linspace(zz[0], zz[-1], 4000); y = fy(ince); L = np.r_[0, np.cumsum(np.hypot(np.diff(ince), np.diff(y)))]; n = int(round(L[-1] / ds)) + 1; u = np.interp(np.linspace(0, L[-1], n), L, ince); ds = L[-1] / (n - 1)
        E = np.stack([fy(u), u], 1); th = np.linspace(0, np.pi, nt); T = np.empty((n, nt))
        for i, z in enumerate(u):
            q = kes(z); a = np.arctan2(q[:, 0], q[:, 1]); r = np.hypot(q[:, 0], q[:, 1]); o = np.argsort(a); T[i] = np.interp(th, a[o], r[o])
        s.lo.append((E, T, ds)); s._p = None; s.op(AL.LOFT, reg, 0, len(s.lo) - 1, k); return len(s.lo) - 1
    def of_kiris(s): return [(np.array(f[2:5]), np.array(f[5:8]), np.array(f[8:11]), f[11], f[12], f[13]) for i, f in zip(s.oi, s.of) if i[0] == AL.KIRIS]
    # ---- sorgu ----
    def yuz(s, P, reg=0): return AL.izdusur(np.atleast_2d(np.asarray(P, float)), s.paket(), reg)
    def vur(s, o, d, reg=0, uz=4.0):
        """o'dan d yönünde ilk yüzey noktası."""
        o = np.asarray(o, float); d = bir(d); t = np.linspace(0, uz, 90); v = AL.deger_s(o + t[:, None] * d, s.paket(), reg); i = max(1, int(np.argmax(v < 0))) if (v < 0).any() else int(np.abs(v).argmin()); return s.yuz(o + t[i] * d, reg)[0][0]
    def ust_cizgi(s, z, y0, y1, n=48, reg=0):
        """x=0 düzleminde, verilen z'lerde üst sırt çizgisi (y)."""
        t = np.linspace(1, 0, n); Y = y0[:, None] + (y1 - y0)[:, None] * t; P = np.stack([np.zeros(Y.size), Y.ravel(), np.repeat(z, n)], 1); v = AL.deger_s(P, s.paket(), reg).reshape(Y.shape); i = np.clip(np.argmax(v < 0, 1), 1, n - 1); r = np.arange(len(z)); a, b = v[r, i - 1], v[r, i]; f = a / (a - b + 1e-12); return Y[r, i - 1] * (1 - f) + Y[r, i] * f
def superelips(W, U, Dn, nu=2.0, nd=2.0, yw=0.0, n=60):
    f = np.linspace(0, np.pi / 2, n); c, si = np.cos(f), np.sin(f); u = np.stack([W * c ** (2 / nu), yw + (U - yw) * si ** (2 / nu)], 1)[::-1]; a = np.stack([W * c ** (2 / nd), yw - (Dn + yw) * si ** (2 / nd)], 1)[1:]; return np.concatenate([u, a])
