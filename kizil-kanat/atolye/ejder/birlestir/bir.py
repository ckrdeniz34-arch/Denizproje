"""Gövde A + kafa B -> tek kapalı deri (ham.npz) ve tek parça dosyası (ham_parca.npz).
Boyun ekseni boyunca eğri koordinat (s: eksen boyu, a: karından açı, r: yarıçap). A'nın boynu kaba biçimiyle 1,4 m içinde B'nin boynuna geçer;
karın levhaları aynı basamağa hizalanır, ince ayrıntı tek levha içinde el değiştirir; kesit düzleminde iki yüzey aynıdır, araları dikilir.
python bir.py [A klasörü] [B klasörü] [--kaydet ad]"""
from ortak import *
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from scipy.spatial import cKDTree
import pul as PUL
A_ = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith('--') and sys.argv[i] != '--kaydet']; KA, KB = (A_ + [None] * 2)[:2]; KA = KA or S + 'form_a/'; KB = KB or S + 'form_b/'
# ---------- boyun ekseni
KES = np.array(ISK['kesit'])[:9]; _c = CubicSpline(KES[:, 0], KES[:, 1]); _z = np.linspace(-6.5, -.6, 6000); _y = _c(_z); _s = np.r_[0, np.cumsum(np.hypot(np.diff(_z), np.diff(_y)))]; _s = np.interp(-5.35, _z, _s) - _s  # s artı: kafaya doğru, sıfır z=-5.35
_T = -birim(np.stack([np.zeros_like(_z), np.gradient(_y, _z), np.ones_like(_z)], 1)); _C = np.stack([np.zeros_like(_z), _y, _z], 1); _ag = cKDTree(_C[:, 1:])
def eksen(s): o = -s; m = -_s; return np.stack([np.interp(o, m, _C[:, k]) for k in range(3)], 1), birim(np.stack([np.interp(o, m, _T[:, k]) for k in range(3)], 1))
def koor(P):  # -> s, a (0 karın, +-pi sırt), r
    s = _s[_ag.query(P[:, 1:])[1]]
    for _ in range(3): c, t = eksen(s); s = s + ((P - c) * t).sum(1)
    c, t = eksen(s); d = P - c; u = np.cross(t, [1., 0, 0]); u *= np.sign(u[:, 1:2]); q = (d * u).sum(1); return s, np.arctan2(P[:, 0], -q), np.hypot(P[:, 0], q)
def nokta(s, a, r): c, t = eksen(s); u = np.cross(t, [1., 0, 0]); u *= np.sign(u[:, 1:2]); return c + r[:, None] * (np.sin(a)[:, None] * [1., 0, 0] - np.cos(a)[:, None] * u)
S0, S1, DS, NA = -3.1, .52, .004, 720; SS_ = np.arange(S0, S1, DS); AA = (np.arange(NA) + .5) / NA * 2 * np.pi - np.pi
def silindir(v, f):  # dıştan içe ışınla r(s, a)
    k = (v[:, 2] < -1.6) & (v[:, 2] > -6.7); ff = f[k[f].all(1)]; I = Isin(v, ff); s, a = np.repeat(SS_, NA), np.tile(AA, len(SS_)); o = nokta(s, a, np.full(len(s), 1.15)); d = birim(nokta(s, a, np.zeros(len(s))) - o); no, t, _, _ = I.at(o, d); r = np.where(no >= 0, 1.15 - t, np.nan).reshape(len(SS_), NA)
    if np.isnan(r).any(): m = np.isnan(r); yaz('ışın boşluğu', m.sum()); r[m] = np.interp(np.flatnonzero(m), np.flatnonzero(~m), r[~m])
    return r
