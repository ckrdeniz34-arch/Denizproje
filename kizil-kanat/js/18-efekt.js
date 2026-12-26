/* Efektler: ateş, patlama, duman, toz, su. Hepsi her an güvenle çağrılır; yer yoksa sessizce atlar. Çizen: js/17-parcacik.js
   await E.yukle()                                         filmleri indirir, sistemi kurar (bir kez)
   E.nefes(acik, x,y,z, dx,dy,dz, vx,vy,vz, guc)           ejderha alevi; her adımda çağrılır (kapalıyken de). d: ağzın yönü, v: ejderhanın hızı, guc 0-1
   E.topIz(x,y,z)                                          uçan ateş topu; her adımda, her top için bir kez
   E.patla(x,y,z, boy, tur)                                boy 1 = 14 m; tur 'ates' | 'tas' | 'su' | 'barut'
   E.toz(x,y,z, r, tur)                                    yıkıntı tozu, dışa yuvarlanır; tur 'tas' (varsayılan) | 'kar' | 'kum' | 'kul'
   E.kivilcim(x,y,z, n, hiz)
   id = E.alev(x,y,z, r, siddet); E.alevAyar(id, x,y,z, r, siddet); E.alevSil(id)          sürekli yanan yer (en çok 40)
   id = E.duman(x,y,z, r, siddet); E.dumanAyar(id, x,y,z, r, siddet); E.dumanSil(id)        duman direği (en çok 14); silinince dumanı dağılana kadar sürer
   E.sicrat(x,z, boy, vx,vz)                               suya düşen şey; boy: suyun yükseldiği metre
   E.serpinti(x,z, guc, vx,vz)                             suyu sıyıran pençe, kanat; her adımda
   E.buhar(x,y,z, r, guc)  E.damla(guc)  E.sok(x,y,z, r)  E.tuy(x,y,z, n)  E.kar(x,y,z, r)
   E.iz(kanal, x,y,z, kalinlik, tur)                       şerit; tur 0 buhar, 1 ok (kanal sayıysa ve 20'den büyükse kendiliğinden), 2 yanan, 3 kara duman
   E.zerre(tur, guc)                                       havada uçuşanlar: 'polen' | 'kul' | 'kar' | 'yok'
   E.temizle() */
