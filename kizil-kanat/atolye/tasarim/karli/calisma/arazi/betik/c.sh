#!/bin/bash
# c.sh cikti.jpg [seçenekler] kameralar: üstü kur, sıraya gir, çek
cd /tmp/claude-0/s/783266936784/scratchpad/ej/karli/arazi; export ARAZI_CALISMA=$PWD/is; (cd /home/user/Denizproje/kizil-kanat/atolye/arazi && /tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python dag.py karli --yerler --plansiz >/dev/null); python3 betik/ust_kur.py | grep KUSUR; /home/user/Denizproje/kizil-kanat/atolye/sira.sh /tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python betik/cek.py "$@" | grep -v "53-film\|^ *at http\|^$" | cut -c1-900
