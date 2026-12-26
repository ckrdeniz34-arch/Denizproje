const W = await KN.kur({ harita: 'karli', su: { hal: 'gol' }, n: 3, yer: [300, 70, 420, 0] }); KK.C.foto = 6; const Y = KK.Arazi.yuk, g = KK.U.uGunYon.value, N = [0, 1, 0]; let en = null;
for (let z = 1300; z > -900; z -= 30) for (let x = -900; x < 900; x += 30) { const y = Y(x, z); if (y < 2) continue; KK.Arazi.normal(x, z, N); if (N[1] < .93) continue; const h = 13, t = h / g.y * .95, sx = x - g.x * t, sz = z - g.z * t, sy = Y(sx, sz); if (Math.abs(sy - y) > 8 || KK.Arazi.golgeli(x, y + 13, z) < .95 || KK.Arazi.golgeli(sx, sy + 1, sz) < .95) continue; const o = N[1] - Math.abs(sy - y) * .02; if (!en || o > en[3]) en = [x, y, z, o, sx, sy, sz]; }
const [x, y, z, , sx, sy, sz] = en, yG = Math.atan2(-g.x, g.z) * 180 / Math.PI; const cam = (a, b, f) => { Dene.bak(a[0], a[1], a[2], b[0], b[1], b[2], f); KK.C.golgeMerkez = null; for (let i = 0; i < 3; i++) KK.Ana.ciz(1, 1 / 60); KK.C.kesme(); }; const w = W.liste;
const f = [
 () => { KN.poz(0, { yer: [x, y + 13, z], yon: yG + 20, yun: -6, hiz: 60, m: { dalis: .5, mizrak: 1, agiz: 1 } }, 1.2); KN.poz(1, { yer: [x + 60, y + 60, z - 40], yon: yG, m: {} }, .1); const px = sx + (x - sx) * .5, pz = sz + (z - sz) * .5; cam([px + g.z * 46 - g.x * 30, y + 17, pz - g.x * 46 - g.z * 30], [px, y + 2, pz], 60); },
 () => { cam([sx + g.z * 14 - g.x * 24, sy + 12, sz - g.x * 14 - g.z * 24], [sx, sy, sz], 50); },
 () => { KN.poz(0, { yer: [x, y + 1.62, z], yon: yG + 50, hiz: 0, m: { kon: 1 } }, 2.6); KN.bak(0, [6.5, 1.6, -7], [0, -.2, -.2], 46); },
 () => { const k = w[0]; k.yirtSag = .85; k.yirtSol = .2; k.yanik = .6; KN.poz(0, { yer: [x, y + 22, z], yon: 30, yun: -50, yat: 60, hiz: 30, m: { dus: 1, yirt: 1, agiz: 1 } }, .8); KN.bak(0, [7, 3, -9], [0, 0, 0], 50); },
 () => { KN.poz(0, { yer: [x, y + .55, z], yon: 30, yun: -6, yat: 60, hiz: 0, m: { dus: .8, yirt: 1, olu: 1 } }, 1.5); KN.bak(0, [7, 4, -9], [0, 0, 0], 50); },
 () => { const k = w[1]; KN.poz(1, { yer: [x, y + 20, z], yon: 90, yun: 8, hiz: 14, m: { pence: 1, fren: 1, agiz: 1, mizrak: 1 } }, 1.3); KN.bak(1, [5, -1, -11], [0, 0, 0], 50); },
];
await KN.sayfa('a', f, 3, 640, 295); return { en, gu: w[0].gu };
