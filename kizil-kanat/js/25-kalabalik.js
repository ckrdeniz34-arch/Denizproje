/* Kalabalık: askerler, köylüler, hayvanlar, kuşlar. İskelet duruşu işlemcide (klip karışımı, nişan, pelerin), deri ekran kartında; aynı türün aynı ayrıntı düzeyi tek çizimdir.
   Türler: 'okcu' 'mizrakci' (mızrak + kalkan) 'tayfa' (makine ve gemi tayfası) 'yuzbasi' (zırh, pelerin) 'koylu' 'kadin' (silahsız); 'koyun' 'inek' 'at' 'geyik'; 'marti' 'karga'
   await KK.Kal.yukle([türler])                 verilmezse hepsi (dosya tektir, liste yalnız uyumluluk için)
   id = KK.Kal.koy(tur, x, y, z, yon, { klip, olcek, grup, renk:[r,g,b] })   yer yoksa -1. y: ayağın bastığı yer; yon: radyan, kuzeyden saat yönünde
   KK.Kal.ayar(id, { x, y, z, yon, klip, hiz (klip hızı; verilmezse koşu ve yürüyüş gerçek hıza uyar), yanik 0-1 (kömürleşme), hedef: {x,y,z} | null (gövde, baş, yay, mızrak oraya döner), olcek, q: [x,y,z,w] | null (tam yönelim: pençede) })   yalnız verilen alanlar değişir; her adımda çağrılabilir
   KK.Kal.klip(id, ad, baslangic) -> süre (sn)  baslangic saniye; verilmezse döngüler rastgele yerden, ötekiler baştan. Geçiş yumuşak; aynı döngü yeniden istenirse sürer. Türün bilmediği klip en yakınına düşer
     insan: 'dur' 'bak' (göğe bakar, gösterir) 'yuru' 'kos' 'nisan' (gerip tutar) 'at' (bırakır, olay 'ok') 'kork' (siner) 'kac' (kollar havada) 'yan' (yanarak koşar) 'ucus' (havada savrulur) 'ol' 'ol2' 'ol3' 'ol4' (düşüp ölür; 'ol' birini seçer) 'tut' (pençede çırpınır: x, y, z gövdenin ORTASIDIR) 'cevir' (çıkrık çevirir) 'kurek' (oturup kürek çeker) 'yuz' (suda çırpınır: y su yüzü) 'sevin' 'calis' (eğilip toplar) 'otur'
     dört ayaklı: 'dur' (otlar) 'bak' 'yuru' 'kos' 'kork' 'ucus' 'ol' 'tut'      kuş: 'dur' (konmuş) 'uc' (kanat çırpar) 'suz' (süzülür)
   KK.Kal.yak(id, kos)                          tutuşur: alev, 'yan' klibi, kararma; 2-4 sn sonra düşüp ölür. kos true ise kendisi rastgele koşar, false ise yerinde çırpınır (dar sur, güverte)
   KK.Kal.firlat(id, vx, vy, vz, taban)         savrulur, kendisi uçar; yere (Arazi.yuk, Su.yuk ya da verilen taban yüksekliği) vurunca olay 'dustu', sonra ölü yatar ya da batar
   KK.Kal.oldur(id, yon)                        yere yığılır (yon: düşüş yönü, isteğe bağlı)
   KK.Kal.bagla(id, aracId, x, y, z, yon)       aracın üstüne bağlar (aracın yerel yeri): onunla döner, sallanır. aracId -1 çözer. yak/firlat/oldur çözmeyi kendisi yapar
   KK.Kal.suru(tur, x, y, z, yaricap, adet) -> numaralar dizisi   kendi başına yaşayan sürü: koyun, inek, at, geyik otlar, ejderha yaklaşınca kaçar; martı ve karga çember çizer, ürker
   KK.Kal.durum(id) -> { id, tur, x, y, z, yon, klip, t, sure, bitti, canli, yanik, havada, grup, arac } | null   (birimin kendi nesnesi: okuyun, yazmayın)
   KK.Kal.uc(id, out)                           out[0..2] = okun çıktığı yer
   KK.Kal.yakin(x, y, z, r, out) -> n           yarıçaptaki canlıların numaralarını out dizisine yazar
   KK.Kal.sil(id)   .temizle()   .guncelle(kam)  (döngüye kendisi bağlanır; ayrıca çağırmak zararsız)
   Olay: KK.on('kal', o => ...)  o.ad 'ok' (ok ya da mızrak elden çıktı) | 'emir' (yüzbaşı kılıcını indirdi) | 'dustu' (uçan gövde vurdu; o.su, o.hiz) | 'oldu' | 'bitti' (tek seferlik klip bitti); o.id o.tur o.x o.y o.z o.grup   (tek nesne yeniden kullanılır, saklamayın) */
