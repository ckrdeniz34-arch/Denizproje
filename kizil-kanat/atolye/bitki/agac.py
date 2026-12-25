"""Ağaç biçimleri: gövde + kalın dallar + katlanmış dal kartları. Bütün türlerin köşe düzeni aynıdır, oyunda hepsi tek çizimde çıkar (köşeler dokudan okunur).
Ağaç uzayı: Y yukarı, metre, dip (0,0,0). Çıkan: veri/bitki_model.kkv ve scratch/agac.npz
YAKIN: gövde 7x7 köşe + 12 dal (4x3 köşe) + 60 kol kartı (3x3 köşe) + 170 dolgu kartı (3x2 köşe) = 1753 köşe, 1376 üçgen.  ORTA: gövde 4x4 + 68 kart (3x2 köşe) = 424 köşe, 290 üçgen
ÇALI: 9 kart (3x2 köşe) = 54 köşe, 36 üçgen"""
import sys, json; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from ortak import *; from dal import YER, KABUK, AW, AH
EN = json.load(open(KARALAMA + 'en.json')); GS, GH, DS, DH, DN, KN, FN = 7, 7, 4, 3, 12, 60, 170; OS, OH, ON = 4, 4, 68; CN = 9
YK = GS * GH + DN * DS * DH + KN * 9 + FN * 6; OK_ = OS * OH + ON * 6; CK = CN * 6
TUR = ['goknar', 'duglas', 'ladin', 'cam', 'melez', 'hus', 'mese', 'kuru', 'kuru2']; CALI = ['bodur', 'sogut', 'ardic', 'ot', 'kamis']
def rot(v, eks, a): eks = brm(eks); c, s = math.cos(a), math.sin(a); v = np.asarray(v, 'f8'); return v * c + np.cross(eks, v) * s + eks * np.dot(eks, v) * (1 - c)
class Agac:
    """köşe alanları: p (yer), n (ışık yönü), t (doku u yönü), b (doku v yönü), uv, ao, ic (0 gövde - 1 dış kabuk), esn (rüzgâr), faz, uc (yanma: 0 dip - 1 uç), tur (0 gövde/dal, 1 kart)"""
    def __init__(s, ad, tohum, H, tac0, R, us, kabuk, yk=YK): s.ad, s.r, s.H, s.y0, s.R, s.us, s.kabuk = ad, np.random.default_rng(tohum), H, tac0, R, us, kabuk; s.kart = []; s.dal = []; s.kart1 = []; s.eg = lambda y: np.zeros(3)
    def Ry(s, y):
        t = np.clip((np.asarray(y, 'f8') - s.y0) / (s.H - s.y0), 0, 1); return s.R * (1 - t) ** s.us if s.us > 0 else s.R * np.sqrt(np.maximum(1 - (2 * t - 1) ** 2, 0)) ** (-s.us)
    def govde(s, r0, r1, sap=.25, kok=1.7, ust=None):
        f1, f2 = s.r.uniform(0, 6.28, 2); H = s.H if ust is None else ust; s.gr = lambda y: (r0 + (r1 - r0) * np.clip(y / H, 0, 1) ** .85) * (1 + (kok - 1) * math.exp(-max(y, 0) / (r0 * 2.2))); s.gu = H
        s.eg = lambda y: np.array([sap * (math.sin(y / H * 2.6 + f1) - math.sin(f1)) * min(y / H * 1.6, 1), max(y, -1.2), sap * (math.sin(y / H * 2.1 + f2) - math.sin(f2)) * min(y / H * 1.6, 1)]) if y > 0 else np.array([0, y, 0.])
    def yer(s, y): return s.eg(y)
    # kart: dip p, yatay yön az, ilk kalkış e0 ve uçta eklenen eğim de (radyan), boy L, en W, kat açısı k0 -> k1, hücre
    def koy(s, y, az, e0, de, L, hucre, k0=.35, k1=.35, W=None, yuv=0., esn=1., p=None, ice=0., don=0, v0=0., v1=1., ao=1., dik=None, lod=None, dol=False):
        x, yy, w, h, bl = YER[hucre]; W = W or EN[hucre] / bl * L; d = np.array([math.cos(az), 0, math.sin(az)]); s.kart.append(dict(p=np.array(p if p is not None else s.yer(y), 'f8'), d=d, e0=e0, de=de, L=L, W=W, h=hucre, k0=k0, k1=k1, yuv=yuv, esn=esn, faz=s.r.random(), ice=ice, don=don, v0=v0, v1=v1, ao=ao, dik=dik, lod=lod, dol=dol)); return s.kart[-1]
    def kose_kart(s, k, ts, yk=1., yw=1.):
        x, y, w, h, _ = YER[k['h']]; L = k['L'] * yk; up = np.array([0, 1., 0]); d = k['d']; q = k['p'].copy(); O = []; onc = 0.; yan0 = np.cross(up, d) if k['dik'] is None else np.asarray(k['dik'], 'f8')
        for t in ts:
            n = max(1, int(abs(t - onc) * 12)); 
            for j in range(n): tt = onc + (t - onc) * (j + .5) / n; e = k['e0'] + k['de'] * tt; q = q + (d * math.cos(e) + up * math.sin(e)) * L * (t - onc) / n
            onc = t; e = k['e0'] + k['de'] * t; T = d * math.cos(e) + up * math.sin(e); S = yan0; Nn = brm(np.cross(T, S)); Nn = Nn if Nn[1] >= 0 or k['dik'] is not None else -Nn; S, Nn = rot(S, T, k['yuv']), rot(Nn, T, k['yuv']); a = k['k0'] + (k['k1'] - k['k0']) * t; hw = k['W'] * yw / 2
            for sg in (-1, 0, 1): c, si = math.cos(a), math.sin(a); yn = brm(S * c * (sg or 1) - Nn * si) * (sg or 1) if sg else S; pt = q + (S * c * sg - Nn * si) * hw * abs(sg); ng = brm(Nn * c + S * si * sg); u = .5 + .5 * sg * .985; O.append((pt, ng, yn, T, ((x + (1 - u if k['don'] else u) * w) / AW, (y + (k['v0'] + (k['v1'] - k['v0']) * t) * (h - 3) + 1.5) / AH), t, sg))
        if k['don']: O = [(p, n, -yn, T, uv, t, sg) for p, n, yn, T, uv, t, sg in O]
        return O
    def dis_yon(s, p):
        """tacın dışına bakan yön: koni ya da küre"""
        c = s.yer(p[1]); o = np.array([p[0] - c[0], 0, p[2] - c[2]]); m = np.linalg.norm(o); R = max(float(s.Ry(p[1])), .3)
        if s.us > 0: return brm(o / max(m, 1e-3) * min(m / R * 1.4, 1) + np.array([0, .42, 0])), min(m / R, 1.)
        t = (p[1] - s.y0) / (s.H - s.y0) * 2 - 1; return brm(np.array([o[0] / s.R, t * .9, o[2] / s.R]) + 1e-4), min(math.hypot(m / s.R, t), 1.)
    def dizi(s, yak=True):
        n = YK if yak else OK_; F = dict(p=np.zeros((n, 3)), n=np.zeros((n, 3)), t=np.zeros((n, 3)), b=np.zeros((n, 3)), uv=np.zeros((n, 2)), ao=np.ones(n), ic=np.zeros(n), esn=np.zeros(n), faz=np.zeros(n), uc=np.zeros(n), tur=np.zeros(n)); kx = KABUK[s.kabuk]; i = 0
        gs, gh = (GS, GH) if yak else (OS, OH); ys = np.concatenate([[-1.3, 0.], s.gu * (np.linspace(0, 1, gh - 1)[1:] ** 1.25)]) if yak else np.array([-1.3, .15, s.gu * .45, s.gu]); 
        if s.gu < 14 and yak: ys[2] = min(ys[2], 1.0)
        for y in ys:
            c = s.yer(y); r = s.gr(y)
            for j in range(gs): a = j / (gs - 1) * 2 * math.pi; o = np.array([math.cos(a), 0, math.sin(a)]); F['p'][i] = c + o * r * (1.12 if not yak else 1); F['n'][i] = o; F['t'][i] = [-math.sin(a), 0, math.cos(a)]; F['b'][i] = [0, 1, 0]; F['uv'][i] = [(kx + 1.5 + j / (gs - 1) * 93) / AW, (.002 + .994 * np.clip(y / max(s.gu, 14.), 0, 1))]; F['ao'][i] = .55 if y > s.y0 and s.kabuk != 'k_kuru' else 1; F['uc'][i] = 0; i += 1
        if yak:
            for k in range(DN):
                Q, r = s.dal[k] if k < len(s.dal) else (np.tile(s.yer(s.gu * .5), (3, 1)), (0, 0, 0)); T_ = brm(np.gradient(Q, axis=0) + 1e-9)
                for m in range(DH):
                    t = T_[m]; a0 = brm(np.cross(t, (.1, .95, .2)) + 1e-9); b0 = np.cross(t, a0)
                    for j in range(DS): a = j / (DS - 1) * 2 * math.pi; o = a0 * math.cos(a) + b0 * math.sin(a); F['p'][i] = Q[m] + o * r[m]; F['n'][i] = o; F['t'][i] = b0 * math.cos(a) - a0 * math.sin(a); F['b'][i] = t; F['uv'][i] = [(kx + 1.5 + (j / (DS - 1) * .4 + (k * .37) % .6) * 93) / AW, (.45 + .12 * m + (k * .13) % .3)]; F['ao'][i] = .6 if s.kabuk != 'k_kuru' else 1; F['ic'][i] = .3 * m / 2; F['esn'][i] = .22 * m / 2; F['faz'][i] = (k * .618) % 1; i += 1
        if yak: kol = [k for k in s.kart if not k['dol']]; dol = [k for k in s.kart if k['dol']]; dol += kol[KN:]; kol = kol[:KN]; assert len(dol) <= FN, (s.ad, len(kol), len(dol)); K = [(k, (0, .5, 1)) for k in kol] + [(None, (0, .5, 1))] * (KN - len(kol)) + [(k, (0, 1)) for k in dol] + [(None, (0, 1))] * (FN - len(dol))
        else: assert len(s.kart1) <= ON; K = [(k, (0, 1)) for k in s.kart1] + [(None, (0, 1))] * (ON - len(s.kart1))
        for q, ts in K:
            if q is None: i += 3 * len(ts); continue
            for p, ng, yn, T, uv, t, sg in s.kose_kart(q, ts):
                dy, ic = s.dis_yon(p); F['p'][i] = p; F['n'][i] = brm(ng * .55 + dy * .75); F['t'][i] = yn; F['b'][i] = T; F['uv'][i] = uv; F['ic'][i] = max(ic, q['ice']); F['ao'][i] = q['ao'] * (.42 + .58 * max(ic, q['ice']) ** .8); F['esn'][i] = t * q['esn'] * min(q['L'] / 2.6, 1.3) + abs(sg) * .12; F['faz'][i] = q['faz']; F['uc'][i] = np.clip(.15 + .85 * max(t, ic * .8), 0, 1); F['tur'][i] = 1; i += 1
        F['ao'] = np.clip(F['ao'], 0, 1); return F
    def orta(s, f=1.5):
        """uzaktaki sürüm: kartların bir kısmı kalır, f kadar genişler (f: kaplanan alan yakın sürümle eşitlenene kadar aranır, bkz. ana bölüm)"""
        K = s.kart; zor = [k for k in K if k['lod'] == 1]; kol = [k for k in K if k['lod'] != 1 and not k['dol']]; dol = [k for k in K if k['lod'] != 1 and k['dol']]; m = ON - len(zor); a = min(len(kol), m if not dol else int(m * .42)); b = min(len(dol), m - a); al = lambda L, n: [dict(L[i]) for i in np.linspace(0, len(L) - 1, n).round().astype(int)] if n else []; L = al(kol, a) + al(dol, b)
        for k in L: k['W'] *= f; k['L'] *= min(1 + (f - 1) * (.55 if s.us < 0 and s.kabuk != 'k_cam' else .22), 1.45)
        s.kart1 = zor + L
