"""Sert parçaların az üçgenli halleri: halkalardan yeniden kurulur (boynuz, diş, tırnak, dil tüp; sırt levhası iki yüzlü bıçak; göz küresi). Her parça kendi UV adalarını metre cinsinden taşır.
python parcalar.py -> S/ejder/ag/parca.npz : v f uv0(ada içi, m) ada n kb ka bolge no gor(yoğunluk çarpanı)"""
import sys, numpy as np; from ortak import *
BOLGE = {10: 2, 11: 3, 12: 4, 13: 5, 14: 6, 15: 7}
def halkala(v, kok):
    """kok değeri aynı olan köşeler bir halkadır; dönüş: [(t, sıralı indisler)], uç noktası."""
    u, ters = np.unique(np.round(kok, 6), return_inverse=True); L = []
    for i in range(len(u)):
        k = np.nonzero(ters == i)[0]
        if len(k) < 5: continue
        L.append([u[i], k])
    m = np.bincount([len(k) for _, k in L]).argmax(); L = [[t, k if len(k) == m else k[:m]] for t, k in L if len(k) >= m]  # ilk ve son halkada kapak merkezi de vardır
    def cevre(k): p = v[k]; return np.linalg.norm(p - np.roll(p, 1, 0), axis=1).sum()
    n = m // 2 + 1; sira = np.r_[np.arange(n), np.arange(n, m)[::-1]]; k = L[len(L) // 2][1]
    if cevre(k[sira]) < cevre(k) * .8: L = [[t, k[sira]] for t, k in L]
    return L
def egri_sec(C, r, K, ilk=0):
    """Eksen + yarıçap eğrisinde en büyük sapmayı veren K halka (Douglas-Peucker açgözlü)."""
    Q = np.concatenate([C, r[:, None]], 1); s = [ilk, len(C) - 1]
    while len(s) < K:
        s.sort(); en = (-1, None)
        for a, b in zip(s[:-1], s[1:]):
            if b - a < 2: continue
            w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C[a:b + 1], axis=0), axis=1))]; t = (w / max(w[-1], 1e-9))[:, None]; e = np.linalg.norm(Q[a:b + 1] - (Q[a] * (1 - t) + Q[b] * t), axis=1) + w[-1] * .012 * np.minimum(t, 1 - t)[:, 0]; j = int(e.argmax())
            if e[j] > en[0]: en = (e[j], a + j)
        if en[1] is None: break
        s.append(en[1])
    return sorted(s)
class Torba:
    def __init__(s): s.v, s.f, s.uv, s.ada, s.n, s.kb, s.ka, s.bo, s.no, s.yo, s.k, s.na = [], [], [], [], [], [], [], [], [], [], 0, 0; s.duz = [[], [], []]
    def ekle(s, v, f, uv, ada, n, kb, ka, bolge, no, yog, duz=()):
        for i, q in enumerate(duz):
            if len(q): s.duz[i].append(np.asarray(q, np.int64) + s.k)
        s._ekle(v, f, uv, ada, n, kb, ka, bolge, no, yog)
    def _ekle(s, v, f, uv, ada, n, kb, ka, bolge, no, yog): s.v.append(v); s.f.append(np.asarray(f, np.int64) + s.k); s.uv.append(uv); s.ada.append(ada + s.na); s.n.append(n); m = len(v); s.kb.append(np.broadcast_to(kb, (m, 4))); s.ka.append(np.broadcast_to(ka, (m, 4))); s.bo.append(np.full(m, bolge)); s.no.append(np.full(m, no)); s.yo.append(np.full(m, yog)); s.k += m; s.na += int(ada.max()) + 1
def tup(P, uc, dikis):
    """P (K,M,3) halkalar + uç -> ağ; dikis: dikişin sütunu. UV: çevre x boy (m), dikişte köşe çift."""
    K_, M = P.shape[:2]; P = np.roll(P, -dikis, 1); C = P.mean(1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; su = s[-1] + np.linalg.norm(uc - C[-1]); V, UV = [], []
    for i in range(K_):
        R = np.concatenate([P[i], P[i, :1]]); w = np.r_[0, np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=1))]; V.append(R); UV.append(np.stack([w - w[-1] / 2, np.full(M + 1, s[i])], 1))
    V = np.concatenate(V); UV = np.concatenate(UV); F = []
    for i in range(K_ - 1):
        for j in range(M): a, b, c, d = i * (M + 1) + j, i * (M + 1) + j + 1, (i + 1) * (M + 1) + j, (i + 1) * (M + 1) + j + 1; F += [(a, b, d), (a, d, c)] if np.linalg.norm(V[a] - V[d]) <= np.linalg.norm(V[b] - V[c]) else [(a, b, c), (b, d, c)]
    n0 = len(V); son = UV[-(M + 1):, 0]; V = np.concatenate([V, np.repeat(uc[None], M, 0)]); UV = np.concatenate([UV, np.stack([(son[:-1] + son[1:]) / 2 * .5, np.full(M, su)], 1)])  # uç: her dilime ayrı köşe
    for j in range(M): a = (K_ - 1) * (M + 1) + j; F.append((a, a + 1, n0 + j))
    return V, np.array(F), UV, np.concatenate([np.repeat(np.arange(K_), M + 1) * 0, np.zeros(M, int)])
