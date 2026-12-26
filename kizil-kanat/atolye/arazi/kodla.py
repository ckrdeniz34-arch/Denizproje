"""Çizim ağını küçültür: arazi_<ad>_ag.kkv sürüm 1 -> 2. Köşe yerleri düzeyine göre yuvarlanır (yakın düzey 12 cm / 6 cm, göze görünmez), gerisi kayıpsızdır. Üçgenler komşu kenarın üstünden yürüyerek yazılır (üçgen başına bir bayt), yeni köşe komşu üçgenin yansıması olarak tahmin edilir, yalnız fark saklanır.
Açan: js/13-arazi.js agAc. paket.py kendisi çağırır; elde:  python kodla.py gol [--sina]
kod baytı: üst dört bit kenar kuyruğundaki yer (0 = en yeni; 15 = ortak kenar yok), alt dört bit üçüncü köşe (0 = yeni köşe, 1-14 köşe kuyruğundaki yer + 1, 15 = açık yazılır: ek dizisi, yeni köşe sayısından geri).
Ortak kenarı olmayan üçgen üç bayt tutar: 0xF0 | köşe, köşe, köşe. Kuyruklar: kenar (a, b, karşı köşe) ve köşe, 16'lık halka; yalnız yeni ve açık yazılan köşeler köşe kuyruğuna girer."""
import sys, time, gzip
from ortak import *

@nb.njit(cache=True)
def _fark(R, s, P, N, B, v, a, b, c):
    # tahmin: konum a + b - c, öteki bilgiler a ile b'nin ortası
    for k in range(3): R[s, k] = P[v, k] - (P[a, k] + P[b, k] - P[c, k])
    for k in range(2): R[s, 3 + k] = N[v, k] - ((N[a, k] + N[b, k]) >> 1)
    for k in range(4): R[s, 5 + k] = B[v, k] - ((B[a, k] + B[b, k]) >> 1)
@nb.njit(cache=True)
def _yaz(F, nv, P, N, B):
    """tek parça: F üçgenler (yerel köşe no). Döner: kod, ek, köşe sırası, farklar"""
    n = len(F); kod = np.empty(n * 3 + 8, np.uint8); nk = 0; ek = np.empty(n * 3 + 8, np.int64); ne = 0; yeni = np.full(nv, -1, np.int64); sira = np.empty(nv, np.int64); s = 0; KA = np.zeros((16, 3), np.int64) - 1; ka = 0; KO = np.zeros(16, np.int64) - 1; ko = 0; R = np.empty((nv, 9), np.int64)
    for t in range(n):
        T = F[t]; fe = -1; r = 0
        for q in range(15):
            i = (ka - 1 - q) & 15
            if KA[i, 0] < 0: continue
            for z in range(3):
                if KA[i, 0] == T[z] and KA[i, 1] == T[(z + 1) % 3]: fe = q; r = z; break
            if fe >= 0: break
        if fe >= 0:
            i = (ka - 1 - fe) & 15; a, b, c = KA[i]; v = T[(r + 2) % 3]; al = -1
            if yeni[v] < 0: al = 0; _fark(R, s, P, N, B, v, a, b, c); yeni[v] = s; sira[s] = v; s += 1; KO[ko & 15] = v; ko += 1
            else:
                for q in range(14):
                    if KO[(ko - 1 - q) & 15] == v: al = q + 1; break
                if al < 0: al = 15; ek[ne] = s - yeni[v]; ne += 1; KO[ko & 15] = v; ko += 1
            kod[nk] = fe << 4 | al; nk += 1; KA[ka & 15, 0] = v; KA[ka & 15, 1] = b; KA[ka & 15, 2] = a; ka += 1; KA[ka & 15, 0] = a; KA[ka & 15, 1] = v; KA[ka & 15, 2] = b; ka += 1
        else:
            for z in range(3):
                v = T[z]; al = -1
                if yeni[v] < 0:
                    al = 0; a = T[z - 1] if z else (sira[s - 1] if s else v)
                    if s == 0:
                        for k in range(3): R[s, k] = P[v, k]
                        for k in range(2): R[s, 3 + k] = N[v, k]
                        for k in range(4): R[s, 5 + k] = B[v, k]
                    else: _fark(R, s, P, N, B, v, a, a, a)
                    yeni[v] = s; sira[s] = v; s += 1; KO[ko & 15] = v; ko += 1
                else:
                    for q in range(14):
                        if KO[(ko - 1 - q) & 15] == v: al = q + 1; break
                    if al < 0: al = 15; ek[ne] = s - yeni[v]; ne += 1; KO[ko & 15] = v; ko += 1
                kod[nk] = (0xF0 if z == 0 else 0) | al; nk += 1
            for z in range(3): KA[ka & 15, 0] = T[(z + 1) % 3]; KA[ka & 15, 1] = T[z]; KA[ka & 15, 2] = T[(z + 2) % 3]; ka += 1
    return kod[:nk], ek[:ne], R[:s], s
@nb.njit(cache=True)
def _bul(F, bas, L, bitti, a, b):
    """a -> b kenarını taşıyan basılmamış üçgen"""
    for i in range(bas[a], bas[a + 1]):
        t = L[i]
        if bitti[t]: continue
        for z in range(3):
            if F[t, z] == a and F[t, (z + 1) % 3] == b: return t
    return -1
