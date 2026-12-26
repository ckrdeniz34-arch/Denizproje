#!/bin/bash
# tam kurulum + üç son sayfa (resmi bak.py ile). son.sh [ölçek]
cd /tmp/claude-0/s/783266936784/scratchpad/ej/form_a; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; B=/home/user/Denizproje/kizil-kanat/atolye/ejder/bak.py; o=${1:-1}
rm -f son.log; $PY yap.py $o > son.log 2>&1 || { echo Error >> son.log; exit 1; }
[ "$o" = 1 ] && e="" || e="_k"
$PY $B son1.png 'arka,arkayan,yan,on,ust,alt' govde$e.npz parca$e.npz --en 900 --ornek 16 --kil > bak.log 2>&1
$PY $B son2.png 'kafa,kafayan,kafaarka,bacak,pence,kuyruk' govde$e.npz parca$e.npz --en 900 --ornek 16 --kil >> bak.log 2>&1
$PY $B son3.png 'arka,arkayan,on,yan,kafa,govde' renkli$e.npz parca$e.npz --en 900 --ornek 16 >> bak.log 2>&1
$PY $B b3.png 'arka,arkayan,on,alt' renkli$e.npz parca$e.npz kol.npz zar.npz --en 900 --ornek 16 >> bak.log 2>&1
$PY poz.py p1.png kahraman "14,1.2,-13:0,.9,-1.5:46" 400 renkli --tam --npz >> bak.log 2>&1
$PY $B poz.png '' poz_g.npz poz_p.npz --en 900 --ornek 20 --aci 'a:14,1.2,-13:0,.9,-1.5:46' --aci 'b:7,4,-13:0.8,2.4,-5:40' >> bak.log 2>&1 || $PY bak2.py poz.png '' poz_g.npz poz_p.npz --en 900 --ornek 20 --aci 'a:14,1.2,-13:0,.9,-1.5:46' --aci 'b:7,4,-13:.8,2.4,-5:40' --aci 'c:-9,3,12:0,.5,-1:52' --aci 'd:5.2,3.4,-9.5:.9,2.9,-5.6:32' >> bak.log 2>&1
echo bitti >> son.log
