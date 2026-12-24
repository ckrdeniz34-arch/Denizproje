"""Kayalar: kaya1..4, kayalik1..2, devrik (devrilmiş gövde), kutuk. bl/bin/python om_kaya.py <ad ...>"""
import sys; sys.path.insert(0, '.'); from om_ortak import *
def yosun(tohum=0, k=.8):
    """üstü yosunlu, yarıkları koyu, altı nemli"""
    def f(P, N): n = gurultu(P, 1.6, tohum, 2); u = ss(.45, .85, N[:, 2] + n * .35) * k; alt = ss(.9, -.1, P[:, 2]) * .22; c = np.array([1.0, 1.0, 1.02]) * (1.06 + .16 * n)[:, None] * (1 - alt)[:, None]; return c * (1 - u)[:, None] + np.array([.88, 1.14, .80]) * (1.02 + .2 * n)[:, None] * u[:, None]
    return f
def tas(s, r, boy, merkez, hedef, dondur=0.0, n=14, tohum=0, puruz=.05, renk=(1, 1, 1), hedef1=None, yat=None):
    V, F = yontma(r, boy, n); V = V + nrm(V) * (gurultu(V, max(boy) * .7, tohum) * puruz * max(boy))[:, None]; c, s_ = math.cos(dondur), math.sin(dondur); M = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]]); V = V @ M.T
    if yat is not None: V = V @ np.asarray(yat).T
    V = V + merkez; V0, F0 = sadelestir(V, F, hedef); s.kati(V0, F0, 'kaya', renk, (0,), 38, yosun(tohum)); 
    if hedef1: V1, F1 = sadelestir(V, F, hedef1); s.kati(V1, F1, 'kaya', renk, (1,), 60, yosun(tohum))
def kaya1(): s = Bitki('kaya1', 3); r = s.r; tas(s, r, (1.35, 1.10, 1.05), (0, 0, .52), 150, .4, 15, 1, hedef1=44); tas(s, r, (.55, .48, .45), (1.35, -.55, .12), 34, 1.1, 10, 2, hedef1=12); s.carp_silindir(0, 0, 1.08, -.5, 1.42); return s.yaz(ao_uzak=2.5)
def kaya2(): s = Bitki('kaya2', 8); r = s.r; Y = np.array([[.995, 0, .10], [0, 1, 0], [-.10, 0, .995]]); tas(s, r, (1.05, .80, 2.05), (0, 0, 1.15), 230, .2, 17, 4, yat=Y, hedef1=54); tas(s, r, (.75, .60, .85), (-.95, .35, .30), 80, .8, 12, 5, hedef1=16); s.carp_silindir(.1, 0, .88, -.5, 3.0); return s.yaz(ao_uzak=2.5)
def kaya3(): s = Bitki('kaya3', 14); r = s.r; Y = np.array([[.985, 0, -.17], [0, 1, 0], [.17, 0, .985]]); tas(s, r, (1.95, 1.35, .62), (0, 0, .34), 130, .1, 14, 7, yat=Y, hedef1=40); tas(s, r, (.62, .55, .40), (1.55, .95, .10), 32, 2.0, 10, 8, hedef1=12); s.carp_silindir(0, 0, 1.42, -.5, .84); return s.yaz(ao_uzak=2.5)
def kaya4():
    s = Bitki('kaya4', 23); r = s.r
    for i, (x, y, k) in enumerate([(0, 0, .62), (.95, .30, .42), (-.55, .80, .36), (.35, -.72, .30)]): tas(s, r, (k * 1.1, k * .9, k * .80), (x, y, k * .28), [56, 34, 28, 22][i], r.random() * 6, 11, 10 + i, hedef1=[18, 12, 10, 8][i])
    return s.yaz(ao_uzak=1.5)
