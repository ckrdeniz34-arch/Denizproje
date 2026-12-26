/* Ejderhaların çizimi: gövde ve kanat ağları (veri/ejder_govde.kkv, ejder_kanat.kkv, dokuları), bütün ejderhalar için tek kemik dokusu, deri, zar, göz, kor, ıslaklık, yara.
   await KK.Ejder.yukle([ilk renk])   e = KK.Ejder.olustur({ renk: 'kizil', olcek: 1, hareket: {}, yavru: false, lod: sabit düzey ya da boş })
     renk: E.RENK tablosundan ('kizil' 'zumrut' 'altin' 'buz' 'gece' 'kara'); dokusu inmemişse iner, inene kadar kızılın boyanmışı görünür. Önceden indirmek için: await KK.Ejder.renkYukle(renk, yavru)
   e.p, e.q (THREE: ağırlık merkezi, gövde duruşu: dönüş sırası yön, yunus, yatış)   e.d hareket girdisi (EJDER.md 5; e.d.yatis, e.q ile aynı yatış olmalı)
   e.adim(dt) 60 Hz: hareket modülü, dünya matrisi, ağız, kor, ıslaklık      e.ciz(a) her karede: iki adımın arası      e.koy() yer birden değişti (doğuş, kesme): iz bırakma
   e.kemik(ad, out) kemiğin dünyadaki yeri      e.agiz { p, y } ağzın yeri ve yönü      e.tutma: pençelerin arası (dünya)      e.h hareket modülü      e.olay = (ad, guc) => {} 'cirp' 'kapan' 'pence'...
   e.gorunur (true/false) ya da e.gor(v)      e.renk      e.olcek      e.taban: tünekte ağırlık merkezinin yerden yüksekliği (m)      e.sil()
   Yeni gövde (aynı iskelet, başka ağ): E.MODEL'e satır, E.RENK'te model: 'adı'
   Dışarıdan yazılabilen 0-1 değerler (kendiliğinden de işler): e.isi göğüs koru, e.islak, e.hasar yara ve is, e.flas vuruş parlaması, e.kul kül olup dağılma (ölüm) */
