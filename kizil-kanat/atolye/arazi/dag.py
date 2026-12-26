"""Karlı dağların yükseklik alanı ("Ak Geçit"): Glacier Milli Parkı'ndaki Iceberg Lake sirki (USGS 1 m) oyunun düzlemine oturur; geçit sekisi, boğaz, sırttaki gedik, manastır kayası, kamplar yontulur.
Kullanım: python dag.py karli [--n 2048|4096] [--yerler: hesaplama, eldeki yükseklikle yalnız veri/harita_<ad>.json] [--resim: yalnız plan] [--yasak: yapıların yerini kaya yasağına ekle]   Çıktı: CALISMA/<ad>_h.npy (n 2048) ya da <ad>_h4096.npy, <ad>_plan.png
Bütün zincir (ARAZI_CALISMA çalışma klasörü, uzun işler ../sira.sh ile):
  v/bin/python -I kaynak_karli.py AD; v/bin/python -I kaynak.py AD uzak      gerçek yükseklikler (rasterio'lu ortam, bkz. REHBER.md)
  dag.py AD; dag.py AD --n 4096      yükseklik, plan resmi, yerlerin yayını
  ag_karli.py AD parca [satır ...]; ag_karli.py AD birlestir; uzak_karli.py AD      çizim ağı (yalnız değişen satırlar yenilenebilir), uzak halka
  paket_karli.py AD alan; paket_karli.py AD ag; yerlestir_karli.py AD      oyunun dosyaları, kayalar
  node agac_dok.cjs AD; boya_karli.py AD; iz_karli.py AD      kar, buz, yollar      doku_karli.py yalnız dokunun kendisi değişince
  node sina.cjs AD; node sina_karli.cjs AD      denemeler
yukseklik.py'deki işler burada da geçerlidir (duz, yuksel, raf, dik, yatak, carpan, gunesli, dolgu); yeniler:
  taban   vadi dipleri suyun üstünde kalır (alçak dalgası yükselir, ayrıntı durur)      buzgol  gerçek gölün yatağı      masif  çokgen biçimli kaya sekisi: düz üst, dik yan
  bogaz   yol boyunca dik duvarlı kanyon      koni    çığ konisi: kulvarın dibinde yelpaze      eyer   sırtta gedik      kule  sivri kaya, buzul boynuzu"""
import sys, time
from yukseklik import *
from kiyi import cokgen_uz, yol_uz, ymax, ymin, egri
from scipy.ndimage import label, distance_transform_edt

