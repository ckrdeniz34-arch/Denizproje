"""Pozlu deri: oyunla aynı doğrusal karışım (ağırlıklar toplamlarına bölünür). Pozlar hareket modülünden (hareket_pozlar.json) ya da elle kemik dönüşleri.
python poz.py cikti.png poz1,poz2 aci1,aci2 [--n]  (S/ejder/dusuk.npz + kanat)"""
import sys, json, numpy as np; from ortak import *
from scipy.spatial.transform import Rotation as Ro
_P = None
def hareket(ad):
    global _P
    if _P is None: _P = json.load(open(S + 'hareket/hareket_pozlar.json'))['poz']
    p = _P[ad]; return np.array(p['q']).reshape(-1, 4), np.array(p['t']).reshape(-1, 3)
def elle(rot, t=None, olcek=None):
    """rot: {'cene': (x,y,z) derece} -> q, t"""
    q = np.zeros((len(AD), 4)); q[:, 3] = 1
    for a, r in rot.items(): q[NO[a]] = Ro.from_euler('xyz', r, degrees=True).as_quat()
    return q, np.zeros((len(AD), 3)) if t is None else t
def matris(q, t, olcek=None):
    """Kemik matrisleri: (R 3x3, T 3) dinlenme uzayından poza. olcek: {kemik: (sx,sy,sz)} kemiğe özgü, çocuğa geçmez (yavru için)."""
    n = len(AD); R = np.zeros((n, 3, 3)); K_ = np.zeros((n, 3)); L = Ro.from_quat(q).as_matrix(); Ro_ = np.zeros((n, 3, 3)); T = np.zeros((n, 3))
    for i in range(n):
        a = ANA[i]
        if a < 0: Ro_[i] = L[i]; K_[i] = EK[i] + t[i]
        else: Ro_[i] = Ro_[a] @ L[i]; d = EK[i] - EK[a] + t[i]; d = d * (olcek[AD[a]] if olcek and AD[a] in olcek else 1); K_[i] = K_[a] + Ro_[a] @ d
        s = np.diag(olcek[AD[i]]) if olcek and AD[i] in olcek else np.eye(3); R[i] = Ro_[i] @ s; T[i] = K_[i] - R[i] @ EK[i]
    return R, T
def deri(v, n, kb, ka, R, T):
    ka = np.asarray(ka, float); ka = ka / ka.sum(1, keepdims=True); M = np.einsum('nk,nkab->nab', ka, R[kb]); y = np.einsum('nab,nb->na', M, v) + np.einsum('nk,nka->na', ka, T[kb]); return y, (bir(np.einsum('nab,nb->na', M, n)) if n is not None else None)
_k = {}
def parcalar(govde=None, kanat=True, tel=False, normaller=True, alan='f'):
    if govde is None: govde = IS + 'oyun.npz'
    d = govde if isinstance(govde, dict) else dict(np.load(govde)); P = [dict(v=np.asarray(d['v'], float), f=d[alan], n=np.asarray(d['n'], float) if 'n' in d and normaller else None, kb=d['kb'], ka=d['ka'], renk=d.get('renk'), tel=tel, kose=d.get('kose'))]
    if kanat:
        import kanat_yaz; k = kanat_yaz.yukle(); v, f, n, kb, ka = k['v'].astype(float), k['f'], k['n'].astype(float), k['kb'], k['ka']; r = np.where(k['tur_v'][:, None] > 0, [[.55, .16, .05]], [[.20, .10, .08]]); P.append(dict(v=v, f=f, n=n, kb=kb, ka=ka, renk=r, cift=True)); P.append(dict(v=v * [-1, 1, 1], f=f[:, ::-1], n=n * [-1, 1, 1], kb=AYNA[kb], ka=ka, renk=r, cift=True))
    return P
def pozla(P, q, t, olcek=None):
    R, T = matris(q, t, olcek); O = []
    for p in P: y, n = deri(p['v'], p['n'], p['kb'], p['ka'], R, T); O.append({**p, 'v': y, 'n': n})
    return O
if __name__ == '__main__':
    import gor, cv2; A = [a for a in sys.argv[1:] if a[:2] != '--']; P = parcalar(kanat='--kanatsiz' not in sys.argv, tel='--tel' in sys.argv, normaller='--n' in sys.argv); kare = []; en = 600; AC = A[2].split('/') if '/' in A[2] or ':' in A[2] else A[2].split(',')
    for z in A[1].split(','):
        O = pozla(P, *(hareket(z) if z != 'dur' else elle({}))); gor.ciz(IS + '_z.png', O, AC, en=en, sut=len(AC)); im = cv2.imread(IS + '_z.png'); cv2.putText(im, z, (8, 34), 0, .55, (120, 220, 255), 1, cv2.LINE_AA); kare.append(im)
    cv2.imwrite(A[0], np.concatenate(kare))
