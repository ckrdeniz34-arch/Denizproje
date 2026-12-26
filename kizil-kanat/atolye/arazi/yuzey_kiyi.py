"""Kıyı kayası: koyu bazalt ve kumtaşı. yuzey.py'nin granit kaymasının yerine geçer: yatık katmanlar (bütün kıyıda aynı eğim), dikey yarıklar ve payandalar, eklem blokları, su kotunda dalga oyuğu, mağaralar.
ag_kiyi.py ve sekil_kiyi.py kullanır. Bütün uzunluklar metre."""
from yuzey import *
from yuzey import _ss, _h3, _oku, _bloklar

#          0 diklik iri, 1 diklik ince, 2 katman eğimi (tan), 3 katman yönü (rad; katman bu yana alçalır), 4 kalın katman, 5 çıkması, 6 ince katman, 7 çıkması, 8 yarık arası, 9 yarık derinliği, 10 blok eni, 11 blok boyu, 12 blok genliği, 13 oyuk derinliği, 14 oyuk tepesi (y), 15 örnek yarıçapı, 16 iri şişkinlik, 17 yatık yüzdeki pürüz, 18-20 kırık yüzler: iri, orta, küçük
AYAR_KIYI = np.array([.86, .60, .30, .96, 7.5, .85, 1.9, .30, 17., 3.4, 6.2, 8.5, .55, 2.6, 4.6, .42, 2.2, .55, 5.6, 2.3, .85], np.float64)

@nb.njit(cache=True)
def yuz3(x, y, z, s, eg=1.):
    """kırık kaya yüzleri: 3B hücrelerde rastgele eğik düzlemler, en alçağı kazanır (düz yüz, keskin sırt). Girdi hücre biriminde; çıktı kabaca -.6..+.3"""
    ix = int(math.floor(x)); iy = int(math.floor(y)); iz = int(math.floor(z)); m = 1e9
    for c in range(-1, 2):
        for b in range(-1, 2):
            for a in range(-1, 2):
                p = ix + a; q = iy + b; r = iz + c; dx = x - (p + .5 + (_h3(p, q, r, s) - .5) * .9); dy = y - (q + .5 + (_h3(p, q, r, s + 1) - .5) * .9); dz = z - (r + .5 + (_h3(p, q, r, s + 2) - .5) * .9); d2 = dx * dx + dy * dy + dz * dz
                if d2 > 2.6: continue
                v = (_h3(p, q, r, s + 3) - .5) * .7 + eg * ((_h3(p, q, r, s + 4) - .5) * dx + (_h3(p, q, r, s + 5) - .5) * dy + (_h3(p, q, r, s + 6) - .5) * dz) * 1.7 + 1.15 * max(d2 - .42, 0.)
                if v < m: m = v
    return min(m, 1.)
@nb.njit(cache=True, parallel=True)
def yuz2_alan(X, Z, boy, s, eg=1.):
    """yüz3'ün yatay düzlemdeki kesiti: tepelere sivri, kırıklı biçim (kiyi.py)"""
    o = np.empty(X.shape, np.float32)
    for i in nb.prange(X.shape[0]):
        for j in range(X.shape[1]): o[i, j] = yuz3(X[i, j] / boy, .37, Z[i, j] / boy, s, eg)
    return o
@nb.njit(cache=True)
def _katman(x, y, z, ara, s, o):
    """yatık katmanlar: sert katman dışarıda, yumuşak katman içeride. -1..1; katman sınırında keskin saçak, altında gölge"""
    k = (y + o[2] * (x * math.sin(o[3]) - z * math.cos(o[3])) + 3.2 * fbm3(x / 95, y / 240, z / 95, 2, s + 1) * (ara / 7.5) ** .5 + .22 * ara * g3(x / 23, y / 60, z / 23, s + 2)) / ara
    i, t, e = aralik(k, s); sert = _h3(i, 3, 1, s + 3); yer = .5 + .5 * g3(x / 41, i * 2.7, z / 41, s + 4)  # katman boyunca yer yer kopmuş
    p = _ss(0., .10, t) * (1. - .55 * _ss(.35, 1., t)); return (sert * 2 - 1) * .62 * (.35 + .65 * p) + (p - .5) * .75 * yer

@nb.njit(cache=True)
def _yarik(x, y, z, ara, s):
    """dikey yarıklar: eklemlerin deniz tarafından oyulmuş hali. 0..1; dibe doğru genişler. İki takım, birbirine dik değil"""
    w = 3.4 * fbm3(x / 31, y / 58, z / 31, 2, s + 1); g = 0.
    for q in range(2):
        a = .52 if q == 0 else 1.95; u = ((x + w) * math.cos(a) + (z + w * .6) * math.sin(a)) / (ara if q == 0 else ara * 1.45); i, t, e = aralik(u, s + 11 + q); b = _h3(i, q, 7, s + 5)
        if b < .34: continue
        en = (.055 + .10 * b) * (1. + .9 * _ss(26., 0., y)); g = max(g, (1 - _ss(0., en, e)) * (b - .20) * 1.25 * (.55 + .45 * _ss(-.5, .3, g3(x / 37, y / 26, z / 37, s + 6 + q))))
    return min(g, 1.)

