"""Ejderhanın oyun dosyalarını sözleşmeye göre denetler (EJDER2.md 1). python denetle.py [veri klasörü]"""
import sys, os, glob, numpy as np, cv2; K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path.insert(0, os.path.join(K, 'atolye')); import kkv
V = sys.argv[1] if len(sys.argv) > 1 else os.path.join(K, 'veri'); kotu = 0
def de(ok, *a):
    global kotu; kotu += not ok; print('  ' if ok else '!!', *a)
def dikis(p, uv, r, y):
    """Ağ ile doku aynı pişirmeden mi: aynı yerde duran ama dokuda ayrı yere düşen köşelerin (dikiş) renkleri tutmalı. Döner: dikiş sayısı, ortanca fark, resim %1 kaymış olsaydı çıkacak fark (tutan ağda ilki ikincinin yarısından belirgin küçüktür)"""
    im = cv2.imread(y)[:, :, :3] / 255.; H = im.shape[0]; _, k = np.unique(np.round(p * 2000).astype(np.int64), axis=0, return_inverse=True); k = k.ravel(); o = np.argsort(k, kind='stable'); a, b = o[:-1], o[1:]; e = (k[a] == k[b]) & (r[a] == r[b]) & (np.abs(uv[a] - uv[b]).sum(1) > .01); a, b = a[e], b[e]
    al = lambda i, k: sum(im[np.clip(((uv[i, 1] + k) % 1 * H + y).astype(int), 0, H - 1), np.clip(((uv[i, 0] + k) % 1 * H + x).astype(int), 0, H - 1)] for x in (-3, 0, 3) for y in (-3, 0, 3)) / 9; f = [float(np.median(np.abs(al(a, k) - al(b, k)).mean(1))) for k in (0, .01)] if len(a) else [0., 1.]; return len(a), f[0], f[1]
for dos, ad, reg in (('govde', 'govde', 8), ('kanat', 'kanat', 1), ('yavru', 'govde', 8)):
    y = f'{V}/ejder_{dos}.kkv'
    if not os.path.exists(y): de(0, y, 'yok'); continue
    d = kkv.oku(y); b = d['bilgi']; n = len(d['poz']); ix = d['ind'].astype(np.int64); print(dos, 'köşe', n, 'üçgen', b['ucgen'], 'bayt', os.path.getsize(y)); k = np.array(b['kutu']); p = k[:3] + (k[3:] - k[:3]) * (d['poz'][:, :3] / 32767 * .5 + .5); r = d['poz'][:, 3]
    de(ix.max() < n, 'dizin sınırı'); de((d['ka'].sum(1) == 255).all(), 'ağırlık toplamı 255:', np.unique(d['ka'].astype(int).sum(1))[:5]); de(r.min() >= 0 and r.max() <= reg, 'bölge', np.unique(r)); de(d['kb'].max() < 88, 'kemik en çok', d['kb'].max()); nl = np.linalg.norm(d['nor'][:, :3] / 127, axis=1); tl = np.linalg.norm(d['teg'][:, :3] / 127, axis=1); de(abs(nl - 1).max() < .05, 'normal boyu', nl.min(), nl.max()); de(abs(tl - 1).max() < .05, 'teğet boyu', tl.min(), tl.max()); de(set(np.unique(d['nor'][:, 3])) <= {-127, 127, -1, 1}, 'teğet işareti', np.unique(d['nor'][:, 3])[:6])
    s, m = b['lod'][0]; f = ix[s:s + m].reshape(-1, 3); fn = np.cross(p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]); u = (fn * d['nor'][f[:, 0], :3]).sum(1); de((u > 0).mean() > .97, 'sarım yüzeyle uyumlu', (u > 0).mean()); uv = d['uv'] / 65535.
    e1, e2 = p[f[:, 1]] - p[f[:, 0]], p[f[:, 2]] - p[f[:, 0]]; a1, a2 = uv[f[:, 1]] - uv[f[:, 0]], uv[f[:, 2]] - uv[f[:, 0]]; D = a1[:, 0] * a2[:, 1] - a2[:, 0] * a1[:, 1]; g = abs(D) > 1e-9; T = (e1 * a2[:, 1:] - e2 * a1[:, 1:])[g] * np.sign(D[g])[:, None]; B = (e2 * a1[:, :1] - e1 * a2[:, :1])[g] * np.sign(D[g])[:, None]; t = d['teg'][f[g, 0], :3].astype(float); nn = d['nor'][f[g, 0], :3].astype(float); bt = np.cross(nn, t) * np.sign(d['nor'][f[g, 0], 3:]); A = abs(D[g]); de(np.average((T * t).sum(1) > 0, weights=A) > .97, 'teğet u yönünde', np.average((T * t).sum(1) > 0, weights=A)); de(np.average((B * bt).sum(1) > 0, weights=A) > .97, 'ikinci teğet v yönünde', np.average((B * bt).sum(1) > 0, weights=A))
    for y in sorted(glob.glob(f'{V}/ejder_{ad}_renk.png') + glob.glob(f'{V}/ejder_{ad}_*_renk.png')): m, f0, f1 = dikis(p, d['uv'] / 65535., r, y); de(f0 < f1 * .55, 'ağ ile doku aynı pişirmeden', os.path.basename(y), f'{m} dikiş, fark {f0:.4f} / {f1:.4f}')
    if dos == 'yavru': J, B = b.get('J'), b.get('B'); de(J is not None and np.shape(J) == (88, 3) and np.shape(B) == (88, 12) and np.isfinite(np.array(B, float)).all() and len(b.get('agiz', [])) == 3, 'yavru iskeleti: J, B, agiz'); continue
    al = lambda im, i: im[np.clip((uv[i, 1] * im.shape[0]).astype(int), 0, im.shape[0] - 1), np.clip((uv[i, 0] * im.shape[1]).astype(int), 0, im.shape[1] - 1)][:, ::-1] / 255.
    for q in ('renk', 'normal', 'ek'):
        y = f'{V}/ejder_{ad}_{q}.png'
        if not os.path.exists(y): de(0, y, 'yok'); continue
        im = cv2.imread(y, cv2.IMREAD_UNCHANGED); de(im.ndim == 3 and im.shape[2] == 3, q, im.shape, f'{os.path.getsize(y) / 1e6:.2f} MB')
        if ad == 'kanat' and q == 'ek': z = al(im, r == 1)[:, 2].mean(); kz = al(im, r == 0)[:, 2].mean(); de(z > .2 and kz < .1, f'zar ışık geçirir {z:.2f}, kol geçirmez {kz:.2f} (tersse: resmin satır 0\'ı v = 0 değil)')
        if ad == 'govde':
            o = {i: tuple(np.round(al(im, r == i).mean(0), 2)) for i in np.unique(r)}; print('     bölge ortalamaları', o)
        elif q == 'renk': print('     zar', np.round(al(im, r == 1).mean(0), 2), 'kol', np.round(al(im, r == 0).mean(0), 2))
print('KÖTÜ', kotu)
