/* Çizer: WebGL kurulumu, ortak değerler (KK.U), kare sırası, hedefler, son düzeltme.
   Her modül kendi mesh'lerini aşağıdaki sahnelere koyar; aynı geometri birden çok sahnede ayrı Mesh ile durabilir. */
(function (KK) {
  'use strict';
  const T = THREE, C = KK.C = { w: 1, h: 1, pw: 1, ph: 1, oran: 1, hazir: false, once: [], sayac: {} }, u = v => ({ value: v }), V3 = (x, y, z) => new T.Vector3(x, y, z), V4 = (x, y, z, w) => new T.Vector4(x, y, z, w), M4 = () => new T.Matrix4();
  T.ColorManagement.enabled = false;
  const bos = (r, g, b, a) => { const t = new T.DataTexture(new Uint8Array([r, g, b, a]), 1, 1); t.needsUpdate = true; return t; };
  // Bütün malzemelerin paylaştığı değerler. Bir modül yalnız kendi alanındakini yazar (yanında sahibi)
  const U = KK.U = {
    uGP: u(M4()), uGPd: u(M4()), uGPe: u(M4()), uG: u(M4()), uGoz: u(V3(0, 0, 0)), uTers: u(M4()), // çizer
    uZaman: u(V4(0, 0, 0, 0)), uRuzgar: u(V4(.6, -.8, .6, 0)), // ana döngü
    uHarita: u(V4(2048, 1 / 4096, 0, 1)), uArz: u(bos(0, 0, 0, 255)), // arazi
    uGunYon: u(V3(.4, .16, -.9).normalize()), uGunRenk: u(V3(4.7, 2.8, 1.3)), uSH: u(Array.from({ length: 9 }, (_, i) => V3(i ? 0 : .3, i ? 0 : .33, i ? 0 : .4))), uYansK: u(bos(90, 100, 120, 255)), // gök
    uSis: u(V4(.00022, 1 / 260, 0, 6)), uSis2: u(V4(.55, .72, 1, 0)), uSimsek: u(V4(.7, .8, 1, 0)), // gök (hava)
    uYanik: u(bos(0, 0, 0, 255)), // yangın: R kömür, G kor
    uAtes: u([0, 1, 2, 3].map(() => V4(0, -999, 0, 0))), uAtesR: u([0, 1, 2, 3].map(() => V3(0, 0, 0))), // yakındaki alevler (KK.Isik)
    uG0: u(null), uG0M: u(M4()), uG1: u(null), uG1M: u(M4()), uGolge: u(V4(0, 0, .08, .35)), // gölge: x yakın açık, y uzak açık, z w yüzeyden kaydırma
  };
  C.poz = 1; // genel parlaklık
  /* malzeme({ vs, fs, u: ek uniform'lar, tanim: '#define ...', isik: false ise ışık kitaplığı eklenmez, ayar: three ayarları }) */
  C.malzeme = o => new T.RawShaderMaterial(Object.assign({ glslVersion: T.GLSL3, vertexShader: (o.tanim || '') + '\n' + KK.GL.bas + o.vs, fragmentShader: (o.tanim || '') + '\n' + KK.GL.bas + (o.isik === false ? '' : KK.GL.isik) + o.fs, uniforms: Object.assign({}, U, o.u) }, o.ayar));
  const pvs = 'precision highp float; in vec3 position; out vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }';
  /* ekranı kaplayan geçiş: post(fs, uniform'lar) -> malzeme; C.ekran(malzeme, hedef) */
  C.post = (fs, un, ek) => new T.RawShaderMaterial(Object.assign({ glslVersion: T.GLSL3, vertexShader: pvs, fragmentShader: 'precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DShadow; in vec2 vUv; out vec4 o;\n' + fs, uniforms: un || {}, depthTest: false, depthWrite: false }, ek));
  C.hedef = (w, h, o) => { const t = new T.WebGLRenderTarget(w, h, Object.assign({ minFilter: T.LinearFilter, magFilter: T.LinearFilter, format: T.RGBAFormat, type: T.HalfFloatType, depthBuffer: false, stencilBuffer: false, generateMipmaps: false }, o)); t.texture.colorSpace = T.NoColorSpace; return t; };
  C.kur = canvas => {
    const g = canvas.getContext('webgl2', { alpha: true, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!g) return false; g.getExtension('EXT_color_buffer_float'); g.getExtension('EXT_color_buffer_half_float');
    const r = C.r = new T.WebGLRenderer({ canvas, context: g, antialias: false, alpha: true, depth: false, stencil: false }); r.autoClear = false; r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.shadowMap.enabled = false; r.info.autoReset = false; r.sortObjects = true;
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); KK.yay('cizimKoptu'); });
    // sahneler: ana (opak, gök, su, keskin saydamlar: renderOrder ile sıralı), yansima (suyun aynası), golge (ejderha ve yakındakiler), uzakGolge (yapılar, kayalar, ağaçlar), hacim (yarı boy duman, alev, toz), hiz (hareketli gövdelerin ekran hızı)
    C.sahne = {}; for (const a of ['ana', 'yansima', 'golge', 'uzakGolge', 'hacim', 'hiz']) { const s = C.sahne[a] = new T.Scene(); s.matrixWorldAutoUpdate = false; }
    C.kam = new T.PerspectiveCamera(62, 2, .6, 16000);
    const q = new T.BufferGeometry(); q.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); C.ucgen = q; C.ekranKam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); C.ekranSahne = new T.Scene(); C.ekranMesh = new T.Mesh(q, null); C.ekranMesh.frustumCulled = false; C.ekranSahne.add(C.ekranMesh);
    C.mIn = C.post('uniform sampler2D t; uniform vec2 p; void main(){ vec3 c = texture(t, vUv).rgb * 4.; c += texture(t, vUv + p * vec2(-1,-1)).rgb + texture(t, vUv + p * vec2(1,-1)).rgb + texture(t, vUv + p * vec2(-1,1)).rgb + texture(t, vUv + p * vec2(1,1)).rgb; o = vec4(min(c / 8., vec3(40.)), 1.); }', { t: u(null), p: u(new T.Vector2()) });
    C.mCik = C.post('uniform sampler2D t, t2; uniform vec2 p; uniform float k; void main(){ vec3 c = texture(t, vUv + p * vec2(-1,0)).rgb + texture(t, vUv + p * vec2(1,0)).rgb + texture(t, vUv + p * vec2(0,-1)).rgb + texture(t, vUv + p * vec2(0,1)).rgb; c += 2. * (texture(t, vUv + p * vec2(-.5,.5)).rgb + texture(t, vUv + p * vec2(.5,.5)).rgb + texture(t, vUv + p * vec2(.5,-.5)).rgb + texture(t, vUv + p * vec2(-.5,-.5)).rgb); o = vec4(mix(texture(t2, vUv).rgb, c / 12., k), 1.); }', { t: u(null), t2: u(null), p: u(new T.Vector2()), k: u(.62) });
    // son: parlama + AgX ton eğrisi + renk ayarı. uR: x parlama payı, y genel parlaklık, z doygunluk, w kenar karartma
    C.mSon = C.post(`uniform sampler2D t, tP; uniform vec4 uR; uniform vec3 uTon; uniform float uKare;
      vec3 agx(vec3 v){ v = mat3(.842479062253094, .0423282422610123, .0423756549057051, .0784335999999992, .878468636469772, .0784336, .0792237451477643, .0791661274605434, .879142973793104) * v; v = clamp((log2(max(v, 1e-10)) + 12.47393) / 16.5, 0., 1.); vec3 a = v * v, b = a * a; v = 15.5 * b * a - 40.14 * b * v + 31.96 * b - 6.868 * a * v + .4298 * a + .1191 * v - .00232; float l = dot(v, vec3(.2126, .7152, .0722)); v = l + (pow(max(v, 0.), vec3(1.18)) - l) * uR.z; v = mat3(1.19687900512017, -.0528968517574562, -.0529716355144438, -.0980208811401368, 1.15190312990417, -.0980434501171241, -.0990297440797205, -.0989611768448433, 1.15107367264116) * v; return clamp(v, 0., 1.); }
      float n(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
      void main(){ vec3 c = mix(texture(t, vUv).rgb, texture(tP, vUv).rgb, uR.x) * uR.y * uTon; vec2 d = vUv - .5; c *= 1. - uR.w * smoothstep(.1, .6, dot(d, d)); c = agx(c); c += (n(gl_FragCoord.xy + uKare * 5.588) - .5) / 255. * 1.5; o = vec4(c, 1.); }`, { t: u(null), tP: u(null), uR: u(V4(.07, 1.05, 1.32, .5)), uTon: u(V3(1, 1, 1)), uKare: u(0) });
    C.hazir = true; return true;
  };
  // w, h: sahnenin css boyu; oran: çizim çözünürlüğü (css pikseli başına), tuval: ekranın çözünürlüğü
  C.boyut = (w, h, oran, tuval) => {
    C.w = w; C.h = h; C.oran = oran; C.kam.aspect = w / h; C.kam.updateProjectionMatrix(); const W = Math.max(2, Math.round(w * oran)), H = Math.max(2, Math.round(h * oran)), TW = Math.max(W, Math.round(w * (tuval || oran))), TH = Math.max(H, Math.round(h * (tuval || oran))), el = C.r.domElement; if (el.width !== TW || el.height !== TH) C.r.setSize(TW, TH, false);
    if (C.ana && C.pw === W && C.ph === H) return; C.pw = W; C.ph = H; if (C.ana) { C.ana.dispose(); C.ana.depthTexture.dispose(); C.par.forEach(p => p.dispose()); C.cik.forEach(p => p.dispose()); }
    const d = new T.DepthTexture(W, H, T.UnsignedIntType); d.minFilter = d.magFilter = T.NearestFilter; C.ana = C.hedef(W, H, { depthBuffer: true, depthTexture: d }); C.par = []; C.cik = []; for (let i = 0, a = W >> 1, b = H >> 1; i < 6 && Math.min(a, b) > 6; i++, a >>= 1, b >>= 1) { C.par.push(C.hedef(a, b)); if (i < 5) C.cik.push(C.hedef(a, b)); }
  };
  C.ekran = (m, hedef) => { C.ekranMesh.material = m; C.r.setRenderTarget(hedef); C.r.render(C.ekranSahne, C.ekranKam); };
  const mA = M4(), mB = M4();
  // kameranın matrislerini ortak değerlere yaz
  C.kamYaz = k => { k.updateMatrixWorld(true); U.uG.value.copy(k.matrixWorldInverse); mA.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse); U.uGP.value.copy(mA); U.uGoz.value.setFromMatrixPosition(k.matrixWorld); mB.copy(k.matrixWorldInverse); mB.setPosition(0, 0, 0); mB.premultiply(k.projectionMatrix); U.uTers.value.copy(mB).invert(); };
  C.ciz = dt => {
    const r = C.r; r.info.reset(); U.uGPe.value.copy(U.uGPd.value); C.kamYaz(C.kam); U.uGPd.value.copy(U.uGP.value); for (const f of C.once) f(dt);
    r.setRenderTarget(C.ana); r.setClearColor(0, 1); r.clear(true, true, false); r.render(C.sahne.ana, C.kam); C.sayac = { cagri: r.info.render.calls, ucgen: r.info.render.triangles };
    const p = C.par; let k = C.ana.texture, kw = C.pw, kh = C.ph; for (let i = 0; i < p.length; i++) { C.mIn.uniforms.t.value = k; C.mIn.uniforms.p.value.set(1 / kw, 1 / kh); C.ekran(C.mIn, p[i]); k = p[i].texture; kw = p[i].width; kh = p[i].height; }
    let ust = p[p.length - 1]; for (let i = p.length - 2; i >= 0; i--) { const h = C.cik[i]; C.mCik.uniforms.t.value = ust.texture; C.mCik.uniforms.t2.value = p[i].texture; C.mCik.uniforms.p.value.set(1 / ust.width, 1 / ust.height); C.ekran(C.mCik, h); ust = h; }
    const s = C.mSon.uniforms; s.t.value = C.ana.texture; s.tP.value = ust.texture; s.uKare.value = U.uZaman.value.z; C.ekran(C.mSon, null);
  };
  // yakındaki alevler: her adımda KK.Isik.ekle(x, y, z, r, [kırmızı, yeşil, mavi]) çağrılır, kameraya göre en önemli dördü çizilir
  const I = KK.Isik = { l: [], n: 0 }; I.ekle = (x, y, z, r, k, g) => { let o = I.l[I.n]; if (!o) o = I.l[I.n] = { x: 0, y: 0, z: 0, r: 0, k: 0, g: 0, b: 0, o: 0 }; I.n++; g = g === undefined ? 1 : g; o.x = x; o.y = y; o.z = z; o.r = r; o.k = k[0] * g; o.g = k[1] * g; o.b = k[2] * g; };
  I.topla = () => { const c = C.kam.position, L = I.l; for (let i = 0; i < I.n; i++) { const o = L[i]; o.o = (o.k + o.g) * o.r / (60 + Math.hypot(o.x - c.x, o.y - c.y, o.z - c.z)); } for (let i = 0; i < 4; i++) { let b = -1; for (let j = i; j < I.n; j++) if (b < 0 || L[j].o > L[b].o) b = j; const a = U.uAtes.value[i], k = U.uAtesR.value[i]; if (b < 0) { a.set(0, -999, 0, 0); k.set(0, 0, 0); continue; } const t = L[i]; L[i] = L[b]; L[b] = t; a.set(L[i].x, L[i].y, L[i].z, L[i].r); k.set(L[i].k, L[i].g, L[i].b); } I.n = 0; };
})(window.KK);
