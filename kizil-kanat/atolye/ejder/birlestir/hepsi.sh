#!/bin/bash
# Bütün zincir tek komutla: yontular (S/form_a gövde, S/form_b kafa) -> birleşik yontu -> pullar ve altı renk -> [oyun ağı] -> dokular -> kanat dokuları -> denetim ve kanıt resimleri.
# Kullanım: atolye/ejder/birlestir/hepsi.sh [bir | deri | boya | doku | resim] [ag]
#   bir (varsayılan) baştan; deri: pullardan; boya: yalnız renkler (pullar kayıttan); doku: yalnız pişirme; resim: yalnız denetim ve resimler
#   ag: oyun ağını da yeniden kurar (atolye/ejder/ag/hepsi.sh, ~10 dakika). Yazılmazsa S/ejder/dusuk.npz olduğu gibi kullanılır.
# Süre (boş makinede): bir 0,5 dk, deri 3 dk, boya 1,5 dk, doku 1 dk. Çıktı: veri/ejder_govde[_renk]_renk|normal|ek.png, veri/ejder_kanat*.png
set -e; cd "$(dirname "$0")"; PY=/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python; E=/tmp/claude-0/s/783266936784/scratchpad/ej/ejder; Q="env ONCE=1 ../../sira.sh"; a=${1:-bir}; mkdir -p $E/bak
case $a in bir) $Q $PY bir.py; $Q $PY deri.py --renkler;; deri) $Q $PY deri.py --renkler;; boya) $Q $PY deri.py --renkler --boya;; esac
[ "$2" = ag ] && $Q ../ag/hepsi.sh hepsi
[ $a = resim ] || { $Q $PY pisir.py --renkler; $PY kanat_kop.py || [ $? = 3 ]; }
$PY denetle_doku.py
$Q $PY kanit.py $E/bak/kanit_uzak.jpg 'oyun,oyunyan,arka' --kanat --en 800; $Q $PY kanit.py $E/bak/kanit_yakin.jpg 'kafa,sirt,gogus,ayak' --kanat --en 860
$Q $PY renk_sayfa.py $E/bak/renkler.jpg; echo "BİTTİ: $E/bak/kanit_uzak.jpg kanit_yakin.jpg renkler.jpg"
