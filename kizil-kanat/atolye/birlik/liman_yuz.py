"""Demir Nine'nin baş yontusu: dövme demirden yaşlı kadın yüzü (yazmalı, kemer burunlu, çatık kaşlı; göz çukurlarında fener yanar). Uzaklık alanıyla yontulur, üç düzeye indirilir.
PY liman_yuz.py -> LEJ/yuz.npz (v0..2, f0..2, n, u, c; goz, gozn) + önizleme. Yerinde: ortası (0, 5.6, -31.6), boyu 5,6 m, -Z'ye bakar."""
from liman_arac import *
MER, OL = A3(0, 5.55, -31.35), 1.0
GOZ = A3(.98, 1.02, -1.02)
def alan(P):
    Q = P.copy(); Q[:, 0] = abs(P[:, 0]); x, y, z = Q.T
    d = elp(Q, A3(0, .35, .55), (1.85, 2.35, 1.75)); d = smin(d, elp(Q, A3(0, -1.55, .05), (1.02, .95, 1.10)), .45)          # kafa, çene
    d = smin(d, elp(Q, A3(0, -2.02, -.72), (.46, .38, .42)), .30)                                                               # sivri çene ucu
    d = smin(d, elp(Q, A3(1.06, -.06, -.62), (.62, .48, .56)), .42)                                                             # elmacık
    d = smax(d, -elp(Q, A3(1.36, -1.06, -1.02), (.46, .72, .52)), .34)                                                          # çökük yanak
    d = smin(d, elp(Q, A3(0, .10, -1.30), (.50, 1.05, .62)), .36)                                                               # burnun yüze yayılan kökü
    d = smax(d, -elp(Q, GOZ + A3(0, -.02, -.12), (.56, .42, .66)), .14)                                                         # göz çukuru
    d = smin(d, boruY(Q, [A3(.14, 1.36, -1.30), A3(.74, 1.62, -1.24), A3(1.52, 1.42, -.76)], [.24, .30, .16], .16), .26)        # çatık kaş kemeri
    d = smin(d, boruY(Q, [A3(.46, .58, -1.26), A3(.98, .48, -1.14), A3(1.44, .64, -.76)], [.10, .14, .09], .08), .18)           # göz altı torbası
    d = smin(d, boruY(Q, [A3(0, 1.45, -1.18), A3(0, .85, -1.68), A3(0, .20, -2.22), A3(0, -.34, -2.40), A3(0, -.62, -2.00)], [.24, .27, .33, .31, .20], .18), .30) # kemerli iri burun
    d = smin(d, elp(Q, A3(.36, -.34, -1.78), (.27, .23, .36)), .20); d = smax(d, -elp(Q, A3(.20, -.60, -1.98), (.13, .13, .20)), .06)  # burun kanadı, deliği
    d = smin(d, boruY(Q, [A3(.50, -.36, -1.50), A3(.86, -.84, -1.26), A3(1.00, -1.44, -.92)], [.13, .17, .10], .12), .24)       # burundan ağza inen kırış
    d = smin(d, elp(Q, A3(0, -1.02, -1.25), (.62, .30, .42)), .22); d = smax(d, -boruY(Q, [A3(0, -1.12, -1.72), A3(.42, -1.18, -1.60), A3(.80, -1.46, -1.22)], [.10, .10, .06], .03), .08)    # sarkık ağız yarığı
    d = smin(d, boruY(Q, [A3(0, -1.38, -1.50), A3(.40, -1.44, -1.38), A3(.62, -1.56, -1.14)], [.16, .15, .09], .07), .16)       # alt dudak
    for k, yy in enumerate((1.92, 2.20)): d = smax(d, -boruY(Q, [A3(0, yy - .05, -1.40 + .16 * k), A3(.62, yy + .02, -1.24 + .16 * k), A3(1.15, yy - .12, -.86 + .16 * k)], [.045, .045, .02], .02), .05)  # alın çizgileri
    for k in range(3): d = smax(d, -boruY(Q, [A3(1.52, .95 - .12 * k, -.86), A3(1.80, 1.10 - .30 * k, -.42)], [.035, .015], .02), .04)  # göz kenarı kazayağı
    # yazma: yüzü çevreleyen kalın örtü, alında kıvrık kenar, çene altında düğüm
    yz = elp(Q, A3(0, .42, 1.00), (2.34, 2.85, 2.05)); yz = smin(yz, elp(Q, A3(0, -1.9, .95), (1.75, 1.35, 1.45)), .6); oy = np.maximum(elp(Q, A3(0, .10, -.60), (1.78, 2.42, 2.35)), z - 1.2); yz = smax(yz, -oy, .10)
    ken = np.linalg.norm(np.stack([(x / 1.86) ** 2 + ((y - .12) / 2.52) ** 2 - 1, np.zeros_like(x)], 1), axis=1); kv = boruY(Q, [A3(0, 2.66, -.86), A3(.78, 2.44, -.86), A3(1.46, 1.72, -.72), A3(1.88, .55, -.46), A3(1.86, -.65, -.36), A3(1.45, -1.80, -.42), A3(.62, -2.56, -.60), A3(0, -2.72, -.66)], [.26, .27, .28, .27, .26, .27, .26, .24], .10)
    yz = smin(yz, kv, .14); yz = smin(yz, elp(Q, A3(0, -2.86, -.72), (.36, .30, .30)), .08); yz = smin(yz, boruY(Q, [A3(.20, -2.92, -.78), A3(.62, -3.30, -.82), A3(.82, -3.72, -.66)], [.17, .24, .10], .06), .06)
    kiv = np.sin(np.arctan2(y - .1, x) * 9 + 1.2 * np.sin(y * 1.7)) * ss(1.7, 2.2, np.hypot(x, (y - .2) * .8)); yz = yz + .045 * kiv
    d = np.minimum(d, yz); d = smin(d, elp(Q, A3(2.12, -.92, -.42), (.12, .12, .12)), .02)
    t = np.hypot(np.hypot(Q[:, 1] + 1.36, Q[:, 2] + .42) - .34, Q[:, 0] - 2.14) - .062; return np.minimum(d, t), yz  # halka küpe