class Dag(Alan):
    def __init__(s, ad, n=2048):
        s.m = harita(ad); s.ad = ad; s.n = n; c, s.d = izgara(n); s.X, s.Z = np.meshgrid(c, c); s.c = c; s.W = {}; s.H = s.oku()
    def dunya(s, X, Z):
        """oyun noktası -> UTM (doğu, kuzey); bukum: z boyunca yumuşak yana kayma"""
        y = s.m['yerlestir']; t = math.radians(y['yon']); f = (math.sin(t), math.cos(t)); r = (math.cos(t), -math.sin(t)); q = y['yatay']; kx, kz = y['capa_harita']; zz = np.arange(-2600, 2601, 10.); b = np.array(y.get('bukum', [[0, 0]]), float); w = gaussian_filter(np.interp(zz, b[:, 0], b[:, 1]), 14, mode='nearest'); w0 = float(np.interp(kz, zz, w))
        dx = X - np.interp(Z, zz, w).astype('f4') + w0 - kx; dz = Z - kz; return y['capa_dunya'][0] + (dx * r[0] - dz * f[0]) / q, y['capa_dunya'][1] + (dx * r[1] - dz * f[1]) / q
    def oku(s, X=None, Z=None, dikey=True):
        """yakında 1 m'lik, dışarıda 4 m'lik gerçek yükseklik"""
        X = s.X if X is None else X; Z = s.Z if Z is None else Z; y = s.m['yerlestir']; E, N = s.dunya(X, Z); H = None
        for p in ('dis', 'yakin'):
            k = s.m['parcalar'][p]; A = np.load(f'{CALISMA}/ham/{s.ad}_{p}.npy', mmap_mode='r'); S = k['adim']; x0, y0, x1, y1 = k['pencere']; h = map_coordinates(np.asarray(A), [(y1 - N) / S - .5, (E - x0) / S - .5], order=1, mode='nearest', prefilter=False).astype('f4')
            if H is None: H = h; continue
            ic = np.minimum(np.minimum(E - x0, x1 - E), np.minimum(N - y0, y1 - N)); w = smooth(5, 60, ic).astype('f4'); H = H * (1 - w) + h * w
        return (H - y['su']) * y['dikey'] if dikey else H
    # ---- yalnız gereken dikdörtgende çalış ----
    def kes(s, x0, z0, x1, z1):
        f = lambda v: int(np.clip(round((v + YARI) / s.d), 0, s.n)); dl = (slice(f(z0), f(z1)), slice(f(x0), f(x1))); a = Dag.__new__(Dag); a.__dict__.update(s.__dict__); a.X, a.Z, a.H = s.X[dl], s.Z[dl], s.H[dl]; a.W = {}; return a, dl
    def uygula(s, o):
        t = time.time(); r = None
        if 'cokgen' in o: P = np.array(o['cokgen'], float); p = o.get('etki', 200); r = (P[:, 0].min() - p, P[:, 1].min() - p, P[:, 0].max() + p, P[:, 1].max() + p)
        elif 'yol' in o: P = np.array(o['yol'], float); p = o.get('etki', 220); r = (P[:, 0].min() - p, P[:, 1].min() - p, P[:, 0].max() + p, P[:, 1].max() + p)
        elif o['tur'] in ('koni', 'kule'): p = o['boy'] * 1.5 + 60; r = (o['x'] - p, o['z'] - p, o['x'] + p, o['z'] + p)
        elif 'en' in o and o['tur'] in ('duz', 'yuksel', 'raf', 'dik', 'carpan', 'dolgu', 'eyer'): p = math.hypot(o['en'], o['boy']) * (.5 if o['tur'] in ('duz', 'yuksel', 'raf') else .85) + o.get('gecis', 40) * 3 + (o.get('yan', 0) + o.get('rampa', 0)) * 1.8 + o.get('oyna', 9) * 2 + 40; r = (o['x'] - p, o['z'] - p, o['x'] + p, o['z'] + p)
        if r: a, dl = s.kes(*r); getattr(a, 'is_' + o['tur'])(o); s.H[dl] = a.H.astype('f4')
        else: getattr(s, 'is_' + o['tur'])(o); s.H = s.H.astype('f4')
        print(f"  {o['tur']:9s} {o.get('ad', ''):12s} {time.time() - t:.1f} s", flush=True)
    # ---- işler ----
    def hedef(s, o, X=None, Z=None):
        """denetim noktalarından [x, z, y, yarıçap] yumuşak yüzey"""
        X = s.X if X is None else X; Z = s.Z if Z is None else Z; T = np.zeros(X.shape, 'f4'); W = np.full(X.shape, 1e-9, 'f4')
        for x, z, y, r in o['nokta']: w = np.exp(-np.minimum(((X - x) ** 2 + (Z - z) ** 2) / (2. * r * r), 60)).astype('f4') + 1e-6 / (1 + ((X - x) ** 2 + (Z - z) ** 2) / 1e6).astype('f4'); T += w * y; W += w
        return T / W
    def is_taban(s, o):
        """vadi dipleri en az 'nokta' yüzeyine çıkar: yalnız alçak dalga yükselir, gerçek ayrıntı üstünde durur"""
        k = max(1, int(round(8 / s.d))); n = s.n // k; h = s.H.reshape(n, k, n, k).mean((1, 3)); X, Z = s.X[::k, ::k], s.Z[::k, ::k]; b = o.get('boy', 60) / 8; L = gaussian_filter(h, b); F = s.hedef(o, X, Z); y = o.get('yumusak', 22.); D = y * np.logaddexp(0, (F - L) / y).astype('f4'); D = gaussian_filter(D, b * .7)
        if getattr(s, 'GOL', None) is not None: D = D * smooth(o.get('kiyi', [6, 130])[0], o.get('kiyi', [6, 130])[1], s.GOL)
        g = (np.arange(s.n) + .5) / k - .5; s.H = s.H + map_coordinates(D, np.meshgrid(g, g, indexing='ij'), order=1, mode='nearest').astype('f4')
    def is_buzgol(s, o):
        """gerçek gölün düz yüzeyi (merkeze bağlı parça) göl yatağına iner; 'kiyi' m içinde sığ. Başka hiçbir yer suyun altında kalmaz"""
        k = max(1, s.n // 2048); H = s.H[::k, ::k]; d1 = s.d * k; f = lambda v: int((v + YARI) / d1); L, n = label(np.abs(H - o.get('kot', .05)) < o.get('esik', .35)); q = L[f(o['z']), f(o['x'])]; su = L == q; su = gaussian_filter(su.astype('f4'), 1.2) > .5; s.GOL = (distance_transform_edt(~su) * d1)[int(4 / d1)::int(8 / d1), int(4 / d1)::int(8 / d1)].astype('f4'); d = distance_transform_edt(su).astype('f4') * d1; w = d; D = o.get('derin', 14.); z = -D * (1 - np.exp(-w * o.get('egim', .35) / D)) - .25
        print('    göl', int(su.sum() * d1 * d1), 'm2, orta', [float(np.average(v[::k, ::k], weights=su).round(1)) for v in (s.X, s.Z)])
        if k > 1: g = (np.arange(s.n) + .5) / k - .5; mg = np.meshgrid(g, g, indexing='ij'); z = map_coordinates(z, mg, order=1, mode='nearest'); su = map_coordinates(su.astype('f4'), mg, order=1, mode='nearest') > .5
        s.H = np.where(su, z, np.maximum(s.H, o.get('kara', .5))).astype('f4')
    def katmanla(s, h, ara=24., dik=.80, egik=(.035, -.02), w=1.):
        """yan yüzleri katmanlı kayaya çevirir: 'ara' metrede bir dik bant ve karın durduğu raf. Raflar aynı katman düzleminde kalır (egik: katmanların yatıklığı); bazıları silinir"""
        k0 = egik[0] * s.X + egik[1] * s.Z + 3.2 * s.oyna(120, 81) + 1.0 * s.oyna(31, 82); t = (h + k0) / ara; k = np.floor(t); f = t - k; sil = np.clip(.62 + 1.5 * fbm(s.X + 37. * k, s.Z - 21. * k, 95, 2, 83), 0, 1); en = .34 + .16 * np.sin(k * 2.4 + 1.)  # en: rafın payı
        g = np.where(f < en, f / en * (1 - dik), (1 - dik) + (f - en) / (1 - en) * dik); return h + (g - f) * ara * sil * w
    def kirik(s, k):
        """kenarın köşeli kırıkları (payandalar): düzlem yüzler, keskin sırtlar; k: genlik (m)"""
        if not k: return 0
        from yuzey_kiyi import yuz2_alan
        return -k * (yuz2_alan(s.X, s.Z, 58., 7, 1.3) + .12) - k * .38 * (yuz2_alan(s.X, s.Z, 21., 8, 1.3) + .15)
    def is_masif(s, o):
        """kaya sekisi: çokgenin içi 'nokta' [x, z, y, yarıçap] yüzeyinde (ya da 'y'), dışı 'yan' m içinde katman katman, basamaklı iner; dipte 'etek' payı kar yamacı. kes: içeride yükseği de indirir; doku: üstte kalan gerçek pürüz; oyna: kenarın girinti çıkıntısı (m); dalga: üst yüzeyin kabartısı"""
        D = cokgen_uz(s.X, s.Z, egri(o['cokgen'])) + o.get('oyna', 0) * (1.1 * s.oyna(118, 60) + .8 * s.oyna(46, 61) + .32 * s.oyna(19, 62) + .13 * s.oyna(8, 63)); D = D + s.kirik(o.get('kirik', 0)); T = s.hedef(o) if 'nokta' in o else np.full(D.shape, o['y'], 'f4'); T = T + o.get('dalga', 1.2) * (s.oyna(100, 64) + .5 * s.oyna(33, 65)); A = o.get('taban', 0); L = o.get('yan', 40); e = o.get('etek', .30)
        q = np.maximum(D, 0) / L; pr = np.where(q < 1, 1 - (1 - e) * np.clip(q, 0, 1) ** o.get('us', .9), e - np.maximum(q - 1, 0) * L * o.get('etek_egim', .62) / np.maximum(T - A, 1)); h = A + (T - A) * pr; kw = smooth(0, 5, D) * smooth(e * .6, e * 1.25, pr); h = s.katmanla(h, o.get('ara', 24.), w=kw) if o.get('kat', 1) else h
        ince = s.H - gaussian_filter(s.H, 9 / s.d); w = 1 - smooth(-o.get('kenar', 14), 4, D); u = ymax(s.H, np.maximum(h, -99), o.get('kaynas', 6)); ic = T + np.clip(ince, -4, 4) * o.get('doku', .5); keser = o.get('kes', 1.); s.H = np.where(s.H > T, u * (1 - w * keser) + ic * w * keser, u * (1 - w) + np.maximum(ic, u - 2) * w)
    def is_bogaz(s, o):
        """kanyon: yol [x, z, dip y, dipte yarı en, üstte yarı en]; duvar katman katman, dibinde kar etekleri. Yalnız oyar"""
        P = np.array(o['yol'], float); D, t = yol_uz(s.X, s.Z, P[:, :2]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; L /= L[-1]; y0, a, b = [np.interp(t, L, P[:, k]).astype('f4') for k in (2, 3, 4)]; n = o.get('oyna', 5) * (s.oyna(58, 71) + .55 * s.oyna(21, 72) + .22 * s.oyna(8, 73)); D = np.maximum(D + (n + s.kirik(o.get('kirik', 0))) * smooth(0, 1, D / a), 0); u = (D - a) / np.maximum(b - a, 1); boy = o.get('duvar', 60.)
        h = y0 + .3 * s.oyna(14, 74) + np.where(D < a, (.05 * D + .08 * D * D / a) * np.minimum(1, 25 / a), .13 * a * np.minimum(1, 25 / a) + boy * np.clip(u, 0, 9) ** o.get('us', .8)); h = s.katmanla(h, o.get('ara', 20.), w=smooth(4, 14, h - y0)); s.H = np.minimum(s.H, ymin(s.H, h, o.get('kaynas', 4)))
        if o.get('dolgu', 1): s.H = np.where(D < a * 1.3, np.maximum(s.H, h - .5 - 11 * smooth(a * .45, a * 1.15, D) - 30 * smooth(.56, .70, t)), s.H)   # dip, gerçek arazi daha çukursa da düz kalır; kenarı yatık iner
    def is_eyer(s, o):
        """sırtta gedik: sırta dik geçişin kotu 'y'; en: sırt boyunca genişlik, boy: iki yana etki. Sırtın kendi biçimi (bıçak, ayrıntı) küçülerek kalır"""
        u, v = s.yerel(o); q = np.abs(u + .12 * o['en'] * s.oyna(80, 75)) / (o['en'] / 2); w = np.exp(-np.maximum(q, 0) ** o.get('us', 2.2)) * (1 - smooth(.55, 1.15, np.abs(v) / (o['boy'] / 2))); k = o['y'] / o['kot']; s.H = np.where(s.H > 0, s.H * (1 + (k - 1) * w), s.H)
    def is_koni(s, o):
        """çığ konisi: tepe (x, z, y) kulvarın ağzında, 'yon'a doğru 'boy' m açılan yelpaze; egim tan. Yüzeyde loblar"""
        a = math.radians(o['yon']); dx, dz = s.X - o['x'], s.Z - o['z']; ile = dx * math.sin(a) - dz * math.cos(a); r = np.hypot(dx, dz) + 1e-3; th = np.arccos(np.clip(ile / r, -1, 1)); ac = math.radians(o.get('aci', 38)); e = o.get('egim', .52); lob = s.oyna(34, 76) * 2.2 + s.oyna(13, 77) * .8; h = o['y'] - r * e + .00025 * r * r * o.get('icbukey', 1) - np.maximum(th - ac * .55, 0) ** 1.5 * r * .9 + lob * smooth(10, 60, r); h = np.where(ile > -12, h, -99); s.H = ymax(s.H, np.where(r < o['boy'] * 1.4, h, -99), o.get('kaynas', 8))
    def is_kule(s, o):
        """sivri kaya (boynuz): x, z, tepe y, taban yarıçapı boy, kesit: kırık düzlemler"""
        from yuzey_kiyi import yuz2_alan
        dx, dz = s.X - o['x'], s.Z - o['z']; a = math.radians(o.get('yon', 0)); u, v = dx * math.cos(a) + dz * math.sin(a), -dx * math.sin(a) + dz * math.cos(a); kr = yuz2_alan(s.X, s.Z, o['boy'] * .33, o.get('tohum', 3), 1.4) + .15; r = (np.abs(u / o.get('uzun', 1.3)) ** 2.2 + np.abs(v) ** 2.2) ** (1 / 2.2) / o['boy'] + .16 * kr + .05 * s.oyna(20, 78); h = o['y'] * (1 - np.clip(r, 0, 2) ** o.get('us', .8) * o.get('k', 1.)) if 'dip' not in o else o['dip'] + (o['y'] - o['dip']) * (1 - np.clip(r, 0, 2) ** o.get('us', .8)); s.H = ymax(s.H, h, o.get('kaynas', 5))
    def is_yolset(s, o):
        """yamaca oturan yol: 'yol' [x, z, y] noktaları, 'en' tabla genişliği (m); üst yanı keser, alt yanı doldurur"""
        P = np.array(o['yol'], float); D, t = yol_uz(s.X, s.Z, P[:, :2]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; L /= L[-1]; y = np.interp(t, L, P[:, 2]).astype('f4'); a = o['en'] / 2; d = np.maximum(D + .8 * s.oyna(13, 79) - a, 0); s.H = np.where(D < a * 2 + 30, np.maximum(np.minimum(s.H, y + d * o.get('kes', 1.3)), y - d * o.get('dolgu', 1.05)), s.H)
    def hepsi(s):
        for o in s.m['isler']: s.uygula(o)
        return s
def tepe_cizgisi(H, k):
    """kornişin oturduğu sırt: merkez x, z; yon: çığın aktığı yön (derece); en: sırt boyunca uzunluk. Döner [[x, y, z] ...] tepe çizgisi ve [[x, y, z] ...] en dik inişin yolu"""
    a = math.radians(k['yon']); f = (math.sin(a), -math.cos(a)); r = (math.cos(a), math.sin(a)); o = []; v = np.arange(-k.get('ara', 46), k.get('ara', 46), 1.); son = 0.
    for u in np.linspace(-k['en'] / 2, k['en'] / 2, max(5, int(k['en'] / 11) | 1)): h = ornek(H, k['x'] + r[0] * u + f[0] * v, k['z'] + r[1] * u + f[1] * v) - .10 * np.abs(v - son); i = int(np.argmax(h)); son = float(v[i]); o.append([k['x'] + r[0] * u + f[0] * son, k['z'] + r[1] * u + f[1] * son])
    o = gaussian_filter(np.array(o), [1., 0]); y = ornek(H, o[:, 0], o[:, 1]); Hs = gaussian_filter(H, 5.); gz, gx = np.gradient(Hs, 2 * YARI / H.shape[0]); m = len(o) // 2; x, z = o[m] + np.array(f) * 14; iz = [[o[m][0], float(y[m]), o[m][1]]]; hx, hz = f
    for q in range(260):  # iniş: eğim yönü, biraz da ataletle
        g = -np.array([float(ornek(gx.astype('f4'), [x], [z])[0]), float(ornek(gz.astype('f4'), [x], [z])[0])]); e = np.hypot(*g)
        if e < .10 and q > 20: break
        hx, hz = hx * .72 + g[0] / (e + 1e-6) * .28, hz * .72 + g[1] / (e + 1e-6) * .28; n = math.hypot(hx, hz); hx, hz = hx / n, hz / n; x, z = x + hx * 6, z + hz * 6
        if q % 4 == 0: iz.append([x, float(ornek(H, [x], [z])[0]), z])
    R = lambda L: [[round(float(c), 1) for c in p] for p in L]; return R([[p[0], h, p[1]] for p, h in zip(o, y)]), R(iz)
def bayraklar(H, m, sayi=56):
    """rüzgârın kar savurduğu sırtlar: yüksek, sivri, rüzgâra dik uzanan tepe noktaları, en çok görünenler başta. [x, y, z, boy, en, güç]"""
    from yuzey_karli import tepe_haritasi, RUZGAR
    d = 4.; h = H.reshape(1024, 2, 1024, 2).max((1, 3)).astype('f4'); s = gaussian_filter(h, 1.); kab = s - gaussian_filter(h, 30 / d); gz, gx = np.gradient(gaussian_filter(h, 9 / d), d); c, _ = izgara(1024); X, Z = np.meshgrid(c, c); nx, nz = np.gradient(kab, d)[1], np.gradient(kab, d)[0]
    f = np.abs(np.gradient(gaussian_filter(h, 2.), d)[1] * RUZGAR[0] + np.gradient(gaussian_filter(h, 2.), d)[0] * RUZGAR[1]); W = np.clip(kab / 22, 0, 2) * smooth(300, 620, h) * smooth(2000, 1700, np.hypot(X, Z)) * (.5 + smooth(-.5, .4, fbm(X, Z, 160, 3, 91)))
    for x, z, r, k in m.get('bayrak_onem', []): W = W * (1 + (k - 1) * np.exp(-((X - x) ** 2 + (Z - z) ** 2) / (r * r)))
    from scipy.ndimage import maximum_filter
    tepe = (s >= maximum_filter(s, size=5) - .8); W = np.where(tepe, W, 0); r = np.random.default_rng(4); o = []
    while len(o) < sayi:
        q = int(W.argmax()); i, j = divmod(q, 1024); w = float(W[i, j])
        if w <= .02: break
        b = float(r.uniform(70, 150) * (.7 + .3 * min(w, 1.5))); o.append([round(float(c[j])), round(float(h[i, j]) - 1.5, 1), round(float(c[i])), round(b), round(b * float(r.uniform(.10, .17)), 1), round(.40 + .30 * min(w, 1.4), 2)]); W = W * smooth(30, 75, np.hypot(X - c[j], Z - c[i]))
    return o
def yayinla(ad, m, H):
    from yayin import yerler_yaz
    from ortak import CIKTI
    if m.get('kornis'):  # çığ kornişleri: yerler.kornis1.. merkez, oyun.kornis: tepe çizgisi ve akış yolu
        m['oyun'] = m.get('oyun', {}); m['oyun']['kornis'] = []
        for k in m['kornis']: c, iz = tepe_cizgisi(H, k); q = c[len(c) // 2]; m['yerler'][k['ad']] = dict(x=q[0], y=q[1], z=q[2], yon=k['yon']); m['oyun']['kornis'].append(dict(ad=k['ad'], yon=round(math.radians(k['yon']), 4), en=k['en'], altinda=k.get('altinda', ''), cizgi=c, yol=iz))
    if 'esik' in m['yerler']:  # sırttaki gediğin gerçek yeri: tepe çizgisinin en alçak noktası
        q = m['yerler']['esik']; zz = np.arange(q['z'] - 240, q['z'] + 240, 2.); en = min(((float(h.max()), x, float(zz[h.argmax()])) for x in np.arange(q['x'] - 140, q['x'] + 140, 4.) for h in [ornek(H, np.full(len(zz), x), zz)])); m['yerler']['esik'] = dict(q, x=en[1], z=en[2], y=round(en[0], 1))
    m['oyun']['bayrak'] = bayraklar(H, m)
    y = f'{CIKTI}/harita_{ad}.json'; es = json.load(open(y)) if os.path.exists(y) else {}; m2 = dict(m, yerler={a: ({**{k: v for k, v in q.items() if k not in ('en', 'boy', 'egik')}, 'genis': q['en'], 'derin': q['boy']} if q.get('egik') else {k: v for k, v in q.items() if k != 'cigne'}) for a, q in m['yerler'].items()}); return yerler_yaz(ad, m2, H, {k: es[k] for k in ('selale', 'dere', 'kaya') if k in es}, es.get('yer'))   # egik: yamaçtaki yer düz sayılmaz (dev)
def yasak_tazele(ad):
    """yapıların oturduğu yerlere serbest kaya konmasın: kale_<ad>.json 'acik' [x, z, r] listeleri haritalar/<ad>.json 'kaya_yasak'a geçer (yapi: 1 işaretliler yenilenir). Sonra: yerlestir.py AD kaya"""
    y = f'{BURASI}/haritalar/{ad}.json'; m = json.load(open(y)); K = json.load(open(f'{VERI}/kale_{ad}.json')); L = [q for q in m.get('kaya_yasak', []) if not q.get('yapi')] + [dict(nokta=[[q[0], q[1]], [round(q[0] + .1, 1), q[1]]], r=round(min(q[2] * .8, 16), 1), yapi=1) for k in K.values() if isinstance(k, dict) for q in k.get('acik', [])]; m['kaya_yasak'] = L; json.dump(m, open(y, 'w'), ensure_ascii=False, indent=0); print('kaya yasağı', len(L))
if __name__ == '__main__':
    if '--yasak' in sys.argv: yasak_tazele(sys.argv[1]); sys.exit()
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ad = sys.argv[1]; n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 2048; t = time.time(); m = harita(ad); y = f'{CALISMA}/{ad}_h.npy' if n == 2048 else f'{CALISMA}/{ad}_h{n}.npy'
    if '--resim' in sys.argv or '--yerler' in sys.argv: H = np.load(y)
    else: a = Dag(ad, n).hepsi(); H = a.H; np.save(y, H); print('bitti', H.shape, H.min(), H.max(), round(time.time() - t, 1), 's')
    if n == 2048 and '--resim' not in sys.argv and m.get('yerler'): yayinla(ad, m, H)
    if n == 2048 and '--plansiz' not in sys.argv: ciz(H, f'{CALISMA}/{ad}_plan.jpg', {k: dict(v, yon=math.radians(v.get('yon', 0))) for k, v in m.get('yerler', {}).items()}, m, boy=1300)
