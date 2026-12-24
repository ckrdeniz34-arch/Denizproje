/* Su: göl ve nehir. Gökyüzünü ve ay izini yansıtır, kıyıda saydamlaşır; vampir toprağında kan kızılına döner. */
(function (KD) {
  'use strict';
  const T = THREE, S = KD.Su = { SU: null };
  S.kot = (x, z) => { const D = KD.DUNYA, n = S.n, i = Math.floor((x / D.boy + 0.5) * n), j = Math.floor((z / D.boy + 0.5) * n); return i < 0 || j < 0 || i >= n || j >= n ? -99 : S.SU[j * n + i]; }; // su yüzeyi kotu (-99: su yok)
  // SU: n x n ızgarada su kotu. Izgara hücrelerinden ağ kurar.
  S.kur = (SU, n, dalga) => {
    S.SU = SU; S.n = n; const D = KD.DUNYA, h = D.boy / n, p = [], ix = [], id = new Int32Array((n + 1) * (n + 1)).fill(-1), var_ = (i, j) => i >= 0 && j >= 0 && i < n && j < n && SU[j * n + i] > -50;
    const kose = (i, j) => { const q = j * (n + 1) + i; if (id[q] >= 0) return id[q]; let s = 0, c = 0; for (let b = -1; b < 1; b++) for (let a = -1; a < 1; a++) if (var_(i + a, j + b)) { s += SU[(j + b) * n + i + a]; c++; } p.push(i * h - D.yari, s / c, j * h - D.yari); return id[q] = p.length / 3 - 1; };
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) if (var_(i, j)) { const a = kose(i, j), b = kose(i, j + 1), c = kose(i + 1, j + 1), d = kose(i + 1, j); ix.push(a, b, c, a, c, d); }
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(p), 3)); g.setIndex(new T.BufferAttribute(new Uint32Array(ix), 1));
    const m = KD.C.malzeme('in vec3 position; uniform mat4 projectionMatrix, viewMatrix; out vec3 vP; void main(){ vP = position; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }', `in vec3 vP; uniform sampler2D uDalga; uniform vec3 uAyDisk; uniform float uKan;
void main(){ float der = vP.y - yukseklik(vP.xz); if (der < -.05) discard; vec4 b = bolge(vP.xz); vec3 v = normalize(uGoz - vP); float L = distance(uGoz, vP); vec2 w = vP.xz; vec2 n = (texture(uDalga, w * .055 + uZaman * vec2(.010, .014)).xy + texture(uDalga, w * .13 - uZaman * vec2(.018, .007)).xy + texture(uDalga, w * .021 + uZaman * vec2(-.004, .006)).xy * 1.3) * 2. - 3.3; float k = .20 / (1. + L * .010); vec3 N = normalize(vec3(n.x * k, 1., n.y * k));
  vec3 r = reflect(-v, N); r.y = abs(r.y) + .02; vec3 sis = kar3(uSis3, b), ust = mix(vec3(.012, .022, .055), vec3(.040, .009, .022), uKan), orta = mix(vec3(.045, .080, .165), vec3(.140, .032, .060), uKan); vec3 gk = mix(sis * 1.1 + orta * .3, mix(orta, ust, smoothstep(.1, .6, r.y)), smoothstep(.02, .24, r.y)); vec3 ay = mix(vec3(.93, .96, 1.), vec3(1., .32, .22), uKan); float md = max(dot(r, uAyDisk), 0.); gk += ay * (pow(md, 260.) * 3.2 + pow(md, 26.) * .20);
  float f = .03 + .97 * pow(1. - max(dot(v, N), 0.), 5.); vec3 dip = kar3(vec3[3](vec3(.006, .020, .028), vec3(.055, .004, .008), vec3(.006, .030, .036)), b); vec3 c = mix(dip, gk, clamp(f * 1.2 + .05, 0., 1.)); float kop = smoothstep(.30, .02, der + (n.x + n.y) * .05) * (.4 + .6 * step(.0, sin(der * 34. - uZaman * 1.6 + n.x * 3.))); c = mix(c, ay * .30 * (.6 + .4 * uAyRenk), kop * .35); 
  float al = clamp(der * 1.6 + f, 0., 1.) * smoothstep(-.05, .10, der); vec3 q = sisle(c, vP, b); cikti = vec4(ton(q) + tit(), 1.); cikti.a = al; }`, { uniforms: { uDalga: { value: dalga }, uAyDisk: KD.U.uAyDisk, uKan: KD.U.uKan }, ayar: { transparent: true, depthWrite: false } });
    m.blending = T.CustomBlending; m.blendSrc = T.SrcAlphaFactor; m.blendDst = T.OneMinusSrcAlphaFactor; m.blendSrcAlpha = T.ZeroFactor; m.blendDstAlpha = T.OneMinusSrcAlphaFactor; S.mesh = new T.Mesh(g, m); S.mesh.frustumCulled = false; S.mesh.renderOrder = 60; KD.C.sahne.add(S.mesh);
  };
})(window.KD);
