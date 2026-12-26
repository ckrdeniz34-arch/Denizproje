"""Arazinin çizim ağı: 1 m yüzey ağı + kaya yer değiştirmesi -> parça parça ön sadeleştirme -> bütün harita kaynatılır -> üç ayrıntı düzeyi -> ham sonuç CALISMA/<ad>_ag<l>.npz
Kullanım: python ag.py gol [parca [satır ...]|birlestir|hepsi]   (önce yukseklik.py gol --n 4096)"""
import sys, time, os
from yuzey import *
from sadelestir import sadelestir, kose_alan
PB = 256  # parça boyu (m) = düğüm sayısı

def onem_haritasi(m, H, n=1024):
    """sadeleştirmede önem 0.2-1: göle, uçuş yoluna ve yerlere yakın, dik ve görünen yüzler ağır basar"""
    from scipy.ndimage import distance_transform_edt
    k = H.shape[0] // n; h = H[::k, ::k]; d = 2 * YARI / n; su = h < 0; u = distance_transform_edt(~su) * d; c, _ = izgara(n); X, Z = np.meshgrid(c, c); w = .26 + .74 * np.exp(-np.maximum(u - 60, 0) / 230)
    for a, y in m['yerler'].items(): w = np.maximum(w, .95 * np.exp(-(np.maximum(np.hypot(X - y['x'], Z - y['z']) - y.get('en', 30) * .6, 0) / 170) ** 2))
    w = np.where(su, .16 + .5 * smooth(-6, 0, h), w); r = np.hypot(X, Z); return (w * (1 - .45 * smooth(1750, 2500, r))).astype('f8')
def koru_haritasi(m, n=2048):
    """1: kaya yer değiştirmesi serbest, 0: düzlük (dokunma)"""
    c, _ = izgara(n); X, Z = np.meshgrid(c, c); w = np.ones((n, n), 'f8')
    for a, y in m['yerler'].items():
        if not y.get('en') or a in m.get('koruma_yok', []): continue
        t = math.radians(y.get('yon', 0)); dx, dz = X - y['x'], Z - y['z']; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); p = y.get('pay', 0); q = np.hypot(np.maximum(np.abs(U) - y['en'] / 2 - p, 0), np.maximum(np.abs(V) - y['boy'] / 2 - p, 0)); w = np.minimum(w, smooth(1.5, y.get('gecis', 13), q))
    return w
class Kur:
    def __init__(s, ad):
        s.ad = ad; s.m = harita(ad); s.H = np.load(f'{CALISMA}/{ad}_h4096.npy').astype('f8'); g1, g2 = np.gradient(gaussian_filter(s.H, 3.)); w = gaussian_filter(1 - smooth(.55, .8, 1 / np.sqrt(1 + g1 * g1 + g2 * g2)), 3.); K = koru_haritasi(s.m); w = w * K.repeat(2, 0).repeat(2, 1); s.H = s.H + (gaussian_filter(s.H, 4.) - s.H) * w  # dik yerde veri gürültüsü dikey çizgi yapar: sil, yerine kaya biçimi gelir
        H2 = s.H.reshape(2048, 2, 2048, 2).mean((1, 3)); s.Hs = gaussian_filter(s.H, 5.0); Hk = gaussian_filter(H2, 4); s.kem = kemer_yap(H2, Hk, s.m.get('kemer_tohum', 5)); s.KORU = koru_haritasi(s.m); s.KIR = np.zeros((64, 64)); s.W = onem_haritasi(s.m, s.H); s.gz, s.gx = [q.astype('f4') for q in np.gradient(s.Hs)]
        s.o = AYAR.copy(); 
        for i, v in s.m.get('kaya_ayar', {}).items(): s.o[int(i)] = v
    def yon(s, P):
        k = [P[:, 2] + YARI - .5, P[:, 0] + YARI - .5]; u = map_coordinates(s.gx, k, order=1, mode='nearest'); v = map_coordinates(s.gz, k, order=1, mode='nearest'); N = np.stack([-u, np.ones_like(u), -v], -1).astype('f8'); return N / np.linalg.norm(N, axis=1)[:, None]
    def parca(s, ti, tj):
        i0, j0 = ti * PB, tj * PB; P, F, K = yuzey_agi(s.H, i0, i0 + PB, j0, j0 + PB, 1.); N = s.yon(P); D = yer_degis(P, N, s.KORU, s.KIR, *s.kem, s.o); P = P + N * D[:, None]; kil = (K[:, 0] < i0) | (K[:, 0] + 1 >= i0 + PB) | (K[:, 1] < j0) | (K[:, 1] + 1 >= j0 + PB)
        A = kose_alan(P, F, len(P)); W = map_coordinates(s.W, [(P[:, 2] + YARI) / 4 - .5, (P[:, 0] + YARI) / 4 - .5], order=1, mode='nearest'); W = np.maximum(W, .05); return P, F, A, W, kil, K
