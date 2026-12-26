/* Sisli Liman'ın tarayıcısız ortamı: ortam.js + gerçek kıyı ve yapılar + js/27-sis (node'da açılıyorsa), 36-liman, 37-demirnine + liman botu.
   const KK = require('./ortam_liman')({ gercek: ['yapi', 'arac', ...] })      'arazi' 'ucus' 'kayit' hep gerçektir
   Paylaşılan dosyaların liman yamaları daha uygulanmadıysa yamalı kopyalar 'ust' klasöründen okunur: o.ust, yoksa LIMAN_UST değişkeni */
const fs = require('fs'), path = require('path'), vm = require('vm'), KOK = path.resolve(__dirname, '../..');
module.exports = o => {
  o = Object.assign({}, o); const ust = o.ust || process.env.LIMAN_UST || '/tmp/claude-0/s/783266936784/scratchpad/ej/liman/gorev/ust', yamali = /D\.gor/.test(fs.readFileSync(path.join(KOK, 'js/31-dusman.js'), 'utf8'));
  if (!yamali && fs.existsSync(ust)) { const r0 = fs.readFileSync; fs.readFileSync = (f, ...a) => { if (typeof f === 'string' && f.startsWith(KOK + '/js/')) { const u = path.join(ust, f.slice(KOK.length)); if (fs.existsSync(u)) f = u; } return r0(f, ...a); }; }
  const g = o.gercek === 'hepsi' ? 'hepsi' : ['arazi', 'ucus', 'kayit', ...(o.gercek || [])], KK = require('./ortam')(Object.assign({}, o, { gercek: g })), calistir = f => vm.runInThisContext(fs.readFileSync(path.join(KOK, f), 'utf8'), { filename: f }), var_ = f => fs.existsSync(path.join(KOK, f));
  if ((g === 'hepsi' || g.includes('sis')) && var_('js/27-sis.js')) try { calistir('js/27-sis.js'); KK.ORTAM.gercek.push('sis'); if (!KK.Sis.yukle) { /* çizersiz: yalnız çekirdek (yükseklik, gizlilik, huzme) */ const C = KK.Sis.cekirdek; KK.Sis.yukle = async () => { const h = KK.Arazi.harita || {}; C.kur(KK.Arazi.yuk, Object.assign({}, h.sis, { koy: h.yer && h.yer.koy_ici })); KK.Sis.acik = true; }; KK.Sis.birak = () => { KK.Sis.acik = false; }; KK.Ana.sistem({ ad: 'sis', sira: 74, adim: (dt, w) => { if (KK.Sis.acik) C.adim(w); } }); } } catch (e) { console.log('gerçek sis açılmadı:', String(e.message).slice(0, 160)); }
  if ((g === 'hepsi' || g.includes('arac')) && var_('js/29-arac-liman.js')) try { calistir('js/29-arac-liman.js'); KK.ORTAM.gercek.push('arac-liman'); } catch (e) { console.log('gerçek arac-liman açılmadı:', String(e.message).slice(0, 160)); }
  calistir('js/36-liman.js'); calistir('js/37-demirnine.js'); if (var_('atolye/bot_liman.js')) calistir('atolye/bot_liman.js'); KK.Oyun.bolum = 'liman'; return KK;
};
