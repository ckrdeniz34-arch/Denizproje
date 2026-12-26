"""Haritanın üstten bakan renk ve katman resimleri. renk: 2 m/piksel, zeminin kendi rengi (sRGB png); katman: 4 m/piksel R ot, G orman tabanı, B moloz (kalanı çıplak kaya).
Kullanım: python boya.py gol [x0 z0 x1 z1: yalnız bu dikdörtgen]   Girdi: CALISMA/<ad>_h.npy, varsa CALISMA/<ad>_agac.f32 (oyundaki ağaç yerleri, agac_dok.cjs yazar: iğne halısı gerçek ağaçların altına düşer)   Ayarlar: haritalar/<ad>.json 'boya'
Kural: çıplak granit yalnız dik yerde ve kabarık kubbelerde kalır; yatık olan her yer toprak tutar. Kubbelerde soyulma levhaları, uzun eklem çatlakları, su izleri, çatlakta çalı; uzaktan yamacı yamaç yapan küçük koyu benekler (çalı, kaya, gölgeleri) tek tek serpilir."""
import os, sys, time
from ortak import *
from PIL import Image
from scipy.ndimage import maximum_filter
CIKTI = os.environ.get('ARAZI_CIKTI', VERI)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
BOYA = dict(granit=[.212, .196, .172], granit_koyu=[.105, .099, .089], granit_acik=[.310, .290, .256], duvar=[.325, .312, .292], pas=[.250, .168, .098], su_izi=[.052, .049, .044], ot=[.310, .240, .118], ot_yesil=[.138, .160, .060], funda=[.175, .092, .058], toprak=[.170, .128, .086], igne=[.168, .122, .076], humus=[.092, .070, .049], yosun=[.108, .124, .046],
            egrelti=[.134, .146, .052], moloz=[.185, .172, .152], kum=[.225, .195, .150], camur=[.092, .069, .048], cakil=[.185, .170, .150], cali=[.052, .064, .027], cali_kizil=[.140, .058, .032], cali_altin=[.230, .150, .042])
def karis(a, b, w): return a * (1 - w[..., None]) + np.asarray(b, 'f4') * w[..., None]

@nb.njit(cache=True, parallel=True)
def surt(N, gx, gz, L):
    """gürültüyü yamaç yönünde sürt (iniş çizgisi boyunca ortalama): su izi gibi ince uzun çizgiler"""
    n, m = N.shape; o = np.empty((n, m), np.float32)
    for i in nb.prange(n):
        for j in range(m):
            s = N[i, j]; t = 1.
            for yon in (-1., 1.):
                y = float(i); x = float(j)
                for k in range(L):
                    a = min(max(int(y + .5), 0), n - 1); b = min(max(int(x + .5), 0), m - 1); u = gx[a, b]; v = gz[a, b]; q = math.sqrt(u * u + v * v) + 1e-6; x += yon * u / q; y += yon * v / q
                    if x < 0 or y < 0 or x > m - 1 or y > n - 1: break
                    w = 1. - k / L; s += N[min(int(y + .5), n - 1), min(int(x + .5), m - 1)] * w; t += w
            o[i, j] = s / t
    return o
@nb.njit(cache=True)
def serp(R, X, Y, B, C, gx, gy, golge, kap):
    """noktaları resme bas: yumuşak kenarlı leke, güneşin ters yanında kendi gölgesi. X Y piksel, B yarıçap (piksel), C renk"""
    n, m = R.shape[0], R.shape[1]
    for t in range(len(X)):
        for pas in range(2):
            x = X[t] + (gx * B[t] * 1.1 if pas == 0 else 0.); y = Y[t] + (gy * B[t] * 1.1 if pas == 0 else 0.); r = B[t] * (1.15 if pas == 0 else 1.); q = int(r + 1.5)
            for i in range(int(y) - q, int(y) + q + 1):
                for j in range(int(x) - q, int(x) + q + 1):
                    if i < 0 or j < 0 or i >= n or j >= m: continue
                    e = math.sqrt((j - x) ** 2 + (i - y) ** 2); w = min(max(r + .5 - e, 0.), 1.)
                    if w <= 0: continue
                    if pas == 0:
                        w *= golge
                        for c in range(3): R[i, j, c] *= 1 - w
                    else:
                        w *= kap
                        for c in range(3): R[i, j, c] += (C[t, c] - R[i, j, c]) * w

