/* Gökyüzü: savaşın gidişine göre gümüşten kana dönen dev ay, yıldızlar, akan bulutlar, ufuk sıradağları. */
(function (KD) {
  'use strict';
  const T = THREE, G = KD.Gok = {}, V = (h, k) => KD.renk(h).multiplyScalar(k === undefined ? 1 : k), dizi = (a, b, c) => ({ value: [a, b, c] });
  // sırasıyla yansız, vampir, kurt
  Object.assign(KD.U, { uGok3: dizi(V('#5b6c94', .42), V('#7d5266', .42), V('#527f99', .46)), uYer3: dizi(V('#333a4a', .28), V('#46262e', .30), V('#2b4249', .30)), uSis3: dizi(V('#46557a', .34), V('#6b3346', .34), V('#3d6e80', .34)), uSis: { value: new T.Vector4(0.0021, 0.018, 6, 15) }, uAyRenk: { value: V('#cfe0ff', 1.55) }, uPoz: { value: 1.25 } });
  KD.U.uAyDisk = { value: new T.Vector3(-0.30, 0.30, -0.905).normalize() }; KD.U.uKan = { value: 0 };
  G.ayGumus = V('#cfe0ff', 1.55); G.ayKan = V('#ff9a86', 1.35);
  G.kur = () => {
    const m = KD.C.malzeme('in vec3 position; uniform mat4 projectionMatrix, viewMatrix; out vec3 vD; void main(){ vec4 v = inverse(projectionMatrix) * vec4(position.xy, 1., 1.); vD = transpose(mat3(viewMatrix)) * (v.xyz / v.w); gl_Position = vec4(position.xy, 1., 1.); }', `
in vec3 vD; uniform vec3 uAyDisk; uniform float uKan;
float fb(vec2 p){ return gur(p) * .5 + gur(p * 2.1 + 7.) * .27 + gur(p * 4.3 + 3.) * .15 + gur(p * 8.7) * .08; }
void main(){ vec3 d = normalize(vD); vec4 b = bolge(uGoz.xz); vec3 sis = kar3(uSis3, b); vec3 ust = mix(vec3(.010, .016, .042), vec3(.034, .008, .022), uKan), orta = mix(vec3(.040, .070, .150), vec3(.130, .030, .060), uKan);
  float h = max(d.y, 0.); vec3 c = mix(orta, ust, smoothstep(0., .55, h)); c = mix(sis * 1.15 + orta * .25, c, smoothstep(-.02, .20, d.y));
  float md = dot(d, uAyDisk); vec3 ay = mix(vec3(.93, .96, 1.), vec3(1., .30, .20), uKan); c += ay * (pow(max(md, 0.), 9.) * .085 + pow(max(md, 0.), 90.) * .22);
  // yıldızlar
  vec3 q = abs(d); vec2 s = (q.y > q.x && q.y > q.z ? d.xz / q.y : q.x > q.z ? d.yz / q.x : d.xy / q.z) * 70.; vec2 i = floor(s), f = fract(s) - .5; float r = h2(i + floor(d.xy * 1.5) * 13.); vec2 o = vec2(h2(i + 3.1), h2(i + 7.7)) - .5; float st = r > .90 ? smoothstep(.09 * (r - .84) * 6., 0., length(f - o * .7)) * (.55 + .45 * sin(uZaman * (1. + r * 3.) + r * 90.)) : 0.; c += st * vec3(.75, .85, 1.) * .8 * smoothstep(.05, .35, d.y) * (1. - uKan * .4);
  // ay
  vec3 X = normalize(cross(vec3(0, 1, 0), uAyDisk)), Y = cross(uAyDisk, X); vec2 m = vec2(dot(d, X), dot(d, Y)) / .118; float ml = dot(m, m); float parla = 0.;
  if (md > 0. && ml < 1.2) { float z = sqrt(max(0., 1. - ml)), e = smoothstep(1.0, .955, sqrt(ml)); vec2 w = m / (.75 + .35 * z); float k = fb(w * 2.3 + 11.) , k2 = fb(w * 6. + 4.); float leke = smoothstep(.42, .62, k); float kr = 0.; for (int j = 0; j < 7; j++) { vec2 cc = vec2(h1(float(j) * 3.7) - .5, h1(float(j) * 9.1) - .5) * 1.5; float rr = .06 + .13 * h1(float(j) * 5.3), dd = length(w - cc) / rr; kr += smoothstep(1.15, .95, dd) * smoothstep(.70, 1., dd) * .16 - smoothstep(.95, .2, dd) * .07; } float I = (.80 + .30 * z) * (1. - leke * .34) + (k2 - .5) * .22 + kr; c = mix(c, ay * I * .62, e); parla = e * .16; }
  // bulut şeritleri
  if (d.y > .0) { vec2 u = d.xz / (d.y + .16) * 1.25 + vec2(uZaman * .006, uZaman * .002); float n = fb(u * 1.3) * .65 + fb(u * 3.1 + 5.) * .35; float cl = smoothstep(.47, .74, n) * smoothstep(.0, .13, d.y) * (1. - smoothstep(.55, .95, d.y)); float kenar = smoothstep(.72, .47, n); vec3 bc = orta * .85 + ay * (pow(max(md, 0.), 5.) * .42 * kenar + pow(max(md, 0.), 24.) * .50); c = mix(c, bc, cl * .80); parla *= 1. - cl * .8; }
  // ufuk dağları
  float an = atan(d.x, d.z); for (int j = 0; j < 3; j++) { float fj = float(j), hh = .055 + .030 * fj + (.075 - .016 * fj) * (gur(vec2(an * (3.2 + fj) + fj * 9., 1.)) * .6 + abs(gur(vec2(an * (8. + 3. * fj), fj + 4.)) - .5) * .8 + gur(vec2(an * 26., fj)) * .10) - .028; if (j == 0) hh += .02; float e = smoothstep(hh + .003, hh - .003, d.y); vec3 dc = mix(sis * 1.1 + orta * .32, orta * .26, .30 + fj * -.10); float kar = smoothstep(hh - .035, hh, d.y) * .5 * gur(vec2(an * 40., d.y * 90.)); dc += ay * kar * .05; if (e > 0. && (j == 2 || true)) { c = mix(c, dc, e * step(float(2 - j), 9.)); parla *= 1. - e; } }
  bitir(c, parla); }`, { ayar: { depthWrite: false } }); m.depthFunc = T.LessEqualDepth;
    G.mesh = new T.Mesh(KD.C.ucgen, m); G.mesh.frustumCulled = false; G.mesh.renderOrder = 50; KD.C.sahne.add(G.mesh);
  };
  // denge: -1 kurtlar kazanıyor, +1 vampirler
  G.denge = x => { const k = KD.M.clamp((x + 1) / 2, 0, 1); KD.U.uKan.value = k; KD.U.uAyRenk.value.copy(G.ayGumus).lerp(G.ayKan, k); };
})(window.KD);
