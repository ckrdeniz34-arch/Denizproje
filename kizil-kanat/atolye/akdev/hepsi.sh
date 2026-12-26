#!/bin/bash
# Ak Dev'i baştan kurar: yontu (yüksek ağ) -> oyun ağı ve UV -> dokular -> veri/akdev.kkv. Boş makinede yaklaşık beş dakika; ara dosyalar S/karli/dev/is/
#   atolye/akdev/hepsi.sh [yontu ag pisir paket | hepsi]
cd "$(dirname "$0")"; P=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; [ "$1" = hepsi -o -z "$1" ] && set -- yontu ag pisir paket
for a in "$@"; do echo "== $a"; case $a in yontu) $P yontu.py --h .075;; ag) $P ag.py --yumusa 3;; pisir) $P pisir.py --boy 2048 --ss 2 --ao 28;; paket) $P paket.py;; *) echo "bilinmeyen adım: $a"; exit 1;; esac || { echo "HATA: $a"; exit 1; }; done; echo bitti
