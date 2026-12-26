"""Eklemlere yakından bakış: kamera her pozda eklemi izler. Kullanım: eklem.py cikti.png poz1,poz2 onkol_r,bilek_r"""
import sys; from oyunbak import *
a = sys.argv; d, D = yukle(); D = mip(D, 1); HP = Z.hareket_pozlari(); S = []
for p in a[2].split(','):
    Y = Z.dunya(Z.POZ[p]) if p in Z.POZ else HP[p]; R, T, J = Y; q = parca(d, D, Y); sat = []
    for k in a[3].split(','):
        c = J[NO[k]]; n = birim(R[NO[k]] @ np.array([-.07, .99, .08])); s = birim(np.cross(n, [0, 1, .3])); sat += [(tuple(c + n * 2.4 + s * .9), tuple(c), 42), (tuple(c + n * .5 + s * 2.5 + np.array([0, .3, 0])), tuple(c), 42)]
    S.append(ciz(q, sat, en=520))
cv2.imwrite(B + a[1], np.concatenate(S, 0)[..., ::-1])
