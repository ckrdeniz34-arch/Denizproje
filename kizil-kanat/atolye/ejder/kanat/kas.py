"""Kolun, bileğin ve parmakların yontusu: kas, kemik ve kirişler yuvarlak konilerden oluşan demetler; yumuşak birleşim uzaklık alanı."""
from ortak import *
from yuzey import KOL_E, KOL_DIR
import numba as nb

# --- yerel çerçeveler: D uca, N sırt (yukarı), S arka kenar tarafı ---
def cerceve(D, yuk=(0, 1, 0)):
    D = birim(np.asarray(D, float)); N = np.asarray(yuk, float) - D * np.sum(D * np.asarray(yuk, float), -1, keepdims=True); N = birim(N); return D, N, np.cross(D, N)
class _Kon(list):
    no = 0
    def append(self, q): super().append([*q, self.no])
KON = _Kon()  # koni: ax ay az ar  bx by bz br  k  tüp  demet no
def yeni(): KON.no += 1
def demet(yol, yari, k=.03, n=10, tup=0, bas=(1., 1.)):
    """Eğri boyunca kalınlığı değişen demet. yol: kontrol noktaları (dünya), yari: [(oran, yarıçap)]"""
    yeni(); C, _ = egri(yol, n=n + 1) if len(yol) > 2 else (np.linspace(yol[0], yol[1], n + 1), 0); t = np.linspace(0, 1, n + 1); y = np.array(yari, float)
    from scipy.interpolate import PchipInterpolator
    r = PchipInterpolator(y[:, 0], y[:, 1])(t) if len(y) > 2 else np.interp(t, y[:, 0], y[:, 1])
    for i in range(n): KON.append([*C[i], r[i], *C[i + 1], r[i + 1], k, tup])
def ig(tepe, r, uc0=.02, uc1=.02, guc=1.):
    """İğ biçimli kas: uçta kiriş, tepede karın."""
    t = np.linspace(0, 1, 9); a = np.where(t < tepe, t / tepe, (1 - t) / (1 - tepe)); s = np.sin(np.pi / 2 * a) ** (1.35 * guc); return [(x, (uc0 if x < tepe else uc1) * (1 - q) + r * q) for x, q in zip(t, s)]

