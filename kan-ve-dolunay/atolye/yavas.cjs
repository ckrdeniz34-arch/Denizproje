/* yavaş ağda açılış: node yavas.cjs <yol> <out> <MB/s> <gecikme ms> <anlar> */
const { chromium } = require('playwright'); const { execSync } = require('child_process');
const [, , yol, out, hiz = '1.5', gec = '70', an = '0.5,1,2,3,5,8,12,20'] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const c = await b.newContext({ viewport: { width: 390, height: 760 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true }); const p = await c.newPage();
  const t0 = Date.now(), say = s => console.log(((Date.now() - t0) / 1000).toFixed(1), s);
  p.on('pageerror', e => say('HATA ' + (e.stack || e.message).slice(0, 300))); p.on('console', m => { if (m.type() === 'error') say('konsol ' + m.text().slice(0, 200)); });
  let bayt = 0, n = 0; p.on('requestfinished', async r => { try { const s = await r.sizes(); bayt += s.responseBodySize; n++; } catch (e) {} });
  const cdp = await c.newCDPSession(p); await cdp.send('Network.enable'); await cdp.send('Network.emulateNetworkConditions', { offline: false, latency: +gec, downloadThroughput: +hiz * 1e6, uploadThroughput: 3e5 });
  p.goto('http://127.0.0.1:8123/kan-ve-dolunay/' + yol).catch(e => say(e.message)); const L = [];
  for (const s of an.split(',').map(Number)) { const k = s * 1000 - (Date.now() - t0); if (k > 0) await new Promise(r => setTimeout(r, k)); const f = `${out}_${s}.png`; await p.screenshot({ path: f, timeout: 60000 }).catch(e => say('foto ' + e.message.slice(0, 80))); L.push(f); say(`foto ${s} istek ${n} MB ${(bayt / 1e6).toFixed(2)} ` + await p.evaluate(() => (window.KD && KD.Baslik ? 'durum ' + KD.Baslik.durum : 'betik yok')).catch(() => '?')); }
  await b.close(); execSync(`convert ${L.join(' ')} +append -resize x640 ${out}.png`);
})();
