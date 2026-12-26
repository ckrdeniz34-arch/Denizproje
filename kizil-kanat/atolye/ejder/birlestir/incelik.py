"""pul.py'nin yapmadığı son incelikler: ağız içi (damak kıvrımları, diş etleri, damar, koyu lekeler, karanlık gırtlak) ve kuyruk bıçakları (kaburgalar, arada ince deri, aşınmış kenar)."""
import numpy as np
from scipy.spatial import cKDTree
def _alan(P, v, n, dis):
    """Ağız içi köşelerinin ortak ölçüleri. dis: diş kökleri (M,3)"""
    q = v.astype(np.float64).copy(); q[:, 0] = np.abs(q[:, 0]); g = lambda f, t=0.: P.gur_v(q, f, t); SS = P.SS; x, z = q[:, 0], q[:, 2]; ny = n[:, 1]; dt = cKDTree(dis).query(v, workers=3)[0]
    ust, alt = SS(.20, .60, -ny), SS(.20, .60, ny); et = SS(.034, .009, dt + .006 * g(38.)); der = SS(-6.95, -6.28, z); ph = (z + .60 * x + .010 * g(8.) + .004 * g(27., 3.)) / .046; fr = ph - np.floor(ph); kiv = SS(0., .34, fr) * (1 - SS(.50, 1., fr)) * SS(.003, .020, x)
    return dict(q=q, x=x, z=z, ust=ust, alt=alt, et=et, der=der, kiv=kiv, g1=g(11.), g2=g(31., 5.), g3=g(90., 9.), leke=SS(.16, .36, g(9., 21.) + .45 * g(23., 2.)), damar=SS(.055, .0, np.abs(g(17., 40.) + .3 * g(43., 8.))) * SS(-.2, .3, g(6., 4.)))
def agiz_bicim(P, y, dis):
    """Ağız içini kabartır (yalnız bir kez, pullanmış ağa). y: v f tip oyuk"""
    i = np.flatnonzero(y['tip'] == 2); n = P.normaller(y['v'], y['f'])[i]; a = _alan(P, y['v'][i], n, dis); boy = 1 - .55 * a['der']
    h = .0028 * (a['kiv'] - .42) * a['ust'] * (1 - a['et']) * boy - .0030 * np.exp(-(a['x'] / .0055) ** 2) * a['ust'] + .0024 * a['et'] * (.6 + a['g2']) + .0020 * P.gur_v(a['q'] * [70, 34, 7], 1.) * (1 - a['ust']) + .0009 * a['g3'] * (.4 + a['der']); kn = P.SS(.0, .9, y.get('_islak', np.ones(len(y['v'])))[i]); y['v'][i] += (n * (h * kn)[:, None]).astype(np.float32)
    y['oyuk'][i] = np.clip(np.maximum(y['oyuk'][i] * .6, .62 * (1 - a['kiv']) * a['ust'] * (1 - a['et']) + .45 * a['der'] + .25 * a['damar']), 0, .95).astype(np.float32)
def agiz_boya(P, y, dis, renk, puruz=None):
    """Ağız içinin rengi (o anki paletin 'agiz' tonundan)"""
    i = np.flatnonzero(y['tip'] == 2); n = P.normaller(y['v'], y['f'])[i]; a = _alan(P, y['v'][i], n, dis); t = np.array(P.PAL['agiz']); K = lambda A, B, w: A + (B - A) * w[:, None]
    c = t * [1.12, 1.25, 1.25] * (.84 + .42 * a['kiv'] * a['ust'] + .26 * a['g1'] + .18 * a['g2'])[:, None]; c = K(c, t * [1.45, 2.7, 2.5] * (1 + .25 * a['g2'])[:, None], .80 * a['et']); c = K(c, t * [.62, .30, .34], .60 * a['damar']); c = K(c, t * [.13, .34, .42], .80 * a['leke'] * (1 - .5 * a['et'])); c = K(c, t * [.16, .10, .12], .90 * a['der']); s = P.SS(.02, .5, y.get('_islak', np.ones(len(y['v'])))[i])
    renk[i] = K(renk[i] * .55, np.clip(c, .0015, .6), s)
    if puruz is not None: puruz[i] = np.clip(.47 + .07 * a['g1'] + .05 * a['g3'] - .05 * a['et'], .34, .62)
