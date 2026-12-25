#!/bin/bash
# atolye/savas/sahne.sh cikti.png '{ asama: 1, sn: 20, cek: [3, 6] }' [foto.cjs seçenekleri]: botu sayfada oynatır, resim çeker (sıraya girer)
K=$(mktemp /tmp/claude-0/s/783266936784/scratchpad/ej/savas/sahneXXXX.js); { echo "window.SAHNE = $2;"; cat "$(dirname "$0")/sahne.js"; } > "$K"; "$(dirname "$0")/../sira.sh" timeout ${SURE:-280} node "$(dirname "$0")/../foto.cjs" "$1" --kod "$K" --sure ${SURE:-270} "${@:3}"; rm -f "$K"
