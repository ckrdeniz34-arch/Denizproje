"""Başlık, patron, zafer ve hüzün parçaları (bkz. muzik.py)"""
from muzik import *
tek = lambda s: [(a, 1) for a in (s.split() if isinstance(s, str) else s)]
# ------------------------------------------------------------------ BAŞLIK: 24 ölçü
def baslik():
    tohum(1001); k = Parca(24); H = 'D5 D5 Dm Eb Dm Bb Gm D5'.split() + 'Dm Bb Eb D5 Dm F Gm A4'.split() + 'F Bb Gm A Dm D7 EbD D'.split()
    k.ped('dem', [('D5', 8)], 0, 'kontrbas', vel=.55, ac=2., kap=2.5); k.ped('dem', [('D5', 8)], 1, 'cello', vel=.4, ac=2.2, kap=2.5, pan=.2); k.koro_('koro', [('D5', 4), ('Dm', 2), ('Gm', 1), ('D5', 1)], 0, (1,), 'u', .5, 1.8, 2.2, kisi=4)
    k.duduk_('duduk', cumle('r:4 | r:1 A3:1@.6 D4:2b@.8 | A4:2.5b@.95 Bb4:.5c A4:.5b G4:.5b | F4:1b G4:.5b F4:.5b Eb4:2b@.8 | D4:3b@.75 r:1 | r:1 D4:.5@.8 F4:.5b Bb4:2b@.95 | A4:1b G4:.5b A4:.5b F#4:1sb Eb4:1b | D4:3.5b@.7 r:.5', 0, .8), nefes=1.25, tit=(4.8, 28, .35))
    k.arp('arp', H[:16], 0, (0, 2, 3, 4, 5, 4, 3, 2), .55); k.arp('arp', H[16:], 16, (0, 2, 4, 5, 6, 5, 4, 2), .72); k.arp('arp2', H[12:24], 12, (5, 6, 7, 6), .38, 1., -.35)
    k.ped('pes', tek(H[8:]), 0, 'kontrbas', 8, vel=.62, ac=.25, kap=.6); k.ped('yatak', tek(H[8:]), 1, 'cello', 8, vel=.5, ac=.6, pan=.2); k.ped('yatak', tek(H[8:]), 2, 'viyola', 8, vel=.5, ac=.6, pan=-.05, g=.85); k.ped('keman', tek(H[8:16]), 3, 'keman', 8, vel=.42, ac=.9, pan=-.3)
    T = cumle(KANAT1, 8, .72) + cumle(KANAT2, 12, .85); k.ezgi('korno', 'korno', tasi(T, -12), kisi=3, pan=-.22); k.ezgi('cello', 'cello', tasi(T[len(cumle(KANAT1, 8)):], 0), pan=.2, ac=.06, vk=.95)
    T = cumle(KANAT3, 16, .95) + cumle(KANAT4, 20, 1.); k.ezgi('ezgi', 'keman', tasi(T, 12), pan=-.3, ac=.05, onde=.09); k.ezgi('ezgi', 'viyola', T, g=.9, pan=.05, ac=.05, onde=.08); k.ezgi('korno', 'korno', tasi(T, -12), kisi=4, pan=-.2); k.ezgi('trombon', 'trombon', tasi(T, -24), kisi=2, pan=.25, vk=.8); k.ped('pirinc', tek(H[16:]), 1, 'trombon', 16, vel=.6, ac=.12, kap=.5, pan=.2); k.ped('pirinc', tek(H[16:]), 0, 'tuba', 16, vel=.6, ac=.12, kap=.5)
    k.koro_('koro', tek(H[12:16]), 12, (2,), 'a', .55, .7, 1.0); k.koro_('koro_g', tek(H[16:]), 16, (1, 2), 'a', .9, .25, .9, kisi=5); k.koro_('koro_k', tek(H[16:]), 16, (3,), 'a', .85, .3, 1., kadin=True)
    k.ritim('davul', vur_d, 0, ['d...............', '................'] * 4 + ['D.....d.........', 'd.....d.........'] * 2 + ['D.....d.....d...'] * 3 + ['D.....d...D.D.DD'] + ['D.....D.....D.d.', 'D.....d.....D...'] * 3 + ['D.....D.....D.d.', 'D...............'], DV); k.ritim('bendir', vur_b, 8, ['D...k.t...k.t...'] * 8 + ['D.kkT.kD.kkT.kTk'] * 7 + ['D...............'], BD)
    for b, u in ((7, 1.), (15, 1.2)): x = cal('timpani_uzun', 'A2', O * .97, .75, ac=2.4, kap=.3); k.koy('timpani', x * np.linspace(.15, u, x.shape[1]), b * O); k.koy('crash', zil(.6, 'swell'), (b + 1) * O - 3.3)
    for b, v in ((8, .55), (16, 1.), (20, .75)): k.koy('crash', zil(v, 'crash'), b * O); k.koy('timpani', timp('D3', 1.), b * O)
    for q in (1.5, 3): k.koy('timpani', timp('D3', .7), 20 * O + q * V)
    k.koy('zil', cal('cam', 'D6', 3., .5, pan=.4), 23 * O); k.koy('zil', cal('cam', 'A6', 3., .4, pan=.4), 23 * O + V)
    return k.bitir({'dem': (-27, .35, yg_(34)), 'koro': (-27, .9, yg_(110)), 'duduk': (-19.5, .75), 'arp': (-24.5, .5), 'arp2': (-30, .7), 'pes': (-25, .3, yg_(36)), 'yatak': (-24.5, .5, yg_(80)), 'keman': (-26.5, .6, yg_(180)), 'korno': (-19.5, .58, pirinc_), 'cello': (-23.5, .5), 'ezgi': (-18.5, .55, yg_(150)), 'trombon': (-23, .5, pirinc_), 'pirinc': (-23, .5, pirinc_), 'koro_g': (-21.5, .75, yg_(110)), 'koro_k': (-24, .8, yg_(220)), 'davul': (-22.5, .42, vur_), 'bendir': (-24.5, .35, vur_), 'timpani': (-23.5, .5), 'crash': (-25, .5), 'zil': (-33, .8)}, -17.5, GENIS), k
