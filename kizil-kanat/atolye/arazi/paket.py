"""Ağı oyunun okuyacağı hale getirir: 256 m'lik parçalara böler, etek ekler, köşe bilgilerini (yön, göğe açıklık, su izi, güneş) pişirir, sıkışacak sıraya dizer.
Kullanım: python paket.py gol   Girdi: CALISMA/<ad>_ag{0,1,2}.npz   Çıktı: veri/arazi_<ad>_ag.kkv ve veri/arazi_<ad>.kkv (yükseklik, açıklık, orman)"""
import sys, time, gzip
from ortak import *
from scipy.ndimage import distance_transform_edt

@nb.njit(cache=True)
def _bol(P, F, A, ek, adim):
    """üçgenleri ek eksenindeki (0: x, 2: z) adım düzlemlerinde keser; yeni köşeler doğrusal ara değer alır"""
    nk = A.shape[1]; vmax = len(P) + len(F) * 3 + 1024; fmax = len(F) * 4 + 1024; V = np.empty((vmax, 3)); B = np.empty((vmax, nk)); V[:len(P)] = P; B[:len(P)] = A; nv = len(P); G = np.empty((fmax, 3), np.int64); ng = 0; yig = np.empty((64, 3), np.int64); soz = {}; soz[(np.int64(-1), np.int64(-1), np.int64(-1))] = np.int64(0)
    for t in range(len(F)):
        yig[0] = F[t]; ny = 1
        while ny > 0:
            ny -= 1; a, b, c = yig[ny]; pa = V[a, ek]; pb = V[b, ek]; pc = V[c, ek]; lo = min(pa, pb, pc); hi = max(pa, pb, pc); k = math.floor(lo / adim + 1e-7) + 1; q = k * adim
            if q >= hi - 1e-6:
                G[ng, 0] = a; G[ng, 1] = b; G[ng, 2] = c; ng += 1; continue
            s = (pa - q, pb - q, pc - q); e = 1e-6; w = (a, b, c); yan = [0 if abs(x) <= e else (1 if x > 0 else -1) for x in s]
            # tek kalan köşeyi bul
            n1 = sum([1 for x in yan if x > 0]); n2 = sum([1 for x in yan if x < 0])
            if n1 + n2 == 2: # bir köşe düzlemde: ikiye böl
                i = yan.index(0); u, v, o = w[(i + 1) % 3], w[(i + 2) % 3], w[i]; su = s[(i + 1) % 3]; sv = s[(i + 2) % 3]; an = (min(u, v), max(u, v), np.int64(k))
                if an not in soz:
                    f = su / (su - sv); V[nv] = V[u] * (1 - f) + V[v] * f; V[nv, ek] = q; B[nv] = B[u] * (1 - f) + B[v] * f; soz[an] = np.int64(nv); nv += 1
                m = soz[an]; yig[ny, 0] = o; yig[ny, 1] = u; yig[ny, 2] = m; yig[ny + 1, 0] = o; yig[ny + 1, 1] = m; yig[ny + 1, 2] = v; ny += 2
            else:
                tek = 1 if n1 == 1 else -1; i = yan.index(tek); o, u, v = w[i], w[(i + 1) % 3], w[(i + 2) % 3]; so, su, sv = s[i], s[(i + 1) % 3], s[(i + 2) % 3]; id2 = [np.int64(0), np.int64(0)]
                for z in range(2):
                    g = u if z == 0 else v; sg = su if z == 0 else sv; an = (min(o, g), max(o, g), np.int64(k))
                    if an not in soz: f = so / (so - sg); V[nv] = V[o] * (1 - f) + V[g] * f; V[nv, ek] = q; B[nv] = B[o] * (1 - f) + B[g] * f; soz[an] = np.int64(nv); nv += 1
                    id2[z] = soz[an]
                m, n = id2; yig[ny] = np.array([o, m, n]); yig[ny + 1] = np.array([m, u, v]); yig[ny + 2] = np.array([m, v, n]); ny += 3
    return V[:nv], G[:ng], B[:nv]

