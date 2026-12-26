#!/bin/bash
# yalnız son resimler (ağırlık değişince)
cd /tmp/claude-0/s/783266936784/scratchpad/ej/kanat; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python
$PY bakdoku.py son.png 'suzulus:arka,suzulus:ust,suzulus:kanat,suzulus:alt,suzulus:arkayan,inis:arka,cikis:arka,dalis:arkayan,tunek:tyan' --en 640 --ornek 18 --su 3 g_a.npz > son.log 2>&1 || tail -5 son.log
$PY bakdoku.py son_hareket.png 'fren:arka,kukreme:arka,asagi_vurus:arka,yukari_vurus:arka,h_dalis:arkayan,h_tunek:tyan' --en 640 --ornek 14 --su 3 g_a.npz > son3.log 2>&1 || tail -5 son3.log
echo BITTI
