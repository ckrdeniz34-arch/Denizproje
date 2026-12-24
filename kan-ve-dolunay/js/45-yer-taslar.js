/* Güç taşları: dokuz bölgenin taşı, üstündeki üç mühür plakası, nöbet ateşleri ve ışıkları.
   Yerleri bölge dosyaları verir: KD.Bolge.id.<bölge>.yer = { tas, nobet, kare }. Vermeyen bölge için aşağıdaki yedekler kullanılır.
   Savaş kodu için: b.yer.tasO taş, b.yer.muhurO[3] plakalar (i. plaka i. nöbete bakar), b.yer.nobetO[3] kaseler, b.yer.tasI ve b.yer.nobetI[3] ışıklar, b.tx b.tz dalganın çıktığı yer. */
(function (KD) {
  'use strict';
  const V = KD.Varlik, PI = Math.PI, BOY = 1.2, YEDEK = { // taş, üç nöbet, ay karesinin kamerası
    gulbahcesi: [[-250, -260], [[-236, -229], [-281, -270], [-222, -279]], [-246, -248]], mezarlik: [[260, -250], [[232, -238], [283, -274], [286, -232]], [263, -240]], sislikoy: [[-330, 0], [[-300, 6], [-334, -31], [-346, 28]], [-327, 10]],
    gumusgol: [[0, 16], [[-20, 38], [21, -6], [-22, -4]], [18, 70]], kervansaray: [[330, -10], [[299, -10], [350, 14], [334, -40]], [333, 0]], degirmentepe: [[-262, 262], [[-232, 254], [-280, 288], [-283, 240]], [-255, 283]],
    maden: [[270, 260], [[240, 262], [276, 230], [299, 270]], [283, 298]], taskopru: [[0, -190], [[0, -162], [0, -218], [-9, -200]], [4, -177]], karacam: [[-15, 268], [[-44, 252], [12, 250], [-14, 238]], [-15, 268]] };
  // üstünde durulacak kot: köprü, kule, ağaç platformu varsa onun üstü. n[2]: yerden yükseklik verilmişse ondan yukarısına (dam, kemer) çıkılmaz
  const kot = n => KD.Carp.zemin(n[0], n[1], n[2] === undefined ? 1e4 : KD.Arazi.y(n[0], n[1]) + n[2] + 1, 0), koy = (ad, n, yon, k) => { const y = kot(n); return V.koy(ad, n[0], n[1], yon, k || 1, 1, y - KD.Arazi.y(n[0], n[1])); }; // BOY: taşın ölçeği (1 = 2,9 m)
  const kur = () => { for (const b of KD.Bolge.liste) {
      const e = YEDEK[b.id]; if (!e) continue; const Y = b.yer = b.yer || {}; Y.tas = Y.tas || e[0]; Y.nobet = Y.nobet && Y.nobet.length ? Y.nobet : e[1]; Y.kare = Y.kare || e[2]; const t = Y.tas; b.tx = t[0]; b.tz = t[1]; Y.y = kot(t);
      // yarık, bölgenin ay karesindeki kameraya bakar
      Y.nobetO = Y.nobet.map(n => koy('ates_kasesi', n, (n[0] * 7.3 + n[1]) % 6.28)); Y.nobetI = Y.nobetO.map(o => { const l = { x: o.x, y: o.y + 1.25, z: o.z, r: 10, alev: 1 }; KD.Isiklar.push(l); return l; });
      const dx = Y.kare[0] - t[0], dz = Y.kare[1] - t[1]; Y.tasO = koy('tas', t, Math.hypot(dx, dz) < 1 ? -0.32 : Math.atan2(dx, dz), BOY); Y.tasI = { x: t[0], y: Y.y + 1.9 * BOY, z: t[1], r: 13, alev: 0, g: 1.1 }; KD.Isiklar.push(Y.tasI);
      // plakalar 120° arayla; halka, nöbetlere en yakın düşecek biçimde döndürülür ve her plaka kendi nöbetine bakar
      const a = Y.nobet.map(n => Math.atan2(n[0] - t[0], n[1] - t[1])), s = [0, 1, 2].sort((i, j) => a[i] - a[j]); let sx = 0, sz = 0; s.forEach((i, k) => { const f = a[i] - k * 2 * PI / 3; sx += Math.sin(f); sz += Math.cos(f); }); const f0 = Math.atan2(sx, sz); Y.muhurO = [];
      s.forEach((i, k) => { Y.muhurO[i] = V.koy('muhur', t[0], t[1], f0 + k * 2 * PI / 3, BOY, 1, Y.y - KD.Arazi.y(t[0], t[1])); }); } };
  // bölge dosyalarının sırası önemli olmasın: bütün koy() çağrıları bitince çalışır (çarpışma şekilleri de o zaman tamamdır)
  KD.Yer.push({ ad: 'taslar', modeller: [['tas', { adet: 4, uzak: 420, lod: 45 }], ['muhur', { adet: 12, uzak: 260 }], ['ates_kasesi', { adet: 12, uzak: 200 }]], koy: () => { Promise.resolve().then(kur); } });
})(window.KD);
