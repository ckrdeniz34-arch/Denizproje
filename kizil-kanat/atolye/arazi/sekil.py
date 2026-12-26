"""Yükseklik alanına sığmayan kayalar: doğal kemer, su içindeki sütunlar. Uzaklık alanı (SDF) olarak yontulur, arazi ağına katılır; oyunun çarpışması için 2 m'lik kaba uzaklık ızgarası da yazılır.
haritalar/<ad>.json 'sekiller': [{tur:'kemer', x, z, yon, en (açıklık), boy (açıklık yüksekliği), kalin, tepe}, {tur:'sutun', x, z, r, h, egik}]"""
from yuzey import *
from yuzey import _ss, _bloklar, _h3

@nb.njit(cache=True, inline='always')
def _yb(a, b, k): h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25  # yumuşak birleşim
@nb.njit(cache=True)
def _alan(x, y, z, L, tur, t):
    """bir noktadaki uzaklık; L: listenin sayıları"""
    d = 1e9
    for i in range(len(L)):
        o = L[i]; ca = math.cos(o[2]); sa = math.sin(o[2]); dx = x - o[0]; dz = z - o[1]; u = dx * ca + dz * sa; v = dx * sa - dz * ca
        if tur[i] == 0:  # kemer: kalın duvar - açıklık. o: x z yön en/2 boy kalın tepe solEn sağEn
            a, b, kal, tep, se, sg = o[3], o[4], o[5], o[6], o[7], o[8]; wy = y + 3.2 * fbm3(u / 17, y / 21, v / 15, 2, t); wu = u + 3.0 * fbm3(u / 19, y / 26, v / 17, 2, t + 5)
            ust = tep * (1.04 - .10 * _ss(-.6, .2, wu / a) - .12 * _ss(.2, 1.1, wu / a) - .30 * _ss(.9, 1.9, wu / a)) + 4.2 * g3(wu / 13., 1.7, v / 19, t + 9) + 2.2 * g3(wu / 5.5, 4.2, v / 9, t + 10) - .0085 * max(abs(wu + 9) - 10, 0.) ** 2; ustd = (wy - ust) * .8; e = kal * (.5 + .22 * (1 - _ss(0., tep, wy)) + .10 * _ss(.9, 1.5, -wu / a)); yan = abs(v + 2.2 * g3(u / 23, y / 31, 3.3, t + 7)) - e
            uc = max(-(wu + a + se), wu - a - sg) + .10 * (wy - 6); g = max(ustd, max(yan, uc)); q = ((abs(wu) / a) ** 2.5 + (max(wy - 7., 0.) / (b - 7.)) ** 2.2); ac = (q ** .42 - 1) * a * .82; ac = min(ac, 60.); dl = max(g, -ac) if abs(g + ac) > 6 else max(g, -ac) + (6 - abs(g + ac)) ** 2 / 24
        else:  # sütun: r h eğik. Üç yapışık kaya direği: ana gövde ve dibindeki iki alçak omuz
            r, h, eg = o[3], o[4], o[5]; wy = y + 2.5 * fbm3(u / 13, y / 17, v / 13, 2, t); dl = 1e9
            for e in range(3):
                q = _h3(e, 1, i, t); a = 2.1 * e + 1.7 * q; uz = 0. if e == 0 else r * (.72 + .35 * q); hh = h * (1. if e == 0 else .68 - .22 * e + .10 * q); rr0 = r * (1. if e == 0 else .72 - .12 * e); k = max(wy, 0.) / hh; du = u - eg * wy - math.cos(a) * uz; dv = v - math.sin(a) * uz; c1 = math.cos(a * 1.7); s1 = math.sin(a * 1.7); p1 = du * c1 + dv * s1; p2 = -du * s1 + dv * c1
                rr = rr0 * (1.22 - .50 * k ** 1.5) * (1 + .30 * g3(du / 7, y / 21, dv / 7, t + 3 + e)); yu = max((abs(p1) ** 3.2 + abs(p2 * 1.16) ** 3.2) ** (1 / 3.2) - rr, (wy + .55 * p1 + 2.5 * g3(p1 / 4, 3.3, p2 / 4, t + 6 + e) - hh) * .7); dl = _yb(dl, yu, 1.6) if e else yu
        d = min(d, dl)
    return d
