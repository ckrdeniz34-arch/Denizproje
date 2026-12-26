# js/15-bitki.js: karlı dağ ormanı. Kar yalnız üste bakan dallarda ve öbek öbek (yön + iki boy gürültü), altı koyu kalır; ejderhanın kanat rüzgârı ve ateş karı düşürür; çayır otu karlı haritada dikilmez (ot: 0). kar: 0 olan haritalarda sonuç aynıdır.
### karlının bitki örtüsü: koyu göknar ve ladin, çalı ve ot yok
ESKİ:
```
    karli: { altin: .15, yaprakli: 0, olu: 1.4, cam: .3, goknar: 1.6, ladin: 1.1, duglas: .3, sik: 46, boy: .85, kar: .85, ton: [.80, .92, 1.0], cali: .3, kamis: 0 },
```
YENİ:
```
    karli: { altin: 0, yaprakli: 0, olu: .55, cam: .12, goknar: 1.9, ladin: 1.3, duglas: .15, sik: 27, boy: .95, kar: 1, ton: [.62, .74, .78], cali: .10, kamis: 0, ot: 0 },
```

### dallardaki kar
ESKİ:
```
void iklim(inout vec3 c, inout float gc, vec3 N, float n, bool kart){ if (kart) c *= uIklim.rgb; if (uIklim.w > 0.) { float k = smoothstep(.10, .55, N.y + (n - .5) * .9) * uIklim.w; c = mix(c, vec3(.74, .80, .88), k); gc *= 1. - k * .75; } }
```
YENİ:
```
void iklim(inout vec3 c, inout float gc, vec3 N, float n, bool kart, vec3 P, float yanik){ if (kart) c *= uIklim.rgb; if (uIklim.w > 0.) { vec3 kd = P - uKanat.xyz; float iri = gurultu(P.xz * .37 + P.y * .23), k = smoothstep(.45, .78, N.y * .9 + (n - .5) * .95 + (iri - .5) * .75) * uIklim.w * (1. - smoothstep(.02, .20, yanik)) * (1. - .85 * uKanat.w * exp(-dot(kd, kd) * .0022)); c = mix(c, vec3(.78, .82, .87), k); gc *= 1. - k * .75; } }
```

### kanat rüzgârı parça aşamasında da gerekir
ESKİ:
```
  const TITRE = `uniform vec4 uTon, uIklim;
```
YENİ:
```
  const TITRE = `uniform vec4 uTon, uIklim, uKanat;
```

### yakın ağaç
ESKİ:
```
iklim(c, gc, N, n, kart); oRenk
```
YENİ:
```
iklim(c, gc, N, n, kart, vP, vAg.z); oRenk
```

### uzak kart
ESKİ:
```
iklim(c, gc, N, n, yap); oRenk
```
YENİ:
```
iklim(c, gc, N, n, yap, P, vAg.z); oRenk
```

### karlı haritada ot yok
ESKİ:
```
const R = A.ot * Math.min(1.25, fk), R2 = A.ot2 * Math.min(1.25, fk);
```
YENİ:
```
const ok = B.H && B.H.ot !== undefined ? B.H.ot : 1, R = A.ot * ok * Math.min(1.25, fk), R2 = A.ot2 * ok * Math.min(1.25, fk);
```

### devrik kütüğün üstünde kar
ESKİ:
```
c = mix(c, vec3(.085, .108, .030) * (.55 + .8 * b2), yo * .85);
```
YENİ:
```
c = mix(c, vec3(.085, .108, .030) * (.55 + .8 * b2), yo * .85 * (1. - uIklim.w)); c = mix(c, vec3(.82, .85, .88), smoothstep(.05, .45, N.y + (b0 - .5) * .7) * uIklim.w);
```

### kütüğün iklim değişkeni
ESKİ:
```
  const KFS = `in vec3 vP, vN, vL; in vec4 vK;
```
YENİ:
```
  const KFS = `uniform vec4 uIklim; in vec3 vP, vN, vL; in vec4 vK;
```

### kütük malzemesi
ESKİ:
```
fs: KFS, u: { uKamB, uKtU: ktU }, ayar: iki })
```
YENİ:
```
fs: KFS, u: { uKamB, uKtU: ktU, uIklim }, ayar: iki })
```
