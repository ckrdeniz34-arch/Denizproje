/* Kar ve buz: 'kar: 1' olan haritaların (karli) zemin, uzak dağ, serbest taş ve donmuş göl gölgelendiricileri; sırtlardan savrulan kar bayrakları.
   js/13-arazi.js kullanır (KK.Kar.zemin / halka / tas: parça aşaması metinleri, KK.Kar.kur(harita, at): bayraklar), js/14-su.js 'karli' hali KK.Kar.gol'ü kullanır.
   Harita resimlerinin anlamı (atolye/arazi/boya_karli.py): renk = karın altındaki zemin; katman R kar payı, G üstten buz, B moloz; köşe bilgisi vB: x göğe açıklık, y şelale buzu, z w güneş.
   Doku yuvaları (doku_karli.py): 0 kar_duvar 1 buz_kaya 2 kar | 3 kar_iri 4 buz 5 kar_moloz. Rüzgâr dokularda +u, dünyada RZ yönünde.
   Kar beyaz boya değildir: güneşte krem, gölgede derin mavi, kenarda ışık geçirir; pırıltı göz kımıldadıkça yer değiştirir */
(function (KK) {
  'use strict';
  const T = THREE, M = KK.M, U = KK.U, u = v => ({ value: v }), K = KK.Kar = {};
  // görüntü düzeyi [D, O, Y]: bayrak: savrulan kar bayrağı sayısı
  K.AYAR = [{ bayrak: 14 }, { bayrak: 30 }, { bayrak: 56 }];
  /* ortak sözlük: katman renkleri, kar yüzeyi, pırıltı, ince sırttan geçen ışık. RZ: rüzgârın gittiği yön (atolye/arazi/yuzey_karli.py RUZGAR ile aynı) */
  const ORTAK = `const vec2 RZ = vec2(.8, .6);
/* kireçtaşı katmanları: gerçek yatıklık (yuzey_karli.py AYAR_KARLI 2, 3). Kara damar ve iki yanında ağarmış şerit bütün duvarlarda aynı kottadır */
float katKot(vec3 P){ return P.y - .10 * P.x + .04 * P.z + (gurultu(P.xz * .0083) - .5) * 9.; }
vec3 katRenk(vec3 P, vec3 k1, vec3 k2, float gor){ float ky = katKot(P), a = gurultu(vec2(ky * .019, 3.1)), b = gurultu(vec2(ky * .094, 7.7)), c = gurultu(vec2(ky * .47, 1.3 + P.x * .0021 + P.z * .0017)); vec3 t = mix(k1, k2, smoothstep(.34, .66, a * .42 + b * .38 + c * .20 * gor + .10 * (1. - gor))); t = mix(t, vec3(.108, .068, .056), smoothstep(.56, .74, a * .7 + b * .3) * .55); t = mix(t, vec3(.200, .172, .128), smoothstep(.70, .82, b * .7 + c * .3) * .5);
  float d = abs(ky - 505.) - 17.; t = mix(t, vec3(.034, .034, .037), smoothstep(2.5, -1., d)); return mix(t, vec3(.300, .268, .222), smoothstep(4.5, 2.5, abs(d - 3.)) * .62); }
/* rüzgâr eksenindeki yüzey eğimini dünyaya çevirir */
vec3 rzN(vec2 q){ return vec3(q.x * RZ.x - q.y * RZ.y, 0., q.x * RZ.y + q.y * RZ.x); } vec2 rzP(vec2 p){ return vec2(dot(p, RZ), dot(p, vec2(-RZ.y, RZ.x))); }
/* pırıltı: her kristal küçük bir ayna. Hücreler dünyaya çakılıdır, boyları ekranda 1.5-3 piksel kalacak basamaktan seçilir; yüzü göz ile güneşin arasına denk gelen parlar */
float kristal(vec2 p, float s, vec3 N, vec3 H, float t){ vec2 q = p / s, i = floor(q), r = q - i - .5; vec2 h = hash22(i + t), g = hash22(i * 1.7 + t + 31.) - .5; vec3 n = normalize(N + vec3(h.x - .5, 0., h.y - .5) * 1.05); r -= g * .5; return smoothstep(.99845, .99985, dot(n, H)) * smoothstep(.13, .02, dot(r, r)) * (.25 + 1.5 * h.x * h.x); }
float pirilti(vec2 p, float px, vec3 N, vec3 H){ float o = log2(max(px, .003) * 170.), f = floor(o), s = .01 * exp2(f); return mix(kristal(p, s, N, H, f * 17.), kristal(p, s * 2., N, H, f * 17. + 17.), o - f); }
/* güneşin hemen arkasındaki ince sırt ve korniş: gölge çizgisinin az altı, engel çok yakın. Işık karın içinden mavi süzülür */
float inceSirt(vec3 P){ vec4 a = arz(P.xz); float d = a.y - P.y; return smoothstep(3.4, .3, d) * smoothstep(-1.2, .3, d) * smoothstep(1.6, 1.0, a.w); }
/* karın kendi ışığı: gölgede gökten gelen ışık tane tane saçılır, kırmızısı yutulur; güneşli karın sektirdiği ışık çevresini alttan aydınlatır */
vec3 karGolge(vec3 c, vec3 sn, vec3 N, float g, float ao){ return c + sn * ortam(N) * ao * vec3(-.10, -.015, .11) * (1. - g); }
vec3 karSekme(vec3 P, vec3 N, vec3 dr, float ao){ float z = arz(P.xz).z; return dr * uGunRenk * vec3(.80, .84, .88) * (max(uGunYon.y, .05) * .26 / PI) * (.55 - .45 * N.y) * ao * z; }
`;
  /* ---------------- zemin ---------------- */
  K.zemin = ZEMIN => `in vec3 vP, vN; in vec4 vB; uniform sampler2D uRenk, uKatman; uniform vec3 uKaya, uKaya2; uniform float uKendi; uniform sampler2D uYol; uniform vec4 uYolK[7], uYolO[7];
${ZEMIN}
${ORTAK}
Kt es0(vec2 p, vec2 gx, vec2 gy, float s){ Kt a = al(0, p, gx, gy, s * ok3.x), b = al(0, p + 31.7, gx, gy, s * ok3.y); return Kt(mix(a.l, b.l, ok3.z), mix(a.n, b.n, ok3.z), mix(a.h, b.h, ok3.z)); }
Kt es3(vec2 p, vec2 gx, vec2 gy, float s){ Kt a = al2(3, p, gx, gy, s * ok3.x), b = al2(3, p + 23.1, gx, gy, s * ok3.y); return Kt(mix(a.l, b.l, ok3.z), mix(a.n, b.n, ok3.z), mix(a.h, b.h, ok3.z)); }
#ifdef GECIS
uniform vec2 uGec;
#endif
void main(){
#ifdef GECIS
  { float d = pikselGur(); if (uGec.y > 0. ? d < uGec.x : d >= uGec.x) discard; }
#endif
  vec3 P = vP, N0 = normalize(vN), dx = dFdx(P), dy = dFdy(P), Ng = normalize(cross(dx, dy)); Ng *= sign(dot(Ng, N0) + 1e-5); float uz = distance(P, uGoz), bias = exp2(uEkran.w); dx *= bias; dy *= bias; vec2 uv = haritaUv(P.xz); vec4 k = texture(uKatman, uv, uEkran.w), yk = texture(uYanik, uv);
#ifdef UCUZ
  { float n1 = gurultu(P.xz * .11 + P.y * .07) * .6 + gurultu(P.xz * .43) * .4, kr = smoothstep(-.07, .07, N0.y - mix(.93, .50, k.r) + (n1 - .5) * .34) * (1. - smoothstep(.25, .7, yk.r)); vec3 c = mix(katRenk(P, uKaya, uKaya2, .5) * (.7 + .6 * n1), vec3(.84, .86, .89), kr); c = mix(c, vec3(.34, .50, .60), smoothstep(.3, .7, vB.y) * .8); float g = vB.z; Yuzey y = yuzey(P, N0, c, .9); y.ao = vB.x; oRenk = cik(sis(karGolge(isikla(y, g), c * kr, N0, g, vB.x), P)); }
#else
  { float o = clamp(log2(max(uz, 1.) / 110.), 0., 4.5); ok3 = vec3(exp2(-floor(o)), exp2(-floor(o) - 1.), fract(o)); }
  float dik = smoothstep(.84, .64, N0.y); vec3 Ny = N0; N0 = normalize(mix(N0, Ng, .34 * dik)); float gr = gurultu(P.xz * .31 + P.y * .11) * .6 + gurultu(P.xz * 1.3 - P.y * .5) * .4, gb = gurultu(P.xz * .046 + P.y * .031), ac = 1. - dik * .92;
  /* yerleşimler: r çiğnenmiş kar, g tekerlek ve kızak izi, b çamur (0.5 m'lik ayrı resim) */
  vec3 yl = vec3(0.);
#ifndef SADE
  if (Ny.y > .72 && uz < 900.) for (int i = 0; i < 7; i++) { vec2 q = (P.xz - uYolK[i].xy) * uYolK[i].z + .5; if (q.x > .004 && q.y > .004 && q.x < .996 && q.y < .996) { float s = uYolK[i].z * uYolO[i].z; yl = max(yl, textureGrad(uYol, uYolO[i].xy + q * uYolO[i].z, dx.xz * s, dy.xz * s).rgb * smoothstep(.72, .80, Ny.y)); } }
#endif
  float erime = smoothstep(.10, .55, yk.r + (gr - .5) * .25), esik = mix(.94, .50, k.r) + erime * .9 + dik * (.09 + .26 * smoothstep(.40, .64, gurultu(P.xz * .0137 + P.y * .0071 + 21.) * .6 + gb * .4)), kesin = Ny.y - esik; /* kesin > .3: her yer kar, kaya dokusu hiç okunmaz */
  float l = 1., h = .8, iri = 1., bzc = 0.; vec3 n = vec3(0.); vec3 an = abs(N0); float xz = smoothstep(.38, .62, an.x / (an.x + an.z + 1e-4));
  if (kesin < .30) { l = 0.; h = 0.; iri = 0.; float yak = smoothstep(420., 150., uz);
    if (dik > .01) { if (xz > .01) { vec2 p = vec2(P.z, -P.y), gx = vec2(dx.z, -dx.y), gy = vec2(dy.z, -dy.y); Kt a = al(0, p, gx, gy, 1.), b = Kt(1., vec2(0.), 1.), e = EK(es0(p + 17., gx, gy, .41)); if (yak > .01) { b = al(1, p + 3.7, gx, gy, 1.); b.l = mix(1., b.l, yak); b.n *= yak; b.h = mix(1., b.h, yak); } float w = xz * dik; l += w * a.l * b.l * mix(1., e.l, .8); h += w * a.h * b.h * mix(1., e.h, .6); iri += w * e.l; bzc += w * smoothstep(1.55, 2.0, b.l); vec2 q = (a.n + b.n * .75 + e.n * 1.05) * w; n += vec3(0., -q.y, q.x); }
      if (xz < .99) { vec2 p = vec2(P.x, -P.y), gx = vec2(dx.x, -dx.y), gy = vec2(dy.x, -dy.y); Kt a = al(0, p + 9.3, gx, gy, 1.), b = Kt(1., vec2(0.), 1.), e = EK(es0(p + 31., gx, gy, .41)); if (yak > .01) { b = al(1, p, gx, gy, 1.); b.l = mix(1., b.l, yak); b.n *= yak; b.h = mix(1., b.h, yak); } float w = (1. - xz) * dik; l += w * a.l * b.l * mix(1., e.l, .8); h += w * a.h * b.h * mix(1., e.h, .6); iri += w * e.l; bzc += w * smoothstep(1.55, 2.0, b.l); vec2 q = (a.n + b.n * .75 + e.n * 1.05) * w; n += vec3(q.x, -q.y, 0.); } }
    if (dik < .99) { float w = 1. - dik; vec2 p = P.xz, gx = dx.xz, gy = dy.xz; Kt b = al(1, p, gx, gy, .8), e = EK(es0(p.yx, gx.yx, gy.yx, .5)); l += w * b.l * mix(1., e.l, .7); h += w * b.h * e.h; iri += w; bzc += w * smoothstep(1.55, 2.0, b.l); n += vec3(b.n.x + e.n.y, 0., b.n.y + e.n.x) * w; } }
  /* ---- kaya: katmanların rengi, su izleri, çatlakta buz, ıslak ve sırlı yüz */
  vec3 Nk = normalize(N0 + n), zr = texture(uRenk, uv, uEkran.w).rgb, tas = mix(zr, katRenk(P, uKaya, uKaya2, smoothstep(1400., 300., uz)), max(dik, .35)); vec3 c = tas * l; float iz = gurultu(vec2(mix(P.x, P.z, xz) * .21, P.y * .016)) * .6 + gurultu(vec2(mix(P.x, P.z, xz) * .73, P.y * .034 + 5.)) * .4; c *= 1. - .55 * smoothstep(.52, .78, iz + (gb - .5) * .3) * dik;
  float pu = mix(.84, .42, smoothstep(.45, .75, iz) * dik); float sir = bzc * (1. - erime); c = mix(c, vec3(.36, .43, .49) * (.7 + .3 * l), sir * .62); pu = mix(pu, .22, sir);
  /* ---- kar: yüzü yukarı bakan her çıkıntıda durur; oyukta çok, rüzgârın süpürdüğü yerde az. Kalınlığı kenarda yüzeyi kabartır */
  float yum = .045 + min(uz * .00006, .10) + .11 * smoothstep(34., 4., uz), km = max(mix(Nk.y, Ny.y, smoothstep(.60, .80, Ny.y) * .72), Ny.y * .75) - esik + (gr - .5) * .15 + (gb - .5) * .20 + (.62 - h) * .30 * step(kesin, .30), kr = smoothstep(-yum, yum, km); kr = max(kr, .30 * smoothstep(.0, .45, Nk.y + (gr - .5) * .5) * smoothstep(-.52, -.05, km) * (1. - erime)); /* kayaya serpilmiş toz kar */
  float krx = dFdx(kr), kry = dFdy(kr); /* türevler koşulun dışında */
  float ms = h, tepki = 0., gecir = 0.; vec3 sn = vec3(.84, .86, .885), Ns = Ny;
  if (kr > .004) { vec2 pw = rzP(P.xz), gx = rzP(dx.xz), gy = rzP(dy.xz); float yk1 = smoothstep(420., 130., uz), yat = smoothstep(.62, .90, Ny.y); Kt a = Kt(1., vec2(0.), 1.), e = es3(pw, gx, gy, 1.);
#ifndef SADE
    if (yk1 > .01) { a = al(2, pw, gx, gy, 1.); a.l = mix(1., a.l, yk1); a.n *= yk1; a.h = mix(1., a.h, yk1); }
#endif
    float cos1 = mix(.45, 1.05, smoothstep(.34, .66, gurultu(P.xz * .0061 + 11.) * .6 + gb * .4)); vec2 q = (a.n * mix(.5, .85, yat) + e.n * mix(.55, .85, yat)) * cos1; Ns = normalize(Ny + rzN(q));
    /* dik karda akma olukları: yamaç aşağı inen ince sırtlar */
    float eg = smoothstep(.92, .74, Ny.y) * (1. - .8 * dik); if (eg > .02) { float s = mix(P.x, P.z, xz), t = P.y * .9; vec2 g1 = vec2(s * .20 + gb * 3., t * .018), g2 = vec2(s * .062 + 7., t * .007); float o1 = gurultu(g1 + vec2(.45, 0.)) - gurultu(g1 - vec2(.45, 0.)), o2 = gurultu(g2 + vec2(.4, 0.)) - gurultu(g2 - vec2(.4, 0.)); float oq = (o1 * .55 * smoothstep(1500., 300., uz) + o2 * .75) * eg; Ns = normalize(Ns - mix(vec3(oq, 0., 0.), vec3(0., 0., oq), xz)); }
    sn *= mix(1., a.l, .85) * mix(1., e.l, .8); float kabuk = smoothstep(.50, .72, gb * .55 + gurultu(P.xz * .013 + 40.) * .45) * yat; float ks = a.h * mix(1., e.h, .8);
    /* çiğnenmiş kar, iz, çamur */
#ifndef SADE
    if (yl.r + yl.g > .02) { float t0 = gurultu(P.xz * 3.1), t1 = gurultu(P.xz * 7.7); sn = mix(sn, vec3(.60, .605, .62) * (.80 + .30 * t0), yl.r * .8); sn = mix(sn, vec3(.33, .37, .43) * (.75 + .4 * t1), yl.g * .7); sn = mix(sn, vec3(.135, .108, .082) * (.7 + .6 * t0), yl.b * smoothstep(.25, .7, t1 * .5 + yl.b * .6)); Ns = normalize(Ns + vec3(t0 - .5, 0., t1 - .5) * .55 * yl.r); ks *= 1. - .35 * yl.g; kabuk *= 1. - yl.r; }
#endif
    /* kenar: örtü bittiği yerde yuvarlanır (ekran türevinden kabartı) */
    if (uz < 700. && kr < .995 && kesin < .30) { float hx = krx, hy = kry, kl = .30 * smoothstep(700., 200., uz); vec3 r1 = cross(dy, Ns), r2 = cross(Ns, dx); float dt = dot(dx, r1); Ns = normalize(abs(dt) * Ns - sign(dt) * kl * (clamp(hx, -.5, .5) * r1 + clamp(hy, -.5, .5) * r2)); }
    c = mix(c, sn, kr); pu = mix(pu, mix(.88, .50, kabuk), kr); ms = mix(ms, .40 + .60 * ks, kr); h = mix(h, .45 + .55 * ks, kr); }
  vec3 Nn = normalize(mix(Nk, Ns, kr));
  /* ---- moloz: çığ blokları, taşlı yamaç eteği */
  float w = k.b * (1. - dik) * (1. - erime * .5); if (w > .03) { Kt a = al2(5, P.xz, dx.xz, dy.xz, 1.); w = smoothstep(.35, .65, w + (a.h - .6) * .5 + (gr - .5) * .3); float ta = smoothstep(.62, .42, a.l); vec3 f = mix(vec3(.82, .845, .875) * min(a.l, 1.15), zr * 1.3, ta * .92); c = mix(c, f, w); Nn = normalize(mix(Nn, Ny + vec3(a.n.x, 0., a.n.y) * 1.2, w)); h = mix(h, a.h, w); ms = mix(ms, a.h, w); pu = mix(pu, .86, w); kr = mix(kr, 1. - ta, w); }
  /* ---- buz: donmuş şelale (köşede pişmiş pay, yandan bakan doku) ve üstten görünen buz (dere, kıyı, buzul yaması) */
  float bs = smoothstep(.30, .62, vB.y + (gr - .5) * .34 + (iri - 1.) * .10 * dik) * smoothstep(.93, .80, Ny.y), bu = smoothstep(.35, .62, k.g + (gr - .5) * .35) * (1. - dik * .7) * (1. - smoothstep(.55, .75, gb + k.r * .12) * .8), bz = max(bs, bu) * (1. - erime * .6);
  if (bz > .01) { vec3 bn = vec3(0.); float bl = 0., bh = 0.; if (bs > .01) { vec2 p = xz > .5 ? vec2(P.z, -P.y) : vec2(P.x, -P.y), gx = xz > .5 ? vec2(dx.z, -dx.y) : vec2(dx.x, -dx.y), gy = xz > .5 ? vec2(dy.z, -dy.y) : vec2(dy.x, -dy.y); Kt a = al2(4, p, gx, gy, 1.), e = EK(al2(4, p + 3.3, gx, gy, 2.6)); e.n *= smoothstep(160., 40., uz); e.l = mix(1., e.l, .5 * smoothstep(160., 40., uz)); bl += a.l * e.l * bs; bh += a.h * e.h * bs; vec2 q = (a.n + e.n * .8) * bs; bn += xz > .5 ? vec3(0., -q.y, q.x) : vec3(q.x, -q.y, 0.); }
    if (bu > .01) { Kt a = al(2, rzP(P.xz), rzP(dx.xz), rzP(dy.xz), .7); float t = gurultu(P.xz * .57 + 9.), wu = bu * (1. - bs); bl += (.55 + .5 * t) * wu; bh += wu; bn += rzN(a.n * .35) * wu; }
    float be = bs + bu * (1. - bs); bl /= max(be, .01); bh /= max(be, .01); vec3 bc = mix(vec3(.085, .185, .250), vec3(.57, .685, .755), smoothstep(.35, 1.25, bl + (gb - .5) * .7)); bc = mix(bc, vec3(.84, .87, .90), smoothstep(.42, .66, normalize(Ny + bn).y + (gr - .5) * .35) * .85 * bs); c = mix(c, bc, bz * .94); Nn = normalize(mix(Nn, Ny + bn * .95, bz)); pu = mix(pu, mix(.12, .36, smoothstep(.6, 1.4, bl)), bz); gecir = .20 * bz; h = mix(h, bh, bz); ms = mix(ms, .55 + .45 * bh, bz); kr *= 1. - bz * .9; }
  /* ---- yanık: kar erir, altından ıslak kaya ve su çıkar */
  if (yk.r > .02) { float su = smoothstep(.15, .5, yk.r) * smoothstep(.97, .995, Ny.y) * smoothstep(.45, .6, gb); c *= 1. - .55 * erime * (1. - kr); pu = mix(pu, .20, erime * (1. - kr) * (.5 + .5 * su)); Nn = normalize(mix(Nn, Ny, su * .8)); float ku = smoothstep(.55, .95, yk.r + (gr - .5) * .4) * (1. - kr); c = mix(c, vec3(.018, .017, .017), ku * .7); }
  { vec3 nx = dFdx(Nn), ny = dFdy(Nn); float a = pu * pu; pu = sqrt(sqrt(min(a * a + min(.6 * (dot(nx, nx) + dot(ny, ny)), .20), 1.))); } /* pikselin içindeki yön dağılımı pürüze eklenir: tek tek pikseller yanmaz */
  Yuzey y = yuzey(P, Nn, max(c, vec3(.004)), clamp(pu, .1, 1.)); y.ao = vB.x * mix(1., h * h, .68) * mix(1., .88, kr); y.gecir = gecir; y.gecRenk = vec3(.18, .39, .50);
  float g = vB.z; if (uGolge.y > .5) { vec2 q = abs((uG1M * vec4(P, 1.)).xy - .5), e = smoothstep(vec2(.5), vec2(.42), q); g = mix(g, vB.w, e.x * e.y * uKendi); if (g > .004) g *= golgeUzak(P + Ny * uGolge.w); } if (uGolge.x > .5 && g > .004) g *= golgeYakin(P + Ny * uGolge.z);
  g *= clamp(abs(dot(Nn, uGunYon)) + 2.3 * ms * ms - .72, 0., 1.); vec3 is = isikla(y, g), dr = y.renk; is = karGolge(is, dr * max(kr, bz * .6), Nn, g, y.ao); is += karSekme(P, Nn, dr, y.ao);
  float nl = dot(Nn, uGunYon); if (kr > .1) { float in1 = inceSirt(P) * kr * smoothstep(.35, -.25, nl) * (1. - g); is += uGunRenk * vec3(.27, .355, .43) * in1 * .34; }
#ifndef SADE
  if (kr > .3 && g > .02 && uz < 320.) { vec3 V = normalize(uGoz - P), H = normalize(V + uGunYon); float pr = pirilti(P.xz + P.y * .7, uz * uEkran.z, normalize(mix(Ny, Nn, .5)), H) * smoothstep(320., 120., uz) * kr * g; is += uGunRenk * pr * 9. * mix(vec3(1.), vec3(.8, 1., 1.2), hash12(floor(P.xz * 9.))); tepki = min(pr * 2., 1.); }
#endif
  if (yk.b > .004) is += c * vec3(8.5, 2.7, .48) * (yk.b * y.ao * (.86 + .14 * sin(uZaman.x * 9. + P.x * .21) * sin(uZaman.x * 6.1 + P.z * .17)) / PI); if (yk.g > .01) { float t1 = gurultu(P.xz * 1.1 + 3.), t2 = gurultu(P.xz * 5.3 + uZaman.x * .25), k0 = yk.g * 1.1 - .70 + t1 * .5 + (t2 - .5) * .6, kz = smoothstep(.12, .75, k0) * (1. - kr); is += (vec3(3.2, .42, .035) * kz + vec3(3.4, 1.5, .28) * kz * kz * kz * kz) * (.72 + .28 * sin(uZaman.x * 2.1 + t1 * 40.)); }
  oRenk = cikT(sis(is, P), tepki);
#endif
}`;
  /* ---------------- uzak halka: 2-14 km. bilgi: göğe açıklık, güneş, ağaç payı, kar payı ---------------- */
  K.halka = ZEMIN => `in vec3 vP, vN; in vec4 vB; uniform vec3 uKaya, uKaya2, uAgac;
${ZEMIN}
${ORTAK}
Kt es0(vec2 p, vec2 gx, vec2 gy, float s){ Kt a = al(0, p, gx, gy, s * ok3.x), b = al(0, p + 31.7, gx, gy, s * ok3.y); return Kt(mix(a.l, b.l, ok3.z), mix(a.n, b.n, ok3.z), mix(a.h, b.h, ok3.z)); }
void main(){ vec3 N0 = normalize(vN), N = N0; vec2 p = vP.xz; float uz = distance(vP, uGoz), a = gurultu(p * .0071 + 3.), b = gurultu(p * .023 + vP.y * .011), c0 = gurultu(p * .071 + vP.y * .03), x2 = smoothstep(.44, .56, abs(N0.x) / (abs(N0.x) + abs(N0.z) + 1e-4)), eg = smoothstep(.985, .90, N0.y), h = 1., l = 1.;
  /* oluklar ve sırtlar: üçgenler seyrek, biçimi gürültü tamamlar */
#define OLUK(q) (gurultu(vec2((q).x * .021, (q).y * .0042)) * .62 + gurultu(vec2((q).x * .055, (q).y * .0095)) * .38)
#ifndef AYNA
  { vec2 k1 = p + (vec2(b, a) - .5) * 60., k2 = p.yx + (vec2(b, a) - .5) * 60.; float o1 = x2 < .99 ? OLUK(k1 + vec2(7., 0.)) - OLUK(k1 - vec2(7., 0.)) : 0., o2 = x2 > .01 ? OLUK(k2 + vec2(7., 0.)) - OLUK(k2 - vec2(7., 0.)) : 0.; N = normalize(N - vec3(o1 * (1. - x2), 0., o2 * x2) * (2.0 * eg)); }
#endif
  vec3 Nt = N;
#ifndef UCUZ
  { float o = clamp(log2(max(uz, 1.) / 110.), 0., 4.5), bi = exp2(uEkran.w); ok3 = vec3(exp2(-floor(o)), exp2(-floor(o) - 1.), fract(o)); vec3 dx = dFdx(vP) * bi, dy = dFdy(vP) * bi; vec2 q = x2 > .5 ? vec2(vP.z, -vP.y) : vec2(vP.x, -vP.y), gx = x2 > .5 ? vec2(dx.z, -dx.y) : vec2(dx.x, -dx.y), gy = x2 > .5 ? vec2(dy.z, -dy.y) : vec2(dy.x, -dy.y); float w = smoothstep(.93, .78, N0.y); if (w > .01) { Kt k = es0(q, gx, gy, .41); l = mix(1., k.l, w); h = mix(1., k.h, w); vec2 d = k.n * (1.15 * w); Nt = normalize(N + (x2 > .5 ? vec3(0., -d.y, d.x) : vec3(d.x, -d.y, 0.))); } }
#endif
  float esik = mix(.95, .63, vB.w), km = max(Nt.y, N0.y * .8) - esik + (b - .5) * .16 + (c0 - .5) * .14 + (.6 - h) * .2, yum = .06 + min(uz * .00001, .08), kr = smoothstep(-yum, yum, km);
  vec3 c = katRenk(vP, uKaya, uKaya2, .3) * l * (.75 + .5 * c0); vec3 sn = vec3(.84, .86, .885) * (.94 + .12 * a); c = mix(c, sn, kr); N = normalize(mix(Nt, N, kr)); float w = smoothstep(.30, .62, vB.z * .85 + (b - .5) * .5 + (c0 - .5) * .45); c = mix(c, mix(uAgac, vec3(.42, .46, .50), smoothstep(.45, .75, c0 + (b - .5) * .4) * .55) * (.7 + .7 * c0), w * .88); kr *= 1. - w;
  Yuzey y = yuzey(vP, N, max(c, vec3(.004)), .9); y.ao = vB.x * mix(1., .75, w) * mix(1., h, .5); float g = vB.y * clamp(abs(dot(N, uGunYon)) + 2.3 * h * h - .72, 0., 1.); vec3 is = karGolge(isikla(y, g), c * max(kr, .3), N, g, y.ao); is += c * uGunRenk * (.035 * (1.2 - N.y) * y.ao); oRenk = cik(sis(is, vP)); }`;
  /* ---------------- serbest taşlar: üstünde kar külahı ---------------- */
  K.tas = DON => `in vec3 vP; in vec2 vU; in vec4 vQ; in float vT; uniform sampler2D uTas, uRenk; uniform sampler2DArray uDoku; uniform vec4 uKaro[6], uUst; uniform vec3 uKaya, uKaya2; ${DON}
${ORTAK}
void main(){ vec3 P = vP; vec4 t = texture(uTas, vU, uEkran.w), dq = normalize(vQ); vec3 N = normalize(don(dq, t.rgb * 2. - 1.)), Ng = N, an = abs(N), dx = dFdx(P) * exp2(uEkran.w), dy = dFdy(P) * exp2(uEkran.w); float l = 1., h = 1., gr = gurultu(P.xz * .9 + P.y);
#ifndef UCUZ
  { vec2 p, gx, gy; float s = uKaro[1].x * 1.6; vec3 T1, T2; if (an.y > .62) { p = P.xz; gx = dx.xz; gy = dy.xz; T1 = vec3(1, 0, 0); T2 = vec3(0, 0, 1); } else if (an.x > an.z) { p = vec2(P.z, -P.y); gx = vec2(dx.z, -dx.y); gy = vec2(dy.z, -dy.y); T1 = vec3(0, 0, 1); T2 = vec3(0, -1, 0); } else { p = vec2(P.x, -P.y); gx = vec2(dx.x, -dx.y); gy = vec2(dy.x, -dy.y); T1 = vec3(1, 0, 0); T2 = vec3(0, -1, 0); } vec4 d = textureGrad(uDoku, vec3((p + vT * 7.) * s, 1.), gx * s, gy * s); l = d.r * d.r / uKaro[1].w; h = d.a; vec2 q = (d.gb * 2. - 1.) * .8; N = normalize(N + T1 * q.x + T2 * q.y); }
#endif
  vec4 yk = texture(uYanik, haritaUv(P.xz)); float er = smoothstep(.10, .5, yk.r); vec3 c = mix(uKaya, uKaya2, smoothstep(.2, .9, vT * .7 + gr * .3)) * (.75 + .5 * fract(vT * 17.3)) * l * mix(.66, 1.06, t.a); float km = max(N.y, Ng.y) + (gr - .5) * .35 + (t.a - .7) * -.25 - .56 - er, kr = smoothstep(-.07, .07, km); c = mix(c, uUst.rgb, kr); N = normalize(mix(N, Ng, kr * .85)); float pu = mix(mix(.8, .34, er), .85, kr);
  Yuzey y = yuzey(P, N, max(c, vec3(.004)), pu); y.ao = t.a * mix(h, 1., kr) * mix(.55, 1., arz(P.xz).z); float g = gunes(P, N); vec3 is = karGolge(isikla(y, g), c * kr, N, g, y.ao); is += karSekme(P, N, c, y.ao); oRenk = cik(sis(is, P)); }`;
  /* ---------------- donmuş göl (js/14-su.js, 'karli' hali): kara saydam buz, içinde katman katman çatlaklar ve donmuş kabarcıklar, üstünde rüzgârın serdiği kar ----------------
     uBuz (su_buz.png): R çatlak, G kabarcık ve kılcal kırık, B kar örtüsü. Ayna geçişi suyunki ile aynıdır. uEtk.z / uUzk.x: pençenin ve düşen şeylerin buzda açtığı beyaz izler */
  K.golVS = `in vec3 position; in vec4 aP; out vec3 vP; void main(){ vP = vec3(aP.x + position.x * aP.z, 0., aP.y + position.y * aP.z); gl_Position = uGP * vec4(vP, 1.); }`;
  K.gol = (EB, IB) => `in vec3 vP; uniform sampler2D uBuz, uAyna, uEtk, uUzk, uHare; uniform highp sampler2D uAynaD; uniform mat4 uAGP; uniform vec4 uAyK, uAy, uEtM, uKirik[6];
${ORTAK}
float aynaUzak(vec2 uv, vec3 yon){ float z = textureLod(uAynaD, uv, 0.).r; if (z > .999999) return 9000.; float p = uAyK.w * yon.y - z * 2. * dot(yon, uAyK.xyz); return p < 1e-5 ? 9000. : min(uAyK.w * uAy.z / p, 9000.); }
void main(){
  vec3 P = vP, V = uGoz - P; float L = length(V); V /= L; vec2 p = P.xz, px = dFdx(p), py = dFdy(p); vec4 az = arz(p); float der = max(-az.x, 0.), kiyi = smoothstep(4.5, .2, der); vec2 pw = rzP(p), pwx = rzP(px), pwy = rzP(py), kir = V.xz / max(V.y, .22) * .76; /* buzun içindeki derinlik göze eğik görünür */
  /* örtü: rüzgâr boyunca uzanan kar şeritleri ve yığınları; ortada seyrek, kıyıda ve batı ucunda çok */
  float b0 = gurultu(p * .0062 + 3.), b1 = textureGrad(uBuz, pw * vec2(1. / 260., 1. / 170.), pwx * vec2(1. / 260., 1. / 170.), pwy * vec2(1. / 260., 1. / 170.)).b, b2 = textureGrad(uBuz, pw / 47. + .3, pwx / 47., pwy / 47.).b, ort = b1 * .62 + b2 * .38 + (b0 - .5) * .22 + kiyi * .34 + smoothstep(9., 1., der) * .07, kr = smoothstep(.625, .67, ort), serpi = smoothstep(.50, .66, ort) * (.35 + .65 * b2);
  /* yanık ve patlama: buz erir, kenarı beyaz kırık, içi kara su */
  vec4 yk = texture(uYanik, haritaUv(p)); float gy = gurultu(p * .9) * .5 + gurultu(p * 2.3) * .3, eri = smoothstep(.42, .55, yk.r + (gy - .4) * .4), er2 = smoothstep(.10, .42, yk.r + (gy - .4) * .3) * (1. - eri); kr *= 1. - smoothstep(.05, .30, yk.r); serpi *= 1. - eri;
  /* kırık: ağır bir şey düşünce buz yıldız gibi çatlar, ortası dişli bir su deliği olur; yarım dakikada gri ve ince yeniden donar. uKirik: x z yarıçap doğum anı */
  float yildiz = 0., ince = 0.; for (int i = 0; i < 6; i++) { vec4 q = uKirik[i]; if (q.z <= 0.) continue; float ya = uZaman.x - q.w; vec2 d = p - q.xy; float r = length(d) / q.z; if (r > 6. || ya < 0. || ya > 90.) continue; float an = atan(d.y, d.x), fi = float(i) * 7.3 + q.x, k0 = gurultu(vec2(an * 1.9 + fi, 2.)) * .55 + gurultu(vec2(an * 6.1 + fi, 5.)) * .30, rr = .62 + .75 * k0, ac = smoothstep(0., .12, ya), dn = smoothstep(18., 42., ya); float su = (1. - smoothstep(rr - .05, rr + .03, r / max(ac, .05))); eri = max(eri, su * (1. - dn)); ince = max(ince, su * dn); er2 = max(er2, smoothstep(rr + .45, rr, r) * (1. - su) * .9 * (1. - .7 * dn)); float dal = abs(fract(an * 11. / TAU + gurultu(vec2(r * 1.3, fi)) * .20 + fi) - .5) * r * q.z * .57, uzn = 2.2 + 3.6 * hash12(vec2(floor(an * 11. / TAU + gurultu(vec2(r * 1.3, fi)) * .20 + fi), fi)); yildiz = max(yildiz, smoothstep(.16, .03, dal) * smoothstep(uzn, uzn * .55, r) * step(rr, r) * smoothstep(0., .25, ya) * (1. - .8 * dn)); float hl = abs(r - rr - 1.15 - .5 * k0) * q.z; yildiz = max(yildiz, smoothstep(.13, .02, hl) * .6 * (1. - dn)); kr *= 1. - su; serpi *= 1. - su; }
  /* izler */
  vec2 ed = abs(p - uEtM.xy), ud = abs(p - uEtM.zw); float ey = smoothstep(${EB / 2}., ${EB / 2 - 6}., max(ed.x, ed.y)), uy = smoothstep(${IB / 2}., ${IB / 2 - 50}., max(ud.x, ud.y)), izs = max(texture(uEtk, p / ${EB}.).z * ey, texture(uUzk, p / ${IB}.).x * uy * mix(1., .4, ey));
  /* çatlaklar: iki derinlikte üst üste; büyük çatlak aşağı doğru soluk bir perde gibi iner */
  float c0 = textureGrad(uBuz, p / 56., px / 56., py / 56.).r, c1 = textureGrad(uBuz, (p - kir * .30) / 56., px / 56., py / 56.).r, c2 = textureGrad(uBuz, (p - kir * .75) / 56., px / 50., py / 50.).r; vec2 q2 = mat2(.8, .6, -.6, .8) * p; float d0 = textureGrad(uBuz, q2 / 19., mat2(.8, .6, -.6, .8) * px / 19., mat2(.8, .6, -.6, .8) * py / 19.).r, uz1 = smoothstep(260., 60., L), kab = 0.;
  if (uz1 > .01) { vec2 k1 = (p - kir * .16) / 14., k2 = (p - kir * .42) / 21. + .37; kab = (textureGrad(uBuz, k1, px / 14., py / 14.).g + textureGrad(uBuz, k2, px / 21., py / 21.).g * .55) * uz1; }
  float sis1 = gurultu((p - kir * .5) * .055 + 9.) * .6 + gurultu((p - kir * .9) * .19) * .4, uzc = smoothstep(1400., 350., L);
  vec3 ic = mix(vec3(.0050, .0112, .0165), vec3(.023, .049, .064), smoothstep(.45, .85, sis1)); ic += vec3(.20, .265, .285) * c1 * .80 * uzc + vec3(.11, .18, .205) * c2 * .75 * uzc + vec3(.21, .27, .29) * kab * .6; ic = mix(ic, vec3(.004, .010, .013), eri);
  float yuz = clamp(c0 * 1.15 * uzc + d0 * .55 * uz1 + er2 * .9 + izs * 1.1 + yildiz + ince * .22, 0., 1.) * (1. - eri), g = gunes(P, vec3(0., 1., 0.)); vec3 isk = ortam(vec3(0., 1., 0.)), gu = uGunRenk * (g * max(uGunYon.y, .05) / PI);
  /* yüzey: buz dalgası, çatlak dudağı; buzlanmış yerde pürüz artar */
  vec4 h1 = texture(uHare, p * .021), h2 = texture(uHare, p.yx * .083 + .2); vec2 s = (h1.xy - .5) * .010 + (h2.xy - .5) * .016 * smoothstep(420., 60., L); if (eri > .01) s += eri * vec2(gurultu(p * 1.7 + uZaman.x * .7) - .5, gurultu(p * 1.9 - uZaman.x * .6 + 7.) - .5) * .10; float don = clamp(serpi * .75 + yuz * .5 + smoothstep(.5, .8, sis1) * .12, 0., 1.), pu = mix(.055, .42, don), a2v = pu * pu * pu * pu, sg = pu * pu * .5 + .0025;
  vec3 N = normalize(vec3(s.x, 1., s.y)); float nv = max(dot(N, V), .02); vec3 R = reflect(-V, N); R.y = abs(R.y) + .002; R = normalize(R); float F = .02 + .98 * pow(1. - nv, 5.) * mix(1., .45, don);
  vec3 Th = exp(-sisKalin(-V, L) * SIS_RENK), f0 = (sisRenk(-V) + gunesSac(-V)) * (1. - Th), gk = gokKure(R, 6. * sqrt(pu * .55)) * Th + f0, yn = gk;
  if (uAy.x > 0.) { vec3 ea = vec3(uGoz.x, -uAy.z - uAy.y, uGoz.z), y0 = P - ea; float L0 = length(y0); y0 /= L0; vec4 q = uAGP * vec4(P, 1.); float D = max(aynaUzak(clamp(q.xy / q.w * .5 + .5, 0., 1.), y0) - L0, .2); q = uAGP * vec4(P + R * D, 1.); vec2 u0 = q.xy / q.w * .5 + .5; vec3 yan = normalize(cross(R, vec3(0., 1., 0.)) + vec3(1e-5, 0., 0.)), ust = cross(yan, R); vec4 qd = q + uAGP * vec4(ust * (2. * sg * D), 0.), qy = q + uAGP * vec4(yan * (2. * sg * max(V.y, .05) * D), 0.); vec2 gd = (qd.xy / qd.w * .5 + .5 - u0) * 2., gy2 = (qy.xy / qy.w * .5 + .5 - u0) * 2., pp = 1.2 / vec2(textureSize(uAyna, 0)); gd = sign(gd + 1e-7) * max(abs(gd), vec2(0., pp.y)); gy2 = sign(gy2 + 1e-7) * max(abs(gy2), vec2(pp.x, 0.));
    vec2 kn = smoothstep(vec2(-.22), vec2(-.04), u0) * smoothstep(vec2(1.22), vec2(1.04), u0); vec3 yr = textureGrad(uAyna, clamp(u0, vec2(.004), vec2(.996)), gy2, gd).rgb; yr = mix(yr, yr * Th + f0, smoothstep(2500., 7000., D)); yn = mix(gk, yr, kn.x * kn.y * uAy.x); }
  vec3 par = vec3(0.); if (g > .002) { vec3 H = normalize(V + uGunYon); float nh = max(dot(N, H), 0.), vh = max(dot(V, H), 0.); par = uGunRenk * (g * (.02 + .98 * pow(max(1. - vh, 0.), 5.)) * max(uGunYon.y, .01) * min(ggx(nh, max(pu * pu, .012)), 700.) * smith(nv, max(uGunYon.y, .05), pu * pu)); }
  vec3 ici = ic * (isk + gu * 1.6) * PI * .32, yus = vec3(.62, .69, .73) * (isk + gu) * yuz; vec3 c = mix(ici, vec3(.70, .75, .785) * (isk + gu) * .8, serpi * .42) + yus * .55; c = c * (1. - F) * Th + yn * F + par * Th + f0 * (1. - F);
  /* kar: kalınlığı kenarda kabarır, üstünde kırışık ve pırıltı */
  float tepki = 0.; kr = max(kr, smoothstep(.55, .95, izs) * .8 * (1. - eri)); if (kr > .004) { vec2 g7 = pwx / 47., g8 = pwy / 47., u7 = pw / 47. + .3; float k0 = textureGrad(uBuz, pw / 9.7, pwx / 9.7, pwy / 9.7).b, e7 = max(.30, L * .004), bu = textureGrad(uBuz, u7 + vec2(e7 / 47., 0.), g7, g8).b, bv = textureGrad(uBuz, u7 + vec2(0., e7 / 47.), g7, g8).b, ka = smoothstep(.80, .64, ort) * smoothstep(600., 150., L); vec3 Ns = normalize(vec3(0., 1., 0.) - rzN(vec2(bu - b2, bv - b2) * (1.5 * ka / e7)) + rzN((h2.zw - .5) * .20)); vec3 sn = vec3(.82, .845, .875) * (.90 + .20 * k0); Yuzey y = yuzey(P, Ns, sn, .82); y.ao = mix(.82, 1., k0); float gs = g * clamp(abs(dot(Ns, uGunYon)) + 2.3 * k0 - .5, 0., 1.); vec3 is = karGolge(isikla(y, gs), sn, Ns, gs, 1.);
#ifndef DUSUK
    if (g > .02 && L < 300.) { float pr = pirilti(p, L * uEkran.z, Ns, normalize(V + uGunYon)) * smoothstep(300., 110., L) * g; is += uGunRenk * pr * 9.; tepki = min(pr * 2., 1.) * kr; }
#endif
    c = mix(c, sis(is, P), kr); }
  for (int i = 0; i < 4; i++) { vec4 q = uAtes[i]; if (q.w <= 0.) continue; vec3 lv = q.xyz - P; float d2 = dot(lv, lv); lv *= inversesqrt(d2 + .01); vec3 H = normalize(V + lv); c += uAtesR[i] * (.3 * smoothstep(4. * q.w, q.w, sqrt(d2)) / (1. + d2 * .012) * (.03 + .97 * pow(max(1. - max(dot(V, H), 0.), 0.), 5.)) * min(ggx(max(dot(N, H), 0.), max(pu * pu, .03)), 60.) * max(lv.y, .02)) * Th * (1. - kr); }
  if (uSimsek.w > 0.) c += uSimsek.rgb * uSimsek.w * (F * .3 + kr * .4);
  oRenk = cikT(c, tepki); }`;
  // buzu kır: js/14-su.js S.halka ağır düşüşlerde çağırır. uZaman.x saniyesi doğum anıdır; en eskisinin yerine yazar
  const KIRIK = Array.from({ length: 6 }, () => new T.Vector4(0, 0, 0, -1e4)); let kNo = 0; K.kirik = u(KIRIK);
  K.kir = (x, z, guc) => { const t = U.uZaman.value.x; for (let i = 0; i < 6; i++) { const q = KIRIK[i]; if (t - q.w < 90 && q.z > 0 && (q.x - x) * (q.x - x) + (q.y - z) * (q.y - z) < q.z * q.z * .8) return; } KIRIK[kNo].set(x, z, 1.6 + Math.min(guc, 3) * 1.7, t); kNo = (kNo + 1) % 6; };
  /* delikte su var mı (0-1): düşen şey batar mı, ses ne çalar */
  K.delikte = (x, z) => { const t = U.uZaman.value.x; for (let i = 0; i < 6; i++) { const q = KIRIK[i], ya = t - q.w; if (q.z > 0 && ya >= 0 && ya < 30 && Math.hypot(q.x - x, q.y - z) < q.z * .9) return 1; } return 0; };
  /* ---------------- savrulan kar: sırtların tepesinden rüzgâra kapılan bayraklar (harita.bayrak: [x, y, z, boy m, en m, güç]) ---------------- */
  /* her bayrak KN yumuşak karttan oluşur: tepede doğar, rüzgârla uzaklaşıp büyür ve dağılır. Yandan bakınca rüzgâr boyunca uzar, rüzgârın geldiği yönden yuvarlak bir puf olur */
  const KN = 7, VSB = `in vec3 position; in vec4 aP, aG; in float aK; out vec2 vQ; out vec3 vP, vC; out vec4 vG; void main(){ float t = uZaman.x, T = 5.5 + 3. * fract(aG.z * 7.), o = fract(t / T + (aK + fract(aG.z * 13.) * .6) / ${KN}.), bo = sin(t * .21 + aG.z * 40.) * .5 + sin(t * .083 + aG.z * 90.) * .5, L = aP.w * (.85 + .25 * bo); vec3 W = normalize(vec3(uRuzgar.x, 0., uRuzgar.y) + vec3(1e-4, 0., 0.)), Y = vec3(-W.z, 0., W.x); vec3 C = aP.xyz + W * (L * (.06 + o)) + vec3(0., L * (.20 * o - .16 * o * o) + aG.x * .25, 0.) + Y * (sin(aK * 2.4 + aG.z * 30.) * aG.x * (.35 + .9 * o)); vec3 V = normalize(uGoz - C), A = W - V * dot(W, V); float la = length(A); vec3 S = normalize(cross(V, vec3(0., 1., 0.))), a1 = la > .12 ? A / la : S, a2 = cross(V, a1); float en = aG.x * (.45 + 1.5 * o), bo2 = en * (1. + 1.9 * smoothstep(.1, .8, la)); vC = C; vP = C + a1 * (position.x * bo2) + a2 * (position.y * en); vQ = position.xy; vG = vec4(aG.y * (.62 + .38 * bo) * smoothstep(0., .14, o) * (1. - o) * (1. - .35 * o) * smoothstep(20., 90., distance(uGoz, C)), aG.z * 37. + aK * 3.1, o, bo2 / max(en, .01)); gl_Position = vG.x < .006 ? vec4(2., 2., 2., 1.) : uGP * vec4(vP, 1.); }`;
  const FSB = `in vec2 vQ; in vec3 vP, vC; in vec4 vG; void main(){ float r2 = dot(vQ, vQ); if (r2 > 1.) discard; vec2 p = vec2(vQ.x * vG.w, vQ.y) * (1.1 + vG.z) + vG.y; p.x -= vG.z * 1.3; float a = gurultu(p * 1.3), b = gurultu(p * vec2(2.4, 3.6) + a * 1.3), c = gurultu(p * vec2(5.5, 9.) + b * 1.7), n = a * .44 + b * .33 + c * .23, al = smoothstep(1., .12, r2 + (n - .5) * .9) * smoothstep(.24, .78, n + .10) * vG.x * yumusak(8.); if (al < .004) discard;
  vec3 D = normalize(vP - uGoz); float mu = max(dot(D, uGunYon), 0.), g = araziGolge(vC + vec3(0., 4., 0.)); vec3 is = vec3(.90, .93, .96) * (ortam(vec3(0., .5, 0.)) * .85 + uGunRenk * g * (.10 + .30 * mu * mu * mu + .95 * pow(mu, 14.) + 1.6 * pow(mu, 80.))); is = sis(is, vP); al = min(al, .9); oRenk = vec4(is * al, al); }`;
  K.kur = (h, at) => { const L = (h.bayrak || []).slice(0, K.AYAR[KK.Kalite.duzey].bayrak), n = L.length * KN; if (!n) return; const g = at(new T.InstancedBufferGeometry()), a = new Float32Array(n * 4), b = new Float32Array(n * 4), k = new Float32Array(n); for (let i = 0; i < n; i++) { const q = L[i / KN | 0]; a.set([q[0], q[1], q[2], q[3]], i * 4); b.set([q[4], q[5], ((i / KN | 0) * .618034) % 1, 0], i * 4); k[i] = i % KN; }
    g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('aP', new T.InstancedBufferAttribute(a, 4)); g.setAttribute('aG', new T.InstancedBufferAttribute(b, 4)); g.setAttribute('aK', new T.InstancedBufferAttribute(k, 1)); g.instanceCount = n; g.boundingSphere = new T.Sphere(new T.Vector3(), 6000); const x = new T.Mesh(g, at(KK.C.malzeme({ vs: VSB, fs: KK.GL.derin + FSB, ayar: Object.assign({ side: T.DoubleSide }, KK.C.hacimAyar) }))); x.frustumCulled = false; x.matrixAutoUpdate = false; x.renderOrder = 0; KK.C.sahne.hacim.add(x); at({ dispose() { KK.C.sahne.hacim.remove(x); } }); };
})(window.KK);
