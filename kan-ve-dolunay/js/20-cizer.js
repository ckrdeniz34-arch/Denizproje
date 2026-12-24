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
    uGolge: u(null), uGolgeM: u(new T.Matrix4()), uDGolge: u(null), uDGolgeM: u(new T.Matrix4()), uDGolgeY: u(new T.Matrix4()), uIsikP: u([0, 1, 2, 3].map(() => new T.Vector4(0, -999, 0, 1))), uIsikR: u([0, 1, 2, 3].map(() => V3(0, 0, 0))), uKan: u(0), uAyrim: u(new T.Vector4(0.5, 0, 1, 1)), uDolgu: u(V3(0.30, 0.32, 0.38)), uOyuncu: u(new T.Vector4(0, 0, 0, 0)), uPoz: u(1),
  };
  C.malzeme = (vs, fs, o) => { o = o || {}; const m = new T.RawShaderMaterial(Object.assign({ glslVersion: T.GLSL3, vertexShader: KD.GL.bas + (o.tanim || '') + vs, fragmentShader: KD.GL.bas + (o.tanim || '') + KD.GL.isik + fs.replace('void main(){', 'void main(){ gEx = gl_FragCoord.x * uAyrim.z; gEy = gl_FragCoord.y * uAyrim.w; '), uniforms: Object.assign({}, U, o.uniforms) }, o.ayar)); return m; };
  C.kur = canvas => {
    const g = canvas.getContext('webgl2', { alpha: false, antialias: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); if (!g) return false;
    const r = C.r = new T.WebGLRenderer({ canvas, context: g, antialias: false, alpha: false, depth: false, stencil: false }); r.autoClear = false; r.outputColorSpace = T.LinearSRGBColorSpace; r.toneMapping = T.NoToneMapping; r.shadowMap.enabled = false; r.info.autoReset = false; r.sortObjects = true;
    C.sahne = new T.Scene(); C.sahne.matrixWorldAutoUpdate = false; C.golgeSahne = new T.Scene(); C.golgeSahne.matrixWorldAutoUpdate = false; C.dGolgeSahne = new T.Scene(); C.dGolgeSahne.matrixWorldAutoUpdate = false; C.kam = new T.PerspectiveCamera(60, 1, 0.12, 2200);
    // tam ekran üçgeni
    const q = new T.BufferGeometry(); q.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); C.ucgen = q; C.ekranKam = new T.OrthographicCamera(-1, 1, 1, -1, 0, 1); C.ekranSahne = new T.Scene(); C.ekranMesh = new T.Mesh(q, null); C.ekranMesh.frustumCulled = false; C.ekranSahne.add(C.ekranMesh);
    const pvs = 'in vec3 position; out vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }', post = (fs, un) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: 'precision highp float;' + pvs, fragmentShader: 'precision highp float; in vec2 vUv; out vec4 o;' + fs, uniforms: un, depthTest: false, depthWrite: false });
    C.mSuz = post('uniform sampler2D t; uniform vec2 p; vec3 s(vec2 d){ vec4 c = texture(t, vUv + d * p); return c.rgb * c.a; } void main(){ o = vec4((s(vec2(-1,-1)) + s(vec2(1,-1)) + s(vec2(-1,1)) + s(vec2(1,1))) * .25, 1.); }', { t: u(null), p: u(new T.Vector2()) });
    C.mIn = post('uniform sampler2D t; uniform vec2 p; void main(){ vec3 c = texture(t, vUv).rgb * 4.; c += texture(t, vUv + p * vec2(-1,-1)).rgb + texture(t, vUv + p * vec2(1,-1)).rgb + texture(t, vUv + p * vec2(-1,1)).rgb + texture(t, vUv + p * vec2(1,1)).rgb; o = vec4(c / 8., 1.); }', { t: u(null), p: u(new T.Vector2()) });
    C.mCik = post('uniform sampler2D t, t2; uniform vec2 p; uniform float k; void main(){ vec3 c = texture(t, vUv + p * vec2(-1,0)).rgb + texture(t, vUv + p * vec2(1,0)).rgb + texture(t, vUv + p * vec2(0,-1)).rgb + texture(t, vUv + p * vec2(0,1)).rgb; c += 2. * (texture(t, vUv + p * vec2(-.5,.5)).rgb + texture(t, vUv + p * vec2(.5,.5)).rgb + texture(t, vUv + p * vec2(.5,-.5)).rgb + texture(t, vUv + p * vec2(-.5,-.5)).rgb); o = vec4(texture(t2, vUv).rgb + c / 12. * k, 1.); }', { t: u(null), t2: u(null), p: u(new T.Vector2()), k: u(0.85) });
    C.mSon = post(`uniform sampler2D t, tP; uniform vec4 uE; uniform vec4 uF; uniform vec3 uTon; uniform float uZ;
      // uE: parlama, kenar karartma, hız bulanıklığı, renk kayması   uF: can azlığı kızıllığı, doygunluk, flaş, karartma
      float n(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
      void main(){ vec2 d = vUv - .5; vec3 c;
        if (uE.z > .004) { c = vec3(0.); float w = 0.; for (int i = 0; i < 6; i++) { float k = float(i) / 6. + n(gl_FragCoord.xy) / 6.; float g = 1. - k * .5; c += texture(t, vUv - d * k * uE.z * dot(d, d) * 2.2).rgb * g; w += g; } c /= w; }
        else c = texture(t, vUv).rgb;
        if (uE.w > .001) { c.r = texture(t, vUv + d * uE.w).r; c.b = texture(t, vUv - d * uE.w).b; }
        c += texture(tP, vUv).rgb * uE.x; float l = dot(c, vec3(.25, .62, .13)); c = mix(vec3(l), c, uF.y); c *= uTon;
        float v = dot(d, d); c *= 1. - uE.y * smoothstep(.12, .62, v); c = mix(c, vec3(l * .9 + .12, .01, .03), uF.x * smoothstep(.1, .5, v)); c = mix(c, vec3(1.), uF.z); c *= 1. - uF.w; c += (n(gl_FragCoord.xy + fract(uZ) * 61.) - .5) / 255. * 1.6; o = vec4(c, 1.); }`, { t: u(null), tP: u(null), uE: u(new T.Vector4(0.8, 0.34, 0, 0)), uF: u(new T.Vector4(0, 1.06, 0, 0)), uTon: u(V3(1, 1, 1)), uZ: U.uZaman });
    return true;
  };
  const RT = (w, h, o) => { const t = new T.WebGLRenderTarget(w, h, Object.assign({ minFilter: T.LinearFilter, magFilter: T.LinearFilter, format: T.RGBAFormat, type: T.UnsignedByteType, depthBuffer: false, generateMipmaps: false }, o)); t.texture.colorSpace = T.NoColorSpace; return t; };
  C.boyut = (w, h, oran, ms) => {
    C.w = w; C.h = h; C.oran = oran; const W = Math.max(2, Math.round(w * oran)), Hh = Math.max(2, Math.round(h * oran)); C.r.setPixelRatio(1); C.r.setSize(W, Hh, false); C.pw = W; C.ph = Hh; U.uAyrim.value.z = 1 / W; U.uAyrim.value.w = 1 / Hh; if (C.ana) { C.ana.dispose(); C.par.forEach(p => p.dispose()); C.cik.forEach(p => p.dispose()); }
    C.ana = RT(W, Hh, { depthBuffer: true, samples: ms === undefined ? 4 : ms }); C.par = []; C.cik = []; for (let i = 0, a = W >> 2, b = Hh >> 2; i < 5 && Math.min(a, b) > 6; i++, a >>= 1, b >>= 1) { C.par.push(RT(a, b)); if (i < 4) C.cik.push(RT(a, b)); }
    C.kam.aspect = w / h; C.kam.updateProjectionMatrix();
  };
  const ekran = (m, hedef) => { C.ekranMesh.material = m; C.r.setRenderTarget(hedef); C.r.render(C.ekranSahne, C.ekranKam); };
  C.ciz = () => {
    const r = C.r; r.info.reset(); if (C.golgeCiz) C.golgeCiz(r);
    r.setRenderTarget(C.ana); r.setClearColor(0x05070c, 0); r.clear(true, true, false); r.render(C.sahne, C.kam); C.sayac = { cagri: r.info.render.calls, ucgen: r.info.render.triangles };
    if (C.kalite > 0) {
      const p = C.par; C.mSuz.uniforms.t.value = C.ana.texture; C.mSuz.uniforms.p.value.set(1 / C.pw, 1 / C.ph); ekran(C.mSuz, p[0]);
      for (let i = 1; i < p.length; i++) { C.mIn.uniforms.t.value = p[i - 1].texture; C.mIn.uniforms.p.value.set(0.5 / p[i].width, 0.5 / p[i].height); ekran(C.mIn, p[i]); }
      let ust = p[p.length - 1]; for (let i = p.length - 2; i >= 0; i--) { const h = C.cik[i]; C.mCik.uniforms.t.value = ust.texture; C.mCik.uniforms.t2.value = p[i].texture; C.mCik.uniforms.p.value.set(1 / ust.width, 1 / ust.height); ekran(C.mCik, h); ust = h; } C.mSon.uniforms.tP.value = ust.texture;
    }
    C.mSon.uniforms.t.value = C.ana.texture; ekran(C.mSon, null); C.kare++;
  };
  // Karakter gölgeleri: oyuncunun çevresini ay yönünden gören küçük derinlik haritası (dünyanın kendi gölgesi pişmiştir)
  C.golgeKur = n => { const t = C.gt = new T.WebGLRenderTarget(n, n, { depthBuffer: true, minFilter: T.NearestFilter, magFilter: T.NearestFilter }); const d = t.depthTexture = new T.DepthTexture(n, n, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; U.uGolge.value = d; C.gKam = new T.OrthographicCamera(-1, 1, 1, -1, 1, 160); };
  const mrk = V3(0, 0, 0), yk = V3(0, 1, 0);
  C.golgeCiz = r => {
    const n = C.gt.width, k = C.gKam, R = C.gYari || 24, o = C.gMerkez || U.uGoz.value; k.left = k.bottom = -R; k.right = k.top = R; k.position.copy(U.uAyYon.value).multiplyScalar(80); k.up.copy(yk); k.lookAt(mrk.set(0, 0, 0)); k.updateMatrixWorld(); // yön sabit, konum texel ızgarasına oturur ki gölge titremesin
    const e = k.matrixWorld.elements, st = 2 * R / n, a = Math.round((o.x * e[0] + o.y * e[1] + o.z * e[2]) / st) * st, b = Math.round((o.x * e[4] + o.y * e[5] + o.z * e[6]) / st) * st, c = o.x * e[8] + o.y * e[9] + o.z * e[10]; k.position.set(e[0] * a + e[4] * b + e[8] * (c + 80), e[1] * a + e[5] * b + e[9] * (c + 80), e[2] * a + e[6] * b + e[10] * (c + 80)); k.updateMatrixWorld(); k.updateProjectionMatrix(); U.uGolgeM.value.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse);
    r.setRenderTarget(C.gt); r.setClearColor(0xffffff, 1); r.clear(true, true, false); r.render(C.golgeSahne, k);
  };
  // Dünya gölgesi: yapı ve ağaçların gölge haritası. Ay sabit olduğundan yalnız oyuncu uzaklaşınca yenilenir.
  C.dGolgeKur = (n, R) => { const yap = () => { const t = new T.WebGLRenderTarget(n, n, { depthBuffer: true, minFilter: T.NearestFilter, magFilter: T.NearestFilter }), d = t.depthTexture = new T.DepthTexture(n, n, T.UnsignedIntType); d.compareFunction = T.LessEqualCompare; d.minFilter = d.magFilter = T.LinearFilter; return t; }; C.dg = { a: yap(), b: yap(), n, R, x: 1e9, z: 1e9 }; U.uDGolge.value = C.dg.a.depthTexture; C.dKam = new T.OrthographicCamera(-R, R, R, -R, 1, 520); };
  C.dGolgeYenile = (x, z, zorla) => { const g = C.dg; if (!g || (!zorla && Math.hypot(x - g.x, z - g.z) < g.R * 0.22)) return false; g.x = x; g.z = z; const k = C.dKam, r = C.r, y = KD.Arazi.y(x, z); k.position.copy(U.uAyYon.value).multiplyScalar(260).add(mrk.set(x, y, z)); k.up.copy(yk); k.lookAt(mrk); k.updateMatrixWorld(); k.updateProjectionMatrix(); U.uDGolgeY.value.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse); KD.Yapi.golgeListe(x, z, g.R); r.setRenderTarget(g.b); r.setClearColor(0xffffff, 1); r.clear(true, true, false); r.render(C.dGolgeSahne, k); const t = g.a; g.a = g.b; g.b = t; U.uDGolge.value = g.a.depthTexture; U.uDGolgeM.value.copy(U.uDGolgeY.value); return true; };
  // Dizi ya da resimden doku
  C.doku = (img, o) => { const t = new T.Texture(img); t.flipY = false; t.colorSpace = T.NoColorSpace; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; Object.assign(t, o); t.needsUpdate = true; return t; };
  C.veriDoku = (dizi, w, h, format, type, o) => { const t = new T.DataTexture(dizi, w, h, format, type); t.colorSpace = T.NoColorSpace; t.minFilter = t.magFilter = T.LinearFilter; t.generateMipmaps = false; Object.assign(t, o); t.needsUpdate = true; return t; };
})(window.KD);
