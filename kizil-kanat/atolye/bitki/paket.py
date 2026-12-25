"""Dal atlasını oyunun dosyalarına yazar: veri/bitki_renk.png (renk) ve veri/bitki_ek.kkv (a: kaplama 2048x1024; e: yön x, yön y, geçirgenlik, gölge 1024x512; bilgi.kutu: kartların yerleri)"""
import sys, os; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from ortak import *; from dal import YER, KABUK, AW, AH; import cv2; sys.path.insert(0, KOK + 'atolye'); import kkv
t = np.load(KARALAMA + 'atlas.npz'); yaz8(KOK + 'veri/bitki_renk.png', srgb(t['C'])); u = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype('u1'); y = lambda a: cv2.resize(a.astype('f4'), (AW // 2, AH // 2), interpolation=cv2.INTER_AREA)
N = brm(y(t['N'])); E = np.stack([N[..., 0] * .5 + .5, N[..., 1] * .5 + .5, y(t['G']), y(t['O'])], -1); kutu = [[a, b, c, d] for a, b, c, d, _ in YER.values()] + [[x, 0, 96, 1024] for x in KABUK.values()]
kaba = lambda a, k: np.minimum((a.astype('i4') + k // 2) // k * k, 255).astype('u1'); Eu = u(E)  # son bitler atılır: göze görünmez, dosya yarıya iner
kkv.yaz(KOK + 'veri/bitki_ek.kkv', dict(kutu=kutu), fark=('a', 'e'), a=kaba(u(t['A']), 5)[..., None], e=np.dstack([kaba(Eu[..., 0], 5), kaba(Eu[..., 1], 5), kaba(Eu[..., 2], 8), kaba(Eu[..., 3], 8)])); import gzip
print('png', os.path.getsize(KOK + 'veri/bitki_renk.png') // 1024, 'kkv', os.path.getsize(KOK + 'veri/bitki_ek.kkv') // 1024, 'gz', len(gzip.compress(open(KOK + 'veri/bitki_ek.kkv', 'rb').read(), 6)) // 1024, 'KB')
