/* Gökyüzü: gümüş gece ile kızıl gece arasında kayan gök, dev ay, yıldızlar, akan bulutlar, ufuk sıradağları.
   Palet burada: renkler ekranda görünecekleri haliyle yazılır, KD.hedef bunları ışık değerine çevirir. */
(function (KD) {
  'use strict';
  const T = THREE, G = KD.Gok = {}, H = KD.hedef, V = (x, y, z) => new T.Vector3(x, y, z), d = (...a) => ({ value: a });
  G.PALET = {
    ust: ['#10264a', '#260f33'], orta: ['#2e5f86', '#6c2c58'], ufuk: ['#93c6d8', '#e5966e'],   // kurt, vampir
    sis: ['#8e93ae', '#86587c', '#74a9c0'], gok: ['#565c86', '#8a6aac', '#4f86a6'], yer: ['#262a40', '#40182a', '#1c4246'], // yansız, vampir, kurt
  };
  const P = G.PALET, dz = (a, k) => ({ value: a.map(h => H(h, k)) });
  Object.assign(KD.U, { uUst: dz(P.ust), uOrta: dz(P.orta), uUfuk: dz(P.ufuk), uSis3: dz(P.sis), uGok3: dz(P.gok, 1.0), uYer3: dz(P.yer, 1.0),
    uOtA: d(V(.050, .066, .110), V(.060, .016, .046), V(.020, .090, .080)), uOtB: d(V(.105, .125, .190), V(.235, .040, .070), V(.050, .200, .145)),
    uSis: { value: new T.Vector4(0.0012, 0.012, 4, 11) }, uAyRenk: { value: V(1, 1, 1) }, uPoz: { value: KD.POZ }, uAyR: { value: V(1, 1, 1) }, uAyH: { value: V(1, 1, 1) } });
  // ayın rengi beş durakta gümüşten kana döner; hale ayrı renktir
  const DUR = ['#e8f0ff', '#f3e6cf', '#f0b98a', '#d85a3c', '#d3262f'].map(h => H(h, .92)), HAL = ['#9fd8ff', '#f6e9cc', '#ffc98f', '#ff8a55', '#ff5a44'].map(h => KD.renk(h)), ara = (L, k, o) => { const x = k * 4, i = Math.min(3, Math.floor(x)); return o.copy(L[i]).lerp(L[i + 1], x - i); };
  KD.U.uAyDisk = { value: V(-0.30, 0.30, -0.905).normalize() };
  G.ayGumus = V(1.02, 1.22, 1.50); G.ayKan = V(1.70, 1.06, 0.96);
  G.kur = () => {
    const m = KD.C.malzeme('in vec3 position; uniform mat4 projectionMatrix, viewMatrix; out vec3 vD; void main(){ vec4 v = inverse(projectionMatrix) * vec4(position.xy, 1., 1.); vD = transpose(mat3(viewMatrix)) * (v.xyz / v.w); gl_Position = vec4(position.xy, 1., 1.); }', `
in vec3 vD; uniform vec3 uAyR, uAyH; uniform float uTutul;
float fb(vec2 p){ return gur(p) * .5 + gur(p * 2.1 + 7.) * .27 + gur(p * 4.3 + 3.) * .15 + gur(p * 8.7) * .08; }
void main(){ vec3 d = normalize(vD); float kan = kanPay(); vec3 c = gokRenk(d, kan) * (1. - .62 * uTutul), uf = mix(uUfuk[0], uUfuk[1], kan), or_ = mix(uOrta[0], uOrta[1], kan);
  float md = dot(d, uAyDisk); vec3 ay = uAyrim.y > .5 ? mix(vec3(.70, .80, .95), vec3(.60, .022, .032), kan) : uAyR, hale = uAyrim.y > .5 ? mix(vec3(.75, .95, 1.15), vec3(1.05, .16, .10), kan) : uAyH; float mp = max(md, 0.);
  c += hale * (pow(mp, 50.) * .10 + pow(mp, 300.) * .16);
  // yıldızlar
  vec3 q = abs(d); vec2 s = (q.y > q.x && q.y > q.z ? d.xz / q.y : q.x > q.z ? d.yz / q.x : d.xy / q.z) * 64.; vec2 i = floor(s), f = fract(s) - .5; float r = h2(i + floor(d.xy * 1.5) * 13.); vec2 o = vec2(h2(i + 3.1), h2(i + 7.7)) - .5; float st = r > .91 ? smoothstep(.10 * (r - .85) * 7., 0., length(f - o * .7)) * (.55 + .45 * sin(uZaman * (1. + r * 3.) + r * 90.)) : 0.; c += st * mix(vec3(.9, 1., 1.15), vec3(1.1, .8, .8), kan) * .9 * smoothstep(.10, .40, d.y);
  // ay: leke ve kraterleriyle, kenarı ince parlak
  vec3 X = normalize(cross(vec3(0, 1, 0), uAyDisk)), Y = cross(uAyDisk, X); vec2 m = vec2(dot(d, X), dot(d, Y)) / .1184; float ml = dot(m, m), parla = 0., disk = 0.;
  if (md > 0. && ml < 1.1) { float z = sqrt(max(0., 1. - ml)), aa = fwidth(ml) + .004; disk = smoothstep(1., 1. - aa * 2., ml); vec2 w = m / (.72 + .34 * z); float k = fb(w * 1.9 + 11.), k2 = fb(w * 5.5 + 4.), leke = smoothstep(.44, .60, k), kr = 0.; for (int j = 0; j < 8; j++) { float a = float(j); vec2 cc = (vec2(h1(a * 3.7 + 1.), h1(a * 9.1 + 2.)) - .5) * 1.5; float rr = .07 + .14 * h1(a * 5.3), dd = length(w - cc) / rr; kr += smoothstep(1.12, 1., dd) * smoothstep(.80, 1., dd) * .10 - smoothstep(1., .5, dd) * .055; } float I = (.90 + .10 * z) * (1. - leke * .34) + (k2 - .5) * .20 + kr * 1.6; I = mix(I, I * I * I * .84, .9 * smoothstep(.25, .95, ay.g)); /* parlak gümüş ayda ton eğrisi lekeleri siler: orada koyuluk artar */ vec3 ac = ay * I + mix(vec3(0.), vec3(.42, .05, .015), kan) * pow(1. - z, 2.5); { float R = uTutul * .97, tu = smoothstep(R + .015, R - .02, sqrt(ml) + (fb(m * 2.6 + 21.) - .5) * .22 * (1. - uTutul)) * step(.001, uTutul); ac = mix(ac, vec3(.004, .004, .010), tu); } c = mix(c, ac, disk); parla = disk * .05; }
  // bulut şeritleri
  if (d.y > .0) { vec2 u = d.xz / (d.y + .20) * vec2(.85, 1.5) + vec2(uZaman * .006, uZaman * .002); float n = fb(u * 1.2) * .65 + fb(u * 2.9 + 5.) * .35, cl = smoothstep(.50, .74, n) * smoothstep(.02, .16, d.y) * (1. - smoothstep(.45, .85, d.y)), kn = smoothstep(.74, .50, n); vec3 bc = mix(or_, uf, .55 + .35 * kn) + hale * pow(mp, 14.) * .30 * kn; c = mix(c, bc, cl * .62); parla *= 1. - cl * .7; }
  // ufukta kat kat dağ: uzaktaki açık, yakındaki koyu
  float an = atan(d.x, d.z); for (int j = 0; j < 3; j++) { float fj = float(j), hh = .082 - .020 * fj + (.060 - .010 * fj) * (gur(vec2(an * (3.4 + fj * 1.3) + fj * 9., 1.)) * .7 + abs(gur(vec2(an * (9. + 4. * fj), fj + 4.)) - .5) * .7 + gur(vec2(an * 30., fj)) * .08) - .030, e = smoothstep(hh + .0025, hh - .0025, d.y); c = mix(c, mix(uf, or_, .22 + .24 * fj) * (.98 - .10 * fj), e); parla *= 1. - e; }
  bitir(c, parla); }`, { ayar: { depthWrite: false } }); m.depthFunc = T.LessEqualDepth;
    G.mesh = new T.Mesh(KD.C.ucgen, m); G.mesh.frustumCulled = false; G.mesh.renderOrder = 50; KD.C.sahne.add(G.mesh);
  };
  // gece: 0 gümüş (kurtların), 1 kızıl (vampirlerin). Oyuncunun durduğu toprağa ve savaşın gidişine göre yavaşça kayar
  // k: gökyüzü ve ışık (0 gümüş, 1 kızıl). ay: ayın yüzü; verilmezse gökle aynı
  G.gece = (k, ay) => { k = KD.M.clamp(k, 0, 1); ay = ay === undefined ? k : KD.M.clamp(ay, 0, 1); KD.U.uKan.value = k; KD.U.uAyRenk.value.copy(G.ayGumus).lerp(G.ayKan, k).multiplyScalar(1 - .45 * KD.U.uTutul.value); ara(DUR, ay, KD.U.uAyR.value); ara(HAL, (ay + k) / 2, KD.U.uAyH.value); KD.C.mSon.uniforms.uF.value.y = (G.doy === undefined ? 1 : G.doy) * (1.05 - .20 * k); KD.U.uDolgu.value.set(0.30 + 0.12 * k, 0.33 - 0.04 * k, 0.40 - 0.06 * k); };
  G.denge = x => G.gece((x + 1) / 2);
})(window.KD);
