#!/bin/bash
# Sisli Liman yapılarını üretir (uret.sh'nin eşi). Kullanım: atolye/yapi/uret_liman.sh [--hizli] [tür ...]
#   uret_liman.sh yer: arazi ya da harita değişince: fener ve zincir yeni araziye göre yeniden benzetilir, yerleşim yazılır, denetlenir (~3 dk)
#   --hizli: yıkılma benzetimlerini yeniden hesaplama, scratch'teki izleri kullan. Her iş tek çekirdek, düşük öncelik. Yerleşim: python3 yerlesim_liman.py
S=/tmp/claude-0/s/783266936784/scratchpad/ej/liman/yapi; P=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; mkdir -p $S; export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
if [ "$1" = yer ]; then "$0" fener zincir1 zincir2 && cd "$(dirname "$0")" && $P yerlesim_liman.py && nice -n 10 node denet_liman.js; exit; fi
H=0; [ "$1" = "--hizli" ] && H=1 && shift; cd "$(dirname "$0")"; T="$@"; [ -z "$T" ] && T=$($P -c "from liman_yapilar import TURL; print(*TURL)")
for t in $T; do if [ $H = 0 ]; then rm -f $S/iz_${t}_*.npz; for v in $([ $t = fener ] && echo 0 1 2 3 4 || echo 0 1); do nice -n 10 $P liman_yapilar.py --iz $t $v 2>&1 | tail -2; done; fi; nice -n 10 $P liman_yapilar.py $t 2>&1 | tail -3; done; echo BITTI