def agaclar(ad, n, d):
    """oyundaki ağaçlardan iki harita: dip (iğne halısı ve gök gölgesi) ve çevre (çalı, eğrelti sıklığı) 0-1"""
    y = f'{CALISMA}/{ad}_agac.f32'
    if not os.path.exists(y): return None
    f = np.fromfile(y, 'f4'); k = int(f[0]); T = f[1:1 + 4 * k].reshape(-1, 4); T = T[T[:, 1] > -500]; q = T[:, 3].astype(np.int64); tur = q & 15; ol = .24 + ((q >> 11) & 63) * (1.02 / 63); r = np.array([2.6, 3.4, 3.2, 3.0, 2.8, 3.6, 4.4, 1., 1.2] + [2.] * 7)[tur] * ol
    A = np.zeros((n, n), 'f4'); j, i = ((T[:, 0] + YARI) / d).astype(int).clip(0, n - 1), ((T[:, 2] + YARI) / d).astype(int).clip(0, n - 1); np.add.at(A, (i, j), (np.pi * r * r / (d * d)).astype('f4')); return 1 - np.exp(-1.25 * gaussian_filter(A, 1.15)), 1 - np.exp(-1.5 * gaussian_filter(A, 5.5))

def birikim(ad, H):
    """su toplama haritaları (yavaş; yalnız yükseklik değişince yeniden)"""
    y, h = f'{CALISMA}/{ad}_birikim.npz', f'{CALISMA}/{ad}_h.npy'
    if os.path.exists(y) and os.path.getmtime(y) > os.path.getmtime(h): q = np.load(y); return q['su'], q['nem']
    A = akis(gaussian_filter(H, 1.6)); su = np.clip((np.log2(gaussian_filter(A, .8) + 1) - 4.5) / 7, 0, 1); A2 = akis(gaussian_filter(H[::4, ::4], 2)); nem = np.clip(np.log2(gaussian_filter(A2, 2.5) + 1) / 9, 0, 1).repeat(4, 0).repeat(4, 1); nem = gaussian_filter(nem, 5); np.savez(y, su=su.astype('f4'), nem=nem.astype('f4')); return su, nem

