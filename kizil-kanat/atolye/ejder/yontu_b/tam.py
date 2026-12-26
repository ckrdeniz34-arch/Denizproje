"""_bir.npz -> bütün fırçalar -> _y1.npz (yarım) ve y1.npz (bütün)"""
import sys; from alet import *; import firca as fr
GUC = .48
def yontu(kaba=False, yol=KOK + '/_bir.npz'):
    d = np.load(yol); y = Yontu(d['v'], d['f']); z = y.V[:, 2]; m = kay(-6.2, -5.9, z); y.gevset(2); y.taubin(9, maske=.25 + .75 * m); y.ger(3, .5, maske=m); y.tazele(); sure('ön yumuşatma', len(y.V)); g = y.V[:, 2] > -6.32
    if not kaba:
        faz, u, z = fr.karin_alani(y.V); f = (faz + np.interp(z, [-1, 2.5, 4], [.42, .30, .16]) * np.clip(u, 0, 1.3) ** 2.2) % 1; k = g & (u < 1.15) & (z < 9.5) & (y.N[:, 1] < .55); hd = np.full(len(y.V), .02); hd[k] = np.where(np.minimum(f[k], 1 - f[k]) < .22, .0072, .0112); hd[(y.V[:, 1] < -2.24)] = .0058; hd[y.V[:, 2] > 9.3] = .0066; y.sik(hd, 2); y.gevset(3); y.taubin(5, maske=kay(-2.0, -2.3, y.V[:, 1])); y.tazele(); sure('sıklaştı', len(y.V), len(y.F)); g = y.V[:, 2] > -6.32
    fr.govde_firca(y); y.norm(); fr.bacak_firca(y); y.norm(); fr.belirginles(y, GUC); y.tazele(); sure('gövde, bacak'); fr.karin(y, g); y.norm(); fr.levha_dip(y, g); y.norm(); fr.kafa_firca(y); y.norm(); sure('karın, dipler, baş'); return y
if __name__ == '__main__':
    y = yontu('--kaba' in sys.argv); V2, F2, _ = aynala(y.V, y.F); kaydet('y1.npz', V2, F2); np.savez('_y1.npz', v=y.V, f=y.F, ku=y.karin_u, kf=y.karin_f, kk=y.karin_ke); sure('kayıt', len(V2), len(F2))
