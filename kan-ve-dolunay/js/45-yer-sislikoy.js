/* Sisliköy: taşın çevresinde on iki ahşap ev, saat kulesi, kuyu, damdan dama kalaslar. Işıklı pencereler ayrı küçük model:
   aynı ev her yerde başka yanar, karanlık 24 pencereyi savaş kodu bölge alındıkça açar (yer.pencere). */
(function (KD) {
  'use strict';
  // Yaşanan yerlerin ortak araçları (köy, değirmen, kervansaray dosyalarının üçünde de var; ilk yüklenen kurar)
  const YA = KD.YerArac = KD.YerArac || (() => {
    const A = {};
    // modeldeki nokta (glTF uzayı) -> dünya
    A.dunya = (o, p) => [o.x + (p[0] * o.c + p[2] * o.s) * o.k, o.y + p[1] * o.k, o.z + (p[2] * o.c - p[0] * o.s) * o.k];
    // Pişmiş kehribar: pencere camı ('cam' katmanı) ve duvardaki kehribar ışık lekeleri (köşe başına aK.w = 0) toprağın sahibinden bağımsız, hep sıcak yanar (GORSEL 1.6).
    // Motor bunu kendisi yaparsa değiştirecek satır bulunmaz, zararsız kalır
    A.sicak = adlar => { for (const a of adlar) { const m = KD.Yapi.modeller[a]; if (m) for (const L of m.lod) for (const q of L) { const t = q.me.material; t.vertexShader = t.vertexShader.replace('vK = float(aK.x);', 'vK = float(aK.x) + (aK.w < 128u ? .25 : 0.);'); t.fragmentShader = t.fragmentShader.replace('vec3 lam = kar3(', 'vec3 lam = abs(vK - 9.) < .1 ? vec3(1.5, .42, .30) : fract(vK) > .1 ? vec3(1.6, .90, .40) : kar3('); } } };
    // modelin içindeki fenerler (ek.isik) sahibin renginde yanar
    A.fenerler = (o, m, ek) => { for (const p of m.ek.isik || []) { const w = A.dunya(o, p); KD.Isiklar.push(Object.assign({ x: w[0], y: w[1], z: w[2], r: 9, alev: 0 }, ek)); } };
    return A;
  })();
  const S = [-330, 0];
  // ad, x, z, yön: ön yüz (cumba, kapı) meydana ya da sokağa bakar
  const EV = [['ev1', -348, -17.4, 0.942], ['ev3', -326.2, -23.7, -0.053], ['ev2', -312.5, -17.8, -0.847], ['ev3', -306.7, -3.9, -1.545], ['ev1', -309.4, 13.1, -1.981], ['ev3', -321.4, 22.4, -2.862], ['ev1', -338.6, 22.4, 2.863],
    ['ev2', -351.2, 13.2, 2.206], ['ev1', -353.9, -2.3, 1.37], ['ev2', -291.5, -8, 0.105], ['ev3', -297.5, 21.5, 3.578], ['ev1', -321.5, -41, 4.573]];
  // kalas köprüler: x, z, yön, saçak kotu (yerden)
  const KALAS = [[-311.1, 3.9, 0, 6.1]];
  KD.Yer.push({ ad: 'sislikoy', modeller: [['ev1', { adet: 6, lod: 42 }], ['ev2', { adet: 4, lod: 42 }], ['ev3', { adet: 5, lod: 42 }], ['saat_kulesi', { adet: 1, lod: 60, uzak: 700 }], ['kuyu', { adet: 1, lod: 40, uzak: 160 }], ['kalas', { adet: 8, uzak: 130, golge: false }], ['isikli_cam', { adet: 140, uzak: 300, golge: false }], ['camasir', { adet: 4, uzak: 120 }]],
    koy() {
      const V = KD.Varlik, R = KD.M.RNG(505), baca = [], bos = [], yer = KD.Bolge.id.sislikoy.yer = {}; YA.sicak(['ev1', 'ev2', 'ev3', 'saat_kulesi', 'isikli_cam']);
      const cam = (p, yon, k, sonuk) => { const c = KD.Yapi.koy('isikli_cam', p[0], p[1], p[2], yon, k, 1); c.gizli = !!sonuk; return c; };
      EV.forEach((e, i) => { const m = V.yap[e[0]], o = V.koy(e[0], e[1], e[2], e[3], 1, 0.9 + R() * 0.2, 0.05); YA.fenerler(o, m); for (const b of m.ek.baca) baca.push(YA.dunya(o, b)); for (const p of m.ek.pencere) { const w = YA.dunya(o, p), q = R(); if (q < 0.40) cam(w, o.yon + p[3], p[4]); else bos.push([w, o.yon + p[3], p[4]]); } });
      yer.pencere = []; for (let i = 0; i < 24 && bos.length; i++) { const b = bos.splice(Math.floor(R() * bos.length), 1)[0]; yer.pencere.push(cam(b[0], b[1], b[2], true)); } // sönük pencereler: gizli = false yapınca yanar
      const k = V.koy('saat_kulesi', -341, -32, 0.315, 1, 1, 0.05); YA.fenerler(k, V.yap.saat_kulesi); KD.Isiklar.push({ x: -340, y: k.y + 13.2, z: -27.6, r: 13, alev: 0, g: 1.2 });
      const q = V.koy('kuyu', -318, 12, 0.9, 1, 1, 0); YA.fenerler(q, V.yap.kuyu, { r: 7 });
      for (const a of KALAS) V.koy('kalas', a[0], a[1], a[2], 1, 1, a[3]);
      Object.assign(yer, { tas: S, nobet: [[-288, 8], [-334, -46], [-356, 35]], dogus: [[-292, 4], [-347, -37], [-329, 37]], tepe: [[-341, k.y + V.yap.saat_kulesi.ek.tepe[1], -32]], kare: [-327, 10], ani: [-318, 12], baca });
    } });
})(window.KD);
