"""Kambur balina, 14 m. Gövde, yüzgeç ve kuyruk eğri yüzeylerden kurulur; ayrıntı (boğaz yivleri, baş yumruları, midyeler, yaralar) aynı eğri yüzeyin üstünde yükseklik olarak hesaplanıp dokuya yazılır (ışınla pişirme gerekmez).
PY liman_balina.py doku   -> LEJ/doku_balina0.npz (ön yarı + yüzgecin iki yüzü), doku_balina1.npz (arka yarı + kuyruğun iki yüzü)      PY liman_balina.py ag -> LEJ/arac_balina.npz
İskelet: omur 9 kemik (b0 baş .. b8 kuyruk kökü), kuyruk uçları kl kr, yüzgeçler yl1 yl2 yr1 yr2. Köken gövdenin ortası (y 0 = eksen), ön -Z. Hareketi js/29-arac-liman.js."""
from liman_arac import *
ZT = np.array([-7.0, -6.86, -6.5, -5.9, -5.1, -4.1, -3.0, -1.8, -.4, 1.0, 2.2, 3.3, 4.3, 5.2, 5.9, 6.4])
WT = np.array([.10, .44, .80, 1.08, 1.30, 1.50, 1.66, 1.72, 1.64, 1.42, 1.13, .82, .54, .33, .26, .20])
HU = np.array([.06, .16, .27, .37, .50, .72, .98, 1.18, 1.28, 1.24, 1.12, .88, .66, .46, .26, .10])
HB = np.array([.08, .34, .74, 1.14, 1.48, 1.74, 1.82, 1.72, 1.48, 1.20, .97, .77, .60, .44, .26, .10])
YC = np.array([-.02, -.02, .0, .02, .03, .03, .0, .0, .0, .02, .05, .08, .10, .10, .08, .06])
from scipy.interpolate import PchipInterpolator as PCH
w_, hu_, hb_, yc_ = [PCH(ZT, a) for a in (WT, HU, HB, YC)]
UZ, V0, V1 = 6.86, .012, .700   # bir katmanın gövde boyu (m); çevrenin dokudaki aralığı
def govde(z, th):
    """gövde yüzeyi: th 0 sırt .. pi karın; sağ yan (+X)"""
    z = np.clip(z, -7., 6.4); a = np.asarray(th, float); s, c = np.sin(a), np.cos(a); bas = ss(-3.2, -5.6, z); e1 = 1 - .22 * bas; x = w_(z) * np.sign(s) * abs(s) ** e1; y = yc_(z) + np.where(c > 0, hu_(z) * np.sign(c) * abs(c) ** (1 + .25 * bas), -hb_(z) * abs(c) ** (1 - .10 * bas)); return np.stack(np.broadcast_arrays(x, y, z), -1)
R0 = np.random.default_rng(12)
def yumru(): # baş yumruları: (z, th, r, h)
    L = [(-6.62 + i * .42, .0 + .02 * (i % 2), .085, .050) for i in range(6)]; L += [(-6.55 + i * .44, .80 + .05 * (i % 2), .088, .055) for i in range(7)]; L += [(-6.45 + i * .46, 1.18 + .06 * math.sin(i), .075, .045) for i in range(6)]; L += [(-6.55 + i * .43, 2.02 + .05 * (i % 2), .095, .060) for i in range(7)]; L += [(-6.35 + i * .5, 2.32 + .06 * (i % 2), .075, .045) for i in range(4)]; return L
