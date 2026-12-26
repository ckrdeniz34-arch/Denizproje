"""Karlı dağın kaya yüzeyi: yatık katmanlı kireçtaşı ve killi şist (Iceberg duvarları). yuzey.py'nin granit kaymasının yerine geçer: katman basamakları (üstünde kar duran raflar), dikey yarıklar, payandalar; rüzgâr altındaki sırtlarda sarkan korniş dudağı; donmuş şelaleler.
ag_karli.py ve paket_karli.py kullanır. Bütün uzunluklar metre."""
from yuzey import *
from yuzey import _ss, _h3, _oku
from yuzey_kiyi import yuz3

RUZGAR = (.8, .6)   # rüzgârın gittiği yön (x, z): gökyüzü ayarı 'ayaz' ile aynı (js/12-gok.js); bu yana bakan yüzler rüzgâr altıdır, karı derindir
#         0 dik iri, 1 dik ince, 2-3 katman düzlemi (gerçek yatıklık, ölçüldü: y + a x + b z sabit), 4 kalın katman, 5 basamak payı, 6 orta katman, 7 payı, 8 ince katman, 9 çıkması, 10 yarık arası, 11 derinliği, 12-14 kırık yüzler: iri, orta, küçük, 15 örnek yarıçapı, 16 iri şişkinlik, 17 kar dalgası, 18 korniş dudağı
AYAR_KARLI = np.array([.82, .56, -.10, .04, 12.5, .62, 4.1, .55, 1.35, .20, 15., 2.6, 3.0, 1.25, .5, .42, 1.8, .22, 3.0], np.float64)

@nb.njit(cache=True, inline='always')
def katman_kotu(x, y, z, o): return y + o[2] * x + o[3] * z
@nb.njit(cache=True)
def _basamak(k, x, z, s, genlik):
    """katman basamağı: yükseldikçe geri çekilen duvarda dik yüz + raf. -1..1; bazı katmanlar yer yer kopuk, bazıları kalın"""
    i, t, e = aralik(k, s); g = _h3(i, 3, 1, s + 3); yer = _ss(-.35, .25, g3(x / 47, i * 2.7, z / 47, s + 4) + (g - .5) * .8); r = .86 + .10 * g; v = (t / r) * 2 - 1 if t < r else 1 - 2 * (t - r) / (1 - r); return v * (.35 + .65 * yer) * genlik * (.7 + .6 * g)
@nb.njit(cache=True)
def _yarikk(x, y, z, ara, s):
    """dikey yarıklar ve bacalar 0..1"""
    w = 3.0 * fbm3(x / 33, y / 70, z / 33, 2, s + 1); g = 0.
    for q in range(2):
        a = .38 if q == 0 else 1.75; u = ((x + w) * math.cos(a) + (z + w * .6) * math.sin(a)) / (ara if q == 0 else ara * 1.6); i, t, e = aralik(u, s + 11 + q); b = _h3(i, q, 7, s + 5)
        if b < .40: continue
        g = max(g, (1 - _ss(0., .05 + .09 * b, e)) * (b - .22) * 1.25 * (.5 + .5 * _ss(-.5, .3, g3(x / 37, y / 34, z / 37, s + 6 + q))))
    return min(g, 1.)
