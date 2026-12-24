/* Eski Maden (270, 260): üç basamaklı ocak, kristaller, batı basamağında ayak tekerlekli vinç, dipte tünel ağzı.
   Ay karesi: (283, 298) noktasından bakınca ay, vincin kancasında asılı durur. */
(function (KD) {
  'use strict';
  const CX = 270, CZ = 260, RD = Math.PI / 180, V = KD.Varlik, kut = (aci, r) => [CX + Math.sin(aci * RD) * r, CZ - Math.cos(aci * RD) * r]; // aci: 0 kuzey, 90 doğu
  const b = KD.Bolge.id.maden, Y = b.yer = Object.assign(b.yer || {}, { tas: [CX, CZ], nobet: [[216, 259], [274.5, 217.8], [293, 293]], dogus: [[246.5, 266], [262, 288.5], [299.5, 251], [285, 236.5]], tepe: [[266, 39.6, 249], [230.5, 19.1, 254], [229.2, 32.6, 254.2]], kare: [283, 298] });
  // büyük kristaller (savaşta patlatılır): [açı, yarıçap, ölçek, yana dönme]; sırtı duvarda, ocağın ortasına yatık
  const BUYUK = [[322, 22.4, 1.0, 8], [28, 22.2, .92, -10], [84, 22.0, .8, 12], [338, 31.8, 1.0, -6], [58, 32.0, .95, 10], [196, 29.6, .7, 0], [318, 39.6, 1.05, 10], [38, 41.8, 1.0, -12], [232, 41.6, .9, 6]];
  const KUCUK = [[314, 21.6, .8], [330, 23.2, .55], [36, 22.8, .7], [20, 22.9, .5], [76, 21.9, .6], [92, 22.4, .5], [112, 22.6, .75], [140, 22.4, .6], [166, 22.5, .5], [344, 32.2, .75], [331, 31.4, .5], [50, 32.4, .7], [66, 31.4, .55], [92, 30.6, .5], [310, 31.2, .7], [272, 32.2, .6], [310, 40.4, .8], [326, 39.4, .55], [30, 39.8, .6], [47, 42.4, .75], [240, 42.2, .7], [224, 41.4, .55], [205, 41.8, .8], [182, 42.8, .6], [128, 42.4, .8], [262, 41.8, .6], [351, 46.8, .6], [104, 47.6, .55]];
  KD.Yer.push({ ad: 'maden', modeller: [['kristal1', { adet: 9, uzak: 300, lod: 42 }], ['kristal2', { adet: 40, uzak: 190 }], ['vinc', { adet: 1, uzak: 520, lod: 110 }], ['iskele_ahsap', { adet: 16, uzak: 240, lod: 60 }], ['maden_agzi', { adet: 1, uzak: 260, lod: 80 }], ['lamba', { adet: 60, uzak: 170 }]], koy: () => {
    const I = KD.Isiklar, yaz = (q, ad) => { const p = kut(q[0], q[1]), o = V.koy(ad, p[0], p[1], (-q[0] + (q[3] || 0)) * RD, q[2], 1, -.15); return o; };
    Y.kristalO = BUYUK.map(q => { const o = yaz(q, 'kristal1'); o.isik = { x: o.x - Math.sin(q[0] * RD) * 1.2, y: o.y + 2.2 * q[2], z: o.z + Math.cos(q[0] * RD) * 1.2, r: 13 * q[2], alev: 0, g: .9 }; I.push(o.isik); return o; }); Y.kristal = Y.kristalO.map(o => [o.x, o.y, o.z]);
    KUCUK.forEach((q, i) => { yaz([q[0], q[1], q[2], (i * 47) % 60 - 30], 'kristal2'); if (i % 3 === 0) { const p = kut(q[0], q[1]); I.push({ x: p[0], y: KD.Arazi.y(p[0], p[1]) + 1, z: p[1], r: 7, alev: 0, g: .6 }); } });
    // kristal ezgisi: beş küçük kristal, soldan sağa büyür
    Y.ezgi = [0, 1, 2, 3, 4].map(i => kut(100 + i * 4.2, 52 + (i % 2) * 1.2)); Y.ezgiO = Y.ezgi.map((p, i) => V.koy('kristal2', p[0], p[1], (-100 - i * 4) * RD, .42 + i * .09));
    // vinç: kolu (266, 249) üstüne uzanır
    V.koy('vinc', 230.5, 254, Math.atan2(5, 35.5), 1, 1, 9.5 - KD.Arazi.y(230.5, 254)); I.push({ x: 265.9, y: 41.6, z: 249, r: 12, alev: 0 });
    // tünel ağzı: dipte, kuzeydoğu duvarında
    const t = kut(12, 20.6); V.koy('maden_agzi', t[0], t[1], -12 * RD, 1, 1, -4.95 - KD.Arazi.y(t[0], t[1])); I.push({ x: t[0] - 2, y: -2, z: t[1] + 2.5, r: 11, alev: 0, renk: 'amber' }); Y.tunel = [t[0], t[1]];
    // iskeleler: [açı, yarıçap, kat]
    for (const [a, r, k] of [[345, 22.6, 2], [353, 22.4, 1], [300, 33.0, 2], [309, 33.2, 1], [44, 33.0, 2], [68, 22.3, 2], [205, 33.6, 1], [285, 36.6, 0]]) for (let i = 0; i < k; i++) { const p = kut(a, r); V.koy('iskele_ahsap', p[0], p[1], -a * RD, 1, 1 - i * .06, i * 3.5); }
    // sis tabanı 4 m'de, ocağın dibi -5 m: kamera ocağın içindeyken taban aşağı iner ki dövüş meydanı görünsün. Dışarıdan bakınca ocak sis dolu kalır
    let z0 = 0; KD.Ana.sistemler.push({ yer: 1, ciz: () => { const S = KD.U.uSis.value, k = KD.C.kam.position, r = Math.hypot(k.x - CX, k.z - CZ); if (!z0) z0 = S.z; if (r > 90) return; const p = KD.M.smooth(50, 38, r) * KD.M.smooth(24, 14, k.y); S.z = z0 - 12 * p; } });
  } });
})(window.KD);
