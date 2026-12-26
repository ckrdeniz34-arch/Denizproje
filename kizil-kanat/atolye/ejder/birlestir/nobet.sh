#!/bin/bash
# Nöbetçi: oyun ağı (dusuk.npz) ya da pullu ağ (yuksek.npz) yenilenince gövde dokularını, kanat dokuları yenilenince kanadı veri/ içine yeniden yazar.
# Ayar: S/ejder/nobet.ayar (pisir.py seçenekleri). Durdurmak: touch S/ejder/nobet.dur
K=$(cd "$(dirname "$0")" && pwd); S=/tmp/claude-0/s/783266936784/scratchpad/ej; E=$S/ejder; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; V=$K/../../../veri; rm -f $E/nobet.dur; cd $K
z() { stat -c %Y "$1" 2>/dev/null || echo 0; }
son=$(z $E/nobet.damga); [ "$1" = "--hemen" ] && son=0
while [ ! -f $E/nobet.dur ]; do
  a=$(z $E/dusuk.npz); b=$(z $E/yuksek_parca.npz); en=$((a > b ? a : b))
  if [ $b -gt 0 ] && [ $en -gt $son ] && [ $(($(date +%s) - en)) -gt 3 ]; then
    echo "$(date +%T) pişiriliyor"; if ONCE=1 ../../sira.sh $PY pisir.py $(cat $E/nobet.ayar) > $E/pisir.log 2>&1; then son=$en; touch -d @$en $E/nobet.damga; echo "$(date +%T) tamam"; else echo "$(date +%T) HATA"; tail -3 $E/pisir.log; sleep 45; fi
  fi
  for f in kanat_renk kanat_normal kanat_ek kanat_zumrut_renk; do if [ $(z $S/kanat/$f.png) -gt $(z $E/kanat.damga) ] && [ $(($(date +%s) - $(z $S/kanat/$f.png))) -gt 20 ]; then $PY kanat_kop.py > $E/kanat.log 2>&1 && touch $E/kanat.damga && echo "$(date +%T) kanat kopyalandı"; break; fi; done
  sleep 8
done
