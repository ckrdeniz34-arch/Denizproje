"""Uzak düzeyler: aynı köşe dizisi, yeni üçgen listeleri (meshoptimizer, duzey.mjs)."""
import subprocess, numpy as np; from ortak import *
def sade(v, f, n, uv, d, hedef, kilit=None, agn=.25, aguv=.0, agk=.6):
    """Ek nitelikler: normal ve en önemli kemik ağırlıkları (eklem yerleri korunur)."""
    N = len(v); W = yogun(d['kb'], d['ka']); ek = np.concatenate([np.asarray(n, float) * 1., np.asarray(uv, float)], 1); ag = [agn] * 3 + [aguv] * 2; sec = [NO[a] for a in ('cene', 'kafa', 'on1_r', 'on2_r', 'on3_r', 'ar1_r', 'ar2_r', 'ar3_r', 'on1_l', 'on2_l', 'on3_l', 'ar1_l', 'ar2_l', 'ar3_l')]; ek = np.concatenate([ek, W[:, sec]], 1).astype('f4'); ag += [agk] * len(sec); kil = np.zeros(N, 'u1') if kilit is None else kilit.astype('u1'); kil = np.concatenate([kil, np.zeros(-N % 4, 'u1')])
    g, c = IS + 'duzey_g.bin', IS + 'duzey_c.bin'; open(g, 'wb').write(np.array([N, len(f), ek.shape[1], len(hedef), *hedef], 'u4').tobytes() + np.array(ag, 'f4').tobytes() + np.asarray(v, 'f4').tobytes() + ek.tobytes() + kil.tobytes() + np.asarray(f, 'u4').tobytes())
    print(subprocess.run(['node', K + '/duzey.mjs', g, c], check=True, capture_output=True, text=True).stdout.strip()); b = np.fromfile(c, 'u4'); L, o = [], 0
    for _ in hedef: k = int(b[o]); L.append(b[o + 1:o + 1 + k].reshape(-1, 3).astype(np.int32)); o += 1 + k
    return L
