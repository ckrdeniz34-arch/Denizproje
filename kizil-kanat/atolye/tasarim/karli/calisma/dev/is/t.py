import sys, time, numpy as np; sys.path.insert(0,'/home/user/Denizproje/kizil-kanat/atolye/akdev'); from yontu import *; from ag import kaynas; import fast_simplification as fs, inspect
O=parcalar()
for a in ('kafa','kol_r'):
    q=O[a]; v,f,s=cikar(q['P'],q['D'],q['Q'],LT,q['L'],.12,q['B'],1.35); print(a,len(f))
    for ag in (4,7,9):
        t=time.time(); v2,f2=fs.simplify(v.astype(np.float32),f.astype(np.int32),target_count=1500,agg=ag); print(ag,len(f2),round(time.time()-t,2))
    e=np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); u,c=np.unique(e,axis=0,return_counts=True); print('kenar',np.unique(c,return_counts=True))