def kabarti(z, th, P):
    """-> (yükseklik m, midye 0-1, yiv 0-1, göz 0-1)"""
    H = np.zeros_like(z); x, y = P[..., 0], P[..., 1]
    k = ss(1.62, 1.86, th) * ss(1.25, .1, z) * ss(-6.95, -6.4, z); n = 12.5; f = (math.pi - th) / (math.pi - 1.66) * n; f = f + .10 * np.sin(z * 1.3 + f) ; d = abs(f - np.floor(f) - .5) * 2; yiv = ss(.62, .96, d) * k; H = H - .070 * yiv + .020 * (1 - d ** 2) * k       # boğaz yivleri
    ym = np.interp(z, [-7., -6.2, -5.2, -4.5, -4.05, -3.8], [-.04, -.10, -.16, -.30, -.55, -.95]); dm = np.where(z < -3.78, abs(y - ym) / np.sqrt(1 + np.gradient(np.interp(np.linspace(-7, -3.8, 60), [-7., -6.2, -5.2, -4.5, -4.05, -3.8], [-.04, -.10, -.16, -.30, -.55, -.95])).max() * 0 + .6), 9.); H = H - .055 * np.exp(-(dm / .028) ** 2) + .035 * np.exp(-((y - ym + .10) / .07) ** 2) * (z < -3.9) * (th > 1.2)  # ağız çizgisi, dudak
    for zz, t, r, h in yumru(): q = np.hypot(z - zz, (th - t) * np.maximum(w_(np.clip(zz, -7, 6.4)), .3)); H = H + h * np.exp(-(q / (r * .72)) ** 2)
    ez, ey = -3.62, -.40; q = np.hypot((z - ez) / 1.5, y - ey); on = th > .6; H = H + on * (.075 * np.exp(-(q / .13) ** 2) - .035 * np.exp(-(q / .036) ** 2)); goz = on * ss(.075, .045, np.hypot((z - ez) / 1.6, y - ey)); kap_ = on * np.exp(-((np.hypot((z - ez) / 1.5, y - ey) - .10) / .022) ** 2); H = H + .022 * kap_
    q = np.hypot((z + 4.42) / 1.8, x); H = H + .085 * np.exp(-(q / .20) ** 2) * (th < .6) - .075 * np.exp(-((x - .055 - .03 * (z + 4.42)) / .020) ** 2) * ss(.24, .12, abs(z + 4.42)) * (th < .6)  # hava deliği
    for i in range(9): zz = 2.75 + i * .34; H = H + .055 * np.exp(-((z - zz) / .11) ** 2 - (x / .13) ** 2) * (th < .8)  # kuyruk sapındaki boğumlar
    Q = P.reshape(-1, 3); n1, n2, n3 = [gur(Q, o, t, k_).reshape(z.shape) for o, t, k_ in ((.55, 3, 4), (.11, 5, 3), ((.05, .05, .20), 7, 2))]; H = H + .030 * (n1 - .5) + .009 * (n2 - .5) + .004 * (n3 - .5)
    return H, midye(P, th, z), yiv, goz
def midye(P, th, z):
    Q = P.reshape(-1, 3); a = gur(Q, .34, 21, 3).reshape(z.shape); yer = ss(-5.6, -6.7, z) * ss(1.5, 2.2, th) + .7 * ss(2.0, 2.4, th) * ss(-4.2, -6.2, z) + .55 * ss(5.4, 6.3, z); return ss(.60, .72, a * .75 + .30 * yer) * ss(.05, .5, yer)
def midyeBoy(P, m):
    from scipy.spatial import cKDTree as KD
    Q = P.reshape(-1, 3); rn = np.random.default_rng(4); ix = np.where(m.ravel() > .25)[0]
    if not len(ix): return np.zeros(m.shape)
    c = Q[rn.choice(ix, min(1400, len(ix)), replace=False)]; d, i = KD(c).query(Q); r = rn.uniform(.020, .052, len(c))[i]; t = np.clip(1 - (d / r) ** 2, 0, 1); return (np.sqrt(t) * r * .9 - .7 * r * np.clip(1 - (d / (r * .42)) ** 2, 0, 1)).reshape(m.shape)
