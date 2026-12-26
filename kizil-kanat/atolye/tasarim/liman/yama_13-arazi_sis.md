# yama_13-arazi_sis.md: js/13-arazi.js için sis denizi yaması (role SIS). Kıyı yamasından (yama_13-arazi.md, betik/yama13.py) SONRA uygulanır; metinleri ikisinde de tam bir kez geçer.

Etkisi yalnız `kiyi: 1` olan haritada: 'gol' haritasının gölgelendiricileri bayt bayt aynı kalır.

## 1. sisin altındaki kaya güneş almasın
Neden: arazinin güneşi köşelerde pişmiştir (vB.z, vB.w), uArz'dan okunmaz. js/27-sis.js sisin gölgesini uArz.y'ye yazar; yer de onu saymazsa sisin içindeki yar altın gibi parlar.
ESKİ:
```js
float bindir(float w, float h, float h0){
```
YENİ:
```js
#ifdef KIYI
/* sis denizi (27-sis.js): uArz.y sisin gölgesini de taşır. Dağın kendi gölgesi köşelerde pişmiştir, o yüzden yalnız sisin tavanına (uDzB.w) kadarı sayılır; sis yoksa uDzB.z = 0 */
uniform vec4 uDzB; float denizGun(vec3 P){ if (uDzB.z < .5) return 1.; vec4 a = arz(P.xz); return smoothstep(-a.w, a.w, P.y - min(a.y, uDzB.w)); }
#endif
float bindir(float w, float h, float h0){
```

## 2. ... asıl yüzeyde
ESKİ:
```js
if (uGolge.x > .5 && g > .004) g *= golgeYakin(P + N0 * uGolge.z);
```
YENİ:
```js
if (uGolge.x > .5 && g > .004) g *= golgeYakin(P + N0 * uGolge.z);
#ifdef KIYI
  g *= denizGun(P);
#endif
```

## 3. ... ve aynadaki ucuz kopyada
ESKİ:
```js
y.ao = vB.x; oRenk = cik(sis(isikla(y, vB.z) + vec3(4., .9, .1) * yk.g * yk.g, P));
```
YENİ:
```js
y.ao = vB.x; float ug = vB.z;
#ifdef KIYI
  ug *= denizGun(P);
#endif
  oRenk = cik(sis(isikla(y, ug) + vec3(4., .9, .1) * yk.g * yk.g, P));
```

## 4. ucuz kopyaya bölüm anahtarı
ESKİ:
```js
ucuz: at(KK.C.malzeme({ tanim: '#define UCUZ', vs: VS, fs: FS, u: un, ayar: ay })),
```
YENİ:
```js
ucuz: at(KK.C.malzeme({ tanim: (h.kiyi ? '#define KIYI\n' : '') + '#define UCUZ', vs: VS, fs: FS, u: un, ayar: ay })),
```
