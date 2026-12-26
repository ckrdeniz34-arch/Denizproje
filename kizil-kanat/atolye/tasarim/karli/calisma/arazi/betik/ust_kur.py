# karli/yama_*.md yamalarını paylaşılan dosyaların şimdiki hâline uygular, arazi/ust/ altına yazar (paylaşılana dokunmaz). ust_kur.py [yalnız: 13-arazi,14-su ...]
import re,sys,os,glob,subprocess
K='/home/user/Denizproje/kizil-kanat/'; L='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/'; U=L+'arazi/ust/'; yalniz=None if 'hepsi' in sys.argv else ['yama_'+a+'.md' for a in ('05-yukle','12-gok','13-arazi','14-su','15-bitki','dene','index')]; D={}; kotu=0
for f in sorted(glob.glob(L+'yama_*.md')):
    if yalniz and not any(f.endswith(y) for y in yalniz) or 'REHBER' in f: continue
    m=open(f).read(); ad=re.search(r'((?:js|css|atolye)/[\w./-]+\.(?:js|css|py)|index\.html|dene\.html)',m.split('\n')[0]).group(1)
    s=D.get(ad) or open(K+ad).read(); n=0
    for e,y in re.findall(r'(?:ESK[İI]|BUL):?[^\n]*\n+```\w*\n([\s\S]*?)\n```\s*\n+(?:YEN[İI]|YER[İI]NE):?[^\n]*\n+```\w*\n([\s\S]*?)\n```',m):
        if len(y)>len(e) and y in s: n+=1; continue
        c=s.count(e)
        if c!=1: print('KUSUR',os.path.basename(f),c,'kez:',e[:90].replace('\n','|')); kotu+=1; continue
        s=s.replace(e,y); n+=1
    D[ad]=s; print(os.path.basename(f),'->',ad,n)
for ad,s in D.items():
    os.makedirs(os.path.dirname(U+ad),exist_ok=True); open(U+ad,'w').write(s)
    if ad.endswith('.js'): r=subprocess.run(['node','--check',U+ad],capture_output=True,text=True); print(r.stderr[:400]) if r.returncode else None
sys.exit(kotu)