@nb.njit(cache=True)
def kaya_karli(x, y, z, ny, dik, o):
    """tek noktada yüzeye dik kayma (m)"""
    wx = 3.6 * fbm3(x / 52, y / 80, z / 52, 2, 11); wz = 3.6 * fbm3(x / 52, y / 80, z / 52, 2, 13); wy = 2.0 * fbm3(x / 70, y / 60, z / 70, 2, 12); kir = min(max(.5 + 1.4 * fbm3(x / 130, y / 90, z / 130, 3, 21), 0.), 1.)
    d = o[16] * (.6 * fbm3(x / 60, y / 95, z / 60, 2, 31) + .4 * fbm3(x / 25, y / 32, z / 25, 2, 36)); k = katman_kotu(x, y, z, o) + wy * .8 + 1.4 * fbm3(x / 110, y / 300, z / 110, 2, 41); ct = ny / math.sqrt(max(1 - ny * ny, .02))
    # kuşaklar: masif kireçtaşı (raf yok, uzun dik yüz), kalın tabaka, ince tabaka; payandadan payandaya katmanlar biraz kayar
    zi, zt, ze = aralik(k / 44. + .35 * g3(x / 160, .5, z / 160, 391), 392); zr = _h3(zi, 5, 2, 393); mas = _ss(.52, .64, zr) * _ss(0., .10, ze); inc = _ss(.30, .18, zr) * _ss(0., .10, ze); pi, pt, pe = aralik((x * .55 + z * .83 + wx * 2.) / 36., 394); qi, qt, qe = aralik((x * .83 - z * .55 + wz * 2.) / 41., 395); k += 3.4 * (_h3(pi, qi, 1, 396) - .5) * _ss(0., .06, min(pe, qe))
    d += _basamak(k / o[4], x, z, 401, 1.) * min(.5 * o[4] * ct * o[5], 3.8) * (1. - .92 * mas) * (1. - .45 * inc) + _basamak(k / o[6], x + wx, z + wz, 431, 1.) * min(.5 * o[6] * ct * o[7], 1.3) * (.30 + .75 * kir + .55 * inc) * (1. - .8 * mas); i, t, e = aralik(k / o[8], 461); d += o[9] * (_h3(i, int(math.floor((x + z) / 9)), 1, 462) * 2 - 1) * (1. - .6 * mas)
    d -= o[11] * (.35 + .9 * kir + .5 * mas) * _yarikk(x, y, z, o[10], 501)
    d += o[12] * (yuz3((x + wx) / 15., (y + wy) / 44., (z + wz) / 15., 701, 1.2) + .20) + o[13] * (.5 + .7 * kir) * (yuz3((x + wx * .5) / 6., (y + wy * .5) / 10., (z + wz * .5) / 6., 711, 1.1) + .2) + o[14] * (.35 + .9 * kir) * (yuz3((x + wx * .3) / 2.5, (y + wy * .3) / 2.9, (z + wz * .3) / 2.5, 721, 1.) + .2)
    return d * dik

# ---- donmuş şelaleler ----
def buz_yap(m, H):
    """haritalar/<ad>.json 'buzlar': {x, z dudak; x2, z2 dip; en; kalin} -> dizi"""
    o = []
    for i, b in enumerate(m.get('buzlar', [])):
        f = np.array([b['x2'] - b['x'], b['z2'] - b['z']], float); L = np.hypot(*f) + 1e-6; f /= L; yt = float(ornek(H, [b['x'] - f[0] * 3], [b['z'] - f[1] * 3])[0]) + b.get('ust', 0); yb = float(ornek(H, [b['x2'] + f[0] * 2], [b['z2'] + f[1] * 2])[0]) - b.get('alt', 0); o.append([b['x'], b['z'], f[0], f[1], b['en'] / 2, yt, yb, b.get('kalin', 1.8), L, 31 * i + 5])
    return np.array(o, float).reshape(-1, 10)
@nb.njit(cache=True)
def _buz(x, y, z, B):
    """bir noktada buzun payı 0-1 ve kalınlığı (m): sütunlar, perdeler, dipte koni"""
    w = 0.; d = 0.
    for i in range(len(B)):
        b = B[i]; dx = x - b[0]; dz = z - b[1]; s = dx * b[2] + dz * b[3]
        if s < -16 or s > b[8] + 30 or y > b[5] + 5 or y < b[6] - 6: continue
        u = -dx * b[3] + dz * b[2]; hw = b[4]
        if abs(u) > hw * 1.7 + 6: continue
        t = int(b[9]); v = (b[5] - y) / max(b[5] - b[6], 1.); uw = u + 2.2 * g3(u / 17, y / 26, 1.5, t) ; hw *= .78 + .42 * g3(v * 4.3, u / 30, 2.5, t + 1) + .16 * g3(v * 11., u / 9, 7.5, t + 9) + .34 * _ss(.66, 1.05, v); k = _ss(1.0, .78, abs(uw) / hw + .16 * g3(uw / 3.4, y / 11, 3.5, t + 2))
        # perdenin alt ucu: sütun sütun kopar, arada kaya görünür
        i1, t1, e1 = aralik((uw + .7 * g3(uw / 5, y / 9, .5, t + 3)) / 3.6, t + 4); kop = _h3(i1, 1, 2, t + 5); i2, t2, e2 = aralik(uw / 1.35, t + 6); bos = .55 * _ss(.55, .9, kop) * _ss(.30, .55, v) * _ss(.93, .70, v); k *= 1 - bos
        if k <= 0.: continue
        a = math.sqrt(max(1 - (2 * t1 - 1) ** 2, 0.)); a2 = math.sqrt(max(1 - (2 * t2 - 1) ** 2, 0.)); q = b[7] * (.45 + .85 * a * (.45 + .9 * kop) * (.75 + .5 * g3(i1 * 1.7, y / 9, 6.5, t + 10)) + .26 * a2 * (.5 + _h3(i2, 3, 1, t + 7)) + .38 * g3(uw / 7, y / 12, 4.5, t + 8)) + max(9. - (y - b[6]), 0.) * .42; q *= _ss(1.02, .95, 1 - v) * (.75 + .25 * _ss(0., .2, v)); don = _ss(b[6] - 6., b[6] - .5, y) * _ss(b[8] + 30., b[8] + 14., s); q *= don; k *= don
        if k > w: w = k; d = q
    return w, d
