"""Kıyı haritalarının çizim ağı: ag.py'nin yolu, kıyı kayasıyla (yuzey_kiyi.py) ve kemerlerle (sekil_kiyi.py).
Kullanım: python ag_kiyi.py liman parca [satır ...] | birlestir | hepsi   (önce kiyi.py liman --n 4096). Satır = (z + 2048) / 256. Çıktı: CALISMA/<ad>_satir*.npz, <ad>_ag0-2.npz (paket.py okur)"""
import sys, time, os
from yuzey_kiyi import *
from sadelestir import sadelestir, kose_alan
from scipy.ndimage import distance_transform_edt, label
import ag
PB = 256

def acik_deniz(H, n=256, uzak=1400.):
    """dalgaya açıklık 0-1: su hücresinden çevreye bakınca denizin ne kadarı boş; kara hücresi en yakın suyunkini alır"""
    k = H.shape[0] // n; h = H.reshape(n, k, n, k).max((1, 3)); su = H.reshape(n, k, n, k).min((1, 3)) < 0; d = 2 * YARI / n; A = np.zeros((n, n), 'f4'); y, x = np.mgrid[0:n, 0:n]
    for a in np.arange(24) * 2 * math.pi / 24:
        t = np.full((n, n), uzak, 'f4'); canli = np.ones((n, n), bool); w = 1 + .8 * math.cos(a - math.radians(135))  # en çok güneybatıdan
        for s in range(1, int(uzak / d) + 1): i, j = (y + math.sin(a) * s).round().astype(int), (x + math.cos(a) * s).round().astype(int); ic = (i >= 0) & (j >= 0) & (i < n) & (j < n); v = canli & ic; v[v] = h[i[v], j[v]] > 1; t[v] = s * d; canli &= ~v
        A += t / uzak * w
    A /= 24; _, (iy, ix) = distance_transform_edt(~su, return_indices=True); return gaussian_filter(np.clip(A[iy, ix] * 1.35, 0, 1), 1.2).astype('f8')
def onem_kiyi(m, H, n=1024):
    """sadeleştirmede önem: üçgenler oyuncunun yanından geçtiği yığınlara, burunlara, limana gider; deniz dibi ve uzak tepeler seyrek. haritalar/<ad>.json 'onem': [[x, z, yarıçap, kat]]"""
    k = H.shape[0] // n; h = H[::k, ::k]; d = 2 * YARI / n; su = h < 0; u = distance_transform_edt(~su) * d; c, _ = izgara(n); X, Z = np.meshgrid(c, c); w = .18 + .58 * np.exp(-np.maximum(u - 45, 0) / 120)
    for a, y in m['yerler'].items():
        if y.get('en'): w = np.maximum(w, .85 * np.exp(-(np.maximum(np.hypot(X - y['x'], Z - y['z']) - y['en'] * .6, 0) / 120) ** 2))
    w = np.where(su, .03 + .55 * smooth(-5, 0, h), w)
    for x, z, r, kat in m.get('onem', []): w = w * (1 + (kat - 1) * np.exp(-(np.hypot(X - x, Z - z) / r) ** 4))
    return (w * (1 - .5 * smooth(1750, 2500, np.hypot(X, Z)))).astype('f8')
class KurKiyi(ag.Kur):
    def __init__(s, ad, H2=None):
        s.ad = ad; s.m = m = harita(ad); H = np.load(f'{CALISMA}/{ad}_h4096.npy') if H2 is None else gaussian_filter(H2.repeat(2, 0).repeat(2, 1), .9)
        s.H = H = H.astype('f8'); g1, g2 = np.gradient(gaussian_filter(H, 2.)); e = np.hypot(g1, g2); K = koru = ag.koru_haritasi(m); K = K.repeat(2, 0).repeat(2, 1); w = gaussian_filter(smooth(.9, 1.7, e), 2.) * K; s.H = H + (gaussian_filter(H, 2.2) - H) * w; del w, K, g1, g2  # dik yüzde veri gürültüsü silinir, yerine kaya biçimi gelir
        s.Hs = gaussian_filter(s.H, m.get('yon_yumusak', 3.2)); s.gz, s.gx = [q.astype('f4') for q in np.gradient(s.Hs)]; s.KORU = koru; h2 = s.H.reshape(2048, 2, 2048, 2).mean((1, 3)); e2 = np.degrees(np.arctan(e.reshape(2048, 2, 2048, 2).mean((1, 3)))); uz = distance_transform_edt(h2 > 0) * 2.
        c, _ = izgara(2048); X, Z = np.meshgrid(c, c); kn = fbm(X, Z, 60, 3, 77); s.KAYA = np.maximum(smooth(41, 55, e2 + 5 * kn), smooth(100, 25, uz) * smooth(22, 36, e2 + 6 * kn)); s.KAYA = np.maximum(s.KAYA, smooth(3.4, 1.6, h2) * smooth(-14, -5, h2) * smooth(60, 24, uz) * smooth(4, 12, e2 + 4 * kn)).astype('f8'); L, n_ = label(h2 > .3); ada = (np.bincount(L.ravel()) * 4. < 45000)[L] & (L > 0); s.KAYA = np.maximum(s.KAYA, gaussian_filter(ada.astype('f8'), 2.) * .95); s.ACIK = acik_deniz(h2); q = gaussian_filter(np.maximum(h2, 0), 5.5) / np.maximum(h2, 4); s.INCE = np.where(h2 > 8, .30 + .70 * smooth(.30, .72, q), 1.).astype('f8'); y = m.get('magara', {}); s.mag = magara_yap(h2, y.get('tohum', 5), y.get('sayi', 26), y.get('elle', ())); np.save(f'{CALISMA}/{ad}_magara.npy', s.mag[0]); s.W = onem_kiyi(m, s.H); s.o = AYAR_KIYI.copy()
        for i, v in m.get('kaya_ayar', {}).items(): s.o[int(i)] = v
    def pencere(s, i0, i1, j0, j1): P, F, K = yuzey_agi(s.H, i0, i1, j0, j1, 1.); N = s.yon(P); P = P + N * yer_degis_kiyi(P, N, s.KORU, s.ACIK, s.KAYA, s.INCE, *s.mag, s.o)[:, None]; return P, F, K
    def parca(s, ti, tj):
        i0, j0 = ti * PB, tj * PB; P, F, K = s.pencere(i0, i0 + PB, j0, j0 + PB); kil = (K[:, 0] < i0) | (K[:, 0] + 1 >= i0 + PB) | (K[:, 1] < j0) | (K[:, 1] + 1 >= j0 + PB)
        A = kose_alan(P, F, len(P)); W = map_coordinates(s.W, [(P[:, 2] + YARI) / 4 - .5, (P[:, 0] + YARI) / 4 - .5], order=1, mode='nearest'); W = np.maximum(W, .012) * np.where(P[:, 1] < -3, .4, 1); return P, F, A, W, kil, K