def kayalik(ad, tohum, kolon, hedef, hedef1, eg):
    """uçurum dilimi: dikine çatlamış kolonlar. arkası (+y) yamaca gömülür, önü -y"""
    s = Bitki(ad, tohum); r = s.r; P = []
    for x, y, gx, gy, z1 in kolon: V, F = yontma(r, (1, 1, 1), 9, 3, (.70, .97)); V = V / abs(V).max(0); V = np.sign(V) * abs(V) ** np.array([.50, .55, .42]); V[:, 2] += (V[:, 0] * r.normal(0, .10) + V[:, 1] * .08) * (V[:, 2] > 0); V = V * [gx / 2, gy / 2, (z1 + 3) / 2] + [x, y, (z1 - 3) / 2]; V[:, 1] += (V[:, 2] / 10) * eg * -1; P.append((V, F))
    V, F = voksel(P, .28, 1); n1 = gurultu(V * [1, 1, .22], 1.1, tohum, 4); n2 = gurultu(V * [.5, .5, 1.6], 1.3, tohum + 5, 2); N = nrm(V - np.array([0, 2.5, 0]) * 1.0 - V * [0, 0, 1]); V = V + N * (n1 * .34 + n2 * .16)[:, None]; V0, F0 = sadelestir(V, F, hedef); V1, F1 = sadelestir(V, F, hedef1); s.kati(V0, F0, 'kaya', (1, 1, 1), (0,), 42, yosun(tohum, .9)); s.kati(V1, F1, 'kaya', (1, 1, 1), (1,), 60, yosun(tohum, .9))
    # sarmaşık: tepeden sarkar, yüzeyi izler; diplerde eğrelti
    bv = BVHTree.FromPolygons([Vector(v) for v in V0], [tuple(int(k) for k in f) for f in F0]); xs = [k[0] for k in kolon]
    for i in range(9):
        x = r.uniform(min(xs) - .5, max(xs) + .5); h = bv.ray_cast(Vector((x, r.uniform(-1.6, .2), 30)), Vector((0, 0, -1)), 60)
        if h[0] is None: continue
        zt = h[0].z; L = min(r.uniform(2.4, 5.6), zt - .3); P = [np.array(h[0]) + [0, .25, .10]]
        for t in (.12, .45, .75, 1.0):
            q = bv.ray_cast(Vector((x + r.normal(0, .12) * t, -8, zt - L * t)), Vector((0, 1, 0)), 20)
            if q[0] is not None: P.append(np.array(q[0]) - [0, .14, 0])
        if len(P) > 2: s.serit(P, (1, 0, 0), r.uniform(1.7, 2.9), 8, r.uniform(.12, .55), (.36, .60), (.6, .95), (x, 6, zt - L), uca=.7)
    return s
def kayalik1():
    s = kayalik('kayalik1', 5, [(-4.3, .5, 3.0, 4.2, 6.6), (-1.9, -.1, 3.2, 5.0, 8.7), (.9, .4, 3.2, 4.8, 9.6), (3.5, .1, 2.9, 4.6, 8.0), (5.2, .9, 2.2, 3.4, 5.0), (-5.6, 1.1, 1.9, 3.0, 4.0), (1.9, -1.9, 2.0, 1.8, 3.1), (-3.0, -1.9, 1.7, 1.6, 2.2)], 560, 130, .6); s.carp_kutu(-.4, .5, 7.8, 4.2, -3, 8.2); s.carp_kutu(4.4, .7, 2.6, 3.4, -3, 6.0); s.carp_kutu(-4.9, .8, 2.2, 3.2, -3, 5.2); return s.yaz(ek=dict(pay=[.25, 1.1, .75]), ao_uzak=5)
def kayalik2():
    s = kayalik('kayalik2', 9, [(-1.8, .3, 2.9, 4.0, 9.8), (.7, 0, 3.0, 4.4, 13.0), (2.9, .5, 2.4, 3.6, 10.6), (-3.4, .8, 2.0, 3.0, 6.0), (4.3, 1.0, 1.9, 2.8, 6.8), (.1, -1.9, 2.2, 1.8, 5.2), (-1.7, -1.8, 1.5, 1.5, 2.6)], 520, 120, .4); s.carp_kutu(.2, .4, 6.2, 3.8, -3, 9.9); s.carp_kutu(.7, .2, 2.6, 3.4, 9.9, 12.4); return s.yaz(ek=dict(pay=[.25, 1.1, .75]), ao_uzak=5)
