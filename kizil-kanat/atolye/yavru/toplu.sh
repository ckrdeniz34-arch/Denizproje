#!/bin/bash
# Uçuş denetimini çok tohumla yürütür, yalnız bulguları özetler: atolye/sira.sh atolye/yavru/toplu.sh çıktı.log [ilk tohum] [son tohum] [dakika]
cd "$(dirname "$0")/../.." || exit 1; C=$1; A=${2:-1}; B=${3:-10}; D=${4:-2}; : > "$C"
for t in $(seq "$A" "$B"); do for k in sakin karisik sert kale; do node atolye/yavru/ucus_dene.cjs "$D" "$t" "$k" 2>&1 | cut -c1-300 >> "$C"; done; done; echo "BİTTİ $(( (B - A + 1) * 4 )) uçuş, her biri $D dk" >> "$C"
