"""Dokuların denetimi: dikişin iki yanındaki renk, yön ve örtü farkı (her küçültme düzeyinde), ıskalayan ışınların yeri, değer aralıkları. python denetle_doku.py [--resim cikti.jpg]"""
from kanit import *
def dikis(d):
    """Aynı yerdeki ama ayrı uv'li kenarlar: [(uv a0, a1), (uv b0, b1)] + boy"""
    v, f, uv = d['v'].astype(float), d['f'].astype(np.int64), d['uv'].astype(float); _, t = np.unique(np.round(v * 5e3).astype(np.int64), axis=0, return_inverse=True); t = t.ravel(); E = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); fn = np.tile(np.arange(len(f)), 3); g = t[E]; k = np.sort(g, 1); n = t.max() + 1; kod = k[:, 0] * n + k[:, 1]; o = np.argsort(kod, kind='stable'); s = kod[o]; i = np.flatnonzero(s[:-1] == s[1:]); a, b = E[o[i]], E[o[i + 1]]
    ters = t[a[:, 0]] != t[b[:, 0]]; b = np.where(ters[:, None], b[:, ::-1], b); ay = (np.abs(uv[a] - uv[b]).max((1, 2)) > 1e-5); return a[ay], b[ay], fn[o[i]][ay], fn[o[i + 1]][ay]
if __name__ == '__main__':
    d = oku(D + 'dusuk.npz'); uv, v = d['uv'].astype(float), d['v'].astype(float); a, b, fa, fb = dikis(d); L = np.linalg.norm(v[a[:, 0]] - v[a[:, 1]], axis=1); K = VERI + 'ejder_govde'; R, N, E = mipler(K + '_renk.png', True), mipler(K + '_normal.png'), mipler(K + '_ek.png'); n0 = birim(d['n'].astype(float)); duz = ((n0[a] * n0[b]).sum(-1) > .95).all(1); yaz('bilerek sert kenar (bıçak ağzı gibi) %', round(100 * float(L[~duz].sum() / L.sum()), 1)); a, b, fa, fb, L = a[duz], b[duz], fa[duz], fb[duz], L[duz]; yaz('dikiş kenarı', len(a), 'toplam', round(float(L.sum()), 1), 'm'); bo = d['bolge']
    s = np.linspace(.05, .95, 9); n_, tg = birim(d['n'].astype(float)), d['teg'].astype(float); X = []
    for l in range(5):
        r = {}
        for ad, M in (('renk', R), ('yon', N), ('ek', E)):
            q = lambda e: np.stack([orn(M[l + (0 if M[0].shape[0] == 2048 else -1) if l or M[0].shape[0] == 2048 else 0], *(uv[e[:, 0]] * (1 - x) + uv[e[:, 1]] * x).T) for x in s], 1); A, B = q(a).astype(float), q(b).astype(float)
            if ad == 'yon':
                def dun(M_, e): m = M_[..., :2] * 255 / 127.5 - 1; z = np.sqrt(np.clip(1 - (m ** 2).sum(-1), 0, 1)); nn = birim(np.stack([n_[e[:, 0]] * (1 - x) + n_[e[:, 1]] * x for x in s], 1)); t = np.stack([tg[e[:, 0], :3] * (1 - x) + tg[e[:, 1], :3] * x for x in s], 1); t = birim(t - (t * nn).sum(-1, keepdims=True) * nn); bb = np.cross(nn, t) * np.sign(tg[e[:, 0], 3])[:, None, None]; return birim(t * m[..., :1] + bb * m[..., 1:2] + nn * z[..., None])
                r['yon°'] = np.degrees(np.arccos(np.clip((dun(A, a) * dun(B, b)).sum(-1), -1, 1))); r['oyuk'] = np.abs(A[..., 2] - B[..., 2])
            elif ad == 'renk': r['renk'] = np.abs(np.maximum(A, 1e-4) ** (1 / 2.2) - np.maximum(B, 1e-4) ** (1 / 2.2)).max(-1)
            else: r['puruz'] = np.abs(A[..., 0] - B[..., 0]); r['ortu'] = np.abs(A[..., 1] - B[..., 1])
        yaz('düzey', l, {k: 'orta %.3f %%95 %.3f' % (np.average(x.mean(1), weights=L), np.quantile(np.repeat(x, np.maximum((L * 100).astype(int), 1), 0), .95)) for k, x in r.items()})
        if l == 0: X = r['renk'].mean(1); Y = r['yon°'].mean(1)
    # ölçek: aynı adanın içinde bir piksel yana kayınca yön ne kadar değişiyor (dikiş farkı bundan büyük olmamalı)
    rg = np.random.default_rng(3); t = rg.integers(0, len(d['f']), 60000); w = rg.dirichlet((2, 2, 2), len(t)); u0 = (uv[d['f'][t]] * w[..., None]).sum(1); yn = rg.random(len(t)) * 6.283
    for l in (0, 2, 4): c = lambda u: (lambda m: np.concatenate([m, np.sqrt(np.clip(1 - (m ** 2).sum(1, keepdims=True), 0, 1))], 1))(orn(N[l], *u.T).astype(float)[:, :2] * 255 / 127.5 - 1); q = np.degrees(np.arccos(np.clip((birim(c(u0)) * birim(c(u0 + np.stack([np.cos(yn), np.sin(yn)], 1) * 2. ** l / 2048))).sum(1), -1, 1))); yaz('ada içinde bir piksellik kayma, düzey', l, 'orta %.1f derece, %%95 %.1f' % (q.mean(), np.quantile(q, .95)))
    k = np.argsort(-X * (L > .02))[:12]; yaz('en belirgin dikişler (renk farkı, yer, bölge)', [(round(float(X[i]), 2), v[a[i, 0]].round(2).tolist(), int(bo[a[i, 0]])) for i in k])
    k = np.argsort(-Y * (L > .02))[:12]; yaz('en belirgin yön farkları (derece, yer, bölge)', [(round(float(Y[i]), 1), v[a[i, 0]].round(2).tolist(), int(bo[a[i, 0]])) for i in k])
    H = oku(D + 'isabet_dusuk_4096.npz'); 
    if 'yd' in H: y = H['yd']; bb = H['bol']; yaz('ıskalayan %', {int(r): round(100 * float(y[bb == r].mean()), 2) for r in np.unique(bb)})
    for ad in ('renk', 'normal', 'ek'): I = cv2.imread(K + f'_{ad}.png')[..., ::-1]; yaz(ad, I.shape, 'en az', I.reshape(-1, 3).min(0).tolist(), 'orta', I.reshape(-1, 3).mean(0).round(1).tolist(), 'en çok', I.reshape(-1, 3).max(0).tolist())
    if '--resim' in sys.argv: I = [cv2.resize(cv2.imread(K + f'_{ad}.png'), (900, 900), interpolation=cv2.INTER_AREA) for ad in ('renk', 'normal', 'ek')]; cv2.imwrite(al('--resim', 'x.jpg'), np.concatenate(I, 1), [cv2.IMWRITE_JPEG_QUALITY, 88])
