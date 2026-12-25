#!/bin/bash
# Ağır işleri sıraya koyar: makinede dört çekirdek var, aynı anda en çok üç ağır iş yürür. İlk gelen ilk girer.
# Kullanım: atolye/sira.sh <komut> ...      ONCE=1 atolye/sira.sh <komut> ... : öne geçer, yedek dördüncü yeri de kullanır (yalnız ejderha montajı ve son denemeler).
D=/tmp/claude-0/s/783266936784/scratchpad/ej/sira; mkdir -p "$D"
if [ "$ONCE" = 1 ]; then kapi=kapi0; yer="4 1 2 3"; ara=0.3; else kapi=kapi1; yer="1 2 3"; ara=1.5; fi
exec 8>"$D/$kapi"; flock 8   # kapıda beklenir; kapıyı alan boş yer arar, yeri bulunca kapıyı sonrakine bırakır
while :; do for i in $yer; do exec 9>"$D/$i"; if flock -n 9; then exec 8>&-; nice -n 5 "$@"; exit $?; fi; exec 9>&-; done; sleep $ara; done
