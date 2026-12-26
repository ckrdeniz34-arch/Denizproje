// Yavruların node ortamı: gerçek uçuş, kamera, arazi, yapı ve hareket modülleri; çizim yok (atolye/ucus/yukle.cjs üstüne).
// const { KK, T, adim, hazir } = require('./yukle.cjs')({ dunya: 'gol', yapi: true, kim: ['gol'] })
const fs = require('fs'), path = require('path'), vm = require('vm'), KOK = path.resolve(__dirname, '../..');
module.exports = o => {
  o = Object.assign({ dunya: 'gol', yapi: true, kim: ['gol', 'liman', 'karli', 'firtina', 'kul'] }, o); const Y = require('../ucus/yukle.cjs')(o), { KK, g } = Y; KK.Arac = KK.Arac || null; KK.Oyun = KK.Oyun || { kip: 'serbest', yavrular: o.kim };
  if (o.savas !== false && !KK.Savas.nefes) KK.Savas = Object.assign(KK.Savas, { nefes: { acik: false, x: 0, y: 0, z: -1, guc: 0 }, agiz: { x: 0, y: 0, z: 0 }, korlar: [], mermiler: [], hedefler: [] }); KK.Efekt.kivilcim = KK.Efekt.kivilcim || (() => { });
  // EJDER=dosya: 20-ejder.js'in yapım aşamasındaki başka bir hali denensin
  const hazir = Y.hazir.then(async () => { if (process.env.EJDER) { const j = KK.Y.json; vm.runInContext(fs.readFileSync(process.env.EJDER, 'utf8'), g, { filename: process.env.EJDER }); KK.Y.json = async f => JSON.parse(fs.readFileSync(path.join(KOK, 'veri', f))); await KK.Ejder.yukle(); KK.Y.json = j; KK.Oyuncu.e = null; KK.Ucus.kur({}); } if (KK.Ejder) KK.Ejder.renkYukle = null; /* burada doku yok: beklenmesin */ vm.runInContext(fs.readFileSync(path.join(KOK, 'js/28-yavru.js'), 'utf8'), g, { filename: 'js/28-yavru.js' }); if (o.boyut) KK.Yavru.AYAR.boy = o.boyut; KK.Yavru.dene(); KK.Yavru.kur(o.kim); return KK; });
  return Object.assign({}, Y, { hazir });
};
