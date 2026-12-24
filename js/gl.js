/* WebGL çizim çekirdeği.
   Boru hattı:  ışık haritası (küçük FBO) -> gökyüzü -> gezegen -> sprite yığını (tek atlas, tek çizim çağrısı)
   Koordinatlar: gezegenin merkezi (0,0), y aşağı doğru artar, birim = "dünya birimi". */
(function (DD) {
  'use strict';

  const MAX_QUADS = 6000;
  const VERT_BYTES = 24;            // 2f konum + 2f uv + 4ub renk + 4ub efekt
  const OCC = 8;                    // güneş başına en çok gölge atan yapı
  const CONES = 4;                  // projektör/flaş huzmesi

  const HEAD = `
precision highp float;
`;

  /* ---- Işık haritası: r = güneş, g = projektör ---- */
  const LIGHT_VS = `
attribute vec2 aPos; varying vec2 vP; uniform vec4 uArea;
void main(){ vP = uArea.xy + (aPos*.5+.5)*uArea.zw; gl_Position = vec4(aPos,0.,1.); }`;
  const LIGHT_FS = HEAD + `
varying vec2 vP;
uniform float uR;
uniform vec4 uSun[2];            // xy yön, z şiddet
uniform vec4 uOcc[${OCC * 2}];   // x: q alt, y: q üst, z: ışık yönündeki yeri, w: güç
uniform vec4 uCone[${CONES}];    // xy uç noktası, zw yön
uniform vec4 uConeK[${CONES}];   // x: cos(yarım açı), y: uzunluk, z: şiddet
float sunLit(vec2 p, vec4 sun, int base){
  vec2 s = sun.xy;
  float c = dot(p, s), q = p.x*s.y - p.y*s.x;
  float r = length(p);
  // gezegenin kendi gölgesi: güneşin tersine uzanan karanlık huzme
  float w = 1.5 + max(0., -c)*.045;
  float dark = c < 0. ? 1. - smoothstep(uR - w, uR + w, abs(q)) : 0.;
  // diskin içi: yüzeyin aydınlığına göre
  if (r < uR) { float cc = c/max(r,1.); dark = mix(1. - smoothstep(-.10,.10,cc), dark, smoothstep(uR-3., uR, r)); }
  float sh = 0.;
  for (int i=0;i<${OCC};i++){
    vec4 o = base==0 ? uOcc[i] : uOcc[i+${OCC}];
    if (o.w <= 0.) continue;
    float d = o.z - c;                       // yapının arkasında ne kadar geride
    float e = 1.2 + max(0., d)*.05;          // uzaklaştıkça yumuşayan kenar
    float k = smoothstep(o.x-e, o.x+e, q) * (1.-smoothstep(o.y-e, o.y+e, q));
    k *= smoothstep(-2., 3., d);
    sh += k*o.w;                              // yan yana gölgelerin arası ışık sızdırmasın
  }
  sh = min(1., sh);
  if (r < uR - 4.) sh *= .55;
  return (1.-min(1., dark+sh))*sun.z;
}
void main(){
  float lit = sunLit(vP, uSun[0], 0);
  if (uSun[1].z > 0.) lit = max(lit, sunLit(vP, uSun[1], 1));
  float g = 0.;
  for (int i=0;i<${CONES};i++){
    if (uConeK[i].z <= 0.) continue;
    vec2 d = vP - uCone[i].xy; float L = length(d)+.001;
    float a = dot(d/L, uCone[i].zw);
    float k = smoothstep(uConeK[i].x-.02, uConeK[i].x+.015, a) * (1.-smoothstep(uConeK[i].y*.8, uConeK[i].y, L));
    g = max(g, k*uConeK[i].z);
  }
  gl_FragColor = vec4(lit, g, 0., 1.);
}`;

  /* ---- Gökyüzü: serigrafi afiş. Gündüz ışınlı, gece huzmesinin içi yıldızlı ---- */
  const FULL_VS = `
attribute vec2 aPos; varying vec2 vP; varying vec2 vL; uniform vec4 uArea; uniform vec4 uLA;
void main(){ vec2 k = aPos*.5+.5; k.y = 1.-k.y; vP = uArea.xy + k*uArea.zw; vL = (vP-uLA.xy)/uLA.zw; gl_Position = vec4(aPos,0.,1.); }`;
  const SKY_FS = HEAD + `
varying vec2 vP; varying vec2 vL;
uniform sampler2D uLight, uStars;
uniform vec3 uDayA, uDayB, uRay, uNightA, uNightB, uConeCol, uDusk;
uniform vec2 uSunPos, uRotCS; uniform float uTime, uR, uGrain, uDot, uNightAmt, uBeat;
float hash(vec2 p){ p = fract(p*vec2(123.34,456.21)); p += dot(p,p+45.32); return fract(p.x*p.y); }
void main(){
  vec4 L = texture2D(uLight, vL);
  vec2 d = vP - uSunPos;
  float ds = length(d);
  // gündüz: güneşten yayılan iki tonlu afiş ışınları
  float a = atan(d.y, d.x);
  float ray = sin(a*18. + uTime*.10);
  ray = smoothstep(-.06*200./max(ds,60.), .06*200./max(ds,60.), ray);
  vec3 day = mix(uDayA, uDayB, smoothstep(40., 620., ds));
  day = mix(day, uRay, ray*.42*(1.-smoothstep(120., 760., ds)*.55));
  // gece: dünyayla birlikte dönen yıldız dokusu
  vec2 sp = mat2(uRotCS.x, uRotCS.y, -uRotCS.y, uRotCS.x) * vP;
  vec4 st = texture2D(uStars, sp/512.);
  vec3 night = mix(uNightA, uNightB, smoothstep(uR*.8, uR*3.6, length(vP)));
  night += st.rgb * (.72 + .28*sin(uTime*2.2 + st.a*40.));
  // yarı ton (halftone) nokta geçişi: huzmenin kenarı baskı noktalarıyla erir
  vec2 g = mat2(.7071,.7071,-.7071,.7071) * vP / uDot;
  float dotv = length(fract(g)-.5);
  float lit = L.r;
  float ht = smoothstep(dotv-.10, dotv+.10, lit*.92 - .06);
  float k = clamp(mix(lit, ht, 1.-abs(lit*2.-1.)*.55), 0., 1.);
  vec3 col = mix(night, day, k);
  float edge = lit*(1.-lit)*4.;
  col = mix(col, uDusk, edge*.55);
  col += uConeCol * L.g * (.55 + .15*sin(uTime*30.));
  // kâğıt greni + köşe karartma
  col += (hash(floor(gl_FragCoord.xy*.5)) - .5) * uGrain;
  vec2 v = (vP - vec2(0.,40.))/vec2(330.,560.);
  col *= 1. - .30*smoothstep(.55, 1.5, dot(v,v));
  gl_FragColor = vec4(col, 1.);
}`;

  /* ---- Gezegen: dönen toprak kesiti + ortada dalgalanan kan haznesi ---- */
  const PLANET_VS = `
attribute vec2 aPos; varying vec2 vP; varying vec2 vL; uniform vec4 uView; uniform float uExt; uniform vec4 uLA;
void main(){ vP = aPos*uExt; vL = (vP-uLA.xy)/uLA.zw; gl_Position = vec4(vP*uView.xy+uView.zw,0.,1.); }`;
  const PLANET_FS = HEAD + `
varying vec2 vP; varying vec2 vL;
uniform sampler2D uLight, uSoil;
uniform vec2 uRotCS; uniform float uR, uExt, uCore, uFill, uTime, uSlosh, uBeat, uPx;
uniform vec3 uNightT, uDayT, uBloodA, uBloodB, uGlass;
void main(){
  float r = length(vP);
  vec2 q = mat2(uRotCS.x, uRotCS.y, -uRotCS.y, uRotCS.x) * vP;
  vec4 t = texture2D(uSoil, q/(uExt*2.)+.5);
  float lit = texture2D(uLight, vL).r;
  float cone = texture2D(uLight, vL).g;
  vec3 c = t.rgb * mix(uNightT, uDayT, lit) + t.rgb*cone*vec3(.9,.8,.5);
  float al = t.a;
  // çekirdek: kan haznesi
  float core = uCore * (1. + uBeat*.035);
  float inC = 1. - smoothstep(core-uPx, core+uPx, r);
  if (inC > 0.) {
    float lvl = mix(core*1.06, -core*1.06, uFill);
    float w1 = sin(vP.x*.085 + uTime*2.3)*2.6 + sin(vP.x*.041 - uTime*1.7)*3.2;
    float surf = lvl + w1*(.35+min(1.,abs(uSlosh)*.05)) + vP.x*uSlosh*.012;
    float liq = smoothstep(surf-uPx, surf+uPx, vP.y);
    float back = smoothstep(surf-5.-uPx, surf-5.+uPx, vP.y + sin(vP.x*.07 - uTime*1.9)*2.5);
    vec3 glass = uGlass * (.72 + .28*smoothstep(core, 0., r));
    vec3 blood = mix(uBloodA, uBloodB, smoothstep(surf, core, vP.y));
    blood += .10*smoothstep(.0,1.,1.-abs(vP.y-surf-3.)/3.);
    vec3 cc = mix(glass, uBloodB*.72, back*.9);
    cc = mix(cc, blood, liq);
    // cam parlaması
    float hl = smoothstep(3.5, 0., abs(length(vP - vec2(0.,1.)) - core*.86)) * smoothstep(.55,.95, dot(normalize(vP+.001), normalize(vec2(-.7,-.75))));
    cc += hl*.35;
    float rim = smoothstep(core-4.5, core-3., r);
    cc = mix(cc, uGlass*.45, rim*.85);
    c = mix(c, cc*t.a, inC);
  }
  gl_FragColor = vec4(c, al);
}`;

  /* ---- Sprite: önceden çarpılmış alfa, toplamalı parlama aynı yığında ---- */
  const SPR_VS = `
attribute vec2 aPos; attribute vec2 aUv; attribute vec4 aCol; attribute vec4 aFx;
uniform vec4 uView; uniform vec4 uLA;
varying vec2 vUv; varying vec4 vCol; varying vec4 vFx; varying vec2 vL;
void main(){ vUv=aUv; vCol=aCol; vFx=aFx; vL=(aPos-uLA.xy)/uLA.zw; gl_Position=vec4(aPos*uView.xy+uView.zw,0.,1.); }`;
  const SPR_FS = HEAD + `
varying vec2 vUv; varying vec4 vCol; varying vec4 vFx; varying vec2 vL;
uniform sampler2D uTex, uLight; uniform vec3 uNightT, uDayT;
void main(){
  vec4 c = texture2D(uTex, vUv) * vCol.a;
  c.rgb *= vCol.rgb;
  vec4 L = texture2D(uLight, vL);
  vec3 lit = c.rgb * (mix(uNightT, uDayT, L.r) + L.g*vec3(.75,.68,.38));
  c.rgb = mix(c.rgb, lit, vFx.x);
  c.rgb = mix(c.rgb, vec3(c.a), vFx.y);
  c.a *= vFx.z;
  gl_FragColor = c;
}`;

  function compile(gl, vs, fs) {
    const mk = (type, src) => {
      const s = gl.createShader(type);
      gl.shaderSource(s, src); gl.compileShader(s);
      if (!gl.getShaderParameter(s, gl.COMPILE_STATUS) && !gl.isContextLost()) throw new Error('shader: ' + gl.getShaderInfoLog(s));
      return s;
    };
    const p = gl.createProgram();
    gl.attachShader(p, mk(gl.VERTEX_SHADER, vs));
    gl.attachShader(p, mk(gl.FRAGMENT_SHADER, fs));
    ['aPos', 'aUv', 'aCol', 'aFx'].forEach((n, i) => gl.bindAttribLocation(p, i, n));
    gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS) && !gl.isContextLost()) throw new Error('link: ' + gl.getProgramInfoLog(p));
    const u = {};
    const n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS) || 0;
    for (let i = 0; i < n; i++) {
      const info = gl.getActiveUniform(p, i);
      const name = info.name.replace(/\[0\]$/, '');
      u[name] = gl.getUniformLocation(p, info.name);
    }
    return { p, u };
  }

  function create(canvas) {
    const opt = { alpha: false, antialias: false, depth: false, stencil: false, premultipliedAlpha: true, preserveDrawingBuffer: false, powerPreference: 'high-performance' };
    const gl = canvas.getContext('webgl', opt) || canvas.getContext('experimental-webgl', opt);
    if (!gl) return null;

    const R = {
      gl, canvas, lost: false, w: 0, h: 0, px: 1,
      onRestore: null,
      stats: { quads: 0, calls: 0 },
    };

    let prog, quadBuf, vbo, ibo, lightFbo, lightTex, texAtlas, texSoil, texStars, LW = 160, LH = 320;
    const buf = new ArrayBuffer(MAX_QUADS * 4 * VERT_BYTES);
    const f32 = new Float32Array(buf), u32 = new Uint32Array(buf);
    let nq = 0;

    // Kamera/ışık alanı (her karede ayarlanır)
    const view = new Float32Array(4);     // dünya -> klip
    const area = new Float32Array(4);     // ekranın kapladığı dünya dikdörtgeni
    const la = new Float32Array(4);       // ışık haritasının alanı (kenarda pay bırakır)
    const occ = new Float32Array(OCC * 2 * 4), suns = new Float32Array(8), cone = new Float32Array(CONES * 4), coneK = new Float32Array(CONES * 4);

    function texture(filter, wrap) {
      const t = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, filter || gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, wrap || gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, wrap || gl.CLAMP_TO_EDGE);
      return t;
    }

    function init() {
      prog = {
        light: compile(gl, LIGHT_VS, LIGHT_FS),
        sky: compile(gl, FULL_VS, SKY_FS),
        planet: compile(gl, PLANET_VS, PLANET_FS),
        spr: compile(gl, SPR_VS, SPR_FS),
      };
      quadBuf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      vbo = gl.createBuffer();
      ibo = gl.createBuffer();
      const idx = new Uint16Array(MAX_QUADS * 6);
      for (let i = 0, v = 0; i < idx.length; i += 6, v += 4) { idx[i] = v; idx[i + 1] = v + 1; idx[i + 2] = v + 2; idx[i + 3] = v; idx[i + 4] = v + 2; idx[i + 5] = v + 3; }
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
      gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW);

      lightTex = texture();
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, LW, LH, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      lightFbo = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, lightFbo);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, lightTex, 0);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);

      texAtlas = texture(gl.LINEAR);
      texSoil = texture(gl.LINEAR);
      texStars = texture(gl.LINEAR, gl.REPEAT);
      const one = new Uint8Array([0, 0, 0, 0]);
      [texAtlas, texSoil, texStars].forEach(t => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, one); });
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.disable(gl.DEPTH_TEST);
      gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    }
    init();

    canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); R.lost = true; }, false);
    canvas.addEventListener('webglcontextrestored', () => { init(); R.lost = false; if (R.onRestore) R.onRestore(); }, false);

    const upload = (t, src) => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); };
    R.setAtlas = c => upload(texAtlas, c);
    R.setSoil = c => upload(texSoil, c);
    R.setStars = c => upload(texStars, c);
    R.maxTexture = () => gl.getParameter(gl.MAX_TEXTURE_SIZE);

    R.resize = (w, h) => { if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; } R.w = w; R.h = h; };

    const LO = { aPos: 0, aUv: 1, aCol: 2, aFx: 3 };
    function bindQuad() {
      gl.bindBuffer(gl.ARRAY_BUFFER, quadBuf);
      gl.enableVertexAttribArray(LO.aPos);
      gl.disableVertexAttribArray(LO.aUv); gl.disableVertexAttribArray(LO.aCol); gl.disableVertexAttribArray(LO.aFx);
      gl.vertexAttribPointer(LO.aPos, 2, gl.FLOAT, false, 0, 0);
    }
    const tex = (unit, t, loc) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc, unit); };

    /* Sahnenin arka planını çizer.
       s: {scale, cx, cy (piksel), R, suns:[{x,y,k}], occ:[{sun,q0,q1,c,k}], cones:[{x,y,dx,dy,cos,len,k}],
           pal, rot, time, core, fill, slosh, beat, sunPos, ext} */
    R.begin = s => {
      nq = 0; R.stats.quads = 0; R.stats.calls = 0;
      const w = R.w, h = R.h, k = s.scale;
      R.px = 1 / k;
      view[0] = 2 * k / w; view[1] = -2 * k / h; view[2] = 2 * s.cx / w - 1; view[3] = 1 - 2 * s.cy / h;
      area[0] = -s.cx / k; area[1] = -s.cy / k; area[2] = w / k; area[3] = h / k;
      la[0] = area[0]; la[1] = area[1]; la[2] = area[2]; la[3] = area[3];

      suns.fill(0); occ.fill(0); cone.fill(0); coneK.fill(0);
      for (let i = 0; i < 2 && i < s.suns.length; i++) { suns[i * 4] = s.suns[i].x; suns[i * 4 + 1] = s.suns[i].y; suns[i * 4 + 2] = s.suns[i].k; }
      const cnt = [0, 0];
      for (const o of s.occ) { const j = cnt[o.sun]; if (j >= OCC) continue; cnt[o.sun]++; const b = (o.sun * OCC + j) * 4; occ[b] = o.q0; occ[b + 1] = o.q1; occ[b + 2] = o.c; occ[b + 3] = o.k; }
      for (let i = 0; i < CONES && i < s.cones.length; i++) { const c = s.cones[i]; cone[i * 4] = c.x; cone[i * 4 + 1] = c.y; cone[i * 4 + 2] = c.dx; cone[i * 4 + 3] = c.dy; coneK[i * 4] = c.cos; coneK[i * 4 + 1] = c.len; coneK[i * 4 + 2] = c.k; }

      // 1) ışık haritası
      gl.disable(gl.BLEND);
      bindQuad();
      gl.bindFramebuffer(gl.FRAMEBUFFER, lightFbo);
      gl.viewport(0, 0, LW, LH);
      let P = prog.light; gl.useProgram(P.p);
      gl.uniform4fv(P.u.uArea, la); gl.uniform1f(P.u.uR, s.R);
      gl.uniform4fv(P.u.uSun, suns); gl.uniform4fv(P.u.uOcc, occ); gl.uniform4fv(P.u.uCone, cone); gl.uniform4fv(P.u.uConeK, coneK);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      gl.bindFramebuffer(gl.FRAMEBUFFER, null);

      // 2) gökyüzü
      gl.viewport(0, 0, w, h);
      P = prog.sky; gl.useProgram(P.p);
      const pal = s.pal;
      gl.uniform4fv(P.u.uArea, area); gl.uniform4fv(P.u.uLA, la);
      tex(0, lightTex, P.u.uLight); tex(1, texStars, P.u.uStars);
      gl.uniform3fv(P.u.uDayA, pal.dayA); gl.uniform3fv(P.u.uDayB, pal.dayB); gl.uniform3fv(P.u.uRay, pal.ray);
      gl.uniform3fv(P.u.uNightA, pal.nightA); gl.uniform3fv(P.u.uNightB, pal.nightB); gl.uniform3fv(P.u.uDusk, pal.dusk);
      gl.uniform3fv(P.u.uConeCol, pal.cone);
      gl.uniform2f(P.u.uSunPos, s.sunPos.x, s.sunPos.y);
      gl.uniform2f(P.u.uRotCS, Math.cos(-s.rot), Math.sin(-s.rot));
      gl.uniform1f(P.u.uTime, s.time % 1000); gl.uniform1f(P.u.uR, s.R); gl.uniform1f(P.u.uGrain, pal.grain || 0.035); gl.uniform1f(P.u.uDot, 5.5);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);

      // 3) gezegen
      gl.enable(gl.BLEND);
      P = prog.planet; gl.useProgram(P.p);
      gl.uniform4fv(P.u.uView, view); gl.uniform4fv(P.u.uLA, la);
      tex(0, lightTex, P.u.uLight); tex(1, texSoil, P.u.uSoil);
      gl.uniform1f(P.u.uExt, s.ext); gl.uniform1f(P.u.uR, s.R); gl.uniform1f(P.u.uPx, R.px);
      gl.uniform2f(P.u.uRotCS, Math.cos(-s.rot), Math.sin(-s.rot));
      gl.uniform1f(P.u.uCore, s.core); gl.uniform1f(P.u.uFill, s.fill); gl.uniform1f(P.u.uTime, s.time % 1000); gl.uniform1f(P.u.uSlosh, s.slosh); gl.uniform1f(P.u.uBeat, s.beat);
      gl.uniform3fv(P.u.uNightT, pal.nightT); gl.uniform3fv(P.u.uDayT, pal.dayT);
      gl.uniform3fv(P.u.uBloodA, pal.bloodA); gl.uniform3fv(P.u.uBloodB, pal.bloodB); gl.uniform3fv(P.u.uGlass, pal.glass);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      R._pal = pal;
    };

    function flush() {
      if (!nq) return;
      const P = prog.spr; gl.useProgram(P.p);
      gl.uniform4fv(P.u.uView, view); gl.uniform4fv(P.u.uLA, la);
      tex(0, lightTex, P.u.uLight); tex(1, texAtlas, P.u.uTex);
      gl.uniform3fv(P.u.uNightT, R._pal.nightS || R._pal.nightT); gl.uniform3fv(P.u.uDayT, R._pal.dayS || R._pal.dayT);
      gl.bindBuffer(gl.ARRAY_BUFFER, vbo);
      gl.bufferData(gl.ARRAY_BUFFER, new Uint8Array(buf, 0, nq * 4 * VERT_BYTES), gl.DYNAMIC_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ibo);
      gl.enableVertexAttribArray(0); gl.enableVertexAttribArray(1); gl.enableVertexAttribArray(2); gl.enableVertexAttribArray(3);
      gl.vertexAttribPointer(0, 2, gl.FLOAT, false, VERT_BYTES, 0);
      gl.vertexAttribPointer(1, 2, gl.FLOAT, false, VERT_BYTES, 8);
      gl.vertexAttribPointer(2, 4, gl.UNSIGNED_BYTE, true, VERT_BYTES, 16);
      gl.vertexAttribPointer(3, 4, gl.UNSIGNED_BYTE, true, VERT_BYTES, 20);
      gl.drawElements(gl.TRIANGLES, nq * 6, gl.UNSIGNED_SHORT, 0);
      R.stats.quads += nq; R.stats.calls++;
      nq = 0;
    }
    R.end = flush;

    /* Ham dörtgen: köşeler saat yönünde (sol üst, sağ üst, sağ alt, sol alt).
       col: 0xAABBGGRR (küçük uçlu RGBA), fx: 0xRR(alfa)(flash)(lit) paketli */
    R.quad = (x0, y0, x1, y1, x2, y2, x3, y3, u0, v0, u1, v1, col, fx) => {
      if (nq >= MAX_QUADS) flush();
      let o = nq * 24; // 4 köşe * 6 kelime
      f32[o] = x0; f32[o + 1] = y0; f32[o + 2] = u0; f32[o + 3] = v0; u32[o + 4] = col; u32[o + 5] = fx; o += 6;
      f32[o] = x1; f32[o + 1] = y1; f32[o + 2] = u1; f32[o + 3] = v0; u32[o + 4] = col; u32[o + 5] = fx; o += 6;
      f32[o] = x2; f32[o + 1] = y2; f32[o + 2] = u1; f32[o + 3] = v1; u32[o + 4] = col; u32[o + 5] = fx; o += 6;
      f32[o] = x3; f32[o + 1] = y3; f32[o + 2] = u0; f32[o + 3] = v1; u32[o + 4] = col; u32[o + 5] = fx;
      nq++;
    };
    return R;
  }

  /* Renk paketleme: [r,g,b] 0..1 + alfa -> 0xAABBGGRR */
  const pack = (r, g, b, a) => (((a * 255 & 255) << 24) | ((b * 255 & 255) << 16) | ((g * 255 & 255) << 8) | (r * 255 & 255)) >>> 0;
  // lit: ortam ışığından etkilenme, flash: beyaza boyama, add: true ise toplamalı parlama
  const packFx = (lit, flash, add) => ((255 << 24) | ((add ? 0 : 255) << 16) | ((flash * 255 & 255) << 8) | (lit * 255 & 255)) >>> 0;

  DD.GL = { create, pack, packFx, MAX_QUADS };
})(window.DD = window.DD || {});
