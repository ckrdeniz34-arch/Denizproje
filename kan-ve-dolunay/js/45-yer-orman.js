/* Orman: vadinin bütün ağaçları, çalıları, sazları ve kayaları. İki parça:
   1) Uzak ağaçlar: yakındaki ağaç gerçek modeldir (26-app.js), uzaktakiler aynı modelin resmidir. Hepsi tek çizimde, işlemciye yük olmadan çizilir (orman.png).
   2) Yerleşim: titretilmiş ızgara + yoğunluk işlevi. Yola, suya, taş meydanlarına, köylere ve ay manzaralarının önüne ağaç dikilmez. */
(function (KD) {
  'use strict';
  const T = THREE, M = KD.M, O = KD.Orman = { liste: [], uzaklik: 26 };
  /* resimler (om_firin.cjs yazar): model, atlastaki yeri, dünyadaki eni, boyu, alt kotu */
  const RESIM = /*RESIM*/[{ ad: 'dev_cam', kare: [0, 0, 0.28125, 0.49805], boy: [15.484, 27.419, -0.4] }, { ad: 'dev_cam', kare: [0.28125, 0, 0.25488, 0.49805], boy: [14.032, 27.419, -0.4] }, { ad: 'cam2', kare: [0.53613, 0, 0.14062, 0.375], boy: [6.857, 18.286, -0.4] }, { ad: 'cam2', kare: [0.67676, 0, 0.1377, 0.375], boy: [6.714, 18.286, -0.4] }, { ad: 'cam', kare: [0.81445, 0, 0.17383, 0.34961], boy: [8.091, 16.273, -0.4] }, { ad: 'cam', kare: [0, 0.49805, 0.1709, 0.34961], boy: [7.955, 16.273, -0.4] }, { ad: 'selvi', kare: [0.1709, 0.49805, 0.0625, 0.26855], boy: [2.909, 12.5, -0.4] }, { ad: 'cinar', kare: [0.2334, 0.49805, 0.25684, 0.25977], boy: [11.955, 12.091, -0.4] }, { ad: 'cinar', kare: [0.49023, 0.49805, 0.2168, 0.25977], boy: [10.091, 12.091, -0.4] }, { ad: 'sogut', kare: [0.70703, 0.49805, 0.19141, 0.16699], boy: [8.909, 7.773, -0.4] }]/*SON*/;
  const TUR = {}; RESIM.forEach((r, i) => (TUR[r.ad] = TUR[r.ad] || []).push(i));
  const resim = KD.Y.resim('veri/orman.png');
  // ---- uzak ağaçlar ----
  // ağaç koy: yakın model (çarpışmasıyla) + uzak resim. Başka yerleşim dosyaları da kullanabilir
  O.agac = (ad, x, z, yon, k, ton, dy) => { const o = KD.Varlik.koy(ad, x, z, yon, k, ton, dy); if (TUR[ad]) O.liste.push({ ad, x, y: o.y, z, k, ton: ton || 1, no: TUR[ad][O.liste.length % TUR[ad].length], ay: yon % 1 < 0.5 ? -1 : 1, yak: 1 }); return o; };
  // yalnız resim: kimsenin yanına varamadığı dağ yamaçları için
  O.resimAgac = (ad, x, y, z, k, ton, ay) => { O.liste.push({ ad, x, y, z, k, ton, no: TUR[ad][O.liste.length % TUR[ad].length], ay, yak: 0 }); };
  const N = Math.max(1, RESIM.length), VS = `in vec2 aQ; in vec4 iP, iT; uniform mat4 projectionMatrix, viewMatrix; uniform vec4 uKare[${N}], uBoy[${N}], uTur[${N}], uPayT[${N}];
out vec2 vUv, vQ; out vec3 vP; flat out vec4 vT; flat out vec4 vB; flat out vec3 vSag, vGoz; flat out float vAy;
void main(){ int r = int(iT.x + .5); vec4 k = uKare[r], by = uBoy[r], tr = uTur[r]; float s = iP.w, d = max(0., distance(uGoz, iP.xyz + vec3(0., tr.x * s, 0.)) - tr.y * s), gor = iT.w > .5 ? clamp((d - tr.z + 6.) / 5.5, 0., 1.) : 1.;
  if (gor <= 0.) { gl_Position = vec4(0., 0., 3., 1.); vUv = vQ = vec2(0.); vP = vSag = vGoz = vec3(0.); vT = vB = vec4(0.); vAy = 0.; return; }
  vec3 c = uGoz - iP.xyz; float ya = max(length(c.xz), .01); vec2 y2 = c.xz / ya; vSag = vec3(y2.y, 0., -y2.x); vGoz = vec3(y2.x, 0., y2.y); vec3 ust = normalize(vec3(0., 1., 0.) - vGoz * clamp(c.y / ya, -.1, 1.2) * .42); float t = uZaman * .9 + iP.x * .21 + iP.z * .17;
  vec3 q = iP.xyz + (vSag * aQ.x * by.x * .5 + ust * (by.z + by.y * aQ.y)) * s; q += vSag * (sin(t) + .4 * sin(t * 2.3)) * .10 * aQ.y * aQ.y * s; vec4 c0 = projectionMatrix * viewMatrix * vec4(q, 1.); gEx = c0.x / max(c0.w, .01) * .5 + .5; gEy = c0.y / max(c0.w, .01) * .5 + .5;
  vB = bolge(iP.xz); vP = q; vQ = aQ; vUv = vec2(k.x + k.z * (aQ.x * iT.y * .5 + .5), k.y + k.w * (1. - aQ.y)); vT = vec4(gor, dot(vB.xyw, uPayT[r].xyz), iT.z, uPayT[r].w); vAy = textureLod(uArazi, dunyaUV(iP.xz), 0.).z; gl_Position = c0; }`,
    FS = `in vec2 vUv, vQ; in vec3 vP; flat in vec4 vT; flat in vec4 vB; flat in vec3 vSag, vGoz; flat in float vAy; uniform sampler2D uRes; uniform vec3 uYprA[3], uYprB[3];
void main(){ if (vT.x < fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))))) discard; vec3 t = texture(uRes, vUv).rgb; vec2 px = vUv * 1024., dx = dFdx(px), dy = dFdy(px); float mip = max(0., .5 * log2(max(dot(dx, dx), dot(dy, dy)) + 1e-6)), k = 1. + mip * .28; vec4 b = vB; float pay = vT.y, nq = pay > .92 ? 2. : .10 + .68 * pay; bool yap = t.g * k > .42 && (nq > 1. || gur(vUv * 78.) < nq); if (!yap && t.b * (1. + mip * .16) < .33) discard;
  float x = vQ.x, y = (vQ.y - vT.w) * 1.7; vec3 v = normalize(uGoz - vP), n = normalize(vSag * x * 1.1 + vec3(0., y + .25, 0.) + vGoz * sqrt(max(.05, 1. - x * x * .8))); float nl = dot(n, uAyYon) * .5 + .5, ark = pow(max(dot(-v, uAyYon) * .5 + .5, 0.), 3.), isik = mix(.35, 1., vAy); vec3 ort = mix(kar3(uYer3, b), kar3(uGok3, b), n.y * .5 + .5), c;
  if (yap) { float m = t.r, tn = (.44 + .34 * m) * vT.z, gol = smoothstep(.18, .78, nl * .75 + m * .55 + y * .10) * isik; vec3 al = mix(kar3(uYprA, b), kar3(uYprB, b), min(m * 1.2, 1.2)) * tn * 1.6; c = al * (uAyRenk * gol * (nl * nl * .95 + ark * .55) + ort * (.45 + .5 * m)); c += (b.x > b.y ? vec3(1., .10, .14) : vec3(.25, .95, 1.)) * b.z * b.z * (.3 + m) * .8; }
  else { float m = clamp(t.b * k * 2. - 1., 0., 1.); vec3 al = vec3(.058, .042, .033) * (.25 + 1.1 * m) * vT.z * (vec3(1.) * b.w + vec3(1.05, .80, .84) * b.x + vec3(.90, 1., 1.05) * b.y); c = al * (uAyRenk * isik * (.35 + .75 * max(0., nl * 1.4 - .4)) + ort * .8); }
  bitir(sisle(c, vP, b), b.z * b.z * .4); }`;
  // yaprağın kalma payı (vampir, kurt, sahipsiz) ve tacın ortası (boya oranla)
  const PAY = { dev_cam: [.13, 1.1, .8, .66], cam: [.12, 1.1, .8, .45], cam2: [.12, 1.1, .8, .45], cinar: [.10, 1.1, .75, .62], sogut: [.16, 1.1, .8, .6], selvi: [1, 1.1, 1, .5] };
  O.kur = img => {
    const Y = KD.Yapi.modeller, g = new T.InstancedBufferGeometry(), n = O.liste.length, a = new Float32Array(n * 8), V4 = f => RESIM.map(r => new T.Vector4(...f(r))); g.setAttribute('aQ', new T.BufferAttribute(new Float32Array([-1, 0, 1, 0, 1, 1, -1, 1]), 2)); g.setIndex([0, 1, 2, 0, 2, 3]);
    O.liste.forEach((o, i) => a.set([o.x, o.y, o.z, o.k, o.no, o.ay, o.ton, o.yak], i * 8)); const b = new T.InstancedInterleavedBuffer(a, 8, 1); g.setAttribute('iP', new T.InterleavedBufferAttribute(b, 4, 0)); g.setAttribute('iT', new T.InterleavedBufferAttribute(b, 4, 4)); g.instanceCount = n;
    const tur = V4(r => { const m = Y[r.ad]; return m ? [(m.y0 + m.y1) / 2, Math.hypot(m.r, (m.y1 - m.y0) / 2), O.uzaklik, 0] : [8, 9, O.uzaklik, 0]; }), m = KD.C.malzeme(VS, FS, { uniforms: Object.assign({ uRes: { value: KD.C.doku(img, { anisotropy: 2 }) }, uKare: { value: V4(r => r.kare) }, uBoy: { value: V4(r => [...r.boy, 0]) }, uTur: { value: tur }, uPayT: { value: V4(r => PAY[r.ad]) } }, { uYprA: KD.Yapi.yuni.uYprA, uYprB: KD.Yapi.yuni.uYprB }), ayar: { side: T.DoubleSide } });
    // yakın modelin çizim uzaklığı kalite ayarıyla değişirse resimler de ona uyar
    const me = O.mesh = new T.Mesh(g, m); me.frustumCulled = false; me.renderOrder = 42; me.onBeforeRender = () => { for (let i = 0; i < RESIM.length; i++) { const y = Y[RESIM[i].ad]; if (y) tur[i].z = y.o.uzak; } }; KD.C.sahne.add(me); return me;
  };
})(window.KD);
