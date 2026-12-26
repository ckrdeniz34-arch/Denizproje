/* Parçacık motoru: çizim işini yapar, neyin nerede uçuşacağına js/18-efekt.js karar verir. Oyun sırasında bellek ayırmaz.
   1. Yumuşaklar (sahne.hacim, yarı boy; sahne.yansima'da ucuz kopya): film karesi oynatan kartlar. Alev, duman, toz, buhar. İşlemcide yürür, uzaktan yakına sıralı tek çizim.
        P.at(tur, x,y,z, vx,vy,vz, boy, omur, isi, ortu) -> sıra no ya da -1      tur: P.tur({...}) ile önceden tanımlanır
        P.kart(x,y,z, boy, ex,ey,ez, don, film, kare, ortu, isi, kapat, yum, r,g,b) -> o kare için tek kart (sürekli yanan ateş, duman direği)
   2. Keskinler (sahne.ana, 80): kıvılcım, kor, damla, parça. Yeri ekran kartında hesaplanır, doğarken bir kez yazılır.
        P.kes(tip, x,y,z, vx,vy,vz, omur, boy, surtunme, cekim, r,g,b, ortu)
   3. Su kartları (sahne.ana, 70): sıçrama filmleri. P.su(x,y,z, boy, ex,ey,ez, don, film, kare, ortu, r,g,b)
   4. Şeritler (sahne.ana, 79): kanat ucu buharı, ok izi. P.serit(kanal, x,y,z, kalinlik, tur)
   5. Havada süzülen zerreler (sahne.ana, 81): kameranın çevresinde dönen kutu, tümü ekran kartında.
   6. Titreyen hava (sahne.hacim, 30): sıcak gazın ve patlama dalgasının arkasını kıvırması; bu karenin katı görüntüsünü kaydırır. P.isi(x,y,z, boy, ex,ey,ez, guc, tip)
   7. Nefes hacmi (sahne.hacim, 38 ya da 45; sahne.yansima 72): ejderhanın alevi. Gazın gerçek yolu (P.hortum.a, 18-efekt.js yazar) boyunca kıvrılan bir koninin içinde ışın yürütülür; 3 boyutlu gürültü gazla birlikte akar
   Filmler: atolye/efekt/ altında benzetilir, paketle.py resme çevirir (veri/efekt*.png + veri/efekt.kkv). */
