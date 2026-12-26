"""Pulları oyun ağının dokularına pişirir: dusuk.npz + yuksek.npz + yuksek_parca.npz -> veri/ejder_govde_renk|normal|ek.png (+ öteki renkler).
Işınlar düşük ağdan, düz kafes normalinden atılır; deri deriye, her boynuz/levha/diş kendi eşine çarpar. İçeride --ss kat sık, sonra süzülür.
python pisir.py [--boy 2048] [--ss 2] [--giris yuksek] [--dusuk dusuk] [--klasor veri] [--renkler] [--ao 256] [--boya]   (--boya: isabetler kayıttan, yalnız renk resimleri)"""
from ortak import *
import numba as nb, cv2, pul as P
from scipy.ndimage import distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
al = lambda ad, y: sys.argv[sys.argv.index(ad) + 1] if ad in sys.argv else y
@nb.njit(cache=True, fastmath=True)
def tara(uv, f, W, H):  # uv uzayında üçgen no ve payları (satır 0 = v 0)
    I = np.full((H, W), -1, np.int32); B = np.zeros((H, W, 2), np.float32); E = np.full((H, W), -1e9, np.float32)
    for t in range(len(f)):
        x0, y0 = uv[f[t, 0], 0] * W, uv[f[t, 0], 1] * H; x1, y1 = uv[f[t, 1], 0] * W, uv[f[t, 1], 1] * H; x2, y2 = uv[f[t, 2], 0] * W, uv[f[t, 2], 1] * H; ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if abs(ar) < 1e-9: continue
        L = max(np.hypot(x1 - x0, y1 - y0), np.hypot(x2 - x1, y2 - y1), np.hypot(x0 - x2, y0 - y2)); pay = -.75 * L / abs(ar)  # kıyıda yarım piksel taşma: ince üçgen kaçmasın
        for y in range(max(int(np.floor(min(y0, y1, y2) - 1)), 0), min(int(np.ceil(max(y0, y1, y2) + 1)), H - 1) + 1):
            for x in range(max(int(np.floor(min(x0, x1, x2) - 1)), 0), min(int(np.ceil(max(x0, x1, x2) + 1)), W - 1) + 1):
                px, py = x + .5, y + .5; b = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) / ar; c = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) / ar; e = min(b, c, 1 - b - c)
                if e > pay and e > E[y, x]: E[y, x] = e if e < 0 else 1.; I[y, x] = t; B[y, x, 0] = b; B[y, x, 1] = c
    return I, B
@nb.njit(cache=True, fastmath=True, parallel=True)
def kar3(A, f, b, c):  # üçgen payıyla ara değer
    r = np.empty((len(f), A.shape[1]), np.float32)
    for i in nb.prange(len(f)):
        a = 1 - b[i] - c[i]
        for k in range(A.shape[1]): r[i, k] = a * A[f[i, 0], k] + b[i] * A[f[i, 1], k] + c[i] * A[f[i, 2], k]
    return r
