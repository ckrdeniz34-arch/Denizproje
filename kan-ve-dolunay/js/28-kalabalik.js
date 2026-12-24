/* Kalabalık: aynı türden bütün savaşçılar tek çizimle. Kemik matrisleri işlemcide hesaplanıp bir dokuya yazılır, köşe gölgelendiricisi oradan okur. */
(function (KD) {
  'use strict';
  const T = THREE, K = KD.Kal = { turler: {}, birimler: [] }, KM = 64, SATIR = 72, EN = 16; // en çok kemik, satır (birim), örnek başına float
  K.kemik = new Float32Array(KM * 3 * 4 * SATIR);
  K.kur = () => { K.doku = KD.C.veriDoku(K.kemik, KM * 3, SATIR, T.RGBAFormat, T.FloatType, { minFilter: T.NearestFilter, magFilter: T.NearestFilter }); KD.U.uKemik = { value: K.doku }; };
  const VS = `in vec3 position; in vec3 aN; in vec2 uv; in uvec4 aKi; in vec4 aKw; in vec4 iP, iY, iR, iE; uniform mat4 projectionMatrix, viewMatrix; uniform highp sampler2D uKemik; uniform vec4 uKut;
out vec3 vP, vN, vL; out vec2 vUv; out vec4 vR; out vec4 vE;
void kem(uint b, int r, float w, inout vec4 A, inout vec4 B, inout vec4 C){ int x = int(b) * 3; A += texelFetch(uKemik, ivec2(x, r), 0) * w; B += texelFetch(uKemik, ivec2(x + 1, r), 0) * w; C += texelFetch(uKemik, ivec2(x + 2, r), 0) * w; }
void main(){ vec4 A = vec4(0.), B = A, C = A; int r = int(iY.z + .5); kem(aKi.x, r, aKw.x, A, B, C); if (aKw.y > 0.) kem(aKi.y, r, aKw.y, A, B, C); if (aKw.z > 0.) kem(aKi.z, r, aKw.z, A, B, C); if (aKw.w > 0.) kem(aKi.w, r, aKw.w, A, B, C);
  vec4 p = vec4(position * uKut.w + uKut.xyz, 1.); vL = p.xyz; vec3 q = vec3(dot(A, p), dot(B, p), dot(C, p)) * iP.w, n = vec3(dot(A.xyz, aN), dot(B.xyz, aN), dot(C.xyz, aN)); vec2 s = iY.xy;
  vP = vec3(q.x * s.y + q.z * s.x, q.y, q.z * s.y - q.x * s.x) + iP.xyz; vN = vec3(n.x * s.y + n.z * s.x, n.y, n.z * s.y - n.x * s.x); vUv = uv; vR = iR; vE = iE;`;
  const FS = `in vec3 vP, vN, vL; in vec2 vUv; in vec4 vR; in vec4 vE; uniform sampler2D uRenk, uNorm, uEk; uniform vec3 uKenar;
void main(){ vec2 t = vec2(vUv.x, 1. - vUv.y);
  float er = 0.; if (vE.x > .001) { float g = gur(vL.xy * 9. + vL.z * 7.) * .6 + gur(vL.zy * 23.) * .4; er = g - vE.x * 1.12; if (er < 0.) discard; }
  vec3 al = texture(uRenk, t).rgb; al *= al; vec3 nn = texture(uNorm, t).xyz, ek = texture(uEk, t).xyz; vec3 N = normalize(vN), q0 = dFdx(vP), q1 = dFdy(vP); vec2 s0 = dFdx(vUv), s1 = dFdy(vUv); vec3 Sx = q0 * s1.y - q1 * s0.y, Tx = q1 * s0.x - q0 * s1.x; float inv = inversesqrt(max(max(dot(Sx, Sx), dot(Tx, Tx)), 1e-12)); vec2 nm = nn.xy * 2. - 1.; vec3 n = normalize(Sx * inv * nm.x + Tx * inv * nm.y + N * sqrt(max(.05, 1. - dot(nm, nm)))); 
  vec4 b = bolge(vP.xz); vec3 v = normalize(uGoz - vP); Yuzey y; y.renk = al * vR.rgb; y.n = n; y.puruz = clamp(nn.z, .08, 1.); y.metal = ek.y; y.ao = ek.x; y.golge = dunyaGolge(vP + N * .12, vE.z) * karGolge(vP + N * .06); y.isima = al * ek.z * (5. + vE.y * 8.);
  vec3 c = aydinlat(y, vP, b); { vec3 dl = normalize(v + vec3(0., .55, 0.)); float dk = max(dot(n, dl), 0.); c += (y.renk * (1. - y.metal * .6) + .015) * uDolgu * dk * dk * ek.x; } float rim = pow(1. - max(dot(n, v), 0.), 3.2) * (.35 + .65 * max(0., dot(n, uAyYon) * .6 + .5)); c += (kar3(uGok3, b) * 1.4 + uAyRenk * .22) * rim * ek.x + uKenar * rim * vE.w; c = mix(c, vec3(2.6), vR.a); if (vE.x > .001) c += vec3(1.6, .16, .10) * smoothstep(.10, .0, er) * 2.;
  bitir(sisle(c, vP, b), ek.z * (.75 + vE.y) + vR.a * .5 + (vE.x > .001 ? smoothstep(.08, 0., er) : 0.)); }`;
  const parca = (buf, l) => { const g = new T.InstancedBufferGeometry(), A = (n, a, s, nr) => g.setAttribute(n, new T.BufferAttribute(a, s, nr)); A('position', new Uint16Array(buf, l.pos, l.v * 4).slice(), 4, true); A('aN', new Int8Array(buf, l.nor, l.v * 4).slice(), 4, true); A('uv', new Uint16Array(buf, l.uv, l.v * 2).slice(), 2, true); const ki = new T.BufferAttribute(new Uint8Array(buf, l.ki, l.v * 4).slice(), 4, false); ki.gpuType = T.IntType; g.setAttribute('aKi', ki); A('aKw', new Uint8Array(buf, l.kw, l.v * 4).slice(), 4, true); g.setIndex(new T.BufferAttribute(new Uint16Array(buf, l.ix, l.t * 3).slice(), 1)); return g; };
  const ornek = (g, n) => { const b = new T.InstancedInterleavedBuffer(new Float32Array(n * EN), EN, 1); b.setUsage(T.DynamicDrawUsage); ['iP', 'iY', 'iR', 'iE'].forEach((a, i) => g.setAttribute(a, new T.InterleavedBufferAttribute(b, 4, i * 4))); g.instanceCount = 0; return b; };
  // tür tanıt: model json + bin, dokular {renk, normal, ek}, klipler
  K.tur = (ad, j, buf, dk, klipler, o) => {
    o = o || {}; const t = K.turler[ad] = { ad, isk: new KD.Har.Iskelet(j, klipler), lod: [], ay: o }; const en = o.adet || 24;
    j.lod.forEach((l, i) => { const g = parca(buf, l), kut = { value: new T.Vector4(l.min[0], l.min[1], l.min[2], l.olcek) }, b = ornek(g, en), m = KD.C.malzeme(VS + ' gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }', FS, { uniforms: { uKut: kut, uKemik: KD.U.uKemik, uRenk: { value: dk.renk }, uNorm: { value: dk.normal }, uEk: { value: dk.ek }, uKenar: { value: o.kenar || new T.Vector3(1, 0.2, 0.2) } } }); const me = new T.Mesh(g, m); me.frustumCulled = false; me.renderOrder = 10; KD.C.sahne.add(me); t.lod.push({ g, b, me, n: 0 }); 
      if (i === Math.min(1, j.lod.length - 1)) { const g2 = parca(buf, l), b2 = ornek(g2, en), m2 = new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: KD.GL.bas + 'uniform mat4 uGolgeM;' + VS + ' gl_Position = uGolgeM * vec4(vP, 1.); }', fragmentShader: 'precision mediump float; in vec4 vE; void main(){ if (vE.x > .6) discard; }', uniforms: Object.assign({}, KD.U, { uKut: kut }), side: T.DoubleSide }); m2.colorWrite = false; const s = new T.Mesh(g2, m2); s.frustumCulled = false; KD.C.golgeSahne.add(s); t.golge = { g: g2, b: b2, me: s, n: 0 }; } }); return t;
  };
  K.birim = (tur, o) => { const t = K.turler[tur], b = Object.assign({ tur: t, beden: new KD.Har.Beden(t.isk), x: 0, y: 0, z: 0, yon: 0, olcek: 1, r: 1, g: 1, b: 1, flas: 0, erit: 0, isi: 0, kenar: 0, isik: 1, gizli: false, satir: -1 }, o); K.birimler.push(b); return b; };
  K.sil = b => { const i = K.birimler.indexOf(b); if (i >= 0) K.birimler.splice(i, 1); };
  const yaz = (L, b) => { if (L.n * EN >= L.b.array.length) return; const a = L.b.array, o = L.n++ * EN; a[o] = b.x; a[o + 1] = b.y; a[o + 2] = b.z; a[o + 3] = b.olcek; a[o + 4] = Math.sin(b.yon); a[o + 5] = Math.cos(b.yon); a[o + 6] = b.satir; a[o + 7] = 0; a[o + 8] = b.r; a[o + 9] = b.g; a[o + 10] = b.b; a[o + 11] = b.flas; a[o + 12] = b.erit; a[o + 13] = b.isi; a[o + 14] = b.isik; a[o + 15] = b.kenar; };
  // her karede: görünen birimlerin matrislerini ve örnek listelerini doldur (duruşlar önceden hesaplanmış olmalı)
  K.guncelle = kam => {
    let s = 0; for (const a in K.turler) { const t = K.turler[a]; t.lod.forEach(l => { l.n = 0; }); if (t.golge) t.golge.n = 0; } const g = kam.position;
    for (const b of K.birimler) { if (b.gizli || s >= SATIR) continue; const d = Math.hypot(b.x - g.x, b.y + 1 - g.y, b.z - g.z), gor = b.hep || KD.Arazi.kirp.intersectsSphere(K._kure(b)); if (!gor && d > 26) { b.satir = -1; continue; } b.satir = s++; KD.Har.deri(b.beden, K.kemik, b.satir * KM * 12); const L = b.tur.lod, i = b.enyakin ? 0 : Math.min(L.length - 1, d < 13 ? 0 : d < 34 ? 1 : 2); if (gor) yaz(L[i], b); if (b.tur.golge && d < 36) yaz(b.tur.golge, b); }
    for (const a in K.turler) { const t = K.turler[a]; t.lod.concat(t.golge || []).forEach(l => { l.g.instanceCount = l.n; l.me.visible = l.n > 0; if (l.n) { l.b.clearUpdateRanges(); l.b.addUpdateRange(0, l.n * EN); l.b.needsUpdate = true; } }); }
    if (s) yukle(s); K.sayi = s;
  };
  // yalnız kullanılan satırları tek seferde gönder
  const yukle = s => { const r = KD.C.r, g = r.getContext(), p = r.properties.get(K.doku); if (!p.__webglTexture) { K.doku.needsUpdate = true; return; } const st = r.state; st.bindTexture(g.TEXTURE_2D, p.__webglTexture); st.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false); st.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); st.pixelStorei(g.UNPACK_ALIGNMENT, 4); st.pixelStorei(g.UNPACK_ROW_LENGTH, 0); st.pixelStorei(g.UNPACK_SKIP_PIXELS, 0); st.pixelStorei(g.UNPACK_SKIP_ROWS, 0); g.texSubImage2D(g.TEXTURE_2D, 0, 0, 0, KM * 3, s, g.RGBA, g.FLOAT, K.kemik); };
  const kure = new T.Sphere(); K._kure = b => { kure.center.set(b.x, b.y + 1.1 * b.olcek, b.z); kure.radius = 1.9 * b.olcek; return kure; };
})(window.KD);
