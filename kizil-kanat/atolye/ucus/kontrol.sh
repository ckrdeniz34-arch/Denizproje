#!/bin/bash
# Uçuş, kamera ve girdinin bütün denemeleri, kısa dökümle. Sıradan çalıştır:  atolye/sira.sh atolye/ucus/kontrol.sh [kisa|uzun|tarayici]
#   kisa: sayılar + senaryolar (~15 sn işlemci)   uzun: 30'ar dakikalık rastgele uçuşlar (~6 dk)   tarayici: dokunma denemesi (başsız Chrome)
G=$(mktemp -d); trap "rm -rf $G" EXIT; cd "$(dirname "$0")/../.." || exit 1; K=${1:-kisa}; U=atolye/ucus
for f in js/03-girdi.js js/20-ejder.js js/22-ucus.js js/23-kamera.js $U/*.js $U/*.cjs; do node --check "$f" || exit 1; done; echo "sözdizimi tamam"
if [ "$K" = kisa ]; then
  node $U/olc.cjs; echo "-- yardım (yalnız çarpanlar)"; node $U/yardim.cjs | grep -v "çarpma 0"
  for t in sinir film savasla; do echo "-- $t: $(node $U/$t.cjs > "$G/$t.txt"; grep -c tamam "$G/$t.txt") tamam"; grep -v tamam "$G/$t.txt"; done
  echo "-- kale (12'de 1)"; node $U/kale.cjs 1 3/12
  for a in "2 1 test 1" "2 2 gol+ 1" "2 3 gol+ 1 duvar" "2 4 test 0 duvar" "2 5 gol 1 dalis"; do node $U/kosu.cjs $a; done
fi
if [ "$K" = uzun ]; then node $U/kale.cjs; for a in "30 101 test 1" "30 102 gol+ 1" "30 103 gol+ 1 duvar" "30 104 test 0 duvar" "30 105 gol+ 0" "15 106 gol+ 1 dalis"; do node $U/kosu.cjs $a; done; fi
if [ "$K" = tarayici ]; then node $U/dokun.cjs; fi
