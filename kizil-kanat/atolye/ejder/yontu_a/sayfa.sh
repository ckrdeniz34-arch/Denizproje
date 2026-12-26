#!/bin/bash
# yalnız son sayfalar (govde.npz, parca.npz, renkli.npz hazırken)
cd /tmp/claude-0/s/783266936784/scratchpad/ej/form_a; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; B=/home/user/Denizproje/kizil-kanat/atolye/ejder/bak.py; rm -f sayfa.log
$PY $B son1.png 'arka,arkayan,yan,on,ust,alt' govde.npz parca.npz --en 900 --ornek 16 --kil > bak.log 2>&1; echo 1 >> sayfa.log
$PY $B son2.png 'kafa,kafayan,kafaarka,bacak,pence,kuyruk' govde.npz parca.npz --en 900 --ornek 16 --kil >> bak.log 2>&1; echo 2 >> sayfa.log
$PY $B son3.png 'arka,arkayan,on,yan,kafa,govde' renkli.npz parca.npz --en 900 --ornek 16 >> bak.log 2>&1; echo 3 >> sayfa.log
$PY $B b3.png 'arka,arkayan,on,alt' renkli.npz parca.npz kol.npz zar.npz --en 900 --ornek 16 >> bak.log 2>&1
$PY poz.py p1.png kahraman "14,1.2,-13:0,.9,-1.5:46" 400 renkli --tam --npz >> bak.log 2>&1
$PY bak2.py poz.png '' poz_g.npz poz_p.npz --en 900 --ornek 20 --aci 'a:14,1.2,-13:0,.9,-1.5:46' --aci 'b:7,4,-13:.8,2.4,-5:40' --aci 'c:-9,3,12:0,.5,-1:52' --aci 'd:5.8,3.6,-10.4:1.0,2.75,-6.0:34' >> bak.log 2>&1
rm -f poz_g.npz poz_p.npz p1.png; echo bitti >> sayfa.log
