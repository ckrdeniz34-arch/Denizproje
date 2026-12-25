/* Savaş, düşman, patron ve görev kodunu tarayıcısız (node) çalıştıran ortam.
   const KK = require('./ortam')({ gercek: ['ucus', 'arazi', ...], tohum: 1 });
   Çekirdek dosyalar gerçektir (00-temel, 03-girdi, 05-yukle, 30-34, 90-ana). Tarayıcı ya da ekran kartı isteyenlerin yerine taklit.js geçer.
   gercek: gerçeği kullanılacak modüller; 'hepsi' node'da açılabilen her şeyi dener. TASLAK olan dosyanın yerine hep taklit konur. */
const fs = require('fs'), path = require('path'), vm = require('vm'), KOK = path.resolve(__dirname, '../..');
module.exports = function (o) {
  o = o || {}; const g = globalThis; if (g.KK && !o.yeniden) return g.KK; g.window = g; g.KK = { GELISTIR: 1, NODE: 1 };
  const oku = f => fs.readFileSync(path.join(KOK, f), 'utf8'), calistir = f => vm.runInThisContext(oku(f), { filename: f }), taslak = f => { try { return /^\s*\/\*\s*TASLAK/.test(oku(f)); } catch (e) { return true; } };
  if (!g.THREE) { calistir('lib/three.js'); g.THREE = THREE; } calistir('js/00-temel.js'); const KK = g.KK, T = g.THREE, u = v => ({ value: v });
  KK.HATA = (m, e) => { KK.hatalar = KK.hatalar || []; KK.hatalar.push(String(m) + ' ' + (e && e.stack || e || '')); };
  // çizerin yerine: sahneler gerçek THREE nesnesi, çizim yok
  KK.U = { uGP: u(new T.Matrix4()), uG: u(new T.Matrix4()), uGoz: u(new T.Vector3()), uZaman: u(new T.Vector4()), uRuzgar: u(new T.Vector4(.6, -.8, .6, 0)), uGunYon: u(new T.Vector3(.4, .16, -.9)), uHarita: u(new T.Vector4(2048, 1 / 4096, 0, 1)), uArz: u(null), uYanik: u(null) };
  const s = {}; for (const a of ['ana', 'yansima', 'golge', 'uzakGolge', 'hacim', 'hiz']) s[a] = new T.Scene(); KK.C = { hazir: false, sahne: s, kam: new T.PerspectiveCamera(48, 852 / 393, .6, 16000), w: 852, h: 393, once: [], sayac: {}, kesme() { }, ciz() { } }; KK.Isik = { l: [], n: 0, ekle() { }, topla() { } };
  calistir('js/03-girdi.js'); g.fetch = g.fetch || (() => { throw new Error('ağ yok'); }); calistir('js/05-yukle.js'); KK.Y.ikili = async ad => { const b = fs.readFileSync(path.join(KOK, 'veri', ad)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength); };
  const D = { arazi: '13-arazi', su: '14-su', bitki: '15-bitki', yapi: '16-yapi', parcacik: '17-parcacik', efekt: '18-efekt', yangin: '19-yangin', ejder: '20-ejder', hareket: '21-ejder-hareket', ucus: '22-ucus', kamera: '23-kamera', kal: '25-kalabalik', arac: '26-arac', ses: '40-ses', muzik: '41-muzik', hud: '50-hud', menu: '51-menu', film: '52-film', kayit: '60-kayit', kalite: '61-kalite', oyun: '91-oyun' };
  const taklit = require('./taklit.js')(KK, o), gercek = o.gercek || []; KK.ORTAM = { gercek: [], taklit: [] };
  const ac = ad => { const f = 'js/' + D[ad] + '.js', ist = gercek === 'hepsi' || gercek.includes(ad); if (ist && !taslak(f)) { try { calistir(f); KK.ORTAM.gercek.push(ad); return; } catch (e) { if (o.soyle !== false) console.log('gerçek ' + ad + ' açılmadı:', String(e.message).slice(0, 160)); } } if (taklit[ad]) taklit[ad](); else if (!(D[ad].startsWith('21'))) { try { if (taslak(f)) calistir(f); } catch (e) { /* taslak da yoksa boş */ } } KK.ORTAM.taklit.push(ad); };
  for (const ad in D) if (!['ses', 'muzik', 'hud', 'menu', 'film', 'kayit', 'kalite', 'oyun'].includes(ad)) ac(ad); for (const ad of ['ses', 'muzik', 'hud', 'menu', 'film', 'kayit', 'kalite', 'oyun']) ac(ad);
  for (const f of ['30-savas', '31-dusman', '32-patron', '33-gorev', '34-bolumler', '90-ana']) calistir('js/' + f + '.js'); calistir('atolye/bot.js'); return KK;
};
