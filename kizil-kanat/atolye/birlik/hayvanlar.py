"""Hayvanlar: koyun, inek, at, geyik (uzaklık alanıyla yontulur, 20 kemik) ve martı, karga (az çokgen, 7 kemik). Yürüyüş, dörtnal, otlama, düşme ters kinematikle kurulur.
PY hayvanlar.py yontu koyun,inek,...   PY hayvanlar.py klip   PY hayvanlar.py kus     (sonra pisir_birlik.py topla)"""
from ortak import *
import pickle
HAD = ['govde', 'bel', 'gogus', 'boyun1', 'boyun2', 'bas', 'kuyruk1', 'kuyruk2'] + [f'{a}_{b}_{c}' for c in 'lr' for a in ('on', 'ar') for b in ('ust', 'orta', 'alt')]
HANA = [-1, 0, 1, 2, 3, 4, 0, 6] + [2, 8, 9, 0, 11, 12, 2, 14, 15, 0, 17, 18]; HID = {a: i for i, a in enumerate(HAD)}
# oran tabloları (m): H omuz yüksekliği; eklemler (x, y, z) sağ yan; z ileri eksi
TUR = dict(
    at=dict(H=1.56, kalca=(0, 1.36, .62), bel=(0, 1.40, .10), gogus=(0, 1.36, -.44), boyun1=(0, 1.44, -.74), boyun2=(0, 1.82, -1.06), bas=(0, 2.02, -1.22), burun=(0, 1.66, -1.62), kuyruk1=(0, 1.42, .92), kuyruk2=(0, 1.10, 1.06), kuyruk3=(0, .62, 1.10),
            on=[(.17, 1.16, -.54), (.18, .90, -.40), (.17, .50, -.46), (.17, .0, -.50)], ar=[(.17, 1.24, .60), (.20, .92, .42), (.18, .56, .78), (.17, .0, .70)], r=dict(on=(.125, .085, .052, .040, .058), ar=(.20, .13, .060, .044, .060), boyun=(.20, .135, .105), bas=.115)),
    inek=dict(H=1.38, kalca=(0, 1.22, .68), bel=(0, 1.22, .10), gogus=(0, 1.16, -.50), boyun1=(0, 1.22, -.82), boyun2=(0, 1.30, -1.08), bas=(0, 1.36, -1.28), burun=(0, 1.08, -1.66), kuyruk1=(0, 1.32, .98), kuyruk2=(0, .92, 1.06), kuyruk3=(0, .50, 1.04),
            on=[(.20, .98, -.60), (.21, .74, -.48), (.19, .40, -.52), (.19, .0, -.54)], ar=[(.21, 1.06, .66), (.24, .76, .48), (.21, .46, .78), (.20, .0, .72)], r=dict(on=(.14, .095, .062, .048, .066), ar=(.20, .13, .070, .052, .068), boyun=(.21, .165, .13), bas=.13)),
    geyik=dict(H=1.12, kalca=(0, 1.00, .44), bel=(0, 1.00, .08), gogus=(0, .98, -.32), boyun1=(0, 1.04, -.52), boyun2=(0, 1.28, -.68), bas=(0, 1.44, -.76), burun=(0, 1.30, -1.05), kuyruk1=(0, 1.04, .66), kuyruk2=(0, .96, .72), kuyruk3=(0, .86, .74),
            on=[(.105, .84, -.38), (.11, .66, -.28), (.10, .36, -.33), (.10, .0, -.35)], ar=[(.11, .90, .42), (.125, .68, .28), (.11, .42, .56), (.105, .0, .50)], r=dict(on=(.085, .056, .032, .024, .034), ar=(.13, .085, .036, .026, .036), boyun=(.125, .080, .068), bas=.075)),
    koyun=dict(H=.74, kalca=(0, .60, .34), bel=(0, .61, .05), gogus=(0, .59, -.25), boyun1=(0, .64, -.40), boyun2=(0, .72, -.52), bas=(0, .79, -.60), burun=(0, .66, -.80), kuyruk1=(0, .62, .52), kuyruk2=(0, .50, .57), kuyruk3=(0, .38, .57),
            on=[(.11, .48, -.30), (.115, .37, -.24), (.105, .20, -.27), (.105, .0, -.28)], ar=[(.115, .52, .32), (.13, .38, .22), (.11, .22, .38), (.11, .0, .34)], r=dict(on=(.075, .048, .028, .023, .032), ar=(.10, .065, .032, .025, .034), boyun=(.13, .095, .070), bas=.066)))
RKH = dict(at=('#4f3626', '#35241a'), inek=('#efe8dc', '#2a2220'), geyik=('#8d5a33', '#6b4326'), koyun=('#cfc4ab', '#a89a7e'))
def eklem(ad):
    t = TUR[ad]; J = {'govde': t['kalca'], **{k: t[k] for k in ('bel', 'gogus', 'boyun1', 'boyun2', 'bas', 'kuyruk1', 'kuyruk2')}}
    for a in ('on', 'ar'):
        for i, b in enumerate(('ust', 'orta', 'alt')): x, y, z = t[a][i]; J[f'{a}_{b}_r'] = (x, y, z); J[f'{a}_{b}_l'] = (-x, y, z)
    return np.array([J[a] for a in HAD], float)
