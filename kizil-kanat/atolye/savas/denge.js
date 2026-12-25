/* Denge denemesi: bot görevi baştan sona oynar (node). Kullanım:
   node atolye/savas/denge.js [--usta acemi,orta,usta] [--kac 4] [--tohum 1] [--gercek ucus,kayit | hepsi] [--bos] [--iz] [--dur asama] [--sn 1200]
   --bos: Yapi / Arac / Kal boş taslakmış gibi (numara -1). --iz: olay günlüğünü de yaz */
const a = process.argv.slice(2), s = { usta: 'orta', kac: 1, tohum: 1, gercek: 'ucus,kayit', sn: 1500 }; for (let i = 0; i < a.length; i++) if (a[i].startsWith('--')) { const k = a[i].slice(2); s[k] = a[i + 1] && !a[i + 1].startsWith('--') ? a[++i] : true; }
(async () => {
  const KK = require('./ortam')({ gercek: s.gercek === 'hepsi' ? 'hepsi' : String(s.gercek).split(','), bos: !!s.bos }); if (KK.Ucus.kur) KK.Ucus.kur({}); KK.Taklit.bagla(); await KK.Gorev.yukle('gol'); const T0 = Date.now(), top = {};
  for (const u of String(s.usta).split(',')) for (let k = 0; k < +s.kac; k++) {
    const toh = +s.tohum + k; let r; try { KK.hatalar = []; KK.Savas.rast.tohum && KK.Savas.rast.tohum(toh); KK.Gorev.basla('gol', { filmsiz: true }); r = KK.Bot.oyna({ usta: u, tohum: toh, sn: +s.sn, dur: s.dur }); } catch (e) { console.log('ÇÖKTÜ', e.stack); process.exit(1); }
    (top[u] = top[u] || []).push(r); console.log(`${u} #${toh} ${r.bitti ? 'bitti' : 'BİTMEDİ (' + r.asama + ')'} ${(r.sure / 60).toFixed(1)} dk düşme ${r.dusme} | ` + r.asamalar.map(q => `${q.ad} ${q.sn}${q.dusme ? '/' + q.dusme : ''}`).join(' ') + ` | hasar ${JSON.stringify(r.hasar)}` + (r.sonuc ? ` | yıldız ${r.sonuc.yildiz} kor ${r.sonuc.kor} [${Object.keys(r.sonuc.madalya)}]` : '') + (r.takilma ? ` TAKILMA ${r.takilma}` : '') + (r.hatalar.length ? ' HATA ' + r.hatalar.slice(0, 2).join(' // ') : '')); if (s.iz) console.log('   ' + r.izler.join('\n   '));
  }
  for (const u in top) { const L = top[u], o = f => L.reduce((q, r) => q + f(r), 0) / L.length; console.log(`== ${u}: bitiren ${L.filter(r => r.bitti).length}/${L.length}, süre ${(o(r => r.sure) / 60).toFixed(1)} dk (${(Math.min(...L.map(r => r.sure)) / 60).toFixed(1)}-${(Math.max(...L.map(r => r.sure)) / 60).toFixed(1)}), düşme ${o(r => r.dusme).toFixed(1)} (${Math.min(...L.map(r => r.dusme))}-${Math.max(...L.map(r => r.dusme))})`); }
  console.log('gerçek:', KK.ORTAM.gercek.join(' ') || '-', '| taklit:', KK.ORTAM.taklit.join(' '), '|', ((Date.now() - T0) / 1000).toFixed(1), 'sn'); process.exit(0);
})();
