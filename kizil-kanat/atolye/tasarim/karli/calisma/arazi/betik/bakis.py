# yükseklik alanından hızlı ön izleme (oyunun çizeri değil): kar/kaya, güneş gölgesi, gök açıklığı, hava. bakis.py AD cikti.jpg sut ad=x,y,z,yon,egim,fov ...
import sys, os, math, time
sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/arazi')
from ortak import *
from PIL import Image, ImageDraw
nb.set_num_threads(3)
@nb.njit(cache=True)
def bil(H,x,z,d):
    n=H.shape[0]; u=(x+2048.)/d-.5; v=(z+2048.)/d-.5; u=min(max(u,0.),n-1.001); v=min(max(v,0.),n-1.001); i=int(u); j=int(v); u-=i; v-=j
    return (H[j,i]*(1-u)+H[j,i+1]*u)*(1-v)+(H[j+1,i]*(1-u)+H[j+1,i+1]*u)*v
@nb.njit(cache=True,parallel=True)
def cek(H,S,U,O,d,W,h,c,yaw,pit,fov,sun):
    o=np.zeros((h,W,3),np.float32); cy,sy=math.cos(yaw),math.sin(yaw); cp,sp=math.cos(pit),math.sin(pit); f=(sy*cp,sp,-cy*cp); r=(cy,0.,sy); u=(-sy*sp,cp,cy*sp); th=math.tan(fov/2); do=4096./O.shape[0]; ds=4096./S.shape[0]
    for y in nb.prange(h):
        for x in range(W):
            a=(2*(x+.5)/W-1)*th*W/h; b=(1-2*(y+.5)/h)*th; dx=f[0]+r[0]*a+u[0]*b; dy=f[1]+r[1]*a+u[1]*b; dz=f[2]+r[2]*a+u[2]*b; L=math.sqrt(dx*dx+dy*dy+dz*dz); dx/=L; dy/=L; dz/=L; t=1.; hit=False; e=0.; k=0
            while t<6000 and k<700:
                k+=1; px=c[0]+dx*t; pz=c[2]+dz*t; py=c[1]+dy*t
                if abs(px)>2047 or abs(pz)>2047: break
                g=py-max(bil(H,px,pz,d),0.)
                if g<0: hit=True; break
                if py>1000 and dy>0: break
                e=t; t+=max(max(g*.42,.0012*t),.35)
            mu=dx*sun[0]+dy*sun[1]+dz*sun[2]; sk0=.30+.5*math.exp(-max(dy,0.)*3.5); gl=.9*max(mu,0.)**60+.25*max(mu,0.)**8; sr=.42*sk0*1.4+gl*1.; sg=.62*sk0*1.4+gl*.85; sb=.95*sk0*1.4+gl*.65
            if not hit: o[y,x,0]=sr; o[y,x,1]=sg; o[y,x,2]=sb; continue
            A=e; B=t
            for q in range(9):
                m=(A+B)/2
                if c[1]+dy*m-max(bil(H,c[0]+dx*m,c[2]+dz*m,d),0.)<0: B=m
                else: A=m
            t=B; px=c[0]+dx*t; pz=c[2]+dz*t; py=c[1]+dy*t; ep=max(d*.8,t*.0012); g1=(bil(H,px+ep,pz,d)-bil(H,px-ep,pz,d))/(2*ep); g2=(bil(H,px,pz+ep,d)-bil(H,px,pz-ep,d))/(2*ep); nl=1/math.sqrt(1+g1*g1+g2*g2); nx=-g1*nl; ny=nl; nz=-g2*nl
            su=py<.3 and bil(H,px,pz,d)<0; s0=bil(S,px,pz,ds); uu=bil(U,px,pz,ds); w=.8+.007*uu; sh=min(max((py-s0+w)/(2*w),0.),1.); ao=bil(O,px,pz,do); rk=min(max((ny-.62)/.10,0.),1.)
            if su: al=(.05,.08,.11); nx=0.; ny=1.; nz=0.
            else: al=(.075+.80*rk,.070+.81*rk,.068+.83*rk)
            q=max(nx*sun[0]+ny*sun[1]+nz*sun[2],0.)*sh; am=(.35+.65*ny)*ao; cr=al[0]*(q*1.55+am*.20); cg=al[1]*(q*1.28+am*.30); cb=al[2]*(q*.98+am*.50); T=math.exp(-t*.00010); ha=(1-T); o[y,x,0]=cr*T+ha*(.42+gl*.5); o[y,x,1]=cg*T+ha*(.52+gl*.42); o[y,x,2]=cb*T+ha*(.68+gl*.3)
    return o
def hazir(ad,dos=None):
    H=np.load(dos or f'{CALISMA}/{ad}_h.npy').astype('f4'); g=kkv.oku(f'{VERI}/gok_ayaz.kkv')['bilgi']['gunYon']; k=np.maximum(H[::2,::2],0); S,U=gunes_golge(np.ascontiguousarray(k),4.,*g); O=acik(np.ascontiguousarray(np.maximum(H.reshape(512,4,512,4).mean((1,3)),0)).astype('f4'),8.,12,1200.); return H,S,U,O,np.array(g,float)
if __name__=='__main__':
    ad,ck,sut=sys.argv[1],sys.argv[2],int(sys.argv[3]); H,S,U,O,g=hazir(ad); im=[]; W,h=(568,262) if sut>1 else (852,393)
    for q in sys.argv[4:]:
        a,v=q.split('='); v=[float(z) for z in v.split(',')]; x,y,z,yo,eg,fv=(v+[0,-6,56])[:6] if len(v)<6 else v; zem=float(bil(H,x,z,2.)); y=max(y,zem+6); p=cek(H,S,U,O,2.,W*2,h*2,np.array([x,y,z]),math.radians(yo),math.radians(eg),math.radians(fv),g); p=p.reshape(h,2,W,2,3).mean((1,3)); p=1-np.exp(-p*1.35); p=np.clip(p,0,1)**(1/2.2); I=Image.fromarray((p*255).astype('u1')); D=ImageDraw.Draw(I); D.text((4,3),f'{a} {v} zemin {zem:.0f}',fill=(255,255,0)); im.append(I)
    r=-(-len(im)//sut); K=Image.new('RGB',(W*sut,h*r)); [K.paste(I,((i%sut)*W,(i//sut)*h)) for i,I in enumerate(im)]; K.save(ck,quality=86); print(K.size)
