/* Gölgelendirici kitaplığı. KD.GL.bas: her yerde, KD.GL.isik: yalnız renk aşamasında.
   Toprağın sahibi (yansız, vampir, kurt) uBolge haritasından okunur; ortam ışığı, sis ve bitki rengi ona göre karışır. */
(function (KD) {
  'use strict';
  const D = KD.DUNYA = { boy: 1280, yari: 640, n: 1024 };
  KD.GL = {};
  KD.GL.bas = `precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DArray; precision highp sampler2DShadow;
#define DUNYA ${D.boy.toFixed(1)}
uniform float uZaman; uniform vec3 uGoz, uDalgaR; uniform vec3 uAyYon, uAyRenk; uniform vec3 uGok3[3], uYer3[3], uSis3[3]; uniform vec4 uSis; uniform sampler2D uBolge, uArazi, uArazi2; uniform highp sampler2D uYuk; uniform vec4 uOyuncu; uniform float uPoz, uKan; uniform vec3 uUst[2], uOrta[2], uUfuk[2], uAyDisk, uOtA[3], uOtB[3]; uniform vec4 uAyrim;
float gEx = 0., gEy = 0.; // ekrandaki yer (0..1); taraf seçme ekranında geceyi ikiye bölen çizgi için
float ayrimX(float y){ return uAyrim.x + .014 * sin(y * 6. + uZaman * .9) + .006 * sin(y * 15. - uZaman * 1.4) + (y - .5) * .07; }
float kanPay(){ return uAyrim.y > .5 ? step(gEx, ayrimX(gEy)) : uKan; } // 0 gümüş gece, 1 kızıl gece
// gökyüzü rengi: ufuktan tepeye üç durak, ayın çevresi aydınlık. Sis de aynı renge açılır, uzak her şey göğe karışır
vec3 gokRenk(vec3 d, float k){ float h = max(d.y, 0.); vec3 f = mix(uUfuk[0], uUfuk[1], k), c = mix(f, mix(uOrta[0], uOrta[1], k), smoothstep(.0, .24, h)); c = mix(c, mix(uUst[0], uUst[1], k), smoothstep(.16, .58, h)); float g = max(dot(d, uAyDisk), 0.); g *= g; g *= g; return c + f * (g * g * .30); }
vec2 dunyaUV(vec2 p){ return p / DUNYA + .5; }
// x: vampir payı, y: kurt payı, z: fetih dalgası, w: yansız payı
vec4 bolge(vec2 p){ if (uAyrim.y > .5) { float k = kanPay(); return vec4(k, 1. - k, 0., 0.); } vec4 b = textureLod(uBolge, dunyaUV(p), 0.); return vec4(b.xyz, max(0., 1. - b.x - b.y)); }
vec3 kar3(vec3 a[3], vec4 b){ return a[0] * b.w + a[1] * b.x + a[2] * b.y; }
float yukseklik(vec2 p){ vec2 u = dunyaUV(p) * ${D.n}. - .5; ivec2 i = ivec2(floor(u)); vec2 f = u - vec2(i); ivec2 m = ivec2(${D.n - 1}); float a = texelFetch(uYuk, clamp(i, ivec2(0), m), 0).r, b = texelFetch(uYuk, clamp(i + ivec2(1, 0), ivec2(0), m), 0).r, c = texelFetch(uYuk, clamp(i + ivec2(0, 1), ivec2(0), m), 0).r, d = texelFetch(uYuk, clamp(i + ivec2(1, 1), ivec2(0), m), 0).r; return mix(mix(a, b, f.x), mix(c, d, f.x), f.y); }
// tam sayı karması: sin() tabanlı karma telefon çiplerinde bozulur
float h2(vec2 p){ uvec2 q = floatBitsToUint(p + vec2(0.)) * uvec2(1597334673u, 3812015801u); uint n = q.x ^ q.y; n = (n ^ (n >> 15)) * 2246822519u; n = (n ^ (n >> 13)) * 3266489917u; return float((n ^ (n >> 16)) >> 8) * 5.9604645e-8; }
float h1(float n){ return h2(vec2(n, 1.37)); }
float gur(vec2 p);
// çayırın rengi: zemin ve ot yaprakları aynı yerden okur, böylece kaynaşırlar
vec3 otRenk(vec2 p, vec4 b){ return mix(kar3(uOtA, b), kar3(uOtB, b), smoothstep(.25, .75, gur(p * .05) * .65 + gur(p * .013 + 5.) * .35)); }
float gur(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
`;
  KD.GL.isik = `
// ufukta kat kat dağ: uzaktaki açık, yakındaki koyu. Kuzeyde açı eksi pi'den artı pi'ye atlar, iki yaka orada birbirine karışır; arazinin bittiği yer de bu renge döner
float dagBoy(float an, float fj){ return gur(vec2(an * (3.4 + fj * 1.3) + fj * 9., 1.)) * .7 + abs(gur(vec2(an * (9. + 4. * fj), fj + 4.)) - .5) * .7 + gur(vec2(an * 30., fj)) * .08; }
vec3 ufukDag(vec3 c, vec3 d, float k, inout float parla){ if (d.y > .16) return c; vec3 uf = mix(uUfuk[0], uUfuk[1], k), or_ = mix(uOrta[0], uOrta[1], k); float an = atan(d.x, d.z), y = smoothstep(2.4, 3.14159, abs(an)) * .5; for (int j = 0; j < 3; j++) { float fj = float(j), b = dagBoy(an, fj); if (y > 0.) b = mix(b, dagBoy(an - sign(an) * 6.28318, fj), y); float hh = .052 - .020 * fj + (.060 - .010 * fj) * b, e = smoothstep(hh + .0025, hh - .0025, d.y); c = mix(c, mix(uf, or_, .22 + .24 * fj) * (.98 - .10 * fj), e); parla *= 1. - e; } return c; }
uniform sampler2DShadow uGolge, uDGolge; uniform mat4 uGolgeM, uDGolgeM; uniform vec4 uIsikP[4]; uniform vec3 uIsikR[4], uDolgu;
out vec4 cikti;
struct Yuzey { vec3 renk; vec3 n; float puruz; float metal; float ao; float golge; vec3 isima; };
float karGolge(vec3 p){ vec4 q = uGolgeM * vec4(p, 1.); vec3 s = q.xyz / q.w * .5 + .5; s.z -= .0012; if (any(lessThan(s.xy, vec2(.002))) || any(greaterThan(s.xy, vec2(.998))) || s.z > 1.) return 1.;
  vec2 t = vec2(1.) / vec2(textureSize(uGolge, 0)); float a = texture(uGolge, s + vec3(-t.x, -t.y, 0.) * .75) + texture(uGolge, s + vec3(t.x, -t.y, 0.) * .75) + texture(uGolge, s + vec3(-t.x, t.y, 0.) * .75) + texture(uGolge, s + vec3(t.x, t.y, 0.) * .75); vec2 e = smoothstep(vec2(.5), vec2(.42), abs(s.xy - .5)); return mix(1., a * .25, e.x * e.y); }
// dünya gölgesi: haritanın dışında (uzakta) pişmiş değere (yedek) döner
float dunyaGolge(vec3 p, float yedek){ vec4 q = uDGolgeM * vec4(p, 1.); vec3 s = q.xyz / q.w * .5 + .5; s.z -= .0009; vec2 e = smoothstep(vec2(.5), vec2(.44), abs(s.xy - .5)); float k = e.x * e.y; if (k <= 0.) return yedek; vec2 t = vec2(1.) / vec2(textureSize(uDGolge, 0)); vec2 d = vec2(1.30, .54) * t, f = vec2(-d.y, d.x); float a = texture(uDGolge, s + vec3(d, 0.)) + texture(uDGolge, s - vec3(d, 0.)) + texture(uDGolge, s + vec3(f, 0.)) + texture(uDGolge, s - vec3(f, 0.)); return mix(yedek, min(yedek, a * .25), k); }
vec3 aydinlat(Yuzey y, vec3 p, vec4 b){
  vec3 v = normalize(uGoz - p), n = y.n, L = uAyYon, h = normalize(L + v); float nl = dot(n, L), nv = max(dot(n, v), 0.), nh = max(dot(n, h), 0.), lh = max(dot(L, h), 0.);
  float d = max(0., (nl + .12) / 1.12); d *= d * (3. - 2. * d) * .35 + .65; vec3 ay = uAyRenk * mix(vec3(1.), vec3(1.12, .82, .80), b.x * .7) * y.golge;
  vec3 ort = mix(kar3(uYer3, b), kar3(uGok3, b), n.y * .5 + .5) * y.ao;
  vec3 dif = y.renk * (1. - y.metal) * (ay * d + ort); vec3 f0 = mix(vec3(.04), y.renk, y.metal); float a = y.puruz * y.puruz + .012, a2 = a * a, q = nh * nh * (a2 - 1.) + 1.; float sp = a2 / (q * q * max(.1, lh * lh) * (y.puruz * 4. + 2.)); vec3 spe = f0 * min(sp, 24.) * max(nl, 0.) * ay;
  vec3 r = reflect(-v, n); vec3 env = mix(kar3(uYer3, b), kar3(uGok3, b) * 1.6, smoothstep(-.3, .6, r.y)); spe += env * (f0 + (1. - y.puruz) * .5 * pow(1. - nv, 5.)) * y.ao * (1. - y.puruz * .7);
  vec3 c = dif + spe;
  for (int i = 0; i < 4; i++) { vec3 l = uIsikP[i].xyz - p; float r2 = dot(l, l), rr = uIsikP[i].w; float at = max(0., 1. - r2 / (rr * rr)); if (at > 0.) { l /= sqrt(r2 + .01); at *= at; c += y.renk * uIsikR[i] * (max(0., dot(n, l) * .7 + .3) * at); } }
  return c + y.isima; }
vec4 sisPay(vec3 p){ vec3 d = p - uGoz; float L = length(d); vec3 k = d / max(L, .001); float e = exp(-max(uGoz.y - uSis.z, -8.) / uSis.w), t = d.y / uSis.w, g = abs(t) < .002 ? 1. - t * .5 : (1. - exp(-t)) / t; float f = 1. - exp(-(uSis.x * L + uSis.y * e * g * L)); return vec4(k, f); }
vec3 sisle(vec3 c, vec3 p, vec4 b){ vec4 s = sisPay(p); float a = max(dot(s.xyz, normalize(vec3(uAyYon.x, .22, uAyYon.z))), 0.); vec3 f = gokRenk(normalize(vec3(s.x, max(s.y, 0.) * .6 + .012, s.z)), kanPay()); f = mix(f, kar3(uSis3, b), .55 * (1. - b.w)) + uAyRenk * (pow(a, 6.) * .05); return mix(c, f, s.w); }
vec3 ton(vec3 c){ c *= uPoz; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); return pow(clamp(c, 0., 1.), vec3(1. / 2.2)); }
float tit(){ return (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) - .5) / 255.; }
void bitir(vec3 c, float parla){ cikti = vec4(ton(c) + tit(), clamp(parla, 0., 1.)); }
`;
})(window.KD);
