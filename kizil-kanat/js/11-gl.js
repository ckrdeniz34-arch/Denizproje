/* Bütün gölgelendiricilerin ortak dili (GLSL ES 3.00). KK.GL.bas: iki aşamada da; KK.GL.isik: yalnız parça aşamasında (ışık, gölge, sis).
   Kural: renkler doğrusal ışıktır, ekrana çevirme en sonda (ton eğrisi) yapılır. Uzunluklar metre. Tek satırlık kodda // yorum yazma. */
(function (KK) {
  'use strict';
  const GL = KK.GL = {};
  GL.bas = `precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow;
uniform mat4 uGP, uGPd, uGPe, uG; uniform vec3 uGoz; uniform vec4 uZaman, uRuzgar, uHarita; uniform sampler2D uArz;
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
`;
  GL.isik = `uniform vec3 uGunYon, uGunRenk, uSH[9]; uniform sampler2D uYansK, uYanik; uniform sampler2DShadow uG0, uG1; uniform mat4 uG0M, uG1M; uniform vec4 uGolge, uSis, uSis2, uAtes[4]; uniform vec3 uAtesR[4]; uniform vec4 uSimsek;
out vec4 oRenk;
/* gök ışığı (yüzeye düşen toplam / pi) */
vec3 ortam(vec3 n){ return max(uSH[0] + uSH[1] * n.y + uSH[2] * n.z + uSH[3] * n.x + uSH[4] * (n.x * n.y) + uSH[5] * (n.y * n.z) + uSH[6] * (3. * n.z * n.z - 1.) + uSH[7] * (n.x * n.z) + uSH[8] * (n.x * n.x - n.y * n.y), 0.); }
/* göğün bulanık küresi: lod 0 net .. 6 tam mat */
vec3 gokKure(vec3 d, float lod){ return textureLod(uYansK, vec2(atan(d.x, -d.z) / TAU + .5, asin(clamp(d.y, -1., 1.)) / PI + .5), lod).rgb; }
vec3 yansi(vec3 r, float puruz){ return gokKure(r, puruz * 6.); }
/* güneş görünürlüğü: dağların gölgesi x yapıların uzak gölgesi x ejderhanın yakın gölgesi */
float araziGolge(vec3 P){ vec4 a = arz(P.xz); return smoothstep(-a.w, a.w, P.y - a.y); }
float g1(sampler2DShadow t, mat4 m, vec3 P, float kenar){ vec4 q = m * vec4(P, 1.); vec3 c = q.xyz; if (any(lessThan(c, vec3(0.))) || any(greaterThan(c, vec3(1.)))) return 1.; float k = texture(t, c); vec2 e = smoothstep(vec2(.5), vec2(.44), abs(c.xy - .5)); return mix(1., k, e.x * e.y); }
float gunes(vec3 P, vec3 N){ float s = araziGolge(P); if (s < .004) return 0.; vec3 Q = P + N * uGolge.z; if (uGolge.x > .5) s *= g1(uG0, uG0M, Q, 0.); if (uGolge.y > .5) s *= g1(uG1, uG1M, P + N * uGolge.w, 0.); return s; }
struct Yuzey { vec3 P, N, V, renk; float puruz, metal, ao, gecir; vec3 gecRenk; };
Yuzey yuzey(vec3 P, vec3 N, vec3 renk, float puruz){ Yuzey y; y.P = P; y.N = N; y.V = normalize(uGoz - P); y.renk = renk; y.puruz = puruz; y.metal = 0.; y.ao = 1.; y.gecir = 0.; y.gecRenk = renk; return y; }
vec3 fresnel(vec3 f0, float c){ float k = 1. - c; float k2 = k * k; return f0 + (1. - f0) * (k2 * k2 * k); }
float ggx(float nh, float a){ float a2 = a * a, d = nh * nh * (a2 - 1.) + 1.; return a2 / (PI * d * d); }
float smith(float nv, float nl, float a){ float k = a * .5; return .25 / ((nv * (1. - k) + k) * (nl * (1. - k) + k)); }
/* bir yüzeyin gözümüze yolladığı ışık: güneş + gök + yansıma + yakındaki alevler. g: güneş görünürlüğü */
vec3 isikla(Yuzey y, float g){
  vec3 f0 = mix(vec3(.04), y.renk, y.metal), dr = y.renk * (1. - y.metal); float a = max(y.puruz * y.puruz, .008), nv = max(dot(y.N, y.V), 1e-3), nl = dot(y.N, uGunYon); vec3 c = vec3(0.);
  if (g > .002) { vec3 h = normalize(y.V + uGunYon); float l = max(nl, 0.), nh = max(dot(y.N, h), 0.), vh = max(dot(y.V, h), 0.); c += uGunRenk * g * l * (dr / PI + fresnel(f0, vh) * min(ggx(nh, a) * smith(nv, max(l, 1e-3), a), 40.));
    if (y.gecir > 0.) { float ark = max(-nl, 0.) * .75 + .25 * max(dot(-y.V, uGunYon), 0.); c += uGunRenk * g * y.gecRenk * y.gecir * ark / PI; } }
  vec3 F = f0 + (max(vec3(1. - y.puruz), f0) - f0) * pow(1. - nv, 5.); float ao2 = y.ao * y.ao; vec3 r = reflect(-y.V, y.N); vec2 ab = vec2(-1.04, 1.04) * (min((1. - y.puruz) * (1. - y.puruz), exp2(-9.28 * nv)) * (1. - y.puruz) + (y.puruz * -.0275 + .0425)) + vec2(y.puruz * -.572 + 1.04, y.puruz * .022 - .04);
  c += dr * ortam(y.N) * y.ao; if (y.gecir > 0.) c += y.gecRenk * ortam(-y.N) * y.gecir * y.ao; c += yansi(r, y.puruz) * (f0 * ab.x + ab.y) * ao2;
  for (int i = 0; i < 4; i++) { vec4 q = uAtes[i]; if (q.w <= 0.) continue; vec3 L = q.xyz - y.P; float d2 = dot(L, L), k = max(1. - d2 / (q.w * q.w), 0.); if (k <= 0.) continue; L *= inversesqrt(d2 + .01); c += uAtesR[i] * (k * k / (1. + d2 * .012)) * (dr * max(dot(y.N, L) * .8 + .2, 0.) + y.gecRenk * y.gecir * max(-dot(y.N, L), 0.)) / PI; }
  if (uSimsek.w > 0.) c += dr * uSimsek.rgb * uSimsek.w * max(dot(y.N, normalize(vec3(.3, 1., .2))) * .6 + .4, 0.) * y.ao;
  return c; }
/* hava: uzaklaştıkça renkler ufkun rengine karışır; güneşe doğru parlar. Her dünya malzemesi son satırda bunu çağırır */
vec3 sis(vec3 c, vec3 P){ vec3 d = P - uGoz; float L = max(length(d), .01); d /= L; float h0 = clamp((uGoz.y - uSis.z) * uSis.y, -3., 30.), dh = d.y * L * uSis.y, k = uSis.x * L * exp(-h0) * (abs(dh) > .001 ? (1. - exp(-dh)) / dh : 1. - dh * .5); k = min(k, uSis.w);
  vec3 T = exp(-k * vec3(.82, 1., 1.22)), f = gokKure(normalize(vec3(d.x, max(d.y, 0.) * .6 + .045, d.z)), 3.2) * uSis2.z; float mu = dot(d, uGunYon), g = uSis2.y, m = (1. - g * g) / (12.566 * pow(max(1. + g * g - 2. * g * mu, 1e-3), 1.5)); f += uGunRenk * m * uSis2.x; return c * T + f * (1. - T); }
vec4 cik(vec3 c){ return vec4(min(max(c, 0.), vec3(64.)), 1.); }
`;
})(window.KK);