def seyrek_tup(K_, M, R, C):
    """Aynı köşelerden seyrek tüp: R halka, C sütun indisleri (0 ve M dahil)."""
    F = []
    for a, b in zip(R[:-1], R[1:]):
        for p, q in zip(C[:-1], C[1:]): i, j, k, l = a * (M + 1) + p, a * (M + 1) + q, b * (M + 1) + p, b * (M + 1) + q; F += [(i, j, l), (i, l, k)]
    for p, q in zip(C[:-1], C[1:]): F.append((R[-1] * (M + 1) + p, R[-1] * (M + 1) + q, K_ * (M + 1) + (p + q) // 2))
    return F
def seyrek_levha(K_, M, R, C, n0):
    F = []
    for a, b in zip(R[:-1], R[1:]):
        for p, q in zip(C[:-1], C[1:]): i, j, k, l = n0 + a * M + p, n0 + a * M + q, n0 + b * M + p, n0 + b * M + q; F += [(i, j, l), (i, l, k)]
    for p, q in zip(C[:-1], C[1:]): F.append((n0 + R[-1] * M + p, n0 + R[-1] * M + q, n0 + K_ * M + min((p + q) // 2, M - 2)))
    return F
def bol_es(n, k): return sorted(set(np.round(np.linspace(0, n, k + 1)).astype(int).tolist()))
def yonlu(V, F, m):
    a, b, c = V[F[:, 0]] - m, V[F[:, 1]] - m, V[F[:, 2]] - m; return F if (a * np.cross(b, c)).sum() > 0 else F[:, ::-1]
def ort_normal(V, F): _, g = np.unique(np.round(V, 6), axis=0, return_inverse=True); return normal(V, F, g.ravel())
def levha(L, v, uc, sec, yan, duzey_sec):
    """Bıçak: ön kenar, arka kenar, iki yüz. yan: yüzde orta sütunların kiriş oranları. İki yüz ayrı ada, kenarda normal ayrılır."""
    m = v[L[0][1]].mean(0); C = np.array([v[k].mean(0) for _, k in L]); T = bir(np.gradient(C, axis=0)); X = np.array([1., 0, 0]); O, A = [], []
    for i in sec:
        p = v[L[i][1]]; e = bir(np.cross(T[i], X)); e = e * np.sign(e[2] + 1e-9); s = (p - C[i]) @ e; x = p[:, 0]; a, b = int(s.argmin()), int(s.argmax()); k = len(p); y1 = [(a + j) % k for j in range((b - a) % k + 1)]; y2 = [(a - j) % k for j in range((a - b) % k + 1)]; r = []
        for y in (y1, y2):
            q = (s[y] - s[a]) / max(s[b] - s[a], 1e-9); r.append(np.stack([np.array([np.interp(t, np.maximum.accumulate(q), p[y][:, c]) for c in range(3)]) for t in yan]))
        if r[0][:, 0].mean() < r[1][:, 0].mean(): r = r[::-1]
        O.append((p[a], r[0], r[1], p[b]))
    cik = []; bayrak = []
    for yuz in (0, 1):
        S = np.array([np.concatenate([o[0][None], o[1 + yuz], o[3][None]]) for o in O]); K_, M = S.shape[:2]; V = np.concatenate([S.reshape(-1, 3), np.repeat(uc[None], M - 1, 0)]); F = []
        for i in range(K_ - 1):
            for j in range(M - 1): a, b, c, d = i * M + j, i * M + j + 1, (i + 1) * M + j, (i + 1) * M + j + 1; F += [(a, b, d), (a, d, c)] if np.linalg.norm(V[a] - V[d]) <= np.linalg.norm(V[b] - V[c]) else [(a, b, c), (b, d, c)]
        for j in range(M - 1): a = (K_ - 1) * M + j; F.append((a, a + 1, K_ * M + j))
        F = np.array(F); nn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).sum(0); cev = (nn[0] > 0) != (yuz == 0); F = F[:, ::-1] if cev else F; bayrak.append((cev, K_, M)); UV = V[:, [2, 1]] * [1 if yuz == 0 else -1, -1]; UV = UV + np.stack([np.zeros(len(V)), np.zeros(len(V))], 1); cik.append((V, F, UV))
    V = np.concatenate([c[0] for c in cik]); F = np.concatenate([cik[0][1], cik[1][1] + len(cik[0][0])]); UV = np.concatenate([c[2] for c in cik]); ada = np.r_[np.zeros(len(cik[0][0]), int), np.ones(len(cik[1][0]), int)]
    # yüz normali: kenarda ayrık, yüz içinde yumuşak; ön/arka kenar köşesi yüzünkiyle ortalamanın arası
    n = np.concatenate([ort_normal(c[0], c[1]) for c in cik]); D = [[], [], []]
    for (cev, K_, M), n0 in zip(bayrak, (0, len(cik[0][0]))):
        for i, (r, c) in enumerate(duzey_sec(K_, M)):
            if r is None: continue
            q = np.array(seyrek_levha(K_, M, r, c, n0)); D[i].append(q[:, ::-1] if cev else q)
    return V, F, UV, ada, n, [np.concatenate(q) if q else [] for q in D]
def yaprak(L, v, uc, ilk, K_, yan, duzey_sec):
    """Kuyruk yaprağı: yatık, ince, dış kenarı tırtıklı. Sütunlar: iç kenar, yan oranları, dış kenar; halkalar dış kenarın girinti çıkıntısına göre seçilir. Üst ve alt yüz ayrı ada; UV yaprağın kendi düzleminde gerçek en x boy (m)."""
    C = np.array([v[k].mean(0) for _, k in L]); A = v - v.mean(0); ez = bir(C[-1] - C[ilk]); A = A - (A @ ez)[:, None] * ez; ex = np.linalg.svd(A, full_matrices=False)[2][0]; ex = ex * np.sign(ex[0] * v[:, 0].mean()); n_ = bir(np.cross(ez, ex)); n_ = n_ * np.sign(n_[1]); ey = np.cross(n_, ex)
    def kenar(k): s = (v[k] - v.mean(0)) @ ex; return int(s.argmin()), int(s.argmax())
    ab = [kenar(k) for _, k in L]; dis = np.array([v[k][b] for (_, k), (a, b) in zip(L, ab)]); ic = np.array([v[k][a] for (_, k), (a, b) in zip(L, ab)]); O = []
    for i in egri_sec(dis, np.linalg.norm(dis - ic, axis=1), K_, ilk)[:-1]:
        p = v[L[i][1]]; a, b = ab[i]; k = len(p); s = p @ ex; r = []
        for y in ([(a + j) % k for j in range((b - a) % k + 1)], [(a - j) % k for j in range((a - b) % k + 1)]): q = np.maximum.accumulate((s[y] - s[a]) / max(s[b] - s[a], 1e-9)); r.append(np.stack([np.array([np.interp(t, q, p[y][:, c]) for c in range(3)]) for t in yan]))
        if ((r[0] - r[1]) @ n_).mean() < 0: r = r[::-1]
        O.append((p[a], r[0], r[1], p[b]))
    cik = []; D = [[], [], []]; n0 = 0
    for yuz in (0, 1):
        S = np.array([np.concatenate([o[0][None], o[1 + yuz], o[3][None]]) for o in O]); K_, M = S.shape[:2]; V = np.concatenate([S.reshape(-1, 3), np.repeat(uc[None], M - 1, 0)]); F = []
        for i in range(K_ - 1):
            for j in range(M - 1): a, b, c, d = i * M + j, i * M + j + 1, (i + 1) * M + j, (i + 1) * M + j + 1; F += [(a, b, d), (a, d, c)] if np.linalg.norm(V[a] - V[d]) <= np.linalg.norm(V[b] - V[c]) else [(a, b, c), (b, d, c)]
        F = np.array(F + [((K_ - 1) * M + j, (K_ - 1) * M + j + 1, K_ * M + j) for j in range(M - 1)]); cev = (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]).sum(0) @ n_ > 0) != (yuz == 0); F = F[:, ::-1] if cev else F; UV = np.stack([V @ ex * (1 if yuz == 0 else -1), V @ ey], 1); UV[-(M - 1):, 0] += (np.arange(M - 1) - (M - 2) / 2) * .002; cik.append((V, F + n0, UV, ort_normal(V, F), np.full(len(V), yuz)))
        for i, (r, c) in enumerate(duzey_sec(K_, M)): q = np.array(seyrek_levha(K_, M, r, c, n0)); D[i].append(q[:, ::-1] if cev else q)
        n0 += len(V)
    V, F, UV, n, ada = [np.concatenate(q) for q in zip(*cik)]; return V, F, UV, ada, n, [np.concatenate(q) for q in D]
def goz(L, v, merkez, S):
    """Göz: ön yarı küre + biraz arkası; UV bakış ekseni çevresinde açılır (merkez .5: göz bebeği)."""
    t = np.array([x for x, _ in L]); hal = [np.abs(t - x).argmin() for x in (.05, .10, .16, .23, .31, .40, .52)]; M = 12; P = np.array([v[L[i][1]][(np.arange(M) * len(L[i][1])) // M] for i in hal]); uc = v[np.argmin(np.abs(0 - np.array([0])))]; return P
def yap(yol=None):
    d = np.load(yol or CIK + 'ham_parca.npz'); V, F, NOO, TP, KO = d['v'].astype(float), d['f'], d['no'], d['tip'], d['kok']; g = np.load(CIK + 'ham.npz'); from scipy.spatial import cKDTree; gn = normal(g['v'], g['f']); ag = cKDTree(g['v']); T = Torba(); say = {}
    for no in np.unique(NOO):
        idx = np.nonzero(NOO == no)[0]; v, kok, tip = V[idx], KO[idx], int(TP[idx[0]]); W = yogun(d['kb'][idx], d['ka'][idx]).mean(0, keepdims=True); kb, ka = agirlik4(W); L = halkala(v, kok); C = np.array([v[k].mean(0) for _, k in L]); boy = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); r = np.array([np.linalg.norm(v[k] - v[k].mean(0), axis=1).mean() for _, k in L]); uc = v[kok.argmax()]
        def derinlik(p): u, i = ag.query(p); return ((p - g['v'][i]) * gn[i]).sum(1)  # + dışarıda
        if tip != 15 and tip != 14:  # derinin iyice altında kalan halkaları at
            dr = np.array([derinlik(v[k]).max() for _, k in L]); pay = .012 if tip == 12 else .03 if tip in (11, 13) else .035; ic = np.nonzero(dr > -pay)[0]; ilk = max(int(ic[0]) - 1, 0) if len(ic) else 0
        else: ilk = 0
        yog = 1.
        if tip == 11 and boy > 1.2:  # kuyruk yaprağı
            R = yaprak(L, v, uc, ilk, 19, (.18, .48, .80), lambda K, M: [(bol_es(K - 1, 9), [0, 2, M - 1]), (bol_es(K - 1, 4), [0, M - 1]), ([0, K // 2], [0, M - 1])]); yog = 1.65  # oyunda kameraya en yakın yer
        elif tip == 11:
            K_ = 6 if boy > .42 else 5 if boy > .26 else 4 if boy > .17 else 3; sec = egri_sec(C, r * 1.5, K_, ilk); bu = boy > .42; or_ = boy > .26; R = levha(L, v, uc, sec[:-1], (.30, .72) if bu else (.5,), lambda K, M: [(bol_es(K - 1, 2 if bu else 1), [0, 1, M - 1] if or_ else [0, M - 1]), ([0, K // 2] if bu else [0], [0, M - 1]) if or_ else ([0], [0, M - 1]) if boy > .15 and no % 2 == 0 else (None, None), ([0], [0, M - 1]) if bu else (None, None)]); yog = 1.1
        elif tip == 15:
            t = np.array([x for x, _ in L]); hal = [int(np.abs(t - x).argmin()) for x in (.54, .42, .325, .245, .17, .10, .045)]; M = 14; P = np.array([v[L[i][1]][(np.arange(M) * len(L[i][1])) // M] for i in hal]); uc = v[kok.argmin()]; m = v.mean(0); y = bir(uc - m); ph = np.array([np.arccos(np.clip(bir(p - m) @ y, -1, 1)) for p in P]); sag = bir(np.cross([0, 1, 0], y)); yuk = np.cross(y, sag); A_ = np.array([np.arctan2((p - m) @ yuk, (p - m) @ sag) for p in P]); rad = np.linalg.norm(uc - m)
            VV = np.concatenate([P.reshape(-1, 3), uc[None]]); UV = np.concatenate([np.stack([ph * np.cos(A_), ph * np.sin(A_)], -1).reshape(-1, 2) * rad, [[0, 0]]]); FF = []
            for i in range(len(P) - 1):
                for j in range(M): a, b, c, e = i * M + j, i * M + (j + 1) % M, (i + 1) * M + j, (i + 1) * M + (j + 1) % M; FF += [(a, b, e), (a, e, c)]
            FF += [((len(P) - 1) * M + j, (len(P) - 1) * M + (j + 1) % M, len(VV) - 1) for j in range(M)]; F0 = np.array(FF); FF = yonlu(VV, F0, m); cev = FF[0, 0] != F0[0, 0]; k0 = len(VV) - 1
            def gz(r, c): q = [x for a, b in zip(r[:-1], r[1:]) for p, w in zip(c, c[1:] + c[:1]) for x in ((a * M + p, a * M + w, b * M + w), (a * M + p, b * M + w, b * M + p))] + [(r[-1] * M + p, r[-1] * M + w, k0) for p, w in zip(c, c[1:] + c[:1])]; q = np.array(q); return q[:, ::-1] if cev else q
            R = (VV, FF, UV, np.zeros(len(VV), int), normal(VV, FF), [gz([0, 2, 4], list(range(0, M, 2))), gz([1, 3], [0, 3, 5, 7, 10, 12]), []]); yog = 1.5
        else:
            if tip == 10: K_, M = (22, 10) if boy > 1.2 else (9, 8)
            elif tip == 12: K_, M = (4, 7) if boy > .13 else (3, 6) if boy > .07 else (3, 5)
            elif tip == 13: K_, M = 6, 8
            else: K_, M = 11, 10
            sec = egri_sec(C, r * (2.5 if tip == 10 else 1.5), K_, ilk)[:-1]; n = len(L[0][1]); P = np.array([v[L[i][1]][np.round(np.arange(M) * n / M).astype(int) % n] for i in sec]); al = P[:2].mean(0)
            dik = int(al[:, 1].argmin()) if tip in (10, 13, 14) else int(((al - al.mean(0)) @ np.array([-np.sign(al[:, 0].mean()), 0, 0])).argmax()); VV, F0, UV, ad = tup(P, uc, dik); FF = yonlu(VV, F0, C.mean(0)); cev = FF[0, 0] != F0[0, 0]; K_ = len(P)
            sv = {10: [(bol_es(K_ - 1, 8 if boy > 1.2 else 3), bol_es(M, 5 if boy > 1.2 else 4)), (bol_es(K_ - 1, 3 if boy > 1.2 else 1), bol_es(M, 3)), ([0], bol_es(M, 3)) if boy > 1.2 else None], 12: [(bol_es(K_ - 1, 1), bol_es(M, 4)) if boy > .088 else None, None, None], 13: [([0, 1, K_ // 2, K_ - 1], bol_es(M, 4)), ([1], bol_es(M, 3)), None], 14: [(bol_es(K_ - 1, 3), bol_es(M, 4)), None, None]}[tip]; D = []
            for q in sv: q = np.array(seyrek_tup(K_, M, *q)) if q else np.zeros((0, 3), int); D.append(q[:, ::-1] if cev and len(q) else q)
            R = (VV, FF, UV, ad, ort_normal(VV, FF), D); yog = {10: 1.1, 12: 1.8, 13: 1.2, 14: 1.3}[tip]
        T.ekle(*R[:5], kb, ka, BOLGE[tip], no, yog, R[5]); say[tip] = say.get(tip, 0) + len(R[1])
    print('parça üçgenleri', say, 'toplam', sum(say.values()), 'düzeyler', [sum(map(len, q)) for q in T.duz]); return dict(v=np.concatenate(T.v), f=np.concatenate(T.f), uv0=np.concatenate(T.uv), ada=np.concatenate(T.ada), n=np.concatenate(T.n), kb=np.concatenate(T.kb), ka=np.concatenate(T.ka), bolge=np.concatenate(T.bo), no=np.concatenate(T.no), yog=np.concatenate(T.yo), **{f'f{i + 1}': np.concatenate(q) for i, q in enumerate(T.duz)})
if __name__ == '__main__':
    p = yap(); np.savez(IS + 'parca.npz', **p)
    if '--resim' not in sys.argv: sys.exit()
    import gor; q = [dict(v=p['v'], f=p['f'], n=p['n'], tel='--tel' in sys.argv)]
    if '--deri' in sys.argv: g = np.load(IS + 'hazir.npz'); q.append(dict(v=g['v'], f=g['f'], renk='koyu'))
    [gor.ciz(IS + f'p{i + 2}.png', [dict(v=p['v'], f=p[f'f{i + 1}'], n=p['n'], tel=True), *q[1:]], ['kafa', 'boyunust', 'kuyruk', 'onayak'], en=600) for i in range(3)]; gor.ciz(IS + 'p1.png', q, ['kafa', 'boyunust', 'sirt', 'kuyruk', 'agizon', 'onayak'], en=900)
