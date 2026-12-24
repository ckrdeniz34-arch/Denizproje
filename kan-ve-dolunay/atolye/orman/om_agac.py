"""Ağaçlar: dev_cam, cam, cam2, cinar, sogut, selvi, kuru_cinar. bl/bin/python om_agac.py <ad ad ...>"""
import sys; sys.path.insert(0, '.'); from om_ortak import *
KOYU = (1.05, .98, .95); GOV = (1.27, 1.06, .86)
def don(v, a): c, s_ = math.cos(a), math.sin(a); return np.array([v[0] * c - v[1] * s_, v[0] * s_ + v[1] * c, v[2]])
def kokler(s, r0, n, boy, kenar=4, z0=.75, renk=(1.27, 1.06, .86), faz=0.0, lod=(0,), egim=.55):
    """toprağa yayılan kökler"""
    for i in range(n):
        a = faz + i / n * TAU + s.r.normal(0, .16); d = np.array([math.cos(a), math.sin(a), 0]); L = boy * s.r.uniform(.75, 1.2); y = np.array([-d[1], d[0], 0]) * s.r.normal(0, .35); q = r0 * .72; P = [d * q * .3 + [0, 0, z0 * 1.25], d * (q + L * .22) + [0, 0, z0 * .55], d * (q + L * .60) + y * .4 + [0, 0, z0 * .14], d * (q + L) + y + [0, 0, -.35]]; s.boru(P, [r0 * .42, r0 * .34, r0 * .22, r0 * .08], kenar, renk=renk, lod=lod, uc=False)
def obek(s, q, yo, by, e, u, mk, huc=(12, 0), lod=(0,), dik=2, ton=(.46, .70), ao=(.42, .92), kat=.50, ez=.0):
    """iğne öbeği: yatay çadır kart + dikine duran bir iki kart; dal ucunda bulut gibi durur"""
    r = s.r; yo = nrm(yo); y2 = nrm([yo[0], yo[1], 0]); yan = np.array([-y2[1], y2[0], 0]); t0, t1 = ton[0] + .10 * u, ton[1] + .10 * u; s.kart(q - yo * by * .42 + [0, 0, .05], yo + [0, 0, .06], (0, 0, 1), by * 1.18, by * 1.30, huc[0] if r.random() < .6 else huc[1], e, t0, ao[0] + .2 * u, by * .13, merkez=mk, kat=kat, b2=1, ton1=t1, ao1=ao[1], pivot=q, lod=lod)
    if dik > 0: s.kart(q + [0, 0, -by * .30], y2 * .30 + [0, 0, 1], yan * .3 - y2, by * .86, by * 1.16, huc[0], min(.95, e + .03), t0 + .02, ao[0] + .06, merkez=mk, ton1=t1 + .05, ao1=1, pivot=q, lod=lod)
    if dik > 1: s.kart(q + [0, 0, -by * .32] - y2 * by * .08, yan * .22 * r.choice([-1, 1]) + [0, 0, 1], yan, by * .82, by * 1.10, huc[0], min(.95, e + .05), t0 - .02, ao[0], merkez=mk, ton1=t1, ao1=.95, pivot=q, lod=lod)
