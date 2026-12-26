# tür sayfası: sayfa.py cikti.jpg sut tür[:q,uzak,yüks,hedefy,fov[,lod]] ...
import sys, math, os
sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/yapi')
from bak_yapi import *
KL='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/yapi/taslak/'
if __name__=='__main__':
    ck,sut=sys.argv[1],int(sys.argv[2]); K=[]; Y=[]; W,H=(568,420)
    for a in sys.argv[3:]:
        ad,_,o=a.partition(':'); v=[float(x) if x else None for x in o.split(',')] if o else []; b=model(ad,KL)['bilgi']; q,u,yk,hy,f=(v+[None]*5)[:5] if v else (None,)*5; lod=int(v[5] or 0) if len(v)>5 else 0
        q=.6 if q is None else q; u=u or max(b['r']*2.1,(b['y1']-b['y0'])*1.25); hy=(b['y0']*.4+b['y1'])*.5 if hy is None else hy; yk=hy+u*.18 if yk is None else yk; f=f or 48
        s=Sahne('ayaz'); s.ekle(ad,klasor=KL,lod=lod); s.kur(); K.append(s.ciz(None,(math.sin(q)*u,yk,-math.cos(q)*u),(0,hy,0),f,W,H)); Y.append(a)
    kolaj(K,sut,ck,Y)
