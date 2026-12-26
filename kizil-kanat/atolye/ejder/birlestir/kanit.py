"""Kanıt çizici: yüksek ağ (köşe renkli) ile dokulu oyun ağını aynı kamera ve ışıkta yan yana çizer. İki tarafta da aynı gölgelendirme.
python kanit.py cikti.png 'arka,kafa' [--yuksek yuksek|-] [--dusuk dusuk|-] [--kanat] [--en 900] [--ss 2] [--kil] [--renk zumrut] [--gunes on|arka|yan] [--dz 0] [--aci ad:p:b:fov] [--doku klasor] [--duz]"""
from ortak import *
import math, cv2, numba as nb
sys.path.insert(0, S + 'pul/')
import hizli as H
al = lambda ad, y: sys.argv[sys.argv.index(ad) + 1] if ad in sys.argv else y
ACI = dict(H.ACI); ACI.update(oyun=((0, 5.2, 17.5), (0, 1.2, -4.0), 52), oyunyan=((9, 3.2, 14.5), (0, .3, -1.2), 52), bogaz=((2.2, -.6, -7.4), (0, 1.2, -4.6), 44), gogus=((3.0, -1.2, -6.4), (0, .1, -2.0), 44), agiz=((1.7, 1.55, -9.4), (0, 1.62, -7.2), 26), gozy=((1.25, 2.25, -7.7), (.2, 2.04, -6.78), 24), sirt=((1.8, 3.6, 3.4), (0, .6, -.6), 44), ayak=((2.6, -1.9, .2), (.88, -2.6, 1.9), 26), boyun=((3.2, 2.0, -4.6), (0, 1.3, -4.6), 44), agizic=((.9, 1.35, -9.0), (0, 1.42, -7.0), 40), agizust=((0, 1.05, -8.7), (0, 1.75, -7.0), 38), agizalt=((.5, 2.2, -8.4), (0, 1.2, -7.05), 40), kuyrukuc=((1.4, 1.5, 12.9), (0, .03, 10.8), 40), kuyrukust=((.2, 2.4, 11.6), (0, 0, 10.9), 44), title=((4.2, 2.6, -11.6), (0, 1.5, -6.4), 36), omuz=((3.4, 2.8, -4.2), (.6, .4, -1.4), 44))
GUNES = dict(on=(.52, .30, -.80), arka=(-.45, .42, .79), yan=(.85, .42, .32), alcak=(.40, .157, -.90))
@nb.njit(cache=True, fastmath=True, parallel=True)
def orn(D, u, v):  # iki doğrusal örnek; satır 0 = v 0
    h, w, k = D.shape; n = len(u); R = np.empty((n, k), np.float32)
    for i in nb.prange(n):
        x = u[i] * w - .5; y = v[i] * h - .5; x = min(max(x, 0.), w - 1.001); y = min(max(y, 0.), h - 1.001); a = int(x); b = int(y); p = x - a; q = y - b
        for c in range(k): R[i, c] = (D[b, a, c] * (1 - p) + D[b, a + 1, c] * p) * (1 - q) + (D[b + 1, a, c] * (1 - p) + D[b + 1, a + 1, c] * p) * q
    return R
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def mipler(yol, renk=False):
    D_ = cv2.imread(yol)[..., ::-1].astype(np.float32) / 255; D_ = lin(D_).astype(np.float32) if renk else D_; M = [D_]
    while M[-1].shape[0] > 32: a = M[-1]; M.append(a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, 3).mean((1, 3)))
    return M
def doku(M, uv, lod):  # üç doğrusal
    r = np.zeros((len(uv), 3), np.float32); lod = np.clip(lod, 0, len(M) - 1.001); l0 = lod.astype(int); p = (lod - l0)[:, None]
    for l in np.unique(l0): k = l0 == l; r[k] = orn(M[l], uv[k, 0], uv[k, 1]) * (1 - p[k]) + orn(M[l + 1], uv[k, 0], uv[k, 1]) * p[k]
    return r
def yuksek_parca(ad, renk=''):
    L = []
    for e in ('', '_parca'): d = oku(D + ad + e + '.npz'); L.append(dict(v=d['v'], f=d['f'], n=H.norm(d['v'], d['f']), renk=d['renk_' + renk] if renk else d['renk'], puruz=d['puruz'], oyuk=d['oyuk'], isi=d['isi']))
    return L