def orn(G, s, a): i = np.clip((s - S0) / DS, 0, len(SS_) - 1.001); j = (a + np.pi) / (2 * np.pi) * NA - .5; i0 = i.astype(int); j0 = np.floor(j).astype(int); p, q = i - i0, j - j0; g = lambda x, y: G[x, y % NA]; return (g(i0, j0) * (1 - q) + g(i0, j0 + 1) * q) * (1 - p) + (g(i0 + 1, j0) * (1 - q) + g(i0 + 1, j0 + 1) * q) * p
alc = lambda G, m=.07: gaussian_filter(G, (m / DS, m / .33 / (2 * np.pi) * NA), mode=('nearest', 'wrap'))
def basamak(G, ad):  # karın ortasında levha arka kenarlarının yeri
    j = np.abs(AA) < .12; r = np.median(G[:, j], 1); h = 3; d = np.zeros(len(r)); d[h:-h] = r[2 * h:] - r[:-2 * h]; e = [i for i in range(h, len(d) - h) if d[i] > .0028 and d[i] == d[max(0, i - 14):i + 15].max()]; yaz(ad, 'basamak s', np.round(SS_[e], 3).tolist()); return SS_[e]
def sinir(v, tip, s, a):  # karın levhalarının yan sınırı (açı) eksen boyunca
    k = (tip == 1) & (np.abs(a) < 1.6); q = np.array([np.quantile(np.abs(a[k & (np.abs(s - x) < .05)]), .975) if (k & (np.abs(s - x) < .05)).sum() > 20 else np.nan for x in SS_[::10]]); o = ~np.isnan(q); return gaussian_filter1d(np.interp(SS_, SS_[::10][o], q[o]), 25)
def kes(v, f, d, h, yon):
    """d >= 0 tarafını tut; düzleme çok yakın köşeler düzleme çekilir. yon: düzlem normali. Döner: v, f, eski köşe no (yeni köşe: a, b, t), sınır köşeleri d=0"""
    v = v.copy(); yk = np.abs(d) < .28 * h; v[yk] -= d[yk][:, None] * yon; d = np.where(yk, 0, d); dd = d[f]; tam = (dd >= 0).all(1) & (dd > 0).any(1); kar = (dd > 0).any(1) & (dd < 0).any(1); F = [f[tam]]; yeni = {}; ek = []
    for t in f[kar]:
        q = []
        for k in range(3):
            a, b = int(t[k]), int(t[(k + 1) % 3])
            if d[a] >= 0: q.append(a)
            if (d[a] > 0) != (d[b] > 0) and d[a] != 0 and d[b] != 0:
                p = (min(a, b), max(a, b))
                if p not in yeni: yeni[p] = len(v) + len(ek); ek.append((p[0], p[1], d[p[0]] / (d[p[0]] - d[p[1]])))
                q.append(yeni[p])
        for k in range(1, len(q) - 1): F.append(np.array([[q[0], q[k], q[k + 1]]]))
    F = np.concatenate(F); a, b, t = (np.array([e[i] for e in ek]) for i in range(3)); a = a.astype(int); b = b.astype(int); V = np.concatenate([v, v[a] * (1 - t)[:, None] + v[b] * t[:, None]]); sinirda = np.concatenate([d == 0, np.ones(len(ek), bool)])
    kul = np.zeros(len(V), bool); kul[F.ravel()] = True; y = np.cumsum(kul) - 1; kay_ = np.concatenate([np.stack([np.arange(len(v)), np.arange(len(v))], 1), np.stack([a, b], 1)])[kul]; tt = np.concatenate([np.zeros(len(v)), t])[kul]; return V[kul], y[F], kay_, tt, sinirda[kul]
def halka(f, n, sinirda):  # açık kenar zinciri, sıralı
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]).astype(np.int64); k = e[:, 0] * n + e[:, 1]; t = e[:, 1] * n + e[:, 0]; ac = e[~np.isin(k, t)]; ac = ac[sinirda[ac].all(1)]; son = dict(ac.tolist()); R = []
    while son:
        a = next(iter(son)); L = [a]; b = son.pop(a)
        while b != a and b in son: L.append(b); b = son.pop(b)
        R.append(L)
    R.sort(key=len); yaz('halkalar', [len(r) for r in R]); return np.array(R[-1])
