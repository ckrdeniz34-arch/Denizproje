"""Oyun ağı işlerinin ortak parçaları: yollar, iskelet, normal ve teğet, ağırlık temizliği, .kkv yazımı ve denetimi."""
import sys, os, json, numpy as np, numba as nb
K = os.path.dirname(os.path.abspath(__file__)); KOK = os.path.dirname(os.path.dirname(os.path.dirname(K))); sys.path.insert(0, KOK + '/atolye'); import kkv
S = '/tmp/claude-0/s/783266936784/scratchpad/ej/'; CIK = S + 'ejder/'; IS = CIK + 'ag/'; VERI = KOK + '/veri/'; nb.set_num_threads(3)
ISK = json.load(open(KOK + '/atolye/ejder/iskelet.json')); AD = [k['ad'] for k in ISK['kemik']]; NO = {a: i for i, a in enumerate(AD)}; ANA = [k['ana'] for k in ISK['kemik']]; EK = np.array([k['p'] for k in ISK['kemik']], float); UC = {a: np.array(p, float) for a, p in ISK['uc'].items()}
AYNA = np.array([NO[a[:-2] + ('_l' if a[-2:] == '_r' else '_r')] if a[-2:] in ('_r', '_l') else i for i, a in enumerate(AD)])
bir = lambda a: a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-20)
def yaz_npz(yol, **d):
    """Önce geçici ada yazılır, sonra adı değişir: kimse yarım dosya okumasın."""
    g = yol + '.gecici.npz'; np.savez(g, **d); os.replace(g, yol)
@nb.njit(cache=True)
def _vn(v, f, n):
    for i in range(len(f)):
        a, b, c = f[i]; e0 = v[b] - v[a]; e1 = v[c] - v[b]; e2 = v[a] - v[c]; k = np.cross(e0, -e2); l = np.sqrt((k * k).sum()) + 1e-30; k = k / l
        l0 = np.sqrt((e0 * e0).sum()) + 1e-30; l1 = np.sqrt((e1 * e1).sum()) + 1e-30; l2 = np.sqrt((e2 * e2).sum()) + 1e-30
        wa = np.arccos(min(1., max(-1., -(e0 * e2).sum() / l0 / l2))); wb = np.arccos(min(1., max(-1., -(e0 * e1).sum() / l0 / l1))); wc = np.pi - wa - wb; ar = np.sqrt(l)
        n[a] += k * wa * ar; n[b] += k * wb * ar; n[c] += k * wc * ar
def normal(v, f, grup=None):
    """Açı ağırlıklı köşe normali; grup: dikişte ayrılmış köşelerin ortak numarası (aynı yerdekiler aynı normali alır)."""
    v = np.asarray(v, float); f = np.asarray(f, np.int64)
    if grup is None: n = np.zeros_like(v); _vn(v, f, n); return bir(n)
    m = grup.max() + 1; p = np.zeros((m, 3)); p[grup] = v; n = np.zeros((m, 3)); _vn(p, grup[f], n); return bir(n)[grup]
def teget(v, f, uv, n):
    """teg xyz = dP/du (normale dik), w = işaret: B = cross(n, t) * w, artan v yönü."""
    v, uv = np.asarray(v, float), np.asarray(uv, float); a, b, c = f.T; e1, e2 = v[b] - v[a], v[c] - v[a]; u1, u2 = uv[b] - uv[a], uv[c] - uv[a]; d = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]; iyi = np.abs(d) > 1e-14; r = np.where(iyi, 1 / np.where(iyi, d, 1), 0)
    al = np.linalg.norm(np.cross(e1, e2), axis=1); tu = bir((e1 * u2[:, 1:] - e2 * u1[:, 1:]) * r[:, None]) * (al * iyi)[:, None]; tv = bir((e2 * u1[:, :1] - e1 * u2[:, :1]) * r[:, None]) * (al * iyi)[:, None]; T, B = np.zeros_like(v), np.zeros_like(v)
    for k in (a, b, c): np.add.at(T, k, tu); np.add.at(B, k, tv)
    T = T - n * (T * n).sum(1, keepdims=True); kotu = np.linalg.norm(T, axis=1) < 1e-12; yed = np.cross(n, [0, 1, .013]); T[kotu] = yed[kotu]; T = bir(T); w = np.where((np.cross(n, T) * B).sum(1) < 0, -1., 1.); return np.concatenate([T, w[:, None]], 1)
