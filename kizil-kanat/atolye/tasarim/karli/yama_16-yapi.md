# yama_16-yapi.md: js/16-yapi.js: karlı yapılar, sallanan ve düşen çan, birbirini düşüren yapılar (Ak Geçit)
Haritada `kar` yoksa hiçbir şey değişmez (uKar.x = 0: kar dalı atlanır, yapi_kar.kkv inmez). Örnek verisinin boyu aynı kalır (kayan kar iC.z'nin üst bitlerinde). Her parça dosyada tam bir kez geçer. Üreten: S/karli/yapi/yama16.py

### başlık: yeni işlevler
ESKİ:
```
   can: 1e9 olan yapı (iç kale) hasar almaz;
```
YENİ:
```
   KAR (haritada 'kar' varsa ya da .kar elle verilirse, yukle'den önce): veri/yapi_kar.kkv modellere eklenir; .karAyar(0-1) genel kar payı  .sars(x, y, z, r, guc 0-1) yakındaki yapıların karı kayar (kükreme ve patlama kendiliğinden yapar)
   ÇAN (can_kulesi): .canCal(genlik 0-1) kuledeki çan sallanır, her vuruşta 'canCaldi' { x, y, z, guc }; kule yıkılınca çan yardan aşağı çarpa çarpa düşer: 'canVurdu' { x, y, z, guc }   .canYeri(out) çanın yeri
   Yerleşimde dusur: ['kimlik', ...] bu yapı yıkılınca onlar da yıkılır (köprü ayağı -> kemerleri)
   can: 1e9 olan yapı (iç kale) hasar almaz;
```

### köşe aşaması: kar kürtünü ve çan
ESKİ:
```
const VORTAK = `in vec4 iA, iB, iC, iD, iE;
```
YENİ:
```
const VORTAK = `uniform vec4 uKar, uCan; /* uKar: x kar payı (0: harita karsız), yz rüzgârın gittiği yön, w - | uCan: x sallanan çan var, y çanın, z tokmağın açısı */
in vec4 iA, iB, iC, iD, iE;
```

### köşe aşaması: karın kayması
ESKİ:
```
bool gizli(int g){ return (int(iC.z + .5) >> g & 1) == 1; }
```
YENİ:
```
bool gizli(int g){ return (int(iC.z + .5) >> g & 1) == 1; }
/* kar kürtünü (katman 10) ve sarkıt (11): t = kalınlık, öbek no; k.y yokuş aşağı yönü, k.z eğim, k.w 0: yerdeki yığın, kaymaz. Sarsıntıda (iC.z'nin üst bitleri 0-255) öbek öbek yokuş aşağı kayar, yangının yanında erir. Dönen: kalan pay 0-1 */
float karla(inout vec3 l, vec4 k, vec2 t){ float s = float(int(iC.z + .5) >> 8) / 255., a = clamp((s - t.y * .7) / .3, 0., 1.) * step(1., k.w), e = max(iC.x * 1.7 - .1, 0.); vec3 w = vec3(l.x * iA.w, l.yz); w = vec3(w.x * iB.y - w.z * iB.x, w.y, w.x * iB.x + w.z * iB.y) + iA.xyz; if (iE.w > .1) e = max(e, 1.15 - smoothstep(iE.w * .6, iE.w * 1.5 + 1.2, distance(w, iE.xyz))); if (iD.y > .5) a = max(a, smoothstep(0., 16., iD.y - t.y * 9.) * step(1., k.w)); float p = uKar.x < .01 ? 0. : (1. - a * a) * (1. - clamp(e, 0., 1.)), y = k.y * .0246399424, g = k.z / 170., d = a * a * (.8 + 2.6 * g) * step(.12, g); l.xz += vec2(cos(y), sin(y)) * d; l.y -= d * g + t.x * (1. - p); return p; }
```

### yakın çizim: kar köşeleri
ESKİ:
```
const VKUR = kir => VDIS + VAR + `void main(){ int w = int(aP.w + .5), g = w >> 8; vec3 l = aP.xyz / 256., n = sekizAc((aN.xy - 128.) / 127.); if (gizli(g)
```
YENİ:
```
const VKUR = kir => VDIS + VAR + `void main(){ int w = int(aP.w + .5), g = w >> 8; vec3 l = aP.xyz / 256., n = sekizAc((aN.xy - 128.) / 127.); vec4 an = aN; if (aK.x > 9.5) an.w = 127. * karla(l, aK, aT / 4096.); if (gizli(g) || aK.x > 9.5 && an.w < 2.
```

### yakın çizim: sallanan çan
ESKİ:
```
float a = uZaman.x * .55 + iB.z * 6.28, s = sin(a), c = cos(a);
```
YENİ:
```
float a = uCan.x > .5 ? (aK.w > 250.5 && aK.w < 251.5 ? uCan.z : uCan.y) : uZaman.x * .55 + iB.z * 6.28, s = sin(a), c = cos(a);
```

### yakın çizim: kar payı parçaya geçer
ESKİ:
```
${BEZ} doldur(P, n, aN, aK, aT / 4096.); gl_Position = uGP * vec4(P, 1.); }`;
```
YENİ:
```
${BEZ} doldur(P, n, an, aK, aT / 4096.); vKat.z += float(int(iC.z + .5) >> 8) / 1020.; /* kesir: kayan karın payı 0-.25 */ gl_Position = uGP * vec4(P, 1.); }`;
```

### gölge: kar da gölge atar
ESKİ:
```
VDEP = kir => VDIS + `void main(){ int w = int(aP.w + .5); vec3 l = aP.xyz / 256., n = vec3(0.); if (gizli(w >> 8)
```
YENİ:
```
VDEP = kir => VDIS + `void main(){ int w = int(aP.w + .5); vec3 l = aP.xyz / 256., n = vec3(0.); float kp = 1.; if (aK.x > 9.5) kp = karla(l, aK, aT / 4096.); if (kp < .02 || gizli(w >> 8)
```

### parça aşaması: kar işlevleri
ESKİ:
```
uniform highp sampler2DArray uYap; uniform sampler2D uYapS;
void main(){ float ic = 0.;
```
YENİ:
```
uniform highp sampler2DArray uYap; uniform sampler2D uYapS; uniform vec4 uKar;
/* pırıltı: js/13k-kar.js ile aynı (hücreler dünyaya çakılı, boyları ekranda 1.5-3 piksel kalan basamaktan) */
float yKristal(vec2 p, float s, vec3 N, vec3 H, float t){ vec2 q = p / s, i = floor(q), r = q - i - .5; vec2 h = hash22(i + t), g = hash22(i * 1.7 + t + 31.) - .5; vec3 n = normalize(N + vec3(h.x - .5, 0., h.y - .5) * 1.05); r -= g * .5; return smoothstep(.99885, .99985, dot(n, H)) * (1. - smoothstep(.05, .22, dot(r, r))); }
float yPirilti(vec2 p, float px, vec3 N, vec3 H){ float o = log2(max(px, .003) * 170.), f = floor(o), s = .01 * exp2(f); return mix(yKristal(p, s, N, H, f * 17.), yKristal(p, s * 2., N, H, f * 17. + 17.), o - f); }
void main(){ float ic = 0.;
```

### parça aşaması: karın örtüsü ve rengi
ESKİ:
```
  vec3 c; Yuzey y = yuzey(vP, n, al, pr); y.ao = vC.x; if (bez > .5) { y.gecir = .55; y.gecRenk = al * 1.5; } float g = gunes(vP, N); c = isikla(y, g);
```
YENİ:
```
  /* kar: yukarı bakan her yüz, derzlerdeki ince çizgiler, rüzgârın sıvadığı duvar yamaları; kürtünler (katman 10) ve buz sarkıtları (11) ayrı köşelerdir. Yangının yanında erir, altından ıslak taş çıkar */
  float kr = 0., bz = 0., ince = 0.;
  if (uKar.x > .01) {
    if (kt > 10.5) { bz = 1.; al = vec3(.30, .43, .49); pr = .13; is = 0.; ince = 1.; }
    else {
      vec4 kd = texture(uYapS, duv > .55 ? vec2((an.x > an.z ? vP.z : vP.x) * .115 + vKat.y, vP.y * .36) : vP.xz * .21 + vP.y * .083); float er = clamp(max(yak * 2.6, yk.r * bas * 1.5) - (km.b - .4) * .5, 0., 1.);
      if (kt > 9.5) { kr = 1.; ince = exp(-max(vUv.x, 0.) * 4.2); is *= .5; }
#ifndef IC
      else if (cm < .5 && bez < .5) { float gr = km.r * .6 + kd.g * .4 - .5, uzk = smoothstep(260., 430., L), ust = smoothstep(.62 - uzk * .20, .86 - uzk * .16, N.y * .66 + n.y * .44 + gr * .46 + (uKar.x - .85) * .3), derz = smoothstep(.12, .42, n.y - N.y) * duv * smoothstep(.36, .60, km.b * .7 + kd.r * .3) * .85, sav = smoothstep(.30, .90, -dot(N.xz, uKar.yz)) * smoothstep(.50, .78, km.a * .42 + kd.b * .58 + (n.y - N.y) * .6 - (t.r - .4) * .35) * .8; kr = max(ust, max(derz, sav)) * smoothstep(.16, .46, vC.x) * (1. - 2.4 * fract(vKat.z)) * (1. - er) * step(.001, abs(vYan - .98824)); /* yan 252: kar tutmaz */ float isl = smoothstep(.02, .30, er) * (1. - smoothstep(.45, .95, er)); al *= 1. - .45 * isl; pr = mix(pr, .30, isl); }
#endif
      if (kr > .01) { float dk = kd.g * .55 + km.g * .45; al = mix(al, vec3(.84, .86, .89) * (.90 + .16 * dk), kr); al *= 1. - is * .55 * kr; pr = mix(pr, .80, kr); is *= 1. - .7 * kr; n = normalize(mix(n, normalize(N + vec3(kd.b - .5, 0., kd.a - .5) * .34 * (1. - smoothstep(60., 420., L))), kr * .85)); } } }
  vec3 c; Yuzey y = yuzey(vP, n, al, pr); y.ao = vC.x; if (bez > .5) { y.gecir = .55; y.gecRenk = al * 1.5; } if (kr + bz > .01) { y.gecir = bz * .8 + kr * (.10 + .55 * ince); y.gecRenk = mix(vec3(.40, .62, .84), vec3(.36, .60, .70), bz); } float g = gunes(vP, N); c = isikla(y, g);
  if (kr > .01) { c += al * kr * ortam(n) * y.ao * vec3(-.10, -.015, .11) * (1. - g);
#ifndef IC
    if (kr > .4 && g > .05 && L < 150.) { vec3 V = normalize(uGoz - vP), H = normalize(V + uGunYon); c += uGunRenk * yPirilti(vP.xz + vP.y * .7, L * uEkran.z, normalize(mix(N, n, .5)), H) * (1. - smoothstep(60., 150., L)) * kr * g * 8.; }
#endif
  }
```

### yüzey sabitleri: kar ve buz satırları
ESKİ:
```
const kt = Y.sabitler = new T.DataTexture(f, 4, 16,
```
YENİ:
```
f.set([0, 0, 0, .8, 0, 0, 0, 0, 0, 0, 0, 0, 6, 0, 0, 0], 160); f.set([0, 0, 0, .15, 0, 0, 0, 0, 0, 0, 0, 0, 6, 0, 0, 0], 176); /* 10 kar, 11 buz: dokusuz */ const kt = Y.sabitler = new T.DataTexture(f, 4, 16,
```

### taban kiri: karlı haritada yosun yok
ESKİ:
```
al *= mix(vec3(1.), vec3(.60, .63, .52), tb);
```
YENİ:
```
al *= mix(vec3(1.), uKar.x > .01 ? vec3(.70, .69, .70) : vec3(.60, .63, .52), tb);
```

### uniformlar
ESKİ:
```
uYapZ: u(zt), uYapI: u(null) }
```
YENİ:
```
uYapZ: u(zt), uYapI: u(null), uKar: u(new T.Vector4(0, .8, .6, 0)), uCan: u(new T.Vector4(0, 0, 0, 0)) }
```

### yükleme: kar kürtünleri
ESKİ:
```
  const kadLar = K => {
```
YENİ:
```
  // karlı harita: veri/yapi_kar.kkv'deki kürtünler ve sarkıtlar aynı köşe dizilerine eklenir: ek çizim çağrısı yok, parçaya bağlı oldukları için yıkımda onunla giderler
  let karSoz = null; const karEkle = (t, D) => { const d = t.d; if (t.karli) return; t.karli = true; t.karVar = false; for (let l = 0; l < 2; l++) { const P = D[t.ad + '_p' + l]; if (!P) continue; t.karVar = true; const nv = d['p' + l].length / 4; for (const q of 'pntk') { const A = d[q + l], B = D[t.ad + '_' + q + l], C = new A.constructor(A.length + B.length); C.set(A); C.set(B, A.length); d[q + l] = C; } const A = d['i' + l], B = D[t.ad + '_i' + l], C = new (nv + P.length / 4 > 65535 ? Uint32Array : Uint16Array)(A.length + B.length); C.set(A); for (let i = 0, o = A.length; i < B.length; i++) C[o + i] = B[i] + nv; d['i' + l] = C; t.b.lod[l][1] += B.length / 3; } };
  Y.karAyar = k => { Y.uni.uKar.value.x = k; const r = (KK.Arazi.harita || {}).ruzgar; if (r) { Y.uni.uKar.value.y = r[0]; Y.uni.uKar.value.z = r[1]; } };
  const kadLar = K => {
```

### yükleme: kar dosyası
ESKİ:
```
    const s = new Set(); for (const a of turler || [])
```
YENİ:
```
    const kar = Y.kar !== undefined ? Y.kar : (KK.Arazi.harita || {}).kar ? .85 : 0; Y.karAyar(kar); if (kar > 0 && !karSoz) karSoz = KK.Y.kkv('yapi_kar').catch(e => { KK.HATA('yapi_kar yok', e); return {}; }); const KRD = kar > 0 ? await karSoz : null;
    const s = new Set(); for (const a of turler || [])
```

### yükleme: türe kar
ESKİ:
```
      if (b.iz) { t.esik = new Int16Array(b.parca);
```
YENİ:
```
      if (KRD) karEkle(t, KRD); if (b.sallan) { const v = Y.uni.uCan.value; v.x = 1; CN.t = t; }
      if (b.iz) { t.esik = new Int16Array(b.parca);
```

### örnek verisi: kayan kar
ESKİ:
```
a[i + 10] = e.gizle; a[i + 11]
```
YENİ:
```
a[i + 10] = e.gizle + 256 * e.karK; a[i + 11]
```

### yapının kar durumu
ESKİ:
```
dumanT: 0, v: 0, tutus: 0 };
```
YENİ:
```
dumanT: 0, v: 0, tutus: 0, kar: 0, karH: 0, karK: 0, dusur: null, canI: 0 };
```

### yerleşim: birbirini düşüren yapılar
ESKİ:
```
o.id = Y.koy(o.tur, o.x, o.y, o.z, o.yon, o); if (!q.sessiz && Lt.yapilar) Lt.yapilar.push(o); }
```
YENİ:
```
o.id = Y.koy(o.tur, o.x, o.y, o.z, o.yon, o); if (q.kimlik && L[o.id]) L[o.id].kimlik = q.kimlik; if (q.dusur && L[o.id]) L[o.id].dusur = q.dusur; if (!q.sessiz && Lt.yapilar) Lt.yapilar.push(o); }
```

### hasar karı silkeler
ESKİ:
```
    e.sur++; if (e.olumsuz) { if (k >= 99999
```
YENİ:
```
    if (Y.uni.uKar.value.x > .01) e.karH = Math.min(1, e.karH + (at ? .02 : .22 + k / Math.min(e.azami, 500) * .8)); e.sur++; if (e.olumsuz) { if (k >= 99999
```

### yıkılınca kar tozu ve düşecekler
ESKİ:
```
e.durum = 2; e.kare = 0; e.olay = 0; e.v = v; e.sur++; e.t0 = 0;
```
YENİ:
```
e.durum = 2; e.kare = 0; e.olay = 0; e.v = v; e.sur++; e.t0 = 0; e.canI = 0; if (e.dusur) for (const q of L) if (q.kimlik && e.dusur.includes(q.kimlik)) DS.push(q, .35 + DS.length * .15); if (Y.uni.uKar.value.x > .01) { e.karH = 1; const h = b.boy_kar || Math.min(b.y1, 24); for (let i = 0; i < 3; i++) KK.Efekt.toz(e.x + (i - 1) * b.r * .5 * e.c, e.y + h * (.45 + i * .2), e.z + (i - 1) * b.r * .5 * e.s, M.clamp(b.r * .55, 2, 8), 'kar'); }
```

### sarsıntı, çan ve düşecekler
ESKİ:
```
  let tur1 = 0; const adim = Y.adim = (dt, w) => {
    if (!Y.hazir) return; taneAdim(w); ocAdim();
```
YENİ:
```
  // yakındaki sarsıntı (kükreme, patlama, çığ): karı kaydırır
  Y.sars = (x, y, z, r, guc) => { if (Y.uni.uKar.value.x < .01) return; for (let i = 0; i < L.length; i++) { const e = L[i], d = hyp(e.x - x, e.y + e.t.yo - y, e.z - z) - e.t.b.r; if (d > r || e.durum > 1 || !e.t.karVar) continue; const h = Math.min(1, guc * (1 - Math.max(d, 0) / r) * 1.3); if (h > e.karH + .04) { e.karH = h; etkile(e); } } };
  KK.on('kukredi', q => Y.sars(q.x, q.y, q.z, (q.r || 60) * 1.1, .8)); KK.on('patladi', q => Y.sars(q.x, q.y, q.z, (q.r || 8) * 3.2, .7));
  // çan: sarkaç; genlik 0-1 istenen sallanma. Çan ve tokmak ayrı salınır, uçta vuruş
  const CN = { t: null, a: 0, v: 0, b: 0, bv: 0, g: 0, son: 0 }, CV = { x: 0, y: 0, z: 0, guc: 1 }, DS = [], KT = { n: 2 }; /* bir adımda en çok iki kar tozu */ Y.canCal = g => { CN.g = M.clamp(+g || 0, 0, 1); if (CN.g > 0 && Math.abs(CN.v) < .05) CN.v = .12; };
  Y.canYeri = o => { const e = CN.t && CN.t.ornek[0]; if (!e) return false; const p = dunya(e, e.t.b.zil); o.x = p.x; o.y = p.y; o.z = p.z; return e.durum < 2; };
  const canAdim = w => { const e = CN.t && CN.t.ornek[0]; if (!e || e.durum > 1 || !(w > 0)) return; const W2 = 4.6, h = .5 * CN.v * CN.v + W2 * (1 - cos(CN.a)), hd = W2 * (1 - cos(CN.g * .95)), a0 = CN.v; CN.v += (-W2 * sin(CN.a) + CN.v * M.clamp((hd - h) * .9, -.22, .55)) * w; CN.a += CN.v * w; if (CN.g > 0 && h < .004) CN.v += (CN.a >= 0 ? .1 : -.1) * w; CN.bv += (-11 * sin(CN.b) - (CN.v - a0) / w * .5 - CN.bv * .25) * w; CN.b += CN.bv * w; const f = CN.b - CN.a; if (Math.abs(f) > .46) { CN.b = CN.a + Math.sign(f) * .46; const s = Math.abs(CN.bv - CN.v); if (s > .5 && CN.son <= 0) { CN.son = .55; Y.canYeri(CV); CV.guc = M.clamp(s * .55, .3, 1); cal('can', CV.x, CV.y, CV.z, .8 + CV.guc * .7, .82); KK.yay('canCaldi', CV); } CN.bv = CN.v; } if (CN.son > 0) CN.son -= w; const u = Y.uni.uCan.value; u.y = CN.a; u.z = CN.b; };
  let tur1 = 0; const adim = Y.adim = (dt, w) => {
    if (!Y.hazir) return; KT.n = 2; taneAdim(w); ocAdim(); canAdim(w); for (let i = DS.length - 2; i >= 0; i -= 2) if ((DS[i + 1] -= w) <= 0) { const q = DS[i]; DS.splice(i, 2); if (q.durum < 2 && L[q.id] === q) Y.yik(q.id, 0, 0, 'top'); }
```

### adım: kar kayar
ESKİ:
```
    for (let i = etkin.length - 1; i >= 0; i--) { const e = etkin[i], b = e.t.b; let is = false;
```
YENİ:
```
    for (let i = etkin.length - 1; i >= 0; i--) { const e = etkin[i], b = e.t.b; let is = false;
      if (e.kar < e.karH) { is = true; const k0 = e.kar; e.kar = Math.min(e.karH, e.kar + w * .9); const k = Math.round(e.kar * 255); if (k !== e.karK) { e.karK = k; e.sur++; } if (e.t.karVar && e.durum < 2 && KT.n > 0 && Math.floor(k0 * 14) !== Math.floor(e.kar * 14)) { KT.n--; const q = (e.kar * 7.77 + e.toh) % 1 * 6.283, s = b.r * .78, h = Math.min(b.y1 * .72, 22); KK.Efekt.toz(e.x + cos(q) * s, e.y + h, e.z + sin(q) * s, M.clamp(b.r * .26, 1.2, 3.6), 'kar'); } if (e.kar >= e.karH && e.durum < 2) KK.C.golgeKirli = true; }
```

### düşen çan çalar
ESKİ:
```
      if (e.durum === 2) { is = true; const iz = e.iz, k0 = e.kare;
```
YENİ:
```
      if (e.durum > 1 && b.canVur) { const V = b.canVur[e.v]; while (V && e.canI < V.length && V[e.canI][0] <= e.kare) { const q = V[e.canI++], p = dunya(e, q3([0, q[2], q[3], q[4]])); CV.x = p.x; CV.y = p.y; CV.z = p.z; CV.guc = q[1]; cal('can', p.x, p.y, p.z, .6 + q[1] * 1.1, .95 - q[1] * .2); KK.yay('canVurdu', CV); } }
      if (e.durum === 2) { is = true; const iz = e.iz, k0 = e.kare;
```

### temizlik
ESKİ:
```
  Y.temizle = () => { for (const e of L) sondur(e);
```
YENİ:
```
  Y.temizle = () => { for (const e of L) sondur(e); DS.length = 0; CN.a = CN.v = CN.b = CN.bv = CN.g = 0;
```

### çizim: küçük yapıların ince modeli daha yakında başlar (bilgi.yk)
ESKİ:
```
d < A.yakin ? c.y : d < A.orta ? c.o : c.u, e); }
```
YENİ:
```
d < A.yakin * (t.b.yk || 1) ? c.y : d < A.orta ? c.o : c.u, e); }
```

### çizim: küçük yapıların enkazı da daha yakında inceltilir
ESKİ:
```
e.durum === 1 && d < A.kirik); if (t.b.uzak
```
YENİ:
```
e.durum === 1 && d < A.kirik * (t.b.yk || 1)); if (t.b.uzak
```

### çizim: enkaz sınırları
ESKİ:
```
if (kir) { if (d < A.kirik) { ekle(d < A.enkaz ? c.ky : c.ku, e);
```
YENİ:
```
if (kir) { if (d < A.kirik * (t.b.yk || 1)) { ekle(d < A.enkaz * (t.b.yk || 1) ? c.ky : c.ku, e);
```
