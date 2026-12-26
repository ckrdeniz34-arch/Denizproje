#!/bin/bash
cd /tmp/claude-0/s/783266936784/scratchpad/ej/kanat; (time /home/user/Denizproje/kizil-kanat/atolye/sira.sh ./kanat_kur.sh "$@") > kanat_kur.log 2>&1; tail -5 kanat_kur.log
