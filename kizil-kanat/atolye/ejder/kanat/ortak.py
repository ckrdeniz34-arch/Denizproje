"""Kanat işinin ortak ölçüleri: iskelet, parmak eğrileri, zarın kuşbakışı düzlemi, dış hat."""
import json, os, numpy as np
B = os.path.dirname(os.path.abspath(__file__)) + '/'
OYUN = '/home/user/Denizproje/kizil-kanat/'
D = json.load(open(OYUN + 'atolye/ejder/iskelet.json'))
AD = [k['ad'] for k in D['kemik']]; ANA = [k['ana'] for k in D['kemik']]; NO = {a: i for i, a in enumerate(AD)}
P = {k['ad']: np.array(k['p'], float) for k in D['kemik']}; UC = {k: np.array(v, float) for k, v in D['uc'].items()}
KESIT = np.array(D['kesit'])
OMUZ, DIRSEK, BILEK = P['kol_r'], P['onkol_r'], P['bilek_r']
# kuşbakışı düzlem: 1 metre = PX piksel, sol üst köşe (X0, Z0)
PX = 160.; X0, Z0 = .30, -2.42; GEN, YUK = 2048, 1152

def birim(a, eksen=-1): return a / np.maximum(np.linalg.norm(a, axis=eksen, keepdims=True), 1e-12)

def egri(N, n=400, usb=.5):
    """Noktalardan geçen yumuşak eğri (centripetal Catmull-Rom), yay boyuna göre eşit aralıklı n nokta ve düğümlerin yay oranı."""
    N = np.asarray(N, float); N = np.concatenate([[2 * N[0] - N[1]], N, [2 * N[-1] - N[-2]]]); L = []; dugum = [0]
    for i in range(len(N) - 3):
        p0, p1, p2, p3 = N[i:i + 4]; t0 = 0; t1 = t0 + np.linalg.norm(p1 - p0) ** usb; t2 = t1 + np.linalg.norm(p2 - p1) ** usb; t3 = t2 + np.linalg.norm(p3 - p2) ** usb
        t = np.linspace(t1, t2, 200)[:, None]
        A1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; A2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; A3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
        B1 = (t2 - t) / (t2 - t0) * A1 + (t - t0) / (t2 - t0) * A2; B2 = (t3 - t) / (t3 - t1) * A2 + (t - t1) / (t3 - t1) * A3
        C = (t2 - t) / (t2 - t1) * B1 + (t - t1) / (t2 - t1) * B2; L.append(C[:-1] if i < len(N) - 4 else C); dugum.append(dugum[-1] + len(L[-1]))
    Q = np.concatenate(L); u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); d = u[np.minimum(dugum, len(u) - 1)] / u[-1]
    y = np.linspace(0, u[-1], n); return np.stack([np.interp(y, u, Q[:, k]) for k in range(Q.shape[1])], 1), d

PARMAK = {}  # parmak: (eğri noktaları, düğüm oranları [bilek, a, b, c, uç])
for p in ('p1', 'p2', 'p3', 'p4'): PARMAK[p] = egri([BILEK, P[p + 'a_r'], P[p + 'b_r'], P[p + 'c_r'], UC[p + '_r']])
KOL, KOLd = egri([OMUZ, DIRSEK, BILEK], usb=.5)
# kol ekseni: düz kemikler, dirsekte küçük yuvarlatma (kasılı kol eğrisel durmaz)
def kol_eksen(n=400, yum=.16):
    a = np.linalg.norm(DIRSEK - OMUZ); b = np.linalg.norm(BILEK - DIRSEK); y = np.linspace(0, a + b, 4000); q = np.where((y < a)[:, None], OMUZ + (DIRSEK - OMUZ) * (y / a)[:, None], DIRSEK + (BILEK - DIRSEK) * ((y - a) / b)[:, None])
    k = int(yum / (y[1] - y[0])); g = np.hanning(2 * k + 1); g /= g.sum(); qq = np.stack([np.convolve(np.pad(q[:, i], k, mode='reflect', reflect_type='odd'), g, 'valid') for i in range(3)], 1)
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(qq, axis=0), axis=1))]); s = np.linspace(0, u[-1], n); return np.stack([np.interp(s, u, qq[:, i]) for i in range(3)], 1), a / (a + b)

def bezier(P0, P1, P2, P3, n=200):
    t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 3 * P0 + 3 * t * (1 - t) ** 2 * P1 + 3 * t * t * (1 - t) * P2 + t ** 3 * P3
def esit(Q, n):
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); y = np.linspace(0, u[-1], n); return np.stack([np.interp(y, u, Q[:, k]) for k in range(Q.shape[1])], 1)
def don2(d, a): c, s = np.cos(a), np.sin(a); return np.array([c * d[0] - s * d[1], s * d[0] + c * d[1]])
xz = lambda p: np.asarray(p)[..., [0, 2]]

def govde_yan(z, y):
    """Kılavuz gövdenin z kesitinde, y yüksekliğindeki yarım genişliği."""
    cy, g, u, a = [np.interp(z, KESIT[:, 0], KESIT[:, i]) for i in range(1, 5)]; r = np.where(y > cy, (y - cy) / u, (cy - y) / a); return g * np.sqrt(np.clip(1 - r * r, 0, 1))

