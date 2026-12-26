#!/bin/bash
# Bütün zincir tek komutla: yontular -> birleşik yontu -> pullar ve altı renk -> dokular -> kanat dokuları -> kanıt resimleri.
# Kullanım: atolye/ejder/birlestir/hepsi.sh [bir|deri|doku|resim]   (verilen adımdan başlar; oyun ağı S/ejder/dusuk.npz ağ işçisinindir: atolye/ejder/ag)
set -e; cd "$(dirname "$0")"; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; E=/tmp/claude-0/s/783266936784/scratchpad/ej/ejder; Q="env ONCE=1 ../../sira.sh"; a=${1:-bir}; mkdir -p $E/bak
case $a in bir) $Q $PY bir.py; $Q $PY deri.py --renkler;; deri) $Q $PY deri.py --renkler;; esac
[ $a = resim ] || { $Q $PY pisir.py --renkler; $PY kanat_kop.py || [ $? = 3 ]; }
$Q $PY kanit.py $E/bak/kanit_uzak.jpg 'oyun,oyunyan,arka' --kanat --en 800; $Q $PY kanit.py $E/bak/kanit_yakin.jpg 'kafa,govde,gogus,ayak' --en 800
$Q $PY renk_sayfa.py $E/bak/renkler.jpg
