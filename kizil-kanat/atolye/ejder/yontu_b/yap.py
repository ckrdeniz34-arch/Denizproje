"""Ejderhanın gövdesini baştan kurar: hacim -> ağ -> fırça -> alanlar -> parçalar -> sayfalar.
python yap.py            : hepsi (govde.npz, parca.npz, son1-3.png)
python yap.py yontu|alan|parca|sayfa : yalnız o adımdan sonrası (ara kayıtlar _bir.npz, _yontu.npz)"""
import sys, os, subprocess, numpy as np
from alet import *
import govde as gv, kafa as kf, firca as fr, alan as al, birlestir as bi, tam, parca as pr, renk as rk
ADIM = ['taban', 'yontu', 'alan', 'parca', 'sayfa']; KABA = '--kaba' in sys.argv; A_ = [a for a in sys.argv[1:] if a in ADIM]; bas = ADIM.index(A_[0]) if A_ else 0; K = KOK + '/' + ('_k_' if KABA else '')
def izler(y):
    """bakışımı bozan küçük izler: solda ve sağda birkaç eski yara (yalnız konum değişir)"""
    V0, N0 = y.V.copy(), y.N; c = fr.Cizim(y); S = {}
    def yara(P, r, h): y.vur(P, r, h, lambda u: np.exp(-(u / .42) ** 2) - 1.55 * np.exp(-(u / .15) ** 2) * (1 - u * u), (.4, .5))  # kabarmış, ortası ince oluklu eski yara
    y._isin = None
    for d in (0, .085, .165): yara(c.g([(-3.80 + d, 52 + 60 * d), (-3.58 + d, 70), (-3.42 + d, 92 - 30 * d), (-3.36 + d, 108 - 30 * d)]), .050, .0060)
    for d in (0, .075): yara(c.k(fr.UYLUK, [(.10 + d, 60), (.24 + d, 74), (.38 + d, 90), (.48 + d, 104)]), .050, .0060)
    yara(c.yan([(-7.215, 1.885), (-7.140, 1.835), (-7.070, 1.765), (-7.030, 1.705)]), .019, .0042); sag = y.V.copy(); y.V = V0.copy()
    for d in (0, .10, .19): yara(c.g([(.02 + d, 66), (.20 + d, 80), (.34 + d, 96), (.42 + d, 110)]), .052, .0065)
    yara(c.k(fr.USTKOL, [(.10, 60), (.30, 72), (.50, 82), (.64, 86)]), .046, .0055); yara(c.yan([(-6.955, 2.095), (-6.885, 2.015), (-6.84, 1.93), (-6.82, 1.86)]), .021, .0040)
    for d in (0, .10): yara(c.g([(4.45 + d, 48), (4.62 + d, 64), (4.76 + d, 84), (4.82 + d, 98)]), .048, .0055)
    sol = y.V.copy(); y.V = sag; return sag, sol
if bas <= 0: V, F = bi.bir(.034, .012) if KABA else bi.bir(); np.savez(K + '_bir.npz', v=V, f=F); sure('TABAN bitti')
if bas <= 1: y = tam.yontu(KABA, K + '_bir.npz'); np.savez(K + '_yontu.npz', v=y.V, f=y.F, ku=y.karin_u, kf=y.karin_f, kk=y.karin_ke); sure('YONTU bitti', len(y.V))
if bas <= 3:
    d = np.load(K + '_yontu.npz'); y = Yontu(d['v'], d['f']); y.karin_u, y.karin_f, y.karin_ke = d['ku'], d['kf'], d['kk']
if bas <= 2:
    a = al.alanlar(y); r = rk.deri_rengi(y, a); sag, sol = izler(y); V, F, k = aynala(y.V, y.F); V[len(sag):] = sol[k] * [-1, 1, 1]; b = al.aynala_alan(a, k); b['renk'] = np.concatenate([r, r[k]]); b['puruz'] = np.where(b['tip'] == 2, .35, .62).astype(np.float32); kaydet(K + 'govde.npz', V, F, tur='govde', **b); np.savez(K + '_alan.npz', **a); sure('GÖVDE yazıldı', len(V), len(F))
    E, _, c = kenarlar(F); print('kenar paylaşımı', np.bincount(c).tolist(), 'ağırlık toplamı', float(b['ka'].sum(1).min()), float(b['ka'].sum(1).max()), 'tür', np.bincount(b['tip']).tolist(), 'boyut', b['boyut'].min(), b['boyut'].max())
if bas <= 3:
    a = np.load(K + '_alan.npz'); m = y.orta & (y.V[:, 1] > gv.merkez(y.V[:, 2])); Vm, kb, ka = y.V[m], a['kb'][m], a['ka'][m]; o = np.argsort(Vm[:, 2]); Vm, kb, ka = Vm[o], kb[o], ka[o]; zz = np.linspace(-6.4, 11.3, 1200); i = np.searchsorted(Vm[:, 2], zz); top = np.array([Vm[max(0, q - 6):q + 6, 1].min() for q in i]); ustu = lambda z: np.interp(z, zz, top)
    def agir(P): j = np.clip(np.searchsorted(Vm[:, 2], P[:, 2]), 0, len(Vm) - 1); return kb[j], ka[j]
    p = pr.Parca(); pr.bas_parcalari(p); pr.ayak_parcalari(p); pr.sirt(p, ustu, agir); pr.kuyruk_yaprak(p); pr.dil(p); q = p.birles(); q['renk'] = rk.parca_rengi(q); q['puruz'] = np.select([q['tip'] == 15, q['tip'] == 12, q['tip'] == 14], [.12, .30, .35], .50); v, f = q.pop('v'), q.pop('f'); kaydet(K + 'parca.npz', v, f, tur='govde', **{k: x.astype(np.float32) if x.dtype.kind == 'f' else x.astype(np.int32) for k, x in q.items()}); sure('PARÇA yazıldı', len(v), len(f), 'diş', len(pr.UST_DIS) * 2 + len(pr.ALT_DIS) * 2)
if bas <= 4 and not KABA:
    P = '/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python'; Z = '/home/user/Denizproje/kizil-kanat/atolye/'; G = [K + 'govde.npz', K + 'parca.npz']
    for ad, ac, kil in (('son1', 'arka,arkayan,yan,on,ust,alt', 1), ('son2', 'kafa,kafayan,kafaarka,bacak,pence,kuyruk', 1), ('son3', 'arka,arkayan,yan,on,kafa,kafayan', 0)): subprocess.run(([] if os.environ.get('EJ_K') else [Z + 'sira.sh']) + [P, Z + 'ejder/bak.py', K + ad + '.png', ac, *G, '--en', '960', '--ornek', '24'] + (['--kil'] if kil else []), stdout=subprocess.DEVNULL); sure(ad)
