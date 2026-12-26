# bak_yapi önizlemesi + kar + gerçek arazi (yalnız deneme)
import sys, math, os, inspect, json
sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/yapi')
import bak_yapi; from bak_yapi import *
KL='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/yapi/taslak/'
src=inspect.getsource(Sahne._golge); src='\n'.join(l[4:] for l in src.split('\n'))
def dg(a,b,n=1):
    global src
    assert src.count(a)>=1,(a[:60],src.count(a)); src=src.replace(a,b)
dg("kat = s.K[T[:, 0]].astype(int)","kat0 = s.K[T[:, 0]].astype(int); kat = np.minimum(kat0, 9)")
dg("    z = tip >= 2;","""    kz_ = (kat0 == 10)[:, None]; bz_ = (kat0 == 11)[:, None]; KARG = getattr(s, 'kar', 1.); kap = _gec(.42, .80, n[:, 1:2] * .75 + nb[:, 1:2] * .35 + (km[:, :1] - .5) * .35) * _gec(.30, .62, ao); derz = _gec(.16, .5, nb[:, 1:2] - n[:, 1:2]) * (1 - np.abs(n[:, 1:2])) * .75 * _gec(.35, .7, ao) * _gec(.35, .62, km[:, 2:3]); kap = np.where(cm, 0, np.clip(kap + derz, 0, 1)) * KARG; kap = np.where(kz_, 1., kap); al = al * (1 - kap) + np.array([.83, .86, .91], f4) * kap; al = np.where(bz_, np.array([.42, .60, .70], f4), al); pr = np.where(bz_, .12, pr * (1 - kap) + .8 * kap); nb = np.where(kz_ | bz_, n, nb)
    z = tip >= 2;""")
dg("rf = dg - 2 *","c = c + np.where(kz_, 1., 0.) * G.gr * (gl[:, None]) * np.array([.55, .72, .95], f4) * .10 * np.exp(-np.maximum(uv[:, :1], 0) * 3.) ; rf = dg - 2 *")
exec(src, bak_yapi.__dict__); Sahne._golge = bak_yapi.__dict__['_golge']
_kr={}
def karm(kl):
    y=kl+'yapi_kar.kkv'; k=(y,os.path.getmtime(y))
    if k not in _kr: _kr[k]=kkv.oku(y)
    return _kr[k]
def ekle(s,ad,x=0,y=0,z=0,yon=0,lod=0,sx=1.,klasor=KL,gizle=(),kar=True,**k):
    if not os.path.exists(f'{klasor}yapi_{ad}.kkv'): klasor=VERI
    b=s.ekle(ad,x,y,z,yon,lod=lod,sx=sx,klasor=klasor,gizle=gizle,**k)
    if kar and lod<2:
        for kk in (KL,VERI):
            if os.path.exists(kk+'yapi_kar.kkv') and f'{ad}_p{lod}' in karm(kk):
                D=karm(kk); p=D[f'{ad}_p{lod}']; P=p[:,:3]/256.*[sx,1,1]; n=D[f'{ad}_n{lod}']; N=bak_yapi._sekiz((n[:,:2].astype(f4)-128)/127); c,sn=math.cos(yon),math.sin(yon); cev=lambda p:np.stack([p[:,0]*c-p[:,2]*sn,p[:,1],p[:,0]*sn+p[:,2]*c],1); w=p[:,3].astype(int)&0xffff; T=D[f'{ad}_i{lod}'].reshape(-1,3).astype(int); g={bak_yapi.GR[q] for q in gizle}
                if g: T=T[~np.isin((w[T[:,0]]>>8)&7,list(g))]
                ek=np.stack([n[:,2]/255.,np.ones(len(P)),np.zeros(len(P)),np.zeros(len(P)),np.full(len(P),.3),P[:,1]],1); s._koy(cev(P)+np.array([x,y,z]),cev(N),D[f'{ad}_t{lod}']/4096.,D[f'{ad}_k{lod}'][:,0],ek,0,T); break
    return b
def arazi(s,x0,x1,z0,z1,x2=None):
    from karli_yer import Yer
    Y=Yer(); P,F=Y.ag(x0,x1,z0,z1); kn=np.zeros_like(P); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); [np.add.at(kn,F[:,k],fn) for k in range(3)]; kn/=np.linalg.norm(kn,axis=1)[:,None]+1e-9; g=np.sin(P[:,0]*.31+P[:,2]*.17)*.5+np.sin(P[:,2]*.43-P[:,1]*.21)*.5; k=bak_yapi._gec(.50,.68,kn[:,1]+.07*g)[:,None]; r=np.array([.085,.078,.074])*(1+.25*g[:,None])*(1-k)+np.array([.83,.86,.90])*k; s.ucgenler(P,F,r); return Y
if __name__=='__main__':
    ck,sut=sys.argv[1],int(sys.argv[2]); K=[]; Yz=[]; W,H=(568,420)
    for a in sys.argv[3:]:
        ad,_,o=a.partition(':'); v=[float(x) if x else None for x in o.split(',')] if o else []; kl=KL if os.path.exists(f'{KL}yapi_{ad}.kkv') else VERI; b=model(ad,kl)['bilgi']; q,u,yk,hy,f=(v+[None]*5)[:5]; lod=int(v[5] or 0) if len(v)>5 else 0
        q=.6 if q is None else q; u=u or max(b['r']*2.1,(b['y1']-b['y0'])*1.25); hy=(b['y0']*.4+b['y1'])*.5 if hy is None else hy; yk=hy+u*.18 if yk is None else yk; f=f or 48
        s=Sahne('ayaz'); ekle(s,ad,lod=lod); s.ucgenler([[-60,-.02,-60],[60,-.02,-60],[60,-.02,60],[-60,-.02,60]],[[0,2,1],[0,3,2]],(.8,.84,.9)) if len(v)>6 else None; s.kur(); K.append(s.ciz(None,(math.sin(q)*u,yk,-math.cos(q)*u),(0,hy,0),f,W,H)); Yz.append(a)
    kolaj(K,sut,ck,Yz)
