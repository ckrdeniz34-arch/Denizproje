"""Karlı haritanın paketlenmesi: paket.py'nin yolu; farkları: su izi yerine buz payı (donmuş şelale) pişer, ağaç haritası dağ ormanına göre kurulur, yerler dag.py'den yayınlanır.
Kullanım: python paket_karli.py karli [alan|ag]   Girdi: CALISMA/<ad>_ag{0,1,2}.npz, <ad>_h.npy   Çıktı: arazi_<ad>.kkv, arazi_<ad>_ag.kkv, harita_<ad>.json"""
import sys, time, gzip
from ortak import *
from paket import _bol, _sirala, _filigran, sekiz, pisir, morton, OY, OX

def orman_karli(m, H, yerler, n=512):
    """ağaç sıklığı 0-1 (8 m): vadide göknar ormanı, yukarı doğru seyrekleşir, ağaç sınırında bodur kümeler; çığ yolları, koniler ve göl kıyısının düzlüğü açık"""
    from kiyi import yol_uz
    c, d = izgara(n); X, Z = np.meshgrid(c, c); k = H.shape[0] // n; h = H.reshape(n, k, n, k).mean((1, 3)).astype('f4'); hs = gaussian_filter(H, 6 / (2 * YARI / H.shape[0])); gz, gx = np.gradient(hs, 2 * YARI / H.shape[0]); e = np.degrees(np.arctan(np.hypot(gx, gz))).reshape(n, k, n, k).mean((1, 3)).astype('f4')
    o = m.get('orman', {}); a, b = o.get('egim', [30, 41]); u = o.get('ust_kot', 170); s = o.get('tohum', 11); F = lambda boy, q=4, t=0: fbm(X, Z, boy, q, s + t); A = akis(gaussian_filter(h, 1)); nem = np.clip(np.log2(A + 1) / 9, 0, 1); cuk = np.clip((gaussian_filter(h, 7) - h) / 14 + .5, 0, 1)
    ust = u + 55 * F(420, 3, 1) + 26 * F(90, 3, 2) + 40 * (.5 - cuk); w = (1 - smooth(a, b, e + 4 * F(50, 3, 3))) * smooth(1.2, 4, h) * (1 - smooth(ust * .55, ust, h)); kume = smooth(-.25, .22, F(150) + .35 * F(46, 3, 5) + (nem - .4) * .5); w = w * (.05 + .95 * kume)
    bodur = (1 - smooth(a + 4, b + 6, e)) * smooth(ust * 1.45, ust * .8, h) * smooth(ust * .5, ust * .8, h) * smooth(.12, .40, F(38, 3, 6) + .3 * F(16, 2, 7)); w = np.maximum(w, .35 * bodur)
    duzluk = gaussian_filter(1 - smooth(a, b, e), 1.7); w = w * smooth(.38, .74, duzluk)   # dar raflara ağaç dizilmez
    for q in o.get('sus', []): g = np.exp(-(((X - q[0]) ** 2 + (Z - q[1]) ** 2) / q[2] ** 2) ** 2); w = w * (1 - g) + np.clip(w * q[3], 0, 1) * g   # elle: [x, z, yarıçap, kat]
    for q in m.get('oyun', {}).get('kornis', []): p = np.array([[v[0], v[2]] for v in q['yol']]); D, t = yol_uz(X, Z, p); w = w * smooth(34 + 26 * t, 62 + 40 * t, D + 14 * F(60, 3, 8))
    for q in m['isler']:  # boğazın dibi ve yollar: uçuş ve kızak yolu boş
        if q['tur'] in ('bogaz', 'yolset'): p = np.array(q['yol'], float); D, t = yol_uz(X, Z, p[:, :2]); r = 30 if q['tur'] == 'bogaz' else 7; w = w * smooth(r, r + 14, D)
    for ad, y in yerler.items():
        if not y.get('en'): continue
        t = math.radians(y.get('yon', 0)); dx, dz = X - y['x'], Z - y['z']; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); w = w * smooth(y.get('bos', 6), y.get('bos', 6) + 18, np.hypot(np.maximum(np.abs(U) - y['en'] / 2, 0), np.maximum(np.abs(V) - y['boy'] / 2, 0)))
    return np.clip(w * 255, 0, 255).astype('u1')
