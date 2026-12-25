"""Gökyüzü fotoğrafından (CC0, HDRI Haven) oyunun göğünü ve ışığını çıkarır.
Çalıştır: $PY atolye/gok/gok.py [ad ...]   (aşağıdaki GOK tablosu; Blender'lı python: numba, cv2, scipy). Ad verilmezse hepsi. ONIZ=klasör: önizleme resmi de yazar
Çıktı: veri/gok_<ad>.png  4096x1024 gök, ufkun 4 derece altından tepeye; satır 0 = tepe
       veri/gok_<ad>_k.png 1024x256: R kazanç (parlak yer kaç kat), G güneşi, ayı, yıldızları örten bulut, B bulut dokusunun gücü (ince ayrıntı buna göre eklenir)
       veri/gok_<ad>.kkv   güneş, gök ışığı katsayıları, bulanıklaştırılmış yansıma küresi
Yön kuralı: u = atan2(x, -z) / 2pi + 0.5 ; yani resmin ortası -Z (kuzey), sağa gidince +X (doğu)."""
import sys, os, math, numpy as np, cv2, numba as nb
from scipy import sparse, ndimage
from scipy.sparse.linalg import spsolve
K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, K + '/atolye'); import kkv
HD = '/tmp/claude-0/s/783266936784/scratchpad/ej/kaynak/gok/'; E0 = -4.0; LUM = np.array([.2126, .7152, .0722], np.float32)  # E0: gök resminin alt kenarı (derece)
yum = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); lum = lambda a: (a @ LUM)[..., None]
# gunes: oyundaki yönü (derece, 0 kuzey -Z, 90 doğu +X) ve yüksekliği; foto: fotoğraftaki güneşin yönü (derece; None: en parlak yer); ufuk: fotoğrafta silinecek şeylerin üst çizgisi [(yön, yükseklik)...]
# gr: güneş ışığının rengi ve gücü (gökten gelen toplam ışığın katı); ust: göğün ortalama parlaklığı; boya: renk düzeni (aşağıdaki işlev)
def boya_altin(im, az, el, g):  # güneşe ve ufka yaklaştıkça altın sarısı; tepe derin mavi kalır
    w = (.62 * np.exp(-g / 46) + .55 * np.exp(-np.maximum(el, 0) / 13))[..., None]; w = np.clip(w, 0, 1); im = im * (np.array([1.02, .98, .93], np.float32) * (1 - w) + np.array([1.30, .93, .66], np.float32) * w); l = lum(im); return np.maximum(l + (im - l) * (1.20 - .22 * w), 0)
def boya_sis(im, az, el, g):  # mavi pus, güneş yanında şeftali
    w = (.95 * np.exp(-g / 40) + .28 * np.exp(-np.maximum(el, 0) / 9))[..., None]; w = np.clip(w, 0, 1); im = im * (np.array([.90, .985, 1.10], np.float32) * (1 - w) + np.array([1.30, .94, .76], np.float32) * w); l = lum(im); return np.maximum(l + (im - l) * (1.32 - .38 * w), 0) * (1 + .5 * np.exp(-g / 22))[..., None]
def boya_ayaz(im, az, el, g):
    l = lum(im); im = np.maximum(l + (im - l) * .86, 0) * np.array([.97, 1.02, .98], np.float32); w = np.clip(.55 * np.exp(-g / 30) + .30 * np.exp(-np.maximum(el, 0) / 8), 0, 1)[..., None]; return im * ((1 - w) + np.array([1.14, .99, .82], np.float32) * w)
def boya_firtina(im, az, el, g):  # ağır, kara gök; ufukta güneşin son ışığı
    l = lum(im); im = im / np.median(l); l = lum(im); sic = np.clip((im[..., :1] / np.maximum(im[..., 2:], 1e-4) - 1.0) / .9, 0, 1) * np.exp(-np.maximum(el, 0) / 15)[..., None]
    lb = cv2.GaussianBlur(l[..., 0], (0, 0), 90)[..., None]; k = (l / lb); lt = lb ** .60 * k ** 1.65; gri = lt * np.array([.78, .96, 1.10], np.float32); renkli = im / np.maximum(l, 1e-5) * lt; im = gri * .74 + renkli * .26; im = im * (1 - sic) + (renkli * np.array([1.25, .92, .62], np.float32)) * sic
    return im * (.40 + .70 * np.exp(-np.maximum(el, 0) / 17) + .55 * np.exp(-g / 26) * np.exp(-np.maximum(el, 0) / 14))[..., None]
