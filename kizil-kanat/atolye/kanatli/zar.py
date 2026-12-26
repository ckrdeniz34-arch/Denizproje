"""Kanat zarı: gergin yüzey. Dilimler: A kol ile gövde arası (iç), B parmak 3-2, C parmak 2-1, D ön üçgen (omuz-dirsek-bilek). Her dilim düzenli ızgaradır; arka kenar yay gibi içe çekik, ortası hafif çanak.
kur(n) -> dict(v, f, kb adları ve ağırlıklar, ser: serbestlik (kabarma payı), tit: arka kenar titremesi, dil: dilim no, ab: dilim içi yer)"""
import numpy as np, iskelet
from yontu import EK, UC, V, bir
ar = lambda a, b, t: a + (b - a) * t
def yol(P, n):  # kırık çizgi üzerinde eşit pay
    P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.stack([np.interp(np.linspace(0, L[-1], n), L, P[:, k]) for k in range(3)], 1), L / L[-1]
def kemikpay(P, zincir):
    """noktayı kemik zincirine düşür: [(ad, a, b)...] -> kemik ağırlıkları (eklemde yumuşak)"""
    ad = [z[0] for z in zincir]; D = np.stack([np.linalg.norm(P - (np.asarray(a) + np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)[:, None] * (b - a)), axis=1) for _, a, b in zincir], 1); W = np.exp(-((D - D.min(1, keepdims=True)) / .10) ** 2); return ad, W / W.sum(1, keepdims=True)
E_ = EK; S, D, W = E_['kol_r'], E_['onkol_r'], E_['el_r']; ZG = UC['zar_govde_r']; ZO = UC['zar_on_r']
P1 = [E_['p1a_r'], E_['p1b_r'], UC['p1b_r']]; P2 = [E_['p2a_r'], E_['p2b_r'], UC['p2b_r']]; P3 = [E_['p3a_r'], E_['p3b_r'], UC['p3b_r']]
KOL = [('kol_r', S, D), ('onkol_r', D, W)]; Z = lambda p, P: [('p%sa_r' % p, np.asarray(P[0]), np.asarray(P[1])), ('p%sb_r' % p, np.asarray(P[1]), np.asarray(P[2]))]
def dilim(sol, sag, zsol, zsag, nu, nv, cukur, yay, dil, ters=False, ucyuv=1.6):
    """sol ve sağ kenar (kökten uca nokta dizileri), aralarında nu bölme; nv kökten uca. yay: arka kenarın içe çekilmesi (uç aralığının payı)"""
    A, _ = yol(sol, nv + 1); B, _ = yol(sag, nv + 1); v, ser, tit, ab, wk = [], [], [], [], []; aa, wa = kemikpay(A, zsol); bb, wb = kemikpay(B, zsag); ad = aa + [q for q in bb if q not in aa]; ix = [ad.index(q) for q in bb]; T = np.linspace(0, 1, nv + 1)
    for i in range(nv + 1):
        for j in range(nu + 1):
            s = j / nu; g = 4 * s * (1 - s); t = T[i] * (1 - yay * g ** .8 * T[i] ** ucyuv); q = lambda P: np.array([np.interp(t, T, P[:, k]) for k in range(3)]); a, b = q(A), q(B); p = ar(a, b, s); en = np.linalg.norm(b - a); p = p + V(0, -cukur * g * en * np.sin(np.pi * min(t * 1.05, 1) ** .8) ** 1., 0); v.append(p); ser.append(g * np.sin(np.pi * min(1, .12 + t * .95) * .92)); tit.append((T[i] ** 4) * g); ab.append((s, T[i])); w = np.zeros(len(ad)); W1 = np.array([np.interp(t, T, wa[:, k]) for k in range(wa.shape[1])]); W2 = np.array([np.interp(t, T, wb[:, k]) for k in range(wb.shape[1])]); w[:len(aa)] += W1 * (1 - s)
            for k, o in enumerate(ix): w[o] += W2[k] * s
            wk.append(w)
    f = []
    for i in range(nv):
        for j in range(nu): a = i * (nu + 1) + j; b, c, d = a + 1, a + nu + 1, a + nu + 2; f += [(a, c, b), (b, c, d)] if (i + j) % 2 else [(a, c, d), (a, d, b)]
    return dict(v=np.array(v), f=np.array(f), ad=ad, w=np.array(wk), ser=np.array(ser), tit=np.array(tit), dil=np.full(len(v), dil), ab=np.array(ab))
