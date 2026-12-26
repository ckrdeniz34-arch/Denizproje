# genel bakış resmi: ışıklı tepe gölgesi + yükselti rengi + UTM ızgarası. tepe.py ad x0 y1 adim cikti [kes x0 y0 x1 y1]
import sys, numpy as np
from PIL import Image, ImageDraw
ad=sys.argv[1]; X0,Y1,S=map(int,sys.argv[2:5]); c=sys.argv[5]; A=np.load(f'genel/{ad}.npy'); k=[int(v) for v in sys.argv[6:10]]; ez=int(sys.argv[10]) if len(sys.argv)>10 else 1000
if k: A=A[(Y1-k[3])//S:(Y1-k[1])//S,(k[0]-X0)//S:(k[2]-X0)//S]; X0,Y1=k[0],k[3]
B=np.where(np.isnan(A),np.nanmin(A),A); gy,gx=np.gradient(B,S); n=1/np.sqrt(1+gx*gx+gy*gy)
def g(az,al): az,al=np.radians(az),np.radians(al); return np.clip((-gx*np.sin(az)*np.cos(al)+gy*np.cos(az)*np.cos(al)+np.sin(al))*n,0,1)
h=.6*g(45,30)+.4*g(315,40); e=np.clip((B-np.percentile(B,2))/(np.percentile(B,99.5)-np.percentile(B,2)),0,1)[...,None]; r=(1-e)*np.array([.55,.75,.55])+e*np.array([1,.95,.9]); im=(h[...,None]*r*1.15).clip(0,1); fl=n>.9998; im[fl]=[.25,.5,.95]
o=max(1,int(round(1500/max(B.shape)))) if max(B.shape)<1500 else 1; I=Image.fromarray((im*255).astype('u1')).resize((B.shape[1]*o,B.shape[0]*o)); D=ImageDraw.Draw(I); p=o/S
for x in range(-(-X0//ez)*ez,X0+B.shape[1]*S,ez): D.line([((x-X0)*p,0),((x-X0)*p,I.size[1])],fill=(200,60,60)); D.text(((x-X0)*p+2,2),str(x),fill=(255,255,0))
for y in range(-(-(Y1-B.shape[0]*S)//ez)*ez,Y1,ez): D.line([(0,(Y1-y)*p),(I.size[0],(Y1-y)*p)],fill=(200,60,60)); D.text((2,(Y1-y)*p+2),str(y),fill=(255,255,0))
st=ez//2 if len(k) else ez
for x in range(-(-X0//st)*st+st//2,X0+B.shape[1]*S,st):
    for y in range(-(-(Y1-B.shape[0]*S)//st)*st+st//2,Y1,st):
        i,j=int((Y1-y)/S),int((x-X0)/S)
        if 0<=i<B.shape[0] and 0<=j<B.shape[1]: D.text(((x-X0)*p-10,(Y1-y)*p-5),'%d'%B[i,j],fill=(0,255,255))
I.save(c,quality=88); print(I.size)