# ---------- üst kol ----------
Du, Nu, Su = cerceve(DIRSEK - OMUZ); Lu = np.linalg.norm(DIRSEK - OMUZ)
Da, Na, Sa = cerceve(BILEK - DIRSEK); La = np.linalg.norm(BILEK - DIRSEK)
U = lambda t, n, s: OMUZ + Du * t * Lu + Nu * n + Su * s
A = lambda t, n, s: DIRSEK + Da * t * La + Na * n + Sa * s
T_KOL, T_P1, T_P2, T_P3, T_P4, T_BP = 0, 1, 2, 3, 4, 5
def kur_kol():
    demet([U(-.12, 0, 0), U(.5, .01, .0), U(1, 0, 0)], [(0, .17), (.5, .135), (1, .135)], .04, 8)  # pazu kemiği
    demet([U(-.16, .10, -.05), U(.12, .125, -.05), U(.52, .05, -.03)], [(0, .27), (.42, .255), (.8, .13), (1, .04)], .045, 10)  # omuz başı
    demet([U(-.16, .0, .16), U(.12, .01, .17), U(.44, .03, .10)], [(0, .27), (.4, .22), (1, .05)], .045, 9)  # sırt kası kirişi
    demet([U(-.16, -.12, -.12), U(.12, -.12, -.15), U(.46, -.05, -.09)], [(0, .29), (.4, .235), (1, .05)], .045, 9)  # göğüs kası
    demet([U(.12, -.06, -.10), U(.5, -.075, -.145), U(.97, -.03, -.06)], ig(.56, .138, .03, .03), .022, 11)  # pazı
    demet([U(.38, .06, -.10), U(.72, .055, -.105), U(1.03, .03, -.07)], ig(.5, .085, .02, .02), .02, 9)  # pazı altı kas
    demet([U(.02, .06, .13), U(.42, .075, .165), U(.95, .03, .135)], ig(.44, .145, .04, .035), .022, 11)  # arka kol uzun baş
    demet([U(.12, .13, .02), U(.45, .150, .045), U(.90, .06, .10)], ig(.46, .108, .02, .02), .02, 10)  # arka kol yan baş
    demet([U(.15, -.10, .07), U(.5, -.10, .09), U(.92, -.04, .10)], ig(.5, .10, .02, .02), .022, 9)  # arka kol iç baş
    # ---------- dirsek ----------
    dk = DIRSEK - Da * .185 + Su * .055  # dirsek çıkıntısı: ön kolun geriye uzantısı
    demet([A(.10, -.01, .07), A(.0, .0, .06), dk], [(0, .085), (.6, .105), (1, .078)], .035, 6); demet([U(.86, .045, .135), dk + Nu * .01], [(0, .042), (1, .055)], .02, 4)
    demet([DIRSEK + Nu * .03 - Du * .05, DIRSEK + Nu * .085 + Da * .02], [(0, .11), (1, .085)], .055, 3); demet([DIRSEK - Nu * .03 - Du * .05, DIRSEK - Nu * .09 + Da * .02], [(0, .11), (1, .085)], .055, 3)
    # ---------- ön kol: iki kemik ----------
    demet([A(-.01, .0, -.05), A(.5, .028, -.078), A(1, .012, -.052)], [(0, .095), (.25, .072), (.6, .058), (.85, .064), (1, .09)], .018, 14)  # döner kemik
    demet([A(-.03, -.01, .05), A(.5, -.022, .074), A(1, -.01, .055)], [(0, .10), (.25, .068), (.6, .047), (.85, .05), (1, .075)], .018, 14)  # dirsek kemiği
    demet([A(.02, .05, -.02), A(.18, .118, -.05), A(.55, .072, -.045)], ig(.36, .112, .03, .014), .020, 12)  # sırt açıcı 1
    demet([A(.01, .05, .05), A(.17, .102, .055), A(.50, .058, .045)], ig(.36, .092, .03, .013), .018, 12)  # sırt açıcı 2
    demet([A(-.10, .02, -.13), A(.10, .03, -.152), A(.52, .028, -.10)], ig(.38, .085, .02, .012), .020, 12)  # ön dış kas (dirseği aşar)
    demet([A(.0, -.07, .0), A(.16, -.130, .0), A(.55, -.066, .0)], ig(.36, .128, .03, .016), .022, 12)  # alt bükücü
    demet([A(-.02, -.03, .10), A(.15, -.04, .142), A(.52, -.028, .105)], ig(.36, .092, .02, .012), .020, 12)  # arka bükücü
    demet([A(.50, .075, -.046), A(.8, .078, -.040), A(1.0, .118, -.045)], [(0, .015), (.5, .0165), (1, .020)], .011, 10)  # sırt kirişleri
    demet([A(.46, .060, .046), A(.78, .052, .040), A(1.0, .108, .045)], [(0, .014), (.5, .015), (1, .019)], .011, 10)
    demet([A(.62, .066, -.075), A(.85, .070, -.095), A(1.0, .070, -.12)], [(0, .008), (.5, .013), (1, .018)], .011, 7)
    demet([A(.50, -.070, .0), A(.8, -.072, .0), A(1.0, -.105, .0)], [(0, .017), (.5, .019), (1, .024)], .012, 9)
    demet([A(.04, .012, .0), A(.5, .0, -.004), A(.97, .0, .0)], [(0, .07), (.5, .046), (1, .06)], .02, 12)  # iki kemik arası zar
def kur_bilek():
    W = BILEK; d, n, s = Da, Na, Sa
    q = lambda a, b, c, r, k=.035: yeni() or KON.append([*(W + d * a + n * b + s * c), r, *(W + d * (a + .001) + n * b + s * c), r, k, T_KOL])
    q(-.02, 0, 0, .125); q(.0, .055, -.055, .088, .022); q(.02, .05, .055, .082, .022); q(-.01, .0, -.115, .088, .025); q(.05, .0, .115, .085, .025); q(.11, .02, .02, .105, .03); q(.0, -.06, .0, .095, .03); q(.10, .045, .06, .062, .018)

