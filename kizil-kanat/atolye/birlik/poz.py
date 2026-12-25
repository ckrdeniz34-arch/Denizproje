"""Hareket kurma: 20 kemikli insan iskeletinde kaynak klip (CC0) ya da ters kinematikle elle poz. Oyun uzayı (ileri -Z, sağ +X).
h = Har.kaynak('sprint') ya da Har.bos(kare); h.kol('r', hedef, dirsek, cerceve='gogus'); h.bacak('l', hedef); h.gov(yaw, egim, yan); h.bas(...); -> h.L (kare, 20, 4) yerel dönüşler, h.k (kare, 3) kök kayması
Açılar derece: yaw sağa +, egim öne +, yan sağa +. Diziler kare başına ya da sabit."""
from ortak import *
import rig
from govde import Govde, AD, ID, ANA, oy
R3 = lambda yaw, egim=0, yan=0: qmul(qeks((0, 1, 0), -np.radians(yaw)), qmul(qeks((1, 0, 0), -np.radians(egim)), qeks((0, 0, 1), -np.radians(yan))))
BEL = ['spine_01', 'spine_02', 'spine_03']
def anahtar(n, t, v, dongu=False):
    """t: 0..1 zamanlar, v: değerler (k, d) -> (n, d) yumuşak eğri"""
    from scipy.interpolate import CubicSpline, PchipInterpolator
    t = np.asarray(t, float); v = np.asarray(v, float); x = np.linspace(0, 1, n)
    if dongu:
        if t[-1] < 1: t = np.append(t, 1 + t[0]); v = np.concatenate([v, v[:1]])
        return CubicSpline(t, v, bc_type='periodic')(np.where(x < t[0], x + 1, x))
    return PchipInterpolator(t, v)(x)
