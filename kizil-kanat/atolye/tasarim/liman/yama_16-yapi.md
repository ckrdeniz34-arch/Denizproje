# yama_16-yapi.md: js/16-yapi.js için liman yamaları (yalnız veri alanı olan türlerde ve yerlerde etkili; 'gol' haritasında bu alanlar yok, davranış değişmez)

Uygulanmış ve denenmiş hali: `/tmp/claude-0/s/783266936784/scratchpad/ej/liman/yapi/ust/js/16-yapi.js`. Her parça dosyada tam bir kez geçer: ESKİ -> YENİ. Yamasız da çalışır: o zaman fener vurulduğu yana değil hep aynı iki yöne devrilir, zincir taş tozu çıkarır, küçük eşyalar her uzaklıkta çizilir, ağaç yapının içinden çıkabilir.

## 1. çok yöne devrilen yapı (deniz feneri): yön seçici
ESKİ:
```js
  Y.yik = (id, dx, dz, neden, sec) => {
```
YENİ:
```js
  // çok yöne devrilebilen yapı (bilgi.yonler: yerel yönler, rad; deniz feneri): vurulduğu yana en yakın yön; o yan karaysa (75 dereceden uzaksa) darbenin gittiği yana. X, Z: merminin yerel gidiş yönü
  const yonSec = (Q, X, Z) => { if (hyp(X, Z) < 1e-4) return Q.length >> 1; let en = 9; const ara = a => { let k = 0; en = 9; for (let i = 0; i < Q.length; i++) { const f = Math.abs(M.wrap(Q[i] - a)); if (f < en) { en = f; k = i; } } return k; }, i = ara(Math.atan2(-X, Z)); return en < 1.31 ? i : ara(Math.atan2(X, -Z)); };
  Y.yik = (id, dx, dz, neden, sec) => {
```

## 2. yik içinde değişke seçimi
ESKİ:
```js
if (sec !== undefined && t.iz[sec]) v = sec; e.iz = t.iz[v];
```
YENİ:
```js
if (b.yonler) v = yonSec(b.yonler, X, Z); if (sec !== undefined && t.iz[sec]) v = sec; e.iz = t.iz[v];
```

## 3. zincir düşerken taş tozu ve taş sesi çıkmasın (bilgi.yikSes)
ESKİ:
```js
const oy = e.y + 1.5; KK.Efekt.toz(
```
YENİ:
```js
if (b.yikSes) { cal(b.yikSes, e.x, e.y + 5, e.z, 1.5, .55); KK.yay('yikildi', { id, tur: t.ad, x: e.x, y: e.y, z: e.z, grup: e.d.grup, boy: h }); return; } const oy = e.y + 1.5; KK.Efekt.toz(
```

## 4. küçük süs yapıları uzakta çizilmez (bilgi.uzak: metre)
ESKİ:
```js
kir = c.ky && (e.durum > 1 || e.durum === 1 && d < A.kirik);
```
YENİ:
```js
kir = c.ky && (e.durum > 1 || e.durum === 1 && d < A.kirik); if (t.b.uzak && d > t.b.uzak) continue;
```

## 5. ... aynaya girmez
ESKİ:
```js
if (d < A.aynaUz && gorur(e.x, -cy, e.z, r))
```
YENİ:
```js
if (d < A.aynaUz && !t.b.uzak && gorur(e.x, -cy, e.z, r))
```

## 6. ... uzak gölge haritasına girmez
ESKİ:
```js
const e = t.ornek[i]; if (hyp(e.x - B.x, e.z - B.z) > B.r * 1.5 + t.rk + 320) continue;
```
YENİ:
```js
const e = t.ornek[i]; if (t.b.uzak || hyp(e.x - B.x, e.z - B.z) > B.r * 1.5 + t.rk + 320) continue;
```

## 7. yerleşimin 'acik' listesi (dünya x, z, r): yapıların içinden ağaç çıkmasın
ESKİ:
```js
if (K.patron) Lt.patron = cv(K.patron);
```
YENİ:
```js
if (K.acik && KK.Bitki && KK.Bitki.ac) for (const q of K.acik) KK.Bitki.ac(q[0], q[1], q[2]); if (K.patron) Lt.patron = cv(K.patron);
```
