#!/bin/bash
# Birlik ve araç verisini (veri/birlik*, veri/arac*) kaynaktan baştan kurar. Uzun sürer, sıraya koyun: atolye/sira.sh atolye/birlik/kur.sh [insan] [hayvan] [arac]   (ad verilmezse hepsi)
# Ara dosyalar ortak.py'deki EJ klasöründe durur. MakeHuman gövdesi ve insan klipleri kd/ ile kaynak/ klasörlerinden okunur (bkz. ../../../kan-ve-dolunay/atolye/REHBER.md)
# Bitince: node atolye/birlik/sina.cjs (ekransız sınama), atolye/birlik/gecit.js (geçit resmi), atolye/birlik/serit.js (film şeritleri)
set -e; PY=${PY:-/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python}; cd "$(dirname "$0")"; N="${*:-insan hayvan arac}"
for n in $N; do case $n in
  insan) $PY insanlar.py okcu,mizrakci,tayfa,yuzbasi,koylu,kadin; $PY pisir_birlik.py okcu,mizrakci,tayfa,yuzbasi,koylu,kadin ;;
  hayvan) $PY hayvanlar.py yontu koyun,inek,at,geyik; $PY hayvanlar.py kus; $PY hayvanlar.py klip; $PY pisir_birlik.py koyun,inek,at,geyik ;;
  arac) $PY dokular.py; $PY makineler.py balista,ejderkiran,mancinik,kayik,gemi,araba,kafes,fici,kaya,ok,mizrak,civata,devcivata,bakla; $PY yumurta.py; $PY makineler.py topla ;;
esac; done
case " $N " in *" insan "*|*" hayvan "*) $PY pisir_birlik.py topla ;; esac