@nb.njit(cache=True, parallel=True)
def _izgara(o, n, adim, L, tur, t, ince):
    f = np.empty((n[0], n[1], n[2]), np.float32)
    for i in nb.prange(n[0]):
        for k in range(n[1]):
            for j in range(n[2]):
                x = o[0] + j * adim; y = o[1] + k * adim; z = o[2] + i * adim; d = _alan(x, y, z, L, tur, t)
                if ince and abs(d) < 9:
                    wx = 2.4 * fbm3(x / 25, y / 40, z / 25, 2, t + 11); wz = 2.4 * fbm3(x / 25, y / 40, z / 25, 2, t + 12); q = 1.5 * fbm3(x / 34, y / 44, z / 34, 2, t + 13) + _bloklar(x + wx, y + wz, z + wz, 15., 24., .5, 1.35, .7, 1.3, t + 21) + .8 * _bloklar(x + wx * .5, y, z + wz * .5, 5.6, 9., .62, .75, .35, .9, t + 31); r = (y + 3.5 * fbm3(x / 30, y / 90, z / 30, 2, t + 41)) / 8.5; a, w, e = aralik(r, t + 42); q += 1.0 * (1 - w) ** 1.5 * _ss(0., .12, w) * _ss(-.2, .3, g3(x / 21, a * 3.1, z / 21, t + 43)); d -= q * _ss(9., 5., abs(d))
                f[i, k, j] = d
    return f
@nb.njit(cache=True)
def alan_agi(f, o, adim):
    """genel yüzey ağı (f < 0 içi)"""
    a, b, c = f.shape; no = np.full((a, b, c), -1, np.int64); P = []; F = []
    for i in range(a - 1):
        for k in range(b - 1):
            for j in range(c - 1):
                s = 0; x = 0.; y = 0.; z = 0.
                for e in range(12):
                    if e < 4: p = (i + (e & 1), k + (e >> 1), j); q = (p[0], p[1], j + 1)
                    elif e < 8: p = (i + (e & 1), k, j + ((e >> 1) & 1)); q = (p[0], k + 1, p[2])
                    else: p = (i, k + (e & 1), j + ((e >> 1) & 1)); q = (i + 1, p[1], p[2])
                    u = f[p]; v = f[q]
                    if (u < 0) != (v < 0): t = u / (u - v); z += p[0] + (q[0] - p[0]) * t; y += p[1] + (q[1] - p[1]) * t; x += p[2] + (q[2] - p[2]) * t; s += 1
                if s: no[i, k, j] = len(P); P.append((o[0] + x / s * adim, o[1] + y / s * adim, o[2] + z / s * adim))
    for i in range(1, a - 1):
        for k in range(1, b - 1):
            for j in range(1, c - 1):
                u = f[i, k, j] < 0
                for e in range(3):
                    v = (f[i, k, j + 1] if e == 0 else f[i, k + 1, j] if e == 1 else f[i + 1, k, j]) < 0
                    if u == v: continue
                    if e == 0: q = (no[i - 1, k - 1, j], no[i - 1, k, j], no[i, k, j], no[i, k - 1, j])
                    elif e == 1: q = (no[i - 1, k, j - 1], no[i, k, j - 1], no[i, k, j], no[i - 1, k, j])
                    else: q = (no[i, k - 1, j - 1], no[i, k - 1, j], no[i, k, j], no[i, k, j - 1])
                    if min(q) < 0: continue
                    if not u: q = (q[3], q[2], q[1], q[0])
                    F.append((q[0], q[1], q[2])); F.append((q[0], q[2], q[3]))
    return np.array(P), np.array(F)
