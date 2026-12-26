"""Öznitelikleri gözle denetle: tür renkleri, pul boyu, akış okları, baskın kemik. python oznitelik_bak.py govde.npz cikti.png"""
import sys, numpy as np, bakis
d = np.load(sys.argv[1], allow_pickle=True); v, f = d['v'].astype(float), d['f']; N = bakis.vnorm(v, f)
TR = np.array([(.35, .30, .27), (.75, .50, .15), (.65, .08, .12), (.15, .35, .65), (.10, .60, .25)]); c1 = TR[d['tip']]
b = np.clip((d['boyut'] - .02) / .18, 0, 1)[:, None]; c2 = np.concatenate([b, .6 * np.sin(b * np.pi), 1 - b], 1) * .7
rng = np.random.default_rng(3); H = rng.uniform(.1, .8, (88, 3)); c3 = (H[d['kb']] * d['ka'][..., None]).sum(1)
# oklar
i = rng.choice(len(v), 26000, replace=False); p = v[i] + N[i] * .012; a = d['akis'][i]; y = np.cross(N[i], a); L = (np.clip(d['boyut'][i], .03, .2) * .9)[:, None]; A = np.concatenate([p + y * L * .16, p - y * L * .16, p + a * L]); q = len(i); of = np.stack([np.arange(q), np.arange(q) + q, np.arange(q) + 2 * q], 1); of = np.concatenate([of, of[:, ::-1]])
ok = (A, of, np.tile([[.9, .85, .2]], (len(A), 1)), None); im = []
def r(c, ac, png, ek=()): bakis.resim([(v, f, c, None)] + list(ek), ac, png, en=760, kil=False, ao=6); im.append(png)
B = sys.argv[2]; r(c1, ['kal', 'alt2', 'o1', 'ab'], B + '1.png'); r(c2, ['y1', 'ks'], B + '2.png'); r(np.full_like(c1, .12), ['s1', 'y2', 'ob', 'ay'], B + '3.png', [ok]); r(c3, ['kal', 'o1', 'ab', 'ay2'], B + '4.png')
