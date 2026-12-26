const W = await KN.kur({ n: 1, yer: [0, 60, 1300, 0] }); KK.C.foto = 6;
const u = { itki: 0 }; const f = [
 () => { KN.poz(0, { yon: -30, m: { itki: 0 } }, 2); KN.bak(0, [9, 2.5, -9], [0, .2, -.5], 44); },
 () => { KN.bak(0, [-10, 1, 1.5], [0, .2, .3], 46); },
 () => { KN.bak(0, [4.5, 3.4, 11], [0, .2, -.6], 50); },
 () => { KN.bak(0, [2.2, 1.4, -5.4], [0, .55, -1.9], 44); },
 () => { KN.poz(0, { yon: 128, m: { itki: 0 } }, 1); KN.bak(0, [7, -5.5, -8], [0, .2, .3], 50); },
 () => { KN.poz(0, { yon: 60, yun: -38, hiz: 60, m: { dalis: 1, mizrak: 1, agiz: 1 } }, 1.6); KN.bak(0, [6, -4, -11], [0, 0, 0], 46); },
];
await KN.sayfa('a', f, 3, 640, 295); return KK.Kanatli.liste.length;
