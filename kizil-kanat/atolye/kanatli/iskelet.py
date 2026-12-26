"""Kanatlının (Ak Geçit'in süvari taşıyan yırtıcısı) iskeleti. Eksenler oyununki: ileri -Z, sağ +X, yukarı +Y, metre; köken ağırlık merkezi. Dinlenme dönüşleri birimdir.
Boy 9,4 m (kuyruğu kırbaç gibi), kanat açıklığı 13 m, iki bacak, üç uzun parmak ve başparmak pençesi. Çalıştır: python3 iskelet.py -> iskelet.json"""
import json, os
K = os.path.dirname(os.path.abspath(__file__)); B = []
def k(ad, ana, x, y, z): B.append((ad, ana, (x, y, z)))
k('kok', None, 0, .05, .20); k('gogus', 'kok', 0, .10, -.25)
k('boyun1', 'gogus', 0, .22, -.95); k('boyun2', 'boyun1', 0, .45, -1.42); k('boyun3', 'boyun2', 0, .60, -1.90); k('kafa', 'boyun3', 0, .64, -2.36); k('cene', 'kafa', 0, .585, -2.55)
k('kalca', 'kok', 0, .07, .72)
for i, (y, z) in enumerate(((.085, 1.30), (.095, 2.05), (.085, 2.85), (.065, 3.75), (.052, 4.75))): k(f'kuyruk{i+1}', 'kalca' if i == 0 else f'kuyruk{i}', 0, y, z)
# süvari: leğen (eyere bağlı), gövde, baş, kollar (sağ: mızrak, sol: tatar yayı)
k('binici', 'gogus', 0, .645, -.80); k('b_govde', 'binici', 0, .79, -.88); k('b_bas', 'b_govde', 0, 1.14, -1.12)
k('b_kol_r', 'b_govde', .182, 1.032, -1.088); k('b_on_r', 'b_kol_r', .343, .999, -.889); k('b_kol_l', 'b_govde', -.217, 1.032, -1.046); k('b_on_l', 'b_kol_l', -.416, .867, -1.052)
for s, S in ((1, 'r'), (-1, 'l')):
    k('kol_' + S, 'gogus', s * .34, .40, -.55); k('onkol_' + S, 'kol_' + S, s * 1.45, .62, .08); k('el_' + S, 'onkol_' + S, s * 3.05, .79, -.74)
    k('p1a_' + S, 'el_' + S, s * 3.10, .80, -.75); k('p1b_' + S, 'p1a_' + S, s * 4.85, .87, -.70)
    k('p2a_' + S, 'el_' + S, s * 3.08, .79, -.70); k('p2b_' + S, 'p2a_' + S, s * 4.45, .77, .42)
    k('p3a_' + S, 'el_' + S, s * 3.05, .78, -.67); k('p3b_' + S, 'p3a_' + S, s * 3.62, .66, .95)
    k('but_' + S, 'kalca', s * .24, -.02, .80); k('baldir_' + S, 'but_' + S, s * .37, -.56, .42); k('tarak_' + S, 'baldir_' + S, s * .345, -1.02, 1.06); k('ayak_' + S, 'tarak_' + S, s * .345, -1.50, .80)
UC = {'burun': (0, .47, -3.36), 'cene': (0, .35, -3.21), 'kuyruk': (0, .05, 6.05), 'p1b_r': (6.50, .66, .28), 'p2b_r': (5.45, .46, 1.85), 'p3b_r': (3.98, .36, 2.30), 'basparmak_r': (3.19, .87, -1.00), 'zar_govde_r': (.15, .08, 1.22), 'zar_on_r': (.30, .40, -.82), 'goz_r': (.098, .688, -2.702),
    'ayak1_r': (.19, -1.60, .32), 'ayak2_r': (.35, -1.61, .22), 'ayak3_r': (.52, -1.60, .33), 'ayak4_r': (.33, -1.59, 1.10), 'mizrak': (.56, .60, -5.05), 'mizrak_dip': (.40, .84, -.10), 'yay': (-.30, .80, -1.60)}
for a in [a for a in UC if a.endswith('_r')]: x, y, z = UC[a]; UC[a[:-2] + '_l'] = (-x, y, z)
if __name__ == '__main__':
    ad = [b[0] for b in B]; assert len(set(ad)) == len(ad) and all(b[1] is None or ad.index(b[1]) < i for i, b in enumerate(B))
    json.dump(dict(kemik=[dict(ad=a, ana=ad.index(n) if n else -1, p=[round(v, 4) for v in p]) for a, n, p in B], uc=UC, cene_acik=14), open(K + '/iskelet.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(B), 'kemik')
