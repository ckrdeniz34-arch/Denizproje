/* Kervansaray: dört yanı surlu han. Batıda taçkapı, içeride on sekiz gözlü revak, kuzey surunda fener kulesi, güneydoğuda yıkık köşe, ateşin başında kimse yok.
   Taş uyanınca kapı iner (yer.kapi.in(true)), dalganın çıkacağı kemer önceden parlar (yer.kemer[i].yak(true)). */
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
    // sokak lambası: kolu (hx, hz) noktasına uzanır
    A.lamba = (x, z, hx, hz, k) => { const y = Math.atan2(z - hz, hx - x), o = KD.Varlik.koy('lamba', x, z, y, k || 1, 1, -0.05); KD.Isiklar.push({ x: x + Math.cos(y) * 0.6 * (k || 1), y: o.y + 2.4 * (k || 1), z: z - Math.sin(y) * 0.6 * (k || 1), r: 9, alev: 0 }); return o; };
    // yol eşyalarının (45-yer-yollar.js ile ortak) seçenekleri
    A.ESYA = [['lamba', { adet: 60, uzak: 170 }], ['fici', { adet: 30, uzak: 85 }], ['sandik', { adet: 40, uzak: 85 }], ['kup', { adet: 30, uzak: 75, golge: false }], ['sira', { adet: 24, uzak: 85 }], ['cit_ahsap', { adet: 60, uzak: 110 }]];
    return A;
  })();
  const S = [330, -10];
  KD.Yer.push({ ad: 'kervansaray', modeller: [['kervansaray', { adet: 1, lod: 45, uzak: 700 }], ['kervan_kapi', { adet: 1, lod: 40, uzak: 140 }], ['kemer_isik', { adet: 4, uzak: 200, golge: false }], ['vagon', { adet: 4, lod: 30, uzak: 170 }]],
    koy() {
      const V = KD.Varlik, yer = KD.Bolge.id.kervansaray.yer = {}; YA.sicak(['kervansaray']);
      const h = V.koy('kervansaray', S[0], S[1], 0, 1, 1, 0.05), ek = V.yap.kervansaray.ek; for (const p of ek.isik) { const w = YA.dunya(h, p); KD.Isiklar.push({ x: w[0], y: w[1], z: w[2], r: 9 + (p[3] > 1 ? 3 : 0), alev: 0, renk: 'amber', g: p[3] * 0.7 }); }
      const a = YA.dunya(h, ek.ates); KD.Isiklar.push({ x: a[0], y: a[1], z: a[2], r: 11, alev: 1, g: 1.2 });
      for (const v of [[302.5, 11, 0.5], [290.5, 6, 2.2], [283, -27, -0.4], [351, -19.5, 1.9]]) V.koy('vagon', v[0], v[1], v[2], 1, 1, 0);
      // inen kapı: yukarıda durur, in(true) 0.45 saniyede düşer. Kapalıyken yolu keser
      const k = V.koy('kervan_kapi', 297.75, -10, -Math.PI / 2, 1, 1, 0.1), y0 = k.y, kapi = { o: k, kapali: false, v: 0, h: 5.6 }; k.y = y0 + 5.6; const sek = k.carp || []; for (const o of sek) o.yok = true;
      kapi.in = b => { if (b === kapi.kapali) return; kapi.kapali = b; kapi.v = 0; for (const o of sek) o.yok = !b; }; if (KD.Ana && KD.Ana.sistemler) KD.Ana.sistemler.push({ adim(dt, w) { if (kapi.kapali && kapi.h > 0) { kapi.v += 38 * w; kapi.h = Math.max(0, kapi.h - kapi.v * w); if (!kapi.h) KD.yay('kapiIndi', { x: 297.75, y: y0, z: -10 }); k.y = y0 + kapi.h; } else if (!kapi.kapali && kapi.h < 5.6) { kapi.h = Math.min(5.6, kapi.h + 1.6 * w); k.y = y0 + kapi.h; } } });
      const kemer = ek.kemer.map(q => { const w = YA.dunya(h, q), o = KD.Yapi.koy('kemer_isik', w[0], h.y + 0.3, w[2], q[3], 1, 1); o.gizli = true; const sx = Math.sin(q[3]), cz = Math.cos(q[3]); return { x: w[0], z: w[2], yon: q[3], o, cik: [w[0] + sx * 3.2, w[2] + cz * 3.2], yak(b) { o.gizli = !b; } }; });
      Object.assign(yer, { tas: S, nobet: [[288, -10], [352.5, 1.5], [326, -44]], dogus: kemer.map(q => q.cik), tepe: [[321, h.y + 18.4, -36]], kare: [333, 0], ani: [346, 6], ates: a, kapi, kemer });
    } });
})(window.KD);
