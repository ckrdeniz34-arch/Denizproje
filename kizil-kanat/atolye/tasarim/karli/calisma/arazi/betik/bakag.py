# ağın hızlı bakışı (embree): kaya kaymasını oyuna gitmeden görmek için. bakag.py cikti.jpg sut 'satır,sütun aralığı ya da ag0' ad=x,y,z,yon,egim,fov ...
import sys, os, math, time
sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/arazi')
from ag_karli import *
from bak3b import Isin
from PIL import Image, ImageDraw
ck,sut,ne=sys.argv[1],int(sys.argv[2]),sys.argv[3]; g=np.array(kkv.oku(f'{VERI}/gok_ayaz.kkv')['bilgi']['gunYon'],float); t0=time.time()
if ne.startswith('ag'): q=np.load(f'{CALISMA}/karli_{ne}.npz'); P,F=q['P'].astype('f8'),q['F']; m=harita('karli'); B=buz_yap(m,np.load(f'{CALISMA}/karli_h.npy').astype('f4'))
else:
    a,b,c,d=[int(v) for v in ne.split(',')]; ku=KurKarli('karli'); B=ku.BUZ; print('kur',round(time.time()-t0,1)); Ps,Fs,o=[],[],0
    for ti in range(a,b):
        for tj in range(c,d): p,f,_=ku.pencere(ti*PB,ti*PB+PB,tj*PB,tj*PB+PB); Ps.append(p); Fs.append(f+o); o+=len(p)
    P,F=np.concatenate(Ps),np.concatenate(Fs); print('pencere',len(P),len(F),round(time.time()-t0,1))
kn=np.zeros_like(P); fn=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); [np.add.at(kn,F[:,k],fn) for k in range(3)]; kn/=np.linalg.norm(kn,axis=1)[:,None]+1e-9
I=Isin(P,F); W,h=(568,262) if sut>1 else (852,393); im=[]
for q in sys.argv[4:]:
    a,v=q.split('='); x,y,z,yo,eg,fv=[float(k) for k in v.split(',')]; yo,eg=math.radians(yo),math.radians(eg); f=np.array([math.sin(yo)*math.cos(eg),math.sin(eg),-math.cos(yo)*math.cos(eg)]); r=np.array([math.cos(yo),0,math.sin(yo)]); u=np.cross(r,f); th=math.tan(math.radians(fv)/2); px,py=np.meshgrid((np.arange(W*2)+.5)/W-1,1-(np.arange(h*2)+.5)/h); D=(f+px[...,None]*th*W/h*r+py[...,None]*th*u).reshape(-1,3); D/=np.linalg.norm(D,axis=1)[:,None]; O=np.tile([x,y,z],(len(D),1)).astype('f4'); q1=I.tam(O,D.astype('f4')); v1=q1['primID']>=0; T=np.where(v1,q1['tfar'],1e5); X=O+D*T[:,None]; fi=np.where(v1,q1['primID'],0); w1,w2=q1['u'][:,None],q1['v'][:,None]; N=kn[F[fi,0]]*(1-w1-w2)+kn[F[fi,1]]*w1+kn[F[fi,2]]*w2; N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; N*=np.sign(-(N*D).sum(1))[:,None]
    s=I.tam((X+N*.15+g*.3).astype('f4'),np.tile(g,(len(X),1)).astype('f4'))['primID']<0; ao=np.zeros(len(X)); rg=np.random.default_rng(1)
    for k in range(5): d=rg.normal(size=D.shape); d/=np.linalg.norm(d,axis=1)[:,None]; d+=N; q2=I.tam((X+N*.1).astype('f4'),d.astype('f4')); ao+=np.where(q2['primID']<0,1,np.clip(q2['tfar']/60,0,.8))
    ao/=5; n=fbm(X[:,0].astype('f4')[None],X[:,2].astype('f4')[None],7,3,9)[0]; kar=smooth(.52,.66,N[:,1]+.10*n); bz=buz_payi(X.astype('f8'),B); al=np.array([.07,.066,.066])*(1-kar[:,None])+np.array([.86,.88,.92])*kar[:,None]; al=al*(1-bz[:,None])+np.array([.42,.62,.74])*bz[:,None]; nl=np.maximum(N@g,0)*s; c=al*(nl[:,None]*np.array([1.55,1.28,.98])+(ao*(.45+.55*N[:,1]*.5+.27))[:,None]*np.array([.20,.30,.50])); tr=np.exp(-T*.0001)[:,None]; c=c*tr+(1-tr)*np.array([.42,.52,.68]); c=np.where(v1[:,None],c,np.array([.42,.58,.85])); c=(1-np.exp(-c*1.35))**(1/2.2); c=c.reshape(h,2,W,2,3).mean((1,3)); J=Image.fromarray((c*255).astype('u1')); ImageDraw.Draw(J).text((4,3),a,fill=(255,255,0)); im.append(J)
r=-(-len(im)//sut); K=Image.new('RGB',(W*sut,h*r)); [K.paste(J,((i%sut)*W,(i//sut)*h)) for i,J in enumerate(im)]; K.save(ck,quality=86); print(K.size,round(time.time()-t0,1))
