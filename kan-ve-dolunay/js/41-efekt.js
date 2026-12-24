/* Efekt: parlayan, uçan, patlayan ve yere çizilen her şey. Oynanış olayları (KD.yay) dinler, listeleri (işaret, mermi, lamba...) okur, hiçbir şeye karar vermez.
   Bölümler: 1 ortak gölgelendirici  2 parçacık (tek çizim, hareket ekran kartında)  3 yer işaretleri (araziye serili)  4 şeritler (ışın, zincir, kan, pençe, nişan)
   5 kılıç ve pençe izi  6 kan kılıcı  7 yarasalar  8 katı parçalar (diken, taş, mızrak)  9 alevler  10 kubbe, fetih perdesi, kan kanatları, hayaletler  11 olaylar  12 her kare.
   Saydam her şey ön çarpımlı yazar: renk = kendi + arkadaki * (1 - örtü). Saydamlık kanalına örtünün karesi eklenir: parlak çekirdek ışır, seyrek duman ışımaz. */
(function (KD) {
  'use strict';
  const T = THREE, M = KD.M, U = KD.U, O = KD.O, D = KD.Dovus, B = KD.B, PI = Math.PI, TAU = PI * 2, rs = Math.random, E = KD.Efekt = { acik: true, yogun: 1 }, V3 = (x, y, z) => new T.Vector3(x, y, z);
  const ar = (a, b) => a + (b - a) * rs(), sac = a => (rs() * 2 - 1) * a, RN = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255]; };
  let t = 0, tg = 0; // t: dünya zamanı (yavaşlar), tg: gerçek zaman

  // ==== 1 ortak ====
  const GV = `uniform mat4 projectionMatrix, viewMatrix;
vec3 eTon(vec3 c){ c *= uPoz; c = c * (2.51 * c + .03) / (c * (2.43 * c + .59) + .14); return pow(clamp(c, 0., 1.), vec3(1. / 2.2)); }
// noktadaki sis: rgb ekran rengi, a payı
vec4 eSis(vec3 p, vec4 b){ vec3 d = p - uGoz; float L = length(d); vec3 k = d / max(L, .001); float e = exp(-max(uGoz.y - uSis.z, -8.) / uSis.w), t = d.y / uSis.w, g = abs(t) < .002 ? 1. - t * .5 : (1. - exp(-t)) / t, a = max(dot(k, normalize(vec3(uAyYon.x, .22, uAyYon.z))), 0.); vec3 c = gokRenk(normalize(vec3(k.x, max(k.y, 0.) * .6 + .012, k.z)), kanPay()); c = mix(c, kar3(uSis3, b), .55 * (1. - b.w)) + uAyRenk * (pow(a, 6.) * .05); return vec4(eTon(c), clamp(1. - exp(-(uSis.x * L + uSis.y * e * g * L)), 0., 1.)); }
void ex(vec4 c){ gEx = c.x / max(c.w, .01) * .5 + .5; gEy = c.y / max(c.w, .01) * .5 + .5; }
void yok(){ gl_Position = vec4(0., 0., 3., 1.); }
`;
  // saydam malzeme: tek harman, parlaklık = örtü kareyle
  const saydam = (vs, fs, un, ek) => { const m = KD.C.malzeme(GV + vs, fs, { uniforms: un, ayar: Object.assign({ transparent: true, depthWrite: false, side: T.DoubleSide }, ek) }); m.forceSinglePass = true; m.blending = T.CustomBlending; m.blendEquation = T.AddEquation; m.blendSrc = T.OneFactor; m.blendDst = T.OneMinusSrcAlphaFactor; m.blendSrcAlpha = T.SrcAlphaFactor; m.blendDstAlpha = T.OneMinusSrcAlphaFactor; return m; };
  const koy = (g, m, sira) => { const me = new T.Mesh(g, m); me.frustumCulled = false; me.renderOrder = sira; me.visible = false; KD.C.sahne.add(me); return me; };
  // örnek tamponu: adlar 4'lü float; kirli aralığı gönderir
  const tampon = (g, n, adlar, tur) => { const k = adlar.length * 4, b = new T.InstancedInterleavedBuffer(tur === 'u' ? new Uint8Array(n * k) : new Float32Array(n * k), k, 1); b.setUsage(T.DynamicDrawUsage); adlar.forEach((a, i) => g.setAttribute(a, new T.InterleavedBufferAttribute(b, 4, i * 4, tur === 'u'))); b.k = k; return b; };
  const gonder = (b, i0, i1) => { b.clearUpdateRanges(); b.addUpdateRange(i0 * b.k, (i1 - i0) * b.k); b.needsUpdate = true; };
  const kare = () => { const g = new T.InstancedBufferGeometry(); g.setAttribute('aBos', new T.BufferAttribute(new Float32Array(4), 1)); g.setIndex([0, 1, 2, 0, 2, 3]); return g; };
  const izgara = (n, m, ad) => { const g = new T.InstancedBufferGeometry(), p = [], ix = []; for (let j = 0; j <= m; j++) for (let i = 0; i <= n; i++) p.push(i / n, j / m); for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = j * (n + 1) + i, b = a + n + 1; ix.push(a, b, a + 1, a + 1, b, b + 1); } g.setAttribute(ad || 'aG', new T.BufferAttribute(new Float32Array(p), 2)); g.setIndex(ix); return g; };
  const uHdf = { value: [V3(0, -99, 0), V3(0, -99, 0), V3(0, -99, 0), V3(0, -99, 0)] }, uEk = { value: new T.Vector4(340, 0.4, 0, 0) }, uAtlas = { value: null }; // hedefler: 0 kahramanın göğsü, 1 taş, 2 kahramanın sağ eli, 3 boş

  // ==== 2 parçacık ====
  const PN = 448, HV = 56, CC = 32, AN = PN - HV - CC; let pA, pR, pMesh, pi = 0, ci = 0, k0 = 1e9, k1 = -1;
  const HUC = { duman: 0, serit: 1, pence: 2, halka: 3, yaprak: 4, yarasa: 5, guve: 7, kor: 8, damla: 9, isaret: 10, yildiz: 11, catlak: 12, sicra: 13, kurk: 14, huzme: 15 };
  const PVS = `in float aBos; in vec4 iA, iB, iC, iD, iE, iF, iR, iS; uniform vec3 uHdf[4]; uniform vec4 uEk;
out vec2 vU, vL; out vec4 vR; out vec3 vK; flat out int vO;
const vec2 HK[16] = vec2[16](vec2(-1., 0.), vec2(.9, 0.), vec2(.95, 0.), vec2(.7, 0.), vec2(.42, 1.), vec2(.3, .7), vec2(.3, .7), vec2(.8, .8), vec2(.95, 0.), vec2(.7, 1.), vec2(.7, 0.), vec2(1., 0.), vec2(.9, 0.), vec2(.7, .5), vec2(.6, 1.), vec2(.5, 0.));
vec3 kon(float y, float t, int hr){ vec3 kv = iC.z * vec3(sin(y * 2.1 + iD.z * 13. + iA.x), sin(y * 1.7 + iD.z * 3.) * .6, cos(y * 2.4 + iD.z * 9. + iA.y * 5.));
  if (hr == 0) { float k = max(iC.y, .02), s = (1. - exp(-k * y)) / k; return iA.xyz + iB.xyz * s - vec3(0., iC.x * (y - s) / k, 0.) + kv * min(y * 1.4, 1.); }
  vec3 h = iF.w > -.5 ? uHdf[int(iF.w + .5)] : iF.xyz; if (hr == 1) { vec3 q = iA.xyz + iB.xyz * (1. - exp(-3. * y)) / 3.; return mix(q, h, t * t * (1.7 - .7 * t)) + kv * sin(3.1416 * t); }
  float r = mix(iA.x, iB.x, 1. - (1. - t) * (1. - t)), a = iA.z + iB.z * y; return h + vec3(cos(a) * r, mix(iA.y, iB.y, t), sin(a) * r) + kv * .3; }
void main(){ int kp = int(iC.w + .5), hr = kp & 3, dr = (kp >> 2) & 3; vO = kp >> 4; vec2 c = vec2(gl_VertexID == 1 || gl_VertexID == 2 ? 1. : -1., gl_VertexID > 1 ? 1. : -1.); vL = c; float y = uZaman - iA.w, t = y / iB.w, boy, hu = iE.x, D = iE.z; vec3 p, hz = vec3(0., 1., 0.); vec4 R, b;
  if (hr == 3) { // hava: kameranın çevresine sarılı; toprağın sahibine göre yaprak ve kül ya da ateş böceği ve tohum
    if (iR.a < .01) { yok(); return; } float ty = iA.w, ty2 = fract(ty * 7.31), R0 = 11.; vec2 m = uGoz.xz - vec2(viewMatrix[0][2], viewMatrix[2][2]) * 8.; vec2 su = vec2(.55, .24) * uZaman * (.5 + ty); p.xz = m + (fract(iA.xy + (su - m) / (2. * R0)) - .5) * 2. * R0; b = bolge(p.xz); float yer = max(yukseklik(p.xz), uGoz.y - 7.), pay = max(b.x, b.y); bool kurt = b.y > b.x, ana = ty < .6; y = uZaman; D = .9; dr = 3; hu = 4.; R = vec4(1.);
    if (pay < .3) { hu = 8.; dr = 0; boy = .055; D = .2; p.y = yer + .3 + 3.2 * iA.z; R = vec4(.66, .65, .72, .5 * (1. - pay / .3)); }
    else if (!kurt) { float dus = fract(iA.z + uZaman * (ana ? .075 : .045) * (.7 + .6 * ty2)); p.y = yer + 5.6 * (1. - dus) - .1; p.xz += .5 * vec2(sin(y * 1.3 + ty * 40.), cos(y * 1.1 + ty * 70.)); boy = ana ? .040 + .032 * ty2 : .022 + .014 * ty2; R = vec4(ana ? mix(vec3(1., .23, .34), vec3(.74, .09, .20), ty2) : vec3(.25, .16, .20), smoothstep(0., .10, dus) * smoothstep(1., .94, dus) * smoothstep(.3, .6, pay)); }
    else if (ana) { hu = 8.; dr = 0; D = .30; p.xz += .8 * vec2(sin(y * .61 + ty * 40.), cos(y * .53 + ty * 70.)) + .25 * vec2(sin(y * 1.9 + ty * 9.), cos(y * 2.3 + ty * 5.)); p.y = yer + .35 + 1.9 * iA.z * iA.z + .35 * sin(y * .8 + ty * 60.); vec2 k = p.xz - uHdf[0].xz; float kl = length(k); p.xz += k / max(kl, .1) * max(0., 1.2 - kl) * step(abs(p.y - uHdf[0].y), 1.6); float g = .5 + .5 * sin(y * (1.1 + ty2) + ty * 90.); boy = .15 + .05 * ty2; R = vec4(.90, 1., .52, (.12 + .88 * g * g) * smoothstep(.3, .6, pay)); }
    else { hu = 11.; dr = 0; D = .25; p.y = yer + .4 + 3.4 * iA.z + .3 * sin(y * .7 + ty * 60.); boy = .060; R = vec4(.87, .97, 1., .75 * smoothstep(.3, .6, pay)); }
    vec2 kn = abs(p.xz - m); R.a *= smoothstep(R0, R0 * .78, max(kn.x, kn.y)) * iR.a; hz = vec3(0.); }
  else { if (t < 0. || t >= 1.) { yok(); return; } p = kon(y, t, hr); if (dr == 1) hz = kon(y + .02, t + .02 / iB.w, hr) - p; boy = mix(iD.x, iD.y, 1. - (1. - t) * (1. - t)); R = mix(iR, iS, t); R.a *= smoothstep(0., iE.w + .0001, t) * smoothstep(1., .60, t); b = bolge(p.xz); if (vO == 1) boy *= t < .05 ? t * 20. * (1. + .5 * sin(t * 62.8)) : 1.; }
  vec4 e = viewMatrix * vec4(p, 1.); float uz = -e.z, px = boy * uEk.x * projectionMatrix[1][1] / max(uz, .1), kc = max(1., 2.4 / max(px, .01)); if (uz < .2) { yok(); return; } boy *= kc; R.a /= kc; if (px > uEk.y * uEk.x) boy *= uEk.y * uEk.x / px;
  R.a *= smoothstep(.35 + boy * .4, 1.3 + boy * 1.2, uz); vec4 q; float an = iD.z + iD.w * y, sa = sin(an), ca = cos(an), is = 1.; if (vO == 2) c.x *= .22 + .78 * abs(cos(y * 21. + iD.z * 9.));
  if (dr == 3) { float be = iD.z * 1.7 + iD.w * .71 * y + iA.x * 3.; if (hr == 3) { an = iA.w * 60. + y * (1. + 2. * iA.w); sa = sin(an); ca = cos(an); be = iA.w * 90. + y * 1.7; } float cb = cos(be), sb = sin(be); vec3 e1 = vec3(ca, sa * cb, sa * sb), e2 = vec3(-sa, ca * cb, ca * sb), n = vec3(0., -sb, cb); is = .72 + .55 * abs(dot(n, uAyYon)); e = viewMatrix * vec4(p + (e1 * c.x + e2 * c.y) * boy, 1.); }
  else if (dr == 2) { p.xz += vec2(ca * c.x - sa * c.y, sa * c.x + ca * c.y) * boy; e = viewMatrix * vec4(p, 1.); }
  else if (dr == 1) { vec2 h = (viewMatrix * vec4(hz, 0.)).xy; float l = length(h); h = l > 1e-5 ? h / l : vec2(1., 0.); e.xy += h * c.x * boy * iE.y + vec2(-h.y, h.x) * c.y * boy; }
  else { vec2 k = c * vec2(iE.y, 1.) * boy; if (hr == 3) k = c * boy; e.xy += vec2(ca * k.x - sa * k.y, sa * k.x + ca * k.y); }
  q = projectionMatrix * e; ex(q); vec4 s = eSis(p, b); vR = vec4(R.rgb * is * (1. - s.a) + s.rgb * s.a * D, R.a); int h = int(hu + .5); vK = vec3(HK[h], D); vU = (vec2(float(h & 3), float(h >> 2)) + vec2(vL.x, -vL.y) * .5 + .5) / 4.; gl_Position = q; }`;
  const PFS = `in vec2 vU, vL; in vec4 vR; in vec3 vK; flat in int vO; uniform sampler2D uAtlas;
void main(){ vec3 t; if (vO == 1) { float r = length(vL), a = atan(vL.y, vL.x) * 5., k = .60 + .30 * cos(a); t = vec3(smoothstep(k + .10, k - .06, r), smoothstep(.36, .12, r), .30 + .55 * r + .22 * cos(a)); } else t = texture(uAtlas, vU).rgb;
  float s = t.r * vR.a; vec3 c = vR.rgb * (vK.x < 0. ? .58 + .80 * t.g : mix(1., .40 + 1.10 * t.b, vK.y)); c = mix(c, vec3(1.), t.g * max(vK.x, 0.)); cikti = vec4(c * s, s * vK.z); }`;
  // tip: bir parçacık türünün değişmeyen özellikleri. har 0 serbest 1 hedefe 2 yörünge; dur 0 kameraya dönük 1 hız boyunca 2 yatık 3 takla; oz 1 çiçek 2 kanat çırpan
  const tip = o => { o = Object.assign({ huc: 8, har: 0, dur: 0, oz: 0, g: 0, k: 0, kv: 0, om: [.5, .5], b0: [.1, .1], b1: null, don: [0, 0], uz: 1, ort: .5, bel: .04, r: [['#ffffff', '#ffffff']], a0: 1, a1: 1, toprak: 0 }, o); o.b1 = o.b1 || o.b0; o.r = o.r.map(q => RN(q[0]).concat(RN(q[1] || q[0]))); o.kip = o.har + o.dur * 4 + o.oz * 16; return o; };
  let HX = 0, HY = 0, HZ = 0, HN = -1; const TP = [120, 90, 100]; // sıradaki doğumların hedefi; toprak rengi
  const P = (q, x, y, z, vx, vy, vz, gec, kb) => { // q: tip, gec: gecikme (sn), kb: boy çarpanı
    let i; if (q.oz === 1) { i = HV + ci; ci = (ci + 1) % CC; } else { i = HV + CC + pi; pi = (pi + 1) % AN; } if (i < k0) k0 = i; if (i > k1) k1 = i; const a = pA.array, o = i * 24, c = pR.array, w = i * 8, r = q.r[q.r.length > 1 ? rs() * q.r.length | 0 : 0], s = kb || 1;
    a[o] = x; a[o + 1] = y; a[o + 2] = z; a[o + 3] = t + (gec || 0); a[o + 4] = vx; a[o + 5] = vy; a[o + 6] = vz; a[o + 7] = ar(q.om[0], q.om[1]); a[o + 8] = q.g; a[o + 9] = q.k; a[o + 10] = q.kv; a[o + 11] = q.kip; const m = rs(); a[o + 12] = (q.b0[0] + (q.b0[1] - q.b0[0]) * m) * s; a[o + 13] = (q.b1[0] + (q.b1[1] - q.b1[0]) * m) * s; a[o + 14] = q.aci === undefined ? rs() * TAU : q.aci; a[o + 15] = ar(q.don[0], q.don[1]); a[o + 16] = q.huc; a[o + 17] = q.uz; a[o + 18] = q.ort; a[o + 19] = q.bel; a[o + 20] = HX; a[o + 21] = HY; a[o + 22] = HZ; a[o + 23] = HN;
    if (q.toprak) { const u = .85 + .3 * rs(); for (let e = 0; e < 3; e++) { c[w + e] = Math.min(255, TP[e] * u); c[w + 4 + e] = Math.min(255, TP[e] * u * .9); } } else for (let e = 0; e < 3; e++) { c[w + e] = r[e]; c[w + 4 + e] = r[e + 3]; } c[w + 3] = q.a0 * 255; c[w + 7] = q.a1 * 255; };
  const hedefe = n => { HN = n; }, noktaya = (x, y, z) => { HX = x; HY = y; HZ = z; HN = -1; };
  const TOP = [[78, 74, 92], [133, 80, 90], [98, 132, 131]], pay = [0, 0]; const toprak = (x, z) => { KD.Bolge.pay(x, z, pay); const w = Math.max(0, 1 - pay[0] - pay[1]); for (let e = 0; e < 3; e++) TP[e] = TOP[0][e] * w + TOP[1][e] * pay[0] + TOP[2][e] * pay[1]; };
  const parcacikKur = () => { const g = kare(); pA = tampon(g, PN, ['iA', 'iB', 'iC', 'iD', 'iE', 'iF']); pR = tampon(g, PN, ['iR', 'iS'], 'u'); g.instanceCount = PN; pMesh = koy(g, saydam(PVS, PFS, { uHdf, uEk, uAtlas }), 76); pMesh.visible = true;
    const a = pA.array; for (let i = 0; i < PN; i++) { const o = i * 24; a[o + 3] = -99; a[o + 7] = .01; a[o + 23] = -1; if (i < HV) { a[o] = rs(); a[o + 1] = rs(); a[o + 2] = rs(); a[o + 3] = (i + rs() * .5) / HV; a[o + 11] = 3; a[o + 17] = 1; pR.array[i * 8 + 3] = 255; } } };
  E.havaPay = 1; // hava parçacıklarının payı (0..1)

  E.kur = async () => { uAtlas.value = KD.C.doku(await KD.Y.resim('veri/efekt.png'), { anisotropy: 2 }); parcacikKur(); };
  E.adim = (dt, w) => { t = U.uZaman.value; tg += dt; };
  E.ciz = (al, dt) => { t = U.uZaman.value; uEk.value.x = KD.C.ph * .5; uHdf.value[0].set(O.cx, O.cy + 1.15, O.cz); if (k1 >= 0) { gonder(pA, k0, k1 + 1); gonder(pR, k0, k1 + 1); k0 = 1e9; k1 = -1; } };
  E.P = P; E.tip = tip;
})(window.KD);
