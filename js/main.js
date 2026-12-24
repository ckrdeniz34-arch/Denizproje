/* Ana akış: açılış -> giriş -> gezegen -> takvim yaprağı -> tabela -> gezegen ... -> gazete */
(function (DD) {
  'use strict';
  const { clamp, RNG, hash, dayKey, fmt } = DD.U, D = DD.Data;
  const V = DD.View, U = DD.UI, I = DD.Input, A = DD.Audio, S = DD.Save;
  const $ = id => document.getElementById(id), copy = x => JSON.parse(JSON.stringify(x));

  // hiz ve oto yalnızca otomatik testler içindir
  const M = DD.Main = { state: 'yukle', w: null, run: null, paused: false, bekle: false, hiz: 1, oto: null };
  let bot = null, demoT = 0;                     // giriş ekranında arkada oynayan bot
  let ending = false;                            // gece kapanışı bir kez işlensin
  let picks = 1, rerolls = 0, second = 0;        // yaprak ekranı
  let tutMoved = 0, tutT = 0, seen = {};         // ders ve olay sayaçları
  let heartT = 0;

  /* ---------- ekran boyutu ve netlik ---------- */
  let quality = 1;
  function fit() {
    const w = Math.max(200, window.innerWidth), h = Math.max(200, window.innerHeight);
    const c = getComputedStyle($('giris')); V.ust = Math.max(0, parseFloat(c.paddingTop) - 18) || 0; V.alt = Math.max(0, parseFloat(c.paddingBottom) - 18) || 0; // çentik payı
    V.resize(w, h, clamp(Math.min(window.devicePixelRatio || 1, 2.6) * quality, 1, 2.6)); U.golge();
  }
  /* Telefon zorlanıyorsa çözünürlüğü sessizce düşür, akıcılık önce gelir. Önce kısa bir an en düşüğü dene:
     kare hızı artmıyorsa sebep çizim değildir (mesela güç tasarrufu 30 kareye kilitlemiştir), netliği geri ver, dinlen.
     Artıyorsa basamak basamak uygun netliği bul. */
  const perf = { sum: 0, n: 0, bad: 0, ref: 0, rest: 0, miss: 0, ok: false, wait: 90 };
  function watch(ms) {
    if (ms > 250) return;
    if (perf.wait > 0 || A.busy()) { perf.wait--; perf.sum = perf.n = 0; return; } // açılış ve müzik hazırlığı ölçüyü şaşırtmasın
    perf.sum += ms; if (++perf.n < 75) return;
    const avg = perf.sum / perf.n; perf.sum = 0; perf.n = 0;
    if (perf.ref) { perf.ok = avg < perf.ref * 0.9; perf.ref = 0; quality = perf.ok ? 0.8 : 1; if (!perf.ok) perf.rest = 40 * ++perf.miss; fit(); return; }
    if (perf.rest > 0) { perf.rest--; return; }
    if (avg <= 21.5) { perf.bad = 0; return; }
    if (++perf.bad < 2 || quality <= 0.5) return;
    perf.bad = 0; if (perf.ok) quality = Math.max(0.5, quality * 0.8); else { perf.ref = avg; quality = 0.5; } fit();
  }

  /* ---------- dünya ---------- */
  function world(o) { M.w = DD.Sim.create(o); V.silent = !!o.sessiz; V.setWorld(M.w); return M.w; }
  function demo() {
    const list = ['koy', 'sahil', 'lunapark', 'sehir', 'safari'], run = DD.Sim.newRun({ seed: Math.random() * 1e9 });
    run.gece = 2; run.hp = run.maxHp = 99;
    world({ key: M.first ? list[Math.floor(Math.random() * list.length)] : 'koy', run, seed: Math.random() * 1e9, sessiz: true });
    M.first = true; M.w.quota = 9999; bot = DD.Bot(0.9, Math.random() * 1e9); demoT = 0;
  }
  // Oyun içi kumandayı kapatıp menüye geç
  function toMenu(state) {
    M.state = state; M.paused = false; M.bekle = false; U.meet(null);
    I.on = false; I.clear(); U.inGame = false; U.hint(''); U.bannerOff(); A.stopLoops(); A.duck(1, 0); A.hurry(true);
  }
  function goTitle() {
    toMenu('giris'); V.title = true; M.run = null; U.hudReset(); U.setTeeth(S.d.takim); demo(); U.title(S.d); U.show('giris'); A.music('menu');
  }

  /* ---------- oyun turu ---------- */
  function startRun(o) {
    o = o || {}; const d = S.d, seed = o.gunluk ? hash('gunluk' + dayKey()) : (Math.random() * 4294967296) >>> 0;
    const run = M.run = DD.Sim.newRun({ takim: d.takim, kalici: d.kalici, seed, gunluk: o.gunluk });
    run.gun = dayKey(); run.no = Date.now(); d.toplam.oyun++;
    // köyü ezberleyen hep aynı yerden başlamasın
    let first = !o.ders && d.rekor.gece >= 4 ? RNG(seed).pick(['koy', 'sahil', 'sehir']) : 'koy';
    if (o.gunluk) { // herkese aynı gezegen, aynı diş, aynı yaprak
      const r = RNG(hash(seed + ':ilk')); run.takim = r.pick(Object.keys(D.TAKIM)); run.maxHp = run.hp = 3 + (D.TAKIM[run.takim].can || 0); run.kan = run.bar = run.yenile = run.macun = run.bedava = 0;
      run.kart[r.pick(Object.keys(D.KART).filter(k => D.KART[k].n < 3 && k !== 'tansiyon'))] = 1;
      first = r.pick(['koy', 'sahil', 'sehir', 'safari', 'kutup', 'lunapark']);
    }
    planet({ key: first, ek: [] }, o.ders);
  }

  function planet(sel, ders) {
    const run = M.run, boss = D.GEZEGEN[sel.key].boss;
    run.sec = sel; bot = null; picks = 1; rerolls = second = 0; ending = false; tutMoved = tutT = 0; seen = {};
    S.d.yarim = ders ? null : { run: copy(run), sel }; S.write();
    if (boss && run.hp < run.maxHp) run.hp++; // belanın kapısında bir can ikram
    toMenu('oyun'); perf.wait = 60;
    const w = world({ key: sel.key, ek: sel.ek, run, tut: ders, seed: hash(run.seed + ':' + run.gece + ':' + sel.key), kolay: boss ? Math.min(3, S.d.yenik[boss] || 0) : 0 }), B = w.boss;
    V.title = false; U.setTeeth(run.takim); $('tuslar').classList.toggle('ders', !!ders); U.inGame = true; U.hudReset(); U.show(null); I.on = true;
    A.music(B ? 'boss' : 'oyun'); A.intensity(1); if (B) A.sfx('toka');
    if (ders) { A.hurry(false); return; }
    const intro = () => {
      if (B) U.banner(D.BOSS[B.tip].ad, D.BOSS[B.tip].unvan, 3);
      else if (run.gunluk && run.gece === 1) U.banner('Günün oyunu', 'Bugün herkese aynı yol: ' + D.TAKIM[run.takim].ad + ' ve ' + D.KART[Object.keys(run.kart)[0]].ad + '.', 3.4);
      else U.banner(w.ad, run.gece + '. gece', 2);
    };
    // İlk kez karşılaşılacak yüzler: oyun beklesin, okunsun
    const known = S.d.tanis, here = k => w.G.tehdit[k] || w.G.dost[k] || w.engel.some(e => e.tip === k) || w.people.some(q => q.tip === k);
    const who = B ? (S.d.album['b_' + B.tip] ? [] : ['b_' + B.tip])
      : Object.keys(D.TANIS).filter(k => !known[k] && k[1] !== '_' && here(k) && !(run.gece < 2 && (k === 'hasta' || k === 'turist'))).slice(0, 2);
    if (!who.length) { A.hurry(false); return intro(); }
    who.forEach(k => { known[k] = 1; }); M.bekle = true; M.sonra = intro; metT = performance.now(); I.on = false; U.meet(who);
  }
  let metT = 0;
  function metOk() {
    if (!M.bekle || performance.now() - metT < 450) return; // okumadan geçilmesin
    M.bekle = false; U.meet(null); A.hurry(false); I.clear(); I.on = true; A.sfx('sec');
    const f = M.sonra; M.sonra = null; if (f) f();
  }

  // Gece sayısına göre önümüze çıkan güzergâhlar
  const MIN = { koy: 1, sahil: 2, sehir: 2, bostan: 3, safari: 3, kutup: 3, klinik: 5, lunapark: 5 };
  function routes(run) {
    const g = run.gece, r = RNG(hash(run.seed + ':yol:' + g)), last = run.sec && run.sec.key;
    if (g % 4 === 0) return [{ key: ['b_helsing', 'b_basdisci', 'b_peri'][(g / 4 - 1) % 3], ek: [] }];
    const pool = r.shuffle(D.SECILEBILIR.filter(k => MIN[k] <= g && k !== last)).slice(0, g < 3 ? 2 : 3);
    const eks = r.shuffle(Object.keys(D.EK).filter(k => !(k === 'cift' && g < 5) && !(k === 'av' && g < 3)));
    return pool.map((key, i) => {
      if (g < 2 || r() >= 0.72) return { key, ek: [] };
      const ek = [eks[i]]; if (g > 6 && r() < 0.35 && eks[i + 3]) ek.push(eks[i + 3]);
      return { key, ek };
    });
  }
  function offers(run, k) {
    const g = run.gece, r = RNG(hash(run.seed + ':kart:' + g + ':' + k)), good = g > 1 && (g - 1) % 4 === 0, out = [];
    const pool = Object.keys(D.KART).filter(id => (run.kart[id] || 0) < D.KART[id].en && !(id === 'gecir' && run.takim === 'dism'));
    const weight = id => [0, good ? 2 : 6, 3 + g * 0.12, 1 + g * 0.1][D.KART[id].n];
    // ilk gecelerde gözle görülür bir diş kartı denk gelsin
    if (g <= 2 && !k && r() < 0.8) { const id = r.pick(['tel', 'sut', 'kopek']); if (!run.kart[id]) { out.push(id); pool.splice(pool.indexOf(id), 1); } }
    while (out.length < 3 && pool.length) { const id = r.weighted(pool.map(x => [x, weight(x)])); pool.splice(pool.indexOf(id), 1); out.push(id); }
    // belanın ödülünde en az bir iyi yaprak olsun
    if (good && out.length && !out.some(id => D.KART[id].n > 1)) { const best = pool.filter(id => D.KART[id].n > 1); if (best.length) out[0] = r.pick(best); }
    return out;
  }

  /* ---------- gece bitti ---------- */
  function cleared() {
    const run = M.run, w = M.w, boss = w.G.boss; toMenu('kart'); A.music('harita');
    if (boss) { S.d.yenik[boss] = 0; if (run.hp < run.maxHp) run.hp++; }
    let faiz = 0; if (run.kart.tirnak) { faiz = Math.min(40 * run.kart.tirnak, Math.round(run.kan * 0.2 * run.kart.tirnak)); run.kan += faiz; }
    if (w.tut) S.d.ders = true;
    mergeAlbum(); run.gece++; run.yenile = run.bedava || 0;
    // sonsuz gece: iki gecede bir can yeri eksilir, yoksa iyi oyuncu hiç bitiremez
    const aged = run.gece > 13 && run.gece % 2 === 0 && run.maxHp > 1; if (aged) { run.maxHp--; run.hp = Math.min(run.hp, run.maxHp); }
    S.d.yarim = { run: copy(run), asama: 'kart' }; S.write();
    const next = () => { M.state = 'kart'; showCards(aged ? 'Yaş ilerliyor: 1 can yerin eksildi.' : run.gece === 13 ? 'Sonsuz gece: güneş hızlanır, dede yaşlanır.' : faiz ? 'Faiz işledi: +' + faiz + ' kan.' : '', !!boss); };
    if (run.gece === 13) win(next); else next();
  }
  // Rekor ve günün skoru: zaferde, oyun sonunda ve yarım oyun bırakılınca
  function best(run, g) {
    const d = S.d, rec = d.rekor;
    rec.gece = Math.max(rec.gece, g); rec.skor = Math.max(rec.skor, run.skor); rec.seri = Math.max(rec.seri, run.ist.seri);
    if (run.gunluk) d.gunluk = { gun: run.gun, skor: Math.max(d.gunluk.gun === run.gun ? d.gunluk.skor : 0, run.skor) };
  }
  const earn = run => Math.round(run.gece * 2 + Math.sqrt(run.skor) * 0.55 + run.ist.gezegen);

  function win(then) {
    const run = M.run, i = run.ist; M.state = 'zafer'; M.sonra = then; S.d.toplam.zafer++; S.d.altin += 40; best(run, 12); S.write(); A.sfx('kazan');
    U.over({
      zafer: true, gece: 12, skor: run.skor, seri: i.seri, isirik: i.isirik, rekor: {}, manset: 'SON DAKİKA: Drakula gerçek dişlerine kavuştu, beğenmedi',
      laf: 'Diş Perisi pes etti, dişleri geri verdi. Dede taktı, sıktı, çıkardı: "Protez daha rahatmış."',
      yorum: [['', 2, 'Diş Perisi', 'Altı yüz yıllık dişler geri verildi. Teşekkür bile etmedi.'], ['', 5, 'Güneş', 'Çok sevindim! Kutlamak için sarılalım mı?']],
    });
    U.show('bitti', true);
  }

  function showCards(note, boss) {
    const run = M.run, list = offers(run, rerolls + second), empty = !list.length, again = () => showCards('', boss);
    // fiyatlar kazançla birlikte büyür: her molada bir şeyden vazgeçmek gereksin
    const g = run.gece, cost = 10 + g * 2 + rerolls * 10, free = run.yenile > 0, twoCost = 120 + g * 45, healCost = 60 + g * 20 + (run.sifa || 0) * 50;
    const have = 'Elinde ' + fmt(run.kan) + ' kan, ' + run.hp + '/' + run.maxHp + ' can var.';
    U.cards({
      run, list,
      baslik: empty ? 'Takvimde yaprak kalmadı' : picks > 1 ? 'İki yaprak kopar' : boss ? 'Bela savuldu!' : 'Bir yaprak kopar',
      alt: (note || (empty ? 'Hepsi sende.' : boss ? 'Ödülün daha iyi yapraklar ve 1 can.' : 'Ne yazıyorsa o olur.')) + '\n' + have,
      onPick: id => {
        run.kart[id] = (run.kart[id] || 0) + 1; if (id === 'tansiyon') { run.maxHp++; run.hp++; }
        if (--picks > 0) { second = 7; again(); } else showMap();
      },
      foot: [
        empty ? { t: 'Yola devam', b: 'hadi', fn: () => { picks = 1; showMap(); } } : { t: 'Yenile', b: free ? 'bedava' : cost + ' kan', off: !free && run.kan < cost, fn: () => { if (free) run.yenile--; else run.kan -= cost; rerolls++; A.sfx('kart'); again(); } },
        { t: '1 can doldur', b: run.hp >= run.maxHp ? 'canın tam' : healCost + ' kan', off: run.kan < healCost || run.hp >= run.maxHp, fn: () => { run.kan -= healCost; run.hp++; run.sifa = (run.sifa || 0) + 1; A.sfx('can'); again(); } },
        !empty && picks < 2 && !run.cift ? { t: 'İki yaprak', b: twoCost + ' kan', off: run.kan < twoCost, fn: () => { run.kan -= twoCost; picks = 2; run.cift = 1; A.sfx('al'); again(); } } : null,
      ].filter(Boolean),
    });
    U.show('kartlar', true);
  }
  function showMap() {
    const run = M.run; run.cift = 0; M.state = 'harita'; S.d.yarim = { run: copy(run), asama: 'harita' }; S.write();
    const list = routes(run), only = list[0].key[1] === '_';
    A.prebake(only ? 'boss' : 'genc');
    U.map({
      list, ipucu: D.IPUCU[(run.gece + run.seed) % D.IPUCU.length],
      alt: run.gece + '. gece. ' + (only ? 'Başka yol yok.' : run.hp + ' can, ' + fmt(run.kan) + ' kan.'),
      onPick: s => { A.sfx('roket'); planet(s); },
    });
    U.show('harita', true);
  }
  function mergeAlbum() {
    const run = M.run, t = run.ist.tur, a = S.d.album; Object.keys(t).forEach(k => { a[k] = (a[k] || 0) + t[k]; });
    run.ist.tur = {}; run.gor = Object.assign(run.gor || {}, t);
  }

  /* ---------- oyun sonu: gazete ---------- */
  function over() {
    const run = M.run, w = M.w, d = S.d, i = run.ist, g = run.gece, rec = d.rekor; toMenu('bitti'); A.music('menu'); mergeAlbum();
    if (w.G.boss && !run.gunluk) d.yenik[w.G.boss] = (d.yenik[w.G.boss] || 0) + 1;
    const rekor = { gece: g > rec.gece, skor: run.skor > rec.skor, seri: i.seri > rec.seri }; best(run, g);
    ['isirik', 'vole', 'kendi'].forEach(k => { d.toplam[k] += i[k]; }); d.toplam.sure += Math.round(i.sure);
    const altin = earn(run); d.altin += altin; S.done(run); d.yarim = null; S.write();

    // yorumlar: biri yaşanandan, biri genelden
    const gor = run.gor || {}, extra = { kendi: i.kendi, yandi: w.cause === 'gunes', dolmus: run.dolmus, terlik: run.terlikYedi, halay: run.halay };
    const did = k => k in extra ? !!extra[k] : gor[k] > 0, any = a => a[Math.floor(Math.random() * a.length)];
    const special = D.YORUM.filter(y => y[0] && did(y[0])), yorum = [any(D.YORUM.filter(y => !y[0]))]; if (special.length) yorum.unshift(any(special));
    // sıradaki hedef: önce diş takımı, sonra destek
    const goal = Object.keys(D.TAKIM).filter(k => !d.takimlar[k]).map(k => [D.TAKIM[k].ad, D.TAKIM[k].fiyat])
      .concat(Object.keys(D.KALICI).filter(k => (d.kalici[k] || 0) < D.KALICI[k].en).map(k => [D.KALICI[k].ad, D.KALICI[k].fiyat[d.kalici[k] || 0]]))[0];
    let manset = ''; D.MANSET.forEach(m => { if (g >= m[0]) manset = m[1]; });
    U.over({ gece: g, skor: run.skor, seri: i.seri, isirik: i.isirik, rekor, manset, laf: D.SON[w.cause] || 'Yaş kemale erdi.', yorum, altin, hedef: goal ? { ad: goal[0], kalan: Math.max(0, goal[1] - d.altin), oran: clamp(d.altin / goal[1], 0, 1) } : null });
    U.show('bitti', true); A.sfx('bitti');
  }

  /* ---------- ders: ilk gece ---------- */
  function lesson(dt) {
    const w = M.w, t = w.tut, T = w.T; tutT += dt;
    const next = () => { t.step++; tutT = 0; seen = {}; A.sfx('sec'); };
    if (T.st === 'ground' && T.gt > 0.7 && t.step > 1 && t.step < 8) { tutT -= dt; U.hint('Diş yere düştü. Sana geliyor, sen de ona yürü.'); return; }
    switch (t.step) {
      case 0: U.hint('Parmağını sağa sola sürükle, Drakula yürüsün.'); tutMoved += Math.abs(I.move) * dt; if (tutMoved > 0.55) next(); break;
      case 1: U.hint('Şimdi ekrana dokun, takma dişi fırlat.'); if (T.st === 'fly') next(); break;
      case 2:
        U.hint('Diş gezegeni dolanıp arkandan gelecek...'); if (t.wait) { next(); break; }
        t.arm = true; if (T.st === 'mouth') { t.step = 1; t.arm = false; } break;
      case 3: if (t.wait) U.hint('DOKUN!', true); else { U.hint('Vole! Diş hızlandı, artık her ısırık 2 kat kan.'); if (tutT > 2) next(); } break;
      case 4: U.hint(T.st === 'mouth' ? 'Yine fırlat. Halka daralınca vur!' : 'Halka daralınca yine dokun. ' + (t.vole > 1 ? 'Bir' : 'İki') + ' vole daha!'); if (t.vole >= 3 || tutT > 26) next(); break;
      case 5: U.hint(T.st === 'mouth' && w.p.grace <= 0 && !seen.banka ? 'Dişi bir kez daha fırlat, sonra hiç dokunma.' : 'Şimdi dokunma: dişi yakala, biriken kan senin olsun.'); if ((seen.banka && tutT > 2.4) || tutT > 14) next(); break;
      case 6: U.hint('Parmağını hızla yukarı kaydır ya da sarı ok düğmesine bas: zıpla.'); if (seen.zipla || tutT > 16) next(); break;
      case 7: U.hint('Güneş seni çok seviyor ama sarılınca yakıyor. Hep karanlık tarafta kal.'); if (tutT > 5) { next(); w.quota = Math.max(w.quota, w.bites + 5); } break;
      case 8: U.hint('Ortadaki sayı kadar boyun daha ısır, tabut insin.'); if (w.phase === 'tabut') { t.step = 9; tutT = 0; } break;
      case 9: U.hint(w.coffin && w.coffin.land ? 'Sarı okları izle, tabuta gir!' : ''); break;
    }
    if (t.step < 8 && w.bites >= w.quota - 1) w.quota = w.bites + 2; // dersler bitmeden sayaç sıfırlanmasın
  }

  /* ---------- olaylar: titreşim, müzik, ilk açıklamalar ---------- */
  const buzz = p => { if (S.d.ayar.titresim && navigator.vibrate) { try { navigator.vibrate(p); } catch (e) { /* izin yok */ } } };
  V.onEvent = e => {
    if (V.silent) return;
    seen[e.e] = (seen[e.e] || 0) + 1; const w = M.w, run = M.run, base = () => w.boss ? 'boss' : w.halay ? 'dugun' : 'oyun';
    switch (e.e) {
      case 'vole': buzz(e.q === 2 ? 22 : 11); A.intensity(1 + Math.min(3, (e.lv || 0) * 0.55)); break;
      case 'isir': buzz(8); break;
      case 'hasar': buzz([30, 40, 50]); break;
      case 'kendi': buzz([12, 30, 12]); A.intensity(1); break;
      case 'banka': if (w.phase === 'oyun') A.intensity(1.2); break;
      case 'genc': A.music('genc', true); buzz(60); S.d.genc = 1; U.bannerOff(); break;
      case 'yasli': A.music(base(), true); break;
      case 'dolmus': run.dolmus = 1; break;
      case 'terlikYedi': run.terlikYedi = 1; buzz(30); break;
      case 'halay': A.music('dugun'); run.halay = 1; U.banner('Halay ekibi geldi!', 'Altısını da ısırırsan bonus kan. Tek tur yetmez, vole vur.', 3.4); break;
      case 'halayBitti': if (w.p.young <= 0 && w.phase !== 'bitti') A.music('oyun'); break;
      case 'tabut': A.intensity(4); U.banner('Tabut geliyor!', 'Güneş uyandı, tabuta koş! Yolda her ısırık iki kat kan.', 2.6); break;
      case 'bossOldu': A.music('oyun', true); break;
      case 'girdi': A.music('sus', true); U.hint(''); break;
      case 'oldu': A.music('sus', true); A.stopLoops(); break;
      case 'doydu': if (!S.d.doydu && !w.tut) { S.d.doydu = 1; U.banner('Diş doydu!', w.m.cap + ' boyundan sonra ağzı dolar. Yakala ya da vole vur, boşalsın.', 4.2); } break;
      case 'barDolu': if (!S.d.genc) U.banner('Delikanlı barı doldu!', 'Güneş gözlüklü düğmeye bas, ' + w.m.young + ' saniye gençleş.', 3); break;
    }
  };

  /* ---------- döngü ---------- */
  let lastT = 0; const inp = { move: 0, tap: false, jump: false, hold: false, power: false };
  function frame(ts) {
    requestAnimationFrame(frame);
    let dt = (ts - lastT) / 1000; lastT = ts; if (!(dt > 0)) dt = 1 / 60; watch(dt * 1000); dt = Math.min(dt, 0.066);
    const w = M.w; if (!w) return;
    if (V.lost()) pause(true); // ekran kartı bağlamı düştüyse kör oynatma
    const play = M.state === 'oyun' && !M.paused && !M.bekle;
    if (play || (M.state === 'giris' && !V.lost())) {
      // Kareyi en çok 1/120 sn'lik eşit adımlara böl: 60, 90 ve 120 Hz ekranda titreme olmaz
      const T = dt * M.hiz, n = Math.max(1, Math.ceil(T * 120 - 0.01)), h = T / n;
      for (let i = 0; i < n; i++) {
        if (!play) { w.step(h, bot(w, h)); continue; }
        inp.move = I.move; inp.tap = I.tap; inp.jump = I.jump; inp.hold = I.hold; inp.power = I.power; I.consume();
        w.step(h, M.oto ? M.oto(w, h) : inp);
      }
      if (!play) { demoT += dt; if (demoT > 46 || w.phase !== 'oyun') demo(); }
    }
    V.render(M.paused ? 0 : dt, M.paused || M.bekle);
    if (M.state !== 'oyun' || M.paused) return;
    U.hud(M.w); if (!play) return;
    if (w.tut) lesson(dt);
    if (w.run.hp === 1 && w.phase === 'oyun') { heartT -= dt; if (heartT <= 0) { heartT = 1.15; A.sfx('kalp'); } }
    if (ending) return;
    if (w.phase === 'bitti' && w.phaseT > 1.7) { ending = true; cleared(); } else if (w.phase === 'oldu' && w.phaseT > 1.9) { ending = true; over(); }
  }

  function pause(on) {
    if (M.state !== 'oyun' || M.bekle || M.paused === on || M.w.phase === 'oldu' || M.w.phase === 'bitti') return;
    if (!on && V.lost()) return;
    M.paused = on; I.on = !on; I.clear();
    if (on) { U.pause(M.w); U.show('durdu', true); A.stopLoops(); A.duck(0.35, 9999); } else { U.show(null); A.duck(1, 0); }
  }
  function apply(k) {
    const a = S.d.ayar; A.volume('sfx', a.ses ? 1 : 0); A.volume('mus', a.muzik ? 1 : 0); V.shakeOff = !a.sarsinti; document.body.classList.toggle('solak', !!a.solak); if (M.paused) A.duck(0.35, 9999); if (k) S.write();
  }

  /* ---------- düğmeler ---------- */
  // Yarım bir oyunu silecek düğme önce sorar, ikinci dokunuşta yapar
  function askFirst(id, fn) {
    let until = 0;
    U.on(id, () => {
      const b = $(id), label = b.querySelector('span:last-child') || b, y = M.run || (S.d.yarim && S.d.yarim.run);
      if (y && y.gece > 1 && performance.now() > until) {
        const old = label.textContent; until = performance.now() + 3200; label.textContent = y.gece + '. gece silinsin mi?';
        setTimeout(() => { until = 0; if (/silinsin mi/.test(label.textContent)) label.textContent = old; }, 3200); return;
      }
      until = 0; if (y && y.gece > 1) { best(y, y.gece); S.d.altin += earn(y); S.done(y); } fn(); // bırakılan oyunun emeği boşa gitmesin
    });
  }
  function buy(kind, id) {
    const d = S.d;
    if (kind === 'takim') {
      if (!d.takimlar[id]) { if (d.altin < D.TAKIM[id].fiyat) return A.sfx('olmaz'); d.altin -= D.TAKIM[id].fiyat; d.takimlar[id] = 1; A.sfx('kazan'); } else A.sfx('yakala');
      d.takim = id; U.setTeeth(id);
    } else {
      const K = D.KALICI[id], lv = d.kalici[id] || 0; if (lv >= K.en || d.altin < K.fiyat[lv]) return A.sfx('olmaz');
      d.altin -= K.fiyat[lv]; d.kalici[id] = lv + 1; A.sfx('al');
    }
    S.write(); U.shelf(d, buy);
  }
  function wire() {
    const home = () => { U.title(S.d); U.show('giris'); };
    U.on('btnBasla', () => { const y = S.d.yarim; if (y && y.run.gece > 1) resume(); else startRun({ ders: !S.d.ders }); });
    askFirst('btnYeni', () => startRun({ ders: !S.d.ders }));
    askFirst('btnGunluk', () => startRun(S.d.ders ? { gunluk: true } : { ders: true })); // hiç bilmeyen önce dersi görsün
    askFirst('btnDersTekrar', () => startRun({ ders: true }));
    askFirst('btnBastan', () => { if (M.w.tut) S.d.ders = true; startRun({ gunluk: M.run.gunluk }); });
    U.on('btnTekrar', () => { if (M.state === 'zafer') { const f = M.sonra; M.sonra = null; f(); } else startRun({ gunluk: M.run && M.run.gunluk }); });
    U.on('btnEv', goTitle); U.on('btnCik', goTitle); U.on('btnSurdur', () => pause(false));
    U.on('btnDur', () => pause(true)); $('btnDur').addEventListener('pointerdown', () => pause(true)); // öbür parmak ekrandayken de çalışsın
    $('tanisma').addEventListener('click', metOk);
    U.on('btnKopya', () => {
      const r = M.run, b = $('btnKopya'), say = t => { b.textContent = t; };
      const t = 'Dişsiz Drakula\'da ' + (r.gunluk ? 'günün oyununda ' : '') + r.gece + '. geceye çıktım: ' + fmt(r.skor) + ' kan, ' + r.ist.isirik + ' boyun' + (r.ist.kendi ? ', ' + r.ist.kendi + ' kere de kendi ensem' : '') + '. Sen kaç yaparsın?';
      try { navigator.clipboard.writeText(t).then(() => say('Kopyalandı'), () => say('Kopyalanamadı')); } catch (e) { say('Kopyalanamadı'); }
    });
    U.on('btnDolap', () => { U.shelf(S.d, buy); U.show('dolap', true); }); U.on('btnDolapKapat', home);
    U.on('btnAyar', () => U.show('ayar', true)); U.on('btnAyarKapat', home);
    let sure = 0;
    U.on('btnSifirla', () => {
      const b = $('btnSifirla'); if (!sure) { sure = 1; b.textContent = 'Emin misin? Sil'; setTimeout(() => { if (sure) { sure = 0; b.textContent = 'Kaydı sil'; } }, 3200); return; }
      sure = 0; S.reset(); U.setTeeth('dis'); b.textContent = 'Silindi'; setTimeout(() => { b.textContent = 'Kaydı sil'; }, 2500);
    });
    U.settings(S.d, apply);
  }
  function resume() {
    const y = S.d.yarim; if (!y) return startRun({});
    M.run = copy(y.run); picks = 1; rerolls = second = 0; if (!y.asama) return planet(y.sel);
    toMenu(y.asama); U.setTeeth(M.run.takim); world({ key: (M.run.sec && M.run.sec.key) || 'koy', run: DD.Sim.newRun({}), seed: 5, sessiz: true }); V.title = false; A.music('harita');
    if (y.asama === 'kart') showCards('', false); else showMap();
  }

  /* ---------- açılış ---------- */
  const wait = ms => new Promise(r => setTimeout(r, ms));
  async function boot() {
    try {
      U.progress(12);
      S.onRemote = d => {
        apply(); U.settings(d, apply); if (/^(oyun|kart|harita)$/.test(M.state) && d.yarim && d.yarim.run.gece > M.run.gece) goTitle(); // geç gelen, daha ileri yarım oyunu yeni oyun silmesin
        if (M.state === 'giris') { U.title(d); U.setTeeth(d.takim); } if (U.open === 'dolap') U.shelf(d, buy);
      };
      S.load();
      // yazı tipi gelmezse de oyun açılsın
      const faces = []; if (document.fonts && document.fonts.forEach) document.fonts.forEach(f => { faces.push(f.load().catch(() => {})); });
      if (faces.length) await Promise.race([Promise.all(faces), wait(3500)]);
      U.progress(45); await wait(30);
      DD.Art.glyphs('$px Afis, serif', '$px Yazi, sans-serif');
      if (!V.init($('tuval'))) { U.fail('Bu tarayıcıda WebGL kapalı görünüyor. Oyun için Chrome ya da Safari\'nin güncel sürümünü dene.'); return; }
      fit(); U.progress(85); await wait(30); U.init(); wire(); apply();
      I.init($('sahne'), { dis: $('btnDis'), zip: $('btnZip'), genc: $('btnGenc') }); I.onFirst = () => A.unlock();
      // diş tam dönerken ekrana değen parmak bekletilmeden vuruş sayılır
      I.urgent = () => { const w = M.w; return !!w && ((w.T.st === 'fly' && w.T.ttc < DD.Sim.K.early * w.m.win) || w.p.grace > 0 || !!(w.tut && w.tut.wait)); };
      if (window.claude && window.claude.use) await Promise.race([S.hazir, wait(1500)]); // hesaptaki kayıt yetişirse girişte hazır olsun
      goTitle(); U.progress(100); U.loaded(); lastT = performance.now(); requestAnimationFrame(frame);
      setTimeout(() => { A.prebake('oyun'); A.prebake('menu'); }, 500); // müzik, daha kimse dokunmadan arkada hazırlanır
    } catch (e) { console.error(e); U.fail('Oyun açılırken bir şey ters gitti: ' + e.message); }
  }

  let rs = 0; const onSize = () => { clearTimeout(rs); rs = setTimeout(fit, 60); };
  window.addEventListener('resize', onSize); window.addEventListener('orientationchange', onSize);
  document.addEventListener('visibilitychange', () => { if (document.hidden) { pause(true); A.suspend(); S.push(); } else { A.resume(); lastT = performance.now(); } });
  window.addEventListener('blur', () => pause(true)); window.addEventListener('pagehide', () => S.push());
  window.addEventListener('keydown', e => {
    if (M.bekle && (e.code === 'Space' || e.code === 'Enter')) { e.preventDefault(); metOk(); } else if (e.code === 'Escape' || e.code === 'KeyP') pause(!M.paused);
  });
  window.addEventListener('pointerdown', () => A.unlock(), { capture: true });
  boot();
})(window.DD = window.DD || {});