# ------------------------------------------------------------------ PATRON: 28 ölçü, üçleme (dev yürüyüş)
KARA = 'D3:1.5 G2:1.5b A2:1b | F#2:1.5b G2:1.5b Bb2:1b | A2:1.5b Bb2:1.5b C#3:1b | D3:4b'
AK.update({'Dk': ('D2', 'A2 D3', 'D3 F3 A3', 'D4 F4 A4'), 'Ek': ('D2', 'Bb2 Eb3', 'Eb3 G3 Bb3', 'Eb4 G4 Bb4'), 'C#o': ('C#2', 'G2 Bb2', 'E3 G3 Bb3', 'E4 G4 C#5'), 'F#o': ('F#2', 'C3 Eb3', 'F#3 A3 C4', 'F#4 A4 C5'), 'GmD': ('D2', 'Bb2 D3', 'G3 Bb3 D4', 'G4 Bb4 D5')})
def patron():
    tohum(4001); k = Parca(28); U = lambda s: [' '.join({'x': 'D2', 'X': 'D2!', 'e': 'Eb2', 'E': 'Eb2!', 'f': 'F2', 'F': 'F2!', 'c': 'C#2', 'C': 'C#2!', 'g': 'G2', 'G': 'G2!', 'a': 'A2', 'A': 'A2!', 'b': 'Bb2', 'B': 'Bb2!', 'k': 'F#2', 'K': 'F#2!', '.': '.'}[c] for c in q) for q in s]
    u1, u2, u3, u4 = 'X.xX.xX.xXee', 'X.xX.xE.xXcc', 'X.xE.xF.xEcc', 'X.xX.xXxxAAA'; S_ = [u1, u2, u1, u3] + [u1, u2, u3, u1] * 2 + [u1, u2, u3, u4] * 2 + ['X.xX.xX.xXxx', 'X.xE.xX.xExx', 'F.fF.fF.fFff', 'K.kK.kK.kKkk', 'G.gG.gG.gGgg', 'A.aA.aA.aAaa', 'B.bB.bB.bBbb', 'A.aA.aAaaAAA']
    k.kos('kosu', 'cello_kisa', 0, U(S_), 12, sure=.22, vel=(1., .66), pan=.2); k.kos('kosu', 'cello_kisa', 0, U(S_), 12, sure=.22, vel=(1., .6), okt=12, g=.6, pan=-.1); k.kos('kos_bas', 'kontrbas', 0, U(S_), 12, sure=.20, vel=(.95, .7), kap=.1, bas=.02)
    titrek(k, 'titrek', 'keman', [('D4 A4', 1), ('Eb4 Bb4', 1), ('D4 A4', 1), ('C#4 G4', 1)] * 3, 0, vel=.55, pan=-.3); titrek(k, 'titrek', 'viyola', [('A3 D4', 1), ('Bb3 Eb4', 1), ('A3 D4', 1), ('G3 C#4', 1)] * 3, 0, vel=.55, pan=.1)
    M_ = cumle(KARA, 4, .95) + cumle(KARA, 8, 1.); k.ezgi('kara', 'trombon', M_, kisi=3, pan=.2, ac=.012, onde=.03); k.ezgi('kara', 'tuba', tasi(M_, -12), g=.9, ac=.012, onde=.03); k.ezgi('korno', 'korno', tasi(M_, 12), kisi=3, pan=-.25, ac=.012, onde=.04, vk=.9)
    # koro: üçleme hece vuruşları
    for b in list(range(0, 4)) + list(range(8, 12)):
        for q, a, v in ((0, 'Dk', 1.), (1, 'Dk', .8), (4 / 3, 'Dk', .7), (2, 'Ek' if b % 2 else 'Dk', 1.), (3, 'Dk', .85), (10 / 3, 'Dk', .7), (11 / 3, 'Ek', .8)): k.koy('koro', koro_v(' '.join(AK[a][1:3]), .16, v, 'o', .02, .25, 4, vurgu_=.5), b * O + q * V, 1.)
    T = cumle(KANAT1, 12, .95) + cumle(KANAT2, 16, 1.); k.ezgi('ezgi', 'keman', tasi(T, 12), pan=-.3, ac=.03, onde=.08); k.ezgi('ezgi', 'viyola', T, g=.9, pan=.05, ac=.03, onde=.07); k.ezgi('korno', 'korno', tasi(T, -12), kisi=4, pan=-.22, ac=.015); k.koro_('koro_u', tek('Dm Bb EbD D5 Dm F Gm A'), 12, (1, 2), 'a', .85, .15, .6, kisi=4)
    H = 'Dk Ek F F#o Gm A Bb A'; k.koro_('koro_u', tek(H), 20, (1, 2), 'a', 1., .08, .5, kisi=5); k.koro_('koro_k', tek(H), 20, (3,), 'a', .95, .10, .6, kadin=True); L = cumle('D5:1.5 A4:1.5b D5:1b | Eb5:1.5b Bb4:1.5b Eb5:1b | F5:1.5b C5:1.5b F5:1b | F#5:1.5b C5:1.5b F#5:1b | G5:1.5b D5:1.5b G5:1b | A5:1.5b E5:1.5b A5:1b | Bb5:1.5b F5:1.5b Bb5:1b | A5:2b C#5:2b', 20, 1.); k.ezgi('ezgi', 'keman', L, pan=-.3, ac=.03, onde=.08); k.ezgi('trompet', 'trompet', tasi(L, -12), pan=.3, ac=.012, kap=.15); k.ezgi('korno', 'korno', tasi(L, -24), kisi=4, pan=-.2, ac=.012)
    for b, a in zip(range(12, 28), ('Dm Bb EbD D5 Dm F Gm A ' + H).split()):
        for q, v in ((0, 1.), (2, .85), (3, .75), (11 / 3, .8)):
            for nt in AK[a][1].split(): k.koy('pirinc', cal('trombon', nt, .28 if q else .5, v, ac=.006, kap=.12, pan=.25, cent=r_(-5, 5)), b * O + q * V)
            k.koy('pirinc', cal('tuba', AK[a][0], .32 if q else .55, v, ac=.006, kap=.12, pan=.1), b * O + q * V, .9)
    a_ = 'D.....D.....D.....D..D..'; b_ = 'D.....D.....D.....D..DdD'; f_ = 'D..D..D..D..DdDDdDDDDDDD'; k.ritim('davul', vur_d, 0, [a_] * 3 + [b_] + [a_, a_, a_, b_] * 4 + [b_] * 7 + [f_], DV); k.ritim('davul2', vur_d, 0, ['E...........E...........'] * 28, DV)
    p = 'l..m..l..m..L..m..l.mhhl'; q_ = 'L.lM.mL.lM.mL.lM.mLlHhHh'; k.ritim('tom', vur_t, 0, [p] * 12 + [q_] * 15 + ['LlLMmMHhHLLLLlLMmMHhHLLL'], TM); k.ritim('bendir', vur_b, 0, ['D.kT.kD.kT.kD.kT.kD.kTkk'] * 28, BD); s_ = '......S...........S..sss'; k.ritim('trampet', tr, 0, ['........................'] * 4 + [s_] * 16 + ['S..s.sS..s.sS..s.sSssSss'] * 8, TR)
    for b, v in ((0, 1.), (4, .8), (8, .7), (12, 1.), (16, .7), (20, 1.), (24, .8)): k.koy('crash', zil(v, 'crash1' if b % 8 == 0 else 'crash2'), b * O); k.koy('timpani', timp('D3', 1.), b * O)
    for b in range(28):
        for q in (2, 3 + 2 / 3): k.koy('timpani', timp('D3' if b < 20 else 'A2', .7), b * O + q * V)
    for b in (11, 19, 27): k.koy('crash', zil(.7, 'swell'), (b + 1) * O - 3.3)
    return k.bitir({'kosu': (-20.5, .24, par(1900, 6)), 'kos_bas': (-26, .15, yg_(45)), 'titrek': (-26, .5, yg_(200)), 'kara': (-18, .34, pirinc_), 'korno': (-20, .42, pirinc_), 'koro': (-21, .55, yg_(120)), 'koro_u': (-21.5, .6, yg_(120)), 'koro_k': (-25, .7, yg_(220)), 'ezgi': (-20.5, .42, yg_(160)), 'trompet': (-24, .45, pirinc_), 'pirinc': (-21.5, .38, pirinc_), 'davul': (-20.5, .32, vur_), 'davul2': (-22.5, .35, vur_), 'tom': (-24, .32, vur_), 'bendir': (-24.5, .28, vur_), 'trampet': (-25.5, .42), 'timpani': (-24.5, .4), 'crash': (-25.5, .4)}, -14.8), k
