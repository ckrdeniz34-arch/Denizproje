"""Yaşanan yerlerin zemini: köy meydanı ve sokakları, han avlusu, değirmen önü. arazi2.png kanalları: R yol (çiğnenmiş toprak), G orman, B ıslak, A taş (kaldırım). Yol ve taşta ot bitmez.
Kullanım (dunya/paketle.py içinde, tas hesaplandıktan sonra):  import ym_meydan; YOL, tas = ym_meydan.meydan(X, Z, YOL, tas)
Tek başına: bl/bin/python ym_meydan.py kaynak_arazi2.png hedef_arazi2.png"""
import sys, numpy as np
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def gur(x, z, s, tohum):
    q = np.random.default_rng(tohum); G = q.random((64, 64)); u, v = x / s + 31.3, z / s + 17.7; i, j = np.floor(u).astype(int), np.floor(v).astype(int); f, g = u - i, v - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g); c = lambda a, b: G[(j + b) % 64, (i + a) % 64]; return (c(0, 0) * (1 - f) + c(1, 0) * f) * (1 - g) + (c(0, 1) * (1 - f) + c(1, 1) * f) * g
def serit(X, Z, p, en):
    """kırık çizgiye uzaklıktan şerit (1 içeride)"""
    d = np.full(X.shape, 1e9)
    for (x0, z0), (x1, z1) in zip(p[:-1], p[1:]): dx, dz = x1 - x0, z1 - z0; t = np.clip(((X - x0) * dx + (Z - z0) * dz) / (dx * dx + dz * dz), 0, 1); d = np.minimum(d, np.hypot(X - x0 - t * dx, Z - z0 - t * dz))
    return ss(en + 1.0, en - 1.0, d + 1.6 * (gur(X, Z, 5.0, 3) - .5))
def meydan(X, Z, YOL, tas):
    n1, n2 = gur(X, Z, 6.5, 1), gur(X, Z, 2.8, 2); YOL, tas = YOL.copy(), tas.copy()
    # Sisliköy: evlerin eşiğine kadar kaldırımlı meydan, üç sokak, saat kulesinin çevresi, evlerin dibinde çiğnenmiş toprak
    d = np.hypot(X + 330, Z); tas = np.maximum(tas, ss(21.8, 19.6, d + 2.2 * (n1 - .5) + 1.0 * (n2 - .5))); tas = np.maximum(tas, ss(5.6, 4.4, np.maximum(abs((X + 341) * .953 - (Z + 32) * .303), abs((X + 341) * .303 + (Z + 32) * .953)) + .9 * (n2 - .5))); sk = serit(X, Z, [(-312, 3.6), (-300, 4)], 2.6); sk = np.maximum(sk, serit(X, Z, [(-329.6, 18), (-330, 30)], 2.7)); sk = np.maximum(sk, serit(X, Z, [(-337.5, -18), (-341, -28)], 2.8)); tas = np.maximum(tas, sk)
    YOL = np.maximum(YOL, ss(27.5, 23.0, d + 5 * (n1 - .5))); YOL = np.maximum(YOL, serit(X, Z, [(-334.5, -22), (-334, -34), (-334, -46)], 3.0)); YOL = np.maximum(YOL, serit(X, Z, [(-343, 17), (-350, 27), (-356, 35)], 1.8)); YOL = np.maximum(YOL, serit(X, Z, [(-300, 4), (-288, 8), (-262, 14)], 2.8))
    for x, z in ((-288, 8), (-334, -46), (-356, 35)): YOL = np.maximum(YOL, ss(5.6, 3.6, np.hypot(X - x, Z - z) + 1.6 * (n2 - .5)))
    # Kervansaray: avlu kaldırımı, aralarda toprak; revakların içi, kapı önü
    ic = ss(1.2, 0, np.maximum(abs(X - 330) - 29.4, abs(Z + 10) - 23.4)); kal = ss(.30, .42, n1 * .6 + gur(X, Z, 13, 5) * .4) * ss(9, 12, np.hypot(X - 346, Z - 6)); tas = np.maximum(tas, ic * np.maximum(kal, ss(17, 15.5, np.hypot(X - 330, Z + 10)))); YOL = np.maximum(YOL, ic); YOL = np.maximum(YOL, serit(X, Z, [(303, -10), (286, -10), (262, -14)], 3.6)); YOL = np.maximum(YOL, serit(X, Z, [(352, 6), (367, 24)], 2.6)); YOL = np.maximum(YOL, ss(6.5, 4, np.hypot(X - 288, Z + 10) + 2 * (n2 - .5)))
    # Değirmentepe: değirmenin çevresi, taşın yarım metre çimeni kalsın; samanlığa ve davula patika
    YOL = np.maximum(YOL, ss(8.6, 6.4, np.hypot(X + 267, Z - 248) + 2.4 * (n1 - .5))); YOL = np.maximum(YOL, serit(X, Z, [(-262, 254), (-262, 270), (-258, 282)], 2.4)); YOL = np.maximum(YOL, serit(X, Z, [(-264, 266), (-276, 272), (-286, 278)], 1.7)); YOL = np.maximum(YOL, serit(X, Z, [(-270, 246), (-277, 243)], 1.9))
    return np.clip(YOL, 0, 1), np.clip(tas, 0, 1)
if __name__ == '__main__':
    from PIL import Image
    A = np.array(Image.open(sys.argv[1])).astype(float) / 255; N = A.shape[0]; ax = (np.arange(N) + .5) / N * 1280 - 640; X, Z = np.meshgrid(ax, ax); Y, T = meydan(X, Z, A[..., 0], A[..., 3]); A[..., 0] = np.maximum(Y, T); A[..., 1] *= 1 - T; A[..., 3] = T; Image.fromarray((A * 255 + .5).astype('u1'), 'RGBA').save(sys.argv[2])
