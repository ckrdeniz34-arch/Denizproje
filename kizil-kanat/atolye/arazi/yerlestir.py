"""Kayaları ve şelaleleri haritaya koyar: gerçek ağın üstüne ışınla oturtulur. Kullanım: python yerlestir.py gol [kaya: yalnız kayalar, şelale yollarına dokunma | sil: eldeki yerleşimden kaya_yasak üstündekileri ve havada kalanları çıkar]
Girdi: CALISMA/<ad>_ag0.npz, <ad>_h.npy, veri/arazi_<ad>_katman.png, haritalar/<ad>.json ('kayalar', 'selaleler', 'dereler')   Çıktı: veri/arazi_<ad>_kaya.kkv; selale yolları veri/harita_<ad>.json içine (selale, dere)"""
import sys, time
from ortak import *
from bak3b import Isin
YUVAR, BLOK, LEVHA, IGNE, CIK = [0, 1, 2], [3, 4, 11], [5, 6], [7, 8], [9, 10]
VARSAYILAN = [  # ad, sayı, türler, boy (m, yarıçap) en az-en çok, üs (büyük = küçükler çok), koşul
    dict(ad='kiyi', sayi=2300, tur=YUVAR + BLOK + CIK, boy=[.38, 3.2], us=3.0, kot=[-1.6, 2.4], egim=[0, 34], gom=.34), dict(ad='suda', sayi=200, tur=YUVAR + BLOK, boy=[1.6, 5.5], us=1.8, kot=[-5, -.8], egim=[0, 60], gom=.12, tepe=[.2, 9]),
    dict(ad='moloz', sayi=2300, tur=BLOK + LEVHA + [0, 1], boy=[.6, 5.5], us=2.9, moloz=.22, gom=.30), dict(ad='dip', sayi=380, tur=BLOK + [2] + CIK, boy=[2.8, 8.5], us=1.9, moloz=.3, dip=1, gom=.34),
    dict(ad='cayir', sayi=1500, tur=YUVAR + LEVHA + CIK, boy=[.38, 4.2], us=3.1, egim=[0, 24], kot=[2.5, 420], gom=.38, kume=1), dict(ad='levha', sayi=760, tur=CIK + LEVHA + BLOK, boy=[1.2, 6], us=2.2, egim=[14, 40], kot=[3, 460], ciplak=1, gom=.45), dict(ad='igne', sayi=9, tur=IGNE, boy=[7, 12], us=1, kot=[-9, -2], egim=[0, 70], gom=.55, tepe=[3, 20])]
def don(n, yaw, r, egil):
    """yüzey yönüne kısmen eğilen dönüş (kuaterniyon x y z w)"""
    y = np.array([0, 1, 0.]); v = y * (1 - egil) + n * egil + r.normal(0, .10, 3); v /= np.linalg.norm(v); c = np.cross(y, v); q = np.append(c, 1 + v[1]); q /= np.linalg.norm(q); h = yaw / 2; a = np.array([0, math.sin(h), 0, math.cos(h)]); x1, y1, z1, w1 = q; x2, y2, z2, w2 = a; return np.array([w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2])
def yasakta(m, x, z, b):
    """iskele, kayık yolu gibi çizgilerin üstüne düşen kayalar (haritalar/<ad>.json 'kaya_yasak': [{nokta: [[x, z]...], r}])"""
    v = np.zeros(len(x), bool)
    for q in m.get('kaya_yasak', []):
        for (ax, az), (bx, bz) in zip(q['nokta'][:-1], q['nokta'][1:]): ex, ez = bx - ax, bz - az; s = np.clip(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez + 1e-9), 0, 1); v |= np.hypot(x - ax - ex * s, z - az - ez * s) < q['r'] + b
    return v
