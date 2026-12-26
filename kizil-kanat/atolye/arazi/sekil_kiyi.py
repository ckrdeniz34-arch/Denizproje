"""Kıyı haritalarının kemerleri: uzaklık alanı olarak yontulur, yüzeyi yuzey_kiyi.py'nin kayasıdır, arazi ağına katılır (ag_kiyi.py); oyunun çarpışması için 2 m'lik kaba ızgara (paket_kiyi.py).
haritalar/<ad>.json 'sekiller': { tur: 'kemer', x, z, yon (uçuş yönü, derece), en, boy (açıklık), kalin, tepe (kemerin sırtı), sol, sag (ayakların eni), sol_boy, sag_boy (uçların yüksekliği) }"""
from yuzey_kiyi import *
from yuzey import _ss
from sekil import alan_agi, _temizle

@nb.njit(cache=True)
def _kemer(x, y, z, L, t):
    ca = math.cos(L[2]); sa = math.sin(L[2]); dx = x - L[0]; dz = z - L[1]; u = dx * ca + dz * sa; v = dx * sa - dz * ca; a, b, kal, tep, se, sg, lb, rb = L[3], L[4], L[5], L[6], L[7], L[8], L[9], L[10]
    wu = u + 2.6 * fbm3(u / 21, y / 27, v / 19, 2, t + 5); wy = y + 1.8 * fbm3(u / 19, y / 23, v / 17, 2, t); wv = v + 4.6 * g3(u / 27, y / 33, 3.3, t + 7) + 3.2 * (yuz3(u / 13., y / 21., v / 30., t + 23, 1.4) + .2) * (1. if v > 0 else -1.)
    T = tep + (lb - tep) * _ss(-a * .45, -a - se * .62, wu) + (rb - tep) * _ss(a * .35, a + sg * .62, wu); T += 4.2 * g3(wu / 19., 1.7, v / 17, t + 9) + 4.6 * (yuz3(wu / 19., .4, v / 15., t + 21, 1.4) + .2) + 2.2 * (yuz3(wu / 6.4, .7, v / 6., t + 22, 1.3) + .2) - .20 * abs(wv); us = (wy - T) * .82
    e = kal * .5 * (1. + .30 * (1 - _ss(0., tep, wy)) + .42 * _ss(a * .8, a + se * .7, -wu) + .22 * _ss(a * .8, a + sg * .7, wu)); yan = abs(wv) - e; uc = max(-(wu + a + se), wu - a - sg) + .13 * (wy - 8)
    # uçları yuvarla: köşeli duvar olmasın
    k = max(yan, uc); kr = max(9. - abs(yan - uc), 0.) / 9.; k += kr * kr * 9. * .25; g = max(us, k); kr = max(5. - abs(us - k), 0.) / 5.; g += kr * kr * 5. * .25
    ge = 1. + .13 * min((v / e) ** 2, 1.4); q = (abs(wu + 1.2 * g3(y / 9, v / 11, 1.1, t + 12)) / (a * ge)) ** 2.5 + (max(wy - 5., 0.) / ((b - 5.) * ge)) ** 2.1; ac = min((q ** .43 - 1.) * a * .84, 60.); d = max(g, -ac); kr = max(5. - abs(g + ac), 0.) / 5.; return d + kr * kr * 5. * .25, us
@nb.njit(cache=True, parallel=True)
def _izgara(o, n, adim, L, t, ay):
    f = np.empty((n[0], n[1], n[2]), np.float32)
    for i in nb.prange(n[0]):
        for k in range(n[1]):
            for j in range(n[2]):
                x = o[0] + j * adim; y = o[1] + k * adim; z = o[2] + i * adim; d, us = _kemer(x, y, z, L, t)
                if abs(d) < 11: dik = .45 + .55 * _ss(-1., -7., us); d -= 1.02 * kaya_kiyi(x, y, z, 1., dik, .8, ay) * _ss(11., 7., abs(d))
                f[i, k, j] = d
    return f
def liste(m):
    o = []
    for s in m.get('sekiller', []): o.append(([s['x'], s['z'], math.radians(s.get('yon', 0)), s['en'] / 2 + s.get('pay', 2.4), s['boy'] + 2.2, s['kalin'], s['tepe'], s.get('sol', 26), s.get('sag', 20), s.get('sol_boy', s['tepe'] * 1.1), s.get('sag_boy', s['tepe'] * .8)], s.get('tohum', 0)))
    return o
def kutu(l):
    c, s = abs(math.cos(l[2])), abs(math.sin(l[2])); r = l[3] + max(l[7], l[8]) + 14; q = l[5] * .8 + 14; ex, ez = r * c + q * s, r * s + q * c; return np.array([l[0] - ex, -34, l[1] - ez]), np.array([l[0] + ex, max(l[6], l[9], l[10]) + 12, l[1] + ez])
def yap(m, adim=1.):
    A = []; ay = AYAR_KIYI.copy()
    for i, (l, th) in enumerate(liste(m)): lo, hi = kutu(l); n = np.ceil((hi - lo) / adim).astype(int) + 1; f = _izgara(lo, np.array([n[2], n[1], n[0]]), adim, np.array(l, float), 700 + i * 60 + th, ay); A.append(alan_agi(_temizle(f), lo, adim))
    return A
def kaba(m, adim=2.):
    o = []; ay = AYAR_KIYI.copy()
    for i, (l, th) in enumerate(liste(m)): lo, hi = kutu(l); lo = np.floor(lo); n = np.ceil((hi - lo) / adim).astype(int) + 1; f = _izgara(lo, np.array([n[2], n[1], n[0]]), adim, np.array(l, float), 700 + i * 60 + th, ay); o.append((lo, n, np.clip(np.round(f * 4), -127, 127).astype('i1')))
    return o
if __name__ == '__main__':
    import bak3b; nb.set_num_threads(2); m = harita(sys.argv[1]); A = yap(m); P = np.concatenate([a[0] for a in A]); F = np.concatenate([a[1] + s for a, s in zip(A, np.cumsum([0] + [len(a[0]) for a in A]))]); print(P.shape, F.shape, P.min(0), P.max(0)); kam = []
    for s in m['sekiller']:
        for d, yk, yn in ((130, 20, 0), (110, 34, 28), (120, 26, 180), (90, 9, 205)): a = math.radians(s['yon'] + yn); kam.append((s['x'] - math.sin(a) * d, yk, s['z'] + math.cos(a) * d, s['yon'] + yn, 4, 62))
    x, z = m['sekiller'][0]['x'], m['sekiller'][0]['z']; n = len(P); P2 = np.concatenate([P, [[x - 1500, 0, z - 1500], [x + 1500, 0, z - 1500], [x + 1500, 0, z + 1500], [x - 1500, 0, z + 1500]]]); F2 = np.concatenate([F, [[n, n + 2, n + 1], [n, n + 3, n + 2]]]); bak3b.goster(P2, F2, f"{CALISMA}/sekil.png", kam, w=700, h=323, gun=(.60967, .13917, -.78034))
