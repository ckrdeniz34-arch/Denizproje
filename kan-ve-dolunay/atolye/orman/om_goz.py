# atlas hücrelerini oyunun renk formülüyle göster (kurt / vampir), 1:1, 1:2, 1:4
import numpy as np, sys; from PIL import Image
A = np.array([[.010, .050, .050], [.060, .006, .016]]); B = np.array([[.075, .260, .200], [.340, .024, .046]]); AY = np.array([[1.02, 1.22, 1.50], [1.62, .98, .94]])
def ton(c): c = c * 1.25; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); return np.clip(c, 0, 1) ** (1 / 2.2)
def goster(f, hc, tn=(.45, .70), out='om_out/goz.png'):
    im = np.array(Image.open(f)).astype(float) / 255; rows = []
    for k in hc:
        y, x = k // 4 * 256, k % 4 * 256; c = im[y:y + 256, x:x + 256]; row = []
        for n in (1, 2, 4):
            q = c.reshape(256 // n, n, 256 // n, n, 4).mean((1, 3)); l, a = q[..., 0], q[..., 3]; t = np.linspace(tn[1], tn[0], 256 // n)[:, None]
            for w, bg in ((0, (.45, .66, .75)), (1, (.75, .36, .42))):
                m = np.clip(l * 1.15 + t - .5, 0, 1.2)[..., None]; al = (A[w] * (1 - m) + B[w] * m) * t[..., None] * 1.6; o = ton(al * (AY[w] * .55 + .22)); o = np.where((a > .42)[..., None], o, bg); o = np.repeat(np.repeat(o, n, 0), n, 1); row.append(o)
        rows.append(np.concatenate(row, 1))
    Image.fromarray((np.concatenate(rows) * 255).astype('u1')).save(out)
if __name__ == '__main__': goster(sys.argv[1], [int(a) for a in sys.argv[2].split(',')], out=sys.argv[3] if len(sys.argv) > 3 else 'om_out/goz.png')
