# yerlerin gerçek arazi kesitleri: plan (kot çizgili) görüntüler
import sys, json, math, numpy as np
sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye')
import kkv
from PIL import Image, ImageDraw
K='/home/user/Denizproje/kizil-kanat/'
d=kkv.oku(K+'veri/arazi_karli.kkv'); H=d['yer'].astype('f4')*d['bilgi']['olcek']
h=json.load(open(K+'veri/harita_karli.json'))
def yuk(x,z):
    n=1024; i=np.clip((np.asarray(x,float)+2048)/4-.5,0,n-1.001); j=np.clip((np.asarray(z,float)+2048)/4-.5,0,n-1.001); a,b=i.astype(int),j.astype(int); u,v=i-a,j-b
    return (H[b,a]*(1-u)+H[b,a+1]*u)*(1-v)+(H[b+1,a]*(1-u)+H[b+1,a+1]*u)*v
if __name__=='__main__':
    print({k:(v.shape,str(v.dtype)) for k,v in d.items() if hasattr(v,'shape')}, d['bilgi'].keys())
    P=[]
    for ad,cx,cz,R in (('manastir',212,-1350,190),('surlar',268,-740,240),('kopru',246,-562,130),('kamp1',-322,492,110)):
        n=560; g=np.linspace(-R,R,n); X,Z=np.meshgrid(cx+g,cz+g); Y=yuk(X,Z); gy,gx=np.gradient(Y,2*R/n); s=np.clip(.55+(-gx*.6+ gy*.5)*.35/np.sqrt(1+gx*gx+gy*gy)*1.6,0,1)
        im=np.stack([s*255]*3,-1); st=10 if R>150 else 5
        c=np.floor(Y/st); e=(c!=np.roll(c,1,0))|(c!=np.roll(c,1,1)); im[e]=im[e]*.45+np.array([20,60,140])*.55
        c=np.floor(Y/(st*5)); e=(c!=np.roll(c,1,0))|(c!=np.roll(c,1,1)); im[e]=[200,40,30]
        I=Image.fromarray(im.astype('u1')); D=ImageDraw.Draw(I)
        for q in range(-R//20*20,R+1,20):
            a=(q+R)/(2*R)*n; D.line([a,0,a,5],fill=(0,0,0)); D.line([0,a,5,a],fill=(0,0,0))
            if q%40==0: D.text((a+1,5),str(cx+q),fill=(0,0,0)); D.text((6,a-5),str(cz+q),fill=(0,0,0))
        for k,p in h['yer'].items():
            a,b=(p['x']-cx+R)/(2*R)*n,(p['z']-cz+R)/(2*R)*n
            if 0<a<n and 0<b<n: D.ellipse([a-3,b-3,a+3,b+3],fill=(255,220,0)); D.text((a+4,b-5),k,fill=(120,0,120)); D.line([a,b,a+14*math.sin(p.get('yon',0)),b-14*math.cos(p.get('yon',0))],fill=(255,0,255))
        D.text((n-90,n-14),ad,fill=(255,0,0)); P.append(I)
    T=Image.new('RGB',(1130,1130)); [T.paste(i,((k%2)*568,(k//2)*568)) for k,i in enumerate(P)]; T.save('plan.jpg',quality=90)