def dik(v, La, Lb):  # iki halka arasını üçgenle: ikisi de aynı açı yönünde sıralanır
    def ac(L): _, a, _ = koor(v[L]); return a
    a, b = ac(La), ac(Lb); ta, tb = (np.sign(np.median((np.diff(x) + np.pi) % (2 * np.pi) - np.pi)) for x in (a, b)); La = La if ta > 0 else La[::-1]; Lb = Lb if tb > 0 else Lb[::-1]
    La = np.roll(La, -int(np.argmin(np.abs(ac(La))))); j = int(np.argmin(np.linalg.norm(v[Lb] - v[La[0]], axis=1))); Lb = np.roll(Lb, -j); n, m = len(La), len(Lb); i = j = 0; F = []
    while i < n or j < m:
        a0, b0, a1, b1 = La[i % n], Lb[j % m], La[(i + 1) % n], Lb[(j + 1) % m]; da = np.linalg.norm(v[a1] - v[b0]); db = np.linalg.norm(v[b1] - v[a0])
        if j >= m or (i < n and da <= db): F.append((a0, a1, b0)); i += 1
        else: F.append((a0, b1, b0)); j += 1
    return np.array(F)
def yogun(kb, ka, n=len(KEM)): W = np.zeros((len(kb), n), np.float32); np.add.at(W, (np.arange(len(kb))[:, None], kb), ka); return W
def dort(W): i = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, i, 1); return i.astype(np.int32), (w / w.sum(1, keepdims=True)).astype(np.float32)
def bilesen(f, n):
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    return connected_components(coo_matrix((np.ones(2 * len(f)), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n)), directed=False)

