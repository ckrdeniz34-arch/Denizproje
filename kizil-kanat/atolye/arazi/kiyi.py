"""Kıyı haritalarının yükseklik alanı ("Sisli Liman"): gerçek kıyı parçaları tek haritada buluşur, koy, kanal, liman ve deniz yığınları yontulur.
Kullanım: python kiyi.py liman [--n 2048|4096] [--yerler: hesaplama, eldeki yükseklikle yalnız veri/harita_<ad>.json] [--resim: yalnız plan]   Çıktı: CALISMA/<ad>_h.npy (n 2048) ya da <ad>_h4096.npy, <ad>_plan.png
Bütün zincir (boş makinede 6 dk, ARAZI_CALISMA çalışma klasörü, uzun işler ../sira.sh ile):
  v/bin/python -I kaynak_kiyi.py AD; v/bin/python -I kaynak.py AD      gerçek parçalar ve uzak dağlar (rasterio'lu ortam, bkz. REHBER.md)
  kiyi.py AD; kiyi.py AD --n 4096      yükseklik, plan resmi, yerlerin yayını
  ag_kiyi.py AD parca [satır ...]; ag_kiyi.py AD birlestir; uzak.py AD      çizim ağı (yalnız değişen satırlar yenilenebilir), uzak halka
  paket_kiyi.py AD alan; paket_kiyi.py AD ag; yerlestir.py AD; paket_kiyi.py AD alan      oyunun dosyaları; kayalar ve şelale; ağaç haritası dereyi bilsin diye 'alan' bir kez daha
  node agac_dok.cjs AD; boya_kiyi.py AD; iz.py AD      renkler ve yollar (ağaç yerlerini bilir)      doku_kiyi.py yalnız dokunun kendisi değişince
  node sina.cjs AD; node sina_kiyi.cjs AD      denemeler
Girdi: haritalar/<ad>.json; parçalar kaynak_kiyi.py ile iner (CALISMA/ham/<ad>_<parça>.npy). Deniz y = 0'dır; su altı da yükseklik alanındadır (eksi).
yukseklik.py'deki bütün işler burada da geçerlidir (duz, yuksel, raf, dik, yatak, carpan, gunesli, dolgu); yeniler:
  yama    başka bir gerçek kıyı parçasını döndürüp (ayna, ölçek) çokgen içine koyar     koy     denizi karaya oyar: çokgen içi su, dışı 'egim' ile yükselen kıyı
  yigin   deniz yığını: taban çizgisi gerçek bir adacıktan, duvarı ve eğik tepesi bizden   deniz   su altı: kıyıya uzaklıktan derinlik       kanal   gemi yolu: derin ve boş
  yamac   suya inen basamaklı yerleşim yamacı (rıhtım yolu, set set mahalle)            set     dalga aşındırma düzlüğü: suyun hemen üstünde kaya, gelgit havuzları    cep  yar dibinde küçük kumsal      asindir  deniz kıyıyı yer, dik yar bırakır"""
import sys, time
from yukseklik import *
from yuzey_kiyi import yuz2_alan
from scipy.ndimage import label, distance_transform_edt, maximum as lab_max

@nb.njit(cache=True, parallel=True)
def cokgen_uz(X, Z, P):
    """çokgene işaretli uzaklık (m), içi eksi"""
    n, m = X.shape; o = np.empty((n, m), np.float32); k = len(P)
    for i in nb.prange(n):
        for j in range(m):
            x = X[i, j]; z = Z[i, j]; e = 1e18; ic = False
            for a in range(k):
                b = (a + 1) % k; ax = P[a, 0]; az = P[a, 1]; ex = P[b, 0] - ax; ez = P[b, 1] - az; t = ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez + 1e-9); t = min(max(t, 0.), 1.); dx = x - ax - ex * t; dz = z - az - ez * t; q = dx * dx + dz * dz
                if q < e: e = q
                if (az > z) != (P[b, 1] > z) and x < ex * (z - az) / (P[b, 1] - az) + ax: ic = not ic
            e = math.sqrt(e); o[i, j] = -e if ic else e
    return o
@nb.njit(cache=True, parallel=True)
def yol_uz(X, Z, P):
    """kırık çizgiye uzaklık ve çizgi boyunca yer (0..1)"""
    n, m = X.shape; D = np.empty((n, m), np.float32); T = np.empty((n, m), np.float32); k = len(P); top = 0.; L = np.zeros(k)
    for a in range(1, k): top += math.hypot(P[a, 0] - P[a - 1, 0], P[a, 1] - P[a - 1, 1]); L[a] = top
    for i in nb.prange(n):
        for j in range(m):
            e = 1e18; s = 0.
            for a in range(k - 1):
                ax = P[a, 0]; az = P[a, 1]; ex = P[a + 1, 0] - ax; ez = P[a + 1, 1] - az; t = ((X[i, j] - ax) * ex + (Z[i, j] - az) * ez) / (ex * ex + ez * ez + 1e-9); t = min(max(t, 0.), 1.); dx = X[i, j] - ax - ex * t; dz = Z[i, j] - az - ez * t; q = dx * dx + dz * dz
                if q < e: e = q; s = (L[a] + (L[a + 1] - L[a]) * t) / top
            D[i, j] = math.sqrt(e); T[i, j] = s
    return D, T
