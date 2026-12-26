"""Kayıtlı ağlardan hızlı kil resmi: python goster.py cikti.png aci,aci en npz... [renkli]"""
import sys, numpy as np, bakis
L = []
for p in sys.argv[4:]:
    if p == 'renkli': continue
    d = np.load(p, allow_pickle=True); L.append((d['v'], d['f'], d['renk'] if 'renk' in d else (None if 'renkli' not in sys.argv else np.full((len(d['v']), 3), (.22, .028, .018))), d['puruz'] if 'puruz' in d else None))
ac = [tuple(tuple(map(float, q.split(','))) if ',' in q else float(q) for q in a.split(':')) if ':' in a else a for a in sys.argv[2].split('/')] if '/' in sys.argv[2] or ':' in sys.argv[2] else sys.argv[2].split(',')
bakis.resim(L, ac, sys.argv[1], en=int(sys.argv[3]), kil='renkli' not in sys.argv)
