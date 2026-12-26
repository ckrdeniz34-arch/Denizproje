"""Gövde dokularından her rengin böğür ve sırt ortalaması (doğrusal): js/20-ejder.js, E.RENK[..].deri. Kanat kökü gövdeye bu renklerle karışır. python renkolc.py"""
import sys, os, numpy as np, cv2; K = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'); sys.path.insert(0, os.path.join(K, 'atolye')); import kkv
s = lambda x: np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4); d = kkv.oku(K + '/veri/ejder_govde.kkv'); k = np.array(d['bilgi']['kutu']); p = k[:3] + (k[3:] - k[:3]) * (d['poz'][:, :3] / 32767 * .5 + .5); r = d['poz'][:, 3]; uv = d['uv'] / 65535.; n = d['nor'][:, :3] / 127.; v = (r == 0) & (p[:, 2] > -2.2) & (p[:, 2] < -.4) & (p[:, 1] > .1)
for a in ('', 'zumrut_', 'altin_', 'buz_', 'gece_', 'kara_'):
    y = f'{K}/veri/ejder_govde_{a}renk.png'
    if not os.path.exists(y): print(a, 'yok'); continue
    b = cv2.GaussianBlur(s(cv2.imread(y)[..., ::-1] / 255.), (0, 0), 8); H = b.shape[0]; c = b[np.clip((uv[:, 1] * H).astype(int), 0, H - 1), np.clip((uv[:, 0] * H).astype(int), 0, H - 1)]; f = lambda m: [round(float(x), 4) for x in np.median(c[m], 0)]; print((a or 'kizil_')[:-1], 'deri: [' + ', '.join(str(f(m)) for m in (v & (abs(n[:, 0]) > .7), v & (n[:, 1] > .8))) + ']', int((v & (abs(n[:, 0]) > .7)).sum()), int((v & (n[:, 1] > .8)).sum()))
