#!/bin/bash
# bütün zinciri yeniden kurar: gerilim yüzeyi, damarlar, kol yontusu, zar haritaları, oyun ağı + dokular, yoğun ağ, ölçüm, son resimler
cd /tmp/claude-0/s/783266936784/scratchpad/ej/kanat; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; set -e
if [ "$1" != "resim" ]; then
$PY yuzey.py; $PY damar.py | tail -1; $PY kol.py > kol.log; $PY zar.py; $PY pisir.py ${1:-hepsi} $2; $PY yuksek.py; $PY olcum.py > olcum.txt; tail -30 olcum.txt
fi
$PY bakdoku.py son.png 'suzulus:arka,suzulus:ust,suzulus:kanat,suzulus:alt,suzulus:arkayan,inis:arka,cikis:arka,dalis:arkayan,tunek:tyan' --en 640 --ornek 18 --su 3 g_a.npz > son.log 2>&1 || tail -5 son.log
$PY bakdoku.py son_yakin.png 'suzulus:ters,suzulus:bilek,suzulus:dirsek,suzulus:yakin' --en 800 --ornek 16 --su 2 g_a.npz > son2.log 2>&1 || tail -5 son2.log
$PY bakdoku.py son_hareket.png 'fren:arka,kukreme:arka,asagi_vurus:arka,yukari_vurus:arka,donus:arka,h_tunek:tyan' --en 640 --ornek 14 --su 3 g_a.npz > son3.log 2>&1 || tail -5 son3.log
$PY web_yaz.py; node web_dene.cjs web.png > web.log 2>&1 || cat web.log | head -20
echo BITTI
