"""Kaba gövde vekili (kanatsız) ve kaba kol tüpleri: yalnız önizleme için."""
from ortak import *
from yuzey import KOL_E, kol_r_kaba
def halka(R):
    n = len(R[0]); V = np.concatenate(R); F = []
    for i in range(len(R) - 1): a = i * n + np.arange(n); b = i * n + (np.arange(n) + 1) % n; F += [np.stack([a, b, a + n], 1), np.stack([b, b + n, a + n], 1)]
    return V, np.concatenate(F)
def tup(pts, r, n=24, bas=1.):
    t = np.linspace(0, 2 * np.pi, n, endpoint=False); R = []; pts = np.asarray(pts, float)
    for i, p in enumerate(pts): d = birim(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]); a = birim(np.cross(d, [0, 1, .01])); b = np.cross(d, a); R.append(p + r[i] * (np.cos(t)[:, None] * a + bas * np.sin(t)[:, None] * b))
    return halka(R)
def birlestir(L):
    V, F, o = [], [], 0
    for v, f in L: V.append(v); F.append(f + o); o += len(v)
    return np.concatenate(V), np.concatenate(F)
def ayna(v, f): return v * [-1, 1, 1], f[:, ::-1]
def govde():
    K = KESIT; z = np.linspace(K[0, 0], K[-1, 0], 90); I = [np.interp(z, K[:, 0], K[:, i]) for i in range(1, 5)]; t = np.linspace(0, 2 * np.pi, 48, endpoint=False)
    L = [halka([np.stack([I[1][i] * np.cos(t), I[0][i] + np.where(np.sin(t) > 0, I[2][i], I[3][i]) * np.sin(t), np.full(48, z[i])], 1) for i in range(90)])]
    L.append(tup([P['kafa'], P['kafa'] + [0, .12, -.6], P['kafa'] + [0, -.05, -1.2], UC['burun']], [.34, .42, .25, .12]))
    for s in 'rl':
        L.append(tup([P['on1_' + s], P['on2_' + s], P['on3_' + s], P['onp2_' + s], UC['onp2_' + s]], [.36, .24, .16, .14, .03])); L.append(tup([P['ar1_' + s], P['ar2_' + s], P['ar3_' + s], P['arp2_' + s], UC['arp2_' + s]], [.55, .34, .19, .17, .03]))
    return birlestir(L)
def kol_vekil():
    t = np.linspace(0, 1, len(KOL_E)); L = [tup(KOL_E[::8], kol_r_kaba(t[::8]))]
    for p, r in (('p1', .115), ('p2', .10), ('p3', .10), ('p4', .11)): c = PARMAK[p][0][::8]; u = np.linspace(0, 1, len(c)); L.append(tup(c, r * (1 - .86 * u) + .02 * np.exp(-((u - .35) / .02) ** 2) + .015 * np.exp(-((u - .68) / .02) ** 2)))
    L.append(tup([BILEK, (P['basparmak_r'] + UC['basparmak_r']) / 2 + [0, .08, 0], UC['basparmak_r']], [.09, .06, .01])); return birlestir(L)
def zar_ag(H, m, o, ayna_da=False):
    """Yükseklik alanından yoğun ağ."""
    from yuzey import PX, X0, Z0
    h, g = H.shape; y, x = np.mgrid[0:h, 0:g]; V = np.stack([X0 + (x + .5) * o / PX, H, Z0 + (y + .5) * o / PX], -1).reshape(-1, 3); a = np.arange(h * g).reshape(h, g); k = m[:-1, :-1] & m[1:, :-1] & m[:-1, 1:] & m[1:, 1:]
    p, q, r, s = a[:-1, :-1][k], a[:-1, 1:][k], a[1:, :-1][k], a[1:, 1:][k]; F = np.concatenate([np.stack([p, r, q], 1), np.stack([q, r, s], 1)]); u, i = np.unique(F, return_inverse=True); return V[u], i.reshape(-1, 3)
if __name__ == '__main__':
    v, f = govde(); np.savez(B + 'v_govde.npz', v=v, f=f, tur='govde')
    v, f = kol_vekil(); a, b = ayna(v, f); v, f = birlestir([(v, f), (a, b)]); np.savez(B + 'v_kol.npz', v=v, f=f, tur='govde')
    d = np.load(B + 'yuzey.npz'); v, f = zar_ag(d['H'], d['etiket'] > 0, 2); a, b = ayna(v, f); v, f = birlestir([(v, f), (a, b)]); np.savez(B + 'v_zar.npz', v=v, f=f, tur='zar'); print(len(f))