def deri(P, th_u, z, H, mb, yiv, goz, ak, s_u, s_v, sirt=1.0):
    """renk, normal, pürüz: ak = beyaz pay 0-1; s_u s_v: piksel başına metre"""
    H = H + mb; gx = np.gradient(H, axis=1) / s_u; gy = np.gradient(H, axis=0) / s_v; n = birim(np.stack([-gx, -gy, np.ones_like(H)], -1)); from scipy.ndimage import gaussian_filter as GF; oy = np.clip((H - GF(H, 7)) / .018, -1, 1); Q = P.reshape(-1, 3); g = lambda o, t, k=3: gur(Q, o, t, k).reshape(z.shape)
    a1, a2, a3 = g(.9, 31, 4), g(.16, 32, 4), g(.05, 33, 2); kara = kar(lin('#171b1f'), lin('#2f363b'), np.clip(.55 * a1 + .45 * a2, 0, 1)[..., None]); bey = kar(lin('#8f918c'), lin('#cfcdc4'), a2[..., None]); C = kar(kara, bey, np.clip(ak, 0, 1)[..., None])
    ciz = np.zeros_like(z); rn = np.random.default_rng(9) # diş izi, sürtünme çizikleri, yuvarlak yaralar
    for _ in range(46): c = Q[rn.integers(len(Q))]; d = birim(rn.normal(size=3) * [1, 1, 2.2]); L = rn.uniform(.2, 1.1); q = (Q - c); t = q @ d; e = np.linalg.norm(q - t[:, None] * d, axis=1); ciz = np.maximum(ciz, ((abs(t) < L) * np.exp(-(e / .011) ** 2) * rn.uniform(.3, .9)).reshape(z.shape))
    for _ in range(34): c = Q[rn.integers(len(Q))]; r = rn.uniform(.03, .09); e = np.linalg.norm(Q - c, axis=1).reshape(z.shape); ciz = np.maximum(ciz, np.exp(-((e - r * (.8 + .5 * a2)) / .014) ** 2) * rn.uniform(.12, .45) * ss(.35, .6, a3 * .5 + a2 * .5))
    C = kar(C, lin('#a9aaa4'), (.42 * ciz)[..., None]); C = kar(C, lin('#b3a88e') * (.75 + .5 * a3)[..., None], np.clip(ss(.004, .016, mb) * .9, 0, 1)[..., None]); C = C * (1 + .22 * np.maximum(oy, 0) - .50 * np.maximum(-oy, 0))[..., None]; C = kar(C, C * .45, yiv[..., None] * .7); C = kar(C, lin('#050505'), goz[..., None])
    p = np.clip(.40 + .16 * (a2 - .5) + .45 * ss(.004, .016, mb) + .10 * yiv - .30 * goz + .06 * ciz, .12, .95); return C, np.concatenate([n[..., :2] * .5 + .5, p[..., None]], -1)
def ucgen_(v): return v
# ---------------------------------------------------------------- yüzgeç ve kuyruk: s 0 kök .. 1 uç; q 0 ön kenar .. 1 arka kenar
YK, YD, YL = A3(1.18, -.92, -2.75), birim(A3(.80, -.20, .57)), 4.5; YA = birim(np.cross(YD, birim(A3(-.10, .97, .22)))); YA = -YA if YA[2] < 0 else YA; YN = birim(np.cross(YA, YD)); YN = YN if YN[1] > 0 else -YN   # kök, boy yönü, en yönü (arkaya), üst normal
def yuzgec(s, q, ust):
    s, q = np.broadcast_arrays(np.asarray(s, float), np.asarray(q, float)); c = .98 * (.86 + .30 * np.sin(np.clip(s * 1.3, 0, 1) * math.pi) * .5) * np.sqrt(np.clip(1 - s ** 5, 0, 1)) * (1 - .32 * s) ; yum = .055 * abs(np.sin(s * math.pi * 9.5)) * ss(.04, .18, s) * ss(1.0, .9, s); on = -.42 * c - yum * (1 - q) ** 2 + .30 * s ** 2; k = .19 * (1 - .72 * s) * np.sqrt(np.clip(1 - s ** 6, 0, 1)); z = np.sqrt(np.clip(q * (1 - q) * 4, 0, 1)) * (1 - .35 * q); return YK + YD * (s * YL)[..., None] + YA * (on + q * c)[..., None] + YN * ((1 if ust else -1) * k * z)[..., None]
