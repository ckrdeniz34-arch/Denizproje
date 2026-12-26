#!/bin/bash
# kullanım: bak.sh cikti.png "aci,aci" npz... [ek seçenekler]  ; bak.py'nin kendi yakın açılarım eklenmiş kopyası
exec /home/user/Denizproje/kizil-kanat/atolye/sira.sh /tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python /tmp/claude-0/s/783266936784/scratchpad/ej/form_a/bak2.py "$@" > /tmp/claude-0/s/783266936784/scratchpad/ej/form_a/bak.log 2>&1 || tail -5 /tmp/claude-0/s/783266936784/scratchpad/ej/form_a/bak.log
