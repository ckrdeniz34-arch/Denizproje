"""Poz sınaması: zarın gerilmesi, kemiklere ve gövdeye girmesi, ezilen üçgenler (kanat.npz + bütün pozlar)."""
from ortak import *
import agirlik as AG, poz as Z
d = np.load(B + 'kanat.npz'); v = d['v'].astype(float); nz = d['tur_v'] == 1; F = d['f'][nz[d['f'][:, 0]]]; F = F[:2100]; E = np.unique(np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1), axis=0); l0 = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); E, l0 = E[l0 > .04], l0[l0 > .04]
al = lambda x: np.linalg.norm(np.cross(x[F[:, 1]] - x[F[:, 0]], x[F[:, 2]] - x[F[:, 0]]), axis=1) / 2; a0 = al(v); zi = np.nonzero(nz)[0]; X = v[zi]
A0 = np.array([AG.KU[k][0] for k, *_ in AG.KAP]); B0 = np.array([AG.KU[k][1] for k, *_ in AG.KAP]); D_ = B0 - A0; t = np.clip(((X[:, None] - A0) * D_).sum(-1) / (D_ * D_).sum(-1), 0, 1); r0 = np.linalg.norm(X[:, None] - A0 - D_ * t[..., None], axis=-1); kr = np.array([(k[3], k[4]) for k in AG.KAP]); uz = r0 > (kr[:, 0] + (kr[:, 1] - kr[:, 0]) * t) * 1.5 + .06; ybas = X[:, 0] > 1.15
HP = Z.hareket_pozlari(); L = [(a, Z.dunya(Y)) for a, Y in Z.POZ.items()] + [('h:' + a, q) for a, q in HP.items()]; print('poz              gerilme%95  %99.5   ezilen%  kemiğe giren (adet, en çok m)  gövdeye giren m')
for a, (R, T, J) in L:
    x = AG.lbs(v, d['kb'], d['ka'], R, T); l = np.linalg.norm(x[E[:, 0]] - x[E[:, 1]], axis=1) / l0; ez = (al(x) < .02 * a0).mean() * 100; CA, CB = AG.kapsuller(R[None], T[None]); p = x[zi]; dd = CB[0] - CA[0]; t = np.clip(((p[:, None] - CA[0]) * dd).sum(-1) / (dd * dd).sum(-1), 0, 1); r = np.linalg.norm(p[:, None] - CA[0] - dd * t[..., None], axis=-1); g = np.where(uz, (kr[:, 0] + (kr[:, 1] - kr[:, 0]) * t) * .85 - r, 0); dp = 0.
    if 'h:' not in a: dp, _ = AG.govde_ic(p); dp = max(0., dp[ybas].max())
    print(f'{a:18s} {np.percentile(l, 95):6.2f} {np.percentile(l, 99.5):7.2f} {ez:8.1f}   {(g > .02).any(1).sum():4d} {max(0, g.max()):6.3f}        {dp:.3f}')
