"""Kanat pozları: omuz (üç açı), dirsek/bilek/parmak katlanması kanat düzleminde, kıvrılma parmak yan ekseninde. Çıktı: pozlar.json (yerel dönüşler, xyzw, sağ kanat)."""
from ortak import *
from scipy.spatial.transform import Rotation as Ro
KEM = ['kol_r', 'onkol_r', 'bilek_r'] + [f'{p}{h}_r' for p in ('p1', 'p2', 'p3', 'p4') for h in 'abc'] + ['basparmak_r']
def yon(a, b): return birim(P[b] - P[a] if b in P else UC[b] - P[a])
DIN = {'kol_r': yon('kol_r', 'onkol_r'), 'onkol_r': yon('onkol_r', 'bilek_r'), 'bilek_r': yon('onkol_r', 'bilek_r'), 'basparmak_r': yon('basparmak_r', 'basparmak_r_uc') if 0 else birim(UC['basparmak_r'] - P['basparmak_r'])}
for p in ('p1', 'p2', 'p3', 'p4'): DIN[p + 'a_r'] = yon(p + 'a_r', p + 'b_r'); DIN[p + 'b_r'] = yon(p + 'b_r', p + 'c_r'); DIN[p + 'c_r'] = birim(UC[p + '_r'] - P[p + 'c_r'])
# kanat düzleminin dinlenme normali: kol, ön kol ve parmakların ortak düzlemi
_q = np.array([OMUZ, DIRSEK, BILEK, P['p1b_r'], P['p2b_r'], P['p3b_r'], P['p4b_r'], P['p2c_r'], P['p3c_r']]); _u, _s, _v = np.linalg.svd(_q - _q.mean(0)); NK = _v[2] * np.sign(_v[2][1])
ek = lambda eksen, der: Ro.from_rotvec(np.radians(der) * birim(np.asarray(eksen, float)))
def poz(kal=0., sup=0., bur=0., dir=0., bil=0., kap=(0, 0, 0, 0), kiv=(0, 0, 0), kiv4=None, bilk=0., yel=(1., 1., 1., 1.), onb=0., bas=(0., 0.), govde_don=None, kivb=None):
    """kal: kol kalkar (+), sup: geriye süpürme (+), bur: kendi ekseninde burulma (+ ön kenar yukarı), dir: dirsek katlanır, bil: bilek katlanır, kap: parmakların bilekte geriye dönüşü (p1..p4),
    kiv: parmak kemiklerinin (a,b,c) sırta doğru kıvrılması, kivb: parmak kemiklerinin düzlem içi dönüşü [(b,c)]*4, onb: ön kolun burulması, bilk: bileğin sırta kırılması. Derece. + dönüş düzlemde = geriye."""
    G = {}  # genel dönüşler
    R = ek([0, 0, 1], kal) * ek([0, 1, 0], -sup); d = R.apply(DIN['kol_r']); R = ek(d, -bur) * R; G['kol_r'] = R
    N = R.apply(NK); R1 = ek(N, dir) * R; d = R1.apply(DIN['onkol_r']); R1 = ek(d, -onb) * R1; G['onkol_r'] = R1  # +dirsek: bilek öne-içe gelir
    N = R1.apply(NK); R2 = ek(N, -bil) * R1; S = birim(np.cross(R2.apply(DIN['onkol_r']), N)); R2 = ek(S, bilk) * R2; G['bilek_r'] = R2
    for i, p in enumerate(('p1', 'p2', 'p3', 'p4')):
        N = R2.apply(NK); Q = ek(N, -kap[i]) * R2; kb = (0, 0) if kivb is None else kivb[i]
        for j, h in enumerate('abc'):
            if j: Q = ek(Q.apply(NK), -kb[j - 1]) * Q
            dq = Q.apply(DIN[f'{p}{h}_r']); S = birim(np.cross(dq, Q.apply(NK))); Q = ek(S, kiv[j] * yel[i]) * Q; G[f'{p}{h}_r'] = Q
    B_ = R2; d = B_.apply(DIN['basparmak_r']); N = B_.apply(NK); B_ = ek(N, -bas[0]) * B_; S = birim(np.cross(B_.apply(DIN['basparmak_r']), N)); G['basparmak_r'] = ek(S, bas[1]) * B_
    Y = {}
    for k in KEM: a = AD[ANA[NO[k]]]; Y[k] = (G[a].inv() * G[k] if a in G else G[k])
    return Y
