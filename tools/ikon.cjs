/* Uygulama ikonunu oyunun kendi çizimlerinden üretir: node tools/ikon.cjs */
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path'); const ROOT = path.join(__dirname, '..');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); p.on('pageerror', e => console.log(e.message)); await p.setContent('<canvas id=c width=512 height=512></canvas>');
  for (const f of ['util', 'data', 'gl', 'art', 'art-hero', 'art-people', 'art-world', 'art-ui', 'art-cards']) await p.addScriptTag({ path: path.join(ROOT, 'js', f + '.js') });
  const out = await p.evaluate(() => {
    const cv = document.getElementById('c'), g = cv.getContext('2d'), A = DD.Art, use = (h, n, x, y, r, s) => { const d = A.defs.find(q => q.name === n); h.save(); h.translate(x, y); h.rotate(r); h.scale(s, s); d.draw(h); h.restore(); };
    // gündüz ışınları + gece huzmesi
    g.fillStyle = '#ff9f70'; g.fillRect(0, 0, 512, 512); g.save(); g.translate(70, 470); for (let i = 0; i < 18; i++) { g.rotate(Math.PI / 9); g.beginPath(); g.moveTo(0, 0); g.lineTo(900, -78); g.lineTo(900, 78); g.closePath(); g.fillStyle = i % 1 ? '#ff9f70' : 'rgba(255,240,184,.62)'; g.fill(); } g.restore();
    g.save(); g.translate(256, 256); g.rotate(0.42); g.fillStyle = '#ff6d7f'; for (let y = -420; y < 420; y += 13) for (const s of [-1, 1]) { g.beginPath(); g.arc(s * 178, y, 9, 0, 7); g.fill(); } g.fillStyle = '#251757'; g.fillRect(-172, -420, 344, 840); g.fillStyle = '#fff3c4'; [[-120, -190, 9], [90, -210, 6], [130, -60, 8], [-140, 40, 6], [120, 170, 7], [-60, 220, 6]].forEach(q => { g.save(); g.translate(q[0], q[1]); g.beginPath(); for (let j = 0; j < 8; j++) { const r = j % 2 ? q[2] * 0.4 : q[2] * 1.7, a = j * Math.PI / 4; g[j ? 'lineTo' : 'moveTo'](Math.cos(a) * r, Math.sin(a) * r); } g.closePath(); g.fill(); g.restore(); }); g.restore();
    // çıkartma gibi krem konturlu karakter
    const layer = draw => { const t = document.createElement('canvas'); t.width = t.height = 512; const h = t.getContext('2d'); draw(h); const s = document.createElement('canvas'); s.width = s.height = 512; const q = s.getContext('2d'); q.drawImage(t, 0, 0); q.globalCompositeOperation = 'source-in'; q.fillStyle = '#fff'; q.fillRect(0, 0, 512, 512); for (let i = 0; i < 48; i++) g.drawImage(s, Math.cos(i / 48 * 6.2832) * 13, Math.sin(i / 48 * 6.2832) * 13); g.drawImage(t, 0, 0); };
    layer(h => { use(h, 'dr_yaka', 190, 420, 0, 12.5); use(h, 'dr_bas0', 200, 392, -0.04, 13.4); });
    layer(h => { h.save(); h.translate(385, 402); h.rotate(-0.22); h.scale(9.4, 9.4); [['dis_a', 0.34], ['dis_u', -0.34]].forEach(q => { h.save(); h.translate(-6, 0); h.rotate(q[1]); h.translate(6, 0); A.defs.find(d => d.name === q[0]).draw(h); h.restore(); }); h.restore(); });
    const small = n => { const s = document.createElement('canvas'); s.width = s.height = n; const q = s.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(cv, 0, 0, n, n); return s.toDataURL('image/png'); }; return { a: cv.toDataURL('image/png'), b: small(192) };
  });
  for (const [k, n] of [['a', 'ikon-512.png'], ['b', 'ikon-192.png']]) fs.writeFileSync(path.join(ROOT, n), Buffer.from(out[k].split(',')[1], 'base64')); await b.close(); console.log('ikonlar hazır');
})();