@nb.njit(cache=True)
def _sirala(F, nv):
    """köşe önbelleği için üçgen sırası (Forsyth benzeri, 24'lük): aynı köşeler peş peşe gelir, hem hızlı çizilir hem iyi sıkışır"""
    n = len(F); say = np.zeros(nv + 1, np.int64)
    for t in range(n):
        for k in range(3): say[F[t, k] + 1] += 1
    bas = np.cumsum(say); yer = bas[:-1].copy(); liste = np.empty(n * 3, np.int64); kalan = say[1:].copy()
    for t in range(n):
        for k in range(3): v = F[t, k]; liste[yer[v]] = t; yer[v] += 1
    bitti = np.zeros(n, np.bool_); C = 24; on = np.full(C + 3, -1, np.int64); cik = np.empty(n, np.int64); m = 0; ara = 0; son = -1
    def puan(v, p):
        if kalan[v] == 0: return -1.
        s = 0.
        if p >= 0: s = .75 if p < 3 else (1 - (p - 3) / (C - 3)) ** 1.5
        return s + 2. * kalan[v] ** -.5
    while m < n:
        eniyi = -1; ep = -1.
        for q in range(C):
            v = on[q]
            if v < 0: continue
            for i in range(bas[v], bas[v + 1]):
                t = liste[i]
                if bitti[t]: continue
                p = 0.
                for k in range(3):
                    w = F[t, k]; y = -1
                    for z in range(C):
                        if on[z] == w: y = z; break
                    p += puan(w, y)
                if p > ep: ep = p; eniyi = t
        if eniyi < 0:
            while bitti[ara]: ara += 1
            eniyi = ara
        t = eniyi; bitti[t] = True; cik[m] = t; m += 1
        for k in range(3):
            w = F[t, k]; kalan[w] -= 1; y = C + 2
            for z in range(C + 3):
                if on[z] == w: y = z; break
            for z in range(y, 0, -1): on[z] = on[z - 1]
            on[0] = w
    return cik

@nb.njit(cache=True)
def _filigran(F, nv):
    """ilk kullanım sırasına göre yeniden numara + 'en yüksek su izi' kodu: 0 yeni köşe, küçük sayı yakın geçmiş"""
    yeni = np.full(nv, -1, np.int64); s = 0; K = np.empty(F.size, np.int64); i = 0
    for t in range(len(F)):
        for k in range(3):
            v = F[t, k]
            if yeni[v] < 0: yeni[v] = s; K[i] = 0; s += 1
            else: K[i] = s - yeni[v]
            i += 1
    return yeni, K, s

def sekiz(N):
    """birim yön -> sekizyüzlü kod (i1 çift); gölgelendiricideki sekizAc ile açılır (z ekseni = y yukarı olacak biçimde döndürülmüş: x, z, y)"""
    N = np.where(np.abs(N).sum(1)[:, None] < 1e-6, [[0., 1., 0.]], N); v = N[:, [0, 2, 1]]; v = v / np.abs(v).sum(1)[:, None]; e = v[:, :2].copy(); a = v[:, 2] < 0; e[a] = (1 - np.abs(v[a][:, [1, 0]])) * np.where(v[a][:, :2] >= 0, 1, -1); return np.clip(np.round(e * 127), -127, 127).astype('i1')

