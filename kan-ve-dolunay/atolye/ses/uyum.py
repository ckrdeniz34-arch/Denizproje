"""Müziğin dizi dışı enerjisi: 12 perde payı, ölçü ölçü en güçlü sesler"""
import sys; from kit import *
AD='C C# D Eb E F F# G Ab A Bb B'.split(); DZ={'v':{2,3,6,7,9,10,0},'k':{2,4,5,7,9,11,0},'n':{2,7,9,0}}
for q in sys.argv[1:]:
    ad,d=q.split(':'); x=np.load(f'ara/{ad}.npy').astype(float).mean(0); O=160002; N=len(x)//O; top=np.zeros(12); L=[]
    for b in range(N):
        s=x[b*O:(b+1)*O]*np.hanning(O); X=np.abs(rfft(s))**2; f=np.fft.rfftfreq(O,1/SR); m=(f>130)&(f<1400); p=np.round(12*np.log2(f[m]/440)+69).astype(int)%12; c=np.bincount(p,X[m],12); top+=c; o=np.argsort(-c)[:5]; L.append(' '.join(AD[i] for i in o if c[i]>.03*c.max()))
    top/=top.sum(); dis=sum(top[i] for i in range(12) if i not in DZ[d]); print(ad,'dizi dışı %.1f%%'%(100*dis),{AD[i]:round(100*top[i]) for i in np.argsort(-top)[:9]}); print('   '+' | '.join(L))
