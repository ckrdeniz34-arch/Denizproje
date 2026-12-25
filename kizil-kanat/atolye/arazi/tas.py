"""Kahraman kayalar: iri taşlar, levhalar, kırık bloklar, iğneler. SDF olarak yontulur (1 birim = yarıçap), sadeleştirilir, yüksek ayrıntıdan yön (nesne uzayında) ve oyuk pişirilir.
Kullanım: python tas.py   Çıktı: veri/arazi_tas.kkv (üç ayrıntı düzeyi), veri/arazi_tas.png (atlas: RGB nesne uzayında yön), veri/arazi_tas_oyuk.png (gri: göğe açıklık)"""
import sys, time
from yuzey import *
from yuzey import _ss, _bloklar, _h3
from sekil import alan_agi, _temizle
from sadelestir import sadelestir, kose_alan
#  tür: 0 yuvarlak iri taş, 1 köşeli blok, 2 levha, 3 iğne, 4 yatık kaya çıkıntısı (alt düz), 5 yarık iri taş
TAS = [('yuvar1', 0, (1.0, .78, .88)), ('yuvar2', 0, (.92, .70, 1.0)), ('yuvar3', 5, (1.0, .82, .92)), ('blok1', 1, (.86, .66, .74)), ('blok2', 1, (.72, .80, .66)), ('levha1', 2, (1.0, .26, .72)), ('levha2', 2, (.82, .34, .95)), ('igne1', 3, (.50, 1.0, .44)), ('igne2', 3, (.58, .86, .42)), ('cikinti1', 4, (1.0, .42, .70)), ('cikinti2', 4, (.86, .50, .92)), ('blok3', 1, (1.0, .52, .60))]
@nb.njit(cache=True, parallel=True)
def _tas(n, tur, ax, ay, az, t):
    f = np.empty((n, n, n), np.float32); s = 2.7 / (n - 1); M = 15 if tur in (1, 2) else 16; pl = np.empty((M, 4))
    for k in range(M):
        u = _h3(k, 1, 0, t) * 2 - 1; a = _h3(k, 2, 0, t) * 6.2831853
        if tur in (1, 2) and k < 6: # ana yüzler: kutu eksenlerine yakın, hafif sapmış
            e = k // 2; q = [0., 0., 0.]; q[e] = 1. if k & 1 else -1.; q[(e + 1) % 3] = (_h3(k, 3, 0, t) - .5) * .42; q[(e + 2) % 3] = (_h3(k, 4, 0, t) - .5) * .42; nx, ny, nz = q; w = .70 + .12 * _h3(k, 5, 0, t)
        else: r = math.sqrt(max(1 - u * u, 0.)); nx = r * math.cos(a); ny = u; nz = r * math.sin(a); w = (.80 if tur in (1, 2) else .70) + (.17 if tur in (1, 2) else .30) * _h3(k, 5, 0, t)
        L = math.sqrt(nx * nx + ny * ny + nz * nz); pl[k] = (nx / L, ny / L, nz / L, w)
    for i in nb.prange(n):
        for k in range(n):
            for j in range(n):
                X = -1.35 + j * s; Y = -1.35 + k * s; Z = -1.35 + i * s; x = X / ax; y = Y / ay; z = Z / az
                wx = .10 * fbm3(X * 1.6, Y * 1.6, Z * 1.6, 3, t + 1); wy = .10 * fbm3(X * 1.6, Y * 1.6, Z * 1.6, 3, t + 2); wz = .10 * fbm3(X * 1.6, Y * 1.6, Z * 1.6, 3, t + 3); x += wx; y += wy; z += wz
                if tur == 3:
                    q = .5 + .5 * Y; x += .30 * q * q * (_h3(9, 1, 0, t) - .3) + .35 * g3(Y * 2.6, 1., 0., t + 14) * q; z += .3 * g3(Y * 2.9, 5., 0., t + 15) * q; g = 1.14 - .66 * max(q, 0.) ** 1.5; d = max(math.sqrt(x * x + z * z) - g, y - .92 + .5 * abs(x + .2))
                    for m in range(9): d = max(d, x * pl[m, 0] * .96 + z * pl[m, 2] * .96 - g * (.62 + .30 * pl[m, 3]))
                    d *= min(ax, az)
                else:
                    p = 2. if tur in (0, 5) else 5.; d = (abs(x) ** p + abs(y) ** p + abs(z) ** p) ** (1 / p) - (1. if tur in (0, 5) else .96)
                    for m in range(M): d = max(d, x * pl[m, 0] + y * pl[m, 1] + z * pl[m, 2] - pl[m, 3])
                    d *= min(ax, ay, az)
                if tur == 5: q = X * .93 + Z * .36 + .10 * g3(X * 2, Y * 2, Z * 2, t + 5) - .16; d = max(d, -(abs(q) - .028 - .05 * max(Y, 0.)))
                kaba = .5 + .5 * g3(X * 1.4, Y * 1.4, Z * 1.4, t + 6); kes = _bloklar(X * 10 + wx * 14, Y * 10 + wy * 14, Z * 10 + wz * 14, 5.2, 6.5, .6, .62, .10, .8, t + 7) * .1; kes2 = _bloklar(X * 10 + wx * 9, Y * 10 + wy * 9, Z * 10 + wz * 9, 1.9, 2.4, .9, .22, .06, .35, t + 8) * .1
                g = (.45 if tur in (0, 5) else .85) * kes + (.10 + .9 * _ss(.45, .8, kaba)) * kes2 + .022 * fbm3(X * 5, Y * 5, Z * 5, 4, t + 9) + .010 * fbm3(X * 17, Y * 17, Z * 17, 3, t + 10); lv = Y * 5.2 + .8 * g3(X * 1.7, Y * .5, Z * 1.7, t + 11); a, w, e = aralik(lv, t + 12); g += .035 * (1 - w) * _ss(0., .15, w) * _ss(-.1, .4, g3(X * 2.3, a * 1.7, Z * 2.3, t + 13)) * (1.2 if tur == 4 else .35)
                f[i, k, j] = d - g
    return f