@nb.njit(cache=True)
def kaya_kiyi(x, y, z, w, dik, acik, o):
    """tek noktada yüzeye dik kayma (m): w yüzün ne kadar kaya olduğu, dik: diklik 0-1 (yatayda katman basamağı az), acik: dalgaya açıklık 0-1"""
    wx = 4.2 * fbm3(x / 48, y / 70, z / 48, 2, 11); wz = 4.2 * fbm3(x / 48, y / 70, z / 48, 2, 13); wy = 3.5 * fbm3(x / 60, y / 50, z / 60, 2, 12)
    kir = min(max(.52 + 1.5 * fbm3(x / 120, y / 90, z / 120, 3, 21), 0.), 1.)
    d = o[16] * (.62 * fbm3(x / 52, y / 88, z / 52, 2, 31) + .38 * fbm3(x / 23, y / 30, z / 23, 2, 36)) * dik
    kt = _ss(-.30, .35, fbm3(x / 140, y / 60, z / 140, 2, 41))  # katmanlı kumtaşı ile kırıklı bazalt yer değiştirir
    d += dik * kt * (o[5] * _katman(x + wx * .5, y, z + wz * .5, o[4], 401, o) + o[7] * _katman(x + wx * .3, y, z + wz * .3, o[6], 431, o))
    d -= dik * o[9] * (.40 + .85 * kir) * _yarik(x, y, z, o[8], 501)
    # kırık yüzler: iri (payanda), orta, küçük; hücreler dikine uzun
    d += dik * o[18] * (yuz3((x + wx) / 13., (y + wy) / 34., (z + wz) / 13., 701, 1.2) + .20)
    d += dik * o[19] * (.55 + .65 * kir) * (yuz3((x + wx * .5) / 5.2, (y + wy * .5) / 11., (z + wz * .5) / 5.2, 711, 1.1) + .2)
    d += dik * o[20] * (.35 + .9 * kir) * (yuz3((x + wx * .3) / 2.2, (y + wy * .3) / 3.0, (z + wz * .3) / 2.2, 721, 1.) + .2)
    d += dik * o[12] * (.35 + .6 * kir) * _bloklar(x + wx, y + wy, z + wz, o[10], o[11], .52, .8, .4, 1.1, 201)
    # su kotunda dalga oyuğu: gelgit çizgisinin üstünde içeri giren kemerli bant, altında çıkık kaya eteği
    ust = o[14] * (.62 + .75 * (.5 + .5 * g3(x / 19, 1.5, z / 19, 601))); yk = y + .5 * g3(x / 6, y / 4, z / 6, 602)
    if yk < ust + 2.5: t = (yk + .6) / (ust + .6); d -= dik * acik * o[13] * (.35 + .9 * _ss(-.35, .45, g3(x / 29, 2.5, z / 29, 603))) * _ss(-.05, .16, t) * _ss(1.12, .62, t)
    if yk < 1.2: d += dik * (.5 + .9 * (.5 + .5 * g3(x / 11, 3.5, z / 11, 604))) * _ss(1.2, -.4, yk)
    # yatık kaya: hafif pürüz ve katman basamağı
    y0 = 1 - dik; d += y0 * o[17] * (.8 * fbm3(x / 9, y / 9, z / 9, 3, 71) + .8 * _katman(x, y, z, 2.4, 451, o) * _ss(.985, .90, 1 - .15 * w)); return d * w

