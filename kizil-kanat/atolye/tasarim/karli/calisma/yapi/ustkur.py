# bütün karli yamalarını (S/karli/yama_*.md) bir örtü klasörüne uygular: ustkur.py cikti_klasoru [yalnız ad ...]
import sys, re, os, glob
K='/home/user/Denizproje/kizil-kanat/'; S='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/'; ck=sys.argv[1]; yal=sys.argv[2:]
for f in sorted(glob.glob(S+'yama_*.md')):
    ad=os.path.basename(f)[5:-3].split('_')[0]; h={'dene':'dene.html','index':'index.html'}.get(ad); 
    if ad=='yayinla': continue
    h=h or ('css/%s'%ad[:-4]+'.css' if ad.endswith('-css') else 'js/%s.js'%ad)
    if yal and ad not in yal: continue
    c=os.path.join(ck,h); src=open(c if os.path.exists(c) and c in globals().get('yazilan',set()) else K+h).read(); t=open(f).read(); n=0; bad=0
    for e,y in re.findall(r'ESK[İI]:?\s*\n```[a-z]*\n(.*?)\n```\s*\n+YEN[İI]:?\s*\n```[a-z]*\n(.*?)\n```',t,re.S):
        k=src.count(e)
        if k!=1: bad+=1; print('  SORUN',os.path.basename(f),k,e[:70].replace('\n',' ')); continue
        src=src.replace(e,y); n+=1
    os.makedirs(os.path.dirname(c),exist_ok=True); open(c,'w').write(src); globals().setdefault('yazilan',set()).add(c); print(os.path.basename(f),'->',h,n,'parça',('%d sorun'%bad) if bad else '')
