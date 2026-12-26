"""Ayrı sert parçalar: boynuzlar, sırt plakaları, dişler, pençeler, dil, göz küreleri, kuyruk bıçağı. Hepsi kapalı küçük ağlar; tek dosyada birleşir."""
import numpy as np, math
from scipy.interpolate import CubicSpline, PchipInterpolator
from kur import V, EK, UC, bir
import alan as AL, kafa as KF
TIP = dict(boynuz=10, plaka=11, dis=12, pence=13, dil=14, goz=15)
def egri(P, n, us=1.0):
    """Noktalardan geçen eğri; us>1 uca doğru sıklaşır. Döner: konum, teğet, 0-1"""
    P = np.asarray(P, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; cs = CubicSpline(t / t[-1], P); u = 1 - (1 - np.linspace(0, 1, n)) ** us; return cs(u), bir(cs(u, 1)), u, t[-1]
def cerceve(T, n0):
    """Burulmasız çerçeve taşıma."""
    N = np.empty_like(T); n = bir(n0 - (n0 @ T[0]) * T[0]); N[0] = n
    for i in range(1, len(T)): n = N[i - 1] - (N[i - 1] @ T[i]) * T[i]; N[i] = bir(n)
    return N, np.cross(T, N)
def halkalar(R, uc=None, dip=None):
    """R: (n,m,3) halkalar -> kapalı ağ. uc: son nokta."""
    n, m = R.shape[:2]; v = R.reshape(-1, 3); i, j = np.meshgrid(np.arange(n - 1), np.arange(m), indexing='ij'); a = i * m + j; b = i * m + (j + 1) % m; c = a + m; d = b + m; f = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([b, d, c], -1).reshape(-1, 3)]); v = list(v); v = np.array(v); say = len(v); j = np.arange(m); ek = []
    dip = R[0].mean(0) if dip is None else dip; uc = R[-1].mean(0) if uc is None else uc; v = np.concatenate([v, [dip, uc]]); f = np.concatenate([f, np.stack([np.full(m, say), (j + 1) % m, j], -1), np.stack([np.full(m, say + 1), (n - 1) * m + j, (n - 1) * m + (j + 1) % m], -1)]); return v, f
def yonle(v, f):
    """Hacim eksi çıkarsa üçgenleri çevir."""
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; return f if np.einsum('ij,ij->i', a, np.cross(b, c)).sum() > 0 else f[:, ::-1]
class Torba:
    def __init__(s): s.v, s.f, s.tip, s.kok, s.kem, s.ad, s.n = [], [], [], [], [], [], 0
    def ekle(s, v, f, tip, kok, kemik, ad=''):
        """kemik: ad (tek kemik) ya da kök noktası (3,) -> derinin oradaki ağırlığı"""
        f = yonle(v, f); s.v.append(v); s.f.append(f + s.n); s.tip.append(np.full(len(v), TIP[tip])); s.kok.append(np.clip(kok, 0, 1)); s.kem.append((kemik, len(v))); s.ad.append(ad); s.n += len(v)
    def ayna(s, i, ad=''):
        """i'nci parçanın aynası (bağımsız değil, birebir)."""
def _g(x, y, s): x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); return AL.gur_dizi(x.ravel().copy(), y.ravel().copy(), .37, s).reshape(x.shape)

def kir(X, u, C, t, kes, tohum):
    """Halkaları kes oranında kır: son halka pürüzlü ve biraz içeride."""
    q = max(4, int((u <= kes).sum())); X = X[:q].copy(); c = C[q - 1]; r = np.linalg.norm(X[-1] - c, axis=1).max(); m = X.shape[1]; fi = np.linspace(0, 2 * np.pi, m, endpoint=False); a = .55 * np.cos(fi - 2.1 * AL.ras(tohum, 3) * 3) + .35 * _g(np.cos(fi) * 1.3 + 3, np.sin(fi) * 1.3, tohum); R0 = X[-1].copy()
    X[-1] = R0 + t[q - 1] * (a * r)[:, None]; ic = c + .60 * (R0 - c) + t[q - 1] * ((.45 * a - .10) * r)[:, None]; return np.concatenate([X, ic[None]]), np.r_[u[:q], u[q - 1]], c - t[q - 1] * r * .14