def kuyruk(s, q, ust):
    s, q = np.broadcast_arrays(np.asarray(s, float), np.asarray(q, float)); x = 2.45 * s; oz = 5.55 + .30 * s + 1.25 * s ** 1.7; ar = 7.02 + .30 * ss(0, .25, s) - .02 * s + .05 * np.sin(s * 40) * ss(.1, .3, s) * ss(1, .85, s) - .28 * ss(.16, 0, s); ar = np.maximum(ar - .10 * s ** 4, oz + .015); k = (.17 * (1 - s) ** 1.2 + .018) * np.sqrt(np.clip(q * (1 - q) * 4, 0, 1)) * (1 - .45 * q); return np.stack(np.broadcast_arrays(x + .02, .07 + (1 if ust else -1) * k - .12 * s ** 2, oz + q * (ar - oz)), -1)
SV0, SV1 = .728, .988 # şerit: dokunun alt payı; iki yarı yan yana
def serit_uv(s, q, sag): return np.stack(np.broadcast_arrays((.012 + .476 * np.asarray(s, float)) + (.5 if sag else 0), SV0 + (SV1 - SV0) * np.asarray(q, float)), -1)
def govde_uv(z, th, kat): return np.stack(np.broadcast_arrays(.02 + .96 * (np.asarray(z, float) - (-7.0 + UZ * .98 * kat)) / (UZ * .98), V0 + (V1 - V0) * np.asarray(th, float) / math.pi), -1)
def doku():
    from PIL import Image
    N = 512; v, u = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing='ij'); On = []
    for kat in (0, 1):
        z = -7.0 + UZ * .98 * kat + (u - .02) / .96 * (UZ * .98); th = abs((v - V0) / (V1 - V0) * math.pi); th = np.where(th > math.pi, 2 * math.pi - th, th); P = govde(z, th); H, m, yiv, goz = kabarti(z, th, P); mb = midyeBoy(P, m * (v < SV0 - .01)); kr = np.linalg.norm(np.gradient(P, axis=0), axis=-1); kr = np.maximum(kr, .004)
        Q = P.reshape(-1, 3); a = gur(Q, .75, 41, 4).reshape(z.shape); b = gur(Q, .20, 42, 3).reshape(z.shape); ak = ss(.50, .62, a * .6 + b * .2 + .34 * ss(1.9, 2.7, th) * ss(1.4, -1., z) + .05) * ss(1.75, 2.2, th) * .8; C, E = deri(P, th, z, H, mb, yiv, goz, ak, UZ * .98 / .96 / N, kr)
        # şerit: yüzgecin (kat 0) ya da kuyruğun (kat 1) üst ve alt yüzü
        for sag in (0, 1):
            m_ = (v >= SV0 - .012) & ((u >= .5) == bool(sag)); s = np.clip((u - .012 - .5 * sag) / .476, 0, 1); q = np.clip((v - SV0) / (SV1 - SV0), 0, 1); F = yuzgec if kat == 0 else kuyruk; P2 = F(s, q, sag == 0); Q = P2.reshape(-1, 3); a = gur(Q, .5, 51, 4).reshape(s.shape); b = gur(Q, .13, 52, 3).reshape(s.shape); hh = .010 * (b - .5) + .016 * (a - .5) + (.030 * np.exp(-((q - .03) / .05) ** 2) * abs(np.sin(s * math.pi * 9.5)) if kat == 0 else .010 * np.sin(s * 30 + q * 6) * ss(.4, 1, q)); md = ss(.60, .72, a * .7 + b * .1 + .32 * (ss(.10, 0, q) if kat == 0 else ss(.80, 1, s) + .5 * ss(.1, 0, q))) * (ss(.35, .05, q) if kat == 0 else 1); mb2 = midyeBoy(P2, md)
            ak2 = (ss(.40, .60, a * .7 + b * .3 + .30) if sag else ss(.62, .74, a * .6 + b * .3 + .22 * ss(.3, 0, q))) if kat == 0 else (ss(.42, .56, a * .55 + b * .25 + .34 * np.sin(math.pi * np.clip(q, 0, 1)) * ss(1.05, .7, s)) if sag else ss(.78, .9, a)); L = (YL if kat == 0 else 2.6) / .476 / N; W = (1.05 if kat == 0 else 1.5) / (SV1 - SV0) / N; C2, E2 = deri(P2, None, s, hh, mb2, 0 * s, 0 * s, ak2, L, W); C[m_] = C2[m_]; E[m_] = E2[m_]
        np.savez_compressed(LEJ + f'doku_balina{kat}.npz', renk=np.clip(C, .003, .9).astype('f4'), ek=np.clip(E, 0, 1).astype('f4')); On.append(np.concatenate([srgb(np.clip(C * 1.8, 0, 1)), E], 0))
    Image.fromarray((np.concatenate(On, 1) * 255).astype('u1')).save(LEJ + 'balina_doku.png'); print('balina dokusu')