def birlestir():
    A = oku(KA + 'govde.npz'); B = oku(KB + 'govde.npz'); yaz('A', len(A['v']), 'B', len(B['v'])); va, vb = A['v'].astype(float), B['v'].astype(float); fa, fb = A['f'].astype(np.int64), B['f'].astype(np.int64)
    Ga, Gb = silindir(va, fa), silindir(vb, fb); eb = basamak(Gb, 'B'); ea = basamak(Ga, 'A')
    skb = eb[np.argmin(np.abs(eb + .16))]; sc = float(skb - .012); yaz('kesit s', sc, 'z', eksen(np.array([sc]))[0][0].round(3).tolist())
    # --- A boynu: levha sınırı B'ninkine açılır, basamaklar B'nin basamağına kayar
    bolge = (va[:, 2] < -2.0) & (va[:, 2] > -6.4); ix = np.flatnonzero(bolge); s, a, r = koor(va[ix]); k = (s > S0 + .02) & (s < .5) & (r < .95); ix, s, a, r = ix[k], s[k], a[k], r[k]
    zb = koor(vb[(vb[:, 2] < -2.4) & (vb[:, 2] > -6.4)]); tb = B['tip'][(vb[:, 2] < -2.4) & (vb[:, 2] > -6.4)]; ya, yb = sinir(va, A['tip'][ix], s, a), sinir(vb, tb, zb[0], zb[1]); g = kay(-2.9, sc, SS_); hed = ya + (np.minimum(yb, np.interp(sc, SS_, yb) * 1.02) - ya) * g; yaz('karın sınırı derece: A', np.degrees(ya[::120]).round().tolist(), 'hedef', np.degrees(hed[::120]).round().tolist())
    Al = alc(Ga); p, q = np.interp(s, SS_, ya), np.interp(s, SS_, hed); m = np.abs(a); t = np.clip((m - p) / (2.36 - p), 0, 1); a2 = np.where(m <= p, m * q / p, m + (q - p) * (1 - t) ** 2 * (1 + 2 * t)) * np.sign(a); a2 = np.where(m > 2.36, a, a2)
    de = skb - ea[np.argmin(np.abs(ea - skb))]; s2 = s + de * kay(-1.7, sc - .1, s); yaz('basamak kayması', round(float(de), 3)); kz = 1 + (np.interp(s2, [-3.0, -2.6, -1.3, -.9, -.2], [1., 1.25, 1.45, 1.75, 2.1]) - 1) * kay(q + .05, q - .03, np.abs(a2)); r2 = (r - orn(Al, s, a)) * kz + orn(Al, s2, a2); va[ix] = nokta(s2, a2, r2)  # A'nın karın basamakları B'ninki kadar yükselir
    # --- dikiş çevresinde A sıklaşır (B'nin ince basamağını taşısın)
    sA = np.full(len(va), -9.); sA[ix] = s2; hA = lambda v, al: np.where(np.abs(al['s'] - (sc - .09)) < .17, .0052, 1.); al = {k: A[k] for k in ('akis', 'boyut', 'tip', 'kb', 'ka')}; al['s'] = sA.astype(np.float32); v2, f2, al = PUL.sikla(va, fa, al, hA, 4); va, fa = v2.astype(float), f2.astype(np.int64); yaz('sıklaştı', len(va))
    Ga = silindir(va, fa); Al, Bl = alc(Ga), alc(Gb); s, a, r = np.full(len(va), -9.), np.zeros(len(va)), np.zeros(len(va)); ix = np.flatnonzero((va[:, 2] < -2.3) & (va[:, 2] > -6.4)); s[ix], a[ix], r[ix] = koor(va[ix]); k = (s[ix] > -1.75) & (s[ix] < .45) & (r[ix] < .95); ix = ix[k]; q = (s[ix], a[ix])
    w = kay(-1.62, sc - .03, s[ix]); ince = kay(sc - .15, sc - .008, s[ix]); dr = w * (orn(Bl, *q) - orn(Al, *q)) + ince * (orn(Gb - Bl, *q) - orn(Ga - Al, *q)); va[ix] = nokta(s[ix], a[ix], r[ix] + dr)
    # --- alanlar: ağırlık, akış, boy geniş geçişle; tür keskin geçişle
    kb_ = np.flatnonzero((vb[:, 2] < -3.3) & (vb[:, 2] > -6.4)); sb, ab, rb = koor(vb[kb_]); k = (sb > -1.9) & (sb < .5) & (rb < .95); kb_, sb, ab = kb_[k], sb[k], ab[k]; tk = cKDTree(np.stack([sb, .36 * np.cos(ab), .36 * np.sin(ab)], 1)); d, j = tk.query(np.stack([s[ix], .36 * np.cos(a[ix]), .36 * np.sin(a[ix])], 1)); j = kb_[j]
    W = yogun(al['kb'][ix], al['ka'][ix]) * (1 - w[:, None]) + yogun(B['kb'][j], B['ka'][j]) * w[:, None]; al['kb'] = al['kb'].astype(np.int32); al['ka'] = al['ka'].astype(np.float32); al['kb'][ix], al['ka'][ix] = dort(W); al['akis'][ix] = birim(al['akis'][ix] * (1 - w[:, None]) + B['akis'][j] * w[:, None]); al['boyut'][ix] = al['boyut'][ix] * (1 - w) + B['boyut'][j] * w; al['tip'] = al['tip'].astype(np.int32); al['tip'][ix] = np.where(ince > .5, B['tip'][j], al['tip'][ix])
    # --- kes, dik
    P, T = (x[0] for x in eksen(np.array([sc]))); g = .0024
    def yari(v, f, D, isaret):
        d = isaret * ((v - P) @ T) - g; yk = np.linalg.norm(v - P, axis=1) < 1.0; d = np.where(yk, d, np.where(isaret * ((v - P) @ T) > 0, 1., -1.)); V, F, e, t, sn = kes(v, f, d, .0052, isaret * T); al = {}
        for k in ('akis', 'boyut'): x = D[k].astype(float); tt = t if x.ndim == 1 else t[:, None]; al[k] = x[e[:, 0]] * (1 - tt) + x[e[:, 1]] * tt
        for k in ('tip', 'kb', 'ka'): al[k] = D[k][np.where(t < .5, e[:, 0], e[:, 1])]
        from numpy import isin; return V, F, al, sn
    V1, F1, D1, n1 = yari(va, fa, al, -1); V2, F2, D2, n2 = yari(vb, fb, B, 1); L1, L2 = halka(F1, len(V1), n1), halka(F2, len(V2), n2) + len(V1); V = np.concatenate([V1, V2]); F = np.concatenate([F1, F2 + len(V1)]); Z = dik(V, L1, L2)
    e = set(map(tuple, np.concatenate([F1[:, [0, 1]], F1[:, [1, 2]], F1[:, [2, 0]]])[np.isin(np.concatenate([F1[:, 0], F1[:, 1], F1[:, 2]]), L1)].tolist())); uy = sum((int(z[0]), int(z[1])) in e for z in Z if z[1] < len(V1)); tp = sum(z[1] < len(V1) for z in Z)
    if uy > tp / 2: Z = Z[:, ::-1]
    F = np.concatenate([F, Z]); Dd = {k: np.concatenate([D1[k], D2[k]]) for k in D1}
    # yalnız en büyük bileşen
    n, l = bilesen(F, len(V)); say = np.bincount(l); b = say.argmax(); yaz('bileşen', n, np.sort(say)[-4:].tolist()); F = F[l[F[:, 0]] == b]; kul = np.zeros(len(V), bool); kul[F.ravel()] = True; y = np.cumsum(kul) - 1; F = y[F]; V = V[kul]; Dd = {k: x[kul] for k, x in Dd.items()}
    N = PUL.normaller(V.astype(np.float32), F.astype(np.int32)); q = Dd['akis'] - (Dd['akis'] * N).sum(1, keepdims=True) * N; Dd['akis'] = birim(q).astype(np.float32); Dd['ka'] = (Dd['ka'] / Dd['ka'].sum(1, keepdims=True)).astype(np.float32)
    acik = denetle(V, F, 'ham'); D3 = dict(akis=Dd['akis'].astype(np.float32), boyut=Dd['boyut'].astype(np.float32), tip=Dd['tip'].astype(np.int32), kb=Dd['kb'].astype(np.int32), ka=Dd['ka'])
    return V.astype(np.float32), F.astype(np.int32), D3, dict(sc=sc, Al=Al, Bl=Bl, acik=acik)

