/* Gerçek sayfada, menüler dahil baştan sona oynar; sayfa hatası ya da takılma varsa söyler.
   Önce sunucu: python3 -m http.server 8123
   Sonra:       node tests/bastan-sona.cjs [ustalık 0..1] [saniye] [tohum] */
const { chromium, devices } = require('playwright');
const [, , usta = '0.95', sure = '45', tohum = '1', url = 'http://127.0.0.1:8123/index.html'] = process.argv;
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 }), p = await ctx.newPage(), errs = new Set(); p.on('pageerror', e => errs.add(e.message + ' @ ' + ((e.stack || '').split('\n')[1] || '').trim())); p.on('console', m => { if (m.type() === 'error') errs.add('konsol: ' + m.text().slice(0, 200)); });
  await p.addInitScript(() => { try { localStorage.setItem('dissiz-drakula', JSON.stringify({ v: 1, seq: 1, ders: true })); } catch (e) { /* yok */ } });
  await p.goto(url); await p.waitForFunction(() => window.DD && DD.Main && DD.Main.state === 'giris', null, { timeout: 20000 }); await p.waitForTimeout(600); await p.tap('#btnBasla');
  await p.evaluate(([u, s]) => { DD.Main.hiz = 6; DD.Main.oto = DD.Bot(u, s); }, [+usta, +tohum]);
  const t0 = Date.now(), log = []; let last = '', stuck = 0, lastKey = '', deaths = 0;
  while (Date.now() - t0 < +sure * 1000) {
    const s = await p.evaluate(() => { const M = DD.Main, w = M.w; return { st: M.state, g: M.run && M.run.gece, key: w.key, faz: w.phase, t: +w.t.toFixed(0), hp: w.run.hp, kan: M.run && M.run.kan, kart: M.run && Object.keys(M.run.kart).length, nan: [w.p.a, w.p.h, w.T.a, w.T.h, w.sunA].some(x => !isFinite(x)), n: w.people.length, c: w.cause }; });
    if (s.nan) errs.add('NaN durumu: ' + JSON.stringify(s)); const k = s.st + s.g + s.key; if (k !== last) { last = k; log.push(`${s.st} g${s.g} ${s.key} can${s.hp} kan${s.kan} kart${s.kart}`); } const kk = k + s.t; if (kk === lastKey) { if (++stuck > 60) { errs.add('takıldı: ' + JSON.stringify(s)); break; } } else { stuck = 0; lastKey = kk; }
    if (await p.locator('#tanisma').isVisible().catch(() => false)) { await p.tap('#tanisma', { timeout: 1500 }).catch(() => {}); await p.waitForTimeout(80); continue; }
    // Bot hiç ölmediyse sona doğru güneşe teslim et: gazete açılmalı, "5 dakika daha!" yeni oyunu başlatmalı
    if (s.st === 'oyun' && !deaths && Date.now() - t0 > +sure * 700) await p.evaluate(() => { const w = DD.Main.w; DD.Main.run.hp = 1; w.p.inv = w.p.young = 0; w.p.burn = 0.999; w.sunA = w.p.a; });
    if (s.st === 'zafer') { log.push('ZAFER: ' + await p.textContent('#manset')); await p.waitForTimeout(500); await p.tap('#btnTekrar'); await p.waitForTimeout(300); continue; }
    if (s.st === 'kart') { const y = p.locator('.yaprak').nth(Math.floor(Math.random() * 3)); if (await y.isVisible().catch(() => false)) await y.tap({ timeout: 1500 }).catch(() => {}); await p.waitForTimeout(500); } else if (s.st === 'harita') { const y = p.locator('.tabela').first(); if (await y.isVisible().catch(() => false)) await y.tap({ timeout: 1500 }).catch(() => {}); await p.waitForTimeout(250); } else if (s.st === 'bitti') { deaths++; log.push('ÖLDÜ: ' + s.c + ' | ' + await p.textContent('#manset') + ' | ' + (await p.textContent('#yorumlar')).slice(0, 90)); await p.waitForTimeout(500); await p.tap('#btnTekrar'); await p.waitForTimeout(200); } else await p.waitForTimeout(120);
  }
  console.log(log.join('\n')); console.log(errs.size ? 'HATALAR:\n' + [...errs].join('\n') : 'HATA YOK', '| ölüm', deaths); await b.close(); process.exit(errs.size ? 1 : 0);
})();
