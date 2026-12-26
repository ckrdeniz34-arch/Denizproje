/* Bütün gölgelendiricilerin ortak dili (GLSL ES 3.00).
   KK.GL.bas    iki aşamada da: kamera, zaman, arazi bilgisi, gürültü
   KK.GL.isik   yalnız parça aşamasında: ışık, gölge, sis (C.malzeme kendisi ekler; isik: false ise eklenmez)
   KK.GL.isikV  ışık işlevleri köşe aşamasında kullanılmak istenirse (vs başına ekle)
   KK.GL.derin  'hacim' sahnesinde (ve ana sahnenin renderOrder >= 75 keskinlerinde): sahnenin derinliği. fs'nin başına ekle: float sahneUzak(vec2 px) metre; float yumusak(float kalin) 0-1
   KK.GL.hizV / KK.GL.hizF  'hiz' sahnesi: gövdenin ekrandaki hızı. En kolayı KK.C.hizMalzeme({ vs, u, tanim, ayar }), bkz. 10-cizer.js
   KK.GL.kalkan pow, sqrt, normalize, smoothstep, acos, asin'in iPhone'da NaN üretmeyen halleri (bas'ın içinde kendiliğinden gelir)
   Kural: renkler doğrusal ışıktır, ekrana çevirme en sonda (ton eğrisi) yapılır. Uzunluklar metre. Tek satırlık kodda // yorum yazma. */
