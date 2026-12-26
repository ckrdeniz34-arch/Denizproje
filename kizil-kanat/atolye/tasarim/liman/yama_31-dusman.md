# yama_31-dusman.md: js/31-dusman.js için liman yamaları (role MISSION). `KK.Dusman.gor` tanımlı değilse ya da oynanan harita liman değilse davranış aynıdır.

Neden: Sisli Liman'ın görme kuralı (sisin içinde ağzı kapalı ejderhayı kimse görmez, ışığın bulduğunu herkes görür) js/36-liman.js'tedir; düşmanlar yalnız sorar. Her parça dosyada tam bir kez geçer.

## 1. soru
ESKİ:
```js
  const atisOldu = () => { D.sonAtis = t; D.say.atis++; };
```
YENİ:
```js
  const atisOldu = () => { D.sonAtis = t; D.say.atis++; };
  // haritanın görme kuralı: D.gor(k) false derse manga ya da makine ejderhayı görmez (Sisli Liman'ın sisi, js/36-liman.js). Tanımlı değilse herkes görür
  const gor = k => !D.gor || D.gor(k);
```

## 2. manga: görmediğine nişan almaz
ESKİ:
```js
return k > 0 && onde(m.x, m.y, m.z) && S.gorur(m.x, m.y + 2, m.z, O.p.x, O.p.y, O.p.z, m.engel); };
```
YENİ:
```js
return k > 0 && gor(m) && onde(m.x, m.y, m.z) && S.gorur(m.x, m.y + 2, m.z, O.p.x, O.p.y, O.p.z, m.engel); };
```

## 3. manga: görmeden uyanmaz
ESKİ:
```js
if ((d < a.fark || m.uyanik) && S.gorur(
```
YENİ:
```js
if ((d < a.fark || m.uyanik) && gor(m) && S.gorur(
```

## 4. manga: nişandayken gözden kaybolana ok atılmaz, yaylar iner
ESKİ:
```js
    if (m.durum === 2) { if (m.t > a.nisan + a.yayil + .2) {
```
YENİ:
```js
    if (m.durum === 2 && m.t < a.nisan * .85 && !gor(m)) { for (let i = 0; i < m.birim.length; i++) { const b = m.birim[i]; if (b.m === m && b.var && b.durum === NIS) { b.atis = -1; durumla(b, DUR); } } m.durum = 1; m.bekle = .7; return; }
    if (m.durum === 2) { if (m.t > a.nisan + a.yayil + .2) {
```

## 5. balista
ESKİ:
```js
k.los = d < k.menzil && d > a.en && S.gorur(
```
YENİ:
```js
k.los = d < k.menzil && d > a.en && gor(k) && S.gorur(
```

## 6. mancınık: görmeden uyanmaz
ESKİ:
```js
if (k.durum === 0) { if (d < k.menzil && d > a.en) { k.durum = 1; k.t = -R() * 1.5; } return; }
```
YENİ:
```js
if (k.durum === 0) { if (d < k.menzil && d > a.en && gor(k)) { k.durum = 1; k.t = -R() * 1.5; } return; }
```

## 7. mancınık: görmezse kol geride bekler
ESKİ:
```js
if (k.t > a.kur * .84 && k.kur < .86 && (Math.abs(f) > .5 || d < a.en)) k.t = a.kur * .84;
```
YENİ:
```js
if (k.t > a.kur * .84 && k.kur < .86 && (Math.abs(f) > .5 || d < a.en || !gor(k))) k.t = a.kur * .84;
```

## 8. balista: nişandayken gözden kaybolanı hemen bırakır (görüş üç adımda bir değil, o anda düşer)
ESKİ:
```js
    if (D.baris || O.olu || !S.acik) { if (k.durum === 2) k.durum = 1; k.parla = 0;
```
YENİ:
```js
    if (k.los && !gor(k)) k.los = 0; if (D.baris || O.olu || !S.acik) { if (k.durum === 2) k.durum = 1; k.parla = 0;
```
