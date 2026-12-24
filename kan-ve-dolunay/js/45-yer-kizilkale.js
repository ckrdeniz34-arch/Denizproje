/* Kızılkale: kayalığın tepesindeki kale, yukarı köprüsü, avlusu, taht terası ve Ay Penceresi. Modeller: atolye/kuzey (Blender).
   Yakında ayrıntılı kale + köprü, uzakta tek parça siluet çizilir. Siluet, parlayan pusun önünde koyu dursun diye eksi tonla boyanır (aşağıda). */
(function (KD) {
  'use strict';
  // kapı kemerindeki yedi çentik (x, y, z): alınan her taş birini yakar
  const KENT = [[-5.15, 58.29, -334.5], [-4.26, 60.36, -334.5], [-2.11, 62.43, -334.5], [0, 63.22, -334.5], [2.11, 62.43, -334.5], [4.26, 60.36, -334.5], [5.15, 58.29, -334.5]];
  const X = 0, Z = -400, Y = 56, SINIR = 170, YARI = 75; // SINIR: kalenin kıyısından bu uzaklıkta siluete geçilir
  KD.Yer.push({ ad: 'kizilkale', modeller: [['kizilkale', { adet: 1, uzak: 1e9, lod: 80 }], ['kizilkale_uzak', { adet: 1, uzak: 1e9, golge: false }], ['kale_koprusu', { adet: 1, uzak: 1e9, lod: 60 }], ['kopru_kalas', { adet: 2, uzak: 150 }], ['sutun', { adet: 8, uzak: 170, lod: 45 }]],
    koy() {
      const V = KD.Varlik, g = KD.C.kam.position, kot = (ad, x, y, z, yon, ton) => V.koy(ad, x, z, yon || 0, 1, ton || 1, y - KD.Arazi.y(x, z));
      const uz = () => Math.hypot(g.x - X, g.y - Y - 20, g.z - Z) - YARI, yakin = () => uz() < SINIR;
      const a = kot('kizilkale', X, Y, Z), b = kot('kizilkale_uzak', X, Y, Z), c = kot('kale_koprusu', 31, 29, -251);
      const tn = () => KD.M.clamp(1.3 - uz() * 0.0056, 0.35, 1), tu = () => { // sis payı (21-golge sisPay ile aynı) kadar eksi ton: her uzaklıkta eşit koyuluk
        const S = KD.U.uSis.value, y = 82, L = Math.hypot(g.x - X, g.y - y, g.z - Z), t = (y - g.y) / S.w, f = 1 - Math.exp(-L * (S.x + S.y * Math.exp(-Math.max(g.y - S.z, -8) / S.w) * (Math.abs(t) < 0.002 ? 1 : (1 - Math.exp(-t)) / t))); return 0.3 - 4.6 * f / (1 - f) * KD.M.smooth(SINIR, SINIR + 110, uz()); };
      for (const o of [a, c]) Object.defineProperties(o, { gizli: { get: () => !yakin() }, ton: { get: tn } }); Object.defineProperties(b, { gizli: { get: yakin }, ton: { get: tu } });
      const kalas = [kot('kopru_kalas', 23.36, 35.6, -272.5, 1.9121), kot('kopru_kalas', 13.18, 44.4, -301.17, 1.9121)];
      const sutun = [[-12, -427], [12, -427], [-12, -403], [12, -403]].map(p => kot('sutun', p[0], Y + 1.45, p[1], 0.32, 0.55));
      const L = (x, y, z, r, o) => { const l = Object.assign({ x, y, z, r: r || 9, alev: 1 }, o); KD.Isiklar.push(l); return l; };
      for (const p of [[29.04, 37.65, -266.45], [22.78, 37.65, -264.22], [23.95, 42.05, -280.78], [17.69, 42.05, -278.56], [18.86, 46.45, -295.11], [12.6, 46.45, -292.89], [13.76, 50.85, -309.45], [7.51, 50.85, -307.22], [32.91, 36, -258.47], [24.81, 36, -255.59], [5.09, 28.54, -245.67], [7.53, 28.54, -238.79]]) L(...p, 10);
      const sira = [[-5.6, -360.2], [-4.7, -354.6], [-11.3, -355.6], [-10.2, -350.4], [-17.9, -350.6]].map(p => L(p[0], Y + 4, p[1], 10)); // başlangıçtan korkuluktaki gediğe giden lamba sırası
      for (const p of [[4.8, -358], [4.8, -368], [-4.8, -370], [4.8, -379], [-4.8, -381], [18.5, -371], [18.5, -391.5], [-20.5, -399]]) L(p[0], Y + 4, p[1], 10);
      L(0, Y + 3.4, -336, 12, { alev: 0 }); L(-7.8, Y + 4.4, -436.6, 13, { alev: 0 });
      // savaş ve öykü kodu için yerler (hepsi dünya kotuyla)
      Object.assign(KD.Bolge.id.kizilkale.yer = KD.Bolge.id.kizilkale.yer || {}, {
        tas: [0, -415], kare: [5.2, -398.1], basla: [0, -361], gedik: [-14.8, -347], lambaSira: sira, kalas, sutun,
        kapi: { x0: -4.5, x1: 4.5, z: -336, y0: 51, y1: 62.4 }, centik: KENT, kopru: { alt: [31, 29, -251], ust: [5.5, 51, -322.7], en: 7.2 },
        avlu: [0, -379], arena: [0, -415, 20.5], pencere: { x: -8, y: 73.7, z: -438, r: 5.5 }, taht: [-7.1, 59.7, -435.4],
        tepe: [[0, 57.7, -415], [-24, 82, -355], [0, 65.6, -336], [31, 103, -381]] });
    } });
})(window.KD);