def agirlik4(W):
    """(N,88) yoğun ağırlıktan en büyük dördü: kb (N,4), ka (N,4), toplam 1, büyükten küçüğe."""
    kb = np.argsort(-W, 1)[:, :4]; ka = np.take_along_axis(W, kb, 1); ka = np.where(ka < .004, 0, ka); ka = ka / ka.sum(1, keepdims=True); kb = np.where(ka > 0, kb, 0); return kb.astype(np.int32), ka.astype(np.float32)
def yogun(kb, ka): W = np.zeros((len(kb), len(AD)), np.float32); np.add.at(W, (np.arange(len(kb))[:, None], kb), ka); return W
def bayt(ka):
    """Ağırlıklar bayta: toplam tam 255 (en büyük kalan yöntemi)."""
    x = np.asarray(ka, float); x = x / x.sum(1, keepdims=True) * 255; t = np.floor(x).astype(int); e = 255 - t.sum(1); s = np.argsort(-(x - t), 1); r = np.arange(len(x))
    for k in range(4): t[r, s[:, k]] += (e > k)
    assert (t.sum(1) == 255).all(); return t.astype('u1')
def govde_yaz(yol, d, duzey, ek=None, bilgi=None):
    """d: v uv n teg kb ka bolge; duzey: [f, f1, f2, f3]. EJDER2.md 1. bölümdeki dizilerle yazar."""
    v = np.asarray(d['v'], float); a, b = v.min(0) - 1e-4, v.max(0) + 1e-4; N = len(v); kb = np.asarray(d['kb']); ka = bayt(d['ka']); kb = np.where(ka > 0, kb, 0)
    poz = np.zeros((N, 4), 'i2'); poz[:, :3] = np.round(((v - a) / (b - a) * 2 - 1) * 32767); poz[:, 3] = d['bolge']; nor = np.zeros((N, 4), 'i1'); nor[:, :3] = np.round(bir(np.asarray(d['n'], float)) * 127); nor[:, 3] = np.where(d['teg'][:, 3] < 0, -127, 127); teg = np.zeros((N, 4), 'i1'); teg[:, :3] = np.round(bir(np.asarray(d['teg'][:, :3], float)) * 127)
    ind = np.concatenate([np.asarray(f).reshape(-1) for f in duzey]); lod, o = [], 0
    for f in duzey: lod.append([o, int(np.asarray(f).size)]); o += int(np.asarray(f).size)
    B = dict(lod=lod, kutu=[round(float(x), 5) for x in (*a, *b)], ucgen=[len(f) for f in duzey]); B.update(bilgi or {}); uv = np.round(np.clip(d['uv'], 0, 1) * 65535).astype('u2'); ind = ind.astype('u2' if N < 65536 else 'u4'); D = dict(poz=poz, nor=nor, teg=teg, uv=uv, kb=kb.astype('u1'), ka=ka); D.update(ek or {}); D['ind'] = ind
    g = yol + '.gecici'; kkv.yaz(g, B, ('poz', 'uv', 'ind'), **D); os.replace(g, yol); return denetle(yol, d)
def denetle(yol, d=None):
    """Dosyayı geri oku, sözleşmeyi sına."""
    o = kkv.oku(yol); B = o['bilgi']; N = len(o['poz']); assert o['poz'].dtype == np.dtype('i2') and o['poz'].shape == (N, 4) and o['uv'].shape == (N, 2) and o['kb'].shape == (N, 4); assert (o['ka'].astype(int).sum(1) == 255).all() and o['kb'].max() < len(AD) and o['ind'].max() < N
    p, q = np.array(B['kutu'][:3]), np.array(B['kutu'][3:]); v = p + (o['poz'][:, :3] / 32767 * .5 + .5) * (q - p); r = dict(kose=N, ucgen=B['ucgen'], KB=round(os.path.getsize(yol) / 1024))
    if d is not None: r['konum_hatasi_mm'] = round(float(np.abs(v - d['v']).max() * 1000), 3)
    for i, (a, n) in enumerate(B['lod']): f = o['ind'][a:a + n].reshape(-1, 3); assert n % 3 == 0 and a + n <= o['ind'].size; assert (f[:, 0] != f[:, 1]).all() and (f[:, 1] != f[:, 2]).all() and (f[:, 0] != f[:, 2]).all(), 'bozuk üçgen'
    return r
