# yama_14-su.md: js/14-su.js için sis denizi ve liman suyu (role SIS). 1-13 yalnız 'liman' halinde etkilidir: 'gol' suyunun gölgelendiricisi ve dalgaları bayt bayt aynı kalır. 14 her haritada geçerli, resmi değiştirmez (hedefler yüklemede kurulur).

js/27-sis.js yokken de çalışır (o zaman yalnız yeni dalga sayıları ve dingin koy işler).

## 1. limanın suyu: açıkta uzun ölü dalga, koyda dingin ve koyu; sisli sabahta kırılan dalga köpüğü yok, köpük kayalarda
ESKİ:
```js
    liman: { yon: 95, acik: 1, tepe: 38, b: [[331, 70, 17, .030, 1, .6], [71, 17, 3, .042, .9, 1.0], [14.3, 3, .5, .045, 0, 1.3], [2.9, .5, .08, .042, 0, 1.5]], hare: [.45, 1.9, .0007, .15], renk: [.008, .026, .030], sog: [.50, .15, .16], kiyi: [11, 8.5, 6.5, .85], kopuk: 1, kes: [2.4, 2.2], genlik: 1.3, pay: .5, yama: 1.05, sss: [.010, .040, .034] },
```
YENİ:
```js
    // koy: [yerin adı, koyun içinde dalganın kalan payı]; deniz: üstünde sis denizi var (js/27-sis.js): yansıma sisin içinden geçer
    liman: { yon: 48, acik: 1, tepe: 66, koy: ['koy_ici', .40], deniz: 1, b: [[331, 100, 22, .030, 1, .5], [71, 22, 4, .031, .9, 1.0], [14.3, 4, .6, .031, 0, 1.3], [2.9, .6, .08, .030, 0, 1.5]], hare: [.40, 1.7, .0005], renk: [.0050, .0175, .0205], sog: [.50, .15, .16], kiyi: [12, 8.5, 7.5, 1.0], genlik: 1.3, pay: .5, yama: 1.05, sss: [.008, .032, .028] },
```

## 2. dingin koy, köşede
ESKİ:
```js
float s = mix(.16, 1., smoothstep(0., uKiy.x * .55, -arz(w).x)); vec3 y = (a + b) * s;
```
YENİ:
```js
float s = mix(.16, 1., smoothstep(0., uKiy.x * .55, -arz(w).x));
#ifdef KOY
  s *= mix(uKoy.w, 1., smoothstep(.85, 1.6, distance(w, uKoy.xy) / uKoy.z));
#endif
  vec3 y = (a + b) * s;
```

## 3. ... değişkeni
ESKİ:
```js
uniform vec4 uBoy, uIzg, uKiy; out vec3 vP; out vec3 vQ;
```
YENİ:
```js
uniform vec4 uBoy, uIzg, uKiy, uKoy; out vec3 vP; out vec3 vQ;
```

## 4. ... küçük kırışıklar da azalır
ESKİ:
```js
vec4(vQ.z, mix(vQ.z, 1., .5), 1., 1.); kk.zw
```
YENİ:
```js
vec4(vQ.z, mix(vQ.z, 1., .5), 1., 1.);
#ifdef KOY
  kk.zw *= mix(.60, 1., vQ.z);
#endif
  kk.zw
```

## 5. göğün yansıması sisin içinden geçer
Neden: sisin altındaki su açık göğü yansıtamaz; uzaktaki her şeyin yansısı sisin kendi ışığına erir. Deliklerin içinde gök yeniden görünür. Yeni doku okunmaz (su zaten 16 doku kullanıyor).
ESKİ:
```js
vec3 gk = gokKure(R, 6. * sqrt(sqrt(var + 1e-5))) * Th + f0, yn = gk;
```
YENİ:
```js
vec3 gk = gokKure(R, 6. * sqrt(sqrt(var + 1e-5))) * Th + f0;
#ifdef DENIZ
  float dYol = 0., dYog = 0., dOrt = 0.; vec3 dRenk = vec3(0.), dKop = vec3(0.); if (uDzB.z > .5) { float dl = 0.; for (int i = 0; i < 6; i++) { vec4 s4 = uDzD[i]; if (s4.z > 1.) dl = max(dl, (1. - smoothstep(s4.z * .78, s4.z, distance(vP.xz, s4.xy))) * s4.w); } float ust = max(uDzA.y - vP.y, 1.); dYol = ust / max(R.y, .03); dYog = uDzA.z * (1. - dl); dOrt = 1. - dl; dKop = denizIsik(ust * .5, .8, denizFaz(0.)) * 1.15; dRenk = denizIsik(ust * .55, .8, denizFaz(dot(R, uGunYon))) * Th + f0; gk = mix(dRenk, gk, exp(-dYog * dYol)); }
#endif
  vec3 yn = gk;
```

