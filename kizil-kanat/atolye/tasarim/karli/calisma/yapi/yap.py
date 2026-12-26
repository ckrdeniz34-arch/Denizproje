# yap.py cikti.jpg sut dosya... : temas yaprağı
import sys; from PIL import Image, ImageDraw
ck,sut=sys.argv[1],int(sys.argv[2]); L=[Image.open(p).convert('RGB') for p in sys.argv[3:]]; w,h=L[0].size; n=len(L); T=Image.new('RGB',(w*sut,h*-(-n//sut)))
for i,(im,p) in enumerate(zip(L,sys.argv[3:])): x,y=i%sut*w,i//sut*h; T.paste(im,(x,y)); ImageDraw.Draw(T).text((x+5,y+3),p.split('/')[-1],fill=(255,240,90))
T.save(ck,quality=90)