def ymax(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.maximum(a, b) + h * h * k * .25   # yumuşak birleşim / kesişim
def ymin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def egri(P, adim=12.):
    """noktaların arasından yumuşak kapalı çizgi (Catmull-Rom)"""
    P = np.array(P, float); n = len(P); o = []
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]; k = max(1, int(np.linalg.norm(c - b) / adim))
        for t in np.arange(k) / k: o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(o)

def teras(o, X, Z):
    """yerleşim yamacının teras yüzeyi ve set boyunca derinlik g (m, sokaktan içeri)"""
    X, Z = np.atleast_2d(np.asarray(X, 'f4')), np.atleast_2d(np.asarray(Z, 'f4')); g = -(Z - o['z']); g = g + smooth(18, 150, g) * ((X - o['orta']) / 270) ** 2 * o.get('ic', 60) + smooth(14, 60, g) * (11 * fbm(X, Z, 150, 3, 67) + 3 * fbm(X, Z, 38, 3, 68)); q = np.maximum(g - o['sokak'], 0) / o['en']; k = np.floor(q); f = q - k; b = o['basamak']; e = o['set_en']; se = smooth(1.18, .80, np.hypot((X - e[0]) / e[1], (Z - e[2]) / e[3]) + .16 * fbm(X, Z, 90, 3, 74)); f = smooth(0, .16, f) * .94 + .06 * f + (1 - se) * (f - smooth(0, .16, f) * .94 - .06 * f); T = o['y'] + np.where(g > o['sokak'], b * (k + f) + (1 - se) * 1.8 * fbm(X, Z, 44, 4, 75) * smooth(0, 1, q), 0)
    return np.minimum(T, o['ust'] + .07 * np.maximum(g - o['sokak'] - (o['ust'] - o['y']) / b * o['en'], 0)), g
def yol_ekseni(o, g): return o['orta'] - 18 + 26 * np.sin(np.maximum(g - o['sokak'], 0) / 58.)   # ana yolun kıvrımı (x)
def kasaba_plani(o):
    """evler, ambarlar, kilise: teras teras, ana yolun iki yanında; hepsi denize bakar. Döner [{tur, x, z, y, yon (rad), en, boy}]"""
    P = []; r = np.random.default_rng(o.get('tohum', 4)); zz = np.arange(o['z'] - 420, o['z'] + 1, .5)
    def koy(tur, x, gh, en, boy, y):
        T, g = teras(o, np.full(len(zz), x), zz); g = g[0]; i = int(np.argmin(np.abs(g - gh))); z = float(zz[i]); e = 6.; za = []
        for xx in (x - e, x + e): g2 = teras(o, np.full(len(zz), xx), zz)[1][0]; za.append(float(zz[int(np.argmin(np.abs(g2 - gh)))]))
        P.append(dict(tur=tur, x=round(float(x), 1), z=round(z, 1), y=round(float(y), 2), yon=round(math.pi + math.atan2(za[1] - za[0], 2 * e), 3), en=en, boy=boy))
    for x in o.get('ambar', []): koy('ambar', x, o['sokak'] - 9.5, 28, 14, o['y'])
    K = o.get('kilise')
    for k in range(int((o['ust'] - o['y']) / o['basamak'])):
        gh = o['sokak'] + (k + .60) * o['en']; y = o['y'] + (k + 1.03) * o['basamak']; yx = float(yol_ekseni(o, np.array(gh))); a, b = o['aralik'][k] if k < len(o['aralik']) else o['aralik'][-1]
        if K and K[1] == k: koy('kilise', K[0], gh, 34, 20, y)
        x = yx + 13 + r.uniform(0, 5)
        for yan in (1, -1):
            x = yx + yan * (13 + r.uniform(0, 5))
            while a < x < b:
                if not (K and K[1] == k and abs(x - K[0]) < 27) and r.random() > o.get('bos', .16): koy('ev', x, gh, 15, 13, y)
                x += yan * r.uniform(18.5, 25)
    return P
