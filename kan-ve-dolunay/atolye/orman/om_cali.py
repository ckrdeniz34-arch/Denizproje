"""Çalılar: cit (4 x 2.6 m çit), gul_cali, egrelti, saz, fidan (genç köknar), sarmasik_ (yok). bl/bin/python om_cali.py <ad ...>"""
import sys; sys.path.insert(0, '.'); from om_ortak import *
YK = np.array([0, 0, 1.0])
def kutu_oz(s, bx, by, z0, z1, ton, ao, lod=(0, 1), esik=.02, pay=.90):
    """çitin koyu iç kütlesi: dolu yaprak dokulu kutu, köşeleri kırık"""
    V, N, U, C, F = [], [], [], [], []
    def yuz(p, u, v, n, w, h): # p sol alt köşe
        b = len(V); e = .004; m = max(1, round(w / 1.5))
        for i in range(m + 1):
            for j in (0, 1): V.append(np.asarray(p) + np.asarray(u) * w * i / m + np.asarray(v) * h * j); N.append(n); U.append((.75 + e + (.25 - 2 * e) * (i % 2), .75 + e + (.25 - 2 * e) * (1 - j))); C.append((ton, ao * (.45 + .55 * j) if n[2] < .5 else ao, .05, 0))
        for i in range(m): q = b + i * 2; F.extend([(q, q + 2, q + 3), (q, q + 3, q + 1)])
    x, y = bx / 2, by / 2; yuz((-x, -y, z0), (1, 0, 0), YK, (0, -1, .2), bx, z1 - z0); yuz((x, y, z0), (-1, 0, 0), YK, (0, 1, .2), bx, z1 - z0); yuz((x, -y, z0), (0, 1, 0), YK, (1, 0, .2), by, z1 - z0); yuz((-x, y, z0), (0, -1, 0), YK, (-1, 0, .2), by, z1 - z0); yuz((-x, -y, z1), (1, 0, 0), (0, 1, 0), (0, 0, 1), bx, by); s.yag(V, F, U, N, np.array(C), (0, 0, .3), esik, lod=lod)
