/* Yollar: 40 m'de bir lamba (sağlı sollu), aralarda küçük bir şey (yol taşı, sıra, kırık araba, sönük ocak, çit, sancak), kavşak yakınlarında kamplar.
   Sancaklar toprağın sahibine göre değişir: vampirin dişli bezi / kurdun çemberde gerili postu. Dalga geçerken eskisi çekilir, yenisi fırlar. */
(function (KD) {
  'use strict';
  const V = KD.Varlik, PI = Math.PI, M = KD.M, S = KD.Sancak = []; // sancak: { v, k (kopyalar), x, z, o (ölçek), h (gösterilen: 0 bez, 1 post), t }
  const YOL = { // dunya/arazi.py'deki yollar (ocağın sarmal yolu dışında)
    golKopru: [[30, -76], [22, -112], [4, -140], [0, -158]], kopruKale: [[0, -222], [12, -238], [31, -251]], golKoy: [[-104, 40], [-190, 16], [-262, 14], [-300, 4]], golKervan: [[112, -8], [190, 4], [262, -14], [296, -10]], kopruGul: [[0, -226], [-70, -240], [-140, -232], [-196, -250], [-220, -260]],
    kopruMezar: [[0, -226], [80, -248], [160, -262], [222, -250], [246, -250]], koyGul: [[-330, -30], [-352, -100], [-330, -172], [-282, -232]], koyDegirmen: [[-330, 30], [-342, 110], [-326, 190], [-286, 248]], kervanMezar: [[296, -14], [290, -80], [300, -150], [262, -200], [256, -236]], kervanMaden: [[296, -4], [296, 80], [306, 160], [300, 206]],
    golKaracam: [[-40, 100], [-46, 150], [-30, 200], [-18, 252]], karacamUlu: [[-6, 276], [12, 284], [34, 296], [34, 316], [12, 326], [2, 338], [0, 360]], degirmenKaracam: [[-244, 262], [-170, 244], [-100, 240], [-30, 262]], madenKaracam: [[222, 262], [160, 250], [112, 252], [52, 262], [0, 270]], degirmenUlu: [[-262, 282], [-214, 340], [-120, 380], [-26, 374]], madenUlu: [[270, 310], [230, 350], [168, 396], [122, 398]] };
  // bölgelerin kendi düzeni var: bu çemberlerin içine yol eşyası konmaz (x, z, r)
  const BOLGE = [[0, -390, 118], [0, 372, 46], [-250, -262, 64], [260, -250, 45], [-330, 0, 56], [0, 14, 98], [330, -10, 48], [-262, 262, 34], [270, 260, 54], [0, -190, 50], [-15, 268, 26]];
  const KAMP = [[-49, -253, 1.9, 1], [160, 273, 0.2, 0], [-173, 37, 0.4, 1], [319, 132, -1.6, 0], [-182, 341, 0.6, 0], [197, 24, 0.1, 1], [88, -267, 3.0, 0]]; // x, z, yön (kampın ağzı), 1 = kafes arabası var
  const cizgi = p => { const o = []; for (let i = 0; i < p.length - 1; i++) { const a = p[Math.max(i - 1, 0)], b = p[i], c = p[i + 1], e = p[Math.min(i + 2, p.length - 1)], n = Math.max(2, Math.floor(Math.hypot(c[0] - b[0], c[1] - b[1]) / 2)); for (let k = 0; k < n; k++) { const t = k / n, f = j => 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + e[j]) * t * t * t); o.push([f(0), f(1)]); } } o.push(p[p.length - 1]); return o; };
  // eşya kuru ve düzce yere konur; üstüne denk gelen ağacı orman dosyası sonradan kaldırır (KD.Orman.temizle)
  const uygun = (x, z, eg) => { const A = KD.Arazi.y; return KD.Su.kot(x, z) < A(x, z) - 0.4 && Math.max(Math.abs(A(x + 1.5, z) - A(x - 1.5, z)), Math.abs(A(x, z + 1.5) - A(x, z - 1.5))) < (eg || 1.3); };
  const sancak = (x, z, yon, o) => { const v = V.koy('flama', x, z, yon, o, 1, -0.1), k = V.koy('flama_kurt', x, z, yon, o, 1, -0.1); k.gizli = true; S.push({ v, k, x, z, o, h: 0, t: 1 }); };
  // sancak değişimi: sahibi değişen yerdekiler yaylanarak yenilenir (saniyede 6 yoklama, yalnız yakındakiler canlanır)
  const pay = [0, 0], yay = t => t >= 1 ? 1 : 1 + Math.sin(t * PI * 1.5) * 0.12 * (1 - t) - Math.pow(1 - t, 3); let b = 0;
  const degis = (a, dt) => { b += dt; const yokla = b > 0.16; if (yokla) b = 0; const g = KD.C.kam.position;
    for (let i = 0; i < S.length; i++) { const s = S[i]; if (yokla) { KD.Bolge.pay(s.x, s.z, pay); const h = pay[1] > 0.5 ? 1 : pay[0] > 0.5 ? 0 : s.h; if (h !== s.h) { s.h = h; s.t = Math.hypot(s.x - g.x, s.z - g.z) < 150 ? 0 : 0.99; } } if (s.t >= 1) continue; s.t = Math.min(1, s.t + dt / 0.55); const y = s.h ? s.k : s.v, e = s.h ? s.v : s.k, q = M.clamp(1 - s.t * 2.4, 0, 1); e.gizli = q <= 0; e.k = s.o * Math.max(0.01, q); y.gizli = s.t < 0.2; y.k = s.o * Math.max(0.01, yay(M.clamp((s.t - 0.2) / 0.8, 0, 1))); } };
  const kur = () => {
    KD.Ana.sistemler.push({ yer: 1, ciz: degis });
    const r = M.RNG(77), I = KD.Isiklar; let sira = 0, taraf = 1;
    for (const ad in YOL) {
      const p = cizgi(YOL[ad]), n = p.length; let s = 0; const L = [0]; for (let i = 1; i < n; i++) L.push(s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
      // yolun s metresindeki yer: { x, z, tx, tz (yol yönü) }
      const yer = m => { let i = 1; while (i < n - 1 && L[i] < m) i++; const a = p[i - 1], b = p[i], q = M.clamp((m - L[i - 1]) / (L[i] - L[i - 1]), 0, 1), d = L[i] - L[i - 1]; return { x: a[0] + (b[0] - a[0]) * q, z: a[1] + (b[1] - a[1]) * q, tx: (b[0] - a[0]) / d, tz: (b[1] - a[1]) / d }; };
      const disi = (x, z) => { for (const b of BOLGE) if (Math.hypot(x - b[0], z - b[1]) < b[2]) return false; for (const k of KAMP) if (Math.hypot(x - k[0], z - k[1]) < 11) return false; return true; };
      for (let m = 12; m < s - 6; m += 38 + r() * 5) { // lambalar: kolu yola uzanır
        for (const e of [0, 3, -3]) { const q = yer(m + e), nx = -q.tz * taraf, nz = q.tx * taraf, x = q.x + nx * 3.7, z = q.z + nz * 3.7; if (!disi(x, z) || !uygun(x, z)) continue; const yon = Math.atan2(nz, -nx), o = V.koy('lamba', x, z, yon, 0.98 + r() * 0.1, 0.92 + r() * 0.16, -0.05); I.push({ x: x + Math.cos(yon) * 0.6 * o.k, y: o.y + 2.4 * o.k, z: z - Math.sin(yon) * 0.6 * o.k, r: 9, alev: 0 }); break; } taraf = -taraf; }
      for (let m = 4; m < s - 4; m += 4.05) { // yol nehrin üstünden set gibi geçiyorsa iki yanına taş korkuluk
        const q = yer(m), k = v => KD.Su.kot(q.x - q.tz * v, q.z + q.tx * v), A = KD.Arazi.y, u = Math.max(k(8), k(-8)); if (u < -50 || A(q.x, q.z) < u + 1 || !disi(q.x, q.z)) continue; for (const y of [1, -1]) if (k(8 * y) > A(q.x - q.tz * 8 * y, q.z + q.tx * 8 * y)) V.koy('duvar_alcak', q.x - q.tz * 3.9 * y, q.z + q.tx * 3.9 * y, Math.atan2(-q.tz * y, q.tx * y), 1, 0.92 + r() * 0.16, -0.05); }
      for (let m = 30; m < s - 12; m += 62 + r() * 16) { // küçük şeyler
        const q = yer(m), t = taraf; taraf = -taraf; const nx = -q.tz * t, nz = q.tx * t, yb = Math.atan2(-nx, -nz); // yb: önü yola bakar
        const koy = (ad2, u, v, yon, o, dy) => { const x = q.x + q.tx * u + nx * v, z = q.z + q.tz * u + nz * v; if (!disi(x, z) || !uygun(x, z)) return null; return V.koy(ad2, x, z, yb + yon, o || 1, 0.92 + r() * 0.16, dy || -0.03); }, tur = sira % 7;
        if (tur === 0) koy('mil_tasi', 0, 3.7, r() * 0.4 - 0.2); else if (tur === 1) { if (koy('araba', 0, 5.4, 1.2 + r() * 0.5)) { koy('sandik', 2.6, 4.6, 0.5); koy('fici', -2.4, 6.2, r() * 6); koy('kup', 3.4, 5.6, r() * 6, 0.85); } }
        else if (tur === 2) { koy('sira', 0, 4.3, 0); koy('kup', 1.7, 4.5, r() * 6, 0.7); } else if (tur === 3) { for (let i = -3; i <= 3; i++) { const g = yer(m + i * 4.02); if (i === 1) continue; const x = g.x - g.tz * t * 4.7, z = g.z + g.tx * t * 4.7; if (disi(x, z) && uygun(x, z, 1.8)) V.koy('cit_ahsap', x, z, Math.atan2(g.tz * t, -g.tx * t), 1, 0.9 + r() * 0.2, 0); } }
        else if (tur === 4) { if (koy('ocak', 0, 5.4, r() * 6)) { koy('sira', -1.9, 5.8, 1.3); koy('fici', 1.6, 6.6, r() * 6); koy('sandik', 1.3, 4.0, 0.9, 0.8); } } else if (tur === 5) { for (const y of [1, -1]) { const x = q.x + nx * 4.1 * y, z = q.z + nz * 4.1 * y; if (disi(x, z) && uygun(x, z)) sancak(x, z, Math.atan2(q.tx, q.tz), 1); } }
        else { koy('sandik', 0, 4.2, 0.3); koy('sandik', 1.25, 4.5, -0.4, 0.8); koy('fici', -1.2, 4.6, 2); koy('kup', 0.6, 5.6, 1, 0.9); koy('sandik', 0.1, 4.25, 0.9, 0.72, 0.88); }
        sira++; } }
    // kamplar: ortada ateş, çevresinde çadırlar, ağzında iki sancak
    for (const [cx, cz, yon, kafes] of KAMP) {
      const c = Math.cos(yon), s = Math.sin(yon), koy = (ad, u, v, a, o, dy) => { const x = cx + u * c + v * s, z = cz + v * c - u * s; if (KD.Su.kot(x, z) > KD.Arazi.y(x, z) - 0.4) return null; return V.koy(ad, x, z, yon + a, o || 1, 0.92 + r() * 0.16, dy || -0.04); };
      const o = koy('ocak', 0, 0, r() * 6, 1.15); if (o) I.push({ x: o.x, y: o.y + 0.55, z: o.z, r: 11, alev: 1 }); koy('cadir', -5.2, -3.6, 0.95, 1, -0.12); koy('cadir', 1.6, -6.4, -0.25, 1.08, -0.12); if (!kafes) koy('cadir', 6.6, -1.8, -1.2, 0.92, -0.12); else koy('kafes', 6.2, -1.2, 0.9);
      koy('sira', 0.3, 2.1, PI, 0.95); koy('sira', -2.4, 0.9, 1.9, 0.9); koy('sandik', 4.0, -5.0, 0.4); koy('sandik', 4.9, -4.2, -0.2, 0.85); koy('sandik', 4.2, -4.9, 0.9, 0.7, 0.9); koy('fici', 3.1, -4.0, 1); koy('fici', -2.2, -5.4, 2); koy('kup', -3.0, -5.8, 1); koy('kup', 5.9, -3.6, 2, 0.8);
      for (const u of [-3.6, 3.8]) { const x = cx + u * c + 5.4 * s, z = cz + 5.4 * c - u * s; sancak(x, z, yon, 1.05); } for (const [u, v, a] of [[-8.6, -5.4, 1.15], [-7.0, -8.4, 0.5], [-3.2, -10.0, 0.1], [5.4, -9.4, -0.35]]) koy('cit_ahsap', u, v, a, 1, 0); }
  };
  KD.Yer.push({ ad: 'yollar', modeller: [['lamba', { adet: 60, uzak: 170 }], ['cit_ahsap', { adet: 60, uzak: 110 }], ['sandik', { adet: 40, uzak: 85 }], ['fici', { adet: 30, uzak: 85 }], ['kup', { adet: 30, uzak: 75, golge: false }], ['sira', { adet: 24, uzak: 85 }], ['mil_tasi', { adet: 12, uzak: 120 }], ['araba', { adet: 6, uzak: 120 }], ['ocak', { adet: 10, uzak: 80, golge: false }], ['flama', { adet: 24, uzak: 180 }], ['flama_kurt', { adet: 24, uzak: 180 }], ['cadir', { adet: 14, uzak: 260 }], ['kafes', { adet: 4, uzak: 130 }], ['duvar_alcak', { adet: 26, uzak: 200 }]], koy: () => { Promise.resolve().then(kur); } });
})(window.KD);
