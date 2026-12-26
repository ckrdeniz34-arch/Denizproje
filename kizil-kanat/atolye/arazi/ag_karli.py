"""Karlı haritanın çizim ağı: ag.py'nin yolu, katmanlı kaya, kar yastığı, donmuş şelale ve kornişle (yuzey_karli.py).
Kullanım: python ag_karli.py karli parca [satır ...] | birlestir | hepsi   (önce dag.py karli --n 4096). Satır = (z + 2048) / 256. Çıktı: CALISMA/<ad>_satir*.npz, <ad>_ag0-2.npz"""
import sys, time, os
from yuzey_karli import *
from sadelestir import sadelestir, kose_alan
from scipy.ndimage import distance_transform_edt
import ag
PB = 256

def onem_karli(m, H, n=1024):
    """sadeleştirmede önem: duvarlar, sırtlar, geçit ve boğaz sık; kar düzlükleri, buzun altı, arkada kalan yamaçlar seyrek. haritalar/<ad>.json 'onem': [[x, z, yarıçap, kat]]"""
    k = H.shape[0] // n; h = gaussian_filter(H.reshape(n, k, n, k).mean((1, 3)), .7).astype('f4'); d = 2 * YARI / n; c, _ = izgara(n); X, Z = np.meshgrid(c, c); g = np.hypot(*np.gradient(h, d)); w = .20 + .22 * smooth(.6, 1.3, g); w = np.where(h < -1, .012, w)
    for a, y in m['yerler'].items():
        if y.get('en'): w = np.maximum(w, .75 * np.exp(-(np.maximum(np.hypot(X - y['x'], Z - y['z']) - y['en'] * .6, 0) / 90) ** 2))
    for x, z, r, kat in m.get('onem', []): w = w * (1 + (kat - 1) * np.exp(-(np.hypot(X - x, Z - z) / r) ** 4))
    return (w * (1 - .6 * smooth(1750, 2400, np.hypot(X, Z)))).astype('f8')
def kar_ortusu(H, koru, d):
    """derin kar küçük pürüzü örter, çukurları doldurur; dik yerde tutunmaz. Yamacın kayaya değdiği yerde yer yer dağ çatlağı (randkluft) açılır"""
    g = np.hypot(*np.gradient(gaussian_filter(H, 2. / d), d)).astype('f4'); w = gaussian_filter(1 - smooth(.95, 1.35, g), 2. / d) * koru; Hs = gaussian_filter(H, 3.4 / d); do = np.clip(gaussian_filter(H, 8. / d) - Hs, 0, 5) * .45; H2 = H + (Hs + do - H) * w * .92
    dik = g > 1.45; u = distance_transform_edt(~dik) * d; c, _ = izgara(H.shape[0]); i0 = np.arange(0, H.shape[0], 4); X, Z = np.meshgrid(c[i0], c[i0]); nz = fbm(X, Z, 85, 3, 51).repeat(4, 0).repeat(4, 1); ust = gaussian_filter(np.where(dik, H, 0).astype('f4'), 5 / d) / (gaussian_filter(dik.astype('f4'), 5 / d) + 1e-4)
    cat = np.exp(-((u - 2.6) / 1.25) ** 2) * smooth(.02, .22, nz) * (ust > H + 1.5) * smooth(.30, .5, g) * koru; return (H2 - 3.4 * cat).astype('f8')
