"""Yontulan birimleri oyuna indirir: az çokgenli üç düzey, 1024'lük ortak doku, kemik ağırlıkları.
PY pisir_birlik.py [tür,tür]  -> EJ/<tür>_oyun.npz + doku parçası;   PY pisir_birlik.py topla -> veri/birlik.kkv, birlik_renk/ek/maske.png"""
from ortak import *
import pickle
from govde import AD, ID, ANA
YUVA = dict(okcu=(0, 0, 512, 256), mizrakci=(512, 0, 512, 256), tayfa=(0, 256, 512, 256), yuzbasi=(512, 256, 512, 256), koylu=(0, 512, 512, 256), kadin=(512, 512, 512, 256), inek=(0, 768, 256, 256), koyun=(256, 768, 256, 256), at=(512, 768, 256, 256), geyik=(768, 768, 256, 256))
HEDEF = dict(okcu=(1120, 330, 104), mizrakci=(1080, 330, 100), tayfa=(1480, 450, 132), yuzbasi=(1220, 380, 104), koylu=(1400, 420, 116), kadin=(1300, 400, 116))
ETEK = {'ustluk', 'etekp', 'yorgan', 'onluk', 'gomlek', 'elbise', 'zincir', 'kemer', 'kusak'}
def agirlik_insan(P, V, F, veri, tum, uzun=False):
    """gövde ağırlığı: en yakın yüzey örnekleri; etek bölgesinde uyluklara yumuşak dağılım; komşu yumuşatması"""
    t = cKDTree(veri['sP']); d, i = t.query(V, k=12); w = 1 / (d + .004) ** 2; w /= w.sum(1, keepdims=True); A = (veri['sW'][i] * w[..., None]).sum(1); A = np.concatenate([A, np.zeros((len(V), 4))], 1); nb = int(tum['nb']); tt = cKDTree(tum['V'][:nb]); kat = tum['katad'][tum['kat'][:nb][tt.query(V)[1]]]; e = np.array([k in ETEK for k in kat]) & (V[:, 1] < 1.04) & (A[:, [ID[a] for a in ('lowerarm_l', 'hand_l', 'lowerarm_r', 'hand_r', 'upperarm_l', 'upperarm_r')]].sum(1) < .3)
    y = V[:, 1]; k = ss(1.0, .60, y) * .80; s_ = ss(-.13, .13, V[:, 0]); B = np.zeros_like(A); B[:, 0] = 1 - k; B[:, ID['thigh_r']] = k * s_; B[:, ID['thigh_l']] = k * (1 - s_)
    if uzun: c = ss(.62, .20, y) * .55; [B.__setitem__((slice(None), ID['calf_' + q]), B[:, ID['thigh_' + q]] * c) for q in 'lr']; [B.__setitem__((slice(None), ID['thigh_' + q]), B[:, ID['thigh_' + q]] * (1 - c)) for q in 'lr']
    A = np.where(e[:, None], B, A); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]])
    for _ in range(2): S = np.zeros_like(A); c = np.zeros(len(V)); [(np.add.at(S, E[:, a], A[E[:, b]]), np.add.at(c, E[:, a], 1)) for a, b in ((0, 1), (1, 0))]; A = A * .6 + S / np.maximum(c, 1)[:, None] * .4
    return A / A.sum(1, keepdims=True)
def ilk4(A, k=4):
    I = np.argsort(-A, 1)[:, :4]; W = np.take_along_axis(A, I, 1); W[W < .03] = 0; W[:, k:] = 0; W /= W.sum(1, keepdims=True); q = np.round(W * 255).astype(int); q[:, 0] += 255 - q.sum(1); I = np.where(q > 0, I, 0); return I.astype('u1'), q.astype('u1')
def carpit(V, c, k0, k1, y0=1.40, y1=1.56):
    """başı büyüten uzay eğmesi (ayrıntı payı için) ve tersi için ölçek"""
    s_ = kar(k0, k1, ss(y0, y1, V[:, 1])); return c + (V - c) * s_[:, None]
def bas_onem(V, F, n, c, k=1.45):
    """QEM: baş çevresi büyütülerek sadeleştirilir, sonra en yakın yüzeye geri taşınır"""
    W = V.copy(); m = ss(c[1] - .20, c[1] - .06, V[:, 1]) * (np.hypot(V[:, 0], V[:, 2] - c[2]) < .30); W = V + (V - c) * (m * (k - 1))[:, None]; v, f = sadelestir(W, F, n); t = cKDTree(W); d, i = t.query(v, k=3); w = 1 / (d + 1e-6); w /= w.sum(1, keepdims=True); return (V[i] * w[..., None]).sum(1) + (v - (W[i] * w[..., None]).sum(1)) / (1 + (k - 1) * (m[i] * w).sum(1))[:, None], f