def tac_dik(A, hucre, boy, k=2):  # tepe sürgünü: dik duran çapraz kartlar
    for j in range(k): a = A.r.uniform(0, 3) + j * math.pi / k; A.koy(0, a, math.pi / 2 - .02, 0, boy, hucre, k0=0, k1=0, W=boy * .42, p=A.yer(A.H - boy * .93), dik=(-math.sin(a), 0, math.cos(a)), ice=.8, esn=.5, lod=1)
def goknar(ad='goknar', tohum=3, H=26., R=2.0, y0=.7, us=.84, hucre=('gok1', 'gok2'), e_alt=-.50, e_ust=.50, de=.34, kat=(.35, .55), duz=.18, r0=.23, en=.74, sark=.62, dalga=.16, bos=.0, dolboy=.95):
    """iğneli ağaç: 58 ışınsal kol (kıvrık) + 170 dolgu (dik sarkan, dışa bakan). Yer altın açıyla döner, boy tacın yarıçapından"""
    A = Agac(ad, tohum, H, y0, R, us, 'k_gok'); r = A.r; A.govde(r0, .012, .16); nk, nd = KN - 2, FN; kx = np.linspace(0, 1, 40); kaba = 1 + dalga * np.convolve(r.normal(0, 1, 44), [.25, .5, .5, .25], 'valid')[:40] / .8
    tt = lambda u: 1 - (1 - u) ** .88  # aşağısı geniş: oraya biraz daha çok kol
    for i in range(nk):
        t = tt((i + r.uniform(0, .9)) / nk) * .965; h = y0 + (H - y0) * t; az = i * 2.39996 + r.normal(0, .25); k = np.interp(t, kx, kaba) * r.uniform(.80, 1.16) * (1.20 if r.random() < .12 else 1); e = e_alt + (e_ust - e_alt) * t ** 1.4 + r.normal(0, .10); L = max(float(A.Ry(h - .5)) * k / max(math.cos(e + de * .4), .5), .62); L = min(L, 4.3)
        if t < .08 and r.random() < .35: L *= .6
        A.koy(h, az, e, de * (1 - .4 * t) + r.normal(0, .07), L, hucre[i % len(hucre)], k0=kat[0], k1=kat[1] + r.normal(0, .06), W=L * en * r.uniform(.9, 1.12) + .12, yuv=r.normal(0, duz), don=int(r.random() < .5), v0=.07)
    for i in range(nd):
        t = tt((i + r.uniform(0, .95)) / nd) * .985; h = y0 + (H - y0) * t; az = i * 2.39996 * 1.618 + r.normal(0, .3); Rr = max(float(A.Ry(h - .3)), .34) * np.interp(t, kx, kaba)
        if r.random() < bos: continue
        r1 = Rr * r.uniform(.06, .34); e = -sark * r.uniform(.75, 1.25) + .55 * t ** 2; L = max(Rr * r.uniform(.70, 1.0) * dolboy / max(math.cos(e), .42), .62); c = A.yer(h); p = c + np.array([math.cos(az), 0, math.sin(az)]) * r1; p[1] += math.sin(-e) * L * .18; A.koy(h, az, e, r.normal(.05, .10), L, hucre[r.integers(0, len(hucre))], k0=kat[0] * .55, k1=kat[1] * .6, W=L * en * r.uniform(1.0, 1.3) + .15, yuv=r.normal(0, duz * 1.4), p=p, don=int(r.random() < .5), v0=.10, dol=True, ice=.12, ao=.94, esn=.85)
    tac_dik(A, hucre[0], 1.5); return A
