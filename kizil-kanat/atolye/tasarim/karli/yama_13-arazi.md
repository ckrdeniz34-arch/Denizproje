# js/13-arazi.js: karlı harita (`kar: 1` olan harita json'u). Başka haritalarda hiçbir satır değişmez: koşul yanlışsa eski metinler kullanılır.
Yeni dosya js/13k-kar.js (KK.Kar) index.html ve dene.html'de 13-arazi.js'nin hemen ardına girer (yama_index.md, yama_dene.md).
### zemin gölgelendiricisi: karlı haritada KK.Kar.zemin
ESKİ:
```
const kiyi = h.kiyi ? '#define KIYI\n' : '', sade = kiyi + (KK.Kalite.duzey === 0 ? '#define SADE\n' : ''), gecM = y => at(KK.C.malzeme({ tanim: sade + '#define GECIS', vs: VS, fs: FS,
```
YENİ:
```
const kiyi = h.kiyi ? '#define KIYI\n' : '', FZ = h.kar ? KK.Kar.zemin(ZEMIN) : FS, sade = kiyi + (KK.Kalite.duzey === 0 ? '#define SADE\n' : ''), gecM = y => at(KK.C.malzeme({ tanim: sade + '#define GECIS', vs: VS, fs: FZ,
```

### ana malzeme
ESKİ:
```
mal = { un, ana: at(KK.C.malzeme({ tanim: sade, vs: VS, fs: FS, u: un, ayar: ay }))
```
YENİ:
```
mal = { un, ana: at(KK.C.malzeme({ tanim: sade, vs: VS, fs: FZ, u: un, ayar: ay }))
```

### ucuz malzeme (ayna)
ESKİ:
```
'#define UCUZ', vs: VS, fs: FS, u: un, ayar: ay })), golge:
```
YENİ:
```
'#define UCUZ', vs: VS, fs: FZ, u: un, ayar: ay })), golge:
```

### savrulan kar bayrakları
ESKİ:
```
selaleKur(h.selale); uzakKur(h.uzak);
```
YENİ:
```
selaleKur(h.selale); uzakKur(h.uzak); if (h.kar) KK.Kar.kur(h, at);
```

### uzak halka
ESKİ:
```
hm = tn => at(KK.C.malzeme({ tanim: tn, vs: VSU, fs: FSU, u: ux,
```
YENİ:
```
FH = A.harita.kar ? KK.Kar.halka(ZEMIN) : FSU, hm = tn => at(KK.C.malzeme({ tanim: tn, vs: VSU, fs: FH, u: ux,
```

### serbest taşlar
ESKİ:
```
ma = at(KK.C.malzeme({ tanim: A.harita.kiyi ? '#define KIYI' : '', vs: VSK, fs: FSK, u: un })), mu = at(KK.C.malzeme({ tanim: '#define UCUZ', vs: VSK, fs: FSK, u: un }))
```
YENİ:
```
FT = A.harita.kar ? KK.Kar.tas(DON_GL) : FSK, ma = at(KK.C.malzeme({ tanim: A.harita.kiyi ? '#define KIYI' : '', vs: VSK, fs: FT, u: un })), mu = at(KK.C.malzeme({ tanim: '#define UCUZ', vs: VSK, fs: FT, u: un }))
```