def kur(n=1.0):
    q = lambda a: max(2, int(round(a * n)))
    # A: üst kenar = kol boyunca (omuzdan bileğe), alt kenar = arka kenar. Sol kenar gövde yanı, sağ kenar parmak 3
    nu, nv = q(8), q(6); ust, _ = yol([S + V(-.06, -.02, .02), D + V(0, 0, .02), W + V(0, 0, .02)], nu + 1); v, w, ser, tit, ab = [], [], [], [], []; ad = ['gogus', 'kalca', 'but_r', 'kol_r', 'onkol_r', 'p3a_r', 'p3b_r']; aU, wU = kemikpay(ust, KOL); pr, _ = yol(P3, 41); pg = np.array([ar(S + V(-.06, -.04, .02), ZG, t) + V(.07 * np.sin(np.pi * t), -.05 * np.sin(np.pi * t), 0) for t in np.linspace(0, 1, 41)]); a3, w3 = kemikpay(pr, Z(3, P3))
    for i in range(nv + 1):
        t = i / nv
        for j in range(nu + 1):
            s = j / nu; g = np.sin(np.pi * s ** .85); tt = t * (1 - .30 * g * t ** 1.3); k = tt * 40; a = np.array([np.interp(k, np.arange(41), pg[:, c]) for c in range(3)]); b = np.array([np.interp(k, np.arange(41), pr[:, c]) for c in range(3)]); u = ust[j]; duz = ar(ust[0], ust[-1], s); p = ar(a, b, s) + (u - duz) * (1 - tt) ** 1.15; p = p + V(0, -.16 * g * np.sin(np.pi * tt ** .8), 0); v.append(p); ab.append((s, t)); ser.append(g * np.sin(np.pi * min(1., .10 + tt * .95) * .93)); tit.append(t ** 4 * g); W_ = np.zeros(7)
            gy = np.array([1 - tt * .85, tt * .60, tt * .25]); gy /= gy.sum(); arka = tt ** .7; W_[:3] += gy * (1 - s) ** 1.4 * max(arka, .0) + gy * 0; kp = np.interp(s * nu, np.arange(nu + 1), wU[:, 0]); r3 = np.array([np.interp(k, np.arange(41), w3[:, c]) for c in range(2)]); W_[5:7] += r3 * s ** 1.4 * arka; kal = max(0, 1 - W_.sum()); W_[3] += kal * kp; W_[4] += kal * (1 - kp)
            if j == 0: W_[:] = 0; W_[:3] = gy; W_[3] = .5 * (1 - tt) ** 3; W_ /= W_.sum()
            w.append(W_)
    f = []
    for i in range(nv):
        for j in range(nu): a = i * (nu + 1) + j; b, c, d = a + 1, a + nu + 1, a + nu + 2; f += [(a, c, b), (b, c, d)] if (i + j) % 2 else [(a, c, d), (a, d, b)]
    A = dict(v=np.array(v), f=np.array(f), ad=ad, w=np.array(w), ser=np.array(ser), tit=np.array(tit), dil=np.zeros(len(v)), ab=np.array(ab))
    B = dilim(P3, P2, Z(3, P3), Z(2, P2), q(5), q(6), .085, .30, 1); C = dilim(P2, P1, Z(2, P2), Z(1, P1), q(5), q(6), .080, .34, 2)
    on = [ZO, ar(ZO, W, .33) + V(0, .02, .10), ar(ZO, W, .68) + V(0, .02, .085), W + V(0, .01, -.03)]; alt = [S + V(-.02, .02, -.02), D + V(0, .01, -.03), W + V(0, 0, -.02)]; nd, nk = q(6), q(2); a, _ = yol(alt, nd + 1); b, _ = yol(on, nd + 1); v, w, ser, ab = [], [], [], []; aU, wU = kemikpay(a, KOL)
    for i in range(nk + 1):
        for j in range(nd + 1): t = i / nk; s = j / nd; g = np.sin(np.pi * s); v.append(ar(a[j], b[j], t) + V(0, -.02 * g * np.sin(np.pi * t), 0)); e = t * (1 - s) ** 2 * .85; w.append([e, wU[j, 0] * (1 - e), wU[j, 1] * (1 - e)]); ser.append(.5 * g * np.sin(np.pi * t)); ab.append((s, t))
    f = []
    for i in range(nk):
        for j in range(nd): p = i * (nd + 1) + j; f += [(p, p + 1, p + nd + 2), (p, p + nd + 2, p + nd + 1)]
    D_ = dict(v=np.array(v), f=np.array(f), ad=['gogus', 'kol_r', 'onkol_r'], w=np.array(w), ser=np.array(ser), tit=np.zeros(len(v)), dil=np.full(len(v), 3), ab=np.array(ab))
    return [A, B, C, D_]
def birlestir(L, KEM):
    v, f, W, o = [], [], [], 0; O = {k: [] for k in ('ser', 'tit', 'dil', 'ab')}
    for d in L:
        w = np.zeros((len(d['v']), len(KEM)))
        for k, a in enumerate(d['ad']): w[:, KEM.index(a)] += d['w'][:, k]
        v.append(d['v']); f.append(d['f'] + o); W.append(w / w.sum(1, keepdims=True)); o += len(d['v']); [O[k].append(d[k]) for k in O]
    v, f = np.concatenate(v), np.concatenate(f); a = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); f[a[:, 1] < 0] = f[a[:, 1] < 0][:, ::-1]; return dict(v=v, f=f, W=np.concatenate(W), **{k: np.concatenate(q) for k, q in O.items()})
if __name__ == '__main__':
    from gor import *; d = np.load(IS + 'yontu.npz'); v, f = ayna(d['v'], d['f']); KEM = [b[0] for b in iskelet.B]; z = birlestir(kur(3), KEM); zv, zf = ayna(z['v'], z['f']); print(len(birlestir(kur(1), KEM)['f']), 'zar üçgeni (tek kanat)')
    resim(IS + '../zar.jpg', [dict(v=v, f=f, renk=np.full((len(v), 3), .20)), dict(v=zv, f=zf, renk=np.full((len(zv), 3), (.34, .26, .2)), gec=np.full(len(zv), .8))], ['yan', 'on', 'arka', 'ust', 'alt', 'onust', 'kanat', 'sirt', ((-7, 5.5, 9), (0, 0, 0), 50)], 620, 3)