def pisir(P, N, I, g, uzak_en=45., n_ao=48, tohum=3):
    """göğe açıklık (kosinüs ağırlıklı), güneş (bütün engeller) ve güneş (yalnız uzak engeller) 0-1"""
    r = np.random.default_rng(tohum); m = len(P); ao = np.zeros(m, 'f4'); b = (P + N * .35 + np.array([0, .12, 0])).astype('f4'); g = np.array(g, float); g /= np.linalg.norm(g); alt = b[:, 1] < 0; b[alt, 1] = np.minimum(b[alt, 1], 0)
    for i in range(n_ao):
        d = r.normal(size=(m, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; d = d + N * 1.02; d /= np.linalg.norm(d, axis=1)[:, None]; q = I.tam(b, d.astype('f4')); T = np.where(q['primID'] < 0, 1e9, q['tfar']); ao += np.where(d[:, 1] < 0, .35 * (T > 60), np.where(T > 2500, 1, 0) + (T <= 2500) * np.clip(T / 2500, 0, 1) * .25)
    a1 = np.cross(g, [0, 1, 0]); a1 /= np.linalg.norm(a1); a2 = np.cross(g, a1); s1 = np.zeros(m, 'f4'); s2 = np.zeros(m, 'f4'); K = 12
    for i in range(K):
        a, t = r.random(m) * 2 * np.pi, np.sqrt(r.random(m)) * .011; d = g + (np.cos(a) * t)[:, None] * a1 + (np.sin(a) * t)[:, None] * a2; o = b + (r.normal(size=(m, 3)) * [.8, .5, .8] * .8).astype('f4') * .0 + (N * .25).astype('f4'); q = I.tam(o, d.astype('f4')); T = np.where(q['primID'] < 0, 1e9, q['tfar']); s1 += T > 1e8; s2 += (T > 1e8) | (T < uzak_en)
        # yakın engel güneşi kestiyse uzaktakini görmek için engelin ötesinden yeniden bak
        y = (T < uzak_en); 
        if y.any(): o2 = o[y] + d[y].astype('f4') * uzak_en; q = I.tam(o2, d[y].astype('f4')); s2[y] -= q['primID'] >= 0
    return ao / n_ao, s1 / K, s2 / K

def morton(i, j): return sum(((i >> k & 1) << (2 * k + 1)) | ((j >> k & 1) << (2 * k)) for k in range(5))
OY, OX = 32., 16.  # yükseklik 1/32 m (-100 m'den), yatay 1/16 m
def yatay_oku(H, x, z): return ornek(H, x, z)

def main(ad):
    from bak3b import Isin
    t0 = time.time(); m = harita(ad); g = kkv.oku(f"{VERI}/{m['gok']}.kkv")['bilgi']['gunYon']; Z = [np.load(f'{CALISMA}/{ad}_ag{l}.npz') for l in range(3)]; P0, F0 = Z[0]['P'].astype('f8'), Z[0]['F']
    # ışın sahnesi: en ayrıntılı ağ + haritanın dışını temsil eden uzak halka (varsa)
    uz = f'{CALISMA}/{ad}_uzak.npz'; PS, FS = P0, F0
    if os.path.exists(uz): q = np.load(uz); PS = np.concatenate([P0, q['P'] - [0, 6, 0]]); FS = np.concatenate([F0, q['F'] + len(P0)])
    I = Isin(PS, FS); print('ışın sahnesi', round(time.time() - t0, 1), flush=True)
    AK = akis(gaussian_filter(np.load(f'{CALISMA}/{ad}_h.npy'), 1.2)); AK = gaussian_filter(np.log2(AK + 1), 2.2); AK = np.clip((AK - 2.2) / 7.5, 0, 1)
    tablo = []; Pt, Nt, Bt, Gt, Kt = [], [], [], [], []; ns = nk = 0; ozet = []
    for l in range(3):
        P, F, A = Z[l]['P'].astype('f8'), Z[l]['F'].astype('i8'), Z[l]['A'].astype('f8'); N = A[:, :3] / (np.linalg.norm(A[:, :3], axis=1)[:, None] + 1e-9)
        # düzeyin kendi yüzey yönü ile yüksek ayrıntının ortalamasını karıştır: büyük yüzler düz, geçişler yumuşak
        fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); kn = np.zeros_like(P); [np.add.at(kn, F[:, k], fn) for k in range(3)]; kn /= np.linalg.norm(kn, axis=1)[:, None] + 1e-9; ne = kn * .55 + N * .45; ne /= np.linalg.norm(ne, axis=1)[:, None] + 1e-9
        ao, s1, s2 = pisir(P, kn, I, g); iz = ornek(AK, P[:, 0], P[:, 2]); V, G, B = _bol(P, F, np.concatenate([ne, np.stack([ao, iz, s1, s2], 1)], 1), 0, 256.); V, G, B = _bol(V, G, B, 2, 256.); c = V[G].mean(1); ti = np.clip(((c[:, 2] + YARI) // 256).astype(int), 0, 15); tj = np.clip(((c[:, 0] + YARI) // 256).astype(int), 0, 15); print('düzey', l, len(F), '->', len(G), round(time.time() - t0, 1), flush=True)
        sat = {}
        for i, j in sorted(((i, j) for i in range(16) for j in range(16)), key=lambda q: morton(*q)):
            f = G[(ti == i) & (tj == j)]
            if not len(f): sat[i, j] = (nk, 0, 0, 0); continue
            v, y = np.unique(f, return_inverse=True); f = y.reshape(-1, 3); p, b = V[v], B[v]; n = b[:, :3] / (np.linalg.norm(b[:, :3], axis=1)[:, None] + 1e-9); f = f[_sirala(f, len(p))]; yeni, K, s = _filigran(f, len(p)); sr = np.argsort(np.where(yeni < 0, 1 << 40, yeni))[:s]; p, b, n = p[sr], b[sr], n[sr]
            q = np.stack([(p[:, 0] + YARI) * OX, (p[:, 1] + 100) * OY, (p[:, 2] + YARI) * OX], 1).round().clip(0, 65535).astype('u2'); Pt.append(q); Nt.append(sekiz(n)); Bt.append(np.stack([np.round(b[:, 3].clip(0, 1) * 51) * 5, np.round(b[:, 4].clip(0, 1) * 17) * 15, np.round(b[:, 5].clip(0, 1) * 17) * 15, np.round(b[:, 6].clip(0, 1) * 17) * 15], 1).astype('u1')); Kt.append(K); sat[i, j] = (nk, len(K), float(p[:, 1].min()), float(p[:, 1].max())); Gt.append(s); ns += s; nk += len(K)
        tablo.append([sat[i, j] for i in range(16) for j in range(16)]); ozet.append(sum(q[1] for q in tablo[-1]) // 3)
    T = np.array(tablo); K = np.concatenate(Kt); assert K.max() < 65536; sirah = [morton(i, j) for i in range(16) for j in range(16)]
    parca = np.array([T[:, :, 0], T[:, :, 1]], 'u4').transpose(1, 2, 0); kot = np.stack([T[:, :, 2].min(0), T[:, :, 3].max(0)], 1).astype('f4')
    from kodla import kodla, KAY  # sıkı biçim (sürüm 2): dosya dörtte üçüne iner
    kkv.yaz(f'{CIKTI}/arazi_{ad}_ag.kkv', dict(ad=ad, kose=ns, ind=nk, ucgen=ozet, ox=OX, oy=OY, y0=-100, surum=2, kay=KAY), **kodla(dict(p=np.concatenate(Pt), n=np.concatenate(Nt), b=np.concatenate(Bt), ks=np.array(Gt, 'u4'), k0=(K & 255).astype('u1'), k1=(K >> 8).astype('u1'), parca=parca, kot=kot)))
    b = open(f'{CIKTI}/arazi_{ad}_ag.kkv', 'rb').read(); print('ağ: üçgen', ozet, 'köşe', ns, 'KB', len(b) // 1024, 'gzip', len(gzip.compress(b, 9)) // 1024, round(time.time() - t0, 1), 's', flush=True)
def alanlar(ad):
    """işlemcinin yükseklik alanı çizilen ağdan okunur (ışınla, şekiller hariç): duran hiçbir şey havada ya da gömülü kalmaz"""
    from bak3b import Isin
    from yayin import orman, yerler_yaz
    t0 = time.time(); m = harita(ad); Z = np.load(f'{CALISMA}/{ad}_ag0.npz'); P, F, A = Z['P'].astype('f8'), Z['F'], Z['A']; F = F[(A[F, 4] <= 0).all(1)] if A.shape[1] > 4 else F; I = Isin(P, F); H = np.load(f'{CALISMA}/{ad}_h.npy').astype('f4'); n = 1024; c, d = izgara(n); X, Zz = np.meshgrid(c, c); o = np.stack([X.ravel(), np.full(n * n, 1500.), Zz.ravel()], 1); q = I.tam(o, np.tile([0, -1., 0], (n * n, 1))); h = np.where(q['primID'] < 0, ornek(H, X, Zz).ravel(), 1500 - q['tfar']).reshape(n, n).astype('f4'); fark = h - H.reshape(n, 2, n, 2).mean((1, 3)); print('ağ - alan farkı: ort', float(fark.mean()), 'yüzde 1/99', np.percentile(fark, [1, 99]), round(time.time() - t0, 1)); np.save(f'{CALISMA}/{ad}_h1024.npy', h)
    O = gaussian_filter(acik(np.maximum(h, 0), d), .8).reshape(512, 2, 512, 2).mean((1, 3)); es = json.load(open(f'{VERI}/harita_{ad}.json')) if os.path.exists(f'{VERI}/harita_{ad}.json') else {}; K = orman(m, H, m['yerler'], yollar=[q['yol'] for q in es.get('selale', [])]); K = np.round(K / 17.) * 17; from sekil import kaba; sk = kaba(m); sd = np.concatenate([q[2].ravel() for q in sk]) if sk else np.zeros(1, 'i1')
    kkv.yaz(f'{CIKTI}/arazi_{ad}.kkv', dict(ad=ad, n=n, adim=d, yari=YARI, olcek=1 / 16, sekil=[dict(lo=q[0].tolist(), n=q[1].tolist()) for q in sk], sekilAdim=2, sekilOlcek=.25), fark=('yer', 'acik', 'orman', 'sekil'), sekil=sd, yer=np.round(h * 16).clip(-32767, 32767).astype('i2'), acik=(np.round(O.clip(0, 1) * 85) * 3).astype('u1'), orman=K.clip(0, 255).astype('u1'))
    yerler_yaz(ad, m, H, {k: es[k] for k in ('selale', 'dere', 'kaya') if k in es}, es.get('yer')); b = open(f'{CIKTI}/arazi_{ad}.kkv', 'rb').read(); print('alanlar gzip KB', len(gzip.compress(b, 9)) // 1024, round(time.time() - t0, 1), 's')
if __name__ == '__main__':
    nb.set_num_threads(int(os.environ.get('CEK', 2))); ne = sys.argv[2] if len(sys.argv) > 2 else 'hepsi'
    if ne in ('alan', 'hepsi'): alanlar(sys.argv[1])
    if ne in ('ag', 'hepsi'): main(sys.argv[1])