def sekil_kat(m, P, F, A, W):
    A = np.concatenate([A[:, :4], np.zeros((len(A), 1))], 1)
    if not m.get('sekiller'): return P, F, A, W
    from sekil_kiyi import yap
    for p, f in yap(m): f = f.astype('i4'); a = kose_alan(p, f, len(p)); a = np.concatenate([a, a[:, 3:4]], 1); w = np.where(p[:, 1] < -4, .3, 2.2); p, f, a, w, _, _ = sadelestir(p, f, 200, .02, w, np.zeros(len(p), bool), a, 30., 1e-5); P, F, A, W = np.concatenate([P, p]), np.concatenate([F, f + len(P)]), np.concatenate([A, a]), np.concatenate([W, w])
    return P, F, A, W
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ad = sys.argv[1]; ne = sys.argv[2] if len(sys.argv) > 2 else 'hepsi'; t0 = time.time(); T = 4096 // PB
    if ne in ('parca', 'hepsi'):
        ku = KurKiyi(ad); print('kur', round(time.time() - t0, 1), 'mağara', len(ku.mag[0]), flush=True)
        for ti in ([int(v) for v in sys.argv[3:]] or range(T)):
            L = [ag.on_sade(ku, ti, tj, .10) for tj in range(T)]; top = np.cumsum([0] + [len(q[0]) for q in L]); np.savez(f'{CALISMA}/{ad}_satir{ti}.npz', P=np.concatenate([q[0] for q in L]), F=np.concatenate([q[1] + o for q, o in zip(L, top)]).astype('i4'), A=np.concatenate([q[2] for q in L]), W=np.concatenate([q[3] for q in L]), kim=np.concatenate([q[4] for q in L])); print(ti, sum(q[5] for q in L), '->', sum(len(q[1]) for q in L), round(time.time() - t0, 1), 's', flush=True)
    if ne in ('parca', 'kaynat', 'birlestir', 'hepsi') and all(os.path.exists(f'{CALISMA}/{ad}_satir{t}.npz') for t in range(T)):
        L = [dict(np.load(f'{CALISMA}/{ad}_satir{ti}.npz')) for ti in range(T)]; top = np.cumsum([0] + [len(q['P']) for q in L]); P, A, W, kim = [np.concatenate([q[a] for q in L]) for a in ('P', 'A', 'W', 'kim')]; F = np.concatenate([q['F'] + o for q, o in zip(L, top)])
        tek = np.where(kim < 0, -1 - np.arange(len(kim)), kim); _, ilk, ters = np.unique(tek, return_index=True, return_inverse=True); P = P[ilk]; W = W[ilk]; A2 = np.zeros((len(ilk), A.shape[1])); np.add.at(A2, ters, A); F = ters[F]; np.savez(f'{CALISMA}/{ad}_agham.npz', P=P, F=F.astype('i4'), A=A2, W=W); print('kaynatıldı', P.shape, F.shape, round(time.time() - t0, 1), flush=True)
    if ne in ('birlestir', 'hepsi'):
        q = np.load(f'{CALISMA}/{ad}_agham.npz'); P, F, A, W = q['P'], q['F'], q['A'], q['W']; m = harita(ad); P, F, A, W = sekil_kat(m, P, F, A, W); B = m.get('ucgen', [400000, 100000, 24000]); si = m.get('oyun', {}).get('sis')
        if si: W = W * (1 - .42 * smooth(si['tepe'] - 2, si['tepe'] - 11, P[:, 1]) * smooth(-3, 1, P[:, 1]) * np.prod([smooth(.78 * r, r, np.hypot(P[:, 0] - x, P[:, 2] - z)) for x, z, r in m.get('sis_tam', [])] or [np.ones(len(P))], 0))  # sisin altında kalan duvar uzaktan hiç görünmez, yakından da düz ışıktadır: üçgenler sisin üstüne gider ('sis_tam' [[x, z, yarıçap]]: kasabanın setleri tam kalır)
        for l, h in enumerate(B):
            kil = (np.abs(np.abs(P[:, 0]) - YARI) < 1.2) & (np.abs(np.abs(P[:, 2]) - YARI) < 1.2); P, F, A, W, _, b = sadelestir(P, F, h, 1e30, W, kil, A, [46., 90., 180.][l], 1e-5); np.savez(f'{CALISMA}/{ad}_ag{l}.npz', P=P.astype('f4'), F=F, A=A.astype('f4')); print('düzey', l, len(P), len(F), 'bedel', b, round(time.time() - t0, 1), flush=True)