def dev_cam(ad='dev_cam', tohum=5, H=26.0, nd=17):
    """Karaçam devi: 9 m'ye kadar sütun gibi çıplak gövde, üstünde ağır, sarkan kollar. Her kol kiremit gibi üst üste binen 2-3 çadır kart taşır"""
    s = Bitki(ad, tohum); r = s.r; zs = [-1.2, 0, .6, 1.7, 5, 9.5, 14.5, 20, H]; rs = [1.0, .98, .78, .65, .57, .50, .38, .20, .04]; f1, f2 = r.random() * 6, r.random() * 6; yol = lambda z: np.array([.45 * math.sin(z * .17 + f1) * min(1, z / 5), .45 * math.sin(z * .14 + f2) * min(1, z / 5), z]); G = np.array([yol(max(z, 0)) if z > 0 else [0, 0, z] for z in zs]); s.boru(G, rs, 10, faz=0, oluk=lambda a, i, p: 1 + .55 * math.exp(-max(p[2], 0) / .8) * np.cos(5 * a) + (.05 * np.cos(5 * a) if p[2] < 9 else 0), renk=GOV, tekrar=3, uc=False)
    s.boru(G[[0, 2, 4, 6, 8]], [rs[i] for i in (0, 2, 4, 6, 8)], 5, renk=GOV, lod=(1,), tekrar=3, uc=False); kokler(s, .95, 5, 2.1, 3, .62, faz=math.pi / 5)
    for i in range(3): z = 5.4 + i * 1.7; a = i * 2.4 + .5 + r.normal(0, .3); d = np.array([math.cos(a), math.sin(a), .22]); p = yol(z); s.boru([p, p + d * 1.0, p + d * 1.9 + [0, 0, -.38]], [.14, .085, .025], 3, renk=GOV, uc=False)
    for i in range(nd):
        u = i / (nd - 1); z = 9.8 + (H - 12.4) * u ** .96 + r.normal(0, .15); a = i * 2.39996 + r.normal(0, .16); L = (5.3 * (1 - u) ** .80 + 1.25) * r.uniform(.86, 1.12) * (.86 if i == 0 else 1); p = yol(z); y2 = np.array([math.cos(a), math.sin(a), 0]); m = 3 if u < .7 else 2; t = np.linspace(0, 1, m + 1); dus = (.10 + .30 * (1 - u)) * L; P = p + y2 * (L * t)[:, None] + np.array([0, 0, 1]) * (.42 * L * .5 * t * (1 - t) * 2 - dus * t ** 1.6 + .22 * dus * np.maximum(0, t - .7) / .3)[:, None] + np.cross(y2, [0, 0, 1]) * (np.sin(t * 5 + i) * .07 * L * t)[:, None]; s.boru(P, np.linspace(.20 - .10 * u, .04, m + 1), 4 if u < .22 else 3, renk=GOV, uc=False); mk = p + [0, 0, -3.0]; es = r.uniform(.18, .60)
        for j, (t0, bk, ek) in enumerate([(.16, .52, .74), (.46, .50, .80), (.74, .44, .66)] if u < .62 else [(.10, .62, .80), (.52, .66, .74)]):
            q, D = yolda(P, t0); e = np.clip(es + r.normal(0, .05) + .04 * j, .14, .9); by = L * bk * 1.12 + .35; en = (L * ek + .75) * r.uniform(.92, 1.08) * (1 - .10 * j); s.kart(q + [0, 0, .05], D + [0, 0, -.04], (0, 0, 1), by, en, 0, e, .40 + .07 * j + .08 * u, .30 + .16 * j + .24 * u, by * .10, merkez=mk, kat=.62 - .12 * u, b2=2 if u < .3 and j == 1 else 1, ton1=.60 + .06 * j + .08 * u, ao1=.66 + .14 * j + .15 * u)
            if j != 1 or u < .3: s.kart(q - [0, 0, .06], D, (0, 0, 1), by * 1.02, en * .74, 13, 0.0, .30, .8, by * .10, merkez=mk, uca=.3, kat=.72)
        if u < .75: # kolun altında asılı perde: yandan bakınca dolu dursun
            q, D = yolda(P, .50); s.kart(q + [0, 0, .15] - D * L * .30, D + [0, 0, -.42], np.cross(D, [0, 0, 1]) + [0, 0, .1], L * .62, 1.55 + .5 * (1 - u), 0, min(.9, es + .05), .36, .30, merkez=mk, ton1=.54, ao1=.7, pivot=q)
        if i % 2 == 0: s.kart(p, P[-1] - p, (0, 0, 1), L * 1.10, L * 1.15, 0, es, .42, .45, 0, merkez=mk, kat=.6, lod=(1,), ton1=.66, ao1=.9)
        if i % 3 == 0: s.kart(p, P[-1] - p, (0, 0, 1), L * 1.1, L * .8, 13, 0.0, .30, .8, 0, merkez=mk, lod=(1,), uca=.3)
    t = yol(H)
    for k in range(2): a = k * math.pi / 2 + .4; s.kart(t - [0, 0, 3.0], (0, 0, 1), (math.cos(a), math.sin(a), 0), 3.7, 2.7, 1, .30 + .08 * k, .52, .8, merkez=t - [0, 0, 4], lod=(0, 1), ton1=.80, ao1=1)
    s.kart(t - [0, 0, 2.0], (0, 0, 1), (1, 0, 0), 2.1, 1.5, 13, 0.0, .30, .8, uca=.3)
    s.carp_silindir(0, 0, .78, -1, 20, ustu=False, ince=True); return s.yaz(ek=dict(pay=[.13, 1.1, .75]), ao_uzak=4)
