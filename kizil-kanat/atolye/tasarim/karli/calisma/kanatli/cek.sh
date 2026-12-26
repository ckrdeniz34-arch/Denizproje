#!/bin/bash
# cek.sh ad : is/ad.js -> ad-*.jpg
C=/tmp/claude-0/s/783266936784/scratchpad/ej/karli/kanatli; cd /home/user/Denizproje/kizil-kanat; atolye/sira.sh node atolye/motor/foto.cjs $C/$1.jpg --kod $C/$1.js --ortak atolye/kanatli/sahne.js --ust $C/ust --sessiz 1 --sure ${2:-170} 2>&1 | tail -${3:-14} | cut -c1-1300
