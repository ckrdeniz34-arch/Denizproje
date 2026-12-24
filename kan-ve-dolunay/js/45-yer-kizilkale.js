/* Kızılkale: kayalığın tepesindeki kale, yukarı köprüsü, avlusu ve Ay Penceresi. */
(function (KD) {
  'use strict';
  const X = 0, Z = -400, Y = 56, SINIR = 170; // bu uzaklıktan sonra siluet modeli çizilir
  KD.Yer.push({ ad: 'kizilkale', modeller: [['kizilkale', { adet: 1, uzak: 1e9, lod: 80 }], ['kizilkale_uzak', { adet: 1, uzak: 1e9, golge: false }]],
    koy() {
      const V = KD.Varlik, dy = Y - KD.Arazi.y(X, Z), a = V.koy('kizilkale', X, Z, 0, 1, 1, dy), b = V.koy('kizilkale_uzak', X, Z, 0, 1, 1, dy), g = KD.C.kam.position, yakin = () => Math.hypot(g.x - X, g.y - Y - 20, g.z - Z) - 75 < SINIR;
      Object.defineProperty(a, 'gizli', { get: () => !yakin() }); Object.defineProperty(b, 'gizli', { get: yakin });
    } });
})(window.KD);
