/* Çayır: ot yaprakları ve çiçekler. Her yaprağın yeri gölgelendiricide hesaplanır, işlemciye yük olmaz.
   Rüzgârda sallanır, savaşçılar geçerken yatar. Vampir toprağında kızıl ve güllü, kurt toprağında yeşim rengi ve gece çiçekli. */
(function (KD) {
  'use strict';
  const T = THREE, O = KD.Ot = { yogun: 1, menzil: 1 };
  // karo boyu (m), yakın, uzak, karodaki yaprak, en çarpanı, yaprak köşesi (5: kıvrımlı, 3: tek üçgen)
  const KAT = [[4, 0, 9.5, 1500, 1, 5], [8, 8.2, 23, 1500, 1.75, 3], [16, 21, 50, 1900, 3.4, 3]], CICEK = [8, 0, 26, 34];
  KD.U.uIt = { value: Array.from({ length: 8 }, () => new T.Vector4(0, -999, 0, 0)) }; // ezen gövdeler: x, z, yarıçap, güç
  const ORT = `in vec2 aT; uniform mat4 projectionMatrix, viewMatrix; uniform vec4 uKat; uniform float uKaro; uniform vec4 uIt[8]; out vec3 vC, vP; out float vG;
void ex(vec3 w){ vec4 c = projectionMatrix * viewMatrix * vec4(w, 1.); gEx = c.x / max(c.w, .01) * .5 + .5; gEy = c.y / max(c.w, .01) * .5 + .5; }
void yok(){ gl_Position = vec4(0., 0., 3., 1.); vC = vec3(0.); vP = vec3(0.); vG = 0.; }
// bu noktada ot biter mi (0..1): yol, kaya, su kenarı ve dik yamaçta bitmez
float biter(vec2 p, vec4 a, vec4 a2){ vec2 n = a.xy * 2. - 1.; return (1. - smoothstep(.10, .38, a2.x)) * (1. - smoothstep(.22, .50, a2.z)) * (1. - smoothstep(.1, .4, a2.w)) * smoothstep(.30, .17, 1. - sqrt(max(0., 1. - dot(n, n)))); }
vec2 esinti(vec2 p){ float d = gur(p * .07 + uZaman * vec2(.55, .30)); return vec2(.85, .40) * (d * d * 1.5 + .10 + .10 * sin(uZaman * 2.3 + p.x * .8 + p.y * .6)); }
vec3 isikla(vec4 a, vec4 b, float t){ return uAyRenk * (a.z * (.55 + .45 * t)) + kar3(uGok3, b) * a.w * (.50 + .50 * t); }
`;
  O.kur = () => {
    const bos = new T.BufferAttribute(new Float32Array(1900 * 5), 1), karo = (g, n) => { const t = new T.InstancedBufferAttribute(new Float32Array(n * 2), 2); t.setUsage(T.DynamicDrawUsage); g.setAttribute('aT', t); g.instanceCount = 0; return t; };
    O.kat = KAT.map(s => {
      const [boy, yak, uzak, adet, en, ks] = s, g = new T.InstancedBufferGeometry(); g.setAttribute('aBos', bos); const ix = []; for (let i = 0; i < adet; i++) ks === 5 ? ix.push(i * 5, i * 5 + 1, i * 5 + 2, i * 5 + 2, i * 5 + 1, i * 5 + 3, i * 5 + 2, i * 5 + 3, i * 5 + 4) : ix.push(i * 3, i * 3 + 1, i * 3 + 2); g.setIndex(new T.BufferAttribute(new Uint16Array(ix), 1)); const t = karo(g, 90);
      const m = KD.C.malzeme(ORT + `void main(){ int y = gl_VertexID / ${ks}, k = gl_VertexID - y * ${ks}; float fy = float(y); vec2 s = aT * .1371 + vec2(fy * .7131, fy * .3917); vec4 r = vec4(h2(s), h2(s + 3.7), h2(s + 9.1), h2(s + 5.3)); vec2 p = aT + r.xy * uKaro; float d = distance(p, uGoz.xz);
  vec4 a2 = textureLod(uArazi2, dunyaUV(p), 0.), a = textureLod(uArazi, dunyaUV(p), 0.); float kume = gur(p * .21) * .55 + gur(p * .7 + 4.) * .45; float gor = biter(p, a, a2) * smoothstep(uKat.y, uKat.y * .80, d - r.z * 2.) * smoothstep(uKat.x, uKat.x + 2.5 * step(.1, uKat.x), d + r.w * 1.5) * smoothstep(.10, .34, kume + .16 * r.z); if (gor < .04) { yok(); return; }
  float yy = yukseklik(p); ex(vec3(p.x, yy, p.y)); vec4 b = bolge(p); float boy = mix(.16, .50, r.w * r.w * .55 + kume * .55) * (1. + .22 * b.y) * mix(1., .75, a2.y) * mix(1., .38, smoothstep(.02, .065, a2.x)) * gor, en = (.011 + .010 * r.z) * uKat.z * (.7 + .5 * boy);
  float t = ${ks === 5 ? 'k == 4 ? 1. : k >= 2 ? .52 : 0.' : 'k == 2 ? 1. : 0.'}, yan = ${ks === 5 ? 'k == 4 ? 0. : (k == 0 || k == 2) ? -1. : 1.' : 'k == 2 ? 0. : k == 0 ? -1. : 1.'}; float an = r.z * 6.2831; vec2 dir = vec2(cos(an), sin(an)), to = normalize(uGoz.xz - p + .001), sag = normalize(mix(vec2(-dir.y, dir.x), vec2(-to.y, to.x), .72)); vec2 eg = dir * (.18 + .30 * r.x) + esinti(p) * .55;
  for (int i = 0; i < 8; i++) { vec2 q = p - uIt[i].xy; float m = length(q), f = max(0., 1. - m / max(uIt[i].z, .01)) * uIt[i].w; eg += q / max(m, .05) * f * 1.7; boy *= 1. - f * .45; }
  vec3 q = vec3(p.x, yy - .02 + boy * t * (1. - .16 * min(dot(eg, eg), 3.)), p.y); q.xz += eg * boy * t * t + sag * yan * en * ${ks === 5 ? '(k >= 2 ? .80 : 1.)' : '1.'};
  vec3 kok = otRenk(p, b), uc = kok * (1.35 + 1.0 * r.x) + kar3(vec3[3](vec3(.03, .03, .05), vec3(.10, .012, .02), vec3(.03, .10, .07)), b) * r.x; vec3 v = normalize(q - uGoz); float ark = pow(max(dot(v, uAyYon) * .5 + .5, 0.), 4.) * .55;
  vec3 c = mix(kok * .42, uc * 1.12, t * t * .7 + t * .3) * (isikla(a, b, t) + uAyRenk * ark * t * a.z); c += (b.x > b.y ? vec3(1., .12, .16) : vec3(.30, .95, 1.)) * b.z * b.z * t * .7; vP = q; vC = c; vG = b.z * b.z * t * .5; gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.); }`, `in vec3 vC, vP; in float vG; void main(){ vec3 c = vC * (.46 + .54 * karGolge(vP) * dunyaGolge(vP, 1.)); bitir(sisle(c, vP, bolge(vP.xz)), vG); }`, { uniforms: { uKat: { value: new T.Vector4(yak, uzak, en, 0) }, uKaro: { value: boy }, uIt: KD.U.uIt }, ayar: { side: T.DoubleSide } });
      const me = new T.Mesh(g, m); me.frustumCulled = false; me.renderOrder = 20; KD.C.sahne.add(me); return { g, t, me, m, boy, yak, uzak, adet, uc: ks === 5 ? 9 : 3, enc: 90 };
    });
    { // çiçekler: beş taç yaprağı, yaprak başına uçurtma biçiminde iki üçgen
      const [boy, yak, uzak, adet] = CICEK, g = new T.InstancedBufferGeometry(), ix = []; g.setAttribute('aBos', bos); for (let i = 0; i < adet; i++) for (let j = 0; j < 5; j++) { const o = (i * 5 + j) * 4; ix.push(o, o + 1, o + 2, o, o + 2, o + 3); } g.setIndex(new T.BufferAttribute(new Uint16Array(ix), 1)); const t = karo(g, 90);
      const m = KD.C.malzeme(ORT + `void main(){ int y = gl_VertexID / 20, pt = (gl_VertexID - y * 20) / 4, k = gl_VertexID - y * 20 - pt * 4; float fy = float(y); vec2 s = aT * .0917 + vec2(fy * .531, fy * .817) + 40.; vec4 r = vec4(h2(s), h2(s + 2.7), h2(s + 6.1), h2(s + 8.3)); vec2 kc = vec2(h2(s.yx + floor(fy / 5.)), h2(s.xy * 1.3 + floor(fy / 5.) + 4.)); vec2 p = aT + mix(r.xy, fract(kc + (r.xy - .5) * .22), .7) * uKaro; float d = distance(p, uGoz.xz);
  vec4 a2 = textureLod(uArazi2, dunyaUV(p), 0.), a = textureLod(uArazi, dunyaUV(p), 0.); float yy = yukseklik(p); ex(vec3(p.x, yy, p.y)); vec4 b = bolge(p); float gor = biter(p, a, a2) * (1. - .6 * a2.y) * smoothstep(uKat.y, uKat.y - 6., d) * smoothstep(.35, .75, max(b.x, b.y)); if (gor < .05 || r.w > .86) { yok(); return; }
  float gul = step(b.y, b.x), ac = (float(pt) + r.z) * 1.25664 , boy = (.24 + .30 * r.w) * gor, R = mix(.055, .046, gul) * (.8 + .5 * r.z) * gor * (1. + d * .022); vec2 eg = esinti(p) * .30; for (int i = 0; i < 8; i++) { vec2 q = p - uIt[i].xy; float m = length(q), f = max(0., 1. - m / max(uIt[i].z, .01)) * uIt[i].w; eg += q / max(m, .05) * f * 1.4; boy *= 1. - f * .5; }
  vec3 z = normalize(vec3(eg.x * .5, 1., eg.y * .5) + vec3(uGoz.x - p.x, 0., uGoz.z - p.y) / max(d, .5) * .75), x = normalize(cross(z, vec3(.3, .1, 1.))), w = cross(z, x); float uz = k == 0 ? 0. : k == 2 ? 1. : .58, yn = k == 1 ? -1. : k == 3 ? 1. : 0.; float ca = cos(ac), sa = sin(ac), g2 = mix(.46, .62, gul); vec2 yl = vec2(ca, sa) * uz * R + vec2(-sa, ca) * yn * g2 * R; vec3 q = vec3(p.x, yy + boy, p.y); q.xz += eg * boy; q += x * yl.x + w * yl.y + z * R * mix(.18 * uz, .75 * uz * uz - .15 + (mod(float(pt), 2.) * .25), gul);
  vec3 tac = mix(vec3(.80, .92, .95), vec3(.80, .020, .045), gul), ic = mix(vec3(.75, .70, .30), vec3(.16, .002, .012), gul); vec3 c = mix(ic, tac, smoothstep(0., .62, uz)) * (isikla(a, b, 1.) + .18) * (yn == 0. ? 1. : .84); vP = q; vC = c; vG = (.10 + .22 * (1. - gul)) * uz; gl_Position = projectionMatrix * viewMatrix * vec4(q, 1.); }`, `in vec3 vC, vP; in float vG; void main(){ vec3 c = vC * (.55 + .45 * karGolge(vP) * dunyaGolge(vP, 1.)); bitir(sisle(c, vP, bolge(vP.xz)), vG); }`, { uniforms: { uKat: { value: new T.Vector4(yak, uzak, 1, 0) }, uKaro: { value: boy }, uIt: KD.U.uIt }, ayar: { side: T.DoubleSide } });
      const me = new T.Mesh(g, m); me.frustumCulled = false; me.renderOrder = 19; KD.C.sahne.add(me); O.kat.push({ g, t, me, m, boy, yak, uzak, adet, uc: 30, enc: 90 });
    }
  };
  const kutu = new T.Box3();
  O.guncelle = kam => {
    const x0 = kam.position.x, z0 = kam.position.z, mn = O.menzil;
    for (const k of O.kat) { const B = k.boy, R = k.uzak * mn; let n = 0; k.m.uniforms.uKat.value.y = R; if (O.yakinYok && k === O.kat[0]) { k.g.instanceCount = 0; k.me.visible = false; continue; } const yak = O.yakinYok && k === O.kat[1] ? 0 : k.yak; k.m.uniforms.uKat.value.x = yak;
      if (O.yogun > 0) for (let j = Math.floor((z0 - R) / B); j <= Math.floor((z0 + R) / B); j++) for (let i = Math.floor((x0 - R) / B); i <= Math.floor((x0 + R) / B); i++) { const x = i * B, z = j * B, dx = Math.max(x - x0, 0, x0 - x - B), dz = Math.max(z - z0, 0, z0 - z - B); if (dx * dx + dz * dz > R * R) continue; const ux = Math.max(Math.abs(x - x0), Math.abs(x + B - x0)), uz = Math.max(Math.abs(z - z0), Math.abs(z + B - z0)); if (ux * ux + uz * uz < yak * yak) continue; const y = KD.Arazi.y(x + B / 2, z + B / 2); kutu.min.set(x - 0.5, y - 1.2 * B * 0.5, z - 0.5); kutu.max.set(x + B + 0.5, y + 1 + B * 0.6, z + B + 0.5); if (!KD.Arazi.kirp.intersectsBox(kutu) || n >= k.enc) continue; k.t.array[n * 2] = x; k.t.array[n * 2 + 1] = z; n++; }
      k.g.instanceCount = n; k.me.visible = n > 0; if (n) k.t.needsUpdate = true; k.g.setDrawRange(0, Math.round(k.adet * Math.min(1, O.yogun)) * k.uc); }
  };
})(window.KD);
