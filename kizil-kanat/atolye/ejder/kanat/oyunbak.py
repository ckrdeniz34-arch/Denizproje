"""Teslim edilecek oyun ağına (kanat.npz + dokular) hızlı çiziciyle bakar. Kullanım: oyunbak.py cikti.png poz1,poz2 acilar [--en 640] [--kil] [--govdesiz]"""
import sys; from cizer import *; from ortak import *
import cizer, agirlik as AG, poz as Z, vekil as V
cizer.ACI.update(y1=((2.6, 4.2, 5.2), (1.0, .5, 1.9), 40), y2=((5.0, 1.6, 3.4), (1.0, .5, 1.6), 40), y3=((2.4, 6.5, 1.8), (1.0, .5, 1.6), 44), y4=((3.0, 1.2, 8.0), (.9, .5, 2.0), 36), yakin=((9.6, 4.0, 5.6), (8.9, 1.0, 1.2), 50), isik=((8.4, -2.6, 4.6), (8.2, 1.3, .2), 62), ic=((3.4, 3.4, 4.6), (3.0, .8, .6), 56))
def yukle(palet='', dz=0):
    d = np.load(B + 'kanat.npz'); D = {k: cv2.imread(B + (f'kanat_{palet}_renk.png' if palet and k == 'renk' else f'kanat_{k}.png'))[..., ::-1].copy() for k in ('renk', 'normal', 'ek')}; d = {k: d[k] for k in d.files}
    if dz: d['f'] = d[f'f{dz}']
    return d, D
def mip(D, n): return {k: cv2.resize(a, (a.shape[1] // n, a.shape[0] // n), interpolation=cv2.INTER_AREA) for k, a in D.items()} if n > 1 else D
def parca(d, D, Y=None, ek=None):
    R, T, J = Y if isinstance(Y, tuple) else Z.dunya(Y or {}, ek); v = AG.lbs(d['v'].astype(float), d['kb'], d['ka'], R, T); n = birim(np.einsum('nk,nkab,nb->na', d['ka'], R[d['kb']], d['n'].astype(float))); L = []; tg = np.concatenate([birim(np.einsum('nk,nkab,nb->na', d['ka'], R[d['kb']], d['teg'][:, :3].astype(float))), d['teg'][:, 3:]], 1) if 'teg' in d else None
    for z in (0, 1):
        f = d['f'][d['tur_v'][d['f'][:, 0]] == z]; m = V.ayna(v, f); vv, ff = V.birlestir([(v, f), m]); L.append(dict(v=vv, f=ff, n=np.concatenate([n, n * [-1, 1, 1]]), uv=np.tile(d['uv'], (2, 1)), doku=D, zar=bool(z), **({'teg': np.concatenate([tg, tg * [-1, 1, 1, -1]])} if tg is not None else {})))
    return L
def govde_poz(g, RTJ):
    """Kaba gövdeyi de omurgayla büker (yalnız önizleme)."""
    R, T, J = RTJ; v = g[0]; w = np.zeros((len(v), len(AD))); oz = ['kafa', 'boyun6', 'boyun5', 'boyun4', 'boyun3', 'boyun2', 'boyun1', 'gogus2', 'gogus1', 'kok', 'bel', 'kalca', 'kuyruk1', 'kuyruk2', 'kuyruk3', 'kuyruk4', 'kuyruk5', 'kuyruk6', 'kuyruk7', 'kuyruk8', 'kuyruk9']; z = np.array([P[a][2] for a in oz]); br = np.concatenate([[-99], [P[a][2] for a in oz[:9]], [P[a][2] for a in oz[10:]], [99]])
    for i, a in enumerate(oz): w[:, NO[a]] = np.clip((v[:, 2] - br[i]) / .3 + .5, 0, 1) * np.clip((br[i + 1] - v[:, 2]) / .3 + .5, 0, 1)
    w /= w.sum(1, keepdims=True); return np.einsum('nk,kab,nb->na', w, R, v) + w @ T
if __name__ == '__main__':
    a = sys.argv; d, D = yukle(a[a.index('--renk') + 1] if '--renk' in a else '', int(a[a.index('--dz') + 1]) if '--dz' in a else 0); en = int(a[a.index('--en') + 1]) if '--en' in a else 640; g = V.govde(); g = (lambda q: (q['v'].astype(float), q['f']))(np.load(B + f"g_{a[a.index('--g') + 1]}.npz")) if '--g' in a else g; G = [] if '--govdesiz' in a else [dict(v=g[0], f=g[1], duz=[.15, .018, .012])]; D = mip(D, 1 if en > 1000 or '--ince' in a else 2)
    HP = Z.hareket_pozlari(); PZ = list(HP) if a[2] == 'hareket' else a[2].split(',')
    def gv(p): return G if p in Z.POZ or not G else [dict(G[0], v=govde_poz(g, HP[p]))]
    S = [ciz(parca(d, D, Z.POZ[p] if p in Z.POZ else HP[p]) + gv(p), a[3].split(','), en=en, kil='--kil' in a) for p in PZ]
    if '--yan' in a: k = int(a[a.index('--yan') + 1]); S = [cv2.putText(np.ascontiguousarray(x), p, (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA) for x, p in zip(S, PZ)]; S += [np.zeros_like(S[0])] * (-len(S) % k); S = [np.concatenate(S[i:i + k], 1) for i in range(0, len(S), k)]
    cv2.imwrite(B + a[1], np.concatenate(S, 0)[..., ::-1])
