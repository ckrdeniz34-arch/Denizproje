/* Ana akış: açılış -> giriş -> gezegen -> takvim yaprağı -> tabela -> gezegen ... -> gazete */
(function (DD) {
  'use strict';
  const { clamp, RNG, hash, dayKey } = DD.U, D = DD.Data, V = DD.View, U = DD.UI, I = DD.Input, A = DD.Audio, S = DD.Save, $ = id => document.getElementById(id);

  // hiz ve oto yalnızca otomatik testler içindir
  const M = DD.Main = { state: 'yukle', w: null, run: null, paused: false, hiz: 1, oto: null };
  let bot = null, quality = 1, demoT = 0, endT = 0, ending = false, picks = 1, healCost = 0, rerolls = 0, tutMoved = 0, tutT = 0, seen = {};

  /* ---------- ekran boyutu ve kalite ---------- */
  function fit() { const w = Math.max(200, window.innerWidth), h = Math.max(200, window.innerHeight), r = clamp((window.devicePixelRatio || 1) * quality, 1, 2.6); V.resize(w, h, r); }
  // Telefon zorlanıyorsa çözünürlüğü sessizce düşür, akıcılık önce gelir
  // Düşürmek işe yaramadıysa (mesela telefon güç tasarrufunda 30 kareye kilitliyse) netliği geri ver
  const perf = { sum: 0, n: 0, bad: 0, old: 0, off: false };
  function watch(ms) {
    if (perf.off || ms > 250) return; perf.sum += ms; if (++perf.n < 75) return; const avg = perf.sum / perf.n; perf.sum = 0; perf.n = 0;
    if (perf.old) { const gain = avg < perf.old * 0.9; perf.old = 0; if (!gain) { quality = Math.min(1, quality / 0.8); perf.off = true; fit(); return; } }
    if (avg <= 21.5) { perf.bad = 0; return; } if (++perf.bad < 2 || quality <= 0.5) return; perf.bad = 0; perf.old = avg; quality = Math.max(0.5, quality * 0.8); fit();
  }

  /* ---------- dünyayı kur ---------- */
  function world(o) { M.w = DD.Sim.create(o); V.silent = !!o.sessiz; V.setWorld(M.w); return M.w; }
  function demo() { const list = ['koy', 'sahil', 'lunapark', 'sehir', 'safari'], k = list[Math.floor(Math.random() * list.length)], run = DD.Sim.newRun({ seed: Math.random() * 1e9 }); run.gece = 2; run.hp = run.maxHp = 99; world({ key: M.first ? k : 'koy', run, seed: Math.random() * 1e9, sessiz: true }); M.first = true; M.w.quota = 9999; bot = DD.Bot(0.9, Math.random() * 1e9); demoT = 0; }

  function goTitle() { M.bekle = false; U.meet(null); U.setTeeth(S.d.takim); M.state = 'giris'; V.title = true; M.run = null; M.paused = false; I.on = false; I.clear(); U.inGame = false; U.hint(''); U.bannerOff(); U.hudReset(); demo(); U.title(S.d); U.show('giris'); A.stopLoops(); A.music('menu'); }

  /* ---------- oyun turu ---------- */
  function startRun(o) {
    o = o || {}; const d = S.d, seed = o.gunluk ? hash('gunluk' + dayKey()) : (Math.random() * 4294967296) >>> 0; M.run = DD.Sim.newRun({ takim: d.takim, kalici: d.kalici, seed, gunluk: o.gunluk }); M.run.gun = dayKey(); d.toplam.oyun++; healCost = 80; let first = { key: !o.ders && d.rekor.gece >= 4 ? RNG(seed).pick(['koy', 'sahil', 'bostan']) : 'koy', ek: [] }; // köyü ezberleyen hep aynı yerden başlamasın
    if (o.gunluk) { const r = RNG(hash(seed + ':ilk')), run = M.run; run.takim = r.pick(Object.keys(D.TAKIM)); run.maxHp = run.hp = 3 + (D.TAKIM[run.takim].can || 0); run.kan = 0; run.bar = 0; run.yenile = 0; const c = r.pick(Object.keys(D.KART).filter(k => D.KART[k].n < 3 && k !== 'tansiyon')); run.kart[c] = 1; first = { key: r.pick(['koy', 'sahil', 'sehir', 'safari', 'kutup', 'lunapark']), ek: [] }; }
    U.setTeeth(M.run.takim); S.write(); planet(first, o.ders);
  }
  function planet(sel, ders) {
    const run = M.run; run.sec = sel; bot = null; M.bekle = false; U.meet(null); picks = 1; rerolls = 0; ending = false; tutMoved = 0; tutT = 0; seen = {}; if (!ders) { S.d.yarim = JSON.parse(JSON.stringify({ run, sel, healCost })); S.write(); } else S.d.yarim = null;
    const bela = D.GEZEGEN[sel.key].boss; if (bela && run.hp < run.maxHp) run.hp++; // belanın kapısında bir can ikram
    const w = world({ key: sel.key, ek: sel.ek, run, seed: hash(run.seed + ':' + run.gece + ':' + sel.key), tut: ders, kolay: bela ? Math.min(3, S.d.yenik[bela] || 0) : 0 }); M.state = 'oyun'; V.title = false; $('tuslar').classList.toggle('ders', !!ders); M.paused = false; U.inGame = true; U.hudReset(); U.show(null); I.clear(); I.on = true; const B = w.boss; A.music(B ? 'boss' : 'oyun'); A.intensity(1); if (B) A.sfx('toka');
    if (ders) return; const intro = () => U.banner(B ? D.BOSS[B.tip].ad : w.ad, B ? D.BOSS[B.tip].unvan : run.gunluk && run.gece === 1 ? 'Günün oyunu: ' + D.TAKIM[run.takim].ad + ' ve ' + D.KART[Object.keys(run.kart)[0]].ad : run.gece + '. gece', B || run.gunluk ? 3 : 2);
    // ilk kez karşılaşılacak yüzler: oyun beklesin, okunsun
    const seenT = S.d.tanis, bid = B && 'b_' + B.tip, who = B ? (S.d.album[bid] ? [] : [bid]) : Object.keys(D.TANIS).filter(k => !seenT[k] && k[1] !== '_' && (w.G.tehdit[k] || w.G.dost[k] || w.engel.some(e => e.tip === k) || w.people.some(q => q.tip === k)) && !(k === 'hasta' && run.gece < 2) && !(k === 'turist' && run.gece < 2)).slice(0, 2);
    if (who.length) { who.forEach(k => { seenT[k] = 1; }); M.bekle = true; M.sonra = intro; I.on = false; U.meet(who); } else intro();
  }
  function metOk() { if (!M.bekle) return; M.bekle = false; U.meet(null); I.clear(); I.on = true; A.sfx('sec'); if (M.sonra) { M.sonra(); M.sonra = null; } }
  // Gece sayısına göre önümüze çıkan güzergâhlar
  function routes(run) {
    const g = run.gece, r = RNG(hash(run.seed + ':yol:' + g)); if (g % 4 === 0) return [{ key: ['b_helsing', 'b_basdisci', 'b_peri'][(g / 4 - 1) % 3], ek: [] }];
    const min = { koy: 1, bostan: 2, sahil: 2, sehir: 3, safari: 3, kutup: 3, klinik: 5, lunapark: 5 }, last = run.sec && run.sec.key; const pool = r.shuffle(D.SECILEBILIR.filter(k => min[k] <= g && k !== last)).slice(0, g < 3 ? 2 : 3), eks = r.shuffle(Object.keys(D.EK).filter(k => !(k === 'cift' && g < 5) && !(k === 'av' && g < 3)));
    return pool.map((key, i) => ({ key, ek: g < 2 ? [] : r() < 0.72 ? [eks[i]].concat(g > 6 && r() < 0.35 ? [eks[i + 3]] : []).filter(Boolean) : [] }));
  }
  function offers(run, k) {
    const r = RNG(hash(run.seed + ':kart:' + run.gece + ':' + k)), pool = Object.keys(D.KART).filter(id => (run.kart[id] || 0) < D.KART[id].en && !(id === 'gecir' && run.takim === 'dism')), out = [], g = run.gece, good = (g - 1) % 4 === 0 && g > 1; const wt = id => { const n = D.KART[id].n; return n === 1 ? (good ? 2 : 6) : n === 2 ? 3 + g * 0.12 : 1 + g * 0.1; };
    if (g <= 2 && !k) { ['tel', 'sut', 'kopek'].forEach(id => { if (out.length < 1 && r() < 0.6 && !run.kart[id]) out.push(id); }); } while (out.length < 3 && pool.length) { const id = r.weighted(pool.map(x => [x, wt(x)])); pool.splice(pool.indexOf(id), 1); if (!out.includes(id)) out.push(id); } return out;
  }

  function cleared() {
    const run = M.run, w = M.w, boss = !!w.G.boss; M.state = 'kart'; I.on = false; I.clear(); U.inGame = false; U.hint(''); A.stopLoops(); A.music('harita'); if (boss) { S.d.yenik[w.G.boss] = 0; if (run.hp < run.maxHp) run.hp++; }
    let faiz = 0; if (run.kart.tirnak) { faiz = Math.min(40 * run.kart.tirnak, Math.round(run.kan * 0.2 * run.kart.tirnak)); run.kan += faiz; } if (w.tut) { S.d.ders = true; } mergeAlbum(); run.gece++; S.d.yarim = JSON.parse(JSON.stringify({ run, healCost, asama: 'kart' })); S.write(); if (run.gece === 13) win(() => showCards(faiz, boss)); else showCards(faiz, boss);
  }
  function win(then) {
    const run = M.run, i = run.ist, d = S.d; M.state = 'zafer'; M.sonra = then; d.toplam.zafer++; d.altin += 40; S.write(); A.sfx('kazan');
    U.over({ zafer: true, gece: 12, skor: run.skor, seri: i.seri, isirik: i.isirik, rekor: {}, manset: 'SON DAKİKA: Drakula gerçek dişlerine kavuştu, beğenmedi', laf: 'Diş Perisi pes etti, dişleri geri verdi. Dede taktı, sıktı, çıkardı: "Protez daha rahatmış."', yorum: [['', 2, 'Diş Perisi', 'Altı yüz yıllık dişler geri verildi. Teşekkür bile etmedi.'], ['', 5, 'Güneş', 'Çok sevindim! Kutlamak için sarılalım mı?']] }); U.show('bitti', true);
  }
  function showCards(faiz, boss) {
    const run = M.run, cost = 12 + rerolls * 10, free = run.yenile > 0; const redo = () => showCards(0, boss);
    U.cards({ run, list: offers(run, rerolls), baslik: boss ? 'Bela savuldu!' : 'Bir yaprak kopar', alt: boss ? (run.gece === 13 ? 'Diş Perisi pes etti. Dişler artık senin, gece sonsuz.' : 'Hediyesi iyi bir yaprak ve 1 can.') : (faiz ? 'Faiz işledi: +' + faiz + ' kan. ' : '') + 'Üstünde ne yazıyorsa o olur.', onPick: id => { run.kart[id] = (run.kart[id] || 0) + 1; if (id === 'tansiyon') { run.maxHp++; run.hp++; } if (--picks > 0) { rerolls += 7; showCards(0, boss); } else showMap(); },
      foot: [{ t: free ? 'Yenile' : 'Yenile', b: free ? 'bedava' : cost + ' kan', off: !free && run.kan < cost, fn: () => { if (free) run.yenile--; else run.kan -= cost; rerolls++; A.sfx('kart'); redo(); } }, { t: '1 can doldur', b: healCost + ' kan', off: run.kan < healCost || run.hp >= run.maxHp, fn: () => { run.kan -= healCost; run.hp++; healCost += 50; A.sfx('can'); redo(); } }, picks < 2 && !run.cift ? { t: 'İki yaprak', b: 120 + run.gece * 15 + ' kan', off: run.kan < 120 + run.gece * 15, fn: () => { run.kan -= 120 + run.gece * 15; picks = 2; run.cift = 1; A.sfx('al'); redo(); } } : null].filter(Boolean) });
    U.show('kartlar', true);
  }
  function showMap() { const run = M.run; run.cift = 0; M.state = 'harita'; S.d.yarim = JSON.parse(JSON.stringify({ run, healCost, asama: 'harita' })); S.write(); const list = routes(run); U.map({ list, ipucu: D.IPUCU[(run.gece + run.seed) % D.IPUCU.length], alt: run.gece + '. gece. ' + (list[0].key[1] === '_' ? 'Başka yol yok.' : run.hp + ' can, ' + run.kan + ' kan.'), onPick: s => { A.sfx('roket'); planet(s); } }); U.show('harita', true); }
  function mergeAlbum() { const t = M.run.ist.tur, a = S.d.album; Object.keys(t).forEach(k => { a[k] = (a[k] || 0) + t[k]; }); M.run.ist.tur = {}; M.run.gor = Object.assign(M.run.gor || {}, t); }

  /* ---------- oyun sonu ---------- */
  const SON = { gunes: 'Başına güneş geçti. Güneş hâlâ el sallıyor.', fener: 'Bekçinin fenerine yakalandı. Kimliği de yoktu.', flas: 'Flaş patladı, dede karardı.', ayna: 'Başdişçi aynayla güneşi yüzüne tuttu.', kazik: 'Avcının kazığı yerini buldu.', sarimsak: 'Sarımsak çarptı. Tansiyona iyi gelir derlerdi.', peynir: 'Otlu peynirin altında kaldı.', matkap: 'Kanal tedavisi yarıda kaldı.', para: 'Para çarptı, hem de bozuk para.', peri: 'Peri hem dişi hem dedeyi götürdü.' };
  function over() {
    const run = M.run, w = M.w, d = S.d, i = run.ist; M.state = 'bitti'; I.on = false; I.clear(); U.inGame = false; U.hint(''); A.stopLoops(); A.music('menu'); mergeAlbum(); if (w.G.boss && !run.gunluk) d.yenik[w.G.boss] = (d.yenik[w.G.boss] || 0) + 1; const g = run.gece, rek = { gece: g > d.rekor.gece, skor: run.skor > d.rekor.skor, seri: i.seri > d.rekor.seri }; d.rekor.gece = Math.max(d.rekor.gece, g); d.rekor.skor = Math.max(d.rekor.skor, run.skor); d.rekor.seri = Math.max(d.rekor.seri, i.seri); d.toplam.isirik += i.isirik; d.toplam.vole += i.vole; d.toplam.kendi += i.kendi; d.toplam.sure += Math.round(i.sure);
    const altin = Math.round(g * 2 + Math.sqrt(run.skor) * 0.55 + i.gezegen); d.altin += altin; if (run.gunluk) { const o = d.gunluk.gun === run.gun ? d.gunluk.skor : 0; d.gunluk = { gun: run.gun, skor: Math.max(o, run.skor) }; } d.yarim = null; S.write();
    const gor = run.gor || {}, ok = k => k === 'kendi' ? i.kendi > 0 : k === 'yandi' ? w.cause === 'gunes' : k === 'dolmus' ? !!run.dolmus : k === 'terlik' ? !!run.terlikYedi : k === 'halay' ? !!run.halay : gor[k] > 0; const sp = D.YORUM.filter(y => y[0] && ok(y[0])), gen = D.YORUM.filter(y => !y[0]), rs = Math.random; const yorum = []; if (sp.length) yorum.push(sp[Math.floor(rs() * sp.length)]); yorum.push(gen[Math.floor(rs() * gen.length)]);
    const need = Object.keys(D.TAKIM).filter(k => !d.takimlar[k]).map(k => ({ ad: D.TAKIM[k].ad, f: D.TAKIM[k].fiyat }))[0] || Object.keys(D.KALICI).filter(k => (d.kalici[k] || 0) < D.KALICI[k].en).map(k => ({ ad: D.KALICI[k].ad, f: D.KALICI[k].fiyat[d.kalici[k] || 0] }))[0]; let man = D.MANSET[0][1]; D.MANSET.forEach(m => { if (g >= m[0]) man = m[1]; });
    U.over({ gece: g, skor: run.skor, seri: i.seri, isirik: i.isirik, rekor: rek, manset: man, laf: SON[w.cause] || 'Yaş kemale erdi.', yorum, altin, hedef: need ? { ad: need.ad, kalan: Math.max(0, need.f - d.altin), oran: clamp(d.altin / need.f, 0, 1) } : null }); U.show('bitti', true); A.sfx('bitti');
  }

  /* ---------- ders: ilk gece ---------- */
  function lesson(dt) {
    const w = M.w, t = w.tut, T = w.T, p = w.p; tutT += dt; const next = () => { t.step++; tutT = 0; seen = {}; A.sfx('sec'); };
    switch (t.step) {
      case 0: U.hint('Parmağını sağa sola sürükle, Drakula yürüsün.'); tutMoved += Math.abs(I.move) * dt; if (tutMoved > 0.55) next(); break;
      case 1: U.hint('Şimdi ekrana dokun, takma dişi fırlat.'); if (T.st === 'fly') next(); break;
      case 2: U.hint('Diş gezegeni dolanıp arkandan gelecek...'); if (t.wait) { next(); break; } t.arm = true; if (T.st === 'mouth') { t.step = 1; t.arm = false; } break;
      case 3: if (t.wait) U.hint('DOKUN!', true); else { U.hint('Vole! Diş hızlandı, çarpan arttı.'); if (tutT > 1.5) next(); } break;
      case 4: U.hint(T.st === 'mouth' ? 'Yine fırlat. Halka daralınca vur!' : 'Halka daralınca yine dokun. İki vole daha!'); if (t.vole >= 3 || tutT > 26) next(); break;
      case 5: U.hint('Bu sefer dokunma. Dişi yakalarsın, biriken kan senin olur.'); if ((seen.banka && tutT > 2.4) || tutT > 14) next(); break;
      case 6: U.hint('Yukarı fiske at ya da ok düğmesine bas: zıpla.'); if (seen.zipla || tutT > 16) next(); break;
      case 7: U.hint('Karanlıkta kal. Güneş seni çok seviyor ama sarılınca yakıyor.'); if (tutT > 4.6) next(); break;
      case 8: U.hint('Ortadaki hazne dolunca tabut gelir. Isırmaya devam!'); if (w.phase === 'tabut') { t.step = 9; tutT = 0; } break;
      case 9: U.hint(w.coffin && w.coffin.land ? 'Tabut geldi, güneş uyandı. Koş!' : ''); break;
    }
    if (t.step < 8 && w.bites >= w.quota - 1) w.quota = w.bites + 2; // dersler bitmeden tabut inmesin
  }

  /* ---------- olaylar: titreşim, müzik, istatistik ---------- */
  const buzz = p => { if (S.d.ayar.titresim && navigator.vibrate) { try { navigator.vibrate(p); } catch (e) { /* izin yok */ } } };
  V.onEvent = e => {
    if (V.silent) return; seen[e.e] = (seen[e.e] || 0) + 1; const w = M.w;
    switch (e.e) {
      case 'vole': buzz(e.q === 2 ? 22 : 11); A.intensity(1 + Math.min(3, (e.lv || 0) * 0.55)); break;
      case 'isir': buzz(8); break; case 'hasar': buzz([30, 40, 50]); break; case 'kendi': buzz([12, 30, 12]); A.intensity(1); break; case 'banka': if (w.phase === 'oyun') A.intensity(1.2); break;
      case 'genc': A.music('genc', true); buzz(60); break; case 'yasli': A.music(w.boss ? 'boss' : w.halay ? 'dugun' : 'oyun', true); break; case 'dolmus': if (M.run) M.run.dolmus = 1; break; case 'terlikYedi': if (M.run) M.run.terlikYedi = 1; buzz(30); break;
      case 'tabut': A.intensity(4); U.banner('Tabut geliyor!', 'Güneş de uyandı. Tabuta koş, yolda ısırdığın iki sayılır.', 2.6); break; case 'oldu': A.music('sus', true); A.stopLoops(); break; case 'girdi': A.music('sus', true); U.hint(''); break; case 'bossOldu': A.music('oyun', true); break;
      case 'doydu': if (!S.d.doydu && !w.tut) { S.d.doydu = 1; U.banner('Diş doydu!', 'Dört boyundan sonra ağzı dolar. Yakala ya da vole vur, boşalsın.', 4.2); } break;
      case 'halay': A.music('dugun'); U.banner('Halay ekibi geldi!', 'Altısını da ısırırsan bonus kan. Tek tur yetmez, vole vur.', 3.4); if (M.run) M.run.halay = 1; break;
      case 'halayBitti': if (w.p.young <= 0 && w.phase !== 'bitti') A.music('oyun'); break;
      case 'barDolu': if (!S.d.genc) U.banner('Delikanlı barı doldu!', 'Sağdaki düğmeye bas, 7 saniye gençleş.', 3); break;
    }
    if (e.e === 'genc') { S.d.genc = 1; U.bannerOff(); }
  };

  /* ---------- döngü ---------- */
  let lastT = 0; const inp = { move: 0, tap: false, jump: false, hold: false, power: false };
  function frame(ts) {
    requestAnimationFrame(frame); let dt = (ts - lastT) / 1000; lastT = ts; if (!(dt > 0)) dt = 1 / 60; watch(dt * 1000); dt = Math.min(dt, 0.066); const w = M.w; if (!w) return;
    const run = M.state === 'oyun' && !M.paused && !M.bekle, live = run || M.state === 'giris' || M.state === 'dolap0';
    if (live) {
      // Kareyi en çok 1/120 sn'lik eşit adımlara böl: 60, 90 ve 120 Hz ekranda titreme olmaz
      const T = dt * M.hiz, n = Math.max(1, Math.ceil(T * 120 - 0.01)), h = T / n;
      for (let i = 0; i < n; i++) { if (run) { inp.move = I.move; inp.tap = I.tap; inp.jump = I.jump; inp.hold = I.hold; inp.power = I.power; I.consume(); w.step(h, M.oto ? M.oto(w, h) : inp); } else w.step(h, bot(w, h)); }
      if (!run) { demoT += dt; if (demoT > 46 || w.phase !== 'oyun') demo(); }
    }
    V.render(M.paused ? 0 : dt, M.paused); if (M.bekle) U.hud(w, dt); if (run) { U.hud(w, dt); if (w.tut) lesson(dt); if (w.phase === 'bitti' && w.phaseT > 1.7 && !ending) { ending = true; cleared(); } if (w.phase === 'oldu') { endT += dt; if (w.phaseT > 1.9 && !ending) { ending = true; over(); } } }
    if (M.state === 'oyun' && w.run.hp === 1 && !M.paused && w.phase === 'oyun') { M.kalp = (M.kalp || 0) - dt; if (M.kalp <= 0) { M.kalp = 1.15; A.sfx('kalp'); } }
  }

  function pause(on) { if (M.state !== 'oyun' || M.bekle || M.paused === on || (M.w.phase === 'oldu' || M.w.phase === 'bitti')) return; M.paused = on; I.on = !on; I.clear(); if (on) { U.pause(M.w); U.show('durdu', true); A.stopLoops(); A.duck(0.35, 9999); } else { U.show(null); A.duck(1, 0); } }
  function apply(k) { const a = S.d.ayar; A.volume('sfx', a.ses ? 1 : 0); A.volume('mus', a.muzik ? 1 : 0); V.shakeOff = !a.sarsinti; document.body.classList.toggle('solak', !!a.solak); if (k) S.write(); }

  function wire() {
    U.on('btnBasla', () => startRun({ ders: !S.d.ders })); U.on('btnGunluk', () => startRun({ gunluk: true })); U.on('btnDevam', resume); U.on('btnTekrar', () => { if (M.state === 'zafer') { const f = M.sonra; M.sonra = null; M.state = 'kart'; f(); } else startRun({ gunluk: M.run && M.run.gunluk }); });
    U.on('btnKopya', () => { const r = M.run, t = 'Dişsiz Drakula\'da ' + (r.gunluk ? 'günün oyununda ' : '') + r.gece + '. geceye çıktım: ' + DD.U.fmt(r.skor) + ' kan, ' + r.ist.isirik + ' boyun' + (r.ist.kendi ? ', ' + r.ist.kendi + ' kere de kendi ensem' : '') + '. Sen kaç yaparsın?', b = $('btnKopya'), ok = () => { b.textContent = 'Kopyalandı'; }, no = () => { b.textContent = 'Kopyalanamadı'; }; try { navigator.clipboard.writeText(t).then(ok, no); } catch (e) { no(); } });
    $('tanisma').addEventListener('click', metOk); U.on('btnEv', goTitle); U.on('btnDur', () => pause(true)); U.on('btnSurdur', () => pause(false)); U.on('btnBastan', () => { if (M.w.tut) S.d.ders = true; startRun({ gunluk: M.run.gunluk }); }); U.on('btnCik', () => { goTitle(); });
    const shelf = () => { U.shelfAct = (t, id) => { const d = S.d; if (t === 'takim') { if (!d.takimlar[id]) { if (d.altin < D.TAKIM[id].fiyat) return A.sfx('olmaz'); d.altin -= D.TAKIM[id].fiyat; d.takimlar[id] = 1; A.sfx('kazan'); } else A.sfx('yakala'); d.takim = id; U.setTeeth(id); } else { const K = D.KALICI[id], lv = d.kalici[id] || 0; if (lv >= K.en || d.altin < K.fiyat[lv]) return A.sfx('olmaz'); d.altin -= K.fiyat[lv]; d.kalici[id] = lv + 1; A.sfx('al'); } S.write(); U.shelf(d, U.shelfAct); }; U.shelf(S.d, U.shelfAct); U.show('dolap', true); };
    U.on('btnDolap', shelf); U.on('btnDolapKapat', () => { U.title(S.d); U.show('giris'); }); U.on('btnAyar', () => U.show('ayar', true)); U.on('btnAyarKapat', () => { U.title(S.d); U.show('giris'); }); U.on('btnDersTekrar', () => startRun({ ders: true }));
    let sure = 0; U.on('btnSifirla', () => { const b = $('btnSifirla'); if (!sure) { sure = 1; b.textContent = 'Emin misin? Sil'; setTimeout(() => { sure = 0; b.textContent = 'Kaydı sil'; }, 3000); } else { sure = 0; S.reset(); U.setTeeth('dis'); b.textContent = 'Silindi'; } }); U.settings(S.d, apply);
  }
  function resume() { const y = S.d.yarim; if (!y) return startRun({}); M.run = JSON.parse(JSON.stringify(y.run)); U.setTeeth(M.run.takim); healCost = y.healCost || 80; picks = 1; rerolls = 0; if (y.asama) { U.inGame = false; world({ key: (M.run.sec && M.run.sec.key) || 'koy', run: DD.Sim.newRun({}), seed: 5, sessiz: true }); M.state = y.asama; V.title = false; A.music('harita'); if (y.asama === 'kart') showCards(0, false); else showMap(); } else planet(y.sel); }

  /* ---------- açılış ---------- */
  async function boot() {
    try {
      U.progress(12); S.onRemote = d => { apply(); U.settings(d, apply); if (M.state === 'giris') { U.title(d); U.setTeeth(d.takim); } if (U.open === 'dolap') U.shelf(d, U.shelfAct); }; S.load();
      if (document.fonts && document.fonts.load) await Promise.race([Promise.all(['40px Afis', '20px Yazi'].map(f => document.fonts.load(f, 'AğŞ1'))), new Promise(r => setTimeout(r, 3500))]); U.progress(45); await new Promise(r => setTimeout(r, 30));
      DD.Art.glyphs('$px Afis, serif', '$px Yazi, sans-serif'); if (!V.init($('tuval'))) { U.fail('Bu tarayıcıda WebGL kapalı görünüyor. Oyun için Chrome ya da Safari\'nin güncel sürümünü dene.'); return; }
      fit(); U.progress(85); await new Promise(r => setTimeout(r, 30)); U.init(); wire(); apply(); I.init($('sahne'), { dis: $('btnDis'), zip: $('btnZip'), genc: $('btnGenc') }); I.onFirst = () => A.unlock(); I.urgent = () => { const w = M.w; return w && (w.T.st === 'fly' && w.T.ttc < 0.3 || w.p.grace > 0 || (w.tut && w.tut.wait)); };
      goTitle(); U.progress(100); U.loaded(); lastT = performance.now(); requestAnimationFrame(frame);
    } catch (e) { console.error(e); U.fail('Oyun açılırken bir şey ters gitti: ' + e.message); }
  }
  let rs = 0; const onSize = () => { clearTimeout(rs); rs = setTimeout(fit, 60); }; window.addEventListener('resize', onSize); window.addEventListener('orientationchange', onSize);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(true); A.suspend(); S.push(); } else { A.resume(); lastT = performance.now(); } }); window.addEventListener('blur', () => pause(true)); window.addEventListener('pagehide', () => S.push());
  window.addEventListener('keydown', e => { if (M.bekle && (e.code === 'Space' || e.code === 'Enter')) { e.preventDefault(); metOk(); } else if (e.code === 'Escape' || e.code === 'KeyP') pause(!M.paused); });
  window.addEventListener('pointerdown', () => { A.unlock(); if (M.state === 'giris') A.prebake('menu'); }, { capture: true });
  boot();
})(window.DD = window.DD || {});
