import sys; from bakk import *; from karli_yapilar import konum
K=[]; 
f,ince,o=konum('man_nef'); 
for (g,h,fv,sn) in (((8,16,-26),(-3,3,0),52,2.2),((8,16,-26),(-3,3,0),52,9),((-3,9,-24),(-3,3,0),52,9),((14,26,-6),(-3,2,0),55,9)):
    s=Sahne('ayaz'); s.ekle('man_nef',klasor=VERI,v=0,sn=sn,yuk=lambda x,z:f(x,z)); s.yukseklik(lambda X,Z:f(X,Z),-60,60,-60,60,2.,(.75,.78,.84)); s.kur(); K.append(s.ciz(None,g,h,fv,852,393))
kolaj(K,2,'e1.jpg')
