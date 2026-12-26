# js/13-arazi.js: coast rock (`#define KIYI`), switched on only by maps whose harita JSON has `kiyi: 1` (liman). On map `gol` the preprocessor removes all of it: pictures of three views with and without yama_13 and yama_15 differ by at most 1/255 in fewer than 50 of 204 800 pixels, triangles and calls are equal (betik/gol_kiyas.py).
Apply automatically (checks that every place is found exactly once, writes the result to a new file, never touches js/ itself):
`python3 /tmp/claude-0/s/783266936784/scratchpad/ej/liman/arazi/betik/yama13.py /tmp/13-arazi.js && node --check /tmp/13-arazi.js`, then copy it over js/13-arazi.js.
What it does: no granite domes and granite lichen; tilted strata bands (same dip as the geometry), black algae at the tide line, wet dark shining splash zone (height baked per vertex by paket_kiyi.py), orange and grey lichen above, moss on ledges; sand texture only where the colour map is pale; greener far hills; wet loose rocks up to 4 m; the sheen of wet rock is widened by the spread of normals inside a pixel (no burning single pixels); inside the fog the fine mesh ends at half the distance.
### kubbe yok
BUL:
```
#ifndef SADE
      kub = smoothstep(.985, .92, Ny.y);
```
YERİNE:
```
#if !defined(SADE) && !defined(KIYI)
      kub = smoothstep(.985, .92, Ny.y);
```

### granit likeni yalnız granitte
BUL:
```
#ifndef SADE
  /* liken:
```
YERİNE:
```
#if !defined(SADE) && !defined(KIYI)
  /* liken:
```

### kıyı kayası
BUL:
```
float pu = mix(uKaro[1].z, .46, leke * dik * .7);
```
YERİNE:
```
float pu = mix(uKaro[1].z, .46, leke * dik * .7);
#ifdef KIYI
  /* kıyı kayası, denizden yukarı: kara yosun ve midye, dalganın ıslattığı parlak kuşak (vB.y'de pişmiş), üstünde öbek öbek turuncu liken, yukarıda gri liken */
  float serpi = smoothstep(.30, .80, vB.y + (l - 1.) * .22 + (gr - .5) * .45) * smoothstep(19., 9., P.y); if (acikK > .01) { float a1 = gurultu(vec2(P.x + P.z, P.y * 1.15) * .13 + 3.), b1 = gurultu(vec2(P.x - P.z * .8, P.y * 1.1) * .61 + 7.), e1 = gurultu(vec2(P.x * .9 + P.z, P.y) * 2.9), q1 = a1 * .46 + b1 * .32 + e1 * .22, yak = smoothstep(1100., 240., uz);
    /* yatık katmanlar: bütün kıyıda aynı eğim (yuzey_kiyi.py AYAR_KIYI 2 ve 3 ile aynı); kara bazalt ile boz kumtaşı bantları */
    float ky = P.y + .30 * (P.x * .8192 - P.z * .5736) + (gurultu(P.xz * .013 + P.y * .004) - .5) * 9., k1 = gurultu(vec2(ky * .165, 3.7)) * .55 + gurultu(vec2(ky * .62, 11.3 + P.x * .004)) * .30 + gurultu(vec2(ky * 2.1, 5.1)) * .15; c *= mix(vec3(1.), mix(vec3(.62, .65, .70), vec3(1.34, 1.22, 1.06), smoothstep(.36, .64, k1)), dik * .62);
    float tu = smoothstep(.60, .69, q1 + (l - 1.) * .18) * smoothstep(4.5, 11., P.y + a1 * 5.) * smoothstep(52., 16., P.y + a1 * 26.) * (1. - .9 * serpi); c = mix(c, vec3(.215, .100, .028) * (.30 + .75 * l), tu * mix(.12, .44, yak)); float gl1 = smoothstep(.50, .66, b1 * .45 + e1 * .20 + gurultu(vec2(P.x + P.z * .7, P.y) * .31 + 19.) * .35) * smoothstep(7., 18., P.y + b1 * 6.) * (1. - tu); c = mix(c, vec3(.190, .188, .165) * (.45 + .60 * l), gl1 * .34);
    c = mix(c, vec3(.017, .021, .009) * (.5 + .9 * l), smoothstep(10., 2., P.y + b1 * 5.5 - e1 * 2.) * .84); }
  /* çıkıntılarda yosun, kısa ot, eğrelti */
  float cik1 = smoothstep(.46, .72, Ny.y + (gr - .5) * .30 + (h - .6) * .20) * dik * smoothstep(8., 20., P.y + gr * 5.); c = mix(c, mix(vec3(.036, .052, .016), vec3(.072, .080, .032), smoothstep(.35, .7, gurultu(P.xz * .17 + 5.))) * (.45 + .65 * l), cik1 * .85); pu = mix(pu, .93, cik1);
  c *= 1. - .48 * serpi; pu = mix(pu, .23, serpi * .92);
#endif
```

