# yama_26-arac.md: js/26-arac.js için Sisli Liman yamaları (gemiler ve balina)

Uygulanmış ve denenmiş hali: `S/liman/arac/ust/js/26-arac.js`. Her eski parça dosyada tam bir kez geçer; sırayla uygulanır. Yazan ve denetleyen: `S/liman/arac/is/yama26.py` (dosya bu arada değiştiyse yeniden çalıştırın: tutmayan parçayı söyler).
Birinci haritaya etkisi: yok. Bütün kancalar `t.kin.<ad>` ya da `t.pk` varsa çalışır; eski türlerde bunlar yoktur. Tek ortak değişen: `gemi` için örnek sayısı 3 -> 10 (gol'de gemi yok).
Ardından yeni dosya js/29-arac-liman.js sayfaya eklenir (yama_index.md).

## 1. Bir türden en çok kaç araç çizilir: Sisli Liman'da on gemi
ESKİ:
```js
  const kemik = new Float32Array(PM * 12 * SATIR)
```
YENİ:
```js
  A.ADET = { gemi: 10 }; // veri dosyasındaki sayının yerine geçer (tür başına en çok örnek)
  const kemik = new Float32Array(PM * 12 * SATIR)
```

## 2. aynı
ESKİ:
```js
const en = j.adet || (j.mermi ? 80 : 16)
```
YENİ:
```js
const en = A.ADET[ad] || j.adet || (j.mermi ? 80 : 16)
```

## 3. Ek paketler (haritaya özel araçlar): listede adı geçen paket iner, geçmeyen bırakılır. Taban yüklemesi değişmez
ESKİ:
```js
  // ---------------------------------------------------------------- küçük matris işleri
```
YENİ:
```js
  // haritaya özel ek paketler (js/29-arac-liman.js): A.paket[ad] = { adlar: [türler], yukle(iç işlevler), birak() }. Listede türü geçen paket iner, geçmeyen bırakılır
  const temel = A.yukle; A.paket = {}; A.ekCiz = null; A.yukle = async l => { await temel(); for (const p in A.paket) { const q = A.paket[p]; if (l && l.some(a => q.adlar.indexOf(a) >= 0)) await q.yukle(A._); else if (q.birak) q.birak(); } };
  // ---------------------------------------------------------------- küçük matris işleri
```

## 4. Ek paketin taban dokularına ulaşması
ESKİ:
```js
const u = { uKemik: { value: doku }, uRenkD: { value: rk }
```
YENİ:
```js
A._.dokular = { renk: rk, ek }; const u = { uKemik: { value: doku }, uRenkD: { value: rk }
```

## 5. Araç silinirken türün kendi temizliği, satırın doğru havuza dönmesi
ESKİ:
```js
o.var = false; if (o.satir >= 0) { bosSatir.push(o.satir); o.satir = -1; } sondur(o);
```
YENİ:
```js
if (o.T.kin && o.T.kin.sil) o.T.kin.sil(o); o.var = false; if (o.satir >= 0) { (o.T.pk ? o.T.pk.bos : bosSatir).push(o.satir); o.satir = -1; } sondur(o);
```

## 6. Tür konurken kendi hali kurulur (tayfadan önce)
ESKİ:
```js
if (v.tayfa && t.yer && KK.Kal && KK.Kal.hazir) tayfaKoy(o); return id; };
```
YENİ:
```js
if (t.kin && t.kin.koy) t.kin.koy(o, v); if (v.tayfa && t.yer && KK.Kal && KK.Kal.hazir) tayfaKoy(o); return id; };
```

## 7. Türe özel alanlar
ESKİ:
```js
if (v.renk !== undefined) o.renk = M.clamp(v.renk | 0, 0, 4); if (abs(o.x - o.ox)
```
YENİ:
```js
if (v.renk !== undefined) o.renk = M.clamp(v.renk | 0, 0, 4); if (o.T.kin && o.T.kin.ayar) o.T.kin.ayar(o, v); if (abs(o.x - o.ox)
```

## 8. Türe özel durum alanları
ESKİ:
```js
d.tayfa = o.tayfa; d.grup = o.grup; if (t.kin && t.kin.uc)
```
YENİ:
```js
d.tayfa = o.tayfa; d.grup = o.grup; if (t.kin && t.kin.durum) t.kin.durum(o, d); if (t.kin && t.kin.uc)
```

## 9. Atışta türün kendi namlusu
ESKİ:
```js
o.atT = 0; o.kur = o.kurG = 0; o.bekle = 0;
```
YENİ:
```js
if (o.T.kin && o.T.kin.at) o.T.kin.at(o); o.atT = 0; o.kur = o.kurG = 0; o.bekle = 0;
```

## 10. Kendi kırılışı olan türler (ikiye bölünen gemi, barut)
ESKİ:
```js
const o = al(id); if (!o || o.yikik) return; const t = o.T; o.can = 0; if (!o.fiz)
```
YENİ:
```js
const o = al(id); if (!o || o.yikik) return; const t = o.T; if (t.kin && t.kin.kir) { t.kin.kir(o, x, y, z, guc); return; } o.can = 0; if (!o.fiz)
```

## 11. Kırıkken kendi adımı
ESKİ:
```js
if (o.yikik) fizik(o, dt); else {
```
YENİ:
```js
if (o.yikik) { if (t.kin && t.kin.yikAdim) t.kin.yikAdim(o, dt); else fizik(o, dt); } else {
```

## 12. Kendi yüzüşü (şamandıra, batan gemi) ve sandıktaki yumurtanın yüksekliği
ESKİ:
```js
if (t.su) yuzer(o, dt); if (o.ust >= 0) { const k = al(o.ust); if (k) { qd(k.q, 0, .36, 0, vA);
```
YENİ:
```js
if (t.su && !(t.kin && t.kin.yuz && t.kin.yuz(o, dt))) yuzer(o, dt); if (o.ust >= 0) { const k = al(o.ust); if (k) { qd(k.q, 0, k.T.ekY === undefined ? .36 : k.T.ekY, 0, vA);
```

## 13. Alevini kendisi yürüten tür
ESKİ:
```js
if (o.yaniyor > 0 || o.kor > 0 || o.duman >= 0) yanmaAdim(o, dt); }
```
YENİ:
```js
if ((o.yaniyor > 0 || o.kor > 0 || o.duman >= 0) && !(t.kin && t.kin.kendi)) yanmaAdim(o, dt); }
```

## 14. Çizim: görünmeyen aracın satırı kendi havuzuna döner
ESKİ:
```js
if (!ic && !gl && !uz) { if (o.satir >= 0) { bosSatir.push(o.satir); o.satir = -1; } o.lod = -1; continue; }
```
YENİ:
```js
const bs = t.pk ? t.pk.bos : bosSatir; if (!ic && !gl && !uz) { if (o.satir >= 0) { bs.push(o.satir); o.satir = -1; } o.lod = -1; continue; }
```

## 15. Çizim: ek paketin matrisleri kendi dokusuna yazılır
ESKİ:
```js
if (o.satir < 0) { if (!bosSatir.length) continue; o.satir = bosSatir.pop(); o.kirli = true; } sat = o.satir; if (o.kirli || o.yikik) { satirYaz(o); o.kirli = false; }
```
YENİ:
```js
if (o.satir < 0) { if (!bs.length) continue; o.satir = bs.pop(); o.kirli = true; } sat = o.satir; if (o.kirli || o.yikik) { if (t.pk) t.pk.yaz(o); else satirYaz(o); o.kirli = false; }
```

## 16. Çizim: ek paketin satırları karta gider
ESKİ:
```js
if (sonS >= ilk) yukleSatir(); A.gorunen = gor;
```
YENİ:
```js
if (sonS >= ilk) yukleSatir(); if (A.ekCiz) A.ekCiz(); A.gorunen = gor;
```

## 17. Ağlar: iki yeni mermi görünüşü
ESKİ:
```js
kaya: ['kaya', .7] };
```
YENİ:
```js
kaya: ['kaya', .7], ag: ['ag', 1], agsarili: ['agsarili', 1] };
```

## 18. Ağ küçük bir topak olarak doğar, yarım saniyede açılır
ESKİ:
```js
m.var = true; m.t = t; m.k = k[1];
```
YENİ:
```js
m.var = true; m.t = t; m.k = t.acilir ? .15 : k[1];
```

## 19. aynı
ESKİ:
```js
m.x = x; m.y = y; m.z = z; if (m.don >= 0)
```
YENİ:
```js
m.x = x; m.y = y; m.z = z; if (m.t.acilir && m.k < 1) m.k = Math.min(1, m.k + .0167 / m.t.acilir); if (m.don >= 0)
```

## 20. Gövdeye sarılmış ağ ejderle birlikte yatar: isteğe bağlı son değer tam duruş (THREE.Quaternion)
ESKİ:
```js
A.mermiAyar = (i, x, y, z, dx, dy, dz) => { const m = mermiler[i]; if (!m || !m.var) return;
```
YENİ:
```js
A.mermiAyar = (i, x, y, z, dx, dy, dz, q) => { const m = mermiler[i]; if (!m || !m.var) return; if (q) { m.x = x; m.y = y; m.z = z; m.q[0] = q.x; m.q[1] = q.y; m.q[2] = q.z; m.q[3] = q.w; return; }
```

## 21. Büyük mermi ekran kenarında kaybolmasın
ESKİ:
```js
if (!icte(x, y, z, 3)) continue;
```
YENİ:
```js
if (!icte(x, y, z, m.t.r > 3 ? m.t.r : 3)) continue;
```

## 22. Işın: yanıp gitmiş yelkenin kutusu yok sayılır
ESKİ:
```js
for (const k of t.kutu) { let t0 = 0,
```
YENİ:
```js
for (const k of t.kutu) { if (k[6] && t.kin.kutuYok(o, k[6])) continue; let t0 = 0,
```

## 23. Çarpışma: aynı
ESKİ:
```js
for (const k of t.kutu) { let d2 = 0,
```
YENİ:
```js
for (const k of t.kutu) { if (k[6] && t.kin.kutuYok(o, k[6])) continue; let d2 = 0,
```

## 24. İç işlevler ek paketlere açılır
ESKİ:
```js
  A._ = { U, tur, kemik, KIN };
```
YENİ:
```js
  Object.assign(A._, { U, tur, kemik, KIN, matQ, al, yuzer, tayfaDagit, yigin, dizi });
```

## 25. A._ yükleme sırasında da var olmalı
ESKİ:
```js
sqrt = Math.sqrt, sin = Math.sin, cos = Math.cos, abs = Math.abs, atan2 = Math.atan2, PI = Math.PI;

```
YENİ:
```js
sqrt = Math.sqrt, sin = Math.sin, cos = Math.cos, abs = Math.abs, atan2 = Math.atan2, PI = Math.PI; A._ = {};

```

