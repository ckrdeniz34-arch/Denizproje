"""Gövde ve baş hacimlerini ağa çevirip boyunda diker. python birlestir.py [gövde h] [baş h]"""
import sys; from alet import *; import govde as gv, kafa as kf
ZK = -5.96
def bir(hg=.0126, hk=.0046):
    V, F = yuzey(gv.govde_hacmi(), hg, gv.PEN(ZK - .12)); V, F = en_buyuk(V, F); y = Yontu(V, F); y.gevset(5); y.taubin(2); y.sik(np.where(y.V[:, 2] < ZK + .5, .0042 + .045 * np.maximum(np.abs(y.V[:, 2] - ZK) - .03, 0), .03), 2); y.gevset(3); Vb, Fb = kes(y.V, y.F, ZK + .003, 1); sure('gövde', len(Vb), len(Fb))
    V, F = yuzey(kf.kafa_hacmi(), hk, [(-7.95, ZK + .12, .62, 1.0, 2.55)]); V, F = en_buyuk(V, F); y = Yontu(V, F); y.gevset(5); y.taubin(2); y.yumusat(10, .5, maske=np.maximum(kay(-7.86, -7.90, y.V[:, 2]), kay(-7.735, -7.76, y.V[:, 2]) * (y.V[:, 1] < 1.57))); Vk, Fk = kes(y.V, y.F, ZK - .003, -1); sure('baş', len(Vk), len(Fk))
    V, F = dik(Vk, Fk, Vb, Fb, ZK); y = Yontu(V, F); y.gevset(4); y.yumusat(4, .5, kay(.04, .010, np.abs(V[:, 2] - ZK))); y.gevset(2); sure('dikildi', len(V), len(F)); return y.V, y.F
if __name__ == '__main__':
    a = [float(x) for x in sys.argv[1:]] or [.0126, .0046]; V, F = bir(*a); np.savez('_bir.npz', v=V, f=F); y = Yontu(V, F); m = kay(.05, .015, np.abs(V[:, 2] - ZK)); y.gevset(3); y.yumusat(3, .5, m)
    V2, F2, _ = aynala(y.V, y.F); kaydet('b1.npz', V2, F2); E, _, c = kenarlar(F2); sure('kayıt', len(V2), len(F2), 'kenar', np.bincount(c))
