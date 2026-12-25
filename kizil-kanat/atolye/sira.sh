#!/bin/bash
# Ağır işleri sıraya koyar: makinede dört çekirdek var, aynı anda en çok üç ağır iş yürür. Kullanım: atolye/sira.sh <komut> ...
D=/tmp/claude-0/s/783266936784/scratchpad/ej/sira; mkdir -p "$D"
while :; do for i in 1 2 3; do exec 9>"$D/$i"; if flock -n 9; then nice -n 5 "$@"; exit $?; fi; exec 9>&-; done; sleep 0.6; done
