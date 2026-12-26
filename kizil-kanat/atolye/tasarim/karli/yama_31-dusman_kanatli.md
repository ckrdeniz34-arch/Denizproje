# js/31-dusman.js: kanatlılar
Neden: Kanatlılar (js/39-kanatli.js) düşman listesine girer: görev motoru gruplarını sayar, işaretler, uyandırır. js/39 yoksa hiçbir şey değişmez.

## 1. uçanların listesi (js/39-kanatli.js bu diziyi kendi listesi yapar)
ESKİ:
```
kayiklar: [], yapilar: [], baris: false,
```
YENİ:
```
kayiklar: [], ucanlar: [], yapilar: [], baris: false,
```

## 2. gruplar uçanları da sayar; mangalar sonda kalır (en yakın aranırken en son bakılır)
ESKİ:
```
const LISTE = [D.yapilar, D.makineler, D.kayiklar, D.mangalar],
```
YENİ:
```
const LISTE = [D.yapilar, D.makineler, D.kayiklar, D.ucanlar, D.mangalar],
```

## 3. sağ kalan
ESKİ:
```
D.sag = grup => { let n = 0; for (let j = 0; j < 4; j++) {
```
YENİ:
```
D.sag = grup => { let n = 0; for (let j = 0; j < 5; j++) {
```

## 4. toplam: düşen kanatlı listeden çıkar, toplamı modülün kendisi bilir
ESKİ:
```
D.toplam = grup => { let n = 0; for (let j = 0; j < 4; j++) { const L = LISTE[j];
```
YENİ:
```
D.toplam = grup => { let n = KK.Kanatli ? KK.Kanatli.toplam(grup) : 0; for (let j = 0; j < 5; j++) { if (j === 3) continue; const L = LISTE[j];
```

## 5. en yakın
ESKİ:
```
for (let j = 0; j < 4; j++) { const L = LISTE[j]; if (j === 3 && en) break;
```
YENİ:
```
for (let j = 0; j < 5; j++) { const L = LISTE[j]; if (j === 4 && en) break;
```

## 6. uyandırma ve uyutma sürünün kendisine de gider
ESKİ:
```
D.uyandir = grup => D.gez(grup, h => { h.uyanik = true; h.uyku = false; }); D.uyut = grup => D.gez(grup, h => { h.uyku = true; });
```
YENİ:
```
D.uyandir = grup => { D.gez(grup, h => { h.uyanik = true; h.uyku = false; }); if (KK.Kanatli) KK.Kanatli.uyandir(grup); }; D.uyut = grup => { D.gez(grup, h => { h.uyku = true; }); if (KK.Kanatli) KK.Kanatli.uyut(grup); };
```

## 7. geçilmiş aşama: sessizce kaldırılır
ESKİ:
```
const oldur = h => { if (h.birim) {
```
YENİ:
```
const oldur = h => { if (h.tur === 'kanatli') h.oldur(); else if (h.birim) {
```

## 8. aynı: gez sırasında liste kısalabilir, uçanlar modülün kendi işleviyle silinir
ESKİ:
```
D.grupOldur = grup => D.gez(grup, h => { if (h.canli()) oldur(h); });
```
YENİ:
```
D.grupOldur = grup => { if (KK.Kanatli) KK.Kanatli.grupOldur(grup); D.gez(grup, h => { if (h.canli()) oldur(h); }); };
```

## 9. yerleşim listesi: kanatlilar [{ grup, n, x, z, y?, yon?, tunek, uyku }]
ESKİ:
```
for (const v of l.esyalar || []) S.esyaKoy(v.tur, v.x, v.y === undefined ? yer(v.x, v.z) : v.y, v.z, v); return kim;
```
YENİ:
```
for (const v of l.esyalar || []) S.esyaKoy(v.tur, v.x, v.y === undefined ? yer(v.x, v.z) : v.y, v.z, v); if (l.kanatlilar && KK.Kanatli) KK.Kanatli.kur(l.kanatlilar); return kim;
```

## 10. temizlik
ESKİ:
```
D.temizle = () => { for (const b of BR) if (b.var) birak(b);
```
YENİ:
```
D.temizle = () => { if (KK.Kanatli) KK.Kanatli.temizle(); for (const b of BR) if (b.var) birak(b);
```
