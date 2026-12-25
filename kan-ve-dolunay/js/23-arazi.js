/* Arazi: yükseklik haritasından dörtlü ağaçla seçilen, uzaklaştıkça seyrelen tek ızgara (CDLOD). Çatlak ve zıplama olmaz. */
(function (KD) {
  'use strict';
  const T = THREE, D = KD.DUNYA, A = KD.Arazi = { H: null }, N = D.n, Q = 16, YAPRAK = 20, SEV = 6;
  A.y = (x, z) => { // metre cinsinden zemin yüksekliği
    const u = (x / D.boy + 0.5) * N - 0.5, v = (z / D.boy + 0.5) * N - 0.5, c = KD.M.clamp, i = Math.floor(u), j = Math.floor(v), fx = u - i, fz = v - j, H = A.H, a = c(i, 0, N - 1), b = c(i + 1, 0, N - 1), e = c(j, 0, N - 1) * N, f = c(j + 1, 0, N - 1) * N;
    return (H[e + a] * (1 - fx) + H[e + b] * fx) * (1 - fz) + (H[f + a] * (1 - fx) + H[f + b] * fx) * fz;
  };
  A.normal = (x, z, o) => { const e = 1.4, dx = A.y(x + e, z) - A.y(x - e, z), dz = A.y(x, z + e) - A.y(x, z - e), l = 1 / Math.hypot(dx, 2 * e, dz); return o.set(-dx * l, 2 * e * l, -dz * l); };
  A.kur = (H, zeminRenk, zeminNormal) => {
    A.H = H; KD.U.uYuk.value = KD.C.veriDoku(H, N, N, T.RedFormat, T.FloatType, { minFilter: T.NearestFilter, magFilter: T.NearestFilter });
    const g = new T.InstancedBufferGeometry(), p = [], ix = []; for (let j = 0; j <= Q; j++) for (let i = 0; i <= Q; i++) p.push(i, j); for (let j = 0; j < Q; j++) for (let i = 0; i < Q; i++) { const a = j * (Q + 1) + i, b = a + Q + 1; (i + j) % 2 ? ix.push(a, b, a + 1, a + 1, b, b + 1) : ix.push(a, b, b + 1, a, b + 1, a + 1); }
    g.setAttribute('aI', new T.BufferAttribute(new Float32Array(p), 2)); g.setIndex(ix); A.dugum = new T.InstancedBufferAttribute(new Float32Array(400 * 4), 4); A.dugum.setUsage(T.DynamicDrawUsage); g.setAttribute('aD', A.dugum); g.instanceCount = 0;
    const m = A.mat = KD.C.malzeme(`in vec2 aI; in vec4 aD; uniform mat4 projectionMatrix, viewMatrix; out vec3 vP; out float vUz;
void main(){ vec2 q = aI; vec2 w = aD.xy + q / ${Q}. * aD.z; float d = distance(uGoz, vec3(w.x, yukseklik(w), w.y)); float k = clamp((d / aD.w - .72) / .22, 0., 1.); vec2 fr = fract(q * .5) * 2.; q -= fr * k; w = aD.xy + q / ${Q}. * aD.z; vP = vec3(w.x, yukseklik(w), w.y); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); vUz = d; }`, `
in vec3 vP; in float vUz; uniform sampler2DArray uZem, uZemN;
vec4 kat(float k, vec2 u, out vec3 nn){ vec3 q = vec3(u, k); nn = texture(uZemN, q).xyz; return texture(uZem, q); }
void main(){
  vec2 uv = dunyaUV(vP.xz); vec4 a = texture(uArazi, uv), a2 = texture(uArazi2, uv); vec3 N; N.xz = a.xy * 2. - 1.; N.y = sqrt(max(.02, 1. - dot(N.xz, N.xz))); vec4 b = bolge(vP.xz);
  float dik = 1. - N.y, ge = gur(vP.xz * .045), ge2 = gur(vP.xz * .013 + 9.); vec3 n0, n1, n2; vec2 u = vP.xz * .52;
  float yol = a2.x, orm = a2.y, islak = a2.z; float l0 = orm + (gur(vP.xz * .55) - .5) * .30 > .5 ? 3. : 0.; vec4 c0 = kat(l0, u, n0); float l1 = a2.w > .5 ? 5. : islak > yol ? 4. : 1.; vec4 c1 = kat(l1, l1 == 5. ? vP.xz * .36 : u * 1.05, n1);
  if (l1 == 1.) c1.rgb = mix(c1.rgb, vec3(.51, .415, .315), smoothstep(.34, .44, c1.b)); float t = max(yol, islak); t += ((gur(vP.xz * .85) - .5) * .42 + (gur(vP.xz * 2.6 + 3.) - .5) * .30) * smoothstep(.0, .25, t) * smoothstep(1.0, .72, t); float k = clamp((t * 1.5 - .25 + (c1.a - c0.a) * .55 - .25) * 2.6, 0., 1.); 
  // toprak sahibinin rengi
  vec3 cay = otRenk(vP.xz, b); float dok = dot(c0.rgb, vec3(.33)); c0.rgb = sqrt(cay * (l0 > 0. ? mix(.79, .62, smoothstep(.5, .9, orm)) : mix(.80, .70, smoothstep(.1, .5, orm))) * (.45 + 1.5 * dok)); c1.rgb *= (vec3(.92, .94, 1.08) * b.w + vec3(1.02, .84, .92) * b.x + vec3(.80, 1.02, 1.06) * b.y) * 1.12;
  vec3 al = mix(c0.rgb, c1.rgb, k), tn = mix(n0, n1, k);
  float kay = smoothstep(.16, .34, dik + (c0.a - .5) * .10 + (ge - .5) * .10 + (gur(vP.xz * .7) - .5) * .26); vec3 nw = N; nw = normalize(vec3(N.x + (tn.x * 2. - 1.) * .45, N.y, N.z + (tn.y * 2. - 1.) * .45)); float pr = tn.z;
  if (kay > .01) { vec3 bl = abs(N); bl = bl / (bl.x + bl.z + .001); vec3 nx, nz; vec4 kx = kat(2., vP.zy * vec2(.082, .046) + ge2 * .15, nx), kz = kat(2., vP.xy * vec2(.082, .046) + ge2 * .15, nz); vec4 kr = mix(kz, kx, step(.5, bl.x) * 0. + smoothstep(.35, .65, bl.x)); vec3 kn = mix(nz, nx, smoothstep(.35, .65, bl.x)); { float yk = 1. - smoothstep(8., 24., vUz); if (yk > 0.) { vec3 nd; vec4 kd = kat(2., (bl.x > .5 ? vP.zy : vP.xy) * vec2(.50, .34) + .37, nd); kr.rgb *= mix(1., clamp(pow(dot(kd.rgb, vec3(.333)) / .417, 1.9), .45, 1.5), yk * .8); kn = mix(kn, nd, yk * .55); } } /* büyük kayalar için ayarlı doku dibinde bulanık kalır: yakında aynı doku altı kat sık bir kez daha biner */ vec3 rn = normalize(N + (bl.x > .5 ? vec3(0., kn.y * 2. - 1., kn.x * 2. - 1.) : vec3(kn.x * 2. - 1., kn.y * 2. - 1., 0.)) * .8); kr.rgb *= .75 + .5 * ge; kr.rgb *= (vec3(.95, .96, 1.10) * b.w + vec3(.98, .88, 1.02) * b.x + vec3(.82, 1.02, 1.10) * b.y) * 1.15; al = mix(al, kr.rgb, kay); nw = normalize(mix(nw, rn, kay)); pr = mix(pr, .82, kay); }
  al *= al; float uz = smoothstep(30., 130., vUz); nw = normalize(mix(nw, N, uz * .7)); 
  Yuzey y; y.renk = al; y.n = nw; y.puruz = mix(pr, .35, islak * .7); y.metal = 0.; y.ao = max(a.w, .55) * (.75 + .25 * mix(c0.a, c1.a, k)); y.golge = .14 + .86 * dunyaGolge(vP, a.z) * karGolge(vP - uAyYon * .15); y.isima = vec3(0.);
  float d = b.z; vec3 dr = uDalgaR; y.isima = dr * d * d * (1.2 + 2. * c0.a); vec3 c = sisle(aydinlat(y, vP, b), vP, b); { float kn = smoothstep(596., 638., max(abs(vP.x), abs(vP.z))); if (kn > 0.) { vec3 bk = normalize(vP - uGoz); float kp = kanPay(), hic = 0.; c = mix(c, ufukDag(gokRenk(bk, kp), bk, kp, hic), kn); } } bitir(c, d * d * .5); }`, { uniforms: { uZem: { value: zeminRenk }, uZemN: { value: zeminNormal } } });
    A.mesh = new T.Mesh(g, m); A.mesh.frustumCulled = false; A.mesh.renderOrder = 30; KD.C.sahne.add(A.mesh);
    // düğüm yükseklik aralıkları (kırpma için)
    A.ara = []; for (let s = 0; s < SEV; s++) { const n = Math.round(D.boy / (YAPRAK << s)), r = new Float32Array(n * n * 2); A.ara.push(r); if (!s) { for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let lo = 1e9, hi = -1e9; const st = N / n; for (let b = Math.floor(j * st); b <= Math.min(N - 1, (j + 1) * st); b++) for (let a = Math.floor(i * st); a <= Math.min(N - 1, (i + 1) * st); a++) { const h = H[b * N + a]; if (h < lo) lo = h; if (h > hi) hi = h; } r[(j * n + i) * 2] = lo; r[(j * n + i) * 2 + 1] = hi; } } else { const p = A.ara[s - 1], m2 = n * 2; for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let lo = 1e9, hi = -1e9; for (let k = 0; k < 4; k++) { const q = ((j * 2 + (k >> 1)) * m2 + i * 2 + (k & 1)) * 2; lo = Math.min(lo, p[q]); hi = Math.max(hi, p[q + 1]); } r[(j * n + i) * 2] = lo; r[(j * n + i) * 2 + 1] = hi; } } }
  };
  const box = new T.Box3(), fr = new T.Frustum(), pm = new T.Matrix4(); A.kirp = fr; A.menzil = 2.1;
  A.guncelle = kam => { // her karede: görünen düğümleri seç
    pm.multiplyMatrices(kam.projectionMatrix, kam.matrixWorldInverse); fr.setFromProjectionMatrix(pm); const a = A.dugum.array; let n = 0, deg = false; const gx = kam.position.x, gy = kam.position.y, gz = kam.position.z;
    const gez = (s, i, j) => { const boy = YAPRAK << s, nn = Math.round(D.boy / boy), r = A.ara[s], q = (j * nn + i) * 2, x = -D.yari + i * boy, z = -D.yari + j * boy; box.min.set(x, r[q] - 1, z); box.max.set(x + boy, r[q + 1] + 1, z + boy); if (!fr.intersectsBox(box)) return; const dx = Math.max(x - gx, 0, gx - x - boy), dy = Math.max(r[q] - gy, 0, gy - r[q + 1]), dz = Math.max(z - gz, 0, gz - z - boy), d = Math.sqrt(dx * dx + dy * dy + dz * dz), men = boy * A.menzil; if (s > 0 && d < men * 0.5 * 1.0) { for (let k = 0; k < 4; k++) gez(s - 1, i * 2 + (k & 1), j * 2 + (k >> 1)); return; } if (n < 400) { const e = n * 4; if (a[e] !== x || a[e + 1] !== z || a[e + 2] !== boy) { a[e] = x; a[e + 1] = z; a[e + 2] = boy; a[e + 3] = men; deg = true; } n++; } };
    const n0 = Math.round(D.boy / (YAPRAK << (SEV - 1))); for (let j = 0; j < n0; j++) for (let i = 0; i < n0; i++) gez(SEV - 1, i, j); A.mesh.geometry.instanceCount = n; if (deg) { A.dugum.addUpdateRange(0, n * 4); A.dugum.needsUpdate = true; } A.sayi = n;
  };
})(window.KD);
