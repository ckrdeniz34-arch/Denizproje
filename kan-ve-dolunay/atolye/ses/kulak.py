"""Kulak: sınıflandırıcıyı arka planda tutar. puan(x) -> 521 olasılık; ara(...) parametreleri kulağa göre arar"""
import subprocess, struct, csv, numpy as np, kit as K
S = [r[2] for r in list(csv.reader(open('kulak/sinif.csv')))[1:]]; _p = None
def puan(x):
    global _p
    if _p is None: _p = subprocess.Popen(['kulak/v/bin/python', 'kulak/sunucu.py'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    x = np.asarray(x, '<f4'); x = x if x.ndim == 1 else x.mean(0); _p.stdin.write(struct.pack('<i', len(x)) + x.astype('<f4').tobytes()); _p.stdin.flush(); return np.frombuffer(_p.stdout.read(521 * 4), '<f4')
def ad(x, k=4): q = puan(x); o = np.argsort(-q)[:k]; return ' | '.join(f'{S[j]} {q[j]:.2f}' for j in o)
def no(l): return [i for i, s in enumerate(S) if any(s == a or s.startswith(a) for a in l)]
def ara(uret, alan, iyi, kotu=(), tur=200, seed=1, tohum=5, izle=False, bas=None):
    """uret(p) -> ses. alan: {ad: (en az, en çok)}. iyi/kotu sınıf adları (iyi için ağırlık verilebilir: (ad, w))"""
    r = np.random.default_rng(seed); ii = [(no([a if isinstance(a, str) else a[0]]), 1 if isinstance(a, str) else a[1]) for a in iyi]; kk = no(kotu); best = None; bs = -9
    def dene(p):
        K.tohum(tohum); x = uret(p); s = 0
        for t in (x, K.telefon(x)): q = puan(t); s += sum(w * max(q[j] for j in i) for i, w in ii) - .6 * (max(q[j] for j in kk) if kk else 0)
        return s / 2
    for t in range(tur):
        if best is None and bas: p = dict(bas)
        elif t < tur * .4 or best is None: p = {a: r.uniform(*v) for a, v in alan.items()}
        else: g = .25 * (1 - t / tur) + .04; p = {a: float(np.clip(best[a] + r.normal(0, g) * (v[1] - v[0]), *v)) for a, v in alan.items()}
        s = dene(p)
        if s > bs: bs, best = s, p; (izle and print(t, round(s, 3), {a: round(v, 3) for a, v in p.items()}))
    return best, bs
def ara2(uret, alan, bas, iyi, kotu=(), tur=150, tohumlar=(5, 6), seed=1, gen=.22, tel=True):
    """Bir başlangıçtan yürüyerek arar; her aday birkaç tohumla (ve telefon hoparlöründen) dinlenir, en kötüsü de sayılır"""
    r = np.random.default_rng(seed); best = None; bs = -9; I1 = [(no([a]), w) for a, w in iyi]; I2 = no(kotu)
    for t in range(tur):
        if best is None: p = {a: bas.get(a, (v[0] + v[1]) / 2) for a, v in alan.items()}
        else: g = gen * (1 - t / tur) + .03; m = r.random(len(alan)) < .5; p = {a: float(np.clip(best[a] + (r.normal(0, g) * (v[1] - v[0]) if q else 0), *v)) for (a, v), q in zip(alan.items(), m)}
        sk = []
        for s in tohumlar:
            K.tohum(s); x = uret(p)
            for y in ((x, K.telefon(x)) if tel else (x,)): q = puan(y); sk.append(sum(w * max(q[j] for j in i) for i, w in I1) - (.6 * max(q[j] for j in I2) if I2 else 0))
        s = np.mean(sk) * .55 + np.min(sk) * .45
        if s > bs: bs, best = s, p
    return best, bs