def cam(ad='cam', tohum=3, H=15.0, Rl=3.35, z0=1.25, kat=14, dus=1.0, seyrek=.0):
    """köknar: üst üste binen etekler. Katlar düzgün sıra olmasın diye her kol kendi kotunda, kendi boyunda"""
    s = Bitki(ad, tohum); r = s.r; f1 = r.random() * 6; eg = np.array([r.normal(0, .25), r.normal(0, .25)]) * (1 + seyrek * 2); yol = lambda z: np.array([eg[0] * (z / H) ** 2 + .12 * math.sin(z * .4 + f1) * min(1, z / 3), eg[1] * (z / H) ** 2 + .12 * math.cos(z * .33 + f1) * min(1, z / 3), z]); zs = [-.8, 0, .5, 1.6, 5, 9, 12, H - .3]; rs = [.52, .50, .36, .29, .23, .15, .09, .02]; G = np.array([yol(max(z, 0)) if z > 0 else [0, 0, z] for z in zs]); s.boru(G, rs, 8, faz=0, oluk=lambda a, i, p: 1 + .40 * math.exp(-max(p[2], 0) / .5) * np.cos(4 * a), renk=GOV, tekrar=2, uc=False); s.boru(G[[0, 3, 5, 7]], [rs[i] for i in (0, 3, 5, 7)], 4, renk=GOV, lod=(1,), tekrar=1, uc=False)
    for i in range(kat):
        u = i / (kat - 1); z = z0 + (H - 1.9 - z0) * (1 - (1 - u) ** 1.16); L = (Rl * (1 - u) ** .86 + .46) * (1 if i else .80); nb = 5 if u < .5 else 4 if u < .85 else 3; es = r.uniform(.18, .62); a0 = i * 2.39996 * .5 + r.random(); ara = (H - 3) / kat
        for k in range(nb):
            if seyrek and r.random() < seyrek: continue
            a = a0 + (k + r.normal(0, .12)) / nb * TAU; l = L * r.uniform(.78, 1.18); el = (-.42 + .80 * u) * dus + r.normal(0, .09); d = np.array([math.cos(a), math.sin(a), el]); zk = z + (r.uniform(-.55, .55) + (k % 2 - .5) * .35) * ara; p = yol(max(zk, .9)); e = np.clip(es + r.normal(0, .07), .14, .95); s.kart(p + d * .05, d, (0, 0, 1), l, l * 1.12 + .30, 0, e, .39 + .12 * u, .30 + .36 * u, l * (.19 * dus - .14 * u), merkez=p - [0, 0, 1.6], kat=.60 - .18 * u, b2=2 if u < .45 else 1, ton1=.67 + .09 * u, ao1=.82 + .18 * u)
            if k % 2 == 0 or u < .25: s.kart(p - [0, 0, .06], d + [0, 0, -.06], (0, 0, 1), l * .92, l * .80, 13, 0.0, .30, .8, l * (.20 * dus - .12 * u), merkez=p - [0, 0, 1], uca=.3, kat=.70)
        if u < .8 and i % 2: a = a0 + .6; d = np.array([math.cos(a), math.sin(a), 0]); q = yol(z); s.kart(q + [0, 0, 1.1], d * .35 + [0, 0, -1], d, 2.6, L * 1.15 + .4, 0, es, .30, .22, merkez=q - [0, 0, 1], ton1=.42, ao1=.45, pivot=q) # içerdeki koyu perde: gövde hep görünmesin
        if i % 2 == 0:
            p = yol(z)
            for k in range(4): a = a0 + k / 4 * TAU; d = np.array([math.cos(a), math.sin(a), (-.55 + .8 * u) * dus]); s.kart(p + [0, 0, .5], d, (0, 0, 1), L * 1.12, L * 1.75, 0, es, .42 + .1 * u, .4 + .3 * u, L * .12, merkez=p - [0, 0, 1.6], lod=(1,), kat=.55, ton1=.70, ao1=.9)
            s.kart(p, (math.cos(a0), math.sin(a0), -.2), (0, 0, 1), L * .9, L * .7, 13, 0.0, .30, .8, lod=(1,), uca=.3)
    t = yol(H)
    for k in range(2): a = k * math.pi / 2 + .5; s.kart(t - [0, 0, 2.35], (0, 0, 1), (math.cos(a), math.sin(a), 0), 2.9, 2.0, 1, .34 + .2 * k, .50, .8, merkez=t - [0, 0, 3], lod=(0, 1), ton1=.82, ao1=1)
    s.carp_silindir(0, 0, .42, -1, 11, ustu=False, ince=True); return s.yaz(ek=dict(pay=[.12, 1.1, .8]), ao_uzak=3)
