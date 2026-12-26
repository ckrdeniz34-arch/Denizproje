"""Benzetim karelerini (npy) oyunun filmlerine çevirir: veri/efekt_<ad>.png (üstte örtü, altta ısı), veri/efekt_<ad>_i.png (R L T B ışık), veri/efekt.kkv (bilgi + hız vektörleri).
Pencere: içerik kareyi doldursun diye her karenin kendi merkezi ve boyu vardır (bilgi.filmler[].pen: [cx, cy, en] * n); oyun kartı aynı oranda büyütür.
Kullanım: python paketle.py [--kaynak klasör]"""
import sys, os, json, numpy as np, cv2; from scipy.ndimage import gaussian_filter, gaussian_filter1d
KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path.insert(0, os.path.join(KOK, 'atolye')); import kkv
A = dict(zip(sys.argv[1::2], sys.argv[2::2])); KAY = A.get('--kaynak', '/tmp/claude-0/s/783266936784/scratchpad/ej/efekt'); EK = A.get('--ek', '_son')
S, SI, SH = 160, 96, 32  # kare boyu: örtü ve ısı, ışık, hız. Telefonda hacim geçişi ~620x285 pikseldir; 160'tan incesi görünmez
F = np.float32
def doldur(p, a, esik=.02):  # ön çarpılmış p'yi örtüye böl, boş yerleri komşulardan doldur (süzgeç kenarda koyu halka yapmasın)
    s, w = np.zeros_like(p), np.zeros_like(a)
    for r in (0, 1.2, 3, 8, 20, 50):
        k = 1. / (1 + r * r * r * 4); g = (lambda x: x) if r == 0 else (lambda x: gaussian_filter(x, (r, r) + (0,) * (x.ndim - 2), mode='nearest')); s += k * k * g(p); w += k * k * g(a)
    return s / np.maximum(w, 1e-7)[..., None]
def pencere(O, pay=1.12, en_az=.2, sabit=None, merkezli=True, duz=2., yalniz_y=False):  # her karede içeriğin kapladığı kare: merkez x y (0-1, y aşağı), boy (0-1)
    n, H, W = O.shape[:3]; r = []
    for o in O:
        a = o[..., 0]; x = a.max(0) > .035; y = a.max(1) > .035
        if not x.any(): r.append(r[-1] if r else (.5, .5, 1.)); continue
        ix = np.nonzero(x)[0]; iy = np.nonzero(y)[0]; x0, x1, y0, y1 = ix[0] / W, (ix[-1] + 1) / W, iy[0] / H, (iy[-1] + 1) / H; r.append(((x0 + x1) / 2, (y0 + y1) / 2, (y1 - y0) * H / W if yalniz_y else max(x1 - x0, (y1 - y0) * H / W)))
    r = np.array(r); r[:, 2] = np.clip(r[:, 2] * pay, en_az, 1.); r[:, 2] = np.maximum.accumulate(r[:, 2])
    if not merkezli: r[:, 0] = .5
    r = gaussian_filter1d(r, duz, axis=0, mode='nearest'); return r
def kirp(o, c, s, ust=3, sar=False):  # penceredeki parçayı s x s'ye indir
    H, W = o.shape[:2]; m = s * ust; g = (np.arange(m) + .5) / m - .5; mx = (c[0] + g * c[2]) * W - .5; my = c[1] * H + g * c[2] * W - .5; X, Y = np.meshgrid(mx.astype(F), my.astype(F)); q = []
    for i in range(0, o.shape[2], 4): b = cv2.remap(o[..., i:i + 4], X % W if sar else X, Y, cv2.INTER_LINEAR if ust >= 3 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP if sar else cv2.BORDER_CONSTANT); q.append(b.reshape(m, m, -1))
    q = np.concatenate(q, -1); return q.reshape(s, ust, s, ust, -1).mean((1, 3))
def cerceve(s, k=.10, eksen=False):  # kare kenarında ve köşelerde söner. eksen: akış ekseninde (x) uzun geçiş: üst üste binen kartlar kesintisiz bir hortum olur
    g = np.abs((np.arange(s) + .5) / s * 2 - 1); X, Y = np.meshgrid(g, g); y = lambda d, k: np.clip(d / k, 0, 1) ** 2 * (3 - 2 * np.clip(d / k, 0, 1)); m = y(1 - X, .62 if eksen else k) * y(1 - Y, k) * y(1.55 - X - Y, .16); return m.astype(F)
def hiz(o, dt, n, c0, c1, W, H, s=SH, sar=False):  # iki kare arasında her noktanın kare birimiyle kayması
    w = np.maximum(o[..., 8:9].astype(F), 0); ham = np.clip(o[..., 6:8].astype(F) / np.maximum(w, 1e-4), -9, 9) * (w > 2e-3); en = np.percentile(np.abs(ham[w[..., 0] > .02]), 99.5) + 1e-3 if (w > .02).any() else 1.; q = kirp(np.concatenate([np.clip(ham, -en, en) * w, w], -1), c0, s, 4, sar); v = np.clip(doldur(q[..., :2], np.maximum(q[..., 2], 0)), -en, en); u = (np.arange(s) + .5) / s - .5; X, Y = np.meshgrid(u, u); x = c0[0] + X * c0[2] + v[..., 0] * dt / n; y = c0[1] + Y * c0[2] * W / H - v[..., 1] * dt / (n * H / W); return np.stack([(x - c1[0]) / c1[2] - X, (y - c1[1]) * H / W / c1[2] - Y], -1).astype(F)
