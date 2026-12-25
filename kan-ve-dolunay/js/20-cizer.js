/* Çizer: WebGL kurulumu, ortak değerler (ay, sis, göz...), kare hedefleri, parlama ve son düzeltme.
   Işık doğrusal uzayda hesaplanır; her malzeme sonunda ekrana hazır renk yazar, saydamlık kanalı "ne kadar parlasın" bilgisini taşır. */
(function (KD) {
  'use strict';
  const T = THREE, C = KD.C = { w: 1, h: 1, oran: 1, kalite: 2, kare: 0 };
  T.ColorManagement.enabled = false;
  const V3 = (x, y, z) => new T.Vector3(x, y, z), u = v => ({ value: v });
  // Bütün gölgelendiricilerin paylaştığı değerler
  const U = KD.U = {
    uZaman: u(0), uGoz: u(V3(0, 0, 0)), uAyYon: u(V3(-0.36, 0.6, -0.715).normalize()), uAyRenk: u(V3(1, 1, 1)), uGokUst: u(V3(0, 0, 0)), uGokUfuk: u(V3(0, 0, 0)), uOrtam: u(V3(0, 0, 0)), uYerIsik: u(V3(0, 0, 0)),
    uSisRenk: u([V3(0, 0, 0), V3(0, 0, 0), V3(0, 0, 0)]), uSis: u(new T.Vector4(0.0042, 0.03, 9, 0.5)), uBolge: u(null), uArazi: u(null), uArazi2: u(null), uYuk: u(null),
    uDalgaR: u(new T.Vector3(.5, .06, .08)), // fetih dalgasının cephesi: toprağın yeni sahibinin rengi
    uGolge: u(null), uGolgeM: u(new T.Matrix4()), uDGolge: u(null), uDGolgeM: u(new T.Matrix4()), uDGolgeY: u(new T.Matrix4()), uIsikP: u([0, 1, 2, 3].map(() => new T.Vector4(0, -999, 0, 1))), uIsikR: u([0, 1, 2, 3].map(() => V3(0, 0, 0))), uKan: u(0), uTutul: u(0), uAyrim: u(new T.Vector4(0.5, 0, 1, 1)), uDolgu: u(V3(0.30, 0.32, 0.38)), uOyuncu: u(new T.Vector4(0, 0, 0, 0)), uPoz: u(1),
  };
  // gecenin renkleri oyun boyunca değişmez: her çizimde sekiz dizi yeniden gönderilmesin, her programa ilk üç kullanımda yazılır (program yeniden kurulursa baştan sayar)
  const SABIT = ['uUst', 'uOrta', 'uUfuk', 'uSis3', 'uGok3', 'uYer3', 'uOtA', 'uOtB'], sabitle = m => { let n = 0; m.onBeforeCompile = () => { n = 0; }; for (const ad of SABIT) if (U[ad]) m.uniforms[ad] = { value: U[ad].value, get needsUpdate() { return n < 24 ? (n++, true) : false; } }; return m; };
  C.malzeme = (vs, fs, o) => { o = o || {}; const m = new T.RawShaderMaterial(Object.assign({ glslVersion: T.GLSL3, vertexShader: KD.GL.bas + (o.tanim || '') + vs, fragmentShader: KD.GL.bas + (o.tanim || '') + KD.GL.isik + fs.replace('void main(){', 'void main(){ gEx = gl_FragCoord.x * uAyrim.z; gEy = gl_FragCoord.y * uAyrim.w; '), uniforms: Object.assign({}, U, o.uniforms) }, o.ayar)); return sabitle(m); };
  C.kur = canvas => {
    const g = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!g) return false;
    const r = C.r = new T.WebGLRenderer({ canvas, context: g, antialias: false, alpha: false, depth: false, stencil: false }); r.autoClear = false; r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.shadowMap.enabled = false; r.info.autoReset = false; r.sortObjects = true;
    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); KD.yay('cizimKoptu'); }); // yükleme sırasında da kopabilir, o yüzden en baştan dinlenir
    C.sahne = new T.Scene(); C.sahne.matrixWorldAutoUpdate = false; C.golgeSahne = new T.Scene(); C.golgeSahne.matrixWorldAutoUpdate = false; C.dGolgeSahne = new T.Scene(); C.dGolgeSahne.matrixWorldAutoUpdate = false; C.kam = new T.PerspectiveCamera(60, 1, 0.12, 2200);
    // tam ekran üçgeni
    const q = new T.BufferGeometry(); q.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); C.ucgen = q; C.ekranKam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); C.ekranSahne = new T.Scene(); C.ekranMesh = new T.Mesh(q, null); C.ekranMesh.frustumCulled = false; C.ekranSahne.add(C.ekranMesh);
    const pvs = 'in vec3 position; out vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }', post = (fs, un) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: 'precision highp float;' + pvs, fragmentShader: 'precision highp float; in vec2 vUv; out vec4 o;' + fs, uniforms: un, depthTest: false, depthWrite: false });
    C.mSuz = post('uniform sampler2D t; uniform vec2 p; vec3 s(vec2 d){ vec4 c = texture(t, vUv + d * p); return c.rgb * c.a; } void main(){ o = vec4((s(vec2(-1,-1)) + s(vec2(1,-1)) + s(vec2(-1,1)) + s(vec2(1,1))) * .25, 1.); }', { t: u(null), p: u(new T.Vector2()) });
    C.mIn = post('uniform sampler2D t; uniform vec2 p; void main(){ vec3 c = texture(t, vUv).rgb * 4.; c += texture(t, vUv + p * vec2(-1,-1)).rgb + texture(t, vUv + p * vec2(1,-1)).rgb + texture(t, vUv + p * vec2(-1,1)).rgb + texture(t, vUv + p * vec2(1,1)).rgb; o = vec4(c / 8., 1.); }', { t: u(null), p: u(new T.Vector2()) });
    C.mCik = post('uniform sampler2D t, t2; uniform vec2 p; uniform float k; void main(){ vec3 c = texture(t, vUv + p * vec2(-1,0)).rgb + texture(t, vUv + p * vec2(1,0)).rgb + texture(t, vUv + p * vec2(0,-1)).rgb + texture(t, vUv + p * vec2(0,1)).rgb; c += 2. * (texture(t, vUv + p * vec2(-.5,.5)).rgb + texture(t, vUv + p * vec2(.5,.5)).rgb + texture(t, vUv + p * vec2(.5,-.5)).rgb + texture(t, vUv + p * vec2(-.5,-.5)).rgb); o = vec4(texture(t2, vUv).rgb + c / 12. * k, 1.); }', { t: u(null), t2: u(null), p: u(new T.Vector2()), k: u(0.85) });
    C.mSon = post(`uniform sampler2D t, tP; uniform vec4 uE; uniform vec4 uF; uniform vec3 uTon; uniform float uZ; uniform vec4 uP; uniform vec3 uCizgi;
      // kenar yumuşatma (FXAA): dokuz okuma, yalnız uP.z açıkken
      float lm(vec3 c){ return dot(c, vec3(.299, .587, .114)); }
      vec3 yumusat(vec2 u){ vec2 p = uP.xy; vec3 M = texture(t, u).rgb; if (uP.z < .5) return M; float a = lm(texture(t, u - p).rgb), b = lm(texture(t, u + vec2(p.x, -p.y)).rgb), c = lm(texture(t, u + vec2(-p.x, p.y)).rgb), d = lm(texture(t, u + p).rgb), m = lm(M), lo = min(m, min(min(a, b), min(c, d))), hi = max(m, max(max(a, b), max(c, d))); if (hi - lo < max(.035, hi * .09)) return M;
        vec2 y = vec2(-((a + b) - (c + d)), (a + c) - (b + d)); float az = max((a + b + c + d) * .03125, .0078); y = clamp(y / (min(abs(y.x), abs(y.y)) + az), -8., 8.) * p; vec3 A = .5 * (texture(t, u - y * .1667).rgb + texture(t, u + y * .1667).rgb), B = A * .5 + .25 * (texture(t, u - y * .5).rgb + texture(t, u + y * .5).rgb); float l = lm(B); return l < lo || l > hi ? A : B; }
      // uE: parlama, kenar karartma, hız bulanıklığı, renk kayması   uF: can azlığı kızıllığı, doygunluk, flaş, karartma
      float n(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
      void main(){ vec2 d = vUv - .5; vec3 c;
        c = yumusat(vUv); // hız bulanıklığı yalnız ekranın kıyısında, orta hep keskin
        if (uE.z > .004) { float q = dot(d, d), kk = smoothstep(.03, .11, q); if (kk > 0.) { vec3 h = vec3(0.); float w = 0.; for (int i = 0; i < 6; i++) { float k = float(i) / 6. + n(gl_FragCoord.xy) / 6.; float g = 1. - k * .5; h += texture(t, vUv - d * k * uE.z * q * 2.2).rgb * g; w += g; } c = mix(c, h / w, kk); } }
        if (uE.w > .001) { c.r = texture(t, vUv + d * uE.w).r; c.b = texture(t, vUv - d * uE.w).b; }
        c += texture(tP, vUv).rgb * uE.x; if (uCizgi.y > .5) { float y = vUv.y, x = uCizgi.x + .014 * sin(y * 6. + uZ * .9) + .006 * sin(y * 15. - uZ * 1.4) + (y - .5) * .07, e = abs(vUv.x - x) * uP.y / uP.x * uCizgi.z; c += vec3(1., .97, .95) * (smoothstep(.006, .0015, e) + exp(-e * 38.) * .35) * uCizgi.y; } float l = dot(c, vec3(.25, .62, .13)); c = mix(vec3(l), c, uF.y); c *= uTon;
        float v = dot(d, d); c *= 1. - uE.y * smoothstep(.12, .62, v); c = mix(c, vec3(l * .9 + .12, .01, .03), uF.x * smoothstep(.1, .5, v)); c = mix(c, vec3(1.), uF.z); c *= 1. - uF.w; c += (n(gl_FragCoord.xy + fract(uZ) * 61.) - .5) / 255. * 1.6; o = vec4(c, 1.); }`, { t: u(null), tP: u(null), uE: u(new T.Vector4(0.8, 0.34, 0, 0)), uF: u(new T.Vector4(0, 1.06, 0, 0)), uTon: u(V3(1, 1, 1)), uZ: U.uZaman, uP: u(new T.Vector4(1, 1, 1, 0)), uCizgi: u(V3(0.5, 0, 1)) });
    return true;
  };
  const RT = (w, h, o) => { const t = new T.WebGLRenderTarget(w, h, Object.assign({ minFilter: T.LinearFilter, magFilter: T.LinearFilter, format: T.RGBAFormat, type: T.UnsignedByteType, depthBuffer: false, generateMipmaps: false }, o)); t.texture.colorSpace = T.NoColorSpace; return t; };
  // tuval: tuvalin piksel oranı. Çözünürlük basamağı yalnız sahnenin hedefini küçültür, tuvalin boyu düzey boyunca aynı kalır (her boy değişimi tuvalin belleğini yeniden ayırır; eski iPhone'larda bağlamı koparabilir)
  C.boyut = (w, h, oran, ms, tuval) => {
    C.w = w; C.h = h; C.oran = oran; C.kam.aspect = w / h; C.kam.updateProjectionMatrix(); const W = Math.max(2, Math.round(w * oran)), Hh = Math.max(2, Math.round(h * oran)), TW = Math.max(W, Math.round(w * (tuval || oran))), TH = Math.max(Hh, Math.round(h * (tuval || oran))), el = C.r.domElement, u = C.mSon.uniforms.uP.value;
    if (el.width !== TW || el.height !== TH) C.r.setSize(TW, TH, false); if (C.ana && C.pw === W && C.ph === Hh && !ms) { u.z = C.yumusat === false ? 0 : 1; return; }
    C.pw = W; C.ph = Hh; U.uAyrim.value.z = 1 / W; U.uAyrim.value.w = 1 / Hh; if (C.ana) { C.ana.dispose(); C.par.forEach(p => p.dispose()); C.cik.forEach(p => p.dispose()); }
    C.ana = RT(W, Hh, { depthBuffer: true, samples: ms || 0 }); u.set(1 / W, 1 / Hh, ms ? 0 : C.yumusat === false ? 0 : 1, 0); C.par = []; C.cik = []; for (let i = 0, a = W >> 2, b = Hh >> 2; i < 5 && Math.min(a, b) > 6; i++, a >>= 1, b >>= 1) { C.par.push(RT(a, b)); if (i < 4) C.cik.push(RT(a, b)); }
  };
  const DER = [0x8D00]; // DEPTH_ATTACHMENT: sahnenin derinliğini sonra kimse okumaz, belleğe yazılmasın
  const ekran = (m, hedef) => { C.ekranMesh.material = m; C.r.setRenderTarget(hedef); C.r.render(C.ekranSahne, C.ekranKam); };
  C.ciz = () => {
    const r = C.r; r.info.reset(); if (C.golgeCiz) C.golgeCiz(r);
    r.setRenderTarget(C.ana); r.setClearColor(0x05070c, 0); r.clear(true, true, false); r.render(C.sahne, C.kam); { const g = r.getContext(); g.invalidateFramebuffer(g.FRAMEBUFFER, DER); } C.sayac = { cagri: r.info.render.calls, ucgen: r.info.render.triangles };
    if (C.kalite > 0) {
      const p = C.par; C.mSuz.uniforms.t.value = C.ana.texture; C.mSuz.uniforms.p.value.set(1 / C.pw, 1 / C.ph); ekran(C.mSuz, p[0]);
      for (let i = 1; i < p.length; i++) { C.mIn.uniforms.t.value = p[i - 1].texture; C.mIn.uniforms.p.value.set(0.5 / p[i].width, 0.5 / p[i].height); ekran(C.mIn, p[i]); }
      let ust = p[p.length - 1]; for (let i = p.length - 2; i >= 0; i--) { const h = C.cik[i]; C.mCik.uniforms.t.value = ust.texture; C.mCik.uniforms.t2.value = p[i].texture; C.mCik.uniforms.p.value.set(1 / ust.width, 1 / ust.height); ekran(C.mCik, h); ust = h; } C.mSon.uniforms.tP.value = ust.texture;
    }
    C.mSon.uniforms.t.value = C.ana.texture; ekran(C.mSon, null); C.kare++;
  };
  // Karakter gölgeleri: oyuncunun çevresini ay yönünden gören küçük derinlik haritası (dünyanın kendi gölgesi pişmiştir)
  C.golgeKur = n => { if (C.gt) { C.gt.dispose(); C.gt.depthTexture.dispose(); } const t = C.gt = new T.WebGLRenderTarget(n, n, { depthBuffer: true, format: T.RedFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); const d = t.depthTexture = new T.DepthTexture(n, n, T.UnsignedShortType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; U.uGolge.value = d; C.gKam = new T.OrthographicCamera(-1, 1, 1, -1, 1, 160); };
  const mrk = V3(0, 0, 0), yk = V3(0, 1, 0);
  C.golgeCiz = r => {
    const n = C.gt.width, k = C.gKam, R = C.gYari || 24, o = C.gMerkez || U.uGoz.value; k.left = k.bottom = -R; k.right = k.top = R; k.position.copy(U.uAyYon.value).multiplyScalar(80); k.up.copy(yk); k.lookAt(mrk.set(0, 0, 0)); k.updateMatrixWorld(); // yön sabit, konum texel ızgarasına oturur ki gölge titremesin
    const e = k.matrixWorld.elements, st = 2 * R / n, a = Math.round((o.x * e[0] + o.y * e[1] + o.z * e[2]) / st) * st, b = Math.round((o.x * e[4] + o.y * e[5] + o.z * e[6]) / st) * st, c = o.x * e[8] + o.y * e[9] + o.z * e[10]; k.position.set(e[0] * a + e[4] * b + e[8] * (c + 80), e[1] * a + e[5] * b + e[9] * (c + 80), e[2] * a + e[6] * b + e[10] * (c + 80)); k.updateMatrixWorld(); k.updateProjectionMatrix(); U.uGolgeM.value.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse);
    r.setRenderTarget(C.gt); r.setClearColor(0xffffff, 1); r.clear(true, true, false); r.render(C.golgeSahne, k);
  };
  // Dünya gölgesi: yapı ve ağaçların gölge haritası. Ay sabit olduğundan yalnız oyuncu uzaklaşınca yenilenir.
  C.dGolgeKur = (n, R) => { const yap = () => { const t = new T.WebGLRenderTarget(n, n, { depthBuffer: true, format: T.RedFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), d = t.depthTexture = new T.DepthTexture(n, n, T.UnsignedShortType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; return t; }; if (C.dg) for (const q of [C.dg.a, C.dg.b]) { q.dispose(); q.depthTexture.dispose(); } C.dg = { a: yap(), b: yap(), n, R, x: 1e9, z: 1e9 }; U.uDGolge.value = C.dg.a.depthTexture; C.dKam = new T.OrthographicCamera(-R, R, R, -R, 1, 520); };
  // Yenileme dört şeride bölünür, her karede bir şerit çizilir; bitince haritalar yer değiştirir (tek karede takılma olmasın)
  let isS = -1, isX = 0, isZ = 0; const dMrk = V3(0, 0, 0), dYuk = V3(0, 0, 0);
  const dBasla = (x, z) => { const g = C.dg, k = C.dKam, y = KD.Arazi.y(x, z); isX = x; isZ = z; isS = 0; k.position.copy(U.uAyYon.value).multiplyScalar(260).add(mrk.set(x, y, z)); dMrk.copy(mrk); k.up.copy(yk); k.lookAt(mrk); k.updateMatrixWorld(); k.updateProjectionMatrix(); U.uDGolgeY.value.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse); const e = k.matrixWorld.elements; dYuk.set(e[4], e[5], e[6]); g.b.scissorTest = false; C.r.setRenderTarget(g.b); C.r.setClearColor(0xffffff, 1); C.r.clear(true, true, false); };
  const dSerit = () => { const g = C.dg, r = C.r, q = g.n / 4, R = g.R; KD.Yapi.golgeListe(isX, isZ, R, dMrk, dYuk, -R + (isS + 0.5) * R / 2, R / 4); g.b.scissorTest = true; g.b.scissor.set(0, isS * q, g.n, q); r.setRenderTarget(g.b); r.render(C.dGolgeSahne, C.dKam); if (++isS < 4) return; isS = -1; g.b.scissorTest = false; const t = g.a; g.a = g.b; g.b = t; g.x = isX; g.z = isZ; U.uDGolge.value = g.a.depthTexture; U.uDGolgeM.value.copy(U.uDGolgeY.value); };
  C.dGolgeYenile = (x, z, zorla) => { const g = C.dg; if (!g) return false; if (zorla || Math.hypot(x - g.x, z - g.z) > g.R) { dBasla(x, z); while (isS >= 0) dSerit(); return true; } if (isS < 0) { if (Math.hypot(x - g.x, z - g.z) < g.R * 0.22) return false; dBasla(x, z); } dSerit(); return true; };
  // Dizi ya da resimden doku
  C.doku = (img, o) => { const t = new T.Texture(img); t.flipY = false; t.colorSpace = T.NoColorSpace; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; Object.assign(t, o); t.needsUpdate = true; if (img.close) t.onUpdate = () => { t.onUpdate = null; img.close(); }; return t; }; // karta geçince resmin bellekteki kopyası bırakılır
  C.veriDoku = (dizi, w, h, format, type, o) => { const t = new T.DataTexture(dizi, w, h, format, type); t.colorSpace = T.NoColorSpace; t.minFilter = t.magFilter = T.LinearFilter; t.generateMipmaps = false; Object.assign(t, o); t.needsUpdate = true; return t; };
})(window.KD);
