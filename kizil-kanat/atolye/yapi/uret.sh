#!/bin/bash
# Yapı modellerini üretir: her benzetim ayrı kısa süreç (tek çekirdek, düşük öncelik). Kullanım: atolye/yapi/uret.sh [--hizli] [tür ...]
#   --hizli: yıkılma benzetimlerini yeniden hesaplama, scratch'teki izleri kullan (yalnız görünüş, çarpışma, durak değiştiyse)
# Dokular ayrı: ../sira.sh $PY doku.py [katman ...] && $PY doku.py kir --paket. Yerleşim: python3 yerlesim.py
S=/tmp/claude-0/s/783266936784/scratchpad/ej/yapi; P=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; mkdir -p $S; export NUMBA_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore
H=0; [ "$1" = "--hizli" ] && H=1 && shift; cd "$(dirname "$0")"; T="$@"; [ -z "$T" ] && T=$($P -c "from yapilar import TUR; print(*TUR)")
for t in $T; do if [ $H = 0 ]; then rm -f $S/iz_${t}_*.npz; for v in 0 1; do nice -n 10 $P yapilar.py --iz $t $v 2>&1 | tail -2; done; fi; nice -n 10 $P yapilar.py $t 2>&1 | tail -3; done; echo BITTI
