"""MakeHuman (CC0) gövdesi: hedefleri uygula, grupları ve eklemleri ver. Birim: metre, z yukarı, yüz -y'ye bakar (Blender ön görünüşü)."""
import json, os, numpy as np
D = '/tmp/claude-0/s/783266936784/scratchpad/kaynak/mh/makehuman/data/'
class MH:
    _cache = None
    def __init__(s):
        if MH._cache is None:
            V, T, F, FT, G = [], [], [], [], []; g = ''
            for l in open(D + '3dobjs/base.obj'):
                p = l.split()
                if not p: continue
                if p[0] == 'v': V.append([float(x) for x in p[1:4]])
                elif p[0] == 'vt': T.append([float(x) for x in p[1:3]])
                elif p[0] == 'g': g = p[1]
                elif p[0] == 'f': a = [q.split('/') for q in p[1:]]; F.append([int(q[0]) - 1 for q in a]); FT.append([int(q[1]) - 1 for q in a]); G.append(g)
            MH._cache = (np.array(V), np.array(T), F, FT, G)
        s.v = MH._cache[0].copy(); s.t, s.f, s.ft, s.g = MH._cache[1:]
    def target(s, name, w=1.0):
        """name: 'nose/nose-hump-incr' ya da iki taraflı için 'ears/#-ear-shape-pointed' (# -> l ve r)"""
        for nm in ([name.replace('#', 'l'), name.replace('#', 'r')] if '#' in name else [name]):
            for l in open(D + 'targets/' + nm + '.target'):
                p = l.split()
                if len(p) == 4 and p[0] != '#': s.v[int(p[0])] += np.array([float(p[1]), float(p[2]), float(p[3])]) * w
        return s
    def macro(s, sex='male', age='young', muscle=0.5, weight=0.5, height=0.5, race='caucasian', ideal=0.0):
        s.target(f'macrodetails/{race}-{sex}-{age}')
        ms = [('minmuscle', max(0, 1 - 2 * muscle)), ('averagemuscle', 1 - abs(2 * muscle - 1)), ('maxmuscle', max(0, 2 * muscle - 1))]
        ws = [('minweight', max(0, 1 - 2 * weight)), ('averageweight', 1 - abs(2 * weight - 1)), ('maxweight', max(0, 2 * weight - 1))]
        for m, a in ms:
            for wn, b in ws:
                k = a * b
                if k < 1e-3: continue
                if not (m == 'averagemuscle' and wn == 'averageweight' and not os.path.exists(D + f'targets/macrodetails/universal-{sex}-{age}-{m}-{wn}.target')): s.target(f'macrodetails/universal-{sex}-{age}-{m}-{wn}', k)
                if height != 0.5: s.target(f'macrodetails/height/{sex}-{age}-{m}-{wn}-' + ('maxheight' if height > 0.5 else 'minheight'), k * abs(height - 0.5) * 2)
                if ideal: s.target(f'macrodetails/proportions/{sex}-{age}-{m}-{wn}-' + ('idealproportions' if ideal > 0 else 'uncommonproportions'), k * abs(ideal))
        return s
    # y yukarı, z öne (dm) -> z yukarı, -y öne (m)
    @staticmethod
    def conv(a): a = np.asarray(a, float) * 0.1; return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1)
    def ground(s):
        body = sorted({i for f, g in zip(s.f, s.g) if g == 'body' for i in f}); s.v[:, 1] -= s.v[body, 1].min(); return s
    def verts(s): return MH.conv(s.v)
    def part(s, *names):
        """grup adı (ya da başlangıcı) verilen yüzler: (köşe no listesi, yüzler yeniden numaralı, uv yüzleri)"""
        idx = [i for i, g in enumerate(s.g) if any(g == n or (n.endswith('*') and g.startswith(n[:-1])) for n in names)]
        used = sorted({v for i in idx for v in s.f[i]}); m = {v: k for k, v in enumerate(used)}
        return used, [[m[v] for v in s.f[i]] for i in idx], [s.ft[i] for i in idx]
    def joint(s, g):
        ids = sorted({v for f, q in zip(s.f, s.g) if q == g for v in f}); return MH.conv(s.v[ids].mean(0))
    def rig(s):
        J = json.load(open(D + 'rigs/default.mhskel')); jp = {k: MH.conv(s.v[ids].mean(0)) for k, ids in J['joints'].items()}
        return {b: (jp[d['head']], jp[d['tail']], d['parent']) for b, d in J['bones'].items()}
    def weights(s): return json.load(open(D + 'rigs/default_weights.mhw'))['weights']