(function (KK) {
  'use strict';
  const T = THREE, M = KK.M, U = KK.U, TAU = Math.PI * 2, u = v => ({ value: v }), V4 = (a, b, c, d) => new T.Vector4(a, b, c, d), P = KK.Parcacik = { hazir: false, say: { yum: 0, kes: 0, su: 0, alan: 0 } };
  // görüntü düzeyi [D, O, Y]. yum: en çok yumuşak kart, alan: karışan toplam alan (yarı boy ekran sayısı), kes: keskin halka boyu, zerre: havadaki zerreler, isi: titreyen hava kartları, yans: suda yansıma, yog: olay başına parça sayısının çarpanı
  P.AYAR = [{ yum: 420, alan: 4, kes: 900, zerre: 90, isi: 0, yans: 1, yog: .55, adim: 20, adimB: .42 }, { yum: 760, alan: 7, kes: 1700, zerre: 170, isi: 6, yans: 1, yog: .8, adim: 32, adimB: .30 }, { yum: 1200, alan: 11, kes: 2800, zerre: 260, isi: 16, yans: 1, yog: 1, adim: 46, adimB: .23 }];
  const ayar = P.ayar = () => P.AYAR[KK.Kalite ? KK.Kalite.duzey : 2] || P.AYAR[2];
  const YUM = 1200, KES = 2800, SU = 96, KART = 1600;

  /* ---------------- filmler ---------------- */
  // film: { ilk: dokudaki ilk kare, n: kare sayısı, isikli: ışık haritası var mı, hv: hız vektörünün ölçeği (kare boyu), us: yaş -> kare eğrisi, dongu }
  P.film = {}; let tB = null, tA = null, tH = null, tS = null, tN = null, isikN = 0;
  const dizi = (d, w, h, n, bic) => { const t = new T.DataArrayTexture(d, w, h, n); t.format = bic; t.type = T.UnsignedByteType; t.colorSpace = T.NoColorSpace; t.wrapS = t.wrapT = T.ClampToEdgeWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.unpackAlignment = 1; t.needsUpdate = true; return t; };
  // gri resmin baytları (resimdeki her blok bir kanal; satır 0 üst)
  const gri = async ad => { const b = await KK.Y.resim(ad), w = b.width, h = b.height, c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w, h) : Object.assign(document.createElement('canvas'), { width: w, height: h }), x = c.getContext('2d', { willReadFrequently: true, alpha: false }); x.drawImage(b, 0, 0); if (b.close) b.close(); const p = x.getImageData(0, 0, w, h).data; c.width = c.height = 1; return { p, w, h }; };
  // blok: resmin içindeki kare tablosu -> dokunun bir kanalı
  const yerles = (r, by, s, sut, n, d, ilk, kk, kn) => { for (let f = 0; f < n; f++) { const ox = f % sut * s, oy = by + (f / sut | 0) * s; let o = (ilk + f) * s * s * kn + kk; for (let j = 0; j < s; j++) { let q = ((oy + j) * r.w + ox) * 4; for (let i = 0; i < s; i++) { d[o] = r.p[q]; o += kn; q += 4; } } } };
  const bosalt = t => { if (KK.C.r) { KK.C.r.initTexture(t); t.source.data = { data: null, width: t.image.width, height: t.image.height, depth: t.image.depth }; } }; // ekran kartına geçti: işlemcideki kopya bırakılır
  P.yukle = async () => {
    if (P.hazir) return; const k = await KK.Y.kkv('efekt'), B = k.bilgi, s = B.boy, si = B.isikBoy, bN = B.kareN; isikN = B.isikN; const b = new Uint8Array(s * s * 2 * bN), a = new Uint8Array(si * si * 4 * isikN);
    for (const f of B.filmler) { P.film[f.ad] = f; f.pw = new Float32Array(f.pen.map(q => q[2])); f.px = new Float32Array(f.pen.map(q => q[0] - .5)); f.py = new Float32Array(f.pen.map(q => (.5 - q[1]) * (f.oran || 1))); let r = await gri('efekt_' + f.ad); const sut = f.sut, sat = Math.ceil(f.n / sut); yerles(r, 0, s, sut, f.n, b, f.ilk, 0, 2); yerles(r, sat * s, s, sut, f.n, b, f.ilk, 1, 2); if (f.isikli) { r = await gri('efekt_' + f.ad + '_i'); for (let c = 0; c < 4; c++) yerles(r, sat * si * c, si, sut, f.n, a, f.ilk, c, 4); } r = null; }
    tB = dizi(b, s, s, bN, T.RGFormat); tA = dizi(a, si, si, isikN, T.RGBAFormat); tH = dizi(k.hiz, B.hizBoy, B.hizBoy, bN, T.RGFormat); tH.generateMipmaps = false; tH.minFilter = T.LinearFilter; bosalt(tB); bosalt(tA); bosalt(tH);
    if (B.su) { const q = B.su; let ilk = 0; const n = q.filmler.reduce((x, f) => x + f.n, 0), d = new Uint8Array(q.boy * q.boy * 2 * n); for (const f of q.filmler) { f.ilk = ilk; P.film[f.ad] = f; const r = await gri('efekt_' + f.ad), sat = Math.ceil(f.n / f.sut); yerles(r, 0, q.boy, f.sut, f.n, d, ilk, 0, 2); yerles(r, sat * q.boy, q.boy, f.sut, f.n, d, ilk, 1, 2); ilk += f.n; } tS = dizi(d, q.boy, q.boy, n, T.RGFormat); tS.anisotropy = 2; bosalt(tS); }
    gurultuYap(); await hacimGurultu(); kur(); hortumKur(); P.hazir = true;
  };
  // yakından bakınca film karesinin eksik ince ayrıntısı: döşenen gürültü (R kabarık, G ince)
  const gurultuYap = () => { const n = 128, d = new Uint8Array(n * n * 4), r = M.RNG(5), kat = []; for (let o = 0; o < 5; o++) { const f = 4 << o, t = new Float32Array(f * f); for (let i = 0; i < t.length; i++) t[i] = r(); kat.push([f, t]); } const al = (f, t, x, y) => { const i = Math.floor(x), j = Math.floor(y); let a = x - i, b = y - j; a = a * a * (3 - 2 * a); b = b * b * (3 - 2 * b); const i1 = (i + 1) % f, j1 = (j + 1) % f; return (t[j * f + i] * (1 - a) + t[j * f + i1] * a) * (1 - b) + (t[j1 * f + i] * (1 - a) + t[j1 * f + i1] * a) * b; };
    for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let v = 0, w = 0; for (let o = 0; o < 5; o++) { const [f, t] = kat[o], q = al(f, t, i / n * f, j / n * f), z = Math.pow(.6, o); v += z * Math.abs(q * 2 - 1); if (o > 1) w += z * q * 3.4; } const p = (j * n + i) * 4; d[p] = Math.min(255, v * 210); d[p + 1] = Math.min(255, w * 210); d[p + 2] = 0; d[p + 3] = 255; }
    tN = new T.DataTexture(d, n, n); tN.wrapS = tN.wrapT = T.RepeatWrapping; tN.minFilter = T.LinearMipmapLinearFilter; tN.magFilter = T.LinearFilter; tN.generateMipmaps = true; tN.needsUpdate = true; KK.C.r.initTexture(tN); };

  /* ---------------- ortak: örnek (instance) tamponları ---------------- */
  // aynı aralık nesnesi yeniden kullanılır: karede tek bir nesne bile doğmaz
  const tampon = (n, k) => { const b = new T.InstancedInterleavedBuffer(new Float32Array(n * k * 4), k * 4, 1), a = { start: 0, count: 0 }; b.setUsage(T.DynamicDrawUsage); b.yolla = (i, m) => { a.start = i * k * 4; a.count = m * k * 4; b.updateRanges.length = 0; b.updateRanges.push(a); b.needsUpdate = true; }; return b; };
  const bagla = (g, b, k, ad) => { for (let i = 0; i < k; i++) g.setAttribute(ad + i, new T.InterleavedBufferAttribute(b, 4, i * 4)); };
  const SEKIZ = (() => { const c = .42, p = []; for (const [x, y] of [[-1 + c, -1], [1 - c, -1], [1, -1 + c], [1, 1 - c], [1 - c, 1], [-1 + c, 1], [-1, 1 - c], [-1, -1 + c]]) p.push(x, y, 0); return new Float32Array(p); })(), SEKIZI = [0, 1, 2, 0, 2, 3, 0, 3, 4, 0, 4, 5, 0, 5, 6, 0, 6, 7];
  const DORT = new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), DORTI = [0, 1, 2, 0, 2, 3];
  const geo = (p, ix) => { const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(p, 3)); g.setIndex(ix); g.instanceCount = 0; return g; };
  const mesh = (g, m, sahne, sira) => { const h = new T.Mesh(g, m); h.name = 'ates'; h.frustumCulled = false; h.matrixAutoUpdate = false; h.renderOrder = sira; h.visible = false; KK.C.sahne[sahne].add(h); return h; };

  /* ---------------- 1. yumuşak kartlar ---------------- */
  // köşe aşamasında ışık
  const isikVS = () => KK.GL.isikV;
  // sıcaklıktan renk: kenarda koyu kızıl, gövdede turuncu, özde sarı beyaz
  const ALEV = `vec3 alevRenk(float m){ m = max(m, 1e-4); return uAlev * pow(vec3(m), vec3(1.45, 1.82, 2.8)); }`;
  const VSY = `in vec3 position; in vec4 a0, a1, a2, a3, a4; uniform vec4 uYn; uniform float uIsikN;
out vec2 vUv; flat out vec4 vA, vB; flat out vec3 vR, vL, vT, vD, vO, vK, vTs, vSs;
/* a0 yer, yarı en (eksi: aynalı) | a1 eksen (dünya; boyu uzama payı, 0 ise serbest), dönüş | a2 kare, sonraki kare, geçiş, örtü | a3 ısı (eksi: alttan vuran ateş ışığı), kapatma, yumuşama (m), hız ölçeği | a4 renk, ışık payı (ışıksız alev filmlerinde a4.x: karta özgü tohum) */
vec3 X, Y, Z;
void isikEkle(vec3 L, vec3 c){ float x = dot(L, X), y = dot(L, Y), z = dot(L, Z); if (x > 0.) vR += c * x * x; else vL += c * x * x; if (y > 0.) vT += c * y * y; else vD += c * y * y; if (z > 0.) vO += c * z * z; else vK += c * z * z; }
void main(){
  vec3 C = a0.xyz, V = C - uGoz; float d = max(length(V), .01), b = abs(a0.w); V /= d; float yk = smoothstep(uYn.x, uYn.y, d / b) * mix(smoothstep(1.2, 3., d) * mix(a2.x >= uIsikN ? .6 : .30, 1., smoothstep(7., 25., d)), smoothstep(.3, .9, d), a2.x >= uIsikN ? uYn.w : 0.); /* oyunda kamerayla ejderhanın arasına giren duman seyrelir: oyuncu ejderhasını hep görsün. Filmde (uYn.w = 1) yakın alev olduğu gibi durur */
  if (a2.w * yk < .002) { gl_Position = vec4(2., 2., 2., 1.); vUv = vec2(0.); vA = vB = vec4(0.); vR = vL = vT = vD = vO = vK = vTs = vSs = vec3(0.); return; }
  vec3 r = cross(V, vec3(0., 1., 0.)); float rl = length(r); r = rl > .02 ? r / rl : vec3(1., 0., 0.); vec3 q = cross(r, V);
  vec2 e = vec2(dot(a1.xyz, r), dot(a1.xyz, q)); float el = length(e), sx = b; vec2 k = vec2(cos(a1.w), sin(a1.w));
  if (dot(a1.xyz, a1.xyz) > 1e-6) { vec2 s = el > .02 ? e / el : vec2(1., 0.); float w = smoothstep(.02, .22, el); k = normalize(mix(k, s, w) + 1e-4); sx = b * (1. + el); }
  X = r * k.x + q * k.y; Y = -r * k.y + q * k.x; if (a0.w < 0.) Y = -Y; Z = -V;
  float it = min(b * uYn.z, d * .6); vec3 Q = C - V * it; float ol = (d - it) / d; vec2 c = position.xy; Q += (X * (c.x * sx) + Y * (c.y * b)) * ol;
  gl_Position = uGP * vec4(Q, 1.); vUv = vec2(c.x, -c.y) * .5 + .5; vA = vec4(a2.xyz, min(a2.w * yk, 1.)); vB = vec4(max(a3.x, 0.), a3.y, 1. / max(a3.z, .05), a3.w);
  vec3 s0 = sis(vec3(0.), C); vTs = max(sis(vec3(1.), C) - s0, 0.); vSs = s0; vR = vL = vT = vD = vO = vK = vec3(0.);
  if (a2.x >= uIsikN) vR.x = a4.x; else {
    /* güneş: ileri saçılma (güneşe bakarken dumanın kenarı parlar), dağların ve yapıların gölgesi */
    float mu = max(dot(V, uGunYon), 0.), mu2 = mu * mu; isikEkle(uGunYon, uGunRenk * gunesHava(C) * (.27 + .5 * mu2 * mu2 * mu2) * a4.w);
    vec3 yu = ortam(vec3(0., 1., 0.)), as = ortam(vec3(0., -1., 0.)), or = .5 * (yu + as); vR += mix(or, X.y > 0. ? yu : as, abs(X.y)) * .30; vL += mix(or, X.y > 0. ? as : yu, abs(X.y)) * .30; vT += mix(or, Y.y > 0. ? yu : as, abs(Y.y)) * .30; vD += mix(or, Y.y > 0. ? as : yu, abs(Y.y)) * .30; vO += or * .30; vK += or * .12;
    for (int i = 0; i < 4; i++) { vec4 f = uAtes[i]; if (f.w <= 0.) continue; vec3 L = f.xyz - C; float d2 = dot(L, L), g = max(1. - d2 / (f.w * f.w), 0.); if (g <= 0.) continue; float dd = sqrt(d2); L /= dd + .01; vec3 w = uAtesR[i] * (g * g / (1. + d2 * .012)) * .085; float yay = clamp(dd / (b * 1.5), 0., 1.); isikEkle(L, w * yay); w *= (1. - yay) * .3; vR += w; vL += w; vT += w; vD += w; vO += w; }
    if (uSimsek.w > 0.) isikEkle(normalize(vec3(.3, 1., .2)), uSimsek.rgb * uSimsek.w * .3);
    if (a3.x < 0.) isikEkle(vec3(0., -1., 0.), vec3(7., 2.5, .5) * -a3.x); /* altında yanan ateşin parıltısı */
    vec3 a = a4.rgb * vTs; vR *= a; vL *= a; vT *= a; vD *= a; vO *= a; vK *= a; } }`;
  const FSY = `in vec2 vUv; flat in vec4 vA, vB; flat in vec3 vR, vL, vT, vD, vO, vK, vTs, vSs; uniform highp sampler2DArray tB, tA, tH; uniform sampler2D tN; uniform vec4 uYn, uAk; uniform vec3 uAlev; uniform float uIsikN; out vec4 oRenk; ${ALEV}
void main(){
  vec2 uv = vUv; float k = vA.z;
#ifdef YANSIMA
  vec2 m = texture(tB, vec3(uv, vA.x)).rg; float ga = 1.;
#else
  vec2 h = (texture(tH, vec3(uv, vA.x)).rg - .50196) * vB.w, u0 = uv - h * k, u1 = uv + h * (1. - k); vec2 m = mix(texture(tB, vec3(u0, vA.x)).rg, texture(tB, vec3(u1, vA.y)).rg, k); float ga = yumusak(1. / vB.z);
#ifdef INCE
  float by = 1. / max(length(dFdx(uv)) * 90., 1e-3), in1 = smoothstep(1.1, 3., by); if (in1 > 0.) { vec2 n = textureLod(tN, u0 * 2.3 + fract(vA.x * .37), 0.).rg - .45; float w = m.r * (1. - m.r) * 4.; m.r = clamp(m.r + (n.r * .5 + n.g * .3) * w * in1, 0., 1.); m.g = clamp(m.g * (1. + (n.g * .55 + n.r * .35) * in1), 0., 1.); }
#endif
#endif
  float op = vA.w; /* uAk: patlama filminin kare sayısı, ilk nefes karesi, ilk yer alevi karesi */
  if (vA.x < uAk.x || vA.x >= uAk.y) {
    /* alevin ısısı filmin ilerisinde düzleşir (düz kızıl leke), patlamanın ilk karelerinde ise taşar (düz sarı): yerel ortalamadan sapmayı büyütmek kıvrımları geri getirir */
    float or = textureLod(tB, vec3(uv, vA.x), 3.6).g, gec = (1. - smoothstep(.34, .80, or)), ic = smoothstep(.45, .95, m.r); /* kenardaki parlak çizgi büyütülmesin */ if (vA.x < uAk.x) m.g = max(or * mix(.78, 1., gec) + (m.g - or) * mix(.6, mix(2.3, 1.6, gec), ic), 0.) * mix(.72, 1., ic); else if (vA.x < uAk.z) {
      vec2 g = textureLod(tN, uv * .40 + vR.x * vec2(7.3, 3.1), 0.).rg; m.g = max(or * mix(1., .86, gec) + (m.g - or) * mix(1.4, 2.4, gec) + (g.r - .36) * .42 * gec, 0.); float q = g.r * .74 + g.g * .22; m.r *= clamp((op * 1.6 - 1. + q) * 2.2, 0., 1.); op = sqrt(op); /* solarken bütünüyle silinmez, dillere ayrılır */ }
    else { float v = abs(uv.y * 2. - 1.), g = textureLod(tN, vec2(uv.y * .55 + vR.x * 5.7, vR.x * 3.3 + uv.x * .2), 0.).r; m.r *= smoothstep(0., .13, uv.x - .03 - .30 * v * v - .16 * (g - .30)); /* taban çizgisi düz kesilmesin: yuvarlak ve girintili */ } }
  float a = m.r * op * ga; if (a < .003) discard; float is = m.g * m.g * vB.x; vec3 c = alevRenk(is) * (vA.x < uIsikN ? 1. : smoothstep(.0, .13, is)) * vTs;
  if (vA.x < uIsikN) {
#ifdef YANSIMA
    vec4 l = texture(tA, vec3(uv, vA.x));
#else
    vec4 l = mix(texture(tA, vec3(u0, vA.x)), texture(tA, vec3(u1, vA.y)), k);
#endif
    l *= .30 + .85 * l; float o = dot(l, vec4(.25)), y = m.r, y2 = y * y; y2 *= y2; c += vR * l.r + vL * l.g + vT * l.b + vD * l.a + vO * (.34 + .52 * o) + vK * (1. - .4 * y - .35 * y2 * y2); }
  oRenk = vec4(min(c * a + vSs * a * vB.y, vec3(64.)), a * vB.y);
}`;
  let mY = null, mYa = null, gY = null, bY = null, hY = null, hYa = null; const uYn = V4(.35, 1.5, .4, 0), uAlev = new T.Vector3(15, 6.0, 1.45); P.uAlev = uAlev;
  // çizim listesi: bu karenin bütün yumuşak kartları (20 sayı), sonra uzaktan yakına dizilip tampona yazılır
  const L = new Float32Array(KART * 20), Lz = new Float32Array(KART), Lo = new Uint16Array(KART), KOVA = 1024, kova = new Uint16Array(KOVA + 1), Lk = new Uint16Array(KART), Lr = new Float32Array(KART), La = new Float32Array(KART); let ln = 0;
  // kameranın görüş alanı (dört yan düzlem + bakış yönü); suyun aynasında görünecekler için dik eksen bol tutulur
  const gz = { x: 0, y: 0, z: 0, fx: 0, fy: 0, fz: -1, rx: 1, ry: 0, rz: 0, ux: 0, uy: 1, uz: 0, tx: 1, ty: 1, nx: 1, ny: 1, px: 1 };
  const kamAl = () => { const k = KK.C.kam; k.updateMatrixWorld(true); const e = k.matrixWorld.elements, p = k.projectionMatrix.elements; gz.x = e[12]; gz.y = e[13]; gz.z = e[14]; gz.rx = e[0]; gz.ry = e[1]; gz.rz = e[2]; gz.ux = e[4]; gz.uy = e[5]; gz.uz = e[6]; gz.fx = -e[8]; gz.fy = -e[9]; gz.fz = -e[10]; gz.tx = 1 / p[0]; gz.ty = 1 / p[5]; gz.nx = Math.sqrt(1 + gz.tx * gz.tx); gz.ny = Math.sqrt(1 + gz.ty * gz.ty); gz.px = p[5] * KK.C.ph * .25; };
  // görünürse derinliği, değilse -1
  const gorur = (x, y, z, r) => { const dx = x - gz.x, dy = y - gz.y, dz = z - gz.z, f = dx * gz.fx + dy * gz.fy + dz * gz.fz; if (f < -r) return -1; const a = Math.abs(dx * gz.rx + dy * gz.ry + dz * gz.rz); if (a > f * gz.tx + r * gz.nx) return -1; const b = Math.abs(dx * gz.ux + dy * gz.uy + dz * gz.uz); if (b > f * gz.ty + r * gz.ny) { const ya = -y - gz.y, f2 = dx * gz.fx + ya * gz.fy + dz * gz.fz; if (y > 160 || Math.abs(dx * gz.ux + ya * gz.uy + dz * gz.uz) > f2 * gz.ty + r * gz.ny) return -1; } return f > .1 ? f : .1; };
  P.gorur = gorur; P.goz = gz;
  /* tek kart. film: P.film nesnesi, kare: kesirli kare no (döngülü filmde taşabilir). ex ey ez: filmin x ekseninin dünyadaki yönü (boyu = uzama payı). kapat: 0 yalnız ışık .. 1 arkayı tam örter. on: 0-1 seyreltme sırası (sabit rasgele) */
  P.kart = (x, y, z, boy, ex, ey, ez, don, F, kare, ortu, isi, kapat, yum, r, g, b, isik, on) => {
    if (ln >= KART || ortu < .003) return; const ab = boy < 0 ? -boy : boy, uz = 1 + Math.sqrt(ex * ex + ey * ey + ez * ez), f = gorur(x, y, z, ab * uz); if (f < 0) return; const px = ab / f * gz.px; if (px < .35) return;
    const n = F.n; let k0, k1, k; if (F.dongu) { kare = kare % n; if (kare < 0) kare += n; k0 = kare | 0; k1 = k0 + 1 === n ? 0 : k0 + 1; k = kare - k0; } else { kare = kare < 0 ? 0 : kare > n - 1 ? n - 1 : kare; k0 = kare | 0; k1 = k0 + 1 < n ? k0 + 1 : k0; k = kare - k0; }
    const o = ln * 20; L[o] = x; L[o + 1] = y; L[o + 2] = z; L[o + 3] = boy; L[o + 4] = ex; L[o + 5] = ey; L[o + 6] = ez; L[o + 7] = don; L[o + 8] = F.ilk + k0; L[o + 9] = F.ilk + k1; L[o + 10] = k; L[o + 11] = ortu; L[o + 12] = isi; L[o + 13] = kapat; L[o + 14] = yum; L[o + 15] = F.hv; L[o + 16] = r; L[o + 17] = g; L[o + 18] = b; L[o + 19] = isik;
    Lz[ln] = f; Lr[ln] = on; const W = KK.C.pw * .25, H = KK.C.ph * .25, w = Math.min(px * uz, W * 1.1), h = Math.min(px, H * 1.1); La[ln] = w * h / (W * H) * .83; ln++; };
  const yumCiz = () => {
    // toplam alan bütçesi: sığmıyorsa büyük kartların bir bölümü (her zaman aynı kartlar, sabit sırayla) solar, kalanlar yoğunlaşır
    const A = ayar(); let alan = 0; for (let i = 0; i < ln; i++) alan += La[i]; P.say.alan = alan; if (alan > A.alan) { const p = Math.max(A.alan / alan, .12); for (let i = 0; i < ln; i++) if (La[i] > .02) { const s = M.clamp((p * 1.15 - Lr[i]) * 6, 0, 1), q = i * 20 + 11; L[q] = s * (1 - Math.pow(1 - Math.min(L[q], .995), 1 + (1 / p - 1) * .5)); } }
    let n = 0; const en = Math.min(A.yum, YUM); kova.fill(0); const olc = KOVA / Math.log(1 + 2600 / 6); for (let i = 0; i < ln; i++) { if (L[i * 20 + 11] < .003) { Lk[i] = 65535; continue; } let k = KOVA - 1 - (Math.log(1 + Lz[i] / 6) * olc | 0); k = k < 0 ? 0 : k > KOVA - 1 ? KOVA - 1 : k; Lk[i] = k; kova[k + 1]++; n++; } for (let i = 0; i < KOVA; i++) kova[i + 1] += kova[i];
    for (let i = 0; i < ln; i++) if (Lk[i] !== 65535) Lo[kova[Lk[i]]++] = i; const at = n > en ? n - en : 0, a = bY.array; let q = 0; for (let j = at; j < n; j++) { let o = Lo[j] * 20; for (let e = o + 20; o < e; o++) a[q++] = L[o]; } n -= at; P.say.yum = n; gY.instanceCount = n; hY.visible = n > 0; hYa.visible = n > 0 && A.yans > 0; if (n) bY.yolla(0, n); ln = 0; };

  /* yürüyen yumuşaklar. tur alanları: film, us (yaş -> kare eğrisi), k1 (filmin bittiği yer 0-1), hizK (kare/sn, döngülülerde), b0 b1 (boy başı ve sonu, çarpan), bk (büyüme hızı), surt (hava direnci 1/sn), kal (kaldırma m/s²) kalS (sönmesi 1/sn), savur (gürültü m/s²), ruz (rüzgâra uyma 0-1),
     o0 o1 (belirme ve solma başlangıcı 0-1), ortu, us2 (solma üssü), i0 i1 (ısı başı ve sonu), ik (soğuma eğrisi), surt2 surtS (ömrün surtS payından sonra direnç surt2'ye çıkar), film2 (hareketin ucundan bakınca oynayan film), pen (1: boy, benzetim kutusunun yarı boyudur; kart filmin penceresini izler), dik (yalım: hep göğe uzanır, uzama payı), olay(i, x,y,z, vx,vy,vz, boy) ömrün olayS payı dolunca bir kez çağrılır (alev sönerken duman bırakır), kapat, yum (boya göre), uza (hız başına uzama), uzaEn (en çok), don (dönme hızı), yer (yere çarpar), r g b (renk), isik, son (ölünce çağrılır) */
  const TUR = []; P.tur = o => { TUR.push(Object.assign({ film: '', us: 1, hizK: 0, b0: 1, b1: 1, bk: 2, surt: 1, kal: 0, kalS: 0, savur: 0, ruz: .5, o0: .08, o1: .5, ortu: 1, us2: 1, i0: 0, i1: 0, ik: 1, kapat: 1, yum: .8, uza: 0, uzaEn: 1.6, don: .3, yer: 0, r: .5, g: .5, b: .5, isik: 1, k1: 1, surt2: -1, surtS: .5, film2: '', pen: 0, dik: 0, olay: null, olayS: .6, F: null, F2: null, ks: 1 }, o)); return TUR.length - 1; };
  const A1 = () => new Float32Array(YUM), yx = A1(), yy = A1(), yz = A1(), yvx = A1(), yvy = A1(), yvz = A1(), yt = A1(), yT = A1(), yb = A1(), yi = A1(), yo = A1(), yd = A1(), yw = A1(), yr = A1(), yk = A1(), yn0 = A1(), yn1 = A1(), yn2 = A1(), ynd = A1(), yh = A1(), yp = new Uint8Array(YUM); let yn = 0; const rs = M.RNG(77);
  P.rs = rs; P.yer = (x, z) => KK.Arazi.yuk(x, z);
  P.at = (tur, x, y, z, vx, vy, vz, boy, omur, isi, ortu) => {
    if (!TUR[tur]) return -1; let i = yn; if (yn >= Math.min(ayar().yum, YUM)) { let e = -1; for (let q = 0; q < 24; q++) { const j = rs() * yn | 0, k = yt[j] / yT[j]; if (k > e) { e = k; i = j; } } if (e < .35) return -1; } else yn++; // yer yoksa ömrünün sonuna gelmiş birinin yerine geçer
    yx[i] = x; yy[i] = y; yz[i] = z; yvx[i] = vx; yvy[i] = vy; yvz[i] = vz; yt[i] = 0; yT[i] = omur; yb[i] = boy; yi[i] = isi === undefined ? 1 : isi; yo[i] = ortu === undefined ? 1 : ortu; yd[i] = rs() * TAU; yw[i] = (rs() * 2 - 1) * TUR[tur].don; yr[i] = rs(); yk[i] = rs() < .5 ? -1 : 1; ynd[i] = -1e9; yh[i] = 0; yp[i] = tur; return i; };
  // parçacığın önündeki yüzey: n·p < d olunca yüzey boyunca yayılır
  P.yuzey = (i, nx, ny, nz, d) => { if (i < 0) return; yn0[i] = nx; yn1[i] = ny; yn2[i] = nz; ynd[i] = d; };
  P.gec = (i, sn) => { if (i >= 0) yt[i] = -sn; }; // sn kadar sonra belirir
  P.don = (i, a, kare) => { if (i >= 0) { yd[i] = a; yh[i] = kare || 0; } }; // kare: filmin başladığı yer 0-1
  P.temizle = () => { yn = 0; ln = 0; sn = 0; if (bK) { bK.array.fill(0); kesI = 0; kesN = 0; kesBit = -1; bK.yolla(0, KES); } for (let i = 0; i < KANAL; i++) { sN[i] = 0; } };
  P.adim = w => {
    if (!P.hazir || w <= 0) return; const rz = U.uRuzgar.value, wx = rz.x * 3, wz = rz.y * 3, zt = U.uZaman.value.x; for (let i = 0; i < TUR.length; i++) TUR[i].ks = Math.exp(-TUR[i].surt * w);
    for (let i = 0; i < yn; i++) {
      const t = yt[i] += w; if (t < 0) continue; if (t >= yT[i]) { yn--; if (i < yn) { const j = yn; yx[i] = yx[j]; yy[i] = yy[j]; yz[i] = yz[j]; yvx[i] = yvx[j]; yvy[i] = yvy[j]; yvz[i] = yvz[j]; yt[i] = yt[j]; yT[i] = yT[j]; yb[i] = yb[j]; yi[i] = yi[j]; yo[i] = yo[j]; yd[i] = yd[j]; yw[i] = yw[j]; yr[i] = yr[j]; yk[i] = yk[j]; yn0[i] = yn0[j]; yn1[i] = yn1[j]; yn2[i] = yn2[j]; ynd[i] = ynd[j]; yh[i] = yh[j]; yp[i] = yp[j]; i--; } continue; }
      const q = TUR[yp[i]]; if (q.olay && t >= q.olayS * yT[i] && t - w < q.olayS * yT[i]) q.olay(i, yx[i], yy[i], yz[i], yvx[i], yvy[i], yvz[i], yb[i] * (q.b0 + (q.b1 - q.b0) * (1 - Math.exp(-q.bk * q.olayS)))); let k = q.ks; if (q.surt2 >= 0) { const s = t / yT[i]; if (s > q.surtS) k = Math.exp(-w * (q.surt + (q.surt2 * (.5 + yr[i]) - q.surt) * Math.min((s - q.surtS) * 3, 1))); } const ax = wx * q.ruz, az = wz * q.ruz; let vx = (yvx[i] - ax) * k + ax, vy = yvy[i] * k, vz = (yvz[i] - az) * k + az;
      if (q.kal) vy += q.kal * (.45 + 1.1 * yr[i]) * (q.kalS ? Math.exp(-q.kalS * t) : 1) * w; if (q.savur) { const s = q.savur * w, f = 6.3 * yr[i], x = yx[i] * .13, y = yy[i] * .13, z = yz[i] * .13; vx += s * (Math.sin(y * 1.7 + zt * .9 + f) + Math.cos(z * 2.3 - zt * .7 + f * 2)); vy += s * .7 * (Math.sin(z * 1.9 + zt * .8 + f) + Math.cos(x * 2.1 + zt * 1.1 + f * 3)); vz += s * (Math.sin(x * 1.6 - zt * .85 + f) + Math.cos(y * 2.2 + zt * .6 + f)); }
      let x = yx[i] + vx * w, y = yy[i] + vy * w, z = yz[i] + vz * w; const b = yb[i] * (q.b0 + (q.b1 - q.b0) * (1 - Math.exp(-q.bk * t / yT[i])));
      if (ynd[i] > -1e8) { const a = yn0[i], c = yn1[i], e = yn2[i], s = a * x + c * y + e * z - ynd[i] - b * .32; if (s < 0) { x -= a * s; y -= c * s; z -= e * s; const n = vx * a + vy * c + vz * e; if (n < 0) { vx -= a * n; vy -= c * n; vz -= e * n; const f = -n * (.55 + .5 * yr[i]), g = yr[i] * 251.3, h = Math.sin(g), l = Math.cos(g); let tx = c * h - e * l * .5, ty = e * h * .2 + a * l * .5, tz = -a * h + c * l; const m = 1 / Math.sqrt(tx * tx + ty * ty + tz * tz + 1e-6), o = tx * a + ty * c + tz * e; tx = (tx - a * o) * m; ty = (ty - c * o) * m; tz = (tz - e * o) * m; vx = vx * .55 + tx * f + a * f * .06; vy = vy * .55 + ty * f + c * f * .06; vz = vz * .55 + tz * f + e * f * .06; } } }
      if (q.yer) { const h = Math.max(P.yer(x, z), 0) + b * q.yer; if (y < h) { y += (h - y) * Math.min(1, w * 9); if (vy < 0) vy *= .3; } }
      yx[i] = x; yy[i] = y; yz[i] = z; yvx[i] = vx; yvy[i] = vy; yvz[i] = vz; yd[i] += yw[i] * w; } };
  // a: son iki adım arasındaki yer; geri = bir adımın dünya süresinin kalanı
  const yumListe = geri => {
    for (let i = 0; i < yn; i++) {
      if (yt[i] < 0) continue; const q = TUR[yp[i]], t = Math.max(yt[i] - geri, 0), s = t / yT[i]; let o = q.ortu * yo[i]; if (s < q.o0) o *= s / q.o0; if (s > q.o1) o *= Math.pow(Math.max(1 - (s - q.o1) / (1 - q.o1), 0), q.us2); if (o < .003) continue;
      let F = q.F || (q.F = P.film[q.film]); if (!F) continue; let b = yb[i] * (q.b0 + (q.b1 - q.b0) * (1 - Math.exp(-q.bk * s))), x = yx[i] - yvx[i] * geri, y = yy[i] - yvy[i] * geri, z = yz[i] - yvz[i] * geri, ex = 0, ey = 0, ez = 0;
      if (q.uza) { // hıza yatan kart; hareketin ucundan bakılınca öteki film (yuvarlak bakış)
        const v = Math.sqrt(yvx[i] * yvx[i] + yvy[i] * yvy[i] + yvz[i] * yvz[i]) + .01, m = Math.min(v * q.uza, q.uzaEn) / v; ex = yvx[i] * m; ey = yvy[i] * m; ez = yvz[i] * m;
        if (q.film2) { const dx = x - gz.x, dy = y - gz.y, dz = z - gz.z, c = Math.abs(dx * yvx[i] + dy * yvy[i] + dz * yvz[i]) / (Math.sqrt(dx * dx + dy * dy + dz * dz) * v + .01); if (c > .80 + .13 * yr[i]) { F = q.F2 || (q.F2 = P.film[q.film2]); ex = ey = ez = 0; } } }
      if (q.dik) { ex = U.uRuzgar.value.x * .08; ey = q.dik; ez = U.uRuzgar.value.y * .08; } // yalım: filmin ekseni göğe bakar
      const is = q.i0 === 0 && q.i1 === 0 ? 0 : yi[i] * (q.i1 + (q.i0 - q.i1) * Math.pow(1 - s, q.ik)), h = yh[i] * (F.n - 1), kare = F.dongu ? yr[i] * F.n + t * q.hizK : h + Math.pow(s, q.us) * (q.k1 * (F.n - 1) - h);
      if (q.pen) { const k = Math.min(kare | 0, F.n - 1), k1 = k + 1 < F.n ? k + 1 : k, g = kare - k, w = 2 * b, ox = (F.px[k] + (F.px[k1] - F.px[k]) * g) * w * yk[i]; x += gz.rx * ox; z += gz.rz * ox; y += (F.py[k] + (F.py[k1] - F.py[k]) * g) * w; b *= F.pw[k] + (F.pw[k1] - F.pw[k]) * g; }
      P.kart(x, y, z, b * yk[i], ex, ey, ez, yd[i] - yw[i] * geri, F, kare, o, is, q.kapat, b * q.yum, F.isikli ? q.r : yr[i], q.g, q.b, q.isik, yr[i]); } };

  /* ---------------- 2. keskinler: kıvılcım, kor, damla, parça, parıltı, halka ---------------- */
  /* tip: 0 kıvılcım (soğuyan, uzayan), 1 kor (yavaş, kırpışan, savrulan), 2 damla (güneşte parlayan), 3 parıltı (büyüyen yumuşak ışık), 4 halka (genişleyen basınç halkası), 5 parça (koyu taş, kıymık), 6 tüy */
  const VSK = `in vec3 position; in vec4 b0, b1, b2, b3; uniform float uT; out vec2 vUv; flat out vec4 vC; flat out vec3 vE;
void main(){
  float t = uT - b0.w, ti = b2.w; vUv = vec2(0.); vC = vec4(0.); vE = vec3(0.); gl_Position = vec4(2., 2., 2., 1.); if (t < 0. || t >= b1.w) return; float s = t / b1.w, k = max(b2.y, .01);
  vec3 ru = vec3(uRuzgar.x, 0., uRuzgar.y) * 3., son = ru * min(k, 1.) + vec3(0., -b2.z / k, 0.), f = b1.xyz - son; float e = exp(-k * t); vec3 C = b0.xyz + son * t + f * ((1. - e) / k), v = son + f * e;
  if (ti == 1. || ti == 6.) { float h = fract(b0.w * 7.13 + b0.x * .37) * 6.28; C += vec3(sin(t * 2.1 + h) + sin(t * 4.7 + h * 2.), sin(t * 1.7 + h * 3.) * .6, cos(t * 2.4 + h * 1.3) + cos(t * 5.1 + h)) * min(t, 1.2) * (ti == 6. ? .5 : .35); }
  float zem = ti == 3. || ti == 4. ? 1. : smoothstep(-.35, .05, C.y - max(arz(C.xz).x, 0.)); if (zem <= 0.) return;
  vec3 V = C - uGoz; float d = length(V), p = max(d, .1) * uEkran.z; V /= max(d, .01); vec3 r = normalize(cross(V, vec3(0., 1., 0.)) + vec3(1e-4, 0., 0.)), q = cross(r, V); vec3 c = b3.rgb; float a = b3.w, b = b2.x, uz = 0.;
  if (ti == 0.) { float g = 1. - s; c *= vec3(1., mix(.25, 1., g), mix(.03, 1., g * g)) * (.15 + 1.6 * g * g); b *= .5 + .5 * g; uz = length(v) * .016; }
  else if (ti == 1.) { float g = 1. - s; c *= vec3(1., mix(.45, 1., g), mix(.2, 1., g)) * (.35 + .65 * g) * (.55 + .45 * sin(t * 23. + b0.x * 9.)); uz = length(v) * .012; }
  else if (ti == 2.) { uz = length(v) * .014; a *= (1. - smoothstep(.7, 1., s)); c *= (1. - smoothstep(.7, 1., s)); }
  else if (ti == 3.) { b *= mix(.55, 1., 1. - e); float g = (1. - s) * (1. - s); c *= g; a *= g; }
  else if (ti == 4.) { float g = 1. - s; b *= 1. - g * g * g; c *= g * g; a *= g * g; }
  else { a *= (1. - smoothstep(.8, 1., s)); }
  if (ti < 1.5) b = min(b, p * 2.4); /* kameranın dibindeki kıvılcım iri beyaz leke olmasın */
  vec2 w = vec2(max(b, p * .55), 1.); float kis = ti == 3. || ti == 4. ? 1. : min(1., b / (p * .55)); if (ti < 3.) { float L = max(uz * .5, w.x); vec2 y = vec2(dot(v, r), dot(v, q)); float yl = length(y); y = yl > .01 ? y / yl : vec2(1., 0.); L = max(w.x, min(uz * .5 * yl / max(length(v), .01), 40. * p) + w.x); vec3 X = r * y.x + q * y.y, Y = -r * y.y + q * y.x; C += X * position.x * L + Y * position.y * w.x; vE = vec3(L / w.x, 0., ti); kis *= mix(1., w.x * 2.2 / L, .55); }
  else { float dn = ti >= 5. ? b0.x * 3. + t * (6. + fract(b0.w * 9.7) * 9.) : 0.; vec2 kk = vec2(cos(dn), sin(dn)); float in2 = ti == 6. ? .3 + .7 * abs(sin(t * 5. + b0.z)) : 1.; C += (r * (position.x * kk.x - position.y * in2 * kk.y) + q * (position.x * kk.y + position.y * in2 * kk.x)) * w.x; vE = vec3(1., b0.x + b0.w, ti); }
  if (d < 1.2) return; float mu = max(dot(V, uGunYon), 0.);
  if (ti == 2.) { float g = araziGolge(C); c = (uGunRenk * g * (.10 + 1.5 * pow(mu, 6.)) + ortam(vec3(0., 1., 0.)) * .55) * b3.rgb; } else if (ti >= 5.) { float g = araziGolge(C); c = (uGunRenk * g * (.12 + .2 * mu) + ortam(vec3(0., 1., 0.)) * .8) * b3.rgb; }
  vec3 s0 = sis(vec3(0.), C), T = max(sis(vec3(1.), C) - s0, 0.); vC = vec4(c * T + (ti == 2. || ti >= 5. ? s0 : vec3(0.)), a) * (kis * zem); vUv = position.xy; gl_Position = uGP * vec4(C, 1.); }`;
  const FSK = `in vec2 vUv; flat in vec4 vC; flat in vec3 vE; out vec4 oRenk;
void main(){ float k; vec2 q = vUv; if (vE.z < 3.) { vec2 g = vec2(max(abs(q.x) * vE.x - (vE.x - 1.), 0.), q.y); float r = dot(g, g); k = vE.z == 2. ? (1. - smoothstep(.35, 1., r)) : exp(-r * 3.2) - .04; if (vE.z == 0.) k *= smoothstep(-1.2, .9, q.x); } else if (vE.z == 3.) { float r = dot(q, q); float y = max(1. - sqrt(r), 0.); k = max(y * y * y * 1.1 / (1. + r * 26.) - .0022, 0.) * yumusak(5.); /* kenarında daire, yere değdiği yerde düz çizgi kalmasın */ } else if (vE.z == 4.) { float r = length(q); k = (1. - smoothstep(.965, 1., r)) * smoothstep(.80, .965, r); k *= k; }
  else if (vE.z == 5.) { float m = 0.; for (int i = 0; i < 5; i++) { float h = fract(sin(vE.y * 12.9898 + float(i) * 78.233) * 43758.5453), a = (float(i) + h * .75) * 1.25664; m = max(m, dot(q, vec2(cos(a), sin(a))) / (.34 + .5 * fract(h * 7.31))); } k = (1. - smoothstep(.86, 1., m)); } else { float w = .30 * sqrt(max(1. - q.x * q.x, 0.)) * (1. + .5 * q.x); k = smoothstep(w, w * .6, abs(q.y - .12 * q.x * q.x)); }
  if (k <= .002) discard; oRenk = vC * k; }`;
  let mK = null, gK = null, bK = null, hK = null, kesI = 0, kesN = 0, kesBit = -1, ki0 = -1, ki1 = -1, kesT = 0; const uT = u(0);
  P.kes = (tip, x, y, z, vx, vy, vz, omur, boy, surt, cek, r, g, b, ortu) => {
    if (!P.hazir) return; const n = Math.min(ayar().kes, KES); if (kesI >= n) kesI = 0; const a = bK.array, o = kesI * 16; a[o] = x; a[o + 1] = y; a[o + 2] = z; a[o + 3] = kesT; a[o + 4] = vx; a[o + 5] = vy; a[o + 6] = vz; a[o + 7] = omur; a[o + 8] = boy; a[o + 9] = surt; a[o + 10] = cek; a[o + 11] = tip; a[o + 12] = r; a[o + 13] = g; a[o + 14] = b; a[o + 15] = ortu;
    if (ki0 < 0) ki0 = kesI; ki1 = kesI; if (++kesI > kesN) kesN = kesI; if (kesT + omur > kesBit) kesBit = kesT + omur; };
  const kesCiz = geri => { uT.value = kesT - geri; if (ki0 >= 0) { if (ki1 >= ki0) bK.yolla(ki0, ki1 - ki0 + 1); else bK.yolla(0, kesN); ki0 = -1; } hK.visible = kesBit > kesT - .1; gK.instanceCount = kesN; P.say.kes = hK.visible ? kesN : 0; if (!hK.visible && kesT > 600) { kesT = 0; kesBit = -1; kesI = kesN = 0; bK.array.fill(0); } };

  /* ---------------- 3. su kartları: sıçrama filmleri, güneşi arkadan alan beyaz teller ---------------- */
  const VSS = `in vec3 position; in vec4 a0, a1, a2, a3; out vec2 vUv; flat out vec4 vA; flat out vec3 vG, vO;
void main(){ vec3 C = a0.xyz, V = C - uGoz; float d = max(length(V), .01), b = abs(a0.w); V /= d; float yk = smoothstep(2., 6., d); vUv = vec2(0.); vA = vec4(0.); vG = vO = vec3(0.); if (a2.w * yk < .003) { gl_Position = vec4(2., 2., 2., 1.); return; }
  vec3 r = normalize(cross(V, vec3(0., 1., 0.)) + vec3(1e-4, 0., 0.)), q = cross(r, V); vec2 e = vec2(dot(a1.xyz, r), dot(a1.xyz, q)), k = vec2(cos(a1.w), sin(a1.w)); if (dot(a1.xyz, a1.xyz) > 1e-6) { float el = length(e); k = el > .02 ? e / el : vec2(1., 0.); } vec3 X = r * k.x + q * k.y, Y = -r * k.y + q * k.x; if (a0.w < 0.) X = -X;
  vec3 P = C + (X * position.x + Y * position.y) * b; gl_Position = uGP * vec4(P, 1.); vUv = vec2(position.x, -position.y) * .5 + .5; vA = vec4(a2.xyz, a2.w * yk);
  float mu = max(dot(V, uGunYon), 0.), g = gunesHava(C + vec3(0., b * .3, 0.)); vec3 s0 = sis(vec3(0.), C), T = max(sis(vec3(1.), C) - s0, 0.); vG = uGunRenk * g * (.28 + .85 * pow(mu, 5.)) * a3.rgb * T; vO = ortam(vec3(0., 1., 0.)) * .75 * a3.rgb * T + s0; }`;
  const FSS = `in vec2 vUv; flat in vec4 vA; flat in vec3 vG, vO; uniform highp sampler2DArray tS; out vec4 oRenk;
void main(){ vec2 m = mix(texture(tS, vec3(vUv, vA.x)).rg, texture(tS, vec3(vUv, vA.y)).rg, vA.z); float a = m.r * vA.w; if (a < .004) discard; float l = m.g * (.25 + 1.05 * m.g); vec3 c = vG * (l * 1.35) + vO * (.25 + .8 * l); oRenk = vec4(min(c, vec3(24.)) * a, a); }`;
  let mS = null, gS = null, bS = null, hS = null, hSa = null, sn = 0; const LS = new Float32Array(SU * 16), LSz = new Float32Array(SU), LSo = new Uint8Array(SU);
  P.su = (x, y, z, boy, ex, ey, ez, don, F, kare, ortu, r, g, b) => { if (sn >= SU || !F || ortu < .003) return; const f = gorur(x, y, z, Math.abs(boy) * 1.4); if (f < 0) return; const n = F.n; kare = kare < 0 ? 0 : kare > n - 1 ? n - 1 : kare; const k0 = kare | 0, o = sn * 16; LS[o] = x; LS[o + 1] = y; LS[o + 2] = z; LS[o + 3] = boy; LS[o + 4] = ex; LS[o + 5] = ey; LS[o + 6] = ez; LS[o + 7] = don; LS[o + 8] = F.ilk + k0; LS[o + 9] = F.ilk + Math.min(k0 + 1, n - 1); LS[o + 10] = kare - k0; LS[o + 11] = ortu; LS[o + 12] = r; LS[o + 13] = g; LS[o + 14] = b; LS[o + 15] = 0; LSz[sn] = f; LSo[sn] = sn; sn++; };
  const suCiz = () => { if (!hS) { sn = 0; return; } for (let i = 1; i < sn; i++) { const v = LSo[i], z = LSz[v]; let j = i - 1; while (j >= 0 && LSz[LSo[j]] < z) { LSo[j + 1] = LSo[j]; j--; } LSo[j + 1] = v; } const a = bS.array; let q = 0; for (let i = 0; i < sn; i++) { let o = LSo[i] * 16; for (let e = o + 16; o < e; o++) a[q++] = LS[o]; } gS.instanceCount = sn; hS.visible = hSa.visible = sn > 0; if (sn) bS.yolla(0, sn); P.say.su = sn; sn = 0; };

  /* ---------------- 4. şeritler: her kanal son noktalarını hatırlar ---------------- */
  // tur: 0 buhar (kanat ucu; güneşte beyaz), 1 ok izi (ince, soluk), 2 yanan (ok, top), 3 kara duman izi
  const KANAL = 48, NOKTA = 28, sP = new Float32Array(KANAL * NOKTA * 5), sN = new Uint8Array(KANAL), sB = new Uint8Array(KANAL), sT = new Uint8Array(KANAL), sS = new Float32Array(KANAL), sAd = new Array(KANAL).fill(null), OMUR = [.62, .55, .5, 1.4];
  const VSR = `in vec3 position; in vec4 a0, a1, a2, a3; out vec2 vUv; out vec4 vC; flat out float vTr;
/* a0 baş yeri, kalınlık | a1 son yeri, kalınlık | a2 baş ve son yaşı (0-1), tür, iz boyunca yer | a3 baş ve sonun doğduğu an (x 60), - */
void main(){ bool s = position.x > 0.; vec3 A = a0.xyz, B = a1.xyz, C = s ? B : A; float yas = s ? a2.y : a2.x, kl = s ? a1.w : a0.w; vec3 V = C - uGoz; float d = length(V); V /= max(d, .01); vec3 D = B - A; vec3 n = normalize(cross(D, V) + 1e-5); float p = d * uEkran.z, w = kl * (a2.z == 0. ? 1.1 + 7.5 * yas : a2.z == 3. ? .5 + 3. * yas : a2.z == 2. ? 1.05 - .4 * yas : 1. - .6 * yas); bool mer = a2.z == 1. || a2.z == 2.;
  if (mer) w = min(w, p * uEkran.y * (1.4 + (a2.z == 2. ? 9. : 5.) * kl) / 393.); /* mermi izi kameranın dibinden geçerken de ekranda birkaç pikselden kalın olmaz: resmi boydan boya kesen bir çubuğa dönüşmesin */ vec2 g = vec2(max(w, p * .6), min(1., w / (p * .6)));
  C += n * position.y * g.x; gl_Position = uGP * vec4(C, 1.); vUv = vec2(a2.w + (s ? length(D) : 0.), position.y); float a = (1. - yas); a *= a; float mu = max(dot(V, uGunYon), 0.), gg = araziGolge(C); vec3 s0 = sis(vec3(0.), C), T = max(sis(vec3(1.), C) - s0, 0.), c; vTr = a2.z; float o = 1.;
  if (a2.z == 0.) { c = uGunRenk * gg * (.12 + 1.1 * pow(mu, 5.)) + ortam(vec3(0., 1., 0.)) * .6; o = .20 * smoothstep(0., .14, yas) / (1. + 3. * yas) * smoothstep(9., 24., d); } else if (a2.z == 1.) { c = uGunRenk * gg * (.10 + .7 * pow(mu, 6.)) + ortam(vec3(0., 1., 0.)) * .5; o = .34; } else if (a2.z == 2.) { c = vec3(1.); o = .9; } else { c = ortam(vec3(0., 1., 0.)) * .12 + uGunRenk * gg * .03; o = .5; }
  if (mer) { o *= smoothstep(6., 16., d) * smoothstep(0., .05, yas); vUv.x = s ? a3.y : a3.x; } /* kameranın dibinde söner, merminin gövdesinden yumuşak başlar; deseni dünyada durur, mermiyle birlikte kaymaz */
  vC = vec4(c * T + (a2.z == 2. ? vec3(0.) : s0), o * a * g.y); }`;
  const FSR = `in vec2 vUv; in vec4 vC; flat in float vTr; out vec4 oRenk; void main(){ float y = 1. - vUv.y * vUv.y; y *= y; float n = vTr == 0. || vTr == 3. ? .18 + 2.6 * gurultu(vec2(vUv.x * .55, vUv.y * 1.6 + uZaman.x * .8)) * gurultu(vec2(vUv.x * .17 + 9., 1.)) : vTr == 1. ? .25 + 1.6 * smoothstep(.15, .85, gurultu(vec2(vUv.x * .31, 3.5))) * (.35 + 1.1 * gurultu(vec2(vUv.x * 1.3, vUv.y * 1.2))) : 1.6 * smoothstep(.16 - .34 * vC.a, .82 - .28 * vC.a, .6 * gurultu(vec2(vUv.x * .55, vUv.y * 1.3 + 3.)) + .5 * gurultu(vec2(vUv.x * 1.7, vUv.y * 2.4 + 9.)));
  float a = clamp(vC.a * y * n, 0., 1.); if (a < .003) discard; oRenk = vTr == 2. ? vec4(vec3(15., 6., 1.45) * pow(vec3(a), vec3(1.45, 1.82, 2.8)) * vC.rgb, a * .5) /* yanan iz: başta dolu, soğudukça dillere ayrılır, sarıdan kızıla döner */ : vec4(vC.rgb * a, a); }`;
  let mR = null, gR = null, bR = null, hR = null; const SEG = KANAL * (NOKTA - 1);
  const kanalBul = ad => { let bos = -1, eski = 1e9, e = 0; for (let i = 0; i < KANAL; i++) { if (sAd[i] === ad) return i; if (sN[i] === 0) { if (bos < 0) bos = i; } else if (sS[i] < eski) { eski = sS[i]; e = i; } } const k = bos >= 0 ? bos : e; sAd[k] = ad; sN[k] = 0; return k; };
  P.serit = (kanal, x, y, z, kalin, tur) => {
    if (!P.hazir) return; const k = kanalBul(kanal), t = U.uZaman.value.x, o0 = k * NOKTA * 5; tur = tur || 0; if (sN[k] && (t - sS[k] > .25 || sT[k] !== tur)) sN[k] = 0; sT[k] = tur; sS[k] = t;
    if (sN[k]) { const b = o0 + sB[k] * 5, dx = x - sP[b], dy = y - sP[b + 1], dz = z - sP[b + 2], l = dx * dx + dy * dy + dz * dz; if (l > 14400) sN[k] = 0; else { const a = o0 + (sB[k] + NOKTA - 1) % NOKTA * 5, ara = OMUR[tur] / (NOKTA - 3); if (sN[k] > 1 && t - sP[a + 3] < ara) { sP[b] = x; sP[b + 1] = y; sP[b + 2] = z; sP[b + 3] = t; sP[b + 4] = kalin; return; } } } // son nokta kaynağı izler, aralık dolunca yenisi açılır
    sB[k] = sN[k] ? (sB[k] + 1) % NOKTA : 0; const b = o0 + sB[k] * 5; sP[b] = x; sP[b + 1] = y; sP[b + 2] = z; sP[b + 3] = t; sP[b + 4] = kalin; if (sN[k] < NOKTA) sN[k]++; };
  const seritCiz = geri => { const a = bR.array, t = U.uZaman.value.x - geri; let n = 0; for (let k = 0; k < KANAL; k++) { if (sN[k] < 2) continue; const T0 = OMUR[sT[k]], o0 = k * NOKTA * 5; let c = 0, y = 0; for (let i = 0; i < sN[k] - 1; i++) { const p = o0 + (sB[k] + NOKTA - i) % NOKTA * 5, q = o0 + (sB[k] + NOKTA - i - 1) % NOKTA * 5, t0 = (t - sP[p + 3]) / T0, t1 = (t - sP[q + 3]) / T0; if (t0 >= 1) break; const o = n * 16; a[o] = sP[p]; a[o + 1] = sP[p + 1]; a[o + 2] = sP[p + 2]; a[o + 3] = sP[p + 4]; a[o + 4] = sP[q]; a[o + 5] = sP[q + 1]; a[o + 6] = sP[q + 2]; a[o + 7] = sP[q + 4]; a[o + 8] = t0 < 0 ? 0 : t0; a[o + 9] = t1 > 1 ? 1 : t1 < 0 ? 0 : t1; a[o + 10] = sT[k]; a[o + 11] = y; a[o + 12] = sP[p + 3] * 60; a[o + 13] = sP[q + 3] * 60; const dx = sP[p] - sP[q], dy = sP[p + 1] - sP[q + 1], dz = sP[p + 2] - sP[q + 2]; y += Math.sqrt(dx * dx + dy * dy + dz * dz); n++; c++; } if (!c) sN[k] = 0; } gR.instanceCount = n; hR.visible = n > 0; if (n) bR.yolla(0, n); };

  /* ---------------- 5. zerreler: kameranın çevresinde dönen kutuda polen, kül ---------------- */
  const VSZ = `in vec3 position; in vec4 a0; uniform vec4 uZer; uniform vec3 uZerR; out vec2 vUv; flat out vec3 vC;
void main(){ vec3 B = vec3(46., 26., 46.), q = a0.xyz * B + vec3(uRuzgar.x, 0., uRuzgar.y) * uZaman.x * 1.6; q += vec3(sin(uZaman.x * .7 + a0.w * 40.), sin(uZaman.x * .53 + a0.w * 70.) - uZer.y * uZaman.x, cos(uZaman.x * .61 + a0.w * 55.)) * .8; vec3 C = uGoz + mod(q - uGoz, B) - B * .5, V = C - uGoz; float d = length(V); V /= max(d, .01); float mu = max(dot(V, uGunYon), 0.), p = d * uEkran.z, b = max(uZer.x * (.5 + a0.w), p * .75), k = min(1., uZer.x * (.5 + a0.w) / (p * .75)); vec3 r = normalize(cross(V, vec3(0., 1., 0.)) + vec3(1e-4, 0., 0.)), u = cross(r, V);
  float gz = smoothstep(2., 7., d) * (1. - smoothstep(14., 23., d)), g = gz * max(uZer.z, min(uZer.w, 1.)); vC = (uGunRenk * araziGolge(C) * (.02 + 1.1 * pow(mu, 7.)) + ortam(vec3(0., 1., 0.)) * .12) * uZerR * (gz * uZer.z * k); vC += vec3(11., 3., .45) * uZer.w * step(.74, a0.w) * gz * k * (.6 + .4 * sin(uZaman.x * 9. + a0.w * 99.)); vUv = position.xy; gl_Position = g <= 0. ? vec4(2., 2., 2., 1.) : uGP * vec4(C + (r * position.x + u * position.y) * b, 1.); }`;
  const FSZ = `in vec2 vUv; flat in vec3 vC; out vec4 oRenk; void main(){ float k = max(1. - dot(vUv, vUv), 0.); oRenk = vec4(vC * k, k * .5 * min(1., dot(vC, vec3(1.)))); }`;
  let mZ = null, gZ = null, hZ = null; const uZer = V4(.014, .02, 1, 0), uZerR = new T.Vector3(1, .95, .8); let zerKor = 0;
  /* havadaki zerreler: tur 'polen' (altın göl), 'kul' (yanan kale, volkan: kor payı), 'kar', 'yok' */
  P.zerre = (tur, guc) => { const g = guc === undefined ? 1 : guc; zerKor = 0; if (tur === 'yok') { uZer.z = uZer.w = 0; return; } if (tur === 'kul') { zerKor = .7 * g; uZer.set(.022, .10, g, zerKor); uZerR.set(.6, .55, .5); } else if (tur === 'kar') { uZer.set(.03, .9, g * 2, 0); uZerR.set(1.6, 1.6, 1.7); } else { uZer.set(.014, .02, g, 0); uZerR.set(1, .95, .8); } };

  P.zerreKor = v => { uZer.w = zerKor + v; }; // yakında yangın varken uçuşan közler

  /* ---------------- 6. titreyen hava ---------------- */
  // tip 0: yükselen sıcak hava, 1: patlama dalgasının halkası (boy genişledikçe çağıran büyütür)
  const VSI = `in vec3 position; in vec4 a0, a1, a2; out vec2 vQ; flat out vec4 vI;
void main(){ vec3 V = a0.xyz - uGoz; float d = max(length(V), .01), b = a0.w; V /= d; vec3 r = normalize(cross(V, vec3(0., 1., 0.)) + vec3(1e-4, 0., 0.)), q = cross(r, V); vec2 e = vec2(dot(a1.xyz, r), dot(a1.xyz, q)), k = vec2(1., 0.); float el = length(e), sx = b; if (el > .02) { k = e / el; sx *= 1. + el; } vec3 X = r * k.x + q * k.y, Y = -r * k.y + q * k.x; vec3 P = a0.xyz + X * position.x * sx + Y * position.y * b; gl_Position = uGP * vec4(P, 1.); vQ = position.xy; vI = vec4(a2.x * smoothstep(9., 22., d), a2.y, b / (d * uEkran.z * uEkran.y), a2.z); }`;
  const FSI = `in vec2 vQ; flat in vec4 vI; uniform sampler2D tAnaR; out vec4 oRenk;
/* bu karenin katı görüntüsünü (duman ve alev eklenmeden önceki hali) yerinden oynatır; kenarda kayma sıfıra iner: kartın sınırı görünmez, parıltılar üst üste birikmez */
void main(){ float r = length(vQ), a; if (r >= 1. || vI.x < .01) discard; vec2 px = gl_FragCoord.xy, o;
  if (vI.y < .5) { a = 1. - r * r; a *= a * yumusak(4.); vec2 n = vQ * 3.4 + vI.w, t = vec2(0., uZaman.x * 2.6); o = vec2(gurultu(n * 1.9 - t * 1.5) + gurultu(n * 4.1 - t * 2.3) - 1., gurultu(n * 1.7 + 9. - t * 1.7) + gurultu(n * 3.7 + 5. - t * 2.6) - 1.) * vI.z * .055; }
  else { float w = (r - .84) / .11; a = exp(-w * w) * (1. - smoothstep(.96, 1., r)); o = -normalize(vQ + 1e-4) * vec2(uEkran.y / uEkran.x, 1.) * vI.z * .16; }
  a *= vI.x; o *= a; vec2 q2 = clamp(px + o * uEkran.xy, vec2(1.), uEkran.xy - 1.); if (sahneUzak(q2) < 1. / gl_FragCoord.w - 1.) discard; /* önden geçen kanadın görüntüsü titremeye karışmasın */
  vec3 c = min(texture(tAnaR, q2 / uEkran.xy).rgb, vec3(12.)); float m = smoothstep(.0, .22, a) * .8; oRenk = vec4(c * m, m); }`;
  const ISI = 16; let mI = null, gI = null, bI = null, hI = null, inn = 0; const tAnaR = u(null); const LI = new Float32Array(ISI * 12);
  P.isi = (x, y, z, boy, ex, ey, ez, guc, tip) => { if (inn >= Math.min(ISI, ayar().isi) || !(guc > .02)) return; const f = gorur(x, y, z, boy * 1.3); if (f < 0 || f > 320) return; const o = inn * 12; LI[o] = x; LI[o + 1] = y; LI[o + 2] = z; LI[o + 3] = boy; LI[o + 4] = ex; LI[o + 5] = ey; LI[o + 6] = ez; LI[o + 7] = 0; LI[o + 8] = guc; LI[o + 9] = tip || 0; LI[o + 10] = (x + z) % 7; LI[o + 11] = 0; inn++; };
  const isiCiz = () => { bI.array.set(LI); gI.instanceCount = inn; hI.visible = inn > 0; if (inn) bI.yolla(0, inn); inn = 0; };

  /* ---------------- 7. nefes hacmi ---------------- */
  // Ejderhanın alevi kart değil gerçek hacimdir: gazın yolu (omurga) boyunca kıvrılan bir koninin içinde ışın yürütülür. Kabarmalar gazla birlikte akan üç boyutlu gürültüden gelir: ağızda uzun kızgın teller, ileride yuvarlanan topaklar, uçta kopan diller ve kara duman.
  // Omurga (P.hortum.a): HK nokta, yedişer sayı: x y z, yarıçap, yaş (sn), güç 0-1, akış yeri (gazla akan metre). n = 0: yok. Ekranda yalnız koniyi saran dörtgen boyanır.
  const HK = 12, H0 = Array.from({ length: HK }, () => new T.Vector4()), H1 = Array.from({ length: HK }, () => new T.Vector4()), H2 = Array.from({ length: HK }, () => new T.Vector3(1, 0, 0)), HTd = new Float32Array(HK * 12), HT = new T.DataTexture(HTd, HK, 3, T.RGBAFormat, T.FloatType), uHa = V4(22, .36, 1, 0), HO = P.hortum = { a: new Float32Array(HK * 7), n: 0, K: HK, sis: 1 }; let tG = null, mH = null, mHa = null, hH = null, hHa = null;
  // döşenen 3 boyutlu gürültü, 64^3: R G B bağımsız düzgün gürültü (kıvırma ve ısı), A yuvarlak kabarmalar (hücre gürültüsü)
  // ağır hesap (~0,2 sn) dilimlere bölünür: yükleme çizgisi donmasın
  const hacimGurultu = async () => { let t0 = performance.now(); const ara = async () => { if (performance.now() - t0 > 14) { await new Promise(r => setTimeout(r, 0)); t0 = performance.now(); } }, n = 64, d = new Uint8Array(n * n * n * 4), r = M.RNG(41), s3 = t => t * t * (3 - 2 * t), F = new Float32Array(n * n * n), yaz3 = (k, en, orta) => { for (let i = 0; i < F.length; i++) d[i * 4 + k] = Math.max(0, Math.min(255, (F[i] - orta) * en * 255 + 127.5)); };
    const kat = (f, g, kiv) => { const t = new Float32Array(f * f * f); for (let i = 0; i < t.length; i++) t[i] = r(); const ix = new Int32Array(n), ix1 = new Int32Array(n), w = new Float32Array(n); for (let i = 0; i < n; i++) { const x = i / n * f, a = Math.floor(x); ix[i] = a; ix1[i] = (a + 1) % f; w[i] = s3(x - a); } let o = 0; for (let z = 0; z < n; z++) { const z0 = ix[z] * f * f, z1 = ix1[z] * f * f, wz = w[z]; for (let y = 0; y < n; y++) { const y0 = ix[y] * f, y1 = ix1[y] * f, wy = w[y]; for (let x = 0; x < n; x++) { const a = ix[x], b = ix1[x], wx = w[x], q0 = t[z0 + y0 + a] + (t[z0 + y0 + b] - t[z0 + y0 + a]) * wx, q1 = t[z0 + y1 + a] + (t[z0 + y1 + b] - t[z0 + y1 + a]) * wx, q2 = t[z1 + y0 + a] + (t[z1 + y0 + b] - t[z1 + y0 + a]) * wx, q3 = t[z1 + y1 + a] + (t[z1 + y1 + b] - t[z1 + y1 + a]) * wx, u0 = q0 + (q1 - q0) * wy, u1 = q2 + (q3 - q2) * wy, v = u0 + (u1 - u0) * wz; F[o++] += g * (kiv ? Math.abs(v * 2 - 1) : v); } } } };
    for (let k = 0; k < 3; k++) { F.fill(0); for (const [f, g] of [[4, .5], [8, .28], [16, .15], [32, .07]]) { kat(f, g); await ara(); } yaz3(k, 1.75, .5); }
    // hücreler: her küpte bir merkez; en yakın merkeze uzaklık ters çevrilir, iki boy üst üste
    F.fill(0); for (const [f, g] of [[5, .62], [11, .38]]) { const c = new Float32Array(f * f * f * 3); for (let i = 0; i < c.length; i++) c[i] = r(); let o = 0; for (let z = 0; z < n; z++, await ara()) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const X = x / n * f, Y = y / n * f, Z = z / n * f, a = X | 0, b = Y | 0, e = Z | 0; let en = 9; for (let k = -1; k < 2; k++) for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const q = (((e + k + f) % f * f + (b + j + f) % f) * f + (a + i + f) % f) * 3, u1 = a + i + c[q] - X, v1 = b + j + c[q + 1] - Y, w1 = e + k + c[q + 2] - Z, l = u1 * u1 + v1 * v1 + w1 * w1; if (l < en) en = l; } F[o++] += g * (1 - Math.min(1, Math.sqrt(en))); } yaz3(3, 1.7, .5);
    }
    tG = new T.Data3DTexture(d, n, n, n); tG.format = T.RGBAFormat; tG.type = T.UnsignedByteType; tG.wrapS = tG.wrapT = tG.wrapR = T.RepeatWrapping; tG.minFilter = T.LinearMipmapLinearFilter; tG.magFilter = T.LinearFilter; tG.generateMipmaps = true; tG.unpackAlignment = 4; tG.needsUpdate = true; KK.C.r.initTexture(tG); tG.source.data = { data: null, width: n, height: n, depth: n }; };
  // uHa: adım sayısı, adım boyu (yarıçapa göre), ısı, akış kıvrık mı
  // Omurga küçük bir dokudan okunur: Safari'de döngü içinde değişken sırayla dizi (uniform) okumak sayfayı kilitleyebiliyor (WebKit 234926)
  HT.minFilter = HT.magFilter = T.NearestFilter; HT.generateMipmaps = false;
  const HORT = `uniform highp sampler2D uHT; uniform vec4 uHa; uniform mat4 uTers; vec4 om0(int i){ return texelFetch(uHT, ivec2(i, 0), 0); } vec4 om1(int i){ return texelFetch(uHT, ivec2(i, 1), 0); } vec3 om2(int i){ return texelFetch(uHT, ivec2(i, 2), 0).xyz; }`;
  const VSH = `in vec3 position; out vec3 vD; flat out vec3 vT0, vT1, vS0, vS1; ${HORT}
void main(){ vec2 ol = vec2(length(vec3(uGP[0][0], uGP[1][0], uGP[2][0])), length(vec3(uGP[0][1], uGP[1][1], uGP[2][1]))), or = vec2(ol.y / ol.x, 1.), a = vec2(0.), b = vec2(0.); bool tam = false; float dz = 1.;
  vec3 p0 = om0(0).xyz, p1 = om0(${HK - 1}).xyz; vec4 s0 = uGP * vec4(p0, 1.), s1 = uGP * vec4(p1, 1.); if (s0.w < 2. || s1.w < 2.) tam = true; vec2 e0 = s0.xy / max(s0.w, .5) * or, e1 = s1.xy / max(s1.w, .5) * or, u = e1 - e0; float ul = length(u); u = ul > .01 ? u / ul : vec2(1., 0.); vec2 v = vec2(-u.y, u.x), mn = vec2(9e3), mx = vec2(-9e3);
  for (int i = 0; i < ${HK}; i++) { vec4 q = om0(i), s = uGP * vec4(q.xyz, 1.); float R = q.w * 1.5 + .3; if (s.w < R * 1.15 + .6) { tam = true; break; } vec2 c = s.xy / s.w * or; float r = R * ol.y / sqrt(max(s.w * s.w - R * R, .01)); vec2 p = vec2(dot(c, u), dot(c, v)); mn = min(mn, p - r); mx = max(mx, p + r); dz = min(dz, s.z / s.w); }
  vec2 k = position.xy * .5 + .5, n = tam ? position.xy : (u * mix(mn.x, mx.x, k.x) + v * mix(mn.y, mx.y, k.y)) / or;
#ifdef YANSIMA
  gl_Position = vec4(n, tam ? -.5 : dz, 1.);
#else
  gl_Position = vec4(n, -.9999, 1.);
#endif
  vec4 f = uTers * vec4(n, 1., 1.); vD = f.xyz / f.w; vS0 = sis(vec3(0.), p0); vT0 = max(sis(vec3(1.), p0) - vS0, 0.); vS1 = sis(vec3(0.), p1); vT1 = max(sis(vec3(1.), p1) - vS1, 0.); }`;
  const FSH = `in vec3 vD; flat in vec3 vT0, vT1, vS0, vS1; ${HORT} uniform highp sampler3D tG; uniform vec3 uAlev; out vec4 oRenk; ${ALEV}
void main(){
  vec4 son = om0(${HK - 1}); vec3 d = normalize(vD), A = om0(0).xyz, X = son.xyz - A; float Lc = max(length(X), .5), Rb = 0.; X /= Lc; for (int i = 0; i < ${HK}; i++) { vec4 hi = om0(i); vec3 q = hi.xyz - A; Rb = max(Rb, length(q - X * dot(q, X)) + hi.w * 1.45); }
  /* saran silindir ve uç kapaklar */
  vec3 o = uGoz - A; float od = dot(o, X), dd = dot(d, X), pay = son.w * 1.4; vec3 oo = o - X * od, dp = d - X * dd; float a = max(dot(dp, dp), 1e-6), b = dot(oo, dp), h2 = b * b - a * (dot(oo, oo) - Rb * Rb); if (h2 < 0.) discard; h2 = sqrt(h2); float t = (-b - h2) / a, t1 = (-b + h2) / a, ds = abs(dd) < 1e-4 ? 1e-4 : dd, k0 = (-pay - od) / ds, k1 = (Lc + pay - od) / ds; t = max(max(t, min(k0, k1)), .4); t1 = min(t1, max(k0, k1));
#ifndef YANSIMA
  vec3 il = -vec3(uG[0][2], uG[1][2], uG[2][2]); t1 = min(t1, sahneUzak(gl_FragCoord.xy) / max(dot(d, il), .05));
#endif
  if (t1 <= t) discard;
  /* pk: bir metre uzaktaki pikselin gürültü dokusunda kaç benek ettiği; uzakta kaba mip okunur, uç kırpışmaz */
#ifdef YANSIMA
  float pk = uEkran.z * 64.;
#else
  float pk = uEkran.z * uDerinA.x * 64.;
#endif
  vec3 c = vec3(0.); float g = 1., xo = 0., ag = 0.; int n = int(uHa.x);
  for (int i = 0; i < 48; i++) { if (i >= n || t >= t1 || g < .02) break;
    vec3 P = uGoz + d * t; float x = dot(P - A, X), u, ac = 1e9; int k = 0;
    /* omurganın en yakın parçası: düz akışta yer eksenden bulunur; ejderha başını çevirirken akış kıvrılır, o zaman bütün parçalara bakılır */
    if (uHa.w > .5) { float en = 1e9; u = 0.; vec4 a = om0(0); for (int j = 0; j < ${HK - 1}; j++) { vec4 b4 = om0(j + 1); vec3 s = b4.xyz - a.xyz; float q = clamp(dot(P - a.xyz, s) / max(dot(s, s), 1e-4), 0., 1.), R = mix(a.w, b4.w, q), w = length(P - a.xyz - s * q); ac = min(ac, w - R * 1.45); if (w < en * R) { en = w / R; k = j; u = q; } a = b4; } }
    else { float f = clamp(x / Lc, 0., 1.) * ${HK - 1}.; k = min(int(f), ${HK - 2}); u = f - float(k); }
    vec4 ka = om0(k), kb4 = om0(k + 1), q0 = mix(ka, kb4, u); vec3 e = P - q0.xyz, tg = normalize(kb4.xyz - ka.xyz + X * .01); if (uHa.w < .5 && x > 0. && x < Lc) e -= tg * dot(e, tg);
    float r = max(q0.w, .05), m = length(e) / r, dis = min((m - 1.45) * r, ac); if (dis > r * .12) { t += max(dis * .92, r * .3); continue; }
    float h = min(r * uHa.y, .22 + t * .03); vec4 q1 = mix(om1(k), om1(k + 1), u);
    vec3 U = normalize(mix(om2(k), om2(k + 1), u)), W = cross(tg, U);
    /* gürültü gazla birlikte akar: enine yer yarıçapa bölünür (kabarmalar koniyle büyür), boyuna yer gazın doğduğu andır */
    vec2 l = vec2(dot(e, U), dot(e, W)) / r; float ya = q1.x, dn = ya * 2.4 + q1.z * .012, cs = cos(dn), sn = sin(dn); l = vec2(l.x * cs - l.y * sn, l.x * sn + l.y * cs);
    float lo = log2(max(t * pk / r, 1e-4)); vec4 n1 = textureLod(tG, vec3(l * .30, q1.z * .021), max(lo - 1.7, 0.)); vec3 w2 = vec3(l * .62 + (n1.rg - .5) * .42, q1.z * .058 + (n1.b - .5) * .34 + ya * .35); vec4 n2 = textureLod(tG, w2, max(lo - .7, 0.));
#ifdef YANSIMA
    float no = n1.a * .5 + n2.a * .5;
#else
    vec4 n3 = textureLod(tG, vec3(l * 1.35 + (n2.rg - .5) * .5, q1.z * .15 + (n2.b - .5) * .4 + ya * .8), max(lo + .45, 0.)); float no = n1.a * .40 + n2.a * .36 + n3.a * .24;
#endif
    no = .5 + (no - .5) * (1. + .30 * clamp(lo, 0., 3.)); /* kaba mip'in düzleştirdiği kıvrımları geri ver */
    float yu = smoothstep(.04, .60, ya), kb = mix(1.10, 1.75, yu), ed = 1.02 - m * mix(1.05, .95, yu) + (no - .56) * kb - (1. - q1.y) * 1.05, y = smoothstep(0., mix(.30, .24, yu), ed); if (y > .004) {
      /* ısı: dışı koyu kızıl, içi turuncu, ağza yakın öz ak. Gürültü kıvrımların arasını karartır */
      float is = (.13 + .62 * smoothstep(.02, 1.15, ed)) * mix(1.12, .60, smoothstep(.10, .74, ya)) * (.20 + 1.50 * no) + (n2.g - .5) * mix(.26, .50, yu); is = max(is, .02) + .95 * exp(-m * m * 13.) * exp(-ya * 5.2) + .26 * exp(-ya * 18.);
      float du = (1. - smoothstep(.08, .30, is)) * smoothstep(.24, .62, ya), al = 1. - exp(-y * mix(3.4, 2.6, yu) * h / r); vec3 re = mix(alevRenk(is * uHa.z), vec3(.030, .025, .022) + vec3(.50, .10, .012) * max(1. - m * .6, 0.) * is, du); c += re * (al * g); xo += x * al * g; ag += al * g; g *= 1. - al; }
    t += h; }
  if (ag < .004) discard; float s = clamp(xo / ag / Lc, 0., 1.); float a1 = 1. - g; oRenk = vec4(min(c * mix(vT0, vT1, s) + mix(vS0, vS1, s) * a1, vec3(64.)), a1 * .96); }`;
  const hortumKur = () => { const C = KK.C; HT.needsUpdate = true; C.r.initTexture(HT); /* ekran kartında şimdi yer açılsın: ilk alevde doku kurulmasın */ const un = { uHT: u(HT), uHa: u(uHa), tG: u(tG), uAlev: u(uAlev) }, ay = Object.assign({}, C.hacimAyar, { side: T.DoubleSide }), ay2 = Object.assign({}, ay, { depthTest: false }), vs = isikVS() + VSH, g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(DORT, 3)); g.setIndex(DORTI); mH = C.malzeme({ vs, fs: KK.GL.derin + FSH, isik: false, u: un, ayar: ay2 }); mHa = C.malzeme({ vs, fs: FSH, isik: false, tanim: '#define YANSIMA', u: un, ayar: ay }); hH = mesh(g, mH, 'hacim', 45); hHa = mesh(g, mHa, 'yansima', 72); };
  // omurga boyunca burulmadan taşınan enine eksen (gürültü akışla birlikte döner) ve akışın kıvrıklığı
  const vt = new T.Vector3(), ve = new T.Vector3(), catiYaz = () => { ve.set(H0[HK - 1].x - H0[0].x, H0[HK - 1].y - H0[0].y, H0[HK - 1].z - H0[0].z).normalize(); let en = 1; for (let i = 0; i < HK; i++) { const a = H0[i < HK - 1 ? i : i - 1], b = H0[i < HK - 1 ? i + 1 : i], q = H2[i]; vt.set(b.x - a.x, b.y - a.y, b.z - a.z); const l = vt.length(); if (l > 1e-3) vt.multiplyScalar(1 / l); else vt.copy(ve); if (l > .2) en = Math.min(en, vt.dot(ve)); if (i) q.copy(H2[i - 1]); else q.set(-vt.z, 0, vt.x); q.addScaledVector(vt, -q.dot(vt)); const m = q.length(); if (m > .02) q.multiplyScalar(1 / m); else if (Math.abs(vt.y) > .7) q.set(1, 0, 0); else q.set(-vt.z, 0, vt.x).normalize(); } uHa.w = en < .82 ? 1 : 0; };
  const hortumCiz = () => { const v = HO.n > 0; hH.visible = v; const A = ayar(); hHa.visible = v && A.yans > 0; if (!v) return; const a = HO.a; for (let i = 0, o = 0; i < HK; i++, o += 7) { H0[i].set(a[o], a[o + 1], a[o + 2], a[o + 3]); H1[i].set(a[o + 4], a[o + 5], a[o + 6], 0); } uHa.x = A.adim; uHa.y = A.adimB; uHa.z = HO.isi || .90; catiYaz();
    for (let i = 0, o = 0; i < HK; i++, o += 4) { const p = H0[i], q = H1[i], r = H2[i]; HTd[o] = p.x; HTd[o + 1] = p.y; HTd[o + 2] = p.z; HTd[o + 3] = p.w; HTd[o + HK * 4] = q.x; HTd[o + HK * 4 + 1] = q.y; HTd[o + HK * 4 + 2] = q.z; HTd[o + HK * 8] = r.x; HTd[o + HK * 8 + 1] = r.y; HTd[o + HK * 8 + 2] = r.z; } HT.needsUpdate = true;
    // kapladığı yer (yarı boy ekran sayısı): bir kart katmanından pahalıdır, iki sayılır
    let al = 0, ex = 0, ey = 0, er = 0; for (let i = 0; i < HK; i++) { const q = H0[i], x = q.x - gz.x, y = q.y - gz.y, z = q.z - gz.z, f = x * gz.fx + y * gz.fy + z * gz.fz; if (f < 1) { al += .05; er = 0; continue; } const k = gz.px / f, u1 = (x * gz.rx + y * gz.ry + z * gz.rz) * k, v1 = (x * gz.ux + y * gz.uy + z * gz.uz) * k, r = q.w * k; if (er > 0) al += Math.sqrt((u1 - ex) ** 2 + (v1 - ey) ** 2) * (r + er) + r * r * .8; ex = u1; ey = v1; er = r; } P.say.alan += Math.min(2 * al / (KK.C.pw * KK.C.ph * .25), 4);
    // alev boyunca bakılıyorsa (oyuncunun kamerası) hortum kartların önünde, karşıdan bakılıyorsa uçtaki duman hortumun önünde kalır
    const o = (HK - 1) * 7, dx = a[o] - a[0], dy = a[o + 1] - a[1], dz = a[o + 2] - a[2]; hH.renderOrder = dx * gz.fx + dy * gz.fy + dz * gz.fz > 0 ? 45 : 38; };

  /* ---------------- kurulum ve kare ---------------- */
  const KAR = { transparent: true, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, depthWrite: false, depthTest: true, side: T.DoubleSide }; // ana sahnede alfa: 1 + örtü = 'geçmiş karelere güvenme'
  const kur = () => {
    const C = KK.C, un = { tB: u(tB), tA: u(tA), tH: u(tH), tN: u(tN), uYn: u(uYn), uAlev: u(uAlev), uIsikN: u(isikN), uAk: u(V4(P.film.patlama.n, P.film.nefes_yan.ilk, P.film.yeralevi.ilk, 0)) }, hac = Object.assign({}, C.hacimAyar, { side: T.DoubleSide }), vsy = isikVS() + VSY;
    mY = C.malzeme({ vs: vsy, fs: KK.GL.derin + FSY, isik: false, tanim: '#define INCE', u: un, ayar: hac }); mYa = C.malzeme({ vs: vsy, fs: FSY, isik: false, tanim: '#define YANSIMA', u: un, ayar: hac });
    gY = geo(SEKIZ, SEKIZI); bY = tampon(YUM, 5); bagla(gY, bY, 5, 'a'); hY = mesh(gY, mY, 'hacim', 40); hYa = mesh(gY, mYa, 'yansima', 70);
    mI = C.malzeme({ vs: VSI, fs: KK.GL.derin + FSI, isik: false, u: { tAnaR }, ayar: hac }); gI = geo(SEKIZ, SEKIZI); bI = tampon(ISI, 3); bagla(gI, bI, 3, 'a'); hI = mesh(gI, mI, 'hacim', 30); hI.onBeforeRender = () => { tAnaR.value = KK.C.ana.texture; };
    mK = C.malzeme({ vs: isikVS() + VSK, fs: KK.GL.derin + FSK, isik: false, u: { uT }, ayar: KAR }); gK = geo(DORT, DORTI); bK = tampon(KES, 4); bagla(gK, bK, 4, 'b'); hK = mesh(gK, mK, 'ana', 80);
    if (tS) { mS = C.malzeme({ vs: isikVS() + VSS, fs: FSS, isik: false, u: { tS: u(tS) }, ayar: KAR }); gS = geo(SEKIZ, SEKIZI); bS = tampon(SU, 4); bagla(gS, bS, 4, 'a'); hS = mesh(gS, mS, 'ana', 70); hSa = mesh(gS, mS, 'yansima', 71); }
    mR = C.malzeme({ vs: isikVS() + VSR, fs: FSR, isik: false, ayar: KAR }); gR = geo(DORT, DORTI); bR = tampon(SEG, 4); bagla(gR, bR, 4, 'a'); hR = mesh(gR, mR, 'ana', 79);
    mZ = C.malzeme({ vs: isikVS() + VSZ, fs: FSZ, isik: false, u: { uZer: u(uZer), uZerR: u(uZerR) }, ayar: KAR }); gZ = geo(DORT, DORTI); { const n = P.AYAR[2].zerre, d = new Float32Array(n * 4), r = M.RNG(9); for (let i = 0; i < d.length; i++) d[i] = r(); gZ.setAttribute('a0', new T.InstancedBufferAttribute(d, 4)); } hZ = mesh(gZ, mZ, 'ana', 81); };
  P.zaman = w => { kesT += w; };
  // liste: js/18-efekt.js'nin o karedeki sürekli kartlarını ekleyen işlevi
  P.ciz = (a, liste) => { if (!P.hazir) return; uYn.w = KK.Kamera && KK.Kamera.kip !== 'takip' ? 1 : 0; const geri = (1 - a) * U.uZaman.value.w; kamAl(); ln = 0; yumListe(geri); if (liste) liste(geri); yumCiz(); hortumCiz(); isiCiz(); kesCiz(geri); suCiz(); seritCiz(geri); hZ.visible = uZer.z > 0 || uZer.w > .01; gZ.instanceCount = ayar().zerre; };
  P.guncelle = () => { }; // eski ad, çağıran kalmasın diye duruyor
})(window.KK);
