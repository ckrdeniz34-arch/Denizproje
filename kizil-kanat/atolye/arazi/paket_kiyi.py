"""Kıyı haritasının paketlenmesi: paket.py'nin yolu; farkları: su izi yerine kıyıda serpinti kuşağı (ıslak, koyu, parlak kaya) pişer, ağaç haritası deniz rüzgârına göre kurulur, kemerler sekil_kiyi.py'den gelir.
Kullanım: python paket_kiyi.py liman [alan|ag]   Girdi: CALISMA/<ad>_ag{0,1,2}.npz, <ad>_h.npy   Çıktı: arazi_<ad>.kkv, arazi_<ad>_ag.kkv, harita_<ad>.json"""
import sys, time, gzip
from ortak import *
from scipy.ndimage import distance_transform_edt
from paket import _bol, _sirala, _filigran, sekiz, pisir, morton, OY, OX

def orman_kiyi(m, H, yerler, n=512, yollar=()):
    """ağaç sıklığı 0-1 (8 m): yamaçta sık ladin ormanı; denize bakan burunlar, dar tepeler, kasabanın çevresi açık; rüzgâr altı yüzlerde kıyıya kadar iner"""
    c, d = izgara(n); X, Z = np.meshgrid(c, c); k = H.shape[0] // n; h = H.reshape(n, k, n, k).mean((1, 3)).astype('f4'); hs = gaussian_filter(H, 5 / (2 * YARI / H.shape[0])); gz, gx = np.gradient(hs, 2 * YARI / H.shape[0]); e = np.degrees(np.arctan(np.hypot(gx, gz))).reshape(n, k, n, k).mean((1, 3)); gx, gz = [q.reshape(n, k, n, k).mean((1, 3)) for q in (gx, gz)]
    o = m.get('orman', {}); a, b = o.get('egim', [38, 52]); s = o.get('tohum', 11); uz = distance_transform_edt(h > .3) * d; r = math.radians(o.get('ruzgar', 225)); yuz = (gx * math.sin(r) - gz * math.cos(r)) / (np.hypot(gx, gz) + .12) * -1  # >0: rüzgâra (güneybatıya) bakan yamaç
    A = akis(gaussian_filter(h, 1)); nem = np.clip(np.log2(A + 1) / 9, 0, 1); cuk = np.clip((gaussian_filter(h, 6) - h) / 14 + .5, 0, 1); f = lambda boy, q=4, t=0: fbm(X, Z, boy, q, s + t)
    w = (1 - smooth(a, b, e + 5 * f(60, 3, 3))) * smooth(2.5, 7, h); kume = smooth(-.42, .05, f(210) + (nem - .35) * .8 + (cuk - .5) * .8); ic = smooth(110, 420, uz)  # içerisi: kapalı orman, seyrek açıklık
    kiyi = np.clip(smooth(-.10, .34, f(120, 4, 5) + .45 * (cuk - .5) - .42 * yuz + .0032 * np.minimum(uz, 90) - .12), 0, 1); w = w * (ic * (.18 + .82 * kume) + (1 - ic) * kiyi * .92)
    for q in o.get('sus', []):  # elle: [x, z, yarıçap, kat]  kat 0: temizle, 1.4: sıklaştır
        g = np.exp(-(((X - q[0]) ** 2 + (Z - q[1]) ** 2) / q[2] ** 2) ** 2); w = w * (1 - g) + np.clip(w * q[3] if q[3] <= 1 else np.maximum(w, .55 * (1 - smooth(a, b, e))) * q[3], 0, 1) * g
    for ad, y in yerler.items():
        if not y.get('en'): continue
        t = math.radians(y.get('yon', 0)); dx, dz = X - y['x'], Z - y['z']; U, V = dx * math.cos(t) + dz * math.sin(t), dx * math.sin(t) - dz * math.cos(t); q = np.hypot(np.maximum(np.abs(U) - y['en'] / 2, 0), np.maximum(np.abs(V) - y['boy'] / 2, 0)); w = w * smooth(y.get('bos', 6), y.get('bos', 6) + 18, q)
    for P in o.get('acik', []):  # ağaçsız çokgenler (kasaba)
        from kiyi import cokgen_uz, egri
        w = w * smooth(-4, 26, cokgen_uz(X, Z, egri(P)) + 14 * f(48, 3, 9))
    for y in yollar:  # dere ve şelale yolu
        p = np.array([[q[0], q[2], q[3]] for q in y], float)
        for a, b in zip(p[:-1], p[1:]): ex, ez = b[0] - a[0], b[1] - a[1]; t = np.clip(((X - a[0]) * ex + (Z - a[1]) * ez) / (ex * ex + ez * ez + 1e-6), 0, 1); w = w * smooth(a[2] + 3.5, a[2] + 10, np.hypot(X - a[0] - ex * t, Z - a[1] - ez * t))
    for x, z, rr in [(q['x'], q['z'], 16) for q in m.get('oyun', {}).get('evler', []) if isinstance(q, dict)]: w = w * smooth(6, 15, np.hypot(X - x, Z - z))
    return np.clip(w * 255, 0, 255).astype('u1')