def temizF(V, F): a = np.linalg.norm(yuzN(V, F), axis=1); F = F[(a > 1e-9) & (F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return temizle(V, F)
def koserenk(v, f, hv, hn, hc, k=48):
    """köşe rengi: çevresindeki yüksek ağ köşelerinin (aynı yöne bakan) ortalaması"""
    n = koseN(v, f); d, i = cKDTree(hv).query(v, k=min(k, len(hv))); w = np.exp(-(d / (d[:, -1:] * .7 + 1e-6)) ** 2) * np.maximum((hn[i] * n[:, None]).sum(-1), .02); w /= w.sum(1, keepdims=True); return (hc[i] * w[..., None]).sum(1)
def arma_renk(T, K):
    """Demir Kral'ın renkleri kale sancaklarıyla bir olsun: denizyeşili biraz mavi ve soluk, taç kara; ten daha az turuncu"""
    r, sn = T['renk'].copy(), T['sn']; b = int(T['nb']); kalkan = np.zeros(len(r), bool)
    for q in K['esya']: n = len(q['V']); kalkan[b:b + n] = q['ad'] == 'kalkan'; b += n
    bez = (sn == 2) | kalkan; tk = ss(1.25, 1.9, r[:, 1] / (r[:, 0] + .004)) * ss(1.0, 1.5, r[:, 2] / (r[:, 0] + .004)); r = r * (1 + tk[:, None] * (np.array([2.0, 1.02, 1.24]) - 1)); kr = bez * ss(.20, .34, r[:, 0]) * ss(.38, .52, r[:, 2] / (r[:, 0] + .004)); r = kar(r, r * .02 + [.012, .013, .015], kr[:, None]); r = r * np.where((sn == 1)[:, None], [.86, .98, 1.10], 1); return np.clip(r, .003, .95)
def isle(ad, agirlik=agirlik_insan, hedef=None, nk=24, bas=None):
    import time; t0 = time.time(); T = dict(np.load(EJ + ad + '.npz')); K = pickle.load(open(EJ + ad + '.pkl', 'rb')); T['renk'] = arma_renk(T, K) if K.get('isk', 'insan') == 'insan' else T['renk']; nb, nfb = int(T['nb']), int(T['nfb']); X0, Y0, EN, BOY = YUVA[ad]; H0, H1, H2 = hedef or HEDEF[ad]; hv, hf, hn = T['V'][:nb], T['F'][:nfb], T['N'][:nb]; oz = {k: T[k][:nb] for k in ('renk', 'pz', 'mt', 'sn', 'gec', 'ao')}; c = bas if bas is not None else (K['J'][5] + [0, .06, 0])
    P = []; kv = taubin(hv, hf, 9); lv, lf = bas_onem(kv, hf, H0, c); lv, lf, _ = temizF(lv, lf); P.append(dict(ad='govde', v=lv, f=lf, hv=hv, hf=hf, hn=hn, oz=oz, A=agirlik(None, lv, lf, K, T, ad == 'kadin') if agirlik is agirlik_insan else agirlik(lv, lf, K, T), kafes=.030, onem=1., lod=(1, 1, 1))); b = nb; bf = nfb
    for q in K['esya']:
        n, m = len(q['V']), len(q['F']); o = {k: T[k][b:b + n] for k in oz}; v, f = q['dusuk'] if q['dusuk'] is not None else (q['V'], q['F']); v, f, u = temizF(np.asarray(v, float), np.asarray(f)); bag = q['bag']; A = np.zeros((len(v), nk))
        if isinstance(bag, str): A[:, K['ad'].index(bag) if isinstance(K['ad'], list) else ID[bag]] = 1
        elif isinstance(bag, (int, np.integer)): A[:, bag] = 1
        elif isinstance(bag, dict): [A.__setitem__((slice(None), (K['ad'].index(k) if isinstance(K['ad'], list) else ID[k])), w) for k, w in bag.items()]
        else: A = (q['dbag'] if q.get('dbag') is not None else np.asarray(bag))[u] if len(v) == len(u) and (q.get('dbag') is not None or len(np.asarray(bag)) >= u.max() + 1) else A
        if q['ad'] == 'mizrak': A[:] = 0; A[:, 20] = 1; K['ek'] = [dict(ad='mizrak', p=K['yer']['mizrakp']['c'], ana='hand_r')]
        P.append(dict(ad=q['ad'], v=v, f=f, hv=q['V'], hf=q['F'], hn=T['N'][b:b + n], oz=o, A=A, kafes=.012 if q['ad'] != 'kalkan' else .03, onem=q['onem'], lod=q['lod'], sn=q['sn'][0], gec=q['gec'][0])); b += n
    # ---- düzey 0: ortak açılım ve pişirme
    L0 = [p for p in P if p['lod'][0]]; VV, FF, OO, no, b = [], [], [], [], 0
    for i, p in enumerate(L0): s_ = 1.35 if p['ad'] == 'govde' else 1; w = p['v'] if p['ad'] != 'govde' else c + (p['v'] - c) * (1 + (.45 * ss(c[1] - .20, c[1] - .06, p['v'][:, 1]) * (np.hypot(p['v'][:, 0], p['v'][:, 2] - c[2]) < .30)))[:, None]; VV.append(w * p['onem'] + [i * 9., 0, 0]); FF.append(p['f'] + b); no.append(np.full(len(p['v']), i)); b += len(p['v'])
    V_, F_ = np.concatenate(VV), np.concatenate(FF); no = np.concatenate(no); m, f, uv, k = ac(V_, F_, EN, BOY); gv, gA, gN = np.concatenate([p['v'] for p in L0]), np.concatenate([p['A'] for p in L0]), np.concatenate([koseN(p['v'], p['f']) for p in L0]); I = dict(renk=np.zeros((BOY, EN, 3)), nr=np.zeros((BOY, EN, 3)), ms=np.zeros((BOY, EN, 3))); dolu = np.zeros((BOY, EN), bool); fn = no[m[f[:, 0]]]
    for i, p in enumerate(L0):
        ff = f[fn == i]; o = p['oz']; tint = np.where(o['sn'] == 3, 1., np.where(o['sn'] == 2, .45, 0.)); R, d = pisir(gv[m], ff, uv, p['hv'], p['hf'], dict(renk=o['renk'], pm=np.stack([o['pz'], o['mt'], o['ao'], tint], 1)), EN, BOY, p['kafes'], 2, p['hn'], gN[m]); d = d & ~dolu
        I['renk'][d] = R['renk'][d]; I['nr'][d] = np.concatenate([R['normal'] * .5 + .5, R['pm'][..., :1]], 2)[d]; I['ms'][d] = R['pm'][..., [1, 2, 3]][d]; dolu |= d
    I = {a: tasir(x, dolu) for a, x in I.items()}; gec = np.concatenate([np.full(len(p['v']), p.get('gec', 0.)) for p in L0])[m]; uv2 = (uv * [EN, BOY] + [X0, Y0]) / 1024; I4, W4 = ilk4(gA[m]); D = dict(v0=gv[m], n0=gN[m], u0=uv2, i0=f, k0=I4, w0=W4, g0=gec, renk=I['renk'], nr=I['nr'], ms=I['ms'])
    # ---- düzey 1 ve 2: köşe renkli
    for d, hh, sis in ((1, H1, .006), (2, H2, .016)):
        O = []
        for p in P:
            if not p['lod'][d]: continue
            if p['ad'] == 'govde': v, ff = bas_onem(taubin(kv, hf, 14 if d == 1 else 26), hf, hh, c, 1.25 if d == 1 else 1.1); v, ff, _ = temizF(v, ff); A = agirlik(None, v, ff, K, T, ad == 'kadin') if agirlik is agirlik_insan else agirlik(v, ff, K, T)
            else:
                n = max(8, int(len(p['f']) * (.62 if d == 1 else .30))); v, ff = p['v'] + koseN(p['v'], p['f']) * (sis if p['ad'] in ('yay', 'mizrak', 'kilic', 'kiris') else 0), p['f']; v2, f2 = sadelestir(v, ff, n, saldir=7) if len(ff) > n + 4 else (v, ff); v2, f2, _ = temizF(v2, f2); A = p['A'][cKDTree(v).query(v2)[1]]; v, ff = v2, f2
            o = p['oz']; rk = izdusum_renk(v, ff, p['hv'], p['hn'], np.concatenate([o['renk'] * (.35 + .65 * o['ao'])[:, None], o['pz'][:, None], o['mt'][:, None]], 1)); Ii, Wi = ilk4(A, 2 if d == 1 else 1); O.append((v, ff, dict(n=koseN(v, ff), r=rk, k=Ii, w=Wi, g=np.full(len(v), p.get('gec', 0.)))))
        v, ff, e = birles(O); D.update({f'v{d}': v, f'i{d}': ff, f'n{d}': e['n'], f'r{d}': e['r'], f'k{d}': e['k'], f'w{d}': e['w'], f'g{d}': e['g']})
    np.savez(EJ + ad + '_oyun.npz', **D); pickle.dump(dict(J=K['J'], ek=K['ek'], yer=K['yer'], isk=K.get('isk', 'insan'), ad=K['ad'], ana=K.get('ana')), open(EJ + ad + '_oyun.pkl', 'wb')); print(f"  {ad}: L0 {len(D['i0'])} üçgen {len(D['v0'])} köşe ({k:.0f} px/m), L1 {len(D['i1'])}/{len(D['v1'])}, L2 {len(D['i2'])}/{len(D['v2'])}  {time.time() - t0:.1f} sn", flush=True)
# tür başına kumaş tonları (maskeli kumaşın rengiyle çarpılır), gövde yarıçapı
TON = dict(okcu=[[1, 1, 1], [1.25, 1.05, .80], [.80, 1.0, 1.0], [1.1, .9, .75]], tayfa=[[1, 1, 1], [.82, .78, .72], [.70, .82, .92], [1.05, .85, .65]], koylu=[[1, 1, 1], [.50, .70, .95], [1.0, .70, .42], [.60, .80, .58], [.95, .50, .40]], kadin=[[1, 1, 1], [.55, 1.7, 3.2], [1.15, 2.6, 1.3], [.8, 1.9, 1.9]], koyun=[[1, 1, 1], [.93, .90, .84], [.80, .76, .70], [.30, .26, .24]], inek=[[1, 1, 1], [.55, .42, .36], [1.0, .82, .66]], at=[[1, 1, 1], [.55, .48, .45], [1.7, 1.6, 1.5], [.30, .28, .28]], geyik=[[1, 1, 1], [.88, .85, .82]])
SIRA = ['okcu', 'mizrakci', 'tayfa', 'yuzbasi', 'koylu', 'kadin', 'inek', 'koyun', 'at', 'geyik', 'marti', 'karga']; KUTU = (A3(-2, -.5, -2), 4.)
def topla():
    from PIL import Image
    import klipler; B = [[], []]; I = [[], []]; T = {}; isk = {'insan': dict(ad=AD, ana=ANA)}; R = np.full((1024, 1024, 3), .2); NR = np.full((1024, 1024, 3), .5); MS = np.zeros((1024, 1024, 3)); n = [0, 0]; m = [0, 0]; kl = klipler.topla(); setler = {'insan': {a: (k['h'].L, k['h'].k, k['h'].ek, k) for a, k in kl.items()}}
    if os.path.exists(EJ + 'hayvan_klip.pkl'): h = pickle.load(open(EJ + 'hayvan_klip.pkl', 'rb')); setler.update(h['set']); isk.update(h['isk'])
    for ad in SIRA:
        if not os.path.exists(EJ + ad + '_oyun.npz'): print('  yok:', ad); continue
        D = np.load(EJ + ad + '_oyun.npz'); K = pickle.load(open(EJ + ad + '_oyun.pkl', 'rb')); lod = []; ren = 'renkli' in D
        for d in range(3):
            if f'v{d}' not in D: continue
            g = 1 if ren else min(d, 1); v, f = D[f'v{d}'], D[f'i{d}']; q = np.round((v - KUTU[0]) / KUTU[1] * 65535); assert q.min() >= 0 and q.max() <= 65535, (ad, v.min(0), v.max(0)); r = D['r%d' % d] if g else None
            B[g].append(dict(p=np.concatenate([q, np.round(np.clip(D[f'g{d}'], 0, 1) * 65535)[:, None]], 1).astype('u2'), n=np.concatenate([np.round(D[f'n{d}'] * 127), (np.round(np.clip(r[:, 4], 0, 1) * 127) if g else np.zeros(len(v)))[:, None]], 1).astype('i1'), k=D[f'k{d}'], w=D[f'w{d}'], **(dict(c=np.round(np.concatenate([np.sqrt(np.clip(r[:, :3], 0, 1)), np.clip(r[:, 3:4], 0, 1)], 1) * 255).astype('u1')) if g else dict(t=np.round(D['u0'] * 65535).astype('u2'))))); I[g].append(f + n[g]); lod.append([m[g], int(f.size)]); n[g] += len(v); m[g] += f.size
        if ad in YUVA: x, y, w, h = YUVA[ad]; R[y:y + h, x:x + w] = D['renk']; NR[y:y + h, x:x + w] = D['nr']; MS[y:y + h, x:x + w] = D['ms']
        yer = {}
        if 'yayp' in K['yer']: q = K['yer']['yayp']; yer = dict(sag=(q['c'] * [-1, 1, 1]).round(4).tolist(), kabza=q['c'].round(4).tolist(), okYon=q['d'].round(4).tolist(), okUcu=1)
        ana = isk[K['isk']]['ad']; ekad = [e['ad'] for e in K['ek']]; v = D['v1' if 'v1' in D else 'v0']; T[ad] = dict(isk=K['isk'], tip={'insan': 'insan', 'kus': 'kus'}.get(K['isk'], 'dort'), J=np.round(K['J'], 4).tolist(), ek=[dict(ad=e['ad'], p=np.round(e['p'], 4).tolist(), ana=(len(ana) + ekad.index(e['ana'])) if e['ana'] in ekad else ana.index(e['ana'])) for e in K['ek']], lod=lod, boy=round(float(v[:, 1].max()), 3) if K['isk'] != 'insan' else round(float(K['J'][5][1] + .146), 3), r=round(float(max(np.ptp(v[:, 0]), np.ptp(v[:, 1]), np.ptp(v[:, 2])) * .62), 2), yer=yer, ton=TON.get(ad), renkli=int(ren), kok=round(float(K['J'][0][1] / klipler.Har.G.J[0][1]), 4) if K['isk'] == 'insan' else K['yer'].get('kok', 1))
    Z = {}
    for g in (0, 1):
        for k in B[g][0]: Z[f'{k}{g}'] = np.concatenate([b[k] for b in B[g]])
        i = np.concatenate([x.ravel() for x in I[g]]); assert i.max() < 65536; Z[f'i{g}'] = i.astype('u2')
    kkv.yaz(OYUN + 'veri/birlik.kkv', dict(isk=isk, tur=T), fark=('p0', 'p1', 'i0', 'i1', 't0', 'n0', 'n1'), **Z); Q, KK_, E, S = {80: [], 28: []}, [], [], {}; o = [0, 0]; nq = {80: 0, 28: 0}
    for sn, kk in setler.items():
        S[sn] = {}
        for ad, (L, k, ek, b) in kk.items():
            L = np.array(L); [L.__setitem__(f, L[f] * np.where((L[f] * L[f - 1]).sum(-1, keepdims=True) < 0, -1, 1)) for f in range(1, len(L))]; w = L.shape[1] * 4; q = np.round(L * 32767).astype('i2').reshape(len(L), w); S[sn][ad] = dict(q=nq[w], w=w, k=o[0], e=o[1], n=len(L), dongu=b['dongu'], hiz=round(b['hiz'], 3), olay=b['olay']); Q[w].append(q); nq[w] += q.size; KK_.append(k); E.append(np.asarray(ek)); o[0] += np.asarray(k).size; o[1] += np.asarray(ek).size
    for s_ in S.values(): [c.update(q=c['q'] + (nq[80] if c['w'] == 28 else 0)) or c.pop('w') for c in s_.values()]
    kkv.yaz(OYUN + 'veri/birlik_klip.kkv', {'set': S}, fark=('q', 'qk', 'k', 'e'), q=np.concatenate(Q[80]), qk=np.concatenate(Q[28]) if Q[28] else np.zeros((1, 28), 'i2'), k=np.round(np.concatenate(KK_) * 8000).astype('i2'), e=np.round(np.concatenate(E) * 100).astype('i2'))
    im = lambda a, yol: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(OYUN + 'veri/' + yol); kucuk = lambda a: a.reshape(512, 2, 512, 2, -1).mean((1, 3)); im(srgb(R), 'birlik_renk.png'); im(kucuk(NR), 'birlik_ek.png'); im(kucuk(MS), 'birlik_maske.png')
    import gzip; print('birlik.kkv', *[f'{a} {os.path.getsize(OYUN + "veri/" + a) // 1024} KB (gz {len(gzip.compress(open(OYUN + "veri/" + a, "rb").read(), 6)) // 1024})' for a in ('birlik.kkv', 'birlik_klip.kkv')], 'köşe', n, 'dizin', m); [print(' ', a, t['lod'], 'boy', t['boy'], 'r', t['r']) for a, t in T.items()]
if __name__ == '__main__':
    if sys.argv[1] == 'topla': topla()
    else:
        for ad in sys.argv[1].split(','):
            if ad in ('koyun', 'inek', 'at', 'geyik'): import hayvanlar as hv; t = hv.TUR[ad]; isle(ad, hv.agirlik, dict(at=(1000, 320, 96), inek=(900, 300, 92), geyik=(760, 270, 86), koyun=(700, 240, 78))[ad], bas=kar(A3(*t['bas']), A3(*t['burun']), .4))
            else: isle(ad)
