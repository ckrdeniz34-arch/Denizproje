const W = await KN.kur({ harita: 'karli', su: { hal: 'gol' }, n: 3, yer: [300, 70, 420, 0] }); KK.C.foto = 6; const Y = KK.Arazi.yuk, g = KK.U.uGunYon.value; const at = (x, z, h) => [x, Y(x, z) + h, z];
const p1 = at(-150, 640, 34), yG = Math.atan2(-g.x, g.z) * 180 / Math.PI; // güneşten gelen yön
const f = [
 () => { KN.poz(0, { yer: p1, yon: yG, yun: -30, hiz: 60, m: { dalis: 1, mizrak: 1, agiz: 1 } }, 1.2); KN.poz(1, { yer: at(-105, 600, 60), yon: yG + 8, yat: 20, m: { itki: .8 } }, .4); KN.bak(0, [5, 1.5, -30], [-3, -4, 0], 50); },
 () => { KN.poz(0, { yer: at(-150, 640, 18), yon: yG, yun: -8, hiz: 60, m: { dalis: .6, mizrak: 1 } }, .6); KN.bak(0, [26, 16, 20], [0, -9, -22], 54); },
 () => { KN.poz(0, { yer: at(120, 300, 26), yon: 40, yat: 24, m: { itki: .7 } }, 1.3); KN.bak(0, [-14, 5, 15], [4, -4, -8], 54); },
 () => { KN.poz(0, { yer: at(300, 40, 60), yon: 210, yat: -30, m: { itki: .1 } }, 1.3); KN.bak(0, [9, 4, 10], [0, 0, 0], 52); },
 () => { KN.poz(0, { yer: at(300, 40, 60), yon: 60, m: { itki: 1 } }, 1.62); KN.bak(0, [-7, -3, -11], [0, .3, 0], 50); },
 () => { KN.bak(0, [40, 10, 60], [0, -3, 0], 40); },
];
await KN.sayfa('a', f, 3, 640, 295); return [g.x, g.y, g.z].map(v => +v.toFixed(2));
