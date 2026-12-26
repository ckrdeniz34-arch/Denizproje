#!/bin/bash
# zincir.sh "satırlar" : yükseklik 4096, verilen satırlar, birleştir, paket, ağaç, boya, kaya. "" ise satır yok, "hepsi" bütün satırlar
export ARAZI_CALISMA=/tmp/claude-0/s/783266936784/scratchpad/ej/karli/arazi/is CEK=2; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; B=/tmp/claude-0/s/783266936784/scratchpad/ej/karli/arazi/betik; cd /home/user/Denizproje/kizil-kanat/atolye/arazi; set -e
$PY dag.py karli --plansiz | tail -1; $PY dag.py karli --n 4096 | tail -1
[ "$1" = hepsi ] && $PY ag_karli.py karli parca | tail -1; [ -n "$1" ] && [ "$1" != hepsi ] && $PY ag_karli.py karli parca $1 | tail -1
$PY ag_karli.py karli birlestir | tail -3; [ -n "$2" ] && $PY uzak_karli.py karli
$PY paket_karli.py karli alan | tail -2; $PY paket_karli.py karli ag | tail -1; python3 $B/ust_kur.py | grep KUSUR || true; node $B/agac_dok_ust.cjs karli; $PY boya_karli.py karli | tail -2; $PY iz.py karli | tail -1; $PY dag.py karli --yasak; $PY yerlestir.py karli kaya | tail -2; echo ZINCIR BITTI
