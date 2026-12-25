#!/bin/bash
# Bitki dosyalarını baştan üretir (toplam ~90 sn işlemci): dal kartları -> atlas -> ağaç biçimleri -> uzak kartlar.   atolye/sira.sh atolye/bitki/yap.sh
# Tek parça: dal.py gok1 gok2 | paket.py | agac.py [--ara: orta sürüm payını yeniden ara] | uzak.py pisir [tür adları] | uzak.py bak resim.png [tür adları]
cd "$(dirname "$0")/../.."; PY=${PY:-/tmp/claude-0/s/783266936784/scratchpad/kd/bl/bin/python}; set -e
$PY atolye/bitki/dal.py; $PY atolye/bitki/paket.py; $PY atolye/bitki/agac.py --ara; $PY atolye/bitki/uzak.py pisir; node atolye/bitki/sina.cjs
