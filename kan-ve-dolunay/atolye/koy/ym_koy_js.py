"""45-yer-sislikoy.js dosyasını ym_ev_yer.json'dan (ym_coz.py çözümü) üretir; ortak araç bloğu burada"""
import json, math
D = json.load(open('ym_ev_yer.json')); ev = '[' + ', '.join("['%s', %g, %g, %g]" % (m, x, z, a) for m, x, z, a, k in D['ev']) + ']'; kl = '[' + ', '.join('[%g, %g, %g, %g]' % tuple(q) for q in D['kalas']) + ']'; K = D['ev'][0][4]
ARAC = r'''  // Yaşanan yerlerin ortak araçları (köy, değirmen, kervansaray dosyalarının üçünde de var; ilk yüklenen kurar)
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
'''
if __name__ == '__main__':
    js = r'''/* Sisliköy: taşın çevresinde on iki ahşap ev, saat kulesi, kuyu, damdan dama kalaslar. Işıklı pencereler ayrı küçük model:
   aynı ev her yerde başka yanar; 24 karanlık pencereyi savaş kodu bölge alındıkça açar (yer.pencereYak(n)). */
(function (KD) {
  'use strict';
''' + ARAC + r'''  // Savaşın noktaları: her nöbetten ve dalga yerinden taşa düz, 3 m'lik boş şerit var (ym_yol_test.js ile yürütülerek denendi). Bölge dosyası kazanır (KARAR 4.6): genel veriye de yazılır
  const YER = { nobet: [[-288, 8], [-335.5, -46], [-357.5, 34]], dogus: [[-304.6, 5.4], [-335.4, -25.4], [-328.6, 26], [-354.2, -11.2]], ani: [-317.6, 12.4, 0] }; if (KD.VERI && KD.VERI.bolge) Object.assign(KD.VERI.bolge[5], YER);
  const S = [-330, 0], OLC = ''' + '%g' % K + r'''; // evlerin ölçeği
  // model, x, z, yön: ön yüz (cumba, kapı) meydana ya da sokağa bakar. Sıra: halka saat yönünde (kuzeyden), sonra sokak evleri
  const EV = ''' + ev + r''';
  // kalas köprüler: x, z, yön, yerden kot; uçları iki çatıya da oturur
  const KALAS = ''' + kl + r''';
  // evlerin önündeki eşya: ev no, model, evin uzayında x ve z (+z ön), yön, ölçek, ek kot
  const ESYA = [[0, 'kup', -3.7, 3.7, 0], [0, 'sandik', -4.6, 2.2, 0.4], [1, 'fici', 2.4, 4.3, 0], [1, 'fici', 3.3, 4.5, 1], [1, 'sandik', 2.9, 3.9, 0.2, 0.9], [1, 'kup', 1.4, 4.2, 2], [2, 'kup', -3.8, 3.7, 1, 0.9], [3, 'fici', 3.9, 3.9, 0], [3, 'sandik', -4.0, 3.9, 0.3], [3, 'sandik', -4.0, 3.9, -0.3, 0.75, 0.92], [4, 'kup', -3.6, 3.8, 0], [5, 'sira', -3.0, 4.0, 0], [5, 'kup', 3.8, 3.9, 0],
    [6, 'sandik', 2.6, 4.2, 0.1], [6, 'fici', 3.6, 4.4, 2], [6, 'sira', -4.3, 4.6, 0], [7, 'sira', 3.0, 4.0, 0], [7, 'fici', -4.1, 3.9, 0], [8, 'kup', 3.8, 3.8, 1], [8, 'sandik', -3.7, 4.0, 0.5], [9, 'fici', 2.6, 4.2, 1], [9, 'sandik', 3.7, 4.3, -0.2], [10, 'kup', -3.7, 3.8, 0], [11, 'sandik', 3.6, 4.0, 0.2], [11, 'fici', -4.0, 4.0, 1]];
  const LAMBA = [28, 63, 91, 108, 140, 167.5, 185, 209, 228, 257, 292, 330.5]; // meydanın çevresinde derece (0 kuzey, saat yönü)
  const CIT = [[-300.5, -13.5, 1.45], [-300, -17.5, 1.45], [-303.5, 21.5, 0.35], [-289.5, 21, 0.2], [-285.5, 20.2, 0.2], [-326, -34, 1.7], [-361.8, 5.5, 1.5], [-362, 9.6, 1.55], [-344.5, 31, 0.25], [-340.5, 32, 0.25]];
  KD.Yer.push({ ad: 'sislikoy', modeller: [['ev1', { adet: 6, lod: 34 }], ['ev2', { adet: 4, lod: 34 }], ['ev3', { adet: 5, lod: 34 }], ['saat_kulesi', { adet: 1, lod: 50, uzak: 700 }], ['kuyu', { adet: 1, lod: 34, uzak: 150 }], ['kalas', { adet: 6, uzak: 130, golge: false }], ['isikli_cam', { adet: 150, uzak: 300, golge: false }], ['camasir', { adet: 1, uzak: 110, golge: false }]].concat(YA.ESYA),
    koy() {
      const V = KD.Varlik, R = KD.M.RNG(505), baca = [], bos = [], esik = [], yer = KD.Bolge.id.sislikoy.yer = KD.Bolge.id.sislikoy.yer || {}, D = Math.PI / 180; YA.sicak(['ev1', 'ev2', 'ev3', 'saat_kulesi', 'kuyu', 'isikli_cam']);
      YA.zemin([['d', 0, -330, 0, 22.5, 28], ['d', 1, -330, 0, 19.4, 22.2], ['d', 1, -341, -32, 4.9, 6.3], ['s', 1, -312, 3.6, -300, 4, 2.7], ['s', 1, -329.6, 18, -330, 30, 2.7], ['s', 1, -337.5, -18, -341, -28, 2.8], ['s', 0, -334.5, -22, -334, -34, 3], ['s', 0, -334, -34, -335.5, -46, 3], ['s', 0, -343, 17, -350, 27, 1.9], ['s', 0, -350, 27, -357.5, 34, 1.9], ['s', 0, -300, 4, -288, 8, 3], ['s', 0, -288, 8, -262, 14, 2.6], ['d', 0, -288, 8, 3.6, 5.8], ['d', 0, -335.5, -46, 3.6, 5.8], ['d', 0, -357.5, 34, 3.6, 5.8]]);
      const cam = (p, yon, k, sonuk) => { const c = KD.Yapi.koy('isikli_cam', p[0], p[1], p[2], yon, k, 1); c.gizli = !!sonuk; return c; };
      const evler = EV.map(e => { const m = V.yap[e[0]], o = V.koy(e[0], e[1], e[2], e[3], OLC, 0.9 + R() * 0.2, 0.05); YA.fenerler(o, m); for (const b of m.ek.baca) baca.push(YA.dunya(o, b)); esik.push(YA.dunya(o, [e[0] === 'ev2' ? -1.7 : e[0] === 'ev3' ? 1.3 : 0, 0.3, 4.3])); for (const p of m.ek.pencere) { const w = YA.dunya(o, p), q = R(), dis = (w[0] - o.x) * (o.x - S[0]) + (w[2] - o.z) * (o.z - S[1]) > 0; if (q < (dis ? 0.58 : 0.40)) cam(w, o.yon + p[3], p[4] * OLC); else bos.push([w, o.yon + p[3], p[4] * OLC]); } return o; });
      const pn = []; for (let i = 0; i < 24 && bos.length; i++) { const b = bos.splice(Math.floor(R() * bos.length), 1)[0]; pn.push(cam(b[0], b[1], b[2], true)); }
      const k = V.koy('saat_kulesi', -341, -32, 0.315, 1.1, 1, 0.05); YA.fenerler(k, V.yap.saat_kulesi); KD.Isiklar.push({ x: -339.9, y: k.y + 13.6, z: -28.4, r: 13, alev: 0, g: 1.1 });
      const q = V.koy('kuyu', -317.6, 12.4, 0.9, 1.1, 1, 0); YA.fenerler(q, V.yap.kuyu, { r: 7 });
      for (const a of KALAS) V.koy('kalas', a[0], a[1], a[2], 1, 1, a[3]);
      V.koy('camasir', -302.6, 4.4, 1.5, 1, 1, 0);
      for (const e of ESYA) { const o = evler[e[0]], w = YA.dunya(o, [e[2] / OLC * OLC, 0, e[3]]); V.koy(e[1], w[0], w[2], o.yon + e[4], e[5] || 1, 0.9 + R() * 0.2, (e[6] || 0) - 0.03); }
      for (const a of LAMBA) YA.lamba(S[0] + Math.sin(a * D) * 18, S[1] - Math.cos(a * D) * 18, S[0], S[1]); YA.lamba(-297.5, 0.6, -297, 5); YA.lamba(-285, 13.6, -286, 8); YA.lamba(-330.4, -40, -335, -41); YA.lamba(-350, 33.5, -355, 34);
      YA.kedi(evler[8], [4.5, 6.12, 4.3], S); YA.kedi(evler[3], [-4.0, 1.38, 3.9], S); YA.kedi(q, [0.1, 1.05, -1.0], [-330, 0]);
      for (const c of CIT) V.koy('cit_ahsap', c[0], c[1], c[2], 1, 0.9 + R() * 0.2, 0);
      Object.assign(yer, YER, { tas: S, tepe: [[-341, k.y + V.yap.saat_kulesi.ek.tepe[1] * 1.1, -32]], kare: [-327, 10], firlat: [-343.6, 8.8], baca, esik, pencere: pn,
        pencereYak: n => { for (let i = 0; i < pn.length; i++) pn[i].gizli = i >= n; } }); // karanlık pencerelerden n tanesi yansın (0..24)
    } });
})(window.KD);
'''
    open('/home/user/Denizproje/kan-ve-dolunay/js/45-yer-sislikoy.js', 'w').write(js); print(len(js), 'bayt')
