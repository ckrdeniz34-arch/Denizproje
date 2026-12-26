"""Katlı pozlarda dirsek arkasına yakın bakış: katbak.py cikti.png [npz]"""
import sys; from oyunbak import *
q = np.load(B + 'g_a.npz'); g = (q['v'].astype(float), q['f']); HP = Z.hareket_pozlari(); d, D = yukle(); D = mip(D, 2); S = []
if len(sys.argv) > 2: e = np.load(B + sys.argv[2]); d['kb'], d['ka'] = e['kb'], e['ka']
for p, ac in (('tunek', 0), ('takla', 0), ('yukari_vurus', 1), ('dalis', 1)):
    J = HP[p][2]; c = J[NO['onkol_r']]; A_ = [(tuple(c + np.array(o)), tuple(c + np.array([0, -.1, .5])), 48) for o in ((3.4, 2.2, 2.6), (1.2, 3.6, 2.2))] + ['arkayan'] if not ac else ['arka', 'arkayan', 'tyan']
    S.append(np.concatenate([ciz(parca(d, D, HP[p]) + [dict(v=govde_poz(g, HP[p]), f=g[1], duz=[.15, .018, .012])], [a], en=560) for a in A_], 1))
cv2.imwrite(B + sys.argv[1], np.concatenate(S, 0)[..., ::-1])
