# js/33-gorev.js: Ak Dev (js/37b-akdev.js) için iki küçük yama. 'gol' ve 'liman'da davranış aynıdır.

## 1. patronun kendi dosyaları harita yüklenirken inip hazırlansın (oyun sırasında doku, tampon, program kurulmaz)
Neden: dev kendi ağını ve dokularını taşır (veri/akdev*); bölüm verisinde `patron: 'akdev'` yazılır.
ESKİ:
```
[() => KK.Efekt.yukle(), 6, 'efekt'],
```
YENİ:
```
[() => KK.Efekt.yukle(), 6, 'efekt'], [() => { const p = b.patron && KK.Patron.TUR[b.patron]; return p && p.yukle && p.yukle(); }, 6, 'patron'],
```

## 2. patronun işareti ayağına değil işe yarar yerine konsun (b.odak varsa)
Neden: 38 metrelik devin işareti en yakın levhada / çatlakta durmalı (limanın Demir Nine'si de `odak` taşır).
ESKİ:
```
const b = P.b; if (!b) return false; HE.x = b.x; HE.y = b.y + 3; HE.z = b.z; return true; }
```
YENİ:
```
const b = P.b; if (!b) return false; const o = b.odak; HE.x = o ? o.x : b.x; HE.y = o ? o.y : b.y + 3; HE.z = o ? o.z : b.z; return true; }
```