# ---------- parçalar
LEVHA = dict(sirt=1.10, bel=1.22, kuyruk=1.16)  # A'nın sırt levhalarına boy çarpanı (oyun kamerasından okunsun)
def parcalar(bg):
    PA, PB = oku(KA + 'parca.npz'), oku(KB + 'parca.npz'); sc = bg['sc']; C = []
    def bol(P):
        n, l = bilesen(P['f'].astype(np.int64), len(P['v'])); o = np.argsort(l, kind='stable'); b = np.r_[0, np.flatnonzero(np.diff(l[o])) + 1, len(l)]; fo = np.argsort(l[P['f'][:, 0]], kind='stable'); fb = np.r_[0, np.cumsum(np.bincount(l, weights=None, minlength=n) * 0 + np.bincount(l[P['f'][:, 0]], minlength=n))]; R = []
        for i in range(n):
            k = o[b[i]:b[i + 1]]; y = np.empty(len(l), np.int64) if i == 0 else y; y[k] = np.arange(len(k)); R.append(dict(v=P['v'][k].astype(float), f=y[P['f'][fo[fb[i]:fb[i + 1]]]], tip=int(P['tip'][k[0]]), kok=P['kok'][k].astype(np.float32), kb=P['kb'][k].astype(np.int32), ka=P['ka'][k].astype(np.float32)))
        return R
    a, b = bol(PA), bol(PB); kok = lambda c: c['v'][c['kok'] <= np.quantile(c['kok'], .10) + 1e-6].mean(0); boy = lambda c: np.linalg.norm(c['v'][c['kok'] >= np.quantile(c['kok'], .97) - 1e-6].mean(0) - kok(c)); uz = lambda c: float(koor(kok(c)[None])[0][0]) if kok(c)[2] < -2.2 else -99.
    lb = sorted([c for c in b if c['tip'] == 11 and abs(kok(c)[0]) < .06 and len(c['v']) < 5000], key=lambda c: kok(c)[2]); zb, hb = np.array([kok(c)[2] for c in lb]), np.array([boy(c) for c in lb]); R = [c for c in b if c['tip'] in (10, 12, 14, 15)]; on = [c for c in lb if uz(c) > sc - .02]; R += on; son = min(uz(c) for c in on); bh = gaussian_filter1d(hb, 1.2, mode='nearest')
    yaz('B boyun levhası', len(on), 'son s', round(son, 3)); la = sorted([c for c in a if c['tip'] == 11 and len(c['v']) < 5000], key=lambda c: kok(c)[2]); ha = np.array([boy(c) for c in la]); za = np.array([kok(c)[2] for c in la]); hs = gaussian_filter1d(ha, 1.5, mode='nearest'); say = 0
    for i, c in enumerate(la):
        s = uz(c)
        if s > son - .125: continue  # B'nin levhaları burada
        z = za[i]; hedef = np.interp(z, zb, bh); on_ = 1 - kay(-3.0, -2.0, z); arka = np.interp(z, [-2.2, -1., .8, 2.5, 5., 8., 10.5], [1.03, LEVHA['sirt'], LEVHA['bel'], LEVHA['bel'], LEVHA['kuyruk'], 1.05, 1.]); k = on_ * max(hedef / hs[i], 1.) + (1 - on_) * arka; p0 = kok(c); c['v'] = p0 + (c['v'] - p0) * k * np.array([1 - .25 * (1 - 1 / k), 1, 1])
        if s > -1.7:  # boyun kalınlaştı: levha da yükselir
            w = float(kay(-1.62, sc - .03, s)); dr = w * float(orn(bg['Bl'], np.array([s]), np.array([np.pi - .001]))[0] - orn(bg['Al'], np.array([s]), np.array([np.pi - .001]))[0]); _, t = eksen(np.array([s])); u = np.cross(t[0], [1., 0, 0]); u *= np.sign(u[1]); c['v'] += u * dr
        R.append(c); say += 1
    yaz('A sırt levhası', say); R += [c for c in a if (c['tip'] == 11 and len(c['v']) >= 5000) or c['tip'] == 13]; o = 0; Q = {k: [] for k in ('v', 'f', 'tip', 'kok', 'kb', 'ka', 'no')}
    for i, c in enumerate(R): n = len(c['v']); Q['v'].append(c['v']); Q['f'].append(c['f'] + o); Q['tip'].append(np.full(n, c['tip'], np.int32)); Q['kok'].append(c['kok']); Q['kb'].append(c['kb']); Q['ka'].append(c['ka'] / c['ka'].sum(1, keepdims=True)); Q['no'].append(np.full(n, i, np.int32)); o += n
    Q = {k: np.concatenate(x) for k, x in Q.items()}; Q['v'] = Q['v'].astype(np.float32); Q['f'] = Q['f'].astype(np.int32); yaz('parça', len(R), 'tür', np.unique([c['tip'] for c in R], return_counts=True)); return Q
if __name__ == '__main__':
    v, f, Dd, bg = birlestir(); p = parcalar(bg); ad = sys.argv[sys.argv.index('--kaydet') + 1] if '--kaydet' in sys.argv else 'ham'
    assert np.isfinite(p['v']).all() and np.isfinite(v).all(), 'bozuk sayı'
    if bg['acik']: yaz('UYARI: deri kapalı değil')
    kaydet(D + ad + '.npz', v=v, f=f, tur='govde', **Dd); kaydet(D + ad + '_parca.npz', tur='boynuz', **p); yaz('BİTTİ')
