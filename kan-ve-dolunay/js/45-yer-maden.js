/* Eski Maden (270, 260): üç basamaklı ocak. Dipte taş ve ondan yayılan ışıklı damarlar, kuzey duvarında tünel ağzı, sarmal yolda ray, batı basamağında ayak tekerlekli vinç.
   Ay karesi: (283, 298) noktasından bakınca ay, vincin kancasında asılı durur. Vincin kolu yürünür: ocağın 45 m üstünde biten bir rampa. */
(function (KD) {
  'use strict';
  const CX = 270, CZ = 260, RD = Math.PI / 180, V = KD.Varlik, kut = (aci, r) => [CX + Math.sin(aci * RD) * r, CZ - Math.cos(aci * RD) * r]; // aci: 0 kuzey, 90 doğu
  const b = KD.Bolge.id.maden, v = KD.VERI ? KD.VERI.bolge[9] : { nobet: [[216, 244], [286, 202], [322, 282]], dogus: [[275, 242], [288, 266], [254, 266]] };
  const Y = b.yer = Object.assign(b.yer || {}, { tas: [CX, CZ], nobet: v.nobet, dogus: v.dogus, tepe: [[265.7, 39.5, 249.1], [230.5, 19.1, 254], [229, 32.6, 254.2]], kare: [283, 298], tunel: kut(333, 17.5) });
  // birliklerin yolu: nöbetlerden ve doğuş yerlerinden taşa düz şeritler boş kalır
  const serbest = (x, z, m) => { for (const L of [v.nobet, v.dogus]) for (const p of L) { const ux = CX - p[0], uz = CZ - p[1], k = KD.M.clamp(((x - p[0]) * ux + (z - p[1]) * uz) / (ux * ux + uz * uz), 0, 1); if (Math.hypot(p[0] + ux * k - x, p[1] + uz * k - z) < m) return false; } return true; };
  // kristaller: [açı, yarıçap, ölçek, yana dönme]; sırtı duvarda, ocağın ortasına yatık
  const BUYUK = [[301, 22.0, 1.28, 25], [33, 22.7, 1.05, -30], [88, 22.2, .85, 20], [2.5, 32.2, 1.12, -20], [62, 32.4, 1.15, 25], [194, 30.6, .75, 10], [311, 40.2, 1.2, 30], [37, 42.2, 1.05, -25], [229, 41.9, .95, 15]];
  const KUCUK = [[295, 21.4, .8], [306.5, 21.3, .55], [38, 22.6, .7], [28.5, 22.4, .55], [81, 21.9, .6], [93, 22.4, .5], [98, 21.6, .75], [140, 22.4, .6], [166, 22.5, .5], [356, 31.6, .6], [331, 31.4, .5], [50, 32.4, .7], [67, 31.4, .55], [92, 30.6, .5], [308, 31.2, .7], [272, 32.2, .6], [305, 40.4, .8], [318, 39.4, .55], [30, 39.8, .6], [47, 42.4, .75], [240, 42.2, .7], [224, 41.4, .55], [205, 41.8, .8], [182, 42.8, .6], [128, 42.4, .8], [262, 41.8, .6], [351, 46.8, .6], [98, 47.6, .55]];
  KD.Yer.push({ ad: 'maden', modeller: [['kristal1', { adet: 16, uzak: 300, lod: 42 }], ['kristal2', { adet: 40, uzak: 190 }], ['vinc', { adet: 1, uzak: 520, lod: 110 }], ['iskele_ahsap', { adet: 18, uzak: 240, lod: 60 }], ['maden_agzi', { adet: 1, uzak: 260 }], ['maden_zemin', { adet: 1, uzak: 170, golge: false }], ['maden_arabasi', { adet: 7, uzak: 150 }], ['moloz', { adet: 24, uzak: 130 }], ['cit_ahsap', { adet: 60, uzak: 110 }], ['sandik', { adet: 40, uzak: 85 }], ['fici', { adet: 30, uzak: 85 }], ['lamba', { adet: 60, uzak: 170 }]], koy: () => {
    const I = KD.Isiklar, A = KD.Arazi.y, yaz = (q, ad) => { const p = kut(q[0], q[1]); return serbest(p[0], p[1], 2.6) ? V.koy(ad, p[0], p[1], (-q[0] + (q[3] || 0)) * RD, q[2], 1, -.15) : null; };
    Y.kristalO = BUYUK.map(q => { const o = yaz(q, 'kristal1'); if (!o) return null; o.isik = { x: o.x - Math.sin(q[0] * RD) * 1.2, y: o.y + 2.2 * q[2], z: o.z + Math.cos(q[0] * RD) * 1.2, r: 13 * q[2], alev: 0, g: .9 }; I.push(o.isik); return o; }).filter(o => o); Y.kristal = Y.kristalO.map(o => [o.x, o.y, o.z]);
    KUCUK.forEach((q, i) => { if (!yaz([q[0], q[1], q[2], (i * 47) % 60 - 30], 'kristal2') || i % 3) return; const p = kut(q[0], q[1]); I.push({ x: p[0], y: A(p[0], p[1]) + 1, z: p[1], r: 7, alev: 0, g: .6 }); });
    // kristal ezgisi: doğu kıyısında yay çizen beş küçük kristal, soldan sağa büyür
    Y.ezgi = [0, 1, 2, 3, 4].map(i => { const a = (195 + i * 34) * RD; return [318 + Math.cos(a) * 3.1, 276 + Math.sin(a) * 3.1]; }); Y.ezgiO = Y.ezgi.map((p, i) => V.koy('kristal2', p[0], p[1], Math.atan2(318 - p[0], 276 - p[1]), .40 + i * .09));
    // vinç: kolu (266, 249) üstüne uzanır
    V.koy('vinc', 230.5, 254, Math.atan2(5, 35.5), 1, 1, 9.5 - A(230.5, 254)); I.push({ x: 266.6, y: 42.6, z: 248.9, r: 12, alev: 0 });
    // tünel ağzı: dipte, kuzey duvarında, ay karesinde taşın tam arkasında
    const t = kut(333, 19.9); V.koy('maden_agzi', t[0], t[1], -333 * RD, 1, 1, -4.95 - A(t[0], t[1])); { const p = kut(333, 17.6); I.push({ x: p[0], y: -2.2, z: p[1], r: 11, alev: 0, renk: 'amber' }); }
    // yer döşemesi: sarmal ray ve taştan yayılan damarlar (araziye göre üretildi)
    V.koy('maden_zemin', CX, CZ, 0); const sar = q => [CX + (47.5 - 31 * q) * Math.cos(-2.6 + 7.6 * q), CZ + (47.5 - 31 * q) * Math.sin(-2.6 + 7.6 * q)], araba = (x, z, yon) => V.koy('maden_arabasi', x, z, yon, 1, 1, 0.03);
    for (const q of [0.115, 0.30, 0.335, 0.56, 0.715]) { const p = sar(q), e = sar(q + 0.01); araba(p[0], p[1], Math.atan2(e[0] - p[0], e[1] - p[1])); } { const p = kut(333, 17.3); araba(p[0], p[1], -333 * RD); }
    // iskeleler: [açı, yarıçap, kat]; yan yana gelenler tek sıra durur
    for (const [a, r, k] of [[318.5, 33.4, 2], [324, 33.4, 2], [329.5, 33.3, 1], [359.5, 22.8, 2], [47, 22.6, 2], [55.5, 22.6, 1], [50, 33.6, 2], [71, 22.6, 2], [205, 33.4, 1], [262, 32.8, 2]]) for (let i = 0; i < k; i++) { const p = kut(a, r); if (serbest(p[0], p[1], 3.2)) V.koy('iskele_ahsap', p[0], p[1], -a * RD, 1, 1 - i * .06, i * 3.5); }
    // basamak kenarlarında çit, duvar diplerinde moloz, sandık, fıçı
    for (const [a0, a1, r] of [[118, 152, 37.6], [168, 200, 37.3], [214, 262, 36.9], [24, 42, 27.4], [70, 107, 46.8], [300, 318, 46.9]]) { const n = Math.floor((a1 - a0) * RD * r / 4.05); for (let i = 0; i < n; i++) { const a = a0 + (i + .5) * (a1 - a0) / n, p = kut(a, r); if ((i * 7 + a0) % 5 === 0 || !serbest(p[0], p[1], 3.6)) continue; V.koy('cit_ahsap', p[0], p[1], -a * RD, 1, .95, 0); } }
    for (const [a, r, k] of [[309, 20.6, .9], [41, 22.4, 1.1], [100, 22.0, .9], [126, 21.8, 1.1], [152, 21.7, .8], [186, 21.4, 1], [212, 21.6, .8], [347, 31.8, .9], [30, 32.4, 1], [74, 32, .8], [298, 41.6, 1], [55, 41.4, .9], [140, 41.8, 1], [192, 41.6, .9], [250, 41.4, 1.1], [334, 45.6, .8]]) { const p = kut(a, r); if (serbest(p[0], p[1], 2.6)) V.koy('moloz', p[0], p[1], a * .37, k, .92 + (a % 7) * .03, -.08); }
    for (const [a, r, m, y] of [[41, 19.4, 'sandik', 0], [44.5, 18.6, 'sandik', 0], [43, 19.0, 'sandik', .9], [38, 18.4, 'fici', 0], [35.4, 19.6, 'fici', 0], [352.5, 18.7, 'fici', 0], [356, 19.5, 'sandik', 0], [359.6, 19.2, 'fici', 0], [152, 40.8, 'sandik', 0], [150.6, 41.8, 'fici', 0], [262, 40.2, 'sandik', 0], [259.8, 40.8, 'sandik', 0], [257.5, 40.2, 'fici', 0]]) { const p = kut(a, r); if (serbest(p[0], p[1], 2)) V.koy(m, p[0], p[1], a * .71, m === 'sandik' && y ? .78 : 1, 1, y); }
    for (const [x, z, yon] of [[219.5, 266, 2.6], [226.5, 233, .6], [286.5, 299.5, 2.2]]) { const o = V.koy('lamba', x, z, yon, 1, 1, -.05); I.push({ x: x + Math.cos(yon) * .6, y: o.y + 2.4, z: z - Math.sin(yon) * .6, r: 9, alev: 0 }); }
    // sis tabanı 4 m'de, ocağın dibi -5 m: kamera ocağın içindeyken taban aşağı iner ki dövüş meydanı görünsün. Dışarıdan bakınca ocak sis dolu kalır
    let z0 = 0; KD.Ana.sistemler.push({ yer: 1, ciz: () => { const S = KD.U.uSis.value, k = KD.C.kam.position, r = Math.hypot(k.x - CX, k.z - CZ); if (!z0) z0 = S.z; if (r > 90) return; const p = KD.M.smooth(50, 38, r) * KD.M.smooth(24, 14, k.y); S.z = z0 - 12 * p; } });
  } });
})(window.KD);