def main(ad):
    from bak3b import Isin
    from ag_kiyi import acik_deniz
    from kodla import kodla, KAY
    t0 = time.time(); m = harita(ad); g = kkv.oku(f"{VERI}/{m['gok']}.kkv")['bilgi']['gunYon']; Z = [np.load(f'{CALISMA}/{ad}_ag{l}.npz') for l in range(3)]; P0, F0 = Z[0]['P'].astype('f8'), Z[0]['F']; uz = f'{CALISMA}/{ad}_uzak.npz'; PS, FS = P0, F0
    if os.path.exists(uz): q = np.load(uz); PS = np.concatenate([P0, q['P'] - [0, 6, 0]]); FS = np.concatenate([F0, q['F'] + len(P0)])
    I = Isin(PS, FS); print('ışın sahnesi', round(time.time() - t0, 1), flush=True); H = np.load(f'{CALISMA}/{ad}_h.npy')
    AK = akis(gaussian_filter(H, 1.2)); AK = gaussian_filter(np.log2(AK + 1), 2.2); AK = np.clip((AK - 2.2) / 7.5, 0, 1); AC = acik_deniz(H.astype('f4')).astype('f4')
    tablo = []; Pt, Nt, Bt, Gt, Kt = [], [], [], [], []; ns = nk = 0; ozet = []
    for l in range(3):
        P, F, A = Z[l]['P'].astype('f8'), Z[l]['F'].astype('i8'), Z[l]['A'].astype('f8'); N = A[:, :3] / (np.linalg.norm(A[:, :3], axis=1)[:, None] + 1e-9); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); kn = np.zeros_like(P); [np.add.at(kn, F[:, k], fn) for k in range(3)]; kn /= np.linalg.norm(kn, axis=1)[:, None] + 1e-9; ne = kn * .55 + N * .45; ne /= np.linalg.norm(ne, axis=1)[:, None] + 1e-9
        ao, s1, s2 = pisir(P, kn, I, g); x, y, z = P[:, 0].astype('f4')[None], P[:, 1].astype('f4')[None], P[:, 2].astype('f4')[None]; ac = ornek(AC, P[:, 0], P[:, 2]); ust = (2.6 + 7.5 * ac) * (1 + .45 * fbm(x + z * .3, z - y * .5, 26, 3, 5)[0]); sr = smooth(1.35, .55, P[:, 1] / ust); ince = .5 + .5 * fbm(x * 1. + y * .15, z + y * .15, 9, 3, 8)[0]  # serpinti kuşağı: dalganın ıslattığı yükseklik, kenarı pürüzlü
        iz = np.maximum(ornek(AK, P[:, 0], P[:, 2]) * .85, sr * (.80 + .35 * ince)); V, G, B = _bol(P, F, np.concatenate([ne, np.stack([ao, iz, s1, s2], 1)], 1), 0, 256.); V, G, B = _bol(V, G, B, 2, 256.); c = V[G].mean(1); ti = np.clip(((c[:, 2] + YARI) // 256).astype(int), 0, 15); tj = np.clip(((c[:, 0] + YARI) // 256).astype(int), 0, 15); print('düzey', l, len(F), '->', len(G), round(time.time() - t0, 1), flush=True); sat = {}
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
    """işlemcinin yükseklik alanı çizilen ağdan ışınla okunur (kemerler hariç): duran hiçbir şey havada ya da gömülü kalmaz"""
    from bak3b import Isin
    from kiyi import yayinla
    from sekil_kiyi import kaba
    t0 = time.time(); m = harita(ad); Z = np.load(f'{CALISMA}/{ad}_ag0.npz'); P, F, A = Z['P'].astype('f8'), Z['F'], Z['A']; F = F[(A[F, 4] <= 0).all(1)] if A.shape[1] > 4 else F; I = Isin(P, F); H = np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'); n = 1024; c, d = izgara(n); X, Zz = np.meshgrid(c, c); o = np.stack([X.ravel(), np.full(n * n, 1500.), Zz.ravel()], 1); q = I.tam(o, np.tile([0, -1., 0], (n * n, 1))); h = np.where(q['primID'] < 0, ornek(H, X, Zz).ravel(), 1500 - q['tfar']).reshape(n, n).astype('f4'); fark = h - H.reshape(n, 2, n, 2).mean((1, 3)); print('ağ - alan farkı: ort', float(fark.mean()), 'yüzde 1/99', np.percentile(fark, [1, 99]), round(time.time() - t0, 1)); np.save(f'{CALISMA}/{ad}_h1024.npy', h)
    O = gaussian_filter(acik(np.maximum(h, 0), d), .8).reshape(512, 2, 512, 2).mean((1, 3)); yh = f'{VERI}/harita_{ad}.json'; K = orman_kiyi(m, H, m['yerler'], yollar=[q['yol'] for q in (json.load(open(yh)).get('selale') or [])] if os.path.exists(yh) else ()); K = np.round(K / 17.) * 17; sk = kaba(m); sd = np.concatenate([q[2].ravel() for q in sk]) if sk else np.zeros(1, 'i1')
    kkv.yaz(f'{CIKTI}/arazi_{ad}.kkv', dict(ad=ad, n=n, adim=d, yari=YARI, olcek=1 / 16, sekil=[dict(lo=q[0].tolist(), n=q[1].tolist()) for q in sk], sekilAdim=2, sekilOlcek=.25), fark=('yer', 'acik', 'orman', 'sekil'), sekil=sd, yer=np.round(h * 16).clip(-32767, 32767).astype('i2'), acik=(np.round(O.clip(0, 1) * 85) * 3).astype('u1'), orman=K.clip(0, 255).astype('u1'))
    yayinla(ad, m, H); b = open(f'{CIKTI}/arazi_{ad}.kkv', 'rb').read(); print('alanlar gzip KB', len(gzip.compress(b, 9)) // 1024, round(time.time() - t0, 1), 's')
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ne = sys.argv[2] if len(sys.argv) > 2 else 'hepsi'
    if ne in ('alan', 'hepsi'): alanlar(sys.argv[1])
    if ne in ('ag', 'hepsi'): main(sys.argv[1])