class Har:
    G = None
    def __init__(s, L, k): s.L, s.k, s.n = qnorm(L), np.asarray(k, float), len(L); s.ek = None; Har.G = Har.G or Govde(); s.J = Har.G.J
    @classmethod
    def bos(c, n): return c(np.tile([0, 0, 0, 1.], (n, 20, 1)), np.zeros((n, 3)))
    @classmethod
    def kaynak(c, ad, bas=0, son=None, yerinde=True, adim=1):
        G = c.G = c.G or Govde(); isk = G.isk; Q, P = isk.k.clip(ad); Q, P = Q[bas:son:adim], P[bas:son:adim]; RQ, RP = isk.poz(Q, P); D = rig.qmul(RQ, rig.qinv(np.array(isk.B)))[:, [isk.id(a) for a in AD]] * [-1, 1, -1, 1]; k = oy(RP[:, 0]) - G.J[0]
        if yerinde: k = k * [0, 1, 0] + (k - k[:1]) * [1, 0, 1] * 0
        L = np.zeros_like(D)
        for i, p in enumerate(ANA): L[:, i] = D[:, i] if p < 0 else qmul(qinv(D[:, p]), D[:, i])
        return c(L, k)
    def fk(s, son=20):
        Q, P = np.zeros((s.n, 20, 4)), np.zeros((s.n, 20, 3))
        for i, p in enumerate(ANA):
            if p < 0: Q[:, i] = s.L[:, i]; P[:, i] = s.J[i] + s.k
            else: Q[:, i] = qmul(Q[:, p], s.L[:, i]); P[:, i] = P[:, p] + qrot(Q[:, p], s.J[i] - s.J[p])
        return Q, P
    d3 = lambda s, v: np.broadcast_to(np.asarray(v, float), (s.n, 3))
    d1 = lambda s, v: np.broadcast_to(np.asarray(v, float), (s.n,))
    def _yerel(s, i, Qi, Q): p = ANA[i]; s.L[:, i] = qnorm(qmul(qinv(Q[:, p]), Qi) if p >= 0 else Qi)
    def don(s, ad, yaw=0, egim=0, yan=0, once=False): """kemiği ebeveyninin çerçevesinde döndür (var olan dönüşün üstüne)"""; i = ID[ad]; r = R3(s.d1(yaw), s.d1(egim), s.d1(yan)); s.L[:, i] = qnorm(qmul(s.L[:, i], r) if once else qmul(r, s.L[:, i])); return s
    def gov(s, yaw=0, egim=0, yan=0, pay=(.34, .33, .33)): [s.don(b, s.d1(yaw) * w, s.d1(egim) * w, s.d1(yan) * w) for b, w in zip(BEL, pay)]; return s
    def bas(s, yaw=0, egim=0, yan=0): s.don('neck', s.d1(yaw) * .4, s.d1(egim) * .4, s.d1(yan) * .4); return s.don('head', s.d1(yaw) * .6, s.d1(egim) * .6, s.d1(yan) * .6)
    def basdunya(s, yaw=0, egim=0, yan=0, pay=.6):
        """başı dünya yönüne çevir (gövdeden bağımsız)"""
        Q, _ = s.fk(); h = R3(s.d1(yaw), s.d1(egim), s.d1(yan)); b = qslerp(Q[:, 3], h, 1 - pay); s._yerel(4, b, Q); Q, _ = s.fk(); s._yerel(5, h, Q); return s
    def duz(s, *adlar): """kemikleri dinlenmeye getir"""; [s.L.__setitem__((slice(None), ID[a]), [0, 0, 0, 1.]) for a in adlar]; return s
    def _iki(s, a, b, c, hedef, kutup, h0):
        """a-b-c zinciri: c hedefe, b kutup yönüne. -> Qa, Qb (dünya)"""
        Q, P = s.fk(); A = P[:, a]; L1, L2 = np.linalg.norm(s.J[b] - s.J[a]), np.linalg.norm(s.J[c] - s.J[b]); d = hedef - A; D = np.linalg.norm(d, axis=1); D2 = np.clip(D, abs(L1 - L2) * 1.03, (L1 + L2) * .997); u = d / np.maximum(D, 1e-9)[:, None]; k = kutup - u * (kutup * u).sum(1, keepdims=True); k = birim(k); ca = np.clip((L1 ** 2 + D2 ** 2 - L2 ** 2) / (2 * L1 * D2), -1, 1); E = A + u * (L1 * ca)[:, None] + k * (L1 * np.sqrt(1 - ca ** 2))[:, None]; C = A + u * D2[:, None]
        M = lambda x, h: (lambda x, h: np.stack([x, h, np.cross(x, h)], -1))(birim(x), birim(h - birim(x) * (h * birim(x)).sum(-1, keepdims=True))); u0, v0 = s.J[b] - s.J[a], s.J[c] - s.J[b]; un, vn = E - A, C - E; h = np.cross(un, vn); kucuk = np.linalg.norm(h, axis=1) < 1e-5; h = np.where(kucuk[:, None], np.cross(un, un - k), h); Ra = M(un, h) @ M(u0, h0).T; Rb = M(vn, h) @ M(v0, h0).T; return qden(Ra), qden(Rb), Q
    def kol(s, y, hedef, dirsek=None, cerceve='gogus', sap=None, omuz=None, el=None, sapc=None):
        """bileği hedefe götür. cerceve 'gogus': hedef göğsün dinlenme uzayında (göğüsle birlikte döner), 'dunya': birim uzayında. sap: eldeki sapın dünya yönü (ya da göğüs çerçevesinde), omuz: köprücük kaldırma derecesi"""
        i = [ID[a + '_' + y] for a in ('clavicle', 'upperarm', 'lowerarm', 'hand')]; sg = 1 if y == 'r' else -1; hedef = s.d3(hedef); dirsek = s.d3((sg * .55, -.55, .65) if dirsek is None else dirsek); s.L[:, i[0]] = [0, 0, 0, 1.]; Q, P = s.fk(); gog = lambda v, nokta: (P[:, 3] + qrot(Q[:, 3], v - s.J[3])) if nokta else qrot(Q[:, 3], v)
        H = gog(hedef, True) if cerceve == 'gogus' else hedef; K = gog(dirsek, False) if cerceve == 'gogus' else dirsek; r = birim(H - P[:, i[1]]); r_ = qrot(qinv(Q[:, 3]), r); kal = np.clip(r_[:, 1] + .15, 0, 1) * 26 if omuz is None else s.d1(omuz); on = np.clip(-r_[:, 2], -.3, 1) * 12; s.L[:, i[0]] = R3(-sg * on, 0, -sg * kal); u0 = s.J[i[2]] - s.J[i[1]]; v0 = s.J[i[3]] - s.J[i[2]]; Qa, Qb, Q = s._iki(i[1], i[2], i[3], H, K, np.cross(u0, v0)); s._yerel(i[1], Qa, Q); Q, _ = s.fk(); s._yerel(i[2], Qb, Q); s.L[:, i[3]] = [0, 0, 0, 1.]
        if sap is not None:
            Q, P = s.fk(); a = s.d3(sap); a = birim(qrot(Q[:, 3], a) if (sapc or cerceve) == 'gogus' else a); e = Har.G.avuc[y][2]; e = e * np.sign(e[1]); sm = qrot(Q[:, i[3]], np.broadcast_to(e, (s.n, 3))); q = np.array([qarasi(x, z) for x, z in zip(sm, a)]); s._yerel(i[3], qmul(q, Q[:, i[3]]), Q)
        if el is not None: s.L[:, i[3]] = qnorm(qmul(s.L[:, i[3]], R3(*[s.d1(x) for x in el])))
        return s
    def bacak(s, y, hedef, diz=None, ayak=(0, 0)):
        """ayak bileği hedefe (dünya; dinlenmedeki bilek yerine göre KAYMA değil, mutlak). ayak: (yaw, burun aşağı +) derece"""
        i = [ID[a + '_' + y] for a in ('thigh', 'calf', 'foot')]; sg = 1 if y == 'r' else -1; yw = s.d1(ayak[0]); diz = s.d3(np.stack([np.sin(np.radians(yw)) + sg * .12, 0 * yw, -np.cos(np.radians(yw))], 1) if diz is None else diz); Qa, Qb, Q = s._iki(i[0], i[1], i[2], s.d3(hedef), diz, A3(-1, 0, 0)); s._yerel(i[0], Qa, Q); Q, _ = s.fk(); s._yerel(i[1], Qb, Q); Q, _ = s.fk(); s._yerel(i[2], R3(yw, s.d1(ayak[1])), Q); return s
    def kok(s, x=0, y=0, z=0, yaw=None, egim=0, yan=0):
        s.k = s.k + np.stack([s.d1(x), s.d1(y), s.d1(z)], 1)
        if yaw is not None: s.L[:, 0] = qnorm(qmul(R3(s.d1(yaw), s.d1(egim), s.d1(yan)), s.L[:, 0]))
        return s
    def karis(s, o, w):
        """kemik başına ağırlıkla başka harekete geç (w: sayı, (n,) ya da {kemik: w})"""
        for i, a in enumerate(AD):
            q = w.get(a, 0) if isinstance(w, dict) else w; q = s.d1(q); s.L[:, i] = qslerp(s.L[:, i], o.L[:, i], q[:, None])
        if not isinstance(w, dict): s.k = s.k + (o.k - s.k) * s.d1(w)[:, None]
        return s
    def dongu(s, k=6):
        """döngünün son k karesini başa yumuşakça bağla"""
        for j in range(k): t = (j + 1) / k; t = t * t * (3 - 2 * t); f = s.n - k + j; s.L[f] = qslerp(s.L[f], s.L[0] if j == k - 1 else s.L[0], t); s.k[f] = s.k[f] * (1 - t) + s.k[0] * t
        return s
    def ucbirim(s, y): """yumruğun ortasının dünya yeri"""; Q, P = s.fk(); i = ID['hand_' + y]; return P[:, i] + qrot(Q[:, i], Har.G.uclar['kavra_' + y] - s.J[i])