# ---------------------------------------------------------------- ağ
JZ = [-4.7, -3.2, -1.5, .3, 1.9, 3.2, 4.4, 5.45]; KC = [-6.2] + [(JZ[i] + JZ[i + 1]) / 2 for i in range(7)] + [6.3]
def agirlikZ(z):
    """omur: iki komşu kemik ve ikincinin payı"""
    z = np.asarray(z, float); i = np.clip(np.searchsorted(KC, z) - 1, 0, 7); a, b = np.array(KC)[i], np.array(KC)[i + 1]; return i, i + 1, ss(0, 1, np.clip((z - a) / (b - a), 0, 1))
def ag():
    O = {}
    for d in range(3):
        Pr = []; nz, nt = ((46, 15), (24, 8), (12, 5))[d]
        def ekle(P, uv, kat, p1, p2, w, dis=True):
            nv, nu = P.shape[:2]; N = _izN2(P); q = np.array([(j * nu + i, (j + 1) * nu + i, (j + 1) * nu + i + 1, j * nu + i + 1) for j in range(nv - 1) for i in range(nu - 1)]); F = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); V = P.reshape(-1, 3); N = N.reshape(-1, 3); a = np.linalg.norm(yuzN(V, F), axis=1); F = F[a > 1e-7]; Pr.append((V, F, dict(N=N, uv=uv.reshape(-1, 2), kat=np.full(len(V), kat), par=p1, par2=p2, w2=w)))
        zs = np.unique(np.r_[-7.0 + 13.4 * (np.linspace(0, 1, nz) ** 1.0), -7.0 + UZ * .98]); zs = np.sort(np.r_[zs, -6.93, -6.78] if d < 2 else zs)
        for kat in (0, 1):
            zk = -7.0 + UZ * .98; z = zs[zs <= zk + 1e-6] if kat == 0 else zs[zs >= zk - 1e-6]; th = np.linspace(0, math.pi, nt); Z, T_ = np.meshgrid(z, th); P = govde(Z, T_); i, j, w = agirlikZ(Z.ravel()); ad = np.array([f'b{k}.a' for k in range(9)], object)
            for s in S1: ekle(P * [s, 1, 1], govde_uv(Z, T_, kat), BAL0 + kat, ad[i], ad[j], w)
        ns, nq = ((20, 5), (9, 4), (4, 3))[d]
        for s in S1:
            y = yanad(s); a = np.linspace(0, 1, ns) ** .92; q = .5 - .5 * np.cos(np.linspace(0, 1, nq) * math.pi); S_, Q_ = np.meshgrid(a, q)
            for ust in (1, 0): w = ss(.30, .72, S_.ravel()); n_ = S_.size; ekle(yuzgec(S_, Q_, ust) * [s, 1, 1], serit_uv(S_, Q_, not ust), BAL0, np.full(n_, f'y{y}1.a', object), np.full(n_, f'y{y}2.a', object), w)
            a = np.linspace(0, 1, (13, 7, 4)[d]) ** .9; S_, Q_ = np.meshgrid(a, q)
            for ust in (1, 0): w = ss(.25, 1.0, S_.ravel()); n_ = S_.size; ekle(kuyruk(S_, Q_, ust) * [s, 1, 1], serit_uv(S_, Q_, not ust), BAL1, np.full(n_, 'b8.a', object), np.full(n_, f'k{y}.a', object), w)
        # sırt yüzgeci
        a = np.linspace(0, 1, (6, 4, 3)[d]); b = np.linspace(0, 1, (5, 3, 2)[d]); A_, B_ = np.meshgrid(a, b); h = .50 * B_ * (1 - .0 * A_); zf = 1.55 + A_ * (1.25 - .72 * B_) + .66 * B_ ** 1.4; hv = np.sin(math.pi * np.clip(A_, 0, 1)) ** .5; yb = yc_(zf) + hu_(zf) - .10; P0 = np.stack([.085 * (1 - B_) * hv, yb + h * (.45 + .55 * hv), zf], -1); i, j, w = agirlikZ(zf.ravel()); ad = np.array([f'b{k}.a' for k in range(9)], object); [ekle(P0 * [s, 1, 1], govde_uv(zf, .12 + .10 * B_, 1), BAL1, ad[i], ad[j], w) for s in S1]
        V, F, e = birles(Pr); f0 = yuzN(V, F); g = (f0 * e['N'][F].sum(1)).sum(1) < 0; F[g] = F[g][:, ::-1]; N = birim(e['N']); A = ao(V, N, Isin(V, F), 40, 2.0, .02); O.update({f'V{d}': V, f'F{d}': F, f'N{d}': N, f'uv{d}': np.clip(e['uv'], 0, 1), f'kat{d}': e['kat'], f'renk{d}': np.ones((len(V), 3)), f'par{d}': e['par'].astype('U'), f'par2{d}': e['par2'].astype('U'), f'w2{d}': e['w2'].astype(float), f'kumas{d}': np.zeros(len(V)), f'ao{d}': np.maximum(A, .35)})
    np.savez(LEJ + 'arac_balina.npz', **O); print('balina', [len(O[f'F{d}']) for d in range(3)], [len(O[f'V{d}']) for d in range(3)])
    # önizleme: dokudan köşe rengi
    D = [np.load(LEJ + f'doku_balina{k}.npz')['renk'] for k in (0, 1)]; V, F, uv, kt = O['V0'], O['F0'], O['uv0'], O['kat0']; c = np.array([D[int(k - BAL0)][min(int(b * 512), 511), min(int(a * 512), 511)] for (a, b), k in zip(uv, kt)]); bak(LEJ + 'balina.png', V, F, np.clip(c * 2.5, 0, 1) * (.4 + .6 * O['ao0'])[:, None], N=O['N0'], acilar=(70, 20, 150), egim=(8, 30, -25), boy=420, en=700, yukseklik=9.5, puruz=np.full(len(V), .35), zemin=False)
