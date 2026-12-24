"""köy halkası çözücü: komşu evler arası istenen gövde aralığına göre açıları bulur"""
import math, json, numpy as np
S = (-330, 0); R = math.radians
GOV = dict(ev1=[(-4.65, -3.4), (4.65, -3.4), (4.65, 4.55), (-4.65, 4.55)], ev2=[(-5.05, -3.95), (6.15, -3.95), (6.15, 3.0), (5.05, 4.65), (-5.05, 4.65)], ev3=[(-4.35, -3.25), (5.35, -3.25), (5.35, .1), (4.35, 4.3), (-4.35, 4.3)]); SUND = [(-6.3, -2.95), (-4.5, -2.95), (-4.5, .95), (-6.3, .95)]
def pol(m, x, z, a, k=1.0): c, s = math.cos(a), math.sin(a); f = lambda L: np.array([(x + (p * c + q * s) * k, z + (q * c - p * s) * k) for p, q in L]); return [f(GOV[m])] + ([f(SUND)] if m == 'ev1' else [])
def orn(P): return np.concatenate([np.linspace(P[i], P[(i + 1) % len(P)], 24) for i in range(len(P))])
def ara(A, B): return min(float(np.linalg.norm(orn(a)[:, None] - orn(b)[None], axis=2).min()) for a in A for b in B)
def yer(t, r, ek): x, z = S[0] + r * math.sin(R(t)), S[1] - r * math.cos(R(t)); return x, z, math.atan2(S[0] - x, S[1] - z) + R(ek)
K = 1.06 # evlerin ölçeği
#      ad, model, yarıçap, ek dönüş, öncekiyle aralık
L = [('HR', 'ev3', 24.7, 5, None), ('H3', 'ev2', 25.9, -4, 2.4), ('H4', 'ev3', 24.7, -7, 2.4), ('H5', 'ev1', 25.3, 8, 5.8), ('H6', 'ev3', 24.9, -5, 2.4), ('H7', 'ev1', 25.1, 5, 5.6), ('H8', 'ev2', 25.9, 0, 4.7), ('H9', 'ev1', 25.1, -5, 2.6)]
t = 10.8; out = []; onc = None
for ad, m, r, ek, g in L:
    if g is not None:
        lo, hi = t + 15, t + 70
        for _ in range(40):
            md = (lo + hi) / 2; x, z, a = yer(md, r, ek)
            if ara(onc, pol(m, x, z, a, K)) < g: lo = md
            else: hi = md
        t = hi
    x, z, a = yer(t, r, ek); onc = pol(m, x, z, a, K); out.append([m, round(x, 1), round(z, 1), round(a, 3), K]); print(ad, m, 'açı', round(t, 1), out[-1])
x, z, a = yer(-46.5, 25.8, 8); hl = pol('ev1', x, z, a, K); print('HL aralık H9 ile', round(ara(onc, hl), 2)); out.append(['ev1', round(x, 1), round(z, 1), round(a, 3), K]); print('HL', out[-1])
for m, x, z, yd in (('ev2', -290.5, -9, 6), ('ev3', -296.5, 23, 208), ('ev1', -320.5, -43, 262)): out.append([m, x, z, round(R(yd), 3), K])
EVL = [(o, pol(*o)) for o in out]; print('en yakın gövde-taş', [round(min(np.hypot(*(orn(p) - np.array(S)).T).min() for p in P), 1) for _, P in EVL])
def serit(p, q, w=1.5): # p'den q'ya giden 3 m'lik şeridin evlere en yakın noktası
    p, q = np.array(p, float), np.array(q, float); L = np.linspace(p, q, 200); return min(float(np.linalg.norm(orn(P)[:, None] - L[None], axis=2).min()) for _, PP in EVL for P in PP)
KUL = np.array([(-341 + (a * .951 + b * .309) * 3.05, -32 + (b * .951 - a * .309) * 3.05) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); EVL.append((['saat'], [KUL]))
o_ = []
for aci in np.arange(0, 360, 1.0):
    p = (S[0] + 46 * math.sin(R(aci)), S[1] - 46 * math.cos(R(aci))); o_.append((round(serit(p, S), 2), aci))
ac = [(a, b) for b, a in o_ if b > 1.2]; print('açık yönler', ac)
for ad, pts in (('nobet', [(-288, 8), (-335.5, -46), (-357.5, 34)]), ('dogus', [(-296, 5), (-347, -40), (-329, 40), (-351, 27)])):
    for p in pts: print(ad, p, 'uzaklık', round(math.dist(p, S), 1), 'şerit boşluğu', round(serit(p, S), 2))
json.dump(out, open('ym_ev_yer.json', 'w'))
# ---- kalaslar: iki çatı arasına, uçları aynı kotta oturacak biçimde ----
CAT = dict(ev1=(-5.45, 5.45, -4.25, 4.35, 6.05, .40, .56, 1.3), ev2=(-5.9, 5.9, -4.8, 5.5, 6.15, .42, .60, 1.3), ev3=(-5.15, 5.15, -4.05, 4.45, 5.15, .42, .62, 1.3))
def cati(o, x, z):
    m, X, Z, a, k = o; c, s = math.cos(a), math.sin(a); dx, dz = (x - X) / k, (z - Z) / k; px, pz = dx * c - dz * s, dx * s + dz * c; x0, x1, z0, z1, h, e1, e2, kr = CAT[m]; t = min(px - x0, x1 - px, pz - z0, z1 - pz); return -1 if t < 0 else (h + (e1 * t if t < kr else e1 * kr + e2 * (t - kr))) * k
def catk(o): m, X, Z, a, k = o; c, s = math.cos(a), math.sin(a); x0, x1, z0, z1 = CAT[m][:4]; return np.array([(X + (p * c + q * s) * k, Z + (q * c - p * s) * k) for p, q in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))])
ADL = ['HR', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8', 'H9', 'HL']; ev = dict(zip(ADL, out[:9])); KL = []
for a, b in (('H4', 'H5'), ('H6', 'H7'), ('H7', 'H8'), ('H9', 'HL'), ('HR', 'H3')):
    A_, B_ = orn(catk(ev[a])), orn(catk(ev[b])); M = np.linalg.norm(A_[:, None] - B_[None], axis=2); best = None
    for i in range(0, len(A_), 2): # iki saçak arasındaki kısa ve iki çatıya da iyi oturan doğru
        for j in range(0, len(B_), 2):
            if M[i, j] > M.min() + 1.6 or M[i, j] > 5.6: continue
            d = (B_[j] - A_[i]) / max(M[i, j], 1e-3); L = 7.2
            for s_ in np.linspace(.3, L - M[i, j] - .3, 13) if L - M[i, j] > .6 else []:
                p, q = A_[i] - d * s_, A_[i] - d * s_ + d * L; h1, h2 = cati(ev[a], *p), cati(ev[b], *q)
                if h1 < 0 or h2 < 0: continue
                c = abs(h1 - h2) + .15 * (M[i, j] - M.min()); 
                if best is None or c < best[0]: best = (c, p, q, h1, h2, M[i, j])
    if best: c, p, q, h1, h2, g = best; m = (p + q) / 2; d = q - p; KL.append([round(float(m[0]), 2), round(float(m[1]), 2), round(math.atan2(-d[1], d[0]), 3), round(float(max(h1, h2)) + .10, 2)]); print('kalas', a, b, 'açıklık', round(g, 1), 'kotlar', round(h1, 2), round(h2, 2), KL[-1])
json.dump(dict(ev=out, kalas=KL), open('ym_ev_yer.json', 'w'))