def cam2(): return cam('cam2', 17, 17.0, 2.9, 2.4, 14, 1.30, .14)
def tac(s, q, yo, by, e, mk, huc=(2, 3), n=2, ton=(.44, .72), ao=(.40, .95), lod=(0,), kapak=True, pivot=None):
    """yaprak topu: dikine kesişen n kart + üstten kapak kartı"""
    r = s.r; pv = q if pivot is None else pivot; a0 = r.random() * math.pi; yk = q[2] - mk[2]; k = np.clip(.5 + yk / 9, 0, 1); t0, t1 = ton[0] + .08 * k, ton[1] + .10 * k
    for i in range(n): a = a0 + i * math.pi / n; x = np.array([math.cos(a), math.sin(a), 0]); u = nrm(np.array([0, 0, 1.0]) + np.asarray(yo) * .45 + r.normal(0, .12, 3)); s.kart(q - u * by * .50, u, np.cross(x, [0, 0, 1]), by * r.uniform(.95, 1.08), by * r.uniform(1.02, 1.18), huc[i % len(huc)], np.clip(e + r.normal(0, .05), .12, .95), t0, ao[0] + .2 * k, merkez=mk, ton1=t1, ao1=ao[1], pivot=pv, lod=lod)
    if kapak: d = nrm(np.asarray(yo) * [1, 1, 0] + r.normal(0, .3, 3) * [1, 1, 0]); s.kart(q - d * by * .52 + [0, 0, by * .14], d + [0, 0, .05], (0, 0, 1), by * 1.02, by * 1.06, huc[0], np.clip(e + .02, .12, .95), t0 + .08, .62 + .2 * k, by * .16, merkez=mk, kat=.42, ton1=t1 + .04, ao1=1, pivot=pv, lod=lod)
def dallar(s, p0, r0, ana, dal, kenar=(6, 4), seg=(4, 3), acik=(48, 62), renk=KOYU, budak=.34, cek=.35, faz=0.0, uzat=1.0, lod0=(0,), ikinci=(.42, .72, 1.0)):
    """çataldan çıkan ana dallar ve onların kolları; uçların listesini (nokta, yön, kalınlık, hangi ana dal) döndürür"""
    r = s.r; U = []
    for i in range(ana[0]):
        a = faz + i / ana[0] * TAU + r.normal(0, .15); el = math.radians(r.uniform(*acik)); d = np.array([math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)]); L = ana[1] * r.uniform(.86, 1.14) * uzat; P = kiv(np.asarray(p0) - d * r0 * .6 + [0, 0, r.uniform(-.25, .1)], d, L, seg[0], r, budak, (0, 0, cek)); R = np.linspace(r0 * .66, r0 * .24, seg[0] + 1); s.boru(P, R, kenar[0], renk=renk, uc=False, lod=(0,)); s.boru(P[::2], R[::2], 3, renk=renk, uc=False, lod=(1,))
        for j, t in enumerate(ikinci):
            q, D = yolda(P, t); b = math.atan2(D[1], D[0]) + (0 if t > .95 else (1 if j % 2 else -1) * r.uniform(.7, 1.15)); e2 = (math.asin(np.clip(D[2], -1, 1)) * .75 if t > .95 else r.uniform(.15, .75)); d2 = np.array([math.cos(b) * math.cos(e2), math.sin(b) * math.cos(e2), math.sin(e2)]); L2 = dal * r.uniform(.8, 1.15) * (1.05 - .15 * j); P2 = kiv(q, d2, L2, seg[1], r, budak * 1.15, (0, 0, cek * .8)); rr = r0 * (.30 - .06 * t); s.boru(P2, np.linspace(rr, .03, seg[1] + 1), kenar[1], renk=renk, uc=False); U.append((P2, rr, i, j))
    return U
