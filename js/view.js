/* Sahne: simülasyonun durumunu çizer, olayları efekte çevirir.
   Kamera Drakula'yı hep tepede tutar, gezegen altında döner. */
(function (DD) {
  'use strict';
  const { TAU, clamp, lerp, damp, wrap, angDiff, sign, ease } = DD.U, { pack, packFx } = DD.GL, G = DD.Rig, D = DD.Data;
  const LIT = packFx(1, 0, false), RAW = packFx(0, 0, false), ADD = packFx(0, 0, true), WHITE = 0xffffffff;
  const hex = (h, a) => { const c = D.rgb(h); return pack(c[0], c[1], c[2], a === undefined ? 1 : a); };
  // paketli iki rengi karıştır
  const mix = (a, b, t) => { const u = 1 - t; return (((a & 255) * u + (b & 255) * t) | 0 | ((((a >>> 8) & 255) * u + ((b >>> 8) & 255) * t) | 0) << 8 | ((((a >>> 16) & 255) * u + ((b >>> 16) & 255) * t) | 0) << 16 | ((((a >>> 24) & 255) * u + ((b >>> 24) & 255) * t) | 0) << 24) >>> 0; };
  const fade = (c, a) => ((c & 0xffffff) | ((a * 255 & 255) << 24)) >>> 0;
  const add = (c, a) => { if (a > 1) a = 1; const r = (c & 255) * a, g = ((c >>> 8) & 255) * a, b = ((c >>> 16) & 255) * a; return ((255 << 24) | ((b | 0) << 16) | ((g | 0) << 8) | (r | 0)) >>> 0; };

  const COL = {
    ink: hex('#2b1036'), cream: hex('#fff1d6'), white: WHITE,
    dostG: hex('#d8ccff'), dostD: hex('#2b1036'), tehG: hex('#ff8d5e'), tehD: hex('#a3122f'), odulG: hex('#ffd447'), odulD: hex('#a85c00'), deG: WHITE, deD: hex('#2b1036'),
    kan: hex('#ff3358'), kanK: hex('#b0143c'), sari: hex('#ffd447'), turuncu: hex('#ff8a2b'), yesil: hex('#9be36a'), koku: hex('#b6dd52'), mavi: hex('#8ff0ff'), pembe: hex('#ff9fc0'), mor: hex('#b98cf0'), gri: hex('#c9bcdc'), tas: hex('#8a7a96'),
  };

  const V = DD.View = { w: null, zoomK: 1, shake: 0, quality: 1, onEvent: null };
  let R, cv, W = 0, H = 0, dpr = 1, atlas = null, time = 0, S = 1, cx = 0, cy = 0, rot = 0, camA = -Math.PI / 2, zoom = 1, sunPos = { x: 0, y: -400 }, moonPos = { x: 0, y: 300 }, fill = 0, fillV = 0, slosh = 0, sloshV = 0, beat = 0, palNow = null, palTo = null, palT = 1;
  let ringT = 0, hurtT = 0, dim = 0;

  /* ============ kurulum ============ */
  V.init = canvas => {
    cv = canvas; R = DD.GL.create(canvas); if (!R) return false;
    R.onRestore = () => { bakeAtlas(); if (V.w) soil(V.w); R.setStars(DD.Art.drawStars(11)); };
    R.setStars(DD.Art.drawStars(11)); return true;
  };
  let atlasScale = 0;
  function bakeAtlas() {
    const want = clamp(baseScale() * dpr * 1.12, 1.6, 5.2); atlasScale = want;
    atlas = DD.Art.build(want, Math.min(4096, R.maxTexture()));
    for (const k in atlas.map) if (k[k.length - 1] !== '~' && atlas.map[k + '~']) atlas.map[k].o = atlas.map[k + '~'];
    R.setAtlas(atlas.canvas); G.init(R, atlas.map); V.atlas = atlas; atlas.canvas = null;
  }
  const radius = () => V.w ? V.w.R : 128;
  const baseScale = () => Math.min(W / (2 * (radius() + 66)), H / (2 * (radius() + 74)));
  V.resize = (w, h, ratio) => {
    W = w; H = h; dpr = ratio; R.resize(Math.round(w * dpr), Math.round(h * dpr)); layout();
    const want = clamp(baseScale() * dpr * 1.12, 1.6, 5.2); if (!atlas || want > atlasScale * 1.25) bakeAtlas();
  };
  V.rebake = () => bakeAtlas();
  let baseCy = 0;
  function layout() { S = baseScale(); cx = W / 2; const need = (radius() + 118) * S + 8; baseCy = H > W * 1.25 ? clamp(H * 0.425, Math.min(need, H * 0.5), H * 0.5) : H * 0.52; }
  function soil(w) { const px = Math.min(1024, Math.ceil((w.R + 9) * 2 * S * dpr)); R.setSoil(DD.Art.drawSoil(w.tema.soil, w.R, w.R + 9, core(w), Math.max(512, px), w.R * 31 + w.tema.ad.length)); }
  const core = w => w.R * 0.47;

  V.setWorld = w => {
    V.w = w; layout(); if (!cyCur) { cyCur = baseCy; } soil(w); camA = w.p.a; palTo = w.tema.rgb; if (!palNow) palNow = clonePal(palTo); palT = 0; fill = 0; fillV = 0; P.length = 0; ghosts.length = 0; pops.length = 0; bubbles.length = 0; rings.length = 0; arcs.length = 0; capeInit = false; coffinAnim = 0; intro = 1; outro = 0; hurtT = 0;
    sunDirNow = null; ringT = 0; blasts.length = 0;
  };
  function clonePal(p) { const r = {}; Object.keys(p).forEach(k => { r[k] = p[k].slice(); }); return r; }
  let intro = 0, outro = 0, coffinAnim = 0, sunDirNow = null, cyCur = 0, titleK = 0;
  V.title = false; V.pad = V.ust = V.alt = 0; // pad: girişte fazladan düğmenin yeri. ust, alt: çentikli telefonun payı
  // Giriş: logo üstte, düğmeler altta kalsın; gezegen araya sığsın
  const titleTop = () => Math.min(W * 0.92, 400, H * 0.58) * 0.5 + Math.min(18, H * 0.015) + 14 + V.ust, titleBot = () => H - (H < 700 ? 262 : 292) - V.pad - V.alt;
  const titleZoom = () => H > W ? clamp((titleBot() - titleTop()) / (2 * (radius() + 58) * S), 0.45, 1) : 0.9, titleCy = () => H > W ? titleTop() + (radius() + 58) * S * titleZoom() + 4 : H * 0.52;
  V.outro = v => { outro = v; };
  V.intro = v => { intro = v; };
  V.kick = (x) => { V.shake = Math.max(V.shake, x); };
  // Ekran noktası (CSS pikseli) <- kamera noktası
  V.toScreen = (x, y) => [cx + x * zoom * S, cyNow() + y * zoom * S];
  const cyNow = () => cyCur;
  V.lost = () => !R || R.lost;
  V.info = () => ({ S, cx, cy: baseCy, quads: R.stats.quads, atlas: atlas && atlas.size, scale: atlas && atlas.scale });

  /* ============ parçacıklar ============ */
  const P = [], MAXP = 420, ghosts = [], pops = [], bubbles = [], rings = [], arcs = [], blasts = [];
  // kamera uzayında konum
  const X = (a, h) => Math.cos(a + rot) * (V.w.R + h), Y = (a, h) => Math.sin(a + rot) * (V.w.R + h);
  function part(o) { if (!dt0) return o; if (P.length > MAXP) P.shift(); o.t = 0; o.life = o.life || 0.6; o.r = o.r || 0; o.vr = o.vr || 0; o.g = o.g || 0; o.s0 = o.s0 === undefined ? 1 : o.s0; o.s1 = o.s1 === undefined ? 0 : o.s1; o.n = o.n || 'yuvar'; o.c = o.c === undefined ? WHITE : o.c; P.push(o); return o; }
  function burst(a, h, n, fn) { const x = X(a, h), y = Y(a, h), up = a + rot; for (let i = 0; i < n; i++) part(fn(x, y, up, i)); }
  const rnd = (a, b) => a + Math.random() * (b - a), rp = a => a[Math.floor(Math.random() * a.length)];
  function pop(txt, a, h, o) { o = o || {}; pops.push({ txt, a, h, t: 0, life: o.life || 0.9, s: o.s || 1, c: o.c === undefined ? COL.cream : o.c, o: o.o === undefined ? COL.ink : o.o, r: rnd(-0.09, 0.09), vy: o.vy === undefined ? 34 : o.vy }); if (pops.length > 12) pops.shift(); }
  function bubble(P0, txt, life) { if (!P0) return; for (const b of bubbles) if (b.P === P0) { b.t = b.txt === txt ? Math.min(b.t, 0.14) : 0; b.txt = txt; b.life = life || 1.3; return; } bubbles.push({ P: P0, txt, t: 0, life: life || 1.3 }); if (bubbles.length > 4) bubbles.shift(); }
  const say = (P0, k, p) => { if (Math.random() < (p === undefined ? 1 : p)) bubble(P0, rp(D.SOZ[k])); };

  /* ============ olay -> efekt ============ */
  const pan = a => clamp(Math.cos(a + rot) * 0.8, -0.8, 0.8);
  function dust(a, n) { burst(a, 1, n, (x, y, up) => { const s = rnd(-1, 1); return { n: 'puf', x, y, vx: Math.cos(up) * rnd(8, 34) - Math.sin(up) * s * 46, vy: Math.sin(up) * rnd(8, 34) + Math.cos(up) * s * 46, life: rnd(0.25, 0.5), s0: rnd(0.35, 0.6), s1: 0.05, c: fade(COL.cream, 0.85), lit: 1 }; }); }
  function bloodTo(a, h, n) { burst(a, h, n, (x, y, up) => ({ n: 'damla', x, y, vx: Math.cos(up) * rnd(30, 120) + rnd(-80, 80), vy: Math.sin(up) * rnd(30, 120) + rnd(-80, 80), life: rnd(0.45, 0.75), s0: rnd(0.8, 1.25), s1: 0.55, home: 1, al: 1 })); }
  function stars(a, h, n, c) { burst(a, h, n, (x, y) => { const q = rnd(0, TAU), v = rnd(60, 190); return { n: 'yildiz', x, y, vx: Math.cos(q) * v, vy: Math.sin(q) * v, drag: 4, life: rnd(0.3, 0.55), s0: rnd(0.7, 1.2), s1: 0, vr: rnd(-8, 8), c: c || COL.sari }; }); }
  function ring(a, h, r0, r1, life, c, k) { rings.push({ x: X(a, h), y: Y(a, h), r0, r1, t: 0, life, c, k: k || 1 }); }

  V.event = e => {
    const w = V.w, A = V.silent ? SESSIZ : DD.Audio, p = w.p;
    switch (e.e) {
      case 'at': A.sfx('at', { pan: 0 }); dust(p.a, 3); break;
      case 'salla': break;
      case 'vole': {
        const tam = e.q === 2; A.sfx(tam ? 'tam' : 'vole', { lv: e.lv }); V.shake = Math.max(V.shake, tam ? 5 : 2.4); zoomP = tam ? 0.05 : 0.02;
        ring(p.a, 30, 8, tam ? 62 : 38, tam ? 0.36 : 0.24, tam ? COL.sari : COL.cream, tam ? 1.5 : 1); if (tam) { stars(p.a, 30, 9, COL.sari); ring(p.a, 30, 4, 92, 0.5, COL.turuncu, 0.7); }
        const soz = tam && !e.ust && e.lv < 3 ? rp(D.SOZ.tam) + ' ' : ''; if (e.q > 0) pop(soz + '×' + e.mult, p.a, 74, { s: soz ? 0.74 : 1.05 + Math.min(0.8, e.mult * 0.07), c: tam ? COL.sari : COL.cream, life: soz ? 1 : 0.8 });
        if (e.ust) pop(e.ust + ' KERE ÜST ÜSTE!', p.a, 104, { s: 0.62, c: COL.sari, life: 1.2 }); if (e.q === 0) pop('ERKEN', p.a, 74, { s: 0.6, c: COL.gri }); break;
      }
      case 'iska': A.sfx('iska'); break;
      case 'baston': A.sfx('cekic'); V.shake = Math.max(V.shake, 2); break;
      case 'cakti': A.sfx('vole', { lv: 5 }); stars(e.a, e.h, 6, COL.cream); pop('İADE!', p.a, 72, { s: 0.75, c: COL.mavi }); V.shake = 3; break;
      case 'yakala': if (!e.sessiz) A.sfx('yakala'); chompT = 0.22; break;
      case 'aldi': case 'geriAldi': A.sfx('yakala'); chompT = 0.22; pop('KAPTIM!', p.a, 66, { s: 0.6, c: COL.pembe }); break;
      case 'banka': A.sfx('banka', { n: Math.min(9, 1 + Math.ceil(e.g / 9)) }); pop('+' + DD.U.fmt(e.g), p.a, 66, { s: clamp(0.62 + e.g / 160, 0.62, 1.5), c: COL.kan, o: COL.cream, life: 1.1 }); if (e.g > 14) bloodTo(p.a, 34, Math.min(16, 4 + e.g / 10)); break;
      case 'kendi': A.sfx('kendi'); V.shake = 5; hurtT = 0.12; stars(p.a, 34, 7, COL.pembe); pop(rp(D.SOZ.kendi), p.a, 70, { s: 0.52, c: COL.pembe, life: 1.5 }); break;
      case 'dustu': A.sfx('dus'); break;
      case 'tik': A.sfx('tik', { pan: pan(e.a) }); break;
      case 'isir': {
        A.sfx('isir', { n: e.n, pan: pan(e.a) }); if (Math.random() < 0.75) A.sfx('ay', { hz: e.P.A.hz, pan: pan(e.a) }); bloodTo(e.a, e.h, e.son ? 7 : 5); ring(e.a, e.h, 3, 24, 0.22, COL.cream, 1); V.shake = Math.max(V.shake, 1.3 + Math.min(3, e.lv * 0.35)); sloshV += 26 * (Math.random() < 0.5 ? -1 : 1); beat = 1;
        if (e.n > 2) pop(String(e.n), e.a, e.h + 24, { s: 0.5 + Math.min(0.75, e.n * 0.03), c: e.n > 9 ? COL.sari : COL.cream, life: 0.6 }); break;
      }
      case 'gitti': { const g = e.P, a = g.a; if (ghosts.length > 14) ghosts.shift(); const t = (g.a + rot), dir = e.dir || 1; ghosts.push({ P: g, x: X(a, g.h), y: Y(a, g.h), vx: Math.cos(t) * rnd(150, 210) - Math.sin(t) * dir * rnd(60, 160), vy: Math.sin(t) * rnd(150, 210) + Math.cos(t) * dir * rnd(60, 160), r: t + Math.PI / 2, t: 0, life: rnd(1.1, 1.5), spin: rnd(7, 13) * dir, wob: rnd(0, 9), how: e.how }); if (e.how === 'isirik') { A.sfx('pffrt', { pan: pan(a) }); if (Math.random() < 0.3) pop(rp(D.SOZ.isirik), a, 58, { s: 0.42, life: 0.9 }); } if (g.tip === 'horoz') burst(a, 20, 12, (x, y) => ({ n: 'damla', x, y, vx: rnd(-90, 90), vy: rnd(-90, 90), life: rnd(0.6, 1.1), s0: 0.9, s1: 0.4, vr: rnd(-6, 6), drag: 2, c: rp([COL.turuncu, COL.sari, COL.cream]) })); break; }
      case 'doydu': A.sfx('doydu'); pop('DOYDU!', e.a, 74, { s: 0.55, c: COL.pembe, life: 1 }); break;
      case 'zirh': A.sfx('zirh', { pan: pan(e.P.a) }); stars(e.P.a, 30, 6, COL.cream); pop(e.P.B ? 'ÖNDEN GEÇMEZ!' : 'BOYUNLUK!', e.P.a, 60, { s: 0.5, c: COL.mavi }); break;
      case 'koku': A.sfx('sarimsak', { pan: pan(e.P.a) }); pop('KOLYESİ KOPTU!', e.P.a, 60, { s: 0.5, c: COL.koku }); burst(e.P.a, 28, 8, (x, y) => ({ n: 'puf', x, y, vx: rnd(-60, 60), vy: rnd(-60, 60), drag: 3, life: 0.6, s0: 0.5, s1: 1.1, c: fade(COL.koku, 0.8) })); break;
      case 'kapti': A.sfx('cekic', { pan: pan(e.P.a) }); A.sfx('olmaz'); bubble(e.P, rp(D.SOZ.disciKap), 1.8); pop(e.P.B ? 'YANINA KOŞ, GERİ AL!' : 'DİŞİ KAPTI!', p.a, 72, { s: 0.6, c: COL.turuncu, life: 1.4 }); break;
      case 'atti': A.sfx('dus'); bubble(e.P, rp(D.SOZ.disciBirak), 1.6); break;
      case 'panik': say(e.P, 'korku', 0.2); break;
      case 'dissiz': A.sfx('olmaz'); bubble(e.P, rp(D.SOZ.dissiz), 1.5); break;
      case 'indir': if (Math.random() < 0.3) { A.sfx('korna', { pan: pan(e.a) }); bubble(w.bus, rp(D.SOZ.dolmus), 1.3); } break;
      case 'indi': A.sfx('kon', { pan: pan(e.P.a) }); dust(e.P.a, 3); if (e.P.tip === 'genc' || e.P.tip === 'bekci') say(e.P, e.P.tip, 0.5); break;
      case 'dolmus': A.sfx('korna'); A.sfx('zirh'); V.shake = 5; stars(e.a, e.h, 12, COL.sari); pop('HERKES İNSİN!', e.a, e.h + 24, { s: 0.7, c: COL.sari, life: 1.4 }); break;
      case 'halay': A.sfx('korna'); break;
      case 'halayBitti': if (e.all) { A.sfx('kazan'); V.shake = 7; stars(p.a, 40, 16, COL.sari); pop('HALAY DAĞILDI!', p.a, 92, { s: 0.85, c: COL.sari, life: 1.7 }); } break;
      case 'takildi': A.sfx('kon'); stars(e.P.a, 12, 4, COL.cream); pop('İPE TAKILDI', e.P.a, 54, { s: 0.42 }); break;
      case 'tel': A.sfx('zirh'); arcs.push({ a: e.a, b: e.b, h: e.h, t: 0 }); break;
      case 'nisan': A.sfx('kurul', { pan: pan(e.P.a) }); say(e.P, 'avci', 0.35); break;
      case 'yay': A.sfx('yay', { pan: pan(e.P.a) }); break;
      case 'saplandi': A.sfx('kon', { pan: pan(e.a) }); break;
      case 'kazikladi': A.sfx('cekic', { pan: pan(e.P.a) }); A.sfx('ay', { hz: e.P.A.hz }); pop(e.kendi ? 'KENDİ KAZIĞI!' : 'KAZIK!', e.P.a, 62, { s: 0.6, c: COL.sari, life: 1.2 }); V.shake = 3; break;
      case 'kol': say(e.P, 'sarim', 0.35); break;
      case 'kolAtti': A.sfx('iska', { pan: pan(e.P.a) }); break;
      case 'patladi': A.sfx('sarimsak', { pan: pan(e.a) }); burst(e.a, 6, 9, (x, y, up) => ({ n: 'puf', x, y, vx: Math.cos(up) * rnd(10, 50) + rnd(-50, 50), vy: Math.sin(up) * rnd(10, 50) + rnd(-50, 50), drag: 3, life: rnd(0.4, 0.8), s0: 0.6, s1: 1.2, c: fade(COL.koku, 0.75) })); break;
      case 'bitki': A.sfx('sarimsak'); pop('ÖĞK!', p.a, 62, { s: 0.55, c: COL.koku }); break;
      case 'terlikHazir': A.sfx('kurul', { pan: pan(e.P.a) }); break;
      case 'terlik': A.sfx('iska', { pan: pan(e.P.a) }); bubble(e.P, rp(D.SOZ.terlik), 1.4); break;
      case 'terlikYedi': A.sfx('cekic'); A.sfx('dede'); V.shake = 4; stars(p.a, 34, 6, COL.pembe); pop('TERLİK!', p.a, 72, { s: 0.7, c: COL.pembe }); break;
      case 'ucanTerlik': A.sfx('iska'); arcs.push({ a: e.a, b: e.b, h: 26, t: 0, tip: 'terlik' }); break;
      case 'sarj': A.sfx('sarj', { pan: pan(e.P.a) }); say(e.P, 'turist', 0.35); break;
      case 'flas': A.sfx('flas', { pan: pan(e.P.a) }); blasts.push({ a: e.P.a, face: e.P.face, t: 0, life: 0.28, len: 92 }); break;
      case 'horozHazir': A.sfx('tik', { pan: pan(e.P.a) }); break;
      case 'gordu': sunMood = 1; break;
      case 'balcik': A.sfx('sarimsak'); bubble(SUN, rp(D.SOZ.gunesBalcik), 2); break;
      case 'horoz': A.sfx('horoz', { pan: pan(e.P.a) }); bubble(e.P, rp(D.SOZ.horoz), 1.5); if (Math.random() < 0.5) bubble(SUN, rp(D.SOZ.gunesHoroz), 1.6); sunMood = 1; ring(e.P.a, 26, 10, 80, 0.6, COL.turuncu, 1); break;
      case 'sus': pop('SUSTURDUN!', e.P.a, 64, { s: 0.7, c: COL.sari, life: 1.2 }); break;
      case 'disciDondu': say(e.P, 'disci', 0.3); break;
      case 'zipla': A.sfx('zipla'); dust(p.a, 4); sq = -0.22; break;
      case 'kon': if (e.v > 60) { A.sfx('kon'); dust(p.a, 5); sq = 0.26; } break;
      case 'hasar': A.sfx(['gunes', 'flas', 'fener', 'ayna'].includes(e.cause) ? 'yan' : 'hasar'); A.sfx('dede'); V.shake = 9; hurtT = 0.3; stars(p.a, 30, 8, COL.kan); if (e.cause === 'gunes') { sunMood = 1; sunWord = 0; bubble(SUN, w.run.hp > 0 ? 'GÜNAYDIN!' : rp(D.SOZ.gunes), 1.6); } break;
      case 'oldu': A.sfx('hasar'); V.shake = 14; hurtT = 0.6; dieFx(); break;
      case 'sik': A.sfx('kalkan'); ring(p.a, 26, 8, 90, 0.6, COL.sari, 2); pop('DİŞİNİ SIKTIN!', p.a, 74, { s: 0.75, c: COL.sari, life: 1.6 }); break;
      case 'can': A.sfx('can'); pop('+1 CAN', p.a, 76, { s: 0.6, c: COL.pembe, life: 1.2 }); break;
      case 'ofke': pop('KAN BEYNİNE SIÇRADI!', p.a, 84, { s: 0.55, c: COL.kan, o: COL.cream, life: 1.4 }); break;
      case 'barDolu': A.sfx('al'); break;
      case 'genc': A.sfx('genc'); V.shake = 8; zoomP = 0.1; ring(p.a, 26, 6, 150, 0.6, COL.sari, 2.4); ring(p.a, 26, 6, 110, 0.45, COL.kan, 2); stars(p.a, 30, 18, COL.sari); pop('DELİKANLI!', p.a, 86, { s: 1.1, c: COL.sari, life: 1.5 }); break;
      case 'yasli': A.sfx('yasli'); burst(p.a, 24, 14, (x, y) => ({ n: 'puf', x, y, vx: rnd(-90, 90), vy: rnd(-90, 90), drag: 3, life: rnd(0.4, 0.8), s0: 1, s1: 0.2, c: fade(COL.gri, 0.9) })); bubble(DEDE, rp(D.SOZ.dede), 1.6); break;
      case 'atil': A.sfx('iska'); dust(p.a, 6); break;
      case 'gargara': A.sfx('sarimsak'); ring(e.a, 20, 10, e.r, 0.35, COL.mavi, 2); burst(e.a, 28, 14, (x, y, up) => ({ n: 'yuvar', x, y, vx: rnd(-150, 150), vy: Math.sin(up) * rnd(20, 90) + rnd(-40, 40), g: 260, life: rnd(0.35, 0.6), s0: rnd(0.2, 0.42), s1: 0.1, c: rp([COL.mavi, COL.white]) })); break;
      case 'tokat': A.sfx('cekic'); ring(e.a, 26, 8, e.r + 14, 0.32, COL.turuncu, 2.4); pop('OSMANLI TOKADI!', p.a, 96, { s: 0.6, c: COL.turuncu, life: 1.1 }); break;
      case 'kirdi': stars(e.a, e.h, 5, COL.cream); A.sfx('cekic'); break;
      case 'periGeldi': A.sfx('peri'); A.sfx('kahkaha'); pop('DİŞ PERİSİ GELİYOR!', p.a, 84, { s: 0.55, c: COL.pembe, life: 1.5 }); break;
      case 'periKapti': A.sfx('peri'); pop('PERİYİ YAKALA!', p.a, 72, { s: 0.6, c: COL.pembe, life: 1.4 }); if (w.fairy) bubble(w.fairy, rp(D.SOZ.peri), 1.6); break;
      case 'periBirakti': bubble(w.fairy, rp(D.SOZ.periBirak), 1.6); A.sfx('dus'); break;
      case 'periVurdu': A.sfx('yakala'); A.sfx('peri'); stars(e.a, e.h, 8, COL.pembe); break;
      case 'tabut': A.sfx('uyari'); sunMood = 1; bubble(SUN, rp(D.SOZ.gunesKalk), 2); break;
      case 'tabutIndi': A.sfx('tabut', { pan: pan(e.a) }); V.shake = 8; dust(e.a, 12); break;
      case 'girdi': A.sfx('kapak'); coffinAnim = 0.001; break;
      case 'bossGeldi': break;
      case 'laf': bubble(e.P, rp(D.SOZ[e.k]), 1.7); break;
      case 'bossHazir': A.sfx(e.tip === 'gaz' ? 'uyari' : e.tip === 'aynaHazir' ? 'sarj' : e.tip[0] === 'd' || e.tip === 'paraHazir' ? 'peri' : 'kurul', { pan: pan(e.a) }); break;
      case 'bossYara': A.sfx('isir', { n: 4 }); A.sfx('ay', { hz: w.boss ? w.boss.B.hz : 120 }); V.shake = e.k >= 1 ? 7 : 2; bloodTo(e.a, e.h + 26, e.k >= 1 ? 10 : 3); ring(e.a, e.h + 26, 6, 50, 0.3, COL.cream, 1.6); break;
      case 'bossOldu': A.sfx('kazan'); V.shake = 16; stars(e.a, e.h + 26, 26, COL.sari); ring(e.a, e.h + 20, 10, 170, 0.8, COL.sari, 3); bloodTo(e.a, e.h + 26, 24); break;
      case 'paraAtti': A.sfx('banka', { n: 5 }); break;
    }
    if (V.onEvent) V.onEvent(e);
  };
  const SUN = { sun: true }, DEDE = { dede: true }, SESSIZ = { sfx() {}, loop() {} };
  let sunGlow = 1, zoomP = 0, chompT = 0, sunMood = 0, sq = 0, ashes = 0;
  function dieFx() { ashes = 1; burst(V.w.p.a, 20, 34, (x, y, up) => ({ n: 'puf', x: x + rnd(-10, 10), y: y + rnd(-16, 16), vx: Math.cos(up) * rnd(10, 100) + rnd(-60, 60), vy: Math.sin(up) * rnd(10, 100) + rnd(-60, 60), drag: 2.4, life: rnd(0.6, 1.5), s0: rnd(0.3, 0.8), s1: 0.1, c: rp([COL.gri, COL.tas, COL.cream]) })); }

  /* ============ metin (atlas harfleri) ============ */
  // sahne: 'g' = afiş harfi (dış çizgili), 'y' = konuşma harfi
  function textW(s, f) { let x = 0; for (let i = 0; i < s.length; i++) { const m = DD.Art.glyph[f + s[i]]; x += m ? m : 5; } return x; }
  function text(s, x, y, r, sc, f, c, o) {
    const A = DD.Art.glyph, w = textW(s, f) * sc, k = Math.cos(r), q = Math.sin(r);
    if (o !== undefined) { let u = -w / 2; for (let i = 0; i < s.length; i++) { const n = f + s[i], adv = A[n]; if (adv) { const m = atlas.map[n]; if (m && m.o) { const px = u + adv * sc / 2; drawEntry(m.o, x + px * k, y + px * q, r, sc, o); } u += adv * sc; } else u += 5 * sc; } }
    let u = -w / 2; for (let i = 0; i < s.length; i++) { const n = f + s[i], adv = A[n]; if (adv) { const m = atlas.map[n]; if (m) { const px = u + adv * sc / 2; drawEntry(m, x + px * k, y + px * q, r, sc, c); } u += adv * sc; } else u += 5 * sc; }
    return w;
  }
  function drawEntry(m, x, y, r, sc, c) { const k = Math.cos(r) * sc, s = Math.sin(r) * sc; R.quad(k * m.x0 - s * m.y0 + x, s * m.x0 + k * m.y0 + y, k * m.x1 - s * m.y0 + x, s * m.x1 + k * m.y0 + y, k * m.x1 - s * m.y1 + x, s * m.x1 + k * m.y1 + y, k * m.x0 - s * m.y1 + x, s * m.x0 + k * m.y1 + y, m.u0, m.v0, m.u1, m.v1, c, RAW); }

  /* ============ karakter çizimleri ============ */
  const place = (a, h, face, s, tilt) => { const al = a + rot; G.set(Math.cos(al) * (V.w.R + h), Math.sin(al) * (V.w.R + h), al + Math.PI / 2 + (tilt || 0), (s || 1) * face, s || 1); };
  const litK = (a, h) => V.w.litAt(a, h) ? 1 : 0;
  function outlineOf(P0, kind) { const l = P0.lk === undefined ? litK(P0.a, 16) : P0.lk; return kind === 'tehdit' ? mix(COL.tehG, COL.tehD, l) : kind === 'odul' ? mix(COL.odulG, COL.odulD, l) : mix(COL.dostG, COL.dostD, l); }

  const NECKS = {};
  function human(q) {
    const id = q.tip, A = q.A, run = clamp(Math.abs(q.v) / 34, 0, 1.25), ph = q.wp || 0, s = Math.sin(ph), fall = q.st === 'fall', pan0 = q.panic > 0 || fall, stun = q.stun > 0 || q.froze > 0;
    const dans = q.halay !== undefined && !fall && !stun ? time * 6.6 : 0, bob = dans ? Math.abs(Math.sin(dans)) * 4.6 : Math.abs(Math.cos(ph)) * 1.7 * run, lean = pan0 ? 0.1 * run : 0.03 * run, legA = fall ? 0.5 * Math.sin(time * 14) : dans ? Math.sin(dans) * 0.75 : s * 0.62 * run;
    const breathe = Math.sin(time * 2.4 + (q.id || 0)) * 0.5;
    G.tr(0, -bob); G.rot(lean + (stun ? Math.sin(time * 9 + q.id) * 0.09 : 0));
    let aB = -s * 0.75 * run + 0.18, aF = s * 0.75 * run - 0.2;
    if (pan0) { aB = 2.7 + Math.sin(time * 26) * 0.35; aF = -2.7 + Math.cos(time * 26) * 0.35; }
    if (dans) { aB = 1.75; aF = q.halay === 0 ? -2.75 + Math.sin(dans * 2) * 0.35 : -1.75; }
    if (q.tel > 0) { if (id === 'avci') aF = -1.45; else if (id === 'sarim' || id === 'teyze') aF = -2.7; else if (id === 'turist') aF = -1.9; }
    if (id === 'avci' && q.tel <= 0 && !pan0) aF = -0.9 + s * 0.15; if (id === 'bekci' && !pan0) aF = -1.05 + Math.sin(time * 1.6) * 0.06; if (id === 'genc' && !pan0 && !dans) aF = -1.5; if (q.hold > 0) aF = -1.9; if (id === 'disci' && q.hold <= 0 && !pan0) aF = -1.25 + Math.sin(time * 5) * 0.12; if (id === 'turist' && q.tel <= 0 && !pan0) aF = -0.8;
    // bacaklar
    G.save(); G.tr(-2.8, -11); G.rot(legA); G.spr('b_' + id); G.restore();
    G.save(); G.tr(2.8, -11); G.rot(-legA); G.spr('b_' + id); G.restore();
    if (id === 'teyze') { G.save(); G.tr(0, -11); G.rot(Math.sin(ph) * 0.05 * run); G.spr('etek'); G.restore(); }
    // arka kol
    G.save(); G.tr(-5, -22); G.rot(aB); G.spr('k_' + id); G.restore();
    if (A.boyun) { G.save(); G.tr(0.5, -23); G.spr(A.boyun); G.restore(); }
    G.save(); G.tr(0, -11); G.spr('g_' + id); G.restore();
    if (id === 'hasta' && q.zirh > 0) { G.save(); G.tr(0.5, -23.4); G.spr('boyun_ask'); G.restore(); }
    if (id === 'sarim' && !q.kopuk) { G.save(); G.tr(0.5, -22); G.spr('kolye'); G.restore(); }
    // kafa
    G.save(); G.tr(0.5, -31 + breathe * 0.5); G.rot((pan0 ? Math.sin(time * 22) * 0.1 : Math.sin(time * 1.3 + (q.id || 0)) * 0.05) + (id === 'genc' && !pan0 ? 0.16 : 0) + (stun ? Math.sin(time * 7) * 0.16 : 0));
    G.spr('h_' + id); if (!G.outline) { if (stun) G.spr('yuz_sersem'); else if (pan0 || q.kork) G.spr('yuz_korku'); if (q.bit) G.spr('isirik'); }
    G.restore();
    // ön kol + elindeki
    G.save(); G.tr(5, -22); G.rot(aF); G.spr('k_' + id); G.tr(0.6, 10);
    if (dans) { if (q.halay === 0) { G.rot(-aF + Math.sin(dans * 2) * 0.9); G.spr('mendil'); } } else if (id === 'avci') { G.rot(-aF); G.spr('arbalet'); } else if (id === 'disci' && !(q.hold > 0)) { G.rot(-aF + 0.5 + Math.sin(time * 9) * 0.1); G.spr('kerpeten'); } else if (id === 'bekci') { G.rot(-aF + 0.05); G.spr('fener'); } else if (id === 'genc') { G.rot(-aF + 0.2); G.spr('telefon'); } else if (id === 'teyze' && q.tel <= 0) { G.rot(-aF); G.spr('poset'); } else if (id === 'teyze') { G.rot(-aF); G.spr('terlik'); } else if (id === 'turist') { G.rot(-aF); G.spr('kamera'); } else if (id === 'sarim' && q.tel > 0) { G.rot(-aF); G.spr('sarimsak'); }
    G.restore();
  }
  function rooster(q) {
    const run = clamp(Math.abs(q.v) / 26, 0, 1.2), ph = (q.wp || 0) * 1.5, s = Math.sin(ph), crow = q.tel > 0 ? 1 - q.tel / 0.95 : V.w.crow > 0 && q.act > 3 ? 1 : 0;
    G.tr(0, -Math.abs(Math.cos(ph)) * 1.2 * run); G.save(); G.tr(-1, -9); G.rot(s * 0.7 * run); G.spr('horoz_a'); G.restore(); G.save(); G.tr(3, -9); G.rot(-s * 0.7 * run); G.spr('horoz_a'); G.restore();
    G.save(); G.tr(0, -8); G.rot(-crow * 0.3); G.spr('horoz_g'); G.restore(); G.save(); G.tr(6, -16); G.rot(-crow * 0.55 + Math.sin(ph * 2) * 0.1 * run + (crow ? Math.sin(time * 40) * 0.06 : 0)); G.sc(1, 1 + crow * 0.22); G.spr('horoz_b'); G.restore();
  }
  const nk = new Float32Array(16);
  function giraffe(q) {
    const run = clamp(Math.abs(q.v) / 26, 0, 1.2), s = Math.sin(q.wp || 0), sway = Math.sin(time * 1.5 + q.id) * 0.06 + (q.panic > 0 ? Math.sin(time * 16) * 0.05 : 0);
    [[-11, 0.5], [8, -0.5]].forEach(l => { G.save(); G.tr(l[0], -14); G.rot(s * l[1] * run); G.spr('zurafa_a'); G.restore(); });
    G.save(); G.tr(0, -14 - Math.abs(s) * run); G.spr('zurafa_g'); G.restore();
    [[-8, -0.5], [11, 0.5]].forEach(l => { G.save(); G.tr(l[0], -14); G.rot(s * l[1] * run); G.spr('zurafa_a'); G.restore(); });
    for (let i = 0; i < 6; i++) { const k = i / 5, lx = 9 + k * 9 + Math.sin(k * 2.4) * sway * 60, ly = -76 + (1 - k) * 0 + (k === 0 ? 48 : 48 * (1 - k)); nk[i * 2] = G.px(lx, ly); nk[i * 2 + 1] = G.py(lx, ly); }
    const o = G.outline; G.strip(o ? 'px' : 'zurafa_n', nk, 6, i => 4.6 - i * 0.22, o ? outlineOf(q, 'odul') : WHITE, o ? RAW : LIT, o ? 1.7 : 0);
    const hx = 18 + Math.sin(2.4) * sway * 60; G.save(); G.tr(hx, -76); G.rot(sway * 2); G.spr('zurafa_b'); G.restore();
  }
  function fairyRig(q, big) {
    const f = Math.sin(time * 34) * 0.42, act = q.act2 || 0; G.tr(0, Math.sin(time * 4) * 1.6);
    G.save(); G.tr(-2, -6); G.rot(-1.9 - f); G.spr('peri_k'); G.restore(); G.save(); G.tr(2, -6); G.rot(-0.2 + f); G.spr('peri_k'); G.restore();
    G.save(); G.tr(-2, 6); G.rot(0.2 + Math.sin(time * 5) * 0.15); G.spr('peri_a'); G.restore(); G.save(); G.tr(2, 6); G.rot(-0.1 + Math.sin(time * 5 + 1) * 0.15); G.spr('peri_a'); G.restore();
    G.save(); G.tr(-4, -8); G.rot(0.8 + Math.sin(time * 3) * 0.1); G.spr('peri_kol'); G.restore(); G.spr('peri_g');
    G.save(); G.tr(1, -13); G.rot(Math.sin(time * 2.2) * 0.06); G.spr('peri_b'); G.restore();
    G.save(); G.tr(5, -8); G.rot(-1 - act * 1.3 + Math.sin(time * 3.4) * 0.1); G.spr('peri_kol'); G.tr(0.5, 9); G.rot(1.3); G.spr('asa'); G.restore();
  }

  /* ---- Drakula: pelerin fiziği ---- */
  const CN = 7, cape = new Float32Array(CN * 2), capeP = new Float32Array(CN * 2), HN = 5, hat = new Float32Array(HN * 2), hatP = new Float32Array(HN * 2); let capeInit = false;
  function chain(pts, prev, n, ax, ay, len, dt, gx, gy, wx, wy, dragK) {
    const st = Math.min(dt, 0.033), it = 2, h = st / it;
    for (let q = 0; q < it; q++) {
      for (let i = 1; i < n; i++) { const x = pts[i * 2], y = pts[i * 2 + 1], vx = (x - prev[i * 2]) * dragK, vy = (y - prev[i * 2 + 1]) * dragK; prev[i * 2] = x; prev[i * 2 + 1] = y; const fl = Math.sin(time * 11 + i * 1.1) * 0.25 + 1; pts[i * 2] = x + vx + (gx + wx * fl) * h * h; pts[i * 2 + 1] = y + vy + (gy + wy * fl) * h * h; }
      pts[0] = ax; pts[1] = ay; prev[0] = ax; prev[1] = ay;
      for (let j = 0; j < 3; j++) for (let i = 1; i < n; i++) { let dx = pts[i * 2] - pts[i * 2 - 2], dy = pts[i * 2 + 1] - pts[i * 2 - 1]; const L = Math.sqrt(dx * dx + dy * dy) || 1, k = (L - len) / L; if (i === 1) { pts[2] -= dx * k; pts[3] -= dy * k; } else { pts[i * 2] -= dx * k * 0.5; pts[i * 2 + 1] -= dy * k * 0.5; pts[i * 2 - 2] += dx * k * 0.5; pts[i * 2 - 1] += dy * k * 0.5; } }
    }
  }
  let runPh = 0, dt0 = 0.016, swingA = 0;
  function dedeBody() {
    const p = V.w.p, gen = p.young > 0, run = clamp(Math.abs(p.v) / 120, 0, 1.3), s = Math.sin(runPh), air = !p.ground, bob = air ? 0 : Math.abs(Math.cos(runPh)) * (gen ? 3 : 2.1) * run, T = V.w.T, dizzy = p.stun > 0;
    const pre = gen ? 'dl_' : 'dr_', legA = air ? (p.vh > 0 ? 0.55 : 0.3) : s * (gen ? 1 : 0.72) * run, lean = gen ? 0.16 * run : 0.07 + 0.09 * run;
    G.tr(0, -bob); G.rot(lean + (dizzy ? Math.sin(time * 10) * 0.12 : 0));
    const o = G.outline;
    if (!gen) { G.save(); G.tr(1, -26); G.rot(-0.05); G.spr('dr_yaka'); G.restore(); }
    G.save(); G.tr(-3, -22); G.rot(gen ? 0.5 - s * 1 * run : 0.5 - s * 0.6 * run + (p.gliding ? 1.9 : 0)); G.spr(pre + 'kol'); G.restore();
    G.save(); G.tr(-3, -11.5); G.rot(legA); G.spr(pre + 'bacak'); G.restore(); G.save(); G.tr(3, -11.5); G.rot(air ? -legA * 0.8 : -legA); G.spr(pre + 'bacak'); G.restore();
    G.save(); G.tr(0, -11); G.spr(pre + 'govde'); G.restore();
    // kafa
    G.save(); G.tr(gen ? 1 : 3, gen ? -27 : -26 + Math.sin(time * 2.1) * 0.5); G.rot((gen ? 0 : 0.03) + Math.sin(runPh * 2) * 0.03 * run - (air ? clamp(p.vh / 900, -0.2, 0.25) : 0) + (chompT > 0 ? -Math.sin(chompT / 0.22 * Math.PI) * 0.3 : 0) + (dizzy ? Math.sin(time * 8) * 0.2 : 0));
    if (gen) G.spr('dl_bas'); else { G.spr(T.st === 'mouth' ? 'dr_bas1' : 'dr_bas0'); if (!o) { const bl = (time * 0.31) % 1; if (dizzy || bl > 0.965) G.spr('dr_kirp'); } }
    if (!gen) { G.save(); hatX = G.px(-4.6, -19.4); hatY = G.py(-4.6, -19.4); G.restore(); }
    G.restore();
    // ön kol ve baston: salladığında tam tur
    const sw = p.swing > 0 ? 1 - p.swing : 0, k = p.swing > 0 ? ease.outCubic(sw) : 0; let arm = gen ? -0.6 + s * 1 * run : -0.95 + s * 0.12 * run, can = 0;
    if (p.queue) { arm = 1.5; can = 1.5; } else if (p.swing > 0) { arm = 1.5 - k * 4.4; can = 1.6 - k * 4.2; } else if (p.gliding && !gen) arm = -2.2;
    if (p.dash > 0) arm = -1.7;
    G.save(); G.tr(4, -22); G.rot(arm); G.spr(pre + 'kol'); G.tr(0.8, 10);
    if (!gen) { G.rot(-arm + (p.swing > 0 || p.queue ? -can - 0.6 : air ? -0.5 : Math.sin(runPh) * 0.3 * run)); G.spr('dr_baston'); swX = G.px(0, 18); swY = G.py(0, 18); } G.restore();
  }
  let hatX = 0, hatY = 0, swX = 0, swY = 0, trailN = 0; const trail = new Float32Array(20);

  function drawHero(dt) {
    const w = V.w, p = w.p, gen = p.young > 0, al = p.a + rot, l = p.lkS = damp(p.lkS === undefined ? 0 : p.lkS, p.lit ? 1 : 0, 12, dt), oc = gen ? COL.sari : mix(COL.deG, COL.deD, l);
    if (ashes > 0) { ashes += dt; const a2 = Math.min(1, (ashes - 1) * 2); G.at('puf', X(p.a, 4), Y(p.a, 4), al, 1.5 * a2, 0.8 * a2, COL.tas, LIT); G.at('puf', X(p.a + 0.05, 2), Y(p.a + 0.05, 2), al, 1 * a2, 0.6 * a2, COL.gri, LIT); if (a2 >= 1) { const bl = (time * 0.7) % 1 > 0.92 ? 0.1 : 1; [[-0.028], [0.028]].forEach(q => { G.at('yuvar', X(p.a + q[0], 7), Y(p.a + q[0], 7), al + Math.PI / 2, 0.36, 0.42 * bl, WHITE, RAW); G.at('yuvar', X(p.a + q[0] + 0.006, 7), Y(p.a + q[0] + 0.006, 7), al + Math.PI / 2, 0.16, 0.2 * bl, COL.ink, RAW); }); } return; }
    if (w.phase === 'bitti' && w.phaseT > 0.16) return;
    const flick = p.inv > 0 && !gen && (time * 14 | 0) % 2 === 0; sq = damp(sq, 0, 11, dt); const sx = 1 + sq * 0.8, sy = 1 - sq;
    runPh += Math.abs(p.v) * dt * (p.ground ? 0.125 : 0.04); if (Math.abs(p.v) < 5 && p.ground) runPh = damp(runPh, Math.round(runPh / Math.PI) * Math.PI, 9, dt);
    // pelerin ve takke ucu
    const ux = Math.cos(al), uy = Math.sin(al), tx = -uy, ty = ux, f = p.face; place(p.a, p.h, f, 1.06); G.sc(sx, sy); const ax = G.px(-3.4, -24.5), ay = G.py(-3.4, -24.5);
    if (!capeInit) { capeInit = true; for (let i = 0; i < CN; i++) { cape[i * 2] = capeP[i * 2] = ax - ux * i * 4.6; cape[i * 2 + 1] = capeP[i * 2 + 1] = ay - uy * i * 4.6; } for (let i = 0; i < HN; i++) { hat[i * 2] = hatP[i * 2] = ax + ux * 18 - tx * f * i * 3; hat[i * 2 + 1] = hatP[i * 2 + 1] = ay + uy * 18 - ty * f * i * 3; } }
    const wind = -p.v * 9 - f * 240, lift = -p.vh * 5; chain(cape, capeP, CN, ax, ay, 4.7, dt, -ux * 620, -uy * 620, tx * wind + ux * lift, ty * wind + uy * lift, 0.93);
    // pelerin yere girmesin
    for (let i = 1; i < CN; i++) { const x = cape[i * 2], y = cape[i * 2 + 1], r = Math.sqrt(x * x + y * y), m = w.R + 2; if (r < m) { cape[i * 2] *= m / r; cape[i * 2 + 1] *= m / r; } }
    if (!flick) {
      const wd = p.gliding ? 17 : 7.6 + Math.min(4, Math.abs(p.v) * 0.02), cw = i => (4.6 + (wd - 4.6) * Math.sqrt(i / (CN - 1))) * -f, burn = clamp(p.burn, 0, 1);
      const cw2 = i => cw(i) - 1.7 * f; const cc = gen ? hex('#b38cff') : WHITE; G.strip('dr_pelerin_o', cape, CN, cw2, oc, RAW, 0); G.strip(p.vh < -20 || p.gliding ? 'dr_pelerin_ic' : 'dr_pelerin', cape, CN, cw, cc, LIT, 0);
      place(p.a, p.h, f, 1.06); G.sc(sx, sy); const fx = packFx(1, clamp(hurtT * 3, 0, 0.9), false); const bc = burn > 0.05 ? mix(WHITE, hex('#ff9a6a'), burn * 0.75) : WHITE; G.both(dedeBody, null, oc, bc, fx);
      if (!gen) { const hx = hatX, hy = hatY; chain(hat, hatP, HN, hx, hy, 3.7, dt, -ux * 420, -uy * 420, tx * wind * 0.8 + ux * lift * 0.7, ty * wind * 0.8 + uy * lift * 0.7, 0.9); const hw = i => 4.6 - i * 0.75; G.strip('px', hat, HN, hw, oc, RAW, 1.5); G.strip('dr_takke', hat, HN, hw, bc, LIT, 0); G.outlineAt('dr_ponpon', hat[8], hat[9], 0, 1, 1, oc); G.at('dr_ponpon', hat[8], hat[9], 0, 1, 1, WHITE, LIT); }
    } else { hatX = hatX || ax; }
    // baston izi
    if (p.swing > 0 && !gen) { trail.copyWithin(2, 0, 18); trail[0] = swX; trail[1] = swY; trailN = Math.min(10, trailN + 1); if (trailN > 2) G.strip('px', trail, trailN, i => 3.2 * (1 - i / trailN), fade(COL.cream, 0.5), RAW, 0); } else trailN = 0;
    // yanma
    if (p.burn > 0.08 && p.young <= 0) { if (Math.random() < p.burn * 0.9) { const h = rnd(4, 44); part({ n: 'alev', x: X(p.a, p.h + h) + rnd(-7, 7), y: Y(p.a, p.h + h) + rnd(-4, 4), vx: ux * rnd(20, 60), vy: uy * rnd(20, 60), r: al + Math.PI / 2, life: rnd(0.2, 0.42), s0: 0.35 + p.burn * 0.65, s1: 0.1 }); } if (Math.random() < 0.3) part({ n: 'puf', x: X(p.a, p.h + 40), y: Y(p.a, p.h + 40), vx: ux * 40 + rnd(-14, 14), vy: uy * 40 + rnd(-14, 14), life: 0.7, s0: 0.3, s1: 0.8, c: fade(COL.gri, 0.5) }); }
    if (gen && Math.random() < 0.6) part({ n: 'yildiz', x: X(p.a, p.h + rnd(4, 46)) + rnd(-9, 9), y: Y(p.a, p.h + rnd(4, 46)), vx: -tx * p.v * 0.3, vy: -ty * p.v * 0.3, life: 0.4, s0: rnd(0.4, 0.8), s1: 0, vr: 5, c: rp([COL.sari, COL.pembe, COL.mavi]) });
  }

  /* ---- takma diş ---- */
  function denture(x, y, r, s, flip, open, skin, oc) {
    const k = clamp(open, 0, 1) * 0.55; G.set(x, y, r, s * flip, s);
    if (oc) for (let q = 0; q < 2; q++) { const m = atlas.map[skin + (q ? '_a' : '_u')]; if (!m || !m.o) continue; G.save(); G.tr(-6, 0); G.rot(q ? k : -k); G.tr(6, 0); rawEntry(m.o, oc); G.restore(); }
    G.save(); G.tr(-6, 0); G.rot(k); G.tr(6, 0); rawEntry(atlas.map[skin + '_a'], WHITE); G.restore(); G.save(); G.tr(-6, 0); G.rot(-k); G.tr(6, 0); rawEntry(atlas.map[skin + '_u'], WHITE); G.restore();
  }
  function rawEntry(m, c) { R.quad(G.px(m.x0, m.y0), G.py(m.x0, m.y0), G.px(m.x1, m.y0), G.py(m.x1, m.y0), G.px(m.x1, m.y1), G.py(m.x1, m.y1), G.px(m.x0, m.y1), G.py(m.x0, m.y1), m.u0, m.v0, m.u1, m.v1, c, RAW); }
  const TR = 16, tr = new Float32Array(TR * 2); let trN = 0;
  function drawTeeth(dt) {
    const w = V.w, T = w.T, skin0 = w.run.takim; if (T.st === 'mouth') { trN = 0; return; }
    const al = T.a + rot, x = X(T.a, T.h), y = Y(T.a, T.h), hot = T.lv >= 4 ? 1 : 0, skin = hot && T.st === 'fly' ? 'disk' : skin0;
    if (T.st === 'fly') {
      // yörünge izi: dişin geçtiği yay
      const n = TR, back = clamp(0.32 + T.lv * 0.09, 0.3, 1.5); const col = T.lv >= 7 ? COL.mavi : hot ? COL.turuncu : T.lv >= 2 ? COL.sari : COL.pembe; const L = Math.min(back, T.trav);
      for (let i = 0; i < n; i++) { const a = T.a - T.dir * L * i / (n - 1); tr[i * 2] = X(a, T.h); tr[i * 2 + 1] = Y(a, T.h); }
      G.strip('px', tr, n, i => (5.4 + Math.min(4, T.lv * 0.5)) * (1 - i / (n - 1)), add(col, 0.42), ADD, 0); G.strip('px', tr, n, i => 2.4 * (1 - i / (n - 1)), add(COL.cream, 0.6), ADD, 0);
      G.at('isik', x, y, 0, 0.95 + hot * 0.4, 0.95 + hot * 0.4, add(col, 0.55), ADD); if (hot && Math.random() < 0.7) part({ n: 'alev', x: x + rnd(-4, 4), y: y + rnd(-4, 4), vx: 0, vy: 0, r: al + Math.PI / 2 - T.dir * 1.3, life: 0.28, s0: 0.8, s1: 0.1 });
      const open = T.full ? 0 : Math.abs(Math.sin(time * (15 + T.lv * 2))) * (T.latch > 0 ? 0.1 : 1); if (T.full && Math.random() < 0.35) part({ n: 'damla', x, y, vx: rnd(-20, 20), vy: rnd(-20, 20), life: 0.5, s0: 0.75, s1: 0.2, home: 1, al: 1 }); denture(x, y, al + Math.PI / 2, (T.full ? 1.3 : 1.16) + Math.min(0.3, T.lv * 0.035), T.dir, open, skin, T.full ? COL.kanK : hot ? hex('#7a1408') : COL.ink); const cp = w.m.cap; for (let i = 0; i < cp; i++) { const a = T.a + (i - (cp - 1) / 2) * 0.034; G.at('yuvar', X(a, T.h + 21), Y(a, T.h + 21), 0, 0.27, 0.27, COL.ink, RAW); G.at('yuvar', X(a, T.h + 21), Y(a, T.h + 21), 0, 0.19, 0.19, i < cp - T.eat ? COL.cream : COL.kan, RAW); }
    } else if (T.st === 'ground') { const f = T.wander < 0 ? -1 : 1; if (T.gt > 0.6) G.at('isik', x, y, 0, 0.8, 0.8, add(COL.pembe, 0.35 + 0.25 * Math.sin(time * 8)), ADD); denture(X(T.a, T.h + 8), Y(T.a, T.h + 8), al + Math.PI / 2 + (T.h > 2 ? T.gt * 9 : 0), 1.1, f, Math.abs(Math.sin(time * 19)), skin, COL.white); if (T.gt > 0.5) arrowDown(T.a, 30 + Math.sin(time * 7) * 4, COL.sari); }
    else denture(x, y, al + Math.PI / 2, 0.95, 1, 0.2, skin, COL.white);
  }
  function arrowDown(a, h, c) { const al = a + rot; G.outlineAt('ok', X(a, h), Y(a, h), al + Math.PI, 0.95, 0.95, COL.ink); G.at('ok', X(a, h), Y(a, h), al + Math.PI, 0.95, 0.95, c, RAW); }

  /* ============ dünya ============ */
  function structures() {
    const w = V.w;
    for (const y of w.yapi) {
      const l = y.lk === undefined ? (y.lk = w.litAt(y.a, 3) ? 1 : 0) : (y.lk = damp(y.lk, w.suns.some(s => Math.cos(angDiff(s.a, y.a)) > 0.02) ? 1 : 0, 5, dt0)), oc = mix(hex('#8f7fd8'), COL.ink, l); let fy = 0;
      if (intro > 0) fy = -60 * ease.inCubic(clamp(intro * 1.5 - (y.ph % 1) * 0.5, 0, 1));
      place(y.a, fy, y.flip); const n = y.tip;
      if (n === 'dolap') { y.rot = (y.rot || 0) + dt0 * 0.35; G.both(() => { G.spr('dolap_ayak'); G.save(); G.tr(0, -46); G.rot(y.rot); G.spr('dolap'); G.restore(); for (let i = 0; i < 8; i++) { const q = y.rot + i / 8 * TAU; G.save(); G.tr(Math.cos(q) * 34, -46 + Math.sin(q) * 34); G.spr('kabin'); G.restore(); } }, null, oc); continue; }
      G.both(() => { G.spr(n); if (n === 'degirmen') { G.tr(0, -36); G.rot(time * 0.7 + y.ph); G.sc(0.8, 0.8); G.spr('kanat'); } }, null, oc);
      if (y.isik && l < 0.95) { place(y.a, fy, y.flip); const m = atlas.map[n + '!']; rawEntry(m, fade(WHITE, 1 - l)); G.at('isik', X(y.a, y.H * 0.5), Y(y.a, y.H * 0.5), 0, y.w / 15, y.H / 34, add(COL.sari, 0.17 * (1 - l)), ADD); }
      if (n === 'direk' && l < 0.95) { place(y.a, fy, y.flip); const lx = G.px(8, -42), ly = G.py(8, -42); G.at('isik', lx, ly, 0, 1.3, 1.3, add(COL.sari, 0.6 * (1 - l)), ADD); }
    }
    for (const e of w.engel) { place(e.a, 0, 1, 1, Math.sin(time * 2 + e.a * 9) * 0.05); G.both(() => G.spr(e.tip), null, mix(COL.tehG, COL.tehD, litK(e.a, 4))); }
    for (const c of w.clouds) { const k = clamp(c.t, 0, 1); for (let i = 0; i < 5; i++) { const q = time * 0.9 + i * 1.7, a = c.a + Math.sin(q) * 0.1; G.at('puf', X(a, 9 + Math.cos(q * 1.3) * 7), Y(a, 9 + Math.cos(q * 1.3) * 7), q, 1.5 * k, 1.3 * k, fade(COL.koku, 0.42 * k), LIT); } }
    for (const r of w.ropes) { const k = clamp(r.t, 0, 1); [-0.075, 0.075].forEach(d => { place(r.a + d, 0, 1); G.at('cizgi', X(r.a + d, 4), Y(r.a + d, 4), r.a + rot + Math.PI / 2, 1, 0.6, fade(COL.tas, k), LIT); }); nk[0] = X(r.a - 0.075, 6); nk[1] = Y(r.a - 0.075, 6); nk[2] = X(r.a, 5.4 + Math.sin(time * 12) * 0.4); nk[3] = Y(r.a, 5.4); nk[4] = X(r.a + 0.075, 6); nk[5] = Y(r.a + 0.075, 6); G.strip('px', nk, 3, () => 0.7, fade(WHITE, k), RAW, 0); }
  }

  /* Güneş, ay, bulutlar: ekran kenarında gezer */
  function edge(ang, inset, minR, bot) { const dx = Math.cos(ang), dy = Math.sin(ang), k = S * zoom, l = cx / k - inset, r = (W - cx) / k - inset, u = cyCur / k - inset - 18 / k, d = (H - cyCur) / k - inset - (bot || 0) / k; const tx = dx > 0 ? r / dx : dx < 0 ? l / -dx : 1e9, ty = dy > 0 ? d / dy : dy < 0 ? u / -dy : 1e9; const t = Math.max(minR, Math.min(tx, ty)); return [dx * t, dy * t]; }
  let sunWord = 0, sunChat = 9;
  function sunTalk(dt) { // ışıkta kaldıkça "GÜN... GÜNAY..." diye başlar, sözünü ancak yakarsa bitirir
    const w = V.w, p = w.p; sunChat -= dt; if (w.phase === 'bitti' || w.phase === 'oldu') return;
    if (p.lit && p.burn > 0.06 && p.young <= 0 && p.inv <= 0) { const n = p.burn < 0.3 ? 1 : p.burn < 0.55 ? 2 : p.burn < 0.8 ? 3 : 4; if (n !== sunWord) { sunWord = n; } bubble(SUN, ['', 'GÜN...', 'GÜNAY...', 'GÜNAYDI...', 'GÜNAYDIII...'][n], 0.4); sunChat = 6; }
    else if (sunWord) { if (sunWord > 1) bubble(SUN, rp(D.SOZ.gunesKacti), 1.3); sunWord = 0; }
    else if (sunChat <= 0 && !w.tut && !V.silent) { sunChat = rnd(9, 17); bubble(SUN, rp(D.SOZ.gunesGordu), 1.7); }
  }
  function sky(dt) {
    const w = V.w; sunTalk(dt); sunMood = Math.max(0, sunMood - dt * 0.35); const boost = w.mud > 0 ? 0 : w.boost > 0 || w.phase === 'tabut' || w.sunSee > 0 ? 1 : 0;
    // bulutlar gündüz tarafında süzülür
    for (let i = 0; i < 4; i++) { const a = i / 4 * TAU + time * 0.02 * (i % 2 ? 1 : -1) + rot + i, r = w.R + 128 + i * 34, x = Math.cos(a) * r, y = Math.sin(a) * r; G.at('bulut', x, y, a + Math.PI / 2, 1 + i * 0.1, 1 + i * 0.1, fade(WHITE, 0.92), LIT); }
    const ma = w.nightMid() + rot, m = edge(ma, 34, w.R + 98); moonPos.x = m[0]; moonPos.y = m[1]; G.at('isik', m[0], m[1], 0, 3, 3, add(hex('#b9a8ff'), 0.4), ADD); G.at('ay', m[0], m[1] + Math.sin(time * 1.2) * 2, Math.sin(time * 0.7) * 0.05, 0.92, 0.92, WHITE, RAW);
    for (let i = 0; i < 3; i++) { const t = (time * 0.42 + i / 3) % 1; G.at('zzz', m[0] + 22 + t * 20 + Math.sin(t * 7) * 3, m[1] - 20 - t * 34, Math.sin(t * 6) * 0.3, 0.6 + t * 0.7, 0.6 + t * 0.7, fade(COL.cream, Math.sin(t * Math.PI) * 0.85), RAW); }
    const bot = V.title || W > H ? 0 : 112; // güneş alttan geçerken düğmelerin arkasına saklanmasın
    w.suns.forEach((s, i) => {
      const a = s.a + rot, e = edge(a, 36, w.R + 96, bot), k = (i ? 0.72 : 1) * (1 + 0.05 * Math.sin(time * 3) + sunMood * 0.13 + boost * 0.05); if (!i) { sunPos.x = e[0]; sunPos.y = e[1]; SUN.x = e[0]; SUN.y = e[1]; }
      G.at('isik', e[0], e[1], 0, 4.4 * k, 4.4 * k, add(COL.sari, 0.55), ADD); G.at('gunes', e[0], e[1], time * (0.12 + boost * 0.5), k, k, WHITE, RAW);
      // yüzü dik durur, gözleri Drakula'yı kovalar
      const px = X(w.p.a, 24) - e[0], py = Y(w.p.a, 24) - e[1], L = Math.sqrt(px * px + py * py) || 1, lx = px / L * 2.6, ly = py / L * 3, wake = Math.max(sunMood, boost), big = 1 + wake * 0.2, sl = !i && w.t < 0.1 ? 1 : 0; if (sl) { G.at('gunes_uyku', e[0], e[1], 0, k, k, WHITE, RAW); return; }
      const bl = (time * 0.23 + i * 0.4) % 1 > 0.975 ? 0.12 : 1; [[-9.4], [9.4]].forEach(q => { G.at('gunes_goz', e[0] + q[0] * k, e[1] - 6 * k, 0, k * big, k * big * bl, WHITE, RAW); if (bl === 1) G.at('gunes_bebek', e[0] + (q[0] + lx) * k, e[1] + (-6 + ly) * k, 0, k, k, WHITE, RAW); });
      G.at('gunes_agiz', e[0], e[1] + 8 * k, 0, k * (0.72 + wake * 0.35), k * (0.5 + wake * 0.75 + (wake ? Math.sin(time * 22) * 0.12 : 0)), WHITE, RAW); if (w.mud > 0) { const q = Math.min(1, w.mud * 3, (5 - w.mud) * 6); G.at('balcik', e[0], e[1] - 3 * k + (1 - Math.min(1, w.mud)) * 30, 0, k * q, k * q, WHITE, RAW); }
    });
  }

  function drawPeople(dt) {
    const w = V.w;
    for (const q of w.people) {
      if (q.halay !== undefined && q.halay % 3 === 0 && q.st !== 'fall' && Math.random() < dt * 0.45) bubble(q, rp(D.SOZ.halay), 1.2);
      q.wp = (q.wp || 0) + Math.abs(q.v) * dt * 0.2; q.lk = damp(q.lk === undefined ? litK(q.a, q.h + 16) : q.lk, litK(q.a, q.h + 16), 9, dt); const kind = q.A.tur, tel = q.tel > 0 && kind === 'tehdit', oc = tel ? mix(COL.tehD, COL.white, 0.5 + 0.5 * Math.sin(time * 30)) : outlineOf(q, kind), age = clamp((w.t - q.born) * 4, 0, 1), s = q.st === 'fall' ? 0.6 + 0.4 * age : 1;
      const cc = q.froze > 0 ? hex('#a9d4ff') : WHITE;
      place(q.a, q.h, q.face, q.tip === 'patron' ? 1.06 : 1, q.st === 'fall' ? Math.sin(time * 5 + q.id) * 0.3 : 0); G.sc(s, s); G.both(q.tip === 'horoz' ? rooster : q.tip === 'zurafa' ? giraffe : human, q, oc, cc, LIT);
      if (q.stun > 0 && q.tip !== 'horoz') for (let i = 0; i < 3; i++) { const t = time * 5 + i * 2.1; place(q.a, q.h + 58, 1); G.at('yildiz', G.px(Math.cos(t) * 11, Math.sin(t) * 3), G.py(Math.cos(t) * 11, Math.sin(t) * 3), t, 0.55, 0.55, COL.sari, RAW); }
      if (q.tel > 0 && kind === 'tehdit') { const al = q.a + rot, h = q.tip === 'horoz' ? 52 : 68; G.at('isik', X(q.a, h), Y(q.a, h), 0, 0.7, 0.7, add(COL.turuncu, 0.8), ADD); text('!', X(q.a, h), Y(q.a, h), al + Math.PI / 2, 1.05 + 0.18 * Math.sin(time * 26), 'g', COL.sari, COL.tehD); }
      if (q.tip === 'avci' && q.tel > 0) { for (let i = 0; i < 9; i++) { const a = q.a + q.face * (0.16 + i * 0.075); G.at('yuvar', X(a, 15), Y(a, 15), 0, 0.13, 0.13, fade(COL.kan, 0.9 - i * 0.09), RAW); } }
      if (q.hp < q.A.hp && q.A.hp > 1) for (let i = 0; i < q.A.hp; i++) { const a = q.a + (i - (q.A.hp - 1) / 2) * 0.05, h = q.tip === 'zurafa' ? 104 : 66; G.at('yuvar', X(a, h), Y(a, h), 0, 0.26, 0.26, i < q.hp ? COL.kan : fade(COL.ink, 0.5), RAW); }
    }
    // Isırılanlar balon gibi sönüp uzaya kaçar
    for (let i = ghosts.length - 1; i >= 0; i--) {
      const g = ghosts[i]; g.t += dt; const k = g.t / g.life; if (k >= 1) { ghosts.splice(i, 1); continue; } g.wob += dt * 9; const sp = Math.sqrt(g.vx * g.vx + g.vy * g.vy), ang = Math.atan2(g.vy, g.vx) + Math.sin(g.wob) * 3.4 * dt * (g.how === 'isirik' ? 1.6 : 0); const v = sp * (1 + dt * 0.5); g.vx = Math.cos(ang) * v; g.vy = Math.sin(ang) * v; g.x += g.vx * dt; g.y += g.vy * dt; g.r += g.spin * dt; const s = g.how === 'isirik' ? 1.12 * Math.pow(1 - k, 0.75) : 1 - k * 0.4;
      G.set(g.x, g.y, g.r, s * g.P.face, s * (1 + Math.sin(g.t * 40) * 0.05)); g.P.panic = 1; g.P.stun = 0; g.P.bit = true; g.P.tel = 0; g.P.v = 0; g.P.lk = 0; G.both(g.P.tip === 'horoz' ? rooster : g.P.tip === 'zurafa' ? giraffe : human, g.P, COL.cream, hex('#ffe3ea'), RAW);
      if (g.how === 'isirik' && Math.random() < 0.5) part({ n: 'puf', x: g.x, y: g.y, vx: -g.vx * 0.2, vy: -g.vy * 0.2, life: 0.4, s0: 0.45 * s, s1: 0.1, c: fade(COL.cream, 0.7) });
    }
  }

  function drawBoss(dt) {
    const w = V.w, B = w.boss; if (!B) return; const hurt = B.hurt > 0 ? clamp(B.hurt * 3, 0, 0.9) : 0; B.wp = (B.wp || 0) + Math.abs(B.v) * dt * 0.12; let y = B.h, sc = B.tip === 'peri' ? 1.45 : 1.4; if (B.st === 'giris') y += Math.pow(clamp(B.t / 1.6, 0, 1), 2) * 260; let al = 1; if (B.st === 'oldu') { const k = 1 - B.t / 2.2; y += k * 120; sc *= 1 - k * 0.6; al = 1; }
    const oc = B.inv > 0 && (time * 16 | 0) % 2 ? COL.white : mix(COL.tehG, COL.tehD, litK(B.a, 20)), q = B.rig || (B.rig = { tip: B.tip === 'helsing' ? 'avci' : 'disci', A: { boyun: 'boyun_a' }, id: 1, wp: 0, v: 0, tel: 0, panic: 0, stun: 0, hold: 0, froze: 0, st: 'yuru', zirh: 0 });
    q.v = B.v; q.wp = B.wp; q.stun = B.st === 'oldu' ? 1 : B.stun; q.hold = B.hold; q.tel = B.st === 'iki' || B.st === 'seri' || B.st === 'peynir' ? 1 : 0; q.act2 = B.st === 'paraHazir' || B.st === 'dalisHazir' ? 1 : 0;
    const crouch = B.st === 'matkap' ? 0.72 : B.st === 'gaz' ? 0.85 : 1; place(B.a, y, B.face, sc, (B.st === 'matkap' ? 0.5 * B.face : 0) + (B.st === 'oldu' ? B.t * 6 : 0) + (B.st === 'dalis' ? 0.6 * B.face : 0)); G.sc(1, crouch);
    if (B.tip !== 'peri') { G.save(); G.both(human, q, oc, WHITE, packFx(1, hurt, false)); G.restore(); if (B.tip === 'helsing') { place(B.a, y, B.face, sc, 0); G.tr(0.5, -24); G.both(() => { G.sc(1.15, 1.1); G.spr('boyun_ask'); }, null, oc, hex('#cfd8ea'), LIT); } } else G.both(fairyRig, q, oc, WHITE, packFx(1, hurt, false));
    if (B.st === 'gaz' || B.st === 'matkap') { place(B.a, y, B.face, sc, 0); const x = G.px(22, -16), z = G.py(22, -16); G.at('yildiz', x, z, time * 30, 1.6, 1.6, COL.mavi, RAW); G.at('isik', x, z, 0, 1, 1, add(COL.mavi, 0.6), ADD); if (Math.random() < 0.8) part({ n: 'yildiz', x, y: z, vx: rnd(-120, 120), vy: rnd(-120, 120), life: 0.25, s0: 0.6, s1: 0, c: COL.sari }); }
    if (q.tel || q.act2 || B.st === 'gaz' || B.st === 'aynaHazir') { const h = B.h + (B.tip === 'peri' ? 62 : 94); text('!', X(B.a, h), Y(B.a, h), B.a + rot + Math.PI / 2, 1.5 + 0.2 * Math.sin(time * 26), 'g', COL.sari, COL.tehD); }
    if (B.st === 'iki' || B.st === 'seri') [1, -1].forEach(d => { if (B.st === 'seri' && d !== B.face) return; for (let i = 0; i < 9; i++) { const a = B.a + d * (0.2 + i * 0.08); G.at('yuvar', X(a, 15), Y(a, 15), 0, 0.14, 0.14, fade(COL.kan, 0.9 - i * 0.09), RAW); } });
  }

  function drawShots() {
    const w = V.w; for (const s of w.shots) {
      const x = X(s.a, s.h), y = Y(s.a, s.h), al = s.a + rot + Math.PI / 2, oc = s.own ? COL.mavi : COL.tehG, spin = s.tip === 'kazik' ? 0 : time * 13 * s.dir; const sc = s.tip === 'peynir' ? 1.1 : 1;
      if (s.tip === 'kazik') { for (let i = 0; i < 6; i++) { const a = s.a - s.dir * i * 0.03; nk[i * 2] = X(a, s.h); nk[i * 2 + 1] = Y(a, s.h); } G.strip('px', nk, 6, i => 2.4 * (1 - i / 5), add(oc, 0.5), ADD, 0); }
      G.outlineAt(s.tip, x, y, al + spin, sc * s.dir, sc, oc); G.at(s.tip, x, y, al + spin, sc * s.dir, sc, WHITE, LIT);
    }
    for (const T of w.minis) denture(X(T.a, T.h), Y(T.a, T.h), T.a + rot + Math.PI / 2, 0.56, T.dir, Math.abs(Math.sin(time * 22 + T.ph)), w.run.takim, COL.white);
    for (const T of w.moons) { const x = X(T.a, T.h), y = Y(T.a, T.h), k = T.cd > 0 ? 0.5 : 1; G.at('isik', x, y, 0, 0.6, 0.6, add(COL.mor, 0.5 * k), ADD); G.outlineAt('yirmilik', x, y, T.a + rot + Math.PI / 2 + time * 3, 1, 1, COL.ink); G.at('yirmilik', x, y, T.a + rot + Math.PI / 2 + time * 3, 1, 1, fade(WHITE, k), RAW); }
  }

  function drawBusFairy(dt) {
    const w = V.w, B = w.bus, sh = B.shake > 0 ? Math.sin(time * 60) * 2.4 * B.shake : 0; if (w.phase !== 'bitti' || w.phaseT < 0.6) { place(B.a, B.h + Math.sin(time * 3) * 2 + sh, B.dir, 0.86, Math.sin(time * 2.2) * 0.04); G.both(() => G.spr('dolmus'), null, mix(COL.odulG, COL.ink, litK(B.a, B.h)), WHITE, LIT); if (Math.random() < 0.3) part({ n: 'puf', x: X(B.a - B.dir * 0.12, B.h - 4), y: Y(B.a - B.dir * 0.12, B.h - 4), vx: 0, vy: 0, life: 0.6, s0: 0.25, s1: 0.6, c: fade(COL.gri, 0.5) }); }
    const F = w.fairy; if (F) { place(F.a, F.h + 12, F.face, 0.72); G.both(fairyRig, F, COL.tehG, WHITE, LIT); if (Math.random() < 0.5) part({ n: 'yildiz', x: X(F.a, F.h) + rnd(-10, 10), y: Y(F.a, F.h) + rnd(-10, 10), vx: 0, vy: 20, life: 0.5, s0: 0.5, s1: 0, c: rp([COL.pembe, COL.sari]) }); }
  }

  function drawCoffin(dt) {
    const w = V.w, c = w.coffin; if (!c) return; const wob = c.land && w.phase === 'tabut' ? Math.sin(time * 7) * 0.05 : 0; let h = c.h, open = w.phase === 'tabut' && c.land ? 1 : 0; if (w.phase === 'bitti') { coffinAnim += dt; const t = coffinAnim - 0.75; open = t < -0.5 ? 1 : 0; if (t > 0) h += 26 * t + 420 * t * t; }
    const shake = w.phase === 'bitti' && coffinAnim > 0.4 ? Math.sin(time * 70) * 1.2 : 0;
    if (c.land && w.phase === 'tabut') { G.at('isik', X(c.a, 26), Y(c.a, 26), 0, 2.4, 2.4, add(COL.sari, 0.4 + 0.2 * Math.sin(time * 6)), ADD); }
    if (h > 1 && w.phase === 'bitti') { place(c.a, h, 1, 1.12); G.save(); G.tr(shake, 2); G.sc(1, 0.8 + 0.4 * Math.random()); G.spr('jet'); G.restore(); if (Math.random() < 0.9) part({ n: 'puf', x: X(c.a, h - 14) + rnd(-6, 6), y: Y(c.a, h - 14), vx: rnd(-50, 50), vy: rnd(-20, 60), life: 0.8, s0: 0.6, s1: 1.4, c: fade(COL.cream, 0.8) }); }
    place(c.a, h, 1, 1.12, wob); G.tr(shake, 0); G.both(() => { G.spr(open ? 'tabut_ic' : 'tabut'); if (open) { G.save(); G.tr(-17, -1); G.rot(-0.28); G.sc(0.5, 1); G.spr('tabut'); G.restore(); } }, null, COL.sari, WHITE, LIT);
  }

  /* ============ üst katman ============ */
  function overlay(dt) {
    const w = V.w, p = w.p, T = w.T, al = p.a + rot;
    // yaklaşan diş halkası: daraldıkça "şimdi" anı gelir
    if (T.st === 'fly' && T.ttc < 0.62 && p.young <= 0 && w.phase !== 'oldu' && w.phase !== 'bitti') {
      const k = clamp(T.ttc / 0.62, 0, 1), K0 = DD.Sim.K, win = w.m.win, x = X(p.a, p.h + 28), y = Y(p.a, p.h + 28), hot = T.ttc < K0.perfect * win, ok = T.ttc < K0.good * win, r = 17 + k * 58; const c = hot ? COL.yesil : ok ? COL.sari : COL.cream; G.at('halka', x, y, 0, r / 31, r / 31, fade(c, 0.35 + (1 - k) * 0.6), RAW); G.at('halka', x, y, 0, 17 / 31, 17 / 31, fade(COL.cream, 0.5), RAW);
    }
    // tabut ve kayıp diş okları (ekranın öbür yüzündeyse)
    const guide = (a, c) => { const d = angDiff(p.a, a); if (Math.abs(d) < 0.45) return; const s = sign(d), aa = p.a + s * 0.3; for (let i = 0; i < 3; i++) { const q = aa + s * (i * 0.075 + ((time * 1.5) % 1) * 0.075); G.at('ok', X(q, 66), Y(q, 66), q + rot + Math.PI / 2, s * 0.9, 0.9, fade(c, 0.95 - i * 0.25), RAW); } };
    if (w.coffin && w.coffin.land && w.phase === 'tabut') guide(w.coffin.a, COL.sari); else if ((T.st === 'ground' && T.gt > 0.6) || (T.st === 'held' && T.by)) guide(T.a, COL.pembe);
    for (let i = rings.length - 1; i >= 0; i--) { const r = rings[i]; r.t += dt; const k = r.t / r.life; if (k >= 1) { rings.splice(i, 1); continue; } const s = lerp(r.r0, r.r1, ease.outCubic(k)) / 31; G.at('halka', r.x, r.y, 0, s, s, add(r.c, (1 - k) * 0.9 * Math.min(1.4, r.k)), ADD); }
    for (let i = blasts.length - 1; i >= 0; i--) { const b = blasts[i]; b.t += dt; const k = b.t / b.life; if (k >= 1) { blasts.splice(i, 1); continue; } G.at('isik', X(b.a + b.face * 0.12, 24), Y(b.a + b.face * 0.12, 24), 0, 3.4 * (1 - k * 0.4), 3.4 * (1 - k * 0.4), add(WHITE, 1 - k), ADD); }
    for (let i = arcs.length - 1; i >= 0; i--) { const c = arcs[i]; c.t += dt * (c.tip ? 3.4 : 4.6); if (c.t >= 1) { arcs.splice(i, 1); continue; } const d = angDiff(c.a, c.b); if (c.tip) { const a = c.a + d * c.t, h = c.h + Math.sin(c.t * Math.PI) * 26; G.outlineAt('terlik', X(a, h), Y(a, h), time * 22, 1, 1, COL.mavi); G.at('terlik', X(a, h), Y(a, h), time * 22, 1, 1, WHITE, RAW); continue; } for (let j = 0; j < 7; j++) { const a = c.a + d * j / 6, h = c.h + (j % 6 ? rnd(-9, 9) : 0); nk[j * 2] = X(a, h); nk[j * 2 + 1] = Y(a, h); } G.strip('px', nk, 7, () => 1.7 * (1 - c.t), add(COL.mavi, 1), ADD, 0); }
  }
  function particles(dt) {
    for (let i = P.length - 1; i >= 0; i--) {
      const q = P[i]; q.t += dt; const k = q.t / q.life; if (k >= 1) { P[i] = P[P.length - 1]; P.pop(); continue; }
      if (q.drag) { const f = Math.exp(-q.drag * dt); q.vx *= f; q.vy *= f; } if (q.g) q.vy += q.g * dt;
      if (q.home) { const m = k * k * 10 * dt; q.vx += (-q.x * 7 - q.vx) * m; q.vy += (-q.y * 7 - q.vy) * m; }
      q.x += q.vx * dt; q.y += q.vy * dt; q.r += q.vr * dt; if (q.al) q.r = Math.atan2(q.vy, q.vx) - Math.PI / 2; const s = lerp(q.s0, q.s1, k); G.at(q.n, q.x, q.y, q.r, s, s, k > 0.75 ? fade(q.c, ((q.c >>> 24) / 255) * (1 - k) * 4) : q.c, q.lit ? LIT : RAW);
    }
  }
  const full = []; // bu karede yazı duran yerler: yeni yazı yerinde kalır, eskiler altına kayar
  function popups(dt) {
    full.length = 0;
    for (let i = pops.length - 1; i >= 0; i--) { const q = pops[i]; q.t += dt; const k = q.t / q.life; if (k >= 1) { pops.splice(i, 1); continue; } const sc = q.s * (k < 0.16 ? ease.outBack(k / 0.16) : k > 0.8 ? 1 - (k - 0.8) * 3 : 1); let x = X(q.a, q.h + q.vy * ease.outCubic(k) * 0.6), y = Y(q.a, q.h + q.vy * ease.outCubic(k) * 0.6); const w = textW(q.txt, 'g') * sc / 2 + 8, lim = W / 2 / S / zoom; x = clamp(x, -lim + w, lim - w); y = Math.max(y, -cyCur / S / zoom + 62);
      const ww = textW(q.txt, 'g') * q.s / 2, hh = 12 * q.s; let yy = y; for (const r of full) if (Math.abs(x - r[0]) < ww + r[2] && Math.abs(yy - r[1]) < hh + r[3]) yy = r[1] + hh + r[3];
      full.push([x, yy, ww, hh]); q.sl = q.sl === undefined ? yy - y : damp(q.sl, yy - y, 16, dt); text(q.txt, x, y + q.sl, q.r, sc, 'g', q.c, q.o); }
    for (let i = bubbles.length - 1; i >= 0; i--) {
      const b = bubbles[i], q = b.P; b.t += dt; if (b.t > b.life || (q.dead && !q.B)) { bubbles.splice(i, 1); continue; } let x, y, tip = 1; const lim = W / 2 / S / zoom, w = textW(b.txt, 'y') * 0.62, hw = w / 2 + 7;
      if (q.sun) { x = SUN.x; y = SUN.y; const up = y > 0 ? -1 : 1; y += up * 62; tip = -up; } else { const a = q.dede ? V.w.p.a : q.a, h = q.dede ? V.w.p.h + 68 : (q.h || 0) + (q.tip === 'zurafa' ? 104 : q === V.w.bus ? 30 : q.B ? 100 : 70), al = a + rot; x = Math.cos(al) * (V.w.R + h); y = Math.sin(al) * (V.w.R + h); if (y > 60) y += 10; }
      x = clamp(x, -lim + hw + 3, lim - hw - 3); y = clamp(y, -cyCur / S / zoom + 58, (H - cyCur) / S / zoom - 20); const s = b.t < 0.14 ? ease.outBack(b.t / 0.14) : b.t > b.life - 0.12 ? (b.life - b.t) / 0.12 : 1; box(x, y, hw * s, 9.4 * s, COL.ink, 1.6); box(x, y, hw * s, 9.4 * s, COL.white, 0); if (s > 0.6) text(b.txt, x, y + 0.4, 0, 0.62 * s, 'y', COL.ink);
    }
  }
  function box(x, y, hw, hh, c, e) { const r = Math.min(8, hh); [[-1, -1], [1, -1], [1, 1], [-1, 1]].forEach(q => G.at('yuvar', x + q[0] * (hw - r), y + q[1] * (hh - r), 0, (r + e) / 8.4, (r + e) / 8.4, c, RAW)); rect(x - hw + r, y - hh - e, x + hw - r, y + hh + e, c); rect(x - hw - e, y - hh + r, x + hw + e, y + hh - r, c); }
  function rect(x0, y0, x1, y1, c) { const m = atlas.map.px, u = (m.u0 + m.u1) / 2, v = (m.v0 + m.v1) / 2; R.quad(x0, y0, x1, y0, x1, y1, x0, y1, u, v, u, v, c, RAW); }

  /* Çekirdekteki sayaç: kalan boyun ve birikmiş kan */
  function coreText() {
    const w = V.w, c = core(w); if (w.phase === 'oldu' || w.quota > 999) return;
    if (w.boss) { const k = clamp(w.boss.hp / w.boss.max, 0, 1); text(w.boss.B.ad, 0, -c * 0.42, 0, 0.44, 'g', COL.cream, COL.ink); box(0, -c * 0.02, c * 0.72, 5, COL.ink, 1.4); if (k > 0) box(-c * 0.72 * (1 - k), -c * 0.02, Math.max(5, c * 0.72 * k), 4.6, COL.kan, 0); if (w.pot > 0) text('×' + w.mult, 0, c * 0.46, 0, 0.72, 'g', COL.sari, COL.ink); return; }
    if (w.phase === 'tabut') { text('TABUTA', 0, -c * 0.2, 0, 0.72, 'g', COL.sari, COL.ink); text('KOŞ!', 0, c * 0.24, 0, 0.95 + 0.08 * Math.sin(time * 9), 'g', COL.sari, COL.ink); return; }
    if (w.pot > 0 || w.mult > 1) { const pls = 1 + beat * 0.12; text('×' + w.mult, 0, -c * 0.2, 0, (1.25 + Math.min(0.5, w.mult * 0.05)) * pls, 'g', w.mult >= 6 ? COL.sari : COL.cream, COL.ink); text(DD.U.fmt(w.pot) + ' KAN', 0, c * 0.44, 0, 0.5, 'g', COL.cream, COL.ink); return; }
    if (w.phase === 'oyun') { const left = Math.max(0, w.quota - w.bites); text(String(left), 0, -c * 0.14, 0, 1.5 * (1 + beat * 0.12), 'g', COL.cream, COL.ink); text('BOYUN', 0, c * 0.46, 0, 0.46, 'g', COL.cream, COL.ink); }
  }

  /* ============ kare ============ */
  const scene = { suns: [], occ: [], cones: [] };
  V.time = () => time;
  V.render = (dt, frozen) => {
    const w = V.w; if (!w || R.lost) return; dt = Math.min(dt, 0.05); dt0 = dt; time += dt; const p = w.p;
    for (let i = 0; i < w.ev.length; i++) V.event(w.ev[i]); w.ev.length = 0;
    // kamera
    const lead = clamp(p.v / w.R * 0.13, -0.24, 0.24) + p.face * 0.05; camA = wrap(camA + angDiff(camA, p.a + lead) * (1 - Math.exp(-(p.young > 0 ? 9 : 6.5) * dt))); rot = -Math.PI / 2 - camA;
    zoomP = damp(zoomP, 0, 7, dt); intro = Math.max(0, intro - dt * 0.9); hurtT = Math.max(0, hurtT - dt); chompT = Math.max(0, chompT - dt); if (w.phase !== 'oldu') ashes = 0;
    zoom = (1 + zoomP) * (1 - 0.55 * ease.inCubic(intro)) * (1 - 0.35 * outro) * (w.phase === 'oldu' ? 1 + 0.16 * ease.outCubic(clamp(w.phaseT * 1.2, 0, 1)) : 1);
    V.shake = damp(V.shake, 0, 8.5, dt); const sh = V.shakeOff ? 0 : V.shake, ox = Math.sin(time * 91) * sh * 0.7, oy = Math.cos(time * 77) * sh * 0.7;
    // renk geçişi
    if (palT < 1) { palT = Math.min(1, palT + dt * 1.6); for (const k in palTo) { const a = palNow[k] || (palNow[k] = palTo[k].slice()), b = palTo[k]; for (let i = 0; i < 3; i++) a[i] = lerp(a[i], b[i], palT < 1 ? 0.12 : 1); } }
    // hazne
    const tgt = w.boss || w.quota === 0 ? (w.boss ? 1 - w.boss.hp / w.boss.max : 1) : clamp(w.bites / w.quota, 0, 1); fill = damp(fill, tgt, 5, dt); beat = damp(beat, 0, 7, dt); sloshV += (-slosh * 46 - sloshV * 2.6 - p.v * 0.09) * dt; slosh += sloshV * dt;

    titleK = damp(titleK, V.title ? 1 : 0, 4.5, dt); if (titleK > 0.001) zoom *= 1 - (1 - titleZoom()) * titleK; cyCur = lerp(baseCy, titleCy(), titleK);
    const k = S * zoom * dpr; scene.scale = k; scene.cx = (cx + ox) * dpr; scene.cy = (cyCur + oy) * dpr; scene.R = w.R; scene.pal = palNow; scene.rot = rot; scene.time = time; scene.core = core(w); scene.fill = fill * 0.94 + 0.02; scene.slosh = slosh; scene.beat = beat; scene.sunPos = sunPos; scene.ext = w.R + 9;
    sunGlow = damp(sunGlow, w.mud > 0 ? 0.1 : 1, 6, dt); scene.suns.length = 0; for (const s of w.suns) scene.suns.push({ x: Math.cos(s.a + rot), y: Math.sin(s.a + rot), k: sunGlow }); // yüzüne balçık yiyen güneş kararır
    scene.occ.length = 0; for (const o of w.occ) if (o.k) scene.occ.push(o);
    scene.cones.length = 0; for (const c of w.cones) { const al = c.a + rot, h = c.ayna ? 44 : 20, f = c.face, x = Math.cos(al) * (w.R + h) - Math.sin(al) * f * 14, y = Math.sin(al) * (w.R + h) + Math.cos(al) * f * 14, d = al + Math.PI / 2 * f + (c.ayna ? 0.34 : 0.2) * f; scene.cones.push({ x, y, dx: Math.cos(d), dy: Math.sin(d), cos: Math.cos(0.27), len: c.len * 1.15, k: c.k * 0.95 }); }
    R.begin(scene); G.reset();
    sky(dt); structures(); drawCoffin(dt); drawPeople(dt); drawBoss(dt); drawBusFairy(dt); drawHero(dt); drawTeeth(dt); drawShots(); particles(dt); overlay(dt); coreText(); popups(dt);
    R.end();
    // süren sesler
    const A = V.silent ? SESSIZ : DD.Audio, T = w.T, live = !frozen && (w.phase === 'oyun' || w.phase === 'tabut'); A.loop('ates', live && p.burn > 0.03 && p.young <= 0 ? 0.3 + p.burn * 0.7 : 0); A.loop('vin', live && T.st === 'fly' && T.ttc < 1.1 ? Math.pow(1 - T.ttc / 1.1, 2) * 0.8 : 0, 0.7 + T.lv * 0.1 + (T.ttc < 1.1 ? (1 - T.ttc / 1.1) * 1.4 : 0)); A.loop('matkap', live && w.boss && (w.boss.st === 'gaz' || w.boss.st === 'matkap') ? 0.8 : 0, w.boss && w.boss.st === 'matkap' ? 1.5 : 1);
  };
  V.shadowTest = () => rot;
})(window.DD = window.DD || {});