def boynuz(T, P, R, ad, kemik, taraf, tohum, halka_say=22, n=200, m=56, basik=.86, us=.72, burma=.5, kirik=1.0):
    P = np.array(P, float); P[:, 0] *= taraf; C, t, u, L = egri(P, n, 1.15); N, B = cerceve(t, V(0, 1, .2)); fi = np.linspace(0, 2 * np.pi, m, endpoint=False); s = u[:, None]
    r = R * ((1 - u) ** us * (1 + .10 * np.exp(-u / .05)) + .012 * (1 - u)) + .0014; F, S = np.meshgrid(fi, u)
    a = S + .010 * np.cos(F + 1.1) + .006 * _g(np.cos(F) * 1.3 + 4, S * 6 + np.sin(F), tohum); a = np.clip(a, 0, .9999); q = (1 - (1 - a) ** 1.35) * halka_say; j = np.floor(q); k = q - j; g = np.array([AL.ras(int(i) + 40, tohum) for i in range(halka_say + 3)]); gg = g[np.clip(j, 0, halka_say + 2).astype(int)]
    hal = (np.clip(k / .72, 0, 1) ** 1.5) * np.sqrt(np.clip(1 - np.clip((k - .82) / .18, 0, 1) ** 2, 0, 1)); gen = .125 * (.55 + .9 * gg) * np.clip((.80 - S) / .28, 0, 1) ** .7 * (.65 + .35 * np.sin(F))
    cizgi = .016 * np.sin(S * 2 * np.pi * halka_say * 3.1 + F) * np.clip(.6 - S, 0, 1) + .014 * _g(F * 7.0, S * 5, tohum + 5) + .02 * _g(F * 2.0, S * 14, tohum + 6); rr = r[:, None] * (1 + gen * (hal - .25) + cizgi); dn = np.cos(F + burma * S); db = np.sin(F + burma * S)
    kes = 1 / (np.abs(dn) ** 2.2 + np.abs(db / basik) ** 2.2) ** (1 / 2.2); X = C[:, None] + rr[..., None] * kes[..., None] * (dn[..., None] * N[:, None] + db[..., None] * B[:, None]); uc = C[-1]
    if kirik < 1: X, u, uc = kir(X, u, C, t, kirik, tohum)
    v, f = halkalar(X, uc=uc); T.ekle(v, f, 'boynuz', np.r_[np.repeat(u, m), 0, u[-1]], kemik, ad)

def pence(T, p, y, yc, ad, kemik, taraf, boy, asagi=1.05, n=44, m=28, yuk=V(0, 1, 0)):
    """p: kök, y: çıkış yönü; aşağı kıvrılan orak."""
    p = np.array(p) * [taraf, 1, 1]; y = np.array(y) * [taraf, 1, 1]; yan = bir(np.cross(y, yuk)); u = np.linspace(0, 1, n); aci = asagi * (u ** 1.15) - .30 * (1 - u) ** 2; d = np.cos(aci)[:, None] * y - np.sin(aci)[:, None] * np.cross(yan, y); C = p + np.concatenate([[V(0, 0, 0)], np.cumsum((d[1:] + d[:-1]) / 2 * (boy / (n - 1)), 0)]) - y * .100 - yuk * yc * .10; N = np.cross(yan, d); fi = np.linspace(0, 2 * np.pi, m, endpoint=False)
    r = yc * .79 * (((1 - u) ** .62) * np.where(u < .30, .80 + .20 * np.sin(np.pi * np.clip(u / .60, 0, .5)), 1.0) + .008); c, s = np.cos(fi), np.sin(fi); ust = np.where(c > 0, 1.12, .98)[None]; alt = np.exp(-((fi - np.pi) / .33) ** 2)[None] * .22  # altta oluk
    F, S = np.meshgrid(fi, u); cz = 1 + .012 * _g(F * 5, S * 7, 3) + .02 * _g(F * 1.5, S * 20, 4); X = C[:, None] + (r[:, None] * cz)[..., None] * ((c[None] * ust * (1 - alt))[..., None] * N[:, None] + (s[None] * .78)[..., None] * yan); v, f = halkalar(X, uc=C[-1]); T.ekle(v, f, 'pence', np.r_[np.repeat(u, m), 0, 1], kemik, ad)