def bicaklar(P, p, konus=print):
    """Kuyruk ucundaki iki bıçak: p (giydir çıktısı) içinde biçim ve o anki paletin rengi"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    v, f = p['v'], p['f']; m = len(v); l = connected_components(coo_matrix((np.ones(2 * len(f), np.int8), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), (m, m)), directed=False)[1]; uz = np.zeros(l.max() + 1); lo = np.full_like(uz, 9e9); hi = -lo; np.minimum.at(lo, l, v[:, 2]); np.maximum.at(hi, l, v[:, 2]); say = []
    for c in np.flatnonzero((hi - lo > 1.2) & (lo > 9.)):
        i = np.flatnonzero(l == c)
        if p['tip'][i[0]] != 11: continue
        n = P.normaller(v, f)[i] if '_bn' not in p else p['_bn'][i]; w = v[i].astype(np.float64); s = np.sign(w[:, 0].mean()); X = s * w[:, 0]; t = np.clip(p['kok'][i].astype(np.float64), 0, 1); L = hi[c] - lo[c]; e = np.linspace(0, 1, 61); b = np.clip(np.digitize(t, e) - 1, 0, 59); a0 = np.array([np.quantile(X[b == k], .004) if (b == k).sum() > 8 else np.nan for k in range(60)]); a1 = np.array([np.quantile(X[b == k], .996) if (b == k).sum() > 8 else np.nan for k in range(60)]); o = np.arange(60) / 59.; d = lambda q: np.interp(t, o[~np.isnan(q)], np.convolve(np.pad(q[~np.isnan(q)], 2, mode='edge'), np.ones(5) / 5, 'valid')); q0, q1 = d(a0), d(a1); W = np.maximum(q1 - q0, .01); q = (X - q0) / W; u = np.abs(q - .40) * W; de = np.maximum(np.minimum(q, 1 - q), 0) * W; SS = P.SS
        r = np.stack([np.abs(w[:, 0]), w[:, 1], w[:, 2]], 1); g1, g2, g3 = P.gur_v(r, 7.), P.gur_v(r, 26., 3.), P.gur_v(r, 85., 7.); ph = (t * L - .95 * u) / .104 + .22 * g1 + .05 * g2; fr = ph - np.floor(ph); kab = np.exp(-((fr - .5) / .150) ** 2); fade = SS(.002, .035, de) * SS(.03, .13, t) * SS(1., .90, t); orta = np.exp(-(u / .013) ** 2) * SS(1., .8, t); lif = P.gur_v(np.stack([ph * 7, u * 26, t * 0 + 2.], 1), 1.); dam = SS(.07, .0, np.abs(P.gur_v(r, 21., 60.) + .4 * g2)) * (1 - kab)
        h = (.0032 * kab - .0014 * (1 - kab)) * fade + .0036 * orta + .0007 * lif + .0004 * g3 + .0010 * dam * fade
        if '_bic' not in p: v[i] += (n * h[:, None]).astype(np.float32)
        c_ = {k: np.array(x) for k, x in P.PAL.items()}; K = lambda A, B, w_: A + (B - A) * np.clip(w_, 0, 1)[:, None]; C = c_['kan'] * (.44 + .13 * g1 + .11 * lif)[:, None]; C = K(C, c_['pas'] * .80, .50 * SS(.070, .012, de) * SS(.1, .3, t)); C = K(C, c_['koyu'] * .6, .55 * dam); C = K(C, c_['sirt'] * .95, .94 * kab * SS(.0, .02, de)); C = K(C, c_['sirt'], .85 * orta); C = K(C, c_['koyu'] * .55, SS(.26, .04, t)); C = K(C, c_['sirt'], .78 * SS(.58, 1., t + .06 * g1)); C = K(C, c_['boynuz'] * .62, .85 * SS(.0085, .0015, de + .003 * g2) * SS(-.35, .25, g1 + .6 * g2)); C = K(C, c_['boynuz'] * .16, .22 * SS(.55, .95, kab) * SS(.0, .5, g2 + .5 * g3) * fade)
        p['renk'][i] = np.clip(C * (1 + .12 * g3)[:, None], .002, .8); p['puruz'][i] = np.clip(.72 + .06 * kab + .06 * g2, .5, .9); p['oyuk'][i] = np.clip(.55 * np.exp(-((np.minimum(fr, 1 - fr)) / .16) ** 2) * fade * 0 + .50 * (np.exp(-(((fr - .5 + .5) % 1 - .24) / .07) ** 2) + np.exp(-(((fr - .5 + .5) % 1 - .76) / .07) ** 2)) * fade + .3 * dam * fade, 0, .8); say.append(len(i))
    p['_bic'] = 1; konus('kuyruk bıçağı', say)