def bil(f, n): return connected_components(coo_matrix((np.ones(2 * len(f), np.int8), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (n, n)), directed=False)[1]
def isinla(o0, n, I, dis, ic):
    """Kafesten içeri ilk isabet; o0: düşük yüzey noktası, n: düz normal, dis/ic: kafes payları (m). Döner: üçgen (yoksa -1), u, v"""
    R = np.full(len(o0), -1, np.int64); U = np.zeros(len(o0), np.float32); V = U.copy()
    for a in range(0, len(o0), 1_000_000): s = slice(a, a + 1_000_000); R[s], _, U[s], V[s] = I.at(o0[s] + n[s] * dis[s, None], -n[s], dis[s] + ic[s])
    return R, U, V
srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
y8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
def yazr(yol, x): g_ = yol + '.yaz.png'; cv2.imwrite(g_, x[..., ::-1]); os.replace(g_, yol); yaz(os.path.basename(yol), x.shape[0], round(os.path.getsize(yol) / 1024), 'KB')
def doldur(a, w, pay=10):
    """Adaların dışı: önce en yakın renk (pay piksel), ötesi giderek yumuşayan ortalama (uzak düzeyler ve küçültülmüş dokular boşluğa basınca çizgi görmesin)"""
    if a.ndim == 2: return doldur(a[..., None], w, pay)[..., 0]
    u, ii = distance_transform_edt(~w, return_indices=True); y = a[ii[0], ii[1]]; P_, W_ = [np.where(w[..., None], a, 0).astype(np.float32)], [w.astype(np.float32)]; r = lambda x: x.reshape(x.shape[0] // 2, 2, x.shape[1] // 2, 2, x.shape[2]).mean((1, 3))
    while P_[-1].shape[0] > 4: P_.append(r(P_[-1])); W_.append(r(W_[-1][..., None])[..., 0])
    z = P_[-1] / np.maximum(W_[-1], 1e-6)[..., None]
    for p, q in zip(P_[-2::-1], W_[-2::-1]): z = cv2.resize(z, (p.shape[1], p.shape[0]), interpolation=cv2.INTER_LINEAR).reshape(p.shape); k = np.clip(q * 1.5, 0, 1)[..., None]; z = z * (1 - k) + k * p / np.maximum(q, 1e-6)[..., None]
    k = np.clip((u - pay) / 14, 0, 1)[..., None]; return y * (1 - k) + z * k
class Suz:
    """ss x ss kutu süzgeci (doluluk payıyla), hafif keskinleştirme, adaların dışını doldurma"""
    def __init__(s, W, boy, yy, xx): s.W, s.b, s.ss, s.yy, s.xx = W, boy, W // boy, yy, xx; w = np.zeros((W, W), np.float32); w[yy, xx] = 1; s.w = s._k(w[..., None])[..., 0]; s.dolu = s.w > 0; s.tam = cv2.erode((s.w > .99).astype(np.uint8), np.ones((5, 5))) > 0
    def _k(s, a): return a.reshape(s.b, s.ss, s.b, s.ss, -1).mean((1, 3))
    def __call__(s, x, kes=0.):
        A = np.zeros((s.W, s.W, x.shape[1]), np.float32); A[s.yy, s.xx] = x; r = s._k(A) / np.maximum(s.w, 1e-6)[..., None]
        if kes: u = cv2.GaussianBlur(r, (0, 0), 1.0).reshape(r.shape); u2 = cv2.GaussianBlur(r, (0, 0), 1.0); lo = cv2.erode(r, np.ones((3, 3))).reshape(r.shape); hi = cv2.dilate(r, np.ones((3, 3))).reshape(r.shape); r = np.where(s.tam[..., None], np.clip(r + kes * (r - u), lo, hi), r)
        return r
    def yay(s, a): return doldur(a, s.dolu)
def isabet(d, g, q, W):
    """Her doku noktası için yüksek ağdaki isabet: birleşik köşe dizini (deri, sonra parçalar) ve payları"""
    v = d['v'].astype(np.float32); f = d['f'].astype(np.int64); bo = d['bolge'].astype(int); nq = lambda a: birim(np.round(birim(a.astype(float)) * 127) / 127).astype(np.float32); n = nq(d['n']); tg = nq(d['teg'][:, :3]); sg = np.where(d['teg'][:, 3] < 0, -1., 1.).astype(np.float32)  # oyundaki bayt yuvarlaması
    I, B = tara(d['uv'].astype(np.float64), f, W, W); dolu = I >= 0; yy, xx = np.nonzero(dolu); t = I[dolu]; b, c = B[dolu][:, 0], B[dolu][:, 1]; ft = f[t]; bc = np.clip(np.stack([1 - b - c, b, c], 1), 0, 1); bc /= bc.sum(1, keepdims=True); b, c = bc[:, 1], bc[:, 2]; Pz, N = kar3(v, ft, b, c), birim(kar3(n, ft, b, c)); yaz('uv dolu', round(dolu.mean() * 100, 1), '% nokta', len(t))
    _, bir_ = np.unique(np.round(v.astype(float) * 5e3).astype(np.int64), axis=0, return_inverse=True); bir_ = bir_.ravel(); lp = bil(bir_[f], bir_.max() + 1)[bir_]  # aynı yerdeki köşeler tek: dikişin iki yanı aynı parça
    # kafes payı: karşıdaki kendi yüzeyine yarı yoldan uzağa çıkma (parmak arası, ağız içi)
    Id = Isin(v, f); no, uz, _, _ = Id.at(v + n * .004, n, .25); on = np.where(no >= 0, uz, .25); no, uz, _, _ = Id.at(v - n * .004, -n, .25); ar = np.where(no >= 0, uz, .25); kom = np.zeros(len(v)) + 9; np.minimum.at(kom, f.ravel(), on[f][:, [1, 2, 0]].ravel()); on = np.minimum(on, kom)
    pr_ = np.isin(bo, (2, 3, 4, 5, 7)); dis = np.where(pr_, .022, np.minimum(.034, .42 * on + .002)).astype(np.float32); ic = np.where(pr_, np.minimum(.030, .60 * ar + .006), np.minimum(.050, .48 * ar + .004)).astype(np.float32); D2 = kar3(np.stack([dis, ic], 1), ft, b, c)
    M = len(t); K = np.zeros((M, 3), np.int32); U = np.zeros(M, np.float32); Vv = U.copy(); iska = [0, 0]; n0 = len(g['v']); yd = np.zeros(M, bool)
    def al_(hv, hf, nn, I_, k, kay_, no_=None):  # k: nokta dizini
        dd = D2[k]; r, u, w = isinla(Pz[k], N[k], I_, dd[:, 0], dd[:, 1]); ff = hf[np.maximum(r, 0)]; bad = r < 0
        if bad.any(): r2, u2, w2 = isinla(Pz[k][bad], N[k][bad], I_, dd[bad, 0] * 2.2, dd[bad, 1] * 2.2); i = np.flatnonzero(bad)[r2 >= 0]; ff[i] = hf[r2[r2 >= 0]]; u[i] = u2[r2 >= 0]; w[i] = w2[r2 >= 0]; bad[i] = False
        bad |= (kar3(nn, ff, u, w) * N[k]).sum(1) < -.25
        if bad.any():  # en yakın köşe (normali uyan)
            i = np.flatnonzero(bad); iska[0] += len(i); yd[k[i]] = True; _, j = cKDTree(hv).query(Pz[k][i], k=12, workers=3); uy = (nn[j] * N[k][i][:, None]).sum(2) > .2; j = j[np.arange(len(i)), uy.argmax(1)]; ff[i] = j[:, None]; u[i] = 0; w[i] = 0
        iska[1] += len(k); K[k] = (ff if no_ is None else no_[ff]) + kay_; U[k] = u; Vv[k] = w
    TIP = {2: 10, 3: 11, 4: 12, 5: 13, 6: 14, 7: 15}; ql = bil(q['f'].astype(np.int64), len(q['v'])); m = ql.max() + 1; qt = np.zeros(m, int); qt[ql] = q['tip']; qo = np.stack([np.bincount(ql, q['v'][:, k], m) for k in range(3)], 1) / np.bincount(ql, minlength=m)[:, None]; enk = np.full((m, 3), 9e9); enb = -enk; np.minimum.at(enk, ql, q['v']); np.maximum.at(enb, ql, q['v']); qb = np.linalg.norm(enb - enk, axis=1)
    say = np.bincount(lp); L = np.flatnonzero(say); lo = {}; deri = np.zeros(len(say), bool)
    for l in L:  # deri mi parça mı: düşük parça başına
        k = np.flatnonzero(lp == l); r = np.bincount(bo[k]).argmax(); x = v[k]; mr = x.mean(0); by = np.linalg.norm(np.ptp(x, axis=0))
        if r in (0, 1, 8) or (r == 6 and by > 1.6): deri[l] = True; continue
        a = np.flatnonzero(qt == TIP[r])
        if len(a) == 0: deri[l] = True; continue
        j = a[np.argmin(np.linalg.norm(qo[a] - (x.min(0) + x.max(0)) / 2, axis=1) + np.abs(qb[a] - by))]; es = np.linalg.norm(qo[j] - mr) < .5 * by + .02 and .55 < by / qb[j] < 1.8
        if r == 6 and not es: deri[l] = True; continue
        lo[l] = (j,) if es else tuple(a[(enk[a] < x.max(0) + .02).all(1) & (enb[a] > x.min(0) - .02).all(1)]) or tuple(a)
    lt = lp[ft[:, 0]]; yaz('düşük parça', len(L), 'deri', int(deri.sum()), 'eşleşen', len(lo), 'çoklu', sum(len(x) > 1 for x in lo.values()))
    gn = P.normaller(g['v'], g['f']); al_(g['v'], g['f'], gn, Isin(g['v'], g['f']), np.flatnonzero(deri[lt]), 0); yaz('deri pişti, en yakına düşen', iska); qn = P.normaller(q['v'], q['f']); qf = ql[q['f'][:, 0]]; s = np.argsort(lt, kind='stable'); bas = np.searchsorted(lt[s], np.arange(len(say) + 1)); fs = np.argsort(qf, kind='stable'); fb = np.searchsorted(qf[fs], np.arange(m + 1)); goz = np.zeros(M, np.int8); gu = np.zeros((M, 3), np.float32)
    for l, js in lo.items():
        k = s[bas[l]:bas[l + 1]]
        if len(k) == 0: continue
        fi = np.concatenate([fs[fb[j]:fb[j + 1]] for j in js]); u_, y_ = np.unique(q['f'][fi], return_inverse=True); hv, hf = q['v'][u_], y_.reshape(-1, 3); al_(hv, hf, qn[u_], Isin(hv, hf), k, n0, u_)
        if bo[ft[k[0], 0]] == 7: o = hv.mean(0); goz[k] = 1 if o[0] > 0 else -1; gu[k] = birim(Pz[k] - o)  # göz küresi: iris nokta başına çizilir
    yaz('parçalar pişti, en yakına düşen', iska); T_ = kar3(tg, ft, b, c); T_ = birim(T_ - N * (T_ * N).sum(1, keepdims=True)); Bt = np.cross(N, T_) * sg[ft[:, 0]][:, None]
    nh = birim(kar3(np.concatenate([gn, qn]), K, U, Vv)); nh[goz != 0] = N[goz != 0]; nt = birim(np.stack([(nh * T_).sum(1), (nh * Bt).sum(1), np.maximum((nh * N).sum(1), .10)], 1)); return dict(yy=yy.astype(np.int16), xx=xx.astype(np.int16), K=K, U=U, V=Vv, goz=goz, gu=gu, W=W, yd=yd, bol=bo[ft[:, 0]].astype(np.int8)), nt, (t, b, c)
def mat(x):
    """Pürüz: deri pulları daha mat (yalayan alçak güneş sırtı bozartmasın), ağız içi, boynuz, pençe, diş olduğu gibi"""
    p = x['puruz'].astype(np.float32); return np.where(x['tip'] == 2, p, np.clip(.40 + .66 * p, 0, .95)) if x['tip'].max() < 10 else np.where(x['tip'] == 11, np.clip(.30 + .70 * p, 0, .95), p)
def renkle(H, g, q, ad, S_):
    a = 'renk' if ad == 'kizil' else 'renk_' + ad; r = kar3(np.concatenate([g[a], q[a]]).astype(np.float32), H['K'], H['U'], H['V']); k = H['goz'] != 0
    oy = kar3(np.concatenate([g['oyuk'], q['oyuk']])[:, None].astype(np.float32), H['K'], H['U'], H['V']); r *= 1 + .45 * oy * (oy > 0)  # aralar kan kızılı kalsın: gölgelendirici oyuğu ayrıca koyultur
    if k.any(): import renkler; renkler.kur(P, ad); u = H['gu'][k].astype(float); r[k] = P.goz_boya(u, H['goz'][k].astype(float)[:, None], P.gur_v(u, 9., 3.)); renkler.kur(P, 'kizil')
    return y8(srgb(S_.yay(S_(r, .55))))
def pisir(boy=2048, ss=2, ygir='yuksek', dgir='dusuk', klasor=VERI, paletler=('kizil',), nao=256, ad='ejder_govde', boya=False):
    os.makedirs(klasor, exist_ok=True); K_ = klasor.rstrip('/') + '/' + ad; ONB = D + f'isabet_{dgir}_{boy * ss}.npz'; g, q = oku(D + ygir + '.npz'), oku(D + ygir + '_parca.npz'); yr = lambda p: K_ + ('' if p == 'kizil' else '_' + p) + '_renk.png'
    if boya and os.path.exists(ONB): H = oku(ONB); H = {k: (x if x.ndim else x.item()) for k, x in H.items()}; S_ = Suz(H['W'], boy, H['yy'], H['xx']); [yazr(yr(p), renkle(H, g, q, p, S_)) for p in paletler]; return
    d = oku(D + dgir + '.npz'); yaz('girdi: düşük', len(d['f']), 'yüksek', len(g['f']), len(q['f'])); H, nt, uc = isabet(d, g, q, boy * ss); np.savez(ONB, **H); S_ = Suz(H['W'], boy, H['yy'], H['xx']); [yazr(yr(p), renkle(H, g, q, p, S_)) for p in paletler]
    E_ = kar3(np.concatenate([np.stack([mat(x), x['oyuk'], x['isi']], 1) for x in (g, q)]).astype(np.float32), H['K'], H['U'], H['V']); k = H['goz'] != 0; E_[k] = (.07, 0, 0); E_ = S_(E_, .4); NN = S_(nt); var = np.clip(1 - np.linalg.norm(NN, axis=2), 0, .5); NN = birim(NN); pr = np.sqrt(np.clip(E_[..., 0] ** 2 + .9 * var, 0, 1)); yazr(K_ + '_normal.png', y8(np.concatenate([S_.yay(NN)[..., :2] * .5 + .5, 1 - S_.yay(E_)[..., 1:2]], 2)))
    import ortu; ao = S_(ortu.hesapla(d, nao)(*uc)[:, None]) if nao else np.ones((boy, boy, 1)); yaz('ortam örtüsü'); ek = np.stack([S_.yay(pr), S_.yay(ao)[..., 0], S_.yay(E_)[..., 2]], 2); yazr(K_ + '_ek.png', y8(cv2.resize(ek, (boy // 2, boy // 2), interpolation=cv2.INTER_AREA) if boy > 1024 else ek))  # yarı boy: bellek payı
if __name__ == '__main__':
    import renkler; pal = list(renkler.DERI) if '--renkler' in sys.argv else ['kizil']
    pisir(int(al('--boy', '2048')), int(al('--ss', '2')), al('--giris', 'yuksek'), al('--dusuk', 'dusuk'), al('--klasor', VERI), pal, int(al('--ao', '256')), boya='--boya' in sys.argv); yaz('BİTTİ')
