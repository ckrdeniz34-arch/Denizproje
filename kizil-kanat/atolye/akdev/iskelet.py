"""Ak Dev'in iskeleti: ad -> (ana, dünyadaki yer). Ayakta, kollar yanda; ileri -Z. Zincir, kaya ve gürz kemikleri serbesttir (yerlerini hareket modülü yazar)."""
SAG = dict(kurek=('gogus2', (3.4, 29.6, .2)), kol=('kurek', (9.7, 28.8, .2)), onkol=('kol', (13.2, 21.0, .9)), el=('onkol', (14.3, 12.2, -1.5)),
    bas1=('el', (12.2, 10.0, -3.0)), bas2=('bas1', (11.2, 7.9, -4.3)), p1a=('el', (12.75, 7.5, -3.6)), p1b=('p1a', (12.8, 5.0, -4.45)), p2a=('el', (14.6, 7.0, -2.75)), p2b=('p2a', (14.7, 4.4, -3.35)), p3a=('el', (16.3, 7.5, -1.4)), p3b=('p3a', (16.45, 5.1, -1.85)),
    but=('kok', (4.2, 14.9, .5)), baldir=('but', (5.6, 8.4, -.9)), ayak=('baldir', (5.95, 2.4, .7)), parmak=('ayak', (6.3, 1.0, -3.0)))
ORTA = dict(kok=(None, (0, 15.6, .6)), bel=('kok', (0, 18.6, .5)), gogus=('bel', (0, 22.4, .2)), gogus2=('gogus', (0, 26.6, -.2)), boyun=('gogus2', (0, 30.9, -2.0)), kafa=('boyun', (0, 32.7, -3.9)), cene=('kafa', (0, 32.1, -4.9)), sakal=('cene', (0, 30.9, -6.6)))
HALKA = {'zsag': 9, 'zsol': 7, 'zboyA': 6, 'zboyB': 5}  # kopuk zincirlerin bakla sayısı
def kemikler():
    K = [(a, v[0], v[1]) for a, v in ORTA.items()]
    for s, k in (('_r', 1), ('_l', -1)): K += [(a + s, v[0] + ('' if v[0] in ORTA else s), (v[1][0] * k, v[1][1], v[1][2])) for a, v in SAG.items()]
    for a, n in HALKA.items(): K += [(f'{a}{i}', 'kok', (0, 0, 0)) for i in range(n)]
    K += [('kaya0', 'kok', (26, 3, 0)), ('kaya1', 'kok', (35, 3, 0)), ('gurz', 'kok', (60, 8, 0)), ('bilezik0', 'gogus2', (0, 30.7, -2.0)), ('bilezik1', 'onkol_r', (14.05, 14.6, -.95)), ('bilezik2', 'onkol_l', (-14.05, 14.6, -.95))]; ad = [k[0] for k in K]
    return [dict(ad=a, ana=-1 if b is None else ad.index(b), p=list(map(float, p))) for a, b, p in K]
NO = {k['ad']: i for i, k in enumerate(kemikler())}
YER = {k['ad']: k['p'] for k in kemikler()}
if __name__ == '__main__': print(len(NO), 'kemik')
