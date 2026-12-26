# yama_12-gok.md: js/12-gok.js için Sisli Liman'ın havası (role SIS). Yalnız `HAVA.sis` satırı değişir.

Neden: sisi artık js/27-sis.js hacim olarak çizer. Genel pus ve alçak pus kalkar ki sisin üstünde hava berrak olsun, kayaların gölgesi ve uzak kıyı seçilsin; pamuk gibi duran küçük bulut kümeleri kalkar; rüzgâr güneybatıdan eser (LIMAN.md 2).
Gök fotoğrafı da değişti: `veri/gok_sis.kkv`, `gok_sis.png`, `gok_sis_k.png` için S/ej/liman/sis/ust/veri/ altındaki üç dosya kopyalanır (kaynak `umhlanga_sunrise`, HDRI Haven, CC0 1.0, Kubric kümesi; betik S/ej/liman/sis/gokyap.py, ayar 'C'). Eski gök (`fish_hoek_beach`) ile de çalışır, yalnız sabah daha gri kalır.

ESKİ:
```js
    sis: { sis: [.00105, 1 / 150, 0, 7], sis2: [.36, .70, 1, 0], pus: [.0085, 0, 16, .70], pus2: [1 / 260, .9, 1, 1], ufuk: [-1, 13], akis: [.05, .03, 80], ruzgar: [-.7, -.7, .35], poz: 1.0, doy: 1.22, gunes: .25, bulut: [4, 270, 420, 1400, .6, 1.6, .85], su: 'liman' },
```
YENİ:
```js
    sis: { sis: [.00026, 1 / 320, 0, 6], sis2: [.42, .76, 1, 0], pus: [0, 0, 16, .70], pus2: [1 / 260, .9, 1, 1], ufuk: [-1.5, 4], akis: [.040, -.034, 90], ruzgar: [.7071, -.7071, .45], poz: 1.0, doy: 1.28, gunes: .8, bulut: [0], su: 'liman' },
```
