# js/15-bitki.js: vegetation of map liman and wind-bent trees (setting `egik`, zero on every other map)
Apply automatically: `python3 /tmp/claude-0/s/783266936784/scratchpad/ej/liman/arazi/betik/yama15.py /tmp/15-bitki.js && node --check /tmp/15-bitki.js`, then copy it over js/15-bitki.js. Afterwards run `node atolye/arazi/agac_dok.cjs liman` and `python atolye/arazi/boya_kiyi.py liman` once more (needles and moss fall under the real trees).
### limanın bitki örtüsü: ladin ağırlıklı, sarı karaçam yok, kaya çatlaklarında bodur ladin, rüzgârla kuzeydoğuya yatık
BUL:
```
    liman: { altin: .1, yaprakli: .5, olu: 1.3, cam: 1.2, goknar: .5, ladin: 1.6, duglas: .9, sik: 38, boy: .95, ton: [.88, .97, .98], cali: 1.4, kamis: .2 },
```
YERİNE:
```
    liman: { altin: 0, yaprakli: .12, olu: 1.5, cam: .8, goknar: .5, ladin: 2.2, duglas: .7, sik: 34, boy: .92, ton: [.82, .96, .92], cali: 1.5, kamis: .15, sus: {}, catlak: 1500, catlakOda: [-700, 850, 900], egik: [.085, -.095] },
```

### yatıklık değişkeni
BUL:
```
uniform vec4 uKamB, uLod, uKanat;
vec2 gorunur
```
YERİNE:
```
uniform vec4 uKamB, uLod, uKanat; uniform vec2 uEgik;
vec2 gorunur
```

### yatıklık
BUL:
```
o += e.xz * (uKanat.w * k * exp(-r * .0032) * .16); return o; }
```
YERİNE:
```
o += e.xz * (uKanat.w * k * exp(-r * .0032) * .16);
  /* sürekli deniz rüzgârı: ağaç tepeye doğru rüzgâr altına kıvrılır (haritanın 'egik' ayarı) */
  o += uEgik * (boy * k * k * (.55 + .9 * hash12(kok.xz))); return o; }
```

### yatıklık değişkeninin yeri
BUL:
```
uIklim = u(V4(1, 1, 1, 0)),
```
YERİNE:
```
uIklim = u(V4(1, 1, 1, 0)), uEgik = u(new T.Vector2()),
```

### yatıklık malzemede
BUL:
```
const ort = { uTac: u(tacD), uKamB, uKanat,
```
YERİNE:
```
const ort = { uTac: u(tacD), uKamB, uKanat, uEgik,
```

### yatıklık haritadan
BUL:
```
uIklim.value.set(HA.ton[0], HA.ton[1], HA.ton[2], HA.kar);
```
YERİNE:
```
uIklim.value.set(HA.ton[0], HA.ton[1], HA.ton[2], HA.kar); uEgik.value.fromArray(HA.egik || [0, 0]);
```

