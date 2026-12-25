"""Marangoz ve demirci: araçların geometrisi. Her biçim üç ayrıntı düzeyinde (d = 0, 1, 2) aynı çağrıdan çıkar.
U = Usta(ad, d); U.kiris(a, b, en, boy, par='govde'); ... ; U.bitir() -> köşe dizileri. par: kırılınca birlikte kalan parça (kemik).
Kat (malzeme katmanı): 0 tahta kiriş, 1 kalas (güverte, borda), 2 demir, 3 bez, 4 halat, 5 taş (dokusuz: gölgelendirici üretir). Kenar aşınması: pahlardaki ara normalden, gölgelendiricide."""
from ortak import *
TAHTA, KALAS, DEMIR, BEZ, HALAT, TAS = 0, 1, 2, 3, 4, 5
KARO = np.array([[2, 1], [2.4, 1.2], [1, 1], [2, 2], [1, 1], [1, 1]], float)  # bir doku karosunun boyu (m)
RK = dict(mese='#ffffff', koyu='#b9a894', acik='#ffffff', gri='#d5d2cc', katran='#6e6259', deniz='#5cb4c4', deniz2='#4793a2', krem='#efe6cf', altin='#e0b45a', kizil='#a5402c', celik='#c9d2d8', demir='#a9aeb4', kara='#6f7275', halat='#ffffff', beyaz='#ffffff', siyah='#2a2624')
def renk_(r): return lin(RK.get(r, r)) if isinstance(r, str) else np.asarray(r, float)
def eksenler(d, yukari=None):
    """boylama ekseni d olan sağ el çerçevesi: (d, yan, dik); dik, yukari'ya en yakın"""
    d = birim(np.asarray(d, float)); u = np.asarray(A3(0, 1, 0) if yukari is None else yukari, float); u = u - d * (u @ d)
    if np.linalg.norm(u) < 1e-4: u = A3(0, 0, -1) - d * (-d[2]); u = u if np.linalg.norm(u) > 1e-4 else A3(1, 0, 0)
    u = birim(u); return d, birim(np.cross(d, u)), u