def main(ad):
    from bak3b import Isin
    from yuzey_karli import buz_yap, buz_payi
    from kodla import kodla, KAY
    t0 = time.time(); m = harita(ad); g = kkv.oku(f"{VERI}/{m['gok']}.kkv")['bilgi']['gunYon']; Z = [np.load(f'{CALISMA}/{ad}_ag{l}.npz') for l in range(3)]; P0, F0 = Z[0]['P'].astype('f8'), Z[0]['F']; uz = f'{CALISMA}/{ad}_uzak.npz'; PS, FS = P0, F0
    if os.path.exists(uz): q = np.load(uz); PS = np.concatenate([P0, q['P'] - [0, 6, 0]]); FS = np.concatenate([F0, q['F'] + len(P0)])
    I = Isin(PS, FS); print('ışın sahnesi', round(time.time() - t0, 1), flush=True); BU = buz_yap(m, np.load(f'{CALISMA}/{ad}_h.npy').astype('f4')); tablo = []; Pt, Nt, Bt, Gt, Kt = [], [], [], [], []; ns = nk = 0; ozet = []
    for l in range(3):
        P, F, A = Z[l]['P'].astype('f8'), Z[l]['F'].astype('i8'), Z[l]['A'].astype('f8'); N = A[:, :3] / (np.linalg.norm(A[:, :3], axis=1)[:, None] + 1e-9); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); kn = np.zeros_like(P); [np.add.at(kn, F[:, k], fn) for k in range(3)]; kn /= np.linalg.norm(kn, axis=1)[:, None] + 1e-9; ne = kn * .55 + N * .45; ne /= np.linalg.norm(ne, axis=1)[:, None] + 1e-9
        ao, s1, s2 = pisir(P, kn, I, g); iz = buz_payi(P, BU); V, G, B = _bol(P, F, np.concatenate([ne, np.stack([ao, iz, s1, s2], 1)], 1), 0, 256.); V, G, B = _bol(V, G, B, 2, 256.); c = V[G].mean(1); ti = np.clip(((c[:, 2] + YARI) // 256).astype(int), 0, 15); tj = np.clip(((c[:, 0] + YARI) // 256).astype(int), 0, 15); print('düzey', l, len(F), '->', len(G), round(time.time() - t0, 1), flush=True); sat = {}
        for i, j in sorted(((i, j) for i in range(16) for j in range(16)), key=lambda q: morton(*q)):
            f = G[(ti == i) & (tj == j)]
            if not len(f): sat[i, j] = (nk, 0, 0, 0); continue
            v, y = np.unique(f, return_inverse=True); f = y.reshape(-1, 3); p, b = V[v], B[v]; n = b[:, :3] / (np.linalg.norm(b[:, :3], axis=1)[:, None] + 1e-9); f = f[_sirala(f, len(p))]; yeni, K, s = _filigran(f, len(p)); sr = np.argsort(np.where(yeni < 0, 1 << 40, yeni))[:s]; p, b, n = p[sr], b[sr], n[sr]
            q = np.stack([(p[:, 0] + YARI) * OX, (p[:, 1] + 100) * OY, (p[:, 2] + YARI) * OX], 1).round().clip(0, 65535).astype('u2'); Pt.append(q); Nt.append(sekiz(n)); Bt.append(np.stack([np.round(b[:, 3].clip(0, 1) * 51) * 5] + [np.round(b[:, 4 + e].clip(0, 1) * 17) * 15 for e in range(3)], 1).astype('u1')); Kt.append(K); sat[i, j] = (nk, len(K), float(p[:, 1].min()), float(p[:, 1].max())); Gt.append(s); ns += s; nk += len(K)
        tablo.append([sat[i, j] for i in range(16) for j in range(16)]); ozet.append(sum(q[1] for q in tablo[-1]) // 3)
    T = np.array(tablo); K = np.concatenate(Kt); assert K.max() < 65536; parca = np.array([T[:, :, 0], T[:, :, 1]], 'u4').transpose(1, 2, 0); kot = np.stack([T[:, :, 2].min(0), T[:, :, 3].max(0)], 1).astype('f4')
    kkv.yaz(f'{CIKTI}/arazi_{ad}_ag.kkv', dict(ad=ad, kose=ns, ind=nk, ucgen=ozet, ox=OX, oy=OY, y0=-100, surum=2, kay=KAY), **kodla(dict(p=np.concatenate(Pt), n=np.concatenate(Nt), b=np.concatenate(Bt), ks=np.array(Gt, 'u4'), k0=(K & 255).astype('u1'), k1=(K >> 8).astype('u1'), parca=parca, kot=kot)))
    b = open(f'{CIKTI}/arazi_{ad}_ag.kkv', 'rb').read(); print('ağ: üçgen', ozet, 'köşe', ns, 'KB', len(b) // 1024, 'gzip', len(gzip.compress(b, 9)) // 1024, round(time.time() - t0, 1), 's', flush=True)
def alanlar(ad):
    """işlemcinin yükseklik alanı çizilen ağdan ışınla okunur: duran hiçbir şey havada ya da gömülü kalmaz"""
    from bak3b import Isin
    from dag import yayinla
    t0 = time.time(); m = harita(ad); Z = np.load(f'{CALISMA}/{ad}_ag0.npz'); P, F = Z['P'].astype('f8'), Z['F']; I = Isin(P, F); H = np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'); n = 1024; c, d = izgara(n); X, Zz = np.meshgrid(c, c); o = np.stack([X.ravel(), np.full(n * n, 1500.), Zz.ravel()], 1); q = I.tam(o, np.tile([0, -1., 0], (n * n, 1))); h = np.where(q['primID'] < 0, ornek(H, X, Zz).ravel(), 1500 - q['tfar']).reshape(n, n).astype('f4'); fark = h - H.reshape(n, 2, n, 2).mean((1, 3)); print('ağ - alan farkı: ort', float(fark.mean()), 'yüzde 1/99', np.percentile(fark, [1, 99]), round(time.time() - t0, 1)); np.save(f'{CALISMA}/{ad}_h1024.npy', h)
    yayinla(ad, m, H); yj = f'{CIKTI}/harita_{ad}.json'; J = json.load(open(yj)); ust = lambda L: 1500 - I.tam(np.array([[q[0], 1500., q[2]] for q in L]), np.tile([0, -1., 0], (len(L), 1)))['tfar']  # sırt çizgileri ve bayraklar çizilen ağın üstüne oturur
    for k in J.get('kornis', []):
        for a in ('cizgi', 'yol'):
            for q, y in zip(k[a], ust(k[a])): q[1] = round(float(y), 1)
        q = k['cizgi'][len(k['cizgi']) // 2]; J['yer'][k['ad']].update(x=q[0], y=q[1], z=q[2])
    json.dump(J, open(yj, 'w'), ensure_ascii=False); O = gaussian_filter(acik(np.maximum(h, 0), d), .8).reshape(512, 2, 512, 2).mean((1, 3)); K = np.round(orman_karli(m, H, m['yerler']) / 17.) * 17
    kkv.yaz(f'{CIKTI}/arazi_{ad}.kkv', dict(ad=ad, n=n, adim=d, yari=YARI, olcek=1 / 16, sekil=[], sekilAdim=2, sekilOlcek=.25), fark=('yer', 'acik', 'orman', 'sekil'), sekil=np.zeros(1, 'i1'), yer=np.round(h * 16).clip(-32767, 32767).astype('i2'), acik=(np.round(O.clip(0, 1) * 85) * 3).astype('u1'), orman=K.clip(0, 255).astype('u1'))
    b = open(f'{CIKTI}/arazi_{ad}.kkv', 'rb').read(); print('alanlar gzip KB', len(gzip.compress(b, 9)) // 1024, 'orman ort', round(float(K.mean() / 255), 3), round(time.time() - t0, 1), 's')
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ne = sys.argv[2] if len(sys.argv) > 2 else 'hepsi'
    if ne in ('alan', 'hepsi'): alanlar(sys.argv[1])
    if ne in ('ag', 'hepsi'): main(sys.argv[1])
