"""Gövdeyle birleştirme ve bak.py için yoğun sağ kanat: kol_yuksek.npz (kol, parmak, pençe) ve zar_yuksek.npz (zar). Köşe rengi doğrusal; 'kalin' = ışık geçirgenliği."""
import pickle; from zar import *
import deri as DE
from vekil import birlestir
def zar_yaz(adim=2):
    R = np.load(B + 'zar_harita.npz'); H = np.load(B + 'yuzey.npz')['H']; k = adim * SS; al = lambda a: cv2.resize(f32(a), (W_ // k, H_ // k), interpolation=cv2.INTER_AREA); ic = R['ic'][k // 2::k, k // 2::k][:H_ // k, :W_ // k]; X, Z, Hm = al(XM), al(ZM), al(yukari(H)); gz, gx = np.gradient(Hm, k / M); n = np.stack([-gx, np.ones_like(gx), -gz], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    V = np.stack([X, Hm, Z], -1) + n * al(R['H'])[..., None]; C = np.stack([al(R['renk'][..., i]) for i in range(3)], -1) * (.35 + .65 * al(R['ao'])[..., None]); T = al(np.exp(-f32(R['tau']))); a = np.arange(ic.size).reshape(ic.shape); q = ic[:-1, :-1] & ic[1:, :-1] & ic[:-1, 1:] & ic[1:, 1:]; p, r, s, t = a[:-1, :-1][q], a[:-1, 1:][q], a[1:, :-1][q], a[1:, 1:][q]; F = np.concatenate([np.stack([p, s, r], 1), np.stack([r, s, t], 1)]); u, i = np.unique(F, return_inverse=True)
    np.savez_compressed(B + 'zar_yuksek.npz', v=f32(V.reshape(-1, 3)[u]), f=i.reshape(-1, 3).astype(np.int32), renk=f32(C.reshape(-1, 3)[u]), puruz=al(R['puruz']).ravel()[u], kalin=.6 * T.ravel()[u], tur='zar'); print('zar', len(F))
def kol_yaz(adim=2):
    L = pickle.load(open(B + 'deri.pkl', 'rb')); P_ = []; C = []; U = []
    for _, yan, q in L: g = lambda A: np.concatenate([A[::adim], A[-1:]])[:, np.r_[0:A.shape[1] - 1:adim, A.shape[1] - 1]]; v, f = DE.ag(dict(Xd=g(q['Xd']))); P_.append((v, f[:, ::-1] if yan == 0 else f)); C.append((g(q['renk']) * (.35 + .65 * g(q['ao'])[..., None])).reshape(-1, 3)); U.append(g(q['puruz']).ravel())
    v, f = birlestir(P_); np.savez_compressed(B + 'kol_yuksek.npz', v=f32(v), f=f.astype(np.int32), renk=f32(np.concatenate(C)), puruz=f32(np.concatenate(U)), tur='govde'); print('kol', len(f))
if __name__ == '__main__': zar_yaz(); kol_yaz()