class Usta:
    def __init__(s, ad, d=0, tohum=1, olcek=1.0): s.ad, s.d, s.R = ad, d, np.random.default_rng(tohum); s.P = []; s.don = None; s.esik = (0, .17, .55)[d] * olcek; s.zorla = False; s.esle = None
    def koy(s, V, F, N, uv, kat, renk, par, par2=None, w2=None, kumas=0., ton=.10, cift=False):
        """ham ağ ekle. renk: çarpan (1 = dokunun kendisi), köşe başına da olabilir. par2/w2: ikinci kemik ve payı (esneyen yer)"""
        V = np.asarray(V, float); n = len(V); r = renk_(renk)
        if s.esik and not s.zorla and np.linalg.norm(np.ptp(V, axis=0)) < s.esik: return s  # uzaktan görünmeyecek küçük parça
        r = np.tile(r, (n, 1)) if r.ndim == 1 else r; k = 1 + ton * (s.R.random() * 2 - 1); r = r * k * (1 + (s.R.random(3) - .5) * ton * .35)
        if s.don is not None: M, t = s.don; V = V @ M.T + t; q = abs(np.linalg.det(M)) ** (1 / 3); N = np.asarray(N) @ M.T / q; uv = np.asarray(uv, float) * ([q, 1] if kat == HALAT else q if kat != BEZ or np.max(uv) < 6 else 1)
        if s.esle: par, par2 = s._es(par), s._es(par2)
        uv = np.asarray(uv, float) / KARO[kat]; uv = uv - np.floor(uv.min(0)) if kat != BEZ or uv.min() < 0 else uv; g_ = np.ptp(uv, axis=0); uv = uv * np.where(g_ > 14.5, 14.5 / np.maximum(g_, 1e-6), 1) if g_.max() > 14.5 else uv; uv = uv - np.floor(uv.min(0)) if g_.max() > 14.5 else uv
        s.P.append(dict(V=V, F=np.asarray(F, np.int64).reshape(-1, 3), N=np.asarray(N, float), uv=uv, kat=np.full(n, kat), renk=r, par=np.full(n, par, dtype=object) if isinstance(par, str) else np.asarray(par, dtype=object), par2=np.full(n, par2 if par2 else par, dtype=object) if not isinstance(par2, np.ndarray) else par2, w2=np.broadcast_to(0. if w2 is None else w2, n).astype(float), kumas=np.broadcast_to(kumas, n).astype(float))); return s
    def _es(s, p): """parça adını eşle: [(ön ek, yeni ad)]"""; return p if p is None else next((b for a, b in s.esle if p.startswith(a)), p) if isinstance(p, str) else np.array([s._es(x) for x in p], object)
    # ---- kiriş: köşeleri pahlı dikdörtgen kesit
    def kiris(s, a, b, en, boy, renk='mese', par='govde', kat=TAHTA, yukari=None, pah=None, egri=.0, uclar=(True, True), incel=1.0, bol=None, ton=.12, kirik=None, uvk=1.0):
        """a -> b; en: yan genişlik, boy: dik kalınlık. incel: b ucundaki kesit oranı; egri: orta sarkma (m, dik yönde); kirik: (oran, par_b) -> o oranda kıymıklı kırık, sonrası öteki parça"""
        a, b = np.asarray(a, float), np.asarray(b, float); L = np.linalg.norm(b - a); d, y, u = eksenler(b - a, yukari)
        if kirik is not None and s.d < 2:
            o, p2 = kirik; m = kar(a, b, o) + u * egri * 4 * o * (1 - o); s._kiris(a, m, en, boy, renk, par, kat, u, pah, 0, (uclar[0], False), 1, kar(1, incel, o), bol, ton, uvk, 0, disli=1); s._kiris(m, b, en, boy, renk, p2, kat, u, pah, 0, (False, uclar[1]), kar(1, incel, o), incel, bol, ton, uvk, L * o, disli=-1); return s
        return s._kiris(a, b, en, boy, renk, par, kat, u, pah, egri, uclar, 1, incel, bol, ton, uvk, 0)
    def _kiris(s, a, b, en, boy, renk, par, kat, u, pah, egri, uclar, k0, k1, bol, ton, uvk, u0, disli=0):
        L = np.linalg.norm(b - a); d, y, u = eksenler(b - a, u); p = min(en, boy) * .16 if pah is None else pah; seg = max(1, int(round(L / (1.3 if s.d == 0 else 3.0)))) if bol is None else (bol if s.d == 0 else max(1, bol // 2)); seg = max(seg, 3) if egri and s.d == 0 else max(seg, 2) if egri else seg; hx, hy = en / 2, boy / 2
        if s.d == 0: K = [(-hx + p, hy), (hx - p, hy), (hx, hy - p), (hx, -hy + p), (hx - p, -hy), (-hx + p, -hy), (-hx, -hy + p), (-hx, hy - p)]; Nk = [(0, 1), (0, 1), (1, 0), (1, 0), (0, -1), (0, -1), (-1, 0), (-1, 0)]
        else: K = [(-hx, hy), (hx, hy), (hx, hy), (hx, -hy), (hx, -hy), (-hx, -hy), (-hx, -hy), (-hx, hy)]; Nk = [(0, 1), (0, 1), (1, 0), (1, 0), (0, -1), (0, -1), (-1, 0), (-1, 0)]
        K, Nk = np.array(K), np.array(Nk, float); m = len(K); cevre = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([K, K[:1]]), axis=0), axis=1))]); ix = np.r_[np.arange(m), 0]; v0 = s.R.random() * 3; o0 = s.R.random() * 5; V, N, U = [], [], []; oy_ = s.R.normal(0, min(en, boy) * .018, (seg + 1, 2)) * (s.d == 0)
        for i in range(seg + 1):
            t = i / seg; k = kar(k0, k1, t); c = kar(a, b, t) + u * egri * 4 * t * (1 - t); q = K[ix] * k + (oy_[i] if 0 < i < seg else 0); ds = 0
            if disli and ((disli > 0 and i == seg) or (disli < 0 and i == 0)): r_ = np.random.default_rng(int(abs(c @ A3(91, 57, 33)) * 1000) % 99991); ds = (r_.random(m)[ix] - .5) * min(L * .3, max(en, boy) * 1.6)
            V.append(c + y * q[:, :1] + u * q[:, 1:] + d * (np.asarray(ds)[..., None] if np.ndim(ds) else 0)); N.append(y * Nk[ix][:, :1] + u * Nk[ix][:, 1:]); U.append(np.stack([np.full(m + 1, o0 + (u0 + t * L) * uvk), v0 + cevre * uvk], 1))
        V, N, U = np.concatenate(V), np.concatenate(N), np.concatenate(U); F = []; g = m + 1
        for i in range(seg):
            for j in range(m):
                if s.d > 0 and j % 2 == 1: continue
                A_, B = i * g + j, i * g + j + 1; F += [(A_, B + g, B), (A_, A_ + g, B + g)]
        F = np.array(F); s.koy(V, s._yon(V, F, N), N, U, kat, renk, par, ton=ton)
        for uc, c, sg, i in ((uclar[0], a, -1, 0), (uclar[1], b, 1, seg)):
            if not uc or s.d == 2: continue
            k = kar(k0, k1, i / seg); q = K * k; v = c + y * q[:, :1] + u * q[:, 1:]; f = [(0, j, j + 1) for j in range(1, m - 1)]; f = [z for z in f if s.d == 0 or len({tuple(np.round(q[w], 5)) for w in z}) == 3]; n = np.tile(d * sg, (m, 1)); uv = q * .5 * uvk + [v0, .3]; s.koy(v, s._yon(v, np.array(f), n), n, uv, kat, renk_(renk) * (.62 if kat != DEMIR else 1), par, ton=ton)
        return s
    @staticmethod
    def _yon(V, F, N): n = yuzN(V, F); g = (n * N[F].sum(1)).sum(1) < 0; F = F.copy(); F[g] = F[g][:, ::-1]; return F
    # ---- boru, halat, direk
    def boru(s, P, r, renk='mese', par='govde', kat=TAHTA, n=None, uclar=True, ton=.10, uvk=1.0, par2=None, w2=None, yassi=1.0, yukari=None):
        """nokta dizisi boyunca yuvarlak kesit; r sayı ya da nokta başına"""
        P = np.asarray(P, float); m = len(P); r = np.broadcast_to(np.asarray(r, float), m); n = n or (10 if r.max() > .12 else 7 if r.max() > .05 else 5); n = n if s.d == 0 else max(3, int(n * .6)) if s.d == 1 else 3
        if s.d == 2 and m > 3: ix = np.unique(np.linspace(0, m - 1, max(2, m // 3 + 1)).astype(int)); P, r, m = P[ix], r[ix], len(ix); w2 = np.asarray(w2)[ix] if w2 is not None and np.ndim(w2) else w2
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); V, N, U, pr = [], [], [], None; u0 = s.R.random() * 4; cev = 2 * math.pi * r.mean()
        for i in range(m):
            d = birim(P[min(i + 1, m - 1)] - P[max(i - 1, 0)]); pr = eksenler(d, yukari)[1] if pr is None else birim(pr - d * (pr @ d)); h = np.cross(pr, d); a = np.arange(n + 1) / n * 2 * math.pi; e = pr * np.cos(a)[:, None] + h * np.sin(a)[:, None] * yassi; V.append(P[i] + e * r[i]); N.append(birim(pr * np.cos(a)[:, None] * yassi + h * np.sin(a)[:, None])); U.append(np.stack([np.full(n + 1, u0 + L[i] * uvk), a / (2 * math.pi) * (cev * uvk if kat != HALAT else 1)], 1))
        V, N, U = np.concatenate(V), np.concatenate(N), np.concatenate(U); g = n + 1; F = [z for i in range(m - 1) for j in range(n) for z in ((i * g + j, i * g + j + 1, (i + 1) * g + j + 1), (i * g + j, (i + 1) * g + j + 1, (i + 1) * g + j))]; w = np.repeat(w2, g) if w2 is not None and np.ndim(w2) else w2; s.koy(V, s._yon(V, np.array(F), N), N, U, kat, renk, par, par2, w, ton=ton)
        if uclar and s.d < 2 and kat != HALAT:
            for i, sg in ((0, -1), (m - 1, 1)):
                if r[i] < .012: continue
                d = birim(P[min(i + 1, m - 1)] - P[max(i - 1, 0)]) * sg; v = V[i * g:i * g + n]; nn = np.tile(d, (n, 1)); f = np.array([(0, j, j + 1) for j in range(1, n - 1)]); s.koy(v, s._yon(v, f, nn), nn, np.stack([np.cos(a[:n]), np.sin(a[:n])], 1) * r[i] * .5 + .3, kat, renk_(renk) * (.65 if kat != DEMIR else 1), par if isinstance(par, str) else par[0], ton=ton)
        return s
    def halat(s, P, r=.022, renk='halat', par='govde', n=5, **k): return s.boru(P, r if s.d == 0 else r * (1.25 if s.d == 1 else 1.7), renk, par, HALAT, n, False, .08, 1.0, **k)
    # ---- döner biçim: fıçı, kule, göbek
    def cevir(s, prof, merkez, eksen, renk='mese', par='govde', kat=TAHTA, n=16, ton=.1, uvk=1.0, keskin=32, cita=0, a0=0., a1=360., n2=None):
        """(r, h) eğrisi; keskin: bu dereceden sert kırılan yerde normal bölünür; cita: fıçı tahtası sayısı (ton oynar)"""
        n = n if s.d == 0 else max(5, int(n * .6)) if s.d == 1 else (n2 or max(4, int(n * .35))); prof = np.asarray(prof, float); e, T, B = eksenler(eksen, A3(0, 0, -1) if abs(birim(np.asarray(eksen, float))[1]) > .9 else None); c = np.asarray(merkez, float); tam = a1 - a0 >= 359.9; a = np.radians(a0 + (a1 - a0) * np.arange(n + 1) / n); m = len(prof)
        if s.d == 2 and m > 4: ix = np.unique(np.r_[0, np.linspace(0, m - 1, 4).astype(int), m - 1]); prof, m = prof[ix], len(ix)
        dl = np.diff(prof, axis=0); sn = birim(np.stack([dl[:, 1], -dl[:, 0]], 1)); h_ = np.concatenate([[0], np.cumsum(np.linalg.norm(dl, axis=1))]); V, N, U, F, C = [], [], [], [], []; b = 0; rr = s.R.random(64)
        yan = lambda i: birim(sn[max(i - 1, 0)] + sn[min(i, m - 2)]); cos_ = math.cos(math.radians(keskin)); top = np.stack([np.cos(a), np.sin(a)], 1)
        for i in range(m - 1):
            for q, sgm in ((i, 0), (i + 1, 1)):
                kir = 0 < q < m - 1 and sn[q - 1] @ sn[q] < cos_; nn = sn[i] if kir or q in (0, m - 1) else yan(q); r, h = prof[q]; V.append(c + e * h + (T * top[:, :1] + B * top[:, 1:]) * r); N.append(birim((T * top[:, :1] + B * top[:, 1:]) * nn[0] + e * nn[1])); U.append(np.stack([np.full(n + 1, h_[q] * uvk), a * max(prof[:, 0].max(), .01) * uvk], 1) if cita == 0 else np.stack([np.full(n + 1, h_[q]), a * .5 * prof[:, 0].max()], 1)); C.append((.80 + .4 * rr[(np.arange(n + 1) * cita // max(n, 1)) % 64]) if cita else np.ones(n + 1))
            F += [z for j in range(n) for z in ((b + j, b + j + 1, b + n + 2 + j), (b + j, b + n + 2 + j, b + n + 1 + j))]; b += 2 * (n + 1)
        V, N, U, C = np.concatenate(V), np.concatenate(N), np.concatenate(U), np.concatenate(C); F = np.array(F); F = F[np.linalg.norm(yuzN(V, F), axis=1) > 1e-9]; s.koy(V, s._yon(V, F, N), N, U, kat, renk_(renk) * C[:, None], par, ton=ton); return s
    def disk(s, merkez, eksen, r, renk='mese', par='govde', kat=TAHTA, n=16, ton=.1, r0=0.):
        """düz kapak (fıçı ağzı, döner tabla üstü)"""
        n = n if s.d == 0 else max(5, int(n * .6)) if s.d == 1 else max(4, int(n * .4)); e, T, B = eksenler(eksen, A3(0, 0, -1) if abs(birim(np.asarray(eksen, float))[1]) > .9 else None); a = np.arange(n) / n * 2 * math.pi; c = np.asarray(merkez, float); q = np.stack([np.cos(a), np.sin(a)], 1)
        if r0 > 0: v = np.concatenate([c + (T * q[:, :1] + B * q[:, 1:]) * r0, c + (T * q[:, :1] + B * q[:, 1:]) * r]); f = [z for j in range(n) for z in ((j, n + j, n + (j + 1) % n), (j, n + (j + 1) % n, (j + 1) % n))]; uv = np.concatenate([q * r0, q * r])
        else: v = c + (T * q[:, :1] + B * q[:, 1:]) * r; f = [(0, j, j + 1) for j in range(1, n - 1)]; uv = q * r
        nn = np.tile(e, (len(v), 1)); return s.koy(v, s._yon(v, np.array(f), nn), nn, uv + s.R.random(2) * 3, kat, renk, par, ton=ton)
    # ---- demir işleri
    def kusak(s, merkez, eksen, en, boy, genis=.07, kalin=.012, par='govde', yukari=None, renk='kara', percin=True):
        """kirişi saran demir kuşak (en, boy: kirişin kesiti)"""
        d, y, u = eksenler(eksen, yukari); c = np.asarray(merkez, float)
        if s.d == 2: return s
        s._kiris(c - d * genis / 2, c + d * genis / 2, en + 2 * kalin, boy + 2 * kalin, renk, par, DEMIR, u, min(en, boy) * .14, 0, (True, True), 1, 1, 1, .12, 1., 0)
        if percin and s.d == 0: [s.percin(c + sg * (u * (boy / 2 + kalin) if k else y * (en / 2 + kalin)) + d * 0, sg * (u if k else y), .016, par) for k in (0, 1) for sg in (1, -1)]
        return s
    def percin(s, c, n, r=.016, par='govde', renk='demir'):
        if s.d: return s
        n, a, b = eksenler(n, None if abs(birim(np.asarray(n, float))[1]) < .9 else A3(0, 0, -1)); q = np.arange(5) / 5 * 2 * math.pi; v = np.concatenate([np.asarray(c) + (a * np.cos(q)[:, None] + b * np.sin(q)[:, None]) * r, [np.asarray(c) + n * r * .65]]); N = np.concatenate([birim(a * np.cos(q)[:, None] + b * np.sin(q)[:, None] + n * .5), [n]]); return s.koy(v, s._yon(v, np.array([(j, (j + 1) % 5, 5) for j in range(5)]), N), N, np.concatenate([np.stack([np.cos(q), np.sin(q)], 1) * r, [[0, 0]]]), DEMIR, renk, par)
    def levha(s, merkez, n, yukari, en, boy, kalin=.014, renk='kara', par='govde', percin=(2, 2), kat=DEMIR, pah=None):
        """düz levha, kenarı pahlı, perçinli"""
        n, y, u = eksenler(n, yukari); c = np.asarray(merkez, float); s._kiris(c - u * boy / 2, c + u * boy / 2, en, kalin, renk, par, kat, n, kalin * .35 if pah is None else pah, 0, (True, True), 1, 1, max(1, int(boy / .9)), .1, 1., 0)
        if percin and s.d == 0 and kat == DEMIR: [s.percin(c + y * (i / (percin[0] - 1) - .5) * (en - .08) + u * (j / (percin[1] - 1) - .5) * (boy - .08) + n * kalin / 2, n, .018, par) for i in range(percin[0]) for j in range(percin[1])]
        return s
    def zincir(s, P, boy=.16, r=.018, par='govde', renk='demir'):
        """nokta dizisi boyunca zincir baklaları"""
        P = np.asarray(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); at = lambda t: np.array([np.interp(t, L, P[:, k]) for k in range(3)])
        if s.d == 2: return s.boru([at(0), at(L[-1] / 2), at(L[-1])], r * 1.6, renk, par, DEMIR, 3, False)
        if s.d == 1: return s.boru([at(t) for t in np.linspace(0, L[-1], max(2, int(L[-1] / .6) + 1))], r * 1.7, renk, par, DEMIR, 4, False)
        adim = boy * .68; k = max(1, int(L[-1] / adim))
        for i in range(k):
            t = (i + .5) * L[-1] / k; c = at(t); d = birim(at(min(t + .02, L[-1])) - at(max(t - .02, 0))); _, y, u = eksenler(d, A3(.3, 1, .2)); w = y if i % 2 else u; q = np.arange(9) / 8 * 2 * math.pi; s.boru(c + d * np.cos(q)[:, None] * boy * .5 + w * np.sin(q)[:, None] * boy * .30, r, renk, par, DEMIR, 4, False)
        return s
    def tekerlek(s, c, eksen, r, en=.10, ispit=8, par='govde', renk='koyu', cember=True):
        """ispitli tahta tekerlek, demir çember"""
        c = np.asarray(c, float); e, a, b = eksenler(eksen); s.cevir([(r * .14, -en * .95), (r * .20, -en * .6), (r * .20, en * .6), (r * .14, en * .95)], c, e, renk, par, n=10); [s.disk(c + e * en * .95 * k, e * k, r * .14, 'kara', par, DEMIR, 8) for k in (1, -1)]
        for i in range(ispit if s.d < 2 else 4): q = i / (ispit if s.d < 2 else 4) * 2 * math.pi; w = a * math.cos(q) + b * math.sin(q); s.kiris(c + w * r * .17, c + w * r * .86, en * .55, en * .45, renk, par, yukari=e, uclar=(False, False), bol=1)
        s.cevir([(r * .82, en * .5), (r * .95, en * .5), (r * .95, -en * .5), (r * .82, -en * .5), (r * .82, en * .5)], c, e, renk, par, n=20, n2=9)
        if cember: s.cevir([(r * .95, en * .42), (r, en * .42), (r, -en * .42), (r * .95, -en * .42)], c, e, 'kara', par, DEMIR, n=20, n2=9)
        return s
    def fici(s, c, eksen, r=.32, boy=.92, par='govde', renk='mese', cember='kara', serit=None):
        c = np.asarray(c, float); e = birim(np.asarray(eksen, float)); h = boy / 2; pr = lambda t: r * (1 - .20 * (t * 2 - 1) ** 2); T = np.linspace(0, 1, 5 if s.d == 0 else 3); n = 12 if s.d == 0 else 9; s.cevir([(pr(t), (t - .5) * boy) for t in T], c, e, renk, par, TAHTA, n, cita=n, uvk=1.); [s.disk(c + e * sg * (h - .035), e * sg, pr(0) * .98, renk_(renk) * .8, par, TAHTA, n) for sg in (1, -1)]
        if s.d < 2:
            for t in (.09, .29, .71, .91): s.cevir([(pr(t) + .013, (t - .5) * boy - .022), (pr(t) + .013, (t - .5) * boy + .022)], c, e, cember, par, DEMIR, n)
        if serit: s.cevir([(pr(.39) + .007, -.11 * boy), (pr(.5) + .009, 0), (pr(.61) + .007, .11 * boy)], c, e, serit, par, BEZ, n)
        return s
    # ---- bez: f(u, v) -> (..., 3)
    def bez(s, f, nu, nv, renk='krem', par='govde', kumas=0., boya=None, kat=BEZ, uvo=1.0, ton=.03, uvf=None):
        """tek kat kumaş yüzeyi (iki yandan görünür). boya(u, v) -> renk (n, 3) çarpanı; kumas(u, v) dalgalanma payı"""
        nu, nv = (nu, nv) if s.d == 0 else (max(3, nu // 2 + 1), max(3, nv // 2 + 1)) if s.d == 1 else (max(2, nu // 4 + 1), max(2, nv // 4 + 1)); u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); P = f(u, v).reshape(-1, 3); F = np.array([z for j in range(nv - 1) for i in range(nu - 1) for z in ((j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i + 1), (j * nu + i, (j + 1) * nu + i + 1, j * nu + i + 1))]); N = koseN(P, F); U_, V_ = u.ravel(), v.ravel(); r = renk_(renk) if boya is None else boya(U_, V_); k = kumas(U_, V_) if callable(kumas) else kumas; uv = np.stack([U_, V_], 1) * uvo if uvf is None else uvf(U_, V_); return s.koy(P, F, N, uv, kat, r, par, kumas=k, ton=ton)
    def yuzey(s, P, renk='mese', par='govde', kat=KALAS, uv=None, kalin=0., ton=.06, par_izgara=None, kapali=False):
        """(nv, nu, 3) nokta ızgarası; par_izgara: (nv-1, nu-1) yüz başına parça adı -> köşeler bölünür"""
        P = np.asarray(P, float); nv, nu = P.shape[:2]; N = _izN(P); q = np.zeros((nv, nu, 2)); q[..., 0] = np.concatenate([np.zeros((nv, 1)), np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1)], 1); q[..., 1] = np.concatenate([np.zeros((1, nu)), np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2), 0)], 0); q = q if uv is None else uv; r = renk_(renk); r = np.broadcast_to(r, (nv, nu, 3)) if r.ndim < 3 else r; G = np.full((nv - 1, nu - 1), par, dtype=object) if par_izgara is None else par_izgara
        for p in sorted(set(G.ravel())):
            j, i = np.where(G == p); K = np.stack([j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i + 1, j * nu + i + 1], 1); u_, inv = np.unique(K.ravel(), return_inverse=True); K = inv.reshape(-1, 4); F = np.concatenate([K[:, [0, 1, 2]], K[:, [0, 2, 3]]]); V, NN = P.reshape(-1, 3)[u_], N.reshape(-1, 3)[u_]; s.koy(V, s._yon(V, F, NN), NN, q.reshape(-1, 2)[u_], kat, r.reshape(-1, 3)[u_], p, ton=ton)
        return s
    # ---- toparla
    def bitir(s, ao_uz=1.3, zemin=None, ao_n=40):
        V, F, e = birles([(p['V'], p['F'], {k: p[k] for k in ('N', 'uv', 'kat', 'renk', 'par', 'par2', 'w2', 'kumas')}) for p in s.P]); a = np.linalg.norm(yuzN(V, F), axis=1); F = F[a > 1e-10]; bz = e['kat'] == BEZ; I = Isin(V, F); A = ao(V, birim(e['N']), I, ao_n if s.d == 0 else 24, ao_uz, .012, zemin); A2 = ao(V[bz], -birim(e['N'][bz]), I, 24, ao_uz, .012, zemin) if bz.any() else None
        if bz.any(): A[bz] = np.maximum(A[bz], A2)
        e['ao'] = A; return dict(V=V, F=F, **e)
def _izN(P): du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); return birim(np.cross(dv, du))