def yap():
    g = Izgara((-2.75, -4.05, -2.95), (2.75, 3.45, 1.25), .055); d, _ = alan(g.P); d = d + .030 * (gur(g.P, .42, 3, 2) - .5) + .010 * (gur(g.P, .15, 5, 2) - .5); d = np.maximum(d, g.P[:, 2] - 1.05); V, F = g.ag(d); c = bilesen(F, len(V)); n = np.bincount(c); F = F[(n > 400)[c][F].all(1)]; V, F, _ = temizle(V, F); N = koseN(V, F); Q = V.copy(); Q[:, 0] = abs(Q[:, 0]); yz = alan(V)[1]
    A = ao(V, N, Isin(V, F), 48, 1.4, .02); yu = yumusat(V, F, 6, .6); ci = np.clip(((V - yu) * N).sum(1) / .02, -1, 1); C = np.where((yz < .03)[:, None], lin('#8f8a82') * [.92, .86, .80], lin('#c2c0bd')); C = C * (1 + .35 * np.maximum(ci, 0) - .55 * np.maximum(-ci, 0))[:, None] * (.42 + .58 * A)[:, None]; ps = ss(.55, .72, gur(V, .8, 9, 4)) * .6 + .7 * ss(.75, .35, A); C = kar(C, lin('#6b4634') * .9, np.clip(ps, 0, .65)[:, None]); O = dict(goz=GOZ + MER + A3(0, 0, .20), gozn=A3(.16, .10, -1)); W = taubin(V, F, 3)
    for d_, h in enumerate((1150, 420, 110)):
        v, f = sadelestir(W, F, h); v, f, _ = temizle(v, f); nn = koseN(v, f); r = izdusum_renk(v, f, V, N, np.concatenate([C, N], 1)); nb = birim(r[:, 3:]); nb = np.where((nb * nn).sum(1, keepdims=True) > .2, birim(nb * .7 + nn * .3), nn); ax = abs(nn); u = np.where((ax[:, 2:] > .5), v[:, [0, 1]], np.where((ax[:, :1] > ax[:, 1:2]), v[:, [2, 1]], v[:, [0, 2]])) + 8; O.update({f'v{d_}': v + MER, f'f{d_}': f, f'n{d_}': nb, f'c{d_}': np.clip(r[:, :3] / .30 * .62, .05, 1.9), f'u{d_}': u})
    np.savez(LEJ + 'yuz.npz', **O); print('yuz', [len(O[f'f{k}']) for k in range(3)], 'yüksek', len(F)); v, f = O['v0'], O['f0']; e = A3(0, 0, 0)
    from PIL import Image; gz = [(O['goz'] * [s, 1, 1]) for s in (1, -1)]; bak(LEJ + 'yuz_y.png', V, F, np.clip(C, 0, 1) * .8, acilar=(12, 48), boy=520, en=520, egim=(4, 4), metal=np.full(len(V), .4), puruz=np.full(len(V), .5), zemin=False, gunes=(.6, .55, -.5)); bak(LEJ + 'yuz_0.png', v, f, np.clip(O['c0'] * .3, 0, 1), N=O['n0'], acilar=(12, 48), boy=520, en=520, egim=(4, 4), metal=np.full(len(v), .4), puruz=np.full(len(v), .5), zemin=False, gunes=(.6, .55, -.5)); a, b = Image.open(LEJ + 'yuz_y.png'), Image.open(LEJ + 'yuz_0.png'); X = Image.new('RGB', (1040, 1040)); X.paste(a, (0, 0)); X.paste(b, (0, 520)); X.save(LEJ + 'yuz.png')
if __name__ == '__main__': yap()
