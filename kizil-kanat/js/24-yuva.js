/* Yuva: gölün üstündeki çıkıntıda çalıdan, kökten, sürüntü dallarından örülmüş halka; içi yosun ve kuru ot, beş çukur; kemikler, erimiş kılıçlar, yanık kalkan; açılış filminin izleri (FILM.md 2).
   Model ve doku: atolye/yuva/ (veri/yuva.kkv, yuva_renk.png, yuva_ek.png: altı katman 512 x 512 alt alta). Yakında ~13 bin üçgen, uzakta 2,4 bin; ana sahnede üç, gölgede iki çizim
     await KK.Yuva.yukle()                       dosyaları indirir, ağları kurar (js/91-oyun.js 'gol' haritasıyla birlikte çağırır)
     .doku { uRenkD, uEkD }                      yuvanın dokuları (film küçük parçalar için kullanır)
     .kur({ x, y, z, yon, hal })                 x y z yon: çıkıntının yeri (haritadaki 'yuva': ejderhanın durduğu nokta); yuva onun solunda, az önünde durur (kayma yuva.kkv'de). Verilmezse haritadan
         hal: 'acilis' (askerlerin izleri, kırık kabuk) | 'yumurtali' (beş yumurta) | n (kurtarılan yavru: o kadar çukurda açılmış kabuk) | 'sade' (boş) | 'bos' (kayda göre: hiç oynanmadıysa yumurtalı, sonra soyulmuş)
     .halAyar(hal)   .hal   .temizle()   .gor(açık)
     .yumurta(i, out) i'inci çukurun dünyadaki yeri {x,y,z} (0 Kor'un)     .yerel(x, y, z, out) yuva ekseninden dünyaya (ileri -Z)     .yer {x,y,z,yon}
     .esinti(x, y, z, güç 0-1) o noktadan esen kanat rüzgârı: otlar yatar, söner       .kor(x, y, z, k) dünyadaki noktada dal kömürleşir ve korlaşır (0 söndür)
   Kendi sistemi: uzaklığa göre ayrıntı, rüzgâr ve kor; çıkıntıda tüneyen ejderhaya düz yerde durduğunu söyler (e.d.duz: kuyruk yere serilir) */
