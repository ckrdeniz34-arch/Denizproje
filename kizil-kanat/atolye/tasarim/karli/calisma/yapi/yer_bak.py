# yerleşimi gerçek arazide göster: yer_bak.py cikti.jpg sut yer 'ad=x,y,z,bx,by,bz,fov' ...
import sys, json; from bakk import *; from karli_yer import Yer
ck,sut,yer=sys.argv[1],int(sys.argv[2]),sys.argv[3].split(','); H=Yer(); K=json.load(open(VERI+'kale_karli.json')); W0,H0=(852,393) if sut<3 else (568,262)
S=None; yp=[]
for a in yer:
    p=H.yer[a]; c,s_=math.cos(p['yon']),math.sin(p['yon'])
    for q in K[a]['yapilar']: x,z=p['x']+q['sag']*c+q['ileri']*s_,p['z']+q['sag']*s_-q['ileri']*c; y=q['kot'] if 'kot' in q else (float(H.yuk(x,z)) if q.get('zemin') else p['y'])+q.get('dy',0); yp.append((q['tur'],x,y,z,p['yon']+q.get('don',0),q.get('sx',1.),q.get('gizle',())))
p=H.yer[yer[0]]; R=float(__import__('os').environ.get('YARI','420')); im=[]; ad=[]; b=(p['x']-R,p['x']+R,p['z']-R,p['z']+R)
for a in sys.argv[4:]:
    n,v=a.split('='); v=[float(t) for t in v.split(',')]; s=Sahne('ayaz'); arazi(s,*b); say=[0,0]
    for t,x,y,z,yo,sx,g in yp: d=max(math.dist((x,y,z),v[:3])-model(t,KL if os.path.exists(f'{KL}yapi_{t}.kkv') else VERI)['bilgi']['r']*.6,0); lod=0 if d<150 else 1 if d<430 else 2; ekle(s,t,x,y,z,yo,lod=lod,sx=sx,gizle=g)
    s.kur(); im.append(s.ciz(None,v[:3],v[3:6],v[6],W0,H0)); ad.append(n)
kolaj(im,sut,ck,ad)