class KurKarli(ag.Kur):
    def __init__(s, ad, H=None):
        s.ad = ad; s.m = m = harita(ad); H = np.load(f'{CALISMA}/{ad}_h4096.npy') if H is None else H; H = H.astype('f8'); K = koru = ag.koru_haritasi(m); K4 = K.repeat(2, 0).repeat(2, 1).astype('f4')
        g = np.hypot(*np.gradient(gaussian_filter(H, 2.))); w = gaussian_filter(smooth(1.0, 1.8, g), 2.).astype('f4') * K4; H = H + (gaussian_filter(H, 2.3) - H) * w; del w, g  # dik yüzde veri gürültüsü silinir, yerine kaya biçimi gelir
        s.H = kar_ortusu(H, K4, 1.); del H, K4; s.Hs = gaussian_filter(s.H, m.get('yon_yumusak', 3.0)); s.gz, s.gx = [q.astype('f4') for q in np.gradient(s.Hs)]; del s.Hs; s.KORU = koru; h2 = s.H.reshape(2048, 2, 2048, 2).mean((1, 3)); s.TEPE = tepe_haritasi(h2); s.BUZ = buz_yap(m, h2.astype('f4')); s.W = onem_karli(m, s.H); s.o = AYAR_KARLI.copy()
        for i, v in m.get('kaya_ayar', {}).items(): s.o[int(i)] = v
    def pencere(s, i0, i1, j0, j1): P, F, K = yuzey_agi(s.H, i0, i1, j0, j1, 1.); N = s.yon(P); P = P + N * yer_degis_karli(P, N, s.KORU, s.TEPE, s.BUZ, s.o, *RUZGAR)[:, None]; return P, F, K
    def parca(s, ti, tj):
        i0, j0 = ti * PB, tj * PB; P, F, K = s.pencere(i0, i0 + PB, j0, j0 + PB); kil = (K[:, 0] < i0) | (K[:, 0] + 1 >= i0 + PB) | (K[:, 1] < j0) | (K[:, 1] + 1 >= j0 + PB)
        A = kose_alan(P, F, len(P)); W = map_coordinates(s.W, [(P[:, 2] + YARI) / 4 - .5, (P[:, 0] + YARI) / 4 - .5], order=1, mode='nearest'); W = np.maximum(W, .01) * (1 + 3.5 * buz_payi(P, s.BUZ)); return P, F, A, W, kil, K
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ad = sys.argv[1]; ne = sys.argv[2] if len(sys.argv) > 2 else 'hepsi'; t0 = time.time(); T = 4096 // PB
    if ne in ('parca', 'hepsi'):
        ku = KurKarli(ad); print('kur', round(time.time() - t0, 1), 'buz', len(ku.BUZ), flush=True)
        for ti in ([int(v) for v in sys.argv[3:]] or range(T)):
            L = [ag.on_sade(ku, ti, tj, .10) for tj in range(T)]; top = np.cumsum([0] + [len(q[0]) for q in L]); np.savez(f'{CALISMA}/{ad}_satir{ti}.npz', P=np.concatenate([q[0] for q in L]), F=np.concatenate([q[1] + o for q, o in zip(L, top)]).astype('i4'), A=np.concatenate([q[2] for q in L]), W=np.concatenate([q[3] for q in L]), kim=np.concatenate([q[4] for q in L])); print(ti, sum(q[5] for q in L), '->', sum(len(q[1]) for q in L), round(time.time() - t0, 1), 's', flush=True)
    if ne in ('parca', 'kaynat', 'birlestir', 'hepsi') and all(os.path.exists(f'{CALISMA}/{ad}_satir{t}.npz') for t in range(T)):
        L = [dict(np.load(f'{CALISMA}/{ad}_satir{ti}.npz')) for ti in range(T)]; top = np.cumsum([0] + [len(q['P']) for q in L]); P, A, W, kim = [np.concatenate([q[a] for q in L]) for a in ('P', 'A', 'W', 'kim')]; F = np.concatenate([q['F'] + o for q, o in zip(L, top)])
        tek = np.where(kim < 0, -1 - np.arange(len(kim)), kim); _, ilk, ters = np.unique(tek, return_index=True, return_inverse=True); P = P[ilk]; W = W[ilk]; A2 = np.zeros((len(ilk), A.shape[1])); np.add.at(A2, ters, A); F = ters[F]; np.savez(f'{CALISMA}/{ad}_agham.npz', P=P, F=F.astype('i4'), A=A2, W=W); print('kaynatıldı', P.shape, F.shape, round(time.time() - t0, 1), flush=True)
    if ne in ('birlestir', 'hepsi'):
        q = np.load(f'{CALISMA}/{ad}_agham.npz'); P, F, A, W = q['P'], q['F'], q['A'], q['W']; m = harita(ad); A = np.concatenate([A[:, :4], np.zeros((len(A), 1))], 1)
        for l, h in enumerate(m.get('ucgen', [400000, 100000, 24000])):
            kil = (np.abs(np.abs(P[:, 0]) - YARI) < 1.2) & (np.abs(np.abs(P[:, 2]) - YARI) < 1.2); P, F, A, W, _, b = sadelestir(P, F, h, 1e30, W, kil, A, [46., 90., 180.][l], 1e-5); np.savez(f'{CALISMA}/{ad}_ag{l}.npz', P=P.astype('f4'), F=F, A=A.astype('f4')); print('düzey', l, len(P), len(F), 'bedel', b, round(time.time() - t0, 1), flush=True)
