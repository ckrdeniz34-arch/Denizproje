"""Yazıların gerçek resim üstündeki karşıtlığı: aynı karenin iki çekimi (yazılı.png, yazısı saydam ama gölgesi duran.png) ve öğelerin kutuları (json).
python atolye/arayuz/karsitlik.py yazili.png saydam.png kutular.json      Her öğe: yazının parlaklığı / hemen çevresinin parlaklığı (WCAG oranı); ort: ortanca, kotu: en kötü onda birlik dilim. 4,5 iyi, 3 sınır (iri yazı)"""
import sys, json, numpy as np
from PIL import Image, ImageFilter
L = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(np.float64) / 255
lin = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
par = lambda c: lin(c) @ np.array([.2126, .7152, .0722])
A, B = L(sys.argv[1]), L(sys.argv[2]); a, b = par(A), par(B); K = json.load(open(sys.argv[3])); kotu = 0
for ad, x, y, w, h in K:
    x0, y0, x1, y1 = max(0, int(x) - 2), max(0, int(y) - 2), int(x + w) + 3, int(y + h) + 3; p, q = a[y0:y1, x0:x1], b[y0:y1, x0:x1]; d = np.abs(A[y0:y1, x0:x1] - B[y0:y1, x0:x1]).sum(-1)
    if d.size == 0 or d.max() < .12: print(f'{ad:26s} görünmüyor'); continue
    ic = d > d.max() * .72; gen = np.asarray(Image.fromarray((ic * 255).astype('u1')).filter(ImageFilter.MaxFilter(5))) > 0  # harfin içi ve iki piksel çevresi
    if ic.sum() < 6: continue
    t = np.median(p[ic]); r = (np.maximum(t, q[gen]) + .05) / (np.minimum(t, q[gen]) + .05); o, k = np.median(r), np.percentile(r, 10); kotu += k < 2.2; print(f'{ad:26s} ort {o:5.1f}  kotu {k:5.1f}  zemin {np.median(q[gen]):.2f}')
print('sınırın altında', kotu)
