/* Eski Maden (270, 260): üç basamaklı ocak, kristaller, batı basamağında ayak tekerlekli vinç, dipte tünel ağzı.
   Ay karesi: (283, 298) noktasından bakınca ay, vincin kancasında asılı durur. */
(function (KD) {
  'use strict';
  const CX = 270, CZ = 260, RD = Math.PI / 180, V = KD.Varlik, kut = (aci, r) => [CX + Math.sin(aci * RD) * r, CZ - Math.cos(aci * RD) * r]; // aci: 0 kuzey, 90 doğu
  const b = KD.Bolge.id.maden, Y = b.yer = Object.assign(b.yer || {}, { tas: [CX, CZ], nobet: [[216, 259], [274.5, 217.8], [293, 293]], dogus: [[246.5, 266], [262, 288.5], [299.5, 251], [285, 236.5]], tepe: [[266, 39.6, 249], [230.5, 19.1, 254], [229.2, 32.6, 254.2]], kare: [283, 298] });
  // büyük kristaller (savaşta patlatılır): [açı, yarıçap, ölçek, yana dönme]; sırtı duvarda, ocağın ortasına yatık
  const BUYUK = [[325, 22.9, 1.28, 25], [31, 22.6, 1.0, -30], [88, 22.2, .85, 20], [336.5, 32.4, 1.05, -28], [62, 32.4, 1.15, 25], [194, 30.6, .75, 10], [311, 40.2, 1.2, 30], [37, 42.2, 1.05, -25], [229, 41.9, .95, 15]];
  const KUCUK = [[314, 21.6, .8], [330, 23.2, .55], [36, 22.8, .7], [20, 22.9, .5], [76, 21.9, .6], [92, 22.4, .5], [112, 22.6, .75], [140, 22.4, .6], [166, 22.5, .5], [344, 32.2, .75], [331, 31.4, .5], [50, 32.4, .7], [66, 31.4, .55], [92, 30.6, .5], [310, 31.2, .7], [272, 32.2, .6], [310, 40.4, .8], [326, 39.4, .55], [30, 39.8, .6], [47, 42.4, .75], [240, 42.2, .7], [224, 41.4, .55], [205, 41.8, .8], [182, 42.8, .6], [128, 42.4, .8], [262, 41.8, .6], [351, 46.8, .6], [104, 47.6, .55]];
  KD.Yer.push({ ad: 'maden', modeller: [['kristal1', { adet: 9, uzak: 300, lod: 42 }], ['kristal2', { adet: 40, uzak: 190 }], ['vinc', { adet: 1, uzak: 520, lod: 110 }], ['iskele_ahsap', { adet: 16, uzak: 240, lod: 60 }], ['maden_agzi', { adet: 1, uzak: 260 }], ['maden_zemin', { adet: 1, uzak: 170, golge: false }], ['vagon', { adet: 7, uzak: 150 }], ['moloz', { adet: 24, uzak: 130 }], ['cit_ahsap', { adet: 60, uzak: 110 }], ['sandik', { adet: 40, uzak: 85 }], ['fici', { adet: 30, uzak: 85 }], ['lamba', { adet: 60, uzak: 170 }]], koy: () => {
    const I = KD.Isiklar, yaz = (q, ad) => { const p = kut(q[0], q[1]), o = V.koy(ad, p[0], p[1], (-q[0] + (q[3] || 0)) * RD, q[2], 1, -.15); return o; };
    Y.kristalO = BUYUK.map(q => { const o = yaz(q, 'kristal1'); o.isik = { x: o.x - Math.sin(q[0] * RD) * 1.2, y: o.y + 2.2 * q[2], z: o.z + Math.cos(q[0] * RD) * 1.2, r: 13 * q[2], alev: 0, g: .9 }; I.push(o.isik); return o; }); Y.kristal = Y.kristalO.map(o => [o.x, o.y, o.z]);
    KUCUK.forEach((q, i) => { yaz([q[0], q[1], q[2], (i * 47) % 60 - 30], 'kristal2'); if (i % 3 === 0) { const p = kut(q[0], q[1]); I.push({ x: p[0], y: KD.Arazi.y(p[0], p[1]) + 1, z: p[1], r: 7, alev: 0, g: .6 }); } });
    // kristal ezgisi: beş küçük kristal, soldan sağa büyür
    Y.ezgi = [0, 1, 2, 3, 4].map(i => kut(100 + i * 4.2, 52 + (i % 2) * 1.2)); Y.ezgiO = Y.ezgi.map((p, i) => V.koy('kristal2', p[0], p[1], (-100 - i * 4) * RD, .42 + i * .09));
    // vinç: kolu (266, 249) üstüne uzanır
    V.koy('vinc', 230.5, 254, Math.atan2(5, 35.5), 1, 1, 9.5 - KD.Arazi.y(230.5, 254)); I.push({ x: 266.6, y: 42.6, z: 248.9, r: 12, alev: 0 });
    // tünel ağzı: dipte, kuzeydoğu duvarında
    const t = kut(12, 20.6); V.koy('maden_agzi', t[0], t[1], -12 * RD, 1, 1, -4.95 - KD.Arazi.y(t[0], t[1])); I.push({ x: t[0] - 2, y: -2, z: t[1] + 2.5, r: 11, alev: 0, renk: 'amber' }); Y.tunel = [t[0], t[1]];
    // yer döşemesi: sarmal ray ve taştan yayılan damarlar (araziye göre üretildi)
    V.koy('maden_zemin', CX, CZ, 0); const sar = q => [CX + (47.5 - 31 * q) * Math.cos(-2.6 + 7.6 * q), CZ + (47.5 - 31 * q) * Math.sin(-2.6 + 7.6 * q)], vagon = (x, z, yon, dy) => V.koy('vagon', x, z, yon, 1, 1, dy === undefined ? 0.03 : dy);
    for (const q of [0.115, 0.30, 0.335, 0.56, 0.80]) { const p = sar(q), e = sar(q + 0.01); vagon(p[0], p[1], Math.atan2(e[0] - p[0], e[1] - p[1])); } { const p = kut(11, 18.4); vagon(p[0], p[1], -14 * RD); }
    // iskeleler: [açı, yarıçap, kat]; yan yana gelenler tek sıra durur
    for (const [a, r, k] of [[318.5, 33.4, 2], [324, 33.4, 2], [329.5, 33.3, 1], [340, 22.9, 2], [348.5, 22.7, 2], [357, 22.6, 1], [50, 33.6, 2], [55.5, 33.6, 1], [70, 22.6, 2], [78.5, 22.6, 1], [205, 33.4, 1]]) for (let i = 0; i < k; i++) { const p = kut(a, r); V.koy('iskele_ahsap', p[0], p[1], -a * RD, 1, 1 - i * .06, i * 3.5); }
    // basamak kenarlarında çit, duvar diplerinde moloz, sandık, fıçı
    for (const [a0, a1, r] of [[118, 152, 37.6], [168, 200, 37.3], [214, 262, 36.9], [20, 42, 27.4], [84, 112, 46.8], [300, 316, 46.9]]) { const n = Math.floor((a1 - a0) * RD * r / 4.05); for (let i = 0; i < n; i++) { const a = a0 + (i + .5) * (a1 - a0) / n, p = kut(a, r); if ((i * 7 + a0) % 5 === 0) continue; V.koy('cit_ahsap', p[0], p[1], -a * RD, 1, .95, 0); } }
    for (const [a, r, k] of [[305, 21.6, 1], [334, 22.6, .8], [48, 22.4, 1.1], [100, 22.0, .9], [126, 21.8, 1.1], [152, 21.7, .8], [186, 21.4, 1], [212, 21.6, .8], [348, 31.8, .9], [30, 32.4, 1], [74, 32, .8], [300, 41.6, 1], [55, 41.4, .9], [140, 41.8, 1], [192, 41.6, .9], [250, 41.4, 1.1], [330, 45.6, .8]]) { const p = kut(a, r); V.koy('moloz', p[0], p[1], a * .37, k, .92 + (a % 7) * .03, -.08); }
    for (const [a, r, m, y] of [[33, 19.4, 'sandik', 0], [36.5, 18.6, 'sandik', 0], [35, 19.0, 'sandik', .9], [30, 18.4, 'fici', 0], [27.4, 19.6, 'fici', 0], [343, 18.9, 'fici', 0], [346.5, 19.4, 'sandik', 0], [152, 40.8, 'sandik', 0], [150.6, 41.8, 'fici', 0], [262, 40.2, 'sandik', 0], [259.8, 40.8, 'sandik', 0], [257.5, 40.2, 'fici', 0]]) { const p = kut(a, r); V.koy(m, p[0], p[1], a * .71, m === 'sandik' && y ? .78 : 1, 1, y); }
    for (const [x, z, yon] of [[219.5, 266, 2.6], [226.5, 233, .6], [286.5, 299.5, 2.2]]) { const o = V.koy('lamba', x, z, yon, 1, 1, -.05); I.push({ x: x + Math.cos(yon) * .6, y: o.y + 2.4, z: z - Math.sin(yon) * .6, r: 9, alev: 0 }); }
    // sis tabanı 4 m'de, ocağın dibi -5 m: kamera ocağın içindeyken taban aşağı iner ki dövüş meydanı görünsün. Dışarıdan bakınca ocak sis dolu kalır
    let z0 = 0; KD.Ana.sistemler.push({ yer: 1, ciz: () => { const S = KD.U.uSis.value, k = KD.C.kam.position, r = Math.hypot(k.x - CX, k.z - CZ); if (!z0) z0 = S.z; if (r > 90) return; const p = KD.M.smooth(50, 38, r) * KD.M.smooth(24, 14, k.y); S.z = z0 - 12 * p; } });
  } });
})(window.KD);
