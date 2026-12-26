import sys; sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/yapi')
from karli_yer import *
Y=Yer()
for ad in ('teras1','teras2'):
    p=Y.yer[ad]; P,F=Y.ag(p['x']-300,p['x']+300,p['z']-200,p['z']+420); sc,_m=isinci(P,F); print(ad,p)
    f=lambda s,i: (p['x']+s*math.cos(p['yon'])+i*math.sin(p['yon']), p['z']+s*math.sin(p['yon'])-i*math.cos(p['yon']))
    g=[(s,i) for i in (24,18,12,6,0,-6,-12) for s in range(-24,25,6)]; O=np.array([[f(s,i)[0],700,f(s,i)[1]] for s,i in g],'f4'); t=sc.run(O,np.tile(np.array([0,-1,0],'f4'),(len(O),1)),dists=np.full(len(O),1e5,'f4'),query='DISTANCE'); H=(700-t-p['y']).reshape(7,9)
    print('ileri\\sag',list(range(-24,25,6))); [print(i,[int(round(v)) for v in h]) for i,h in zip((24,18,12,6,0,-6,-12),H)]
    for (s,i) in ((0,4),(0,8),(0,12)):
        x,z=f(s,i); r=[]
        for a in range(0,360,20):
            for e in (0,8):
                c=math.radians(a); d=np.array([[math.sin(c)*math.cos(math.radians(e)),math.sin(math.radians(e)),-math.cos(c)*math.cos(math.radians(e))]],'f4'); r.append(float(sc.run(np.array([[x,p['y']+2.6,z]],'f4'),d,dists=np.full(1,1e5,'f4'),query='DISTANCE')[0]))
        print((s,i),'yon(dünya):uz ',' '.join(f"{a}:{'-' if r[k*2]>400 else int(r[k*2])}/{'-' if r[k*2+1]>400 else int(r[k*2+1])}" for k,a in enumerate(range(0,360,20))))
