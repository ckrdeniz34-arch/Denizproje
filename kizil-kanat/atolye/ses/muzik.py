"""Kızıl Kanat'ın müziği. Hepsi re'de, aynı ızgarada: ölçü 3.43 sn (70 vuruş; savaşta davullar 140 yürür).
Ana ezgi ("Kanat"): 3+3+2 -> re la sol | si♭ la fa | sol fa mi♭ | re. Başlıkta duduk söyler, uçuşta kornolar, savaşta kalın yaylıların koşusu aynı notalardır.
python yap_muzik.py <parça> ...   parçalar: baslik sakin savas patron zafer huzun"""
import sys, time
from calgi import *
import sentez as SZ
O = 3.43; V = O / 4
KIT['tuba'] = [q for q in KIT['tuba'] if q[0] not in (50, 62)]  # iki kayıt bir oktav yanlış adlandırılmış
def cumle(s, b0=0, g=.8):  # "D4:1.5 A4:1.5b@.9 r:1 | ..." -> [(sn, süre, nota, güç, bayrak)]; süre vuruş cinsinden, | yalnız göz için (ölçü toplamı sınanır)
    t = b0 * O; L = []
    for olcu in s.split('|'):
        top_ = 0.
        for w in olcu.split():
            a, q = w.split(':'); v = g
            if '@' in q: q, v = q.split('@'); v = float(v) * g / .8
            d = q.rstrip('bsct'); fl = q[len(d):]; d = float(d); top_ += d
            if a != 'r': L.append((t, d * V, a, v, fl))
            t += d * V
        assert abs(top_ - round(top_ / 4) * 4) < 1e-6 and top_ > 0, (olcu, top_)
    return L