### ıslak kayanın parıltısı
BUL:
```
pu = mix(pu, 1., smoothstep(-.05, -.3, P.y));
```
YERİNE:
```
pu = mix(pu, 1., smoothstep(-.05, -.3, P.y));
#ifdef KIYI
  /* parıltı tek tek piksellerde yanmasın: pikselin içindeki normal dağılımı pürüze eklenir (Tokuyoshi-Kaplanyan) */
  { vec3 nx = dFdx(Nn), ny = dFdy(Nn); float a = pu * pu; pu = sqrt(sqrt(min(a * a + min(.6 * (dot(nx, nx) + dot(ny, ny)), .20), 1.))); }
#endif
```

### kum yalnız açık renkli yerde
BUL:
```
w = smoothstep(2.4, .5, P.y + gr * 1.6) * smoothstep(.80, .93, N0.y); if (w > .02)
```
YERİNE:
```
w = smoothstep(2.4, .5, P.y + gr * 1.6) * smoothstep(.80, .93, N0.y);
#ifdef KIYI
  w = smoothstep(4.6, 3., P.y + gr * 1.6) * smoothstep(.80, .93, N0.y) * smoothstep(.105, .175, dot(renk, vec3(.3333)));
#endif
  if (w > .02)
```

### bölüm anahtarı
BUL:
```
const sade = KK.Kalite.duzey === 0 ? '#define SADE\n' : ''
```
YERİNE:
```
const kiyi = h.kiyi ? '#define KIYI\n' : '', sade = kiyi + (KK.Kalite.duzey === 0 ? '#define SADE\n' : '')
```

### uzak halka çayırı
BUL:
```
cay = mix(vec3(.170, .138, .066), vec3(.078, .094, .036), smoothstep(.3, .7, a * .5 + b * .5)) * (.75 + .5 * c0);
```
YERİNE:
```
cay = mix(vec3(.170, .138, .066), vec3(.078, .094, .036), smoothstep(.3, .7, a * .5 + b * .5)) * (.75 + .5 * c0);
#ifdef KIYI
  cay = mix(vec3(.105, .118, .044), vec3(.050, .070, .022), smoothstep(.3, .7, a * .5 + b * .5)) * (.75 + .5 * c0);
#endif
```

### uzak halka anahtarı
BUL:
```
hm(KK.Kalite.duzey === 0 ? '#define UCUZ' : '')
```
YERİNE:
```
hm((A.harita.kiyi ? '#define KIYI\n' : '') + (KK.Kalite.duzey === 0 ? '#define UCUZ' : ''))
```

### sisin içinde kısa ayrıntı
BUL:
```
r0 = a.l0 / fk, r1 = a.l1 / fk, atla = 
```
YERİNE:
```
sg = A.harita && A.harita.sis && KK.Sis && KK.Sis.acik && c.y < A.harita.sis.tepe - 6 ? .5 : 1 /* sisin içinden uzaktaki kaya görünmez: ince ağ yarı yolda biter */, r0 = a.l0 / fk * sg, r1 = a.l1 / fk * sg, atla = 
```

### kaya anahtarı
BUL:
```
ma = at(KK.C.malzeme({ vs: VSK, fs: FSK, u: un }))
```
YERİNE:
```
ma = at(KK.C.malzeme({ tanim: A.harita.kiyi ? '#define KIYI' : '', vs: VSK, fs: FSK, u: un }))
```

### ıslak taşın parıltısı
BUL:
```
pu = mix(pu, .28, is0 * .85 * smoothstep(-.12, .02, P.y));
```
YERİNE:
```
pu = mix(pu, .28, is0 * .85 * smoothstep(-.12, .02, P.y));
#ifdef KIYI
  { vec3 nx = dFdx(N), ny = dFdy(N); float a = pu * pu; pu = sqrt(sqrt(min(a * a + min(.6 * (dot(nx, nx) + dot(ny, ny)), .20), 1.))); }
#endif
 
```

### ıslak taş
BUL:
```
float is0 = smoothstep(.8, .08, P.y + (gr - .5) * .6)
```
YERİNE:
```

#ifdef KIYI
  float su0 = 4.2;
#else
  float su0 = .8;
#endif
  float is0 = smoothstep(su0, .08 * su0, P.y + (gr - .5) * .75 * su0)
```

