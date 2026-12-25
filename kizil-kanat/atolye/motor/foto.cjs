// Motor denemesi: atolye/foto.cjs gibi, ama --ust klasörü verilirse js/ dosyalarını önce oradan okur (yayındaki dosyaya dokunmadan taslak denenir).
//   node atolye/motor/foto.cjs cikti.png '<js>' [--kod dosya.js] [--ust /tmp/.../motor] [--en 852] [--boy 393] [--oran 1] [--sure 90] [--telefon 1]
// Kodun içinde: await cek('ad') resim çeker (cikti-ad.png). await tampon('ad') tuvali piksel piksel (ekran büyütmesi olmadan) png yazar.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path'), KOK = path.resolve(__dirname, '../..');
const A = process.argv.slice(2), s = { en: 852, boy: 393, oran: 1, sayfa: 'dene.html', sure: 90, ust: '' }, d = []; for (let i = 0; i < A.length; i++) if (A[i].startsWith('--')) s[A[i].slice(2)] = A[++i]; else d.push(A[i]);
const TUR = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp', '.mp3': 'audio/mpeg' };
(async () => {
  const sv = http.createServer((q, r) => { const y = decodeURIComponent(q.url.split('?')[0]), f = path.join(KOK, y), u = s.ust && path.join(s.ust, y), ver = (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TUR[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' }); r.end(b); }; if (u && fs.existsSync(u) && fs.statSync(u).isFile()) fs.readFile(u, ver); else fs.readFile(f, ver); }); await new Promise(o => sv.listen(0, '127.0.0.1', o));
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--js-flags=--expose-gc', '--enable-precise-memory-info'] }), p = await b.newPage({ viewport: { width: +s.en, height: +s.boy }, deviceScaleFactor: +s.oran, isMobile: !!s.telefon, hasTouch: !!s.telefon }); let kod = 0;
  p.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|swiftshader/i.test(m.text())) console.log('[' + m.type() + ']', m.text().slice(0, 1800)); else if (m.type() === 'info') console.log(m.text()); }); p.on('pageerror', e => { kod = 1; console.log('[hata]', String(e.stack || e).slice(0, 1500)); });
  const son = setTimeout(() => { console.log('süre doldu'); process.exit(2); }, +s.sure * 1000), ad2 = ad => d[0].replace(/(\.\w+)$/, '-' + ad + '$1');
  try {
    await p.goto(`http://127.0.0.1:${sv.address().port}/${s.sayfa}`); await p.waitForFunction('window.DENE_HAZIR', null, { timeout: 20000 });
    await p.exposeFunction('cekNode', async ad => { await p.screenshot({ path: ad2(ad) }); }); await p.exposeFunction('yazNode', (ad, b64) => { fs.writeFileSync(ad2(ad), Buffer.from(b64, 'base64')); }); await p.exposeFunction('yazi', t => { console.log(t); }); const DEPO = '/tmp/claude-0/s/783266936784/scratchpad/ej/motor/depo'; fs.mkdirSync(DEPO, { recursive: true }); await p.exposeFunction('sakla', (ad, b64) => { fs.writeFileSync(path.join(DEPO, ad), Buffer.from(b64, 'base64')); }); await p.exposeFunction('getir', ad => { const f = path.join(DEPO, ad); return fs.existsSync(f) ? fs.readFileSync(f).toString('base64') : null; });
    const js = s.kod ? fs.readFileSync(s.kod, 'utf8') : d[1], t = Date.now();
    const v = await p.evaluate(`(async () => {
      const cek = async ad => { await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))); if (window.KK && KK.C && KK.C.hazir && KK.Ana.elle) KK.C.ciz(0); await cekNode(ad); };
      const tampon = async ad => { const c = document.getElementById('c'), b = await new Promise(r => c.toBlob(r, 'image/png')), u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); await yazNode(ad, btoa(s)); };
      ${s.ortak ? fs.readFileSync(s.ortak, 'utf8') : ''}
      ${js} })()`);
    if (v !== undefined) console.log(typeof v === 'string' ? v : JSON.stringify(v)); if (!s.sessiz) { await p.evaluate('window.KK && KK.C && KK.C.hazir && KK.Ana.elle && KK.C.ciz(0)'); await p.screenshot({ path: d[0] }); } console.log('tamam', Date.now() - t, 'ms', d[0]);
  } catch (e) { kod = 1; console.log('[hata]', String(e.stack || e).slice(0, 2500)); }
  clearTimeout(son); await b.close(); sv.close(); process.exit(kod);
})();