def dis(T, p, y, geri, boy, r, kemik, n=16, m=16, ad=''):
    """Diş: p kök (diş eti içinde), y çıkış yönü, geri kıvrım yönü."""
    u = np.linspace(0, 1, n) ** .9; C = p + (y[None] * (u * boy)[:, None]) + geri[None] * (boy * .30 * u ** 2)[:, None]; t = bir(np.gradient(C, axis=0)); N, B = cerceve(t, geri); fi = np.linspace(0, 2 * np.pi, m, endpoint=False); q = r * (np.sqrt(np.clip(1 - u ** 1.7, 0, 1)) * (1 - .35 * u) + .02); X = C[:, None] + q[:, None, None] * (np.cos(fi)[None, :, None] * N[:, None] * 1.12 + np.sin(fi)[None, :, None] * B[:, None] * .86); v, f = halkalar(X, uc=C[-1]); T.ekle(v, f, 'dis', np.r_[np.repeat(u, m), 0, 1], kemik, ad)

def plaka(T, c, t, n, H, L, kal, tohum, kemik, ad='', nu=44, mf=44, geri=1.0, yatik=0.0, kes=1.0):
    """Geriye yatık bıçak plaka. c: kökte omurga noktası, t: kuyruğa teğet, n: yukarı."""
    g = lambda i: AL.ras(i, tohum) - .5
    yan = bir(np.cross(t, n)); n = bir(n + yan * (yatik + .10 * g(1))); u = np.linspace(0, 1, nu) ** .92; be = 1.30 * u ** .72 * geri * (1 + .3 * g(2)); d = np.cos(be)[:, None] * n + np.sin(be)[:, None] * t; adimlar = np.diff(u, prepend=0) * H * 1.24; C = c + np.cumsum(d * adimlar[:, None], 0) + yan * (H * .05 * g(3) * u ** 2)[:, None]; e = np.cross(yan, d); e = e * np.sign((e @ t))[:, None]  # kiriş yönü (arkaya)
    w = L * .5 * ((1 - u) ** .98 * (1 + .10 * np.sin(np.pi * u)) + .22 * np.exp(-u / .05)); kk = kal * ((1 - u) ** .55 * .95 + .05 + .9 * np.exp(-u / .06)); fi = np.linspace(0, 2 * np.pi, mf, endpoint=False); a = np.cos(fi); s = np.sin(fi); F, S = np.meshgrid(fi, u)
    bic = np.sign(s) * np.abs(s) ** 1.25 * (1 - .35 * a * (a > 0)); ke = np.abs(a) ** 6  # kenar: ince
    cen = 1 - ke[None] * (np.clip(_g(S * 9 + 3 * (a > 0), S * 0 + 1.3, tohum) - .18, 0, 1) * .55 + .05 * np.clip(_g(S * 27 + 7 * (a > 0), S * 0 + 5.1, tohum + 1), 0, 1)) * np.clip((S - .12) / .2, 0, 1) * np.where(a > 0, 1.0, .55)[None]
    ciz = 1 + .55 * np.exp(-(a[None] / .16) ** 2) * (1 - S) ** .5 * (S > .05) + .12 * _g(a[None] * 5.5 + 9, S * 2.2, tohum + 2) + .07 * _g(a[None] * 13 + 9, S * 3, tohum + 3) + .05 * np.sin(S * 26 + a[None] * 2.2) * (1 - S)
    X = C[:, None] + (w[:, None] * a[None] * cen)[..., None] * e[:, None] + (kk[:, None] * bic[None] * ciz)[..., None] * yan; uc = C[-1] + d[-1] * H * .01
    if kes < 1: X, u, uc = kir(X, u, C, d, kes, tohum + 9)
    v, f = halkalar(X, uc=uc); T.ekle(v, f, 'plaka', np.r_[np.repeat(u, mf), 0, u[-1]], kemik, ad)

