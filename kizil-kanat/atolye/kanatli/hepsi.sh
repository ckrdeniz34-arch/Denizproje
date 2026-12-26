#!/bin/bash
# Kanatlı baştan sona: yontu (9 sn), oyun ağı (6 sn), doku (20 sn), paket. atolye/kanatli/hepsi.sh [yontu|ag|doku|paket] istenen adımdan başlar
cd "$(dirname "$0")"; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; mkdir -p /tmp/claude-0/s/783266936784/scratchpad/ej/karli/kanatli/is; set -e
case "${1:-yontu}" in yontu) python3 iskelet.py; ../sira.sh $PY yontu.py | tail -1;& ag) ../sira.sh $PY dusuk.py | tail -1;& doku) ../sira.sh $PY pisir.py | tail -1;& paket) $PY paket.py;; esac
