/* Karaçam: dev çamların arasındaki açıklık. Göle inen yolun üstüne devrilmiş, iki gövdeye yaslanmış çam (ay tam üstünde durur, rampa gibi çıkılır),
   9 m'de üç ağaç platformu ve halat köprüler (yalnız kahraman için), iki kaya duvarı, avcı kampları, eski fenerli çam. Ormanın kendisi 45-yer-orman.js'te. */
(function (KD) {
  'use strict';
  const V = KD.Varlik, PI = Math.PI, AY = Math.atan2(.30, .905), b = KD.Bolge.id.karacam, TAS = [-15, 268], ASI = [TAS[0] - Math.sin(AY) * 33.8, TAS[1] - Math.cos(AY) * 33.8];
  const PL = [[-50, 226, 2.3], [-8, 211, -.3], [28, 228, 3.9]]; // platformlar: x, z, merdivenin yönü
  const Y = b.yer = Object.assign(b.yer || {}, { tas: TAS, nobet: [[-54, 240], [18, 238], [-14, 220]], dogus: [[11, 249], [-38, 281], [-14, 240]], kare: [-12.4, 276], ani: [-66, 216], tepe: [] });
  // yatık gövdenin yerelinden dünyaya (x sağ, taştan bakınca)
  const yatik = (x, z) => [ASI[0] + x * Math.cos(AY) + z * Math.sin(AY), ASI[1] + z * Math.cos(AY) - x * Math.sin(AY)];
  KD.Yer.push({ ad: 'karacam', modeller: [['asili_cam', { adet: 1, uzak: 420, lod: 62 }], ['tunek', { adet: 3, uzak: 120, lod: 999 }], ['halat_kopru', { adet: 2, uzak: 110, lod: 999 }], ['fenerler', { adet: 1, uzak: 130, lod: 999, golge: false }], ['dev_cam', { adet: 330, uzak: 25, lod: 400 }], ['kayalik2', { adet: 40, uzak: 420, lod: 46 }], ['kaya1', { adet: 60, uzak: 120, lod: 999 }], ['kaya3', { adet: 60, uzak: 110, lod: 999 }], ['kutuk', { adet: 24, uzak: 55, lod: 999 }], ['devrik', { adet: 12, uzak: 80, lod: 999 }], ['egrelti', { adet: 150, uzak: 32, golge: false }], ['cadir', { adet: 9, uzak: 260 }], ['ocak', { adet: 10, uzak: 80, golge: false }], ['sira', { adet: 24, uzak: 85 }], ['sandik', { adet: 40, uzak: 85 }], ['fici', { adet: 30, uzak: 85 }]],
    koy() {
      const A = KD.Arazi.y, r = KD.M.RNG(1168), I = KD.Isiklar, isik = (o, p, ek) => { const k = o.k; I.push(Object.assign({ x: o.x + (p[0] * o.c + p[2] * o.s) * k, y: o.y + p[1] * k, z: o.z + (p[2] * o.c - p[0] * o.s) * k, r: 9, alev: 0 }, ek)); };
      Y.asiliO = V.koy('asili_cam', ASI[0], ASI[1], AY, 1, 1, -.1); const ust = (x, z) => [+x.toFixed(1), +KD.Carp.zemin(x, z, 1e4, 0).toFixed(1), +z.toFixed(1)]; Y.tunek = ust(...yatik(10, 0)); Y.tepe.push(Y.tunek); { const u = yatik(-12.4, 1.9); V.koy('kaya3', u[0], u[1], 1.2, 1.15, 1, -.1); } // yatık gövdeye çıkarken basılan taş
      // platformlar aynı kotta: köprüler düz dursun. Ortalarından yaşayan dev çam geçer
      const kot = PL.reduce((s, p) => s + A(p[0], p[1]), 0) / 3 + 9.15; Y.platformO = PL.map(p => { const o = V.koy('tunek', p[0], p[1], p[2], 1, 1, kot - 9 - A(p[0], p[1])); V.koy('dev_cam', p[0], p[1], p[2] * 1.7, 1.02, 1, -.12); for (const f of V.yap.tunek && V.yap.tunek.ek.fener || []) isik(o, f, { r: 11 }); Y.tepe.push([p[0], kot, p[1]]); return o; });
      Y.kopruO = [[0, 1], [1, 2]].map(([i, j]) => { const p = PL[i], q = PL[j], dx = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(dx, dz) - 7.3, x = (p[0] + q[0]) / 2, z = (p[1] + q[1]) / 2; return V.koy('halat_kopru', x, z, Math.atan2(-dz, dx), L / 36, 1, kot - A(x, z)); });
      // karşılıklı iki kaya (duvar tekmesi): düz yüzleri birbirine bakar, arası 6-7 m
      for (const [x, z, y, k] of [[-6.4, 239.4, 2.10, .80], [4.2, 232.8, 2.10 + PI, .86]]) { V.koy('kayalik2', x, z, y, k, 1, -.5); Y.tepe.push(ust(x, z)); }
      for (const [x, z, k, ad] of [[-11.8, 233.6, .9, 'kaya1'], [9.6, 238.2, .8, 'kaya1'], [-1.2, 229.8, 1.1, 'kaya3'], [-33, 262, 1.1, 'kaya3'], [2.6, 281.5, 1.0, 'kaya1'], [-31.5, 246.5, .8, 'kaya1']]) V.koy(ad, x, z, r() * 6, k, 1, -.12);
      // hatıranın yeri: fenerleri sönmeyen çam
      V.koy('dev_cam', Y.ani[0], Y.ani[1], 1.1, 1.14, 1, -.12); Y.fenerO = V.koy('fenerler', Y.ani[0], Y.ani[1], 0, 1.05); for (const f of V.yap.fenerler && V.yap.fenerler.ek.isik || []) isik(Y.fenerO, f, { r: 7, g: .8 });
      // iki avcı kampı
      for (const [x, z, y] of [[-29.5, 291, 2.6], [-46, 194, 1.5]]) { const c = Math.cos(y), s = Math.sin(y), k = (ad, u, v, a, o, dy) => V.koy(ad, x + u * c + v * s, z + v * c - u * s, y + a, o || 1, .92 + r() * .16, dy || -.04), o = k('ocak', 0, 0, 0, 1.1); I.push({ x: o.x, y: A(x, z) + .55, z: o.z, r: 10, alev: 1 }); k('cadir', -.6, -4.6, 0, .95, -.12); k('sira', 0, 2.2, PI, .9); k('kutuk', 2.3, .6, 1, .62); k('sandik', 2.9, -3.6, .4, .9); k('fici', 3.7, -2.7, 1, .9); }
      // açıklığın kıyısı: devrik gövde, kütükler, eğreltiler
      V.koy('devrik', -35.5, 271, 1.32, .95, 1, -.12); for (const [x, z] of [[-31.5, 279.5], [4.5, 262.5], [-6.5, 286.5]]) V.koy('kutuk', x, z, r() * 6, .8 + r() * .4, 1, -.05);
      for (let i = 0; i < 44; i++) { const a = r() * 6.283, d = 17 + r() * 9, x = TAS[0] + Math.sin(a) * d, z = TAS[1] + Math.cos(a) * d; if (z > 296 || (KD.Orman && KD.Orman.yolaUz && KD.Orman.yolaUz(x, z) < 2.6)) continue; V.koy('egrelti', x, z, r() * 6, .75 + r() * .6, .9 + r() * .2); }
    } });
})(window.KD);
