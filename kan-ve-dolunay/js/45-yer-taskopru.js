/* Taşköprü: iki yakayı bağlayan büyük taş köprü. Modeller: atolye/kuzey (Blender). */
(function (KD) {
  'use strict';
  const Y = 25;
  KD.Yer.push({ ad: 'taskopru', modeller: [['taskopru', { adet: 1, uzak: 520, lod: 62 }]],
    koy() {
      const V = KD.Varlik, L = (x, y, z, r, o) => KD.Isiklar.push(Object.assign({ x, y: Y + y, z, r: r || 9, alev: 1 }, o));
      V.koy('taskopru', 0, -190, 0, 1, 1, Y - KD.Arazi.y(0, -190));
      for (const x of [-12.5, 5.7]) L(x, 12.5, -203.3, 16); for (const x of [-4.34, 4.34]) for (const z of [-159, -221]) L(x, 4.3, z, 10);
      L(0, -8.3, -190, 15, { alev: 0 }); for (const p of [[-7.7, 7.86], [-3.4, 6.85], [0.9, 7.86]]) L(p[0], p[1], -203.3, 9, { alev: 0 });
      Object.assign(KD.Bolge.id.taskopru.yer = KD.Bolge.id.taskopru.yer || {}, { tas: [0, -190], nobet: [[0, -146], [0, -234], [-46, -236]], dogus: [[0, -158], [0, -222]], kare: [4.1, -177.6],
        gedik: [[13.7, -181.9], [13.7, -189.8], [13.7, -197.9], [-13.7, -196.9], [-13.7, -189.5], [-13.7, -181.7], [-9.2, -176.3], [9.2, -176.3], [-8.5, -203.7], [10.3, -203.7], [-4.3, -168.8], [-4.3, -211.2], [4.3, -166.2], [4.3, -213.8]], // korkuluk gedikleri (2,4 m)
        tepe: [[-12.5, Y + 13.9, -203.3], [5.7, Y + 13.9, -203.3]] });
    } });
})(window.KD);
