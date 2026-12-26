"""dusuk.npz + teget.npz -> veri/akdev.kkv: köşeler, ağırlıklar, üç ayrıntı düzeyi (taş ve buz ayrı dizin aralıkları), iskelet, levhalar, omuz çamlarının yerleri.
$PY paket.py [--klasor veri]"""
import sys, os, subprocess, numpy as np
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..')); from yontu import *; from iskelet import kemikler, NO, HALKA; import kkv
def duzeyler(v, n, f, hedef):  # meshoptimizer: aynı köşeler üstünde seyrek dizinler
    u, i = np.unique(f, return_inverse=True); w = np.ones(3, 'f4') * .5; b = np.concatenate([np.array([len(u), len(f), 3, len(hedef)], 'u4').view('u1'), np.array(hedef, 'u4').view('u1'), w.view('u1'), v[u].astype('f4').ravel().view('u1'), n[u].astype('f4').ravel().view('u1'), np.zeros((len(u) + 3) // 4 * 4, 'u1'), i.astype('u4').ravel().view('u1')]); b.tofile(IS + 'd.bin'); print(subprocess.run(['node', os.path.join(os.path.dirname(__file__), '../ejder/ag/duzey.mjs'), IS + 'd.bin', IS + 'c.bin'], capture_output=True, text=True).stdout.strip().replace('\n', ' | ')); c = np.fromfile(IS + 'c.bin', 'u4'); O = [f]; o = 0
    for _ in hedef: k = c[o]; O.append(u[c[o + 1:o + 1 + k]].reshape(-1, 3)); o += 1 + k
    return O
g = np.load(IS + 'dusuk.npz'); t = np.load(IS + 'teget.npz'); v, f, uv, n, kb, ka, bol, lev = [g[a] for a in ('v', 'f', 'uv', 'n', 'kb', 'ka', 'bol', 'lev')]; T, S = t['t'], t['s']; adl = [str(a) for a in g['ad']]
for i in range(3): kb[g['par'] == adl.index(f'halka{i}'), 0] = NO[f'bilezik{i}']
buz = np.isin(bol[f[:, 0]], (1, 6)); L = {}; A = duzeyler(v, n, f[~buz], [6900, 1250]); B = duzeyler(v, n, f[buz], [900, 170]); ind, lod = [], []; o = 0
for a, b in zip(A, B): ind += [a, b]; lod.append([o, a.size, o + a.size, b.size]); o += a.size + b.size
ind = np.concatenate(ind); 
# levha yatağının etkisi: aynı kemikteki taş köşeleri levhanın ısısını ve ıslaklığını taşır (nor.w)
w = np.zeros(len(v)); K = kemikler(); levb = []
for i, (k, l) in enumerate(LV):
    d = v - l[:3]; h = d @ l[3:6]; r = np.sqrt(((d @ l[6:9]) / l[12]) ** 2 + ((d @ l[9:12]) / l[13]) ** 2); m = (kb[:, 0] == NO[k]) & ~np.isin(bol, (1, 6)) & (np.abs(h) < 3.2) & (r < 1.75); e = np.clip((1.75 - r) / .6, 0, 1); m &= e > w; lev[m] = i + 1; w[m] = e[m]; levb.append(dict(kemik=NO[k], p=[round(float(x), 3) for x in l[:3] + l[3:6] * .5], n=[round(float(x), 4) for x in l[3:6]], r=round(float(l[12] + l[13]) / 2, 2)))
kut = np.r_[v.min(0), v.max(0)]; q = (v - kut[:3]) / (kut[3:] - kut[:3]) * 2 - 1; i2 = lambda a: np.round(np.clip(a, -1, 1) * 32767).astype('i2'); i1 = lambda a: np.round(np.clip(a, -1, 1) * 127).astype('i1'); kw = np.round(ka / ka.sum(1, keepdims=True) * 255).astype('u1')
# omuz çamları: yukarı bakan karlı yüzeylerde, birbirinden uzak
r = np.random.default_rng(12); cam = []; ne = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); al_ = np.linalg.norm(ne, axis=1) + 1e-9; ne /= al_[:, None]; c = v[f].mean(1); kem = kb[f[:, 0], 0]
for ad, sayi, lo in (('kurek_r', 6, 31.0), ('kurek_l', 5, 31.0), ('gogus2', 4, 32.2), ('kafa', 1, 36.4), ('onkol_r', 1, 19), ('onkol_l', 1, 19)):
    m = (kem == NO[ad]) & (ne[:, 1] > .55) & (c[:, 1] > lo) & (bol[f[:, 0]] == 0) & ((c[:, 2] > -3) | (ad != 'gogus2')); i = np.flatnonzero(m); w_ = al_[i] / al_[i].sum(); al2 = []
    for j in r.choice(i, len(i) * 3, p=w_):
        if all(np.linalg.norm(c[j] - c[k]) > 2.3 for k in al2): al2.append(j)
        if len(al2) == sayi: break
    cam += [[NO[ad], *[round(float(x), 2) for x in c[j] - [0, .15, 0]], round(float(r.uniform(2.0, 4.4) * (.6 if 'onkol' in ad or ad == 'kafa' else 1)), 2), round(float(r.uniform(0, 6.28)), 2)] for j in al2]
bilgi = dict(kutu=[round(float(x), 5) for x in kut], lod=lod, kemik=[dict(ad=k['ad'], ana=k['ana'], p=[round(x, 3) for x in k['p']]) for k in K], halka=HALKA, levha=levb, cam=cam); yol = os.path.join(al('--klasor', os.path.join(os.path.dirname(__file__), '../../veri')), 'akdev.kkv')
kkv.yaz(yol, bilgi, fark=('ind',), poz=np.c_[i2(q), (bol + 8 * lev.astype(int)).astype('i2')].astype('i2'), nor=np.c_[i1(n), np.round(w * 127).astype('i1')].astype('i1'), teg=np.c_[i1(T), (S * 127).astype('i1')].astype('i1'), uv=np.round(np.clip(uv, 0, 1) * 65535).astype('u2'), kb=kb, ka=kw, ind=ind.astype('u2'))
import gzip; print('düzeyler', [(a[1] // 3, a[3] // 3) for a in lod], 'köşe', len(v), 'çam', len(cam), 'dosya', os.path.getsize(yol) // 1024, 'KB, gzip', len(gzip.compress(open(yol, 'rb').read())) // 1024, 'KB')
