"""Müzik: beş parça, tek ızgara (72 vuruş, re). Vampir teması: re la si♭ la fa♯ · Kurt teması: re la si la fa. python muzik.py [parça ...]"""
import sys, time, json, os
from calgi import *
import kit as K
O, V = OLCU, VUR; ON = OLCU / 16  # on altılık
def cumle(s, b0=0, g=.8):  # "D4:1 A4:2b Bb4:.5b@.9 r:1 | ..." -> [(sn, süre, nota, güç, bayrak)]; bar çizgisi yalnız göz için
    t = b0 * O; L = []
    for w in s.replace('|', ' ').split():
        a, q = w.split(':'); v = g
        if '@' in q: q, v = q.split('@'); v = float(v)
        d = q.rstrip('bksvt'); fl = q[len(d):]; d = float(d) * V
        if a != 'r': L.append((t, d, a, float(v), fl))
        t += d
    return L
def cal(k, iz, f, L, g=1.0, **o):  # tek tek vurulan çalgı için cümle
    for t, d, n, v, fl in L: k.koy(iz, f(n, v, **o), t + r_(-.005, .005), g)
def cizgili(k, iz, f, L, g=1.0, **o):  # yaylı/nefesli cümle: bütün ses tek seferde
    b = L[0][0]; s = max(t + d for t, d, *_ in L) - b + .1; k.koy(iz, f([(t - b, d, n, v, fl) for t, d, n, v, fl in L], s, **o), b, g)
def uclu(k, iz, akorlar, f, b0=0, g=1.0, vel=(.92, .55, .62, .80, .55, .66), adim=(0, 3, 6, 8, 11, 14), don=True):  # 3+3+2 kırık akor
    for b, a in enumerate(akorlar):
        a = a.split(); S = (0, 2, 3, 1, 3, 4) if (b % 2 == 0 or not don) else (0, 3, 2, 1, 4, 2)
        for q, (st, i) in enumerate(zip(adim, S)): k.koy(iz, f(a[min(i, len(a) - 1)], vel[q] * r_(.92, 1.06)), (b0 + b) * O + st * ON + r_(-.006, .008), g)
def ritim(k, iz, f, satirlar, b0=0, g=1.0, harf=None, sal=.006):  # her satır bir ölçü, 16 adım
    for b, s in enumerate(satirlar):
        for i, c in enumerate(s.replace(' ', '')):
            if c != '.': ad, v = harf[c]; k.koy(iz, f(ad, v * r_(.90, 1.05)) if ad else f(v * r_(.92, 1.04)), (b0 + b) * O + i * ON + r_(-sal, sal), g)
BH = {'D': ('dum', .95), 'd': ('dum', .55), 'T': ('tek', .80), 't': ('tek', .45), 'k': ('ka', .42), 'S': ('sak', .75)}
DH = {'D': ('dum', .95), 'd': ('dum', .55), 'T': ('tek', .80), 't': ('tek', .48), 'k': ('ka', .42)}
def ped(k, iz, L, f=None, g=1.0): # [(ölçü, ölçü sayısı, notalar)] uzun sesler
    for b, d, nt in L: k.koy(iz, f(nt.split() if ' ' in nt else [nt], d * O), b * O - .25, g)
