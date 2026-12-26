"""Ağırlıkları oyunun gerçek karelerinde sınar; derinin aşırı uzadığı yerlerde ağırlık geçişini genişletir.
gevset(v, F, W, sabit) -> W    Kareler: kareler.bin (hareket modülünden, kareler.cjs)"""
import os, subprocess, numpy as np; from ortak import *; import poz, agirlik
def kareler(ad=26):
    y = IS + 'kareler.bin'
    if not os.path.exists(y): subprocess.run(['node', K + '/kareler.cjs', y], check=True)
    B = np.fromfile(y, 'f4').reshape(-1, 88 * 7); return B[np.arange(7, len(B), ad)]
def olc(v, E, W, B):
    """Kenar başına en büyük uzama."""
    kb, ka = agirlik4(W); l0 = np.linalg.norm(v[E[:, 0]] - v[E[:, 1]], axis=1); en = np.zeros(len(E))
    for b in B:
        R, T = poz.matris(b[:352].reshape(-1, 4), b[352:].reshape(-1, 3)); y, _ = poz.deri(v, None, kb, ka, R, T); en = np.maximum(en, np.linalg.norm(y[E[:, 0]] - y[E[:, 1]], axis=1) / l0)
    return en
def gevset(v, F, W, serbest, tur=26, hedef=1.75, say=print):
    E = np.unique(np.sort(np.r_[F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]], 1), axis=0); import scipy.sparse as sp; n = len(v); A = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n)).tocsr(); A = A + A.T; B = kareler()
    for t in range(tur):
        en = olc(v, E, W, B); s = np.zeros(n); np.maximum.at(s, E[:, 0], en); np.maximum.at(s, E[:, 1], en); k = np.clip((s - hedef) / 1.5, 0, 1)
        for _ in range(3): k = np.maximum(k, .8 * np.asarray((A.multiply(k[None])).max(1).todense()).ravel())  # komşulara taş
        k = k * serbest
        if t % 5 == 0 or t == tur - 1: say(f'  gevşet {t}: uzama > 2.2 olan kenar {(en > 2.2).sum()}, en çok {en.max():.2f}')
        W = agirlik.yay(W, v, F, k, 10)
    return W