def boya_kul(im, az, el, g):  # gece, kül bulutları alttan kızıl
    l = cv2.GaussianBlur(cv2.medianBlur(np.minimum(lum(im)[..., 0], np.percentile(im, 99.7)).astype(np.float32), 5), (0, 0), 1.2); mavi = cv2.GaussianBlur(im[..., 2] / np.maximum(im[..., 0], 1e-5), (0, 0), 5); lb = cv2.GaussianBlur(l, (0, 0), 70); k = np.clip(l / lb, .3, 2.6); acik = yum(1.18, 1.55, mavi) * yum(8, 24, el)
    yon = .55 + .45 * np.cos(np.radians(az - 6)); alt = np.exp(-np.maximum(el, 0) / 8.5) * (.22 + 1.1 * yon ** 2) + .20 * np.exp(-np.maximum(el, 0) / 34) * (.4 + .8 * yon); kiz = (alt * k ** 1.9)[..., None] * np.array([1.0, .185, .036], np.float32) * 1.5; ay = (np.exp(-g / 30) * .34 + .045) * k ** 1.6; ay = ay[..., None] * np.array([.62, .78, 1.0], np.float32)
    o = kiz + ay * (1 - .75 * np.exp(-np.maximum(el, 0) / 16))[..., None]; return o * (1 - .82 * acik)[..., None] + np.array([.008, .012, .026], np.float32) * acik[..., None]
GOK = dict(
    altin=dict(hdr='kloppenheim_06', gunes=(24, 9.0), foto=38.5, ufuk=[(-180, 1), (-152, 1.1), (-145, 1.3), (-120, .9), (-110, 1.3), (-70, 1.3), (0, .9), (100, .9), (130, 1.3), (180, 1.1)], gr=((1.0, .56, .235), 3.6), ust=.33, boya=boya_altin, sil=[(105, 83.4, 1.2)]),
    sis=dict(hdr='fish_hoek_beach', gunes=(38, 8.0), foto=2, ufuk=[(-180, 11), (-165, 10.5), (-155, 9), (-150, 8), (-148, 10), (-137, 10), (-135, 7), (-120, 6.5), (-118, 8), (-98, 8), (-97, 8.5), (-90, 9), (-75, 9), (-70, 7.5), (-69, 10.5), (-66, 10.5), (-65, 8), (-53, 8.5), (-50, 8), (-40, 8.5), (-30, 9), (-15, 8), (-10, 5), (-5, 2.2), (0, 1.2), (75, 1), (80, 2.2), (90, 5), (98, 9), (102, 12.5), (110, 15), (125, 17), (150, 16.5), (160, 13.5), (170, 12), (180, 11)], gr=((1.0, .64, .36), 1.5), ust=.42, boya=boya_sis),
    ayaz=dict(hdr='cayley_lookout', gunes=(52, 14.0), foto=151, ufuk=[(-180, 13), (-160, 14.5), (-140, 15.5), (-130, 15), (-118, 14), (-105, 12.5), (-95, 12.5), (-88, 14.5), (-82, 16), (-72, 17), (-66, 14.5), (-60, 11.5), (-50, 10.5), (-40, 8.5), (-36, 8.5), (-34, 11), (-31, 11), (-30, 9.5), (-15, 7), (0, 5.5), (3, 4), (20, 5), (24, 6), (30, 6), (40, 6), (60, 8), (75, 10), (90, 8.5), (110, 8), (125, 7.5), (140, 6.5), (155, 7), (160, 8.5), (165, 11), (170, 12), (178, 12.5), (180, 13)], gr=((1.0, .82, .62), 3.4), ust=.42, boya=boya_ayaz),
    firtina=dict(hdr='sunset_in_the_chalk_quarry', gunes=(20, 7.0), foto=36, ufuk=[(-180, 8.5), (-178, 9.5), (-172, 7), (-165, 7.5), (-162, 7), (-158, 2.4), (-150, 1.5), (-100, 1.5), (-60, 2), (0, 1.8), (8, 1.8), (9.3, 6), (12.7, 6), (14, 1.8), (50, 1.8), (62, 2.5), (70, 4), (78, 6.5), (88, 9), (100, 10.5), (110, 12), (120, 12), (150, 12.2), (158, 10.5), (170, 9.5), (180, 8.5)], gr=((1.0, .52, .24), .50), ust=.150, boya=boya_firtina),
    kul=dict(hdr='kloppenheim_07', gunes=(-38, 34.0), foto=17, ufuk=[(-180, 5), (-150, 4.5), (-120, 4.5), (-95, 4.5), (-88, 5), (-60, 3.5), (-35, 3.5), (-22, 3.7), (-15, 2), (60, 1.5), (105, 2), (108, 4.5), (117, 4.5), (120, 2), (140, 2), (144, 5), (180, 6)], gr=((.62, .78, 1.0), .85), ust=.040, boya=boya_kul, gece=1, yerek=[.060, .012, .0025]),
)
@nb.njit(parallel=True, fastmath=True, cache=True)
def suz(src, dsrc, wsrc, dd, alfa):  # GGX ile bulanıklaştır (yansıma küresi)
    o = np.zeros((len(dd), 3), np.float32); a2 = alfa * alfa
    for i in nb.prange(len(dd)):
        n0, n1, n2 = dd[i]; r = g = b = w = 0.
        for j in range(len(dsrc)):
            c = n0 * dsrc[j, 0] + n1 * dsrc[j, 1] + n2 * dsrc[j, 2]
            if c <= 0: continue
            h2 = (1 + c) * .5; d = h2 * (a2 - 1) + 1; k = wsrc[j] * c * a2 / (d * d); r += src[j, 0] * k; g += src[j, 1] * k; b += src[j, 2] * k; w += k
        o[i, 0] = r / w; o[i, 1] = g / w; o[i, 2] = b / w
    return o
