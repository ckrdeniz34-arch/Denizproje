"""Herkesin yamasıyla, yapılarla: tum.py cik.jpg [--sut 2] [--olcek .7] kamera ..."""
import os, subprocess, sys
from PIL import Image, ImageDraw
T='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/arazi'; a=sys.argv[1:]; s=dict(sut=2,olcek=.7,js='',en=852,boy=393); d=[]; i=0
while i<len(a):
    if a[i].startswith('--'): s[a[i][2:]]=type(s[a[i][2:]])(a[i+1]); i+=2
    else: d.append(a[i]); i+=1
cik,kam=d[0],[(k.split('=')[0],[float(v) for v in k.split('=')[1].split(',')]) for k in d[1:]]
kod="KK.Kalite.duzey=2; await Dene.kur({ gok: 'ayaz', harita: 'karli', su: { hal: 'karli' } }); KK.C.foto=2; await KK.Bitki.yukle('karli'); const K = await KK.Y.json('kale_karli.json'), HJ = KK.Arazi.harita; await KK.Yapi.yukle(null, K); const LL = { yapilar: [], makineler: [], mangalar: [], canlilar: [], esyalar: [] }; for (const a in K) if (HJ.yer[a]) KK.Yapi.yerlestir(LL, HJ.yer[a], K[a]);"+s['js']+"\nconst SAY=[];"+''.join(f"Dene.kam({k[0]}, Math.max({k[1]}, KK.Arazi.yuk({k[0]}, {k[2]}) + 3), {','.join(str(v) for v in k[2:])}); Dene.kare(2); await cek('k{i}'); SAY.push(['{n}', KK.C.sayac.ucgen, KK.C.sayac.cagri]);\n" for i,(n,k) in enumerate(kam))+"return JSON.stringify([SAY, KK.hatalar || []]);"
g=T+'/'+cik.rsplit('.',1)[0]; open(g+'_k.js','w').write(kod); r=subprocess.run(['node','/home/user/Denizproje/kizil-kanat/atolye/motor/foto.cjs',g+'.png','--kod',g+'_k.js','--ust',T+'/hepsi','--en',str(s['en']),'--boy',str(s['boy']),'--sure','500'],capture_output=True,text=True); print(r.stdout[-1500:],r.stderr[-300:]); os.remove(g+'_k.js'); im=[]
for i in range(len(kam)):
    f=f'{g}-k{i}.png'
    if os.path.exists(f): im.append((kam[i][0],Image.open(f).convert('RGB').copy())); os.remove(f)
n=s['sut']; w,h=int(s['en']*s['olcek']),int(s['boy']*s['olcek']); S=Image.new('RGB',(w*n,h*-(-len(im)//n)))
for i,(ad,m) in enumerate(im): m=m.resize((w,h),Image.LANCZOS); ImageDraw.Draw(m).text((6,4),ad,fill=(255,255,0)); S.paste(m,(i%n*w,i//n*h))
S.save(g+'.jpg',quality=90); print(S.size)