def dusuk_parca(ad, renk='', kl=VERI, dz=0): d = oku(D + ad + '.npz'); f = d['f' if dz == 0 else f'f{dz}'].astype(np.int32); K = kl.rstrip('/') + '/ejder_govde'; return [dict(v=d['v'].astype(np.float32), f=f, n=d['n'].astype(np.float32), uv=d['uv'].astype(np.float32), teg=d['teg'].astype(np.float32), doku=(mipler(K + (f'_{renk}' if renk else '') + '_renk.png', True), mipler(K + '_normal.png'), mipler(K + '_ek.png')))]
def agiz_ac(L, derece):
    """Çeneyi aç (yalnız dokulu oyun ağı): ağız içine bakmak için"""
    import ortu; d = oku(D + al('--dusuk', 'dusuk') + '.npz'); a = -math.radians(derece); M = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); R, T = np.tile(np.eye(3), (len(KEM), 1, 1)), np.zeros((len(KEM), 3)); J = KP['cene']
    for k in ('cene', 'dil1', 'dil2'): i = KEM.index(k); R[i] = M; T[i] = J - M @ J
    q = L[0]; v, n = ortu.lbs(d['v'].astype(float), d['n'].astype(float), d['kb'], d['ka'], (R, T)); _, t = ortu.lbs(d['v'].astype(float), d['teg'][:, :3].astype(float), d['kb'], d['ka'], (R, T)); q['v'], q['n'] = v.astype(np.float32), n.astype(np.float32); q['teg'] = np.concatenate([t, d['teg'][:, 3:]], 1).astype(np.float32); return L
def kanat_parca(renk=''):
    k = oku(S + 'kanat/kanat.npz'); L = []; K = VERI + 'ejder_kanat'; T = (mipler(K + (f'_{renk}' if renk and os.path.exists(K + f'_{renk}_renk.png') else '') + '_renk.png', True), mipler(K + '_normal.png'), mipler(K + '_ek.png'))
    for s in (1, -1): L.append(dict(v=(k['v'] * [s, 1, 1]).astype(np.float32), f=k['f'].astype(np.int32) if s > 0 else k['f'][:, ::-1].astype(np.int32), n=(k['n'] * [s, 1, 1]).astype(np.float32), uv=k['uv'], teg=(k['teg'] * [s, 1, 1, s]).astype(np.float32), doku=T, zar=(k['tur_v'][k['f'][:, 0]] == 1)))
    return L
