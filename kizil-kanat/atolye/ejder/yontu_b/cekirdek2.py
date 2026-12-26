"""Ek çekirdek: satranç desenli (belirsiz) ızgara yüzlerini giderir ki çıkan ağın her kenarı iki yüzlü olsun."""
import numpy as np, numba as nb
@nb.njit(cache=True)
def belirsiz(D):
    nz, ny, nx = D.shape; say = 0
    for k in range(nz):
        for j in range(ny):
            for i in range(nx):
                a = D[k, j, i]
                for e in range(3):
                    if e == 0: p, q, r = (k, j, i + 1), (k, j + 1, i), (k, j + 1, i + 1)
                    elif e == 1: p, q, r = (k, j, i + 1), (k + 1, j, i), (k + 1, j, i + 1)
                    else: p, q, r = (k, j + 1, i), (k + 1, j, i), (k + 1, j + 1, i)
                    if r[0] >= nz or r[1] >= ny or r[2] >= nx: continue
                    b = D[p]; c = D[q]; d = D[r]
                    if (a < 0) == (d < 0) and (b < 0) == (c < 0) and (a < 0) != (b < 0):
                        say += 1; m = min(abs(a), abs(b), abs(c), abs(d)); t = -1e-5
                        if abs(a) == m: D[k, j, i] = t if a >= 0 else -t; a = D[k, j, i]
                        elif abs(b) == m: D[p] = t if b >= 0 else -t
                        elif abs(c) == m: D[q] = t if c >= 0 else -t
                        else: D[r] = t if d >= 0 else -t
    return say
