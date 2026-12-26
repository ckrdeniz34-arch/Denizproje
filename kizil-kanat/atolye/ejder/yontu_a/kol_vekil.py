"""Yalnız önizleme: kanat kolu ve derisi yerine kaba vekiller (kanat işini başkası yapıyor)."""
import numpy as np, json
from kur import EK, UC, V, bir
from parca import egri, cerceve, halkalar
VV, FF, n = [], [], 0
for s, S in ((1, 'r'), (-1, 'l')):
    def tup(P, R, us=1):
        global n
        P = np.array(P); C, t, u, L = egri(P, 40); N, B = cerceve(t, V(0, 1, .1)); fi = np.linspace(0, 2 * np.pi, 28, endpoint=False); r = np.interp(u, np.linspace(0, 1, len(R)), R); X = C[:, None] + r[:, None, None] * (np.cos(fi)[None, :, None] * N[:, None] + np.sin(fi)[None, :, None] * B[:, None]); v, f = halkalar(X); VV.append(v); FF.append(f + n); n += len(v)
    a, b, c = EK['kol_' + S], EK['onkol_' + S], EK['bilek_' + S]; tup([a, (a + b) / 2, b], [.40, .36, .25]); tup([b, (b + c) / 2, c], [.25, .22, .15])
    for q in ('p1', 'p2', 'p3', 'p4'): tup([c, EK[q + 'b_' + S], EK[q + 'c_' + S], UC[q + '_' + S]], [.12, .09, .06, .02])
np.savez('/tmp/claude-0/s/783266936784/scratchpad/ej/form_a/kol.npz', v=np.concatenate(VV).astype(np.float32), f=np.concatenate(FF).astype(np.int32), tur='govde')
d = np.load('/tmp/claude-0/s/783266936784/scratchpad/ej/dene/kaba_zar.npz'); np.savez('/tmp/claude-0/s/783266936784/scratchpad/ej/form_a/zar.npz', v=d['v'], f=d['f'], tur='zar')