KANAT1 = 'D4:1.5 A4:1.5b G4:1b | Bb4:1.5b A4:1.5b F4:1b | G4:1.5b F4:1.5b Eb4:1b | D4:4b'
KANAT2 = 'D4:1.5 A4:1.5b C5:1b | D5:1.5b C5:1.5b A4:1b | Bb4:1.5b A4:1.5b G4:1b | A4:4b'
KANAT3 = 'F4:1.5 C5:1.5b A4:1b | D5:1.5b C5:1.5b Bb4:1b | A4:1.5b Bb4:1.5b G4:1b | F4:2b E4:2b'
KANAT4 = 'D4:1.5 A4:1.5b G4:1b | Bb4:1.5b A4:1.5b F#4:1b | G4:1.5b F#4:1.5b Eb4:1b | D4:4b'
def tasi(L, yarim): return [(t, d, midi(n) + yarim, v, f) for t, d, n, v, f in L]
AK = {'Dm': ('D2', 'A2 D3', 'F3 A3 D4', 'D4 F4 A4'), 'Bb': ('Bb1', 'F2 Bb2', 'D3 F3 Bb3', 'D4 F4 Bb4'), 'Eb': ('Eb2', 'Bb2 Eb3', 'G3 Bb3 Eb4', 'Eb4 G4 Bb4'), 'EbD': ('D2', 'Bb2 Eb3', 'G3 Bb3 Eb4', 'Eb4 G4 Bb4'), 'D5': ('D2', 'A2 D3', 'A3 D4', 'D4 A4'), 'F': ('F2', 'C3 F3', 'A3 C4 F4', 'F4 A4 C5'), 'Gm': ('G1', 'D3 G3', 'G3 Bb3 D4', 'G4 Bb4 D5'), 'A': ('A1', 'E2 A2', 'A3 C#4 E4', 'E4 A4 C#5'), 'A4': ('A1', 'E2 A2', 'A3 D4 E4', 'E4 A4 D5'), 'C': ('C2', 'G2 C3', 'G3 C4 E4', 'E4 G4 C5'), 'D': ('D2', 'A2 D3', 'F#3 A3 D4', 'D4 F#4 A4'), 'D7': ('D2', 'A2 D3', 'F#3 A3 C4', 'D4 F#4 A4'), 'Dm9': ('D2', 'A2 D3', 'E3 F3 A3', 'D4 E4 A4'), 'G': ('G1', 'D3 G3', 'G3 B3 D4', 'G4 B4 D5')}
class Parca(Iz):
    def __init__(s, olcu): super().__init__(olcu * O); s.olcu = olcu
    # ---- topluluklar ----
    def ped(s, iz, akorlar, kat, ad, b0=0, vel=.6, ac=.5, kap=.8, g=1., pan=0., sik_=0):  # uzun akorlar: [(akor, ölçü)], kat: AK'nın hangi katı
        t = b0 * O
        for a, d in akorlar:
            for k, nt in enumerate(AK[a][kat].split()): s.koy(iz, cal(ad, nt, d * O + .12, vel * r_(.95, 1.05), ac=ac, kap=kap, cent=r_(-4, 4), pan=pan + r_(-.12, .12)), t - .06 + r_(-.02, .02), g)
            t += d * O
    def ezgi(s, iz, ad, L, g=1., kisi=1, ac=.03, kap=.22, pan=0., yay=.12, onde=.05, ust=None, vk=1.):  # kayıtlı çalgıyla bağlı ezgi; kisi: kaç çalan
        for k in range(kisi):
            for i, (t, d, nt, v, fl) in enumerate(L):
                bag_ = 'b' in fl; son = i + 1 < len(L) and 'b' in L[i + 1][4]; s.koy(iz, cal(ad, nt, d + (.07 if son else -.04), min(1, v * vk * r_(.95, 1.05)), ac=.07 if bag_ else ac, bas=.05 if bag_ else 0, kap=.12 if son else kap, kayik=k % 2, cent=(0, -6, 5, 8)[k % 4] + r_(-2, 2), pan=pan + (k - (kisi - 1) / 2) * yay), t - onde + r_(-.012, .012) * (k > 0), g / kisi ** .6)
                if ust: s.koy(iz, cal(ust, midi(nt) + 12, d + (.07 if son else -.04), v * .8, ac=.08 if bag_ else ac, kap=.15, cent=r_(-3, 3), pan=pan - .1), t - onde, g * .55)
    def kos(s, iz, ad, b0, satirlar, adim=16, sure=.17, vel=(.98, .52), g=1., pan=0., okt=0, kap=.06, bas=0., ac=0.):  # kısa yay koşusu: her satır bir ölçü; büyük harfli nota vurgulu: "D3! D3 . A3! ..."
        for b, st in enumerate(satirlar):
            w = st.split(); assert len(w) in (adim, adim // 2), (st, len(w)); w = w * (adim // len(w))
            for i, n in enumerate(w):
                if n == '.': continue
                v = vel[0] if '!' in n else vel[1]; s.koy(iz, cal(ad, midi(n.rstrip('!')) + okt, sure, v * r_(.92, 1.06), kap=kap, bas=bas, ac=ac, kayik=i % 2, cent=r_(-5, 5), pan=pan), (b0 + b) * O + i * O / adim + r_(-.006, .008), g)
    def arp(s, iz, akorlar, b0=0, kalip=(0, 2, 3, 4, 3, 2, 3, 2), vel=.6, g=1., pan=.25, ad='arp', vur=(1., .62, .7, .92, .62, .7, .85, .66)):
        for b, a in enumerate(akorlar):
            N = AK[a][1].split() + AK[a][2].split() + AK[a][3].split(); N = sorted(set(midi(q) for q in N)); m = len(kalip)
            for i, k in enumerate(kalip): s.koy(iz, cal(ad, N[min(k, len(N) - 1)], .9, vel * vur[i % len(vur)] * r_(.92, 1.06), kap=.7, pan=pan + (N[min(k, len(N) - 1)] - 60) * .008), (b0 + b) * O + i * O / m + r_(-.008, .010), g)
    def ritim(s, iz, f, b0, satirlar, harf, g=1., sal=.005):  # harf: {'D': (sözcük, güç)}
        for b, st in enumerate(satirlar):
            st = st.replace(' ', ''); m = len(st)
            for i, c in enumerate(st):
                if c != '.': a, v = harf[c]; s.koy(iz, f(a, v * r_(.90, 1.05)), (b0 + b) * O + i * O / m + r_(-sal, sal), g)
    def koro_(s, iz, akorlar, b0=0, kat=(1, 2), ses='a', vel=.7, ac=.4, kap=.9, g=1., kadin=False, kisi=4):
        t = b0 * O
        for a, d in akorlar: s.koy(iz, koro(' '.join(AK[a][k] for k in kat).split(), d * O, vel, ses, ac, kap, kisi, kadin), t - .06, g); t += d * O
    def duduk_(s, iz, L, g=1., **o): b = L[0][0]; so = max(t + d for t, d, *_ in L); s.koy(iz, duduk([(t - b, d, n, v, f) for t, d, n, v, f in L], so - b + .35, **o), b, g)
    # ---- karışım ---- ayar: {iz: (gürlük LUFS, yankı, süzgeç)}
    def bitir(s, ayar, hedef=-16., oda_=None, tavan=-1.2, sik_=.30):  # dört grup ayrı saklanır (ezgi, eşlik, koro, vurmalı): denge sonradan ucuza değişir
        G_ = {}
        for iz, x in s.b.items():
            l, w = ayar[iz][:2]; f = ayar[iz][2] if len(ayar[iz]) > 2 else None
            if f: x = np.stack([f(np.tile(c, 2))[s.n:] for c in x])
            x = x * db(l - lufs(x)); g = next((k for k, v in GRUP.items() if iz.rstrip('2_gku') in v or iz in v), 'eslik'); K_, Y_ = G_.setdefault(g, [np.zeros((2, s.n)), np.zeros((2, s.n))]); K_ += x; Y_ += x * w
        s.grup = {g: (k + evris_don(y, SALON if oda_ is None else oda_)).astype('f4') for g, (k, y) in G_.items()}; s.son = (hedef, tavan, sik_); return usta(karistir(s.grup), hedef, tavan, sik_)
GRUP = {'ezgi': ('duduk', 'korno', 'ezgi', 'trombon_ez', 'trompet', 'riff', 'kara', 'flut'), 'koro': ('koro', 'koro_u', 'koro_k', 'koro_g'), 'vurma': ('davul', 'davul2', 'bendir', 'tom', 'trampet', 'timpani', 'crash', 'zil', 'cam')}
def karistir(G_, **pay): return sum(x.astype(float) * db(pay.get(g, 0)) for g, x in G_.items())
def usta(x, hedef, tavan=-1.2, oran=.30, tiz=2.5, hava=1.5, uret=.10):  # son dokunuş (döngüyü bozmadan): alt kesme, parlaklık, hafif bant sıkıştırma, tepe sınırlama
    N = x.shape[1]; q = np.tile(x, 3); O_ = []
    for c in q:
        c = raf(raf(raf(yg(c, 36, 2), 90, -1.5, .7), 260, -2., .7), 2300, tiz, .7, 'ust'); c = raf(c, 6500, hava, .7, 'ust'); h = yg(c, 2000, 2); e = izle(h, .001, .02) + 1e-5; c = c + uret * yg(np.tanh(h / e * 1.4) * e, 4200, 2); O_.append(c)  # tizleri üret: örneklerin üstü sönük
    q = np.stack(O_); q *= db(hedef - lufs(q[:, N:2 * N])); e = izle(np.max(np.abs(np.stack([yg(c, 90, 1) for c in q])), 0), .015, .25); q *= np.minimum(1, (db(-14) / np.maximum(e, 1e-6)) ** oran)
    from scipy.ndimage import maximum_filter1d
    for _ in range(3):
        q *= db(hedef - lufs(q[:, N:2 * N])); w = ns(.004); p = maximum_filter1d(np.max(np.abs(q), 0), 2 * w + 1); g = np.minimum(1, db(tavan) / np.maximum(p, 1e-9)); r = izle(1 - g, .0012, .10); h = np.hanning(2 * w + 1); r = np.maximum(r, sg.fftconvolve(np.pad(1 - g, w, 'edge'), h / h.sum(), 'valid')); q *= 1 - np.clip(r, 0, .95)
    return q[:, N:2 * N]
SALON = salon(2.4, 3.3); GENIS = salon(3.6, 4.4, on=.035, tiz=.28, seed=41)
yg_ = lambda f: (lambda x: yg(x, f, 2)); par = lambda f, g: (lambda x: raf(x, f, g, .7, 'ust'))
def pirinc_(x): m = 3.2 * np.std(x) + 1e-9; return raf(np.tanh(x / m * 1.7) * m, 1700, 4.5, .7, 'ust')  # üflemeli kabarınca pürüzlenir
vur_ = lambda x: raf(raf(x, 100, -3, .7, 'alt'), 2600, 4.5, .7, 'ust')
BD = {'D': ('D', .95), 'd': ('D', .55), 'T': ('t', .85), 't': ('t', .48), 'k': ('k', .40), 'S': ('s', .8)}
_b = onbellek(7)(lambda a: bendir(a, 1., -.18)); _d = onbellek(7)(lambda a: davul(1., a)); _t = onbellek(3)(lambda a, h: tom(.9 if h else .45, a, dict(lo=-.35, mid=.05, hi=.4)[a]) / (.9 if h else .45)); vur_b = lambda a, v: _b(a) * v; vur_d = lambda a, v: _d(a) * v; vur_t = lambda a, v: _t(a, v > .5) * v; koro_v = onbellek(3)(lambda nt, *a, **o: koro(nt.split(), *a, **o)); TM = {'L': ('lo', .95), 'l': ('lo', .5), 'M': ('mid', .9), 'm': ('mid', .48), 'H': ('hi', .85), 'h': ('hi', .45)}; DV = {'D': (1., .98), 'd': (1., .55), 'E': (1.189, .9), 'e': (1.189, .5)}
timp = lambda nt, v: cal('timpani', nt, 1.6, v, kap=.8, pan=.12); tr = lambda a, v: trampet(v, a, .1); TR = {'S': (False, .8), 's': (False, .4)}
def titrek(k, iz, ad, L, b0=0, hiz=11.5, vel=.6, g=1., pan=0., bic=None):  # yaylı titremesi: uzun nota hızla kısılıp açılır. L: [(nota, ölçü)]
    t = b0 * O
    for nt, d in L:
        for q in nt.split(): x = cal(ad, q, d * O + .1, vel, ac=.12, kap=.25, pan=pan + r_(-.1, .1)); n = x.shape[1]; f = hiz * (1 + .06 * yavas(n, 3)); x = x * (1 - .72 * (.5 + .5 * np.cos(2 * np.pi * np.cumsum(f) / SR)) ** 1.5); k.koy(iz, x * (bic(np.arange(n) / SR / (d * O)) if bic else 1), t, g)
        t += d * O
# ------------------------------------------------------------------ SAKİN: altın gölün üstünde uçuş, 32 ölçü
def sakin():
    tohum(2001); k = Parca(32); A = 'Dm Bb Eb D5 Dm F Gm A4'.split(); B = 'Dm Bb Eb D5 Dm F Gm A'.split(); C = 'F Bb Gm A Dm Bb EbD D'.split(); D = 'Dm Bb Gm D5 Bb C Dm9 A4'.split(); HEP = A + B + C + D; tek = lambda L: [(a, 1) for a in L]
    k.arp('arp', HEP, 0, (0, 2, 4, 5, 4, 2, 4, 3), .62); k.arp('arp', B + C, 8, (6, 7, 6, 5, 6, 7, 5, 6), .34, .8, -.3)
    k.ped('pes', tek(HEP), 0, 'kontrbas', vel=.6, ac=.25, kap=.6); k.ped('yatak', tek(HEP), 1, 'cello', vel=.45, ac=.6, pan=.2); k.ped('yatak', tek(HEP), 2, 'viyola', vel=.45, ac=.7, pan=-.05, g=.8); k.ped('keman', tek(A), 3, 'keman', vel=.4, ac=.9, pan=-.3, g=.5); k.ped('keman', tek(B), 3, 'keman', 8, vel=.45, ac=.7, pan=-.3, g=.8); k.ped('keman', tek(D), 3, 'keman', 24, vel=.4, ac=.9, pan=-.3, g=.5)
    for b, a in enumerate(HEP):  # parmakla kalın yaylılar: 3+3+2
        for q, v in ((0, .9), (1.5, .6), (3, .7)): n = AK[a][0] if q != 1.5 else AK[a][1].split()[0]; k.koy('parmak', cal('cello_parmak', midi(n) + (12 if midi(n) < 36 else 0), .5, v * r_(.93, 1.05), kap=.4, pan=.2), b * O + q * V + r_(-.005, .008))
    k.duduk_('duduk', cumle('r:1 D4:.5@.7 Eb4:.5b F#4:1b G4:1b | A4:3b@.85 r:1 | r:.5 A4:.5c Bb4:.5b A4:.5b G4:1b F4:1b | A4:1.5b G4:.5b F4:2b | G4:1 Bb4:1b A4:1b G4:1b | A4:3.4b r:.6', 2, .8))
    T1, T2, T3, T4 = (cumle(s, b, g) for s, b, g in ((KANAT1, 8, .72), (KANAT2, 12, .82), (KANAT3, 16, .92), (KANAT4, 20, .95)))
    k.ezgi('korno', 'korno', tasi(T1 + T2, -12), kisi=3, pan=-.25); k.ezgi('cello', 'cello', tasi(T1 + T2, -12), vk=.9, pan=.25, ac=.06)
    k.ezgi('ezgi', 'keman', tasi(T3 + T4, 12), pan=-.3, ac=.06, onde=.09, vk=1.05); k.ezgi('ezgi', 'viyola', T3 + T4, g=.8, pan=.0, ac=.06, onde=.08); k.ezgi('korno', 'korno', cumle('A3:2 C4:2b | D4:2b F4:2b | D4:2b Bb3:2b | A3:2b C#4:2b | A3:2 F4:2b | D4:2b C4:2b | Bb3:2b G3:2b | A3:4b', 16, .75), kisi=2, pan=-.2)
    k.koro_('koro', [(a, 1) for a in C], 16, (2,), 'a', .62, .5, 1.0); k.koro_('koro', [('Dm', 2), ('Eb', 1), ('D5', 1)], 8, (1,), 'u', .5, .8, 1.2, g=.7); k.ped('trombon', tek(C), 1, 'trombon', 16, vel=.45, ac=.25, kap=.5)
    k.duduk_('duduk', cumle('r:4 | r:1 D5:.5c C5:.5b Bb4:1b A4:1b | Bb4:1.5b A4:.5b G4:1b F#4:.5b Eb4:.5b | D4:3b@.7 r:1 | r:2 F4:.5 G4:.5b A4:1b | C5:1.5b Bb4:.5b A4:1b G4:1b | A4:2b E4:1b F4:1b | E4:3.4b@.7 r:.6', 24, .78)); k.ezgi('flut', 'flut', cumle('r:4 | D6:1.5@.5 C6:.5b Bb5:2b | r:4 | r:2 A5:.5 D6:1.5b | r:4 | r:2 E6:1 C6:1b | r:4 | r:4', 24, .5), pan=.4)
    k.ritim('bendir', vur_b, 0, ['D...k.t...k.t.k.', 'd...k.t...k.t...'] * 4 + ['D..kk.T..k.kT.k.', 'd..kk.t..k.kT.kk'] * 4 + ['D.kkT.kD.kkT.kTk', 'd.kkT.kd.kkT.kTT'] * 4 + ['D...k.t...k.t.k.', 'd...k.t...k.t...'] * 4, BD)
    k.ritim('davul', vur_d, 8, ['D.....d.....D...', '................'] * 2 + ['D.....d.....D...', 'd...........d...'] * 2 + ['D.....D.....D.d.', 'D.....d.....D...'] * 3 + ['D.....D.....D.d.', 'D.....D...D.D.DD'], DV); k.ritim('zil', lambda a, v: cal('cam', a, 1.4, v, pan=.5), 16, ['C...............', '................', 'D...............', '................'] * 2, {'C': ('A6', .4), 'D': ('D7', .35)})
    for b in (15, 31): x = cal('timpani_uzun', 'A2', O * .95, .7, ac=2.2, kap=.3); k.koy('timpani', x * np.linspace(.2, 1.1, x.shape[1]), b * O)
    for b, v in ((16, .8), (20, .5)): k.koy('crash', zil(v, 'crash'), b * O); k.koy('timpani', timp('D3', .9), b * O)
    x = zil(.6, 'swell'); k.koy('crash', x, 16 * O - 3.3)
    return k.bitir({'arp': (-25, .45), 'pes': (-27, .25, yg_(36)), 'yatak': (-26.5, .5, yg_(80)), 'keman': (-28, .6, yg_(180)), 'parmak': (-25.5, .3), 'duduk': (-21.5, .62), 'korno': (-21, .58, pirinc_), 'cello': (-25, .45), 'ezgi': (-20.5, .55, yg_(150)), 'koro': (-26, .8, yg_(120)), 'trombon': (-27, .55, pirinc_), 'flut': (-29, .8), 'bendir': (-24.5, .35, vur_), 'davul': (-25, .4, vur_), 'zil': (-36, .7), 'timpani': (-27, .5), 'crash': (-30, .5)}, -18.5), k
# ------------------------------------------------------------------ SAVAŞ: 32 ölçü (davulda 64)
KOS = {'1': 'D2! D2 D2 A2! D2 D2 G2! D2', '2': 'Bb2! D2 D2 A2! D2 D2 F2! D2', '3': 'G2! D2 D2 F2! D2 D2 Eb2! D2', '4': 'D2! D2 D2 D2! D2 D2 C2! Eb2', '5': 'D2! D2 D2 A2! D2 D2 C3! D2', '6': 'D3! F2 F2 C3! F2 F2 A2! F2', '7': 'Bb2! G2 G2 A2! G2 G2 G2! D2', '8': 'A2! A2 A2 A2! A2 A2 E2! A2', '9': 'F2! F2 F2 C3! F2 F2 A2! F2', 'a': 'D3! Bb2 Bb2 C3! Bb2 Bb2 Bb2! F2', 'b': 'A2! G2 G2 Bb2! G2 G2 G2! G2', 'c': 'F2! A2 A2 F2! E2 A2 E2! A2', 'd': 'Bb2! D2 D2 A2! D2 D2 F#2! D2', 'e': 'G2! D2 D2 F#2! D2 D2 Eb2! D2', 'f': 'D2! D2 Eb2 D2! D2 C2 D2! D2'}
def savas():
    tohum(3001); k = Parca(32); tek = lambda s: [(a, 1) for a in s.split()]; K_ = lambda s: [KOS[c] for c in s]
    S_ = '1f34' + '1234' + '5678' + 'ffff' + '9abc' + '1de4' + '1234' + '5f34'
    k.kos('kosu', 'cello_kisa', 0, K_(S_), g=1., pan=.22); k.kos('kosu', 'cello_kisa', 0, K_(S_), g=.55, pan=-.1, okt=12); k.kos('kos_bas', 'kontrbas', 0, K_(S_), sure=.14, vel=(.95, .6), g=1., okt=0, kap=.08, bas=.02)
    orta = lambda s: [' '.join(w if '!' in w else '.' for w in KOS[c].split()) for c in s]; k.kos('vurgu', 'viyola', 4, orta(S_[4:12]), sure=.30, vel=(.9, .5), okt=24, kap=.12, pan=-.05); k.kos('vurgu', 'keman', 16, orta(S_[16:24]), sure=.30, vel=(.95, .5), okt=24, kap=.12, pan=-.3)
    T = cumle(KANAT1, 4, .92) + cumle(KANAT2, 8, .95); k.ezgi('korno', 'korno', tasi(T, -12), kisi=4, pan=-.2, ac=.015); k.ezgi('trombon_ez', 'trombon', tasi(T, -24), kisi=2, pan=.25, ac=.015, vk=.9)
    T = cumle(KANAT3, 16, .97) + cumle(KANAT4, 20, 1.); k.ezgi('ezgi', 'keman', tasi(T, 12), pan=-.3, ac=.03, onde=.08); k.ezgi('ezgi', 'viyola', T, g=.9, pan=.05, ac=.03, onde=.07); k.ezgi('korno', 'korno', tasi(T, -12), kisi=4, pan=-.2, ac=.015); k.ezgi('trompet', 'trompet', T, g=.8, pan=.3, ac=.012, kap=.15)
    k.koro_('koro', tek('Dm Bb EbD D5'), 4, (1, 2), 'a', .75, .15, .6); k.koro_('koro', tek('F Bb Gm A Dm D7 EbD D'), 16, (1, 2), 'a', .95, .10, .6, kisi=5); k.koro_('koro_k', tek('F Bb Gm A Dm D7 EbD D'), 16, (3,), 'a', .9, .12, .7, kadin=True)
    # orta bölüm: koro vuruşları ile davulların atışması, sonra hicaz riff
    for b in range(12, 16):
        for q, a in ((0, 'D5'), (1.5, 'D5'), (2.5, 'EbD'), (3.25, 'D5')): k.koy('koro', koro_v(' '.join(AK[a][1:3]), .24, 1., 'a', .02, .35, 5, vurgu_=.6), b * O + q * V, 1.5)
    RF = 'D3:.5 Eb3:.5 F#3:.75 G3:.25 F#3:.5 Eb3:.5 D3:1 | A3:.5 G3:.5 F#3:.75 Eb3:.25 F#3:.5 G3:.5 D3:1'; R_ = cumle(' | '.join([RF] * 4), 24, .95); k.ezgi('riff', 'trombon', tasi(R_, 0), kisi=2, ac=.008, kap=.10, onde=.02); k.ezgi('riff', 'tuba', tasi(R_, -12), g=.8, ac=.008, kap=.10, onde=.02); k.ezgi('korno', 'korno', tasi(cumle(' | '.join([RF] * 2), 28, .95), 12), kisi=3, pan=-.2, ac=.01, onde=.03)
    # pirinç darbeleri: 3+3+2
    for b, a in list(zip(range(4, 12), 'Dm Bb EbD D5 Dm F Gm A'.split())) + list(zip(range(16, 24), 'F Bb Gm A Dm D7 EbD D'.split())) + [(0, 'D5'), (2, 'EbD')]:
        for q, v in ((0, 1.), (1.5, .8), (3, .85)):
            for nt in AK[a][1].split(): k.koy('pirinc', cal('trombon', nt, .26 if q else .5, v, ac=.006, kap=.12, pan=.25, cent=r_(-5, 5)), b * O + q * V)
            k.koy('pirinc', cal('tuba', AK[a][0], .3 if q else .55, v, ac=.006, kap=.12, pan=.1), b * O + q * V, .9)
    a_ = 'D.....D.....D...D.....D...D.....'; b_ = 'D.....D.....D...D.....D...D.D.Dd'; c_ = 'D...d...D...d...D...d...D.d.D.d.'; f_ = 'D..D..D.D..D..D.D..D..D.DdDdDDDD'
    k.ritim('davul', vur_d, 0, [a_, a_, a_, b_] + [a_, a_, a_, b_] * 2 + [c_, c_, c_, f_] + [a_, b_, a_, b_] * 2 + [a_, a_, a_, b_] + [a_, b_, b_, f_], DV)
    p = 'l.m.L.m.l.m.L.mhl.m.L.m.l.m.LmHh'; q_ = 'L.mhL.mhL.mhL.mhL.mhL.mhLmHhLmHh'; k.ritim('tom', vur_t, 0, ['................L.......M...H...', p, p, p] + [p] * 8 + [q_, q_, q_, 'LmHhLmHhLmHhLmHhLLMMHHLLMMHHLLLL'] + [p, p, p, q_] * 2 + [p] * 6 + [q_, 'LmHhLmHhLmHhLmHhLLMMHHLLMMHHLLLL'], TM)
    g_ = 'D.k.T.k.d.k.T.kkD.k.T.k.d.kkT.kk'; k.ritim('bendir', vur_b, 0, [g_] * 32, BD); s_ = '........S.......s.......S...s.s.'; k.ritim('trampet', tr, 0, ['................................'] * 4 + [s_] * 8 + ['S...s.s.S...s.s.S...s.s.S.s.S.ss'] * 4 + [s_] * 8 + [s_] * 6 + ['S...s.s.S...s.s.S...s.s.S.s.S.ss', 'S.s.S.s.S.s.S.s.SsSsSsSsSsSsSsSs'], TR)
    for b, v in ((0, .9), (4, .7), (8, .6), (12, .8), (16, 1.), (20, .7), (24, .9), (28, .7)): k.koy('crash', zil(v, 'crash1' if b % 8 == 0 else 'crash2'), b * O); k.koy('timpani', timp('D3', 1.), b * O)
    for b in range(4, 24):
        if 12 <= b < 16: continue
        for q, nt in ((0, 'D3'), (3, 'A2'), (3.5, 'D3')): k.koy('timpani', timp(nt, .7), b * O + q * V)
    for b in (15, 31): k.koy('crash', zil(.7, 'swell'), (b + 1) * O - 3.3)
    titrek(k, 'titrek', 'keman', [('D5 A4', 1), ('Eb5 Bb4', 1), ('D5 A4', 1), ('C#5 G4', 1)], 0, vel=.6, pan=-.3); titrek(k, 'titrek', 'keman', [('D5 A4', 1), ('Eb5 Bb4', 1), ('F#5 C5', 1), ('D5 A4', 1), ('D5 F#5', 1), ('Eb5 G5', 1), ('F#5 A5', 1), ('A5 C#5', 1)], 24, vel=.7, pan=-.3); titrek(k, 'titrek', 'viyola', [('F#4 A4', 1), ('G4 Bb4', 1), ('A4 C5', 1), ('F#4 A4', 1)] * 2, 24, vel=.65, pan=.15)
    for b in range(24, 32):
        for q, a in ((0, 'D'), (1.5, 'EbD'), (3, 'D')): k.koy('koro', koro_v(' '.join(AK[a][1:3]), .30, .95, 'a', .02, .35, 4, vurgu_=.6), b * O + q * V, 1.1)
    for b in list(range(0, 4)) + list(range(24, 32)): k.kos('vurgu', 'viyola', b, orta(S_[b]), sure=.26, vel=(.9, .5), okt=24, kap=.12, pan=-.05)
    return k.bitir({'kosu': (-20.5, .25, par(1900, 6)), 'kos_bas': (-26, .15, yg_(45)), 'vurgu': (-24, .4, par(2400, 3)), 'titrek': (-27, .5, yg_(250)), 'korno': (-19.5, .42, pirinc_), 'trombon_ez': (-22.5, .38, pirinc_), 'ezgi': (-19.5, .42, yg_(160)), 'trompet': (-24, .45, pirinc_), 'koro': (-21, .6, yg_(120)), 'koro_k': (-24.5, .7, yg_(220)), 'riff': (-19, .33, pirinc_), 'pirinc': (-22, .38, pirinc_), 'davul': (-20.5, .30, vur_), 'tom': (-24, .32, vur_), 'bendir': (-24, .28, vur_), 'trampet': (-25.5, .42), 'timpani': (-25, .4), 'crash': (-26, .4)}, -15.), k
PARCA = dict(sakin=sakin, savas=savas)
