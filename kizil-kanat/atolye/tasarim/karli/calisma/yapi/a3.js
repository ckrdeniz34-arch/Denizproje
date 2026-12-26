const KAM = [['cati', 215, 432, -1330, 236, 412, -1352, 55]];
const yuk = Y => { let n = 0, c = 0; for (const a in Y.turler) { const t = Y.turler[a]; if (!t.ciz) continue; for (const k of ['y', 'o', 'u', 'ky', 'ku', 'ki', 'kk']) { const L = t.ciz[k]; if (L && L.n) { n += L.n * L.g.drawRange.count / 3; c++; } } } return [Math.round(n), c]; };
const EK = async (Y, L, H, cek, say, K) => {
  for (const q of [[225, 385, -1170, 210, 396, -1372, 54], [262, 408, -1300, 228, 402, -1354, 55], [238, 366, -1290, 224, 384, -1330, 60], [330, 175, -520, 230, 128, -760, 58], [318, 428, -1352, 272, 421, -1331, 50]]) { Dene.bak(...q); Dene.kare(1); say.push(yuk(Y)); }
  const bul = k => Y.liste.find(e => e.kimlik === k);
  let k = [345, 400, -1235, 262, 385, -1335, 58]; Dene.bak(...k); Dene.kare(1); Y.yik(bul('can').id, -.3, .9, 'top', 1); let n = 0; for (const a of [70, 60, 60, 110, 200]) { Dene.kare(a); await cek('can' + n++); }
  k = [262, 412, -1296, 230, 400, -1355, 58]; Dene.bak(...k); Dene.kare(1); Y.yik(bul('nef').id, 0, 0, 'top', 0); n = 0; for (const a of [60, 60, 90, 340]) { Dene.kare(a); await cek('nef' + n++); } Dene.bak(238, 420, -1322, 234, 398, -1352, 60); Dene.kare(40); await cek('sunak'); };