def cit(ad='cit', L=4.0, gen=1.15, H=2.6, tohum=2):
    """budanmış çit: dipten tepeye açılan yaprak yüzü, üstünde dışa taşan güllü yumrular (gölgede de hacim görünsün), tırtıklı tepe"""
    s = Bitki(ad, tohum); r = s.r; kutu_oz(s, L - .10, gen - .34, -.5, H - .22, .28, .50)
    for y in (-1, 1):
        for i in range(3):
            for j in range(2): x = (i + .5) / 3 * L - L / 2 + r.normal(0, .04); z = -.14 + j * 1.24; s.kart((x, y * (gen / 2 - .10 + r.uniform(0, .05)), z), YK + [r.normal(0, .04), y * .04, 0], (0, y, .1), 1.62, 1.60, 6, .05, (.26, .38)[j] + r.normal(0, .02), (.34, .58)[j], 0, norm=(r.normal(0, .25), y, .20 + .2 * j), ton1=(.44, .60)[j], ao1=(.62, .98)[j], uca=.25)
        for i in range(4): x = (i + .5) / 4 * L - L / 2 + r.normal(0, .12); s.kart((x, y * (gen / 2 - .24), H - .62), YK + [r.normal(0, .14), y * .34, 0], (0, y, .1), .80 * r.uniform(.85, 1.15), 1.30, 6, .06, .46, .75, 0, norm=(r.normal(0, .3), y * .5, 1), ton1=.72, ao1=1, uca=.5, alt=(.30, 1.0))
        for i in range(6): x = (i + .5) / 6 * L - L / 2 + r.normal(0, .10); z = (.05, .72, 1.18)[(i * 2 + (y > 0)) % 3] + r.normal(0, .08); k = r.uniform(1.0, 1.3); s.kart((x, y * (gen / 2 - .10), z), YK + [r.normal(0, .30), y * r.uniform(.26, .40), 0], (0, y, .2), k, k * 1.05, 7, r.uniform(.05, .8), .40, .55, 0, norm=(r.normal(0, .5), y * .7, .75), ton1=.62, ao1=1, uca=.4)
    for x in (-1, 1): s.kart((x * (L / 2 - .10), 0, -.1), YK, (x, 0, .1), 2.7, gen + .12, 6, .05, .30, .42, 0, norm=(x, 0, .35), ton1=.60, ao1=.95, uca=.2)
    for i in range(3): s.kart(((i + .5) / 3 * L - L / 2 - .74, r.normal(0, .03), H - .14 + r.normal(0, .03)), (1, 0, r.normal(0, .05)), YK, 1.52, gen + .12, 6, .05, .52, .9, 0, norm=(r.normal(0, .3), 0, 1), ton1=.60, ao1=1, uca=.2)
    for i in range(4): x = (i + .5) / 4 * L - L / 2 + r.normal(0, .2); s.kart((x, r.normal(0, .18), H - .42), YK + [r.normal(0, .25), r.normal(0, .3), 0], (r.normal(0, .3), 1, 0), r.uniform(.66, .90), r.uniform(.9, 1.2), (7, 3)[i % 2], .06, .46, .8, 0, norm=(0, 0, 1), ton1=.70, ao1=1, uca=.6, alt=(.15, 1.0))
    for y in (-1, 1): s.kart((0, y * (gen / 2 - .05), -.1), YK, (0, y, .1), H + .08, L, 6, .05, .30, .40, 0, norm=(0, y, .3), ton1=.60, ao1=.95, lod=(1,), uca=.2, ayna=False)
    s.kart((-L / 2, 0, H - .1), (1, 0, 0), YK, L, gen, 6, .05, .52, .95, 0, norm=(0, 0, 1), lod=(1,), uca=.2); s.carp_kutu(0, 0, L, gen - .12, -.5, H - .1); return s.yaz(ek=dict(pay=[1, 1.05, .95]))
def gul_cali():
    s = Bitki('gul_cali', 5); r = s.r; mk = np.array([0, 0, .15])
    for i in range(3): a = i * 1.047 + .2; d = np.array([math.cos(a), math.sin(a), 0]); s.kart((0, 0, -.10), YK, d, .98, 1.10, 15 if i == 0 else 7, .06, .36, .45, 0, merkez=mk, ton1=.52, ao1=.8, uca=.4, alt=(0, 1)) if i else None
    for i in range(7): a = i / 7 * TAU + r.normal(0, .12); d = np.array([math.cos(a), math.sin(a), 0]); k = r.uniform(.85, 1.12); s.kart(d * .16 + [0, 0, -.06], YK * .9 + d * .62, d * .8 + [0, 0, .5], .86 * k, .82 * k, 7, r.uniform(.06, .7), .42, .45, .05, merkez=mk, ton1=.62, ao1=1, uca=.6, kat=-.12)
    for i in range(3): a = i * 2.1; d = np.array([math.cos(a), math.sin(a), 0]); s.kart(d * -.20 + [0, 0, .42], YK * .55 + d * .6, d * -.4 + YK, .62, .72, 7, r.uniform(.06, .4), .56, .85, .05, norm=d * .4 + YK, ton1=.72, uca=.6)
    for i in range(3): a = i * 1.047; d = np.array([math.cos(a), math.sin(a), 0]); s.kart((0, 0, -.1), YK, d, 1.0, 1.25, 7, .06, .46, .6, 0, merkez=mk, ton1=.66, ao1=1, lod=(1,), uca=.5)
    return s.yaz(ek=dict(pay=[1, 1.05, .95]))
