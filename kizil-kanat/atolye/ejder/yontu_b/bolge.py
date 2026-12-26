"""Hızlı deneme: ağın bir dilimine fırça uygula, hemen bak. python bolge.py kafa|govde|arka|kuyruk|on cikti.png acilar [en]"""
import sys; from alet import *; import firca as fr, hizli
ne, cik, ac = sys.argv[1:4]; en = int(sys.argv[4]) if len(sys.argv) > 4 else 800; ek = sys.argv[5:]
Z = dict(kafa=(-8, -5.2), boyun=(-6.6, -2.4), govde=(-3.4, 3.4), arka=(.6, 4.2), on=(-2.9, .4), kuyruk=(2.2, 11.4))[ne]
d = np.load('_bir.npz'); V, F = d['v'], d['f']; k = (V[F[:, 0], 2] > Z[0]) & (V[F[:, 0], 2] < Z[1]); V, F = sadelestir(V, F[k]); y = Yontu(V, F); y.gevset(2); y.taubin(10 if ne != 'kafa' else 4); y.ger(3, .5); y.tazele(); sure('kesit', len(V))
if ne != 'kafa' and '--sik' in ek:
    ek.remove('--sik'); govde = y.V[:, 2] > -6.32; faz, u, z = fr.karin_alani(y.V); f = (faz + .42 * np.clip(u, 0, 1.3) ** 2.2) % 1; k = govde & (u < 1.15) & (z < 9.5) & (y.N[:, 1] < .55); hd = np.full(len(y.V), .02); hd[k] = np.where(np.minimum(f[k], 1 - f[k]) < .22, .0062, .0095); hd[(y.V[:, 1] < -2.35)] = .0062; y.sik(hd, 1); y.gevset(2); y.tazele()
g = y.V[:, 2] > -6.32
if ne != 'kafa': fr.govde_firca(y); y.norm(); fr.bacak_firca(y); y.tazele(); fr.karin(y, g); y.norm(); fr.levha_dip(y, g); y.norm()
if ne in ('kafa', 'boyun'):
    if ne == 'kafa': fr.govde_firca(y); y.norm(); fr.karin(y, g); y.norm(); fr.levha_dip(y, g); y.norm()
    fr.kafa_firca(y)
sure('fırça'); V2, F2, _ = aynala(y.V, y.F); p = dict(np.load('parca_k.npz')); f = p['f']; zf = p['v'][f[:, 0], 2]; p['f'] = f[(zf > Z[0]) & (zf < Z[1])]; np.savez('_parca_kes.npz', v=p['v'], f=p['f']); hizli.ciz(cik, ac, [dict(v=V2, f=F2), '_parca_kes.npz'], en, .6, 2, False, ek); sure('bakış')