def goz(T, taraf, kemik):
    """Göz küresi: kutbu bakış yönünde; kornea hafif kubbe. kok burada: bakış ekseninden açı/pi (0 göz bebeği)."""
    b = KF.BAKIS * [taraf, 1, 1]; c = KF.GOZ * [taraf, 1, 1]; t = bir(np.cross(V(0, 1, 0), b)); y = np.cross(b, t); th = np.concatenate([np.linspace(.004, .75, 60), np.linspace(.78, np.pi - .02, 40)]); fi = np.linspace(0, 2 * np.pi, 96, endpoint=False); r = KF.GR * (1 + .042 * np.clip(1 - (th / .62) ** 2, 0, 1)); X = c + (r * np.cos(th))[:, None, None] * b + (r * np.sin(th))[:, None, None] * (np.cos(fi)[None, :, None] * t + np.sin(fi)[None, :, None] * y); v, f = halkalar(X, dip=c + b * r[0], uc=c - b * r[-1]); T.ekle(v, f, 'goz', np.r_[np.repeat(th / np.pi, 96), 0, 1], kemik, 'goz')

def dil(T):
    P = [V(0, 1.60, -6.38), V(0, 1.625, -6.62), V(0, 1.618, -6.90), V(0, 1.572, -7.15), V(0, 1.548, -7.38), V(0, 1.552, -7.52)]; C, t, u, L = egri(P, 70); N, B = cerceve(t, V(0, 1, 0)); fi = np.linspace(0, 2 * np.pi, 40, endpoint=False); w = PchipInterpolator([0, .15, .5, .8, .95, 1], [.10, .125, .115, .085, .05, .012])(u); h = PchipInterpolator([0, .2, .6, .9, 1], [.05, .045, .032, .018, .006])(u)
    c, s = np.cos(fi), np.sin(fi); oluk = 1 - .45 * np.exp(-(s / .16) ** 2)[None] * (c > 0)[None] * np.clip(u[:, None] / .1, 0, 1); F, S = np.meshgrid(fi, u); g = 1 + .05 * _g(np.cos(F) * 4, S * 26, 9) * (np.cos(F) > 0); X = C[:, None] + (h[:, None] * (np.sign(c) * np.abs(c) ** .8)[None] * oluk * g)[..., None] * N[:, None] + (w[:, None] * s[None])[..., None] * B[:, None]; v, f = halkalar(X, uc=C[-1] + t[-1] * .012); T.ekle(v, f, 'dil', np.r_[np.repeat(u, 40), 0, 1], 'dil', 'dil')

def dudak_egrisi(k, n=400):
    """Ağız çizgisinin dıştan izi (sağ yarı): önden köşeye. Ağız oyulmadan önceki kafadan ışınla."""
    A = k.kafa_kabuk; fi = np.linspace(0, np.pi / 2, 60); mz = -7.55; L = []
    for a in fi: d = V(math.sin(a), 0, -math.cos(a)); L.append((V(0, 1.56, mz), d))
    for z in np.linspace(-7.53, -6.60, 90): L.append((V(0, 0, z), V(1, 0, 0)))
    P = []
    for o, d in L:
        s = np.linspace(.03, .55, 260); q = o + s[:, None] * d; q[:, 1] = KF.agiz_y(q[:, 2]); v = AL.deger(q, A, 4); i = np.argmax(v > 0); t = v[i - 1] / (v[i - 1] - v[i] + 1e-12); P.append(q[i - 1] * (1 - t) + q[i] * t)
    P = np.array(P); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, t[-1], n); return np.stack([np.interp(u, t, P[:, q]) for q in range(3)], 1), t[-1]