def sayilar(m):
    L, tur = [], []
    for s in m.get('sekiller', []):
        a = math.radians(s.get('yon', 0))
        if s['tur'] == 'kemer': tur.append(0); L.append([s['x'], s['z'], a, s['en'] / 2, s['boy'], s['kalin'], s['tepe'], s.get('sol', 26), s.get('sag', 17)])
        else: tur.append(1); L.append([s['x'], s['z'], a, s['r'], s['h'], s.get('egik', 0), 0, 0, 0])
    return np.array(L, float).reshape(-1, 9), np.array(tur, 'i4')
def kutular(L, tur):
    """birbirine yakın şekilleri ayrı ayrı ızgaralara koy: [(kutu alt, kutu üst, sıra no)]"""
    o = []
    for i, (l, t) in enumerate(zip(L, tur)):
        if t == 0: r = l[3] + max(l[7], l[8]) + 12; c, s = abs(math.cos(l[2])), abs(math.sin(l[2])); q = l[5] * .75 + 12; ex, ez = r * c + q * s, r * s + q * c; h = l[6] + 10
        else: ex = ez = l[3] * 1.5 + 10 + abs(l[5]) * l[4]; h = l[4] + 8
        o.append((np.array([l[0] - ex, -38, l[1] - ez]), np.array([l[0] + ex, h, l[1] + ez]), i))
    return o
def _temizle(f):
    """kopuk ince parçaları at, yüzeyi yarım metre yumuşat"""
    from scipy.ndimage import label
    f = gaussian_filter(f, .75); e, n = label(f < 0)
    if n > 1: s = np.bincount(e.ravel()); s[0] = 0; f = np.where((f < 0) & (e != s.argmax()), .4, f)
    return f
def yap(m, adim=1.):
    L, tur = sayilar(m); A = []
    for lo, hi, i in kutular(L, tur): n = np.ceil((hi - lo) / adim).astype(int) + 1; f = _izgara(lo, np.array([n[2], n[1], n[0]]), adim, L[i:i + 1], tur[i:i + 1], 700 + i * 60, True); A.append(alan_agi(_temizle(f), lo, adim))
    return A
def kaba(m, adim=2.):
    """oyun için: kutu başına i1 uzaklık (0.25 m birim, ±31 m)"""
    L, tur = sayilar(m); o = []
    for lo, hi, i in kutular(L, tur): lo = np.floor(lo); n = np.ceil((hi - lo) / adim).astype(int) + 1; f = _izgara(lo, np.array([n[2], n[1], n[0]]), adim, L[i:i + 1], tur[i:i + 1], 700 + i * 60, True); o.append((lo, n, np.clip(np.round(f * 4), -127, 127).astype('i1')))
    return o
if __name__ == '__main__':
    import bak3b; m = harita(sys.argv[1]); A = yap(m); P = np.concatenate([a[0] for a in A]); F = np.concatenate([a[1] + s for a, s in zip(A, np.cumsum([0] + [len(a[0]) for a in A]))]); print(P.shape, F.shape, P.min(0), P.max(0)); s = m['sekiller'][0]; x, z = s['x'], s['z']
    P2 = np.concatenate([P, [[x - 900, 0, z - 900], [x + 900, 0, z - 900], [x + 900, 0, z + 900], [x - 900, 0, z + 900]]]); n = len(P); F2 = np.concatenate([F, [[n, n + 2, n + 1], [n, n + 3, n + 2]]]); bak3b.goster(P2, F2, f"{CALISMA}/sekil.png", [(x + 20, 22, z + 130, -6, 5, 60), (x - 110, 30, z + 90, 40, 2, 60), (x + 30, 25, z - 120, 192, 4, 60), (x, 18, z + 45, 5, 14, 75)])
