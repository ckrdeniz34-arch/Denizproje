"""Gökyüzü fotoğrafından (CC0, HDRI Haven) oyunun göğünü ve ışığını çıkarır.
Çalıştır: $PY atolye/gok/gok.py <ad> [<ad> ...]   (aşağıdaki GOK tablosu; Blender'lı python: numba, cv2)
Çıktı: veri/gok_<ad>.png (4096x1024, ufkun biraz altından tepeye; satır 0 = tepe), veri/gok_<ad>_k.png (kazanç haritası: parlak yerler kaç kat), veri/gok_<ad>.kkv (güneş, gök ışığı katsayıları, bulanıklaştırılmış yansıma küresi)
Yön kuralı: u = atan2(x, -z) / 2pi + 0.5 ; yani resmin ortası -Z (kuzey), sağa gidince +X (doğu)."""
import sys, os, math, numpy as np, cv2, numba as nb
K = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, K + '/atolye'); import kkv
HD = '/tmp/claude-0/s/783266936784/scratchpad/ej/kaynak/gok/'
# gunes: güneşin oyundaki yönü (derece, 0 = kuzey -Z, 90 = doğu +X) ve yüksekliği; ufuk: bu yüksekliğin altı (ağaç, bina) silinir ve üstten doldurulur; gr: güneş ışığının rengi ve gücü (gökten gelen toplam ışığın katı)
# renk: (kırmızı, yeşil, mavi) çarpanı; doy: doygunluk; ust: göğün ortalama parlaklığı
GOK = dict(
    altin=dict(hdr='kloppenheim_06', gunes=(24, 9.0), ufuk=1.2, gr=((1.0, .60, .28), 3.4), renk=(1.10, .98, .84), doy=1.18, ust=.34),
    alev=dict(hdr='the_sky_is_on_fire', gunes=(24, 7.0), ufuk=13, gr=((1.0, .50, .22), 2.6), renk=(1.08, .97, .90), doy=1.12, ust=.30),
)
E0 = -4.0  # gök resminin alt kenarı (derece)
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
def yap(ad):
    P = GOK[ad]; im = cv2.imread(HD + P['hdr'] + '/environment_4k.hdr', cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float32); H, W = im.shape[:2]; im = np.maximum(im, 0); im[~np.isfinite(im)] = 0
    LUM = np.array([.2126, .7152, .0722], np.float32); L = cv2.GaussianBlur(im @ LUM, (0, 0), 6); y, x = np.unravel_index(np.argmax(L[:H // 2 + 40]), L.shape); el0, az0 = 90 - (y + .5) / H * 180, (x + .5) / W * 360 - 180
    im = np.roll(im, int(round((P['gunes'][0] - az0) / 360 * W)), 1); print(ad, 'fotoğraftaki güneş', round(el0, 1), 'derece')
    im = im * np.array(P['renk'], np.float32); l = (im @ LUM)[..., None]; im = np.maximum(l + (im - l) * P['doy'], 0)
    # ufkun altını doldur: ufuk çizgisindeki rengin yatay bulanığı, aşağı indikçe koyulaşmadan sürer
    s = int((90 - P['ufuk']) / 180 * H); serit = im[s - 40:s].mean(0); k = cv2.GaussianBlur(np.tile(serit, (3, 1, 1)).reshape(3, W, 3), (0, 0), 1)[1]; k = np.real(np.fft.ifft(np.fft.fft(k, axis=0) * np.exp(-.5 * (np.fft.fftfreq(W) * W / 24) ** 2)[:, None], axis=0)).astype(np.float32)
    g = np.clip((np.arange(H) - (s - 70)) / 70, 0, 1)[:, None, None] ** 1.5; im = im * (1 - g) + np.maximum(k, 0)[None] * g
    ust = im[:H // 2]; wv = np.cos((np.arange(H // 2) + .5) / H * math.pi - math.pi / 2 + math.pi / 2); ce = np.sin((np.arange(H // 2) + .5) / H * math.pi)
    gy = np.array([math.sin(math.radians(P['gunes'][0])) * math.cos(math.radians(P['gunes'][1])), math.sin(math.radians(P['gunes'][1])), -math.cos(math.radians(P['gunes'][0])) * math.cos(math.radians(P['gunes'][1]))])
    Lu = ust @ LUM; tav = np.percentile(Lu, 99.2) * 1.5; ort = (np.minimum(Lu, tav) * ce[:, None]).sum() / (ce.sum() * W); o = P['ust'] / ort; im *= o; tav *= o
    # güneşin kendisi fotoğraftan silinir (tepe kesilir), oyunda ayrı ışık ve ayrı yuvarlak olarak çizilir
    Lu = im @ LUM; im *= (np.minimum(Lu, 8.) / np.maximum(Lu, 1e-6))[..., None]
    # --- görünen gök: 4096x1024, tepe satır 0
    sat = (90 - (90 - E0) * (np.arange(1024) + .5) / 1024); yy = (90 - sat) / 180 * H - .5; mx = np.repeat((np.arange(4096, dtype=np.float32) * W / 4096)[None], 1024, 0); my = np.repeat(yy.astype(np.float32)[:, None], 4096, 1); G = cv2.remap(im, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_WRAP); G = np.maximum(G, 0)
    enb = 6.; mk = G.max(-1); mk = cv2.dilate(cv2.resize(mk, (1024, 256), interpolation=cv2.INTER_AREA), np.ones((9, 9))); mk = cv2.GaussianBlur(mk, (0, 0), 6); kz = np.clip(np.log2(np.maximum(mk, 1.)) / enb, 0, 1); kz8 = np.round(kz * 255).astype(np.uint8); kt = cv2.resize(kz8.astype(np.float32) / 255, (4096, 1024), interpolation=cv2.INTER_LINEAR); taban = np.clip(G / (2 ** (kt * enb))[..., None], 0, 1)
    srgb = np.where(taban <= .0031308, taban * 12.92, 1.055 * taban ** (1 / 2.4) - .055); r = np.random.default_rng(3); srgb = np.clip(np.round(srgb * 255 + r.uniform(-.5, .5, srgb.shape)), 0, 255).astype(np.uint8)
    cv2.imwrite(f'{K}/veri/gok_{ad}.png', srgb[:, :, ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 6]); cv2.imwrite(f'{K}/veri/gok_{ad}_k.png', kz8)
    # --- ışık: alt yarı küre = yerden seken ışık
    d, w = yonler(256, 128); kc = cv2.resize(im, (256, 128), interpolation=cv2.INTER_AREA)[::-1].copy(); alt = d[..., 1] < 0; ustw = np.where(alt, 0, w * np.maximum(d[..., 1], 0)); E = (kc * ustw[..., None]).sum((0, 1)) * (math.pi / 128) * (2 * math.pi / 256); gr, gk = np.array(P['gr'][0]), P['gr'][1]; El = float(E @ LUM); gun = gr / (gr @ LUM) * El * gk  # güneşe dik yüzeyin aldığı ışık
    yer = (E + gun * max(gy[1], .05)) / math.pi * np.array([.17, .15, .11]); ge = np.clip(-d[..., 1:2] / .12, 0, 1); kc = np.where(alt[..., None], kc * (1 - ge) + yer * ge, kc).astype(np.float32)
    X, Y, Z = d[..., 0], d[..., 1], d[..., 2]; dw = w * (math.pi / 128) * (2 * math.pi / 256); B = [np.ones_like(X), Y, Z, X, X * Y, Y * Z, 3 * Z * Z - 1, X * Z, X * X - Y * Y]; n = [.282095, .488603, .488603, .488603, 1.092548, 1.092548, .315392, 1.092548, .546274]; A = [math.pi] + [2 * math.pi / 3] * 3 + [math.pi / 4] * 5
    sh = [((kc * (b * dw)[..., None]).sum((0, 1)) * c * c * a / math.pi).tolist() for b, c, a in zip(B, n, A)]
    kucuk = cv2.resize(kc, (128, 64), interpolation=cv2.INTER_AREA); ds, ws = yonler(128, 64); ds = ds.reshape(-1, 3).astype(np.float32); ws = ws.ravel().astype(np.float32); mip = []
    for i in range(9):
        a, b = max(256 >> i, 1), max(128 >> i, 1); dd, _ = yonler(a, b); m = kc if i == 0 else suz(kucuk.reshape(-1, 3), ds, ws, dd.reshape(-1, 3).astype(np.float32), max((min(i, 6) / 6) ** 2, .02)).reshape(b, a, 3); mip.append(np.concatenate([m, np.ones((b, a, 1), np.float32)], -1).astype(np.float16).view(np.uint16).ravel())
    kkv.yaz(f'{K}/veri/gok_{ad}.kkv', dict(gunYon=[round(float(v), 5) for v in gy], gunRenk=[round(float(v), 4) for v in gun], sh=sh, kazanc=enb, e0=E0, kaynak=P['hdr']), yans=np.concatenate(mip)); print(ad, 'gök ışığı', np.round(E, 3), 'güneş', np.round(gun, 3))
    on = cv2.resize(G, (1600, 400), interpolation=cv2.INTER_AREA) * .9; on = on * (2.51 * on + .03) / (on * (2.43 * on + .59) + .14); cv2.imwrite(f'/tmp/claude-0/s/783266936784/scratchpad/ej/dene/gok_{ad}.jpg', (np.clip(on, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[:, :, ::-1])
if __name__ == '__main__':
    nb.set_num_threads(3)
    for a in sys.argv[1:] or GOK: yap(a)
