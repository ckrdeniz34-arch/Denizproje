/* Kazanç, rekor ve baston: Başucu'nda alışveriş her sekmede çalışmalı, zafer rekora yazılmalı, bırakılan oyunun emeği ödenmeli,
   biten oyun ve silinen kayıt hesaptan geri gelmemeli, burnun dibindeki kazık dokununca geri çakılmalı.
   Önce sunucu: python3 -m http.server 8123, sonra: node tests/kazanc.cjs [adres] */
const { chromium, devices } = require('playwright');
const url = process.argv[2] || 'http://127.0.0.1:8123/index.html', KEY = 'dissiz-drakula';
const tanis = { horoz: 1, avci: 1, teyze: 1, sarim: 1, bekci: 1, turist: 1, hasta: 1, patron: 1, zurafa: 1, disci: 1, sarim_bitki: 1 };
const base = o => Object.assign({ v: 1, seq: 10, ders: true, genc: 1, doydu: 1, altin: 45, tanis, toplam: { oyun: 3 }, rekor: { gece: 5, skor: 800, seri: 9 } }, o);
let bad = 0; const ok = (name, cond, info) => { if (!cond) bad++; console.log((cond ? 'tamam ' : 'HATA  ') + name + (cond ? '' : '  ' + JSON.stringify(info))); };

