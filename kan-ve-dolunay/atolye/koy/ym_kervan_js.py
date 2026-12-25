"""45-yer-kervansaray.js dosyasını üretir (ortak araç bloğu köy dosyasından)"""
from ym_koy_js import ARAC
js = r'''/* Kervansaray: dört yanı surlu han. Batıda taçkapı, içeride on sekiz gözlü revak, kuzey surunda fener kulesi, güneydoğuda yıkık köşe, ateşin başında kimse yok.
   Taş uyanınca kapı iner (yer.kapi.in(true)), dalganın çıkacağı kemer önceden parlar (yer.kemer[i].yak(true)). */
(function (KD) {
  'use strict';
''' + ARAC + r'''  // Savaşın noktaları: yol üstü, kapı önü, kapının hemen içi; hepsi taşla aynı eksende. Yol bulma yok: hedefe düz koşan kahraman surun önünde nereye düşerse düşsün eksene, yani kapıya doğru kayar
  // (eksen dışında, içeride bir nöbet varken surun dışında çakılı kalıyordu). İkinci nöbetten içeridekiler dışarı çıkıp ölürse sıradaki hedef taştır, o da eksende. Yıkık köşe ve iki arka kapı öbür girişlerdir. Dalgalar dört kemerden çıkar. Bölge dosyası kazanır (KARAR 4.6)
  const YER = { nobet: [[264, -14], [290, -10], [314, -12.4]], dogus: [[316.5, -26.8], [338.1, -26.8], [352.8, -19.7], [321.9, 6.8]], ani: [346, 6, 0] }; if (KD.VERI && KD.VERI.bolge) Object.assign(KD.VERI.bolge[7], YER);
  const S = [330, -10];
  KD.Yer.push({ ad: 'kervansaray', modeller: [['kervansaray', { adet: 1, lod: 45, uzak: 700 }], ['kervan_kapi', { adet: 1, lod: 40, uzak: 140 }], ['kemer_isik', { adet: 4, uzak: 200, golge: false }], ['vagon', { adet: 4, lod: 30, uzak: 170 }]].concat(YA.ESYA),
    koy() {
      const V = KD.Varlik, yer = KD.Bolge.id.kervansaray.yer = KD.Bolge.id.kervansaray.yer || {}; YA.sicak(['kervansaray']);
      YA.zemin([['k', 0, 330, -10, 29.4, 23.4], ['k', 3, 330, -10, 29.4, 23.4], ['d', 1, 330, -10, 15.5, 18], ['d', 2, 346, 6, 7.5, 11.5], ['s', 0, 303, -10, 290, -10.4, 3.4], ['s', 0, 290, -10.4, 279, -14, 3.2], ['s', 0, 279, -14, 258, -14, 3], ['s', 0, 352, 6, 369, 21, 2.6], ['s', 0, 332.7, -34, 332.7, -44, 1.9], ['s', 0, 327.3, 14, 327.3, 24, 1.9], ['d', 0, 290, -10, 4, 7], ['d', 0, 264, -14, 3.6, 6.5]]);
      const h = V.koy('kervansaray', S[0], S[1], 0, 1, 1, 0.05), ek = V.yap.kervansaray.ek; for (const p of ek.isik) { const w = YA.dunya(h, p); KD.Isiklar.push({ x: w[0], y: w[1], z: w[2], r: 9 + (p[3] > 1 ? 3 : 0), alev: 0, renk: 'amber', g: p[3] * 0.7 }); }
      const a = YA.dunya(h, ek.ates); KD.Isiklar.push({ x: a[0], y: a[1], z: a[2], r: 11, alev: 1, g: 1.2 });
      for (const v of [[307.4, 4.4, 0.75], [288.5, 6.5, 2.2], [269.5, -23, -0.4], [311.2, -23.6, 2.75]]) V.koy('vagon', v[0], v[1], v[2], 1, 1, 0);
      YA.kedi(h, [13.9, 0.42, 14.9], [346, 6]); for (const e of [['fici', 311.0, -26.2, 0], ['kup', 309.6, -25.6, 0], ['sandik', 336.8, 6.2, 0.3], ['fici', 351.9, -4.4, 1]]) V.koy(e[0], e[1], e[2], e[3], e[4] || 1, 1, (e[5] || 0) - 0.03);
      // inen kapı: yukarıda durur, in(true) 0.45 saniyede düşer. Kapalıyken yolu keser
      const k = V.koy('kervan_kapi', 297.75, -10, -Math.PI / 2, 1, 1, 0.1), y0 = k.y, kapi = { o: k, kapali: false, v: 0, h: 5.6 }; k.y = y0 + 5.6; const sek = k.carp || []; for (const o of sek) o.yok = true;
      kapi.in = b => { if (b === kapi.kapali) return; kapi.kapali = b; kapi.v = 0; for (const o of sek) o.yok = !b; }; if (KD.Ana && KD.Ana.sistemler) KD.Ana.sistemler.push({ adim(dt, w) { if (kapi.kapali && kapi.h > 0) { kapi.v += 38 * w; kapi.h = Math.max(0, kapi.h - kapi.v * w); if (!kapi.h) { KD.yay('kapiIndi', { x: 297.75, y: y0, z: -10 }); if (KD.O && KD.Kam && Math.hypot(KD.O.x - 297.75, KD.O.z + 10) < 70) KD.Kam.vur(9); } k.y = y0 + kapi.h; } else if (!kapi.kapali && kapi.h < 5.6) { kapi.h = Math.min(5.6, kapi.h + 1.6 * w); k.y = y0 + kapi.h; } } });
      const kemer = ek.kemer.map(q => { const w = YA.dunya(h, q), o = KD.Yapi.koy('kemer_isik', w[0], h.y + 0.3, w[2], q[3], 1, 1); o.gizli = true; const sx = Math.sin(q[3]), cz = Math.cos(q[3]); return { x: w[0], z: w[2], yon: q[3], o, cik: [w[0] + sx * 3.2, w[2] + cz * 3.2], yak(b) { o.gizli = !b; } }; });
      // kapan (SAVAS 7): taş uyanınca kapı iner; yoldaşlar gelince onu kaldırırlar. Dalga çıkarken önünde düşman doğan kemerler parlar
      const B7 = KD.Bolge.id.kervansaray; KD.on('tasBasla', d => { if (d.b === B7) kapi.in(true); }); KD.on('yoldasGeldi', () => kapi.in(false)); KD.on('dustu', () => kapi.in(false)); KD.on('bolgeAlindi', d => { if (d.b === B7) kapi.in(false); });
      KD.on('dalga', d => { if (d.b !== B7 || !KD.B) return; for (const q of kemer) { let n = 0; for (const u of KD.B.liste) if (!u.olu && Math.hypot(u.x - q.cik[0], u.z - q.cik[1]) < 5) n++; if (n) { q.yak(true); q.sn = 2.2; } } });
      if (KD.Ana && KD.Ana.sistemler) KD.Ana.sistemler.push({ adim(dt) { for (let i = 0; i < 4; i++) { const q = kemer[i]; if (q.sn > 0 && (q.sn -= dt) <= 0) q.yak(false); } } });
      Object.assign(yer, YER, { tas: S, firlat: [313.5, -1], tepe: [[321, h.y + 18.4, -36]], kare: [333, 0], ates: a, kapi, kemer });
    } });
})(window.KD);
'''
open('/home/user/Denizproje/kan-ve-dolunay/js/45-yer-kervansaray.js', 'w').write(js); print(len(js), 'bayt')