def cinar(ad='cinar', tohum=9, H=12.5):
    s = Bitki(ad, tohum); r = s.r; G = np.array([[0, 0, -.9], [0, 0, 0], [.03, .02, .55], [.05, .0, 1.4], [.0, .06, 2.3], [.02, .05, 2.95], [.0, .05, 3.45]]); s.boru(G, [1.15, 1.12, .78, .62, .60, .56, .22], 9, faz=0, oluk=lambda a, i, p: 1 + (.34 * math.exp(-max(p[2], 0) / .7) + .07) * np.cos(3 * a + p[2]) + .05 * np.sin(4 * a), renk=(1.27, 1.18, 1.0), tekrar=3, uc=False); s.boru(G[[0, 2, 5]], [1.1, .8, .55], 5, renk=(1.27, 1.18, 1.0), lod=(1,), tekrar=2, uc=False); kokler(s, .9, 5, 1.7, 3, .5, renk=(1.27, 1.18, 1.0))
    U = dallar(s, (0, .05, 2.55), .62, (5, 5.0), 2.7, (5, 3), (4, 2), (42, 66), (1.27, 1.18, 1.0), .36, .42); mk = np.array([0, 0, 5.6]); mk1 = np.array([0, 0, 4.0])
    for P, rr, i, j in U:
        es = np.clip(.18 + .07 * i + r.normal(0, .04), .14, .62); tac(s, P[-1] + [0, 0, .15], nrm(P[-1] - mk1), 3.45 * r.uniform(.92, 1.1), es, mk, kapak=j != 0, pivot=P[-1]); 
        if j == 1: tac(s, P[1] + [0, 0, .3], nrm(P[1] - mk1), 2.9, es + .04, mk, n=1, kapak=True, pivot=P[1], ton=(.40, .64))
        a = r.random() * 3; D = nrm(P[-1] - P[-2]); [s.kart(P[-2] + D * .35, D, (math.cos(a + k * 1.57), math.sin(a + k * 1.57), .2), 1.95, 1.9, 10, 0.0, .28, .7, merkez=mk, uca=.3) for k in range(2)]
        if j == 1 or (j == 2 and i % 2 == 0): tac(s, P[-1] + [0, 0, -.1], nrm(P[-1] - mk1), 3.9, es, mk, n=1, kapak=True, pivot=P[-1], lod=(1,)); s.kart(P[-2], D, (math.cos(a), math.sin(a), .2), 2.8, 2.6, 10, 0.0, .28, .8, merkez=mk, uca=.3, lod=(1,))
    tac(s, np.array([.1, 0, 9.6]), (0, 0, 1), 3.4, .3, mk, kapak=True, pivot=(0, 0, 7.5)); tac(s, np.array([0, 0, 8.6]), (0, 0, 1), 5.2, .3, mk, n=2, kapak=True, pivot=(0, 0, 7.0), lod=(1,))
    s.carp_silindir(0, 0, .72, -1, 3.0, ustu=True, ince=True); s.carp_silindir(0, 0, .5, 3.0, 5.0, ustu=False, ince=True); return s.yaz(ek=dict(pay=[.10, 1.1, .7]), ao_uzak=4)