def pisir_atlas(par, KB, n):
    """par: [(yüksek P,F,N), (alçak P, F, uv)] -> atlas yön ve oyuk"""
    from bak3b import Isin
    yon = np.zeros((KB, KB, 3), 'f4'); oyuk = np.ones((KB, KB), 'f4'); dolu = np.zeros((KB, KB), bool)
    for (hp, hf, hn), (lp, lf, ln, uv) in par:
        I = Isin(hp, hf); r = np.random.default_rng(2); px = uv * KB
        for t in range(len(lf)):
            a, b, c = px[lf[t]]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c) - 1).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c) + 1).astype(int); X, Y = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5); d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if abs(d) < 1e-9: continue
            v = ((X - a[0]) * (c[1] - a[1]) - (Y - a[1]) * (c[0] - a[0])) / d; w = ((b[0] - a[0]) * (Y - a[1]) - (b[1] - a[1]) * (X - a[0])) / d; u = 1 - v - w; m = (u > -.12) & (v > -.12) & (w > -.12); q = np.argwhere(m) + [y0, x0]; q = q % KB
            if len(q): _is.append((t, q, np.stack([u[m], v[m], w[m]], 1)))
        if not _is: continue
        T = np.concatenate([np.full(len(q), t) for t, q, _ in _is]); Q = np.concatenate([q for _, q, _ in _is]); B = np.concatenate([b for _, _, b in _is]); _is.clear(); f = lf[T]; p = (lp[f] * B[..., None]).sum(1); nn = (ln[f] * B[..., None]).sum(1); nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9; K = .12
        o = p + nn * K; s = I.tam(o, -nn); ok = s['primID'] >= 0; ok &= s['tfar'] < 2.2 * K; tri = hf[s['primID']]; uu, vv = s['u'][:, None], s['v'][:, None]; N = hn[tri[:, 0]] * (1 - uu - vv) + hn[tri[:, 1]] * uu + hn[tri[:, 2]] * vv; N = np.where(ok[:, None], N, nn); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-9; hp0 = np.where(ok[:, None], o - nn * s['tfar'][:, None], p) + N * .004; ao = np.zeros(len(p))
        for i in range(40): dd = r.normal(size=(len(p), 3)); dd /= np.linalg.norm(dd, axis=1)[:, None]; dd += N; dd /= np.linalg.norm(dd, axis=1)[:, None] + 1e-9; h = I.tam(hp0, dd); ao += np.where((h['primID'] < 0) | (h['tfar'] > 1.2), 1, np.clip(h['tfar'], 0, 1) * .4)
        ic = B.min(1) >= 0; sr = np.argsort(ic, kind='stable'); yon[Q[sr, 0], Q[sr, 1]] = N[sr]; oyuk[Q[sr, 0], Q[sr, 1]] = (ao / 40)[sr]; dolu[Q[:, 0], Q[:, 1]] = True
    from scipy.ndimage import distance_transform_edt
    _, (iy, ix) = distance_transform_edt(~dolu, return_indices=True); return yon[iy, ix], oyuk[iy, ix]