@nb.njit(cache=True)
def _magara(x, y, z, M, bas, say, ad):
    """mağaralar: su kotunda kemerli ağız, içeri doğru daralan oyuk. M: x, z, içe yön x z, yarı en, yükseklik, derinlik, tohum"""
    n = bas.shape[0]; ci = int((z + 2048) // ad); cj = int((x + 2048) // ad); d = 0.
    for a in range(max(ci - 1, 0), min(ci + 2, n)):
        for b in range(max(cj - 1, 0), min(cj + 2, n)):
            for e in range(bas[a, b], bas[a, b] + say[a, b]):
                m = M[e]; dx = x - m[0]; dz = z - m[1]; ic = dx * m[2] + dz * m[3]; u = (dx * -m[3] + dz * m[2]) / m[4]
                if abs(u) > 1.5 or ic < -16 or ic > 34: continue
                u += .16 * g3(x / 5, y / 6, z / 5, int(m[7])); t = max(y + 1.5, 0.) / m[5] * (1 + .12 * g3(x / 4, y / 4, z / 4, int(m[7]) + 1)); r = (abs(u) ** 2.2 + t ** 2.0) ** .5; d = max(d, m[6] * _ss(1.06, .52, r))
    return d

@nb.njit(cache=True, parallel=True)
def yer_degis_kiyi(P, N, KORU, ACIK, KAYA, INCE, M, mb, ms, mad, o):
    """P noktalar, N yumuşatılmış yön. KORU 0: düzlük (dokunma), KAYA: çıplak kaya payı (toprak yamaçta azalır), ACIK: dalgaya açıklık, INCE: ince sivrilikte payı düşürür. Döner: dik kayma (m)"""
    n = len(P); D = np.empty(n, np.float32)
    for q in nb.prange(n):
        x = P[q, 0]; y = P[q, 1]; z = P[q, 2]; nx = N[q, 0]; ny = N[q, 1]; nz = N[q, 2]; ko = _oku(KORU, x, z); ka = _oku(KAYA, x, z)
        if ko < .01 or y < -9 or (ny > .985 and ka < .3): D[q] = 0; continue
        dik = _ss(o[0], o[1], ny); w = ko * max(dik * (.30 + .70 * ka), ka * .8); ac = _oku(ACIK, x, z)
        if w < .004: D[q] = 0; continue
        w *= _ss(-9., -4., y) * _oku(INCE, x, z)
        if dik < .1: D[q] = kaya_kiyi(x, y, z, w, dik, ac, o); continue
        L = math.sqrt(nx * nx + nz * nz) + 1e-9; tx = -nz / L; tz = nx / L; bx = -nx * ny / L; by = L; bz = -nz * ny / L; s = 0.; r = o[15]
        for k in range(3): c = math.cos(2.094 * k + .5) * r; e = math.sin(2.094 * k + .5) * r; s += kaya_kiyi(x + tx * c + bx * e, y + by * e, z + tz * c + bz * e, w, dik, ac, o)
        D[q] = s / 3 - ko * dik * _magara(x, y, z, M, mb, ms, mad)
    return D

def magara_yap(H, tohum, sayi, elle=(), enaz=16., n=1024):
    """mağara yerleri: suya dik inen yüksek duvarların dibi. elle: [[x, z, yarı en, yükseklik, derinlik] ...] (en yakın duvara oturur). Döner: liste [x, z, içe yön x z, yarı en, yükseklik, derinlik, tohum], 64 m'lik kovalar"""
    from scipy.ndimage import maximum_filter
    k = H.shape[0] // n; d = 2 * YARI / n; h = gaussian_filter(H[::k, ::k], .8); gz, gx = np.gradient(gaussian_filter(h, 2.6), d); g = np.hypot(*np.gradient(h, d)); r = np.random.default_rng(tohum); ust = maximum_filter(h, int(30 / d) | 1); alt = -maximum_filter(-h, int(22 / d) | 1); s = np.argwhere((h > 1.5) & (h < 13) & (g > 1.35) & (np.hypot(gx, gz) > .7) & (ust > enaz) & (alt < -1.5)); o = []; yer = []  # duvar: önü su, arkası yüksek
    def ekle(i, j, en, yk, de): t = np.array([gx[i, j], gz[i, j]]); t /= np.hypot(*t) + 1e-6; o.append([(j + .5) * d - YARI, (i + .5) * d - YARI, t[0], t[1], en, yk, de, r.integers(1, 9999)]); yer.append((i, j))
    for x, z, en, yk, de in elle: i, j = (z + YARI) / d - .5, (x + YARI) / d - .5; q = s[np.argmin((s[:, 0] - i) ** 2 + (s[:, 1] - j) ** 2 - 1.5 * np.minimum(ust[s[:, 0], s[:, 1]], 40))]; ekle(q[0], q[1], en, yk, de)
    for q in s[r.permutation(len(s))]:
        if len(o) >= sayi + len(elle): break
        if any((q[0] - a) ** 2 + (q[1] - b) ** 2 < (52 / d) ** 2 for a, b in yer): continue
        en = r.uniform(3.5, 8); ekle(q[0], q[1], en, en * r.uniform(1.1, 1.9), min(en * r.uniform(1.2, 1.8), 13))
    o = np.array(o).reshape(-1, 8); ad = 64.; m = int(4096 / ad); bas = np.zeros((m, m), 'i4'); say = np.zeros((m, m), 'i4')
    if len(o): ci = ((o[:, 1] + YARI) // ad).astype(int).clip(0, m - 1); cj = ((o[:, 0] + YARI) // ad).astype(int).clip(0, m - 1); sr = np.lexsort((cj, ci)); o = o[sr]; np.add.at(say, (ci[sr], cj[sr]), 1); bas.ravel()[1:] = np.cumsum(say.ravel())[:-1]
    return o, bas, say, ad