def parcalar(ad):
    """kemik başına kapsüller: [(kemik, a, b, ra, rb)] — hem gövde hem ağırlık için"""
    t = TUR[ad]; r = t['r']; P = [('boyun1', t['boyun1'], t['boyun2'], r['boyun'][0], r['boyun'][1]), ('boyun2', t['boyun2'], t['bas'], r['boyun'][1], r['boyun'][2]), ('kuyruk1', t['kuyruk1'], t['kuyruk2'], .035, .03), ('kuyruk2', t['kuyruk2'], t['kuyruk3'], .03, .02)]
    for a in ('on', 'ar'):
        q = t[a]; rr = r[a]
        for s, y in ((1, 'r'), (-1, 'l')): m = lambda p: A3(p[0] * s, p[1], p[2]); P += [(f'{a}_ust_{y}', m(q[0]), m(q[1]), rr[0], rr[1]), (f'{a}_orta_{y}', m(q[1]), m(q[2]), rr[1], rr[2]), (f'{a}_alt_{y}', m(q[2]), m(q[3]) + [0, .06 * t['H'], 0], rr[2], rr[3])]
    return P
def agirlik(V, F, K, T):
    ad = K['tur']; t = TUR[ad]; H = t['H']; A = np.zeros((len(V), 24)); D = {}
    for k, a, b, ra, rb in parcalar(ad): D[HID[k]] = np.minimum(D.get(HID[k], 9.), kap(V, a, b, ra, rb))
    J = eklem(ad); D[0] = kap(V, J[0], (J[0] + J[1]) / 2, .24 * H * .8); D[1] = kap(V, (J[0] + J[1]) / 2, (J[1] + J[2]) / 2, .25 * H * .8); D[2] = kap(V, (J[1] + J[2]) / 2, J[2] + (J[3] - J[2]) * .5, .25 * H * .8); D[5] = kap(V, t['bas'], t['burun'], t['r']['bas'] * 1.1, t['r']['bas'] * .7)
    for i, d in D.items(): sg = .035 * H if i >= 8 or i == 5 else .07 * H; A[:, i] = np.exp(-np.maximum(d, 0) / sg * 1.6) * np.where((V[:, 0] * (1 if HAD[i].endswith('r') else -1) < -.01) & (i >= 8), .02, 1)
    ub = V[:, 1] > .62 * H; A[:, [8, 11, 14, 17]] *= np.where(ub, .55, 1)[:, None]; A = A ** 2; A /= A.sum(1, keepdims=True); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    for _ in range(3): S = np.zeros_like(A); c = np.zeros(len(V)); [(np.add.at(S, E[:, a], A[E[:, b]]), np.add.at(c, E[:, a], 1)) for a, b in ((0, 1), (1, 0))]; A = A * .5 + S / np.maximum(c, 1)[:, None] * .5
    return A / A.sum(1, keepdims=True)