class Kiyi(Alan):
    TEMIZ = {}
    def __init__(s, ad, n=2048):
        s.m = harita(ad); s.ad = ad; s.n = n; c, s.d = izgara(n); s.X, s.Z = np.meshgrid(c, c); s.c = c; s.W = {}; y = s.m['yerlestir']
        s.H = s.parca_oku(dict(parca='taban', capa=y['capa_dunya'], x=y['capa_harita'][0], z=y['capa_harita'][1], yon=y['yon'], yatay=y['yatay']), s.X, s.Z); s.H *= y['dikey']
    # ---- gerçek parçalar ----
    def temiz(s, ad):
        """parçanın denizi temizlenmiş hali: dalga tepeleri silinir, su eksi (kıyıdan uzaklaştıkça derinleşir), kara deniz düzeyinden metre"""
        if ad in s.TEMIZ: return s.TEMIZ[ad]
        k = s.m['parcalar'][ad]; ham, y = f'{CALISMA}/ham/{s.ad}_{ad}.npy', f'{CALISMA}/ham/{s.ad}_{ad}_temiz.npy'; S = k['adim']
        if not os.path.exists(y) or os.path.getmtime(y) < os.path.getmtime(ham):
            h = np.load(ham) - k['su']; h[np.isnan(h)] = -5; kara = gaussian_filter(h, 1. / S) > k.get('esik', .9); L, n = label(kara); mx = lab_max(h, L, np.arange(n + 1)); say = np.bincount(L.ravel(), minlength=n + 1) * S * S; kal = (np.asarray(mx) > k.get('enaz', 2.6)) & (say > 24); kal[0] = False; kara = kal[L]; del L
            L, n = label(~kara); say = np.bincount(L.ravel(), minlength=n + 1) * S * S; gol = (say < 40000); gol[0] = False; kara |= gol[L]; del L  # karadaki küçük sular kara sayılır
            d = distance_transform_edt(~kara).astype('f4') * S; h = np.where(kara, np.maximum(h, .12), -np.minimum(d * .55, 30)).astype('f4'); np.save(y, h); print('  temizlendi', ad, h.shape, float(h.max()), flush=True)
        s.TEMIZ[ad] = (np.load(y, mmap_mode='r'), k['pencere'][0], k['pencere'][3], S); return s.TEMIZ[ad]
    def yerlestir(s, o, X, Z):
        """harita noktalarının parçadaki piksel yeri. yon: gerçekte hangi yön oyunda kuzey olur; ayna: doğu ile batı yer değiştirir"""
        A, X0, Y1, S = s.temiz(o['parca']); t = math.radians(o.get('yon', 0)); f = (math.sin(t), math.cos(t)); r = (math.cos(t), -math.sin(t)); q = o['yatay'] * S; dx = (X - o['x']) * (-1 if o.get('ayna') else 1); dz = Z - o['z']; E, N = o['capa']
        return (Y1 - N) / S - .5 - (dx * r[1] - dz * f[1]) / q, (E - X0) / S - .5 + (dx * r[0] - dz * f[0]) / q
    def parca_oku(s, o, X, Z, sira=1):
        A = s.temiz(o['parca'])[0]; i, j = s.yerlestir(o, X, Z); a, b, c, d = max(int(i.min()) - 3, 0), min(int(i.max()) + 5, A.shape[0]), max(int(j.min()) - 3, 0), min(int(j.max()) + 5, A.shape[1])
        if b - a < 4 or d - c < 4: return np.full(X.shape, -30, 'f4')
        return map_coordinates(np.asarray(A[a:b, c:d], 'f4'), [i - a, j - c], order=sira, mode='constant', cval=-30, prefilter=sira > 1).astype('f4')
    # ---- yalnız gereken dikdörtgende çalış ----
    def kes(s, x0, z0, x1, z1):
        f = lambda v: int(np.clip(round((v + YARI) / s.d), 0, s.n)); dl = (slice(f(z0), f(z1)), slice(f(x0), f(x1))); a = Kiyi.__new__(Kiyi); a.__dict__.update(s.__dict__); a.X, a.Z, a.H = s.X[dl], s.Z[dl], s.H[dl]; a.W = {}; return a, dl
    def uygula(s, o):
        t = time.time(); r = None
        if 'cokgen' in o: P = np.array(o['cokgen'], float); p = o.get('gecis', 50) * 1.5 + o.get('oyna', 0) * 2 + o.get('etki', 60); r = (P[:, 0].min() - p, P[:, 1].min() - p, P[:, 0].max() + p, P[:, 1].max() + p)
        elif 'yol' in o: P = np.array(o['yol'], float); p = o.get('etki', 220); r = (P[:, 0].min() - p, P[:, 1].min() - p, P[:, 0].max() + p, P[:, 1].max() + p)
        elif o['tur'] == 'yigin': p = o.get('r', 90) * o['yatay'] + 40; r = (o['x'] - p, o['z'] - p, o['x'] + p, o['z'] + p)
        elif 'en' in o and o['tur'] in ('duz', 'yuksel', 'raf', 'dik', 'carpan', 'dolgu', 'set', 'cep'): p = math.hypot(o['en'], o['boy']) * (.5 if o['tur'] in ('duz', 'yuksel', 'raf', 'set', 'cep') else .8) + o.get('gecis', 40) * 3 + (o.get('yan', 0) + o.get('rampa', 0)) * 1.8 + o.get('oyna', 9) * 2 + 40; r = (o['x'] - p, o['z'] - p, o['x'] + p, o['z'] + p)
        if r: a, dl = s.kes(*r); getattr(a, 'is_' + o['tur'])(o); s.H[dl] = a.H.astype('f4')
        else: getattr(s, 'is_' + o['tur'])(o); s.H = s.H.astype('f4')
        print(f"  {o['tur']:9s} {o.get('ad', ''):12s} {time.time() - t:.1f} s", flush=True)
    # ---- işler ----
    def is_yama(s, o):
        D = cokgen_uz(s.X, s.Z, egri(o['cokgen'])) + o.get('oyna', 0) * (s.oyna(75, 61) + .4 * s.oyna(22, 62)); P = s.parca_oku(o, s.X, s.Z); k = o.get('dikey', 1)
        if 'egri' in o: a = np.array(o['egri'], float); P = np.where(P > 0, np.interp(P, a[:, 0], a[:, 1]), P)   # gerçek yükseklik -> oyundaki yükseklik (m)
        else: P = np.where(P > 0, P * k, P)
        g = o.get('gecis', 50)
        if o.get('kip', 'koy') == 'koy': w = 1 - smooth(-g * .5, g * .5, D); s.H = s.H * (1 - w) + P * w
        else: w = 1 - smooth(-g, 0, D); s.H = ymax(s.H, P * w - 45 * (1 - w), o.get('kaynas', 3))
    def is_koy(s, o):
        """çokgenin içi su. egim: kıyının yükselişi (tan); egimler: [x, z, yarıçap, eğim] yerel kıyılar"""
        D = cokgen_uz(s.X, s.Z, egri(o['cokgen'])); du = o.get('duz_kiyi'); ny = 1 - (smooth(du[2] * 1.25, du[2] * .8, np.hypot((s.X - du[0]) / 1.6, s.Z - du[1])) if du else 0); D = D + ny * o.get('oyna', 12) * (s.oyna(110, 63) + .75 * s.oyna(42, 64) + .3 * s.oyna(17, 69)) + (1 - ny) * 3 * s.oyna(60, 63); e = np.full(D.shape, o.get('egim', .9), 'f4')
        for x, z, r, v in o.get('egimler', []): w = np.exp(-((s.X - x) ** 2 + (s.Z - z) ** 2) / (r * r)); e = e * (1 - w) + v * w
        e = e * np.clip(1 + .75 * s.oyna(64, 65) + .45 * s.oyna(23, 68), .35, 2.4); T = np.maximum(D, 0); ust = o.get('kiyi', .6) + T * e; dip = -o.get('derin', 26) * (1 - np.exp(D * o.get('dip', .5) / o.get('derin', 26))); s.H = np.where(D < 0, np.minimum(s.H, dip), ymin(s.H, ust, 5))
    def is_yigin(s, o):
        """deniz yığını. parca + capa: taban çizgisi alınan gerçek adacık (r m içinde); boy: tepe (m). bicim: 'blok' yatık düz tepe, 'bicak' uzun eksen boyunca testere sırt, 'kule' birkaç sivri kule.
        egik: [derece, yön] tepenin yatıklığı (yön: alçalan yan, kuzeyden saat yönünde); omuz: [oran, en m] duvardaki basamak; oturt: gerçek kabartının payı; dik: duvarın m/m dikliği"""
        A, X0, Y1, S = s.temiz(o['parca']); E, N = o['capa']; R = int(o.get('r', 90) / S); i, j = int((Y1 - N) / S), int((E - X0) / S); a, c = max(i - R, 0), max(j - R, 0); h = np.asarray(A[a:i + R, c:j + R], 'f4'); y, x = np.mgrid[0:h.shape[0], 0:h.shape[1]]; m = (h > o.get('taban', .3)) & (np.hypot(y - (i - a), x - (j - c)) < R - 2); L, n = label(m); q = L[i - a, j - c]
        if not q: raise SystemExit(f"yığın {o.get('ad')}: çapa suda")
        m = np.pad(L == q, 40); hh = np.pad(h, 40); sd = gaussian_filter((distance_transform_edt(m) - distance_transform_edt(~m)).astype('f4') * S, .9); hr = gaussian_filter(np.where(m, hh, 0), 1.1 / S); hr /= hr.max(); u, v = s.yerlestir(o, s.X, s.Z); k = [u - a + 40, v - c + 40]; sd = map_coordinates(sd, k, order=1, mode='nearest') * o['yatay']; hr = map_coordinates(hr, k, order=1, mode='nearest')
        r = np.random.default_rng(o.get('tohum', int(abs(o['x']) * 7 + abs(o['z'])))); t = int(r.integers(1, 9000)); X, Z = s.X, s.Z; F = lambda b, q=3, e=0: fbm(X, Z, b, q, t + e); boy = o['boy']; ic = sd > 1; mx, mz = X[ic].mean(), Z[ic].mean(); dx, dz = X - mx, Z - mz; C = np.cov(np.stack([dx[ic], dz[ic]])); ev, ek = np.linalg.eigh(C); ax = ek[:, 1]; uz, kis = 2 * math.sqrt(ev[1]), 2 * math.sqrt(ev[0]); U, V = dx * ax[0] + dz * ax[1], -dx * ax[1] + dz * ax[0]  # uzun eksen
        d = sd + 2.4 * F(24, 3) + 1.0 * F(8, 2, 5); ku = 1.2 + 4.2 * np.clip(.35 + 1.1 * F(38, 2, 7), 0, 1); q = o.get('dik', 6.) * (1 + .3 * F(34, 2, 11)); w = np.where(d < 0, d * 1.7, np.where(d < ku, 1.5 * d / ku + .25, 1.75 + (d - ku) * q))   # ku: su kenarındaki kaya eteği, q: duvarın dikliği
        on, eg = o.get('omuz', [.40 + .25 * r.random(), 2 + 7 * r.random()]); omz = eg * np.clip(.2 + 1.3 * F(48, 3, 9), 0, 1.6); h1 = boy * on * (1 + .25 * F(60, 2, 15)); as_ = np.maximum(w - h1, 0); w = np.where(w > h1, h1 + np.maximum(as_ - omz * q * .85, as_ * .12), w)
        kr = yuz2_alan(X + 3 * F(30, 2, 21), Z + 3 * F(30, 2, 22), o.get('kirik', 15.), t % 977, 1.3) + .15; ki = yuz2_alan(X, Z, 6., t % 977 + 9, 1.2) + .2; bicim = o.get('bicim', 'blok'); a0 = o.get('oturt', .30)
        if bicim == 'blok': g = math.radians(o.get('egik', s.m.get('egik', [14, 60]))[0]); yn = math.radians(o.get('egik', s.m.get('egik', [14, 60]))[1]); ust = boy * (1 - a0 + a0 * np.clip(hr, 0, 1) ** .7) - np.tan(g) * (dx * math.sin(yn) - dz * math.cos(yn)) + .06 * boy * kr + 1.6 * F(26, 3, 13)
        elif bicim == 'bicak':  # yatık levha: bir yanı yar, öbür yanı rampa (katmanların eğimi), sırtı testere; bir yerinden çentikli
            yn = 1 if r.random() < .5 else -1; yn = o.get('yar', yn); uu = U / uz + .10 * F(40, 3, 31); vv = yn * V / kis + .16 * F(22, 3, 32) + .22 * kr; sr = fbm(U + 0 * V, U * 0, uz * .42, 4, t + 31); cen = r.uniform(-.55, .55); env = 1 - .55 * np.clip(np.abs(uu) / 1.35, 0, 1) ** 2.4 - .34 * np.exp(-((uu - cen) / .10) ** 2); pro = np.where(vv > .30, 1 - .92 * smooth(.30, .98, vv), 1 + .52 * np.clip(vv - .30, -1.7, 0)); ust = boy * (env * (.86 + .24 * sr) * pro + .13 * kr + .045 * ki)
        else:  # dip kütlesi ve üstünde dik kenarlı kuleler; yan yüzleri kırık düzlemler yer
            ust = boy * o.get('dip', .30) * (.75 + .5 * np.clip(hr, 0, 1) ** .6 + .5 * kr + .25 * F(30, 3, 13)); K = o.get('kuleler', int(r.integers(2, 5))); R1 = (uz * kis) ** .5
            for e in range(K):
                pu = (r.random() - .5) * .25 * uz if e == 0 else (1 if e % 2 else -1) * r.uniform(.40, .85) * uz; pv = (r.random() - .5) * kis * (.2 if e == 0 else .7); b = boy * (1 if e == 0 else r.uniform(.45, .84)); R0 = R1 * (o.get('en', .82) if e == 0 else r.uniform(.42, .66)); dn = r.random() * 3.14; du, dv = (U - pu) * math.cos(dn) + (V - pv) * math.sin(dn), -(U - pu) * math.sin(dn) + (V - pv) * math.cos(dn)
                rr = (np.abs(du / 1.25) ** 2.6 + np.abs(dv) ** 2.6) ** (1 / 2.6) / R0 + .26 * kr + .11 * ki + .09 * F(16, 2, 40 + e); us = r.uniform(*o.get('siv', [1.7, 2.7])); tp = b * (1 + (du * r.uniform(-.2, .2) + dv * r.uniform(-.2, .2)) / R0) + .05 * boy * ki; ust = np.maximum(ust, np.minimum(tp, b * 1.12 * (1 - np.clip(rr, 0, 2) ** us)))
        h = ymin(w, np.maximum(ust, 1.6), 3 + boy * .03); s.H = ymax(s.H, np.maximum(h, -34), 2.)
    def is_yamac(s, o):
        """rıhtımın arkasındaki yerleşim yamacı: önde düz sokak, sonra set set yükselen teraslar (basamak m yüksek, en m derin) 'ust' yüksekliğine kadar. orta: vadinin ekseni (x), ic: yanlarda setlerin denize doğru kıvrılması (m); ana yol setleri rampayla aşar.
        Evlerin yeri (kasaba_plani) düzlenir ve harita_<ad>.json'a 'kasaba' olarak yazılır"""
        D = cokgen_uz(s.X, s.Z, egri(o['cokgen'])) + o.get('oyna', 0) * s.oyna(60, 66); T, g = teras(o, s.X, s.Z); T = T + s.oyna(21, 69, 2) * .12; b = o['basamak']; e = o['en']
        rm = o['y'] + np.clip((g - o['sokak'] + e * .5) / e, 0, 99) * b; rm = np.minimum(rm, o['ust']); yx = yol_ekseni(o, g); w = smooth(5.5, 2.6, np.abs(s.X - yx)) * (g > o['sokak'] - e * .5) * (g < (o['ust'] - o['y']) / b * e + o['sokak']); T = T * (1 - w) + rm * w
        for q in kasaba_plani(o): t = q['yon']; dx, dz = s.X - q['x'], s.Z - q['z']; u, v = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); q2 = np.maximum(np.abs(u) - q['en'] / 2, np.abs(v) - q['boy'] / 2); w = smooth(3.2, .6, q2); T = T * (1 - w) + q['y'] * w
        Dp = np.maximum(D, 0); ke = o.get('kesme', .75) * (1 + .75 * s.oyna(70, 76, 4) + .25 * s.oyna(19, 77)); u = np.maximum(ymin(s.H, T + Dp * ke, 7), T - Dp * o.get('dolgu', .7)); u = np.where(D < 0, T, u); on = s.Z > o['z'] + 1; u = np.where(on, np.minimum(s.H, np.where(np.abs(s.X - o['orta']) < o.get('rihtim', 85) + 20, -6.5, 99)), u); s.H = np.where(on & (s.H < 0), np.minimum(s.H, u), u)
    def is_set(s, o):
        """dalga aşındırma düzlüğü: kutu 'y' yüksekliğinde yatık kaya; 'havuz': [[sağ, ileri, yarı en, yarı boy, dip y]] gelgit havuzları (yerel eksende); 'kum': [[sağ, ileri, yarı en, yarı boy, y]] kum cebi; önü 'on' metrede suya iner"""
        d, u, v = s.kutu(o); n = s.oyna(17, 81) * o.get('oyna', 5) + s.oyna(6, 82) * 1.2; q = np.maximum(d + n * smooth(-2, 6, d), 0); y = o['y'] + .22 * s.oyna(9, 83) + .10 * np.round(2.5 * s.oyna(14, 84)); on = smooth(-.15, .55, v / np.maximum(np.hypot(u, v), 1)); L = o.get('on', 16) * on + o.get('yan', 7) * (1 - on); h = np.where(q < L * .55, y - (y - .5) * smooth(0, 1, q / (L * .55)) ** 1.2, .5 - (q - L * .55) * .55)
        for a, b, ra, rb, dy in o.get('havuz', []): w = np.hypot((u - a) / ra, (v - b) / rb) + .16 * s.oyna(5, 85); k = smooth(1.55, 1.0, w); h = h * (1 - k) + np.minimum(h, .55) * k; k = smooth(1.05, .62, w); h = h * (1 - k) + dy * k
        for a, b, ra, rb, ky in o.get('kum', []): w = np.hypot((u - a) / ra, (v - b) / rb) + .12 * s.oyna(9, 86); k = smooth(1.12, .72, w); h = h * (1 - k) + (ky - .05 * np.maximum(v - b, 0)) * k
        w = 1 - smooth(L * 1.1, L * 2.6, q); s.H = np.where(q <= 0, np.where(s.H > y + 2.5, s.H * (1 - o.get('oy', 1)) + h * o.get('oy', 1), h), np.where(w > 0, ymax(s.H, h, 1.2), s.H))
    def is_asindir(s, o):
        """deniz kıyıyı yer: yamacın eteği 'geri' metre çekilir, yerinde dalga düzlüğü, arkasında dik yar kalır. haric: [[x, z, r]] kumsallar; koy: içi ve çevresi korunan çokgen"""
        from scipy.ndimage import maximum_filter
        k = max(1, s.n // 2048); d1 = s.d * k; H0 = H = s.H[::k, ::k]; X, Z = s.X[::k, ::k], s.Z[::k, ::k]; kara = H > .3; L, _ = label(~kara); ic = (np.bincount(L.ravel()) * d1 * d1 < 6000)[L] & ~kara; kara = kara | ic; H = np.where(ic, np.maximum(H, gaussian_filter(np.maximum(H, 0), 7.)), H)  # içeride kalan çukur kara sayılır, dolar
        d = (distance_transform_edt(kara) * d1).astype('f4'); dm = maximum_filter(d[::2, ::2], size=int(80 / d1 / 2) | 1).repeat(2, 0).repeat(2, 1); w = np.ones(H.shape, 'f4')
        for x, z, r in o.get('haric', []): w *= smooth(r * .75, r * 1.15, np.hypot(X - x, Z - z))
        if 'koy' in o: w *= .55 + .45 * smooth(25, 75, cokgen_uz(X, Z, egri(o['koy'])))
        n1 = fbm(X, Z, 85, 3, 101); n2 = fbm(X, Z, 27, 3, 102); d0 = np.minimum(o['geri'] * (1 + .65 * n1 + .40 * n2), .32 * dm) * w; d0 = np.maximum(gaussian_filter(d0, 1.5), 0); t = gaussian_filter(d, .7) - d0; duz = -1.1 + 1.5 * fbm(X, Z, 19, 3, 103) + .7 * np.round(1.6 * n2) * .5 + 1.5 * smooth(-9, 0, t) - 1.6 * smooth(6, 0, d); q = o.get('dik', 5.) * (1 + .5 * fbm(X, Z, 33, 2, 104))
        fark = (np.where(kara & (d0 > .8), np.where(t < 0, np.minimum(duz, H), np.minimum(H, .7 + t * q)), H) - H0).astype('f4')
        if k > 1: g = (np.arange(s.n) + .5) / k - .5; fark = map_coordinates(fark, np.meshgrid(g, g, indexing='ij'), order=1, mode='nearest').astype('f4')
        s.H = s.H + fark
    def is_cukur(s, o):
        """çıkışı olmayan çukurları taşma kotuna kadar doldurur (parçaların ekinde ve eski yol dolgularının arkasında kalanlar)"""
        from skimage.morphology import reconstruction
        k = max(1, s.n // 2048); H = s.H[::k, ::k].astype('f4'); t = H.copy(); t[1:-1, 1:-1] = H.max(); D = reconstruction(t, H, method='erosion').astype('f4') - H; D = np.where((D > o.get('enaz', .8)) & (H > .5), D - .25, 0); D = np.maximum(gaussian_filter(D, .8), D * (D > 0)); print('    çukur', int((D > .5).sum() * (s.d * k) ** 2), 'm2, en derin', float(D.max()))
        if k > 1: g = (np.arange(s.n) + .5) / k - .5; D = map_coordinates(D, np.meshgrid(g, g, indexing='ij'), order=1, mode='nearest').astype('f4')
        s.H = s.H + D
    def is_cep(s, o):
        """yar dibinde cep kumsal: koyun dibini kumla doldurur. x, z orta; yon: denize baktığı yön; en, boy; ust: arkada kumun kotu"""
        u, v = s.yerel(o); n = 2.5 * s.oyna(26, 111) + 1. * s.oyna(9, 112); t = (v + n + o['boy'] / 2) / o['boy']; h = o['ust'] - np.clip(t, -.6, 1.6) ** 1. * (o['ust'] + 2.6) + .16 * s.oyna(12, 113); h = np.minimum(h, o['ust'] + .5); w = smooth(o['en'] / 2 + 6, o['en'] / 2 - 6, np.abs(u + n)) * smooth(1.55, 1.25, t); h = h * w - 30 * (1 - w); s.H = ymax(s.H, h, .5)
    def is_resif(s, o):
        """su yüzüne çıkan küçük kayalar: kıyıya uz metre içinde serpilir; 'bos' yollardan uzak durur"""
        r = np.random.default_rng(o.get('tohum', 9)); H = s.H[::4, ::4] if s.n == 4096 else s.H[::2, ::2]; d = 4.; su = H < 0; u = distance_transform_edt(su) * d; a, b = o['uz']; k = (u > a) & (u < b); X, Z = np.meshgrid(*(np.arange(1024) * d + d / 2 - YARI,) * 2); k &= np.hypot(X, Z) < 1950
        for y in o.get('bos', []): k &= yol_uz(X.astype('f4'), Z.astype('f4'), np.array(y['yol'], float))[0] > y['m']
        w = np.exp(-u / (b * .45)) * k * (.15 + np.maximum(fbm(X.astype('f4'), Z.astype('f4'), 210, 3, 91) + .15, 0)); w = w.ravel().astype('f8'); q = r.choice(w.size, o['sayi'], p=w / w.sum(), replace=False)
        dn = math.radians(o.get('dogrultu', 12))  # kayaların uzandığı yön: hepsi katmanların doğrultusunda
        for e in q:
            x, z = X.ravel()[e] + r.uniform(-2, 2), Z.ravel()[e] + r.uniform(-2, 2); R = 3.5 + 12 * r.random() ** 1.9; ust = r.uniform(-1.2, 1.4) + R * .26 * r.random(); p = R * 3.4 + 10; a, dl = s.kes(x - p, z - p, x + p, z + p); t = dn + r.normal(0, .22); dx, dz = a.X - x, a.Z - z; u, v = dx * math.sin(t) - dz * math.cos(t), dx * math.cos(t) + dz * math.sin(t); uz = r.uniform(1.4, 2.8)
            kr = yuz2_alan(a.X, a.Z, R * .55, int(e) % 971, 1.5) + .15; ki = yuz2_alan(a.X, a.Z, R * .2 + .8, int(e) % 971 + 3, 1.3) + .2; g = np.hypot(u / uz, v) / R + .55 * kr + .20 * fbm(a.X, a.Z, R * .8, 3, int(e) % 5000); h = ust + R * (.30 * kr + .10 * ki) + (v / R) * .10 * R - np.maximum(g - .35, 0) * R * 1.25; s.H[dl] = ymax(a.H, np.maximum(h, -30), .7).astype('f4')
    def is_deniz(s, o):
        """su altı: kıyıdan uzaklaştıkça iner; dik kıyının önü dik, kumsalın önü sığ. egimler: [x, z, yarıçap, eğim]"""
        k = max(1, s.n // 2048); H = s.H[::k, ::k]; d1 = s.d * k; su = H < 0; d, (iy, ix) = distance_transform_edt(su, return_indices=True); d = (d * d1).astype('f4'); g = gaussian_filter(np.maximum(H, 0), 7 / d1); e = np.hypot(*np.gradient(g, d1)).astype('f4'); eg = np.clip(gaussian_filter(e[iy, ix], 16 / d1) * o.get('egim', 1.1), o.get('enaz', .09), o.get('encok', 1.5)); del iy, ix, e, g; X, Z = s.X[::k, ::k], s.Z[::k, ::k]
        for x, z, r, v in o.get('egimler', []): w = np.exp(-((X - x) ** 2 + (Z - z) ** 2) / (r * r)); eg = eg * (1 - w) + v * w
        D = o.get('derin', 34); z = -D * (1 - np.exp(-eg * d / D)); z = z * (1 + .16 * fbm(X, Z, 46, 3, 72) * smooth(-13, -5, z)); z = np.where(su, np.minimum(np.minimum(z, np.maximum(H, -D)), -.05), 0).astype('f4'); zs = np.maximum(gaussian_filter(z, 13.), -D * .93); a_ = smooth(-7, -14, z); z = z * (1 - a_) + zs * a_  # derinde kırışıksız: dip görünmez, üçgen yemesin
        if k > 1: z = np.asarray(map_coordinates(z, np.meshgrid((np.arange(s.n) + .5) / k - .5, (np.arange(s.n) + .5) / k - .5, indexing='ij'), order=1, mode='nearest'), 'f4')
        s.H = np.where(s.H < 0, np.minimum(z, -.04), s.H)
    def is_kanal(s, o):
        """gemi yolu: 'bos' metre iki yana en az 'derin'; ötesi tabandan yükselir"""
        D, _ = yol_uz(s.X, s.Z, np.array(o['yol'], float)); s.H = np.minimum(s.H, -o['derin'] - 2 * s.oyna(60, 73) + np.maximum(D - o['bos'], 0) * o.get('egim', .6))
    def hepsi(s):
        for o in s.m['isler']: s.uygula(o)
        return s
def yayinla(ad, m, H):
    from yayin import yerler_yaz
    for o in m['isler']:
        if o['tur'] == 'yamac': m['oyun']['kasaba'] = kasaba_plani(o)
    mg = f'{CALISMA}/{ad}_magara.npy'
    if os.path.exists(mg): m['oyun']['magara'] = [[round(float(q[0])), round(float(q[1])), round(math.atan2(-q[2], q[3]), 2), round(float(q[4]) * 2), round(float(q[5]))] for q in np.load(mg) if q[4] > 6]  # x, z, ağzın baktığı yön (rad), en, boy
    y = f'{VERI}/harita_{ad}.json'; es = json.load(open(y)) if os.path.exists(y) else {}; return yerler_yaz(ad, m, H, {k: es[k] for k in ('selale', 'dere', 'kaya') if k in es}, es.get('yer'))
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ad = sys.argv[1]; n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 2048; t = time.time(); m = harita(ad); y = f'{CALISMA}/{ad}_h.npy' if n == 2048 else f'{CALISMA}/{ad}_h{n}.npy'
    if '--resim' in sys.argv or '--yerler' in sys.argv: H = np.load(y)
    else: a = Kiyi(ad, n).hepsi(); H = a.H; np.save(y, H); print('bitti', H.shape, H.min(), H.max(), round(time.time() - t, 1), 's')
    if n == 2048 and '--resim' not in sys.argv: yayinla(ad, m, H)
    if n == 2048: ciz(H, f'{CALISMA}/{ad}_plan.png', {k: dict(v, yon=math.radians(v.get('yon', 0))) for k, v in m.get('yerler', {}).items()}, m)