UST = [(.0125, .052, .0125), (.046, .062, .0135), (.085, .056, .0125), (.125, .070, .0145), (.170, .092, .018), (.222, .064, .0145), (.272, .072, .0155), (.330, .122, .0225), (.392, .098, .0195), (.450, .070, .016), (.506, .082, .017), (.562, .062, .015), (.618, .068, .015), (.674, .052, .0135), (.728, .054, .013), (.784, .042, .012)]  # yer (dudak eğrisi oranı), boy, yarıçap
ALT = [(.024, .046, .0115), (.068, .056, .013), (.106, .084, .0165), (.148, .056, .013), (.196, .050, .013), (.246, .062, .014), (.300, .052, .0135), (.362, .050, .013), (.421, .078, .017), (.478, .056, .014), (.534, .050, .013), (.590, .052, .013), (.646, .044, .012), (.702, .042, .012)]
def dis_yerleri(k):
    """Diş kökleri: (üst mü, kök, yön, geri, boy, r)"""
    E, L = dudak_egrisi(k); T = bir(np.gradient(E, axis=0)); D = bir(np.cross(T, V(0, 1, 0))); D = D * np.sign((D * (E - V(0, 0, -7.3)) * [1, 0, 1]).sum(1))[:, None]; out = []
    for ust, LI in ((1, UST), (0, ALT)):
        for j, (s, b, r) in enumerate(LI):
            i = int(np.clip(s, 0, 1) * (len(E) - 1)); e, d, t = E[i], D[i], T[i]; g = KF.agiz_g(e[2]) / 2; ra = (AL.ras(j, 5 + ust) - .5)
            if ust: p = e - d * (.017 + r * .9) + V(0, g + .012, 0); y = bir(V(0, -1, 0) + d * (.10 + .06 * ra) + t * (.10 * ra))
            else: p = e - d * (.040 + r * 1.0) + V(0, -g - .012, 0); y = bir(V(0, 1, 0) + d * (.10 + .08 * ra) + t * (.12 * ra))
            out.append((ust, p, y, bir(t - y * (t @ y)), b + .018, r))
    return out

def hepsi(k, bacak=True, plakalar=True):
    T = Torba()
    for s, S in ((1, 'r'), (-1, 'l')):
        for i, (ad, (P, R)) in enumerate(KF.BOYNUZ.items()):
            Q = np.array(P); Q = Q + (np.array([AL.ras(i * 7 + q, 11 + s) - .5 for q in range(3)]) * .02)[None] * np.linspace(0, 1, len(Q))[:, None] ** 2; boynuz(T, Q, R, ad + '_' + S, 'cene' if ad == 'cene' else 'kafa', s, 20 + i * 3 + (s > 0), halka_say=26 if ad == 'buyuk' else 9, n=220 if ad == 'buyuk' else 90, m=64 if ad == 'buyuk' else 40, burma=.7 * s, kirik={('buyuk', -1): .90, ('yanak2', 1): .82}.get((ad, s), 1.0))
        goz(T, s, 'goz_' + S)
        for ust, p, y, g, b, r in k.disler: f = V(s, 1, 1); q = 1 + .12 * (AL.ras(int(abs(p[2]) * 997), 31 + s) - .5); dis(T, p * f, y * f, g * f, b * q, r, 'kafa' if ust else 'cene')
        if bacak:
            for ad, p, y, yc in k.pence: arka = ad.startswith('arp'); pence(T, p, y, yc, ad + '_' + S, ad + '_' + S, s, (.36 if arka else .31) * (1 if ad[-1] != '4' else .85))
    dil(T)
    if plakalar:
        for i, (c, t, n, H, L, kal) in enumerate(k.plaka): plaka(T, c, t, n, H, L, kal, 100 + i * 5, c, 'plaka%d' % i, kes={7: .74, 13: .80, 22: .66, 31: .78, 38: .70, 47: .76}.get(i, 1.0))
        kuyruk_bicagi(T, k)
    return T

