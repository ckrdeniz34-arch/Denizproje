#!/bin/bash
# Sisli Liman'ın araçlarını (veri/arac_liman.kkv, arac_liman_renk.png, arac_liman_ek.png) kaynaktan baştan kurar. Bir dakikayı geçer, sıraya koyun: atolye/sira.sh atolye/birlik/liman_kur.sh [doku] [yuz] [nine] [arac] [balina] [topla]   (ad verilmezse hepsi)
# Ara dosyalar LIMAN_ARA klasöründe durur (yoksa liman_doku.py'deki LEJ). Model ya da doku değişince yalnız o adı ve topla'yı yeniden çalıştırmak yeter: atolye/birlik/liman_kur.sh nine topla
# Bitince: node --expose-gc atolye/birlik/liman_sina.cjs [--ust yamalı js klasörünün üstü] (ekransız sınama: parçalar, yerler, ateşler, bölünme, olaylar, çöp)
set -e; PY=${PY:-/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python}; cd "$(dirname "$0")"; N="${*:-doku yuz nine arac balina topla}"
for n in $N; do case $n in
  doku) $PY liman_doku.py ;;                                          # katranlı borda, dövme levha
  yuz) $PY liman_yuz.py ;;                                            # baştaki demir nine yüzü (üç ayrıntı düzeyi)
  nine) $PY liman_nine.py ;;                                          # 60 metrelik gemi (yuz'den sonra)
  arac) $PY liman_arac.py barut,samandira,kasa,ag,agsarili ;;
  balina) $PY liman_balina.py doku ag ;;                              # deri dokusu ve ağı
  topla) $PY liman_doku.py topla; $PY liman_arac.py topla ;;          # hepsi veri/ altına
esac; done