# ---------- parmaklar ----------
PCAP = dict(p1=1.12, p2=.94, p3=.92, p4=1.02); TIR = .20  # kalınlık çarpanı; parmak ucundaki tırnağın boyu (m)
PC = {}  # parmak ekseni, çerçevesi
for _i, _p in enumerate(('p1', 'p2', 'p3', 'p4')):
    _C, _d = egri([BILEK, P[_p + 'a_r'], P[_p + 'b_r'], P[_p + 'c_r'], UC[_p + '_r']], n=1200); _L = np.linalg.norm(np.diff(_C, axis=0), axis=1).sum(); _x = np.linspace(0, 1, 1200)
    _t = np.linspace(0, 1, 40)[1:]; _y = birim(_C[-1] - _C[-20]); _g = np.cross(_y, birim(np.cross(_y, [0, 1, 0]))); _g = _g * np.sign(-_g[1]); _e = _C[-1] + _y * (_t * TIR * PCAP[_p])[:, None] + _g * (_t ** 2 * .26 * TIR * PCAP[_p])[:, None]  # tırnak: aşağı kıvrık uzantı
    _C = np.concatenate([_C, _e]); _x = np.concatenate([_x, 1 + _t * TIR * PCAP[_p] / _L]); _D, _N, _S = cerceve(np.gradient(_C, _x, axis=0)); PC[_p] = dict(C=_C, x=_x, d=_d, D=_D, N=_N, S=_S, L=_L, no=_i + 1, uc=_x[-1])
def pnok(p, u, n=0., s=0.):
    q = PC[p]; x = q['x']; u = np.asarray(u, float); g = lambda M: np.stack([np.interp(u, x, M[:, k]) for k in range(3)], -1); return g(q['C']) + g(q['N']) * np.asarray(n)[..., None] + g(q['S']) * np.asarray(s)[..., None]
def kur_parmak(p):
    q = PC[p]; k = PCAP[p]; L = q['L']; _, ua, ub, uc, _ = q['d']; T = q['no']; m = lambda x: x / L  # metre -> oran
    u = np.concatenate([np.linspace(0, ub, 22), np.linspace(ub, uc, 18)[1:], np.linspace(uc, 1, 16)[1:], np.linspace(1, q['uc'], 12)[1:]])
    e = q['uc']; y = [(0, .090), (ua + m(.12), .090), (ua + m(.55), .066), ((ua + ub) / 2, .054), (ub - m(.55), .055), (ub - m(.17), .068), (ub, .080), (ub + m(.15), .064), (ub + m(.5), .047), ((ub + uc) / 2, .040), (uc - m(.45), .040), (uc - m(.14), .050), (uc, .059), (uc + m(.13), .046), (uc + m(.45), .034), ((uc + 1) / 2, .029), (1 - m(.25), .024), (1 - m(.05), .0235), (1 + m(.005), .0195), (1 + (e - 1) * .5, .0125), (1 + (e - 1) * .85, .0050), (e, .0012)]
    from scipy.interpolate import PchipInterpolator
    f = PchipInterpolator([a for a, _ in y], [b * k for _, b in y]); q['r'] = f; R = f(u); C = pnok(p, u)
    # kemik iki yandan basık: sırt-karın yönünde ince bir kaydırmayla iki paralel çubuk
    for sg in (1, -1):
        Q = pnok(p, u, sg * R * .16); yeni()
        for i in range(len(u) - 1): KON.append([*Q[i], R[i] * .90, *Q[i + 1], R[i + 1] * .90, .02, T])
    # sırt kirişi: gövde boyunca deriden ayrık, boğumda ikiye açılır
    v = np.linspace(ua, uc + m(.45), 44); r = f(v); ort = r * 1.01 + .000 * k; KR = pnok(p, v, ort); tr = np.interp(v, [ua, ub, uc, uc + m(.45)], [.016 * k, .0125 * k, .009 * k, .003]); yeni()
    for i in range(len(v) - 1): KON.append([*KR[i], tr[i], *KR[i + 1], tr[i + 1], .012, T])
    for b, e in ((ub, 1.), (uc, .72)):
        for sg in (1, -1):  # boğum: iki yan başcık + yan bağ + arka çıkıntı
            r0 = float(f(b)); c = pnok(p, np.array([b - m(.055), b + m(.045)]), np.array([r0 * .50, r0 * .42]), sg * np.array([r0 * .62, r0 * .60])); yeni(); KON.append([*c[0], r0 * .60, *c[1], r0 * .58, .026, T])
            v = np.linspace(b - m(.34 * e), b + m(.34 * e), 9); r = f(v); w = np.sin(np.linspace(0, np.pi, 9)) ** .8; c = pnok(p, v, r * .84 + .004, sg * r * (.12 + .42 * w)); yeni()
            for i in range(8): KON.append([*c[i], .011 * k * e, *c[i + 1], .011 * k * e, .010, T])
        c = pnok(p, np.array([b - m(.05), b + m(.05)]), -np.array([r0 * .75, r0 * .7])); yeni(); KON.append([*c[0], r0 * .55, *c[1], r0 * .5, .02, T])
    v = np.linspace(ua, uc + m(.3), 40); r = f(v); KR = pnok(p, v, -(r * .92 + .0)); tr = np.interp(v, [ua, ub, uc, uc + m(.3)], [.020 * k, .016 * k, .010 * k, .003]); yeni()
    for i in range(len(v) - 1): KON.append([*KR[i], tr[i], *KR[i + 1], tr[i + 1], .014, T])
