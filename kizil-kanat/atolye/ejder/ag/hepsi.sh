#!/bin/bash
# Oyun ağını baştan kurar: S/ejder/ham.npz + ham_parca.npz + S/kanat/kanat.npz -> S/ejder/dusuk.npz, veri/ejder_govde.kkv, veri/ejder_kanat.kkv, veri/ejder_yavru.kkv
# Kullanım: atolye/ejder/ag/hepsi.sh [hepsi | hazirla yenile parca uv ara topla agirlik kanat yavru ...]
#   hepsi    : hepsi sırayla (makine boşsa ~10 dakika, çoğu UV yerleşimi araması); sonra nöbetçi (S/ejder/nobet.log) dokuları yeniden pişirir
#   ara      : daha sık UV yerleşimi ara (7 dakika), sonra 'topla'
#   agirlik  : yalnız ağırlıklar ve oyun biçimi (UV ve pişirme değişmez, yalnız .kkv yazılır)
cd "$(dirname "$0")"; P=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; I=/tmp/claude-0/s/783266936784/scratchpad/ej/ejder/ag; mkdir -p $I; [ "$1" = hepsi ] && set -- hazirla yenile parca uv ara topla kanat yavru
for a in "$@"; do echo "== $a"; case $a in
  hazirla) $P hazirla.py;; yenile) LMIN=.68 LMAX=1.515 $P yenile.py;; parca) $P parcalar.py;; uv) $P uv.py;;
  ara) $P paket_ara.py 164 ${ARA:-420} && cp $I/yerlesim_yeni.npz $I/yerlesim.npz;; topla) $P topla.py --paketsiz;; agirlik) $P topla.py --paketsiz --yalniz-oyun;; kanat) $P kanat_yaz.py;; yavru) $P yavru.py;; *) echo "bilinmeyen adım: $a"; exit 1;; esac || { echo "HATA: $a"; exit 1; }; done
