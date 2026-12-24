import json,gzip,sys
for ad in sys.argv[1:]:
    j=json.load(open(f'cikti/{ad}.json')); b=open(f'cikti/{ad}.bin','rb').read()
    for li,l in enumerate(j['lod']):
        for d in l:
            n=d['v']; L=dict(pos=8,nor=4,tex=4,ren=4,kat=4); print(ad,'LOD',li,'v',n,'t',d['t'],{k:(n*s,len(gzip.compress(b[d[k]:d[k]+n*s],9))) for k,s in L.items()},'ix',(d['t']*6,len(gzip.compress(b[d['ix']:d['ix']+d['t']*6],9))))
