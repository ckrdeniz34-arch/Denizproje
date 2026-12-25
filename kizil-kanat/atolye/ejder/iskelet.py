"""Ejderhanın iskeleti ve ölçüleri: gövde, kanat, pul ve hareket işlerinin ortak kaynağı.
Eksenler oyununkiyle aynı: ileri -Z, sağ +X, yukarı +Y, metre. Başlangıç noktası (0,0,0) ağırlık merkezi. Bütün kemiklerin dinlenme dönüşü birim: yalnız öteleme.
Çalıştır: python3 iskelet.py  ->  iskelet.json"""
import json, os
K = os.path.dirname(os.path.abspath(__file__))
B = []  # (ad, ana, (x,y,z))
def k(ad, ana, x, y, z): B.append((ad, ana, (x, y, z)))
k('kok', None, 0, 0, 0)
k('bel', 'kok', 0, .10, 1.10); k('kalca', 'bel', 0, .06, 2.10)
KUY = [(.10, 3.00), (.09, 3.95), (.04, 4.95), (-.02, 5.95), (-.06, 6.95), (-.08, 7.95), (-.08, 8.90), (-.06, 9.75), (-.03, 10.50)]
for i, (y, z) in enumerate(KUY): k(f'kuyruk{i+1}', 'kalca' if i == 0 else f'kuyruk{i}', 0, y, z)
k('gogus1', 'kok', 0, .12, -.60); k('gogus2', 'gogus1', 0, .14, -1.50)
BOY = [(.38, -2.30), (.72, -2.98), (1.07, -3.62), (1.38, -4.26), (1.62, -4.92), (1.78, -5.56)]
for i, (y, z) in enumerate(BOY): k(f'boyun{i+1}', 'gogus2' if i == 0 else f'boyun{i}', 0, y, z)
k('kafa', 'boyun6', 0, 1.86, -6.12); k('cene', 'kafa', 0, 1.66, -6.42); k('dil1', 'cene', 0, 1.60, -6.75); k('dil2', 'dil1', 0, 1.60, -7.25)
for s, S in ((1, 'r'), (-1, 'l')):
    k('goz_' + S, 'kafa', s * .27, 2.06, -6.78); k('kapak_' + S, 'kafa', s * .27, 2.08, -6.76)
    # kanat: omuz, dirsek, bilek, dört uzun parmak (üçer kemik), başparmak pençesi
    k('kol_' + S, 'gogus2', s * .58, .78, -1.45); k('onkol_' + S, 'kol_' + S, s * 2.95, 1.18, -.60); k('bilek_' + S, 'onkol_' + S, s * 5.60, 1.45, -2.10)
    P = dict(p1=[(5.75, 1.46, -2.08), (8.35, 1.56, -2.05), (10.75, 1.46, -1.40)], p2=[(5.72, 1.44, -1.98), (7.95, 1.46, -.55), (10.05, 1.32, .85)], p3=[(5.66, 1.42, -1.90), (7.05, 1.36, .55), (8.35, 1.20, 2.45)], p4=[(5.58, 1.40, -1.88), (5.95, 1.26, 1.05), (6.30, 1.10, 2.95)])
    for p, L in P.items():
        for j, (x, y, z) in enumerate(L): k(f'{p}{"abc"[j]}_{S}', 'bilek_' + S if j == 0 else f'{p}{"abc"[j-1]}_{S}', s * x, y, z)
    k('basparmak_' + S, 'bilek_' + S, s * 5.62, 1.52, -2.25)
    # ön bacak ve arka bacak: üst, alt, el/ayak tarağı, dört parmak
    k('on1_' + S, 'gogus2', s * .70, -.42, -1.50); k('on2_' + S, 'on1_' + S, s * .98, -1.36, -1.00); k('on3_' + S, 'on2_' + S, s * .92, -2.30, -1.50)
    for j, (x, z) in enumerate(((.74, -1.78), (.90, -1.86), (1.08, -1.78), (.84, -1.36))): k(f'onp{j+1}_{S}', 'on3_' + S, s * x, -2.86, z)
    k('ar1_' + S, 'kalca', s * .60, -.14, 2.05); k('ar2_' + S, 'ar1_' + S, s * .96, -1.26, 1.56); k('ar3_' + S, 'ar2_' + S, s * .90, -2.12, 2.52)
    for j, (x, z) in enumerate(((.70, 2.04), (.88, 1.94), (1.07, 2.04), (.82, 2.62))): k(f'arp{j+1}_{S}', 'ar3_' + S, s * x, -2.88, z)
UC = {  # kemik zincirlerinin uç noktaları (kemik değil): ağ ve deri bunlara kadar uzanır
    'kuyruk': (0, .02, 11.25), 'burun': (0, 1.66, -7.92), 'cene': (0, 1.50, -7.72), 'dil': (0, 1.66, -7.62),
    'p1_r': (13.05, 1.24, -.25), 'p2_r': (11.70, 1.10, 2.45), 'p3_r': (9.35, .98, 4.25), 'p4_r': (6.62, .92, 4.70), 'basparmak_r': (5.95, 1.72, -3.05),
    'zar_govde_r': (.52, .30, 2.75), 'zar_on_r': (.62, .82, -2.05),  # kanat derisinin gövdede bittiği arka ve ön nokta
    'onp1_r': (.60, -3.10, -2.22), 'onp2_r': (.90, -3.10, -2.42), 'onp3_r': (1.22, -3.10, -2.22), 'onp4_r': (.80, -3.08, -1.02),
    'arp1_r': (.52, -3.10, 1.44), 'arp2_r': (.88, -3.10, 1.22), 'arp3_r': (1.26, -3.10, 1.44), 'arp4_r': (.80, -3.08, 2.98)}
for a in [a for a in UC if a.endswith('_r')]: x, y, z = UC[a]; UC[a[:-2] + '_l'] = (-x, y, z)
# gövde boyunca kesitler: z, merkez y, yarım genişlik, üst yarım yükseklik, alt yarım yükseklik (yol gösterir; yontucu yakın durur, birebir uymak zorunda değil)
KESIT = [(-6.12, 1.88, .34, .34, .34), (-5.56, 1.78, .33, .36, .36), (-4.92, 1.62, .36, .40, .42), (-4.26, 1.38, .40, .44, .46), (-3.62, 1.08, .46, .50, .53), (-2.98, .74, .56, .58, .64), (-2.30, .42, .74, .68, .86), (-1.50, .18, .95, .80, 1.18), (-.60, .10, .98, .82, 1.22), (.30, .10, .88, .76, 1.00), (1.10, .10, .76, .68, .78), (2.10, .06, .80, .70, .74), (3.00, .08, .64, .60, .62), (3.95, .07, .50, .50, .50), (4.95, .03, .40, .40, .40), (5.95, -.03, .32, .32, .32), (6.95, -.07, .25, .25, .25), (7.95, -.08, .195, .20, .195), (8.90, -.08, .145, .15, .145), (9.75, -.06, .105, .11, .105), (10.50, -.03, .07, .072, .07), (11.25, .02, .02, .02, .02)]
if __name__ == '__main__':
    ad = [b[0] for b in B]; assert len(set(ad)) == len(ad); assert all(b[1] is None or ad.index(b[1]) < i for i, b in enumerate(B))
    json.dump(dict(kemik=[dict(ad=a, ana=ad.index(n) if n else -1, p=[round(v, 4) for v in p]) for a, n, p in B], uc=UC, kesit=KESIT, boy=19.2, aciklik=26.1), open(K + '/iskelet.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(len(B), 'kemik')