def devrik():
    """devrilmiş yosunlu gövde: 1.1 m, üstünden atlanır"""
    s = Bitki('devrik', 6); r = s.r; P = np.array([[-4.6, .1, .50], [-3.0, 0, .55], [-1.0, -.10, .55], [1.2, .05, .56], [3.2, .20, .52], [4.5, .32, .48]]); R = [.62, .56, .54, .50, .46, .42]
    def by(V): t = ss(.45, 1.0, V[:, 2] + gurultu(V, 1.2, 3, 2) * .3); return np.array([1.27, 1.06, .86]) * (1 - t)[:, None] + np.array([.80, 1.15, .62]) * t[:, None]
    s.boru(P, R, 9, boya=by, oluk=lambda a, i, p: 1 + .07 * np.cos(4 * a + i), tekrar=2, uc=False); s.boru(P[[0, 2, 5]], [.6, .53, .42], 5, boya=by, lod=(1,), tekrar=2, uc=True)
    for x, R_, y in ((-4.62, .60, -1), (4.52, .41, 1)): # kesik/oyuk uçlar
        a = np.arange(9) / 9 * TAU; q = np.array([x, .1 if y < 0 else .32, .5 if y < 0 else .48]); V = [q + [y * -.55, 0, 0]] + [q + [0, math.cos(t) * R_ * .99, math.sin(t) * R_ * .99] for t in a]; F = [(0, 1 + k, 1 + (k + 1) % 9) if y > 0 else (0, 1 + (k + 1) % 9, 1 + k) for k in range(9)]; s.ag(V, F, np.array([[.5, .5]] + [[.5 + math.cos(t) * .4, .5 + math.sin(t) * .4] for t in a]), 'kiris', (.55, .5, .45))
    for x, a, L in ((-2.2, .5, 1.4), (.4, -.9, 1.1), (2.4, 1.1, 1.5)): q = np.array([x, 0, .9]); d = np.array([.25, math.sin(a) * .8, .9]); s.boru([q - d * .3, q + d * L * .55, q + d * L + [.2, 0, -.1]], [.13, .08, .03], 4, renk=(1.2, 1.0, .82), uc=False)
    for i in range(7): a = r.random() * TAU; L = r.uniform(.8, 1.5); q = np.array([-4.5, 0, .55]); d = np.array([-.55, math.cos(a), math.sin(a)]); s.boru([q, q + d * L * .5, q + d * L + [-.2, 0, -.1]], [.20, .12, .03], 3, renk=(1.2, 1.0, .82), uc=False)
    for i in range(6): x = r.uniform(-3.8, 3.6); y = r.choice([-1, 1]); s.kart((x, y * .12, 1.03), (r.uniform(-.4, .4), y, -.9), (0, y, .5), r.uniform(.7, 1.1), r.uniform(1.0, 1.6), 8, r.uniform(.15, .5), .46, .7, norm=(0, y * .5, 1), ton1=.66, uca=.6)
    for i in range(3): x = [-3.2, .9, 3.0][i]; [s.kart((x + r.normal(0, .15), .55 * (-1) ** i, .02), (math.cos(k * 1.57 + i), math.sin(k * 1.57 + i), 1.1), (0, 0, 1), .85, .5, 9, .2 + .1 * i, .44, .6, .25, norm=(0, 0, 1), ton1=.72, b2=2) for k in range(4)]
    s.carp_kutu(0, .1, 9.0, .95, -.3, 1.02); return s.yaz(ek=dict(pay=[.25, 1.1, .8]), ao_uzak=2)
def kutuk():
    s = Bitki('kutuk', 12); r = s.r; G = [(0, 0, -.6), (0, 0, 0), (0, 0, .40), (.02, 0, .95)]; ol = lambda a, i, p: 1 + (.45 * math.exp(-max(p[2], 0) / .4) + .05) * np.cos(5 * a) + (.0 if i < 3 else .10 * np.sin(3 * a)); s.boru(G, [.95, .92, .66, .56], 10, faz=0, renk=(1.27, 1.06, .86), tekrar=2, uc=False, oluk=ol); a = np.arange(10) / 10 * TAU; R_ = .56 * ol(a, 3, np.array([0, 0, .95])); V = [(0, 0, .82)] + [(math.cos(t) * q + .02, math.sin(t) * q, .95 + .10 * math.sin(t * 2 + 1)) for t, q in zip(a, R_)]; s.ag(V, [(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)], np.array([[.5, .5]] + [[.5 + math.cos(t) * .45, .5 + math.sin(t) * .45] for t in a]), 'kiris', (1.27, 1.05, .8)); s.boru([(0, 0, -.6), (0, 0, .9)], [.85, .55], 5, renk=(1.27, 1.06, .86), lod=(1,), tekrar=2)
    s.carp_silindir(0, 0, .55, -.4, .92); return s.yaz(ek=dict(pay=[.25, 1.1, .8]), ao_uzak=1.5)
YAP = dict(kaya1=kaya1, kaya2=kaya2, kaya3=kaya3, kaya4=kaya4, kayalik1=kayalik1, kayalik2=kayalik2, devrik=devrik, kutuk=kutuk)
if __name__ == '__main__':
    sahne.temiz()
    for a in sys.argv[1:] or YAP: YAP[a]()
