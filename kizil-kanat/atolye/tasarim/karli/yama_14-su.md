# js/14-su.js: donmuş göl. `karli` hali `buz: 1` alır; dalga hesabı yapılmaz, yüzey tek düz kare yama başına bir dörtgendir, malzemesi KK.Kar.gol (js/13k-kar.js). Ayna, izler ve ızgara seçimi olduğu gibi kullanılır. Öteki hallerde hiçbir şey değişmez.
### hal
ESKİ:
```
    karli: { yon: 160,
```
YENİ:
```
    karli: { buz: 1, f0: .02, yon: 160,
```

### ızgara boyu (buzda yama başına bir dörtgen)
ESKİ:
```
const izgara = () => { const p = [], ix = [];
```
YENİ:
```
const izgara = YN => { const p = [], ix = [];
```

### ızgara çağrısı
ESKİ:
```
yama = izgara();
```
YENİ:
```
yama = izgara(H.buz ? 1 : YN);
```

### buz dokusu
ESKİ:
```
S._lav = S._lav || d; } if (bu !== no) return;
```
YENİ:
```
S._lav = S._lav || d; } if ((S.HAL[o.hal] || o).buz && !S._buz) { const d = await KK.Y.doku('su_buz', { tekrar: true, aniso: 8 }); S._buz = S._buz || d; } if (bu !== no) return;
```

### dalga geçişi buzda yok
ESKİ:
```
dalgaM.uniforms.uT.value = (t % T0) * TAU / T0; C.ekran(dalgaM, dalgaH); if (dalga2) C.ekran(dalga2.m, dalga2.h);
```
YENİ:
```
if (!H.buz) { dalgaM.uniforms.uT.value = (t % T0) * TAU / T0; C.ekran(dalgaM, dalgaH); if (dalga2) C.ekran(dalga2.m, dalga2.h); }
```

### buzun malzemesi
ESKİ:
```
m = H.lav ? C.malzeme({
```
YENİ:
```
m = H.buz ? C.malzeme({ tanim: S.AYAR.indexOf(A) === 0 ? '#define DUSUK' : '', vs: KK.Kar.golVS, fs: KK.Kar.gol(EB, IB), u: { uBuz: u(S._buz), uAyna: u(null), uAynaD: u(null), uEtk: u(null), uUzk: u(null), uEtM: u(V4()), uAGP: u(new T.Matrix4()), uAyK: u(V4()), uAy: u(V4(1, H.pay || .12, 1, H.f0 || .02)), uHare: u(S._hare || (S._hare = hareYap())), uHk: u(V4()), uYag: u(V4()), uKirik: KK.Kar.kirik } }) : H.lav ? C.malzeme({
```

### buzda iz: dalga yayılmaz, beyaz çizik kalır
ESKİ:
```
  float ke = smoothstep(${EB / 2}., ${EB / 2 - 7}., max(abs(l.x), abs(l.y))); m.xy *= mix(.86, 1., ke);
```
YENİ:
```
#ifdef BUZ
  m.xy = vec2(0.); m.w = 0.;
#endif
  float ke = smoothstep(${EB / 2}., ${EB / 2 - 7}., max(abs(l.x), abs(l.y))); m.xy *= mix(.86, 1., ke);
```

### buzda izin ömrü
ESKİ:
```
m.z = max(m.z + .03 * L.z, 0.) * mix(.9925, .984, smoothstep(.1, .8, m.z)); m.w
```
YENİ:
```

#ifdef BUZ
  m.z = max(m.z, 0.) * .9988;
#else
  m.z = max(m.z + .03 * L.z, 0.) * mix(.9925, .984, smoothstep(.1, .8, m.z));
#endif
  m.w
```

### iz malzemesinin anahtarı
ESKİ:
```
etkM = gecis(etkFS(n), un(kay));
```
YENİ:
```
etkM = gecis((H.buz ? '#define BUZ\n' : '') + etkFS(n), un(kay));
```

### buz düzdür
ESKİ:
```
S.yuk = (x, z) => { if (!S.acik) return 0;
```
YENİ:
```
S.yuk = (x, z) => { if (!S.acik || H.buz) return 0;
```

### buza ağır bir şey düşünce kırılır
ESKİ:
```
S.halka = (x, z, guc) => { if (!S.acik || !(guc > 0)) return; guc = Math.min(guc, 3);
```
YENİ:
```
S.halka = (x, z, guc) => { if (!S.acik || !(guc > 0)) return; guc = Math.min(guc, 3); if (H.buz) { if (KK.Arazi.yuk(x, z) > -.8) return; if (guc >= .8) KK.Kar.kir(x, z, guc); }
```