def sogut(ad='sogut', tohum=4):
    """salkım söğüt: fıskiye gibi yükselip dökülen kollar; şeritler kolun üstünden dışa kıvrılıp yere kadar sarkar"""
    s = Bitki(ad, tohum); r = s.r; G = np.array([[0, 0, -.9], [0, 0, 0], [.08, .02, .5], [.30, .04, 1.3], [.52, .0, 2.2], [.60, -.02, 2.9]]); s.boru(G, [.90, .85, .60, .47, .43, .46], 8, faz=0, oluk=lambda a, i, p: 1 + (.34 * math.exp(-max(p[2], 0) / .5) + .08) * np.cos(4 * a + p[2] * .8), renk=GOV, tekrar=2, uc=False); s.boru(G[[0, 2, 5]], [.8, .56, .42], 4, renk=GOV, lod=(1,), tekrar=2, uc=False); kokler(s, .7, 5, 1.5, 3, .4); mk = np.array([.5, 0, 3.2]); n = 6; T = G[-1]
    for i in range(n):
        a = i / n * TAU + r.normal(0, .15); d = np.array([math.cos(a), math.sin(a), 0]); L = r.uniform(2.5, 3.4); h = r.uniform(3.3, 4.6); t = np.linspace(0, 1, 5); P = T - [0, 0, .3] + d * (L * t ** 1.1)[:, None] + np.array([0, 0, 1]) * (h * np.sin(t * 2.30))[:, None] + r.normal(0, .13, (5, 3)) * t[:, None]; s.boru(P, np.linspace(.27, .05, 5), 4, renk=GOV, uc=False); s.boru(P[::2], np.linspace(.27, .05, 3), 3, renk=GOV, uc=False, lod=(1,)); es = r.uniform(.2, .55)
        def dok(q, b, yay_, en, e, hc, lod=(0,), ton=(.42, .74), pay=1.0, bas=.35):
            o = np.array([math.cos(b), math.sin(b), 0]); x = np.array([-o[1], o[0], 0]); alt_ = r.uniform(.35, 1.5); H_ = (q[2] - alt_) * pay; ts = np.array([0, .16, .42, 1.0]) if 0 in lod else np.array([0, .3, 1.0]); Q = q + o * (yay_ * (1 - (1 - ts) ** 2.6))[:, None] + np.array([0, 0, 1]) * (bas * np.sin(np.minimum(ts * 7, math.pi)) - H_ * ts ** 1.35)[:, None]; s.serit(Q, x, np.array([.55, .95, 1.05, .92][:len(ts)] if len(ts) == 4 else [.7, 1.05, .95]) * en, hc, e, ton if hc == 4 else (.30, .30), (.55, 1.0) if hc == 4 else (.75, .75), mk, lod=lod, uca=1.6 if hc == 4 else 1.1, pivot=q)
        for j, tt in enumerate((.45, .72, .98)):
            q, D = yolda(P, tt)
            for y in (-1, 0, 1):
                b = a + y * r.uniform(.55, .95) * (1.25 - .35 * tt); e = np.clip(es + r.normal(0, .07), .13, .9); dok(q + [0, 0, .1], b, r.uniform(.8, 1.35) * (.75 + .35 * tt), r.uniform(1.7, 2.3), e, 4, pay=r.uniform(.80, 1.0))
                if y == 0 or j == 1: dok(q, b + .12, r.uniform(.6, 1.0), 1.6, 0.0, 14, pay=.9)
            if j > 0: dok(q + [0, 0, .1], a, 1.2, 3.6, es, 4, lod=(1,))
        q, D = yolda(P, .62); s.kart(q, d + [0, 0, .2], (0, 0, 1), 1.7, 1.5, 10, 0.0, .28, .8, .3, merkez=mk, uca=.4)
    for k in range(4): b = k * TAU / 4 + .5; o = np.array([math.cos(b), math.sin(b), 0]); q = T + [0, 0, 4.15 - .12 * k]; ts = np.array([0, .3, .65, 1]); Q = q + o * (2.5 * ts ** .9 - .35)[:, None] + np.array([0, 0, 1]) * (.42 * np.sin(ts * 2.6) - 2.9 * ts ** 2.0)[:, None]; s.serit(Q, np.cross(o, [0, 0, 1]), np.array([.25, .85, 1.1, 1.0]) * 2.7, 4, .28, (.52, .78), (.8, 1), mk, lod=(0, 1), pivot=T + [0, 0, 2.5])
    s.carp_silindir(.25, 0, .55, -1, 3.0, ustu=False, ince=True); return s.yaz(ek=dict(pay=[.16, 1.1, .75]), ao_uzak=3)
