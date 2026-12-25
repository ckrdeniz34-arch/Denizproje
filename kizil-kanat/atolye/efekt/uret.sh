#!/bin/bash
# Bütün efekt filmlerini baştan üretir: benzetimler (npy, ej/efekt altında) -> veri/efekt_*.png + veri/efekt.kkv. Boş makinede ~25 dakika. Tek filmi yenilemek için yalnız kendi satırını, sonra son satırı çalıştır.
cd "$(dirname "$0")/../.." && S=atolye/sira.sh; PY=${PY:-/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python}; mkdir -p /tmp/claude-0/s/783266936784/scratchpad/ej/efekt
for f in ${1:-nefes patlama yeralevi duman toz}; do $S $PY atolye/efekt/sahne.py $f 64 3; done
$S $PY atolye/efekt/su.py tac; $S $PY atolye/efekt/su.py perde
$S $PY atolye/efekt/filmler.py
