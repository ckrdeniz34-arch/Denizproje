"""5. adım: deri + parçalar -> paketlenmiş UV, bölünmüş köşeler, ağırlıklar, düzeyler -> S/ejder/dusuk.npz ve veri/ejder_govde.kkv
python topla.py [--paketsiz: son yerleşimi kullan]"""
import sys, os, time, numpy as np, scipy.sparse as sp; from ortak import *; from scipy.spatial import cKDTree; import uv as U, paket, duzey
t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}', *a, flush=True)
def kur():
    d = dict(np.load(IS + 'uv_ham.npz')); p = dict(np.load(IS + 'parca.npz')); v, F, uv, Lf, W, tip = [d[k] for k in ('v', 'f', 'uv', 'L_f', 'W', 'tip')]; n = normal(v, F); C, rap = U.adalari_kur(v, F, uv, Lf)
    # deri köşeleri: (köşe, uv) çiftleri ayrılır
    A = []; kose_v, kose_uv, kose_ada, yeniF = [], [], [], np.zeros((len(F), 3), np.int64); o = 0
    for i, c in enumerate(C):
        k = F[c['t']].ravel(); q = np.round(c['uv'].reshape(-1, 2) * 1e4).astype(np.int64); _, ilk, ters = np.unique(np.concatenate([k[:, None], q], 1), axis=0, return_index=True, return_inverse=True); ters = ters.ravel(); kose_v.append(k[ilk]); x = c['uv'].reshape(-1, 2)[ilk] * c['yog']; kose_uv.append(x); kose_ada.append(np.full(len(ilk), i)); yeniF[c['t']] = ters.reshape(-1, 3) + o; A.append((x, ters.reshape(-1, 3))); o += len(ilk)
    kv, ku, ka_ = np.concatenate(kose_v), np.concatenate(kose_uv), np.concatenate(kose_ada); nd = len(C)
    # parçalar: kendi adaları
    pu = p['uv0'] * p['yog'][:, None]; F2 = p['f'] + o
    for a in range(int(p['ada'].max()) + 1):  # küçük adalar en dar kutularına çevrilir
        k = p['ada'] == a; import cv2; (_, _), (bw, bh), aci = cv2.minAreaRect(pu[k].astype(np.float32)); c_, s_ = np.cos(np.radians(aci)), np.sin(np.radians(aci)); pu[k] = pu[k] @ np.array([[c_, -s_], [s_, c_]])
    for a in range(int(p['ada'].max()) + 1): m = p['ada'] == a; idx = np.nonzero(m)[0]; z = np.full(len(m), -1); z[idx] = np.arange(len(idx)); A.append((pu[idx], z[p['f'][m[p['f'][:, 0]]]]))
    return d, p, C, A, kv, ku, ka_, nd, yeniF, F2, n, W, tip, rap