def selvi(ad='selvi', tohum=6, H=11.6):
    s = Bitki(ad, tohum); r = s.r; s.boru([(0, 0, -.7), (0, 0, 0), (0, 0, .7), (.02, 0, 2.4)], [.34, .32, .20, .15], 6, renk=GOV, uc=False, oluk=lambda a, i, p: 1 + .3 * math.exp(-max(p[2], 0) / .3) * np.cos(3 * a)); s.boru([(0, 0, -.7), (0, 0, 2.4)], [.30, .15], 4, renk=GOV, uc=False, lod=(1,)); f = lambda z: 1.05 * np.sin(np.clip((z - .30) / 3.0, 0, 1) * math.pi / 2) ** .75 * (1 - np.clip((z - 2.6) / (H - 2.4), 0, 1) ** 1.18) + .02
    zz = np.array([.55, 1.6, 3.6, 6.4, 9.2, H - .7]); nk = 6; V, N, U, F = [], [], [], [] # koyu öz
    for i, z in enumerate(zz):
        for k in range(nk + 1): a = k / nk * TAU; V.append((math.cos(a) * f(z) * .60, math.sin(a) * f(z) * .60, z)); N.append((math.cos(a), math.sin(a), .25)); U.append((.75 + .004 + .242 * (k % 2), .75 + .004 + .242 * (i % 2)))
    for i in range(len(zz) - 1):
        for k in range(nk): a = i * (nk + 1) + k; F += [(a, a + 1, a + nk + 2), (a, a + nk + 2, a + nk + 1)]
    s.yag(V, F, U, N, (.26, .45, .15, 0), (0, 0, 4), .02, lod=(0, 1)); lv = 9
    for i in range(lv):
        u = i / (lv - 1); z = .55 + (H - 3.0) * u ** 1.05; n = 6 if u < .55 else 5 if u < .85 else 4; a0 = r.random() * 6
        for k in range(n): a = a0 + k / n * TAU + r.normal(0, .16); d = np.array([math.cos(a), math.sin(a), 0]); by = (2.2 - .5 * u) * r.uniform(.78, 1.28); q = d * f(z + .4) * r.uniform(.56, .74) + [0, 0, z + r.normal(0, .30)]; ic = (f(z + by * .75) - f(z + .4)) * .8 / by; s.kart(q, d * (ic + .19 + r.normal(0, .05)) + [0, 0, 1], d + [r.normal(0, .3), r.normal(0, .3), 0], by, 1.62 * (f(z + .8) * .62 + .42), 5, r.uniform(.05, .10), .34 + .06 * u, .40 + .2 * u, 0, norm=d + [r.normal(0, .3), r.normal(0, .3), .25], ton1=.66 + .08 * u, ao1=.98, uca=.7)
        if i % 2 == 0:
            for k in range(3): a = a0 + k / 3 * TAU; d = np.array([math.cos(a), math.sin(a), 0]); s.kart(d * f(z + .6) * .62 + [0, 0, z], d * .02 + [0, 0, 1], d, 3.9 - .6 * u, 2.5 * (f(z + 1) * .6 + .42), 5, .08, .48, .7, norm=d + [0, 0, .28], ton1=.72, ao1=1, uca=.7, lod=(1,))
    for k in range(2): a = k * math.pi / 2; s.kart((0, 0, H - 2.7), (0, 0, 1), (math.cos(a), math.sin(a), 0), 2.9, 1.05, 5, .08, .55, .85, norm=(math.cos(a), math.sin(a), .4), ton1=.80, uca=.8, lod=(0, 1))
    s.carp_silindir(0, 0, .55, -1, 8, ustu=False, ince=True); return s.yaz(ek=dict(pay=[.92, 1.1, .95]), ao_uzak=2)
