"""model üçgen dökümü: hangi katman / lod ne kadar"""
import sys, importlib; from collections import Counter
m = importlib.import_module(sys.argv[1]); import ym_lib
for a in sys.argv[2:]:
    c = Counter(); s = getattr(m, a)()
    for p in s.par: c[(p['lod'], ym_lib.KATMAN[p['K'][0]] if len(p['K']) else '?')] += len(p['P'])
    n0 = sum(len(s._bol(p, 1.0)['K']) for p in s.par if p['lod'] in 'h0'); n1 = sum(len(s._bol(p, 2.2)['K']) for p in s.par if p['lod'] in 'h1'); print('   bölünmüş', n0, n1)
    print(a, 'LOD0', s.ucgen(0), 'LOD1', s.ucgen(1)); print('  ', sorted(((v, *k) for k, v in c.items()), reverse=True))