def ana():
    d, p, C, A, kv, ku, ka_, nd, yeniF, F2, n, W, tip, rap = kur(); ual = sum(np.abs(U.c2(x[t[:, 1]] - x[t[:, 0]], x[t[:, 2]] - x[t[:, 0]])).sum() / 2 for x, t in A); say('ada', len(A), 'ağırlıklı alan', round(ual, 1), 'm²; %82 için yoğunluk', round(np.sqrt(.82 * 2048 ** 2 / ual)))
    if '--paketsiz' in sys.argv: z = np.load(IS + 'yerlesim.npz'); D, yer = float(z['D']), [tuple(x) for x in z['yer']]
    else: D, yer = paket.paketle(A, np.sqrt(.82 * 2048 ** 2 / ual), say=say, sure=float(os.environ.get('SURE', 60))); np.savez(IS + 'yerlesim.npz', D=D, yer=np.array(yer, float))
    UV = []
    for (x, t), (r, a, b) in zip(A, yer): UV.append((paket.dondur(x * D, int(r)) + [a, b]) / 2048)
    say(f'yoğunluk {D:.1f} px/m, doluluk %{100 * ual * D * D / 2048 ** 2:.1f}'); np_ = len(p['v']); puv = np.zeros((np_, 2))
    for a in range(int(p['ada'].max()) + 1): puv[p['ada'] == a] = UV[nd + a]
    v = np.concatenate([d['v'][kv], p['v']]); uv = np.concatenate([np.concatenate(UV[:nd]), puv]); nn = np.concatenate([n[kv], p['n']]); f = np.concatenate([yeniF, F2]); dr = dict(np.load(IS + 'deri.npz')); import agirlik; W, p = agirlik.duzelt(dr, W, p); kb, ka = agirlik4(W); ad = np.array([c['ad'] for c in C]); b = np.zeros(len(v), int); la = ad[ka_]; b[:len(kv)] = np.where(np.isin(la, ['agiz_ust', 'agiz_alt']), 6, np.where(la == 'karin', 8, np.where(np.isin(la, ['bas', 'cene', 'goz_r', 'goz_l']), 1, 0))); b[len(kv):] = p['bolge']; KB = np.concatenate([kb[kv], p['kb']]); KA = np.concatenate([ka[kv], p['ka']]); o = dict(v=v, uv=uv, n=nn, kb=KB, ka=KA, bolge=b, f=f.astype(np.int32), grup=np.concatenate([kv, np.arange(np_) + len(d['v'])]), ada=np.concatenate([ka_, p['ada'] + nd]), no=np.concatenate([np.full(len(kv), -1), p['no']])); o['teg'] = teget(v, f, uv, nn); o['v2'] = np.concatenate([dr['v2'][kv], p['v']]); o['deri_kose'] = len(kv); WW = yogun(KB, KA)
    for S_ in 'rl':  # göz kapağı kapanırken küreye batmasın: kapak hafifçe dışarı, küre %2.5 küçük
        c = EK[NO['goz_' + S_]]; k = agirlik.kay(.12, .55, WW[:, NO['kapak_' + S_]]); k[len(kv):] = 0; o['v2'] = o['v2'] + bir(o['v2'] - c) * (.008 * k)[:, None]; g_ = (b == 7) & (np.sign(v[:, 0]) == np.sign(c[0])); o['v2'][g_] = c + (o['v2'][g_] - c) * .975
    o.update({f'pf{i}': p[f'f{i}'] + len(kv) for i in (1, 2, 3)}); _g = o['grup'] if 'grup' in o else None; o['n2'] = np.concatenate([normal(o['v2'][:len(kv)], yeniF, kv), p['n']]); o['teg2'] = teget(o['v2'], f, uv, o['n2']); s, al, isr, *_ = U.olcu(v, f, uv[f]); say('uv ters üçgen', int((isr[:len(yeniF)] < 0).sum()), int((isr[len(yeniF):] < 0).sum()), 'texel/m (medyan)', {a: int(np.median(np.sqrt(s[:, 0] * s[:, 1])[:len(yeniF)][d['L_f'] == a]) * 2048) for a in np.unique(ad)}); return o
if __name__ == '__main__':
    o = ana(); pf = [o.pop(f'pf{i}') for i in (1, 2, 3)]; nd = o.pop('deri_kose'); df = o['f'][o['f'][:, 0] < nd]; L = duzey.sade(o['v2'][:nd], df, o['n2'][:nd], o['uv'][:nd], dict(kb=o['kb'][:nd], ka=o['ka'][:nd]), [h - len(q) for h, q in zip((12000, 4000, 1100), pf)]); L = [np.concatenate([a, b]).astype(np.int32) for a, b in zip(L, pf)]; o['f1'], o['f2'], o['f3'] = L; o['surum'] = int(np.load(CIK + 'dusuk.npz')['surum']) + 1 if os.path.exists(CIK + 'dusuk.npz') and 'surum' in np.load(CIK + 'dusuk.npz') else 1; o['texel'] = 0; oy = {**o, 'v': o.pop('v2'), 'n': o.pop('n2'), 'teg': o.pop('teg2')}; np.savez(IS + 'oyun.npz', **{k: oy[k] for k in ('v', 'n', 'teg', 'uv', 'kb', 'ka', 'bolge', 'f', 'f1', 'f2', 'f3', 'grup', 'ada', 'no')})
    if '--yalniz-oyun' in sys.argv: say(govde_yaz(VERI + 'ejder_govde.kkv', oy, [o['f'], *L])); sys.exit()
    if '--deneme' not in sys.argv: yaz_npz(CIK + 'dusuk.npz', **o); say(govde_yaz(VERI + 'ejder_govde.kkv', oy, [o['f'], *L]))