def _izN2(P):
    du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(dv, du); L = np.linalg.norm(n, axis=-1, keepdims=True); c = P.reshape(-1, 3).mean(0); n = n / np.maximum(L, 1e-12)
    for _ in range(3): # yozlaşan uçlarda (burun, kenar) komşunun normali
        k = (L[..., 0] < 1e-7); m = np.zeros_like(n); say = np.zeros(L.shape)
        for ax in (0, 1):
            for sh in (1, -1): q = np.roll(n, sh, ax); g = np.roll(~k, sh, ax); m += q * g[..., None]; say += g[..., None]
        n = np.where(k[..., None] & (say > 0), m / np.maximum(say, 1), n)
    # dışa baksın: yüzey kapalı bir çizginin çevresinde
    return birim(n)
BILGI = dict(balina=dict(can=999, r=8.2, h=3.4, adet=2, boyut=[14, 3.1, 1], eklem=[[0, round(float(yc_(z)), 3), z] for z in JZ], yk=YK.tolist(), yd=(YK + YD * YL * .5).round(3).tolist(), ya=YA.tolist(), yy=YD.tolist(), kutu=[[0, 0, -2, 1.4, 1.2, 4.6]], hava=[0, .78, -4.4], yer=dict(goz=[[1.35, -.4, -3.6]])))
if __name__ == '__main__':
    if 'doku' in sys.argv: doku()
    if 'ag' in sys.argv: ag()
