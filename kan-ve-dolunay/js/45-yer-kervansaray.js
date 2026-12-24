/* Kervansaray: dört yanı surlu han. Batıda taçkapı, içeride on sekiz gözlü revak, kuzey surunda fener kulesi, güneydoğuda yıkık köşe, ateşin başında kimse yok.
   Taş uyanınca kapı iner (yer.kapi.in(true)), dalganın çıkacağı kemer önceden parlar (yer.kemer[i].yak(true)). */
(function (KD) {
  'use strict';
  // Yaşanan yerlerin ortak araçları (köy, değirmen, kervansaray dosyalarının üçünde de var; ilk yüklenen kurar)
  const YA = KD.YerArac = KD.YerArac || (() => {
    const A = {};
    // modeldeki nokta (glTF uzayı) -> dünya
    A.dunya = (o, p) => [o.x + (p[0] * o.c + p[2] * o.s) * o.k, o.y + p[1] * o.k, o.z + (p[2] * o.c - p[0] * o.s) * o.k];
    // Pişmiş kehribar: ocak, pencere ve kandillerin duvara vuran ışığı köşelere işlidir (aK.w = 0) ve toprağın sahibinden bağımsız, hep sıcak yanar (GORSEL 1.6); pencere camı da koyu kehribar olur.
    // Motorun gölgelendiricisine iki küçük ek; aranan satırlar değişmişse hiçbir şey yapılmaz (o zaman duvar lekeleri sahibin renginde yanar)
    A.sicak = adlar => { for (const a of adlar) { const m = KD.Yapi.modeller[a]; if (m) for (const L of m.lod) for (const q of L) { const t = q.me.material, v = t.vertexShader.replace('vK = float(aK.x);', 'vK = float(aK.x) + (aK.w < 128u ? .25 : 0.);'), f = t.fragmentShader.replace(/(vec3 lam = [^;]*;)/, '$1 if (fract(vK) > .1) lam = vec3(1.6, .90, .40); else if (abs(vK - 9.) < .1) lam = vec3(1.5, .42, .30);'); if (v !== t.vertexShader && f !== t.fragmentShader) { t.vertexShader = v; t.fragmentShader = f; } } } };
    // modelin içindeki fenerler (ek.isik) sahibin renginde yanar
    A.fenerler = (o, m, ek) => { for (const p of m.ek.isik || []) { const w = A.dunya(o, p); KD.Isiklar.push(Object.assign({ x: w[0], y: w[1], z: w[2], r: 9, alev: 0 }, ek)); } };
    // sokak lambası: kolu (hx, hz) noktasına uzanır
    A.lamba = (x, z, hx, hz, k) => { const y = Math.atan2(z - hz, hx - x), o = KD.Varlik.koy('lamba', x, z, y, k || 1, 1, -0.05); KD.Isiklar.push({ x: x + Math.cos(y) * 0.6 * (k || 1), y: o.y + 2.4 * (k || 1), z: z - Math.sin(y) * 0.6 * (k || 1), r: 9, alev: 0 }); return o; };
    // kara kedi: o'nun üstünde model noktası p, a'ya (dünya x, z) bakar
    A.kedi = (o, p, a) => { const w = A.dunya(o, p); KD.Yapi.koy('kedi', w[0], w[1], w[2], Math.atan2(a[0] - w[0], a[1] - w[2]), 1.15, 1); };
    // Zemini boya: evlerin önü, avlu ve patikalar çiğnenmiş toprak ya da kaldırım olsun, orada ot bitmesin (ot, uArazi2'nin yol ve taş kanallarına bakar).
    // Şekiller: ['d', kanal, x, z, iç yarıçap, dış yarıçap] daire, ['s', kanal, x0, z0, x1, z1, yarı en] şerit, ['k', kanal, x, z, yarı en x, yarı en z] kutu. kanal: 0 yol, 1 kaldırım, 2 kaldırımı sil, 3 benek benek kaldırım.
    // Bütün yerlerin şekilleri tek seferde, ekran kartında haritaya işlenir
    let zl = null; A.zemin = L => { if (zl) { zl.push(...L); return; } zl = L.slice(); Promise.resolve().then(() => {
      const T = THREE, C = KD.C, U = KD.U, S = zl, N = S.length, a = [], b = []; zl = null; for (const s of S) { a.push(new T.Vector4(s[2], s[3], s[4], s[5])); b.push(new T.Vector4('dsk'.indexOf(s[0]), s[1], s[6] || 0, 0)); }
      const m = new T.RawShaderMaterial({ glslVersion: T.GLSL3, depthTest: false, depthWrite: false, uniforms: { t: U.uArazi2, a: { value: a }, b: { value: b } }, vertexShader: 'in vec3 position; out vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: `precision highp float; precision highp int; in vec2 vUv; out vec4 o; uniform sampler2D t; uniform vec4 a[${N}], b[${N}];
float h(ivec2 p){ uint n = uint(p.x + 4096) * 374761393u + uint(p.y + 4096) * 668265263u; n = (n ^ (n >> 13)) * 1274126177u; return float((n ^ (n >> 16)) & 65535u) / 65535.; }
float g(vec2 p){ ivec2 i = ivec2(floor(p)); vec2 f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h(i), h(i + ivec2(1, 0)), f.x), mix(h(i + ivec2(0, 1)), h(i + ivec2(1, 1)), f.x), f.y); }
void main(){ vec4 c = texture(t, vUv); vec2 p = (vUv - .5) * ${KD.DUNYA.boy.toFixed(1)}; float n1 = g(p / 6.5) - .5, n2 = g(p / 2.8 + 9.) - .5, yol = c.r, tas = c.a; for (int i = 0; i < ${N}; i++) { vec4 A = a[i], B = b[i]; float m;
  if (B.x < .5) m = 1. - smoothstep(A.z, A.w, length(p - A.xy) + (A.w - A.z) * (n1 + n2 * .5)); else if (B.x < 1.5) { vec2 d = A.zw - A.xy, q = p - A.xy; m = 1. - smoothstep(B.z - 1., B.z + 1., length(q - d * clamp(dot(q, d) / dot(d, d), 0., 1.)) + n1 * .9 + n2 * .7); } else { vec2 q = abs(p - A.xy) - A.zw; m = 1. - smoothstep(0., 1.2, max(q.x, q.y)); }
  if (B.y < .5) yol = max(yol, m); else if (B.y < 1.5) tas = max(tas, m); else if (B.y < 2.5) tas *= 1. - m; else tas = max(tas, m * smoothstep(-.16, -.06, n1 * .6 + (g(p / 13. + 3.) - .5) * .5)); }
  o = vec4(max(yol, tas), c.g * (1. - tas), c.b, tas); }` });
      const e = U.uArazi2.value, w = e.image && e.image.width || 1024, rt = new T.WebGLRenderTarget(w, w, { minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, format: T.RGBAFormat, type: T.UnsignedByteType, depthBuffer: false }); rt.texture.colorSpace = T.NoColorSpace; const r = C.r, eh = r.getRenderTarget(); C.ekranMesh.material = m; r.setRenderTarget(rt); r.render(C.ekranSahne, C.ekranKam); r.setRenderTarget(eh); U.uArazi2.value = rt.texture; m.dispose(); e.dispose(); }); };
    // yol eşyalarının (45-yer-yollar.js ile ortak) seçenekleri
    A.ESYA = [['lamba', { adet: 60, uzak: 170 }], ['fici', { adet: 30, uzak: 85 }], ['sandik', { adet: 40, uzak: 85 }], ['kup', { adet: 30, uzak: 75, golge: false }], ['sira', { adet: 24, uzak: 85 }], ['cit_ahsap', { adet: 60, uzak: 110 }], ['kedi', { adet: 6, uzak: 70, golge: false }]];
    return A;
  })();
  // Savaşın noktaları: yol üstü, kapı önü, kapının hemen içi; hepsi taşla aynı eksende. Yol bulma yok: hedefe düz koşan kahraman surun önünde nereye düşerse düşsün eksene, yani kapıya doğru kayar
  // (eksen dışında, içeride bir nöbet varken surun dışında çakılı kalıyordu). İkinci nöbetten içeridekiler dışarı çıkıp ölürse sıradaki hedef taştır, o da eksende. Yıkık köşe ve iki arka kapı öbür girişlerdir. Dalgalar dört kemerden çıkar. Bölge dosyası kazanır (KARAR 4.6)
  const YER = { nobet: [[264, -14], [290, -10], [314, -12.4]], dogus: [[316.5, -26.8], [338.1, -26.8], [352.8, -19.7], [321.9, 6.8]], ani: [346, 6, 0] }; if (KD.VERI && KD.VERI.bolge) Object.assign(KD.VERI.bolge[7], YER);
  const S = [330, -10];
  KD.Yer.push({ ad: 'kervansaray', modeller: [['kervansaray', { adet: 1, lod: 45, uzak: 700 }], ['kervan_kapi', { adet: 1, lod: 40, uzak: 140 }], ['kemer_isik', { adet: 4, uzak: 200, golge: false }], ['vagon', { adet: 4, lod: 30, uzak: 170 }]].concat(YA.ESYA),
    koy() {
      const V = KD.Varlik, yer = KD.Bolge.id.kervansaray.yer = KD.Bolge.id.kervansaray.yer || {}; YA.sicak(['kervansaray']);
      YA.zemin([['k', 0, 330, -10, 29.4, 23.4], ['k', 3, 330, -10, 29.4, 23.4], ['d', 1, 330, -10, 15.5, 18], ['d', 2, 346, 6, 7.5, 11.5], ['s', 0, 303, -10, 286, -10, 3.4], ['s', 0, 286, -10, 262, -14, 3], ['s', 0, 352, 6, 369, 21, 2.6], ['s', 0, 332.7, -34, 332.7, -44, 1.9], ['s', 0, 327.3, 14, 327.3, 24, 1.9], ['d', 0, 290, -10, 4, 7], ['d', 0, 264, -14, 3.6, 6.5]]);
      const h = V.koy('kervansaray', S[0], S[1], 0, 1, 1, 0.05), ek = V.yap.kervansaray.ek; for (const p of ek.isik) { const w = YA.dunya(h, p); KD.Isiklar.push({ x: w[0], y: w[1], z: w[2], r: 9 + (p[3] > 1 ? 3 : 0), alev: 0, renk: 'amber', g: p[3] * 0.7 }); }
      const a = YA.dunya(h, ek.ates); KD.Isiklar.push({ x: a[0], y: a[1], z: a[2], r: 11, alev: 1, g: 1.2 });
      for (const v of [[307.4, 4.4, 0.75], [288.5, 6.5, 2.2], [269.5, -23, -0.4], [311.2, -23.6, 2.75]]) V.koy('vagon', v[0], v[1], v[2], 1, 1, 0);
      YA.kedi(h, [13.9, 0.42, 14.9], [346, 6]); for (const e of [['fici', 311.0, -26.2, 0], ['kup', 309.6, -25.6, 0], ['sandik', 336.8, 6.2, 0.3], ['fici', 351.9, -4.4, 1]]) V.koy(e[0], e[1], e[2], e[3], e[4] || 1, 1, (e[5] || 0) - 0.03);
      // inen kapı: yukarıda durur, in(true) 0.45 saniyede düşer. Kapalıyken yolu keser
      const k = V.koy('kervan_kapi', 297.75, -10, -Math.PI / 2, 1, 1, 0.1), y0 = k.y, kapi = { o: k, kapali: false, v: 0, h: 5.6 }; k.y = y0 + 5.6; const sek = k.carp || []; for (const o of sek) o.yok = true;
      kapi.in = b => { if (b === kapi.kapali) return; kapi.kapali = b; kapi.v = 0; for (const o of sek) o.yok = !b; }; if (KD.Ana && KD.Ana.sistemler) KD.Ana.sistemler.push({ adim(dt, w) { if (kapi.kapali && kapi.h > 0) { kapi.v += 38 * w; kapi.h = Math.max(0, kapi.h - kapi.v * w); if (!kapi.h) { KD.yay('kapiIndi', { x: 297.75, y: y0, z: -10 }); if (KD.O && KD.Kam && Math.hypot(KD.O.x - 297.75, KD.O.z + 10) < 70) KD.Kam.vur(9); } k.y = y0 + kapi.h; } else if (!kapi.kapali && kapi.h < 5.6) { kapi.h = Math.min(5.6, kapi.h + 1.6 * w); k.y = y0 + kapi.h; } } });
      const kemer = ek.kemer.map(q => { const w = YA.dunya(h, q), o = KD.Yapi.koy('kemer_isik', w[0], h.y + 0.3, w[2], q[3], 1, 1); o.gizli = true; const sx = Math.sin(q[3]), cz = Math.cos(q[3]); return { x: w[0], z: w[2], yon: q[3], o, cik: [w[0] + sx * 3.2, w[2] + cz * 3.2], yak(b) { o.gizli = !b; } }; });
      // kapan (SAVAS 7): taş uyanınca kapı iner; yoldaşlar gelince onu kaldırırlar. Dalga çıkarken önünde düşman doğan kemerler parlar
      const B7 = KD.Bolge.id.kervansaray; KD.on('tasBasla', d => { if (d.b === B7) kapi.in(true); }); KD.on('yoldasGeldi', () => kapi.in(false)); KD.on('dustu', () => kapi.in(false)); KD.on('bolgeAlindi', d => { if (d.b === B7) kapi.in(false); });
      KD.on('dalga', d => { if (d.b !== B7 || !KD.B) return; for (const q of kemer) { let n = 0; for (const u of KD.B.liste) if (!u.olu && Math.hypot(u.x - q.cik[0], u.z - q.cik[1]) < 5) n++; if (n) { q.yak(true); q.sn = 2.2; } } });
      if (KD.Ana && KD.Ana.sistemler) KD.Ana.sistemler.push({ adim(dt) { for (let i = 0; i < 4; i++) { const q = kemer[i]; if (q.sn > 0 && (q.sn -= dt) <= 0) q.yak(false); } } });
      Object.assign(yer, YER, { tas: S, firlat: [313.5, -1], tepe: [[321, h.y + 18.4, -36]], kare: [333, 0], ates: a, kapi, kemer });
    } });
})(window.KD);
