KK.C.foto = 3; await Dene.kur({ gok: 'ayaz', harita: 'karli' }); await KK.Efekt.yukle(); if (KK.Yangin.kur) KK.Yangin.kur();
const Y = KK.Yapi, K = await KK.Y.json('kale_karli.json'), H = await KK.Y.json('harita_karli.json'); await Y.yukle(null, K); const L = { yapilar: [], makineler: [], mangalar: [], canlilar: [], esyalar: [] }; for (const a in K) Y.yerlestir(L, H.yer[a], K[a]); for (let i = 0; i < 4; i++) Dene.kare(1);
const say = []; for (const [ad, x, y, z, bx, by, bz, f] of KAM) { Dene.bak(x, y, z, bx, by, bz, f || 55); Dene.kare(2); Dene.kare(1); Dene.kare(1); await cek(ad); say.push([ad, KK.C.sayac.ucgen, KK.C.sayac.cagri]); }
if (typeof EK === 'function') await EK(Y, L, H, cek, say, K);
return JSON.stringify([say, KK.hatalar || []]).slice(0, 1500);
