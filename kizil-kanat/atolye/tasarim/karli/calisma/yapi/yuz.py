import sys; sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/yapi')
from karli_yer import *
y=Yer(); p=y.yer['manastir']; P,F=y.ag(20,440,-1640,-1100); sc,_m=isinci(P,F); c,q=math.cos(p['yon']),math.sin(p['yon'])
def dun(s,f): return p['x']+s*c+f*q, p['z']+s*q-f*c
S=np.arange(-100,121,8)
print('ON YAR: ileri (sag sutun, y satir); disaridan ice isin'); print('y\\sag',*[f'{int(s):4d}' for s in S])
for yy in (396,391,388,384,380,375,370,365,360,355,350,345,340,330,320):
    O=np.array([[*dun(s,130)] for s in S]); O=np.stack([O[:,0],np.full(len(S),yy),O[:,1]],1).astype('f4'); D=np.tile(np.array([-q,0,c],'f4'),(len(S),1)); t=sc.run(O,D,dists=np.full(len(S),1e5,'f4'),query='DISTANCE'); print(yy,' ',*[f'{int(round(130-a)) if a<1e4 else 999:4d}' for a in t])
print('ARKA YAR: ileri; rafin ustunden arkaya isin (ileri=0dan)')
for yy in (391,395,400,405,410,416,422,430,440,450,460,470):
    O=np.array([[*dun(s,5)] for s in S]); O=np.stack([O[:,0],np.full(len(S),yy),O[:,1]],1).astype('f4'); D=np.tile(np.array([-q,0,c],'f4'),(len(S),1)); t=sc.run(O,D,dists=np.full(len(S),1e5,'f4'),query='DISTANCE'); print(yy,' ',*[f'{int(round(5-a)) if a<1e4 else 999:4d}' for a in t])
print('BATI YAR (sag+): sag; ileri sutun'); FF=np.arange(-30,31,6); print('y\\ileri',*[f'{int(s):4d}' for s in FF])
for yy in (391,396,404,412,420,430,440,450):
    O=np.array([[*dun(0,f)] for f in FF]); O=np.stack([O[:,0],np.full(len(FF),yy),O[:,1]],1).astype('f4'); D=np.tile(np.array([c,0,q],'f4'),(len(FF),1)); t=sc.run(O,D,dists=np.full(len(FF),1e5,'f4'),query='DISTANCE'); print(yy,' ',*[f'{int(round(a)) if a<1e4 else 999:4d}' for a in t])
