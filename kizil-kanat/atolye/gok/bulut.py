"""İçinden uçulan bulut kümelerinin kartları. Çalıştır: $PY atolye/gok/bulut.py
Dört pamuk yumağı hacim olarak kurulur, altı yönden gelen ışık içinden geçirilir, önden bakan resmi alınır.
Çıktı (768x768, 2x2 yumak): veri/gok_bulut_a_k.png R sağdan, G soldan, B üstten gelen ışık; veri/gok_bulut_b_k.png R önden (göz tarafından), G arkadan gelen ışık, B kapatma (saydamsızlık). Işık değerleri karekökle saklanır."""
import os, sys, numpy as np, cv2
from scipy import ndimage
K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); N = 160; P = 384
def fbm(r, b0, us, kat):  # hacim gürültüsü, 0 ortalı, birim sapma
    f = np.fft.fftfreq(N) * N; k = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + (np.fft.rfftfreq(N) * N)[None, None] ** 2); a = np.where((k >= b0) & (k <= b0 * 2 ** kat), np.maximum(k, 1) ** -us, 0); z = np.fft.irfftn(np.fft.rfftn(r.normal(size=(N, N, N)).astype(np.float32)) * a, (N, N, N), (0, 1, 2)); return (z / z.std()).astype(np.float32)
def kabarik(r, b0, kat):  # pamuk: mutlak değerli gürültü (yuvarlak tümsekler, keskin vadiler), katman katman
    t = 0; a = 1.; s = 0
    for i in range(kat): t = t + a * np.minimum(np.abs(fbm(r, b0 * 2 ** i, .3, .9)) * .95, 1.6); s += a; a *= .52
    return t / s
def yumak(tohum):
    r = np.random.default_rng(tohum); g = (np.arange(N, dtype=np.float32) + .5) / N * 2 - 1; Z, Y, X = np.meshgrid(g, g, g, indexing='ij'); d = np.full((N, N, N), 9., np.float32)  # Y yukarı
    m = [(0, -.08, 0, .58)] + [(r.uniform(-.58, .58), r.uniform(-.36, .36), r.uniform(-.45, .45), r.uniform(.22, .40)) for _ in range(14)]
    for x, y, z, q in m: d = np.minimum(d, np.sqrt((X - x) ** 2 + ((Y - y) * 1.12) ** 2 + (Z - z) ** 2) - q)
    k = kabarik(r, 3, 5); d = d + (.74 - k) * .40; yog = np.clip(-d / .11, 0, 1) ** 1.2 * np.clip((1 - np.sqrt(X ** 2 + Y ** 2 + Z ** 2)) / .16, 0, 1); yog *= .75 + .25 * np.clip(fbm(r, 10, .6, 3) * .5 + .5, 0, 1)
    dz = 2 / N; s = 19. * dz; to = yog * s; T = {}  # ışığın yutulması: eksenlere yatık olduğu için birikmiş toplam yeter
    for ad, ek, ters in (('sag', 2, 1), ('sol', 2, 0), ('ust', 1, 1), ('on', 0, 1), ('arka', 0, 0)): c = np.flip(np.cumsum(np.flip(to, ek), ek), ek) if ters else np.cumsum(to, ek); c = c - to * .5; T[ad] = .62 * np.exp(-c) + .30 * np.exp(-c * .30) + .14 * np.exp(-c * .09)  # tek saçılma + çok saçılmanın kaba karşılığı
    c = np.flip(np.cumsum(np.flip(to, 0), 0), 0) - to; gv = np.exp(-c) * (1 - np.exp(-to)); al = 1 - np.exp(-to.sum(0)); kenar = 1 + 1.1 * np.exp(-c * 1.4) * np.exp(-to.sum(0) * .5)[None]  # arkadan ışıkta ince kenar parlar
    o = {a: (gv * T[a] * (kenar if a == 'arka' else 1)).sum(0) / np.maximum(al, 1e-3) for a in T}; o['al'] = al; f = lambda a: cv2.resize(np.flipud(a), (P, P), interpolation=cv2.INTER_CUBIC); return {a: f(ndimage.gaussian_filter(v, .5)) for a, v in o.items()}
if __name__ == '__main__':
    y = [yumak(t) for t in (3, 8, 15, 21)]; kat = lambda a: np.vstack([np.hstack([y[0][a], y[1][a]]), np.hstack([y[2][a], y[3][a]])])
    def doldur(a, al):  # saydam yerlerde komşu rengi sürsün (küçülen dokuda koyu kenar olmasın)
        w = np.clip(al, 0, 1) + 1e-4; b = cv2.GaussianBlur(a * w, (0, 0), 14) / cv2.GaussianBlur(w, (0, 0), 14); k = np.clip(al * 6, 0, 1); return a * k + b * (1 - k)
    al = kat('al'); q = lambda a: np.sqrt(np.clip(doldur(kat(a), al), 0, 1)); w = lambda ad, k: cv2.imwrite(f'{K}/veri/{ad}.png', (np.clip(np.stack(k[::-1], -1), 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    w('gok_bulut_a_k', (q('sag'), q('sol'), q('ust'))); w('gok_bulut_b_k', (q('on'), q('arka'), al))
    if os.environ.get('ONIZ'): im = lambda L: np.clip((sum(kat(a) * k for a, k in L.items())) * 1.0, 0, 1)[..., None] * al[..., None] * 1. + (1 - al[..., None]) * np.array([.45, .32, .2]); cv2.imwrite(os.environ['ONIZ'] + '/bulut.jpg', (np.hstack([im(dict(sag=.8, ust=.2)), im(dict(arka=1.)), im(dict(ust=1.)), im(dict(on=1.))]) ** (1 / 2.2) * 255).astype(np.uint8), [1, 88])
