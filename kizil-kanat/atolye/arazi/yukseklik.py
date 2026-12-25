"""Haritanın yükseklik alanı: gerçek araziyi yerleştirir, sonra haritalar/<ad>.json 'isler' listesini sırayla uygular.
Kullanım: python yukseklik.py gol [--n 2048]   Çıktı: CALISMA/<ad>_h.npy (float32, n x n)
İş türleri (hepsi yumuşak geçişli, kenarları gürültüyle bozulur, gerçek ayrıntı geri eklenir): bkz. REHBER.md"""
import sys, time
from ortak import *
from scipy.ndimage import distance_transform_edt

class Alan:
    def __init__(s, ad, n=2048):
        s.m = harita(ad); s.ad = ad; s.n = n; c, s.d = izgara(n); s.X, s.Z = np.meshgrid(c, c); s.c = c; s.yer = {}
        s.H = s.oku(); s.W = {}
    # kaynak piksellerinden harita düzlemine
    def oku(s, X=None, Z=None, dikey=True):
        y = s.m['yerlestir']; A = np.load(f'{CALISMA}/ham/{s.ad}_kaynak.npy', mmap_mode='r'); k = s.m['kaynak']; X = s.X if X is None else X; Z = s.Z if Z is None else Z
        t = math.radians(y['yon']); f = (math.sin(t), math.cos(t)); r = (math.cos(t), -math.sin(t)); q = y['yatay']; kx, kz = y['capa_harita']; E0 = y['capa_dunya'][0] - (kx * r[0] - kz * f[0]) / q; N0 = y['capa_dunya'][1] - (kx * r[1] - kz * f[1]) / q
        zz = np.arange(-2600, 2601, 10.); b = np.array(y.get('bukum', [[0, 0]]), float); w = gaussian_filter(np.interp(zz, b[:, 0], b[:, 1]), 14, mode='nearest'); X2 = X - np.interp(Z, zz, w).astype('f4')
        E = E0 + (X2 * r[0] - Z * f[0]) / q; N = N0 + (X2 * r[1] - Z * f[1]) / q; S = k['adim']; x0, _, _, y1 = k['pencere']
        H = map_coordinates(np.nan_to_num(np.asarray(A), nan=float(np.nanmin(A))), [(y1 - N) / S - .5, (E - x0) / S - .5], order=1, mode='nearest', prefilter=False).astype('f4')
        return (H - y['su']) * y['dikey'] if dikey else H
    def yerel(s, o):
        """nesnenin kendi düzlemi: u sağa, v öne (yön: kuzeyden saat yönünde derece)"""
        a = math.radians(o.get('yon', 0)); dx, dz = s.X - o['x'], s.Z - o['z']; return dx * math.cos(a) + dz * math.sin(a), dx * math.sin(a) - dz * math.cos(a)
    def kutu(s, o, pay=0):
        u, v = s.yerel(o); r = o.get('kose', 12); a = np.abs(u) - o['en'] / 2 - pay + r; b = np.abs(v) - o['boy'] / 2 - pay + r; return np.hypot(np.maximum(a, 0), np.maximum(b, 0)) + np.minimum(np.maximum(a, b), 0) - r, u, v
    def oyna(s, boy=60, tohum=3, kat=3): 
        k = (boy, tohum, kat)
        if k not in s.W: s.W[k] = fbm(s.X, s.Z, boy, kat, tohum)
        return s.W[k]
    # ---- işler ----
    def is_gol(s, o):
        """su kotuna yapışık düz göl yüzeyini göl tabanına çevir: kıyı eğimi suyun altında sürer"""
        H = s.H; su = np.abs(H) < o.get('esik', .8); d = distance_transform_edt(su) * s.d; g = gaussian_filter(np.where(su, 0, H), 10 / s.d); w = gaussian_filter((~su).astype('f4'), 10 / s.d); e = np.clip(np.hypot(*np.gradient(gaussian_filter(np.maximum(H, 0), 8 / s.d), s.d)), .06, 1.6)
        _, (iy, ix) = distance_transform_edt(su, return_indices=True); eg = gaussian_filter(e[iy, ix], 14 / s.d); D = o.get('derin', 34); z = D * (1 - np.exp(-eg * o.get('egim', .8) * d / D)); s.H = np.where(su & (d > 0), -z + np.minimum(s.oyna(38, 21) * z * .16, z * .5), H)
    def is_carpan(s, o):
        """yüksekliği yumuşak bir elips içinde k ile çarp (tepeyi alçalt/yükselt, ayrıntı ve biçim kalır)"""
        u, v = s.yerel(o); q = np.hypot(u / (o['en'] / 2), v / (o['boy'] / 2)); w = np.exp(-(q ** o.get('us', 2.4)) * .9); s.H = np.where(s.H > 0, s.H * (1 + (o['k'] - 1) * w), s.H)
    def is_gunesli(s, o):
        """hedef noktalar güneş görsün: güneş yönündeki tepeleri çarpanla alçalt. hedef: [x, z, y, yarıçap] listesi, pay: derece"""
        g = kkv.oku(f"{VERI}/{s.m['gok']}.kkv")['bilgi']['gunYon']; L = math.hypot(g[0], g[2]); ux, uz = g[0] / L, g[2] / L; aci = math.radians(math.degrees(math.atan2(g[1], L)) - o.get('pay', 1.6)); tg = math.tan(aci); A = np.full(s.H.shape, 1e4, 'f4')
        for x, z, y, r in o['hedef']:
            dx, dz = s.X - x, s.Z - z; t = dx * ux + dz * uz; q = np.abs(dx * uz - dz * ux); ac = np.maximum(q - r, 0); lim = np.maximum(y + np.maximum(t - r * .3, 0) * tg, y) + (ac * o.get('kenar', 1.1)) ** 1.0; lim = np.where(t > r * .4, lim, 1e4); A = np.minimum(A, lim)
        H = s.H; tepe = np.maximum(gaussian_filter(np.maximum(H, 0), 45 / s.d), 1); k = np.clip(A / np.maximum(tepe * o.get('sik', 1.12), 1), o.get('enaz', .12), 1); k = gaussian_filter(k, o.get('yumusak', 70) / s.d); s.H = np.where(H > 0, H * k, H)
    def is_dik(s, o):
        """yamacı kaya duvarına çevir: elips içinde yüksekliği basamak eğrisinden geçir (alt..ust arası dikleşir)"""
        u, v = s.yerel(o); q = np.hypot(u / (o['en'] / 2), v / (o['boy'] / 2)) + s.oyna(90, 5) * .22; w = 1 - smooth(.62, 1.05, q); a, b = o['alt'], o['ust']; n = s.oyna(70, 9) * (b - a) * .10; t = np.clip((s.H - a - n) / (b - a), 0, 1); k = o.get('k', 2.6); f = np.where(t < .5, .5 * (2 * t) ** k, 1 - .5 * (2 - 2 * t) ** k); ic = (s.H > a + n) & (s.H < b + n); y = a + n + f * (b - a); s.H = np.where(ic, s.H + (y - s.H) * w, s.H)
    def is_duz(s, o):
        """düzlük: en x boy kutusu y yüksekliğinde; dışa 'gecis' metrede gerçek yamaca karışır. rampa: önde suya inen eğim (metre), egimli: öne doğru toplam alçalma"""
        d, u, v = s.kutu(o); H = s.H; y = o['y'] + o.get('egimli', 0) * (-v / o['boy']); B = o.get('gecis', 40); n = s.oyna(46, 11) * o.get('oyna', 9) + s.oyna(150, 12) * o.get('oyna', 9) * .8
        fark = np.abs(H - y); B = np.maximum(B, fark * o.get('egim', .9)); w = 1 - smooth(0, 1, np.maximum(d + n * smooth(0, o.get('oyna_bas', 14), d), 0) / B); ince = H - gaussian_filter(H, 9 / s.d); ic = 1 - smooth(-2, 10, d)
        s.H = H * (1 - w) + (y + s.oyna(24, 14, 2) * o.get('dalga', .12) + np.clip(ince, -4, 4) * (1 - ic) * .9) * w
    def is_yuksel(s, o):
        """kaya burnu / ada: en x boy kutusu 'y'ye kadar yükselir (yalnız yükseltir); yan duvarlar 'yan' metrede iner, önde 'rampa' metrelik yumuşak eğim. doku: başka yerden alınan gerçek kaya ayrıntısı [x, z]"""
        d, u, v = s.kutu(o); y = o['y']; n = s.oyna(52, 31) * o.get('oyna', 10) + s.oyna(17, 32) * o.get('oyna', 10) * .35; on = smooth(-.2, .75, v / np.maximum(np.hypot(u * o.get('yelpaze', .8), v), 1)); L = o.get('yan', 26) * (1 - on) + o.get('rampa', 26) * on; q = np.maximum(d + n * smooth(2, 26, d), 0) / L
        taban = o.get('taban', -20); dik = o.get('us', 1.6); yan = y - (y - taban) * smooth(0, 1, q) ** (1 / dik); ramp = y - (y - taban) * np.clip(q, 0, 1.4) * (y / (y - taban)); h = yan * (1 - on) + np.maximum(ramp, taban) * on
        if 'doku' in o:
            kx, kz = o['doku']; T = s.oku(s.X - o['x'] + kx, s.Z - o['z'] + kz); T = T - gaussian_filter(T, o.get('doku_boy', 22) / s.d); h = h + np.clip(T * o.get('doku_k', 1), -5, 5) * smooth(0, 12, d) * (1 - smooth(.9, 1.5, q))
        w = o.get('kaynas', 5); a, b = s.H, h; m = np.clip(.5 + .5 * (b - a) / w, 0, 1) * (1 - smooth(1.15, 1.75, q)); s.H = a * (1 - m) + b * m + w * m * (1 - m)
    def is_raf(s, o):
        """kaya duvarında raf: kutuyu y'ye indirir; arkasındaki duvar dik kalır, önü uçurum"""
        d, u, v = s.kutu(o); y = o['y']; B = o.get('gecis', 7); n = s.oyna(19, 41) * 3; yuk = s.H > y; w = 1 - smooth(0, B, d + n * smooth(0, 5, d)); w2 = 1 - smooth(0, o.get('on', 16), d + n * smooth(0, 8, d)); s.H = np.where(yuk, s.H * (1 - w) + y * w, s.H * (1 - w2) + np.maximum(y - np.maximum(d, 0) * .35, s.H) * w2)
    def is_yatak(s, o):
        """dere yatağı: yol noktaları boyunca oyuk [x, z, derinlik, yarı genişlik]"""
        p = np.array(o['yol'], float); D = np.full(s.H.shape, 1e9, 'f4'); dr = np.zeros_like(D); gn = np.ones_like(D)
        for a, b in zip(p[:-1], p[1:]):
            ex, ez = b[0] - a[0], b[1] - a[1]; L2 = ex * ex + ez * ez; t = np.clip(((s.X - a[0]) * ex + (s.Z - a[1]) * ez) / L2, 0, 1); q = np.hypot(s.X - a[0] - ex * t, s.Z - a[1] - ez * t); m = q < D; D = np.where(m, q, D); dr = np.where(m, a[2] + (b[2] - a[2]) * t, dr); gn = np.where(m, a[3] + (b[3] - a[3]) * t, gn)
        s.H = s.H - dr * np.exp(-(np.maximum(D + s.oyna(23, 51) * 3, 0) / gn) ** 2)
    def is_dolgu(s, o):
        """dar yarıkları doldur: elips içinde morfolojik kapama ('genis' metreden dar çukurlar kaybolur)"""
        from scipy.ndimage import grey_closing
        u, v = s.yerel(o); w = 1 - smooth(.7, 1, np.hypot(u / (o['en'] / 2), v / (o['boy'] / 2))); k = int(o['genis'] / s.d) | 1; g = gaussian_filter(grey_closing(s.H, size=(k, k)), 6 / s.d); s.H = s.H + np.maximum(g - s.H, 0) * w
    def is_dizi(s, o):
        for q in o['isler']: s.uygula(q)
    def uygula(s, o):
        t = time.time(); getattr(s, 'is_' + o['tur'])(o); s.H = s.H.astype('f4'); print(f"  {o['tur']:9s} {o.get('ad', ''):10s} {time.time() - t:.1f} s", flush=True)
    def hepsi(s):
        for o in s.m['isler']: s.uygula(o)
        return s