(function (KK) {
  'use strict';
  const GL = KK.GL = {};
  /* iPhone kalkanı: eksi tabanlı pow, sıfır vektörün normalize'ı, eksi sayının kökü Metal'de NaN verir; tek NaN piksel zamansal yumuşatmayla ve parlamayla yayılıp kara leke olur (yuvarlama yüzünden 1. - dot(N, V) bile eksiye düşer). Ters kenarlı smoothstep standartta tanımsızdır: formülüyle yazılır.
     Bütün modüllerin kodu bu işlevleri kalkanlı kullanır (abs ve max ekran kartında bedavadır). Kendi başlığını yazan bir gölgelendirici başına KK.GL.kalkan eklesin */
  GL.kalkan = `#ifndef KALKAN
#define KALKAN
float kPow(float a, float b){ return pow(abs(a), b); } vec2 kPow(vec2 a, vec2 b){ return pow(abs(a), b); } vec3 kPow(vec3 a, vec3 b){ return pow(abs(a), b); } vec4 kPow(vec4 a, vec4 b){ return pow(abs(a), b); }
float kKok(float a){ return sqrt(max(a, 0.)); } vec2 kKok(vec2 a){ return sqrt(max(a, 0.)); } vec3 kKok(vec3 a){ return sqrt(max(a, 0.)); } vec4 kKok(vec4 a){ return sqrt(max(a, 0.)); }
vec2 kYon(vec2 v){ return v * inversesqrt(max(dot(v, v), 1e-30)); } vec3 kYon(vec3 v){ return v * inversesqrt(max(dot(v, v), 1e-30)); } vec4 kYon(vec4 v){ return v * inversesqrt(max(dot(v, v), 1e-30)); }
float kGec(float a, float b, float x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); } vec2 kGec(float a, float b, vec2 x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); } vec2 kGec(vec2 a, vec2 b, vec2 x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); } vec3 kGec(float a, float b, vec3 x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); } vec3 kGec(vec3 a, vec3 b, vec3 x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); } vec4 kGec(float a, float b, vec4 x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); } vec4 kGec(vec4 a, vec4 b, vec4 x){ x = clamp((x - a) / (b - a), 0., 1.); return x * x * (3. - 2. * x); }
float kAcos(float a){ return acos(clamp(a, -1., 1.)); } float kAsin(float a){ return asin(clamp(a, -1., 1.)); }
#define acos kAcos
#define asin kAsin
#define pow kPow
#define sqrt kKok
#define normalize kYon
#define smoothstep kGec
#endif
`;
  GL.bas = `precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow;
${GL.kalkan}uniform mat4 uGP, uGPd, uGPe, uG; uniform vec3 uGoz; uniform vec4 uZaman, uRuzgar, uHarita, uEkran; uniform sampler2D uArz;
#define PI 3.14159265359
#define TAU 6.28318530718
float doy(float x){ return clamp(x, 0., 1.); }
vec2 haritaUv(vec2 xz){ return xz * uHarita.y + .5; }
/* arazi bilgisi: x yer yüksekliği, y güneşin kesildiği yükseklik (altı gölge), z göğe açıklık 0-1, w gölge kenarının yumuşaklığı (metre) */
vec4 arz(vec2 xz){ return textureLod(uArz, haritaUv(xz), 0.); }
float hash12(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
vec2 hash22(vec2 p){ vec3 q = fract(vec3(p.xyx) * vec3(.1031, .1030, .0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float gurultu(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash12(i), hash12(i + vec2(1, 0)), f.x), mix(hash12(i + vec2(0, 1)), hash12(i + vec2(1, 1)), f.x), f.y); }
vec3 sekizAc(vec2 e){ vec3 n = vec3(e, 1. - abs(e.x) - abs(e.y)); float t = max(-n.z, 0.); n.x += n.x >= 0. ? -t : t; n.y += n.y >= 0. ? -t : t; return normalize(n); }
/* uEkran: x y çizilen hedefin boyu (piksel), z bir metre uzaktaki pikselin boyu (metre), w doku netliği payı (mip kaydırması) */
float pikselBoy(vec3 P){ return distance(P, uGoz) * uEkran.z; }
/* ip, direk, mızrak gibi ince şeyler bir pikselden ince olunca kesik kesik görünür: yarıçapı en az .6 piksel yap (x), kalanını saydamlığa ya da renge pay olarak geçir (y, 0-1) */
vec2 inceYap(float r, vec3 P){ float p = pikselBoy(P) * .6; return vec2(max(r, p), min(1., r / p)); }
`;
  // Havanın ortak hesabı: dünya malzemeleri (sis) ile huzme ve birleştirme geçişleri aynı sayıyı bulsun diye tek yerde
  GL.hava = `uniform vec3 uGunYon, uGunRenk; uniform sampler2D uYansK; uniform vec4 uSis, uSis2;
/* göğün bulanık küresi: lod 0 net .. 6 tam mat */
vec3 gokKure(vec3 d, float lod){ return textureLod(uYansK, vec2(atan(d.x, -d.z) / TAU + .5, asin(clamp(d.y, -1., 1.)) / PI + .5), lod).rgb; }
/* göz ile d yönünde L metre arasındaki havanın kalınlığı (optik derinlik) */
float sisKalin(vec3 d, float L){ float h0 = clamp((uGoz.y - uSis.z) * uSis.y, -3., 30.), dh = d.y * L * uSis.y; return min(uSis.x * L * exp(-h0) * (abs(dh) > .001 ? (1. - exp(-dh)) / dh : 1. - dh * .5), uSis.w); }
#define SIS_RENK vec3(.82, 1., 1.22)
/* havanın d yönünden gözümüze saçtığı güneş ışığı (sis tam kalınken) */
vec3 gunesSac(vec3 d){ float mu = dot(d, uGunYon), g = uSis2.y; return uGunRenk * ((1. - g * g) / (12.566 * pow(max(1. + g * g - 2. * g * mu, 1e-3), 1.5)) * uSis2.x); }
vec3 sisRenk(vec3 d){ return gokKure(normalize(vec3(d.x, max(d.y, 0.) * .6 + .045, d.z)), 3.2) * uSis2.z; }
`;
  GL.isik = GL.hava + `uniform vec3 uSH[9]; uniform sampler2D uYanik; uniform sampler2DShadow uG0, uG1; uniform mat4 uG0M, uG1M; uniform vec4 uGolge, uGolgeA, uGolgeB, uGolgeC, uAtes[4]; uniform vec3 uAtesR[4]; uniform vec4 uSimsek, uSuIsik;
out vec4 oRenk;
/* gök ışığı (yüzeye düşen toplam / pi) */
vec3 ortam(vec3 n){ return max(uSH[0] + uSH[1] * n.y + uSH[2] * n.z + uSH[3] * n.x + uSH[4] * (n.x * n.y) + uSH[5] * (n.y * n.z) + uSH[6] * (3. * n.z * n.z - 1.) + uSH[7] * (n.x * n.z) + uSH[8] * (n.x * n.x - n.y * n.y), 0.); }
vec3 yansi(vec3 r, float puruz){ return gokKure(r, puruz * 6.); }
/* piksel gürültüsü 0-1: her karede başka (zamansal yumuşatma açıkken), kapalıyken sabit */
float pikselGur(){ return fract(52.9829189 * fract(dot(gl_FragCoord.xy + uGolgeA.w * mod(uZaman.z, 64.) * 5.588238, vec2(.06711056, .00583715)))); }
/* güneş görünürlüğü: dağların gölgesi x yapıların uzak gölgesi x ejderhanın yakın gölgesi */
float araziGolge(vec3 P){ vec4 a = arz(P.xz); return smoothstep(-a.w, a.w, P.y - a.y); }
/* yakın gölge haritası: kutunun dışı aydınlık; kutunun altında kalan yerler (uzak plan ötesi) de doğru gölge alır */
float golgeYakin(vec3 P){ vec3 c = (uG0M * vec4(P, 1.)).xyz; vec2 e = smoothstep(vec2(.5), vec2(.45), abs(c.xy - .5)); float k = e.x * e.y; if (k <= 0. || c.z < 0.) return 1.; c.z = min(c.z, 1.) - uGolgeA.y * .03; if (uGolge.x < 1.5) return mix(1., texture(uG0, c), k);
  float a = pikselGur() * TAU, r = uGolgeB.z; vec2 d = vec2(cos(a), sin(a)) * r, f = vec2(-d.y, d.x); return mix(1., .25 * (texture(uG0, vec3(c.xy + d * .35, c.z)) + texture(uG0, vec3(c.xy - d * .61, c.z)) + texture(uG0, vec3(c.xy + f * .79, c.z)) + texture(uG0, vec3(c.xy - f * .94, c.z))), k); }
/* uzak gölge haritası. Görünen pencere (uGolgeC) kamerayla kayar ve haritadan küçüktür: harita yenilenince uzakta gölgeler birden belirmez. Gölgeyi atan şey uzaktaysa kenarı genişler (güneş bir nokta değildir): iki geniş yoklama 45 metreden uzakta engel görürse örnekler açılır */
float golgeUzak(vec3 P){ vec3 c = (uG1M * vec4(P, 1.)).xyz; vec2 e = min(smoothstep(vec2(.5), vec2(.48), abs(c.xy - .5)), smoothstep(uGolgeC.zw, uGolgeC.zw - .06, abs(c.xy - uGolgeC.xy))); float k = e.x * e.y; if (k <= 0. || c.z < 0.) return 1.; c.z = min(c.z, 1.) - uGolgeA.z * .12; if (uGolge.y < 1.5) return mix(1., texture(uG1, c), k);
  float a = pikselGur() * TAU; vec2 d = vec2(cos(a), sin(a)), f = vec2(-d.y, d.x), m = uGolgeB.xy; float w = texture(uG1, vec3(c.xy + d * m * uGolgeB.w, c.z - 45. * uGolgeA.z)) + texture(uG1, vec3(c.xy - d * m * uGolgeB.w, c.z - 45. * uGolgeA.z)); float r = w < 1.99 ? uGolgeB.w : .45; m *= r;
  return mix(1., .25 * (texture(uG1, vec3(c.xy + d * m * .35, c.z)) + texture(uG1, vec3(c.xy - d * m * .61, c.z)) + texture(uG1, vec3(c.xy + f * m * .79, c.z)) + texture(uG1, vec3(c.xy - f * m * .94, c.z))), k); }
float gunes(vec3 P, vec3 N){ float s = araziGolge(P); if (s < .004) return 0.; float nl = dot(N, uGunYon); vec3 n = nl < 0. ? -N : N; float k = .35 + .65 * sqrt(max(1. - nl * nl, 0.)); if (uGolge.y > .5) s *= golgeUzak(P + n * uGolge.w * k); if (s < .004) return 0.; if (uGolge.x > .5) s *= golgeYakin(P + n * uGolge.z * k); return s; }
/* duman, toz, köpük için ucuzu: her haritadan bir okuma, yüzey yönü yok */
float gunesHava(vec3 P){ float s = araziGolge(P); if (uGolge.y > .5) { vec3 c = (uG1M * vec4(P, 1.)).xyz; if (all(lessThan(abs(c.xy - .5), vec2(.49))) && c.z > 0.) s *= texture(uG1, vec3(c.xy, min(c.z, 1.) - uGolgeA.z * .5)); } return s; }
struct Yuzey { vec3 P, N, V, renk; float puruz, metal, ao, gecir; vec3 gecRenk; };
Yuzey yuzey(vec3 P, vec3 N, vec3 renk, float puruz){ Yuzey y; y.P = P; y.N = N; y.V = normalize(uGoz - P); y.renk = renk; y.puruz = puruz; y.metal = 0.; y.ao = 1.; y.gecir = 0.; y.gecRenk = renk; return y; }
vec3 fresnel(vec3 f0, float c){ float k = 1. - c; float k2 = k * k; return f0 + (1. - f0) * (k2 * k2 * k); }
float ggx(float nh, float a){ float a2 = a * a, d = nh * nh * (a2 - 1.) + 1.; return a2 / (PI * d * d); }
float smith(float nv, float nl, float a){ float k = a * .5; return .25 / ((nv * (1. - k) + k) * (nl * (1. - k) + k)); }
/* alçak güneş suda aynalanır ve kıyıyı, kale duvarını, suyu yalayan ejderhanın karnını alttan aydınlatır; dalgalar bu ışığı oynaştırır. uSuIsik: güç, oynaşma, 1/sönme yüksekliği. Dönen: ışığın yüzeye düşen payı (güneş rengiyle çarpılır) */
float suIsigi(vec3 P, vec3 N, float gecir){ float n = -uGunYon.y * N.y + dot(uGunYon.xz, N.xz), k = max(n, 0.) + gecir * .8 * max(-n, 0.); if (k < .02 || P.y < -.5 || P.y * uSuIsik.z > 4.) return 0.; float h = max(P.y, 0.); vec2 q = P.xz + uGunYon.xz * (h / max(uGunYon.y, .06)); vec4 a = arz(q); float s = smoothstep(1., -.6, a.x) * smoothstep(-a.w, a.w, .3 - a.y); if (s <= 0.) return 0.;
  float o = uSuIsik.y * exp(-h * .05), t = uZaman.x; if (o > .02) { vec2 u = q * vec2(.42, .42) + vec2(P.y * .35, 0.); vec2 e = vec2(sin(u.y * 1.7 + t * 1.1) + sin(u.x * 1.1 - t * .8), sin(u.x * 1.9 - t * 1.3) + sin(u.y * 1.3 + t * .9)); float c = abs(sin(u.x * 2.1 + e.x * 1.1 + t * .6) + sin(u.y * 2.3 + e.y * 1.1 - t * .7)); s *= mix(1., 2.4 * exp(-c * 1.9) + .35, o); }
  return k * s * uSuIsik.x * exp(-h * uSuIsik.z); }
/* oyuklarda ışık yüzeyler arasında sekip renklenir: açık renkli taşın çatlağı simsiyah olmaz (Jimenez 2016 yaklaşımı) */
vec3 oyukRenk(float ao, vec3 r){ return max(vec3(ao), ((ao * (2.0404 * r - .3324) + (.6417 - 4.7951 * r)) * ao + (2.7552 * r + .6903)) * ao); }
/* bir yüzeyin gözümüze yolladığı ışık: güneş + gök + yansıma + yakındaki alevler. g: güneş görünürlüğü */
vec3 isikla(Yuzey y, float g){
  vec3 f0 = mix(vec3(.04), y.renk, y.metal), dr = y.renk * (1. - y.metal); float a = max(y.puruz * y.puruz, .008), nv = clamp(dot(y.N, y.V), 1e-3, 1.), nl = dot(y.N, uGunYon); vec3 c = vec3(0.);
  if (g > .002) { vec3 h = normalize(y.V + uGunYon); float l = max(nl, 0.), nh = max(dot(y.N, h), 0.), vh = max(dot(y.V, h), 0.); c += uGunRenk * g * l * (dr / PI + fresnel(f0, vh) * min(ggx(nh, a) * smith(nv, max(l, 1e-3), a), 40.));
    if (y.gecir > 0.) { float ark = max(-nl, 0.) * .75 + .25 * max(dot(-y.V, uGunYon), 0.); c += uGunRenk * g * y.gecRenk * y.gecir * ark / PI; } }
  vec3 F = f0 + (max(vec3(1. - y.puruz), f0) - f0) * pow(1. - nv, 5.); float ao2 = y.ao * y.ao; vec3 r = reflect(-y.V, y.N); vec2 ab = vec2(-1.04, 1.04) * (min((1. - y.puruz) * (1. - y.puruz), exp2(-9.28 * nv)) * (1. - y.puruz) + (y.puruz * -.0275 + .0425)) + vec2(y.puruz * -.572 + 1.04, y.puruz * .022 - .04);
  c += dr * ortam(y.N) * oyukRenk(y.ao, dr); if (y.gecir > 0.) c += y.gecRenk * ortam(-y.N) * y.gecir * y.ao; c += yansi(r, y.puruz) * (f0 * ab.x + ab.y) * ao2;
  for (int i = 0; i < 4; i++) { vec4 q = uAtes[i]; if (q.w <= 0.) continue; vec3 L = q.xyz - y.P; float d2 = dot(L, L), k = max(1. - d2 / (q.w * q.w), 0.); if (k <= 0.) continue; L *= inversesqrt(d2 + .01); c += uAtesR[i] * (k * k / (1. + d2 * .012)) * (dr * max(dot(y.N, L) * .8 + .2, 0.) + y.gecRenk * y.gecir * max(-dot(y.N, L), 0.)) / PI; }
  if (uSuIsik.x > 0.) c += uGunRenk * suIsigi(y.P, y.N, y.gecir) * (dr + y.gecRenk * (y.gecir * .5)) * (y.ao / PI);
  if (uSimsek.w > 0.) c += dr * uSimsek.rgb * uSimsek.w * max(dot(y.N, normalize(vec3(.3, 1., .2))) * .6 + .4, 0.) * y.ao;
  return c; }
/* hava: uzaklaştıkça renkler ufkun rengine karışır; güneşe doğru parlar. Her dünya malzemesi son satırda bunu çağırır */
vec3 sis(vec3 c, vec3 P){ vec3 d = P - uGoz; float L = max(length(d), .01); d /= L; vec3 T = exp(-sisKalin(d, L) * SIS_RENK); return c * T + (sisRenk(d) + gunesSac(d)) * (1. - T); }
/* son satır. Saydamlık kanalı 1'dir; 1'in üstü 'bu piksele geçmiş karelerden güvenme' demektir: kıvılcım, ok, su pırıltısı gibi hızlı ve küçük şeyler cikT(c, 1.) kullanır (toplamalı karışımda alfaya 1 yazmak da aynı işi görür) */
vec4 cik(vec3 c){ return vec4(min(max(c, 0.), vec3(64.)), 1.); }
vec4 cikT(vec3 c, float tepki){ return vec4(min(max(c, 0.), vec3(64.)), 1. + tepki); }
`;
  GL.isikV = GL.isik.replace('out vec4 oRenk;', '').replace(/float pikselGur\(\)\{[^}]*\}/, 'float pikselGur(){ return .5; }');
  /* C.malzeme parça aşamasına kendisi ekler: modüllerin iki değerli texture(t, uv) okumaları uEkran.w kadar net mip'ten gelir (resim küçük çizilip büyütülüyor). Kendi kaydırmasını yazan texture(t, uv, b), textureLod ve textureGrad olduğu gibi kalır */
  GL.net = `vec4 nDoku(sampler2D s, vec2 u){ return texture(s, u, uEkran.w); } vec4 nDoku(sampler2D s, vec2 u, float b){ return texture(s, u, b); } vec4 nDoku(sampler2DArray s, vec3 u){ return texture(s, u, uEkran.w); } vec4 nDoku(sampler2DArray s, vec3 u, float b){ return texture(s, u, b); } float nDoku(sampler2DShadow s, vec3 u){ return texture(s, u); }
#define texture nDoku
`;
  GL.derin = `uniform sampler2D uDerin; uniform vec4 uDerinA;
/* bu pikselin arkasındaki katı yüzeyin uzaklığı (kameranın bakış ekseninde, metre). px: gl_FragCoord.xy */
float sahneUzak(vec2 px){ return uDerinA.z / (uDerinA.w - texelFetch(uDerin, ivec2(px * uDerinA.xy), 0).r); }
/* çizilen kartın kendi uzaklığı ile yüzey arasındaki pay: katı şeylere değdiği yerde keskin çizgi olmasın. kalin: metre */
float yumusak(float kalin){ return clamp((sahneUzak(gl_FragCoord.xy) - 1. / gl_FragCoord.w) / kalin, 0., 1.); }
`;
  GL.hizV = `out highp vec4 vHzS, vHzE;
/* P: köşenin şimdiki dünya yeri, E: geçen karedeki yeri. gl_Position'ı da yazar */
void hizYaz(vec3 P, vec3 E){ vHzS = uGPd * vec4(P, 1.); vHzE = uGPe * vec4(E, 1.); gl_Position = uGP * vec4(P, 1.); }
`;
  GL.hizF = `in highp vec4 vHzS, vHzE; out highp vec4 oHiz;
vec4 hizCik(){ return vec4((vHzS.xy / vHzS.w - vHzE.xy / vHzE.w) * .5, vHzS.w, 1.); }
`;
})(window.KK);