(function (KK) {
  'use strict';
  const T = THREE, M = KK.M, E = KK.Ejder = { liste: [], hazir: false }, u = v => ({ value: v }), clamp = M.clamp, smooth = M.smooth, exp = Math.exp, max = Math.max, min = Math.min;

  /* ---------------- ayarlar ---------------- */
  // görüntü düzeyi [D, O, Y]. dok: doku boyu çarpanı [renk, yön, ek] (en üst düzeyde hepsi 96 MB); ince: yakında ince pul ayrıntısı; esik: ayrıntı düzeyinin değiştiği piksel boyu (metre / ölçek); en: en ayrıntılı düzey; ayna, golge: oradaki düzey en az bu
  E.AYAR = [{ dok: [.5, .5, .25], ince: 0, esik: [.024, .16, .5], en: 0, ayna: 2, golge: 2 }, { dok: [1, .5, .5], ince: 1, esik: [.08, .22, .62], en: 0, ayna: 2, golge: 1 }, { dok: [1, 1, .5], ince: 1, esik: [.105, .28, .75], en: 0, ayna: 1, golge: 1 }];
  E.TON_Y = [1.12, .84, .60]; // yavru derisi açık ve yumuşak
  E.ESIK_Y = [.034, .078, .30]; // yavrularınki: on metrede 2,5 - 5 bin üçgen
  // ağ takımları (aynı iskelet). Dosyalar: veri/<govde>.kkv, <kanat>.kkv, <..>_renk _normal _ek .png
  E.MODEL = { ejder: { govde: 'ejder_govde', kanat: 'ejder_kanat', yavru: 'ejder_yavru' } };
  // uçuşta bacaklar: kamera hep arkada, ayaklar kuyruk dibinin yanına uzanır, ön bacaklar göğse toplanır. Hareket modülünün poz tablosuna (21-ejder-hareket.js, AYAR.on / AYAR.ar) ilk ejderhadan önce yazılır; fren, kapma, su, tünek pozları olduğu gibi kalır
  E.BACAK = { ar: { seyir: [-80, 5, 30, -72, 46, 0], hizli: [-84, 3, 30, -80, 50, -4] }, on: { seyir: [-44, 0, 104, -124, 52, 0], hizli: [-46, -1, 106, -124, 54, -4] } }; let bacakli = false;
  const bacakYaz = () => { if (bacakli) return; bacakli = true; const A = KK.EjderHareket.AYAR; if (A) for (const a in E.BACAK) if (A[a]) Object.assign(A[a], E.BACAK[a]); };
  const ayar = () => E.AYAR[KK.Kalite ? KK.Kalite.duzey : 2] || E.AYAR[2];
  // ek: dokuların adındaki ek; boya: dokusu yokken kızılın üstüne uygulanan renk dönüşümü (satır satır 3x3); iris; kor: içindeki ateşin rengi; gecir: zarın geçirdiği ışığın rengi; damar: zarda yanan damarlar (0-1); koz: göğsünde ve boynunda hiç sönmeyen kor (0-1); ton: gövde dokusunun [parlaklığı, doygunluğu, dolgu ışığı]; parla: sırtın yanardöner parlaması; deri: gövde dokusunda böğrün ve sırtın ortalama rengi (atolye/ejder/oyun/renkolc.py), kanat kökü buna karışır
  E.RENK = {
    kizil: { ek: '', deri: [[.1017, .0075, .0057], [.0558, .0069, .0057]], ton: [.76, .84, .50], iris: [1, .47, .06], kor: [1, .27, .035], gecir: [1, .30, .055], damar: 0, parla: [0, 0, 0] },
    zumrut: { ek: '_zumrut', deri: [[.011, .045, .025], [.0074, .023, .0148]], boya: [.10, .30, 0, .42, .75, .2, .16, .35, .3], iris: [1, .72, .10], kor: [1, .34, .05], gecir: [.62, .80, .10], damar: 0, parla: [.01, .04, .02] },
    altin: { ek: '_altin', deri: [[.1802, .0847, .0173], [.0833, .039, .0103]], boya: [.95, .55, 0, .52, .55, 0, .10, .2, .2], iris: [.95, .38, .05], kor: [1, .36, .05], gecir: [1, .52, .10], damar: 0, parla: [.03, .024, .006] },
    buz: { ek: '_buz', deri: [[.0591, .0984, .1513], [.0264, .0457, .0743]], boya: [.22, .45, .3, .38, .62, .4, .55, .7, .6], iris: [.45, .85, 1], kor: [1, .42, .12], gecir: [.55, .80, 1], damar: 0, parla: [.02, .04, .07] },
    gece: { ek: '_gece', deri: [[.0075, .0083, .0158], [.0056, .0062, .0104]], boya: [.10, .2, .1, .07, .2, .1, .14, .2, .25], iris: [.80, .35, 1], kor: [1, .25, .06], gecir: [.58, .05, .10], damar: 0, parla: [.03, .02, .08] },
    kara: { ek: '_kara', deri: [[.0121, .0112, .0113], [.0076, .0071, .0072]], boya: [.09, .16, .1, .07, .16, .1, .06, .16, .1], iris: [1, .25, .02], kor: [1, .20, .02], gecir: [.55, .12, .04], damar: .8, koz: .42, parla: [0, 0, 0] }
  };

  /* ---------------- kemik dokusu ----------------
     her ejderhaya bir satır: 88 kemik x 3 nokta (gövde uzayında 3x4 deri matrisi), 3 nokta dünya matrisi, sonra değerler. Dokunun üst yarısı bu kare, alt yarısı geçen kare; her karede yer değiştirirler (hız geçişi geçen kareyi okur) */
  const KAP = 16, NK = 88, DUN = NK * 3, DEG = DUN + 3, EN = DEG + 5, uKem = u(null), uSat = u(new T.Vector2(0, KAP)), uDet = u(null), uDetA = u(new T.Vector4(22, 1, 0, 0));
  // değerler (dört sayılık noktalar): 0 kor, kor dalgasının yeri, ıslaklık, yara   1 vuruş, kül, göz ışıması, gözbebeği   2 titreme evresi 1, 2, titreme gücü, tünek   3 zar yükü sağ, sol, ağız, soluk   4 ölçek, yavru, su akıntısının evresi, -
  let isk = null, NO = null, SOL = 32, kemT = null, yuk = null, tek = 0;

  /* ---------------- gölgelendiriciler ---------------- */
  const KOSE = `in vec4 poz, nor, teg, ka; in uvec4 kb; in vec2 uv, aE; uniform highp sampler2D uKem; uniform vec3 uKA, uKB; uniform vec2 uSat;
#ifdef KANAT
in vec4 sk;
#endif
vec4 kn(int x, int y){ return texelFetch(uKem, ivec2(x, y), 0); }
#define DEG(i, y) kn(${DEG} + i, y)
void deri(int y, out vec4 a, out vec4 b, out vec4 c){ ivec4 k = ivec4(kb);
#ifdef KANAT
  if (aE.y < 0.) k += ivec4(greaterThan(k, ivec4(23))) * SOL;
#endif
  k *= 3; a = kn(k.x, y) * ka.x; b = kn(k.x + 1, y) * ka.x; c = kn(k.x + 2, y) * ka.x;
  if (ka.y > 0.) { a += kn(k.y, y) * ka.y; b += kn(k.y + 1, y) * ka.y; c += kn(k.y + 2, y) * ka.y; }
  if (ka.z > 0.) { a += kn(k.z, y) * ka.z; b += kn(k.z + 1, y) * ka.z; c += kn(k.z + 2, y) * ka.z; }
  if (ka.w > 0.) { a += kn(k.w, y) * ka.w; b += kn(k.w + 1, y) * ka.w; c += kn(k.w + 2, y) * ka.w; } }
/* köşenin dinlenme yeri. Zar: sis (gergin orta) hava yüküyle kabarır, titre (arka kenar) hızla çırpınır; eğim yüzey yönüne de geçer */
vec3 dinlenme(int y, out vec3 n, out vec3 t){ vec3 p = uKA + uKB * (poz.xyz * .5 + .5); n = nor.xyz; t = teg.xyz;
#ifdef KANAT
  if (sk.x + sk.y > 0.) { vec4 e = DEG(2, y); vec2 k = DEG(3, y).xy; float yu = aE.y > 0. ? k.x : k.y, ka2 = clamp(yu - .8, -2.2, 3.2) * .085 * (1. - e.w), w = sk.y * sk.y * e.z, f1 = e.x + p.x * 1.9 - p.z * 1.4, f2 = e.y + p.x * 2.6 + p.z * 1.5;
    p += n * (sk.x * ka2 + w * (sin(f1) + .55 * sin(f2))); vec2 g = sk.zw * 2. * ka2 + w * (cos(f1) * vec2(1.9, -1.4) + .55 * cos(f2) * vec2(2.6, 1.5)); vec3 s = vec3(g.x, 0., g.y); n = normalize(n - (s - n * dot(s, n))); }
#endif
#ifndef KANAT
#endif
  if (aE.y < 0.) { p.x = -p.x; n.x = -n.x; t.x = -t.x; } return p; }
/* deri önce gövde uzayında kurulur ve ağırlık toplamına bölünür: bayt ağırlıkların toplamı tam 1 değildir, dünya ötelemesiyle çarpılırsa haritanın kenarında metrelerce kayar */
vec3 govdede(vec3 p, vec4 a, vec4 b, vec4 c){ vec4 P = vec4(p, 1.); return vec3(dot(a, P), dot(b, P), dot(c, P)) / dot(ka, vec4(1.)); }
vec3 dunyada(int y, vec3 q){ vec4 P = vec4(q, 1.); return vec3(dot(kn(${DUN}, y), P), dot(kn(${DUN + 1}, y), P), dot(kn(${DUN + 2}, y), P)); }
vec3 yerBul(int y){ vec3 n, t; vec4 a, b, c; deri(y, a, b, c); vec3 p = dinlenme(y, n, t); return dunyada(y, govdede(p, a, b, c)); }
`;
  const VS = KOSE + `out vec3 vP, vN, vT, vR; out vec4 vM; out vec2 vUv; out vec3 vZ; flat out vec4 vA, vB, vC; flat out vec2 vD; /* flat: yalnız ejderha başına sabit değerler */
void main(){ int y = int(aE.x + uSat.x); vec3 n, t; vec4 a, b, c; deri(y, a, b, c); vec3 p = dinlenme(y, n, t); vP = dunyada(y, govdede(p, a, b, c)); vA = DEG(0, y); vB = DEG(1, y); vC = DEG(4, y); vD = vec2(aE.y, DEG(3, y).z); float bo = floor(poz.w * 32767. + .5); vM = vec4(bo > 7.5, bo > 1.5 && bo < 5.5, bo > 5.5 && bo < 6.5, bo > 6.5 && bo < 7.5);
#ifdef KANAT
  vM = vec4(bo, nor.y, max(teg.w, 0.), 0.);
#endif
 
  vec3 g0 = kn(${DUN}, y).xyz, g1 = kn(${DUN + 1}, y).xyz, g2 = kn(${DUN + 2}, y).xyz; vec3 q = vec3(dot(a.xyz, n), dot(b.xyz, n), dot(c.xyz, n)); vN = vec3(dot(g0, q), dot(g1, q), dot(g2, q)); q = vec3(dot(a.xyz, t), dot(b.xyz, t), dot(c.xyz, t)); vT = vec3(dot(g0, q), dot(g1, q), dot(g2, q));
  vR = p; vUv = uv; vZ = vec3((nor.w < 0. ? -1. : 1.) * sign(aE.y), float(bo > 2.5 && bo < 3.5) - float(bo > 1.5 && bo < 2.5), nor.y); gl_Position = uGP * vec4(vP, 1.); }`;
  const GVS = KOSE + 'void main(){ gl_Position = uGP * vec4(yerBul(int(aE.x + uSat.x)), 1.); }';
  const HVS = KOSE + 'void main(){ hizYaz(yerBul(int(aE.x + uSat.x)), yerBul(int(aE.x + uSat.y))); }';

  // parça aşamasının ortak başı: yüzey yönü, kor rengi
  const PAR = `in vec3 vP, vN, vT, vR; in vec4 vM; in vec2 vUv; in vec3 vZ; flat in vec4 vA, vB, vC; flat in vec2 vD; /* vM bölge payları: karın levhası, sert parça, ağız içi, göz (kanatta: zar, dinlenmede yukarı bakış, gövdeye yakınlık); vZ: teğet işareti, sırt dikeni (+) ya da boynuz (-), dinlenmede yukarı bakış */ uniform sampler2D uRenkD, uNorD, uEkD, uDet; uniform vec4 uDetA; uniform mat3 uBoya; uniform vec3 uIris, uKorR, uGecR, uParla; uniform vec3 uDeri[2]; uniform float uDamar; uniform vec3 uTon;
/* dokunun rengi: doygunluk (y), parlaklık (x). Böğrün parlaklığına (uDeri[0]) göre karşıtlık: sırt ve pul araları koyulaşır, karın açık kalır; uzakta pullar tek renge erimesin */
vec3 tonla(vec3 c, float ust){ const vec3 L = vec3(.30, .59, .11); float b = dot(c, L); c = max(mix(vec3(b), c, uTon.y), 0.) * uTon.x; return c * pow(clamp(b / max(dot(uDeri[0], L), .004), .12, ust), .38); }
/* tam güneşteki deri oyuncak gibi parlamasın: aydınlık kısım koyulur, biraz solar. uzk: bir noktaya kaç santim düştüğü; pul araları seçilmeyecek kadar uzakta ortalama renk açılır, bu payla yakındaki koyu kan kızılına döner. Doygun renkte güçlü, altın ve buzda az */
vec3 derinlestir(vec3 l, float uzk){ float m = max(l.r, max(l.g, l.b)), d = 1. - min(l.r, min(l.g, l.b)) / max(m, .001), k = smoothstep(.12, .80, m) * mix(.30, 1., d); return mix(l, vec3(dot(l, vec3(.30, .59, .11))), .10 * k) * (1. - mix(.16, .44, uzk) * k) * vec3(1., 1. - .14 * k, 1.); }
/* 1'den 0'a iner: x, b'de 1, a'da 0 (a > b). smoothstep'e kenarları ters vermek tanımsızdır */
float inis(float a, float b, float x){ return 1. - smoothstep(b, a, x); }
vec3 renkYonu(vec3 c){ return c / max(max(c.r, max(c.g, c.b)), .004); }
/* isikla'nın (11-gl.js) deri için olanı: karşıdan (f0) ve yalayarak (f90) yansıma payı ayrı verilir. Koyu pul tam yansımayla kurşuni, yalayan alçak güneşte bej olur; canlı derinin kenarı kendi renginde parlar */
vec3 isikDeri(Yuzey y, float g, vec3 f0, vec3 f90){
  float a = max(y.puruz * y.puruz, .008), nv = max(dot(y.N, y.V), 1e-3), nl = dot(y.N, uGunYon); vec3 c = vec3(0.);
  if (g > .002) { vec3 h = normalize(y.V + uGunYon); float l = max(nl, 0.), nh = max(dot(y.N, h), 0.), vh = clamp(dot(y.V, h), 0., 1.), k5 = pow(1. - vh, 5.); c += uGunRenk * g * l * (y.renk / PI + (f0 + (f90 - f0) * k5) * min(ggx(nh, a) * smith(nv, max(l, 1e-3), a), 40.)); if (y.gecir > 0.) c += uGunRenk * g * y.gecRenk * y.gecir * (max(-nl, 0.) * .75 + .25 * max(dot(-y.V, uGunYon), 0.)) / PI; }
  vec3 r = reflect(-y.V, y.N); vec2 ab = vec2(-1.04, 1.04) * (min((1. - y.puruz) * (1. - y.puruz), exp2(-9.28 * nv)) * (1. - y.puruz) + (y.puruz * -.0275 + .0425)) + vec2(y.puruz * -.572 + 1.04, y.puruz * .022 - .04);
  c += y.renk * ortam(y.N) * oyukRenk(y.ao, y.renk); if (y.gecir > 0.) c += y.gecRenk * ortam(-y.N) * y.gecir * y.ao; c += yansi(r, y.puruz) * (f0 * ab.x + ab.y * f90) * y.ao * y.ao;
  for (int i = 0; i < 4; i++) { vec4 q = uAtes[i]; if (q.w <= 0.) continue; vec3 L = q.xyz - y.P; float d2 = dot(L, L), k = max(1. - d2 / (q.w * q.w), 0.); if (k <= 0.) continue; L *= inversesqrt(d2 + .01); vec3 h = normalize(y.V + L); float l = max(dot(y.N, L), 0.); c += uAtesR[i] * (k * k / (1. + d2 * .012)) * ((y.renk * (l * .8 + .2) + y.gecRenk * y.gecir * max(-dot(y.N, L), 0.)) / PI + f0 * l * min(ggx(max(dot(y.N, h), 0.), a) * .25, 6.)); }
  if (uSuIsik.x > 0.) c += uGunRenk * suIsigi(y.P, y.N, y.gecir) * (y.renk + y.gecRenk * (y.gecir * .5)) * (y.ao / PI);
  if (uSimsek.w > 0.) c += y.renk * uSimsek.rgb * uSimsek.w * max(dot(y.N, normalize(vec3(.3, 1., .2))) * .6 + .4, 0.) * y.ao; return c; }
/* kahraman ışığı: göz tarafından gelen yumuşak gök payı; gölgede gövde kapkara bir leke olmasın */
vec3 dolgu(vec3 c, vec3 N, vec3 V, float ao){ return c * max(ortam(normalize(V + N * .7 + vec3(0., .25, 0.))), vec3(.15, .135, .13)) * (uTon.z * ao * (.35 + .65 * max(dot(N, V), 0.))); }
/* sıcaklıktan ışık: sönük kızıl -> turuncu -> sarı */
vec3 korIsik(float k){ k = max(k, 0.); return uKorR * vec3(1., .35 + 1.1 * k, .2 + 1.6 * k * k) * (k * k * 13. + k * 1.2); }
#ifdef ERI
/* ayrıntı düzeyi değişirken iki ağ tamamlayan noktalarla iç içe çizilir (vD.x: 2 + pay gelen, 4 + pay giden); kül: gürültüyle yanarak dağılır. Dönen: yanan kenarın gücü */
float eri(){ float a = abs(vD.x); if (a > 1.5) { float n = pikselGur(); if (a > 3.5 ? n < a - 4. : n >= a - 2.) discard; } if (vB.y <= 0.) return 0.; float n = texture(uDet, vR.zy * .19 + vR.x * .13).w * .72 + texture(uDet, vR.yz * .83 + vR.x * .4).w * .28, k = vB.y * 1.2 - .1; if (n < k) discard; return inis(k + .055, k, n) + .16 * inis(k + .22, k, n); }
#endif
vec3 yuzYon(vec2 nx, vec3 N, float guc){ vec3 Ty = vT - N * dot(vT, N); float l = dot(Ty, Ty); if (l < 1e-8) return N; Ty *= inversesqrt(l); vec3 B = cross(N, Ty) * sign(vZ.x); nx *= guc; return normalize(Ty * nx.x + B * nx.y + N * sqrt(max(1. - dot(nx, nx), .04))); }
`;
  // gövde: pul, boynuz, diken, diş, pençe, ağız içi, göz, karın levhası
  const GFS = PAR + `
vec3 gozCiz(vec3 V, float g, float uz){ /* merkez iskeletten, bakış ekseni yontudan; iris 42 derece, gözbebeği dikey yarık */
  float s = sign(vR.x); vec3 d = normalize(vR - vec3(.27 * s, 2.06, -6.78)), a = vec3(.799 * s, .060, -.599), N = normalize(vN), yan = normalize(cross(vec3(0., 1., 0.), a)), yuk = cross(a, yan); vec2 p = vec2(dot(d, yan), dot(d, yuk)); float on = step(0., dot(d, a)), r = length(p), an = atan(p.y, p.x + 1e-5), pr = .004 + uz * uEkran.z / .085;
  float w = mix(.035, .40, vB.w) * max(1. - p.y * p.y / .42, 0.) + .008, b = inis(w + .02 + pr, max(w - .02 - pr, 0.), abs(p.x)) * inis(.70, .60, abs(p.y)) * on, ir = inis(.71 + pr, .64 - pr, r) * on;
  float tel = .66 + .42 * gurultu(vec2(an * 8., r * 3.)) + .30 * (gurultu(vec2(an * 26., r * 7. + 9.)) - .4), hq = (abs(p.x) - w) * 9., ha = exp(-hq * hq); vec3 ic = uIris * vec3(1., 1.18, 1.4), ds = uIris * vec3(.62, .40, .25), c = mix(ic, ds, smoothstep(.10, .50, r)) * tel * .40; c += ic * ha * .30; c = mix(c, uIris * vec3(.10, .06, .05), smoothstep(.55, .70, r)); c = mix(vec3(.075, .035, .025), c, ir); c *= 1. - b * .985; float gk = mix(.22, 1., inis(.40, .02, p.y)) * mix(.55, 1., smoothstep(-.42, -.24, p.y)); c *= gk; /* kapakların gölgesi */
  Yuzey y = yuzey(vP, N, c, .13); y.ao = .8; vec3 l = isikla(y, g) + c * ortam(normalize(V + vec3(0., .3, 0.))) * .28, R = reflect(-V, N); float gy = max(dot(R, uGunYon), 0.); l += yansi(R, .04) * .055 + uGunRenk * (pow(gy, 260.) * 1.4 + pow(gy, 26.) * .02) * (.12 + .88 * g);
  return l + (ic * tel * (1. - smoothstep(.10, .62, r) * .7) + ic * ha * .6) * ir * (1. - b) * mix(.4, 1., gk) * (vB.z * .75 + vA.x * .35); }
void main(){
#ifdef ERI
  float er = eri();
#endif
  vec3 V = uGoz - vP; float uz = length(V); V /= uz; vec3 N0 = normalize(vN); float g = gunes(vP + uGunYon * .05, N0);
  if (vM.w > .5) { oRenk = cik(sis(gozCiz(V, g, uz), vP)); return; }
  vec3 nt = texture(uNorD, vUv).xyz, ek = texture(uEkD, vUv).rgb, c = tonla(max(uBoya * texture(uRenkD, vUv).rgb, 0.), mix(1.12, 2.2, vM.x)); vec2 nx = nt.xy * 2. - 1.; float oy = nt.z, pz = ek.r, ao = ek.g, isiM = ek.b, sert = vM.y, agiz = vM.z, kar = vM.x;
  /* sırt, böğür, karın ayrılsın: sırta doğru o rengin kendi sırt tonuna koyulur (dokuda zaten koyu olan yer değişmez), böğürde geniş, yumuşak lekeler */
  float etli = (1. - sert) * (1. - agiz) * (1. - kar), lk = texture(uDet, vR.zy * .115 + vR.x * vec2(.07, .05)).w, sirt = smoothstep(.15, .90, vZ.z + (lk - .5) * .7); { const vec3 L = vec3(.30, .59, .11); float w = clamp(dot(c, L) / max(dot(uDeri[0], L), .004) * 1.3 - .3, 0., 1.); c *= mix(vec3(1.), uDeri[1] / max(uDeri[0], .004), sirt * w * etli * .72) * mix(1., mix(.72, 1.18, smoothstep(.30, .68, lk)), etli); }
  /* ince pul: yalnız yakında */
  float ya = uDetA.y * inis(13., 4., uz / vC.x) * (1. - sert) * (1. - agiz); vec4 gu = vA.x + vA.w > .004 ? texture(uDet, vR.zy * .37 + vR.x * .21) : vec4(.5); if (ya > .01) { vec4 d = texture(uDet, vUv * uDetA.x); nx += (d.xy * 2. - 1.) * ya * .8; oy *= mix(1., .55 + .45 * d.z, ya); }
  float isl = vA.z, yr = vA.w; nx *= 1. - .35 * isl;
  /* yara: is ve kesik; kenarı kor */
  float iz = 0.; if (yr > .02) { float n = gu.w * .62 + texture(uDet, vR.zy * .11 + vR.x * .07).w * .5; iz = smoothstep(.98 - yr * .55, 1.04 - yr * .42, n + .12 * (1. - oy)); c = mix(c, vec3(.012, .010, .010), iz * .85); pz = mix(pz, .92, iz); }
  /* ıslak: su oyukları doldurur, koyultur, cilalar; damarlar halinde aşağı ve kuyruğa doğru akar */
  if (isl > .02) { float ak = texture(uDet, vec2(vR.y * .9 + vR.x * .8, vR.z * .16 - vR.y * .30 - vC.z)).w, su = isl * smoothstep(.25, .75, isl * 1.1 + ak * .5 - .2); c *= 1. - .42 * su; pz = mix(pz, mix(.30, .12, ak), su * .85); ao = mix(ao, 1., .15 * su); }
  vec3 N = yuzYon(nx, N0, 1.32 - .1 * kar); pz = clamp(pz * mix(1.12, mix(.62, 1.15, max(vZ.y, 0.)), oy), .10, 1.); /* sırt dikenleri mattır: arkadan bakınca altın ip gibi parlamasın */ ao *= mix(.45, 1., oy); c *= mix(.58, 1., smoothstep(.10, .80, oy));
  Yuzey y = yuzey(vP, N, c, pz); y.ao = ao; float byn = max(-vZ.y, 0.); if (byn > 0.) { float dip = inis(-4.75, -6.05, vR.z) * byn; c = mix(c, c * 1.5 + vec3(.115, .080, .050), dip); c = mix(c, c * .55, byn * smoothstep(-5.5, -4.8, vR.z)); y.renk = c; }
  float ince = max(vZ.y, 0.) * .35 + agiz * .5 + byn * .10; if (ince > 0.) { y.gecir = ince; y.gecRenk = c * vec3(1.6, .5, .25) + vec3(.05, .004, .001) * agiz; }
  float dk = 1. - max(sert, agiz); vec3 f0 = mix(vec3(.045), .050 * mix(.25, 1., oy) + .05 * c, dk), f90 = mix(vec3(.72), mix(vec3(.16), renkYonu(c) * .62, .78), dk), l = isikDeri(y, g, f0, f90) + dolgu(c, N, V, ao); l = mix(l, derinlestir(l, smoothstep(.004, .022, uz * uEkran.z / vC.x)), dk);
  /* derinin içinde yayılan ışık: gölge sınırında kan rengi sıcaklık */
  float nl = dot(N0, uGunYon), bant = smoothstep(-.34, .06, nl) * inis(.62, .05, nl); l += uGunRenk * g * bant * (1. - sert) * c * vec3(1.25, .24, .10) * .12 * ao;
  /* güneşe karşı kenar: pulların tozlu tüyü ışığı tutar */
  float nv = clamp(dot(N, V), 0., 1.), kn = pow(1. - nv, 3.5); l += uGunRenk * g * kn * max(dot(-V, uGunYon) * .6 + .4, 0.) * smoothstep(-.12, .22, nl) * (c * 1.6 + vec3(.010, .004, .002)) * ao;
  l += uParla * (kn + .10 * nv) * ortam(N) * ao * (1. - sert) * 3.;
  /* kor: soluk aldıkça karından ağza yürür; pulların arası yanar */
  float s = clamp((.8 - vR.z) / 8.3, 0., 1.), dal = vA.y, dq = (s - dal) * 9., oc = vA.x * inis(dal + .10, dal - .14, s) + vA.x * .55 * exp(-dq * dq); float ti = .72 + .5 * gu.w + .12 * sin(uZaman.x * 9. + vR.z * 3.);
  if (vA.x > .004) { float dr = smoothstep(-7.7, -6.35, vR.z), m = isiM * (1. - agiz) * inis(.95, .25, oy) + agiz * (.3 + .7 * vD.y) * mix(.10, .52, dr * dr) * (.6 + .4 * oy); float ek2 = clamp(-vR.z - 2.3, 0., 3.9), dor = (vR.y - .36 - ek2 * (.50 - .028 * ek2)) / .42; m += (1. - agiz) * (1. - sert) * (1. - kar) * inis(.9, -.1, dor) * smoothstep(-6.5, -5.9, vR.z) * inis(-.6, -2., vR.z) * inis(.62, .18, oy) * .42 * step(abs(vR.x), .95) * smoothstep(-1.25, -1.02, vR.y); l += korIsik(oc * m * ti * 1.15); l += korIsik(oc * .33) * isiM * .25 * c * 3.; }
  if (iz > .01) l += korIsik(iz * inis(.75, .15, oy) * smoothstep(.52, .80, gu.w) * smoothstep(.35, .9, yr) * .30 * ti);
  /* vuruş: kenardan yanan sıcak parlama */
  if (vB.x > .004) l += vec3(5., 1.05, .16) * vB.x * (kn * .24 + .03 * inis(.70, .2, oy));
#ifdef ERI
  l = l * (1. - .93 * smoothstep(0., .25, vB.y)) + korIsik(er * .85) * step(.001, vB.y);
#endif
  oRenk = cik(sis(l, vP)); }`;
  // kanat: kol ve parmaklar gövde gibi; zar iki yüzlü, ince, ışık geçirir
  const KFS = PAR + `
void main(){
#ifdef ERI
  float er = eri();
#endif
  vec3 V = uGoz - vP; float uz = length(V), zar = vM.x; V /= uz; bool on = gl_FrontFacing == (vD.x > 0.); vec3 N0 = normalize(vN) * (on ? 1. : -1.);
  vec3 nt = texture(uNorD, vUv).xyz, ek = texture(uEkD, vUv).rgb, c = max(uBoya * texture(uRenkD, vUv).rgb, 0.); vec2 nx = nt.xy * 2. - 1.; float oy = nt.z, pz = ek.r, ao = mix(.45, 1., ek.g) * mix(.6, 1., oy), t = ek.b * zar, isl = vA.z, kok = vM.z;
  /* kolun dibi gövdenin derisine karışır: omuzda renk basamağı olmasın */
  if (kok > .004) { float kl = dot(c, vec3(.30, .59, .11)); c = mix(c, mix(uDeri[0], uDeri[1], smoothstep(.25, .9, vM.y)) * clamp(kl * 24., .45, 1.7), .8 * kok); pz = mix(pz, .74, kok * .7); t *= 1. - .7 * kok; } if (zar < .5) c = tonla(c, 1.3);
  vec3 N = yuzYon(nx, normalize(vN), 1.15); if (!on) N = -N; float g = gunes(vP + uGunYon * .22, N0); if (dot(N, V) < .02) N = normalize(N + V * (.04 - dot(N, V)));
  vec4 gu = vA.w + uDamar > .01 ? texture(uDet, vR.zx * .23) : vec4(.5); if (isl > .02) { float ak = texture(uDet, vR.xz * .5 + vec2(uZaman.x * .13, uZaman.x * .31)).w, su = isl * smoothstep(.2, .8, isl + ak * .5 - .25); c *= 1. - .35 * su; pz = mix(pz, .16, su * .8); }
  float yr = vA.w, iz = yr > .02 ? smoothstep(.98 - yr * .5, 1.05 - yr * .4, gu.w * .8 + .25) : 0.; c = mix(c, vec3(.012), iz * .7); t *= 1. - iz * .8;
  Yuzey y = yuzey(vP, N, c * (1. - .26 * zar), clamp(pz, .14, 1.)); y.ao = ao; vec3 l;
  if (zar < .5) { y.gecir = 0.; l = isikDeri(y, g, .030 * mix(.4, 1., oy) + .05 * c, mix(vec3(.25), renkYonu(c) * .6, .6)) + dolgu(c, N, V, ao); float nl = dot(N0, uGunYon), kn = pow(1. - clamp(dot(N, V), 0., 1.), 3.5); l += uGunRenk * g * (smoothstep(-.34, .06, nl) * inis(.62, .05, nl) * c * vec3(1.25, .24, .10) * .14 + kn * smoothstep(-.12, .22, nl) * c * 1.2) * ao; }
  else {
    /* geçen ışık: ince yer turuncu, kalın yer koyu kızıl; damar, kemik ve kıvrım karanlık kalır */
    vec3 gr = pow(uGecR, vec3(mix(1.9, .95, smoothstep(.0, .75, t)))) * (.25 + .9 * t) + c * .30; y.gecRenk = gr; y.gecir = t * .62; l = isikla(y, g);
    /* zar ışığı ileri saçar: güneşe doğru bakınca öteki yüzden vuran ışık parlar. Kıvrımlar yüzünden yalayan güneş de içine girer */
    float nl = dot(N, uGunYon), mu = max(dot(-V, uGunYon), 0.), arka = inis(.10, -.30, dot(N0, uGunYon)), gi = max(-nl, 0.) + .16 * (1. - abs(nl)); l += uGunRenk * g * gr * t * gi * (arka * .85 + .15) * (.40 + 1.7 * mu * mu * mu * mu) / PI * 1.1;
    float nv = clamp(dot(N, V), 0., 1.), ky = pow(1. - nv, 4.); l += (c + .05) * ortam(N) * ky * .55 * ao; l += korIsik(uDamar * smoothstep(.10, .55, (c.r - c.b * 1.5) * 3.) * (.35 + .4 * gu.w)); }
  if (vB.x > .004) l += vec3(5., 1.05, .16) * vB.x * (.08 * pow(1. - clamp(dot(N, V), 0., 1.), 3.) + .06 * (1. - oy));
#ifdef ERI
  l = l * (1. - .93 * smoothstep(0., .25, vB.y)) + korIsik(er * .85) * step(.001, vB.y);
#endif
  oRenk = cik(sis(l, vP)); }`;

  /* ---------------- ağlar ---------------- */
  const nit = (a, n, norm, tam) => { const b = new T.BufferAttribute(a, n, !!norm); if (tam) b.gpuType = T.IntType; return b; }; // tam: gölgelendiricide uvec4, tamsayı olarak bağlansın
  // zarın gergin ortası (sis) ve titreyen arka kenarı (titre) dosyada yoksa ağdan bulunur: kemiğe ve kenara uzaklık
  const zarAlani = (d, n, p) => {
    const sk = new Float32Array(n * 4), zar = [], kem = []; for (let i = 0; i < n; i++) (d.poz[i * 4 + 3] === 1 ? zar : kem).push(i); const [b0, bn] = d.bilgi.lod[0], ix = d.ind, uz = (a, b) => Math.hypot(p[a * 3] - p[b * 3], p[a * 3 + 1] - p[b * 3 + 1], p[a * 3 + 2] - p[b * 3 + 2]);
    if (d.ek) { const a = d.sekil.ek[1]; for (let i = 0; i < n; i++) { sk[i * 4] = d.ek[i * a] / 255; sk[i * 4 + 1] = d.ek[i * a + 1] / 255; if (a > 2) d.teg[i * 4 + 3] = d.ek[i * a + 2] >> 1; } } /* kök payı teğetin boş kanalında taşınır */
    else { const ke = new Map(), key = (a, b) => a < b ? a * 65536 + b : b * 65536 + a; for (let i = b0; i < b0 + bn; i += 3) if (d.poz[ix[i] * 4 + 3] === 1) for (let j = 0; j < 3; j++) { const k = key(ix[i + j], ix[i + (j + 1) % 3]); ke.set(k, (ke.get(k) || 0) + 1); } const kemU = new Float32Array(n); for (const i of zar) { let m = 9; for (const j of kem) m = min(m, uz(i, j)); kemU[i] = m; } const kn = new Set(); for (const [k, v] of ke) if (v === 1) { const a = Math.floor(k / 65536), b = k % 65536; if (kemU[a] > .06) kn.add(a); if (kemU[b] > .06) kn.add(b); } let en = 0; for (const i of zar) en = max(en, kemU[i]); for (const i of zar) { let m = 9; for (const j of kn) m = min(m, uz(i, j)); sk[i * 4] = smooth(0, .8, kemU[i] / max(en, .01) * 1.6); sk[i * 4 + 1] = smooth(.9, 0, m) * smooth(0, .35, kemU[i]); } }
    // kabarmanın eğimi (yüzey yönü de dönsün): üçgenlerden x ve z türevi
    const w = new Float32Array(n), gx = new Float32Array(n), gz = new Float32Array(n); for (let i = b0; i < b0 + bn; i += 3) { const a = ix[i], b = ix[i + 1], c = ix[i + 2]; if (d.poz[a * 4 + 3] !== 1) continue; const x1 = p[b * 3] - p[a * 3], z1 = p[b * 3 + 2] - p[a * 3 + 2], x2 = p[c * 3] - p[a * 3], z2 = p[c * 3 + 2] - p[a * 3 + 2], D = x1 * z2 - x2 * z1; if (Math.abs(D) < 1e-5) continue; const s1 = sk[b * 4] - sk[a * 4], s2 = sk[c * 4] - sk[a * 4], g = (s1 * z2 - s2 * z1) / D, h = (x1 * s2 - x2 * s1) / D, A = Math.abs(D); for (const q of [a, b, c]) { gx[q] += g * A; gz[q] += h * A; w[q] += A; } }
    for (let i = 0; i < n; i++) if (w[i]) { sk[i * 4 + 2] = clamp(gx[i] / w[i], -2, 2) * .5; sk[i * 4 + 3] = clamp(gz[i] / w[i], -2, 2) * .5; } return sk; };
  const agKur = (d, kanat) => {
    const k = d.bilgi.kutu, n = d.poz.length / 4, o = { poz: nit(d.poz, 4, true), nor: nit(d.nor, 4, true), teg: nit(d.teg, 4, true), uv: nit(d.uv, 2, true), kb: nit(d.kb, 4, false, true), ka: nit(d.ka, 4, true) }, A = new T.Vector3(k[0], k[1], k[2]), B = new T.Vector3(k[3] - k[0], k[4] - k[1], k[5] - k[2]);
    if (kanat) { const p = new Float32Array(n * 3); for (let i = 0; i < n; i++) for (let j = 0; j < 3; j++) p[i * 3 + j] = k[j] + (k[j + 3] - k[j]) * (d.poz[i * 4 + j] / 32767 * .5 + .5); o.sk = nit(zarAlani(d, n, p), 4); }
    const lod = d.bilgi.lod.filter(l => l[1] > 0); while (lod.length < 4) lod.push(lod[lod.length - 1]); return { oz: o, ind: nit(d.ind, 1), lod, A: u(A), B: u(B), kanat: !!kanat }; };
  /* ---------------- yavru oranları ---------------- kemik öbeği: [kalınlık, boy] ya da tek sayı. Koca baş, iri göz, kısa boyun ve kuyruk, küçük kanat, tombul bacak */
  E.YAVRU = { kafa: [1.98, 1.22], cene: [1.9, 1.22], dil: [1.6, 1.1], goz: 3.79, kapak: 3, boyun1: [1.1, .46], boyun2: [1.16, .42], boyun3: [1.22, .4], boyun4: [1.3, .38], boyun5: [1.4, .38], boyun6: [1.52, .44], gogus: [1.22, .72], kok: [1.32, .7], bel: [1.26, .7], kalca: [1.16, .74], kuyruk: [1.14, .44], kol: [1.12, .5], onkol: [1.12, .5], bilek: 1.05, p1: [1.2, .46], p2: [1.2, .46], p3: [1.2, .48], p4: [1.2, .5], basparmak: .9, on1: [1.36, .66], on2: [1.46, .58], on3: [1.5, .54], onp: 1.26, ar1: [1.32, .68], ar2: [1.48, .58], ar3: [1.54, .54], arp: 1.26 };
  // yavru iskeleti (hareket modülü onunla kurulur) ve her kemiğin eski dinlenme yerinden yenisine giden 3x4 matrisi
  let yavruI = null; const yavruIskelet = () => { if (yavruI) return yavruI; const K = isk.kemik, n = K.length, J = [], S = [], Y = E.YAVRU, B = new Float32Array(n * 12), uc = {}, bul = a => { a = a.replace(/_[rl]$/, ''); return a in Y ? Y[a] : Y[a.replace(/[abc]$/, '')] || Y[a.replace(/\d+$/, '')] || 1; }, SONRA = { kok: 'bel', gogus2: 'boyun1', kalca: 'kuyruk1' }, ONE = { kafa: 1, cene: 1, dil1: 1, dil2: 1 };
    const cocuk = i => { if (ONE[K[i].ad]) return [K[i].p[0], K[i].p[1], K[i].p[2] - 1]; const a = SONRA[K[i].ad]; if (a) return K[NO[a]].p; const c = K.find(k => k.ana === i); return c ? c.p : isk.uc[K[i].ad.replace(/^(p\d)c/, '$1')] || isk.uc[K[i].ad] || null; };
    for (let i = 0; i < n; i++) { const q = bul(K[i].ad), r = Array.isArray(q) ? q[0] : q, l = Array.isArray(q) ? q[1] : q, e = r !== l && cocuk(i), d = e ? [e[0] - K[i].p[0], e[1] - K[i].p[1], e[2] - K[i].p[2]] : [0, 0, 1], b = Math.hypot(d[0], d[1], d[2]) || 1, m = []; for (let j = 0; j < 9; j++) { const x = j / 3 | 0, y = j % 3; m.push((x === y ? r : 0) + (l - r) * d[x] * d[y] / (b * b)); } S.push(m);
      const a = K[i].ana, p = K[i].p, c = a < 0 ? [0, 0, 0] : K[a].p, k = a < 0 ? [0, 0, 0] : J[a], s = a < 0 ? m : S[a], v = [p[0] - c[0], p[1] - c[1], p[2] - c[2]]; J.push([0, 1, 2].map(x => k[x] + s[x * 3] * v[0] + s[x * 3 + 1] * v[1] + s[x * 3 + 2] * v[2])); for (let x = 0; x < 3; x++) { for (let y = 0; y < 3; y++) B[i * 12 + x * 4 + y] = m[x * 3 + y]; B[i * 12 + x * 4 + 3] = J[i][x] - (m[x * 3] * p[0] + m[x * 3 + 1] * p[1] + m[x * 3 + 2] * p[2]); } }
    const yb = MOD.ejder && MOD.ejder.yavru; if (yb && yb.J) { yb.J.forEach((p, i) => { J[i] = p; }); B.set(yb.B.flat()); }
    const tasi = (i, p) => [0, 1, 2].map(x => B[i * 12 + x * 4] * p[0] + B[i * 12 + x * 4 + 1] * p[1] + B[i * 12 + x * 4 + 2] * p[2] + B[i * 12 + x * 4 + 3]), SAH = { kuyruk: 'kuyruk9', burun: 'kafa', cene: 'cene', dil: 'dil2', zar_govde_r: 'kalca', zar_govde_l: 'kalca', zar_on_r: 'gogus2', zar_on_l: 'gogus2' }; for (const a in isk.uc) { const i = NO[SAH[a] || a.replace(/^(p\d)_/, '$1c_')]; uc[a] = i === undefined ? isk.uc[a] : tasi(i, isk.uc[a]); }
    return yavruI = { iskelet: Object.assign({}, isk, { kemik: K.map((k, i) => ({ ad: k.ad, ana: k.ana, p: J[i] })), uc }), B, taban: -Math.min(uc.arp2_r[1], uc.onp2_r[1]), agiz: yb && yb.agiz || tasi(NO.kafa, [0, isk.kemik[NO.kafa].p[1] - .24, isk.kemik[NO.kafa].p[2] - 1.55]).map((v, j) => v - J[NO.kafa][j]) }; };
  // çizim yığını: aynı ağ + düzey + malzeme, her ejderha (kanatta her yan) bir örnek
  const yigin = (ag, l, sahne, mal, ro) => { const g = new T.InstancedBufferGeometry(); for (const a in ag.oz) g.setAttribute(a, ag.oz[a]); g.setIndex(ag.ind); const v = new Float32Array(KAP * 8), at = new T.InstancedBufferAttribute(v, 2); at.setUsage(T.DynamicDrawUsage); g.setAttribute('aE', at); g.instanceCount = 0; g.setDrawRange(ag.lod[l][0], ag.lod[l][1]); g.boundingSphere = new T.Sphere(); const m = new T.Mesh(g, mal); m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; m.renderOrder = ro; KK.C.sahne[sahne].add(m); const y = { m, g, v, at, n: 0, kirli: false }; YIG.push(y); return y; };
  const YIG = []; // bütün yığınlar
  const koyY = (y, a, b) => { const o = y.n * 2; if (y.v[o] !== a || y.v[o + 1] !== b) { y.v[o] = a; y.v[o + 1] = b; y.kirli = true; } y.n++; };
  const bitirY = y => { if (y.kirli) { y.at.needsUpdate = true; y.kirli = false; } y.g.instanceCount = y.n; y.m.visible = y.n > 0; y.n = 0; };
  const MOD = E.mod = {}, setler = E.set = {}; // MOD: ağ takımı -> { ağlar, ortak dokular, gölge ve hız yığınları }; setler: renk -> { dokular, malzemeler, yığınlar }

  /* küçük döşenen doku: rg yön, b oyuk, a gürültü. Yakındaki ince pul, is, su akıntısı ve kor titremesi bundan okunur */
  const inceDoku = () => { const n = 256, nx = 13, ny = 15, r = M.RNG(77), P = []; for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) P.push((i + .5 + (j & 1) * .5 + (r() - .5) * .55) / nx * n, (j + .5 + (r() - .5) * .5) / ny * n, .75 + r() * .5); const h = new Float32Array(n * n), G = [], d = new Uint8Array(n * n * 4); for (let o = 0; o < 5; o++) { const f = 4 << o, t = new Float32Array(f * f); for (let i = 0; i < t.length; i++) t[i] = r(); G.push([f, t, Math.pow(.6, o)]); }
    const sar = x => x - n * Math.round(x / n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let a = 1e9, b = 1e9, q = 0; const cj = Math.floor(y / n * ny), ci = Math.floor(x / n * nx); for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) { const k = ((cj + j + ny) % ny * nx + (ci + i + nx) % nx) * 3, dx = sar(x - P[k]), dy = sar(y - P[k + 1]) * .8, D = Math.sqrt(dx * dx + dy * dy); if (D < a) { b = a; a = D; q = P[k + 2]; } else if (D < b) b = D; } const e = b - a; h[y * n + x] = smooth(0, 5, e) * (1 - .35 * a / 14) * q; }
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const o = (y * n + x) * 4, a = h[y * n + (x + 1) % n] - h[y * n + (x + n - 1) % n], b = h[((y + 1) % n) * n + x] - h[((y + n - 1) % n) * n + x]; d[o] = clamp(127.5 - a * 150, 0, 255); d[o + 1] = clamp(127.5 - b * 150, 0, 255); d[o + 2] = clamp(h[y * n + x] * 235, 0, 255); let v = 0, w = 0; for (const [f, t, k] of G) { const X = x / n * f, Y = y / n * f, i = Math.floor(X), j = Math.floor(Y); let p = X - i, q = Y - j; p = p * p * (3 - 2 * p); q = q * q * (3 - 2 * q); const i1 = (i + 1) % f, j1 = (j + 1) % f; v += k * ((t[j * f + i] * (1 - p) + t[j * f + i1] * p) * (1 - q) + (t[j1 * f + i] * (1 - p) + t[j1 * f + i1] * p) * q); w += k; } d[o + 3] = clamp((v / w - .5) * 1.9 * 127 + 127, 0, 255); }
    const t = new T.DataTexture(d, n, n); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = 2; t.needsUpdate = true; return t; };

  /* ---------------- dokular ---------------- */
  // büyük dokuyu ekran kartında küçült (düşük düzey, yavrular): srgb olan srgb kalır
  let mKuc = null; const kucult = (t, n, srgb) => { const C = KK.C; if (!mKuc) mKuc = C.post('uniform sampler2D t; uniform float l; void main(){ o = vec4(textureLod(t, vUv, l).rgb, 1.); }', { t: u(null), l: u(0) }); const w = t.image && t.image.width || t.width || n, h = new T.WebGLRenderTarget(n, n, { depthBuffer: false, stencilBuffer: false, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter }); h.texture.colorSpace = srgb ? T.SRGBColorSpace : T.NoColorSpace; mKuc.uniforms.t.value = t; mKuc.uniforms.l.value = Math.log2(max(1, w / n)); C.ekran(mKuc, h); C.r.setRenderTarget(null); mKuc.uniforms.t.value = null; t.dispose(); h.texture.addEventListener('dispose', () => h.dispose()); return h.texture; };
  const duzDoku = c => { const t = new T.DataTexture(new Uint8Array([...c, 255]), 1, 1); t.needsUpdate = true; return t; }, DUZ = { govde_renk: [122, 26, 20], govde_normal: [128, 128, 255], govde_ek: [120, 255, 0], kanat_renk: [150, 60, 30], kanat_normal: [128, 128, 255], kanat_ek: [140, 255, 80] };
  const doku = async (ad, srgb, boy) => { let t; try { t = await KK.Y.doku(ad, { srgb, aniso: srgb ? 4 : 2 }); } catch (e) { const z = DUZ[ad.slice(6)]; if (KK.Y0 || !z) throw e; console.info('ejder dokusu yok: ' + ad); t = duzDoku(z); if (srgb) t.colorSpace = T.SRGBColorSpace; return t; } /* geliştirirken henüz pişmemiş doku düz renk olur */
    const w = t.image && t.image.width || 2048, n = Math.round(boy <= 8 ? Math.min(w, 2048 * boy) : boy); return n < w ? kucult(t, n, srgb) : t; }; // boy: 8'den küçükse 2048'in payı, büyükse piksel

  /* ---------------- renk takımı ---------------- */
  // dokuları inmiş bir takım (kızıl yeğlenir)
  const vekilSet = m => { let v = null; for (const a in setler) { const q = setler[a]; if (q.m === m && q.dok.length && (!v || q.renk === 'kizil')) v = q; } return v; };
  const setKur = (renk, yavru) => { const R = E.RENK[renk], C = KK.C, m = MOD[R.model || 'ejder'], v3 = a => u(new T.Vector3(...a)), tn = 'const int SOL = ' + SOL + ';\n', iki = { side: T.DoubleSide };
    const un = (k, a) => ({ uKem, uSat, uDet, uDetA, uKA: k.A, uKB: k.B, uIris: v3(R.iris), uKorR: v3(R.kor), uGecR: v3(R.gecir), uParla: v3(R.parla), uDamar: u(R.damar), uDeri: u(R.deri.map(a => new T.Vector3(...a))), uTon: v3(yavru ? E.TON_Y : R.ton || E.RENK.kizil.ton), uRenkD: u(null), uNorD: u(m.dok[a + 'n']), uEkD: u(m.dok[a + 'e']), uBoya: u(new T.Matrix3()) }), gv = yavru && m.uY || m.uG, uG = un(gv, 'uG'), uK = un(m.uK, 'uK');
    const mal = (g, t) => C.malzeme({ vs: VS, fs: g ? GFS : KFS, u: g ? uG : uK, tanim: t + (g ? '' : '#define KANAT\n' + tn), ayar: g ? {} : iki }), mG = mal(1, ''), mK = mal(0, ''), mGe = mal(1, '#define ERI\n'), mKe = mal(0, '#define ERI\n'), s = { renk, yavru, m, uG, uK, y: { ana: [], yansima: [], eri: [] }, ref: 0, dok: [], soz: null, kullanildi: false };
    for (let l = 0; l < 4; l++) { for (const a of ['ana', 'yansima']) s.y[a].push([yigin(gv, l, a, mG, 2), yigin(m.uK, l, a, mK, 3)]); s.y.eri.push([yigin(gv, l, 'ana', mGe, 28), yigin(m.uK, l, 'ana', mKe, 28)]); } return s; };
  const setAd = (renk, yavru) => renk + (yavru ? '+' : '');
  // dokusu inene kadar eldeki rengin (kızılsa boyanmış) dokularını giy
  const odunc = s => { const V = vekilSet(s.m), R = E.RENK[s.renk]; if (s.dok.length || !V) return; for (const a of ['uG', 'uK']) { s[a].uRenkD.value = V[a].uRenkD.value; if (R.boya && V.renk === 'kizil') s[a].uBoya.value.set(...R.boya); else s[a].uBoya.value.identity(); } };
  // kullanılıp bırakılan renklerin dokuları ekran kartından silinir (renk başına 43 MB); önceden indirilen bekler. Silineni ödünç giyen varsa başkasını giyer
  const bosalt = () => { for (const a in setler) { const q = setler[a]; if (q.ref > 0 || !q.kullanildi || !q.dok.length) continue; for (const t of q.dok) t.dispose(); q.dok = []; q.soz = null; q.kullanildi = false; } for (const a in setler) { const q = setler[a]; if (!q.dok.length) { q.uG.uRenkD.value = q.uK.uRenkD.value = null; if (q.ref > 0) odunc(q); } } };
  // rengin dokularını sırayla indir. Dosyası yoksa kızılın boyanmışı kullanılır (hata değil)
  let sira = Promise.resolve(); const parca = async (a, R, boy, U) => { let t = null; try { t = await doku(a + R.ek + '_renk', true, boy); U.uBoya.value.identity(); } catch (h) { if (!R.ek) throw h; if (KK.GELISTIR) console.info('ejder rengi yok: ' + a + R.ek); t = await doku(a + '_renk', true, boy); if (R.boya) U.uBoya.value.set(...R.boya); } U.uRenkD.value = t; return t; };
  const indir = async (s, renk, yavru) => { const R = E.RENK[renk], o = E.MODEL[R.model || 'ejder'], boy = yavru ? 512 : ayar().dok[0]; s.dok = await Promise.all([parca(o.govde, R, boy, s.uG), parca(o.kanat, R, boy, s.uK)]); bosalt(); };
  E.renkYukle = async (renk, yavru) => { if (!E.RENK[renk]) renk = 'kizil'; if (!kemT) return; const m = E.RENK[renk].model || 'ejder', ad = setAd(renk, yavru); if (!MOD[m]) await modelYukle(m); const s = setler[ad] || (setler[ad] = setKur(renk, yavru)); if (!s.soz) { odunc(s); s.soz = sira.then(() => indir(s, renk, yavru)); sira = s.soz.catch(() => { s.soz = null; }); } return s.soz; };

  /* ---------------- yükleme ---------------- */
  const modelYukle = async ad => { const o = E.MODEL[ad], b = ayar().dok, m = { dok: {}, golge: [], hiz: [] }, al = (d, k, b) => doku(d, false, b).then(t => { m.dok[k] = t; }), [g, k, yg] = await Promise.all([KK.Y.kkv(o.govde), KK.Y.kkv(o.kanat), o.yavru ? KK.Y.kkv(o.yavru).catch(e => { KK.HATA('yavru ağı açılmadı', e); return null; }) : null, al(o.govde + '_normal', 'uGn', b[1]), al(o.govde + '_ek', 'uGe', b[2]), al(o.kanat + '_normal', 'uKn', b[1]), al(o.kanat + '_ek', 'uKe', b[2])]); m.uG = agKur(g, false); m.uK = agKur(k, true); if (yg) { m.uY = agKur(yg, false); m.yavru = yg.bilgi; m.golgeY = []; m.hizY = []; }
    const C = KK.C, iki = { side: T.DoubleSide }, un = k => ({ uKem, uSat, uKA: k.A, uKB: k.B }), kt = '#define KANAT\nconst int SOL = ' + SOL + ';\n', mal = (q, t) => [C.malzeme({ vs: GVS, fs: 'void main(){}', isik: false, u: un(q), tanim: t, ayar: iki }), C.hizMalzeme({ vs: HVS, u: un(q), tanim: t, ayar: iki })], a = mal(m.uG, ''), c = mal(m.uK, kt), yA = m.uY && mal(m.uY, '');
    for (let l = 0; l < 4; l++) { m.golge.push([yigin(m.uG, l, 'golge', a[0], 2), yigin(m.uK, l, 'golge', c[0], 2)]); m.hiz.push([yigin(m.uG, l, 'hiz', a[1], 2), yigin(m.uK, l, 'hiz', c[1], 2)]); if (yA) { m.golgeY.push([yigin(m.uY, l, 'golge', yA[0], 2), m.golge[l][1]]); m.hizY.push([yigin(m.uY, l, 'hiz', yA[1], 2), m.hiz[l][1]]); } } MOD[ad] = m; };
  let yukS = null; E.yukle = renk => yukS || (yukS = yukle(renk || KK.Kayit && KK.Kayit.v && KK.Kayit.v.renk).catch(e => { yukS = null; throw e; }));
  const yukle = async renk => {
    if (!isk) { isk = await KK.Y.json('ejder_iskelet.json'); E.iskelet = isk; NO = {}; isk.kemik.forEach((k, i) => { NO[k.ad] = i; }); SOL = NO.kol_l - NO.kol_r; }
    if (KK.C && KK.C.hazir) {
      if (!kemT) { yuk = new Float32Array(KAP * EN * 4); kemT = new T.DataTexture(new Float32Array(KAP * 2 * EN * 4), EN, KAP * 2, T.RGBAFormat, T.FloatType); kemT.minFilter = kemT.magFilter = T.NearestFilter; kemT.generateMipmaps = false; kemT.needsUpdate = true; KK.C.r.initTexture(kemT); uKem.value = kemT; uDet.value = inceDoku(); ayarYaz(); KK.on('kalite', ayarYaz); if (KK.Ana && KK.Ana.sistem) KK.Ana.sistem({ ad: 'ejder', sira: 95, ciz: akit }); }
      await E.renkYukle(renk); }
    else E.vekil = await KK.Y.json('../atolye/ejder/oyun/vekil.json').catch(() => null); // çizimsiz denemeler (atolye/ucus) için kaba gövde
    E.hazir = true; };
  E.kurGovde = () => { const v = E.vekil; if (!v) return null; const o = { attributes: {}, index: { array: Uint32Array.from(v.index) } }; for (const a of ['position', 'kb', 'ka', 'rt']) o.attributes[a] = { array: a === 'position' || a === 'rt' ? Float32Array.from(v[a]) : Uint8Array.from(v[a]) }; return o; };
  const ayarYaz = () => { uDetA.value.y = ayar().ince; };

  /* ---------------- kare sonu: düzey seçimi, örnek listeleri, kemiklerin ekran kartına gidişi ---------------- */
  const GP = new T.Matrix4(), kure = (e, x, y, z, r) => { for (let i = 0; i < 4; i++) { const s = i & 1 ? -1 : 1, k = i >> 1, a = e[3] + s * e[k], b = e[7] + s * e[4 + k], c = e[11] + s * e[8 + k], d = e[15] + s * e[12 + k]; if (a * x + b * y + c * z + d < -r * Math.sqrt(a * a + b * b + c * c)) return false; } return e[3] * x + e[7] * y + e[11] * z + e[15] > -r; };
  const GECIS = .4; // düzey değişiminin süresi (sn)
  const akit = (_a, dt) => {
    if (!kemT) return; const L = E.liste, C = KK.C, A = ayar(), k = C.kam; k.updateMatrixWorld(true); GP.multiplyMatrices(k.projectionMatrix, k.matrixWorldInverse); const ge = GP.elements, kp = k.position, pk = 2 / (k.projectionMatrix.elements[5] * C.ph); let en = 0, yeni = false; tek = 1 - tek;
    for (let i = 0; i < L.length; i++) { const e = L[i], q = e._; if (!e.gorunur || !q.dolu || q.yer < 0 || !q.set) { q.vardi = false; continue; } if (!q.vardi) { q.vardi = true; q.ilk = true; } if (q.ilk) yeni = true; yuk.set(q.X, q.yer * EN * 4); en = max(en, q.yer + 1);
      const X = q.X, o = DUN * 4, x = X[o + 3], y = X[o + 7], z = X[o + 11], r = 14.5 * e.olcek, uz = max(Math.hypot(x - kp.x, y - kp.y, z - kp.z) - 6 * e.olcek, .5), px = uz * pk / e.olcek; let l = q.lod; const s = e.yavru ? E.ESIK_Y : A.esik; const sic = !(dt > 0) || Math.abs(uz - q.uz) > 6 + uz * .15; q.uz = uz; if (sic) q.gec = 0; if (q.gec > 0) q.gec -= dt / GECIS; else { while (l < 3 && px > s[l] * 1.06) l++; while (l > 0 && px < s[l - 1] * .94) l--; } l = max(l, A.en); if (e.lod !== undefined) l = e.lod; if (l !== q.lod) { q.eski = q.lod; q.lod = l; q.gec = q.ilk || sic ? 0 : 1; } const S = q.set, MG = e.yavru && S.m.golgeY || S.m.golge, MH = e.yavru && S.m.hizY || S.m.hiz, g = kure(ge, x, y, z, r), yr = q.yer;
      if (g) { const Y = q.gec > 0 || q.S.kul > 0 ? S.y.eri : S.y.ana, f = q.gec > 0 ? 3 - q.gec : 1; koyY(Y[l][0], yr, f); koyY(Y[l][1], yr, f); koyY(Y[l][1], yr, -f); if (q.gec > 0) { const f2 = 5 - q.gec, b = q.eski; koyY(Y[b][0], yr, f2); koyY(Y[b][1], yr, f2); koyY(Y[b][1], yr, -f2); } if (uz < 900 * e.olcek + 40) { koyY(MH[l][0], yr, 1); koyY(MH[l][1], yr, 1); koyY(MH[l][1], yr, -1); } }
      if (y < 160 && kure(ge, x, -y, z, r)) { const a = min(3, max(l, A.ayna)); koyY(S.y.yansima[a][0], yr, 1); koyY(S.y.yansima[a][1], yr, 1); koyY(S.y.yansima[a][1], yr, -1); }
      const gm = C.golgeMerkez || kp, gu = C.golgeKutu * .8 + r; if (q.S.kul < .6 && (x - gm.x) * (x - gm.x) + (y - gm.y) * (y - gm.y) + (z - gm.z) * (z - gm.z) < gu * gu) { const a = max(l, A.golge); koyY(MG[a][0], yr, 1); koyY(MG[a][1], yr, 1); koyY(MG[a][1], yr, -1); } }
    for (let i = 0; i < YIG.length; i++) bitirY(YIG[i]);
    uSat.value.set(tek * KAP, (1 - tek) * KAP); if (!en) return; const r = C.r, gl = r.getContext(); r.state.bindTexture(gl.TEXTURE_2D, r.properties.get(kemT).__webglTexture); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, tek * KAP, EN, en, gl.RGBA, gl.FLOAT, yuk, 0);
    if (yeni) for (let i = 0; i < L.length; i++) { const q = L[i]._; if (q.ilk && q.vardi) { q.ilk = false; gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, (1 - tek) * KAP + q.yer, EN, 1, gl.RGBA, gl.FLOAT, yuk, q.yer * EN * 4); } } }; // yeni gelen ya da yeri birden değişen: geçen karesi de aynı olsun
  E.akit = akit;

  /* ---------------- ejderha ---------------- */
  let SOLUK = -1; // burun buharının parçacık türü
  const UCLAR = ['p1c_r', 'p1c_l', 'p2c_r', 'p2c_l', 'p3c_r', 'p3c_l', 'p4c_r', 'p4c_l', 'kuyruk7', 'kuyruk9', 'arp2_r', 'arp2_l', 'arp1_r', 'arp1_l', 'onp2_r', 'onp2_l'];
  // deri matrisleri x yavru oranları (yerinde)
  const oranla = (D, B, n) => { for (let i = 0; i < n; i++) for (let r = 0; r < 3; r++) { const o = i * 12 + r * 4, b = i * 12, x = D[o], y = D[o + 1], z = D[o + 2]; for (let c = 0; c < 4; c++) D[o + c] = x * B[b + c] + y * B[b + 4 + c] + z * B[b + 8 + c] + (c === 3 ? D[o + 3] : 0); } };
  const bosYer = () => { for (let i = 0; i < KAP; i++) if (!E.liste.some(e => e._.yer === i)) return i; return -1; };
  E.olustur = o => {
    if (!isk || !KK.EjderHareket) return null; o = o || {}; bacakYaz(); const yv = !!o.yavru, YI = yv ? yavruIskelet() : null, h = KK.EjderHareket.olustur(yv ? YI.iskelet : isk), n = isk.kemik.length, ol = o.olcek || (yv ? .155 : 1), YK = yv ? E.YAVRU.kafa[1] : 1, KOZ = (E.RENK[o.renk] || E.RENK.kizil).koz || 0; if (h.ayar && (o.hareket || yv)) h.ayar(Object.assign(yv ? { tempo: 1.7, yavru: 1 } : {}, o.hareket));
    const e = { p: new T.Vector3(), q: new T.Quaternion(), d: { hiz: 26, yunus: 0, yatis: 0, donus: 0, tirman: 0, itki: .2, fren: 0, dalis: 0, alev: 0, nefes: 0, at: false, kukre: 0, bak: { x: 0, y: 0, z: -1 }, uzan: 0, tut: 0, kon: 0, yuru: 0, takla: 0, sars: { x: 0, y: 0, z: 0 }, olum: 0, su: 0 }, h, agiz: { p: new T.Vector3(), y: new T.Vector3(0, 0, -1) }, tutma: new T.Vector3(), gorunur: true, renk: E.RENK[o.renk] ? o.renk : 'kizil', olay: null, olcek: ol, yavru: yv, taban: (yv ? YI.taban : 3.1) * ol, lod: o.lod, isi: 0, islak: 0, hasar: 0, flas: 0, kul: 0 };
    const p0 = new T.Vector3(), p1 = new T.Vector3(), q0 = new T.Quaternion(), q1 = new T.Quaternion(), qa = new T.Quaternion(), qb = new T.Quaternion(), ZE = new T.Vector3(0, 0, 1), XE = new T.Vector3(1, 0, 0), bir = new T.Vector3(ol, ol, ol), D0 = new Float32Array(EN * 4), D1 = new Float32Array(EN * 4), G1 = new T.Matrix4(), GC = new T.Matrix4(), v = new T.Vector3(), X = new Float32Array(EN * 4), S = { kor: 0, dal: 0, isl: 0, yar: 0, fl: 0, f1: 0, f2: 0, ti: 0, sars: 0, beb: .3, goz: 0, dam: 0, ak: 0, sol: 0, sot: 0, dog: 0, dogT: 0, kul: 0 }, dg = DEG * 4, _ = e._ = { X, yer: -1, lod: 0, eski: 0, gec: 0, uz: 0, dolu: false, ilk: true, vardi: false, set: null, silindi: false, S }; let ilk = true;
    if (kemT) { _.yer = bosYer(); const ad = setAd(e.renk, yv), al = () => { if (!_.set && setler[ad] && _.yer >= 0) { _.set = setler[ad]; _.set.ref++; _.set.kullanildi = true; } }; E.renkYukle(e.renk, yv).then(al, x => KK.HATA('ejder rengi', x)); al(); }
    // rengi değişen oyuncu: yenisi eskinin duruşuyla ve ıslaklığıyla başlar, dokusu inince korların içinden belirir
    { const es = !yv && KK.Oyuncu && KK.Oyuncu.e; if (es && es._ && es._.silindi) { for (const a in e.d) if (typeof e.d[a] === 'number') e.d[a] = es.d[a]; for (const a in S) S[a] = es._.S[a]; S.dog = es.renk === e.renk ? 0 : 1; S.dogT = 0; } }
    h.olay = (ad, g) => { if (e.olay) e.olay(ad, g); };
    // gövdenin dünya matrisi: duruş + kanat vuruşunun oynattığı yükseklik, yunus ve yatış (h.govde)
    const dunya = () => { const g = h.govde, y = e.d.yatis || 0; qa.copy(e.q).multiply(qb.setFromAxisAngle(ZE, y)).multiply(qb.setFromAxisAngle(XE, g[1])).multiply(qb.setFromAxisAngle(ZE, -(y + g[2]))); v.set(0, g[0] * ol, 0).applyQuaternion(qa); p1.copy(e.p).add(v); q1.copy(qa); G1.compose(p1, q1, bir); };
    const yer = (a, o2) => o2.set(a[0], a[1], a[2]).applyMatrix4(G1);
    // görünüşün kendi hareketi: kor, ıslaklık, yara, titreme, gözbebeği
    const gorunus = dt => { const d = e.d, O = KK.Oyuncu, ben = O && O.e === e, is = max(h.gogusIsi, e.isi), ic = max(d.nefes || 0, d.alev || 0, (d.kukre || 0) > .25 ? .5 : 0, e.isi), hk = max(smooth(.12, .8, is), e.isi, KOZ); S.kor += (hk - S.kor) * (1 - exp(-dt * (hk > S.kor ? 9 : .85))); if (ic > .04) S.dal = min(1.3, S.dal + dt * (d.nefes > .04 ? 1.7 : 3)); else if (KOZ) S.dal = 1.3; else if (S.kor < .06) S.dal = 0;
      const hv = KK.Gok && KK.Gok.H, ya = hv && hv.yagis === 'yagmur' ? hv.yogun || 0 : 0, hi = max(e.islak, ya * .95, (d.su || 0) * .85); S.isl += (hi - S.isl) * (1 - exp(-dt * (hi > S.isl ? 1.1 : .075 * (1 + S.kor * 4)))); const yh = max(e.hasar, ben && O.azami ? clamp(1 - O.can / O.azami, 0, 1) * .9 : 0, d.olum || 0); S.yar += (yh - S.yar) * (1 - exp(-dt * (yh > S.yar ? 5 : .5)));
      const sr = d.sars ? Math.hypot(d.sars.x, d.sars.y, d.sars.z) : 0; if (sr > S.sars + .04) S.fl = min(1, S.fl + .15 + sr); S.sars = sr; S.fl *= exp(-dt * 6.5); const hz = d.hiz || 0, tk = d.kon || 0; S.ti = (.016 + .055 * smooth(8, 55, hz) + .03 * (d.dalis || 0)) * (1 - tk); S.f1 += dt * (13 + hz * .42); S.f2 += dt * (21 + hz * .75); S.ak += dt * (.10 + hz * .011); if (S.ak > 16) { S.ak -= 16; D1[dg + 18] -= 16; } if (S.f1 > 62.8318) { S.f1 -= 62.8318; D1[dg + 8] -= 62.8318; } if (S.f2 > 62.8318) { S.f2 -= 62.8318; D1[dg + 9] -= 62.8318; }
      const sh = KK.U.uSH.value[0], isk2 = sh.x * .3 + sh.y * .6 + sh.z * .1, kar = 1 - smooth(.02, .22, isk2), bh = clamp((yv ? .80 : .16) + .5 * kar - .06 * ic + .05 * Math.sin(S.f1 * .09), .1, .8); S.beb += (bh - S.beb) * (1 - exp(-dt * 5)); S.goz = kar * .5 + .06 + ic * .4;
      /* konmuşken burnundan sıcak soluk tüter */
      if (KK.Parcacik && KK.Parcacik.hazir && dt > 0 && e.gorunur) { const kp = KK.C.kam && KK.C.kam.position, cik = h.solunum < S.sol; S.sol = h.solunum; if (cik && hz < 7 && ic < .05 && kp && kp.distanceToSquared(e.p) < 2500) { S.sot += dt; if (S.sot > .11) { S.sot = 0; if (SOLUK < 0) SOLUK = KK.Parcacik.tur({ film: 'duman', us: .8, b0: .35, b1: 2.6, bk: 1.6, surt: 2.2, o0: .10, o1: .22, ortu: .5, kal: -.3, don: .5, ruz: .8, yum: .4, r: .62, g: .56, b: .52 }); for (let i = -1; i < 2; i += 2) { const j = NO.kafa; v.set(i * .13 * YK, -.02, -1.72 * YK).applyQuaternion(qb.set(h.Q[j * 4], h.Q[j * 4 + 1], h.Q[j * 4 + 2], h.Q[j * 4 + 3])); v.x += h.P[j * 3]; v.y += h.P[j * 3 + 1]; v.z += h.P[j * 3 + 2]; v.applyMatrix4(G1); KK.Parcacik.at(SOLUK, v.x, v.y, v.z, e.agiz.y.x * 1.1 * ol + i * .3, e.agiz.y.y * 1.1 * ol + .1, e.agiz.y.z * 1.1 * ol, .42 * ol, 1.5, 0, .75); } } } }
      /* ıslakken kanat uçlarından, kuyruktan, pençelerden damla kopar */
      const PR = KK.Parcacik; if (S.isl > .18 && dt > 0 && PR && PR.hazir && e.gorunur) { S.dam += dt * S.isl * S.isl * (10 + hz * 1.5) * (yv ? .3 : 1); while (S.dam > 1) { S.dam--; const r = Math.random, a = UCLAR[r() * UCLAR.length | 0]; e.kemik(a, v); PR.kes(2, v.x + (r() - .5) * ol, v.y - .2 * ol, v.z + (r() - .5) * ol, O && ben ? O.v.x * .7 + r() * 3 - 1.5 : 0, r() * 1.5 - 1, O && ben ? O.v.z * .7 + r() * 3 - 1.5 : 0, .5 + r() * .6, .018 + r() * .022, .28, 9.8, 1, 1, 1, .8); } } };
    const dogus = dt => { if (S.dog > 0) { S.dogT += dt; if (_.set && _.set.dok.length || S.dogT > 4) S.dog = max(0, S.dog - dt / 1.2); } S.kul = max(e.kul, S.dog * .62); }, yz = (o, a, b, c, d) => { D1[o] = a; D1[o + 1] = b; D1[o + 2] = c; D1[o + 3] = d; }, degerler = () => { yz(dg, S.kor, S.dal, S.isl, S.yar); yz(dg + 4, max(S.fl, e.flas), S.kul, S.goz, S.beb); yz(dg + 8, S.f1, S.f2, S.ti, e.d.kon || 0); yz(dg + 12, h.yuk[0], h.yuk[1], h.agiz, h.solunum); yz(dg + 16, ol, yv ? 1 : 0, S.ak, 0); };
    e.adim = dt => { p0.copy(p1); q0.copy(q1); D0.set(D1); const a0 = D1[dg + 8], b0 = D1[dg + 9], c0 = D1[dg + 18]; h.adim(dt, e.d); gorunus(dt); dogus(dt); D0[dg + 8] += D1[dg + 8] - a0; D0[dg + 9] += D1[dg + 9] - b0; D0[dg + 18] += D1[dg + 18] - c0; h.deri(D1, 0); if (yv) oranla(D1, YI.B, n); degerler(); dunya(); e.d.at = false; if (yv) agizYavru(); else yer(h.agizYer, e.agiz.p); e.agiz.y.set(h.agizYon[0], h.agizYon[1], h.agizYon[2]).applyQuaternion(q1); yer(h.tutma, e.tutma); if (ilk) { ilk = false; p0.copy(p1); q0.copy(q1); D0.set(D1); _.ilk = true; } };
    const agizYavru = () => { const i = NO.kafa; qb.set(h.Q[i * 4], h.Q[i * 4 + 1], h.Q[i * 4 + 2], h.Q[i * 4 + 3]); e.agiz.p.set(YI.agiz[0], YI.agiz[1], YI.agiz[2]).applyQuaternion(qb); e.agiz.p.x += h.P[i * 3]; e.agiz.p.y += h.P[i * 3 + 1]; e.agiz.p.z += h.P[i * 3 + 2]; e.agiz.p.applyMatrix4(G1); };
    e.gor = v => { e.gorunur = !!v; };
    e.koy = () => { ilk = true; h.sifirla(); };
    e.ciz = a => { if (!kemT) return; if (ilk) e.adim(0); /* ilk resim ilk adımdan önce istenebilir */ for (let i = 0; i < X.length; i++) X[i] = D0[i] + (D1[i] - D0[i]) * a; v.lerpVectors(p0, p1, a); qa.copy(q0).slerp(q1, a); GC.compose(v, qa, bir); const m = GC.elements, o2 = DUN * 4; for (let i = 0; i < 3; i++) { X[o2 + i * 4] = m[i]; X[o2 + i * 4 + 1] = m[4 + i]; X[o2 + i * 4 + 2] = m[8 + i]; X[o2 + i * 4 + 3] = m[12 + i]; } _.dolu = true; };
    e.kemik = (ad, out) => { const i = NO[ad]; if (i === undefined) return out.copy(e.p); return out.set(h.P[i * 3], h.P[i * 3 + 1], h.P[i * 3 + 2]).applyMatrix4(G1); };
    e.sil = () => { const i = E.liste.indexOf(e); if (i >= 0) { E.liste.splice(i, 1); if (_.set) { _.set.ref--; _.set = null; } _.yer = -1; _.silindi = true; } }; E.liste.push(e); return e; };
})(window.KK);
