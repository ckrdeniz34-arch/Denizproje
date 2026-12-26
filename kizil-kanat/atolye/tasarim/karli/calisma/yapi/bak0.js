KK.C.foto = 3; await Dene.kur({ gok: 'ayaz', harita: 'karli' }); for (let i = 0; i < 3; i++) Dene.kare(1);
const Q = [['a', 330, 330, -1060, 215, 395, -1372, 50], ['b', 120, 420, -1180, 225, 400, -1372, 55], ['c', 268, 190, -600, 230, 300, -1300, 55]];
for (const [ad, x, y, z, bx, by, bz, f] of Q) { Dene.bak(x, y, z, bx, by, bz, f); Dene.kare(2); Dene.kare(1); await cek(ad); }
return JSON.stringify([KK.C.sayac, KK.hatalar || []]).slice(0, 900);
