# yayın boyu: yayinla.py kurallarıyla (gri düzlemler alt alta webp, renk webp, kkv gzip)
import glob,gzip,io,os
from PIL import Image
V='/home/user/Denizproje/kizil-kanat/veri/'; K=[('_renk',76),('_katman',76),('_iz',76),('arazi_doku_',78),('su_buz',86)]; top=0
for f in sorted(glob.glob(V+'arazi_karli*'))+[V+f'arazi_doku_{a}.png' for a in ('kar_duvar','buz_kaya','kar','kar_iri','buz','kar_moloz')]+[V+'su_buz.png',V+'harita_karli.json']:
    if not os.path.exists(f): continue
    a=os.path.basename(f)
    if f.endswith('.png'):
        q=next(v for k,v in K if k in a); im=Image.open(f); b=io.BytesIO()
        if '_renk' in a: im.convert('RGB').save(b,'WEBP',quality=q,method=5)
        else: k=im.split(); w,h=im.size; t=Image.new('L',(w,h*len(k))); [t.paste(c,(0,h*i)) for i,c in enumerate(k)]; t.save(b,'WEBP',quality=q,method=5)
        n=len(b.getvalue())
    else: n=len(gzip.compress(open(f,'rb').read(),9))
    top+=n; print(a.ljust(30),n//1024,'KB')
print('toplam',round(top/1048576,2),'MB')
