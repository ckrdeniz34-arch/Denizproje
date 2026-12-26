# yama_33-gorev.md: js/33-gorev.js için liman yamaları (role MISSION). Yeni alanlar yalnız `KK.Bolumler.liman`da ve yeni patronda var; 'gol' haritasında davranış aynıdır.

Her parça dosyada tam bir kez geçer.

## 1. yarım kalan görev: aşamanın ve patronun kendi "geçilmiş say" işlevi
Neden: Demir Nine rıhtımda kırılıp batmaya başlamasın, sessizce kalksın; barut mavnaları da yok sayılsın.
ESKİ:
```js
if (q.patron) { const b = P.b; if (b) { b.durum = 7; S.hedefSil(b);
```
YENİ:
```js
if (a.atla) a.atla(G); if (q.patron) { const b = P.b; if (b && b.T.atla) b.T.atla(b); else if (b) { b.durum = 7; S.hedefSil(b);
```

## 2. doğuş yeri: aşama kendi yerini söyleyebilir
Neden: limanda sisin içinde, hareket eden geminin arkasında doğmak gerekir.
ESKİ:
```js
if (!i || !a) return ilkYer(); const h = hedefBul(a) ? HE : null, sb =
```
YENİ:
```js
if (!i || !a) return ilkYer(); const h = hedefBul(a) ? HE : null; if (typeof a.dogum === 'function') { const y = a.dogum(G, h); if (y) return y; } const sb =
```

## 3. yumurta: bölümün kendi yeri ve rengi
Neden: yumurta batan geminin sandığında, suyun üstünde yüzer.
ESKİ:
```js
    if (G.yumurta) return; const b = P.b,
```
YENİ:
```js
    if (G.yumurta) return; if (G.B.yumurtaKoy) { G.yumurta = G.B.yumurtaKoy(G); return; } const b = P.b,
```

## 4. pençedeki yumurtanın ışığı: her haritanın kendi rengi
ESKİ:
```js
KK.Isik.ekle(e.x, e.y + .6, e.z, 15, YUI,
```
YENİ:
```js
KK.Isik.ekle(e.x, e.y + .6, e.z, 15, G.B.yumurtaIsik || YUI,
```

## 5. ölünce: hedefi yürüyen aşamada (patron gemisi) doğuş yeri yeniden hesaplanır
ESKİ:
```js
as && !as.kontrol ? dogumYeri(as, G.no)
```
YENİ:
```js
as && (!as.kontrol || as.gezer) ? dogumYeri(as, G.no)
```

## 6. yarım kalan görev sürerken bölüm kendi sayılarını geri okur
Neden: "Gölge" madalyası (ışığa hiç yakalanma) kontrol noktasından sonra da doğru bilinsin.
ESKİ:
```js
finally { S.sayma = true; } S.sustur(); }
```
YENİ:
```js
finally { S.sayma = true; } S.sustur(); if (b.surdur) b.surdur(v); }
```

## 7. sis denizi haritayla birlikte kurulur
Neden: js/27-sis.js arazi, gök, su, bitki ve yapılardan sonra kurulur; sisi olmayan haritada kapalı kalır.
ESKİ:
```js
[() => KK.Yapi.yukle(t.yapi || [], G.K), 18, 'yapı'],
```
YENİ:
```js
[() => KK.Yapi.yukle(t.yapi || [], G.K), 18, 'yapı'], [() => KK.Sis && (b.sisDenizi ? KK.Sis.yukle && KK.Sis.yukle(b.sisDenizi) : KK.Sis.birak && KK.Sis.birak()), 4, 'sis'],
```

## 8. harita bırakılınca sis de bırakılır
ESKİ:
```js
for (const a of ['Arazi', 'Su', 'Bitki']) if (KK[a].birak) KK[a].birak(); };
```
YENİ:
```js
for (const a of ['Sis', 'Arazi', 'Su', 'Bitki']) if (KK[a] && KK[a].birak) KK[a].birak(); };
```