def kuyruk_bicagi(T, k):
    """Kuyruk ucunda yaprak biçimli çift bıçak: yatay, hafif V, orta damarlı, dış kenarı çentikli."""
    for s in (1, -1):
        z = np.array([10.05, 10.32, 10.65, 11.00, 11.35, 11.78]); C = np.stack([s * np.array([.020, .085, .148, .160, .120, .055]), np.array([-.040, -.022, .002, .030, .064, .115]), z], 1); c, t, u, L = egri(C, 130); w = PchipInterpolator([0, .10, .28, .46, .70, .88, 1], [.030, .078, .158, .172, .118, .056, .004])(u); h = PchipInterpolator([0, .12, .5, 1], [.034, .034, .022, .003])(u); fi = np.linspace(0, 2 * np.pi, 72, endpoint=False); yuk = bir(V(-.20 * s, 1, 0)); N = bir(yuk - (t @ yuk)[:, None] * t); B = np.cross(t, N); B = B * np.sign(B[:, :1] * s); a, q = np.cos(fi), np.sin(fi); F, S = np.meshgrid(fi, u)
        dis = a > 0; ke = np.abs(a) ** 5; cen = 1 - ke[None] * (np.clip(_g(S * 11 + 4 * dis, S * 0 + 2.2 * s, 61) - .15, 0, 1) * .55 + .10 * np.clip(_g(S * 34 + 9 * dis, S * 0 + 1.2 * s, 62), 0, 1)) * np.where(dis, 1, .35)[None] * np.clip((S - .10) / .1, 0, 1)
        ciz = 1 + .9 * np.exp(-((a[None] + .10) / .12) ** 2) * (1 - S) ** .4 + .14 * _g(a[None] * 7 + 9 + S * 3, S * 5, 63 + s) + .06 * np.sin((S * 30 - np.abs(a[None] + .1) * 7) * 2); X = c[:, None] + (w[:, None] * (a[None] - .06) * cen)[..., None] * B[:, None] + (h[:, None] * (np.sign(q) * np.abs(q) ** 1.35)[None] * ciz)[..., None] * N[:, None]; v, f = halkalar(X, uc=c[-1]); T.ekle(v, f, 'plaka', np.r_[np.repeat(u, 72), 0, 1], 'kuyruk9', 'bicak')

RENK = {10: ((.30, .22, .14), (.012, .009, .008)), 11: ((.10, .040, .028), (.010, .007, .006)), 12: ((.42, .30, .17), (.72, .62, .46)), 13: ((.16, .11, .07), (.010, .008, .007)), 14: ((.22, .035, .03), (.30, .06, .045)), 15: ((.55, .16, .01), (.5, .4, .3))}
def renkle(v, tip, kok):
    """Basit renk (son3 için)."""
    c = np.zeros((len(v), 3)); pr = np.full(len(v), .45)
    for t, (a, b) in RENK.items():
        m = tip == t; q = kok[m][:, None]; q = np.clip((q - .08) / .62, 0, 1) ** .8 if t in (10, 13) else q; c[m] = np.array(a) * (1 - q) + np.array(b) * q
    m = tip == 15
    if m.any():
        w = v[m]; s = np.sign(w[:, :1]); b = KF.BAKIS * np.concatenate([s, np.ones((len(w), 2))], 1); d = bir(w - KF.GOZ * np.concatenate([s, np.ones((len(w), 2))], 1)); a = np.arccos(np.clip((d * b).sum(1), -1, 1)); t = bir(np.cross(np.repeat(V(0, 1, 0)[None], len(w), 0), b)); x = (d * t).sum(1); y = d[:, 1] - (d * b).sum(1) * b[:, 1]; an = np.arctan2(y, x); iris = np.stack([.62 + .2 * np.sin(an * 23) * .5, .20 + .10 * np.sin(an * 23 + 1) * .5, .012 + 0 * an], 1) * (1 - .55 * (a[:, None] / .56) ** 3); g = np.where((a < .56)[:, None], iris, V(.16, .05, .02)); g = np.where(((np.abs(x) / .085) ** 1.6 + (np.abs(y) / .46) ** 1.6 < 1)[:, None], V(.002, .002, .002), g); g = np.where(((a > .53) & (a < .62))[:, None], V(.02, .006, .003), g); c[m] = g; pr[m] = .06
    pr[tip == 12] = .25; pr[tip == 14] = .3; return c, pr
def topla(T): return np.concatenate(T.v), np.concatenate(T.f), np.concatenate(T.tip), np.concatenate(T.kok)
