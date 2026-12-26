
  /* ==================== (3) ÇİZİM ==================== */
  const T = typeof THREE !== 'undefined' ? THREE : null, u = v => ({ value: v }), NDEG = 12, EN = NK * 3 + NDEG, DEG0 = NK * 3, G = AD.G = { dok: null, bilgi: null };
  // görüntü düzeyi [D, O, Y]: golge: devin kendi gölge haritası, ince: yakında taşın ince dokusu, esik: ayrıntı düzeyinin değiştiği uzaklık (m), yorgan: kar plakası sayısının karesi
  AD.CIZ = [{ golge: 512, ince: 0, esik: [0, 130] }, { golge: 768, ince: 1, esik: [70, 230] }, { golge: 1024, ince: 1, esik: [125, 330] }]; const ciz = () => AD.CIZ[KK.Kalite ? KK.Kalite.duzey : 2] || AD.CIZ[2];
  // değer noktaları: 0 göz, genel kor, taze kar 0-1, vuruş parlaması   1 ıslaklık, uyku, zaman, -   2 3 boş   4-11 levhalar: erime 0-1, yatağın ısısı, ıslaklık, var mı
  const KOSE = `/* tek kemik dokusu: üst satır bu kare, alt satır geçen kare (sırayla yer değiştirir) */
in vec4 poz, nor, teg, ka; in uvec4 kb; in vec2 uv; uniform highp sampler2D uKem; uniform vec3 uKA, uKB; uniform vec2 uSat;
vec4 kn(int x, int y){ return texelFetch(uKem, ivec2(x, y), 0); }
#define DEG(i) kn(${DEG0} + i, int(uSat.x))
int bolge(){ return int(floor(poz.w * 32767. + .5)) & 7; } int levNo(){ return int(floor(poz.w * 32767. + .5)) >> 3; }
void deri(int y, out vec4 a, out vec4 b, out vec4 c){ ivec4 k = ivec4(kb) * 3; a = kn(k.x, y) * ka.x; b = kn(k.x + 1, y) * ka.x; c = kn(k.x + 2, y) * ka.x; if (ka.y > 0.) { a += kn(k.y, y) * ka.y; b += kn(k.y + 1, y) * ka.y; c += kn(k.y + 2, y) * ka.y; } float s = ka.x + ka.y; a /= s; b /= s; c /= s; }
vec3 dinlenme(vec4 L){ vec3 p = uKA + uKB * (poz.xyz * .5 + .5); 
#ifdef BUZ
  /* eriyen levha incelir, büzülür */
  p -= nor.xyz * L.x * .45;
#endif
  return p; }
vec3 yerBul(int y){ int n = levNo(); vec4 L = n > 0 ? DEG(3 + n) : vec4(0.), a, b, c; deri(y, a, b, c); vec4 p = vec4(dinlenme(L), 1.); return vec3(dot(a, p), dot(b, p), dot(c, p)); }
`, VS = KOSE + `out vec3 vP, vN, vT, vR, vY; out vec2 vUv; out vec4 vS; flat out vec4 vG, vE; flat out vec2 vB;
void main(){ int y = int(uSat.x), n = levNo(); vec4 L = n > 0 ? DEG(3 + n) : vec4(0.), a, b, c; deri(y, a, b, c); vec3 q = dinlenme(L); vec4 p = vec4(q, 1.); vP = vec3(dot(a, p), dot(b, p), dot(c, p)); vN = vec3(dot(a.xyz, nor.xyz), dot(b.xyz, nor.xyz), dot(c.xyz, nor.xyz)); vT = vec3(dot(a.xyz, teg.xyz), dot(b.xyz, teg.xyz), dot(c.xyz, teg.xyz)); vR = q; vY = nor.xyz; vUv = uv; int bo = bolge(); vB = vec2(float(bo), n > 0 ? 1. : 0.);
  vS = vec4(L.y * nor.w, L.z * nor.w, sign(teg.w), L.w * nor.w);
#ifdef BUZ
  vS = vec4(L.xyz, sign(teg.w));
#endif
  vG = DEG(0); vE = DEG(1); gl_Position = uGP * vec4(vP, 1.); }`;
  const BILD = `in vec3 vP, vN, vT, vR, vY; in vec2 vUv; in vec4 vS; flat in vec4 vG, vE; flat in vec2 vB; uniform sampler2D uRenkD, uNorD, uEkD, uDet; uniform float uInce;
`, GOLGE = `uniform highp sampler2DShadow uDevG; uniform mat4 uDevM; uniform vec4 uDevA;
/* devin kendi gölgesi: kolu gövdesine, başı göğsüne düşer */
float devGolge(vec3 P, vec3 N){ if (uDevA.y < .5) return 1.; vec3 c = (uDevM * vec4(P + N * .20, 1.)).xyz; if (max(abs(c.x - .5), abs(c.y - .5)) > .496 || c.z < 0.) return 1.; c.z = min(c.z, 1.) - uDevA.z; float a = pikselGur() * TAU; vec2 d = vec2(cos(a), sin(a)) * uDevA.x * 1.6, f = vec2(-d.y, d.x); return .25 * (texture(uDevG, vec3(c.xy + d * .4, c.z)) + texture(uDevG, vec3(c.xy - d * .7, c.z)) + texture(uDevG, vec3(c.xy + f * .85, c.z)) + texture(uDevG, vec3(c.xy - f, c.z))); }
/* kar: güneşte krem, gölgede derin mavi (js/13k-kar.js ile aynı renk) */
const vec3 KAR = vec3(.84, .86, .885);
`, YUZ = `vec3 yuzYon(vec2 nx, vec3 N, float s){ vec3 Ty = vT - N * dot(vT, N); float l = dot(Ty, Ty); if (l < 1e-8) return N; Ty *= inversesqrt(l); vec3 B = cross(N, Ty) * s; return normalize(Ty * nx.x + B * nx.y + N * sqrt(max(1. - dot(nx, nx), .04))); }
/* ince doku dinlenme uzayında üç yandan serilir: tabakalar yatay kalır, dikiş görünmez. rg yön, b oyuk, a gürültü */
vec4 serme(vec3 r, float s, vec3 dx, vec3 dy){ vec3 w = abs(vY); r *= s; dx *= s; dy *= s; if (w.y > .72) return textureGrad(uDet, r.xz, dx.xz, dy.xz); float k = smoothstep(.40, .60, w.x / (w.x + w.z + 1e-4)); vec4 a = vec4(0.); if (k > .01) a += textureGrad(uDet, r.zy, dx.zy, dy.zy) * k; if (k < .99) a += textureGrad(uDet, r.xy, dx.xy, dy.xy) * (1. - k); return a; }
vec3 korIsik(float k){ k = max(k, 0.); return vec3(1., .20 + .34 * k, .022 + .10 * k * k) * (k * k * 11. + k * 1.1); }
`, ORTAK = BILD + GOLGE + YUZ;
  // taş, eklem buzu, demir, göz, kule taşı
  const FS = ORTAK + `
void main(){ vec3 V = uGoz - vP; float uz = length(V); V /= uz; vec3 N0 = normalize(vN); float bo = vB.x;
  if (bo > 3.5 && bo < 4.5) { /* göz: derin oyukta mavi ışık */ float nv = clamp(dot(N0, V), 0., 1.), q = vG.x * (.93 + .07 * sin(uZaman.x * 7.3)), c = pow(nv, 2.2); vec3 l = mix(vec3(.03, .22, .85), vec3(.55, .88, 1.), c * min(q, 1.)) * (q * q * (.7 + 6.5 * c)) + vec3(.012, .016, .020); oRenk = cik(sis(l, vP)); return; }
  vec3 nt = texture(uNorD, vUv).xyz, ek = texture(uEkD, vUv).rgb, c = texture(uRenkD, vUv).rgb * .86; vec2 nx = nt.xy * 2. - 1.; float oy = ek.g, pz = ek.r, ya = ek.b, kn = .5; bool tas = bo < .5, buzlu = bo > 2.5 && bo < 3.5, demir = bo > 1.5 && bo < 2.5;
  if (buzlu) { c = mix(vec3(dot(c, vec3(.33))), c, .38) * .52; pz = max(pz, .58); }
  { vec3 dx = dFdx(vR), dy = dFdy(vR); float iri = 1. - smoothstep(90., 260., uz); vec4 d = serme(vR, .125, dx, dy); kn = d.a; float g = demir ? .25 : buzlu ? 1.35 : 1.; nx += (d.xy * 2. - 1.) * (.62 * iri * g); c *= mix(1., .52 + .92 * d.b, (.35 + .65 * iri) * g); oy *= mix(1., .70 + .42 * d.b, iri * g);
    if (uInce > .5 && uz < 70.) { float yk = 1. - smoothstep(22., 70., uz); vec4 e = serme(vR + 3.7, .52, dx, dy); nx += (e.xy * 2. - 1.) * (.55 * yk * g); c *= mix(1., .62 + .72 * e.b, yk * g); kn = mix(kn, e.a, .35 * yk); } }
  /* eski kar çıkıntılarda durur, uykuda taze kar her yanını örter; ısınan yer çıplak ve ıslaktır */
  float mik = vG.z, isl = clamp(vS.y + vE.x, 0., 1.); vec3 N = yuzYon(nx, N0, vS.z); float sicak = 1. - smoothstep(.08, .55, max(isl, vS.x * 1.2)), k = 0.; if (!demir || mik > .5) { float es = smoothstep(.60 - .30 * mik, .74 - .22 * mik, nt.z + (kn - .5) * .42), ye = smoothstep(.30, .52, N.y * .55 + N0.y * .45 + (kn - .5) * .46 - (1. - mik) * .62); k = max(es * (demir ? .4 : 1.), ye) * sicak; }
  c = mix(c, KAR, k); c *= 1. - .55 * isl * (1. - k); pz = mix(mix(pz, .16 + .2 * kn, isl * .85), .86, k); N = normalize(mix(N, N0, .78 * k)); oy = mix(oy, 1., .35 * k);
  Yuzey y = yuzey(vP, N, c, clamp(pz, .08, 1.)); y.ao = oy; if (demir) y.metal = .30 * (1. - smoothstep(.45, .70, pz)) * (1. - k); y.gecir = k * .16 + (buzlu ? .05 : 0.); y.gecRenk = mix(vec3(.10, .18, .22), vec3(.42, .60, .82), k);
  float nl = dot(N0, uGunYon), g = nl > -.35 ? gunes(vP + N0 * .05, N0) : 0.; if (g > .003) g *= devGolge(vP, N0); vec3 l = isikla(y, g); l += c * k * ortam(N) * oy * vec3(-.10, -.015, .11) * (1. - g);
  /* kar sekmesi: yerdeki güneşli kar gövdeyi alttan doldurur */
  l += c * uGunRenk * vec3(.80, .84, .88) * (max(uGunYon.y, .05) * .24 / PI) * (.55 - .45 * N.y) * oy * vE.w;
  /* kor: eriyen levhanın yatağında ve yaralandıkça bütün gövdedeki yarıklarda */
  float isi = max(vS.x, vG.y), nb = .80 + .20 * sin(uZaman.x * 2.6 + vR.y * .55 + vR.x * .3) + .25 * (kn - .5); if (isi > .004) { float e = smoothstep(.12, .95, ya) * min(isi * 1.15, 1.5) * nb; l += korIsik(e) * (1. - .6 * k); l += c * vec3(6., 1.7, .30) * (vS.x * vS.x * (.10 + .5 * ya) * oy); }
  if (vG.w > .004) { float nv = clamp(dot(N, V), 0., 1.); l += vec3(5., 2.0, .7) * vG.w * (pow(1. - nv, 3.) * .5 + .05); }
  oRenk = cik(sis(l, vP)); }`;
  // buz: levhalar ve sarkıtlar. Işık içine girer, çatlaklar derinde görünür; erirken cilalanır, delinir, arkasındaki kor sızar
  const FSB = ORTAK + `
void main(){ vec3 V = uGoz - vP; float uz = length(V); V /= uz; vec3 N0 = normalize(vN); float er = vS.x, sr = step(5.5, vB.x); vec3 nt = texture(uNorD, vUv).xyz, ek = texture(uEkD, vUv).rgb, c = texture(uRenkD, vUv).rgb, dx = dFdx(vR), dy = dFdy(vR); vec2 nx = nt.xy * 2. - 1.; vec4 d = serme(vR, .31, dx, dy); float yk = 1. - smoothstep(40., 170., uz);
  if (er > .001) { float n = d.a * .62 + ek.g * .16 + nt.z * .22; if (n < er * 1.06 - .10) discard; }
  nx = nx * (1.25 - .7 * er) + (d.xy * 2. - 1.) * .50 * yk * (1. - er); vec3 N = yuzYon(nx, N0, vS.w); float nv = clamp(dot(N, V), 0., 1.);
  /* içeride iki kat çatlak ve kabarcık: bakışa göre kayar, buzun kalınlığı görünür */
  vec3 Vr = V - N0 * dot(V, N0); vec3 q1 = vR - Vr * (.9 / max(nv, .35)), q2 = vR - Vr * (2.1 / max(nv, .35)); vec4 d1 = serme(q1.zxy, .20, dx.zxy, dy.zxy), d2 = serme(q2, .13, dx, dy); float ic = 1. - smoothstep(.10, .42, d1.b); float ic2 = 1. - smoothstep(.12, .50, d2.b);
  float beyaz = clamp(dot(c, vec3(.4)) * 1.5 - .12 + (d.a - .5) * .3, 0., 1.), kr = smoothstep(.50, .78, nt.z + (d.a - .5) * .5 + max(N.y, 0.) * .30) * (1. - smoothstep(.05, .35, er)) * (1. - sr * .6);
  vec3 derin = mix(vec3(.018, .050, .074), vec3(.120, .200, .235), clamp(d2.a * 1.1 - .1 + ic2 * .35, 0., 1.)); derin = mix(derin, vec3(.33, .42, .46), ic * .55); derin = mix(derin, vec3(.30, .38, .42), sr * .75); float kir = smoothstep(.42, .74, d.a * .62 + d1.a * .38 + .10 * nv) * (1. - er) * (1. - sr * .5); derin = mix(derin, vec3(.56, .63, .67), kir * .75); float gri = dot(c, vec3(.33)); vec3 dr = mix(derin, mix(vec3(gri), c, .55) * .95 + vec3(.015), .26 + .50 * beyaz * (1. - er)); dr = mix(dr, KAR, kr);
  Yuzey y = yuzey(vP, N, dr, clamp(mix(mix(mix(.30, .62, kir), .07, smoothstep(.02, .30, er)), .85, kr), .05, 1.)); y.ao = mix(ek.g, 1., .25); y.gecir = .36 * (1. - kr) + sr * .30; y.gecRenk = mix(vec3(.11, .22, .28), vec3(.42, .54, .59), max(ic, sr));
  float g = gunes(vP + N0 * .05, N0) * devGolge(vP, N0); vec3 l = isikla(y, g);
  /* içinden kırılan gök */
  vec3 Rf = refract(-V, N, .76); l += yansi(Rf, .30) * vec3(.05, .125, .16) * (1. - kr) * (.35 + .65 * nv) * (1. - .5 * beyaz); l += dr * kr * ortam(N) * vec3(-.10, -.015, .11) * (1. - g);
  /* nefesin değdiği buz ıslak parlar; incelen yerden arkasındaki kor sızar */
  float is = vS.y; if (is > .004) { float ince = smoothstep(.10, .85, er + (.5 - d.a) * .5); l += korIsik(is * (ince * .85 + ic * .30)) * vec3(.9, .85, .9); } if (er > .001) { float n = d.a * .62 + ek.g * .16 + nt.z * .22, k2 = 1. - smoothstep(0., .10, n - (er * 1.06 - .10)); l += vec3(1.3, .62, .22) * k2 * (.4 + is); }
  if (vG.w > .004) l += vec3(4., 2.2, 1.2) * vG.w * pow(1. - nv, 3.) * .5;
  oRenk = cik(sis(l, vP)); }`;

  /* ---------------- omuz çamları ---------------- rüzgârda sallanan bodur çamlar; devin hareketiyle geriye yatar */
  const CVS = `in vec3 position, normal; in vec2 uv; in vec4 aE; uniform highp sampler2D uKem; uniform vec2 uSat; uniform vec4 uCam; vec4 kn(int x, int y){ return texelFetch(uKem, ivec2(x, y), 0); }
vec3 camYer(int y, float z, out vec3 n){ int k = int(aE.x + .5) * 3; vec4 a = kn(k, y), b = kn(k + 1, y), c = kn(k + 2, y), p = vec4(position, 1.); n = vec3(dot(a.xyz, normal), dot(b.xyz, normal), dot(c.xyz, normal)); vec3 q = vec3(dot(a, p), dot(b, p), dot(c, p)); float s = aE.y * aE.y; q += vec3(sin(z * 1.9 + aE.z) + .5 * sin(z * 4.3 + aE.z * 2.), .15 * sin(z * 3.1 + aE.z), cos(z * 1.6 + aE.z * 1.7)) * .10 * s * (1. + uRuzgar.z * .05) - uCam.xyz * s; return q; }
`;
  const camKur = L => { // [kemik, x, y, z, boy, dönüş]
    const P = [], N = [], U = [], E = [], I = [], r = M.RNG(5); let n = 0; const kose = (x, y, z, nx, ny, nz, a, b, k, s, f) => { P.push(x, y, z); N.push(nx, ny, nz); U.push(a, b); E.push(k, s, f, 0); return n++; };
    for (const [k, x, y, z, b, d] of L) { const f = r() * 6, ex = (r() - .5) * .5, ez = (r() - .5) * .5, yo = t => [x + ex * b * t * t + sin(t * 4 + f) * .05 * b, y + b * t, z + ez * b * t * t + cos(t * 3 + f) * .05 * b];
      let on = -1; for (let i = 0; i <= 3; i++) { const t = i / 3 * .96, p = yo(t), rr = b * .035 * (1 - t * .85) + .015; for (let j = 0; j < 4; j++) { const a = j / 4 * TAU + d; const q = kose(p[0] + cos(a) * rr, p[1], p[2] + sin(a) * rr, cos(a), .1, sin(a), .02 + .06 * (j & 1), t, k, t, f); if (j === 0) { if (on >= 0) for (let m = 0; m < 4; m++) { const a0 = on + m, a1 = on + (m + 1) % 4, b0 = q + m, b1 = q + (m + 1) % 4; I.push(a0, b0, a1, a1, b0, b1); } on = q; } } }
      const kat = 5 + (b > 3 ? 2 : 0); for (let i = 0; i < kat; i++) { const t = .22 + .74 * i / (kat - 1), p = yo(t), R = b * (.46 * (1 - t) + .13) * (.85 + r() * .4), m = 3 + (i < 3 ? 1 : 0); for (let j = 0; j < m; j++) { const a = d + j / m * TAU + i * 1.1 + r() * .7, ca = cos(a), sa = sin(a), dus = .30 + r() * .3 - t * .3, g = R * .62, v = (r() * 2 | 0) * .5, u0 = .1; const n0 = [ca * .35, .88, sa * .35], q = kose(p[0] - ca * .05 * b - sa * g * .35, p[1] + .03 * b, p[2] - sa * .05 * b + ca * g * .35, ...n0, u0, v, k, t, f); kose(p[0] - ca * .05 * b + sa * g * .35, p[1] + .03 * b, p[2] - sa * .05 * b - ca * g * .35, ...n0, u0, v + .5, k, t, f); kose(p[0] + ca * R - sa * g, p[1] - dus * R, p[2] + sa * R + ca * g, ...n0, 1, v, k, Math.min(1, t + .25), f); kose(p[0] + ca * R + sa * g, p[1] - dus * R, p[2] + sa * R - ca * g, ...n0, 1, v + .5, k, Math.min(1, t + .25), f); I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2);
        const n1 = [-sa * .8, .5, ca * .8], w = g * .55, q1 = kose(p[0] - ca * .05 * b, p[1] + .03 * b + w * .4, p[2] - sa * .05 * b, ...n1, u0, v, k, t, f); kose(p[0] - ca * .05 * b, p[1] + .03 * b - w * .4, p[2] - sa * .05 * b, ...n1, u0, v + .5, k, t, f); kose(p[0] + ca * R, p[1] - dus * R + w, p[2] + sa * R, ...n1, 1, v, k, Math.min(1, t + .25), f); kose(p[0] + ca * R, p[1] - dus * R - w, p[2] + sa * R, ...n1, 1, v + .5, k, Math.min(1, t + .25), f); I.push(q1, q1 + 1, q1 + 2, q1 + 1, q1 + 3, q1 + 2); } } } /* dik kart: yandan bakınca dal çıplak kalmasın */
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(U), 2)); g.setAttribute('aE', new T.BufferAttribute(new Float32Array(E), 4)); g.setIndex(new T.BufferAttribute(new Uint16Array(I), 1)); return g; };
  // iğneli dal resmi: sol kenarda kabuk, sağda iki değişik dal; r ton, g kar, a doluluk
  const dalDoku = () => { const W = 256, H2 = 256, d = new Uint8Array(W * H2 * 4), r = M.RNG(31), cizgi = (x0, y0, x1, y1, kal, ton, kar) => { const n = Math.ceil(uz3(x1 - x0, y1 - y0, 0) * 1.4) + 1; for (let i = 0; i <= n; i++) { const t = i / n, x = x0 + (x1 - x0) * t, y = y0 + (y1 - y0) * t, k = kal * (1 - t * .6); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) { const X = Math.round(x) + a, Y = Math.round(y) + b; if (X < 26 || X >= W || Y < 0 || Y >= H2) continue; const m = clamp(k - uz3(X - x, Y - y, 0) + .6, 0, 1), o = (Y * W + X) * 4; if (m * 255 > d[o + 3]) { d[o] = ton * 255; d[o + 1] = kar * 255; d[o + 3] = m * 255; } } } };
    for (let v = 0; v < 2; v++) { const y0 = v * 128 + 64; for (let q = 0; q < 19; q++) { const t = q / 18, x = 26 + t * 200, ac = (q % 2 ? 1 : -1) * (.55 + r() * .35), L = (58 - 30 * t) * (.7 + r() * .4), xe = x + cos(ac) * L, ye = y0 + sin(ac) * L; cizgi(x, y0, xe, ye, 1.4, .10, 0); for (let i = 0; i < 26; i++) { const s = r(), a = ac + (r() < .5 ? 1 : -1) * (.45 + r() * .5), l = 7 + r() * 9; cizgi(x + (xe - x) * s, y0 + (ye - y0) * s, x + (xe - x) * s + cos(a) * l, y0 + (ye - y0) * s + sin(a) * l, .75, .35 + r() * .65, r() < .30 ? 1 : 0); } } cizgi(26, y0, 238, y0, 2, .08, 0); for (let i = 0; i < 60; i++) { const s = 26 + r() * 215, a = (r() < .5 ? 1 : -1) * (.4 + r() * .6); cizgi(s, y0, s + cos(a) * 12, y0 + sin(a) * 12, .75, .4 + r() * .6, r() < .3 ? 1 : 0); } }
    for (let y = 0; y < H2; y++) for (let x = 0; x < 26; x++) { const o = (y * W + x) * 4; d[o] = 40 + r() * 60; d[o + 1] = 0; d[o + 2] = 255; d[o + 3] = 255; } const t = new T.DataTexture(d, W, H2); t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; };
  const CFS = 'in vec3 vP, vN; in vec2 vUv; flat in vec4 vG; uniform sampler2D uDal;\n' + GOLGE + `
void main(){ vec4 d = texture(uDal, vUv); bool kab = vUv.x < .095; if (!kab && d.a < .16 + .42 * pikselGur()) discard; vec3 V = normalize(uGoz - vP), N = normalize(vN); if (dot(N, V) < 0. && !kab) N = normalize(N - V * dot(N, V) * 1.2); vec3 c = kab ? vec3(.050, .036, .027) * (.5 + d.r * 2.) : mix(vec3(.011, .021, .012), vec3(.042, .072, .030), d.r); float k = kab ? 0. : clamp(d.g * (.25 + .75 * vG.z) + smoothstep(.62, .9, N.y) * vG.z * .55, 0., 1.); c = mix(c, KAR, k); Yuzey y = yuzey(vP, N, c, .75); y.ao = .55 + .45 * d.r; if (!kab) { y.gecir = .45; y.gecRenk = mix(vec3(.05, .085, .022), vec3(.5, .6, .7), k); } float g = gunes(vP, N) * devGolge(vP, N); oRenk = cik(sis(isikla(y, g), vP)); }`;

  /* ---------------- yere düşen gölge ---------------- hacim sahnesinde bir kutu: derinlikten yüzeyin yerini bulur, devin gölge haritasına bakar; arazi, ağaç, sur, her şey gölge alır */
  const GVS = `in vec3 position; uniform mat4 uKutu; out vec3 vP; void main(){ vP = (uKutu * vec4(position, 1.)).xyz; gl_Position = uGP * vec4(vP, 1.); }`, GFS = KK.GL ? KK.GL.derin + `in vec3 vP; uniform highp sampler2DShadow uDevG; uniform mat4 uDevM; uniform vec4 uDevA, uDevY;
void main(){ float z = sahneUzak(gl_FragCoord.xy); vec3 P = uGoz + (vP - uGoz) * (z * gl_FragCoord.w); vec3 c = (uDevM * vec4(P, 1.)).xyz; vec2 e = abs(c.xy - .5); if (max(e.x, e.y) > .5 || z > 900.) discard; vec4 a = arz(P.xz); vec2 dy = P.xz - uDevY.xz; float ust = P.y - a.x; if (dot(dy, dy) < uDevY.w * uDevY.w && ust > 1.1) discard; /* devin kendisi kendi gölgesini gölgelendiricisinde alır */
  float s = smoothstep(-a.w, a.w, P.y - a.y); if (s < .01) discard; float d = dot(P - uDevY.xyz, -uGunYon), r = uDevA.x * mix(1.2, 26., clamp(d / 150., 0., 1.)), g = fract(52.9829189 * fract(dot(gl_FragCoord.xy + mod(uZaman.z, 64.) * 5.588238, vec2(.06711056, .00583715)))) * TAU, t = 0.; float cz = min(c.z, 1.) - uDevA.z; for (int i = 0; i < 6; i++) { float q = g + float(i) * 2.399963, w = r * sqrt((float(i) + .5) / 6.); t += texture(uDevG, vec3(c.xy + vec2(cos(q), sin(q)) * w, cz)); } t = 1. - t / 6.; if (t < .01) discard;
  vec3 n = normalize(vec3(arz(P.xz - vec2(3., 0.)).x - arz(P.xz + vec2(3., 0.)).x, 6., arz(P.xz - vec2(0., 3.)).x - arz(P.xz + vec2(0., 3.)).x)); vec3 es = uGunRenk * max(dot(n, uGunYon), .03) / PI, ea = ortam(n), o = ea / (ea + es + 1e-4); vec3 yo = P - uGoz; float L = length(yo); yo /= L; float hv = exp(-sisKalin(yo, L)), k = t * s * hv, a2 = k * (1. - dot(o, vec3(.25, .55, .20))); oRenk = vec4(ea * .62 * a2 * vec3(.10, .16, .30), a2); }` : '';
  // uçan kayanın karın üstünde koşan gölgesi: tam altında, yaklaştıkça küçülüp koyulaşan leke
  const TVS = `in vec3 position; uniform vec4 uTas, uTasA; out vec3 vP; void main(){ vP = vec3(uTas.x, (uTas.y + uTasA.x) * .5, uTas.z) + position * vec3(uTasA.y, (uTas.y - uTasA.x) * .5 + 5., uTasA.y); gl_Position = uGP * vec4(vP, 1.); }`, TFS = KK.GL ? KK.GL.derin + `in vec3 vP; uniform vec4 uTas, uTasA; void main(){ float z = sahneUzak(gl_FragCoord.xy); vec3 P = uGoz + (vP - uGoz) * (z * gl_FragCoord.w); float d = length(P.xz - uTas.xz) / uTasA.y; if (d > 1. || P.y > uTas.y - uTas.w * .8 || abs(P.y - uTasA.x) > 14.) discard; float a = uTasA.z * (1. - smoothstep(.30, 1., d)); oRenk = vec4(ortam(vec3(0., 1., 0.)) * a * vec3(.05, .08, .15), a); }` : '';