def kuru_cinar(ad='kuru_cinar', tohum=21):
    """mezarlığın kurumuş çınarı: oyuk gövde, budaklı kollar; tepe çatalında durulur (12.6 m)"""
    s = Bitki(ad, tohum); r = s.r; RK = (1.05, .95, .90); G = np.array([[0, 0, -1.4], [0, 0, 0], [.06, .0, .7], [.18, .08, 1.9], [.10, .22, 3.4], [-.10, .14, 4.7], [-.12, .05, 5.6], [-.10, .05, 6.4]]); s.boru(G, [2.1, 2.0, 1.40, 1.10, 1.0, 1.02, .88, .30], 12, faz=0, oluk=lambda a, i, p: 1 + (.30 * math.exp(-max(p[2], 0) / 1.1) + .10) * np.cos(4 * a + p[2] * .35) + .07 * np.sin(7 * a - p[2] * .5), renk=RK, tekrar=5, uc=True); s.boru(G[[0, 2, 4, 7]], [2.0, 1.4, 1.02, .5], 7, renk=RK, lod=(1,), tekrar=4); kokler(s, 1.9, 7, 3.0, 4, .95, renk=RK)
    U = dallar(s, (-.1, .05, 5.0), 1.12, (5, 6.9), 3.9, (6, 4), (5, 3), (30, 60), RK, .42, .55, .4, ikinci=(.34, .55, .78, 1.0)); mk = np.array([0, 0, 6.0])
    for P, rr, i, j in U:
        for t in ((.55, 1.0) if j else (.6, 1.0)): 
            q, D = yolda(P, t); b = math.atan2(D[1], D[0]) + (0 if t == 1.0 else r.choice([-1, 1]) * r.uniform(.6, 1.1)); d2 = nrm([math.cos(b), math.sin(b), r.uniform(.1, .8)]); Q = kiv(q, d2, 1.9 * r.uniform(.8, 1.2), 2, r, .45, (0, 0, .4)); s.boru(Q, [rr * .46, rr * .28, .03], 3, renk=RK, uc=False); D2 = nrm(Q[-1] - Q[-2]); a = r.random() * 3
            for k in range(2): s.kart(Q[-2] + D2 * .3, D2, (math.cos(a + k * 1.57), math.sin(a + k * 1.57), .25), 2.6 * r.uniform(.85, 1.15), 2.5, 10, 0.0, .28, .75, merkez=mk, uca=.35)
            if t == 1.0: s.kart(Q[0], D2, (math.cos(a), math.sin(a), .25), 3.9, 3.7, 10, 0.0, .28, .75, merkez=mk, uca=.35, lod=(1,)); s.boru([P[0], P[-1]], [rr, .05], 3, renk=RK, uc=False, lod=(1,))
    # ortadaki kol çatallanır, çatalda dağınık çalı çırpıdan leylek yuvası (12.4 m, üstünde durulur)
    P = np.array([[-.1, .05, 5.2], [.25, .10, 7.4], [.55, -.12, 9.4], [.95, .0, 11.2]]); s.boru(P, [.62, .48, .38, .30], 6, renk=RK, uc=False); s.boru(P[[0, 3]], [.6, .28], 3, renk=RK, uc=False, lod=(1,)); YC = np.array([1.0, 0, 0])
    for a in (.4, 2.5, 4.6): d = np.array([math.cos(a), math.sin(a), 0]); s.boru([P[3] - [0, 0, .3], P[3] + d * .8 + [0, 0, .5], P[3] + d * 1.55 + [0, 0, 1.5], P[3] + d * 1.75 + [0, 0, 2.6 + r.uniform(0, 1.2)]], [.24, .17, .11, .03], 4, renk=RK, uc=False)
    for pr, lod, kn in (([(.35, 11.75), (1.35, 11.92), (1.70, 12.22), (1.45, 12.48), (.0, 12.36)], (0,), 11), ([(.35, 11.7), (1.70, 12.2), (0, 12.4)], (1,), 6)):
        V = np.array([[math.cos(k / kn * TAU) * R * (1 + .14 * math.sin(k * 2.3 + j * 2) + .08 * math.sin(k * 5.1)), math.sin(k / kn * TAU) * R * (1 + .14 * math.sin(k * 1.7 + j)), z + .10 * math.sin(k * 3.1 + j)] for j, (R, z) in enumerate(pr) for k in range(kn + 1)]); V[kn::kn + 1] = V[0::kn + 1]; U = np.array([[k / kn * 4, j * .45] for j in range(len(pr)) for k in range(kn + 1)]); q = kn + 1; F = [t for j in range(len(pr) - 1) for k in range(kn) for t in ((j * q + k, j * q + k + 1, (j + 1) * q + k + 1), (j * q + k, (j + 1) * q + k + 1, (j + 1) * q + k))]; s.ag(V + YC, F, U, 'saz', (.62, .52, .42), lod)
    for k in range(20): a = k / 20 * TAU + r.normal(0, .2); d = np.array([math.cos(a), math.sin(a), 0]); t_ = np.array([-d[1], d[0], 0]) * r.choice([-1, 1]); q = YC + d * r.uniform(1.0, 1.5) + [0, 0, 11.85 + .55 * r.random()]; e = nrm(t_ + d * r.uniform(.1, .8) + [0, 0, r.uniform(-.25, .4)]); s.boru([q - e * .9, q + e * r.uniform(.8, 1.5)], [.045, .012], 3, renk=(.95, .82, .68), uc=False)
    s.carp_silindir(0, .1, 1.3, -1, 6.0, ustu=True); s.carp_silindir(0, 0, .40, 6.0, 7.2, ustu=False, ince=True); s.carp_silindir(1.0, 0, 1.6, 11.7, 12.38, ustu=True, ince=True); return s.yaz(ek=dict(pay=[0, .0, 0]), ao_uzak=5)
YAP = dict(dev_cam=dev_cam, cam=cam, cam2=cam2, cinar=cinar, sogut=sogut, selvi=selvi, kuru_cinar=kuru_cinar)
if __name__ == '__main__':
    sahne.temiz()
    for a in sys.argv[1:] or YAP: YAP[a]()
