# gerçek yeri oyun düzleminde göster: ışık (güneş 52/14), eş yükselti, sayılar, istenen yerler
import sys, os, json, math
sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/arazi'); os.environ.setdefault('ARAZI_CALISMA','/tmp/claude-0/s/783266936784/scratchpad/ej/karli/arazi/is')
from ortak import *; import yukseklik as yk
a=json.loads(sys.argv[1]); A=np.load(f"genel/{a['d']}.npy"); X0,Y1,S=a['k']; n=a.get('n',1024); c,d=izgara(n); X,Z=np.meshgrid(c,c); t=math.radians(a.get('yon',0)); f=(math.sin(t),math.cos(t)); r=(math.cos(t),-math.sin(t)); q=a.get('yatay',1.); kx,kz=a['ch']; E0,N0=a['cd']; X2=X*(-1 if a.get('ayna') else 1)
E=E0+((X2-kx)*r[0]-(Z-kz)*f[0])/q; N=N0+((X2-kx)*r[1]-(Z-kz)*f[1])/q
H=map_coordinates(np.nan_to_num(A,nan=float(np.nanmin(A))),[(Y1-N)/S-.5,(E-X0)/S-.5],order=1,mode='nearest').astype('f4'); H=(H-a['su'])*a.get('dikey',1.)
Y={'basla':(-200,1800),'esik':(-120,1150),'gol':(150,150),'kamp1':(-520,420),'kamp2':(640,-150),'kopru':(100,-560),'surlar':(50,-760),'dev':(-430,-700),'manastir':(60,-1300),'raf':(980,600)}
yk.ciz(H,sys.argv[2],{k:dict(x=v[0],z=v[1]) for k,v in Y.items()},dict(gok='gok_ayaz'),boy=a.get('boy',1400)); print(H.min(),H.max(),{k:round(float(ornek(H,[v[0]],[v[1]])[0])) for k,v in Y.items()})
