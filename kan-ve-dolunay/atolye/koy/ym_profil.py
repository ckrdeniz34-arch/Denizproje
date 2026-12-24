import sys; sys.argv = ['x']; exec(open('ym_kervan.py').read())
import types, collections
top = collections.Counter(); adet = collections.Counter(); yig = []
def sar(ad, f):
    def g(s, *a, **k):
        n0 = s.ucgen(0); yig.append(0); r = f(s, *a, **k); n = s.ucgen(0) - n0; ic_ = yig.pop(); top[ad] += n - ic_; adet[ad] += 1
        if yig: yig[-1] += n
        return r
    return g
import ym_ev
for ad, f in list(globals().items()):
    if isinstance(f, types.FunctionType) and ad not in ('sar', 'kervansaray', 'sivri', 'A', 'T', 'Rx', 'Ry', 'nrm') and f.__code__.co_varnames[:1] == ('s',): globals()[ad] = sar(ad, f)
s = kervansaray(); n = s.ucgen(0); print('toplam', n, 'kervansaray gövdesi', n - sum(top.values()))
for ad, v in top.most_common(24): print(f'  {ad:12s} {v:6d} üçgen, {adet[ad]} kez, tanesi {v / adet[ad]:.0f}')
