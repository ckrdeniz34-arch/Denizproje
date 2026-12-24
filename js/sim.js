/* Oyun kuralları ve fizik. Ekrandan, sesten habersiz: girdi alır, dünyayı ilerletir, olay üretir.
   Node'da da çalışır; denge testleri botlarla buradan yapılır.

   Dünya bir çember: konum = açı (a) + yerden yükseklik (h). Fırlatılan her şey yörüngeye girer. */
(function (root) {
  'use strict';
  const DD = root.DD, { TAU, clamp, wrap, angDiff, RNG, sign } = DD.U, D = DD.Data;

  const MOUTH = 28;                      // ağız ve boyunların yerden yüksekliği
  const K = {
    g: 680, jump: 276, glide: 0.24, glideMax: -58, run: 156, acc: 1700, dec: 2100, ice: 300,
    v0: 440, vStep: 0.105, vMax: 2.15,    // dişin hızı; her vole vStep kadar ekler
    perfect: 0.078, good: 0.155, early: 0.24, late: 0.115, recover: 0.42, // vole zamanlaması (sn)
    catchH: 27, armed: 0.55,             // yakalama yükseklik payı; fırlattıktan sonra dönüşün sayılması için açı
    burn: 0.86, cool: 1.5, inv: 1.5,
    young: 7, youngV: 1.75, gauge: 1 / 26,
    multMax: 12, loops: 2.7,
  };

  /* Kartlardan ve diş takımından çıkan katsayılar */
  function mods(run) {
    const k = id => run.kart[id] || 0, s = D.TAKIM[run.takim] || D.TAKIM.dis;
    return {
      k, volInc: 1 + k('bile'), homing: k('kopek') > 0, pierce: k('gecir') > 0, armorBreak: k('gecir') > 0 || !!s.zirhDel, ghost: !!s.hayalet,
      speed: 1, tv: s.hiz || 1, reach: s.menzil || 1, power: s.guc || 1, win: s.vole || 1,
      kan: (s.kan || 1) * (1 + 0.35 * k('kaplama')), burn: Math.pow(0.55, k('krem')),
      cap: 4 + 2 * k('doymaz') + (s.mide || 0), gauge: 1 + 0.3 * k('delikan'), young: K.young + 3 * k('delikan') + (run.macun ? 2 : 0), slow: k('soguk') ? (k('soguk') > 1 ? 0.45 : 0.62) : 1,
    };
  }

  function newRun(opt) {
    opt = opt || {};
    const kal = opt.kalici || {}, s = D.TAKIM[opt.takim] || D.TAKIM.dis, max = 3 + (kal.kalp || 0) + (s.can || 0);
    return { hp: max, maxHp: max, kan: 60 * (kal.kan || 0), macun: kal.bar ? 1 : 0, bedava: kal.kart || 0, skor: 0, bar: kal.bar ? 0.5 : 0, kart: {}, takim: opt.takim || 'dis', gece: 1, seed: (opt.seed || 1) >>> 0, yenile: kal.kart || 0, gunluk: !!opt.gunluk, ist: { isirik: 0, seri: 0, vole: 0, tam: 0, kendi: 0, tur: {}, sure: 0, gezegen: 0, enCok: 0 } };
  }

  /* o: {key, ek:[...], run, seed, tut, kolay}  kolay: aynı belaya üst üste yenilene sessiz torpil */
  function create(o) {
    const G = D.GEZEGEN[o.key], tema = D.THEMES[G.tema], run = o.run, n = run.gece, rnd = RNG(o.seed || 1), m = mods(run);
    const eks = (o.ek || []).map(k => D.EK[k]).filter(Boolean);
    const R = G.r, ev = [];
    const w = {
      R, G, tema, key: o.key, run, m, rnd, ev, t: 0, phase: 'oyun', phaseT: 0, stop: 0, ts: 1,
      suns: [{ a: Math.PI / 2 }], sunW: 0, boost: 0, sunK: 1, sunDir: 1,
      p: { a: -Math.PI / 2, h: 0, v: 0, vh: 0, face: 1, ground: true, inv: 0, burn: 0, lit: false, stun: 0, stink: 0, rage: 0, young: 0, dash: 0, swing: 0, rec: 0, queue: 0, queueT: 0, grace: 0, still: 0, jbuf: 0, gliding: false, sikUsed: false, combo: 0 },
      T: { st: 'mouth', a: 0, h: 0, vh: 0, dir: 1, v: 0, lv: 0, trav: 0, ttc: 9, latch: 0, by: null, gt: 0, hits: new Map(), wander: 0, cd: 0, eat: 0, full: false, air: 0, guard: 0 },
      minis: [], moons: [], people: [], shots: [], clouds: [], ropes: [], cones: [], yapi: [], engel: [], occ: [], coins: [],
      bus: { a: rnd() * TAU, h: 86, dir: 1, v: 62, next: 1.2, cd: 0, shake: 0, drop: 0 }, fairy: null, boss: null, coffin: null,
      quota: 0, bites: 0, pot: 0, mult: 1, chain: 0, kanK: 1, nid: 1, slip: 0, crow: 0, sutN: 0, kanalG: 0, shoeT: 5, mizah: 0,
      tut: o.tut ? { step: 0, wait: null, vole: 0 } : null, ice: !!tema.buz, cause: '',
    };
    const say = (e, a) => { const x = a || {}; x.e = e; ev.push(x); };
    w.ad = G.ad;
    eks.forEach(e => { if (e.kan) w.kanK *= e.kan; });
    if (G.odul && G.odul.kan) w.kanK *= G.odul.kan;

    /* --- güneş --- */
    // bir tam tur kaç saniye. Final bittikten sonra güneş her gece hızlanır, daha çok yakar, gençleşmek de zorlaşır
    const son = Math.max(0, n - 12), revol = Math.max(6, (62 - Math.min(n, 12) * 2.1) * Math.pow(0.94, son)); m.burn *= 1 + 0.04 * son; m.gauge /= 1 + 0.06 * son;
    let sunMul = G.sun || 1; eks.forEach(e => { if (e.sun) sunMul *= e.sun; });
    w.sunDir = rnd.sign(); w.sunW = TAU / revol * sunMul; w.sunV = w.sunDir * w.sunW; w.sunSee = 0; w.mud = 0; w.mudT = 6;
    const cift = eks.find(e => e.cift); if (cift) w.suns.push({ a: w.suns[0].a, off: cift.cift });
    if (cift) { w.suns[0].off = -cift.cift / 2; w.suns[1].off = cift.cift / 2; } else w.suns[0].off = 0;
    w.sunA = Math.PI / 2;
    const setSuns = () => { for (const s of w.suns) s.a = wrap(w.sunA + s.off); };
    setSuns();

    /* --- yapılar --- */
    { const list = tema.yapi, cnt = list.length, start = rnd() * TAU;
      for (let i = 0; i < cnt; i++) { const y = D.YAPI[list[i]]; w.yapi.push({ tip: list[i], a: wrap(start + (i + rnd.range(-0.16, 0.16)) / cnt * TAU), H: y[0], w: y[1], isik: !!y[2], flip: rnd() < 0.5 ? -1 : 1, ph: rnd() * 9 }); }
      if (tema.engel) for (let i = 0; i < 4; i++) w.engel.push({ tip: tema.engel, a: wrap(start + 0.5 + i / 4 * TAU + rnd.range(-0.2, 0.2)), cd: 0 }); }

    /* --- hedef ve kalabalık --- */
    const boss = G.boss;
    w.quota = boss ? 0 : Math.round(o.tut ? 6 : 23 + Math.min(n, 16) * 3);
    let popMul = G.dolmus || 1; eks.forEach(e => { if (e.dolmus) popMul *= e.dolmus; });
    w.pop = o.tut ? 5 : Math.min(13, Math.round((boss ? 4 : 6 + n * 0.45) * (popMul > 1 ? 1.25 : 1)));
    w.threatMax = o.tut ? 0 : boss ? 1 : Math.min(10, 1 + Math.floor(n * 0.5));
    w.threatP = o.tut ? 0 : Math.min(0.6, 0.12 + n * 0.045);
    w.spawnT = Math.max(0.6, (1.7 - n * 0.055) / popMul);

    /* ============ ahali ============ */
    const NECK = { zurafa: [20, 86], horoz: [4, 36], patron: [17, 40] };
    function person(tip, a, h) {
      const A = D.AHALI[tip], nk = NECK[tip] || [17, 40];
      const P = { id: w.nid++, tip, A, a: wrap(a), h: h || 0, vh: 0, v: 0, face: rnd.sign(), hp: A.hp, zirh: A.zirh || 0, st: h ? 'fall' : 'yuru', t: rnd.range(0.4, 2), n0: nk[0], n1: nk[1], act: rnd.range(1.6, 3.4), tel: 0, panic: 0, stun: 0, froze: 0, hold: 0, blush: 0, ph: rnd() * 9, sp: rnd.range(0.88, 1.12), born: w.t, cone: null, dead: false };
      w.people.push(P); return P;
    }
    const isThreat = P => P.A.tur === 'tehdit';
    function pickType() {
      const threats = w.people.filter(isThreat).length;
      if (Object.keys(G.tehdit).length && threats < w.threatMax && rnd() < w.threatP + (w.threatNeed ? 0.25 : 0)) return rnd.weighted(G.tehdit);
      let t = rnd.weighted(G.dost);
      if (t === 'zurafa' && w.people.filter(P => P.tip === 'zurafa').length >= 2) t = 'koylu';
      if (n < 2 && t === 'hasta') t = 'koylu';
      return t;
    }
    { const first = Math.max(3, Math.round(w.pop * 0.75));
      for (let i = 0; i < first; i++) { const a = w.p.a + TAU * (0.14 + 0.72 * (i + rnd() * 0.7) / first); person(o.tut ? 'koylu' : (n === 1 && i < 3 ? 'koylu' : pickType()), a, 0); }
      eks.forEach(e => { if (e.ek) Object.keys(e.ek).forEach(t => { for (let i = 0; i < e.ek[t]; i++) person(t, w.p.a + rnd.range(0.9, TAU - 0.9), 0); }); }); }

    if (boss) {
      const B = D.BOSS[boss]; run.bar = Math.max(run.bar, 0.5); // belaya yarı dolu barla girilir
      const hp = Math.max(4, B.hp + Math.min(9, Math.floor(son / 4) * 3) - (o.kolay || 0));
      w.boss = { tip: boss, B, a: wrap(w.p.a + Math.PI), h: boss === 'peri' ? 74 : 0, v: 0, vh: 0, face: 1, hp, max: hp, st: 'giris', t: 1.6, inv: 1.6, cd: 0, shots: 0, dir: 1, ph: 0, hurt: 0, cone: null, hold: 0, stun: 0 };
    }

    /* ============ ışık ============ */
    // Yapıların güneşe göre gölge bantları; çizici de aynı listeyi kullanır
    // Nesneler bir kez kurulur, her adımda yerinde güncellenir (çöp üretmesin)
    for (let si = 0; si < w.suns.length; si++) for (const y of w.yapi) w.occ.push({ sun: si, q0: 0, q1: 0, c: 0, k: 0, y });
    function occluders() {
      for (const oc of w.occ) {
        const y = oc.y, d = w.suns[oc.sun].a - y.a, c = Math.cos(d); if (c < -0.12) { oc.k = 0; continue; }
        const s = Math.sin(d), e = y.w * 0.8 * Math.abs(c), q0 = w.R * s, q1 = (w.R + y.H) * s;
        oc.q0 = Math.min(q0, q1) - e; oc.q1 = Math.max(q0, q1) + e; oc.c = (w.R + y.H * 0.5) * c; oc.k = 1;
      }
    }
    function litBy(si, a, h) {
      const d = w.suns[si].a - a, r = w.R + h, c = r * Math.cos(d), q = r * Math.sin(d);
      if (c < 0 && Math.abs(q) <= w.R) return false;
      for (const oc of w.occ) if (oc.k && oc.sun === si && q > oc.q0 && q < oc.q1 && c < oc.c) return false;
      return true;
    }
    const litAt = (a, h) => { for (let i = 0; i < w.suns.length; i++) if (litBy(i, a, h)) return true; return false; };
    w.litAt = litAt;
    // Gece kuşağının ortası: ikili güneşte iki güneşin tam tersi
    w.nightMid = () => wrap(w.sunA + Math.PI);

    /* ============ puan ============ */
    function reward(kan, x, k) {
      const rage = w.p.rage > 0 ? 2 : 1, low = m.k('kanter') && run.hp === 1 ? 1.5 : 1, last = w.phase === 'tabut' ? 2 : 1;
      w.pot += kan * w.mult * rage * low * last; w.chain++; w.bites += k || 1; run.ist.isirik += k || 1;
      if (w.chain > run.ist.seri) run.ist.seri = w.chain;
      if (w.p.young <= 0) { const b = run.bar; run.bar = Math.min(w.tut ? 0.9 : 1, run.bar + K.gauge * m.gauge * (1 + 0.05 * (w.mult - 1))); if (b < 1 && run.bar >= 1) say('barDolu'); }
      if (m.k('kanal') && w.kanalG < 2 && run.hp < run.maxHp) { run.kanalN = (run.kanalN || 0) + (k || 1); if (run.kanalN >= 20) { run.kanalN = 0; w.kanalG++; heal(1); } }
      if (m.k('sut') && ++w.sutN >= 3) { w.sutN = 0; for (let i = 0; i < m.k('sut'); i++) mini(x.a, x.h || MOUTH, rnd.sign(), 2.6); }
      if (!w.boss && w.phase === 'oyun' && w.bites >= w.quota && !(w.tut && w.tut.step < 8)) callCoffin();
    }
    function bank(q) {
      if (w.pot > 0) { const g = Math.max(1, Math.round(w.pot * m.kan * w.kanK)); run.kan += g; run.skor += g; if (g > run.ist.enCok) run.ist.enCok = g; say('banka', { g, n: w.chain, mult: w.mult, q }); if (m.k('gargara') && w.chain) splash(90 + 60 * m.k('gargara')); }
      w.pot = 0; w.mult = 1; w.chain = 0; w.T.lv = 0;
    }
    function heal(k) { if (run.hp < run.maxHp) { run.hp = Math.min(run.maxHp, run.hp + k); say('can', { k }); } }
    function splash(r) {
      say('gargara', { a: w.p.a, r });
      for (const P of w.people) if (Math.abs(angDiff(w.p.a, P.a)) * w.R < r && P.st !== 'fall') { P.stun = Math.max(P.stun, 2.4); cancel(P); }
      w.shots = w.shots.filter(s => Math.abs(angDiff(w.p.a, s.a)) * w.R > r);
    }

    /* ============ hasar ============ */
    function hurt(cause, a) {
      const p = w.p; if (p.inv > 0 || p.young > 0 || w.phase === 'bitti' || w.phase === 'oldu') return false;
      if (w.tut) { p.inv = 1; say('hasar', { cause, sahte: true }); return true; }
      run.hp--; p.inv = K.inv; w.stop = 0.09; say('hasar', { cause, hp: run.hp, a });
      if (m.k('disedis')) for (let i = 0; i < 2 + 2 * m.k('disedis'); i++) mini(p.a, MOUTH + rnd.range(-3, 16), i % 2 ? 1 : -1, 2.9, 0.85 + i * 0.07);
      if (m.k('beyin')) { p.rage = 5; say('ofke'); }
      if (run.hp <= 0) {
        if (m.k('sik') && !p.sikUsed) { p.sikUsed = true; run.hp = 1; p.inv = 2.6; say('sik'); }
        else { w.phase = 'oldu'; w.phaseT = 0; w.cause = cause; w.stop = 0.28; bank(); say('oldu', { cause }); }
      }
      return true;
    }

    /* ============ ısırık ============ */
    function cancel(P) { P.tel = 0; P.cone = null; }
    function remove(P, how, T) {
      P.dead = true; P.cone = null; if (P.halay !== undefined && w.halay) { w.halay.left--; w.halay.eaten++; }
      run.ist.tur[P.tip] = (run.ist.tur[P.tip] || 0) + 1;
      if (P.hold > 0 && w.T.by === P) { w.T.st = 'ground'; w.T.by = null; w.T.gt = 0; w.T.vh = 60; }
      say('gitti', { P, how, dir: T ? T.dir : rnd.sign(), lv: T ? T.lv || 0 : 0 });
    }
    // Bir boynu ısır. src: 'dis' | 'mini' | 'ay' | 'genc' | 'agiz' | 'tel' | 'yer'
    function bite(P, T, src) {
      const lv = src === 'dis' ? T.lv : src === 'genc' ? 9 : 0, front = T && T.dir && T.dir !== P.face, big = src === 'genc';
      if (P.tip === 'disci' && src === 'dis' && front && P.stun <= 0 && P.st !== 'fall' && lv < 4 && !m.ghost && !m.pierce && P.hold <= 0 && !P.bikti) {
        w.T.st = 'held'; w.T.by = P; P.hold = 1.9; P.panic = 0; cancel(P); w.T.hits.clear(); say('kapti', { P }); bank(); return 'kapti';
      }
      if (P.zirh > 0 && !(m.armorBreak || lv >= 3 || big)) { P.zirh = 0; P.stun = 0.5; say('zirh', { P }); if (T) T.latch = 0.05; return 'zirh'; }
      // sarımsak kolyesi ilk dişi geri sektirir ve kopar; ikinci diş boynu bulur
      if (P.A.kokulu && !P.kopuk && !(m.pierce || lv >= 2 || big) && src !== 'ay') {
        P.kopuk = true; say('koku', { P }); if (src === 'dis') { T.dir = -T.dir; T.trav = Math.max(T.trav, K.armed + 0.01); w.mult = Math.max(1, w.mult - 1); T.hits.set(P.id, w.t); }
        P.stun = 0.4; return 'koku';
      }
      if (P.tip === 'horoz' && P.tel > 0) { say('sus', { P }); w.pot += 5 * w.mult; }
      const kac = P.A.hp > 1 ? Math.min(P.hp, m.power + (big ? 1 : 0)) : 1; P.zirh = 0; P.hp -= kac;
      const x = { a: P.a, h: P.h + (P.tip === 'zurafa' && T ? clamp(T.h || MOUTH, 24, 80) : MOUTH), P, src, son: P.hp <= 0, lv };
      say('isir', x); x.n = w.chain; x.mult = w.mult; reward(P.A.kan * kac, x, kac); x.n = w.chain;
      if (T && src === 'dis') { T.latch = P.hp > 0 ? 0.07 : 0.03; if (++T.eat >= m.cap && !T.full) { T.full = true; say('doydu', { a: P.a }); } }
      if (m.k('boza')) for (const Q of w.people) if (Q !== P && !Q.dead && Math.abs(angDiff(P.a, Q.a)) * w.R < 48) { Q.froze = 1.5; cancel(Q); }
      if (P.hp <= 0) {
        remove(P, 'isirik', T);
        if (m.k('tel') && src !== 'tel' && rnd() < 0.34 * m.k('tel')) {
          let best = null, bd = 78; for (const Q of w.people) if (!Q.dead && Q.st !== 'fall') { const d = Math.abs(angDiff(P.a, Q.a)) * w.R; if (d < bd) { bd = d; best = Q; } }
          if (best) { say('tel', { a: P.a, b: best.a, h: MOUTH }); bite(best, null, 'tel'); }
        }
      } else { P.panic = 2.2; if (T && src !== 'dis') P.stun = 0.15; }
      return 'isirdi';
    }

    /* ============ takma diş ============ */
    const toothV = lv => K.v0 * m.tv * Math.min(K.vMax, 1 + K.vStep * lv) * (w.p.rage > 0 ? 1.35 : 1);
    function launch(q) {
      const T = w.T, p = w.p; T.st = 'fly'; T.a = p.a; T.h = p.h + MOUTH; T.dir = p.face; T.trav = 0; T.ttc = 9; T.latch = 0; T.hits.clear(); T.v = toothV(T.lv); T.gt = 0; T.eat = 0; T.full = false; T.air = 0;
      if (m.k('ip')) { w.ropes.push({ a: p.a, t: 10, n: m.k('ip') * 2 }); if (w.ropes.length > 2 + m.k('ip')) w.ropes.shift(); }
      if (q !== undefined && q > 0) { T.lv++; w.mult = Math.min(K.multMax, w.mult + m.volInc); T.v = toothV(T.lv); run.ist.vole++; if (q === 2) run.ist.tam++; }
    }
    function volley(q) {
      const p = w.p; launch(q); p.queue = 0; p.grace = 0; p.rec = 0; p.swing = 1; w.stop = q === 2 ? 0.06 : 0.028; p.combo = q === 2 ? p.combo + 1 : 0;
      const ust = p.combo && p.combo % 3 === 0; if (ust) w.mult = Math.min(K.multMax, w.mult + 1);
      say('vole', { q, lv: w.T.lv, mult: w.mult, dir: w.T.dir, ust: ust ? p.combo : 0 });
      if (q === 2 && m.k('tokat')) { const r = 30 + 26 * m.k('tokat'); say('tokat', { a: p.a, r }); for (const P of w.people.slice()) if (!P.dead && Math.abs(angDiff(p.a, P.a)) * w.R < r && P.st !== 'fall') { P.zirh = 0; bite(P, { dir: sign(angDiff(p.a, P.a)), lv: 5, h: MOUTH }, 'genc'); } }
      if (w.tut) w.tut.vole++;
    }
    function selfBite() {
      const T = w.T, p = w.p; T.st = 'ground'; T.gt = 0; T.vh = 130; T.h = p.h + MOUTH; T.wander = -p.face * 40; p.stun = 0.38; p.rec = 0; p.queue = 0; p.combo = 0; w.stop = 0.07; run.ist.kendi++;
      w.pot *= 0.5; say('kendi', { kayip: Math.round(w.pot) }); bank(); T.st = 'ground';
    }
    function mini(a, h, dir, life, k) { if (w.minis.length < 26) w.minis.push({ a, h: h || MOUTH, dir, v: 330 * (k || 1), trav: 0, life, ph: rnd() * 9 }); }

    // Diş menzilinde boynu olan herkesi tara
    function sweep(T, src, reach) {
      let res = null;
      for (const P of w.people) {
        if (P.dead) continue;
        const d = Math.abs(angDiff(T.a, P.a)) * (w.R + MOUTH); if (d > reach + (P.tip === 'patron' ? 6 : P.tip === 'zurafa' ? 7 : 2)) continue;
        let x0 = P.h + P.n0, x1 = P.h + P.n1; if (T.h < x0 - 6 || T.h > x1 + 6) continue;
        if (T.hits) { const t0 = T.hits.get(P.id); if (t0 !== undefined && w.t - t0 < 0.5) continue; T.hits.set(P.id, w.t); }
        res = bite(P, T, src); if (T.st && T.st !== 'fly' && T.st !== 'ground') return res; if (src !== 'dis') return res;
      }
      return res;
    }

    function stepTooth(dt) {
      const T = w.T, p = w.p; if (T.st === 'held') T.guard = 6; else if (T.guard > 0) T.guard -= dt;
      if (T.st === 'mouth') { T.a = p.a; T.h = p.h + MOUTH; T.ttc = 9; if (p.grace > 0) { p.grace -= dt; if (p.grace <= 0) bank(); } return; }
      if (T.st === 'held') {
        const P = T.by; if (!P || P.dead) { T.st = 'ground'; T.gt = 0; T.vh = 40; T.by = null; return; }
        T.a = P.a; T.h = P.h + (P.peri ? 4 : 24); T.ttc = 9; return;
      }
      if (T.st === 'ground') {
        T.ttc = 9; T.gt += dt; T.vh -= K.g * dt; T.h += T.vh * dt;
        if (T.h <= 0) { T.h = 0; if (T.vh < -60) { T.vh *= -0.42; say('tik', { a: T.a }); } else T.vh = 0; }
        if (T.h < 2) {
          let tv = T.wander, best = null; T.cd -= dt;
          if (m.k('gicirt')) {
            let bd = 60; for (const P of w.people) if (!P.dead && P.st !== 'fall') { const d = Math.abs(angDiff(T.a, P.a)) * w.R; if (d < bd) { bd = d; best = P; } }
            tv = 130 * (sign(angDiff(T.a, best ? best.a : p.a)) || 1); if (best) { if (bd < 13 && T.cd <= 0) { T.cd = 0.55; T.vh = 150; bite(best, { dir: sign(tv), lv: 2, h: MOUTH }, 'yer'); } }
          }
          // sahipsiz kalan diş zıplaya zıplaya sahibine döner
          if (!m.k('gicirt')) { if (T.gt > 1.1) { tv = 80 * sign(angDiff(T.a, p.a)); if (T.cd <= 0) { T.cd = 0.3; T.vh = 82; } } else if (T.cd <= 0) { T.cd = rnd.range(0.3, 0.6); tv = rnd.range(-30, 30); T.vh = rnd.range(40, 85); } }
          T.wander = tv;
          T.a = wrap(T.a + tv / w.R * dt);
        } else T.a = wrap(T.a + T.wander / w.R * dt);
        if (T.gt > 0.32 && Math.abs(angDiff(T.a, p.a)) * w.R < 17 && p.h < 24 && p.stun <= 0) { T.st = 'mouth'; T.lv = 0; say('aldi'); }
        return;
      }
      // uçuyor
      let v = T.v; if (T.latch > 0) { T.latch -= dt; v *= 0.12; }
      const dir0 = T.dir, W = v / (w.R + T.h), da = T.dir * W * dt, gap0 = ((p.a - T.a) * T.dir % TAU + TAU) % TAU;
      T.a = wrap(T.a + da); T.trav += Math.abs(da);
      let aim = MOUTH;
      if (m.homing) { let bd = 1.1; for (const P of w.people) { if (P.dead || P.st === 'gone') continue; const d = ((P.a - T.a) * T.dir % TAU + TAU) % TAU; if (d < bd) { bd = d; aim = P.h + (P.tip === 'zurafa' ? 60 : MOUTH); } } if (w.boss && w.boss.tip === 'peri') { const d = ((w.boss.a - T.a) * T.dir % TAU + TAU) % TAU; if (d < bd) { bd = d; aim = w.boss.h + 12; } } if (gap0 < 0.8) aim = p.h + MOUTH; T.h += clamp(aim - T.h, -120 * dt, 120 * dt); }
      else T.h += (aim - T.h) * (1 - Math.exp(-0.62 * dt));
      // dolmuşa isabet
      const B = w.bus; if (B.cd <= 0 && Math.abs(angDiff(T.a, B.a)) * (w.R + B.h) < 27 && Math.abs(T.h - B.h) < 20) { B.cd = 9; B.shake = 1; B.drop = 4; B.next = 0.05; w.pot += 8 * w.mult; w.stop = 0.05; say('dolmus', { a: B.a, h: B.h }); }
      // patrona (boss) isabet
      if (w.boss) hitBoss(T);
      if (T.st !== 'fly' || T.dir !== dir0) return; // sekti: dönüş hesabı bir sonraki adımda
      if (!T.full) sweep(T, 'dis', 11.5 * m.reach); else for (const P of w.people) if (P.tip === 'disci' && !P.dead && P.stun <= 0 && P.st !== 'fall' && T.dir !== P.face && P.hold <= 0 && !P.bikti && T.lv < 4 && !m.ghost && !m.pierce && Math.abs(angDiff(T.a, P.a)) * w.R < 11 && T.h < P.h + 46) { bite(P, T, 'dis'); break; }
      if (T.st !== 'fly' || T.dir !== dir0) return;
      // sahibine dönüş
      const gap = ((p.a - T.a) * T.dir % TAU + TAU) % TAU, close = T.v / (w.R + T.h) - T.dir * p.v / w.R; // tam hızla hesapla
      T.ttc = T.trav > K.armed && close > 0.15 ? gap / close + Math.max(0, T.latch) : 9;
      if (w.tut && w.tut.arm && T.ttc < 0.055 && p.ground) { w.tut.arm = false; w.tut.wait = 'tap'; p.rec = 0; p.queue = 0; return; }
      const passed = gap > gap0 + 1 || gap * w.R < 7;
      if (T.trav > K.armed && passed) {
        if (Math.abs(T.h - (p.h + MOUTH)) < K.catchH) {
          if (p.young > 0) { T.st = 'mouth'; say('yakala', { sessiz: 1 }); }
          else if (p.queue) volley(p.queue - 1);
          else if (p.rec > 0) selfBite();
          else { T.st = 'mouth'; p.grace = K.late * m.win; say('yakala', { lv: T.lv }); }
          return;
        } else if (!T.over || w.t - T.over > 0.4) { T.over = w.t; T.hits.clear(); say('ustunden'); }
      }
      T.air += dt; if (T.trav > (T.full ? 1.6 : K.loops) * TAU || T.air > 8.5) { T.st = 'ground'; T.gt = 0; T.vh = 0; T.wander = T.dir * 60; say('dustu'); bank(); T.st = 'ground'; }
    }

    /* ============ dokunma ============ */
    // Gelen mermiyi bastonla geri çak. Diş ağızdayken de işler: kazık burnunun dibindeyse dokunuş fırlatmaz, vurur
    function parry() {
      const p = w.p; let best = null, bt = 0.3;
      for (const s of w.shots) { if (s.own) continue; const gap = ((p.a - s.a) * s.dir % TAU + TAU) % TAU, t = gap * w.R / Math.max(40, s.v - s.dir * p.v); if (t < bt && s.h < p.h + 46 && s.h > p.h - 6) { bt = t; best = s; } }
      if (!best) return false;
      p.swing = 1; best.own = true; best.dir = p.face; best.v *= 1.35; best.trav = 0; best.life = 5.4; w.stop = 0.04; w.pot += 2 * w.mult; say('cakti', { a: best.a, h: best.h, tip: best.tip }); return true;
    }
    function tap() {
      const p = w.p, T = w.T; if (w.phase === 'bitti' || w.phase === 'oldu') return;
      if (p.young > 0) { if (p.dash <= 0.02) { p.dash = 0.26; say('atil'); } return; }
      if (p.stun > 0) return;
      if (p.grace > 0 && T.st === 'mouth') { volley(p.grace > K.late * m.win * 0.42 ? 2 : 1); return; }
      if (T.st === 'mouth' && parry()) return;
      if (T.st === 'mouth') { T.lv = 0; w.mult = 1; launch(); p.swing = 0; say('at', { dir: T.dir }); return; }
      if (p.rec > 0 || p.queue) return;
      const win = m.win;
      if (T.st === 'fly' && T.ttc < K.early * win && Math.abs(T.h - (p.h + MOUTH)) < K.catchH + 10) { p.queue = T.ttc <= K.perfect * win ? 3 : T.ttc <= K.good * win ? 2 : 1; p.queueT = 0.34; p.swing = 1; say('salla'); return; }
      p.swing = 1; if (parry()) return;
      p.rec = K.recover;
      let hit = false; for (const P of w.people) { const d = angDiff(p.a, P.a) * w.R; if (P.dead || P.st === 'fall') continue; if (d * p.face > -8 && Math.abs(d) < 34 && p.h < 30) { P.stun = Math.max(P.stun, 1.5); cancel(P); hit = true; if (P.hold > 0 && T.by === P) { P.hold = 0; T.st = 'mouth'; T.by = null; say('geriAldi', { P }); } } }
      if (w.boss && w.boss.hold > 0 && Math.abs(angDiff(p.a, w.boss.a)) * w.R < 42) { bossRelease(true); hit = true; }
      if (w.fairy && w.fairy.has && Math.abs(angDiff(p.a, w.fairy.a)) * w.R < 34 && Math.abs(w.fairy.h - p.h - 30) < 40) { fairyDrop(true); hit = true; }
      say(hit ? 'baston' : 'iska');
    }
    function goYoung() {
      const p = w.p; if (run.bar < 1 || p.young > 0 || p.stun > 0.3 || w.phase === 'bitti' || w.phase === 'oldu') return;
      run.bar = 0; p.young = m.young; p.burn = 0; p.stun = 0; p.rec = 0; p.queue = 0; p.grace = 0; w.stop = 0.12; if (w.T.st !== 'mouth') { if (w.T.by && w.T.by.hold) w.T.by.hold = 0; if (w.fairy) w.fairy.has = false; if (w.boss) w.boss.hold = 0; w.T.st = 'mouth'; w.T.by = null; } w.mult = Math.max(w.mult, 3); say('genc');
    }

    /* ============ oyuncu ============ */
    function stepPlayer(dt, inp) {
      const p = w.p, low = m.k('kanter') && run.hp === 1 ? 1.5 : 1;
      ['inv', 'stun', 'stink', 'rage', 'rec'].forEach(k => { if (p[k] > 0) p[k] = Math.max(0, p[k] - dt); });
      if (p.queue) { p.queueT -= dt; if (p.queueT <= 0) { p.queue = 0; p.rec = 0.12; } }
      if (p.swing > 0) p.swing = Math.max(0, p.swing - dt * 4.2);
      if (p.young > 0) { p.young -= dt; if (p.young <= 0) { p.young = 0; p.dash = 0; p.inv = Math.max(p.inv, 1.4); bank(); say('yasli'); } }
      let max = K.run * low * (p.young > 0 ? K.youngV : 1) * (p.stink > 0 ? 0.5 : 1) * (m.k('etek') && p.burn > 0.05 && p.lit ? 1.5 : 1);
      let mv = clamp(inp.move || 0, -1, 1); if (p.stun > 0 || w.phase === 'bitti') mv = 0;
      if (Math.abs(mv) > 0.15) p.face = sign(mv);
      if (p.dash > 0) { p.dash -= dt; mv = p.face; max *= 2.5; }
      // parmak ekranda değilse dede geceyle birlikte kendi kendine ağır ağır yürür
      const idle = mv === 0 && p.ground && p.stun <= 0 && p.young <= 0 && w.phase !== 'bitti';
      const tv = idle ? clamp(w.sunV, -w.sunW, w.sunW) * w.R : mv * max, ac = (w.ice && p.ground && p.young <= 0 ? K.ice : Math.abs(tv) < Math.abs(p.v) || tv * p.v < 0 ? K.dec : K.acc) * (p.dash > 0 ? 3 : 1);
      p.v += clamp(tv - p.v, -ac * dt, ac * dt); p.a = wrap(p.a + p.v / w.R * dt);
      if (w._jump) { w._jump = false; p.jbuf = 0.13; } else if (p.jbuf > 0) p.jbuf -= dt;
      if (p.jbuf > 0 && p.ground && p.stun <= 0 && w.phase !== 'bitti') { p.jbuf = 0; p.vh = K.jump * (p.young > 0 ? 1.12 : 1); p.ground = false; say('zipla'); }
      p.gliding = false;
      if (!p.ground) {
        let g = K.g; if (inp.hold && p.vh < 40) { g *= K.glide; p.gliding = p.vh < 0; }
        p.vh -= g * dt; if (p.gliding && p.vh < K.glideMax) p.vh += (K.glideMax - p.vh) * Math.min(1, dt * 12);
        p.h += p.vh * dt; if (p.h <= 0) { p.h = 0; p.ground = true; say('kon', { v: -p.vh }); p.vh = 0; }
      }
      // güneş ve projektör
      p.lit = w.mud <= 0 && litAt(p.a, p.h + 12); let coneHit = false, ayna = false;
      for (const c of w.cones) { const d = angDiff(c.a, p.a) * w.R * c.face; if (d > 4 && d < c.len && p.h < 34 + d * 0.12 && c.k > 0.5) { coneHit = true; ayna = !!c.ayna; } }
      if (p.young > 0) p.burn = 0;
      else if ((p.lit || coneHit) && w.phase !== 'bitti' && !(w.tut && w.tut.step < 9)) { p.burn += dt * K.burn * m.burn * (coneHit && !p.lit ? 1.35 : 1); if (p.burn >= 1) { p.burn = 0.38; hurt(p.lit ? 'gunes' : ayna ? 'ayna' : 'fener'); } } else p.burn = Math.max(0, p.burn - dt * K.cool);
      p.cone = coneHit;
      // ense yapmak
      if (idle && !p.lit) p.still += dt; else p.still = 0;
      if (m.k('ense') && p.still > 0.7 && p.young <= 0 && run.bar < 1) { run.bar = Math.min(1, run.bar + dt * 0.055 * m.k('ense')); if (run.bar >= 1) say('barDolu'); }
      // sarımsak bitkisi
      for (const e of w.engel) { if (e.cd > 0) e.cd -= dt; else if (p.young <= 0 && p.h < 9 && Math.abs(angDiff(p.a, e.a)) * w.R < 9) { e.cd = 2.4; p.stink = Math.max(p.stink, 1.1); say('bitki', { a: e.a }); } }
      for (const c of w.clouds) if (p.young <= 0 && p.h < 30 && Math.abs(angDiff(p.a, c.a)) * w.R < 20) p.stink = Math.max(p.stink, 0.25);
      // temas: dişliyken ısırır, dişsizken gıdıklar
      if (p.stun <= 0 && w.phase !== 'bitti') for (const P of w.people) {
        if (P.dead || P.st === 'fall') continue; const d = Math.abs(angDiff(p.a, P.a)) * w.R;
        if (d > (p.young > 0 ? 21 : 14) || p.h > (P.tip === 'zurafa' ? 60 : 26)) continue;
        if (p.young > 0) { if (P.cdY === undefined || w.t - P.cdY > 0.12) { P.cdY = w.t; bite(P, { dir: p.face, lv: 9, h: MOUTH + p.h }, 'genc'); w.stop = Math.max(w.stop, 0.018); } }
        else if (P.hold > 0 && w.T.by === P) { P.hold = 0; P.stun = 1.4; w.T.st = 'mouth'; w.T.by = null; w.T.lv = 0; say('geriAldi', { P }); }
        else if (w.T.st === 'mouth' && p.grace <= 0) { if (!P.cdA || w.t - P.cdA > 0.45) { P.cdA = w.t; w.mult = 1; const r = bite(P, { dir: p.face, lv: P.A.kokulu ? 0 : 1, h: MOUTH + p.h }, 'agiz'); if (r === 'koku') { p.stink = 0.8; } bank(); } }
        else if (!P.blush && !isThreat(P) && Math.abs(p.v) > 20) { P.blush = 3; if (P.halay === undefined) P.stun = 0.9; say('dissiz', { P }); }
      }
    }

    /* ============ ahalinin aklı ============ */
    function stepPeople(dt) {
      const p = w.p, T = w.T; w.crow = Math.max(0, w.crow - dt);
      for (const P of w.people) {
        if (P.dead) continue; const A = P.A;
        if (P.st === 'fall') { P.vh = Math.max(P.vh - 260 * dt, -74); P.h += P.vh * dt; if (P.h <= 0) { P.h = 0; P.vh = 0; P.st = 'yuru'; P.t = 0.3; P.stun = 0.25; say('indi', { P }); } continue; }
        if (P.h > 0) { P.vh -= K.g * dt; P.h = Math.max(0, P.h + P.vh * dt); }
        P.ph += dt; if (P.blush > 0) P.blush = Math.max(0, P.blush - dt);
        if (P.hold > 0 && (P.froze > 0 || P.stun > 0)) P.hold = Math.max(0.01, P.hold - dt); // sersemken de inceleme süresi işler
        if (P.froze > 0) { P.froze -= dt; P.v = 0; continue; }
        if (P.stun > 0) { P.stun -= dt; P.v *= Math.exp(-8 * dt); continue; }
        const dp = angDiff(P.a, p.a) * w.R, ad = Math.abs(dp), lit = litAt(P.a, 14); P.lit = lit;
        // ip gerili yere takılma
        for (const r of w.ropes) if (r.n > 0 && Math.abs(angDiff(P.a, r.a)) * w.R < 5 && !(P.tripped > w.t)) { r.n--; P.stun = 2; P.tripped = w.t + 4; cancel(P); say('takildi', { P }); }
        if (P.stun > 0) continue;
        let tv = 0; P.t -= dt;
        if (P.halay !== undefined && w.halay) { P.face = w.halay.dir; P.panic = 0; P.v += clamp(24 * P.face - P.v, -300 * dt, 300 * dt); P.a = wrap(P.a + P.v / w.R * dt); continue; }
        if (P.hold > 0) { // kaptığı dişi inceleyerek kaçar, takma olduğunu anlayınca sahibine geri fırlatır
          P.hold -= dt; P.face = -sign(dp) || 1; tv = 66 * P.face;
          if (P.hold <= 0 && T.by === P) { T.st = 'fly'; T.by = null; T.a = P.a; T.h = MOUTH; T.dir = sign(dp) || 1; T.trav = K.armed + 0.01; T.ttc = 9; T.lv = 4; T.v = toothV(0); T.latch = 0; T.air = 0; T.hits.clear(); T.eat = m.cap; T.full = true; say('atti', { P }); P.stun = 0.6; P.bikti = true; }
        } else if (P.panic > 0) { P.panic -= dt; P.face = -sign(dp) || 1; tv = (A.v * 2 + 26) * P.face; }
        else if (P.tel > 0) { // hazırlık (telegraf) süresi
          P.tel -= dt; tv = 0;
          if (P.tip === 'avci' || P.tip === 'sarim' || P.tip === 'teyze') P.face = sign(dp) || 1;
          if (P.tel <= 0) act(P, dp, ad);
        } else {
          if (P.t <= 0) { P.t = rnd.range(0.9, 2.8); P.go = rnd() < 0.72; if (rnd() < 0.42) P.face = -P.face; }
          tv = P.go ? A.v * P.sp * P.face * (lit ? 1.15 : 0.8) : 0;
          think(P, dt, dp, ad, lit);
        }
        P.v += clamp(tv - P.v, -420 * dt, 420 * dt); P.a = wrap(P.a + P.v / w.R * dt);
        // korku: dişi ya da dedeyi yakından gören kaçar
        if (!A.duymaz && A.tur !== 'tehdit' && P.panic <= 0 && P.tel <= 0) {
          const near = ad < 40 && p.h < 30 && sign(dp) === P.face, tooth = T.st === 'fly' && Math.abs(angDiff(P.a, T.a)) * w.R < 52 && sign(angDiff(P.a, T.a)) === P.face;
          if (near || tooth) { P.panic = tooth ? 1 : 1.7; say('panik', { P }); }
        }
      }
      for (let i = w.people.length - 1; i >= 0; i--) if (w.people[i].dead) w.people.splice(i, 1);
    }
    function think(P, dt, dp, ad, lit) {
      const T = w.T; P.act -= dt; const hard = Math.min(1.5, n / 12);
      if (w.phase === 'bitti' || w.phase === 'oldu') return;
      switch (P.tip) {
        case 'avci': if (P.act <= 0 && ad < w.R * 2.3) { P.tel = 0.95 - 0.2 * hard; P.act = rnd.range(3.6, 5) - 1.1 * hard; P.face = sign(dp) || 1; say('nisan', { P }); } break;
        case 'sarim': if (P.act <= 0 && ad < 120 && ad > 18) { P.tel = 0.6; P.act = rnd.range(3, 4.2) - 0.8 * hard; say('kol', { P }); } break;
        case 'teyze': if (n >= 3 && P.act <= 0 && ad < 74 && ad > 16) { P.tel = 0.55; P.act = rnd.range(4.5, 7); say('terlikHazir', { P }); } break;
        case 'turist': if (n >= 2 && P.act <= 0 && ad < 96 && sign(dp) === P.face) { P.tel = 0.85; P.act = rnd.range(4, 6); P.go = false; say('sarj', { P }); } break;
        case 'horoz': if (P.act <= 0) { P.tel = 0.95; P.act = rnd.range(5.5, 8) - 1.6 * hard; say('horozHazir', { P }); } break;
        case 'bekci': { const on = !lit; P.lamp = clamp((P.lamp || 0) + (on ? dt * 3 : -dt * 4), 0, 1); if (ad < 130 && P.act <= 0) { P.face = sign(dp) || 1; P.go = true; P.t = 1.6; P.act = rnd.range(2.2, 3.6); } if (P.lamp > 0.05) w.cones.push({ a: P.a, face: P.face, len: 84, k: P.lamp, P }); break; }
        case 'disci': // dişin geldiği yöne döner; yerdeki dişe koşar
          // sırtı dönükken fark etmesi biraz sürer: o arada gelen diş ensesini bulur
          if (T.st === 'fly' && !P.bikti) { if (P.face === T.dir) { P.don = (P.don || 0) + dt; if (P.don > 0.7 - 0.25 * hard) { P.don = 0; P.face = -T.dir; say('disciDondu', { P }); } } else P.don = 0; P.go = false; P.t = 0.3; }
          else if (T.st === 'ground' && T.gt > 0.9 && T.guard <= 0 && !P.bikti && !m.ghost) { const d = angDiff(P.a, T.a) * w.R; P.face = sign(d); P.go = true; P.t = 0.3; P.v += P.face * 160 * dt; if (Math.abs(d) < 12 && T.h < 20) { T.st = 'held'; T.by = P; P.hold = 1.9; say('kapti', { P }); } }
          break;
      }
    }
    function shot(tip, a, h, dir, v, o) { const s = Object.assign({ tip, a: wrap(a), h, vh: 0, dir, v, trav: 0, life: TAU * 0.96, own: false, r: 9, by: 0 }, o); w.shots.push(s); return s; }
    function act(P, dp, ad) {
      if (P.tip === 'avci') { shot('kazik', P.a + P.face * 0.1, 15, P.face, 205 + 7 * Math.min(n, 14), { by: P.id }); say('yay', { P }); }
      else if (P.tip === 'sarim') { const T = 0.62, d = clamp(ad, 24, 130); shot('sarimsak', P.a, 34, P.face, d / T, { grav: 330, vh: (330 * T * T / 2 - 30) / T, life: 9, by: P.id }); say('kolAtti', { P }); }
      else if (P.tip === 'teyze') { shot('terlik', P.a + P.face * 0.08, 24, P.face, 215, { life: 0.95, by: P.id }); say('terlik', { P }); }
      else if (P.tip === 'turist') { say('flas', { P }); const p = w.p, d = dp * P.face; if (d > 0 && d < 88 && p.h < 46 && p.young <= 0) { p.burn += 0.62 * m.burn; p.stun = Math.max(p.stun, 0.12); if (p.burn >= 1) { p.burn = 0.35; hurt('flas'); } } }
      else if (P.tip === 'horoz') { w.boost = Math.max(w.boost, 0) + 2.1; w.crow = 1.3; say('horoz', { P }); }
    }

    /* ============ mermiler ============ */
    function stepShots(dt) {
      const p = w.p;
      for (const s of w.shots) {
        const da = s.dir * s.v / (w.R + s.h) * dt; s.a = wrap(s.a + da); s.trav += Math.abs(da);
        if (s.grav) { s.vh -= s.grav * dt; s.h += s.vh * dt; if (s.h <= 3) { s.dead = true; if (s.tip === 'sarimsak') { w.clouds.push({ a: s.a, t: 3.2 }); say('patladi', { a: s.a }); } else if (s.bounce > 0) { s.dead = false; s.bounce--; s.h = 3; s.vh = Math.abs(s.vh) * 0.4; } else if (s.roll) { s.dead = false; s.grav = 0; s.vh = 0; s.h = 7; } } }
        if (s.trav > s.life) { s.dead = true; if (s.tip === 'kazik') say('saplandi', { a: s.a }); }
        if (s.dead) continue;
        if (!s.own && s.h < 42) for (const r of w.ropes) if (r.n > 0 && Math.abs(angDiff(s.a, r.a)) * w.R < 8) { r.n--; s.dead = true; say('kirdi', { a: s.a, h: s.h }); break; }
        if (s.dead) continue;
        // bekçinin, avcının kendi malı döner dolaşır
        if (s.own || s.trav > 4.4) for (const P of w.people) {
          if (P.dead || P.st === 'fall' || (!s.own && P.id !== s.by && !isThreat(P))) continue;
          if (Math.abs(angDiff(s.a, P.a)) * w.R < 10 && s.h < P.h + 40) { P.zirh = 0; const x = { a: P.a, h: 24, P, src: 'kazik', son: true, n: w.chain, mult: w.mult }; say('kazikladi', { P, kendi: P.id === s.by }); run.ist.tur.kazik = (run.ist.tur.kazik || 0) + 1; reward(P.A.kan + 1, x); remove(P, 'kazik', s); s.dead = true; break; }
        }
        if (s.own && !s.dead && w.boss && w.boss.inv <= 0 && Math.abs(angDiff(s.a, w.boss.a)) * w.R < 18 && Math.abs(s.h - (w.boss.h + 20)) < 44) { s.dead = true; bossHurt(1, s.dir); }
        if (s.dead || s.own) continue;
        if (Math.abs(angDiff(s.a, p.a)) * w.R < s.r && s.h > p.h - 5 && s.h < p.h + 42 && w.phase !== 'bitti') {
          if (p.young > 0) { s.dead = true; say('kirdi', { a: s.a, h: s.h }); continue; }
          if (s.tip === 'terlik') { if (p.inv <= 0) { s.dead = true; p.stun = 0.5; p.v = s.dir * 120; p.inv = 0.7; say('terlikYedi'); if (w.T.st === 'mouth') { w.T.st = 'ground'; w.T.gt = 0; w.T.vh = 170; w.T.h = p.h + MOUTH; w.T.wander = s.dir * 55; bank(); w.T.st = 'ground'; } } }
          else if (hurt(s.tip, s.a)) s.dead = true;
        }
      }
      if (w.shots.length) w.shots = w.shots.filter(s => !s.dead);
      if (w.clouds.length) { for (const c of w.clouds) c.t -= dt; w.clouds = w.clouds.filter(c => c.t > 0); }
      if (w.ropes.length) { for (const r of w.ropes) r.t -= dt; w.ropes = w.ropes.filter(r => r.t > 0 && r.n > 0); }
    }

    function stepHelpers(dt) {
      for (const T of w.minis) { const da = T.dir * T.v / (w.R + T.h) * dt; T.a = wrap(T.a + da); T.trav += Math.abs(da); T.h += (MOUTH - T.h) * (1 - Math.exp(-2 * dt)); if (T.trav > 0.12 && sweep(T, 'mini', 10)) T.dead = true; else if (w.boss && w.boss.inv <= 0 && T.trav > 0.12 && Math.abs(angDiff(T.a, w.boss.a)) * w.R < 14 && Math.abs(T.h - w.boss.h - 24) < 30) { T.dead = true; bossHurt(0.34, T.dir); } if (T.trav > T.life) T.dead = true; }
      if (w.minis.length) w.minis = w.minis.filter(T => !T.dead);
      const mk = m.k('yirmilik'); while (w.moons.length < mk) w.moons.push({ a: rnd() * TAU, h: MOUTH, dir: 1, cd: 0 });
      w.moons.forEach((T, i) => { T.dir = 1; T.a = wrap(T.a + 1.15 * dt); if (T.cd > 0) T.cd -= dt; else if (sweep(T, 'ay', 10)) T.cd = 3.2; });
      if (m.k('terlik') && w.phase !== 'bitti') { w.shoeT -= dt; if (w.shoeT <= 0) { let best = null, bd = 175; for (const P of w.people) if (isThreat(P) && P.stun <= 0 && P.st !== 'fall') { const d = Math.abs(angDiff(w.p.a, P.a)) * w.R; if (d < bd) { bd = d; best = P; } } if (best) { w.shoeT = 5 / m.k('terlik'); best.stun = 2; cancel(best); say('ucanTerlik', { a: w.p.a, b: best.a, P: best }); } else w.shoeT = 0.4; } }
    }

    /* ============ dolmuş: yolcu indirir ============ */
    function stepBus(dt) {
      const B = w.bus; B.a = wrap(B.a + B.dir * B.v / (w.R + B.h) * dt); if (B.cd > 0) B.cd -= dt; if (B.shake > 0) B.shake = Math.max(0, B.shake - dt); B.next -= dt;
      if (B.next <= 0 && w.phase !== 'bitti' && w.phase !== 'oldu') {
        const cap = w.pop + (B.drop > 0 ? 4 : 0);
        if (w.people.length < cap) { const P = person(o.tut ? 'koylu' : pickType(), B.a, B.h - 16); P.vh = 24; say('indir', { P, a: B.a }); B.next = B.drop > 0 ? 0.13 : !o.tut && !w.boss && w.phase === 'oyun' && w.people.length < Math.min(w.pop, 6 + (n >> 2)) ? 0.5 : w.spawnT * rnd.range(0.75, 1.3); if (B.drop > 0) B.drop--; } else { B.next = 0.3; B.drop = 0; }
      }
    }

    /* ============ halay: altı kişi kol kola iner, kimseden korkmaz ============ */
    w.halay = null; w.halayT = !boss && !o.tut && n >= 2 && rnd() < 0.5 ? rnd.range(8, 15) : null;
    function stepHalay(dt) {
      const Y = w.halay;
      if (!Y) { if (w.halayT === null || w.phase !== 'oyun') return; w.halayT -= dt; if (w.halayT > 0) return; w.halayT = null; const dir = rnd.sign(), a0 = w.p.a + Math.PI * rnd.range(0.7, 1.3), t = ['koylu', 'teyze', 'genc']; w.halay = { dir, t: 18, left: 6, eaten: 0 }; for (let i = 0; i < 6; i++) { const P = person(t[i % 3], a0 - dir * i * 0.125, 88 + i * 5); P.halay = i; P.face = dir; P.vh = 0; } say('halay', { a: a0 }); return; }
      Y.t -= dt; if (Y.t <= 0 || Y.left <= 0) { const all = Y.eaten >= 6; for (const P of w.people) P.halay = undefined; if (all) w.pot += 12 * w.mult; w.halay = null; say('halayBitti', { all, a: w.p.a }); }
    }

    /* ============ perinin yavruları: yerde sahipsiz diş bulursa kapar ============ */
    function fairyDrop(byPlayer) { const F = w.fairy, T = w.T; if (!F) return; F.has = false; F.st = 'git'; F.t = 2; if (T.by === F) { T.by = null; if (byPlayer) { T.st = 'mouth'; T.lv = 0; } else { T.st = 'ground'; T.gt = 0; T.vh = 0; } } say(byPlayer ? 'periVurdu' : 'periBirakti', { a: F.a, h: F.h }); }
    function stepFairy(dt) {
      const T = w.T, F = w.fairy;
      if (!F) { if (n >= 4 && !w.tut && !(w.boss && w.boss.tip === 'peri') && T.st === 'ground' && T.gt > 3.2 && T.guard <= 0 && !m.ghost && w.phase === 'oyun') { w.fairy = { peri: true, a: wrap(T.a + Math.PI * 0.75 * rnd.sign()), h: 96, st: 'gel', t: 0, has: false, face: 1, ph: 0 }; say('periGeldi', { a: w.fairy.a, h: 96 }); } return; }
      F.ph += dt; const d = angDiff(F.a, T.a); F.face = sign(d);
      if (F.st === 'gel') { if (T.st !== 'ground') { F.st = 'git'; F.t = 2; } else { F.a = wrap(F.a + clamp(d, -1.5 * dt, 1.5 * dt)); if (Math.abs(d) < 0.35) F.h += (6 - F.h) * Math.min(1, dt * 3); if (Math.abs(d) * w.R < 14 && F.h < 24) { F.st = 'kac'; F.t = 4.4; F.has = true; F.dir = -sign(angDiff(F.a, w.p.a)) || 1; T.st = 'held'; T.by = F; say('periKapti', { a: F.a, h: F.h }); } } }
      else if (F.st === 'kac') { F.t -= dt; F.face = F.dir; F.a = wrap(F.a + F.dir * 0.72 * dt); F.h += (46 + Math.sin(F.ph * 3) * 9 - F.h) * Math.min(1, dt * 2.4); if (Math.abs(angDiff(F.a, w.p.a)) * w.R < 20 && Math.abs(F.h - w.p.h - 22) < 30) fairyDrop(true); else if (F.t <= 0) fairyDrop(false); }
      else { F.t -= dt; F.h += 90 * dt; if (F.t <= 0) w.fairy = null; }
    }

    /* ============ büyük belalar ============ */
    function bossHurt(k, dir) {
      const B = w.boss; if (!B || B.st === 'oldu') return; B.hp -= k; B.hurt = 0.35; if (k >= 1) { B.inv = 0.62; w.stop = 0.07; w.pot += 2 * w.mult; w.chain++; run.bar = Math.min(1, run.bar + 0.05 * m.gauge); }
      say('bossYara', { a: B.a, h: B.h, k, hp: B.hp, dir });
      if (B.hp <= 0.01) { if (w.T.by === B) bossRelease(false); B.st = 'oldu'; B.t = 2.2; B.cone = null; w.shots.length = 0; w.pot += B.B.kan * 2; run.ist.tur['b_' + B.tip] = 1; w.stop = 0.25; say('bossOldu', { a: B.a, h: B.h, tip: B.tip }); }
    }
    function bossRelease(byPlayer) { const B = w.boss, T = w.T; B.hold = 0; if (T.by === B) { T.by = null; if (byPlayer) { T.st = 'mouth'; T.lv = 0; if (B.inv <= 0) bossHurt(1, w.p.face); } else { T.st = 'ground'; T.gt = 0; T.vh = 160; T.wander = B.face * 70; } } say(byPlayer ? 'geriAldi' : 'atti', { P: B }); }
    function hitBoss(T) {
      const B = w.boss; if (B.st === 'oldu' || B.st === 'giris') return; const wd = B.tip === 'basdisci' ? 17 : 14;
      if (Math.abs(angDiff(T.a, B.a)) * (w.R + MOUTH) > 11 * m.reach + wd) return;
      const lo = B.tip === 'peri' ? B.h - 18 : 14, hi = B.tip === 'peri' ? B.h + 34 : B.tip === 'basdisci' ? 62 : 52; if (T.h < lo || T.h > hi) return;
      const last = T.hits.get('boss'); if (last !== undefined && w.t - last < 0.55) return; T.hits.set('boss', w.t);
      const front = T.dir !== B.face, lv = T.lv;
      if (B.tip === 'basdisci' && front && lv < 4 && !m.pierce && !m.ghost && B.stun <= 0 && B.st !== 'matkap' && B.hold <= 0) { w.T.st = 'held'; w.T.by = B; B.hold = 2.6; B.st = 'incele'; B.t = 2.6; bank(); say('kapti', { P: B }); return; }
      if (B.tip === 'helsing' && front && lv < 2 && !m.pierce && B.stun <= 0) { T.dir = -T.dir; T.trav = Math.max(T.trav, K.armed + 0.01); T.latch = 0.04; say('zirh', { P: B }); return; }
      if (B.inv > 0) return;
      bossHurt(m.power > 1 ? 1.5 : 1, T.dir); T.latch = 0.08; B.stun = Math.max(B.stun, 0.3); if (B.st === 'matkap') { B.st = 'yuru'; B.t = 1.2; B.stun = 1; }
    }
    function stepBoss(dt) {
      const B = w.boss, p = w.p; if (!B) return; B.ph += dt; if (B.inv > 0) B.inv -= dt; if (B.hurt > 0) B.hurt -= dt; B.t -= dt;
      const dp = angDiff(B.a, p.a) * w.R, ad = Math.abs(dp), hard = 1 - B.hp / B.max; B.cone = null;
      if (B.st === 'oldu') { if (B.t <= 0) { w.boss = null; callCoffin(); } return; }
      if (B.st === 'giris') { if (B.t <= 0) { B.st = 'yuru'; B.t = 1.4; } return; }
      if (p.young > 0 && ad < 26 && p.h < B.h + 60 && p.h + 40 > B.h && B.inv <= 0) { bossHurt(1, p.face); B.inv = 1.1; } // delikanlı tek başına bitirmesin, dişe de iş kalsın
      if (B.stun > 0) { B.stun -= dt; B.v = 0; return; }
      const mv = v => { B.a = wrap(B.a + v / w.R * dt); B.v = v; };
      if (w.phase === 'oldu') return;
      if (B.tip === 'helsing') {
        B.face = sign(dp) || 1;
        if (B.st === 'yuru') { mv(ad > 60 ? 30 * B.face : 0); if (B.t <= 0) { const r = rnd(); B.st = r < 0.4 ? 'iki' : r < 0.72 ? 'seri' : 'peynir'; B.t = 1.15 - 0.3 * hard; B.shots = B.st === 'seri' ? 2 + Math.round(hard) : 1; say('bossHazir', { tip: B.st, a: B.a }); if (rnd() < 0.5) say('laf', { P: B, k: 'helsing' }); } }
        else if (B.t <= 0) {
          const v = 188 + 44 * hard;
          if (B.st === 'iki') { shot('kazik', B.a + 0.12, 15, 1, v, {}); shot('kazik', B.a - 0.12, 15, -1, v, {}); } else if (B.st === 'peynir') shot('peynir', B.a + B.face * 0.14, 11, B.face, 128 + 40 * hard, { r: 13, life: TAU * 0.98 }); else shot('kazik', B.a + B.face * 0.12, 15, B.face, v, {});
          say('yay', { P: B }); if (--B.shots > 0) B.t = 0.9 - 0.08 * hard; else { B.st = 'yuru'; B.t = 3.2 - 1.2 * hard; }
        }
      } else if (B.tip === 'basdisci') {
        if (B.st === 'yuru') { B.face = w.T.st === 'fly' ? -w.T.dir : sign(dp) || 1; mv(ad > 50 ? 26 * sign(dp) : 0); if (B.t <= 0) { const r = rnd(); B.st = r < 0.55 ? 'gaz' : 'aynaHazir'; B.t = B.st === 'gaz' ? 0.95 - 0.25 * hard : 0.6; B.dir = sign(dp) || 1; B.face = B.dir; say('bossHazir', { tip: B.st, a: B.a }); if (rnd() < 0.5) say('laf', { P: B, k: 'basdisci' }); } }
        else if (B.st === 'gaz') { if (B.t <= 0) { B.st = 'matkap'; B.t = (TAU * w.R * 0.92) / (215 + 60 * hard); } }
        else if (B.st === 'matkap') { mv((215 + 60 * hard) * B.dir); B.face = B.dir; if (Math.abs(angDiff(B.a, p.a)) * w.R < 17 && p.h < 33) hurt('matkap', B.a); if (B.t <= 0) { B.st = 'yuru'; B.t = 2 - 0.8 * hard; B.stun = 0.7; } }
        else if (B.st === 'aynaHazir') { B.face = sign(dp) || 1; if (B.t <= 0) { B.st = 'ayna'; B.t = 2.3; } }
        else if (B.st === 'ayna') { if (rnd() < dt * 1.4) B.face = sign(dp) || 1; w.cones.push({ a: B.a, face: B.face, len: 128, k: 1, P: B, ayna: true }); mv(16 * B.face); if (B.t <= 0) { B.st = 'yuru'; B.t = 1.6; } }
        else if (B.st === 'incele') { B.v = 0; if (w.T.by === B && ad < 24 && p.h < 30) bossRelease(true); else if (B.t <= 0) { bossRelease(false); B.st = 'yuru'; B.t = 1; } }
      } else { // peri
        const hover = 50 + Math.sin(B.ph * 1.3) * 12;
        if (B.st === 'yuru') { B.face = sign(dp) || 1; mv(ad > 90 ? 62 * B.face : 22 * Math.sin(B.ph * 0.8)); B.h += (hover - B.h) * Math.min(1, dt * 3); if (B.t <= 0) { const T = w.T; if (T.st === 'ground' && T.gt > 0.7 && T.guard <= 0 && !m.ghost) { B.st = 'kap'; B.t = 2.4; } else { const r = rnd(); B.st = r < 0.5 ? 'paraHazir' : 'dalisHazir'; B.t = 0.95 - 0.2 * hard; } say('bossHazir', { tip: B.st, a: B.a }); if (rnd() < 0.5) say('laf', { P: B, k: 'peri' }); } }
        else if (B.st === 'paraHazir') { if (B.t <= 0) { const c = 2 + Math.round(hard * 1.4); for (let i = 0; i < c; i++) shot('para', B.a, B.h, i % 2 ? 1 : -1, 90 + 28 * Math.floor(i / 2), { grav: 430, vh: 40, bounce: 1, roll: 1, life: 1.9, r: 8 }); say('paraAtti', { a: B.a, h: B.h }); B.st = 'yuru'; B.t = 2.4 - hard; } }
        else if (B.st === 'dalisHazir') { B.h += (92 - B.h) * Math.min(1, dt * 4); B.face = sign(dp) || 1; if (B.t <= 0) { B.st = 'dalis'; B.t = 1.5; B.dir = sign(dp) || 1; } }
        else if (B.st === 'dalis') { B.face = B.dir; mv(165 * B.dir); const tgt = B.t > 0.55 ? 16 : 84; B.h += (tgt - B.h) * Math.min(1, dt * 4.2); if (ad < 14 && B.h < 31 && p.h < B.h + 4) hurt('peri', B.a); if (B.t <= 0) { B.st = 'yuru'; B.t = 1.7 - 0.6 * hard; } }
        else if (B.st === 'kap') { const T = w.T; if (T.st !== 'ground') { B.st = 'yuru'; B.t = 0.8; } else { const d = angDiff(B.a, T.a); B.face = sign(d); B.a = wrap(B.a + clamp(d, -1.7 * dt, 1.7 * dt)); B.h += ((Math.abs(d) < 0.3 ? 12 : 60) - B.h) * Math.min(1, dt * 4); if (Math.abs(d) * w.R < 14 && B.h < 28) { T.st = 'held'; T.by = B; B.peri = true; B.hold = 3.2; B.st = 'kacir'; B.t = 3.2; say('periKapti', { a: B.a, h: B.h }); } } }
        else if (B.st === 'kacir') { mv(-58 * (sign(dp) || 1)); B.h += (44 - B.h) * Math.min(1, dt * 3); if (w.T.by === B && ad < 20 && Math.abs(B.h - p.h - 20) < 32) { bossRelease(true); if (B.st !== 'oldu') { B.st = 'yuru'; B.t = 1; } } else if (B.t <= 0) { bossRelease(false); B.st = 'yuru'; B.t = 1; } }
      }
    }

    /* ============ bölüm akışı ============ */
    function callCoffin() {
      if (w.phase !== 'oyun') return; w.phase = 'tabut'; w.phaseT = 0;
      let a = w.nightMid(); a = wrap(a + sign(w.sunV) * 0.35 + (Math.abs(angDiff(a, w.p.a)) < 0.7 ? 0.5 * rnd.sign() : 0)); w.coffin = { a, h: 170, vh: 0, land: false }; say('tabut', { a });
    }
    function stepCoffin(dt) {
      const c = w.coffin, p = w.p; if (!c) return;
      if (!c.land) { c.vh -= 520 * dt; c.h += c.vh * dt; if (c.h <= 0) { c.h = 0; c.land = true; say('tabutIndi', { a: c.a }); } }
      if (c.land && w.phase === 'tabut' && w.phaseT > 0.5 && p.h < 18 && Math.abs(angDiff(p.a, c.a)) * w.R < 15 && p.stun <= 0) {
        if (w.T.st !== 'mouth') { if (w.T.by) { if (w.T.by.hold) w.T.by.hold = 0; w.T.by = null; } if (w.fairy) w.fairy = null; w.T.st = 'mouth'; } p.young = 0; bank();
        w.phase = 'bitti'; w.phaseT = 0; p.a = c.a; p.v = 0; run.ist.gezegen++;
        if (m.k('uyku')) heal(1); eks.forEach(e => { if (e.can) heal(e.can); }); say('girdi', { a: c.a });
      }
    }

    /* ============ ana adım ============ */
    const NONE = { move: 0 };
    w.step = (dt, inp) => {
      inp = inp || NONE;
      if (inp.tap) w._tap = 0.07; if (inp.jump) w._jump = true; if (inp.power) goYoung(); // vuruş donmasında basılanlar kaybolmasın
      if (w.stop > 0) { w.stop -= dt; return; }
      if (w.tut && w.tut.wait) { if (w.tut.wait === 'tap' && w._tap > 0) { w.tut.wait = null; w.p.rec = w.p.queue = 0; } else return; }
      const p = w.p, T = w.T;
      const ease = w.tut ? 0.55 : m.slow; w.ts = ease < 1 && T.st === 'fly' && T.ttc < 0.42 && p.young <= 0 ? ease : 1; dt *= w.ts;
      w.t += dt; w.phaseT += dt; if (w.phase !== 'bitti' && w.phase !== 'oldu') run.ist.sure += dt;
      // Güneş dedeyi seviyor: hangi yandan yakınsa oradan dolanıp sarılmaya gelir.
      // Görürse heyecanlanır, horoz öterse coşar, tabut inince telaşlanır; balçık yerse yerinde sayar.
      if (w.boost > 0) w.boost = Math.max(0, w.boost - dt); if (w.mud > 0) w.mud = Math.max(0, w.mud - dt);
      if (p.lit && p.young <= 0 && w.phase !== 'bitti') { if (w.sunSee <= 0 && w.t - (w.sunSaid || -9) > 5) { w.sunSaid = w.t; say('gordu'); } w.sunSee = 1.1; } else if (w.sunSee > 0) w.sunSee -= dt;
      const ds = angDiff(w.sunA, p.a); if (Math.abs(ds) < Math.PI - 0.3) w.sunDir = sign(ds);
      const calm = w.phase === 'bitti' || w.phase === 'oldu' ? 0.25 : w.mud > 0 ? 0 : (w.boost > 0 ? 3 : w.sunSee > 0 ? 1.7 : 1) * (w.phase === 'tabut' ? 1.35 + Math.min(1.6, w.phaseT * 0.05) : 1 + Math.min(0.8, w.t * 0.006)) * (w.tut ? 0.3 : 1);
      w.sunK += (calm - w.sunK) * Math.min(1, dt * 3.2); w.sunV += (w.sunDir * w.sunW * w.sunK - w.sunV) * Math.min(1, dt * 2.6); w.sunA = wrap(w.sunA + w.sunV * dt);
      if (w.tut && w.tut.step < 7) w.sunA = wrap(w.sunA + angDiff(w.sunA, wrap(p.a + Math.PI)) * Math.min(1, dt * 1.6));
      setSuns(); occluders();
      if (m.k('balcik') && w.phase !== 'bitti' && w.phase !== 'oldu') { w.mudT -= dt; if (w.mudT <= 0) { w.mudT = 20 / m.k('balcik'); w.mud = 5; say('balcik'); } }
      if (w.phase !== 'oldu') { stepPlayer(dt, inp); if (w._tap > 0) { w._tap = 0; tap(); } }
      w.cones.length = 0; stepBoss(dt); stepPeople(dt); if (w.phase !== 'oldu') stepTooth(dt); stepHelpers(dt); stepShots(dt); stepBus(dt); stepHalay(dt); stepFairy(dt); stepCoffin(dt);
    };
    occluders();
    if (w.boss) say('bossGeldi', { tip: w.boss.tip });
    return w;
  }

  DD.Sim = { create, newRun, mods, K, MOUTH };
})(typeof globalThis !== 'undefined' ? globalThis : window);