def duglas():
    """ulu göknar: alt çeyreği çıplak, tacı seyrek ve düzensiz, kollar yatay çıkıp ucu kalkar"""
    A = goknar('duglas', 17, 31., 3.35, 5.4, .70, ('gok2', 'gok1'), -.36, .60, .46, (.38, .58), .22, .34, .62, .52, .24, .03); r = A.r
    for k in range(12): h = r.uniform(2.2, 7.6); a = r.uniform(0, 6.28); L = r.uniform(.7, 1.9); c = A.yer(h); d = np.array([math.cos(a), r.uniform(-.35, .05), math.sin(a)]); A.dal.append((np.array([c, c + d * L * .5, c + d * L + [0, -.12, 0]]), (.032, .02, .006)))
    return A
def ladin(): return goknar('ladin', 41, 25., 3.2, 1.2, .78, ('lad1', 'lad2'), -.66, .40, .66, (.75, 1.05), .10, .27, .66, .78, .17)
def cam():
    """çam: uzun çıplak gövde, tepeye toplanmış düzensiz püskül kümeleri"""
    A = Agac('cam', 23, 25., 10.4, 3.5, -.72, 'k_cam'); r = A.r; A.govde(.30, .05, .42, 1.45, 24.); hs = np.sort(r.uniform(0, 1, 12) * .25 + np.linspace(0, 1, 12) * .75) * 12.2 + 10.8; a = r.uniform(0, 6.28)
    for i, h in enumerate(hs):
        a += 2.4 + r.normal(0, .5); t = (h - 10.8) / 12.2; Lb = (3.1 - 1.7 * t) * r.uniform(.72, 1.12); e = .10 + .62 * t + r.normal(0, .12); c = A.yer(h); d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); q1 = c + d * Lb * .5 + [0, -.06, 0]; q2 = c + d * Lb + [0, .30 + .2 * t, 0]; A.dal.append((np.array([c, q1, q2]), (.085 * (1 - .4 * t), .055, .018)))
        for j in range(16):
            s = [.28, .35, .42, .49, .56, .63, .69, .75, .81, .87, .92, .97, 1., 1., 1., 1.][j]; p = c + (q1 - c) * min(s * 2, 1) + (q2 - q1) * max(s * 2 - 1, 0); az = a + (r.uniform(.5, 1.15) * (1 if j % 2 else -1) if j < 12 else r.normal(0, .5)); A.koy(0, az, .22 + r.normal(0, .30) + (.35 if j == 13 else 0), .34, r.uniform(1.25, 1.95) * (1.1 - .25 * t), ('cam1', 'cam2')[r.integers(0, 2)], k0=.30, k1=.42, yuv=r.normal(0, .42), W=None, p=p, don=int(r.random() < .5), v0=.16, esn=.8, ice=.35, dol=j % 3 != 0)
    for j in range(18): az = j * 2.4 + r.normal(0, .3); h = r.uniform(21.8, 24.); A.koy(h, az, r.uniform(.35, 1.0), .2, r.uniform(1.2, 1.8), ('cam1', 'cam2')[j % 2], k0=.3, k1=.4, yuv=r.normal(0, .3), v0=.16, esn=.7, ice=.3, dol=j > 5)
    r.shuffle(A.kart); return A