## 6. ... aynadaki cisimlerinki de
ESKİ:
```js
yn = mix(gk, yr, kn.x * kn.y * uAy.x); }
```
YENİ:
```js

#ifdef DENIZ
    yr = mix(dRenk, yr, exp(-dYog * min(D, dYol)));
#endif
    yn = mix(gk, yr, kn.x * kn.y * uAy.x); }
```

## 7. su görünmüyorsa ayna çizilmez
Neden: sisin üstünde uçarken su hiç görünmez; aynanın 180 bin üçgeni boşuna çizilmesin.
ESKİ:
```js
const ay = H.lav ? 0 : M.clamp((320 - C.kam.position.y) / 70, 0, 1);
```
YENİ:
```js
const ay = H.lav || H.deniz && KK.Sis && KK.Sis.suGor && !KK.Sis.suGor() ? 0 : M.clamp((320 - C.kam.position.y) / 70, 0, 1);
```

## 8. malzeme anahtarları
ESKİ:
```js
: C.malzeme({ tanim: (H.kopuk ? '#define KOPUK\n' : '') + (S.AYAR.indexOf(A) === 0 ? '#define DUSUK' : ''), vs: VS, fs: FS,
```
YENİ:
```js
: C.malzeme({ tanim: (H.kopuk ? '#define KOPUK\n' : '') + (KY ? '#define KOY\n' : '') + (S.AYAR.indexOf(A) === 0 ? '#define DUSUK' : ''), vs: VS, fs: (H.deniz && KK.GL.deniz || '') + FS,
```

## 9. ... ve koyun yeri
ESKİ:
```js
uSuS: u(V3(...(H.sss || [0, 0, 0]))) } });
```
YENİ:
```js
uSuS: u(V3(...(H.sss || [0, 0, 0]))), uKoy: u(KY ? V4(KY.x, KY.z, KY.r, KY.k) : V4(0, 0, 1, 1)) } });
```

## 10. ... yüklenirken bulunur
ESKİ:
```js
const C = KK.C, dd = dalgalar(), n = A.doku; karaBul();
```
YENİ:
```js
{ const y = H.koy && KK.Arazi.harita && KK.Arazi.harita.yer && KK.Arazi.harita.yer[H.koy[0]]; KY = y ? { x: y.x, z: y.z, r: y.r || 480, k: H.koy[1] } : null; } const C = KK.C, dd = dalgalar(), n = A.doku; karaBul();
```

## 11. işlemcideki dalga da koyda küçülür (gemiler, ejderhanın pençesi)
ESKİ:
```js
k = .16 + .84 * d * d * (3 - 2 * d); let a = x, b = z;
```
YENİ:
```js
k = (.16 + .84 * d * d * (3 - 2 * d)) * (KY ? KY.k + (1 - KY.k) * M.smooth(.85, 1.6, Math.sqrt((x - KY.x) * (x - KY.x) + (z - KY.z) * (z - KY.z)) / KY.r) : 1); let a = x, b = z;
```

## 12. koyun yerini tutan değişken
ESKİ:
```js
let A = null, H = null, cpu = null, kur1 = false, no = 0;
```
YENİ:
```js
let A = null, H = null, KY = null, cpu = null, kur1 = false, no = 0; // KY: dingin koy (haritanın bir yeri)
```

## 13. köpük sisin altında açık göğün ışığını almaz
Neden: sisin altındaki köpük, kendisini örten sisten üç kat parlak kalıyor, kıyıda kayayı saklayan sisin içinden ince beyaz bir tel gibi parlıyordu. Sisin kendi ışığıyla aydınlanır; deliklerin içinde eskisi gibi beyaz. Yakındaki alevler ve lambalar üstüne eklenir.
ESKİ:
```js
vec3 kr0 = ortam(kn2) + gu * ((.25 + .75 * max(dot(kn2, uGunYon), 0.)) / PI);
```
YENİ:
```js
vec3 kr0 = ortam(kn2) + gu * ((.25 + .75 * max(dot(kn2, uGunYon), 0.)) / PI);
#ifdef DENIZ
  kr0 = mix(kr0, min(kr0, dKop), dOrt);
#endif
 
```

## 14. halka ve iz hedefleri yüklemede kurulsun (bütün haritalar)
Neden: uzak iz haritası dört adımda bir çizilir; ısınma üç kare sürdüğü için ikinci hedefi ilk kez oyunda doğuyordu (oyunda bir doku, 'gol' haritasında da). Resim değişmez.
ESKİ:
```js
etk = [h(), h()]; uzk = [z(), z()];
```
YENİ:
```js
etk = [h(), h()]; uzk = [z(), z()]; for (const t of etk.concat(uzk)) C.r.initRenderTarget(t);
```