(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
  const open = async (save, hesap) => {
    const ctx = await b.newContext({ ...devices['iPhone 13'], deviceScaleFactor: 1 }), p = await ctx.newPage(); p.on('pageerror', e => ok('sayfa hatası', false, e.message));
    await p.addInitScript(([k, s, h]) => {
      if (!localStorage.getItem('kuruldu')) { localStorage.setItem('kuruldu', 1); localStorage.setItem(k, JSON.stringify(s)); if (h) localStorage.setItem('hesap', JSON.stringify(s)); }
      const late = (ms, f) => new Promise(r => setTimeout(() => r(f()), ms)); if (!h) return; // sayfa yenilense de duran sahte hesap
      window.claude = { use: async n => n === 'user' ? { id: async () => 'u1' } : { doc: () => ({ get: () => late(250, () => ({ exists: true, metadata: {}, data: () => ({ json: localStorage.getItem('hesap') }) })), set: v => late(300, () => localStorage.setItem('hesap', v.json)) }) } };
    }, [KEY, save, hesap]);
    await p.goto(url); return ready(p);
  };
  const ready = async p => { await p.waitForFunction(() => window.DD && DD.Main && DD.Main.state === 'giris', null, { timeout: 20000 }); await p.waitForTimeout(700); return p; };
  const run = (p, gece, o) => p.evaluate(([gece, o]) => Object.assign(DD.Sim.newRun({ seed: 9 }), { gece }, o), [gece, o || {}]);
  const D = p => p.evaluate(() => ({ altin: DD.Save.d.altin, kalp: DD.Save.d.kalici.kalp || 0, disc: DD.Save.d.takimlar.disc || 0, rekor: DD.Save.d.rekor, yarim: DD.Save.d.yarim && DD.Save.d.yarim.run.gece, yazi: document.getElementById('rekor').textContent, dugme: document.getElementById('btnBasla').textContent, durum: DD.Main.state }));
  const tap = async (p, sel, ms) => { await p.tap(sel); await p.waitForTimeout(ms || 480); };
  const seedRun = await (async () => { const p = await open(base({})); const r = [await run(p, 12, { skor: 9000, kan: 100, hp: 3 }), await run(p, 6, { skor: 640, no: 777 })]; await p.context().close(); return r; })();

  await Promise.all([
    (async () => { // Başucu
      const p = await open(base({ altin: 500 })); await tap(p, '#btnDolap'); await tap(p, '.sekme [data-s=destek]'); await p.locator('#dolapIc .btn').first().tap(); await p.waitForTimeout(480); await tap(p, '.sekme [data-s=album]'); await tap(p, '.sekme [data-s=dis]'); await p.locator('#dolapIc .btn').nth(1).tap(); await p.waitForTimeout(300);
      const d = await D(p); ok('başucu: sekme değişince de satın alınıyor', d.kalp === 1 && d.disc === 1 && d.altin === 390, d); await p.context().close();
    })(),
    (async () => { // zafer ve bırakılan oyun
      const p = await open(base({ yarim: { run: seedRun[0], sel: { key: 'b_peri', ek: [] } }, album: { b_peri: 1 } })); await tap(p, '#btnBasla', 600); await p.evaluate(() => { const w = DD.Main.w; w.phase = 'bitti'; w.phaseT = 1.6; }); await p.waitForFunction(() => DD.Main.state === 'zafer'); await p.waitForTimeout(500); await tap(p, '#btnEv');
      let d = await D(p); ok('zafer: rekor girişte görünüyor', /12\. gece, 9\.000/.test(d.yazi) && d.altin === 85, d); await tap(p, '#btnYeni'); const s = await p.textContent('#btnYeni'); await tap(p, '#btnYeni', 700); d = await D(p); ok('yarım oyun: önce soruyor, silinince emeği ödeniyor', /silinsin mi/.test(s) && d.altin > 120 && d.durum === 'oyun', [s, d]); await p.context().close();
    })(),
    (async () => { // biten oyun hesaptan dirilmesin
      const p = await open(base({ seq: 50, yarim: { run: seedRun[1], sel: { key: 'koy', ek: [] } } }), true); await tap(p, '#btnBasla', 500); await p.evaluate(() => { const w = DD.Main.w; DD.Main.run.hp = 1; w.p.inv = 0; w.p.burn = 0.999; w.sunA = w.p.a; }); await p.waitForFunction(() => DD.Main.state === 'bitti', null, { timeout: 12000 }); await p.waitForTimeout(250); await p.reload(); await ready(p); await p.waitForTimeout(700);
      const d = await D(p); ok('biten oyun geri dirilmiyor', d.yarim === null && d.dugme === 'Buyur, gel!', d); await p.context().close();
    })(),
    (async () => { // silinen kayıt geri gelmesin
      const p = await open(base({ seq: 80 }), true); await p.waitForTimeout(400); await tap(p, '#btnAyar'); await p.locator('#btnSifirla').scrollIntoViewIfNeeded(); await tap(p, '#btnSifirla'); await tap(p, '#btnSifirla', 60); await p.reload(); await ready(p); await p.waitForTimeout(700);
      const d = await D(p); ok('silinen kayıt geri gelmiyor', d.rekor.gece === 0 && d.altin === 0, d); await p.context().close();
    })(),
    (async () => { // baston ve Delikanlı düğmesi
      const p = await open(base({ yarim: { run: Object.assign({}, seedRun[1], { gece: 2 }), sel: { key: 'koy', ek: [] } } })); await tap(p, '#btnBasla', 1700); let good = 0;
      for (let i = 0; i < 4; i++) {
        await p.evaluate(() => { const w = DD.Main.w; w.shots.length = 0; w.people.forEach(P => { if (P.A.tur === 'tehdit') P.dead = true; }); w.p.inv = 0; w.T.st = 'mouth'; w.T.by = null; w.p.grace = 0; w.p.stun = 0; w.sunA = w.p.a + Math.PI; window.olay = []; if (!DD.View.eski) { DD.View.eski = DD.View.onEvent; DD.View.onEvent = e => { window.olay.push(e.e); DD.View.eski(e); }; } w.shots.push({ tip: 'kazik', a: w.p.a - 0.34, h: 15, vh: 0, dir: 1, v: 210, trav: 0, life: 6, own: false, r: 9, by: 0 }); });
        await p.touchscreen.tap(200, 430); await p.waitForTimeout(500); if (await p.evaluate(() => window.olay.includes('cakti') && !window.olay.includes('hasar'))) good++;
      }
      ok('diş ağızdayken de kazık geri çakılıyor', good === 4, good); await p.evaluate(() => { DD.Main.run.bar = 0.9999999; }); await p.waitForTimeout(120); await p.evaluate(() => { DD.Main.run.bar = 1; }); await p.waitForTimeout(120); ok('bar dolunca düğme yanıyor', await p.evaluate(() => document.getElementById('btnGenc').classList.contains('hazir'))); await p.context().close();
    })(),
  ]);
  await b.close(); console.log(bad ? bad + ' HATA' : 'HEPSİ TAMAM'); process.exit(bad ? 1 : 0);
})();
