"""Yalnız ağırlıkları yeniden oturtur ve kanat.npz'ye yazar (doku ve ağ aynı kalır)."""
import pickle, numpy as np, time; from ortak import *
import agirlik as AG
h = pickle.load(open(B + 'ag_ham.pkl', 'rb')); d = dict(np.load(B + 'kanat.npz')); X, F = h['X'], h['F']; sert = [({AG.KB[k]: float(w) for k, w in enumerate(r) if w > 0} if s else None) for r, s in zip(h['W'], h['sert'])]
t = time.time(); W, b = AG.oturt(X, F, sert, h['pan'], kenar=h['H']['p4g'][1]); print(round(time.time() - t, 1), 's'); h['W'] = W; nt, nz = len(h['tv']), len(X); ek = d['v'][nt + nz:]; ei = np.concatenate([np.repeat(h['H'][a][1], 2) for a in ('p1p2', 'p2p3', 'p3p4', 'p4g', 'on')]); assert len(ei) == len(ek) and np.abs(X[ei][:, [0, 2]] - ek[:, [0, 2]]).max() < .02
kb, ka = AG.dortle(np.concatenate([h['tw'], W, W[ei]])); d['kb'], d['ka'] = kb, ka; np.savez(B + 'kanat.npz', **d); pickle.dump(h, open(B + 'ag_ham.pkl', 'wb')); print('yazıldı')