def yontu(ad):
    import time; t0 = time.time(); t = TUR[ad]; H = t['H']; r = t['r']; rn = np.random.default_rng(3); lo = (-.42 * H - .12, -.02, t['burun'][2] - .22); hi = (.42 * H + .12, (t['bas'][1] + .35) if ad != 'geyik' else t['bas'][1] + .25, t['kuyruk3'][2] + .22); g = Izgara(lo, hi, .0135 * max(H, .85)); P = g.P; ax = abs(P[:, 0]); Q = P.copy(); Q[:, 0] = ax; J = {a: j for a, j in zip(HAD, eklem(ad))}
    def alan(Q, P):
        c0, c1, c2 = J['govde'], J['bel'], J['gogus']; w = {'at': (.27, .29, .27), 'inek': (.31, .36, .30), 'geyik': (.185, .20, .185), 'koyun': (.135, .150, .135)}[ad]; b = kap(Q, A3(0, c0[1] - .10 * H, c0[2] - .02), A3(0, c1[1] - .16 * H, c1[2]), w[0] * .98, w[1]); b = smin(b, kap(Q, A3(0, c1[1] - .16 * H, c1[2]), A3(0, c2[1] - .13 * H, c2[2] - .04), w[1], w[2]), .10 * H); b = smin(b, elp(Q, A3(0, c0[1] - .03 * H, c0[2] + .10 * H), A3(w[0] * .95, .19 * H, .19 * H)), .07 * H)
        b = smax(b, Q[:, 0] - w[1] * .92, .05 * H); by = kap(Q, A3(*t['gogus']) + [0, .0, -.10 * H], t['boyun1'], r['boyun'][0] * 1.12, r['boyun'][0]); by = smin(by, boruY(Q, [A3(*t['boyun1']), A3(*t['boyun2']), A3(*t['bas'])], list(r['boyun']), .04), .05 * H); d = smin(b, by, .09 * H)
        for a in ('on', 'ar'):
            q = [A3(*p) for p in t[a]]; rr = r[a]; u = boruY(Q, [q[0], q[1], q[2]], [rr[0], rr[1], rr[2]], .05 * H); u = smin(u, elp(Q, q[1] + (q[0] - q[1]) * .35 + ([.02 * H, 0, .02 * H] if a == 'ar' else [.01 * H, 0, 0]), A3(rr[0] * .62, (q[0] - q[1])[1] * .75, rr[0] * 1.02)), .06 * H); bl = boruY(Q, [q[2], q[3] + [0, .075 * H, -.004 * H]], [rr[2], rr[3]], .03); bl = smin(bl, elp(Q, q[2], (rr[2] * 1.02,) * 3), .02); to = kap(Q, q[3] + [0, .075 * H, 0], q[3] + [0, .02 * H, -.035 * H], rr[3] * 1.05, rr[4] * 1.05); to = np.maximum(to, .004 - Q[:, 1]); d = smin(d, smin(u, smin(bl, to, .015), .03 * H), .055 * H)
        bs, bu = A3(*t['bas']), A3(*t['burun']); R = r['bas']; yo = birim(bu - bs); up = birim(np.cross(np.cross(yo, [0, 1, 0]), yo)); hd = boruY(Q, [bs - yo * R * .1, bs + (bu - bs) * .45, bu - yo * R * .35], [R * 1.12, R * .92, R * .62], .04); hd = smin(hd, elp(Q, bs + (bu - bs) * .34 - up * R * .42 + [R * .30, 0, 0], (R * .55, R * .72, R * 1.0)), .03); hd = smin(hd, elp(Q, bu - yo * R * .25, (R * .66, R * .58, R * .55)), .02); hd = smax(hd, -kap(Q, bu + yo * R * .3 - up * R * .20, bu - yo * R * .9 - up * R * .42 + [R * .55, 0, 0], .010, .006), .008); d = smin(d, hd, .035)
        ku = boruY(Q, [A3(*t['kuyruk1']) - [0, 0, .08 * H], A3(*t['kuyruk2']), A3(*t['kuyruk3'])], {'at': [.06, .092, .050], 'inek': [.035, .020, .034], 'geyik': [.05, .045, .02], 'koyun': [.06, .055, .035]}[ad], .03); d = smin(d, ku, .02 * H); return d, hd, ku, (bs, bu, yo, up, R)
    if ad == 'koyun': # yapağı: gövde ve boyunu saran kıvırcık kabuk
        def alan2(Q, P): d, hd, ku, k = alan(Q, P); y = P[:, 1]; yp = np.minimum(smin(kap(Q, A3(0, .520, .34), A3(0, .490, .05), .205, .235), kap(Q, A3(0, .490, .05), A3(0, .51, -.26), .235, .200), .05), smin(kap(Q, A3(0, .54, -.26), A3(0, .73, -.52), .185, .105), kap(Q, A3(0, .52, .36), A3(0, .50, .20), .215, .22), .05)); yp = smin(yp, elp(Q, A3(0, .84, -.565), (.065, .045, .07)), .03); n = gur(P, .040, 5, 2); yp = yp + .034 * (n - .55); return d, hd, ku, k, yp
        d, hd, ku, k, yp = alan2(Q, P); D = np.minimum(d, yp)
    else: d, hd, ku, k = alan(Q, P); D = d + .004 * H * (gur(P, .10 * H, 2) - .5)
    V, F = g.ag(D); c = bilesen(F, len(V)); n = np.bincount(c); F = F[(n > 600)[c][F].all(1)]; V, F, _ = temizle(V, F); N = koseN(V, F); Qv = V.copy(); Qv[:, 0] = abs(V[:, 0]); bs, bu, yo, up, R = k; x, y, z = V.T; r1, r2 = [lin(h) for h in RKH[ad]]; g1 = gur(V, .16 * H, 7, 4); g2 = gur(V, .035, 8, 3); C = kar(r1, r2, ss(.35, .7, g1)[:, None]) * (1 + .25 * (g2 - .5))[:, None]; pz = np.full(len(V), .72); tn = np.ones(len(V)) * 3.; bacak = ss(.44 * H, .30 * H, y); burun = ss(R * 1.1, R * .3, np.linalg.norm(V - bu, axis=1)); toy = ss(.055 * H, .035 * H, y)
    if ad == 'at': C = kar(C, lin('#17110d'), (bacak * .92)[:, None]); C = kar(C, lin('#1a1412'), (burun * .8)[:, None]); s_ = (V - bs) @ yo; bl = ss(.022, .010, abs(x)) * ss(-.02, .06, s_) * (N @ up > .3) * (np.linalg.norm(V - kar(bs, bu, .5), axis=1) < .33); C = kar(C, lin('#e4dccd'), bl[:, None]); kq = ss(.012, -.004, alan(Qv, V)[2]); C = kar(C, lin('#15100d'), kq[:, None]); pz[:] = .64; seker = (np.arctan2(z - 0, 1) > -9) & (x > 0) & (y < .28) & (z > 0); C = kar(C, lin('#ded6c8'), (seker * .9)[:, None]); tn = np.where((bl > .3) | (kq > .3) | seker | (bacak > .4), 0, 3.)
    if ad == 'inek': m = ss(.485, .515, gur(V, .42, 21, 3) + .06 * (gur(V, .06, 22) - .5) + .05 * ss(.9, 1.3, y)); C = kar(lin('#ece5d8') * (1 + .12 * (g2 - .5))[:, None], lin('#241d1b') * (1 + .5 * (g2 - .5))[:, None], m[:, None]); C = kar(C, lin('#c99a86'), (burun * .8)[:, None]); C = kar(C, lin('#e6dfd2'), (bacak * .8)[:, None]); meme = ss(.13, .10, np.linalg.norm((V - [0, .66, .42]) * [1, 1.3, 1], axis=1)); C = kar(C, lin('#d6a592'), meme[:, None]); tn = np.where(m > .5, 3., 0)
    if ad == 'geyik': kb = ss(.05, -.25, N[:, 1]) * ss(.45 * H, .60 * H, y); C = kar(C, lin('#cbb48f'), (kb * .85)[:, None]); ar = ss(t['kalca'][2] + .14, t['kalca'][2] + .22, z) * ss(.55, .75, y); C = kar(C, lin('#e6dcc6'), ar[:, None]); C = kar(C, lin('#2a1c14'), (burun * .85)[:, None]); C = kar(C, lin('#5c3a22'), (bacak * .5)[:, None]); tn[:] = 3; ben = ss(.60, .72, gur(V, .055, 31, 1)) * (y > .72) * (N[:, 1] > .1) * (z > -.35); C = kar(C, lin('#d9c6a2'), (ben * .55)[:, None])
    if ad == 'koyun': yv = alan2(Qv, V); yun = ss(.004, -.002, yv[4] - np.minimum(yv[0], 9)) ; kv = gur(V, .040, 5, 2); C = kar(lin('#c9bda3'), lin('#efe6d2'), ss(.35, .75, kv)[:, None]) * (.80 + .35 * ss(.30, .62, y))[:, None]; yz = lin('#3a302a'); C = kar(yz * (1 + .4 * (g2 - .5))[:, None], C, yun[:, None]); pz = np.where(yun > .5, .95, .75); tn = np.where(yun > .5, 3., 0.)
    C = kar(C, lin('#201a16'), (toy * .95)[:, None])
    for s in (1, -1): # göz, kulak içi
        e = bs + (bu - bs) * .20 + up * R * .28 + A3(s * R * .92, 0, 0); q = np.linalg.norm(V - e, axis=1); C = kar(C, lin('#0b0806'), ss(R * .26, R * .20, q)[:, None]); pz = np.where(q < R * .24, .2, pz)
    E = []
    def tup(ad_, Pn, rr, renk, kem, n=6, yassi=(1, 1), yk=None, puruz=.75): V_, F_ = _boru(Pn, rr, n, yassi, yk); lv, lf = _boru(np.asarray(Pn)[[0, len(Pn) // 2, -1]] if len(Pn) > 3 else Pn, np.asarray(rr)[[0, len(Pn) // 2, -1]] * 1.1 if len(Pn) > 3 else np.asarray(rr) * 1.1, 3 if n < 7 else 4, yassi, yk); c_ = np.tile(lin(renk), (len(V_), 1)) if isinstance(renk, str) else renk(V_); E.append(dict(ad=ad_, V=V_, F=F_, renk=c_, bag=HID[kem], pz=np.full(len(V_), puruz), mt=np.zeros(len(V_)), sn=np.zeros(len(V_)), gec=np.zeros(len(V_)), dusuk=(lv, lf), onem=.7, lod=(1, 1, 1 if ad_.startswith('boynuz') and ad == 'geyik' else 0)))
    from giyim import boru as _boru
    for s in (1, -1):
        k0 = bs - yo * R * .35 + up * R * .55 + A3(s * R * .75, 0, 0); kr = {'at': '#3d2718', 'inek': '#241d1b', 'geyik': '#7a4f2f', 'koyun': '#3a302a'}[ad]; L = {'at': .17, 'inek': .19, 'geyik': .15, 'koyun': .11}[ad]; yk_ = birim(A3(s * (.35 if ad in ('at', 'geyik') else 1.), 1.0 if ad in ('at', 'geyik') else (-.05 if ad == 'inek' else -.35), .25)); tup(f'kulak{s}', [k0, k0 + yk_ * L * .5, k0 + yk_ * L], np.array([.022, .036, .004]) * (L / .15), kr, 'bas', 5, (1, .4), A3(0, .2, 1))
        if ad == 'inek': b0 = bs - yo * R * .25 + up * R * .80 + A3(s * R * .55, 0, 0); tup(f'boynuz{s}', [b0, b0 + A3(s * .13, .03, 0), b0 + A3(s * .21, .12, -.05), b0 + A3(s * .20, .22, -.09)], [.030, .026, .018, .004], '#b9aa8c', 'bas', 6, puruz=.45)
        if ad == 'geyik':
            b0 = bs + up * R * .85 - yo * R * .2 + A3(s * R * .40, 0, 0); G = [A3(0, 0, 0), A3(s * .10, .16, .08), A3(s * .22, .34, .10), A3(s * .27, .54, .02), A3(s * .24, .72, -.10)]; tup(f'boynuz{s}', [b0 + q for q in G], [.022, .020, .017, .013, .004], '#8a7355', 'bas', 5)
            for i, (a, b_) in enumerate(((G[0] * .6 + G[1] * .4, A3(s * .02, .10, -.20)), (G[2], A3(s * .02, .16, -.17)), (G[3], A3(s * .10, .17, .08)))): tup(f'boynuzc{s}{i}', [b0 + a, b0 + a + b_ * .6, b0 + a + b_], [.014, .011, .003], '#a08a68', 'bas', 4)
    if ad == 'at': # yele: boyunun sırtında yassı şerit
        nk = A3(0, .644, .765); b1, b2, bb = A3(*t['boyun1']), A3(*t['boyun2']), A3(*t['bas']); q = [bb + up * R * .8 - yo * R * .1, bb + nk * .085, b2 + nk * .115, kar(b2, b1, .5) + nk * .145, b1 + nk * .165 + [0, 0, .06]]; tup('yele', q, [.05, .075, .085, .080, .035], lambda V_: kar(lin('#0f0b09'), lin('#2a1e17'), gur(V_, (.02, .06, .02), 4)[:, None]), 'boyun1', 6, (.42, 1.), A3(0, 1, .4)); E[-1]['bag'] = {'boyun1': .5, 'boyun2': .5}; tup('percem', [A3(*t['bas']) + up * R * .95, A3(*t['bas']) + up * R * 1.02 + yo * R * .5, A3(*t['bas']) + up * R * .78 + yo * R * 1.1], [.045, .05, .008], '#17110d', 'bas', 5, (1, .4), up)
    VV, FF, e = birles([(V, F, dict(renk=C, pz=pz, mt=np.zeros(len(V)), sn=tn, gec=np.zeros(len(V))))] + [(q['V'], q['F'], {k_: q[k_] for k_ in ('renk', 'pz', 'mt', 'sn', 'gec')}) for q in E]); NN = koseN(VV, FF); a = ao(VV, NN, Isin(VV, FF), 36, .5, .006, zemin=0.0); yy = yumusat(VV, FF, 5, .6); ci = np.clip(((VV - yy) * NN).sum(1) / .004, -1, 1); rk = e['renk'] * (1 + .22 * np.maximum(ci, 0) - .30 * np.maximum(-ci, 0))[:, None]
    np.savez(EJ + ad + '.npz', V=VV, F=FF, N=NN, ao=a, renk=np.clip(rk, .004, .95), pz=e['pz'], mt=e['mt'], sn=e['sn'], gec=e['gec'], kat=np.zeros(len(VV)), katad=np.array(['govde']), nb=len(V), nfb=len(F)); pickle.dump(dict(ad=HAD, tur=ad, isk=ad, ana=HANA, esya=E, ek=[], J=eklem(ad), yer=dict(kok=1), sP=V[:4], sW=np.zeros((4, 20))), open(EJ + ad + '.pkl', 'wb')); bak(EJ + ad + '_bak.png', VV, FF, np.clip(rk, 0, 1) * (.4 + .6 * a)[:, None], acilar=(20, 90, 200), boy=420, en=560, yukseklik=max(np.ptp(VV[:, 1]), np.ptp(VV[:, 2]) * .78) * 1.1, egim=(10, 8, 34)); print(f'  {ad}: {len(V)} köşe {time.time() - t0:.1f} sn', flush=True)
# ================================================================ HAREKET
from klip_ortak import S_, C_, R3
class Dort:
    """dört ayaklı pozu: gövde açıları + ayak hedefleri (tırnak ucu). Açılar derece; egim öne/aşağı +"""
    def __init__(s, ad, n): s.ad, s.n = ad, n; s.t = TUR[ad]; s.H = s.t['H']; s.J = eklem(ad); s.L = np.tile([0, 0, 0, 1.], (n, 20, 1)); s.k = np.zeros((n, 3)); s.uc = {f'{a}_{y}': np.array(s.t[a][3]) * [sg, 1, 1] for a in ('on', 'ar') for y, sg in (('r', 1), ('l', -1))}
    d1 = lambda s, v: np.broadcast_to(np.asarray(v, float), (s.n,))
    d3 = lambda s, v: np.broadcast_to(np.asarray(v, float), (s.n, 3))
    def fk(s):
        Q, P = np.zeros((s.n, 20, 4)), np.zeros((s.n, 20, 3))
        for i, p in enumerate(HANA):
            if p < 0: Q[:, i] = s.L[:, i]; P[:, i] = s.J[i] + s.k
            else: Q[:, i] = qmul(Q[:, p], s.L[:, i]); P[:, i] = P[:, p] + qrot(Q[:, p], s.J[i] - s.J[p])
        return Q, P
    def don(s, ad, yaw=0, egim=0, yan=0): i = HID[ad]; s.L[:, i] = qnorm(qmul(R3(s.d1(yaw), s.d1(egim), s.d1(yan)), s.L[:, i])); return s
    def kok(s, x=0, y=0, z=0): s.k = s.k + np.stack([s.d1(x), s.d1(y), s.d1(z)], 1); return s
    def boyun(s, egim, yaw=0, pay=(.45, .33, .22), basek=0): s.don('boyun1', s.d1(yaw) * .4, s.d1(egim) * pay[0]); s.don('boyun2', s.d1(yaw) * .35, s.d1(egim) * pay[1]); return s.don('bas', s.d1(yaw) * .25, s.d1(egim) * pay[2] + basek)
    def burun(s): Q, P = s.fk(); i = HID['bas']; return P[:, i] + qrot(Q[:, i], A3(*s.t['burun']) - s.J[i])
    def ayak(s, a, y, hedef, kivir=0.):
        """tırnağı hedefe; kivir: incik kemiğinin geriye katlanması (radyan)"""
        i = [HID[f'{a}_{b}_{y}'] for b in ('ust', 'orta', 'alt')]; uc0 = s.uc[f'{a}_{y}']; v3 = s.J[i[2]] - uc0; L3 = np.linalg.norm(v3); kv = s.d1(kivir); h = s.d3(hedef); d = qrot(qeks((1, 0, 0), kv * -1.), np.broadcast_to(v3, (s.n, 3))); C = h + d; Q, P = s.fk(); A = P[:, i[0]]; L1, L2 = np.linalg.norm(s.J[i[1]] - s.J[i[0]]), np.linalg.norm(s.J[i[2]] - s.J[i[1]]); e = C - A; D = np.linalg.norm(e, axis=1); D2 = np.clip(D, abs(L1 - L2) * 1.05, (L1 + L2) * .998); u = e / np.maximum(D, 1e-9)[:, None]; kut = np.tile([0, 0, 1. if a == 'on' else -1.], (s.n, 1)); kut = birim(kut - u * (kut * u).sum(1, keepdims=True)); ca = np.clip((L1 ** 2 + D2 ** 2 - L2 ** 2) / (2 * L1 * D2), -1, 1); E = A + u * (L1 * ca)[:, None] + kut * (L1 * np.sqrt(1 - ca ** 2))[:, None]; C2 = A + u * D2[:, None]
        M = lambda x, hh: (lambda x, hh: np.stack([x, hh, np.cross(x, hh)], -1))(birim(x), birim(hh - birim(x) * (hh * birim(x)).sum(-1, keepdims=True))); X = np.tile([1., 0, 0], (s.n, 1)); x0 = A3(1, 0, 0); G = [qden(M(E - A, X) @ M(s.J[i[1]] - s.J[i[0]], x0).T), qden(M(C2 - E, X) @ M(s.J[i[2]] - s.J[i[1]], x0).T), qden(M(h - C2, X) @ M(uc0 - s.J[i[2]], x0).T)]
        for j in range(3): Q, _ = s.fk(); s.L[:, i[j]] = qnorm(qmul(qinv(Q[:, HANA[i[j]]]), G[j]))
        return s
    def yere(s, aciklik=1.0):
        for a in ('on', 'ar'):
            for y in 'lr': s.ayak(a, y, s.uc[f'{a}_{y}'] * [aciklik, 1, 1])
        return s
    def adimla(s, faz, S, duty, kaldir, katla=(.95, .75)):
        """faz: {'ar_l': 0, ...} çevrim payı; S: basış uzunluğu; kaldir: ayağın yükselmesi"""
        t = np.arange(s.n) / (s.n - 1)
        for ay_, f in faz.items():
            a, y = ay_.split('_'); p = (t + f) % 1.; st = p < duty; q = np.where(st, p / duty, (p - duty) / (1 - duty)); e = q * q * (3 - 2 * q); z = np.where(st, q - .5, .5 - e) * S; h = np.where(st, 0, np.sin(math.pi * q) ** .8 * kaldir); kv = np.where(st, .30 * np.maximum(q - .55, 0) * 2, (.30 * (1 - q) ** 2 + katla[0 if a == 'on' else 1] * np.sin(math.pi * np.clip(q * 1.12, 0, 1)) ** 1.2) * (1 - .15 * q)); s.ayak(a, y, s.uc[ay_] + np.stack([0 * z, h, z], 1), kv)
        return s
def klipler(ad):
    H = TUR[ad]['H']; K = {}; kucuk = ad == 'koyun'
    def koy(k, h, dongu=1, hiz=0., olay=()): K[k] = (h.L, h.k, np.tile([0., 1.], (h.n, 1)), dict(dongu=dongu, hiz=hiz, olay=list(olay)))
    kuy = lambda h, g=1., k=1: h.don('kuyruk1', 14 * g * S_(h.n, 2 * k), 4 * C_(h.n, k)).don('kuyruk2', 20 * g * S_(h.n, 2 * k, -.12), 0)
    # otlama: burnu yere değdirecek boyun açısını ara
    def otla(n, nod):
        def egil(h, a, yw=0): h.don('gogus', 0, 8); h.don('boyun1', h.d1(yw) * .4, a); h.don('boyun2', h.d1(yw) * .3, .12 * a); return h.don('bas', h.d1(yw) * .3, -1.12 * a + 26)
        lo, hi = 25., 128.
        for _ in range(18): m = (lo + hi) / 2; h = egil(Dort(ad, 1).kok(0, -.045 * H), np.array([m])); lo, hi = (m, hi) if h.burun()[0, 1] > .035 * H + .015 else (lo, m)
        h = Dort(ad, n).kok(.006 * H * S_(n), -.045 * H + .004 * H * C_(n)); egil(h, lo + nod, 9 * S_(n) + 4 * S_(n, 3, .2)); return kuy(h.yere(1.05), 1.2, 2)
    n = 121; koy('dur', otla(n, -3 * np.maximum(S_(n, 6), 0) ** 2 - 5 * np.maximum(S_(n, 1, .3), 0) ** 4)); n = 91; h = Dort(ad, n).kok(.005 * H * S_(n), .003 * H * C_(n)); h.boyun((-6 if ad in ('at', 'geyik') else -12) + 2 * S_(n, 2), 30 * np.tanh(2.2 * S_(n)), (.4, .35, .25), 4); koy('bak', kuy(h.yere(), .7, 2))
    T = {'at': 1.12, 'inek': 1.25, 'geyik': .95, 'koyun': .78}[ad]; n = round(T * 30) + 1; S = {'at': .92, 'inek': .80, 'geyik': .95, 'koyun': .78}[ad] * H; d = .64; h = Dort(ad, n).kok(0, -.012 * H + .010 * H * C_(n, 2)); h.don('govde', 2.2 * S_(n), 0, 1.5 * C_(n)).don('gogus', -2.5 * S_(n), 0).boyun(8 + 5 * S_(n, 2, .1), 3 * S_(n)); koy('yuru', kuy(h.adimla({'ar_l': 0, 'on_l': .77, 'ar_r': .5, 'on_r': .27}, S, d, .10 * H), .6), hiz=S / (d * T))
    T = {'at': .50, 'inek': .56, 'geyik': .47, 'koyun': .40}[ad]; n = round(T * 30) + 1; T = (n - 1) / 30; S = {'at': 1.02, 'inek': .92, 'geyik': 1.15, 'koyun': 1.05}[ad] * H; d = .27; zp = {'at': .055, 'inek': .045, 'geyik': .11, 'koyun': .10}[ad] * H; h = Dort(ad, n).kok(0, -.035 * H + zp * S_(n, 1, .62), .02 * H * C_(n)); h.don('govde', 0, 6.5 * S_(n, 1, .05)).don('bel', 0, -7 * S_(n, 1, .02)).don('gogus', 0, -4 * S_(n, 1, .0)).boyun((16 if ad != 'geyik' else 2) + 9 * S_(n, 1, .30), 0, (.4, .35, .25), -4); h.don('kuyruk1', 0, -38 + 8 * S_(n), 0).don('kuyruk2', 0, -18 + 12 * S_(n, 1, -.2)); koy('kos', h.adimla({'ar_l': 0, 'ar_r': .90, 'on_l': .58, 'on_r': .45}, S, d, .20 * H, (1.35, 1.0)), hiz=S / (d * T))
    n = 49; rn = np.random.default_rng(2); tr = sum(S_(n, f, rn.random()) for f in (9, 11, 13)) * .004 * H; h = Dort(ad, n).kok(tr, -.17 * H + tr, .02 * H); h.don('gogus', 0, 7).boyun(58 + 4 * S_(n), 0, (.6, .3, .1), 10).don('kuyruk1', 0, 30).don('kuyruk2', 0, 20); koy('kork', h.yere(1.25))
    def cirpin(n, g):
        h = Dort(ad, n); h.don('govde', 10 * S_(n), 8 * C_(n)).don('bel', 8 * S_(n, 1, .3), 12 * S_(n, 2)).boyun(-14 + 24 * S_(n, 2, .1), 34 * S_(n), (.4, .35, .25))
        for ay_, f in (('on_l', 0), ('on_r', .45), ('ar_l', .25), ('ar_r', .7)): a, y = ay_.split('_'); s_, c = S_(n, 2, f), C_(n, 2, f); h.ayak(a, y, h.uc[ay_] + np.stack([.05 * H * (1 if y == 'r' else -1) + 0 * s_, .20 * H + .11 * H * s_, .26 * H * g * c + (.05 if a == 'ar' else -.05) * H], 1), .5 + .5 * s_)
        return kuy(h, 2.2, 2)
    koy('ucus', cirpin(28, 1.)); koy('tut', cirpin(37, .8))
    # yana devrilip ölme
    n = 40; t = np.arange(n) / (n - 1); w = ss(.12, .62, t) ** 1.4; ses = np.where(t > .62, np.sin((t - .62) / .38 * math.pi * 2) * np.exp(-(t - .62) * 9), 0); R = {'at': .29, 'inek': .34, 'geyik': .19, 'koyun': .25}[ad]; yb = TUR[ad]['kalca'][1]; h = Dort(ad, n); h.kok(-.32 * H * w, (R - yb) * w - .06 * H * np.sin(math.pi * np.clip(t / .25, 0, 1)) + .05 * H * ses, 0); h.don('govde', 0, 0, -(88 * w + 5 * ses)); h.boyun(-10 + 34 * w, 0, (.45, .33, .22)).don('boyun1', 0, 0, -10 * w + 14 * ses)
    for a in ('on', 'ar'):
        for y in 'lr': g = 1 if y == 'l' else -1; h.don(f'{a}_ust_{y}', 0, (-16 if a == 'on' else 14) * w * (1 + .4 * g), (6 if y == 'l' else 0) * w).don(f'{a}_orta_{y}', 0, (10 if a == 'on' else -12) * w * (1 - .5 * g)).don(f'{a}_alt_{y}', 0, (-14 if a == 'on' else 10) * w * (1 + .3 * g))
    koy('ol', h, 0); return K
def serit(ad, K, yol):
    from PIL import Image, ImageDraw
    kare, Sx = 12, 104; H = TUR[ad]['H']; m = 46 / max(H, .7) * .95; I = Image.new('RGB', (Sx * kare, Sx * len(K)), (236,) * 3); d = ImageDraw.Draw(I)
    for r, (k, (L, kk, ek, b)) in enumerate(K.items()):
        h = Dort(ad, len(L)); h.L, h.k = L, kk; Q, P = h.fk(); bu = h.burun()
        for j, f in enumerate(np.linspace(0, len(L) - 1, kare).astype(int)):
            x0, y0 = j * Sx + Sx / 2, r * Sx + Sx - 12; pt = lambda p: (x0 - p[2] * m * .8 + p[0] * m * .25, y0 - p[1] * m + p[0] * m * .12); d.line([(j * Sx, y0), (j * Sx + Sx, y0)], fill=(190,) * 3)
            for i, p in enumerate(HANA):
                if p >= 0 and not (p in (0, 2) and i >= 8): d.line([pt(P[f, p]), pt(P[f, i])], fill=(200, 40, 40) if HAD[i].endswith('_r') else (40, 60, 200) if HAD[i].endswith('_l') else (20,) * 3, width=2)
                elif p >= 0: d.line([pt(P[f, p]), pt(P[f, i])], fill=(150,) * 3)
            for a in ('on', 'ar'):
                for y in 'lr': i = HID[f'{a}_alt_{y}']; d.line([pt(P[f, i]), pt(P[f, i] + qrot(Q[f, i], h.uc[f'{a}_{y}'] - h.J[i]))], fill=(200, 40, 40) if y == 'r' else (40, 60, 200), width=2)
            d.line([pt(P[f, 5]), pt(bu[f])], fill=(230, 140, 0), width=3); d.text((j * Sx + 2, r * Sx + 1), f'{k if j == 0 else ""} {f}', fill=(0, 0, 0))
    I.save(yol)
# ================================================================ KUŞLAR
KAD = ['govde', 'bas', 'kanat_l', 'kanat2_l', 'kanat_r', 'kanat2_r', 'kuyruk']; KANA = [-1, 0, 0, 2, 0, 4, 0]; KID = {a: i for i, a in enumerate(KAD)}
KUS = dict(marti=dict(b=1.30, govde='#eceae4', kanat='#a9b0b6', uc='#1b1a1a', gaga='#d9952e', s=1.0), karga=dict(b=1.02, govde='#17171a', kanat='#1c1c21', uc='#0f0f12', gaga='#2a2a2c', s=.95))
def kus(ad):
    k = KUS[ad]; s = k['s']; b = k['b'] / 2; J = np.array([(0, .16, 0), (0, .19, -.15 * s), (-.045, .20, -.05), (-.045 - b * .42, .205, -.02), (.045, .20, -.05), (.045 + b * .42, .205, -.02), (0, .17, .15 * s)]); from giyim import boru; D = {}
    for d in range(3):
        P = []
        def par(v, f, renk, kem, iki=False): v = np.asarray(v, float); f = np.asarray(f); r = np.tile(lin(renk), (len(v), 1)) if isinstance(renk, str) else np.asarray(renk); n = koseN(v, f); P.append((v, f, dict(n=n, r=np.concatenate([r, np.tile([.75, 0.], (len(v), 1))], 1), k=np.stack([np.full(len(v), kem) if np.isscalar(kem) else np.asarray(kem)] + [np.zeros(len(v), int)] * 3, 1).astype('u1'), w=np.tile([255, 0, 0, 0], (len(v), 1)).astype('u1'), g=np.zeros(len(v)))))
        n = (7, 5, 3)[d]; z = [(-.17, .024), (-.10, .050), (.0, .066), (.12, .046), (.22, .012)] if d == 0 else [(-.17, .03), (.0, .066), (.22, .012)]; v, f = boru([(0, .17 + .02 * (a < 0) * 1, a * s) for a, _ in z], [r_ * s for _, r_ in z], n, (1, .92), A3(0, 1, 0)); par(v, f, k['govde'], 0)
        if d < 2: v, f = boru([(0, .195, -.13 * s), (0, .215, -.19 * s), (0, .205, -.245 * s)], [.030, .038, .018], (6, 4)[d], (1, 1)); par(v, f, k['govde'], 1); v, f = boru([(0, .204, -.24 * s), (0, .192, -.305 * s)], [.013, .003], 3); par(v, f, k['gaga'], 1)
        v = np.array([(0, .175, .17 * s), (-.055, .17, .33 * s), (0, .165, .30 * s), (.055, .17, .33 * s)]); par(v, [(0, 1, 2), (0, 2, 3)], k['govde'], 6)
        for sg, y in ((1, 'r'), (-1, 'l')):
            i, j = KID['kanat_' + y], KID['kanat2_' + y]; x = lambda t: sg * (.045 + t * b * .95); r1, r2, r3 = lin(k['kanat']), lin(k['kanat']) * .85, lin(k['uc'])
            v = np.array([(x(0), .20, -.105 * s), (x(0), .19, .085 * s), (x(.44), .208, -.115 * s), (x(.44), .20, .070 * s)]); par(v, [(0, 1, 3), (0, 3, 2)], np.array([r1, r2, r1, r2]), i); v = np.array([(x(.44), .208, -.115 * s), (x(.44), .20, .070 * s), (x(.78), .205, -.060 * s), (x(.76), .20, .062 * s), (x(1.0), .20, .035 * s)]); par(v, [(0, 1, 3), (0, 3, 2), (2, 3, 4)], np.array([r1, r2, r1 * .9, r3, r3]), j)
        v, f, e = birles(P); D.update({f'v{d}': v, f'i{d}': f, f'n{d}': e['n'], f'r{d}': e['r'], f'k{d}': e['k'], f'w{d}': e['w'], f'g{d}': e['g']})
    np.savez(EJ + ad + '_oyun.npz', renkli=1, **D); pickle.dump(dict(J=J, ek=[], yer=dict(kok=1), isk='kus', ad=KAD, ana=KANA), open(EJ + ad + '_oyun.pkl', 'wb')); print(ad, [len(D[f'i{d}']) for d in range(3)])
def kus_klip():
    def yap(n, dongu, ka, kb, sup=0, sup2=0, govde=0, bur=0): # ka: kol yukarı (derece), kb: el, sup: geri süpürme
        L = np.tile([0, 0, 0, 1.], (n, 7, 1)); f = lambda v: np.broadcast_to(np.asarray(v, float), (n,)); k = np.zeros((n, 3)); k[:, 1] = f(govde)
        for y, sg in (('r', 1), ('l', -1)): L[:, KID['kanat_' + y]] = R3(sg * f(sup), -f(bur) * 1., -sg * f(ka)); L[:, KID['kanat2_' + y]] = R3(sg * f(sup2), 0, -sg * f(kb))
        return (L, k, np.tile([0., 1.], (n, 1)), dict(dongu=dongu, hiz=0., olay=[]))
    n = 14; a = np.arange(n) / (n - 1) * 2 * math.pi; uc = yap(n, 1, 14 + 40 * np.cos(a), -8 + 34 * np.cos(a - .9), 6 * np.sin(a), 16 * np.maximum(-np.sin(a), 0), -.035 * np.cos(a - .3), 10 * np.sin(a)); n = 61; suz = yap(n, 1, 7 + 2 * S_(n), -7 + 3 * S_(n, 1, .2), 4, 10 + 3 * S_(n, 2)); dur = yap(n, 1, -24, -4, 62, 24, -.02 + .003 * S_(n, 2)); dur[0][:, 1] = R3(28 * np.tanh(3 * S_(n)), 5 * S_(n, 3), 0); return dict(uc=uc, suz=suz, dur=dur)
if __name__ == '__main__':
    if sys.argv[1] == 'yontu': [yontu(a) for a in sys.argv[2].split(',')]
    if sys.argv[1] == 'klip':
        S = {a: klipler(a) for a in TUR}; S['kus'] = kus_klip(); isk = {a: dict(ad=HAD, ana=HANA, bas=[4, 5]) for a in TUR}; isk['kus'] = dict(ad=KAD, ana=KANA); pickle.dump(dict(set=S, isk=isk), open(EJ + 'hayvan_klip.pkl', 'wb')); [serit(a, S[a], EJ + f'hklip_{a}.png') for a in TUR]; print({a: {k: (len(v[0]), round(v[3]['hiz'], 1)) for k, v in s_.items()} for a, s_ in S.items()})
    if sys.argv[1] == 'kus': kus('marti'); kus('karga')