def egrelti():
    """eğrelti: yay gibi kalkıp sarkan, ortadan kırık yapraklar"""
    s = Bitki('egrelti', 7); r = s.r
    for i in range(8): a = i / 8 * TAU + r.normal(0, .16); d = np.array([math.cos(a), math.sin(a), 0]); k = r.uniform(.72, 1.18); t = np.array([0, .42, 1.0]); L = 1.10 * k; P = d * (L * (t * .22 + t * t * .58))[:, None] + YK * (L * (1.95 * t - 1.50 * t * t))[:, None] + [0, 0, -.05]; q = r.normal(0, .05); s.serit(P, np.cross(d, YK), np.array([.26, .42, .36]) * k, 9, r.uniform(.12, .6), (.26 + q, .60 + q), (.35, 1.0), pivot=(0, 0, 0), uca=1.2, kat=.42, merkez=d * -1.2 - YK * .3)
    return s.yaz(ek=dict(pay=[.55, 1.15, .85]))
def saz():
    s = Bitki('saz', 9); r = s.r
    for i in range(5): a = i * 1.257 + .3; d = np.array([math.cos(a), math.sin(a), 0]); q = d * (.0 if i == 0 else .42) + [0, 0, -.35]; k = r.uniform(.85, 1.15); P = np.array([q, q + YK * 1.15 * k + d * .06, q + YK * 2.2 * k + d * .34]); s.serit(P, np.cross(d, YK) + d * .2, np.array([.9, 1.05, 1.1]) * k * .95, 11, r.uniform(.1, .5), (.28 + r.uniform(0, .06), .56 + r.uniform(0, .08)), (.35, 1.0), d * -2 - YK * .5, uca=1.8, us=1.6)
    for i in range(2): a = i * 1.57; d = np.array([math.cos(a), math.sin(a), 0]); s.kart((0, 0, -.35), YK, d, 2.35, 1.9, 11, .1, .30, .5, 0, norm=d + YK * .4, ton1=.60, ao1=1, lod=(1,), uca=1.5)
    return s.yaz(ek=dict(pay=[.8, 1.1, .9]))
def fidan():
    """genç köknar 3 m: ormanın alt katı. Yalnız yaprak kartı (tek çizim), gövdesi de kuru dal kartı"""
    s = Bitki('fidan', 4); r = s.r
    for k in range(2): a = k * 1.57 + .3; s.kart((0, 0, -.12), YK, (math.cos(a), math.sin(a), 0), 2.9, .95, 13, 0.0, .30, .7, 0, norm=(math.cos(a), math.sin(a), .3), uca=.3)
    for i in range(6):
        u = i / 5; z = .30 + 1.95 * u; L = 1.12 * (1 - u) ** .8 + .28; n = 4 if u < .5 else 3; a0 = i * 1.1 + r.random()
        for k in range(n): a = a0 + k / n * TAU + r.normal(0, .14); d = np.array([math.cos(a), math.sin(a), -.35 + .75 * u]); p = np.array([0, 0, z + r.normal(0, .08)]); s.kart(p, d, YK, L * r.uniform(.85, 1.15), L * 1.25 + .12, 0, r.uniform(.2, .6), .38, .40 + .3 * u, L * .1, merkez=p - [0, 0, .7], kat=.55, ton1=.65, ao1=.9)
        if i < 5: a = a0 + 1.2; s.kart((0, 0, z), (math.cos(a), math.sin(a), -.15), YK, L * .95, L * .85, 13, 0.0, .30, .8, L * .12, norm=YK, uca=.3, kat=.5)
    for k in range(2): a = k * 1.57; s.kart((0, 0, 2.05), YK, (math.cos(a), math.sin(a), 0), 1.0, .72, 1, .3, .54, .85, norm=(math.cos(a), math.sin(a), .8), ton1=.8)
    return s.yaz(ek=dict(pay=[.15, 1.1, .85]), ao=False)
YAP = dict(cit=cit, gul_cali=gul_cali, egrelti=egrelti, saz=saz, fidan=fidan)
if __name__ == '__main__':
    sahne.temiz()
    for a in sys.argv[1:] or YAP: YAP[a]()
