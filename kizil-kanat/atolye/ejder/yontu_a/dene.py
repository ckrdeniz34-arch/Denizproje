"""Hızlı deneme ağı: python dene.py cikti.npz [h mm] [bölge] [açılar] [resim eni] [renkli mi 0/1] [parcasiz]  bölge: hepsi, govde, on, arka, kafa, ayak, kuyruk ya da x1,y0,y1,z0,z1"""
import sys, time, numpy as np
t=time.time(); import alan as AL, numba, sekil; numba.set_num_threads(2)
BOL=dict(hepsi=(1.75,-3.35,2.9,-8.3,11.8),govde=(1.75,-1.75,1.9,-3.6,3.6),on=(1.75,-3.35,1.6,-3.2,.4),arka=(1.75,-3.35,1.2,.6,4.2),kafa=(.9,1.0,2.9,-8.2,-5.6),boyun=(1.0,-.6,2.6,-6.6,-2.2),ayak=(1.5,-3.35,-1.7,-2.8,-.5),ayak2=(1.5,-3.35,-1.7,.9,3.3),kuyruk=(1.2,-1,1.2,2.4,11.8),kuyruku=(.6,-.6,.6,8.6,11.8))
def tam(P,F,orta):
    n=len(P); yeni=np.full(n,-1); yan=~orta; yeni[yan]=n+np.arange(yan.sum()); yeni[orta]=np.nonzero(orta)[0]; return np.concatenate([P,P[yan]*[-1,1,1]]),np.concatenate([F,yeni[F][:,::-1]])
if __name__=='__main__':
    k=sekil.hepsi(); A=k.paket(); print('kurulum %.1f s, %d parça, %d işlem'%(time.time()-t,len(k.pi),len(k.oi)),flush=True)
    h=float(sys.argv[2])/1000 if len(sys.argv)>2 else .025; b=sys.argv[3] if len(sys.argv)>3 else 'hepsi'; b=BOL[b] if b in BOL else tuple(map(float,b.split(',')))
    P,F,orta,s=AL.cikar(A,h,((b[0],),b[1:3],b[3:5])); poz=[a[4:] for a in sys.argv if a.startswith('poz:')]
    if poz:  # bölge ağını pozla: ağırlıkları hesapla, döndür
        import yap as Y, poz as PZ, bakis, oznitelik as OZ; N=bakis.vnorm(P,F); N[orta,0]=0; D=OZ.hesapla(k,P,N,F,None); P,F,D=Y.aynala(P,F,orta,D); TP=Y.parcalar(k,P,D); np.savez('t_govde.npz',v=P.astype(np.float32),f=F.astype(np.int32),**D); np.savez('t_parca.npz',**TP); P=PZ.pozla(P,D['kb'],D['ka'],PZ.POZ[poz[0]])
    else: P,F=tam(P,F,orta)
    np.savez(sys.argv[1],v=P.astype(np.float32),f=F.astype(np.int32),tur='govde'); 
    import parca as PC; pv=None
    if 'parcasiz' not in sys.argv:
        T=PC.hepsi(k); v,f,tip,kok=PC.topla(T); v=PZ.pozla(v,TP['kb'],TP['ka'],PZ.POZ[poz[0]]) if poz else v; m=(v[:,1]>b[1]-.3)&(v[:,1]<b[2]+.6)&(v[:,2]>b[3]-.3)&(v[:,2]<b[4]+.9); f=f[m[f].all(1)]; r,pr=PC.renkle(v,tip,kok); np.savez(sys.argv[1].replace('.npz','_p.npz'),v=v.astype(np.float32),f=f.astype(np.int32),renk=r.astype(np.float32),puruz=pr.astype(np.float32),tur='boynuz'); pv=(v,f,r,pr)
    print('ağ+parça %.1f s, %d üçgen'%(time.time()-t,len(F)),flush=True)
    if len(sys.argv)>4 and sys.argv[4]!='-':
        import bakis; L=[(P,F,np.full((len(P),3),(.22,.028,.018)),None)]+([pv] if pv else [])
        if 'kol' in sys.argv:
            d=np.load('kol.npz'); L.append((d['v'],d['f'],np.full((len(d['v']),3),(.10,.02,.016)),None)); d=np.load('zar.npz'); f_=d['f']; L.append((d['v'],np.concatenate([f_,f_[:,::-1]]),np.full((len(d['v']),3),(.42,.09,.03)),None))
        en=int(sys.argv[5]) if len(sys.argv)>5 else 760; bakis.resim(L,sys.argv[4].split(','),sys.argv[1].replace('.npz','.png'),en=en,kil='renkli' not in sys.argv)
    print('toplam %.1f s'%(time.time()-t))