@nb.njit(cache=True, parallel=True)
def buz_payi(P, B):
    o = np.empty(len(P), np.float32)
    for q in nb.prange(len(P)): o[q] = _buz(P[q, 0], P[q, 1], P[q, 2], B)[0]
    return o

@nb.njit(cache=True, parallel=True)
def yer_degis_karli(P, N, KORU, TEPE, BUZ, o, rx, rz):
    """P noktalar, N yumuşatılmış yön. KORU 0: düzlük; TEPE: yakındaki sırtın kotu (sırt yoksa -999). Döner: yüzeye dik kayma (m)"""
    n = len(P); D = np.empty(n, np.float32)
    for q in nb.prange(n):
        x = P[q, 0]; y = P[q, 1]; z = P[q, 2]; nx = N[q, 0]; ny = N[q, 1]; nz = N[q, 2]; ko = _oku(KORU, x, z)
        if ko < .01 or y < -3: D[q] = 0; continue
        bw, bd = _buz(x, y, z, BUZ) if len(BUZ) else (0., 0.); dik = _ss(o[0], o[1], ny); d = 0.
        if dik > .004 and bw < .995:
            if dik < .1: d = kaya_karli(x, y, z, ny, dik, o)
            else:
                L = math.sqrt(nx * nx + nz * nz) + 1e-9; tx = -nz / L; tz = nx / L; bx = -nx * ny / L; by = L; bz = -nz * ny / L; r = o[15]
                for k in range(3): c = math.cos(2.094 * k + .5) * r; e = math.sin(2.094 * k + .5) * r; d += kaya_karli(x + tx * c + bx * e, y + by * e, z + tz * c + bz * e, ny, dik, o) / 3
        if dik < .996:  # kar: rüzgâr yönünde uzamış alçak dalgalar
            a = x * rx + z * rz; b = -x * rz + z * rx; d += (1 - dik) * o[17] * (1.1 * fbm3(a / 34, .5, b / 13, 3, 801) + .5 * fbm3(a / 12, .5, b / 5, 2, 811))
        # korniş: rüzgâr altında sırtın hemen altı dışarı taşar, biraz aşağısı içeri oyulur
        lee = nx * rx + nz * rz; t = _oku(TEPE, x, z)
        if lee > .12 and t > -900: h = t - y; m = _ss(.12, .45, lee) * _ss(-.30, .25, g3(x / 43, .5, z / 43, 821) + .25); d += m * o[18] * (math.exp(-(h / 2.3) ** 2) - .55 * math.exp(-((h - 6.2) / 2.8) ** 2)) * _ss(.96, .80, ny)
        D[q] = ko * (d * (1 - bw) + bd * bw)
    return D
def tepe_haritasi(H, d=2.):
    """sırtların kotu: ince ve yüksek yerler; çevresindeki 9 m'ye yayılır. Sırt olmayan yerde -999"""
    from scipy.ndimage import maximum_filter
    h = gaussian_filter(H, 1.2); g9 = gaussian_filter(H, 14 / d); sirt = (h - g9 > 5.5) & (h >= maximum_filter(h, size=3) - 1.6); T = np.where(sirt, h, -999.); T = maximum_filter(T, size=int(9 / d) * 2 + 1); T = np.where(T > H - 2, T, -999.); return T.astype('f8')
