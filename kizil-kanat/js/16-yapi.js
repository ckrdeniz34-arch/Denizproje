/* Yapılar ve yıkılma (taslak sürüm) */
(function (KK) {
  'use strict';
  const T = THREE, M = KK.M, Y = KK.Yapi = { turler: {}, liste: [], hazir: false }, EN = 16, u = v => ({ value: v });
  const VS = `in vec4 aP, aN, aK; in vec2 aT; in vec4 iA, iB, iC, iD; uniform highp sampler2D uYapK;
vec3 cev(vec3 p){ return vec3(p.x * iB.y - p.z * iB.x, p.y, p.x * iB.x + p.z * iB.y); }
bool gizli(float w){ int g = int(floor(w / 256. + .001)); return (int(iC.z) >> g & 1) == 1; }
`;
  const ORTAK = `out vec3 vP, vN; out vec2 vUv; out vec4 vC, vD; flat out vec4 vK0, vK1, vK2; flat out float vKat, vToh; out float vYan;
void doldur(vec3 P, vec3 n){ vP = P; vN = n; vUv = aT / 4096.; vC = vec4(aN.z / 255., aN.w / 127., aK.z / 127. - 1., aK.y / 255.); vD = vec4(iB.w, iC.x, iC.y, P.y - iA.y); int k = int(aK.x + .5); vK0 = texelFetch(uYapK, ivec2(0, k), 0); vK1 = texelFetch(uYapK, ivec2(1, k), 0); vK2 = texelFetch(uYapK, ivec2(2, k), 0); vKat = aK.x; vToh = iB.z; vYan = aK.w / 255.; }
`;
  const V0 = VS + ORTAK + `void main(){ if (gizli(aP.w)) { gl_Position = vec4(2., 2., 2., 1.); return; } vec3 l = aP.xyz / 256., n = sekizAc((aN.xy - 128.) / 127.); l.x *= iA.w; vec3 P = cev(l) + iA.xyz; n = cev(n);
  if (aK.x > 7.5 && aK.x < 8.5 && aK.y > .5) { float d = aK.y / 255., t = uZaman.x * 2.1 + iB.z * 40.; vec2 r = uRuzgar.xy; float a = sin(t + d * 5. + P.x * .7 + P.z * .7) * .5 + sin(t * 1.73 + d * 8. + P.y) * .3; P.xz += r * d * d * (.35 + .5 * a) * .9; P += n * a * d * .22; n = normalize(n + vec3(r.x, 0., r.y) * cos(t + d * 5.) * .35 * d); }
  doldur(P, n); gl_Position = uGP * vec4(P, 1.); }`;
  const FS = `in vec3 vP, vN; in vec2 vUv; in vec4 vC, vD; flat in vec4 vK0, vK1, vK2; flat in float vKat, vToh; in float vYan; uniform highp sampler2DArray uYap; uniform sampler2D uKir;
void main(){ vec4 t = texture(uYap, vec3(vUv, vKat), uEkran.w); vec3 N = normalize(vN), q0 = dFdx(vP), q1 = dFdy(vP); vec2 s0 = dFdx(vUv), s1 = dFdy(vUv); float sg = sign(s0.x * s1.y - s1.x * s0.y); vec3 Tn = (q0 * s1.y - q1 * s0.y) * sg, Bn = (q1 * s0.x - q0 * s1.x) * sg; float inv = inversesqrt(max(max(dot(Tn, Tn), dot(Bn, Bn)), 1e-16));
  vec2 nm = (t.gb * 255. - 128.) / 127. * vK2.w; vec3 n = normalize((Tn * nm.x + Bn * nm.y) * inv + N * sqrt(max(1. - dot(nm, nm), .04)));
  float Yl = t.r * t.r; vec3 al = Yl * (vK0.rgb + vK1.rgb * clamp(t.a + vC.z, -.2, 1.2)) * vC.y; vec3 an = abs(N);
  vec2 qa = vec2(vP.x + vToh * 90., vP.y + vP.z * .7), qb = vec2(vP.z + vToh * 50., vP.y + vP.x * .7); float wz = an.z * an.z / (an.x * an.x + an.z * an.z + 1e-4); vec4 km = mix(texture(uKir, qb / 27.), texture(uKir, qa / 27.), wz), ks = mix(texture(uKir, qb * vec2(1. / 13., 1. / 41.)), texture(uKir, qa * vec2(1. / 13., 1. / 41.)), wz); float duv = 1. - an.y;
  al *= 1. + vK2.x * (km.r - .5) * 1.3; al *= 1. - vK2.x * .55 * ks.g * duv; float tb = smoothstep(5., 0., vD.w + (km.r - .5) * 7.) * vK2.y; al *= mix(vec3(1.), vec3(.60, .63, .52), tb);
  if (vKat > 7.5 && vKat < 8.5 && vC.w > 0.) al *= vec3(.13, .52, .47);
  float pr = clamp(vK0.w + vK1.w * (t.r - .4), .25, 1.);
  Yuzey y = yuzey(vP, n, al, pr); y.ao = vC.x; if (vKat > 7.5 && vKat < 8.5) { y.gecir = vC.w > 0. ? .5 : 0.; y.gecRenk = al * 1.4; }
  float g = gunes(vP, N); vec3 c = isikla(y, g);
  if (vKat > 6.5 && vKat < 7.5 && vC.w > 0.) { float ti = .92 + .08 * sin(uZaman.x * 5. + vC.w * 60. + vToh * 30.); c += al * vec3(1., .60, .24) * vD.z * vC.w * 7. * ti; }
  oRenk = cik(sis(c, vP)); }`;
  // geometri: bir düzeyin ortak köşeleri, birden çok çizimde
  const ozellik = (d, l) => ({ aP: new T.BufferAttribute(d['p' + l], 4), aN: new T.BufferAttribute(d['n' + l], 4), aT: new T.BufferAttribute(d['t' + l], 2), aK: new T.BufferAttribute(d['k' + l], 4), ix: new T.BufferAttribute(d['i' + l], 1) });
  const cizim = (oz, bas, say, adet, mal, sahne, sira) => { const g = new T.InstancedBufferGeometry(); for (const a of ['aP', 'aN', 'aT', 'aK']) g.setAttribute(a, oz[a]); g.setIndex(oz.ix); g.setDrawRange(bas * 3, say * 3); const b = new T.InstancedInterleavedBuffer(new Float32Array(adet * EN), EN, 1); b.setUsage(T.DynamicDrawUsage); ['iA', 'iB', 'iC', 'iD'].forEach((a, i) => g.setAttribute(a, new T.InterleavedBufferAttribute(b, 4, i * 4))); g.instanceCount = 0; const m = new T.Mesh(g, mal); m.frustumCulled = false; m.matrixAutoUpdate = false; m.renderOrder = sira || 5; m.visible = false; sahne.add(m); return { g, m, b, a: b.array, n: 0, adet }; };
  Y.yukle = async turler => {
    if (!Y.uni) { const j = Y.dj = await KK.Y.json('yapi_doku.json'), n = j.kat.length, N = 1024, d = new Uint8Array(N * N * 4 * n); for (let k = 0; k < n; k++) { const b = await KK.Y.resim('yapi_doku_' + j.kat[k]); const c = (typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(N, N) : Object.assign(document.createElement('canvas'), { width: N, height: N })).getContext('2d', { willReadFrequently: true, alpha: false }); for (let q = 0; q < 4; q++) { c.drawImage(b, 0, -N * q); const r = c.getImageData(0, 0, N, N).data; for (let i = 0, o = k * N * N * 4 + q; i < N * N; i++) d[o + i * 4] = r[i * 4]; } if (b.close) b.close(); }
      const t = new T.DataArrayTexture(d, N, N, n); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; KK.C.r.initTexture(t); t.image.data = null;
      const kb = await KK.Y.resim('yapi_kir'), K = 512, kc = new OffscreenCanvas(K, K).getContext('2d', { willReadFrequently: true, alpha: false }), kd = new Uint8Array(K * K * 4); for (let q = 0; q < 4; q++) { kc.drawImage(kb, 0, -K * q); const r = kc.getImageData(0, 0, K, K).data; for (let i = 0; i < K * K; i++) kd[i * 4 + q] = r[i * 4]; } const kt = new T.DataTexture(kd, K, K); kt.wrapS = kt.wrapT = T.RepeatWrapping; kt.minFilter = T.LinearMipmapLinearFilter; kt.magFilter = T.LinearFilter; kt.generateMipmaps = true; kt.needsUpdate = true; KK.C.r.initTexture(kt);
      const S = { blok: [.84, .10, 1, 1, 0, 1], moloz: [.88, .06, 1, 1, 0, 1], arduvaz: [.62, .30, .8, .3, 0, 1], padavra: [.86, .08, .8, .4, 0, 1], saz: [.95, 0, .8, .4, 0, 1], tahta: [.80, .10, .8, .6, 0, 1], siva: [.92, 0, .9, 1, 0, 1], kesme: [.82, .10, .8, .8, 0, 1], demir: [.55, .30, .4, .3, 0, 1], ic: [.95, 0, .6, .3, 0, 1] }, f = new Float32Array(4 * 4 * n); j.kat.forEach((a, i) => { const s = S[a], p = j.pal[i]; f.set([p[0][0], p[0][1], p[0][2], s[0], p[1][0], p[1][1], p[1][2], s[1], s[2], s[3], s[4], s[5], 0, 0, 0, 0], i * 16); }); const kt2 = new T.DataTexture(f, 4, n, T.RGBAFormat, T.FloatType); kt2.needsUpdate = true;
      Y.uni = { uYap: u(t), uKir: u(kt), uYapK: u(kt2) }; Y.m0 = KK.C.malzeme({ vs: V0, fs: FS, u: Y.uni }); }
    for (const a of turler) if (!Y.turler[a]) { const d = await KK.Y.kkv('yapi_' + a); Y.turler[a] = { ad: a, b: d.bilgi, d, ornek: [], ciz: null }; } };
  Y.koy = (tur, x, y, z, yon, o) => { const t = Y.turler[tur]; if (!t) return -1; o = o || {}; const e = { id: Y.liste.length, tur, t, x, y, z, yon: yon || 0, sx: o.sx || 1, toh: (x * .137 + z * .311) % 1, gizle: o.gizle || 0, isik: o.isik === undefined ? 1 : o.isik, hasar: 0, yanik: 0, s: Math.sin(yon || 0), c: Math.cos(yon || 0) }; if (e.toh < 0) e.toh += 1; Y.liste.push(e); t.ornek.push(e); return e.id; };
  const yaz = (L, e) => { const a = L.a, i = L.n++ * EN; a[i] = e.x; a[i + 1] = e.y; a[i + 2] = e.z; a[i + 3] = e.sx; a[i + 4] = e.s; a[i + 5] = e.c; a[i + 6] = e.toh; a[i + 7] = e.hasar; a[i + 8] = e.yanik; a[i + 9] = e.isik; a[i + 10] = e.gizle; a[i + 11] = 0; };
  Y.duzey = -1;
  Y.guncelle = () => { const k = KK.C.kam.position; for (const ad in Y.turler) { const t = Y.turler[ad]; if (!t.ornek.length) continue; if (!t.ciz) { t.ciz = t.b.lod.map((s, l) => cizim(ozellik(t.d, l), 0, s[0] + s[1], t.ornek.length + 2, Y.m0, KK.C.sahne.ana)); } for (const L of t.ciz) L.n = 0; for (const e of t.ornek) { const d = Math.hypot(e.x - k.x, e.y - k.y, e.z - k.z); yaz(t.ciz[Y.duzey >= 0 ? Y.duzey : d < 130 ? 0 : d < 380 ? 1 : 2], e); } for (const L of t.ciz) { L.g.instanceCount = L.n; L.m.visible = L.n > 0; L.b.needsUpdate = true; } } };
  Y.temizle = () => { }; Y.isin = () => null; Y.carp = () => false; Y.hasar = () => { }; Y.durum = () => null;
})(window.KK);
