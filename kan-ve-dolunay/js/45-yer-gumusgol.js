/* Gümüşgöl: adadaki yarı kule, iki uzun iskele, batık kayıklar. Modeller: atolye/kuzey (Blender). */
(function (KD) {
  'use strict';
  KD.Yer.push({ ad: 'gumusgol', modeller: [['yari_kule', { adet: 1, uzak: 480, lod: 55 }], ['iskele', { adet: 20, uzak: 230, lod: 32 }], ['kayik', { adet: 6, uzak: 170, lod: 30 }]],
    koy() {
      const V = KD.Varlik, kot = (ad, x, y, z, yon, k) => V.koy(ad, x, z, yon || 0, k || 1, 1, y - KD.Arazi.y(x, z)), L = (x, y, z, r, o) => KD.Isiklar.push(Object.assign({ x, y, z, r: r || 9, alev: 1 }, o));
      kot('yari_kule', -7, 8.6, -4); L(-11.4, 33.4, -4.3, 20);
      // iskeleler: kıyıdan taşa doğru düz, 5 m en, 6,3 m'lik parçalar; fener sırayla iki yanda
      for (const [x0, z0, x1, z1, s0, n] of [[-24, 90, -6, 35, -4.3, 10], [34, -58, 12, -10, -4, 9]]) { const b = Math.hypot(x1 - x0, z1 - z0), dx = (x1 - x0) / b, dz = (z1 - z0) / b, yon = Math.atan2(-dx, -dz); for (let i = 0; i < n; i++) { const s = s0 + 6.3 * (i + 0.5), x = x0 + dx * s, z = z0 + dz * s, ters = i % 2, y = yon + (ters ? Math.PI : 0), S = Math.sin(y), C = Math.cos(y); kot('iskele', x, 6.05, z, y); L(x + 2.05 * C - 1.35 * S, 7.55, z - 2.05 * S - 1.35 * C, 8, { alev: 0 }); } }
      for (const [x, z, y, k] of [[-31, 80, 0.5, 1], [-2.5, 47, 2.3, 0.95], [40, -48, -0.7, 1.05], [29, 14, 1.9, 1], [-34, 22, -1.2, 1.1]]) kot('kayik', x, 5.0, z, y, k);
      Object.assign(KD.Bolge.id.gumusgol.yer = KD.Bolge.id.gumusgol.yer || {}, { tas: [0, 16], nobet: [[-28, 102], [38, -66], [-11, 8]], dogus: [[-11, 50], [15, -17], [8, 4]], kare: [18, 70], tepe: [[-11.4, 33, -4.3]] });
    } });
})(window.KD);