def cer(d, n): d = birim(np.asarray(d, float)); n = np.asarray(n, float); n = birim(n - d * (n @ d)); return np.stack([d, n, np.cross(d, n)], 1)
def cerceveden(H):
    """Genel çerçevelerden poz: H[kemik] = (yön, sırt normali)."""
    G = {k: Ro.from_matrix(cer(*H[k]) @ cer(DIN[k], NK).T) for k in KEM if k in H}; Y = {}
    from scipy.spatial.transform import Slerp
    if 'bilek_r' not in H: G['bilek_r'] = Slerp([0, 1], Ro.concatenate([G['onkol_r'], G['p4a_r']]))(.88)  # bilek, dördüncü parmakla birlikte döner
    for k in KEM: q = AD[ANA[NO[k]]]; Y[k] = G[q].inv() * G[k] if q in G else G[k]
    return Y
def tunek(ac=1.):
    """Tünek: kol böğre yatar, bilek önde, parmaklar demet halinde geriye, sırt yüzü dışa-yukarı bakar."""
    N0 = (.60, .80, .0); H = {'kol_r': ((.165, .035, .985), N0), 'onkol_r': ((.085, -.205, -.975), N0)}
    y = dict(p1=((.085, .050, 1), (-.115, .030, 1), (-.215, -.02, 1)), p2=((.062, .075, 1), (-.105, .030, 1), (-.215, -.02, 1)), p3=((.037, .100, 1), (-.095, .030, 1), (-.215, -.02, 1)), p4=((.010, .125, 1), (-.085, .030, 1), (-.215, -.025, 1)))
    for p, L in y.items():
        for h, d in zip('abc', L): H[f'{p}{h}_r'] = (d, (.62, .78, 0) if h != 'c' else (.52, .85, 0))
    H['basparmak_r'] = ((.30, .28, -.91), (.45, .86, .1)); return cerceveden(H)
def dunya(Y, ek_=None):
    """Bütün kemiklerin poz matrisi (dinlenmeye göre): x' = R x + t. ek_: gövde kemiklerinin yerel dönüşleri."""
    R, T = np.tile(np.eye(3), (len(AD), 1, 1)), np.zeros((len(AD), 3)); J = np.zeros((len(AD), 3)); L = {**{k: v for k, v in (ek_ or {}).items()}, **Y}
    for i, a in enumerate(AD):
        p = np.array(D['kemik'][i]['p'], float); r = L[a].as_matrix() if a in L else np.eye(3)
        if ANA[i] < 0: R[i] = r; J[i] = p
        else: j = ANA[i]; R[i] = R[j] @ r; J[i] = J[j] + R[j] @ (p - np.array(D['kemik'][j]['p'], float))
        T[i] = J[i] - R[i] @ p
    return R, T, J
def hareket_pozlari(yol=B + 'hareket_pozlar.json'):
    """Oyunun hareket modülünden çıkan gerçek pozlar: ad -> (R, T, J)."""
    O = json.load(open(yol))['poz']; S = {}
    for a, q in O.items():
        Q = np.array(q['q']).reshape(-1, 4); t = np.array(q['t']).reshape(-1, 3); r = Ro.from_quat(Q).as_matrix(); n = len(AD); R, T, J = np.zeros((n, 3, 3)), np.zeros((n, 3)), np.zeros((n, 3))
        for i in range(n):
            p = np.array(D['kemik'][i]['p'], float)
            if ANA[i] < 0: R[i] = r[i]; J[i] = p + t[i]
            else: j = ANA[i]; R[i] = R[j] @ r[i]; J[i] = J[j] + R[j] @ (p - np.array(D['kemik'][j]['p'], float) + t[i])
            T[i] = J[i] - R[i] @ p
        S[a] = (R, T, J)
    return S
def karis(Y0, Y1, t):
    """İki poz arasında küresel ara değer."""
    from scipy.spatial.transform import Slerp
    return {k: Slerp([0, 1], Ro.concatenate([Y0[k], Y1[k]]))(t) for k in Y0}