# --- zarın dış hattı (kuşbakışı x,z) ---
def yay(p, q, a1=.46, a2=.46, b1=20, b2=20):
    """İki parmak ucu arasında gergin arka kenar; uçlarda parmağa teğete yakın girer."""
    c1, c2 = xz(PARMAK[p][0]), xz(PARMAK[q][0]); T1, T2 = c1[-1], c2[-1]; d1, d2 = birim(c1[-1] - c1[-30]), birim(c2[-1] - c2[-30]); c = np.linalg.norm(T2 - T1)
    e = T2 - T1; s1 = np.sign(d1[0] * e[1] - d1[1] * e[0])  # içe dönme yönü
    return esit(bezier(T1, T1 - a1 * c * don2(d1, -s1 * np.radians(b1)), T2 - a2 * c * don2(d2, s1 * np.radians(b2)), T2), 300)
ARKA = {'p1p2': yay('p1', 'p2', .50, .44, 17, 20), 'p2p3': yay('p2', 'p3', .47, .42, 18, 20), 'p3p4': yay('p3', 'p4', .45, .42, 18, 19)}
_t4 = xz(PARMAK['p4'][0]); _d4 = birim(_t4[-1] - _t4[-30]); GOVDE_UC = np.array([.40, UC['zar_govde_r'][2]])  # iki yontunun da derisinin içinde (iskelet.json'daki .52 ince gövdede dışarıda kalıyor)
ARKA['p4g'] = esit(bezier(_t4[-1], _t4[-1] - 2.55 * don2(_d4, np.radians(-27)), GOVDE_UC + np.array([2.1, -.95]), GOVDE_UC), 400)
# eski yaralar: kenar çentikleri (kenar, oran, derinlik, genişlik, eğiklik)
CENTIK = [('p1p2', .30, .105, .070, .3), ('p1p2', .66, .050, .055, -.2), ('p2p3', .41, .235, .085, .25), ('p2p3', .80, .055, .050, .1), ('p3p4', .33, .075, .070, -.3), ('p3p4', .74, .130, .075, .2),
          ('p4g', .20, .145, .100, .3), ('p4g', .45, .050, .060, 0), ('p4g', .585, .095, .075, -.3), ('p4g', .84, .060, .060, .2)]
def centikle(ad, Q, n=1200):
    """Arka kenara çentik ve hafif dalga işler (Q düzgün eğri)."""
    Q = esit(Q, n); l = np.linspace(0, 1, n); L = np.linalg.norm(np.diff(Q, axis=0), axis=1).sum(); T = birim(np.gradient(Q, axis=0)); I = np.stack([T[:, 1], -T[:, 0]], 1); m = Q.mean(0); W = xz(BILEK) if ad != 'p4g' else np.array([3., -.8]); I *= np.sign(((W - m) * I[n // 2]).sum())  # içe bakan yön
    r = np.random.default_rng(sum(map(ord, ad))); g = np.zeros(n); y = np.zeros(n)
    for k in range(3, 9): g += .0085 / (k / 3) * np.sin(2 * np.pi * k * l + r.uniform(0, 6.3)) * r.uniform(.4, 1.2)
    g *= np.clip(np.minimum(l, 1 - l) / .08, 0, 1)
    for a, o, d, w, e in CENTIK:
        if a == ad: x = (l - o) * L; b = np.exp(-np.abs(x / (w * np.where(x > 0, 1 + e, 1 - e))) ** 1.30 * 1.9); g += d * b; y += .10 * e * d * b * np.sign(d)
    return Q + I * g[:, None] + T * y[:, None]
ARKA_DUZ = ARKA; ARKA = {a: centikle(a, q) for a, q in ARKA.items()}
# yan çizgisi: omuzdan zar_govde'ye, kılavuz gövdenin 7 cm içinde
def yan_cizgi(n=200):
    z = np.linspace(OMUZ[2] + .10, UC['zar_govde_r'][2], n); t = (z - z[0]) / (z[-1] - z[0]); y = .70 + (UC['zar_govde_r'][1] - .70) * t - .10 * np.sin(np.pi * t) * (1 - t)
    from scipy.interpolate import PchipInterpolator  # iki taslak yontunun ölçülen yan yüzeyinin 8-10 cm içi
    x = PchipInterpolator([-1.35, -1.0, -.64, -.1, .43, .79, 1.15, 1.5, 1.86, 2.22, 2.57, 2.75], [.58, .61, .61, .62, .59, .52, .385, .375, .44, .51, .43, .40])(z); return np.stack([x, y, z], 1)
YAN = yan_cizgi()
# ön kenar: zar_on -> bileğin önü; hafif geriye çekik kiriş
ON_BAS = UC['zar_on_r'] + np.array([-.02, -.06, 0]); ON_SON = BILEK + np.array([-.02, -.02, -.10])
_o = bezier(xz(ON_BAS), xz(ON_BAS) + np.array([1.55, .42]), xz(ON_SON) + np.array([-1.7, .34]), xz(ON_SON), 300); ON = esit(_o, 300)
def parmak_r(u): return .085 * (1 - u) ** .85 + .014  # kaba yarıçap
