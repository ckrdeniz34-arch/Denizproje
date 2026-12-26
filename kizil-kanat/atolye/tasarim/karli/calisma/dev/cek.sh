#!/bin/bash
# cek.sh <test adı> [sn]: testi üst klasörle çalıştırır, resmi r/<ad>-a.jpg
S=/tmp/claude-0/s/783266936784/scratchpad/ej/karli/dev; cd /home/user/Denizproje/kizil-kanat; $S/parca/birlestir.sh >/dev/null || exit 1
atolye/sira.sh node atolye/motor/foto.cjs $S/r/$1.jpg --kod $S/test/$1.js --ortak ${ORT:-$S/test/ortak.js} --ust $S/ust --sure ${2:-85} --sessiz 1 $EK 2>&1 | cut -c1-900 | head -${3:-25}
