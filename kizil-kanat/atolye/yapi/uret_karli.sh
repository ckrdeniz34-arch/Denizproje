#!/bin/bash
# Ak Geçit yapılarını üretir (uret_liman.sh'nin eşi). Kullanım: atolye/yapi/uret_karli.sh [--hizli] [tür ...]
#   uret_karli.sh yer: arazi ya da harita değişince: yerleşim yazılır, nef ve çan kulesi yeni yarda yeniden benzetilir, denetlenir (~3 dk)
#   uret_karli.sh kar [tür ...]: yalnız kar kürtünleri (veri/yapi_kar.kkv, saniyeler)
#   --hizli: yıkılma benzetimlerini yeniden hesaplama, scratch'teki izleri kullan. Her iş tek çekirdek, düşük öncelik
S=/tmp/claude-0/s/783266936784/scratchpad/ej/karli/yapi; P=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; mkdir -p $S; export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore; cd "$(dirname "$0")"
if [ "$1" = kar ]; then shift; nice -n 10 $P karli_kar.py "$@" | tail -4; exit; fi
if [ "$1" = yer ]; then $P karli_yol.py && $P yerlesim_karli.py && ./uret_karli.sh man_merdiven man_nef can_kulesi && $P karli_kar.py man_merdiven && nice -n 10 node denet_karli.js; exit; fi
H=0; [ "$1" = "--hizli" ] && H=1 && shift; T="$@"; [ -z "$T" ] && T=$($P -c "from karli_yapilar import TURK; print(*TURK)")
for t in $T; do if [ $H = 0 ]; then rm -f $S/iz_${t}_*.npz; for v in $([ $t = can_kulesi ] && echo 0 1 2 || echo 0 1); do nice -n 10 $P karli_yapilar.py --iz $t $v 2>&1 | tail -2; done; fi; nice -n 10 $P karli_yapilar.py --uret $t 2>&1 | tail -3; done; echo BITTI