def on_sade(ku, ti, tj, sinir):
    P, F, A, W, kil, K = ku.parca(ti, tj); n0 = len(F); P2, F2, A2, W2, ko, b = sadelestir(P, F, 200, sinir, W, kil, A, 40., 1e-5); a = K[ko].astype('i8'); kim = np.where(kil[ko], (a[:, 0] + 8) * 5000 * 3000 + (a[:, 1] + 8) * 3000 + a[:, 2] + 600, -1); return P2, F2.astype('i4'), A2, W2, kim, n0
def sekil_kat(m, P, F, A, W):
    """kemer ve sütunlar aynı ağa girer: düzeyler, pişirme, gölge, ayna hepsi bedavaya gelir"""
    from sekil import yap
    A = np.concatenate([A[:, :4], np.zeros((len(A), 1))], 1)  # beşinci sütun: şekle ait alan (yükseklik okunurken atlanır)
    for p, f in yap(m): f = f.astype('i4'); a = kose_alan(p, f, len(p)); a = np.concatenate([a, a[:, 3:4]], 1); w = np.where(p[:, 1] < -6, .3, 2.6); p, f, a, w, _, _ = sadelestir(p, f, 200, .02, w, np.zeros(len(p), bool), a, 30., 1e-5); P, F, A, W = np.concatenate([P, p]), np.concatenate([F, f + len(P)]), np.concatenate([A, a]), np.concatenate([W, w])
    return P, F, A, W
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ad = sys.argv[1]; ne = sys.argv[2] if len(sys.argv) > 2 else 'hepsi'; t0 = time.time()
    T = 4096 // PB
    if ne in ('parca', 'hepsi'):  # satır satır saklanır: 'parca 5 11' yalnız o satırları yeniler (satır = (z + 2048) / 256)
        ku = Kur(ad); print('kur', round(time.time() - t0, 1), flush=True)
        for ti in ([int(v) for v in sys.argv[3:]] or range(T)):
            L = [on_sade(ku, ti, tj, .10) for tj in range(T)]; top = np.cumsum([0] + [len(q[0]) for q in L]); np.savez(f'{CALISMA}/{ad}_satir{ti}.npz', P=np.concatenate([q[0] for q in L]), F=np.concatenate([q[1] + o for q, o in zip(L, top)]).astype('i4'), A=np.concatenate([q[2] for q in L]), W=np.concatenate([q[3] for q in L]), kim=np.concatenate([q[4] for q in L])); print(ti, sum(q[5] for q in L), '->', sum(len(q[1]) for q in L), round(time.time() - t0, 1), 's', flush=True)
    if ne in ('parca', 'kaynat', 'birlestir', 'hepsi'):
        L = [dict(np.load(f'{CALISMA}/{ad}_satir{ti}.npz')) for ti in range(T)]; top = np.cumsum([0] + [len(q['P']) for q in L]); P, A, W, kim = [np.concatenate([q[a] for q in L]) for a in ('P', 'A', 'W', 'kim')]; F = np.concatenate([q['F'] + o for q, o in zip(L, top)])
        tek = np.where(kim < 0, -1 - np.arange(len(kim)), kim); _, ilk, ters = np.unique(tek, return_index=True, return_inverse=True); P = P[ilk]; W = W[ilk]; A2 = np.zeros((len(ilk), A.shape[1])); np.add.at(A2, ters, A); F = ters[F]; np.savez(f'{CALISMA}/{ad}_agham.npz', P=P, F=F.astype('i4'), A=A2, W=W); print('kaynatıldı', P.shape, F.shape, round(time.time() - t0, 1), flush=True)
    if ne in ('birlestir', 'hepsi'):
        q = np.load(f'{CALISMA}/{ad}_agham.npz'); P, F, A, W = q['P'], q['F'], q['A'], q['W']; P, F, A, W = sekil_kat(harita(ad), P, F, A, W); B = harita(ad).get('ucgen', [400000, 100000, 24000]); e = 2 * YARI
        for l, h in enumerate(B):
            kil = (np.abs(np.abs(P[:, 0]) - YARI) < 1.2) & (np.abs(np.abs(P[:, 2]) - YARI) < 1.2); P, F, A, W, _, b = sadelestir(P, F, h, 1e30, W, kil, A, [46., 90., 180.][l], 1e-5); np.savez(f'{CALISMA}/{ad}_ag{l}.npz', P=P.astype('f4'), F=F, A=A.astype('f4')); print('düzey', l, len(P), len(F), 'bedel', b, round(time.time() - t0, 1), flush=True)