def tablo(K, sut):  # kareleri tek resme diz
    s = K[0].shape[0]; sat = -(-len(K) // sut); P = np.zeros((sat * s, sut * s), F)
    for i, k in enumerate(K): P[i // sut * s:i // sut * s + s, i % sut * s:i % sut * s + s] = k
    return P
def film(ad, dosya, kareler, zaman, n, isikli=True, dongu=0, sut=8, sabit=None, eksen=False, sar=False, don=0, isi_en=None, merkezli=True, pay=1.12, en_az=.2, bas=0, yan=None):  # bas: benzetimin ısınma kareleri atlanır; yan: (a, b) yanlarda bu paylar arasında söner (yere yayılan alev kutunun duvarında kesilmesin)
    O = np.load(os.path.join(KAY, dosya)).astype(F); O = O[bas:, ..., :9]; zaman = zaman[bas:]
    if yan: x = np.abs((np.arange(O.shape[2]) + .5) / O.shape[2] - .5); k = np.clip((x - yan[0]) / (yan[1] - yan[0]), 0, 1); O = O * (1 - k * k * (3 - 2 * k)).astype(F)[None, None, :, None]
    if dongu:
        N = len(O) - dongu
        for i in range(dongu): k = (i + 1.) / (dongu + 1); O[i] = O[N + i] * (1 - k) + O[i] * k
        O = O[:N]; zaman = zaman[:N]
    pen = np.tile(np.array(sabit, float), (len(O), 1)) if sabit else pencere(O, pay, en_az, merkezli=merkezli, yalniz_y=sar); idx = list(kareler) if kareler is not None else list(range(len(O))); H, W = O.shape[1:3]; ort, isi, isk, hv = [], [], [], []; m = cerceve(S, eksen=eksen); mi = SI
    if isi_en is None: a = O[..., 0]; isi_en = float(np.percentile((O[..., 1] / np.maximum(a, .05))[a > .3], 99.7))
    for j, i in enumerate(idx):
        q = kirp(O[i][..., :6], pen[i], S, 2, sar); a = np.clip(q[..., 0], 0, 1); e = doldur(q[..., 1:2], a)[..., 0]; ort.append(a * m); isi.append(np.sqrt(np.clip(e / max(isi_en, 1e-6), 0, 1)))
        if isikli: q = kirp(O[i][..., :6], pen[i], SI, 3, sar); isk.append(np.clip(doldur(q[..., 2:6], np.clip(q[..., 0], 0, 1)), 0, 1))
        i1 = idx[(j + 1) % len(idx)] if dongu else idx[min(j + 1, len(idx) - 1)]; dt = zaman[i1] - zaman[i] if i1 > i else (zaman[1] - zaman[0]) * (idx[1] - idx[0] if dongu else 0); hv.append(hiz(O[i], dt, n, pen[i], pen[i1], W, H, sar=sar) if dt > 0 else np.zeros((SH, SH, 2), F))
    if don: # alev yukarı -> filmin x ekseni
        r = lambda a: np.rot90(a, -1).copy(); ort = [r(a) for a in ort]; isi = [r(a) for a in isi]; isk = [r(a)[..., [2, 3, 1, 0]] for a in isk]; hv = [np.stack([-r(h)[..., 1], r(h)[..., 0]], -1) for h in hv]
    hv = np.stack(hv); en = float(np.percentile(np.abs(hv), 99.5)) * 1.15 + 1e-5; h8 = np.clip(hv / en * 127 + 128, 0, 255).round().astype('u1'); y8 = lambda K: (np.clip(tablo(K, sut), 0, 1) * 255 + .5).astype('u1')
    cv2.imwrite(os.path.join(KOK, 'veri', f'efekt_{ad}.png'), np.concatenate([y8(ort), y8(isi)]), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    if isikli: cv2.imwrite(os.path.join(KOK, 'veri', f'efekt_{ad}_i.png'), np.concatenate([y8([k[..., c] for k in isk]) for c in range(4)]), [cv2.IMWRITE_PNG_COMPRESSION, 9])
    p = pen[idx]; b = dict(ad=ad, n=len(idx), sut=sut, isikli=int(isikli), hv=round(en / 127 * 255, 5), dongu=int(bool(dongu)), pen=[[round(float(v), 4) for v in q] for q in p], oran=round(H / W, 4)); print(ad, len(idx), 'kare, ısı', round(isi_en, 3), 'hız', round(en, 4), 'pencere', p[0].round(2), p[-1].round(2)); return b, h8
def yaz(filmler):  # filmler: film() çıktıları; ışıklılar önce gelir (ışık dokusu yalnız onları tutar)
    filmler = sorted(filmler, key=lambda f: -f[0]['isikli']); ilk = 0; ni = 0
    for b, h in filmler: b['ilk'] = ilk; ilk += b['n']; ni += b['n'] * b['isikli']
    return dict(boy=S, isikBoy=SI, hizBoy=SH, kareN=ilk, isikN=ni, filmler=[b for b, _ in filmler]), np.concatenate([h for _, h in filmler])
