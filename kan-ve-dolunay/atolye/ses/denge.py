import sys; from kit import *
x,_=oku('wav/m_efk.wav'); m,_=oku('wav/m_muz.wav'); h,_=oku('wav/m_hep.wav'); print(f'hepsi LUFS {lufs(h):.1f} tepe {20*np.log10(np.abs(h).max()):.1f} | efekt {lufs(x):.1f} | müzik {lufs(m):.1f}')
for q in sys.argv[1:]:
    ad,t=q.split(':'); i=ns(float(t)); a=x[:,i:i+ns(.15)]; b=m[:,i:i+ns(.15)]; ph=lambda q: 20*np.log10(np.sqrt(np.mean(np.stack([telefon(c) for c in q])**2))+1e-9); print(f'{ad:8s} efekt tepe {20*np.log10(np.abs(a).max()+1e-9):.0f}  telefonda efekt {ph(a):.0f} müzik {ph(b):.0f}  fark {ph(a)-ph(b):+.0f}')
