"""KIZIL KANAT yazı işareti, iki adım: harfler Commissioner'ın oyma kesiminden (bu dosya, JSON yazar), KANAT'ın K'sinin kolu ejderha kanadına uzar (logo.cjs, SVG yazar; js/04-acilis.js içindeki KK.Logo odur).
<fontTools olan python> -I atolye/arayuz/logo.py <fontsource commissioner/files klasörü> | node atolye/arayuz/logo.cjs > logo.svg"""
import sys, json
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
D=sys.argv[1].rstrip('/')+'/commissioner-latin-full-normal.woff2'; W=700
f=instancer.instantiateVariableFont(TTFont(D),dict(wght=W,FLAR=100,VOLM=100,slnt=0)); gs=f.getGlyphSet(); cm=f.getBestCmap()
S=0.1 # birim: büyük harf 142.6
def yol(s, x0, ara, cift={}):
    x=x0; o=[]; yer=[]
    for i,c in enumerate(s):
        g=gs[cm[ord(c)]]; p=SVGPathPen(gs,ntos=lambda v:('%.1f'%v).rstrip('0').rstrip('.')); g.draw(TransformPen(p,(S,0,0,-S,x*S,0))); o.append(p.getCommands()); yer.append(x*S); x+=g.width+ara+cift.get(s[i:i+2],0)
    return ''.join(o), x*S, yer
a,xa,ya=yol('KIZIL',0,70,{'KI':-10,'LK':0}); b,xb,yb=yol('KANAT',xa/S+430,70,{'KA':-40,'AN':10,'NA':10,'AT':-150})
kx=yb[0]; json.dump(dict(kizil=a,kanat=b,kx=kx,son=xb,yer=yb),sys.stdout)