# ------------------------------------------------------------------ ZAFER: 8 ölçü, bir kez çalar
AK.update({'Bbz': ('Bb1', 'F2 Bb2', 'D3 F3 Bb3', 'D4 F4 Bb4'), 'Cz': ('C2', 'G2 C3', 'E3 G3 C4', 'E4 G4 C5'), 'Gz': ('G1', 'D3 G3', 'G3 B3 D4', 'D4 G4 B4'), 'Az': ('A1', 'E2 A2', 'A3 C#4 E4', 'E4 A4 C#5')})
def zafer():
    tohum(5001); k = Parca(9); H = 'D Gz Az D Bbz Cz D D'.split(); T = cumle('D4:1.5 A4:1.5b G4:1b | B4:1.5b A4:1.5b F#4:1b | G4:1.5b F#4:1.5b E4:1b | F#4:3b A4:1b | D5:1.5b C5:1.5b Bb4:1b | E5:1.5b D5:1.5b C5:1b | D5:4b | D5:3.6b r:.4', 0, 1.)
    k.ezgi('korno', 'korno', tasi(T, -12), kisi=4, pan=-.2); k.ezgi('ezgi', 'keman', tasi(T, 12), pan=-.3, ac=.05, onde=.08); k.ezgi('ezgi', 'viyola', T, g=.9, pan=.05, ac=.05, onde=.07); k.ezgi('trompet', 'trompet', T, pan=.3, ac=.015, g=.8)
    k.ped('pes', tek(H), 0, 'kontrbas', vel=.7, ac=.12); k.ped('yatak', tek(H), 1, 'cello', vel=.65, ac=.2, pan=.2); k.ped('yatak', tek(H), 2, 'viyola', vel=.6, ac=.2); k.ped('pirinc', tek(H), 1, 'trombon', vel=.7, ac=.06, pan=.2); k.ped('pirinc', tek(H), 0, 'tuba', vel=.7, ac=.06)
    k.koro_('koro', tek(H), 0, (1, 2), 'a', .95, .12, 1., kisi=5); k.koro_('koro_k', tek(H), 0, (3,), 'a', .9, .15, 1.1, kadin=True); k.arp('arp', H[:7], 0, (0, 2, 4, 5, 6, 7, 6, 5, 4, 5, 6, 7, 6, 5, 4, 2), .7)
    for i, nt in enumerate('D3 A3 D4 F#4 A4 D5 F#5 A5 D6'.split()): k.koy('arp', cal('arp', nt, 1.5, .8, kap=1., pan=.2), 7 * O + i * .07)
    for t, nt in ((0, 'D6'), (1.5, 'A6'), (4, 'B6'), (8, 'E6'), (12, 'F#6'), (16, 'Bb5'), (20, 'C6'), (24, 'D6'), (24.5, 'F#6'), (25, 'A6'), (28, 'D7')): k.koy('cam', cal('cam', nt, 1.6, .7, pan=.4), t * V)
    k.ritim('davul', vur_d, 0, ['D.....D.....D.d.', 'D.....d.....D...'] * 3 + ['D.....D.D.D.D.DD', 'D...............'], DV); k.ritim('bendir', vur_b, 0, ['D.kkT.kD.kkT.kTk'] * 7 + ['D...............'], BD)
    for b, v in ((0, 1.), (4, .8), (7, 1.)): k.koy('crash', zil(v, 'crash'), b * O); k.koy('timpani', timp('D3', 1.), b * O)
    x = cal('timpani_uzun', 'D3', O, .8, ac=1.8, kap=.3); k.koy('timpani', x * np.linspace(.2, 1., x.shape[1]), 6 * O); k.koy('crash', zil(.7, 'swell'), 7 * O - 3.3)
    y = k.bitir({'korno': (-19, .55, pirinc_), 'ezgi': (-18, .5, yg_(150)), 'trompet': (-22, .5, pirinc_), 'pes': (-24, .25, yg_(36)), 'yatak': (-24, .5), 'pirinc': (-22, .5, pirinc_), 'koro': (-20, .7, yg_(110)), 'koro_k': (-23, .8, yg_(220)), 'arp': (-23.5, .5), 'cam': (-29, .7), 'davul': (-22, .4, vur_), 'bendir': (-24.5, .35, vur_), 'timpani': (-23, .45), 'crash': (-26, .45)}, -15.5, GENIS); return sonla(y, .002, 1.2), k
