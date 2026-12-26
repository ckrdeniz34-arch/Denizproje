"""Karlı haritanın oyundaki resimleri: cek.py cik.jpg [--sut 2] [--en 852] [--boy 393] [--bitki 0|1] [--su 0|1] [--kalite 2] [--olcek .7] [--js '...'] kamera ...   kamera: ad=x,y,z,yon,egim,aci"""
import os, subprocess, sys
from PIL import Image, ImageDraw
T='/tmp/claude-0/s/783266936784/scratchpad/ej/karli/arazi'; a=sys.argv[1:]; s=dict(sut=2,en=852,boy=393,bitki=0,su=1,kalite=2,js='',olcek=.7,foto=2,gok='ayaz',say=0); d=[]; i=0
while i<len(a):
    if a[i].startswith('--'): s[a[i][2:]]=type(s[a[i][2:]])(a[i+1]); i+=2
    else: d.append(a[i]); i+=1
cik,kam=d[0],[(k.split('=')[0],[float(v) for v in k.split('=')[1].split(',')]) for k in d[1:]]
kod=f"KK.Kalite.duzey={s['kalite']}; await Dene.kur({{ gok: '{s['gok']}', harita: 'karli'{', su: { hal: `karli` }' if s['su'] else ''} }}); KK.C.foto={s['foto']}; {'await KK.Bitki.yukle(`karli`);' if s['bitki'] else ''} {s['js']}\n const SAY=[];"+''.join(f"Dene.kam({k[0]}, Math.max({k[1]}, KK.Arazi.yuk({k[0]}, {k[2]}) + 3), {','.join(str(v) for v in k[2:])}); Dene.kare(2); await cek('k{i}'); SAY.push(['{n}', KK.C.sayac && KK.C.sayac.ucgen !== undefined ? KK.C.sayac.ucgen : JSON.stringify(KK.C.sayac)]);\n" for i,(n,k) in enumerate(kam))+"return JSON.stringify([SAY, KK.hatalar || []]);"
g=cik.rsplit('.',1)[0]; open(g+'_k.js','w').write(kod); r=subprocess.run(['node','/home/user/Denizproje/kizil-kanat/atolye/motor/foto.cjs',g+'.png','--kod',g+'_k.js','--ust',T+'/ust','--en',str(s['en']),'--boy',str(s['boy']),'--sure','500'],capture_output=True,text=True); print(r.stdout[-(3000 if s['say'] else 900):],r.stderr[-600:]); os.remove(g+'_k.js')
im=[]
for i in range(len(kam)):
    f=f'{g}-k{i}.png'
    if os.path.exists(f): im.append((kam[i][0],Image.open(f).convert('RGB').copy())); os.remove(f)
n=s['sut']; w,h=int(s['en']*s['olcek']),int(s['boy']*s['olcek']); S=Image.new('RGB',(w*n,h*-(-len(im)//n)))
for i,(ad,m) in enumerate(im): m=m.resize((w,h),Image.LANCZOS) if s['olcek']!=1 else m; ImageDraw.Draw(m).text((6,4),ad,fill=(255,255,0)); S.paste(m,(i%n*w,i//n*h))
S.save(cik,quality=90); print(cik,S.size); os.path.exists(g+'.png') and os.remove(g+'.png')
