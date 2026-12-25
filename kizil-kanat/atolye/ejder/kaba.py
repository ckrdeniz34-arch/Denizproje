import json,numpy as np
D=json.load(open('/home/user/Denizproje/kizil-kanat/atolye/ejder/iskelet.json')); P={b['ad']:np.array(b['p']) for b in D['kemik']}; U={k:np.array(v) for k,v in D['uc'].items()}
V=[];F=[]
def halka(R): # R: halkalar listesi (n,3)
    o=sum(len(v) for v in V); n=len(R[0]); V.extend(R)
    for i in range(len(R)-1):
        for j in range(n): a=o+i*n+j; b=o+i*n+(j+1)%n; c=a+n; d=b+n; F.extend([(a,b,c),(b,d,c)])
t=np.linspace(0,2*np.pi,24,endpoint=False)
K=np.array(D['kesit']); z=np.linspace(K[0,0],K[-1,0],90); I=[np.interp(z,K[:,0],K[:,i]) for i in range(1,5)]
halka([np.stack([I[1][i]*np.cos(t),I[0][i]+np.where(np.sin(t)>0,I[2][i],I[3][i])*np.sin(t),np.full(24,z[i])],1) for i in range(90)])
def tup(pts,r):
    R=[]
    for i,p in enumerate(pts):
        d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d/=np.linalg.norm(d); a=np.cross(d,[0,1,.01]); a/=np.linalg.norm(a); b=np.cross(d,a); R.append(p+r[i]*(np.cos(t)[:,None]*a+np.sin(t)[:,None]*b))
    halka(R)
tup([P['kafa'],P['kafa']+[0,.12,-.6],P['kafa']+[0,-.05,-1.2],U['burun']],[.34,.42,.25,.12])
for s in 'rl':
    tup([P['kol_'+s],P['onkol_'+s],P['bilek_'+s]],[.36,.26,.17])
    for q in ('p1','p2','p3','p4'): tup([P['bilek_'+s],P[q+'b_'+s],P[q+'c_'+s],U[q+'_'+s]],[.12,.09,.06,.02])
    tup([P['on1_'+s],P['on2_'+s],P['on3_'+s],P['onp2_'+s],U['onp2_'+s]],[.36,.24,.16,.14,.03]); tup([P['ar1_'+s],P['ar2_'+s],P['ar3_'+s],P['arp2_'+s],U['arp2_'+s]],[.55,.34,.19,.17,.03])
np.savez('kaba_govde.npz',v=np.concatenate(V),f=np.array(F),tur='govde')
V=[];F=[]
for s in 'rl':
    yel=[[U['zar_on_'+s],P['kol_'+s],P['onkol_'+s],P['bilek_'+s]]]; b=P['bilek_'+s]
    def dil(a,b2,n=12,m=8):
        o=len(V)
        for i in range(n+1):
            for j in range(m+1): V.append((a(i/n)*(1-j/m)+b2(i/n)*(j/m)))
        for i in range(n):
            for j in range(m): q=o+i*(m+1)+j; F.extend([(q,q+1,q+m+1),(q+1,q+m+2,q+m+1)])
    def zinc(L): L=np.array(L); u=np.linspace(0,1,len(L)); return lambda t: np.array([np.interp(t,u,L[:,k]) for k in range(3)])
    f={q:zinc([b,P[q+'b_'+s],P[q+'c_'+s],U[q+'_'+s]]) for q in ('p1','p2','p3','p4')}
    for a,c in (('p1','p2'),('p2','p3'),('p3','p4')): dil(f[a],f[c])
    dil(zinc([b,P['onkol_'+s],P['kol_'+s]]),zinc([U['p4_'+s],(U['p4_'+s]+U['zar_govde_'+s])/2+[0,0,-.8],U['zar_govde_'+s]])); dil(zinc([b,(b+U['zar_on_'+s])/2,U['zar_on_'+s]]),zinc([b,P['onkol_'+s],P['kol_'+s]]),12,4)
np.savez('kaba_zar.npz',v=np.array(V),f=np.array(F),tur='zar')