# başparmak: kısa etli kök + iri kanca pençe
BPC, _ = egri([BILEK + np.array([.0, .03, -.02]), P['basparmak_r'] + np.array([.015, .01, -.02]), P['basparmak_r'] + np.array([.10, .165, -.30]), P['basparmak_r'] + np.array([.225, .275, -.60]), UC['basparmak_r']], n=600)
_D, _N, _S = cerceve(np.gradient(BPC, axis=0)); BP = dict(C=BPC, x=np.linspace(0, 1, len(BPC)), D=_D, N=_N, S=_S, L=np.linalg.norm(np.diff(BPC, axis=0), axis=1).sum(), no=T_BP); PC['bp'] = BP; BP_KOK = .40  # pençe bu orandan başlar
def bp_r(u): return np.interp(u, [0, .16, .27, BP_KOK - .03, BP_KOK, .55, .72, .86, .95, 1], [.092, .084, .070, .071, .058, .050, .038, .023, .011, .002])
def kur_basparmak():
    u = np.linspace(0, 1, 34); C = pnok('bp', u); r = bp_r(u); yeni()
    for i in range(33): KON.append([*C[i], r[i], *C[i + 1], r[i + 1], .02, T_BP])
    c = pnok('bp', np.array([.10, .25, .40]), np.array([.085, .07, .064])); yeni(); [KON.append([*c[i], .020, *c[i + 1], .018, .012, T_BP]) for i in range(2)]
kur_kol(); kur_bilek(); [kur_parmak(p) for p in ('p1', 'p2', 'p3', 'p4')]; kur_basparmak(); KON = np.array(KON, float)

@nb.njit(cache=True, fastmath=True, inline='always')
def koni(px, py, pz, K):
    bx, by, bz = K[4] - K[0], K[5] - K[1], K[6] - K[2]; ax, ay, az = px - K[0], py - K[1], pz - K[2]; bb = bx * bx + by * by + bz * bz
    t = (ax * bx + ay * by + az * bz) / bb; t = 0. if t < 0 else (1. if t > 1 else t); x, y, z = ax - bx * t, ay - by * t, az - bz * t; return (x * x + y * y + z * z) ** .5 - (K[3] + (K[7] - K[3]) * t)
@nb.njit(cache=True, fastmath=True, inline='always')
def yumin(a, b, k):
    h = k - abs(a - b)
    if h <= 0: return min(a, b)
    return min(a, b) - h * h / (4 * k)
