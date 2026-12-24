/* Ot ve çiçekler: kameranın çevresinde 8 metrelik karolar. Her yaprağın yeri gölgelendiricide hesaplanır, işlemciye yük olmaz.
   Rüzgârda sallanır, savaşçılar geçerken yatar, toprağın sahibine göre renk değiştirir. */
(function (KD) {
  'use strict';
  const T = THREE, O = KD.Ot = { menzil: 44, yogun: 1, it: [] }, KARO = 8, SEV = [[0, 15, 1100, 1], [13, 28, 460, 1.55], [26, 46, 170, 2.5]]; // [yakın, uzak, yaprak sayısı, en çarpanı]
  KD.U.uIt = { value: Array.from({ length: 8 }, () => new T.Vector4(0, -999, 0, 0)) }; // ezen gövdeler: x, z, yarıçap, güç
  O.kur = () => {
    const EN = 1100, ix = new Uint16Array(EN * 9); for (let i = 0; i < EN; i++) ix.set([0, 1, 2, 2, 1, 3, 2, 3, 4].map(k => i * 5 + k), i * 9); const idx = new T.BufferAttribute(ix, 1), bos = new T.BufferAttribute(new Float32Array(EN * 5), 1);
    O.kat = SEV.map((s, k) => {
      const g = new T.InstancedBufferGeometry(); g.setAttribute('aBos', bos); g.setIndex(idx); const t = new T.InstancedBufferAttribute(new Float32Array(160 * 2), 2); t.setUsage(T.DynamicDrawUsage); g.setAttribute('aT', t); g.instanceCount = 0; g.setDrawRange(0, s[2] * 9);
      const m = KD.C.malzeme(`in vec2 aT; uniform mat4 projectionMatrix, viewMatrix; uniform vec4 uKat; uniform vec4 uIt[8]; out vec3 vC; out vec3 vP; out float vG;
void main(){ int y = gl_VertexID / 5, k = gl_VertexID - y * 5; float fy = float(y); vec2 s = aT * .137 + vec2(fy * .7131, fy * .3917); vec2 r = vec2(h2(s), h2(s + 3.7)), r2 = vec2(h2(s + 9.1), h2(s + 5.3)); vec2 p = aT + r * ${KARO.toFixed(1)};
  vec4 a2 = textureLod(uArazi2, dunyaUV(p), 0.); float d = distance(p, uGoz.xz); float gor = (1. - smoothstep(.12, .42, a2.x)) * (1. - smoothstep(.25, .55, a2.z)) * smoothstep(uKat.y, uKat.y - 5., d) * smoothstep(uKat.x, uKat.x + 3. * step(.1, uKat.x), d + r2.x * 1.5); vec4 a = textureLod(uArazi, dunyaUV(p), 0.); vec2 nz = a.xy * 2. - 1.; gor *= smoothstep(.30, .16, 1. - sqrt(max(0., 1. - dot(nz, nz)))); float kume = gur(p * .16) * .6 + gur(p * .55 + 4.) * .4; gor *= smoothstep(.12, .42, kume + (1. - a2.y) * .18); 
  if (gor < .03 || r2.y > .985 && uKat.z > 1.) { gl_Position = vec4(0., 0., 3., 1.); vC = vec3(0.); vP = vec3(0.); vG = 0.; return; }
  vec4 b = bolge(p); float cicek = step(.965, r2.y) * step(uKat.z, 1.6); float boy = mix(.22, .62, r.y * kume * 1.3) * (1. + .35 * b.y - .12 * b.x) * mix(1., .72, a2.y) * gor * (1. + cicek * .35); float en = (.018 + .016 * r2.x) * uKat.z;
  float t = k == 4 ? 1. : k >= 2 ? .5 : 0., yan = k == 0 || k == 2 ? -1. : k == 4 ? 0. : 1.; float an = r2.x * 6.2831; vec2 dir = vec2(cos(an), sin(an)); vec3 g = vec3(p.x, yukseklik(p) - .03, p.y); vec2 to = normalize(uGoz.xz - p + .001); vec2 sag = normalize(mix(vec2(-dir.y, dir.x), vec2(-to.y, to.x), .65));
  float ru = sin(uZaman * 1.7 + p.x * .35 + p.y * .28) * .5 + sin(uZaman * 3.1 + p.x * .9 - p.y * .7) * .25 + (gur(p * .08 + uZaman * vec2(.35, .2)) - .4) * 1.4; vec2 eg = dir * (.14 + .22 * r.x) + vec2(.55, .25) * ru * .22;
  for (int i = 0; i < 8; i++) { vec2 q = p - uIt[i].xy; float m = length(q); float f = max(0., 1. - m / max(uIt[i].z, .01)) * uIt[i].w; eg += q / max(m, .05) * f * 1.5; boy *= 1. - f * .45; }
  vec3 q = g + vec3(0., boy * t * (1. - .18 * dot(eg, eg)), 0.); q.xz += eg * boy * t * t; float gen = en * (k >= 2 ? .78 : 1.) + (cicek > .5 && k >= 2 ? .035 : 0.); q.xz += sag * yan * gen; if (cicek > .5 && k == 4) q.y += .03;
  vec3 kok = kar3(vec3[3](vec3(.018, .032, .028), vec3(.022, .010, .014), vec3(.014, .036, .032)), b), uc = kar3(vec3[3](vec3(.115, .185, .125), vec3(.200, .040, .048), vec3(.105, .250, .190)), b) * (.65 + .7 * r.x); uc = mix(uc, uc.grb * vec3(1.5, .8, .7), .22 * r2.x * b.w); if (cicek > .5 && t > .3) uc = kar3(vec3[3](vec3(.42, .40, .30), vec3(.75, .02, .05), vec3(.62, .80, .85)), b);
  vec3 v = normalize(uGoz - q); float ark = pow(max(dot(-v, uAyYon), 0.), 3.) * .9; vec3 isik = uAyRenk * a.z * (.42 + ark * t) + kar3(uGok3, b) * a.w * (.45 + .55 * t); vec3 c = mix(kok, uc, t) * isik; c += (b.x > b.y ? vec3(1., .10, .14) : vec3(.25, .95, 1.)) * b.z * b.z * t * .55;
  vP = q; vC = c; vG = cicek * t * (b.x + b.y) * .5 + b.z * b.z * t * .4; gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.); }`, `in vec3 vC; in vec3 vP; in float vG; void main(){ vec3 c = vC * (.42 + .58 * karGolge(vP) * dunyaGolge(vP, 1.)); bitir(sisle(c, vP, bolge(vP.xz)), vG); }`, { uniforms: { uKat: { value: new T.Vector4(s[0], s[1], s[3], 0) }, uIt: KD.U.uIt }, ayar: { side: T.DoubleSide } });
      const me = new T.Mesh(g, m); me.frustumCulled = false; me.renderOrder = 20; KD.C.sahne.add(me); return { g, t, me, s };
    });
  };
  const kutu = new T.Box3();
  O.guncelle = kam => {
    const x0 = kam.position.x, z0 = kam.position.z, R = O.menzil, i0 = Math.floor((x0 - R) / KARO), i1 = Math.floor((x0 + R) / KARO), j0 = Math.floor((z0 - R) / KARO), j1 = Math.floor((z0 + R) / KARO); O.kat.forEach(k => { k.n = 0; });
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const x = i * KARO, z = j * KARO, dx = Math.max(x - x0, 0, x0 - x - KARO), dz = Math.max(z - z0, 0, z0 - z - KARO), d = Math.hypot(dx, dz), u = Math.hypot(Math.max(Math.abs(x - x0), Math.abs(x + KARO - x0)), Math.max(Math.abs(z - z0), Math.abs(z + KARO - z0))); if (d > R) continue; const y = KD.Arazi.y(x + 4, z + 4); kutu.min.set(x - 0.5, y - 5, z - 0.5); kutu.max.set(x + KARO + 0.5, y + 6, z + KARO + 0.5); if (!KD.Arazi.kirp.intersectsBox(kutu)) continue; for (const k of O.kat) if (d < k.s[1] && u > k.s[0] && k.n < 160) { k.t.array[k.n * 2] = x; k.t.array[k.n * 2 + 1] = z; k.n++; } }
    for (const k of O.kat) { k.g.instanceCount = k.n; k.me.visible = k.n > 0; k.t.needsUpdate = true; k.g.setDrawRange(0, Math.round(k.s[2] * O.yogun) * 9); }
  };
})(window.KD);
