import re,sys,collections
for b in ('sislikoy','kervansaray','degirmentepe'):
    for t in (1,2):
        try: s=open(f'/tmp/claude-0/s/783266936784/scratchpad/kd/ym_savas_{sys.argv[1]}_{b}_{t}.log').read()
        except OSError: continue
        c=collections.Counter(); ck=collections.Counter(); h=collections.Counter(); uz=[]
        for l in s.split('\n'):
            if 'çakılı:' in l:
                for a in l.split('çakılı:')[1].split():
                    k,v=a.rsplit(':',1); x,z=k.split('/')[0].split(','); ck[(round(float(x)/2)*2,round(float(z)/2)*2)]+=int(v)
            if 'ışınlanan:' in l:
                for a in l.split('ışınlanan:')[1].split():
                    q=a.split('/')
                    if q[-1]!='3': continue
                    c[(round(int(q[0])/6)*6,round(int(q[1])/6)*6)]+=1; h[q[3]+' '+q[6]+(' DURUYOR' if int(q[5][:-1])<1 else ' yürüyor')]+=1; uz.append(int(q[4]))
        print(b,'taraf',t,'| yerler',c.most_common(8),'| türler',h.most_common(8),'| ÇAKILI yer:sn',ck.most_common(14))
