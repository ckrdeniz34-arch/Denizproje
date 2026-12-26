import sys, heapq, math, json, numpy as np
sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/yapi')
from karli_yer import *
from scipy import ndimage as nd
import numba as nb
Y=Yer(); X0,X1,Z0,Z1=40,420,-1420,-1100
P,F=Y.ag(X0-10,X1+10,Z0-10,Z1+10); sc,_m=isinci(P,F); xs=np.arange(X0,X1+.1,1.); zs=np.arange(Z0,Z1+.1,1.); X,Z=np.meshgrid(xs,zs); O=np.stack([X.ravel(),np.full(X.size,1500.),Z.ravel()],1).astype('f4'); t=sc.run(O,np.tile(np.array([0,-1,0],'f4'),(len(O),1)),dists=np.full(len(O),1e5,'f4'),query='DISTANCE'); H=np.where(t<1e4,1500-t,900.).reshape(X.shape).astype(np.float64); np.savez('yol_h.npz',H=H,xs=xs,zs=zs)
Hs=nd.gaussian_filter(H,1.0)
@nb.njit(cache=False)
def ara(H,si,sj,ei,ej,kd,smax):
    nz,nx=H.shape; G=np.full((nz,nx),1e18); PR=np.full((nz,nx),-1,np.int64); G[sj,si]=0.; h=[(0.,si+sj*nx)]
    D=[(a,b) for a in range(-3,4) for b in range(-3,4) if (a or b) and not (a%2==0 and b%2==0 and (a or b)) and not (a%3==0 and b%3==0)]
    while h:
        c,k=heapq.heappop(h); i=k%nx; j=k//nx
        if c>G[j,i]+1e-9: continue
        if i==ei and j==ej: break
        for a,b in D:
            x=i+a; z=j+b
            if x<0 or z<0 or x>=nx or z>=nz: continue
            L=math.sqrt(a*a+b*b); s=abs(H[z,x]-H[j,i])/L; hm=(H[z,x]+H[j,i])/2; m=H[(j+z)//2,(i+x)//2]; g=abs(m-hm)
            if s>smax: s=s*4
            w=L*(1+kd*(s/.62)**3+g*2.5); q=c+w
            if q<G[z,x]: G[z,x]=q; PR[z,x]=k; heapq.heappush(h,(q,x+z*nx))
    o=[]; k=ei+ej*nx
    while k>=0: o.append(k); k=PR[k//nx,k%nx]
    return o[::-1],G[ej,ei]
def yol(a,b):
    o,c=ara(Hs,int(a[0]-X0),int(a[1]-Z0),int(b[0]-X0),int(b[1]-Z0),1.,1.25); nx=len(xs); return [(X0+k%nx,Z0+k//nx) for k in o],c
Q=[(230,-1165),(286,-1308),(122,-1300),(139,-1350)]
Q=[(230,-1165),(285,-1306)],[(230,-1165),(125,-1303)],[(125,-1303),(139,-1352)],[(285,-1306),(125,-1303)],[(285,-1318),(287,-1352)]
R={}
for n,(a,b) in enumerate(Q):
    p,c=yol(a,b); y=[Hs[int(z-Z0),int(x-X0)] for x,z in p]; L=sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1)); s=[(y[i+1]-y[i])/max(math.dist(p[i],p[i+1]),.1) for i in range(len(p)-1)]; print(n,a,b,'uz',round(L),'kot',round(y[0]),round(y[-1]),'tepe',round(max(y)),'dip',round(min(y)),'en dik',np.percentile(np.abs(s),[50,80,95,100]).round(2),'nokta',len(p)); R[n]=[(x,round(h,1),z) for (x,z),h in zip(p,y)]; print('   ',[(x,round(h),z) for (x,z),h in list(zip(p,y))[::12]])
json.dump(R,open('yollar.json','w'))