def ciz(L, aci, en=900, ss=2, kil=False, gun='on', duz=False, poz=.35):
    p, b, fv = ACI[aci] if isinstance(aci, str) else aci; W, Hh = en * ss, int(en * .5625) * ss; p, b = np.array(p, float), np.array(b, float); z = birim(b - p); x = birim(np.cross(z, [0, 1, 0])); y = np.cross(x, z); F = W / 2 / math.tan(math.radians(fv) / 2); G = birim(np.array(GUNES[gun], float)); GR = H.GR
    V = np.concatenate([q['v'] for q in L]).astype(np.float32); o = np.cumsum([0] + [len(q['v']) for q in L]); fo = np.cumsum([0] + [len(q['f']) for q in L]); Fc = np.concatenate([q['f'] + o[i] for i, q in enumerate(L)]).astype(np.int32); d = V - p; de = d @ z; Q = np.stack([W / 2 + F * (d @ x) / np.maximum(de, 1e-3), Hh / 2 - F * (d @ y) / np.maximum(de, 1e-3), de], 1).astype(np.float64); zb, ti, b1, b2 = H.raster(Q, Fc, W, Hh, False); m = ti >= 0; t = ti[m]; n_ = len(t); X = np.zeros((n_, 3)); N = np.zeros((n_, 3)); C = np.full((n_, 3), [.42, .33, .27]); R = np.full(n_, .5); O = np.ones(n_); T = np.zeros(n_); Is = np.zeros(n_); w1, w2 = b1[m], b2[m]; Vv = np.zeros((n_, 3)); Zr = np.zeros(n_, bool); Oh = np.ones(n_)
    for i, q in enumerate(L):
        k = (t >= fo[i]) & (t < fo[i + 1])
        if not k.any(): continue
        f = q['f'][t[k] - fo[i]]; u, v = w1[k][:, None], w2[k][:, None]; w = 1 - u - v; a = lambda A: A[f[:, 0]] * w + A[f[:, 1]] * u + A[f[:, 2]] * v; Xk = a(q['v'].astype(float)); Nk = birim(a(q['n'].astype(float))); vk = birim(p - Xk); X[k] = Xk; Vv[k] = vk
        if 'doku' in q:
            uv = a(q['uv'].astype(float)); e1, e2 = q['v'][f[:, 1]] - q['v'][f[:, 0]], q['v'][f[:, 2]] - q['v'][f[:, 0]]; ad_ = np.linalg.norm(np.cross(e1, e2), axis=1); s1, s2 = q['uv'][f[:, 1]] - q['uv'][f[:, 0]], q['uv'][f[:, 2]] - q['uv'][f[:, 0]]; au = np.abs(s1[:, 0] * s2[:, 1] - s1[:, 1] * s2[:, 0]); pm = zb[m][k] / F  # piksel boyu (m)
            lod = lambda M: np.log2(np.maximum(np.sqrt(au / np.maximum(ad_, 1e-14)) * pm * M[0].shape[0], 1e-6)) - .25; r, nm, ek = (doku(M, uv, lod(M)) for M in q['doku'])
            if not duz: nx = nm[:, 0] * 255 / 127.5 - 1; ny = nm[:, 1] * 255 / 127.5 - 1; Tg = birim(a(q['teg'][:, :3].astype(float))); Tg = birim(Tg - Nk * (Tg * Nk).sum(1, keepdims=True)); Bt = np.cross(Nk, Tg) * np.sign(a(q['teg'][:, 3:].astype(float))); Nk = birim(Tg * nx[:, None] + Bt * ny[:, None] + Nk * np.sqrt(np.clip(1 - nx * nx - ny * ny, .02, 1))[:, None])
            if not kil: C[k] = r; R[k] = ek[:, 0]
            if 'zar' in q: zr = q['zar'][t[k] - fo[i]]; T[k] = np.where(zr, ek[:, 2], 0); Zr[k] = zr; O[k] = ek[:, 1]
            else: O[k] = ek[:, 1] * (.55 + .45 * nm[:, 2]); Is[k] = ek[:, 2]; Oh[k] = ek[:, 1]
        elif not kil: C[k] = a(q['renk'].astype(float)); R[k] = a(q['puruz'][:, None].astype(float))[:, 0]; O[k] = 1 - .45 * a(q['oyuk'][:, None].astype(float))[:, 0]; Is[k] = a(q['isi'][:, None].astype(float))[:, 0]
        ters = (Nk * vk).sum(1) < -.02; Nk = np.where((ters & Zr[k])[:, None], -Nk, Nk); N[k] = Nk
    lx = birim(np.cross(G, [0, 1, 0])); ly = np.cross(lx, G); Sg = 2600; q = np.stack([X @ lx, X @ ly], 1); lo, hi = np.quantile(q, .002, 0) - .05, np.quantile(q, .998, 0) + .05; ol = Sg / max(hi - lo); Q = np.stack([(V @ lx - lo[0]) * ol, (V @ ly - lo[1]) * ol, -(V @ G)], 1).astype(np.float64); zf = np.concatenate([q_.get('zar', np.zeros(len(q_['f']), bool)) for q_ in L]); sz = H.raster(Q, Fc[~zf], Sg, Sg, True)[0]; szz = H.raster(Q, Fc[zf], Sg, Sg, True)[0] if zf.any() else None; Xb = X + N * (1.2 / ol + .012); g = np.zeros(n_); gz = np.zeros(n_); u, tt, dz = (Xb @ lx - lo[0]) * ol, (Xb @ ly - lo[1]) * ol, -(Xb @ G)
    for i, j in ((-.7, -.7), (.7, -.7), (-.7, .7), (.7, .7), (0, 0)):
        a_, c_ = np.floor(u + i).astype(int), np.floor(tt + j).astype(int); ic = (a_ >= 0) & (c_ >= 0) & (a_ < Sg) & (c_ < Sg); oku_ = lambda M: np.where(ic, M[np.clip(c_, 0, Sg - 1), np.clip(a_, 0, Sg - 1)] > dz - 1.5 / ol - .006, 1.) / 5; g += oku_(sz)
        if szz is not None: gz += np.where(ic, szz[np.clip(c_, 0, Sg - 1), np.clip(a_, 0, Sg - 1)] > dz - .05, 1.) / 5
    if szz is not None: g = g * (.42 + .58 * gz)
    E = H.ortam(); nl = np.maximum((N * G).sum(1), 0)[:, None]; h = birim(Vv + G); nh = np.clip((N * h).sum(1), 0, 1); nv = np.maximum((N * Vv).sum(1), 1e-3); vh = np.clip((Vv * h).sum(1), 0, 1); a2 = np.maximum(R, .05) ** 4; D_ = a2 / (np.pi * (nh * nh * (a2 - 1) + 1) ** 2); kk = np.maximum(R, .05) ** 2 / 2; Gg = 1 / ((nl[:, 0] * (1 - kk) + kk) * (nv * (1 - kk) + kk) * 4); F0 = .018 + .10 * C; sp = (D_ * Gg)[:, None] * (F0 + (1 - F0) * ((1 - vh) ** 5)[:, None])
    Rf = 2 * nv[:, None] * N - Vv; ks = [H.bak_ortam(E[f'k{i}'], Rf) for i in (1, 2, 3)]; rr = R[:, None]; cs = np.where(rr > .5, ks[0], np.where(rr > .3, ks[0] + (ks[1] - ks[0]) * (.5 - rr) / .2, ks[1] + (ks[2] - ks[1]) * np.clip((.3 - rr) / .2, 0, 1))); fe = F0 + (np.maximum(1 - R, .04) - .04)[:, None] * ((1 - nv) ** 5)[:, None] * .7; A = O[:, None]; Lh = C / np.pi * (H.bak_ortam(E['k0'], N) * A + GR * nl * g[:, None]) + sp * GR * nl * g[:, None] + cs * fe * A * .9
    if Zr.any(): tr = np.clip(-(N * G).sum(1), 0, 1)[:, None]; Lh += Zr[:, None] * C * T[:, None] * (GR * tr * g[:, None] * 1.6 + H.bak_ortam(E['k0'], -N) * .9) / np.pi * 1.6
    if '--kanal' in sys.argv: ka = al('--kanal', 'ao'); Lh = np.repeat({'ao': Oh, 'isi': Is, 'puruz': R}[ka][:, None], 3, 1) * np.maximum(.55 + .45 * (N * Vv).sum(1, keepdims=True), 0); I_ = np.full((Hh, W, 3), .25); I_[m] = Lh; return (np.clip(I_.reshape(Hh // ss, ss, W // ss, ss, 3).mean((1, 3)), 0, 1) * 255 + .5).astype(np.uint8)
    if '--isi' in sys.argv: Lh += Is[:, None] * np.array([6., 1.5, .22])
    yy, xx = np.mgrid[0:Hh, 0:W]; dn = birim(((xx + .5 - W / 2) / F)[..., None] * x - ((yy + .5 - Hh / 2) / F)[..., None] * y + z); I_ = np.zeros((Hh, W, 3)); I_[~m] = H.bak_ortam(E['g'], dn[~m]); I_[m] = Lh; I_ = H.agx(I_ * 2 ** poz).reshape(Hh // ss, ss, W // ss, ss, 3).mean((1, 3)); return (np.clip(I_, 0, 1) * 255 + .5).astype(np.uint8)
if __name__ == '__main__':
    P = [a for i, a in enumerate(sys.argv[1:]) if not a.startswith('--') and not (i and sys.argv[i] in ('--yuksek', '--dusuk', '--en', '--ss', '--renk', '--gunes', '--dz', '--aci', '--doku', '--poz', '--kanal', '--agiz'))]; aci = [a for a in P[1].split(',') if a not in ('', '-')]
    for i, a in enumerate(sys.argv):
        if a == '--aci': ad, p, b, fv = sys.argv[i + 1].split(':'); ACI[ad] = (tuple(map(float, p.split(','))), tuple(map(float, b.split(','))), float(fv)); aci.append(ad)
    en, ss, renk = int(al('--en', '900')), int(al('--ss', '2')), al('--renk', ''); renk = '' if renk == 'kizil' else renk; T = []; ka = kanat_parca(renk) if '--kanat' in sys.argv else []
    if al('--yuksek', 'yuksek') != '-': T.append(yuksek_parca(al('--yuksek', 'yuksek'), renk) + ka)
    if al('--dusuk', 'dusuk') != '-': T.append(dusuk_parca(al('--dusuk', 'dusuk'), renk, al('--doku', VERI), int(al('--dz', '0'))) + ka)
    if '--agiz' in sys.argv: agiz_ac(T[-1], float(al('--agiz', '40')))
    S_ = [[ciz(L, a, en, ss, '--kil' in sys.argv, al('--gunes', 'on'), '--duz' in sys.argv, float(al('--poz', '.35'))) for L in T] for a in aci]
    if len(T) == 2: im = np.concatenate([np.concatenate(s, 1) for s in S_], 0)
    else: r = [s[0] for s in S_]; r += [np.zeros_like(r[0])] * (len(r) % 2 if len(r) > 1 else 0); im = np.concatenate([np.concatenate(r[i:i + 2], 1) for i in range(0, len(r), 2)], 0) if len(r) > 1 else r[0]
    cv2.imwrite(P[0], im[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 90]); yaz(P[0], im.shape)
