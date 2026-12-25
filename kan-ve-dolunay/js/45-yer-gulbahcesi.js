/* Gül Bahçesi: tepesi ikiye yarılmış saray yüzü, kuru havuzlu gül meydanı, yedi gül kemeri, çit sıraları. Modeller: atolye/kuzey (Blender); çit ve gül çalısı ormandan. */
(function (KD) {
  'use strict';
  const TAS = [-250, -260], NOBET = [[-236, -214], [-296, -272], [-206, -284]], DOGUS = [[-243, -291], [-222, -244], [-275, -268]];
  // yürüyüş yolları: her nöbet ve doğuş noktasından taşa düz çizgi; üstüne hiçbir şey konmaz. d(x, z): en yakın yola uzaklık
  const yolUz = (x, z) => { let m = 1e9; for (const [a, b] of NOBET.concat(DOGUS)) { const dx = TAS[0] - a, dz = TAS[1] - b, t = KD.M.clamp(((x - a) * dx + (z - b) * dz) / (dx * dx + dz * dz), 0, 1); m = Math.min(m, Math.hypot(x - a - dx * t, z - b - dz * t)); } return m; };
  KD.Yer.push({ ad: 'gulbahcesi', modeller: [['saray', { adet: 1, uzak: 480, lod: 60 }], ['gul_meydan', { adet: 1, uzak: 260, lod: 45, golge: false }], ['gul_kemeri', { adet: 7, uzak: 200, lod: 24 }], ['gul_vazosu', { adet: 10, uzak: 150, lod: 22 }], ['cit', { adet: 60, uzak: 230, lod: 38 }], ['gul_cali', { adet: 170, uzak: 110, lod: 20 }]],
    koy() {
      const V = KD.Varlik, r = KD.M.RNG(303), L = (x, y, z, R, o) => KD.Isiklar.push(Object.assign({ x, y: KD.Arazi.y(x, z) + y, z, r: R || 9, alev: 1 }, o));
      for (const q of V.yap.cit.carp) q.ince = 1; V.koy('saray', -265, -306, 0.3165); V.koy('gul_meydan', TAS[0], TAS[1], 0.3201);
      // yedi kemer, taşın güneydoğusundaki nöbetten havuza düz çizgi
      const kx = NOBET[0][0] - TAS[0], kz = NOBET[0][1] - TAS[1], kb = Math.hypot(kx, kz), ux = kx / kb, uz = kz / kb, ky = Math.atan2(ux, uz); for (let i = 0; i < 7; i++) { const t = 16.6 + i * 3.9; V.koy('gul_kemeri', TAS[0] + ux * t, TAS[1] + uz * t, ky); }
      // çit sıraları: üç nöbet yolunun iki yanında, yollara değmeden
      const sira = (x0, z0, x1, z1) => { const b = Math.hypot(x1 - x0, z1 - z0), n = Math.round(b / 4), dx = (x1 - x0) / b, dz = (z1 - z0) / b, yon = Math.atan2(-dz, dx); for (let i = 0; i < n; i++) { const s = (i + 0.5) * b / n, x = x0 + dx * s, z = z0 + dz * s; let m = 1e9; for (const q of [-2.2, 0, 2.2]) m = Math.min(m, yolUz(x + dx * q, z + dz * q)); if (m < 2.7 || Math.hypot(x - TAS[0], z - TAS[1]) < 16.5) continue; V.koy('cit', x, z, yon + (r() < 0.5 ? Math.PI : 0), b / n / 4, 0.92 + r() * 0.16, -0.1); } };
      for (const [n, bas, son, ara] of [[NOBET[0], 17, 44, 4.4], [NOBET[1], 18, 40, 4.6], [NOBET[2], 18, 44, 4.6]]) { const dx = n[0] - TAS[0], dz = n[1] - TAS[1], b = Math.hypot(dx, dz), a = dx / b, c = dz / b; for (const s of [-1, 1]) sira(TAS[0] + a * bas - c * ara * s, TAS[1] + c * bas + a * ara * s, TAS[0] + a * son - c * ara * s, TAS[1] + c * son + a * ara * s); }
      // vazolar: meydanın kıyısında, yolların arasında; gül çalıları: çit dipleri ve sarayın önü
      let k = 0; for (let i = 0; i < 24 && k < 9; i++) { const a = i / 24 * Math.PI * 2 + 0.2, x = TAS[0] + Math.sin(a) * 15.2, z = TAS[1] + Math.cos(a) * 15.2; if (yolUz(x, z) < 2.6 || i % 2) continue; V.koy('gul_vazosu', x, z, a); k++; }
      // gül tarhları: meydanı saran iki yay (çarpışmasız, yalnız renk), sonra serpme çalılar
      for (const [R, ad] of [[20.5, 74], [27.5, 96]]) for (let i = 0; i < ad; i++) { const a = i / ad * 6.283, x = TAS[0] + Math.sin(a) * (R + (r() - 0.5) * 0.7), z = TAS[1] + Math.cos(a) * (R + (r() - 0.5) * 0.7); if (yolUz(x, z) < 6.2 || KD.Arazi.y(x, z) > 19) continue; V.koy('gul_cali', x, z, r() * 6.28, 0.85 + r() * 0.4, 0.9 + r() * 0.2); }
      for (let i = 0; i < 260; i++) { const a = r() * 6.283, d = 30 + Math.sqrt(r()) * 24, x = TAS[0] + Math.cos(a) * d, z = TAS[1] + Math.sin(a) * d; const kume = Math.sin(x * 0.31 + 2) * Math.sin(z * 0.27) + Math.sin(x * 0.13) * 0.6; if (kume < 0.25 || yolUz(x, z) < 2.4 || KD.Arazi.y(x, z) > 20) continue; V.koy('gul_cali', x, z, r() * 6.28, 0.8 + r() * 0.7, 0.9 + r() * 0.2); }
      for (const p of [[-9.4, -5.6], [9.4, -5.6]]) { const S = Math.sin(0.3165), C = Math.cos(0.3165), x = -265 + p[0] * C - p[1] * S, z = -306 - p[0] * S - p[1] * C; V.koy('gul_vazosu', x, z, 0.3, 1.25); }
      Object.assign(KD.Bolge.id.gulbahcesi.yer = KD.Bolge.id.gulbahcesi.yer || {}, { tas: TAS, nobet: NOBET, dogus: DOGUS, kare: [-245.7, -247.4], tepe: [[-265.4, KD.Arazi.y(-265, -306) + 9.6, -303.8]] });
    } });
})(window.KD);
