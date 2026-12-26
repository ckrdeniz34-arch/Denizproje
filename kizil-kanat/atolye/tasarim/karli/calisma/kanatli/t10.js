const W = await KN.kur({ harita: 'karli', su: { hal: 'gol' }, n: 3, yer: [300, 70, 420, 0] }); KK.C.foto = 8; const Y = KK.Arazi.yuk, g = KK.U.uGunYon.value, w = W.liste, yG = Math.atan2(-g.x, g.z) * 180 / Math.PI, [x, z] = [420, -590], y = Y(x, z);
const f = [
 () => { KN.poz(0, { yer: [x, y + 26, z], yon: yG + 215, yun: 3, yat: -14, m: { itki: .9, agiz: 1 } }, 1.5); KN.bak(0, [2.6, 1.6, -7.2], [-.8, .35, -.6], 52); },
 () => { KN.bak(0, [-3.6, 2.2, 4.2], [.3, .7, -1.6], 46); },
 () => { const k = w[0]; k.yirtSag = .85; k.yirtSol = .25; k.yanik = .62; KN.poz(0, { yer: [x, y + 26, z], yon: yG + 200, yun: -40, yat: 50, hiz: 30, m: { dus: 1, yirt: 1, agiz: 1 } }, .8); KN.bak(0, [6, 3, -9], [0, 0, 0], 48); },
 () => { const k = w[0]; k.yirtSag = k.yirtSol = k.yanik = 0; KN.poz(0, { yer: [x, y + 1.62, z], yon: yG + 160, hiz: 0, m: { kon: 1 } }, 2.6); KN.bak(0, [5.5, 1.2, -7], [0, -.2, 0], 46); },
];
await KN.sayfa('a', f, 2, 852, 393);