(function (KK) {
  'use strict';
  const T = THREE, M = KK.M, K = KK.Kal = { hazir: false, sayi: 0, gorunen: 0 }, sqrt = Math.sqrt, sin = Math.sin, cos = Math.cos, abs = Math.abs, atan2 = Math.atan2, PI = Math.PI;
  const KM = 24, SATIR = 208, EN = 16, AZAMI = 420, S2 = 1.4142; // kemik, çizilebilen birim, örnek başına sayı, dünyadaki birim
  // düzeye göre (D, O, Y): l0, l1 ayrıntı uzaklıkları (m), uzak çizim sınırı, golge yakın gölgeye giren en çok birim, ayna aynadaki en çok birim, alev aynı anda alevli birim
  K.AYAR = [{ l0: 20, l1: 46, uzak: 240, golge: 16, ayna: 16, alev: 5 }, { l0: 28, l1: 66, uzak: 330, golge: 28, ayna: 32, alev: 8 }, { l0: 40, l1: 92, uzak: 460, golge: 48, ayna: 48, alev: 12 }];
  const kemik = new Float32Array(KM * 12 * SATIR), bosSatir = [], KUTU = [-2, -.5, -2, 4];
  let doku = null, D = null, C = null, klipQ, klipK, klipE, turler = {}, kareNo = -1, sonAd = 0, ay = K.AYAR[2];
  // ---------------------------------------------------------------- gölgelendirici
  const VS = `in vec4 position; in vec4 aN; in uvec4 aKi; in vec4 aKw; in vec4 iP, iQ, iR, iE; uniform highp sampler2D uKemik; out vec3 vP, vN, vL; out vec4 vR, vE; out float vG;
#ifdef DOKULU
in vec2 uv; out vec2 vUv;
#else
in vec4 aC; out vec4 vC;
#endif
void kem(uint b, int r, float w, inout vec4 A, inout vec4 B, inout vec4 C){ int x = int(b) * 3; A += texelFetch(uKemik, ivec2(x, r), 0) * w; B += texelFetch(uKemik, ivec2(x + 1, r), 0) * w; C += texelFetch(uKemik, ivec2(x + 2, r), 0) * w; }
vec3 don(vec4 q, vec3 v){ return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void main(){ vec4 A = vec4(0.), B = A, C = A; int r = int(iR.w + .5); kem(aKi.x, r, aKw.x, A, B, C); if (aKw.y > 0.) kem(aKi.y, r, aKw.y, A, B, C);
#ifdef DOKULU
  if (aKw.z > 0.) kem(aKi.z, r, aKw.z, A, B, C); if (aKw.w > 0.) kem(aKi.w, r, aKw.w, A, B, C); vUv = uv;
#else
  vC = aC;
#endif
  vec4 p = vec4(position.xyz * ${KUTU[3]}. + vec3(${KUTU.slice(0, 3).map(x => x.toFixed(1)).join(',')}), 1.); vL = p.xyz; vec3 q = vec3(dot(A, p), dot(B, p), dot(C, p)) * iP.w, n = vec3(dot(A.xyz, aN.xyz), dot(B.xyz, aN.xyz), dot(C.xyz, aN.xyz)); vG = position.w; vN = don(iQ, n); vP = don(iQ, q) + iP.xyz; vR = vec4(iR.rgb, aN.w); vE = iE; gl_Position = uGP * vec4(vP, 1.); }`;
  // iE: x kömür, y kor (yanan gövdenin ışıması), z tohum, w hareket payı (zamansal yumuşatma bu piksele az güvensin)
  const FS = `in vec3 vP, vN, vL; in vec4 vR, vE; in float vG;
#ifdef DOKULU
in vec2 vUv; uniform sampler2D uRenk, uEk, uMaske;
#else
in vec4 vC;
#endif
void main(){ vec3 N = normalize(vN), q0 = dFdx(vP), q1 = dFdy(vP), v = normalize(uGoz - vP), gn = cross(q0, q1); gn *= sign(dot(gn, v)); if (dot(gn, N) < 0.) N = -N;
#ifdef DOKULU
  vec4 al = texture(uRenk, vUv, uEkran.w); vec3 nn = texture(uEk, vUv).xyz, ms = texture(uMaske, vUv).xyz; vec2 s0 = dFdx(vUv), s1 = dFdy(vUv); vec3 Sx = q0 * s1.y - q1 * s0.y, Tx = q1 * s0.x - q0 * s1.x; float inv = sign(s0.x * s1.y - s1.x * s0.y) * inversesqrt(max(max(dot(Sx, Sx), dot(Tx, Tx)), 1e-14)); vec2 nm = nn.xy * 2. - 1.; vec3 n = normalize(Sx * inv * nm.x + Tx * inv * nm.y + N * sqrt(max(.04, 1. - dot(nm, nm)))); vec3 renk = al.rgb * mix(vec3(1.), vR.rgb, ms.z); float pz = clamp(nn.z, .08, 1.), ao = ms.y, metal = ms.x;
#else
  vec3 n = N, renk = vC.rgb * vC.rgb * mix(vec3(1.), vR.rgb, .6); float pz = vC.a, ao = 1., metal = max(vR.a, 0.);
#endif
  /* yanma: önce benek benek kararır, yanarken dumanın altında kor damarları yürür */
  float g = 0.; vec3 kor = vec3(0.); if (vE.x > .003) { vec2 kp = vL.xy * 7. + vL.z * 5. + vE.z * 17.; g = gurultu(kp) * .65 + gurultu(kp * 2.7) * .35; float k = smoothstep(g - .18, g + .12, vE.x * 1.25); renk = mix(renk, vec3(.016, .013, .012) * (.7 + g), k); pz = mix(pz, .92, k); metal *= 1. - k * .8; ao *= 1. - .3 * k; }
  if (vE.y > .003) { float t = uZaman.x * 1.7, a = gurultu(vec2(vL.x * 6. + vL.z * 6. + vE.z * 9., vL.y * 5. - t * 2.2)), b = gurultu(vec2(vL.z * 13. - vL.x * 11., vL.y * 11. - t * 3.7)); a = smoothstep(.42, .80, a * .62 + b * .5); kor = vec3(7.5, 2.1, .32) * a * a * vE.y + vec3(1.1, .22, .03) * vE.y * smoothstep(.75, .35, g); }
  Yuzey y = yuzey(vP, n, renk, pz); y.metal = metal; y.ao = ao; y.gecir = vG * (1. - vE.x); y.gecRenk = renk * 1.35; float gs = gunes(vP, N); vec3 c = isikla(y, gs);
  /* kumaş ve deri tüyü: ışığa karşı kenarda ince parıltı */
  { float ke = 1. - max(dot(n, v), 0.), ar = max(dot(-v, uGunYon), 0.); ke *= ke; c += uGunRenk * gs * renk * (1. - metal) * ke * ke * (.10 + .75 * ar * ar) * ao * (1. - vE.x); }
  oRenk = cikT(sis(c + kor, vP), vE.w); }`;
  const GOLGE = 'void main(){}';
  // ---------------------------------------------------------------- yükleme
  const yigin = (oz, ix, sah, m, ad, en) => { const g = new T.InstancedBufferGeometry(); for (const a in oz) g.setAttribute(a, oz[a]); g.setIndex(ix.dizin); g.setDrawRange(ix.bas, ix.n); const b = new T.InstancedInterleavedBuffer(new Float32Array(en * EN), EN, 1); b.setUsage(T.DynamicDrawUsage); ['iP', 'iQ', 'iR', 'iE'].forEach((a, i) => g.setAttribute(a, new T.InterleavedBufferAttribute(b, 4, i * 4))); g.instanceCount = 0; const me = new T.Mesh(g, m); me.frustumCulled = false; me.visible = false; me.renderOrder = 8; me.name = 'kal-' + ad; KK.C.sahne[sah].add(me); return { g, b, a: b.array, me, n: 0, en }; };
  const gonder = y => { y.g.instanceCount = y.n; y.me.visible = y.n > 0; if (y.n) { y.b.clearUpdateRanges(); y.b.addUpdateRange(0, y.n * EN); y.b.needsUpdate = true; } };
  let yukleniyor = null;
  K.yukle = () => yukleniyor || (yukleniyor = (async () => {
    C = KK.C; const [d, k, renk, ek, maske] = await Promise.all([KK.Y.kkv('birlik'), KK.Y.kkv('birlik_klip'), KK.Y.doku('birlik_renk', { srgb: true, aniso: 2 }), KK.Y.doku('birlik_ek', { aniso: 1 }), KK.Y.doku('birlik_maske', { aniso: 1 })]); D = d.bilgi;
    klipK = k.k; klipE = k.e; klipQ = new Float32Array(k.q.length); for (let i = 0; i < k.q.length; i++) klipQ[i] = k.q[i] / 32767;
    doku = new T.DataTexture(kemik, KM * 3, SATIR, T.RGBAFormat, T.FloatType); doku.minFilter = doku.magFilter = T.NearestFilter; doku.generateMipmaps = false; doku.needsUpdate = true; C.r.initTexture(doku);
    const u = { uKemik: { value: doku }, uRenk: { value: renk }, uEk: { value: ek }, uMaske: { value: maske } }, ay2 = { side: T.DoubleSide };
    const m0 = C.malzeme({ tanim: '#define DOKULU', vs: VS, fs: FS, u, ayar: ay2 }), m1 = C.malzeme({ vs: VS, fs: FS, u, ayar: ay2 }), mg = C.malzeme({ vs: VS, fs: GOLGE, u, isik: false, ayar: Object.assign({ colorWrite: false }, ay2) });
    const oz = l => { const A = (n, a, s, nr) => new T.BufferAttribute(a, s, nr), o = { position: A(0, d['p' + l], 4, true), aN: A(0, d['n' + l], 4, true), aKi: A(0, d['k' + l], 4, false), aKw: A(0, d['w' + l], 4, true) }; o.aKi.gpuType = T.IntType; if (l) o.aC = A(0, d['c' + l], 4, true); else o.uv = A(0, d.t0, 2, true); return o; }, o0 = oz(0), o1 = oz(1), x0 = new T.BufferAttribute(d.i0, 1), x1 = new T.BufferAttribute(d.i1, 1);
    for (const ad in D.tur) {
      const j = D.tur[ad], I = D.isk[j.isk], n = I.ana.length + j.ek.length, t = turler[ad] = { ad, j, n, nk: I.ana.length, ana: Int8Array.from(I.ana.concat(j.ek.map(e => e.ana))), J: new Float32Array(j.J.concat(j.ek.map(e => e.p)).flat()), of: new Float32Array(n * 3), tip: j.tip, boy: j.boy, r: j.r, lod: [], klip: {}, ek: j.ek.map(e => e.ad), yer: j.yer || {}, bel: j.bel || null, bas: I.bas || null, el: j.isk === 'insan' ? [9, 13] : null, kok: j.kok || 1 };
      for (let i = 0; i < n; i++) { const p = t.ana[i]; for (let e = 0; e < 3; e++) t.of[i * 3 + e] = t.J[i * 3 + e] - (p < 0 ? 0 : t.J[p * 3 + e]); }
      j.lod.forEach((l, i) => t.lod.push(yigin(i ? o1 : o0, { dizin: i ? x1 : x0, bas: l[0], n: l[1] }, 'ana', i ? m1 : m0, ad + i, i === 0 ? 40 : i === 1 ? 72 : 180)));
      const g1 = j.lod[Math.min(1, j.lod.length - 1)], g2 = j.lod[j.lod.length - 1]; if (j.tip !== 'kus') { t.golge = yigin(o1, { dizin: x1, bas: g1[0], n: g1[1] }, 'golge', mg, ad + 'g', 48); t.ayna = yigin(o1, { dizin: x1, bas: g2[0], n: g2[1] }, 'yansima', m1, ad + 'y', 48); }
      const S = k.bilgi.set[j.isk]; for (const kn in S) { const [a, tr] = kn.split('@'); if (tr && tr !== ad) continue; const q = S[kn]; if (!tr && t.klip[a] && t.klip[a].ozel) continue; t.klip[a] = { ad: a, o: q.o, n: q.n, nk: t.nk, dongu: !!q.dongu, hiz: q.hiz || 0, sure: (q.n - 1) / 30, olay: q.olay || [], ozel: !!tr, qo: q.q, ko: q.k, eo: q.e }; }
    }
    for (let i = SATIR - 1; i >= 0; i--) bosSatir.push(i); K.hazir = true; KK.Ana.sistem({ ad: 'kal', sira: -80, adim: K.adim }); KK.Ana.sistem({ ad: 'kalCiz', sira: 85, ciz: (a, dt) => ciz(KK.C.kam, a, dt) });
  })());
  // ---------------------------------------------------------------- birimler
  const U = [], olay = { ad: '', id: 0, tur: '', x: 0, y: 0, z: 0, grup: null, su: false, hiz: 0 }; let son = 0; // U[i]: birim nesnesi (bir kez kurulur, yeniden kullanılır)
  const yay = (ad, u, su, hiz) => { olay.ad = ad; olay.id = u.id; olay.tur = u.tur; olay.x = u.x; olay.y = u.y; olay.z = u.z; olay.grup = u.grup; olay.su = !!su; olay.hiz = hiz || 0; KK.yay('kal', olay); };
  const yeni = id => ({ id, var: false, tur: '', T: null, x: 0, y: 0, z: 0, yon: 0, ox: 0, oy: 0, oz: 0, oyon: 0, olcek: 1, q: new Float32Array(4), oq: new Float32Array(4), tam: false, kl: null, tk: 0, hizK: 1, oto: true, kl2: null, tk2: 0, gec: 0, gecS: 1, mhiz: 0, gx: 0, gz: 0, yanik: 0, kor: 0, yanar: false, yanT: 0, yanS: 0, kosar: false, alev: -1, hedefVar: false, hx: 0, hy: 0, hz: 0, nY: 0, nE: 0, bY: 0, bE: 0, havada: false, vx: 0, vy: 0, vz: 0, wx: 0, wy: 0, wz: 0, taban: NaN, sek: 0, suda: 0, canli: true, oluT: 0, grup: null, arac: -1, lx: 0, ly: 0, lz: 0, lyon: 0, r: 1, g: 1, b: 1, tohum: 0, satir: -1, lod: -1, bek: 0, pt: new Float32Array(3), pw: new Float32Array(3), suru: null, sx: 0, sz: 0, st: 0, sh: 0, bitti: false, olayNo: 0, d: { id, tur: '', x: 0, y: 0, z: 0, yon: 0, klip: '', t: 0, sure: 0, bitti: false, canli: true, yanik: 0, havada: false, grup: null, arac: -1 } });
  const al = id => { const u = U[id]; return u && u.var ? u : null; };
  // türün bilmediği klip için en yakını
  const YEDEK = { bak: ['dur'], kac: ['kos'], yan: ['kac', 'kos'], nisan: ['bak'], at: ['bak'], cevir: ['calis', 'dur'], kurek: ['otur', 'dur'], yuz: ['ucus'], sevin: ['bak'], calis: ['dur'], otur: ['dur'], ol2: ['ol'], ol3: ['ol'], ol4: ['ol'], kork: ['dur'], tut: ['ucus', 'uc'], ucus: ['tut', 'uc'], uc: ['kos', 'suz'], suz: ['uc'], kos: ['uc', 'yuru'], yuru: ['kos', 'dur'], dur: ['suz'], ol: ['ucus', 'dur'] };
  const klipBul = (t, ad) => { if (t.klip[ad]) return t.klip[ad]; const y = YEDEK[ad]; if (y) for (let i = 0; i < y.length; i++) if (t.klip[y[i]]) return t.klip[y[i]]; return t.klip.dur || t.klip.uc; };
  const OL = ['ol', 'ol2', 'ol3', 'ol4'];
  K.klip = (id, ad, bas) => {
    const u = al(id); if (!u) return 0; if (ad === 'ol' && u.T.klip.ol2) ad = OL[Math.random() * 4 | 0]; const k = klipBul(u.T, ad); if (u.kl === k && k.dongu && bas === undefined) return k.sure;
    if (u.kl) { u.kl2 = u.kl; u.tk2 = u.tk; u.gecS = ad === 'at' || k.ad.startsWith('ol') ? .10 : ad === 'ucus' ? .12 : k.hiz || u.kl.hiz ? .20 : .28; u.gec = u.gecS; } u.kl = k; u.tk = bas !== undefined ? bas : k.dongu ? Math.random() * k.sure : 0; u.bitti = false; u.olayNo = 0; while (u.olayNo < k.olay.length && k.olay[u.olayNo][0] < u.tk) u.olayNo++; return k.sure; };
  K.koy = (tur, x, y, z, yon, o) => {
    if (!K.hazir) return -1; const t = turler[tur]; if (!t) return -1; let id = -1; for (let i = 0; i < son; i++) if (!U[i].var) { id = i; break; } if (id < 0) { if (son >= AZAMI) return -1; id = son++; if (!U[id]) U[id] = yeni(id); }
    const u = U[id], r = Math.random; u.var = true; u.tur = tur; u.T = t; u.x = u.ox = x; u.y = u.oy = y; u.z = u.oz = z; u.yon = u.oyon = yon || 0; u.tam = false; u.kl = u.kl2 = null; u.gec = 0; u.hizK = 1; u.oto = true; u.mhiz = 0; u.gx = x; u.gz = z; u.yanik = u.kor = 0; u.yanar = false; u.alev = -1; u.hedefVar = false; u.nY = u.nE = u.bY = u.bE = 0; u.havada = false; u.vx = u.vy = u.vz = 0; u.taban = NaN; u.suda = 0; u.canli = true; u.oluT = 0; u.arac = -1; u.lod = -1; u.bek = 0; u.suru = null; u.st = r() * 9; u.tohum = r(); u.pt.fill(.1); u.pw.fill(0); u.grup = o && o.grup !== undefined ? o.grup : null; u.olcek = (o && o.olcek) || (t.tip === 'insan' ? .96 + r() * .08 : t.tip === 'kus' ? .9 + r() * .25 : .92 + r() * .16);
    // kumaş ve tüy tonu: her birim biraz başka
    { const s = j => t.j.ton ? t.j.ton[(r() * t.j.ton.length) | 0][j] : 1, e = t.j.ton ? t.j.ton[(r() * t.j.ton.length) | 0] : null, p = .86 + r() * .28; u.r = p * (e ? e[0] : .96 + r() * .08); u.g = p * (e ? e[1] : 1); u.b = p * (e ? e[2] : .96 + r() * .08); if (o && o.renk) { u.r = o.renk[0]; u.g = o.renk[1]; u.b = o.renk[2]; } }
    K.klip(id, (o && o.klip) || 'dur'); u.gec = 0; K.sayi++; return id; };
  const satirBirak = u => { if (u.satir >= 0) { bosSatir.push(u.satir); u.satir = -1; } };
  K.sil = id => { const u = al(id); if (!u) return; u.var = false; satirBirak(u); if (u.alev >= 0) { KK.Efekt.alevSil(u.alev); u.alev = -1; } K.sayi--; while (son > 0 && !U[son - 1].var) son--; };
  K.temizle = () => { for (let i = son - 1; i >= 0; i--) K.sil(i); for (const a in turler) { const t = turler[a]; for (let i = 0; i < t.lod.length; i++) bosalt(t.lod[i]); if (t.golge) bosalt(t.golge); if (t.ayna) bosalt(t.ayna); } };
  const bosalt = y => { y.n = 0; y.g.instanceCount = 0; y.me.visible = false; };
  K.ayar = (id, o) => { const u = al(id); if (!u) return; if (o.x !== undefined) u.x = o.x; if (o.y !== undefined) u.y = o.y; if (o.z !== undefined) u.z = o.z; if (o.yon !== undefined) u.yon = o.yon; if (o.olcek !== undefined) u.olcek = o.olcek; if (o.yanik !== undefined) u.yanik = o.yanik; if (o.hiz !== undefined) { u.oto = o.hiz === null; u.hizK = o.hiz === null ? 1 : o.hiz; } if (o.hedef !== undefined) { u.hedefVar = !!o.hedef; if (o.hedef) { u.hx = o.hedef.x; u.hy = o.hedef.y; u.hz = o.hedef.z; } } if (o.q !== undefined) { if (o.q) { if (!u.tam) u.oq.set(o.q); u.tam = true; u.q.set(o.q); } else u.tam = false; } if (o.klip !== undefined && (!u.kl || u.kl.ad !== o.klip)) K.klip(id, o.klip); if (abs(u.x - u.ox) + abs(u.y - u.oy) + abs(u.z - u.oz) > 6) { u.ox = u.gx = u.x; u.oy = u.y; u.oz = u.gz = u.z; u.oyon = u.yon; } };
  K.durum = id => { const u = al(id); if (!u) return null; const d = u.d; d.tur = u.tur; d.x = u.x; d.y = u.y; d.z = u.z; d.yon = u.yon; d.klip = u.kl.ad; d.t = u.tk; d.sure = u.kl.sure; d.bitti = u.bitti; d.canli = u.canli; d.yanik = u.yanik; d.havada = u.havada; d.grup = u.grup; d.arac = u.arac; return d; };
  K.yakin = (x, y, z, r, out) => { let n = 0; const r2 = r * r; for (let i = 0; i < son; i++) { const u = U[i]; if (!u.var || !u.canli) continue; const a = u.x - x, b = u.y + .9 * u.olcek - y, c = u.z - z; if (a * a + b * b + c * c < r2) out[n++] = i; } return n; };
  K.bagla = (id, arac, x, y, z, yon) => { const u = al(id); if (!u) return; u.arac = arac; if (arac >= 0) { u.lx = x || 0; u.ly = y || 0; u.lz = z || 0; u.lyon = yon || 0; if (tasi(u)) { u.ox = u.gx = u.x; u.oy = u.y; u.oz = u.gz = u.z; u.oq.set(u.q); } } else coz(u); };
  const coz = u => { if (u.arac < 0) return; tasi(u); u.arac = -1; u.tam = false; };
  const dy = new Float32Array(8);
  const tasi = u => { if (!KK.Arac || !KK.Arac.yerel) return false; if (!KK.Arac.yerel(u.arac, u.lx, u.ly, u.lz, u.lyon, dy)) { u.arac = -1; u.tam = false; return false; } u.x = dy[0]; u.y = dy[1]; u.z = dy[2]; u.q[0] = dy[3]; u.q[1] = dy[4]; u.q[2] = dy[5]; u.q[3] = dy[6]; u.yon = dy[7]; u.tam = true; return true; };
  K.yak = (id, kos) => { const u = al(id); if (!u || u.yanar || !u.canli) { if (u) u.yanik = Math.max(u.yanik, .5); return; } if (kos || !(KK.Arac && u.arac >= 0)) coz(u); u.yanar = true; u.yanT = 0; u.yanS = 1.8 + Math.random() * 1.8; u.kosar = !!kos; u.suru = null; u.sh = u.yon + (Math.random() - .5) * 2.4; u.hedefVar = false; K.klip(id, 'yan'); u.oto = kos; u.hizK = 1; };
  K.oldur = (id, yon) => { const u = al(id); if (!u || !u.canli) return; u.canli = false; u.oluT = 0; u.suru = null; u.hedefVar = false; if (yon !== undefined) u.yon = u.oyon = yon + PI; u.hizK = .95 + Math.random() * .2; u.oto = false; K.klip(id, 'ol'); yay('oldu', u); };
  K.firlat = (id, vx, vy, vz, taban) => { const u = al(id); if (!u) return; coz(u); const c = u.canli; u.canli = false; u.suru = null; u.hedefVar = false; u.havada = true; u.sek = 0; u.vx = vx; u.vy = vy; u.vz = vz; u.taban = taban === undefined ? NaN : taban; const h = Math.hypot(vx, vz), w = Math.min(9, 2.5 + h * .22 + abs(vy) * .12), s = Math.random() * .8 - .4; u.wx = -vz / (h + .1) * w * -1; u.wz = -vx / (h + .1) * w; u.wy = s * w; if (!u.tam) yaw(u.q, u.yon); u.oq.set(u.q); u.tam = true; K.klip(id, 'ucus'); u.oto = false; u.hizK = 1.1 + Math.random() * .5; if (c) yay('oldu', u); };
  const yaw = (q, y) => { q[0] = 0; q[1] = sin(-y / 2); q[2] = 0; q[3] = cos(y / 2); };
  // q <- döndürme(w * dt) * q
  const dondur = (q, wx, wy, wz, dt) => { const l = sqrt(wx * wx + wy * wy + wz * wz); if (l < 1e-5) return; const a = l * dt * .5, s = sin(a) / l, x = wx * s, y = wy * s, z = wz * s, w = cos(a), b0 = q[0], b1 = q[1], b2 = q[2], b3 = q[3]; q[0] = w * b0 + x * b3 + y * b2 - z * b1; q[1] = w * b1 - x * b2 + y * b3 + z * b0; q[2] = w * b2 + x * b1 - y * b0 + z * b3; q[3] = w * b3 - x * b0 - y * b1 - z * b2; };
  const zemin = (x, z) => KK.Arazi.yuk(x, z);
  // ---------------------------------------------------------------- 60 Hz adım
  K.adim = (dt0, dt) => {
    if (!K.hazir || dt <= 0) return; const ej = KK.Oyuncu && KK.Oyuncu.p;
    for (let i = 0; i < son; i++) {
      const u = U[i]; if (!u.var) continue; const k = u.kl; u.ox = u.x; u.oy = u.y; u.oz = u.z; u.oyon = u.yon; if (u.tam) u.oq.set(u.q);
      // gerçek hız: koşu klibi ayak kaydırmasın
      { const a = u.x - u.gx, b = u.z - u.gz, h = sqrt(a * a + b * b) / dt; u.gx = u.x; u.gz = u.z; u.mhiz += ((h < 30 ? h : 0) - u.mhiz) * Math.min(1, dt * 10); }
      let hk = u.hizK; if (u.oto && k.hiz > 0) hk = M.clamp(u.mhiz / (k.hiz * u.olcek), .45, 1.7); u.tk += dt * hk;
      if (u.gec > 0) { u.gec -= dt; if (u.kl2.dongu) u.tk2 += dt; if (u.gec <= 0) u.kl2 = null; }
      while (u.olayNo < k.olay.length && u.tk >= k.olay[u.olayNo][0]) { yay(k.olay[u.olayNo][1], u); u.olayNo++; if (u.kl !== k) break; } if (u.kl !== k) continue;
      if (k.dongu) { if (u.tk >= k.sure) { u.tk %= k.sure; u.olayNo = 0; } } else if (u.tk >= k.sure) { u.tk = k.sure; if (!u.bitti) { u.bitti = true; yay('bitti', u); if (!u.var) continue; } }
      if (u.suru && u.canli) u.suru.adim(u, dt, ej);
      if (u.yanar) yanma(u, dt); else if (u.kor > 0) { u.kor = Math.max(0, u.kor - dt * .35); alevAyar(u); }
      if (u.havada) ucus(u, dt); else if (!u.canli) { u.oluT += dt; if (u.suda > 0) { u.suda += dt; u.y = (KK.Su.yuk(u.x, u.z) || 0) - .25 - Math.max(0, u.suda - 1.6) * .55; if (u.suda > 5) K.sil(i); } }
    }
    if ((sonAd++ & 63) === 0) cesetler();
  };
  // çok ceset birikirse en eskisi, gözden uzaktayken kalkar
  const cesetler = () => { let n = 0, e = -1, t = 0; for (let i = 0; i < son; i++) { const u = U[i]; if (!u.var || u.canli || u.havada) continue; n++; if (u.oluT > t && (u.satir < 0 || u.oluT > 45)) { t = u.oluT; e = i; } } if (n > 44 && e >= 0 && t > 6) K.sil(e); };
  const alevAyar = u => { const E = KK.Efekt; if (u.kor > .12 && u.alev < 0 && alevli < ay.alev && u.satir >= 0) { u.alev = E.alev(u.x, u.y + .9, u.z, .55, u.kor); } if (u.alev >= 0) { alevli++; if (u.kor <= .1) { E.alevSil(u.alev); u.alev = -1; } else E.alevAyar(u.alev, u.x, u.y + (u.canli || u.havada ? 1.0 : .25) * u.olcek, u.z, .6, u.kor); } };
  let alevli = 0; const TURUNCU = [9, 3.4, .8];
  const yanma = (u, dt) => {
    u.yanT += dt; u.yanik = Math.min(1, u.yanT / 2.6); u.kor = Math.min(1, u.kor + dt * 3.5); alevAyar(u); if (u.alev >= 0 || u.kor > .5) KK.Isik.ekle(u.x, u.y + 1.2, u.z, 9, TURUNCU, .55 * u.kor * (.85 + .15 * sin(u.yanT * 23 + u.tohum * 9)));
    if (u.canli && !u.havada) {
      if (u.kosar) { u.sh += (sin(u.yanT * 2.3 + u.tohum * 20) * 1.6 + sin(u.yanT * 5.1) * .8) * dt; const v = 4.6 * u.olcek; u.yon = M.dampAng(u.yon, u.sh, 7, dt); u.x += sin(u.yon) * v * dt; u.z -= cos(u.yon) * v * dt; const y = zemin(u.x, u.z); if (isNaN(u.taban)) { if (y < u.y - 1.6) { K.firlat(u.id, sin(u.yon) * 4, 1.5, -cos(u.yon) * 4); return; } u.y = M.damp(u.y, y, 14, dt); } if ((KK.Su.yuk(u.x, u.z) || 0) > u.y + .9 && y < -.5) { u.yanar = false; u.canli = false; u.suda = .01; u.kor = 0; alevAyar(u); K.klip(u.id, 'yuz'); KK.Efekt.sicrat(u.x, u.z, .9, 0, 0); yay('oldu', u); return; } }
      else { u.yon += sin(u.yanT * 3.1 + u.tohum * 9) * 3.2 * dt; u.lyon += sin(u.yanT * 3.1 + u.tohum * 9) * 3.2 * dt; u.hizK = .8; }
      if (u.yanT > u.yanS) { u.canli = false; u.oluT = 0; u.oto = false; u.hizK = 1.1; K.klip(u.id, 'ol'); yay('oldu', u); } }
    if (u.yanT > u.yanS + 5) u.yanar = false;
  };
  const ucus = (u, dt) => {
    u.vy -= 14 * dt; const s = 1 - .12 * dt; u.vx *= s; u.vz *= s; u.x += u.vx * dt; u.y += u.vy * dt; u.z += u.vz * dt; dondur(u.q, u.wx, u.wy, u.wz, dt); const l = 1 / sqrt(u.q[0] * u.q[0] + u.q[1] * u.q[1] + u.q[2] * u.q[2] + u.q[3] * u.q[3]); for (let e = 0; e < 4; e++) u.q[e] *= l;
    const su = KK.Su.yuk(u.x, u.z) || 0, ar = zemin(u.x, u.z), y0 = isNaN(u.taban) ? ar : Math.max(ar, u.taban); // y ayak hizasıdır; gövdenin ortası onun .95 üstünde döner
    if (y0 < su && u.y + .6 < su) { const h = -u.vy; u.havada = false; u.suda = .01; u.kor = 0; u.yanar = false; alevAyar(u); u.tam = false; u.y = su; KK.Efekt.sicrat(u.x, u.z, Math.min(3, .8 + h * .09), u.vx * .3, u.vz * .3); K.klip(u.id, 'yuz'); u.hizK = 1; yay('dustu', u, true, h); return; }
    if (u.y + .35 < y0 && u.vy < 0) { const h = -u.vy, yt = sqrt(u.vx * u.vx + u.vz * u.vz); if (u.sek < 1 && h > 9) { u.sek++; u.vy = h * .24; u.vx *= .55; u.vz *= .55; u.wx *= .6; u.wz *= .6; u.y = y0 - .34; KK.Efekt.toz(u.x, y0, u.z, 1.6); yay('dustu', u, false, h); return; }
      u.havada = false; u.tam = false; u.y = y0; u.oluT = 0; if (yt > .5) u.yon = u.oyon = atan2(u.vx, -u.vz) + PI; else u.oyon = u.yon; const kl = u.T.klip.ol2 || klipBul(u.T, 'ol'); u.kl2 = null; u.gec = 0; u.kl = kl; u.tk = kl.sure * .30; u.hizK = 1.5; u.bitti = false; u.olayNo = 0; KK.Efekt.toz(u.x, y0, u.z, 1.3); if (u.sek < 1) yay('dustu', u, false, h); }
  };
  // ---------------------------------------------------------------- kendi başına yaşayan sürüler
  const OTLAK = { koyun: { v: 5.2, y: .55, ur: 48, ay: 1.3 }, inek: { v: 6.0, y: .7, ur: 44, ay: 2.6 }, at: { v: 11.5, y: 1.2, ur: 70, ay: 2.8 }, geyik: { v: 11, y: .9, ur: 80, ay: 2.2 } };
  K.suru = (tur, x, y, z, r, adet) => {
    const l = [], t = turler[tur]; if (!t) return l; const kus = t.tip === 'kus', s = { x, y, z, r, ux: 0, uz: 0, urk: 0, kus, a: OTLAK[tur], l, faz: Math.random() * 6.3, adim: kus ? kusAdim : otAdim };
    for (let i = 0; i < adet; i++) { const a = Math.random() * 6.283, q = r * sqrt(Math.random()), px = x + cos(a) * q, pz = z + sin(a) * q, id = K.koy(tur, px, kus ? y + (Math.random() - .5) * r * .4 : zemin(px, pz), pz, Math.random() * 6.283); if (id < 0) break; const u = U[id]; u.suru = s; u.sx = cos(a) * q; u.sz = sin(a) * q; u.sh = u.yon; u.st = Math.random() * 6; if (kus) K.klip(id, Math.random() < .5 ? 'uc' : 'suz'); l.push(id); } return l; };
  const otAdim = (u, dt, ej) => {
    const s = u.suru, a = s.a; u.st -= dt; const dx = ej ? u.x - ej.x : 1e3, dz = ej ? u.z - ej.z : 1e3, dh = ej ? abs(ej.y - u.y) : 0, d = sqrt(dx * dx + dz * dz); let v = 0;
    if (d < a.ur && dh < 70) { u.pw[0] = 3 + Math.random() * 2; s.urk = 3; } else if (s.urk > 0 && d < a.ur * 1.6) u.pw[0] = Math.max(u.pw[0], 1.2); if (u.pw[0] > 0) u.pw[0] -= dt; s.urk -= dt / Math.max(1, s.l.length);
    if (u.pw[0] > 0) { const h = atan2(dx, -dz) + sin(u.tohum * 40 + u.tk * .3) * .5; u.sh = h; v = a.v * (.82 + u.tohum * .3); u.yon = M.dampAng(u.yon, u.sh, 3.2, dt); if (u.kl.ad !== 'kos') K.klip(u.id, 'kos'); }
    else { if (u.st < 0) { u.st = 3 + Math.random() * 8; const q = Math.random(); if (q < .45) { const ox = s.x + u.sx - u.x, oz = s.z + u.sz - u.z; u.sh = ox * ox + oz * oz > 60 ? atan2(ox, -oz) : u.yon + (Math.random() - .5) * 2.2; K.klip(u.id, 'yuru'); u.st = 1.5 + Math.random() * 3; } else K.klip(u.id, q < .85 && d > a.ur * 2.2 ? 'dur' : 'bak'); } if (u.kl.ad === 'yuru') { v = a.y; u.yon = M.dampAng(u.yon, u.sh, 1.2, dt); } else if (u.kl.ad === 'kos') K.klip(u.id, 'bak'); }
    if (v > 0) { const nx = u.x + sin(u.yon) * v * dt, nz = u.z - cos(u.yon) * v * dt, y = zemin(nx, nz); if (abs(y - u.y) > v * dt * 1.4 + .02 && abs(y - u.y) < 3 || (KK.Su.yuk(nx, nz) || 0) > y + .15) { u.sh += 2.6 * dt * (u.tohum > .5 ? 1 : -1) * 2; u.yon = M.dampAng(u.yon, u.sh, 4, dt); } else { u.x = nx; u.z = nz; } }
    { const l = s.l; for (let i = 0; i < 2; i++) { const o = U[l[(Math.random() * l.length) | 0]]; if (o === u || !o.var || !o.canli) continue; const ax = u.x - o.x, az = u.z - o.z, q = ax * ax + az * az, m = a.ay * u.olcek; if (q < m * m && q > 1e-4) { const f = (m / sqrt(q) - 1) * .25; u.x += ax * f; u.z += az * f; } } }
    u.y = M.damp(u.y, zemin(u.x, u.z), 16, dt); };
  const kusAdim = (u, dt, ej) => { // çember çizen kuş: merkeze çekilir, ejderhadan kaçar
    const s = u.suru; if (u.vx === 0 && u.vz === 0) { u.vx = sin(u.yon) * 8; u.vz = -cos(u.yon) * 8; } s.faz += dt * .02 / s.l.length; const cx = s.x + cos(s.faz * 9) * s.r * .3, cz = s.z + sin(s.faz * 7) * s.r * .3, dx = cx - u.x, dz = cz - u.z, d = sqrt(dx * dx + dz * dz) + .01, y = s.y + sin(u.tohum * 30 + u.st * .35) * s.r * .22, ters = u.tohum > .85 ? -1 : 1; u.st += dt; const ist = s.r * (.45 + u.tohum * .5), rd = (d - ist) / ist; let ax = (dx / d) * rd * 7 - (dz / d) * 5 * ters, az = (dz / d) * rd * 7 + (dx / d) * 5 * ters, ay_ = (y - u.y) * .8 - u.vy * 1.2, hiz = 9;
    if (ej) { const ex = u.x - ej.x, ey = u.y - ej.y, ez = u.z - ej.z, e = sqrt(ex * ex + ey * ey + ez * ez) + .1; if (e < 45) { const f = (45 - e) * 1.6 / e; ax += ex * f; ay_ += (ey * .6 + 6) * f * .5; az += ez * f; hiz = 16; u.pw[1] = 2; } } if (u.pw[1] > 0) { u.pw[1] -= dt; hiz = 15; }
    u.vx += ax * dt; u.vy += ay_ * dt; u.vz += az * dt; const h = sqrt(u.vx * u.vx + u.vz * u.vz) + .01, k = 1 + (hiz / h - 1) * Math.min(1, dt * 2); u.vx *= k; u.vz *= k; u.vy = M.clamp(u.vy, -5, 6); u.x += u.vx * dt; u.y = Math.max(u.y + u.vy * dt, Math.max(zemin(u.x, u.z), 0) + 2); u.z += u.vz * dt; const yy = atan2(u.vx, -u.vz), don = M.angDiff(u.yon, yy) / dt; u.yon = yy; u.nY = M.damp(u.nY, M.clamp(don * .55, -.95, .95), 5, dt); u.nE = M.damp(u.nE, M.clamp(u.vy * .09, -.5, .6), 6, dt); if (u.kl.ad === 'suz' ? u.vy > .7 || u.pw[1] > 0 : u.vy < -.3 && u.tk < .05) K.klip(u.id, u.kl.ad === 'suz' ? 'uc' : 'suz'); u.oto = false; u.hizK = u.pw[1] > 0 ? 1.5 : 1; };
  // ---------------------------------------------------------------- duruş
  const N4 = KM * 4, qa = new Float32Array(N4), qb = new Float32Array(N4), ka = new Float32Array(3), kb = new Float32Array(3), ea = new Float32Array(2), eb = new Float32Array(2), GQ = new Float32Array(N4), GP = new Float32Array(KM * 3);
  const ornekle = (k, t, q, kk, e) => { const n = k.nk * 4, F = k.n - 1; let f = t * 30; f = f < 0 ? 0 : f > F ? F : f; const i = f | 0, j = i < F ? i + 1 : F, w = f - i, v = 1 - w, a = k.qo + i * n, b = k.qo + j * n; for (let x = 0; x < n; x++) q[x] = klipQ[a + x] * v + klipQ[b + x] * w; const c = k.ko + i * 3, d = k.ko + j * 3; kk[0] = klipK[c] * v + klipK[d] * w; kk[1] = klipK[c + 1] * v + klipK[d + 1] * w; kk[2] = klipK[c + 2] * v + klipK[d + 2] * w; const g = k.eo + i * 2, h = k.eo + j * 2; e[0] = klipE[g] * v + klipE[h] * w; e[1] = w > .5 ? klipE[h + 1] : klipE[g + 1]; };
  const BEL = [.10, .24, .30, .36], ek4 = new Float32Array(4);
  // dünya dönüşünü soldan ek dönüşle çarp: önce yaw (sağa +), sonra yunus (yukarı +) — birim uzayında, nişan yönünün çevresinde
  const ekDon = (o, yw, el) => { const c = cos(yw * .5), s = -sin(yw * .5), ce = cos(el * .5), se = sin(el * .5), ax = se * cos(yw), az = se * sin(yw); /* yunus ekseni: nişan yönüne dik yatay (cos yw, 0, sin yw) */ const x1 = ax, z1 = az, w1 = ce, x = w1 * 0 + x1 * c - z1 * s, y = w1 * s, z = z1 * c + x1 * s, w = w1 * c, a = GQ[o], b = GQ[o + 1], d = GQ[o + 2], e = GQ[o + 3]; GQ[o] = w * a + x * e + y * d - z * b; GQ[o + 1] = w * b - x * d + y * e + z * a; GQ[o + 2] = w * d + x * b - y * a + z * e; GQ[o + 3] = w * e - x * a - y * b - z * d; };
  const poz = (u, satir) => {
    const t = u.T, n = t.n, m = t.nk, eb_ = t.ana, of = t.of, J = t.J, k = u.kl; ornekle(k, u.tk, qa, ka, ea);
    if (u.gec > 0 && u.kl2) { let w = u.gec / u.gecS; w = w * w * (3 - 2 * w); ornekle(u.kl2, u.tk2, qb, kb, eb); for (let i = 0; i < m; i++) { const e = i * 4, s = qa[e] * qb[e] + qa[e + 1] * qb[e + 1] + qa[e + 2] * qb[e + 2] + qa[e + 3] * qb[e + 3] < 0 ? -w : w, v = 1 - w; qa[e] = qa[e] * v + qb[e] * s; qa[e + 1] = qa[e + 1] * v + qb[e + 1] * s; qa[e + 2] = qa[e + 2] * v + qb[e + 2] * s; qa[e + 3] = qa[e + 3] * v + qb[e + 3] * s; } ka[0] += (kb[0] - ka[0]) * w; ka[1] += (kb[1] - ka[1]) * w; ka[2] += (kb[2] - ka[2]) * w; if (k.ad !== 'at') ea[0] += (eb[0] - ea[0]) * w; if (w > .6 && k.ad !== 'at') ea[1] = eb[1]; }
    const insan = t.tip === 'insan', kusM = t.tip === 'kus', nisan = insan && (abs(u.nY) + abs(u.nE) > .004), basV = !kusM && (abs(u.bY) + abs(u.bE) > .004), b0 = insan ? 4 : t.bas ? t.bas[0] : -1, b1 = insan ? 5 : t.bas ? t.bas[1] : -1;
    for (let i = 0; i < m; i++) {
      const e = i * 4, p = eb_[i]; let x = qa[e], y = qa[e + 1], z = qa[e + 2], w = qa[e + 3]; const l = 1 / sqrt(x * x + y * y + z * z + w * w); x *= l; y *= l; z *= l; w *= l;
      if (p < 0) { GQ[e] = x; GQ[e + 1] = y; GQ[e + 2] = z; GQ[e + 3] = w; GP[i * 3] = J[i * 3] + ka[0] * t.kok; GP[i * 3 + 1] = J[i * 3 + 1] + ka[1] * t.kok; GP[i * 3 + 2] = J[i * 3 + 2] + ka[2] * t.kok; }
      else { const r = p * 4, a = GQ[r], b = GQ[r + 1], c = GQ[r + 2], d = GQ[r + 3], ox = of[i * 3], oy = of[i * 3 + 1], oz = of[i * 3 + 2], u1 = 2 * (b * oz - c * oy), v1 = 2 * (c * ox - a * oz), t1 = 2 * (a * oy - b * ox); GQ[e] = d * x + a * w + b * z - c * y; GQ[e + 1] = d * y - a * z + b * w + c * x; GQ[e + 2] = d * z + a * y - b * x + c * w; GQ[e + 3] = d * w - a * x - b * y - c * z; GP[i * 3] = GP[p * 3] + ox + d * u1 + b * t1 - c * v1; GP[i * 3 + 1] = GP[p * 3 + 1] + oy + d * v1 + c * u1 - a * t1; GP[i * 3 + 2] = GP[p * 3 + 2] + oz + d * t1 + a * v1 - b * u1; }
      if (nisan && i < 4) ekDon(e, u.nY * BEL[i], u.nE * BEL[i]); if (basV && (i === b0 || i === b1)) ekDon(e, u.bY * .5, u.bE * .5);
    }
    if (kusM) { /* yatış ve yunus bütün gövdeye */ for (let i = 0; i < m; i++) { yatir(i, u.nY, u.nE, J); } }
    if (n > m) ekler(u, t, m, n);
    // deri matrisleri
    let o = satir * KM * 12; for (let i = 0; i < n; i++, o += 12) { const e = i * 4, x = GQ[e], y = GQ[e + 1], z = GQ[e + 2], w = GQ[e + 3], a = i * 3, jx = J[a], jy = J[a + 1], jz = J[a + 2]; if (w > 8) { for (let q = 0; q < 12; q++) kemik[o + q] = 0; kemik[o + 3] = GP[0]; kemik[o + 7] = GP[1]; kemik[o + 11] = GP[2]; continue; } const m0 = 1 - 2 * (y * y + z * z), m1 = 2 * (x * y - z * w), m2 = 2 * (x * z + y * w), m3 = 2 * (x * y + z * w), m4 = 1 - 2 * (x * x + z * z), m5 = 2 * (y * z - x * w), m6 = 2 * (x * z - y * w), m7 = 2 * (y * z + x * w), m8 = 1 - 2 * (x * x + y * y); kemik[o] = m0; kemik[o + 1] = m1; kemik[o + 2] = m2; kemik[o + 3] = GP[a] - (m0 * jx + m1 * jy + m2 * jz); kemik[o + 4] = m3; kemik[o + 5] = m4; kemik[o + 6] = m5; kemik[o + 7] = GP[a + 1] - (m3 * jx + m4 * jy + m5 * jz); kemik[o + 8] = m6; kemik[o + 9] = m7; kemik[o + 10] = m8; kemik[o + 11] = GP[a + 2] - (m6 * jx + m7 * jy + m8 * jz); }
  };
  const yatir = (i, yat, yun, J) => { // z ekseninde yatış (sağa +), sonra x ekseninde yunus (yukarı +); dönme merkezi kök eklemi
    const cz = cos(yat * .5), sz = -sin(yat * .5), cx = cos(yun * .5), sx = sin(yun * .5), x = sx * cz, y = -sx * sz, z = cx * sz, w = cx * cz, e = i * 4, a = GQ[e], b = GQ[e + 1], c = GQ[e + 2], d = GQ[e + 3]; GQ[e] = w * a + x * d + y * c - z * b; GQ[e + 1] = w * b - x * c + y * d + z * a; GQ[e + 2] = w * c + x * b - y * a + z * d; GQ[e + 3] = w * d - x * a - y * b - z * c; const px = GP[i * 3] - J[0], py = GP[i * 3 + 1] - J[1], pz = GP[i * 3 + 2] - J[2], u = 2 * (y * pz - z * py), v = 2 * (z * px - x * pz), t = 2 * (x * py - y * px); GP[i * 3] = J[0] + px + w * u + y * t - z * v; GP[i * 3 + 1] = J[1] + py + w * v + z * u - x * t; GP[i * 3 + 2] = J[2] + pz + w * t + x * v - y * u; };
  const nokta = (kem, x, y, z, J, o, i) => { const e = kem * 4, a = GQ[e], b = GQ[e + 1], c = GQ[e + 2], d = GQ[e + 3], px = x - J[kem * 3], py = y - J[kem * 3 + 1], pz = z - J[kem * 3 + 2], u = 2 * (b * pz - c * py), v = 2 * (c * px - a * pz), t = 2 * (a * py - b * px); o[i] = GP[kem * 3] + px + d * u + b * t - c * v; o[i + 1] = GP[kem * 3 + 1] + py + d * v + c * u - a * t; o[i + 2] = GP[kem * 3 + 2] + pz + d * t + a * v - b * u; };
  const n1 = new Float32Array(3), n2 = new Float32Array(3), n3 = new Float32Array(3);
  // türün ek kemikleri: okçunun kirişi ve oku, mızrakçının mızrağı, yüzbaşının pelerini
  const ekler = (u, t, m, n) => {
    const J = t.J, Y = t.yer, ad = t.ek[0];
    if (ad === 'kiris') { const a = m * 3, L = 9, R = 13, e = m * 4, f = e + 4; nokta(L, J[a], J[a + 1], J[a + 2], J, n1, 0); nokta(R, Y.sag[0], Y.sag[1], Y.sag[2], J, n2, 0); const g = ea[0]; for (let i = 0; i < 3; i++) GP[a + i] = GP[a + 3 + i] = n1[i] + (n2[i] - n1[i]) * g; for (let i = 0; i < 4; i++) GQ[e + i] = GQ[L * 4 + i]; if (ea[1] < .5) { GQ[f + 3] = 9; return; }
      nokta(L, Y.kabza[0], Y.kabza[1], Y.kabza[2], J, n3, 0); aradaki(Y.okYon[0], Y.okYon[1], Y.okYon[2], n3[0] - GP[a], n3[1] - GP[a + 1], n3[2] - GP[a + 2], f); }
    else if (ad === 'mizrak') { const e = m * 4, R = 13; if (ea[1] < .5) { GQ[e + 3] = 9; return; } nokta(R, J[m * 3], J[m * 3 + 1], J[m * 3 + 2], J, n1, 0); for (let i = 0; i < 3; i++) GP[m * 3 + i] = n1[i]; for (let i = 0; i < 4; i++) GQ[e + i] = GQ[R * 4 + i]; }
    else if (ad === 'pelerin0') { // sırttan aşağı üç kemik: her biri u.pt[i] kadar geriye kalkar (adım içinde yaylanır); yatarken göğüsle gider
      const g = 3, ge = g * 4, x = GQ[ge], y = GQ[ge + 1], z = GQ[ge + 2], w = GQ[ge + 3], yw = atan2(2 * (w * y + x * z), 1 - 2 * (y * y + x * x)), ust = 1 - 2 * (x * x + z * z), dik = M.clamp((ust - .35) * 3, 0, 1); /* göğsün yalnız yönü (dik dururken) ya da tamamı (yatarken) */
      for (let i = 0; i < 3; i++) { const e = (m + i) * 4, a = (m + i) * 3, p = i ? m + i - 1 : g; nokta(p, J[a], J[a + 1], J[a + 2], J, n1, 0); GP[a] = n1[0]; GP[a + 1] = n1[1]; GP[a + 2] = n1[2]; const c = -u.pt[i] * .5 * dik, s = sin(c), cc = cos(c), sy = sin(yw * .5), cy = cos(yw * .5), s2 = u.pw[2] * .5 * (i + 1) / 3 * dik, qx = cy * s, qy = sy * cc, qz = -sy * s, qw = cy * cc; let X = qx, Y2 = qy, Z = qz, W = qw; { const cz = cos(s2), sz = sin(s2); X = qx * cz + qy * sz; Y2 = qy * cz - qx * sz; Z = qw * sz + qz * cz; W = qw * cz - qz * sz; } const d = X * x + Y2 * y + Z * z + W * w < 0 ? -dik : dik, v = 1 - dik; X = X * d + x * v; Y2 = Y2 * d + y * v; Z = Z * d + z * v; W = W * d + w * v; const l = 1 / sqrt(X * X + Y2 * Y2 + Z * Z + W * W); GQ[e] = X * l; GQ[e + 1] = Y2 * l; GQ[e + 2] = Z * l; GQ[e + 3] = W * l; } }
  };
  const aradaki = (ax, ay_, az, bx, by, bz, o) => { const la = 1 / sqrt(ax * ax + ay_ * ay_ + az * az), lb = 1 / sqrt(bx * bx + by * by + bz * bz + 1e-12); ax *= la; ay_ *= la; az *= la; bx *= lb; by *= lb; bz *= lb; let x = ay_ * bz - az * by, y = az * bx - ax * bz, z = ax * by - ay_ * bx, w = 1 + ax * bx + ay_ * by + az * bz; if (w < 1e-4) { x = 1; y = 0; z = 0; w = 0; } const l = 1 / sqrt(x * x + y * y + z * z + w * w); GQ[o] = x * l; GQ[o + 1] = y * l; GQ[o + 2] = z * l; GQ[o + 3] = w * l; };
  const pelerin = (u, dt) => { const R = KK.U.uRuzgar.value, s = sin(u.yon), c = cos(u.yon), arka = -(R.x * s - R.y * c) * R.z, h = u.mhiz * .13 + Math.max(0, arka) * .16, tt = u.tk * 3 + u.tohum * 20; for (let i = 0; i < 3; i++) { const hd = M.clamp(h * (1 + i * .28) + (.03 + h * .20) * sin(tt * (1.7 + i * .4) - i * 1.1), -.02, 1.35); u.pw[i === 2 ? 0 : i] += 0; const a = (hd - u.pt[i]) * (26 - i * 6) - pv[i + u.id * 3] * (5.2 - i * .9); pv[i + u.id * 3] += a * dt; u.pt[i] += pv[i + u.id * 3] * dt; if (u.pt[i] < -.04) { u.pt[i] = -.04; pv[i + u.id * 3] = 0; } } u.pw[2] = M.damp(u.pw[2], M.clamp(-(R.x * c + R.y * s) * R.z * .10 + M.angDiff(u.oyon, u.yon) * -2.5, -.35, .35), 4, dt); };
  const pv = new Float32Array(AZAMI * 3);
  K.uc = (id, out) => { const u = al(id); if (!u) return out; poz(u, SATIR - 1 < 0 ? 0 : gecici); const t = u.T, Y = t.yer; if (Y.okUcu && t.ad === 'okcu') { nokta(9, Y.kabza[0], Y.kabza[1], Y.kabza[2], t.J, n1, 0); } else if (t.tip === 'insan') nokta(13, (Y.sag || t.J.subarray(39, 42))[0], (Y.sag || t.J.subarray(39, 42))[1], (Y.sag || t.J.subarray(39, 42))[2], t.J, n1, 0); else { n1[0] = 0; n1[1] = t.boy * .8; n1[2] = 0; } yonel(u, 1); const x = n1[0] * u.olcek, y = n1[1] * u.olcek - (u.kl.ad === 'tut' ? .98 * u.olcek : 0), z = n1[2] * u.olcek, a = dq[0], b = dq[1], c = dq[2], d = dq[3], p = 2 * (b * z - c * y), q = 2 * (c * x - a * z), r = 2 * (a * y - b * x); out[0] = u.x + x + d * p + b * r - c * q; out[1] = u.y + y + d * q + c * p - a * r; out[2] = u.z + z + d * r + a * q - b * p; return out; };
  const gecici = SATIR - 1; // son satır hesap için ayrılır, hiç çizilmez
  // ---------------------------------------------------------------- çizim
  const dq = new Float32Array(4), pl = new Float32Array(24), mP = new T.Matrix4();
  const yonel = (u, a) => { if (u.tam) { let s = 0; for (let e = 0; e < 4; e++) s += u.oq[e] * u.q[e]; const w = s < 0 ? -a : a, v = 1 - a; let l = 0; for (let e = 0; e < 4; e++) { dq[e] = u.oq[e] * v + u.q[e] * w; l += dq[e] * dq[e]; } l = 1 / sqrt(l || 1); for (let e = 0; e < 4; e++) dq[e] *= l; } else { const y = u.oyon + M.angDiff(u.oyon, u.yon) * a; dq[0] = 0; dq[1] = -sin(y * .5); dq[2] = 0; dq[3] = cos(y * .5); } };
  const duzlem = kam => { kam.updateMatrixWorld(); const e = mP.multiplyMatrices(kam.projectionMatrix, kam.matrixWorldInverse).elements; for (let i = 0; i < 6; i++) { const s = i & 1 ? -1 : 1, r = i >> 1; let a = e[3] + s * e[r], b = e[7] + s * e[4 + r], c = e[11] + s * e[8 + r], d = e[15] + s * e[12 + r]; const l = 1 / sqrt(a * a + b * b + c * c); pl[i * 4] = a * l; pl[i * 4 + 1] = b * l; pl[i * 4 + 2] = c * l; pl[i * 4 + 3] = d * l; } };
  const icte = (x, y, z, r) => { for (let i = 0; i < 6; i++) { const o = i * 4; if (pl[o] * x + pl[o + 1] * y + pl[o + 2] * z + pl[o + 3] < -r) return false; } return true; };
  const yaz = (Y, u, x, y, z) => { if (Y.n >= Y.en) return; const a = Y.a, o = Y.n++ * EN; a[o] = x; a[o + 1] = y; a[o + 2] = z; a[o + 3] = u.olcek; a[o + 4] = dq[0]; a[o + 5] = dq[1]; a[o + 6] = dq[2]; a[o + 7] = dq[3]; a[o + 8] = u.r; a[o + 9] = u.g; a[o + 10] = u.b; a[o + 11] = u.satir; a[o + 12] = u.yanik; a[o + 13] = u.kor; a[o + 14] = u.tohum; a[o + 15] = u.havada ? .8 : Math.min(.55, u.mhiz * .07); };
  // hedefe dönme: gövde (yon) yavaşça, bel nişan alırken, baş her zaman
  const nisanAl = (u, dt) => {
    const t = u.T; if (t.tip === 'kus') return; const ad = u.kl.ad, nis = t.tip === 'insan' && (ad === 'nisan' || ad === 'at'), bakar = ad === 'dur' || ad === 'bak' || ad === 'kork' || ad === 'cevir' || nis; let nY = 0, nE = 0, bY = 0, bE = 0;
    if (u.hedefVar && u.canli && !u.havada && bakar) { const dx = u.hx - u.x, dy_ = u.hy - u.y - 1.45 * u.olcek, dz = u.hz - u.z, h = sqrt(dx * dx + dz * dz), yy = atan2(dx, -dz), el = atan2(dy_, h); if ((nis || ad === 'bak') && u.arac < 0) { const f = M.angDiff(u.yon, yy); if (abs(f) > .06) u.yon += M.clamp(f, -4.2 * dt, 4.2 * dt); } const f = M.angDiff(u.yon, yy); if (nis) { nY = M.clamp(f, -.9, .9); nE = M.clamp(el, -.75, 1.22) - (t.ad === 'okcu' ? 0 : .30); nE = t.ad === 'okcu' ? nE : nE * .7; } else if (ad === 'cevir') { bY = M.clamp(f, -.8, .8); bE = M.clamp(el, -.3, .7) * .7; } else { bY = M.clamp(f, -1.2, 1.2) * (abs(f) > 2.2 ? 0 : 1); bE = M.clamp(el - (ad === 'bak' ? .6 : 0), -.5, .8); if (ad === 'bak') { nY = bY * .3; nE = M.clamp(el - .5, -.4, .5) * .4; } } }
    const k = 1 - Math.exp(-9 * dt); u.nY += (nY - u.nY) * k; u.nE += (nE - u.nE) * k; u.bY += (bY - u.bY) * k; u.bE += (bE - u.bE) * k; };
  let ilkSatir = SATIR, sonSatir = -1;
  const ciz = (kam, a, dt) => {
    if (!K.hazir || kareNo === KK.Ana.kareNo) return; kareNo = KK.Ana.kareNo; alevli = 0; ay = K.AYAR[KK.Kalite ? KK.Kalite.duzey : 2] || K.AYAR[2]; if (KK.Arac && KK.Arac.guncelle) KK.Arac.guncelle(kam, a, dt); duzlem(kam); ilkSatir = SATIR; sonSatir = -1;
    for (const ad in turler) { const t = turler[ad]; for (let i = 0; i < t.lod.length; i++) t.lod[i].n = 0; if (t.golge) t.golge.n = 0; if (t.ayna) t.ayna.n = 0; }
    const g = kam.position, zum = Math.tan(kam.fov * PI / 360) / .445, G = KK.U.uG0M.value.elements, golge = KK.C.sahne.golge && KK.U.uGolge.value.x > .5; let ng = 0, na = 0, gor = 0;
    for (let i = 0; i < son; i++) {
      const u = U[i]; if (!u.var) continue; if (u.arac >= 0) { const o3 = u.oq; tasi(u); u.ox = u.x; u.oy = u.y; u.oz = u.z; o3.set(u.q); if (!u.var) continue; if (u.kl.ad === 'kurek' && KK.Arac.kurekFaz) { const f = KK.Arac.kurekFaz(u.arac); if (f >= 0) u.tk = f * u.kl.sure; } } if (u.hedefVar || abs(u.nE) + abs(u.nY) + abs(u.bE) + abs(u.bY) > .003) nisanAl(u, dt);
      const x = u.ox + (u.x - u.ox) * a, z = u.oz + (u.z - u.oz) * a, t = u.T, d = Math.hypot(x - g.x, u.y - g.y, z - g.z) * zum; let y = u.oy + (u.y - u.oy) * a; const uz = t.tip === 'insan' ? ay.uzak : ay.uzak * (t.tip === 'kus' ? 1.1 : 1.35), r = t.r * u.olcek, ic = d < uz && icte(x, y + t.boy * .5, z, r);
      let gl = false; if (golge && t.golge && ng < ay.golge && d < 120) { const cx = G[0] * x + G[4] * (y + .9) + G[8] * z + G[12], cy = G[1] * x + G[5] * (y + .9) + G[9] * z + G[13], cz = G[2] * x + G[6] * (y + .9) + G[10] * z + G[14]; gl = cx > -.02 && cx < 1.02 && cy > -.02 && cy < 1.02 && cz > 0 && cz < 1; }
      if (!ic && !gl) { satirBirak(u); u.lod = -1; continue; } if (u.satir < 0) { if (bosSatir.length < 2) continue; u.satir = bosSatir.pop(); if (u.satir === gecici) { bosSatir.unshift(u.satir); u.satir = bosSatir.pop(); } u.bek = 0; }
      // ayrıntı düzeyi: sınırda titremesin diye %8 pay
      const L = t.lod.length - 1, k0 = u.lod === 0 ? 1.08 : 1, k1 = u.lod >= 0 && u.lod <= 1 ? 1.08 : 1, s = u.olcek * t.boy / 1.76, l = Math.min(L, d < ay.l0 * k0 * s ? 0 : d < ay.l1 * k1 * s ? 1 : 2); u.lod = l; if (t.ek.length && t.ek[0] === 'pelerin0') pelerin(u, Math.min(dt, .05));
      u.bek -= dt; if (u.bek <= 0 || dt === 0) { u.bek = l === 0 ? 0 : l === 1 ? .015 : d < 160 ? .031 : .064; poz(u, u.satir); if (u.satir < ilkSatir) ilkSatir = u.satir; if (u.satir > sonSatir) sonSatir = u.satir; }
      yonel(u, a); if (u.kl.ad === 'tut') { /* yer = gövdenin ortası */ const h = .98 * u.olcek * (t.boy / 1.76), qx = dq[0], qy = dq[1], qz = dq[2], qw = dq[3]; gx_ = x - h * 2 * (qx * qy - qz * qw); y -= h * (1 - 2 * (qx * qx + qz * qz)); gz_ = z - h * 2 * (qy * qz + qx * qw); } else if (u.havada) { /* gövde ortası çevresinde döner */ const h = .95 * u.olcek * (t.boy / 1.76), qx = dq[0], qy = dq[1], qz = dq[2], qw = dq[3]; gx_ = x - h * 2 * (qx * qy - qz * qw); y += h - h * (1 - 2 * (qx * qx + qz * qz)); gz_ = z - h * 2 * (qy * qz + qx * qw); } else { gx_ = x; gz_ = z; }
      if (ic) { gor++; yaz(t.lod[l], u, gx_, y, gz_); if (t.ayna && na < ay.ayna && y < 45 && d < 230 && t.ayna.n < t.ayna.en) { na++; yaz(t.ayna, u, gx_, y, gz_); } } if (gl) { ng++; yaz(t.golge, u, gx_, y, gz_); }
    }
    for (const ad in turler) { const t = turler[ad]; for (let i = 0; i < t.lod.length; i++) gonder(t.lod[i]); if (t.golge) gonder(t.golge); if (t.ayna) gonder(t.ayna); }
    if (sonSatir >= ilkSatir) yukleSatir(); K.gorunen = gor;
  };
  let gx_ = 0, gz_ = 0;
  // yalnız değişen satır aralığını tek seferde gönder
  const yukleSatir = () => { const r = KK.C.r, g = r.getContext(), p = r.properties.get(doku); if (!p.__webglTexture) { doku.needsUpdate = true; return; } const s = r.state; s.bindTexture(g.TEXTURE_2D, p.__webglTexture); s.pixelStorei(g.UNPACK_FLIP_Y_WEBGL, false); s.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); s.pixelStorei(g.UNPACK_ALIGNMENT, 4); s.pixelStorei(g.UNPACK_ROW_LENGTH, 0); s.pixelStorei(g.UNPACK_SKIP_PIXELS, 0); s.pixelStorei(g.UNPACK_SKIP_ROWS, 0); g.texSubImage2D(g.TEXTURE_2D, 0, 0, ilkSatir, KM * 3, sonSatir - ilkSatir + 1, g.RGBA, g.FLOAT, kemik, ilkSatir * KM * 12); };
  K.guncelle = kam => { if (K.hazir) ciz(kam || KK.C.kam, 1, 0); };
  K._ = { U, turler, kemik }; // denemeler için
})(window.KK);