def melez(): return goknar('melez', 57, 23., 2.8, 2.4, .74, ('mel1', 'mel2'), -.20, .55, .10, (.55, .75), .28, .22, .64, .50, .22, .10)
def yaprakli(ad, tohum, H, y0, R, kabuk, hucre, r0, limb_e, sark, boy, kume=7, kr=.52, us=-.62, dik=.5):
    """geniş yapraklı: taç, kalın dalların ucundaki yuvarlak kümelerden oluşur; yaprak kartları kümelerin yüzeyine yatık durur, karnabahar gibi girintili bir dış çizgi verir"""
    A = Agac(ad, tohum, H, y0, R, us, kabuk); r = A.r; A.govde(r0, .02, .30, 1.35, H * .90); a = r.uniform(0, 6.28); n = KN + FN - 4; KU = []; yc, hy = (y0 + H) / 2, (H - y0) / 2
    for i in range(kume):  # küme merkezleri: altın açıyla dönen sarmal, tepede bir tane
        t = i / (kume - 1); a += 2.4 + r.normal(0, .3); z = -.62 + 1.30 * t; q = math.sqrt(max(1 - z * z, .04)) * R * r.uniform(.46, .64) * (0.25 if i == kume - 1 else 1); c = A.yer(yc + z * hy) + np.array([math.cos(a) * q, 0, math.sin(a) * q]); KU.append((c, min(R, hy) * kr * r.uniform(.82, 1.18) * (1.1 - .28 * abs(z)), a))
    for i in range(12):
        c, kg, ka = KU[i % kume]; h = max(y0 * .55, min(c[1] - r.uniform(.8, 2.0) * (1 + .5 * (i // kume)), H * .82)); b = A.yer(h); u = c + r.normal(0, .25, 3) * kg; m = (b + u) / 2 + np.array([0, -.10 * np.linalg.norm(u - b), 0]); k = r0 * (.46 - .24 * h / H) * (1 if i < kume else .6); A.dal.append((np.array([b, m, u]), (k, k * .62, k * .2)))
    w = np.array([k[1] ** 2 for k in KU]); w = np.cumsum(w / w.sum())
    for i in range(n):
        c, kg, _ = KU[int(np.searchsorted(w, (i + .5) / n))]; z = r.uniform(-.75, 1); f = i * 2.39996 + r.normal(0, .3); q = math.sqrt(max(1 - z * z, 0)); nn = np.array([math.cos(f) * q, z, math.sin(f) * q]); dis = brm(np.array([c[0], (c[1] - yc) * .8, c[2]]) + 1e-6)
        if np.dot(nn, dis) < -.35 and r.random() < .7: nn = -nn
        t0 = r.normal(0, 1, 3) + np.array([0, -sark * 1.6, 0]); t0 = brm(t0 - nn * np.dot(t0, nn)); ek = brm(t0 * .86 + nn * dik * r.uniform(.4, 1.5)); S = brm(np.cross(nn, ek)); L = boy * r.uniform(.78, 1.2); kk = r.uniform(.55, 1.) if i % 3 else r.uniform(.25, .6); p = c + nn * kg * kk - ek * L * .42
        A.koy(0, math.atan2(ek[2], ek[0]), math.asin(np.clip(ek[1], -1, 1)), -sark * r.uniform(.2, .6), L, hucre, k0=.22, k1=.40, W=L * .80, p=p, dik=S, don=int(r.random() < .5), v0=.05, esn=1.1, ice=.30 + .3 * kk, dol=i >= KN)
    al = r.permutation(len(A.kart)); A.kart = [A.kart[i] for i in al]
    for i, k in enumerate(A.kart): k['dol'] = i >= KN
    return A
def hus(): return yaprakli('hus', 61, 16.5, 3.2, 2.35, 'k_hus', 'hus', .125, .92, .75, 1.22, 16, .42, -.90, .5)
def mese(): return yaprakli('mese', 73, 12.5, 2.4, 4.0, 'k_gok', 'mese', .27, .62, .15, 1.75, 8, .50, -.55, .5)
def kuru(ad='kuru', tohum=81, H=18.5, r0=.24, dal=12, kart=46, ust=None):
    A = Agac(ad, tohum, H, H * .22, 2.4, .6, 'k_kuru'); r = A.r; ust = ust or H; A.govde(r0, .045 if ust == H else r0 * .62, .35, 1.5, ust); a = 0
    for i in range(dal): a += 2.4 + r.normal(0, .5); h = ust * (.26 + .70 * (i + r.random()) / dal); L = r.uniform(.9, 2.9) * (1.25 - .75 * h / ust); e = r.uniform(-.45, .35); c = A.yer(h); d = np.array([math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e)]); k = A.gr(h) * r.uniform(.30, .46); A.dal.append((np.array([c, c + d * L * .55 + [0, r.uniform(-.1, .1), 0], c + d * L + [0, r.uniform(-.3, .2), 0]]), (k, k * .7, k * .25)))
    for i in range(kart): h = ust * (.22 + .77 * (i + r.random()) / kart); t = h / ust; A.koy(h, i * 2.4 + r.normal(0, .5), -.35 + .75 * t + r.normal(0, .22), r.normal(0, .3), max(2.9 * (1.12 - .85 * t) * r.uniform(.45, 1.2), .6), 'kuru', k0=r.uniform(.0, .5), k1=r.uniform(0, .5), yuv=r.uniform(-1.2, 1.2), don=int(r.random() < .5), v0=.03, esn=.35, ice=.6)
    if ust == H: tac_dik(A, 'kuru', 1.3)
    A.kart = [k for k in A.kart]; r.shuffle(A.kart); return A
def kuru2(): A = kuru('kuru2', 95, 11., .36, 9, 17, 9.4); return A
URET = dict(goknar=goknar, duglas=duglas, ladin=ladin, cam=cam, melez=melez, hus=hus, mese=mese, kuru=kuru, kuru2=kuru2)
def calilar():
    """9 kartlık küçük bitkiler: dipten çıkan çapraz kartlar"""
    O = []
    for ci, ad in enumerate(CALI):
        r = np.random.default_rng(300 + ci); F = dict(p=np.zeros((CK, 3)), n=np.zeros((CK, 3)), t=np.zeros((CK, 3)), b=np.zeros((CK, 3)), uv=np.zeros((CK, 2)), ao=np.ones(CK), ic=np.ones(CK), esn=np.zeros(CK), faz=np.zeros(CK), uc=np.zeros(CK), tur=np.ones(CK)); A = Agac(ad, 7 + ci, 1.6, -.2, 1.0, -.7, 'k_gok'); A.govde(.01, .01); H = dict(bodur=1.25, sogut=2.3, ardic=3.4, ot=.95, kamis=2.25)[ad]; hc = dict(bodur='cali', sogut='cali', ardic='lad1', ot='ot', kamis='kamis')[ad]
        for i in range(CN):
            az = i * 2.4 + r.normal(0, .25)
            if ad in ('ot', 'kamis'): rr = math.sqrt(r.random()) * (1.7 if ad == 'kamis' else .62); p = [math.cos(az) * rr, -.12, math.sin(az) * rr]; L = H * r.uniform(.50, 1.12); W = L * (.62 if ad == 'kamis' else 1.05); az += r.uniform(-1.2, 1.2); k = A.koy(0, az, math.pi / 2 - r.uniform(0, .24), -r.uniform(0, .25), L, hc, k0=.12, k1=.18, W=W, p=p, dik=(-math.sin(az), 0, math.cos(az)), don=i % 2, v0=0, v1=1)
            elif ad == 'ardic':  # genç göknar: ortada çapraz iki dik kart, çevresinde üç kat kol
                if i < 2: az = i * math.pi / 2 + .4; k = A.koy(0, az, math.pi / 2 - .01, 0, H, 'gok1', k0=.1, k1=.1, W=H * .52, p=[0, -.1, 0], dik=(-math.sin(az), 0, math.cos(az)), don=i, v0=0)
                else: y = H * (.07 + .17 * ((i - 2) // 3)); k = A.koy(0, az, -.10 + .12 * ((i - 2) // 3), .25, (H - y) * r.uniform(.40, .52), 'gok1' if i % 2 else 'gok2', k0=.45, k1=.55, W=(H - y) * .46, p=[0, y, 0], don=i % 2, v0=.06)
            else: p = [math.cos(az) * .14, -.08, math.sin(az) * .14]; k = A.koy(0, az, r.uniform(.70, 1.35) if ad == 'sogut' else r.uniform(.45, 1.2), -.35, H * r.uniform(.8, 1.1), hc, k0=.25, k1=.35, W=H * .82, p=p, don=i % 2, yuv=r.normal(0, .4))
            for j, (q, ng, yn, T, uv, t, sg) in enumerate(A.kose_kart(k, (0, 1))): m = i * 6 + j; F['p'][m] = q; d = brm(np.array([q[0], .55 * H * t + .35, q[2]])); F['n'][m] = brm(d * .8 + ng * .35 * np.sign(np.dot(ng, d) + 1e-6)); F['t'][m] = yn; F['b'][m] = T; F['uv'][m] = uv; F['ao'][m] = .40 + .60 * t; F['esn'][m] = t; F['faz'][m] = k['faz']; F['uc'][m] = .3 + .7 * t
        F['esn'] *= .9 if ad in ('ot', 'kamis') else .45; O.append((ad, F, H))
    return O
def oct8(n):
    n = np.asarray(n, 'f8'); n = n / np.maximum(np.abs(n).sum(-1, keepdims=True), 1e-9); e = n[..., :2].copy(); m = n[..., 2] < 0; e[m] = (1 - np.abs(n[m][:, ::-1][:, 1:])) * np.where(n[m][:, :2] >= 0, 1, -1); return np.clip(np.round(e * 127), -127, 127).astype(int) & 255
PY0, PYB, PXB = -4., 44., 9.  # yer sıkıştırma: y = v * PYB + PY0, x/z = (v * 2 - 1) * PXB
def paketle(F):
    n = len(F['p']); u16 = lambda v: np.clip(np.round(v * 65535), 0, 65535).astype('u4'); u8 = lambda v: np.clip(np.round(v * 255), 0, 255).astype('u4'); p = F['p']; o = np.zeros((n, 8), 'u4'); N, T, B = [oct8(np.where(np.abs(F[k]).sum(-1, keepdims=True) < 1e-6, [0, 0, 1.], F[k])).astype('u4') for k in 'ntb']
    o[:, 0] = u16(p[:, 0] / PXB * .5 + .5) | u16((p[:, 1] - PY0) / PYB) << 16; o[:, 1] = u16(p[:, 2] / PXB * .5 + .5) | u16(F['uv'][:, 0]) << 16; o[:, 2] = u16(F['uv'][:, 1]) | N[:, 0] << 16 | N[:, 1] << 24; o[:, 3] = T[:, 0] | T[:, 1] << 8 | B[:, 0] << 16 | B[:, 1] << 24
    o[:, 4] = u8(F['ao']) | u8(F['ic']) << 8 | u8(F['esn'] / 1.6) << 16 | u8(F['faz']) << 24; o[:, 5] = u8(F['uc']) | u8(F['tur']) << 8; return o
if __name__ == '__main__':
    import os; sys.path.insert(0, KOK + 'atolye'); import kkv, uzak as UZ; Y, O, bil, S = [], [], [], {}; fy = KARALAMA + 'f.json'; FO = json.load(open(fy)) if os.path.exists(fy) and '--ara' not in sys.argv else {}  # orta sürümün genişleme payı saklanır; biçimler çok değişince: agac.py --ara
    for ad in TUR:
        A = URET[ad](); F0 = A.dizi(True); IY, IO = UZ.ucgenler(True), UZ.ucgenler(False); kap = lambda F, I: np.mean([UZ.cek(F, I, az, .15, 7, 110, 240, 2, 14)['A'].sum() for az in (.3, 1.4, 2.5)]); hedef = 0 if ad in FO else kap(F0, IY); lo, hi = .9, 1.85 if ad in ('hus', 'mese') else 2.4
        for _ in range(0 if ad in FO else 7): f = (lo + hi) / 2; A.orta(f); F1 = A.dizi(False); lo, hi = (f, hi) if kap(F1, IO) < hedef else (lo, f)
        f = FO.setdefault(ad, (lo + hi) / 2); A.orta(f); F1 = A.dizi(False); json.dump(FO, open(fy, 'w'))
        S[ad] = (F0, F1); Y.append(paketle(F0)); O.append(paketle(F1)); m = F0['p'][F0['tur'] > 0]; print(ad, 'f', round(f, 2), 'kart', len(A.kart), len(A.kart1), 'dal', len(A.dal), 'boy', round(float(F0['p'][:, 1].max()), 1), 'yarıçap', round(float(np.quantile(np.hypot(m[:, 0], m[:, 2]), .995)), 2)); bil.append(dict(ad=ad, H=A.H, y0=A.y0, R=float(np.quantile(np.hypot(m[:, 0], m[:, 2]), .97)), us=A.us, ust=float(F0['p'][:, 1].max())))
    C = calilar(); np.savez(KARALAMA + 'agac.npz', **{f'{a}_{i}_{k}': v for a, t in S.items() for i, F in enumerate(t) for k, v in F.items()}, **{f'{a}_c_{k}': v for a, F, _ in C for k, v in F.items()}); json.dump(dict(tur=bil, cali=[dict(ad=a, H=h) for a, _, h in C]), open(KARALAMA + 'agac.json', 'w'))
    kkv.yaz(KOK + 'veri/bitki_model.kkv', dict(tur=bil, cali=[dict(ad=a, H=h) for a, _, h in C], yk=YK, ok=OK_, ck=CK), yakin=np.stack(Y), orta=np.stack(O), cali=np.stack([paketle(F) for _, F, _ in C])); print('bayt', os.path.getsize(KOK + 'veri/bitki_model.kkv'))