POZ = {
    'suzulus': poz(),
    'inis': poz(kal=35, sup=-3, bur=4, dir=-6, bil=-3, kap=(-3, -1, 1, 3), kiv=(4, 8, 10), bilk=3, yel=(1, 1.05, .95, .8)),   # aşağı vuruş: kanat yukarıda, parmak uçları havayla yukarı kıvrık
    'cikis': poz(kal=2, sup=14, bur=-6, dir=66, bil=40, kap=(42, 24, 8, -8), kiv=(-3, -6, -8), bilk=-6, kivb=((-4, -3), (0, -3), (1, -1), (1, 0))),  # yukarı vuruş: %60 katlı
    'dalis': poz(kal=-6, sup=40, bur=3, dir=72, bil=50, kap=(48, 30, 12, -5), kiv=(-1, -3, -4), bilk=0, kivb=((-6, -5), (0, -4), (2, -2), (1, 0))),
    'tunek': tunek(),
}
def yaz():
    json.dump(dict(aciklama='sag kanat; yerel donusler xyzw; dinlenme = birim. sol kanat: (x,-y,-z,w)', poz={a: {k: [round(float(x), 5) for x in q.as_quat()] for k, q in Y.items()} for a, Y in POZ.items()}), open(B + 'pozlar.json', 'w'), indent=1)
if __name__ == '__main__':
    import cv2; yaz(); im = np.full((1000, 1750, 3), 235, np.uint8); o = 24
    for i, (a, Y) in enumerate(POZ.items()):
        R, T, J = dunya(Y); g = lambda k: R[NO[k]] @ UC[k[:2] + '_r'] + T[NO[k]] if k[2] == 'c' else J[NO[k]]
        for f in range(3):  # üst, arka, yan
            cx, cy = 60 + i * 345, (120, 500, 800)[f]; pr = lambda p: np.round(np.array([[cx + p[0] * o, cy + p[2] * o], [cx + p[0] * o, cy - p[1] * o], [cx + 100 + p[2] * o, cy - p[1] * o]][f]) * 16).astype(int)
            K = KESIT
            if f == 0: cv2.fillPoly(im, [np.array([pr((k[2], 0, k[0])) for k in K] + [pr((-k[2], 0, k[0])) for k in K][::-1])], (190, 200, 225), cv2.LINE_AA, 4)
            elif f == 2: cv2.fillPoly(im, [np.array([pr((0, k[1] + k[3], k[0])) for k in K] + [pr((0, k[1] - k[4], k[0])) for k in K][::-1])], (190, 200, 225), cv2.LINE_AA, 4)
            else: t = np.linspace(0, 6.3, 40); cv2.fillPoly(im, [np.array([pr((.98 * np.cos(x), .1 + np.sin(x), 0)) for x in t])], (190, 200, 225), cv2.LINE_AA, 4)
            cv2.polylines(im, [np.array([pr(J[NO[k]]) for k in ('kol_r', 'onkol_r', 'bilek_r')])], False, (20, 20, 20), 3, cv2.LINE_AA, 4)
            for p, c in zip(('p1', 'p2', 'p3', 'p4'), ((0, 0, 220), (0, 120, 220), (0, 160, 0), (220, 60, 0))): cv2.polylines(im, [np.array([pr(J[NO['bilek_r']]), pr(J[NO[p + 'b_r']]), pr(J[NO[p + 'c_r']]), pr(R[NO[p + 'c_r']] @ UC[p + '_r'] + T[NO[p + 'c_r']])])], False, c, 2, cv2.LINE_AA, 4)
            k = NO['basparmak_r']; cv2.line(im, tuple(pr(J[k])), tuple(pr(R[k] @ UC['basparmak_r'] + T[k])), (160, 0, 160), 2, cv2.LINE_AA, 4)
        cv2.putText(im, a, (cx - 40, 25), 0, .6, (0, 0, 0), 1)
        if a == 'tunek':
            ang = lambda k: np.degrees(Y[k].magnitude()).round(0); print({k: ang(k) for k in KEM}); print({k: J[NO[k]].round(2).tolist() for k in ('onkol_r', 'bilek_r', 'p1b_r', 'p1c_r', 'p4b_r', 'p4c_r')}, (R[NO['p1c_r']] @ UC['p1_r'] + T[NO['p1c_r']]).round(2), (R[NO['p4c_r']] @ UC['p4_r'] + T[NO['p4c_r']]).round(2))
    cv2.imwrite(B + 'd_poz.png', im); print('NK', NK.round(3))