yg_ = lambda f: (lambda x: yg(x, f, 2)); ag_ = lambda f: (lambda x: ag(x, f, 1))
# ------------------------------------------------------------------ M2 Kızıl Sis
KS_AKOR = ['D3 A3 D4 F#4 A4', 'D3 A3 Eb4 F#4 A4', 'D3 G3 Bb3 D4 G4', 'D3 A3 D4 F#4 C5', 'G3 Bb3 D4 G4 Bb4', 'F#3 A3 D4 F#4 A4', 'G3 C4 Eb4 G4 C5', 'A3 C4 Eb4 G4 Bb4', 'D3 Bb3 D4 F#4 Bb4', 'G3 D4 G4 Bb4 D5', 'G3 Eb4 G4 Bb4 D5', 'A3 D4 F#4 A4 D5', 'D3 G3 Bb3 D4 G4', 'G3 Bb3 Eb4 G4 Bb4', 'G3 C4 Eb4 G4 C5', 'D3 A3 D4 F#4 A4']
KS_EZGI = 'D4:1 A4:2b@.95 Bb4:.5b A4:.5b | F#4:3b r:1 | G4:1 Bb4:1.5b@.9 A4:.5b G4:1b | F#4:1 Eb4:1b D4:1.8b r:.2 | G4:1 D5:2b@1 Eb5:.5b D5:.5b | C5:1b Bb4:1b A4:1.8b r:.2 | G4:1 A4:.5b Bb4:.5b A4:1b G4:1b | F#4:.75 G4:.25b A4:2.7b r:.3 | D5:1.5@.95 C5:.5b Bb4:2b | A4:.5 G4:.5b Bb4:1b D4:1.8b r:.2 | Eb4:1 G4:1b Bb4:1b D5:1b@.95 | C5:.5b Bb4:.5b A4:2.7b r:.3 | D4:1 A4:1.5b@.9 C5:.5b Bb4:.5b A4:.5b | G4:1 Bb4:1b A4:.5b G4:.5b F#4:1b | Eb4:1 F#4:.5b G4:.5b F#4:1b Eb4:1b | D4:3b r:1'
def kizilsis():
    K.tohum(201); a = Kayit(16); e = Kayit(16)
    uclu(a, 'kanun', KS_AKOR[:15], lambda n, v: kanun(n, v), 0)
    for i, n in enumerate('D3 A3 D4 F#4 A4 D5'.split()): a.koy('kanun', kanun(n, .75 - .05 * i, 3.4), 15 * O + i * ON * 1.5 + r_(0, .01))
    for b, s in ((3, 'r:3 A4:.25 Bb4:.25 C5:.25 D5:.25'), (7, 'r:2.5 Eb5:.25 D5:.25 C5:.25 Bb4:.25 A4:.25 G4:.25'), (11, 'r:3 D5:.25 Eb5:.25 F#5:.25 G5:.25'), (14, 'r:3 Eb5:.25 D5:.25 C5:.25 A4:.25')): cal(a, 'kanun2', kanun, cumle(s, b, .5))
    ped(a, 'pes', [(0, 2, 'D3'), (2, 2, 'D3'), (4, 1, 'G2'), (5, 1, 'D3'), (6, 1, 'G2'), (7, 1, 'A2'), (8, 1, 'Bb2'), (9, 2, 'G2'), (11, 1, 'D3'), (12, 1, 'D3'), (13, 2, 'G2'), (15, 1, 'D3')], lambda nt, d: yay([(.05, d + .3, nt[0], .62, 't')], d + .8, 'cello') + 0)
    cizgi_cam = 'A5:4 | G5:2 F#5:2 | G5:4 | F#5:4 | Bb5:4 | A5:4 | G5:2 Eb5:2 | C6:4 | D6:4 | D6:2 Bb5:2 | Bb5:4 | A5:4 | G5:4 | Bb5:2 G5:2 | Eb5:2 G5:2 | F#5:4'
    for t, d, n, v, _ in cumle(cizgi_cam, 0, .55): a.koy('cam', cam_yay(n, d, v, .5, 1.2), t)
    ped(a, 'koro', [(0, 2, 'D3 A3'), (2, 1, 'D3 G3 Bb3'), (3, 1, 'D3 A3'), (4, 1, 'G3 D4'), (5, 1, 'A3 D4'), (6, 1, 'G3 C4'), (7, 1, 'A3 Eb4'), (8, 1, 'Bb3 D4 F#4'), (9, 1, 'G3 D4'), (10, 1, 'G3 Bb3 Eb4'), (11, 1, 'A3 D4'), (12, 1, 'G3 D4'), (13, 1, 'G3 Bb3 Eb4'), (14, 1, 'G3 C4 Eb4'), (15, 1, 'D3 A3 D4')], lambda nt, d: koro(nt, d + .2, .6, 'u', 1.1, 1.3, 3))
    ritim(a, 'bendir', bendir, ['D.............k.', '......t...k.....', 'd.............k.', '......t...k...t.'] * 4, 0, 1, BH)
    L = cumle(KS_EZGI, 0, .8)
    cizgili(e, 'cello', yay, L[:21], tip='kemence', ay=dict(pr=1.5, bas=1.9, vb=.16)); cizgili(e, 'cello', yay, L[21:], tip='kemence', ay=dict(pr=1.5, bas=1.9, vb=.16))
    for t, d, n, v, _ in L:
        if d >= V * .9: e.koy('cam', cam_yay(hz(n) * 2, d * .95, v * .5, .18, .8), t)
        elif d >= V * .4: e.koy('cam', cam(hz(n) * 2, ns(1.2), .9, .10 * v, tut=(1, .3, .1, .03, 0)), t)
    for b, s in ((1, 'r:3 D4:.25 F#4:.25 A4:.25 D5:.25'), (5, 'r:3 F#4:.25 G4:.25 A4:.25 C5:.25'), (9, 'r:2.5 G4:.25 A4:.25 Bb4:.25 D5:.25 G5:.5'), (15, 'r:2 A5:.125 G5:.125 F#5:.25 Eb5:.25 D5:.25 A4:1')): cal(e, 'kanun', kanun, cumle(s, b, .62))
    A1 = a.bitir({'kanun': (-20, -.22, .42), 'kanun2': (-25, .30, .5), 'pes': (-29, .12, .35, yg_(70)), 'cam': (-28.5, .34, .8), 'koro': (-28.5, -.05, .9), 'bendir': (-28, .15, .5)})
    E1 = e.bitir({'cello': (-19, .05, .55), 'cam': (-30, -.15, .8), 'kanun': (-23.5, -.25, .5)}); return A1, E1