def serit(yol, klipler, sap={}, kare=12, S=104, egim=20):
    """çöp adam şeritleri: her klip iki satır (sağ yan, ön-üst); sap: {klip: [(el, geri, ileri)]} eldeki sapı da çizer"""
    from PIL import Image, ImageDraw
    I = Image.new('RGB', (S * kare, S * 2 * len(klipler)), (236, 236, 236)); d = ImageDraw.Draw(I); e = math.radians(egim)
    for r, (ad, h) in enumerate(klipler.items()):
        Q, P = h.fk(); F = np.linspace(0, h.n - 1, kare).astype(int); o = (P[:, 0] * [1, 0, 1]).mean(0) if abs(P[-1, 0] - P[0, 0]).max() < .6 else None
        for j, f in enumerate(F):
            O = o if o is not None else P[f, 0] * [1, 0, 1]
            for v in (0, 1):
                y0 = r * 2 * S + v * S + S - 12; x0 = j * S + S / 2; m = 42; pt = (lambda p: (x0 - (p[2] - O[2]) * m, y0 - p[1] * m)) if v == 0 else (lambda p: (x0 - (p[0] - O[0]) * m, y0 - (p[1] * math.cos(e) + (p[2] - O[2]) * math.sin(e)) * m)); d.line([(j * S, y0), (j * S + S, y0)], fill=(190, 190, 190))
                for i, p in enumerate(ANA):
                    if p >= 0: d.line([pt(P[f, p]), pt(P[f, i])], fill=(200, 40, 40) if AD[i].endswith('_r') else (40, 60, 200) if AD[i].endswith('_l') else (20, 20, 20), width=2)
                hd = P[f, 5] + qrot(Q[f, 5], A3(0, .11, -.02)); q = pt(hd); d.ellipse([q[0] - 4, q[1] - 5, q[0] + 4, q[1] + 5], outline=(20, 20, 20)); q2 = pt(hd + qrot(Q[f, 5], A3(0, 0, -.16))); d.line([q, q2], fill=(230, 140, 0), width=2)
                for y in 'lr':
                    fo = P[f, ID['foot_' + y]]; d.line([pt(fo), pt(fo + qrot(Q[f, ID['foot_' + y]], A3(.03 if y == 'r' else -.03, -.055, -.16)))], fill=(200, 40, 40) if y == 'r' else (40, 60, 200), width=2)
                for y, g, u in sap.get(ad, []): i = ID['hand_' + y]; e_ = Har.G.avuc[y][2]; e_ = e_ * np.sign(e_[1]); c = P[f, i] + qrot(Q[f, i], Har.G.uclar['kavra_' + y] - h.J[i]); a = qrot(Q[f, i], e_); d.line([pt(c - a * g), pt(c + a * u)], fill=(120, 80, 30), width=2)
            d.text((j * S + 2, r * 2 * S + 1), f'{ad if j == 0 else ""} {f}', fill=(0, 0, 0))
    I.save(yol)