def ciz(H, ad, yerler=None, m=None, boy=1536, kare=None):
    """plan resmi: gölge, eş yükselti (50/100 m), sayılar, yer adları. kare: [x0, z0, x1, z1] yakın plan"""
    from PIL import Image, ImageDraw
    x0, z0, x1, z1 = kare or (-YARI, -YARI, YARI, YARI); n = 1024; cx = x0 + (np.arange(n) + .5) * (x1 - x0) / n; cz = z0 + (np.arange(n) + .5) * (z1 - z0) / n; X, Z = np.meshgrid(cx, cz); h = ornek(H, X, Z).astype('f4'); d = (x1 - x0) / n; g = .5 * tepe_golge(h, d, 24, 35) + .5 * tepe_golge(h, d, 300, 45); su = h <= 0
    gz = 1.
    if m:
        k = H[::2, ::2].copy() if H.shape[0] > 1024 else H; S, _ = gunes_golge(np.maximum(k, 0).astype('f4'), 2 * YARI / k.shape[0], *kkv.oku(f"{VERI}/{m['gok']}.kkv")['bilgi']['gunYon']); gz = smooth(-4, 4, np.maximum(h, 0) - ornek(np.maximum(S, -99), X, Z))
    im = np.stack([g * .8 + .15] * 3, -1) * (.45 + .55 * np.asarray(gz)[..., None]) * [1, .93, .85]; im[su] = (np.array([.35, .55, .8]) * (.4 + .6 * np.broadcast_to(gz, su.shape)[su][:, None]) * np.clip(1 + h[su] / 60, .5, 1)[:, None])
    for a, k in (((5, [.4, .4, .3]), (25, [.9, .6, .2])) if kare else ((50, [.9, .6, .2]), (100, [1, .3, .2]))):
        q = np.floor(h / a); e = (q != np.roll(q, 1, 0)) | (q != np.roll(q, 1, 1)); e &= h > 1; im[e] = im[e] * .5 + np.array(k) * .5
    I = Image.fromarray((np.clip(im, 0, 1) * 255).astype('u1')).resize((boy, boy)); D = ImageDraw.Draw(I); q = boy / (x1 - x0); ad1 = 500 if not kare else 100 if x1 - x0 > 500 else 50
    for i in range(int(math.ceil(x0 / ad1)), int(x1 // ad1) + 1): D.line([((i * ad1 - x0) * q, 0), ((i * ad1 - x0) * q, boy)], fill=(70, 70, 110)); D.text(((i * ad1 - x0) * q + 2, 2), str(i * ad1), fill=(0, 255, 255))
    for i in range(int(math.ceil(z0 / ad1)), int(z1 // ad1) + 1): D.line([(0, (i * ad1 - z0) * q), (boy, (i * ad1 - z0) * q)], fill=(70, 70, 110)); D.text((2, (i * ad1 - z0) * q + 2), str(i * ad1), fill=(0, 255, 255))
    st = (x1 - x0) / 20
    for i in range(20):
        for j in range(20):
            x, z = x0 + (i + .5) * st, z0 + (j + .5) * st; v = float(ornek(H, [x], [z])[0]); D.text(((x - x0) * q - 8, (z - z0) * q - 5), '%d' % v, fill=(255, 255, 120) if v > 0 else (150, 200, 255))
    for a, o in (yerler or {}).items():
        x, z = (o['x'] - x0) * q, (o['z'] - z0) * q; D.ellipse([x - 4, z - 4, x + 4, z + 4], outline=(255, 0, 0)); D.text((x + 6, z - 5), a, fill=(255, 40, 0))
        if o.get('en'):
            t = o.get('yon', 0); f, r = (math.sin(t), -math.cos(t)), (math.cos(t), math.sin(t)); p = [(x + q * (a1 * r[0] * o['en'] / 2 + b1 * f[0] * o['boy'] / 2), z + q * (a1 * r[1] * o['en'] / 2 + b1 * f[1] * o['boy'] / 2)) for a1, b1 in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; D.line(p, fill=(255, 0, 0)); D.line([p[2], p[3]], fill=(0, 255, 0), width=2)
    I.save(ad)

if __name__ == '__main__':
    ad = sys.argv[1]; n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 2048; t = time.time(); a = Alan(ad, n).hepsi(); np.save(f'{CALISMA}/{ad}_h.npy' if n == 2048 else f'{CALISMA}/{ad}_h{n}.npy', a.H); print('bitti', a.H.shape, a.H.min(), a.H.max(), round(time.time() - t, 1), 's')
    ciz(a.H, f'{CALISMA}/{ad}_plan.png', {k: dict(v, yon=math.radians(v.get('yon', 0))) for k, v in a.m.get('yerler', {}).items()}, a.m)