(function (KK) {
  'use strict';
  const T = THREE, M = KK.M, u = v => ({ value: v }), { sin, cos, max, min, sqrt, abs } = Math;
  // [D, O, Y]: l0 yakın düzeyin eriştiği uzaklık, uzak: çizildiği en büyük uzaklık (m, 45 derecelik mercekte); golge: yakın gölgeye otlar ve dal yelpazeleri de girsin mi
  const Y = KK.Yuva = { hazir: false, kurulu: false, hal: null, yer: { x: 0, y: 0, z: 0, yon: 0 }, cukur: [], AYAR: [{ l0: 30, uzak: 260, golge: 0 }, { l0: 60, uzak: 420, golge: 1 }, { l0: 90, uzak: 600, golge: 1 }] };
  const KAT = 6, KB = 512, YUM = [0, 1, 3, 2, 4]; // YUM: çukurdaki yumurtanın renk takımı (gol, liman, karli, firtina, kul)
  /* ---------------- gölgelendirici ---------------- */
  // köşe: position xyz yer (kutuya bölünmüş), w rüzgâr payı; nor xyz yön, w doku katmanı (0 kabuk 1 örgü 2 dolgu 3 kart 4 eşya 5 yer); renk rgb dokunun çarpanı, a göğe açıklık
  const VS = `in vec4 position, nor, renk; in vec2 uv; uniform mat4 uYer; uniform vec4 uEsin; out vec3 vP, vN; out vec2 vU; out vec4 vC; flat out float vK;
void main(){ float s = position.w, t = uZaman.x; vK = floor(nor.w * 127. + .5); vU = uv * (32767. / 4096.); vC = vec4(renk.rgb * 2., renk.a); vec3 P = (uYer * vec4(position.xyz * KUTU, 1.)).xyz;
#ifdef KART
  if (s > .001) { vec2 rz = normalize(uRuzgar.xy + 1e-4); if (vK > 3.5) { /* flama: direkten uca doğru büyüyen dalga */ float a = max(s - .5, 0.) * 2., f = a * 6.5 - t * 7.3; vec3 y = normalize(mat3(uYer) * vec3(-.47, 0., .88)); P += y * (a * (.10 * sin(f) + .05 * sin(f * 1.9 + 1.3) + .025 * sin(f * 3.7))) + vec3(rz.x, 0., rz.y) * a * a * .08; P.y += a * (.030 * sin(f * 1.3 + .6) - .10 * a * (.8 + .4 * sin(t * .9))); }
    else { float f = dot(P.xz, vec2(3.1, 2.3)), d = .55 + .45 * sin(t * .7 + P.x * .35 + P.z * .22); vec2 b = rz * (.030 + .030 * d + .016 * sin(t * 3.3 + f) + .008 * sin(t * 7.9 + f * 2.7)), e = P.xz - uEsin.xz; float L = length(e) + .3, g = uEsin.w * smoothstep(18., 2., L); b += e / L * g * (.17 + .07 * sin(t * 31. + f * 5.)); P.xz += b * s; P.y -= dot(b, b) * s * 1.6; } }
#endif
  vP = P; vN = mat3(uYer) * nor.xyz; gl_Position = uGP * vec4(P, 1.); }`;
  const FS = `in vec3 vP, vN; in vec2 vU; in vec4 vC; flat in float vK; uniform sampler2DArray uRenkD, uEkD; uniform vec4 uKorY;
void main(){ vec3 ko = vec3(vU, vK), e = texture(uEkD, ko).rgb; float ort = 1.;
#ifdef KART
  if (e.b < .30 + .34 * pikselGur()) discard;
#endif
#ifdef YERDE
  ort = e.b; if (ort < .01) discard;
#endif
  vec3 al = texture(uRenkD, ko).rgb * vC.rgb, q0 = dFdx(vP), q1 = dFdy(vP), N = normalize(vN);
#ifdef KART
  if (vK > 3.5) { vec3 g = cross(q0, q1); g *= sign(dot(g, uGoz - vP)); if (dot(N, g) < 0.) N = -N; } /* ince levhalar iki yüzlü; otların yönü yukarıdır, dönmez */
#endif
  vec2 s0 = dFdx(vU), s1 = dFdy(vU), nm = e.rg * 2. - 1.; vec3 S = q0 * s1.y - q1 * s0.y, Q = q1 * s0.x - q0 * s1.x; float iv = sign(s0.x * s1.y - s1.x * s0.y) * inversesqrt(max(max(dot(S, S), dot(Q, Q)), 1e-16)); vec3 n = normalize(S * iv * nm.x + Q * iv * nm.y + N * sqrt(max(.05, 1. - dot(nm, nm))));
  float ao = vC.a * (vK < 2.5 ? .25 + .75 * e.b : 1.), pz = vK < .5 ? .80 : .92, metal = 0., gec = 0.; vec3 gr = al;
  if (vK > 1.5 && vK < 2.5) { float ye = smoothstep(.0, .035, al.g - al.r * .92); gec = .28 + .45 * ye; gr = al * vec3(1.15, 1.2, .55); } /* yosun ve kuru ot: güneşe karşı içinden aydınlanır */
#ifdef KART
  if (vK < 3.5) { gec = .85; gr = al * vec3(1.25, 1.1, .75); pz = .8; }
#endif
  if (vK > 3.5 && vK < 4.5) { vec2 h = vU * 512.; if (h.x > 160. && h.x < 208. && h.y < 320. || h.x < 96. && h.y > 240. && h.y < 336.) { metal = .72; pz = .46; } /* namlu, kanca */ else if (h.x > 336. && h.y < 176.) { pz = .5; metal = .1; } /* pullu kabuk */ else if (h.x > 336. && h.y < 304.) { pz = .42; gec = .55; gr = al * vec3(1.2, .72, .45); } /* kabuğun içi: ince, ışığı geçirir */ else if (h.x > 208. && h.x < 336. && h.y < 192.) { gec = .42; gr = al * vec3(1.1, 1., .8); } else pz = .72; }
  float km = texture(uYanik, haritaUv(vP.xz)).r; vec3 kor = vec3(0.); if (uKorY.w > .001) { float k = uKorY.w * smoothstep(.55, .18, distance(vP, uKorY.xyz) + .16 * (gurultu(vP.xz * 9. + vP.y * 7.) - .5)), c = gurultu(vec2(vP.x + vP.y, vP.z - vP.y) * 26. + vec2(0., -uZaman.x * .5)); km = max(km, k); kor = vec3(7., 1.5, .16) * k * k * smoothstep(.42, .8, c) * (.7 + .3 * sin(uZaman.x * 5. + vP.x * 40.)); }
  al = mix(al, vec3(.018, .015, .013) * (.6 + al * 4.), km * .92); gec *= 1. - km;
  Yuzey y = yuzey(vP, n, al, clamp(pz + .1 * (1. - e.b), .1, 1.)); y.metal = metal; y.ao = ao; y.gecir = gec * (.35 + .65 * vC.a); y.gecRenk = gr; vec3 c = sis(isikla(y, gunes(vP, N)) + kor, vP);
#ifdef YERDE
  oRenk = vec4(min(c, vec3(64.)) * ort, ort);
#else
  oRenk = cik(c);
#endif
}`;
  const GFS = `in vec2 vU; flat in float vK; uniform sampler2DArray uEkD; void main(){
#ifdef KART
  if (texture(uEkD, vec3(vU, vK)).b < .45) discard;
#endif
}`;
  /* ---------------- yükleme ---------------- */
  // alt alta katmanlı resim -> doku dizisi. Yayında veri resmi gri düzlemler halinde gelir (KK.Y0.resim, 05-yukle.js): kanallar burada birleşir; düzlemler teker teker okunur, bellek şişmez
  const dizi = async (ad, srgb) => {
    const D = KK.Y0 && KK.Y0.resim ? KK.Y0.resim[ad] : null, b = await KK.Y.resim(ad), h = KB * KAT, c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(KB, h) : Object.assign(document.createElement('canvas'), { width: KB, height: h }), x = c.getContext('2d', { willReadFrequently: true, alpha: false }), N = KB * h; let d;
    if (D) { d = new Uint8Array(N * 4).fill(255); for (let k = 0; k < D.d; k++) { x.drawImage(b, 0, -k * h); const p = x.getImageData(0, 0, KB, h).data; for (let i = 0; i < N; i++) d[i * 4 + k] = p[i * 4]; } } else { x.drawImage(b, 0, 0); d = new Uint8Array(x.getImageData(0, 0, KB, h).data.buffer); } if (b.close) b.close(); c.width = c.height = 1;
    const t = new T.DataArrayTexture(d, KB, KB, KAT); t.format = T.RGBAFormat; t.type = T.UnsignedByteType; t.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; KK.C.r.initTexture(t); t.image.data = null; return t; };
  let soz = null, G = null, B = null; const A = {}, uYer = u(new T.Matrix4()), uEsin = u(new T.Vector4(0, 0, 0, 0)), uKorY = u(new T.Vector4(0, 0, 0, 0)), ek = [];
  Y.yukle = () => soz || (soz = (async () => {
    const [k, r, e] = await Promise.all([KK.Y.kkv('yuva'), dizi('yuva_renk', true), dizi('yuva_ek', false)]); G = k.bilgi; B = G.grup; const tn = '#define KUTU ' + G.kutu.toFixed(1), C = KK.C, un = { uYer, uEsin, uKorY, uRenkD: u(r), uEkD: u(e) }, at = { position: new T.BufferAttribute(k.p, 4, true), nor: new T.BufferAttribute(k.n, 4, true), uv: new T.BufferAttribute(k.u, 2, true), renk: new T.BufferAttribute(k.c, 4, true) }, ix = new T.BufferAttribute(k.i, 1);
    const mal = (ek, ay) => C.malzeme({ tanim: tn + ek, vs: VS, fs: FS, u: un, ayar: ay }), gol = (ek, ay) => C.malzeme({ tanim: tn + ek, vs: VS, fs: GFS, u: un, isik: false, ayar: ay }), iki = { side: T.DoubleSide };
    const ag = (ad, sah, m, ro) => { const g = new T.BufferGeometry(); for (const a in at) g.setAttribute(a, at[a]); g.setIndex(ix); g.setDrawRange(0, 96); const o = new T.Mesh(g, m); o.frustumCulled = false; o.matrixAutoUpdate = false; o.visible = false; o.renderOrder = ro; o.name = 'yuva-' + ad; C.sahne[sah].add(o); A[ad] = o; };
    ag('ana', 'ana', mal(''), 9); ag('kart', 'ana', mal('\n#define KART', iki), 31); ag('yer', 'ana', mal('\n#define YERDE', { transparent: true, premultipliedAlpha: true, blending: T.NormalBlending, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 }), 14); ag('gAna', 'golge', gol(''), 0); ag('gKart', 'golge', gol('\n#define KART', iki), 0);
    Y.cukur = G.cukur; Y.doku = { uRenkD: un.uRenkD, uEkD: un.uEkD }; Y.hazir = true; if (KK.Ana && !Y.sistem) { Y.sistem = KK.Ana.sistem({ ad: 'yuva', sira: -25, adim, ciz }); } if (Y.istek) { const o = Y.istek; Y.istek = null; Y.kur(o); } return Y; })().catch(e => { soz = null; throw e; }));
  /* ---------------- yerleşim ve hâl ---------------- */
  const _e = new T.Euler(0, 0, 0, 'YXZ'), _q = new T.Quaternion(), _p = new T.Vector3(), _b = new T.Vector3(1, 1, 1);
  const aralik = (ag, a, b) => { ag.geometry.setDrawRange(B[a][0], B[b][0] + B[b][1] - B[a][0]); }; // a'dan b'ye bitişik gruplar tek çizimdir
  // kayda bakar: hiç oynanmadıysa yumurtalar yerindedir; film görüldüyse ya da görev yarımsa yuva soyulmuştur
  const kayitHali = () => { const n = KK.Oyun && KK.Oyun.yavrular ? KK.Oyun.yavrular.length : 0, v = KK.Kayit && KK.Kayit.v; if (n) return n; return v && (v.gordu && v.gordu.acilis || v.surec && v.surec.gol) ? 'acilis' : 'yumurtali'; };
  Y.kur = o => {
    o = o || {}; if (!Y.hazir) { Y.istek = o; return; } const h = KK.Arazi.harita && KK.Arazi.harita.yer && KK.Arazi.harita.yer.yuva || {}, x = o.x === undefined ? h.x || 0 : o.x, y = o.y === undefined ? h.y || 0 : o.y, z = o.z === undefined ? h.z || 0 : o.z, yn = o.yon === undefined ? h.yon || 0 : o.yon, c = cos(yn), s = sin(yn), K = G.yer; Y.cikinti = Y.cikinti || { x: 0, y: 0, z: 0, yon: 0 }; const q = Y.cikinti; q.x = x; q.y = y; q.z = z; q.yon = yn;
    Y.yer.x = x + K.s * c - K.g * s; Y.yer.y = y; Y.yer.z = z + K.s * s + K.g * c; Y.yer.yon = yn + (K.don || 0); uYer.value.compose(_p.set(Y.yer.x, Y.yer.y, Y.yer.z), _q.setFromEuler(_e.set(0, -Y.yer.yon, 0)), _b); Y.kurulu = true; Y.gorunur = true; uKorY.value.w = 0; Y.halAyar(o.hal === undefined || o.hal === 'bos' ? kayitHali() : o.hal); if (KK.Bitki && KK.Bitki.ac && !Y.acildi) { Y.acildi = true; try { KK.Bitki.ac(Y.yer.x, Y.yer.z, 6); } catch (e) { /* bitki yok */ } } KK.C.golgeKirli = true; };
  const yumSil = () => { for (let i = 0; i < ek.length; i++) if (ek[i] >= 0 && KK.Arac) KK.Arac.sil(ek[i]); ek.length = 0; }, yv = { x: 0, y: 0, z: 0 }, yumKoy = () => { yumSil(); if (!KK.Arac || !KK.Arac.koy) return; for (let i = 0; i < 5; i++) { Y.yumurta(i, yv); const id = KK.Arac.koy('yumurta', yv.x, yv.y - .06, yv.z, Y.yer.yon + i * 1.3, { renk: YUM[i] }); if (id >= 0) KK.Arac.ayar(id, { yatis: .12 * sin(i * 2.4 + 1), yunus: .10 * cos(i * 1.7) }); ek.push(id); } };
  Y.halAyar = hal => { Y.hal = hal; if (!Y.hazir) return; if (hal === 'yumurtali') yumKoy(); else yumSil(); };
  Y.gor = a => { Y.gorunur = a !== false; }; Y.temizle = () => { yumSil(); Y.kurulu = false; Y.hal = null; for (const a in A) A[a].visible = false; };
  Y.yerel = (x, y, z, o) => { const c = cos(Y.yer.yon), s = sin(Y.yer.yon); o.x = Y.yer.x + x * c - z * s; o.y = Y.yer.y + y; o.z = Y.yer.z + x * s + z * c; return o; }; Y.yumurta = (i, o) => { const q = Y.cukur[i]; return q ? Y.yerel(q[0], q[1], q[2], o) : Y.yerel(0, .2, 0, o); };
  Y.esinti = (x, y, z, g) => { const e = uEsin.value; if (g > e.w) e.set(x, y, z, min(g, 1.2)); }; Y.kor = (x, y, z, k) => { uKorY.value.set(x, y, z, k); };
  /* ---------------- her adım, her kare ---------------- */
  let dz = 0; const adim = (dt, w) => { if (!Y.kurulu) return; const e = uEsin.value; e.w = max(0, e.w - e.w * w * 1.4 - w * .05); const O = KK.Oyuncu, d = O && O.e && O.e.d; if (d) { const a = O.p.x - Y.cikinti.x, b = O.p.z - Y.cikinti.z, y = d.kon > .02 && a * a + b * b < 900 ? 1 : 0; if (y || dz) d.duz = dz = y; }
    // görev dünyayı yeniden kurunca araçlar silinir: yumurtalar geri konur
    if (Y.hal === 'yumurtali' && ek.length && ek[0] >= 0 && !KK.Arac.durum(ek[0])) { ek.length = 0; yumKoy(); } };
  const ciz = () => {
    if (!Y.hazir) return; const C = KK.C, k = C.kam, a = Y.AYAR[KK.Kalite ? KK.Kalite.duzey : 2], g = k.position, x = Y.yer.x - g.x, y = Y.yer.y + .4 - g.y, z = Y.yer.z - g.z, d = sqrt(x * x + y * y + z * z) * Math.tan(k.fov * .00872665) / .414; let v = Y.kurulu && Y.gorunur && d < a.uzak; if (v && d > 12) { const e = k.matrixWorld.elements; v = -(x * e[8] + y * e[9] + z * e[10]) > -17; } // arkada kalan çizilmez
    const yk = v && d < (A.ana._yk ? a.l0 * 1.08 : a.l0), h = Y.hal, n = typeof h === 'number' ? min(h, 5) : 0, ac = h === 'acilis'; A.ana._yk = yk; A.ana.visible = v; A.kart.visible = A.yer.visible = yk; if (!v) { A.gAna.visible = A.gKart.visible = false; return; }
    if (yk) { aralik(A.ana, ac ? 'hikaye' : 'ana', n ? 'y' + (n - 1) : 'ana'); aralik(A.kart, 'anaK', ac ? 'hikayeK' : 'anaK'); aralik(A.yer, 'yer', ac ? 'yerH' : 'yer'); } else aralik(A.ana, 'uzak', 'uzak');
    const gl = d < 260 && C.golgeMerkez && C.yakinIcinde(Y.yer.x, Y.yer.y, Y.yer.z, 8); A.gAna.visible = gl; A.gKart.visible = gl && yk && a.golge > 0; if (gl) { A.gAna.geometry.setDrawRange(A.ana.geometry.drawRange.start, A.ana.geometry.drawRange.count); A.gKart.geometry.setDrawRange(A.kart.geometry.drawRange.start, A.kart.geometry.drawRange.count); } };
})(window.KK);