(function (KK) {
  'use strict';
  const M = KK.M, P = KK.Parcacik, U = KK.U, TAU = Math.PI * 2, E = KK.Efekt = { hazir: false }, sin = Math.sin, cos = Math.cos, sqrt = Math.sqrt, min = Math.min, max = Math.max, clamp = M.clamp, rs = M.RNG(1234), ar = (a, b) => a + (b - a) * rs();
  const yerY = (x, z) => KK.Arazi.yuk(x, z), suY = (x, z) => KK.Su.yuk(x, z), iyi = v => v > -1e5 && v < 1e5, sayi = (a, b, c) => iyi(a) && iyi(b) && (c === undefined || iyi(c));
  // kameraya uzaklık: uzaktaki olaylar daha az parçayla kurulur
  const uzak = (x, y, z) => { const p = KK.C.kam.position, a = x - p.x, b = y - p.y, c = z - p.z; return sqrt(a * a + b * b + c * c); }, LOD = d => (d < 90 ? 1 : d < 260 ? .7 : d < 700 ? .45 : .25) * P.ayar().yog;
  let t = 0, hazir = false; const D = {}; // D: parçacık türleri

  /* ---------------- türler ---------------- */
  const turler = () => {
    const T = P.tur;
    // sönen alev topağı yerine kara duman bırakır
    const dumanla = (oran, b) => (i, x, y, z, vx, vy, vz, boy) => { if (rs() < oran) { const j = P.at(D.nduman, x, y + boy * .2, z, vx * .55, vy * .55 + 1.5, vz * .55, boy * b, ar(1.8, 3.2), 1, ar(.6, 1)); P.don(j, rs() * TAU, ar(.05, .25)); } };
    // alev: ağızda ince ve ak, ortada kabaran gövde, uçta yavaşlayıp yuvarlanan kızıl
    D.oz = T({ film: 'nefes_yan', film2: 'nefes_uc', k1: .22, b0: .40, b1: 1.5, bk: .6, surt: .1, uza: .024, uzaEn: 2.1, o0: .01, o1: .55, ortu: .9, i0: 1.45, i1: .95, kapat: .6, yum: .5, don: 0, ruz: 0 });
    D.nefes = T({ film: 'nefes_yan', film2: 'nefes_uc', k1: .66, us: .85, b0: .55, b1: 9.5, bk: 1.35, surt: .12, surt2: 3.6, surtS: .52, uza: .013, uzaEn: 1.15, o0: .012, o1: .62, us2: 1.1, ortu: .92, i0: 1.04, i1: .38, ik: .8, kapat: .95, yum: .9, kal: 13, savur: 13, don: .9, ruz: .5, olayS: .60, olay: dumanla(.42, .8) });
    D.yayil = T({ film: 'nefes_uc', k1: .8, us: .8, b0: 1, b1: 2.6, bk: 1.6, surt: 1.9, o0: .06, o1: .4, ortu: .9, i0: 1.25, i1: .4, ik: .9, kapat: .88, yum: .8, kal: 11, savur: 6, don: 1.2, yer: .35, olayS: .5, olay: dumanla(.5, .85) });
    D.nduman = T({ film: 'duman', us: .9, k1: .9, b0: .9, b1: 2.1, bk: 1.5, surt: 1.7, o0: .16, o1: .30, ortu: .66, us2: 1.35, kapat: 1, yum: .7, kal: 5.5, kalS: .55, savur: 2.2, don: .5, ruz: 1, r: .115, g: .105, b: .097 });
    // patlama
    D.pat = T({ film: 'patlama', us: .625, b0: 1, b1: 1.15, bk: 1, surt: 1.6, o0: .004, o1: .60, us2: 1.4, ortu: 1, i0: 1.02, i1: 1.05, kapat: .97, yum: .45, kal: 1.6, don: 0, pen: 1, r: .115, g: .102, b: .094 });
    D.patK = T({ film: 'patlama', us: .625, b0: 1, b1: 1.25, bk: 1, surt: 1.2, o0: .004, o1: .55, us2: 1.4, ortu: .96, i0: .92, i1: .85, kapat: .95, yum: .45, kal: 2.2, don: .15, pen: 1, r: .125, g: .11, b: .10 });
    D.barut = T({ film: 'patlama', us: .52, b0: 1, b1: 1.35, bk: 1, surt: 1.4, o0: .004, o1: .5, us2: 1.4, ortu: 1, i0: 1.3, i1: .3, ik: 3, kapat: .97, yum: .45, kal: 1.8, don: .1, pen: 1, r: .62, g: .59, b: .56 });
    // duman, toz, buhar
    D.is = T({ film: 'duman', us: 1.15, k1: .8, b0: .60, b1: 1.75, bk: 1.8, surt: .9, o0: .10, o1: .42, ortu: 1, us2: 1.3, kal: 2.6, kalS: .35, savur: 1.2, don: .22, ruz: 1, yum: .6, r: .12, g: .11, b: .103 });
    D.kir = T({ film: 'duman', us: 1, k1: .85, b0: .5, b1: 1.9, bk: 1.7, surt: 1, o0: .10, o1: .35, ortu: .7, us2: 1.5, kal: 1.6, kalS: .5, savur: 1.2, don: .22, ruz: 1, yum: .8, r: .34, g: .31, b: .285 });
    const toz = (r, g, b, o) => T({ film: 'toz', us: .74, b0: .64, b1: 1.4, bk: 2.4, surt: 1.35, o0: .04, o1: .28, ortu: o, us2: 1.7, kal: .5, kalS: .3, savur: .8, don: .25, ruz: .9, yum: .7, yer: .42, r, g, b });
    D.yertoz = T({ film: 'toz', us: .8, b0: .5, b1: 1.7, bk: 2.4, surt: 1.7, o0: .06, o1: .16, ortu: .62, us2: 1.4, kal: .3, savur: .8, don: .2, ruz: .9, yum: 1, yer: .30, r: .36, g: .295, b: .225 });
    D.toz = toz(.37, .322, .272, .85); D.tozKar = toz(.90, .93, 1.0, .8); D.tozKum = toz(.52, .42, .29, .8); D.tozKul = toz(.17, .155, .15, .8);
    D.buhar = T({ film: 'duman', b0: .32, b1: 1.8, bk: 2, surt: 1.6, o0: .20, o1: .3, ortu: .44, us2: 1.4, kal: 6, kalS: .6, savur: 2, don: .4, ruz: 1, yum: .9, r: .92, g: .92, b: .94 });
    D.sis = T({ film: 'toz', us: .7, b0: .5, b1: 1.5, bk: 2.2, surt: 1.8, o0: .05, o1: .15, ortu: .34, us2: 1.2, kal: -1.6, don: .3, ruz: .8, yum: .9, r: .95, g: .96, b: .98 }); // su zerresi bulutu
    // yerde tutuşan kısa alev, topun kuyruğu
    D.yalim = T({ film: 'yeralevi', hizK: 26, b0: .7, b1: 1.05, bk: 2, surt: 3, o0: .12, o1: .55, ortu: .95, i0: .62, i1: .38, kapat: .8, yum: .5, dik: .25, don: 0 });
    D.kuyruk = T({ film: 'nefes_yan', film2: 'nefes_uc', uza: .075, uzaEn: 1.25, k1: .8, b0: .7, b1: 1.8, bk: 1.4, surt: 2.2, o0: .03, o1: .3, ortu: .75, i0: 1.35, i1: .4, ik: .9, kapat: .6, yum: .6, kal: 3, savur: 4, don: 2 });
    D.iz = T({ film: 'duman', b0: .6, b1: 2.6, bk: 1.4, surt: 1.2, o0: .12, o1: .2, ortu: .34, us2: 1.4, kal: 1.4, savur: 1.6, don: .5, ruz: 1, yum: .7, r: .2, g: .18, b: .165 });
  };

  /* ---------------- parlak ve keskin yardımcılar ---------------- */
  const kiv = (x, y, z, vx, vy, vz, omur, boy, g) => P.kes(0, x, y, z, vx, vy, vz, omur, boy, 1.1, 9, 34 * g, 17 * g, 5 * g, .5);
  const kor = (x, y, z, vx, vy, vz, omur, boy, g) => P.kes(1, x, y, z, vx, vy, vz, omur, boy, 1.5, -1.2, 20 * g, 6.5 * g, 1.1 * g, .4);
  const damlaAt = (x, y, z, vx, vy, vz, omur, boy) => P.kes(2, x, y, z, vx, vy, vz, omur, boy, .28, 9.8, 1, 1, 1, .85);
  const parilti = (x, y, z, r, omur, a, b, c) => P.kes(3, x, y, z, 0, 0, 0, omur, r, 5, 0, a, b, c, .25);
  const isiklar = []; for (let i = 0; i < 10; i++) isiklar.push({ t: 9, T: 1, x: 0, y: 0, z: 0, r: 0, g: 0, k: [16, 7, 2] });
  const isikAt = (x, y, z, r, g, T, k) => { let e = isiklar[0]; for (let i = 1; i < isiklar.length; i++) if (isiklar[i].t / isiklar[i].T > e.t / e.T) e = isiklar[i]; e.t = 0; e.T = T; e.x = x; e.y = y; e.z = z; e.r = r; e.g = g; const q = k || ATES; e.k[0] = q[0]; e.k[1] = q[1]; e.k[2] = q[2]; };
  const ATES = [16, 6.6, 1.6], BEYAZ = [16, 11, 6], ALTIN = [15, 5.4, 1.1];

  /* ---------------- ejderhanın alevi ---------------- */
  const N = { ox: 0, oy: 0, oz: 0, var: false, guc: 0, uz: 70, nx: 0, ny: 1, nz: 0, su: false, vur: false, isinT: 0, dx: 0, dy: 0, dz: -1, vx: 0, vy: 0, vz: 0, x: 0, y: 0, z: 0, acik: false, birik: 0, yal: 0, hx: 0, hy: 0, hz: 0, son: -9 }, nrm = [0, 1, 0], HIZ = 88;
  // alevin yolu neye çarpıyor: arazi, su, yapı
  const nefesIsin = (x, y, z, vx, vy, vz) => {
    const v = sqrt(vx * vx + vy * vy + vz * vz) || 1, dx = vx / v, dy = vy / v, dz = vz / v; let u = 96, tur = 0; const a = KK.Arazi.isin(x, y, z, dx, dy, dz, u); if (a >= 0 && a < u) { u = a; tur = 1; }
    if (dy < -.004) { const s = (y - suY(x + dx * 30, z + dz * 30)) / -dy; if (s > 0 && s < u) { u = s; tur = 2; } } const q = KK.Yapi.isin(x, y, z, dx, dy, dz, u); if (q && q.uz < u) { u = max(q.uz, .5); tur = 3; }
    N.vur = tur > 0; N.su = tur === 2; N.uz = u; if (!tur) return; N.hx = x + dx * u; N.hy = y + dy * u; N.hz = z + dz * u; if (tur === 1) { KK.Arazi.normal(N.hx, N.hz, nrm); N.nx = nrm[0]; N.ny = nrm[1]; N.nz = nrm[2]; } else if (tur === 2) { N.nx = N.nz = 0; N.ny = 1; } else { const l = sqrt(dx * dx + dz * dz + .01); N.nx = -dx / l; N.ny = .12; N.nz = -dz / l; } };
  E.nefes = (acik, x, y, z, dx, dy, dz, vx, vy, vz, guc) => {
    if (!hazir) return; if (!(sayi(x, y, z) && sayi(dx, dy, dz) && sayi(vx, vy, vz))) return; guc = guc >= 0 ? min(guc, 1.5) : acik ? 1 : 0; const w = U.uZaman.value.w || 1 / 60; if (!N.var || Math.abs(x - N.x) + Math.abs(y - N.y) + Math.abs(z - N.z) > 12) { N.ox = x; N.oy = y; N.oz = z; } else { N.ox = N.x; N.oy = N.y; N.oz = N.z; }
    N.var = true; N.x = x; N.y = y; N.z = z; N.dx = dx; N.dy = dy; N.dz = dz; N.guc = guc; N.son = t; const ilk = acik && !N.acik; N.acik = acik; if (!acik && guc < .02 || guc < .02) return;
    const g = acik ? guc : guc * guc, hx = dx * HIZ + vx, hy = dy * HIZ + vy, hz = dz * HIZ + vz; N.isinT -= w; if (N.isinT <= 0 || ilk) { N.isinT = .05; nefesIsin(x, y, z, hx, hy, hz); }
    if (ilk) { parilti(x + dx * 1.5, y + dy * 1.5, z + dz * 1.5, 5.5, .16, 22, 9, 2.4); for (let i = 0; i < 14; i++) kiv(x, y, z, hx * .5 + ar(-14, 14), hy * .5 + ar(-10, 16), hz * .5 + ar(-14, 14), ar(.3, .8), ar(.03, .06), 1); }
    // gövde: adım içine yayılmış doğumlar, hortum hiç kesik kesik görünmez. Basınç dalgalanır: kabarık ve ince yerler alevle birlikte akar
    const kal = w * 60, bd = N.vur ? N.nx * N.hx + N.ny * N.hy + N.nz * N.hz : 0; const yog = P.ayar().yog, ir = 1 / sqrt(yog); N.birik += 1.35 * g * kal * yog; let ux = -dz, uz = dx; const ul = sqrt(ux * ux + uz * uz) + 1e-4; ux /= ul; uz /= ul; // ux uz: akışa dik yatay yön
    while (N.birik >= 1) { N.birik--; const f = rs(), T1 = t - w * (1 - f), da = sin(T1 * 27 + 1) * .5 + sin(T1 * 43 + 2) * .3 + sin(T1 * 71) * .2, px = N.ox + (x - N.ox) * f, py = N.oy + (y - N.oy) * f, pz = N.oz + (z - N.oz) * f, s = 1 + .07 * da + ar(-.05, .05), y1 = (sin(T1 * 19) * .8 + ar(-1, 1)) * 2.4, y2 = (sin(T1 * 23 + 4) * .7 + ar(-1, 1)) * 2.1, i = P.at(D.nefes, px + hx * w * (1 - f), py + hy * w * (1 - f), pz + hz * w * (1 - f), hx * s + ux * y1, hy * s + y2, hz * s + uz * y1, ar(.78, 1.42), (1 + .30 * da + ar(-.16, .22)) * (.75 + .25 * g) * ir, ar(.80, 1.16) * (1 + .12 * da), .6 + .4 * g); P.don(i, 0, ar(0, .12)); if (N.vur) P.yuzey(i, N.nx, N.ny, N.nz, bd); }
    for (let k = 0; k < 2; k++) if (rs() < .95 * g * kal) { const f = rs() * w * HIZ - .4, i = P.at(D.oz, x + dx * f, y + dy * f, z + dz * f, hx + ar(-1, 1), hy + ar(-1, 1), hz + ar(-1, 1), ar(.16, .24), ar(.85, 1.1), ar(.9, 1.1), g); P.don(i, 0, ar(0, .08)); if (N.vur && N.uz < 22) P.yuzey(i, N.nx, N.ny, N.nz, bd); }
    if (rs() < .45 * g * kal) { const s = ar(.35, .9); P.kes(0, x + dx * 2, y + dy * 2, z + dz * 2, hx * s + ar(-5, 5), hy * s + ar(-2, 5), hz * s + ar(-5, 5), ar(.9, 1.7), ar(.05, .11), .35, 9.8, 26, 11, 2.6, .5); } // hortumdan dökülen yanan damlalar
    parilti(x + dx * .9, y + dy * .9, z + dz * .9, 1.15 * g, .06, 5, 2.3, .6);
    for (let k = 0; k < 2; k++) if (rs() < .8 * g * kal) { const s = ar(.82, 1.06), q = .25; P.kes(0, x + dx * 2 + ar(-q, q), y + dy * 2 + ar(-q, q), z + dz * 2 + ar(-q, q), hx * s + ar(-6, 6), hy * s + ar(-5, 6), hz * s + ar(-6, 6), ar(.22, .5), ar(.06, .15), .1, 1, 30, 15, 4.5, .35); } // özde uçan kızgın teller: hortumun hızını bunlar gösterir
    for (let k = 0; k < 2; k++) if (rs() < .75 * g * kal) { const s = ar(.45, 1.02); kor(x + dx * 3, y + dy * 3, z + dz * 3, hx * s + ar(-7, 7), hy * s + ar(-4, 9), hz * s + ar(-7, 7), ar(.9, 2.4), ar(.03, .075), ar(.7, 1.3)); }
    // çarptığı yer: yayılan alev, suda buhar ve kaynama, karada kısa yalımlar
    if (N.vur && N.uz < 84) { N.yal += (N.su ? 24 : 20) * g * w; while (N.yal >= 1) { N.yal--; const a = rs() * TAU, r = 1 + min(N.uz, 70) * .065, q = r * sqrt(rs()), v = ar(7, 17); let tx = cos(a), tz = sin(a), ty = 0; const o = tx * N.nx + tz * N.nz; tx -= o * N.nx; ty -= o * N.ny; tz -= o * N.nz; const px = N.hx + tx * q + N.nx * r * .35, py = N.hy + ty * q + N.ny * r * .35, pz = N.hz + tz * q + N.nz * r * .35, ix = hx * .09, iz = hz * .09, i = P.at(D.yayil, px, py, pz, tx * v + ix + vx * .1, ty * v + 2, tz * v + iz + vz * .1, r * ar(.55, .85), ar(.6, 1.0), ar(.85, 1.15), g); P.don(i, rs() * TAU, ar(.1, .3)); P.yuzey(i, N.nx, N.ny, N.nz, bd);
        if (N.su) { P.don(P.at(D.buhar, px, py + r * .3, pz, tx * v * .7, ar(5, 11), tz * v * .7, r * ar(.7, 1.15), ar(1.7, 3), 0, ar(.6, 1)), rs() * TAU, ar(.12, .4)); for (let k = 0; k < 2; k++) damlaAt(px, py + .2, pz, tx * v * ar(.2, 1), ar(3, 10), tz * v * ar(.2, 1), ar(.5, 1.2), ar(.025, .06)); }
        else { if (rs() < .5) { const yb = r * ar(.42, .65); P.at(D.yalim, px, py + yb * 1.08, pz, 0, 0, 0, yb, ar(.7, 1.4), 1, g); }; for (let k = 0; k < 2; k++) kor(px, py, pz, tx * v * .7, ar(3, 12), tz * v * .7, ar(.6, 1.8), ar(.03, .07), 1); } } }
    // ışık: hortumun ortası ve ucu; nemli havada çevresine yayılan parıltı
    const L = min(N.uz, 62), ti = .84 + .16 * sin(t * 41) * sin(t * 23.7); parilti(x + dx * L * .3, y + dy * L * .3, z + dz * L * .3, 7.5, .10, .42 * g, .165 * g, .035 * g); parilti(x + dx * L * .75, y + dy * L * .75 + 1, z + dz * L * .75, 13, .12, .34 * g, .12 * g, .022 * g); KK.Isik.ekle(x + dx * L * .45, y + dy * L * .45, z + dz * L * .45, 58, ATES, g * ti * 1.1); KK.Isik.ekle(x + dx * L * .92, y + dy * L * .92 + 2, z + dz * L * .92, 64, ALTIN, g * (1.7 - ti)); };

  /* ---------------- ateş topu ---------------- */
  const TP = []; for (let i = 0; i < 10; i++) TP.push({ t: -9, x: 0, y: 0, z: 0, vx: 0, vy: 0, vz: 0, y0: 0, d: 0 });
  E.topIz = (x, y, z) => {
    if (!hazir || !sayi(x, y, z)) return; let q = null, en = 36; for (let i = 0; i < TP.length; i++) { const e = TP[i]; if (t - e.t > .06 || t === e.t) continue; const a = e.x + e.vx - x, b = e.y + e.vy - y, c = e.z + e.vz - z, d = a * a + b * b + c * c; if (d < en) { en = d; q = e; } }
    if (!q) { let eski = 1e9; for (let i = 0; i < TP.length; i++) if (TP[i].t < eski) { eski = TP[i].t; q = TP[i]; } q.x = x; q.y = y; q.z = z; q.vx = q.vy = q.vz = 0; q.y0 = t; q.d = rs() * 9; parilti(x, y, z, 5, .14, 20, 8, 2); }
    const w = U.uZaman.value.w || 1 / 60, dx = x - q.x, dy = y - q.y, dz = z - q.z, L = sqrt(dx * dx + dy * dy + dz * dz), lod = uzak(x, y, z) < 240 ? 1 : .5, n = min(5, 1 + (L * lod / .85 | 0)), ib = lod < 1 ? 1.35 : 1; q.vx = dx; q.vy = dy; q.vz = dz; const h = .16 / max(w, .004);
    for (let i = 0; i < n; i++) { const f = (i + rs()) / n, px = q.x + dx * f, py = q.y + dy * f, pz = q.z + dz * f, k = P.at(D.kuyruk, px + ar(-.3, .3), py + ar(-.3, .3), pz + ar(-.3, .3), dx * h + ar(-2, 2), dy * h + ar(-2, 2), dz * h + ar(-2, 2), ar(1, 1.5) * ib, ar(.34, .75), ar(.95, 1.25), 1); P.don(k, 0, ar(0, .2)); }
    if (rs() < .8 * lod) P.at(D.iz, x, y, z, dx * h * .5, dy * h * .5 + .5, dz * h * .5, ar(1, 1.5), ar(1.2, 2.2), 1, ar(.6, 1)); if (rs() < .8 * lod) kor(x, y, z, dx * h * 1.4 + ar(-6, 6), dy * h * 1.4 + ar(-5, 5), dz * h * 1.4 + ar(-6, 6), ar(.5, 1.3), ar(.03, .07), 1);
    q.x = x; q.y = y; q.z = z; q.t = t; };
  const topCiz = geri => { const F = P.film.nefes_uc; if (!F) return; for (let i = 0; i < TP.length; i++) { const q = TP[i]; if (t - q.t > .034) continue; const f = U.uZaman.value.w > 0 ? geri / U.uZaman.value.w : 0, x = q.x - q.vx * f, y = q.y - q.vy * f, z = q.z - q.vz * f, a = (t - q.y0) * 13 + q.d, b = min(1, (t - q.y0) * 9 + .25), k = (t * 21 + q.d * 3) % 7; P.kart(x, y, z, 1.55 * b, q.vx * .12, q.vy * .12, q.vz * .12, a, F, k, .95, 1.7, .5, 1, 0, 0, 0, 0, 0); P.kart(x, y, z, -1.05 * b, 0, 0, 0, -a * 1.4, F, (k + 3) % 7, .9, 2.2, .3, 1, 0, 0, 0, 0, 0); P.kes(3, x, y, z, 0, 0, 0, .05, 3.6 * b, 5, 0, 7, 2.6, .5, .1); } };

  /* ---------------- patlama ---------------- */
  E.patla = (x, y, z, boy, tur) => {
    if (!hazir || !sayi(x, y, z)) return; boy = clamp(boy === undefined ? 1 : boy, .1, 4); const d = uzak(x, y, z), lod = LOD(d), yr = max(yerY(x, z), suY(x, z)), yerde = y - yr < 5 * boy;
    if (tur === 'su') { E.sicrat(x, z, 9 * boy, 0, 0); isikAt(x, y + 2, z, 50 * boy, .8, .3); parilti(x, y + 1, z, 9 * boy, .14, 14, 6, 1.6); const n = 7 * lod | 0; for (let i = 0; i < n; i++) { const a = rs() * TAU, v = ar(3, 9) * boy; P.at(D.buhar, x + cos(a) * 2 * boy, yr + 1.5 * boy, z + sin(a) * 2 * boy, cos(a) * v, ar(4, 9), sin(a) * v, ar(2.2, 3.6) * boy, ar(2, 3.6), 0, ar(.6, 1)); } const i = P.at(D.patK, x, y + 1.5 * boy, z, 0, 2, 0, 7 * boy, 1.5, .9, 1); P.don(i, 0, .06); return; }
    const barut = tur === 'barut', tas = tur === 'tas', b1 = boy * (barut ? 1.2 : 1);
    parilti(x, y + 1.2 * boy, z, 17 * b1, .15, barut ? 26 : 20, barut ? 17 : 9, barut ? 9 : 2.6); parilti(x, y + 1.2 * boy, z, 7 * b1, .10, 40, 26, 12); isikAt(x, y + 3 * boy, z, 95 * b1, tas ? .9 : 2.2, barut ? .5 : .8, barut ? BEYAZ : ATES);
    if (!tas) {
      let i = P.at(barut ? D.barut : D.pat, x, y + 3.6 * boy, z, ar(-1, 1), 3.6 * boy, ar(-1, 1), 17 * b1, ar(2.4, 2.9), 1, 1); P.don(i, 0, 0); const n = 1 + 4 * lod | 0; // yan topaklar: ayrı zamanda, ayrı yöne
      for (let k = 0; k < n; k++) { const a = rs() * TAU, r = ar(2.4, 4.6) * b1, u = ar(-.1, 1); i = P.at(barut ? D.barut : D.patK, x + cos(a) * r, y + 2.6 * boy + u * r, z + sin(a) * r, cos(a) * ar(4, 11) * b1, ar(1, 7) * b1, sin(a) * ar(4, 11) * b1, ar(7, 11.5) * b1, ar(1.5, 2.3), ar(.9, 1.15), 1); P.don(i, ar(-.6, .6), 0); P.gec(i, ar(0, .16)); }
      for (let k = 0, m = 4 + 7 * lod; k < m; k++) { const a = rs() * TAU, r = ar(1, 5) * b1; i = P.at(barut ? D.kir : D.is, x + cos(a) * r, y + ar(2, 9) * boy, z + sin(a) * r, cos(a) * ar(1, 4), ar(2.5, 7), sin(a) * ar(1, 4), ar(5.2, 8.6) * b1, ar(5, 9), 1, ar(.8, 1)); P.gec(i, ar(.35, 1.1)); } }
    else for (let k = 0, m = 5 + 6 * lod; k < m; k++) { const a = rs() * TAU, v = ar(4, 13) * boy; P.at(D.toz, x, y, z, cos(a) * v, ar(1, 9) * boy, sin(a) * v, ar(2.2, 4) * boy, ar(2.4, 4.6), 1, ar(.7, 1)); }
    // yerden kalkan toz halkası
    if (yerde && yerY(x, z) > suY(x, z)) for (let k = 0, m = 8 + 10 * lod; k < m; k++) { const a = (k + rs()) / m * TAU, v = ar(11, 24) * b1; P.don(P.at(D.yertoz, x + cos(a) * 2 * boy, yr + .7 * boy, z + sin(a) * 2 * boy, cos(a) * v, ar(.3, 1.5), sin(a) * v, ar(3, 5) * b1, ar(2.4, 4.8), 1, ar(.6, 1)), rs() * TAU, ar(.15, .4)); }
    for (let k = 0, m = (tas ? 16 : 34) * lod * (barut ? 1.6 : 1); k < m; k++) { const a = rs() * TAU, u = ar(-.15, 1), c = sqrt(max(0, 1 - u * u)), v = ar(14, 44) * sqrt(b1); kiv(x, y + boy, z, cos(a) * c * v, u * v + 5, sin(a) * c * v, ar(.5, 1.5), ar(.04, .10) * sqrt(b1), ar(.7, 1.3)); }
    if (!tas) for (let k = 0, m = 22 * lod; k < m; k++) { const a = rs() * TAU, v = ar(3, 15); kor(x + cos(a) * 3 * boy, y + ar(1, 6) * boy, z + sin(a) * 3 * boy, cos(a) * v, ar(4, 14), sin(a) * v, ar(1.4, 3.6), ar(.04, .09), 1); }
    for (let k = 0, m = (tas ? 26 : 15) * lod; k < m; k++) { const a = rs() * TAU, u = ar(.1, 1), c = sqrt(1 - u * u), v = ar(9, 27) * sqrt(b1), g = ar(.5, 1.2); P.kes(5, x, y + boy, z, cos(a) * c * v, u * v + 3, sin(a) * c * v, ar(1.4, 3), ar(.10, .34) * sqrt(b1), .25, 10, .13 * g, .115 * g, .10 * g, 1); } };
  E.sok = (x, y, z, r) => { if (!hazir || !sayi(x, y, z)) return; r = clamp(r || 10, 2, 90); dalgaAt(x, y, z, r * 1.1, clamp(r / 75, .20, .7)); P.kes(4, x, y, z, 0, 0, 0, clamp(r / 75, .20, .7), r, 1, 0, .5, .45, .4, .03); const yr = max(yerY(x, z), suY(x, z)); if (y - yr < r * .5 && yerY(x, z) > suY(x, z) && uzak(x, y, z) < 300) for (let k = 0; k < 10; k++) { const a = (k + rs()) / 10 * TAU; P.don(P.at(D.yertoz, x + cos(a) * r * .25, yr + .5, z + sin(a) * r * .25, cos(a) * r * 1.5, .6, sin(a) * r * 1.5, r * .12 + .8, ar(1.4, 2.4), 1, .45), rs() * TAU, ar(.2, .45)); } };

  /* ---------------- toz, kıvılcım, buhar, kar, tüy ---------------- */
  const TOZ = { tas: 'toz', kar: 'tozKar', kum: 'tozKum', kul: 'tozKul' };
  E.toz = (x, y, z, r, tur) => {
    if (!hazir || !sayi(x, y, z)) return; r = clamp(r || 3, .5, 40); const k = D[TOZ[tur] || (E.karli ? 'tozKar' : 'toz')], lod = LOD(uzak(x, y, z)), om = 1.6 + sqrt(r) * 1.35, buyuk = r > 3; let i, n = clamp(5 + r * 1.4, 5, 24) * lod;
    for (let q = 0; q < n; q++) { const a = (q + rs()) / n * TAU, v = r * ar(.7, 2.3), m = r * ar(.05, .34); i = P.at(k, x + cos(a) * m, y + r * ar(.04, .22), z + sin(a) * m, cos(a) * v, r * ar(.02, .20), sin(a) * v, r * ar(.26, .56), om * ar(.65, 1.2), 1, ar(.55, 1)); P.don(i, rs() * TAU, ar(0, .3)); } // yere yakın yuvarlanıp yayılan etek
    n = (buyuk ? 5 + r * .5 : 2 + r) * lod; for (let q = 0; q < n; q++) { const a = rs() * TAU, v = r * ar(.1, .6); i = P.at(k, x + cos(a) * r * .25, y + r * ar(.2, .7), z + sin(a) * r * .25, cos(a) * v, r * ar(.3, .85), sin(a) * v, r * ar(.40, .72), om * ar(.8, 1.35), 1, ar(.5, .85)); P.don(i, rs() * TAU, ar(0, .25)); } // yükselen gövde
    if (buyuk) for (let q = 0; q < 9 * lod; q++) { const a = rs() * TAU, v = r * ar(.5, 2.6); i = P.at(tur === 'kar' || E.karli ? D.sis : D.yertoz, x + cos(a) * r * .4, y + r * ar(.15, .5), z + sin(a) * r * .4, cos(a) * v, r * ar(.05, .3), sin(a) * v, r * ar(.6, .95), om * ar(1.2, 2.1), 1, ar(.30, .55)); P.don(i, rs() * TAU, ar(.25, .5)); P.gec(i, ar(0, .5)); } // ışıkta asılı kalan ince toz
    if (r > 1.4) for (let q = 0, m = min(28, 5 + r * 1.8) * lod; q < m; q++) { const a = rs() * TAU, v = sqrt(r) * ar(1.5, 6), g = ar(.5, 1.2); P.kes(5, x, y + .5, z, cos(a) * v, ar(2, 8) * sqrt(r) * .6, sin(a) * v, ar(.9, 2.2), ar(.05, .17) * sqrt(sqrt(r)), .3, 10, .20 * g, .175 * g, .15 * g, 1); } };
  E.kar = (x, y, z, r) => E.toz(x, y, z, r, 'kar');
  E.kivilcim = (x, y, z, n, hiz) => { if (!hazir || !sayi(x, y, z)) return; n = min(n || 6, 60); hiz = hiz || 8; for (let i = 0; i < n; i++) { const a = rs() * TAU, u = ar(-.3, 1), c = sqrt(max(0, 1 - u * u)), v = hiz * ar(.35, 1.2); kiv(x, y, z, cos(a) * c * v, u * v + 1.5, sin(a) * c * v, ar(.3, .9), ar(.018, .045), ar(.8, 1.3)); } parilti(x, y, z, .5 + hiz * .05, .08, 12, 6, 1.8); };
  E.buhar = (x, y, z, r, guc) => { if (!hazir || !sayi(x, y, z)) return; r = clamp(r || 2, .3, 20); const n = 2 + 4 * (guc === undefined ? 1 : guc); for (let i = 0; i < n; i++) { const a = rs() * TAU, v = r * ar(.4, 1.4); P.at(D.buhar, x + cos(a) * r * .3, y, z + sin(a) * r * .3, cos(a) * v, ar(1.5, 4) + r, sin(a) * v, r * ar(.6, 1), ar(1.4, 2.6), 0, ar(.5, 1)); } };
  E.tuy = (x, y, z, n) => { if (!hazir || !sayi(x, y, z)) return; n = min(n || 8, 30); for (let i = 0; i < n; i++) { const a = rs() * TAU, v = ar(1, 7), g = ar(.8, 1.1); P.kes(6, x, y, z, cos(a) * v, ar(-1, 5), sin(a) * v, ar(3, 6), ar(.10, .2), 2.2, 1.6, g, g, g, 1); } for (let i = 0; i < 2; i++) P.at(D.sis, x, y, z, ar(-1, 1), ar(-1, 1), ar(-1, 1), ar(.7, 1.1), .8, 0, .5); };

  /* ---------------- su ---------------- */
  // sıçrama kartları: film kareleri suyun üstünde durur; dibi su çizgisine oturur
  const SK = 72, sk = []; for (let i = 0; i < SK; i++) sk.push({ t: 9, T: 1, x: 0, y: 0, z: 0, vx: 0, vz: 0, b: 0, tac: 1, k: 0, o: 0, a: 0 });
  const suKart = (tac, x, z, vx, vz, boy, omur, ortu, k0, bek, a) => { let e = null, en = -1; for (let i = 0; i < SK; i++) { const q = sk[i], s = q.t / q.T; if (s >= 1) { e = q; break; } if (s > en) { en = s; e = q; } } e.t = -(bek || 0); e.T = omur; e.x = x; e.z = z; e.y = suY(x, z); e.vx = vx; e.vz = vz; e.b = (rs() < .5 ? -1 : 1) * boy; e.tac = tac; e.k = k0 || 0; e.o = ortu; e.a = a || 0; };
  const suListe = geri => { const F1 = P.film.su_tac, F2 = P.film.su_perde; if (!F1) return; for (let i = 0; i < SK; i++) { const q = sk[i]; if (q.t < 0 || q.t >= q.T) continue; const tt = max(q.t - geri, 0), s = tt / q.T, F = q.tac ? F1 : F2 || F1, b = Math.abs(q.b); let o = q.o; if (s > .62) o *= 1 - (s - .62) / .38; let sg = q.b; if (!q.tac) { const g = P.goz, yan = q.vx * g.rx + q.vz * g.rz; sg = yan < 0 ? -b : b; } P.su(q.x - q.vx * geri, q.y + b * .86, q.z - q.vz * geri, sg, 0, 0, 0, q.a, F, (q.k + (1 - q.k) * Math.pow(s, .82)) * (F.n - 1), o, 1, 1, 1); } };
  E.sicrat = (x, z, boy, vx, vz) => {
    if (!hazir || !sayi(x, z)) return; boy = clamp(boy || 1, .1, 14); vx = clamp(vx || 0, -60, 60); vz = clamp(vz || 0, -60, 60); const y = suY(x, z), lod = LOD(uzak(x, y, z)), om = .55 + sqrt(boy) * .42, v0 = sqrt(2 * 9.8 * boy);
    suKart(1, x, z, vx * .35, vz * .35, boy * .72, om, 1, 0, 0, 0); if (boy > 1.2) { for (let i = 0; i < 1 + 3 * lod; i++) { const a = rs() * TAU, r = boy * ar(.15, .5); suKart(rs() < .6 ? 1 : 0, x + cos(a) * r, z + sin(a) * r, vx * .4 + cos(a) * boy * .5, vz * .4 + sin(a) * boy * .5, boy * ar(.36, .62), om * ar(.75, 1.05), ar(.7, 1), 0, ar(0, .14), ar(-.25, .25)); } }
    for (let i = 0, n = min(70, 5 + boy * 9) * lod; i < n; i++) { const a = rs() * TAU, u = ar(.35, 1), h = v0 * u, v = v0 * ar(.08, .55); damlaAt(x + cos(a) * boy * .15, y + .1, z + sin(a) * boy * .15, cos(a) * v + vx * ar(.2, .8), h, sin(a) * v + vz * ar(.2, .8), h / 4.9 + .1, ar(.016, .05) * (1 + sqrt(boy) * .45)); }
    if (boy > .8) for (let i = 0, n = min(9, 1 + boy * 1.1) * lod; i < n; i++) { const a = rs() * TAU, v = v0 * ar(.1, .4); P.at(D.sis, x + cos(a) * boy * .2, y + boy * ar(.15, .4), z + sin(a) * boy * .2, cos(a) * v + vx * .35, v0 * ar(.15, .5), sin(a) * v + vz * .35, boy * ar(.35, .6), om * ar(1, 1.7), 0, ar(.6, 1)); } };
  let spBirik = 0;
  E.serpinti = (x, z, guc, vx, vz) => {
    if (!hazir || !(sayi(x, z) && sayi(vx, vz))) return; guc = clamp(guc || 0, 0, 1); if (guc < .03) return; const w = U.uZaman.value.w || 1 / 60, y = suY(x, z), v = sqrt(vx * vx + vz * vz) + .01, dx = vx / v, dz = vz / v, lod = LOD(uzak(x, y, z)); spBirik += w * (10 + 16 * guc) * lod; const hv = min(v, 60);
    while (spBirik >= 1) { spBirik--; const yan = rs() < .5 ? -1 : 1, b = ar(1.1, 2.4) * (.45 + guc) * (.6 + hv / 60), k = ar(.12, .34), yv = ar(1.5, 7.5) * (.4 + guc * .6); suKart(0, x - dx * ar(0, 2) - dz * yan * ar(.2, 1.4), z - dz * ar(0, 2) + dx * yan * ar(.2, 1.4), vx * k - dz * yan * yv, vz * k + dx * yan * yv, b, ar(.55, .9), ar(.6, .92) * min(1, .5 + guc), 0, 0, 0); if (rs() < .35 * guc) suKart(1, x, z, vx * .2, vz * .2, b * .8, ar(.5, .8), .8, 0, 0, ar(-.2, .2)); if (rs() < .8 * guc) P.at(D.sis, x, y + b * .4, z, vx * k + ar(-2, 2), ar(1, 4), vz * k + ar(-2, 2), b * ar(.7, 1.2), ar(.7, 1.3), 0, ar(.5, .9) * guc); }
    for (let i = 0, n = 5 * guc * lod * w * 60; i < n; i++) { const yan = ar(-1, 1), h = ar(1.5, 8) * (.4 + guc * .6), k = ar(.1, .75); damlaAt(x - dz * yan, y + .05, z + dx * yan, vx * k - dz * yan * ar(1, 7), h, vz * k + dx * yan * ar(1, 7), h / 4.9 + .15, ar(.014, .045)); } };
  let damlaG = 0; E.damla = guc => { damlaG = max(damlaG, clamp(guc === undefined ? 1 : guc, 0, 1)); };

  /* ---------------- sürekli yanan yerler ---------------- */
  const AN = 40, al = []; for (let i = 0; i < AN; i++) al.push({ var: false, x: 0, y: 0, z: 0, r: 0, s: 0, g: 0, sil: false, f: 0, kb: 0, n: 0 });
  E.alev = (x, y, z, r, siddet) => { if (!sayi(x, y, z)) return -1; for (let i = 0; i < AN; i++) if (!al[i].var) { const q = al[i]; q.var = true; q.sil = false; q.x = x; q.y = y; q.z = z; q.r = clamp(r || 1, .2, 30); q.s = siddet >= 0 ? min(siddet, 2) : 1; q.g = 0; q.f = rs() * 50; q.kb = 0; return i; } return -1; };
  E.alevAyar = (id, x, y, z, r, siddet) => { const q = al[id]; if (!q || !q.var || !sayi(x, y, z)) return; q.x = x; q.y = y; q.z = z; if (r > 0) q.r = clamp(r, .2, 30); if (siddet >= 0) q.s = min(siddet, 2); };
  E.alevSil = id => { const q = al[id]; if (q && q.var) q.sil = true; };
  const has = (a, b) => { const v = sin(a * 127.1 + b * 311.7) * 43758.5453; return v - Math.floor(v); };
  let kozPay = 0; const alevAdim = w => { let yakin = 0; for (let i = 0; i < AN; i++) { const q = al[i]; if (!q.var) continue; q.g = M.damp(q.g, q.sil ? 0 : q.s, q.sil ? 2.2 : 1.6, w); if (q.sil && q.g < .03) { q.var = false; continue; } const d = uzak(q.x, q.y, q.z); if (d < 160) yakin += q.g * q.r / (14 + d); if (d < 420) KK.Isik.ekle(q.x, q.y + q.r * .9 + 1, q.z, 14 + q.r * 9, ALTIN, q.g * min(1.4, .35 + q.r * .16) * (.8 + .2 * sin(t * 13 + q.f) * sin(t * 7.3 + q.f * 2)));
      if (d < 260) { q.kb += w * q.g * (2 + q.r * 2.2) * (d < 110 ? 1 : .4); while (q.kb >= 1) { q.kb--; const a = rs() * TAU, k = q.r * sqrt(rs()); kor(q.x + cos(a) * k, q.y + ar(.2, 1.4) * q.r, q.z + sin(a) * k, ar(-1.5, 1.5), ar(3, 8), ar(-1.5, 1.5), ar(1.2, 3.2), ar(.025, .055), ar(.7, 1.2)); } } } kozPay = M.damp(kozPay, min(yakin * 1.6, .9), .8, w); P.zerreKor(kozPay); };
  // kartlar: yakında çok, uzakta tek. Her yalımın yeri ve boyu sabittir, yalnız filmi oynar
  const alevListe = () => { const F = P.film.yeralevi, G = P.film.duman; if (!F) return; const g = P.goz, rz = U.uRuzgar.value, tt = t, yog = P.ayar().yog; for (let i = 0; i < AN; i++) { const q = al[i]; if (!q.var || q.g < .02 || P.gorur(q.x, q.y + q.r * 2, q.z, q.r * 6) < 0) continue; const d = uzak(q.x, q.y, q.z), px = q.r / d * g.px, n = px < 2.5 ? 1 : px < 7 ? 2 : clamp(Math.round((2 + q.r * 1.1) * yog), 3, d < 60 ? 9 : 6);
      for (let k = 0; k < n; k++) { const h1 = has(q.f, k), h2 = has(q.f + 3, k), h3 = has(q.f + 7, k), a = (k + h1 * .7) / n * TAU + q.f, m = n === 1 ? 0 : q.r * (.25 + .6 * h2), tit = .88 + .12 * sin(tt * (5 + h3 * 4) + h1 * 20), b = (n === 1 ? q.r * 1.35 : q.r * (.74 + .46 * h3)) * (.45 + .55 * q.g) * tit, yk = b * (.95 + .45 * h1) * (.7 + .4 * q.g), ex = rz.x * .10, ez = rz.y * .10; P.kart(q.x + cos(a) * m + ex * yk, q.y + yk * (1.02 - .16 * h3), q.z + sin(a) * m + ez * yk, (h2 < .5 ? -1 : 1) * b, ex * .3, max(yk / b - .90, -.2), ez * .3, 0, F, tt * (22 + 6 * h3) + h1 * F.n * 7, min(1, .55 + .5 * q.g), (.40 + .16 * q.g) * (.85 + .3 * h2), .82, q.r * .5, 0, 0, 0, 0, h1); }
      // tepesinden kopan ince is
      if (G && d < 320 && q.g > .25) { const m = d < 140 ? 4 : 2; for (let k = 0; k < m; k++) { const T0 = 2.4 + q.r * .25, s = (tt / T0 + k / m + q.f) % 1, h = has(Math.floor(tt / T0 + k / m + q.f), k + i), y = q.r * (1.3 + s * 5.2), b = q.r * (.5 + 1.1 * s), o = s < .2 ? s / .2 : (1 - s) / .8; P.kart(q.x + (h - .5) * q.r + rz.x * s * q.r * 2.6, q.y + y, q.z + (has(h, 2) - .5) * q.r + rz.y * s * q.r * 2.6, h < .5 ? -b : b, 0, 0, 0, h * 6.3 + s, G, s * (G.n - 1), .34 * o * q.g, -.5 * (1 - s) * q.g, 1, b * .8, .07, .063, .06, 1, h); } } } };

  /* ---------------- duman direkleri: yerleri yaştan hesaplanır, uzaktan bakınca da hep dolu görünür ---------------- */
  const DN = 14, du = []; for (let i = 0; i < DN; i++) du.push({ var: false, x: 0, y: 0, z: 0, r: 0, s: 0, t0: 0, t1: 1e9, f: 0 });
  E.duman = (x, y, z, r, siddet, hemen) => { if (!sayi(x, y, z)) return -1; for (let i = 0; i < DN; i++) if (!du[i].var) { const q = du[i]; q.var = true; q.x = x; q.y = y; q.z = z; q.r = clamp(r || 3, .5, 40); q.s = siddet >= 0 ? min(siddet, 2) : 1; q.t0 = hemen ? t - 99 : t; q.t1 = 1e9; q.f = rs() * 50; return i; } return -1; };
  E.dumanAyar = (id, x, y, z, r, siddet) => { const q = du[id]; if (!q || !q.var || !sayi(x, y, z)) return; q.x = x; q.y = y; q.z = z; if (r > 0) q.r = clamp(r, .5, 40); if (siddet >= 0) q.s = min(siddet, 2); };
  E.dumanSil = id => { const q = du[id]; if (q && q.var && q.t1 > 1e8) q.t1 = t; };
  const dumanListe = () => { const G = P.film.duman; if (!G) return; const rz = U.uRuzgar.value, rh = sqrt(rz.x * rz.x + rz.y * rz.y), g = P.goz; for (let i = 0; i < DN; i++) { const q = du[i]; if (!q.var) continue; const omur = 9 + 5.5 * sqrt(q.r); if (t - q.t1 > omur) { q.var = false; continue; }
      const d = uzak(q.x, q.y, q.z), n = d < 180 ? 30 : d < 420 ? 22 : d < 1000 ? 15 : 11, sis = 1 + .55 * (1 - n / 30), H = q.r * 16 + 8, ac = clamp(1.05 - q.s, 0, .85) * .34, hiz = 1 / omur, taban = t * hiz * n, i0 = Math.floor(taban), ks = taban - i0;
      for (let k = 0; k < n; k++) { const no = i0 - k, s = (k + ks) / n, dog = t - s * omur; if (dog < q.t0 || dog > q.t1) continue; const h1 = has(no % 997, q.f), h2 = has(no % 991, q.f + 5), h3 = has(no % 983, q.f + 9), y = H * (1 - Math.pow(1 - s, 1.7)) , sav = s * s * H * (.25 + .55 * min(rh, 1.6)), b = q.r * (.86 + 3.6 * Math.pow(s, .85)) * (.82 + .36 * h1) * sis, kiv2 = b * .32, wx = rh > .05 ? rz.x / rh : 1, wz = rh > .05 ? rz.y / rh : 0;
        let o = min(1, s / .05) * (s < .45 ? 1 : 1 - (s - .45) / .55); o *= .84 * min(1, .35 + q.s * .65); P.kart(q.x + wx * sav + sin(h1 * TAU + s * 4) * kiv2, q.y + y + b * .3, q.z + wz * sav + cos(h1 * TAU + s * 4) * kiv2, h2 < .5 ? -b : b, 0, 0, 0, h3 * TAU + (h2 - .5) * s * 3, G, Math.pow(s, .8) * (G.n - 1), o, s < .22 ? -(1 - s / .22) * .55 * q.s : 0, 1, b * .7, .046 + ac + .085 * s, .043 + ac + .083 * s, .042 + ac + .082 * s, 1, h1); } } };

  /* ---------------- şeritler ---------------- */
  E.iz = (kanal, x, y, z, kalin, tur) => { if (!hazir || !sayi(x, y, z)) return; P.serit(kanal, x, y, z, clamp(kalin || .06, .005, 2), tur === undefined ? (typeof kanal === 'number' && kanal >= 20 ? 1 : 0) : tur); };
  // haritanın havası: kendiliğinden seçilir, E.zerre ile değiştirilir
  const HAVA = { gol: 'polen', liman: 'polen', karli: 'kar', firtina: 'yok', kul: 'kul' }; let harita = null; E.karli = false; E.zerre = (tur, guc) => { harita = KK.Arazi.ad; P.zerre(tur, guc); };
  // hızlı uçuşta kanat uçlarından çıkan buhar çizgileri; uçuş kodunun haber vermesi gerekmez
  const ka = new THREE.Vector3(), kb = new THREE.Vector3(); const kanatIz = () => { const O = KK.Oyuncu, e = O && O.e; if (!e || !e.kemik || O.olu) return; const v = O.hiz || 0, yuk = Math.abs(O.yatis || 0); if (v < 44 && !(v > 32 && yuk > .7)) return; const g = clamp((v - 40) / 25 + yuk * .3, .15, 1); for (let i = 0; i < 2; i++) { const a = i ? '_l' : '_r'; e.kemik('p1b' + (i ? '_l' : '_r'), ka); e.kemik(i ? 'p1c_l' : 'p1c_r', kb); if (!(ka.distanceToSquared(kb) > .01)) return; P.serit(i ? 'kanat_l' : 'kanat_r', kb.x + (kb.x - ka.x) * .95, kb.y + (kb.y - ka.y) * .95, kb.z + (kb.z - ka.z) * .95, .026 + .036 * g, 0); } };

  /* ---------------- sistem ---------------- */
  E.temizle = () => { for (const q of al) q.var = false; for (const q of du) q.var = false; for (const q of sk) q.t = 9; for (const q of isiklar) q.t = 9; for (const q of TP) q.t = -9; for (const q of DL) q.t = 9; N.var = N.acik = false; N.birik = N.yal = 0; spBirik = 0; damlaG = 0; if (KK.C.efekt) KK.C.efekt.damla = 0; if (P.hazir) P.temizle(); };
  const adim = (dt, w) => {
    t += w; if (KK.Arazi.ad !== harita) { harita = KK.Arazi.ad; E.karli = harita === 'karli'; P.zerre(HAVA[harita] || 'polen'); } P.zaman(w); P.adim(w); for (let i = 0; i < SK; i++) { const q = sk[i]; if (q.t < q.T) { q.t += w; if (q.t > 0) { q.x += q.vx * w; q.z += q.vz * w; q.vx *= 1 - 1.6 * w; q.vz *= 1 - 1.6 * w; } } }
    for (let i = 0; i < isiklar.length; i++) { const q = isiklar[i]; if (q.t >= q.T) continue; const s = 1 - q.t / q.T; KK.Isik.ekle(q.x, q.y, q.z, q.r, q.k, q.g * s * s); q.t += w; }
    alevAdim(w); kanatIz(); if (damlaG > 0 || KK.C.efekt.damla > 0) { KK.C.efekt.damla = damlaG; damlaG = max(0, damlaG - dt * .55); } for (let i = 0; i < DL.length; i++) DL[i].t += w; };
  // sıcak havanın titremesi: alevin üstünde, yangınlarda, patlama dalgasında
  const DL = []; for (let i = 0; i < 6; i++) DL.push({ t: 9, T: 1, x: 0, y: 0, z: 0, r: 0 }); const dalgaAt = (x, y, z, r, T) => { let e = DL[0]; for (let i = 1; i < DL.length; i++) if (DL[i].t / DL[i].T > e.t / e.T) e = DL[i]; e.t = 0; e.T = T; e.x = x; e.y = y; e.z = z; e.r = r; };
  const isiListe = geri => {
    for (let i = 0; i < DL.length; i++) { const q = DL[i]; if (q.t >= q.T) continue; const s = max(q.t - geri, 0) / q.T, k = 1 - s; P.isi(q.x, q.y, q.z, q.r * (1 - k * k * k), 0, 0, 0, k * k * .9, 1); }
    if (N.acik && t - N.son < .1) { const L = min(N.uz, 60); for (let i = 0; i < 4; i++) { const f = .14 + i * .24, d = L * f; P.isi(N.x + N.dx * d, N.y + N.dy * d + 1 + d * .05, N.z + N.dz * d, 1.8 + d * .13, N.dx * .9, N.dy * .9, N.dz * .9, N.guc * .8, 0); } }
    for (let i = 0; i < AN; i++) { const q = al[i]; if (q.var && q.g > .2 && q.r > .8 && uzak(q.x, q.y, q.z) < 130) P.isi(q.x, q.y + q.r * 2.3, q.z, q.r * 1.5, 0, .4, 0, q.g * .7, 0); } };
  const liste = geri => { t -= geri; topCiz(geri); isiListe(geri); alevListe(); dumanListe(); suListe(geri); t += geri; };
  let soz = null; E.yukle = () => soz || (soz = P.yukle().then(() => { turler(); hazir = E.hazir = true; KK.Ana.sistem({ ad: 'efekt', sira: 70, adim, ciz: a => P.ciz(a, liste) }); }).catch(e => { soz = null; throw e; }));
  E.adim = adim; E.liste = liste;
})(window.KK);