def yonler(w, h):  # satır 0 = alt (y = -1): GL dokusu
    v = (np.arange(h) + .5) / h; u = (np.arange(w) + .5) / w; e = (v - .5) * math.pi; a = (u - .5) * 2 * math.pi
    ce = np.cos(e)[:, None]; return np.stack([ce * np.sin(a)[None], np.repeat(np.sin(e)[:, None], w, 1), -ce * np.cos(a)[None]], -1), np.repeat(np.cos(e)[:, None], w, 1)
def bulan(a, s):  # yatayda dönen, düşeyde kenarı tekrarlayan bulanıklık
    p = int(4 * s) + 2; p = min(p, a.shape[1]); return cv2.GaussianBlur(np.concatenate([a[:, -p:], a, a[:, :p]], 1), (0, 0), s, borderType=cv2.BORDER_REPLICATE)[:, p:-p]
def doldur(im, cizgi):
    """Ufuk çizgisinin altını (ağaç, ev, direk, dağ) temiz gökle doldur: renk, sınırdan aşağı yumuşak bir zar gibi gerilir (Laplace); üstüne sınırın hemen üstündeki bulutların aynası giderek silinerek eklenir. Çizgi çizgi akma olmaz."""
    H, W = im.shape[:2]; L = np.log(np.maximum(im, 1e-5)); w, h = 1024, 512; a = (np.arange(w) + .5) / w * 360 - 180; cz = np.interp(a, [p[0] for p in cizgi], [p[1] for p in cizgi]); cz = ndimage.maximum_filter1d(cz, 5, mode='wrap'); el = 90 - (np.arange(h) + .5) / h * 180
    S = cv2.resize(L, (w, h), interpolation=cv2.INTER_AREA); Sb = bulan(S, 1.6); y0 = int((90 - 24) / 180 * h); y1 = int((90 + 6) / 180 * h); n = y1 - y0; bil = el[y0:y1, None] > cz[None] + .4
    # alt sınır: ufkun hemen üstündeki halkanın geniş bulanığı
    hal = np.stack([[Sb[int((90 - cz[i] - 2.2) / 180 * h):int((90 - cz[i] - .5) / 180 * h) + 1, i, c].mean() for i in range(w)] for c in range(3)], -1); hf = np.fft.fft(hal, axis=0) * np.exp(-.5 * (np.fft.fftfreq(w) * w / 5.0) ** 2)[:, None]; hal = np.fft.ifft(hf, axis=0).real
    ix = np.arange(n * w).reshape(n, w); yok = (~bil).ravel(); yok[:w] = False; yok[-w:] = False; sabit = Sb[y0:y1].reshape(-1, 3).copy(); sabit[-w:] = hal; kom = [np.roll(ix, 1, 1), np.roll(ix, -1, 1), np.vstack([ix[:1], ix[:-1]]), np.vstack([ix[1:], ix[-1:]])]; agir = [.8, .8, 1., 1.]
    y = np.where(yok)[0]; r, c, v = [y], [y], [np.full(len(y), sum(agir))]; r2, c2, v2 = [np.where(~yok)[0]], [np.where(~yok)[0]], [np.ones((~yok).sum())]
    for k, g in zip(kom, agir): r.append(y); c.append(k.ravel()[y]); v.append(np.full(len(y), -g))
    M = sparse.csr_matrix((np.concatenate(v + v2), (np.concatenate(r + r2), np.concatenate(c + c2))), (n * w, n * w)); B = sabit; B[yok] = 0; D = np.stack([spsolve(M.tocsc(), B[:, i]) for i in range(3)], -1).reshape(n, w, 3)
    T = S.copy(); T[y0:y1] = D; T[y1:] = D[-1][None]; T = cv2.resize(T.astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    # ayna ayrıntı
    A = (np.arange(W) + .5) / W * 360 - 180; Cz0 = ndimage.gaussian_filter1d(np.interp(A, a, cz).astype(np.float32), 4, mode='wrap'); Cz = ndimage.gaussian_filter1d(ndimage.maximum_filter1d(Cz0, 90, mode='wrap'), 40, mode='wrap'); E = (90 - (np.arange(H) + .5) / H * 180).astype(np.float32)[:, None]; ince = L - bulan(L, 26); ay = 2 * (Cz[None] + .8) - E; my = np.where(E < Cz[None] + .8, (90 - ay) / 180 * H - .5, (90 - E) / 180 * H - .5).astype(np.float32); mx = np.repeat(np.arange(W, dtype=np.float32)[None], H, 0); kay = np.where(E < Cz[None] + .8, (Cz[None] + .8 - E) * 9, 0).astype(np.float32); ayn = cv2.remap(ince, (mx + kay) % W, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP); T = T + ayn * (yum(-1.5, 9, E) * .62)[..., None]
    g = yum(-.2, 1.1, E - Cz0[None])[..., None]; return np.exp(L * g + T * (1 - g)).astype(np.float32)
def kuresel(az, el, a0, e0): return np.degrees(np.arccos(np.clip(np.sin(np.radians(el)) * math.sin(math.radians(e0)) + np.cos(np.radians(el)) * math.cos(math.radians(e0)) * np.cos(np.radians(az - a0)), -1, 1))).astype(np.float32)
def yap(ad):
    P = GOK[ad]; im = cv2.imread(HD + P['hdr'] + '/environment_4k.hdr', cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32); im = np.maximum(np.nan_to_num(im, nan=0, posinf=1e4), 0); H, W = im.shape[:2]
    L = cv2.GaussianBlur(im @ LUM, (0, 0), 6); y, x = np.unravel_index(np.argmax(L[:H // 2]), L.shape); fa = P.get('foto'); fa = (x + .5) / W * 360 - 180 if fa is None else fa; ort = np.median(L[H // 4:H // 2]); im = np.minimum(im, 400 * ort)
    for a, e, q in P.get('sil', []):  # uçak gibi küçük lekeler: çevresinden doldur
        xa, ya, qa = int((a + 180) / 360 * W), int((90 - e) / 180 * H), int(q / 180 * H); gx = int(qa / max(math.cos(math.radians(e)), .05)); b = im[max(ya - 3 * qa, 0):ya + 3 * qa, max(xa - 3 * gx, 0):xa + 3 * gx]; yy_, xx_ = np.mgrid[:b.shape[0], :b.shape[1]]; m_ = (((yy_ - b.shape[0] / 2) / qa) ** 2 + ((xx_ - b.shape[1] / 2) / gx) ** 2 < 1).astype(np.float32); m_ = cv2.GaussianBlur(m_, (0, 0), qa * .3)[..., None]; b[:] = b * (1 - m_) + cv2.GaussianBlur(b * (1 - np.minimum(m_ * 1.5, 1)), (0, 0), qa) / np.maximum(cv2.GaussianBlur(1 - np.minimum(m_ * 1.5, 1), (0, 0), qa)[..., None], .02) * m_
    im = doldur(im, P['ufuk']); im = np.roll(im, int(round((P['gunes'][0] - fa) / 360 * W)), 1); az = np.repeat(((np.arange(W) + .5) / W * 360 - 180)[None], H, 0).astype(np.float32); el = np.repeat((90 - (np.arange(H) + .5) / H * 180)[:, None], W, 1).astype(np.float32); g = kuresel(az, el, *P['gunes'])
    im = P['boya'](im, az, el, g).astype(np.float32); ust = im[:H // 2]; ce = np.sin((np.arange(H // 2) + .5) / H * math.pi); Lu = ust @ LUM; tav = np.percentile(Lu, 99.2) * 1.5; im *= P['ust'] / ((np.minimum(Lu, tav) * ce[:, None]).sum() / (ce.sum() * W))
    # güneşin kendisi fotoğraftan silinir (tepe yumuşak kesilir), oyunda ayrı ışık ve ayrı yuvarlak olarak çizilir
    Lu = im @ LUM; en = P.get('tepe', 5.); yl = np.where(Lu > en * .5, en * (1 - .5 * np.exp(-(Lu - en * .5) / (en * .5))), Lu); im *= (yl / np.maximum(Lu, 1e-6))[..., None]
    # keskinlik: günlük uzayda iki ölçekte, gürültüyü büyütmeden
    l = np.log(np.maximum(im @ LUM, 1e-5)); d1 = l - bulan(l, 1.0); d2 = l - bulan(l, 3.0); cek = lambda d, t: np.sign(d) * np.maximum(np.abs(d) - t, 0); esik = .012 if P.get('gece') else .004; im = im * np.exp(np.clip(cek(d1, esik) * .85 + cek(d2, esik) * .28, -.5, .5))[..., None]
    # bulut dokusunun gücü ve ışığı örten bulut
    l = np.log(np.maximum(im @ LUM, 1e-5)); hs = l - bulan(l, 9); guc = np.sqrt(bulan(hs * hs, 14)); guc = np.clip(guc / .10, 0, 1) * yum(-1, 5, el); lb = bulan(l, 5)
    if P.get('gece'): ort_ = 1 - yum(1.18, 1.5, bulan(cv2.GaussianBlur(np.roll(cv2.imread(HD + P['hdr'] + '/environment_4k.hdr', cv2.IMREAD_UNCHANGED).astype(np.float32), int(round((P['gunes'][0] - fa) / 360 * W)), 1), (0, 0), 3), 6)[..., 0] / np.maximum(bulan(cv2.GaussianBlur(np.roll(cv2.imread(HD + P['hdr'] + '/environment_4k.hdr', cv2.IMREAD_UNCHANGED).astype(np.float32), int(round((P['gunes'][0] - fa) / 360 * W)), 1), (0, 0), 3), 6)[..., 2], 1e-5)) * yum(8, 24, el)
    else: ort_ = yum(.10, .55, bulan(l, 60) + .15 - lb)
    # --- görünen gök: 4096x1024, tepe satır 0
    sat = (90 - (90 - E0) * (np.arange(1024) + .5) / 1024); yy = ((90 - sat) / 180 * H - .5).astype(np.float32); mx = np.repeat((np.arange(4096, dtype=np.float32) * W / 4096)[None], 1024, 0); my = np.repeat(yy[:, None], 4096, 1); G = np.maximum(cv2.remap(im, mx, my, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_WRAP), 0); kc = lambda a: cv2.resize(cv2.remap(a.astype(np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP), (1024, 256), interpolation=cv2.INTER_AREA)
    enb = 6.; olc = P.get('taban', .5 if P.get('gece') else 1.); mk = G.max(-1) / olc; mk = cv2.dilate(cv2.resize(mk, (1024, 256), interpolation=cv2.INTER_AREA), np.ones((9, 9))); mk = bulan(mk, 6); kz = np.clip(np.log2(np.maximum(mk, 1.)) / enb, 0, 1); kz8 = np.round(kz * 255).astype(np.uint8); kt = cv2.resize(kz8.astype(np.float32) / 255, (4096, 1024), interpolation=cv2.INTER_LINEAR); taban = np.clip(G / olc / (2 ** (kt * enb))[..., None], 0, 1)
    srgb = np.where(taban <= .0031308, taban * 12.92, 1.055 * taban ** (1 / 2.4) - .055); r = np.random.default_rng(3); srgb = np.clip(np.round(srgb * 255 + r.uniform(-.5, .5, srgb.shape[:2])[..., None]), 0, 255).astype(np.uint8); u8 = lambda a: np.round(np.clip(kc(a), 0, 1) * 255).astype(np.uint8)
    cv2.imwrite(f'{K}/veri/gok_{ad}.png', srgb[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 6]); cv2.imwrite(f'{K}/veri/gok_{ad}_k.png', np.stack([u8(guc), u8(ort_), kz8], -1))
    # --- ışık: alt yarı küre = yerden seken ışık
    gy = np.array([math.sin(math.radians(P['gunes'][0])) * math.cos(math.radians(P['gunes'][1])), math.sin(math.radians(P['gunes'][1])), -math.cos(math.radians(P['gunes'][0])) * math.cos(math.radians(P['gunes'][1]))])
    d, w = yonler(256, 128); kk = cv2.resize(im, (256, 128), interpolation=cv2.INTER_AREA)[::-1].copy(); alt = d[..., 1] < 0; ustw = np.where(alt, 0, w * np.maximum(d[..., 1], 0)); E = (kk * ustw[..., None]).sum((0, 1)) * (math.pi / 128) * (2 * math.pi / 256); gr, gk = np.array(P['gr'][0]), P['gr'][1]; El = float(E @ LUM); gun = gr / (gr @ LUM) * El * gk  # güneşe dik yüzeyin aldığı ışık
    yer = (E + gun * max(gy[1], .05)) / math.pi * np.array(P.get('yer', [.17, .15, .11])) + np.array(P.get('yerek', [0, 0, 0])); ge = np.clip(-d[..., 1:2] / .12, 0, 1); kk = np.where(alt[..., None], kk * (1 - ge) + yer * ge, kk).astype(np.float32)
    X, Y, Z = d[..., 0], d[..., 1], d[..., 2]; dw = w * (math.pi / 128) * (2 * math.pi / 256); B = [np.ones_like(X), Y, Z, X, X * Y, Y * Z, 3 * Z * Z - 1, X * Z, X * X - Y * Y]; n = [.282095, .488603, .488603, .488603, 1.092548, 1.092548, .315392, 1.092548, .546274]; A = [math.pi] + [2 * math.pi / 3] * 3 + [math.pi / 4] * 5
    sh = [((kk * (b * dw)[..., None]).sum((0, 1)) * c * c * a / math.pi).tolist() for b, c, a in zip(B, n, A)]
    kucuk = cv2.resize(kk, (128, 64), interpolation=cv2.INTER_AREA); ds, ws = yonler(128, 64); ds = ds.reshape(-1, 3).astype(np.float32); ws = ws.ravel().astype(np.float32); mip = []
    for i in range(9):
        a, b = max(256 >> i, 1), max(128 >> i, 1); dd, _ = yonler(a, b); m = kk if i == 0 else suz(kucuk.reshape(-1, 3), ds, ws, dd.reshape(-1, 3).astype(np.float32), max((min(i, 6) / 6) ** 2, .02)).reshape(b, a, 3); mip.append(np.concatenate([m, np.ones((b, a, 1), np.float32)], -1).astype(np.float16).view(np.uint16).ravel())
    kkv.yaz(f'{K}/veri/gok_{ad}.kkv', dict(gunYon=[round(float(v), 5) for v in gy], gunRenk=[round(float(v), 4) for v in gun], sh=sh, kazanc=enb, taban=olc, e0=E0, kaynak=P['hdr']), yans=np.concatenate(mip)); print(ad, 'gök ışığı', np.round(E, 3), 'güneş', np.round(gun, 3), 'tepe', round(float(G.max()), 2))
    if os.environ.get('ONIZ'):
        poz = .34 / P['ust'] if P.get('gece') or P['ust'] < .2 else 1; f = lambda a: (np.clip((lambda t: t * (2.51 * t + .03) / (t * (2.43 * t + .59) + .14))(a * .9 * min(poz, 3)), 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[:, :, ::-1]
        cv2.imwrite(f"{os.environ['ONIZ']}/gok_{ad}.jpg", f(cv2.resize(G, (2048, 512), interpolation=cv2.INTER_AREA)), [1, 88]); m = np.stack([u8(guc), u8(ort_), kz8], -1); cv2.imwrite(f"{os.environ['ONIZ']}/gok_{ad}_k.jpg", m)
if __name__ == '__main__':
    nb.set_num_threads(3)
    for a in sys.argv[1:] or GOK: yap(a)
