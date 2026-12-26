"""Renk çeşitleri tek resimde (hızlı çizici): son_renkler.png"""
from oyunbak import *
q = np.load(B + 'g_a.npz'); g = (q['v'].astype(float), q['f']); HP = Z.hareket_pozlari(); S = []
for ad, c in (('', [.15, .018, .012]), ('zumrut', [.020, .085, .045]), ('altin', [.30, .15, .035]), ('buz', [.10, .18, .26]), ('gece', [.012, .011, .020]), ('kara', [.020, .017, .016])):
    d, D = yukle(ad); D = mip(D, 2); x = ciz(parca(d, D, HP['fren']) + [dict(v=govde_poz(g, HP['fren']), f=g[1], duz=c)], ['arka'], en=640); S.append(cv2.putText(np.ascontiguousarray(x), ad or 'kizil', (8, 20), 0, .55, (255, 255, 255), 1, cv2.LINE_AA))
cv2.imwrite(B + 'son_renkler.png', np.concatenate([np.concatenate(S[:3], 1), np.concatenate(S[3:], 1)], 0)[..., ::-1])