@nb.njit(cache=True)
def _yuru(F, nv):
    """üçgenleri komşudan komşuya yürüyerek sırala: her üçgen son basılan kenarlardan birine bağlansın (şerit gibi), kuyruk tükenince en yakın eski kenardan sürer"""
    n = len(F); say = np.zeros(nv + 1, np.int64)
    for t in range(n):
        for k in range(3): say[F[t, k] + 1] += 1
    bas = np.cumsum(say); yer = bas[:-1].copy(); L = np.empty(n * 3, np.int64)
    for t in range(n):
        for k in range(3): v = F[t, k]; L[yer[v]] = t; yer[v] += 1
    bitti = np.zeros(n, np.bool_); o = np.empty(n, np.int64); m = 0; ara = 0; KA = np.zeros((16, 2), np.int64) - 1; ka = 0; kalan = say[1:].copy(); gor = np.zeros(nv, np.bool_)
    while m < n:
        en = -1; ep = -1e9
        for q in range(15):
            i = (ka - 1 - q) & 15
            if KA[i, 0] < 0: continue
            t = _bul(F, bas, L, bitti, KA[i, 0], KA[i, 1])
            if t < 0: continue
            v = F[t, 0]
            for z in range(3):
                if F[t, z] != KA[i, 0] and F[t, z] != KA[i, 1]: v = F[t, z]
            # az üçgeni kalan ve zaten görülmüş köşeyi kapatmak iyi; kuyrukta eski kenar düşmeden kullanılsın
            p = (2.2 if gor[v] else 0.) + 1.6 / max(kalan[v], 1) - q * .06 + (.9 if q >= 11 else 0.)
            if p > ep: ep = p; en = t
        if en < 0:
            while bitti[ara]: ara += 1
            en = ara
        t = en; bitti[t] = True; o[m] = t; m += 1; T = F[t]
        for z in range(3): kalan[T[z]] -= 1; gor[T[z]] = True
        for z in range(3): KA[ka & 15, 0] = T[(z + 1) % 3]; KA[ka & 15, 1] = T[z]; ka += 1
    return o
KAY = ((1, 1, 1), (2, 2, 2), (3, 3, 3))  # düzey başına atılan bit: x, y, z (x z 1/16 m, y 1/32 m birimden)
def _coz1(k):
    """sürüm 1'in parça parça açılması: (F yerel, köşe başı) listesi"""
    p0 = k['parca'].reshape(-1, 2); K = k['k0'].astype(np.int64) | k['k1'].astype(np.int64) << 8; o = []; vb = 0; y = 0
    for i in range(3):
        for t in sorted(range(256), key=lambda t: sum(((t >> 4) >> b & 1) << 2 * b + 1 | ((t & 15) >> b & 1) << 2 * b for b in range(5))):
            s, c = int(p0[i * 256 + t, 0]), int(p0[i * 256 + t, 1])
            if not c: continue
            e = K[s:s + c]; hw = np.cumsum(e == 0); ix = np.where(e == 0, hw - 1, hw - e); ks = int(k['ks'][y]); y += 1; o.append((i * 256 + t, ix.reshape(-1, 3), vb, ks)); vb += ks
    return o
def kodla(k):
    """sürüm 1 sözlüğü -> sürüm 2 dizileri"""
    P, N, B = k['p'].astype(np.int64), k['n'].astype(np.int64), k['b'].astype(np.int64).copy(); B[:, 0] //= 5; B[:, 1:] //= 15; KO, EK, RR, say, ks = [], [], [], np.zeros((768, 3), np.int64), 0
    for t, F, vb, nv in _coz1(k):
        F = F[_yuru(F, nv)]; sh = np.array(KAY[t >> 8]); P[vb:vb + nv] = np.minimum((P[vb:vb + nv] + (1 << sh >> 1)) >> sh, 65535 >> sh); kd, ek, R, s = _yaz(F, nv, P[vb:vb + nv], N[vb:vb + nv], B[vb:vb + nv]); assert s == nv; KO.append(kd); EK.append(ek); RR.append(R); say[t] = (len(F), nv, len(kd))
    R = np.concatenate(RR); z = lambda e: ((e << 1) ^ (e >> 63)); kon = z(((R[:, :3] + 32768) & 65535) - 32768); assert kon.max() < 65536; oz = z(((R[:, 3:] + 128) & 255) - 128); ek = np.concatenate(EK); assert ek.max() < 65536 if len(ek) else True
    return dict(kod=np.concatenate(KO), ek=np.concatenate([ek & 255, ek >> 8]).astype('u1'), kon=np.concatenate([kon[:, i] & 255 for i in range(3)] + [kon[:, i] >> 8 for i in range(3)]).astype('u1'), oz=oz.T.ravel().astype('u1'), say=say.astype('u4'), kot=k['kot'])
if __name__ == '__main__':
    ad = sys.argv[1]; t0 = time.time(); y = f'{VERI}/arazi_{ad}_ag.kkv'; k = kkv.oku(y)
    if k['bilgi'].get('surum') == 2: print('zaten sürüm 2'); sys.exit()
    d = kodla(k); n = k['bilgi']['kose']; print('oz parçaları', [len(gzip.compress(d['oz'][i * n:(i + 1) * n].tobytes(), 9)) // 1024 for i in range(6)], 'kon', [len(gzip.compress(d['kon'][i * n:(i + 1) * n].tobytes(), 9)) // 1024 for i in range(6)]); g = lambda a: len(gzip.compress(a.tobytes(), 9)) // 1024; print({a: (len(v), g(v)) for a, v in d.items()}, round(time.time() - t0, 1), 's')
    kkv.yaz(f'{CIKTI}/arazi_{ad}_ag.kkv', dict(k['bilgi'], surum=2, kay=KAY), **d); a, b = open(y, 'rb').read(), open(f'{CIKTI}/arazi_{ad}_ag.kkv', 'rb').read(); print('KB', len(a) // 1024, '->', len(b) // 1024, ' gzip', len(gzip.compress(a, 9)) // 1024, '->', len(gzip.compress(b, 9)) // 1024)
