#!/bin/bash
# Yamalı proje kopyası (sembolik bağlar): atolye/kanatli/kok.sh <hedef> <üst klasör>   js/ önce üst klasörden
P="$(cd "$(dirname "$0")/../.." && pwd)"; H="$1"; U="$2"; rm -rf "$H"; mkdir -p "$H/js"; for f in "$P"/*; do b=$(basename "$f"); [ "$b" = js ] || ln -s "$f" "$H/$b"; done; for f in "$P"/js/*.js; do ln -s "$f" "$H/js/"; done; for f in "$U"/js/*.js; do ln -sf "$(readlink -f "$f")" "$H/js/"; done; echo "$H"
