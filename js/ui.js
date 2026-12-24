/* Menüler ve göstergeler. Oyun mantığı burada yok; main.js ne isterse onu gösterir. */
(function (DD) {
  'use strict';
  const { fmt, hash } = DD.U, D = DD.Data, $ = id => document.getElementById(id);
  const el = (tag, cls, txt) => { const e = document.createElement(tag); if (cls) e.className = cls; if (txt !== undefined) e.textContent = txt; return e; };
  const SCREENS = ['giris', 'kartlar', 'harita', 'bitti', 'durdu', 'dolap', 'ayar'];
  const KALP = '<svg viewBox="0 0 30 28"><path d="M15 26C-4 13 3 1 9.500 2.500 13 3.300 15 7 15 7s2-3.700 5.500-4.500C27 1 34 13 15 26z"/></svg>';
  // Arka arkaya dokunan parmak, yeni açılan ekranda yanlışlıkla bir şeye basmasın
  // Durmadan dokunan parmak bekleme süresini uzatır, ama yeni ekrandan sonra en çok 2,5 saniye
  let calm = 0, cap = 0;
  const tap = (e, fn) => e.addEventListener('click', ev => { const now = performance.now(), t = Math.max(ev.timeStamp, now - 300); if (t < calm) { calm = Math.min(cap, t + 350); return; } calm = cap = now + 350; DD.Audio.unlock(); fn(ev); });
  const click = () => DD.Audio.sfx('dokun');

  const U = DD.UI = { open: null };

  U.show = (id, dim) => { if (id && id !== U.open) { calm = performance.now() + 350; cap = calm + 2150; } SCREENS.forEach(s => { $(s).hidden = s !== id; }); U.open = id || null; $('kararti').classList.toggle('acik', !!dim); $('hud').hidden = !!id && id !== 'durdu' || !U.inGame; if (id) $(id).scrollTop = 0; U.golge(); };
  // Düğmelerin arkasındaki gölge yalnızca gazete ekrana sığmayınca gerekir
  U.golge = () => { const e = $('bitti'); e.classList.remove('uzun'); e.classList.toggle('uzun', e.scrollHeight > e.clientHeight + 1); };
  U.inGame = false;

  /* ---------- göstergeler ---------- */
  const H = { hp: -1, max: -1, kan: -1, bar: -1, burn: -1, young: null };
  U.hud = (w, dt) => {
    const r = w.run, p = w.p;
    if (H.hp !== r.hp || H.max !== r.maxHp) { const box = $('kalpler'); if (H.max !== r.maxHp) { box.innerHTML = ''; for (let i = 0; i < r.maxHp; i++) { const s = el('span'); s.innerHTML = KALP; box.append(s); } } [...box.children].forEach((c, i) => { c.className = i < r.hp ? '' : 'bos' + (i < H.hp && i >= r.hp ? ' vur' : ''); }); box.setAttribute('aria-label', r.hp + ' can'); H.hp = r.hp; H.max = r.maxHp; }
    if (H.kan !== r.kan) { const k = $('kan'); k.lastElementChild.textContent = fmt(r.kan); if (r.kan > H.kan && H.kan >= 0) { k.classList.remove('art'); void k.offsetWidth; k.classList.add('art'); } H.kan = r.kan; }
    const bar = p.young > 0 ? p.young / w.m.young : r.bar; if (Math.abs(H.bar - bar) > 0.004 || (bar >= 1) !== (H.bar >= 1) || H.young !== p.young > 0) { $('btnGenc').querySelector('.dolu').style.strokeDashoffset = 219.9 * (1 - bar); $('btnGenc').classList.toggle('hazir', bar >= 1 || p.young > 0); H.bar = bar; H.young = p.young > 0; }
    const b = p.young > 0 ? 0 : Math.min(1, p.burn); if (Math.abs(H.burn - b) > 0.02) { $('yanik').style.opacity = b < 0.03 ? 0 : (0.15 + b * 0.8).toFixed(2); H.burn = b; }
    // Kumanda kolu parmağın bastığı yere gelir, bırakınca köşesine döner
    const st = DD.Input.stick, kol = $('kol');
    if (st) {
      if (!U.kolOn) { U.kolOn = true; const r = kol.getBoundingClientRect(); U.kolX = r.left + r.width / 2; U.kolY = r.top + r.height / 2; U.kolS = r.width / 104; kol.style.opacity = 0.9; kol.style.transformOrigin = 'center'; }
      kol.style.transform = `translate(${(st.x0 - U.kolX).toFixed(1)}px,${(st.y0 - U.kolY).toFixed(1)}px) scale(${U.kolS.toFixed(2)})`; kol.lastElementChild.style.transform = `translateX(${Math.max(-34, Math.min(34, st.x - st.x0)).toFixed(1)}px)`;
    } else if (U.kolOn) { U.kolOn = false; kol.style.opacity = kol.style.transform = kol.style.transformOrigin = ''; kol.lastElementChild.style.transform = ''; }
  };
  U.hudReset = () => { U.kolOn = false; const kk = $('kol'); kk.style.opacity = kk.style.transform = kk.style.transformOrigin = kk.lastElementChild.style.transform = ''; H.hp = H.max = H.kan = H.bar = H.burn = -1; $('yanik').style.opacity = 0; };
  let tanT = 0; U.banner = (a, b, sec) => { const t = $('tanit'); t.innerHTML = ''; const d = el('div'); d.append(el('h2', '', a)); if (b) d.append(el('p', '', b)); t.append(d); t.classList.add('acik'); clearTimeout(tanT); tanT = setTimeout(() => t.classList.remove('acik'), (sec || 2.4) * 1000); };
  U.bannerOff = () => { clearTimeout(tanT); $('tanit').classList.remove('acik'); };
  let hintNow = ''; U.hint = (txt, now) => { const k = (now ? '!' : '') + (txt || ''); if (k === hintNow) return; hintNow = k; const b = $('ders'); b.innerHTML = ''; if (txt) b.append(el('div', now ? 'simdi' : '', txt)); };

  /* ---------- yeni yüzler ---------- */
  U.meet = list => { const b = $('tanisma'), box = $('tanisIc'); if (!list) { b.hidden = true; return; } box.innerHTML = ''; list.forEach(id => { const d = el('div'), r = el('span'), y = el('span'); r.append(id === 'sarim_bitki' ? DD.Pic.part([['sarim_bitki', 0, 12, 0, 1]], 60, 60, 2.4) : DD.Pic.face(id, 60)); y.append(el('h3', '', D.TANIS_AD[id] || (id[1] === '_' ? D.BOSS[id.slice(2)] : D.AHALI[id]).ad), el('p', '', D.TANIS[id])); d.append(r, y); box.append(d); }); b.hidden = false; };

  /* ---------- giriş ---------- */
  U.title = d => { const y = d.yarim && d.yarim.run.gece > 1 ? d.yarim.run : null; $('btnBasla').textContent = y ? y.gece + '. geceye dön' : 'Buyur, gel!'; $('btnYeni').hidden = !y; DD.View.pad = y ? 66 : 0; $('btnYeni').textContent = 'Yeni oyun'; const g = d.gunluk && d.gunluk.gun === DD.U.dayKey() ? d.gunluk.skor : 0; $('rekor').textContent = d.rekor.gece ? 'En iyi: ' + d.rekor.gece + '. gece, ' + fmt(d.rekor.skor) + ' kan' + (g ? '. Günün oyunu: ' + fmt(g) : '') : ''; const l = ['Davet etmezsen giremem.', 'Kapıda kaldım evladım.', 'Dişlerimi gördün mü?', 'Bir bardak kanın var mı?', 'Gece kısa, dizler tutmuyor.']; $('davet').textContent = d.toplam.oyun ? l[d.toplam.oyun % l.length] : l[0]; };

  /* ---------- takvim yaprakları ---------- */
  U.cards = (o) => { // {gece, list, run, onPick, foot:[{t,b,off,fn}], alt}
    $('kartBaslik').textContent = o.baslik || 'Bir yaprak kopar'; $('kartAlt').textContent = o.alt; const box = $('yapraklar'); box.innerHTML = ''; let done = false;
    o.list.forEach((id, i) => {
      const K = D.KART[id], lv = o.run.kart[id] || 0, b = el('button', 'yaprak n' + K.n); b.style.setProperty('--r', [-0.9, 0.6, -0.4][i % 3] + 'deg'); const r = el('span', 'resim'); r.append(DD.Pic.card(id, 76)); const y = el('span', 'yazi'); y.append(el('h3', '', K.ad), el('p', '', K.not)); if (lv) y.append(el('small', '', 'Sende ' + lv + ' tane var, etkisi katlanır.')); b.append(r, y);
      tap(b, () => { if (done) return; done = true; DD.Audio.sfx('kart'); DD.Audio.sfx('al'); [...box.children].forEach(c => c.classList.add(c === b ? 'kopan' : 'solan')); setTimeout(() => o.onPick(id), 430); }); box.append(b);
    });
    foot($('kartAltlik'), o.foot);
  };
  function foot(box, list) { box.innerHTML = ''; (list || []).forEach(f => { const b = el('button', 'cip'); b.append(el('span', '', f.t), el('b', '', f.b || '')); b.disabled = !!f.off; tap(b, () => { f.fn(); }); box.append(b); }); }

  /* ---------- dolmuş tabelaları ---------- */
  U.map = o => { // {list:[{key, ek}], alt, onPick, foot}
    $('haritaAlt').textContent = o.alt; const box = $('tabelalar'); box.innerHTML = ''; let done = false;
    o.list.forEach(s => {
      const G = D.GEZEGEN[s.key], T = D.THEMES[G.tema], b = el('button', 'tabela' + (G.boss ? ' boss' : '')); b.style.setProperty('--z', { koy: '#c2572f', bostan: '#4d7f33', sahil: '#1f7f98', sehir: '#a63a6a', safari: '#b56a1c', klinik: '#2c8478', lunapark: '#8a48b0', kutup: '#4576b8', peri: '#7a4fc0' }[G.tema]); const r = el('span', 'resim'); r.append(DD.Pic.planet(s.key, G.boss ? 168 : 116)); const y = el('span'); y.append(el('h3', '', G.boss ? D.BOSS[G.boss].ad : G.ad), el('p', '', G.boss ? G.ad + '. ' + D.BOSS[G.boss].unvan + (/[."]$/.test(D.BOSS[G.boss].unvan) ? '' : '.') : G.not));
      if (s.ek && s.ek.length) { const u = el('ul'); s.ek.forEach(k => { const E = D.EK[k], li = el('li', E.risk ? '' : 'iyi'); li.append(el('b', '', E.ad + ': '), document.createTextNode(E.not)); u.append(li); }); y.append(u); } b.append(r, y);
      tap(b, () => { if (done) return; done = true; DD.Audio.sfx('korna'); setTimeout(() => o.onPick(s), 160); }); box.append(b);
    });
    const f = $('haritaAltlik'); f.innerHTML = ''; if (o.ipucu) f.append(el('p', 'ipucu', o.ipucu));
  };

  /* ---------- gazete ---------- */
  const STAR = 'M8 .8l2.200 4.700 5.100.600-3.800 3.500 1 5.100L8 12.200l-4.500 2.500 1-5.100L.700 6.100l5.100-.600z';
  const stars = n => { const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg'); s.setAttribute('viewBox', '0 0 86 16'); s.setAttribute('role', 'img'); s.setAttribute('aria-label', n + ' yıldız'); for (let i = 0; i < 5; i++) { const p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('d', STAR); p.setAttribute('transform', `translate(${i * 17.5} 0)`); p.setAttribute('fill', i < n ? '#e08a00' : '#d9c7b4'); s.append(p); } return s; };
  U.over = o => { // {gece, skor, seri, isirik, rekor:{}, manset, laf, yorum:[], altin, hedef:{ad, kalan, oran}, cause}
    const t = new Date(); $('gazTarih').textContent = t.toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', weekday: 'long' }); $('manset').textContent = o.manset; $('btnTekrar').textContent = o.zafer ? 'Sonsuz geceye devam' : '5 dakika daha!'; $('btnKopya').textContent = 'Skoru kopyala'; const ps = $('picSon'); ps.innerHTML = ''; ps.append(o.zafer ? DD.Pic.face('b_peri', 98) : DD.Pic.dede(98)); $('sonLaf').textContent = o.laf;
    const dl = $('skorlar'); dl.innerHTML = ''; [['Gece', o.gece, o.rekor.gece], ['Kan', fmt(o.skor), o.rekor.skor], ['En uzun seri', o.seri, o.rekor.seri], ['Boyun', o.isirik, false]].forEach(x => { const d = el('div', x[2] ? 'yeni' : ''); d.append(el('dd', '', String(x[1])), el('dt', '', x[0])); if (x[2]) d.append(el('span', '', 'Rekor!')); dl.append(d); });
    const yb = $('yorumlar'); yb.innerHTML = ''; o.yorum.forEach(y => { const d = el('div', 'yorum'), h = el('div'); h.append(stars(y[1]), el('b', '', y[2])); d.append(h, el('p', '', y[3])); yb.append(d); });
    const k = $('kazanc'); k.innerHTML = ''; k.hidden = !!o.zafer; if (o.zafer) return; const s = el('span'); s.append(el('b', '', '+' + o.altin), document.createTextNode(' altın diş. ' + (o.hedef ? (o.hedef.kalan > 0 ? o.hedef.ad + ' için ' + o.hedef.kalan + ' tane daha.' : o.hedef.ad + ' için yeter, Başucu\'na uğra!') : 'Kasa dolu.'))); k.append(s); if (o.hedef) { const c = el('div', 'cubuk'), i = el('i'); i.style.width = '0%'; c.append(i); k.append(c); setTimeout(() => { i.style.width = Math.round(o.hedef.oran * 100) + '%'; }, 60); }
  };

  /* ---------- duraklat, ayarlar ---------- */
  U.pause = w => { $('btnBastan').textContent = w.tut ? 'Dersi geç' : '1. geceden başla'; $('durduAlt').textContent = w.run.gece + '. gece, ' + w.ad; const box = $('durduKart'); box.innerHTML = ''; Object.keys(w.run.kart).forEach(id => { const K = D.KART[id], c = el('span', 'cep n' + K.n); c.title = K.ad + ': ' + K.not; c.append(DD.Pic.card(id, 46)); if (w.run.kart[id] > 1) c.append(el('b', '', '×' + w.run.kart[id])); box.append(c); }); };
  const AY = [['ses', 'Ses efektleri'], ['muzik', 'Müzik'], ['titresim', 'Titreşim'], ['sarsinti', 'Ekran sarsıntısı'], ['solak', 'Düğmeler solda']];
  U.settings = (d, change) => { document.querySelectorAll('[data-ayar]').forEach(box => { box.innerHTML = ''; AY.forEach(([k, t]) => { if (k === 'titresim' && !navigator.vibrate) return; const b = el('button', 'anahtar'); b.setAttribute('role', 'switch'); b.setAttribute('aria-checked', !!d.ayar[k]); b.append(el('span', '', t), el('i')); tap(b, () => { d.ayar[k] = d.ayar[k] ? 0 : 1; document.querySelectorAll(`[data-k="${k}"]`).forEach(x => x.setAttribute('aria-checked', !!d.ayar[k])); change(k); click(); }); b.dataset.k = k; box.append(b); }); }); };

  /* ---------- başucu ---------- */
  let tab = 'dis';
  U.shelf = (d, act) => {
    U.shelfAct = act; // sekme değişince de aynı alışveriş çalışsın
    const p = $('dolapPara'); p.innerHTML = ''; p.append(el('b', '', fmt(d.altin)), document.createTextNode(' altın dişin var.')); document.querySelectorAll('.sekme button').forEach(b => { b.classList.toggle('secili', b.dataset.s === tab); b.setAttribute('aria-selected', b.dataset.s === tab); }); const box = $('dolapIc'); box.innerHTML = '';
    if (tab === 'dis') Object.keys(D.TAKIM).forEach(id => { const T = D.TAKIM[id], own = !!d.takimlar[id], on = d.takim === id, r = el('div', 'raf'), g = el('span', 'bardak' + (on ? ' bos' : own ? '' : ' kilit')); if (!on) g.append(DD.Pic.teeth(id, 68, 0.12)); const y = el('div'); y.append(el('h3', '', T.ad), el('p', '', T.not)); const b = el('button', 'btn ' + (on ? 'takili' : own ? '' : 'al'), on ? 'Ağzında' : own ? 'Tak' : T.fiyat + ' altın diş'); if (on || (!own && d.altin < T.fiyat)) b.disabled = true; tap(b, () => act('takim', id)); y.append(b); r.append(g, y); box.append(r); });
    else if (tab === 'destek') Object.keys(D.KALICI).forEach(id => { const K = D.KALICI[id], lv = d.kalici[id] || 0, full = lv >= K.en, r = el('div', 'raf'), g = el('span', 'duz'); g.append(DD.Pic.card({ kalp: 'tirnak', kart: 'kanal', kan: 'kanter', bar: 'delikan' }[id], 72)); const y = el('div'); y.append(el('h3', '', K.ad), el('p', '', K.not + (K.en > 1 ? ' (' + lv + '/' + K.en + ')' : ''))); const b = el('button', 'btn ' + (full ? 'takili' : 'al'), full ? 'Alındı' : K.fiyat[lv] + ' altın diş'); if (full || d.altin < K.fiyat[lv]) b.disabled = true; tap(b, () => act('kalici', id)); y.append(b); r.append(g, y); box.append(r); });
    else { const a = el('div', 'album'), all = Object.keys(D.AHALI).concat(['b_helsing', 'b_basdisci', 'b_peri']); all.forEach(id => { const n = d.album[id] || 0, c = el('div', n ? '' : 'gizli'); c.append(DD.Pic.face(id, 62), el('span', '', n ? (D.AHALI[id] || D.BOSS[id.slice(2)]).ad : '???'), el('b', '', n ? fmt(n) : '-')); a.append(c); }); box.append(a); }
  };
  U.init = () => {
    $('picDis').append(DD.Pic.teeth(DD.Save.d.takim, 74, 0.2)); $('picKapi').append(DD.Pic.dede(112)); $('picGenc').append(DD.Pic.card('delikan', 58)); $('picGunluk').append(DD.Pic.planet('koy', 44)); $('picDolap').append(DD.Pic.teeth('dis', 40, 0.1));
    document.querySelectorAll('.sekme button').forEach(b => tap(b, () => { tab = b.dataset.s; click(); U.shelf(DD.Save.d, U.shelfAct); }));
  };
  U.setTeeth = id => { const s = $('picDis'); s.innerHTML = ''; s.append(DD.Pic.teeth(id, 74, 0.2)); };
  U.on = (id, fn) => tap($(id), () => { click(); fn(); });
  U.progress = v => { $('yukleBar').value = v; };
  U.loaded = () => { $('yukle').classList.add('bitti'); setTimeout(() => { $('yukle').hidden = true; }, 450); };
  U.fail = msg => { $('yukle').hidden = false; $('yukle').classList.remove('bitti'); $('yukle').innerHTML = ''; $('yukle').append(el('p', '', msg)); };
})(window.DD = window.DD || {});