# ------------------------------------------------------------------ HÜZÜN: 12 ölçü, döner
def huzun():
    tohum(6001); k = Parca(12); H = 'D5 D5 Dm Bb Eb D5 Gm Dm Bb Gm A4 D5'.split()
    k.ped('dem', [('D5', 12)], 0, 'kontrbas', vel=.45, ac=1.5, kap=2.); k.ped('yatak', tek(H[2:]), 1, 'cello', 2, vel=.42, ac=.9, kap=1.2, pan=.2); k.ped('yatak', tek(H[4:]), 2, 'viyola', 4, vel=.4, ac=1., kap=1.2, pan=-.1, g=.8); k.ped('keman', tek(H[8:]), 3, 'keman', 8, vel=.38, ac=1.2, kap=1.4, pan=-.3)
    k.duduk_('duduk', cumle('r:2 A3:.5@.6 D4:1.5b@.8 | A4:3b@.95 Bb4:.5c A4:.5b | G4:1b F4:.5b G4:.5b F4:2b | D4:1b F4:1b Bb4:2b@1 | A4:1.5b G4:.5b F#4:1sb Eb4:1b | D4:3.4b@.8 r:.6 | r:1 G4:.5@.8 A4:.5b Bb4:2b | A4:1b F4:1b D4:2b | F4:1@.9 Bb4:1b D5:2b@1 | C5:.5b Bb4:.5b A4:1b G4:2b | A4:3b@.85 G4:.5b E4:.5b | D4:3.6b@.7 r:.4', 0, .85), nefes=1.35, tit=(4.6, 30, .4))
    for b, a in enumerate(H[1:], 1):
        N = (AK[a][1] + ' ' + AK[a][2]).split()
        for q, i, v in ((0, 0, .6), (1.5, 2, .45), (3, min(3, len(N) - 1), .4)): k.koy('arp', cal('arp', N[i], 1.4, v, kap=1., pan=.25), b * O + q * V + r_(0, .02))
    k.koro_('koro', tek(H[6:]), 6, (1,), 'u', .5, 1.1, 1.4, kisi=4); k.ritim('davul', vur_d, 6, ['d...............', '................', 'd...............', '................', 'd...............', 'd...............'], DV)
    y = k.bitir({'dem': (-27, .35, yg_(34)), 'yatak': (-24, .55, yg_(80)), 'keman': (-26, .65, yg_(180)), 'duduk': (-18.5, .8), 'arp': (-24.5, .6), 'koro': (-25.5, .9, yg_(110)), 'davul': (-26, .6)}, -19.5, GENIS); return y, k
PARCA = dict(baslik=baslik, patron=patron, zafer=zafer, huzun=huzun)