def havada(H, P, r, t, Q):
    """tabanı yerden belirgin yüksekte kalan kayalar (kemerin bacağına, basamağın ucuna düşenler): sekiz yönde taban noktası ile yer arasındaki boşluk"""
    K = kkv.oku(f'{VERI}/arazi_tas.kkv')['bilgi']['kutu']; lo, hi = np.array([q[0] for q in K])[t], np.array([q[1] for q in K])[t]; u, w = Q[:, :3], Q[:, 3:4]; g = np.full(len(r), -99.)
    for a in np.arange(8) * math.pi / 4:
        c, s = math.cos(a), math.sin(a); v = np.stack([c * np.where(c > 0, hi[:, 0], -lo[:, 0]) * .62, lo[:, 1] * .72, s * np.where(s > 0, hi[:, 2], -lo[:, 2]) * .62], 1) * r[:, None]; p = P + v + 2 * np.cross(u, np.cross(u, v) + w * v); g = np.maximum(g, p[:, 1] - np.maximum(ornek(H, p[:, 0], p[:, 2]), -9))
    return (g > .6) & (g > .30 * r) & (P[:, 1] > .5)
def sil(ad, m):
    """elde olan yerleşimden yalnız yasaktakileri ve havada kalanları çıkar (öteki kayalar yerinden oynamaz)"""
    k = kkv.oku(girdi(f'arazi_{ad}_kaya.kkv')); P = k['p'].reshape(-1, 3); q = k['q'].reshape(-1, 4) / 127.; v = ~(yasakta(m, P[:, 0] / 15, P[:, 2] / 15, k['b'] / 1000) | havada(np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'), P / np.array([15, 32, 15.]), k['b'] / 1000, k['t'], q / np.linalg.norm(q, axis=1)[:, None])); no = np.repeat(np.arange(256), np.diff(k['bas'].astype(int)))[v]; kkv.yaz(f'{CIKTI}/arazi_{ad}_kaya.kkv', dict(k['bilgi'], sayi=int(v.sum())), t=k['t'][v], p=P[v], b=k['b'][v], q=k['q'].reshape(-1, 4)[v], ton=k['ton'][v], bas=np.searchsorted(no, np.arange(257)).astype('u2')); print('silinen', int((~v).sum()), 'kalan', int(v.sum()))
def kayalar(ad, m, I, H):
    from PIL import Image
    K = np.asarray(Image.open(girdi(f'arazi_{ad}_katman.png'))).astype('f4') / 255; T = kkv.oku(f'{VERI}/arazi_tas.kkv')['bilgi']; r = np.random.default_rng(m.get('kaya_tohum', 77)); gz, gx = np.gradient(gaussian_filter(H, 1.5), 2.); E = np.degrees(np.arctan(np.hypot(gx, gz))); D = gaussian_filter((E > 52).astype('f4'), 10); c, _ = izgara(2048); X, Z = np.meshgrid(c, c); GOL = gaussian_filter((H < 0).astype('f4'), 90); kume = fbm(X, Z, 60, 4, 91); kum2 = fbm(X, Z, 23, 3, 92); yer = np.ones(H.shape, bool)
    for a, y in m['yerler'].items():
        if not y.get('en') or a in ('kemer',): continue
        t = math.radians(y.get('yon', 0)); dx, dz = X - y['x'], Z - y['z']; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); yer &= ~((np.abs(U) < y['en'] / 2 + 5) & (np.abs(V) < y['boy'] / 2 + 5)); yer &= ~((np.abs(U) < 16) & (V > 0) & (V < y['boy'] / 2 + y.get('yol', 60)))
    for s in m.get('selaleler', {}).values(): yer &= np.hypot(X - s['x'], Z - s['z']) > 26
    yer &= np.hypot(X, Z) < 2300; o = []
    for k in m.get('kayalar', VARSAYILAN):
        w = yer.astype('f4') * (.25 + GOL * 1.6); a, b = k.get('kot', [-99, 9999]); w *= (H > a) & (H < b); a, b = k.get('egim', [0, 90]); w *= (E >= a) & (E < b); M = K[..., 2].repeat(2, 0).repeat(2, 1); 
        if 'moloz' in k: w *= smooth(k['moloz'], k['moloz'] + .3, M)
        if k.get('dip'): w *= smooth(.12, .4, D)
        if k.get('ciplak'): w *= 1 - np.clip(K[..., :2].sum(-1), 0, 1).repeat(2, 0).repeat(2, 1)
        w *= smooth(-.35, .4, kume + .5 * kum2) ** (2 if k.get('kume') else 1); p = w.ravel().astype('f8'); 
        if p.sum() <= 0: continue
        s = r.choice(p.size, k['sayi'], p=p / p.sum(), replace=False if (p > 0).sum() > k['sayi'] else True); a, b = k['boy']
        for q in s:
            x, z = c[q % 2048] + r.uniform(-1, 1), c[q // 2048] + r.uniform(-1, 1); b0 = a * (b / a) ** (r.random() ** k['us']); o.append((x, z, b0, int(r.choice(k['tur'])), k))
    x = np.array([q[0] for q in o]); z = np.array([q[1] for q in o]); P = np.stack([x, np.full_like(x, 1500), z], 1); s = I.tam(P, np.tile([0, -1., 0], (len(x), 1))); yk = 1500 - s['tfar']; hh = ornek(H, x, z); cik = []; F, V = I.F, I.P; tri = V[F[s['primID']]]; nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
    for i, (xx, zz, b0, t, k) in enumerate(o):
        if s['primID'][i] < 0 or abs(yk[i] - hh[i]) > 14: continue
        kt = T['kutu'][t]; top, dip = kt[1][1] * b0, -kt[0][1] * b0; gm = max(k['gom'], .46) if t in CIK else k['gom']; y = yk[i] + dip - gm * (top + dip); tp = y + top  # çıkıntıların altı açıktır: derine otururlar
        if 'tepe' in k and not (k['tepe'][0] < tp < k['tepe'][1]): continue
        q = don(nn[i], r.uniform(0, 6.283), r, 0 if t in IGNE else .75); q = q if q[3] >= 0 else -q; cik.append([t, xx, y, zz, b0, *q, r.random()])
    A = np.array(cik); A = A[~(yasakta(m, A[:, 1], A[:, 3], A[:, 4]) | havada(H, A[:, 1:4], A[:, 4], A[:, 0].astype(int), A[:, 5:9]))]; ti = ((A[:, 3] + YARI) // 256).clip(0, 15); tj = ((A[:, 1] + YARI) // 256).clip(0, 15); A = A[np.lexsort((-A[:, 4], tj, ti))]; no = (((A[:, 3] + YARI) // 256).clip(0, 15) * 16 + ((A[:, 1] + YARI) // 256).clip(0, 15)).astype(int); bas = np.searchsorted(no, np.arange(257))
    kkv.yaz(f'{CIKTI}/arazi_{ad}_kaya.kkv', dict(sayi=len(A)), t=A[:, 0].astype('u1'), p=np.stack([A[:, 1] * 15, A[:, 2] * 32, A[:, 3] * 15], 1).round().astype('i2'), b=(A[:, 4] * 1000).round().astype('u2'), q=(A[:, 5:9] * 127).round().astype('i1'), ton=(A[:, 9] * 255).astype('u1'), bas=bas.astype('u2')); print('kaya', len(A), 'büyük', (A[:, 4] > 2.5).sum(), {k['ad']: sum(1 for q in o if q[4]['ad'] == k['ad']) for k in m.get('kayalar', VARSAYILAN)}); return A
def yol_bul(H, I, x, z, yon, en, ust_uz=50, hiz=3.4, kilavuz=None):
    """şelale: dudaktan serbest düşüş (yatay hız 3 m/s), değdiği yerden göle kadar en dik iniş. Döner [[x, y, z, yarı en, hız, hal]] hal: 0 üst akıntı 1 serbest düşüş 2 kaya üstünde köpük"""
    f = np.array([math.sin(yon), -math.cos(yon)]); gh = lambda a, b: float(1500 - I.tam(np.array([[a, 1500., b]]), np.array([[0, -1., 0]]))['tfar'][0]); o = []; sm = gaussian_filter(H, 2.); d = 4096 / len(H)
    def iniş(p, adim, n, dur, hal, w0, w1):
        q = p.copy(); e = f.copy(); s = []; kl = [np.array(v, float) for v in (kilavuz or [])]
        for i in range(n):
            if kl:  # elle verilen dere yatağını izle
                v = kl[0] - q; u = np.linalg.norm(v)
                if u < adim * 1.5: kl.pop(0)
                if not kl: break
                v = kl[0] - q; e = e * .6 + v / (np.linalg.norm(v) + 1e-6) * .4; e /= np.linalg.norm(e); q = q + e * adim; s.append([q[0], gh(*q) + .3, q[1], w0 + (w1 - w0) * min(i / 25, 1), 5 if i > 10 else 7, 2])
                if s[-1][1] < dur: break
                continue
            j, k = int((q[0] + YARI) / d - .5), int((q[1] + YARI) / d - .5); g = np.array([sm[k, j - 1] - sm[k, j + 1], sm[k - 1, j] - sm[k + 1, j]]); g /= np.linalg.norm(g) + 1e-6; e = e * .72 + g * .28; e /= np.linalg.norm(e) + 1e-6; q = q + e * adim; y = gh(*q); s.append([q[0], y + .35, q[1], w0 + (w1 - w0) * min(i / 25, 1), 7, hal])
            if y < dur: break
        return s
    # dudağı bul: yön boyunca en büyük düşüşün hemen üstü
    sr = np.arange(-50, 26, 1.); q = np.stack([x + f[0] * sr, np.full(len(sr), 1500.), z + f[1] * sr], 1); hs = 1500 - I.tam(q, np.tile([0, -1., 0], (len(sr), 1)))['tfar']; du = hs[:-7] - hs[7:]; k = int(np.argmax(du)); 
    while k < len(sr) - 8 and hs[k] - hs[k + 1] < 2.2: k += 1
    p = np.array([x, z], float) + f * sr[k]; y0 = gh(*p)
    for s in np.arange(ust_uz, 0, -4): a = p - f * s; o.append([a[0], gh(*a) + .3, a[1], en * .55, 2.5, 0])
    o.append([p[0], y0 + .3, p[1], en * .55, 3, 0]); t = 0.; q = p.copy(); 
    while True:
        t += .22; q = p + f * (hiz * t); y = y0 + .3 - 4.9 * t * t; g = gh(*q)
        if y <= g + .4: break
        o.append([q[0], y, q[1], en * (.55 + .5 * min(t / 5, 1)), 9.8 * t, 1])
        if t > 12: break
    o.append([q[0], g + .5, q[1], en * 1.05, 9.8 * t, 1]); o += iniş(q, 4., 90, .3, 2, en * .95, en * .6); return [[round(float(v), 2) for v in s] for s in o]
if __name__ == '__main__':
    ad = sys.argv[1]; m = harita(ad); t0 = time.time()
    if 'sil' in sys.argv[2:]: sil(ad, m); sys.exit()
    Z = np.load(f'{CALISMA}/{ad}_ag0.npz'); I = Isin(Z['P'].astype('f8'), Z['F']); H = np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'); kayalar(ad, m, I, H)
    if 'kaya' in sys.argv[2:]: print(round(time.time() - t0, 1), 's'); sys.exit()  # yalnız kayalar
    j = json.load(open(girdi(f'harita_{ad}.json'))); j['selale'] = []
    for a, s in m.get('selaleler', {}).items():
        y = yol_bul(H, I, s['x'], s['z'], math.radians(s['yon']), s.get('en', 8), hiz=s.get('hiz', 3.4), kilavuz=s.get('kilavuz')); bs = next(i for i, q in enumerate(y) if q[5] != 0); dip = y[-1][:3]
        for i in range(bs + 1, len(y) - 3):  # dip: suyun yatıklaştığı ilk yer
            k = min(i + 3, len(y) - 1); yt = sum(math.hypot(y[q + 1][0] - y[q][0], y[q + 1][2] - y[q][2]) for q in range(i, k))
            if y[i][5] == 2 and (y[i][1] - y[k][1]) < .75 * yt and y[bs][1] - y[i][1] > 25: dip = y[i][:3]; break
        j['selale'].append(dict(ad=a, yol=y, guc=s.get('guc', 1), dip=dip)); du = [q for q in y if q[5] == 1]; al = [q for q in y if q[5] == 2]; dd = [q for q in y if q[5] != 0][0]; j['yer'][a] = dict(x=dd[0], z=dd[2], y=round(y[0][1], 1), yon=round(math.radians(s['yon']), 5), ust=du[0][1] if du else y[0][1], alt=dip[1], dip=dip, son=y[-1][:3]); print(a, 'düşüş', j['yer'][a]['ust'], '->', j['yer'][a]['alt'], 'nokta', len(y), 'son', y[-1][:3])
    json.dump(j, open(f'{CIKTI}/harita_{ad}.json', 'w'), ensure_ascii=False); print(round(time.time() - t0, 1), 's')
