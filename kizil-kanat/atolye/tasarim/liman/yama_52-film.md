# yama_52-film.md: js/52-film.js için liman filmlerinin ihtiyacı (js/53-film-liman.js). 1. haritanın filmlerinde hiçbir şey değişmez: yeni alanlar (`eksen`) yalnız liman filmlerinde var, gerisi dışa açmadır.

Her parça dosyada tam bir kez geçer.

## 1. başka haritanın filmi kendi eksenini verir (yuva yok): { x, y, z, yon }
ESKİ:
```js
  const cukur = (i, o) => { const q = KK.Yuva
```
YENİ:
```js
  // başka haritanın filmi ya da planı kendi eksenini verir (`eksen`: { x, y, z, yon } ya da onu döndüren işlev); Y ve golge o eksende okunur
  const eksenAl = f => { const e = typeof f === 'function' ? f() : f; if (!e) return; YR.x = e.x; YR.y = e.y; YR.z = e.z; YR.yon = e.yon; YR.c = cos(YR.yon); YR.s = sin(YR.yon); };
  const cukur = (i, o) => { const q = KK.Yuva
```

## 2. planın ekseni (kesmeden hemen sonra, gir'den önce)
ESKİ:
```js
a.kes = true; if (P.gir) P.gir(a); C.kam.near
```
YENİ:
```js
a.kes = true; if (P.eksen) eksenAl(P.eksen); if (P.gir) P.gir(a); C.kam.near
```

## 3. filmin ekseni
ESKİ:
```js
F.kur(); yuvaAl(); sakla();
```
YENİ:
```js
F.kur(); yuvaAl(); if (f.eksen) eksenAl(f.eksen); sakla();
```

## 4. ortak aletler dışa açılır (KK.Film.el): öteki haritaların film dosyaları kullanır
ESKİ:
```js
  F._ic = { YR, Y, yer, tablo,
```
YENİ:
```js
  // öteki haritaların film dosyaları (js/53-film-liman.js ...) aynı aletlerle çalışır
  F.el = { V, u_, D2, yum, ses, gur, tablo, TB, muzik, sifir, bakN, bakA, otur, BE, basEks, kay, nefes, esin, savrul, korAt, SICAK, SOLUK, isikV, dongu, sesler, birimler, alevler, alevKoy, guvenliYol, guvenliUc, devral, Y, YR, eksenAl, yer };
  F._ic = { YR, Y, yer, tablo,
```