# ------------------------------------------------------------------ M3 Gümüş Yol
GY_SAZ = ['D4 F4 A4 D4 E4 F4', 'D4 A4 G4 F4 E4 F4', 'D4 G4 B4 D4 B4 A4', 'D4 A4 F4 E4 F4 D4', 'F4 A4 C5 F4 C5 A4', 'E4 G4 C5 E4 D5 C5', 'D4 G4 B4 D5 B4 G4', 'E4 A4 C5 B4 A4 E4', 'G4 B4 D5 G4 D5 B4', 'F4 A4 D5 A4 F4 E4', 'F4 A4 C5 A4 C5 D5', 'G4 C5 E5 D5 C5 G4', 'D4 A4 D5 C5 A4 F4', 'D4 G4 B4 A4 G4 B4', 'E4 G4 C5 B4 G4 E4', 'D4 F4 A4 D5 A4 D4']
GY_EZGI = 'D5:1 A5:2b@.95 B5:.5b A5:.5b | F5:3b r:1 | G5:1 B5:1b@.9 A5:.5b G5:.5b F5:1b | E5:1 F5:.5b E5:.5b D5:1.8b r:.2 | F5:1 C6:2b@1 D6:.5b C6:.5b | A5:1b G5:1b E5:1.8b r:.2 | G5:.5 A5:.5b B5:2b@.95 A5:.5b G5:.5b | A5:3.2b r:.8 | G5:1.5@.9 A5:.5b B5:1b D6:1b@1 | A5:2b F5:1b E5:.5b D5:.5b | F5:1 A5:1b C6:1b A5:1b | G5:1 E5:1b G5:1.8b r:.2 | D5:1 A5:1.5b@.95 C6:.5b B5:.5b A5:.5b | G5:1 B5:1b A5:.5b G5:.5b F5:1b | E5:1 G5:.5b A5:.5b G5:1b E5:1b | D5:3b r:1'
def gumusyol():
    K.tohum(301); a = Kayit(16); e = Kayit(16); AD = (0, 3, 6, 8, 11, 14); GU = (.95, .72, .78, .90, .72, .78)
    for b, s in enumerate(GY_SAZ):
        N = s.split(); son = b == 15
        for q in range(16):
            t = b * O + q * ON + r_(-.005, .006)
            if q in AD: i = AD.index(q); a.koy('saz', saz(N[i], GU[i] * r_(.93, 1.05), 1.5, sus=.52 if q in (0, 3, 8, 11) else .36, dem=i in (0, 3), yon=1), t)
            elif not (son and q > 9) and r_(0, 1) < (.80 if b % 4 != 3 else .62): a.koy('saz', saz(('A3', 'D4')[q % 2], (.30, .36)[q % 2] * r_(.85, 1.1), 1.0, sus=.16, dem=False, yon=-1), t)
        if b % 2 == 0: a.koy('pes', saz(('D3', 'D3', 'F3', 'G3', 'G3', 'F3', 'D3', 'A3')[b // 2], .85, 3.0, dem=False), b * O)
    H1 = ['D.....T...d.T...', 'D..k..T.d...T.k.', 'D.....T...d.T...', 'D..k..T.d..kT.tk']; H2 = ['D..k.kT.D.k.T.k.', 'D..k.kT.d.kkT.k.', 'D..k.kT.D.k.T.k.', 'D..kTkT.D.kkT.TT']; ritim(a, 'bendir', bendir, H1 * 2 + H2[:3] + H1[3:] + H2, 0, 1, BH)
    ped(a, 'nefes', [(b, 2, ('D3 A3', 'D3 G3', 'F3 C4', 'G3 D4', 'G3 D4', 'F3 C4', 'D3 A3', 'E3 A3')[b // 2]) for b in range(0, 16, 2)], lambda nt, d: nefes_dem(nt, d + .5, .8))
    ped(a, 'yay', [(4, 1, 'F3'), (5, 1, 'G3'), (6, 1, 'G3'), (7, 1, 'A3'), (8, 1, 'G3'), (9, 1, 'D3'), (10, 1, 'F3'), (11, 1, 'G3'), (12, 1, 'D3'), (13, 1, 'G3'), (14, 1, 'A3'), (15, 1, 'D3')], lambda nt, d: yay([(.05, d + .3, nt[0], .5, 't')], d + .8, 'cello'))
    L = cumle(GY_EZGI, 0, .78); kes = [i for i, q in enumerate(L) if q[0] >= 8 * O][0]; cizgili(e, 'kaval', kaval, L[:kes]); cizgili(e, 'kaval', kaval, L[kes:])
    cizgili(e, 'kaval2', kaval, cumle('r:4 | r:2 A4:1 C5:.5b D5:.5b | r:4 | r:4 | r:4 | r:2 C5:1 B4:.5b A4:.5b | r:4 | r:2 E5:1 D5:.5b C5:.5b | r:4', 0, .55), koyu=.6)
    cizgili(e, 'kaval2', kaval, cumle('G4:4 | A4:2 F4:2b | A4:2 C5:2b | G4:2 E4:2b | F4:4 | G4:2 D4:2b | E4:2 G4:2b | F4:1 A4:2.5b', 8, .55), koyu=.6)
    A1 = a.bitir({'saz': (-20, .20, .32), 'pes': (-26, 0, .3), 'bendir': (-23.5, -.15, .34), 'nefes': (-30, 0, .6), 'yay': (-29.5, -.25, .5, yg_(80))}); E1 = e.bitir({'kaval': (-19, -.08, .55), 'kaval2': (-25, .28, .7)}); return A1, E1
# ------------------------------------------------------------------ M4 Baskın (dövüş katmanı, tek kanal) + koşu ve öfke davulları
def yaylilar(L, g=1.0, kisi=3, tip='cello'):  # kısa yay darbeleri topluluğu
    b = L[0][0]; s = max(t + d for t, d, *_ in L) - b + .3; y = 0
    for i in range(kisi): y = y + yay([(max(0, t - b + r_(0, .012)), d, hz(n) * 2 ** (r_(-5, 5) / 1200), v * r_(.9, 1.05), 'v') for t, d, n, v, fl in L], s, tip, ay=dict(bas=2.4, gur=.2, at=2.5, hv=.25, pr=3))
    return y / kisi ** .6 * g, b
def baskin():
    K.tohum(401); a = Kayit(8)
    ritim(a, 'davul', lambda ad, v: davul_vur(v), ['D..d..D.D..d..D.', 'D..d..D.D..d.dD.', 'D..d..D.D..d..D.', 'D..d..DdD..D.dDd', 'D..d..D.D..d..D.', 'D..d..D.D..d.dD.', 'D..d..DdD..d..Dd', 'D..D..D.DdDdDDDD'], 0, 1, {'D': ('x', .95), 'd': ('x', .55)})
    ritim(a, 'cubuk', lambda ad, v: cubuk(v), ['.k.T.kk..k.T.kkT', 'kk.T.kkk.k.T.k.T', '.k.T.kk..k.T.kkT', 'kk.T.kkkkkTkTkTT', '.k.T.kkT.k.T.kkT', 'kk.T.kkT.kkT.kkT', '.k.T.kkT.k.T.kTT', 'kkTTkkTTkTkTTTTT'], 0, 1, {'T': ('x', .72), 'k': ('x', .34)})
    ritim(a, 'darbuka', darbuka, ['d.kkTk.kd.kkTk.k', 'd.kkTk.kd.kkTkTk', 'D.kkTkkkd.kkTk.k', 'D.kkTkkkDkTkTkTk', 'D.kkTkkkD.kkTkkk', 'D.kkTkkkD.kkTkTk', 'D.kkTkkkD.kkTkkk', 'DkkkTkkkTkTkTTTT'], 0, 1, DH)
    S = ['D3! D3 D3 D3! D3 D3 C3! D3', 'D3! D3 D3 D3! D3 A2 C3! D3', 'D3! D3 D3 D3! D3 D3 G3! A3', 'G3! G3 G3 A3! A3 A3 C3! C3', 'D3! D3 D3 D3! D3 D3 C3! D3', 'D3! D3 D3 D3! D3 A2 C3! D3', 'G3! G3 G3 G3! A3 A3 A3! A3', 'C3! C3 D3 C3! C3 A2! C3! C3']
    for b, s in enumerate(S):
        L = [((b * O + i * V / 2), V * .27, w.rstrip('!'), .98 if '!' in w else .66, 'v') for i, w in enumerate(s.split())]; y, t = yaylilar(L); a.koy('yay', y, t); L2 = [(t_, d, hz(n) * 2, v * .8, f) for t_, d, n, v, f in L]
        if b >= 4: y, t = yaylilar(L2, kisi=2, tip='kemence'); a.koy('yay2', y, t)
        else: y, t = yaylilar([q for q in L2 if q[3] > .7], kisi=2, tip='kemence'); a.koy('yay2', y, t)
    for b, ch in ((4, 'D4 A4'), (5, 'D4 A4'), (6, 'G4 D5'), (7, 'A4 D5')):
        for q, st in enumerate((0, 3, 6, 8, 11, 14)):
            for n in ch.split(): y, t = yaylilar([(0, .16, n, (1, .7, .8, .95, .7, .85)[q], 'v')], kisi=2, tip='kemence'); a.koy('vurgu', y, b * O + st * ON)
    return a.bitir({'davul': (-19, 0, .22), 'cubuk': (-25.5, 0, .18), 'darbuka': (-24, 0, .2), 'yay': (-22, 0, .3, yg_(70)), 'yay2': (-24.5, 0, .35), 'vurgu': (-24, 0, .45)}).mean(0)[None]
def kosu():  # dokuz m/sn üstünde açılan hafif çerçeve davul
    K.tohum(451); a = Kayit(2); ritim(a, 'b', bendir, ['D.k.t.k.d.k.t.kk', 'D.k.t.k.d.k.T.tk'], 0, 1, BH); ritim(a, 'z', lambda ad, v: zil(v), ['x.o.x.o.x.o.x.o.', 'x.o.x.o.x.o.x.oo'], 0, 1, {'x': ('x', .5), 'o': ('x', .25)}); return a.bitir({'b': (-19, 0, .25), 'z': (-27, 0, .3)}).mean(0)[None]
def ofke():  # Kan / Öfke dolunca: ikinci davul
    K.tohum(461); a = Kayit(2); ritim(a, 'd', lambda ad, v: davul_vur(v, 1.32), ['D.dD.dD.D.dD.dDd', 'D.dD.dD.DdDdDDDD'], 0, 1, {'D': ('x', .85), 'd': ('x', .45)}); ritim(a, 't', darbuka, ['T.kT.kT.T.kT.kTk', 'T.kT.kT.TkTkTTTT'], 0, 1, DH); ritim(a, 'b', bendir, ['..S...S...S...S.', '..S...S...SkS.SS'], 0, 1, BH); return a.bitir({'d': (-20, 0, .25), 't': (-22, 0, .3), 'b': (-24, 0, .3)}).mean(0)[None]
# ------------------------------------------------------------------ M5 Son Taş
def sontas():
    K.tohum(501); a = Kayit(16)
    ck = dict(bas=2.3, vb=.19, gur=.18, pr=3); L1 = cumle('D3:1 A3:2b@1 Bb3:.5b A3:.5b | F#3:3b G3:.5 F#3:.4b r:.1 | G3:1 Bb3:1.5b@1 A3:.5b G3:1b | F#3:1 Eb3:1b D3:1.9b', 0, .9); cizgili(a, 'cello', yay, L1, tip='cello', ay=ck); cizgili(a, 'cello8', yay, [(t, d, hz(n) * 2, v * .85, f) for t, d, n, v, f in L1], tip='kemence', ay=dict(ck, pr=1))
    L2 = cumle('D4:1 A4:2b@1 B4:.5b A4:.5b | F4:3b G4:.5 F4:.4b r:.1 | G4:1 B4:1.5b@1 A4:.5b G4:1b | F4:1 E4:1b D4:1.9b', 4, .9); cizgili(a, 'kemence', yay, L2, tip='kemence', ay=ck, tit=(6.0, 20, .15))
    for s, b, iz, tp in (('D4:1 Eb4:.5 F#4:.5b A4:1.9b@1', 8, 'cello8', 'kemence'), ('D4:.5 E4:.5b F4:1b A4:1.9b@1', 9, 'kemence', 'kemence'), ('Bb4:1.5@1 A4:.5b G4:1.9b', 10, 'cello8', 'kemence'), ('B4:1.5@1 C5:.5b D5:1.9b@1', 11, 'kemence', 'kemence')): cizgili(a, iz, yay, cumle(s, b, .92), tip=tp, ay=ck)
    L3 = cumle('D5:2@1 C5:1b A4:1b | G4:1 A4:1b C5:1.9b@1 r:.1 | D5:3@1 C5:.9b r:.1 | A4:1 G4:1b D4:1.9b', 12, .95); cizgili(a, 'kemence', yay, L3, tip='kemence', ay=ck, tit=(6.0, 22, .12)); cizgili(a, 'cello', yay, [(t, d, hz(n) / 2, v, f) for t, d, n, v, f in L3], tip='cello', ay=ck)
    AK = ['D3 A3 D4', 'D3 F#3 A3', 'D3 G3 Bb3', 'D3 A3', 'D3 A3 D4', 'D3 F3 A3', 'D3 G3 B3', 'D3 A3', 'D3 A3 D4', 'D3 F3 A3', 'G3 Bb3 D4', 'G3 B3 D4', 'D3 A3 D4', 'G3 C4 G4', 'A3 D4 A4', 'D3 A3 D4']; ped(a, 'koro', [(b, 1, s) for b, s in enumerate(AK)], lambda nt, d: koro(nt, d + .15, .8, 'o', .7, 1.1, 3))
    ped(a, 'pes', [(b, 2, n) for b, n in ((0, 'D3'), (2, 'D3'), (4, 'D3'), (6, 'D3'), (8, 'D3'), (10, 'G2'), (12, 'D3'), (14, 'D3'))], lambda nt, d: yay([(.05, d + .3, nt[0], .75, 't')], d + .8, 'cello', ay=dict(bas=2.2, vb=.2)))
    KA = ['D3 A3 D4 A4 D5', 'D3 A3 D4 F#4 A4', 'D3 G3 D4 G4 Bb4', 'D3 A3 D4 A4 D5', 'D3 A3 D4 A4 D5', 'D3 A3 D4 F4 A4', 'D3 G3 D4 G4 B4', 'D3 A3 D4 A4 D5', 'D3 A3 D4 A4 D5', 'D3 A3 D4 A4 D5', 'G3 D4 G4 Bb4 D5', 'G3 D4 G4 B4 D5', 'D3 A3 D4 A4 D5', 'C4 G4 C5 D5 G5', 'A3 D4 A4 D5 A5', 'D3 A3 D4 A4 D5']
    uclu(a, 'kanun', KA, lambda n, v: kanun(n, v), 0, vel=(.95, .62, .72, .88, .62, .76)); uclu(a, 'saz', KA, lambda n, v: saz(n, v, 1.2, sus=.4, dem=False), 0, vel=(.9, .6, .7, .85, .6, .75), don=False)
    for b, g in ((3, .8), (7, .85), (11, 1), (15, .8)):  # boynuz soluğu: ölçü sonuna doğru kabarır
        n = ns(O * 1.05); t = np.arange(n) / SR; z = np.clip(t / O, 0, 1) ** 1.6 * np.where(t > O, np.exp(-(t - O) / .05), 1); y = 0
        for nt in ('D3', 'A3'): f = np.full(n, hz(nt)) * 2 ** (4 * yavas(n, 4) / 1200); h = np.arange(1, 26); F = 80; zz = np.interp(np.linspace(0, n - 1, F), np.arange(n), z); y = y + topla(f, np.array([np.exp(-k * hz(nt) / (300 + 1100 * zz)) * zz for k in h]))
        a.koy('boynuz', np.tanh(norm(y, 1) * 1.4), b * O, g)
    for b in (0, 4, 8, 12): a.koy('davul', davul_vur(1.0, .92), b * O); a.koy('davul', davul_vur(.7, .92), b * O + O * 1.5)
    return a.bitir({'cello': (-21.5, -.18, .4), 'cello8': (-22, -.18, .5), 'kemence': (-20, .22, .5), 'koro': (-26, 0, .8), 'pes': (-29, 0, .3, yg_(70)), 'kanun': (-25, -.35, .4), 'saz': (-26, .35, .35), 'boynuz': (-25, 0, .8), 'davul': (-25, 0, .6)})
# ------------------------------------------------------------------ M1 Tek Ay: iki katman; değişen notalar hiç aynı anda çalmaz
def tekay():
    K.tohum(101); v = Kayit(12); k = Kayit(12)
    def camli(s, b, g=.6):
        for t, d, n, q, _ in cumle(s, b, g): v.koy('cam', cam_yay(n, d * .98, q, .22 if d < V else .4, 1.4), t); v.koy('cam', cam_yay(hz(n) / 2, d * .98, q * .5, .3, 1.2), t)
    camli('D5:1 A5:2@.7 Bb5:.5 A5:.5 | F#5:3.6', 0); camli('D5:4@.32 | G5:2@.30 A5:2@.30', 2); camli('D5:4@.24 | D5:2@.24 C5:2@.24 | D5:4@.24 | G5:2@.24 D5:2@.24', 4); camli('G5:1 Bb5:1 D6:1.5@.7 C6:.5 | Bb5:1 A5:1.5 G5:.5 F#5:1 | G5:2@.42 D5:2@.38 | D5:4@.36', 8, .5)
    cizgili(v, 'cello', yay, cumle('r:2 D4:.5 C4:.5b A3:1b | G3:1 A3:1b D3:1.9b', 2, .62), tip='cello'); cizgili(v, 'cello', yay, cumle('D4:1 A4:2b@.95 Bb4:.5b A4:.5b | F#4:2b G4:.5b F#4:.5b Eb4:1b | D4:2.8b', 4, .8), tip='kemence', ay=dict(pr=1.5, bas=1.8, vb=.16)); cizgili(v, 'cello', yay, cumle('G4:1 Bb4:1b D5:1.5b@.95 C5:.5b | Bb4:1b A4:1.5b G4:.5b F#4:1b | G4:1b A4:1b D4:2b | D4:2b@.6', 8, .8), tip='kemence', ay=dict(pr=1.5, bas=1.8, vb=.16))
    for b, s in ((6, 'r:1 D5:.5 G5:.5 A5:.5 D6:1.5'), (7, 'C6:.75 A5:.75 G5:.5 D5:2'), (11, 'r:1 D5:.5 A5:.5 D6:.5 A6:1.5'), (2, 'r:.5 D5:.5 A5:.5 D6:.5'), (3, 'r:2 G5:.5 A5:.5 D6:1')):
        for t, d, n, q, _ in cumle(s, b, .5): v.koy('damla', cam(hz(n), ns(2.4), 2.0, .20 * q, tut=(1, .35, .12, .04, 0)), t)
    ped(v, 'koro', [(b, 2, 'D3 A3') for b in range(0, 12, 2)], lambda nt, d: koro(nt, d + .2, .55, 'u', 1.6, 1.8, 4)); ped(v, 'pes', [(0, 4, 'D3'), (4, 4, 'D3'), (8, 4, 'D3')], lambda nt, d: yay([(.05, d + .3, nt[0], .5, 't')], d + .8, 'cello'))
    cizgili(k, 'kaval', kaval, cumle('D5:1 A5:2b@.95 B5:.5b A5:.5b | F5:2.4b E5:.5b D5:.9b', 2, .75)); cizgili(k, 'kaval', kaval, cumle('G5:1 A5:1b B5:1b@.9 A5:1b | G5:1 F5:1b E5:1b D5:.9b', 6, .75)); cizgili(k, 'kaval', kaval, cumle('A5:3@.45 G5:1b | A5:3.8b@.55 | D6:1.5@.95 B5:.5b A5:2b | F5:1 G5:.5b A5:.5b D5:1.9b', 8, .72))
    for b, s in ((0, 'D4:1.5 A4:.5 D5:2'), (1, 'r:1 D4:.5 G4:.5 A4:2'), (4, 'D4:1.5 A4:.5 C5:1 D5:1'), (5, 'r:1 G4:.5 A4:.5 D5:2'), (8, 'D4:.75 A4:.75 D5:.5 D4:.75 A4:.75 D5:.5'), (9, 'D4:.75 G4:.75 D5:.5 D4:.5 A4:.5 C5:.5 D5:.5'), (2, 'D4:4'), (3, 'D4:4'), (6, 'D4:2 G4:2'), (7, 'D4:4'), (10, 'D4:2 A4:2'), (11, 'D4:4')): cal(k, 'saz', lambda n, q: saz(n, q, 2.6), cumle(s, b, .6))
    ritim(k, 'bendir', bendir, ['D.......d...t...', 'D.......d...t.k.'] * 2 + ['D...k...d...t...', 'D...k...d..kt.k.'] * 2 + ['D..k..t.d..k..t.', 'D..k.kT.d.kkT.TT', 'D.......d...t...', 'D.......d.......'], 0, 1, BH); ped(k, 'nefes', [(b, 2, 'D3 A3') for b in range(0, 12, 2)], lambda nt, d: nefes_dem(nt, d + .6, .8))
    return v.bitir({'cam': (-21.5, .15, .8), 'cello': (-20.5, -.12, .6), 'damla': (-26, .3, .9), 'koro': (-28, 0, .9), 'pes': (-30, 0, .4, yg_(70))}, GENIS_ST), k.bitir({'kaval': (-20, .08, .7), 'saz': (-24, -.25, .55), 'bendir': (-25, 0, .5), 'nefes': (-30, 0, .7)}, GENIS_ST)