_is = []
def main(n=112, KB=1024, once=None):
    import xatlas; from PIL import Image
    t0 = time.time(); S = []; par = []; G = 4; huc = 1 / G; hv = 1 / math.ceil(len(TAS) / G)
    for k, (ad, tur, b) in enumerate(TAS):
        f = _temizle(_tas(n, tur, *b, 1000 + k * 97)); P, F = alan_agi(f, np.array([-1.35] * 3), 2.7 / (n - 1)); A = kose_alan(P, F, len(P)); HN = A[:, :3] / (np.linalg.norm(A[:, :3], axis=1)[:, None] + 1e-12); alt = P[:, 1] < -.55 * b[1]; W = np.where(alt, .25, 1.); H0 = (P, F, HN); dz = []; p, fc, a, w = P, F.astype('i4'), A, W
        for h in (1500, 420, 110): p, fc, a, w, _, bd = sadelestir(p, fc, h, 1e30, w, np.zeros(len(p), bool), a, 9., 2e-4); dz.append((p.copy(), fc.copy(), a.copy()))
        # tek açılım en ayrıntılı düzeyde; alt düzeyler kendi açılımıyla aynı atlasa pişer
        for l, (p, fc, a) in enumerate(dz):
            fn = np.cross(p[fc[:, 1]] - p[fc[:, 0]], p[fc[:, 2]] - p[fc[:, 0]]); kn = np.zeros_like(p); [np.add.at(kn, fc[:, q], fn) for q in range(3)]; kn /= np.linalg.norm(kn, axis=1)[:, None] + 1e-12; bo = [.74, .26, .26][l]; at = xatlas.Atlas(); at.add_mesh(p.astype('f4'), fc.astype('u4'), kn.astype('f4')); co = xatlas.ChartOptions(); co.max_iterations = 2; po = xatlas.PackOptions(); po.padding = 3; po.resolution = int(KB * huc * bo) - 4; po.create_image = False; at.generate(co, po); vm, ix, uv = at[0]
            ox = [0, .74, .74][l]; oy = [0, 0, .30][l]; uv = uv / max(uv.max(), 1e-6) * (bo * (1 - .02)); UV = (uv + [k % G + ox, k // G + oy]) * [huc, hv]; par.append((H0, (p[vm], ix.astype('i8'), kn[vm], UV))); S.append((k, l, p[vm], ix, kn[vm], UV))
        print(ad, [len(q[1]) for q in dz], round(time.time() - t0, 1), flush=True)
    N, O = pisir_atlas(par, KB, n); print('pişti', round(time.time() - t0, 1), flush=True); Image.fromarray(((N * .5 + .5) * 255 + .5).clip(0, 255).astype('u1')).save(f'{VERI}/arazi_tas.png'); Image.fromarray((O * 255).clip(0, 255).astype('u1')).save(f'{VERI}/arazi_tas_oyuk.png')
    kb = np.cumsum([0] + [len(s[2]) for s in S]); ib = np.cumsum([0] + [s[3].size for s in S]); P = np.concatenate([s[2] for s in S]); UV = np.concatenate([s[5] for s in S]); Nn = np.concatenate([s[4] for s in S]); I = np.concatenate([s[3].ravel() for s in S])
    ro = (O[(UV[:, 1] * KB).astype(int).clip(0, KB - 1), (UV[:, 0] * KB).astype(int).clip(0, KB - 1)] * 255).astype('u1')
    kkv.yaz(f'{VERI}/arazi_tas.kkv', dict(adlar=[t[0] for t in TAS], tur=[t[1] for t in TAS], olcek=1.4 / 32767, tablo=[[int(s[0]), int(s[1]), int(kb[i]), int(kb[i + 1] - kb[i]), int(ib[i]), int(ib[i + 1] - ib[i])] for i, s in enumerate(S)], kutu=[[P[(kb[i]):(kb[i + 1])].min(0).round(3).tolist(), P[kb[i]:kb[i + 1]].max(0).round(3).tolist()] for i, s in enumerate(S) if s[1] == 0]), fark=('p', 'uv'), p=np.round(P / 1.4 * 32767).astype('i2'), uv=np.round(UV * 65535).astype('u2'), n=np.round(Nn * 127).astype('i1'), o=ro, ind=I.astype('u2')); print('bitti', len(P), len(I) // 3, round(time.time() - t0, 1), 's')
    import bak3b; X = []; Y = []; NN = []; c = 0
    for i, s in enumerate(S):
        k, l = s[0], s[1]; q = s[2] + [(k % 6) * 3 + [0, 0, 0][l], (k // 6) * 0 + 1 - l * 2.6, -(k // 6) * 3.4]
        if l == 0: X.append(q); Y.append(s[3] + c); NN.append(s[4]); c += len(q)
    q = np.array([[-40, -.2, -40], [60, -.2, -40], [60, -.2, 40], [-40, -.2, 40.]]); X.append(q); Y.append(np.array([[0, 2, 1], [0, 3, 2]]) + c); bak3b.goster(np.concatenate(X), np.concatenate(Y).astype('i8'), f'{CALISMA}/tas.png', [(7.5, 4.5, 9, 0, -14, 62)], w=1200, h=520, sutun=1, gun=(.55, .42, .5))
if __name__ == '__main__': nb.set_num_threads(2); main()
