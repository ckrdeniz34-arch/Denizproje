const W = await KN.kur({ harita: 'karli', su: { hal: 'gol' }, n: 6, yer: [300, 70, 420, 0] }); KK.C.foto = 8; const Y = KK.Arazi.yuk, g = KK.U.uGunYon.value, w = W.liste, yG = Math.atan2(-g.x, g.z) * 180 / Math.PI; const cam = (a, b, f) => { Dene.bak(a[0], a[1], a[2], b[0], b[1], b[2], f); KK.C.golgeMerkez = null; for (let i = 0; i < 3; i++) KK.Ana.ciz(1, 1 / 60); KK.C.kesme(); };
const [x, z] = [420, -590], y = Y(x, z), ux = g.x / Math.hypot(g.x, g.z), uz = g.z / Math.hypot(g.x, g.z), h = 30, L = (h - 7) / g.y * Math.hypot(g.x, g.z);
const f = [
 () => { KN.poz(1, { yer: [x + ux * 170 + uz * 30, y + 95, z + uz * 170 - ux * 30], yon: yG - 10, yat: 30, m: { itki: .8 } }, .4); KN.poz(2, { yer: [x + ux * 190 - uz * 26, y + 110, z + uz * 190 + ux * 26], yon: yG + 30, yat: -20, m: { itki: .4 } }, .4); KN.poz(0, { yer: [x + ux * 14, y + 19, z + uz * 14], yon: yG + 4, yun: -24, yat: -10, hiz: 62, m: { dalis: .9, mizrak: 1, agiz: 1 } }, 1.2); const c = [x - ux * 13 - uz * 4, 0, z - uz * 13 + ux * 4]; cam([c[0], Y(c[0], c[2]) + 7, c[2]], [x + ux * 14, y + 16, z + uz * 14], 58); },
 () => { const s = [x - ux * L, 0, z - uz * L]; KN.poz(0, { yer: [x, y + h, z], yon: yG, yun: -16, hiz: 62, m: { dalis: .5, mizrak: 1, agiz: 1 } }, 1.2); const c = [s[0] - ux * 30 - uz * 14, 0, s[2] - uz * 30 + ux * 14]; cam([c[0], Y(c[0], c[2]) + 11, c[2]], [s[0] + ux * 26, Y(s[0], s[2]) + 9, s[2] + uz * 26], 62); },
 () => { KN.poz(0, { yer: [x, y + 30, z], yon: yG + 150, yun: 4, yat: 12, m: { itki: .6 } }, 1.55); KN.bak(0, [3.4, 1.2, -6.4], [-.4, .3, -1.2], 48); },
 () => { KN.bak(0, [1.5, .5, -4.6], [0, .45, -2.4], 44); },
 () => { W.duzSabit = 1; KN.poz(0, { yer: [x, y + 30, z], yon: yG + 150, yun: 4, yat: 12, m: { itki: .6 } }, .02); KN.bak(0, [9, 4, -20], [0, 0, 0], 40); },
 () => { W.duzSabit = 2; KN.bak(0, [9, 4, -20], [0, 0, 0], 40); W.duzSabit = undefined; },
];
await KN.sayfa('a', f, 2, 852, 393);