def boya(ad, kes=None):
    """kes: [x0, z0, x1, z1] metre; verilirse yalnız o dikdörtgen yeniden boyanır ve eldeki resmin üstüne yazılır (hızlı deneme)"""
    m = harita(ad); o = m.get('boya', {}); B = {**BOYA, **o.get('renk', {})}; H = np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'); n = len(H); c, d = izgara(n); X, Z = np.meshgrid(c, c); su, nem = birikim(ad, H); pay = 48
    if kes: a0, b0, a1, b1 = [int(np.clip((v + YARI) / d, 0, n)) // 2 * 2 for v in kes]; dl = (slice(max(b0 - pay, 0), min(b1 + pay, n)), slice(max(a0 - pay, 0), min(a1 + pay, n)))
    else: a0 = b0 = 0; a1 = b1 = n; dl = (slice(0, n), slice(0, n))
    H, X, Z, su, nem = [np.ascontiguousarray(q[dl]) for q in (H, X, Z, su, nem)]; rg = np.random.default_rng(m.get('boya_tohum', 5))
    s1 = gaussian_filter(H, 1.); gz, gx = np.gradient(s1, d); e = np.degrees(np.arctan(np.hypot(gx, gz))); s4 = gaussian_filter(H, 4); gz4, gx4 = np.gradient(s4, d); e4 = np.degrees(np.arctan(np.hypot(gx4, gz4))); g3, g11, g30 = gaussian_filter(H, 3), gaussian_filter(H, 11), gaussian_filter(H, 30)
    cuk = np.clip((g3 - s1) / 1.6, -1, 1); cuk2 = np.clip((g11 - g3) / 6, -1, 1); cuk3 = np.clip((g30 - g11) / 16, -1, 1); F = lambda boy, k=4, t=1: fbm(X, Z, boy, k, t)
    f12, f26, f55, f120 = F(12, 3, 40), F(26, 4, 8), F(55, 4, 41), F(120, 4, 9)
    # çıplak kaya: dik yer; kubbe sırtı (kabarık, 15 dereceden dik); yatıkta tek tük levha
    kabar = -(cuk2 * .9 + cuk3 * .8 + cuk * .25); dik = smooth(31, 41, e + 6 * f26); kubbe = smooth(13, 25, e4 + 4 * f55) * smooth(-.02, .50, kabar + .42 * f120 + .34 * f55 + .10 * f12 - .50 * (nem - .35)); yama = .85 * smooth(.40, .62, .60 * f55 + .42 * f26 + .45 * kabar) * smooth(3, 9, e4 + 3 * f26)
    kot = smooth(o.get('cayir_kot', 420), o.get('cayir_kot', 420) + 190, H + 60 * F(260, 3, 10)); yama = np.maximum(yama, kot * smooth(-.22, .30, f55 * .8 + kabar * .8 + f26 * .4) * .92); ciplak = np.maximum(np.maximum(dik, kubbe), yama)
    # eklem çatlakları (iki takım, bütün haritada aynı yönde) ve soyulma levhalarının kenarı: toprak ve çalı buralara tutunur
    def eklem(aci, ara, tohum):
        a = math.radians(aci); u = (X * math.cos(a) + Z * math.sin(a) + 13 * F(170, 3, tohum) + 3.2 * F(36, 3, tohum + 1)) / ara; i = np.floor(u); k = ((np.sin(i * 12.9898 + tohum) * 43758.5453) % 1) * .6 + .2; s = np.abs(u - i - k) * ara; return np.exp(-(s / 1.5) ** 2) * smooth(-.12, .22, F(105, 3, tohum + 2) + .25 * ((np.sin(i * 78.233 + tohum) * 9631.17) % 1 - .5))
    ck = np.maximum(eklem(24, 46, 50), .85 * eklem(112, 62, 60)) * smooth(6, 14, e4)
    kal = 7.5; q = (g3 + 8.5 * F(85, 3, 70) + 2.0 * F(21, 3, 71)) / kal; fr = q - np.floor(q); kn = smooth(-.18, .20, F(75, 3, 72)) * smooth(9, 18, e4) * (1 - smooth(48, 58, e4)); dud = np.exp(-(np.minimum(fr, 1 - fr) * kal / np.maximum(np.tan(np.radians(np.maximum(e4, 6))), .1) / 1.7) ** 2) * kn; taze = smooth(.0, .10, fr) * smooth(.42, .10, fr) * kn
    toprak = 1 - ciplak; toprak = np.maximum(toprak, .85 * smooth(.35, .8, ck * (1 - smooth(38, 48, e)) + .25 * f12)); raf = (1 - smooth(20, 32, e)) * smooth(38, 52, maximum_filter(e4, 9)) * smooth(-.2, .3, F(22, 3, 11) + .25); toprak = np.maximum(toprak, raf * .9)
    # moloz: duvar dibi, orta eğim; kubbelerin eteğinde iri taş
    duvar = gaussian_filter((e > 48).astype('f4'), 14); etek = gaussian_filter((ciplak > .6).astype('f4'), 7) * (1 - ciplak) * smooth(8, 18, e4); moloz = smooth(.05, .32, duvar + .15 * F(60, 3, 5)) * smooth(14, 24, e4) * (1 - smooth(38, 46, e4)) * smooth(-.40, .30, cuk2 + .35 * F(90, 3, 6)); moloz = np.maximum(moloz, .8 * smooth(.30, .62, etek + .35 * F(34, 3, 7) + .25 * cuk)); moloz = np.maximum(moloz, smooth(.30, .62, F(34, 3, 7) + .8 * cuk) * smooth(22, 30, e) * (1 - smooth(38, 45, e)) * .6)
    # orman tabanı: ağaçların altı ve çevresi. Ağaç yerleri oyundan okunur; yoksa sıklık haritasından
    O = gaussian_filter(kkv.oku(f'{VERI}/arazi_{ad}.kkv')['orman'].astype('f4') / 255, 1.); O = np.clip(ornek(O, X, Z), 0, 1); ag = agaclar(ad, n, d); dip, cev = [np.ascontiguousarray(q[dl]) for q in ag] if ag else (smooth(.25, .8, O + .4 * F(9, 2, 12)), O)
    orman = toprak * np.clip(smooth(.10, .50, cev + .22 * f26 + .10 * f12) * .85 + dip, 0, 1); orman = np.maximum(orman, .9 * dip * (1 - smooth(36, 48, e))); ot = np.clip(toprak * (1 - orman), 0, 1)
    # yerler: çiğnenmiş toprak ortada, kenarda ot
    cig = np.zeros_like(H)
    for a, y in m['yerler'].items():
        if not y.get('en') or 'zemin' not in y: continue
        t = math.radians(y.get('yon', 0)); dx, dz = X - y['x'], Z - y['z']; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); q = np.hypot(np.maximum(np.abs(U) - y['en'] / 2, 0), np.maximum(np.abs(V) - y['boy'] / 2, 0)) + 9 * F(18, 3, 13); w = 1 - smooth(-2, 18, q); z = y['zemin']; ym = smooth(-.25, .25, F(19, 4, 14)); ot = ot * (1 - w) + w * z[0] * (.30 + .60 * ym); orman = orman * (1 - w) + w * z[1] * (1 - .5 * ym); moloz = moloz * (1 - w) + w * z[2]; cig = np.maximum(cig, w * (1 - z[0] * (.30 + .60 * ym)))
    alt = H < -.4; kum = smooth(2.3, .5, H + 1.1 * F(24, 3, 15)) * (1 - smooth(11, 21, e)); moloz = np.clip(moloz, 0, 1) * (1 - kum); ot *= 1 - kum * .8; orman *= 1 - kum * .8; ot[alt] = 0; orman[alt] = 0
    # ---- renk: kaya
    lek, lek2 = F(210, 5, 20), F(48, 4, 21); bos = np.ones(H.shape + (3,), 'f4'); r = karis(bos * np.array(B['granit'], 'f4'), B['granit_acik'], .85 * smooth(.02, .50, lek + .45 * f55 + .25 * kabar)); r = karis(r, B['granit_koyu'], .72 * smooth(.02, .42, -lek * .7 + .55 * lek2 + .20 * f12)); r = karis(r, B['pas'], .42 * smooth(.16, .55, F(95, 4, 22) + .35 * lek2))
    r = karis(r, np.array(B['granit_acik']) * 1.06, .55 * taze * ciplak); beyaz = rg.normal(size=H.shape).astype('f4'); iz = surt(gaussian_filter(beyaz, .55), gx4, gz4, 26); iz /= iz.std(); iz2 = surt(gaussian_filter(beyaz[::-1], 1.3), gx4, gz4, 60); iz2 /= iz2.std(); sut = smooth(.35, 1.5, iz * .75 + iz2 * .75 + 2.2 * su + 1.1 * lek2 - .25) * smooth(15, 27, e4); r = karis(r, B['su_izi'], .78 * sut * (1 - .5 * taze)); r *= (1 + .14 * lek2 + .10 * np.clip(iz, -2, 2) * smooth(18, 30, e4) + .10 * f12)[..., None]
    r *= (1 - .30 * np.clip(cuk, 0, 1) + .14 * np.clip(-cuk, 0, 1))[..., None]; r = karis(r, B['granit_koyu'], .85 * dud); r = karis(r, np.array(B['humus']), .80 * ck); kuz = np.clip(-gz / (np.hypot(gx, gz) + .3), -1, 1); r = karis(r, B['yosun'], .34 * smooth(.05, .75, (1 - e / 90) * .45 + .5 * nem + .35 * F(70, 4, 23) + .12 * f12) * (1 - smooth(46, 60, e)))
    dv = np.clip(smooth(40, 52, e4), 0, 1); r = r * (1 - dv[..., None] * .75) + (np.array(B['duvar'], 'f4') * (1 + .16 * lek2 - .45 * sut)[..., None]) * dv[..., None] * .75  # dik duvarın rengi gölgelendiricide yandan gelir, burada açık kalır
    # ---- renk: toprak örtüleri
    nm = np.clip(smooth(.28, .80, nem + .50 * F(75, 4, 24) + .28 * cuk2), 0, 1); ko = karis(bos * np.array(B['ot'], 'f4'), B['ot_yesil'], nm); ko = karis(ko, B['funda'], .75 * smooth(.16, .42, F(38, 4, 31) + .25 * f12 + .15 * kabar)); ko = karis(ko, B['toprak'], .80 * smooth(.16, .44, F(17, 3, 32) + .35 * F(60, 3, 33) - .20 * nm)); ko *= (1 + .26 * F(33, 4, 25) + .20 * F(8, 2, 26))[..., None]
    ro = karis(bos * np.array(B['igne'], 'f4'), B['humus'], np.clip(.55 * smooth(-.25, .35, F(21, 3, 27)) + .65 * dip, 0, 1)); ro = karis(ro, B['yosun'], .75 * smooth(.08, .36, F(30, 4, 28) + .18 * f12 + .25 * (nem - .4))); ro = karis(ro, B['egrelti'], .70 * smooth(.14, .40, F(15, 3, 34) + .20 * F(50, 3, 35))); ro *= (1 + .22 * F(9, 2, 36))[..., None] * (1 - .30 * dip)[..., None]
    rm = bos * np.array(B['moloz'], 'f4') * (1 + .28 * F(9, 3, 29) + .12 * lek)[..., None]; r = karis(r, rm, moloz); r = r * (1 - ot[..., None]) + ko * ot[..., None]; r = r * (1 - orman[..., None]) + ro * orman[..., None]; tp = karis(bos * np.array(B['toprak'], 'f4'), B['camur'], .8 * smooth(-.05, .35, F(16, 3, 37) + .3 * cuk)); tp = karis(tp, B['cakil'], .55 * smooth(.10, .40, F(11, 3, 38))); r = karis(r, tp, .92 * cig)
    r = karis(r, karis(bos * np.array(B['kum'], 'f4'), B['camur'], .45 * smooth(-.1, .4, F(20, 3, 39))), kum * .92)
    # ---- serpinti: çalı, küçük kaya ve gölgeleri (güneş kuzeyin 24 derece sağında)
    gk = np.array([-math.sin(math.radians(24)), math.cos(math.radians(24))]); serpil = np.zeros(H.shape + (3,), 'f4')
    def sec(N, w): p = w.ravel().astype('f8'); p = np.clip(p, 0, None); m2 = H.shape[1]; s = np.searchsorted(np.cumsum(p) / p.sum(), rg.random(N)).clip(0, H.size - 1); return (s % m2) + rg.random(N) - .5, (s // m2) + rg.random(N) - .5
    kara = (H > .8) & (e < 47); yk = np.zeros_like(H); yk[kara] = 1; yk *= (1 - .97 * np.clip(cig * 1.6, 0, 1)) * (1 - kum)
    km = smooth(-.10, .35, F(45, 3, 80)); wc = yk * (ot * (.25 + .9 * km) + .30 * orman + 1.6 * ck * ciplak + .75 * dud * ciplak * km + .05 * ciplak); N = int(o.get('cali_sayi', 170000) * H.size / n / n); x, y = sec(N, wc); rk = np.array([B['cali'], B['cali'], B['yosun'], B['cali_kizil'], B['cali_altin']], 'f4')[rg.choice(5, N, p=[.38, .22, .16, .14, .10])] * rg.uniform(.65, 1.5, (N, 1)); r = np.ascontiguousarray(r.astype('f8')); serp(r, x, y, rg.uniform(.35, 1.15, N) ** 1.2, rk.astype('f8'), gk[0], gk[1], .42, .88)
    wt = yk * (.5 * moloz + 1.1 * etek * (1 - ciplak) + .22 * ot + .16 * orman + .35 * ciplak * smooth(.1, .5, F(40, 3, 81))); N = int(o.get('tas_sayi', 70000) * H.size / n / n); x, y = sec(N, wt); rk = np.array([B['granit_acik'], B['granit'], B['granit_koyu']], 'f4')[rg.choice(3, N, p=[.40, .40, .20])] * rg.uniform(.75, 1.25, (N, 1)); serp(r, x, y, rg.uniform(.3, .95, N), rk.astype('f8'), gk[0], gk[1], .50, .85); r = r.astype('f4')
    # ---- kıyı: ıslak koyu şerit, üstünde hafif ağarmış su izi
    ks = H + 1.1 * F(18, 3, 30); bant = smooth(.5, 1.4, ks) * (1 - smooth(2.0, 3.8, ks)); r = karis(r, B['granit_acik'], bant * .22 * (1 - ot) * (1 - orman) * (1 - kum)); r *= (1 - .45 * smooth(-.6, .1, H) * (1 - smooth(.25, .9, ks)))[..., None]; r = np.where(alt[..., None], r * .55 + np.array([.105, .092, .062]) * .45, r)
    np.clip(r, .008, 1, out=r); k = np.stack([ot, orman, np.maximum(moloz, 0)], -1); ic = (slice(b0 - dl[0].start, b1 - dl[0].start), slice(a0 - dl[1].start, a1 - dl[1].start)); r, k, H = r[ic], k[ic], H[ic]; print('renk ort', r.mean((0, 1)), 'ot', ot.mean(), 'orman', orman.mean(), 'moloz', moloz.mean(), 'çıplak', ciplak.mean())
    r8 = (srgb(r) * 255 + .5).astype('u1'); k = k.reshape(k.shape[0] // 2, 2, k.shape[1] // 2, 2, 3).mean((1, 3)); k8 = (np.clip(k, 0, 1) * 255 + .5).astype('u1'); yr, yk = f'{CIKTI}/arazi_{ad}_renk.png', f'{CIKTI}/arazi_{ad}_katman.png'
    if kes: t = np.asarray(Image.open(yr)).copy(); t[b0:b1, a0:a1] = r8; r8 = t; t = np.asarray(Image.open(yk)).copy(); t[b0 // 2:b1 // 2, a0 // 2:a1 // 2] = k8; k8 = t
    Image.fromarray(r8).save(yr, compress_level=1 if kes else 6); Image.fromarray(k8).save(yk); g = tepe_golge(H, d, 24, 40)[..., None] * .8 + .45; Image.fromarray((srgb(np.clip(r * g * 2.6, 0, 1)) * 255).astype('u1')).save(f'{CALISMA}/{ad}_boya{"_kes" if kes else ""}.png')
if __name__ == '__main__': nb.set_num_threads(int(os.environ.get('CEK', 3))); t = time.time(); boya(sys.argv[1], [float(v) for v in sys.argv[2:6]] if len(sys.argv) > 5 else None); print(round(time.time() - t, 1), 's')
